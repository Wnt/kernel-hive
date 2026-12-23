"""What stands round the modules of the SGI Octane: frontplane with the drive bay and its fan, disk sleds, power supply,
steel case. Machine frame: x from the middle, positive on the side of the system module; y from the front; z from the desk.
Photos show these at an angle only: sizes ESTIMATED to 5 mm from the case and from drives of known size.
"""

import geo
import indy_boards as ib
from machines import octane_layout as lay
from machines.o2_boards import picture

SHEET = 80.0  # y of the front sheet
WALLS = (138.0, 65.0, -57.0, -119.0)  # case, system module | middle | XIO, case
Z0, Z1 = 11.0, 392.0
BAY = (-62.0, 62.0, 210.0, 384.0)  # opening for the drives
BAY_END = 262.0
PSU = (-56.0, 64.0, 112.0, 374.0, 13.0, 152.0)
SLOT_Z = (222.0, 279.0, 336.0)  # foot of each disk


def _sheet(out, mat):
    def sheet(size, at, r=0.0):
        out.append(geo.box("sheet", size, at, mat, r, 1))

    return sheet


def grille(k, x, z, y, r, n, s):
    """Rings and cross of a wire fan guard that looks along y."""
    import math

    for i in range(n):
        q = r * (i + 1) / n
        c = max(14, round(q * 0.7))
        pts = [(x + q * math.cos(a), y, z + q * math.sin(a)) for a in (2 * math.pi * j / c for j in range(c + 1))]
        k.wire(pts, 0.8, "silver")
    for a in (45, 135, 225, 315):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.wire([(x + 8 * c, y - s, z + 8 * d), (x + (r + 9) * c, y - s, z + (r + 9) * d)], 0.9, "silver")


def fan(out, k, mat, x, y, z, side, deep):
    """Box fan that blows along y: frame, hub and seven blades."""
    body = geo.box("fan", (side, deep, side), (x, y, z - side / 2), mat, 2, 2)
    geo.cut(body, [geo.cylinder("s", side / 2 - 3, y - deep, y + deep, "y", None, (x, z), 44)], mat)
    out.append(body)
    k.at(x, y + deep / 2 - 3, z, rx=-90)
    k.tube([(side * 0.18, -deep + 6), (side * 0.18, 0), (side * 0.17, 1)], "fanhub", n=28)
    for i in range(7):
        k.at(x, y, z)
        k.m = k.m @ geo.Matrix.Rotation(i * 0.8976, 4, "Y") @ geo.Matrix.Rotation(0.7, 4, "Z")
        k.box(side * 0.24, 1.6, side * 0.29, "fan", 0, 0, side * 0.17, floor=True, taper=-side * 0.06)
    k.at()


# --- frontplane ---------------------------------------------------------------------


