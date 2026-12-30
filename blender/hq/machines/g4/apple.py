"""Apple marks of the Power Mac G4 and its display as pieces cut to the outline of the mark.
A square with a clear ground would throw the shadow of the whole square on the panel behind it: viewers let every
mesh cast a shadow and do not look at the clear parts of its picture."""

import math

import apple_art

try:
    import bpy
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
except ImportError:  # the pictures are drawn outside Blender
    bpy = None


def _outline(pad, grow, per):
    """The two outlines in the square of the art (0..1, y down), widened by `grow` so that a drawn edge stays whole;
    `per` points for each traced one."""
    out = []
    for pts, sharp in ((apple_art.BODY, (0, 5, 10)), (apple_art.LEAF, (0, 4))):
        q = [Vector(p) / 1000 for p in apple_art.smooth(pts, sharp, per)]
        area = sum(a.x * b.y - b.x * a.y for a, b in zip(q, q[1:] + q[:1], strict=True))
        wide = []
        for i, p in enumerate(q):
            a, b = q[i - 1], q[(i + 1) % len(q)]
            u, v = (p - a).normalized(), (b - p).normalized()
            n = Vector((u.y + v.y, -u.x - v.x)) * math.copysign(1.0, area)
            n.normalize()
            wide.append(p + n * grow / max(0.6, abs(n.x * u.y - n.y * u.x)))
        out.append([(p + Vector((pad, pad))) / (1 + 2 * pad) for p in wide])
    return out


def mark(name, at, mat, rect, pad=0.0, grow=0.012, n=7, per=2):
    """The mark on a curved surface: at(u, v), u and v in -0.5..0.5, gives the point, as for geo.wrap_decal."""
    pts, loops = [], []
    for ring in _outline(pad, grow, per):
        loops.append(list(range(len(pts), len(pts) + len(ring))))
        pts += ring
    pts += [Vector((i / n, j / n)) for i in range(1, n) for j in range(1, n)]  # follow the curve of the panel
    vs, _e, fs, *_ = delaunay_2d_cdt(pts, [], loops, 1, 1e-6)
    u0, v0, u1, v1 = rect
    used = sorted({i for f in fs for i in f})
    new = {i: k for k, i in enumerate(used)}
    co = [Vector(at(vs[i].x - 0.5, 0.5 - vs[i].y)) for i in used]
    # wound as the squares of geo.wrap_decal: u to the right, v up
    faces = [[new[i] for i in f] for f in fs]
    for k, f in enumerate(fs):
        a, b, c = (vs[i] for i in f[:3])
        if (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) > 0:
            faces[k].reverse()
    me = bpy.data.meshes.new(name)
    me.from_pydata(co, [], faces)
    lay = me.uv_layers.new(name="art").data
    for lp in me.loops:
        p = vs[used[lp.vertex_index]]
        lay[lp.index].uv = (u0 + (u1 - u0) * p.x, v1 + (v0 - v1) * p.y)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob
