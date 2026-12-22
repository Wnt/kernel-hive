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

    low = geo.loft("mlow", [lp(2.5, 1.2), lp(0.8, 1.6), lp(0, 3), lp(0, 11.4), lp(0.2, 11.6), lp(1.6, 11.6)], c, True, False)
    core = geo.loft("mjoint", [lp(0.35, 11.4), lp(0.35, 13.4)], m["joint"], False, False)  # one dark joint all the way round
    # the flat top strip runs from 25.5 off the rear edge to the cord end, sloping down
    a, b = 18.6, 25.5
    top = [Vector((x, y, H - (y - b) * (H - 24) / (D - 6 - b))) for x, y in geo.rrect(2 * a, D - 6 - b, 0.8, 3, 0, (b + D - 6) / 2)]
    shell = geo.loft("mtop", [geo.xy(geo.rrect(W, D, 5, 3, 0, D / 2), z) for z in (12.5, 14.6)] + [top], c, False, True)
    geo.bevel(shell, 1.2, 2, 25)
    out = [low, core, shell]
    lean = -math.degrees(math.atan((H - 24) / (D - 6 - b)))
    for s in (-1, 1):
        at = (s * 11.7, 77.5, 26.1)
        geo.cut(shell, [geo.move(geo.box("s", (15.2, 23.6, 12), (0, 0, -5), None, 0), at, (lean, 0, 0))], m["joint"])
        out.append(geo.move(button(m), at, (lean, 0, 0)))
    for x in (-20, 20):
        for y in (20, 84):
            out.append(geo.cylinder("mpad", 5.4, 0.5, 1.6, "z", m["peach"], (x, y), 18))
    out += [*ball(m), *(o for x in (-11.5, 11.5) for o in screw(m, x, 91.5))]
    out.append(plate(m, arts, "mouselab", 42, 11, (0, 70, 1.1), (-1, 0, 0), (0, 1, 0)))
    for o in rear.relief(c, 0, 16, 6.6, 4.4, 5):
        out.append(geo.move(o, (0, D - 1, 12)))
    return out


def ball(m):
    """D-shaped plate that holds the ball, with two arrow grips."""
    r, cy = 17.0, 42.0
    pts = [(r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    d = [(-r, 31), (-7, 31), (-5, 28.6), (5, 28.6), (7, 31), (r, 31)]
    out = [geo.prism("mplate", [*pts, *d], "z", 0.75, 1.8, m["mouse"], 0.3, 1), geo.cylinder("mhole", 7.4, 0.68, 1.5, "z", m["joint"], (0, cy - 1), 20), geo.cylinder("mball", 5.6, 0.6, 1.5, "z", m["ball"], (0, cy - 1), 16)]
    for s in (-1, 1):
        out += [geo.box("mgrip", (4.4, 0.7, 0.5), (s * 11.6, cy + 5 - 1.7 * i, 0.45), m["line"], 0) for i in range(5)]
        out.append(geo.prism("marrow", [(s * 11.6 - 2.2, cy - 4), (s * 11.6, cy - 7), (s * 11.6 + 2.2, cy - 4)], "z", 0.45, 0.95, m["line"]))
    return out


def screw(m, x, y):
    return [geo.cylinder("mscrew", 2.3, 0.7, 1.7, "z", m["steel"], (x, y), 14)] + [geo.decal("mcross", w, d, (x, y, 0.64), (1, 0, 0), (0, -1, 0), m["void"], (0, 0, 0, 0)) for w, d in ((2.8, 0.6), (0.6, 2.8))]


def button(m):
    """Low at the cord end, with a raised, bent lip at the finger end."""
    prof = [(-11.4, -4), (-11.4, 0.6), (-8.6, 2.6), (-7.4, 2.9), (-3, 2.1), (11.4, 1.4), (11.4, -4)]
    ob = geo.prism("mkey", prof, "x", -7.2, 7.2, m["button"])
    geo.bevel(ob, 0.8, 2, 20)
    return ob


def far(mat):
    mid = [(-31, 0, 14), (31, 0, 14), (31, 96, 14), (-31, 96, 14)]
    return [geo.hull("f", [(x, y, 1) for x, y, _z in mid], mid, mat), geo.hull("f", mid, [(-18.6, 25.5, 33), (18.6, 25.5, 33), (19, 90, 25), (-19, 90, 25)], mat)]