def frontplane(m, arts):
    """The whole front of the machine as one unit: sheet, board with the crossbar, drive bay, backplane."""
    z = m["zinc"]
    out = []
    sheet = _sheet(out, z)
    x0, x1 = -120.0, 136.0
    front = geo.box("front", (x1 - x0, 1.2, 376), ((x0 + x1) / 2, SHEET, 14), z, 0)
    a, b, c, d = BAY
    cuts = [geo.box("s", (b - a, 8, d - c), ((a + b) / 2, SHEET, c), None, 0)]
    for x, h, r in ((-100, 276, 4), (-72, 276, 4), (-98, 226, 4), (-70, 226, 4), (118, 278, 4), (100, 246, 5), (112, 226, 4), (-80, 118, 3.4), (-54, 118, 3.4), (110, 118, 3.4),
                    (-74, 330, 6), (76, 330, 6), (-58, 176, 5), (70, 176, 5), (-22, 150, 4), (20, 150, 4)):  # fmt: skip
        cuts.append(geo.cylinder("s", r, SHEET - 4, SHEET + 4, "y", None, (x, h), 16))
    geo.cut(front, cuts, z)
    out.append(front)
    for x in (x0, x1):
        sheet((1.2, 18, 376), (x, SHEET + 9, 14))
    # drive bay
    dy = BAY_END - SHEET
    cy = SHEET + dy / 2
    sheet((b - a, dy, 1.2), ((a + b) / 2, cy, c))
    sheet((b - a, dy, 1.2), ((a + b) / 2, cy, d))
    for x in (a, b):
        side = geo.box("bay", (1.2, dy, d - c), (x, cy, c), z, 0)
        holes = [
            geo.box("s", (6, 11, 8), (x, SHEET + 38 + 48 * i, h + 14 + 8 * (i % 2)), None, 0)
            for h in SLOT_Z
            for i in range(3)
        ]
        geo.cut(side, holes, z)
        out.append(side)
    ring = geo.box("back", (b - a, 1.2, d - c), ((a + b) / 2, BAY_END, c), z, 0)
    geo.cut(ring, [geo.box("s", (102, 6, 146), (0, BAY_END, c + 12), None, 0)], z)
    out.append(ring)
    k = ib.loose(arts)
    k.box(108, 1.6, 150, "scsigreen", 0, BAY_END + 1.6, c + 10)
    picture(k, "backplane", (-54, BAY_END + 0.8, c + 10), (108, 0, 0), (0, 0, 150), 0.05)
    for h in SLOT_Z:
        k.box(62, 10, 6, "header", 1, BAY_END - 3, h + 3)
        k.box(54, 0.2, 2, "black", 1, BAY_END - 8.1, h + 5)
        for s in (-1, 1):
            k.box(5, 13, 9, "header", 1 + s * 33, BAY_END - 4, h + 1.6)
            k.box(4.6, 120, 12, "header", s * 59.5, SHEET + 92, h + 6)  # rails, with a bright spring at the mouth
            k.box(4.4, 16, 12.4, "silver", s * 59.6, SHEET + 26, h + 5.8)
            k.at(s * 61, SHEET + 13, h + 8, ry=90 * s)
            k.tube([(3, -3.4), (3, 0)], "silver", n=12)
            k.at()
    for i in range(8):
        k.box(3.6, 5, 5, "copper", -14 + i * 4, SHEET + 14, c + 1.2)
    # speaker's box, handle and the socket below it
    out.append(geo.box("speaker", (98, 24, 82), (-4, SHEET - 12.4, 14), z, 1, 1))
    out.append(geo.box("speaker", (66, 5, 58), (-4, SHEET - 26, 25), z, 2.4, 2))
    for i in range(12):
        for j in range(12):
            u, v = (i - 5.5) * 4, (j - 5.5) * 4
            if u * u + v * v < 560:
                k.at(-4 + u, SHEET - 28.6, 54 + v, rx=90)
                k.tube([(1.3, 0), (1.3, 0.1)], "black", n=8)
    k.at()
    k.box(92, 7, 15, "white", -2, SHEET - 3.6, 190, taper=0.6)
    k.box(70, 0.3, 5, "ribbongrey", -2, SHEET - 7.2, 194)
    k.box(9, 12, 34, "tin", 74, SHEET - 6, 20)
    k.box(5, 0.3, 26, "header", 74, SHEET - 12.1, 24)
    for x, h in ((-97, 352), (98, 355), (-104, 208), (-92, 150), (-58, 200), (62, 204), (62, 160), (122, 168), (-84, 116), (122, 118), (0, 160), (-44, 158), (44, 158), (58, 30), (-62, 30), (118, 28)):  # fmt: skip
        k.at(x, SHEET - 0.6, h, rx=90)
        k.tube([(3.4, 0), (3, 0.9), (1.4, 0.9), (1.4, 0.2)], "silver", n=14)
    k.at()
    w = geo.hull("wedge", [(96, SHEET - 1, 262), (122, SHEET - 1, 262), (122, SHEET - 1, 322), (96, SHEET - 1, 322)],
                 [(108, SHEET - 22, 266), (111, SHEET - 22, 266), (120, SHEET - 22, 318), (112, SHEET - 22, 318)], z)  # fmt: skip
    out.append(w)
    _board(k, out, m)
    return [*out, k.make("bits", m["print"])]


