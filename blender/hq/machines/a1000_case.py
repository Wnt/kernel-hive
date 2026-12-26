"""Outer case of the Amiga 1000: cover, base with its rails and power supply block, front moulding.
Unit frame: x = 0 the middle, y = 0 the front face, z = 0 the desk. Photos give x from the left edge
of the front (`X`) and depth below the top (`Z`). Sources: a1000.sources.md."""

import math

import geo
from commodore import paint, plate, rounded

W, D, H = 451.0, 330.0, 108.0
SEAM, LOW, LIP = 72.0, 35.5, 18.2  # joint of cover and base, underside, depth of the front moulding
WALL, TAPER, TOP = 2.5, 2.5, 1.0  # the sides lean in by TAPER to the underside, by TOP to the top
C0, C1 = 118.3, 297.5  # the clip-on cover in the middle of the front


def X(u):
    return u - W / 2


def Z(depth):
    return H - depth


def arc(cx, cz, r, a, b, n=5):
    return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cz + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def upper(d, z0=None):
    """Right seam over the top to the left seam, `d` inside the outer face."""
    h, t = W / 2 - d, W / 2 - TOP - d
    r = max(5.0 - d, 0.8)
    z0 = SEAM if z0 is None else z0
    p = arc(t - r, H - d - r, r, 0, 90) + arc(-t + r, H - d - r, r, 90, 180)
    return [(h, z0), *p, (-h, z0)]


def lower(d, z1=None):
    h, t = W / 2 - d, W / 2 - TAPER - d
    r = max(3.5 - d, 0.8)
    z1 = SEAM if z1 is None else z1
    p = arc(-t + r, LOW + d + r, r, 180, 270) + arc(t - r, LOW + d + r, r, 270, 360)
    return [(-h, z1), *p, (h, z1)]


def whole(d):
    return upper(d)[:-1] + lower(d)[:-1]


def shell(name, half, z, mat):
    """Half of the hollow body; its rear end has a thicker lip round the rear panel."""
    y0 = LIP + 0.7

    def ring(d, inner, y):
        return geo.xz(half(d, z) + half(inner, z)[::-1], y)

    st = [ring(0.5, WALL, y0), ring(0, WALL, y0 + 0.5), ring(0, WALL, 322), ring(0, 4.6, 324.5), ring(0, 4.6, D - 1.4), ring(0.45, 4.4, D - 0.4), ring(1.4, 3.6, D)]
    return geo.loft(name, st, mat)


# --- cover ------------------------------------------------------------------
SW = (24.0, 48.0, 27.0, 46.0)  # power switch opening: y from the front, depth below the top


def switch_frame(m):
    """Bevelled mouth of the power switch in the left wall."""
    cy, cz, w, h = (SW[0] + SW[1]) / 2, Z((SW[2] + SW[3]) / 2), SW[1] - SW[0], SW[3] - SW[2]

    def lp(q, x):
        return [geo.Vector((x - 0.0, a, b)) for a, b in geo.rrect(w - 2 * q, h - 2 * q, 0.8, 2, cy, cz)]

    return geo.loft("mouth", [lp(-0.3, -W / 2 + 0.7), lp(0, -W / 2 + 0.25), lp(3.4, -W / 2 + 4.6), lp(3.4, -W / 2 + 9), lp(-0.3, -W / 2 + 9)], m["case"], closed=True)


def switch_hole():
    return geo.box("s", (12, SW[1] - SW[0], SW[3] - SW[2]), (-W / 2, (SW[0] + SW[1]) / 2, Z(SW[3])), None, 0)


def cover(m):
    top = shell("cover", upper, SEAM + 0.35, m["case"])
    geo.cut(top, [switch_hole()], m["case"])
    _low, high = geo.halve(switch_frame(m), "z", SEAM, 0.7)
    geo.bpy.data.objects.remove(_low)
    ledge = [geo.box("ledge", (1.2, 290, 5), (s * (W / 2 - 3.4), 172, SEAM - 3), m["case"], 0) for s in (-1, 1)]  # tongue inside the joint
    geo.cut(ledge[0], [geo.box("s", (9, 40, 30), (-W / 2 + 3, 36, SEAM - 20), None, 0)], m["case"])
    return [top, high, *ledge]


# --- base -------------------------------------------------------------------
RAIL = 218.5  # outer face of the rails


