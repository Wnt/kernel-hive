"""Make an open file smaller without touching what a visitor can see. Used by the open kits of bbc, besm6, lisa, a500 and gt40.

`trim` takes away the faces that nothing outside their own part can see from any side: undersides on a board, ends of a
tube inside another, backs of closed boxes. A part moves as one piece, so such a face stays hidden in every step.
It also rounds the corners to 1/256 mm (1/128 on the desk of the besm6, metres wide): the packer then finds the last
byte of every number empty (5 to 8 % of a file).
`twin` lets two equal parts share one mesh.
`sheet` blanks the pictures of an atlas that no face of the open file reads, such as the labels of a closed monitor.
"""

import math
import random

try:
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bpy = Vector = BVHTree = None

import geo

RAYS = 160
LIFT = 0.004  # mm off the face
GRID = 256  # steps in a millimetre


def rays():
    out = []
    for i in range(RAYS):
        z, a = 1 - (2 * i + 1) / RAYS, i * 2.399963
        r = math.sqrt(1 - z * z)
        out.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return out


def spots(a, b, c, rnd):
    """Points of a triangle: middle, near its corners and edges, and one for every 6 square millimetres."""
    m = (a + b + c) / 3
    yield m
    for p, q in ((a, b), (b, c), (c, a)):
        yield m.lerp(p, 0.92)
        yield m.lerp((p + q) / 2, 0.92)
    for _ in range(min(600, int((b - a).cross(c - a).length / 12))):
        u, v = rnd.random(), rnd.random()
        if u + v > 1:
            u, v = 1 - u, 1 - v
        yield a + (b - a) * u + (c - a) * v


def area_normal(p):
    """Normal of the face with the corners `p`, as long as twice its area."""
    return sum(((b - p[0]).cross(c - p[0]) for b, c in zip(p[1:], p[2:], strict=False)), Vector())


def see_through(m):
    return m is None or m.blend_method == "BLEND" or bool(m.get("print"))


def trim(part, grid=GRID):
    """Leave out the faces of a Part that cannot be seen and round its corners; every normal of the rest stays."""
    rest = [o for o in part.objs if not o.name.startswith(("caps", "bits", "tube_edge"))]
    geo.weigh(rest)  # as openable.build would, but while the hidden faces still weigh in
    obs, points, solid = part.objs, [], []
    for o in obs:
        n = len(points)
        points += [o.matrix_world @ v.co for v in o.data.vertices]
        clear = [see_through(m) for m in o.data.materials]
        o.data.calc_loop_triangles()  # not the faces: a bent quad could be split the other way and cover itself
        solid += [
            tuple(n + i for i in t.vertices) for t in o.data.loop_triangles if not (clear and clear[t.material_index])
        ]
    tree, ways, rnd, gone, start = BVHTree.FromPolygons(points, solid), rays(), random.Random(1), 0, 0

    def seen(tri):
        a, b, c = tri
        n = (b - a).cross(c - a)
        if n.length < 1e-9:
            return False
        n.normalize()
        for p in spots(a, b, c, rnd):
            for side in (n, -n):  # the hall draws both sides
                s = p + side * LIFT
                if any(d.dot(side) > 0.03 and tree.ray_cast(s, d)[0] is None for d in ways):
                    return True
        return False

    for o in obs:
        me = o.data
        clear, tris = [see_through(m) for m in me.materials], {}
        for t in me.loop_triangles:
            tris.setdefault(t.polygon_index, []).append([points[start + i] for i in t.vertices])
        start += len(me.vertices)
        keep = [(clear and clear[f.material_index]) or any(map(seen, tris[f.index])) for f in me.polygons]
        gone += keep.count(False)
        o.data = copied(me, keep, grid)
        if o in rest:
            o.name = "bits_" + o.name  # weighed already
    print("[hq] hidden faces left out of", part.id, gone, flush=True)


def dented(p):
    """Whether the outline `p` turns inwards somewhere."""
    n = area_normal(p)
    turns = [(b - a).cross(c - b).dot(n) for a, b, c in zip(p, p[1:] + p[:1], p[2:] + p[:2], strict=True)]
    return min(turns) < -1e-6 * max(turns)


