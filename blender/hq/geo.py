"""Geometry kit for the HQ hero machines. Units are MILLIMETRES, front is -Y,
+Z is up; `finish()` in pipeline.py converts to metres on export.

The rule that makes these read as real plastic: a machine is a set of separate
mouldings with real gaps between them, and every visible edge has a radius.
Prefer `loft` (clean quads, exact profile) over booleans; use `cut` only for
holes in otherwise plain slabs.
"""

import math

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:  # the repo's Python gate parses this without Blender
    bmesh = bpy = Matrix = Vector = None

SMOOTH = math.radians(32)


def _link(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    shade(ob)
    return ob


def shade(ob, angle=SMOOTH):
    for p in ob.data.polygons:
        p.use_smooth = True
    if hasattr(ob.data, "use_auto_smooth"):  # Blender 4.0
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = angle
    else:  # 4.1 on: sharp edges are stored in the mesh
        ob.data.set_sharp_from_angle(angle=angle)


def rrect(w, h, r, seg=5, cx=0.0, cy=0.0):
    """Rounded rectangle, CCW, 4*(seg+1) points. `r` may be 4 radii: BR TR TL BL."""
    rs = r if isinstance(r, (list, tuple)) else (r,) * 4
    out = []
    corners = ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180))
    for (sx, sy, a0), rad in zip(corners, rs, strict=True):
        rad = max(rad, 0.01)
        ox, oy = cx + sx * (w / 2 - rad), cy + sy * (h / 2 - rad)
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            out.append((ox + rad * math.cos(a), oy + rad * math.sin(a)))
    return out


def xz(pts, y):
    """2D points -> loop in the front plane at depth y."""
    return [Vector((x, y, z)) for x, z in pts]


def xy(pts, z):
    """2D points -> loop in plan at height z (z may be a function of x, y)."""
    return [Vector((x, y, z(x, y) if callable(z) else z)) for x, y in pts]


def yz(pts, x):
    return [Vector((x, y, z)) for y, z in pts]


def loft(name, loops, mat, cap0=True, cap1=True, closed=False):
    """Skin equal-length closed loops. The workhorse: bezels, shells, keycaps."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(loops[0])
    pairs = list(zip(vs, vs[1:], strict=False))
    if closed:
        pairs.append((vs[-1], vs[0]))
    for a, b in pairs:
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap0 and not closed:
        bm.faces.new(vs[0])
    if cap1 and not closed:
        bm.faces.new(vs[-1])
    return _link(name, bm, mat)


def edge_arc(r, seg=4):
    """(inset, advance) pairs that round an edge: 0,0 is the face, r,r the side."""
    return [
        (r * (1 - math.sin(math.pi / 2 * i / seg)), r * (1 - math.cos(math.pi / 2 * i / seg))) for i in range(seg + 1)
    ]


def box(name, size, at, mat, r=1.0, seg=3):
    """Rounded box; `at` is the centre of its base."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(at[0], at[1], at[2] + size[2] / 2), verts=bm.verts)
    if r > 0:
        r = min(r, min(size) * 0.49)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=0.5, affect="EDGES")
    return _link(name, bm, mat)


def prism(name, pts, axis, a, b, mat, r=0.0, seg=3):
    """Extrude a 2D polygon from a to b along axis 'x' (pts=y,z), 'y' (x,z), 'z' (x,y)."""
    place = {"x": yz, "y": xz, "z": xy}[axis]
    ob = loft(name, [place(pts, a), place(pts, b)], mat)
    if r > 0:
        bevel(ob, r, seg)
    return ob


def cylinder(name, rad, a, b, axis, mat, at=(0, 0), n=24, r=0.0):
    pts = [(at[0] + rad * math.cos(2 * math.pi * i / n), at[1] + rad * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return prism(name, pts, axis, a, b, mat, r, 2)


def apply_mods(ob):
    bpy.context.view_layer.update()
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dep))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)


def bevel(ob, r, seg=3, angle=30):
    m = ob.modifiers.new("b", "BEVEL")
    m.width, m.segments = r, seg
    m.limit_method, m.angle_limit = "ANGLE", math.radians(angle)
    m.miter_outer = "MITER_ARC"
    m.harden_normals = False
    apply_mods(ob)
    shade(ob)


