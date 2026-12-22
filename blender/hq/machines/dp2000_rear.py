"""Rear of the Deskpro 2000: panel, power supply face, card slots, port plate.

`u` runs from the left edge as seen from behind, `v` up from the lower edge of the case; x = W/2 - u, z = FEET + v.
Every connector looks to +Y. Sources: dp2000.sources.md.
"""

import math

import commodore as cbm
import geo
import ports
from geo import Vector

from machines import dp2000_unit as unit

FACE = unit.D - 1.4  # outer side of the panel; the cover's flange lies on it
DEEP = 13.0  # depth of the recess with slots and ports
FLOOR = FACE - DEEP
PORT = FLOOR - 1.6  # face of the port plate
RIGHT, UP = (-1, 0, 0), (0, 0, 1)


def X(u):
    return unit.W / 2 - u


def Z(v):
    return unit.FEET + v


def area(u0, u1, v0, v1, r=0.01, seg=4):
    return geo.rrect(u1 - u0, v1 - v0, r, seg, X((u0 + u1) / 2), Z((v0 + v1) / 2))


def recess(g=0.0):
    """Outline of the big recess, with the tongue of the panel that comes down at its upper right; g grows it."""
    p = [(202 - g, 8 - g), (440 + g, 8 - g), (440 + g, 42 + g), (415 + g, 42 + g), (415 + g, 112 + g), (202 - g, 112 + g)]
    return ports.rounded([(X(u), Z(v)) for u, v in p], 5.5 + g, 4)


def octagon():
    a, b, c, d, k = X(21), X(112), Z(4), Z(94.5), 22
    return [(a, c + k), (a, d - k), (a - k, d), (b + k, d), (b, d - k), (b, c + k), (b + k, c), (a - k, c)]


def dimple_screw(m, arts, u, v, r=3.1):
    """Torx screw in a pressed dimple."""
    x, z = X(u), Z(v)
    dim = ports.turned("dimple", [(ports.circle(9.6, 18), FACE + 0.04), (ports.circle(8.6, 18), FACE - 0.25), (ports.circle(5.4, 18), FACE - 2.2)], m["galv"], x, z, False, True)
    geo.shade(dim, math.radians(70))
    return [dim, *ports.screw(m, {**arts, "cross": arts["torx"]}, x, z, FACE - 2.2, r, 2.2)]


def fan(m, arts):
    """Supply fan behind its octagonal hole, with the wire guard."""
    cx, cz = X(66.5), Z(49.2)
    out = [geo.box("fill_fan", (100, 1.0, 92), (cx, FACE - 27, cz - 44), m["void"], 0)]
    round_ = [(43.2 * math.cos(math.radians(10 * i - 85)), 43.2 * math.sin(math.radians(10 * i - 85))) for i in range(36)]
    ring = ports.turned("fanring", [(geo.rrect(96, 90, 14, 8), FACE - 3), (round_, FACE - 3), (round_, FACE - 26)], m["black"], cx, cz)
    wall = max(ring.data.polygons, key=lambda f: -f.center.y)  # the bore must face inwards
    if wall.normal.x * (cx - wall.center.x) + wall.normal.z * (cz - wall.center.z) < 0:
        ring.data.flip_normals()
    out.append(ring)
    for i in range(7):  # blades, twisted
        a = 2 * math.pi * i / 7
        pts = []
        for r, w, tw in ((17, 0.42, 5.5), (42, 0.30, 4.0)):
            pts.append([Vector((cx + r * math.cos(a + s * w), FACE - 13 + s * tw, cz + r * math.sin(a + s * w))) for s in (-1, 1)])
        (p, q), (e, f) = pts
        d = Vector((0, 1.2, 0))
        out.append(geo.loft("blade", [[p, q, f, e], [p + d, q + d, f + d, e + d]], m["black"]))
    out.append(geo.cylinder("hub", 18.5, FACE - 22, FACE - 7, "y", m["black"], (cx, cz), 30, 1.0))
    out.append(cbm.rounded(m, arts, "fan", 34, 34, 16.9, (cx, FACE - 6.95, cz), RIGHT, UP))
    y = FACE + 0.6
    for r in (11.5, 19, 26.5, 34, 41.5):
        n = round(18 + r)
        lps = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            lps.append([Vector((cx + (r + 0.8 * math.cos(q)) * c, y + 0.8 * math.sin(q), cz + (r + 0.8 * math.cos(q)) * s)) for q in (2 * math.pi * j / 4 for j in range(4))])
        w = geo.loft("wire", lps, m["steel"], False, False, True)
        geo.shade(w, math.radians(80))
        out.append(w)
    for sx in (-1, 1):
        for sz in (-1, 1):
            def p(r, d=0.0, sx=sx, sz=sz):
                return (cx + sx * r * 0.7071, y + 1.5 + d, cz + sz * r * 0.7071)
            out.append(geo.tube("spoke", [p(1.2), p(20), p(46), p(48.5, -1.4), p(49, -5)], 0.95, m["steel"], 5, 2))
    return out


