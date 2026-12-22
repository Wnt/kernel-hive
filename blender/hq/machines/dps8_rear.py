"""Back and underside of the VIP7201: slots, raised name, port niche, sockets, labels, bottom plate, feet, mains cord.

Seen from behind, +x is on the left of the picture.
"""

import math

import geo
from machines import dps8_art, dps8_case
from machines.dps8_case import FLOOR, P0, P1, P3, WALL
from parts import mark

LEFT = (-1, 0, 0)
NICHE = 350.0  # y of the wall with the sockets
BLOCK = (-9.0, 165.0)  # x of the block that carries the labels
MAIN, AUX, KB = -45.4, -105.2, -142.6  # x of the three sockets
PZ = 31.0  # their height
JZ = 33.0
NOTCH = 67.0  # where the mains cord comes out
SCREWS = (81.0, -48.0, -151.0)
PITCH, N = 7.16, 43
PLATE_Y = 362.0  # face of the label block at its top; it leans a little


def top_z(x, y):
    return dps8_case.arch(x, y) + P0[1] + (y - P0[0]) * (P1[1] - P0[1]) / (P1[0] - P0[0])


def slot(x, y0, y1, w=2.5):
    pts = geo.rrect(w, y1 - y0, w / 2 - 0.05, 2, x, (y0 + y1) / 2)
    return geo.prism("s", pts, "z", 262, 306, None)


def holes():
    """Cutters for the hood, in the order they are used."""
    out = []
    for i in range(N):
        x = (i - (N - 1) / 2) * PITCH
        short = i < 3 or i >= N - 3
        out.append(slot(x, 153 if short else 128, 186.5))
    out += [name_line(), field_line()]
    # port niche: straight wall at the back, sides that open outward
    a = [(-154.5, -20), (-12.5, -20), (-12.5, 54), (-154.5, 54)]
    b = [(-163.0, -20), (-6.5, -20), (-6.5, 54.0), (-163.0, 54.0)]
    out.append(geo.loft("s", [geo.xz(a, NICHE), geo.xz(b, 383)], None))
    # mains cord notch
    arch = [(NOTCH + 5.0 * math.cos(math.radians(t)), 14.5 + 5.0 * math.sin(math.radians(t))) for t in range(0, 181, 20)]
    out.append(geo.prism("s", [(NOTCH + 5.0, -20), *arch, (NOTCH - 5.0, -20)], "y", 335, 390, None))
    for x in (MAIN, AUX):
        out.append(geo.box("s", (54.2, 14, 15.6), (x + (0.9 if x == MAIN else 0.7), NICHE, 21.0), None, 0))
    out.append(geo.prism("s", geo.rrect(13.4, 20.6, 0.4, 1, KB, 32.9), "y", NICHE - 8, NICHE + 8, None))
    return out


def rear_frame():
    """The leaning rear face of the hood: middle of the name plate, up vector, outward normal."""
    u = geo.Vector((0, P3[0] - 353.8, P3[1] - 171.3)).normalized() * -1
    n = geo.Vector((0, u.z, -u.y))
    foot = geo.Vector((0, P3[0], P3[1]))
    return foot, u, n


def field_line(x0=156.0, y0=122.0, y1=191.0, g=0.7):
    """Cutter for the fine line round the slotted field; it follows the arch of the panel."""

    def ring(d, up):
        xs = [(x0 - d) * (i / 6 - 1) for i in range(13)]
        pts = [(x, y0 + d) for x in xs] + [(x, y1 - d) for x in xs[::-1]]
        return [geo.Vector((x, y, top_z(x, y) + up)) for x, y in pts]

    return geo.loft("s", [ring(0, 3.0), ring(g, 3.0), ring(g, -0.7), ring(0, -0.7)], None, closed=True)


def name_line():
    """Cutter for the one hairline with round corners round the name."""
    foot, u, n = rear_frame()

    def ring(d, out):
        pts = geo.rrect(217.6 - 2 * d, 45.8 - 2 * d, 3.5 - d, 4, -0.2, 29.1)
        return [geo.Vector((x, 0, 0)) + foot + u * v + n * out for x, v in pts]

    return geo.loft("s", [ring(0, 1.0), ring(0.5, 1.0), ring(0.5, -0.45), ring(0, -0.45)], None, closed=True)


def name(m):
    """Honeywell in raised letters, 172 mm wide."""
    foot, u, n = rear_frame()
    k = 171.5 / dps8_art.WORD_W
    parts = []

    def at(x, v, out):
        return geo.Vector((x, 0, 0)) + foot + u * v + n * out

    for letter in dps8_art.WORD:
        ob = None
        for i, pts in enumerate(letter):
            def lp(d, h, pts=pts):
                return [at(86.0 - x * k, 19.5 + y * k * dps8_art.TALL, h) for x, y in (dps8_case.inset(pts, d) if d else pts)]

            if i == 0:
                ob = geo.loft("letter", [lp(-1.5, -0.6), lp(-1.0, 0.5), lp(0, 4.0)], m["case"])
                geo.shade(ob, math.radians(38))
            else:
                geo.cut(ob, [geo.loft("s", [lp(0, -3), lp(0, 6)], None)], m["case"])
        parts.append(ob)
    return parts


