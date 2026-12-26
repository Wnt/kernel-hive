"""The face whose doors are off: the gauges of the refrigeration unit, and the wiring side of a logic chassis in its hinged frame."""

import math

import geo
from machines import cdc6600_wires_art as wires

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

PANEL_D = 62.0  # navy panel
BACK = 185.0  # the drawn wiring
SHEET = 128.0  # white sheet that carries the modules


def sz(px, py):
    """A point of the measured front picture (1.25 mm a unit) as s, z."""
    return 1700 - 1.25 * px, 2035 - 1.25 * py


def print_at(f, m, arts, name, s, z, d, w, h):
    return geo.decal("print", w, h, (f.k * s, d, z), (1, 0, 0), (0, 0, 1), m["print"], arts[name])


def gauges(f, m, arts):
    d = PANEL_D
    out = [f.box("navy", (70, 562), (d, d + 3), (1140, 1972), m["cd_navy"])]

    def label(name, px, py):
        s, z = sz(px, py)
        out.append(print_at(f, m, arts, name, s, z, d - 0.4, *arts["size"][name]))

    def fuse(px, py, mark=False):
        s, z = sz(px, py)
        c = (f.k * s, z)
        out.append(geo.cylinder("fuse", 10.5, d - 9, d + 1, "y", m["cd_black"], c, 10))
        out.append(geo.cylinder("fuse", 8.2, d - 25, d - 8, "y", m["cd_ivory"], c, 10))
        if mark:
            out.append(print_at(f, m, arts, "fuse", s, z - 17, d - 1.4, *arts["size"]["fuse"]))

    def lamp(px, py, mat, name):
        s, z = sz(px, py)
        out.append(geo.cylinder("lamp", 6.8, d - 3, d + 1, "y", m["cd_dark"], (f.k * s, z), 8))
        out.append(geo.cylinder("lens_" + name, 4.8, d - 8, d - 2, "y", m[mat], (f.k * s, z), 8))

    label("TEMPERATURE", 1055, 105)
    label("HIGH", 1040, 115)
    label("LOW", 1072, 115)
    for i in range(4):
        y = 129 + 29.3 * i
        label(f"CHASSIS   {i + 1}", 1003, y)
        for x, name in ((1040, "high"), (1072, "low")):
            lamp(x, y, "cd_lamp", f"{name}_{i + 1}")
        for x in (1119, 1150, 1181):
            fuse(x, y, True)
    s0, z0 = sz(1197, 236)
    s1, z1 = sz(1106, 105)
    out.append(f.box("plate", (s0, s1), (d - 1, d + 1), (z0, z1), m["cd_bezel"]))
    label("CHASSIS POWER", 1150, 109)
    label("ALL FUSES SLO-BLO", 1150, 116)
    for y, a, b in ((254, "OUTLET", "15 AMP"), (312, "SIGNAL CIRCUIT", "1½ AMP")):
        fuse(978, y)
        label(a, 978, y - 13)
        label(b, 978, y + 14)
    lamp(1214, 259, "cd_amber", "compressor")
    label("COMPRESSOR", 1214, 245)
    label("ON", 1214, 273)
    label("CONDENSER", 1092, 250)
    out += gauge(f, m, arts, "condenser", 1097, 314, -28, (112, 196))
    for i, (x, y, red) in enumerate(((1002, 458, (72, 92)), (1199, 459, (66, 121)), (1002, 602, (-2, 88)), (1199, 604, (24, 90)))):
        label(f"CHASSIS {i + 1}", x - 4, y - 64)
        out += gauge(f, m, arts, "dial", x, y, 3, red)
    return out


