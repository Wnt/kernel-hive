"""What stands beside the system module in the SGI O2: disk sled, audio and video module, power supply, CD-ROM drive, chassis.

The two sleds are built lying down like the system module: x from the edge that is the foot in the machine, y 0 at the rear
face and negative towards the front, z up from the side that faces the system module. The other units stand in the
machine: x from its middle, y from the front, z from the desk.
"""

import geo
import indy_boards as ib
from machines.o2_boards import picture

SLED = (108.0, 212.0, 34.0)  # width across, depth, thickness
AV = (108.0, 208.0, 31.0)
FACE = 3.0  # the sleds' rear plates come from the closed machine


def _box(out, mat):
    def box(size, at, r=0.4):
        out.append(geo.box("wall", size, at, mat, r, 1))

    return box


# --- disk sled -------------------------------------------------------------------


def sled(m, arts):
    """Black plastic sled: an open box behind the rear plate, then the frame that holds the disk."""
    w, d, t = SLED
    out, b = [], m["bay"]
    box = _box(out, b)
    box((w - 8, 56, 1.6), (w / 2, -FACE - 28, 4), 0)
    for x in (6, w - 6):
        box((1.8, 56, 25), (x, -FACE - 28, 4))
    box((w - 10, 1.8, 25), (w / 2, -FACE - 55, 4))
    for x in (2.6, w - 2.6):  # side rails, open in the middle, with a tip that finds its hole in the case
        box((3, d - 6, 6), (x, -d / 2, 4))
        box((3, d - 6, 3), (x, -d / 2, 14))
        for i in range(7):
            box((3, 2, 12), (x, -8 - i * 32, 4), 0)
        out.append(geo.hull("tip", [(x - 2, -d + 2, 6), (x + 2, -d + 2, 6), (x + 2, -d + 2, 12), (x - 2, -d + 2, 12)],
                            [(x - 1, -d - 18, 8), (x + 1, -d - 18, 8), (x + 1, -d - 18, 10), (x - 1, -d - 18, 10)], b))  # fmt: skip
    for y in (-66, -112, -160, -206):
        box((w - 8, 5, 2), (w / 2, y, 4), 0)
    k = ib.loose(arts)
    n = 12
    for s, x0 in ((-1, 0.6), (1, w - 0.6)):  # bowed springs along both edges
        pts = [(x0 + s * (3.6 if s > 0 else 0.8) * (1 - (2 * i / n - 1) ** 2), -92 - i * 7.4) for i in range(n + 1)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:], strict=False):
            for q in (
                ((xa, ya, 5), (xb, yb, 5), (xb, yb, 11), (xa, ya, 11)),
                ((xb, yb, 5), (xa, ya, 5), (xa, ya, 11), (xb, yb, 11)),
            ):
                k.quad(list(q), "silver")
        for i in (4, 8):
            k.box(4, 9, 5, "foam", pts[i][0] - s * 3, pts[i][1], 5.6)
    return [*out, k.make("bits", m["print"])]


def disk(m, arts):
    """IBM Ultrastar 2ES, 4.5 GB, 3.5-inch, under its fragile strip and copper tape."""
    x, y, z = 54.0, -135.5, 7.0
    k = ib.loose(arts)
    body = geo.box("disk", (101.6, 147, 17), (x, y, z), m["bay"], 1.2, 2)
    lid = geo.box("disk", (99, 143, 8.4), (x, y, z + 17), m["lid"], 1.6, 2)
    top = z + 25.4
    k.box(97, 143, 0.9, "green", x, y, z - 0.9, floor=True)
    # motor under its sticker, near the end by the rear plate
    k.at(x + 25, y + 50, top)
    k.tube([(17, 0), (17, 0.5), (16, 0.6)], "taupe", n=32)
    k.at()
    picture(k, "disk", (x + 8.6, y + 28, top), (0, -60, 0), (39, 0, 0), 0.08)
    picture(k, "fragile", (x - 5.5, y + 60, top), (0, -84, 0), (13, 0, 0), 0.12)
    k.box(14.4, 146, 0.06, "copper", x + 1, y, top + 0.02)
    picture(k, "disk_rating", (x - 46, y - 32, top), (0, -38, 0), (21, 0, 0), 0.08)
    # window over the disk's own board, with its cross bars and a silver label
    k.box(34, 44, 0.05, "black", x - 28, y + 43, top)
    for i in range(3):
        for j in range(2):
            k.box(8.4, 11, 0.06, "green", x - 38 + i * 10.4, y + 38 - j * 14, top + 0.01)
    k.box(26, 13, 0.08, "ribbongrey", x - 29, y + 57, top + 0.02)
    k.box(15, 5, 0.1, "yellow", x - 32, y + 57, top + 0.02)
    for a, b in ((-22, 0), (-32, 10)):  # pressed ribs
        k.at(x + a, y - 12, top, rz=14)
        k.box(3, 38 - b, 0.7, "hddblack", taper=0.6)
        k.at()
    for px in (-46, 46):
        for py in (-68, 4, 68):
            ib.screw(k, x + px, y + py, top, 2.6, 0.9)
    k.box(
        74, 7, 9, "header", x - 6, y - 73.5, z + 1, floor=True
    )  # one connector for data and power, straight into the case
    k.box(66, 0.3, 3, "contact", x - 6, y - 77.1, z + 4)
    return [body, lid, k.make("bits", m["print"])]


