"""What is inside the Alto display: frame, bulb, deflection coil, high voltage parts, board, supply. Case frame, see
alto_display.py; every function draws into a bits.Kit. Sources: alto.sources.md, "Inside the display"."""

import math
import random

import geo
from inside import cable
from machines import alto_display as ad
from machines.alto_display_art import BOARD
from machines.ks10_racks_cards import bar, facing, rod

X = 104.0  # outer half width of the frame
REAR = 322.0  # rear face of its posts
SLOPE = math.tan(math.radians(ad.TILT))  # the bottom plate lies level, the case leans back


def floor(y):
    """Upper face of the bottom plate at depth y."""
    return -172 + SLOPE * (y - 45)


def strip(k, a, b, x0, x1, t, col):
    """Flat bar between two points (y, z) of its upper face, from x0 to x1, t thick."""
    d = geo.Vector((0, b[0] - a[0], b[1] - a[1])).normalized()
    n = geo.Vector((0, -d.z, d.y)) * t
    k.at()
    p = [geo.Vector((x, y, z)) - off for off in (geo.Vector(), n) for x, (y, z) in ((x0, a), (x1, a), (x1, b), (x0, b))]
    i = k._add(p)
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        k.poly([i + j for j in q], col)


def plate(k, pts, x0, x1, col):
    """Sheet parallel to the sides: outline (y, z), counter-clockwise seen from +x."""
    k.at()
    n = len(pts)
    a, b = k._add([(x0, y, z) for y, z in pts]), k._add([(x1, y, z) for y, z in pts])
    k.poly([b + i for i in range(n)], col)
    k.poly([a + i for i in reversed(range(n))], col)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i], col)


# --- frame -------------------------------------------------------------------------


def bottom(m):
    """Bottom plate with its holes, an object of its own: laid level under the leaning case."""
    ob = geo.box("frameplate", (2 * X, REAR - 50, 2), (0, (REAR + 50) / 2, -2), m["black"], 0)
    holes = [((0, 95), 42), ((-34, 158), 11), ((-34, 186), 11), ((36, 170), 17), ((0, 262), 34)]
    geo.cut(ob, [geo.cylinder("s", r, -6, 6, "z", None, at, 32) for at, r in holes], m["black"])
    geo.move(ob, (0, -45, 0))
    return geo.move(ob, (0, 45, -172), rot=(ad.TILT, 0, 0))


