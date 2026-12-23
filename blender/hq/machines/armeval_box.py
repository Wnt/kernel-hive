"""The ARM Evaluation System's box: case, labels, rear, and the Tube cable with its two folds.

Box millimetres: x from the middle, y = 0 at the front, z = 0 the underside. The case has the BBC Micro's own side
profile (bbc_case.py). Sizes and their sources: armeval.sources.md."""

import math

import geo
import pipeline as pl
from machines import bbc_case as case

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

W, D = 207.0, case.D
LEAN = 0.0003
RISE = 51.0  # the parting line ends higher at the rear than the computer's
LABEL = (162.0, 27.5, 151.0)  # name plate: width, height up the slope, middle (desk y)
REAR = (84.0, 16.0, 55.6)  # rear film: half width, lower and upper edge
NOTCH = (-86.6, 0.6, 9.5, 16.0)  # recess with the vents under the film: x0, x1, depth, height
OPENING = (-83.0, 0.6, 35.5, 95.7)
FEET = [(x, y) for x in (-73.2, 73.2) for y in (20.5, 329.2)]
HOLES = [(x, y) for y in (22.7, 86.3) for x in (-96.0, 10.0, 97.0)]
LID_SCREW = (0.0, 13.0)
REAR_SCREWS = ((-74.5, 49.6), (74.5, 49.6))
FUSE, GLAND, SWITCH = (50.0, 36.0), (69.7, 36.0), (23.7, 36.3)
Y1 = D + 0.45  # face of the rear film


def rect_uv(ob, faces, rect, frame):
    """Lay the picture `rect` on the faces that pass; frame(co) gives (u, v) in 0..1."""
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = rect
    for f in ob.data.polygons:
        for li in f.loop_indices:
            q = frame(ob.data.vertices[ob.data.loops[li].vertex_index].co) if faces(f) else (0.004, 0.5)
            u, v = (min(max(t, 0.004), 0.996) for t in q)
            lay[li].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)


def lid(m, arts):
    top = case.shell("alid", case.lid_profile(RISE), m["case"], LEAN, w=W)
    geo.cut(top, [case.shell("in", case.lid_profile(RISE), None, LEAN, case.WALL, 9, w=W)], m["case"])
    w, h, y = LABEL
    s, a, b = y / case.COS, w / 2 + 0.35, h / 2 + 0.35
    geo.cut(top, [case.tilted(geo.prism("t", case.rect(-a, s - b, a, s + b), "z", -0.9, 5, None))], m["seam"])
    a, b = w / 2, h / 2
    plate = geo.prism("alabel", case.rect(-a, s - b, a, s + b), "z", -0.95, -0.12, m["armprint"], 0.25, 1)
    rect_uv(plate, lambda f: f.normal.z > 0.9, arts["arm"]["lid"], lambda c: ((c.x + a) / w, (c.y - s + b) / h))
    case.tilted(plate)
    slots = [geo.box("t", (q - p, 9, 3.4), ((p + q) / 2, D, 59.0), None, 0) for p, q in ((3.4, 65.4), (-65.6, -2.0))]
    geo.cut(top, slots, m["case"])
    return [top, plate]


def base(m):
    low = case.shell("abase", case.base_profile(RISE), m["case"], LEAN, w=W)
    geo.cut(low, [case.shell("in", case.base_profile(RISE), None, LEAN, case.WALL, 9, w=W)], m["case"])
    x0, x1, dy, h = NOTCH
    cx = (x0 + x1) / 2
    geo.cut(low, [geo.box("t", (x1 - x0, 2 * dy, h + 5), (cx, D, -5), None, 0)], m["case"])
    # the recess: its rear wall and its ceiling are one step, slit from top to bottom
    step = geo.prism("astep", [(D - dy - 2.4, 0.4), (D - dy, 0.4), (D - dy, h), (D - 1.0, h), (D - 1.0, h + 2.4), (D - dy - 2.4, h + 2.4)], "x", x0 - 2.2, x1 + 2.2, m["case"])
    geo.cut(step, [geo.box("t", (2.5, 10.6, 14), (x0 + 4.0 + 4.4 * i, D - dy + 2.1, 7.6), None, 0) for i in range(19)], m["case"])
    side = [(D - dy - 2.4, 0.6), (D - 3.6, 0.6), (D - 1.1, 3.8), (D - 1.1, h + 2.4), (D - dy - 2.4, h + 2.4)]
    sides = [geo.prism("astepside", side, "x", x - 1.1, x + 1.1, m["case"]) for x in (x0 - 1.1, x1 + 1.1)]
    a, b, c, d = OPENING
    slots = [geo.box("t", (67.0, 2.3, 9), (50.0, 38.0 + 5.1 * i, -3), None, 0) for i in range(12)]
    geo.cut(low, [geo.box("t", (b - a, d - c, 9), ((a + b) / 2, (c + d) / 2, -3), None, 0), *slots], m["case"])
    round_holes = [geo.cylinder("t", 3.6, -3, 9, "z", None, p, 18) for p in HOLES] + [geo.cylinder("t", 4.4, -3, 9, "z", None, LID_SCREW, 20)]
    geo.cut(low, round_holes, m["case"])
    out = [low, step, *sides]
    ring = lambda q, z: geo.xy([(LID_SCREW[0] + q * math.cos(math.tau * i / 24), LID_SCREW[1] + q * math.sin(math.tau * i / 24)) for i in range(24)], z)  # noqa: E731
    out.append(geo.loft("abase_rim", [ring(4.4, 2.6), ring(4.4, -0.5), ring(6.6, -0.5), ring(6.6, 0.4)], m["case"], False, False))
    for x, y in FEET:
        dome = [geo.xy([(x + q * math.cos(math.tau * i / 20), y + q * math.sin(math.tau * i / 20)) for i in range(20)], z)
                for q, z in ((9.8, 0.5), (9.8, -1.0), (8.8, -4.4), (6.2, -6.9), (2.8, -8.0))]  # fmt: skip
        out.append(geo.loft("foot", dome, m["dark"]))
    return [*out, lip(m)]


