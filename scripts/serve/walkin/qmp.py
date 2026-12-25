"""A minimal QMP client — enough to pause, resume and take a framebuffer shot.

Deliberately not an import of `scripts/lib/labqmp.py`: that module is the
build-time driver for guest builders, it carries keymaps and a CLI, and reaching
across trees to pull it into a long-lived serving process couples the gallery's
uptime to a builder helper. Sixty lines of socket code is the cheaper dependency.

`screendump` is here for one reason: **the framebuffer is the only proof a guest
reacted** (rule 9). A resumed clone that logs nothing wrong and shows a black
screen is a broken clone, and only this call can tell the difference.
"""

from __future__ import annotations

import json
import socket
import struct
from pathlib import Path


class QMPError(RuntimeError):
    pass


class QMP:
    def __init__(self, path, timeout: float = 10.0):
        self.path = str(path)
        self.timeout = timeout
        self._sock = None
        self._file = None

    def __enter__(self) -> QMP:
        self.connect()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def connect(self) -> None:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        try:
            sock.connect(self.path)
        except OSError as exc:
            raise QMPError(f"QMP {self.path}: {exc}") from exc
        self._sock = sock
        self._file = sock.makefile("rw", encoding="utf-8", newline="\n")
        self._read()  # the greeting
        self.execute("qmp_capabilities")

    def close(self) -> None:
        for handle in (self._file, self._sock):
            try:
                if handle:
                    handle.close()
            except OSError:
                pass
        self._file = self._sock = None

    def _read(self) -> dict:
        while True:
            line = self._file.readline()
            if not line:
                raise QMPError(f"QMP {self.path}: connection closed")
            msg = json.loads(line)
            if "event" in msg:
                continue
            return msg

    def execute(self, command: str, **args) -> dict:
        payload = {"execute": command}
        if args:
            payload["arguments"] = args
        self._file.write(json.dumps(payload) + "\n")
        self._file.flush()
        reply = self._read()
        if "error" in reply:
            raise QMPError(f"QMP {command}: {reply['error'].get('desc', reply['error'])}")
        return reply.get("return", {})

    def status(self) -> str:
        return str(self.execute("query-status").get("status", "unknown"))

    def resume(self) -> None:
        self.execute("cont")

    def pause(self) -> None:
        self.execute("stop")

    def screendump(self, out: Path) -> Path:
        """A PPM of the live framebuffer. QEMU is handed the open file (add-fd):
        a confined one has no path to `out`. The command returns once it is written."""
        out = Path(out)
        with open(out, "wb") as f:
            rights = (socket.SOL_SOCKET, socket.SCM_RIGHTS, struct.pack("i", f.fileno()))
            self._sock.sendmsg([b'{"execute":"add-fd"}\n'], [rights])
            reply = self._read()
        if "error" in reply:
            raise QMPError(f"QMP add-fd: {reply['error'].get('desc', reply['error'])}")
        fdset = reply["return"]["fdset-id"]
        try:
            self.execute("screendump", filename=f"/dev/fdset/{fdset}")
        finally:
            self.execute("remove-fd", **{"fdset-id": fdset})
        if out.stat().st_size == 0:
            raise QMPError(f"screendump produced nothing at {out}")
        return out