def gauge(f, m, arts, name, px, py, value, red):
    """Pressure gauge: black flanged ring, printed dial, a black pointer and the two red limits, knob, closing screw."""
    s, z = sz(px, py)
    x, d, r = f.k * s, PANEL_D, 72.0
    n = 32

    def ring(rad, y):
        return [geo.Vector((x + rad * math.cos(2 * math.pi * i / n), y, z + rad * math.sin(2 * math.pi * i / n))) for i in range(n)]

    out = [geo.loft("gauge", [ring(r, d + 1), ring(r, d - 9), ring(r - 7, d - 11), ring(r - 9, d - 27), ring(r - 12, d - 30), ring(51, d - 30), ring(49, d - 10)], m["cd_dial"], False, False)]
    out.append(disc(x, d - 11, z, 50, m["print"], arts[name]))
    lo, hi = (-25, 300) if name == "condenser" else (-30, 150)

    def hand(v, r0, r1, w, y, mat):
        a = math.radians(222 - 264 * (v - lo) / (hi - lo))
        c, t = math.cos(a), math.sin(a)
        pts = [(x + c * p - t * q, z + t * p + c * q) for p, q in ((r0, -w), (r1, -w * 0.35), (r1, w * 0.35), (r0, w))]
        return geo.prism("hand", pts, "y", y, y + 0.8, m[mat])

    out += [hand(v, 9, 46, 1.7, d - 17, "cd_red") for v in red]
    out += [hand(value, -22, 41, 1.5, d - 14, "cd_black")]
    out.append(geo.cylinder("knob", 8.5, d - 25, d - 12, "y", m["cd_black"], (x, z), 12))
    out.append(geo.cylinder("screw", 5, d - 33, d - 28, "y", m["cd_steel"], (x, z - 57), 8))
    return out


