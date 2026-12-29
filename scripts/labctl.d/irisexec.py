"""labctl exec over the serial console Iris serves (exec_kind "iris_serial").

The SGI stations run in Iris inside a container with a network namespace of its
own. Iris listens there, on 127.0.0.1:<exec_port>, and joins that socket to the
guest's console line, where IRIX runs a getty. The address is therefore the
station DIRECTORY (mame.pid names the emulator, and so the namespace) plus the
port, which differs per machine: on most the console is the first serial port,
on the Fuel it is the L1's.

One call is one login session: log in, replace root's csh with /bin/sh, run the
command between two markers, log out, wait for the getty's next prompt. Iris
lets any number of clients type on the line at once, so a lock keeps labctl to
one, and a console somebody else holds open is refused, not shared.

What the line does to text, and what is done about it:
  * it echoes and has a line-length limit: both off (`-echo -icanon`) before the
    command is sent, and the markers are typed split (KH""B) so an echo of them
    never matches;
  * it loses input that comes too fast: small pieces, paced;
  * it expands tabs and newlines on output: `-opost`, and CR LF is folded only if
    the marker line shows that this had no effect;
  * control characters mean something to it: a command that has any is refused.

The contract: docs/lab/EXEC-CHANNEL-SPEC.md. Runs alone as well, for a clone:
    irisexec.py [--timeout S] <station dir> <port | -> "<cmd>"
With "-" the line is <station dir>/serial.sock (exec_kind "serial_login").
"""

from __future__ import annotations

import contextlib
import fcntl
import os
import re
import socket
import sys
import time
import uuid

from serialexec import _password
from shexec import RC_CHANNEL, RC_TIMEOUT, ChannelError, finish

DEFAULT_TIMEOUT = 120.0
LOCK_DIR = os.environ.get("LABCTL_LOCK_DIR", "/run/lock")
LOCK_WAIT = 30.0
# A guest that was just restored or woken can take long over its first answer.
PROMPT_WAIT = 60.0
LOGIN_WAIT = 40.0
LOGOUT_WAIT = 10.0
CHUNK, PACE = 48, 0.03
QUIET = 0.5  # this long without a byte: the guest has said what it had to say
HISTORY = "/.khexec"  # ksh's history: a file of our own, removed at the end

LOGIN = re.compile(rb"(?<!Last )[Ll]ogin: ?$")  # "Last login: " can be all that has come
PASSWORD = re.compile(rb"[Pp]assword: ?$")
TERM = re.compile(rb"TERM = [^\r\n]*$")
SHELL = re.compile(rb"[#%$>] ?$")
TELNET = re.compile(rb"\xff(?:\xff|[\xfb-\xfe].|[^\xfb-\xff])", re.S)
TELNET_PART = re.compile(rb"\xff[\xfb-\xfe]?$")


def emulator_pid(station_dir: str) -> int:
    path = os.path.join(station_dir, "mame.pid")
    try:
        with open(path) as fh:
            return int(fh.read().strip())
    except (OSError, ValueError) as err:
        raise ChannelError(f"no emulator: {path}: {err}") from err


def other_client(pid: int, port: int) -> bool:
    """Is a TCP connection to the console open already?"""
    local = f"0100007F:{port:04X}"
    with open(f"/proc/{pid}/net/tcp") as fh:
        rows = [line.split() for line in fh.readlines()[1:]]
    return any(row[1] == local and row[3] == "01" for row in rows)


def connect(station_dir: str, port: int) -> socket.socket:
    """A socket made inside the emulator's network namespace stays in it."""
    pid = emulator_pid(station_dir)
    try:
        with open("/proc/self/ns/net") as ours, open(f"/proc/{pid}/ns/net") as theirs:
            if os.fstat(ours.fileno()).st_ino == os.fstat(theirs.fileno()).st_ino:
                raise ChannelError(f"pid {pid} is not in a container: stale mame.pid?")
            if other_client(pid, port):
                raise ChannelError("another client holds the console")
            os.setns(theirs.fileno(), os.CLONE_NEWNET)
            try:
                return socket.create_connection(("127.0.0.1", port), 5)
            finally:
                os.setns(ours.fileno(), os.CLONE_NEWNET)
    except OSError as err:
        raise ChannelError(f"console port {port} of pid {pid}: {err}") from err