# --- audio and video module ---------------------------------------------------------


def av(m, arts):
    """Black cage over a tin box; its sockets look out through the side of the computer."""
    w, d, t = AV
    b = m["bay"]
    shell = geo.box("cage", (w - 6, d - FACE - 2, t - 1), (w / 2, -FACE - (d - FACE) / 2, 0.5), b, 1.2, 2)
    slots = []
    for i in range(16):
        y = -38 - i * 9.4
        slots += [
            geo.box("s", (17, 4.4, 14), (3 + 5.5, y, t - 11), None, 0),
            geo.box("s", (17, 4.4, 14), (w - 8.5, y, t - 11), None, 0),
        ]
    for i in range(6):
        y = -124 - i * 9.4
        slots += [geo.box("s", (19, 4.4, 5), (x, y, t - 4), None, 2) for x in (42, 68)]
    geo.cut(shell, slots, b)
    tin = geo.box("tin", (w - 9, d - 12, t - 5), (w / 2, -d / 2, 1.2), m["zinc"], 0, 1)
    panel = geo.box("panel", (45, 96, 2), (w / 2, -FACE - 49, t - 2.2), b, 0.4, 1)
    out = [shell, tin, panel]
    k = ib.loose(arts)
    for i in range(6):  # holes of the tin box in the slots
        for x in (36, 48, 62, 74):
            k.at(x, -124 - i * 9.4, t - 3.8)
            k.tube([(1.9, 0), (1.9, 0.06)], "black", n=12)
    for i in range(16):
        k.at(11, -38 - i * 9.4, t - 3.8)
        k.tube([(1.8, 0), (1.8, 0.06)], "black", n=12)
    k.at()
    z = t - 0.2
    x0 = w / 2
    k.box(26, 13.6, 0.1, "clamp", x0, -30, z)
    for s in (-1, 1):
        k.at(x0 + s * 6.4, -30, z)
        k.tube([(5.2, 0.1), (5.2, 0.5), (4.4, 0.5)], "chip", n=18)
        for i, (px, py) in enumerate(((-1.8, -1.6), (1.8, -1.6), (-2, 1.6), (2, 1.6))):
            k.box(0.8, 0.8, 0.05, "gold" if i else "silver", px, py, 0.5)
        for i, col in enumerate(("yellow", "white", "red")):
            k.at(x0 + s * 6.6, -46 - i * 13, z)
            k.tube(
                [(5.4, 0), (5.4, 0.4, "black"), (4.6, 0.4), (4.6, 1.4), (4, 1.6, col), (2.4, 1.6, "black"), (2.2, 1.0)],
                "silver",
                n=22,
            )
        k.at(x0 + s * 6.6, -85, z)
        k.tube([(4.6, 0), (4.6, 0.6), (3.4, 0.8), (2, 0.8), (1.9, 0.2)], "header", n=18)
    k.at()
    for x, y in (
        (x0 - 24, -22),
        (x0 - 24, -58),
        (x0 - 24, -94),
        (x0 + 24, -22),
        (x0 + 24, -58),
        (x0 + 24, -94),
        (x0 - 11, -100),
        (x0 + 11, -100),
    ):
        k.box(3.6, 6, 1.4, "silver", x, y, t - 0.6, taper=0.6)
    k.box(72, 6, 8, "tan", w / 2, -d, 9, floor=True)  # contact strip for the socket in the case
    k.box(68, 0.4, 5, "gold", w / 2, -d - 3, 10.4)
    return [*out, k.make("bits", m["print"])]


# --- power supply, drive, chassis --------------------------------------------------

PSU = (-97.0, 33.0, 66.0, 238.0, 160.2, 243.0)  # x0, x1, y0, y1, z0, z1
CD = (-73.0, 73.0, 12.0, 206.0, 249.0, 291.0)


