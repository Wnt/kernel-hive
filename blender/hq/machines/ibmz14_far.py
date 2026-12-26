"""The IBM z14 seen from afar: closed and dark, its relief kept, its slits and louvres left to the baked picture."""

import geo

from machines import ibmz14_layout as lay
from machines.ibmz14_door import Z0, Z1, _v
from machines.ibmz14_shape import wall


def solids(m):
    c = m["char"]
    for mat in geo.bpy.data.materials:  # printed metal would bake black
        if mat.use_nodes and mat.name.startswith("z14_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    half = lay.GAP / 2 + lay.W + lay.SIDE
    out = [geo.box("f", (2 * half, lay.DEEP, lay.H - 28), (0, (lay.Y0 + lay.Y1) / 2, 28), c, 0)]
    x0, x1, x2, dc = lay.SLAB
    lo, hi, rim = lay.V["BL"][1], lay.V["TL"][1], lay.V["TL"][2]
    for f in ("z", "a"):
        polys = [([_v(n) for n in names], (0, 1, 0)) for names in lay.FACETS]
        for a, b, d, e in lay.SLITS:
            polys += [([_v(a), _v(b), _v(d)], (0, 1, 0)), ([_v(a), _v(d), _v(e)], (0, 1, 0))]
        polys += [
            ([(x0, 97, lo), (x0, rim, lo), (x0, rim, hi), (x0, 97, hi)], (-1, 0, 0)),
            ([(x2, 97, lo), (x2, dc, lo), (x2, dc, hi), (x2, 97, hi)], (1, 0, 0)),
            ([(x1, rim, lo), (x2, dc, lo), (x2, dc, hi), (x1, rim, hi)], (1, 1, 0)),
        ]
        plan = [(x0, 97), (x0, rim), (x1, rim), (x2, dc), (x2, 97)]
        polys += [([(*p, hi) for p in plan], (0, 0, 1)), ([(*p, lo) for p in plan], (0, 0, -1))]
        base = [(2, 0), *lay.BASE, (747, 0)]
        for p, q in zip(base, base[1:]):
            n = (p[1] - q[1], q[0] - p[0], 0)
            polys.append(([(*p, Z0), (*q, Z0), (*q, Z1), (*p, Z1)], n))
        polys += [([(*p, Z1) for p in base], (0, 0, 1)), ([(*p, Z0) for p in base], (0, 0, -1))]
        out.append(wall("f", f, polys, c))
        plan = [(2, 0), (2, 23), (27, 23), (222, lay.REAR), (532, lay.REAR), (725, 23), (747, 23), (747, 0)]
        polys = []
        for p, q in zip(plan, plan[1:]):
            n = (p[1] - q[1], q[0] - p[0], 0)
            polys.append(([(*p, 36), (*q, 36), (*q, 2008), (*p, 2008)], n))
        polys += [([(*p, 2008) for p in plan], (0, 0, 1)), ([(*p, 36) for p in plan], (0, 0, -1))]
        out.append(wall("f", f, polys, c, True))
    return out