def ribbed_rail(m, s):
    """Rail; the fine upright ribs of its outer side and front are in the material's normal map."""
    y0, y1 = 36.5, 326.0

    def lp(z):
        k = z / LOW
        o, i = RAIL - 1.0 * (1 - k), RAIL - 10 + 0.6 * (1 - k)
        f = y0 + 1.5 * k
        pts = [(i, f), (o - 1.5, f), (o, f + 1.5), (o, y1), (i, y1)]
        return [geo.Vector((s * a, b, z)) for a, b in pts]

    ob = geo.loft("rail", [lp(0), lp(LOW + 0.6)], m["case"])
    geo.shade(ob, math.radians(15))
    paint(ob, m["ribs"], lambda f: f.normal.x * s > 0.5 or f.normal.y < -0.5)
    holes = [geo.prism("s", geo.rrect(2.4, 9, 1.2, 2, s * (RAIL - 5.4), y), "z", -1, 5, None) for y in (97, 146, 208, 257)]
    geo.cut(ob, holes, m["void"])
    out = [ob]
    for y in (54, 311):
        out.append(geo.prism("foot", geo.rrect(5.4, 19, 2.6, 3, s * (RAIL - 5.4), y), "z", -0.8, 1, m["rubber"]))
    return out


RIM_X, RIM_Y, RIM_Z = -117.4, 326.0, 41.0  # where the lower rim meets the lip of the base, and where it starts


def rim(c):
    """The raised rear rim goes on round the lower part of the grille: down with a rounded corner, along the desk and up again."""
    def lp(q, h, y):  # q takes off outside, h inside
        a, b, z = -RAIL + 0.6 + q, -121.9 - q, LOW + q
        p = [(RIM_X, z), *arc(b + 3.5, z - 3.5, 3.5, 90, 180, 4), *arc(b - 2, q + 2, 2, 0, -90, 3), *arc(a + 2, q + 2, 2, -90, -180, 3)]
        p += [*arc(a - 2.2, z - 2.2, 2.2, 0, 90, 3), *arc(-219.5, 39, 3.5 - q, 270, 180, 4), (-223.15 + q, RIM_Z)]
        i, j, w = -213.6 - h, -126.4 + h, LOW + 4.6 - h
        p += [(-218.4 - h, RIM_Z), (-217.6, w), *arc(i - 2, w - 2, 2, 90, 0, 3), *arc(i + 2, 6.2 - h, 2, 180, 270, 3), *arc(j - 2, 6.2 - h, 2, -90, 0, 3), *arc(j + 2, w - 2, 2, 180, 90, 3), (RIM_X, w)]
        return geo.xz(p, y)

    return geo.loft("rim", [lp(0, 0, RIM_Y), lp(0, 0, D - 1.4), lp(0.45, 0.2, D - 0.4), lp(1.4, 1.0, D)], c)


def slots_under():
    """Every opening in the floor: (x, y, width, depth) of its middle."""
    out = [(x, y, 42 if x != -76 else 43, 1.7) for x in (-76, -18.5, 39) for y in (38.4, 45.0, 51.7)]
    for i in range(35):
        y = 36.5 + i * 6.45
        if i in (3, 4) or 24 <= i <= 27:
            continue
        short = 13 <= i <= 15
        out.append((168.3 if short else 181.6, y, 19.5 if short else 46.2, 1.7))
    return out


