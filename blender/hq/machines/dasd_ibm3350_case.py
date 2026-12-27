"""Covers and frame of the IBM 3350 string: end covers, blue doors, lids with their windows and operator panels, rear covers."""

import math

import geo
from machines import dasd_ibm3350_layout as lay
from machines.ibm7094_kit import K, box, mark

F, D = lay.F, lay.D
END = ((-400, 24), (-400, 1072), (-368, 1098), (-11, 1126), (84, 1147), (425, 1150), (425, 24))


def frame(m, arts, p, x0, name, bare=False):
    """Posts, dividers, shelf and base of one module from its left edge x0. `bare` leaves out the dark sheets that stand for what is behind."""
    k = K(arts, p)
    x1 = x0 + lay.MODULE
    k.slab(x0 + 8, x1 - 8, F + 70, D - 40, 26, 92, "trim")
    for x in (x0 + 80, x1 - 80):
        for y in (F + 114, D - 76):
            k.at(x, y, 26).tube([(26, -14), (26, 14)], "rubber", "x", 16)
            k.at()
    for x in (x0 + 2, x1 - 32):
        for y in (F + 40, D - 62):
            k.slab(x, x + 30, y, y + 30, 92, 880, "char")
    for y, w in ((F + 51, 22), (D - 62, 30)):
        k.slab(x0 + 32, x1 - 32, y, y + w, 850, 880, "char")
    if bare:
        for x, w in ((x0 + 2, 30), (x0 + lay.PITCH - 15, 30), (x1 - 32, 30)):
            k.slab(x, x + w, F + 73, D - 62, 850, 880, "char")
    else:
        k.slab(x0 + 2, x1 - 2, F + 40, D - 32, 880, 886, "trim")
        k.slab(x0, x1, F + 380, F + 384, 92, 880, "void")
    # the plates between the drives follow the lids
    wall = ((84, 886), (84, 1132), (-11, 1117), (-359, 1090), (-378, 1080), (-378, 886))
    for x, t in ((x0 + 1, 11), (x0 + lay.PITCH - 6, 12), (x1 - 12, 11)):
        k.ex(wall, x, x + t, "trim")
    if bare:
        return [k.out(name)]
    k.slab(x0 + 12, x1 - 12, 84, 88, 886, 1130, "void")
    # the shelf before the disks runs a little down to the rear
    for n in (0, 1):
        a = x0 + lay.PITCH * n
        k.ex(((-376, 890), (-330, 890), (-330, 896), (-370, 908), (-376, 908)), a + 14, a + lay.PITCH - 14, "trim")
    return [k.out(name)]


def trims(arts, p, n):
    """Panel under the lid of drive n: two bars, two screws, the latch in the middle."""
    k = K(arts, p)
    a, b = lay.LEFT[n] + 13, lay.LEFT[n] + 520
    k.slab(a, b, -380, -376, 846, 905, "trim")
    k.slab(a, b, -380, -372, 905, 908, "trim")
    c = lay.middle(n)
    for s in (-1, 1):
        k.at(c + s * 148 - 88, -383, 877).tube([(5.5, 0), (5.5, 176)], "bar", "x", 10)
        k.on((c + s * 234, -380, 895)).tube([(5, 0), (5, 2), (4, 3)], "steel", "z", 10)
        k.at()
    k.slab(c - 46, c + 46, -381.5, -368, 897, 907, "bright", 2)
    k.slab(c + 20, c + 48, -382, -380, 874, 897, "steel")
    k.slab(c + 26, c + 42, -382.2, -380, 879, 890, "void")
    return [k.out(f"trim_{n}")]


def ends(m):
    out = []
    for s, name in ((-1, "end_left"), (1, "end_right")):
        a, b = sorted((s * (lay.MODULE + 20), s * lay.W))
        o = geo.prism(name, END, "x", a, b, m["char"], 5, 2)
        a, b = sorted((s * (lay.MODULE + 1), s * (lay.MODULE + 21)))
        inner = [(min(max(y, -384), 418), z if z < 100 else z - 8) for y, z in END]
        out.append((name, [o, geo.prism(f"{name}_strip", inner, "x", a, b, m["trim"], 0)]))
    return out


