"""Leaves out the faces of the Amiga 3000 desk set that nobody can see, so that the mouse fits the triangle limit.

A face goes when none of 300 directions leads from any point of it, taken 2.5 mm apart, out into the open, with only the parts it always stays with in the way: a plug is judged without its socket, the mouse without the desk.
"""

import math

try:
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bmesh = bpy = Vector = BVHTree = None


def directions(n=300):
    out = []
    for i in range(n):
        z = 1 - (2 * i + 1) / n
        r, t = math.sqrt(1 - z * z), i * math.pi * (3 - math.sqrt(5))
        out.append(Vector((r * math.cos(t), r * math.sin(t), z)))
    return out


def unseen(parts, also=()):
    """Delete the hidden faces of the list `parts`, and the parts that have no others; `also` stands in the way too. Tube faces and lone faces stay."""
    v, f = [], []
    for o in [*parts, *also]:
        b = len(v)
        v += [p.co.copy() for p in o.data.vertices]
        f += [[b + i for i in p.vertices] for p in o.data.polygons]
    tree, ways = BVHTree.FromPolygons(v, f), directions()

    def seen(at, n):
        if tree.ray_cast(at + n * 0.02, n)[0] is None:
            return True
        return any(d.dot(n) > 0.02 and tree.ray_cast(at + n * 0.02, d)[0] is None for d in ways)

    for o in list(parts):
        me = o.data
        if len(me.polygons) < 2 or o.name.startswith("tube_edge"):
            continue
        me.calc_loop_triangles()
        open_ = set()
        for t in me.loop_triangles:  # a big face may be bent round a window: its own middle can lie outside it
            if t.polygon_index in open_:
                continue
            c, n = [me.vertices[i].co for i in t.vertices], me.polygons[t.polygon_index].normal
            k = max(2, math.ceil(max((c[i] - c[i - 1]).length for i in range(3)) / 2.5))
            if k > 12:  # large ones cost much time and few triangles: they stay
                open_.add(t.polygon_index)
                continue
            m = (c[0] + c[1] + c[2]) / 3
            pts = (
                m.lerp((c[0] * i + c[1] * j + c[2] * (k - i - j)) / k, 0.96)
                for i in range(k + 1)
                for j in range(k + 1 - i)
            )
            if any(seen(q, n) for q in pts):
                open_.add(t.polygon_index)
        gone = set(range(len(me.polygons))) - open_
        if len(gone) == len(me.polygons):
            parts.remove(o)
            bpy.data.objects.remove(o)
        elif gone:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.index in gone], context="FACES")
            bm.to_mesh(me)
            bm.free()