def on_grid(me, faces, grid):
    """Corners of the mesh, rounded. The faces that would turn or shrink away by it keep theirs: they would spoil the
    normals round them. So do frames round an opening: they are cut in triangles again on the way out, and with the corners
    moved the cut can close the opening."""
    was = [v.co.copy() for v in me.vertices]
    now = [Vector([round(c * grid) / grid for c in v]) for v in was]
    for f in faces:
        if len(f.vertices) > 4 and dented([was[v] for v in f.vertices]):
            for v in f.vertices:
                now[v] = was[v]
    while True:
        bad = set()
        for f in faces:
            old, new = (area_normal([at[v] for v in f.vertices]) for at in (was, now))
            if new.length < old.length / 2 or new.dot(old) < 0.998 * new.length * old.length:
                bad.update(v for v in f.vertices if now[v] != was[v])
        if not bad:
            return now
        for v in bad:
            now[v] = was[v]


def copied(me, keep, grid):
    """The mesh on the grid with the faces marked in `keep`, their materials, texture coordinates and normals. Faces
    without any area, left over by the bevels, go too."""
    normals = [tuple(n.vector) for n in me.corner_normals]
    faces = [f for f in me.polygons if keep[f.index] and f.area > 1e-5]
    corner = [q.vertex_index for q in me.loops]
    loops = [i for f in faces for i in f.loop_indices]
    used = sorted({corner[i] for i in loops})
    at = {i: n for n, i in enumerate(used)}
    co = on_grid(me, faces, grid)
    new = bpy.data.meshes.new(me.name)
    new.from_pydata([co[i] for i in used], [], [[at[v] for v in f.vertices] for f in faces])
    for m in me.materials:
        new.materials.append(m)
    new.polygons.foreach_set("material_index", [f.material_index for f in faces])
    new.polygons.foreach_set("use_smooth", [True] * len(faces))
    for lay in me.uv_layers:
        uv = [tuple(q.uv) for q in lay.data]
        new.uv_layers.new(name=lay.name).data.foreach_set("uv", [c for i in loops for c in uv[i]])
    if faces:
        new.normals_split_custom_set([normals[i] for i in loops])
        want = [Vector(normals[i]) for i in loops]  # a few are short or nothing, on slivers
        turned = [n.vector.dot(w) < 0.99 * w.length for n, w in zip(new.corner_normals, want, strict=True)]
        off = sum(f.area for f in new.polygons if any(turned[i] for i in f.loop_indices))
        if off > 1:  # square millimetres
            print("[hq] left whole, it cannot hold its normals:", me.name, flush=True)
            return me
    return new


def twin(part, of, by):
    """`part` shows the same mesh and shade as the part `of`, `by` millimetres away: the file holds it once."""
    one = geo.join(of.objs, "bits_" + of.id)
    for o in part.objs:
        bpy.data.objects.remove(o)
    two = bpy.data.objects.new("bits_" + part.id, one.data)
    bpy.context.collection.objects.link(two)
    two.location = by
    of.objs, part.objs, part.ao = [one], [two], None


def sheet(parts, name, a, edge=14):
    """Blank every picture of the atlas `a`/`name`.png that no face of the parts reads; places on the sheet stay as they are."""
    import numpy as np

    im = next(i for i in bpy.data.images if bpy.path.basename(i.filepath) == name + ".png")
    w, h = im.size
    wanted = np.zeros((h, w), bool)
    mats = {
        m for m in bpy.data.materials if m.use_nodes and any(getattr(n, "image", None) == im for n in m.node_tree.nodes)
    }
    for o in (o for p in parts for o in p.objs):
        reads, uv = [m in mats for m in o.data.materials], o.data.uv_layers.get("art")
        if not any(reads) or not uv:
            continue
        for f in o.data.polygons:
            if reads[f.material_index]:
                q = [uv.data[i].uv for i in f.loop_indices]
                x0, x1, y0, y1 = (g(c[k] for c in q) for k in (0, 1) for g in (min, max))
                wanted[
                    max(0, int(y0 * h) - edge) : int(y1 * h) + edge + 1,
                    max(0, int(x0 * w) - edge) : int(x1 * w) + edge + 1,
                ] = True
    px = np.empty(w * h * 4, "f4")
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    px[~wanted] = (0, 0, 0, 0 if im.depth == 32 else 1)
    new = bpy.data.images.new(name + "_open", w, h, alpha=im.depth == 32)
    new.colorspace_settings.name = im.colorspace_settings.name
    new.pixels.foreach_set(px.ravel())
    new.filepath_raw, new.file_format = f"{a}/{name}_open.png", "PNG"
    new.save()
    for m in mats:
        for n in m.node_tree.nodes:
            if getattr(n, "image", None) == im:
                n.image = new
    print("[hq] sheet", name, f"{wanted.mean():.2f} of it is read", flush=True)
