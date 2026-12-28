"""labctl exec over a root /bin/sh behind a TCP port (exec_kind "sh_tcp").

The guest side is ten lines of shell that inetd starts, one process per call
(streamhost/guest-agents/unix-inetd/kh-exec.sh). There is no login, no tty and
no echo, so output is 8-bit clean and nothing depends on the guest's prompt:

    host:  <token>\n                 guest: KHX1\n
    host:  the command, framed       guest: output, then the marker and $?

The token comes from the box-side registry/local.env (EXEC_TOKEN_<ID>), never
from the committed registry. The contract every channel keeps, and why the port
is reachable from labhost only: docs/lab/EXEC-CHANNEL-SPEC.md.

Runs alone as well, for a clone or a rehearsal:
    KH_EXEC_TOKEN=... shexec.py [--timeout S] [--line] <host> <port> "<cmd>"
"""

from __future__ import annotations

import os
import re
import socket
import sys
import time
import uuid

HELLO = b"KHX1\n"
CONNECT_TIMEOUT = 25.0
DEFAULT_TIMEOUT = 120.0
RC_TIMEOUT = 124
RC_CHANNEL = 125
LOCAL_ENV = os.environ.get("LABCTL_LOCAL_ENV", "/data/kernel-hive/registry/local.env")


class ChannelError(RuntimeError):
    """The command was not run, or its result is unknown."""


def token_for(station: str, path: str = LOCAL_ENV) -> str:
    override = os.environ.get("KH_EXEC_TOKEN")
    if override:
        return override
    key = "EXEC_TOKEN_" + re.sub(r"[^A-Z0-9]", "_", station.upper())
    try:
        with open(path, errors="replace") as fh:
            for line in fh:
                name, sep, value = line.strip().partition("=")
                if sep and name == key:
                    return value.strip().strip("\"'")
    except OSError as err:
        raise ChannelError(f"cannot read {path}: {err}") from err
    raise ChannelError(f"no {key} in {path}")


def frame(cmd: str, mark: str) -> bytes:
    """The script the guest's shell reads.

    eval in a subshell: a bare `exit 3`, a syntax error or a `cd` ends with that
    subshell, and the marker line still runs. The empty echo ends a last output
    line that has no newline; parse() takes exactly that newline off again.
    """
    quoted = "'" + cmd.replace("'", "'\\''") + "'"
    return (f"KHC={quoted}\n(eval \"$KHC\") </dev/null 2>&1\nKHR=$?; echo ''; echo {mark}$KHR\nexit 0\n").encode()


def line_frame(cmd: str, mark: str) -> bytes:
    """One line for a guest agent that is no shell (OS/2: guest-agents/os2/khexec.c)."""
    if "\n" in cmd or "\r" in cmd:
        raise ChannelError("the command must be one line")
    return f"{mark} {cmd}\n".encode()


def parse(buf: bytes, mark: str) -> tuple[bytes, int] | None:
    m = re.search(rb"\n" + mark.encode() + rb"(\d+)\r?\n", buf)
    return (buf[: m.start()], int(m.group(1))) if m else None


def _connect(host: str, port: int, token: str) -> socket.socket:
    """A guest that just woke may need a few seconds before it answers."""
    deadline = time.monotonic() + CONNECT_TIMEOUT
    last = "no attempt"
    while time.monotonic() < deadline:
        s = None
        try:
            s = socket.create_connection((host, port), 5)
            s.settimeout(10)
            s.sendall(token.encode() + b"\n")
            got = b""
            while not got.endswith(HELLO):
                chunk = s.recv(64)
                if not chunk:
                    raise ChannelError("the guest closed the connection before the greeting (wrong token?)")
                got += chunk
            return s
        except OSError as err:
            last = str(err)
        except ChannelError as err:
            last = str(err)
        if s is not None:
            s.close()
        time.sleep(1.5)
    raise ChannelError(f"{host}:{port}: {last}")


def run(
    host: str, port: int, token: str, cmd: str, timeout: float = DEFAULT_TIMEOUT, framer=frame
) -> tuple[int, bytes, str]:
    """(exit code, output, diagnosis). The diagnosis is empty when the command ran."""
    mark = "KHX_" + uuid.uuid4().hex + "_"
    try:
        script = framer(cmd, mark)
        s = _connect(host, port, token)
    except ChannelError as err:
        return RC_CHANNEL, b"", str(err)
    buf = bytearray()
    deadline = time.monotonic() + timeout
    with s:
        try:
            s.sendall(script)
            while True:
                done = parse(bytes(buf[-4096:]), mark)
                if done:
                    whole = parse(bytes(buf), mark)
                    return whole[1], whole[0], ""
                left = deadline - time.monotonic()
                if left <= 0:
                    return RC_TIMEOUT, bytes(buf), f"no exit after {timeout:.0f} s; the command may still be running"
                s.settimeout(left)
                chunk = s.recv(65536)
                if not chunk:
                    return RC_CHANNEL, bytes(buf), "the connection closed before the command ended"
                buf += chunk
        except socket.timeout:
            return RC_TIMEOUT, bytes(buf), f"no exit after {timeout:.0f} s; the command may still be running"
        except OSError as err:
            return RC_CHANNEL, bytes(buf), str(err)


def finish(result: tuple[int, bytes, str]) -> int:
    code, out, diag = result
    sys.stdout.buffer.write(out)
    sys.stdout.flush()
    if diag:
        sys.stderr.write("labctl exec: " + diag + "\n")
    return code


def main(argv: list[str]) -> int:
    timeout = DEFAULT_TIMEOUT
    if argv[:1] == ["--timeout"]:
        timeout, argv = float(argv[1]), argv[2:]
    framer = frame
    if argv[:1] == ["--line"]:
        framer, argv = line_frame, argv[1:]
    if len(argv) != 3:
        sys.stderr.write('usage: KH_EXEC_TOKEN=... shexec.py [--timeout S] [--line] <host> <port> "<cmd>"\n')
        return 2
    return finish(run(argv[0], int(argv[1]), token_for("clone"), argv[2], timeout, framer))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