def lip(m):
    """Tongue inside the parting line."""
    loops = [geo.xy(geo.rrect(W - 5.6 + d, D - 5.6 + d, 2, 3, 0, D / 2), lambda x, y, dz=dz: case.seam(y, RISE) + dz)
             for d, dz in ((0, -1.6), (0, 1.8), (-2.0, 1.8), (-2.0, -1.6))]  # fmt: skip
    return geo.loft("alip", loops, m["case"], closed=True)


def rear(m, arts, low):
    """Black film with the switch, the fuse and the cord; seen from behind +x is on the left."""
    a, z0, z1 = REAR
    film = geo.box("arear", (2 * a, 0.75, z1 - z0), (0, D + 0.08, z0), m["armprint"], 0)
    rect_uv(film, lambda f: f.normal.y > 0.9, arts["arm"]["rear"], lambda c: ((a - c.x) / (2 * a), (c.z - z0) / (z1 - z0)))
    sx, sz = SWITCH
    for ob in (low, film):
        geo.cut(ob, [geo.box("t", (25, 14, 29), (sx, D, sz - 14.5), None, 0), geo.cylinder("t", 6.2, D - 7, D + 7, "y", None, FUSE, 24),
                     geo.cylinder("t", 5.6, D - 7, D + 7, "y", None, GLAND, 24)], m["dark"] if ob is low else None)  # fmt: skip
    out = [film]
    ring = [geo.xz(geo.rrect(w, h, r, 2, sx, sz), Y1 + d) for w, h, r, d in
            ((27.4, 31.4, 1.2, 0), (27.4, 31.4, 1.2, 1.4), (26.4, 30.4, 1.0, 2.0), (20.4, 23.0, 0.6, 2.0), (20.4, 23.0, 0.6, -5.0))]  # fmt: skip
    out.append(geo.loft("aswitch", ring, m["black"], False, True))
    rock = [(Y1 - 4.0, sz - 11.2), (Y1 + 0.9, sz - 11.2), (Y1 + 1.6, sz - 0.6), (Y1 + 6.2, sz + 9.8), (Y1 + 5.2, sz + 11.2), (Y1 - 4.0, sz + 11.2)]
    out.append(geo.prism("arocker", rock, "x", sx - 9.8, sx + 9.8, m["socket"], 0.5, 2))
    cyl = lambda n, r, p, q, mat, at, k=24, bev=0.0: geo.cylinder(n, r, Y1 + p, Y1 + q, "y", m[mat], at, k, bev)  # noqa: E731
    cap = cyl("afuse", 5.4, -2, 4.6, "black", FUSE, 24, 0.7)
    geo.cut(cap, [geo.box("t", (8.6, 4, 1.7), (FUSE[0], Y1 + 5, FUSE[1] - 0.85), None, 0)], m["void"])
    out += [cyl("afusering", 7.6, 0, 1.8, "black", FUSE, 24, 0.4), cap, cyl("agland", 6.9, -0.2, 3.2, "black", GLAND, 24, 0.9)]
    return out


def screws(m):
    """The three screws of the lid."""
    out = []
    for x, z in REAR_SCREWS:
        out += case.screw(m, (x, Y1 - 0.2, z), "+y", 3.2, "bronze")
    return out + case.screw(m, (*LID_SCREW, 2.6), "-z", 3.4, "tin", 1.0)


def psu_tray(m, arts):
    """Black insulating tray under the power supply: what one sees through the opening, with its label."""
    out = [geo.box("atray", (94, 62, 1.2), (-43, 58.5, 3.4), m["black"], 0)]
    w, h = 61.0, 38.0
    lab = geo.box("alabelpsu", (w, h, 0.25), (-33.7, 66.9, 3.2), m["armprint"], 0)
    rect_uv(lab, lambda f: f.normal.z < -0.9, arts["arm"]["psu"], lambda c: ((-33.7 + w / 2 - c.x) / w, (c.y - 66.9 + h / 2) / h))
    return [*out, lab]


# --- the Tube cable -------------------------------------------------------------

