"""The runner's side processes. Both end when the emulator does.

attend  root, outside the view: writes QEMU's pidfile once it has started,
        and gives root's tools their own name for files the emulator creates.
relay   its own uid, inside the view: 127.0.0.1:<port> on labhost to the same
        port in the emulator's network namespace. One direction only.
"""

from __future__ import annotations

import contextlib
import os
import select
import selectors
import signal
import socket
import stat
import time

WAIT_S = 120
SETTLED_S = 0.5


def detach() -> bool:
    """True in a process that is not the emulator's child (it would never be reaped)."""
    first = os.fork()
    if first:
        os.waitpid(first, 0)
        return False
    if os.fork():
        os._exit(0)
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    return True


def _gone(pidfd: int, seconds: float) -> bool:
    return bool(select.select([pidfd], [], [], seconds)[0])


def _started(pid: int, program: str, pidfd: int, deadline: float) -> bool:
    """It has become the emulator, and has not ended over its command line."""
    while time.monotonic() < deadline:
        with contextlib.suppress(OSError):
            if os.path.samefile(f"/proc/{pid}/exe", program):
                return not _gone(pidfd, SETTLED_S)
        if _gone(pidfd, 0.02):
            return False
    return False


def write_pid(path: str, pid: int) -> None:
    """Launchers read it the moment it exists, so it appears complete."""
    with contextlib.suppress(FileNotFoundError):
        os.unlink(path + ".new")
    with open(os.open(path + ".new", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
        f.write(f"{pid}\n")
    os.rename(path + ".new", path)


def export(work: str, directory: str, name: str, uid: int) -> bool:
    """Link <work>/<name> into the station directory; False while it is not there.

    A hard link names the file itself, so nothing the emulator does later to its
    own directory changes what root's tools open.
    """
    temporary = os.path.join(directory, f".{name}.new")
    with contextlib.suppress(FileNotFoundError):
        os.unlink(temporary)
    try:
        os.link(os.path.join(work, name), temporary, follow_symlinks=False)
    except FileNotFoundError:
        return False
    info = os.lstat(temporary)
    if info.st_uid != uid or not (stat.S_ISREG(info.st_mode) or stat.S_ISSOCK(info.st_mode)):
        os.unlink(temporary)
        raise RuntimeError(f"{name}: not a file or socket of the emulator's")
    if stat.S_ISREG(info.st_mode) and not info.st_size:
        os.unlink(temporary)
        return False
    os.rename(temporary, os.path.join(directory, name))
    return True


def attend(pid: int, program: str, pidfile: str, work: str, directory: str, exports: list[str], uid: int) -> None:
    pidfd = os.pidfd_open(pid)
    deadline = time.monotonic() + WAIT_S
    waiting = list(exports)
    while waiting and time.monotonic() < deadline and not _gone(pidfd, 0.02):
        waiting = [name for name in waiting if not export(work, directory, name, uid)]
    if waiting:
        print(f"kh-emu-run: the emulator never made {', '.join(waiting)}", flush=True)
    if pidfile and _started(pid, program, pidfd, deadline):
        write_pid(pidfile, pid)


def relay(pidfd: int, listeners: list[socket.socket]) -> None:
    sel = selectors.DefaultSelector()
    sel.register(pidfd, selectors.EVENT_READ, None)
    for listener in listeners:
        listener.setblocking(False)
        sel.register(listener, selectors.EVENT_READ, "accept")
    peers: dict[socket.socket, socket.socket] = {}
    pending: dict[socket.socket, bytes] = {}  # bytes a socket still has to take

    def watch(sock: socket.socket) -> None:
        # Read from a side only while the other has taken everything it was sent.
        events = selectors.EVENT_WRITE if pending[sock] else 0
        events |= selectors.EVENT_READ if not pending[peers[sock]] else 0
        with contextlib.suppress(KeyError):
            sel.unregister(sock)
        if events:
            sel.register(sock, events, "data")

    def close(sock: socket.socket) -> None:
        for each in (sock, peers[sock]):
            with contextlib.suppress(KeyError, ValueError):
                sel.unregister(each)
            each.close()
        other = peers.pop(sock)
        peers.pop(other)
        pending.pop(sock), pending.pop(other)

    def accept(listener: socket.socket) -> None:
        near, _ = listener.accept()
        far = socket.socket(socket.AF_INET)
        far.settimeout(5)
        try:
            far.connect(("127.0.0.1", listener.getsockname()[1]))
        except OSError:
            near.close()
            far.close()
            return
        for sock in (near, far):
            sock.setblocking(False)
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            pending[sock] = b""
        peers[near], peers[far] = far, near
        watch(near), watch(far)

    def move(sock: socket.socket, mask: int) -> None:
        other = peers[sock]
        if mask & selectors.EVENT_WRITE:
            pending[sock] = pending[sock][sock.send(pending[sock]) :]
        if mask & selectors.EVENT_READ:
            data = sock.recv(65536)
            if not data:
                # An end of input ends the pair: ssh and the pointer agents both close fully.
                return close(sock)
            try:
                sent = other.send(data)
            except BlockingIOError:
                sent = 0
            pending[other] = data[sent:]
        watch(sock), watch(other)
        return None

    while True:
        for key, mask in sel.select():
            if key.data is None:
                return
            if key.data == "accept":
                with contextlib.suppress(OSError):
                    accept(key.fileobj)
            elif key.fileobj in peers:
                try:
                    move(key.fileobj, mask)
                except BlockingIOError:
                    pass
                except OSError:
                    close(key.fileobj)
