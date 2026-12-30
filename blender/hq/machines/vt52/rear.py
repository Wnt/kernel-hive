"""VT52: louvred back, switch panel in the right flank, dark base with its sheets and feet, the two cords."""

import math

import geo
from machines.vt100 import rear as vt100_rear
from machines.vt52.case import FLANK_UP, half, rear, switch_x
from parts import mark

LEFT = (-1, 0, 0)  # reading direction seen from behind
BACK_UP = (0, -0.3346, 1)
COLS = (154.0, 77.5, -1.0, -80.0, -153.5)
ROW0, STEP = 331.5, 12.55


def back_y(z, d=0.0):
    """Outer face of the louvred sheet."""
    return rear(z) - 2.0 + d


def louvres(m, spots):
    """Pressed hoods, open below, all in one mesh. spots: (x from the middle, z of the upper edge, height, width)."""
    import bmesh

    bm = bmesh.new()
    prof = ((-0.5, 0.0), (-0.455, 0.62), (-0.39, 0.92), (0.39, 0.92), (0.455, 0.62), (0.5, 0.0))
    faces = []
    for x, z, h, w in spots:
        rows = []
        for dz, d in ((0, 0.1), (0.13, 2.6), (0.4, 5.2), (0.76, 6.8), (1.0, 6.9)):
            rows.append([bm.verts.new((x + a * w, back_y(z - dz * h, d * b if b else 0.05), z - dz * h)) for a, b in prof])
        rows.append([bm.verts.new((x + a * w, back_y(z - h, 0.05), z - h + 0.3)) for a, b in prof])
        for i, (p, q) in enumerate(zip(rows, rows[1:], strict=False)):
            for j in range(len(prof) - 1):
                faces.append((bm.faces.new((p[j], p[j + 1], q[j + 1], q[j])), i == 4))
    for f, low in faces:
        f.material_index = 1 if low else 0
        f.smooth = True
    me = geo.bpy.data.meshes.new("louvres")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("louvres", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["sheet"])
    me.materials.append(m["void"])
    geo.shade(ob, math.radians(50))
    return ob


SCREWS = ((-42, 305), (42, 305), (-42, 173), (42, 173))
WINDOW = (172, 120, 296, 286)


def back(m):
    """The louvred steel sheet, which comes off after four screws."""
    s = m["sheet"]

    def lp(pts, d):
        return [geo.Vector((x, back_y(z, d), z)) for x, z in pts]

    out = [(-204, 343), (-217, 118.4), (217, 118.4), (204, 343)]
    ob = geo.loft("back", [lp(out, -1.6), lp(out, 0)], s)
    x0, x1, z0, z1 = WINDOW
    hole = [(x1, z1), (x0, z1), (x0, z0), (x1, z0)]
    keys = [geo.rrect(8.5, 8.5, 4.2, 3, x, z + 9) for x, z in SCREWS]
    geo.cut(ob, [geo.loft("s", [lp(p, -9), lp(p, 9)], None) for p in (hole, *keys)], m["void"])
    spots = []
    for i, x in enumerate(COLS):
        for r in range(16):
            z = ROW0 - STEP * r
            if i == 0 and r == 3:
                continue
            tall = i == 0 and r == 4
            spots.append((x, z + (4 if tall else 0), 8.7 + (4 if tall else 0), 57))
    parts = [ob, louvres(m, spots)]
    for x, z in SCREWS:
        parts.append(geo.cylinder("hexscrew", 3.9, 0, 3.4, "y", m["steel"], (0, 0), 6, 0.5))
        parts.append(geo.cylinder("washer", 5.2, 0, 1.0, "y", m["steel"], (0, 0), 16, 0.3))
        for p in parts[-2:]:
            geo.move(p, (x, back_y(z), z), (18.5, 0, 0))
    return parts


def lever(m):
    """Brightness: the white slide lever in the slot of the back; it sits on the monitor board inside."""
    y = back_y(291)
    return [geo.box("fill_lever", (3.4, 22, 7), (166, y - 7, 287.5), m["case"], 0.6, 1)]


# --- switch panel ------------------------------------------------------------------------------


def flank_disc(name, r, a, b, y, z, mat, n=20, bev=0.4):
    return geo.move(geo.cylinder(name, r, a, b, "x", mat, (0, 0), n, bev), (switch_x(y, z), y, z), (0, -5.1, 0))


def switches(m, arts):
    s = m["sheet"]

    def lp(d, pts):
        return [geo.Vector((switch_x(y, z) + d, y, z)) for y, z in pts]

    from machines.vt52.case import rounded

    pts = rounded([(345, 111.5, 11), (579.5, 111.5, 11), (577, 311, 0), (345, 311, 0)])
    parts = [geo.loft("switchpanel", [lp(-1.6, pts), lp(-0.5, pts)], s)]
    y0, z0 = 363.0, 169.0  # upper front corner of the switch plate

    def at(y, z, d):
        return (switch_x(y, z) + d, y, z)

    plate = geo.rrect(65, 34, 3.4, 4, y0 + 32.5, z0 - 17)
    parts.append(geo.loft("switchplate", [lp(-0.6, plate), lp(0.35, plate)], s))
    right = (-0.008, 1, 0)
    parts.append(mark(m, arts, "switch", 34, at(y0 + 32.5, z0 - 17, 0.55), right, FLANK_UP))
    parts.append(geo.move(geo.box("slider", (3.2, 6, 5), (0, 0, -2.5), m["dark"], 0.5, 1), at(y0 + 39, z0 - 16.4, 0.4), (0, -5.1, 0)))
    for dy in (5.4, 59.2):
        parts.append(flank_disc("platescrew", 2.7, 0.3, 1.5, y0 + dy, z0 - 16.4, m["steel"], 14))
        parts.append(mark(m, arts, "slot", 4.6, at(y0 + dy, z0 - 16.4, 1.6), right, (0, 0.5, 1)))
    parts.append(mark(m, arts, "listed", 14, at(528, 152, 0.1), right, FLANK_UP))
    parts.append(flank_disc("breakernut", 8.4, -0.6, 2.4, 562, 150, m["steel"], 24, 0.8))
    parts.append(flank_disc("breakerneck", 5.6, 2, 5.4, 562, 150, m["steel"], 20, 0.6))
    parts.append(flank_disc("breaker", 4.0, 5, 7.6, 562, 150, m["steel"], 18, 0.8))
    return parts


def type_plate(m, arts):
    z, x = 250.5, 230.5
    return mark(m, arts, "typeplate", 17, (x, rear(z) + 0.15, z), (0.075, 0.3346, -1), LEFT)


# --- base --------------------------------------------------------------------------------------------


def under(y):
    """Height of the underside."""
    pts = ((20, 61), (30, 53), (50, 45.8), (200, 17), (900, 17))
    for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
        if y <= b:
            return p + (q - p) * (y - a) / (b - a)
    return 17


def wide(y, z, k):
    """Half the width of the base: k = 0 along the flanks, 1 at the rear corners."""
    a = half(y, 67) - 5.0 - max(0, 67 - z) * 0.92
    b = 253.0 - (118 - z) * 0.15
    return a + (b - a) * k


RUN, PANEL, DEPTH = 0.3, 212.5, 13.0  # the back leans out 0.3 mm a mm; half the sheet between the cut corners; how deep these run


def slope_y(z):
    return 654.0 + max(0, z - 17) * RUN


def corner(z):
    """How far the cut corner reaches in from the flank: the sheet between the corners has upright edges."""
    return wide(0, z, 1) - PANEL


def base_loops(d):
    out = []

    def loop(yf, zt, zb, k, cut=0.0):
        zs = [zt, zt + (zb - zt) * 0.4, zb + 6]
        right = [(wide(yf(z), z, k) - (cut(z) if callable(cut) else cut) - d, z) for z in zs]
        x = right[-1][0]
        right += [(x - 2.2, zb + 1.6), (x - 7, zb)]
        out.append([geo.Vector((a, yf(z), z)) for a, z in right] + [geo.Vector((-a, yf(z), z)) for a, z in reversed(right)])

    top = 74 + (40 if d else 0)
    for y, c in ((21, 30), (24.5, 16), (33, 6.5), (48, 0)):
        loop(lambda z, y=y: y + d, top, under(y) + d, 0, c)
    for y in (120, 200, 400, 575):
        loop(lambda z, y=y: y, top, under(y) + d, 0)
    loop(lambda z: 610, top, 17 + d, 0.45)
    loop(lambda z: slope_y(z) - DEPTH - d * 0.4, 117 + (12 if d else 0), 17 + d, 1)
    loop(lambda z: slope_y(z) - d, 116.8 + (6 if d else 0), 19 + d, 1, corner)
    return out


