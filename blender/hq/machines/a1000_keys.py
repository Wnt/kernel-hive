"""Amiga 1000 keyboard, German version: caps on a 19.05 mm pitch in three sunk wells, two shells.
Frame: x = 0 the middle, y = 0 the front edge, z = 0 the desk. The key plane (x, s, height) leans back
by SLOPE. Sources: a1000.sources.md."""

import math

import geo
from commodore import plate
from machines.a1000_art import GREY, WHITE

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, D = 412.0, 160.0
FRONT_Z, REAR_Z, JOINT = 18.5, 23.5, 10.5  # low enough for its keys to pass under the case
SLOPE = (REAR_Z - FRONT_Z) / D
U = 19.05
X0, S5 = -192.7, 22.3  # left edge of the main block; middle of the lowest row
XPAD = 136.4
SIDE, FRONT, BACK = 3.1, 4.4, 1.5  # how far the top stands inside the foot of a cap
SKIRT, TOP = -5.0, 9.4
SCULPT = {0: (1.2, 6), 1: (0.9, 5), 2: (0.4, 2.5), 3: (0.0, 0), 4: (0.1, -2.5), 5: (0.3, -4)}
RET = "return"
CORD = (-109.0, D, 8.6)  # middle of the modular socket for the cord


def letter(c):
    return [("t", 1.1, 5.0, 3.6, c)]


def pair(a, b):
    return [("t", 2.6, 4.3, 3.1, a), ("t", 2.6, 10.9, 3.3, b)]


def small(c, x=1.2):
    return [("t", x, 4.0, 2.1, c)]


def key_list():
    out = []

    def add(row, u, ents, x0=X0, **kw):
        for w, top, *tone in ents:
            out.append({"x": x0 + u * U, "s": S5 + (5 - row) * U - U / 2, "w": w * U, "h": U, "row": row, "top": top, "bg": GREY if tone else WHITE, **kw})
            u += w

    add(0, 0, [(1, small("ESC"), 1)])
    for u, n in ((1.5, 1), (8.25, 6)):
        add(0, u, [(1.25, [("t", 1.2, 5.0, 3.6, f"F{i}")], 1) for i in range(n, n + 5)])
    add(0, 15, [(1, small("DEL", 5.0), 1)])
    num = [("!", "1"), ('"', "2"), ("§", "3"), ("$", "4"), ("%", "5"), ("&", "6"), ("/", "7"), ("(", "8"), (")", "9"), ("=", "0"), ("?", "ß"), ("`", "´"), ("|", "\\")]
    add(1, 0, [(1.25, pair("]", "[")), *((1, pair(*p)) for p in num), (1.75, [("arrow", 14.4, 3.4, 10.0, "l")])])
    tab = [("line", 0, 0, 0.42, [(1.3, 2.2), (1.3, 5.2)]), ("arrow", 12.0, 3.7, 10.4, "l"), ("line", 0, 0, 0.42, [(12.4, 6.6), (12.4, 9.6)]), ("arrow", 1.6, 8.1, 10.4, "r")]
    add(2, 0, [(1.75, tab), *((1, letter(c)) for c in "QWERTZUIOPÜ"), (1, pair("*", "+"))])
    add(2, 15, [(1, small("HELP", 3.4))])
    caps_ = [("t", 1.0, 6.9, 2.1, "CAPS"), ("t", 1.0, 9.8, 2.1, "LOCK")]
    add(3, 0, [(1, small("CTRL", 1.0)), (1, caps_), *((1, letter(c)) for c in "ASDFGHJKLÖÄ"), (1, pair("'", "#"))])
    add(3, 14, [(1, [("line", 0, 0, 0.45, [(12.0, 4.2), (12.0, 8.0), (6, 8.0)]), ("arrow", 9, 8.0, 6.2, "l")])], kind=RET)
    out[-1]["h"] = 2 * U
    add(3, 15, [(1, [("arrow", 6.0, 7.2, 5.6, "u")])])
    add(4, 0, [(1.5, [("shift", 3.4, 2.0, 0, None)]), (1, pair(">", "<")), *((1, letter(c)) for c in "YXCVBNM"), (1, pair(";", ",")), (1, pair(":", ".")), (1, pair("_", "–")),
               (2, [("shift", 5.6, 2.0, 0, None)]), (1, [("arrow", 9.6, 4.0, 5.8, "l")]), (1, [("arrow", 4.4, 4.0, 5.8, "r")])])  # fmt: skip
    add(5, 1.25, [(1.25, small("ALT", 3.4)), (1.25, [("A", 1.8, 6.0, 4.4, 0)]), (7.5, None), (1.25, [("A", 4.0, 6.0, 4.4, 1)]), (1.25, small("ALT", 6.4))])
    add(5, 15, [(1, [("arrow", 6.4, 2.2, 5.6, "d")])])

    def digit(a, b=None):
        return [("t", 3.4, 4.9, 3.3, a), *([("t", 8.2, 4.9, 2.4, b)] if b else [])]

    add(1, 0, [(1, digit("7", "@")), (1, digit("8", "°")), (1, digit("9", "^"))], XPAD)
    add(2, 0, [(1, digit("4", "{")), (1, digit("5", "}")), (1, digit("6", "~"))], XPAD)
    add(3, 0, [(1, digit(c)) for c in "123"], XPAD)
    add(4, 0, [(2, digit("0")), (1, digit("."))], XPAD)
    add(5, 0, [(1, digit("–")), (2, [("t", 5.4, 4.0, 2.2, "ENTER")])], XPAD)
    return out


