"""Processor of the Xerox 6085: covers, switch module, base and the bare chassis inside.

Frame: x 0 in the middle, y 0 the front face of the body, z 0 the desk; seen from the front, x to the right.
Heights are those read off the front photo with its camera solved. Sources: xdr6085.sources.md.
"""

import math

import geo

W, D, H = 241.0, 310.0, 533.0  # body; the base rail stands 7 mm in front of it
BASE_W, RAIL_Y = 297.0, -7.0
SEAM, FOOT = 474.0, 33.0  # top and bottom edge of the front cover
PITCH = W / 7
GROOVES = [-W / 2 + PITCH * i for i in range(1, 7)]
EDGE = 529.2  # upper edge of the front face; a low chamfer rises from there to the top
CAP = 116.5  # half width of the top cover; a sloped shoulder takes it out to the side covers
MOD = (GROOVES[0] + 0.3, GROOVES[1] - 0.3)
SIDE_Y = (24.0, 306.0)  # side covers, front to rear
SKIRT = 60.0  # height where the skirt starts


def front_cover(m):
    """Moulded front with seven bands; its flanks turn back to the side covers."""

    def lp(i, y, up=0.0):
        z0, z1 = FOOT + i, SEAM - 0.8 - i - up
        return geo.xz(geo.rrect(W - 2 * i, z1 - z0, [1.5, max(5 - i, 0.8), max(5 - i, 0.8), 1.5], 4, 0, (z0 + z1) / 2), y)

    loops = [lp(i, y) for i, y in geo.edge_arc(2.2, 3)] + [lp(0, SIDE_Y[0] - 0.7), lp(2.8, SIDE_Y[0] - 0.7), lp(2.8, 3.0)]
    ob = geo.loft("front", loops, m["brown"])
    geo.cut(ob, [geo.box("s", (1.2, 2.4, 500), (x, 0, 20), None, 0) for x in GROOVES], m["seam"])
    return [ob]


def side_cover(m, s):
    """Side sheet: plain wall, sloping skirt with its ribs, three lugs that hook under the top cover."""
    y0, y1 = SIDE_Y
    out = [(W / 2, SEAM - 1.6), (W / 2, SKIRT), (BASE_W / 2 - 1, 13.6)]
    inn = [(BASE_W / 2 - 4.6, 13.6), (W / 2 - 3, SKIRT + 0.6), (W / 2 - 3, SEAM - 1.6)]
    pts = [(s * x, z) for x, z in out + inn]
    ob = geo.prism("side", pts if s < 0 else pts[::-1], "y", y0, y1, m["brown"])
    geo.bevel(ob, 0.9, 2, 40)
    parts = [ob]
    # the skirt is closed at both ends; in front it runs on under the flank of the front cover
    q = [(W / 2 + 0.4, SKIRT - 0.6), (BASE_W / 2 - 1.2, 13.6), (W / 2 + 0.4, 13.6)]
    q = [(s * x, z) for x, z in q]
    for a, b in ((2.0, y0), (y1 - 3.0, y1)):
        parts.append(geo.prism("skirtend", q if s < 0 else q[::-1], "y", a, b, m["brown"]))
    # ribs of the skirt, low relief
    ax, az, bx, bz = W / 2 + 3.4, SKIRT - 6.0, BASE_W / 2 - 4.4, 19.6
    k = math.hypot(bx - ax, bz - az)
    nx, nz = (az - bz) / k, (bx - ax) / k
    n = 34
    ribs = []
    for i in range(n):
        y = y0 + 12 + (y1 - y0 - 24) * i / (n - 1)
        q = [(ax - nx, az - nz), (ax + nx * 0.7, az + nz * 0.7), (bx + nx * 0.7, bz + nz * 0.7), (bx - nx, bz - nz)]
        ribs.append(geo.prism("rib", [(s * x, z) for x, z in q], "y", y - 1.6, y + 1.6, m["brown"]))
    parts.append(geo.join(ribs, "ribs"))
    for y in (70, 165, 260):
        pts = [(y + 12 * math.cos(t * math.pi / 8), SEAM - 3 + 9 * math.sin(t * math.pi / 8)) for t in range(9)]
        a, b = sorted((s * (W / 2 - 7.2), s * (W / 2 - 5.6)))
        parts.append(geo.prism("lug", pts, "x", a, b, m["brown"]))
        c, d = sorted((s * (W / 2 - 7.2), s * (W / 2 - 2)))
        parts.append(geo.box("lugfoot", (d - c, 20, 3), ((c + d) / 2, y, SEAM - 9), m["brown"], 0))
    return parts


