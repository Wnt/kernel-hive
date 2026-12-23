"""Drives, shelf, cage, supply, loudspeaker and cables inside the BeBox. Model millimetres (front at y 0), see bebox_front.py.
Sources and estimates: bebox.sources.md, "Inside".
"""

import math

import geo

from machines import bebox_layout as lay
from machines import bebox_rear as rear
from machines.bebox_boards import Kit
from machines.ibm5160_boards import smooth

CD_Z, FD_Z = 259.4, 222.4  # middles of the two drives
DISK = (-76.0, 71.0, 165.0, 266.6, 360.0)  # x, y and lower side of the hard disk
SHELF_Z = 357.8


def louvres(k, x0, x1, z0, z1, y, n):
    """Upright slots in a sheet facing the front."""
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        k.at(x, y, z0).box(3.0, 0.3, z1 - z0, "blackhole")


def supply_front(m, arts):
    """What the closed model leaves out on the supply: louvres, lead hole, the folded lid and its screws."""
    k = Kit(arts)
    y = 301.85
    louvres(k, -88, 0, 340, 376, y, 15)
    for x in (-14.6, 54.6):
        k.at(x, y - 0.4, 305).box(1.4, 1.0, 22, "black")
    k.at(-96.6, 372, 379.0).box(0.5, 139, 4.9, "lid")  # rim of the lid over the side
    for yy in (312, 432):
        k.at(-96.8, yy, 366, ry=-90).screw(2.6, h=0.9)
    for i, yy in enumerate((326, 352)):
        n = ("hipot", "qc")[i]
        k.at(-96.6, yy, 314)
        k.quad([(0, 6, -6), (0, -6, -6), (0, -6, 6), (0, 6, 6)], n)
    k.at(-96.6, 318 + 90, 312)
    k.quad([(0, 11.5, -6.5), (0, -11.5, -6.5), (0, -11.5, 6.5), (0, 11.5, 6.5)], "redlabel")
    back = geo.box(
        "psuback", (156, 1.0, 79.6), (-17, 442.9, 303.4), m["zinc"], 0
    )  # sheet round the opening for the fan and sockets
    geo.cut(back, [geo.prism("c", rear.outline_psu(2.9), "y", 430, 450, None)], m["zinc"])
    return [back, k.make("bits_psu", m["inside"])]


def led_back(m, arts):
    """Tracks on the rear of the LED board, seen through the fan opening."""
    k = Kit(arts)
    k.at(0, 45.26, 14).quad([(75, 0, 0), (-75, 0, 0), (-75, 0, 179), (75, 0, 179)], "ledback")
    return [k.make("bits_led", m["inside"])]


def shelf(m):
    """Tray for the hard disk under the roof: floor, rolled lip on the open side, rear wall up to the roof."""
    s = m["sheet"]
    z = SHELF_Z
    x0, x1, y0, y1 = -91.0, 62.0, 50.0, 291.0
    prof = [(x0, z - 14), (x0 + 1.2, z - 14), (x0 + 1.2, z - 1.2), (x1, z - 1.2), (x1, z), (x0 + 1.5, z), (x0, z - 1.5)]
    out = [geo.prism("shelffloor", prof, "y", y0, y1, s, 0.3, 1)]
    wall = geo.box("shelfwall", (x1 - x0 - 1, 1.2, 26.4), ((x0 + x1) / 2, y1 - 0.6, z - 0.1), s, 0)
    geo.cut(wall, [geo.prism("c", geo.rrect(34, 14, 1, 2, -70, z + 14), "y", y1 - 9, y1 + 9, None)], s)
    front = geo.box("shelfflange", (x1 - x0 - 1, 1.2, 16), ((x0 + x1) / 2, y0 + 0.6, z - 0.1), s, 0)
    return [*out, wall, front]