def inlet(m):
    """IEC C14 in an upright black frame, earth pin above."""
    x, z = X(140.5), Z(74)
    body = geo.prism("iecframe", geo.rrect(31, 24, 2.4, 3, x, z), "y", FACE - 1, FACE + 1.6, m["black"], 0.6, 2)
    well = geo.prism("iecwell", geo.rrect(28.5, 21.5, 1, 1, x, z), "y", FACE - 17, FACE + 0.2, m["black"])
    shape = ports.at(ports.iec_outline(24.4, 16.8, 5.0, down=False), x, z)
    geo.cut(body, [geo.prism("s", shape, "y", FACE - 5, FACE + 9, None)], m["black"])
    geo.cut(well, [geo.prism("s", shape, "y", FACE - 15.6, FACE + 9, None)], m["black"])
    pins = [geo.box("pin", (2.0, 13, 4.0), (x + dx, FACE - 9.6, z + dz - 2.0), m["steel"], 0.4, 1) for dx, dz in ((-7, -2.0), (7, -2.0), (0, 2.4))]
    return [body, well, *pins]


def supply(m, arts):
    out = [*fan(m, arts), *inlet(m)]
    for u, v in ((15, 92), (169, 93), (169, 31)):
        out += dimple_screw(m, arts, u, v)
    x, z = X(140.5), Z(49.2)  # voltage selector: red slide, set for 115 V
    out.append(geo.prism("selwell", geo.rrect(20, 9.4, 4.6, 5, x, z), "y", FACE - 6, FACE - 5, m["void"]))
    out.append(geo.box("selector", (14.5, 4, 6.6), (x, FACE - 3.6, z - 3.3), m["red"], 0.6, 1))
    out.append(geo.box("selnotch", (1.4, 1.0, 5.2), (x + 0.6, FACE - 1.7, z - 2.6), m["void"], 0))
    y = FACE + 0.08
    for name, h, u, v in (("v115", 4.8, 122.5, 48.6), ("v230", 4.8, 147, 57.4), ("tilde", 8, 141, 95)):
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, h * asp, h, (X(u), y, Z(v)), RIGHT, UP, m["decal"], rect))
    out.append(cbm.rounded(m, arts, "psu", 43, 25.5, 1.4, (X(134.5), y, Z(16.7)), RIGHT, UP))
    out.append(cbm.plate(m, arts, "barcode", 55, 7, (X(64.5), y, Z(102.5)), RIGHT, UP))
    return out


def lance(m, u, v, w=8.0, y=FLOOR):
    """A small bridge pressed out of the sheet, dark at its ends."""
    prof = [(-w / 2, 0), (-w / 2 + 1.6, 0.8), (w / 2 - 1.6, 0.8), (w / 2, 0)]
    pts = [[Vector((X(u) - a, y + d, Z(v) + s * 0.7)) for a, d in prof] for s in (-1, 1)]
    ob = geo.loft("lance", pts, m["galv"], True, True)
    return [ob, geo.box("lanceslit", (w - 2, 0.3, 0.5), (X(u), y + 0.2, Z(v) - 1.15), m["void"], 0)]