def door(m, arts, p, n, power=False):
    """Blue pan of sheet metal, folded back at its edges."""
    a, b = lay.LEFT[n] + 4, lay.LEFT[n] + lay.PITCH - 3
    y, (z0, z1) = lay.DOOR, lay.DOOR_Z
    o = box("door", a, b, y, y + 27, z0, z1, m["blue"], 2.5, 2)
    geo.cut(o, [box("c", a + 4, b - 4, y + 4, y + 60, z0 + 4, z1 - 4, m["blue"])])
    if power:
        x0, x1, q0, q1 = lay.POWER
        x = lay.LEFT[n]
        pts = geo.rrect(x1 - x0, q1 - q0, 9, 4, x + (x0 + x1) / 2, (q0 + q1) / 2)
        geo.cut(o, [geo.loft("c", [geo.xz(pts, y - 5), geo.xz(pts, y + 20)], m["blue"])])
    k = K(arts, p)
    x = b - 18 if n % 2 == 0 else a + 18
    k.slab(x - 14, x + 14, y + 20, y + 26, 585, 645, "steel", 1)
    k.slab(x - 5, x + 5, y + 26, y + 36, 600, 630, "steel", 1)
    if n % 2:
        x0, x1, q0, q1 = lay.BADGE
        g = lay.LEFT[n]
        k.slab(g + x0, g + x1, y - 1.2, y + 1, q0, q1, "panel")
        k.on((g + (x0 + x1) / 2, y - 1.4, (q0 + q1) / 2)).label("badge", x1 - x0, q1 - q0)
    return [mark(q, f"door_front_{n}") for q in (o, k.out(f"door_{n}_bits"))]