def shelf_parts(m, arts):
    k = Kit(arts)
    for x in (-76, 48):  # screws that hold the shelf to the front sheet
        k.at(x, 51.4, SHELF_Z + 9, rx=-90).screw(2.8, h=1.6)
    x0, x1, y0, y1, _ = DISK
    for x in (x0 + 30, x1 - 14):
        for y in (y0 + 3.2, y1 - 3.2):
            k.at(x, y, SHELF_Z - 1.2, rx=180).screw(3.0, h=0.45)
    return [k.make("bits_shelf", m["inside"])]


def hard_disk(m, arts):
    """3.5-inch drive on its back frame: cast lid with the raised spindle ring, board below, connectors at the open side."""
    x0, x1, y0, y1, z = DISK
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k = Kit(arts)
    k.at(cx, cy, z).box(w, d - 1.2, 1.6, "pcbg", z=1.2, floor=True)
    for x, y, a, b in (
        (-30, -18, 22, 22),
        (8, 14, 14, 20),
        (30, -22, 16, 10),
        (-40, 24, 10, 16),
    ):  # chips under the board
        k.at(cx + x, cy + y, z + 1.2, rx=180).box(a, b, 1.1, "chip")
    for s in (-1, 1):
        k.at(cx + 6, cy + s * (d / 2 - 2), z - 2.2).box(w - 12, 4, 18, "cast", floor=True)
    k.at(cx + 9, cy, z + 2.8).box(w - 18, d - 0.6, 18.2, "cast", taper=0.4)
    k.box(w - 24, d - 7, 2.0, "lid", z=18.2, taper=1.2)
    k.at(cx + 36, cy, z + 23).tube([(31, 0), (30, 0.7), (26, 0.7), (25, 0.1)], "lid", "z", 36)  # ring over the discs
    k.at(cx + 36, cy, z + 23.05).tube([(9.5, 0), (9.0, 0.4)], "plate", "z", 20)
    lx = cx - 32
    k.at(lx, cy, z + 23.06)
    k.quad([(17, -37, 0), (17, 37, 0), (-17, 37, 0), (-17, -37, 0)], "disklabel")
    for x in (cx - w / 2 + 24, cx + w / 2 - 6):
        for s in (-1, 1):
            k.at(x, cy + s * (d / 2 - 6), z + 21).screw(2.4, h=1.0)
    k.at(x0 + 4.5, cy - 8, z + 2.8).box(9, 68, 8.6, "chip")
    k.at(x0 - 0.1, cy - 8, z + 7).box(0.4, 63, 5.0, "blackhole", z=-2.5)
    k.at(x0 + 4.5, cy + 38, z + 2.8).box(9, 21, 10.6, "nylon")
    k.at(x0 - 0.1, cy + 38, z + 8).box(0.4, 18, 7.0, "blackhole", z=-3.5)
    return [k.make("bits_disk", m["inside"])]


def cd_drive(m, arts):
    """Body behind the closed model's front: steel tray with its lid and the usual row of connectors."""
    z0, z1, y0, y1 = 238.6, 279.4, 14.0, 214.0
    body = geo.box("cdbody", (146, y1 - y0, z1 - z0), (0, (y0 + y1) / 2, z0), m["sheet"], 0.8, 1)
    k = Kit(arts)
    k.at(0, y1 - 70, z1).box(146.6, 138, 0.5, "lid")
    for s in (-1, 1):
        for y in (74, 153):
            k.at(s * 73, y, CD_Z - 9, ry=s * 90).tube([(1.6, 0), (1.6, 0.06)], "blackhole", "z", 10)
    # rear, from the open side: audio, SCSI, supply
    y = y1
    k.at(0, y + 0.1, z0 + 4).box(138, 0.4, 26, "zincdark")
    for x, w, h, c in ((2, 69, 9.4, "chip"), (52, 21.5, 11, "nylon"), (-50, 13, 8, "black"), (-39, 7, 8, "blackhole")):
        k.at(x, y + 2.5, z0 + 7).box(w, 5, h, c, floor=True)
        k.box(w - 3, 0.2, h - 3, "blackhole", y=2.6, z=1.5)
    return [body, k.make("bits_cd", m["inside"])]


