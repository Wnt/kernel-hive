"""What the case of the Symbolics console display hides: the picture tube with its yoke, the video amplifier on its neck, and the L-shaped
chassis of the back with the power supply, the deflection board and the console controller. Frame of mon_xl1200_case.
Sources and estimates: mon_xl1200.sources.md, "Inside"."""

import math

import geo

from machines import mon_xl1200_case as case
from machines import mon_xl1200_layout as lay
from machines import mon_xl1200_rear as back
from machines.mon_xl1200_parts import ABOVE, FRONT, REAR, Kit, chips, fit, sheet, triangulated

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

CZ = case.CZ
WALL = 204.0  # front wall of the white metal lining, behind the head's trunk
YOKE = (190.0, 284.0)


def board(m, arts, b, origin, axes, outline=None, more=None):
    k = Kit(arts, origin, axes)
    sheet(k, b, outline)
    chips(k, b)
    fit(k, b)
    if more:
        more(k, b)
    return triangulated(k.make("bits_" + b.name, m["inside"]))


# --- controller -------------------------------------------------------------------------------


def _sockets(k, b):
    """Inner bodies of the connectors at the rear edge, of the two pairs of modular sockets at the front corners."""
    ox, oy, _ = lay.CTRL
    s = back.SOCKETS

    def at(name, y=262.0):
        return k.at(s[name][0] - ox, y, 0)

    at("d25").box(53, 11, 12.4, "socket", y=-1, z=1.2)
    for i in range(13):
        k.box(0.8, 9, 0.8, "pin", x=(i - 6) * 2.77, y=-9.6, z=6.6)
        k.box(0.8, 0.8, 6.6, "pin", x=(i - 6) * 2.77, y=-13.6, z=0)
    at("din").box(19, 18, 19.0, "socket", y=-6, z=0.2, taper=1.0)
    for i in range(3):
        k.wire([((i - 1) * 3.2, -14.8, 9), ((i - 1) * 4.6, -19, 5), ((i - 1) * 5.4, -20, -0.2)], 0.5)
    for n in ("bnc_out", "bnc_in"):
        at(n).box(14.6, 15, 14.6, "socket", y=-4, z=0.4, taper=0.4)
        k.turned([(4.4, -14.4), (4.4, -11.4)], "heat", "y", 14, z=8)
        k.turned([(1.6, -16.0), (1.6, -14.4)], "gold", "y", 10, z=8)
    at("hirose").box(34, 1.2, 17, "tape", y=-9, z=1)  # the film with its gilt lines from the round socket
    k.turned([(8.0, -8.4), (8.0, 0)], "tincan", "y", 18, z=8.6)
    for i in range(12):
        k.box(0.8, 1.6, 9.0, "copper", x=(i - 5.5) * 2.5, y=-10.2, z=0.2)
    # white comb of the supply's lead at the left, the socket of the deflection board at the right
    k.at(28, 249, 0).box(63, 7, 9, "ivory", z=0.2)
    for i in range(15):
        k.box(1.1, 9, 1.1, "pin", x=(i - 7) * 3.96, y=5, z=6)
    k.at(407, 246, 0).box(47, 11, 12.0, "socket", z=0.2)
    for i in range(13):
        k.box(1.6, 5, 4.0, "black", x=(i - 6) * 3.3, y=-6, z=2)
    for x, y in ((820, 105), (1428, 117), (376, 40), (200, 92)):
        a, h = b.mm(x, y)
        k.at(a, h, 0).turned([(4.0, 0), (4.0, 1.4), (2.8, 2.8)], "solder", n=14)
    # modular sockets, block by block behind the slanting faces of the foot
    for (x0, y0), (x1, y1) in case.JACKS.values():
        d = Vector((x1 - x0, y1 - y0, 0)).normalized()
        turn = math.degrees(math.atan2(d.y, d.x))
        n = Vector((-d.y, d.x, 0))
        mid = Vector(((x0 + x1) / 2 - ox, (y0 + y1) / 2 - oy, 0)) + n * 11.4
        k.at(mid.x, mid.y, 0, turn).box(27.0, 17.0, 17.0, "socket", z=1.6)
        for i in range(12):
            k.box(0.7, 12, 0.3, "gold", x=(i - 5.5) * 2.0, z=18.6)
    for i in range(3):  # the stand-offs of the chassis
        for h in (52, 236):
            k.at(60 + 172 * i, h, -1.6).tube([(2.8, -5.0), (2.8, 0)], "brass", "z", 8)


