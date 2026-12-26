#!/usr/bin/env python3
"""The serial cable from the PalmPilot's HotSync cradle to the PC with Palm Desktop.

Both ends are unix sockets an emulator listens on. This connects to both and carries bytes,
and nothing else: it does not read what they mean. While bytes pass it holds the wake lease
of both machines, so a PC that was paused hears the cradle's button.

A sync leaves one visitor's memos on two machines, so two files in `state_dir` go with it
(joint_reset.py is the other party):

  joined   written before the first byte passes, removed when both machines have been put
           back. Its text names the two emulator processes.
  cut      while it is there, nothing passes. A reset makes it before it begins, and this
           program makes it when one emulator of a joined pair is not the one it was: that
           machine is back at its golden, and the other one still has the visitor's memos.

The order matters: this writes `joined`, then looks for `cut`; a reset writes `cut`, then
looks for `joined`. One of them always sees the other.

Usage: cable.py --config cable.json [--user kh-hotsync]   (docs/guests/palmos.md)
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import selectors
import socket
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phone"))
import door  # noqa: E402

CHUNK = 4096
HELD_MAX = 65536  # bytes waiting for one end; above it the other end is not read
RETRY_S = 2.0
LEASE_S = 15.0
QUIET_S = 60.0  # the lease outlives the last byte: the PC files the records after it


def log(kind: str, /, **kw) -> None:
    print(json.dumps({"t": round(time.time(), 3), "kind": kind, **kw}), flush=True)


def process(sock: socket.socket) -> str:
    """The emulator behind a socket: its pid and when it began, so that a new one differs."""
    pid = struct.unpack("3i", sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))[0]
    try:
        with open(f"/proc/{pid}/stat", encoding="ascii", errors="replace") as f:
            return f"{pid}:{f.read().rpartition(')')[2].split()[19]}"
    except (OSError, IndexError):
        return f"{pid}:gone"


class State:
    """The two files."""

    def __init__(self, directory: str) -> None:
        self.dir = directory

    def _path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def is_cut(self) -> bool:
        return os.path.lexists(self._path("cut"))

    def cut(self) -> None:
        self._write("cut", "")

    def joined(self) -> str | None:
        try:
            fd = os.open(self._path("joined"), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with open(fd, encoding="ascii", errors="replace") as f:
                return f.read(200)
        except FileNotFoundError:
            return None

    def join(self, who: str) -> None:
        self._write("joined", who)

    def clear(self) -> None:
        """Both machines are back: in this order, so that nothing passes in between."""
        for name in ("joined", "cut"):
            with contextlib.suppress(FileNotFoundError):
                os.unlink(self._path(name))

    def _write(self, name: str, text: str) -> None:
        # root writes here too, in a directory of the cable's own user: follow no link
        tmp = self._path(f".{name}.{os.getpid()}")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        with open(fd, "w", encoding="ascii") as f:
            f.write(text)
        os.replace(tmp, self._path(name))


class End:
    def __init__(self, name: str) -> None:
        self.name = name
        self.sock: socket.socket | None = None
        self.who = ""
        self.held = b""  # what the other end sent and this one has not taken
        self.next_try = 0.0
        self.count = 0


class Cable:
    def __init__(self, names, dial, lease, state: State, clock=time.monotonic) -> None:
        self.ends = [End(n) for n in names]
        self.dial = dial  # name -> its connected socket, or OSError
        self.lease = lease  # () : hold both machines awake
        self.state = state
        self.clock = clock
        self.sel = selectors.DefaultSelector()
        self.last = -1e9
        self.next_lease = 0.0
        self.busy = False

    def connect(self) -> None:
        now = self.clock()
        for e in self.ends:
            if e.sock is not None or now < e.next_try:
                continue
            e.next_try = now + RETRY_S
            try:
                e.sock = self.dial(e.name)
            except OSError:
                continue
            e.sock.setblocking(False)
            e.who = process(e.sock)
            log("connected", end=e.name)
            self.sel.register(e.sock, selectors.EVENT_READ, e)
            self.check()

    def check(self) -> None:
        """A joined pair stays the pair it was, or the cable is cut."""
        old = self.state.joined()
        if old is None or self.state.is_cut():
            return
        for e, was in zip(self.ends, old.split(), strict=False):
            if e.sock is not None and e.who != was:
                log("cut", why=f"{e.name} started again")
                self.state.cut()

    def drop(self, e: End) -> None:
        self.sel.unregister(e.sock)
        e.sock.close()
        e.sock = None
        log("lost", end=e.name)
        for x in self.ends:
            x.held = b""

    def carry(self, e: End, data: bytes) -> None:
        other = self.ends[1 - self.ends.index(e)]
        if other.sock is None:
            return
        if self.state.joined() is None:
            self.state.join(" ".join(x.who for x in self.ends))
            log("joined")
        if self.state.is_cut():
            for x in self.ends:
                x.held = b""
            return
        if not self.busy:
            self.busy, self.next_lease = True, 0.0
            for x in self.ends:
                x.count = 0
            log("sync")
        e.count += len(data)
        self.last = self.clock()
        self.hold()
        other.held += data
        self.flush(other)

    def flush(self, e: End) -> None:
        if e.held and e.sock is not None:
            try:
                e.held = e.held[e.sock.send(e.held) :]
            except BlockingIOError:
                pass
            except OSError:
                self.drop(e)

    def hold(self) -> None:
        if self.busy and self.clock() >= self.next_lease:
            self.next_lease = self.clock() + LEASE_S
            self.lease()

    def step(self, wait: float = 1.0) -> None:
        self.connect()
        for e in self.ends:
            if e.sock is None:
                continue
            other = self.ends[1 - self.ends.index(e)]
            want = (selectors.EVENT_READ if len(other.held) < HELD_MAX else 0) | (
                selectors.EVENT_WRITE if e.held else 0
            )
            # Neither: this end sends faster than the other takes. Look again soon.
            self.sel.modify(e.sock, want or selectors.EVENT_WRITE, e)
        if not self.sel.get_map():
            time.sleep(wait)
        for key, mask in self.sel.select(wait) if self.sel.get_map() else ():
            e = key.data
            if mask & selectors.EVENT_WRITE:
                self.flush(e)
            if mask & selectors.EVENT_READ and e.sock is not None:
                try:
                    data = e.sock.recv(CHUNK)
                except BlockingIOError:
                    continue
                except OSError:
                    data = b""
                if data:
                    self.carry(e, data)
                else:
                    self.drop(e)
        self.hold()
        if self.busy and self.clock() - self.last > QUIET_S:
            self.busy = False
            log("quiet", **{e.name: e.count for e in self.ends})


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--user", help="carry the bytes as this user; without it, as the caller")
    args = ap.parse_args()
    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    ends = cfg["ends"]
    stations = {e["station"] for e in ends.values()}
    doors = door.split({n: e["socket"] for n, e in ends.items()}, stations, cfg["lease_dir"], args.user)

    def lease() -> None:
        for s in stations:
            try:
                doors.lease(s)
            except OSError as e:
                log("lease-failed", station=s, error=str(e))

    cable = Cable(list(ends), doors.open, lease, State(cfg["state_dir"]))
    while True:
        cable.step()


if __name__ == "__main__":
    main()
