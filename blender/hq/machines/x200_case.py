"""ThinkPad X200, lower half: case with its bottom, palm rest, covers and battery.

Machine frame, lid shut: X from the machine's left (-147.5) to its right, Y -105 front to 105 rear, z 0 at the rim
that the lid meets. Underside places were measured in a straightened photo as u from the machine's right-hand side
and v from the rear edge: UV(u, v) turns them round.
"""

import math

import geo
import ports as std

from machines import x200_ports as port
from machines.x200_keys import XY
from parts import mark, wide

HW, HD = 147.5, 105.0
FLOOR, HUMP = -18.4, -22.6
R, UP = (-1, 0, 0), (0, 1, 0)  # reading directions of the underside


def UV(u, v):
    return HW - u, HD - v


# (Y, z) round the side, from the front rim over the nose and along the floor to the rear; the second pair is the
# direction a point gives way in when the section rounds off towards the two sides
SIDE = [((-94.0, 0.0), (0.5, 0)), ((-97.4, -0.7), (0.6, 0)), ((-99.9, -2.2), (0.8, 0)), ((-101.5, -4.0), (0.9, 0)), ((-102.2, -5.0), (1, 0)), ((-101.4, -6.6), (0.9, 0.2)), ((-98.0, -9.4), (0.6, 0.6)), ((-91.0, -13.6), (0.3, 0.9)),
        ((-80.0, -16.6), (0, 1)), ((-68.0, -18.0), (0, 1)), ((-60.0, FLOOR), (0, 1)), ((0.0, FLOOR), (0, 1)), ((60.0, FLOOR), (0, 1)), ((102.6, FLOOR), (-0.5, 1)), ((105.0, -16.0), (-1, 0)),
        ((105.0, -0.6), (-1, 0)), ((104.4, 0.0), (-1, 0)), ((0.0, 0.0), (0, 0)), ((-60.0, 0.0), (0, 0))]  # fmt: skip


def floor(v):
    """Height of the bottom at v, and its slope: the floor curves up towards the front edge."""
    y = HD - v
    line = [p for p, _ in SIDE[5:12]]
    for (y0, z0), (y1, z1) in zip(line, line[1:], strict=False):
        if y0 <= y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0), (z1 - z0) / (y1 - y0)
    return FLOOR, 0.0


def nose(u, w, s0, s1, depth, up=0.0, down=0.0):
    """A cutter `depth` deep into the front slope, s0 to s1 mm down from the seam under the palm rest.

    `up` and `down` widen it inside, so that no wall of a slot catches the light."""
    line, s, inner, outer = [(-102.2, -4.65), (-101.4, -6.6), (-98.0, -9.4), (-91.0, -13.6)], 0.0, [], []
    for (y0, z0), (y1, z1) in zip(line, line[1:], strict=False):
        n = math.hypot(y1 - y0, z1 - z0)
        dy, dz = (y1 - y0) / n, (z1 - z0) / n
        a, b = max(s0, s), min(s1, s + n)
        if a < b:
            for q in (a, b) if b == s1 else (a,):
                y, z = y0 + dy * (q - s), z0 + dz * (q - s)
                t = -up if q == s0 else down if q == s1 else 0.0
                inner.append((y - dz * depth + dy * t, z + dy * depth + dz * t))
                outer.append((y + dz * 0.6, z - dy * 0.6))
        s += n
    return geo.prism("c", inner + outer[::-1], "x", HW - u - w / 2, HW - u + w / 2, None)


def body(name, mat, ends=5):
    """The block both halves are sawn from: the side view drawn along X, rounded off at the two sides."""
    r = 4.0
    xs = [(HW - r + r * math.sin(a), r * (1 - math.cos(a))) for a in (math.pi / 2 * i / ends for i in range(ends + 1))]
    loops = []
    for x, k in [(-x, k) for x, k in reversed(xs)] + xs:
        loops.append(geo.yz([(y + dy * k * 1.25, z + dz * k * 0.45) for (y, z), (dy, dz) in SIDE], x))
    return geo.loft(name, loops, mat)