def controller(m, arts):
    b = lay.controller()
    return [board(m, arts, b, lay.CTRL, ABOVE, lay.front_edge(b.w), _sockets)]


# --- boards of the back -----------------------------------------------------------------------


def _to3(k, x, y):
    k.at(x, y, 2.6)
    k.turned([(12.6, 0), (12.6, 2.0)], "ivory", n=20)
    k.box(14, 38, 1.6, "tincan", z=1.6, taper=0.4)
    k.turned([(11.0, 2), (11.0, 9.4), (10.0, 10.2)], "tincan", n=24)
    for s in (-1, 1):
        k.turned([(3.2, 3.2), (3.2, 5.0), (2.2, 5.8)], "solder", n=10, y=s * 15.2)


def _deflection(k, b):
    """The aluminium plate that cools the transistors, at the board's left edge."""
    k.at(-20, 234, 0).box(41, 322, 2.6, "plate")
    for y in (240, 155):
        a, h = b.mm(1325, {240: 540, 155: 815}[y])
        _to3(k, a, h)
    a, h = b.mm(1330, 288)
    k.at(a, h, 2.6).box(24, 7, 5, "tincan")
    k.box(9, 20, 3, "black")
    for y in (948, 990, 1028):
        a, h = b.mm(1365, y)
        k.at(a, h, 2.6).box(30, 9.4, 9.4, "white", taper=0.4)
        for s in (-1, 1):
            k.wire([(s * 14.6, 0, 4.6), (s * 19, 0, 4.6), (s * 20, 0, -2)], 0.5)
    for y in (1075, 1115):
        a, h = b.mm(1330, y)
        k.at(a, h, 2.6).box(17, 11, 1.6, "ivory")
        k.box(10, 9, 4.2, "transistor", x=3, z=1.6)
        k.turned([(2.4, 1.6), (2.4, 3.4)], "solder", n=10, x=-5)
    a = b.mm(1615, 1330)[0]
    k.at(a, 6, 0).box(47, 9, 9.5, "socket", z=0.2)
    for x, y in ((1255, 183), (1715, 190), (1705, 618), (1697, 1035)):
        a, h = b.mm(x, y)
        k.at(a, h, 0 if x > 1370 else 2.6).screw(3.0)


def deflection(m, arts):
    return [board(m, arts, lay.deflection(), lay.DEFL, FRONT, None, _deflection)]


def _supply(k, b):
    """Brass plate with seven transistors in a row of clamps, and the lead to the inlet tied along it."""
    k.at(147, 208, 0).box(52, 272, 2.4, "brassplate")
    k.at(110, 108, 0).box(24, 72, 2.4, "brassplate")
    for x, y in ((585, 355), (585, 445), (585, 632), (510, 932), (510, 980), (510, 1030), (510, 1075)):
        a, h = b.mm(x, y)
        k.at(a, h, 2.4).box(16, 11, 4.4, "transistor", z=0.3)
        k.box(9, 10.4, 1.4, "transistor", x=9.6, z=0.3)
        k.turned([(2.8, 1.7), (2.8, 3.2), (2.0, 4.0)], "solder", n=10, x=9)
        for i in range(3):
            k.wire([(-8, (i - 1) * 2.54, 2.2), (-12, (i - 1) * 2.54, 2.2), (-13, (i - 1) * 2.54, -2)], 0.4)
    ties = [(565, 258), (565, 565), (570, 912)]
    for x, y in ties:
        a, h = b.mm(x, y)
        k.at(a, h, 2.4).turned([(6.2, 0), (6.2, 6), (3.4, 6.4), (3.4, 8.4)], "ivory", n=14)
        k.box(24, 7, 3, "ivory", x=14, z=6)
    path = [
        (365, 190, 14),
        (430, 152, 20),
        (530, 170, 24),
        (600, 250, 17),
        (635, 370, 15),
        (615, 480, 16),
        (590, 580, 17),
        (590, 700, 34),
        (603, 800, 34),
        (610, 910, 17),
        (640, 1010, 15),
        (640, 1070, 16),
        (590, 1105, 24),
    ]
    pts = [(*b.mm(x, y), z) for x, y, z in path]
    for i, col in enumerate(("wred", "wblack", "whitewire", "wblack")):
        q = 2 * math.pi * i / 4
        dx, dz = 2.0 * math.cos(q), 2.0 * math.sin(q)
        k.at().lead([(x + dx, h + dx * 0.4, z + dz) for x, h, z in pts], 1.7, col, 6, 4)
    for x, y in ((130, 175), (690, 168), (690, 650), (152, 655), (178, 1100), (690, 870)):
        a, h = b.mm(x, y)
        k.at(a, h, 0 if x < 540 else 2.4).screw(2.8)
    a, h = b.mm(632, 1012)
    k.at(a, h, 2.5).label("bauart", 27, 27)


