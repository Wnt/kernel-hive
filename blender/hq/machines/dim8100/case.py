"""Dell Dimension 8100: covers, sheet-metal chassis, rear plate and foot.

Tower frame: x to the viewer's right seen from the front, y 0 just inside the front panel, which reaches back
to the covers at y SEAM (front -Y), z 0 the underside of the case, millimetres; the foot reaches FOOT below it.
"""

import math

import geo

try:
    import bmesh
except ImportError:  # the art stage runs outside Blender
    bmesh = None

W, H, D, FOOT = 208.5, 443.0, 419.0, 10.0
SEAM = 10.0  # joint between front panel and covers
WALL = 2.5
PLATE = 413.0  # rear face of the sheet at the back
SLOT = 394.0  # rear face of the card brackets
SX, SZ = 219.0, 219.0  # middle of the X on the covers


def half(z):
    """Half the width at height z: straight, then drawn in over the last 41 mm."""
    t = max(0.0, (z - 402) / 41)
    return W / 2 - 6.0 * t * t


def section(s, d=0.0):
    """Half outline (x, z) of the covers on side s, moved in by d, from the foot of the side to the middle of the top."""
    out = [(s * (half(z) - d), z) for z in (0.0, 200, 402, 410, 418, 426, 433)]
    top = H - d
    out += [(s * (half(438) - d - 0.3), min(438.5, top - 1.6)), (s * (half(440) - d - 2.6), top - 0.3), (s * (half(440) - d - 5), top)]
    return [*out, (s * 0.25, top)]


def crease(a, b, s, wide=2.1, deep=1.5):
    """Long wedge that is deepest in the middle and runs out at both ends."""
    along = (b - a).normalized()
    across = geo.Vector((0, -along.z, along.y))
    out = geo.Vector((s, 0, 0))
    loops = []
    for p, k in ((a, 0.06), (a * 0.7 + b * 0.3, 0.75), ((a + b) / 2, 1.0), (a * 0.3 + b * 0.7, 0.75), (b, 0.06)):
        w = across * wide * k * 1.3
        loops.append([p + out * 0.6 + w, p + out * 0.6 - w, p - out * deep * k])
    return geo.loft("crease", loops, None)


def cover(m, s):
    """One half of the covers: side and half the top, 2.5 mm thick, with the four creases and the small lozenge."""
    ob = geo.prism("cover", section(s) + section(s, WALL)[::-1], "y", SEAM + 1.1, D, m["case"])
    x = s * W / 2
    for sy in (-1, 1):
        for sz in (-1, 1):
            a, b = geo.Vector((x, SX + sy * 53, SZ + sz * 62)), geo.Vector((x, SX + sy * 145, SZ + sz * 168))
            geo.cut(ob, [crease(a, b, s)], m["case"])
    lz = [(SX - 13.5, SZ - 14.5), (SX + 13.5, SZ - 14.5), (SX + 13.5, SZ + 14.5), (SX - 13.5, SZ + 14.5)]
    parts = [ob, geo.prism("emblem", lz, "x", x - s * 0.5, x + s * 0.5, m["emblem"], 0.4, 1)]
    x0 = W / 2 - 12.6  # broad edge turned in round the rear plate, at the side and over the top
    band = [(s * (half(z) - 0.6), z) for z in (1.0, 402, 418, 430, 437)] + [(s * (half(440) - 4), H - 0.7), (s * 0.25, H - 0.7), (s * 0.25, H - 11.4), (s * (x0 - 3), H - 11.4), (s * x0, H - 14.4), (s * x0, 1.0)]
    parts.append(geo.prism("rim", band, "y", D - 6.6, D - 4.0, m["case"], 0.4, 1))
    for y in (73, 217, 363):  # small slots along the joint of the top
        parts.append(geo.box("tslot", (3.6, 12, 0.3), (s * 3.2, y, H - 0.2), m["black"], 0))
    return parts


# --- rear --------------------------------------------------------------------
IO_HOLE = (47.0, 88.0, 158.0, 407.5)  # x0 x1 z0 z1
WINDOW = (-24.0, 87.5, 16.4, 145.0)
PITCH = 20.32
SLOT_Z = [132.2 - PITCH * i for i in range(6)]
SLOT_X = (-23.0, 76.5)
IEC = (-73.5, 397.0)
PSU_FAN = (-46.7, 326.7)
CASE_FAN = (-16.2, 215.1)
STEP, HOLE = 8.1, 6.7
PSU_ROWS = [6, 8, 10, 10, 10, 10, 10, 10, 10, 8, 6]
CASE_ROWS = [3, 7, 9, 11, 11, 13, 13, 13, 11, 11, 9, 7, 3]
RING = (-48.0, 21.0)


