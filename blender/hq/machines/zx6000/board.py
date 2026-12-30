"""System board of the zx6000 with what stands on it: memory, the sink of the chipset, the two Itanium 2 modules with their round copper
coolers and power pods. Places come from layout.py; heights are ESTIMATES from the oblique photographs of the board (Commons,
SystemBoard 38 to 43, CPU assembly 44)."""

import math

from machines.dl380g9 import board as dl380g9_board
from machines.gateway import boards as gateway_boards
from machines.zx6000 import layout as lay
from machines.dc5800.units import bx, pic

LEFT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # a to the front, b up, parts towards the left side
A, B, C = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def Kit(arts, at=(0, 0, 0), rows=LEFT):
    return dl380g9_board.Kit(arts, at, rows)


def discretes(k):
    for x, y, a, b, c in lay.small():
        if a * b > 3.4:
            k.at(x, y, 0).box(a, b, 1.0 if c == "tan" else 1.4, c)
    for x, y, d, h in lay.CANS:
        k.at(x, y, 0).box(d, d, 1.0, "wblack")
        k.tube([(d / 2 - 0.3, 1.0), (d / 2 - 0.3, h - 0.4), (d / 2 - 0.9, h)], "navy", "z", 14)
        k.tube([(d / 2 - 0.9, h + 0.02), (0.3, h + 0.02)], "alu", "z", 14)
    for x, y in lay.COILS:
        k.at(x, y, 0).tube(
            [
                (4.6, 0),
                (4.6, 2),
                (3.0, 2.2),
                (3.0, 5.0),
                (4.4, 5.2),
                (4.4, 7.0),
                (1.6, 7.0),
                (1.6, 6.0, "ptan"),
                (0.3, 6.0),
            ],
            "wblack",
            "z",
            14,
        )
    for x, y, r in lay.TOROIDS:
        k.at(x, y, 0).tube([(r * 0.45, 5.4), (r * 0.7, 6.4), (r, 5.4), (r, 1), (r * 0.8, 0)], "wblack", "z", 16)
        for i in range(12):
            t = math.tau * i / 12
            c, s = math.cos(t), math.sin(t)
            k.at().wire(
                [
                    (x + c * r * 1.08, y + s * r * 1.08, 0.6),
                    (x + c * r * 1.08, y + s * r * 1.08, 5.6),
                    (x + c * r * 0.72, y + s * r * 0.72, 6.9),
                    (x + c * r * 0.4, y + s * r * 0.4, 5.6),
                ],
                0.42,
                "copper",
                4,
            )
    for x, y, w, h, t, name in lay.CHIPS:
        k.at(x, y, 0)
        if name in ("tan", "turned", "bga", "agilent"):
            k.box(w, h, t, {"tan": "ptan", "agilent": "plum"}.get(name, "chip"), z=0.1, top=name)
            continue
        k.box(w, h, t, "chip", z=0.2, top=name)
        for s in (-1, 1):
            if name in ("tsop", "qfp") and w > h or name in ("nec", "broadcom"):
                k.box(w - 1, 1.6, 0.5, "pin", y=s * (h / 2 + 0.6))
            if name in ("nec", "broadcom", "pulse") or h >= w:
                k.box(1.6, h - 1, 0.5, "pin", x=s * (w / 2 + 0.6))


def connectors(k):
    for x, y in lay.SLOTS:
        k.at(x, y, 0).box(133, 6, 8, "black", z=0.1, top="s:dimm")
        for s in (-1, 1):
            k.at(x + s * 68, y, 0).box(5, 6.2, 15, "black", z=0.1)
            k.box(5, 3.4, 10, "nylon", x=s * 0.8, z=15.1, taper=0.7)
    for x, y, w, h, t, c, n, m in lay.HEADERS:
        k.at(x, y, 0).box(w, h, t, c, z=0.1)
        p, q = w * 0.92 / n, h * 0.84 / m
        if c in ("cream", "black") and n * m < 26:
            for i in range(n):
                for j in range(m):
                    k.box(p * 0.62, q * 0.62, 0.05, "dark", x=(i - (n - 1) / 2) * p, y=(j - (m - 1) / 2) * q, z=t + 0.1)
        else:
            k.box(w * 0.93, h * 0.42, 0.05, "dark", z=t + 0.1)
            for j in (-1, 1):
                k.box(w * 0.9, h * 0.07, 0.4, "gilt", y=j * h * 0.12, z=t + 0.1)
    x, y, w, h = lay.RISER  # right-angled socket for the card cage, its mouth looks down
    k.at(x, y, 0).box(w - 14, h, 15, "brown", z=0.2)
    for s in (-1, 1):
        k.at(x + s * (w / 2 - 4), y - 1, 0).box(9, h + 3, 16, "black", z=0.2)
    for j in range(3):
        k.at(x, y - h / 2 + 0.2, 3.6 + 3.6 * j).box(w - 18, 0.8, 1.1, "dark")
    for x, y in lay.POSTS:
        k.at(x, y, 0).tube([(2.7, 0), (2.7, 20), (1.6, 20), (1.6, 18, "dark"), (0.3, 18)], "nickel", "z", 6)


