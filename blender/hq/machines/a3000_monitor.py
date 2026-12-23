"""Commodore 1950 multiscan display. Local frame: x 0 in the middle, y 0 at the foremost point of the front, z 0 the foot of its base.

Outside size from the service manual. Everything else is off photos: two straight ones (front, rear) and three oblique ones whose
cameras were solved together on the 370 x 360 x 385 mm outline, to about 3 mm. In plan the front is bowed: its corners lie 14.7 mm behind
the middle. Behind the seam a collar runs straight and then draws in; from it comes the body, a box with a sloping roof
that carries the air holes. The right flank has the TEXT and TTL lamps and the door over the eight controls (closed here).
The display stands level; on the photographed set it leans back 5 degrees on its foot.
"""

import math

import geo
import ports
from commodore import bowed, plate
from parts import mark

from machines.a3000_mon_art import HOLES

W, H, D = 370.0, 360.0, 385.0
Z0 = 54.0  # underside of the cabinet, on neck and base plate
BOW = 14.7
SEAM = 57.0
CZ = 211.0  # middle of the glass; the surround sits 2 mm higher
SZ = 213.0
GLASS = (277.0, 204.0)
RADIUS, APEX = 870.0, 12.5
RASTER = (262.0, 188.0)
EXIT = (115.2, 380.0, 114.3)  # of the cord, in its recess
NECK = 152.0  # axis of the swivel, behind the front
FOOT = ((148.0, 347.5), (178.0, 321.5))  # y, z of the steep strip of the roof
ROOF = (376.0, 284.0)
BEND = 113.5  # where the flank of the collar starts to draw in
AFT = ((-1, 0, 0), (0, 0, 1))


def bow(x, y=0.0):
    """Depth of the bowed front at x; the bow dies away towards the seam."""
    return y + BOW * (x / (W / 2)) ** 2 * max(0.0, 1 - max(y, 0) / 40)


def bend(obs):
    for o in obs:
        for v in o.data.vertices:
            v.co.y = bow(v.co.x, v.co.y)
    return obs


def rr(w, h, r, y, cz=(Z0 + H) / 2, n=8, seg=3):
    """Rounded rectangle whose top and bottom are cut in n, to be bowed."""
    p = geo.rrect(w, h, r, seg, 0, cz)
    out = []
    for i, a in enumerate(p):
        out.append(a)
        if i % (2 * seg + 2) == 2 * seg + 1:
            b = p[(i + 1) % len(p)]
            out += [(a[0] + (b[0] - a[0]) * k / n, a[1]) for k in range(1, n)]
    return geo.xz(out, y)


def on_front(m, arts, kind, name, size, x, z, lift):
    t = math.atan(2 * BOW * x / (W / 2) ** 2)
    right, y = (math.cos(t), math.sin(t), 0), bow(x) - lift
    return (
        plate(m, arts, name, *size, (x, y, z), right)
        if kind == "plate"
        else mark(m, arts, name, size, (x, y, z), right)
    )