def disc(x, y, z, r, mat, rect, n=32):
    """Printed round face; `rect` is the square picture of 104 mm that holds it."""
    ob = geo.face("print", [(x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], (0, -1, 0), mat)
    me = ob.data
    uv = me.uv_layers.new(name="art")
    u0, v0, u1, v1 = rect
    for lp in me.loops:
        c = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = (u0 + (u1 - u0) * (0.5 + (c.x - x) / 104), v0 + (v1 - v0) * (0.5 + (c.z - z) / 104))
    return ob


def chassis(f, m, arts):
    """The hinged frame with its lettered edges, the drawn wiring, the upper supply modules in relief, and the latches."""
    out = []
    d0, d1 = 70.0, 100.0
    a, b, z0, z1 = 648.0, 1556.0, 150.0, 1930.0
    ia, ib, iz0, iz1 = 694.0, 1522.0, 218.0, 1900.0
    alu = m["cd_frame"]
    out += [f.box("chassis", s, (d0, d1), z, alu, 1.0, 1) for s, z in (((a, ia), (z0, z1)), ((ib, b), (z0, z1)), ((ia, ib), (iz1, z1)), ((ia, ib), (z0, iz0)))]
    # inner walls down to the wiring
    for s in ((ia - 3, ia), (ib, ib + 3)):
        out.append(f.box("wall", s, (d1, BACK + 2), (iz0, iz1), m["cd_dark"]))
    for z in ((iz0 - 3, iz0), (iz1, iz1 + 3)):
        out.append(f.box("wall", (ia, ib), (d1, BACK + 2), z, m["cd_dark"]))
    s1, zt = sz(wires.X[0], wires.Y[0])
    s0, zb = sz(wires.X[1], wires.Y[1])
    out.append(geo.decal("print", s1 - s0, zt - zb, (f.k * (s0 + s1) / 2, BACK, (zt + zb) / 2), (1, 0, 0), (0, 0, 1), m["print"], arts["wires"]))
    for i, c in enumerate("ABCDEFGHIJKLMNOPQR"):
        z = sz(0, 205 + 68.4 * i)[1]
        w, h = arts["size"]["s" + c]
        for s in (672, 1538):
            out.append(print_at(f, m, arts, "s" + c, s, z, d0 - 0.3, w, h))
    for i in range(6):
        s = sz(750 - 95 * i, 0)[0]
        for n, z in ((f"T{i + 1:02}", iz1 + 14), (f"T{12 - i:02}", iz0 - 16)):
            out.append(print_at(f, m, arts, n, s, z, d0 - 0.3, *arts["size"][n]))
    for i in range(7):
        for z in (iz1 + 23, iz0 - 30):
            out.append(geo.cylinder("dot", 2.2, d0 - 0.5, d0 + 1, "y", m["cd_void"], (f.k * (700 + 135 * i), z), 6))
    out.append(f.box("block", (a, a + 32), (d0 - 0.8, d0 + 4), (iz1 - 2, z1), m["cd_tan"]))
    # hinge rod and catches on the outer edge
    out.append(geo.cylinder("rod", 4, 1590, 1800, "z", m["cd_steel"], (f.k * 652, d0 - 8), 8))
    out.append(geo.cylinder("rod", 4, 300, 540, "z", m["cd_steel"], (f.k * 652, d0 - 8), 8))
    for z, h, w in ((1824, 58, 26), (1545, 52, 24), (1212, 48, 16), (560, 40, 26), (262, 44, 26)):
        out.append(f.box("catch", (a - 6, a - 6 + w), (d0 - 16, d0 + 1), (z, z + h), alu, 1.5, 1))
    out.append(f.box("void", (a, a + 20), (d0 - 16.6, d0 - 10), (1556, 1586), m["cd_dark"]))
    # supply modules of rows A and B
    for x0, x1 in wires.MODULES:
        sa, sb = sz(x1, 0)[0], sz(x0, 0)[0]
        z_lo, z_hi = sz(0, 292)[1], sz(0, 190)[1]
        out.append(f.box("module", (sa, sb), (BACK - 24, BACK + 1), (z_lo, z_hi), m["cd_white"], 1.0, 1))
        c = f.k * (sa + sb) / 2
        out.append(geo.prism("can", [(c + p * 0.5, z_hi - 17 + q * 0.5) for p, q in ((-36, 0), (-14, 15), (14, 15), (36, 0), (14, -15), (-14, -15))], "y", BACK - 26, BACK - 23, m["cd_ivory"]))
        out.append(geo.cylinder("can", 10, BACK - 35, BACK - 25, "y", m["cd_steel"], (c, z_hi - 17), 12))
        out.append(geo.cylinder("can", 5.5, BACK - 33, BACK - 23, "y", m["cd_steel"], (c, z_hi - 42), 8))
        for p, q in ((-20, 0), (20, 0), (-20, 1), (20, 1), (0, 0.55), (8, 0.75)):
            out.append(geo.cylinder("dot", 2, BACK - 24.6, BACK - 23, "y", m["cd_dark"], (c + p, (z_hi - 66) * (1 - q) + (z_lo + 8) * q), 6))
        for z in (z_hi - 28, z_hi - 60, z_hi - 104):  # toggles
            out.append(geo.cylinder("toggle", 2.4, BACK - 30, BACK, "y", m["cd_steel"], (f.k * (sb + 11), z), 6))
    return out


def strand(name, pts, rad, mat, rect, n=3, per=2):
    """A thin cable whose two colours run round it: every length of it shows the same strip of the sheet."""
    ob = geo.tube(name, pts, rad, mat, n, per)
    me = ob.data
    lay_uv = me.uv_layers.get("art") or me.uv_layers.new(name="art")
    u0, v0, u1, v1 = rect
    shift = (len(pts) * 7 + round(abs(pts[0][0]) * 13)) % 5 / 20  # neighbours must not twist in step
    for p in me.polygons:
        if len(p.vertices) != 4 or p.index >= len(me.polygons) - 2:
            for li in p.loop_indices:
                lay_uv.data[li].uv = ((u0 + u1) / 2, (v0 + v1) / 2)
            continue
        ring = min(p.vertices) // n
        side = p.index % n
        for li in p.loop_indices:
            v = me.loops[li].vertex_index
            u = 0.02 + shift if v // n == ring else 0.78 + shift
            t = (side + (0 if v % n == side else 1)) / n
            lay_uv.data[li].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * (0.1 + 0.8 * t))
    return ob


