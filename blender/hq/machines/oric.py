"""Oric Atmos 48K (1984) for the station oricatmos, on a Fidelity 14 inch colour television (tv_fidelity14.py),
with its leads. All sizes and their sources, part by part: oric.sources.md.

SCALED     computer 279.4 W x 177.8 D mm, 52 mm over its two halves; a camera fit over eight photos with the key pitch
           (19.05 mm) as the scale gives 278.2 x 175.8. The published 11 x 7 x 2 in are the Oric-1's.

How the case comes apart (group "system"):
  panel_top   the black upper half with the glossy strip, the badge and the tongues that close the tops of the
              rear openings. Six screws underneath, then straight off the red half, 110 mm.
  panel_keys  the keys on their board (group "keys"): they are screwed to the upper half and rise with it.
In the real machine the main board also hangs from the upper half, parts downwards; here its sockets stay with the
red half, so that the closed rear is whole. The room for the board is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import oric_art as prints
from machines import oric_case as case
from machines import oric_ports as ports
from machines import paint, place
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV = (0, -322, 0), (0, -48, 0)


def art(a):
    return prints.artwork(a, tvprints)


def materials(a):
    g = {"grain": a}
    decals = f"{a}/oric_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#232326", 0.52, normal=0.2, **g),
        "gloss": pl.material("gloss", "#101012", 0.16),
        "red": pl.material("red", "#de4824", 0.46, normal=0.18, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/oric_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def far_box(m):
    k, r, c = m["case"], m["red"], case
    p = [geo.loft("f", [c.plan(c.HW - i, i, c.D - j, 4, z, 1) for i, j, z in ((0, 0, 0), (0.5, 1, 3), (4, 7, c.LEDGE))], k),
         geo.loft("f", [c.plan(c.HP + 0.5, c.Y0 - 1.5, c.Y1 + 1, 2, c.LEDGE - 1, 1), c.plan(c.HP, c.Y0, c.Y1, 2, c.TOP, 1)], k),
         geo.loft("f", [c.plan(c.HW - i, i, c.D - j, 4, z, 1) for i, j, z in ((0, 0, 0), (0.5, 1, -4), (4, 7, c.RED))], r),
         geo.loft("f", [c.plan(c.BX, c.BY0, c.BY1, 2, c.RED + 1, 1), c.plan(c.BX, c.BY0, c.BY1, 2, lambda x, y: c.belly(y), 1)], r)]  # fmt: skip
    for _, a, b, row, _, _ in prints.keys():
        x0, x1, y = prints.QX + a * prints.U, prints.QX + b * prints.U, prints.QY + (2 - row) * prints.U
        z = c.BASE + 9 + c.SCULPT[row][0]
        low, up = (geo.xy([(x0 + i, y - 9.5 + i), (x1 - i, y - 9.5 + i), (x1 - i, y + 9.5 - i), (x0 + i, y + 9.5 - i)], q) for i, q in ((0.4, c.TOP - 0.2), (2.7, z)))
        p.append(geo.face("f", up, (0, 0, 1), k))
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            if n[1] < 1:  # nobody sees the rear of a key from afar
                p.append(geo.face("f", [low[i], low[(i + 1) % 4], up[(i + 1) % 4], up[i]], n, k))
    return p


def bake_far(highs, far, art_dir):
    """The rays for the flank of a key start over its neighbour and bring bits of that one's legend: such faces get the
    colour of the top of their own key instead."""
    import numpy as np

    tv.bake_far(highs, far, art_dir)
    back, me = case.matrix(AT_PC).inverted(), far.data
    img = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
    w, h = img.size
    px = np.empty(w * h * 4, "f4")
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uv = me.uv_layers["ao"].data
    tops, flanks = {}, []
    for p in me.polygons:
        c = back @ far.matrix_world @ p.center
        n = back.to_3x3() @ p.normal
        if not (case.TOP - 0.1 < c.z < case.TOP + 12 and abs(c.x) < 134):
            continue
        for i, (_, a, b, row, _, _) in enumerate(prints.keys()):
            if prints.QX + a * prints.U <= c.x <= prints.QX + b * prints.U and abs(c.y - prints.QY - (2 - row) * prints.U) <= prints.U / 2:
                q = np.array([uv[k].uv for k in p.loop_indices]) * (w, h)
                lo, hi = np.floor(q.min(0)).astype(int) - 2, np.ceil(q.max(0)).astype(int) + 3
                gx, gy = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
                e = np.roll(q, -1, 0) - q
                side = np.stack([(e[k, 0] * (gy + 0.5 - q[k, 1]) - e[k, 1] * (gx + 0.5 - q[k, 0])) / max(np.hypot(*e[k]), 1e-6) for k in range(len(q))])
                if e[0, 0] * e[1, 1] - e[0, 1] * e[1, 0] < 0:
                    side = -side
                m = (side > (0 if n.z > 0.9 else -1.5)).all(0) & (gx >= 0) & (gx < w) & (gy >= 0) & (gy < h)
                spot = gy[m], gx[m]
                if n.z > 0.9:
                    tops.setdefault(i, []).append(px[spot][:, :3])
                else:
                    flanks.append((i, spot))
                break
    for i, spot in flanks:
        px[spot[0], spot[1], :3] = np.median(np.concatenate(tops[i]), 0) * 0.72
    print(f"[hq] far: {len(flanks)} key flanks painted plain")
    img.pixels.foreach_set(px.ravel())
    img.save()
    return far


def build(a, arts):
    m = materials(a)
    top = case.upper(m, arts)
    base = [*case.lower(m, arts), *ports.rear(m)]
    keys = [*case.caps(m, arts), *case.keybed(m)]
    for g in (top, base, keys):
        case.stand(g, AT_PC)
    screen, glass, _ = tv.television(m, arts, raster=(261, 195.75))
    place([*screen, glass], AT_TV)
    wires = ports.cables(m, AT_PC, AT_TV)
    for g in (top, base, keys, screen, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = bake_far
        return [*case.stand(far_box(m), AT_PC), *place(tv.far(m), AT_TV)]

    x, y, z = AT_PC
    up = case.matrix().to_3x3() @ geo.Vector((0, 0, 110))
    lift = {"pivot": (x, y + 88, z + 34), "move": tuple(up), "order": 1}
    return {
        "groups": {"system": base, "keys": [], "monitor": screen, "cables": wires},
        "glass": glass,
        "controls": tv.programme_lamp(screen, AT_TV),
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_top": {"of": "system", "parts": top, **lift},
            "panel_keys": {"of": "keys", "parts": keys, **lift},
        },
        "bays": {"system": ((x - 98, y + 62, z + 19), (x + 98, y + 146, z + 30))},
    }


from machines.oric_open import open_art, open_kit  # noqa: E402, F401
