"""Spectravideo SVI-728: openings and connectors of the two sides and the rear, the plugs, the power supply,
the aerial switch box and the leads. Case frame as in svi728_case.py; every place and source: svi728.sources.md."""

import math

import geo
from commodore import din, rca
from machines import svi728_case as case
from machines import tv_fidelity14 as tv
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LEFT = (-1, 0, 0)
SINK = 1.3  # the panels in the sides lie this much deeper
TV, AUDIO, VIDEO, GND = (87.6, 18.5), (66.2, 29.0), (66.2, 15.1), (43.4, 15.4)
PRN, CAS = (-112.7, 18.2), (-157.4, 20.2)
JOY = ((129.3, 15.5), (163.9, 15.5))  # 1 and 2: y, z
POWER, SWITCH = (160.6, 17.0), (129.7, 15.4)
PLUG_Y = 209.0  # face the phono plug pushes against


def side(z):
    """Half width of the lower body at height z."""
    return 192.7 + 0.078 * z


def back(z):
    return 209.6 + 0.049 * z


def dee(w, w2, h, r, y=0.0, z=0.0):
    """D-shaped outline, wide side up; (y, z) its middle."""
    p = [(-w2 / 2, -h / 2), (w2 / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    out = []
    for i, c in enumerate(p):
        a, b, v = Vector(p[i - 1]), Vector(p[(i + 1) % 4]), Vector(c)
        a, b = v + (a - v).normalized() * r, v + (b - v).normalized() * r
        for k in range(4):
            t = k / 3
            q = a * (1 - t) ** 2 + v * 2 * t * (1 - t) + b * t * t
            out.append((y + q.x, z + q.y))
    return out


def rect(w, h, r, y, z, seg=3):
    return geo.rrect(w, h, r, seg, y, z)


def circle(r, y, at=(0, 0), n=20):
    return geo.xz([(at[0] + r * math.cos(math.tau * i / n), at[1] + r * math.sin(math.tau * i / n)) for i in range(n)], y)


def on_side(s, pts, depth):
    """Points (y, z) on the side face s = -1 or 1, `depth` mm under it."""
    return [Vector((s * (side(z) - depth), y, z)) for y, z in pts]


def openings():
    """For case.lower: lots of (cutters, material)."""
    out = []
    right = ([(105.0, 5.0), (189.4, 4.8), (188.6, 29.6), (138.0, 29.4), (105.0, 26.6)], [(106.8, 6.8), (187.2, 6.6), (186.6, 27.9), (138.2, 27.7), (106.8, 25.0)])
    for s in (1, -1):
        outer, inner = right
        out.append(([geo.loft("t", [on_side(s, inner, SINK), on_side(s, outer, -0.02), on_side(s, outer, -4)], None)], "case"))
    out.append(([geo.prism("t", rect(25.0, 15.8, 0.8, *POWER), "x", 180, 200, None), geo.prism("t", rect(22.8, 6.4, 0.5, *SWITCH), "x", 180, 200, None)], "case"))
    out.append(([geo.prism("t", dee(20.4, 17.2, 11.6, 1.6, *q), "x", -200, -180, None) for q in JOY], "case"))
    # rear: the lower edge under the three open connectors lies 2 mm deeper
    a, b = (34.6, -60.6), (-91.2, -134.4)
    notch = [geo.box("t", (x0 - x1, 6, 8), ((x0 + x1) / 2, 211.2, -3.5), None, 0) for x0, x1 in ((36.6, -60.6), b, (-149.6, -166.0))]
    out.append((notch, "case"))
    out.append(([geo.box("t", (a[0] - a[1], 14, 14.9), (-13.0, 207, 3.7), None, 0), geo.box("t", (b[0] - b[1], 14, 20.7), (-112.8, 207, 4.4), None, 0)], "case"))
    out.append(([geo.prism("t", [(-149.4, 3.9), (-166.0, 3.9), *[(CAS[0] - 8.35 * math.cos(math.pi * i / 14), CAS[1] + 8.1 * math.sin(math.pi * i / 14)) for i in range(15)]], "y", 200, 216, None)], "case"))
    out.append(([geo.cylinder("t", 6.6, 200, 216, "y", None, TV, 26), geo.cylinder("t", 4.2, 200, 216, "y", None, GND, 20),
                 geo.prism("t", geo.rrect(14.2, 27.0, 7.09, 8, 66.0, 21.6), "y", 200, 216, None)], "case"))  # fmt: skip
    return out


def pins(m, name, spots, r, y0, y1, mat="gold", n=6):
    """Straight pins along y that end in points."""
    return [geo.loft(name, [circle(r, y0, q, n), circle(r, y1 - 0.4, q, n), circle(r * 0.5, y1, q, n)], m[mat], False) for q in spots]


def joystick(m, y, z):
    """Nine-pin plug of an MSX joystick port, in the left side."""
    x = -(side(z) - SINK) + 0.5
    lp = lambda w, w2, h, r, d: geo.yz(dee(w, w2, h, r, y, z), x + d)  # noqa: E731
    p = [geo.loft("de9", [lp(20.4, 17.2, 11.6, 1.6, 2.4), lp(20.2, 17.0, 11.4, 1.6, 0), lp(18.0, 14.8, 9.2, 1.2, 0), lp(18.0, 14.8, 9.2, 1.2, 6.2)], m["soft"], False, True)]
    for i in range(9):
        q = (y + (i - 2) * 2.77, z + 1.42) if i < 5 else (y + (i - 6.5) * 2.77, z - 1.42)
        ring = lambda r, d, q=q: geo.yz([(q[0] + r * math.cos(math.tau * k / 6), q[1] + r * math.sin(math.tau * k / 6)) for k in range(6)], x + d)  # noqa: E731
        p.append(geo.loft("pin", [ring(0.5, 6.2), ring(0.5, 1.6), ring(0.25, 1.1)], m["nickel"], False))
    return p


def sides(m, arts):
    p = joystick(m, *JOY[0]) + joystick(m, *JOY[1])
    x = side(16) - SINK
    y, z = POWER
    lp = lambda i, d, r=0.8: geo.yz(rect(25.0 - 2 * i, 15.8 - 2 * i, r, y, z), x - d)  # noqa: E731
    p.append(geo.loft("inlet", [lp(0.05, 2.6), lp(0.2, 0.4), lp(1.7, 0.4, 0.4), lp(1.7, 11.0, 0.4)], m["soft"], False, True))
    for py, pz in ((152.6, 20.7), (155.9, 17.0), (161.6, 17.0), (164.9, 20.7)):
        p.append(geo.cylinder("pin", 0.75, x - 11, x - 3.4, "x", m["nickel"], (py, pz), 8))
    y, z = SWITCH
    p.append(geo.box("fill_switch", (1.0, 24, 7.6), (x - 5.2, y, z - 3.8), m["void"], 0))
    # sliding lever: a low bar with a pointed grip near ON
    grip = [(y - 7.6, x - 3.0), (y - 4.4, x + 0.6), (y - 3.4, x + 1.3), (y - 1.6, x + 1.3), (y + 2.6, x + 0.2), (y + 10.8, x - 0.6), (y + 10.8, x - 4.6), (y - 7.6, x - 4.6)]
    p.append(geo.loft("lever", [[Vector((b, a, q)) for a, b in grip] for q in (z - 2.7, z + 2.5)], m["black"]))
    geo.bevel(p[-1], 0.3, 1)
    p.append(geo.cylinder("dot", 0.55, x + 1.2, x + 1.42, "x", m["white"], (y - 2.6, z - 0.1), 10))
    lean = Vector((0.078, 0, 1)).normalized()
    for n, y, z in (("ON", 122.2, 20.6), ("OFF", 137.0, 20.6), ("POWER", 160.6, 26.6)):
        p.append(mark(m, arts, n, arts["h"][n], (side(z) - SINK + 0.06, y, z), (0, 1, 0), lean))
    lean = Vector((-0.078, 0, 1)).normalized()
    for n, y in (("J2", 164.4), ("JOYSTICK", 147.4), ("J1", 129.6)):
        p.append(mark(m, arts, n, arts["h"][n], (-(side(23.2) - SINK + 0.06), y, 23.2), (0, -1, 0), lean))
    return p


def expansion(m):
    """Fifty-pin header with its two latches, and the earth springs of the screen under it."""
    z, y = 15.8, 207.2
    lp = lambda w, h, yy, r=0.4: geo.xz(geo.rrect(w, h, r, 1, -14.2, z), yy)  # noqa: E731
    p = [geo.loft("header", [lp(68.6, 9.0, 200), lp(68.6, 9.0, y), lp(65.6, 6.4, y), lp(65.6, 6.4, y - 6.5)], m["void"], False, True)]
    p += pins(m, "way", [(16.1 - 2.54 * i, z + s * 1.27) for i in range(25) for s in (-1, 1)], 0.28, y - 6.4, y - 3.6, "tin", 4)
    for s, x in ((1, 28.2), (-1, -55.4)):
        p.append(geo.box("cheek", (8.4, 7, 9.4), (x - s * 3.0, y - 4.6, z - 4.7), m["soft"], 0.4, 1))
        p.append(geo.box("latch", (8.0, 6.0, 4.0), (x + s * 3.8, 209.4, z - 3.9), m["black"], 0.4, 1))
        p += [geo.box("grip", (0.7, 0.6, 3.6), (x + s * (1.6 + 1.3 * i), 212.5, z - 3.7), m["soft"], 0) for i in range(4)]
    p.append(geo.box("tin", (94.4, 0.5, 5.7), (-13.0, 206.4, 3.6), m["tinplate"], 0))
    p.append(geo.box("shroud", (94.4, 0.5, 2.1), (-13.0, 206.4, 9.3), m["void"], 0))
    for i in range(6):
        x = 6.7 - 8.5 * i
        q = [(206.4, 8.8), (213.6, 8.4), (214.2, 7.8), (214.2, 4.6), (213.7, 4.6), (213.7, 7.6), (213.3, 7.9), (206.4, 8.3)]
        p.append(geo.prism("spring", q, "x", x - 3.6, x + 3.6, m["nickel"]))
    p.append(geo.box("spring", (52, 5, 0.5), (-14.6, 208.4, 8.45), m["nickel"], 0))
    return p


def printer(m):
    """Fourteen-way ribbon connector with two wire bails."""
    (x, z), y = PRN, 206.6
    lp = lambda w, w2, h, r, yy: geo.xz([(x + a, b) for a, b in dee(w, w2, h, r, 0, z)], yy)  # noqa: E731
    p = [geo.box("flange", (42, 0.8, 11.6), (x, y - 0.4, z - 5.8), m["tinplate"], 0)]
    p.append(geo.loft("skirt", [lp(28.4, 25.4, 13.6, 3.0, y), lp(27.4, 24.4, 12.8, 3.0, y + 1.2), lp(24.6, 21.6, 11.8, 2.6, y + 1.6), lp(24.6, 21.6, 11.8, 2.6, y + 5.4), lp(23.7, 20.7, 10.9, 2.3, y + 5.4),
                                lp(23.7, 20.7, 10.9, 2.3, y + 3)], m["nickel"], False, False))  # fmt: skip
    body = geo.loft("body", [lp(23.7, 20.7, 10.9, 2.3, y), lp(23.7, 20.7, 10.9, 2.3, y + 4.9)], m["black"], False)
    geo.cut(body, [geo.box("t", (18.6, 8, 4.9), (x, y + 4.6, z - 2.45), None, 0)], m["void"])
    p.append(body)
    for i in range(7):
        cx = x + (i - 3) * 2.16
        for s in (-1, 1):
            p.append(geo.box("way", (1.1, 4.4, 0.3), (cx, y + 2.7, z + s * 2.3 - 0.15), m["gold"], 0))
            p.append(geo.decal("slot", 0.7, 0.7, (cx, y + 4.93, z + s * 3.6), LEFT, (0, 0, 1), m["void"], (0, 0, 0, 0)))
    for s in (-1, 1):
        cx = x + s * 17.2
        p += screw(m, cx, z + 0.4, y, 2.3)
        for q in (-1, 1):
            p.append(geo.box("lug", (2.6, 3.0, 0.7), (cx - s * 1.4, y + 1.5, z + q * 4.9 - 0.35), m["steel"], 0.15, 1))
        shoulder, tip = (23.0, 25.8) if s > 0 else (22.2, 23.8)
        wire = [(17.0, 5.0, 1.6), (20.4, 4.4, 3.6), (shoulder, 6.4, 7.0), (tip, -1.2, 9.4), (shoulder, -8.0, 7.0), (20.4, -4.0, 3.6), (17.0, -4.6, 1.6)]
        path = [(x + s * a, y + d, z + b) for a, b, d in wire]
        # corners of the wire stay sharp: two points close to each of the three outer ones
        fine = []
        for i, c in enumerate(path):
            if i in (2, 3, 4):
                v = Vector(c)
                fine += [v + (Vector(path[i - 1]) - v) * 0.14, v + (Vector(path[i + 1]) - v) * 0.14]
            else:
                fine.append(c)
        p.append(geo.tube("bail", fine, 0.5, m["nickel"], 6, 2))
    p.append(geo.box("tin", (43.4, 0.5, 5.6), (-112.8, 205.6, 4.2), m["tinplate"], 0))
    return p


def screw(m, x, z, y, r):
    p = [geo.cylinder("scr", r, y - 0.4, y + 1.3, "y", m["nickel"], (x, z), 14, 0.5)]
    return p + [geo.decal("cross", w, h, (x, y + 1.33, z), LEFT, (0, 0, 1), m["void"], (0, 0, 0, 0)) for w, h in ((r * 1.3, 0.6), (0.6, r * 1.3))]


def rear(m, arts):
    p = expansion(m) + printer(m)
    bright = {**m, "steel": m["tinplate"]}
    p += rca(bright, *TV, PLUG_Y - 5.0, 1, "olive", 4.5)
    p += rca(bright, *AUDIO, PLUG_Y - 5.0, 1, "black", 4.5) + rca(bright, *VIDEO, PLUG_Y - 5.0, 1, "black", 4.5)
    p.append(geo.box("tin", (17, 0.6, 29.5), (66.0, 203.2, 5.8), m["shield"], 0))
    p.append(geo.box("tin", (16, 0.6, 16), (TV[0], 203.2, 10), m["shield"], 0))
    p.append(geo.box("tin", (11, 0.6, 12), (GND[0], 205.6, 9.4), m["shield"], 0))
    p.append(geo.cylinder("hole", 2.0, 206.0, 206.3, "y", m["void"], (GND[0] + 0.6, GND[1] + 1.1), 16))
    x, z = CAS
    p.append(geo.cylinder("dinback", 9.6, 201.6, 202.4, "y", m["black"], CAS, 24))
    p += din({**m, "socket": m["dinface"]}, (x, 206.4, z), "y", 8, 7.9, 24)
    p.append(geo.box("tin", (17.4, 0.5, 10.6), (-157.6, 204.6, 3.6), m["tinplate"], 0))
    p.append(geo.box("fill_rear", (270, 0.5, 29.5), (-36, 200.4, 4.4), m["void"], 0))
    up = Vector((0, 0.049, 1)).normalized()
    for n, x, z in (("TV", 87.9, 27.9), ("AUDIO", 52.9, 33.2), ("VIDEO", 53.0, 8.8), ("GND", 43.4, 22.0)):
        p.append(mark(m, arts, n, arts["h"][n], (x, back(z) + 0.07, z), LEFT, up))
    return p


# --- plugs, facing +y from the face they push against ------------------------------------------

PHONO_END, POWER_END = 33.0, 45.0


def cone(mat, stations, n=14, squash=1.0):
    return geo.loft("tail", [[Vector((v.x, v.y, v.z * squash)) for v in circle(r, y, (0, 0), n)] for r, y in stations], mat)


def phono_plug(m):
    p = [geo.loft("cup", [circle(4.25, -3.0), circle(4.25, 1.2), circle(4.7, 1.3), circle(4.7, 3.4), circle(3, 3.4)], m["nickel"], False, False)]
    p.append(cone(m["lead"], [(5.2, 2.6), (5.6, 3.1), (5.6, 13.6), (5.0, 14.4), (4.2, 15.0), (2.4, PHONO_END)]))
    p += [rib(m, 4.5 - i * 0.35, 17.0 + i * 3.0, 18.7 + i * 3.0, (0, 0)) for i in range(4)]
    return p


def aerial_plug(m):
    """Coaxial plug with ribbed grip: 9.5 mm nose, oval black body."""
    p = [geo.cylinder("nose", 4.45, -5.5, 6.0, "y", m["nickel"], (0, 0), 16)]
    p.append(cone(m["lead"], [(6.3, 3.4), (6.7, 4.0), (6.7, 9.0), (7.4, 10.4), (7.4, 21.0), (6.2, 23.4), (3.2, 24.0), (2.6, tv.PLUG_END)]))
    p += [geo.box("rib", (0.6, 9.4, 15.2), (-3.0 + i * 1.2, 15.7, -7.6), m["black"], 0.2, 1) for i in range(6)]
    return p + [rib(m, 4.0, 25.4 + i * 2.7, 27.0 + i * 2.7, (0, 0)) for i in range(3)]


def power_plug(m):
    """Moulded plug pushed home: a hint of its nose shows, then the block with cross ribs, the shoulders and a square neck."""
    lp = lambda w, h, y, r=1.0: geo.xz(geo.rrect(w, h, r, 2, 0, 0), y)  # noqa: E731
    k = m["lead"]
    p = [geo.loft("block", [lp(21.0, 11.0, -3), lp(21.0, 11.0, 0.9), lp(23.2, 13.6, 1.0, 1.4), lp(24.0, 14.4, 1.5, 1.6), lp(24.0, 14.4, 18.0, 1.6), lp(22.4, 13.6, 21.0, 2.0), lp(10.0, 9.2, 29.5, 1.0),
                            lp(8.0, 7.4, 29.6), lp(8.0, 7.4, 41.0)], k)]  # fmt: skip
    p += [geo.box("rib", (17.0, 1.0, 15.4), (0, y, -7.7), k, 0.3, 1) for y in (5.0, 7.4, 13.0, 15.2, 17.4)]
    p += [geo.loft("neck", [lp(w, w * 0.92, y), lp(w, w * 0.92, y + 2.0)], k) for w, y in ((9.8, 31.0), (9.6, 34.0), (9.4, 37.0), (9.2, 40.0))]
    return p


def shift(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


# --- power supply and switch box ---------------------------------------------------------------

PW, PD, PH = 73.0, 84.0, 65.0
LOW, MAINS = (0.0, -PD / 2, 21.0), (0.0, PD / 2, 21.0)
LABEL = (50.5, 51.0, 7.5)  # width, length, y of its middle


def supply(m, arts):
    """Black block with its type label on top; the low-voltage lead leaves in front, the mains lead behind, just under the joint."""
    def lp(i, z, r=2.4):
        return geo.xy(geo.rrect(PW - 2 * i, PD - 2 * i, max(r - i * 0.4, 0.5), 4), z)

    p = [geo.loft("psu", [lp(0.9, 1.8), lp(0.3, 2.2), lp(0, 3.0), lp(0, 28.0), lp(0.5, 28.1), lp(0.5, 28.5), lp(0, 28.6), lp(0.5, PH - 2), lp(0.9, PH - 0.8), lp(1.9, PH)], m["blackcase"])]
    for x in (-28.5, 28.5):
        for y in (-33, 33):
            p.append(geo.cylinder("pad", 4.6, 0, 2.2, "z", m["rubber"], (x, y), 12))
    (x, y, z), (mx, my, mz) = LOW, MAINS
    p.append(geo.cylinder("flange", 7.0, y - 2.2, y + 0.2, "y", m["lead"], (x, z), 18))
    p += [rib(m, 5.0 - i * 0.2, y - 5.0 - i * 3.6, y - 2.6 - i * 3.6, (x, z)) for i in range(5)]
    p.append(geo.cylinder("relief", 3.4, y - 20, y, "y", m["lead"], (x, z), 10))
    p += [geo.box("rib", (7.5 - i * 0.3, 2.2, 5.6 - i * 0.3), (mx, my + 1.2 + i * 3.2, mz - 2.8 + i * 0.15), m["lead"], 0.4, 1) for i in range(4)]
    w, d, mid = LABEL
    p.append(geo.decal("p_supply", w, d, (0, mid, PH + 0.06), (1, 0, 0), (0, 1, 0), m["plate"], arts["supply"][0]))
    return p


BW, BD, BH = 76.0, 31.0, 19.0


def switchbox(m, arts):
    """Aerial switch: folded tin box, printed top; GAME on the right (+x), TO TV behind, ANTENNA on the left."""
    lid = geo.box("lid", (BW, BD, BH - 2.4), (0, 0, 2.4), m["tinbox"], 0.5, 2)
    geo.cut(lid, [geo.prism("t", geo.rrect(28.4, 5.0, 0.8, 2, -1.4, 0.7), "z", BH - 3.2, BH + 2, None)], m["void"])
    p = [lid, geo.box("pan", (BW - 1.2, BD + 0.8, 2.8), (0, 0, 0), m["tinbox"], 0.3, 1)]
    # the print is a sheet with the slot left out: four pieces round it
    (u0, v0, u1, v1), w, h = arts["switchbox"][0], 74.0, 29.0
    sx0, sx1, sy0, sy1 = -15.6, 12.8, -1.8, 3.2
    for a, b, c, d in ((-w / 2, w / 2, -h / 2, sy0), (-w / 2, w / 2, sy1, h / 2), (-w / 2, sx0, sy0, sy1), (sx1, w / 2, sy0, sy1)):
        r = (u0 + (u1 - u0) * (a / w + 0.5), v0 + (v1 - v0) * (c / h + 0.5), u0 + (u1 - u0) * (b / w + 0.5), v0 + (v1 - v0) * (d / h + 0.5))
        p.append(geo.decal("p_box", b - a, d - c, ((a + b) / 2, (c + d) / 2, BH + 0.05), (1, 0, 0), (0, 1, 0), m["plate"], r))
    p.append(geo.box("slide", (10, 4.8, 0.6), (-10.5, 0.7, BH - 2.6), m["nickel"], 0))
    p.append(geo.cylinder("knob", 1.45, BH - 3, BH + 4.6, "z", m["black"], (7.4, 0.7), 14, 0.4))
    for x, y in ((-13.4, 9.6), (9.4, -9.0)):
        dome = [geo.xy([(x + r * math.cos(math.tau * i / 14), y + r * math.sin(math.tau * i / 14)) for i in range(14)], BH + z) for r, z in ((2.9, 0), (2.8, 0.45), (2.1, 0.95), (1.0, 1.25))]
        p.append(geo.loft("rivet", dome, m["nickel"], False, True))
    for x in (-32, 32):
        p.append(geo.cylinder("dimple", 0.7, -BD / 2 - 0.55, -BD / 2 + 0.2, "y", m["tin"], (x, 1.5), 8))
    # aerial socket at the left end
    ring = lambda r, x: geo.yz([(r * math.cos(math.tau * i / 18), 9.5 + r * math.sin(math.tau * i / 18)) for i in range(18)], x)  # noqa: E731
    p.append(geo.loft("socket", [ring(5.4, -BW / 2), ring(5.4, -BW / 2 - 8), ring(4.7, -BW / 2 - 8), ring(4.7, -BW / 2 - 0.3)], m["nickel"], False, True))
    p.append(geo.cylinder("contact", 1.2, -BW / 2 - 7, -BW / 2, "x", m["nickel"], (0, 9.5), 10))
    # the moulded plug at the right end
    p.append(geo.loft("game", [ring(5.0, BW / 2 - 0.2), ring(5.0, BW / 2 + 1.6), ring(6.2, BW / 2 + 1.7), ring(6.2, BW / 2 + 11), ring(5.4, BW / 2 + 11.6), ring(5.4, BW / 2 + 15), ring(6.0, BW / 2 + 15.6), ring(6.0, BW / 2 + 18),
                               ring(4.2, BW / 2 + 18.6), ring(2.6, BW / 2 + 27)], m["lead"]))  # fmt: skip
    p.append(geo.cylinder("grommet", 3.2, BD / 2 - 0.2, BD / 2 + 1.0, "y", m["black"], (-1.0, 9.5), 12, 0.2))
    return p


def rib(m, r, y0, y1, at):
    """One moulded ring of a strain relief, open where the core passes."""
    turn = ((r - 0.7, y0), (r, y0 + 0.25), (r, y1 - 0.25), (r - 0.7, y1))
    ring = lambda q, y: [Vector((at[0] + q * math.cos(math.tau * i / 12), y, at[1] + q * math.sin(math.tau * i / 12))) for i in range(12)]  # noqa: E731
    return geo.loft("rib", [ring(q, y) for q, y in turn], m["lead"], False, False)


def lead(name, pts, rad, mat, n=6, tol=0.3):
    """Cable through pts like geo.tube, with rings only where it bends: `tol` is the largest error in mm."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        # centripetal spans: no kinks where a short span meets a long one
        k = [max((v - u).length, 1e-6) ** 0.5 for u, v in ((a, b), (b, c), (c, d))]
        s1 = ((b - a) / k[0] - (c - a) / (k[0] + k[1]) + (c - b) / k[1]) * k[1]
        s2 = ((c - b) / k[1] - (d - b) / (k[1] + k[2]) + (d - c) / k[2]) * k[1]
        for i in range(24):
            t = i / 24
            path.append(b * (2 * t**3 - 3 * t * t + 1) + s1 * (t**3 - 2 * t * t + t) + c * (3 * t * t - 2 * t**3) + s2 * (t**3 - t * t))
    path.append(p[-2])

    def thin(i, j):
        d = (path[j] - path[i]).normalized()
        far, at = max(((path[k] - path[i]).cross(d).length, k) for k in range(i, j + 1))
        return [*thin(i, at), *thin(at, j)[1:]] if far > tol else [path[i], path[j]]

    return geo.tube(name, thin(0, len(path) - 1), rad, mat, n, 1)


def flat_twin(name, pts, w, h, mat, n=6):
    """Flat two-core mains lead w wide and h thick, for a run that lies on the desk."""
    ob = lead(name, pts, w / 2, mat, n)
    v = ob.data.vertices
    for i in range(0, len(v) - n + 1, n):
        z = sum(v[i + k].co.z for k in range(n)) / n
        for k in range(n):
            v[i + k].co.z = z + (v[i + k].co.z - z) * h / w
    return ob


def cables(m, at_pc, at_tv, at_psu, at_box):
    p, k = [], m["lead"]
    # computer to switch box
    x, y, z = at_pc[0] + TV[0], at_pc[1] + PLUG_Y, at_pc[2] + TV[1]
    p += shift(phono_plug(m), (x, y, z))
    s, (bx, by, _) = y + PHONO_END - 2, at_box
    p.append(lead("aerial", [(x, s, z), (x + 1, s + 8, z - 5), (x + 14, s + 13, 3.0), (x + 60, s + 6, 2.2), (190, s + 14, 2.2), (208, -20, 2.2), (212, 50, 2.2), (232, by - 48, 2.2), (bx + 52, by - 45, 2.2),
                                 (bx + 88, by - 26, 2.2), (bx + 86, by - 4, 6), (bx + BW / 2 + 36, by, 9.5), (bx + BW / 2 + 25, by, 9.5)], 2.1, k))  # fmt: skip
    # switch box to the television
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az, t = ax + at_tv[0], ay + at_tv[1], az + at_tv[2], at_tv[1]
    p += shift(aerial_plug(m), (ax, ay, az))
    e = ay + tv.PLUG_END - 2
    p.append(lead("aerial", [(bx - 1, by + BD / 2, 9.5), (bx - 1, by + BD / 2 + 14, 8), (bx - 8, by + 52, 2.6), (bx - 40, by + 108, 2.2), (170, t + 312, 3.0), (142, t + 316, 9.4), (110, t + 316, 4.0),
                                 (20, t + 322, 2.2), (ax + 62, t + 306, 2.6), (ax + 30, t + 288, 16), (ax + 28, t + 262, 46), (ax + 13, t + 238, 65), (ax + 2, e + 9, az), (ax, e, az)], 2.1, k))  # fmt: skip
    # low voltage into the right side
    y, z = at_pc[1] + POWER[0], at_pc[2] + POWER[1]
    x = at_pc[0] + side(POWER[1]) - SINK
    p += shift(power_plug(m), (x, y, z), -90)
    sx, sy, sz = (at_psu[i] + LOW[i] for i in range(3))
    p.append(lead("low", [(x + POWER_END - 2, y, z), (x + POWER_END + 12, y, z - 1.2), (x + POWER_END + 40, y + 3, 3.6), (sx + 8, y + 18, 3.0), (sx + 10, sy - 52, 3.4), (sx + 1, sy - 34, 13), (sx, sy - 19, sz)], 2.9, k, 8, 0.08))
    # the two mains leads, over the rear edge of the desk
    sx, sy, sz = (at_psu[i] + MAINS[i] for i in range(3))
    p.append(flat_twin("psumains", [(sx, sy + 8, sz), (sx, sy + 24, sz - 3), (sx + 5, sy + 48, 4), (sx + 14, sy + 80, 1.7), (sx + 26, sy + 150, 1.7), (sx + 14, 320, 1.7)], 5.0, 2.8, k))
    return p + shift(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 320 - t, 3.4)]), at_tv)


__all__ = ["cables", "case", "openings", "rear", "sides", "supply", "switchbox"]