def power_panel(arts, p, n):
    """Switches of the A2 behind the opening of its right door. They stand on the machine, not on the door."""
    x0, x1, z0, z1 = lay.POWER
    k, lamp = K(arts, p), K(arts, p)
    g, y = lay.LEFT[n], lay.DOOR + 29
    cx, cz, w, h = g + (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0 + 16, z1 - z0 + 16
    k.slab(cx - w / 2, cx + w / 2, y, y + 6, cz - h / 2 - 26, cz + h / 2, "panel")
    for q in (k, lamp):
        q.on((cx - w / 2, y - 0.3, cz + h / 2))
    k.label("power", w, h, w / 2, -h / 2)
    for x in (23, 51):
        toggle(k, x, -22, "ivory")
    k.slab(82, 112, -34, -9, 0, 3, "trim")
    lamp.slab(84, 110, -32, -11, 1, 7, "lens", 1)
    lamp.label("power_on", 24, 19, 97, -21.5, 7.1)
    k.slab(84, 110, -66, -47, 0, 2, "red")
    k.label("power_sw", 26, 19, 97, -56.5, 2.2)
    toggle(k, 104, -56.5, "ivory", 2)
    return [k.out("bits_power"), mark(lamp.out("bits_power_on"), "lamp_power")]


def toggle(k, x, y, col, z=0.0, s=-1):
    k.slab(x - 3.4, x + 3.4, y - 7, y + 7, z, z + 0.8, "void")
    k.slab(x - 2.4, x + 2.4, *sorted((y, y + s * 6)), z, z + 8, col, 1.2)


def lid(m, arts, p, glass, n):
    """The moulded front cover: a deep window frame in front, a flat top with the raised housing of the operator panel."""
    a = lay.LEFT[n]
    # the outer edges at both sides are cut off, 9 mm wide
    q = lay.LID
    cut = [
        (q[0][0] + 9, q[0][1]),
        (q[1][0] + 9, q[1][1] - 3),
        (q[2][0] + 3, q[2][1] - 8),
        (q[3][0], q[3][1] - 9),
        (q[4][0], q[4][1] - 9),
        *q[5:],
    ]
    o = geo.loft(
        "lid", [geo.yz(t, x) for t, x in ((cut, a + 4), (q, a + 13), (q, a + 520.5), (cut, a + 529.5))], m["white"]
    )
    geo.bevel(o, 1.2, 1, 15)
    x0, x1, z0, z1 = lay.RECESS
    g0, g1, h0, h1 = lay.GLASS

    def loop(t, y):  # t 0 at the face, 1 at the glass
        mix = [u + (v - u) * t for u, v in ((x0, g0), (x1, g1), (z0, h0), (z1, h1))]
        return geo.xz(
            geo.rrect(
                mix[1] - mix[0], mix[3] - mix[2], 34 - 4 * t, 5, a + (mix[0] + mix[1]) / 2, (mix[2] + mix[3]) / 2
            ),
            y,
        )

    geo.cut(o, [geo.loft("c", [loop(-0.4, -439), loop(1, -390), loop(1.01, -381)], m["white"])])
    o.data.materials.append(m["under"])
    for f in o.data.polygons:
        c = f.center
        if (f.normal.z < -0.5 and c.y > -380) or (f.normal.y > 0.5 and c.y < -375 and abs(c.y + 383) < 2):
            f.material_index = len(o.data.materials) - 1
    gl = K({"flat": arts["clear"], "rects": {}}, glass)
    q = loop(1.02, -389)
    i = gl._add([tuple(v) for v in q])
    gl.poly(
        list(range(i, i + len(q))), "window"
    )  # nearly black from outside, smoke from inside: the glass is one-sided
    j = gl._add([(v.x, v.y + 1, v.z) for v in q])
    gl.poly(list(reversed(range(j, j + len(q)))), "inner")
    k = K(arts, p)
    ribs(k, a)
    geo.cut(o, [recess(m, a)], m["panel"])
    out = [o, housing(m, a), k.out(f"bits_lid_{n}"), gl.out(f"bits_glass_{n}")]
    lamp = keys(arts, p, a, lay.ADDRESS[n])
    return [mark(x, f"lid_{n}") for x in [*out, lamp[0]]] + [mark(lamp[1], f"lamp_ready_{n}")]


def under(y):
    """Height of the lid's underside at y."""
    return 1095 + (y + 359) * 27 / 348 if y < -11 else 1122 + (y + 11) * 20 / 95


def rib(k, p, q, w0, w1, h0, h1):
    """Moulded rib from p to q on the underside: broad at its root, narrow at its ridge, width and height change along it."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    size = math.hypot(dx, dy)
    rows = []
    for (x, y), w, h in ((p, w0, h0), (q, w1, h1)):
        pts = ((-0.5, -1), (-0.34, 0.72), (-0.14, 1), (0.14, 1), (0.34, 0.72), (0.5, -1))
        u = [(x - dy / size * w * r, y + dx / size * w * r, t) for r, t in pts]
        rows.append(k._add([(a, b, under(b) + 1 if t < 0 else under(b) - h * t) for a, b, t in u]))
    m, n = rows
    for i in range(5):
        k.poly([m + i, m + i + 1, n + i + 1, n + i], "under")
    k.poly([m + i for i in reversed(range(6))], "under")
    k.poly([n + i for i in range(6)], "under")


def ribs(k, a):
    """Underside: five ribs from a boss, two of them broken near it, the latch, the lead of the panel, hinge plates."""
    hub = (a + 220, -239)
    k.at()
    for p, q, *size in (
        (hub, (30, -368), 13, 11, 12, 8),
        (hub, (336, -368), 12, 10, 12, 8),
        (hub, (201, -219), 8, 9, 10, 8),
        ((192, -209), (43, -31), 11, 8, 11, 5),
        (hub, (262, -233), 9, 17, 9, 11),
        ((272, -231), (522, -174), 17, 10, 13, 7),
        (hub, (257, -217), 5, 12, 8, 10),
        ((266, -211), (495, -38), 17, 10, 13, 6),
    ):
        p = p if p is hub else (p[0] + a, p[1])
        rib(k, p, (q[0] + a, q[1]), *size)
    k.at(hub[0], hub[1], 0).tube([(5, 1088), (9, 1091), (10, 1096), (10, 1108)], "under", "z", 14)
    k.at()
    for x in (a + 11, a + 510):  # pads on the side walls
        k.slab(x, x + 12, -228, -186, 1094, 1112, "under")
    for x in (a + 5, a + 522):  # rims at the sides
        k.ex(
            ((-359, 1083), (-11, 1110), (60, 1124), (60, 1138), (-11, 1124), (-359, 1097), (-383, 1086), (-383, 1070)),
            x,
            x + 6,
            "under",
        )
    latch(k, a)
    back(k, a)
    for x in (a + 14, a + 511):
        k.slab(x, x + 8, -10, 90, 1098, 1122, "steel")
    k.wire([(a + 505, -240, 1098), (a + 508, -120, 1100), (a + 506, 0, 1106), (a + 500, 70, 1112)], 3, "rubber", 6)


def latch(k, a):
    """Inside of the window: the black box of the latch between two upright clips, two small hooks farther out."""
    k.slab(a + 207, a + 313, -386, -375, 930, 1055, "gloss", 2)
    for z in (930, 1043):
        k.slab(a + 207, a + 313, -375, -371, z, z + 12, "gloss")
    k.slab(a + 252, a + 268, -375, -372, 1044, 1052, "trim")
    for x in (188, 333):
        k.slab(a + x - 9, a + x + 9, -386, -383.5, 925, 1066, "steel")
        for u in (-9, 7):
            k.slab(a + x + u, a + x + u + 2, -383.5, -378, 940, 1058, "steel")
        k.on((a + x, -383.5, 932), (-1, 0, 0)).tube([(5, 0), (5, 3), (3, 4.5)], "bright", "z", 10)
        k.at()
    for x in (75, 455):
        k.slab(a + x - 8, a + x + 8, -386, -377, 1030, 1048, "trim", 1)


def back(k, a):
    """Rear of the operator panel as it is seen in the open lid: a pale plate, the blocks of the switches and black leads."""
    k.slab(a + 340, a + 514, -322, -228, 1099, 1106, "ivory", 1)
    for x, y, w, d, h, c in (
        (362, -300, 26, 16, 14, "trim"),
        (362, -256, 24, 22, 18, "trim"),
        (400, -270, 28, 20, 12, "ivory"),
        (400, -248, 26, 12, 18, "trim"),
        (440, -262, 30, 24, 14, "bar"),
    ):
        k.slab(a + x, a + x + w, y, y + d, 1099 - h, 1099, c)
    for x in (396, 440):
        k.slab(a + x, a + x + 34, -314, -290, 1098.4, 1099, "void")
    for i in range(6):
        x = a + 368 + 14 * i
        k.wire(
            [(x, -262, 1084), (x + 16, -224, 1080), (a + 470, -226 + 3 * i, 1082), (a + 505, -240 + 4 * i, 1092)],
            1.3,
            "gloss",
            5,
        )


def tilt(a):
    x, y, z, t, w, h = lay.PANEL
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    return (a + x, y, z), (0, c, s), (0, -s, c)


def housing(m, a):
    """Raised wedge that carries the operator panel, with the recess for its plate."""
    x, y, z, t, w, h = lay.PANEL
    side = ((-353, 1112), (-353, 1121), (-271, 1181), (-215, 1181), (-10, 1149), (-10, 1138))
    loops = []
    for x0, s in ((a + x - 9, -1), (a + x + w + 6.5, 1)):
        flare = 24 if s < 0 else 1
        loops.append([(x0 + s * flare * (1181 - q) / 65, r, q) for r, q in side])
    o = geo.loft("housing", loops, m["white"])
    geo.bevel(o, 4, 2, 25)
    geo.cut(o, [recess(m, a)], m["panel"])
    return o


def recess(m, a):
    """Cutter of the operator panel; it goes a little into the lid below the housing too."""
    x, y, z, t, w, h = lay.PANEL
    pts = geo.rrect(w, h, 6, 4, w / 2, h / 2)
    c = geo.loft("c", [geo.xy(pts, -8), geo.xy(pts, 25)], m["panel"])
    return geo.move(c, (a + x, y, z), (t, 0, 0))


def keys(arts, p, a, address):
    org, up, n = tilt(a)
    k, lamp = K(arts, p), K(arts, p)
    for q in (k, lamp):
        q.on([org[i] - 8 * n[i] for i in range(3)], (1, 0, 0), up)
    lamp.slab(8, 32, 44, 60, 0, 9, "green", 1.2)
    lamp.label("ready", 21.6, 13.6, 20, 52, 9.1)
    lamp.slab(9.5, 30.5, 51, 52, 9, 10, "green")
    k.slab(44, 68, 45, 61, 0, 9, "keyblue", 1.2)
    k.label("attention", 21.6, 13.6, 56, 53, 9.1)
    k.slab(77, 101, 44, 60, 0, 4, "grey", 0.8)
    k.label("rw", 22.4, 14.4, 89, 52, 4.1)
    toggle(k, 96, 52, "gloss", 4.1, 1)
    k.slab(9, 33, 11, 28, 0, 4, "ivory", 0.8)
    k.label("start", 22.4, 15.4, 21, 19.5, 4.1)
    toggle(k, 28, 19.5, "gloss", 4.1)
    k.slab(78, 102, 11, 21, 0, 0.6, "void")
    for i in range(4):
        y = 55 - 12.5 * i
        k.slab(126, 160, y - 5.6, y + 5.6, 0, 0.6, "void")
        k.slab(126, 160, y - 6.4, y - 5.6, 0, 1.6, "panel")
    k.label(f"digits_{address}", 29, 10, 143, 55, 0.9)
    return k.out("bits_keys"), lamp.out("bits_ready")
