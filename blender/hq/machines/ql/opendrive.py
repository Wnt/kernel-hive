"""A Microdrive of the Sinclair QL: chassis with guides and switch, motor with roller, tape head, small circuit board.
Drive 1 comes apart; drive 2 is the same thing 73.8 mm further right.

SCALED     plan: figure 4.3 of the QL Service Manual (ql_layout.M), board: figure 5.2 (ql_layout.D); shapes: photos, see sources.md.
ESTIMATE   motor 29 mm in diameter (its screws are 25 mm apart) and 20 mm high; heights of the posts; underside of the chassis.
"""

import math

import bits
import geo
from machines.ql import inart as ql_inart
from machines.ql import layout as lay
from machines.sam.open_board import sheet

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

M, Z = lay.M, lay.DECK_Z


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in"])


def bar(name, a, b, z0, z1, mat, r=0.0):
    """Block between two corners given in pixels of the drawing."""
    (x0, y0), (x1, y1) = M(*a), M(*b)
    w, d = abs(x1 - x0), abs(y1 - y0)
    return geo.box(name, (w, d, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)


def strip(k, pts, z0, z1, col, t=0.18):
    """Upright spring strip through points in plan."""
    n = len(pts)
    side = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        d = (b[0] - a[0], b[1] - a[1])
        ln = math.hypot(*d) or 1
        side.append((-d[1] / ln * t, d[0] / ln * t))
    v = k._add(
        [
            (p[0] + s * q[0], p[1] + s * q[1], z)
            for p, q in zip(pts, side, strict=True)
            for s in (-1, 1)
            for z in (z0, z1)
        ]
    )
    for i in range(n - 1):
        a, b = v + 4 * i, v + 4 * i + 4
        k.poly([a, b, b + 1, a + 1], col)
        k.poly([b + 2, a + 2, a + 3, b + 3], col)
        k.poly([a + 1, b + 1, b + 3, a + 3], col)
        k.poly([a + 2, b + 2, b, a], col)
    k.poly([v, v + 1, v + 3, v + 2], col)
    e = v + 4 * (n - 1)
    k.poly([e + 2, e + 3, e + 1, e], col)


def chassis(m, arts):
    c = m["chassis"]
    (x0, y0), (x1, y1) = M(420, 1066), M(1015, 733)
    deck = geo.box("mdvdeck", (x1 - x0, y1 - y0, 2.0), ((x0 + x1) / 2, (y0 + y1) / 2, Z - 2.0), c, 0.2, 1)
    hole = lambda q, r: geo.cylinder("t", r, Z - 6, Z + 6, "z", None, q, 20)  # noqa: E731
    low = lay.FIX_LOW
    geo.cut(deck, [hole(lay.ROLLER, 5.3), hole(M(498, 874), 1.2), hole(M(663, 874), 1.2), hole(M(479, 845), 1.3), hole(M(671, 910), 1.3), hole(low, 1.3), hole(M(510, 1040), 1.3), hole(M(841, 787), 1.3)], c)  # fmt: skip
    geo.cut(
        deck,
        [bar("t", (518, 868), (548, 905), Z - 6, Z + 6, None), bar("t", (672, 764), (759, 846), Z - 6, Z + 6, None)],
        c,
    )
    out = [deck]
    for a, b, h0, h1 in (
        ((420, 1066), (1015, 1057), Z - 6.0, Z - 1.9), ((420, 742), (1015, 733), Z - 6.0, Z - 1.9), ((420, 1057), (428, 742), Z - 6.0, Z - 1.9), ((1007, 1057), (1015, 742), Z - 6.0, Z - 1.9),  # skirt
        ((576, 1062), (589, 908), Z - 0.1, Z + 3.0), ((548, 1060), (557, 1024), Z - 0.1, Z + 4.2), ((563, 1060), (572, 1024), Z - 0.1, Z + 4.2), ((836, 1060), (847, 1024), Z - 0.1, Z + 5.4), ((850, 1060), (860, 1024), Z - 0.1, Z + 4.4),
        ((463, 808), (600, 799), Z - 0.1, Z + 2.2), ((463, 800), (471, 742), Z - 0.1, Z + 4.0),  # raised ribs
        ((612, 862), (820, 856), Z - 0.1, Z + 0.5), ((834, 1024), (838, 930), Z - 0.1, Z + 1.0),
    ):  # fmt: skip
        out.append(bar("mdvrib", a, b, h0, h1, c))
    for x, _ in ql_inart.card_screws():  # two lugs beside each screw of the small board
        for s in (-1, 1):
            if x + s * 2.6 < x1:
                out.append(geo.box("mdvlug", (2.0, 3.2, 6.4), (x + s * 2.6, 57.9, Z - 0.1), c, 0))
    k = kit(arts)
    for px, py, r, h in ((924, 814, 2.8, 7.0), (498, 988, 2.8, 7.0)):
        k.at(*M(px, py), Z).tube([(r, -0.1), (r, h), (1.3, h), (1.3, h - 3.0, "black")], "case", "z", 20)
    for px, py, h in (
        (601, 816, 1.2),
        (827, 814, 1.6),
        (470, 970, 1.4),
        (470, 1010, 1.4),
        (643, 786, 4.4),
        (790, 786, 4.4),
        (662, 1040, 1.0),
    ):
        k.at(*M(px, py), Z).tube([(1.3, -0.1), (1.3, h), (0.8, h + 0.5)], "case", "z", 12)
    a, b = M(841, 787), M(916, 811)
    strip(k.at(), [a, b], Z - 0.1, Z + 1.6, "case", 0.6)
    k.at(*low, Z - 14.0).tube([(2.6, 0), (2.6, 12.2)], "case", "z", 14)  # sleeve for the screw from below
    # motor screws, sunk into the chassis
    for px, py in ((479, 845), (671, 910)):
        k.at(*M(px, py), Z).tube([(1.1, -4.0), (1.1, -0.6), (2.2, 0.02), (2.0, 0.08, "rustdark")], "rust", "z", 14)
        for w, d in ((2.6, 0.6), (0.6, 2.6)):
            k.box(w, d, 0.05, "black", z=0.08)
    # head springs and their feet
    for a, b in ((614, 663), (770, 816)):
        for p, q, h, th in ((768, 806, 3.2, 0.35), (806, 832, 2.2, 0.3), (832, 860, 0.7, 0.3)):
            (u0, v0), (u1, v1) = M(a, q), M(b, p)
            k.at((u0 + u1) / 2, (v0 + v1) / 2, Z + h).box(u1 - u0, v1 - v0, th, "steelgrey", floor=True)
    # microswitch with its spring
    s = [M(*q) for q in ((889, 979), (968, 969), (953, 844), (876, 852))]
    n = k.at()._add([(x, y, z) for z in (Z + 0.2, Z + 6.6) for x, y in s])
    for i in range(4):
        k.poly([n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i], "burgess")
    u0, v0, u1, v1 = arts["in"]["burgess"][0]
    k.poly([n + 4, n + 5, n + 6, n + 7], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    k.at(*M(936, 880), Z + 6.6).screw(1.7, 0, 0.8)
    k.at(*M(948, 938), Z + 6.6).tube([(1.2, 0), (1.2, 0.05)], "black", "z", 12)
    k.at(*M(872, 903), Z + 2.0).box(1.5, 3.4, 3.0, "pushred", floor=True)
    strip(
        k.at(),
        [M(*q) for q in ((886, 862), (866, 860), (862, 921), (852, 925), (815, 940), (861, 1035))],
        Z + 1.2,
        Z + 5.8,
        "steelgrey",
    )
    strip(k.at(), [M(*q) for q in ((855, 803), (833, 850), (849, 880), (849, 915))], Z + 0.2, Z + 5.4, "steelgrey")
    loops = (  # from each contact down in a loop and up to the small board
        ((982, 856), (1003, 868), (1000, 902), (984, 886), (984, 840), (972, 790)),
        ((986, 912), (1008, 918), (1000, 942), (976, 936), (962, 890), (962, 800)),
        ((992, 955), (1000, 957), (980, 960), (954, 942), (944, 890), (950, 800)),
    )
    for i, (py, loop) in enumerate(zip((855, 912, 955), loops, strict=True)):
        x, y = M(958 + 5 * i, py)
        k.at(x + 2.0, y, Z + 3.0).box(4.4, 1.4, 0.5, "gold", floor=True)
        tx, tz = lay.D(907, 1097 + 18 * i)
        high = (3.6, 4.4, 5.0 + i * 0.5, 6.4 + i * 0.5, 7.4, 7.0)
        pts = [(*M(*q), Z + h) for q, h in zip(loop, high, strict=True)] + [(tx, 59.6, tz)]
        inside_cable(k.at(), pts, 0.62, "wiregreen", 5)
    return [*out, k.make("bits_chassis", m["bits"])]


def inside_cable(k, pts, r, col, n=6):
    import inside

    inside.cable(k, pts, r, col, n, 3)


def fix_screws(m, arts):
    """The two screws that hold a drive from above; the third comes from below."""
    k = kit(arts)
    for i, (x, y) in enumerate(lay.FIX_TOP):
        k.at(x, y, Z).tube([(2.6, 0.1), (2.6, 1.0), (1.4, 1.75, "rustdark")], "rust", "z", 14)
        for w, d in ((2.4, 0.5), (0.5, 2.4)):
            k.box(w, d, 0.05, "black", z=1.72)
        k.tube([(0.8, -12.7 if i == 0 else -8.0), (1.2, -11.0 if i == 0 else -7.0), (1.2, 0.1)], "rust", "z", 8)
    return [k.make("bits_mdvscrews", m["bits"])]


def motor(m, arts):
    x, y = lay.ROLLER
    z0, z1 = lay.MOTOR_Z
    r = lay.MOTOR_R
    ob = geo.loft("motor", [geo.xy([(x + q * math.cos(math.tau * i / 40), y + q * math.sin(math.tau * i / 40)) for i in range(40)], z)
                            for q, z in ((r - 1.4, z0), (r - 0.4, z0 + 0.3), (r, z0 + 1.2), (r, z1 - 1.0), (r - 0.6, z1 - 0.2), (r - 1.4, z1))], m["steel"])  # fmt: skip
    geo.shade(ob, math.radians(40))
    k = kit(arts)
    k.at(x, y, z1).tube(
        [
            (4.9, -0.1),
            (4.9, 1.4),
            (4.5, 1.7),
            (1.8, 1.7),
            (1.8, 1.5, "black"),
            (0.8, 1.5, "tin"),
            (0.8, 2.6, "tin"),
            (0.8, 2.6),
        ],
        "steelgrey",
        "z",
        24,
    )
    k.at(x, y, 0).tube(
        [(2.6, Z + 0.6), (3.0, Z + 0.7), (3.0, Z + 2.2), (1.2, Z + 2.3), (1.2, Z + 2.6)], "clear", "z", 20
    )
    k.tube(
        [(2.4, Z + 2.6), (2.8, Z + 2.8), (2.8, Z + 7.0), (2.4, Z + 7.2), (0.9, Z + 7.2), (0.9, Z + 6.4, "black")],
        "black",
        "z",
        20,
    )
    k.at(x, y, z0).tube([(3.4, -1.0), (3.6, -0.8), (3.6, 0.1)], "steelgrey", "z", 18)
    for s in (-1, 1):  # terminals and the red and black leads that end at the small board
        k.at(x + s * 5.0, y + 11.0, z0).box(2.4, 0.5, 2.4, "gold", z=-2.2, floor=True)
        k.at(x + s * 5.0, y + 11.0, z0).box(4.4, 3.4, 0.3, "phenol", z=-0.2, floor=True)
    return [ob, k.make("bits_motor", m["bits"])]


def head(m, arts):
    """Tape head: a plated can with a round nose, held between two ears; seven pins go into the small board."""
    (x0, y0), (x1, y1) = lay.HEAD
    cx, w = (x0 + x1) / 2, (x1 - x0) / 2
    nose = [
        (cx + w * math.sin(a), y0 + 1.7 - 1.7 * math.cos(a) / 1.0)
        for a in (math.radians(t) for t in range(-80, 81, 16))
    ]
    pts = [*nose, (x1, y1), (x0, y1)]
    ob = geo.prism("head", pts, "z", Z + 0.4, Z + 7.9, m["plated"], 0.3, 2)
    k = kit(arts)
    for s in (-1, 1):
        k.at(cx + s * (w + 0.35), (y0 + y1) / 2 + 0.8, Z - 0.2).box(0.4, y1 - y0 - 1.6, 8.0, "steelgrey", floor=True)
        k.at(cx + s * (w + 1.9), y1 - 4.0, Z + 3.7).box(3.0, 3.6, 0.35, "steelgrey", floor=True)
    k.at(cx, y0 - 0.05, Z + 2.4).box(3.6, 0.5, 2.6, "black", floor=True)
    k.box(1.0, 0.6, 1.8, "tin", x=-0.7, z=0.4, floor=True)
    k.box(1.0, 0.6, 1.8, "tin", x=0.7, z=0.4, floor=True)
    for i in range(3):
        for h in (3.0, 6.2):
            k.at(cx + (i - 1) * 3.4, (y1 + 59.7) / 2, Z + h).box(0.5, 59.9 - y1 + 0.4, 0.4, "tin", floor=True)
    return [ob, k.make("bits_head", m["bits"])]


def upright():
    """Local frame of the small board: its x to the left of the machine, its y up, its parts to the rear."""
    return Matrix.Translation((0, lay.CARD[3], 0)) @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def card(m, arts, shield=True):
    """(board with its parts, tin shield of the chip)"""
    x0, x1 = lay.CARD[:2]
    pts = [(-x, z) for x, z in (lay.D(*q) for q in lay.CARD_OUTLINE)]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    ob = sheet(
        "card",
        pts if area > 0 else pts[::-1],
        0.0,
        lay.CARD[3] - lay.CARD[2],
        m["boards"],
        arts["boards"],
        "card",
        "cardback",
        (-x1, -x0, *lay.CARD_Z),
    )
    up = upright()
    ob.data.transform(up)
    k = kit(arts)

    def at(px, py, rz=0.0):
        x, z = lay.D(px, py)
        k.m = up @ Matrix.Translation((-x, z, 0)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
        return k

    at(566, 983, -90).dip(24, 15.24, "ULA")
    for i, (_, px, py, turned, kind) in enumerate(lay.CARD_AXIAL):
        at(px, py, 90 if turned else 0).axial(
            *((5.0, 1.2) if kind == "g" else (4.2, 0.95) if kind == "d" else (6.0, 1.1)),
            9.4,
            "resistor",
            f"r{i % 4}" if kind == "r" else f"{kind}0",
            n=6,
        )
    at(713, 1060).axial(6.4, 1.6, 9.0, "blue", "tant", n=8)
    at(589, 1125).axial(8.4, 1.8, 11.4, "blue", "tant", n=8)
    # regulator lying on its legs over the main board, tab to the rear
    x, z = lay.D(589, 1100)
    k.at(x, 0, 0)
    for i in (-1, 0, 1):
        k.wire(
            [(i * 2.54, 61.3, z), (i * 2.54, 64.6, z), (i * 2.54, 66.4, z + 1.8), (i * 2.54, 68.6, z + 1.8)],
            0.42,
            "tin",
        )
    k.at(x, 72.6, z - 0.4).box(10.0, 9.0, 4.4, "transistor", top="78M05", taper=0.2, floor=True)
    tab = geo.prism(
        "bits_tab",
        [(x + u, 76.9 + v) for u, v in ((-5, 0), (5, 0), (5, 5.4), (4.2, 6.2), (-4.2, 6.2), (-5, 5.4))],
        "z",
        z - 0.4,
        z + 0.9,
        m["plated"],
    )
    geo.cut(tab, [geo.cylinder("t", 1.8, z - 3, z + 3, "z", None, (x, 79.9), 18)], m["plated"])
    # flat cable of 14 ways, coiled up on its way to the main board
    cx = lay.D(752, 0)[0]
    zb = lay.D(0, 1033)[1]
    ribbon(
        k.at(),
        cx,
        [
            (61.2, zb + 2.8),
            (63.4, zb + 3.6),
            (65.4, 32.0),
            (68.0, 37.0),
            (72.6, 38.2),
            (76.4, 35.4),
            (77.6, 29.0),
            (77.2, 20.0),
            (75.8, 12.6),
        ],
    )
    k.at(cx, 75.2, lay.ZB + 4.8).box(13.6, 5.0, 2.2, "coil", floor=True)
    for x, z in ql_inart.card_screws():
        k.at(x, lay.CARD[3], z).tube([(2.9, 0), (2.9, 0.5)], "fibre", "y", 16)
        k.tube([(2.6, 0.5), (2.6, 1.3), (1.6, 2.1)], "rust", "y", 14)
        k.tube([(0.7, -8.6), (1.3, -8.0), (1.3, 0)], "rust", "y", 8)
        for i in range(4):
            k.tube([(1.2, -7.6 + i * 1.8), (1.9, -7.3 + i * 1.8), (1.2, -7.0 + i * 1.8)], "rust", "y", 8)
    out = [ob, tab, k.make("bits_card", m["bits"])]
    if not shield:
        return out, []
    a, b = lay.D(440, 921), lay.D(695, 1046)
    s = geo.box("shield", (b[0] - a[0], 6.4, b[1] - a[1]), ((a[0] + b[0]) / 2, 64.7, a[1]), m["steel"], 0.3, 1)
    geo.cut(
        s,
        [geo.box("t", (b[0] - a[0] - 0.8, 6.4, b[1] - a[1] - 0.8), ((a[0] + b[0]) / 2, 64.2, a[1] + 0.4), None, 0)],
        m["chassis"],
    )
    return out, [s]


def ribbon(k, cx, path, ways=14, pitch=1.75, half=0.75):
    """Flat cable, one closed band with a round rib for every way; path = (y, z) of its middle."""
    import inside

    line = inside.smooth([(0, *p) for p in path], 2)
    across = [((i / 2 - ways / 2) * pitch, half if i % 2 else half * 0.35) for i in range(2 * ways + 1)]
    n, rows = len(across), []
    for i, p in enumerate(line):
        d = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
        ln = math.hypot(d.y, d.z)
        ny, nz = d.z / ln, -d.y / ln
        rows.append([k._add([(cx + u, p.y + s * t * ny, p.z + s * t * nz) for u, t in across]) for s in (1, -1)])
    for (a, b), (c, d) in zip(rows, rows[1:], strict=False):
        for i in range(n - 1):
            col = "coil" if i % 2 else "coildark"
            k.poly([a + i, c + i, c + i + 1, a + i + 1], col)
            k.poly([b + i + 1, d + i + 1, d + i, b + i], col)
        for e in (0, n - 1):
            q = [a + e, b + e, d + e, c + e]
            k.poly(q if e == 0 else q[::-1], "coillight" if e == 0 else "coil")


def shifted(obs, dx=lay.PITCH):
    for o in obs:
        geo.move(o, (dx, 0, 0))
    return obs


def second(m, arts):
    """Drive 2, whole."""
    return shifted([*chassis(m, arts), *motor(m, arts), *head(m, arts), *card(m, arts, False)[0], *fix_screws(m, arts)])
