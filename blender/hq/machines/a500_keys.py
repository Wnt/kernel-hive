"""Amiga 500 keyboard, US layout: 94 caps on a 19.05 mm pitch, lying in the sloping key panel."""

import math

import geo
from machines.a500_art import GREY, WHITE
from machines.a500_case import FROW, ROW0, U, X0, XDEL, XF1, XF6, XPAD, offset, tilted

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

SIDE, FRONT, BACK = 2.9, 4.4, 1.3  # how far the top stands inside the cap's foot
SKIRT, TOP = -4.6, 8.6
#        lift, tilt in degrees: Esc row, number row, Q, A, Z, space bar
SCULPT = {-1: (0.8, 5), 0: (0.5, 4), 1: (0.2, 2), 2: (0.0, 0), 3: (0.1, -2.5), 4: (0.3, -5)}
RET = "ret"


def key_list():
    """Each key: x, s (left and lower edge on the panel, mm), w, h, row, top, front, bg."""
    out = []

    def add(x, row, ents, s=None, **kw):
        s = ROW0 - row * U - U / 2 if s is None else s
        for w, top, tone, *more in ents:
            k = {"x": x, "s": s, "w": w * U, "h": U, "row": row, "top": top, "bg": GREY if tone else WHITE, **kw}
            if more:
                k["front"] = more[0]
            out.append(k)
            x += w * U

    f = FROW - U / 2
    add(X0, -1, [(1, "Esc", 1)], f)
    add(XF1, -1, [(1.25, f"F{i}", 1) for i in range(1, 6)], f)
    add(XF6, -1, [(1.25, f"F{i}", 1) for i in range(6, 11)], f)
    num = ["!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "\u2014\n\u2013", "+\n=", "\u00a6\n\\"]
    add(X0, 0, [(1.5, "~\n`", 1), *((1, c, 0) for c in num), (1, "bksp", 1)])
    add(X0, 1, [(2, "tab", 1), *((1, c, 0) for c in "QWERTYUIOP"), (1, "{\n[", 0), (1, "}\n]", 0)])
    add(X0, 2, [(1.25, "Ctrl", 1), (1, "caps", 1), *((1, c, 0) for c in "ASDFGHJKL"), (1, ":\n;", 0), (1, '"\n\u2032', 0)])
    add(X0 + 13.25 * U, 2, [(2.25, RET, 1)])
    out[-1]["h"] = 2 * U
    add(X0, 3, [(2.75, "shift", 1), *((1, c, 0) for c in "ZXCVBNM"), (1, "<\n,", 0), (1, ">\n.", 0), (1, "?\n/", 0), (2.75, "shift", 1)])
    add(X0 + 0.75 * U, 4, [(1.25, "Alt", 1), (1.25, "amiL", 1), (9, None, 0), (1.25, "amiR", 1), (1.25, "Alt", 1)])
    add(XDEL, 0, [(1.5, "Del", 1), (1.5, "Help", 1)])
    add(XDEL + U, 2, [(1, "up", 0)])
    add(XDEL, 3, [(1, "left", 0), (1, "down", 0), (1, "right", 0)])
    add(XPAD, 0, [(1, "(", 1, "NumL"), (1, ")", 1, "ScrL"), (1, "/", 1), (1, "*", 1, "PrtSc")], pad=True)
    add(XPAD, 1, [(1, "7", 0, "Home"), (1, "8", 0, "up"), (1, "9", 0, "Pg Up"), (1, "\u2013", 1)], pad=True)
    add(XPAD, 2, [(1, "4", 0, "left"), (1, "5", 0), (1, "6", 0, "right"), (1, "+", 1)], pad=True)
    add(XPAD, 3, [(1, "1", 0, "End"), (1, "2", 0, "down"), (1, "3", 0, "Pg Dn")], pad=True)
    add(XPAD, 4, [(2, "0", 0, "Ins"), (1, ".", 0, "Del")], pad=True)
    add(XPAD + 3 * U, 4, [(1, "Enter", 1)])
    out[-1]["h"] = 2 * U
    return out


def size(k):
    return k["w"] - 2 * SIDE, k["h"] - FRONT - BACK


def foot(k):
    """Outline of the cap on the panel, clockwise, with the kind of each edge."""
    x0, x1, s0, s1 = k["x"], k["x"] + k["w"], k["s"], k["s"] + k["h"]
    if k["top"] == RET:  # narrow above, wide below
        m, xm = s0 + U, x0 + 0.75 * U
        return [(x0, s0), (x0, m), (xm, m), (xm, s1), (x1, s1), (x1, s0)], "LBLBRF"
    return [(x0, s0), (x0, s1), (x1, s1), (x1, s0)], "LBRF"


def fillet(p, r, n=2):
    out = []
    for i, q in enumerate(p):
        q = Vector(q)
        a, b = (Vector(p[i - 1]) - q).normalized(), (Vector(p[(i + 1) % len(p)]) - q).normalized()
        s, e = q + a * r, q + b * r
        for j in range(n + 1):
            t = j / n
            out.append((s * (1 - t) ** 2 + q * 2 * t * (1 - t) + e * t * t)[:])
    return out


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    extra = []
    for k, art in zip(key_list(), arts["keys"], strict=True):
        base, kinds = foot(k)
        lift, deg = SCULPT[k["row"]]
        tilt = math.tan(math.radians(deg))
        tw, th = size(k)
        cx, cy = k["x"] + k["w"] / 2, k["s"] + FRONT + th / 2
        z1 = TOP + lift
        bar = k["top"] is None
        deep = 1.7 if k["top"] in ("F", "J") else 0.75
        wide = k["w"] > 1.3 * U

        def ring(t, r, z, dish=0.0, more=0.0, base=base, kinds=kinds, tilt=tilt, cx=cx, cy=cy, tw=tw, th=th, bar=bar, wide=wide):
            inset = {"L": SIDE, "R": SIDE, "F": FRONT, "B": BACK}
            pts = offset(base, [0.45 + (inset[c] - 0.45) * t + more for c in kinds])
            out = []
            for x, s in fillet(pts, r):
                if bar:
                    zz = z - 1.5 * ((s - cy) / th * 2) ** 2 * (t > 0.7)
                else:
                    off = 0.0 if wide else min(1, (2 * (x - cx) / tw) ** 2)
                    zz = z + (s - cy) * tilt * (t > 0.5) - dish * (1 - off)
                out.append(Vector((x, s, zz)))
            return out

        rings = [ring(0.03, 0.9, SKIRT), ring(0.86, 2.0, z1 - 1.3), ring(1.0, 2.0, z1 - 0.3),
                 ring(1.0, 1.8, z1, 0.03, 0.55), ring(1.0, 1.3, z1, deep * 0.8, 1.9), ring(1.0, 0.8, z1, deep, 3.6)]  # fmt: skip
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])

        def put(f, top, art=art, cx=cx, cy=cy, tw=tw, th=th):
            f.smooth = True
            u0, v0, u1, v1 = art["top"] if top and art["top"] else (*art["blank"], *art["blank"])
            for lp in f.loops:
                a = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
                b = min(max((lp.vert.co.y - cy) / th + 0.5, 0), 1)
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)

        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            for j in range(n):
                q = (j + 1) % n
                put(bm.faces.new((a[j], b[j], b[q], a[q])), i >= 2)
        put(bm.faces.new(list(reversed(vs[-1]))), True)
        if art["front"]:
            extra.append((k, art["front"], vs[1][0].co.z))
    me = bpy.data.meshes.new("caps")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(48))
    out = [ob]
    for k, rect, z in extra:  # legends on the front faces of the keypad
        lo = Vector((0, k["s"] + 0.57, SKIRT))
        hi = Vector((0, k["s"] + 0.45 + (FRONT - 0.45) * 0.86, z))
        up = (hi - lo).normalized()
        at = lo + (hi - lo) * 0.72 + Vector((0, -up.z, up.y)) * 0.08
        at.x = k["x"] + k["w"] / 2
        out.append(geo.decal("caps_front", 11.8, 4.05, at, (1, 0, 0), up, m["decal"], rect))
    return [tilted(o) for o in out]


def plate(m):
    """The keyboard's own black frame, seen between the caps."""
    a = geo.box("keyplate", (306, 132, 1.4), (-77.5, 84, -6.4), m["black"], 0)
    b = geo.box("keyplate", (154, 105, 1.4), (152.6, 70, -6.4), m["black"], 0)
    return [tilted(a), tilted(b)]
