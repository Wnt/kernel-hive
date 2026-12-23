"""The two circuit boards of the LA36 as parts: M7728 logic board, 54-10805 power board with its heat sink.

A board is made with its upper left corner at (0, 0), x right and y up as on DEC's drawing, parts toward +z, and then
stood up in the machine. Places: la36_layout.py."""

import math

import bits
import geo
from inside import plate, shroud
from machines import la36_layout as lay
from machines.la36_inart import chip_id
from machines.vt100_boards import axial, drop, ring, stand

GAP = 9.0  # stand-offs under both boards
DOOR_Y = 582.0  # inside of the rear door
LOGIC_AT = (-199.0, DOOR_Y - GAP - 1.6, 596.0)  # upper left corner, parts looking forward
POWER_AT = (199.0, 366.0 + 16.0, 656.0)  # parts looking to the rear
SINK_Z = 15.0  # face of the heat sink over the board


def board(m, br, name):
    ob = plate(m, br | {"under": br["edge"]}, name, name, 0, lay.BW, -lay.BH, 0, 0)
    la, (u0, v0, u1, v1) = ob.data.uv_layers["art"].data, br["under_" + name]
    for f in ob.data.polygons:
        if f.normal.z < -0.5:
            for li in f.loop_indices:
                c = ob.data.vertices[ob.data.loops[li].vertex_index].co
                la[li].uv = (u0 + (u1 - u0) * c.x / lay.BW, v0 + (v1 - v0) * (c.y + lay.BH) / lay.BH)
    return ob


def resistor(k, x, y, up, i, ln=6.4, r=1.2, span=10.0):
    k.at(x, y, 0, 90 if up else 0)
    k.axial(ln, r, span, ("resist", "resist2", "resist", "metalfilm")[i % 4], n=6)
    tone = ("wred", "wyellow", "wblue", "worange", "wbrown")
    for j, dx in enumerate((-0.28, -0.08, 0.26)):
        c = "gold" if j == 2 else tone[(i * (j + 2)) % 5]
        ring(k, r * 1.05, dx * ln, r + 0.35, c if c in k.uv else "red", 0.6)


def to92(k, x, y, turn=0):
    k.at(x, y, 0, turn).box(4.6, 3.6, 4.6, "transistor", z=1.6, taper=0.3)
    for i in (-1, 0, 1):
        k.box(0.5, 0.5, 1.8, "pin", x=i * 1.3)


def nylon(k, x, y, w, d, n, out):
    """Natural nylon connector standing over the board's edge with its plug; `out` = turn of the wire side."""
    k.at(x, y, 0, out)
    k.box(w, d, 11.0, "nylon", z=0.3, taper=0.4)
    k.box(w - 4, 13.0, 12.4, "nylon", y=-d / 2 - 5.5, z=-0.4, taper=0.5)
    for s in (-1, 1):
        k.box(7.0, 8.0, 3.0, "nylon", x=s * (w / 2 + 3.4), y=d / 2 - 4.4, z=0.3)
        k.at(x, y, 0, out)
        k.box(3.2, 3.2, 1.6, "solder", x=s * (w / 2 + 3.4), y=d / 2 - 4.4, z=3.3, taper=0.6)
        k.box(2.0, 15, 3.0, "nylon", x=s * (w / 2 - 6), y=-d / 2 - 2, z=11.2, taper=0.4)
    for i in range(n):
        q = (i - (n - 1) / 2) * (w - 6) / n
        k.box(1.0, 5.0, 0.8, "pin", x=q, y=d / 2 + 2.2, z=3.0)
        k.box(2.4, 0.06, 4.0, "black", x=q, y=-d / 2 - 12.02, z=3.4)


