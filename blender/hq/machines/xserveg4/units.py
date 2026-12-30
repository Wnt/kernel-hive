"""What else is inside the Xserve G4: plate over the drives, power supply, blowers, optical drive, lock rod and the flat cables."""

import math

from machines.xserveg4 import layout as lay
from machines.dc5800.units import bx, pic
from machines.xserve.board import kit
from machines.xserve.units import plate, strip


def case(m, arts):
    """What stays in the housing: plate over the bays, walls between them, film and studs on the floor, the strut between the blowers."""
    k = kit(arts)
    z = lay.CAGE_Z
    x0, d0, x1, d1 = lay.CAGE
    plate(k, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], z - 0.8, z, "case", "cage", lay.CAGE)
    bx(k, x0, x1, d1 - 0.8, d1, z - 5, z - 0.8, "case")
    for x in (-218.8, -109.7, 0.0, 109.7, 218.8):
        bx(k, x - 0.5, x + 0.5, 40, 232, 1.05, z - 0.8, "cased")
    a, b, c, d = lay.SHADE
    plate(k, [(a, b), (c, b), (c, d), (a, d)], 1.05, 1.5, "film")
    a, b, c, d = lay.STRUT
    bx(k, a, c, b, d, 1.05, 34.0, "grayc")
    for x, d in (*lay.SCREWS, lay.KNOB):
        k.at(x, d).tube([(3.0, 1.0), (3.0, lay.ZB - 1.7)], "silver", "z", 8)
    for x, d in ((-150, 268), (-30, 262), (128, 262)):
        k.at(x, d).tube([(2.6, 1.0), (2.6, lay.LINK_Z - 1.7)], "silver", "z", 8)
    for x, d in ((-209, 283), (212, 277)):  # orange levers that let the housing leave the rack
        k.at(x, d, 1.0).box(14, 11, 38, "orangeb", z=0.0, taper=0.8)
    k.at(-188, 228, z).box(24, 26, 3.4, "nylon", z=0.02, taper=0.4)  # holder of the lock rod
    k.at(174, 146, z).box(12, 22, 4.0, "nylon", z=0.02, taper=0.4)
    return [k.make("bits_case", m["inmetal"])]


def supply(m, arts):
    k = kit(arts)
    x0, d0, x1, d1 = lay.PSU
    bx(k, x0, x1, d0, d1, 1.4, 41.2, "psu")
    bx(k, 104, x0 + 6, 397, 475, 31.0, 41.2, "psu")  # neck over the plug on the logic board
    x, d, a, b, h = lay.POWER_IN
    bx(k, x - 9.5, x + 9.5, d - 34, d + 34, lay.ZB + h + 0.4, 31.0, "grayc")
    w, e, a, b = lay.PSU_LABEL
    pic(k, "psulabel", (w, e, 41.24), (0, 1, 0), (-1, 0, 0), b, a)
    for x, d in ((128, 382), (212, 382), (128, 698), (212, 698), (214, 540), (126, 540)):
        k.at(x, d, 41.2).tube([(2.6, 0.02), (2.4, 0.4), (1.4, 0.45)], "zinc", "z", 10)
    bx(k, 166, 206, d0 - 20, d0, 6, 36, "sock")  # black guard of the leads at the front
    for i in range(6):
        bx(k, 168 + 6.4 * i, 171 + 6.4 * i, d0 - 20.05, d0 - 1, 36.0, 36.05, "dark")
    for i in range(3):
        bx(k, 176, 206, 664 + 7 * i, 666 + 7 * i, 41.2, 41.5, "psu")
    bx(k, 144, 163, d0 - 76, d0 - 57, 16, 27, "white")  # plug on the interconnect board
    for i in range(6):
        y = 146 + 3 * i
        k.at().wire(
            [(y, d0 - 58, 21 + 2 * (i % 2)), (y + 1, d0 - 40, 26), (y + 8, d0 - 26, 27), (y + 16, d0 - 14, 24)],
            1.0,
            ("wred", "wyellow", "wblack")[i % 3],
            5,
        )
    return [k.make("bits_psu", m["inmetal"])]


