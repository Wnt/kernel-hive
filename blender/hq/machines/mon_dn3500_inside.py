"""What the case of the Apollo 15-inch colour monitor hides, all an ESTIMATE after the maker's numbers and colour chassis of the time: tube
with in-line gun, yoke, degaussing coil, neck board under its shield, video board, deflection board with the flyback transformer, supply."""

import math

import geo

from machines import mon_dn3500_case as case
from machines import mon_dn3500_dim as dim
from machines import mon_dn3500_layout as lay
from machines.mon_xl1200_parts import ABOVE, FRONT, REAR, Kit, chips, fit, sheet, triangulated

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

CZ = dim.MIDZ
LEFTWARD = (
    (0, 0, -1),
    (-1, 0, 0),
    (0, 1, 0),
)  # a board on the right side: a runs to the front, h up, parts to the left
YOKE = (8.0, 78.0)
END = 180.0  # rear end of the glass neck
DECK = 109.0  # upper side of the chassis


def board(m, arts, b, origin, axes, more=None):
    k = Kit(arts, origin, axes)
    sheet(k, b)
    chips(k, b)
    fit(k, b)
    if more:
        more(k, b)
    return triangulated(k.make("bits_" + b.name, m["inside"]))


def fins(k, x, y, w, h, n, turn=0.0):
    """Black finned heat sink that stands on the board, w along and h high."""
    k.at(x, y, 0, turn).box(w, 2.6, h, "heat", z=0.6)
    for i in range(n):
        k.box(1.5, 14, h, "heat", x=(i - (n - 1) / 2) * (w - 2) / (n - 1), y=8, z=0.6)


def _flyback(k, b):
    """Flyback transformer: ferrite frame, potted winding, two knobs for focus and screen voltage; the line transistor on its own sink."""
    x, y = lay.FLYBACK
    k.at(x, y, 0).box(46, 14, 8, "ferrite", z=6)
    k.box(46, 14, 8, "ferrite", z=54)
    k.box(9, 14, 42, "ferrite", x=-18.5, z=13)
    k.turned([(19, 1), (19, 50), (17.6, 52)], "potting", n=26, x=5)
    k.box(34, 22, 48, "potting", x=6, y=-20, z=1, taper=0.6)
    for i in range(2):
        k.turned([(5.4, -36), (5.4, -32), (4.6, -31)], "ivory", "y", 14, x=-2 + 17 * i, z=16)
        k.box(1.4, 1, 7, "black", x=-2 + 17 * i, y=-36.4, z=12.6)
    k.turned([(6.0, 50), (6.0, 60), (3.4, 62)], "blackplastic", n=16, x=8)
    fins(k, 122, 200, 40, 46, 9)
    k.at(122, 197.4, 0).box(15.6, 4.8, 20, "transistor", z=16)
    for i in range(3):
        k.wire([((i - 1) * 5.4, 0, 16), ((i - 1) * 5.4, 0, 0)], 0.6)
    for a, h in ((5, 5), (141, 5), (5, 231), (100, 231)):
        k.at(a, h, 0).screw(2.8)


def deflection(m, arts):
    return [board(m, arts, lay.deflection(), lay.DEFL, ABOVE, _flyback)]


def _supply(k, b):
    fins(k, 26, 44, 40, 48, 9)
    k.at(26, 41.4, 0).box(15.6, 4.8, 20, "transistor", z=16)
    fins(k, 26, 74, 40, 48, 9)
    k.at(26, 71.4, 0).box(20, 4.8, 18, "transistor", z=16)
    # the relay of the degaussing coil, its two-part thermistor, the fuse in its clips
    k.at(108, 198, 0).box(28, 13, 24, "ivory", z=0.4, taper=0.4)
    k.at(132, 176, 0).box(14, 22, 17, "blackplastic", z=0.4, taper=0.6)
    k.at(108, 172, 0).turned([(2.6, -10), (2.6, 10)], "band", "x", 12, z=6)
    for s in (-1, 1):
        k.box(5, 6.4, 7, "tincan", x=s * 8, z=0.4)
    for a, h in ((5, 5), (145, 5), (5, 231), (145, 231)):
        k.at(a, h, 0).screw(2.8)


def supply(m, arts):
    return [board(m, arts, lay.supply(), lay.SUPP, ABOVE, _supply)]


def _video(k, b):
    for i in range(3):  # coax sockets of the leads from the panel
        k.at(12, 20 + 27 * i, 10.4).turned([(2.6, 0), (2.6, 4.0), (2.0, 4.6)], "gold", n=10, x=0)
    for a, h in ((5, 5), (135, 5), (5, 95), (135, 95)):
        k.at(a, h, 0).screw(2.6)


def video(m, arts):
    return [board(m, arts, lay.video(), lay.VIDEO, LEFTWARD, _video)]