def berg(k, x0, x1, y0, y1):
    """Blue 40-way flat-cable connector with its two latches; the plug sits in it."""
    w, d = x1 - x0, y1 - y0
    k.at((x0 + x1) / 2, -(y0 + y1) / 2)
    k.box(w, d * 0.62, 9.0, "berg", y=d * 0.12, z=0.2, taper=0.3)
    k.box(w - 9, d * 0.5, 6.6, "alu", y=-d * 0.36, z=1.0, taper=0.4)
    for s in (-1, 1):
        k.box(5.0, d, 10.5, "berg", x=s * (w / 2 - 2.5), z=0.2, taper=0.3)
    k.box(w - 16, 1.0, 2.0, "bright", y=-d * 0.62, z=3.2)


def logic(m, arts):
    br, uv, rects = arts["in_boards"], arts["in_uv"], arts["in_rects"]
    ob = board(m, br, "logic")
    k = bits.Kit(uv, rects)
    for ref, x, y, pins, wide in lay.CHIPS:
        if ref not in lay.EMPTY:
            k.at(x, -y, 0, 180).dip(pins, wide, chip_id(ref), ref in (53, 48))
    x, y, w, h = lay.CRYSTAL
    k.at(x, -y).box(w, h, 1.0, "crystal", z=0.4)
    can = [
        k._add([(u, v, q) for u, v in geo.rrect(w - 1.6 - 2 * d, h - 1.6 - 2 * d, 4.0 - d, 4)])
        for q, d in ((1.4, 0), (8.0, 0), (9.0, 0.5), (9.5, 1.8))
    ]
    n = 20
    for a, b in zip(can, can[1:], strict=False):
        for i in range(n):
            k.poly([a + i, a + (i + 1) % n, b + (i + 1) % n, b + i], "steelgrey")
    k.poly([can[-1] + i for i in range(n)], "steelgrey")
    x, y, w, h = lay.REGULATOR
    k.at(x, -y).box(w, h, 1.4, "alu", z=0.2)
    k.box(w * 0.62, h * 0.55, 3.6, "crystal", z=1.6, taper=0.6)
    for x, y in lay.DISCS:
        drop(k, x, -y, "orangecap", 7.0, 0)
    for i, (x, y, ln, d) in enumerate(lay.ELCOS):
        yellow = i in lay.YELLOW
        k.at(x, -y).axial(
            ln * (0.72 if yellow else 1),
            d / 2 * (0.8 if yellow else 1),
            ln + 6,
            "yellowcap" if yellow or d > 9 else "capgrey",
            n=10,
        )
    for i, (x, y) in enumerate(lay.POWER_R):
        resistor(k, x, -y, True, i * 4, 13, 2.6, 18)
    for x, y in lay.TO92:
        to92(k, x, -y)
    for i, (x, y) in enumerate(lay.RES):
        resistor(k, x, -y, True, i)
    y0, y1 = lay.PLUG_Y
    for n, x0, x1, kind in lay.PLUGS:
        if kind == "b":
            berg(k, x0, x1, y0, y1)
        else:
            nylon(k, (x0 + x1) / 2, -(y0 + 9), x1 - x0 - 14, 14, 8, 0)
    for i, (x, y) in enumerate(lay.TABS):
        k.at(x, -y).box(6.3, 9.0, 0.8, "bright", z=2.0, floor=True)
        k.box(7.4, 13.0, 5.0, "wblue2", y=-5.0, z=0.4, taper=0.6)
    for x, y in lay.SCREWS:
        k.at(x, -y).screw(3.6, 0.0, 2.2)
        k.tube([(3.0, -GAP - 1.6), (3.0, -1.6)], "bright", "z", 6)
    return stand([ob, k.make("bits_logic", m["bits"])], (1, 0, 0), (0, 0, 1), (0, -1, 0), LOGIC_AT)


