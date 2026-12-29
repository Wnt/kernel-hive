#!/usr/bin/env python3
"""usage: bench-dhcp.py <qmp.sock> <guest ip> [dhcp.py]

Gives a clone on a QEMU hub the DHCP answer of the museum's own server
(scripts/retronet/web/dhcp.py), which QEMU's user network with restrict=on does not
give: no name server, no domain. Takes the user network (netdev u0 on hub port h1) off
hub 5, pulls the card's cable for 12 s, answers, and takes itself off again. The caller puts the
user network back if it wants it. The guest keeps the lease, so a golden can be saved.
"""

import importlib.util
import json
import os
import socket
import struct
import sys
import time

HERE = os.path.dirname(os.path.realpath(__file__))
DHCP = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "../../../retronet/web/dhcp.py")
CARD = "sungem.0"


def checksum(b: bytes) -> int:
    t = sum(struct.unpack(f"!{len(b) // 2}H", b))
    while t >> 16:
        t = (t & 0xFFFF) + (t >> 16)
    return ~t & 0xFFFF


class Qmp:
    def __init__(self, path: str):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(30)
        self.sock.connect(path)
        self.file = self.sock.makefile("r")
        self.file.readline()
        self("qmp_capabilities")

    def __call__(self, command: str, fd: int | None = None, may_fail: bool = False, **arguments):
        line = json.dumps({"execute": command, "arguments": arguments}).encode() + b"\n"
        if fd is None:
            self.sock.sendall(line)
        else:
            socket.send_fds(self.sock, [line], [fd])
        while True:
            answer = json.loads(self.file.readline())
            if "return" in answer:
                return
            if "error" in answer:
                if may_fail:
                    return
                sys.exit(f"{command}: {answer['error']['desc']}")


def serve(wire: socket.socket, dhcp, ip: str, seconds: int) -> bool:
    cfg = {
        "server_id": dhcp.DEF_SERVER_ID,
        "lease": dhcp.DEF_LEASE,
        "mask": dhcp.DEF_MASK,
        "dns": [dhcp.DEF_DNS],
        "domain": dhcp.DEF_DOMAIN,
    }
    end = time.time() + seconds
    wire.settimeout(2)
    while time.time() < end:
        try:
            frame = wire.recv(4000)
        except TimeoutError:
            continue
        udp = 14 + (frame[14] & 15) * 4
        if frame[12:14] != b"\x08\x00" or frame[23] != 17 or frame[udp + 2 : udp + 4] != b"\x00\x43":
            continue
        request = dhcp.parse_packet(frame[udp + 8 :])
        leases = dhcp.Leases({request["mac"]: ip}, ip, ip) if request else None
        answer = request and dhcp.decide(request, leases, cfg)
        if not answer:
            continue
        body = dhcp.build_reply(request, *answer, cfg)
        body = struct.pack("!HHHH", 67, 68, 8 + len(body), 0) + body
        source = socket.inet_aton(cfg["server_id"])
        head = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(body), 1, 0, 64, 17, 0, source, b"\xff" * 4)
        head = head[:10] + struct.pack("!H", checksum(head)) + head[12:]
        wire.send(b"\xff" * 6 + b"\x02\x00\x00\x00\x00\x02\x08\x00" + head + body)
        if answer[0] == dhcp.ACK:
            return True
    return False


def main() -> None:
    spec = importlib.util.spec_from_file_location("dhcp", DHCP)
    dhcp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dhcp)
    qmp = Qmp(sys.argv[1])
    mine, theirs = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
    qmp("netdev_del", id="h1", may_fail=True)
    qmp("netdev_del", id="u0", may_fail=True)
    # A socket pair handed over QMP: kh-emu-run lets the emulator neither make files nor call out.
    qmp("getfd", fd=theirs.fileno(), fdname="wire")
    qmp("netdev_add", type="dgram", id="d0", local={"type": "fd", "str": "wire"})
    qmp("netdev_add", type="hubport", id="h2", hubid=5, netdev="d0")
    qmp("set_link", name=CARD, up=False)
    time.sleep(12)
    qmp("set_link", name=CARD, up=True)
    done = serve(mine, dhcp, sys.argv[2], 90)
    time.sleep(3)
    qmp("netdev_del", id="h2")
    qmp("netdev_del", id="d0")
    sys.exit(0 if done else "the guest did not take the address")


if __name__ == "__main__":
    main()