def looms(f, m, arts):
    """The bundles that stand out from the drawn wiring, and the cables behind the hinge."""
    import random

    rnd = random.Random(1964)
    out = []
    size = {"purple": 26, "red": 10, "white": 13, "blue": 6, "orange": 8}
    for name, path, _, wide in wires.bundles():
        for _ in range(size[name]):
            m0 = rnd.gauss(0, wide * 0.95)
            tone = arts["pair_" + wires.kin(name, rnd)]
            deep = rnd.uniform(6, 42) if name in ("purple", "white") else rnd.uniform(5, 28)
            pts = []
            for i, (x, y) in enumerate(path):
                j = rnd.gauss(0, wide * (0.6 if i + 1 < len(path) else 2.4))  # the ends spread to their pins
                u = m0 * wires.loose(i, len(path))
                s, z = sz(max(150, min(800, x + u + j * 0.7)), y + j * 0.8 - u * 0.4)
                e = 0.15 if i in (0, len(path) - 1) else 1
                pts.append((f.k * s, BACK - 3 - deep * e, z))
            out.append(strand("w", pts, 1.8, m["print"], tone))
    # plugs of row A: leads that come forward and fall
    for x in wires.PLUGS:
        for i in range(5):
            e = max(156, min(798, x + rnd.uniform(-60, 60)))
            y = 220 + 15 * i
            pts = [(f.k * sz(x + rnd.uniform(-4, 4), 0)[0], BACK - 1, sz(0, y)[1])]
            pts.append((f.k * sz(x + (e - x) * 0.2, 0)[0], BACK - rnd.uniform(24, 44), sz(0, y + 34)[1]))
            pts.append((f.k * sz(e, 0)[0], BACK - rnd.uniform(4, 16), sz(0, rnd.uniform(312, 356))[1]))
            out.append(strand("w", pts, 1.9, m["print"], arts["pair_" + ("orange" if x in (263, 531) and i % 2 else "black")]))
    # loose loops lower down
    for _ in range(26):
        x, y = rnd.uniform(190, 700), rnd.uniform(560, 1330)
        w = rnd.choice((-1, 1)) * rnd.uniform(20, 150)
        k = rnd.uniform(14, 36)
        fall = rnd.uniform(20, 190)
        e = max(156, min(798, x + w))
        q = ((x, y, 2), (x + (e - x) * 0.25, y + fall * 0.5 + 10, k), (x + (e - x) * 0.75, y + fall + 14, k), (e, min(1390, y + fall), 2))
        out.append(strand("w", [(f.k * sz(a, 0)[0], BACK - e, sz(0, b)[1]) for a, b, e in q], 1.9, m["print"], arts["pair_" + rnd.choice(("black", "black", "black", "orange", "purple"))]))
    # connectors in a column at the hinge, each with a cable that hangs down
    for i in range(22):
        z = 1790 - 66 * i
        out.append(f.box("plug", (1558, 1580), (112, 150), (z - 14, z + 14), m["cd_tan"], 0))
        if i > 16:
            continue
        kind = ("white", "black", "black")[i % 3]
        s = rnd.uniform(1602, 1630)
        run = [(1580, 130, z), (s - 8, 112, z - 8), (s, rnd.uniform(96, 150), z - 90), (s + rnd.uniform(-8, 6), rnd.uniform(100, 160), max(170, z - rnd.uniform(300, 520)))]
        if kind == "white":
            for _ in range(4):
                j = [(rnd.uniform(-7, 7), rnd.uniform(-9, 9)) for _ in run]
                out.append(strand("w", [(f.k * (a + p), b + q, c) for (a, b, c), (p, q) in zip(run, j, strict=True)], 2.2, m["print"], arts["pair_white"]))
        else:
            out.append(geo.tube("hose", f.pts(run), 6.5, m["cd_hose"], 5, 3))
    return out
