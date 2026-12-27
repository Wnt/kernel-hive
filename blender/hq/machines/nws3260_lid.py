"""Lid of the NWS-3260 with the flat LCD, and the hinge block with the three lamps that turns with it.
Built upright round the hinge line: origin on the hinge, front face at y -23, then turned about X."""

import math

import geo
import ports
from parts import mark, wide

from machines.dim8100_live import tag
from machines.nws3260_case import tub

HINGE = (0.0, 69.0, 81.0)
OPEN, CLOSED = -20.5, 90.0  # degrees from upright: working position, and flat on the machine
W, Z0, Z1 = 348.0, 29.0, 278.0
F, B, SEAM = -23.0, 12.5, -18.6  # front face, back, joint of bezel and back shell
CZ, HT = (Z0 + Z1) / 2, Z1 - Z0
LCD = (229.3, 159.7)
OPENING, OZ = (237.0, 166.0), 153.0
BLOCK = (-113.2, 12.6)
# y, z of the hinge block; two extra points beside the crease of its back keep the crease sharp
ROOF = [(-21, 28.2), (-21, -15.5), (-15, -25), (12, -25), (15.4, -22.5), (19.9, 38.6), (20, 40), (19.53, 41.4), (12.3, 63), (4, 63), (4, 28.2)]


def ring(i, y, r=4.0):
    return geo.rrect(W - 2 * i, HT - 2 * i, r, 4, 0, CZ), y


def shells(m):
    s = m["shell"]
    back = tub("lidback", geo.xz, [ring(0, SEAM + 0.35), ring(0, B - 3.5), ring(0.5, B - 1.7), ring(1.7, B - 0.5), ring(3.5, B)], [ring(2.5, B - 2.5, 2.5), ring(2.5, SEAM + 0.35, 2.5)], s)
    for x0, x1 in ((-118, BLOCK[0]), (BLOCK[1], 17.0)):  # the lid is cut back beside the hinge block
        geo.cut(back, [geo.box("n", (x1 - x0, 4, 36), ((x0 + x1) / 2, B + 0.4, Z0 - 2), None, 0)], s)
    ow, oh = OPENING

    def op(i, y):
        return geo.rrect(ow - 2 * i, oh - 2 * i, 0.8, 4, 0, OZ), y

    o = [ring(2.5, SEAM, 2.5), ring(0, SEAM), ring(0, F + 1.6), ring(0.45, F + 0.45), ring(1.6, F), op(-0.5, F), op(0.1, F + 0.5), op(2.6, F + 5.2), op(2.6, F + 6.4), op(-3, F + 6.4), op(-3, F + 2.5), ring(2.5, F + 2.5, 2.5)]
    return back, geo.loft("bezel", [geo.xz(p, y) for p, y in o], s, closed=True)


def arc(r, cx, cz, a0, a1, n=6):
    a = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in a]


def rim(m):
    """Raised U round the top and down both sides; it closes over the keyboard."""
    xo, xi, top, ti, bot = 170.5, 162.5, Z1 - 3.4, Z1 - 11.4, Z1 - 167.0
    ro, ri = 14.0, 7.0
    pts = [(xo, bot), *arc(ro, xo - ro, top - ro, 0, 90), *arc(ro, -xo + ro, top - ro, 90, 180), (-xo, bot)]
    pts += [(-xi, bot), *arc(ri, -xi + ri, ti - ri, 180, 90), *arc(ri, xi - ri, ti - ri, 90, 0), (xi, bot)]
    ob = geo.prism("rim", pts, "y", F - 12.0, F + 0.3, m["shell"], 2.0, 3)
    geo.cut(ob, [geo.box("s", (3.4, 14, 11), (s * 166.5, F - 9, Z1 - 45), None, 0) for s in (-1, 1)], m["dark"])
    return ob


