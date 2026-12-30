"""What stands round the modules of the SGI Octane: frontplane with the drive bay and its fan, disk sleds, power supply,
steel case. Machine frame: x from the middle, positive on the side of the system module; y from the front; z from the desk.
Photos show these at an angle only: sizes ESTIMATED to 5 mm from the case and from drives of known size.
"""

import geo
from machines.indy import boards as ib
from machines.octane import layout as lay
from machines.o2.boards import picture

SHEET = 80.0  # y of the front sheet
WALLS = (131.4, 61.2, -74.6, -131.4)  # case, system module | middle | XIO, case
Z0, Z1 = 32.0, 388.0
BAY = (-68.0, 56.0, 240.0, 385.0)  # opening for the drives
MID = (BAY[0] + BAY[1]) / 2
BAY_END = 262.0
PSU = (-71.4, 58.4, 112.0, 331.0, 10.0, 156.8)
SLOT_Z = (247.0, 294.0, 341.0)  # foot of each disk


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


# front sheet: rivets, sunk screws, holes with their radius, pressed marks (x, z), read off a straight film frame
RIVETS = [(-75.5, 379.5), (65, 378.5), (-124, 343.6), (123.7, 342.4), (64.6, 313.3), (-74.7, 298.6), (-124, 271.2), (123.5, 270.6), (-74.9, 249.9), (64.8, 249.4), (-53.7, 230.4),
          (-59.5, 161.1), (-5.6, 161.6), (48.2, 161.6), (-73.6, 147.5), (-123.7, 122.4), (123.2, 126.1), (71.5, 105.1), (-73.5, 80.3), (-123.6, 53.4), (123.4, 57.1)]  # fmt: skip
SUNK = [(-80.2, 347.9), (69.2, 346.7), (-77, 198.5), (66.6, 199.5), (-77.4, 53.4), (72.4, 55.5)]
HOLES = [(-117.3, 297.4, 3), (-85.8, 297.4, 3), (-117.2, 249.4, 3), (-85.9, 249.4, 3), (111.6, 296.4, 3), (111.7, 249.4, 3), (95.5, 268.9, 4.8), (95.9, 247.6, 1.3), (-27.6, 168.9, 3),
         (18.1, 169.4, 3), (-116.9, 127.9, 3), (-85.5, 128.2, 3), (111.7, 130.3, 3), (-116.8, 81.4, 3), (-85.6, 81.9, 3), (112.2, 84.6, 3)]  # fmt: skip
MARKS = [(-121.7, 351.7), (-92, 351.2), (79.9, 350.4), (-121.5, 205.2), (-65.2, 205.2), (55.8, 206.2), (121.8, 206.2)]


