"""Drives and cables inside the Presario 5000 tower, in the case's own frame. Sources: presario5000.sources.md, "Inside"."""

import math

import geo

from machines import presario5000_layout as lay
from machines.presario5000_inparts import BX, BY, BZ, PSU, Kit

# --- drives ---------------------------------------------------------------------------------

OPT_Y = -204.0  # rear of the optical drives
FLOPPY_Y = -246.0
DISK = ((-52.0, 49.6), (-324.4, -299.0), (7.0, 153.6))  # the disk stands on end: x, y, z limits


def optical_body(m, arts, z, front):
    """Steel case of a 5.25 inch drive behind its front; its rear with ribbon, setting and power sockets."""
    c = m["drivecase"]
    out = [geo.box("drivebody", (146.0, OPT_Y - front - 7, 40.0), (0, (OPT_Y + front + 7) / 2, z + 0.6), c, 1.0, 2)]
    k = Kit(arts)
    y = OPT_Y + 0.05
    k.slab(-8, 50, y - 1, y + 0.4, z + 9, z + 18, "black")
    k.slab(-6, 48, y, y + 0.6, z + 11.4, z + 15.6, "shadow")
    k.slab(-20, -12, y - 1, y + 0.4, z + 9, z + 16, "black")
    k.slab(-64, -40, y - 1, y + 0.3, z + 8, z + 19, "nylon")
    k.slab(58, 68, y - 1, y + 0.4, z + 9, z + 15, "black")
    for x in (-73.05, 73.05):  # threaded holes in the sides
        for yy in (-300, -250):
            k.at(x, yy, z + 12, ry=90 if x > 0 else -90).tube([(2.0, 0), (2.0, 0.05)], "shadow", "z", 8)
    out.append(k.make("bits_drive", m["inside"]))
    return out


def floppy_body(m, arts, front):
    out = [
        geo.box(
            "drivebody",
            (100.0, FLOPPY_Y - front - 9, 23.6),
            (-23.8, (FLOPPY_Y + front + 9) / 2, 224.4),
            m["drivecase"],
            0.6,
            1,
        )
    ]
    k, y = Kit(arts), FLOPPY_Y
    k.slab(-46, 0, y - 1, y + 2.4, 229, 238, "black")
    k.slab(8, 20, y - 1, y + 2.0, 229, 236, "nylon")
    out.append(k.make("bits_drive", m["inside"]))
    return out


def hard_disk(arts):
    """3.5 inch disk on end, sockets up; the photos show only its upper end above the cage, its faces are plain."""
    (x0, x1), (y0, y1), (z0, z1) = DISK
    k = Kit(arts)
    k.slab(x0, x1, y0 + 3, y1 - 1.4, z0, z1, "cast")
    k.slab(x0 + 3, x1 - 3, y1 - 1.4, y1, z0 + 16, z1 - 4, "steel2")
    k.print("hdlabel", ((x0 + x1) / 2, y1 + 0.05, z0 + 92), (-1, 0, 0), (0, 0, 1), 70, 44)
    k.print("hdboard", ((x0 + x1) / 2, y0 + 1.6, z0 + 96), (1, 0, 0), (0, 0, 1), 100, 92)
    k.at((x0 + x1) / 2, y0 + 3, z0 + 40, rx=90).tube([(16, 0), (16, 1.4), (6, 1.8)], "steel2", "z", 24)
    y = y0 + 9
    k.at().slab(x0 + 6, x0 + 60, y - 4, y + 4, z1 - 4, z1 + 0.6, "black")
    k.slab(x0 + 63, x0 + 73, y - 4, y + 4, z1 - 4, z1 + 0.6, "black")
    k.slab(x1 - 26, x1 - 4, y - 4.6, y + 4.6, z1 - 4, z1 + 0.8, "nylon")
    return k


# --- cables ---------------------------------------------------------------------------------


