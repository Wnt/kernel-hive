"""Outer shape of the Octane as functions, so that every moulding is cut from one common surface and the joints fit.
Machine frame: x to the viewer's right from the front, y back from the front (0 = the rear plates), z up, millimetres.
All numbers from solved photo cameras: octane.sources.md.
"""

import math

W = 139.5
EDGE = 126.0  # where the roof turns into the side
STEP = -91.0  # joint between the left strip and the rest, on the roof
NOTCH = -73.0  # from here to the left the rear rim is set forward
BAR = 236.0  # middle of the light bar
SLOTS = ((-246, -185), (-165, -127), (-104, -78), (-53, -40))


def table(*pts):
    """Smooth curve through (t, value) points: cubic with Catmull-Rom slopes, straight on outside."""
    ts, vs = [p[0] for p in pts], [p[1] for p in pts]
    d = [(vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]) for i in range(len(ts) - 1)]
    s = [d[0]] + [(a + b) / 2 for a, b in zip(d, d[1:], strict=False)] + [d[-1]]

    def f(t):
        t = min(max(t, ts[0]), ts[-1])
        i = max(k for k in range(len(ts) - 1) if ts[k] <= t)
        h = ts[i + 1] - ts[i]
        q = (t - ts[i]) / h
        return ((2 * q**3 - 3 * q * q + 1) * vs[i] + (q**3 - 2 * q * q + q) * h * s[i]
                + (3 * q * q - 2 * q**3) * vs[i + 1] + (q**3 - q * q) * h * s[i + 1])  # fmt: skip

    return f


seam = table((0, 1), (33, -20.4), (57, -33), (100, -52), (156, -74.8), (200, -86), (236, -91), (266, -93.8), (305, -95), (326, -94.6), (364, -93), (390, -91.4), (408, STEP))
apex = table((0, -297), (36, -299.8), (70, -306.5), (110, -314.2), (155, -320), (200, -324.9), (236, -327.5), (275, -328.6), (310, -326.5), (340, -322.3), (380, -316), (410, -309.6))
corner = table((0, -275.5), (36, -279.8), (70, -284.8), (109, -289), (155, -292), (200, -293.6), (236, -294.6), (280, -294.6), (330, -293.1), (370, -291), (410, -290))
centre = table((36, 0), (100, -30), (170, -62), (236, -86), (300, -78), (340, -66), (380, -47), (410, -38))
dip = table((36, 3.2), (66, 8.0), (110, 11.0), (240, 13.5), (330, 15.0), (403, 16.7))
side_seam = table((36, -269.5), (138, -275.7), (193, -275.2), (238, -271.3), (299, -263.5), (344, -256), (373, -248.5), (385, -246.5), (400, -246))
base_top = table((-300, 41), (-270, 38.6), (-210, 29), (-150, 24.5), (-77, 22.6), (10, 29.6))
door_back = table((STEP, -277), (0, -281), (50, -279), (87, -271), (108, -261), (120, -251), (EDGE, -245.5))


def main(x, z):
    """Depth of the door and the lower front."""
    a, e, c = apex(z), corner(z), centre(z)
    return a + (e - a) * ((x - c) / (W - c)) ** 2


def strip(x, z):
    """Depth of the left strip; it dives behind the door and runs on there as far as the recess."""
    s = seam(z)
    e = corner(z)
    if x >= s:
        return main(x, z) + dip(z)
    q = (x + W) / (s + W)
    return e + (main(s, z) + dip(z) - e) * (1 - (1 - q) ** 1.7)


def inner(x, z):
    """The bezel behind the door: 6 mm behind it, falling to the strip's depth left of the recess."""
    return main(x, z) + 6 + (dip(z) - 6) * smooth((-46 - x) / 30)


def front_foot(x):
    """Lower edge of the front."""
    return 34.6 + 5.6 * (x / W) ** 2


def roof_seam(x):
    return -193 + 8 * (x / EDGE) ** 2


def smooth(q):
    q = min(1.0, max(0.0, q))
    return q * q * (3 - 2 * q)


def roof(x, y, low=None):
    """Height of the roof; the left strip lies lower at the front and rises into it at y = -95."""
    k = (y + 190) / (136 if y < -190 else 190)
    z = 412.8 - (6.0 * k * k if y < -190 else 9.8 * k**4) - 9.6 * (x / EDGE) ** 2
    if x < STEP if low is None else low:
        z -= 5.5 * smooth((-95 - y) / 220)
    return z


SLOPE = math.atan(2 * 9.6 / EDGE)
R = (W - EDGE) / (1 - math.sin(SLOPE))
ARC = [math.pi / 2 - SLOPE, 1.12, 0.84, 0.58, 0.34, 0.15]


def ramps():
    """(foot, ridge) of each rib's slanting front face; the foot is seen deep in the slot, 7.5 mm behind the slot's end at the skin."""
    ends = [q[0] for q in SLOTS[1:]] + [SLOTS[-1][1] + 25]
    return [(b + 7.5, b + 3.5 + 0.6 * (e - b)) for (_, b), e in zip(SLOTS, ends, strict=True)]


def ribbed(y):
    """1 in a slot and on under the rib's slanting face, 0 behind the ridge; a sharp drop into the next slot."""
    for (a, _), (_, c) in zip(SLOTS, ramps(), strict=True):
        if a <= y < c:
            return 1.0
        if a - 0.8 < y < a:
            return 1 - (a - y) / 0.8
    return 0.0


def eave(y, side, w=None):
    """Side's top edge (5 points, upwards) and the roof's edge (6 points, inwards) at depth y, in a slot (w=1) or on a rib (w=0)."""
    zr = roof(side * EDGE, y)
    cx, cz = W - R, zr - R * math.cos(SLOPE)
    w = ribbed(y) if w is None else w
    a = [(W, 352), (W, 361), (W, 369), (W, cz - 3), (W, cz)]
    b = [(W, 352), (W - 0.4, 363), (W - 1.8, 369.8), (W - 4.8, 374.2), (W - 9.5, 375.6)]
    c = [(cx + R * math.cos(t), cz + R * math.sin(t)) for t in reversed(ARC)]
    d = [(W - 16.0, zr - 12.2), (W - 11.6, zr - 11.4), (W - 8.8, zr - 8.4), (W - 8.4, zr - 4.6), (W - 10.2, zr - 1.4), (EDGE, zr)]

    def mix(p, q):
        return [(side * (u[0] + (v[0] - u[0]) * w), u[1] + (v[1] - u[1]) * w) for u, v in zip(p, q, strict=True)]

    return mix(a, b), mix(c, d)
