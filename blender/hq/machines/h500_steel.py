"""Sheet metal inside the H500 that the closed model only suggests: roof of the power supply's shroud with its two openings, drive
cage, and what is cut out of the tray for leads. Sources: h500.sources.md, "Inside".
"""

import geo

from machines.h500_case import SHROUD, TOP, F, flat, rect, tint
from machines.h500_tray import BAR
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
    """What the closed model leaves out of the front's black steel: its turned edge at the right and the wall in the basement."""
    k = m["black"]
    return [
        geo.box("frame", (1.2, 26, 408 - SHROUD), (77.4, -198.6, SHROUD), k, 0),
        geo.box("frame", (170, 1.2, 90), (-9, F + 14, 28), k, 0),
    ]


def cut_bar(ob):
    """Way out of the cable bar for the wide lead towards the board. ESTIMATE."""
    geo.cut(ob, [geo.box("c", (34, 20, 48), (71.4, BAR[1], 296), ob.data.materials[0], 0)])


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

__all__ = ["TOP", "cage", "cut_bar", "cut_tray", "flat", "front_frame", "roof", "tint"]
