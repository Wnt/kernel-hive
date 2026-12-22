"""Keyboard of the Commodore Plus/4: 66 caps and the space bar, four function keys and the arrow-shaped cursor keys on
their steel plate. Machine frame (mm): x from the middle, y = 0 at the front edge, z = 0 under the case.
Sources: plus4.sources.md."""

import math

import geo
import pipeline as pl

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

U = 19.05
X0, YTOP = -152.4, 121.0  # upper left corner of the key block
SLOPE = math.degrees(math.atan(0.136))
RISE, SKIRT, TH, BACK = 8.0, -2.6, 12.5, 1.5  # cap above the field, its lower edge, depth of the top, how far that sits back
COLORS = {"!1": "Blk\nOrng", '"2': "Wht\nBrn", "#3": "Red\nYl Grn", "$4": "Cyn\nPink", "%5": "Pur\nBl Grn", "&6": "Grn\nL Blu",
          "'7": "Blu\nD Blu", "(8": "Yel\nL Grn", ")9": "Rvs\nOn"}  # fmt: skip
FKEYS = [("F1/F4", -129, -95), ("F2/F5", -90.7, -57.7), ("F3/F6", -53, -20), ("HELP/F7", -15.8, 16.3)]
FH = 6.0
CROSS = (139.0, 42.0)
ARROW = [(0, 0), (7.05, -6.4), (4.7, -8.9), (1.75, -5.9), (1.75, -12.9), (-1.75, -12.9), (-1.75, -5.9), (-4.7, -8.9), (-7.05, -6.4)]


def field(y):
    return 25.3 + (y - 20.6) * 0.136


def key_list():
    out = []

    def row(r, ents):
        x = X0
        for w, top, front, *dx in ents:
            out.append({"x": x, "row": r, "w": w * U, "top": top, "front": front, "dx": dx[0] if dx else 0})
            x += w * U

    row(0, [(1, "Esc", None), *((1, "\n".join(k), f) for k, f in COLORS.items()), (1, "up0", "Rvs\nOff"), (1, "+", "+"), (1, "-", "-"),
            (1, "=", "pi"), (1, "Clear\nHome", None, 1.4), (1, "Inst\nDel", None, 2.6)])  # fmt: skip
    row(1, [(1.5, "Control", None), *((1, c, c) for c in "QWERTYUIOP@£*"), (1.5, "Control", None, 3.4)])
    row(2, [(1, "Run\nStop", None), (1, "Shift\nLock", None), *((1, c, c) for c in "ASDFGHJKL"), (1, "[\n:", None), (1, "]\n;", None), (2, "Return", None, 3.2)])
    row(3, [(1, "C=", None), (1.5, "Shift", None), *((1, c, c) for c in "ZXCVBNM"), (1, "<\n,", "Flash\nOn"), (1, ">\n.", "Flash\nOff"),
            (1, "?\n/", None), (1.5, "Shift", None, 3.0)])  # fmt: skip
    return out


def top_size(w):
    return w - 5.35, TH


def front_size(w):
    return w - 1.0, 11.0


def f_sizes():
    return [(s, x1 - x0, FH) for s, x0, x1 in FKEYS]


def caps(m, arts):
    """In a flat frame: y = 0 at the upper edge of the first row, z = 0 in the key field."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, pic in zip(key_list(), arts["keys"], strict=True):
        cx, cy = k["x"] + k["w"] / 2, -(k["row"] + 0.5) * U
        tw, _ = top_size(k["w"])
        bw, bh = k["w"] - 1.0, U - 1.0
        lift, deg = ((0.6, 4), (0.1, 1.5), (0.0, -1), (0.2, -4))[k["row"]]
        tilt, z1 = math.tan(math.radians(deg)), RISE + lift
        dish = 0.9 if k["w"] < 1.2 * U else 0.6

        def ring(w, h, r, z, dy, d=0.0, slope=0.0, cx=cx, cy=cy, tw=tw):
            return [Vector((cx + px, cy + dy + py, z + py * slope - d * (1 - min(1, (2 * px / tw) ** 2)))) for px, py in geo.rrect(w, h, r, 3)]

        rings = [
            ring(bw, bh, 1.0, SKIRT, 0),
            ring(tw + 1.4, TH + 1.2, 2.6, z1 - 1.1, BACK, 0, tilt),
            ring(tw + 0.4, TH + 0.3, 2.4, z1 - 0.25, BACK, 0, tilt),
            ring(tw - 0.6, TH - 0.7, 2.2, z1, BACK, 0.03, tilt),
            ring(tw * 0.56, TH - 2.4, 1.8, z1, BACK, dish, tilt),
        ]
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n, fw = len(vs[0]), front_size(k["w"])[0]

        def spread(f, rect, s, t):
            u0, v0, u1, v1 = rect
            for lp in f.loops:
                a, b = (min(max(q(lp.vert.co), 0), 1) for q in (s, t))
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)

        def crown(f, cx=cx, cy=cy, tw=tw, pic=pic):
            spread(f, pic["top"], lambda p: (p.x - cx) / tw + 0.5, lambda p: (p.y - cy - BACK) / TH + 0.5)

        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            for j in range(n):
                q = (j + 1) % n
                f = bm.faces.new((a[j], a[q], b[q], b[j]))
                f.smooth = True
                if pic["front"] and i == 0 and j == n - 1:
                    lo, hi = SKIRT, vs[1][0].co.z
                    spread(f, pic["front"], lambda p, cx=cx, fw=fw: (p.x - cx) / fw + 0.5, lambda p, lo=lo, hi=hi: (p.z - lo) / (hi - lo))
                elif i >= 2:
                    crown(f)
                else:
                    for lp in f.loops:
                        lp[lay].uv = arts["blank"]
        f = bm.faces.new(vs[-1])
        f.smooth = True
        crown(f)
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(60))
    return ob


def plain(ob, uv):
    for d in pl.layer(ob.data, "art").data:
        d.uv = uv
    return ob


def topless(ob):
    """Drop the faces that look down: they would share the top's place in the planar shadow map."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def spacebar(m, blank):
    x0, x1, yc = X0 + 3.5 * U + 0.5, X0 + 12.5 * U - 0.5, -4.5 * U
    prof = [(-9, SKIRT), (-5.6, 5.9), (-4.9, 6.9), (-3.4, 7.4), (0.5, 7.7), (4.6, 7.6), (6.4, 7.0), (7.2, 5.8), (9, SKIRT)]
    rows = []
    for x, i in ((0, 1.2), (0.5, 0.3), (1.4, 0)):
        rows.append((x0 + x, 1, i))
    rows += [(x1 - (x - x0), -1, i) for x, _, i in reversed(rows)]
    loops = [[Vector((x + s * (z - SKIRT) * 0.2, yc + y * (1 - i / 9), z - i * (z > 0))) for y, z in prof] for x, s, i in rows]
    ob = plain(topless(geo.loft("space", loops, m["key"])), blank)
    geo.shade(ob, math.radians(40))
    return ob


