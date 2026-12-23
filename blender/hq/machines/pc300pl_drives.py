"""Drives, drive cage, power supply, fan and cables inside the IBM PC 300PL. Local frame of the case. Sources: pc300pl.sources.md, "Inside"."""

import math

import geo

from machines import pc300pl_layout as lay
from machines import pc300pl_rear as rear
from machines.pc300pl_boards import RX, RY, RZ, Kit

PIVOT = (230.0, 108.0)  # y, z of the two bolts the cage turns on
CAGE = (51.5, 214.6)  # its left and right side
DISK = (135.0, 118.0, 40.0)  # middle and underside of the hard disk
PSU = (63.0, 210.0, 285.0, 418.6, 4.5, 105.0)


def steel(name, size, at, m, r=0.4):
    return geo.box(name, size, at, m["galv"], r, 1)


def fold(name, size, at, m, r=0.0):
    """Folded zinc sheet, the same grey as the chassis."""
    return geo.box(name, size, at, m["zincin"], r, 1)


def hexbolt(k, x, y, z, s):
    """Hex-head pivot bolt; s = side its head points to."""
    k.at(x, y, z).tube(
        [(4.0, 0), (4.0, s * 5.0), (6.0, s * 5.1), (6.0, s * 9.0), (5.0, s * 9.8)]
        if s > 0
        else [(5.0, -9.8), (6.0, -9.0), (6.0, -5.1), (4.0, -5.0), (4.0, 0)],
        "zinclite",
        "x",
        6,
    )


def cage(m, arts):
    """Folded sheet that holds the CD-ROM drive above and the hard disk below; it turns up about two bolts at its rear."""
    x0, x1 = CAGE
    side = [
        (45, 37.0),
        (196, 37.0),
        (205, 46),
        (205, 98),
        (222, 98),
        (239, 102),
        (239, 114),
        (232, 117.8),
        (27.8, 117.8),
        (27.8, 74.0),
        (45, 74.0),
    ]
    out = []
    for x, s in ((x0, 1), (x1, -1)):
        p = geo.prism("cgside", side, "x", x, x + s * 1.0, m["zincin"])
        geo.cut(
            p,
            [
                geo.box("s", (12, 26, 8), (x, 70, 100), None, 0),
                geo.box("s", (12, 12, 5), (x, 168, 104), None, 0),
                geo.cylinder("s", 2.2, x - 5, x + 5, "x", None, (60, 84), 12),
            ],
        )
        out.append(p)
        # top flange, screwed down at the front
        out.append(fold("cgflange", (9.0, 176, 1.0), (x + s * 4.5, 118, 117.8), m, 0))
        for y in (62, 199):  # wider ears of the flange
            out.append(fold("cgflange", (13.0, 14, 1.0), (x + s * 6.5, y, 117.8), m, 0))
            for q in (-9, 9):
                out.append(geo.box("cgnotch", (4.5, 3.0, 0.1), (x + s * 8.0, y + q, 118.8), m["black"], 0))
    shelf = fold("cgshelf", (x1 - x0 - 1, 150, 1.0), ((x0 + x1) / 2, 121, 73.2), m, 0)
    geo.cut(shelf, [geo.box("s", (70, 60, 9), (135, 118, 69), None, 0)])
    out.append(shelf)
    out.append(fold("cgfront", (x1 - x0 - 1, 1.0, 5.6), ((x0 + x1) / 2, 28.4, 118.0 - 0.2), m, 0))
    out.append(fold("cgstrap", (x1 - x0 - 1, 13, 1.0), ((x0 + x1) / 2, 34.4, 118.0), m, 0))
    xd, yd, zd = DISK
    for s in (-1, 1):  # hangers of the disk with their keyhole slots
        x = xd + s * 52.0
        h = fold("cghang", (1.0, 128, 73.2 - 42), (x, yd, 42), m, 0)
        geo.cut(h, [geo.cylinder("s", 4.0, x - 3, x + 3, "x", None, (y, 60), 14) for y in (yd - 41, yd + 41)])
        geo.cut(h, [geo.box("s", (6, 12, 3.6), (x, y + 6, 58.2), None, 0) for y in (yd - 41, yd + 41)])
        # open downwards where the screws stand after the disk has slid: that is the way out when the cage is turned up
        geo.cut(h, [geo.box("s", (6, 8.4, 23), (x, y + 7.8, 41), None, 0) for y in (yd - 41, yd + 41)])
        out.append(h)
    k = Kit(arts)
    for x, s in ((x0, 1), (x1, -1)):
        hexbolt(k, x + s * 1.0, *PIVOT, s)
        for y in (62, 112):
            k.at(x - s * 0.1, y, 83).tube(
                [(2.6, 0), (2.0, 1.2)] if s < 0 else [(2.0, -1.2), (2.6, 0)], "black", "x", 10
            )
        k.at(x + s * 4.5, 40, 118.8).screw(3.0, h=1.6)
    return [*out, k.make("bits_cage", m["inside"])]


