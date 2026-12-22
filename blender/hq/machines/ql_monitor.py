"""The QL monitor ("sinclair VISION QL"), from the one open photo of it. A camera was fitted to nine
corners of the cabinet: every proportion below comes from that (about 1 % of the picture), the scale
from the assumption of a 12 inch tube. Rear and underside are not visible anywhere: ESTIMATE.
Built round the middle of the front frame, y back, and leaned back afterwards on its sloping underside."""

import math

import geo
from machines.bbc_cub import loop
from machines.ql_case import bx
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

MW, MH, MD = 330.0, 266.0, 288.0
LEAN = 13.6  # degrees, the slope of the underside
CZ, RADIUS, APEX = 8.0, 500.0, 9.0  # middle of the tube
GLASS, RASTER = (258.0, 188.0), (218.0, 163.5)
LEADS = ((92.0, 0.0), (112.0, -38.0))  # exits of the picture and mains leads: x, z


def glass_y(x, z):
    return geo.tube_y(x, z, 0, APEX, RADIUS)


def cabinet(m):
    def lp(hw, zt, zb, y, r=4.0):
        return geo.xz(geo.rrect(2 * hw, zt - zb, r, 3, 0, (zt + zb) / 2), y)

    seam = 48.0
    front = geo.loft("cabfront", [lp(163.2, 134.2, -133, 7.4), lp(164.6, 135.6, -134, 8.4), lp(163.6, 138, -138.5, seam)], m["case"], False, False)
    body = geo.loft("cabinet", [lp(163.2, 137.6, -138.1, seam + 0.1), lp(163.6, 138.0, -138.5, seam + 0.5), lp(151.4, 150.2, -80.0, MD - 1.2), lp(150.2, 149.0, -78.8, MD)], m["case"], False, True)
    slats = [bx(x0 + i * 7.75, x0 + i * 7.75 + 3.0, 242, MD + 5, 137, 160) for x0 in (-126, 13.5) for i in range(14)]
    geo.cut(body, slats, m["void"])
    p = [front, body, geo.prism("seam", geo.rrect(326.0, 274, 4, 3, 0, 0), "y", seam - 0.5, seam + 0.6, m["void"])]
    for s in (-1, 1):  # sunk screw at the joint of the two shells
        x = 163.3 * s
        p.append(geo.cylinder("cup", 5.2, *sorted((x - s * 4, x - s * 0.2)), "x", m["black"], (seam + 7.0, 86), 18, 0.4))
        p.append(geo.cylinder("screw", 3.4, *sorted((x - s * 4, x + s * 0.1)), "x", m["steel"], (seam + 7.0, 86), 14, 0.5))
        for y in (62, 268):
            z = -138.5 + (y - seam) * math.tan(math.radians(LEAN))
            p.append(geo.cylinder("foot", 8, z - 4, z + 3, "z", m["rubber"], (s * 118, y), 16, 0.6))
    return p


def front(m, arts):
    f = m["case"]

    def r(w, h, rad, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, rad, 4, 0, cz), y)

    # frame, step, field, funnel to the mask
    rings = [r(328, 264, 4, 7.6), r(MW, MH, 5, 5.6), r(MW, MH, 5, 1.0), r(MW - 0.6, MH - 0.6, 4.7, 0.3), r(MW - 2, MH - 2, 4, 0), r(309, 250, 1.6, 0, -4), r(308, 249, 1.2, 0.8, -4), r(308, 249, 1.2, 3.2, -4)]
    rings += [r(277, 192, 1.6, 3.2, 11.5), r(275, 190, 2, 4.0, 11.5), r(258, 181, 6, 21, 8.4)]
    frame = geo.loft("frame", rings, f, False, False)
    geo.shade(frame, math.radians(28))
    lip = lambda q: lambda x, z: glass_y(x, z) + q  # noqa: E731
    mask = [loop(260, 183, 14, 20.5, 8.4, 0, 6, 6), loop(253, 180, 15, lambda x, z: max(20.5, glass_y(x, z) - 1.0), CZ, 1.0, 6, 6), loop(245, 174, 14, lip(-2.4), CZ, 2.0, 6, 6), loop(241, 170, 13, lip(-2.0), CZ, 2.2, 6, 6),
            loop(239, 168, 12, lip(0.8), CZ, 2.2, 6, 6)]  # fmt: skip
    ring = geo.loft("surround", mask, m["black"], False, False)
    geo.shade(ring, math.radians(50))
    p = [frame, ring, *controls(m, arts)]
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"])
    return [*p, edge], screen


