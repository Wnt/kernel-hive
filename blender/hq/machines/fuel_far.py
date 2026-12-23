"""Light solids of the Fuel's desk set for the far version."""

import geo

from machines import fuel_keys as desk
from machines import place
from machines.fuel_kit import D, front as face
from machines.fuel_rear import TOP, XS, Y, P, slab


def tower(m):
    out = [geo.prism("f", [(-XS, 3.4), (XS, 3.4), (XS, TOP), (-XS, TOP)], "y", 54, D, m["panel"])]
    geo.cut(out[0], [slab("c", 11.5, 8.8, 196, 500, Y, D + 9, None)], m["zinc"])
    n = 10
    zs = [37 + (482 - 37) * i / n for i in range(n + 1)]
    xs = [-103.5, -74, -30, 15, 60, 103.5]
    loops = []
    for z in zs:
        loops.append([*[(x, face(x, z), z) for x in xs], (106, 52, z), (-106, 52, z)])
    out.append(geo.loft("f", loops, m["red"]))
    xx = [-105.5, -70, -30, 10, 50, 105.5]
    plan = [(x, 23 + x * x / 760) for x in xx]
    out.append(geo.loft("f", [[*[(x, y + d, z) for x, y in plan], (105.5, 55, z), (-105.5, 55, z)] for d, z in ((3, 3.4), (0, 6), (0, 40.5))], m["slate"]))
    x, z = P(154.5, 478)
    out.append(geo.box("f", (60, 6, 8.6), (x, Y + 3, z - 4), m["zinc"], 0))
    return out


def solids(m, at, keys, mouse):
    out = place(tower(m), at)
    kb = geo.loft("f", [geo.xy(p, z) for p, z in ((plan(0), 2), (plan(0), lambda x, y: 9 if y < 0 else 30), (plan(5), lambda x, y: desk.lid(y) if y > -60 else 19))], m["slate"])
    caps = geo.hull("f", [(-222, -70, 18), (221, -70, 18), (221, 56, 28), (-222, 56, 28)], [(-220, -68, 27), (219, -68, 27), (219, 54, 38), (-220, 54, 38)], m["key"])
    out += place([kb, caps], keys)
    ring = [desk.under(*p) for p in desk.UNDER[::2]]
    dome = [geo.xy([(x * k, y * k) for x, y in ring], z) for k, z in ((0.95, 0.5), (1, 6), (0.98, 14), (0.86, 25), (0.6, 33), (0.3, 36.5))]
    out += place([geo.loft("f", dome, m["slate"])], mouse)
    return out


def plan(d):
    return [(-228 + d, -88.5 + 2 * d), (228 - d, -88.5 + 2 * d), (236 - d, 71 - d), (120, 84 - d), (0, 88.5 - d), (-120, 84 - d), (-236 + d, 71 - d)]


