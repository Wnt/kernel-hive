"""What sits in the sloping deck of the PET 2001: chiclet keyboard and cassette unit.
Both are built flat (x, y = -distance down the slope, z = height over the deck) and laid on the deck."""

import math

import commodore
import geo

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

PITCH = 13.9
MAIN, PAD = (-36.5, 120.0, 62.5, 136.3), (135.5, 194.5, 62.8, 136.3)  # frames: x0, x1, v0, v1
CASS = (-187.0, -57.0, 19.0, 167.3)
CX = -122.0


def frame(m, f, cols):
    """Black moulded surround that clamps the keys."""
    x0, x1, v0, v1 = f
    w, h, cx, cy = x1 - x0, v1 - v0, (x0 + x1) / 2, -(v0 + v1) / 2
    iw, ih = cols * PITCH + 0.5, 5 * PITCH + 0.5

    def lp(a, b, r, z):
        return geo.xy(geo.rrect(a, b, r, 2, cx, cy), z)

    ob = geo.loft("keyframe", [lp(w, h, 1.0, -1.0), lp(w, h, 1.0, 1.9), lp(w - .7, h - .7, 0.8, 2.3), lp(iw + .5, ih + .5, 0.6, 2.3),
                               lp(iw, ih, 0.5, 1.9), lp(iw, ih, 0.5, -1.0)], m["black"], False, False)  # fmt: skip
    return [ob, geo.box("keyfloor", (iw + 1, ih + 1, 1), (cx, cy, -2.0), m["void"], 0)]


def caps(m, arts):
    """All 73 caps in one mesh: square foot, ledge, raised top with a recessed printed plate."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for col, row, kw, kh, (u0, v0, u1, v1) in arts["keys"]:
        f, cols, c = (PAD, 4, col - 20) if col >= 20 else (MAIN, 11, col)
        px = (f[0] + f[1]) / 2 + (c - cols / 2 + kw / 2) * PITCH
        py = -((f[2] + f[3]) / 2 + (row - 2.5 + kh / 2) * PITCH)
        ew, eh = (kw - 1) * PITCH, (kh - 1) * PITCH
        prof = [(13.35, 0.7, -0.5), (13.35, 0.7, 1.7), (12.9, 0.7, 2.0), (11.6, 1.5, 2.5), (11.0, 1.7, 5.2), (10.4, 1.7, 5.75),
                (9.75, 1.6, 5.75), (9.35, 1.5, 5.3)]  # fmt: skip
        rings = [[bm.verts.new((*p, z)) for p in geo.rrect(s + ew, s + eh, r, 2, px, py)] for s, r, z in prof]
        n = len(rings[0])
        faces = []
        for a, b in zip(rings, rings[1:], strict=False):
            faces += [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for j in range(n)]
        for q in faces:
            q.smooth = True
            for lp in q.loops:
                lp[lay].uv = arts["cream"]
        top = bm.faces.new(rings[-1])
        w, h = 9.35 + ew, 9.35 + eh
        for lp in top.loops:
            a, b = (lp.vert.co.x - px) / w + 0.5, (lp.vert.co.y - py) / h + 0.5
            lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
    bm.normal_update()
    me = bpy.data.meshes.new("caps")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(40))
    return ob


def keyboard(m, arts):
    return [*frame(m, MAIN, 11), *frame(m, PAD, 4), caps(m, arts),
            geo.box("keypcb", (228, 76, 1.6), (79, -99.4, -13), m["pcbin"], 0),
            geo.box("keyback", (226, 74, 8), (79, -99.4, -11.3), m["black"], 0)]  # fmt: skip


def rise(v):
    """Height of the cassette unit's rear slope over the deck."""
    return 1.2 + (v - 19.0) * 12.9 / 87.0