def frame(k):
    """Two straps from the front moulding back and down, posts, side sheets, heat sink, cables along the edge."""
    f, e = "frame", "frameedge"
    for s in (-1, 1):
        a, b = sorted((s * (X - 26), s * X))
        strip(k, (76, 168), (REAR - 3, 99), a, b, 3, f)
        bar(k, a, b, REAR - 3, REAR, floor(REAR), 99, f)
        for z in (88, 40, 8, floor(REAR) + 12):
            rod(k, 3.6, "y", REAR, REAR + 2.4, s * (X - 9), z, "tin", 10)
        for y in (130, 190, 262):
            z = 168 - (y - 76) * 69 / 243
            rod(k, 2.4, "z", z - 0.5, z + 0.4, s * (X - 13), y, e, 8)
    side = [(222, 20), (REAR - 3, 12), (REAR - 3, 98), (222, 125)]
    plate(k, side, X - 1.6, X, f)
    plate(k, [(262, 113), (REAR - 3, 26), (REAR - 3, 98)], -X, -X + 1.6, f)
    for y, z in ((236, 104), (236, 44), (300, 88), (300, 34), (268, 92)):
        rod(k, 3.8, "x", X, X + 2.4, y, z, "tin", 8)
    zf = floor(REAR)
    bar(k, -X, X, REAR, REAR + 10, zf - 2, zf, f)  # rail under the board
    bar(k, -X, X, REAR + 8.4, REAR + 10, zf, zf + 6, f)
    # heat sink: upright black sheet with cut corners, six holes and one power transistor
    y0, y1 = 122, 182
    plate(
        k,
        [(y0, floor(y0) + 1), (y1, floor(y1) + 1), (y1, -12), (y1 - 9, -3), (y0 + 9, -3), (y0, -12)],
        -X - 2,
        -X + 0.4,
        "ferrite",
    )
    for y, z in ((140, -22), (150, -28), (161, -20), (146, -39), (160, -34), (168, -26)):
        rod(k, 2.6, "x", -X - 2.1, -X - 1.9, y, z, "steel", 8)
    c = (152, floor(152) + 34)
    plate(
        k,
        [
            (c[0] - 19, c[1]),
            (c[0] - 7, c[1] - 11),
            (c[0] + 7, c[1] - 11),
            (c[0] + 19, c[1]),
            (c[0] + 7, c[1] + 11),
            (c[0] - 7, c[1] + 11),
        ],
        -X - 4,
        -X - 2,
        "steel",
    )
    k.at(-X - 4, *c).tube([(10, 0), (10, -5), (8.5, -6.6)], "canring", "x", 20)
    for s in (-1, 1):
        rod(k, 2.8, "x", -X - 6, -X - 4, c[0] + s * 14.5, c[1], "tin", 8)
    # mains and signal cables along the edge, tied down
    for off, r, col in ((0, 3.6, "greyw"), (8, 3.2, "hv"), (3.6, 2.4, "black")):
        x = -X + 12 + off
        way = [
            (x + 24, 172, floor(172) - 6),
            (x + 14, 188, floor(188) + 8),
            (x + 2, 214, floor(214) + 7),
            (x, 250, floor(250) + 5),
            (x, 296, floor(296) + 5),
            (x + 2, 308, floor(308) + 18),
        ]
        cable(k.at(), way, r, col, 6, 3)
        cable(
            k.at(),
            [
                (x, 250, floor(250) + 5),
                (x - 1, 200, floor(200) + 4),
                (x, 120, floor(120) + 5),
                (x + 6, 84, floor(84) + 6),
            ],
            r * 0.8,
            col,
            6,
            3,
        )
    for y in (100, 206, 244, 286):
        bar(k, -X + 6, -X + 27, y - 1.6, y + 1.6, floor(y) + 9.6, floor(y) + 11, "white")
        for x in (-X + 5, -X + 27):
            bar(k, x, x + 1.2, y - 1.6, y + 1.6, floor(y), floor(y) + 11, "white")
    # bolt of the ball mount
    k.at(0, 95, floor(95) - 6).tube([(40, 0), (40, 3)], "ferrite", "z", 28)
    rod(k, 17, "z", floor(95) - 3, floor(95) - 1, 0, 95, "steel", 20)
    rod(k, 11.5, "z", floor(95) - 1, floor(95) + 8, 0, 95, "tin", 6)


# --- bezel -------------------------------------------------------------------------


def bezel_inside(m):
    """Inner sleeve of the front moulding with a slot in each side, and the four corner gussets."""
    w, h = 2 * 141, 2 * 181.4
    loops = [ad.ring(w - 2 * i, h - 2 * i, 4, y, 0.6) for i, y in ((0, 47), (0, 77), (3, 77), (3, 47))]
    ob = geo.loft("sleeve", loops, m["case"], closed=True)
    geo.cut(ob, [geo.box("s", (30, 8, 46), (s * 140, 64, -23), None, 0) for s in (-1, 1)], m["case"])
    out = [ob]
    for sx in (-1, 1):
        for sz in (-1, 1):
            a, b = sx * 138.5, sz * 179
            tri = [(a, b), (a - sx * 42, b), (a, b - sz * 42)]
            out.append(geo.prism("gusset", tri if sx * sz < 0 else tri[::-1], "y", 73, 76, m["case"]))
            out.append(geo.cylinder("gscrew", 4, 76, 78.4, "y", m["steel"], (a - sx * 11, b - sz * 11), 12, 0.6))
    return out


def pot(k):
    """Slide potentiometer of the brightness: gold plate, black body, its lever and knob."""
    x = 137.6
    bar(k, x - 1.6, x, 56, 72, -46, 46, "gold")
    bar(k, x - 11, x - 1.6, 59, 69, -29, 29, "slider")
    bar(k, x - 15, x - 11, 62.4, 65.6, -6, -1, "slider")
    bar(k, x - 19, x - 15, 57, 71, -12, 5, "slider")
    for z in (-38, 38):
        rod(k, 2.6, "x", x - 3, x - 1.6, 64, z, "tin", 8)
    for i in range(3):
        cable(
            k.at(),
            [(x - 6, 69, -24 + 22 * i), (x - 7, 76, -30 + 10 * i), (x - 8, 80, -70), (x - 9, 78, -112 + i)],
            0.8,
            "white",
            4,
            3,
        )