def to3(k, x, y, z, gold):
    """Power transistor in its steel can: diamond foot, cap, two screws."""
    k.at(x, y, z, 135)
    pts = []
    for i in range(24):
        t = math.tau * i / 24
        c, s = math.cos(t), math.sin(t)
        r = max(12.4, 19.6 * abs(c) ** 5 + 9.0 * (1 - abs(c) ** 5))
        pts.append((r * c, r * s * (1.0 if abs(c) < 0.8 else 0.75)))
    lo, hi = k._add([(a, b, 0.2) for a, b in pts]), k._add([(a, b, 1.9) for a, b in pts])
    for i in range(24):
        j = (i + 1) % 24
        k.poly([lo + i, lo + j, hi + j, hi + i], "steelgrey")
    k.poly([hi + i for i in range(24)], "goldlid" if gold else "steelgrey")
    k.tube([(11.0, 1.9), (10.8, 7.4), (9.8, 8.6), (9.0, 8.8)], "tocan", "z", 20)
    for s in (-1, 1):
        k.at(x, y, z, 135)
        k.at(x + s * 15.1 * math.cos(math.radians(135)), y + s * 15.1 * math.sin(math.radians(135)), z + 1.9).screw(
            2.8, 0, 1.8
        )


def to220(k, x, y, z, i):
    k.at(x, y, z)
    k.box(13.4, 19.0, 0.15, "amber", y=1.0, z=0.05)
    k.box(10.2, 6.2, 1.3, "tin", y=6.0, z=0.2)
    k.box(10.2, 9.0, 4.4, ("darkgreen", "transistor", "transistor")[i % 3], y=-1.4, z=0.2, taper=0.3)
    k.box(3.6, 3.6, 1.4, "solder", y=6.0, z=1.5, taper=0.7)
    for s in (-1, 0, 1):
        k.box(1.0, 4.0, 0.6, "tin", x=s * 2.54, y=-7.6, z=1.4)


def sink(m, k):
    """Yellow-chromated channel with its flanges turned to the rear."""
    x0, x1, y0, y1 = lay.SINK
    prof = [
        (-y1, SINK_Z - 2),
        (-y0, SINK_Z - 2),
        (-y0, SINK_Z + 30),
        (-y0 - 2, SINK_Z + 30),
        (-y0 - 2, SINK_Z),
        (-y1 + 2, SINK_Z),
        (-y1 + 2, SINK_Z + 30),
        (-y1, SINK_Z + 30),
    ]
    ob = geo.prism("sink", prof, "x", x0, x1, m["chrome"])
    for x, y in lay.SINK_SCREWS:
        k.at(x, -y, SINK_Z).screw(4.0, 0, 2.6)
        k.tube([(4.0, -SINK_Z - 12), (4.0, -2.0)], "bright", "z", 6)
    return ob


def chrome_uv(ob, m, size=170.0):
    import pipeline as pl

    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        n = [abs(v) for v in f.normal]
        i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            la[li].uv = (c[i] / size, c[j] / size)
    return ob


def rows_of_leads(k):
    for i, (x, y) in enumerate(lay.P_RES):
        resistor(k, x, -y, False, i)
    for x, y in lay.P_DIODE:
        k.at(x, -y).axial(4.6, 1.0, 9.6, "diodeglass", n=6)
        ring(k, 1.06, 1.3, 1.35, "black", 0.7)
    for i, (x, y, ln) in enumerate(lay.P_BIGR):
        k.at(x, -y).axial(ln, 3.2 if i < 7 else 2.8, ln + 11, "black2" if i < 13 else "resist2", n=10)
    for x, y, ln, d in lay.P_ELCO:
        k.at(x, -y).axial(ln, d / 2, ln + 8, "capgrey", n=10)
    for x, y in lay.P_TO92:
        to92(k, x, -y, 45)
    for x, y in lay.P_TO5:
        k.at(x, -y).tube([(4.8, 0.6), (4.8, 1.2), (4.2, 1.4), (4.2, 6.4), (3.8, 6.8)], "bright", "z", 14)
    for x, y in lay.P_DISC:
        drop(k, x, -y, "orangecap", 6.4, 0)