def base(m, arts):
    c = m["case"]
    tray = shell("base", lower, SEAM - 0.35, c)
    geo.cut(tray, [switch_hole()], c)
    # joystick ports and expansion opening in the right wall
    x = W / 2 - 6
    holes = [geo.prism("s", dee_y(18.4, 10.4, y, Z(52.5)), "x", x, x + 12, None) for y in JOY]
    holes.append(geo.box("s", (14, 134.4, 18.2), (x + 6, (129.6 + 264) / 2, Z(69.1)), None, 0))
    geo.cut(tray, holes, c)
    wells = [geo.cylinder("s", 4.5, 30, 45, "z", None, q, 18) for q in ((-121, 47), (87, 47), (19, 174), (181, 277), (-120.4, 235))]
    slits = [geo.box("s", (w, d, 12), (a, b, 32), None, 0) for a, b, w, d in slots_under()]
    slits += [geo.box("s", (8.6, 5, 12), (a, 201.5, 32), None, 0) for a in (-49, 8, 171)]
    geo.cut(tray, wells + slits, c)
    geo.cut(tray, [geo.box("s", (RAIL - 121.9 - 5, 60, 12), (-(RAIL + 121.9) / 2, 303, 31), None, 0)], c)  # open to the power supply block
    geo.cut(tray, [geo.box("s", (RIM_X + 232, 10, RIM_Z - 30), ((RIM_X - 232) / 2, RIM_Y + 5, 30), None, 0)], c)
    out = [tray, rim(c)]
    _low, high = geo.halve(switch_frame(m), "z", SEAM, 0.7)
    geo.bpy.data.objects.remove(high)
    out.append(_low)
    for s in (-1, 1):
        out += ribbed_rail(m, s)
    cross = geo.box("cross", (RAIL - 8 + 188, 8.5, LOW + 0.4), ((188 - RAIL + 8) / 2, 191.5 + 4.25, 0), c, 0.4, 1)
    geo.cut(cross, [geo.prism("s", geo.rrect(9.5, 2.6, 1.3, 2, u, 195.7), "z", -1, 5, None) for u in (-163, -112, -31, 69, 119)], m["void"])
    pad = geo.prism("pad", geo.rrect(19, 4.6, 2.3, 3, 19, 195.7), "z", -0.7, 1, m["rubber"])
    stub = geo.box("stub", (RAIL - 8 - 184, 8.5, 9), ((RAIL - 8 + 184) / 2, 199.5, LOW - 8.6), c, 0.4, 1)
    out += [cross, pad, stub, *supply(m)]
    for a in (-121, 87):  # the two screws that hold the front
        out += head(m, a, 28)
    for q in ((-121, 47), (87, 47), (19, 174), (181, 277), (-120.4, 235)):
        out.append(geo.cylinder("fill_deep", 4.4, LOW + 7, LOW + 7.5, "z", m["void"], q, 14))
    out.append(plate(m, arts, "unit", 131.9, 40, (-138.5, 223.4, LOW - 0.15), (1, 0, 0), (0, -1, 0)))
    for x, a, b in ((-1, 19.5, SW[0]), (-1, SW[1], 329), (1, 19.5, 329)):
        out.append(geo.box("seam", (1.3, b - a, 0.66), (x * (W / 2 - 1.55), (a + b) / 2, SEAM - 0.33), m["joint"], 0))
    core = geo.box("fill_core", (419.6, 286, 54), (-4.2, 173, 45), m["void"], 0)
    geo.cut(core, [geo.box("s", (99, 100, 11.6), (X(374.2), 50, Z(25) - 6.4), None, 0)], m["void"])  # a disk goes in here
    out += [core, geo.box("fill_rail", (92, 60, 1.2), (X(374.2), 66, Z(25) - 5.8), m["fan"], 0)]
    mould = geo.loft("mould", [[geo.Vector((-21 + r * math.cos(t * math.tau / 24), 155 + r * math.sin(t * math.tau / 24), LOW - d)) for t in range(24)] for r, d in ((9.6, -0.1), (9.4, 0.3), (9.0, 0.3), (8.8, -0.1))], c, False, False)
    # low ribs on the floor inside, seen when the cover is off
    for x, y, w, d in ((-30, 62, 330, 1.6), (-10, 196, 400, 1.6), (60, 262, 240, 1.6), (-121, 126, 1.6, 138), (87, 126, 1.6, 138), (19, 229, 1.6, 66), (120, 229, 1.6, 66)):
        out.append(geo.box("rib", (w, d, 3.2), (x, y, LOW + 1.9), c, 0))
    for y, d in ((54, 15), (238.6, 9)):  # metal clips on the inner face of the left rail
        out.append(geo.box("clip", (1.6, d, 7.5), (-RAIL + 10.4, y, LOW - 7.6), m["steel"], 0.3, 1))
    return [*out, mould, *slot(m)]


def slot(m):
    """Connector for the memory cartridge, at the front edge of the main board, between two brackets."""
    cx, z0 = X((C0 + C1) / 2), LOW + WALL
    out = [geo.box("slot", (126, 9, 9.6), (cx, 24.5, Z(62.2)), m["socket"], 0.4, 1), geo.box("slotmouth", (122, 0.4, 2.6), (cx, 19.9, Z(58.6)), m["void"], 0)]
    out += [geo.box("strip", (122, 0.6, 1.1), (cx, 19.9, Z(d)), m["steel"], 0) for d in (54.6, 61.6)]
    for s in (-1, 1):
        out.append(geo.box("bracket", (9, 10, Z(50) - z0), (cx + s * 67.5, 24.4, z0), m["fan"], 0.5, 1))
        out.append(geo.cylinder("pivot", 1.9, *sorted((cx + s * 72, cx + s * 78)), "x", m["fan"], (22.5, Z(57)), 10))
    return out


