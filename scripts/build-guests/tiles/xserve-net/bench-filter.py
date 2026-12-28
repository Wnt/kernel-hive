"""bench-filter.py IN_PORT OUT_PORT CAPTURE_PREFIX: the only way from the Xserve's card to a bench.

Listens for QEMU's -netdev stream on IN_PORT and connects to OUT_PORT. Everything is dropped unless named here.
Records four files: PREFIX-sisalta (all the guest sent), -ulos (what was let out), -ulkoa (all the wire sent),
-sisaan (what was let in). Counts drops by reason; never prints a payload. GMAC: the card's address, no colons.
"""

import collections
import contextlib
import os
import socket
import struct
import sys
import threading
import time

GUEST_MAC, GUEST = bytes.fromhex(os.environ.get("GMAC", "0200000000d7")), socket.inet_aton("10.99.0.215")
GW, PRN = socket.inet_aton("10.99.0.2"), socket.inet_aton("10.99.0.50")
ALLOW = {(17, GW, 53), (6, GW, 53), (6, GW, 80), (6, GW, 5190), (6, PRN, 515), (6, PRN, 9100)}
BC = b"\xff" * 6


class Filter:
    def __init__(self):
        self.flows = {}

    def check(self, f, out, now):
        """out: from the guest to the wire. Returns (frame to pass or None, reason)."""
        if len(f) < 14:
            return None, "short"
        dst, src, et = f[:6], f[6:12], f[12:14]
        if out and src != GUEST_MAC:
            return None, "source card"
        if not out and (src == GUEST_MAC or src[0] & 1):
            return None, "source card"
        if et == b"\x08\x06":
            return self.arp(f, dst, src, out)
        if et != b"\x08\x00":
            return None, "ethertype " + et.hex() if et in (b"\x81\0", b"\x86\xdd", b"\x88\xa8") else "ethertype other"
        if len(f) < 34 or f[14] != 0x45:
            return None, "ip header"
        n = struct.unpack(">H", f[16:18])[0]
        if n < 20 or 14 + n > len(f):
            return None, "ip length"
        if struct.unpack(">H", f[20:22])[0] & 0xBFFF:
            return None, "fragment"
        f = f[: 14 + n]
        p, a, b, d = f[23], f[26:30], f[30:34], f[34:]
        if p in (6, 17):
            if len(d) < (20 if p == 6 else 8):
                return None, "port header"
            sp, dp = struct.unpack(">HH", d[:4])
            if 626 in (sp, dp):
                return None, "PORT 626"
            if p == 17 and struct.unpack(">H", d[4:6])[0] != len(d):
                return None, "udp length"
            if p == 6 and not 20 <= (d[12] >> 4) * 4 <= len(d):
                return None, "tcp header"
        if dst[0] & 1 or dst == BC:
            return None, "broadcast or multicast"
        if not out and dst != GUEST_MAC:
            return None, "other card"
        if (a if out else b) != GUEST:
            return None, "guest address"
        peer = b if out else a
        if p == 1:
            if len(d) < 8 or d[1] or peer not in (GW, PRN) or d[0] != (8 if out else 0):
                return None, "icmp"
            k = (1, peer, d[4:6])
            if out:
                self.flows[k] = now
            elif now - self.flows.get(k, -999) > 30:
                return None, "no such flow"
            return f, "pass"
        if p not in (6, 17):
            return None, "protocol"
        k = (p, peer, dp, sp) if out else (p, peer, sp, dp)
        live = now - self.flows.get(k, -1e9) <= (60 if p == 17 else 7200)
        if out:
            if (p, peer, dp) not in ALLOW:
                return None, "not on the list"
            if p == 6 and d[13] & 0x12 == 0x12:
                return None, "tcp answer from the guest"
            if p == 6 and not live and not d[13] & 2:
                return None, "no such flow"
        elif not live:
            return None, "no such flow"
        elif p == 6 and d[13] & 0x12 == 2:
            return None, "new connection inward"
        self.flows[k] = now
        return f, "pass"

    def arp(self, f, dst, src, out):
        if len(f) < 42 or f[14:20] != b"\0\1\x08\0\6\4" or f[20:22] not in (b"\0\1", b"\0\2"):
            return None, "arp shape"
        sm, sa, ta = f[22:28], f[28:32], f[38:42]
        if sm != src:
            return None, "arp shape"
        if out and (sa != GUEST or ta not in (GW, PRN, GUEST)):
            return None, "arp address"
        if not out and (ta != GUEST or dst not in (BC, GUEST_MAC)):
            return None, "arp address"
        return f[:42] + bytes(18), "pass"


class Pcap:
    def __init__(self, path):
        self.f = os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb")
        self.l = threading.Lock()
        self.f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))

    def put(self, q):
        t = time.time()
        with self.l:
            self.f.write(struct.pack("<IIII", int(t), int(t % 1 * 1e6), len(q), len(q)) + q)
            self.f.flush()


def frames(s):
    r = s.makefile("rb")
    while True:
        h = r.read(4)
        if len(h) < 4:
            return
        n = struct.unpack(">I", h)[0]
        if n > 70000:
            return
        q = r.read(n)
        if len(q) < n:
            return
        yield q


def main():
    inp, outp, pre = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    ls = socket.socket()
    ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    ls.bind(("127.0.0.1", inp))
    ls.listen(1)
    g, _ = ls.accept()
    ls.close()
    w = socket.create_connection(("127.0.0.1", outp))
    fl = Filter()
    lock = threading.Lock()
    caps = [Pcap(pre + x) for x in ("-sisalta.pcap", "-ulos.pcap", "-ulkoa.pcap", "-sisaan.pcap")]
    cnt = collections.Counter()

    def run(src, dst, out):
        a, b = caps[:2] if out else caps[2:]
        for q in frames(src):
            a.put(q)
            with lock:
                try:
                    r, why = fl.check(q, out, time.monotonic())
                except Exception as e:
                    r, why = None, "error " + type(e).__name__
                cnt[("out " if out else "in  ") + why] += 1
            if r is not None:
                b.put(r)
                dst.sendall(struct.pack(">I", len(r)) + r)
        for s in (g, w):
            with contextlib.suppress(OSError):
                s.shutdown(socket.SHUT_RDWR)

    for x in ((g, w, True), (w, g, False)):
        threading.Thread(target=run, args=x, daemon=True).start()
    while threading.active_count() > 1:
        time.sleep(2)
        with lock, open(pre + "-laskurit.txt", "w") as o:
            o.writelines(f"{v:7d} {k}\n" for k, v in cnt.most_common())


if __name__ == "__main__":
    main()
