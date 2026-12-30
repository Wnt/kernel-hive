"""Light solids of the 540's desk set for the far version."""

import geo

from machines import place
from machines.sgi540 import keys as desk, kit as k


def tower(m):
    zs = [k.FOOT, 125, 230, 330, 430, 520, 590, 640]
    out = []
    grey = []
    for z in zs:
        grey.append([(-60, k.front(-60, z), z), (20, k.front(20, z), z), (92 if z < 600 else 70, k.front(92, z), z), (118 if z < 560 else 108 if z < 620 else 80, k.front(118, z) + 22, z),
                     (120.5 if z < 560 else 107 if z < 620 else 84, k.rear(z), z), (-98, k.rear(z), z), (-98, 110, z)])  # fmt: skip
    peak = [
        (-58, 98, 657),
        (-10, 98, 660),
        (24, 98, 658),
        (40, 110, 655),
        (34, 560, 668),
        (-60, 560, 668),
        (-60, 110, 657),
    ]
    out.append(geo.loft("f", [*grey, peak], m["slate"]))
    blue = []
    for z in zs:
        xr = k.lerp(k.RIDGE, z)
        blue.append([(k.joint(z), k.blade(k.joint(z), z) + 9, z), (k.joint(z), k.blade(k.joint(z), z), z), (xr, k.blade(xr, z), z), (k.blue_side(330, z), 330, z), (k.blue_side(420, z), 420, z),
                     (k.blue_side(560, z), k.rear(z) + 0.5, z), (-99, k.rear(z) + 0.5, z), (-97, 105, z)])  # fmt: skip
    blue.append(
        [
            (-50, 101, 664),
            (-50, 95, 665),
            (-94, 99, 653),
            (-105, 330, 664),
            (-108, 420, 664),
            (-110, 560, 662),
            (-64, 560, 674),
            (-52, 105, 665),
        ]
    )
    out.append(geo.loft("f", blue, m["blue"]))
    for x in (-40, 62):
        for y in (135, 470):
            out.append(geo.box("f", (90, 72, k.FOOT + 1), (x, y, 0), m["slate"], 0))
    return out


def solids(m, at, keys, mouse):
    return place(tower(m), at) + place(desk.far(m), keys) + place(desk.far_mouse(m), *mouse)