def grip(s, rings, mat):
    """Loft of ovals (depth outward, scale) square to the cut corner on side s."""
    z = 68.0
    mid = geo.Vector((s * (wide(0, z, 1) - corner(z) / 2), slope_y(z) - DEPTH / 2, z))
    up = geo.Vector((s * 0.075, RUN, 1)).normalized()
    along = geo.Vector((-s * corner(z), DEPTH, 0)).normalized()
    out = up.cross(along).normalized() * (1 if s < 0 else -1)
    if out.y < 0:
        out = -out
    pts = geo.rrect(19, 50, 9.4, 6)
    return geo.loft("grip", [[mid + out * d + along * (a * k) + up * (b * k) for a, b in pts] for d, k in rings], mat)


def base(m):
    b = m["base"]
    ob = geo.loft("base", base_loops(0), b)
    geo.cut(ob, [geo.loft("s", base_loops(3), None)], b)
    cups = []
    for s in (-1, 1):  # finger holds in the cut corners
        geo.cut(ob, [grip(s, ((9, 0.97), (-9, 0.97)), None)], b)
        cups.append(grip(s, ((-10, 0.7), (-6, 0.93), (-0.6, 1.0), (-0.6, 1.12), (-7, 1.1), (-12, 0.8)), b))
    parts = [ob, *cups]
    # steel sheet across the back
    z0, z1 = 21.0, 118.2
    w = PANEL - 2.5
    pts = [(-w, z0), (w, z0), (w, z1), (-w, z1)]
    sheet = [[geo.Vector((x, slope_y(z) + d, z)) for x, z in pts] for d in (-0.8, 0.9)]
    parts.append(geo.loft("backsheet", sheet, b))
    tilt = math.degrees(math.atan(RUN))
    for x, z, r, mat in ((-204, 104, 3.6, "dark"), (204, 104, 3.6, "dark"), (0, 103, 2.6, "void"), (22, 92, 2.6, "void")):
        parts.append(geo.move(geo.cylinder("backscrew", r, 0, 1.5 if mat == "dark" else 0.15, "y", m[mat], (0, 0), 14), (x, slope_y(z) + 0.9, z), (-tilt, 0, 0)))
    return parts


FEET = ((-190, 250), (190, 250), (-190, 607), (190, 607))
MAINS, DATA = (208.0, 450.0), (196.0, 285.0)


def underside(m, arts):
    b, s = m["base"], m["sheet"]
    parts = []
    # perforated screen over the logic board: down the slope, then flat
    x0, x1 = -188.0, 188.0

    def at(u, v, d=0.0):
        y = 62 + (v + 0.5) * 196
        return geo.Vector((x0 + (x1 - x0) * (0.5 - u), y, under(y) - 1.6 - d))

    for i, mat, d in ((0, m["void"], -0.9),):
        parts.append(geo.loft("screenback", [[at(0.5, v, d), at(-0.5, v, d), at(-0.5, v, d - 1), at(0.5, v, d - 1)] for v in (-0.5, 0.204, 0.5)], mat))
        del i
    parts.append(geo.wrap_decal("d_perf", at, m["decal"], arts["perf"][0], 1, 24))
    parts.append(geo.prism("coversheet", [(-208, 260), (208, 260), (206, 626), (-206, 626)], "z", 15.3, 17.6, s))
    parts.append(geo.prism("strainplate", geo.rrect(34, 146, 1, 2, 190, 450), "z", 13.6, 15.4, s))
    flat = {"right": (0, -1, 0), "up": (1, 0, 0)}
    parts.append(mark(m, arts, "crib", 205, (-22, 450, 15.15), (1, 0, 0), (0, -1, 0)))
    del flat
    for x, y in FEET:
        z = under(y) - 3
        frame = geo.box("well", (34, 34, 6), (x, y, z - 1.5), b, 1.2, 1)
        geo.cut(frame, [geo.box("s", (27, 27, 9), (x, y, z - 6), None, 0)], m["dark"])
        parts += [frame, geo.cylinder("foot", 11, 0, z + 3, "z", m["rubber"], (x, y), 22, 1.2)]
    for x, y in ((-196, 290), (150, 280), (-196, 450), (-196, 560), (0, 617), (196, 545), (190, 390), (190, 512)):
        parts.append(geo.cylinder("basescrew", 4.2, 12.4, 15.6, "z", m["dark"] if x < 180 else m["steel"], (x, y), 12, 0.5))
        parts.append(mark(m, arts, "slot", 6.4, (x, y, 12.3), (1, 0.4, 0), (0.4, -1, 0)))
    for x, y in ((-172, 240), (165, 240), (0, 84)):
        z = under(y) - 1.6
        parts.append(geo.cylinder("screenscrew", 4.2, z - 2.6, z + 0.4, "z", m["steel"], (x, y), 6, 0.5))
    return parts


