"""Sheet metal of the HP Compaq dc5800 Microtower: chassis, black top cover, the fixed left skin and the access panel on the
right, each hollow, with HP's pressed mark. The silver rails beside the bezel are the front edges of these two skins. Machine frame as in dc5800_front.py. Sources: dc5800.sources.md.
"""

import geo

from machines import dc5800_live as live
from machines import dc5800_mark as hp
from machines.dc5800_front import BACK, CAP_Z, FACE, RAIL, D, H, W, arc, bare

T = 1.0
TOPZ = H - 0.2


def skin(m, s):
    """One side as a channel: outer sheet, flange along the top and bottom, turned edge at the rear. s = +1 is the right side."""
    x, k = W / 2, m["silver"]
    sec = [(RAIL, TOPZ), *[(x - 1.6 + 1.6 * a, TOPZ - 1.6 + 1.6 * b) for a, b in ((0, 1), (0.5, 0.866), (0.866, 0.5), (1, 0))],
           (x, 3.6), (x - 0.6, 3), (RAIL - 6, 3), (RAIL - 6, 3 + T), (x - T, 3 + T), (x - T, TOPZ - T), (RAIL, TOPZ - T)]  # fmt: skip
    pts = [(s * a, b) for a, b in sec]
    out = [geo.loft("skin", [geo.xz(pts, BACK), geo.xz(pts, D - 1.2)], k)]
    out.append(rail(m, s))
    # rear edge turned in: wider at mid height on the access panel
    e = [(x, 3), (x, TOPZ), (RAIL, TOPZ), (RAIL, 369.5), (75, 366)]
    e += [(75, 269.5), (69.2, 268), (69.2, 136), (75, 134.5), (75, 3)] if s > 0 else [(77.3, 366), (77.3, 3)]
    ob = geo.prism("skinr", [(s * a, b) for a, b in e], "y", D - 1.2, D - 0.2, k)
    if s > 0:  # slot under the lock loop
        geo.cut(ob, [geo.prism("c", geo.rrect(2.6, 7.2, 0.6, 1, 74.0, 221.4), "y", D - 5, D + 5, None)], m["dark"])
    out.append(ob)
    return out + pressed(m, s)


def rail(m, s):
    """Front end of a skin: the sheet runs on to the rounded corner and turns in beside the bezel as the silver rail."""
    r, t, far, k = 14.0, 10.2, BACK + 4, m["silver"]
    out = [(far, TOPZ), *arc(r, TOPZ - r, r, 90, 180, 8), *arc(9, 12, 9, 180, 270, 5), (far, 3)]
    ob = geo.prism("rail", out, "x", *sorted((s * RAIL, s * W / 2)), k, 1.5, 3)
    inn = [(t, 7), (t, TOPZ - r - 4), *arc(r + 2, TOPZ - r - 4, r + 2 - t, 180, 90, 4), (far + 4, TOPZ - r - 4 + r + 2 - t), (far + 4, 7)]
    geo.cut(ob, [geo.prism("c", inn, "x", *sorted((s * (RAIL - 4), s * (W / 2 - T))), None)], k)
    geo.cut(ob, [geo.prism("c", [(BACK, -5), (BACK + 20, -5), (BACK + 20, H + 9), (BACK, H + 9)], "x", *sorted((s * 60, s * 120)), None)], k)
    return ob


