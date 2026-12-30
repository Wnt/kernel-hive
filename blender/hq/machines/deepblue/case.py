"""Covers of the two frames of Deep Blue: IBM's perforated front door with its upright groove, the side covers, the acoustic skirts, the
pointed rear door, and the bare frame inside them. The box of the main power switch stands on the front skirt."""

import geo

from machines.deepblue import layout as lay
from machines.deepblue.shape import slab, strip, wall
from machines.ibmz14.pic import ibm_bars


def both(half):
    """Whole plan from its right half."""
    return [(-x, d) for x, d in reversed(half) if x] + [p for p in half]


def tiled():
    return lay.HOLE[0] * 4, lay.HOLE[1] * 7


def front_door(f, m, sheet):
    plan = both(lay.DOOR)
    z0, z1 = lay.DOOR_Z
    e = 7.0
    out = [wall("door_mesh", f, strip(plan, z0 + e, z1 - e), [m["mesh"]], tile=tiled())]
    polys = strip(plan, z0, z0 + e) + strip(plan, z1 - e, z1)
    x, d = plan[-1]
    for s in (-1, 1):  # returns of the edges, their inner flanges
        polys += [([(s * x, d, z0), (s * x, -6, z0), (s * x, -6, z1), (s * x, d, z1)], (s, 0, 0)), ([(s * x, -6, z0), (s * (x - 22), -6, z0), (s * (x - 22), -6, z1), (s * x, -6, z1)], (0, 1, 0)),
                  ([(s * (x - 22), -6, z0), (s * (x - 22), -40, z0), (s * (x - 22), -40, z1), (s * (x - 22), -6, z1)], (-s, 0, 0))]  # fmt: skip
    for z, way in ((z0, -1), (z1, 1)):  # caps, cut at the groove so that each piece is convex
        n = len(plan) // 2
        for half in (plan[:n], plan[n:]):
            polys.append(([(*p, z) for p in half] + [(half[-1][0], -6, z), (half[0][0], -6, z)], (0, 0, way)))
        polys.append(([(*plan[n - 1], z), (*plan[n], z), (plan[n][0], -6, z), (plan[n - 1][0], -6, z)], (0, 0, way)))
        k = z - way * 12
        polys += [([(-345, -6, z), (345, -6, z), (345, -6, k), (-345, -6, k)], (0, 1, 0)), ([(-345, -6, k), (345, -6, k), (345, -30, k), (-345, -30, k)], (0, 0, -way))]  # fmt: skip
    out.append(wall("door_edge", f, polys, [m["black"]]))
    for x, z in lay.LATCH:
        out.append(slab("door_latch", f, x - 35, x + 35, -60.6, -42, z - 28, z + 28, m["black"], 2))
    sheet.rod(0, -26, 0, 5, z0 + 20, z1 - 20, "dark", "z", 8)
    for z in (520, 1740):
        sheet.block(-8, 8, -31, -18, z, z + 20, "dark")
    for z in lay.HINGE:
        sheet.block(318, 340, -58, -8, z - 30, z + 30, "zinc")
    x, z, h = lay.IBM
    sheet.raised([[(x + u * h, z + v * h) for u, v in p] for p in ibm_bars()], -62.4, 2.4, "white")
    x, z, w, h = lay.OVAL
    sheet.plate(x, z, w, h, -62.4, 1.6, "oval", "dark")
    return out


def rear_door(f, m, sheet):
    """Shallow point outwards; the middle fields are perforated (ESTIMATE), the borders plain."""
    half = lay.REAR
    z0, z1 = lay.REAR_Z
    plan = both(half)
    lo, hi = z0 + 60, z1 - 60
    inner = both([half[0], half[1]])
    out = [wall("rear_mesh", f, strip(inner, lo, hi), [m["mesh2"]], True, tiled())]
    polys = strip(inner, z0, lo) + strip(inner, hi, z1)
    polys += strip(half[1:], z0, z1) + strip([(-x, d) for x, d in reversed(half[1:])], z0, z1)
    for z, way in ((z0, -1), (z1, 1)):
        polys.append(([(*p, z) for p in plan], (0, 0, way)))
    x = half[-1][0]
    for s in (-1, 1):
        polys.append(([(s * x, -4, z0), (s * (x - 34), -4, z0), (s * (x - 34), -4, z1), (s * x, -4, z1)], (0, 1, 0)))
        polys.append(
            (
                [(s * (x - 34), -4, z0), (s * (x - 34), -36, z0), (s * (x - 34), -36, z1), (s * (x - 34), -4, z1)],
                (-s, 0, 0),
            )
        )
    out.append(wall("rear_edge", f, polys, [m["beige"]], True))
    for z in (z0 + 20, 520, 1530, z1 - 60):  # cross bars inside, as the catalogue draws them
        out.append(slab("rear_bar", f, -333, 333, -34, -12, z, z + 40, m["beige"], 1, True, 1))
    sheet.plate(338, 1560, 46, 33, lay.REAR[1][1] + (338 - 300) / 67 * 12 - 0.4, 1.4, "oval", "dark")
    return out


def cover(f, m):
    """Side covers with the perforated chamfer at the front and the seam halfway, the top plate."""
    z0, z1 = lay.DOOR_Z
    (a, da), (b, db), (_, dc) = lay.SIDE
    out, polys = [], []
    s0, s1 = lay.SEAM - 4, lay.SEAM + 4
    for s in (-1, 1):
        e = 7
        q = sorted([(s * a, da), (s * b, db)])
        out.append(wall("cover_mesh", f, strip(q, z0 + e, z1 - e), [m["mesh"]], tile=tiled()))
        polys += strip(q, z0, z0 + e) + strip(q, z1 - e, z1)
        polys.append(
            (
                [(s * a, da + 6, z0), (s * (b - 6), db + 3, z0), (s * (b - 6), db + 3, z1), (s * a, da + 6, z1)],
                (s, -1, 0),
                1,
            )
        )
        for x, d0, d1 in ((b, db, s0), (b, s1, dc)):
            polys.append(([(s * x, d0, z0), (s * x, d1, z0), (s * x, d1, z1), (s * x, d0, z1)], (s, 0, 0)))
        i = b - 9
        polys += [([(s * i, s0, z0), (s * i, s1, z0), (s * i, s1, z1), (s * i, s0, z1)], (s, 0, 0), 1)]
        for d, w in ((s0, 1), (s1, -1)):
            polys.append(([(s * b, d, z0), (s * i, d, z0), (s * i, d, z1), (s * b, d, z1)], (0, w, 0)))
        polys += [([(s * b, dc, z0), (s * (b - 26), dc, z0), (s * (b - 26), dc, z1), (s * b, dc, z1)], (0, 1, 0)),
                  ([(s * a, da, z0), (s * a, 0, z0), (s * a, 0, z1), (s * a, da, z1)], (-s, 0, 0))]  # fmt: skip
        for z, way in ((z0, -1), (z1, 1)):
            polys.append(
                (
                    [
                        (s * a, da, z),
                        (s * b, db, z),
                        (s * b, dc, z),
                        (s * (b - 26), dc, z),
                        (s * (b - 26), 0, z),
                        (s * a, 0, z),
                    ],
                    (0, 0, way),
                )
            )
    polys.append(([(-367, 0, z1 - 5), (367, 0, z1 - 5), (367, 912, z1 - 5), (-367, 912, z1 - 5)], (0, 0, 1)))
    polys.append(([(-367, 0, z1 - 5), (367, 0, z1 - 5), (367, 0, z1 - 32), (-367, 0, z1 - 32)], (0, -1, 0)))
    polys.append(([(-367, 912, z1 - 5), (367, 912, z1 - 5), (367, 912, z1 - 32), (-367, 912, z1 - 32)], (0, 1, 0)))
    out.append(wall("cover", f, polys, [m["black"], m["black2"]]))
    return out


def skirts(f, m):
    w, z0, z1, d0, d1 = lay.SKIRT
    panel = slab(f"skirt_front_{f}", f, -w, w, d0, d1, z0, z1, m["blue"], 5, seg=3)
    geo.cut(panel, [slab("c", f, 16 - w, w - 16, d0 + 26, d1 + 50, z0 + 14, z1 - 14, None)], m["black"])
    front = [panel]
    side = [
        slab(f"skirt_side_{f}", f, *sorted((s * (lay.HALF + 1), s * w)), d1 + 2, 912, z0, z1, m["blue"], 4, seg=2)
        for s in (-1, 1)
    ]
    return front, side


def frame(f, m):
    """Uprights, floor and roof of the rack."""
    out = []
    for s in (-1, 1):
        for d0, d1 in ((0, 60), (855, 915)):
            out.append(slab("post", f, *sorted((s * 306, s * lay.HALF)), d0, d1, 100, 1995, m["black"], 2, seg=1))
        out.append(slab("cheek", f, *sorted((s * 350, s * 355)), 60, 855, 100, 1995, m["black"], 0))
    for z0, z1 in ((100, 150), (1945, 1996)):
        out.append(slab("deck", f, -306, 306, 0, 915, z0, z1, m["black"], 1, seg=1))
    return out


def rails(s):
    """What the flash finds behind the door: bright edges of the mounting rails and of the shelves; the casters."""
    for q in (-1, 1):
        s.block(*sorted((q * 303, q * 306.5)), -9, 14, 152, 1940, "zinc")
    for z in [*(z - 1.4 for z in lay.ROWS), lay.ROWS[0] + 177]:
        s.block(-303, 303, 1, 40, z - 1.2, z + 1.0, "shelf")
        s.block(-303, 303, 640, 680, z - 1.2, z + 1.0, "zinc")
    for x in (-310, 310):
        for d in (70, 845):
            s.rod(x, d, 38, 37, x - 16, x + 16, "dark", "x", 14)
            s.block(x - 24, x + 24, d - 26, d + 26, 66, 101, "dark")


def band(s):
    """The bracket of the air filter with IBM's print, and what holds it."""
    z0, z1, d = lay.BAND
    s.front(-350, 350, z0 + 1, z1 - 1, d, "label")
    s.sides(-350, 350, d, -10, z0 + 1, z1 - 1, "black")
    s.block(-264, -155, d - 1.5, d, z0 + 3, z1 - 8, "dark")
    s.rod(-213, 0, z0 + 26, 6, d - 5, d, "zinc2", n=14)
    s.block(-318, -272, d - 5, d, z0 + 2, z1 - 4, "black2")
    s.block(272, 322, d - 6, d, z0 + 2, z1 - 4, "black2")
    s.rod(292, 0, z0 + 30, 8, d - 22, d - 6, "dark", n=14)
    s.rod(292, 0, z0 + 30, 5, d - 30, d - 22, "bright", n=14)


def mains(f, m, s):
    """Dark red box with a rocker in a recess and a window for the lamp (catalogue assembly 13)."""
    x0, x1, z0, z1, d = lay.MAINS
    box = slab(f"mains_{f}", f, x0, x1, d, 15, z0, z1, m["maroon"], 2.5, seg=2)
    notch = geo.box("c", (1000, 200, 200), (*lay.world(f, -366 + 500, -40 + 100, 0)[:2], z0 - 50), None, 0)
    geo.cut(box, [notch])
    geo.cut(box, [geo.box("c", (40, 32, 60), (*lay.world(f, -429, -72, 0)[:2], z1 - 14), None, 0)], m["black2"])
    s.block(-445, -413, -82, -62, z1 - 14.5, z1 - 9, "dark")
    s.block(-442, -416, -80, -64, z1 - 9, z1 - 1, "cream")
    x, y = lay.MAINS_LAMP
    s.block(x - 11, x + 11, y - 8, y + 8, z1 - 1, z1 + 0.9, "grey")
    s.rod(x1, d + 40, z0 + 22, 5, x1, x1 + 4, "bright", "x", 12)
    return [box]