def supply(m, arts):
    """The supply, and the sheet beside it that stands between it and the neck of the tube."""
    x = -44.0
    shade = geo.box("shadesheet", (1.2, 58, 168), (x, 254, 162), m["zinc"], 0.4, 1)
    foot = geo.box("shadesheet", (12, 1.2, 168), (x - 5.4, 280.4, 162), m["zinc"], 0.4, 1)
    return [board(m, arts, lay.supply(), lay.SUPP, FRONT, lay.SUPPLY_OUTLINE, _supply), shade, foot]


def guard(m, arts):
    """Brass sheet over the sockets, with its two earth marks."""
    ob = geo.box("shield", (125, 1.4, 76), (7.5, 263, 70), m["brass"], 0.4, 1)
    lip = geo.box("shield", (125, 14, 1.4), (7.5, 269.6, 70), m["brass"], 0.4, 1)
    k = Kit(arts, (-55, 262.2, 70), FRONT)
    k.at(14, 66, 0.12).label("earthmark", 13, 13)
    k.at(98, 66, 0.12).label("earthmark", 13, 13)
    for x, y in ((8, 68), (117, 70), (8, 8)):
        k.at(x, y, 0).screw(2.8)
    return [ob, lip, k.make("bits_guard", m["inside"])]


def chassis(m, arts):
    """L of sheet metal: a tray under the controller whose two sides rise to a triangle at the back, and the plates that carry the boards."""
    z0, y0, y1 = 4.4, 46.0, 287.0
    out = [geo.box("tray", (471, y1 - y0, 1.6), (0, (y0 + y1) / 2, z0), m["chromate"], 0)]
    for s in (-1, 1):
        side = [(y0, z0), (y1, z0), (y1, 66), (y1 - 8, 66), (y1 - 48, 30), (y0 + 8, 30), (y0, 24)]
        out.append(geo.prism("side", side, "x", s * 236.3 - 0.8, s * 236.3 + 0.8, m["chromate"]))
        out.append(geo.box("ear", (18, 1.6, 62), (s * 227.6, y1 - 0.6, z0), m["chromate"], 0))
    # plate behind the sockets and plate of the inlet
    out.append(geo.box("plate", (300, 1.4, 48), (-10, 287.4, 20), m["brass"], 0))
    out.append(geo.box("plate", (100, 1.4, 66), (-116, 284.2, 62), m["brass"], 0))
    k = Kit(arts, (0, 283.4, 0), FRONT)
    x, z = back.SWITCH
    k.at(x, z, 0).box(27, 33, 17, "black", taper=1.0)
    for i, sx in enumerate((-6, 6)):
        k.box(6.5, 9, 15, "spade", x=sx, y=-7, z=17, taper=0.6)
        k.at().lead(
            [
                (x + sx, z - 7, 31),
                (x + sx + 3, z - 24, 42),
                (x + 24 + 5 * i, z - 34, 38),
                (x + 40, z - 20 - 6 * i, 30),
                (x + 44, z - 5 - 6 * i, 27),
            ],
            1.7,
            ("wred", "whitewire")[i],
            6,
            4,
        )
        k.at(x, z, 0)
    x, z = back.INLET
    k.at(x, z - 4, 0).box(29, 46, 25, "black", taper=0.8)
    k.turned([(4.2, 0), (4.2, 5), (3, 6.4)], "solder", n=12, y=31)
    k.at().lead(
        [(x, z + 27, 6), (x - 12, z + 25, 14), (x - 24, z + 14, 22), (x - 25, z - 12, 26), (x - 16, z - 18, 26)],
        1.5,
        "wyellow",
        6,
        4,
    )
    out.append(k.make("bits_inlet", m["inside"]))
    # the flat inner side of the ribbed field, and the two walls beside the hump
    for s in (-1, 1):
        a, b = sorted((s * (back.HX + 1), s * back.WING))
        out.append(geo.box("inner", (b - a, 1.2, 300), ((a + b) / 2, back.FLOOR - 4.2, 116), m["shell"], 0))
    # bosses of the four screws, moulded on the cover
    for x, z in back.SCREWS:
        out.append(geo.cylinder("boss", 8.4, 274, 284.6, "y", m["shell"], (x * 1.0, z), 18))
    return out