# --- picture tube ------------------------------------------------------------------

BULB = ((52, 229, 289, 9), (66, 230, 290, 8), (78, 227, 286, 6.5), (92, 219, 276, 5.4), (106, 206, 259, 4.6), (120, 189, 236, 4.0), (134, 167, 207, 3.4), (148, 142, 174, 2.9), (162, 114, 136, 2.5), (174, 88, 102, 2.2), (184, 66, 72, 2.05), (194, 46, 47, 2), (204, 33, 33, 2), (212, 29, 29, 2))  # fmt: skip
SEG = 56


def outline(w, h, n, i):
    a = 2 * math.pi * i / SEG
    c, s = math.cos(a), math.sin(a)
    q = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
    return w / 2 * c * q, h / 2 * s * q


def bulb(m):
    """Bulb with its black coating. The upper rear is shinier, as in the photos."""
    first = []
    for i in range(SEG):
        x, z = outline(225, 285, 11, i)
        first.append(geo.Vector((x, geo.tube_y(x, z, 0, ad.APEX, ad.RADIUS) + 3, z)))
    loops = [first] + [
        [geo.Vector((x, y, z)) for x, z in (outline(w, h, n, i) for i in range(SEG))] for y, w, h, n in BULB
    ]
    ob = geo.loft("bulb", loops, m["coat"], cap0=False)
    geo.shade(ob, 1.2)
    ob.data.materials.append(m["gloss"])
    for f in ob.data.polygons:  # faces come ring by ring: a window over the middle half of the upper side
        if 4 <= f.index // SEG <= 8 and 7 <= f.index % SEG <= 20:
            f.material_index = 1
    return ob


def tube_bits(k):
    """Neck with the electron gun, ears at the corners, warning label, earthing spring along the lower edge."""
    k.at().tube([(14.5, 211), (14.5, 292), (12, 297)], "neckglass", "y", 20)
    for y, w, c in ((248, 6, "gun"), (258, 3, "gundark"), (264, 10, "gun"), (277, 4, "gundark"), (283, 5, "gun")):
        k.at().tube([(14.8, y), (14.8, y + w)], c, "y", 20)
    k.at().tube([(9, 297), (9, 304)], "gundark", "y", 14)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at()
            p = [(100, 137), (108, 127), (133, 163), (126, 170)]
            q = [(sx * x, sz * z) for x, z in p]
            q = q if sx * sz > 0 else q[::-1]
            i = k._add([(x, 68, z) for x, z in q])
            j = k._add([(x, 70.4, z) for x, z in q])
            for a in range(4):
                b = (a + 1) % 4
                k.poly([i + a, i + b, j + b, j + a], "steel")
                k.poly([j + a, j + b, i + b, i + a], "steel")
            k.poly([i, i + 1, i + 2, i + 3], "steel")
            k.poly([j + 3, j + 2, j + 1, j], "steel")
            k.poly([i + 3, i + 2, i + 1, i], "steel")
            k.poly([j, j + 1, j + 2, j + 3], "steel")
            rod(k, 4.4, "y", 65.4, 68, sx * 127.5, sz * 166, "tin", 10)
    k.at().quad([(115.7, 53, -52), (114.9, 80, -52), (114.9, 80, 10), (115.7, 53, 10)], "warning")
    pts = []
    for i in range(15):  # spring hugging the bulb from corner to corner
        t = i / 14
        x = -122 + 244 * t
        low = outline(212, 266, 5, 0)[1] - 133 * (1 - abs(2 * t - 1) ** 6 * 0.35)
        pts.append((x, 104, low - 5))
    k.at().wire([(p[0], p[1] - 14 * abs(2 * i / 14 - 1) ** 3, p[2]) for i, p in enumerate(pts)], 2.6, "spring", 6)


def hoop(k, prof, col, n):
    """Turned ring round the y axis, open in the middle: closed outline of (radius, distance), outer side first."""
    rings = []
    for r, d in prof:
        rings.append(
            k._add([(r * math.sin(2 * math.pi * i / n), d, r * math.cos(2 * math.pi * i / n)) for i in range(n)])
        )
    for a, b in zip(rings, rings[1:] + rings[:1], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)


