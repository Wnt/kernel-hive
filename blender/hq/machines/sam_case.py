"""SAM Coupé: the white top with its wedge, the front strip with the two disk drives, the black tray, feet and keys.
Millimetres; x = 0 the middle, y = 0 the front edge and 261.7 the rear, z = 0 the desk. Sizes: sam.sources.md."""

import math

import geo
from machines import sam_art as prints
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW, D, LOW, TOP, WALL = 219.0, 261.7, 7.7, 38.5, 2.5
STRIP_X, STRIP_Y, JOINT = 198.3, 18.2, 74.5  # the front strip and its two joints
EDGE, CREST, FOOT = (198.4, 18.4, 39.2), (196.8, 219.7, 78.3), (200.6, 228.1)  # the wedge: half width, y, z
SLOPE = math.degrees(math.atan2(CREST[2] - EDGE[2], CREST[1] - EDGE[1]))
S0, S1, KX = 75.7, 182.5, 179.0  # opening for the keys, up the slope
GROOVES = [-201.7 + i * 13.91 for i in range(30)]
BACK = 258.7  # rear face of the port panel


def on_slope(ob):
    """From a drawing on the flat (y = distance up the slope, z = height over it) onto the wedge."""
    return geo.move(ob, (0, EDGE[1], EDGE[2]), (SLOPE, 0, 0))


def slope_point(x, s, h=0.05):
    c, n = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    return (x, EDGE[1] + s * c - h * n, EDGE[2] + s * n + h * c)


UP = (0, math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE)))


