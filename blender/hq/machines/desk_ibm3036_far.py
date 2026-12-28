"""Silhouette solids of the IBM 3036 for the far version; the bake paints the rest on them."""

import math

import geo
from machines import desk_ibm3036_chair as chair
from machines import desk_ibm3036_display as display
from machines import desk_ibm3036_layout as lay
from machines import desk_ibm3036_marks as marks
from machines.ibm7094_kit import box


def far(c, put):
    b = lambda *q: box("f", *q, c)  # noqa: E731
    D, S, T, U = lay.DEPTH, lay.SOUTH, lay.TOP, lay.TOP - lay.SLAB
    plan = [(0, 0), (0, -S), (D, -S), (D, -lay.DEPTH11), (lay.END11, -lay.DEPTH11), (lay.END11, 0)]
    out = [
        geo.prism("f", plan, "z", U, T, c),
        b(0, D, -lay.LEN10, 0, 74, U + 1),
        b(D, lay.END11, lay.KNEE11, 0, lay.FOOT, U + 1),
        b(lay.END11 - lay.CAP, lay.END11, -lay.DEPTH11, lay.KNEE11, lay.FOOT, U + 1),
    ]
    out += [b(0, lay.KNEE12, -S, -lay.LEN10, lay.FOOT, U + 1), b(lay.KNEE12, D, -S, -S + lay.CAP, lay.FOOT, U + 1)]
    put(out)
    for place, deep in ((lay.DISPLAY_A, 56), (lay.DISPLAY_B, 30)):  # A has its own glass in front of the recess
        w = display.HW
        d = display
        cut = lambda q, z0, z1, hw, bow, rt, rb: d.outline(q, z0, z1, hw, bow, rt, rb, 2, 2)  # noqa: E731
        g = (5, 12, 6)
        rows = [  # the case of the near version with fewer points, so that the bake finds it everywhere
            cut(d.rear, 775, 1168, w - 7, (0, 6, 0), 16, 1.5),
            cut(326, 775, 1214, w - 1, (3, 11, 0), 20, 1.5),
            cut(332, 861, 1215, w - 1, (3, 11, 0), 20, 4),
            cut(452, d.lower(452), 1228, w, (4.8, 12, 0.6), 21, 14),
            cut(d.FACE - 2, 936, 1229, w - 1.4, g, 21, 21),
            cut(d.FACE, 943, 1222, w - 8.5, g, 17, 17),
            cut(d.FACE - deep, 950, 1216, w - 14, (4, 8, 4), 14, 14),
        ]
        body = [geo.loft("f", rows, c)]
        body.append(geo.prism("f", [(-d.KR, 750), (-d.SEAT, 750), (-d.SEAT, 800), (-d.KR, 859)], "x", -w, w, c))
        body.append(box("f", -w, w, -d.KR, -23, 747, 772, c))
        for x0, x1, k in d.WELLS:
            body.append(d.tilt(box("f", x0 + 4, x1 - 4, -k * marks.U, 0, -2, 9, c)))
        out += put(body, place)
    p = [
        box("f", -320, 320, 0, 152, 809, 1071, c),
        box("f", -262, 262, 14, 128, 747, 809, c),
        box("f", -120, 249, 30, 41, 1086, 1136, c),
        box("f", -60, 196, 34, 37, 1070, 1087, c),
    ]
    out += put(p, lay.PANEL)
    ch = [geo.cylinder("f", 238, 372, 434, "z", c, (0, 0), 14), geo.cylinder("f", 20, 150, 372, "z", c, (0, 0), 6)]
    rings = []
    for y, k in ((251, 0.55), (247, 1), (206, 1), (202, 0.4)):  # the hollow back
        a = [math.tau * i / 12 for i in range(12)]
        rings.append(
            [
                geo.Vector((188 * k * math.cos(q), y - 46 * (k * math.cos(q)) ** 2, 652 + 116 * k * math.sin(q)))
                for q in a
            ]
        )
    ch.append(geo.loft("f", rings, c))
    ch.append(box("f", -23, 23, 254, 268, 344, 660, c))
    ch.append(box("f", -23, 23, 60, 262, 328, 344, c))
    leg = [
        (10, 240),
        (24, 240),
        (56, 160),
        (110, 130),
        (322, 82),
        (346, 48),
        (346, 0),
        (296, 0),
        (296, 68),
        (100, 110),
        (40, 142),
        (10, 200),
    ]
    for i in range(4):
        ch.append(geo.move(geo.prism("f", leg, "y", -16, 16, c), rot=(0, 0, 90 * i - chair.TURN)))
    for o in ch:
        geo.move(o, rot=(0, 0, chair.TURN))
        geo.move(o, lay.CHAIR)
    out += put(ch)
    return out


__all__ = ["far"]