def size(k):
    return (k["w"] if k.get("kind") != RET else 1.25 * U) - 2 * SIDE, k["h"] - FRONT - BACK


def frame(k):
    """x and s of the lower left corner of the art field, its width and height."""
    w, h = size(k)
    return k["x"] + SIDE - (0.25 * U if k.get("kind") == RET else 0), k["s"] + FRONT, w, h


def foot(k):
    x0, x1, s0, s1 = k["x"], k["x"] + k["w"], k["s"], k["s"] + k["h"]
    if k.get("kind") == RET:  # the upper half is wider, to the left
        m, xm = s0 + U, x0 - 0.25 * U
        return [(x0, s0), (x0, m), (xm, m), (xm, s1), (x1, s1), (x1, s0)], "LFLBRF"
    return [(x0, s0), (x0, s1), (x1, s1), (x1, s0)], "LBRF"


def inset(p, by):
    """Move every edge i (p[i] to p[i+1], clockwise) inwards by by[i]; right angles only."""
    out = []
    n = len(p)
    for i in range(n):
        a, b, c = Vector(p[i - 1]), Vector(p[i]), Vector(p[(i + 1) % n])
        q = b.copy()
        for u, v, d in ((a, b, by[i - 1]), (b, c, by[i])):
            t = (v - u).normalized()
            q += Vector((t.y, -t.x)) * d
        out.append(q)
    return out


def fillet(p, r, n=2):
    out = []
    for i, q in enumerate(p):
        q = Vector(q)
        a, b = (Vector(p[i - 1]) - q).normalized(), (Vector(p[(i + 1) % len(p)]) - q).normalized()
        for j in range(n + 1):
            t = j / n
            out.append((q + a * r) * (1 - t) ** 2 + q * 2 * t * (1 - t) + (q + b * r) * t * t)
    return out


