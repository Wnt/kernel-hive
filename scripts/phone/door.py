"""The exchange's one privileged step, in a process of its own.

The modem code reads bytes that guests wrote, so it runs as the user kh-phone with no
capabilities. The sockets it needs belong to other users (each station's emulator, the
printer's front end) and are made anew at every station start. `split()` therefore forks:
the parent keeps the service's rights and only opens the sockets that exchange.json names
and touches the wake leases; the child asks for one BY NAME and gets it connected.

Some connections outlive a restart of the service (`Kept`): the DataRover's emulator accepts one
only when the machine uses its telephone, two can wait, and a third is refused.
"""

from __future__ import annotations

import os
import pwd
import socket
import stat
import sys

TIMEOUT_S = 5.0


def connect(path: str) -> socket.socket:
    """Connect to the unix socket at `path`, following no symbolic link on the way."""
    at = os.open("/", os.O_PATH | os.O_DIRECTORY)
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        for part in path.strip("/").split("/"):
            down = os.open(part, os.O_PATH | os.O_NOFOLLOW, dir_fd=at)
            os.close(at)
            at = down
        if not stat.S_ISSOCK(os.fstat(at).st_mode):
            raise OSError(f"not a socket: {path}")
        s.settimeout(TIMEOUT_S)
        s.connect(f"/proc/self/fd/{at}")
        s.settimeout(None)
    except BaseException:
        s.close()
        raise
    finally:
        os.close(at)
    return s


class Kept:
    """Connections left with systemd, which hands them to the next exchange (sd_notify(3),
    FDSTORE). It drops one by itself when the machine at the other end is gone."""

    def __init__(self, names: set[str], env: dict[str, str]) -> None:
        self.names, self.notify = names, env.get("NOTIFY_SOCKET", "")
        self.found: dict[str, socket.socket] = {}
        if env.get("LISTEN_PID") == str(os.getpid()):
            for fd, name in enumerate(env.get("LISTEN_FDNAMES", "").split(":"), 3):
                s = socket.socket(fileno=fd)
                s.set_inheritable(False)
                if name in names:
                    self.found[name] = s
                else:
                    self._tell(f"FDSTOREREMOVE=1\nFDNAME={name}")
                    s.close()

    @staticmethod
    def label(name: str) -> str:
        return name.replace(":", ".")  # systemd's names have no colon

    def _tell(self, what: str, *fds: int) -> None:
        if not self.notify:
            return
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as s:
            try:
                s.connect(self.notify.replace("@", "\0", 1))
                socket.send_fds(s, [what.encode()], fds) if fds else s.send(what.encode())
            except OSError as e:  # the line works without it
                print(f"systemd keeps no connection: {e}", file=sys.stderr)

    def open(self, name: str, path: str) -> socket.socket:
        label = self.label(name)
        if label not in self.names:
            return connect(path)
        s = self.found.pop(label, None)
        if s is not None:
            if alive(s):
                return s
            s.close()
        self._tell(f"FDSTOREREMOVE=1\nFDNAME={label}")
        s = connect(path)
        self._tell(f"FDSTORE=1\nFDNAME={label}", s.fileno())
        return s


def alive(s: socket.socket) -> bool:
    try:
        return s.recv(1, socket.MSG_PEEK | socket.MSG_DONTWAIT) != b""
    except BlockingIOError:
        return True
    except OSError:
        return False


class Door:
    """The child's side: ask, and get a connected socket or an OSError."""

    def __init__(self, sock: socket.socket) -> None:
        self.sock = sock

    def _ask(self, what: str) -> int | None:
        self.sock.send(what.encode())
        answer, fds, _, _ = socket.recv_fds(self.sock, 512, 1)
        if not answer:
            sys.exit("the exchange's door is gone")
        if answer != b"ok":
            raise OSError(answer.decode("utf-8", "replace"))
        return fds[0] if fds else None

    def open(self, name: str) -> socket.socket:
        return socket.socket(fileno=self._ask(f"open {name}"))

    def lease(self, station: str) -> None:
        self._ask(f"lease {station}")


def serve(sock: socket.socket, paths: dict[str, str], stations: set[str], lease_dir: str, kept: Kept) -> None:
    """The parent's side, until the child closes its end."""
    while True:
        verb, _, name = sock.recv(512).decode("ascii", "replace").partition(" ")
        if not verb:
            return
        try:
            if verb == "open" and name in paths:
                with kept.open(name, paths[name]) as s:
                    socket.send_fds(sock, [b"ok"], [s.fileno()])
                continue
            if verb == "lease" and name in stations:
                os.makedirs(lease_dir, exist_ok=True)
                path = os.path.join(lease_dir, f"{name}.lease")
                with open(path, "a", encoding="utf-8"):
                    os.utime(path)
                sock.send(b"ok")
                continue
            sock.send(b"no such name")
        except OSError as e:
            sock.send((str(e) or type(e).__name__).encode()[:500])


def drop_to(user: str) -> None:
    """Become `user`, for good: no supplementary groups, no way back."""
    pw = pwd.getpwnam(user)
    os.setgroups([])
    os.setresgid(pw.pw_gid, pw.pw_gid, pw.pw_gid)
    os.setresuid(pw.pw_uid, pw.pw_uid, pw.pw_uid)


def split(
    paths: dict[str, str], stations: set[str], lease_dir: str, user: str | None, keep: set[str] = frozenset()
) -> Door:
    """Returns in the child, as `user`. The parent serves it and ends with its exit code.
    Connections named in `keep` are still there after a restart."""
    kept = Kept({Kept.label(n) for n in keep}, dict(os.environ))
    parent, child = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    pid = os.fork()
    if pid == 0:
        parent.close()
        for s in kept.found.values():
            s.close()
        if user:
            drop_to(user)
        return Door(child)
    child.close()
    try:
        serve(parent, paths, stations, lease_dir, kept)
    finally:
        parent.close()
        code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    sys.exit(code if code >= 0 else 128 - code)