def yoke(k):
    """Deflection coil: white flange, black core, two red windings with tape, white ring with the centring magnets."""
    hoop(k.at(), [(52, 186), (54, 188), (54, 191), (48, 193), (44, 196), (36, 196), (40, 186)], "yokewhite", 32)
    hoop(k.at(), [(43, 194), (41, 200), (31, 238), (16.5, 238), (16.5, 216), (36, 194)], "ferrite", 24)
    for up in (1, -1):
        rows = []
        for y, r in ((195, 47), (198, 48.5), (216, 43.5), (236, 37), (239, 34)):
            ring = []
            for i in range(13):
                a = math.radians(24 + 132 * i / 12) * up
                ring.append((r * math.cos(a), y, r * math.sin(a)))
            rows.append(k.at()._add(ring))
        u0, v0, u1, v1 = k.rects["windings"][0]
        for j, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
            for i in range(12):
                s, t, p, q = (
                    u0 + (u1 - u0) * i / 12,
                    u0 + (u1 - u0) * (i + 1) / 12,
                    v0 + (v1 - v0) * j / 4,
                    v0 + (v1 - v0) * (j + 1) / 4,
                )
                face, tex = [a + i, b + i, b + i + 1, a + i + 1], [(s, p), (s, q), (t, q), (t, p)]
                k.poly(face[::-1] if up > 0 else face, tex[::-1] if up > 0 else tex)
        k.at()
        a0 = math.radians(86) * up
        q = [
            (r * math.cos(a0 + d), y, r * math.sin(a0 + d))
            for y, r, d in ((197, 49, -0.12), (238, 36.6, -0.16), (238, 36.6, 0.16), (197, 49, 0.12))
        ]
        n = k._add(q)
        k.poly([n, n + 1, n + 2, n + 3] if up < 0 else [n + 3, n + 2, n + 1, n], "tapes")
    ring = [(33, 239), (38, 240), (38, 247), (36.6, 247.6), (36.6, 248.4), (38, 249), (38, 256), (34, 258), (16.5, 258)]
    hoop(k.at(), [*ring, (16.5, 239)], "yokewhite", 32)
    hoop(k.at(), [(19, 258), (19, 266), (17, 267), (16.5, 267), (16.5, 258)], "steel", 20)
    for a in (40, 160, 280):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        bar(k, 37 * c - 3, 37 * c + 3, 244, 252, 37 * s - 3, 37 * s + 3, "ferrite")
    for i, c in enumerate(("white", "white", "red", "brownr")):  # leads to a white plug
        cable(
            k.at(),
            [
                (-40, 214 + 5 * i, -12 - i),
                (-52, 226 + 4 * i, -22),
                (-50, 246, -38 - 2 * i),
                (-34 - 2 * i, 262, -56),
                (-24 - 2 * i, 268, -70),
            ],
            1.1,
            c,
            5,
            4,
        )
    bar(k, -35, -20, 260, 276, -88, -69, "white")


def socket(k):
    """Socket on the end of the neck, with the first part of its leads."""
    k.at().tube([(13, 298.6), (15, 300), (15, 308), (11, 311)], "gundark", "y", 16)
    for i, c in enumerate(("red", "orange", "white", "yellow", "black", "green")):
        a = math.radians(60 * i)
        x, z = 9 * math.cos(a), 9 * math.sin(a)
        cable(k.at(), [(x, 310, z), (x * 1.2 - 4, 314.5, z - 4), (-20 + 1.6 * i, 314, -18 - i)], 1.0, c, 5, 3)


# --- high voltage ------------------------------------------------------------------


def transformer(k):
    """Transformer on a black bracket under the strap."""
    bar(k, 14, X - 2, 210, 296, 44, 45.6, "frame")
    bar(k, 14, 15.6, 210, 296, 45.6, 100, "frame")
    bar(k, 14, 15.6, 206, 210, 60, 106, "frame")
    x0, x1, y0, y1, z0, z1 = 46, X - 6, 216, 288, 50, 96
    bar(k, x0, x1, y0, y1, z0 + 5, z1 - 5, "lam")
    for a, b in ((z0, z0 + 5), (z1 - 5, z1)):  # bell frame
        bar(k, x0 - 1, x1 + 1, y0 - 1, y1 + 1, a, b, "golddark")
    for a, b in ((y0 - 1, y0 + 1), (y1 - 1, y1 + 1)):
        bar(k, x0 - 1, x1 + 1, a, b, z0, z1, "gold")
    bar(k, x0 - 2, x0, y0 + 6, y1 - 6, z0, z1, "gold")
    k.at((x0 + x1) / 2, (y0 + y1) / 2, 0).box(34, 48, 11, "coil", z=z1 - 1, taper=2.5)
    k.at((x0 + x1) / 2, (y0 + y1) / 2, 0).box(34, 48, 8, "coil", z=z0 - 4, taper=0)
    for y in (y0 + 8, y1 - 8):
        rod(k, 5, "x", x1 + 1, X - 1.8, y, z1 - 12, "tin", 8)
    for i, c in enumerate(("yellow", "black", "white", "green", "orange", "brownr")):
        cable(
            k.at(),
            [
                (60 + 3 * i, 288, 62),
                (56 + 3 * i, 300, 58),
                (38 + 2 * i, 308 - i, 50),
                (24 + i, 308 - i, 44),
                (12, 306, 34 - i),
            ],
            1.3,
            c,
            5,
            4,
        )
    bar(k, -4, 13, 300, 311, 26, 37, "white")