def _neck(k, b):
    """Base of the tube in the middle, above it the three output transistors on one sink."""
    x, y = lay.HOLE
    k.at(x, y, 0).turned([(17, 0.2), (17, 9), (15.6, 10.4), (8, 10.4), (8, 7)], "ivory", n=26)
    k.turned([(8, 7), (0.1, 7)], "black", n=20)
    k.box(9, 11, 13, "ivory", y=20, z=0.4)
    k.at(48, 84, 0).box(84, 2.6, 21, "heat", y=4, z=1)
    for i in range(3):
        k.at(20 + 28 * i, 84, 0).box(10.4, 4.6, 15, "transistor", z=5)
        for j in range(3):
            k.wire([((j - 1) * 2.54, 0, 5.4), ((j - 1) * 2.54, 0, 0)], 0.45)
        k.at(20 + 28 * i, 95, 0).box(7, 7, 9, ("wred", "wgreen", "wblue")[i], z=0.4, taper=0.5)


def neck(m, arts):
    return [board(m, arts, lay.neck(), lay.NECK, REAR, _neck)]


def shield(m):
    """Tin box over the neck board, open towards the tube, with round holes for the air."""
    x, y, z = lay.NECK
    w, d, h = 104.0, 34.0, 112.0
    y0 = y - 3.0
    ob = geo.box("shield", (w, d, h), (x - 48, y0 + d / 2, z - 4), m["zinc"], 0.8, 1)
    inner = geo.box("c", (w - 1.6, d, h - 1.6), (x - 48, y0 + d / 2 - 0.8, z - 3.2), None, 0)
    holes = [
        geo.cylinder("c", 2.8, y0 + d - 4, y0 + d + 4, "y", None, (x - 48 + 11 * i, z + 34 + 11 * j), 10)
        for i in range(-3, 4)
        for j in range(5)
    ]
    geo.cut(ob, [inner], m["zinc"])
    geo.cut(ob, holes, m["zinc"])
    geo.shade(ob, math.radians(30))
    return [ob]


def controls(m, arts):
    """Small board behind the marks: two controls with their wheels, the power switch, the light."""
    x0, _, z0 = lay.CTRL

    def more(k, b):
        for q in (dim.SUN, dim.CONTRAST):
            k.at(q - x0, dim.Z0 + 7.4 - z0, 0).box(15, 13, 6, "blackplastic", z=0.4)
        k.at((dim.OFF + dim.ON) / 2 - x0, 9.0, 0).box(19, 15, 6.4, "ivory", z=0.4)
        k.at(dim.LAMP[0] - x0 - 14, dim.LAMP[1] - z0, 0).box(4, 4, 4, "wgreen", z=0.4)

    return [board(m, arts, lay.controls(), lay.CTRL, FRONT, more)]


def chassis(m):
    """Sheet-metal tray that hangs on the front frame by its two sides, with posts for the video board."""
    y0, y1 = -38.0, 238.0
    out = [geo.box("tray_deck", (330, y1 - y0, 1.2), (0, (y0 + y1) / 2, DECK - 1.2), m["zinc"], 0)]
    for s in (-1, 1):
        side = [
            (case.SEAM + 1, 76),
            (case.SEAM + 1, 93),
            (-64, 93),
            (-36, 119),
            (y1, 119),
            (y1, DECK - 1.2),
            (y0, 84),
            (-64, 81),
        ]
        out.append(geo.prism("side", side, "x", s * 165.4 - 0.6, s * 165.4 + 0.6, m["zinc"]))
    for y in (78, 202):
        out.append(geo.box("post", (1.4, 12, 184), (161.4, y, DECK), m["zinc"], 0))
    for x0, w, h in ((lay.DEFL[0], 146, 236), (lay.SUPP[0], 150, 236)):
        out += [
            geo.cylinder("spacer", 3.0, DECK, 113.4, "z", m["steel"], (x0 + a, lay.DEFL[1] + b), 8)
            for a in (5, w - 5)
            for b in (5, h - 5)
        ]
    x, _, z, w, h = dim.PANEL  # the flange that carries the panel
    out.append(geo.box("flange", (330, 1.2, 14), (0, 237.6, DECK - 1.2), m["zinc"], 0))
    out += [geo.box("flange", (12, 8, 1.2), (s * 118, 241.0, 122.0), m["zinc"], 0) for s in (-1, 1)]
    return out


def ring(w, h, r, y):
    return geo.xz(geo.rrect(w, h, r, 6, 0, CZ), y)


