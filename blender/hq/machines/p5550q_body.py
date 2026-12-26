"""Outer covers of the p5 550Q: side cover, wrap over the top and the right side, cap, rear hood and foot plate. The parts are those of
IBM's exploded view iphau760; the width of the foot plate and the rear are SCALED from iphau721, depths along the machine ESTIMATE from
the sister machines' photographs, stretched to the 779 mm that IBM gives.
"""

import geo

from machines.p5550q_kit import BACK, COVER, FLOOR, H, HALF, HOOD, REAR, ROOF, SIDE, slab

T = 1.6
CAP_END = -148.0  # where the slope at the rear of the cap meets the top of the body
FOOT = 154.5  # half of 309 mm
SLOPE = (190.0, 334.0)  # height where the hood's rear edge starts to slope, and its depth at the bottom


def side_cover(m):
    """The service cover, on the left: one sheet with a flange round the rear edge."""
    s = m["case"]
    out = [slab("sidecover", -HALF, -HALF + T, FLOOR, ROOF, SIDE, HOOD, s, 0.7, 2)]
    out.append(slab("sideflange", -HALF + 0.4, -60.0, FLOOR + 14, ROOF - 8, HOOD - 1.6, HOOD, s, 0.4))
    out.append(slab("sidehem", -HALF + 0.6, -HALF + 3.4, FLOOR + 3, ROOF - 3, SIDE + 0.4, SIDE + 1.8, s))
    for z in (430.0, 66.0):
        ring = [(6.2, HOOD + 9.0), (7.0, HOOD + 8.2), (7.0, HOOD + 2.0), (4.0, HOOD + 1.6), (4.0, HOOD)]
        from machines.p5550q_kit import turned

        head = turned("thumb", -80.0, z, [(r, y) for r, y in reversed(ring)], m["blue"], 14, False, True)
        out.append(head)
    return out


def wrap(m):
    """Top and right side, one folded sheet."""
    a, b = HALF, HALF - T
    pts = [
        (-a + T + 0.4, ROOF),
        (-a + T + 0.4, ROOF - T),
        (b - 1.5, ROOF - T),
        (b, ROOF - T - 1.5),
        (b, FLOOR),
        (a, FLOOR),
        (a, ROOF - 3),
        (a - 1, ROOF - 0.8),
        (a - 3, ROOF),
    ]
    return [geo.prism("wrap", pts, "y", SIDE, HOOD, m["case"])]


def cap(m):
    f, s = COVER, m["case"]
    low = ROOF + 0.3
    pts = [
        (f - 0.6, 521.2),
        (SIDE, 521.2),
        (SIDE, low),
        (CAP_END, low),
        (CAP_END - 34, H),
        (f + 5, H),
        (f + 1.2, H - 1.2),
        (f - 0.6, H - 5),
    ]
    ob = geo.prism("cap", pts, "x", -HALF, HALF, s, 1.0, 2)
    # window in the slope that IBM's rear view shows
    n = (34.0, H - low)
    cut = geo.prism(
        "c", [(CAP_END - 32, 517), (CAP_END + 40, 517), (CAP_END + 40, 482), (CAP_END - 32, 482)], "x", -45, 45, None
    )
    geo.cut(ob, [cut], m["void"])
    assert n[1] > 0
    return [ob]


def hood(m, side=False):
    """Deep frame at the rear, open to the rear and below: the leads leave through it. Its left wall (`side`) belongs to the side cover."""
    s = m["case"]
    ob = slab("hood", -HALF, HALF, FLOOR, ROOF, HOOD + 0.8, BACK, s, 1.4, 2)
    geo.cut(ob, [slab("c", -HALF + 2.6, HALF - 2.6, FLOOR - 20, ROOF - 2.6, HOOD - 5, BACK + 9, None)], s)
    z, y = SLOPE
    geo.cut(
        ob,
        [
            geo.prism(
                "c", [(BACK + 0.0, z), (BACK + 30, z), (BACK + 30, -9), (y - 3.6, -9), (y, FLOOR)], "x", -140, 140, None
            )
        ],
        s,
    )
    wall = -HALF + 2.6
    geo.cut(ob, [slab("c", wall if side else -HALF - 9, HALF + 9 if side else wall, 0, H, HOOD - 5, BACK + 9, None)], s)
    if side:
        return [ob]
    lip = slab("hoodlip", -HALF + 3, HALF - 3, ROOF - 14, ROOF - 3, HOOD + 1.0, HOOD + 2.6, s)
    geo.cut(
        lip,
        [slab("c", x - 9, x + 9, ROOF - 10.5, ROOF - 7.0, HOOD - 5, HOOD + 9, None) for x in (42.0, -42.0)],
        m["void"],
    )
    return [ob, lip, slab("hoodlip", HALF - 10, HALF - 2.4, FLOOR + 4, ROOF - 14, HOOD + 1.0, HOOD + 2.6, s)]


def foot(m):
    """Steel tray below the machine with a flat wing at each side, on pads."""
    s = m["case"]
    y0, y1 = SIDE + 6, REAR + 8
    pts = [
        (-FOOT, 3.0),
        (FOOT, 3.0),
        (FOOT, 6.0),
        (92, 6.0),
        (90, FLOOR - 0.4),
        (-90, FLOOR - 0.4),
        (-92, 6.0),
        (-FOOT, 6.0),
    ]
    out = [geo.prism("footplate", pts, "y", y0, y1, s, 0.6, 1)]
    for x in (-FOOT + 16, FOOT - 16):
        out += [geo.cylinder("pad", 9.0, 0, 3.0, "z", m["ribs"], (x, y), 16) for y in (y0 + 18, y1 - 18)]
    for x in (-54.0, 54.0):
        for y in (y0 + 24, y1 - 24):
            out.append(slab("pad", x - 23, x + 23, 0, 3.0, y - 12, y + 12, m["ribs"]))
    return out


def far(k):
    z, y = SLOPE
    pts = [
        (SIDE, FLOOR),
        (y, FLOOR),
        (BACK, z),
        (BACK, ROOF),
        (CAP_END, ROOF),
        (CAP_END - 34, H),
        (COVER - 0.6, H),
        (COVER - 0.6, 8),
        (SIDE, 8),
    ]
    body = geo.prism("f", pts, "x", -HALF, HALF, k)
    # the open rear: a pocket as deep as the hood
    geo.cut(body, [slab("c", -HALF + 3, HALF - 3, 5, ROOF - 3, REAR + 0.5, BACK + 20, None)], k)
    return [body, slab("f", -FOOT, FOOT, 3, 6, SIDE + 6, REAR + 8, k)]