def head(m, x, y):
    o = [geo.cylinder("scr", 2.9, LOW - 0.9, LOW + 1, "z", m["steel"], (x, y), 14, 0.5)]
    for w, d in ((3.4, 0.7), (0.7, 3.4)):
        o.append(geo.decal("cross", w, d, (x, y, LOW - 0.95), (1, 0, 0), (0, -1, 0), m["void"], (0, 0, 0, 0)))
    return o


JOY = (39.8, 79.4)


def dee_y(w, h, y, z, r=2.4):
    """D outline in the side plane as seen from the right: wide side up."""
    lean = h * math.tan(math.radians(10))
    return [(y + a * (1 - 2 * lean / w * (0.5 - b / h)), z + b) for a, b in geo.rrect(w, h, r, 3)]


def supply(m):
    """The part of the case that reaches down to the desk round the power supply, with the mains inlet."""
    c = m["case"]
    x0, x1, x2, y0, y1, y2 = -RAIL + 9.4, -73.7, -121.9, 243.5, 286.5, RIM_Y
    out = [(x0, y0), (x1, y0), (x1, y1), (x2, y1), (x2, y2), (x0, y2)]
    t = WALL
    inn = [(x0 + 1.0, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x2 - t, y1 - t), (x2 - t, y2 + 3), (x0 + 1.0, y2 + 3)]
    block = geo.prism("block", out, "z", 0, LOW + 0.6, c)
    geo.cut(block, [geo.prism("s", inn, "z", t, LOW + 9, None)], c)
    cx, cz = -99.0, 18.0
    geo.cut(block, [geo.box("s", (35.4, 12, 26), (cx, y1, cz - 13), None, 0)], c)
    lid = geo.box("blocklid", (x1 - x2 + 2, y1 - y0, 1.5), ((x1 + x2) / 2 - 1, (y0 + y1) / 2, LOW - 1.2), c, 0)
    f = geo.box("flange", (35.0, 4, 25.6), (cx, y1 - 3.2, cz - 12.8), m["black"], 0.6, 1)
    return [block, lid, *inlet(m, f, cx, y1 - 1.2, cz)]


def iec(w, h, c, x, z):
    p = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)]
    return [(x + a, z + b) for a, b in p]


def inlet(m, body, x, y, z):
    """IEC C14 in the flange `body`, whose outer face is y; the opening faces +y."""
    geo.cut(body, [geo.prism("s", iec(24.4, 16.6, 4.4, x, z), "y", y - 9, y + 5, None)], m["void"])
    well = geo.box("well", (27, 13, 19), (x, y - 9.4, z - 9.5), m["black"], 0)
    geo.cut(well, [geo.prism("s", iec(24.4, 16.6, 4.4, x, z), "y", y - 14.5, y + 5, None)], m["void"])
    blades = [geo.box("blade", (2.0, 11.0, 4.0), (x + a, y - 8.6, z + b - 2), m["steel"], 0.3, 1) for a, b in ((-7, -2), (7, -2), (0, 2.6))]
    return [body, well, *blades]


# --- front ------------------------------------------------------------------
GROOVE = (52.0, 54.2)


def groove(m, ob, u0, u1):
    geo.cut(ob, [geo.box("s", (u1 - u0, 3.0, GROOVE[1] - GROOVE[0]), (X((u0 + u1) / 2), 0, Z(GROOVE[1])), None, 0)], m["line"])


def front(m, arts):
    """The front moulding and the cover that clips into its middle: (moulding, cover)."""
    c = m["case"]
    lp = [geo.xz(whole(q), y) for q, y in geo.edge_arc(1.6, 3)]
    lp += [geo.xz(whole(0), LIP - 0.4), geo.xz(whole(0.4), LIP), geo.xz(whole(3.0), LIP), geo.xz(whole(3.0), 3.0)]
    tray = geo.loft("front", lp, c)
    body, mid = geo.part(tray, geo.box("s", (C1 - C0, 60, 200), (X((C0 + C1) / 2), 10, -20), None, 0))
    for u in (C0, C1):
        geo.cut(mid, [geo.box("s", (0.9, 60, 200), (X(u), 10, -20), None, 0)], c)
    groove(m, mid, 100, 320)
    geo.cut(mid, [geo.box("s", (2.2, 10, 12), (X(235.5 + i * 6.7), 9, LOW - 5), None, 0) for i in range(8)], c)
    groove(m, body, 6, 443)
    return [body, *behind(m), *drive(m, body), *badges(m, arts, body), *lamps(m), *seams(m)], [mid]


