"""Amstrad CTM644, the 14 inch colour monitor of the CPC 6128, which also powers the computer.
`monitor(m, arts)` gives (parts, glass) round its own origin: x = 0 the middle, y = 0 the front of the
frame, z = 0 the desk. `far(m)` is the plain version. MEASURED 375 W x 340 H x 365 D mm; the rest is
scaled from photos, line by line in cpc.sources.md. Materials and artwork: see cpc.py and cpc_art.py.
"""

import math

import geo
from commodore import plate
from machines import cpc_ports as ports
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D = 375.0, 340.0, 365.0
Z0, FRONT_W, FRONT_TOP = 6.0, 368.0, 331.0
GZ, RADIUS, APEX = 186.0, 580.0, 30.0  # picture tube: middle, radius of the glass, depth of its nearest point
GLASS, RASTER = (306.0, 236.0), (299.0, 227.0)
SEAM, REAR = 163.0, 308.0
JACK = (-30.0, 16.0)
CORDS = (2.0, 24.0)  # where the leads for 5 V and for the picture come out below the front edge
MAINS = (122.0, 20.0)


def slab(w, z0, z1, r, y, x=0.0):
    """Outline with straight sides, in step with the bowed loops of the front."""
    return geo.xz(geo.rrect_n(w, z1 - z0, r, 4, 8, x, (z0 + z1) / 2), y)


def on_mask(x, z, d=0.0):
    """The dark surround of the tube follows the glass, 2.5 mm in front of it."""
    return geo.tube_y(x, z, GZ, APEX, RADIUS) - 2.5 + d


def hood():
    """Where the sloping walls of the hood meet the surround of the tube."""
    out = []
    for x, z in geo.rrect_n(341, 272.5, 2.0, 4, 8, 0, 46 + 136.25):
        y, p, q = 40.0, x, z
        for _ in range(12):
            lo, hi = 46 + 0.31 * y, 318.5 - 0.19 * y
            p, q = x * (1 - 0.265 * y / 170.5), lo + (z - 46) / 272.5 * (hi - lo)
            y = on_mask(p, q)
        out.append(Vector((p, y, q)))
    return out


def lip(grow, d, r=10.0):
    """Edge of the glass opening: sides and ends bowed."""
    out = []
    w, h = 296 + 2 * grow, 224 + 2 * grow
    for x, z in geo.rrect_n(w, h, r + grow, 4, 8):
        x, z = x - math.copysign(3.5 * (2 * z / h) ** 2, x), z - math.copysign(4.5 * (2 * x / w) ** 2, z)
        out.append(Vector((x, on_mask(x, z + GZ, d), z + GZ)))
    return out


def front(m):
    k = m["mcase"]
    loops = [lip(-0.6, 4.5), lip(-0.6, 1.2), lip(0.2, 0.3), lip(1.4, 0.0), hood(), slab(341, 46, 318.5, 2, 1.0), slab(343, 45, 319.5, 3, 0.0),
             slab(FRONT_W - 3, Z0 + 1.5, FRONT_TOP - 1.5, 6, 0.0), slab(FRONT_W - 0.8, Z0 + 0.4, FRONT_TOP - 0.4, 7, 0.6), slab(FRONT_W, Z0, FRONT_TOP, 7, 2.0),
             slab(FRONT_W + 0.6, Z0, H - 0.4, 7, 17), slab(W - 1.2, Z0, H, 7, SEAM - 1.2), slab(W - 3.4, Z0 + 1, H - 1.2, 6, SEAM), slab(W - 3.4, Z0 + 1, H - 1.2, 6, SEAM + 0.4)]  # fmt: skip
    ob = geo.loft("mfront", loops, k, False, True)
    # the strip below: a groove above it and two joints in it
    geo.cut(ob, [geo.box("t", (380, 2, 0.8), (0, 0, 30.1), None, 0)], m["groove"])
    geo.cut(ob, [geo.box("t", (0.7, 2, 24.0), (x, 0, 4), None, 0) for x in (15.5, 151)], m["groove"])
    geo.cut(ob, [geo.cylinder("t", 5.6, -3, 9, "y", None, JACK, 24)], m["void"])
    geo.cut(ob, [geo.box("t", (9.2, 6, 9.2), (171.5, 0, 9.4), None, 0)], m["void"])
    return ob