def supply(m, arts):
    """Tin box with its fan behind the blue grille. No photo shows it by itself: ESTIMATED from its bay and grille."""
    x0, x1, y0, y1, z0, z1 = PSU
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z1 - z0
    box = geo.box("supply", (w, d, h), (cx, cy, z0), m["zinc"], 0.8, 2)
    fx, fz = cx + 21, z0 + h / 2
    geo.cut(box, [geo.cylinder("s", 37, y1 - 27, y1 + 3, "y", None, (fx, fz), 40)], m["zinc"])
    k = ib.loose(arts)
    k.at(fx, y1 - 26, fz, rx=-90)
    k.tube([(36.6, 0), (36.6, 0.4)], "black", n=36)
    k.tube([(15, 0.4), (15, 19), (14, 20)], "fanhub", n=24)
    for i in range(7):
        k.at(fx, y1 - 26, fz, ry=0)
        k.m = k.m @ geo.Matrix.Rotation(i * 0.8976, 4, "Y") @ geo.Matrix.Rotation(0.6, 4, "X")
        k.box(12, 1.6, 23, "fan", 0, 10, 13.6, floor=True)
    k.at()
    ln = 32.0
    for i in range(3):  # perforated front end: the air comes in from the case
        for j in range(2):
            a, c = x0 + 14 + i * 34, z0 + 14 + j * 30
            picture(k, "perf", (a, y0, c), (ln, 0, 0), (0, 0, 28), 0.05)
    k.box(62, 9, 13, "header", x0 + 46, y0 - 3, z0 + 3, floor=True)
    for i in range(12):
        for j in range(2):
            k.box(2.6, 0.3, 3, "gold", x0 + 46 + (i - 5.5) * 4.6, y0 - 7.6, z0 + 5 + j * 5)
    picture(k, "code_psu", (cx - 20, cy, z1), (40, 0, 0), (0, 9, 0), 0.05)
    for x in (x0 + 8, x1 - 8):
        ib.screw(k, x, y1 - 12, z1, 3, 1)
    return [box, k.make("bits", m["print"])]


def drive(m, arts):
    """CD-ROM drive, 5.25-inch half height, bright steel lid with a step before its rear third."""
    x0, x1, y0, y1, z0, z1 = CD
    cx, w = (x0 + x1) / 2, x1 - x0
    a = geo.box("drive", (w, 128, z1 - z0 - 1.6), (cx, y0 + 64, z0), m["zinc"], 0.5, 1)
    b = geo.box("drive", (w, y1 - y0 - 128, z1 - z0), (cx, (y0 + 128 + y1) / 2, z0), m["zinc"], 0.5, 1)
    k = ib.loose(arts)
    k.box(w - 4, 1.6, 34, "blackp", cx, y1 + 0.8, z0 + 2)
    k.box(56, 6, 9, "header", x0 + 36, y1 + 3, z0 + 5, floor=True)
    k.box(22, 6, 9, "white", x1 - 18, y1 + 3, z0 + 5, floor=True)
    for i in range(4):
        k.at(x1 - 25.6 + i * 5.08, y1 + 6, z0 + 9.5, rx=-90)
        k.tube([(1.6, 0), (1.6, 0.05)], "black", n=10)
    k.at()
    k.box(40, 0.2, 9, "paper", x0 + 60, y1 + 1.7, z0 + 20)
    picture(k, "code_cd", (cx + 10, y0 + 150, z1), (-44, 0, 0), (0, -10, 0), 0.05)
    picture(k, "code_psu", (cx + 34, y0 + 70, z1 - 1.6), (-34, 0, 0), (0, -7.6, 0), 0.05)
    ib.screw(k, x0 + 30, y1 - 14, z1, 3.4, 1)
    for x in (x0 + 22, x1 - 22):
        ib.screw(k, x, y0 + 112, z1 - 1.6, 3.4, 1)
    return [a, b, k.make("bits", m["print"])]


INNER = (-101.6, 86.0, 33.0, 243.0, 14.6, 250.0)  # room of the steel case
WALLS = (2.6, -32.4, -67.8)  # dividers between system module, disk, second bay, audio and video
SHELF = 157.4  # top of a beam 7 mm deep


