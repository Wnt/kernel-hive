"""What stands beside the system module in the SGI O2: disk sled, audio and video module, power supply, CD-ROM drive, chassis.

The two sleds are built lying down like the system module: x from the edge that is the foot in the machine, y 0 at the rear
face and negative towards the front, z up from the side that faces the system module. The other units stand in the
machine: x from its middle, y from the front, z from the desk.
"""

import geo
from machines.indy import boards as ib
from machines.o2.boards import picture

SLED = (108.0, 205.0, 32.6)  # width across, depth, thickness
AV = (108.0, 203.0, 25.6)
FACE = 5.0  # the sleds' rear plates come from the closed machine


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
    x, y, z = 54.0, -127.0, 5.6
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
    riser = geo.box("riser", (37, 78, 2.2), (w / 2, -57.4, t - 0.4), b, 0.3, 1)
    for o in (shell, tin, riser):  # room for the sockets, which come from the closed machine
        geo.cut(o, [geo.box("s", (30, 72, 30), (w / 2, -57.4, 12), None, 0)], b)
    out = [shell, tin, riser]
    k = ib.loose(arts)
    for i in range(6):  # holes of the tin box in the slots
        for x in (36, 48, 62, 74):
            k.at(x, -124 - i * 9.4, t - 3.8)
            k.tube([(1.9, 0), (1.9, 0.06)], "black", n=12)
    for i in range(16):
        k.at(11, -38 - i * 9.4, t - 3.8)
        k.tube([(1.8, 0), (1.8, 0.06)], "black", n=12)
    k.at()
    x0 = w / 2
    for x, y in (
        (x0 - 24, -22),
        (x0 - 24, -58),
        (x0 - 24, -94),
        (x0 + 24, -22),
        (x0 + 24, -58),
        (x0 + 24, -94),
        (x0 - 11, -101),
        (x0 + 11, -101),
    ):
        k.box(3.6, 6, 1.4, "silver", x, y, t - 0.6, taper=0.6)
    k.box(72, 6, 8, "cream", w / 2, -d, 9, floor=True)  # contact strip for the socket in the case
    k.box(68, 0.4, 5, "gold", w / 2, -d - 3, 10.4)
    return [*out, k.make("bits", m["print"])]


# --- power supply, drive, chassis --------------------------------------------------

PSU = (-79.4, 31.6, 44.0, 237.0, 160.2, 241.6)  # x0, x1, y0, y1, z0, z1
CD = (-73.0, 73.0, 23.0, 217.0, 244.0, 285.2)
PLUG = (-31.0, 57.0, 163.4)  # connector of the supply: middle, width, foot


def supply(m, arts):
    """Sony's box for the O2: air enters through two sides full of holes, the fan blows it out behind the blue louvres."""
    x0, x1, y0, y1, z0, z1 = PSU
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z1 - z0
    box = geo.box("supply", (w, d, h), (cx, cy, z0), m["print"], 0.8, 2)
    ib.swatch(box, arts["psugrey"])
    fx, fz = cx + 18, z0 + h / 2
    hole = geo.box("s", (74, 30, h - 5), (fx, y1 - 11, z0 + 2.5), None, 0)
    geo.cut(box, [hole], m["print"])
    ib.swatch(box, arts["psugrey"])
    k = ib.loose(arts)
    k.box(74, 0.4, h - 5, "black", fx, y1 - 25.4, z0 + 2.5)
    k.at(fx, y1 - 25, fz, rx=-90)
    k.tube([(36.4, 24), (36.4, 6), (38, 2)], "fan", n=36)
    k.tube([(15, 0.4), (15, 19), (14, 20), (0, 20)], "fanhub", n=24)
    for i in range(7):
        k.at(fx, y1 - 25, fz, ry=0)
        k.m = k.m @ geo.Matrix.Rotation(i * 0.8976, 4, "Y") @ geo.Matrix.Rotation(0.6, 4, "X")
        k.box(12, 1.6, 21, "fan", 0, 10, 14.4, floor=True)
    k.at()
    for i in range(5):  # holes: the side towards the system module, and the front half of the underside
        for j in range(3):
            picture(k, "perf", (x1, y0 + 6 + i * 30, z0 + 2 + j * 26), (0, 30, 0), (0, 0, 26), 0.05)
    for i in range(4):
        for j in range(3 if i else 4):
            picture(k, "perf", (x1 - 3 - i * 26.4, y0 + 8 + j * 29, z0), (-26.4, 0, 0), (0, 29, 0), 0.05)
    for i in range(8):  # springs along the rear end
        k.box(1.2, 14, 8, "spring", x1 + 0.6, y1 - 24, z0 + 5 + i * 9.2, floor=True)
        k.box(9, 14, 1.2, "silver", x0 + 24 + i * 10, y1 - 22, z1, floor=True)
    k.box(1, 20, 78, "tan", x1 + 0.1, y1 - 24, z0 + 2)
    picture(k, "psu_label", (x0 + 6, y1 - 122, z1), (0, -56, 0), (50, 0, 0), 0.06)
    picture(k, "psu_caution", (x0 + 6, y1 - 38, z1), (0, -76, 0), (96, 0, 0), 0.06)
    picture(k, "code_psu", (x0 + 64, y1 - 124, z1), (0, -52, 0), (12, 0, 0), 0.05)
    for a, b, q in ((x0 - 0.1, y1 - 40, z0 + 10), (x0 + 60, y1 - 116, z1 + 0.1)):  # windows for the catch
        k.box(0.3 if q < z1 else 8, 13, 8 if q < z1 else 0.3, "black", a, b, q - (0 if q < z1 else 0.2))
    k.at(x1 - 24, y1 - 46, z0, ry=180)
    k.tube([(3.4, 0), (3.4, 2.4), (2.6, 3), (0, 3)], "brass", n=16)
    k.at()
    px, pw, pz = PLUG
    k.box(pw + 16, 1, 17, "psugrey", px, y0 - 0.5, pz - 2)
    k.box(pw, 9, 12, "cream", px, y0 - 4.5, pz)
    for i in range(12):
        for j in range(2):
            k.box(2.8, 0.3, 3, "black", px + (i - 5.5) * 4.4, y0 - 9.1, pz + 1.8 + j * 5)
    for s in (-1, 1):  # guide pins
        k.at(px + s * (pw / 2 + 5), y0 - 1, pz + 6, rx=90)
        k.tube([(3, 0), (3, 7), (1.6, 10), (0, 10)], "cream", n=14)
        k.at()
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


