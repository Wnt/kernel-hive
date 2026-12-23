"""Sheet-metal kit and measurements shared by the DL380 Gen9 modules (dl380g9*.py).

`sheet` is the workhorse: a flat plate with any number of true holes, triangulated in one go, with the
walls of its holes and rim and nothing unseen. Millimetres; the server's own frame has its middle at x = 0,
front sheet edge at y = F, rear edge of the top cover at y = B and its underside at z = 0.
"""

import math

import geo
import pipeline as pl

try:
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
except ImportError:  # the repo's Python gate parses this without Blender
    bmesh = bpy = Vector = delaunay_2d_cdt = None

W, D, H = 445.4, 679.4, 86.2  # HP user guide p. 208; H is the sheet metal, the ears reach 87.3
F, B = -D / 2, D / 2
SEAM = F + 108.0  # joint between the fixed front plate and the access panel
IO, PCI, SFF = (
    B - 17.0,
    B - 13.0,
    B - 20.0,
)  # depth of the lower I/O panel, of the slot covers, of the upper right plate

X, BACK, UP = (1, 0, 0), (-1, 0, 0), (0, 0, 1)


def new(name, bm, mat, smooth=32):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(smooth))
    return ob


PLACE = {
    "x": lambda u, v, q: Vector((q, u, v)),
    "y": lambda u, v, q: Vector((u, q, v)),
    "z": lambda u, v, q: Vector((u, v, q)),
}


def _area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1], strict=True)) / 2


def sheet(name, outer, holes, a, b, mat, axis="y", rim=True, back=False, walls=True, short=0.0, inner=None):
    """Plate across `axis`: its face at depth a, holes and rim running back to depth b. Hole walls no longer than
    `short` are left out (the cut corners of small slots); `inner` is their material, when not the plate's."""
    put, s = PLACE[axis], 1 if a > b else -1
    normal = put(0, 0, s) - put(0, 0, 0)
    loops = [list(outer), *[list(h) for h in holes]]
    pts, faces = [], []
    for lp in loops:
        ids = list(range(len(pts), len(pts) + len(lp)))
        pts += [Vector((float(u), float(v))) for u, v in lp]
        faces.append(ids if _area(lp) > 0 else ids[::-1])
    co, _, tri, _, _, _ = delaunay_2d_cdt(pts, [], faces, 2, 1e-5)
    bm = bmesh.new()
    for q, n in ((a, normal), (b, -normal))[: 2 if back else 1]:
        vs = [bm.verts.new(put(c.x, c.y, q)) for c in co]
        for t in tri:
            f = bm.faces.new([vs[i] for i in t])
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
    for k, lp in enumerate(loops):
        if not (rim if k == 0 else walls):
            continue
        va, vb = [bm.verts.new(put(*p, a)) for p in lp], [bm.verts.new(put(*p, b)) for p in lp]
        turn = 1 if _area(lp) > 0 else -1
        for i, p in enumerate(lp):
            j = (i + 1) % len(lp)
            q = lp[j]
            if k and math.dist(p, q) < short:
                continue
            out = put((q[1] - p[1]) * turn, (p[0] - q[0]) * turn, 0)  # away from the loop's middle
            f = bm.faces.new((va[i], va[j], vb[j], vb[i]))
            f.normal_update()
            if f.normal.dot(out if k == 0 else -out) < 0:
                f.normal_flip()
            if k and inner:
                f.material_index = 1
    ob = new(name, bm, mat)
    if inner:
        ob.data.materials.append(inner)
    return ob


def rect(x0, x1, z0, z1, r=0.0, seg=1):
    w, h, c = abs(x1 - x0), abs(z1 - z0), ((x0 + x1) / 2, (z0 + z1) / 2)
    if r <= 0:
        return [
            (c[0] - w / 2, c[1] - h / 2),
            (c[0] + w / 2, c[1] - h / 2),
            (c[0] + w / 2, c[1] + h / 2),
            (c[0] - w / 2, c[1] + h / 2),
        ]
    return geo.rrect(w, h, r, seg, *c)


