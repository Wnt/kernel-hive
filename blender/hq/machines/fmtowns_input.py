"""Keyboard FMT-KB105 and mouse FMT-MO103 of the FM TOWNS.

Keyboard: key places are in key units (19.05 mm), u to the right from the left edge of ESC, v towards the typist from its rear
edge. Local frame: x 0 in the middle of the case, y 0 its rear edge, z 0 the desk. Mouse: x 0 in the middle, y 0 half way, nose +Y.
"""

import math

import geo
import pipeline as pl

from machines.fmtowns_tower import dec

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

U = 19.05
VREAR, UMID = -3.2, 11.625
SLOPE = 0.07
CAP_H = 8.6
CORD_U = 18.0
MOUSE_TURN = 10.0


def X(u):
    return (u - UMID) * U


def Y(v):
    return -(v - VREAR) * U


def deck(y):
    return 26.9 + SLOPE * y


# --- the key plan --------------------------------------------------------------


def _keys():
    out = []

    def key(u, v, legend, tone="k", w=1.0, h=1.0, front=None):
        out.append({"u": u, "v": v, "w": w, "h": h, "legend": legend, "tone": tone, "front": front})

    def cap(s, **kw):
        return {"c": s, **kw}

    v = -1.04
    key(0.5, v, cap("BREAK", size=2.3))
    key(1.75, v, cap("COPY", size=2.5))
    for i in range(10):
        key(3 + i + (0.2 if i > 4 else 0), v, cap(f"PF{i + 1}"))
    key(13.5, v, cap("PF11"))
    key(14.5, v, cap("PF12"))
    for i in range(4):
        key(19.5 + i, v, cap(f"PF{13 + i}"))
        key(19.5 + i, -0.06, cap(f"PF{17 + i}"))
    for i, s in enumerate(("漢 字\n辞 書", "単 語\n抹 消", "単 語\n登 録")):
        key(16 + i, v, cap(s, size=2.9))
    for i, (s, f) in enumerate((("前 行", None), ("HOME", "f_CLS"), ("次 行", None))):
        key(16 + i, -0.06, cap(s, size=2.5 if s == "HOME" else 3.4), front=f)
    for i, (s, f) in enumerate((("半角/\n全角", None), ("削 除", "f_EL"), ("挿 入", "f_DUP"))):
        key(16 + i, 0.92, cap(s, size=2.7 if i == 0 else 3.4), front=f)
    key(0.5, 0.5, cap("ESC"))
    # number row: shifted sign, digit, small kana, kana
    row = ["! 1  ぬ", '" 2  ふ', "# 3 ぁ あ", "$ 4 ぅ う", "% 5 ぇ え", "& 6 ぉ お", "' 7 ゃ や", "( 8 ゅ ゆ", ") 9 ょ よ", " 0 を わ", "= -  ほ", "‾ ^  へ", "| ¥  ー"]
    for i, s in enumerate(row):
        key(1.5 + i, 0.5, dict(zip(("tl", "ml", "tr", "br"), s.split(" "), strict=True)), "g")
    key(14.5, 0.5, {"back": 1})

    def letters(u0, v, items):
        for i, s in enumerate(items):
            a, *rest = s.split(" ")
            if len(a) == 2:  # shifted and plain sign
                g = {"tl": a[0], "ml": a[1]}
            else:
                g = {"one": a}
            if len(rest) == 2:
                g["tr"] = rest[0]
            g["br"] = rest[-1]
            key(u0 + i, v, g, "g")

    key(0.75, 1.5, cap("TAB"), w=1.5)
    letters(2, 1.5, ["Q た", "W て", "E ぃ い", "R す", "T か", "Y ん", "U な", "I に", "O ら", "P せ", "`@ ゛", "{[ 「 ゜"])
    key(0.875, 2.5, cap("CTRL"), w=1.75)
    letters(2.25, 2.5, ["A ち", "S と", "D し", "F は", "G き", "H く", "J ま", "K の", "L り", "+; れ", "*: け", "}] 」 む"])
    key(1.125, 3.5, cap("SHIFT"), w=2.25)
    letters(2.75, 3.5, ["Z っ つ", "X さ", "C そ", "V ひ", "B こ", "N み", "M も", "<, 、 ね", ">. 。 る", "?/ ・ め", "_ ろ"])
    key(14.125, 3.5, cap("SHIFT"), w=1.75)
    key(14.375, 2.0, {"enter": 1, "dx": 1.0}, w=1.25, h=2.0)
    key(1.125, 4.5, cap("ひらがな", size=3.0), w=2.25, front="f_roma")
    key(3.4, 4.5, cap("CAP"), w=2.2)
    key(7.075, 4.5, None, w=4.95)
    key(10.425, 4.5, cap("か な\n漢 字", size=2.9), w=1.75)
    key(12.35, 4.5, cap("カタカナ", size=3.0), w=2.1)
    key(14.2, 4.5, cap("取 消", size=3.3), w=1.6)
    key(6.15, 5.45, cap("無変換", size=3.4), w=1.3)
    key(7.5, 5.45, cap("変 換", size=3.4), w=1.3)
    for u, q, a in ((16.95, 2.5, "u"), (15.95, 3.0, "l"), (17.95, 3.0, "r"), (16.95, 3.5, "d")):
        key(u, q, {"arrow": a})
    key(16.9, 5.4, cap("実 行", size=3.6), w=3.0)
    for i, r in enumerate(("*/+-", "789=", "456.", "123")):
        for j, s in enumerate(r):
            key(19.45 + j, 1.5 + i, {"n": s}, "g")
    key(22.45, 5.0, {"enter": 1}, h=2.0)
    key(19.95, 5.5, {"n": "0"}, "g", w=2.0)
    key(21.45, 5.5, cap("000", size=5.0, wide=1.0), "g")
    return out


