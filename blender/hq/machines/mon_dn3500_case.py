"""Mouldings of the Apollo 15-inch colour monitor: the front with its blue-grey frame and controls, the cover behind it that steps down
towards the rear, the tilt-swivel foot. Sizes and frame: mon_dn3500_dim. Sources: mon_dn3500.sources.md."""

import math

import geo
import ports
from parts import mark

from machines import mon_dn3500_dim as dim
from machines.dim8100_live import tag

F, SEAM, REAR = dim.FRONT, dim.FRONT + dim.FRAME, dim.REAR
Z0, Z1, HALF = dim.Z0, dim.H, dim.W / 2
WALL = 3.0
BEVEL = (1.5, 8.0, 1.5)  # the frame widens to the rear by this much: sides, top, bottom
VENTS = (190.0, 236.0, 262.0, 8)  # y from, y to, lowest slot, how many
BOSS = [(sx * x, z) for sx in (-1, 1) for x, z in ((148.0, 318.0), (148.0, 134.0))]  # the screws of the cover
TRAY = (152.0, F + 22.0, 60.0)  # half width, front, rear
GLASS = (324.0, 244.0)


def ring(half, z0, z1, r, y, seg=4):
    return geo.xz(geo.rrect(2 * half, z1 - z0, r, seg, 0, (z0 + z1) / 2), y)


def profile(y):
    """Half width, lower and upper edge of the cover at the depth y."""
    t = (y - SEAM) / (REAR - SEAM)
    half = HALF - 1.5 + t * (dim.REAR_W / 2 - HALF + 1.5)
    top = Z1 - 0.6
    if y > dim.TOP_FLAT:
        top -= 51.0 * min(1.0, (y - dim.TOP_FLAT) / (dim.TOP_LOW - dim.TOP_FLAT))
    if y > dim.TOP_LOW:
        top += (dim.REAR_Z[1] - Z1 + 51.6) * (y - dim.TOP_LOW) / (REAR - dim.TOP_LOW)
    return half, Z0 + 0.6 + t * (dim.REAR_Z[0] - Z0), top


def frame(m):
    """Front moulding: a flat face whose sides slope outwards to the seam, open for the blue-grey frame."""
    s, t, b = BEVEL
    w, h = dim.BEZEL

    def outer(q, y, r, lift=0.0):
        k = (SEAM - y) / dim.FRAME
        return ring(HALF - s * k - q, Z0 + b * k + q - lift, Z1 - t * k - q, r, y)

    def hole(q, y, r):
        return geo.xz(geo.rrect(w + 2 * q, h + 2 * q, r, 4, 0, dim.MIDZ), y)

    e = 3.2
    loops = [outer(WALL, SEAM, 7.0), outer(0, SEAM, 9.0)]
    for i in range(5):  # rounded front edge
        a = math.pi / 2 * i / 4
        loops.append(outer(e * (1 - math.cos(a)), F + e * (1 - math.sin(a)), 9.0 - e * (1 - math.cos(a)) * 0.6))
    loops += [hole(0.5, F, 9.0), hole(0.2, F + 0.4, 8.7), hole(0.2, F + 7.0, 8.7), hole(4.0, F + 7.0, 11.0)]
    ob = geo.loft("frame", loops, m["paint"], False, False)
    geo.shade(ob, math.radians(24))
    if not m.get("shell"):
        return [ob]
    y = F + 7.2  # opened: the bare plastic inside
    inner = [outer(WALL, SEAM, 7.0), outer(WALL, y, 7.0), hole(4.0, y, 11.0)]
    return [ob, geo.loft("frame_in", inner, m["shell"], False, False)]


