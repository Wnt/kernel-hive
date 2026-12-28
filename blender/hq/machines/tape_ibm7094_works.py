"""The works behind the deck of a 729: reel clutches, belts, motors, blowers. After figures 18, 19, 52 and 54 of the CE manual 223-6988 and a
colour photo of the clutch from the rear. Places are read from the figures, so depths are good to about a centimetre."""

import math

from machines import tape_ibm7094_case as case
from machines.ibm7094_wire import W

Y = case.DECK + 14
HX, HZ = 146, case.HUBS[2]
MX, MZ, MR = 188, 1150, 27  # drive motors
PITCH = 11
CENTRE, REAR = Y + 58, Y + 100  # first groove of the forward and of the reverse clutch
DRUM = 75


def drum(k, y, n):
    """One clutch housing: a pulley with n grooves."""
    p = [(DRUM - 8, y - 8), (DRUM + 5, y - 7), (DRUM + 5, y - 3)]
    for i in range(n):
        q = y + PITCH * i
        p += [(DRUM + 4, q - 1.4), (DRUM - 1, q), (DRUM - 1, q + PITCH - 2.4), (DRUM + 4, q + PITCH - 1)]
    e = y + PITCH * n
    return [*p, (DRUM + 5, e + 5), (DRUM - 6, e + 7)]


def lugs(k, x, y, z, s):
    """Two slip-ring brushes with their red insulated lugs and yellow leads, as in the photo."""
    for d in (0, 26):
        k.slab(x - 11, x + 11, y - 8, y + 9, z - d - 11, z - d + 11, "black", 1.5)
        k.slab(x + s * 11 - 3, x + s * 11 + 3, y - 10, y + 12, z - d - 3, z - d + 3, "brass")
        k.slab(x + s * 14 - 3, x + s * 14 + 3, y + 10, y + 26, z - d - 3.4, z - d + 3.4, "red", 1)
        k.cord(
            [
                (x + s * 14, y + 24, z - d),
                (x + s * 22, y + 32, z - d - 20),
                (x + s * 12, y + 20, z - 78),
                (x + s * 6, y - 4, z - 108),
            ],
            1.7,
            "yellow",
        )
    k.at(k.cx + x + s * 16, y + 22, z - 44).tube([(9, -2.5), (10.5, 0), (9, 2.5)], "red", "y", 14)
    k.at(k.cx)


def kit(arts, mat, cx):
    k = W(arts, mat)
    k.cx = cx
    return k.at(cx)


def clutch(arts, mat, cx, s):
    """Reel shaft with three magnetic powder clutches: brake, forward, reverse; s = 1 carries the eddy current switch."""
    k = kit(arts, mat, cx)
    x = s * HX
    k.at(cx + x, 0, HZ)
    k.tube(
        [(58, Y), (58, Y + 12), (DRUM - 6, Y + 14), (DRUM + 6, Y + 16), (DRUM + 6, Y + 40), (DRUM - 8, Y + 42)],
        "cast",
        "y",
        36,
    )
    for i in range(18):  # teeth of the wheel that the worm turns
        t = math.tau * i / 18
        k.at(cx + x + (DRUM + 6) * math.sin(t), Y + 28, HZ + (DRUM + 6) * math.cos(t), ry=math.degrees(t)).slab(
            -4, 4, -11, 11, -1, 4, "steel"
        )
    k.at(cx + x, 0, HZ)
    k.tube(drum(k, CENTRE, 3), "steel", "y", 36)
    k.tube([(62, CENTRE + 40), (62, REAR - 7)], "coil", "y", 28)
    k.tube(drum(k, REAR, 3), "steel", "y", 36)
    e = REAR + 3 * PITCH + 7
    k.tube(
        [(64, e), (62, e + 4), (52, e + 4.4), (52, e + 7), (44, e + 7.4), (44, e + 10), (30, e + 10.4), (30, e + 14)],
        "copper",
        "y",
        36,
    )
    k.tube([(22, e + 12), (22, e + 20), (14, e + 20.4), (14, e + 30)], "steel", "y", 20)
    k.at(cx)
    # casting that carries the shaft from below
    k.slab(x - 48, x + 48, Y + 8, e + 46, HZ - 104, HZ - 94, "cast", 2)
    k.slab(x - 34, x + 34, e + 16, e + 24, HZ - 94, HZ + 44, "steel", 1)
    lugs(k, x - s * 46, e + 14, HZ + 4, -s)
    if s > 0:
        b = e + 24
        k.slab(x - 30, x + 30, b, b + 3, HZ - 40, HZ + 42, "alu")
        k.slab(x - 30, x + 30, b, b + 66, HZ + 42, HZ + 45, "alu")
        k.slab(x + 10, x + 30, b + 63, b + 66, HZ - 30, HZ + 42, "alu")
        for u, v in ((-20, 30), (20, 30), (-20, -30), (20, -30)):
            k.on((cx + x + u, b + 3, HZ + v), (-1, 0, 0)).screw(0, 0, 0, 4)
        k.on((cx + x, b + 32, HZ + 45), (1, 0, 0), (0, 1, 0)).strip(0, 0, 0, 3, 15, 28, (None, None))
        k.at(cx + x, 0, HZ)
        k.tube([(17, b + 3), (17, b + 5), (13, b + 6), (13, b + 34), (34, b + 34.4), (34, b + 39)], "bright", "y", 28)
        k.tube([(33, b + 50), (33, b + 52), (24, b + 52.4), (24, b + 55)], "copper", "y", 28)
        for i in range(8):
            t = math.tau * i / 8
            k.at(cx + x + 24 * math.cos(t), 0, HZ + 24 * math.sin(t)).tube(
                [(8, b + 39.4), (8, b + 49.6)], "brass", "y", 10
            )
        k.at(cx + x, 0, HZ).tube([(19, b + 66.4), (19, b + 100), (12, b + 100.4), (12, b + 97)], "steel", "y", 24)
        k.at(cx)
        k.cord(
            [(x - 7, b + 24, HZ + 58), (x - 12, b + 30, HZ + 20), (x - 34, b + 44, HZ - 30), (x - 38, b + 30, HZ - 96)],
            1.7,
            "yellow",
        )
        k.cord(
            [(x + 8, b + 24, HZ + 58), (x + 2, b + 34, HZ + 18), (x - 34, b + 48, HZ - 30), (x - 42, b + 30, HZ - 96)],
            1.7,
            "black",
        )
        k.at(cx + x + 40, b + 56, HZ + 34, rx=20).tube([(8, -12), (9, -10), (9, 8), (7, 11)], "green", "y", 12)
        k.at(cx)
    return [k.out("clutch")]