def cutter(x0, x1, y0, y1, z0, z1, r=0.0):
    if r:
        return geo.prism("c", geo.rrect(x1 - x0, y1 - y0, r, 3, (x0 + x1) / 2, (y0 + y1) / 2), "z", z0, z1, None)
    return geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def uvcut(u, v, w, h, z, depth, r=0.0):
    x, y = UV(u, v)
    return cutter(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z - 0.5, z + depth, r)


def slots():
    """Every air slot of the floor as (u, v, width, height, z of the surface)."""
    out = []

    def block(us, v0, v1, n, w=5.6, h=1.3, z=FLOOR):
        out.extend((u, v0 + (v1 - v0) * i / (n - 1), w, h, z) for u in us for i in range(n))

    block((29.0, 36.2), 129.0, 144.0, 6)
    block((29.0, 36.2), 155.0, 203.0, 18)
    block((43.4,), 191.0, 203.0, 5)
    block([68.4 + 6.4 * i for i in range(7)], 191.6, 199.6, 3, 4.6, 1.8)
    block([147.0 + 7.3 * i for i in range(5)], 188.6, 200.0, 5)
    block([237.0 + 7.5 * i for i in range(7)], 148.6, 159.6, 5, 5.7, 1.2)
    block((270.6, 278.2), 36.6, 58.6, 9, 5.6, 1.2, HUMP)
    return out


HOLES = [
    (56, 130, 3.0),
    (5.6, 145, 3.0),
    (117.6, 102, 2.4),
    (246, 73, 3.1),
    (267, 134, 3.1),
    (281, 117, 3.1),
]  # open wells
SCREWS = [(5.8, 43), (6.6, 200), (112, 198), (210, 192), (284, 102)]
DRAINS = [(29.5, 149.4, 7.6, 3.6), (267, 141, 7.8, 4.0), (201, 185, 7.6, 3.5)]
MEM = (121.0, 87.0, 211.0, 170.0)  # memory cover: u0, v0, u1, v1
HDD = (-15.5, 58.8, -4.4, -17.0)  # hard-disk cover on the right side: Y0, Y1, z top, z bottom


