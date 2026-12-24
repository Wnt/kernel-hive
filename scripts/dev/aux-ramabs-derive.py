#!/usr/bin/env python3
"""aux-ramabs-derive.py: find A/UX's cursor globals in a clone's memory.

A/UX runs the Mac environment in a paged process, so MTemp (low memory 0x828)
sits at a guest-physical address that belongs to one golden. Run this after a
re-bake, against a CLONE started with -loadvm golden and a -qmp socket:

    python3 aux-ramabs-derive.py <clone>/qmp.sock

It moves the mouse to three places, dumps RAM at each and prints every address
at 0x828 in a page where three consecutive points (MTemp, RawMouse, Mouse) agree
with each other and move. One line is the answer for -device kh-ramabs,addr=.
"""

import json
import os
import socket
import sys
import time

import numpy as np

RAM = 128 << 20
LOWMEM_MTEMP = 0x828


def main() -> int:
    path = os.path.abspath(sys.argv[1])
    sock = socket.socket(socket.AF_UNIX)
    sock.connect(path)
    wire = sock.makefile("rw")

    def qmp(cmd, **args):
        wire.write(json.dumps({"execute": cmd, "arguments": args}) + "\n")
        wire.flush()
        while True:
            reply = json.loads(wire.readline())
            if "error" in reply:
                raise SystemExit(f"{cmd}: {reply['error']}")
            if "return" in reply:
                return

    def move(dx, dy):
        while dx or dy:
            a, b = (max(-16, min(16, v)) for v in (dx, dy))
            dx, dy = dx - a, dy - b
            axes = zip("xy", (a, b), strict=True)
            qmp("input-send-event", events=[{"type": "rel", "data": {"axis": n, "value": v}} for n, v in axes])
            time.sleep(0.03)
        time.sleep(0.6)

    def dump():
        ram = os.path.join(os.path.dirname(path), "ramabs.dump")
        qmp("stop")
        qmp("pmemsave", val=0, size=RAM, filename=ram)
        qmp("cont")
        words = np.fromfile(ram, dtype=">i2").reshape(-1, 2048)
        os.unlink(ram)
        at = LOWMEM_MTEMP // 2
        return words[:, at : at + 6].astype(int)

    wire.readline()
    qmp("qmp_capabilities")
    move(-3000, -3000)
    shots = []
    for step in ((400, 320), (240, -100), (-160, 300)):
        move(*step)
        shots.append(dump())
    good = np.ones(len(shots[0]), bool)
    for s in shots:
        good &= (s[:, 0:2] == s[:, 2:4]).all(1) & (s[:, 2:4] == s[:, 4:6]).all(1)
        good &= (s[:, 0] > 0) & (s[:, 0] < 870) & (s[:, 1] > 0) & (s[:, 1] < 1152)
    good &= (shots[0][:, :2] != shots[1][:, :2]).all(1) & (shots[1][:, :2] != shots[2][:, :2]).all(1)
    for page in np.where(good)[0]:
        seen = [(int(s[page][1]), int(s[page][0])) for s in shots]
        print(f"addr={page * 4096 + LOWMEM_MTEMP:#x} (x, y) at the three stops: {seen}")
    return 0 if good.any() else 1


if __name__ == "__main__":
    sys.exit(main())