def rect(x0, x1, z0, z1, r, seg=3):
    return geo.rrect(x1 - x0, z1 - z0, r, seg, (x0 + x1) / 2, (z0 + z1) / 2)


def grille(rows, at, solid=None):
    out = []
    for j, n in enumerate(rows):
        for i in range(n):
            u, v = i - (n - 1) / 2, (len(rows) - 1) / 2 - j
            if solid and abs(u) <= solid and abs(v) <= solid:
                continue
            out.append(geo.box("s", (HOLE, 8, HOLE), (at[0] + u * STEP, PLATE, at[1] + v * STEP - HOLE / 2), None, 0))
    return out


def dimple(m, x, z):
    """Pressed rivet: a shallow ring with a dark middle."""
    return [geo.loft("dm", [geo.xz([(x + r * math.cos(a), z + r * math.sin(a)) for a in [math.pi * i / 4 for i in range(8)]], PLATE + d) for r, d in ((2.7, 0), (2.1, 0.7), (1.2, 0.1))], m["sheet"], False, True)]


def rear_plate(m):
    ob = geo.prism("rearplate", rect(-92.5, 92.5, 1, 440, 2), "y", PLATE - 1, PLATE, m["sheet"])
    x, z = IEC
    psu = [(x + 11.5, z + 18.6), (x - 12.5, z + 18.6), (x - 12.5, z - 18.6), (x + 11.5, z - 18.6), (x + 22.2, z - 8.5), (x + 22.2, z + 8.5)]
    lx, lz = RING  # T-shaped hole of the padlock ring
    tee = [(16, -5.5), (16, 5.5), (13.2, 5.5), (13.2, 2.4), (-15, 2.4), (-15, -1), (13.2, -1), (13.2, -5.5)]
    outlines = [rect(*IO_HOLE, 3), rect(*WINDOW, 4), psu, [(lx + a, lz + b) for a, b in tee]]
    geo.cut(ob, [geo.prism("s", o, "y", PLATE - 5, PLATE + 5, None) for o in outlines], m["sheet"])
    geo.cut(ob, grille(PSU_ROWS, PSU_FAN) + grille(CASE_ROWS, CASE_FAN, 1), m["sheet"])
    bm = bmesh.new()  # the 1 mm walls of the small square holes do not show
    bm.from_mesh(ob.data)
    walls = [f for f in bm.faces if abs(f.normal.y) < 0.1 and f.calc_area() < 7 and f.calc_center_median().z > 160 and abs(f.calc_center_median().x) < 92 and max(e.calc_length() for e in f.edges) > 6.5]
    bmesh.ops.delete(bm, geom=walls, context="FACES_ONLY")
    bm.to_mesh(ob.data)
    bm.free()
    out = [ob]
    back = geo.prism("psuplate", rect(x - 14, x + 24, z - 21, z + 21, 1), "y", PLATE - 2.4, PLATE - 1.2, m["sheet"])  # the power supply's own wall
    geo.cut(back, [geo.prism("s", rect(x - 11.4, x + 11.4, z - 15.8, z + 15.8, 2), "y", PLATE - 9, PLATE + 2, None)], m["sheet"])
    out.append(back)
    lip = [(0, 0), (0, 7.2), (2.4, 7.2), (2.4, 6), (1.1, 1.2), (1.1, 0)]  # raised lip at the top to lift by
    out.append(geo.prism("lip", [(PLATE - 0.2 + a, 423.5 + b) for a, b in lip], "x", -55.5, 6.0, m["sheet"], 0.4, 2))
    for dx, dz in ((73.2, 422), (23, 423), (33.4, 364), (2.6, 351), (35, 237), (-83, 245), (-72.4, 192.2), (35, 157), (-33.1, 157.7), (-83, 160), (-80.3, 21.3), (55.2, 7)):
        out += dimple(m, dx, dz)
    for tx, w in ((-66, 20), (-18, 6)):  # tabs along the lower edge
        out.append(geo.box("sl", (w, 0.4, 3.4), (tx, PLATE + 0.1, 9), m["black"], 0))
    return out


def lock_ring(m):
    """Padlock ring: a bent tab that comes out of the T-shaped hole, with two holes."""
    x, z, y = RING[0], RING[1] + 0.6, PLATE
    a = geo.prism("ring", geo.rrect(22, 14, 3, 3, x - 5.0, y + 6.4), "z", z - 0.6, z + 0.6, m["steel"])
    for hx, r in ((x - 10.6, 3.9), (x + 1.2, 3.6)):
        geo.cut(a, [geo.cylinder("s", r, z - 4, z + 4, "z", None, (hx, y + 7), 20)], m["steel"])
    return [a, geo.box("ring", (1.2, 12, 12), (x + 6.4, y + 6.4, z - 7), m["steel"], 0.4, 1)]


def slot_well(m):
    """Sunk frame of the card slots: walls from the rear plate in to the bracket plane."""
    x0, x1, z0, z1 = WINDOW
    big, small = rect(x0, x1, z0, z1, 4), rect(x0 + 1, x1 - 1, z0 + 1, z1 - 1, 3)
    wall = geo.loft("well", [geo.xz(big, PLATE - 0.6), geo.xz(big, SLOT + 0.2), geo.xz(small, SLOT + 0.2), geo.xz(small, PLATE - 0.6)], m["sheet"], False, False, True)
    ob = geo.prism("slotplate", rect(x0, x1, z0, z1, 2), "y", SLOT - 1, SLOT, m["sheet"])
    geo.cut(ob, [geo.box("s", (SLOT_X[1] - SLOT_X[0], 9, 12.9), (sum(SLOT_X) / 2, SLOT, z - 6.45), None, 0) for z in SLOT_Z], m["sheet"])
    out = [wall, ob, geo.box("ledge", (104, 14, 1.2), (31.5, PLATE - 9.5, 18.8), m["zinc"], 0.4, 1)]
    for z in SLOT_Z:  # bracket screws at the right, under the edge
        out.append(geo.cylinder("bs", 1.35, SLOT, SLOT + 3.6, "y", m["steel"], (-20.4, z + 9.8), 10))
        out.append(geo.box("wallslot", (0.5, 5, 5.4), (x0 + 1.2, SLOT + 9, z - 3), m["black"], 0))
    return out


def chassis(m):
    """Bottom, top, right side and front of the sheet-metal frame, 1 mm, open on the left."""
    s = m["sheet"]
    floor = geo.box("floor", (185, 404, 1), (0, 210, 1), s, 0)
    top = geo.box("ctop", (185, 404, 1), (0, 210, 437.5), s, 0)
    side = geo.box("cside", (1, 404, 436), (96, 210, 2), s, 0)
    front = geo.box("cfront", (185, 1, 436), (0, 8, 2), s, 0)
    geo.cut(front, [geo.box("s", (152, 9, 148), (0, 8, 257), None, 0), geo.box("s", (108, 9, 27), (0, 8, 409), None, 0)], s)
    return [floor, top, side, front, geo.box("rail", (6, 404, 4), (-91, 210, 2), s, 0.5, 1), geo.box("rail", (6, 404, 4), (-91, 210, 433), s, 0.5, 1)]


def foot(m):
    """Thin base plate, a little wider than the case at the front; its underside arches up and its front and rear edges bow out."""
    ts = [-1, -0.985, -0.94, -0.82, -0.6, -0.3, 0, 0.3, 0.6, 0.82, 0.94, 0.985, 1]
    us = [-1, -0.66, -0.33, 0, 0.33, 0.66, 1]
    loops = []
    for t in ts:
        y = 200.5 + 190.5 * t
        w, b = 100.5 + (6.7 if t < 0 else 3.5) * abs(t) ** 2.2 - (5.0 if abs(t) == 1 else 1.2 if abs(t) > 0.98 else 0), -FOOT + 5.0 * (1 - abs(t) ** 3)

        def at(x, z, back=0.0, t=t, y=y):
            return geo.Vector((x, y + math.copysign(abs(t) ** 5, t) * (15.0 * (1 - (x / 104) ** 2) - 4 - back), z))

        loops.append([*(at(97 * u, 0.6, 8) for u in us), at(w - 1, b + 2.2), at(w, b + 1.0), *(at((w - 1.2) * u, b) for u in reversed(us)), at(-w, b + 1.0), at(-w + 1, b + 2.2)])
    ob = geo.loft("foot", loops, m["rubber"])
    geo.shade(ob, math.radians(40))
    return [ob]