def openings(gap=0.9):
    """Outline of the hole in the case for the main block, in plan."""
    right = [X0 + n * U + gap for n in (16, 16, 15, 14)]
    s0, s1 = X0 + 3.5 * U - gap, X0 + 12.5 * U + gap
    y = [YTOP - r * U * math.cos(math.radians(SLOPE)) for r in range(6)]
    return [(X0 - gap, y[0] + gap), (right[0], y[0] + gap), (right[0], y[2] - gap), (right[2], y[2] - gap), (right[2], y[3] - gap), (right[3], y[3] - gap),
            (right[3], y[4] - gap), (s1, y[4] - gap), (s1, y[5] - gap), (s0, y[5] - gap), (s0, y[4] - gap), (X0 - gap, y[4] - gap)]  # fmt: skip


def arrows(gap=0.0):
    """Outlines of the four cursor keys in plan; with `gap` the holes round them."""
    pts = [Vector(p) for p in ARROW]
    if gap:
        out = []
        for i, p in enumerate(pts):
            a, b = (p - pts[i - 1]).normalized(), (pts[(i + 1) % len(pts)] - p).normalized()
            na, nb = Vector((a.y, -a.x)), Vector((b.y, -b.x))
            k = (na + nb).normalized()
            out.append(p - k * gap / max(k.dot(na), 0.35))
        pts = out
    res = []
    for q in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]
        res.append([(CROSS[0] + p.x * c - (p.y + 17) * s, CROSS[1] + p.x * s + (p.y + 17) * c) for p in pts])
    return res


def bevel_frame(t):
    """Point (y, z) at the part `t` of the slope in front of the raised deck, where the function keys sit."""
    return 130 + 11 * t, 40.2 + 8.8 * t


def fkeys(m, arts):
    out = []
    y, z = bevel_frame(0.32)
    lean = math.degrees(math.atan2(8.8, 11))
    for (_, x0, x1), rect in zip(FKEYS, arts["fkeys"], strict=True):
        w = x1 - x0
        ob = plain(topless(geo.loft("fkey", [geo.xy(geo.rrect(w - i, FH - i, 0.5, 1), h) for i, h in ((0, -5), (0, 2.9), (0.9, 3.4))], m["fkey"])), arts["fblank"])
        top = geo.decal("ftop", w - 0.9, FH - 0.9, (0, 0, 3.42), (1, 0, 0), (0, 1, 0), m["fkey"], rect)
        for o in (ob, top):
            out.append(geo.move(o, ((x0 + x1) / 2, y, z), (lean, 0, 0)))
    return out


def keyboard(m, arts):
    flat = [caps(m, arts), spacebar(m, arts["blank"])]
    # the steel plate that carries the switches; black on top, bare below
    plate = geo.box("kbplate", (318, 118.8, 1.0), (0, -56.4, -14), m["dark"], 0)
    under = geo.face("kbunder", [Vector((x, y, -14.05)) for x, y in ((-158.6, -115.4), (158.6, -115.4), (158.6, 2.6), (-158.6, 2.6))], (0, 0, -1), m["zinc"])
    # its turned-up rim hides the undersides of the keys from below
    rim = [geo.face("kbrim", [Vector(a + (-13.5,)), Vector(b + (-13.5,)), Vector(b + (-5.5,)), Vector(a + (-5.5,))], n, m["dark"])
           for a, b, n in (((-156.8, -108.0), (156.8, -108.0), (0, -1, 0)), ((156.8, -108.0), (156.8, 2.0), (1, 0, 0)), ((-156.8, -108.0), (-156.8, 2.0), (-1, 0, 0)))]
    flat += [plate, under, *rim]
    for ob in flat:
        geo.move(ob, (0, YTOP, field(YTOP)), (SLOPE, 0, 0))
    out = flat + fkeys(m, arts)
    for p in arrows():
        rings = []
        cx, cy = sum(x for x, _ in p) / 9, sum(y for _, y in p) / 9
        for k, h in ((1.0, -4), (1.0, 3.5), (0.93, 4.1)):
            rings.append([Vector((cx + (x - cx) * k, cy + (y - cy) * k, field(cy + (y - cy) * k) + h)) for x, y in p])
        out.append(plain(topless(geo.loft("arrow", rings, m["key"])), arts["fblank"]))
    return out