def plaques(m):
    """Blank squares in the front corners of the slotted field."""
    out = []
    for s in (-1, 1):
        q = [(s * 141.2 - 9.8, 126), (s * 141.2 + 9.8, 126), (s * 141.2 + 9.8, 147.5), (s * 141.2 - 9.8, 147.5)]
        lo, hi = ([geo.Vector((x, y, top_z(x, y) + d)) for x, y in dps8_case.inset(q, e)] for d, e in ((-0.5, 0), (0.7, 0.3)))
        out.append(geo.loft("plaque", [lo, hi], m["case"]))
    return out


# --- sockets -----------------------------------------------------------------------------------------


def dee(x, y, z, w, h, r=2.6):
    """D outline, the long side up, seen from behind."""
    t = h / 2 * math.tan(math.radians(10))
    q = [(-w / 2 - t, h / 2), (-w / 2 + t, -h / 2), (w / 2 - t, -h / 2), (w / 2 + t, h / 2)]
    out = []
    for i, p in enumerate(q):
        out += dps8_case.arc_corner(q[i - 1], p, q[(i + 1) % 4], r, 3)
    return [geo.Vector((x + a, y, z + b)) for a, b in out]


def dsub(m, arts, x):
    """25-way socket: yellow-passivated shell on its flange, black insert, 13 holes over 12, two hex posts."""
    g, y = m["gold"], NICHE - 2.6
    parts = [geo.prism("flange", geo.rrect(53.0, 12.5, 1.4, 2, x, PZ), "y", y - 1, y, g)]
    parts.append(geo.box("insulator", (52.0, 6.0, 12.0), (x, y - 4.2, PZ - 7.6), m["dark"], 0.4, 1))
    parts.append(geo.loft("dshell", [dee(x, y - 0.2, PZ, 41.6, 10.9, 3.2), dee(x, y + 0.7, PZ, 39.9, 9.2), dee(x, y + 5.6, PZ, 39.6, 8.9),
                                     dee(x, y + 6.0, PZ, 39.2, 8.5), dee(x, y + 6.0, PZ, 38.6, 7.9), dee(x, y + 4, PZ, 38.6, 7.9)], g))  # fmt: skip
    parts.append(geo.loft("insert", [dee(x, y + 1, PZ, 38.4, 7.7), dee(x, y + 5.5, PZ, 38.4, 7.7)], m["dark"]))
    parts.append(mark(m, arts, "sockets", 8.0, (x, y + 5.56, PZ), LEFT))
    for s in (-1, 1):
        parts.append(geo.cylinder("post", 2.9, y - 0.2, y + 5.2, "y", g, (x + s * 23.52, PZ), 6, 0.3))
        parts.append(geo.cylinder("posthole", 1.5, y + 4.6, y + 5.26, "y", m["void"], (x + s * 23.52, PZ), 10))
    return parts


def jack(m):
    """Four-wire modular jack, latch side down: a clear plastic housing behind the opening."""
    x, y = KB, NICHE - 3.0
    outer = [(-6.6, -10.2), (6.6, -10.2), (6.6, 10.2), (-6.6, 10.2)]
    inner = [(-1.8, -7.6), (1.8, -7.6), (1.8, -4.9), (3.3, -4.9), (3.3, -3.0), (3.9, -3.0), (3.9, 4.2), (-3.9, 4.2), (-3.9, -3.0), (-3.3, -3.0),
             (-3.3, -4.9), (-1.8, -4.9)]  # fmt: skip
    ob = geo.prism("jack", [(x + a, JZ + b) for a, b in outer], "y", y - 13, y, m["coil"])
    geo.cut(ob, [geo.prism("s", [(x + a, JZ + b) for a, b in inner], "y", y - 11, y + 3, None)], m["dark"])
    wires = [geo.cylinder("contact", 0.25, y - 9, y - 1.5, "y", m["gold"], (x + (i - 1.5) * 1.02, JZ + 2.9), 5) for i in range(4)]
    return [ob, *wires]


def ports(m, arts):
    out = [*dsub(m, arts, MAIN), *dsub(m, arts, AUX), *jack(m)]
    for n, x, h in (("main", -44.2, 5.0), ("aux", -106.8, 5.0), ("kb", -142.9, 5.0)):
        out.append(mark(m, arts, n, h, (x, NICHE + 0.07, 14.4), LEFT))
    # the raised line round the two large sockets
    x0, x1, z0, z1, g = -134.2, -16.6, 19.4, 38.2, 0.5
    for xa, xb, za, zb in ((x0, x1, z0, z0 + g), (x0, x1, z1 - g, z1), (x0, x0 + g, z0 + g, z1 - g), (x1 - g, x1, z0 + g, z1 - g)):
        out.append(geo.box("line", (xb - xa, 0.5, zb - za), ((xa + xb) / 2, NICHE + 0.1, za), m["case"], 0))
    return out


