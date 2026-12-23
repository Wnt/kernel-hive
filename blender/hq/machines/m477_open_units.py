"""Print engine of the M477fdw: toner cartridges and their drawer, transfer belt, laser scanner. Axes and places are those of HP's cross-section (0.25 mm a pixel), widths those of the drawings; estimates are
listed in m477.sources.md, "Inside".
"""

import math

import geo
from machines.ibm5160_boards import Kit
from machines.m477_open_boards import ob, path, ring

TILT = 3.73  # the cartridge row and the upper run of the belt fall towards the front
DRUMS = {"y": 94.5, "m": 16.5, "c": -61.5, "k": -138.8}  # rear to front: yellow, magenta, cyan, black
X0, X1 = -156.0, 130.0  # ends of a cartridge


def run(y):
    """Height of the belt's upper run."""
    return 122.2 + (y - 148.0) * math.tan(math.radians(TILT))


def bar(k, pts, x0, x1, col, cap=None):
    """Profile pts (y, z), clockwise as seen from the right of the printer or not, drawn out along x."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True)) < 0:
        pts = pts[::-1]
    a, b, n = k._add([(x0, *p) for p in pts]), k._add([(x1, *p) for p in pts]), len(pts)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i], col)
    k.poly([a + i for i in reversed(range(n))], cap or col)
    k.poly([b + i for i in range(n)], cap or col)


def gear(k, at, r, x0, x1, col="frost", teeth=28):
    """Moulded gear on an axis along x: toothed rim, web, hub."""
    y, z = at
    k.at(0, y, z)
    pts = []
    for i in range(teeth):
        for t, q in ((0.0, r - 1.6), (0.28, r - 1.6), (0.42, r), (0.72, r)):
            a = math.tau * (i + t) / teeth
            pts.append((q * math.cos(a), q * math.sin(a)))
    bar(k, pts, x0, x1, col)
    s = 1 if x1 > x0 else -1
    k.tube(
        [
            (r * 0.72, x1),
            (r * 0.72, x1 + s * 0.02),
            (r * 0.66, x1 - s * 0.6),
            (r * 0.3, x1 - s * 0.6),
            (r * 0.3, x1 + s * 1.2),
            (0.12 * r + 1, x1 + s * 1.2, "bright"),
        ],
        col,
        "x",
        20,
    )
    k.at()


# --- what the visitor changes ------------------------------------------------


def cartridge(m, arts, key):
    k = Kit(arts["in"])
    y = DRUMS[key]
    k.at(0, y, run(y) + 10.7, 0, 0, TILT)
    arc = [(11.8 * math.cos(math.radians(a)), 11.8 * math.sin(math.radians(a))) for a in range(230, -51, -20)]
    body = [
        (-27, -5),
        (-24, -9),
        *arc,
        (39, -9),
        (42, -5),
        (42, 36),
        (38, 42),
        (13, 42.5),
        (11, 33),
        (2, 32),
        (0, 40.5),
        (-22, 42.5),
        (-27, 37),
    ]
    bar(k, body, X0 + 7, X1 - 7, "softblack")
    cheek = [(-28, -6), (-25, -9.8), (39, -9.8), (43, -5), (43, 30), (36, 41), (12, 41), (4, 38), (-22, 41), (-28, 36)]
    bar(k, cheek, X0, X0 + 7, "black")
    bar(k, cheek, X1 - 7, X1, "black")
    k.tube([(9.4, X0 + 7.5), (10.0, X0 + 8), (10.0, X1 - 8), (9.4, X1 - 7.5)], "drum", "x", 28)
    for x0, x1 in ((X0 - 2, X0), (X1, X1 + 2)):  # ends of the drum shaft
        k.tube([(6.5, x0), (6.5, x1)], "darkgrey", "x", 16)
    # grip in the trough, ribs along both rims
    k.box(74, 6, 12, "softblack", -13, 6.5, 31, taper=0.5)
    for i in range(12):
        k.box(1.2, 6.6, 0.8, "darkgrey", -46 + i * 6, 6.5, 43)
    for i in range(15):
        x = X0 + 18 + i * 18
        k.box(1.4, 24, 1.0, "black", x, 26, 41.6)
        k.box(1.4, 0.8, 30, "black", x, -27.4, 2)
        k.box(1.4, 0.8, 30, "black", x, 42.3, 2)
    for name, x in (
        ("tonerleft", -94),
        ("tonerright", 61),
    ):  # dark labels on both sides of the grip, on the sloping rim
        n = len(k.v)
        k.label(name, 58, 13.4, x, 0, 0)
        for i in range(n, len(k.v)):
            v = k.v[i]
            dx, dy = v.x, -11.0 + (v.y - y) / math.cos(math.radians(TILT))
            k.v[i] = k.m @ geo.Vector((dx, dy, 42.65 - (dy + 22) * 2.0 / 22 - 0.02))
    if key != "k":  # HP's black one shows no coloured tab
        k.box(12, 7, 2.0, "toner" + key, X1 - 13, -13, 41.0, taper=0.5)
    k.box(8, 8, 1.6, "white", X1 - 17, 36, 41.4)  # memory chip in its window
    k.box(4, 4, 1.6, "black", X1 - 17, 36, 42.2)
    return [ob(k, m, "cartridge")]


def drawer(m, arts):
    """Black frame that carries the four cartridges, violet handle in its front bar."""
    k = Kit(arts["in"])
    k.at(0, 0, run(0), 0, 0, TILT)
    top = [(-172, 34)]
    for key in "kcmy":
        c = DRUMS[key] + 7
        top += [
            (c - 17, 34),
            *((c + 14 * math.cos(a), 34 - 13 * math.sin(a)) for a in (math.pi - math.pi * i / 8 for i in range(9))),
            (c + 17, 34),
        ]
    side = [(-172, 2), (139, 2), (139, 34), *top[::-1][1:]]
    for x0, x1 in ((-162, -159), (133, 136)):
        bar(k, side, x0, x1, "black")
        bar(k, [(-172, 2), (139, 2), (139, 6), (-172, 6)], *((x0, x0 + 9) if x0 < 0 else (x1 - 9, x1)), "black")
    for i in range(5):  # cross bars, each with a sloped face
        u = DRUMS["k"] - 31 if i == 0 else list(DRUMS.values())[::-1][i - 1] + (43.6 if i < 4 else 43.4)
        e = 4.4 if i < 4 else 1.4
        bar(k, [(u, 5), (u + e, 5), (u + e, 30), (u + e * 0.4, 33), (u, 30)], -160, 134, "softblack")
    for key in "kcmy":  # guides of the drum shafts, contact block at the right rear
        u = DRUMS[key]
        for x in (-158.4, 131.4):
            k.box(2.0, 3, 16, "darkgrey", x, u - 14, 8)
        k.box(3.0, 11, 8, "white", 131.6, u + 33, 24)
    bar(k, [(-187, 2), (-172, 2), (-172, 40), (-176, 46), (-187, 43)], -162, 136, "softblack")
    k.box(96, 1.4, 34, "black", -13, -187.4, 5)
    bar(
        k,
        [
            (-201, 15),
            (-198, 12),
            (-187.5, 12),
            (-187.5, 17),
            (-196, 18),
            (-196, 36),
            (-187.5, 38),
            (-187.5, 42),
            (-197, 41),
            (-201, 37),
        ],
        -58,
        32,
        "violet",
    )
    for x in (-59.5, 33.5):
        bar(k, [(-201, 12), (-187, 8), (-187, 43), (-201, 40)], x - 1.5, x + 1.5, "violet")
    return [ob(k, m, "drawer")]


# --- belt, fuser, laser ---------------------------------------------------------


def hull(pts):
    pts = sorted(set(pts))

    def half(q):
        out = []
        for p in q:
            while (
                len(out) > 1
                and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])
                <= 0
            ):
                out.pop()
            out.append(p)
        return out[:-1]

    return half(pts) + half(pts[::-1])


def belt(m, arts):
    loop = hull(
        [
            (round(a, 3), round(b, 3))
            for c in ((148, 110, 12), (-169.5, 91.8, 10), (137.5, 91.5, 8))
            for a, b in ring(*c, 40)
        ]
    )
    out = [geo.prism("belt", loop, "x", -147, 119, m["belt"])]
    side = [
        (-181, 84),
        (-176, 81.5),
        (128, 83),
        (142, 84),
        (158, 98),
        (161, 112),
        (156, 122),
        (140, 120.5),
        (-178, run(-178) - 1),
        (-182, 97),
    ]
    for x0, x1 in ((-153, -151.4), (123.4, 125)):
        p = geo.prism("beltside", side, "x", x0, x1, m["steel"])
        tools = [
            geo.cylinder("c", r, x0 - 1, x1 + 1, "x", None, (y, z), 16)
            for y, z, r in ((-140, 92, 4), (-100, 93, 2.4), (-40, 96, 5), (20, 100, 2.4), (60, 101, 4), (104, 104, 5))
        ]
        tools += [geo.box("c", (4, 22, 5), ((x0 + x1) / 2, y, z), None, 0) for y, z in ((-75, 89), (-8, 100), (82, 90))]
        geo.cut(p, tools)
        out.append(p)
    top = geo.box("beltplate", (274, 18, 1.2), (-14, 151.5, 123.2), m["steel"], 0.3, 1)
    lip = geo.box("beltplate", (274, 1.2, 7), (-14, 160.2, 117.4), m["steel"], 0.3, 1)
    geo.cut(
        top,
        [
            geo.box("c", (w, 4, 6), (x, 152, 121), None, 0)
            for x, w in ((-120, 10), (-60, 5), (-48, 5), (30, 8), (92, 10))
        ],
    )
    out += [top, lip]
    k = Kit(arts["in"])
    for x in (-88, 60):
        k.at(x, 152, 124.4).screw(2.6)
    k.at(98, 150, 124.46).label("belt", 24, 8)
    for y, r, z in ((-169.5, 5, 91.8), (148, 6, 110), (137.5, 4, 91.5)):
        k.at(0, y, z).tube([(r, -157), (r, 129)], "darkgrey", "x", 14)
    gear(k, (148, 110), 14.5, 125.2, 130.5, "frost", 32)
    for x0, x1 in ((-158, -153.2), (125.2, 131)):  # black end pieces, contact springs of the four transfer pads
        bar(k.at(), [(-184, 86), (-160, 84), (-158, 100), (-180, 101)], x0, x1, "black")
        for key, y in DRUMS.items():
            if key != "y" or x0 < 0:
                bar(k.at(), [(y - 9, 88), (y + 9, 88), (y + 6, 104), (y - 6, 103)], x0, x1 - 1.2, "black")
                k.at((x0 + x1) / 2, y, 96).box(6.2, 5, 3, "white")
    return [*out, ob(k, m, "belt")]


LASER = [
    (114, 221.7),
    (91, 230.7),
    (64.5, 229.3),
    (15.2, 246),
    (-95, 239.5),
    (-98.2, 225.5),
    (-163.3, 221),
    (-166, 204),
    (-165.8, 194.5),
    (-94.8, 198.3),
    (-94, 191.6),
    (114, 207.6),
]


def laser(m, arts):
    """Closed black box over the cartridges; four beams leave it through glass strips underneath."""
    k = Kit(arts["in"])
    L, R = -149.0, 121.0
    bar(k, LASER, L, R, "softblack")

    def lid(y):
        for (a, za), (b, zb) in zip(LASER[:7], LASER[1:7], strict=False):
            if b <= y <= a:
                return zb + (za - zb) * (y - b) / (a - b)
        return 221.0

    slope = math.degrees(math.atan2(6.5, 110.2))
    k.at(-20, -40, lid(-40) + 0.1, 0, 0, slope).box(66, 44, 1.6, "black")
    k.at(58, -20, lid(-20) + 1.0, 0, 0, slope).label("laser", 56, 26)
    for x, y, w, d, h in (
        (-96, -50, 24, 18, 2.4),
        (-60, -76, 90, 3, 5),
        (-108, -8, 8, 18, 6),
        (72, -66, 28, 16, 3),
        (104, -4, 18, 22, 3),
        (-124, -20, 5, 80, 3),
        (110, -62, 5, 50, 3),
    ):
        k.at(x, y, lid(y) - 1, 0, 0, slope).box(w, d, h + 1, "black", taper=0.4)
    for x in range(-130, 110, 24):  # stiffening ribs on the sloping rear and the low front
        k.at(x, 40, lid(40) - 0.4, 0, 0, -18.7).box(1.6, 44, 2.0, "black")
        k.at(x, -130, lid(-130) - 0.4, 0, 0, 3.9).box(1.6, 52, 2.0, "black")
    for x, y in ((-140, 78), (112, 78), (-140, -90), (112, -90), (-130, -152), (102, -152)):
        k.at(x, y, lid(y)).tube([(5.5, -2), (5.5, 2.4), (5.0, 2.8)], "black", "z", 14)
        k.at(x, y, lid(y) + 2.8).screw(2.6)
    for y in (-12, 74):  # caps of the mirror motor and of an adjusting hole
        k.at(-10, y, lid(y) - 0.4).tube([(5, 0), (5, 1.4), (4, 1.8)], "darkgrey", "z", 16)
    for y in DRUMS.values():
        z = 207.6 + (y - 114) * 16 / 208 if y > -94 else 196.0
        k.at(-14, y + 3, z - 0.9, 0, 0, 4.4 if y > -94 else 3).box(232, 7, 1.4, "glass", floor=True)
    # laser board on the left wall with its two flat-cable sockets
    bar(k.at(), [(-86, 200), (40, 209), (40, 232), (-86, 229)], L - 1.8, L - 0.2, "darkgreen")
    for y in (-62, 14):
        k.at(L - 3.6, y, 213).box(3.6, 26, 5, "socket")
    for i, y in enumerate((-40, -28, -8, 28)):
        k.at(L - 2.6, y, 216).box(1.6, 6 + i % 2 * 3, 6, "chip")
    k.at()
    for i, c in enumerate(("wwhite", "wgrey", "wgrey")):
        k.wire(
            path([(L + 10, -162, 223 + i), (-60, -160, 224 + i), (30, -161, 223.5 + i), (100, -158, 224 + i)], 4),
            0.6,
            c,
            5,
        )
    return [ob(k, m, "laser")]


# --- right side -------------------------------------------------------------------
