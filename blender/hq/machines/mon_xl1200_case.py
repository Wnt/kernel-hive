"""Mouldings of the Symbolics console display PE36-PCONS: the head with the picture tube, the L-shaped body whose foot carries it, and
the flap over the sockets in the foot's front. Sizes from cameras solved for four photos of one unit: mon_xl1200.sources.md.

Own frame: x from the middle, y from the front of the foot to the rear, z from the lower edge of the body, millimetres."""

import math

import geo

from machines import symbolics3600_marks as marks

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

B = 245.7  # half width of the body
FOOT, TOP = 40.2, 463.8  # upper side of the foot, of the body
SEAM_F, BOX, SIDE, SEAM = (
    13.2,
    152.8,
    271.3,
    279.8,
)  # y: rear of the flap, front of the upright part, end of its sides, joint to the back
IN = SIDE - SEAM  # the rear edge is cut off at 45 degrees
HALF, Z0, Z1 = 244.7, 72.4, 459.5  # head
BULGE = 32.0  # the front bows forward by this much in the middle
STEP = (220.0, 97.5, 434.5)  # half width, lower and upper edge of the step in the front
MOUTH = (184.5, 107.6, 424.7)
OPEN = (181.0, 119.6, 412.2)
CZ = 265.9
RADIUS, APEX = 1100.0, -22.5
GLASS = (372.0, 303.0)
DOT = 0.3438  # the picture's square dots; 1024 x 846 of them fill the opening
RASTER = (1024 * DOT, 846 * DOT)
HEAD_SEAM, HEAD_SIDE, HEAD_END = 13.0, 118.7, 155.0
HOLE = (206.0, 103.0, 428.0)  # the opening in the front of the upright part: half width, lower and upper edge
PIVOT = (38.0, 32.6)  # y, z of the flap's hinge
FRONT = [
    (-242, 15),
    (-212.6, 15),
    (-181.4, 41),
    (-155.2, 14),
    (-138.2, 25),
    (-116, 8),
    (119, 8),
    (141.2, 25),
    (158.2, 14),
    (184.4, 41),
    (215.6, 15),
    (242, 15),
]
JACKS = {"l": ((-181.4, 41), (-155.2, 14)), "r": ((158.2, 14), (184.4, 41))}
JACK_Z = 23.6
PHONES = (129.4, 23.5)  # along the slope right of the flat middle; its height
ARMS = (-101.5, 102.5)


def bow(x):
    return -BULGE * (1 - (x / HALF) ** 2)


def tube_at(x, z):
    return geo.tube_y(x, z, CZ, APEX, RADIUS)


def surface(name, polys, mat, thick=0.0, r=0.0, seg=2, inner=None):
    """Moulding from the polygons of its outside, listed as corner points; `thick` gives it a wall, inwards, `r` rounds its edges.
    `inner` is the bare plastic inside, for the version that opens."""
    bm = bmesh.new()
    seen = {}

    def v(p):
        k = tuple(round(c, 3) for c in p)
        if k not in seen:
            seen[k] = bm.verts.new(k)
        return seen[k]

    for p in polys:
        bm.faces.new([v(q) for q in p])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    if r:
        geo.bevel(ob, r, seg, 25)
    if thick:
        s = ob.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset, s.use_even_offset = thick, -1, True
        if inner:
            me.materials.append(inner)
            s.material_offset = 1
        geo.apply_mods(ob)
    geo.shade(ob, math.radians(32))
    return ob


def outward(ob, inside):
    """Turn an open surface so that its faces look away from the point `inside`."""
    p = ob.data.polygons[0]
    if (Vector(p.center) - Vector(inside)).dot(p.normal) < 0:
        ob.data.flip_normals()
    return ob