def cd(m, arts, front):
    """Closed model's drive with its label and its rear connectors."""
    k = Kit(arts)
    k.at(136, 84, 116.85).label("cd", 70, 61)
    z = 76.0
    k.at(128, 199.4, z + 7).box(56, 3.0, 9.6, "slotblack", y=1.5)
    for i in range(20):
        for s in (0, 1):
            k.at(128 + (i - 9.5) * 2.54, 202.5, z + 10.6 + s * 2.54).box(0.6, 4.0, 0.6, "gold")
    k.at(76, 199.4, z + 6).box(24, 6, 12, "white", y=3)
    for i in range(4):
        k.at(76 + (i - 1.5) * 5.08, 203, z + 10.5).box(2.2, 6.4, 2.2, "pin", y=0.4)
    k.at(174, 199.4, z + 6).box(14, 4, 7, "slotblack", y=2)
    k.at(190, 199.4, z + 6).box(12, 4, 9, "white", y=2)
    k.at(135, 100, 75.6).box(120, 150, 0.4, "zinclite")
    for x in (75, 195):
        for y in (40, 150):
            k.at(x, y, 75.4).tube([(2.0, 0), (2.0, 0.3)], "black", "z", 10)
    return [*front, k.make("bits_cd", m["inside"])]


def disk(m, arts):
    x, y, z = DISK
    k = Kit(arts)
    lid = [
        (x + 48.5 * a, y + 71 * b)
        for a, b in ((-1, -0.86), (-0.8, -1), (0.8, -1), (1, -0.86), (1, 0.7), (0.6, 0.94), (-0.6, 0.94), (-1, 0.7))
    ]
    body = geo.box("hdbody", (101.6, 146, 19.6), (x, y, z + 2.2), m["alu"], 1.6, 2)
    top = geo.prism("hdlid", lid, "z", z + 21.8, z + 25.4, m["galv"], 0.8, 1)
    k.at(x, y - 14, z + 25.45).label("disk", 82, 66)
    k.at(x, y - 10, z).box(96, 112, 1.6, "pcb", floor=True)
    k.at(x, y - 10, z - 0.05, 0, 180).label("diskpcb", 94, 110)
    k.at(x, y + 57, z + 2.2).tube([(17, -0.8), (18, 0)], "alu", "z", 28)
    k.at(x - 17, y + 71.6, z + 0.4).box(56, 4.0, 8.6, "slotblack", y=1.0)
    k.at(x + 39, y + 71.6, z + 0.4).box(22, 4.4, 10, "white", y=1.0)
    for i in range(20):
        for s in (0, 1):
            k.at(x - 17 + (i - 9.5) * 2.54, y + 75, z + 3 + s * 2.54).box(0.6, 3.6, 0.6, "gold")
    for u, v in ((-44, -64), (44, -64), (-44, 44), (44, 44), (0, 62)):
        k.at(x + u, y + v, z + 25.4).screw(2.2, h=1.0)
    for s in (-1, 1):  # the headed screws that hang in the keyholes
        for v in (-41, 41):
            k.at(x + s * 50.8, y + v, z + 20).tube(
                [(1.8, 0), (1.8, 2.4), (3.6, 2.5), (3.4, 3.8)]
                if s > 0
                else [(3.4, -3.8), (3.6, -2.5), (1.8, -2.4), (1.8, 0)],
                "black",
                "x",
                12,
            )
    return [body, top, k.make("bits_disk", m["inside"])]