HALF = 25.4  # half the width of forty conductors
CX, CY = -43.0, 62.8  # middle of the fold under the box
BEND = (93.4, 10.0)  # y, z where the cable turns up into the box: the plug's end is a part of its own above it
T = 0.45  # half thickness


def strip(name, rows, mat, rect):
    """Flat cable through rows of (edge with the red conductor, other edge)."""
    top, low = [], []
    for i, (a, b) in enumerate(rows):
        p, q = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]
        along = (q[0] + q[1]) - (p[0] + p[1])
        n = (b - a).cross(along).normalized() * T
        top.append((a + n, b + n))
        low.append((a - n, b - n))
    v, f, uv = [], [], []
    u0, v0, u1, v1 = rect
    vm = (v0 + v1) / 2
    for side in (top, low):
        for a, b in side:
            v += [a, b]
    n = 2 * len(rows)
    for i in range(len(rows) - 1):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        f += [(a, b, c, d), (n + d, n + c, n + b, n + a), (a, d, n + d, n + a), (c, b, n + b, n + c)]
        uv += [[u0, u1, u1, u0], [u0, u1, u1, u0], [u0] * 4, [u1] * 4]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    lay = me.uv_layers.new(name="art").data
    i = 0
    for q in uv:
        for u in q:
            lay[i].uv = (u, vm)
            i += 1
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(50))
    return ob


def across(y, z):
    return Vector((CX - HALF, y, z)), Vector((CX + HALF, y, z))


def arc(cy, cz, r, a0, a1, n):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def tube_cable(m, arts, bbc_x):
    """From the bend under the board out of the box, folded twice, to the plug in the BBC Micro. bbc_x: middle of its header."""
    y, z = BEND
    r, z1, z2, z3 = 3.4, -3.4, -4.7, -6.0
    rows = [across(*q) for q in [(y, z), (y, z / 2), *arc(y - r, z1 + r, r, 0, -90, 5)]]
    h = HALF
    c = lambda x, sx, sy, zz, out=0.0, o=(0, 0): Vector((x + sx * h + o[0] * out, CY + sy * h + o[1] * out, zz))  # noqa: E731
    k = 0.7071
    for zz, o in ((z1, 0.0), ((z1 + z2) / 2, 0.65), (z2, 0.0)):  # first crease: from the front to the left
        rows.append((c(CX, -1, -1, zz, o, (k, -k)), c(CX, 1, 1, zz, o, (k, -k))))
    mid = (CX - HALF + bbc_x + HALF) / 2
    rows.append((Vector((mid, CY - h, z2)), Vector((mid, CY + h, z2))))
    for zz, o in ((z2, 0.0), ((z2 + z3) / 2, 0.65), (z3, 0.0)):  # second crease: from the left to the rear
        rows.append((c(bbc_x, 1, -1, zz, o, (-k, -k)), c(bbc_x, -1, 1, zz, o, (-k, -k))))
    yp = 93.4  # wire side of the plug, whose face looks to the rear
    up = [(yp - r, z3), *arc(yp - r, z3 + r, r, -90, 0, 5)[1:], (yp, 14.6)]
    rows += [(Vector((bbc_x + h, a, b)), Vector((bbc_x - h, a, b))) for a, b in up]
    out = [strip("aribbon", rows, m["armprint"], arts["arm"]["ribbon"])]
    zc = 11.9
    out.append(geo.box("aplug", (55.0, 9.0, 5.8), (bbc_x, yp + 5.0, zc - 2.9), m["header"], 0.4, 1))
    out.append(geo.box("aplugcap", (57.0, 3.4, 6.2), (bbc_x, yp - 2.1, zc - 3.1), m["header"], 0.5, 1))
    return out


def plug_end(m, arts, x, y, zb):
    """The end at the board: connector half on the pins, the cable clamped in it and led over the board's front edge."""
    yb, z = BEND
    zc = zb + 9.0
    way = [(y + 3.6, zc), (y - 3.0, zc), *arc(yb + 7.0, zc - 7.0, 7.0, 90, 180, 6), (yb, z)]
    out = [strip("aribbon_end", [across(*q) for q in way], m["armprint"], arts["arm"]["ribbon"])]
    out.append(geo.box("aconn", (60.0, 8.2, 5.6), (x, y, zc - 6.0), m["header"], 0.4, 1))
    out.append(geo.box("aconncap", (60.0, 8.2, 2.6), (x, y, zc + 0.5), m["header"], 0.5, 1))
    for s in (-1, 1):
        out.append(geo.box("aconnear", (3.0, 6.0, 9.0), (x + s * 28.6, y, zc - 5.9), m["header"], 0.3, 1))
    return out


def far(m):
    """Few faces: the wedge and the cable's visible stretch."""
    prof = [(1, 1), (1, 33), (4, 36.6), (case.BREAK, 61.9), (342, 65.8), (344, 63), (344, 1)]
    return [geo.prism("f", prof, "x", -W / 2 + 0.6, W / 2 - 0.6, m["case"]), geo.box("f", (30, 2 * HALF, 1.0), (-W / 2 - 6, CY, -5.2), m["header"], 0)]
