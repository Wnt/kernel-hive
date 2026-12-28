"""Outside of the IBM 716: covers with their ribbed bands, hood, carriage with its paper, keys and lamps, door of the control panel.

x to the right and front -Y, millimetres. MEASURED sizes are IBM's installation manual; heights and places are SCALED from its photo, from
figures 3.1-1 and 3.1-2 of the CE manual and from a photo of a 7094 in a private collection (printer_ibm716.sources.md).
"""

import math

import geo
from machines import ibm71x_parts as parts
from machines import printer_ibm716_art as art
from machines.ibm7094_kit import K, mark

W, D = 744.6, 376.2  # half of 58 5/8 in, half of 29 5/8 in
SIDE = 44
IN = W - SIDE - 1.4
TOP = 985  # the flat top; hood and carriage stand on it
SEAM = 790  # foot of the top cover's front
BASE = 92
ARC = (38 - D, TOP - 38, 38)
HOLE = (-600, 286, -225, 130)  # opening of the top cover under hood and carriage
LEFT = (-420, -70)  # left of the first and behind the second the top is closed
HOOD = (-618, 292)
HOODP = [
    (-60, TOP + 1),
    (-60, 1118),
    (-84, 1172),
    (-92, 1176),
    (-196, 1176),
    (-205, 1170),
    (-235, 1032),
    (-241, 1026),
    (-241, TOP + 1),
]
DOOR = (-151, 151, 240, 690)  # y and z of the door in the right side cover, 12 1/2 in by 17 3/4 in
AXIS = (-18, 1066, 32)  # platen: y, z, radius
PX = (-250, -250 + art.PAPER[0])
SHEET = [
    (-51.5, 1040),
    (-51.5, 1090),
    (-49, 1125),
    (-42, 1160),
    (-30, 1196),
    (-14, 1230),
    (6, 1260),
    (30, 1285),
    (56, 1300),
    (76, 1305),
]
CARR = (228, 428)  # housing of the carriage's works


def top_cover(arts, mat):
    k = K(arts, mat)
    x0, x1, y0, y1 = HOLE
    parts.sheet(k, [(y0, TOP - 12), (y0, TOP), *parts.arc(*ARC, 0, 90, 8), (-D, SEAM + 0.4)], -IN, IN, 2.5, "paint")
    k.slab(-IN, IN, y1, D, TOP - 2.5, TOP, "paint")
    k.slab(-IN, IN, D - 2.5, D, TOP - 60, TOP - 2.5, "paint")
    k.slab(-IN, x0, y0, LEFT[1], TOP - 2.5, TOP, "paint")
    k.slab(-IN, LEFT[0], LEFT[1], y1, TOP - 2.5, TOP, "paint")
    k.slab(x1, IN, y0, y1, TOP - 2.5, TOP, "paint")
    for s in (-1, 1):
        a, b = sorted((s * IN, s * (IN - 2)))
        k.ex(
            [(D, TOP - 60), (D, TOP - 2), (ARC[0], TOP - 2.6), (-D + 14, TOP - 26), (-D + 2.6, TOP - 60)], a, b, "paint"
        )
    # lid over the switches, at the right behind the keys
    for a, b, c, d in ((470, 690, -196, -195), (470, 690, 60, 61), (470, 471, -195, 60), (689, 690, -195, 60)):
        k.slab(a, b, c, d, TOP, TOP + 0.4, "void", floor=False)
    return [k.out("top_cover", 30)]


def band(k, z0, z1, n):
    """Bright band with n ribs."""
    k.slab(-IN, IN, -D, -D + 3, z0, z1, "alu", floor=True)
    h = (z1 - z0) / n
    for i in range(n):
        c, r = z0 + h * (i + 0.5), h * 0.44
        k.ex(
            [
                (-D + 0.1, c - r),
                *[(-D - 7 * math.sin(math.radians(a)), c - r * math.cos(math.radians(a))) for a in range(20, 161, 20)],
                (-D + 0.1, c + r),
            ][::-1],
            -IN,
            IN,
            "alu",
        )


def front_cover(arts, mat):
    k = K(arts, mat)
    k.slab(-IN, IN, -D, -D + 2.5, 171, 720, "paint", floor=True)
    band(k, 722, 788, 4)
    band(k, BASE - 10, 169, 5)
    return [k.out("front_cover", 40)]


