"""What swings out of the DataRover 840 to prop it up: the cover hangs on a hinge block at the rear edge, the strut folds out of the underside
and its end holds the cover's tab. Written folded away, in the frame of datarover_layout.py; also the stylus."""

import math

import geo
from machines import datarover_layout as lay
from machines.datarover_unit import rod
from machines.palm_unit import block

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None


def about(p, deg):
    """Turn about the x axis through the point p of the y z plane."""
    at = Matrix.Translation((0, *p))
    return at @ Matrix.Rotation(math.radians(deg), 4, "X") @ at.inverted()


def hinge_block(m, arts):
    x0, x1 = lay.BLOCK
    side = [(-6.9, -18.8), (-1.2, -18.8), (-0.35, -18.4), (0.0, -17.6), (0.0, -2.6), (-0.25, -1.4), (-0.95, -0.55), (-2.1, -0.15), (-5.2, -0.15), (-6.5, -0.7), (-6.9, -1.8)]
    ob = geo.prism("block", side, "x", x0, x1, m["case"], 0.25, 2)
    geo.cut(ob, [block("c", (99.6, -4.9, -18.2), (116.0, 1, -10.4), None)])
    geo.cut(ob, [block("c", (99.6, -9, -19.4), (116.0, -4.8, -12.6), None)])  # it goes on to the inner side as an opening
    ob2 = block("block", (100.7, -2.4, -14.2), (115.6, -1.3, -10.6), m["case"], 0.15, 1)
    x, z = 107.6, -7.2
    geo.cut(ob, [rod("c", "y", -8, -5.6, (x, z), 2.5, None, 24)], m["void"])
    screw = rod("block_screw", "y", -6.6, -5.5, (x, z), 2.1, m["screw"], 18, 0.2)
    for w, h in ((2.4, 0.5), (0.5, 2.4)):
        geo.cut(screw, [block("c", (x - w / 2, -7, z - h / 2), (x + w / 2, -6.2, z + h / 2), None)])
    # seen when it is swung out, with the unit's front down
    d = geo.decal("block_reset", 9.4, 3.6, (123.2, -6.94, -12.6), (1, 0, 0), (0, 0, 1), m["decal"], arts["reset"][0])
    pins = [rod("block_pin", "x", a, b, lay.PIN, 1.2, m["case"], 14) for a, b in ((x0 - 0.7, x0 + 1), (x1 - 1, x1 + 0.7))]
    return [ob, ob2, screw, d, *pins]


def cover_outline():
    a, b, r = 50.0, 164.6, 3.9
    lo, n = -96.1, 24
    front = []
    for i in range(n + 1):
        x = a + r + (b - a - 2 * r) * i / n
        front.append((x, lo - 4.2 * math.sin(math.pi * i / n)))
    x, y, q = 107.4, -100.0, 6.4
    tab = [(x + q * 1.05 * math.cos(math.pi + math.pi * i / 14), y - 0.2 + (q - 0.1) * math.sin(math.pi + math.pi * i / 14)) for i in range(15)]
    front = [p for p in front if p[0] < x - q * 1.05 - 0.4] + tab + [p for p in front if p[0] > x + q * 1.05 + 0.4]
    (p0, p1), (p2, p3) = lay.BARRELS
    top = [(b, -8.4), (p3, -8.4), (p3, -2.2), (p2, -2.2), (p2 - 0.4, -8.2), (p1 + 0.4, -8.2), (p1, -2.2), (p0, -2.2), (p0, -8.4), (a, -8.4)]
    return [*lay.corner(a + r, lo + r, r, 180, 4)[:-1], *front, *lay.corner(b - r, lo + r, r, 270, 4)[1:], *top]


def cover(m, arts):
    out = [geo.prism("cover", cover_outline(), "z", lay.RECESS + 0.08, -0.06, m["case"], 0.3, 2)]
    for a, b in lay.BARRELS:
        out.append(rod("cover_barrel", "x", a, b, lay.PIN, 2.14, m["case"], 28, 0.35))
        out.append(block("cover_barrel", (a, -8.0, -1.7), (b, -2.2, -0.06), m["case"], 0.2, 1))
    rect, k = arts["rover"]
    out.append(geo.decal("cover_name", 30, 30 / k, (107.4, -92.6, -0.03), (1, 0, 0), (0, 1, 0), m["decal"], rect))
    return out


