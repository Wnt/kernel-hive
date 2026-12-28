"""labctl exec over QEMU's guest agent on a virtio-serial port (exec_kind "qga").

The agent of a Windows guest runs a program, but it cannot carry a command line:
it escapes every quote as \\", which cmd.exe does not understand. It also reports
no exit while a child in the background holds the output pipe. So the command
goes in as a file, a first cmd.exe hands it to a second one through a variable,
and the output comes back as a file. Both are deleted at the end of the call.

The station DIRECTORY is the address (<dir>/qga.sock); no network and no token:
only root on labhost can open the socket. Contract: docs/lab/EXEC-CHANNEL-SPEC.md.

Runs alone as well:  qgaexec.py [--timeout S] <station dir> "<cmd>"
"""

from __future__ import annotations

import base64
import json
import os
import socket
import sys
import time
import uuid

CONNECT_TIMEOUT = 25.0
CALL_TIMEOUT = 30.0
DEFAULT_TIMEOUT = 120.0
RC_TIMEOUT = 124
RC_CHANNEL = 125
MAX_COMMAND = 1000  # `set /p` reads 1023 characters
TEMP = "C:\\Windows\\Temp\\khx-"


class ChannelError(RuntimeError):
    """The command was not run, or its result is unknown."""


class Agent:
    """One client at a time: QEMU answers a second one when the first has left."""

    def __init__(self, path: str):
        self.sock = socket.socket(socket.AF_UNIX)
        self.buf = b""
        self.sock.settimeout(CONNECT_TIMEOUT)
        try:
            self.sock.connect(path)
            self._sync()
        except (OSError, ChannelError) as err:
            self.sock.close()
            raise ChannelError(f"{path}: no guest agent ({err}); is another client using it?") from err

    def _line(self, deadline: float) -> bytes:
        while b"\n" not in self.buf:
            left = deadline - time.monotonic()
            if left <= 0:
                raise ChannelError("no answer from the agent")
            self.sock.settimeout(left)
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ChannelError("the agent's line closed")
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return line

    def _send(self, verb: str, args: dict) -> None:
        self.sock.sendall(json.dumps({"execute": verb, "arguments": args}).encode() + b"\n")

    def _sync(self) -> None:
        """0xFF ends whatever an earlier client left half said; skip its answers."""
        token = uuid.uuid4().int % 2**31
        self.sock.sendall(b"\xff")
        self._send("guest-sync-delimited", {"id": token})
        deadline = time.monotonic() + CONNECT_TIMEOUT
        while True:
            line = self._line(deadline).rpartition(b"\xff")[2]
            try:
                if json.loads(line).get("return") == token:
                    return
            except ValueError:
                pass

    def call(self, verb: str, **args):
        self._send(verb, args)
        try:
            answer = json.loads(self._line(time.monotonic() + CALL_TIMEOUT))
        except ValueError as err:
            raise ChannelError(f"{verb}: not JSON") from err
        if "return" not in answer:
            raise ChannelError(f"{verb}: {answer.get('error', {}).get('desc', answer)}")
        return answer["return"]

    def write(self, path: str, data: bytes) -> None:
        handle = self.call("guest-file-open", path=path, mode="wb")
        try:
            self.call("guest-file-write", handle=handle, **{"buf-b64": base64.b64encode(data).decode()})
        finally:
            self.call("guest-file-close", handle=handle)

    def read(self, path: str) -> bytes:
        handle = self.call("guest-file-open", path=path, mode="rb")
        out = b""
        try:
            while True:
                part = self.call("guest-file-read", handle=handle, count=1 << 20)
                out += base64.b64decode(part["buf-b64"])
                if part["eof"] or not part["count"]:
                    return out
        finally:
            self.call("guest-file-close", handle=handle)

    def cmd(self, line: str, timeout: float) -> int | None:
        """Exit code of `cmd.exe /c <line>`; None when it has not ended in time.
        The line must hold no quote (see the top of this file)."""
        pid = self.call("guest-exec", path="cmd.exe", arg=["/d", "/v:on", "/s", "/c", line])["pid"]
        deadline = time.monotonic() + timeout
        pause = 0.05
        while True:
            status = self.call("guest-exec-status", pid=pid)
            if status["exited"]:
                # The agent files a code of 0xC0000000 or more under "signal".
                return status.get("exitcode", status.get("signal", 0))
            if time.monotonic() > deadline:
                return None
            time.sleep(pause)
            pause = min(pause * 2, 1.0)


def run(station_dir: str, cmd: str, timeout: float = DEFAULT_TIMEOUT) -> tuple[int, bytes, str]:
    """(exit code, output, diagnosis). The diagnosis is empty when the command ran."""
    text = cmd.encode()
    if len(text) > MAX_COMMAND or "\n" in cmd or "\r" in cmd:
        return RC_CHANNEL, b"", f"the command must be one line of at most {MAX_COMMAND} bytes"
    name = TEMP + uuid.uuid4().hex[:12]
    agent = None
    try:
        agent = Agent(os.path.join(station_dir, "qga.sock"))
        # A file that a child of an earlier call still holds stays until it ends.
        agent.cmd(f"del /q {TEMP}* 2>nul", CALL_TIMEOUT)
        agent.write(name + ".in", b'"' + text + b'"\r\n')
        code = agent.cmd(f"set /p KHC=<{name}.in&cmd /d /s /c !KHC! >{name}.out 2>&1 <nul", timeout)
        out = agent.read(name + ".out")
        if code is None:
            return RC_TIMEOUT, out, f"no exit after {timeout:.0f} s; the command may still be running"
        agent.cmd(f"del /q {TEMP}* 2>nul", CALL_TIMEOUT)
        # A process code has 8 bits on this side; a failure must not become 0.
        return (code & 0xFF) or (1 if code else 0), out, ""
    except (ChannelError, OSError, KeyError) as err:
        return RC_CHANNEL, b"", str(err) or type(err).__name__
    finally:
        if agent:
            agent.sock.close()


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
    if len(argv) != 2:
        sys.stderr.write('usage: qgaexec.py [--timeout S] <station dir> "<cmd>"\n')
        return 2
    return finish(run(argv[0], argv[1], timeout))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