def shells(m):
    """(case, palm rest, tools for the covers): hollow, open where keyboard, battery and covers go."""
    k = m["black"]
    solid = body("shell", k)
    X0, X1 = -HW + 0.4, -72.5
    pl = [(X1 + 2.4, 104.4), (X0, 104.4), (X0, 34.0), (X1 + 2.4, 34.0)]
    lo = [(X1 - 0.6, 102.4), (X0 + 4.4, 102.4), (X0 + 4.4, 44.0), (X1 - 0.6, 44.0)]
    mid = [(X1 + 1.2, 103.6), (X0 + 0.7, 103.6), (X0 + 0.7, 38.0), (X1 + 1.2, 38.0)]
    hump = geo.loft("hump", [geo.xy(pl, -17.9), geo.xy(mid, FLOOR - 0.9), geo.xy(lo, HUMP)], k)
    geo.bevel(hump, 1.1, 2, 20)
    # keyboard opening, straight down through the deck
    p = [(-0.9, -30.0), (18.1, -30.0), (18.1, -32.2), (176.5, -32.2), (176.5, -27.8), (286.6, -27.8), (286.6, 99.4), (231.2, 99.4), (231.2, 96.4), (158.0, 96.4),
         (158.0, 119.4), (96.0, 119.4), (96.0, 96.4), (-0.9, 96.4)]  # fmt: skip
    geo.cut(solid, [geo.prism("c", [XY(*q) for q in p], "z", -7.0, 2, None)])
    # shallow field round the TrackPoint buttons, and the step behind the keyboard
    a, b = XY(91.6, 0)[0], XY(162.6, 0)[0]
    geo.cut(solid, [cutter(a, b, 61 - 127.4, 61 - 100, -0.45, 2, 3.0), cutter(-143.6, 143.6, 92.2, 101.4, -1.7, 2)])
    # finger scoops in front of the three lower arrow keys, sloping down to them
    scoop = []
    for z, deep in ((2.0, 1.0), (0.0, 1.0), (-0.7, 0.86), (-1.9, 0.42)):
        q = [(231.2, 98.0)]
        for i in range(3):
            q += [
                (231.2 + 18.47 * (i + t / 6), 99.4 + (1.5 + 3.3 * math.sin(math.pi * t / 6) ** 0.8) * deep)
                for t in range(7)
            ]
        scoop.append(geo.xy([XY(*p) for p in [*q, (286.6, 98.0)]], z))
    geo.cut(solid, [geo.loft("c", scoop, None)])
    # inside: main room, fan room
    p = [(-91.0, -6.7), (-91.0, -10.8), (-80.0, -14.4), (-62.0, -16.0), (64.0, -16.0), (64.0, -6.7)]
    geo.cut(solid, [geo.prism("c", p, "x", 2.2 - HW, HW - 2.2, None)], m["dark"])
    geo.cut(solid, [cutter(2.2 - HW, -74.5, 63.0, 102.6, -17.7, -6.7)], m["dark"])
    # battery bay from the rear and below; its roof steps down where the keyboard lies over it
    x0, x1 = UV(219.8, 0)[0], UV(10.6, 0)[0]
    p = [(66.6, -40), (120, -40), (120, -2.7), (94.4, -2.7), (94.4, -7.3), (66.6, -7.3)]
    geo.cut(solid, [geo.prism("c", p, "x", x0, x1, None)], m["dark"])
    geo.cut(
        solid,
        [cutter(x0, UV(109.4, 0)[0], 52.8, 67, -40, -16.6), cutter(UV(108.6, 0)[0], x1, 58.6, 67, -40, -16.6)],
        m["dark"],
    )
    geo.cut(solid, [cutter(-136, 136, -91, -39, -7.2, -2.55, 4)], m["dark"])  # hollow under the palm rest
    # palm rest: everything in front of the keyboard above a line round the front edge
    side = [(-112, -4.3), (-99.6, -4.3), (-97.0, -2.6), (None, -2.6), (None, 4), (-112, 4)]

    def saw(off):
        def lp(x, back):
            return geo.yz(
                [
                    ((back if y is None else y) + (off if y is None else 0), z - (0.35 * off if z < 0 else 0))
                    for y, z in side
                ],
                x,
            )

        return geo.loft("saw", [lp(-160, -32.0), lp(0, -32.0), lp(0.2, -20.0), lp(160, -20.0)], None)

    other = solid.copy()
    other.data = solid.data.copy()
    geo.bpy.context.collection.objects.link(other)
    _, palm = geo.part(other, saw(0.0), m["dark"])
    geo.bpy.data.objects.remove(other)
    geo.cut(solid, [saw(0.35)], m["dark"])
    palm.name = "palmrest"
    for ob in (solid, palm, hump):
        geo.shade(ob, math.radians(24))
    return solid, palm, hump