def _board(k, out, m):
    """The board behind the sheet: below and beside the drive bay, with sockets for every module."""
    a, b, c, _ = BAY
    y = SHEET + 7
    fw, fh = lay.FRONT.size
    x0, z1 = -110.0, 14 + fh  # its corner as drawn, seen from the rear: x runs towards the system module? No: from +x
    x1 = x0 + fw

    def piece(xa, xb, za, zb):
        k.box(xb - xa, 1.8, zb - za, "deep", (xa + xb) / 2, y, za)
        part = ((x1 - xb) / fw, (za - 14) / fh, (x1 - xa) / fw, (zb - 14) / fh)
        picture(k, "frontplane", (xb, y + 0.9, za), (xa - xb, 0, 0), (0, 0, zb - za), 0.05, part)

    piece(x0, x1, 14, c - 2)
    piece(x0, a - 2, c - 2, z1)
    piece(b + 2, x1, c - 2, z1)

    def edge(x, z, tall=26):  # power socket of a board: black, two rows of slits
        k.box(9, 15, tall, "header", x, y + 8, z)
        k.box(2.4, 0.2, tall - 3, "black", x, y + 15.6, z + 1.5)
        for i in range(12):
            for s in (-1, 1):
                k.box(1.4, 0.2, 1, "tan", x + s * 2.6, y + 15.6, z + 2 + i * (tall - 4) / 12)

    def pad(x, z):  # compression connector in its bright channel, with the hook for the cam
        k.box(12, 1, 44, "copperframe", x, y + 1.4, z)
        k.box(7.6, 0.2, 24, "chip", x, y + 2, z + 10)
        for i in range(12):
            for j in range(4):
                k.box(0.8, 0.1, 0.8, "gold", x + (j - 1.5) * 1.7, y + 2.2, z + 11 + i * 1.9)
        for q in (5, 39):
            k.at(x, y + 1.9, z + q, rx=-90)
            k.tube([(2.6, 0), (2.6, 0.2)], "black", n=14)
        k.at()
        for s in (-1, 1):
            out.append(geo.box("channel", (1, 13, 52), (x + s * 8, y + 7.4, z - 4), m["zinc"], 0, 1))
        k.box(9, 15, 6, "header", x, y + 8, z - 9)

    for x in (-76, -101):
        for h in (24, 184):
            edge(x, h + 6)
            pad(x, h + 46)
            edge(x, h + 104)
    for h in (30, 108, 182, 258):
        edge(121, h, 24)
    pad(121, 64)
    pad(121, 216)
    for x, h, w in ((20, 178, 46), (20, 112, 46)):  # white power sockets
        k.box(w, 13, 13, "white", x, y + 7, h)
        for i in range(8):
            for j in range(2):
                k.box(3.4, 0.2, 3.4, "black", x + (i - 3.5) * 5.4, y + 13.6, h + 2 + j * 5.4)
    for x, h in ((90, 188), (102, 178), (-44, 188), (-34, 176)):  # studs that carry the drive bay's current
        k.at(x, y + 0.9, h, rx=-90)
        k.tube([(7, 0), (7, 4)], "alloy", n=6)
        k.tube([(5, 4), (5, 6), (2, 6), (2, 30), (1.4, 31)], "alloy", n=16)
    k.at()


