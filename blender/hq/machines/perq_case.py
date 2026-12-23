"""PERQ 1A cabinet: frame, front moulding, floppy drive, sheet covers. Sources: perq.sources.md.

Own frame: x from the middle, y from the front face (0) to the rear one (670), z from the floor. The numbers of the front
come from a video frame straightened as a plane, see `fz`.
"""

import math

import geo
from parts import mark, wide

W, D, H = 362.0, 670.0, 670.0
FOOT, PLINTH = 40.0, 20.5  # lower edge of the front moulding; underside of the plinth
T = 19.0  # depth of the front and rear mouldings
UP, LOW = 532.0, 509.0  # upper and lower edge of the groove round the cabinet
NECK = 163.0  # half width at the groove
WALL = 2.5
DRIVE = (2.0, 602.0)  # middle of the drive's opening
HOLE = (221.0, 119.0)


def fz(v):
    """Height of a point measured `v` mm below the top in the straightened frame (625 mm there are 630 mm here)."""
    return H - 1.008 * v


def fx(u):
    return u - W / 2


def dish(name, w, z0, z1, r, mat, depth=T, wall=WALL):
    """One half of a front moulding: a hollow lid open to the rear, front edges rounded."""
    h, cz = z1 - z0, (z0 + z1) / 2

    def ring(i, y, q):
        return geo.xz(geo.rrect(w - 2 * i, h - 2 * i, q, 4, 0, cz), y)

    loops = [ring(0, depth, 5)] + [ring(i, a, max(5 - i, 0.6) + i * 0.5) for i, a in reversed(geo.edge_arc(r, 4))]
    loops += [ring(1.2 * r, 0.0, 4)]
    ob = geo.loft(name, loops, mat)
    geo.cut(ob, [geo.prism("s", geo.rrect(w - 2 * wall, h - 2 * wall, 3, 2, 0, cz), "y", wall, depth + 9, None)], mat)
    return ob


def screw(m, x, z, y, r=3.4, out=-1):
    """Pan-head screw with a cross; `out` is the side it looks to along y."""
    a = geo.cylinder("screw", r, y, y + out * 1.7, "y", m["steel"], (x, z), 14, 0.5)
    q = [geo.box("slit", s, (x, y + out * 1.72, z - s[2] / 2), m["void"], 0) for s in ((r * 1.15, 0.2, 0.75), (0.75, 0.2, r * 1.15))]
    return [a, *q]


def moulding(m):
    """The two lids, the black strip between them and the brown neck behind it: one piece on the real machine."""
    b = m["brown"]
    upper, lower = dish("upper", W, UP, H, 8, b), dish("lower", W, FOOT, LOW, 8, b)
    neck = geo.box("neck", (2 * NECK + 8, 1.6, UP - LOW + 8), (0, T - 1.8, LOW - 4), b, 0)
    strip = geo.box("strip", (2 * NECK - 8, 1.2, UP - LOW + 1), (0, T - 3.1, LOW - 0.5), m["black"], 0)
    return upper, lower, [neck, strip]


