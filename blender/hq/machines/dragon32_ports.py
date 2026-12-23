"""Dragon 32: sockets of the left side and the rear, the cartridge bay on the right, and the plugs. Each group is drawn on a
flat wall at y = 0 that looks along +y (z up, x as seen in plan) and then put on its own wall. Table: dragon32.sources.md."""

import math

import geo
from machines import dragon32_case as case

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LEAN = math.degrees(math.atan(0.0712))  # the rear wall leans out at the top
PIO = (144.6, 10.0, 44.0, 11.7)  # printer port: middle along the case, height, size
DINS, DIN_Z = (204.8, 225.0, 245.2), 17.2
TV_END = -1.0  # the aerial socket ends just inside the wall
SLOT = (223.6, 16.6, 61.2, 18.4)
RESET, TV = (272.9, 14.2), (299.3, 17.2)
POWER, POWER_HOLE = (-14.5, 13.7), (-14.6, 13.8, 33.4, 18.0)
SWITCH, MONITOR = (-45.4, 13.2), (-80.7, 14.8)


def left(obs):
    """x of the drawing is y of the case, outwards is -x."""
    for o in obs:
        geo.move(o, (-case.BELLY, 0, 0), (0, 0, 90))
    return obs


def rear(obs):
    for o in obs:
        geo.move(o, (0, 372.0, 0), (-LEAN, 0, 0))
    return obs


