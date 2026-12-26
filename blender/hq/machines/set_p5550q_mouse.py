"""IBM 3-button optical mouse MO28UO, black, its red wheel the third button. Own frame: x 0 the middle, the nose with the cord at +Y,
the tail at -Y, z 0 the desk. Shape SCALED from one photograph taken at an angle; size 121 x 65 x 38 mm ESTIMATE.
"""

import math

import geo
import ports
from parts import mark

from machines.dc5800_mouse import curve, sheet

HALF = [
    (-60, 3.5),
    (-59.2, 10),
    (-56.5, 17),
    (-51, 23.8),
    (-43, 28.8),
    (-32, 31.8),
    (-20, 32.6),
    (-6, 32.2),
    (10, 30.6),
    (26, 28.6),
    (42, 27.0),
    (54, 25.6),
    (58.5, 23.4),
    (60.5, 19.5),
]
TOP = [
    (-60, 9),
    (-59.2, 12),
    (-56.5, 16.5),
    (-51, 22.5),
    (-43, 28.8),
    (-32, 34.4),
    (-20, 37.4),
    (-6, 38.0),
    (10, 36.0),
    (26, 31.8),
    (42, 26.2),
    (54, 21.0),
    (58.5, 18.2),
    (60.5, 15.4),
]
SIDE = [
    (-60, 8.5),
    (-48, 10),
    (-30, 14),
    (-8, 17.4),
    (14, 17.6),
    (36, 14.6),
    (60.5, 10.5),
]  # joint between the cap and the dark side
P = 2.5
JOINT = 24.0  # edge of the buttons at the middle
WHEEL = 41.0
CORD = (0.0, 68.0, 8.4)


def half(y):
    return curve(HALF, y)


def skin(x, y, out=0.0):
    w, h = half(y), curve(TOP, y)
    q = min(abs(x) / w, 1.0)
    return geo.Vector((x, y, 2.0 + (h - 2.0) * (1 - q**P) ** (1 / P) + out))


def hoop(y, n=20):
    w, h = half(y), curve(TOP, y)
    pts = [geo.Vector((w * 0.92, y, 1.2))]
    for i in range(n + 1):
        c, s = math.cos(math.pi * i / n), math.sin(math.pi * i / n)
        pts.append(geo.Vector((w * math.copysign(abs(c) ** (2 / P), c), y, max(2.4, 2.0 + (h - 2.0) * s ** (2 / P)))))
    return [*pts, geo.Vector((-w * 0.92, y, 1.2))]


def seam(line, wide, mat, lift=0.25):
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / d * wide / 2, (b[0] - a[0]) / d * wide / 2
        left.append(skin(x + nx, y + ny, lift))
        right.append(skin(x - nx, y - ny, lift))
    return sheet("mseam", [left, right], mat)


def mouse(m, arts):
    k, dark = m["black"], m["void"]
    ys = [
        -60,
        -59.7,
        -58.8,
        -57,
        -54.4,
        -51,
        -46.5,
        -40,
        -32,
        -23,
        -13,
        -3,
        8,
        18,
        28,
        37,
        45,
        51.5,
        56,
        58.8,
        60,
        60.5,
    ]
    body = geo.loft("mbody", [hoop(y) for y in ys], k)
    geo.shade(body, math.radians(70))
    out = [body]
    well = [(4.6 * math.cos(math.tau * i / 20), WHEEL + 11 * math.sin(math.tau * i / 20)) for i in range(20)]
    lip = [(6.2 * math.cos(math.tau * i / 20), WHEEL + 12.8 * math.sin(math.tau * i / 20)) for i in range(20)]
    out.append(
        geo.loft("mlip", [[skin(x, y, 0.05) for x, y in lip], [skin(x, y, 0.6) for x, y in well]], k, False, False)
    )
    out.append(geo.face("mwell", [skin(x, y, 0.56) for x, y in well], (0, 0.4, 1), dark))
    out.append(geo.cylinder("mwheel", 10.0, -3.6, 3.6, "x", m["red"], (WHEEL, skin(0, WHEEL).z - 5.6), 24, 1.8))
    # the buttons: a joint on each side of the middle strip, then across the back in a shallow curve
    for s in (-1, 1):
        line = [(s * 9.0, y) for y in (59.6, 57, 52, 46, 40, 34, 29)] + [(s * 9.2, 26.4), (s * 10.2, 25.2)]
        line += [(s * x, JOINT + 0.9 + 0.006 * (x - 11) ** 2) for x in (12, 15, 18, 21, 23.5, 25.5, 27, 28)]
        out.append(seam(line, 0.7, dark))
        rows = ([], [], [], [])
        for y in (-51, -46.5, -40, -32, -23, -13, -3, 8, 18, 28, 37, 45, 51.5, 56, 58.8):
            w, h = half(y), curve(TOP, y)
            for row, z in zip(
                rows, (3.4, (3.4 + curve(SIDE, y)) / 2, curve(SIDE, y), curve(SIDE, y) + 0.7), strict=True
            ):
                q = max(0.0, 1 - ((z - 2) / (h - 2)) ** P) ** (1 / P)
                row.append(geo.Vector((s * (w * q + 0.45), y, z)))
        low, mid, up, high = rows
        for a, b, mat in ((low, mid, m["side"]), (mid, up, m["side"]), (up, high, dark)):
            out += [
                geo.face("mside", [p, q, u, t], (s, 0, 0.2), mat)
                for p, q, t, u in zip(a, a[1:], b, b[1:], strict=False)
            ]
    y = -36.0
    a, b = skin(0, y - 1), skin(0, y + 1)
    d = (b - a).normalized()
    out.append(mark(m, arts, "setibm", 7.6, skin(0, y) + geo.Vector((0, -d.z, d.y)) * 0.42, (1, 0, 0), d))
    out += [geo.cylinder("mfoot", 6.0, 0.2, 1.4, "z", m["rubber"], p, 12) for p in ((-14, 44), (14, 44))]
    out.append(geo.box("mfoot", (24, 10, 1.2), (0, -46, 0.2), m["rubber"], 0))
    x, y, z = CORD
    out.append(
        ports.turned(
            "mboot",
            [(ports.circle(r, 10), d) for r, d in ((3.4, 58), (3.0, y - 4), (2.0, y))],
            m["cord"],
            x,
            z,
            False,
            True,
        )
    )
    return out


def far(k):
    return [geo.loft("f", [hoop(y, 8) for y in (-60, -54, -40, -16, 10, 34, 52, 60.5)], k)]