def closed_out(ob):
    """All normals of a closed mesh outwards, as the cuts need them."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def rect(w0, w1, z0, z1, r, depth, n=12, seg=5):
    """Rounded rectangle from w0 to w1 and z0 to z1, its long sides cut in n, at the depth depth(x, z)."""
    pts = geo.rrect_n(w1 - w0, z1 - z0, r, seg, n, (w0 + w1) / 2, (z0 + z1) / 2)
    return [Vector((x, depth(x, z), z)) for x, z in pts]


def bezel(m):
    h = HALF

    def ring(q, r, depth):
        return rect(-h + q, h - q, Z0 + q, Z1 - q, r, depth)

    s, sz0, sz1 = STEP
    a, az0, az1 = MOUTH
    o, oz0, oz1 = OPEN
    loops = [
        ring(3.0, 1, lambda x, z: HEAD_SEAM - 0.4),
        ring(0.6, 1.4, lambda x, z: HEAD_SEAM - 0.4),
        ring(0, 1.8, lambda x, z: HEAD_SEAM - 1.2),
        ring(0, 1.8, lambda x, z: bow(x) + 1.8),
        ring(0.5, 1.5, lambda x, z: bow(x) + 0.5),
        ring(1.8, 1, lambda x, z: bow(x)),
        rect(-s - 0.3, s + 0.3, sz0 - 0.3, sz1 + 0.3, 0.9, lambda x, z: bow(x)),
        rect(-s, s, sz0, sz1, 0.6, lambda x, z: bow(x) + 1.8),
        rect(-a - 1.0, a + 1.0, az0 - 1.0, az1 + 1.0, 2.0, lambda x, z: bow(x) + 2.2),
        rect(-a, a, az0, az1, 1.4, lambda x, z: bow(x) + 3.4),
        rect(-o - 0.4, o + 0.4, oz0 - 0.4, oz1 + 0.4, 1.9, lambda x, z: tube_at(x, z) - 1.2),
        rect(-o, o, oz0, oz1, 1.6, lambda x, z: tube_at(x, z) - 0.6),
        rect(-o, o, oz0, oz1, 1.6, lambda x, z: tube_at(x, z) + 5),
    ]
    ob = geo.loft("bezel", loops, m["paint"], False, False)
    return geo.shade(ob, math.radians(26)) or ob


def slope(u, v):
    """Point on the lower slope between the step and the glass: u along x, v 0..1 upwards."""
    z0, z1 = MOUTH[1], OPEN[1] - 0.4
    z = z0 + (z1 - z0) * v
    y0, y1 = bow(u) + 3.4, tube_at(u, z1) - 1.2
    return Vector((u, y0 + (y1 - y0) * v, z))


WORD_RING = ((0.0, 13.5), (0.95, 13.5), (1.15, 10.5))
BACK_RING = ((0.0, 34.0), (0.3, 33.0))


def stroke(pts, at, off, grow):
    """Outline of one stroke `grow` to either side of its path, its ends drawn out as far."""
    n = len(pts)
    left, right = [], []
    extra = max(0.0, grow - 13.5)
    for j, p in enumerate(pts):
        d = (pts[min(j + 1, n - 1)] - pts[max(j - 1, 0)]).normalized()
        if pts[0] != pts[-1]:
            p = p - d * extra if j == 0 else p + d * extra if j == n - 1 else p
        w = Vector((-d.y, d.x)) * grow
        left.append(p + w)
        right.append(p - w)
    return [at(q.x, q.y, off) for q in [*left, *reversed(right)]]


def word(m, wide=58.0, x0=4.0):
    """The raised word below the picture: its strokes as bars on a thin clear backing."""
    k = wide / 1840.0
    up = (slope(x0, 1) - slope(x0, 0)).normalized()
    ln = (slope(x0, 1) - slope(x0, 0)).length
    out = up.cross(Vector((1, 0, 0)))
    if out.y > 0:
        out = -out
    mid = 78.0

    def at(x, z, off):
        u = x0 + (x + marks.LEAN * z - 995) * k
        return slope(u, 0.5 + (z - mid) * k / ln) + out * off

    parts = []
    for i, path in enumerate(marks.WORD):
        pts = [Vector(p) for p in path]
        pts = [p for j, p in enumerate(pts) if j == 0 or (p - pts[j - 1]).length > 1]
        for name, mat, rows in ((f"word{i}", "letter", WORD_RING), (f"word_back{i}", "badge", BACK_RING)):
            parts.append(geo.loft(name, [stroke(pts, at, off, grow) for off, grow in rows], m[mat], False, True))
    return parts


def head_shell(m):
    """The painted cover behind the seam, its cut-off rear edges and the trunk that runs into the upright part."""
    p, h = m["paint"], HALF
    c = HEAD_END - HEAD_SIDE

    def ring(q, r, y, low=None):
        return geo.xz(geo.rrect(2 * h - 2 * q, Z1 - Z0 - 2 * q, max(r, 0.5), 3, 0, (Z0 + Z1) / 2), y)

    loops = [
        ring(3.0, 1, HEAD_SEAM + 1.0),
        ring(0.5, 1.4, HEAD_SEAM + 1.0),
        ring(0, 1.8, HEAD_SEAM + 1.6),
        ring(0, 1.8, HEAD_SIDE - 0.6),
        ring(0.5, 1.6, HEAD_SIDE + 0.5),
        ring(c, 1, HEAD_END),
    ]
    trunk = (199.0, 116.0, 418.0)
    for y, dz in ((HEAD_END + 0.4, 0.0), (199.0, 16.0)):
        loops.append(
            geo.xz(geo.rrect(2 * trunk[0], trunk[2] - trunk[1] - 2 * dz, 6, 3, 0, (trunk[1] + trunk[2]) / 2), y)
        )
    ob = geo.loft("head", loops, p, False, False)
    out = [ob]
    cutters = []
    for s in (-1, 1):
        for y, z in ((130.4, 436.6), (130.0, 97.4)):
            x = h - (y - HEAD_SIDE)
            c0 = geo.cylinder("c", 4.4, -7, 14, "x", None, (0, 0), 14)
            cutters.append((geo.move(c0, (s * x, y, z), (0, 0, s * 45)), s, x, y, z))
    wall = ob.modifiers.new("s", "SOLIDIFY")
    wall.thickness, wall.offset = 3.0, -1
    if m.get("shell"):
        ob.data.materials.append(m["shell"])
        wall.material_offset = 1
    geo.apply_mods(ob)
    geo.cut(ob, [q[0] for q in cutters], p)
    geo.shade(ob, math.radians(26))
    for s in (-1, 1):  # latch on the cut-off edge, seen on the right side only
        for y, z in ((130.4, 436.6), (130.0, 97.4)):
            x = h - (y - HEAD_SIDE)
            well = geo.cylinder("head_screw", 4.5, -4.6, -4.0, "x", m["paint"], (0, 0), 14)
            screw = geo.cylinder("head_screw", 3.4, -4.0, -2.6, "x", m["steel"], (0, 0), 12, 0.4)
            slot = geo.box("head_slot", (0.2, 5.6, 0.9), (-2.56, 0, -0.45), m["void"], 0)
            for q in (well, screw, slot):
                if s < 0:
                    geo.move(q, (0, 0, 0), (0, 0, 180))
                out.append(geo.move(q, (s * x, y, z), (0, 0, s * 45)))
        bar = geo.box("latch", (13.4, 4.4, 68.6), (0, 0, -34.3), p, 1.0, 2)
        x = h - (128.8 - HEAD_SIDE)
        out.append(geo.move(bar, (s * x, 128.8, 322.4), (0, 0, -s * 45)))
    return out


def head_seam(m):
    q = 3.0
    pts = geo.rrect(2 * HALF - 2 * q, Z1 - Z0 - 2 * q, 3, 3, 0, (Z0 + Z1) / 2)
    return geo.loft("head_seam", [geo.xz(pts, HEAD_SEAM - 1.6), geo.xz(pts, HEAD_SEAM + 2.4)], m["seam"], False, False)


def body(m):
    """The fixed shell: foot, upright part with the opening for the head, and the cut-off rear edge."""
    b, c, s = B, B + IN, SEAM
    t = TOP + IN
    hx, h0, h1 = HOLE
    f, z = SEAM_F, FOOT
    polys = []
    for q in (-1, 1):
        polys.append(
            [(q * b, f, 0), (q * b, f, z), (q * b, BOX, z), (q * b, BOX, TOP), (q * b, SIDE, TOP), (q * b, SIDE, 0)]
        )
        polys.append([(q * b, SIDE, 0), (q * b, SIDE, TOP), (q * c, s, t), (q * c, s, 0)])
    polys.append([(-b, BOX, TOP), (b, BOX, TOP), (b, SIDE, TOP), (-b, SIDE, TOP)])
    polys.append([(-b, SIDE, TOP), (b, SIDE, TOP), (c, s, t), (-c, s, t)])
    polys.append(
        [
            (-b, f, z),
            (-221, f, z),
            (-208.0, 25.0, z),
            (208.0, 25.0, z),
            (221, f, z),
            (b, f, z),
            (b, BOX, z),
            (-b, BOX, z),
        ]
    )
    polys.append([(-b, f, 0), (b, f, 0), (b, SIDE, 0), (c, s, 0), (-c, s, 0), (-b, SIDE, 0)])
    o = [(-b, z), (b, z), (b, TOP), (-b, TOP)]
    i = [(-hx, h0), (hx, h0), (hx, h1), (-hx, h1)]
    for k in range(4):
        n = (k + 1) % 4
        polys.append([(x, BOX, q) for x, q in (o[k], o[n], i[n], i[k])])
    ob = surface("body", polys, m["paint"], 3.4, 1.4, 2)
    ob.data.materials.append(m["bay"])
    px, pitch = 38.35, 8.2
    slots = []
    for i in range(12):
        for j in range(14):
            slots.append(geo.box("c", (32.6, 4.7, 12), ((i - 5.5) * px, 32.5 + j * pitch, FOOT - 7), None, 0))
    geo.cut(ob, slots, m["paint"])
    # one long slit each for the arms of the flap, which swing up through the top
    geo.cut(ob, [geo.box("c", (6.4, 20.7, 11), (x, 33.65, FOOT - 6.3), None, 0) for x in ARMS], m["paint"])
    geo.shade(ob, math.radians(32))
    dark = [geo.box("flap_seam", (1.0, 3.0, 38.4), (q * (b - 1.6), SEAM_F - 0.6, 0.4), m["seam"], 0) for q in (-1, 1)]
    ring = [(-c + 0.3, 0.4), (c - 0.3, 0.4), (c - 0.3, t - 0.3), (-c + 0.3, t - 0.3)]
    dark.append(
        geo.loft(
            "back_seam",
            [geo.xz(ring, s - 2.4), geo.xz([(x * 0.985, z if z < 1 else z - 3.6) for x, z in ring], s - 0.4)],
            m["seam"],
            False,
            False,
        )
    )
    return [ob, *dark, geo.box("fill_sight", (460, 128, 1.0), (0, 87, 8.0), m["black"], 0)]


def outside(a, b):
    """Unit normal to the front of the facet from a to b, and its middle."""
    d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
    n = Vector((d.y, -d.x, 0))
    return d, n if n.y < 0 else -n, Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, JACK_Z))


def foot_front(m, arts):
    """The folded front of the foot behind the flap, with two pairs of modular sockets and one for headphones."""
    lo, hi = 0.2, 36.2
    wall = geo.prism("foot_front", [*FRONT, *((x, y + 2.4) for x, y in reversed(FRONT))], "z", lo, hi - 1.8, m["paint"])
    lid = geo.prism(
        "foot_front", [*FRONT, *((x, max(y + 1.5, 27.0)) for x, y in reversed(FRONT))], "z", hi - 1.8, hi, m["paint"]
    )
    for ob in (wall, lid):
        closed_out(ob)
    slots = lambda: [geo.box("c", (7.4, 40, 14), (x, 10, 27.5), None, 0) for x in ARMS]  # noqa: E731
    cutters = slots()
    for a, b in JACKS.values():  # openings behind the sockets
        _, n, mid = outside(a, b)
        c = geo.box("c", (26.4, 12, 14.6), (0, 0, -7.3), None, 0)
        c.data.transform(Matrix.Translation(mid) @ Vector((0, -1, 0)).rotation_difference(n).to_matrix().to_4x4())
        cutters.append(c)
    geo.cut(wall, cutters, m["paint"])
    geo.cut(lid, slots(), m["paint"])
    x, z = PHONES
    a, b = (119, 8), (141.2, 25)
    d, n, _ = outside(a, b)
    y = a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
    turn = Vector((0, -1, 0)).rotation_difference(n).to_matrix().to_4x4()
    out = [wall, lid]
    for r0, r1, y0, y1, mat, cap in (
        (5.6, 5.2, 0.2, -0.7, "paint", True),
        (3.6, 3.4, -0.6, -1.6, "steel", True),
        (2.0, 2.0, -1.62, -1.7, "void", True),
    ):
        c = geo.loft(
            "phones",
            [geo.xz(geo.rrect(2 * r0, 2 * r0, r0, 4), y0), geo.xz(geo.rrect(2 * r1, 2 * r1, r1, 4), y1)],
            m[mat],
            False,
            cap,
        )
        c.data.transform(Matrix.Translation((x, y, z)) @ turn)
        out.append(c)
    for a, b in JACKS.values():
        d, n, mid = outside(a, b)
        if d.x < 0:
            d = -d
        block = geo.box("jack", (27.6, 3.0, 16.0), (0, 0, -8.0), m["jack"], 0.4, 1)
        block.data.transform(
            Matrix.Translation(mid + n * -0.7) @ Vector((0, -1, 0)).rotation_difference(n).to_matrix().to_4x4()
        )
        out.append(block)
        rect, _ = arts["jacks"]
        out.append(geo.decal("jack_face", 26.8, 15.4, mid + n * 0.88, d, (0, 0, 1), m["print"], rect))
    return out


def flap(m):
    """Cover over the sockets: front, two ends and a strip on top whose rear edge steps back between the ends; two arms carry it."""
    p, b, z = m["paint"], B, FOOT
    y = SEAM_F - 0.9
    top = [(-b, y), (-b, 0), (b, 0), (b, y), (221, y), (208.8, 22.8), (-208.8, 22.8), (-221, y)]
    front = [(-b, 0, 1.2), (b, 0, 1.2), (b, 0, z), (-b, 0, z)]
    polys = [[(x, q, z) for x, q in top], front]
    polys += [[(s * b, 0, 1.2), (s * b, 0, z), (s * b, y, z), (s * b, y, 1.2)] for s in (-1, 1)]
    out = [surface("flap", polys, p, 2.4, 1.0, 2)]
    for x in ARMS:
        arm = [(16, 37.6), (22.8, 37.6), (40, 35), (41, 30.6), (36, 30.6), (33.5, 33.6), (22, 34.4), (16, 34.4)]
        out.append(geo.prism("arm", arm, "x", x - 1.8, x + 1.8, p, 0.3, 1))
    return out


__all__ = ["bezel", "body", "flap", "foot_front", "head_seam", "head_shell", "word"]
