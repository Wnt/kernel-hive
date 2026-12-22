"""Back of the VT100: access door with its port slot, the ports behind it, fuse, switch, inlet, plates.

Seen from behind, +x is on the left of the picture. The wall above the seam starts at y = 360;
below the seam it draws in by TILT degrees, and what sits there is built on y = 0 and laid on by `low`.
"""

import math

import geo
from machines.vt100_case import REAR, SEAM
from parts import mark

TILT = math.degrees(math.atan(0.063))
IN = -5.5  # the door lies this much inside the plane y = 361
LEFT = (-1, 0, 0)  # reading direction seen from behind
FUSE, SWITCH = -125.3, -170.0
IX, IZ = -167.3, 42.5  # middle of the mains inlet
PLATE = 349.8  # face of the black supply panel
BRACKET = 344.0  # face of the port bracket
PX = 186.0  # line of the round ports
KBD = (PX, 62.7)


def low(ob):
    return geo.move(ob, (0, REAR, 0), (-TILT, 0, 0), (0, 0, SEAM))


def rod(name, r, y0, y1, x, z, mat, n=16, bev=0.0):
    return geo.cylinder(name, r, y0, y1, "y", mat, (x, z), n, bev)


def cup(name, rings, x, z, mat, n=20):
    """Turned part: (radius, y) rings, both ends capped."""
    c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    return geo.loft(name, [[geo.Vector((x + r * a, y, z + r * b)) for a, b in c] for r, y in rings], mat)


def holes_top():
    return [rod("s", 10.7, 340, 380, FUSE, SEAM, None, 28), geo.prism("s", geo.rrect(6.8, 11.8, 2.4, 4, SWITCH, SEAM), "y", 340, 380, None)]


def holes_bottom():
    recess = geo.prism("s", geo.rrect(97.9, 28.8, 4, 4, -150.8, 85.1), "y", -0.9, 9, None)
    window = geo.prism("s", geo.rrect(87, 33.2, 1.5, 3, -150.7, 43.7), "y", -20, 9, None)
    return [*holes_top(), low(recess), low(window)]


# --- access door --------------------------------------------------------------------


def door(m, arts):
    """The moulded lid over the option boards, 25 mm deep, with the stepped slot for the ports."""
    c = m["case"]
    x, z, w, h = 148.0, 165.4, 106.0, 266.7

    def lp(d, y, r=8.0):
        return geo.xz(geo.rrect(w - 2 * d, h - 2 * d, r - d, 4, x, z), y)

    ob = geo.loft("door", [lp(2.5, 358.5), lp(2.5, 337), lp(0, 337), lp(0, 359.4), lp(0.5, 360.6), lp(1.6, 361)], c)
    arc = [(185.6 + 7.6 * math.cos(math.radians(a)), 63.1 + 7.6 * math.sin(math.radians(a))) for a in range(0, -181, -20)]
    slot = [(193.2, 168), (191.7, 169.5), (173.2, 169.5), (171.7, 168), (171.7, 112.1), (173.2, 110.6), (178, 110.6), *reversed(arc)]
    geo.cut(ob, [geo.prism("s", slot, "y", 350, 370, None)], c)
    spots = ((195.2, 285.5), (102.3, 285.5), (195.2, 45.2), (101.4, 45.4))
    geo.cut(ob, [rod("s", 5.0 if x0 > 190 else 6.0, 359.6, 370, x0, z0, None, 18) for x0, z0 in spots], c)
    parts = [ob]
    for x0, z0 in spots:
        parts.append(rod("doorscrew", 4.3, 350, 361.2, x0, z0, m["steel"], 16, 0.5))
        parts.append(mark(m, arts, "slot", 7.6, (x0, 361.3, z0), LEFT, (0.35, 0, 1)))
    for name, x0, wide, z0 in (("comm", 164.8, 12.5, 140.4), ("vin", 171.3, 15.5, 99.8), ("vout", 171.3, 18.5, 82.6),
                               ("kbd", 171.3, 17.8, 65.6), ("opt", 171.1, 24, 45.2)):  # fmt: skip
        parts.append(mark(m, arts, name, 3.39, (x0 - wide / 2, 361.08, z0), LEFT))
    parts.append(mark(m, arts, "arrow", 3.2, (157.9, 361.08, 40), LEFT))
    return [geo.move(p, (0, IN, 0)) for p in parts]


# --- ports ------------------------------------------------------------------------