def rewind(arts, mat, cx):
    """High-speed rewind motor on the end of the file reel's shaft, in its spider."""
    k = kit(arts, mat, cx)
    b = REAR + 3 * PITCH + 7 + 26 + PITCH
    k.at(cx - HX, 0, HZ)
    k.tube([(76, b), (76, b + 3), (66, b + 3.4), (66, b)], "steel", "y", 36)
    for i in range(6):
        t = 60 * i
        k.at(cx - HX, 0, HZ, ry=t).slab(18, 70, b, b + 3, -5, 5, "steel")
    k.at(cx - HX, 0, HZ)
    k.tube(
        [
            (30, b + 4),
            (46, b + 8),
            (48, b + 12),
            (48, b + 22),
            (44, b + 23),
            (44, b + 66),
            (48, b + 67),
            (48, b + 80),
            (40, b + 88),
            (14, b + 90),
            (14, b + 94),
            (6, b + 95),
            (6, b + 104),
        ],
        "motor",
        "y",
        32,
    )
    for i in range(16):
        t = 22.5 * i
        k.at(cx - HX, 0, HZ, ry=t).slab(43, 47, b + 24, b + 65, -2, 2, "steel")
    k.at(cx)
    x = -HX
    k.slab(x - 26, x + 26, b + 20, b + 72, HZ + 46, HZ + 62, "sheet", 2)
    k.on((cx + x, b + 46, HZ + 62), (1, 0, 0), (0, 1, 0)).label("plate", 40, 40, 0, 0, 0.3)
    k.at(cx)
    k.loom(
        [(x + 24, b + 70, HZ + 50), (x + 60, b + 96, HZ + 20), (x + 50, b + 90, HZ - 40), (x + 10, b + 80, HZ - 84)],
        ("black", "red", "black"),
        2.2,
        5,
        ties=(1,),
    )
    return [k.out("rewind")]