def strut(m):
    x0, x1 = lay.STRUT
    y0, z = lay.FOOT[0], lay.FLOOR
    side = [(y0 - 0.9, z + 0.5), (y0 - 0.4, z), (-0.5, z), (0.0, z + 0.5), (-0.1, -20.6), (-0.9, -19.9), (-1.5, -20.6), (-1.7, z + 2.0), (-2.2, z + 1.9), (y0 - 0.4, z + 1.9), (y0 - 0.9, z + 1.4)]
    ob = geo.prism("strut", side, "x", x0, x1, m["case"], 0.2, 2)
    # three pits: the cover's tab stands in one of them
    geo.cut(ob, [geo.loft("c", [[Vector((x + r * math.cos(t), -11.0 + r * math.sin(t), q)) for t in (2 * math.pi * i / 16 for i in range(16))] for r, q in ((1.7, z + 2.5), (1.7, z + 1.88), (1.2, z + 1.0))], None) for x in (102.4, 107.4, 112.4)], m["void"])
    out = [ob, *(block("strut_foot", (a, b, z - 0.6), (a + 10.4, b + 3.6, z + 0.4), m["rubber"], 0.3, 2) for a, b in ((84.4, -5.6), (119.0, -5.6)))]
    out.append(rod("strut_pin", "x", x0 - 0.3, x1 + 0.3, lay.FOOT, 1.0, m["case"], 12))
    # a shallow round pad on its inner side, see through the gap under the machine
    out.append(geo.loft("strut_pad", [[Vector((107 + r * math.cos(t), -52 + r * 0.9 * math.sin(t), q)) for t in (2 * math.pi * i / 28 for i in range(28))] for r, q in ((8.0, z + 1.8), (7.9, z + 2.1), (7.4, z + 2.2))], m["case"]))
    return out


def unfold(blocks, lid, foot):
    """From folded away to the state it stands in."""
    turn = about(lay.HINGE, lay.BLOCK_TURN)
    for o in blocks:
        o.data.transform(turn)
    for o in lid:
        o.data.transform(turn @ about(lay.PIN, lay.COVER_TURN))
    for o in foot:
        o.data.transform(about(lay.FOOT, lay.STRUT_TURN))


# --- stylus ----------------------------------------------------------------

PEN = 115.0


def stylus(m):
    """Along x from its point at 0, lying on z = 0. The point is a part of its own behind two notches."""

    def slice_(x, w, h, r):
        return [Vector((x, y, z)) for y, z in geo.rrect(w, h, min(r, w * 0.49, h * 0.49), 3, 0, 2.7)]

    tip = [slice_(*q) for q in ((0, 1.0, 1.0, 0.5), (0.6, 1.7, 1.6, 0.8), (4, 3.2, 2.7, 1.3), (10, 5.3, 4.1, 1.5), (16, 6.7, 5.0, 1.4), (20.6, 7.2, 5.3, 1.3))]
    out = [geo.loft("stylus", tip, m["case"]), geo.loft("stylus", [slice_(20.5, 6.4, 4.6, 1.2), slice_(21.3, 6.4, 4.6, 1.2)], m["void"])]
    body = ((21.1, 7.2, 5.3, 1.3), (30, 7.3, 5.4, 1.3), (96, 7.0, 5.4, 1.2), (113.6, 6.6, 5.2, 1.2), (114.6, 6.0, 4.6, 1.2), (PEN, 5.0, 3.6, 1.2))
    out.append(geo.loft("stylus", [slice_(*q) for q in body], m["case"]))
    # the clip: a bar that springs from the end and stands clear of the barrel
    side = [(97.0, 6.0), (97.0, 7.6), (97.6, 7.9), (111, 7.7), (114.4, 6.9), (115.0, 5.6), (114.4, 4.4), (109, 5.0), (108.4, 5.9)]
    clip = geo.loft("stylus", [[Vector((x, y, z)) for x, z in side] for y in (-2.0, 2.0)], m["case"])
    geo.bevel(clip, 0.25, 2)
    return [*out, clip]


def far(m):
    k = m["case"]
    a, b = lay.STRUT
    x0, x1 = lay.BLOCK
    blocks = [geo.prism("f", [(-6.9, -18.8), (0, -18.8), (0, -1), (-6.9, -1)], "x", x0, x1, k)]
    pts = [(50, -8), (50, -95), (65, -98.5), (100.5, -100.2), (102, -105), (107.4, -106.4), (112.8, -105), (114.3, -100.2), (149, -98.5), (164.6, -95), (164.6, -8), (151, -8), (151, -1.5), (63, -1.5), (63, -8)]
    lid = [geo.prism("f", pts, "z", -1.62, -0.06, k), *(rod("f", "x", p, q, lay.PIN, 2.1, k, 8) for p, q in lay.BARRELS)]
    z = lay.FLOOR
    foot = [geo.prism("f", [(-103.9, z), (0, z), (-0.6, -20), (-1.6, z + 1.9), (-103.9, z + 1.9)], "x", a, b, k)]
    pen = [geo.loft("f", [[Vector((x, y, z)) for y, z in geo.rrect(w, h, 0.4, 1, 0, 2.7)] for x, w, h in ((0, 1, 1), (18, 7, 5.2), (113, 6.8, 5.2), (PEN, 5, 3.6))], k),
           block("f", (97, -2, 5.2), (114, 2, 7.7), k)]
    return blocks, lid, foot, pen