def blower(m, arts, i):
    """Radial blower: it draws air in from above and below and blows it to the rear."""
    k = kit(arts)
    x, d = lay.BLOWERS[i]
    r = lay.BLOWER_R
    n = 30
    ring = [(x + r * math.cos(t), d + r * math.sin(t)) for t in (math.pi * (0.5 + j / n * 1.5) for j in range(n + 1))]
    body = [*ring, (x + r + 1, d + 6), (x + r + 1, d + r + 1), (x, d + r + 1)]
    plate(k, body, 3.0, 40.0, "blower")
    hole = 33.0
    k.at(x, d, 40.0).tube(
        [
            (r - 5, 0.02),
            (r - 5.6, 0.9),
            (hole + 1, 0.9),
            (hole, 0.4),
            (hole, 0.06, "dark"),
            (19.6, 0.06, "blowerl"),
            (19.6, 1.2, "blowerl"),
            (18.6, 1.6, "blowerl"),
        ],
        "blower",
        "z",
        40,
    )
    for j in range(28):
        t = 2 * math.pi * j / 28
        c, s = math.cos(t), math.sin(t)
        q = [
            (x + 31.6 * c, d + 31.6 * s),
            (x + 23.0 * math.cos(t + 0.22), d + 23.0 * math.sin(t + 0.22)),
            (x + 23.0 * math.cos(t + 0.27), d + 23.0 * math.sin(t + 0.27)),
            (x + 31.6 * math.cos(t + 0.05), d + 31.6 * math.sin(t + 0.05)),
        ]
        plate(k, q, 40.05, 40.7, "blowerl")
    k.at(x, d, 41.62).tube([(14.0, 0.0), (13.8, 0.12)], "hub", "z", 28)
    k.at(x, d, 41.75).box(12, 3.0, 0.05, "wblack")
    k.at(x, d - 6, 41.75).box(16, 1.2, 0.05, "wblack")
    k.at(x + r + 1.05, d + 28, 21).box(0.05, 36, 32, "dark")
    for a, b in ((-r + 6, r - 4), (r - 2, r - 6), (-20, -r + 2)):
        k.at(x + a, d + b, 40.0).tube([(4.4, 0.02), (4.4, 1.4), (2.2, 1.4), (2.0, 0.4, "dark")], "blower", "z", 12)
    for j, c in enumerate(("wred", "wyellow", "wblack")):
        k.at().wire(
            [
                (x + 18 + j * 1.6, d + 2, 41.8),
                (x + 34 + j, d + 1 - j, 41.9),
                (x + r - 1, d - 6 + j, 40.8),
                (x + r + 1.6, d - 12, 30),
                (x + r + 2, d - 30, 18),
            ],
            0.75,
            c,
            4,
        )
    return [k.make("bits_blower", m["inside"])]


def optical(m, arts):
    """Slot-loading drive in its tin tray, one corner cut off."""
    z0, z1 = lay.OPTICAL_Z
    p = lay.OPTICAL
    k = kit(arts)
    plate(k, list(p), z0, z1 - 0.8, "zinc")
    plate(
        k,
        [
            (p[0][0] + 0.8, 7),
            (p[1][0] - 0.8, 7),
            (p[2][0] - 0.8, p[2][1] - 0.4),
            (p[3][0] - 0.4, p[3][1] - 0.8),
            (p[4][0] + 0.8, p[4][1] - 0.8),
        ],
        z1 - 0.8,
        z1,
        "zinc",
    )
    pic(k, "yellow", (146, 88, z1 + 0.03), (0, 1, 0), (-1, 0, 0), 76, 84)
    for x, d in ((96, 10), (214, 10), (96, 128), (194, 126), (214, 92)):
        k.at(x, d, z1).tube([(1.5, 0.02), (1.2, 0.3)], "steeld", "z", 10)
    bx(k, 100, 124, 132, 135, 32.6, 38.6, "sock")
    pic(k, "disk_b", (150, 68, z0 - 0.02), (-1, 0, 0), (0, 1, 0), 60, 87)
    return [k.make("bits_optical", m["inmetal"])]