# --- tube -------------------------------------------------------------------------------------


def ring(w, h, r, y):
    return geo.xz(geo.rrect(w, h, r, 6, 0, CZ), y)


def tube(m, arts):
    """19-inch tube: bulb with its dark coat, tension band with four ears, neck and base."""
    w, h = case.GLASS
    edge = [Vector((p.x, geo.tube_y(p.x, p.z, CZ, case.APEX, case.RADIUS) + 0.4, p.z)) for p in ring(w, h, 7, 0)]
    cone = [
        edge,
        ring(w + 6, h + 6, 10, 44),
        ring(w + 6, h + 6, 10, 58),
        ring(w - 10, h - 10, 24, 78),
        ring(300, 246, 60, 110),
        ring(226, 196, 74, 142),
        ring(152, 140, 66, 172),
        ring(104, 102, 50, 196),
        ring(70, 70, 34, 214),
    ]
    out = [geo.loft("cone", cone, m["dag"], False, True)]
    y = ((40, 0), (40, 1), (62, 1), (62, 0))
    out.append(geo.loft("band", [ring(w + 6.6 + 3 * e, h + 6.6 + 3 * e, 11, q) for q, e in y], m["zinc"], False, False))
    for sx in (-1, 1):
        for sz in (-1, 1):
            ear = geo.box("ear", (26, 2.0, 16), (0, 0, -8), m["zinc"], 0.4, 1)
            out.append(geo.move(ear, (sx * 193, 42, CZ + sz * 158), (0, -45 * sx * sz, 0)))
    k = Kit(arts)
    k.turned([(18, 200), (14.6, 218), (14.6, 304), (13.0, 307), (13.0, 309)], "lens", "y", 24, z=CZ)
    k.turned([(17.4, 292), (17.4, 299)], "band", "y", 24, z=CZ)
    k.turned([(12.4, 309), (12.4, 315)], "socket", "y", 18, z=CZ)
    # anode cup on the bulb, where the red lead arrives
    k.at(-96, 116, CZ + 78, 0, -38, -32).tube([(22, -8), (20, 1.6), (13, 5), (6, 8), (5, 13)], "blackplastic", "z", 22)
    out.append(k.make("bits_tube", m["inside"]))
    return out


