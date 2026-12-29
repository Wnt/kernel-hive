"""What belongs to the case of the Workgroup Server 95 and shows only when it is open: rails, board holders, floor ribs, the contact
strip of the slots, the light pipe, and the steel lining of the side cover with its card guides. Tower's own frame."""

import geo
from machines import wgs95_layout as lay
from machines import wgs95_rear as rear
from machines.wgs95_case import FLOP, LAMP
from machines.wgs95_open_units import kit, side


def inside(m, arts):
    k = m["case"]
    p = []
    for y0, y1 in (
        (-196, -60),
        (-40, 90),
        (110, 212),
    ):  # plastic ledges that hold the logic board, open upwards for its tabs
        p.append(geo.box("ledge", (15, y1 - y0, 3), (-92.6, (y0 + y1) / 2, 25.6), k, 0.4, 1))
        p.append(geo.box("ledge", (9, y1 - y0, 3), (-95.6, (y0 + y1) / 2, 329), k, 0.4, 1))
    for y in (-150, -20, 96, 190):
        p.append(geo.box("ledge", (10.4, 8, 296), (-95, y, 29), k, 0))
    p.append(geo.box("rail", (33, 440, 1.4), (-83, -4, 347), m["zinc"], 0))  # the drives stand on it on the far side
    p.append(geo.box("rail", (1.4, 440, 12), (-99.2, -4, 347), m["zinc"], 0))
    for y in (-196, -120, -76, 60, 190):  # ribs on the floor
        p.append(geo.box("floorrib", (150, 2.2, 5), (-10, y, 11.4), m["inner"], 0))
    # cream strip with copper springs that ground the cards, beside the five slots
    p.append(geo.box("slotguide", (8, 9, 98), (26, 213, 24), k, 0.5, 1))
    q = kit(arts)
    for z in rear.SLOTS[1:]:
        for i in (-1, 1):
            q.at(21, 209, z + i * 5).box(3, 12, 1.0, "copper")
    # light pipe from the lamp of the board to the front
    y = lay.at((lay.LIGHT[0] + lay.LIGHT[2]) / 2, 0)[0]
    x = lay.X + 7
    q.at().wire(
        [
            (x, y, 331),
            (x, y, 392),
            (x - 1, y - 6, 424),
            (x - 3, y - 26, 448),
            (LAMP[0], y - 60, LAMP[1]),
            (LAMP[0], -229, LAMP[1]),
        ],
        2.4,
        "crystal",
        8,
    )
    p.append(q.make("bits_frame", m["inside"]))
    return p


def cover_lining(m, arts):
    """Steel plate in the cover, two parts with a step between them, windows with slanted slots, guides for five cards."""
    s, k = m["zinc"], m["case"]
    x = 98.4
    lower = geo.box("plate", (0.9, 440, 299), (x, 0.5, 9), s, 0)
    out = [lower, geo.box("plate", (0.9, 440, 140), (x + 0.7, 0.5, 308.6), s, 0)]
    q = side(arts, x - 0.45)
    flip = -1  # one looks at it from inside
    for y0, y1, z0, z1 in ((90, 159, 176, 306), (-83, 20, 176, 306)):
        for i in range(17):
            for y in (y0, y1):
                z = z0 + 4 + i * 7.4
                q.at(y, z, 0)
                sgn = 1 if y == y0 else -1
                pts = [(-5, -sgn * 3.6), (5, sgn * 3.6), (5, sgn * 3.6 + 2.6), (-5, -sgn * 3.6 + 2.6)]
                n = q._add([(a, b, flip * 0.05) for a, b in pts])
                q.poly([n + 3, n + 2, n + 1, n], "black")
        q.at((y0 + y1) / 2, z0 - 2, -0.6).box(y1 - y0 + 8, 4, 0.6, "lidgrey", floor=True)
    for y, z in ((172, 388), (28, 388), (-176, 385), (174, 286), (28, 286), (-174, 284), (-166, 88)):
        q.at(y, z, -1.2).tube([(3.6, 0), (4.6, 1.2)], "nylonwhite", "z", 12)
    out.append(q.make("bits_cover", m["inside"]))
    for z in rear.SLOTS:
        out.append(geo.box("guide", (6.6, 320, 1.8), (94.6, 30, z + 10), k, 0))
        for y in (178, 160, 24):
            out.append(geo.box("guide", (6.6, 2, 7), (94.6, y, z + 6), k, 0))
    for y in (132, -71):
        out.append(geo.box("guide", (7.2, 3.6, 106), (94.4, y, 46), k, 0.3, 1))
    for i in range(40):  # clips along the edges
        y = -218 + 11.2 * i
        for z in (FLOP[1] - 4.4, 8.2):
            out.append(geo.box("clip", (5, 1.6, 2), (93, y, z), k, 0))
    return out