def dsub25(m, x, z, y):
    """25-way male D connector standing upright: 13 pins on the outer side, 12 on the inner."""

    def dee(w, h, yy, r=2.0):
        t = h / 2 * math.tan(math.radians(10))
        q = [(-w / 2 - t, h / 2), (-w / 2 + t, -h / 2), (w / 2 - t, -h / 2), (w / 2 + t, h / 2)]
        out = []
        for i, p in enumerate(q):  # small corner cuts stand in for the radii
            p, a, b = geo.Vector(p), geo.Vector(q[i - 1]), geo.Vector(q[(i + 1) % 4])
            u, v = (a - p).normalized(), (b - p).normalized()
            out += [p + u * r, p + (u + v) * r * 0.3, p + v * r]
        return [geo.Vector((x + p.y, yy, z + p.x)) for p in out]  # long axis upright, wide side to +x

    k, s = m["rubber"], m["steel"]
    parts = [geo.prism("dflange", geo.rrect(13, 53, 2.2, 3, x, z), "y", y, y + 2.2, k)]
    parts.append(geo.loft("dshell", [dee(41, 11, y + 2), dee(41, 11, y + 7.6), dee(40, 10, y + 8), dee(38.2, 8.3, y + 8),
                                     dee(38, 8.1, y + 7.4), dee(38, 8.1, y + 2.4)], k))  # fmt: skip
    for n, dx in ((13, 1.42), (12, -1.42)):
        for i in range(n):
            parts.append(rod("dpin", 0.52, y + 2, y + 7.2, x + dx, z + (i - (n - 1) / 2) * 2.77, m["gold"], 6))
    for q in (-23.52, 23.52):
        parts.append(rod("jackpost", 2.9, y + 2, y + 7.6, x, z + q, s, 6, 0.3))
        parts.append(rod("jackhole", 1.35, y + 7, y + 7.66, x, z + q, m["dark"], 8))
    return parts


def bnc(m, x, z, y):
    s = m["steel"]
    barrel = [(4.85, y + 2), (4.85, y + 15.2), (4.55, y + 15.6), (4.15, y + 15.6), (4.05, y + 15), (4.05, y + 6)]
    core = [(2.35, y + 6), (2.35, y + 13.2), (1.0, y + 13.6), (0.85, y + 13), (0.85, y + 7)]
    parts = [rod("bncflange", 7.2, y, y + 1.6, x, z, s, 30, 0.4), cup("bnc", barrel, x, z, s, 30),
             rod("bncfoot", 5.7, y + 2, y + 4.4, x, z, s, 20, 0.3), cup("bncinside", core, x, z, m["case"], 16),
             rod("bncpin", 0.8, y + 7, y + 10.5, x, z, m["gold"], 6)]  # fmt: skip
    parts += [geo.cylinder("bnclug", 0.95, *sorted((x + q * 4.5, x + q * 5.7)), "x", s, (y + 11, z), 8) for q in (-1, 1)]
    return parts


def ports(m):
    """Sheet bracket behind the door slot; stays with the machine when the door comes off."""
    y = BRACKET
    parts = [geo.box("portplate", (30.5, 1.0, 129), (182.7, y - 0.5, 48), m["dark"], 0), *dsub25(m, 182.4, 139.4, y)]
    parts += bnc(m, PX, 100.7, y) + bnc(m, PX, 80.6, y)
    geo.cut(parts[0], [rod("s", 3.7, y - 6, y + 6, *KBD, None, 20)], m["dark"])
    tubed = [(4.6, y - 1), (4.6, y - 11), (3.4, y - 11), (3.4, y - 1)]
    c = [(math.cos(math.pi * i / 9), math.sin(math.pi * i / 9)) for i in range(18)]
    rings = [[geo.Vector((KBD[0] + r * a, yy, KBD[1] + r * b)) for a, b in c] for r, yy in tubed]
    parts.append(geo.loft("jack", rings, m["dark"], closed=True))
    return parts


# --- mains panel --------------------------------------------------------------------