def yoke(m, arts):
    """Deflection yoke: eight-sided flange, open cage over the copper windings, collar with the picture magnets."""
    y0, y1 = YOKE
    k = Kit(arts)
    k.m = Matrix.Translation((0, 0, CZ))
    hole = 24.0

    def ringed(prof, col, n=32):
        rows = []
        for r, y in prof:
            rows.append(
                k._add(
                    [
                        (r * math.cos(2 * math.pi * (i + 0.5) / n), y, r * math.sin(2 * math.pi * (i + 0.5) / n))
                        for i in range(n)
                    ]
                )
            )
        for a, b in zip(rows, rows[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                q = [a + i, b + i, b + j, a + j]
                k.poly(q if prof[-1][1] > prof[0][1] else q[::-1], col)

    ringed(
        [(52, y0 + 30), (52, y0 + 28), (72, y0 + 28), (76, y0 + 26), (76, y0 + 22), (74, y0 + 20), (52, y0 + 20)],
        "yokeblack",
        8,
    )
    # windings and core, hollow so that the neck runs through
    ringed([(56, y0 + 14), (50, y0 + 12), (50, y0 + 30), (45.6, y0 + 34), (45.6, y1 - 22), (hole, y1 - 20)], "copper")
    ringed([(48.6, y0 + 44), (49, y0 + 45), (49, y0 + 62), (48.6, y0 + 63)], "blackplastic")
    for a, b, r in ((y0 + 28, y0 + 40, 53.6), (y1 - 28, y1 - 18, 52.0)):
        ringed([(46, a), (r, a), (r, b), (46, b)], "yokeblack")
    for i in range(6):  # bars of the cage
        q = 60 * i + 12
        k.m = (
            Matrix.Translation((0, 0, CZ))
            @ Matrix.Rotation(math.radians(q), 4, "Y")
            @ Matrix.Translation((0, (y0 + y1) / 2 + 6, 47.0))
        )
        n = 5
        for j in range(n):
            t = (j - (n - 1) / 2) * 7.0
            k.box(7.4, y1 - y0 - 58, 5.4, "yokeblack", x=t, z=-(t * t) / 104)
    k.m = Matrix.Translation((0, 0, CZ))
    ringed(
        [
            (46, y1 - 18),
            (36, y1 - 18),
            (36, y1 - 4),
            (31, y1 - 2),
            (31, y1 + 4),
            (26, y1 + 4),
            (hole - 4, y1 + 4),
            (hole - 8, y1 + 4),
        ],
        "yokeblack",
    )
    for q in (28, 152, 268):  # blobs of glue on the collar
        a = math.radians(q)
        k.turned(
            [(3, y1 - 18), (6.4, y1 - 15), (5.0, y1 - 9), (1.4, y1 - 7)],
            "band",
            "y",
            10,
            x=38 * math.cos(a),
            z=38 * math.sin(a),
        )
    return [k.make("bits_yoke", m["inside"], 30)]


def _amplifier(k, b):
    """Parts of the video amplifier on the side towards the tube, seen past its edge: heads down, so built with z negative."""
    keep = k.m
    k.at(14, 86, -1.6)
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y")
    k.box(22, 24, 24, "ivory", taper=0.4)
    k.at(16, 105, -1.6)
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y")
    k.box(26, 6, 12, "redbrown")
    k.at(17, 17, -1.6)
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y")
    k.lying(5.4, 26, "violetcan")
    k.at(35, 44, -1.6)
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y")
    k.turned([(16.5, 0), (16.5, 7), (15.6, 8)], "ivory", n=20)
    k.at(58, 46, 0).turned([(4.4, 0), (4.4, 1.2), (3.2, 3.0)], "solder", n=6)
    k.at(58, 46, -1.6)
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y")
    k.box(12, 10, 9, "wblue", taper=0.6)
    k.at(56, 84, -1.6)
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y")
    k.box(5, 26, 12, "plate")
    for i in range(5):
        k.at(50 - i * 7, 28, -1.6)
        k.m = k.m @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")
        k.axial(6.4, 1.25, 11, "resistor", n=6)
    k.m = keep


def amplifier(m, arts):
    return [board(m, arts, lay.neck(), lay.NECK, REAR, lay.NECK_OUTLINE, _amplifier)]


def high_voltage(m, arts):
    """The metal box with the high-voltage supply in the upper corner, its red lead to the bulb and the notices beside it."""
    x0, x1, y0, y1, z0, z1 = HV
    box = geo.box("hvbox", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["zinc"], 0.8, 2)
    k = Kit(arts, (x0, y1, z0), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
    w = x1 - x0
    k.at(-w * 0.45, 66, 0.2)
    n, (u0, v0, u1, v1) = k._add([(-17, -15.3, 0), (17, -15.3, 0), (0, 15.3, 0)]), k.rects["volt"][0]
    k.poly([n, n + 1, n + 2], [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1)])
    for a, h in ((-8, 8), (-w + 8, 8), (-8, z1 - z0 - 8), (-w + 8, z1 - z0 - 8)):
        k.at(a, h, 0).screw(2.6)
    return [box, k.make("bits_hv", m["inside"])]


HV = (-234.0, -118.0, 206.0, 230.0, 326.0, 448.0)


def lining(m):
    """White metal box behind the head; the tube's neck comes through its round hole."""
    x, z0, z1, y1 = 237.5, 44.0, 452.0, 268.0
    t = 1.2
    front = geo.box("lining", (2 * x, t, z1 - z0), (0, WALL, z0), m["white"], 0)
    geo.cut(front, [geo.cylinder("c", 118, WALL - 9, WALL + 9, "y", None, (0, CZ), 48)], m["white"])
    out = [front, geo.box("lining", (2 * x, y1 - WALL, t), (0, (WALL + y1) / 2, z1 - t), m["white"], 0)]
    for s in (-1, 1):
        out.append(geo.box("lining", (t, y1 - WALL, z1 - z0), (s * x, (WALL + y1) / 2, z0), m["white"], 0))
    return out