def openings(case, palm, hump, m):
    """Cut the covers' openings, wells, slots and the port holes."""
    void = m["void"]
    x1, y1 = UV(MEM[0], MEM[1])
    x0, y0 = UV(MEM[2], MEM[3])
    geo.cut(case, [cutter(x0, x1, y0, y1, FLOOR - 1, FLOOR + 1.1, 3.6)], m["dark"])
    geo.cut(case, [cutter(x0 + 3, x1 - 3, y0 + 3, y1 - 3, FLOOR - 1, FLOOR + 4, 2)], m["dark"])
    geo.cut(
        case,
        [
            geo.box(
                "c",
                (6.6, HDD[1] - HDD[0] + 0.5, HDD[2] - HDD[3] + 0.4),
                (HW, (HDD[0] + HDD[1]) / 2, HDD[3] - 0.2),
                None,
                0,
            )
        ],
        m["dark"],
    )
    geo.cut(
        case, [geo.box("c", (24, HDD[1] - HDD[0] - 7, 8.4), (HW - 9, (HDD[0] + HDD[1]) / 2, -15.6), None, 0)], m["dark"]
    )
    geo.cut(case, [uvcut(u, v, w, h, floor(v)[0], 1.4) for u, v, w, h, z in slots() if z == FLOOR], void)
    geo.cut(
        hump,
        [uvcut(u, v, w, h, z, 1.6) for u, v, w, h, z in slots() if z == HUMP]
        + [geo.cylinder("c", 3.1, HUMP - 1, HUMP + 3, "z", None, UV(246, 73), 18)],
        void,
    )
    wells = [geo.cylinder("c", r, FLOOR - 1, FLOOR + 1.7, "z", None, UV(u, v), 18) for u, v, r in HOLES if u != 246]
    wells += [uvcut(u, v, w, h, floor(v)[0] - 0.8, 2.4, 0.6) for u, v, w, h in DRAINS]
    wells += [uvcut(120.5, 79, 6.2, 7.6, FLOOR, 1.6, 0.6), uvcut(216.6, 67, 5.2, 7.2, FLOOR, 1.6, 0.4)]
    wells += [
        geo.cylinder("c", 3.5, FLOOR - 3, floor(v)[0] + 1.3 + 2.0 * abs(floor(v)[1]), "z", None, UV(u, v), 20)
        for u, v in SCREWS
    ]
    geo.cut(case, wells, void)
    geo.cut(case, [uvcut(187.5, 74.5, 51.4, 11.4, FLOOR, 1.7, 0.8)], m["dark"])
    # low on the front slope: two rows of seven closed air slots, and two shallow recesses with a slit across
    pocket = [nose(133 + 7.6 * i + 2.8, 5.8, 4.0, 5.1, 2.4, 1.2, 1.2) for i in range(7)]
    pocket += [nose(229 + 7.6 * i + 2.8, 5.8, 4.0, 5.1, 2.4, 1.2, 1.2) for i in range(7)]
    geo.cut(case, [nose(u, 10.2, 1.7, 7.2, 0.7) for u in (105.5, 203.4)], m["black"])
    geo.cut(case, pocket + [nose(u, 9.6, 2.2, 2.75, 2.2, 0.0, 1.2) for u in (105.5, 203.4)], void)
    # palm rest: two latch holes, finger-print window
    geo.cut(
        palm, [cutter(xc - 4.6, xc + 4.6, -101.0, -97.0, -2.6, 2) for xc in (XY(68.5, 0)[0], XY(218.5, 0)[0])], void
    )
    X, Y = XY(186, 123.5)
    track = [
        geo.yz([(Y - 10.5, 0.02), (Y - 3.0, z), (Y + 3.0, z), (Y + 9.0, 0.02), (Y + 9.0, 2), (Y - 10.5, 2)], X + x)
        for x, z in ((-9.8, 0.02), (-7.3, -0.6), (7.3, -0.6), (9.8, 0.02))
    ]
    dimple = [
        geo.xy([(X + r * math.cos(math.pi * i / 10), Y + 12 + r * math.sin(math.pi * i / 10)) for i in range(20)], z)
        for r, z in ((1.3, -0.45), (2.2, -0.25), (2.9, 0.03), (2.9, 1))
    ]
    # the finger's track over the reader, its sides sloping, and the round dimple above it
    geo.cut(palm, [geo.loft("c", track, None), geo.loft("c", dimple, None)])
    geo.cut(palm, [cutter(X - 7.1, X + 7.1, Y - 2.9, Y + 2.9, -1.0, 2)], m["dark"])
    port.holes(case, palm, m)
    geo.cut(hump, port.hump_cuts(), void)
    for ob in (case, palm, hump):
        geo.shade(ob, math.radians(24))


def screw(m, arts, x, y, z, r=2.7):
    head = [
        geo.xy([(x + q * math.cos(a), y + q * math.sin(a)) for a in (i * math.pi / 8 for i in range(16))], h)
        for q, h in ((r, z + 1.0), (r, z + 0.2), (r - 0.5, z))
    ]
    return [
        geo.loft("screw", head, m["rubber"], False),
        geo.decal("d_cross", r * 1.5, r * 1.5, (x, y, z - 0.05), R, UP, m["decal"], arts["cross"][0]),
    ]


