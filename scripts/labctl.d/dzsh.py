"""labctl exec over a second line of SIMH's DZ11 (exec_kind "dz_sh"): vax43bsd.

The simulator's terminal multiplexer listens on a TCP port inside the station's
container and gives each caller the next free line, so the visitor's line is not
touched. The port has no path from labhost but the container's own network
namespace, which only root can enter: that is the lock, as root has no password
in 4.3BSD. One call is one login; `who` in the guest shows it while it lasts.
After the login the line is driven like any serial line with a shell on it
(serialsh.py). The contract: docs/lab/EXEC-CHANNEL-SPEC.md.

Runs alone as well, for a rehearsal without a container:
    dzsh.py [--timeout S] <pidfile, or - for this namespace> <port> "<cmd>"
"""

from __future__ import annotations

import os
import re
import socket
import sys
import threading
import time

import serialsh
from serialsh import DEFAULT_TIMEOUT, RC_CHANNEL, ChannelError, finish

LOGIN_TIMEOUT = 40.0
HANG_UP = "kill -9 $$\n"  # this sh, when interactive, ignores exit


def _connect(pidfile: str, port: int) -> socket.socket:
    if pidfile == "-":
        return socket.create_connection(("127.0.0.1", port), 10)
    with open(pidfile) as fh:
        netns = f"/proc/{int(fh.read())}/ns/net"
    got: list[socket.socket | OSError] = []

    def inside() -> None:
        # setns() is per thread, and this one ends here.
        try:
            with open(netns) as ns:
                os.setns(ns.fileno(), os.CLONE_NEWNET)
            got.append(socket.create_connection(("127.0.0.1", port), 10))
        except OSError as err:
            got.append(err)

    t = threading.Thread(target=inside)
    t.start()
    t.join()
    if isinstance(got[0], OSError):
        raise got[0]
    return got[0]


class Telnet:
    """The socket without telnet's negotiation, which SIMH only announces."""

    def __init__(self, sock: socket.socket) -> None:
        self.sock = sock
        self.tail = b""

    def recv(self, size: int) -> bytes:
        while True:
            chunk = self.sock.recv(size)
            if not chunk:
                return b""
            data = self.tail + chunk
            cut = re.search(rb"\xff(?:[\xfb-\xfe])?$", data)
            self.tail = data[cut.start() :] if cut else b""
            data = re.sub(rb"\xff[\xfb-\xfe].", b"", data[: cut.start()] if cut else data, flags=re.S)
            if data:
                return data.replace(b"\0", b"")

    def __getattr__(self, name: str):
        return getattr(self.sock, name)


class DzLine(serialsh.Line):
    def __init__(self, pidfile: str, port: int, user: str) -> None:
        self.s = Telnet(_connect(pidfile, port))
        self.buf = b""
        self._login(user)

    def _login(self, user: str) -> None:
        deadline = time.monotonic() + LOGIN_TIMEOUT
        # getty printed its banner at boot, to nobody; a CR makes it say it again.
        n = 0
        while True:
            n += 1
            self.send("\r")
            if self.wait(rb"login: $", 3.0):
                break
            if n % 2 == 0:
                self.send(f"\x03\n{HANG_UP}")  # a shell whose caller was killed
            if time.monotonic() > deadline:
                raise ChannelError("no login prompt on the line")
        time.sleep(0.3)
        self.buf = b""
        self.send(user + "\r")
        # The motd, then csh's prompt. A password prompt means a changed guest.
        m = self.wait(rb"[#%$] $|Password:", LOGIN_TIMEOUT)
        if not m or m.group() == b"Password:":
            raise ChannelError("the login did not reach a shell")
        # Bare sh, no echo, and ^C as the interrupt: serialsh.py's terms.
        self.send("exec /bin/sh\r")
        self.send("PS1= PS2=; stty -echo -tabs intr '^c' kill '^u'\n")
        time.sleep(0.5)


def run(pidfile: str, port: int, user: str, cmd: str, timeout: float = DEFAULT_TIMEOUT) -> tuple[int, bytes, str]:
    line = None
    try:
        line = DzLine(pidfile, port, user)
        result = serialsh.run_on(line, cmd, timeout)
        line.send(HANG_UP)
        line.wait(rb"login: ", 3.0)  # getty is back before the line is let go
        return result
    except (OSError, ValueError, ChannelError) as err:
        return RC_CHANNEL, b"", str(err)
    finally:
        if line:
            line.s.close()


def main(argv: list[str]) -> int:
    timeout = DEFAULT_TIMEOUT
    if argv[:1] == ["--timeout"]:
        timeout, argv = float(argv[1]), argv[2:]
    if len(argv) != 3:
        sys.stderr.write('usage: dzsh.py [--timeout S] <pidfile|-> <port> "<cmd>"\n')
        return 2
    return finish(run(argv[0], int(argv[1]), "root", argv[2], timeout))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
