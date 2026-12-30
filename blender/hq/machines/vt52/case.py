"""VT52 housing: the one-piece cream shell with its two lids, hood, tube, paper panel, keyboard panel.

Machine frame: x to the viewer's right, y from the front tip (0) to the rear tip (690), z up from the desk,
millimetres. The front of the tower leans back LEAN degrees; what sits on it is built upright (y = 0 the
front face, z = up the slope from the foot of the tower) and laid over by `lean`. Sizes: sources.md.
"""

import math

import geo
import pipeline as pl
from machines.vt52 import art as vt52_art
from machines.vt100.case import inset
from parts import mark

WALL = 2.5
TOP, SEAM = 360.0, 67.0
Y0 = 127.2  # foot of the tower
SLOPE = 0.2361  # of the keyboard deck and of the floor before the tube
Z0 = 87.2 + SLOPE * Y0
LEAN = math.degrees(math.atan(0.2035))
REAR = 0.3346  # how far the back runs in, mm a mm
TIP = (690.0, 118.0)
CX, CV = -85.0, 120.0  # middle of the tube, across and up the front
RASTER = (209.0, 156.75)  # 4:3 like the station's picture, nearly filling the width of the opening
RADIUS, APEX = 540.0, 62.0
FLOOR_K = math.tan(math.atan(SLOPE) + math.radians(LEAN))  # the floor in the leaning frame
SEAM_X = 54.0  # between the two lids


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#d9d1bd", 0.6, normal=0.8, **g),
        "panel": pl.material("panel", "#3a3b42", 0.6, normal=0.3, **g),
        "leather": pl.material("leather", "#33343c", 0.55, normal=0.35, **g),
        "sheet": pl.material("sheet", "#33343d", 0.42, normal=0.35, **g),
        "base": pl.material("base", "#443d39", 0.6, normal=0.8, **g),
        "key": pl.material("key", "#ffffff", 0.38, tex=f"{a}/vt52_keys.png"),
        "dark": pl.material("dark", "#141416", 0.6),
        "void": pl.material("void", "#030303", 1.0),
        "shade": pl.material("shade", "#3d372c", 0.95),
        "rubber": pl.material("rubber", "#19191a", 0.6),
        "cord": pl.material("cord", "#6e6b6a", 0.5),
        "steel": pl.material("steel", "#b9b8b4", 0.34, 0.9),
        "gold": pl.material("gold", "#c9a24a", 0.35, 0.9),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/vt52_decals.png", blend=True),
        "screen": pl.material("screen", "#2a3239", 0.12),
        "tube": pl.material("tube", "#2a3239", 0.14),
    }


def half(y, z):
    """Half the width: the flanks are planes, widest at the front seam."""
    return 265.5 - 0.008 * y - 0.09 * (z - 75)


def deck(y):
    return 87.2 + SLOPE * y


def rear(z):
    return TIP[0] - REAR * (z - TIP[1])


def face(z):
    return Y0 + math.tan(math.radians(LEAN)) * (z - Z0)


def lean(ob):
    return geo.move(ob, (0, Y0, Z0), (-LEAN, 0, 0))


def profile(d, low=SEAM):
    """Side outline moved in by d; `low` is where the open underside is."""
    p = [(1.5 + d, low), (d, deck(d) - d), (Y0 + d, deck(Y0 + d) - d), (face(TOP) + d, TOP - d), (rear(TOP) - d, TOP - d),
         (TIP[0] - d * 1.9, TIP[1] + d), (671 - d, 118 + d), (639 - d, SEAM if not d else 64), (639 - d, low)]  # fmt: skip
    return p if d else p[:-1]


def flanks(name, prof, mat, less=0.0):
    return geo.loft(name, [[geo.Vector((s * (half(y, z) - less), y, z)) for y, z in prof] for s in (-1, 1)], mat)