def frontplane(m, arts):
    """The whole front of the machine as one unit: sheet, board with the crossbar, drive bay, backplane."""
    z = m["zinc"]
    out = []
    sheet = _sheet(out, z)
    w = 131.0
    a, b, c, d = BAY
    outline = [
        (-w, 39.4),
        (w, 39.4),
        (w, 365.5),
        (117.6, 365.5),
        (117.6, 387.4),
        (-116.5, 387.4),
        (-116.5, 369.2),
        (-w, 369.2),
    ]
    front = geo.prism("front", outline, "y", SHEET - 0.6, SHEET + 0.6, z)
    cuts = [geo.box("s", (b - a, 8, d - c), (MID, SHEET, c), None, 0)]
    cuts += [geo.cylinder("s", r, SHEET - 4, SHEET + 4, "y", None, (x, h), 12) for x, h, r in HOLES]
    cuts += [geo.cylinder("s", 4.8, SHEET - 4, SHEET + 4, "y", None, q, 18) for q in SUNK]
    cuts.append(geo.box("s", (17.6, 8, 38), (111.5, SHEET, 312.6), None, 0))
    geo.cut(front, cuts, z)
    out.append(front)
    for x in (-w + 0.6, w - 0.6):
        sheet((1.2, 16, 325), (x, SHEET + 8, 39.4))
    # drive bay
    dy = BAY_END - SHEET
    cy = SHEET + dy / 2
    _sheet(out, m["floor"])((b - a, dy, 1.2), (MID, cy, c - 1.2))
    sheet((b - a, dy, 1.2), (MID, cy, d))
    for x in (a - 0.6, b + 0.6):
        side = geo.box("bay", (1.2, dy, d - c), (x, cy, c), z, 0)
        holes = [geo.box("s", (6, 11, 8), (x, SHEET + 38 + 48 * i, h + 20), None, 0) for h in SLOT_Z for i in range(3)]
        geo.cut(side, holes, z)
        out.append(side)
    ring = geo.box("back", (b - a, 1.2, d - c), (MID, BAY_END, c), z, 0)
    geo.cut(ring, [geo.box("s", (109, 6, 127), (MID + 1, BAY_END, c + 3), None, 0)], z)
    out.append(ring)
    k = ib.loose(arts)
    k.box(113, 1.6, 131, "scsigreen", MID + 1, BAY_END + 1.6, c + 1)
    picture(k, "backplane", (MID - 55.5, BAY_END + 0.8, c + 1), (113, 0, 0), (0, 0, 131), 0.05)
    for h in SLOT_Z:
        k.box(58, 10, 5, "header", MID, BAY_END - 3, h + 1)
        k.box(52, 0.2, 1.4, "black", MID, BAY_END - 8.1, h + 2.8)
        for s in (-1, 1):
            k.box(5, 13, 8, "header", MID + s * 31.5, BAY_END - 4, h - 0.6)
            k.box(
                4.6, 120, 17, "header", MID + s * 59.5, SHEET + 92, h + 10
            )  # rails, with a bright spring at the mouth
            k.box(4.4, 16, 12.4, "silver", MID + s * 59.6, SHEET + 26, h + 12)
            k.at(MID + s * 61.6, SHEET + 10, h + 16, ry=-90 * s)
            k.tube([(2.6, 0), (2.6, 9), (2, 9.8)], "silver", n=12)
            k.at()
    y = SHEET - 0.6
    k.at()
    # speaker in its box: plate with a lip, dome with a round field of holes
    out.append(geo.box("speaker", (131.6, 2, 114), (0, y - 1, 40.6), z, 0.6, 1))
    out.append(geo.box("speaker", (131.6, 6, 1.4), (0, y - 3, 153.2), z, 0, 1))
    out.append(geo.box("speaker", (84.8, 17, 79.6), (0, y - 9.5, 67.9), z, 6, 3))
    for i in range(13):
        for j in range(12):
            u, v = (i - 6) * 4.75, (j - 5.5) * 4.85
            if abs(u) + abs(v) < 42:
                k.at(3.5 + u, y - 18.05, 104.9 + v, rx=90)
                k.tube([(1.5, 0), (1.5, 0.1)], "black", n=8)
    k.at()
    # holder of the lamp behind the light bar: a white tray, bellied downwards
    tray = [(-45, 233), (-45, 229), (-32, 221.6), (-22, 218), (40, 218), (52, 222), (58, 229), (59, 233)]
    out.append(geo.prism("lamp_tray", tray, "y", y - 11, y - 1, m["lamp"], 1, 1))
    k.box(88, 0.2, 5, "ribbongrey", 7, y - 11.1, 225.4)
    for x in (-13, 5):
        k.box(3, 0.3, 4, "copper", x, y - 11.2, 225.8)
    # plug for testing, lamps beside it, labels, pressed handles
    k.box(12, 1, 30, "tin", 82.4, y - 0.5, 48.3)
    k.box(8, 5, 25, "tin", 82.4, y - 2.5, 50.8)
    k.box(6.6, 0.2, 23.4, "black", 82.4, y - 5.1, 51.6)
    for i in range(8):
        for s in (-1, 1):
            k.box(0.9, 0.2, 0.9, "gold", 82.4 + s * 1.5, y - 5.3, 53 + i * 2.8)
    for x, n, h in ((94.2, 4, 58.4), (99.8, 3, 55.2)):
        for i in range(n):
            k.at(x, y - 0.02, h - i * 3.5, rx=90)
            k.tube([(1.2, 0), (1.2, 0.05)], "leafgreen", n=10)
    k.at()
    picture(k, "front_label", (60.8, y, 157.2), (65, 0, 0), (0, 0, 30.4), 0.08)
    k.box(10.6, 0.1, 7.2, "leafgreen", 114.3, y - 0.05, 145.5)
    for x, h, wide, tall in ((-101.6, 312.6, 11, 18.2), (-33.2, 178, 19.4, 10.4), (-101.4, 52, 9.4, 20.4)):
        out.append(geo.box("press", (wide, 9, tall), (x, y - 3.4, h), z, 3.4, 2))
    for s in (-1, 1):
        out.append(
            geo.prism(
                "hook",
                [(y, 275.7), (y - 13, 279), (y - 13, 312), (y, 312)],
                "x",
                -101.5 + s * 5 - 0.6,
                -101.5 + s * 5 + 0.6,
                z,
            )
        )
    out.append(geo.box("hook", (11.2, 1.2, 33), (-101.5, y - 12.6, 279), z, 0, 1))
    k.at(94.7, y, 301.2, rx=90)
    k.tube([(9, 0), (8.2, 1), (6, 0.6), (4, 1.6), (4, 3), (2.6, 3)], "silver", n=24)
    k.tube([(2.6, 1.4), (0, 1.4)], "black", n=12)
    # flap pressed inwards; dark behind it and behind every hole, as on the frame
    out.append(
        geo.prism(
            "flap",
            [(102.7, SHEET - 0.6), (103.3, SHEET - 0.6), (118, SHEET + 4.6), (117.4, SHEET + 5)],
            "z",
            313,
            350.4,
            z,
        )
    )
    k.at()
    k.box(19.6, 0.2, 40, "black", 111.5, SHEET + 5.6, 311.6)
    for x, h, r in HOLES:
        k.at(x, SHEET + 3, h, rx=90)
        k.tube([(r + 1.6, 0), (0, 0.01)], "black", n=12)
    k.at()
    for q in RIVETS:
        k.at(q[0], y, q[1], rx=90)
        k.tube([(3, 0), (2.7, 0.9), (1.3, 0.9), (1.3, 0.2)], "silver", n=12)
        k.tube([(1.3, 0.3), (0, 0.3)], "black", n=8)
    for q in MARKS:
        k.at(q[0], y, q[1], rx=90)
        k.tube([(2.6, 0.03), (2.2, 0.12), (0, 0.12)], "tin", n=14)
    k.at()
    for x, h in SUNK:
        k.at()
        k.box(9.4, 0.4, 9.4, "black", x, y + 4, h - 4.7)
        k.at(x, y + 3.6, h, rx=90)
        k.tube([(3.8, 0), (3.8, 2), (3.2, 2.6), (0, 2.6)], "silver", n=16)
        k.at(x, y + 0.98, h, ry=35)
        k.box(4.2, 0.1, 0.9, "black", 0, 0, -0.45)
        k.box(0.9, 0.1, 4.2, "black", 0, 0, -2.1)
    k.at()
    _board(k, out, m)
    return [*out, k.make("bits", m["print"])]


