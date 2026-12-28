"""Back of the Symbolics console display PE36-PCONS: the ribbed cover, its three rows of air slots and the six more in the hump, the mains
inlet with its switch, and the row of sockets. Places read from the photo of the rear through its solved camera; frame of mon_xl1200_case."""

import math

import geo
import ports
from parts import mark

from machines.mon_xl1200_case import B, IN, SEAM, TOP, surface

Y_LOW, Y_UP, Y_HUMP = 303.5, 316.8, 362.0  # planes: lower part, ribs, hump
EDGE = B + IN - 1.7  # half width at the seam
ROOF = TOP + IN - 1.7
WING = 197.4  # half width of the ribbed field
T1, T0, L1 = 419.1, 117.6, 104.6  # z: upper and lower end of the ribs, upper edge of the lower part
LOW = 212.6
HX, HT, HB = 55.8, 376.0, 164.6  # hump: half width, upper and lower edge of its flat face
FLOOR = Y_UP - 8.6
PITCH, RIB = 11.86, 4.3
SCREWS = [(sx * 226.0, z) for sx in (-1, 1) for z in (436.0, 198.0)]
SOCKETS = {
    "d25": (73.6, 19.4),
    "din": (12.2, 22.3),
    "bnc_out": (-22.1, 21.0),
    "hirose": (-55.4, 21.2),
    "bnc_in": (-89.0, 21.0),
}
SOCKET_Y = 291.0
INLET, SWITCH = (-92.0, 86.8), (-139.2, 86.6)
MAINS_Y = 293.0
LEFT, UP = (-1, 0, 0), (0, 0, 1)


def on_slope(z):
    """Depth of the sloping band at the height z."""
    return SEAM + 0.8 + (ROOF - z) * (Y_UP - SEAM - 0.8) / (ROOF - T1)


def foot_of_floor():
    return T0 - (Y_UP - FLOOR) * (T0 - L1) / (Y_UP - Y_LOW)


def cover(m):
    s = SEAM + 0.8
    polys = []
    for q in (-1, 1):
        # the cheek beside the field and the narrow strip above it
        polys.append(
            [
                (q * EDGE, s, 0),
                (q * EDGE, s, ROOF),
                (q * WING, Y_UP, T1),
                (q * WING, Y_UP, T0),
                (q * LOW, Y_LOW, L1),
                (q * LOW, Y_LOW, 0),
            ]
        )
        polys.append([(q * EDGE, s, ROOF), (q * WING, s, ROOF), (q * WING, Y_UP, T1)])
        # the hump
        polys.append([(q * HX, Y_UP, T1), (q * HX, Y_HUMP, HT), (q * HX, Y_HUMP, HB), (q * HX, Y_UP, T0)])
    # lower part with two recesses
    xs = sorted({-LOW, *(v for r in RECESS for v in r[:2]), LOW})
    zs = sorted({0.0, *(v for r in RECESS for v in r[2:4]), L1})
    for i in range(len(xs) - 1):
        for k in range(len(zs) - 1):
            a, b, c, d = xs[i], xs[i + 1], zs[k], zs[k + 1]
            if not any(r[0] <= (a + b) / 2 <= r[1] and r[2] <= (c + d) / 2 <= r[3] for r in RECESS):
                polys.append([(a, Y_LOW, c), (b, Y_LOW, c), (b, Y_LOW, d), (a, Y_LOW, d)])
    polys.append([(-HX, Y_HUMP, HB), (HX, Y_HUMP, HB), (HX, Y_HUMP, HT), (-HX, Y_HUMP, HT)])
    polys.append([(-HX, Y_UP, T0), (HX, Y_UP, T0), (HX, Y_HUMP, HB), (-HX, Y_HUMP, HB)])
    # the ledge under the ribs
    lx = [LOW, *(v for v in reversed(xs[1:-1])), -LOW]
    f = (FLOOR, foot_of_floor())  # the flutes run out into the ledge
    rim = [
        (-WING, Y_UP, T0),
        (-WING, *f),
        (-HX, *f),
        (-HX, Y_UP, T0),
        (HX, Y_UP, T0),
        (HX, *f),
        (WING, *f),
        (WING, Y_UP, T0),
    ]
    polys.append([*rim, *((x, Y_LOW, L1) for x in lx)])
    ob = surface("cover", polys, m["paint"], 3.0, inner=m.get("shell"))
    return ob


# recesses of the lower part: x0, x1, z0, z1 at the surface, slope of the sides, depth
RECESS = [(-160.4, 151.8, 3.4, 51.6), (-159.4, -74.6, 60.8, 104.6)]


def recess(m, r, y, ins):
    a, b, c, d = r
    outer = [(a, c), (b, c), (b, d), (a, d)]
    i = ins
    inner = [(a + i[0], c + i[2]), (b - i[1], c + i[2]), (b - i[1], d - i[3]), (a + i[0], d - i[3])]
    ob = geo.loft("recess", [geo.xz(outer, Y_LOW), geo.xz(inner, y)], m["paint"], False, True)
    ob.data.flip_normals() if ob.data.polygons[-1].normal.y < 0 else None
    return ob


def field(m):
    """Bars and ribs of the slots, the plain floors of the flutes with their ribs."""
    out = []
    n = 33
    xs = [(i - (n + 1) / 2 + 1) * PITCH for i in range(-1, n + 1)]
    xs = [x for x in xs if abs(x) < WING - 1]
    a = math.degrees(math.atan2(Y_UP - SEAM - 0.8, ROOF - T1))
    ln = math.hypot(Y_UP - SEAM - 0.8, ROOF - T1)

    def sloped(name, x0, x1, u0, u1, deep, t, mat):
        """Bar on the sloping band: u from its upper edge, `deep` below the surface, t thick."""
        ob = geo.box(name, (x1 - x0, t, u1 - u0), ((x0 + x1) / 2, -deep - t / 2, -u1), mat, 0)
        return geo.move(ob, (0, SEAM + 0.8, ROOF), (a, 0, 0))

    full = math.hypot(Y_HUMP - SEAM - 0.8, ROOF - HT)
    for x in xs:
        long = full if abs(x) < HX else ln
        out.append(sloped("rib", x - RIB / 2, x + RIB / 2, 0, long, 0, 7.0, m["paint"]))
    for q in (-1, 1):
        a0, a1 = sorted((q * (HX - 0.2), q * (HX - 3.4)))
        out.append(sloped("rib", a0, a1, ln - 2, full, 0.05, 9.0, m["paint"]))
    k = 12.1  # step of the rows down the slope
    first = 8.4
    slot = 5.1
    for i in range(10):
        x = WING if i < 4 else HX
        u0 = 0 if i == 0 else first + (i - 1) * k + slot
        u1 = first + i * k
        if i == 3:  # the last bar of the wide field, then the hump's own
            for q in (-1, 1):
                out.append(sloped("bar", *sorted((q * HX, q * WING)), u0, 44.4, 5.2, 2.2, m["paint"]))
            x = HX
        if i == 9:
            u1 = full
        out.append(sloped("bar", -x, x, u0, u1, 5.2, 2.2, m["paint"]))
    low = foot_of_floor()
    for q in (-1, 1):
        a0, a1 = sorted((q * HX, q * WING))
        out.append(geo.box("flute", (a1 - a0, 2.4, T1 + 3 - low), ((a0 + a1) / 2, FLOOR - 1.2, low), m["flute"], 0))
        for x in xs:
            if not a0 + 1 < x < a1 - 1:
                continue
            rib = [(FLOOR - 1, T1 + 3), (Y_UP - 4.5, T1 + 3), (Y_UP, T1 - 0.6), (Y_UP, T0), (FLOOR - 1, low - 0.6)]
            out.append(geo.prism("rib", rib, "x", x - RIB / 2, x + RIB / 2, m["paint"]))
    return out