def soften(ob, pick, r, seg):
    """Round the edges `pick(a, b)` chooses."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    es = [e for e in bm.edges if pick(e.verts[0].co, e.verts[1].co)]
    bmesh.ops.bevel(bm, geom=es, offset=r, offset_type="OFFSET", segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob)


def body(name, d, mat, low=SEAM, fine=True):
    ob = flanks(name, profile(d, low), mat, d)

    def side(a, b):
        return a.x * b.x > 0

    soften(ob, lambda a, b: side(a, b) and min(a.z, b.z) > TOP - d - 1, 20 - d, 7 if fine else 5)
    soften(ob, lambda a, b: side(a, b) and max(a.y, b.y) < 3 + d, 24 - d, 7 if fine else 5)
    if d or not fine:
        return ob

    def crisp(a, b):
        """Edges of the front, the back, the top and the deck; not the open underside nor the foot of the tower."""
        low = max(a.z, b.z) < SEAM + 1 or (a.y > 600 and max(a.z, b.z) < 119)
        foot = abs(a.y - Y0) < 0.1 and abs(b.y - Y0) < 0.1 and a.x * b.x < 0
        return not low and not foot

    m = ob.modifiers.new("w", "BEVEL")
    m.width, m.segments, m.limit_method, m.miter_outer = 4.5, 4, "WEIGHT", "MITER_ARC"
    me = ob.data
    at = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE") if hasattr(me, "attributes") else None
    turn = {}
    for p in me.polygons:
        for k in p.edge_keys:
            turn.setdefault(k, []).append(p.normal.copy())
    for e in me.edges:
        n = turn.get(tuple(sorted(e.vertices)), [])
        a, b = (me.vertices[i].co for i in e.vertices)
        if len(n) == 2 and n[0].angle(n[1], 0) > math.radians(14) and crisp(a, b):
            at.data[e.index].value = 1.0
    geo.apply_mods(ob)
    geo.shade(ob)
    return ob


def rounded(corners, seg=4):
    """[(a, b, radius)] -> outline with arcs."""
    from machines.vt100.case import round_off

    return round_off(corners, seg)


# --- lids -----------------------------------------------------------------------------


def lid_outline(side, g):
    """Side view of what a lid takes from the shell, grown by g."""
    if side < 0:
        c = [(186, 420, 0), (186, 357, 0), (202, 331, 9), (604, 331, 9), (589.5, 357, 0), (589.5, 420, 0)]
    else:
        c = [(273, 420, 0), (273, 352, 0), (281.5, 216, 14), (601, 216, 14), (589.5, 352, 0), (589.5, 420, 0)]
    return inset(rounded(c), -g)


def lift(ob, side, mat):
    """Take a lid out of the shell: a 1 mm joint all round."""
    x = SEAM_X
    span = {-1: (-400, x), 1: (x, 400)}[side]

    def tool(g):
        return geo.prism("s", lid_outline(side, g), "x", span[0] - (g if side > 0 else 0), span[1] + (g if side < 0 else 0), None)

    lid = ob.copy()
    lid.data = ob.data.copy()
    geo.bpy.context.collection.objects.link(lid)
    geo.cut(ob, [tool(0.9)], mat)
    t = tool(-0.8)
    t.data.materials.clear()
    t.data.materials.append(mat)
    m = lid.modifiers.new("c", "BOOLEAN")
    m.object, m.operation, m.solver = t, "INTERSECT", "EXACT"
    geo.apply_mods(lid)
    geo.bpy.data.objects.remove(t)
    geo.shade(lid)
    return lid


NSLOT, PITCH = 56, 7.96
SLOT_V = (345.0, 358.4)


def front_slots():
    v0, v1 = ((z - Z0) / math.cos(math.radians(LEAN)) for z in SLOT_V)
    out, c, h = [], (v0 + v1) / 2, v1 - v0 - 0.8
    v1 -= 0.8
    c = (v0 + v1) / 2
    for i in range(NSLOT):
        x = (i - (NSLOT - 1) / 2) * PITCH
        if i in (0, NSLOT - 1):
            s = 1 if i else -1
            pts = [(x - s * 2, v0), *((x - s * 2 + s * 4.2 * math.cos(math.radians(q)), c + h / 2 * math.sin(math.radians(q))) for q in range(-75, 76, 15)), (x - s * 2, v1)]
        else:
            pts = [(x - 2, v0), (x + 2, v0), (x + 2, v1), (x - 2, v1)]
        out.append(lean(geo.prism("s", pts, "y", -5, 9, None)))
    return out


def lid_slots():
    out = []
    for i in range(50):
        y = 210 + 7.5 * i
        e = half(y, TOP)
        pts = [(-e - 30, 342.5), (-e + 33, 342.5), (-e + 33, 372), (-e - 30, 372)]
        out.append(geo.prism("s", pts, "y", y - 1.7, y + 1.7, None))
    return out


# --- openings of the tower ----------------------------------------------------------------


def opening(corners, a, b, grow=0.0):
    pts = rounded(corners)
    return lean(geo.prism("s", inset(pts, -grow) if grow else pts, "y", a, b, None))


V340 = (340.5 - Z0) / math.cos(math.radians(LEAN))
HOOD = [(-222.5, -9, 0), (49, -9, 0), (47.6, V340, 9), (-219, V340, 9)]
PAPER = [(62, 1.5, 9), (226, 1.5, 9), (224, V340, 9), (62, V340, 9)]


def rear_opening(grow=0.0):
    pts = rounded([(-223 - grow, 60, 0), (223 + grow, 60, 0), (219 + grow, 130, 0), (206 + grow, 345.5 + grow, 8), (-206 - grow, 345.5 + grow, 8), (-219 - grow, 130, 0)])
    return geo.loft("s", [[geo.Vector((x, rear(z) + d, z)) for x, z in pts] for d in (-8, 9)], None)


OVAL = 172.0


def shell(m):
    """(fixed housing, left lid, right lid)."""
    c = m["case"]
    ob = body("housing", 0.0, c)
    geo.cut(ob, [body("s", WALL, None, 20)], c)
    hood = geo.loft("s", [[geo.Vector((x, y, max(v, FLOOR_K * y + 0.05))) for x, v in rounded(HOOD)] for y in (-1, 12)], None)
    geo.cut(ob, [lean(hood)], c)
    geo.cut(ob, [opening(PAPER, -6, 12)], c)
    geo.cut(ob, front_slots(), m["shade"])
    geo.cut(ob, [rear_opening()], c)
    corners = [(626, 50), (646, 50), (674, 117.6), (658, 117.6)]  # the base's corners stand here
    geo.cut(ob, [flanks("s", corners, None, WALL)], c)
    geo.cut(ob, [geo.box("s", (444, 46, 9), (0, 672, 115), None, 0)], c)
    ovals = []
    for s in (-1, 1):
        pts = geo.rrect(9, 36, 4.45, 5, s * 236, OVAL)
        ovals.append(geo.loft("s", [[geo.Vector((x, rear(z) + d, z)) for x, z in pts] for d in (-7, 9)], None))
    geo.cut(ob, ovals, c)
    left = lift(ob, -1, c)
    right = lift(ob, 1, c)
    geo.cut(left, lid_slots(), c)
    geo.cut(right, [geo.prism("s", [(345.6, 200), (578.5, 200), (578.5, 304.5), (345.6, 304.5)], "x", 200, 300, None)], c)
    side = rounded([(347, 240, 0), (347, 113.5, 10), (577.5, 113.5, 10), (577.5, 240, 0)])
    geo.cut(ob, [geo.prism("s", side, "x", 200, 300, None)], c)
    # keyboard: a shallow bed for the panel, holes for the keys
    geo.cut(ob, [on_deck(geo.prism("s", inset(plate_outline(), -0.5), "z", -1.0, 9, None))], c)
    geo.cut(ob, [on_deck(geo.prism("s", inset(p, -0.3), "z", -9, 9, None)) for p in (WELL, PAD)], m["dark"])
    parts = [ob]
    for s in (-1, 1):  # cream floor of the finger holds
        pts = geo.rrect(14, 42, 5, 3, s * 236, OVAL)
        parts.append(geo.loft("hold", [[geo.Vector((x, rear(z) + d, z)) for x, z in pts] for d in (-7.5, -6.4)], c))
    return parts, left, right


# --- keyboard panel ---------------------------------------------------------------------------


def on_deck(ob):
    """From the flat drawing (y still the machine's own, z above the deck) to the slope."""
    for v in ob.data.vertices:
        v.co.z += deck(v.co.y)
    return ob


WELL = [(-230.3, 42), (-177, 42), (-177, 24.3), (-3.5, 24.3), (-3.5, 42), (77, 42), (77, 79.5), (73, 79.5), (73, 97.5), (82.5, 97.5),
        (82.5, 119), (-224.8, 119), (-224.8, 79.5), (-230.3, 79.5)]  # fmt: skip
PAD = [(92, 24.3), (171.2, 24.3), (171.2, 119), (92, 119)]


def plate_outline():
    return rounded([(-246, 13.5, 9), (244.5, 13.5, 9), (249, 121.5, 13), (-249, 121.5, 13)], 5)


def key_panel(m, arts):
    out = rounded([(-246, 13.5, 9), (244.5, 13.5, 9), (249, 121.5, 13), (171.2, 121.5, 0), (171.2, 24.3, 0), (92, 24.3, 0), (92, 121.5, 0),
                   (82.5, 121.5, 0), *((x, y, 0) for x, y in ((82.5, 97.5), (73, 97.5), (73, 79.5), (77, 79.5), (77, 42), (-3.5, 42), (-3.5, 24.3),
                                                              (-177, 24.3), (-177, 42), (-230.3, 42), (-230.3, 79.5), (-224.8, 79.5))),
                   (-224.8, 121.5, 0), (-249, 121.5, 13)], 5)  # fmt: skip
    ob = geo.prism("keypanel", out, "z", -0.95, 0.35, m["panel"])
    parts = [on_deck(ob)]
    up = (0, 1, SLOPE)
    k = math.hypot(1, SLOPE)
    for name, w, x, y in (("digital", 39.6, 194.9, 47.9), ("decscope", 56.6, 205.5, 31.0)):
        rect, asp = arts[name]
        del rect
        parts.append(mark(m, arts, name, w / asp, (x, y, deck(y) + 0.42), (1, 0, 0), up))
    del k
    return parts


# --- hood, tube and paper panel ------------------------------------------------------------------


def glass_y(x, v):
    return geo.tube_y(x - CX, v, CV, APEX, RADIUS)


def funnel(m):
    """Walls, ceiling and floor that run from the front down to the curved glass, one thin moulding."""
    c = m["case"]
    first = []
    for x, v in geo.rrect_n(268, V340, [0.01, 9, 9, 0.01], 5, 8, 0, V340 / 2):  # the opening in the front, a hair wider
        k = v / V340
        lo, hi = -222.6 + 3.5 * k, 49.1 - 1.4 * k
        first.append(geo.Vector(((lo + hi) / 2 + x * (hi - lo) / 268, v)))
    w, h = 250.0, 180.0
    last = [geo.Vector(p) for p in geo.rrect_n(w, h, [20, 13, 13, 20], 5, 8, CX, CV)]

    def loop(t, out):
        pts = []
        for a, b in zip(first, last, strict=True):
            x, v = b
            low = (v - CV) / (h / 2)
            y = glass_y(x, v)
            if low < -0.4:  # the lower edge follows the floor
                k = (-low - 0.4) / 0.6
                v = v + k * (FLOOR_K * y + 0.06 - (CV - h / 2))
                y = glass_y(x, v)
            y -= 0.6
            px, pv, py = a.x + (x - a.x) * t, a.y + (v - a.y) * t, y * t
            if b.y < CV - h / 2 + 0.01:
                pv = FLOOR_K * py + 0.06
            nx, nv = px - CX, pv - CV
            n = math.hypot(nx / 130, nv / 100) or 1
            pts.append(geo.Vector((px + out * nx / 130 / n, py, pv + out * nv / 100 / n)))
        return pts

    ts = (0.012, 0.2, 0.45, 0.7, 0.9, 1.0)
    loops = [loop(t, 0) for t in ts] + [loop(t, 2.4) for t in reversed(ts)]
    ob = geo.loft("funnel", loops, c, closed=True)
    holes = []
    for x in (-196, -183.5, *(-155.5 + 10.05 * i for i in range(15)), 19.5, 31.5):
        holes.append(geo.box("s", (6, 26, 40), (x, 33, 205), None, 0))
    geo.cut(ob, holes, m["dark"])
    geo.cut(ob, [geo.box("s", (18, 2.2, 40), (x, 52, 200), None, 0) for x in (-186, 26)], m["dark"])
    x0, x1, ln = vt52_art.FLOOR
    s = math.hypot(1, FLOOR_K)
    n = ln / s
    return [lean(ob)], n


def floor_print(m, arts):
    """The moulded lines of the floor, cut off along the glass."""
    x0, x1, ln = vt52_art.FLOOR
    rect, _ = arts["floor"]
    xs = [-205 + 249 * i / 24 for i in range(25)]
    s = math.hypot(1, SLOPE)
    import bmesh

    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")

    def uv(p):
        a, b = (p.x - x0) / (x1 - x0), (p.y - 123) * s / ln
        return rect[0] + (rect[2] - rect[0]) * a, rect[1] + (rect[3] - rect[1]) * b

    rows = []
    c, q = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    for x in xs:
        x = max(x0 + 1, min(x1 - 1, x if x not in (xs[0], xs[-1]) else x))
        yy = 70.0
        for _ in range(6):
            yy = glass_y(x, FLOOR_K * yy)
        yy -= 1.6
        far = Y0 + yy * c + FLOOR_K * yy * q
        rows.append((x, 123.4, far))
    vs = []
    for x, a, b in rows:
        k = 1 + 0.045 * 0
        vs.append([bm.verts.new((x * k, y, deck(y) + 0.3)) for y in (a, b)])
    for p, r in zip(vs, vs[1:], strict=False):
        f = bm.faces.new((p[0], r[0], r[1], p[1]))
        for lp in f.loops:
            lp[lay].uv = uv(lp.vert.co)
    me = geo.bpy.data.meshes.new("d_floor")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("d_floor", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["decal"])
    return ob


def notch(m):
    """The dark slit in the floor at the edge of the glass."""
    y = Y0 + 66 * math.cos(math.radians(LEAN)) + FLOOR_K * 66 * math.sin(math.radians(LEAN))
    pts = [(-90.5, y - 8), (-87.5, y - 8), (-87.5, y + 3), (-90.5, y + 3)]
    return on_deck(geo.prism("notch", pts, "z", -1, 0.4, m["dark"]))


def tube(m):
    pair = geo.crt_face(272, 200, RADIUS, APEX, CV, RASTER, m["screen"], m["tube"], 14)
    for g in pair:
        geo.move(g, (CX, 0, 0))
        lean(g)
    return pair


def paper(m):
    """The panel that closes the printer's place, with the ledge at its foot."""
    k = m["leather"]
    pts = rounded(PAPER, 5)
    loops = [geo.xz(inset(pts, i), y) for i, y in ((0.7, 4.0), (0.7, 1.6), (1.0, 0.9), (1.8, 0.5))]
    parts = [lean(geo.loft("paper", loops, k))]
    side = [(1.5, 18.0), (-15, 13.4), (-17.6, 16.6), (-19.2, 16.0), (-19.0, 11.6), (-16.2, 9.8), (1.5, 14.4)]
    ledge = geo.prism("ledge", side, "x", 61.2, 230.5, m["panel"], 0.5, 1)
    parts.append(lean(ledge))
    return parts


def switch_x(y, z):
    return half(y, z) - 1.4


FLANK_UP = (-0.09, 0, 1)