def _board(k, out, m):
    """The board behind the sheet: below and beside the drive bay, with sockets for every module."""
    a, b, c, _ = BAY
    y = SHEET + 7
    fw, fh = lay.FRONT.size
    x0, foot = -123.0, 37.0
    z1 = foot + fh
    x1 = x0 + fw

    def piece(xa, xb, za, zb):
        k.box(xb - xa, 1.8, zb - za, "deep", (xa + xb) / 2, y, za)
        part = ((x1 - xb) / fw, (za - foot) / fh, (x1 - xa) / fw, (zb - foot) / fh)
        picture(k, "frontplane", (xb, y + 0.9, za), (xa - xb, 0, 0), (0, 0, zb - za), 0.05, part)

    piece(x0, x1, foot, c - 2)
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

    for x in (-90.4, -116):  # where the fingers and cams of the four XIO boards come
        for h in (40.6, 205.0):
            edge(x, h + 23)
            pad(x, h + 54)
            edge(x, h + 104.3)
    for x in lay.EDGE:
        edge(111, 360.6 - 8.7 - x[0] - 12, 24)
    for x in lay.CAMS:
        pad(109.7, 360.6 - 8.7 - x[0] - 22)
    for x, h, tall in ((39.8, 47, 58), (-55, 97, 42)):  # white sockets of the power supply
        k.box(13, 13, tall, "white", x, y + 7, h)
        n = round(tall / 4.4) - 1
        for i in range(n):
            for s in (-1, 1):
                k.box(3, 0.2, 3, "black", x + s * 2.6, y + 13.6, h + (i + 0.5) * tall / n - 1.5)
    for x, h in ((84, 188), (92, 176), (-46, 226), (-36, 214)):  # studs that carry the drive bay's current
        k.at(x, y + 0.9, h, rx=-90)
        k.tube([(7, 0), (7, 4)], "alloy", n=6)
        k.tube([(5, 4), (5, 6), (2, 6), (2, 30), (1.4, 31)], "alloy", n=16)
    k.at()