def floppy_drive(m, arts):
    """3.5-inch diskette drive: open frame with the board below and the spindle motor's flat rotor."""
    z0, z1, y0, y1 = 210.6, 234.6, 14.0, 160.0
    k = Kit(arts, (1.1, 0, 0))  # as far to the right as its front in bebox_front.py
    cy, d = (y0 + y1) / 2, y1 - y0
    for s in (-1, 1):
        k.at(s * 50, cy, z0).box(1.4, d, z1 - z0, "zinc", floor=True)
        for y in (62, 122):
            k.at(s * 50.8, y, z0 + 5, ry=s * 90).tube([(1.5, 0), (1.5, 0.06)], "blackhole", "z", 10)
    k.at(0, cy, z1 - 1.0).box(101.4, d, 1.0, "lid", floor=True)
    k.at(0, y1 - 0.6, z0 + 14).box(100, 1.0, z1 - z0 - 14, "zinc")
    k.at(0, cy, z0 + 6).box(98.6, d - 2, 1.4, "pcbg", floor=True)
    k.at(8, 74, z0 + 6, rx=180).tube([(33, 0), (33, 3.0), (31, 3.6)], "plate", "z", 32)
    k.at(8, 74, z0 + 2.4, rx=180).tube([(6, 0), (5.6, 1.0)], "brass", "z", 14)
    for x, y, a, b in ((-28, 126, 14, 14), (20, 132, 10, 10), (-34, 40, 8, 12)):
        k.at(x, y, z0 + 6, rx=180).box(a, b, 1.8, "chip")
    k.at(4, y1 + 1, z0 + 4).box(48, 6, 8.6, "chip", floor=True)
    k.at(-34, y1 + 1, z0 + 4).box(12, 6, 6.8, "nylon", floor=True)
    return [k.make("bits_floppy", m["inside"])]


def cage(m, arts):
    """Two side plates with their slotted holes; lower and narrower ones for the diskette drive."""
    s = m["sheet"]
    y0, y1, z0, z1 = 48.6, 173.6, 239.0, 328.0
    holes = [
        (y, z, w)
        for y in (78, 148)
        for z, w in ((317, 20), (309, 11), (301, 20), (293, 11), (285, 20), (264, 20), (256, 11), (248, 20))
    ]
    out = []
    for sx in (-1, 1):
        x = sx * 75.4
        p = geo.prism(
            "cageside", geo.rrect(y1 - y0, z1 - z0, 4, 3, (y0 + y1) / 2, (z0 + z1) / 2), "x", x - 0.5, x + 0.5, s
        )
        geo.cut(p, [geo.prism("c", geo.rrect(w, 4.4, 2.1, 4, y, z), "x", x - 9, x + 9, None) for y, z, w in holes], s)
        lx = sx * 52.4
        low = geo.prism("cagelow", geo.rrect(118, 27, 1.5, 2, 113, 222.5), "x", lx - 0.5, lx + 0.5, s)
        geo.cut(
            low,
            [
                geo.prism("c", geo.rrect(w, 4.0, 1.9, 4, y, z), "x", lx - 9, lx + 9, None)
                for y, z, w in ((94, 215.6, 22), (134, 215.6, 22), (94, 224, 9), (134, 224, 9))
            ],
            s,
        )
        web = geo.box("cageweb", (23.6, 118, 1.0), (sx * 64, 113, 236.4), s, 0)  # joins the two
        fold = geo.box("cagefold", (1.0, 118, 3.2), (sx * 75.4, 113, 236.4), s, 0)
        flange = geo.box("cageflange", (14, 1.0, 84), (sx * 82.6, 49.1, 240), s, 0)
        out += [p, low, web, fold, flange]
    k = Kit(arts)
    for sx in (-1, 1):
        for y in (78, 148):
            k.at(sx * 76.0, y, 256, ry=sx * 90).screw(2.8, h=1.6)
        for y in (94, 134):
            k.at(sx * 53.0, y, 215.6, ry=sx * 90).screw(2.6, h=1.6)
        for z in (254, 312):
            k.at(sx * 84.5, 49.7, z, rx=-90).screw(2.8, h=1.6)
    return [*out, k.make("bits_cage", m["inside"])]