def flex(m, arts):
    """Orange film cable of the CD drive: over the plate, down behind the bays, across to the interconnect board."""
    k, z = kit(arts), lay.CAGE_Z
    a, b = lay.FLEX
    rows = [
        ((a, 135.6, 36.0), (b, 135.6, 36.0)),
        ((a, 141, z + 0.5), (b, 141, z + 0.5)),
        ((a, 252.6, z + 0.5), (b, 252.6, z + 0.5)),
        ((a, 256, z - 3), (b, 256, z - 3)),
        ((a, 262, z - 5), (b, 262, z - 5)),
        ((a, 288, z - 5), (b, 288, z - 5)),
    ]
    strip(k, rows, "flex")
    bx(k, a, b, 158, 206, z + 0.86, z + 1.0, "sock")  # black tape
    strip(
        k,
        [
            ((b - 1, 262, z - 4.6), (b - 1, 288, z - 4.6)),
            ((b + 34, 262, z - 4.2), (b + 34, 288, z - 4.2)),
            ((190, 262, z - 6), (190, 288, z - 6)),
            ((193, 262, z - 9), (193, 288, z - 9)),
            ((193, 262, 19), (193, 288, 19)),
        ],
        "flex",
    )
    return [k.make("bits_flex", m["inside"])]


def lock_rod(m, arts):
    k = kit(arts)
    k.at(-187.97, 0, 36.0)
    rod = [
        (1.5, 9.4),
        (1.5, 14),
        (2.4, 14.2),
        (2.4, 150),
        (3.6, 150.2),
        (3.6, 154),
        (2.4, 154.2),
        (2.4, 212),
        (3.6, 212.2, "nylon"),
        (3.6, 236, "nylon"),
        (2.4, 236.2),
    ]
    k.tube(rod, "silver", "y", 14)
    k.at(-187.97, 241, 32.6).box(12, 4, 7.6, "steeld", floor=True)
    return [k.make("bits_rod", m["inmetal"])]


def ribbon(m, arts):
    """Grey flat cable between the panel board and the interconnect board, black tape on both ends."""
    k, z = kit(arts), lay.CAGE_Z
    a, b = -124.0, -81.0
    rows = [
        ((a, 53, z + 8), (b, 53, z + 8)),
        ((a, 62, z + 1.0), (b, 62, z + 1.0)),
        ((a, 252, z + 1.0), (b, 252, z + 1.0)),
        ((a, 258, z - 3), (b, 258, z - 3)),
        ((a, 266, 24), (b, 266, 24)),
        ((a, 268, 21.6), (b, 268, 21.6)),
    ]
    strip(k, rows, "ribbon", t=0.9)
    for d0, d1 in ((63, 84), (226, 251)):
        bx(k, a - 0.3, b + 0.3, d0, d1, z + 0.8, z + 2.1, "sock")
    bx(k, a, b, 52.4, 56, z + 5, z + 10.6, "sock")
    return [k.make("bits_ribbon", m["inside"])]


def lead(m, arts):
    """Braided FireWire lead from the front to the interconnect board: blue, yellow and white, taped in three places."""
    k, z = kit(arts), lay.CAGE_Z
    for j in range(4):
        path = [
            (-142 + 2 * math.cos(j * 1.57 + i * 1.1), 54 + 9.8 * i, z + 2.6 + 1.2 * math.sin(j * 1.57 + i * 1.1))
            for i in range(21)
        ]
        path += [(-140, 262, z - 4), (-139.5, 267, 22)]
        k.at().wire(
            path,
            1.0,
            ("wyellow", "enamel", "wwhite", "wblack")[j]
            if "enamel" in arts["xt"]["patch"]
            else ("wyellow", "navy", "wwhite", "wblack")[j],
            4,
        )
    for d in (64, 130, 222):
        k.at(-142, d, z + 0.3).box(8.4, 24, 4.6, "sock", floor=True, taper=0.6)
    bx(k, -147, -133, 49, 57, z + 4, z + 10, "white")
    return [k.make("bits_lead", m["inside"])]


def disk(m, arts, i):
    """Controller of the drive, seen when the module is held up."""
    from machines.xserveg4.front import MODULES, MZ

    k = kit(arts)
    pic(k, "disk_b", (sum(MODULES[i]) / 2, 74 + 95.3, MZ[0] + 1.55), (-1, 0, 0), (0, 1, 0), 101, 103)
    return [k.make("bits_disk", m["inside"])]
