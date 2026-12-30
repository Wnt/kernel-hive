"""Cabinet of the АЦПУ-128: lower cabinet with its door, the two fixed boxes above it, the lid between them, the operating plate."""

import math

import bits
import geo
from machines.acpu128 import layout as lay
from machines.consul254.case import inset
from parts import wide

HW, HD = lay.W / 2, lay.D / 2


def profile(d=0.0, foot=None):
    """Side of the upper part in (y, z), d mm inside its outer faces."""
    (a, b), (c, e) = lay.SLOPE
    return inset([(a, b if foot is None else foot), (c, e), (HD, e), (HD, b if foot is None else foot)], d)


def lower(m):
    """Sheet cabinet, hollow: sides, back, deck, floor and a dark plinth."""
    z0, z1, t = 62, lay.DECK - 2, 2
    y0, y1 = lay.FRONT + 4, HD
    h, mid = z1 - z0, (y0 + y1) / 2
    out = [geo.box("low_side", (18, y1 - y0, h), (s * (HW - 9), mid, z0), m["grey"], 2, 2) for s in (-1, 1)]
    out.append(geo.box("low_back", (lay.W - 38, t, h - 4), (0, HD - 4, z0 + 2), m["grey"], 0))
    vents = [geo.box("s", (5, 12, 70), (x, HD - 4, 560), None, 0) for x in range(-330, 331, 20)]
    geo.cut(out[-1], vents, m["dark"])
    deck = geo.box("low_deck", (lay.W - 6, lay.D - 14, 13), (0, 6, lay.DECK - 13), m["grey"], 2, 2)
    geo.cut(deck, [geo.box("c", (440, 330, 40), (lay.MID, 20, lay.DECK - 20), None, 3)], m["dark"])  # paper and leads pass here
    geo.cut(deck, [geo.cylinder("c", 11, lay.DECK - 30, lay.DECK + 10, "z", None, (x, 62), 16) for x in (lay.LID[0] + 20, lay.LID[1] - 20)], m["dark"])
    out += [deck, geo.box("low_floor", (lay.W - 38, lay.D - 30, 4), (0, 6, z0 + 2), m["grey"], 0)]
    out.append(geo.box("plinth", (lay.W - 40, lay.D - 70, 62), (0, 10, 0), m["dark"], 2, 1))
    return out


def door(m, arts):
    """The large plain door of the lower cabinet with its small latch at the lower right."""
    out = [geo.box("door", (lay.W - 6, 20, 640), (0, lay.FRONT + 10, 80), m["grey"], 4, 3)]
    k = bits.Kit(arts["flat"])
    k.at(HW - 34, lay.FRONT, 178)
    k.box(15, 5, 62, "tan", y=-1.5, z=-31, taper=1.5)
    k.tube([(5, -4.5), (5, -6), (4, -6.6)], "bright", "y", 14)
    k.box(1.4, 0.4, 7, "deep", y=-6.7, z=-3.5)
    out.append(k.make("door_latch", m["flat"]))
    out.append(geo.cylinder("door_knob", 27, lay.FRONT - 34, lay.FRONT - 14, "y", m["black"], (-292, 470), 28, 5))
    out.append(geo.cylinder("door_shaft", 6, lay.FRONT - 15, lay.FRONT + 2, "y", m["steel"], (-292, 470), 12))
    return out


def left_box(m):
    """The flat box at the left: a plain inner half and an outer cover with a coarse coat."""
    a, b = lay.LEFT
    ob = geo.prism("left", profile(4), "x", a + 22, b, m["grey"], 3, 2)
    return [ob, geo.prism("left_cover", profile(), "x", a, a + 20, m["coarse"], 5, 3), geo.box("left_foot", (80, 660, 14), ((a + b) / 2, 10, lay.DECK - 1), m["grey"], 1, 1)]


def right_box(m, arts):
    """Hollow box at the right, open to the left; its front carries the plate."""
    a, b = lay.RIGHT
    ob = geo.prism("right", profile(), "x", a, b, m["grey"], 5, 3)
    geo.cut(ob, [geo.prism("c", profile(4), "x", a - 30, b - 4, None)], m["dark"])
    foot = geo.box("right_foot", (b - a - 12, 676, 14), ((a + b) / 2, 4, lay.DECK - 1), m["grey"], 1, 1)
    x, w, _h = lay.PLATE
    y, z = lay.face(lay.PLATE_UP, 0.5)
    lean = math.radians(lay.lean())
    up = (0, math.sin(lean), math.cos(lean))
    return [ob, foot, wide(m, arts, "plate", w, (x, y - 0.6, z), (1, 0, 0), up)]


def _onplate(ob, x, v):
    """Something made round the origin with its back at y = 0, set on the plate x mm from its left edge and v mm below its top."""
    cx, w, h = lay.PLATE
    y, z = lay.face(lay.PLATE_UP + h / 2 - v, 1.0)
    geo.move(ob, (0, 0, 0), (-lay.lean(), 0, 0))
    return geo.move(ob, (cx - w / 2 + x, y, z))