def foot(m, u, v, w, h, top, low):
    x, y = UV(u, v)
    z, t = low + 1.0, 1.0
    a = geo.loft(
        "foot",
        [
            geo.xy(geo.rrect(w, h, w * 0.42, 4, x, y), top),
            geo.xy(geo.rrect(w, h, w * 0.42, 4, x, y), z - t + 0.4),
            geo.xy(geo.rrect(w - 1.2, h - 1.2, w * 0.36, 4, x, y), z - t),
        ],
        m["rubber"],
        False,
    )
    b = geo.loft(
        "foot",
        [geo.xy(geo.rrect(w * 0.5, h * 0.42, 0.6, 2, x, y), z - t - q) for q in (-0.1, 0.35)],
        m["rubber"],
        False,
    )
    return [a, b]


def bottom(m, arts):
    """Feet, labels, screw heads and symbols of the underside."""
    k, out = m["black"], []
    out += foot(m, 10, 185, 9.4, 22, -13.4, -18.4) + foot(m, 284.4, 184, 9.4, 22, -13.4, -18.4)
    x, y = UV(280, 17.5)
    out.append(
        geo.loft(
            "foot", [geo.xy(geo.rrect(10, 25.6, 3.4, 4, x, y), z) for z in (HUMP + 0.5, HUMP - 0.6)], m["rubber"], False
        )
    )
    for dy in (-8, 0, 8):
        out.append(geo.box("foot", (9.0, 6.6, 1.8), (x, y + dy, HUMP - 1.9), m["rubber"], 0.9, 2))
    x, y = UV(5, 14)  # tall ribbed foot under the right rear corner
    out.append(geo.box("foot", (7.2, 27.4, 7.4), (x, y, -24.3), m["rubber"], 1.4, 2))
    for i in range(6):
        out.append(geo.box("foot", (5.2, 0.7, 0.5), (x, y - 9 + i * 3.6, -24.5), m["dark"], 0, 1))
    pad = [
        geo.xy(geo.rrect(60 - 2 * i, 23 - 2 * i, 2.5, 3, *UV(88, 177)), z)
        for i, z in ((0, lambda x, y: floor(HD - y)[0] + 0.7), (0.3, -17.3), (1.4, -18.3))
    ]
    out.append(geo.loft("pad", pad, k, False))
    plinth = [
        geo.xy(geo.rrect(63 - 2 * i, 50 - 2 * i, 2.5, 3, *UV(258.5, 98.5)), z)
        for i, z in ((0, FLOOR + 1), (1.0, FLOOR - 0.9), (2.0, FLOOR - 1.4))
    ]
    ob = geo.loft("plinth", plinth, k)
    geo.cut(
        ob,
        [
            geo.cylinder("c", r, FLOOR - 4, FLOOR + 3, "z", None, UV(u, v), 20)
            for u, v, r in ((284, 102, 3.6), (281, 117, 3.2))
        ],
    )
    out.append(ob)
    for u, v in SCREWS:
        out += screw(m, arts, *UV(u, v), floor(v)[0] + 0.25 + 2.0 * abs(floor(v)[1]))
    for u in (6, 275):  # hinge screws in the rear face
        out += std.screw(m, arts, HW - u, -8.0, HD - 0.35, 2.4, 0.7)
    # printed sheets
    e = 0.12
    for n, u0, v0, w, h in (
        ("rating", 6.4, 49.6, 63, 27),
        ("warning", 69.6, 49.6, 35, 27),
        ("recycling", 40.6, 76.8, 64, 40),
    ):
        x, y = UV(u0 + w / 2, v0 + h / 2)
        out.append(geo.box("sheet", (w, h, 0.3), (x, y, FLOOR - 0.2), m["label"], 0.12, 1))
        out.append(geo.decal("p_" + n, w - 0.3, h - 0.3, (x, y, FLOOR - 0.2 - 0.04), R, UP, m["plate"], arts[n][0]))
    z = FLOOR - 1.4 - e
    for n, u0, v0, w, h in (
        ("typeplate", 228, 82, 54, 15),
        ("strip1", 228, 97.4, 30, 5),
        ("strip2", 228, 102.8, 37, 6.4),
    ):
        x, y = UV(u0 + w / 2, v0 + h / 2)
        out.append(geo.decal("p_" + n, w, h, (x, y, z), R, UP, m["plate"], arts[n][0]))
    z = FLOOR - e

    def sym(n, u, v, h=2.8):
        z, t = floor(v)
        out.append(mark(m, arts, n, h, (*UV(u, v), z - 0.2 * (1 + abs(t))), R, (0, 1, t)))

    out.append(wide(m, arts, "tx", 31, (*UV(89, 157), z), R, UP))
    for n, u, v in (
        ("i_sk", 66.4, 130),
        ("i_s", 14.2, 145),
        ("i_s", 14.8, 200),
        ("i_s", 120.2, 198),
        ("i_s", 218.4, 192),
        ("i_skl", 108.4, 102),
        ("i_skl", 157, 57),
        ("i_sl", 258.6, 134),
        ("i_skl", 254, 78.6),
    ):
        sym(n, u, v, 2.6)
    sym("dockmark", 153.6, 73, 5)
    for u, v in ((21.4, 151), (258.4, 143), (192.6, 187)):
        sym("drop", u, v, 6)
    for u, v, w, h in ((184, 60, 5.4, 4.2), (147, 69.6, 5.8, 4.2), (218, 94.4, 3.8, 5.8)):
        x, y = UV(u, v)
        out.append(geo.box("pad", (w, h, 0.3), (x, y, FLOOR - 0.12), m["silver"], 0, 1))
    # docking connector: frame, tongue with two rows of contacts, guide posts
    x, y = UV(187.5, 74.5)
    out.append(geo.box("dock", (40, 6.8, 1.6), (x, y, FLOOR + 0.2), m["socket"], 0.4, 1))
    out.append(geo.box("dock", (36, 1.6, 0.5), (x, y, FLOOR - 0.2), m["dark"], 0.2, 1))
    for f in (-1, 1):
        out.append(geo.box("dock", (36, 0.8, 0.3), (x, y + f * 1.9, FLOOR + 0.02), m["grey"], 0, 1))
        out.append(geo.box("dock", (3.4, 9, 1.6), (x + f * 22.6, y, FLOOR + 0.15), m["socket"], 0.5, 1))
        for i in range(7):
            out.append(geo.box("dock", (1.4, 1.0, 0.7), (x - 18 + i * 6, y + f * 4.6, FLOOR - 0.1), m["grey"], 0, 1))
    return out


