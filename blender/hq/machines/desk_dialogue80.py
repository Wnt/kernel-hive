"""Desk that carries one Ampex Dialogue 80, after the walnut-topped, black-sided desk in the photo of Cray-1 SN100's terminals.

The photo gives the look; the size is our own, so that two of them stand side by side (desk_dialogue80.sources.md).
Frame: origin on the floor under the middle, front -Y, millimetres. The terminal comes from dialogue80.py ("with" in the JSON).
"""

import math
import random

import art as pic
import geo
import pipeline as pl

from machines import paint

W, D, H = 1050.0, 850.0, 730.0
TOP = 28.0
IN = 30.0  # the black sides stand back this much under the top
END = 22.0
HOLE = (0.0, 398.0)  # cable hole behind the terminal


def art(a):
    """Walnut-pattern laminate 1050 x 850 mm, its grain along the front edge; colours from the photo."""
    n = 1024
    im = pic.Image.new("RGB", (n, n))
    rng = random.Random(100)
    waves = [(rng.uniform(0.3, 1.6), rng.uniform(0, 6.3), rng.uniform(0.002, 0.009)) for _ in range(6)]
    tone, px = [rng.uniform(-1, 1) for _ in range(n + 80)], im.load()
    tone = [sum(tone[i : i + 3]) / 3 + 0.8 * sum(tone[i : i + 24]) / 24 * 3 for i in range(n)]
    for y in range(n):
        for x in range(n):
            s = y + sum(a_ * 5 * math.sin(p + f * x) for a_, p, f in waves)
            i = int(s) % n
            v = tone[i] * (1 - s % 1) + tone[(i + 1) % n] * (s % 1) + rng.uniform(-0.25, 0.25)
            px[x, y] = tuple(max(0, min(255, round(c + k * v))) for c, k in zip((72, 52, 37), (11, 9, 7), strict=True))
    im.save(f"{a}/walnut.png")
    return {}


def desk(m, fine=True):
    top, black = m
    r = 2.0 if fine else 0

    def box(name, size, at, mat=black, rr=1.2):
        return geo.box(name, size, at, mat, rr if fine else 0, 1)

    slab = geo.box("desk_top", (W, D, TOP), (0, 0, H - TOP), top, r, 2)
    if fine:
        geo.cut(slab, [geo.cylinder("s", 24, H - 50, H + 20, "z", None, HOLE, 32)], black)
    lay = pl.layer(slab.data, "art").data
    for f in slab.data.polygons:
        up = abs(f.normal.z) > 0.5
        for li in f.loop_indices:
            c = slab.data.vertices[slab.data.loops[li].vertex_index].co
            lay[li].uv = (c.x / W + 0.5, c.y / D + 0.5) if up else ((c.x + c.y) / W + 0.5, c.z / D)
    under, hx, y0, y1 = H - TOP, W / 2 - IN, -D / 2 + 26, D / 2 - 40
    d, cy = y1 - y0, (y0 + y1) / 2
    out = [slab, box("desk_end", (END, d, under), (-hx + END / 2, cy, 0))]
    out.append(box("desk_modesty", (2 * hx - END, 18, under - 120), (0, y1 - 60, 120)))
    px = 390.0  # pedestal on the right
    x = hx - px / 2
    out.append(box("desk_pedestal", (px, d - 20, under - (0 if not fine else 60)), (x, cy + 10, 0 if not fine else 60)))
    if not fine:  # drawers and pulls, still seen from across the hall
        z = 66.0
        for h in (290.0, 170.0, 170.0):
            out.append(box("desk_drawer", (px - 6, 20, h - 7), (x, y0 + 8, z)))
            out.append(box("desk_pull", (130, 10, 14), (x, y0 - 4, z + h - 36)))
            z += h
        return out
    out.append(box("desk_tray", (150, 46, 84), (HOLE[0], HOLE[1] + 1, under - 84)))  # the leads end in it
    out.append(box("desk_plinth", (px - 30, d - 70, 62), (x, cy + 10, 0)))
    z = 66.0
    for h in (290.0, 170.0, 170.0):
        out.append(box("desk_drawer", (px - 6, 20, h - 5), (x, y0 + 10, z), black, 1.5))
        out.append(box("desk_pull", (130, 10, 14), (x, y0 - 4, z + h - 36), black, 3))
        z += h
    ring = [(24, 0.2), (27.5, 0.2), (27.0, 1.8), (22.5, 1.8), (22.5, -26)]
    out.append(geo.loft("desk_grommet", [[geo.Vector((HOLE[0] + q * math.cos(i * math.pi / 14), HOLE[1] + min(q, 26.5) * math.sin(i * math.pi / 14), H + dz)) for i in range(28)]
                                         for q, dz in ring], black, False, False))  # fmt: skip
    return out


def build(a, arts):
    m = (pl.material("walnut", "#ffffff", 0.42, tex=f"{a}/walnut.png"), pl.material("deskblack", "#141415", 0.55))
    return {"groups": {"desk": desk(m)}, "ground": paint(m[1]), "noao": (), "far": lambda: desk(m, False)}
