"""Commodore 1950 multiscan display. Local frame: x 0 in the middle, y 0 at the front face, z 0 the foot of its base.

The front comes from photos, the outside size from the service manual. No photo of the flanks, top or rear was
to be had: everything behind the front moulding is a plain stand-in of the documented size (a3000.sources.md).
"""

import math

import geo
import ports
from commodore import bowed, plate
from parts import mark

W, H, D = 370.0, 360.0, 385.0
Z0 = 53.0  # underside of the cabinet, on neck and base plate
CZ = 211.7
GLASS = (272.0, 205.0)
RADIUS, APEX = 870.0, 11.0
RASTER = (249.0, 187.0)
EXIT = (-70.0, 383.0, 96.0)
NECK = 152.0  # axis of the swivel, behind the front


def fx(v):
    return v - W / 2


def rr(w, h, r, y, cz=(Z0 + H) / 2):
    return geo.xz(geo.rrect(w, h, r, 6, 0, cz), y)


def front(m, arts):
    mat, h = m["mon"], H - Z0
    zc = (96.5 + 327) / 2
    outer = [rr(W - 2 * i, h - 2 * i, 6 - i * 0.6, y) for i, y in geo.edge_arc(3.0, 3)]
    loops = [rr(311, 229.5, 5, 30, zc), rr(311, 229.5, 5, 0.9, zc), rr(312.6, 231, 5.6, 0, zc), *outer, rr(W, h, 6, 50), rr(W - 5, h - 5, 4, 50), rr(W - 5, h - 5, 4, 30)]
    ob = geo.loft("mfront", loops, mat, closed=True)
    low, high = geo.halve(ob, "z", 71.0, 0.9)
    for v in low.data.vertices:  # the chin falls back below the line
        if v.co.y < 12:
            v.co.y += max(0.0, 67.5 - v.co.z) * 0.24
    x0, x1 = fx(292), fx(321.6)
    geo.cut(low, [geo.box("s", (x1 - x0, 40, 40), ((x0 + x1) / 2, 0, 32), None, 0)], m["dark"])
    prof = [(0.5, 70.4), (0.2, 67.5), (3.6, 53.4), (30, 53.4), (30, 70.4)]
    button = geo.prism("mbutton", prof, "x", x0 + 0.45, x1 - 0.45, mat, 0.5, 2)
    for o in (low, high):
        geo.shade(o, math.radians(28))
    # surround: shallow outer ring, then the deep funnel down to the glass
    gw, gh = GLASS
    lip = [(p[0], geo.tube_y(p[0], p[2], CZ, APEX, RADIUS) + 0.6, p[2]) for p in bowed(gw, gh, 9, 0, CZ, 1.6)]
    ring = [lip, bowed(gw + 0.6, gh + 0.6, 9, 17.5, CZ, 1.4), bowed(gw + 3, gh + 3, 9.5, 14.5, CZ, 1.0), bowed(289, 213.0, 11, 7.0, CZ, 0.2), bowed(292, 215.0, 11, 5.4, CZ, 0),
            bowed(306, 226.5, 6, 2.6, CZ, 0), bowed(309, 228.6, 5, 2.2, CZ, 0), bowed(309.6, 229.0, 5, 3.4, CZ, 0), bowed(310.4, 229.4, 5, 3.4, CZ, 0), bowed(310.4, 229.4, 5, 10, CZ, 0)]  # fmt: skip
    fun = geo.loft("surround", ring, m["surround"], False, False)
    geo.shade(fun, math.radians(24))
    glass, edge = geo.crt_face(gw + 10, gh + 10, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"])
    out = [low, high, button, fun, edge]
    out.append(geo.box("badgerim", (67.2, 1.2, 14.5), (fx(74.8), 0.4, 75.6), m["surround"], 0.35, 1))
    out.append(plate(m, arts, "b1950", 66.6, 13.9, (fx(74.8), -0.26, 82.85)))
    out.append(mark(m, arts, "modes", 7.6, (fx(253.6), -0.06, 75.0)))
    out.append(mark(m, arts, "onoff", 5.0, (fx(307.6), -0.06, 73.9 + 1.4)))
    out.append(geo.box("mled", (4.6, 1.4, 1.5), (fx(319.6), 0.55, 74.6), m["green"], 0.2, 1))
    for x in (247.0, 253.2, 259.4, 265.6):
        out.append(geo.box("mdot", (0.7, 0.6, 0.9), (fx(x), 1.45, 61.8), m["dark"], 0))
    return out, glass


def body(m, arts):
    """Stand-in cabinet: a tapering shell with slots on top, the rear with inlet, switch and the captive cord."""
    k = m["mon"]

    def lp(w, a, b, r, y):
        return geo.xz(geo.rrect(w, b - a, r, 5, 0, (a + b) / 2), y)

    ob = geo.loft("mshell", [lp(350, 60, 350, 6, 46), lp(358, 57, 355, 8, 51.4), lp(358, 57, 355, 8, 54), lp(352, 58, 350, 10, 180), lp(312, 64, 318, 16, 262),
                             lp(276, 70, 292, 18, 340), lp(272, 72, 290, 18, D - 6), lp(268, 74, 288, 16, D - 1.8), lp(262, 77, 285, 14, D)], k)  # fmt: skip
    out = [ob, geo.loft("mjoint", [lp(362, 56, 357, 7, 49.4), lp(362, 56, 357, 7, 51.8)], m["seam"], False, False)]
    slots = []
    for y in (84, 118, 152):
        slots += [geo.box("s", (3.2, 28, 30), (i * 8.4, y, 344), None, 0) for i in range(-16, 17)]
    geo.cut(ob, slots, m["void"])
    y = D
    # mains inlet, lying flat, in a sunk black field
    x, z = 78.0, 100.0
    out.append(geo.prism("mplate", geo.rrect(48, 28, 2, 2, x, z), "y", y - 1, y + 0.8, m["black"]))

    def fit(w, h, c, yy):
        return geo.xz([(x + p, z + q) for p, q in ports.iec_outline(w, h, c)], yy)

    out.append(geo.loft("minlet", [fit(28.6, 21, 3, y + 0.7), fit(28.6, 21, 3, y + 2.4), fit(27.4, 19.8, 3, y + 2.8), fit(24.6, 17.4, 4.6, y + 2.8), fit(24.4, 17.2, 4.6, y - 0.4)], m["black"], False, False))
    out.append(ports.plate("mback", ports.iec_outline(24.6, 17.4, 4.6), x, z, y + 0.9, m["void"]))
    for dx, dz in ((-7, 2), (7, 2), (0, -2)):
        out.append(geo.box("mblade", (2, 1.8, 4), (x + dx, y + 1.6, z + dz - 2), m["steel"], 0.3, 1))
    # TTL/analogue slide switch
    out += [geo.box("mswitch", (15, 1.0, 7), (0, y, 96.5), m["black"], 0.3, 1), geo.box("mslide", (5, 2.4, 4.4), (2.8, y + 0.8, 97.8), m["button"], 0.4, 1)]
    # eight side controls named in the manual: six wheels and two slide switches
    for i in range(6):
        yy = 74 + 15 * i
        sx = 177.6 - (yy - 54) / 42  # follows the taper of the shell
        out.append(geo.box("mwell", (3.4, 11, 7), (sx, yy, 73), m["dark"], 0.2, 1))
        out.append(geo.cylinder("mwheel", 5.2, 75, 78, "z", m["button"], (sx - 1.6, yy), 14, 0))
    for i in range(2):
        out.append(geo.box("mwell", (3.2, 11, 5), (175.0, 166 + 16 * i, 74), m["dark"], 0.2, 1))
        out.append(geo.box("mside", (3.4, 4, 3.6), (175.6, 164 + 16 * i, 74.7), m["button"], 0.4, 1))
    # collar of the captive signal cord
    ex, ey, ez = EXIT
    c = ports.grip("mrelief", [(13, 13, 6.4, ey), (13, 13, 6.4, ey + 4), *ports.relief(10.4, ey + 4.2, ey + 20, 4, 8.0)], m["cable"], ex, ez)
    return [*out, c]


def stand(m):
    """Base plate with its bowed front edge, and the swivel neck."""
    k = m["mon"]
    y0, y1, w = 17.0, 287.0, 296.0
    arc = [(-w / 2 + 4 + (w - 8) * i / 12, y0 + 7 * (2 * i / 12 - 1) ** 2) for i in range(13)]
    plan = [(-w / 2, y0 + 11), *arc, (w / 2, y0 + 11), (w / 2, y1 - 5), (w / 2 - 5, y1), (-w / 2 + 5, y1), (-w / 2, y1 - 5)]
    ob = geo.prism("mbase", plan, "z", 0.6, 12.6, k)
    geo.bevel(ob, 1.5, 2, 40)

    def ring(r, z):
        return [geo.Vector((r * math.cos(math.tau * i / 40), NECK + r * math.sin(math.tau * i / 40), z)) for i in range(40)]

    neck = geo.loft("mneck", [ring(76, 12.4), ring(76, 13.4), ring(74.5, 14.4), ring(74, 30), ring(74, 36), ring(76, 38), ring(78.5, 41), ring(85, 47), ring(88, 54), ring(88, 58)], k, False, False)
    geo.shade(neck, math.radians(30))
    out = [ob, neck]
    for x in (-128, 128):
        for y in (45, 262):
            out.append(geo.cylinder("mpad", 7, 0, 1, "z", m["rubber"], (x, y), 12))
    return out


def monitor(m, arts):
    f, glass = front(m, arts)
    return f + body(m, arts) + stand(m), glass


def far(k):
    def lp(w, a, b, r, y):
        return geo.xz(geo.rrect(w, b - a, r, 1, 0, (a + b) / 2), y)

    gw, gh = GLASS
    out = [geo.loft("f", [bowed(gw + 1, gh + 1, 6, 21, CZ, 1.2, 4, 1), bowed(309, 229, 4, 2.6, CZ, 0, 4, 1), bowed(W - 5, H - Z0 - 5, 4, 0, (Z0 + H) / 2, 0, 4, 1), bowed(W, H - Z0, 6, 3, (Z0 + H) / 2, 0, 4, 1), bowed(W, H - Z0, 6, 50, (Z0 + H) / 2, 0, 4, 1)], k, False, False)]
    out.append(geo.loft("f", [lp(358, 57, 355, 8, 50), lp(352, 58, 350, 10, 180), lp(276, 70, 292, 18, 340), lp(266, 74, 288, 14, D)], k))
    out.append(geo.box("f", (296, 268, 12.6), (0, 152, 0), k, 0))
    out.append(geo.cylinder("f", 78, 12, 58, "z", k, (0, NECK), 16))
    return out