def screws(m):
    out = []
    for x, z in SCREWS:
        s = 1 if x > 0 else -1
        y = SEAM + 0.8 + (EDGE - abs(x)) * (Y_UP - SEAM - 0.8) / (EDGE - WING)
        ring = ports.turned(
            "screw_well",
            [(ports.circle(5.6, 16), 0.12), (ports.circle(4.9, 16), 0.12), (ports.circle(4.9, 16), -0.4)],
            m["dark"],
            0,
            0,
            False,
            True,
        )
        head = ports.turned(
            "screw",
            [(ports.circle(4.4, 16), -0.3), (ports.circle(4.4, 16), 0.5), (ports.circle(3.4, 16), 1.1)],
            m["steel"],
            0,
            0,
            False,
            True,
        )
        slot = geo.box("screw_slot", (5.6, 0.2, 0.8), (0, 1.03, -0.4), m["void"], 0)
        slot2 = geo.box("screw_slot", (0.8, 0.2, 5.6), (0, 1.03, -2.8), m["void"], 0)
        for ob in (ring, head, slot, slot2):
            geo.move(ob, (0, 0, 0), (0, 25, 0))
            geo.move(ob, (x, y, z), (0, 0, -s * 45))
        out += [ring, head, slot, slot2]
    return out


def bnc(m, arts, x, z, y):
    c = ports.circle
    out = [
        ports.turned(
            "bnc_nut",
            [(c(6.9, 18), y), (c(6.9, 18), y + 3.6), (c(5.6, 18), y + 4.4), (c(5.4, 18), y + 4.4)],
            m["dark"],
            x,
            z,
        )
    ]
    st = [
        (c(4.9, 18), y + 3),
        (c(4.9, 18), y + 13.6),
        (c(4.6, 18), y + 14.2),
        (c(4.0, 18), y + 14.2),
        (c(4.0, 18), y + 6),
    ]
    out.append(ports.turned("bnc", st, m["steel"], x, z))
    for s in (-1, 1):
        out.append(geo.cylinder("bnc_pin", 0.9, x + s * 4.6, x + s * 5.9, "x", m["steel"], (y + 9.6, z), 8))
    out.append(ports.plate("bnc_face", c(4.1, 18), x, z, y + 7.0, m["print"], arts["bnc"][0], (8.8, 8.8)))
    return out


def hirose(m, arts, x, z, y):
    c = ports.circle
    st = [
        (c(7.9, 24), y),
        (c(7.9, 24), y + 1.8),
        (c(7.4, 24), y + 2.3),
        (c(6.3, 24), y + 2.3),
        (c(6.1, 24), y + 3.6),
        (c(5.3, 24), y + 3.6),
        (c(5.1, 24), y + 0.2),
    ]
    return [
        ports.turned("hirose", st, m["steel"], x, z),
        ports.plate("hirose_face", c(5.15, 24), x, z, y + 1.2, m["print"], arts["hirose"][0], (10.3, 10.3)),
    ]


def din(m, arts, x, z, y):
    c = ports.circle
    st = [(c(9.2, 24), y), (c(9.2, 24), y + 1.4), (c(8.6, 24), y + 2.0), (c(7.2, 24), y + 2.0), (c(6.7, 24), y + 0.3)]
    out = [
        ports.turned("din", st, m["dark"], x, z),
        ports.plate("din_face", c(6.8, 24), x, z, y + 0.5, m["print"], arts["din5"][0], (13.6, 13.6)),
    ]
    out.append(geo.box("din_tongue", (5.0, 1.4, 3.2), (x, y + 1.4, z - 9.0), m["steel"], 0.3, 1))
    out.append(geo.box("din_tongue", (2.6, 1.2, 3.0), (x, y + 1.2, z + 5.2), m["dark"], 0.2, 1))
    return out


