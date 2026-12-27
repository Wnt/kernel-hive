"""Keyboard of the Philips NMS 8250 and the two-button Philips MSX mouse NMS 1140. Millimetres.
Keyboard: x = 0 the middle, y = 0 its front edge, z = 0 the desk; the keys lie in units of 19.05
from the left edge of the F1 key. Sizes and sources: nms8250.sources.md."""

import math

import geo
import pipeline as pl
from machines import philips_cm8833 as cm

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

U = 19.05
W, D = 412.0, 181.0
X0, ROW0 = -W / 2 + 20.2, 160.6  # left edge of F1, upper edge of the function row (up the slope)
TAN = 0.139
ANG = math.degrees(math.atan(TAN))
Z0 = 14.2  # deck height carried to y = 0


def key_list():
    """x, y: upper left corner in units; art: what is printed, see nms8250_art.keytop."""
    out = []

    def key(x, y, art=(), tone="l", w=1.0, h=1.0, row=None, solo=True):
        out.append({"x": x, "y": y, "w": w, "h": h, "art": list(art), "tone": tone, "row": row if row is not None else int(y)})

    def tops(w, h=1.0):
        a, b = top({"w": w, "h": h})
        return a / 2, b / 2

    def one(s, cap=3.3, wide=None, w=1.0, h=1.0, dy=0.0):
        cx, cy = tops(w, h)
        return [("t", cx, cy + dy + cap / 2 - 0.4, cap, (s, wide) if wide else s)]

    def two(a, b):
        cx, cy = tops(1)
        return [("t", cx, cy - 1.7, 2.9, a), ("t", cx, cy + 4.0, 2.9, b)]

    for i, s in enumerate(("F1-6", "F2-7", "F3-8", "F4-9", "F5-10")):
        key(1.5 * i, 0, one(s, 3.2, 13.6 if i < 4 else 13.8, 1.5), "d", 1.5)
    for i, (s, w) in enumerate((("SELECT", 9.8), ("STOP", 8.8), (None, 0), ("INS", 7.2), ("DEL", 8.0))):
        cx, cy = tops(1)
        a = one(s, 3.2, w) if s else [("t", cx, cy - 0.6, 3.1, ("CLR", 7.6)), ("t", cx, cy + 3.6, 3.1, ("HOME", 9.4))]
        key(10 + i, 0, a, "d")
    key(0, 1, one("ESC", 3.2, 9.6), "d")
    for i, (a, b) in enumerate(zip("!@#$%^&*()", "1234567890", strict=True)):
        key(1 + i, 1, two(a, b))
    cx, cy = tops(1)
    key(11, 1, [("ln", 0, 0, 0, [(cx - 3.2, cy - 3.2), (cx + 3.2, cy - 3.2)]), ("ln", 0, 0, 0, [(cx - 1.6, cy + 3.2), (cx + 1.6, cy + 3.2)])])
    key(12, 1, two("+", "="))
    key(13, 1, [("ln", 0, 0, 0, [(cx, cy - 4.6), (cx, cy - 3.2)]), ("ln", 0, 0, 0, [(cx, cy - 2.2), (cx, cy - 0.8)]), ("ln", 0, 0, 0, [(cx - 2, cy + 1.2), (cx + 2, cy + 4.6)])])
    key(14, 1, [("t", cx, cy - 1.4, 3.2, ("BS", 6.0)), ("arr", cx, cy + 3.2, 5.0, "l")], "d")
    key(0, 2, one("TAB", 3.2, 9.6, 1.5), "d", 1.5)
    for i, s in enumerate("QWERTYUIOP"):
        key(1.5 + i, 2, one(s))
    key(11.5, 2, two("{", "["))
    key(12.5, 2, two("}", "]"))
    key(0, 3, one("CTRL", 3.2, 13.0, 1.75), "d", 1.75)
    for i, s in enumerate("ASDFGHJKL"):
        key(1.75 + i, 3, one(s))
    for i, (a, b) in enumerate(((":", ";"), ('"', "'"), ("~", "`"))):
        key(10.75 + i, 3, two(a, b))
    cx2, cy2 = tops(1.22, 2)
    key(13.78, 2, [("t", cx2, cy2 - 2.4, 3.3, ("RETURN", 13.2 if cx2 > 7 else 11.6)), ("ln", 0, 0, 0, [(cx2 + 5.2, cy2 + 0.4), (cx2 + 5.2, cy2 + 4.0), (cx2 - 2.6, cy2 + 4.0)]),
                ("arr", cx2 - 3.8, cy2 + 4.0, 3.4, "l")], "d", 1.22, 2.0, 2)  # fmt: skip
    a, b = tops(2.25)
    key(0, 4, [("arr", a, b, 5.0, "u")], "d", 2.25)
    for i, s in enumerate("ZXCVBNM"):
        key(2.25 + i, 4, one(s))
    key(9.25, 4, two("<", ","))
    key(10.25, 4, two(">", "."))
    key(11.25, 4, two("?", "/"))
    key(12.25, 4, [("ln", 0, 0, 0, [(cx - 3.4, cy - 2.4), (cx - 1.6, cy - 3.8)]), ("t", cx + 2.6, cy - 0.6, 3.0, "¨"), ("ln", 0, 0, 0, [(cx - 3.4, cy + 2.2), (cx - 1.6, cy + 3.8)]),
                   ("ln", 0, 0, 0, [(cx + 1.2, cy + 4.2), (cx + 2.7, cy + 1.6), (cx + 4.2, cy + 4.2)])])  # fmt: skip
    a, b = tops(1.75)
    key(13.25, 4, [("arr", a, b, 5.0, "u")], "d", 1.75)
    key(2.25, 5, [("ring", cx, cy, 6.8, 0), ("arr", cx, cy, 4.6, "u")], "d")
    key(3.25, 5, one("GRAPH", 3.2, 10.4), "d")
    key(4.25, 5, (), "l", 8.0)
    key(12.25, 5, one("CODE", 3.2, 9.2), "d")
    ln = lambda *q: ("ln", 0, 0, 0, [(cx + x_, cy + y_) for x_, y_ in q])  # noqa: E731
    signs = {"-": [ln((-2.7, 0), (2.7, 0))], "+": [ln((-2.6, 0), (2.6, 0)), ln((0, -2.6), (0, 2.6))], "/": [ln((-1.9, 2.3), (1.9, -2.3))],
             "*": [ln((0, -2.6), (0, 2.6)), ln((-2.3, -1.4), (2.3, 1.4)), ln((-2.3, 1.4), (2.3, -1.4))]}  # fmt: skip
    for r, line in enumerate(("789-", "456/", "123*", "0,.+")):
        for i, s in enumerate(line):
            key(15.75 + i, r, signs.get(s) or one(s, 3.6 if s in ",." else 3.3), "l", row=min(r, 3))
    a, b = tops(1, 2)
    key(16.3, 4, [("tri", a, b, 5.2, "l")], "d", 1.0, 2.0, 5)
    key(17.3, 4, [("tri", cx, cy, 5.0, "u")], "d")
    key(17.3, 5, [("tri", cx, cy, 5.0, "d")], "d")
    key(18.3, 4, [("tri", a, b, 5.2, "r")], "d", 1.0, 2.0, 5)
    return out


