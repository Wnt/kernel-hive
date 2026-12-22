"""Case of the VIC-20 (two-pin 9 V unit) round its own origin: middle of the footprint, desk level, front -Y.

The mouldings are those of the 1982 Commodore 64, so the profiles, the ribs' spacing, the key wells and the badge rims
are imported from c64.py. What is the VIC-20's own is here: closed ribs (no vents through the top), the slotted floor
with its bosses and three screw wells, the rating plate and the feet. Sources: vic20.sources.md.
"""

import math

import c64
import commodore as cbm
import geo

U, W, PART, REAR = c64.U, c64.W, c64.PART, c64.REAR
FLOOR = 3.0  # underside of the case above the desk

# underside, from 227650700929/02 (x mirrored, 3.03 px/mm): x of the slots' first and last, count, y range
SLOTS = ((152.6, 23.0, 21, 60.0, 89.8), (152.6, 35.6, 19, 0.0, 29.2), (153.0, 23.6, 21, -61.0, -31.6))
LONG = ((99.4, 170.0), (16.2, 86.0), (-85.0, -16.2), (-168.0, -98.0))
SCREWS = ((189.6, -89.0), (0.4, -89.0), (-186.6, -89.6))
FEET = ((169.4, 73.8), (-169.6, 71.0), (170.4, -67.0), (-169.6, -68.0))
KNOBS = ((187.6, 92.6), (-16.0, 78.2), (-107.0, 77.6), (-188.0, 77.0), (99.6, -16.0), (189.4, -73.0), (4.8, -73.4), (-187.0, -75.2))


def ribs(up, m):
    """Six grooves over the full width; on the flanks each ends in a wider slot, 8 mm deep down the side."""
    x, tools, ends = W / 2, [], []
    for i in range(6):
        y = 67.6 + i * 3.6
        z = c64.ztop(y)
        tools.append(geo.box("rib", (2 * x + 4, 1.05, 6), (0, y, z - 1.2), None, 0))
        for s in (-1, 1):
            ends.append(geo.box("ribend", (6, 2.2, 12), (s * (x - 1.9), y, z - 8.2), None, 0))
    geo.cut(up, tools, m["groove"])
    geo.cut(up, ends, m["groove"])


def wells(up, m):
    """The stepped opening for the main keys, the slot for the function keys and the fine line round both."""
    r, g = [-i * U for i in range(6)], 0.9
    a0, b0, a1, b1 = c64.XA - g, c64.XB - g, c64.XA + 16 * U + g, c64.XB + 16 * U + g
    s0, s1 = -137.5 - g, 33 + g
    pts = [(a0, r[0] + g), (a0, r[2] + g), (b0, r[2] + g), (b0, r[4] - g), (s0, r[4] - g), (s0, r[5] - g),
           (s1, r[5] - g), (s1, r[4] - g), (b1, r[4] - g), (b1, r[2] - g), (a1, r[2] - g), (a1, r[0] + g)]  # fmt: skip
    geo.cut(up, [c64.tilted(geo.prism("well", pts, "z", -13, 8, None))], m["dark"])
    f0, f1 = 139.8 - g, 139.8 + 1.5 * U + g
    geo.cut(up, [c64.tilted(geo.prism("well", [(f0, r[0] + g), (f0, r[4] - g), (f1, r[4] - g), (f1, r[0] + g)], "z", -13, 8, None))], m["dark"])
    y0, y1 = 9.0, (-74.0 - c64.TOP_ROW) / math.cos(math.radians(c64.SLOPE))
    ring = [geo.xy(geo.rrect(389 + d, y0 - y1 + d, 3 + d / 2, 4, 0, (y0 + y1) / 2), z) for d, z in ((0.45, -0.7), (0.45, 2), (-0.45, 2), (-0.45, -0.7))]
    geo.cut(up, [c64.tilted(geo.loft("line", ring, None, closed=True))], m["groove"])


def lamp(m):
    """Power light in its black clip."""
    x, y = 154.4, 76.9
    z = c64.ztop(y)
    p = [geo.cylinder("ledclip", 3.6, z - 1, z + 1.3, "z", m["black"], (x, y), 20, 0.5)]
    dome = [geo.xy([(x + q * math.cos(math.tau * i / 16), y + q * math.sin(math.tau * i / 16)) for i in range(16)], z + 1.2 + e)
            for q, e in ((2.5, 0), (2.5, 0.7), (2.1, 1.8), (1.3, 2.5), (0.4, 2.8))]  # fmt: skip
    return [*p, geo.loft("led", dome, m["led"])]