def memory_cover(m, arts):
    x1, y1 = UV(MEM[0] + 0.4, MEM[1] + 0.4)
    x0, y0 = UV(MEM[2] - 0.4, MEM[3] - 0.4)
    ob = geo.prism(
        "cover", geo.rrect(x1 - x0, y1 - y0, 3.4, 4, (x0 + x1) / 2, (y0 + y1) / 2), "z", FLOOR, FLOOR + 1.0, m["black"]
    )
    cuts = [uvcut(u, 98 + 3.9 * i, 5.2, 1.3, FLOOR, 0.7) for u in (131.2, 138.6) for i in range(5)] + [
        uvcut(151.8 + 8.7 * i, 162, 6.2, 1.2, FLOOR, 0.7) for i in range(7)
    ]
    cuts += [geo.prism("c", geo.rrect(8.4, 5.8, 2.8, 5, *UV(165, 87.0)), "z", FLOOR - 1, FLOOR + 0.8, None)]
    cuts += [geo.cylinder("c", 2.6, FLOOR - 1, FLOOR + 0.6, "z", None, UV(u, 91.6), 18) for u in (131, 201)]
    geo.cut(ob, cuts, m["void"])
    out = [ob]
    for u in (131, 201):
        out += screw(m, arts, *UV(u, 91.6), FLOOR + 0.1, 2.2)
    for u in (134.6, 204.6):
        out.append(mark(m, arts, "i_s", 2.6, (*UV(u, 83.6), FLOOR - 0.12), R, UP))
    return out