SPX, SPZ = -26.0, 66.0


def speaker(m, arts):
    """Loudspeaker held behind the front sheet by three tabs, with its twisted lead."""
    k = Kit(arts)
    y = 47.2
    k.at(SPX, y, SPZ, rx=-90).tube(
        [
            (28.5, 0),
            (28.5, 1.6),
            (25.5, 2.4, "zinc"),
            (19, 12),
            (16.5, 13.0, "magnet"),
            (16.5, 20.5),
            (15.5, 21, "plate"),
            (7, 21.4),
        ],
        "zinc",
        "z",
        32,
    )
    k.at(SPX, y + 0.05, SPZ, rx=90).tube([(26.5, 0), (26, 0.1), (10, 0.12, "blackhole"), (7, 0.16)], "cone", "z", 28)
    k.at(SPX - 23.5, y + 9.4, SPZ - 7).box(5, 1.4, 14, "phenol", floor=True)
    a, h = lay.SPEAKER
    tip = (lay.BX - 13.2, lay.YA - a, lay.ZH + h)
    k.at(*tip).box(9, 5.6, 5.6, "black", z=-2.8, floor=True)
    mid = [
        (SPX - 23.5, y + 12, SPZ + 4),
        (SPX - 12, y + 34, SPZ + 12),
        (20, y + 58, SPZ - 14),
        (44, y + 96, SPZ - 26),
        (58, tip[1] - 12, tip[2] - 4),
        (tip[0] - 4, tip[1], tip[2]),
    ]
    line = smooth(mid, 14)
    for s, c in ((0, "wred"), (math.pi, "wblack")):
        k.at().wire(
            [(p.x, p.y + 0.9 * math.cos(i * 0.9 + s), p.z + 0.9 * math.sin(i * 0.9 + s)) for i, p in enumerate(line)],
            0.65,
            c,
            4,
        )
    return [k.make("bits_speaker", m["inside"])]


# --- cables -----------------------------------------------------------------------------------


def plug(k, x, y, z, size, col="chip"):
    k.at(x, y, z - size[2] / 2).box(*size, col, floor=True)


def cable_scsi(m, arts):
    """50 wires: main board, hard disk, CD-ROM drive."""
    k = Kit(arts)
    a, h, _ = lay.HEADERS["scsi"]
    y, z = lay.YA - a, lay.ZH + h
    plug(k, 71.6, y, z, (10.0, 7.0, 65.4))
    up, fwd = (0, 0, 1), (0, -1, 0)  # which way the red edge lies
    k.at().tape("ribbon50", [((66.4, y, z), up), ((65.2, y - 2, z - 1), up), ((64.8, y - 14, z - 1), (0, -0.1, 1)), ((63, 226, 315.5), (0, -0.75, 0.66)), ((54, 214, 312), (0, -0.95, 0.3)), ((30, 209, 318), (0, -1, 0.15)), ((0, 207.8, 330), fwd), ((-50, 207.8, 336), fwd),
                             ((-84, 207.8, 335.6), fwd), ((-93.4, 207.8, 341), fwd), ((-94.4, 207.8, 358), fwd), ((-91, 207.8, 367.2), fwd), ((-84.4, 207.8, 369), fwd)], 63.5)  # fmt: skip
    dy = (DISK[2] + DISK[3]) / 2 - 8
    plug(k, DISK[0] - 4.8, dy, DISK[4] + 7.4, (8.4, 67, 6.6))
    k.at().tape("ribbon50", [((-84.4, dy, 365.8), fwd), ((-91.6, dy, 363), fwd), ((-95.8, dy, 350), fwd), ((-95.4, dy + 2, 318), fwd), ((-93, dy + 7, 300), (0.08, -1, 0)), ((-86, 226, 286), (0.25, -1, 0)), ((-75, 247, 263), (0.6, -0.8, 0)), ((-64, 258, 246), (0.85, -0.6, 0)),
                             ((-42, 260, 232), (1, -0.4, 0)), ((-16, dy + 38, 234), (1, -0.2, 0)), ((0, dy + 30, 245), (1, 0, 0)), ((2, dy + 24, 250), (1, 0, 0)), ((2, 226, 250.6), (1, 0, 0))], 63.5)  # fmt: skip
    plug(k, 2, 223.8, 250.4, (67, 9, 6.6))
    return [k.make("bits_scsi", m["inside"])]