def latches(m, arts):
    out = []
    for s in (-1, 1):
        x = s * W / 2
        hk = [(F - 4, Z1 - 37.5), (F - 21, Z1 - 37.5), (F - 21, Z1 - 45), (F - 19.6, Z1 - 45.6), (F - 17.2, Z1 - 41), (F - 4, Z1 - 41)]
        out.append(geo.prism("hook", hk, "x", s * 166.5 - 1.2, s * 166.5 + 1.2, m["steel"], 0.3, 1))
        yc, zc = F + 13.8, Z1 - 38.5
        # recessed track, then the slider with its thumb dish
        out.append(geo.prism("track", geo.rrect(13.6, 36, 3.2, 3, yc, zc), "x", x - s * 0.6, x + s * 0.06, m["dark"]))
        sl = geo.prism("slider", geo.rrect(12.4, 31, 3.0, 3, yc, zc - 2), "x", x - s * 0.4, x + s * 1.3, m["shell"], 0.5, 2)
        sp = [(9.6, 17, 4.6, 1.4), (9.4, 16.6, 4.5, 1.2), (6.6, 13, 3.2, 0.45)]
        geo.cut(sl, [geo.loft("dish", [geo.yz(geo.rrect(w, h, r, 4, yc, zc - 8), x + s * d) for w, h, r, d in sp], None)], m["shell"])
        out.append(sl)
        out += [geo.cylinder("dot", 0.55, x + s * 0.4, x + s * 0.8, "x", m["frame"], (yc - 1.7 + 3.4 * i, zc - 11.4 + 3.4 * j), 6) for i in range(2) for j in range(3)]
        out.append(mark(m, arts, "latch", 4.6, (x + s * 1.36, yc, zc + 7), (0, s, 0), (0, 0, 1)))
    return out


def knobs(m, arts):
    out, x = [], 149.4
    for z, icon, turn, size in ((Z0 + 86, "contrast", -8, 7.4), (Z0 + 50.5, "bright", -24, 5.7)):
        out.append(geo.cylinder("knobgap", 7.6, F - 0.04, F + 0.5, "y", m["black"], (x, z), 28))
        k = geo.cylinder("knob", 6.9, F - 1.5, F + 1, "y", m["shell"], (0, 0), 28, 0.5)
        # a grip bar left standing across a sunken disc
        half = [arc(5.9, 0, 0, a0, a0 + 152, 12) for a0 in (-76, 104)]
        for h in half:
            geo.cut(k, [geo.prism("s", h, "y", F - 3, F - 0.4, None)], m["shell"])
        geo.move(k, (x, 0, z), (0, turn, 0))
        out += [k, mark(m, arts, icon, size, (x, F - 0.06, z + 12.6))]
    return out


def block(m, arts):
    """Its back is a low roof: from the lid up to a ridge at the lid's end, then down to the level of the riser."""
    s, c = m["shell"], ports.circle
    ob = geo.prism("block", ROOF, "x", *BLOCK, s, 1.6, 3)
    # two low steps along the upper edge of its front
    step = [(-26, 16.2), (-21.0, 16.2), (-20.2, 17.1), (-20.2, 21.4), (-19.4, 22.3), (-19.4, 34), (-26, 34)]
    geo.cut(ob, [geo.prism("st", step, "x", -200, 100, None)], s)
    lamps = (("on", -57.2, "lamp_power"), ("disk", -35.4, "lamp_hd"), ("network", -13.6, "lamp_net"))
    geo.cut(ob, [ports.turned("cone", [(c(4.3, 24), -22), (c(4.0, 24), -21), (c(1.95, 24), -17.5)], None, x, -5.5, True, True) for _n, x, _c in lamps], s)
    out = [ob]
    for n, x, name in lamps:
        out += tag(name, ports.turned("led", [(c(1.9, 14), -17.4), (c(1.9, 14), -18.3), (c(1.1, 14), -18.9)], m["led_off"], x, -5.5, False, True))
        out.append(mark(m, arts, "t_" + n, 2.65, (x, -21.06, 1.7)))
    return out


def lid(m, arts, angle=OPEN):
    """(parts, screen): everything that turns on the hinge."""
    out = [*shells(m), rim(m), *latches(m, arts), *knobs(m, arts), *block(m, arts)]
    out += [geo.box("lvent", (16, 0.4, 1.4), (-154 + 22 * i, F + 0.12, Z1 - 14.2), m["black"], 0) for i in range(15)]
    out.append(wide(m, arts, "sony", 29.5, (0, F - 0.06, Z0 + 25.5)))
    # the print on the outside reads from the front when the lid is shut, so it is upside down when it stands open
    out.append(wide(m, arts, "sony", 43, (2.0, B + 0.06, 246.7), (1, 0, 0), (0, 0, -1)))
    out.append(geo.box("fill_lcd", (300, 4, 200), (0, -12, OZ - 100), m["black"], 0))
    screen, edge = geo.crt_glass(OPENING[0] + 4, OPENING[1] + 4, 0, F + 6.0, OZ, LCD, m["screen"], m["edge"])
    out.append(edge)
    for p in [*out, screen]:
        geo.move(p, HINGE, (angle, 0, 0))
    return out, screen