def inlet(m):
    """C14 inlet on its angled flange: hollow shroud, earth blade below the two others."""
    k, y = m["matt"], PLATE
    wing = [(-24.2, -2.6), (-22.8, -5), (-15, -11.8), (15, -11.8), (22.8, -5), (24.2, -2.6)]
    ring = [(IX + a, IZ + b) for a, b in [*wing, *[(-a, -b) for a, b in wing]]]
    flange = geo.prism("iecflange", ring, "y", y, y + 1.8, k, 0.5, 2)

    def mouth(w, h, c, yy):
        q = [(-w / 2, h / 2), (-w / 2, -h / 2 + c), (-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2)]
        return [geo.Vector((IX + a, yy, IZ + b)) for a, b in q]

    geo.cut(flange, [geo.loft("s", [mouth(26, 18.4, 5, y - 5), mouth(26, 18.4, 5, y + 5)], None)], k)
    shroud = geo.loft("iec", [mouth(28, 20.4, 5.4, y - 14), mouth(28, 20.4, 5.4, y + 3.2), mouth(27.2, 19.6, 5.2, y + 3.7),
                              mouth(24.8, 17.2, 4.6, y + 3.7), mouth(24.4, 16.8, 4.5, y + 3.2), mouth(24.4, 16.8, 4.5, y - 13)], k)  # fmt: skip
    parts = [flange, shroud]
    for dx, dz in ((-7, 2), (7, 2), (0, -2)):
        size = (2.0, 15 if dz < 0 else 13, 4.0)
        parts.append(geo.box("blade", size, (IX + dx, y - 6.5 + (dz < 0), IZ + dz - 2), m["steel"], 0.4, 1))
    for q in (-20, 20):
        rings = [(3.0, y + 1.6), (2.8, y + 2.4), (1.2, y + 2.4), (1.1, y + 1.4)]
        parts.append(cup("rivet", rings, IX + q, IZ, m["steel"], 14))
    return parts


def supply(m, arts):
    """Black panel of the power supply: seen through the window, the fuse hole and the switch hole."""
    y, k, s = PLATE, m["rubber"], m["steel"]
    plate = geo.box("supplypanel", (91, 1.0, 104), (-150.5, y - 0.5, 24), m["dark"], 0)
    geo.cut(plate, [geo.box("s", (28.2, 8, 20.6), (IX, y, IZ - 10.3), None, 0)], m["dark"])
    parts = [plate, *inlet(m), mark(m, arts, "caution", 13.2, (-126.3, y + 0.1, 51.6), LEFT)]
    for x in (-113.6, -139.2):
        parts.append(rod("panscrew", 2.7, y, y + 1.5, x, 40.4, s, 14, 0.6))
        parts.append(mark(m, arts, "cross", 5.4, (x, y + 1.56, 40.4), LEFT))
    parts.append(geo.box("voltswitch", (10.6, 1.4, 5.4), (-126.4, y + 0.6, 37.7), k, 0.3, 1))
    parts.append(mark(m, arts, "volts", 4.9, (-126.4, y + 1.36, 40.4), LEFT))
    n = 60  # knurled fuse cap
    a = [2 * math.pi * i / n for i in range(n)]
    pts = [(FUSE + (9.0 + 0.5 * (i % 2)) * math.cos(t), SEAM + (9.0 + 0.5 * (i % 2)) * math.sin(t)) for i, t in enumerate(a)]
    parts.append(geo.prism("fusecap", pts, "y", y + 1, 366.5, m["matt"]))
    parts.append(cup("fuseface", [(8.9, 366.4), (8.7, 367.2), (8.1, 367.6)], FUSE, SEAM, k, 30))
    parts.append(mark(m, arts, "fuse", 16, (FUSE, 367.66, SEAM), LEFT))
    nut = [(6.4, y), (6.4, y + 2.2), (5.2, y + 2.8), (4.0, y + 2.8), (3.6, y + 6), (3.0, y + 6.2)]
    parts.append(cup("togglenut", nut, SWITCH, SEAM, s, 24))
    # the lever, thrown up to 1
    bat = cup("toggle", [(2.0, 0), (2.3, 4), (3.4, 13), (3.9, 16.5), (3.6, 19), (2.4, 20.6), (0.8, 21.2)], 0, 0, k, 14)
    parts.append(geo.move(bat, (SWITCH, y + 5, SEAM), (13, 0, 0)))
    return parts


def prints(m, arts):
    """Raised words, plates and stickers: (on the lower cover, on the upper cover)."""
    below = [mark(m, arts, n, h, (x, y, z), LEFT) for n, h, x, y, z in (
        ("warning", 6.33, -150.8, -0.82, 93.8), ("rating", 16.5, -150.8, -0.8, 80.6),
        ("ul", 11.8, 14, 0.08, 88.8), ("csa", 13.2, -39.5, 0.08, 88.8), ("zero", 6.9, SWITCH, 0.08, 106))]  # fmt: skip
    return [low(p) for p in below], [mark(m, arts, "one", 6.9, (SWITCH, REAR - 0.1, 126.1), LEFT)]
