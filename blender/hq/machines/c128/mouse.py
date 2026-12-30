"""Commodore 1351 mouse and the set's leads.

SECONDARY  mouse 67 W x 25 H mm (Computer History Museum catalogue: 2.625 x 1 in); length 112 mm from
           the same record, less the strain relief. SCALED: plateau, buttons, underside, plug.
"""

import math

import commodore as cbm
import geo
from machines.c128 import ports as cp
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

L2 = 54.5


def mouse(m, arts):
    """Lead at +y. Shell of two halves; the top is one flat plateau with long slopes on three sides."""
    k, p = m["case"], []

    def lp(w, y0, y1, r, z):
        return geo.xy(geo.rrect(w, y1 - y0, r, 5, 0, (y0 + y1) / 2), z)

    # lower half: a raised plinth runs out to the lead end and stops 6 mm short of the other three edges
    under = geo.loft("under", [lp(60.4, -L2 + 5.6, L2 - 1.4, 3, 1.2), lp(61.2, -L2 + 5.0, L2 - 1.0, 3.4, 1.8), lp(62.6, -L2 + 3.6, L2 - 0.6, 4, 4.4), lp(65.4, -L2 + 0.8, L2 - 0.6, 6.4, 4.6), lp(67, -L2, L2, 7, 5.6), lp(67, -L2, L2, 7, 7.0)], k)
    by = -15.4
    geo.cut(under, [geo.cylinder("h", 8.3, 0, 5, "z", None, (0, by), 28), *(geo.cylinder("h", 3.5, 0, 5.2, "z", None, (s * 12.6, L2 - 4.7), 16) for s in (-1, 1))], k)
    p.append(under)
    for s in (-1, 1):
        p.append(geo.cylinder("mscrew", 2.7, 4.6, 5.4, "z", m["steelgrey"], (s * 12.6, L2 - 4.7), 12))
    p.append(geo.loft("seam", [lp(65.6, -L2 + 0.7, L2 - 0.7, 6.4, 6), lp(65.6, -L2 + 0.7, L2 - 0.7, 6.4, 8.4)], m["seam"], False, False))
    top = geo.loft("top", [lp(67, -L2, L2, 7, 7.5), lp(67, -L2, L2, 7, 10.6), lp(66, -L2 + 0.5, L2 - 0.5, 6.6, 11.4), lp(41.4, -L2 + 28.0, L2 - 11.4, 2.6, 24.0), lp(39.2, -L2 + 29.2, L2 - 12.4, 1.8, 24.9)], k)
    for s in (-1, 1):
        x, y = s * 11.9, L2 - 26.0
        geo.cut(top, [geo.prism("w", geo.rrect(15.3, 25.2, 1.0, 2, x, y), "z", 14, 40, None)], m["void"])
        b = [(L2 - 38.0, 14), (L2 - 38.0, 25.3), (L2 - 37.2, 26.0), (L2 - 16.6, 26.0), (L2 - 14.6, 25.0), (L2 - 13.9, 14)]
        p.append(geo.prism("button", b, "x", x - 7.2, x + 7.2, m["taupe"], 0.6, 2))
    geo.shade(top, math.radians(28))
    p.append(top)
    for x, y in ((-20.3, 35.1), (20.3, 35.1), (-21, -38.6), (21, -38.6)):
        p.append(geo.cylinder("padrim", 6.9, 0.8, 1.6, "z", k, (x, y), 15))
        p.append(geo.cylinder("pad", 6.1, 0, 1.6, "z", m["foot"], (x, y), 15))
    p.append(cbm.plate(m, arts, "mouselabel", 51, 15, (0, 19.4, 1.14), (-1, 0, 0), (0, 1, 0)))
    p.append(mark(m, arts, "mousecover", 48.0, (0, -13.4, 1.12), (-1, 0, 0), (0, 1, 0)))
    p.append(geo.cylinder("ballwell", 8.4, 4.9, 5.2, "z", m["void"], (0, by), 16))
    p.append(geo.loft("ball", [geo.xy([(r * math.cos(math.tau * i / 18), by + r * math.sin(math.tau * i / 18)) for i in range(18)], z) for r, z in ((7.9, 4.9), (7.2, 3.0), (5.6, 1.4), (3.2, 0.5), (0.6, 0.15))], m["foot"], False, True))
    r = cp.relief(k, L2 - 1, 14, 5.4, 3.4, 5)
    return p + cp.put(r, (0, 0, 10.2))


