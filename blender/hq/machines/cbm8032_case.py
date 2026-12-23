"""Lower case of the CBM 8032: base pan, moulded cover with its badge strip, hinge, pedestal, feet.
Working frame of the measurements: x right, y BACK from the lip, z up from the pan bottom (sources file);
`desk` turns that into the desk frame. Panels: see cbm8032.py."""

import math

import geo
from machines import cbm8032_kit as kit

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

Y0, FEET = -243.0, 13.0
WALL, T = 5.0, 1.2  # cover moulding, pan sheet
LB, LT, K, TOP, R = (0.0, 42.2), (6.2, 60.9), (196.8, 105.4), (205.6, 142.0), (485.8, 124.0)
CB, CF = (484.6, 38.1), (485.2, 100.4)  # lower rear corner of the sides, lower edge of the rear face
REAR, HY, HZ = 477.0, 481.2, 97.0
SCREWS = (166.7, 83.3, 0.0, -83.3, -166.7)


def desk(obs):
    """Everything is modelled in the measuring frame and set on the desk once."""
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        geo.move(o, (0, Y0, FEET))
    return obs


def side(y, z, less=0.0):
    return 229.2 - 0.0233 * y - 0.1257 * z - less


def wedge(name, prof, less, mat, r=0.0):
    """Side profile (y, z) skinned between the two leaning side planes."""
    ob = geo.loft(name, [[Vector((s * side(y, z, less), y, z)) for y, z in prof] for s in (-1, 1)], mat)
    if r:
        geo.bevel(ob, r, 3, 40)
    return ob


SLOPE = math.atan2(K[1] - LT[1], K[0] - LT[0])


def deck(ob):
    """From the flat deck plane (x, -distance down the slope from the badge edge, height) on to the slope."""
    ob.data.transform(Matrix.Translation((0, K[0], K[1])) @ Matrix.Rotation(SLOPE, 4, "X"))
    return ob


def badge_plane(x, v, h=0.0):
    d = Vector((TOP[0] - K[0], TOP[1] - K[1])).normalized()
    return Vector((x, K[0] + d.x * v - d.y * h, K[1] + d.y * v + d.x * h))


def strip(m, arts):
    """Badge strip, its two upper corners cut; the art is the rectangle round it."""
    pts = kit.round_poly([(-187, 1.7), (187, 1.7), (182.4, 30.0), (176.6, 34.3), (-176.6, 34.3), (-182.4, 30.0)], [0.4, 0.4, 2, 2, 2, 2], 2)
    n, up, o = badge_plane(0, 0, 1) - badge_plane(0, 0), badge_plane(0, 1) - badge_plane(0, 0), badge_plane(0, 0)
    ob = geo.loft("strip", [[badge_plane(x, v, h) for x, v in pts] for h in (0.05, 0.5)], m["plate"])
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["badge"][0]
    for p in ob.data.polygons:
        top = p.normal.dot(n) > 0.9
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u, v = c.x / 374 + 0.5, ((c - o).dot(up) - 1.7) / 32.6
            lay[li].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v) if top else (u0 + 0.002, v0 + 0.002)
    return ob


HOLE = (195.0, 105.0, 335.0)  # opening up to the monitor: w, d, middle y