def slots(m, arts):
    """The recess: walls, floor with its openings, the deeper pan at the left, blanks."""
    g = m["galv"]
    walls = geo.loft("recess", [geo.xz(recess(1.5), FACE + 0.02), geo.xz(recess(0.5), FACE - 0.35), geo.xz(recess(0), FACE - 1.5), geo.xz(recess(0), FLOOR)], g, False, False)
    geo.shade(walls, math.radians(50))
    floor = geo.prism("recessfloor", recess(0.4), "y", FLOOR - 1.0, FLOOR, g)
    out = [walls, floor]
    pan = area(203, 302, 57, 113, [6, 0.3, 0.3, 9], 5)
    geo.cut(floor, [geo.prism("s", pan, "y", FLOOR - 9, FLOOR + 9, None)], g)
    right = ((101.5, 111.2), (82, 94), (61, 72.5))
    for v0, v1 in right:
        geo.cut(floor, [geo.prism("s", area(315.5, 413, v0, v1, 0.4, 1), "y", FLOOR - 9, FLOOR + 9, None)], g)
    geo.cut(floor, [geo.prism("s", area(219.4, 430.4, 17.6, 47.6, 0.6, 1), "y", FLOOR - 9, FLOOR + 9, None)], g)
    pb = FLOOR - 4.0
    rim = [geo.xz(area(203 - q, 302 + q, 57 - q, 113 + q, [6 + q, 0.4, 0.4, 9 + q], 5), y) for q, y in ((1.2, FLOOR + 0.02), (0, FLOOR - 1.2), (0, pb))]
    pw = geo.loft("slotpan", rim, g, False, False)
    geo.shade(pw, math.radians(50))
    base = geo.prism("slotpanfloor", area(202.8, 302.2, 56.8, 113, 0.5, 1), "y", pb - 1.0, pb, g)
    left = ((93, 104.4), (71.5, 82.6))
    for v0, v1 in left:  # each opening has a notch in its lower edge for the bracket's foot
        geo.cut(base, [geo.prism("s", area(209.5, 296, v0, v1, 0.4, 1), "y", pb - 9, pb + 9, None)], g)
        geo.cut(base, [geo.prism("s", area(277, 283, v0 - 4.4, v0 + 1, 0.4, 1), "y", pb - 9, pb + 9, None)], g)
    out += [pw, base]
    for v0, v1 in left:
        out.append(geo.box("blank", (90, 0.9, v1 - v0 + 9), (X(252), pb - 4.6, Z(v0 - 6)), g, 0))
        out.append(geo.box("blankfoot", (6, 0.8, 1.6), (X(280), pb + 0.3, Z(v0 - 4.4)), m["steel"], 0.3, 1))
    for v0, v1 in right:
        out.append(geo.box("blank", (101, 0.9, v1 - v0 + 3), (X(364), FLOOR - 3.6, Z(v0 - 1.5)), g, 0))
        out.append(geo.box("slitdark", (97, 0.3, 0.5), (X(364.2), FLOOR - 2.9, Z(v0)), m["void"], 0))
    for v in (62, 83, 102):  # tabs between the two sides
        out.append(geo.box("tongue", (6.4, 3.2, 9.6), (X(298.6), pb + 1.6, Z(v)), g, 1.2, 2))
    for u, v in ((411.5, 96), (411.5, 75)):
        out.append(geo.cylinder("cardscrew", 2.1, FLOOR - 0.5, FLOOR + 6.5, "y", m["steel"], (X(u), Z(v)), 10))
    for u, v in ((229, 89.4), (287.5, 108), (287.5, 86.8), (229, 68)):
        out += lance(m, u, v, y=pb)
    for v in (97.7, 77, 56):
        out += lance(m, 388, v)
    out.append(geo.box("fill_slots", (232, 1.0, 100), (X(321), FLOOR - 14, Z(12)), m["void"], 0))
    return out


def usb(m, arts, u, v):
    x, z = X(u), Z(v)
    w, h = 12.6, 5.2
    rim = [geo.xz(geo.rrect(w + 2 * g, h + 2 * g, 0.5, 1, x, z), PORT + d) for g, d in ((0.5, -1), (0.5, 1.7), (0, 1.7), (0, -1.4))]
    face = ports.plate("usbface", geo.rrect(w, h, 0.2, 1), x, z, PORT + 0.3, m["plate"], arts["usb"][0], (w, h))
    hole = geo.box("usbgap", (15.4, 0.3, 7.6), (x, PORT + 0.05, z - 3.8), m["void"], 0)
    return [geo.loft("usbshell", rim, m["steel"], False, False), face, hole]


def jackscrew(m, x, z, y):
    """Six-sided post with a round, threaded end."""
    hexa = ports.turned("jack", [(ports.circle(2.75, 6), y - 0.3), (ports.circle(2.75, 6), y + 3.6)], m["steel"], x, z, False, True)
    c = lambda r: ports.circle(r, 14)  # noqa: E731
    end = ports.turned("jackend", [(c(2.3), y + 3.5), (c(2.3), y + 5.6), (c(1.45), y + 5.6), (c(1.45), y + 3.7)], m["steel"], x, z)
    hole = geo.face("jackhole", [(x + a, y + 3.75, z + b) for a, b in c(1.5)], (0, 1, 0), m["void"])
    return [hexa, end, hole]