def front_panel(m, arts):
    b = m["brown"]
    upper, lower, out = moulding(m)
    x, z = DRIVE
    w, h = HOLE
    geo.cut(upper, [geo.prism("s", geo.rrect(w, h, 3.5, 3, x, z), "y", -5, 12, None)], b)
    # two shallow sunk panels, each with two groups of 14 slots
    for v0, v1 in ((506.0, 556.0), (559.4, 609.4)):
        za, zb = fz(v1), fz(v0)
        geo.cut(lower, [geo.prism("s", geo.rrect(266, zb - za, 3, 3, fx(180), (za + zb) / 2), "y", -4, 1.7, None)], b)
    slots = []
    for v0, v1 in ((515.5, 546.8), (568.2, 599.2)):
        for u in (60.3, 199.4):
            for i in range(14):
                za, zb = fz(v1), fz(v0)
                slots.append(geo.prism("s", geo.rrect(5.0, zb - za, 2.3, 2, fx(u + 7.85 * i), (za + zb) / 2), "y", 1.0, 6, None))
    geo.cut(lower, slots, b)
    out += [upper, lower]
    # prints
    y = -0.1
    out.append(wide(m, arts, "word", 91.4, (fx(75.6 + 45.7), y, fz(249.4))))
    for v, t in ((267.4, 3.0), (272.8, 3.8), (278.6, 5.0), (288.6, 8.7)):
        rect = arts["bar"][0]
        out.append(geo.decal("d_bar", 276, t, (fx(213.5), y, fz(v)), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    out.append(wide(m, arts, "rivers", 62.6, (fx(102.4), y, fz(471.6))))
    # control strip
    ys, zs = T - 3.8, (UP + LOW) / 2 + 0.4
    out.append(mark(m, arts, "off", 6.0, (fx(120.0), ys, zs), (1, 0, 0), (0, 0, 1)))
    out.append(mark(m, arts, "on", 6.0, (fx(151.0), ys, zs), (1, 0, 0), (0, 0, 1)))
    out.append(wide(m, arts, "rivers_s", 30.0, (fx(214.4), ys, zs)))
    out.append(geo.box("switchplate", (7.4, 1.0, 16.4), (fx(137.6), ys - 0.4, zs - 8.2), m["socket"], 0.3, 1))
    rocker = geo.prism("switch", [(ys - 1.0, zs - 6.6), (ys - 4.6, zs - 5.8), (ys - 2.2, zs), (ys - 1.4, zs + 6.6), (ys + 0.5, zs + 6.6), (ys + 0.5, zs - 6.6)], "x", fx(135.2), fx(140.0), m["black"], 0.4, 1)
    out.append(rocker)
    for u in (71.4, 285.4):
        out += screw(m, fx(u), zs, ys + 0.1)
    return out


def drive(m):
    """8-inch floppy drive round its own origin: middle of the bezel at 0, 0, 0, front -y. Its door stands open."""
    k = m["drive"]
    w, h = 217.0, 117.0
    top = h / 2

    def v(d):
        """Height of a point `d` below the upper edge."""
        return top - d

    out = [geo.box("dbody", (w, 3.0, h), (0, 45, -top), k, 0)]
    skirt = geo.box("dskirt", (252, 2.0, 129), (0, 12.6, -64.5), k, 0)  # closes the gap between bezel and moulding
    geo.cut(skirt, [geo.box("s", (w + 1, 20, h + 1), (0, 12, -0.5 - top), None, 0)], k)
    out.append(skirt)
    for s in (-1, 1):  # cheeks
        out.append(geo.box("dcheek", (6.6, 42, h), (s * (w / 2 - 3.3), 24, -top), k, 0.8, 1))
    out.append(geo.box("dhead", (w - 13, 41, 6.4), (0, 24.5, v(6.4)), k, 0.8, 1))
    # door: grooved face, below it the ledge one pulls
    out.append(geo.prism("ddoor", [(3.4, v(6.6)), (1.2, v(8.6)), (0.6, v(26.0)), (-1.0, v(27.4)), (-15.4, v(28.2)), (-16.6, v(29.4)), (-16.6, v(34.8)), (-15.4, v(36.0)), (12, v(33.6)), (16, v(6.6))], "x", -w / 2 + 3.0, w / 2 - 1.0, k, 0.6, 1))
    out.append(geo.box("dgroove", (w - 14, 0.5, 1.0), (1.6, 0.8, v(17.2)), m["void"], 0))
    for s in (-1, 1):
        out.append(geo.box("dnotch", (4.6, 1.2, 7.0), (s * 97.0 + 1.6, 0.7, v(24.6)), m["void"], 0.2, 1))
    # slot, its floor and the latch
    out.append(geo.prism("dsill", [(2.0, v(66.0)), (0.6, v(68.0)), (0.6, v(74.0)), (44, v(74.0)), (44, v(58.0)), (8, v(58.0))], "x", -w / 2 + 6.6, w / 2 - 6.6, k, 0.5, 1))
    out.append(geo.box("dlatch", (49, 5, 6.4), (0, 0.4, v(64.8)), m["latch"], 0.8, 1))
    out.append(geo.box("dtab", (4.0, 4.0, 4.0), (-w / 2 + 11, 0.6, v(60.0)), m["latch"], 0.8, 1))
    out.append(geo.box("dvoid", (w - 13, 1.0, 26), (0, 42.4, v(59.0)), m["void"], 0))
    # lower plate with a plain bar standing proud of it
    low = geo.box("dlower", (w - 1.0, 10, 42.6), (0, 5.2, v(117.0)), k, 0.8, 1)
    out.append(low)
    out.append(geo.box("dbutton", (50.0, 6.0, 12.4), (0, -0.6, v(87.8)), m["socket"], 0.9, 1))
    return out


def sheet_u(pts, t):
    """Closed outline of a folded sheet: the open polyline `pts` (x, z) and the same line moved `t` to its left."""
    n = len(pts)
    off = []
    for i, p in enumerate(pts):
        a = pts[i - 1] if i else None
        b = pts[i + 1] if i + 1 < n else None
        da = _dir(a, p) if a else _dir(p, b)
        db = _dir(p, b) if b else da
        na, nb = (-da[1], da[0]), (-db[1], db[0])
        k = 1 + na[0] * nb[0] + na[1] * nb[1]
        off.append((p[0] + t * (na[0] + nb[0]) / k, p[1] + t * (na[1] + nb[1]) / k))
    return pts + off[::-1]


def _dir(a, b):
    d = math.dist(a, b)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def corner(cx, cz, r, a0, a1, n=3):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


Y0, Y1 = T + 0.8, D - T - 0.8  # the covers run between the two mouldings


def top_cover(m):
    x, r = W / 2 - 0.4, 3.0
    line = [(NECK, LOW - 9), (NECK, UP - 0.6), (NECK + 1.2, UP + 0.6), (x - 1, UP + 0.6), (x, UP + 1.6), *corner(x - r, H - 0.4 - r, r, 0, 90), *corner(-x + r, H - 0.4 - r, r, 90, 180), (-x, UP + 1.6), (-x + 1, UP + 0.6), (-NECK - 1.2, UP + 0.6), (-NECK, UP - 0.6), (-NECK, LOW - 9)]
    ob = geo.prism("topcover", sheet_u(line, 1.0), "y", Y0, Y1, m["cream"])
    out = [ob]
    for sx in (-110.0, 104.0):  # heads near the front edge
        out.append(geo.cylinder("topscrew", 3.2, H - 0.6, H + 1.2, "z", m["steel"], (sx, 34), 12, 0.5))
    for s in (-1, 1):  # two screws a side hold its neck to the frame
        for y in (159, 526):
            out.append(geo.cylinder("neckscrew", 3.0, s * NECK, s * (NECK + 1.6), "x", m["steel"], (y, (UP + LOW) / 2 - 1), 10, 0.4))
    return out


def side_cover(m, s):
    """Lower side sheet; its upper edge turns in below the groove, whose wall is the neck of the top cover."""
    x = W / 2 - 0.4
    line = [(x - 14, FOOT + 1), (x - 1, FOOT + 1), (x, FOOT + 2), (x, LOW - 1.6), (x - 1, LOW - 0.6), (NECK + 2, LOW - 0.6)]
    pts = sheet_u(line, 1.0)
    if s < 0:
        pts = [(-a, b) for a, b in pts][::-1]
    return [geo.prism("sidecover", pts, "y", Y0, Y1, m["cream"])]


def frame(m):
    """Taupe frame on a brown plinth, feet; the drive hangs in it. Only what shows when the covers are off."""
    b, t = m["brown"], m["taupe"]
    out = []
    tray = geo.box("plinth", (324, D - 28, FOOT - PLINTH), (0, D / 2, PLINTH), b, 1.5, 2)
    geo.cut(tray, [geo.box("s", (300, D - 52, 40), (0, D / 2, PLINTH - 24), None, 0)], b)
    out.append(tray)
    for y in (T + 14, D - T - 14):
        for s in (-1, 1):
            out.append(geo.box("post", (22, 24, H - FOOT - 3), (s * 150, y, FOOT), t, 0.8, 1))
        h = 14 if y < 100 else 5  # the rear one lies above the fans, which stand free
        out.append(geo.box("rail", (300, 20, h), (0, y, H - 3 - h), t, 0.8, 1))
    out.append(geo.box("crossbar", (280, 3, 34), (0, T + 5, 502), t, 0.6, 1))
    for s in (-1, 1):
        for z in (LOW - 6, H - 17, FOOT):
            out.append(geo.box("siderail", (14, D - 90, 14), (s * 154, D / 2, z), t, 0))
    for x in (-150, 150):
        for y in (45, D - 45):
            foot = [geo.xy([(x + r * math.cos(2 * math.pi * i / 24), y + r * math.sin(2 * math.pi * i / 24)) for i in range(24)], z) for r, z in ((9.4, 0.2), (10.6, 1.0), (10.6, 3.4), (9.0, 5.2), (5.2, 7.6), (4.2, 9.6), (4.2, PLINTH + 1))]
            out.append(geo.loft("foot", foot, m["steel"], True, False))
    for ob in drive(m):
        out.append(geo.move(ob, (DRIVE[0], 2.0, DRIVE[1])))
    core = geo.box("fill_core", (284, 480, 590), (0, 325, 60), m["pit"], 0)
    low = geo.box("fill_low", (284, 2, 440), (0, 34, 50), m["pit"], 0)
    # black right behind the slots and in the mouth of the drive: the far version looks no deeper than 26 mm
    slots = geo.box("fill_slots", (256, 1, 100), (0, 4.4, 62), m["pit"], 0)
    mouth = geo.box("fill_mouth", (201, 1, 20), (DRIVE[0], 24, DRIVE[1] - 4), m["pit"], 0)
    return [*out, core, low, slots, mouth]


BAY = ((-138.0, 66.0, 48.0), (138.0, 570.0, 650.0))


def far(mat):
    """Outside of the cabinet for the far version, without the faces nobody sees."""

    def lp(w, d, z, r=3):
        return geo.xy(geo.rrect(w, d, r, 1, 0, D / 2), z)

    n = (2 * NECK, D - 2 * T + 6)
    out = [geo.loft("f", [lp(W, D, FOOT), lp(W, D, LOW), lp(*n, LOW), lp(*n, UP), lp(W, D, UP), lp(W, D, H - 2), lp(W - 4, D - 4, H)], mat, False, True)]
    out.append(geo.loft("f", [lp(324, D - 28, PLINTH), lp(324, D - 28, FOOT)], mat, False, False))
    for x in (-150, 150):
        for y in (45, D - 45):
            foot = [[(x + r * math.cos(math.pi * i / 4), y + r * math.sin(math.pi * i / 4)) for i in range(8)] for r in (10.6, 9, 4.6, 4.6)]
            out.append(geo.loft("f", [geo.xy(q, z) for q, z in zip(foot, (0.2, 5.2, 8, PLINTH), strict=True)], mat, False, False))
    ledge = [(-14.6, 632.3), (-14.6, 624.5), (3, 624.5), (3, 632.3)]
    out.append(geo.prism("f", ledge, "x", DRIVE[0] - 105, DRIVE[0] + 107, mat))
    return out