# --- cords ----------------------------------------------------------------------------------------------


def cords(m):
    """Mains cord with its three-pin plug and the interface cable with a 25-way plug, both led round to the back."""
    k = m["cord"]
    r = 3.9
    f = r + 0.2
    x, y = MAINS
    path = [(x - 14, y, 17), (x - 6, y, 9), (x + 14, y + 4, f), (x + 48, y + 22, f), (x + 76, y + 90, f), (x + 80, y + 180, f), (x + 70, y + 262, f),
            (x + 34, y + 306, f), (x - 6, y + 316, f + 4), (x - 24, y + 316, f + 8), (x - 34, y + 316, f + 8)]  # fmt: skip
    parts = [geo.tube("mains", path, r, k, 10, 7)]
    px, py, pz = path[-1]
    parts.append(geo.cylinder("plugsleeve", 5.6, px - 14, px + 4, "x", k, (py, pz), 18, 0.8))
    rings = [(px - 12, 7), (px - 18, 12.5), (px - 40, 17.5), (px - 46, 18.5), (px - 47, 17.6)]
    parts.append(geo.loft("plug", [[geo.Vector((a, py + q * math.cos(2 * math.pi * i / 28), pz + 0.62 * q * math.sin(2 * math.pi * i / 28))) for i in range(28)] for a, q in rings], k))
    for dy, dz, turn in ((-7, 3.6, 60), (7, 3.6, -60), (0, -5.6, 0)):
        pin = geo.box("pin", (19, 1.6, 6.4), (0, 0, -3.2), m["steel"], 0.3, 1)
        parts.append(geo.move(pin, (px - 56, py + dy, pz + dz), (turn, 0, 0)))
    x, y = DATA
    r = 3.5
    f = r + 0.2
    path = [(x - 4, y, 20), (x + 6, y, 9), (x + 26, y + 5, f), (x + 70, y + 40, f), (x + 102, y + 130, f), (x + 108, y + 290, f), (x + 104, y + 420, f),
            (x + 80, y + 508, f), (x + 20, y + 540, f), (x - 50, y + 541, f + 3), (x - 74, y + 541, f + 5)]  # fmt: skip
    parts.append(geo.tube("data", path, r, k, 10, 7))
    px, py, pz = path[-1]
    hood = [[geo.Vector((a, py + b, pz + c)) for b, c in geo.rrect(w, h, 2, 2)] for a, w, h in ((px + 4, 13, 12), (px - 6, 18, 14), (px - 22, 50, 15), (px - 40, 52, 15))]
    parts.append(geo.loft("hood", hood, m["steel"]))
    plug = vt100_rear.dsub25(m, 0, 0, 0)
    for p in plug:
        geo.move(p, rot=(90, 0, 0))  # long axis level, face up
        geo.move(p, rot=(0, -90, 0))  # face to -x
        geo.move(p, (px - 40, py, pz))
    return [*parts, *plug]
