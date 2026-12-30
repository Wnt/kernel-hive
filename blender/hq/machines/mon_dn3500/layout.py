"""Where every part sits on the circuit boards inside the Apollo 15-inch colour monitor. No picture of the inside is known: all of this is an
ESTIMATE, a colour chassis of the time for the maker's numbers (table 11-2: 50 kHz lines, separate R, G, B with sync on green, mains
switchable, under 200 W). Large parts are placed by hand, small ones by `scatter` in the room that is left.

Millimetres from the lower left corner of each board. No Blender, no Pillow: artwork and model both read these tables."""

import random

from machines.ibm5160.layout import Board

# lower left corners in the frame of mon_dn3500_dim
DEFL = (6.0, -22.0, 115.0)  # lies on the chassis under the tube, seen from above
SUPP = (-160.0, -22.0, 115.0)
VIDEO = (156.0, 210.0, 196.0)  # stands at the right side, parts towards the tube
NECK = (48.0, 186.0, 189.0)  # on the base of the tube, parts to the rear
CTRL = (20.0, -170.0, 78.0)  # behind the marks of the front
HOLE = (48.0, 44.0)  # the tube's base on the neck board
FLYBACK = (104.0, 150.0)
NEAT = [(0, 0, 0, 0), (100, 0, 100, 0), (0, 100, 0, 100), (100, 100, 100, 100)]
SMALL = {
    "res": (6.2, 1.9),
    "diode": (5.9, 1.9),
    "disc": (3.7, 1.9),
    "bigres": (8.2, 2.7),
    "can": (3.6, 3.6),
    "orangecap": (6.6, 3.6),
    "teal": (9.8, 3.1),
}
MORE = {"can": {"d": 6.3, "h": 11.0, "col": "greycan"}, "orangecap": {"w": 11.0, "d": 5.0, "h": 9.0}}


def scatter(b, seed, wanted, keep=()):
    """Small parts at random free places on a 2.54 mm grid. `keep`: rectangles x0, y0, x1, y1 that stay bare."""
    rng = random.Random(seed)
    taken = list(keep)
    for kind, a, h, turn, kw in b.bits:
        u, v = SMALL.get(
            kind, (kw.get("w", kw.get("d", 2 * kw.get("r", 6))) / 2 + 1, kw.get("d", 2 * kw.get("r", 6)) / 2 + 1)
        )
        if kind == "can_lying":
            u, v = kw["ln"] / 2 + 3, kw["r"] + 0.6
        u, v = (v, u) if turn == 90 else (u, v)
        taken.append((a - u, h - v, a + u, h + v))
    for a, h, n, wide, turn, *_ in b.dips:
        u, v = wide / 2 + 2, n * 1.27 + 2
        u, v = (v, u) if turn == 90 else (u, v)
        taken.append((a - u, h - v, a + u, h + v))
    for kind, count in wanted:
        for _ in range(count):
            for _ in range(60):
                turn = rng.choice((0, 90))
                u, v = SMALL[kind][:: -1 if turn else 1]
                a = round(rng.uniform(u + 2, b.w - u - 2) / 2.54) * 2.54
                h = round(rng.uniform(v + 2, b.h - v - 2) / 2.54) * 2.54
                q = (a - u, h - v, a + u, h + v)
                if all(q[2] < t[0] or q[0] > t[2] or q[3] < t[1] or q[1] > t[3] for t in taken):
                    b.bit(kind, a, h, turn, **MORE.get(kind, {}))
                    taken.append(q)
                    break
    return b