def side_left(arts, mat, m):
    k = K(arts, mat)
    k.on((-W, 0, 0), (0, -1, 0))
    k.slab(-52, 52, 772, 838, 0, 1.6, "black", 0.8, floor=False)
    k.slab(-44, 44, 780, 830, 1.6, 2, "void", floor=False)
    k.slab(-26, 26, 796, 812, 2, 7, "chrome", 2, floor=False)
    return [*parts.side("side_left", m, -1, W, D, SIDE, 966), k.out("latch")]


def side_right(arts, mat, m):
    from machines.ibm7094_kit import box

    obs = parts.side("side_right", m, 1, W, D, SIDE, 966)
    y0, y1, z0, z1 = DOOR
    geo.cut(obs[0], [box("hole", W - SIDE - 10, W + 10, y0 - 3, y1 + 3, z0 - 3, z1 + 3, m["paint2"])])
    return obs


def door(arts, mat):
    """Door over the control panel: a notch in its top edge and a hollow to pull it by."""
    y0, y1, z0, z1 = DOOR
    k = K(arts, mat)
    k.on((W, 0, 0), (0, 1, 0))
    n0, n1 = -34, 34
    u0, u1, v0, v1 = -38, 38, z1 - 112, z1 - 62
    for p, q, r, s in (
        (y0, n0, z1 - 34, z1),
        (n1, y1, z1 - 34, z1),
        (y0, y1, v1, z1 - 34),
        (y0, u0, v0, v1),
        (u1, y1, v0, v1),
        (y0, y1, z0, v0),
    ):
        k.slab(p, q, r, s, -4, -1, "paint")
    n = k._add(
        [
            (u0, v0, -1),
            (u1, v0, -1),
            (u1, v1, -1),
            (u0, v1, -1),
            (u0 + 5, v0 + 5, -5),
            (u1 - 5, v0 + 5, -5),
            (u1 - 8, v1 - 4, -24),
            (u0 + 8, v1 - 4, -24),
        ]
    )
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], "paint2")
    k.poly([n + 4, n + 5, n + 6, n + 7], "paint2")
    for a, b in ((y0, y0 + 3), (y1 - 3, y1)):
        k.slab(a, b, z0, z1, -36, -4, "paint2")
    k.slab(y0, y1, z0, z0 + 3, -36, -4, "paint2")
    return [k.out("door_side", 30)]


def plugboard(arts, mat):
    """The two halves of the control panel, their wired face to the user."""
    _, _, z0, _ = DOOR
    k = K(arts, mat)
    k.slab(W - 66, W - 48, -144, 144, z0 + 24, z0 + 436, "alu", 1.0)
    k.on((W - 47.6, 0, 0), (0, 1, 0))
    k.quad([(-138, z0 + 30, 0), (138, z0 + 30, 0), (138, z0 + 430, 0), (-138, z0 + 430, 0)], "plugboard")
    return [k.out("plugboard")]


def well(arts, mat):
    y0, y1, z0, z1 = DOOR
    k = K(arts, mat)
    k.slab(W - 88, W - 70, y0, y1, z0 + 4, z1 - 2, "bakelite")
    k.on((W - 69.6, 0, 0), (0, 1, 0))
    k.quad([(y0 + 12, z0 + 14, 0), (y1 - 12, z0 + 14, 0), (y1 - 12, z1 - 12, 0), (y0 + 12, z1 - 12, 0)], "pins")
    k.at()
    for a in (y0 - 3, y1):
        k.slab(W - 150, W - 70, a, a + 3, z0, z1, "zinc")
    return [k.out("contact_frame")]


def rear_covers(arts, mat):
    k = K(arts, mat)
    k.on((0, D, 0), (-1, 0, 0))
    for a, b in ((-IN, -1), (1, IN)):
        k.slab(a, b, BASE, TOP - 62, -2.5, 0, "paint")
        for i in range(12):
            k.slab((a + b) / 2 - 170, (a + b) / 2 + 170, 700 + 10 * i, 704 + 10 * i, 0, 1.6, "paint2", 0.5, floor=False)
    return [k.out("rear_covers", 30)]


