"""Mouldings of the 19-inch monitor of the Apollo DN10000: the front with its grey mask and controls, the deep head that steps down to a
smaller rear part, the drum under it and the slab it stands on.

Frame: origin on the desk under the middle of the slab, front -Y, millimetres. Everything but the slab is built level and then leaned back
by TILT about the axis of the drum, as all photos have it; leaned back it meets the maker's 475 x 485 x 490 mm (height, width, depth).
Sources: dn10000_mon.sources.md."""

import math

import geo
import ports

from machines.dim8100_live import tag

TILT = 12.0
W = 485.0
F, Z0, Z1 = -190.0, 64.6, 454.6  # level: front face, lower and upper edge of the front
SEAM, STEP, REAR = F + 45.0, F + 190.0, F + 430.0
HALF = W / 2
AXIS = (0.0, F + 130.3, Z0 + 127.4)  # middle of the drum
DRUM = 167.9
MIDZ = Z0 + 199.0
MASK, GLASS, RASTER = (446.0, 322.0), (390.0, 296.0), (356.0, 278.0)
RADIUS, APEX = 1500.0, F + 5.0
REAR_BOX = (200.0, 208.0, Z0 + 42.0, Z0 + 338.0)  # half width at its front and rear, lower and upper edge at its front
SLAB = (330.0, 298.0, 28.0, F + 30.0)  # width, depth, thickness, its front edge
STRIP = (176.0, 164.0, 20.0)  # control strip under the front: half width above and below, height
SCREWS = [(s * 219.0, z) for s in (-1, 1) for z in (Z0 + 62, Z0 + 302)]
CORD, INLET = (-96.0, Z0 + 96.0), (92.0, Z0 + 96.0)  # rear: captive video lead, mains (ESTIMATE)
BADGE = (-186.5, Z0 + 21.0, 39.0, 13.5)


def lean(obs):
    for ob in obs:
        geo.move(ob, rot=(-TILT, 0, 0), about=AXIS)
    return obs


def leaned(x, y, z):
    """Where a point of the level head comes to lie."""
    a = math.radians(TILT)
    b, c = y - AXIS[1], z - AXIS[2]
    return x, AXIS[1] + b * math.cos(a) + c * math.sin(a), AXIS[2] - b * math.sin(a) + c * math.cos(a)


def ring(half, z0, z1, r, y, seg=5):
    return geo.xz(geo.rrect(2 * half, z1 - z0, r, seg, 0, (z0 + z1) / 2), y)


def rise(y):
    """The bottom of the head climbs a little to the rear."""
    return Z0 + 9.0 * max(0.0, y - F) / 190.0


def frame(m):
    w, h = MASK

    def hole(q, y, r):
        return geo.xz(geo.rrect(w + 2 * q, h + 2 * q, r, 5, 0, MIDZ), y)

    loops = [ring(HALF - 3, rise(SEAM) + 3, Z1 - 3, 13, SEAM), ring(HALF, rise(SEAM), Z1, 16, SEAM)]
    for i in range(6):
        q = 7.0 * (1 - math.cos(math.pi / 2 * i / 5))
        y = F + 7.0 * (1 - math.sin(math.pi / 2 * i / 5))
        loops.append(ring(HALF - 1.0 - q, rise(y) + q, Z1 - 0.5 - q, 16 - q * 0.5, y))
    loops += [hole(1.0, F, 5.0), hole(0.2, F + 0.8, 4.4), hole(0.2, F + 9, 4.4)]
    ob = geo.loft("frame", loops, m["paint"], False, False)
    geo.shade(ob, math.radians(24))
    return ob


def mask(m):
    """Grey surround: almost flat, then a short lip down to the curved glass."""

    def flat(w, h, r, y):
        return geo.xz(geo.rrect_n(w, h, r, 4, 8, 0, MIDZ), y)

    def on_tube(w, h, r, lift):
        pts = geo.rrect_n(w, h, r, 4, 8, 0, MIDZ)
        return [geo.Vector((x, geo.tube_y(x, z, MIDZ, APEX, RADIUS) + lift, z)) for x, z in pts]

    (w, h), (a, b) = MASK, GLASS
    loops = [
        flat(w, h, 4.2, F + 9),
        flat(w, h, 4.2, F + 2.0),
        flat(w - 1.4, h - 1.4, 4, F + 1.4),
        flat(a + 7, b + 7, 9, F + 6.0),
    ]
    loops += [on_tube(a - 1, b - 1, 8, -1.2), on_tube(a - 2, b - 2, 8, 3.0)]
    ob = geo.loft("mask", loops, m["mask"], False, False)
    geo.shade(ob, math.radians(28))
    return ob