def deflection():
    b = Board("dn_defl", 146.0, 236.0, NEAT)
    for x, y, d, h in (
        (20, 214, 18, 32),
        (42, 214, 16, 26),
        (62, 216, 13, 22),
        (18, 60, 16, 26),
        (38, 58, 12, 20),
        (130, 60, 16, 30),
    ):
        b.bit("can", x, y, 0, d=d, h=h, col="cap")
    b.bit("linearity", 60, 96, 0, w=16.0, d=36.0)
    b.bit("ring", 28, 92, 0, w=30.0, d=30.0)
    b.bit("driver", 62, 140, 0, w=28.0, d=34.0)
    b.many("orangecap", [(28, 122), (28, 136), (28, 150)], 0, w=24.0, d=9.0, h=16.0)
    b.many("orangecap", [(96, 104), (118, 104)], 90, w=22.0, d=8.0, h=15.0)
    b.many("teal", [(60, 176), (60, 184), (60, 192)])
    b.many("pot", [(12 + 13 * i, 12) for i in range(7)], col="white", w=10.0, d=10.0)
    b.dip(66, 36, 16, "", 90)
    b.dip(100, 36, 14, "", 90)
    b.dip(40, 36, 8, "", 90)
    b.bit("strip", 122, 14, 0, n=5, col="ivory", w=34.0, d=9.0)
    return scatter(
        b,
        11,
        [("orangecap", 8), ("can", 11), ("bigres", 9), ("res", 52), ("diode", 13), ("disc", 18)],
        [(76, 112, 134, 190), (100, 196, 146, 236)],
    )


def supply():
    b = Board("dn_supp", 150.0, 236.0, NEAT)
    b.bit("orangecap", 26, 210, 0, w=32.0, d=16.0, h=17.0, col="yellowbox")
    b.bit("toroid", 62, 208, 0, r=14.0, col="copper", w=30.0, d=32.0)
    b.many("can", [(26, 160), (26, 122)], 0, d=30.0, h=46.0, col="cap")
    b.bit("transformer", 92, 128, 0, w=58.0, d=56.0)
    for x, y, d, h in (
        (70, 80, 16, 30),
        (90, 80, 16, 30),
        (110, 80, 16, 26),
        (130, 80, 13, 22),
        (70, 58, 13, 22),
        (90, 58, 13, 22),
        (110, 58, 10, 16),
    ):
        b.bit("can", x, y, 0, d=d, h=h, col="cap")
    b.bit("bobbin", 130, 54, 0, r=9.0)
    b.many("bluer", [(62, 176), (62, 184)], 0, w=17.0, d=5.0)
    b.bit("pot", 60, 30, 0, col="blue2", w=10.0, d=10.0)
    b.bit("strip", 118, 14, 0, n=5, col="ivory", w=34.0, d=9.0)
    b.bit("strip", 118, 224, 0, n=3, col="ivory", w=22.0, d=9.0)
    b.dip(88, 32, 8, "", 90)
    return scatter(
        b,
        12,
        [("orangecap", 6), ("can", 7), ("bigres", 7), ("res", 32), ("diode", 12), ("disc", 12)],
        [(4, 18, 50, 100), (92, 160, 146, 212)],
    )


def video():
    """Three equal rows, one a colour, and the sync separator."""
    b = Board("dn_video", 140.0, 100.0, NEAT)
    for i in range(3):
        y = 20 + 27 * i
        b.dip(48, y, 16, "", 90)
        b.dip(84, y, 14, "", 90)
        b.bit("pot", 106, y + 6, 0, col="blue2", w=10.0, d=10.0)
        b.bit("can", 120, y, 0, d=8, h=12, col="cap")
        b.bit("multi", 12, y, 90, col="white", w=10.0, d=10.0)
    return scatter(b, 13, [("can", 6), ("res", 36), ("diode", 5), ("disc", 18)])


def neck():
    b = Board("dn_neck", 96.0, 104.0, NEAT)
    b.many("orangecap", [(14, 30), (14, 44), (82, 30)], 90, w=12.0, d=6.0, h=10.0)
    b.many("pot", [(18, 10), (40, 10), (62, 10)], col="white", w=10.0, d=10.0)
    b.bit("can", 84, 50, 0, d=10, h=16, col="cap")
    return scatter(b, 14, [("bigres", 4), ("res", 14), ("diode", 5), ("disc", 8)], [(28, 24, 68, 64), (4, 68, 92, 102)])


def controls():
    b = Board("dn_ctrl", 126.0, 24.0, NEAT)
    b.many("res", [(34, 8), (34, 14), (74, 8)])
    b.bit("strip", 84, 17, 0, n=5, col="ivory", w=34.0, d=9.0)
    return b


def boards():
    return {b.name: b for b in (deflection(), supply(), video(), neck(), controls())}