def fill(arts, mat):
    k = K(arts, mat)
    x0, x1, y0, y1 = HOLE
    k.slab(x0 - 8, x1 + 8, y0 - 6, y1 + 8, TOP - 34, TOP - 30, "void")
    y0, y1, z0, z1 = DOOR
    k.slab(W - 160, W - 156, y0 - 12, y1 + 12, z0 - 12, z1 + 12, "void")
    k.slab(W - 156, W - SIDE - 2, y0 - 12, y1 + 12, z0 - 14, z0 - 10, "void")
    k.slab(W - 156, W - SIDE - 2, y0 - 12, y1 + 12, z1 + 10, z1 + 14, "void")
    for y in (y0 - 12, y1 + 9):
        k.slab(W - 156, W - SIDE - 2, y, y + 3, z0 - 12, z1 + 12, "void")
    k.slab(-IN + 6, IN - 6, -D + 5, -D + 7, SEAM - 60, SEAM + 10, "void")
    return [k.out("fill_dark")]


def hood(arts, mat):
    """Hood over the print unit, two printers' hands wide, with the type plate."""
    k = K(arts, mat)
    x0, x1 = HOOD
    parts.sheet(k, HOODP, x0 + 2, x1 - 2, 2, "paint")
    for a, b in ((x0, x0 + 2), (x1 - 2, x1)):
        k.ex(HOODP[::-1], a, b, "paint")
    (ya, za), (yb, zb) = HOODP[6], HOODP[5]  # the sloping face
    t = math.hypot(yb - ya, zb - za)
    e = ((yb - ya) / t, (zb - za) / t)
    at = lambda v, o: (ya + e[0] * v - e[1] * o, za + e[1] * v + e[0] * o)  # noqa: E731
    p, q = at(68, 1.2), at(94, 1.2)
    k.quad([(x0 + 106, *p), (x0 + 202, *p), (x0 + 202, *q), (x0 + 106, *q)], "badge")
    return [k.out("hood", 30)]


def keys(arts, mat):
    return parts.keystrip(arts, mat, ARC, 268, 36, art.KEYS, art.LAMPS)


def carriage(arts, mat):
    """Tape-controlled carriage: works in the housing at the right, end plate at the left, rods, paper rest, ribbon spools."""
    k = K(arts, mat)
    y, z, r = AXIS
    a, b = CARR
    low = [(y + 34 * math.sin(math.radians(t)), z - 34 * math.cos(math.radians(t))) for t in range(20, -121, -20)]
    prof = [(122, 1026), *low, (-52, 1100), (-34, 1184), (-26, 1192), (40, 1194), (128, 1146), (140, 1122), (140, 1046)]
    k.ex(prof[::-1], a, b - 12, "paint")
    c = (44, 1100)
    small = [(c[0] + (p - c[0]) * 0.985, c[1] + (q - c[1]) * 0.985) for p, q in prof]
    k.ex(small[::-1], b - 12, b, "paint2")
    k.slab(a - 6, b + 34, -70, 120, 1002, 1012, "paint", 2)
    k.slab(a + 40, b - 30, -30, 90, TOP, 1002, "paint2")
    # sloping face with the dial, the louvre and three buttons
    v, w = (-52, 1100), (-34, 1184)
    t = math.hypot(w[0] - v[0], w[1] - v[1])
    e = ((w[0] - v[0]) / t, (w[1] - v[1]) / t)
    k.m = parts.lean((0, *v), e, (-e[1], e[0]))
    mirror = -1 if k.m[0][0] < 0 else 1
    k.slab(*sorted((mirror * (a + 8), mirror * (b - 26))), 4, 80, 0, 0.8, "zinc", floor=False)
    for i in range(7):
        k.slab(*sorted((mirror * (a + 14), mirror * (b - 76))), 9 + 4 * i, 11 + 4 * i, 0.8, 1.6, "black", floor=False)
    for i, _ in enumerate(art.CARRIAGE):
        k.slab(
            *sorted((mirror * (b - 68), mirror * (b - 34))), 8 + 24 * i, 30 + 24 * i, 0.8, 5, "key", 1.2, floor=False
        )
    k.at()
    for i, n in enumerate(reversed(art.CARRIAGE)):
        q = [
            (x, v[0] + e[0] * u - e[1] * 5.2, v[1] + e[1] * u + e[0] * 5.2)
            for x, u in ((b - 65, 10 + 24 * i), (b - 37, 10 + 24 * i), (b - 37, 28 + 24 * i), (b - 65, 28 + 24 * i))
        ]
        k.quad(q, f"carriage_{n}")
    k.at(b - 96, v[0] + e[0] * 58, v[1] + e[1] * 58, rx=90 - math.degrees(math.atan2(e[1], -e[0])) + 90)
    k.tube([(15, 0), (15, 3), (12, 4)], "chrome", "z", 20)
    k.tube([(10, 4), (10, 16), (8, 18)], "black", "z", 16)
    k.at()
    # left end: gear box, end plate, ears that guide the paper
    ear = [(70, TOP), (70, 1130), (96, 1180), (60, 1204), (-20, 1176), (-50, 1120), (-54, TOP)]
    k.ex(ear, -352, -344, "zinc")
    k.ex(ear, 196, 204, "zinc")
    k.slab(-424, -352, -40, 96, TOP, 1132, "crackle", 3)
    k.slab(-410, -360, -20, 70, 1132, 1150, "zinc", 3)
    for yy, zz, rr in ((62, 1186, 5), (34, 1150, 6), (52, 1090, 9), (2, 1012, 8)):
        k.at(0, yy, zz).tube([(rr, -360), (rr, 226)], "steel", "x", 12)
    k.at(300, 30, 1202).tube([(9, -10), (9, 14)], "steel", "x", 12)
    k.at(0, 30, 1202).tube([(3.5, -360), (3.5, 330)], "steel", "x", 8)
    k.at()
    for x in (-300, -60, 170):  # fingers that lead the paper up
        k.ex([(6, 1130), (12, 1130), (34, 1200), (28, 1200)], x, x + 14, "steel")
    # ribbon spools at both ends of the platen
    for x in (-392, 214):
        k.at(x, -20, 1152, rx=16).tube(
            [(8, 0), (34, 1), (34, 3), (24, 3.4), (24, 14), (34, 14.4), (34, 16.4), (8, 17)], "black", "z", 26
        )
    k.at()
    return [k.out("carriage", 30)]


