#!/usr/bin/env python3
"""town-window.py DISK.raw [W,H] : on a stopped disk, Drive_Town in a window (800,600).

The icon is a shell script. Its comment gives up a word for the new option, so
the file keeps its length and only its own bytes change. Run it before the
golden is baked."""

import mmap
import sys

SIZE = sys.argv[2] if len(sys.argv) > 2 else "800,600"
OLD = b"""Performer's town, textured, with a car to drive. One copy at a time."""
NEW = b"""Performer's town with a car to drive. One copy at a time."""
CMD = b"exec perfly town.perfly\n"
with open(sys.argv[1], "r+b") as f, mmap.mmap(f.fileno(), 0) as m:
    at, hits = m.find(OLD), []
    while at >= 0:
        e = m.find(CMD, at, at + 400)
        if e >= 0:
            hits.append((at, e + len(CMD)))
        at = m.find(OLD, at + 1)
    if len(hits) != 1:
        sys.exit(f"{len(hits)} places found, wanted 1: nothing changed")
    a, b = hits[0]
    t = bytes(m[a:b])
    n = t.replace(OLD, NEW).replace(CMD, b"exec perfly -W " + SIZE.encode() + b" town.perfly\n")
    if len(n) != len(t):
        sys.exit(f"length {len(t)} -> {len(n)}: nothing changed")
    m[a:b] = n
    print(f"changed {b - a} bytes at {a}")