def power_leads(arts):
    k = Kit(arts)
    a, b = lay.ATX
    mouth = (-22, PSU[2] - 1, 290)
    x, y, z = BX - 9.6, BY - a, BZ + b
    cols = [
        "orange",
        "orange",
        "wblack",
        "wred",
        "wblack",
        "wred",
        "wblack",
        "wgrey",
        "wbrown",
        "wyellow",
        "orange",
        "wblue",
        "wblack",
        "wwhite",
        "wblack",
        "wblack",
    ]
    for i, c in enumerate(cols):
        t, r = 2.4 * i, 2.6 + (i % 3) * 1.6
        u, v = r * math.cos(t), r * math.sin(t)
        row, side = i // 2 - 3.5, (1 if i % 2 else -1) * 2.2
        k.at().lead([(mouth[0] + u * 0.8, mouth[1], mouth[2] + v * 0.8), (mouth[0] + u, mouth[1] - 12, mouth[2] + v), (-18 + u, y + 10 + v, 262 + u), (-4 + u, y + 5 + v, 236 + v), (22 + u, y + 2 + v * 0.6, z + 14 + row * 2),
                     (x - 16, y + side, z + row * 4.4), (x - 8, y + side, z + row * 5.2)], 1.15, c, 5, 4)  # fmt: skip
    k.slab(x - 9, x + 0.2, y - 5, y + 5, z - 21.5, z + 21.5, "nylon")
    k.slab(x - 6, x + 2, y - 7.4, y - 5, z - 4, z + 4, "nylon")
    k.at(-18, y + 12, 268, ry=70).tube([(6.8, -1.6), (6.8, 1.6)], "wwhite", "z", 12)  # cable tie
    a, b = lay.ATX12
    x, y, z = BX - 9.6, BY - a, BZ + b
    for i, c in enumerate(("orange", "wblack", "orange", "wblack")):
        dy, dz = (i % 2 - 0.5) * 4.2, (i // 2 - 0.5) * 4.2
        k.at().lead([(mouth[0] + 4 + dy, mouth[1], mouth[2] - 4 + dz), (-10 + dy, mouth[1] - 8, 268 + dz), (4 + dy, -146, 258 + dz), (12, -110 + dy, 258 + dz), (22, y - 14 + dy, z + 2 + dz), (x - 16, y + dy, z + dz),
                     (x - 8, y + dy, z + dz)], 1.15, c, 5, 4)  # fmt: skip
    k.slab(x - 9, x + 0.2, y - 5, y + 5, z - 5, z + 5, "nylon")
    for i, c in enumerate(("wyellow", "wblack", "wblack", "wred")):  # to the joint with the hard disk's lead
        o = (i - 1.5) * 5.08
        k.at().lead([(mouth[0] - 5, mouth[1], mouth[2] - 3 + i), (mouth[0] - 12, mouth[1] - 12, mouth[2] - 14 + i), (-40 + i, -206, 246), (-46 + i, -236, 208 + i), (-42 + o * 0.3, -254, 181 + o * 0.6), (-42 + o * 0.3, -263, 181 + o * 0.6)],
                    1.05, c, 5, 4)  # fmt: skip
    k.at().slab(-47, -37, -262, -254, 172, 190, "nylon")
    for px, pz, n in ((-52, 275.0, 0), (-52, 317.6, 1)):  # one plug for each optical drive
        for i, c in enumerate(("wyellow", "wblack", "wblack", "wred")):
            o = (i - 1.5) * 5.08
            k.at().lead([(mouth[0] - 4 + i, mouth[1], mouth[2] + 4 + n), (mouth[0] - 7 + i, mouth[1] - 10, mouth[2] + 5 + 6 * n), (-38 + o * 0.5, -186, (pz + 290) / 2 + i), (px + o, OPT_Y + 19, pz), (px + o, OPT_Y + 11, pz)],
                        1.05, c, 5, 4)  # fmt: skip
        k.slab(px - 11, px + 11, OPT_Y + 0.4, OPT_Y + 12, pz - 4.2, pz + 4.2, "nylon")
    return k


def optical_cable(arts):
    """Flat cable from the board to both optical drives; it turns over in front of the power supply."""
    k = Kit(arts)
    a, b = lay.IDE[0]
    x, y, z = BX - 2, BY - a, BZ + b
    k.slab(x - 12, x - 2, y - 3.2, y + 3.2, z - 27, z + 27, "black")
    pts = [
        (x - 12, y, z),
        (32, y, z),
        (8, y + 1, z + 8),
        (-14, y + 2, z + 44),
        (-18, -218, 212),
        (4, -214, 240),
        (20, -197, 252),
        (21, -189, 260),
        (21, -190, 272),
    ]
    sides = [
        (0, 0, 1),
        (0, 0, 1),
        (0, -0.1, 1),
        (0.25, -0.35, 0.9),
        (0.8, -0.3, 0.4),
        (1, 0, 0.1),
        (1, 0, 0),
        (1, 0, 0),
        (1, 0, 0),
    ]
    k.at().flat(pts, sides, 50)
    k.flat([(21, -190, 272), (21, -187, 285), (21, -187, 305), (21, -191, 316)], [(1, 0, 0)] * 4, 50)
    for zz in (275.1, 317.7):
        k.slab(-7, 49, OPT_Y + 0.5, OPT_Y + 14, zz - 4, zz + 4, "black")
    return k


def disk_cable(arts):
    """Flat cable from the board to the disk, and the disk's own power lead with its joint."""
    k = Kit(arts)
    a, b = lay.IDE[1]
    x, y, z = BX - 2, BY - a, BZ + b
    k.slab(x - 12, x - 2, y - 3.2, y + 3.2, z - 27, z + 27, "black")
    xd, yd, zd = DISK[0][0] + 33, DISK[1][0] + 9, DISK[2][1] + 0.8
    pts = [
        (x - 12, y, z),
        (34, y - 2, z),
        (10, y - 8, z + 4),
        (-12, y - 20, z + 22),
        (-20, y - 38, z + 40),
        (xd, yd + 12, zd + 25),
        (xd, yd + 1, zd + 21),
        (xd, yd, zd + 10),
    ]
    sides = [
        (0, 0, 1),
        (0, 0, 1),
        (0.05, -0.1, 1),
        (0.4, -0.3, 0.8),
        (0.9, -0.1, 0.35),
        (1, 0, 0),
        (1, 0, 0),
        (1, 0, 0),
    ]
    k.at().flat(pts, sides, 50)
    k.slab(xd - 28, xd + 28, yd - 4, yd + 4, zd, zd + 11, "pull")
    xp = DISK[0][1] - 15
    for i, c in enumerate(("wyellow", "wblack", "wblack", "wred")):
        o = (i - 1.5) * 5.08
        k.at().lead(
            [
                (xp + o, yd, zd + 9),
                (xp + o * 0.8, yd + 2, zd + 18),
                (24 + o * 0.4, -284, 171 + i),
                (0 + o * 0.3, -290, 178 + i),
                (-30, -294, 182 + o * 0.3),
                (-42 + o * 0.3, -286, 181 + o * 0.6),
                (-42 + o * 0.3, -278, 181 + o * 0.6),
            ],
            1.05,
            c,
            5,
            4,
        )
    k.slab(xp - 11, xp + 11, yd - 4.4, yd + 4.4, zd + 0.2, zd + 11, "nylon")
    k.slab(-47, -37, -284, -262, 171, 191, "nylon")
    return k


def floppy_cable(arts):
    k = Kit(arts)
    a, b = lay.FDD
    x, y, z = BX - 2, BY - a, BZ + b
    k.slab(x - 12, x - 2, y - 3.2, y + 3.2, z - 23, z + 23, "black")
    pts = [
        (x - 12, y, z),
        (44, y + 1, z + 2),
        (30, y + 5, z + 14),
        (8, y + 8, z + 48),
        (-16, -235, 206),
        (-23, -228, 222),
        (-23, -228.5, 231),
        (-23, -236, 233.6),
    ]
    sides = [(0, 0, 1), (0, 0, 1), (0.1, -0.1, 1), (0.6, -0.3, 0.7), (1, -0.1, 0.1), (1, 0, 0), (1, 0, 0), (1, 0, 0)]
    k.at().flat(pts, sides, 42)
    k.slab(-46, 0, FLOPPY_Y + 2.4, FLOPPY_Y + 11, 229.4, 237.6, "black")
    return k


def front_cable(arts):
    """Thin lead of the power switch and the lamps."""
    k = Kit(arts)
    a, b = lay.FRONT
    x, y, z = BX - 2, BY - a, BZ + b
    k.slab(x - 11, x - 1, y - 3, y + 3, z - 10, z + 10, "black")
    for i, c in enumerate(("wblue", "wyellow", "wwhite", "wblack", "wblack")):
        o = i - 2
        k.at().lead(
            [
                (x - 10, y, z + o * 3),
                (x - 20, y + 2, z + o * 1.6 + 2),
                (30 + o, y + 4, z + 32),
                (16 + o, y - 8, z + 74),
                (2 + o * 1.4, -296, 172 + o * 0.5),
                (0 + o * 1.8, -318, 172),
                (o * 2.4, -326, 172),
            ],
            0.75,
            c,
            4,
            4,
        )
    k.slab(-8, 8, -328, -322, 167, 177, "nylon")
    return k
