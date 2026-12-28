#!/usr/bin/env python3
"""The Ethernet cable between Iris and the station's retronet tap.

    rn-wire.py --sock <path> --tap <ifname> --mac <guest mac> --uid <uid>

Iris has no tap backend, but it can put its Ethernet on a byte stream
(`backend = "stream:unix:PATH"`: QEMU's `-netdev stream` framing, a 32-bit
big-endian length and the frame). This process owns both ends: it opens the tap
`rn-tapnet.sh up` made, listens on the socket, and copies frames.

It runs OUTSIDE the container, and that is the point. The container keeps
`--private-network` with nothing but `lo` in it, no CAP_NET_RAW and no
/dev/net/tun, so the emulator process has no network of its own at all. All it
can do is hand over an Ethernet frame, and the frame lands on a port of the
offline bridge behind that port's guard chain.

It opens the tap as root and then becomes `--uid` with no groups. Frames from the
guest whose source address is not `--mac` are dropped: the guard chain is hooked
on that address, so a guest cannot step around it by changing its own.

A broadcast goes in addressed to the guest: the O2's Ethernet in this Iris drops
frames to ff:ff:ff:ff:ff:ff (`Mec::accepts` looks for ff in the whole frame, not in
the address). Without this a restored machine answers no ARP question, and nothing
reaches it until it has asked one itself.

A restored machine still believes in the connections it had when it was saved. The
server may have the same one from the restore before, with other sequence numbers, and
then neither end notices for minutes. This process is new at every start, so it knows
which connections are older than it: their first segment is answered with a reset, to
both ends, and Gaim signs in again.

Iris may be stopped (SIGSTOP, idle auto-pause) for hours. A frame that does not
fit in the socket is dropped, as on a real wire, and never waited for.
"""

import argparse
import fcntl
import os
import selectors
import socket
import struct
import sys

TUNSETIFF = 0x400454CA
IFF_TAP, IFF_NO_PI = 0x0002, 0x1000
MIN_FRAME, MAX_FRAME = 60, 1518
BACKLOG = 256 * 1024
SYN, RST = 0x02, 0x04


def open_tap(name):
    if not os.path.isdir(f"/sys/class/net/{name}"):
        sys.exit(f"rn-wire: no interface {name}; run rn-tapnet.sh up first")
    fd = os.open("/dev/net/tun", os.O_RDWR | os.O_NONBLOCK | os.O_CLOEXEC)
    fcntl.ioctl(fd, TUNSETIFF, struct.pack("16sH14x", name.encode(), IFF_TAP | IFF_NO_PI))
    return fd


def checksum(data):
    total = sum(struct.unpack(f">{len(data) // 2}H", data))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def reset(frame, to_sender):
    """The RST that ends the connection of this TCP segment: for its sender, or for the other end."""
    head = 14 + (frame[14] & 15) * 4
    src, dst, ports = frame[26:30], frame[30:34], frame[head : head + 4]
    seq, macs = frame[head + 4 : head + 8], frame[:12]
    if to_sender:
        src, dst, ports, seq = dst, src, ports[2:] + ports[:2], frame[head + 8 : head + 12]
        macs = macs[6:] + macs[:6]
    tcp = ports + seq + bytes(4) + bytes([0x50, RST]) + bytes(6)
    tcp = tcp[:16] + checksum(src + dst + b"\0\x06\0\x14" + tcp).to_bytes(2, "big") + tcp[18:]
    ip = bytes([0x45, 0, 0, 40, 0, 0, 0x40, 0, 64, 6, 0, 0]) + src + dst
    ip = ip[:10] + checksum(ip).to_bytes(2, "big") + ip[12:]
    return macs + b"\x08\x00" + ip + tcp