def uprights(k):
    """The five small boards of the processors' power, on edge."""
    for i, (x, y, w, _) in enumerate(lay.VRMS):
        k.at(x, y, 0).box(w * 0.9, 5, 5, "wblack", z=0.1)
        k.box(w, 1.3, 26, "pcbg", z=3)
        n = max(1, round(w / 80))
        for j in range(n):
            for s, name in ((1, "vrm"), (-1, "vrm_b")):
                pic(k, name, (x + (j - (n - 1) / 2) * w / n, y + s * 0.7, 16), (-s, 0, 0), C, w / n, 25.6)
        for j in range(3 + i % 2):
            q = x + (j - 1.5) * w * 0.22
            for s in (-1, 1):
                k.at(q, y + s * 2.0, 8).box(7, 2.6, 7, "wblack")


def sinks(k):
    x, y, w, h = lay.COOLER
    k.at(x, y, 0).box(w - 4, h - 6, 3, "pcbg", z=0.2)
    k.box(w - 4, h - 8, 4, "sinkb", z=3.2, floor=True)
    for i in range(13):
        k.box(1.2, h - 10, 21, "sinkb", x=(i - 6) * 3.5, z=7.2)
    k.box(w, h, 1.4, "nickel", z=30, floor=True)
    k.at(x, y, 31.4).tube([(4.8, 0), (4.6, 1.2), (1.6, 1.4), (1.4, 0.8, "steeld"), (0.3, 0.8)], "steel", "z", 18)
    for s in (-1, 1):
        for t in (-1, 1):
            k.at(x + s * (w / 2 - 8), y + t * (h / 2 - 5), 0).tube(
                [(1.6, 0), (1.6, 33), (2.3, 33), (2.3, 34.6), (0.3, 34.8)], "steel", "z", 10
            )
            k.at(x + s * (w / 2 - 11.4), y + t * (h / 2 - 5), 31.42).box(4.4, 3.4, 0.04, "dark")
    for x, y in lay.CPUS:  # sockets under the processor modules, hidden in every photograph: ESTIMATE
        k.at(x + 8, y, 0).box(54, 48, 5.6, "wblack", z=0.1, top="socket")
        k.box(4, 30, 5, "wblack", x=29.4, z=0.1)
        for s in (-1, 1):
            for t in (-1, 1):
                k.at(x + 3.5 + s * 35.5, y + t * 31, 0).tube(
                    [(3.4, 0), (3.4, 5.4), (1.8, 5.4), (1.8, 3, "dark"), (0.3, 3)], "nickel", "z", 10
                )
    x, y, w, h = lay.PINFIN
    k.at(x, y, 0).box(w - 2, h - 2, 2.6, "pcbg", z=0.2)
    for s in (-1, 1):
        k.box(w, 3.2, 3.6, "frameg", y=s * (h / 2 - 1.6), z=2.2)
        k.box(3.2, h - 6.4, 3.6, "frameg", x=s * (w / 2 - 1.6), z=2.2)
    k.box(w - 7, h - 7, 2.4, "pinfin", z=2.8)
    for i in range(10):
        for j in range(10):
            if (i in (0, 1, 8, 9)) and (j in (0, 9)):
                continue
            k.box(1.7, 1.7, 9.5, "pinfin", x=(i - 4.5) * 3.0, y=(j - 4.5) * 3.0, z=5.2)
    x, y, w, h = lay.SINK
    k.at(x, y, 0).box(w * 0.78, h, 3, "alu", z=0.2)
    for i in range(6):
        for s in (-1, 1):
            k.box(3, 1.6, 9, "alu", x=s * w * 0.42, y=(i - 2.5) * h / 6, z=0.2)
    x, y = lay.BATTERY
    k.at(x, y, 0).box(26, 22, 2.6, "wblack")
    k.tube([(11.8, 2.6), (11.8, 5.6), (11, 6)], "tin", "z", 28)
    k.tube([(11, 6.0), (0.3, 6.0)], "tin", "z", 28)
    k.box(15, 6.4, 0.7, "steel", x=5, z=6.1)


