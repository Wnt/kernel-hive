"""Inside the display of the Commodore CBM 720: 12 inch picture tube with its deflection yoke, the zinc-plated chassis and the display
board. Drawn after photographs of a taken apart 8296-D, which has the same cabinet and tube (M31-336). Frame of cbm710_case.py; the
tube's own frame has the middle of the glass at the origin (cbm710_monitor.lean brings it into the cabinet).
ESTIMATE: every size behind the glass, and the places of the parts on the display board, read from oblique photographs."""

import math

import bits
import geo
from machines import cbm710_case as case
from machines import cbm710_layout as lay
from machines import cbm710_monitor as mon
from machines.cbm8032_inmon import CONE, dye

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

NECK, END = 14.0, 262.0
EARS = [(sx * 144.0, sz * 96.0) for sx in (-1, 1) for sz in (-1, 1)]
X0, X1, Y0, Y1, B, BT = lay.MON
FLOOR = lay.FLOOR
HOLE = (204.0, 17.0, 12.0)  # way of the lead through the floor plate: y, half length, half width
CUP = (84.0, 104.0, 60.0)  # anode cup in the tube's frame
FLY = (96.0, 312.0)  # line output transformer


def inside(p):
    """A point of the tube's frame in the cabinet's."""
    a = math.radians(-mon.TILT)
    return (
        p[0],
        mon.TUBE[1] + p[1] * math.cos(a) - p[2] * math.sin(a),
        mon.TUBE[2] + p[1] * math.sin(a) + p[2] * math.cos(a),
    )


def ring(w, h, r, y, grow=0.0):
    return geo.xz(geo.rrect(w + 2 * grow, h + 2 * grow, r + grow, 7, 0, 0), y)


def smooth(pts, n=5):
    """More points for a lead, on a Catmull-Rom curve through those given."""
    v = [Vector(p) for p in pts]
    v = [2 * v[0] - v[1], *v, 2 * v[-1] - v[-2]]
    out = [v[1]]
    for a, b, c, d in zip(v, v[1:], v[2:], v[3:]):  # noqa: B905
        for i in range(1, n + 1):
            t = i / n
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return out


