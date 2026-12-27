#!/usr/bin/env python3
"""egghead-window.py DISK.raw : on a stopped disk, Egghead in an 800x600 window.

Full screen it draws 7 frames a second on two host cores, at 800x600 more than
20. vega.adf keeps its length, so only its own data blocks change. Run it before
the golden is baked."""

import mmap
import sys

OLD = b"winsize\t0\t1279\t0\t1023;"
NEW = b"winsize\t239\t1038\t212\t811;"
CLR = (b"0.371883\t0.673805", b"0.37188\t0.6738")  # room for the longer numbers
with open(sys.argv[1], "r+b") as f, mmap.mmap(f.fileno(), 0) as m:
    at, hits = m.find(b'channel "Main Channel" {'), []
    while at >= 0:
        w = m.find(OLD, at, at + 8192)
        if w >= 0:
            hits.append((at, w + len(OLD)))
        at = m.find(b'channel "Main Channel" {', at + 1)
    if len(hits) != 1:
        sys.exit(f"{len(hits)} places found, wanted 1: nothing changed")
    a, b = hits[0]
    t = bytes(m[a:b])
    n = t.replace(OLD, NEW).replace(*CLR, 1)
    if len(n) != len(t):
        sys.exit(f"length {len(t)} -> {len(n)}: nothing changed")
    m[a:b] = n
    print(f"changed {b - a} bytes at {a}")