def board(m, arts):
    k = Kit(arts, (lay.FACE, 0, 0))
    gateway_boards.sheet(k, "board", lay.OUTLINE[::-1], lay.BOX, "edge")
    for f in (discretes, connectors, uprights, sinks):
        f(k)
    # bodies of the rear sockets, on from what the closed model shows; u of zx6000_rear is 460 - b
    for u, w, c0, h, deep, c in ((94.2, 15.6, 0.2, 13.4, 17, "tin"), (148.2, 15.6, 0.2, 13.4, 17, "tin"), (192.3, 13.6, 0.2, 7.4, 13, "tin"), (212.7, 13.6, 0.2, 7.4, 13, "tin"), (233.1, 15.8, 0.2, 17.4, 17, "tin"),
                                 (261.8, 19, 0.2, 38, 14, "black"), (49.8, 60, 0.2, 9.4, 12, "tin"), (169.8, 7, 0.2, 7, 9, "blue"), (178.8, 7, 0.2, 7, 9, "blue")):  # fmt: skip
        bx(k, -325.4, -325.4 + deep, 460 - u - w / 2, 460 - u + w / 2, c0, h, c)
    return [k.make("bits_board", m["inside"])]


def memory(m, arts):
    """Eight 256 MB modules, their chips stacked in nines."""
    k = Kit(arts, (lay.FACE, 0, 0))
    w, h, c0 = 133.35 / 2, 31.75, 4.6
    for x, y in lay.FITTED:
        for s, name in ((1, "dimm1"), (-1, "dimm0")):
            pic(k, name, (x, y + s * 0.62, c0 + h / 2), (-s, 0, 0), C, 2 * w, h)
        for q in (-w, w):
            k.at(x + q, y, c0).box(0.05, 1.24, h, "edge")
        k.at(x, y, c0 + h).box(2 * w, 1.24, 0.05, "edge")
        for i in range(9):
            q = (i - 4) * 13.6
            for s in (1, -1):
                k.at(x + q, y + s * 1.9, c0 + 8.4).box(10.6, 2.5, 17, "chip")
        for q, z in ((-34, 19), (36, 22)):
            pic(k, "ramtag", (x + q, y + 3.18, c0 + z), (-1, 0, 0), C, 34, 7.6)
    return [k.make("bits_ram", m["inside"])]


# --- processors -------------------------------------------------------------------------------------------------


def cooler(k, z0, z1):
    """Round cooler: 64 copper blades leaning round a dark core, a fan sunk in their ring."""
    n, r0, r1, t, lean = 64, 25.5, 35.6, 0.034, 0.55
    k.tube(
        [(r0 + 0.2, z0), (r0 + 0.2, z1 - 1), (r0 - 0.3, z1 - 1), (r0 - 0.3, z0 + 8), (0.3, z0 + 8)], "copperd", "z", 32
    )
    k.tube([(r1 - 1, z0), (r1 - 0.6, z0 + 2.6), (r0, z0 + 2.6)], "copperd", "z", 32)
    for i in range(n):
        rings = []
        for f in (0.0, 0.5, 1.0):
            a, z = math.tau * i / n + lean * f, z0 + (z1 - z0) * f
            rings.append(
                k._add(
                    [
                        (r * math.cos(a + q), r * math.sin(a + q), z)
                        for r, q in ((r0, -t * 0.7), (r1, -t), (r1, t), (r0, t * 0.7))
                    ]
                )
            )
        for p, q in zip(rings, rings[1:], strict=False):
            for j, col in ((0, "copperd"), (1, "copperh"), (2, "copper")):
                k.poly([p + j, p + j + 1, q + j + 1, q + j], col)
        k.poly([rings[-1] + j for j in range(4)], "copperh")
    hub, top = 15.0, z1 - 3.0
    k.tube([(hub, z1 - 20), (hub, top - 0.8), (hub - 0.8, top)], "blade", "z", 26)
    k.coin(hub - 0.8, top + 0.02, "panaflo", 26)
    for i in range(7):
        rows = []
        for f in (0.0, 0.5, 1.0):
            q, a = hub * 0.98 + (r0 - 1.2 - hub) * f, math.tau * i / 7 + 0.35 * f
            rows.append(
                k._add(
                    [
                        (q * math.cos(a - 0.4), q * math.sin(a - 0.4), top - 2),
                        (q * math.cos(a + 0.4), q * math.sin(a + 0.4), top - 13),
                    ]
                )
            )
        for p, q in zip(rows, rows[1:], strict=False):
            k.poly([p, p + 1, q + 1, q], "blade")
            k.poly([q, q + 1, p + 1, p], "blade")