def diskette(m, arts, front):
    """Sony drive under its bracket, which hangs from the front wall by one screw."""
    x0, x1, z = -70.0, 38.0, 112.4
    top = steel("fbtop", (x1 - x0, 137, 1.0), ((x0 + x1) / 2, 76.5, z), m, 0)
    geo.cut(top, [geo.prism("s", [(-30, 128), (2, 128), (2, 170), (-30, 170)], "z", z - 4, z + 4, None)])
    raised = geo.prism(
        "fbrise",
        [(-26, 14), (30, 14), (30, 96), (12, 96), (2, 106), (-26, 106)],
        "z",
        z + 0.6,
        z + 1.9,
        m["galv"],
        0.5,
        1,
    )
    out = [top, raised]
    out += [steel("fbside", (1.0, 130, 27), (x, 80, z - 27), m, 0) for x in (x0 + 0.5, x1 - 0.5)]
    out.append(fold("fbtab", (28, 17, 1.0), (-16.7, 31, 114.4), m, 0))
    out.append(
        fold("fbrim", (x1 - x0 + 1, 14.5, 1.0), ((x0 + x1) / 2, 33.2, 113.4), m, 0)
    )  # the rim runs on over the drive
    out.append(steel("fbdrop", (30, 1.0, 2.4), (-16.7, 24, 112.6), m, 0))
    k = Kit(arts)
    k.at(-34, 108, z + 1.12).label("bar", 62, 13)
    k.at(-48, 76, z + 1.12).label("fdd", 40, 46)
    k.at(-16.7, 31, 115.4).tube([(4.6, 0), (4.6, 2.2), (3.4, 2.4), (3.4, 3.4)], "black", "z", 14)
    k.at(-30, 157.4, 88).box(48, 4.0, 8.8, "slotblack", y=2)
    for i in range(17):
        for s in (0, 1):
            k.at(-30 + (i - 8) * 2.54, 160, 91 + s * 2.54).box(0.6, 5.0, 0.6, "gold", y=1)
    k.at(16, 157.4, 88).box(12, 5.0, 6, "white", y=2)
    k.at(-14, 84, 85.8).box(92, 120, 0.5, "pcb", floor=True)
    k.at(-14, 84, 85.7, 0, 180).label("diskpcb", 88, 116)
    k.at(-14, 60, 84.8).tube([(20, 0), (21, 0.9)], "zinclite", "z", 28)
    return [*front, *out, k.make("bits_fdd", m["inside"])]


# --- supply ---------------------------------------------------------------------------------


def supply(m, arts, mains):
    x0, x1, y0, y1, z0, z1 = PSU
    fx, fz = rear.FAN
    box = geo.box("psubox", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["galv"], 0.8, 1)
    cuts = [
        geo.prism(
            "s",
            [(fx + 46 * math.cos(a), fz + 46 * math.sin(a)) for a in (2 * math.pi * i / 32 for i in range(32))],
            "y",
            394,
            425,
            None,
        )
    ]
    cuts.append(geo.box("s", (33, 20, 27), (88.1, 415, rear.Z(23.0) - 13.4), None, 0))
    for i in range(12):  # slits in the front and the left side
        for z in (64, 78):
            cuts.append(geo.box("s", (3.0, 9, 9), (112 + 7.4 * i, y0, z), None, 0))
    for i in range(9):
        for z in (30, 48, 66, 84):
            cuts.append(geo.box("s", (9, 6.0, 3.0), (x0, 300 + 8.6 * i, z), None, 0))
    geo.cut(box, cuts, m["void"])
    k = Kit(arts)
    k.at(150, 368, z1 + 0.12, -90).label("psu", 92, 46)
    k.at(114, 390, z1 + 0.12, -90).label("psuwarn", 38, 16)
    k.at(114, 347, z1 + 0.12, -90).label("bar", 40, 10)
    for x, y in ((70, 293), (204, 293), (204, 410), (70, 410)):
        k.at(x, y, z1).screw(2.6, h=1.2)
    k.at(98, y0, 48).tube([(15, -1.4), (16, -0.6), (16, 0)], "black", "y", 20)
    return [box, *mains, k.make("bits_psu", m["inside"])]