KEYLIST = _keys()


def top(k):
    return (k["w"] * U - 5.7, k["h"] * U - 5.9)


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    back = 0.7
    for k, rect in zip(KEYLIST, arts["keys"], strict=True):
        cx, cy = X(k["u"]), Y(k["v"])
        tw, th = top(k)
        v = k["v"]
        turn = {-1: 3.5, 0: 3.5, 1: 1.5, 2: 0, 3: -2, 4: -3, 5: -3}.get(math.floor(v), 0)
        tilt = SLOPE + math.tan(math.radians(turn))
        z1 = deck(cy) + CAP_H
        hollow = 0.65 if k["legend"] and k["w"] < 1.9 else 0.0
        crown = -0.5 if not hollow else 0.0  # long keys swell slightly instead

        def ring(w, h, r, z, dy, d=0.0, sink=0.0, cx=cx, cy=cy, tilt=tilt, tw=tw, z1=z1):
            pts = []
            for px, py in geo.rrect(w, h, r, 2):
                zz = z1 + z + py * tilt - d * (1 - min(1.0, (2 * px / tw) ** 2)) - sink if z is not None else 8.0
                pts.append(Vector((cx + px, cy + dy + py, zz)))
            return pts

        bw, bh = k["w"] * U - 0.8, k["h"] * U - 0.8
        rings = [ring(bw, bh, 0.8, None, 0), ring(tw + 1.4, th + 1.4, 2.2, -1.5, back), ring(tw + 0.2, th + 0.2, 2.0, -0.35, back),
                 ring(tw - 1.4, th - 1.4, 1.6, 0, back, hollow * 0.8, crown * 0.3), ring(tw * 0.5, th * 0.62, 1.2, 0, back, hollow, crown)]  # fmt: skip
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])
        faces = [(bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])), i >= 2) for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)) for j in range(n)]
        faces.append((bm.faces.new(vs[-1]), True))
        for f, is_top in faces:
            f.smooth = True
            for lp in f.loops:
                if is_top and rect:
                    u0, v0, u1, v1 = rect
                    s = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
                    t = min(max((lp.vert.co.y - cy - back) / th + 0.5, 0), 1)
                    lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
                else:
                    lp[lay].uv = arts["capblank"][k["tone"]]
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(48))
    return ob


# --- the case ------------------------------------------------------------------

WELLS = [
    *[[(a, -1.6), (b, -1.6), (b, -0.48), (a, -0.48)] for a, b in ((-0.06, 1.06), (1.19, 2.31), (2.44, 7.56), (7.64, 12.76), (12.94, 15.06))],
    [(-0.06, -0.06), (15.06, -0.06), (15.06, 5.06), (8.21, 5.06), (8.21, 6.01), (5.44, 6.01), (5.44, 5.06), (-0.06, 5.06)],
    [(15.44, -1.6), (18.56, -1.6), (18.56, 1.48), (15.44, 1.48)],
    [(16.39, 1.94), (17.51, 1.94), (17.51, 2.44), (18.51, 2.44), (18.51, 3.56), (17.51, 3.56), (17.51, 4.06), (16.39, 4.06), (16.39, 3.56), (15.39, 3.56), (15.39, 2.44), (16.39, 2.44)],
    [(15.34, 4.84), (18.46, 4.84), (18.46, 5.96), (15.34, 5.96)],
    [(18.94, -1.6), (23.06, -1.6), (23.06, 0.5), (18.94, 0.5)],
    [(18.89, 0.94), (23.01, 0.94), (23.01, 6.06), (18.89, 6.06)],
]  # fmt: skip