def labels(m, arts):
    """Stickers on the leaning face of the block."""
    slope = (361.5 - 357.0) / 55.0
    up = (0, slope, 1)
    out = []
    for n, h, x, z in (("rating", 22.5, 28.2, 37.3), ("warning", 22.5, 114.9, 37.3), ("fcc", 9.0, 118.3, 19.6), ("serial", 10.0, 29.0, 16.4)):
        out.append(mark(m, arts, n, h, (x, 357.0 + slope * z + 0.12, z), LEFT, up))
    return out


def notch(m):
    """Black backing behind the arch of the mains cord."""
    return [geo.box("fill_notch", (16, 1.0, 24), (NOTCH, 336.0, 1.0), m["void"], 0)]


def bottom(m, arts):
    """Steel plate with its ventilation slots, two feet and two pegs, the screws along the rear edge."""
    c = m["case"]
    pts = [(-207, 33.6), (207, 33.6), (184.5, 346.5), (-184.5, 346.5)]
    plate = geo.prism("plate", pts, "z", 0.0, 1.0, c)
    out = [plate]
    down = ((1, 0, 0), (0, -1, 0))
    for n, (x0, y0, cols, pitch, rows) in dps8_art.VENTS.items():
        h = (rows - 1) * dps8_art.ROWS + 18
        out.append(mark(m, arts, n, h, (x0 + cols * pitch / 2, y0 + 9 - h / 2, -0.08), *down))
    for x in (-91, 91):
        out.append(geo.cylinder("foot", 9.2, -5.4, 0.2, "z", c, (x, 336), 24, 0.6))
        out.append(geo.cylinder("pad", 8.0, -dps8_case.FOOT, -5.0, "z", m["coil"], (x, 336), 24, 0.5))
    for x in (-105, 105):  # two slim pegs carry the front
        out.append(geo.cylinder("peg", 3.7, -dps8_case.FOOT, 0.2, "z", c, (x, 119.5), 20, 1.6))
    for x in SCREWS:
        c0 = [(math.cos(math.tau * i / 16), math.sin(math.tau * i / 16)) for i in range(16)]
        rings = ((4.2, 0.2), (4.2, -0.6), (3.2, -1.9), (1.4, -2.5))
        out.append(geo.loft("screw", [[geo.Vector((x + r * a, 345 + r * b, z)) for a, b in c0] for r, z in rings], m["gold"]))
        out.append(mark(m, arts, "cross", 4.4, (x, 345, -2.56), *down))
    return out


def mains(m, desk):
    """Fixed cord with its moulded three-pin plug lying on the desk behind; `desk` is the desk's height here."""
    k = m["cord"]
    f = desk + 4.1
    ex, ey, z = NOTCH + 185, 292.0, desk + 11.0
    path = [(NOTCH, 338, 13.5), (NOTCH, 352, 12.5), (NOTCH + 1, 366, 7), (NOTCH + 5, 384, f), (NOTCH + 30, 424, f), (NOTCH + 85, 446, f), (NOTCH + 145, 428, f),
            (NOTCH + 177, 384, f + 0.5), (ex - 0.6, 344, f + 3), (ex, 318, z - 0.8), (ex, 304, z), (ex, ey - 4, z)]  # fmt: skip
    out = [geo.tube("mains", path, 4.0, k, 12, 8)]

    def ring(w, h, y, c):
        q = [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
        return [geo.Vector((ex + a, y, z + b)) for a, b in q]

    out.append(geo.cylinder("collar", 7.2, ey - 2, ey + 6.5, "y", k, (ex, z), 24, 1.2))
    out.append(geo.loft("plug", [ring(17, 14, ey, 2.0), ring(25.4, 21.4, ey - 5, 3.0), ring(26, 22, ey - 7, 3.2), ring(26, 22, ey - 44, 3.2), ring(25, 21, ey - 45, 3.0)], k))
    f0 = ey - 45  # face with the blades
    for s in (-1, 1):
        blade = geo.box("blade", (1.5, 18, 6.4), (ex + s * 6.35, f0 - 8, z + 0.6), m["steel"], 0.3, 1)
        geo.cut(blade, [geo.cylinder("s", 1.6, ex + s * 6.35 - 3, ex + s * 6.35 + 3, "x", None, (f0 - 13.5, z + 3.8), 14)], m["steel"])
        out.append(blade)
    out.append(geo.cylinder("ground", 2.4, f0 - 20, f0 + 1, "y", m["steel"], (ex, z - 5.6), 16, 1.2))
    return out


__all__ = ["FLOOR", "WALL"]