def top(m, arts, up):
    """All that lifts off with the upper half, except the keys."""
    ribs(up, m)
    p = c64.pill(m, -176.5, -67.5, "bvic", arts, 109) + c64.pill(m, 134.4, 160.4, "bpower", arts, 26) + lamp(m)
    wells(up, m)
    geo.shade(up, math.radians(28))
    return [up, *p]


def keyplate(m):
    """Black mounting plate behind the keys, so that no light falls through between the caps."""
    r = [-i * U for i in range(6)]
    p = [geo.box("keyplate", (16.4 * U, 4 * U + 4, 1.2), (-37.2, r[2], -7.4), m["dark"], 0), geo.box("keyplate", (174, U + 1, 1.2), (-52.2, r[4] - U / 2, -7.4), m["dark"], 0),
         geo.box("keyplate", (1.5 * U + 4, 4 * U + 4, 1.2), (139.8 + 0.75 * U, r[2], -7.4), m["dark"], 0)]  # fmt: skip
    return [c64.tilted(o) for o in p]


def underside(m, arts, low):
    """Slots, screw wells, plate, feet and moulding knobs of the lower half. Returns the extra parts."""
    p = []
    tools = [geo.box("s", (1.7, y1 - y0, 6), (a + (b - a) * i / (n - 1), (y0 + y1) / 2, 1), None, 0) for a, b, n, y0, y1 in SLOTS for i in range(n)]
    tools += [geo.box("s", (b - a, 1.7, 8), ((a + b) / 2, y, 1), None, 0) for a, b in LONG for y in (-82.0, -87.6, -93.2)]
    tools += [geo.prism("s", geo.rrect(8.6, 10.6, 4.2, 3, x, y), "z", 0, 7.4, None) for x, y in SCREWS]
    geo.cut(low, tools, m["groove"])
    geo.cut(low, [geo.box("s", (49, 38.6, 2), (-1.0, 1.9, FLOOR - 1), None, 0)], m["black"])
    p.append(cbm.rounded(m, arts, "ratingvic", 45, 35.4, 2.6, (-1.0, 1.7, FLOOR + 0.9), (-1, 0, 0), (0, 1, 0)))
    for x, y in SCREWS:
        p.append(geo.cylinder("boss", 6.0, 7.0, 16, "z", m["case"], (x, y), 14))
        p.append(geo.cylinder("screw", 3.4, 5.4, 7.2, "z", m["steel"], (x, y), 14, 0.5))
        for w, h in ((3.6, 0.8), (0.8, 3.6)):
            p.append(geo.decal("cross", w, h, (x, y, 5.36), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))
    for x, y in FEET:
        p.append(geo.cylinder("footring", 8.9, 1.1, FLOOR + 0.6, "z", m["case"], (x, y), 20))
        p.append(geo.cylinder("foot", 6.3, 0, 2.0, "z", m["dark"], (x, y), 16, 0.5))
    for x, y in KNOBS:
        p.append(geo.cylinder("knob", 2.7, FLOOR - 1.3, FLOOR + 0.6, "z", m["case"], (x, y), 8, 0.7))
    return p


def far(m):
    """Silhouette for the distant version."""
    f, b, ztop = c64.FRONT, c64.BREAK, c64.ztop
    side = [(f, 28), (f, 34), (f + 6, 45), (f + 17, 50.8), (b, ztop(62)), (94, 74.5), (REAR, 28), (98, 3), (-98, 3)]
    out = [geo.prism("f", side, "x", -W / 2 + 1, W / 2 - 1, m["case"])]
    for x0, x1, r0, r1 in ((-189, 115, 0, 4), (-137, 33, 4, 5), (140, 168, 0, 4)):
        k = geo.box("f", (x1 - x0, (r1 - r0) * U - 1, 14), ((x0 + x1) / 2, -(r0 + r1) / 2 * U, c64.SKIRT), m["case"], 0)
        for v in k.data.vertices:
            if v.co.z > 0:
                v.co.y += 1 if v.co.y > -(r0 + r1) / 2 * U else 3
        out.append(c64.tilted(k))
    return out