def mask(m):
    """The blue-grey frame round the glass: a narrow flat edge, then a slope down to the curved tube."""
    (w, h), (a, b), (c, d) = dim.BEZEL, dim.MOUTH, dim.INNER

    def flat(w, h, r, y):
        return geo.xz(geo.rrect_n(w, h, r, 4, 8, 0, dim.MIDZ), y)

    def on_tube(w, h, r, lift):
        pts = geo.rrect_n(w, h, r, 4, 8, 0, dim.MIDZ)
        return [geo.Vector((x, geo.tube_y(x, z, dim.MIDZ, dim.APEX, dim.RADIUS) + lift, z)) for x, z in pts]

    loops = [
        flat(w, h, 8.6, F + 6.0), flat(w, h, 8.6, F - 0.2), flat(w - 0.8, h - 0.8, 8.2, F - 0.9), flat(w - 4.6, h - 4.6, 7.0, F - 0.9), flat(w - 5.8, h - 5.8, 6.6, F - 0.3),
        flat(a + 1.2, b + 1.2, 6.0, F + 2.6), flat(a, b, 6.0, F + 3.6), on_tube(c, d, 12.0, -1.4), on_tube(c - 0.8, d - 0.8, 12.0, -0.5), on_tube(c - 0.8, d - 0.8, 12.0, 3.0),
    ]  # fmt: skip
    ob = geo.loft("mask", loops, m["blue"], False, False)
    if m.get("shell"):
        wall = ob.modifiers.new("s", "SOLIDIFY")
        wall.thickness, wall.offset = 1.4, -1
        geo.apply_mods(ob)
    n = len(loops[0])
    ob.data.materials.append(m["bluedark"])
    for f in ob.data.polygons:
        if f.center.y > F + 3.4 and abs(f.normal.y) < 0.9 and f.index // n > 4:
            f.material_index = 1
    geo.shade(ob, math.radians(28))
    return ob


def controls(m, arts):
    """Name label, marks, light; the wheels and the power key under the edge are an estimate, the marks are not."""
    y = F - 0.12
    x, z, w, h = dim.LABEL
    out = [geo.decal("d_label", w, h, (x, y - 0.1, z), (1, 0, 0), (0, 0, 1), m["decal"], arts["label"][0])]
    out += [
        mark(m, arts, "sun", 10.6, (dim.SUN, y, dim.MARKS_Z)),
        mark(m, arts, "half", 8.0, (dim.CONTRAST, y, dim.MARKS_Z)),
        mark(m, arts, "ring", 8.0, (dim.OFF, y, dim.MARKS_Z)),
        geo.box("on_mark", (0.8, 0.3, 7.8), (dim.ON, F + 0.02, dim.MARKS_Z - 3.9), m["dark"], 0),
    ]
    for x in (dim.SUN, dim.CONTRAST):
        out.append(geo.cylinder("wheel", 8.4, x - 3.2, x + 3.2, "x", m["dark"], (F + 14.0, Z0 + 7.4), 22, 0.5))
    out.append(geo.box("power_key", (17.0, 8.0, 8.0), ((dim.OFF + dim.ON) / 2, F + 15.0, Z0 - 0.6), m["dark"], 0.8, 2))
    x, z = dim.LAMP
    out += tag("lamp_power", geo.box("led", (6.0, 3.0, 2.5), (x, F + 0.6, z - 1.25), m["lens"], 0.5, 2))
    return out


def tray(m):
    """The part under the head that rides on the foot; its upper side follows the sloping bottom of the cover."""
    w, y0, y1 = TRAY
    low = profile(y1)[1] - 0.8
    side = [
        (y0, Z0 - 10),
        (y0 + 1, Z0 - 0.4),
        (SEAM, Z0 - 0.4),
        (y1, low),
        (y1 + 10, low),
        (y1 + 10, Z0 - 6),
        (y1, Z0 - 10),
    ]
    return geo.prism("tray", side, "x", -w, w, m["paint"], 1.4, 2)


