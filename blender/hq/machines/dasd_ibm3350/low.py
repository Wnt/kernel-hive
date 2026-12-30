"""What stands behind the blue doors: prefilter and its housing at the left, the DC compartment with two air filters at the right.

After LOC 2 and HDA 730 of the maintenance manual; sizes are read from the drawings against the 1067 mm of the module.
"""

import math

from machines.dasd_ibm3350 import layout as lay
from machines.ibm7094.kit import K


def prefilter(arts, p, n, name):
    """Housing with the framed filter in front; its left end is a scroll that leads the air to the blower."""
    k = K(arts, p)
    a = lay.LEFT[n]
    y0, y1, z0, z1 = -368, -250, 104, 520
    k.slab(a + 150, a + 505, y0, y1, z0, z1, "zinc")
    k.slab(a + 168, a + 492, y0 - 6, y0, z0 + 14, z1 - 14, "cast")
    k.on((a + 330, y0 - 6.4, (z0 + z1) / 2)).label("prefilter", 300, 366)
    for z in (z0 + 50, z1 - 50):
        k.on((a + 498, y0, z)).tube([(6, 0), (6, 4), (4, 7)], "bright", "z", 10)
    k.at()
    r, c = (z1 - z0) / 2, (z0 + z1) / 2
    pts = [(a + 150 - 0.52 * r * math.sin(math.pi * i / 12), c + r * math.cos(math.pi * i / 12)) for i in range(13)]
    i0 = k._add([(x, y0 + 10, z) for x, z in pts])
    i1 = k._add([(x, y1, z) for x, z in pts])
    m = len(pts)
    for i in range(m - 1):
        k.poly([i0 + i, i1 + i, i1 + i + 1, i0 + i + 1], "zinc")
    k.poly([i0 + i for i in range(m)], "zinc")
    k.poly([i1 + i for i in reversed(range(m))], "zinc")
    k.at(a + 176, y0 + 40, z1).tube([(8, 0), (8, 12), (11, 12), (11, 24), (7, 27)], "rubber", "z", 12)
    k.at()
    return [k.out(name)]


def compartment(arts, p, n, name):
    """Front half of the DC compartment."""
    k = K(arts, p)
    a = lay.LEFT[n]
    y0, y1, z0, z1 = -368, -60, 104, 500
    k.slab(a + 24, a + 492, y0, y1, z0, z1, "zinc")
    for x in (a + 138, a + 376):
        k.slab(x - 110, x + 110, y0 - 5, y0, z0 + 60, z1 - 60, "cast")
        k.on((x, y0 - 5.4, (z0 + z1) / 2)).label("dcfilter", 204, 262)
        k.at()
    for x in (a + 32, a + 257, a + 484):
        for z in (z0 + 14, z1 - 14):
            k.on((x, y0, z)).tube([(5, 0), (5, 2), (4, 3)], "bright", "z", 8)
            k.at()
    return [k.out(name)]


def ledge(arts, p, n, name):
    """Lower front of the AC compartment, above the DC compartment."""
    k = K(arts, p)
    a = lay.LEFT[n]
    k.slab(a + 24, a + 490, -330, -60, 530, 604, "zinc")
    k.slab(a + 24, a + 150, -330, -60, 604, 760, "zinc")
    k.slab(a + 384, a + 490, -330, -60, 604, 760, "zinc")
    for i in range(4):
        k.on((a + 40 + 145 * i, -330, 542)).tube([(5, 0), (5, 2), (4, 3)], "bright", "z", 8)
        k.at()
    return [k.out(name)]