def cap_loop(hx, y0, y1, z, r=2.0):
    return geo.xy(geo.rrect(2 * hx, y1 - y0, r, 2, 0, (y0 + y1) / 2), z)


def top_cover(m):
    """Top cover: hollow, open below; slot for the switch module; slits in the ledge above the front."""
    y1 = SIDE_Y[1]
    loops = [cap_loop(W / 2, 4.6, y1, SEAM), cap_loop(W / 2 - 0.6, 4.6, y1, SEAM + 1.2), cap_loop(CAP + 0.6, 4.6, y1, 483.0), cap_loop(CAP, 0.0, y1, 483.4),
             cap_loop(CAP, 0.0, y1, EDGE - 0.6), cap_loop(CAP - 0.3, 0.7, y1 - 0.4, EDGE + 0.4), cap_loop(CAP - 3.2, 7.4, y1 - 3.2, H - 0.3), cap_loop(CAP - 4.6, 9.0, y1 - 4.6, H)]  # fmt: skip
    ob = geo.loft("cap", loops, m["brown"])
    geo.shade(ob, math.radians(24))
    inner = [cap_loop(W / 2 - 3.2, 7.0, y1 - 2.5, SEAM - 5), cap_loop(W / 2 - 3.2, 7.0, y1 - 2.5, SEAM + 1.4), cap_loop(CAP - 2.5, 7.0, y1 - 2.5, 484),
             cap_loop(CAP - 2.5, 7.0, y1 - 2.5, 526), cap_loop(CAP - 6, 10, y1 - 6, H - 2.6)]  # fmt: skip
    geo.cut(ob, [geo.loft("s", inner, None)], m["brown"])
    geo.cut(ob, [geo.box("s", (MOD[1] - MOD[0] + 0.8, 40, H + 20 - SEAM), ((MOD[0] + MOD[1]) / 2, 5.0, SEAM - 6), None, 0)], m["seam"])
    # the rear is open: the card plates and the rear cover reach up under the top
    geo.cut(ob, [geo.box("s", (2 * CAP - 5.4, 40, 58), (0, y1, SEAM - 5), None, 0)], m["brown"])
    # six grooves front to back; the two beside the module start behind it
    grooves = []
    for i, x in enumerate(GROOVES):
        a = 26.5 if i < 2 else 4.6
        q = [(a, H + 1), (a, H - 1.4 if i < 2 else EDGE - 0.6), (a + 0.01 if i < 2 else 9.4, H - 1.4), (y1 + 2, H - 1.4), (y1 + 2, H + 1)]
        grooves.append(geo.prism("s", q, "x", x - 0.65, x + 0.65, None))
    geo.cut(ob, grooves, m["seam"])
    geo.cut(ob, [geo.box("s", (1.8, 12, 7.2), (x, 4, SEAM + 1.2), None, 0) for x in (-110.0, 110.5)], m["pit"])
    return [ob]