def cover(m, wells):
    """Structural-foam cover, open below and at the rear below the hinge face. `wells`: outlines cut through the deck."""
    prof = [LB, LT, K, TOP, R, CB]
    out = kit.round_poly(prof[::-1], [1.5, 4.0, 3.0, 2.0, 3.0, 1.2], 3)
    ob = wedge("cover", out, 0, m["paint"], 2.6)
    i = kit.inset_poly(prof, WALL)
    down = [(i[0][0] - 3, 0.0), i[0], i[1], i[2], i[3], i[4], (i[4][0] + 0.2, CF[1]), (520.0, CF[1]), (520.0, 0.0)]
    geo.cut(ob, [wedge("inner", kit.round_poly(down, 0.6, 1), WALL, None)], m["inner"])
    for pts in wells:
        geo.cut(ob, [deck(geo.prism("hole", pts, "z", -22, 30, None))])
    w, d, y = HOLE
    geo.cut(ob, [geo.box("hole", (w, d, 60), (0, y, 110), None, 0)])
    o = [ob]
    # rim round the opening and the stiffening ribs of the sides, seen when the cover is up
    top = [Vector((sx * w / 2, y + sy * d / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def under(p, drop):
        return Vector((p.x, p.y, TOP[1] + (p.y - TOP[0]) * (R[1] - TOP[1]) / (R[0] - TOP[0]) - drop))

    grow = [Vector((math.copysign(5, p.x), math.copysign(5, p.y - y), 0)) for p in top]
    o.append(geo.loft("rim", [[under(p, a) for p in top] if g == 0 else [under(p + q, a) for p, q in zip(top, grow, strict=True)]
                              for g, a in ((0, 4.6), (0, 12), (1, 12), (1, 4.6))], m["inner"], closed=True))  # fmt: skip
    for s in (-1, 1):
        x = side(330, 100, WALL)
        o.append(geo.prism("sderib", [(s * (x + 2), 62), (s * (x - 5), 118), (s * (x - 30), 126)][::s], "y", 328, 333, m["inner"]))
    for x in (-72, 72):  # screw posts of the keyboard plate
        o.append(geo.cylinder("post", 4.2, 0, 14, "z", m["inner"], (0, 0), 10))
        geo.move(o[-1], (x, -58, -17))
        deck(o[-1])
    for x in SCREWS:
        o.append(kit.screw(m, x, CF[0], 107.6, 4.1, 25 + x * 7 % 60))
    return o


def pan(m):
    """Base pan of black sheet, open at the top; the rear wall carries the hinge."""
    W = 202.6
    prof = [(18.5, 0), (REAR, 0), (REAR, 94.6), (470, 94.6), (420, 47), (6.4, 47)]
    ob = geo.prism("pan", prof, "x", -W, W, m["pan"])
    geo.bevel(ob, 1.6, 2, 35)
    fl = Vector((6.4 - 18.5, 47)).normalized()
    a = Vector((18.5, 0)) + Vector((T, T))
    i = [tuple(a), (REAR - T, T), (REAR - T, 200), (430, 200), tuple(a + fl * 180)]
    geo.cut(ob, [geo.prism("in", i, "x", -W + T, W - T, None)])
    o = [ob]
    for s in (-1, 1):
        lug = geo.box("lug", (15, 26, T), (s * 209.5, 72, 37), m["pan"], 0)
        geo.cut(lug, [geo.prism("c", geo.rrect(5, 12, 2.45, 2, s * 210.5, 72), "z", 30, 45, None)])
        o.append(lug)
    return o


def pedestal(m):
    """Neck between cover and monitor, with its gussets and the two screws at the rear."""

    def z(y, up):
        return (159.1 - 0.0604 * (y - 215.3) + 1.0) if up else (142.0 - 0.0642 * (y - 205.6) - 1.5)

    a, b, w = 251.0, 446.0, 152.0
    pts = [(-w, a), (w, a), (w, b), (-w, b)]
    ob = geo.hull("pedestal", [(x, y, z(y, 0)) for x, y in pts], [(x, y, z(y, 1)) for x, y in pts], m["paint"], 1.4, 2)
    geo.cut(ob, [geo.box("c", (HOLE[0], HOLE[1], 80), (0, HOLE[2], 100), None, 0)])
    o = [ob]
    for x in (-120, -88, 88, 120):
        o.append(geo.prism("gusset", [(b - 2, z(b, 0)), (b + 21, z(b + 20, 0)), (b + 8, z(b, 1)), (b - 2, z(b, 1))], "x", x - 2, x + 2, m["paint"]))  # fmt: skip
    for x in (-104, 104):
        o.append(kit.screw(m, x, b, (z(b, 0) + z(b, 1)) / 2, 4.4, 30 + x))
    return o


def feet(m):
    return [kit.foot(m, x, y, 0.0, 13.6, FEET) for x in (-150, 150) for y in (100, 417)]