def tube(m, uv, rects):
    """Bulb with its grey coating and copper rim band, ears, yoke, bare neck with the gun, leads of the yoke with their plugs."""
    face = [Vector((p.x, geo.tube_y(p.x, p.z, 0, 0, mon.RADIUS) + 0.3, p.z)) for p in ring(248.6, 188.6, 4, 0)]
    edge = [Vector((p.x, geo.tube_y(p.x, p.z, 0, 0, mon.RADIUS) + 2.6, p.z)) for p in ring(262, 206, 14, 0)]
    out = [
        dye(
            geo.loft(
                "cone",
                [face, edge, ring(274, 226, 20, 41), *(ring(w, h, r, y) for y, w, h, r in CONE)],
                m["bits"],
                False,
            ),
            m,
            uv,
            "dag",
        )
    ]
    band = [ring(274, 226, 21, y, d) for y, d in ((42, 0.2), (42, 1.3), (58, 1.3), (58, 0.2))]
    out.append(dye(geo.loft("band", band, m["bits"], False, False), m, uv, "copper"))
    k = bits.Kit(uv, rects)
    k.at(62, 50, 114.2).box(26, 15, 0.5, "copper")  # lap of the band with its two rivets
    for q in (-6, 6):
        k.at(62 + q, 50, 114.7).tube([(2.6, 0), (1.6, 0.9)], "hinge", "z", 10)
    for x, z in EARS:
        s, t = math.copysign(1, x), math.copysign(1, z)
        k.at(x - s * 5, 58.8, z + t * 1.5, 0, 0, -90).box(16, 12, 1.4, "hinge", z=-1.4, floor=True)
        k.at(x + s * 3, 58.8, z + t * 1.5).tube([(7.2, -1.4), (7.2, 0)], "hinge", "y", 18)
        k.tube([(3.0, 0), (3.0, 0.04)], "void", "y", 12)
    # paper label on the upper side of the cone, read from behind
    a, b = Vector((0, 80, 103.0)), Vector((0, 111, 72.0))
    n = (b - a).cross(Vector((1, 0, 0))).normalized() * -1
    a, b = a + n * 1.0, b + n * 1.0
    k.at()
    k.quad([(36, b.y, b.z), (-36, b.y, b.z), (-36, a.y, a.z), (36, a.y, a.z)], "tubelabel")
    k.tube([(38, 149), (47, 151), (49, 156), (46, 162), (38, 164)], "yokewhite", "y", 32)
    k.tube([(38, 164), (40, 166), (31, 190), (28, 191)], "wire", "y", 32, "winding")
    k.tube([(28, 191), (34, 192), (34, 197), (24, 198)], "yokewhite", "y", 28)
    k.tube([(26, 199), (26, 201.4), (15, 201.4)], "black", "y", 24)
    k.tube([(26, 202.6), (26, 205), (15, 205)], "black", "y", 24)
    for ang in (0.7, 2.8):
        k.at(29 * math.cos(ang), 200, 29 * math.sin(ang), 0, -math.degrees(ang)).box(
            7, 1.6, 4, "black", z=-2, floor=True
        )
    for i in range(4):  # solder tags on the yoke
        k.at(37, 172 + i * 5, -8 + i * 2).box(5, 1.2, 3, "pin", floor=True)
    k.at()  # gun, seen through the glass of the neck
    k.tube(
        [
            (5, 212),
            (8.6, 214),
            (8.6, 226),
            (6.4, 227),
            (6.4, 233),
            (9.2, 234),
            (9.2, 241),
            (5.6, 242),
            (5.6, 249),
            (9.4, 250),
            (9.4, 254),
        ],
        "pin",
        "y",
        14,
    )
    for i in range(3):
        q = i * 2.1 + 0.5
        k.at(10.6 * math.cos(q), 0, 10.6 * math.sin(q)).tube([(1.2, 214), (1.2, 254)], "white", "y", 6)
    for i in range(7):  # pins of the base
        q = math.tau * i / 8
        k.at(5.2 * math.cos(q), 0, 5.2 * math.sin(q)).tube([(0.6, END - 1), (0.6, END + 6)], "pin", "y", 6)
    out.append(k.make("bits_tube", m["bits"]))
    out.append(geo.cylinder("neck", NECK, 160, END, "y", m["clear"], (0, 0), 24))
    return [mon.lean(o) for o in out]


def strip(name, pts, y0, y1, thick, mat):
    """Bent sheet: a line of (x, z) with a thickness, from y0 to y1."""
    side = []
    for i, p in enumerate(pts):
        a, b = Vector((*pts[max(i - 1, 0)], 0)), Vector((*pts[min(i + 1, len(pts) - 1)], 0))
        d = (b - a).normalized()
        side.append((p[0] - d.y * thick, p[1] + d.x * thick))
    return geo.prism(name, [*pts, *side[::-1]], "y", y0, y1, mat)