def switch_module(m, arts):
    """The second band of the top: XEROX, power rocker, three ribs, B Reset. Stays on the chassis."""
    x0, x1 = MOD
    w, xm = x1 - x0, (x0 + x1) / 2
    k = m["brown"]

    def block(name, z0, z1, a=x0, b=x1, y=0.0):
        return geo.box(name, (b - a, 18, z1 - z0), ((a + b) / 2, y + 9, z0), k, 0.5, 1)

    top = geo.prism("modtop", [(0, 519.2), (0, EDGE - 0.6), (0.7, EDGE + 0.4), (7.4, H - 0.3), (9.0, H), (25.0, H), (25, H - 3), (18, 519.2)], "x", x0, x1, k, 0.3, 1)
    # below the logo the left seam closes up; the right one stays open and dark
    mid = block("modmid", 498.6, 518.9, x0 - 0.6, x1 - 1.0, 0.02)
    sx, sz = xm + 2.2, 508.9
    geo.cut(mid, [geo.box("s", (25.4, 24, 19.2), (sx, 0, sz - 9.6), None, 0.8, 2)], m["pit"])
    low = block("modlow", 475.8, 498.0)
    geo.cut(low, [geo.box("s", (w - 6, 5, 1.0), (xm + 1, 0, z), None, 0) for z in (493.9, 490.0)], m["seam"])
    geo.cut(low, [geo.box("s", (11.4, 5, 7.0), (x1 - 8.3, 0, 479.4), None, 0.6, 1)], m["pit"])
    lx, lz = xm + 5.6, 494.3  # the green power light, lit, in the upper of the two grooves
    geo.cut(low, [geo.box("s", (8.0, 5, 4.8), (lx, 0, lz - 2.4), None, 0.4, 1)], m["pit"])
    light = geo.box("powerlight", (7.0, 4, 3.8), (lx, 1.8, lz - 1.9), m["lit"], 0.5, 2)
    out = [light, geo.box("modback", (w + 8, 3, 54), (xm, 25.6, 476), m["pit"], 0), top, mid, low]
    # rocker: frame, then a paddle pressed in at its upper half (on)
    fr = geo.box("rframe", (25.0, 3.4, 18.8), (sx, 0.7, sz - 9.4), m["black"], 0.5, 2)
    geo.cut(fr, [geo.box("s", (20.4, 9, 14.6), (sx, 0, sz - 7.3), None, 0.5, 1)], m["pit"])
    prof = [(4, sz + 7.0), (1.6, sz + 7.0), (0.9, sz + 0.4), (0.7, sz - 0.4), (-2.0, sz - 7.0), (4, sz - 7.0)]
    pad = geo.prism("rocker", prof, "x", sx - 9.9, sx + 9.9, m["black"], 0.4, 2)
    red = geo.box("reset", (10.2, 6, 5.8), (x1 - 8.3, 2.0, 480.0), m["red"], 0.7, 2)
    out += [fr, pad, red]
    r, u = (1, 0, 0), (0, 0, 1)

    def mark(name, wide, x, z, y=-0.07, up=u):
        rect, asp = arts[name]
        return geo.decal("d_" + name, wide, wide / asp, (x, y, z), r, up, m["decal"], rect)

    out += [mark("logo_w", 23.6, xm - 0.9, 523.9), mark("reset", 14.6, x0 + 11.2, 482.2)]
    out += [mark("on", 1.7, sx - 0.4, sz + 3.6, 1.14, (0, 0.106, 1)), mark("off", 3.5, sx + 0.2, sz - 3.6, -0.74, (0, 0.4, 1))]
    return out


def base(m):
    """Base plate, and the front rail in five pieces with the middle one set back."""
    b = BASE_W / 2
    ob = geo.prism("base", geo.rrect(BASE_W, D - 4.0, 5, 3, 0, (D + 4.0) / 2), "z", 0.6, 13.4, m["brown"], 0.9, 2)
    out = [ob]
    cuts = [-b, -b + 35.4, -b + 90.0, b - 90.0, b - 35.4, b]
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:], strict=False)):
        g0, g1 = (0 if i == 0 else 0.9), (0 if i == 4 else 0.9)
        y0 = RAIL_Y + (4.6 if i == 2 else 0)
        prof = [(12, 0.6), (y0 + 0.8, 0.6), (y0, 2.4), (y0, 9.6), (y0 + 1.6, 11.2), (4.4, 14.6), (12, 14.6)]
        a = geo.prism("rail", prof, "x", x0 + g0, x1 - g1, m["brown"], 0.6, 1)
        out.append(a)
    out.append(geo.box("railgap", (BASE_W - 6, 6, 9), (0, 3, 1.6), m["seam"], 0))
    # what shows between the rail and the front cover: the air intake, dark
    out.append(geo.box("intake", (W - 1, 3, 22), (0, 11.5, 13), m["seam"], 0))
    for x in (-128, 128):
        for y in (24, 286):
            out.append(geo.cylinder("foot", 9, 0, 1.4, "z", m["black"], (x, y), 14))
    return out