def cable_floppy(m, arts):
    """34 wires: straight down between the board and the CD-ROM drive, then under it to the diskette drive (route ESTIMATE)."""
    k = Kit(arts)
    a, h, _ = lay.HEADERS["floppy"]
    y, z = lay.YA - a, lay.ZH + h
    plug(k, 72.6, y, z, (8.0, 7.0, 48))
    fwd = (0, -1, 0)
    k.at().tape("ribbon34", [((68.4, y, z), (0, 0, 1)), ((67.6, y - 2, z), (0, 0, 1)), ((68, y - 14, z - 5), (0, -0.2, 1)), ((71, 215, 304), (0, -0.7, 0.7)), ((74.4, 198.5, 280), (0, -1, 0.1)), ((75, 197.4, 250), fwd), ((74, 197.4, 230), fwd), ((64, 197, 221), fwd),
                             ((44, 196, 219), (0.1, -1, 0)), ((22, 194, 218), (0.6, -0.9, 0)), ((8, 186, 218), (1, -0.4, 0)), ((5.1, 176, 218.4), (1, 0, 0)), ((5.1, 172, 218.6), (1, 0, 0))], 43.2)  # fmt: skip
    plug(k, 5.1, 168.8, 218.8, (48, 8.6, 6.6))
    return [k.make("bits_floppycable", m["inside"])]


def cable_audio(m, arts):
    """Shielded lead from the CD-ROM drive to the I/O board."""
    k = Kit(arts)
    x, z = lay.IO_AT[0] + lay.IO_PLUG[0], lay.IO_AT[2] + lay.IO_PLUG[1]
    plug(k, x, 416.4, z, (8.0, 10.4, 15), "plugred")
    k.at().lead([(x, 411, z), (x + 1, 398, z - 1), (x + 4, 384, z - 4)], 2.4, "sleeve", 6, 4)
    k.at().lead(
        [
            (x + 4, 385, z - 4),
            (-76, 352, 186),
            (-62, 316, 172),
            (-55, 272, 182),
            (-54, 236, 208),
            (-52, 231, 236),
            (-50, 230.5, 247),
            (-50, 226, 249.6),
        ],
        1.5,
        "wblack",
        6,
        6,
    )
    plug(k, -50, 223.4, 249.6, (11, 8, 6), "black")
    return [k.make("bits_audio", m["inside"])]


HOLE = (20.0, 302.0, 316.0)  # where the leads leave the supply