def connect_unix(station_dir: str, port: int | None) -> socket.socket:
    """exec_kind "serial_login": the same getty behind QEMU's serial.sock (HP-UX, c3700)."""
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(5)
    try:
        sock.connect(os.path.join(station_dir, "serial.sock"))
    except OSError as err:
        sock.close()
        raise ChannelError(f"serial.sock: {err}") from err
    return sock


@contextlib.contextmanager
def one_client(station_dir: str):
    name = os.path.basename(os.path.abspath(station_dir))
    try:
        fh = open(os.path.join(LOCK_DIR, f"kh-iris-exec-{name}.lock"), "w")
    except OSError as err:
        raise ChannelError(f"lock: {err}") from err
    with fh:
        deadline = time.monotonic() + LOCK_WAIT
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError as err:
                if time.monotonic() > deadline:
                    raise ChannelError("another labctl exec holds the console") from err
                time.sleep(0.2)
        yield


class Console:
    def __init__(self, sock: socket.socket) -> None:
        self.s = sock
        self.raw = b""
        self.buf = bytearray()

    def pump(self, wait: float) -> bool:
        """Read once. False when nothing came within `wait` seconds."""
        self.s.settimeout(max(wait, 0.01))
        try:
            chunk = self.s.recv(65536)
        except socket.timeout:
            return False
        if not chunk:
            raise ChannelError("the emulator closed the console")
        self.raw += chunk
        part = TELNET_PART.search(self.raw)
        # An odd run of 0xff at the end is a cut-off sequence, an even one is data.
        cut = part.start() if part and not self._escaped(part.start()) else len(self.raw)
        data, self.raw = self.raw[:cut], self.raw[cut:]
        self.buf += TELNET.sub(lambda m: b"\xff" if m.group() == b"\xff\xff" else b"", data)
        return True

    def _escaped(self, at: int) -> bool:
        run = 0
        while at > run and self.raw[at - run - 1] == 0xFF:
            run += 1
        return run % 2 == 1

    def settle(self, limit: float = 5.0) -> None:
        end = time.monotonic() + limit
        while time.monotonic() < end and self.pump(QUIET):
            pass

    def wait(self, patterns: tuple[re.Pattern[bytes], ...], limit: float) -> re.Pattern[bytes] | None:
        end = time.monotonic() + limit
        while True:
            tail = bytes(self.buf[-256:])
            for pattern in patterns:
                if pattern.search(tail):
                    return pattern
            left = end - time.monotonic()
            if left <= 0:
                return None
            self.pump(min(left, 0.5))

    def type(self, text: str) -> None:
        data = text.encode("ascii")
        self.s.settimeout(10)
        for at in range(0, len(data), CHUNK):
            self.s.sendall(data[at : at + CHUNK])
            time.sleep(PACE)

    def line(self, text: str = "") -> None:
        self.buf.clear()
        self.type(text + "\r")


def reach_login(con: Console) -> None:
    """Get the getty's prompt, ending a session an interrupted call left behind."""
    end = time.monotonic() + PROMPT_WAIT
    silent = 0
    while time.monotonic() < end:
        con.line()
        seen = con.wait((LOGIN, PASSWORD, TERM, SHELL), 4.0)
        con.settle()
        if seen is None:
            silent += 1
            if silent % 4 == 0:
                con.type("\x03")  # a command that never ended may hold the line
        elif LOGIN.search(con.buf[-256:]):
            return
        elif seen is SHELL:
            con.line("exit")
            con.wait((LOGIN,), LOGOUT_WAIT)
    raise ChannelError("no login prompt on the console")


def log_in(con: Console, user: str, password: str) -> None:
    con.line(user)
    end = time.monotonic() + LOGIN_WAIT
    while True:
        seen = con.wait((PASSWORD, TERM, SHELL, LOGIN), end - time.monotonic())
        if seen is None:
            raise ChannelError(f"no shell after the login as {user}")
        if seen is PASSWORD:
            con.line(password)
        elif seen is TERM:
            con.line("vt100")
        elif seen is LOGIN:
            raise ChannelError(f"the guest refused the login as {user}")
        else:
            con.settle()  # a '#' in the message of the day is not a prompt
            if SHELL.search(con.buf[-256:]):
                return