INNER = (-93.0, 85.2, 32.0, 243.4, 9.4, 242.7)  # room of the steel case; its left wall steps in to -81 above the shelf
WALLS = (1.9, -32.0, -65.0)  # dividers between system module, disk, second bay, audio and video
SHELF, FOOT = 157.4, 31.6  # top of the beam under the supply, floor of the narrow bays
# sockets on the front wall: middle x, foot z, length, how far they stand out, colours of housing and slot
SOCKETS = (
    (74.7, 23, 116, 12.4, "contact", "black"),
    (-11.5, 48, 71, 9, "header", "black"),
    (-44.7, 48, 71, 9, "header", "black"),
    (-79, 51, 73, 8, "cream", "tan"),
)


def chassis(m, arts):
    """Steel case inside the plastic: outer walls, dividers, the supply's shelf, sockets on the front wall."""
    z = m["zinc"]
    k = ib.loose(arts)
    out = []
    x0, x1, y0, y1, z0, z1 = INNER
    cy, d, up = (y0 + y1) / 2, y1 - y0, -81.0

    def sheet(size, at):
        out.append(geo.box("sheet", size, at, m["floor"] if size[2] == 1 and size[1] > 9 else z, 0))

    sheet((x1 - x0, d, 1), ((x0 + x1) / 2, cy, z0))
    sheet((x1 - up, d, 1), ((up + x1) / 2, cy, z1))
    front = geo.box("sheet", (x1 - x0, 1, SHELF - z0), ((x0 + x1) / 2, y0, z0), z, 0)
    geo.cut(
        front,
        [
            geo.box("s", (8 if c != "contact" else 15, 5, h + 2), (x, y0, b - 1), None, 0)
            for x, b, h, _d, c, _s in SOCKETS
        ],
        z,
    )
    out.append(front)
    front = geo.box("sheet", (x1 - up, 1, z1 - SHELF), ((up + x1) / 2, y0, SHELF), z, 0)
    geo.cut(front, [geo.box("s", (PLUG[1] + 18, 5, 17), (PLUG[0], y0, PLUG[2] - 2), None, 0)], z)
    out.append(front)
    sheet((0.8, d, z1 - z0), (x1, cy, z0))
    side = geo.box("sheet", (0.8, d, SHELF - z0), (x0, cy, z0), z, 0)
    geo.cut(
        side, [geo.box("s", (8, 110, 45), (x0, 200.2, 66), None, 0)], z
    )  # the audio and video sockets look out here
    out.append(side)
    sheet((0.8, d, z1 - SHELF), (up, cy, SHELF))
    sheet((up - x0, d, 0.8), ((up + x0) / 2, cy, SHELF))
    sheet((WALLS[0] - x0, d, 1), ((x0 + WALLS[0]) / 2, cy, FOOT - 1))
    sheet((WALLS[0] - x0, 1, FOOT - z0 - 1), ((x0 + WALLS[0]) / 2, y1 - 5, z0))
    for x in WALLS:
        a = z0 if x > 0 else FOOT
        ob = geo.box("sheet", (1, d - 6, SHELF - a), (x, cy - 2, a), z, 0)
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
    wall = 33.6
    sheet((wall - up, d - 6, 1), ((wall + up) / 2, cy - 2, SHELF - 1))
    lip = geo.box("sheet", (wall - up, 1, 8), ((wall + up) / 2, y1 - 6, SHELF - 8), z, 0)
    geo.cut(lip, [geo.box("s", (9, 5, 3), (x, y1 - 6, SHELF - 5.4), None, 0) for x in (24, -70)], z)
    out.append(lip)
    sheet((0.8, d - 6, z1 - SHELF), (wall, cy - 2, SHELF))
    for i in range(5):  # full of holes: wall beside the supply, shelf, floor
        for j in range(3):
            y, h = y0 + 20 + i * 34, SHELF + 2 + j * 28
            picture(k, "perf", (wall - 0.4, y + 32, h), (0, -32, 0), (0, 0, 27), 0.04)
            picture(k, "perf", (wall + 0.4, y, h), (0, 32, 0), (0, 0, 27), 0.04)
    for i in range(3):
        for j in range(3):
            picture(k, "perf", (-66 + i * 32, y0 + 24 + j * 31, SHELF), (32, 0, 0), (0, 28, 0), 0.04)
    for i in range(2):
        for j in range(5):
            picture(k, "perf", (12 + i * 34, y0 + 30 + j * 36, z0 + 1), (32, 0, 0), (0, 28, 0), 0.04)
    for a, b in zip(WALLS, (*WALLS[1:], x0), strict=True):  # drops that guide the sleds
        for i in range(6):
            for s in (0.28, 0.72):
                k.at(a + (b - a) * s, y0 + 24 + i * 32, FOOT)
                k.tube([(3, 0), (2.4, 0.9), (1, 1.2)], "silver", n=10)
    for x, h in (
        (47.8, 145),
        (48.5, 23.4),
        (-9.6, 137),
        (-24.4, 123),
        (-45.3, 138),
        (-9.5, 38),
        (-24.1, 37),
    ):  # bosses and holes of the front wall
        k.at(x, y0 + 0.5, h, rx=-90)
        k.tube([(5.6, 0), (5, 1), (2.6, 1), (2.6, 0.2)], "clamp", n=18)
        k.tube([(2.6, 0.3), (0, 0.3)], "black", n=14)
    k.at()
    k.box(24, 1, 15, "clamp", 40, y0 + 0.6, 47.6)
    # knob under the supply's shelf that lets the supply go
    k.at(6, y1 - 12, SHELF - 9)
    k.tube([(8.6, 0), (9.4, 0.8), (9.4, 6.6), (8.6, 7.4)], "blackp", n=24)
    k.at()
    k.box(36, 3, 3, "blackp", -14, y1 - 6, SHELF - 5.4)
    k.box(26, 86, 1.6, "o2blue", -4, y0 + 74, z1 + 1.0)  # strip that holds the CD-ROM drive
    for y in (38, 110):
        ib.screw(k, -4, y0 + y, z1 + 2.6, 3.4, 1.2)
    picture(k, "code_psu", (40, y0 + 90, z1 + 1), (0, -40, 0), (10, 0, 0), 0.05)
    return [*out, k.make("bits", m["print"])]