def controls(m, arts):
    """Dark name plate, the strip under the front with its key and three small marks."""
    x, z, w, h = BADGE
    up, right = (0, 0, 1), (1, 0, 0)
    out = [geo.box("badge", (w + 1, 1.2, h + 1), (x, F - 0.1, z - h / 2 - 0.5), m["dark"], 0.5, 1)]
    out.append(geo.decal("badge_print", w, h, (x, F - 0.75, z), right, up, m["print"], arts["badge"][0]))
    a, b, h = STRIP
    y0 = F + 9.0
    side = [(a, Z0 + 2), (b, Z0 - h), (-b, Z0 - h), (-a, Z0 + 2)]
    out.append(geo.prism("strip", side, "y", y0, F + 60, m["paint"], 1.2, 2))
    out.append(geo.box("strip_shade", (2 * a - 4, 14, 2.4), (0, F + 16.2, Z0 - 0.6), m["dark"], 0))
    out.append(geo.box("key_well", (27, 1, 9.4), (134, y0 - 0.2, Z0 - 14.7), m["dark"], 0.3, 1))
    out += tag("button_power", geo.box("power_key", (25, 5, 7.4), (134, y0 - 1.6, Z0 - 13.7), m["paint"], 1.2, 2))
    for q in (-8.0, 34.0, 78.0):
        out.append(geo.box("strip_mark", (5.0, 0.4, 2.0), (q, y0 - 0.1, Z0 - 16.5), m["dark"], 0))
    return out