def cut(ob, cutters, inner=None):
    """Boolean-subtract cutters (consumed). `inner` is the material of the cavity.
    Cutters must not touch each other: call once per cutter when they do."""
    if inner and inner.name not in ob.data.materials:
        ob.data.materials.append(inner)
    tool = join(cutters, "cutter") if len(cutters) > 1 else cutters[0]
    if not inner and ob.data.materials:  # a bare cutter would leave an empty slot
        tool.data.materials.clear()
        tool.data.materials.append(ob.data.materials[0])
    if inner:
        tool.data.materials.clear()
        for mat in ob.data.materials:  # INDEX transfer: same slots on both sides
            tool.data.materials.append(mat)
        slot = ob.data.materials.find(inner.name)
        for p in tool.data.polygons:
            p.material_index = slot
    m = ob.modifiers.new("c", "BOOLEAN")
    m.object, m.operation, m.solver = tool, "DIFFERENCE", "EXACT"
    apply_mods(ob)
    bpy.data.objects.remove(tool)
    shade(ob)


def part(ob, cutter, inner=None):
    """Saw `ob` in two with a closed cutter (consumed): (what is outside it, what is inside)."""
    other = ob.copy()
    other.data = ob.data.copy()
    bpy.context.collection.objects.link(other)
    tool = cutter.copy()
    tool.data = cutter.data.copy()
    bpy.context.collection.objects.link(tool)
    cut(ob, [cutter], inner)
    tool.data.materials.clear()
    for mat in other.data.materials:
        tool.data.materials.append(mat)
    m = other.modifiers.new("c", "BOOLEAN")
    m.object, m.operation, m.solver = tool, "INTERSECT", "EXACT"
    apply_mods(other)
    bpy.data.objects.remove(tool)
    shade(other)
    return ob, other


def halve(ob, axis, at, gap=0.4):
    """Saw `ob` at the plane axis=`at`, leaving `gap` between: (low side, high side)."""
    big = 4000.0

    def slab(lo, hi):
        size, mid = [big] * 3, [0, 0, -big / 2]
        i = "xyz".index(axis)
        size[i], mid[i] = hi - lo, lo if i == 2 else (lo + hi) / 2
        return box("s", size, mid, None, 0)

    low, high = part(ob, slab(at, at + big))
    if gap:
        cut(low, [slab(at - gap / 2, at + big)])
        cut(high, [slab(at - big, at + gap / 2)])
    return low, high


def join(obs, name):
    """Merge objects, keeping materials and all UV layers."""
    obs = [o for o in obs if o]
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = name
    return obs[0]


def move(ob, loc=(0, 0, 0), rot=(0, 0, 0), about=(0, 0, 0)):
    """Rotate (degrees, XYZ) about a point, then translate; bakes into the mesh."""
    m = Matrix.Translation(Vector(loc) + Vector(about))
    for ax, deg in zip("XYZ", rot, strict=True):
        if deg:
            m = m @ Matrix.Rotation(math.radians(deg), 4, ax)
    ob.data.transform(m @ Matrix.Translation(-Vector(about)))
    return ob


def tube(name, pts, rad, mat, n=8, per=6):
    """Cable: Catmull-Rom through pts, ring of n."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            path.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    path.append(p[-2])
    loops = []
    side = None
    for i, q in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector((0, 0, 1)))
            if side.length < 1e-3:
                side = Vector((1, 0, 0))
        side = (side - d * side.dot(d)).normalized()
        up = side.cross(d)
        loops.append(
            [
                q + side * rad * math.cos(2 * math.pi * k / n) + up * rad * math.sin(2 * math.pi * k / n)
                for k in range(n)
            ]
        )
    ob = loft(name, loops, mat)
    shade(ob, math.radians(60))  # few sides, still round
    return ob


def decal(name, w, h, centre, right, up, mat, rect):
    """Printed marking: a quad `rect`=(u0,v0,u1,v1) of the decal atlas."""
    c, r, u = Vector(centre), Vector(right).normalized(), Vector(up).normalized()
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    vs = [bm.verts.new(c + r * sx * w / 2 + u * sy * h / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs)
    u0, v0, u1, v1 = rect
    for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), strict=True):
        lp[lay].uv = uv
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def face(name, pts, normal, mat):
    """One flat polygon that looks along `normal`."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.normal_update()
    if f.normal.dot(Vector(normal)) < 0:
        f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def rrect_n(w, h, r, seg=4, n=8, cx=0.0, cy=0.0):
    """rrect with every straight side cut in n, for faces that are gently bowed."""
    p = rrect(w, h, r, seg, cx, cy)
    out = []
    for i, a in enumerate(p):
        b = p[(i + 1) % len(p)]
        out.append(a)
        if (i + 1) % (seg + 1) == 0:
            out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n)]
    return out