FLY = (-46.0, 252.0, 73.0)


def flyback(k):
    """Flyback transformer on its fibre plate, the terminal strip, and the cross plate of the frame they are bolted to."""
    bar(k, -X + 0.5, X - 0.5, REAR + 2.6, REAR + 4.6, 64, 98, "frame")
    for x in (-X + 10, X - 10):
        rod(k, 4.2, "y", REAR + 4.6, REAR + 7, x, 81, "tin", 10)
    for x in (-24, -63):
        rod(k, 5.2, "y", REAR + 4.6, REAR + 9, x, 78, "tin", 6)
    x, y, z = FLY
    k.at(0, y, z).tube([(12, -74), (12, -19)], "core", "x", 16)
    k.at(0, y, z).tube([(30, x - 14), (35, x - 11), (35, x + 11), (30, x + 14)], "potted", "x", 28)
    bar(k, -20, -18, 206, 306, 44, 102, "fibre")
    bar(k, -76, -18, 304, 306, 50, 98, "fibre")
    bar(k, -76, -18, 306, REAR + 2.6, 72, 84, "frame")
    for i in range(4):
        x = -70 + 13 * i
        bar(k, x - 3, x + 3, 296, 304, 84, 86, "steel")
        rod(k, 1.8, "z", 86, 91, x, 299, "tin", 6)
    for i, c in enumerate(("yellow", "green", "orange", "red")):
        cable(
            k.at(),
            [
                (-70 + 13 * i, 299, 90),
                (-58 + 11 * i, 290, 104),
                (-30 + 5 * i, 286, 106 + i),
                (-10 + i, 288, 98),
                (-6 + 2 * i, 300, 74),
                (-6 + 2 * i, 304, 58),
            ],
            1.7,
            c,
            5,
            4,
        )
    for i in range(4):
        cable(
            k.at(),
            [
                (-70 + 2 * i, 254 + 4 * i, 82 - 2 * i),
                (-72, 270, 84 + 4 * i),
                (-71 + 2 * i, 290, 88 + 3 * i),
                (-70 + 5 * i, 298, 88),
            ],
            2.6,
            "hv",
            5,
            4,
        )
    bar(k, -77, -64, 278, 282, 82, 102, "white")


TUBE = (0, 160.0, 118.0)  # axis of the white rectifier tube


def rectifier(k):
    _, y, z = TUBE
    bar(k, X - 14, X - 12, y - 17, y + 17, z - 17, z + 22, "steel")
    k.at(0, y, z).tube([(13, 14), (14, 18), (14, X - 14)], "white", "x", 6)
    k.at(0, y, z).tube([(6, 8), (9, 14)], "white", "x", 12)
    rod(k, 4, "x", X - 12, X - 10, y - 9, z + 9, "tin", 6)


CAP = (-12.0, 129.0, 111.0)  # contact of the bulb
NORMAL = 43.0  # degrees between the bulb's face there and the horizontal


def anode(k):
    """Red insulating disc over the contact, the clip under its dome, and the splice of the two black leads."""
    k.at(*CAP, rx=-NORMAL).tube([(43, 1.5), (43.5, 3), (26, 6), (24, 11), (17, 18), (8, 22)], "anode", "z", 32)
    k.at(*CAP, rx=-NORMAL).tube([(9, 20), (10, 26), (4, 30)], "anodedark", "z", 12)
    c = splice()
    p = geo.Vector(CAP) + geo.Vector((-4, 20, 21))
    cable(k.at(), [tuple(p), (p.x - 12, p.y + 2, p.z + 2), (c[0] + 6, c[1], c[2])], 3.6, "red", 6, 3)
    k.at().wire(
        [(c[0] + 8, c[1], c[2]), (c[0] - 4, c[1] + 3, c[2]), (c[0] - 8, c[1] + 12, c[2] - 5)], 3.4, "golddark", 6
    )


