"""The RS/6000 S80 seen from afar: three shut cabinets with the relief of their doors; perforation and louvres are left to the baked picture."""

from machines.rs6000s80 import layout as lay
from machines.rs6000s80.kit import plane, rect, shell, slab, wall


def solids(m):
    out = []
    w = lay.CEC
    for rear in (False, True):
        polys = shell(-w, w, lay.FOOT, lay.H, 0, 60)
        polys += plane(-w + 4, w - 4, lay.FOOT + 4, lay.H - 4, 0)
        out.append(wall("f", "cec", polys, [m["paint"]], rear))
    out.append(slab("f", "cec", -w + 1.5, w - 1.5, 44, lay.DEEP["cec"] - 44, lay.SIDE_Z, lay.H, m["paint"]))
    for u in lay.RACKS:
        a, b, lo, hi = lay.BLADE
        g = a + lay.GROOVE
        polys = shell(-lay.IO, lay.IO, lay.FOOT, lay.H, 0, lay.DOOR_D + 6)
        polys += plane(-lay.IO + 4, lay.IO - 4, lay.FOOT + 4, lay.H - 4, 0, [lay.BLADE])
        polys += [
            ([(g, 24, lo), (b, 0, lo), (b, 0, hi), (g, 24, hi)], (0, -1, 0)),
            ([(a, 0, lo), (a, 44, lo), (a, 44, hi), (a, 0, hi)], (1, 0, 0)),
        ]
        polys += rect(a, g + 8, lo, hi, 44) + [
            ([(g, 0, z), (b, 0, z), (g, 24, z)], (0, 0, s)) for z, s in ((lo, 1), (hi, -1))
        ]
        out.append(wall("f", u, polys, [m["paint"]]))
        out.append(slab("f", u, -lay.IO, lay.IO, lay.DOOR_D, lay.DEEP[u], lay.RBODY_Z, lay.H, m["paint"]))
        out.append(slab("f", u, -330, 330, -86, 27, 0.6, 5, m["paint"]))
        out.append(slab("f", u, -166, 162, 24, 27, 5, 92, m["paint"]))
    for u in lay.UNITS:
        for x in (-222, 211) if u == "cec" else (-257, 255):
            for y in (118, lay.DEEP[u] - 118):
                out.append(slab("f", u, x - 17, x + 17, y - 34, y + 34, 0, 100, m["paint"]))
    return out
