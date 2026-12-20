#!/usr/bin/env python3
"""tinytftp.py <dir> [port] -- read-only, octet-mode TFTP (RFC 1350 RRQ only).

One transfer at a time; names are restricted to files directly in <dir>.
Temporary payload delivery for the nt4 print setup (docs/guests/nt4.md);
never left running.
"""

import os
import socket
import struct
import sys


def err(sock, addr, msg):
    sock.sendto(struct.pack("!HH", 5, 1) + msg.encode() + b"\0", addr)


def send(t, addr, data):
    blk = 1
    while True:
        chunk = data[(blk - 1) * 512 : blk * 512]
        for _ in range(6):
            t.sendto(struct.pack("!HH", 3, blk & 0xFFFF) + chunk, addr)
            try:
                a, _src = t.recvfrom(64)
                if struct.unpack("!HH", a[:4]) == (4, blk & 0xFFFF):
                    break
            except TimeoutError:
                pass
        else:
            return
        if len(chunk) < 512:
            return
        blk += 1


def main():
    root = os.path.abspath(sys.argv[1])
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 69
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("0.0.0.0", port))
    while True:
        pkt, addr = s.recvfrom(1500)
        if struct.unpack("!H", pkt[:2])[0] != 1:
            continue
        name = pkt[2:].split(b"\0")[0].decode(errors="replace").replace("\\", "/")
        path = os.path.join(root, os.path.basename(name))
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as t:
            t.bind(("0.0.0.0", 0))
            t.settimeout(3)
            if not os.path.isfile(path):
                err(t, addr, "not found")
                continue
            with open(path, "rb") as f:
                data = f.read()
            print("RRQ", addr, name, len(data), flush=True)
            send(t, addr, data)


if __name__ == "__main__":
    main()