def drive_motor(arts, mat, cx, s):
    """Quarter-horsepower motor that runs all the time: s = 1 drives forward, -1 backward."""
    k = kit(arts, mat, cx)
    g = CENTRE if s > 0 else REAR
    k.at(cx + s * MX, 0, MZ)
    p = [(MR - 5, g - 7), (MR + 4, g - 6), (MR + 4, g - 2)]
    for i in range(4):
        q = g + PITCH * i
        p += [(MR + 3, q - 1.4), (MR - 1, q), (MR - 1, q + PITCH - 2.4), (MR + 3, q + PITCH - 1)]
    k.tube([*p, (MR + 4, g + 48), (13, g + 49), (13, REAR + 56)], "steel", "y", 24)
    b = REAR + 56
    k.tube(
        [
            (30, b - 4),
            (60, b),
            (76, b + 12),
            (78, b + 18),
            (78, b + 30),
            (74, b + 31),
            (74, b + 104),
            (78, b + 105),
            (78, b + 116),
            (70, b + 126),
            (42, b + 130),
            (40, b + 132),
        ],
        "motor",
        "y",
        36,
    )
    for r in (56, 48):
        k.tube([(r, b + 128), (r, b + 129.6), (r - 3, b + 130)], "dark", "y", 32)
    k.tube([(38, b + 130), (38, b + 134), (35, b + 135)], "alu", "y", 28)
    for i in range(10):  # openings of the end bell
        t = 36 * i
        k.at(cx + s * MX, 0, MZ, ry=t).slab(60, 68, b + 118, b + 127, -8, 8, "void")
    k.at(cx)
    x = s * MX
    k.slab(x - 60, x + 60, b + 26, b + 110, MZ - 92, MZ - 84, "cast", 1)
    for q in (-1, 1):
        k.slab(x + q * 44 - 9, x + q * 44 + 9, b + 34, b + 102, MZ - 84, MZ - 58, "cast", 2)
    k.on((cx + x - 66, b + 68, MZ + 44), (0, -1, 0), (0.55, 0, 0.83)).label("plate", 44, 54, 0, 0, 4)
    k.at(cx)
    k.slab(x - 22, x + 22, b + 40, b + 90, MZ + 72, MZ + 90, "dark", 2)
    k.cord(
        [
            (x, b + 88, MZ + 84),
            (x + 8, b + 130, MZ + 60),
            (x + 30, b + 150, MZ - 60),
            (x + 10, b + 146, MZ - 100),
            (x - 16, b + 120, MZ - 140),
        ],
        4,
        "black",
        6,
    )
    k.at(cx + x - 16, b + 120, 0).tube(
        [(7, MZ - 136), (9, MZ - 142), (15, MZ - 146), (15, MZ - 172), (12, MZ - 174)], "motor", "z", 14
    )
    k.at(cx)
    return [k.out("drive_motor")]


def belts(arts, mat, cx):
    """Each motor drives both reels: two V-belts to each clutch, crossing behind the deck."""
    k = kit(arts, mat, cx)
    for s, g in ((1, CENTRE), (-1, REAR)):
        for to in (1, -1):
            for i in range(2):
                n = i + (0 if to > 0 else 1) + (0 if to > 0 else 1)
                k.belt(g + PITCH * n + 0.6, PITCH - 3.6, (s * MX, MZ, MR - 1), (to * HX, HZ, DRUM - 1))
    return [k.out("belts")]


def capstan(arts, mat, cx, s):
    """Capstan motor with its pale end disc and the switch arm above it."""
    k = kit(arts, mat, cx)
    b = REAR + 3 * PITCH + 24
    x, z = s * 157, 1313
    k.at(cx + x, 0, z)
    k.tube([(12, Y), (12, b)], "steel", "y", 16)
    k.tube(
        [
            (20, b - 6),
            (48, b),
            (52, b + 6),
            (52, b + 16),
            (49, b + 17),
            (49, b + 84),
            (52, b + 85),
            (52, b + 98),
            (44, b + 106),
            (12, b + 107),
            (12, b + 114),
        ],
        "motor",
        "y",
        32,
    )
    k.tube([(49.6, b + 30), (49.6, b + 70)], "dark", "y", 32)
    k.tube([(47, b + 114), (48.5, b + 116), (48.5, b + 122), (46, b + 124)], "alu", "y", 40)
    k.tube([(9, b + 124), (9, b + 127), (6, b + 128)], "steel", "y", 14)
    k.at(cx)
    k.slab(x - 5, x + 5, b + 125, b + 128, z + 14, z + 62, "bright", 1)
    k.slab(x - 14, x + 14, b + 96, b + 124, z + 54, z + 74, "white", 2)
    k.slab(x - 17, x + 17, b + 94, b + 122, z + 74, z + 80, "black")
    for i in range(5):
        u = x - 10 + 5 * i
        k.cord(
            [
                (u, b + 108, z + 78),
                (u + s * 6, b + 116, z + 86),
                (u + s * 14, b + 96, z + 89),
                (u + s * 10, b + 70, z + 62),
            ],
            1.4,
            ("white", "yellow", "red", "white", "black")[i],
            4,
        )
    k.slab(x - 30, x + 30, b + 20, b + 80, z - 66, z - 50, "cast", 2)
    return [k.out("capstan")]
