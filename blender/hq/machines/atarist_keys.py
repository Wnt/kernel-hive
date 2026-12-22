"""Keyboard of the Atari 1040STF, US layout: 94 sculpted caps on the sloping deck and the ten
slanted function keys of the strip. Coordinates of atarist_case.py."""

import math

import geo
import pipeline as pl
from machines.atarist_case import MAIN, SLANT, deck, fkey_x, quads, strip

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

U = 19.05
X0, TOP = -222.4, 110.7  # left edge of Esc, upper edge of the number row
SKIRT, HEIGHT, BACK = -5.0, 7.4, 0.7
SCULPT = ((1.5, 7), (0.7, 5), (0.0, 2), (0.0, -2), (0.4, -5))


def key_list():
    """x: left edge in mm, row 0 on top; w and h in mm."""
    out = []

    def row(r, x, ents):
        for e in ents:
            label, w, h = (*e, 1)[:3] if isinstance(e, tuple) else (e, 1, 1)
            if label is not None:
                out.append({"x": x, "row": r, "w": w * U, "h": h * U, "label": label})
            x += w * U

    two = lambda s: [f"|2|{a}" for a in s.split()]  # noqa: E731
    row(0, X0, ["Esc", *two("!1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 —- += ~`"), ("Backspace", 1.5)])
    row(1, X0, [("Tab", 1.5), *"QWERTYUIOP", *two("{[ }]"), (None, 1), "Delete"])
    row(2, X0, [("Control", 1.75), *"ASDFGHJKL", *two(":; \"'"), (None, 1.75), "|2||\\"])
    row(3, X0, [("Shift", 2.25), *"ZXCVBNM", *two("<, >. ?/"), ("Shift", 1.5)])
    row(4, X0 + 1.25 * U, [("Alternate", 1.5), ("", 9), ("CapsLock", 1.5)])
    row(0, 81.6, [("Help", 1.5), ("Undo", 1.5)])
    row(1, 81.6, ["Insert", "up", "Clr\nHome"])
    row(2, 81.6, ["left", "down", "right"])
    for r, s in enumerate(("()/*", "789-", "456+", "123")):
        row(r, 145.6, list(s.replace("-", "–")))
    row(3, 145.6 + 3 * U, [("Enter", 1, 2)])
    row(4, 145.6, [("0", 2), "."])
    out.append({"x": X0 + 12.75 * U, "row": 1, "w": 1.75 * U, "h": 2 * U, "label": "@Return"})
    return out


def top_size(k):
    return k["w"] - 3.7, k["h"] - 4.9


def _outline(k, d, r, seg):
    """Cap outline about its middle, d mm inside the full pitch on every side."""
    w, h = k["w"] - 2 * d, k["h"] - 2 * d
    if k["label"] != "@Return":
        return geo.rrect(w, h, r, seg)
    from machines.atarist_case import soft

    x0, x1, xm = -w / 2, w / 2, k["w"] / 2 - U + d
    ym = -d
    return soft([(x0, -h / 2), (x1, -h / 2), (x1, h / 2), (xm, h / 2), (xm, ym), (x0, ym)], (r,) * 6, seg)


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, rect in zip(key_list(), arts["keys"], strict=True):
        cx, cs = k["x"] + k["w"] / 2, TOP - k["row"] * U - k["h"] / 2
        tw, th = top_size(k)
        lift, tilt = SCULPT[k["row"]]
        ell = k["label"] == "@Return"
        if k["h"] > U * 1.5:
            lift, tilt = (0.2, 0) if ell else (0.1, -2)
        tan = math.tan(math.radians(tilt))
        dish = 0.0 if ell else 0.55

        def ring(d, r, n, back, bowl=0.0, sloped=True, k=k, cx=cx, cs=cs, tan=tan, tw=tw):
            out = []
            for px, py in _outline(k, d, r, 2):
                z = n + (py * tan if sloped else 0) - bowl * (1 - min(1, (2 * px / tw) ** 2))
                out.append(deck(cx + px, cs + back + py, z))
            return out

        z1 = HEIGHT + lift
        rings = [ring(0.45, 0.8, SKIRT, 0, sloped=False), ring(1.75, 1.9, z1 - 0.8, BACK), ring(2.25, 1.8, z1, BACK, 0.02)]
        if not ell:
            rings.append(ring(3.3, 1.5, z1, BACK, dish))
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])
        faces = []
        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            faces += [(bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])), i >= 1) for j in range(n)]
        faces.append((bm.faces.new(vs[-1]), True))
        u0, v0, u1, v1 = rect
        mid = deck(cx, cs + BACK, 0)
        from machines.atarist_case import COS, SIN

        for f, top in faces:
            f.smooth = True
            for lp in f.loops:
                p = lp.vert.co - mid
                if top:
                    s = min(max(p.x / tw + 0.5, 0.0), 1.0)
                    t = min(max((p.y * COS + p.z * SIN) / th + 0.5, 0.0), 1.0)
                    lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
                else:
                    lp[lay].uv = arts["blank"]
    me = bpy.data.meshes.new("caps")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(45))
    return ob


def plate(m):
    """The metal plate one sees between the caps, one piece for each opening."""
    r = lambda x0, x1, s0, s1: [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]  # noqa: E731
    out = []
    for pts in (MAIN, r(80.6, 139.4, 53, 112), r(144.6, 222.8, 14.2, 112)):
        ob = quads("keyplate", [[deck(x, s, -4.6) for x, s in pts]], m["galv"])
        if ob.data.polygons[0].normal.z < 0:
            ob.data.flip_normals()
        out.append(ob)
    return out


def fkeys(m, arts, mark):
    out = []
    prof = [(18.9, -6), (18.9, 0.2), (18.5, 0.6), (3.2, 0.6), (1.2, 0.3), (-0.4, -0.7), (-1.5, -2.4), (-1.5, -6.4)]
    up = strip(0, 0, 1) - strip(0, 0, 0)
    for i in range(10):
        loops = []
        for x, d in ((0.55, 0.5), (0.95, 0.0), (28.45, 0.0), (28.85, 0.5)):
            loops.append([strip(fkey_x(i, max(s, -0.4)) + x, s, n - (d if n > -5 else 0)) for s, n in prof])
        out.append(geo.loft("fkey", loops, m["fkey"], False, False))
        c = strip(fkey_x(i, 14.6) + 5.8, 14.6, 0.66)
        out.append(mark(m, arts, f"F{i + 1}", c, (1, 0, 0), strip(0, 1, 0) - strip(0, 0, 0)))
    del up
    back = quads("fill_fkeys", [[strip(fkey_x(0, -3) - 2, -3, -5.8), strip(fkey_x(10, -3) + 2, -3, -5.8), strip(fkey_x(10, 20.5) + 2, 20.5, -5.8), strip(fkey_x(0, 20.5) - 2, 20.5, -5.8)]], m["void"])
    return [*out, back]


__all__ = ["SLANT", "caps", "fkeys", "key_list", "pl", "plate", "top_size"]