def behind(m):
    """What the clip-on cover hides: a sunk plate with vents and the opening of the memory slot."""
    c = m["case"]
    w, cx = C1 - C0, X((C0 + C1) / 2)

    def lp(q, y):
        return geo.xz(geo.rrect(w + 2 - 2 * q, H - LOW - 7 - 2 * q, 1, 2, cx, (H + LOW) / 2), y)

    ob = geo.loft("sunk", [lp(0, 7), lp(0, LIP), lp(2.2, LIP), lp(2.2, 9.4)], c)
    cuts = [geo.box("s", (45, 12, 2.6), (cx + s * 28.4, 8, Z(dz)), None, 0) for s in (-1, 1) for dz in (10.6, 17.6)]
    cuts.append(geo.box("s", (171, 12, 18), (cx, 8, Z(66.5)), None, 0))
    geo.cut(ob, cuts, m["void"])
    latch = [geo.box("latch", (12, 2.4, 3.2), (cx, 8.6, z), m["void"], 0) for z in (Z(6.7), Z(70))]
    return [ob, *latch, geo.box("fill_low", (54, 11.4, 0.3), (X(259), 9, LOW + 3.05), m["void"], 0), geo.box("fill_vent", (150, 1, 16), (cx, 17, Z(22)), m["void"], 0)]


def drive(m, body):
    """Disk opening: finger recess, slot right through, tapering window, eject button."""
    c = m["case"]
    z = [Z(q) for q in (8, 53.6)]
    cx, cz = X(374), (z[0] + z[1]) / 2
    block = geo.box("drive", (54, 16, 52), (cx, 10.4, z[1] - 3), c, 0)
    ears = geo.box("ears", (104, 9, 10), (X(374.2), 7.2, Z(30)), c, 0)
    parts = [block, ears]
    for ob in (body, block, ears):
        geo.cut(ob, [geo.prism("s", geo.rrect(46, z[0] - z[1], 1.6, 3, cx, cz), "y", -2, 7.6, None)], c)
    for ob in (block, ears):
        win = geo.loft("s", [geo.xz(geo.rrect(w, h, 0.6, 1, X(371.8), Z(d)), y) for w, h, d, y in ((25.5, 21.5, 27.2, 6), (25.5, 21.5, 27.2, 7.8), (24.5, 9, 25.6, 14), (24.5, 9, 25.6, 24))], None)
        geo.cut(ob, [win], c)
    for ob in (body, block, ears):
        geo.cut(ob, [geo.prism("s", geo.rrect(96.5, 5.6, 1.2, 2, X(374.2), Z(25)), "y", -2, 26, None)], m["dark"])
    flare = [geo.xz(geo.rrect(w, h, 1.6, 2, X(374.2), Z(25)), y) for w, h, y in ((100.1, 9.2, -0.4), (96.6, 5.7, 1.4), (96.6, 5.7, 1.6))]
    geo.cut(body, [geo.loft("s", flare, None)], c)
    geo.cut(body, [geo.box("s", (18.0, 9, 7.0), (X(413.8), 1, Z(42.8)), None, 0)], m["line"])
    parts.append(geo.box("eject", (17.2, 12, 6.0), (X(414), 3.0, Z(42.2)), c, 1.0, 2))
    geo.cut(block, [geo.box("s", (60, 4, 11.0), (cx, 18.7, Z(25) - 5.8), None, 0)], c)  # room for the shutter behind the window
    back = geo.box("fill_drive", (110, 14, 60), (X(374), LIP + 6.0, LOW + 6), m["void"], 0)
    geo.cut(back, [geo.box("s", (99, 30, 11.6), (X(374.2), LIP + 6, Z(25) - 6.4), None, 0)], m["void"])
    return [*parts, back, *shutter(m)]


SHUT = (17.4, 25.0 - 4.4)  # depth of the shutter's pin behind the front, and below the top