def bay_fan(m, arts):
    """120 mm fan in its black hood at the end of the drive bay."""
    b = m["bay"]
    out = []
    zc = 283.0
    hood = geo.box("hood", (118, 26, 166), (3, BAY_END + 18, 212), b, 1, 1)
    geo.cut(hood, [geo.box("s", (113, 40, 150), (3, BAY_END + 14, 220), None, 0)], b)
    out.append(hood)
    plate = geo.box("hood", (118, 2, 166), (3, BAY_END + 32, 212), b, 0, 1)
    geo.cut(plate, [geo.cylinder("s", 57, BAY_END + 20, BAY_END + 44, "y", None, (3, zc), 44)], b)
    out.append(plate)
    k = ib.loose(arts)
    fan(out, k, b, 3, BAY_END + 45.6, zc, 119, 25)
    grille(k, 3, zc, BAY_END + 60, 56, 7, 0.9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(3 + sx * 52.5, BAY_END + 58, zc + sz * 52.5, rx=-90)
            k.tube([(5, 0), (5, 2.4), (2, 3.6)], "header", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


def sled(m, arts, i):
    """Black sled with a 9 GB disk, its row of copper springs and the handle across the front."""
    b = m["bay"]
    z = SLOT_Z[i]
    y0 = SHEET + 10
    out = []
    box = _sheet(out, b)
    for s in (-1, 1):
        box((5, 146, 22), (s * 53.6, y0 + 88, z + 1), 0.6)
    box((112, 11, 26), (0, y0 + 11, z), 1)
    n = 9
    arc = [(x, y0 + 5 - 7 * (1 - (x / 50) ** 2)) for x in (-50 + 100 * i / n for i in range(n + 1))]
    out.append(geo.prism("grip", [*arc, (50, y0 + 6), (-50, y0 + 6)], "z", z + 3, z + 23, b))
    out.append(geo.box("handle", (114, 5, 9), (0, y0 - 10, z + 8), b, 1, 2))
    for s in (-1, 1):
        out.append(geo.box("handle", (5, 20, 9), (s * 54.6, y0 - 2, z + 8), b, 1, 2))
    disk = geo.box("disk", (101.6, 146, 20), (0, y0 + 92, z + 2), m["alu"], 1, 2)
    lid = geo.box("disk", (99, 142, 3.4), (0, y0 + 92, z + 22), m["alu"], 1.4, 2)
    k = ib.loose(arts)
    top = z + 25.4
    k.at(0, y0 + 66, top)
    k.tube([(43, 0), (43, 0.4), (42, 0.5)], "ribbongrey", n=44)
    k.tube([(8, 0.5), (8, 1.1), (7, 1.3)], "silver", n=22)
    k.at()
    picture(k, "disk", (29, y0 + 164, top), (-58, 0, 0), (0, -50, 0), 0.06)
    for i in range(10):
        k.box(7.6, 12, 1.4, "copper", (i - 4.5) * 9.4, y0 + 11, z + 26)
    for sx in (-46, 0, 46):
        for sy in (24, 160):
            ib.screw(k, sx, y0 + sy, top - 0.4, 2.6, 0.9)
    k.box(96, 142, 0.8, "green", 0, y0 + 92, z + 1.2, floor=True)
    k.box(58, 7, 5, "header", 1, y0 + 163, z + 4)
    return [*out, disk, lid, k.make("bits", m["print"])]


# --- power supply ---------------------------------------------------------------------


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = PSU
    cx, w, h = (x0 + x1) / 2, x1 - x0, z1 - z0
    z = m["zinc"]
    out = [geo.box("supply", (w, 214, h), (cx, y0 + 107, z0), z, 0.8, 1)]
    head = geo.box("supply", (w, y1 - y0 - 216, h), (cx, (y0 + 216 + y1) / 2, z0), z, 0.8, 1)
    fz = z0 + 62
    geo.cut(head, [geo.cylinder("s", 55, y1 - 30, y1 + 4, "y", None, (cx, fz), 44)], z)
    out.append(head)
    k = ib.loose(arts)
    k.at(cx, y1 - 29, fz, rx=-90)
    k.tube([(54.6, 0), (54.6, 0.4)], "black", n=40)
    k.tube([(20, 0.4), (20, 21), (19, 22)], "fanhub", n=26)
    for i in range(7):
        k.at(cx, y1 - 16, fz)
        k.m = k.m @ geo.Matrix.Rotation(i * 0.8976, 4, "Y") @ geo.Matrix.Rotation(0.7, 4, "Z")
        k.box(26, 1.6, 34, "fan", 0, 0, 19, floor=True, taper=-6)
    k.at()
    picture(k, "caution", (cx + 40, y0 + 206, z1), (-82, 0, 0), (0, -54, 0), 0.06)
    for s, x in ((1, x1), (-1, x0)):
        for i in range(6):
            for q in (z0 + 4, z1 - 32):
                y = y0 + 12 + i * 33
                o, u = ((x, y, q), (0, 32, 0)) if s > 0 else ((x, y + 32, q), (0, -32, 0))
                picture(k, "perf", o, u, (0, 0, 28), 0.05)
        for i in range(24):
            k.box(0.8, 5, 4.4, "copper", x + s * 0.4, y0 + 210, z0 + 8 + i * 5, floor=True)
    picture(k, "rating", (x1, y0 + 60, z0 + 40), (0, 84, 0), (0, 0, 56), 0.06)
    for i in range(20):
        k.box(5, 5, 0.8, "copper", x0 + 8 + i * 5.4, y0 + 212, z1)
    # plugs for the frontplane
    k.box(46, 14, 14, "white", 20, y0 - 7, z0 + 94)
    for x in (-34, -20, -6):
        k.box(10, 16, 18, "header", x, y0 - 8, z0 + 92)
    for i in range(3):
        picture(k, "perf", (x0 + 12 + i * 34, y0, z0 + 20), (32, 0, 0), (0, 0, 28), 0.05)
        picture(k, "perf", (x0 + 12 + i * 34, y0, z0 + 52), (32, 0, 0), (0, 0, 28), 0.05)
    for x in (x0 + 8, x1 - 8):
        for y in (y0 + 14, y0 + 200):
            ib.screw(k, x, y, z1, 3, 1)
    return [*out, k.make("bits", m["print"])]


def chassis(m, arts):
    """Steel case: open at the front, where the frontplane goes in, and at the rear for the modules."""
    z = m["zinc"]
    out = []
    sheet = _sheet(out, z)
    a, b, c, d = WALLS
    y0, y1 = SHEET + 3, 328.0
    cy, dy = (y0 + y1) / 2, y1 - y0
    for x in (a + 0.8, d - 0.8):
        sheet((1.2, dy, Z1 - Z0), (x, cy, Z0))
    cx, w = (a + d) / 2, a - d + 2.8
    sheet((w, dy, 1.2), (cx, cy, Z0 - 1.6))
    sheet((w, dy + 4, 1.2), (cx, cy + 2, Z1 + 1))
    for x in (b + 0.8, c - 0.8):
        side = geo.box("sheet", (1.2, dy, Z1 - Z0), (x, cy, Z0), z, 0)
        geo.cut(
            side,
            [
                geo.box("s", (6, 24, 60), (x, y0 + 8, 90), None, 0),
                geo.box("s", (6, 60, 34), (x, y1 - 60, 344), None, 0),
            ],
            z,
        )
        out.append(side)
    sheet((b - c, 214, 1.2), ((b + c) / 2, y1 - 107, 155))
    sheet((b - c, 60, 1.2), ((b + c) / 2, y1 - 30, 207))
    sheet((b - c, 1.2, 50), ((b + c) / 2, y1 - 62, 156))
    k = ib.loose(arts)
    for x0 in (d + 1, b + 2):  # slotted guides for the modules
        for i in range(20):
            k.box(5, 5, 0.6, "silver", x0 + 8, y0 + 14 + i * 11.4, Z0 - 0.4)
    for x in (b + 5, c - 5):
        sheet((9, 1, Z1 - Z0), (x, y0 + 0.8, Z0))
    for x, h in ((b + 5, 372), (b + 5, 214), (b + 5, 30), (c - 5, 372), (c - 5, 214)):
        k.at()
        k.box(8.6, 1, 15, "copperframe", x, y0 - 0.4, h)
        k.at(x, y0 - 0.9, h + 7, rx=90)
        k.tube([(2.4, 0), (2.4, 0.2)], "black", n=12)
    k.at()
    for i in range(5):  # air slots in the top, over the XIO boards
        picture(k, "perf", (d + 4, y0 + 20 + i * 42, Z1 + 2.2), (32, 0, 0), (0, 28, 0), 0.05)
    return [*out, k.make("bits", m["print"])]