P1 = ["worange", "worange", "wblack", "wred", "wblack", "wred", "wblack", "wwhite", "wblue", "wyellow"]


def loom_main(arts):
    """The 20-wire lead from the supply to the back of the riser card."""
    k = Kit(arts)
    u, v = lay.POWER
    x, y, z = RX + 1.6 + 12.2, RY - u, RZ + v
    k.at(x + 2, y, z).box(17, 44, 10, "clear", z=-5, floor=True)
    for i, c in enumerate(P1):
        for s, d in ((-1, c), (1, ("wred", "wblack", "worange")[i % 3])):
            q = (i - 4.5) * 4.2
            a = 2 * math.pi * (i + 0.5 * s) / 10
            r = 3.0 + s
            k.at().lead([(92 + r * math.cos(a), 287, 46 + r * math.sin(a)), (92 + r * math.cos(a), 279, 47 + r * math.sin(a)), (88 + s * 2, 266 + q * 0.2, 60 + s * 2),
                         (76, y + q * 0.7 + 4, z - 5 + s * 2), (x + 9.0, y + q, z + s * 2.1)], 0.9, d, 5, 4)  # fmt: skip
    k.at(90, 271, 54, 0, 60).tube([(6.4, 0), (6.4, 2.0)], "white", "x", 12)
    return [k.make("bits_loom", arts["m"]["inside"])]


FOUR = ("wyellow", "wblack", "wblack", "wred")


def loom_drives(arts):
    """Supply leads of the CD-ROM drive and the hard disk."""
    k = Kit(arts)
    for (px, py, pz), dz in (((76, 206, 87.5), 10), ((DISK[0] + 39, DISK[1] + 76, 45.5), -14)):
        for i, c in enumerate(FOUR):
            o = (i - 1.5) * 5.08
            k.at().lead(
                [
                    (104 + i * 1.6, 287, 40),
                    (104 + i * 1.6, 274, 41),
                    ((104 + px) / 2 + o * 0.5, 256, 52 + dz + i),
                    (px + o, py + 26, pz + 2),
                    (px + o, py + 12, pz),
                ],
                0.95,
                c,
                5,
                5,
            )
        k.at(px, py + 7.4, pz - 4.2).box(21.5, 13, 8.4, "white", floor=True)
    return [k.make("bits_drivelead", arts["m"]["inside"])]


# --- flat cables ----------------------------------------------------------------------------


def plug(k, at, along, ln, col):
    """Flat cable plug, `along` "x" or "y", pushed on in the other level direction."""
    d = (ln + 5, 12.0) if along == "x" else (12.0, ln + 5)
    k.at(*at).box(*d, 6.4, col, z=-3.2, floor=True)


def cable_ide(arts):
    """40-wire cable: riser card, hard disk, CD-ROM drive."""
    k = Kit(arts)
    u, v = lay.IDE1
    y, z = RY - u, RZ + v
    x = RX + 1.6 + 9
    plug(k, (x, y, z), "y", 50, "grey")
    dx, dy, dz = DISK[0] - 17, DISK[1] + 82, 45.4
    plug(k, (dx, dy, dz), "x", 50, "grey")
    plug(k, (128, 210, 87.8), "x", 50, "plugblue")
    # out of the riser plug, turned a quarter on the floor of the bay, up to the disk and on to the CD-ROM drive
    k.at().ribbon([(x + 5, y, z), (x + 14, y, z - 8), (80, y, 9), (112, y, 7.5)], 50, (0, 1, 0), 5)
    k.at().ribbon([(dx, 172, 8.6), (dx, 214, 9), (dx, 224, 22), (dx, 218, 42), (dx, dy + 5, dz)], 50, (1, 0, 0), 5)
    k.at().ribbon(
        [
            (dx, dy + 5, dz + 1),
            (dx, 226, 48),
            (122, 258, 60),
            (125, 270, 80),
            (127, 254, 94),
            (128, 228, 92),
            (128, 215, 88),
        ],
        50,
        (1, 0, 0),
        5,
    )
    return [k.make("bits_ide", arts["m"]["inside"])]