def splice():
    return CAP[0] - 34, CAP[1] + 26, CAP[2] + 18


# --- board -------------------------------------------------------------------------

BX, BZ = BOARD[0] / 2, -122.0  # half width, lower edge
BY = REAR + 1.6


def board(k):
    """Monitor board with its parts towards the tube, in two rails. Its parts are placed by eye."""
    top = BZ + BOARD[1]
    bar(k, -BX, BX, BY, BY + 1.6, BZ, top, "green")
    facing(k, "b", -BX, BX, BZ, top, BY + 1.7, "solder")
    facing(k, "f", -BX, BX, BZ, top, BY - 0.1, "pside")
    bar(k, -X + 1, X - 1, REAR + 0.2, REAR + 11, top + 4, top + 5.6, "frame")  # angle over the upper edge
    bar(k, -BX, BX - 2, BY + 4, BY + 5.6, top - 8, top + 4, "frame")
    for s in (-1, 1):
        rod(k, 3.8, "z", top + 5.6, top + 8, s * (X - 12), REAR + 5, "tin", 8)
    for x, z in ((-62, 12), (62, 12), (-60, -114), (54, -114)):
        rod(k, 3.4, "y", BY + 1.6, BY + 3.6, x, z, "tin", 8)
    r = random.Random(3)
    y = BY
    for x, z in ((44, 2), (30, -22), (-46, -28), (-48, -58), (-40, -92), (12, -98), (56, -62)):  # blue trimmers
        k.at(x, y, z).tube([(8, 0), (8.6, -4), (8.6, -8), (5, -9)], "bluepot", "y", 16)
        k.at(x, y, z).tube([(3, -9), (3, -10.5)], "canring", "y", 8)
    for x, z, rr in (
        (4, 4, 10),
        (-10, -20, 9),
        (-28, -4, 8),
        (22, -52, 9),
        (-20, -74, 8),
        (40, -88, 9),
    ):  # orange discs
        k.at(x, y - 1.5, z).tube([(rr * 0.8, 0), (rr, -1.6), (rr, -3.4), (rr * 0.8, -5)], "orange", "y", 18)
    for x, z, ln, up in (
        (20, 10, 20, 0),
        (-24, -44, 24, 1),
        (6, -40, 18, 0),
        (-62, -84, 26, 1),
        (28, -108, 24, 0),
        (-6, -112, 20, 0),
    ):  # blue cans
        a = (x, y - 7) if not up else (z, 0)
        if up:
            k.at(x, y - 7, 0).tube(
                [(5.6, z - ln / 2), (6, z - ln / 2 + 1), (6, z + ln / 2 - 2), (5.4, z + ln / 2)], "bluecap", "z", 14
            )
        else:
            k.at(0, a[1], z).tube(
                [(5.6, x - ln / 2), (6, x - ln / 2 + 1), (6, x + ln / 2 - 2), (5.4, x + ln / 2)], "bluecap", "x", 14
            )
    bar(k, 34, 58, y - 20, y, -48, -30, "red")  # film capacitor seen from above
    k.at(2, y - 9, 0).tube([(8, -72), (8, -58)], "copperband", "z", 14)
    for _ in range(46):  # resistors and small transistors
        x, z = r.uniform(-64, 64), r.uniform(-114, 14)
        if r.random() < 0.75:
            along = r.random() < 0.6
            d = (4.4, 1.2) if along else (1.2, 4.4)
            bar(
                k,
                x - d[0],
                x + d[0],
                y - 3.8,
                y - 1.2,
                z - d[1],
                z + d[1],
                r.choice(("brownr", "brownr", "tapes", "greyw")),
            )
        else:
            k.at(x, y, z).tube([(2.6, 0), (2.6, -5)], "canring", "y", 8)
    # gilt fingers for the edge connector
    bar(k, -BX - 7, -BX, BY, BY + 1.6, -88, -22, "gold")