def bundle(k, cols, path, r, step, pitch, fan):
    """Leads side by side: gathered on the way, `pitch` apart along `fan` at the plug."""
    n = len(cols)
    for i, c in enumerate(cols):
        ox, oz = (i % 3 - 1) * step, (i // 3 - (n - 1) // 6) * step
        f = (i - (n - 1) / 2) * pitch
        pts = [(x + ox * 0.9, y + 0.6 * ox, z + oz) for x, y, z in path[:-2]]
        for (x, y, z), q in zip(path[-2:], (0.75, 1.0), strict=True):
            pts.append((x + fan[0] * f * q, y + fan[1] * f * q, z + fan[2] * f * q))
        k.at().lead(pts, r, c, 5, 5)


DRIVE = ("wyellow", "wblack", "wblack", "wred")


def cable_power(m, arts):
    """Low-voltage leads of the supply for the main board, the CD-ROM drive and the diskette drive."""
    k = Kit(arts)
    x, y, z = HOLE
    a, h = lay.POWER
    py, pz = lay.YA - a, lay.ZH + h
    cols = [
        "worange",
        "wred",
        "wyellow",
        "wblue",
        "wblack",
        "wblack",
        "wblack",
        "wblack",
        "wwhite",
        "wred",
        "wred",
        "wred",
    ]
    bundle(
        k,
        cols[::-1],
        [
            (x + 10, y + 6, z),
            (x + 10, y - 11, z - 6),
            (26, 287, 284),
            (24, 288, 246),
            (24, 312, 226),
            (32, 342, 240),
            (46, 355, pz),
            (62, py, pz),
        ],
        1.35,
        3.0,
        3.96,
        (0, 0, 1),
    )
    for s in (-1, 1):
        k.at(68.6, py, pz + s * 11.88 - 11.6).box(13, 7.4, 23.2, "nylon", floor=True)
    bundle(
        k,
        DRIVE,
        [(x + 19, y + 6, z), (x + 19, y - 11, z - 6), (40, 284, 286), (46, 262, 262), (52, 240, 251), (52, 231, 251)],
        1.3,
        2.6,
        5.08,
        (1, 0, 0),
    )
    plug(k, 52, 225.4, 251, (21, 12, 8.4), "nylon")
    bundle(
        k,
        DRIVE,
        [
            (x, y + 6, z),
            (x, y - 12, z - 6),
            (10, 284, 270),
            (20, 262, 236),
            (0, 236, 211),
            (-28, 206, 206),
            (-34, 182, 215),
            (-34, 171, 218),
        ],
        0.9,
        1.9,
        2.5,
        (1, 0, 0),
    )
    plug(k, -34, 167.8, 218, (11, 7, 5.6), "nylon")
    k.at(24, 288, 245).tube([(6.6, -1.2), (6.6, 1.2)], "wwhite", "z", 12)  # cable tie
    return [k.make("bits_power", m["inside"])]


def cable_power_disk(m, arts):
    k = Kit(arts)
    x, y, z = HOLE
    bundle(
        k,
        DRIVE,
        [
            (x - 20, y + 6, z),
            (x - 22, y - 14, z - 5),
            (-40, 286, 302),
            (-78, 286, 306),
            (-94.4, 285, 328),
            (-94.4, 283, 354),
            (-94.4, 276, 367),
            (-92, 258, 368.6),
            (-86, 253.8, 368.4),
        ],
        1.1,
        1.9,
        5.08,
        (0, 1, 0),
    )
    plug(k, DISK[0] - 6.8, 253.8, 368.4, (12, 21, 8.4), "nylon")
    return [k.make("bits_diskpower", m["inside"])]


def cable_switch(m, arts):
    """Thick mains lead from the supply round its lower edge to the switch at the rear."""
    k = Kit(arts)
    x, y, z = HOLE
    k.at().lead(
        [
            (x + 29, y + 5, z - 2),
            (x + 30, y - 14, z - 6),
            (47.5, 289, 262),
            (32, 288, 226),
            (14, 316, 206),
            (10, 366, 214),
            (22, 404, 246),
            (46, 416, 284),
            (66, 424, 306),
            (69, 432, 336),
            (74, 444, 362),
            (76, 449, 368),
        ],
        3.6,
        "wblack",
        8,
        6,
    )
    for i, c in enumerate(("wblack", "wwhite")):
        for s in (-1, 1):
            k.at(75.6 + s * 5, 451.5, 362 + 12 * i).box(5, 9, 4, c, floor=True)
    return [k.make("bits_switch", m["inside"])]