def frame(m, uv):
    """Floor plate, two uprights that carry the tube, the bar over it, the heat shield; and posts for the board."""
    z = m["zinc"]
    plate = geo.box("sheet", (300, 184, 1.4), (0, 252, FLOOR), z, 0)
    y, a, b = HOLE
    geo.cut(plate, [geo.prism("t", geo.rrect(2 * a, 2 * b, 11, 5, 0, y), "z", FLOOR - 3, FLOOR + 4, None)])
    o = [plate, geo.box("sheet", (300, 1.4, 9), (0, 343.4, FLOOR), z, 0)]
    for s in (-1, 1):
        lo, hi = (inside((s * 144, 60.4, q * 96))[1] for q in (-1, 1))
        foot, head = (s * 151, lo + 1.2, FLOOR), (s * 146, hi + 1.2, 412)

        def quad(p, w=18):
            return [
                (p[0] - s * 13, p[1], p[2]),
                (p[0], p[1], p[2]),
                (p[0], p[1] + w, p[2]),
                (p[0] - s * 1.4, p[1] + w, p[2]),
                (p[0] - s * 1.4, p[1] + 1.4, p[2]),
                (p[0] - s * 13, p[1] + 1.4, p[2]),
            ]

        lp = [[Vector(q) for q in quad(p)] for p in (foot, head)]
        o.append(geo.loft("upright", lp if s > 0 else [r[::-1] for r in lp], z))
        geo.shade(o[-1], 0.5)
        o.append(strip("sheet", [(s * 146, 402), (s * 134, 420), (s * 112, 425.5)][::-s], hi + 6, hi + 18, 1.4, z))
    o.append(geo.box("sheet", (228, 12, 1.4), (0, hi + 12, 425.5), z, 0))
    # grey sheet that keeps the heat of the supply from the tube, on the side away from the transformer
    o.append(geo.box("shield", (1.2, 62, 46), (-136, 300, FLOOR + 1.4), m["zinc"], 0))
    k = bits.Kit(uv)
    for x in (X0 + 8, X1 - 8):
        for yy in (Y0 + 6, Y1 - 6):
            k.at(x, yy, FLOOR + 1.4).tube([(3.2, 0), (3.2, B - FLOOR - 1.45)], "plate", "z", 6)
            k.at(x, yy, BT).screw(3.2, 0.02, 1.8)
    for x, zz in EARS:
        p = inside((x + math.copysign(3, x), 57.2, zz + math.copysign(1.5, zz)))
        k.at(*p, 0, 0, 90).screw(4.4, 0.05, 2.6)
    o.append(k.make("bits_studs", m["bits"]))
    return o


def foot(m, uv):
    """Posts between the ball dish and the floor plate."""
    k = bits.Kit(uv)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        x, y = case.AXIS[0] + 60 * math.cos(a), case.AXIS[1] + 60 * math.sin(a)
        k.at(x, y, 160).tube([(6.5, 0), (5.6, FLOOR - 160.05)], "black", "z", 14)
        k.at(x, y, FLOOR + 1.4).screw(3.6, 0.02, 2.0)
    return k.make("bits_foot", m["bits"])


