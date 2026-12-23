"""Sheet metal inside the H500 that the closed model only suggests: roof of the power supply's shroud with its two openings, frame of the
front radiator, cable bar, drive cage, and what is cut out of the tray for leads. Sources: h500.sources.md, "Inside".
"""

import geo

from machines.h500_case import SHROUD, TOP, F, flat, rect, tint
from machines.ibm5160_boards import Kit

OPENINGS = [(43.0, 77.0, 57.0, 198.0), (43.0, 77.0, -58.0, 50.0)]


def roof(m, arts):
    """Shroud roof: pierced sheet, open beside the tray so that leads can come up."""
    x0, x1, y0, y1 = -98.0, 79.2, F + 5, 207.6
    z1 = SHROUD - 0.2
    ob = geo.box("roof", (x1 - x0, y1 - y0, 1.2), ((x0 + x1) / 2, (y0 + y1) / 2, z1 - 1.2), m["black"], 0)
    geo.cut(
        ob, [geo.box("c", (b - a, d - c, 9), ((a + b) / 2, (c + d) / 2, z1 - 5), None, 0) for a, b, c, d in OPENINGS]
    )
    k = Kit(arts)
    u0, v0, u1, v1 = arts["xt"]["rects"]["shroud"][0]
    for i, w in ((0, 56), (1, 56), (2, 28)):
        for j in range(5):
            a, b = x0 + 1 + 56 * i, y1 - 2 - 52 * (j + 1)
            r = (u0, v0, u0 + (u1 - u0) * w / 56, v1)
            k.at().quad(
                [(a, b, z1 + 0.05), (a + w, b, z1 + 0.05), (a + w, b + 52, z1 + 0.05), (a, b + 52, z1 + 0.05)], r
            )
            k.quad([(a, b + 52, z1 - 1.25), (a + w, b + 52, z1 - 1.25), (a + w, b, z1 - 1.25), (a, b, z1 - 1.25)], r)
    return [ob, k.make("bits_roof", m["inside"])]


def front_frame(m):
    """Steel frame the radiator hangs on: two large openings, the white skin shows through."""
    k = m["black"]
    y0, y1 = -186.4, -185.2
    ob = geo.box("frame", (175, y1 - y0, 408 - SHROUD), (-9.5, (y0 + y1) / 2, SHROUD), k, 0)
    geo.cut(
        ob, [geo.prism("c", rect(-66, a, 54, b, 9, 3), "y", y0 - 5, y1 + 5, None) for a, b in ((138, 258), (272, 396))]
    )
    out = [ob]
    for x in (-78, 66):  # long slots of the radiator's screws
        geo.cut(
            ob,
            [
                geo.prism("c", rect(x - 1.8, z, x + 1.8, z + 34, 1.7, 2), "y", y0 - 5, y1 + 5, None)
                for z in (146, 200, 282, 340)
            ],
        )
    out.append(geo.box("frame", (1.2, 26, 408 - SHROUD), (77.4, -198.6, SHROUD), k, 0))
    out.append(geo.box("frame", (170, 1.2, 90), (-9, F + 14, 28), k, 0))
    return out


def bar(m, arts):
    """White cable bar. The upper part stands out from the tray; below a slanting step it lies close to it, and a foot runs over the
    shroud to the glass. Photo valk-johtopalkki; the closed model has the two depths the other way round."""
    w = m["white"]
    ya, yb, hi, lo, s = -113.0, -62.0, 52.0, 70.6, 1.4
    yc = (ya + yb) / 2
    z0 = SHROUD + 0.2
    prof = [
        (79.2, 434),
        (hi, 434),
        (hi, 294),
        (lo, 274),
        (lo, z0 + 3.2),
        (-98 + 2, z0 + 3.2),
        (-98 + 2, z0),
        (79.2, z0),
    ]
    ob = geo.prism("bar", prof, "y", ya, yb, w, 0.9, 2)
    back = [(120, 434 - s), (hi + s, 434 - s), (hi + s, 294.4), (lo + s, 274.4), (lo + s, z0 + 3.2), (120, z0 + 3.2)]
    geo.cut(ob, [geo.prism("c", back, "y", ya + s, yb - s, w)])
    geo.cut(ob, [geo.prism("c", rect(yc - 1.6, 303, yc + 1.6, 428, 1.5, 2), "x", hi - 9, hi + 9, w)])
    geo.cut(ob, [geo.box("c", (34, 20, 48), (71.4, yb, 296), w, 0)])  # way out for the wide lead towards the board
    return [ob]


def cut_tray(ob):
    """Ways for leads that the closed model leaves out: at the top over the board and in the front corner. Shapes: ESTIMATE."""
    geo.cut(
        ob, [geo.box("c", (30, 28, 40), (80, 171, 417), None, 0), geo.box("c", (30, 30, 60), (80, -183, 408), None, 0)]
    )


CAGE = (-78.0, 72.0, -150.0, -44.0, 28.0, 92.0)


def cage(m, arts):
    """Cage for two 3.5 in drives, empty: a folded sheet, open towards the right-hand door and the glass side."""
    k = m["black"]
    x0, x1, y0, y1, z0, z1 = CAGE
    t = 1.2
    ob = geo.box("cage", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), k, 1.0, 1)
    geo.cut(
        ob,
        [
            geo.box(
                "c", (x1 - x0 + 40, y1 - y0 - 2 * t, z1 - z0 - 2 * t), ((x0 + x1) / 2, (y0 + y1) / 2, z0 + t), None, 0
            )
        ],
    )
    holes = [
        geo.prism("c", rect(a, z, a + 44, z + 6, 2.9, 2), "y", y0 - 9, y1 + 9, None)
        for a in (-66, -12)
        for z in (44, 74)
    ]
    geo.cut(ob, holes)
    geo.cut(
        ob,
        [
            geo.prism("c", rect(a, y, a + 40, y + 24, 5, 2), "z", z1 - 9, z1 + 9, None)
            for a in (-64, -14)
            for y in (-138, -80)
        ],
    )
    out = [ob]
    for z in (36, 66):  # rails the drive trays slide on
        for y in (y0 + t + 2.4, y1 - t - 2.4):
            out.append(geo.box("rail", (138, 4.8, 1.2), ((x0 + x1) / 2, y, z), k, 0))
    for x in (-60, 0, 54):
        for y, s in ((y0, -1), (y1, 1)):
            out.append(geo.box("foot", (12, 7, 1.2), (x, y + s * 3.2, z0), k, 0.2, 1))
    return out


SHROUD_Z = SHROUD + 0.6  # prints lying higher are on the SSD trays

__all__ = ["TOP", "bar", "cage", "cut_tray", "flat", "front_frame", "roof", "tint"]
