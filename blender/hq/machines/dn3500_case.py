"""Case of the Apollo DN3500: the painted cover with its side vents, and the plastic front with ten grooves."""

import geo

from machines.dn3500_dim import (
    BACK,
    BAR,
    BLOCK,
    FLOOR,
    FRONT,
    GROOVE,
    HALF,
    LIP0,
    PANEL,
    PITCH,
    SEAM,
    SHEET,
    WINDOW,
    WRAP,
    H,
    slab,
)

T = 1.3
VENTS = [(-111.5 + 27.1 * i, z) for i in range(14) for z in ((158.9, 163.5), (150.0, 154.0))]


def cover(m):
    """Sheet bent over the top and both sides, open at the rear; two rows of vents high on each side."""
    a, r, y0 = HALF, 2.4, SEAM + 0.7
    arc = [(a - q, H - k) for q, k in ((0.0, r), (0.18 * r, 0.62 * r), (0.62 * r, 0.18 * r), (r, 0.0))]
    b = a - T
    pts = [
        (a, 13.0),
        *arc,
        *[(-x, z) for x, z in reversed(arc)],
        (-a, 13.0),
        (-b, 13.0),
        (-b, H - T),
        (b, H - T),
        (b, 13.0),
    ]
    ob = geo.prism("cover", pts, "y", y0, BACK, m["paint"])
    holes = [slab("c", s * (a - 4), s * (a + 4), y, y + 24.0, z0, z1, None) for s in (-1, 1) for y, (z0, z1) in VENTS]
    geo.cut(ob, holes)
    return [ob]


def bar(m, i, x1=HALF, x0=-HALF, y=FRONT):
    """One bar of the louvre; its ends run round the corner of the case."""
    z = LIP0 - PITCH * i
    return slab("bar", x0, x1, y, FRONT + WRAP, z, z + (BAR if i else H - LIP0), m["case"], 0.7, 2)


def chin(m):
    f = FRONT
    side = [(f + WRAP, 42.8), (f, 42.8), (f, 36.8), (f + 3.6, 25.7), (f + 14.0, 10.6), (SEAM, 10.0), (SEAM, 42.8)]
    return geo.prism("chin", side, "x", -HALF, HALF, m["case"], 0.8, 2)


def front(m):
    """The plastic front: core at the bottom of the grooves, bars, the panels round the badge and the floppy drive."""
    f, k = FRONT, m["case"]
    x0, x1, zp = PANEL
    w0, w1, wz0, wz1 = WINDOW
    out = [bar(m, i, BLOCK) for i in range(6)] + [bar(m, i) for i in range(6, 10)] + [chin(m)]
    # walls behind the bars; the drive's bay stays open
    wall = [
        (-HALF + 7.0, w0 - 0.6, 42.0, H - 0.3),
        (w0 - 0.7, HALF - 7.0, 42.0, 100.5),
        (w1 + 0.6, HALF - 7.0, 100.0, H - 0.3),
    ]
    out += [slab("wall", a, b, f + GROOVE, f + GROOVE + 2.5, c, d, m["groove"]) for a, b, c, d in wall]
    for s in (-1, 1):
        out.append(slab("cheek", s * (HALF - 7.0), s * (HALF - 9.5), f + GROOVE, SEAM, 42.0, H - 0.3, m["groove"]))
        out.append(slab("post", s * HALF, s * (HALF - 8.0), f + WRAP - 0.3, SEAM, 42.0, H - 0.05, k, 0.5, 1))
    out.append(slab("roof", -HALF + 0.8, HALF - 0.8, f + 6.0, SEAM, H - 2.2, H, k, 0.3, 1))
    # the short louvre ends in a post, then a dark joint, then the badge panel
    out.append(slab("mullion", BLOCK, -80.2, f, f + 11, LIP0 - PITCH * 5, H, k, 0.6, 2))
    out.append(slab("fill_joint", -80.4, x0 + 0.2, f + 2.0, f + 9, zp, H - 0.6, m["dark"]))
    for i in range(5):
        z = LIP0 - PITCH * i
        out.append(
            slab("slot_end", BLOCK - 7.5, BLOCK + 0.5, f + 5.5, f + GROOVE + 0.4, z - (PITCH - BAR), z, m["groove"])
        )
    out.append(badge_panel(m))
    top = H - 0.02
    out.append(slab("brow", x1 - 0.5, 147.0, f + 1.2, f + 14, wz1, top, k, 0.6, 2))
    out.append(slab("brow", 145.0, 228.6, f + 3.4, f + 14, wz1 + 1.0, top, k, 0.6, 2))
    step = [(143.8, f + 1.25), (147.6, f + 3.5), (147.6, f + 8), (143.8, f + 8)]
    out.append(geo.prism("brow", step, "z", wz1 + 0.05, top - 0.05, k))
    out.append(slab("cheekbone", 228.0, HALF, f, f + WRAP, wz1, top, k, 1.6, 3))
    out.append(slab("cheekbone", 229.5, HALF, f + 0.7, f + WRAP, wz0 + 0.9, wz1 - 0.9, k, 0.5, 2))
    out.append(slab("cheekbone", 229.0, HALF - 1.0, f + 2.0, f + WRAP, wz0 - 0.5, wz1 + 0.5, m["groove"]))
    out.append(slab("sill", x1 - 0.5, HALF, f + 0.8, f + WRAP, zp, wz0, k, 0.6, 2))
    return out