def cutbox(x0, x1, y0, y1, z0, z1):
    return geo.box("t", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def deck(m):
    """Flat part of the top moulding: ledge at the rear and the two flanks; open below."""
    def lp(i, z, r=3.0):
        return geo.xy(geo.rrect(2 * (HW - i), D - 2 * i, max(r - i, 0.6), 4, 0, D / 2), z)

    ob = geo.loft("deck", [lp(0.5, LOW), lp(0, LOW + 0.5), *(lp(i, TOP - v) for i, v in reversed(geo.edge_arc(1.4, 4)))], m["case"])
    w = WALL
    geo.cut(ob, [cutbox(-HW + w, HW - w, STRIP_Y - 0.1, D - w, -5, TOP - w)], m["case"])
    geo.cut(ob, [cutbox(-STRIP_X, STRIP_X, -5, STRIP_Y + 0.2, -5, 60)], m["case"])
    geo.cut(ob, [cutbox(s * 209 - 7.5, s * 209 + 7.5, w, STRIP_Y + 5, -5, TOP - w) for s in (-1, 1)], m["case"])
    geo.cut(ob, [cutbox(-HW + w + 0.6, HW - w - 0.6, D - 12, D + 5, -5, 34.0)], m["case"])  # the port panel stands in here
    geo.cut(ob, [cutbox(-195.5, 195.5, STRIP_Y + 3, 225.0, TOP - 9, TOP + 9)], m["case"])  # into the wedge
    geo.cut(ob, [cutbox(x - 1.0, x + 1.0, 229.6, D + 3, TOP - 0.9, TOP + 3) for x in GROOVES], m["case"])
    geo.cut(ob, [q for i, x in enumerate(GROOVES) for q in ([cutbox(x - 0.8, x + 0.8, 230.0, 248.6, 30, TOP + 2)] if i not in (12, 13) else
                 [cutbox(x - 0.8, x + 0.8, 230.0, 237.6, 30, TOP + 2), cutbox(x - 0.8, x + 0.8, 240.4, 248.6, 30, TOP + 2)])], m["case"])  # fmt: skip
    return ob


def groove_lines(m):
    """For the far bake only: the grooves of the ledge as plain dark lines, the slot darker than the shallow rest."""
    p = [geo.box("line", (1.9, 18.6, 0.2), (x, 239.3, TOP + 0.05), m["void"], 0) for x in GROOVES]
    return p + [geo.box("line", (1.4, D - 249.6, 0.2), (x, (248.6 + D - 1.0) / 2, TOP + 0.05), m["psuslot"], 0) for x in GROOVES]


def wedge(m):
    def corners(x0, y0, z0, x1, y1, z1):
        return [(-x0, y0, z0), (x0, y0, z0), (x1, y1, z1), (-x1, y1, z1)]

    ob = geo.hull("wedge", corners(EDGE[0], EDGE[1], TOP - 2.4, FOOT[0], FOOT[1] + 0.4, TOP - 2.4), corners(*EDGE, *CREST), m["case"], 1.5, 3)
    w = WALL
    inner = geo.hull("t", corners(EDGE[0] - w, EDGE[1] + w, 20, FOOT[0] - w, FOOT[1] - w + 2, 20), corners(EDGE[0] - w, EDGE[1] + w, EDGE[2] + 0.5 - w - 0.2, CREST[0] - w, CREST[1] - w - 0.3, CREST[2] - 0.5 - w - 0.4), None)
    geo.cut(ob, [inner], m["case"])
    geo.cut(ob, [on_slope(cutbox(-KX - 0.9, KX + 0.9, S0 - 1.2, S1 + 0.9, -9, 9))], m["case"])
    return ob


def frame(m):
    """Raised lip round the keys, with the inside of the well."""
    def lp(i, front, z, r=0.8):
        a, b = S0 - front, S1 + i
        return geo.xy(geo.rrect(2 * (KX + i), b - a, r, 2, 0, (a + b) / 2), z)

    ob = geo.loft("frame", [lp(1.7, 2.9, -0.4), lp(1.7, 2.9, 0.1), lp(1.0, 1.4, 1.8), lp(0.8, 1.1, 2.0), lp(0.25, 0.3, 2.0), lp(0, 0, 1.75), lp(0, 0, -9), lp(0.85, 1.1, -9)], m["case"], closed=True)
    return on_slope(ob)


def middle(m):
    """Blank cover between the two drives."""
    ob = strip(m, "middle", -JOINT + 0.25, JOINT - 0.25)
    return ob


def strip(m, name, x0, x1):
    """One part of the front strip: front and top, hollow behind."""
    w, cx = x1 - x0, (x0 + x1) / 2

    def lp(i, y):
        a, b = LOW + 0.3 + i, TOP - i
        return geo.xz(geo.rrect(w - 2 * i, b - a, 0.8, 3, cx, (a + b) / 2), y)

    ob = geo.loft(name, [*(lp(i, v) for i, v in geo.edge_arc(1.3, 4)), lp(0, STRIP_Y - 0.25)], m["case"])
    geo.cut(ob, [cutbox(x0 + WALL, x1 - WALL, WALL, STRIP_Y + 5, -5, TOP - WALL)], m["case"])
    return ob


DW, DH = 2 * 61.75, TOP - LOW - 0.3


def drive(m):
    """Front of a 3.5 inch drive round its own origin: x from its left edge, z from its lower edge, y = 0 the face."""
    ob = geo.move(strip(m, "drive", 0, DW - 0.25), (0, 0, -LOW - 0.3))
    face = 3.2

    def funnel(x0, x1, z0, z1, dx0, dx1, dz0, dz1, depth):
        """Cutter whose sides slope: the opening in the face and, `depth` behind it, a smaller one."""
        front = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        rear = [(x0 + dx0, z0 + dz0), (x1 - dx1, z0 + dz0), (x1 - dx1, z1 - dz1), (x0 + dx0, z1 - dz1)]
        k = 0.4 / depth
        out = [(a + (a - c) * k, b + (b - d) * k) for (a, b), (c, d) in zip(front, rear, strict=True)]
        return geo.loft("t", [geo.xz(out, -0.4), geo.xz(rear, depth)], None)

    back = geo.box("fill_mech", (106, 5, 20), (61.5, 5.05, 4.0), m["void"], 0)
    geo.cut(ob, [funnel(11.0, 112.8, 11.0, 20.9, 3.6, 0.8, 5.0, 0.4, face)], m["case"])
    geo.cut(ob, [funnel(42.0, 81.0, 7.4, 22.6, 2.4, 2.4, 6.9, 1.0, face)], m["case"])
    geo.cut(back, [cutbox(13.5, 113, 0, 7.2, 9.6, 21.8)], m["void"])
    geo.cut(ob, [cutbox(85.3, 101.0, -2, 6, 4.5, 11.0)], m["case"])
    geo.cut(back, [cutbox(84.9, 101.4, 0, 7.0, 3.0, 9.55)], m["void"])
    geo.cut(ob, [cutbox(25.3, 31.9, -2, 0.35, 5.4, 8.9)], m["case"])
    p = [ob, back]
    p.append(geo.box("door", (98.6, 1.2, 5.9), (63.6, 4.2, 14.6), m["door"], 0.3, 1))
    p.append(geo.box("door", (36.0, 1.4, 5.2), (61.5, 3.6, 15.8), m["door"], 0.3, 1))
    p.append(geo.box("eject", (14.4, 5.6, 5.0), (93.1, 3.2, 5.3), m["door"], 0.6, 2))
    p.append(geo.box("lamp", (6.3, 1.2, 3.2), (28.6, 0.7, 5.55), m["lamp"], 0.2, 1))
    return p


def feet(m):
    """Four blue feet on the flanks: straight sides, a dome on top, hollow below with a cross rib."""
    p = []
    n = 12
    for side in (-1, 1):
        for y in (39.8, 213.2):
            def lp(k, z, side=side, y=y):
                a = [(math.sin(math.pi * i / n) * 15.4 * k, -math.cos(math.pi * i / n) * 14.0 * (0.35 + 0.65 * k if k < 1 else 1)) for i in range(n + 1)]
                return geo.xy([(side * (HW - 0.4 + u), y + v) for u, v in a], z)

            loops = [lp(0.97, 0), lp(1.0, 0.5), lp(1.0, 8.5)] + [lp(math.cos(t), 8.5 + 10.8 * math.sin(t)) for t in (0.33, 0.68, 1.02, 1.33)]
            ob = geo.loft("foot", loops, m["foot"])
            tools = []
            for s in (-1, 1):
                q = [(math.sin(t) * 12.9, s * math.cos(t) * 11.7) for t in (math.pi / 2 * i / 6 for i in range(7))]
                q = [(max(u, 1.6), v if abs(v) > 0.9 else s * 0.9) for u, v in q] + [(1.6, s * 0.9)]
                tools.append(geo.loft("t", [geo.xy([(side * (HW + u), y + v) for u, v in q], z) for z in (-1, 6)], None))
            geo.cut(ob, tools, m["foot"])
            p.append(ob)
            p.append(geo.box("rib", (1.4, 23, 5.6), (side * (HW + 6.4), y, 0.5), m["foot"], 0))
    return p


# --- black tray ------------------------------------------------------------------------

FLOOR = 6.7
VENTS = ((77.7, 195.3), (-195.3, -76.5))
SCREWS = ((210.2, 177), (-208.2, 177), (206, 10), (0.6, 11), (-204.6, 10.7), (-26.3, 233.7))
HOLES = ((206, 251), (-1.8, 224), (205.7, 189.6), (-205, 251), (-204, 189.7), (61, 116), (-60, 116))
DIMPLES = [(x, y) for x in (184.3, 87.2, -85.6, -183) for y in (108.6, 41.0)]


def tray(m, openings):
    """Folded steel: floor with a crease near the front, port panel up the rear. `openings` cut the panel."""
    out = [(2.4, FLOOR + 1.6), (18.6, FLOOR + 1.6), (20.6, FLOOR)]
    r = 1.6
    bend = [(BACK - r + r * math.sin(a), FLOOR + r - r * math.cos(a)) for a in (math.pi / 2 * i / 5 for i in range(6))]
    low = [*out, *bend, (BACK, 33.7)]
    r1 = r - 0.9
    bend1 = [(BACK - r + r1 * math.sin(a), FLOOR + r - r1 * math.cos(a)) for a in (math.pi / 2 * i / 5 for i in range(6))]
    high = [(2.4, FLOOR + 2.6), (18.9, FLOOR + 2.6), (20.9, FLOOR + 1.0), *bend1, (BACK - 1.0, 33.7)]
    ob = geo.prism("tray", low + high[::-1], "x", -213.6, 213.6, m["tray"])
    geo.cut(ob, openings, m["tray"])
    slots = [cutbox(a + (b - a) * i / 22 - 1.3, a + (b - a) * i / 22 + 1.3, 136, 177, 2, 9) for a, b in VENTS for i in range(23)]
    geo.cut(ob, slots, m["tray"])
    geo.cut(ob, [geo.cylinder("t", 13.0, 2, 12, "z", None, q, 14) for q in DIMPLES], m["tray"])
    geo.cut(ob, [geo.cylinder("t", 1.7, 2, 12, "z", None, q, 10) for q in HOLES], m["tray"])
    p = [ob]
    for x, y in DIMPLES:
        def c(rr, z, x=x, y=y):
            return geo.xy([(x + rr * math.cos(math.tau * i / 14), y + rr * math.sin(math.tau * i / 14)) for i in range(14)], z)

        rings = [c(13.1, FLOOR), c(12.2, FLOOR + 0.35), c(8.2, FLOOR + 3.0), c(7.0, FLOOR + 3.3), c(0.05, FLOOR + 3.3), c(0.05, FLOOR + 4.2), c(13.1, FLOOR + 1.0)]
        p.append(geo.loft("dimple", rings, m["tray"], closed=True))
        if y > 60:
            p += screw(m, x, y, FLOOR + 3.3)
    for x, y in SCREWS:
        p += screw(m, x, y, FLOOR + (1.6 if y < 19 else 0))
    for x, y in HOLES:
        p.append(geo.cylinder("fill_hole", 1.9, FLOOR + 0.9, FLOOR + 1.2, "z", m["void"], (x, y), 6))
    for a, b in VENTS:
        p.append(geo.box("fill_dark", (b - a + 6, 45, 0.4), ((a + b) / 2, 156.5, FLOOR + 1.1), m["void"], 0))
    return p


def screw(m, x, y, z):
    p = [geo.loft("screw", [geo.xy([(x + q * math.cos(math.tau * i / 8), y + q * math.sin(math.tau * i / 8)) for i in range(8)], z + d) for q, d in ((3.0, 0.1), (3.0, -0.8), (1.6, -1.6))], m["screw"])]
    for u, v in ((2.6, 0.6), (0.6, 2.6)):
        p.append(geo.decal("cross", u, v, (x, y, z - 1.64), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))
    return p


# --- keys --------------------------------------------------------------------------------

KEY_Z, KEY_H = -4.6, 12.0


def cap(bm, lay, x0, x1, row, sculpt, rects, dish):
    """One cap, its top hollowed from side to side out to the very edges, as the photos from behind show.
    Returns the normals of its vertices, by formula: one rounded edge all round. `rects` = legend, skirt."""
    n, r = 3, 1.7  # columns between the corners; radius of the corners
    w, d = x1 - x0, prints.ROW_H
    cx, cy = (x0 + x1) / 2 + SHIFT[0], prints.ROW_TOP - (row + 0.5) * d + SHIFT[1]
    tw, th = w - prints.TOP_LESS[0], d - prints.TOP_LESS[1]
    dz, tilt = sculpt
    slope = math.tan(math.radians(tilt))

    nor = {}

    def ring(a, b, rad, z, top, lift, sx=0.0, sy=0.0):
        """Half sizes a, b; the front edge from left to right, then the rear edge back: columns share their x."""
        t = [math.pi / 2 * i / 2 for i in range(3)]
        cols = [(-a + rad - rad * math.cos(q), b - rad + rad * math.sin(q)) for q in t]
        cols += [((a - rad) * (2 * (i + 1) / (n + 1) - 1), b) for i in range(n)]
        cols += [(-x, y) for x, y in cols[2::-1]]
        away = [(-math.cos(q), math.sin(q)) for q in t] + [(0.0, 1.0)] * n + [(math.cos(q), math.sin(q)) for q in t[::-1]]
        out = []
        for (x, y), (u, v) in zip([(x, -y) for x, y in cols] + cols[::-1], [(u, -v) for u, v in away] + away[::-1], strict=True):
            hollow = dish * max(0.0, 1 - (2 * x / tw) ** 2) - y * slope if top else 0.0
            out.append(bm.verts.new((cx + x - sx, cy + y - sy, z - hollow)))
            up = Vector((-8 * dish * x / tw**2, -slope, 1)).normalized()
            nor[out[-1]] = (Vector((u, v, 0)) * (1 - lift) + up * lift).normalized()
        return out

    zt = KEY_H + dz
    a, b = tw / 2, th / 2
    rings = [ring(w / 2 - 0.35, d / 2 - 0.35, 0.9, 0.0, False, 0.2, *SHIFT),
             ring(a + 0.45, b + 0.45, r + 0.35, zt - 0.9, True, 0.24), ring(a + 0.1, b + 0.1, r, zt - 0.2, True, 0.6), ring(a - 0.45, b - 0.45, r - 0.2, zt, True, 1.0)]  # fmt: skip
    m = len(rings[0])
    faces = [(bm.faces.new((p[j], p[(j + 1) % m], q[(j + 1) % m], q[j])), i > 0) for i, (p, q) in enumerate(zip(rings, rings[1:], strict=False)) for j in range(m)]
    last = rings[-1]
    faces += [(bm.faces.new((last[i], last[i + 1], last[m - 2 - i], last[m - 1 - i])), True) for i in range(m // 2 - 1)]
    u0, v0, u1, v1 = rects[0]
    a0, b0, a1, b1 = rects[1]
    foot = set(rings[0])
    for f, legend in faces:
        f.smooth = True
        f.material_index = 0 if legend else 1
        for lp in f.loops:
            p = lp.vert.co
            s, t = (min(max(q, 0.0), 1.0) for q in ((p.x - cx) / tw + 0.5, (p.y - cy) / th + 0.5))
            lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t) if legend else ((a0 + a1) / 2, b0 + (b1 - b0) * (0.02 if lp.vert in foot else 0.98))
    return nor


SHIFT = (-0.3, 0.5)  # the tops stand a little to the left and to the rear of the feet


def caps(m, arts):
    """All keys as one object, drawn flat, then laid on the slope."""
    sculpt = {0: (0.9, 5), 1: (0.4, 3), 2: (0.1, 0), 3: (0.1, -3), 4: (0.5, -6)}
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    nor = {}
    for (r, x0, x1, tone, *_), rect in zip(prints.keys(), arts["keys"], strict=True):
        nor.update(cap(bm, lay, x0, x1, r, sculpt[r], (rect, arts["skirt"][tone]), 1.1 if x1 - x0 < 150 else 0.0))
    bm.verts.index_update()
    nor = {v.index: q for v, q in nor.items()}
    me = bpy.data.meshes.new("caps")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    me.materials.append(m["skirt"])
    geo.shade(ob, math.radians(180))
    corner = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        for li in p.loop_indices:
            corner[li] = nor[me.loops[li].vertex_index]
    me.normals_split_custom_set(corner)
    ob = geo.join([ob, return_cap(m, arts)], "caps")
    geo.move(ob, (0, 0, KEY_Z))
    return on_slope(ob)


def return_cap(m, arts):
    """The L-shaped RETURN."""
    x0, xu, x1 = prints.RETURN
    s1 = prints.ROW_TOP - prints.ROW_H
    sm, s0 = s1 - prints.ROW_H, s1 - 2 * prints.ROW_H

    def ring(i, z, r=1.4, dy=0.0):
        """Outline of the L, `i` inside its pitch, with round corners; counter-clockwise from the lower left."""
        v = [(x0 + i, s0 + i), (x1 - i, s0 + i), (x1 - i, s1 - i), (xu + i, s1 - i), (xu + i, sm - i), (x0 + i, sm - i)]
        out = []
        for k, b in enumerate(v):
            a, c = Vector(v[k - 1]), Vector(v[(k + 1) % 6])
            b = Vector(b)
            p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
            out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in (0, 0.25, 0.5, 0.75, 1)]
        return [Vector((p.x, p.y + dy, z)) for p in out]

    h = KEY_H + 0.2
    loops = [ring(0.35, 0, 0.9), ring(2.45, h - 0.9, 1.9, 0.5), ring(2.8, h - 0.2, 1.7, 0.5), ring(3.35, h, 1.5, 0.5)]
    ob = geo.loft("ret", loops, m["key"], False, True)
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["return"]
    a0, b0, a1, b1 = arts["skirt"]["b"]
    tone = arts["tone"]["b"][:2]
    ob.data.materials.append(m["skirt"])
    ax, ay = x0 + prints.TOP_LESS[0] / 2, s0 + prints.TOP_LESS[1] / 2 + 0.5
    w, d = x1 - x0 - prints.TOP_LESS[0], 2 * prints.ROW_H - prints.TOP_LESS[1]
    for f in ob.data.polygons:
        low = min(ob.data.vertices[v].co.z for v in f.vertices) < 1
        f.material_index = int(low)
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if low:
                lay[li].uv = ((a0 + a1) / 2, b0 + (b1 - b0) * (0.02 if c.z < 1 else 0.98))
            else:
                lay[li].uv = (u0 + (u1 - u0) * (c.x - ax) / w, v0 + (v1 - v0) * (c.y - ay) / d) if len(f.vertices) > 4 else tone
    geo.shade(ob, math.radians(50))
    me = ob.data
    nor = [Vector(c.vector) for c in me.corner_normals]
    flat = next(f for f in me.polygons if len(f.vertices) > 4)  # its top is flat out to the edge
    rim, up = set(flat.vertices), flat.normal.copy()
    for lp in me.loops:
        if lp.vertex_index in rim:
            nor[lp.index] = up
    me.normals_split_custom_set(nor)
    return ob


def bed(m):
    """Black plate the keys stand on."""
    return on_slope(geo.box("bed", (2 * KX - 0.8, S1 - S0 - 0.8, 1.4), (0, (S0 + S1) / 2, -7.4), m["soft"], 0))


def marks(m, arts):
    right = (1, 0, 0)
    h = arts["h"]
    p = [mark(m, arts, "sam", h["sam"], slope_point(-181.3 + 39.2, 10.4 - 1.19 + h["sam"] / 2), right, UP)]
    p.append(mark(m, arts, "mgt", h["mgt"], slope_point(160.1, 190.6 - 0.58 + h["mgt"] / 2), right, UP))
    p.append(mark(m, arts, "name", h["name"], slope_point(160.1 + 39.5 * ((prints.NAME_AT[0] + prints.NAME_W / 2) / 541 - 0.5), 190.6 - 39.5 * 15 / 541 - h["name"] / 2), right, UP))
    return p
