"""Sheet metal of the first ProLiant DL380: the chassis and the lid, a single sheet over the top and the upper part of both sides
(figures 1-1, 1-4, 1-5 and 3-2 of Compaq's guide). Its left side has a field of vent holes near the front (Compaq's photo).
"""

import geo

from machines import dl380g9_kit as kit
from machines.proliant380_front import THICK
from machines.proliant380_rear import R

XC = 213.0  # outside of the chassis
XL = 222.3  # outside of the lid
ZL = 29.5  # lower edge of its sides
ZT = 129.2  # its top
BACK = 561.0  # its rear edge


def chassis(m):
    g = m["galv"]
    y0 = THICK
    out = [kit.block("floor", -XC, XC, y0, R - 0.6, 0.8, 2.2, g)]
    for s in (-1, 1):
        out.append(kit.block("side", s * XC, s * (XC - 1.4), y0, R - 0.6, 0.8, 121.5, g))
        out.append(kit.block("rail", s * XC, s * (XC + 3.0), y0, R - 2, 2.0, 27.5, g, 0.5))
        for y in (215, 520):
            out.append(geo.cylinder("rivet", 2.6, s * (XC + 2.6), s * (XC + 3.9), "x", m["steel"], (y, 14), 10, 0.5))
    # dark lining: what shows through the grille and the slots
    out.append(kit.block("fill_dark", -205, 205, 150, 505, 4, 117, m["dark"]))
    return out


def lid(m, arts):
    """The sheet, its bent rear edges and the vent holes."""
    k = m["lid"]
    t = 1.2
    y0 = THICK + 0.4
    prof = [
        (-XL, ZL),
        (-XL, ZT - 1.2),
        (-XL + 1.2, ZT),
        (XL - 1.2, ZT),
        (XL, ZT - 1.2),
        (XL, ZL),
        (XL - t, ZL),
        (XL - t, ZT - 1.6),
        (XL - 1.6, ZT - t),
        (-XL + 1.6, ZT - t),
        (-XL + t, ZT - 1.6),
        (-XL + t, ZL),
    ]
    out = [geo.prism("lid", prof, "y", y0, BACK, k)]
    # flanges at the rear, mitred at one corner as drawn
    out.append(
        kit.sheet(
            "lidlip",
            [(-220.8, ZT - 0.6), (221.4, ZT - 0.6), (213.4, 120.7), (-220.8, 120.7)],
            [],
            BACK - 0.1,
            BACK - 1.2,
            k,
            back=True,
        )
    )
    out.append(
        kit.sheet(
            "lidlip",
            [(222.0, ZL), (222.0, ZT - 1.2), (213.7, 120.2), (213.7, ZL)],
            [],
            BACK - 0.1,
            BACK - 1.2,
            k,
            back=True,
        )
    )
    w = 17 * 3.6
    asp = arts["vents"][1]
    out.append(
        geo.decal("vents", w, w / asp, (-XL - 0.08, 38, 57), (0, -1, 0), (0, 0, 1), m["decal"], arts["vents"][0])
    )
    return out
