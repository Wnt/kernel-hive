"""Sinclair QL: the sockets behind the rear openings, the power supply, a Microdrive cartridge and the
leads. Same frame as ql_case.py for the sockets; the other parts stand round their own origin."""

import math

import geo
from machines import ql_case as case
from machines.bbc_cub import din_plug, mains_plug
from machines.spectrum_case import raised
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

bx = case.bx
UP = (0, 1, 0)
RGB, POWER, UHF = (379.3, 16.7), (402.0, 11.9), (329.6, 15.5)
NETS = ((450.6, 13.0), (424.6, 13.0))
RGB_Y, POWER_Y = 131.2, 131.6  # faces the plugs push against


def ring(r, y, at, n=20):
    return geo.xz([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def turned(name, st, at, mat, n=20, cap=False):
    return geo.loft(name, [ring(r, y, at, n) for r, y in st], mat, False, cap)


def sockets(m, arts):
    p = []
    for at in NETS:  # 3.5 mm jacks standing on the board
        p.append(turned("jack", [(4.9, 124.5), (4.9, 128.2), (3.8, 128.4), (3.8, 131.2), (3.5, 131.5), (2.35, 131.5), (2.2, 131.0), (1.75, 130.4), (1.75, 126)], at, m["soft"]))
        p.append(turned("tip", [(1.75, 126.2), (1.2, 126)], at, m["void"], 20, True))
        p.append(bx(at[0] - 6.3, at[0] + 6.3, 118, 130.6, 6.0, 7.6, m["tan"], 0, "board"))
    # power: moulded block that fills the opening, three pins in a recess with its upper corners cut off
    x, z = POWER
    b = bx(x - 5.9, x + 5.9, 120, POWER_Y, 7.2, case.LIP - 0.4, m["soft"], 0.3, "powerblock", 1)
    a = [(x - 5.0, z - 2.7), (x + 5.0, z - 2.7), (x + 5.0, z + 1.6), (x + 3.8, z + 2.9), (x - 3.8, z + 2.9), (x - 5.0, z + 1.6)]
    geo.cut(b, [geo.prism("t", a, "y", 121.5, 140, None)], m["void"])
    p.append(b)
    p += [geo.cylinder("pin", 0.65, 121, 129.6, "y", m["steel"], (x + s * 3.05, z), 8, 0.2) for s in (-1, 0, 1)]
    # RGB: round insert in a square black block
    x, z = RGB
    b = bx(x - 7.7, x + 7.7, 119, RGB_Y - 0.8, 8.0, 24.0, m["black"], 0.2, "dinblock", 1)
    geo.cut(b, [geo.cylinder("t", 7.3, 128.6, 140, "y", None, RGB, 28)], m["void"])
    p += [b, turned("dincollar", [(7.35, RGB_Y - 1), (7.35, RGB_Y), (6.75, RGB_Y), (6.75, 129)], RGB, m["black"], 28)]
    r = 6.7
    u0, v0, u1, v1 = arts["din"][0]
    disc = geo.cylinder("dinface", r, 126, 129.8, "y", m["plate"], RGB, 28)
    lay = case_layer(disc)
    for lp in disc.data.loops:
        c = disc.data.vertices[lp.vertex_index].co
        s, t = min(max(0.5 - (c.x - x) / 13.4, 0), 1), min(max(0.5 + (c.z - z) / 13.4, 0), 1)
        lay[lp.index].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
    p.append(disc)
    # aerial: phono with a cream insulator, in front of the modulator
    p.append(bx(320.5, 339, 118, 126.5, 6, 22.4, m["soft"], 0, "modulator"))
    p.append(turned("sleeve", [(4.1, 126), (4.1, 133.6), (3.85, 133.9), (3.55, 133.9), (3.55, 133.0)], UHF, m["steel"]))
    p.append(turned("insulator", [(3.6, 133.2), (1.75, 133.2), (1.75, 128)], UHF, m["ivory"], 20))
    p.append(turned("bore", [(1.75, 128.1), (0.4, 128)], UHF, m["void"], 12, True))
    # serial and control sockets: six-way, the latch slot at one side
    for x in case.SER.values():
        b = bx(x - 8.6, x + 8.6, 116, 131.0, 13.0, case.LIP + 0.3, m["black"], 0, "ser")
        o = [(-6.2, 15.2), (4.9, 15.2), (4.9, 16.3), (6.6, 16.3), (6.6, 18.9), (4.9, 18.9), (4.9, 20.1), (-6.2, 20.1)]
        geo.cut(b, [geo.prism("t", [(x + u, v) for u, v in o], "y", 118, 140, None)], m["void"])
        p.append(b)
        # six thin springs deep inside, rising to the rear
        p += [geo.move(bx(x - 4.45 + i * 1.5, x - 4.15 + i * 1.5, 119.5, 126.5, 17.0, 17.25, m["wire"], 0, "contact"), (0, 0, 0), (-28, 0, 0), (0, 123, 17.1)) for i in range(6)]
    return p


def case_layer(ob):
    import pipeline as pl

    return pl.layer(ob.data, "art").data


# --- plugs -------------------------------------------------------------------------------


PLUG_END = 40.0


def power_plug(m, x, y, z):
    """Three-way in-line connector: a flat rectangular body with a cross-ridged grip, then a ribbed, tapering
    strain relief; the cord leaves at y + PLUG_END."""
    def q(w, h, d, c=0.9):
        w, h = w / 2, h / 2
        return geo.xz([(x + u, z + v) for u, v in ((w, c - h), (w, h - c), (w - c, h), (c - w, h), (-w, h - c), (-w, c - h), (c - w, -h), (w - c, -h))], y + d)

    st = [q(9.4, 5.0, -7), q(9.4, 5.0, 0.4), q(11.4, 8.2, 0.5), q(12, 8.8, 1.1), q(12, 8.8, 4.0)]
    for i in range(7):  # ridges of the grip
        d = 4.2 + i * 1.5
        st += [q(12, 8.0, d + 0.1), q(12, 8.0, d + 0.55), q(12, 8.9, d + 0.75), q(12, 8.9, d + 1.3)]
    st += [q(12, 8.8, 17.4), q(11.2, 8.0, 18)]
    body = geo.loft("plug", st, m["black"])
    st = [q(6.6, 5.2, 17)]
    for i in range(6):
        w, h, d = 9.6 - 0.62 * i, 7.0 - 0.3 * i, 18.6 + i * 3.5
        st += [q(w * 0.7, h * 0.76, d), q(w, h, d + 0.15), q(w - 0.2, h - 0.1, d + 1.9), q(w * 0.7, h * 0.76, d + 2.05)]
    relief = geo.loft("relief", [*st, q(4.6, 4.6, PLUG_END - 0.2)], m["black"])
    for o in (body, relief):
        geo.shade(o, math.radians(25))
    return [body, relief]


def old_plug(m, at, rz):
    """British plug of the older pattern on its back, pins up: corners cut off, two small screws of the cord grip and
    the big one that holds the cover."""
    def lp(i, z):
        half = [(10.0, 19.8), (17.2, 12.3), (22.8, -16.2), (10.0, -28.2)]
        pts = [*half[::-1], *((-x, y) for x, y in half)]
        return geo.xy([(x * (1 - i / 22), y * (1 - i / 24)) for x, y in pts], z)

    p = [geo.loft("mainsplug", [lp(3.4, 0), lp(1.6, 1.2), lp(1.0, 9), lp(0.7, 9.3), lp(0, 9.6), lp(0, 25.6), lp(0.8, 26.4)], m["plug"]),
         geo.box("earth", (8, 4, 22.7), (0, 14, 26), m["brass"], 0.5, 1), *(geo.box("pin", (6.4, 4, 17.7), (s * 11.1, -8.2, 26), m["brass"], 0.5, 1) for s in (-1, 1))]  # fmt: skip
    for r, x, y, a in ((2.0, -7.5, -20.2, 30), (2.0, 7.5, -20.2, -50), (3.0, 0, 3.0, 20)):
        geo.cut(p[0], [geo.cylinder("t", r + 0.5, 25.4, 28, "z", None, (x, y), 16)], m["grey"])
        p.append(geo.cylinder("screw", r, 24.8, 26.2, "z", m["steel"], (x, y), 14, 0.3))
        p.append(geo.move(geo.box("slot", (2 * r - 0.5, 0.6, 0.1), (x, y, 26.16), m["void"], 0), (0, 0, 0), (0, 0, a), (x, y, 0)))
    for o in p:
        geo.move(o, at, (0, 0, rz))
    return p


# --- power supply -----------------------------------------------------------------------------

PL, PW, PH = 112.0, 84.0, 60.0  # along the ribs, across them, height
LOW = (18.0, -PW / 2, 22.0)  # low-voltage lead: out of the front, beside the ribs
MAINS = (-PL / 2, 6.0, 24.0)


def supply(m, arts):
    """Ribs on the right (+x), plain end on the left; a raised band runs round the middle."""
    x0, x1, xr = -PL / 2, PL / 2, PL / 2 - 30.0
    bx0, bx1 = xr - 8 - 35, xr - 8
    y0, y1 = -PW / 2, PW / 2
    p = [bx(x0, xr, y0 + 0.4, y1 - 0.4, 0, PH - 0.4, m["case"], 0.7, "psu"), bx(bx0, bx1, y0 - 2.4, y1 + 2.4, 0.4, PH + 2.0, m["case"], 0.6, "psuband")]
    cuts = [-1.5 * 23.0, -0.5 * 23, 0.5 * 23, 1.5 * 23]
    geo.cut(p[0], [bx(x0 - 2, xr + 2, y - 0.25, y + 0.25, PH - 0.8, PH + 9) for y in cuts], m["case"])
    geo.cut(p[1], [bx(bx0 - 2, bx1 + 2, y - 0.25, y + 0.25, PH + 1.6, PH + 9) for y in cuts], m["case"])
    n, loops = 28, []
    step = (y1 - y0 - 1) / n
    for i in range(2 * n + 1):
        d = 0.0 if i % 2 else 1.1
        loops.append([Vector((x, y0 + 0.5 + i * step / 2, z)) for x, z in ((xr - 0.5, 0), (x1 - d, 0), (x1 - d, PH - 0.8 - d), (x1 - 0.8 - d, PH - d), (xr - 0.5, PH - d))])
    ob = geo.loft("psuribs", loops, m["case"])
    geo.shade(ob, math.radians(20))
    p.append(ob)
    p += [bx(xr - 0.5, x1, a, b, 0, PH, m["case"], 0.4, "psuend", 1) for a, b in ((y0, y0 + 0.6), (y1 - 0.6, y1))]
    s = 30.0 / 82.4
    p.append(raised("psumark", [[(x * s, y * s) for x, y in q] for q in arts["sinclair"]], (bx0 + 2.4, y1 - 3.6, PH + 2.1), 0.4, m["case"], m["gloss"]))
    x, y, z = LOW
    c = lambda r, d: [Vector((x + r * math.cos(a), y - d, z + r * math.sin(a))) for a in (2 * math.pi * i / 14 for i in range(14))]  # noqa: E731
    st = [(5.2, -1), (5.2, 1.5)]
    for i in range(6):
        r = 4.6 - 0.25 * i
        st += [(r, 2 + i * 3.6), (r, 4 + i * 3.6), (r * 0.72, 4.1 + i * 3.6), (r * 0.72, 5.5 + i * 3.6)]
    p.append(geo.loft("relief", [c(r, d) for r, d in st], m["lead"]))
    x, y, z = MAINS
    c2 = lambda r, d: [Vector((x - d, y + r * math.cos(a), z + r * math.sin(a))) for a in (2 * math.pi * i / 14 for i in range(14))]  # noqa: E731
    p.append(geo.loft("relief", [c2(r, d) for r, d in ((6.4, -1), (6.4, 2), (5.2, 2.4), (5.0, 24), (5.7, 24.4), (5.7, 27), (4, 27.6))], m["lead"]))
    return p


# --- Microdrive cartridge ------------------------------------------------------------------------


def cartridge(m, arts):
    """Lying on its back, label up, grip towards -y; origin in the middle of the grip's front edge."""
    g = 6.8
    o = [(-17, 0), (17, 0), (17, 37.4), (4.8, 37.4), (4.8, 34.2), (3.0, 34.2), (2.4, 33.3), (-4.4, 33.3), (-5.6, 34.0), (-7.0, 33.6), (-9.6, 37.0), (-16.6, 37.0),
         (-17, 36.6), (-17, 31.6), (-14.8, 30.6), (-14.4, 28.4), (-15.2, 25.4), (-16.6, 23.4), (-17, 22.4)]  # fmt: skip
    o = [(x, y + g) for x, y in o]
    body = geo.prism("cartridge", o, "z", 1.0, 6.3, m["case"])
    geo.cut(body, [geo.prism("t", [(x, y + g) for x, y in ((-8.0, 38.5), (3.6, 38.5), (3.6, 29), (-8.0, 29))], "z", 2.4, 5.0, None)], m["void"])
    geo.cut(body, [geo.prism("t", [(x, y + g) for x, y in ((-20, 33), (-12.6, 32), (-12.6, 24), (-20, 23))], "z", 2.4, 5.0, None)], m["void"])
    # joints of the lid: a rounded frame round the label and a slit above it
    fr = [geo.xy(geo.rrect(32.0 - 2 * i, 21.6 - 2 * i, 2.9 - i, 4, 0, g + 13.6), z) for i, z in ((0, 6.0), (0, 7), (0.4, 7), (0.4, 6.0))]
    geo.cut(body, [geo.loft("t", fr, None, closed=True)], m["case"])
    geo.cut(body, [bx(-9, 9, g + 25.3, g + 25.8, 6.0, 7)], m["case"])
    p = [body]
    for s in (-1, 1):
        p.append(bx(s * 11 - 2, s * 11 + 2, g + 1.6, g + 3.0, 6, 6.5, m["case"], 0.2, "hinge", 1))
    for i in range(5):  # ribbed grip
        y = i * g / 5
        p.append(bx(-17.6 + 0.0, 17.6, y, y + g / 5 - 0.35, 0, 8.4 - 0.12 * i, m["case"], 0.2, "grip", 1))
    p.append(bx(-17.2, 17.2, 0.2, g + 0.2, 0.4, 7.8, m["case"], 0, "grip"))
    from commodore import rounded

    p.append(rounded(m, arts, "label", 30.6, 19.8, 2.0, (0, g + 13.6, 6.36), (1, 0, 0), UP))
    p.append(rounded(m, arts, "spine", 31.0, 4.4, 0.7, (0, -0.05, 4.2), (1, 0, 0), (0, 0, 1)))
    p.append(mark(m, arts, "rgd", 1.7, (0.3, g + 28.4, 6.36), (1, 0, 0), UP))
    p.append(bx(-3.6, 1.8, g + 32.2, g + 34.0, 2.5, 4.9, m["gold"], 0, "pad"))
    p.append(bx(-9.4, 5.0, g + 35.4, g + 35.5, 2.5, 4.9, m["tan"], 0, "tape"))
    p.append(geo.cylinder("pinch", 3.0, 2.5, 4.9, "z", m["white"], (-13.4, g + 28.6), 16))
    return p


# --- leads ------------------------------------------------------------------------------------------


def cables(m, pc, psu, mon):
    """pc, psu: where those stand; mon: the ends of the monitor's two captive leads on the desk side."""
    p = []
    x, y, z = pc[0] + RGB[0], pc[1] + RGB_Y, pc[2] + RGB[1]
    p += din_plug(m, x, y, z)
    (ax, ay, az), (bx_, by, bz) = mon
    side = 212
    p.append(geo.tube("rgb", [(x, y + 40, z), (x + 3, y + 53, z - 4), (x + 26, y + 66, 4), (side - 14, y + 100, 3.2), (side, y + 150, 3.2), (side + 2, ay - 60, 3.2), (side - 6, ay + 10, 3.2), (side - 40, ay + 52, 3.6),
                              (ax + 34, ay + 54, 26), (ax + 8, ay + 36, az - 16), (ax, ay + 16, az - 2), (ax, ay - 1, az)], 2.6, m["lead"], 8, 5))  # fmt: skip
    p.append(geo.tube("monmains", [(bx_, by - 1, bz), (bx_, by + 14, bz - 3), (bx_ - 4, by + 30, bz - 22), (bx_ - 12, by + 42, 14), (bx_ - 26, by + 62, 3.6), (bx_ - 38, by + 96, 3.4), (bx_ - 40, by + 120, 8)], 3.0, m["lead"], 8, 5))
    p += mains_plug(m, (bx_ - 40, by + 147, 0), 180)
    # low voltage
    x, y, z = pc[0] + POWER[0], pc[1] + POWER_Y, pc[2] + POWER[1]
    p += power_plug(m, x, y, z)
    sx, sy, sz = psu[0] + LOW[0], psu[1] + LOW[1] - 23, LOW[2]
    p.append(geo.tube("low", [(x, y + PLUG_END - 2, z), (x + 2, y + PLUG_END + 7, z - 3), (x + 16, y + PLUG_END + 17, 3.2), (x + 50, y + PLUG_END + 20, 2.2), (sx - 34, sy - 34, 2.2), (sx - 6, sy - 26, 3.4), (sx, sy - 10, sz - 7), (sx, sy + 3, sz)], 2.1, m["lead"], 8, 5))
    # mains of the supply to its plug
    x, y, z = psu[0] + MAINS[0] - 26, psu[1] + MAINS[1], MAINS[2]
    p.append(geo.tube("mains", [(x + 3, y, z), (x - 12, y + 4, z - 9), (x - 22, y + 20, 4), (x - 14, y + 58, 3.2), (x + 30, y + 84, 3.2), (x + 74, y + 92, 3.4), (x + 100, y + 100, 8)], 3.0, m["grey"], 8, 5))
    p += old_plug(m, (x + 126, y + 108, 0), 107)
    return p
