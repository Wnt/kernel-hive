"""ThinkPad X200 display half: back cover, bezel with its grilles, hooks and lights, flat panel.

Built standing: the bezel looks to -Y, z runs from the hinge end (-105) to the lip (105). Shut, the same point has
Y = -z and height z = y. P(px, py) are millimetres from the top left corner of the 261.1 x 163.2 mm picture.

To close it later: every part of the group `lid`, and the screen, turns about the X axis through HINGE (machine
frame) by `lid_close_deg`; both are stored as custom properties of the first lid object.
"""

import math

import geo
from parts import mark

from machines import x200_live as live

HW, HD = 147.5, 105.0
PIVOT = (0.0, 5.6, -100.5)  # hinge axis in this frame
HINGE = (0.0, 100.5, 5.6)  # the same axis in the machine frame
OPEN = 110.0
RASTER = (261.1, 163.2)
FACE, BACK = 0.6, 10.5


def P(px, py):
    return px - 130.5, 81.0 - py


def B(x, v):
    """Back cover: x from the machine's left, v from the hinge edge."""
    return x - HW, v - HD


def _slab(x0, x1, z0, z1, y0, y1, r=0.0):
    if r:
        return geo.prism("c", geo.rrect(x1 - x0, z1 - z0, r, 4, (x0 + x1) / 2, (z0 + z1) / 2), "y", y0, y1, None)
    return geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def shell(m):
    k = m["black"]

    def ring(w, h, r, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, r, 4, 0, cz), y)

    c = 81 - 81.6
    loops = [ring(262.4, 164.5, 0.4, 2.8, c), ring(262.4, 164.5, 0.4, 1.7, c), ring(263.6, 165.7, 0.8, 0.8, c), ring(264.2, 166.3, 1.0, FACE, c),
             ring(293.4, 208.4, (3.0, 4.2, 4.2, 3.0), FACE), ring(294.6, 209.6, (3.4, 4.8, 4.8, 3.4), 0.9), ring(295, 210, (3.6, 5, 5, 3.6), 1.8), ring(295, 210, (3.6, 5, 5, 3.6), 6.8),
             ring(294.2, 209.2, (3.4, 4.8, 4.8, 3.4), 8.7), ring(292.0, 207.0, (3.0, 4.4, 4.4, 3.0), 9.9), ring(288.6, 203.6, (2.6, 4, 4, 2.6), BACK)]  # fmt: skip
    ob = geo.loft("lidshell", loops, k)
    cuts = [_slab(x0 - HW, x1 - HW, -110, -97.0, -5, 15) for x0, x1 in ((14.3, 23.7), (273.3, 281.7))]
    cuts += [_slab(-150, 14.0 - HW, -110, -101.6, -5, 2.6), _slab(282.0 - HW, 150, -110, -101.6, -5, 2.6)]
    geo.cut(ob, cuts)
    nx = P(72.3, 0)[0]
    deep = [_slab(nx - 9.8, nx + 9.8, -110, -101.2, -3, 5.4)]  # room for the cable feed and behind the hooks
    deep += [_slab(P(px, 0)[0] - 3.4, P(px, 0)[0] + 3.4, 98.8, 103.2, -5, 5) for px in (57, 207)]
    geo.cut(ob, deep, m["void"])
    # speaker grilles: 44 fine slanting slots a side
    ribs = []
    for i in range(44):
        a = -9.4 + i * 1.255
        top, low = a, a + 8.4
        for f in (0, 1):
            q = [(top, -12.9), (top + 0.74, -12.9), (low + 0.74, -4.1), (low, -4.1)]
            ribs.append(geo.prism("c", [P(261 - x if f else x, y) for x, y in q], "y", FACE - 1, FACE + 0.7, None))
    geo.cut(ob, ribs, m["void"])
    geo.cut(
        ob,
        [
            geo.prism(
                "c",
                [P(*q) for q in ((97, -15.4), (163.5, -15.4), (157, -8.8), (103.5, -8.8))],
                "y",
                FACE - 1,
                FACE + 0.35,
                None,
            )
        ],
        m["cardc"],
    )
    # back: front-cap seam, shallow label field
    geo.cut(ob, [geo.box("c", (300, 2, 0.4), (0, BACK + 0.65, 93.0), None, 0)], m["dark"])
    x, z = B(47, 5.3)
    geo.cut(ob, [_slab(x - 13, x + 13, z - 4.1, z + 4.1, BACK - 0.25, 15, 0.8)])
    geo.shade(ob, math.radians(24))
    return ob