def board(m, uv, rects):
    k = bits.Kit(uv, rects)
    w, d = X1 - X0, Y1 - Y0
    k.box(w, d, 1.6, "brownedge", (X0 + X1) / 2, (Y0 + Y1) / 2, B, top="mon_top")
    k.quad([(X1, Y0, B), (X0, Y0, B), (X0, Y1, B), (X1, Y1, B)], "mon_back")
    put = lambda x, y, *r: k.at(x, y, BT, *r)  # noqa: E731
    x, y = FLY  # line output transformer: dark moulding, ferrite, stub of the high voltage lead
    put(x, y).tube([(15.5, 1), (16.5, 3), (16.5, 30), (14.5, 33), (8, 34)], "flyback", "z", 28)
    put(x, y).box(12, 34, 34, "flyback", -14, 0, 1, taper=1.2)
    put(x - 4, y - 21).tube([(7.0, 1), (7.0, 36), (5.6, 38), (4.2, 48), (2.6, 49)], "flyback", "z", 18)
    # clear cup on the tube with its beige lead
    c = Vector(inside(CUP))
    n = Vector((0.55, 0.55, 0.63)).normalized()
    keep = k.m
    k.m = Matrix.Translation(c) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4()
    k.tube([(17, -2), (16, 2), (9, 5.5), (6, 10), (3, 12)], "anode", "z", 20)
    k.m = keep
    e = c + n * 11
    top = Vector((x - 4, y - 21, BT + 48))
    k.at().wire(
        smooth(
            [top, top + Vector((6, 6, 30)), top + Vector((22, 0, 70)), e + n * 36 + Vector((8, 8, -14)), e + n * 14, e]
        ),
        2.0,
        "beige",
        8,
    )
    for x, y, lx, ly, col in (
        (116, 262, 1.4, 44, "coolgrey"),
        (-34, 308, 42, 1.4, "coolblack"),
        (-112, 318, 30, 1.4, "coolgrey"),
    ):  # heat sinks: folded plates
        put(x, y).box(lx, ly, 34, col, z=1, floor=True)
        if lx < 2:
            for q in (-1, 1):
                put(x - 9, y + q * ly / 2).box(18, 1.4, 34, col, z=1, floor=True)
            k.at(x - 0.8, y, BT + 18, 0, 0).tube(
                [(8.0, -8.4), (9.2, -7.4), (9.4, -2), (12, -1.6), (12, 0)], "plate", "x", 22
            )
        else:
            for q in (-1, 1):
                put(x + q * lx / 2, y - 7).box(1.4, 14, 34, col, z=1, floor=True)
            put(x, y - 4).box(10.2, 4.4, 15, "transistor", z=6, taper=0.3, floor=True)
    for x, y, dia, h, col in ((62, 270, 16, 24, "blackcan"), (36, 254, 13, 20, "blackcan"), (10, 258, 10, 16, "navy"), (68, 296, 10, 16, "blackcan"), (-64, 254, 13, 20, "blackcan"), (-88, 292, 16, 26, "navy"), (-60, 292, 10, 16, "blackcan"), (20, 300, 8, 12, "navy")):  # fmt: skip
        put(x, y).can(dia, h, "cap" if col == "blackcan" else col)
    for x, y, r, h in ((82, 262, 6, 15), (-8, 288, 6.5, 14), (8, 318, 5, 10)):  # coils
        put(x, y).tube(
            [(r + 2, 1), (r + 2, 2.4), (r, 2.6), (r, h), (r + 2, h + 0.2), (r + 2, h + 1.6)], "wire", "z", 18
        )
    for x, y in ((30, 278), (-26, 274), (-104, 262), (48, 306)):  # film capacitors
        put(x, y, 20 * (x % 3)).box(14, 6, 11, "orange", z=1, taper=0.6, floor=True)
    for i in range(22):
        put(-116 + (i * 47) % 200, 236 + (i * 29) % 90, 90 * (i % 2)).axial(6.2, 1.1, 12.7, "resistor", "a_roo", n=6)
    for x, y in ((-16, 324), (0, 330), (-74, 324)):  # preset controls
        put(x, y).box(11, 9, 6, "blue", taper=0.3)
        k.tube([(3, 6), (3, 6.6)], "nylon", "z", 12)
    # brightness control on the rear edge, its white shaft through the rear shell
    px, pz = mon.PIN
    k.at(px, 0, pz).tube([(9.5, Y1 - 10), (9.5, Y1 - 1), (8, Y1)], "coolblack", "y", 22)
    k.tube([(4.2, Y1), (4.2, Y1 + 5), (2.9, Y1 + 5), (2.9, 368)], "white", "y", 14)
    for q in (-6, 6):
        put(px + q, Y1 - 5).box(1.4, 6, pz - BT - 4, "plate")
    # pins of the display lead, pointing forward over the front edge
    put(0, Y0 + 4).box(17.8, 5, 6, "black", taper=0.2)
    for i in range(7):
        k.at((i - 3) * 2.54, Y0 - 3.4, BT + 3).box(0.7, 10, 0.7, "goldpin", z=-0.35, floor=True)
    # socket of the neck on its coloured leads
    s = [inside((0, y, 0)) for y in (END - 3, END + 11)]
    v = (Vector(s[1]) - Vector(s[0])).normalized()
    k.m = Matrix.Translation(s[0]) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    k.tube([(14.9, 1.5), (16.5, 0), (17, 9), (13.5, 11)], "white", "z", 22)
    k.at()
    for i, col in enumerate(("w_yellow", "w_red", "w_blue", "w_green", "w_black")):
        q = math.tau * i / 5
        a = Vector(s[1]) + Vector((6 * math.cos(q), -1, 6 * math.sin(q)))
        k.wire(
            smooth(
                [
                    a,
                    a + Vector((-10, 3, -4)),
                    a + Vector((-26, -26 + i, -12)),
                    (-54 + 4 * i, 356, 240),
                    (-70 + 5 * i, 334, 206),
                    (-70 + 5 * i, 326, BT + 5),
                    (-70 + 5 * i, 326, BT),
                ],
                4,
            ),
            0.9,
            col,
            5,
        )
    return k.make("bits_monitor", m["bits"])