def pressed(m, s):
    """HP's mark pressed into the skin, upright on either side: the field round the disc and the letters stand 0.8 mm proud."""
    k, up = m["silver"], 0.8
    u = 68.4 / (2 * hp.DISC[2])  # millimetres to a unit
    y0, z0 = 220.2, 189.5

    def at(p):
        """Seen from the left side the front is on the viewer's right, so the picture runs the other way along y."""
        pts = [(y0 + s * (a - hp.DISC[0]) * u, z0 - (b - hp.DISC[1]) * u) for a, b in p]
        return pts[::s]

    def press(pts, a, b, mat):
        return geo.prism("press", pts, "x", *sorted((s * a, s * b)), mat)

    x = W / 2
    lo, hi = 189.5 - hp.HIGH * u / 2, 189.5 + hp.HIGH * u / 2
    field = geo.rrect(283 - 154, hi - lo, 7, 5, (283 + 154) / 2, (hi + lo) / 2)
    ob = press(field, x - 0.3, x + up, k)
    geo.cut(ob, [press(at(hp.disc(48)), x - 2, x + 5, None)], k)
    for band in ([(a, b + {hp.TOP: -9, hp.LOW: 9}.get(b, 0)) for a, b in q] for q in hp.BANDS):  # run past the field's edge
        geo.cut(ob, [press(at(band), x - 2, x + 5, None)], k)
    out = [ob]
    for poly in (hp.H, hp.P):
        out.append(press(at(poly), x - 0.3, x + up, k))
    geo.cut(out[-1], [press(at(hp.EYE), x - 2, x + 5, None)], k)
    for p in out:
        geo.bevel(bare(p, 0, -s, s * (x - 0.3)), 0.62, 1, 40)
    return out


def lid(m):
    """Black textured cover between the silver edges, turned down at the rear."""
    k = m["lid"]
    prof = [(BACK + 0.3, TOPZ - 0.5), (D - 1.5, TOPZ - 0.5), (D - 0.4, TOPZ - 1.4), (D - 0.4, 369.6), (D - 1.4, 369.6), (D - 1.4, TOPZ - 1.5), (BACK + 0.3, TOPZ - 1.5)]
    return [geo.prism("lid", prof, "x", -RAIL + 0.25, RAIL - 0.25, k)]


def chassis(m):
    """Bottom, front wall behind the bezel and the edge strips the panels hook on."""
    z = m["zinc"]
    out = [geo.box("floorpan", (150, D - BACK - 4, T), (0, (BACK + D) / 2, 3.2), z, 0)]
    wall = geo.prism("wall", geo.rrect(158, 361, 1, 1, 0, 186), "y", BACK, BACK + T, z)
    for x, zc, w, h in ((0, 306, 147, 112), (0, 176, 24, 80)):  # drive bays; switch, jacks and USB pair
        geo.cut(wall, [geo.prism("c", geo.rrect(w, h, 3, 2, x, zc), "y", 0, 60, None)], z)
    air = [(q * (20 + 14 * i), 236 - 19 * j, 5, 11) for q in (-1, 1) for i in range(4) for j in range(6)]
    air += [(24 + 12 * i, 82 - 14 * j, 8, 9) for i in range(4) for j in range(5)]  # square grille of the front fan
    geo.cut(wall, [geo.box("c", (w, 9, h), (x, BACK, zc - h / 2), None, 0) for x, zc, w, h in air], z)
    out.append(wall)
    for s in (-1, 1):
        out.append(geo.box("strip", (T, D - BACK - 4, 12), (s * (RAIL - 1.6), (BACK + D) / 2, H - 14.5), z, 0))
        out.append(geo.box("strip", (T, D - BACK - 4, 10), (s * (RAIL - 1.6), (BACK + D) / 2, 4.2), z, 0))
    for x in (-58, 58):  # four round rubber feet
        for y in (52, 384):
            out.append(geo.loft("foot", [geo.xy(geo.rrect(d, d, d * 0.499, 5, x, y), z) for d, z in ((23, 0), (24, 3.4))], m["rubber"], True, False))
    return out


def fills(m):
    """Dark stand-ins behind the openings; they vanish when the case is opened."""
    v = m["void"]
    return live.clear([geo.box("fill_front", (160, 1.5, 250), (0, 19, 3.5), v, 0), geo.box("fill_bays", (160, 1, 118), (0, 21.5, 252), v, 0),
            geo.box("fill_core", (173, 389, 366), (0, 221.5, 6), v, 0)])  # fmt: skip


__all__ = ["BACK", "CAP_Z", "FACE", "chassis", "fills", "lid", "skin"]