def plane(ob):
    """From the flat key plane to the leaning top of the case."""
    ob.data.transform(geo.Matrix.Translation((0, 0, FRONT_Z)) @ geo.Matrix.Rotation(math.atan(SLOPE), 4, "X"))
    return ob


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, made in zip(key_list(), arts["keys"], strict=True):
        base, kinds = foot(k)
        lift, deg = SCULPT[k["row"]]
        tilt = math.tan(math.radians(deg))
        ax, as_, tw, th = frame(k)
        cx, cy = ax + tw / 2, as_ + th / 2
        bar, wide = k["top"] is None, k["w"] > 1.3 * U or k.get("kind") == RET
        z1, deep = TOP + lift, 0.8

        def ring(t, r, z, dish=0.0, more=0.0, base=base, kinds=kinds, tilt=tilt, cx=cx, cy=cy, tw=tw, th=th, bar=bar, wide=wide):
            to = {"L": SIDE, "R": SIDE, "F": FRONT, "B": BACK}
            pts = inset(base, [0.4 + (to[c] - 0.4) * t + more for c in kinds])
            out = []
            for x, s in fillet(pts, r):
                if bar:
                    zz = z - 1.2 * ((s - cy) / th * 2) ** 2 * (t > 0.7)
                else:
                    off = 0.0 if wide else min(1, (2 * (x - cx) / tw) ** 2)
                    zz = z + (s - cy) * tilt * (t > 0.5) - dish * (1 - off)
                out.append(Vector((x, s, zz)))
            return out

        rings = [ring(0.0, 0.8, SKIRT), ring(0.88, 1.6, z1 - 1.0), ring(1.0, 1.6, z1 - 0.2), ring(1.0, 1.3, z1, 0.05, 0.5), ring(1.0, 0.9, z1, deep, 2.6)]
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])

        def put(f, top, made=made, ax=ax, as_=as_, tw=tw, th=th):
            f.smooth = True
            u0, v0, u1, v1 = made["top"] if top and made["top"] else (*made["blank"], *made["blank"])
            for lp in f.loops:
                a = min(max((lp.vert.co.x - ax) / tw, 0), 1)
                b = min(max((lp.vert.co.y - as_) / th, 0), 1)
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)

        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            for j in range(n):
                q = (j + 1) % n
                put(bm.faces.new((a[j], b[j], b[q], a[q])), i >= 2)
        put(bm.faces.new(list(reversed(vs[-1]))), True)
    me = bpy.data.meshes.new("caps")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(46))
    return [plane(ob)]


def wells(g=1.4):
    """Outlines of the openings in the key plane; `g` is the gap round the caps."""

    def s(row, up):  # upper or lower edge of a row
        return S5 + (5 - row) * U + (U / 2 if up else -U / 2)

    def x(u):
        return X0 + u * U

    a, b, e, f = s(0, True) + g, s(1, True) + g, s(4, False) - g, s(5, False) - g
    p = [(x(0) - g, a), (x(1) + g, a), (x(1) + g, b), (x(1.5) - g, b), (x(1.5) - g, a), (x(7.75) + g, a), (x(7.75) + g, b), (x(8.25) - g, b), (x(8.25) - g, a),
         (x(14.5) + g, a), (x(14.5) + g, b), (x(15) - g, b), (x(15) - g, a), (x(16) + g, a), (x(16) + g, s(4, True) + g), (x(16.5) + g, s(4, True) + g),
         (x(16.5) + g, e), (x(16) + g, e), (x(16) + g, f), (x(15) - g, f), (x(15) - g, e), (x(13.75) + g, e), (x(13.75) + g, f), (x(1.25) - g, f),
         (x(1.25) - g, e), (x(0) - g, e)]  # fmt: skip
    pad = [(XPAD - g, b), (XPAD + 3 * U + g, b), (XPAD + 3 * U + g, f), (XPAD - g, f)]
    return p, pad


def body(m, arts):
    c = m["case"]

    def lp(q, z, k=SLOPE, r=6.0):
        return [Vector((x, y, z + y * k)) for x, y in geo.rrect(W - 2 * q, D - 2 * q, max(r - q, 1.2), 4, 0, D / 2)]

    half, r = SLOPE * 0.5, 4.4
    bow = [lp(r - r * math.cos(a), FRONT_Z - r + r * math.sin(a)) for a in (math.pi / 8, math.pi / 4, math.pi * 3 / 8, math.pi / 2)]
    top = geo.loft("top", [lp(4, JOINT, half), lp(0.5, JOINT, half), lp(0, JOINT + 0.5, half), lp(0, FRONT_Z - r), *bow], c)
    low = geo.loft("low", [lp(3, 2, 0), lp(0.9, 2.8, 0), lp(0, 5, 0), lp(0, JOINT - 1.4, half), lp(0.4, JOINT - 1.0, half), lp(4, JOINT - 1.0, half)], c)
    joint = geo.loft("joint", [lp(1.6, JOINT - 1.4, half), lp(1.6, JOINT + 0.4, half)], m["joint"])
    for p in (top, low, joint):  # socket of the cord, across the joint
        geo.cut(p, [geo.box("s", (13, 28, 10.6), (CORD[0], D, 3.6), None, 0)], m["void"])
    for p in wells():
        geo.cut(top, [plane(geo.prism("s", p, "z", -6.5, 9, None))], m["joint"])
    geo.cut(top, [plane(geo.box("s", (242, 16.6, 6), (-46, 145.8, -1.8), None, 0))], m["strip"])
    x, y = 187.0, 145.0
    geo.cut(top, [plane(geo.box("s", (15.4, 15.4, 6), (x, y, -0.6), None, 0))], m["line"])
    return [top, low, joint, plane(plate(m, arts, "tick", 15, 15, (x, y, -0.45), (1, 0, 0), (0, 1, 0)))]