def u_shape(i, y0, y1):
    """Plan of the handle: two arms and the bar behind them, `i` smaller all round."""
    a, b = 86.0 - i, 62.0 + i
    return [(-a, y0 + i), (-b - 3, y0 + i), (-b, 141.0 + i), (b, 141.0 + i), (b + 3, y0 + i), (a, y0 + i), (a, y1), (-a, y1)]


def rear(m, arts):
    k, v = m["mcase"], m["void"]
    back = geo.loft("mrear", [slab(W - 1.4, Z0, H, 7, SEAM + 0.8), slab(W, Z0, H, 7, SEAM + 1.8), slab(W - 1, Z0, H, 7, SEAM + 8), slab(W - 9, Z0, 305, 8, 179),
                              slab(334, Z0 + 0.5, 254.5, 8, REAR - 2.5), slab(331, Z0 + 2, 252, 7, REAR)], k, True, True)  # fmt: skip
    o = [back]
    slope = math.atan2(305 - 254.5, REAR - 2.5 - 179)
    c, s = math.cos(slope), math.sin(slope)

    def on(t, dn=0.0):
        """(y, z) on the vented slope, t mm down from its upper edge and dn below the surface."""
        return 179 + t * c - dn * s, 305 - t * s - dn * c

    end = 139.5
    # niche in the corner, then the slots
    geo.cut(back, [geo.prism("t", [(236, 243), (330, 240), (330, 300), (236, 300)], "x", 104, 153, None)], k)
    cols = [102.5 - 6.45 * i for i in range(40)]
    a, b = on(8, -6), on(end + 6, -6)
    p = [a, b, (REAR + 6, 241), (REAR - 4.5, 241), on(end - 6, 4.5), on(8, 4.5)]
    geo.cut(back, [geo.prism("t", p, "x", x - 1.75, x + 1.75, None) for x in cols], v)
    for t in (30, 52, 74, 96, 118):
        q = [on(t - 1.2, 0.5), on(t + 1.2, 0.5), on(t + 1.2, 3), on(t - 1.2, 3)]
        o.append(geo.prism("mrib", q, "x", cols[-1] - 2, cols[0] + 1.3, k))
    # box round the neck of the tube
    nx = 4.0

    def nb(w, z0, z1, r, y):
        return geo.xz(geo.rrect(w, z1 - z0, r, 4, nx, (z0 + z1) / 2), y)

    neck = geo.loft("mneck", [nb(172, 78, 231, 10, REAR - 1), nb(165, 82, 227, 9, REAR + 2.5), nb(147, 87, 199, 7, D - 2.5), nb(144, 89, 196, 6, D)], k)
    pt = [(327, 222), (D + 4, 200), (D + 4, 184), (D - 3, 184), (D - 7, 193), (327, 211)]
    geo.cut(neck, [geo.prism("t", pt, "x", nx - 56 + 7.0 * i - 1.8, nx - 56 + 7.0 * i + 1.8, None) for i in range(17)], v)
    o.append(neck)
    o.append(plate(m, arts, "warning", 104, 53, (nx + 1, D + 0.08, 135), (-1, 0, 0)))
    # sunk panel with its slots, preset controls
    geo.cut(back, [geo.prism("t", [(REAR - 12, -5), (REAR + 5, -5), (REAR + 5, 66), (REAR - 5, 66), (REAR - 12, 60)], "x", -102.5, 55.5, None)], k)
    geo.cut(back, [geo.box("t", (3.2, 24, 13), (40 - 6.6 * i, REAR - 14, 42), None, 0) for i in range(21)], v)
    o.append(ports.turned("mknob", [(5.0, REAR - 13), (5.0, REAR - 6), (4.0, REAR - 5)], m["void"], 14))
    geo.move(o[-1], (-51.5, 0, 21))
    o.append(geo.cylinder("mhole", 1.9, REAR - 13, REAR - 11.9, "y", v, (-71.5, 21), 12))
    # cord hooks, the slots their moulds left, two shallow round marks, the blank outline
    # (the left one's end bar runs on to the side; seen in one photo only)
    for x0, x1, x2, sl in ((127, 153, 178, 158), (-134, -109, -109, -148)):
        o.append(geo.box("mhook", (x1 - x0, 17, 3.0), ((x0 + x1) / 2, REAR + 7, 61), k, 0.6, 1))
        o.append(geo.box("mhook", (x2 - x0, 3.0, 7), ((x0 + x2) / 2, REAR + 15.4, 57), k, 0.6, 1))
        o.append(geo.box("mslot", (17, 1, 4), (sl - 4 if x0 > 0 else sl + 3, REAR - 0.44, 59), v, 0))
    for x, z in ((127.5, 224), (132.5, 158)):
        geo.cut(back, [geo.cylinder("t", 5.4, REAR - 3, REAR + 5, "y", None, (x, z), 20)], k)
    for w, h, x, z in ((47, 0.5, 129, 216), (47, 0.5, 129, 165), (0.5, 51, 152.5, 190.5), (0.5, 51, 105.5, 190.5)):
        o.append(geo.decal("mline", w, h, (x, REAR + 0.05, z), (-1, 0, 0), (0, 0, 1), m["groove"], (0, 0, 0, 0)))
    # mains lead with its bush
    o += ports.turn([ports.turned("mbush", [(6.2, -2), (6.2, 2.5), (5.2, 3.5), (5.0, 13), (4.0, 14)], m["plug"], 14)], (MAINS[0], REAR, MAINS[1]))
    return o


