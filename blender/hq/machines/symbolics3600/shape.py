"""Sheet metal shapes of the Symbolics 3600 cabinet."""

import math

import geo

from machines.onyx.shape import slab

__all__ = ["lip", "panhead", "pressed", "slab"]


def pressed(
    name, x0, x1, z0, z1, at, deep, mat, sign=-1, r=5.0, t=2.0, corner=(3.0, 3.0, 3.0, 3.0), axis="y", arc=4, seg=5
):
    """Cover pressed from sheet, open behind: its face at `at` looks along `sign` of `axis`; `corner` = radii BR TR TL BL as x and z run."""

    def loop(inset, back):
        rs = tuple(max(c - inset, 0.4) for c in corner)
        pts = geo.rrect(x1 - x0 - 2 * inset, z1 - z0 - 2 * inset, rs, seg, (x0 + x1) / 2, (z0 + z1) / 2)
        v = at - sign * back
        return geo.xz(pts, v) if axis == "y" else geo.yz(pts, v)

    outer = [(q, k) for q, k in reversed(geo.edge_arc(r, arc))]
    return geo.loft(name, [loop(q, k) for q, k in [(t + 1.0, t), (t, t + 1.0), (t, deep), (0, deep), *outer]], mat)


def lip(name, box, wide, high, deep, at, mat, sign=-1, r=6.0):
    """Raised frame round an opening (x0, x1, z0, z1), its inner wall going `deep` into the cover."""
    x0, x1, z0, z1 = box
    st = [
        (wide, 0.0),
        (wide - 0.8, high * 0.7),
        (wide - 2.2, high),
        (1.6, high),
        (0.4, high * 0.7),
        (0.0, 0.0),
        (0.0, -deep),
    ]
    loops = []
    for out, up in st:
        pts = geo.rrect(x1 - x0 + 2 * out, z1 - z0 + 2 * out, r + out, 4, (x0 + x1) / 2, (z0 + z1) / 2)
        loops.append(geo.xz(pts, at + sign * up))
    return geo.loft(name, loops, mat, False, False)


def panhead(m, spots, at, r=4.6, h=2.6, sign=1, n=10, washer=0.0, arts=None, axis="y", mat="steel"):
    """Round-headed screws, with a washer and a printed cross when asked."""
    out = []
    for a, b in spots:
        rings = [(r, 0.0), (r * 0.94, h * 0.45), (r * 0.7, h * 0.82), (r * 0.36, h)]
        if washer:
            rings = [(washer, 0.0), (washer, 0.8), (r, 0.8), *((q, k + 0.8) for q, k in rings[1:])]
        loops = []
        for q, k in rings:
            pts = [(a + q * math.cos(math.tau * i / n), b + q * math.sin(math.tau * i / n)) for i in range(n)]
            loops.append(geo.xz(pts, at + sign * k) if axis == "y" else geo.yz(pts, at + sign * k))
        out.append(geo.loft("screw", loops, m[mat], False, True))
        if arts and axis == "y":
            out.append(
                geo.decal(
                    "d_cross",
                    r * 1.1,
                    r * 1.1,
                    (a, at + sign * (h + (0.95 if washer else 0.15)), b),
                    (-sign, 0, 0),
                    (0, 0, 1),
                    m["decal"],
                    arts["cross"][0],
                )
            )
    return out