def cable_diskette(arts):
    """34-wire cable with the blue plug at the riser card, and the drive's four supply leads."""
    k = Kit(arts)
    u, v, _n, _l = lay.HEADERS["fdd"]
    y, z, x = RY - u, RZ + v, RX - 9
    plug(k, (x, y, z), "y", 43, "plugblue")
    fx, fy, fz = -30, 167, 92.4
    plug(k, (fx, fy, fz), "x", 43, "slotblack")
    k.at().ribbon(
        [(x - 5, y, z), (x - 14, y, z + 8), (4, y + 5, z + 10), (-20, y + 14, z + 4), (-30, y + 20, z - 2)],
        43,
        (0, 1, 0),
        5,
    )
    k.at().ribbon(
        [(fx, y + 41, z - 3.0), (fx, y + 46, z - 9), (fx, y + 30, z - 14), (fx, 186, z - 10), (fx, fy + 5, fz)],
        43,
        (1, 0, 0),
        5,
    )
    k.at(4, y + 3, z + 11.2, 100).label("wirelabel", 24, 20)
    for i, c in enumerate(("wyellow", "wblack", "wblack", "wred")):
        o = (i - 1.5) * 2.5
        k.at().lead(
            [(16 + o, 162, 91), (16 + o, 176, 90), (18 + o, 186, 82), (25, 199 + o, 84), (32, 200 + o, 88)],
            0.8,
            c,
            5,
            4,
        )
    k.at(16, 164, 88.4).box(11.4, 9, 5.2, "white", floor=True)
    k.at(31, 201, 85).box(8, 13, 8, "white", floor=True)
    return [k.make("bits_fddcable", arts["m"]["inside"])]


def cable_audio(arts):
    """Sound lead of the CD-ROM drive: over the centre wall and along the riser card to its rear end."""
    k = Kit(arts)
    k.at().lead(
        [
            (174, 206, 86),
            (174, 232, 86),
            (160, 256, 110),
            (110, 254, 117),
            (62, 250, 119.5),
            (40, 246, 119.5),
            (26, 226, 117),
            (12, 216, 104),
            (-8, 240, 70),
            (-18, 300, 34),
            (4, 350, 26),
            (20, 359, 16.4),
        ],
        2.0,
        "black",
        7,
        5,
    )
    k.at(174, 207, 82).box(13, 9, 7, "slotblack", floor=True)
    k.at(-15.6, 292, 35.6, 98, 24).tube([(2.5, -12), (2.5, 12)], "white", "x", 8)
    k.at(26, 359, 12).box(9, 11, 5.4, "slotblack", floor=True)
    return [k.make("bits_audio", arts["m"]["inside"])]


# --- fan ------------------------------------------------------------------------------------

FC = (-133.0, 48.0, 50.0)  # middle of the front fan