def foot(m):
    """Slab with a low round ring on it, and the cup on which the head swivels and tilts."""
    w, d, h = dim.FOOT
    c = 0.0
    loops = [
        geo.xy(geo.rrect(w - 2 * q, d - 2 * q, max(12 - q, 2), 4, 0, c), z)
        for q, z in ((1.0, 2.0), (0, 3.0), (0, h - 5.0), (0.8, h - 2.2), (3.0, h - 0.5), (6.0, h))
    ]
    slab = geo.loft("foot", loops, m["paint"])
    geo.shade(slab, math.radians(40))
    out = [slab]

    def turned(name, prof, n=48):
        ob = geo.loft(
            name,
            [
                geo.xy([(r * math.cos(math.tau * i / n), c + r * math.sin(math.tau * i / n)) for i in range(n)], z)
                for r, z in prof
            ],
            m["paint"],
            False,
            True,
        )
        geo.shade(ob, math.radians(30))
        return ob

    out.append(turned("ring", [(109, h - 1), (109, h + 1.6), (108, h + 2.4), (104, h + 2.6)]))
    out.append(turned("cup", [(98, h + 2), (97, h + 14), (92, h + 28), (84, h + 40), (76, Z0 - 9.6)]))
    out += [
        geo.cylinder("rubber", 9.0, 0.0, 2.4, "z", m["rubber"], (sx * 112, c + sy * 111), 14)
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    return out


def cover(m):
    """Cover behind the seam: level top, a step down, then the low rear part; slots in its sides, an opening for the socket panel."""
    ys = [SEAM + 0.8, -70.0, 0.0, dim.TOP_FLAT, dim.TOP_LOW, 180.0, REAR - 5.0]
    loops = [ring(*profile(y), 9.0, y) for y in ys]
    half, z0, z1 = profile(REAR)
    for q, y in ((0.7, REAR - 2.2), (2.2, REAR - 0.7), (5.0, REAR)):
        loops.append(ring(half - q, z0 + q, z1 - q, 9.0 - q * 0.6, y))
    ob = geo.loft("cover", loops, m["paint"], False, True)
    wall = ob.modifiers.new("s", "SOLIDIFY")
    wall.thickness, wall.offset, wall.use_even_offset = WALL, -1, True
    if m.get("shell"):
        ob.data.materials.append(m["shell"])
        wall.material_offset = 1
    geo.apply_mods(ob)
    x, _, z, w, h = dim.PANEL
    cutters = [geo.prism("c", geo.rrect(w, h, 3.0, 3, x, z), "y", REAR - 20, REAR + 9, None)]
    y0, y1, low, n = VENTS
    cutters += [geo.box("c", (420, y1 - y0, 3.2), (0, (y0 + y1) / 2, low + 8.0 * i), None, 0) for i in range(n)]
    cutters += [geo.cylinder("c", 6.0, REAR - 1.6, REAR + 6, "y", None, q, 18) for q in BOSS]
    geo.cut(ob, cutters, m["paint"])
    geo.shade(ob, math.radians(24))
    q = 2.6
    seam = [ring(HALF - q, Z0 + q, Z1 - q, 7.0, y) for y in (SEAM - 2.0, SEAM + 3.0)]
    return [ob, geo.loft("seam", seam, m["seam"], False, False)]


def screws(m, arts):
    return [q for x, z in BOSS for q in ports.screw(m, arts, x, z, REAR - 1.6, 4.0, 2.2)]


def fill(m):
    """Closed model only: the dark behind the slots."""
    y0, y1, low, n = VENTS
    half = profile(y1)[0]
    return [geo.box("fill_dark", (2 * half - 9, y1 - y0 + 8, 8.0 * n + 8), (0, (y0 + y1) / 2, low - 6), m["gone"], 0)]


def bnc(m, arts, x, z, y):
    c = ports.circle
    out = [ports.turned("bnc_nut", [(c(7.4, 6), y), (c(7.4, 6), y + 2.6), (c(5.6, 6), y + 2.7)], m["steel"], x, z)]
    st = [(4.9, y + 2), (4.9, y + 11.0), (4.6, y + 11.6), (4.0, y + 11.6), (4.0, y + 5)]
    out.append(ports.turned("bnc", [(c(r, 18), q) for r, q in st], m["steel"], x, z))
    out += [
        geo.cylinder("bnc_pin", 0.9, *sorted((x + s * 4.6, x + s * 5.9)), "x", m["steel"], (y + 7.6, z), 8)
        for s in (-1, 1)
    ]
    out.append(ports.plate("bnc_face", c(4.1, 18), x, z, y + 6.0, m["print"], arts["bnc"][0], (8.8, 8.8)))
    return out


def panel(m, arts):
    """Sunk panel at the rear: R, G, B from the left as figure 10-6 draws them, the switch for the mains voltage, the inlet."""
    x, y, z, w, h = dim.PANEL
    plate = geo.box("panel", (w + 8, 1.6, h + 8), (x, y - 0.8, z - h / 2 - 4), m["panel"], 0)
    a, b = dim.INLET
    geo.cut(
        plate,
        [geo.prism("c", ports.at(ports.iec_outline(27.4, 20.2, 5.2, down=False), a, b), "y", y - 9, y + 9, None)],
        m["panel"],
    )
    out = [plate]
    for n, q in dim.BNC.items():
        out += bnc(m, arts, q, dim.BNC_Z + 3.0, y)
        out.append(mark(m, arts, n, 4.6, (q, y + 0.12, dim.BNC_Z - 13.4), (-1, 0, 0), (0, 0, 1)))
    o, i = ports.iec_outline(27.6, 20.4, 5.2, down=False), ports.iec_outline(24.2, 16.8, 4.6, down=False)
    out.append(
        ports.turned("inlet", [(o, y - 17), (o, y + 1.2), (i, y + 1.2), (i, y - 15)], m["black"], a, b, False, True)
    )
    out += [
        geo.box("inlet_ear", (9.0, 1.8, 13.0), (a + s * 18.0, y + 0.9, b - 6.5), m["black"], 0.5, 1) for s in (-1, 1)
    ]
    out += ports.blades(m, a, b, y, down=False)
    for s in (-1, 1):
        out += ports.screw(m, arts, a + s * 19.4, b, y + 1.7, 2.6, 1.4)
        out += ports.screw(m, arts, x + s * (w / 2 - 5), z - 15, y, 2.6, 1.4)
    a, b = dim.SELECTOR
    out += [
        geo.box("selector", (26, 1.2, 13), (a, y + 0.6, b - 6.5), m["black"], 0.4, 1),
        geo.box("slide", (8, 2.6, 7), (a - 3.5, y + 2.2, b - 3.5), m["red"], 0.4, 1),
    ]
    return out


def far(paint, blue):
    k = dim.FRAME
    s, t, b = BEVEL
    ys = [SEAM, dim.TOP_FLAT, dim.TOP_LOW, REAR]
    box = [ring(HALF - s, Z0 + b, Z1 - t, 4, SEAM - k, 1), ring(HALF, Z0, Z1, 4, SEAM, 1)] + [
        ring(*profile(y), 4, y, 1) for y in ys[1:]
    ]
    out = [geo.loft("f", [ring(dim.BEZEL[0] / 2, dim.MIDZ - 125, dim.MIDZ + 125, 4, F, 1), *box], paint, False, True)]
    a = [geo.xz(geo.rrect_n(w, h, r, 1, 4, 0, dim.MIDZ), F) for w, h, r in ((*dim.BEZEL, 4), (*dim.MOUTH, 4))]
    inner = [
        geo.Vector((x, geo.tube_y(x, z, dim.MIDZ, dim.APEX, dim.RADIUS) - 0.6, z))
        for x, z in geo.rrect_n(*dim.INNER, 4, 1, 4, 0, dim.MIDZ)
    ]
    out.append(geo.loft("f", [*a, inner], blue, False, False))
    w, y0, y1 = TRAY
    out.append(
        geo.prism("f", [(y0, Z0 - 10), (y0, Z0), (SEAM, Z0), (y1, profile(y1)[1]), (y1, Z0 - 10)], "x", -w, w, paint)
    )
    fw, fd, fh = dim.FOOT
    out.append(geo.box("f", (fw, fd, fh), (0, 0, 0), paint, 0))
    out.append(geo.cylinder("f", 92, fh, Z0 - 10, "z", paint, (0, 0), 16))
    return out
