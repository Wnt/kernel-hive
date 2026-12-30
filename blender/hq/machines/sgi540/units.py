"""What stands round the boards of the Silicon Graphics 540: power supply, drives and disks, fans, cables, steel case.
Frame of `sgi540_layout`."""

import math

import geo
from machines.indy import boards as ib

from machines.sgi540 import layout as lay
from machines.fuel.units import _smooth, fan
from machines.o2.boards import picture

OPEN, FRONT = lay.OPEN, 473.0  # plane of the open side; front wall of the lower case
UPPER = 421.0  # front wall beside the drives
CORNER = [(588, 1.8), (606, 10), (619, 22), (629, 36), (634, 48), (634, OPEN)]  # y, z of the roof
STEP = 430.0  # the sheets end here beside the drives: the black frame of the front stands before them


def _sheet(name, a, b, c, d, z0, z1, mat, r=0.0):
    """Box from x a..b, y c..d, z z0..z1."""
    return geo.box(name, (b - a, d - c, z1 - z0), ((a + b) / 2, (c + d) / 2, z0), mat, r, 1)


def _ring(name, outer, holes, z0, z1, mat, rnd=3):
    if len(outer) == 4:
        a, b, c, d = outer
        outer = [(a, c), (b, c), (b, d), (a, d)]
    ob = geo.prism(name, outer, "z", z0, z1, mat)
    cut = []
    for q in holes:
        if isinstance(q, list):
            cut.append(geo.prism("s", q, "z", z0 - 4, z1 + 4, None))
        else:
            e, f, g, h = q
            cut.append(
                geo.prism("s", geo.rrect(f - e, h - g, rnd, 3, (e + f) / 2, (g + h) / 2), "z", z0 - 4, z1 + 4, None)
            )
    geo.cut(ob, cut, mat)
    return ob


# --- power supply ---------------------------------------------------------------------


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.SUPPLY
    p = m["pale"]
    body = _sheet("supply", x0, x1, y0, y1, z0, z1, p, 0.8)
    pts = [
        (x0 - 9, y0 + 25),
        (x0 + 131, y0 + 25),
        (x0 + 142, y0 + 36),
        (x0 + 142, y1 - 18),
        (x0 + 131, y1 - 8),
        (x0 - 9, y1 - 8),
    ]
    geo.cut(body, [geo.prism("s", pts, "z", z1 - 0.8, z1 + 4, None)], p)  # shallow field for the label
    k = ib.loose(arts)
    picture(k, "label", (68, y0 + 30, z1 - 0.8), (66, 0, 0), (0, 134, 0), 0.05)
    picture(k, "caution", (46, y0 + 30, z1 - 0.8), (22, 0, 0), (0, 66, 0), 0.05)
    k.at(54, y0 + 111, z1 - 0.75)
    k.tube([(5, 0), (5, 0.05)], "yellow", n=20)
    k.at()
    for i in range(3):  # holes in the side that faces the drives, and in the foot
        picture(k, "perf", (x1, y0 + 80 + i * 36, z1 - 10), (0, 0, -40), (0, 35, 0), 0.05)
        picture(k, "perf", (x1, y0 + 80 + i * 36, z1 - 50), (0, 0, -40), (0, 35, 0), 0.05)
    for y in (y0 + 3, y0 + 91):  # pale cable clips on the front edge
        k.box(11, 26, 2.4, "bone", x1 - 6, y + 13, z1)
        k.box(2, 26, 5, "bone", x1 - 9, y + 13, z1 + 2.4)
        k.box(2, 26, 3, "bone", x1 - 3, y + 13, z1 + 2.4)
    for x in (x0 + 8, x1 - 8):
        for y in (y0 + 7, y1 - 4):
            ib.screw(k, x, y, z1, 2.6, 0.9)
    k.at(x1, 505, 120, ry=90)
    k.tube([(13, 0), (13, 1.8), (11.4, 1.8), (11.4, 0.4)], "black", n=22)
    k.at()
    return [body, k.make("bits", m["print"])]