def chassis(m):
    """Folded sheet round the empty card cage: floor, deck, four corner posts, front bulkhead."""
    z0, z1, y0, y1 = 58.0, 470.0, 10.0, 286.0
    k, x = m["steel"], W / 2 - 7.0
    out = [geo.box("floor", (2 * x, y1 - y0 - 8, 1.0), (0, (y0 + y1) / 2 - 4, z0), k, 0), geo.box("deck", (2 * x, y1 - y0, 1.0), (0, (y0 + y1) / 2, z1 - 1), k, 0)]
    for sx in (-1, 1):
        for y, sy in ((y0, 1), (y1 - 1, -1)):
            out.append(geo.box("post", (1.0, 14, z1 - z0 - 6), (sx * (x - 0.5), y + sy * 7, z0 + 6), k, 0))
            if not (sx < 0 and sy < 0):  # the power supply stands in this corner
                out.append(geo.box("post", (14, 1.0, z1 - z0 - 6), (sx * (x - 7), y + 0.5, z0 + 6), k, 0))
        out.append(geo.box("wallfoot", (1.0, y1 - y0 - 12, 44), (sx * (x - 0.5), (y0 + y1) / 2 - 2, 15), k, 0))
    out.append(geo.prism("fill_seam", geo.rrect(W - 7.4, 260, 1, 1, 0, 147), "z", 466, 480, m["pit"]))
    out.append(geo.box("fill_core", (2 * x - 4, 236, z1 - z0 - 8), (0, 134, z0 + 4), m["pit"], 0))
    return out


def far_lines(mat):
    """Far bake only: the grooves, wide enough for the coarse far map to catch every one."""
    out = [geo.box("l", (2.2, 0.4, SEAM - FOOT - 6), (x, -0.1, FOOT + 3), mat, 0) for x in GROOVES]
    return out + [geo.box("l", (2.2, D - 40 if i < 2 else D - 16, 0.3), (x, (D + 26) / 2 if i < 2 else D / 2 + 4, H - 0.1), mat, 0) for i, x in enumerate(GROOVES)]


def far_filling(mat):
    """Far bake only: closes the small gaps low on the machine, through which the bake would miss it."""
    return [geo.box("l", (BASE_W - 5, D - 4, 10.5), (0, D / 2 - 1, 0.8), mat, 0), geo.box("l", (W - 9, 16, 46), (0, 292, 12), mat, 0)]


def far(mat):
    b = BASE_W / 2
    body = geo.prism("f", geo.rrect(W, D - 2, 3, 1, 0, D / 2), "z", 11, SEAM, mat)
    cap = geo.loft("f", [cap_loop(W / 2, 0, D - 4, SEAM, 3)[::3], cap_loop(CAP, 0, D - 4, 485, 3)[::3], cap_loop(CAP, 0, D - 4, 526, 3)[::3], cap_loop(CAP - 5, 7, D - 8, H, 3)[::3]], mat)
    plate = geo.prism("f", [(-b, RAIL_Y), (b, RAIL_Y), (b, D - 5), (-b, D - 5)], "z", 0.5, 12, mat)
    out = [body, cap, plate]
    for s in (-1, 1):
        q = [(s * (W / 2 - 1), SKIRT), (s * (b - 1), 14), (s * (W / 2 - 1), 14)]
        out.append(geo.prism("f", q if s > 0 else q[::-1], "y", 4, D - 5, mat))
    return out
