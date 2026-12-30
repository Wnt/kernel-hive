#!/usr/bin/env python3
"""kh-<id>-doorbell: wakes the paused printer when somebody wants something from it.

The station's daemon pauses the printer a minute after its last visitor, like every other
machine (streamhost/src/idle.rs), and it wakes it for a visitor. But this machine also works for
the others: they print to it over the retronet while nobody looks at it. A paused printer answers
nothing, so this program sits in the printer's network namespace and listens for it:

  * a packet for the printer from outside (a print job's first SYN, a page of its web server, a
    ping) and a POST to its front end wake it. Nothing is lost: what came before the wake-up waits in
    the tap's queue, and the sender repeats it anyway;
  * a question for its hardware address (ARP) is answered here in its place, and wakes nothing. Such
    questions come all day long from machines that then say nothing;
  * a wake lease that anybody touched (a fax call, a printing, labctl) wakes it at once, not at the
    daemon's next tick.

Waking is `cont` on the printer's QMP socket and a touch of its lease, which the daemon respects for
90 s. Every further packet touches the lease again, and kh-awake (scripts/prints/awake.py) holds it
while a job is in the printer or a sheet is in its path. docs/guests/hpm477.md "Asleep and awake".
"""

from __future__ import annotations

import argparse
import json
import select
import socket
import struct
import time
from pathlib import Path

LEASE_TTL = 90.0  # idle.rs LEASE_TTL
TOUCH_S = 1.0
#: How often the printer is asked whether it runs, while somebody talks to it: often at first (the
#: daemon may be pausing it at this very moment), then rarely.
CHECK_S, SETTLED_S, SETTLED_CHECK_S = 1.0, 10.0, 20.0
LEASE_POLL_S = 0.25
ETH_ALL, ETH_IP, ETH_ARP = 0x0003, 0x0800, 0x0806
OUTGOING = 4  # PACKET_OUTGOING
HEAD = 160  # of a packet: Ethernet, IP and TCP headers and the first word of a request


def kind(frame: bytes, iface: str, outside: str, unit: bytes, ui_port: int) -> str | None:
    """What a packet is to us: 'arp', 'packet', 'post' or nothing."""
    if len(frame) < 34:
        return None
    ether = struct.unpack_from("!H", frame, 12)[0]
    if iface == outside:
        if ether == ETH_ARP and len(frame) >= 42:
            return "arp" if frame[20:22] == b"\0\1" and frame[38:42] == unit else None
        return "packet" if ether == ETH_IP and frame[30:34] == unit else None
    if iface == "lo" and ether == ETH_IP and frame[23] == socket.IPPROTO_TCP:
        tcp = 14 + (frame[14] & 15) * 4
        if len(frame) < tcp + 20 or struct.unpack_from("!H", frame, tcp + 2)[0] != ui_port:
            return None
        return "post" if frame[tcp + (frame[tcp + 12] >> 4) * 4 :].startswith(b"POST ") else None
    return None


def arp_answer(question: bytes, mac: bytes, unit: bytes) -> bytes:
    asker = question[22:28]
    return asker + mac + question[12:20] + b"\0\2" + mac + unit + asker + question[28:32]


def qmp(path: str, *commands: str, timeout: float = 2.0) -> list:
    """The answers of a connection of its own: nobody holds this socket for long."""
    out = []
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        s.connect(path)
        with s.makefile("rw") as f:
            f.readline()
            for command in ("qmp_capabilities", *commands):
                f.write(json.dumps({"execute": command}) + "\n")
                f.flush()
                while True:
                    answer = json.loads(f.readline() or "null")
                    if answer is None or "error" in answer:
                        raise OSError(f"{command}: {answer}")
                    if "return" in answer:
                        out.append(answer["return"])
                        break
    return out[1:]


class Bell:
    def __init__(self, lease: Path, ask, clock=time.monotonic, wall=time.time, log=print):
        self.lease, self.ask, self.clock, self.wall, self.log = lease, ask, clock, wall, log
        self.touched = self.checked = self.began = self.rung = float("-inf")
        self.failed = True  # until the printer has been asked once
        self.seen_lease = self.lease_time()

    def lease_time(self) -> int:
        try:
            return self.lease.stat().st_mtime_ns
        except OSError:
            return 0

    def ring(self, why: str) -> None:
        now = self.clock()
        if now - self.rung > SETTLED_CHECK_S:
            self.began = now
        self.rung = now
        if now - self.touched >= TOUCH_S:
            self.touched = now
            try:
                self.lease.parent.mkdir(parents=True, exist_ok=True)
                self.lease.touch(mode=0o600)
                self.seen_lease = self.lease_time()
            except OSError as error:
                self.log(f"lease: {error}")
        self.wake(why)

    def wake(self, why: str) -> None:
        now = self.clock()
        every = CHECK_S if self.failed or now - self.began < SETTLED_S else SETTLED_CHECK_S
        if now - self.checked < every:
            return
        self.checked = now
        try:
            if self.ask("query-status")[0].get("status") == "paused":
                self.ask("cont")
                self.log(f"woken: {why}")
            self.failed = False
        except (OSError, ValueError) as error:
            self.failed = True  # the next packet or tick tries again
            self.log(f"not woken ({why}): {error}")

    def look_at_lease(self) -> None:
        """Somebody else's touch."""
        seen = self.lease_time()
        if seen == self.seen_lease and not self.failed:
            return
        if self.wall() - seen / 1e9 < LEASE_TTL:
            now = self.clock()
            if now - self.rung > SETTLED_CHECK_S:
                self.began = now
            self.rung = now
            self.wake("a lease")
        self.seen_lease = seen


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--qmp", required=True)
    p.add_argument("--lease", type=Path, required=True)
    p.add_argument("--unit-addr", required=True)
    p.add_argument("--unit-mac", default="", help="without it ARP questions wake the printer, and it answers them")
    p.add_argument("--iface", default="up0", help="where the others are")
    p.add_argument("--ui-port", type=int, required=True)
    o = p.parse_args()
    unit, mac = socket.inet_aton(o.unit_addr), bytes.fromhex(o.unit_mac.replace(":", ""))

    def log(text: str) -> None:
        print(text, flush=True)

    bell = Bell(o.lease, lambda *commands: qmp(o.qmp, *commands), log=log)
    ears = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(ETH_ALL))
    log(f"listening for {o.unit_addr} on {o.iface}{'' if mac else ', without its hardware address'}")
    looked = 0.0
    while True:
        if select.select([ears], [], [], LEASE_POLL_S)[0]:
            try:
                frame, (iface, _, direction, *_) = ears.recvfrom(HEAD)
            except OSError as error:  # an interface went down
                log(f"packets: {error}")
                time.sleep(1.0)
                continue
            what = None if direction == OUTGOING else kind(frame, iface, o.iface, unit, o.ui_port)
            if what == "arp" and mac:
                ears.sendto(arp_answer(frame, mac, unit), (o.iface, ETH_ARP))
            elif what:
                bell.ring(f"a {what} from {socket.inet_ntoa(frame[26:30])}" if what == "packet" else f"a {what}")
        if time.monotonic() - looked >= LEASE_POLL_S:
            looked = time.monotonic()
            bell.look_at_lease()


if __name__ == "__main__":
    main()