def drum(m):
    """Body with a round underside in which the head tilts."""
    y0, y1 = F + 31.0, F + 276.0

    def low(y):
        return AXIS[2] - math.sqrt(max(1.0, DRUM**2 - (y - AXIS[1]) ** 2))

    n = 18
    under = [(y0 + (y1 - y0) * i / n, low(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
    outline = [*under, (y1, under[-1][1] + 6), (y0, Z0 + 3)]
    b = STRIP[1]
    ob = geo.prism("drum", outline, "x", -b, b, m["paint"], 3.0, 2)
    geo.shade(ob, math.radians(30))
    return ob


def cover(m):
    """Deep head, a hollow curved shoulder, the smaller rear part."""
    b0, b1, low, top = REAR_BOX
    loops = [ring(HALF - 0.8, rise(y) + 0.6, Z1 - 0.8 - k, 16, y) for y, k in ((SEAM + 0.9, 0), (STEP - 6, 3))]
    for q, y in ((1.8, STEP - 1.8), (6.0, STEP)):
        loops.append(ring(HALF - 0.8 - q, rise(y) + 0.6 + q * 0.6, Z1 - 3.8 - q, 16 - q * 0.4, y))
    x0, z0, z1 = HALF - 24, rise(STEP) + 12, Z1 - 26
    loops.append(ring(x0, z0, z1, 15, STEP + 1.5))
    for i in range(1, 6):  # hollow from the shoulder to the rear part
        a = math.pi / 2 * i / 5
        s, t = math.sin(a), 1 - math.cos(a)
        loops.append(ring(x0 + (b0 - x0) * s, z0 + (low - z0) * s, z1 + (top - z1) * s, 15, STEP + 1.5 + 24 * t))
    end = (b0 * 2 - b1, low + 22, top - 14)
    for q, y in ((0, REAR - 6), (1.8, REAR - 1.8), (6, REAR)):
        loops.append(ring(end[0] - q, end[1] + q, end[2] - q, 14 - q * 0.6, y))
    ob = geo.loft("cover", loops, m["paint"], False, True)
    # ESTIMATE: slots in the top of the rear part, no photo shows its top or its rear
    cut = [geo.box("c", (3.2, 120, 40), (x, STEP + 130, top - 22), None, 0) for x in range(-150, 151, 12)]
    cut.append(geo.prism("c", geo.rrect(250, 44, 4, 3, 0, CORD[1]), "y", REAR - 7, REAR + 9, None))
    geo.cut(ob, cut, m["dark"])
    geo.shade(ob, math.radians(26))
    seam = [ring(HALF - 2.6, rise(y) + 2.6, Z1 - 2.6, 14, y) for y in (SEAM - 2, SEAM + 3)]
    return [ob, geo.loft("seam", seam, m["dark"], False, False)]


def rear(m, arts):
    """Outlet of the captive video lead and the mains socket in a sunk field."""
    y = REAR - 6.8
    out = [geo.box("rear_panel", (248, 1, 42), (0, y - 0.4, CORD[1] - 21), m["mask"], 0)]
    x, z = CORD
    st = [(9.5, y), (9.5, y + 5), (7.4, y + 6), (6.2, y + 20), (4.6, y + 24)]
    out.append(ports.turned("gland", [(ports.circle(r, 14), q) for r, q in st], m["void"], x, z, False, True))
    x, z = INLET
    o, i = ports.iec_outline(28, 20.6, 5.2, down=False), ports.iec_outline(24.2, 16.8, 4.6, down=False)
    out.append(ports.turned("inlet", [(o, y), (o, y + 2), (i, y + 2), (i, y + 0.6)], m["void"], x, z, False, True))
    out += ports.blades(m, x, z, y + 1, down=False)
    for x, z in SCREWS:
        out += ports.screw(m, arts, x, z, STEP - 0.4, 4.2, 1.8)
    return out


def foot(m):
    w, d, h, y0 = SLAB
    c = y0 + d / 2
    loops = [
        geo.xy(geo.rrect(w - 2 * q, d - 2 * q, max(12 - q, 2), 4, 0, c), z)
        for q, z in ((1, 2), (0, 3), (0, h - 3), (1, h - 1), (3.4, h))
    ]
    ob = geo.loft("slab", loops, m["paint"])
    geo.shade(ob, math.radians(40))
    out = [ob]
    prof = ((94, h - 1), (94, h + 5), (90, h + 9), (78, h + 12))
    n = 40
    rings = [
        geo.xy([(r * math.cos(math.tau * i / n), AXIS[1] + r * math.sin(math.tau * i / n)) for i in range(n)], z)
        for r, z in prof
    ]
    neck = geo.loft("neck", rings, m["paint"], False, True)
    geo.shade(neck, math.radians(40))
    out.append(neck)
    out += [
        geo.cylinder("pad", 9, 0, 2.6, "z", m["void"], (s * (w / 2 - 22), y), 12)
        for s in (-1, 1)
        for y in (y0 + 22, y0 + d - 22)
    ]
    return out


def far(paint, grey):
    b0, _b1, low, top = REAR_BOX
    outer = [
        ring(HALF, Z0, Z1, 10, F, 1),
        ring(HALF, rise(STEP), Z1 - 3, 10, STEP, 1),
        ring(b0, low, top, 10, STEP + 24, 1),
        ring(b0 - 8, low + 22, top - 14, 10, REAR, 1),
    ]
    hole = geo.xz(geo.rrect(*MASK, 4, 1, 0, MIDZ), F)
    head = [geo.loft("f", [hole, *outer], paint, False, True)]
    inner = [
        geo.Vector((x, geo.tube_y(x, z, MIDZ, APEX, RADIUS) - 0.6, z)) for x, z in geo.rrect_n(*GLASS, 6, 1, 4, 0, MIDZ)
    ]
    head.append(geo.loft("f", [geo.xz(geo.rrect_n(*MASK, 4, 1, 4, 0, MIDZ), F + 0.6), inner], grey, False, False))
    arc = [
        (F + 9, Z0),
        (F + 9, Z0 - 20),
        (F + 60, Z0 - 6),
        (F + 110, 40),
        (AXIS[1], 25),
        (F + 256, 40),
        (F + 292, Z0 + 22),
    ]
    head.append(geo.prism("f", arc, "x", -STRIP[1], STRIP[1], paint))
    lean(head)
    w, d, h, y0 = SLAB
    return [*head, geo.box("f", (w, d, h), (0, y0 + d / 2, 0), paint, 0)]