def top(q):
    """Size of a cap's upper face."""
    return q["w"] * U - 6.2, q["h"] * U - 5.4


LIFT = {0: (0.8, 5), 1: (0.6, 4), 2: (0.0, 1), 3: (-0.2, -1), 4: (0.0, -4), 5: (0.2, -6)}


def onto(ob):
    """From the flat key plane on to the sloping deck."""
    ob.data.transform(Matrix.Translation(Vector((0, 0, Z0))) @ Matrix.Rotation(math.radians(ANG), 4, "X"))
    return ob


def outline(a, b, c, bar):
    """A cap seen from above, counter-clockwise from the front left; enough points for the scoop to show."""
    mid = [] if bar else [k * (a - 2 * c) for k in (-0.3, -0.1, 0.1, 0.3)]
    xs = [-a / 2 + c, *mid, a / 2 - c]
    return [(x, -b / 2) for x in xs] + [(a / 2, -b / 2 + c), (a / 2, b / 2 - c)] + [(x, b / 2) for x in reversed(xs)] + [(-a / 2, b / 2 - c), (-a / 2, -b / 2 + c)]


def keycaps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for q, rect in zip(key_list(), arts["keys"], strict=True):
        w, h = q["w"] * U, q["h"] * U
        cx, cy = X0 + q["x"] * U + w / 2, ROW0 - q["y"] * U - h / 2
        tw, th = top(q)
        dz, tilt = LIFT[q["row"]]
        t = math.tan(math.radians(tilt)) if q["h"] == 1 else 0
        zt, back, blank = 9.4 + dz, 1.7, arts["blank"][q["tone"]]
        bar = q["w"] > 5  # the space bar is flat

        def ring(a, b, c, z, dy, dip):
            out = []
            for px, py in outline(a, b, c, bar):
                s = 0 if bar else 1 - min(1, abs(2 * px / a)) ** 2
                out.append(Vector((cx + px, cy + dy + py, z + (py * t if dy else 0) - dip * s)))
            return [bm.verts.new(p) for p in out]

        vs = [ring(w - 0.8, h - 0.8, 0.6, 0.4, 0, 0), ring(tw + 0.5, th + 0.5, 1.0, zt - 0.45, back, 1.15), ring(tw - 0.4, th - 0.4, 0.8, zt, back, 1.15)]  # noqa: B023
        n, k = len(vs[0]), 2 if bar else 6
        faces = [(bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])), False) for a, b in zip(vs, vs[1:], strict=False) for j in range(n)]
        v = vs[2]
        front, rear = v[:k], v[k + 2 : 2 * k + 2][::-1]
        faces += [(bm.faces.new((front[i], front[i + 1], rear[i + 1], rear[i])), True) for i in range(k - 1)]
        faces += [(bm.faces.new((front[-1], v[k], v[k + 1], rear[-1])), True), (bm.faces.new((v[-1], front[0], rear[0], v[-2])), True)]
        u0, v0, u1, v1 = rect
        for f, is_top in faces:
            f.smooth = True
            for lp in f.loops:
                c = lp.vert.co
                if is_top:
                    s, r = min(max((c.x - cx) / tw + 0.5, 0), 1), min(max((c.y - cy - back) / th + 0.5, 0), 1)
                    lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * r)
                else:
                    lp[lay].uv = blank
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(30))
    return onto(ob)