def badge_panel(m):
    """Panel of the badge, with the five long grooves in which the lamps lie."""
    x0, x1, z0 = PANEL
    f = FRONT
    ob = slab("badge_panel", x0, x1, f, f + 14, z0, H, m["case"], 0.7, 2)
    geo.cut(ob, [slab("c", 48.0, x1 + 3, f - 3, f + 0.55, z - 1.3, z + 1.3, None) for z in lamp_rows()])
    geo.cut(ob, [slab("c", 48.0, 59.3, f - 3, f + 5.0, z - 1.25, z + 1.2, None) for z in lamp_rows()], m["groove"])
    return ob


def lamp_rows():
    from machines.dn3500_dim import LAMP_STEP, LAMP_Z

    return [LAMP_Z - LAMP_STEP * i for i in range(5)]


def dark(m):
    """Black backing for the baked far model and for the eye behind vents and grooves. Gone when the machine is opened."""
    v = m["void"]
    out = [slab("fill_side", s * (HALF - 6.0), s * (HALF - 7.0), SEAM + 2, SHEET - 6, 16, H - 4, v) for s in (-1, 1)]
    out.append(slab("fill_top", -HALF + 7, HALF - 7, SEAM + 2, SHEET - 6, H - 6, H - 5, v))
    return out


def base(m):
    """Bottom pan and its four feet. The feet are an ESTIMATE: no photo shows the under side."""
    out = [slab("pan", -243.0, 243.0, SEAM - 6, SHEET - 1.4, FLOOR, FLOOR + 1.2, m["zinc"])]
    out += [slab("pan_side", s * 243.0, s * 262.0, SEAM - 4, SHEET - 1.4, 15.0, 16.2, m["zinc"]) for s in (-1, 1)]
    out += [slab("pan_step", s * 243.0, s * 241.8, SEAM - 6, SHEET - 1.4, FLOOR, 16.2, m["zinc"]) for s in (-1, 1)]
    for x in (-205.0, 205.0):
        for y in (-100.0, 245.0):
            out.append(geo.cylinder("foot", 9.5, 0.0, FLOOR + 0.4, "z", m["black"], (x, y), 20, 1.0))
    return out


def far(m):
    """The whole outside with few faces: the grooves are kept as painted shade."""
    f = FRONT + 0.6
    side = [(f, H), (f, 36.8), (f + 14, 10.6), (BACK, 13.0), (BACK, H)]
    return [geo.prism("f_case", side, "x", -HALF, HALF, m["paint"])]