def plan(front, w, r, z, rear=0.0):
    """Outline of the case at height z; front and rear edges by their y."""
    return geo.xy(geo.rrect(w, rear - front, [r, 7, 7, r], 5, 0, (front + rear) / 2), z)


def case(m):
    f = Y(6.62)
    z = lambda d: lambda x, y: deck(y) - d  # noqa: E731
    low = [plan(f + 3, 470, 8, 1.6, -3), plan(f, 477, 10, 3.4), plan(f, 478, 10, 6.4), plan(f + 0.8, 476.4, 9.5, 6.6, -0.8), plan(f + 0.8, 476.4, 9.5, 7.0, -0.8)]
    up = [plan(f + 0.1, 477.8, 10, 7.2, -0.1), plan(f + 0.4, 477, 10, 9.0, -0.1), plan(f + 5.0, 472, 9, z(2.0), -0.6), plan(f + 6.6, 470, 8.4, z(0.6), -1.4), plan(f + 8.6, 467, 7.4, z(0), -3)]
    ob = geo.loft("kbcase", low + up, m["kbd"])
    tint_band(ob, len(low[0]), (3, 4), m["groove"])
    tools = [geo.prism("t", [(X(u), Y(v)) for u, v in w][::-1], "z", 8, 60, None) for w in WELLS]
    geo.cut(ob, tools, m["black"])
    geo.cut(ob, [geo.box("t", (35, 46, 12), (s * 180, -27, -5.5), None, 0) for s in (-1, 1)], m["groove"])
    # shallow line round the printed field behind the keys
    x0, x1, y1 = X(2.45), X(23.47), Y(-2.69)
    y0 = Y(-1.78)
    line = [geo.box("t", (x1 - x0, 0.7, 40), ((x0 + x1) / 2, y1, deck(y1) - 0.6), None, 0), geo.box("t", (0.7, y1 - y0 - 1, 40), (x0 + 0.35, (y0 + y1) / 2 - 0.6, deck(y0) - 0.6), None, 0),
            geo.box("t", (0.7, y1 - y0 - 1, 40), (x1 - 0.35, (y0 + y1) / 2 - 0.6, deck(y0) - 0.6), None, 0)]  # fmt: skip
    for t in line:
        geo.cut(ob, [t], m["groove"])
    return ob


def keyboard(m, arts):
    out = [case(m), caps(m, arts)]
    up = (0, 1, SLOPE)
    on = lambda n, u, v, w=None: dec(m, arts, n, (X(u), Y(v), deck(Y(v)) + 0.06), (1, 0, 0), up, w)  # noqa: E731
    out += [on("oldfujitsu", 0.52, -2.42), on("townskb", 1.59, 5.62)]
    for k in KEYLIST:
        if k["front"]:
            cx, cy = X(k["u"]), Y(k["v"])
            y0, y1 = cy - k["h"] * U / 2 + 0.4, cy - top(k)[1] / 2
            z0, z1 = 8.0, deck(cy) + CAP_H - 1.4 - 0.9
            t = 0.8
            c = Vector((cx, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t))
            slope = Vector((0, y1 - y0, z1 - z0)).normalized()
            out.append(dec(m, arts, k["front"], c + Vector((0, -0.12, 0.04)), (1, 0, 0), slope))
    for x, y, w in ((104, -7, 14), (-54, -7, 14), (227, Y(6.62) + 9, 13), (4, Y(6.62) + 9, 19), (-222, Y(6.62) + 9, 13)):  # latches underneath
        out.append(geo.face("latch", [(x + a * w / 2, y + b * 3, 1.55) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, -1), m["void"]))
    # step at the upper left of the big Enter key
    cx, cy = X(13.63), Y(1.5)
    out.append(geo.box("step", (7.0, U - 0.9, 5.0), (cx, cy, 14.0), m["dark"], 0.8, 1))
    for s in (-1, 1):
        x = s * 180
        out.append(geo.box("rubber", (27, 9, 1.8), (x, Y(6.62) + 12, 0), m["feet"], 0))
        out += [geo.box("foot", (27, 33, 5.6), (x, -26, 0.4), m["kbd"], 0.8, 1), geo.box("foothole", (18, 20, 0.3), (x, -27, 0.25), m["groove"], 0)]
        out.append(geo.cylinder("footknob", 5.2, s * 238 - 1.6, s * 238 + 1.6, "x", m["dark"], (-13, 9.6), 14))
    return out


def far(m):
    f = Y(6.62)
    z = lambda d: lambda x, y: deck(y) - d  # noqa: E731
    out = [geo.loft("f", [geo.xy(geo.rrect(478, -f, 6, 1, 0, f / 2), 1.6), geo.xy(geo.rrect(478, -f, 6, 1, 0, f / 2), 8), geo.xy(geo.rrect(468, -f - 11, 5, 1, 0, f / 2 + 2.8), z(0))], m["kbd"])]
    for u0, u1, v0, v1 in ((0, 15, 0, 5), (0, 15, -1.54, -0.54), (15.5, 18.5, -1.54, 1.42), (18.95, 22.95, 1, 6), (19, 23, -1.54, 0.44)):
        a, b = [(X(u), Y(v)) for u, v in ((u0, v1), (u1, v1), (u1, v0), (u0, v0))], None
        b = [(x + (2.4 if x < X((u0 + u1) / 2) else -2.4), y + (2 if y < Y((v0 + v1) / 2) else -2)) for x, y in a]
        out.append(geo.loft("f", [geo.xy(a, z(1)), geo.xy(b, lambda x, y: deck(y) + CAP_H)], m["key"], False, True))
        for d in pl.layer(out[-1].data, "art").data:
            d.uv = (0.001, 0.001)
    return out


# --- mouse -----------------------------------------------------------------------

ML, MW = 112.0, 66.0


def crown(y):
    t = (y + 5) / 51 if y < -5 else (y + 5) / 61
    return 37 - (12 if y < -5 else 14) * t * t


def outline(i, z):
    out = []
    tail, nose = min(31 - i * 0.6, MW / 2 - i - 0.05), min(12 - i * 0.2, MW / 2 - i - 0.05)
    for x, y in geo.rrect_n(MW - 2 * i, ML - 2 * i, [tail, nose, nose, tail], 6, 10):
        x *= 1 - 0.13 * max(0.0, (y + 20) / 76)
        y -= 3.0 * (x / 33) ** 2 * (1 if y > 0 else 0)
        out.append(Vector((x, y, z(x, y))))
    return out


SEAM = 11.5


def mouse_body(m):
    low = [(4.0, 1.4), (1.6, 2.2), (0.7, 4.0), (0.3, SEAM - 0.5), (1.2, SEAM - 0.3), (1.2, SEAM + 0.25)]
    loops = [outline(i, lambda x, y, z=z: z) for i, z in low]
    up = [(0.2, 0.02), (0.0, 0.14), (0.6, 0.36), (2.4, 0.6), (5.6, 0.79), (10.5, 0.915), (17, 0.972), (25, 0.995), (31.5, 1.0)]
    loops += [outline(i, lambda x, y, h=h: SEAM + (crown(y) - SEAM) * h) for i, h in up]
    ob = geo.loft("mouse", loops, m["mouse"])
    tint_band(ob, len(loops[0]), (3, 4, 5), m["groove"])
    plain = ob.copy()
    plain.data = ob.data.copy()
    bpy.context.collection.objects.link(plain)
    # finger grips: a shallow panel let into each side, its upper edge continuing the seam
    side = sorted((v.y, v.x) for v in outline(0.0, lambda x, y: 0) if v.x > 20)

    def half(y):
        k = next(i for i in range(1, len(side)) if side[i][0] >= y)
        (y0, x0), (y1, x1) = side[k - 1], side[k]
        return x0 + (x1 - x0) * (y - y0) / (y1 - y0)

    st = [(-31, 0.2, 12.2), (-29.8, 1.3, 13.3), (-25, 1.5, 17.5), (-19, 1.9, 20.5), (0, 2.0, 21.0), (20, 1.9, 20.0), (38, 1.7, 17.0), (43.8, 1.3, 13.7), (45, 0.2, 13.0)]
    edge = []
    for s in (-1, 1):
        rows = [[Vector((s * (half(y) - d), y, 2.6)), Vector((s * 60, y, 2.6)), Vector((s * 60, y, z)), Vector((s * (half(y) - d), y, z))] for y, d, z in st]
        geo.cut(ob, [geo.loft("t", rows, None)], m["feet"])
    part_grips(ob, m)
    bpy.context.view_layer.update()
    # the dark seam runs on over the top of each grip and joins the seam round the case at both ends
    way = [(-34.5, SEAM - 0.45), (-32.0, SEAM - 0.3), *[(y, z + 0.1) for y, _, z in st], (45.8, SEAM - 0.3), (48.0, SEAM - 0.45)]
    for s in (-1, 1):
        edge.append(seam_strip(plain, way, s, m["groove"]))
    return ob, plain, edge


