"""Shapes that the c3700 files share: sheets bent to the front's bow, blinds, prints on bent faces, connectors standing on end."""

import math

import geo

from machines import dl380g9_kit as kit
from machines.c3700_layout import bow

try:
    import bmesh
    import bpy
except ImportError:  # the art stage runs outside Blender
    bmesh = bpy = None


def bend(ob, depth, step=9.0):
    """Cut the object into strips across x and push every vertex to `depth(x, z)` behind where it lies."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    xs = [v.co.x for v in bm.verts]
    lo, hi = min(xs), max(xs)
    n = max(1, round((hi - lo) / step))
    for i in range(1, n):
        geom = [*bm.verts, *bm.edges, *bm.faces]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(lo + (hi - lo) * i / n, 0, 0), plane_no=(1, 0, 0), dist=1e-4)
    for v in bm.verts:
        v.co.y += depth(v.co.x, v.co.z)
    bm.normal_update()
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(32))
    return ob


def steps(ob, heights):
    """Cut the object at these heights, so that `bend` can curve it upwards too."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for z in heights:
        geom = [*bm.verts, *bm.edges, *bm.faces]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), dist=1e-4)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def bowed(name, outer, holes, mat, thick=2.5, y=0.0, depth=None, **kw):
    ob = kit.sheet(name, outer, holes, y, y + thick, mat, **kw)
    return bend(ob, depth or (lambda x, z: bow(x)))


def section(name, xs, fn, mat, angle=50):
    """Strip lofted along x: fn(x) gives its (y, z) profile."""
    ob = geo.loft(name, [[geo.Vector((x, y, z)) for y, z in fn(x)] for x in xs], mat, False, False)
    geo.shade(ob, math.radians(angle))
    return ob


LIP = ((13.0, -4.6), (6.0, -4.9), (3.0, -5.8), (1.3, -7.6), (0.4, -10.4), (0.0, -14.8))


def blind(name, at, mat, depth=bow, scale=1.0, n=14, turn=4.5):
    """Curved lip that comes out of the shadow of an opening (x0, x1, z0, z1) and meets the face at its lower edge."""
    x0, x1, z0, z1 = at
    k = (z1 - z0) / 14.8
    ends = [turn * q for q in (0.0, 0.12, 0.35, 0.7, 1.0)]
    xs = (
        [x0 + e for e in ends]
        + [x0 + turn + (x1 - x0 - 2 * turn) * i / n for i in range(1, n)]
        + [x1 - e for e in reversed(ends)]
    )

    def fn(x):
        e = min(1.0, min(x - x0, x1 - x) / turn)
        f = 0.25 + 0.75 * math.sqrt(max(0.0, 1 - (1 - e) ** 2))
        return [(depth(x) + a * scale, z0 + (z1 + b * k - z0) * f) for a, b in LIP]

    return section(name, xs, fn, mat)


def film(m, arts, name, x0, x1, z0, z1, depth, nu=8, off=0.2, mat="decal"):
    """Print on the bent front."""

    def at(a, b):
        x = (x0 + x1) / 2 + a * (x1 - x0)
        z = (z0 + z1) / 2 + b * (z1 - z0)
        return geo.Vector((x, depth(x, z) - off, z))

    return geo.wrap_decal("d_" + name, at, m[mat], arts[name][0], nu, 1)


def upright(obs, x, z):
    """Connector drawn round the origin with its long side level, turned on end: its upper side then looks towards -x."""
    for ob in obs:
        geo.move(ob, (x, 0, z), (0, -90, 0))
    return obs


def strip(name, rows, mat, out, angle=60):
    """Open sheet between rows of points, seen from the side `out`."""
    n = len(rows[0])
    me = bpy.data.meshes.new(name)
    faces = [
        (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)
        for j in range(len(rows) - 1)
        for i in range(n - 1)
    ]
    me.from_pydata([p for row in rows for p in row], [], faces)
    me.update()
    if sum((p.normal * p.area for p in me.polygons), geo.Vector()).dot(geo.Vector(out)) < 0:
        me.flip_normals()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    geo.shade(ob, math.radians(angle))
    return ob
