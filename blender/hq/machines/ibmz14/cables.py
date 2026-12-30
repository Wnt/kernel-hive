"""Cords, hoses and fibres of the IBM z14, along the ways the photograph of the open machine shows. x from the left of the frame, depth
into it, z from the floor. Both the number of cords and their exact ends are ESTIMATES: a machine room fits its own."""

import random

from machines.ibmz14 import layout as lay
from machines.ibmz14.units import coupling, D

FIBRE = ("zx_yellow", "zx_orange", "zx_aqua", "zx_lilac", "zx_blue")


def bundle(s, pts, n, r, wide, col="zx_cord", seed=1, sides=4, per=3):
    """n cords side by side along one way, each a little off it."""
    rnd = random.Random(seed)
    for i in range(n):
        a, b = rnd.uniform(-wide, wide), rnd.uniform(-wide * 0.5, wide * 0.5)
        s.cord(
            [
                (x + a * (0.5 + 0.5 * (k % 2)), max(y + b, 14), z + a * 0.6 + rnd.uniform(-2, 2))
                for k, (x, y, z) in enumerate(pts)
            ],
            r,
            col if isinstance(col, str) else col[i % len(col)],
            sides,
            per,
        )


def straps(s, spots, r=15):
    for x, y, z, ax in spots:
        s.rod(x, y, z, r, *({"z": (z - 5, z + 5), "x": (x - 5, x + 5)}[ax]), "zx_foam", ax, 8)


def frame_z(own):
    s = own()
    for i, z in enumerate(lay.BATTERIES["z"]):  # each battery's cord to the bulk power enclosure
        s.block(251, 279, D - 44, D - 20, z + 28, z + 60, "zx_black2")
        s.cord(
            [
                (279, D - 34, z + 46),
                (330, D - 38, z + 52),
                (430, D - 44, z + 48),
                (604, D - 46, z + 14),
                (676, D - 46, z - 60 - 40 * i),
                (700, D - 34, 1690),
                (706, D - 24, 1500),
            ],
            6.5,
            per=5,
            n=7,
        )
    for k in (3, 4):  # converter outputs
        z = lay.BPR_Z[k]
        s.cord([(440, D - 24, z + 12), (520, D - 44, z + 4), (610, D - 46, z - 40), (690, D - 40, z - 90)], 5)
    bundle(
        s,
        [(112, D - 24, 1352), (240, D - 34, 1346), (400, D - 36, 1350), (560, D - 34, 1344), (706, D - 26, 1360)],
        9,
        5,
        7,
        seed=3,
    )
    for i in range(10):
        x = 150 + i * 43
        s.cord([(x, D - 8, 1376), (x + 8, D - 30, 1366), (x + 50, D - 36, 1348)], 4, per=3)
    bundle(
        s,
        [(712, 60, 1780), (712, 52, 1480), (712, 92, 1330), (710, 104, 900), (710, 104, 500), (706, 96, 200)],
        6,
        5.5,
        6,
        seed=5,
    )
    straps(s, [(712, 56, 1600, "z"), (711, 101, 1120, "z"), (710, 106, 700, "z")])
    fan(s, (417, 114), 390, 7, 60)


def fan(s, drawers, x1, seed, low):
    """Coloured fibres from the cards of the lower drawers, gathered in the middle and led out through the floor."""
    rnd = random.Random(seed)
    for z in drawers:
        for i, c in enumerate(lay.CARDS):
            if i not in lay.FILLED or rnd.random() < 0.15:
                continue
            x, up = c + 11, z + rnd.choice((86, 112))
            col = rnd.choice(FIBRE)
            t = x1 + rnd.uniform(-26, 26)
            y = 36 + rnd.uniform(-8, 8)
            s.block(x - 4, x + 4, 60, 82, up - 5, up + 5, "zx_black2" if i % 3 else "zx_blue2")
            s.cord(
                [
                    (x, 62, up),
                    (x + (t - x) * 0.25, y + 4, up - 24),
                    (t, y, min(up - 90, z - 10)),
                    (t + rnd.uniform(-9, 9), y, max(low, (z - 10) * 0.6)),
                    (t, y + 10, low),
                ],
                2.0,
                col,
                4,
                3,
            )


def frame_a(own):
    s = own()
    z = lay.BATTERIES["a"][0]
    s = own("battery_a")
    s.block(251, 279, D - 44, D - 20, z + 28, z + 60, "zx_black2")
    s.cord(
        [
            (279, D - 34, z + 46),
            (360, D - 44, z + 50),
            (470, D - 48, z + 34),
            (560, D - 46, z - 6),
            (598, D - 44, z + 4),
            (560, D - 40, z + 30),
            (470, D - 34, z + 30),
        ],
        6.5,
        n=7,
        per=5,
    )
    s = own()
    top = lay.PCIE_A[1] + 240  # the arch of cords over the fifth drawer, down its right side
    bundle(
        s,
        [
            (86, 60, 1520),
            (92, 40, top - 90),
            (170, 34, top + 6),
            (360, 30, top + 20),
            (560, 32, top + 8),
            (676, 36, top - 70),
            (694, 40, 1600),
            (690, 52, 1500),
        ],
        9,
        5,
        12,
        seed=11,
    )
    straps(s, [(250, 32, top + 14, "x"), (430, 30, top + 18, "x")], 19)
    for i in range(5):
        s.cord(
            [
                (155 + 26 * i, 62, 1590),
                (260 + 20 * i, 38, 1580),
                (460, 32, 1548 - 6 * i),
                (610, 36, 1512 - 4 * i),
                (700, 46, 1480),
                (713, 50, 1300),
            ],
            3.6,
            ("zx_lilac", "zx_aqua", "zx_lilac", "zx_orange", "zx_yellow")[i],
            5,
        )
    rnd = random.Random(14)
    for k, z in enumerate(lay.CPC_Z):  # cables between the drawers, fanout cables, the cooling hose
        s, floor = own("cpc_cords" if k == 0 else "cords"), 746 if k == 3 else 0
        for i in range(8):
            x = lay.FANOUT[i] + 18
            if (i + k) % 4 == 3:
                continue
            e = -1 if i < 5 else 1
            s.cord(
                [
                    (x, D - 2, z + 118),
                    (x + 4 * e, D - 40, z + 104),
                    (x + 34 * e + rnd.uniform(-12, 12), D - 46, z + 46),
                    (x + 66 * e, D - 42, max(floor, z - 4 + rnd.uniform(-18, 18))),
                    (max(60, min(690, x + 150 * e)), D - 34, max(floor, z - 20)),
                ],
                5,
                n=5,
                per=3,
            )
        s.block(612, 634, D - 54, D - 14, z + 150, z + 172, "zx_grey")
        s.cord(
            [
                (607, D - 16, z + 161),
                (596, D - 48, z + 158),
                (500, D - 52, z + 138),
                (300, D - 54, z + 128),
                (150, D - 48, z + 132),
                (70, D - 30, z + 140),
            ],
            11,
            "zx_foam",
            7,
            4,
        )
        s.cord(
            [(641, D - 16, z + 161), (662, D - 50, z + 160), (700, D - 52, z + 154), (712, D - 32, z + 140)],
            11,
            "zx_foam",
            7,
            3,
        )
        for i in range(2):
            s.cord(
                [
                    (570 + 38 * i, D - 4, z + 84),
                    (610 + 20 * i, D - 44, z + 60),
                    (670, D - 50, z + 30 - 14 * i),
                    (704, D - 46, z + 80),
                ],
                5.5,
            )
        for dx in (0, 1):  # white cable flags
            q = 250 + 210 * dx + 30 * (k % 2)
            s.block(q, q + 16, D - 51, D - 50, z + 40, z + 104, "zx_white")
    y = D + 66
    for x, z, to in ((222, 640, -1), (410, 640, 1), (190, 220, -1), (380, 220, 1)):  # hoses of the two pumps
        s = own("pump_hoses" if to < 0 else "cords")
        a = coupling(s, x, z, y)
        if z > 400:
            s.cord(
                [a, (x + 6, 22, z - 8), (x + 46, 24, z - 26), (x + 70, 40, z + 30), (x + 62, 70, z + 92)],
                17,
                "zx_foam",
                7,
                4,
            )
        else:
            s.cord(
                [a, (x + 6, 22, z - 6), (x + 44, 24, z - 22), (x + 40, 44, z - 38), (x - 10, 74, z - 34)],
                17,
                "zx_foam",
                7,
                4,
            )
        s.rod(x, 0, z, 24.6, y - 110, y - 100, "zx_yellow", n=14)
    s = own()
    s.cord([(640, 70, 745), (668, 40, 740), (676, 36, 690), (560, 30, 620), (478, 40, 628)], 17, "zx_foam", 7, 4)
    bundle(
        s,
        [(713, 50, 1300), (713, 40, 1000), (706, 38, 700), (704, 40, 400), (690, 44, 260), (640, 60, 100)],
        10,
        2.2,
        5,
        FIBRE,
        21,
        4,
    )
    for i in range(5):
        s = own("cords" if i % 2 else "pump_hoses")
        s.cord(
            [
                (166 + 187 * (i % 2), y - 6, 160 + (238, 284, 306, 350, 238)[i]),
                (190 + 187 * (i % 2), 44, 400),
                (260 + 90 * (i % 2), 30, 300),
                (240 + 90 * (i % 2), 40, 180),
            ],
            3,
            per=4,
        )


def rear_a(own):
    """Behind frame A: cords of the supplies, the arch over the drawers, the cords along the shelf."""
    s = own()
    bundle(
        s,
        [
            (70, 50, 1480),
            (80, 40, 1560),
            (180, 34, 1610),
            (380, 32, 1620),
            (570, 34, 1600),
            (690, 40, 1520),
            (698, 46, 1300),
        ],
        8,
        5,
        10,
        seed=31,
    )
    for z in lay.CPCR_Z:
        for q in (4, 267):
            x = lay.CPCR_X + q
            s.cord(
                [(x + 217, D - 38, z + 28), (x + 226, 24, z + 60), (x + 236, 30, z + 110), (x + 232, 60, z + 150)], 5.5
            )
        s.cord(
            [
                (lay.CPCR_X + 310, 26, z + 36),
                (lay.CPCR_X + 420, 18, z + 74),
                (560, 18, z + 70),
                (640, 26, z + 40),
                (706, 40, z + 20),
            ],
            8,
            n=6,
        )
        s.cord(
            [
                (lay.CPCR_X + 48, 26, z + 36),
                (lay.CPCR_X + 110, 16, z + 78),
                (lay.CPCR_X + 250, 16, z + 76),
                (560, 16, z + 60),
                (700, 36, z + 6),
            ],
            7,
            n=6,
        )
    bundle(s, [(70, 30, 460), (200, 24, 470), (380, 22, 458), (560, 24, 464), (700, 36, 470)], 5, 6, 8, seed=33)
    bundle(s, [(702, 44, 1300), (706, 38, 1000), (704, 36, 760), (702, 40, 480)], 6, 6, 8, seed=35)


def rear_z(own):
    s = own()
    bundle(s, [(706, 50, 1760), (704, 44, 1400), (706, 44, 900), (704, 46, 400), (690, 60, 180)], 5, 5.5, 9, seed=41)
    straps(s, [(705, 44, 1200, "z"), (705, 44, 640, "z")])
    fan(s, (724, 417), 390, 43, 60)