def hull(name, bottom, top, mat, r=0.0, seg=3):
    """Slab between two polygons of 3D points: walls and ends may all slope."""
    ob = loft(name, [[Vector(p) for p in bottom], [Vector(p) for p in top]], mat)
    if r > 0:
        bevel(ob, r, seg, 20)
    return ob


def pipe(name, pts, rad, y, mat, n=8, flat=1.0):
    """Mitred round bar along a 2D path (x, z) lying in the front plane at depth y."""
    loops = []
    for i, p in enumerate(pts):
        p = Vector(p)
        a = (p - Vector(pts[i - 1])).normalized() if i else None
        b = (Vector(pts[i + 1]) - p).normalized() if i + 1 < len(pts) else None
        a, b = a or b, b or a
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        m = (na + nb).normalized()
        m = m / max(m.dot(na), 0.3)
        ring = []
        for k in range(n):
            t = 2 * math.pi * k / n
            q = p + m * rad * math.cos(t)
            ring.append(Vector((q.x, y - rad * flat * math.sin(t), q.y)))
        loops.append(ring)
    return loft(name, loops, mat)


def wrap_decal(name, at, mat, rect, nu=1, nv=8):
    """Printed marking on a curved surface: at(u, v), u and v in -0.5..0.5, gives the point.
    v runs up the art when `at` moves up the surface; flip its sign otherwise."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    u0, v0, u1, v1 = rect
    grid = [[bm.verts.new(at(i / nu - 0.5, j / nv - 0.5)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.smooth = True
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)), strict=True):
                lp[lay].uv = (u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * b / nv)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def weigh(obs):
    """Face-area weighted normals: big flats stay flat, only the radii shade. All objects in
    one evaluation, as each one costs a pass over the whole scene."""
    for ob in obs:
        m = ob.modifiers.new("w", "WEIGHTED_NORMAL")
        m.keep_sharp, m.weight = True, 100
    bpy.context.view_layer.update()
    dep = bpy.context.evaluated_depsgraph_get()
    made = [bpy.data.meshes.new_from_object(ob.evaluated_get(dep)) for ob in obs]
    for ob, me in zip(obs, made, strict=True):
        ob.modifiers.clear()
        ob.data = me


def crt_glass(w, h, bulge, y, cz, raster, screen_mat, edge_mat, n=20, vert=1.0):
    """Curved tube face as [screen, border]. `vert` 0 is a Trinitron: flat top to bottom. `screen` holds exactly the picture (the
    raster), with 0..1 UVs; the border is the unlit glass every real tube shows."""
    rw, rh = raster
    xs = [-w / 2, *(-rw / 2 + rw * i / n for i in range(n + 1)), w / 2]
    zs = [-h / 2, *(-rh / 2 + rh * i / n for i in range(n + 1)), h / 2]

    def at(x, z):
        k = 1 - (4 * x * x + vert * 4 * z * z) / (w * w + vert * h * h)
        return (x, y - bulge * k, cz + z)

    out = []
    for name, mat, inner in (("screen", screen_mat, True), ("tube_edge", edge_mat, False)):
        bm = bmesh.new()
        lay = bm.loops.layers.uv.new("art")
        grid = [[bm.verts.new(at(x, z)) for x in xs] for z in zs]
        for j in range(n + 2):
            for i in range(n + 2):
                if (1 <= i <= n and 1 <= j <= n) != inner:
                    continue
                f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                f.smooth = True
                for lp in f.loops:
                    c = lp.vert.co
                    lp[lay].uv = (c.x / rw + 0.5, (c.z - cz) / rh + 0.5)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        me.materials.append(mat)
        out.append(ob)
    return out