def lip(m):
    p = [(0.9, 95.8), (-1.5, 97.0), (-1.9, 98.0), (-1.9, 103.6), (-1.2, 104.8), (0.0, 105.0), (3.0, 105.0), (3.0, 95.8)]
    half = [
        (147.3, 4.6),
        (146.8, 2.6),
        (145.4, 1.0),
        (143.4, 0.2),
        (142.2, 0.0),
    ]  # the corner of the lid seen from the front
    ends = [(-x, s) for x, s in half] + [(x, s) for x, s in reversed(half)]
    ob = geo.loft(
        "lip",
        [
            geo.yz([(y + (min(s, 0.8) * 0.6 if y < 0 else 0), z - (s if z > 103 else 0)) for y, z in p], x)
            for x, s in ends
        ],
        m["black"],
    )
    X, _ = P(131, 0)
    cuts = [_slab(X - 6, X + 6, 98.9, 103.4, -5, 1.4), geo.box("c", (75, 4, 6), (235.5 - HW, -2.6, 103.4), None, 0)]
    cuts += [_slab(P(px, 0)[0] - 3.4, P(px, 0)[0] + 3.4, 98.8, 103.2, -5, 1.6) for px in (57, 207)]
    geo.cut(ob, cuts, m["void"])
    geo.shade(ob, math.radians(24))
    return ob


def hooks(m):
    """Two latch hooks: a flat stem out of the lip, its foot turned to the right, bright metal along the upper edge."""
    out = []
    for px in (57, 207):
        x = P(px, 0)[0]

        def ell(e, x=x):
            p = [(-2.2, 1.4), (0.8, 1.4), (0.8, -4.7), (3.0, -4.7), (3.0, -6.6), (-1.6, -6.6), (-2.2, -5.6)]
            q = [(e, 0), (-e, 0), (-e, -e), (-e, -e), (-e, e), (e, e), (e, e)]
            return [(x + a + c, y + d) for (a, y), (c, d) in zip(p, q, strict=True)]

        out.append(geo.prism("hook", ell(0), "z", 98.9, 100.7, m["dark"], 0.2, 1))
        out.append(geo.prism("hooktip", ell(0.25), "z", 100.6, 101.0, m["silver"]))
    return out


def strip(m, arts):
    """The raised bar over the hinge line with microphone, status lights and both names."""
    k = m["black"]
    x0, x1 = -123.4, 123.0
    p = [
        (1.0, -92.6),
        (-0.5, -92.9),
        (-0.9, -93.6),
        (-0.9, -103.6),
        (-0.2, -104.7),
        (1.0, -105.0),
        (4.0, -105.0),
        (4.0, -92.6),
    ]
    ob = geo.prism("bar", p, "x", x0, x1, k)
    (cx, cz), (lx, lz) = P(52.5, 179), P(136, 178.7)
    cuts = [
        geo.cylinder("c", 3.0, -3, -0.7, "y", None, (cx, cz), 28),
        _slab(lx - 26.4, lx + 26.4, lz - 3.3, lz + 3.3, -3, -0.7, 3.25),
    ]
    geo.cut(ob, cuts)
    nx = P(72.3, 0)[0]
    cuts = [geo.box("c", (0.7, 3, 3.0), (P(x, 0)[0], -1.2, P(0, 178.5)[1] - 1.5), None, 0) for x in (95, 97.4)] + [
        _slab(nx - 9.8, nx + 9.8, -110, -101.2, -3, 3.2)
    ]
    geo.cut(ob, cuts, m["void"])
    geo.shade(ob, math.radians(24))
    out = [
        ob,
        geo.box("feed", (17.0, 0.9, 1.3), (nx - 0.6, 0.4, -104.4), m["dark"], 0.3, 1),
        geo.box("feed", (1.7, 1.5, 1.7), (nx + 8.6, 0.2, -104.5), m["brass"], 0.4, 2),
    ]
    y = -0.7 - 0.07

    def on(n, px, py, h, yy):
        x, z = P(px, py)
        return mark(m, arts, n, h, (x, yy, z))

    out.append(on("lights", 136, 178.7, 6.5, y))
    out.append(on("lenovo_strip", 198, 178.8, 4.4, -0.97))
    out.append(on("x200", 246.3, 178.6, 5.0, -0.97))
    return out