def hdd_cover(m):
    ob = geo.box(
        "hddc",
        (1.7, HDD[1] - HDD[0] - 0.4, HDD[2] - HDD[3] - 0.5),
        (HW - 0.85 - 0.05, (HDD[0] + HDD[1]) / 2, HDD[3] + 0.2),
        m["black"],
        0.5,
        2,
    )
    lip = geo.box(
        "hddc",
        (4.6, HDD[1] - HDD[0] - 0.4, 1.5),
        (HW - 2.6, (HDD[0] + HDD[1]) / 2, HDD[3] + 0.2 - 0.6),
        m["socket"],
        0.5,
        2,
    )
    return [ob, lip]


def hinges(m):
    """Two metal knuckles screwed to the case; they stay upright when the lid moves."""
    out = []
    for x0, x1 in ((14.7, 23.3), (273.7, 281.3)):
        p = [
            (97.7, -2.0),
            (104.6, -2.0),
            (104.9, 6.0),
            (104.4, 8.6),
            (102.6, 10.3),
            (100.4, 10.6),
            (98.9, 10.3),
            (97.7, 9.0),
            (97.2, 5.0),
        ]
        ob = geo.prism("hinge", p, "x", x0 - HW, x1 - HW, m["metal"], 0.5, 2)
        geo.shade(ob, math.radians(30))
        out.append(ob)
    # bright plate on the ledge outside the right-hand hinge
    out.append(geo.box("hingeplate", (9.2, 4.4, 0.6), (138.7, 98.8, -1.9), m["metal"], 0.15, 1))
    return out


def deck(m, arts):
    """Finger-print reader and badge on the palm rest."""
    X, Y = XY(186, 123.5)
    out = []
    ring = [
        geo.xy(geo.rrect(w, h, 0.5, 2, X, Y), z)
        for w, h, z in (
            (14.1, 5.7, -1.0),
            (14.1, 5.7, -0.55),
            (13.9, 5.5, -0.48),
            (13.5, 5.1, -0.48),
            (13.4, 5.0, -0.9),
        )
    ]
    out.append(geo.loft("finger", ring, m["brass"], False, False))
    for f in (-1, 1):  # gilt contact strips along both long sides
        out.append(geo.box("finger", (12.6, 0.75, 0.3), (X, Y + f * 1.95, -0.86), m["gold"], 0.1, 1))
    out.append(geo.box("finger", (13.0, 4.6, 0.4), (X, Y, -1.1), m["dark"], 0, 1))
    out.append(geo.box("finger", (11.4, 2.5, 0.3), (X, Y, -0.9), m["sensor"], 0.1, 1))
    out.append(geo.prism("finger", [(X - 1.0, Y + 5.3), (X, Y + 3.9), (X + 1.0, Y + 5.3)], "z", -0.6, -0.2, m["dark"]))
    X, Y = XY(262.4, 136.4)
    a = math.radians(38)
    out.append(
        geo.decal(
            "d_badge",
            28.4,
            11.6,
            (X, Y, 0.06),
            (math.cos(a), math.sin(a), 0),
            (-math.sin(a), math.cos(a), 0),
            m["decal"],
            arts["badgeclear"][0],
        )
    )
    for x, w in ((XY(3, 0)[0], 11.5), (XY(142, 0)[0], 14)):  # bumpers in the sloping front edge
        b = geo.box("bump", (w, 2.0, 0.9), (x, 0, -0.3), m["rubber"], 0.3, 2)
        out.append(geo.move(b, (0, -100.4, -2.95), (38, 0, 0)))
    return out