def edge_plug(k):
    """Blue edge connector on the side of the board."""
    x, y = -BX - 1, BY + 0.8
    f = y - 2.2  # flat in front, where it runs along the post of the frame
    bar(k, x - 12, x, f, y + 5, -92, -18, "blueplug")
    bar(k, x - 9, x - 3, f, y + 4, -18, -10, "blueplug")
    bar(k, x - 9, x - 3, f, y + 4, -100, -92, "blueplug")
    cols = ("orange", "yellow", "white", "greyw", "red", "green", "white", "red", "yellow", "black")
    for i, c in enumerate(cols):
        z = -28 - 6 * i
        bar(k, x - 17, x - 12, y - 1, y + 1, z - 0.8, z + 0.8, "tin")
        cable(
            k.at(),
            [(x - 16, y, z), (x - 21, y - 3, z - 3), (x - 20, y - 9, z - 12), (x - 14, y - 13, -104 - i)],
            1.0,
            c,
            5,
            3,
        )


# --- supply ------------------------------------------------------------------------

SX, SY, SZ = 56.0, (208.0, 302.0), (-130.0, -10.0)


def supply(k):
    """Mains part: gold bracket open to the side, transformer below, large can above, fuse holder in front."""
    (y0, y1), (z0, z1) = SY, SZ
    side = [(X - 2, z0), (X - 2, z1 - 26), (X - 22, z1), (SX, z1), (SX, z0)]
    for y in (y0, y1 - 1.6):  # the two end walls with a cut corner
        k.at()
        n = len(side)
        a, b = k._add([(x, y, z) for x, z in side]), k._add([(x, y + 1.6, z) for x, z in side])
        k.poly([a + i for i in reversed(range(n))], "gold")
        k.poly([b + i for i in range(n)], "gold")
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "golddark")
    bar(k, SX, SX + 1.6, y0, y1, z0, z1, "gold")
    bar(k, SX, X - 2, y0, y0 + 14, z0, z0 + 1.6, "golddark")
    bar(k, SX, X - 2, y1 - 14, y1, z0, z0 + 1.6, "golddark")
    ym = (y0 + y1) / 2
    bar(k, SX + 5, X - 6, ym - 35, ym + 35, z0 + 2, z0 + 58, "lam")
    for a, b in ((ym - 36, ym - 30), (ym + 30, ym + 36)):
        bar(k, X - 9, X - 4, a, b, z0 + 2, z0 + 59, "greyw")
    bar(k, X - 9, X - 4, ym - 36, ym + 36, z0 + 54, z0 + 60, "greyw")
    bar(k, X - 7, X + 3, ym - 17, ym + 17, z0 + 6, z0 + 53, "copperband")
    bar(k, X - 7, X + 3.4, ym - 17.4, ym - 13, z0 + 5, z0 + 54, "coil")
    k.at(SX + 26, 0, z1 - 34).tube(
        [(21, ym - 32), (22, ym - 30), (22, ym + 16), (23, ym + 17), (23, ym + 38)], "canbody", "y", 28
    )
    k.at(SX + 26, 0, z1 - 34).tube([(23.2, ym + 17), (23.2, ym + 38)], "canring", "y", 28)
    for x in (SX + 17, SX + 35):
        rod(k, 3, "y", ym - 38, ym - 32, x, z1 - 34, "tin", 6)
    k.at(SX + 22, 0, z1 - 9).tube(
        [(6, y0 - 1), (6, y0 - 8), (8, y0 - 9), (8, y0 - 22), (6.6, y0 - 23)], "slider", "y", 16
    )
    k.at(SX + 22, 0, z1 - 9).tube([(5, y0 + 1.6), (5, y0 + 24)], "slider", "y", 12)
    for i, c in enumerate(("red", "black", "white", "green")):
        cable(
            k.at(),
            [
                (SX + 22 + 2 * i, y0 + 24, z1 - 9),
                (SX + 14, y0 + 34, z1 - 4 - i),
                (SX + 8 + 2 * i, y0 + 14, z1 - 20),
                (SX + 17 + 5 * i, ym - 36, z1 - 33),
            ],
            1.2,
            c,
            5,
            4,
        )
    for y in (y0 + 7, y1 - 7):
        for x in (SX + 12, X - 12):
            rod(k, 3.4, "z", z0 + 1.6, z0 + 4, x, y, "tin", 8)
    bar(k, SX + 8, SX + 22, y1, y1 + 9, z1 - 60, z1 - 44, "white")
