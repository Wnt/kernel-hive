"""labctl exec over a root shell that waits on the guest's serial line
(exec_kind "serial_sh"): for a guest without a network.

The launcher exposes COM1 as `<dir>/serial.sock`, and the guest's own startup
keeps a plain /bin/sh on that line. There is no login and no prompt. The socket
is the lock: only root on labhost can open it.

The line is a tty, so a command goes over in short pieces, each acknowledged
before the next (a 1990s tty queue holds 256 characters). Markers are typed with
a quote inside (KH''B), so an echo of the typed line never looks like one.
The contract every channel keeps: docs/lab/EXEC-CHANNEL-SPEC.md.

Runs alone as well, for a rehearsal:
    serialsh.py [--timeout S] <dir with serial.sock> "<cmd>"
"""

from __future__ import annotations

import os
import re
import socket
import sys
import time
import uuid

DEFAULT_TIMEOUT = 120.0
SYNC_TIMEOUT = 25.0
ACK_TIMEOUT = 10.0
PIECE = 100
RC_TIMEOUT = 124
RC_CHANNEL = 125


class ChannelError(RuntimeError):
    """The command was not run, or its result is unknown."""


def pieces(cmd: str, size: int = PIECE) -> list[str]:
    """Shell-quoted parts of cmd; joined by the shell they are cmd again."""
    parts, cur = [], ""
    for ch in cmd:
        cur += "'\\''" if ch == "'" else ch
        if len(cur) >= size:
            parts.append(cur)
            cur = ""
    if cur or not parts:
        parts.append(cur)
    return ["'" + p + "'" for p in parts]


class Line:
    def __init__(self, path: str) -> None:
        # QEMU serves one client, and lets go of the last one only when the guest
        # has read what that one sent.
        deadline = time.monotonic() + SYNC_TIMEOUT
        while True:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.s.settimeout(5)
            try:
                self.s.connect(path)
                break
            except OSError as err:
                self.s.close()
                if time.monotonic() > deadline or isinstance(err, FileNotFoundError):
                    raise ChannelError(f"{path}: {err}") from err
                time.sleep(1)
        self.buf = b""

    def send(self, text: str) -> None:
        self.s.settimeout(10)
        self.s.sendall(text.encode())

    def wait(self, pattern: bytes, timeout: float) -> re.Match[bytes] | None:
        """The first match in what has arrived; None when the time is up."""
        rx = re.compile(pattern)
        deadline = time.monotonic() + timeout
        while True:
            m = rx.search(self.buf)
            left = deadline - time.monotonic()
            if m or left <= 0:
                return m
            self.s.settimeout(left)
            try:
                chunk = self.s.recv(65536)
            except socket.timeout:
                return None
            if not chunk:
                raise ChannelError("the serial line closed")
            self.buf += chunk

    def ask(self, line: str, tag: str, timeout: float) -> bool:
        """Send one line, and wait until the shell has run it."""
        self.buf = b""
        self.send(f"{line}\necho KH''{tag}\n")
        return self.wait(rb"KH" + tag.encode() + rb"\r?\n", timeout) is not None


def _sync(line: Line, ident: str) -> None:
    """A guest that just woke, or a shell init has just restarted, needs a moment.

    The interrupt drops half a line left by a caller that was killed."""
    deadline = time.monotonic() + SYNC_TIMEOUT
    n = 0
    while time.monotonic() < deadline:
        n += 1
        if line.ask("KHC=", f"S{n}_{ident}", 3.0):
            return
        if n == 2:
            line.send("\x03\n")
    raise ChannelError("no shell answers on the serial line")


def _settle(line: Line, ident: str) -> None:
    """A guest that catches up after a pause loses characters of a long line for a few
    seconds (A/UX). Go on when two long lines in a row have come through whole."""
    deadline = time.monotonic() + SYNC_TIMEOUT
    n = good = 0
    while good < 2 and time.monotonic() < deadline:
        n += 1
        good = good + 1 if line.ask(f"KHC=$KHC'{'x' * PIECE}'", f"L{n}_{ident}", 2.0) else 0
        if not good:
            line.send("\x03\n")


def _give(line: Line, ident: str, cmd: str) -> None:
    """Put cmd into $KHC. Nothing of it runs yet, so a lost piece only means: from the start."""
    for t in range(3):
        if line.ask("KHC=", f"C{t}_{ident}", ACK_TIMEOUT) and all(
            line.ask(f"KHC=$KHC{part}", f"P{t}_{i}_{ident}", ACK_TIMEOUT) for i, part in enumerate(pieces(cmd))
        ):
            return
        line.send("\x03\n")
    raise ChannelError("the serial line dropped a piece of the command; it was not run")


def run(station_dir: str, cmd: str, timeout: float = DEFAULT_TIMEOUT) -> tuple[int, bytes, str]:
    """(exit code, output, diagnosis). The diagnosis is empty when the command ran."""
    try:
        line = Line(os.path.join(station_dir, "serial.sock"))
    except (OSError, ChannelError) as err:
        return RC_CHANNEL, b"", str(err)
    try:
        return run_on(line, cmd, timeout)
    finally:
        line.s.close()


def run_on(line: Line, cmd: str, timeout: float) -> tuple[int, bytes, str]:
    ident = uuid.uuid4().hex[:12]
    out = b""
    try:
        _sync(line, ident)
        _settle(line, ident)
        _give(line, ident, cmd)
        line.buf = b""
        # eval in a subshell: `exit 3`, a syntax error or a `cd` ends with it.
        # The empty echo ends a last line that has no newline; it is cut off again.
        line.send(f"echo KH''B_{ident}; (eval \"$KHC\") </dev/null 2>&1; KHR=$?; echo; echo KH''E_{ident}_$KHR\n")
        begin = line.wait(rb"KHB_" + ident.encode() + rb"\r?\n", ACK_TIMEOUT)
        if not begin:
            raise ChannelError("the command did not start")
        end = line.wait(rb"\r?\nKHE_" + ident.encode() + rb"_(\d+)\r?\n", timeout)
        out = line.buf[begin.end() : end.start() if end else None].replace(b"\r\n", b"\n")
        if end:
            return int(end.group(1)), out, ""
        # One shell serves every call: a command left running would hold the line.
        line.send("\x03")
        return RC_TIMEOUT, out, f"no exit after {timeout:.0f} s; interrupted"
    except (OSError, ChannelError) as err:
        return RC_CHANNEL, out, str(err)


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
        sys.stderr.write('usage: serialsh.py [--timeout S] <dir with serial.sock> "<cmd>"\n')
        return 2
    return finish(run(argv[0], argv[1], timeout))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