def controls(m, arts):
    """Shelf under the picture, four flaps, two knobs, the push button and the lettering."""
    p = [bx(-153.6, 153.6, -0.6, 4, -106.5, -102.6, m["black"], 0.4, "shelf", 1)]
    for a, b in ((-153.6, 42.2), (43.0, 86.2), (87.0, 129.4), (130.2, 153.6)):
        p.append(bx(a, b, 1.0, 5, -127.6, -107.2, m["case"], 0.5, "flap", 1))
    for x0, x1, z in ((-123, -96, 116.5), (91, 114, 116.5), (-128, -101, -105.8), (84, 108, -105.8)):  # catches of a filter
        p.append(bx(x0, x1, -0.2, 4, z, z + 4.6, m["black"], 0.4, "catch", 1))
        p.append(bx(x1 - 4, x1, -1.4, 3, z - 1.6, z + 1.6, m["black"], 0.3, "catch", 1))
    for x in (54.0, 98.0):
        n = 40
        c = lambda q, y, x=x, n=n: geo.xz([(x + (q - (0.35 if i % 2 and q > 5.9 else 0)) * math.cos(2 * math.pi * i / n), -116.8 + (q - (0.35 if i % 2 and q > 5.9 else 0)) * math.sin(2 * math.pi * i / n)) for i in range(n)], y)  # noqa: E731
        k = geo.loft("knob", [c(6.4, 0.9), c(6.4, -9.4), c(5.6, -10.4), c(5.0, -10.4), c(4.8, -10.0)], m["soft"], False, True)
        geo.shade(k, math.radians(25))
        p.append(k)
    f = 0.93
    p.append(mark(m, arts, "monlogo", arts["h"]["monlogo"], (-122.0, f, -115.2)))
    p.append(mark(m, arts, "vision", 9.4, (-97.0, f, -116.6)))
    p.append(mark(m, arts, "BRIGHT", 2.0, (74.0, f, -112.6)))
    p.append(mark(m, arts, "onoff", 7.4, (109.2, f, -115.4)))
    p.append(mark(m, arts, "MPOWER", 2.2, (120.0, f, -112.4)))
    p.append(bx(114.6, 125.4, 0.2, 4, -122.4, -116.6, m["black"], 0.5, "button", 2))
    return p


def rear(m):
    p = []
    for x, z in LEADS:
        p.append(geo.cylinder("grommet", 6.0, MD - 1, MD + 3.4, "y", m["black"], (x, z), 18, 0.8))
    return p


def stand(p):
    """Lean back until the underside lies flat; the lowest point of the feet comes to z = 0, the frame's
    lower edge to y = 0."""
    for o in p:
        geo.move(o, (0, 0, 0), (-LEAN, 0, 0))
    a = math.radians(LEAN)
    low = min(q.co.z for o in p if o.name.startswith("foot") for q in o.data.vertices)
    for o in p:
        geo.move(o, (0, MH / 2 * math.sin(a), -low))
    return low


def lead_ends(low):
    """Where the leads leave the rear, in the monitor's own frame on the desk."""
    a = math.radians(-LEAN)
    out = []
    for x, z in LEADS:
        y = MD + 3
        out.append((x, y * math.cos(a) - z * math.sin(a) + MH / 2 * math.sin(-a), y * math.sin(a) + z * math.cos(a) - low))
    return out


def monitor(m, arts):
    f, screen = front(m, arts)
    p = [*cabinet(m), *f, *rear(m)]
    low = stand([*p, screen])
    return p, screen, lead_ends(low)


def far(m):
    def lp(hw, zt, zb, y):
        return geo.xz([(-hw, zb), (hw, zb), (hw, zt), (-hw, zt)], y)

    # the funnel's floor lies close behind the glass
    r = [lp(138, 107, -84, 4), lp(160, 128, -128, 0), lp(165, 135, -134, 1), lp(163.6, 138, -138.5, 48), lp(151, 150, -80, MD)]
    face = geo.loft("f", [lp(131, 103, -87, 32), *r], m["case"])
    p = [face, geo.box("foot", (240, 1, 4), (0, 62, -138.5 - 4 + 14 * math.tan(math.radians(LEAN))), m["case"], 0)]
    stand(p)
    return p
