#!/usr/bin/env python3
"""unkpck.py PACKED OUT: unpacks a KolibriOS program packed with kpack (KPCK, LZMA, call trick)."""

import lzma
import struct
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
size, flags = struct.unpack("<II", b[4:12])
print("size", size, "flags", hex(flags))
d = b[12:]
best = None
for name, s in (("plain", b"\0" + d), ("swap", b"\0" + d[3::-1] + d[4:])):
    try:
        x = lzma.LZMADecompressor(
            lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA1, "dict_size": 1 << 24, "lc": 3, "lp": 0, "pb": 2}]
        ).decompress(s + b"\0" * 16, size)
        print(name, len(x), x[:8])
        best = x if x[:4] == b"MENU" else best
    except Exception as e:
        print(name, e)
o = bytearray(best)
t = flags >> 6
if t:
    n, ctn = struct.unpack("<IB", b[-5:])
    print("calltrick", t, n, hex(ctn))
    p = 0
    while n and p < size - 5:
        c = o[p]
        p += 1
        ok = c in (0xE8, 0xE9) if t == 1 else (c in (0xE8, 0xE9) or (c == 0x0F and 0x80 <= o[p] < 0x90))
        q = p + 1 if t == 2 and c == 15 and 128 <= o[p] < 144 else p
        if ok and o[q] == ctn:
            v = int.from_bytes(o[q : q + 4], "big") & 0xFFFFFF
            o[q : q + 4] = ((v - q - 4) & 0xFFFFFFFF).to_bytes(4, "little")
            p = q + 4
            n -= 1
    print("left", n)
Path(sys.argv[2]).write_bytes(o)