def platen(arts, mat):
    """Platen with its pin wheels and the knobs: it turns by a line at a time."""
    y, z, r = AXIS
    k = K(arts, mat)
    k.at(0, y, z)
    k.tube([(r - 2, PX[0] + 16), (r, PX[0] + 18), (r, PX[1] - 18), (r - 2, PX[1] - 16)], "rubber", "x", 32)
    k.tube([(9, -470), (9, 440)], "steel", "x", 12)
    for x in (PX[0] + 6.4, PX[1] - 6.4):
        k.at(x, y, z).tube([(r - 0.5, -8), (r - 0.5, 8)], "alu", "x", 32)
        for i in range(16):
            k.at(x, y, z, rx=22.5 * i)
            k.slab(-1.6, 1.6, -1.6, 1.6, r - 1, r + 3, "steel", floor=False)
    for x, s in ((CARR[1] + 1, 1), (-430, -1)):
        k.at(x, y, z)
        k.tube([(31, 0), (32, s * 2), (32, s * 8), (28, s * 9)], "chrome", "x", 28)
        k.tube([(26, s * 9), (27, s * 11), (27, s * 40), (24, s * 43)], "black", "x", 24)
        k.tube([(12, s * 43), (12, s * 43.6)], "steel", "x", 16)
        for i in range(12):
            k.at(x, y, z, rx=30 * i)
            k.slab(*sorted((s * 12, s * 40)), -1.8, 1.8, 26, 28.4, "black", floor=False)
        k.slab(*sorted((s * 43, s * 43.8)), -1.2, 1.2, 13, 23, "white", floor=False)
    k.at()
    return [k.out("roller_platen")]