COLS = (
    "red",
    "kwire",
    "yellow",
    "red",
    "kwire",
    "wire_o",
    "yellow",
    "kwire",
    "red",
    "wire_o",
    "kwire",
    "red",
    "yellow",
    "kwire",
    "wire_o",
    "red",
    "kwire",
    "red",
    "wire_o",
    "kwire",
    "wviolet",
    "kwire",
    "yellow",
    "wire_o",
)


def power_leads(k):
    """Two bundles from the supply to the board, and the lead with the drives' plugs."""
    x1 = lay.SUPPLY[1]
    for n, (tx, ty) in enumerate(lay.POWER):
        k.box(54, 11.4, 13, "bone", tx, ty, lay.Z + 9.4)
        for i, c in enumerate(COLS):
            a = i * 2.4 + n
            s, t = math.cos(a) * (1.6 + i * 0.27), math.sin(a) * (1.6 + i * 0.27)
            px = tx + (i // 2 - 5.5) * 4.2
            py = ty + (2.2 if i % 2 else -2.2)
            way = [
                (x1 + 3, 505 + s, 120 + t),
                (x1 + 16, 503 + s, 121 + t),
                (x1 + 32 + s, 494 + t - n * 8, 112 + s),
                (tx + 8 + s * 1.4, ty + 12 + s, 78 + t * 1.6),
                (px, py, 44),
                (px, py, lay.Z + 22),
            ]
            k.wire(_smooth(way, 3), 1.05, c, 5)
    k.at(x1 + 32, 494, 112, ry=60)
    k.tube([(11.4, -2), (11.4, 2)], "bone", n=16)
    k.at()
    for i, c in enumerate(("yellow", "kwire", "kwire", "red")):
        end = [(262, 531 + i * 5, 118), (254, 531 + i * 5, 118)]
        way = [
            (x1 + 3, 509 + i, 126),
            (x1 + 20, 512 + i * 2, 146),
            (222, 524 + i * 3, 150),
            (244, 530 + i * 4, 134),
            end[1],
        ]
        k.wire(_smooth(way, 4), 1.05, c, 5)
        way = [
            (x1 + 3, 511 + i, 130),
            (x1 + 24, 520 + i, 150),
            (232, 560 + i * 2, 146),
            (266, 601 + i * 0.6, 126),
            (277, 604, 117.5 + i * 2.7),
        ]
        k.wire(_smooth(way, 4), 1.0, c, 5)
    k.box(9, 23, 11, "bone", 257, 538.5, 112.5, floor=True)
    k.box(7, 6, 13, "bone", 280, 604, 115.5, floor=True)


def _ribbon(k, name, mid, wide, t=0.4, s0=0.0, s1=1.0):
    """Flat cable along `mid`, half as wide as `wide` to each side."""
    a, b = _smooth(mid, 5), _smooth(wide, 5)
    u0, v0, u1, v1 = k.rects[name][0]
    n = len(a) - 1
    for i in range(n):
        s, e = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        pts = [a[i] - b[i], a[i] + b[i], a[i + 1] + b[i + 1], a[i + 1] - b[i + 1]]
        uv = [(u0, s), (u1, s), (u1, e), (u0, e)]
        away = (pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized() * t
        for flip in (0, 1):
            q = k._add([r - away if flip else r + away for r in pts])
            idx = [q, q + 1, q + 2, q + 3]
            k.poly(idx[::-1] if flip else idx, uv[::-1] if flip else uv)


def cables(m, arts):
    """The power leads, the IDE cable from the CD-ROM drive over the corner of the supply down to the board, and the cable of the diskette drive."""
    k = ib.loose(arts)
    power_leads(k)
    ix, iy = lay.IDE
    z = lay.SUPPLY[5] + 9
    k.box(54, 8, 13, "header", ix, iy, lay.Z + 9.4)
    k.box(9, 8, 54, "header", 258, 543, 28, floor=True)
    h = 25.0
    mid = [
        (252, 543, 60),
        (244, 542, 72),
        (226, 536, 130),
        (206, 520, 186),
        (170, 492, z + 4),
        (134, 462, z + 3),
        (118, 430, z + 2),
        (118, 396, z),
        (131, 334, 176),
        (141, 282, 112),
        (ix + 1, 244, 62),
        (ix, iy + 2, 36),
        (ix, iy, 23),
    ]
    wide = [
        (0, 0, -h),
        (0, 4, -h + 1),
        (8, 16, -h * 0.6),
        (12, 21, -6),
        (12, 22, 0),
        (17, 18, 0),
        (24, 6, 0),
        (h, 0, 0),
        (h, -1, 0),
        (h, 0, 0),
        (h, 0, 0),
        (h, 0, 0),
        (h, 0, 0),
    ]
    _ribbon(k, "ribbon", mid, [(-a, -b, -c) for a, b, c in wide])
    fx, fy = lay.FDD
    h = 21.5
    k.box(46, 8, 13, "header", fx, fy, lay.Z + 9.4)
    k.box(7, 7, 48, "header", 280, 604, 59, floor=True)
    mid = [
        (276.4, 604, 83),
        (267, 603, 84),
        (240, 600, 100),
        (212, 590, 118),
        (200, 560, 104),
        (fx - 4, 530, 72),
        (fx, 500, 48),
        (fx, fy, 34),
        (fx, fy, 23),
    ]
    wide = [
        (0, 0, h),
        (0, 2, h),
        (-9, 4, 19),
        (-17, 3, 12),
        (-21, 0, 4),
        (-h, 0, 0),
        (-h, 0, 0),
        (-h, 0, 0),
        (-h, 0, 0),
    ]
    _ribbon(k, "ribbon34", mid, wide)
    return [k.make("bits", m["print"])]


# --- drives ----------------------------------------------------------------------------------


def cd_drive(m, arts):
    """Body of the CD-ROM drive behind its front; its rear with ribbon, power and sound sockets."""
    x0, x1, y0, y1, z0, z1 = 263, 429.6, 518.4, 558.4, 20.4, 166.4
    out = [_sheet("drive", x0, x1, y0, y1, z0, z1, m["pale"], 0.8)]
    k = ib.loose(arts)
    k.box(0.4, 34, 140, "tin", x0 - 0.2, (y0 + y1) / 2, z0 + 3, floor=True)
    k.box(0.4, 9, 56, "black", x0 - 0.6, 543, 27, floor=True)
    k.box(0.4, 10, 22, "black", x0 - 0.6, 539, 111, floor=True)
    for x in (300, 372):
        for y in (524, 531):
            k.at(x, y, z1)
            k.tube([(1.6, 0), (1.6, 0.05)], "black", n=8)
    k.at()
    for s in (y0 + 14,):  # sled that carries it
        k.box(136, 9, 0.8, "clamp", 356, s, z1)
        k.box(136, 9, 0.8, "clamp", 356, s, z0 - 0.8, floor=True)
    return [*out, k.make("bits", m["print"])]


def floppy_drive(m, arts):
    x0, x1, y0, y1, z0, z1 = 292, 428.6, 599.2, 622.8, 57, 154
    out = [_sheet("drive", x0, x1, y0, y1, z0, z1, m["pale"], 0.6)]
    k = ib.loose(arts)
    k.box(0.4, 20, 96, "pcb", x0 - 0.2, (y0 + y1) / 2, z0 + 3, floor=True)
    k.box(8, 7, 46, "header", x0 - 4.1, 604, 60, floor=True)
    k.box(8, 6, 14, "bone", x0 - 4.1, 604, 115, floor=True)
    return [*out, k.make("bits", m["print"])]


def hard_disk(m, arts, i):
    """3.5 inch disk with the single 80 way connector, on the bracket that two screws hold to the case."""
    y = lay.DISKS[i]
    x0, x1 = lay.DISK_X
    cx = (x0 + x1) / 2
    z0, z1 = 40.0, 187.0
    out = [geo.box("disk", (x1 - x0, 19.4, z1 - z0), (cx, y + 10.4, z0), m["bay"], 1.0, 2)]
    out.append(geo.box("disk", (x1 - x0 - 5, 5, z1 - z0 - 6), (cx, y + 22, z0 + 3), m["alu"], 1.4, 2))
    g = m["galv"]
    out.append(_sheet("bracket", 339, 463, y + 27.4, y + 28.6, 74, OPEN + 1.4, g))
    geo.cut(out[-1], [geo.cylinder("s", 11, y + 20, y + 36, "y", None, (cx + s * 32, 140), 20) for s in (-1, 0, 1)], g)
    out.append(_sheet("bracket", 339, 463, y + 27.4, y + 38.4, OPEN + 0.4, OPEN + 1.6, g))
    for x in (347.8, 454.6):
        out.append(_sheet("bracket", x, x + 1.2, y + 2, y + 27.4, 74, OPEN - 1, g))
    k = ib.loose(arts)
    k.quad(
        [(cx - 42, y + 24.53, 170), (cx + 42, y + 24.53, 170), (cx + 42, y + 24.53, 114), (cx - 42, y + 24.53, 114)],
        "disk",
    )
    k.box(x1 - x0 - 4, 0.8, 130, "pcb", cx, y + 0.2, 46, floor=True)
    for j in range(5):
        k.box(12, 0.8, 12, "chip", x0 + 16 + j * 17, y - 0.5, 70 + (j * 29) % 74, floor=True)
    k.box(56, 8, 8, "header", 402, y + 8, z0 - 8, floor=True)
    k.box(50, 3, 0.05, "gold", 402, y + 8, z0 - 8.05, floor=True)
    for x in (342.6, 459.4):
        ib.screw(k, x, y + 33, OPEN + 1.6, 3.2, 1.8)
    for x in (cx - 34, cx + 34):
        k.box(9, 6, 0.05, "black", x, y + 15, z1 + 0.02)
    return [*out, k.make("bits", m["print"])]


# --- fans ------------------------------------------------------------------------------------


def front_fans(m, arts):
    """Two 120 mm fans in one black holder: they push the air of the room over the processors."""
    out, k = [], ib.loose(arts)
    b = m["bay"]
    for y in lay.GRILLES:
        fan(out, k, b, (450, y, 112), 116, 34, 7)
        k.at(432.9, y, 112, ry=-90)
        k.tube([(22, 0), (22, 0.6)], "fanhub", n=26)
        k.at()
        for i in range(4):  # spokes that hold the motor
            a = math.radians(i * 90 + 45)
            c, s = math.cos(a), math.sin(a)
            k.wire([(433.6, y + c * 20, 112 + s * 20), (433.6, y + c * 57, 112 + s * 57)], 1.7, "fanhub", 5)
        x = 431
        k.wire(
            _smooth([(x + 6, y - 30, 158), (x, y - 36, 170), (x + 2, y - 50, 172), (x + 12, y - 58.6, 160)], 4),
            0.9,
            "red",
            5,
        )
        k.wire(
            _smooth([(x + 8, y - 28, 158), (x + 3, y - 37, 172), (x + 5, y - 51, 174), (x + 14, y - 58.6, 160)], 4),
            0.9,
            "kwire",
            5,
        )
    y0, y1 = lay.GRILLES[1] - 59, lay.GRILLES[0] + 59
    for z in (52, 170.6):
        out.append(_sheet("holder", 440, 467, y0, y1, z, z + 1.6, b, 0.4))
    return [*out, k.make("bits", m["print"])]


def shelf_fan(m, arts):
    """120 mm fan lying on the shelf: it lifts the air of the PCI cards and the disks."""
    x, z = lay.FAN
    y = lay.SHELF + 1.6
    k = ib.loose(arts)
    b = m["bay"]
    body = geo.box("fan", (120, 37, 120), (x, y + 18.6, z - 60), b, 2.0, 2)
    geo.cut(body, [geo.cylinder("s", 57.4, y - 4, y + 44, "y", None, (x, z), 44)], b)
    out = [body]
    k.at(x, y + 18, z, rx=-90)
    base = k.m.copy()
    k.tube([(26, -15), (26, 13), (24, 15)], "fanhub", n=30)
    for i in range(7):
        k.m = (
            base
            @ geo.Matrix.Rotation(i * 2 * math.pi / 7, 4, "Z")
            @ geo.Matrix.Translation((40, 0, -9))
            @ geo.Matrix.Rotation(0.6, 4, "X")
        )
        k.box(30, 1.6, 24, "fan")
    k.at()
    for i in range(3):
        a = math.radians(i * 120 + 40)
        c, s = math.cos(a), math.sin(a)
        k.wire([(x + c * 24, y + 35.4, z + s * 24), (x + c * 59, y + 35.4, z + s * 59)], 2.0, "fanhub", 5)
    k.at(x, y + 33, z, rx=-90)
    k.tube([(25, 0), (25, 3.4), (24, 3.8)], "fanhub", n=30)
    k.at()
    k.quad(
        [
            (x - 19, y + 36.85, z + 19),
            (x + 19, y + 36.85, z + 19),
            (x + 19, y + 36.85, z - 19),
            (x - 19, y + 36.85, z - 19),
        ],
        "hub",
    )
    ox, oz = x + 58, z + 40
    for c, r in (("red", 0.0), ("kwire", 3.14)):  # twisted loop on the shelf, as in the photo
        way = [
            (ox, y + 30, oz),
            (ox + 10, y + 12, oz + 4),
            (ox + 34, y + 2.6, oz + 10),
            (ox + 58, y + 2.6, oz),
            (ox + 66, y + 2.6, oz - 14),
            (ox + 50, y + 2.6, oz - 26),
            (ox + 20, y + 2.6, oz - 22),
            (ox + 6, y + 6, oz - 16),
        ]
        pts = _smooth(way, 9)
        k.wire(
            [p + geo.Vector((0, 1.1 * math.cos(i * 1.1 + r), 1.1 * math.sin(i * 1.1 + r))) for i, p in enumerate(pts)],
            0.95,
            c,
            5,
        )
    return [*out, k.make("bits", m["print"])]


# --- case ---------------------------------------------------------------------------------------


def _outline():
    return [(0.4, 34), (FRONT, 34), (FRONT, 495), (STEP, 495), (STEP, 634), (0.4, 634)]


def _cross(name, x0, x1, low, mat):
    """Cross wall: its upper corner leans with the grey cover."""
    return geo.prism(name, [(low, 1.8), (low, OPEN), *CORNER[::-1]], "x", x0, x1, mat)


def _wall_rear(g):
    """Steel rear wall with openings for the sockets, the option boards and the cards (straight rear photo)."""
    ob = _cross("rearwall", 4.6, 5.8, 34, g)

    def hole(px0, pz0, px1, pz1):
        a, b = (px0 - 395) / 2.9 + lay.WALL, (px1 - 395) / 2.9 + lay.WALL
        return _sheet("s", -8, 12, 29.5 + (1960 - pz1) / 2.96, 29.5 + (1960 - pz0) / 2.96, a, b, None)

    holes = [
        hole(108, 758, 238, 1382),
        hole(305, 1285, 602, 1426),
        hole(122, 1493, 427, 1873),
        hole(232, 389, 320, 499),
    ]
    geo.cut(ob, holes, g)
    return ob


def chassis(m, arts):
    g = m["galv"]
    k = ib.loose(arts)
    out = [
        _wall_rear(g),
        geo.prism(
            "wall", [(0.4, 34), (FRONT, 34), (FRONT, 495), (STEP, 495), (STEP, 588), (0.4, 588)], "z", 0.6, 1.8, g
        ),
    ]
    lean = [*CORNER, *[(y - 1.2, z + 0.4) for y, z in CORNER[::-1]]]
    out.append(geo.prism("roofplate", lean, "x", 0.4, UPPER, g))
    out.append(_sheet("base", 0.4, FRONT, 34, 35.2, 1.8, OPEN, g))
    # front wall: deep behind the drives, further out below; a round comb before each fan
    lower = _sheet("front", FRONT - 1.2, FRONT, 34, 495, 1.8, OPEN, g)
    geo.cut(lower, [geo.cylinder("s", 54, FRONT - 9, FRONT + 9, "x", None, (y, 112), 40) for y in lay.GRILLES], g)
    out.append(lower)
    for y in lay.GRILLES:
        picture(k, "comb", (FRONT, y - 58, 54), (0, 0, 116), (0, 116, 0), 0.05)
        picture(k, "comb", (FRONT - 1.2, y - 58, 170), (0, 0, -116), (0, 116, 0), 0.05)
    out.append(_sheet("front", UPPER, FRONT, 494, 495.2, 1.8, OPEN, g))
    front = _cross("front", UPPER, UPPER + 1.2, 495, g)
    geo.cut(
        front,
        [
            _sheet("s", UPPER - 6, UPPER + 8, 516, 561, 17, 170, None),
            _sheet("s", UPPER - 6, UPPER + 8, 597, 625, 51, 160, None),
            _sheet("s", UPPER - 6, UPPER + 8, 567, 593, 55, 156, None),
        ],
        g,
    )
    out.append(front)
    # sheet round the open side: broad at the rear, open in front of the fans
    big = [
        (53, 209),
        (468, 209),
        (468, 491),
        (424, 491),
        (415.6, 499),
        (415.6, 611),
        (412, 614.5),
        (57, 614.5),
        (53, 610),
    ]
    out.append(_ring("side", _outline(), [big, (28, 335, 52, 190), (341, 461, 40, 190)], OPEN - 1.2, OPEN, g))
    # shelf between boards and cards, open over the board and under the fan
    shelf = _sheet("shelf", 1.6, FRONT - 1.4, lay.SHELF, lay.SHELF + 1.4, 34, OPEN - 1.2, g)
    fx, fz = lay.FAN
    geo.cut(shelf, [geo.cylinder("s", 55, lay.SHELF - 6, lay.SHELF + 8, "y", None, (fx, fz), 36)], g)
    out.append(shelf)
    out.append(_sheet("lip", 40, FRONT - 1.4, 191, 208.6, OPEN, OPEN + 1.2, g, 0.4))
    # frame of the disks: posts, rails with a hole for each screw
    for x in (337, 461):
        out.append(_sheet("post", x, x + 1.2, 35.2, 190, 70, OPEN - 1.2, g))
    for y in lay.DISKS:
        out.append(_sheet("rail", 338.2, 461, y + 39, y + 40.2, 74, OPEN - 1.2, g))
    out.append(_sheet("ledge", 24, 330, 54, 55.2, 1.8, 26, g))
    # cage of the drives
    a, b, c, d, z0, z1 = lay.CAGE
    holes = [
        (306, 332, 572, 590),
        (376, 402, 572, 590),
        (305, 334, 593, 606),
        (375, 402, 593, 606),
        (292, 326, 521, 543),
        (378, 404, 521, 543),
    ]
    out.append(_ring("cage", (a, b, c, d), holes, z1 - 1.2, z1, g, 2))
    out.append(_sheet("cage", a, b, c, c + 1.2, z0, z1, g))
    out.append(_sheet("cage", a, b, 561.4, 562.6, z0, z1, g))
    out.append(_sheet("cage", a, b, c, d, z0 - 1.2, z0, g))
    for y, h in ((583, 44), (532, 24)):  # pressed ribs
        out.append(geo.prism("rib", geo.rrect(13, h, 6, 4, 353, y + 4), "z", z1, z1 + 2.4, g, 1.0, 1))
    for x, y in (
        (63, 626),
        (232, 626),
        (408, 626),
        (408, 618),
        (20, 626),
        (470.6, 480),
        (470.6, 214),
        (30, 200),
        (344, 196),
    ):
        k.at(x, y, OPEN)
        k.tube([(2.1, 0), (2.1, 0.9), (1.3, 1.1)], "silver", n=12)
    k.at()
    for x in (110, 220, 330):  # spring strips under the roof
        k.box(46, 4, 0.8, "bright", x, 630.6, OPEN + 0.1)
        k.box(26, 3, 2.4, "bright", x, 630.6, OPEN + 0.8, taper=0.8)
    for x in (40, 225):
        ib.screw(k, x, 58.6, 26, 2.6, 1.2)
    for x, z in ((52, 120), (110, 160), (240, 150), (390, 120)):
        k.at(x, 35.2, z, rx=-90)
        k.tube([(6, 0), (6, 2), (5, 2.6)], "clamp", n=16)
    k.at()
    x = 34
    k.box(20, 40, 5, "bone", x, 336, OPEN)  # pale cable clip on the rear strip
    k.box(12, 26, 6, "bone", x, 336, OPEN + 5, taper=1)
    return [*out, k.make("bits", m["print"])]