def front_plane(m, arts):
    """Board in front of the steel case. Its sockets reach through the front wall into every bay."""
    y = INNER[2] - 5
    x0, x1, z0, z1 = -83.0, 83.0, 21.0, 185.0
    ob = geo.box("board", (x1 - x0, 1.6, z1 - z0), (0.5 * (x0 + x1), y, z0), m["print"], 0)
    ib.swatch(ob, arts["planegreen"])
    k = ib.loose(arts)
    picture(k, "front_plane", (x0, y - 0.8, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), 0.03)
    for x, b, h, deep, col, slot in SOCKETS:
        w = 13.6 if col == "contact" else 6.6
        k.box(w, deep + 4.6, h, col, x, y + 0.8 + (deep + 4.6) / 2, b)
        k.box(w * 0.3, 0.1, h - 6, slot, x, y + deep + 5.45, b + 3)
    x, w, b = PLUG
    k.box(w + 2, y1 := 12, 14, "white", x, y + 0.8 + y1 / 2, b - 1)
    k.box(w - 1, 0.1, 10, "beige", x, y + y1 + 0.85, b + 1)
    k.box(60, 7, 8, "header", 44, y - 4.3, 168)  # flat cable of the front panel and the CD-ROM drive
    k.box(24, 9, 9, "white", -70, y - 5.3, 166)
    for i in range(3):
        k.box(3, 2, 1.6, ("leafgreen", "red", "leafgreen")[i], 10 + i * 5, y - 1.8, 150)
    return [ob, k.make("bits", m["print"])]