class Wire:
    """One Iris connection: the unparsed input and the unsent output."""

    def __init__(self, conn, tap, mac):
        self.conn, self.tap, self.mac = conn, tap, mac
        self.inbuf, self.out = bytearray(), bytearray()
        self.flows = set()  # the guest's TCP connections that began on this wire

    def from_iris(self):
        """Move whole frames to the tap. False when the stream has ended or lost its framing."""
        try:
            data = self.conn.recv(65536)
        except BlockingIOError:
            return True
        except OSError:
            return False
        if not data:
            return False
        self.inbuf += data
        while len(self.inbuf) >= 4:
            size = int.from_bytes(self.inbuf[:4], "big")
            if not 14 <= size <= MAX_FRAME:
                print(f"rn-wire: frame length {size}, closing", flush=True)
                return False
            if len(self.inbuf) < 4 + size:
                break
            frame = bytes(self.inbuf[4 : 4 + size])
            del self.inbuf[: 4 + size]
            if frame[6:12] == self.mac:
                if self.from_before(frame):
                    self.to_iris(reset(frame, to_sender=True))
                    frame = reset(frame, to_sender=False)
                try:
                    os.write(self.tap, frame)
                except OSError:
                    pass  # the port is down or full: a lost frame
        return True

    def from_before(self, frame):
        """True for a TCP segment of a connection whose SYN this wire has not carried."""
        head = 14 + (frame[14] & 15) * 4 if len(frame) >= 54 else 0
        if not head or frame[12:14] != b"\x08\x00" or frame[23] != 6 or len(frame) < head + 20:
            return False
        flow, flags = frame[30:34] + frame[head : head + 4], frame[head + 13]
        if flags & SYN:
            self.flows.add(flow)
        return not flags & (SYN | RST) and flow not in self.flows

    def to_iris(self, frame):
        if len(self.out) < BACKLOG and len(frame) <= MAX_FRAME:
            if frame[:6] == b"\xff" * 6:
                frame = self.mac + frame[6:]
            frame = frame.ljust(MIN_FRAME, b"\0")
            self.out += len(frame).to_bytes(4, "big") + frame

    def flush(self):
        try:
            while self.out:
                del self.out[: self.conn.send(self.out)]
        except BlockingIOError:
            pass
        except OSError:
            return False
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sock", required=True)
    ap.add_argument("--tap", required=True)
    ap.add_argument("--mac", required=True)
    ap.add_argument("--uid", type=int, required=True)
    args = ap.parse_args()
    mac = bytes.fromhex(args.mac.replace(":", ""))
    if len(mac) != 6 or args.uid == 0:
        sys.exit("rn-wire: needs a 6-byte --mac and an unprivileged --uid")

    tap = open_tap(args.tap)
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM | socket.SOCK_NONBLOCK)
    listener.bind(args.sock)
    os.chown(args.sock, args.uid, args.uid)
    os.chmod(args.sock, 0o600)
    listener.listen(1)
    os.setgroups([])
    os.setresgid(args.uid, args.uid, args.uid)
    os.setresuid(args.uid, args.uid, args.uid)
    print(f"rn-wire: {args.sock} <-> {args.tap}", flush=True)

    sel = selectors.DefaultSelector()
    sel.register(tap, selectors.EVENT_READ, "tap")
    sel.register(listener, selectors.EVENT_READ, "listen")
    wire = None

    def drop():
        nonlocal wire
        if wire:
            sel.unregister(wire.conn)
            wire.conn.close()
            wire = None

    while True:
        for key, events in sel.select():
            if key.data == "listen":
                drop()  # Iris reconnects after every LOADST; the new one is the live one
                conn, _ = listener.accept()
                conn.setblocking(False)
                wire = Wire(conn, tap, mac)
                sel.register(conn, selectors.EVENT_READ, "iris")
            elif key.data == "tap":
                try:
                    frame = os.read(tap, 65536)
                except BlockingIOError:
                    continue
                if wire:
                    wire.to_iris(frame)
            elif wire and key.fileobj is wire.conn and events & selectors.EVENT_READ and not wire.from_iris():
                drop()
        if wire:
            if wire.flush():
                want = selectors.EVENT_READ | (selectors.EVENT_WRITE if wire.out else 0)
                sel.modify(wire.conn, want, "iris")
            else:
                drop()


if __name__ == "__main__":
    main()