def processor(m, arts, i):
    x, y = lay.CPUS[i]
    k = Kit(arts, (lay.FACE, -x, y))
    a0, a1, half = -43.0, 57.6, 35.0
    # module, base plate with its folded rims
    k.at(8, 0, 0).box(86, 62, 5, "pcbg", z=6.1, floor=True)
    bx(k, a0, a1, -half, half, 11.2, 14.4, "nickel")
    for s in (-1, 1):
        bx(k, a0 + 8, a1 - 8, *sorted((s * half, s * (half - 1.6))), 5, 17, "nickeld")
        for q in (a0 + 7, a1 - 14):
            bx(k, q - 5, q + 5, *sorted((s * half, s * (half - 9))), 14.4, 17.4, "nickel")
    bx(k, a1 - 1.4, a1, -half + 6, half - 6, 8, 18.5, "nickeld")
    k.at(0, 0, 0)
    cooler(k, 14.4, 58.0)
    for a in (-32.0, 39.0):
        for b in (-31.0, 31.0):
            k.at(a, b, 14.4).tube([(1.7, 0), (1.7, 34)], "steel", "z", 8)
            for j in range(8):  # spring
                k.tube([(2.2, 4 + 3.0 * j), (3.3, 5 + 3.0 * j), (2.2, 6 + 3.0 * j)], "spring", "z", 10)
            k.tube([(4.2, 29), (4.2, 33.6), (3.8, 34), (2.0, 34), (2.0, 32.6, "dark"), (0.3, 32.6)], "steel", "z", 12)
    pic(k, "cputag", (51.0, 0, 14.46), (0, -1, 0), (1, 0, 0), 40, 9)
    # power pod: two boards with sinks between them
    p0, p1 = -134.0, -45.0
    c = (p0 + p1) / 2
    bx(k, p0, p1, -half, half, 6.0, 7.6, "pcbg")
    bx(k, p0, p1, -half, half, 24.0, 25.6, "podgreen")
    pic(k, "pod", (c, 0, 25.66), A, B, p1 - p0, 2 * half)
    for s in (-1, 1):
        bx(k, p0 + 6, p1 - 14, *sorted((s * 33, s * 25)), 7.6, 24, "tin")
        for q in range(5):
            bx(k, p0 + 10 + 15 * q, p0 + 17 + 15 * q, *sorted((s * 34, s * 33)), 9, 22, "wblack" if q % 2 else "alud")
    bx(k, p0 + 10, p1 - 10, -22, 22, 8, 22, "wblack")
    for a, b in lay.FETS:
        k.at(c + a, b, 25.7).box(7.4, 6.2, 2.2, "chip")
        k.box(6.4, 1.6, 0.8, "tin", y=-3.6)
    for a, b in ((p1 - 14, 30), (p0 + 31, 30), (p1 - 14, -30), (p0 + 31, -30)):
        k.at(a, b, 25.7).screw(3.0, 0, 1.4)
    pic(k, "incep", (-42.2, 0, 14.5), (0, 1, 0), (-1, 0, 0), 62, 8)
    # leads: the pod's plug and the fan's
    k.at()
    end = [(-118.0, -52.0), (-104.0, 40.0)][i]
    s = -1 if i == 0 else 1
    for j in range(8):
        d, h, col = (j % 4 - 1.5) * 2.2, 3.0 * (j // 4), "wred" if j % 4 < 2 else "wblack"
        k.lead(
            [
                (p0 + 3, 8 + d, 16 + h),
                (p0 - 7, 8 + d, 19 + h),
                (p0 - 9 + d, s * 16, 34 + h),
                (p0 - 2 + d, s * 32, 38 + h),
                (end[0] + d, end[1] - s * 14, 36 + h),
                (end[0] + d, end[1], 34 + h),
            ],
            1.05,
            col,
            5,
            4,
        )
    k.at(end[0], end[1] + s * 7, 29).box(12, 22, 11, "clear")
    for j, col in enumerate(("wblack", "wred", "wyellow")):
        k.at().lead([(35.2, -10 + j, 22), (46, -14 + j, 26 + j), (58, -20 + j, 20), (66, -14 + j, 9)], 0.65, col, 4, 4)
    k.at(66.5, -11, 4).box(7, 5, 6, "white")
    return [k.make("bits_cpu", m["inside"])]