def tube(m, arts):
    """16-inch tube, 90 degrees: glass funnel with its dark coat, tension band with ears, neck, magnets, base."""
    w, h = case.GLASS
    edge = [Vector((p.x, geo.tube_y(p.x, p.z, CZ, dim.APEX, dim.RADIUS) + 0.4, p.z)) for p in ring(w, h, 14, 0)]
    funnel = [
        edge,
        ring(w + 4, h + 4, 16, -146),
        ring(w + 4, h + 4, 16, -128),
        ring(w - 14, h - 14, 26, -112),
        ring(262, 204, 52, -78),
        ring(196, 164, 66, -44),
        ring(134, 122, 58, -14),
        ring(84, 82, 40, 10),
        ring(52, 52, 26, 28),
    ]
    out = [geo.loft("cone", funnel, m["dag"], False, True)]
    geo.shade(out[0], math.radians(50))
    band = [ring(w + 4.6 + 3 * e, h + 4.6 + 3 * e, 17, q) for q, e in ((-147, 0), (-147, 1), (-129, 1), (-129, 0))]
    out.append(geo.loft("band", band, m["zinc"], False, False))
    for sx in (-1, 1):
        for sz in (-1, 1):
            ear = geo.box("ear", (24, 2.0, 15), (0, 0, -7.5), m["zinc"], 0.4, 1)
            out.append(geo.move(ear, (sx * 163, -137, CZ + sz * 123), (0, -45 * sx * sz, 0)))
    k = Kit(arts)
    k.turned(
        [(26, 26), (15.4, 44), (14.6, 50), (14.6, END - 10), (13.0, END - 7), (13.0, END - 5)], "lens", "y", 24, z=CZ
    )
    k.turned([(12.4, END - 5), (12.4, END + 2)], "socket", "y", 18, z=CZ)
    k.at(104, -72, CZ + 62, 0, 46, -32).tube(
        [(21, -10), (18, 1.0), (12, 4), (5.4, 7), (4.4, 12)], "blackplastic", "z", 22
    )
    out.append(k.make("bits_tube", m["inside"]))
    return out


def degauss(m, arts):
    """Coil that clears the shadow mask of stray magnetism at every start: wire bundle in black tape round the funnel."""
    k = Kit(arts)
    pts = [(p.x, p.y, p.z) for p in ring(306, 226, 40, -100)]
    k.wire([*pts, pts[0], pts[1]], 5.0, "coil", 8)
    for i in range(0, len(pts), 7):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)])
        d = (b - a).normalized() * 5
        k.wire([a - d, a + d], 5.5, "tapewhite", 8)
    return [k.make("bits_degauss", m["inside"])]


def yoke(m, arts):
    """Deflection yoke: funnel-shaped windings of copper, ferrite ring, plastic rims, clamp on the neck."""
    y0, y1 = YOKE
    k = Kit(arts)
    k.m = Matrix.Translation((0, 0, CZ))

    def ringed(prof, col, n=32):
        rows = [
            k._add(
                [(r * math.cos(math.tau * (i + 0.5) / n), y, r * math.sin(math.tau * (i + 0.5) / n)) for i in range(n)]
            )
            for r, y in prof
        ]
        for a, b in zip(rows, rows[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                q = [a + i, b + i, b + j, a + j]
                k.poly(q if prof[-1][1] > prof[0][1] else q[::-1], col)

    ringed([(47, y0 + 1), (61, y0), (62, y0 + 1), (62, y0 + 6), (60, y0 + 7), (52, y0 + 7)], "tapewhite")
    ringed([(52, y0 + 6), (54, y0 + 10), (51, y0 + 20), (46, y0 + 24)], "copper")
    ringed([(45, y0 + 20), (50, y0 + 21), (43, y1 - 18), (36, y1 - 17)], "ferrite")
    ringed([(36, y1 - 19), (39, y1 - 14), (36, y1 - 9), (30, y1 - 8)], "copper")
    ringed(
        [(26, y1 - 9), (34, y1 - 9), (34, y1 - 5), (24, y1 - 5), (24, y1 + 6), (17, y1 + 6), (16.4, y1 - 2)],
        "tapewhite",
    )
    ringed([(24.2, y1 - 1), (25.6, y1 - 1), (25.6, y1 + 4), (24.2, y1 + 4)], "tincan")
    for q in (90, 210, 330):  # wedges between yoke and funnel
        a = math.radians(q)
        k.turned([(3, y0 - 3), (6, y0), (5, y0 + 3)], "band", "y", 10, x=54 * math.cos(a), z=54 * math.sin(a))
    for i in range(3):  # purity and convergence rings on the same clamp
        tone, y = ("blackplastic", "tapewhite")[i % 2], 84 + 9 * i
        ringed([(15.4, y), (24, y), (24, y + 6), (15.4, y + 6)], tone, 24)
        k.box(5, 5, 9, tone, x=13 - 13 * i, y=y + 3, z=23 if i == 1 else 18)
    k.m = Matrix.Translation((0, y0 + 30, CZ + 48))
    k.box(34, 14, 2, "bakelite")
    for i in range(4):
        k.turned([(1.6, 2), (1.6, 5)], "solder", n=8, x=(i - 1.5) * 8)
    return [k.make("bits_yoke", m["inside"], 30)]