def front(m, arts):
    mat, h = m["mon"], H - Z0
    outer = [rr(W - 2 * i, h - 2 * i, 6 - i * 0.6, y) for i, y in geo.edge_arc(3.0, 2)]
    loops = [
        rr(308, 233.4, 5, 30, SZ),
        rr(308, 233.4, 5, 0.9, SZ),
        rr(309.6, 235, 5.6, 0, SZ),
        *outer,
        rr(W, h, 6, SEAM - 1.6),
        rr(W - 2, h - 2, 5, SEAM - 0.6),
        rr(W - 5, h - 5, 4, SEAM - 0.6),
        rr(W - 5, h - 5, 4, 30),
    ]
    ob = geo.loft("mfront", loops, mat, closed=True)
    low, high = geo.halve(ob, "z", 69.0, 0.9)
    for v in low.data.vertices:  # the chin falls back below the line
        if v.co.y < 12:
            v.co.y += max(0.0, 67.0 - v.co.z) * 0.24
    x0, x1 = 103.0, 132.8
    geo.cut(low, [geo.box("s", (x1 - x0, 40, 40), ((x0 + x1) / 2, 0, 32), None, 0)], m["dark"])
    prof = [(0.5, 68.4), (0.2, 65.5), (3.4, Z0 + 0.4), (30, Z0 + 0.4), (30, 68.4)]
    button = geo.prism("mbutton", prof, "x", x0 + 0.45, x1 - 0.45, mat, 0.5, 2)
    bend([low, high, button])
    for o in (low, high):
        geo.shade(o, math.radians(28))
    # floor of the chin line, so that it reads as a groove and not as a slit into the case
    xs = [(-0.5 + i / 8) * (W - 8) for i in range(9)]
    line = [
        geo.face(
            "mline",
            [(p, bow(p) + 1.1, z) for p, z in ((a, 68.4), (b, 68.4), (b, 69.6), (a, 69.6))],
            (0, -1, 0),
            m["seam"],
        )
        for a, b in zip(xs, xs[1:], strict=False)
    ]
    # surround: shallow outer ring, then the deep funnel down to the glass
    gw, gh = GLASS
    lip = [(p[0], geo.tube_y(p[0], p[2], CZ, APEX, RADIUS) + 0.6, p[2]) for p in bowed(gw, gh, 9, 0, CZ, 1.5)]
    deep = [
        (p[0], geo.tube_y(p[0], p[2], CZ, APEX, RADIUS) - 1.2, p[2]) for p in bowed(gw + 0.8, gh + 0.8, 9, 0, CZ, 1.5)
    ]
    ring = [bowed(287, 216.0, 9, 4.6, SZ, 0.2), bowed(290, 218.0, 9, 3.0, SZ, 0), bowed(302.5, 228.5, 6, 0.9, SZ, 0), bowed(306, 231.4, 5, 0.6, SZ, 0),
            bowed(306.8, 232.0, 5, 1.8, SZ, 0), bowed(307.6, 232.8, 5, 1.8, SZ, 0), bowed(307.6, 232.8, 5, 10, SZ, 0)]  # fmt: skip
    ring = [[(p[0], bow(p[0], p[1]), p[2]) for p in lp] for lp in ring]
    fun = geo.loft("surround", [lip, deep, *ring], m["surround"], False, False)
    geo.shade(fun, math.radians(24))
    glass, edge = geo.crt_face(gw + 10, gh + 10, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"])
    out = [low, high, button, fun, edge, *line]
    out.append(on_front(m, arts, "plate", "b1950", (65.6, 13.2), -110.0, 80.1, 0.12))
    rim = geo.loft(
        "badgerim",
        [
            geo.xz(geo.rrect(66.2 - 2 * i, 13.8 - 2 * i, 0.9, 2, 0, 80.1), y)
            for i, y in ((0.2, -0.8), (0, -0.6), (0, 0.8))
        ],
        m["surround"],
    )
    out.append(
        geo.move(rim, (-110.0, bow(-110) + 0.75, 0), (0, 0, math.degrees(math.atan(2 * BOW * -110 / (W / 2) ** 2))))
    )
    out.append(on_front(m, arts, "mark", "modes", 7.6, 63.4, 73.7, 0.25))
    out.append(on_front(m, arts, "mark", "onoff", 5.0, 117.5, 73.9, 0.08))
    out += bend([geo.box("mled", (4.4, 1.4, 1.4), (130.4, 0.55, 73.5), m["green"], 0.2, 1)])
    for x in (57.5, 63.5, 69.7, 75.9):
        out += bend([geo.box("mdot", (0.7, 0.6, 0.9), (x, 1.4, 61.4), m["dark"], 0)])
    return out, glass


def flank(y):
    """Half the width of the collar at y."""
    return W / 2 - max(0.0, y - BEND) * 15 / (147 - BEND)


def groove(y0, y1, z0, z1, r, deep=1.1, wide=1.1):
    """Cutter for a groove round a field of the right flank; it follows the bend."""

    def line(q):
        p = geo.rrect(y1 - y0 - 2 * q, z1 - z0 - 2 * q, max(r - q, 0.4), 3, (y0 + y1) / 2, (z0 + z1) / 2)
        out = []
        for i, a in enumerate(p):
            b = p[(i + 1) % len(p)]
            out.append(a)
            if (a[0] - BEND) * (b[0] - BEND) < 0:
                out.append((BEND, a[1] + (b[1] - a[1]) * (BEND - a[0]) / (b[0] - a[0])))
        return out

    a, b = line(0), line(wide)
    return geo.loft(
        "s",
        [[(x if x else flank(y) - deep, y, z) for y, z in p] for p, x in ((a, 0), (a, 190.0), (b, 190.0), (b, 0))],
        None,
        closed=True,
    )


def collar(m, arts):
    """The part right behind the seam, with the control panel on its right flank."""
    k = m["mon"]

    def lp(w, a, b, r, y):
        return geo.xz(geo.rrect(2 * w, b - a, r, 3, 0, (a + b) / 2), y)

    ob = geo.loft("mcollar", [lp(184, 55, 359, 5, SEAM), lp(185, 54, 360, 6, SEAM + 1), lp(185, 57, 358.8, 6, BEND), lp(170.4, 56.2, 355.6, 6, 146), lp(168.8, 57.8, 354.2, 5, 147.5), lp(165.5, 61, 350.8, 4, 148.2)], k)  # fmt: skip
    geo.cut(ob, [groove(50, 136, 200, 315, 5)], m["cable"])
    geo.cut(ob, [groove(84, 131.8, 204.6, 288.6, 3.5, 1.3)], m["cable"])
    geo.cut(ob, [geo.box("s", (6, 9.2, 11.8), (185, 88.9, 241), None, 0)], m["groove"])
    out = [
        ob,
        geo.loft(
            "mjoint",
            [lp(182.4, 56.6, 357.4, 5, SEAM - 2), lp(182.4, 56.6, 357.4, 5, SEAM + 2)],
            m["seam"],
            False,
            False,
        ),
    ]
    out.append(geo.box("mlatch", (3.0, 4.4, 10.8), (183.2, 89.0, 241.5), k, 0.6, 1))
    out.append(mark(m, arts, "mlamps", 16, (185.1, 99.2, 301.5), (0, 1, 0)))
    return out


def body(m, arts):
    """The box behind the collar: sloping roof with the air holes, rear wall with everything that is on it."""
    k = m["mon"]

    def lp(
        y, w, t, s, top, a
    ):  # half widths at the flank and at the roof, heights where the chamfer starts and ends, underside
        return geo.xz([(w, a), (w, s), (t, top), (-t, top), (-w, s), (-w, a)], y)

    (fy, fz), (gy, gz) = FOOT
    ob = geo.loft("mshell", [lp(140, 170, 157, 318, fz + 7, 56), lp(fy, 170, 157, 318, fz, 56.5), lp(gy, 167.8, 161.5, 311, gz, 58.5), lp(ROOF[0], 151, 144.5, 274, ROOF[1], 71.4), lp(D, 150, 146, 266.5, 271, 72.2)], k)  # fmt: skip
    geo.bevel(ob, 2.2, 2, 12)
    # the upright slots of the steep strip, in two rows, and the two latch windows above them
    n, px = 33, HOLES[2]
    slope = math.degrees(math.atan2(fz - gz, gy - fy))

    def tilted(name, size, x, z, mat, sink, r=0.0):
        y = fy + (fz - z) * (gy - fy) / (fz - gz)
        return geo.move(
            geo.box(name, size, (x, y, z - size[2] / 2 - sink), mat, r, 1), rot=(-slope, 0, 0), about=(x, y, z)
        )

    geo.cut(
        ob,
        [tilted("s", (3.5, 15.4, 9), (i - n // 2) * px, 328.4, None, 0) for i in range(n)]
        + [tilted("s", (12.8, 13.4, 7), x, 342.0, None, 0) for x in (-128, 128)],
        m["void"],
    )
    out = [
        ob,
        tilted("mrail", (n * px, 2.2, 2.4), 0, 328.0, k, 1.7),
        *(tilted("mhook", (9, 5, 2), x + 1, 341.4, m["raw"], 2.4, 0.4) for x in (-128, 128)),
    ]
    # air holes of the roof, printed in blocks
    c, r, px, py = HOLES
    ry, rz = ROOF[0] - gy, ROOF[1] - gz
    long = math.hypot(ry, rz)
    for i in range(n // c):
        for j in range(2):
            d = 7.0 + (j + 0.5) * r * py
            at = ((i - (n // c - 1) / 2) * c * px, gy + ry * d / long + 0.02, gz + rz * d / long + 0.14)
            out.append(
                geo.decal("d_holes", c * px, r * py, at, (-1, 0, 0), (0, -ry, -rz), m["decal"], arts["mholes"][0])
            )
    return out + rear(m, arts, ob)


def rear(m, arts, ob):
    k = m["mon"]

    def sink(x0, x1, z0, z1, r, deep, mat):
        geo.cut(
            ob,
            [
                geo.prism(
                    "s", geo.rrect(x1 - x0, z1 - z0, r, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", D - deep, D + 9, None
                )
            ],
            mat,
        )

    ix, iz = -119.2, 131.2
    sink(-93.7, 93.3, 82, 125.8, 2.5, 4.5, k)
    sink(100, 135, 102.5, 138, 2, 2.5, k)
    sink(101.4, 133.6, 104, 124.2, 0.8, 5, k)
    sink(120.4, 135, 195.3, 203.7, 0.2, 6, m["void"])
    sink(ix - 10.2, ix + 10.2, iz - 14.6, iz + 14.6, 2, 15, m["void"])
    out = [plate(m, arts, "mrating", 189.5, 53, (-2, D + 0.12, 217.8), *AFT)]
    floor = D - 4.5 + 0.12
    out += [
        plate(m, arts, "mfactory", 60, 19, (55, floor, 114.8), *AFT),
        plate(m, arts, "mcanada", 76, 25.3, (-51.7, floor, 112.6), *AFT),
    ]
    for n, x, z in (("mttl", 143.4, 199.2), ("manalog", 110.2, 199.2), ("macin", -118.9, 109.4)):
        out.append(mark(m, arts, n, 2.9, (x, D + 0.1, z), *AFT))
    for x, z, y in (
        (128.2, 224.6, D),
        (-126.3, 164.1, D),
        (-126.7, 82.4, D),
        (128.4, 81.5, D),
        (116.4, 129.8, D - 2.5),
    ):
        out += ports.screw(m, arts, x, z, y - 0.6, 4.2, 1.9, "zinc", 12)
    out.append(geo.cylinder("mslide", 3.0, D - 6, D + 0.6, "y", m["zinc"], (127.0, 199.1), 14, 0.5))

    # mains inlet on end, chamfers to the viewer's right
    def up(w, h, c, y):
        p = [
            (w / 2, h / 2),
            (w / 2, -h / 2),
            (-w / 2 + c, -h / 2),
            (-w / 2, -h / 2 + c),
            (-w / 2, h / 2 - c),
            (-w / 2 + c, h / 2),
        ]
        return geo.xz([(ix + q, iz + r) for q, r in ports.rounded(p, 1.2, 2)], y)

    def frame(w, h, r, y):  # as many points as `up`, a corner of it for each corner here
        c = r * 0.5
        p = [
            (w / 2 - c, h / 2),
            (w / 2, h / 2 - c),
            (w / 2, -h / 2 + c),
            (w / 2 - c, -h / 2),
            (-w / 2 + c, -h / 2),
            (-w / 2, -h / 2 + c),
            (-w / 2, h / 2 - c),
            (-w / 2 + c, h / 2),
        ]
        return geo.xz([(ix + q, iz + s) for q, s in ports.rounded(p, c * 1.5, 2)], y)

    def bridge(w, h, c, y):  # `up` with the square corners doubled, to match `frame`
        e = 0.8
        p = [
            (w / 2 - e, h / 2),
            (w / 2, h / 2 - e),
            (w / 2, -h / 2 + e),
            (w / 2 - e, -h / 2),
            (-w / 2 + c, -h / 2),
            (-w / 2, -h / 2 + c),
            (-w / 2, h / 2 - c),
            (-w / 2 + c, h / 2),
        ]
        return geo.xz([(ix + q, iz + s) for q, s in ports.rounded(p, 0.6, 2)], y)

    out.append(
        geo.loft(
            "minlet",
            [
                frame(23, 31.8, 5, D - 1),
                frame(23, 31.8, 5, D + 1.4),
                frame(21.6, 30.4, 4.6, D + 2.4),
                bridge(17.4, 24.6, 4.4, D + 1.6),
                bridge(17.2, 24.4, 4.4, D - 13),
            ],
            m["black"],
            False,
            True,
        )
    )
    for dx, dz in ((2.6, 7), (2.6, -7), (-2.4, 0)):
        out.append(geo.box("mblade", (4, 11, 2), (ix + dx, D - 8, iz + dz - 1), m["steel"], 0.4, 1))
    # rubber grommet round the signal cord
    ex, _, ez = EXIT

    def ring(r, y):
        return geo.xz(
            [(ex + r * math.cos(math.tau * i / 18), ez + r * math.sin(math.tau * i / 18)) for i in range(18)], y
        )

    out.append(
        geo.loft(
            "mgrommet",
            [ring(7.0, D - 6), ring(7.0, D - 1.6), ring(6.2, D - 0.6), ring(4.6, D - 0.6), ring(3.7, D - 2)],
            m["black"],
            False,
            False,
        )
    )
    geo.shade(out[-1], math.radians(50))
    return out


def stand(m):
    """Base plate with its bowed front edge, and the swivel: a bowl that widens upwards."""
    k = m["mon"]
    y0, y1, w = 20.0, 310.0, 303.0
    arc = [(-w / 2 + 4 + (w - 8) * i / 12, y0 + 7 * (2 * i / 12 - 1) ** 2) for i in range(13)]
    plan = [
        (-w / 2, y0 + 11),
        *arc,
        (w / 2, y0 + 11),
        (w / 2, y1 - 5),
        (w / 2 - 5, y1),
        (-w / 2 + 5, y1),
        (-w / 2, y1 - 5),
    ]
    ob = geo.prism("mbase", plan, "z", 0.6, 13.7, k)
    geo.bevel(ob, 1.5, 2, 40)

    def ring(r, z):
        return [
            geo.Vector((r * math.cos(math.tau * i / 36), NECK + r * math.sin(math.tau * i / 36), z)) for i in range(36)
        ]

    neck = geo.loft(
        "mneck", [ring(52, 13.4), ring(53, 15), ring(59, 24), ring(64, 35), ring(67, 47), ring(68, 59)], k, False, False
    )
    geo.shade(neck, math.radians(30))
    out = [ob, neck]
    for x in (-128, 128):
        for y in (45, 285):
            out.append(geo.cylinder("mpad", 7, 0, 1, "z", m["rubber"], (x, y), 12))
    return out


def monitor(m, arts):
    f, glass = front(m, arts)
    return f + collar(m, arts) + body(m, arts) + stand(m), glass


def far(k):
    def lp(w, a, b, r, y):
        return geo.xz(geo.rrect(2 * w, b - a, r, 1, 0, (a + b) / 2), y)

    def oc(y, w, t, s, top, a):
        return geo.xz([(w, a), (w, s), (t, top), (-t, top), (-w, s), (-w, a)], y)

    gw, gh = GLASS
    zc, h = (Z0 + H) / 2, H - Z0
    f = geo.loft(
        "f",
        [
            bowed(gw + 1, gh + 1, 6, 26, CZ, 1.2, 4, 1),
            bowed(307, 232, 4, 1.2, SZ, 0, 4, 1),
            bowed(W - 5, h - 5, 4, 0, zc, 0, 4, 1),
            bowed(W, h, 6, 3, zc, 0, 4, 1),
            bowed(W, h, 6, 58, zc, 0, 4, 1),
        ],
        k,
        False,
        False,
    )
    bend([f])
    out = [f, geo.loft("f", [lp(185, 54, 360, 6, 57), lp(185, 57, 358.8, 6, BEND), lp(169, 57, 355, 6, 148)], k)]
    (fy, fz), (gy, gz) = FOOT
    out.append(
        geo.loft(
            "f",
            [
                oc(fy - 4, 170, 157, 318, fz, 56.5),
                oc(fy, 170, 157, 318, fz, 56.5),
                oc(gy, 167.8, 161.5, 311, gz, 58.5),
                oc(ROOF[0], 151, 144.5, 274, ROOF[1], 71.4),
                oc(D, 150, 146, 266.5, 271, 72.2),
            ],
            k,
        )
    )
    out.append(geo.box("f", (303, 288, 13.7), (0, 166, 0), k, 0))
    out.append(geo.cylinder("f", 62, 13, 60, "z", k, (0, NECK), 14))
    return out