def plug1351(m):
    """Its DE-9 plug on a socket whose mating edge is at y = 0: square front end, softly tapered rear,
    a domed field of seven ribs on top, ringed strain relief. Returns (parts, y where the lead starts)."""
    k = m["case"]
    p = [geo.loft("skirt", [geo.xz(cp.dee(18.2, 9.9), y) for y in (-4.0, 4.0)], m["steel"], False, False)]
    w, h = 33.0, 15.6
    rows = [geo.xz(geo.rrect(a, b, 1.6, 2), y) for a, b, y in ((w - 1.6, h - 1.6, 2.4), (w, h, 3.2), (w, h, 28.6), (w - 1.6, h - 0.5, 30.6), (w - 5.5, h - 1.6, 32.0), (w - 11, h - 3, 32.6))]
    body = geo.loft("hood", rows, k)
    p.append(body)
    for i in range(7):
        y = 7.4 + i * 2.75
        half = 12.6 if i < 5 else (11.4, 8.8)[i - 5]
        p.append(geo.prism("rib", [(y - 0.8, h / 2 - 0.1), (y - 0.5, h / 2 + 0.7), (y + 0.5, h / 2 + 0.7), (y + 0.8, h / 2 - 0.1)], "x", -half, half, k))
    p += cp.relief(k, 32.2, 22, 5.6, 3.6, 7)
    return p, 54.2


def _lead(name, pts, r, mat, n, _):
    """geo.tube on an evened path: bends of steady curvature, points close together only where the lead turns."""
    p = [Vector(q) for q in pts]
    fine = []
    for a, b in zip(p, p[1:], strict=False):
        c = max(1, round((b - a).length / 1.5))
        fine += [a + (b - a) * i / c for i in range(c)]
    fine.append(p[-1])
    for _ in range(90):  # the first and last few millimetres stay straight in their plugs
        fine = [*fine[:3], *[(fine[i - 1] + fine[i] * 2 + fine[i + 1]) / 4 for i in range(3, len(fine) - 3)], *fine[-3:]]
    out, way = [fine[0]], fine[1] - fine[0]
    for i in range(1, len(fine) - 1):
        step = fine[i + 1] - fine[i]
        if step.angle(way) > 0.13 or (fine[i] - out[-1]).length > 60:
            out.append(fine[i])
            way = step
    return geo.tube(name, [*out, fine[-1]], r, mat, n, 1)