def shutter(m):
    """Black dust shutter in the disk opening, hung from its upper edge; thicker, with a rib, behind the window."""
    x, z = X(374.2), Z(SHUT[1])
    p = [geo.box("shutter", (96.0, 0.9, 7.6), (x, SHUT[0], z - 7.6), m["black"], 0), geo.box("shutter", (24.0, 0.9, 8.6), (X(371.8), SHUT[0] - 0.8, z - 9.0), m["black"], 0.3, 1),
         geo.box("shutter", (24.0, 0.8, 1.0), (X(371.8), SHUT[0] - 1.4, z - 5.4), m["dark"], 0.2, 1)]
    return [geo.join(p, "shutter")]


def controls(at, front):
    """Lamps, shutter and button of the disk opening in the placed front moulding."""
    x, y, z = at

    def has(n):
        return [o for o in front if o.name.split(".")[0] == n]

    lamp = {"on": "#ff3222"}
    return {
        "lamp_power": {"of": "system", "parts": has("lampp"), "at": (x + X(17), y + 0.6, z + Z(53.1)), **lamp},
        "lamp_fd0": {"of": "system", "parts": has("lampd"), "at": (x + X(432), y + 0.6, z + Z(53.1)), **lamp},
        "flap_fd0": {"of": "system", "parts": has("shutter"), "at": (x + X(374.2), y + SHUT[0], z + Z(SHUT[1])), "name": "Dust shutter of the disk drive", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
        "button_eject": {"of": "system", "parts": has("eject"), "at": (x + X(414), y - 3, z + Z(39.2)), "name": "Eject button", "press": (0, 3.5, 0)},
    }  # fmt: skip


def badges(m, arts, body):
    out = []
    for name, u0, u1, d0, d1 in (("tick", 5.6, 20.6, 9, 24), ("badge", 26, 60.5, 9, 24.5)):
        w, h, cx, cz = u1 - u0, d1 - d0, X((u0 + u1) / 2), Z((d0 + d1) / 2)
        geo.cut(body, [geo.prism("s", geo.rrect(w + 0.4, h + 0.4, 0.9, 3, cx, cz), "y", -1, 1.0, None)], m["line"])
        out.append(rounded(m, arts, name, w, h, 0.8, (cx, 0.5, cz), (1, 0, 0), (0, 0, 1)))
    r, _a = arts["commodore"]
    out.append(geo.decal("d_commodore", 71.5, 12.4, (X(5.0 + 35.75), -0.06, Z(63.9)), (1, 0, 0), (0, 0, 1), m["decal"], r))
    return out


def seams(m):
    """Dark strips set back in the joints of the front moulding, so that a joint reads as a dark line."""
    out = [geo.loft("seam", [geo.xz(whole(1.1), y) for y in (LIP - 0.1, LIP + 0.8)], m["joint"], False, False)]
    for u, s in ((C0, -1), (C1, 1)):
        x = X(u) - s * 0.22
        out += [geo.box("seam", (0.42, 0.8, H - LOW - 4), (x, 1.4, LOW + 2), m["joint"], 0)]
        out += [geo.box("seam", (0.42, LIP - 2, 0.8), (x, LIP / 2, z), m["joint"], 0) for z in (LOW + 0.9, H - 1.7)]
    return out


def lamps(m):
    h = GROOVE[1] - GROOVE[0]
    return [geo.box(n, (w, 1.2, h), (X(u), 1.2, Z(GROOVE[1])), m["lamp"], 0) for n, u, w in (("lampp", 17, 5.5), ("lampd", 432, 6))]


# --- the plain version ------------------------------------------------------


def far(mat):
    def lp(q, y):
        r = W / 2 - q
        p = [(r - 3, H - q), (3 - r, H - q), (-r, SEAM), (-r + 3, LOW + q), (r - 3, LOW + q), (r, SEAM)]
        return geo.xz(p, y)

    body = geo.loft("f", [lp(1.5, 0), lp(0, 2), lp(0, D - 1), lp(1, D)], mat)
    out = [body]
    for s in (-1, 1):
        out.append(geo.box("f", (10, 289.5, LOW + 1), (s * (RAIL - 5), 181.2, 0), mat, 0))
    out.append(geo.box("f", (RAIL + 186, 8.5, LOW + 1), ((186 - RAIL) / 2, 195.7, 0), mat, 0))
    out.append(geo.box("f", (97, 86.5, LOW + 1), (-170.5, 286.7, 0), mat, 0))
    out.append(geo.box("f", (49, 43, LOW + 1), (-97.7, 265, 0), mat, 0))
    return out