def sockets(m, arts):
    y = SOCKET_Y
    s = SOCKETS
    out = ports.dsub(m, arts, 25, *s["d25"], y, "d25")
    out += din(m, arts, *s["din"], y) + hirose(m, arts, *s["hirose"], y)
    out += bnc(m, arts, *s["bnc_out"], y) + bnc(m, arts, *s["bnc_in"], y)
    q = y + 0.15

    def sign(name, h, x, z):
        return mark(m, arts, name, h, (x, q, z), LEFT, UP)

    out.append(sign("rs232", 3.1, 73.6, 41.0))
    out.append(sign("i_speaker", 9.4, 10.5, 40.2))
    out += [sign("i_picture", 9.4, -23.8, 39.9), sign("i_arrow", 5.8, -33.6, 40.0)]
    out += [sign("i_arrow", 5.8, -48.0, 40.0), sign("i_computer", 12.0, -56.4, 39.6)]
    out += [sign("i_arrow", 5.8, -80.6, 40.0), sign("i_picture", 9.4, -89.8, 39.7)]
    return out


def mains(m, arts):
    y = MAINS_Y
    x, z = INLET
    out = []
    body = geo.prism("inlet", geo.rrect(22.6, 32.2, 5.0, 3, x, z), "y", y - 1, y + 2.6, m["black"], 0.6, 1)
    # upright: the cut-off corners and the earth pin towards the switch
    well = [(-v, u) for u, v in ports.iec_outline(24, 16.6, 5.0)]
    geo.cut(body, [geo.prism("c", [(x + u, z + v) for u, v in well], "y", y + 0.25, y + 9, None)], m["void"])
    out.append(body)
    for u, v in ((2.0, 7.0), (2.0, -7.0), (-2.0, 0.0)):
        out.append(geo.box("inlet_pin", (4.0, 2.4, 2.0), (x + u, y + 0.8, z + v - 1.0), m["steel"], 0.3, 1))
    for q in (-20.4, 20.4):
        out += [geo.cylinder("inlet_screw", 2.6, y - 0.4, y + 0.7, "y", m["steel"], (x, z + q), 12)]
    out.append(mark(m, arts, "wave", 9.2 / arts["wave"][1], (-117.2, y + 0.15, 87.4), LEFT, UP))
    x, z = SWITCH
    frame = geo.prism("switch", geo.rrect(26.6, 32.6, 1.6, 2, x, z), "y", y - 1, y + 2.2, m["black"], 0.5, 1)
    out.append(frame)
    r = [(y + 1.0, z - 12.6), (y + 6.2, z - 12.4), (y + 3.4, z), (y + 2.6, z + 12.6), (y + 1.0, z + 12.6)]
    out.append(geo.prism("rocker", r, "x", x - 9.6, x + 9.6, m["rocker"], 0.5, 1))
    for n, dz, dy in (("on", 6.4, 3.25), ("off", -5.6, 4.9)):
        tilt = (0, -0.2, 1) if n == "off" else (0, -0.07, 1)
        out.append(mark(m, arts, n, 3.6, (x, y + dy, z + dz), LEFT, tilt))
    return out


def labels(m, arts):
    y = Y_LOW + 0.18

    def by_width(name, w, x, z):
        return mark(m, arts, name, w / arts[name][1], (x, y, z), LEFT, UP)

    return [
        by_width("fcc", 63.6, 85.4, 88.4),
        by_width("caution", 152.6, 128.2, 65.8),
        by_width("plate", 90.0, -5.4, 82.8),
    ]


def rear(m, arts):
    """(the cover with its ribs, sockets and labels, its four screws)"""
    out = [cover(m), *field(m)]
    a, b = RECESS
    out.append(recess(m, a, SOCKET_Y, (4.0, 4.0, 2.4, 3.0)))
    out.append(recess(m, b, MAINS_Y, (2.4, 2.4, 2.8, 0.6)))
    out += labels(m, arts) + sockets(m, arts) + mains(m, arts)
    return out, screws(m)


def fill(m):
    """Closed model only: what lies behind the slots."""
    a = math.degrees(math.atan2(Y_UP - SEAM, ROOF - T1))
    ob = geo.box("fill_dark", (WING * 2, 1.0, 40), (0, -16, -42), m["gone"], 0)
    low = geo.box("fill_dark", (HX * 2 - 8, 1.0, 74), (0, -16, -117), m["gone"], 0)
    return [geo.move(o, (0, SEAM, ROOF), (a, 0, 0)) for o in (ob, low)]