def fan_front(m, arts):
    """Nidec fan in its cream holder behind the vents, with the lead tray on top."""
    x, y, z = FC
    c, k = m["housing"], Kit(arts)
    w = 106.0
    frame = geo.box("fhouse", (w, 21.6, 92), (x, 52.2, 4.4), c, 1.2, 1)
    r = 45.0
    oct_ = [
        (x + 46.5 * a, z + 43.5 * b)
        for a, b in ((-1, -0.62), (-0.62, -1), (0.62, -1), (1, -0.62), (1, 0.62), (0.62, 1), (-0.62, 1), (-1, 0.62))
    ]
    geo.cut(frame, [geo.prism("s", oct_, "y", 40, 80, None)])
    geo.cut(frame, [geo.cylinder("s", 42, 20, 60, "y", None, (x, z), 32)])
    duct = [geo.cylinder("fduct", 42.4, 44, 62, "y", m["black"], (x, z), 32)]
    geo.cut(duct[0], [geo.cylinder("s", 40.4, 30, 80, "y", None, (x, z), 32)])
    corner = geo.prism("fplate", oct_, "y", 58, 61, m["black"])
    geo.cut(corner, [geo.cylinder("s", 40.4, 30, 80, "y", None, (x, z), 32)])
    out = [frame, *duct, corner]
    out.append(geo.box("ftray", (w, 18, 2.0), (x, 50.2, 94.5), c, 0.4, 1))
    out += [geo.box("ftrim", (w, 1.8, 7), (x, yy, 95), c, 0.4, 1) for yy in (42.2, 58)]
    out += [geo.box("ftab", (5, 4, 9), (x + 24 * i, 43.4, 95), c, 0.5, 1) for i in (-2, -1, 0, 1, 2)]
    out += [geo.box("fblock", (9, 14, 7), (x + s * 48, 50, 95), c, 0.5, 1) for s in (-1, 1)]
    k.at(x, 0, z).tube([(17, 47), (17.6, 48), (17.6, 60), (17, 61)], "black", "y", 28)
    u0, v0, u1, v1 = k.rects["hub"][0]  # round label, read from the board's side
    ring = [2 * math.pi * i / 28 for i in range(28)]
    n = k.at()._add([(x - 16.6 * math.cos(t), 61.1, z + 16.6 * math.sin(t)) for t in ring])
    k.poly(
        list(range(n, n + 28)),
        [
            ((u0 + u1) / 2 + (u1 - u0) * 0.49 * math.cos(t), (v0 + v1) / 2 + (v1 - v0) * 0.49 * math.sin(t))
            for t in ring
        ],
    )
    for i in range(7):
        a = 360 / 7 * i
        rows = []
        for q in range(5):
            rad = 17 + (r - 5.2 - 17) * q / 4
            for d, yy in ((-13 - q * 1.2, 46.5), (13 + q * 1.2, 57.5)):
                t = math.radians(a + d * 1.25 * (1 - 0.06 * q) + q * 4)
                rows.append((x + rad * math.cos(t), yy, z + rad * math.sin(t)))
        n = k.at()._add(rows)
        for q in range(4):
            f = (n + 2 * q, n + 2 * q + 1, n + 2 * q + 3, n + 2 * q + 2)
            k.poly(list(f), "chip")
            k.poly(list(f[::-1]), "chip")
    for j, s in enumerate((-1, 1, 0)):  # struts to the hub
        t = math.radians(90 + 120 * j)
        k.at().poly_bar(
            (x + 16 * math.cos(t), 59.4, z + 16 * math.sin(t)),
            (x + 41 * math.cos(t), 59.4, z + 41 * math.sin(t)),
            2.0 + 0 * s,
            2.4,
            "black",
        )
    # its lead, in a grey sleeve, to the brown plug on the riser card; the other wires lie in the tray
    for i, c_ in enumerate(("wred", "wyellow", "wblack")):
        k.at().lead(
            [
                (x + 14, 60.6, z + 4 - i * 2),
                (x + 30, 62, z + 10 - i * 2),
                (x + 47, 62.5, z + 4 - i * 2),
                (-79, 63, 40 - i * 2),
                (-70, 66, 30),
            ],
            0.8,
            c_,
            5,
            4,
        )
    k.at().lead(
        [
            (-71, 65, 31),
            (-62, 76, 23),
            (-59, 120, 21),
            (-58, 190, 24),
            (-52, 226, 42),
            (-30, 226, 74),
            (0, 212, 92),
            (18, 206, 94),
        ],
        2.4,
        "capgrey",
        7,
        5,
    )
    for i, c_ in enumerate(("wred", "wyellow", "wblack")):
        k.at().lead([(17, 206, 94), (22, 206 + (i - 1) * 2, 93.6), (27, 206 + (i - 1) * 2.5, 93)], 0.8, c_, 5, 3)
    k.at(30, 206, 89.6).box(9, 10, 6.4, "plugbrown", floor=True)
    for i, c_ in enumerate(("worange", "wgreen", "wred", "wblack", "wyellow", "wbrown", "wblack")):
        yy, zz = 44.6 + i * 1.3, 98.2 + (i % 2) * 1.5
        k.at().lead(
            [
                (x - 44, yy + 9 - i, zz),
                (x - 50, yy + 5, zz + 1),
                (x - 44, yy + 1, zz),
                (x - 12, yy, zz + 0.8),
                (x + 20, yy + 0.8, zz),
                (x + 44, yy + 1, zz),
                (x + 50, yy + 5, zz + 1),
                (x + 44, yy + 9 - i, zz),
            ],
            0.8,
            c_,
            5,
            3,
        )
    return [*out, k.make("bits_fan", m["inside"])]
