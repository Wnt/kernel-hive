"""Deep Blue seen from afar: both frames shut and dark, the relief of the doors kept, the perforation left to the baked picture."""

from machines.deepblue import layout as lay
from machines.deepblue.case import both
from machines.deepblue.shape import slab, strip, wall


def solids(m):
    out = []
    for f in lay.FRAMES:
        z0, z1 = lay.DOOR_Z
        b = lay.SIDE[1]
        plan = [(-392, 915), (-b[0], b[1]), *both(lay.DOOR), b, (392, 915)]
        polys = strip(plan, z0, z1)
        polys += [([(-392, 0, z1), (392, 0, z1), (392, 915, z1), (-392, 915, z1)], (0, 0, 1)), ([(-392, 0, z0), (392, 0, z0), (392, 915, z0), (-392, 915, z0)], (0, 0, -1))]  # fmt: skip
        n = len(plan) // 2
        for half in (plan[1:n], plan[n:-1]):
            for z, way in ((z0, -1), (z1, 1)):
                polys.append(([(*p, z) for p in half] + [(half[-1][0], 0, z), (half[0][0], 0, z)], (0, 0, way)))
        out.append(wall("f", f, polys, [m["black"]]))
        plan = both(lay.REAR)
        polys = strip(plan, *lay.REAR_Z) + [([(*p, lay.REAR_Z[1]) for p in plan], (0, 0, 1))]
        out.append(wall("f", f, polys, [m["beige"]], True))
        w, s0, s1, d0, d1 = lay.SKIRT
        out.append(slab("f", f, -w, w, d0, d1, s0, s1, m["blue"]))
        for s in (-1, 1):
            out.append(slab("f", f, *sorted((s * 357, s * w)), d1 + 2, 912, s0, s1, m["blue"]))
        out.append(slab("f", f, -356, 356, 20, 905, s0 + 40, z0, m["black"]))
        out.append(slab("f", f, -350, 350, lay.BAND[2], 0, s1, z0, m["black"]))
        x0, x1, a, b, d = lay.MAINS
        out.append(slab("f", f, x0, x1, d, -40, a, b, m["maroon"]))
        out.append(slab("f", f, x0, -366, -40, 15, a, b, m["maroon"]))
    return out