def monitor(m, arts):
    k = m["mcase"]
    f = front(m)
    o = rear(m, arts)
    shell = o[0]
    # handle: folded into a U-shaped trough in the top, open to the rear
    for ob in (f, shell):
        geo.cut(ob, [geo.prism("t", u_shape(0, 92, 176), "z", H - 14, H + 9, None)], k)
    h = geo.prism("mhandle", u_shape(1.0, 92, 170.5), "z", H - 13, H - 0.6, k)
    geo.bevel(h, 1.6, 2, 40)
    o.append(h)
    o += [geo.box("mhandlerib", (1.4, 0.8, 9), (-72 + i * 6.0, 170.8, H - 12), k, 0) for i in range(25)]
    for x in (-150, 0, 150):
        o.append(geo.prism("mscrewhole", geo.rrect(7, 5, 2.4, 3, x, SEAM + 5.6 if x else 118), "z", H - 1, H + 0.06, m["groove"]) if x else None)
    o = [f, *(q for q in o if q)]
    # front strip
    o.append(plate(m, arts, "bmon", 61.5, 16.9, (-139.7, -0.12, 16.4)))
    o.append(plate(m, arts, "tmon", 33, 9, (-81.5, -0.12, 17.4)))
    o.append(mark(m, arts, "ponoff", 6.4, (168.5, -0.1, 24.4)))
    o.append(mark(m, arts, "p12", 3.0, (JACK[0] + 13.5, -0.1, JACK[1])))
    o.append(geo.box("mpower", (8.4, 7, 8.4), (171.5, 1.6, 9.8), m["socket"], 0.6, 2))
    o += ports.turn([ports.turned("mjack", [(5.5, -8), (5.5, -0.5), (5.0, 0.3), (3.3, 0.3), (3.0, -0.3), (3.0, -6)], m["socket"], 20, False, False)], (JACK[0], 0, JACK[1]), 180)
    # brightness wheel low on the right side: place ESTIMATED, request 150
    o.append(geo.box("mwheelslot", (1, 22, 7), (W / 2 - 1.6, 104, 36), m["void"], 0))
    n = 40
    rim = [(104 + (10.5 - 0.5 * (i % 2)) * math.cos(math.tau * i / n), (10.5 - 0.5 * (i % 2)) * math.sin(math.tau * i / n) + W / 2 - 7.5) for i in range(n)]
    o.append(geo.prism("mwheel", [(y, x) for x, y in ((a, b) for a, b in rim)], "z", 37.4, 41.6, m["socket"]))
    for x in (-142, 142):
        for y in (34, 270):
            o.append(ports.stud("mfoot", [(8.2, 0), (9, 0.8), (9, Z0 + 1.5)], m["rubber"], x, y, 20))
    glass, border = geo.crt_face(*GLASS, RADIUS, APEX, GZ, RASTER, m["screen"], m["tube"], 14)
    o.append(border)
    return o, glass


def far(m):
    k = m["mcase"]

    def s(w, z0, z1, y):
        return geo.xz(geo.rrect(w, z1 - z0, 5, 1, 0, (z0 + z1) / 2), y)

    a = geo.loft("f", [s(300, 74, 298, 44), s(341, 46, 318, 0), s(367, 7, 330, 0), s(368, 6, 339, 17), s(375, 6, 340, 170), s(366, 6, 305, 179), s(331, 6, 252, REAR)], k, False, True)
    b = geo.loft("f", [s(168, 80, 229, REAR - 2), s(145, 88, 197, D)], k, False, True)
    geo.move(b, (4, 0, 0))
    return [a, b]