def battery(m, arts):
    """Six-cell pack: two round-backed rows of cells, latch and contacts at its front edge."""
    k = m["black"]
    x0, x1 = UV(219.4, 0)[0], UV(11.0, 0)[0]
    prof = [(104.8, -3.0), (104.8, -13.5), (104.2, -18.0), (102.0, -21.4), (98.4, -22.9), (94.0, -22.9), (91.8, -22.0), (85.4, -21.9), (83.6, -22.9), (80.0, -23.6), (74.0, -23.4),
            (69.6, -21.4), (67.0, -18.6), (67.0, -8.4), (69.0, -7.9), (94.8, -7.9), (95.2, -4.0), (96.2, -3.0)]  # fmt: skip
    pack = geo.loft(
        "pack",
        [
            geo.yz([(y + (y - 86) * -s, z + (z + 13) * -s) for y, z in prof], x)
            for x, s in ((x0, 0.03), (x0 + 0.8, 0), (x1 - 0.8, 0), (x1, 0.03))
        ],
        k,
    )
    geo.shade(pack, math.radians(32))
    geo.cut(pack, [cutter(x0 + 6, x1 - 6, 85.9, 91.2, -30, -21.5)])
    geo.shade(pack, math.radians(32))
    out = [pack]
    a, b = UV(109.0, 0)[0], UV(109.0, 0)[0]
    out.append(geo.box("flange", (b - x0 - 0.2, 15.2, 1.7), ((x0 + b) / 2, 60.4, FLOOR), k, 0.4, 2))
    out.append(geo.box("flange", (x1 - a - 0.2, 9.4, 1.7), ((x1 + a) / 2, 63.4, FLOOR), k, 0.4, 2))
    for u in (15, 214.6):
        x, y = UV(u, 16)
        out.append(geo.box("rub", (9.0, 23, 1.6), (x, y, -24.3), m["rubber"], 0.7, 2))
    for u, w, h in ((162, 0.7, 2.4), (176, 4.0, 0.6), (191, 0.7, 2.4)):
        x, y = UV(u, 48.6)
        out.append(geo.box("mark", (w, h, 0.3), (x, y, FLOOR - 0.12), m["dark"], 0, 1))
    # sliding latch in its well with the two padlocks
    x, y = UV(121.5, 44.6)
    out.append(geo.box("latch", (19, 7.6, 0.4), (x, y, FLOOR - 0.12), m["dark"], 0.1, 1))
    out.append(geo.box("latch", (10, 6.6, 1.0), (x - 3.0, y, FLOOR - 0.8), m["rubber"], 0.4, 2))
    for i in range(4):
        out.append(geo.box("latch", (0.6, 5.0, 0.4), (x - 5.4 + i * 1.6, y, FLOOR - 1.05), m["dark"], 0, 1))
    out.append(mark(m, arts, "locked", 3.2, (*UV(133.6, 44.6), FLOOR - 0.12), R, UP))
    out.append(mark(m, arts, "open", 3.2, (*UV(110.4, 47.6), FLOOR - 0.12), R, UP))
    return out


def bay_roof(m, arts):
    """What shows once the pack is out: silver plates and the two contact boards."""
    out = []
    for u0, u1 in ((21, 38), (48, 65), (75.5, 95), (105, 127)):
        x, y = UV((u0 + u1) / 2, 29.4)
        out.append(geo.prism("bayplate", geo.rrect(u1 - u0, 16.6, 3, 3, x, y), "z", -7.75, -7.25, m["silver"]))
    for u0, u1, v0, v1 in ((138, 185, 24, 38), (192, 216, 22, 38), (13, 17, 20, 33)):
        x, y = UV((u0 + u1) / 2, (v0 + v1) / 2)
        out.append(geo.box("bayplate", (u1 - u0, v1 - v0, 0.5), (x, y, -7.75), m["grey"], 0, 1))
    for u0, u1 in ((162, 185), (195, 216)):
        x, _ = UV((u0 + u1) / 2, 0)
        out.append(geo.box("contact", (u1 - u0, 1.4, 5.0), (x, 66.9, -12.4), m["board"], 0, 1))
        for i in range(5):
            out.append(geo.box("contact", (1.2, 0.8, 4.0), (x - 6 + i * 3, 67.6, -12.0), m["gold"], 0, 1))
    return out