def power(m, arts):
    br, uv, rects = arts["in_boards"], arts["in_uv"], arts["in_rects"]
    ob = board(m, br, "power")
    k = bits.Kit(uv, rects)
    chan = chrome_uv(sink(m, k), m)
    for i, (x, y) in enumerate(lay.CANS):
        to3(k, x, -y, SINK_Z, i == 11)
    x, y = lay.BRIDGE
    k.at(x, -y, SINK_Z).box(28.4, 28.4, 8.0, "black2", taper=0.6)
    k.tube([(10.5, 8.0), (10.5, 8.6)], "bright", "z", 24)
    k.at(x, -y, SINK_Z + 8.6).screw(3.4, 0, 2)
    for x, y in lay.BIG_R:
        k.at(x, -y, SINK_Z + 0.6, 90).axial(46, 4.6, 62, "black2", n=12)
        for s in (-1, 1):
            k.at(x, -y + s * 31, SINK_Z).tube([(3.2, 0.1), (3.2, 0.9)], "black2", "z", 10)
    for i, (x, y) in enumerate(lay.TO220):
        to220(k, x, -y, SINK_Z, i)
    (x, y), tabs = lay.FIVE
    k.at(x, -y, SINK_Z).box(36, 17, 0.8, "boardgreen", z=0.1)
    for q, (x, y) in enumerate(tabs):
        k.at(x, -y, SINK_Z + 0.9).box(6.4, 0.9, 9, "bright")
        k.box(7.4, 4.4, 9, "red" if q == 0 else "black", z=3)
    (x, y), w, h = lay.HAZARD
    k.at(x, -y, SINK_Z + 0.12).label("hazard", w, h)
    for x, y in lay.HOLES:
        k.at(x, -y, SINK_Z).tube([(2.6, 0.02), (2.6, 0.06)], "black", "z", 12)
    rows_of_leads(k)
    x0, y0, x1, y1 = lay.J6  # flat-cable edge connector of the print head
    k.at((x0 + x1) / 2, -(y0 + y1) / 2).box(x1 - x0, y1 - y0, 13, "black2", z=0.2, taper=0.5)
    k.box(5, 5, 0.05, "wyellow", x=-6, z=13.2)
    for i in range(18):
        k.box(0.8, 9, 0.8, "pin", x=(i - 8.5) * 3.18, y=(y1 - y0) / 2 + 4, z=3)
    x0, y0, x1, y1 = lay.J1
    k.at((x0 + x1) / 2, -(y0 + y1) / 2).box(x1 - x0, y1 - y0, 14, "berg", z=0.2, taper=0.4)
    k.box(x1 - x0 - 8, 5.0, 5, "berg", z=14.2, taper=0.4)
    for _, x0, x1 in lay.LOWER:
        nylon(k, (x0 + x1) / 2, -(lay.LOWER_Y + 11), x1 - x0, 20, 8, 0)
    x0, y0, x1, y1 = lay.J5
    nylon(k, x0 + 13, -(y0 + y1) / 2, y1 - y0, 20, 8, 90)
    for (x, y), reach in lay.P_FUSE:
        k.at(x, -y)
        for s in (-1, 1):
            shroud(k, 7.4, 8.4, 9.0, "bright", 0.6, 0.2)
            k.at(x + s * reach / 2, -y).box(7.4, 8.0, 5.6, "bright", z=0.2, taper=0.6)
        k.at(x, -y, 7.0).tube(
            [(3.0, -15), (3.2, -9, "bright"), (3.0, -9), (3.0, 9, "bright"), (3.2, 9), (3.2, 15)], "glass", "x", 10
        )
    for x, y in lay.P_RECT:
        k.at(x, -y).axial(9.0, 4.0, 18, "rectifier", n=10)
    return stand([ob, chan, k.make("bits_power", m["bits"])], (-1, 0, 0), (0, 0, 1), (0, 1, 0), POWER_AT)


__all__ = ["axial", "logic", "power"]