def under(m, arts):
    """Pads, folded feet in their pockets, screws, rating plate and the mouth of the cord."""
    c = m["case"]
    out = []
    for x in (-161, 161):
        for y in (16.5, 119.5):
            out.append(geo.box("pad", (19, 19, 1.4), (x, y, 0.8), m["strip"], 1.0, 1))
    for s in (-1, 1):
        out.append(geo.box("pocket", (56, 14, 0.4), (s * 174, 146, 1.75), m["joint"], 0))
        out.append(geo.box("foot", (30, 11, 3), (s * 169, 146, 0.9), c, 1.4, 2))
        out.append(geo.cylinder("hinge", 6.4, s * 185 - 6, s * 185 + 6, "x", c, (146, 6.9), 16, 1))
        out.append(geo.cylinder("hole", 1.4, 1.85, 2.5, "z", m["void"], (s * 194, 8), 10))
    for x, y in ((184, 120), (-138, 143), (125, 23), (-180, 23)):
        out.append(geo.cylinder("dip", 5.4, 1.85, 2.4, "z", m["line"], (x, y), 18))
        out.append(geo.cylinder("scr", 2.8, 1.7, 2.4, "z", m["steel"], (x, y), 12))
        for w, d in ((3.4, 0.7), (0.7, 3.4)):
            out.append(geo.decal("cross", w, d, (x, y, 1.66), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))
    out.append(geo.prism("rim", geo.rrect(72, 53, 2.4, 3, -80, 91), "z", 1.93, 3, m["line"]))
    out.append(plate(m, arts, "kbd", 70, 51, (-80, 91, 1.88), (-1, 0, 0), (0, 1, 0)))
    return out


LENS = (X0 + U + SIDE + 1.9, S5 + 2 * U + U / 2 - BACK - 1.8)  # lamp in the CAPS LOCK key


def lens(m):
    return plane(geo.cylinder("caplamp", 1.05, TOP - 1.2, TOP - 0.02, "z", m["caplens"], LENS, 16))


def controls(parts, at):
    """The lamp in the CAPS LOCK key of a placed keyboard."""
    x, s = LENS
    return {"lamp_caps": {"of": "keyboard", "parts": [o for o in parts if o.name.split(".")[0] == "caplamp"], "at": (at[0] + x, at[1] + s, at[2] + FRONT_Z + s * SLOPE + TOP), "on": "#ff3222"}}


def keyboard(m, arts):
    return [*body(m, arts), *under(m, arts), *caps(m, arts), lens(m)]


def far(mat):
    def lp(q, a, b):
        return [Vector((x, y, a + (b - a) * y / D)) for x, y in geo.rrect(W - 2 * q, D - 2 * q, 5, 1, 0, D / 2)]

    out = [geo.loft("f", [lp(1, 1, 1), lp(0, 4, 4), lp(0, FRONT_Z - 4, REAR_Z - 4), lp(4, FRONT_Z, REAR_Z)], mat)]
    y0 = S5 - U / 2
    for u0, u1, s0, s1 in ((0, 16, 1, 5), (1.25, 13.75, 0, 1), (15, 16, 0, 1), (0, 1, 5, 6), (1.5, 7.75, 5, 6), (8.25, 14.5, 5, 6), (15, 16, 5, 6)):
        a, b = X0 + u0 * U + 2, X0 + u1 * U - 2
        out.append(plane(geo.box("f", (b - a, (s1 - s0) * U - 3, TOP), ((a + b) / 2, y0 + (s0 + s1) / 2 * U + 1, 0), mat, 0)))
    out.append(plane(geo.box("f", (3 * U - 4, 5 * U - 3, TOP), (XPAD + 1.5 * U, S5 + 2 * U + 1, 0), mat, 0)))
    return out