def lamps(m, front, back):
    """The symbols as lamps: on the bar at depth `front`, the three of the cover's window at `back`."""
    (cx, cz), (bx, bz) = P(live.MIDDLE, 178.7), B(160.6, 5.0)
    k = 7.0 / 7.4  # the window is drawn a little smaller than its picture

    def on_bar(x, y):
        return (cx + x - live.MIDDLE, front, cz - y)

    def on_cover(x, y):
        return (bx + (x - live.WINDOW[0]) * k, back, bz + (y - live.WINDOW[1]) * k)

    return live.symbols(on_bar, m["off"], (0, -1, 0)) + live.symbols(on_cover, m["offlid"], (0, 1, 0), True)


def display(m, arts):
    """Parts of the lid and the glass, still standing upright."""
    out = [shell(m), lip(m), *hooks(m), *strip(m, arts), *lamps(m, -0.79, BACK + 0.09)]
    x, z = P(66.6, -8.4)
    out.append(mark(m, arts, "ultra", 4.1, (x, FACE - 0.07, z)))
    x, _ = P(131, 0)
    out.append(mark(m, arts, "rays", 1.7, (x, -1.98, 98.0)))
    out += live.tag("lamp_think", geo.box("light", (10.6, 0.3, 0.5), (x, -1.0, 103.0), m["grey"], 0, 1))
    for px, py in ((-12, 174), (272.6, 173.4)):
        x, z = P(px, py)
        out.append(geo.cylinder("stop", 2.6, FACE - 0.6, FACE + 0.4, "y", m["rubber"], (x, z), 20, 0.25))
    for px in (-14.6, 275.6):
        x, z = P(px, 95)
        out.append(geo.box("stop", (1.8, 0.9, 10), (x, FACE - 0.1, z - 5), m["rubber"], 0.35, 2))
    r, u = (1, 0, 0), (0, 0, -1)
    y = BACK + 0.07
    x, z = B(160.6, 5.0)
    # the cover has started to round off here: the pill follows it
    out.append(mark(m, arts, "lidlights", 7.0, (x, y, z), r, u))
    x, z = B(36, 184)
    out.append(mark(m, arts, "lenovo_lid", 8.6, (x, y, z), r, u))
    x, z = B(267.5, 176.5)
    a = math.radians(37)
    out.append(
        geo.decal(
            "p_badge",
            28.4,
            11.6,
            (x, y, z),
            (math.cos(a), 0, -math.sin(a)),
            (-math.sin(a), 0, -math.cos(a)),
            m["plate"],
            arts["badge"][0],
        )
    )
    screen, edge = geo.crt_glass(262.3, 164.4, 0, 1.9, 81 - 81.6, RASTER, m["screen"], m["panel"])
    out.append(edge)
    return out, screen


def opened(parts):
    """Shut position turned up by OPEN degrees, in the machine frame."""
    for p in parts:
        geo.move(p, (0, HINGE[1] - PIVOT[1], HINGE[2] - PIVOT[2]), (90 - OPEN, 0, 0), PIVOT)
    return parts