def panel(m, arts):
    """Three lamps and six buttons: (lamps, buttons), each [object, where]."""
    lamps, keys = [], []
    rims = bits.Kit(arts["flat"])
    for x, c in ((26, "lens_red"), (78, "lens_green"), (131, "lens_red")):
        ob = geo.loft("lens", [[geo.Vector((r * math.cos(t), y, r * math.sin(t))) for t in [2 * math.pi * i / 20 for i in range(20)]] for r, y in ((6.6, 0), (6.6, -2.4), (5.6, -5), (3.4, -6.6), (1, -7))], m[c])  # fmt: skip
        lamps.append(_onplate(ob, x, 20))
        y, z = lay.face(lay.PLATE_UP + lay.PLATE[2] / 2 - 20, 0.8)
        rims.at(lay.PLATE[0] - lay.PLATE[1] / 2 + x, y, z, 0, 0, -lay.lean()).tube([(8.2, 0.4), (8.2, -1.6), (6.9, -2.2)], "steel", "y", 20)
    for i, c in enumerate(("black", "red", "black", "red", "black", "black")):
        side = [(-4.4, -19), (-9, -19), (-10.5, -17), (-10.5, 17), (-9, 19), (-4.4, 19)]
        if i == 5:  # the rocker stands with its upper end out
            side = [(-4.4, -19), (-6, -19), (-7, -17), (-14, 17), (-13, 19), (-4.4, 19)]
        ob = geo.prism("key", side, "x", -11.2, 11.2, m[c], 1.4, 2)
        keys.append(_onplate(ob, 20 + 25 * i, 57.5))
    y, z = lay.face(lay.PLATE_UP + lay.PLATE[2] / 2 - 57.5, 0.8)
    for i in range(7):  # the wells in which the buttons move
        rims.at(lay.PLATE[0] - lay.PLATE[1] / 2 + 7.5 + 25 * i, y, z, 0, 0, -lay.lean()).box(1.6, 5.2, 40.6, "deep", y=-2.4, z=-20.3)
    for v in (-20.3, 19.5):
        rims.at(lay.PLATE[0] - lay.PLATE[1] / 2 + 82.5, y, z, 0, 0, -lay.lean()).box(151.6, 5.2, 0.8, "deep", y=-2.4, z=v)
    rims.at()
    return lamps, keys, [rims.make("rims", m["flat"])]


BADGE = (((155, 193), (285, 205)), ((290, 207), (318, 166), (350, 166), (385, 209), (660, 216), (680, 171), (758, 171), (742, 211), (905, 215)), ((306, 190), (366, 190)),
         ((490, 163), (484, 211)), ((564, 163), (560, 222)), ((852, 168), (848, 213)), ((918, 168), (905, 272), (955, 215), (1555, 229)),
         ((1070, 170), (1062, 219)), ((1172, 177), (1250, 177), (1176, 213), (1232, 217)), ((1350, 220), (1352, 178), (1432, 178), (1426, 222)), ((1348, 198), (1428, 198)))  # fmt: skip


def lid(m):
    """The cover over the print unit: sloping front and a strip of top in one piece, two rods that guide it."""
    a, b = lay.LID
    (y0, z0), (y1, z1) = lay.SLOPE
    side = [(y0, z0 + 4), (y1, z1), (lay.LID_REAR, z1), (lay.LID_REAR, z1 - 26), (lay.LID_REAR - 3, z1 - 26)]
    q = inset([(y0, z0 + 4), (y1, z1), (lay.LID_REAR, z1), (lay.LID_REAR, z0 + 4)], 3)
    ob = geo.prism("lid", side[:3] + [(lay.LID_REAR, z0 + 4)], "x", a, b, m["grey"], 4, 3)
    q[0], q[3] = (q[0][0] - 9, z0 - 25), (lay.LID_REAR + 40, z0 - 25)
    q[2] = (lay.LID_REAR + 40, q[2][1])
    geo.cut(ob, [geo.prism("c", q, "x", a + 3, b - 3, None)], m["grey"])
    out = [ob]
    for x in (a + 20, b - 20):
        out.append(geo.cylinder("lid_rod", 6, 660, lay.TOP - 4, "z", m["steel"], (x, 62), 12))
    lean = lay.lean()
    y, z = lay.face(78, 1.2)
    for path in BADGE:
        o = geo.pipe("lid_badge", [((p[0] - 155) * 0.149, (222 - p[1]) * 0.149) for p in path], 1.6, 0, m["badge"], 6)
        out.append(geo.move(o, (a + 78, y, z), (-lean, 0, 0)))
    return out


def rear(m):
    """Fixed top behind the lid and the back of the upper part."""
    a, b = lay.LID
    y = lay.LID_REAR + 2
    top = geo.box("rear_top", (b - a + 4, HD - y, 3), ((a + b) / 2, (HD + y) / 2, lay.TOP - 4), m["grey"], 0.8, 1)
    back = geo.box("rear_back", (b - a + 4, 3, lay.TOP - lay.DECK - 5), ((a + b) / 2, HD - 3, lay.DECK), m["grey"], 0.8, 1)
    slots = [geo.box("s", (5, 12, 90), (x, HD - 3, 960), None, 0) for x in range(a + 60, b - 50, 20)]
    geo.cut(back, slots, m["dark"])
    return [top, back]


def cables(m):
    """Signal lead and mains lead out of the foot of the back. No picture shows the rear: ESTIMATE."""
    out = []
    for x, r, c in ((150, 11, "black"), (190, 11, "black"), (330, 6, "black")):
        s = -1 if r > 8 else 1
        f = 22 if x == 190 else 0  # the second lead ends farther out, above the first
        path = [(x, HD - 8, 110), (x, HD + 15, 104), (x, HD + 24, 60), (x + 10 * s, HD + 25, r + 4 + f), (x + 60 * s, HD + 26, r + 1 + f), (x + (150 + 3 * f) * s, HD + 26, r + 1 + f)]
        out.append(geo.tube("lead", path, r, m[c], 8, 4))
        out.append(geo.box("lead_plug", (46, 24, 26), (x + (170 + 3 * f) * s, HD + 26, f), m[c], 4, 2))
        out.append(geo.box("lead_gland", (30, 8, 30), (x, HD, 95), m["steel"], 3, 1))
    return out