def bay_fan(m, arts):
    """120 mm fan in its black hood at the end of the drive bay."""
    b = m["bay"]
    out = []
    xc, zc = -7.0, 319.0  # behind the round opening of the rear frame
    hood = geo.box("hood", (118, 26, 142), (xc, BAY_END + 18, 242), b, 1, 1)
    geo.cut(hood, [geo.box("s", (113, 40, 128), (xc, BAY_END + 14, 249), None, 0)], b)
    out.append(hood)
    plate = geo.box("hood", (118, 2, 142), (xc, BAY_END + 32, 242), b, 0, 1)
    geo.cut(plate, [geo.cylinder("s", 57, BAY_END + 20, BAY_END + 44, "y", None, (xc, zc), 44)], b)
    out.append(plate)
    k = ib.loose(arts)
    fan(out, k, b, xc, BAY_END + 45.6, zc, 119, 25)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(xc + sx * 52.5, BAY_END + 58, zc + sz * 52.5, rx=-90)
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
    out += [disk, lid, k.make("bits", m["print"])]
    for o in out:
        geo.move(o, (MID, 0, 0))
    return out


# --- power supply ---------------------------------------------------------------------


def _hexes(x0, z0, nx, nz, p, r):
    """Honeycomb in a sheet: (x, z) of every hole, rows half a step apart."""
    return [(x0 + (i + 0.5 * (j % 2)) * p, z0 + j * p * 0.866) for j in range(nz) for i in range(nx - (j % 2))]


def supply(m, arts):
    """Long box behind the fan housing of the closed machine; its face towards the frontplane as in two straight film frames."""
    x0, x1, y0, y1, z0, z1 = PSU
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, z1 - z0
    z = m["zinc"]
    out = []
    sheet = _sheet(out, z)
    sheet((w, y1 - y0, 1.2), (cx, cy, z1 - 1.2))
    sheet((w, y1 - y0, 1.2), (cx, cy, z0))
    for x in (x0 + 0.6, x1 - 0.6):
        sheet((1.2, y1 - y0, h - 2.4), (x, cy, z0 + 1.2))
    face = geo.box("face", (w - 2.4, 1.2, h - 2.4), (cx, y0 + 1, z0 + 1.2), z, 0)
    cuts = [
        geo.box("s", (31.4, 8, 81.7), (41.5, y0, 37.2), None, 0),
        geo.box("s", (21.6, 8, 40), (46.6, y0, 116), None, 0),
        geo.box("s", (22.2, 8, 31), (-59.8, y0, 59), None, 0),
        geo.box("s", (31.8, 8, 68), (-55, y0, 88), None, 0),
        geo.box("s", (6.8, 8, 12.5), (-19.2, y0, 20.7), None, 0),
    ]
    holes = (
        (11.9, 23.7, 3.2),
        (-11.2, 23.7, 3.2),
        (21.6, 94.7, 3),
        (-33, 95.3, 3),
        (20.5, 146.8, 3),
        (-33.2, 146.8, 3),
    )
    cuts += [geo.cylinder("s", r, y0 - 4, y0 + 4, "y", None, (x, q), 14) for x, q, r in holes]
    cuts += [geo.cylinder("s", 3.3, y0 - 4, y0 + 4, "y", None, q, 6) for q in _hexes(-36, 56, 8, 3, 7.3, 3.3)]
    for group in (cuts[1:3], [cuts[0], *cuts[3:]]):  # neighbours touch: two rounds
        geo.cut(face, group, z)
    out.append(face)
    k = ib.loose(arts)
    k.box(w - 4, 0.6, h - 4, "black", cx, y0 + 34, z0 + 2)
    k.box(w - 4, 0.6, h - 4, "black", cx, y1 - 16, z0 + 2)
    for x, a, b, n in ((40.4, 49.5, 104, 13), (-54.4, 98.6, 138, 9)):  # plugs with their guide pins
        k.box(11, 26, b - a, "white", x, y0 + 7, a)
        for i in range(n):
            for s in (-1, 1):
                q = a + (i + 0.5) * (b - a) / n
                k.box(4.7, 3, 3.7, "white", x + s * 2.7, y0 - 7, q - 1.85)
                k.box(2.3, 0.2, 2.3, "black", x + s * 2.7, y0 - 8.6, q - 1.15)
        for q in (a - 7, b + 5):
            k.at(x, y0 + 4, q, rx=90)
            k.tube([(3, 0), (3, 9), (1.6, 13), (0, 13)], "white", n=12)
        k.at()
    for x, a in ((43, 116.4), (-61.6, 60.6)):  # thick contacts of the main voltages
        for i in range(2):
            k.box(12, 14, 12, "chip", x, y0 + 9, a + 1 + i * 13.4)
            k.at(x, y0 + 1.9, a + 7 + i * 13.4, rx=90)
            k.tube([(3.6, 0), (3.6, 0.2)], "black", n=14)
            k.tube([(1.6, 0.2), (1.6, 0.4)], "silver", n=8)
            k.at()
        k.box(1.6, 22, 28, "green", x - 9 if x > 0 else x + 9, y0 + 14, a)
    for s, x in ((1, x1), (-1, x0)):  # honeycomb over the lower half of both sides
        for u, q in _hexes(y0 + 12, z0 + 6, 25, 11, 6.9, 3):
            if q < z0 + 26 or u > y0 + 32:
                k.at(x, u, q, ry=90 * s)
                k.tube([(3, 0.03), (0, 0.03)], "black", n=6)
        for u, q in ((y0 + 24, z1 - 14), (y0 + 24, z0 + 38)):
            k.at(x, u, q, ry=90 * s)
            k.tube([(4.6, 0), (4.6, 0.5), (3.6, 0.9), (1.4, 0.9), (1.4, 0.3)], "silver", n=16)
        k.at()
        k.box(0.5, 1.2, h - 4, "black", x, y1 - 54, z0 + 2)
    k.box(w - 4, 1.2, 0.5, "black", cx, y1 - 54, z1 - 0.2)
    picture(k, "caution", (cx + 46, y0 + 150, z1), (-92, 0, 0), (0, -60, 0), 0.06)
    picture(k, "rating", (x0, y0 + 144, z1 - 62), (0, -84, 0), (0, 0, 56), 0.06)
    for q in ((x0 + 20, y0 + 14), (x1 - 40, y0 + 90), (cx, y0 + 190)):
        ib.screw(k, *q, z1, 3, 0.4)
    return [*out, k.make("bits", m["print"])]