def io(m, arts):
    """Port plate behind its long opening: label strip above, connectors below."""
    out = [geo.box("portplate", (214, 1.0, 34), (X(325), PORT - 0.5, Z(15.5)), m["tin"], 0)]
    out.append(cbm.plate(m, arts, "ports", 210, 12.8, (X(324.6), PORT + 0.06, Z(40.9)), RIGHT, UP))
    y = PORT
    for u, v, gap in ((238.5, 24.6, 24.99), (281.2, 24.6, 47.04), (413.5, 24.4, 24.99)):
        out += jackscrew(m, X(u) - gap / 2, Z(v), y) + jackscrew(m, X(u) + gap / 2, Z(v), y)
    out += ports.dsub(m, arts, 9, X(238.5), Z(24.6), y, None, True, False)
    out += ports.dsub(m, arts, 25, X(281.2), Z(24.6), y, "db25", False, False)
    out += ports.dsub(m, arts, 15, X(413.5), Z(24.4), y, "vga", False, False, 1, (15.4, 7.5, 24.99))
    for u, name in ((315.5, "kbd"), (333, "mouse")):
        x, z = X(u), Z(25)
        ring = [(ports.circle(5.6, 24), y - 0.5), (ports.circle(5.6, 24), y + 0.7), (ports.circle(5.3, 24), y + 1.0), (ports.circle(4.75, 24), y + 1.0), (ports.circle(4.75, 24), y)]
        out.append(ports.turned("mdring", ring, m["steel"], x, z))
        out.append(ports.plate("mdface", ports.circle(4.8, 20), x, z, y + 0.2, m["plate"], arts["minidin"][0], (9.6, 9.6)))
        rect, asp = arts["plugmark"]
        out.append(geo.decal("d_plugmark", 2.5 * asp, 2.5, (X(u - 6.75), y + 0.08, z + 0.2), RIGHT, UP, m["decal"], rect))
    out += usb(m, arts, 351, 31.2) + usb(m, arts, 351, 22)
    return out


def panel(m, arts):
    """The galvanised rear sheet with every opening cut, and all that is fixed to it."""
    x = unit.W / 2 - 1.7
    r = geo.rrect(2 * x, unit.CASE - 2.4, 1.6, 2, 0, Z(unit.CASE / 2 - 0.6))
    ob = geo.prism("rearpanel", r, "y", FACE - 1.0, FACE, m["galv"])
    holes = [geo.prism("s", octagon(), "y", FACE - 9, FACE + 9, None),
             geo.prism("s", recess(1.0), "y", FACE - 9, FACE + 9, None),
             geo.prism("s", geo.rrect(29, 22, 1, 1, X(140.5), Z(74)), "y", FACE - 9, FACE + 9, None),
             geo.prism("s", geo.rrect(19, 8.5, 4.2, 5, X(140.5), Z(49.2)), "y", FACE - 9, FACE + 9, None)]  # fmt: skip
    for u, v, q in ((17, 18.5, 4), (192.5, 101, 1.9), (192.5, 58, 1.9), (427.5, 106, 2.0), (427.5, 57.5, 2.0)):
        holes.append(geo.cylinder("s", q, FACE - 9, FACE + 9, "y", None, (X(u), Z(v)), 18))
    holes += [geo.prism("s", area(426.3, 428.7, 76, 86.5, 0.3, 1), "y", FACE - 9, FACE + 9, None),
              geo.prism("s", area(435.2, 436.8, 44.5, 50.5, 0.3, 1), "y", FACE - 9, FACE + 9, None)]  # fmt: skip
    for h in holes:
        geo.cut(ob, [h], m["galv"])
    for u, v in ((15, 92), (169, 93), (169, 31)):  # the dimples are made separately
        geo.cut(ob, [geo.cylinder("s", 9.4, FACE - 9, FACE + 9, "y", None, (X(u), Z(v)), 22)], m["galv"])
    back = [geo.box("fill_holes", (17, 1.0, 66), (X(428.6), FACE - 6, Z(45)), m["void"], 0), geo.box("fill_holes", (8, 1.0, 60), (X(192.5), FACE - 6, Z(50)), m["void"], 0),
            geo.box("bossback", (12, 1.0, 12), (X(17), FACE - 3.2, Z(12.5)), m["galv"], 0)]  # fmt: skip
    under = [geo.cylinder("ledgehole", 1.9, Z(7.9), Z(8.1), "z", m["void"], (X(u), FACE - 6), 12) for u in (234, 296, 340.5, 403)]
    return [ob, *back, *under, *supply(m, arts), *slots(m, arts), *io(m, arts)]


def thumbscrews(m):
    """Two knurled screws that hold the cover."""
    out, y = [], unit.D
    n = 76
    for u in (7.2, unit.W - 7.2):
        x, z = X(u), Z(45)

        def star(r, k=0.0):
            return [((r - k * (i % 2)) * math.cos(2 * math.pi * i / n), (r - k * (i % 2)) * math.sin(2 * math.pi * i / n)) for i in range(n)]

        head = ports.turned("knurl", [(star(5.9), y + 1.8), (star(6.5, 0.4), y + 2.3), (star(6.5, 0.4), y + 9.4), (star(5.8), y + 10)], m["steel"], x, z, False, True)
        geo.shade(head, math.radians(24))
        out.append(geo.cylinder("knurlneck", 4.2, y - 0.2, y + 2.0, "y", m["steel"], (x, z), 14))
        geo.cut(head, [geo.box("s", (20, 3, 1.3), (x, y + 10, z - 0.65), None, 0)], m["steel"])
        out.append(head)
    return out