def disc(x, z, r, n=12, a=0.0):
    return [(x + r * math.cos(a + 2 * math.pi * i / n), z + r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


def hexagon(x, z, w=5.3, h=4.9, lo=None, hi=None):
    """Punched hexagon with its points left and right, cut off at heights lo and hi where the field ends."""
    q = w * 0.27
    p = [(x - w / 2, z), (x - q, z - h / 2), (x + q, z - h / 2), (x + w / 2, z), (x + q, z + h / 2), (x - q, z + h / 2)]
    for lim, keep in ((lo, 1), (hi, -1)):
        if lim is None:
            continue
        out = []
        for i, a in enumerate(p):
            b = p[(i + 1) % len(p)]
            ina, inb = keep * (a[1] - lim) >= 0, keep * (b[1] - lim) >= 0
            if ina:
                out.append(a)
            if ina != inb:
                t = (lim - a[1]) / (b[1] - a[1])
                out.append((a[0] + (b[0] - a[0]) * t, lim))
        p = out
    return p


def block(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    size = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    return geo.box(name, size, ((x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)), mat, r, seg)


def paint(ob, m, arts, name):
    """Plain colour from the print sheet's swatches: no material of its own, so no extra draw."""
    u0, v0, u1, v1 = arts["sw_" + name][0]
    ob.data.materials.clear()
    ob.data.materials.append(m["print"])
    for p in ob.data.polygons:
        p.material_index = 0
    for lp in pl.layer(ob.data, "art").data:
        lp.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
    return ob


def pic(m, arts, name, x0, x1, z0, z1, y, right=X, mat="print"):
    """A whole picture of an atlas on a flat rectangle of the front plane."""
    return geo.decal(
        "d_" + name, abs(x1 - x0), z1 - z0, ((x0 + x1) / 2, y, (z0 + z1) / 2), right, UP, m[mat], arts[name][0]
    )


def ink(m, arts, name, h, at, right=X, up=UP):
    """See-through print `h` mm high, centred at `at`."""
    r, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, at, right, up, m["decal"], r)


def turned(name, stations, mat, x, z, n=12, cap0=False, cap1=True):
    """Lathe work along y: [(radius, y), ...]."""
    return geo.loft(name, [geo.xz(disc(x, z, r, n), y) for r, y in stations], mat, cap0, cap1)


def screw(m, arts, x, z, y, r=3.0, h=1.8, n=12, right=BACK, head="torx"):
    s = 1 if right is BACK else -1
    ob = turned("screw", [(r, y - 0.3 * s), (r, y + h * 0.5 * s), (r * 0.72, y + h * s)], m["steel"], x, z, n)
    return [
        ob,
        geo.decal("d_cross", r * 1.25, r * 1.25, (x, y + (h + 0.05) * s, z), right, UP, m["decal"], arts[head][0]),
    ]


def pill(name, x0, x1, z0, z1, y, h, mat, seg=4, r=None):
    """Lozenge pressed out of a slot cover."""
    w, t, c = abs(x1 - x0), z1 - z0, ((x0 + x1) / 2, (z0 + z1) / 2)
    r = t / 2 if r is None else r
    lp = [geo.xz(geo.rrect(w - 2 * i, t - 2 * i, r - i, seg, *c), y + q) for i, q in ((0, 0), (0.5, h * 0.6), (1.4, h))]
    return geo.loft(name, lp, mat, False, True)


def hook(x, z=72.6, r=2.3, top=83.0):
    """Notch for an outline that runs from +x to -x along `top`: the open hook of a riser cage."""
    return [
        (x + r, top),
        *[(x + r * math.cos(a), z + r - r * math.sin(a)) for a in (math.pi * i / 6 for i in range(7))],
        (x - r, top),
    ]


def hook_rim(x, y, mat, z=72.6, r=2.3, top=81.0):
    pts = [
        (x + r + 1.0, top),
        *[(x + (r + 1.0) * math.cos(a), z + r - (r + 1.0) * math.sin(a)) for a in (math.pi * i / 6 for i in range(7))],
        (x - r - 1.0, top),
    ]
    return geo.pipe("hookrim", pts, 1.0, y, mat, 4, 0.7)


def cord(name, pts, rad, mat, n=8, turn=7.0, far=70.0):
    """Lead through pts: centripetal Catmull-Rom, sampled finely and thinned to one ring for every `turn` degrees of
    bend, so that bends are round and straight runs cost nothing."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        t0, t1 = 0.0, max((b - a).length, 1e-3) ** 0.5
        t2 = t1 + max((c - b).length, 1e-3) ** 0.5
        t3 = t2 + max((d - c).length, 1e-3) ** 0.5
        for i in range(24):
            t = t1 + (t2 - t1) * i / 24
            a1 = a * ((t1 - t) / (t1 - t0)) + b * ((t - t0) / (t1 - t0))
            a2 = b * ((t2 - t) / (t2 - t1)) + c * ((t - t1) / (t2 - t1))
            a3 = c * ((t3 - t) / (t3 - t2)) + d * ((t - t2) / (t3 - t2))
            b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
            b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
            path.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    path.append(p[-2])
    keep, bend, run = [path[0]], 0.0, 0.0
    for a, b, c in zip(path, path[1:], path[2:], strict=False):
        bend += math.degrees((b - a).angle(c - b, 0.0))
        run += (b - a).length
        if bend >= turn or run >= far:
            keep.append(b)
            bend = run = 0.0
    if (keep[-1] - path[-1]).length < rad:
        keep.pop()
    keep.append(path[-1])
    loops, side = [], None
    for i, q in enumerate(keep):
        d = (keep[min(i + 1, len(keep) - 1)] - keep[max(i - 1, 0)]).normalized()
        side = side or d.cross(Vector((0, 0, 1)))
        side = (side - d * side.dot(d)).normalized()
        up = side.cross(d)
        loops.append(
            [q + (side * math.cos(t) + up * math.sin(t)) * rad for t in (2 * math.pi * k / n for k in range(n))]
        )
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(60))
    return ob