def chassis(m, arts):
    """Steel case inside the plastic: outer walls, dividers, the supply's shelf, sockets on the front wall."""
    z = m["zinc"]
    k = ib.loose(arts)
    out = []
    x0, x1, y0, y1, z0, z1 = INNER
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0

    def sheet(size, at):
        out.append(geo.box("sheet", size, at, z, 0))

    sheet((w, d, 1), (cx, cy, z0))
    sheet((w, d, 1), (cx, cy, z1))
    sheet((w, 1, z1 - z0), (cx, y0, z0))
    sheet((1, d, z1 - z0), (x1, cy, z0))
    side = geo.box("sheet", (1, d, z1 - z0), (x0, cy, z0), z, 0)
    geo.cut(
        side, [geo.box("s", (6, 92, 47), (x0, y1 - 54, 68), None, 0)], z
    )  # the audio and video sockets look out here
    out.append(side)
    foot = 34.0  # the narrow bays stand on a step
    sheet((WALLS[0] - x0, d, 1), ((x0 + WALLS[0]) / 2, cy, foot))
    sheet((WALLS[0] - x0, 1, foot - z0), ((x0 + WALLS[0]) / 2, y1 - 1, z0))
    for x in WALLS:
        ob = geo.box("sheet", (1, d, SHELF - (z0 if x > 0 else foot)), (x, cy, z0 if x > 0 else foot), z, 0)
        if x < 0:
            geo.cut(
                ob,
                [geo.box("s", (5, 6, 11), (x, y1 - 24 - i * 46, h), None, 0) for i in range(4) for h in (52, 92, 128)],
                z,
            )
        out.append(ob)
        k.at(x + 0.6, y1 - 12, 72, ry=90)
        k.tube([(2, -1.4), (2, 0.2), (1.4, 0.4)], "silver", n=12)
        k.at()
    sheet((34.0 - x0, d - 6, 1), ((34 + x0) / 2, cy + 2, SHELF))
    sheet((34.0 - x0, 1, 6), ((34 + x0) / 2, y1 - 4, SHELF - 6.6))
    sheet((1, d, z1 - SHELF), (34.6, cy, SHELF))
    # perforated: wall beside the supply, shelf, floor
    for i in range(5):
        for j in range(3):
            y, h = y0 + 20 + i * 34, SHELF + 6 + j * 28
            picture(k, "perf", (34.6 - 0.5, y + 32, h), (0, -32, 0), (0, 0, 28), 0.04)
            picture(k, "perf", (34.6 + 0.5, y, h), (0, 32, 0), (0, 0, 28), 0.04)
    for i in range(2):
        for j in range(4):
            picture(k, "perf", (-28 + i * 32 - 6, y0 + 40 + j * 38, SHELF + 1), (32, 0, 0), (0, 28, 0), 0.04)
    for i in range(3):
        picture(k, "perf", (26, y0 + 60 + i * 44, z0 + 1), (32, 0, 0), (0, 28, 0), 0.04)
    for a, b in zip((*WALLS[:3],), (*WALLS[1:], x0), strict=True):  # drops that guide the sleds
        for i in range(6):
            for s in (0.28, 0.72):
                k.at(a + (b - a) * s, y0 + 24 + i * 32, foot + 1)
                k.tube([(3, 0), (2.4, 1.2), (1, 1.6)], "silver", n=10)
    k.at()
    # front wall: the long sockets the modules slide into
    y = y0 + 1
    k.box(14, 13, 78, "contact", 26, y + 6, 60)
    k.box(5, 13.4, 74, "black", 26, y + 6, 62)
    k.box(20, 1.6, 96, "tan", 25, y + 0.8, 51)
    for x, col, h, z2 in ((-24, "header", 62, 62), (-59, "header", 62, 62), (-89, "cream", 76, 58)):
        k.box(9, 11, h, col, x, y + 5.5, z2)
        k.box(3, 11.4, h - 6, "black" if col == "header" else "tan", x, y + 5.5, z2 + 3)
    k.box(72, 1.6, 26, "tan", -50, y + 0.8, 176)
    k.box(66, 10, 13, "tin", -51, y + 5, 184)
    for i in range(12):
        for j in range(2):
            k.box(3, 0.4, 3, "gold", -51 + (i - 5.5) * 4.6, y + 10.2, 186 + j * 6)
    for i in range(10):
        k.box(8, 0.6, 9, "spring", -90 + i * 9.4, y + 0.6, 228)
        k.box(8, 0.6, 7, "copper", -90 + i * 9.4, y + 0.6, 218)
    # knob under the supply's shelf that lets the supply go
    k.box(24, 150, 0.7, "alloy", -30, y1 - 78, SHELF + 1.1)
    k.at(-30, y1 - 3, SHELF - 8.6)
    k.tube([(9, 0), (10.4, 0.8), (10.4, 8), (9, 8.8)], "blackp", n=24)
    k.at()
    return [*out, k.make("bits", m["print"])]