def cables(m, c, mon, drv, mou, yaw):
    """Serial bus, RGBI, mouse and the first stretch of three power leads. c, mon, drv, mou: places on the desk."""
    from machines.c128 import case as cc
    from machines.shared import c1571
    from machines.shared import commodore_1902 as c19

    p = []
    rear = c[1] + cc.REAR
    # serial bus: 6-pin DIN at both ends
    x, z = c[0] + cp.SERIAL[0], cp.SERIAL[1]
    dx, dz = drv[0] + c1571.SERIAL[0][0], c1571.SERIAL[0][1]
    dy = drv[1] + c1571.B
    p += cbm.din_plug({**m, "cable": m["plug"]}, x, rear - 2.3, z) + cbm.din_plug({**m, "cable": m["plug"]}, dx, dy, dz)
    p.append(_lead("serial", [(x, rear + 30, z), (x + 3, rear + 38, 14), (x + 36, rear + 46, 3.2), (c[0] + 150, rear + 46, 3.2), (c[0] + 190, rear + 66, 3.2), (c[0] + 206, rear + 110, 3.2), (c[0] + 208, dy - 40, 3.2),
                                 (c[0] + 236, dy + 30, 10.4), (drv[0] - 70, dy + 62, 3.4), (dx - 40, dy + 78, 3.2), (dx - 4, dy + 60, 11), (dx, dy + 40, dz - 1), (dx, dy + 30, dz)], 3.0, m["plug"], 7, 4))  # fmt: skip
    # RGBI: DE-9 at the computer, 8-pin DIN at socket 1 of the monitor
    x, z = c[0] + cp.RGBI[0], cp.RGBI[1]
    q, end = cp.de9_hood(m, m["plug"])
    y0 = rear - 7.2 + 5.9
    p += cp.put(q, (x, y0, z))
    p += cp.put(cp.relief(m["plug"], end - 1, 11, 4.8, 3.8, 4), (x, y0, z))
    mx, mz, my = mon[0] + c19.RGBI[0], c19.RGBI[1], mon[1] + c19.D - 10.4
    p += cbm.din_plug({**m, "cable": m["plug"]}, mx, my, mz)
    s = y0 + end + 9
    left = mon[0] - c19.W / 2
    p.append(_lead("rgbi", [(x, s, z), (x - 2, s + 8, z - 4), (x - 30, s + 14, 4), (left - 26, s + 40, 3.6), (left - 28, my - 60, 3.6), (left + 20, my + 74, 3.6), (mx - 30, my + 84, 8), (mx - 2, my + 58, mz - 12),
                               (mx, my + 38, mz), (mx, my + 30, mz)], 3.6, m["plug"], 7, 6))  # fmt: skip
    # mouse in control port 1
    q, end = plug1351(m)
    px = c[0] + cc.PANEL - 0.6
    y, z = c[1] + cp.PORT1, cp.DEZ
    p += cp.turn(q, y, z, px)
    th = math.radians(yaw)
    tip = (mou[0] - math.sin(th) * (L2 + 12), mou[1] + math.cos(th) * (L2 + 12))
    # one open loop: out to the right, over behind the mouse, back down into its nose
    s0, c0 = math.sin(th), math.cos(th)
    p.append(_lead("mlead", [(px + end - 3, y, z), (px + end + 5, y + 1, z - 1), (px + end + 19, y + 11, 6), (px + end + 28, y + 34, 2.4), (px + end + 46, y + 60, 2.4), (tip[0] - 6, tip[1] + 62, 2.4), (tip[0] + 8 - s0 * 40, tip[1] + 40, 2.4),
                                (tip[0] - s0 * 14, tip[1] + c0 * 14, 7), (tip[0] - s0 * 3, tip[1] + c0 * 3, 10), (tip[0] + s0 * 4, tip[1] - c0 * 4, 10.2)], 2.3, m["case"], 7, 5))  # fmt: skip
    # power: square plug of the computer's supply, moulded mains plug of the drive, the monitor's fixed lead
    y, z, px = c[1] + 122.6, 18.8, c[0] + cc.PANEL - 1.2
    pw = [geo.box("pplug", (15.6, 7, 15.0), (0, 1, -7.5), m["black"], 0.6, 1), geo.loft("pgrip", [geo.xz(geo.rrect(a, b, 2, 3), q) for a, b, q in ((18.6, 18, 3.4), (19.4, 18.8, 4.4), (19.4, 18.8, 24), (12, 12, 31))], m["black"])]
    pw += cp.relief(m["black"], 30, 12, 5.0, 4.0, 4)
    p += cp.turn(pw, y, z, px)
    p.append(_lead("pc", [(px + 40, y, z), (px + 47, y + 5, z - 3), (px + 50, y + 40, 4), (px + 46, y + 100, 3.6), (px + 42, dy - 110, 3.6), (px + 44, dy - 28, 3.4), (px + 44, dy + 40, 3.4), (px + 48, dy + 150, 3.6)], 3.4, m["black"], 7, 3))
    ix, iz = drv[0] + 75.8, 48.0
    p.append(geo.box("iecplug", (24.4, 20, 15.0), (ix, dy + 10, iz - 7.5), m["black"], 1.6, 2))
    p.append(geo.box("iecgrip", (27, 20, 18), (ix, dy + 14, iz - 9), m["black"], 2.4, 2))
    p += cp.put(cp.relief(m["black"], 23, 18, 5.6, 4.4, 5), (ix, dy, iz))
    p.append(_lead("mains", [(ix, dy + 38, iz), (ix + 1, dy + 52, iz - 4), (ix + 6, dy + 78, 20), (ix + 10, dy + 100, 4), (ix + 12, dy + 170, 3.8)], 3.6, m["black"], 7, 4))
    cx, cy, cz = mon[0] + c19.CORD[0], mon[1] + c19.CORD[1], c19.CORD[2]
    p.append(_lead("mainsm", [(cx, cy - 4, cz), (cx, cy + 14, cz - 2), (cx + 4, cy + 36, 16), (cx + 8, cy + 56, 4), (cx + 10, cy + 110, 3.8)], 3.6, m["black"], 7, 4))
    for o in p:
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("serial", "rgbi", "mlead", "pc", "mains", "mainsm", "plug") else 32))
    return p


def far(m):
    def lp(w, y0, y1, z):
        return geo.xy(geo.rrect(w, y1 - y0, 3, 1, 0, (y0 + y1) / 2), z)

    return [geo.loft("f", [lp(66, -L2, L2, 1), lp(67, -L2, L2, 11), lp(40, -L2 + 29, L2 - 12, 25)], m["case"])]
