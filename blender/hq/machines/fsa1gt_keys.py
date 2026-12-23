"""Panasonic FS-A1GT: the 88 keys, drawn flat on the deck (z = 0 its surface) and laid on its slope. They stand on
the black plate of the lower half; the block round PAUSE belongs to the upper case (fsa1gt_case.pause_block)."""

import math

import geo
import keyboard as kb
import pipeline as pl
from machines import fsa1gt_art as prints
from machines.fsa1gt_case import PAUSE, offset, on_deck

try:
    from mathutils import Vector
except ImportError:
    Vector = None

SINK = 3.0  # the caps begin this far under the deck
SCULPT = {0: (0.9, 4), 1: (0.3, 2), 2: (0.0, 0), 3: (0.0, -3), 4: (0.1, -4)}
# cursor keys, seen from above: outline (x, y toward the typist)
ARROWS = {"l": [(109.2, 21.0), (131.6, 21.0), (132.0, 24.6), (141.4, 35.0), (131.6, 44.2), (131.6, 46.0), (109.2, 46.0)],
          "r": [(182.0, 21.0), (160.0, 21.0), (160.0, 24.4), (149.6, 35.0), (159.8, 44.4), (159.8, 46.0), (182.0, 46.0)],
          "u": [(133.0, 11.0), (159.4, 11.0), (159.4, 22.6), (148.6, 33.4), (142.6, 33.4), (133.0, 23.0)],
          "d": [(132.6, 57.4), (158.6, 57.4), (158.6, 45.6), (148.6, 36.6), (142.6, 36.6), (132.6, 45.6)]}  # fmt: skip
ARROW_H = 5.0
DISH = {"l": (129.8, 34.0), "r": (161.4, 34.0)}


def plain(name, group, rects, mats, white, top, height, **kw):
    keys = []
    for (tone, row, x, y, w, h, what), r in zip(group, rects, strict=True):
        k = kb.Key(x, y, w, h, (), tone, row % 5, 0.0 if what[0] in ("space", "pause", "fn") or w > 36 else 0.75)
        k.rect = r
        keys.append(k)
    ob = kb.caps(name, keys, mats, white, top, height + SINK, 0.2, SCULPT if name != "caps_f" else {0: (0, -3)}, 1.1, True, 2, False)
    return geo.move(ob, (0, 0, -SINK))


def bottomless(ob):
    """Drop the faces that look down: the shade map is laid on from above and would mix them with the key's top."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def arrow(way, mat, rect, white):
    p = [(x, -y) for x, y in ARROWS[way]]
    x0, x1 = min(q[0] for q in p), max(q[0] for q in p)
    y0, y1 = min(q[1] for q in p), max(q[1] for q in p)
    ring = lambda i, z: geo.xy(offset(p, i) if i else p, z)  # noqa: E731
    ob = geo.loft("arrow", [ring(0, -SINK), ring(0.3, ARROW_H - 1.2), ring(0.6, ARROW_H - 0.35), ring(1.1, ARROW_H)], mat)
    if way in DISH:
        cx, cy = DISH[way]
        r, deep, n = 11.0, 1.7, 28
        big = (r * r + deep * deep) / (2 * deep)
        loops = []
        for a in (1.12, 1.0, 0.66, 0.33, 0.04):
            z = ARROW_H - deep + big - math.sqrt(big * big - (a * r) ** 2)
            loops.append([Vector((cx + a * r * math.cos(2 * math.pi * i / n), -cy + a * r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
        geo.cut(ob, [geo.loft("t", loops, mat)])
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = rect
    for f in ob.data.polygons:
        flat = f.normal.z > 0.8 and f.center.z > ARROW_H - 2.0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = (u0 + (u1 - u0) * (c.x - x0) / (x1 - x0), v0 + (v1 - v0) * (c.y - y0) / (y1 - y0)) if flat else white[:2]
    geo.shade(ob, math.radians(11))
    return bottomless(ob)


def keys(m, arts):
    mats = {"w": m["keyw"], "g": m["keyg"]}
    white = arts["white"]
    grey = arts["grey"]
    all_ = list(zip(prints.keys(), arts["keys"], strict=True))
    p = [plain("caps_f", prints.fkeys(), arts["fkeys"], mats, grey, (1.7, 3.6), 5.6)]
    for tone, tint in (("w", white), ("g", grey)):
        some = [q for q in all_ if q[0][0] == tone]
        p.append(plain("caps", [q[0] for q in some], [q[1] for q in some], mats, tint, prints.TOP, 9.6))
    # low step of RETURN beside the [ key: it runs in under RETURN, so it stays out of the straight-down shade layout
    u = prints.U
    x, y = prints.KEY0[0] + 13.5 * u, prints.KEY0[1] + u
    step = geo.box("step", (10.0, u - 1.2, 6.4), (x + 5.2, -(y + u / 2), -SINK), m["stepg"], 0.5, 1)
    p.append(step)
    p += [arrow(w, m["keyg"], arts["arrows"][w], grey) for w in ARROWS]
    # PAUSE: only this oval is a key
    cx, cy = PAUSE
    oval = lambda i, h: geo.xy(geo.rrect(20.2 - 2 * i, 8.2 - 2 * i, 4.1 - i, 5, cx, cy), h)  # noqa: E731
    pill = geo.loft("oval", [oval(0, 4.0), oval(0, 9.0), oval(0.5, 9.5)], m["keyg"])
    p.append(pill)
    for ob in (step, pill):
        lay = pl.layer(ob.data, "art").data
        u0, v0, u1, v1 = arts["oval"]
        for f in ob.data.polygons:
            for li in f.loop_indices:
                c = ob.data.vertices[ob.data.loops[li].vertex_index].co
                lay[li].uv = (u0 + (u1 - u0) * ((c.x - cx) / 20.4 + 0.5), v0 + (v1 - v0) * ((c.y - cy) / 8.4 + 0.5)) if ob is pill and f.normal.z > 0.8 else grey[:2]
    bottomless(step)
    bottomless(pill)
    return on_deck(p)