def chassis(m, arts):
    """Steel case: open at the front, where the frontplane goes in, and at the rear for the modules."""
    z = m["zinc"]
    out = []
    sheet = _sheet(out, z)
    floor = _sheet(out, m["floor"])
    a, b, c, d = WALLS
    y0, y1 = SHEET + 19, 321.0
    cy, dy = (y0 + y1) / 2, y1 - y0
    for x in (a, d):
        sheet((1.0, dy, 366.5 - Z0), (x, cy, Z0))
    floor((a - b, dy, 1.0), ((a + b) / 2, cy, Z0 - 1))
    floor((c - d, dy, 1.0), ((c + d) / 2, cy, Z0 - 1))
    floor((b - c, dy, 1.0), ((b + c) / 2, cy, 8))  # the supply stands lower than the modules
    sheet((207, dy, 1.2), (0, cy, Z1 + 0.4))
    for x in (b, c):
        side = geo.box("sheet", (1.2, dy, Z1 - 8), (x, cy, 8), z, 0)
        geo.cut(
            side,
            [
                geo.box("s", (6, 24, 60), (x, y0 + 8, 110), None, 0),
                geo.box("s", (6, 60, 34), (x, y1 - 60, 344), None, 0),
            ],
            z,
        )
        out.append(side)
    floor((b - c, 196, 1.2), ((b + c) / 2, y1 - 116, 160.4))
    floor((b - c, 50, 1.2), ((b + c) / 2, y1 - 25, 236))
    k = ib.loose(arts)
    for x in ((c + d) / 2, (a + b) / 2):  # slotted guides for the modules
        for i in range(18):
            k.box(5, 5, 0.6, "silver", x, y0 + 14 + i * 11.4, Z0 - 0.3)
    for x, s in ((b, -1), (c, 1)):
        sheet((9, 1, 150), (x + s * 5, y0 + 0.8, 8))
    for x in (b - 5, c + 5):
        for h in (24, 140):
            k.box(8.6, 1, 15, "copperframe", x, y0 - 0.4, h)
            k.at(x, y0 - 0.9, h + 7, rx=90)
            k.tube([(2.4, 0), (2.4, 0.2)], "black", n=12)
            k.at()
    return [*out, k.make("bits", m["print"])]