def cassette(m, arts):
    """Built round its own centre line (x = 0) and moved to CX at the end."""
    v0, v1 = CASS[2] + 0.3, CASS[3] - 0.3
    sect = [(v0, 1.2, 0.8), (108, rise(108), 2.6), (110.2, 14.6, 2.7), (113.5, 14.0, 2.7), (157, 7.2, 2.2), (v1, 5.6, 1.8)]
    loops = []
    for v, h, d in sect:
        loops.append([Vector(p) for p in ((-64.7, -v, -6.0), (64.7, -v, -6.0), (64.7, -v, 0.2), (64.7 - d, -v, h), (-64.7 + d, -v, h), (-64.7, -v, 0.2))])
    body = geo.loft("cassbody", loops, m["black"])
    geo.bevel(body, 0.9, 2, 25)
    # raised key bank: solid shoulders left and right of the keys run to the front edge at full height
    pts = [(-114.5, 1), (-114.5, 12.9), (-116, 13.9), (-164.6, 12.6), (-165.6, 11.6), (-165.6, 1)]
    bank = geo.prism("bank", pts, "x", -60.6, 62.0, m["black"], 0.8, 2)
    for ob in (body, bank):
        geo.cut(ob, [geo.box("c", (95.6, 50, 20), (-7.6, -147.6, 1.6), None, 0)], m["dark"])
    o = [body, bank]
    for i in range(5):
        x = -55.0 + 18.8 * (i + 0.5) + 0.2
        pts = [(-123.6, 3), (-123.6, 13.6), (-125.0, 14.4), (-154.6, 16.4), (-156.4, 15.0), (-157.2, 5.2), (-153, 3)]
        k = geo.prism("casskey", pts, "x", x - 9.1, x + 9.1, m["key_black"], 0.55, 2)
        o.append(k)
        for a in range(4):
            for b in range(4):
                v = 141.6 + b * 3.05
                h = 14.4 + (v - 125.0) * 2.0 / 29.6
                dx = x + (a - 1.5) * 3.1 - 0.6
                ring = lambda r, z, dx=dx, v=v: [Vector((dx + r * math.cos(t), -v + r * math.sin(t), z)) for t in [math.pi / 3 * q for q in range(6)]]  # noqa: E731
                o.append(geo.loft("dot", [ring(1.05, h - 0.1), ring(0.75, h + 0.5), ring(0.3, h + 0.7)], m["key_black"], False))
    o.append(geo.box("cassbar", (95.4, 5.4, 3.6), (-7.6, -164.0, 1.2), m["black"], 0.6, 1))
    # lid: printed plate on the slope with the window sunk through it
    s = math.atan2(12.9, 87.0)
    up, nor = Vector((0, math.cos(s), -math.sin(s))), Vector((0, math.sin(s), math.cos(s)))

    def on(v, h=0.0, x=0.0):
        return Vector((x, -v, rise(v))) + nor * h

    c = on(57.6)
    pts = geo.rrect(117, 70, 2.4, 3, 0, 1.0)
    lid = geo.loft("lid", [[c + Vector((x, 0, 0)) + up * y + nor * h for x, y in pts] for h in (-0.4, 0.45)], m["gloss"])
    wx, wy = geo.rrect(75.6, 34.8, 2.4, 3), 3.2 + 0.6
    tool = geo.loft("c", [[c + Vector((x, 0, 0)) + up * (y + wy) + nor * h for x, y in wx] for h in (-8.0, 4)], None)
    for ob in (body, lid):
        t = tool.copy()
        t.data = tool.data.copy()
        bpy.context.collection.objects.link(t)
        geo.cut(ob, [t], m["dark"])
    bpy.data.objects.remove(tool)
    lay = lid.data.uv_layers.new(name="art").data
    u0, v0_, u1, v1_ = arts["lid"][0]
    for p in lid.data.polygons:
        for li in p.loop_indices:
            q = lid.data.vertices[lid.data.loops[li].vertex_index].co - c
            a, b = q.x / 117 + 0.5, q.dot(up) / 72 + 0.5
            flat = p.normal.dot(nor) > 0.9
            lay[li].uv = (u0 + (u1 - u0) * a, v0_ + (v1_ - v0_) * b) if flat else (u0 + 0.0008, v0_ + 0.0008)
    o.append(lid)
    # in the window: two spindle ends, the paper sticker, and the smoked pane
    w = c + up * wy
    for x in (-21, 21):
        a = w + Vector((x, 0, 0)) + up * -2
        o.append(geo.loft("spindle", [[a + Vector((math.cos(t) * r, 0, 0)) + up * math.sin(t) * r + nor * h for t in [math.pi / 5 * q for q in range(10)]]
                                      for r, h in ((2.0, -8.2), (2.0, -6.2), (0.9, -5.4))], m["ivory"]))  # fmt: skip
    st = [w + Vector((x, 0, 0)) + up * y + nor * -7.8 for x, y in ((-9, -15.5), (13, -15.5), (13, -5), (-9, -5))]
    o.append(geo.loft("sticker", [st, [p + nor * 0.2 for p in st]], m["sticker"]))
    pane = geo.loft("pane", [[w + Vector((x, 0, 0)) + up * y + nor * -2.2 for x, y in geo.rrect(75.8, 35, 2.4, 3)]] * 2, m["smoke"], False, False)
    bpy.data.objects.remove(pane)
    pane = commodore.rounded({"plate": m["smoke"]}, {"x": ((0, 0, 1, 1), 1)}, "x", 75.8, 35, 2.4, w + nor * -2.2, (1, 0, 0), up)
    o.append(pane)
    o.append(commodore.rounded(m, arts, "controls", 120.2, 15.3, 1.2, on(100.4, 0.12, -0.6), (1, 0, 0), up))
    # shallow groove between lid and strip, and the hinge line at the rear
    o.append(geo.box("under", (124, 140, 23), (0, -93.5, -28.5), m["black"], 3, 2))
    for ob in o:
        geo.move(ob, (CX, 0, 0))
    return o