def part_grips(ob, m):
    """Give the grips a mesh of their own, so that their shade cannot run over into the shell above in the shade map."""
    k = ob.data.materials.find(m["feet"].name)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    faces = [f for f in bm.faces if f.material_index == k]
    bmesh.ops.split(bm, geom=faces)
    for f in bm.faces:
        if f.material_index == k:
            f.material_index = 0
    bm.to_mesh(ob.data)
    bm.free()


def seam_strip(shell, way, s, mat, wide=0.75, lift=0.16):
    """Dark line on the flank of the uncut `shell` along `way` (y, z), `wide` mm high upwards from it."""
    vs, fine = [], []
    for (y0, z0), (y1, z1) in zip(way, way[1:], strict=False):
        n = max(1, round(math.hypot(y1 - y0, z1 - z0) / 3))
        fine += [(y0 + (y1 - y0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    for y, z in [*fine, way[-1]]:
        row = []
        for q in (0, wide):
            hit, at, n, _ = shell.ray_cast(Vector((s * 60, y, z + q)), Vector((-s, 0, 0)))
            row.append(at + n * lift)
        vs.append(row)
    bm = bmesh.new()
    pts = [[bm.verts.new(v) for v in r] for r in vs]
    for a, b in zip(pts, pts[1:], strict=False):
        f = bm.faces.new((a[0], b[0], b[1], a[1]) if s > 0 else (a[0], a[1], b[1], b[0]))
        f.smooth = True
    me = bpy.data.meshes.new("gripseam")
    bm.to_mesh(me)
    bm.free()
    new = bpy.data.objects.new("gripseam", me)
    bpy.context.collection.objects.link(new)
    me.materials.append(mat)
    return new


def borrow_normals(ob, plain, lift=0.25):
    """The grooves leave slivers that shade in blotches: take the normals of the uncut dome wherever `ob` still lies on it."""
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc

    me = plain.data
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    out = [n.vector.copy() for n in ob.data.corner_normals]
    for p in ob.data.polygons:
        _, n0, _, d0 = tree.find_nearest(p.center)
        if d0 > lift or n0.dot(p.normal) < 0.85 or p.center.z < SEAM + 0.3:
            continue
        for li in p.loop_indices:
            at, _, k, _ = tree.find_nearest(ob.data.vertices[ob.data.loops[li].vertex_index].co)
            vs = [me.vertices[i] for i in me.polygons[k].vertices]
            w = poly_3d_calc([v.co for v in vs], at)
            out[li] = sum((v.normal * q for v, q in zip(vs, w, strict=True)), Vector()).normalized()
    ob.data.normals_split_custom_set(out)
    ob.name = "caps_mouse"  # build.py leaves the normals of caps* alone
    bpy.data.objects.remove(plain)


def tint_band(ob, n, bands, mat):
    """Paint whole rings of a loft: band i lies between loops i and i + 1, n faces each."""
    ob.data.materials.append(mat)
    for i in bands:
        for f in range(i * n, (i + 1) * n):
            ob.data.polygons[f].material_index = len(ob.data.materials) - 1


def score(ob, along, at, a, b, mat, n=14, wide=0.8, deep=1.0):
    """Thin groove that follows the top of `ob`: in the plane x = at ("y") or y = at ("x"), from a to b."""
    low = []
    for i in range(n + 1):
        q = a + (b - a) * i / n
        hit, p, _, _ = ob.ray_cast(Vector((q, at, 90) if along == "x" else (at, q, 90)), Vector((0, 0, -1)))
        low.append((q, p.z - deep if hit else 11.0))
    axis = "y" if along == "x" else "x"
    return geo.prism("t", [*low, (b, 60), (a, 60)], axis, at - wide / 2, at + wide / 2, None)


def drape(ob, pts, half, mat, lift=0.12, name="rib"):
    """Narrow strip laid along `pts` (x, y) on the top of `ob`."""
    tree = ob.ray_cast
    rows = []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(i - 1, 0)]), Vector(pts[min(i + 1, len(pts) - 1)])
        d = (b - a).normalized()
        q = []
        for s in (-1, 1):
            x, y = p[0] - s * d.y * half, p[1] + s * d.x * half
            hit, at, _, _ = tree(Vector((x, y, 90)), Vector((0, 0, -1)))
            q.append(Vector((x, y, (at.z if hit else 11.5) + lift)))
        rows.append(q)
    bm = bmesh.new()
    vs = [[bm.verts.new(v) for v in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        f = bm.faces.new((a[0], b[0], b[1], a[1]))
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    new = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(new)
    me.materials.append(mat)
    return new


def mouse(m, arts):
    ob, plain, seams = mouse_body(m)
    bpy.context.view_layer.update()
    line = lambda a, b, n: [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n - 2.2 * ((a[0] + (b[0] - a[0]) * i / n) / 30) ** 2) for i in range(n + 1)]  # noqa: E731
    grooves = [score(ob, "x", 19, -33.5, 33.5, None), score(ob, "y", 7, 19, 56.5, None)]
    for g in grooves:
        geo.cut(ob, [g], m["black"])
    borrow_normals(ob, plain)
    out = [ob, *seams]
    for i in range(14):
        y = 23.5 + 1.75 * i
        out.append(drape(ob, line((-20.5, y), (1.0, y), 6), 0.3, m["groove"]))
        out.append(drape(ob, line((-20.5, y + 0.62), (1.0, y + 0.62), 4), 0.26, m["flap"]))

    def at(u, v):
        x, y = u * 22, -34 + v * 22 * arts["fujitsu"][2] / arts["fujitsu"][1]
        hit, p, _, _ = ob.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))
        return Vector((x, y, p.z + 0.12))

    out.append(geo.wrap_decal("mark", at, m["decal"], arts["fujitsu"][0], 10, 5))
    # underside: ball ring, label, gliding pads
    z, r = 1.34, (-1, 0, 0)
    disc = lambda n, rad, x, y, zz, mat: geo.face(n, [(x + rad * math.cos(i * math.pi / 10), y + rad * math.sin(i * math.pi / 10), zz) for i in range(20)], (0, 0, -1), m[mat])  # noqa: E731
    out += [disc("ballring", 21, 0, 16, z, "smooth"), disc("ballhole", 9, 0, 16, z - 0.05, "void"), geo.loft("ball", [geo.xy([(q * math.cos(i * math.pi / 7), 16 + q * math.sin(i * math.pi / 7)) for i in range(14)], zz) for q, zz in ((8.2, 1.25), (6.2, 0.7), (2.5, 0.35))], m["mouse"], False, True)]
    for s in (-1, 1):  # two ribbed fields to turn the ring by
        for i in range(8):
            u = s * (11 + 1.1 * i)
            out.append(geo.face("ringrib", [(u - 0.28, 9.5, z - 0.04), (u - 0.28, 22.5, z - 0.04), (u + 0.28, 22.5, z - 0.04), (u + 0.28, 9.5, z - 0.04)], (0, 0, -1), m["groove"]))
    out.append(dec(m, arts, "mouselabel", (0, -14.5, z - 0.03), r, (0, 1, 0), mat="plate"))
    for s in (-1, 1):
        out.append(geo.cylinder("glide", 3.6, 0.3, 1.5, "z", m["gliss"], (s * 19.5, 46), 10))
    a = [math.radians(200 + 140 * i / 12) for i in range(13)]
    arcp = [(24 * math.cos(t), -24 + 24 * math.sin(t)) for t in a] + [(18.5 * math.cos(t), -24 + 18.5 * math.sin(t)) for t in a[::-1]]
    out.append(geo.prism("glide", arcp, "z", 0.3, 1.5, m["gliss"]))
    out.append(geo.box("cordlug", (8.4, 3.2, 8), (0, 55.6, 6.4), m["mouse"], 1.0, 1))
    return out


def mouse_far(m):
    z = lambda h: lambda x, y: 11 + (crown(y) - 11) * h  # noqa: E731
    pts = lambda i, f: [Vector((x * (1 - 0.13 * max(0.0, (y + 20) / 76)), y, f(x, y) if callable(f) else f)) for x, y in geo.rrect_n(MW - 2 * i, ML - 2 * i, [max(31 - i, 2), 9, 9, max(31 - i, 2)], 2, 1)]  # noqa: E731
    return [geo.loft("f", [pts(1.4, 1.4), pts(0, z(0.1)), pts(3, z(0.62)), pts(12, z(0.95)), pts(24, z(1.0))], m["mouse"])]