def ring(r, y, at, n=24):
    return geo.xz([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def collar(name, outer, inner, y0, y1, mat, n=24, at=(0, 0)):
    """Moulded rim round an opening. outer, inner: radii, or loops as lists of points."""
    a = [ring(outer, y, at, n) if isinstance(outer, (int, float)) else geo.xz(outer, y) for y in (y0, y1)]
    b = [ring(inner, y, at, n) if isinstance(inner, (int, float)) else geo.xz(inner, y) for y in (y1, y0)]
    return geo.loft(name, [*a, *b], mat, closed=True)


def cutters():
    a = [geo.prism("t", geo.rrect(PIO[2], PIO[3], 0.6, 2, PIO[0], PIO[1]), "y", -8, 6, None), geo.prism("t", geo.rrect(SLOT[2], SLOT[3], 9.19, 7, SLOT[0], SLOT[1]), "y", -8, 6, None),
         geo.cylinder("t", 5.6, -8, 6, "y", None, RESET, 28), geo.cylinder("t", 7.25, -8, 6, "y", None, TV, 32)]  # fmt: skip
    b = [geo.prism("t", geo.rrect(POWER_HOLE[2], POWER_HOLE[3], 1.4, 3, *POWER_HOLE[:2]), "y", -8, 6, None), geo.cylinder("t", 5.95, -8, 6, "y", None, SWITCH, 28),
         geo.cylinder("t", 9.6, -8, 6, "y", None, MONITOR, 36)]  # fmt: skip
    bay = geo.prism("t", [(157.6, 5.4), (266.6, 5.4), (266.6, 30.0), (157.6, 28.4)], "x", 120, 159, None)
    return [left(a), rear(b), [bay]]


def d_shape(w, h, r, x, z, seg=3):
    """The D of a D-connector, wide side up."""
    slope = h * 0.176
    p = [Vector((w / 2 - slope, -h / 2)), Vector((w / 2, h / 2)), Vector((-w / 2, h / 2)), Vector((-w / 2 + slope, -h / 2))]
    out = []
    for i, q in enumerate(p):
        a, b = (p[i - 1] - q).normalized(), (p[(i + 1) % 4] - q).normalized()
        half = math.acos(max(-1, min(1, a.dot(b)))) / 2
        s = q + a * r / math.tan(half)
        e = q + b * r / math.tan(half)
        c = q + (a + b).normalized() * (r / math.sin(half))
        a0, a1 = math.atan2(s.y - c.y, s.x - c.x), math.atan2(e.y - c.y, e.x - c.x)
        while a1 < a0:
            a1 += 2 * math.pi
        out += [(x + c.x + r * math.cos(a0 + (a1 - a0) * j / seg), z + c.y + r * math.sin(a0 + (a1 - a0) * j / seg)) for j in range(seg + 1)]
    return out


def din(m, at, y, holes, body=True, face="dinface", block="bay"):
    """Female DIN socket in a black block, its face at depth y; contacts at `holes` degrees from the point opposite the key."""
    x, z = at
    p = [geo.box("dinblock", (20.1, 13, 18.6), (x, y - 6.5 - 0.6, z - 9.3), m[block], 0, 1)] if body else []
    p.append(collar("shield", 7.7, 7.0, y - 0.8, y + 0.1, m[block], 22, at))
    p.append(geo.cylinder("gap", 6.95, y - 0.75, y - 0.5, "y", m["void"], at, 20))
    p.append(geo.cylinder("face", 6.2, y - 0.8, y + 0.0, "y", m[face], at, 20, 0.25))
    p.append(geo.box("key", (2.6, 0.8, 1.7), (x, y - 0.3, z + 5.0), m["void"], 0))
    for a in holes:
        r = math.radians(a)
        q = (x + 4.6 * math.sin(r), z - 4.6 * math.cos(r))
        slot = geo.xz([(0.9 * math.sin(t) * abs(math.sin(t)) ** 0.4, 1.75 * math.cos(t)) for t in (math.pi / 5 * i for i in range(10))], 0)
        slot = geo.loft("way", [slot, [v + Vector((0, 0.15, 0)) for v in slot]], m["void"])
        p.append(geo.move(slot, (q[0], y - 0.08, q[1]), (0, -a if abs(a) != 90 else -a / 3, 0)))
    return p


FIVE, WIDE = (-90, -45, 0, 45, 90), (-120, -60, 0, 60, 120)  # tape and monitor; joysticks


def left_side(m):
    p = []
    # printer port: 2 x 10 pins in a blue shroud with ejectors, as in every opened machine
    x, z, w, h = PIO
    f = [geo.rrect(w + 2 * t, h + 2 * t, 1.6 if t else 0.6, 3, x, z) for t in (2.2, 0)]
    p.append(collar("rim", f[0], f[1], -2, 0.9, m["case"]))
    blue = m["headerblue"]
    shroud = geo.box("header", (43.6, 8.6, 11.4), (x, -9.4, z - 5.7), blue, 0.3, 1)
    geo.cut(shroud, [geo.box("t", (40.4, 11, 8.8), (x, -7.6, z - 4.4), None, 0)], blue)
    geo.cut(shroud, [geo.box("t", (5.2, 7.4, 4), (x, -7.6, z + 3.6), None, 0)], blue)  # slot for the key of the plug
    for s in (-1, 1):  # latches in the long wall, and the ejector ears at both ends
        geo.cut(shroud, [geo.box("t", (4.0, 3.0, 4), (x + s * 9.6, -5.4, z + 3.6), None, 0)], blue)
        ear = [(s * 21.4, -13.6), (s * 23.0, -13.6), (s * 23.0, -7.4), (s * 21.0, -3.0), (s * 18.2, -3.0), (s * 18.2, -4.7), (s * 21.4, -5.4)]
        p.append(geo.prism("header", [(x + a, b) for a, b in ear[::s]], "z", z - 4.0, z + 5.6, blue))
    p.append(shroud)
    p += [geo.box("pin", (0.64, 5, 0.64), (x + (i - 4.5) * 2.54, -9.6, z - 0.32 + s * 1.27), m["dull"], 0) for i in range(10) for s in (-1, 1)]
    # joysticks and cassette recorder behind one long opening
    x, z, w, h = SLOT
    f = [geo.rrect(w + 2 * t, h + 2 * t, h / 2 + t - 0.01, 7, x, z) for t in (2.4, 0)]
    p.append(collar("rim", f[0], f[1], -2, 0.9, m["case"]))
    for i, q in enumerate(DINS):
        p += din(m, (q, DIN_Z), -3.4, FIVE if i == 1 else WIDE)
        if i != 1:
            p.append(geo.box("ledge", (14.5, 1.0, 1.7), (q + (1.6 if i else -1.6), -3.2, z - h / 2 + 0.7), m["white"], 0))
    # reset button
    p.append(collar("rim", 7.0, 5.6, -2, 0.8, m["case"], 28, RESET))
    p.append(geo.cylinder("button", 4.25, -9, 7.5, "y", m["black"], RESET, 24, 0.6))
    p.append(geo.cylinder("plunger", 5.55, -9.4, -9, "y", m["void"], RESET, 20))
    # television: phono socket on the modulator's tin box
    x, z = TV
    p.append(collar("rim", 8.7, 7.25, -2, 0.8, m["case"], 32, TV))
    p.append(geo.box("modulator", (36, 1.2, 24), (x + 4, -9.6, z - 12), m["tvnickel"], 0))
    a, b = TV_END, -9.0
    p.append(geo.loft("sleeve", [ring(5.6, b, TV, 20), ring(5.6, b + 1.2, TV, 20), ring(4.15, b + 1.2, TV, 20), ring(4.15, a - 0.4, TV, 20), ring(3.8, a, TV, 20), ring(3.2, a, TV, 20),
                                 ring(3.2, b, TV, 20)], m["tvnickel"], closed=True))  # fmt: skip
    p.append(geo.cylinder("insul", 3.25, b, a - 0.7, "y", m["grey"], TV, 18))
    p.append(geo.cylinder("bore", 1.6, b + 1, a - 0.64, "y", m["void"], TV, 12))
    p.append(geo.box("fill_shade", (236, 0.4, 25), (232, -14.4, 3.2), m["void"], 0))
    return left(p)


def rear_side(m):
    p = []
    x, z, w, h = POWER_HOLE
    f = [geo.rrect(w + 2 * t, h + 2 * t, 2.6 if t else 1.4, 4, x, z) for t in (1.6, 0)]
    p.append(collar("rim", f[0], f[1], -5, 0.8, m["case"]))
    floor = geo.box("recess", (w + 1, 1.6, h + 1), (x, -5.8, z - h / 2 - 0.5), m["case"], 0)
    px, pz = POWER
    geo.cut(floor, [geo.box("t", (18.8, 6, 12.2), (px, -5.8, pz - 5.9), None, 0)], m["case"])
    p.append(floor)
    # DE-9 with pins: five above four
    p.append(geo.box("flange", (31, 1, 12.6), (px, -8.4, pz - 6.3), m["zinc"], 0))
    p.append(collar("dshell", d_shape(16.9, 8.4, 2.4, px, pz), d_shape(16.1, 7.6, 2.0, px, pz), -8.2, -1.8, m["zinc"]))
    p.append(geo.loft("flare", [geo.xz(d_shape(18.7, 10.3, 3.0, px, pz), -7.9), geo.xz(d_shape(17.3, 8.8, 2.6, px, pz), -7.3), geo.xz(d_shape(16.8, 8.3, 2.4, px, pz), -6.2)], m["zinc"], False, False))
    p.append(geo.loft("insul", [geo.xz(d_shape(16.0, 7.5, 2.0, px, pz), y) for y in (-8.2, -6.6)], m["white"]))
    for n, dz in ((5, 1.42), (4, -1.42)):
        p += [geo.cylinder("pin", 0.5, -7, -2.4, "y", m["gold"], (px + (i - (n - 1) / 2) * 2.77, pz + dz), 7, 0.2) for i in range(n)]
    # power button
    p.append(collar("rim", 7.3, 5.95, -2, 0.8, m["case"], 28, SWITCH))
    p.append(geo.cylinder("button", 4.35, -9, 7.4, "y", m["black"], (SWITCH[0], SWITCH[1] - 0.2), 24, 0.6))
    p.append(geo.cylinder("plunger", 5.9, -9.4, -9, "y", m["void"], SWITCH, 20))
    # monitor
    p.append(collar("rim", 11.7, 9.6, -6, 0.9, m["case"], 36, MONITOR))
    p += din(m, MONITOR, -6.4, FIVE, face="dinlight", block="grey")
    p.append(geo.box("dinback", (21, 0.4, 21), (MONITOR[0], -7.4, MONITOR[1] - 10.5), m["void"], 0))
    p.append(geo.box("fill_shade", (112, 0.4, 25), (-42, -14.4, 3.2), m["void"], 0))
    return rear(p)


def cartridge(m):
    """The mouth that stands out from the right side, the black guide behind it and its 40-way edge socket."""
    p = []
    outer = lambda i: [(151.0 + i, 31.6), (154.9 + i * 0.6, 2.8 + i), (269.8 - i * 0.6, 2.8 + i), (273.6 - i, 31.6)]  # noqa: E731
    mouth = geo.loft("mouth", [geo.yz(outer(0), 138.0), geo.yz(outer(0), 158.6), geo.yz(outer(0.9), 159.5)], m["case"])
    geo.cut(mouth, [geo.prism("t", [(157.6, 5.4), (266.6, 5.4), (266.6, 40), (157.6, 40)], "x", 130, 170, None)], m["case"])
    p.append(mouth)
    # guide: a black tray open to the right
    y0, y1, z0, z1, x0, x1 = 156.6, 267.6, 4.4, 33.4, 92.0, 137.0
    tray = geo.box("guide", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["bay"], 0)
    geo.cut(tray, [geo.box("t", (x1 - x0, y1 - y0 - 3, z1 - z0 - 3), ((x0 + x1) / 2 + 1.5, (y0 + y1) / 2, z0 + 1.5), None, 0)], m["bay"])
    p.append(tray)
    cy, cz = 209.5, 12.6
    body = geo.box("edgesocket", (12.5, 59, 11), (104, cy, cz - 5.5), m["dinface"], 0.4, 1)
    geo.cut(body, [geo.box("t", (10, 52.4, 2.6), (107, cy, cz - 1.3), None, 0)], m["void"])
    p.append(body)
    p += [geo.box("ear", (6, 9, 6.4), (102, cy + s * 32.5, cz - 3.2), m["dinface"], 0.4, 1) for s in (-1, 1)]
    p += [geo.cylinder("screw", 1.7, 104.6, 105.9, "x", m["nickel"], (cy + s * 33.5, cz), 10, 0.3) for s in (-1, 1)]
    for i in range(20):
        y = cy + (i - 9.5) * 2.54
        for s in (-1, 1):
            p.append(geo.box("way", (0.12, 1.9, 1.7), (110.3, y, cz + s * 3.1 - 0.85), m["void"], 0))
            p.append(geo.box("contact", (0.12, 1.8, 0.42), (110.36, y, cz + s * 2.3 - 0.21), m["gold"], 0))
    return p


# --- plugs, facing +y from the face they push against --------------------------------------


def cone(mat, stations, n=18, name="tail"):
    return geo.loft(name, [ring(r, y, (0, 0), n) for r, y in stations], mat)


DIN_END, PHONO_END, HOOD_LEAD = 53.0, 40.0, (-9.4, 21.4)


def din_plug(m):
    p = [geo.loft("sleeve", [ring(q, y, (0, 0), 20) for q, y in ((6.6, 12.0), (6.6, -4.2), (6.1, -4.2), (6.1, 0))], m["tvnickel"], False, False)]
    p.append(cone(m["lead"], [(7.4, 9.6), (7.9, 10.2), (8.1, 25.5), (8.4, 26), (8.4, 32), (7.4, 33), (5.6, 34.6), (4.4, 36.6), (4.2, 38), (4.7, 39), (3.4, DIN_END), (2.2, DIN_END)], 22))
    p += [cone(m["lead"], [(8.45, 27 + i * 1.5), (8.75, 27.4 + i * 1.5), (8.45, 27.8 + i * 1.5)], 22, "rib") for i in range(3)]
    p.append(geo.box("latch", (4.4, 4.4, 1.6), (0, 16, 7.4), m["void"], 0.4, 1))
    return p


def phono_plug(m):
    """Grey moulded plug with a metal cup, widening towards the lead as in the photo of the leads."""
    p = [geo.loft("cup", [ring(r, y, (0, 0), 18) for r, y in ((4.3, -0.4), (4.3, 4.5), (4.8, 4.8), (4.8, 10), (3, 10))], m["tvnickel"], False, False)]
    p.append(cone(m["leadgrey"], [(5.4, 8.8), (5.9, 9.3), (6.2, 17), (8.2, 27), (8.9, 32), (8.6, 33.4), (4.4, 34.2), (3.4, PHONO_END), (2.4, PHONO_END)], 20))
    return p


def coax_plug(m):
    """Bare metal aerial plug on the grey lead."""
    return [geo.cylinder("nose", 4.45, -5.5, 4, "y", m["tvnickel"], (0, 0), 18), cone(m["tvnickel"], [(5.6, 1.6), (6.4, 2.2), (6.4, 17), (5.8, 18.4), (3.4, 20.2), (3.0, 26), (2.2, 26)], 20)]


COAX_END = 26.0


def d_plug(m):
    """Grey hood of the supply's lead: a square body, the lead leaves through a boss at one end."""
    px, pz = 0, 0
    p = [collar("dskin", d_shape(18.2, 9.6, 2.7, px, pz), d_shape(17.3, 8.7, 2.3, px, pz), -1.6, 6, m["nickel"])]
    p.append(geo.box("hood", (31, 17, 12.4), (0, 13.6, -6.2), m["hood"], 0.9, 2))
    p.append(geo.box("boss", (13.5, 11, 13.4), (-8.6, 18.6, -6.7), m["hood"], 1.0, 2))
    p.append(geo.box("tab", (8, 7, 8), (8.2, 23.4, -4), m["hood"], 0.7, 2))
    p += [geo.cylinder("crease", 0.45, -12.5, 12.5, "x", m["hood"], (10.4, s * 6.15), 8) for s in (-1, 1)]
    return p
