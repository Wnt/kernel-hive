"""Inner side of the top cover of the NWS-3260 with its front strip, and the plugs that hang under the keyboard."""

import math

import bits
import geo

from machines import nws3260_case as case
from machines import nws3260_layout as lay
from machines import nws3260_units as units

ZB = lay.ZB


def cover_inside(m, uv, rects):
    """Front strip with its square holes, and the spring of the display's hinge under the riser."""
    s = m["shell"]
    y0, y1, z0, z1 = -78.6, case.DECK + 1.6, case.RIM - 2.45, case.RIM - 0.05
    ob = geo.box("strip", (336, y1 - y0, z1 - z0), (0, (y0 + y1) / 2, z0), s, 0.4, 1)
    wx, wy = lay.at((lay.CN13[0] + lay.CN12[0]) / 2, 0)
    geo.cut(ob, [geo.box("w", (112, 13, 9), (wx + 1, wy - 1.6, z0 - 3), None, 0)])
    holes = []
    tight = [lay.at(lay.OVALS[i][0], lay.OVALS[i][1] - 1.6) for i in (0, 1, 3)]
    for i in range(26):
        x = -152 + i * 7.7
        for j in range(4):
            y = y0 + 12 + j * 7.7
            if (
                i > 3
                and wx - 60 < x + 6 < wx + 63
                or any(math.hypot(x + (0 if i < 4 else 6) - p[0], y - p[1]) < 7 for p in tight)
            ):
                continue
            holes.append(geo.box("h", (3.5, 3.5, 9), (x if i < 4 else x + 6, y, z0 - 3), None, 0))
    for q in (-1, 1):  # slots for the tabs of the keyboard brackets
        holes.append(geo.box("t", (4.4, 13, 9), (q * 163.4, -71.4, z0 - 3), None, 0))
    for q in (-1, 1):  # its rear corners clear the tray's rim on the way up
        holes.append(geo.box("r", (18, 4, 9), (q * 162.4, y1 + 0.1, z0 - 3), None, 0))
    geo.cut(ob, holes)
    k = bits.Kit(uv, rects)
    for i in (0, 1, 3):
        x, y = lay.at(*lay.OVALS[i][:2])
        units.gold_screw(k, x, y - 1.6, z1 - 0.4, 2.7)
    sx, y, z = case.NOTCH[1] + 12, 62.0, 78.0
    for a, n in ((sx, 11), (sx + 46, 11)):  # two coils on one rod
        pts = [
            (a + 32 * i / (n * 8), y + 6.6 * math.cos(math.pi * i / 4), z + 6.6 * math.sin(math.pi * i / 4))
            for i in range(n * 8 + 1)
        ]
        k.at().wire(pts, 1.25, "capgrey", 5)
    k.at(sx, y, z).tube([(4.4, -6), (4.4, 92)], "zincdark", "x", 12)
    for x in (sx - 5, sx + 84):  # nickel arms screwed to the cover
        k.at(x, y + 10, z - 7).box(3, 34, 13, "steel", floor=True)
        k.at(x + 6, y + 23, z - 7).box(13, 12, 1.6, "steel", floor=True)
        k.at(x + 6, y + 23, z - 7).tube([(2.6, 0), (2.6, -1.4), (1.6, -2.4)], "goldscrew", "z", 12)
    for x, yy in ((-150, 50), (150, 50)):
        k.at(x, yy, 60).tube([(4.6, 0), (4.6, 30)], "plastic", "z", 14)
    return [ob, k.make("bits_cover", m["bits"])]


def keyboard_plug(m, uv, rects):
    """End of the forty-way ribbon and the five-way lead, which leave the keyboard through its underside."""
    k = bits.Kit(uv, rects)
    x, y = lay.at(*lay.CN12[:2])
    k.at(x, y, ZB + 7.4).box(60, 5, 6, "socket", floor=True, taper=0.2)
    units.strip(
        k.at(), [(x - 25, y, ZB + 13), (x - 25, y, ZB + 18), (x - 25, y - 2, 40)], 50.8, "rib40", (1, 0, 0), 0.2
    )
    x, y = lay.at(*lay.CN13[:2])
    k.at(x, y, ZB + 5).box(11, 3.8, 7, "nylon", floor=True, taper=0.2)
    for i in range(5):
        k.at()
        k.wire(
            [(x + (i - 2) * 2, y, ZB + 11), (x + (i - 2) * 2.2, y - 1, ZB + 17), (x + (i - 2) * 2.4, y - 2, 40)],
            0.6,
            "ribbon",
            5,
        )
    return [k.make("bits_kplug", m["bits"])]


def split_rim(rim):
    """The closed model's ring under the housing is one piece; its front bar belongs to the top cover.  Returns (tray's, cover's)."""
    front = rim.copy()
    front.data = rim.data.copy()
    geo.bpy.context.collection.objects.link(front)
    y = case.DECK + 9.0
    geo.cut(rim, [geo.box("c", (case.W - 40, 60, 60), (0, y - 30, 0), None, 0)])
    geo.cut(front, [geo.box("c", (case.W + 40, 400, 80), (0, y + 200, -10), None, 0)])
    geo.cut(front, [geo.box("c", (60, 100, 80), (q * (case.W / 2 + 10), y - 30, -10), None, 0) for q in (-1, 1)])
    return rim, front
