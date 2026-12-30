"""Keyboard of the British CPC 6128: 74 light grey caps, each a cylinder dished from side to side right out
to its front and rear edge, in the case's own frame (case.py). Sources: sources.md."""

import math

import geo
from keyboard import Key, U, tilt_onto
from machines.cpc import case as cpc_case

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

TOP = (5.4, 4.4)  # how much smaller a keytop is than its pitch
KX, KD = -227.5, 119.0  # left edge of the keys, rear edge from the front of the case
HEIGHT, DISH, BACK = 10.4, 1.35, 1.0

ROWS = [
    [(1, "ESC"), *((1, s) for s in ("!\n1", "\"\n2", "#\n3", "$\n4", "%\n5", "&\n6", "'\n7", "(\n8", ")\n9", "0", "=", "£")), (1, "CLR"), (1, "DEL"), (1, "f:7"), (1, "f:8"), (1, "f:9")],
    [(1.5, "TAB"), *((1, c) for c in "QWERTYUIOP"), (1, "¦\n@"), (1, "{\n["), (0.25, None), (1.25, "RETURN"), (1, "f:4"), (1, "f:5"), (1, "f:6")],
    [(1.75, "CAPS\nLOCK"), *((1, c) for c in "ASDFGHJKL"), (1, "*\n:"), (1, "+\n;"), (1, "}\n]"), (1.25, None), (1, "f:1"), (1, "f:2"), (1, "f:3")],
    [(2.25, "SHIFT"), *((1, c) for c in "ZXCVBNM"), (1, "<\n,"), (1, ">\n."), (1, "?\n/"), (1, "`\n\\"), (1.75, "SHIFT"), (1, "f:0"), (1, "ar:u"), (1, ".")],
    [(2.25, "CONTROL"), (1.75, "COPY"), (8, ""), (3, "ENTER"), (1, "ar:l"), (1, "ar:d"), (1, "ar:r")],
]  # fmt: skip


def keys():
    """[(Key, legend)]; the light numbers under each key are left to the plate on the drive."""
    out = []
    for r, line in enumerate(ROWS):
        x = KX
        for w, s in line:
            if s is not None:
                k = Key(x, r * U, w * U, U * (2 if s == "RETURN" else 1), row=r, dish=0.0 if w > 5 else 1.0)
                out.append((k, s))
            x += w * U
    return out


def sizes():
    return [(k.w - TOP[0], k.h - TOP[1], s) for k, s in keys()]


def _loop(w, h, c, z, cx, cy, dish, tw, tilt, n=6):
    """Rectangle with cut corners `c`; the ends are divided so that they can follow the dish."""
    x = [-(w / 2 - c) + (w - 2 * c) * i / n for i in range(n + 1)]
    p = [(q, -h / 2) for q in x] + [(w / 2, -(h / 2 - c)), (w / 2, h / 2 - c)] + [(q, h / 2) for q in reversed(x)] + [(-w / 2, h / 2 - c), (-w / 2, -(h / 2 - c))]
    return [Vector((cx + a, cy + b, z - dish * (1 - min(1, (2 * a / tw) ** 2)) + b * tilt)) for a, b in p]


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    sculpt = {0: (0.8, 4), 1: (0.4, 2), 2: (0.0, 0), 3: (0.0, -1), 4: (0.2, -3)}
    n = 6
    for (k, _), rect in zip(keys(), arts["rects"], strict=True):
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2)
        tw, th = k.w - TOP[0], k.h - TOP[1]
        dz, deg = sculpt[k.row]
        z, tilt = HEIGHT + dz, math.tan(math.radians(deg))
        dish = DISH if k.w < 5 * U else 0.0
        ty = cy + BACK
        rings = [_loop(k.w - 0.9, k.h - 0.9, 0.5, 0.0, cx, cy, 0, tw, 0), _loop(k.w - 1.0, k.h - 1.0, 0.5, 1.6, cx, cy, 0, tw, 0),
                 _loop(tw + 0.5, th + 0.5, 0.8, z - 0.75, cx, ty, dish, tw, tilt), _loop(tw, th, 0.8, z - 0.18, cx, ty, dish, tw, tilt),
                 _loop(tw - 0.7, th - 0.7, 0.7, z, cx, ty, dish, tw, tilt)]  # fmt: skip
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        c = len(vs[0])
        faces = [(bm.faces.new((a[j], a[(j + 1) % c], b[(j + 1) % c], b[j])), i >= 2) for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)) for j in range(c)]
        t = vs[-1]
        rear = n + 3  # first point of the rear edge, which runs from right to left
        faces += [(bm.faces.new((t[i], t[i + 1], t[rear + n - i - 1], t[rear + n - i])), True) for i in range(n)]
        faces += [(bm.faces.new((t[n], t[n + 1], t[n + 2], t[rear])), True), (bm.faces.new((t[rear + n], t[-2], t[-1], t[0])), True)]
        u0, v0, u1, v1 = rect
        for f, top in faces:
            f.smooth = True
            for lp in f.loops:
                a = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
                b = min(max((lp.vert.co.y - ty) / th + 0.5, 0), 1)
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) if top else arts["white"][:2]
    me = bpy.data.meshes.new("keycaps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("keycaps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(42))
    return ob


def keyboard_unit(m, arts):
    out = [caps(m, arts)]
    # RETURN: the ledge at its upper left, a cap like the others but 2 mm lower, running in under the side of RETURN. In a material of
    # its own: the shadows of "key" are baked straight from above, where the ledge and that side would share one place
    a, b, cy = KX + 13.5 * U, KX + 13.75 * U + 2.4, -1.5 * U
    z, tilt = HEIGHT - 1.6, math.tan(math.radians(2))
    rings = [(0.45, U - 0.9, 0.5, 0.0, 0.0), (0.5, U - 1.0, 0.5, 1.6, 0.0), (2.45, U - TOP[1] + 0.5, 0.8, z - 0.75, BACK), (2.7, U - TOP[1], 0.8, z - 0.18, BACK), (3.05, U - TOP[1] - 0.7, 0.7, z, BACK)]
    led = geo.loft("ledge", [_loop(b - a - p, h, c, q, (a + p + b) / 2, cy + e, 0, 9, tilt if e else 0, 1) for p, h, c, q, e in rings], m["keylow"], False, True)
    geo.shade(led, math.radians(42))
    lay = led.data.uv_layers.get("art") or led.data.uv_layers.new(name="art")
    for d in lay.data:
        d.uv = arts["white"][:2]
    out.append(led)
    out.append(geo.box("keyplate", (344, 96, 1.4), (KX + 9 * U, -2.5 * U, -2.4), m["void"], 0))
    y = KD - cpc_case.D / 2
    return [tilt_onto(o, cpc_case.TILT, y, cpc_case.deck(y) - 2.2) for o in out]
