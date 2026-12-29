"""Measurements and surfaces shared by the Intergraph TDZ 2000 modules (tdz2000*.py).

Millimetres in the tower's own frame: x right as seen from the front, y = 0 at the face of the front frame and + to the rear, z = 0 at
the lower edge of the tower's skirt, which is the top of the expansion base. AT moves everything to the frame of the station (origin
on the floor under the middle of the base). Sources: tdz2000.sources.md."""

import math

import geo

try:
    import bmesh
    import bpy
except ImportError:  # the repo's Python gate parses this without Blender
    bmesh = bpy = None

BASE_H = 172.0
AT = (0.0, -234.0, BASE_H)
HALF, DEPTH, REAR = (
    100.0,
    513.0,
    507.0,
)  # half width of the case, depth with its rear edges, outer face of the rear sheet
SEAM = 26.0  # joint between the front bezel and the case behind it
SIDE_TOP, CASE_LOW = 527.0, 15.0
FRONT_TOP, REAR_TOP, CROWN = (
    549.0,
    529.0,
    13.0,
)  # corners of the top cover in front and behind; its middle is higher by CROWN
OPEN_X, OPEN_Z = 88.0, 535.0  # opening of the front frame and the shoulder where the door is notched
NOTCH = 70.0
DOOR_LINE = 324.0
OVAL = (0.0, 489.0, 64.0, 34.0)
ROOF = 522.0  # top sheet of the case; the open door lies on it, under the top cover
UP = (0, 0, 1)


def arch(x, corner=FRONT_TOP, crown=CROWN, half=HALF):
    return corner + crown * (1 - (x / half) ** 2)


def door_top(x):
    return 544.0 + 4.0 * (1 - (x / NOTCH) ** 2)


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def table(rows, q):
    """Value at q on a line through (place, value) rows, eased by monotone cubic pieces."""
    if q <= rows[0][0]:
        return rows[0][1]
    if q >= rows[-1][0]:
        return rows[-1][1]
    d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:], strict=False)]
    s = [d[0], *[0.0 if p * r <= 0 else 2 * p * r / (p + r) for p, r in zip(d, d[1:], strict=False)], d[-1]]
    for i, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
        if q <= b[0]:
            h = b[0] - a[0]
            t = (q - a[0]) / h
            return (
                (1 + 2 * t) * (1 - t) ** 2 * a[1]
                + t * (1 - t) ** 2 * h * s[i]
                + t * t * (3 - 2 * t) * b[1]
                + t * t * (t - 1) * h * s[i + 1]
            )
    return rows[-1][1]


def swell(z):
    """How far the middle panel of door and lower front stands out, by height."""
    return table([(60, 19.0), (120, 16.0), (200, 14.5), (324, 13.0), (388, 9.5), (444, 5.0), (480, 3.5)], z)


def waist(z):
    """Half width of the lower panel: its sides curve out towards the foot."""
    return table(
        [(58, 97.0), (80, 94.5), (110, 89.5), (150, 83.0), (200, 76.0), (255, 71.5), (295, 69.8), (324, 69.5)], z
    )


def round_in(d, r=3.0):
    """Share of the full height at distance d from a rounded edge."""
    q = min(max(d / r, 0.0), 1.0)
    return math.sqrt(1 - (1 - q) ** 2)


def grid(name, rows, mat, out, closed=False, angle=34):
    """Skin through rows of points; `out` is a direction, or a function of a point, that its faces look along."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    n = len(rows[0])
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            q = [a[i], a[j], b[j], b[i]]
            if min((q[k].co - q[k - 1].co).length for k in range(4)) < 1e-5:
                keep = []
                for v in q:
                    if all((v.co - w.co).length > 1e-5 for w in keep):
                        keep.append(v)
                q = keep
            if len(q) < 3:
                continue
            f = bm.faces.new(q)
            f.normal_update()
    turn = 0.0
    for f in bm.faces:
        c = f.calc_center_median()
        d = geo.Vector(out(c) if callable(out) else out)
        turn += f.normal.dot(d) * f.calc_area()
    if turn < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(angle))
    return ob


def spread(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def uv(ob, mat, at):
    """Print on an object: at(point) gives the place in the sheet."""
    me = ob.data
    lay = me.uv_layers.get("art") or me.uv_layers.new(name="art")
    for lp in me.loops:
        lay.data[lp.index].uv = at(me.vertices[lp.vertex_index].co)
    me.materials.clear()
    me.materials.append(mat)
    return ob


def oval(name, x, z, a, b, y, h, m, rect, dome=1.2, r=1.6, n=40, slope=0.0):
    """Printed oval badge standing h out of the face at depth y (its back), slightly domed. `slope` leans it: mm of depth per mm of
    height."""
    rows = []
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    for inset, up in ((0, 0), (0, h - r), (r * 0.3, h - r * 0.3), (r, h)):
        rows.append([(x + (a - inset) * c, y - up + slope * (b - inset) * s, z + (b - inset) * s) for c, s in ring])
    for k in (0.88, 0.7, 0.46, 0.22, 1e-8):
        rows.append([(x + a * k * c, y - h - dome * (1 - k * k) + slope * b * k * s, z + b * k * s) for c, s in ring])
    ob = grid(name, rows, m["print"], (0, -1, 0), True)
    u0, v0, u1, v1 = rect
    return uv(
        ob, m["print"], lambda p: (u0 + (u1 - u0) * ((p.x - x) / a + 1) / 2, v0 + (v1 - v0) * ((p.z - z) / b + 1) / 2)
    )
