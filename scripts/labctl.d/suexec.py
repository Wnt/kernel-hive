"""labctl exec over a telnetd that refuses root: log in as a user, then su (exec_kind "telnet_su").

nextstep is the one station of this kind: NeXTSTEP 3.3 answers telnet on the
retronet, and root may not log in on a
pseudo-terminal. Nothing was added to the guest, so its checkpoint is untouched.

There is a tty in the way, so the command goes in as pieces of a quoted shell
string, each acknowledged before the next: a BSD tty drops what passes 255
characters. It then runs in a /bin/sh of its own (an interactive one
would print the pid of a background child), stdin empty, the exit code in a marker
line as in shexec.py. Faults are 124 and 125,
as docs/lab/EXEC-CHANNEL-SPEC.md wants.
"""

from __future__ import annotations

import re
import socket
import time
import uuid

from shexec import CONNECT_TIMEOUT, DEFAULT_TIMEOUT, RC_CHANNEL, RC_TIMEOUT, ChannelError, parse

IAC, DONT, DO, WONT, WILL, SB, SE = 255, 254, 253, 252, 251, 250, 240
PIECE = 60  # characters; every one may grow to four ('\'') and still fit a tty line


class Session:
    def __init__(self, host: str, port: int):
        self.s = socket.create_connection((host, port), CONNECT_TIMEOUT)
        self.raw = b""
        self.buf = b""

    def close(self) -> None:
        self.s.close()

    def send(self, line: str) -> None:
        self.s.sendall(line.encode().replace(b"\xff", b"\xff\xff").replace(b"\n", b"\r\n") + b"\r\n")

    def feed(self, data: bytes) -> None:
        """Telnet options out (all refused), text into buf; an unfinished sequence waits in raw."""
        self.raw += data
        while self.raw:
            i = self.raw.find(b"\xff")
            if i != 0:
                end = len(self.raw) if i < 0 else i
                self.buf += self.raw[:end].replace(b"\0", b"")
                self.raw = self.raw[end:]
                continue
            if len(self.raw) < 2:
                return
            cmd = self.raw[1]
            size = 2
            if cmd == IAC:
                self.buf += b"\xff"
            elif cmd in (DO, DONT, WILL, WONT):
                if len(self.raw) < 3:
                    return
                size = 3
                if cmd in (DO, WILL):
                    self.s.sendall(bytes([IAC, WONT if cmd == DO else DONT, self.raw[2]]))
            elif cmd == SB:
                end = self.raw.find(bytes([IAC, SE]))
                if end < 0:
                    return
                size = end + 2
            self.raw = self.raw[size:]

    def more(self, deadline: float) -> None:
        left = deadline - time.monotonic()
        if left <= 0:
            raise socket.timeout
        self.s.settimeout(left)
        data = self.s.recv(65536)
        if not data:
            raise ChannelError("the guest closed the connection")
        self.feed(data)

    def expect(self, pattern: bytes, seconds: float, what: str) -> bytes:
        """The text up to and including the first match, taken off the buffer."""
        deadline = time.monotonic() + seconds
        while not (m := re.search(pattern, self.buf)):
            try:
                self.more(deadline)
            except socket.timeout:
                raise ChannelError(f"no {what}; the guest said {self.buf[-120:]!r}") from None
        got, self.buf = self.buf[: m.end()], self.buf[m.end() :]
        return got

    def settle(self, quiet: float = 1.0) -> None:
        """csh prints its termcap warning AFTER the first prompt and drops what was typed before it."""
        while True:
            try:
                self.more(time.monotonic() + quiet)
            except socket.timeout:
                self.buf = b""
                return

    def become_root(self, user: str) -> None:
        self.expect(rb"ogin: *$", 40, "login prompt")
        self.send(user)
        if b"assword" in self.expect(rb"(assword: *$|[\w:.-]+[%#$>] )", 40, "shell"):
            self.send("")
            self.expect(rb"[\w:.-]+[%#$>] ", 40, "shell")
        self.settle()
        self.send("su")
        if b"assword" in self.expect(rb"(assword: *$|# )", 40, "answer from su"):
            self.send("")
            self.expect(rb"# ", 40, "root shell")
        self.settle()
        # The quotes keep the echo of this line from matching.
        self.send("exec /bin/sh")
        self.send("stty -echo tabs; PS1=; PS2=; export PS1; echo KH''RDY `whoami`")
        if b"root" not in self.expect(rb"KHRDY[^\n]*\n", 20, "answer from /bin/sh"):
            raise ChannelError("su did not give a root shell")


def pieces(cmd: str) -> list[str]:
    """Shell lines that build the command in $KHC, whatever is in it."""
    out = ["KHC="]
    for i in range(0, len(cmd), PIECE):
        out.append('KHC="$KHC"\'' + cmd[i : i + PIECE].replace("'", "'\\''") + "'")
    return out


def run(host: str, port: int, user: str, cmd: str, timeout: float = DEFAULT_TIMEOUT) -> tuple[int, bytes, str]:
    """(exit code, output, diagnosis), as shexec.run."""
    mark = "KHX_" + uuid.uuid4().hex[:12] + "_"
    begin = "KHB_" + mark[4:]
    started = False
    session = None
    try:
        session = Session(host, port)
        session.become_root(user)
        for n, line in enumerate(pieces(cmd)):
            session.send(f"{line}; echo KH''OK{n}.")
            session.expect(rb"KHOK%d\.\r*\n" % n, 20, "acknowledgement")
        session.buf = b""
        # In two halves, or an echo that stty did not stop would match.
        session.send(
            f"echo {begin[:8]}''{begin[8:]}; /bin/sh -c \"$KHC\" </dev/null 2>&1; "
            f"KHR=$?; echo ''; echo {mark[:8]}''{mark[8:]}$KHR; exit"
        )
        started = True
        deadline = time.monotonic() + timeout
        while True:
            # A prompt can still be under way: the output starts after the first marker.
            done = parse(session.buf.replace(b"\r", b"").partition(begin.encode() + b"\n")[2], mark)
            if done:
                return done[1], done[0], ""
            session.more(deadline)
    except socket.timeout:
        if started:
            out = session.buf.replace(b"\r", b"").partition(begin.encode() + b"\n")[2]
            return RC_TIMEOUT, out, f"no exit after {timeout:.0f} s; the command may still be running"
        return RC_CHANNEL, b"", f"{host}:{port}: no connection"
    except (ChannelError, OSError) as err:
        return RC_CHANNEL, b"", f"{host}:{port}: {err}"
    finally:
        if session:
            session.close()
