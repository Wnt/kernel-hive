"""The two-button mouse of the press pictures of the TDZ 2000: light, egg-shaped, broad and high at the palm. Own frame: x 0 the middle, the
nose with the cord at +Y, z 0 the desk. Shape SCALED from small pictures beside the keyboard; 112 x 62 x 37 mm is an ESTIMATE."""

import math

import geo

from machines.dc5800_mouse import sheet

MID, TAIL, NOSE = -18.0, -56.0, 56.0  # the broadest place, and both ends
P = 2.25
CORD = (0.0, 62.0, 9.0)
JOINT = 4.0  # rear edge of the buttons


def end(y, power):
    """1 at the broadest place, falling to 0 at the nearer end."""
    t = (MID - y) / (MID - TAIL) if y < MID else (y - MID) / (NOSE - MID)
    return max(0.0, 1 - min(t, 1.0) ** power) ** (1 / power)


def half(y):
    return 4.0 + 27.0 * end(y, 2.3) if y < MID else 8.0 + 23.0 * end(y, 2.2) - 2.5 * ((y - MID) / 74) ** 1.5


def top(y):
    return 9.0 + 28.0 * end(y, 2.3) if y < MID else 13.0 + 24.0 * end(y, 1.55)


def skin(x, y, out=0.0):
    w, h = half(y), top(y)
    q = min(abs(x) / w, 1.0)
    return geo.Vector((x, y, 6.0 + (h - 6.0) * (1 - q**P) ** (1 / P) + out))


def hoop(y, n=16):
    w, h = half(y), top(y)
    pts = [geo.Vector((w * 0.9, y, 0.8)), geo.Vector((w, y, 3.0))]
    for i in range(n + 1):
        c, s = math.cos(math.pi * i / n), math.sin(math.pi * i / n)
        pts.append(geo.Vector((w * math.copysign(abs(c) ** (2 / P), c), y, 6.0 + (h - 6.0) * s ** (2 / P))))
    return [*pts, geo.Vector((-w, y, 3.0)), geo.Vector((-w * 0.9, y, 0.8))]


def seam(line, m, wide=0.6):
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / d * wide / 2, (b[0] - a[0]) / d * wide / 2
        left.append(skin(x + nx, y + ny, 0.16))
        right.append(skin(x - nx, y - ny, 0.16))
    return sheet("mseam", [left, right], m["seam"])


def mouse(m):
    ys = [MID - (MID - TAIL) * math.cos(math.pi / 2 * i / 9) for i in range(10)] + [
        MID + (NOSE - MID) * math.sin(math.pi / 2 * i / 10) for i in range(1, 11)
    ]
    body = geo.loft("mbody", [hoop(y) for y in ys], m["paint"])
    geo.shade(body, math.radians(70))
    out = [body]
    out.append(seam([(0, y) for y in (55, 52, 47, 40, 32, 24, 16, 9, JOINT)], m))
    out.append(seam([(x, JOINT - 0.004 * x * x) for x in (-29, -26, -22, -17, -11, -5, 0, 5, 11, 17, 22, 26, 29)], m))
    n = 14
    ring = [
        [(r * math.cos(math.tau * i / n), y, 9.0 + r * math.sin(math.tau * i / n)) for i in range(n)]
        for r, y in ((3.6, 53), (3.4, 60), (2.6, 66), (2.0, 66.5))
    ]
    out.append(geo.loft("mboot", ring, m["mouselead"]))
    geo.shade(out[-1], math.radians(50))
    return out + [geo.box("mfoot", (18, 7, 1.0), (0, y, 0), m["rubber"], 0) for y in (-40, 40)]


def far(m):
    return [geo.loft("fm", [hoop(y, 6) for y in (-56, -52, -40, -15, 12, 40, 56)], m["paint"])]
