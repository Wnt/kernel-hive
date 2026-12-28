#!/usr/bin/env python3
"""vga-regs.py read <qmp.sock> > regs.json | write <qmp.sock> < regs.json : a Cirrus VGA's registers over the monitor"""

import json
import re
import socket
import sys

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[2])
f = s.makefile("rw")
f.readline()


def q(c, **a):
    f.write(json.dumps({"execute": c, "arguments": a}) + "\n")
    f.flush()
    while 1:
        r = json.loads(f.readline())
        if "error" in r:
            sys.exit(str(r))
        if "return" in r:
            return r["return"]


def h(c):
    return q("human-monitor-command", **{"command-line": c})


q("qmp_capabilities")


def o(p, v):
    return h(f"o /b {p:#x} {v:#x}")


def i(p):
    return int(re.search(r"= *(0x[0-9a-f]+)", h(f"i /b {p:#x}"))[1], 16)


IDX = {
    "seq": (0x3C4, [0, 1, 2, 3, 4, 6, 7] + list(range(8, 0x20))),
    "crt": (0x3D4, list(range(0x2E))),
    "gr": (0x3CE, list(range(0x3A))),
}
q("stop")
if sys.argv[1] == "read":
    d = {"keep": [i(p) for p in (0x3C4, 0x3D4, 0x3CE)], "misc": i(0x3CC)}
    o(0x3C4, 6)
    d["lock"] = i(0x3C5)
    o(0x3C5, 0x12)
    for n, (p, l) in IDX.items():
        d[n] = {}
        for k in l:
            o(p, k)
            d[n][k] = i(p + 1)
    i(0x3DA)
    d["attr"] = []
    for k in range(0x15):
        i(0x3DA)
        o(0x3C0, k | 0x20)
        d["attr"].append(i(0x3C1))
    i(0x3DA)
    d["mask"] = i(0x3C6)
    i(0x3C8)
    for _ in range(4):
        i(0x3C6)
    d["hdac"] = i(0x3C6)
    i(0x3C8)
    o(0x3C7, 0)
    d["pal"] = [i(0x3C9) for _ in range(768)]
    print(json.dumps(d))
else:
    d = json.load(sys.stdin)
    o(0x3C2, d["misc"])
    o(0x3C4, 6)
    o(0x3C5, 0x12)
    for n in ("seq", "crt", "gr"):
        p = IDX[n][0]
        if n == "crt":
            o(p, 0x11)
            o(p + 1, 0)
        for k, v in d[n].items():
            k = int(k)
            if n == "gr" and k == 0x31:
                v &= ~2
            if n == "crt" and k in (0x22, 0x24, 0x26, 0x27):
                continue
            o(p, k)
            o(p + 1, v)
        if n == "crt":
            o(p, 0x11)
            o(p + 1, d[n]["17"])
    for k, v in enumerate(d["attr"]):
        i(0x3DA)
        o(0x3C0, k | 0x20)
        o(0x3C0, v)
    i(0x3DA)
    o(0x3C6, d["mask"])
    i(0x3C8)
    for _ in range(4):
        i(0x3C6)
    o(0x3C6, d["hdac"])
    i(0x3C8)
    o(0x3C8, 0)
    for v in d["pal"]:
        o(0x3C9, v)
    o(0x3C4, 6)
    o(0x3C5, d["lock"] if d["lock"] == 0x12 else 0)
    for p, v in zip((0x3C4, 0x3D4, 0x3CE), d["keep"]):
        o(p, v)
q("cont")
