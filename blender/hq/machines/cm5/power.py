"""Power bay of a CM-5 cabinet, behind the louvred door: places from fig 11 of the Field Service Guide, looks are ESTIMATES.
Seen from the rear the supplies stand in the left half and the breakers at the right, next to the corner."""

import geo
from machines.cm5 import layout as lay
from machines.cm5.shape import slab

Y = lay.BAY[3]
SUPPLIES = (1921, 1750, 1443, 1277, 980, 809, 501, 335)  # middles of the eight pairs, PS5/6 at the top
BREAKERS = (1814, 1697, 1575, 1448, 1248, 1131, 1009, 819, 692, 565)  # pairs CB3/4 to CB21/22
SUPPLY_X = (512, 392, 246)  # left edge of the pair as seen from the rear, the split, its right edge


def frame(m):
    z0, z1 = 66, lay.DOOR[3] - 32
    x0, x1 = lay.BAY[0], lay.BAY[1]
    return [
        slab("bay_back", x0 + 2, x1 - 1, Y - 2, Y + 4, z0, z1, m["cm_dark"], 0),
        slab("bay_post", x0, x0 + 24, Y, Y + 46, z0, z1, m["cm_zinc"], 0),
        slab("bay_post", x1 - 22, x1 - 2, Y, Y + 46, z0, z1, m["cm_zinc"], 0),
        slab("bay_side", x0 - 4, x0, lay.BAY[2], Y + 46, z0, z1, m["cm_zinc"], 0),
    ]


def pair(m, arts, z, side=None):
    """Two supplies: one with its fan, one narrow. `side` 0 or 1 gives one of them."""
    a, s, b = SUPPLY_X
    out = []
    if side in (None, 0):
        x = (a + s) / 2
        out += [slab("supply", s + 1, a, Y + 4, Y + 34, z - 66, z + 66, m["cm_box"], 0),
                geo.decal("fan", 104, 104, (x, Y + 34.6, z), (-1, 0, 0), (0, 0, 1), m["print"], arts["xt"]["fan"])]  # fmt: skip
    if side in (None, 1):
        x = (s + b) / 2
        out += [slab("supply", b, s - 1, Y + 4, Y + 34, z - 66, z + 66, m["cm_box"], 0),
                slab("grip", x - 8, x + 8, Y + 34, Y + 50, z - 40, z + 40, m["cm_black"], 0),
                *(slab("stud", x + d - 5, x + d + 5, Y + 34, Y + 40, z + 48, z + 58, m["cm_copper"], 0) for d in (-36, 36))]  # fmt: skip
    return out


def breakers(m):
    x0, x1 = 88, 206
    out = [slab("breaker_plate", x0, x1, Y + 4, Y + 22, 470, 1990, m["cm_zinc"], 0)]
    for z in BREAKERS:
        for s in (-1, 1):
            x = (x0 + x1) / 2 + s * 22
            out += [
                slab("breaker", x - 19, x + 19, Y + 22, Y + 30, z - 38, z + 38, m["cm_black"], 0),
                slab("toggle", x - 7, x + 7, Y + 30, Y + 42, z + 2, z + 20, m["cm_white"], 0),
            ]
    return [
        *out,
        slab("main_breaker", 76, 214, Y + 4, Y + 40, 150, 270, m["cm_black"], 0),
        slab("main_toggle", 100, 190, Y + 40, Y + 56, 212, 230, m["cm_white"], 0),
    ]


def bay(m, arts):
    return frame(m) + breakers(m) + [o for z in SUPPLIES for o in pair(m, arts, z)]
