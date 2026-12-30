"""Two helpers the Deskpro EN files share: a smooth curve through points, and printing on curved plastic."""

import bisect
import math

import geo

try:
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bmesh = bpy = Vector = BVHTree = None


def curve(pts):
    """Monotone cubic through (x, y) points sorted by x, as a function."""
    xs, ys = zip(*pts, strict=True)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    m = [d[0], *(0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:], strict=False)), d[-1]]

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = bisect.bisect_right(xs, x) - 1
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        return ((2 * t**3 - 3 * t * t + 1) * ys[i] + (t**3 - 2 * t * t + t) * h * m[i]
                + (3 * t * t - 2 * t**3) * ys[i + 1] + (t**3 - t * t) * h * m[i + 1])  # fmt: skip

    return f


def tree(*obs):
    """Ray target of whole objects. They are triangulated first: a long bent quad would be split one way here and
    another way in the export, and the prints would sink into it."""
    vs, fs = [], []
    for ob in obs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
        n = len(vs)
        vs += [v.co.copy() for v in ob.data.vertices]
        fs += [[n + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


def cling(bvh, m, arts, name, w, at, right, up, look, nu=8, nv=4, off=0.12, h=None, mat="decal"):
    """Print `name`, w mm wide, laid on the surface that `look` meets from `at` (a point outside it)."""
    rect, asp = arts[name]
    h = h or w / asp
    at, r, u, k = Vector(at), Vector(right).normalized(), Vector(up).normalized(), Vector(look).normalized()

    def p(a, b):
        o = at + r * a * w + u * b * h
        q, n, _i, _d = bvh.ray_cast(o, k)
        if q is None:
            return bvh.find_nearest(o)[0] - k * off
        return q + (n if n.dot(k) < 0 else -n) * off

    return geo.wrap_decal("d_" + name, p, m[mat], rect, nu, nv)


def drop_faces(ob, away):
    """Remove the faces for which away(centre, normal) holds: undersides that nobody can see."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if away(f.calc_center_median(), f.normal)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def cord(name, pts, rad, mat, n, pers):
    """Cable like geo.tube, with the number of rings given for each span: many where it is seen, few behind the unit."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for i, per in enumerate(pers, 1):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    path.append(p[-2])
    assert len(pers) == len(pts) - 1
    loops, side = [], None
    for i, q in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = side or d.cross(Vector((0, 0, 1)))
        side = (side - d * side.dot(d)).normalized()
        up = side.cross(d)
        loops.append([q + side * rad * math.cos(2 * math.pi * k / n) + up * rad * math.sin(2 * math.pi * k / n) for k in range(n)])
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(60))
    return ob


def ribbon(name, rows, mat):
    """Open strip of quads through rows of two points."""
    me = bpy.data.meshes.new(name)
    vs = [v for r in rows for v in r]
    me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rows) - 1)])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob
