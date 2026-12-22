"""Amiga 1000 mouse: x = 0 the middle, y = 0 the rear edge towards the hand, +y the cord end."""

import math

import geo
from commodore import plate
from machines import a1000_rear as rear

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, D, H = 62.0, 96.0, 33.0
CORD = (0, D + 15, 12.0)


def mouse(m, arts):
    c = m["mouse"]

    def lp(q, z):
        return geo.xy(geo.rrect(W - 2 * q, D - 2 * q, max(5 - q, 1), 5, 0, D / 2), z)

    low = geo.loft("mlow", [lp(2.5, 1.2), lp(0.8, 1.6), lp(0, 3), lp(0, 12.5)], c, True, False)
    # the flat top strip runs from 25.5 off the rear edge to the cord end, sloping down
    a, b = 18.6, 25.5
    top = [Vector((x, y, H - (y - b) * (H - 24) / (D - 6 - b))) for x, y in geo.rrect(2 * a, D - 6 - b, 0.8, 3, 0, (b + D - 6) / 2)]
    shell = geo.loft("mtop", [geo.xy(geo.rrect(W, D, 5, 3, 0, D / 2), z) for z in (10, 14)] + [top], c, False, True)
    geo.bevel(shell, 1.2, 2, 25)
    out = [low, shell]
    lean = -math.degrees(math.atan((H - 24) / (D - 6 - b)))
    for s in (-1, 1):
        at = (s * 11.7, 77.5, 26.1)
        geo.cut(shell, [geo.move(geo.box("s", (15.2, 23.6, 12), (0, 0, -5), None, 0), at, (lean, 0, 0))], m["joint"])
        out.append(geo.move(button(m), at, (lean, 0, 0)))
    for x in (-20, 20):
        for y in (20, 84):
            out.append(geo.cylinder("mpad", 5.4, 0.5, 1.6, "z", m["strip"], (x, y), 18))
    out.append(geo.cylinder("mring", 15.5, 0.9, 1.8, "z", c, (0, 42), 28))
    out.append(geo.cylinder("mball", 7, 0.7, 1.7, "z", m["cord"], (0, 42), 20))
    out.append(plate(m, arts, "mouselab", 42, 11, (0, 70, 1.1), (-1, 0, 0), (0, 1, 0)))
    for o in rear.relief(c, 0, 16, 6.6, 4.4, 5):
        out.append(geo.move(o, (0, D - 1, 12)))
    return out


def button(m):
    """Low at the cord end, with a raised, bent lip at the finger end."""
    prof = [(-11.4, -4), (-11.4, 0.6), (-8.6, 2.6), (-7.4, 2.9), (-3, 2.1), (11.4, 1.4), (11.4, -4)]
    ob = geo.prism("mkey", prof, "x", -7.2, 7.2, m["button"])
    geo.bevel(ob, 0.8, 2, 20)
    return ob


def far(mat):
    mid = [(-31, 0, 14), (31, 0, 14), (31, 96, 14), (-31, 96, 14)]
    return [geo.hull("f", [(x, y, 1) for x, y, _z in mid], mid, mat), geo.hull("f", mid, [(-18.6, 25.5, 33), (18.6, 25.5, 33), (19, 90, 25), (-19, 90, 25)], mat)]