def bourne_shell(con: Console) -> None:
    """root's shell is csh, which has no $?; the answer tells which one this is."""
    for attempt in range(4):
        con.line("exec /bin/sh" if attempt % 2 else f"exec env HISTFILE={HISTORY} /bin/sh")
        con.settle()
        mark = "KH" + uuid.uuid4().hex[:8]
        con.line(f'echo {mark[:4]}""{mark[4:]}$?')
        if con.wait((re.compile(mark.encode() + rb"\d+\s"),), 6.0):
            con.line("stty -echo -icanon min 1 time 0; PS1=; PS2=")
            con.settle()
            con.line("stty -opost intr '^C'")
            con.settle()
            return
        con.settle()
    raise ChannelError("no Bourne shell on the console")


def frame(cmd: str, mark: str) -> str:
    """A shell of its own runs the command: the one at the prompt is interactive and
    would report background jobs in the output. The empty echo is shexec.frame()'s."""
    quoted = "'" + cmd.replace("'", "'\\''").replace("\n", "\r") + "'"
    return (
        f'KHC={quoted}\recho KH""B{mark}; /bin/sh -c "$KHC" </dev/null 2>&1; KHR=$?; echo \'\'; echo KH""E{mark}$KHR.\r'
    )


def parse(buf: bytes, mark: str) -> tuple[bytes, int | None]:
    """(output so far, exit code or None while the command runs)."""
    begin = re.search(rb"KHB" + mark.encode() + rb"(\r*)\n", buf)
    if not begin:
        return b"", None
    out = buf[begin.end() :]
    if begin.group(1):
        out = re.sub(rb"\r+\n", b"\n", out)
    end = re.search(rb"\nKHE" + mark.encode() + rb"(\d+)\.", out)
    return (out[: end.start()], int(end.group(1))) if end else (out, None)


def log_out(con: Console) -> bool:
    con.line(f"rm -f {HISTORY}; exit")
    return con.wait((LOGIN,), LOGOUT_WAIT) is not None


def session(con: Console, user: str, password: str, cmd: str, timeout: float) -> tuple[int, bytes, str]:
    try:
        reach_login(con)
        log_in(con, user, password)
        bourne_shell(con)
    except (ChannelError, OSError) as err:
        return RC_CHANNEL, b"", str(err)
    mark = uuid.uuid4().hex
    end = time.monotonic() + timeout
    try:
        con.line()
        con.settle()
        con.buf.clear()
        con.type(frame(cmd, mark))
        tail = re.compile(rb"KHE" + mark.encode() + rb"\d+\.")
        if con.wait((tail,), end - time.monotonic()):
            out, code = parse(bytes(con.buf), mark)
            if code is None:
                return RC_CHANNEL, out, "the output came without its first marker"
            with contextlib.suppress(ChannelError, OSError):
                log_out(con)  # the result stands whatever happens to the line now
            return code, out, ""
        out = parse(bytes(con.buf), mark)[0]
        con.type("\x03")
        con.settle()
        state = "it was interrupted" if log_out(con) else "it still holds the console: reset the station"
        return RC_TIMEOUT, out, f"no exit after {timeout:.0f} s; {state}"
    except (ChannelError, OSError) as err:
        return RC_CHANNEL, parse(bytes(con.buf), mark)[0], str(err)


def run(
    station_dir: str, port: int | None, user: str, cmd: str, timeout: float = DEFAULT_TIMEOUT, dial=connect
) -> tuple[int, bytes, str]:
    """(exit code, output, diagnosis). The diagnosis is empty when the command ran."""
    if re.search(r"[^\t\n\x20-\x7e]", cmd):
        return RC_CHANNEL, b"", "the console carries printable ASCII, tabs and newlines only"
    try:
        with one_client(station_dir), dial(station_dir, port) as sock:
            return session(Console(sock), user, _password(station_dir), cmd, timeout)
    except ChannelError as err:
        return RC_CHANNEL, b"", str(err)


def main(argv: list[str]) -> int:
    timeout = DEFAULT_TIMEOUT
    if argv[:1] == ["--timeout"]:
        timeout, argv = float(argv[1]), argv[2:]
    if len(argv) != 3:
        sys.stderr.write('usage: irisexec.py [--timeout S] <station dir> <port | -> "<cmd>"\n')
        return 2
    if argv[1] == "-":
        return finish(run(argv[0], None, "root", argv[2], timeout, connect_unix))
    return finish(run(argv[0], int(argv[1]), "root", argv[2], timeout))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