def filler(m, blank):
    """Step of the RETURN key beside the ] key: part of the same cap."""
    x0, y0 = X0 + 13.5 * U, ROW0 - 3 * U
    b = [(x0 + 0.4, y0 + 0.4), (x0 + U * 0.42, y0 + 0.4), (x0 + U * 0.42, y0 + U - 0.4), (x0 + 0.4, y0 + U - 0.4)]
    t = [(x0 + 2.0, y0 + 4.6), (x0 + U * 0.42, y0 + 4.6), (x0 + U * 0.42, y0 + U - 1.6), (x0 + 2.0, y0 + U - 1.6)]
    ob = geo.loft("caps_step", [geo.xy(b, 0.4), geo.xy(t, 6.6)], m["key"], False, True)
    for d in pl.layer(ob.data, "art").data:
        d.uv = blank
    return onto(ob)


def deck(y):
    return Z0 + TAN * y


BAND = (deck(D) + 0.6 - deck(164) - 2.0) / (D - 2.0 - 164)  # slope of the raised band at the back


def band(y):
    return deck(164) + 2.0 + (y - 164) * BAND


def case(m, p):
    """Grey shell with the raised band at the back and the palm rest; black deck sunk between them."""
    prof = [(0.6, 1.5), (2.4, 0.0), (D - 2, 0.0), (D, 2.0), (D, 37.4), (D - 0.6, 38.9), (D - 2.0, deck(D) + 0.6), (164.0, deck(164) + 2.0), (163.0, deck(163) + 1.4), (163.0, 20.0),
            (37.4, 14.0), (37.4, deck(37) + 0.5), (36.4, deck(36) + 0.9), (27.2, deck(27) + 0.7), (26.8, deck(27) + 0.1), (26.2, deck(26) + 0.6), (3.4, 13.4), (1.2, 12.2), (0.0, 10.0)]  # fmt: skip
    ob = geo.prism("kbcase", prof, "x", -W / 2, W / 2, m["front"])
    # the front edge falls back at both ends, and the corners are round
    for s in (-1, 1):
        a = [(s * 134, -0.01), (s * 134, -9), (s * 230, -9), (s * 230, 9.6), (s * (W / 2 - 9), 8.0)]
        geo.cut(ob, [geo.prism("t", a, "z", -5, 60, None)], m["front"])
        x = s * W / 2
        c = [(x + s, 7), (x - s * 11, 7), (x - s * 6, 9.6), (x - s * 2.2, 13.4), (x, 19), (x + s, 19)]
        geo.cut(ob, [geo.prism("t", c, "z", -5, 60, None)], m["front"])
    # underside: lower edges cut back at the sides and the rear, channel for the cord along the rear edge
    for s in (-1, 1):
        x = s * W / 2
        geo.cut(ob, [geo.prism("t", [(x + s, -0.5), (x - s * 7.8, -0.5), (x + s, 13.5)], "y", -5, D + 5, None)], m["front"])
    geo.cut(ob, [geo.prism("t", [(169.5, -0.5), (D + 1, -0.5), (D + 1, 8.4)], "x", -W, W, None)], m["front"])
    geo.cut(ob, [geo.prism("t", [(163.4, -1), (163.4, CH), (178.8, CH), (178.8, CH - 1.4), (D + 2, CH - 1.4), (D + 2, -1)], "x", -182.4, 182.4, None)], m["front"])
    geo.bevel(ob, 0.9, 2, 28)
    q = [(37.0, 13.0), (163.4, 13.0), (163.4, deck(163.4)), (37.0, deck(37))]
    dk = geo.prism("deck", q, "x", -W / 2 + 0.7, W / 2 - 0.7, m["deckblack"], 0.5, 1)
    wells = [((0, 0), (7.5, 1)), ((10, 0), (15, 1)), ((0, 1), (15, 3.98)), ((0, 3.98), (15, 5)), ((2.25, 4.9), (13.25, 6)), ((15.75, 0), (19.75, 4)), ((16.3, 3.9), (19.3, 6))]
    for (a, b), (c, d) in wells:
        x0, x1, y1, y0 = X0 + a * U - 0.7, X0 + c * U + 0.7, ROW0 - b * U + 0.7, ROW0 - d * U - 0.7
        t = geo.prism("t", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", -3.4, 9, None)
        geo.cut(dk, [onto(t)], m["void"])
    # raised panel between F5 and SELECT
    parts = [ob, dk, onto(geo.box("blank", (2.46 * U, 17.4, 2.0), (X0 + 8.75 * U, ROW0 - U / 2 - 0.3, -0.4), m["deckblack"], 0.5, 1))]
    up = (0, 1, BAND)
    y, z = 171.4, band(171.4) + 0.1
    for n, x in (("philips_kb", X0 + 13.9), ("shield", X0 + 138.0), ("jigsaw", X0 + 366.8), ("newmedia", X0 + 354.4)):
        dy = {"jigsaw": 2.6, "newmedia": -3.6}.get(n, 0)
        parts.append(cm.put(m, p, n, (x, y + dy, z + dy * BAND), (1, 0, 0), up, {"shield": 0.92, "philips_kb": 1.0, "jigsaw": 0.92}.get(n, 0.95)))
    # lamp window in the palm rest's groove
    parts.append(geo.box("lampcaps", (2.0, 3.6, 0.4), (X0 + 53.4, 29.6, deck(29.6) + 0.62), m["capslens"], 0))
    return parts + underside(m)


CH = 9.6  # depth of the cord channel


def turn(rad, x, y, k=24):
    return [(x + rad * math.cos(2 * math.pi * i / k), y + rad * math.sin(2 * math.pi * i / k)) for i in range(k)]


def pad(name, rad, x, y, z, mat, k=24):
    """Round pad under a shell: its face at z and its rim; the end inside the shell stays open."""
    return geo.loft(name, [geo.xy(turn(rad, x, y, k), z), geo.xy(turn(rad, x, y, k), 0.3)], mat, True, False)


def underside(m):
    """What is under the keyboard: feet, screws, cover over the electronics, cord hook and outlet. x as seen from above."""
    pin = lambda n, rad, x, y, z0, z1, mat, k=12: geo.cylinder(n, rad, z0, z1, "z", m[mat], (x, y), k, 0)  # noqa: E731
    flat = lambda n, rad, x, y, z, mat, k: geo.face(n, geo.xy(turn(rad, x, y, k), z), (0, 0, -1), m[mat])  # noqa: E731
    out = []
    for x, y, q in ((183, 145.8, 8.6), (-183, 145.8, 8.6), (181, 23.2, 7.2), (-181, 23.2, 7.2)):
        out += [flat("footring", q + 0.6, x, y, -0.06, "void", 24), pad("foot", q, x, y, -1.2, m["front"])]
    for x, y, z in ((173.5, 175, CH), (0, 175, CH), (-157, 175, CH), (167, 11.4, 0), (0, 11, 0), (-165.6, 11.6, 0)):
        out += [flat("well", 3.8, x, y, z - 0.08, "void", 14), pin("kbscrew", 2.7, x, y, z - 0.3, z + 0.4, "gold", 12)]
    out += [flat("hole", 2.6, x, 46, -0.08, "void", 16) for x in (190.0, -190.6)]
    out.append(pad("gate", 6.4, 0, 85.6, -0.15, m["front"]))
    hole = lambda x, y, w, h, z=0.0: geo.box("hole", (w, h, 0.4), (x, y, z - 0.08), m["void"], 0)  # noqa: E731
    out += [hole(x, 19.8, 4.6, 5.8) for x in (67.7, 41.6, -125.0, -150.4)]
    out += [hole(123.6, 88, 126.6, 65.6), geo.prism("hatch", geo.rrect(125, 64, 3, 2, 123.6, 88), "z", -0.8, 0.4, m["front"], 0.3, 1)]
    out += [hole(x, y, 7.4, 3.8, -0.8) for x, y in ((170, 110.8), (79, 110.8), (175, 62.2), (72, 62.2))]
    out += [hole(147, 180, 7.4, 1.8, CH - 1.4), geo.box("hook", (6.4, 1.6, 7.6), (147, 177.2, CH - 7.4), m["front"], 0.4, 1),
            geo.box("hook", (6.4, 11, 1.6), (147, 172.4, CH - 8.8), m["front"], 0.6, 1)]  # fmt: skip
    out.append(geo.box("outlet", (17, 11, 5.4), (-172.6, 172.6, CH - 4.6), m["rubber"], 0.5, 1))
    return out


# --- mouse ----------------------------------------------------------------------

MW, MD = 62.0, 112.0
SEAM = 4.4  # joint of the two shells
CREST, FALL = (31.0, 27.8), (98.0, 17.0)
RELIEF = 15.0  # length of the strain relief


def mouse(m, p):
    """Philips NMS 1140: high crest a third of the way up, falling to both ends; two black buttons, cord out
    of the far end. y = 0 the wrist end; the cord leaves at y = MD."""
    low = [(0.0, 0.4), (0.4, 0.0), (MD - 0.4, 0.0), (MD, 0.4), (MD, SEAM - 0.3), (0.0, SEAM - 0.3)]
    prof = [(0.3, 2.0), (0.5, SEAM), (3.2, 16.4), (4.4, 17.6), (CREST[0] - 2, CREST[1] - 0.5), CREST, FALL, (107.0, 13.6), (MD - 0.6, 10.4), (MD - 0.3, 9.0), (MD - 0.3, 2.0)]
    out = []
    for name, q, mat, w in (("mouselow", low, "front", MW), ("mouseseam", [(0.2, 3), (0.2, SEAM + 0.2), (MD - 0.15, SEAM + 0.2), (MD - 0.15, 3)], "void", MW - 0.3), ("mouse", prof, "front", MW - 0.6)):
        ob = geo.prism(name, q, "x", -w / 2, w / 2, m[mat])
        for v in ob.data.vertices:  # sides lean in towards the top
            v.co.x *= 1 - 0.07 * max(0, v.co.z - SEAM) / 22
        if name == "mouse":
            geo.bevel(ob, 1.5, 2, 24)
        out.append(ob)
    lean = (FALL[1] - CREST[1]) / (FALL[0] - CREST[0])
    z = lambda y: CREST[1] + (y - CREST[0]) * lean  # noqa: E731
    for x in (-14.4, 14.4):
        rim = geo.rrect(23.2, 40, 2.0, 2, x, 72.8)
        out.append(geo.loft("mousewell", [geo.xy(rim, lambda a, b: z(b) - 1), geo.xy(rim, lambda a, b: z(b) + 0.2)], m["void"]))
        q = geo.rrect(22.2, 39, 1.6, 2, x, 72.8)
        out.append(geo.loft("mousebutton", [geo.xy(q, lambda a, b: z(b) - 1), geo.xy(q, lambda a, b: z(b) + 1.5), geo.xy(geo.rrect(21.2, 38, 1.4, 2, x, 72.8), lambda a, b: z(b) + 2.0)], m["plate"]))
    up = Vector((0, CREST[0] - 2 - 4.4, CREST[1] - 0.5 - 17.6)).normalized()
    y = 8.2
    out.append(cm.put(m, p, "msx_mouse", (0, y - 0.06, 17.6 + (y - 4.4) * up.z / up.y + 0.14), (1, 0, 0), up))
    up = Vector((0, 2.7, 16.4 - SEAM)).normalized()
    zt = 7.6
    out.append(cm.put(m, p, "philips_mouse", (0, 0.5 + (zt - SEAM) * up.y / up.z - 0.14, zt), (1, 0, 0), up))
    st = [geo.xz(geo.rrect(w, h, 1.2, 1, 0, 6.2), MD + d) for w, h, d in relief()]
    out.append(geo.loft("mouserelief", st, m["black"]))
    return out + mouse_below(m, p)


def relief():
    """Flat ribbed strain relief: (width, height, distance from the shell)."""
    out = [(9.6, 8.0, -2), (9.6, 8.0, 2.4)]
    for i in range(5):
        w, a = 9.4 - 0.35 * i, 2.5 + 2.5 * i
        out += [(5.4, 6.0, a), (5.4, 6.0, a + 1.2), (w, 7.8 - 0.3 * i, a + 1.25), (w, 7.8 - 0.3 * i, a + 2.4)]
    return out


def mouse_below(m, p):
    """Underside: four white glide pads, two screws, type label, ball in its turning ring. x as seen from above."""
    disc = lambda n, rad, x, y, z, mat, k=24: geo.face(n, geo.xy(turn(rad, x, y, k), z), (0, 0, -1), m[mat])  # noqa: E731
    out = [disc("padring", 6.0, x, y, -0.05, "void") for x in (-23.4, 23.4) for y in (14.3, 87.6)]
    out += [pad("pad", 5.5, x, y, -0.6, m["white"]) for x in (-23.4, 23.4) for y in (14.3, 87.6)]
    out += [disc("well", 3.4, x, 99.8, -0.06, "void", 18) for x in (-23.2, 23.2)] + [disc("mousescrew", 2.3, x, 99.8, -0.12, "steel", 16) for x in (-23.2, 23.2)]
    out += [disc("ring", 17.2, -1.4, 24.6, -0.05, "void", 40), disc("ring", 16.4, -1.4, 24.6, -0.15, "front", 40), disc("ring", 7.7, -1.4, 24.6, -0.2, "void", 24)]
    ball = lambda q, z: geo.xy([(-1.4 + q * math.cos(math.pi * i / 12), 24.6 + q * math.sin(math.pi * i / 12)) for i in range(24)], z)  # noqa: E731
    out.append(geo.loft("ball", [ball(6.6, -0.15), ball(5.2, -0.4), ball(2.8, -0.55)], m["bone"], False, True))
    out.append(cm.put(m, p, "mouse_label", (0.6, 67.8, -0.12), (-1, 0, 0), (0, 1, 0), 1.0, "prints"))
    return out


def far(m):
    c = m["front"]
    k = m["key"]
    body = geo.prism("f", [(0, 1), (0, 11), (3, 13.4), (37, deck(37) + 0.4), (163, deck(163)), (D, 39), (D, 1)], "x", -W / 2, W / 2, c)
    for q in (-1, 1):  # front edge falling back, round corners
        x = q * W / 2
        geo.cut(body, [geo.prism("t", [(q * 134, 0), (q * 134, -9), (x + q, -9), (x + q, 17), (x, 17), (x - q * 6, 9.6), (x - q * 11, 7.5)], "z", -5, 60, None)], c)
    out = [body]
    for x0, y0, x1, y1 in ((0, 0, 7.5, 1), (10, 0, 15, 1), (0, 1, 15, 5), (2.25, 5, 13.25, 6), (15.75, 0, 19.75, 4), (16.3, 4, 19.3, 6)):
        a, b, e, d = X0 + x0 * U, X0 + x1 * U, ROW0 - y0 * U, ROW0 - y1 * U
        pts = [(a, d), (b, d), (b, e), (a, e)]
        tp = [(a + 3, d + 4), (b - 3, d + 4), (b - 3, e - 1.5), (a + 3, e - 1.5)]
        out.append(onto(geo.loft("f", [geo.xy(pts, -1), geo.xy(tp, 9.4)], k)))
    return out


def far_mouse(m):
    return [geo.prism("f", [(0, 0), (0, 6), (3, 17), CREST, FALL, (MD, 10), (MD, 0)], "x", -MW / 2, MW / 2, m["front"])]