def paper(m):
    """The printed web above the platen; Blender's v runs the other way from glTF's."""
    path, run, vs, verts = SHEET, 0.0, [], []
    total = sum(math.dist(p, q) for p, q in zip(path, path[1:], strict=False))
    for i, p in enumerate(path):
        run += math.dist(path[i - 1], p) if i else 0
        verts += [(PX[0], *p), (PX[1], *p)]
        vs.append(run / total)
    me = geo.bpy.data.meshes.new("paper")
    me.from_pydata(verts, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)])
    uv = me.uv_layers.new(name="art").data
    for f in me.polygons:
        for li in f.loop_indices:
            v = me.loops[li].vertex_index
            uv[li].uv = (v % 2, vs[v // 2])
    me.materials.append(m["paper_sheet"])
    ob = geo.bpy.data.objects.new("paper", me)
    geo.bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(60))
    return [ob]


def supply(arts, mat):
    """Back of the web, and the unprinted paper that comes up from the rear and goes round under the platen."""
    k = K(arts, mat)
    y, z, r = AXIS
    parts.band(k, [(p - 0.0, q) for p, q in [(a + 0.8, b) for a, b in SHEET]], PX[0], PX[1], "paper", back=True)
    bow = [
        (y - (r + 1.4) * math.cos(math.radians(t)), z - (r + 1.4) * math.sin(math.radians(t)))
        for t in range(15, 121, 15)
    ]
    parts.band(
        k,
        [(D - 90, TOP - 26), (150, TOP - 26), (70, TOP + 4), *bow[::-1], (-51.5, 1058)],
        PX[0],
        PX[1],
        "paper",
        back=True,
    )
    return [k.out("paper_web")]


def base(arts, mat):
    k = K(arts, mat)
    k.slab(-IN + 1, IN - 1, -D + 12, 284, 82, 90, "frame")
    for a, b in ((-IN + 1, 40), (430, IN - 1)):
        k.slab(a, b, 284, D - 6, 82, 90, "frame")
    for x in (-676, 644.6):
        for y in (74.6 - D, 74.6 - D + 603.25):
            parts.caster(k, x, y, 38, (18, -25, 40, 8)[(x > 0) * 2 + (y > 0)])
    for x in (-560, 520):  # feet that keep it from tipping when the gate is out
        k.ex([(-300, 82), (-262, 82), (-276, 30), (-300, 30)], x, x + 40, "frame")
    return [k.out("base")]


def cables(arts, mat):
    """Four cables from the shoe connectors to the floor behind the printer."""
    k = K(arts, mat)
    for i in range(4):
        x = 386 - 100 * i
        parts.loom(
            k,
            [(x, 268, 170), (x, 292, 150), (x, 318, 106), (x, 340, 56), (x - 2, 398, 34), (x - 3, 412, 1)],
            14,
            10,
            "cable",
            4,
        )
        k.at(x - 3, 412, 0).tube([(23, 0), (23, 2), (19, 4)], "black", "z", 16)
        k.at()
    return [k.out("cables_rear", 50)]


def far(m, c):
    from machines.ibm7094_kit import box

    y, z, r = ARC
    prof = [(D, 82), (D, TOP), *parts.arc(y, z, r, 0, 90, 3), (-D, 82)]
    out = [geo.prism("f", prof, "x", -IN, IN, c), geo.prism("f", HOODP[::-1], "x", *HOOD, c)]
    for z0, z1 in ((82, 169), (722, 788)):
        out.append(box("f", -IN, IN, -D - 6, -D + 1, z0, z1, c))
    for s in (-1, 1):
        out.append(
            geo.prism(
                "f",
                geo.rrect(SIDE, 2 * D, (33, 33, 1, 1) if s > 0 else (1, 1, 33, 33), 2, s * (W - SIDE / 2), 0),
                "z",
                78,
                966,
                c,
            )
        )
    for x in (-676, 644.6):
        for q in (74.6 - D, 74.6 - D + 603.25):
            out.append(geo.cylinder("f", 38, x - 22, x + 22, "x", c, (q, 38), 8))
    body = [(122, 1026), (-18, 1032), (-52, 1066), (-52, 1100), (-30, 1190), (40, 1194), (134, 1140), (140, 1046)]
    out.append(geo.prism("f", body[::-1], "x", *CARR, c))
    out.append(box("f", CARR[0] - 6, CARR[1] + 34, -70, 120, 1002, 1012, c))
    out.append(geo.cylinder("f", 28, CARR[1], CARR[1] + 44, "x", c, AXIS[:2], 10))
    out.append(geo.cylinder("f", AXIS[2], PX[0], PX[1], "x", c, AXIS[:2], 10))
    out.append(box("f", -424, -344, -40, 96, TOP, 1140, c))
    out.append(geo.prism("f", [*SHEET[1::2], *[(p + 2, q) for p, q in SHEET[1::2]][::-1]][::-1], "x", *PX, c))
    return out


def lamps(obs):
    return [mark(o, n) for n, o in obs.items()]
