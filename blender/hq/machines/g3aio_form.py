"""The outside shape of the Power Macintosh G3 All-in-One as formulas, millimetres: x = 0 the middle, y = 0 the foremost point of the
front, z = 0 the desk. Worked out from six photographs solved together and scaled to Apple's 402 x 498 x 450 mm; g3aio.sources.md.

`side(y, z)`: half the width; `front(x, z)`: depth of the front; `corner(z)`: the curve between the two; `wave(y)`: upper edge of the
painted side; `bottom(y)`: its lower edge; `lid(x, y)`: height of the translucent top; `seam(z)`: depth of the upright joint between
front and side.
"""

import math

WIDE, SLOPE, LONG = 205.0, 0.098, 430.0
BOW = 700.0  # radius of the front
JOINT = 195.5  # height of the joint between tube bezel and front door
TURN = 75.0  # the front corners end here
REAR, SIDE_END = 447.0, 434.0
RIM = 410.0  # height of the joint between the top and the rear panel
FOOT = 96.0  # lower edge of the rear panel

NARROW = [
    (50, 34.0),
    (71, 31.0),
    (109, 28.0),
    (150, 23.4),
    (192, 18.0),
    (218, 14.0),
    (252, 9.0),
    (286, 4.4),
    (319, 1.2),
    (351, 0.0),
    (385, 0.4),
    (413, 1.6),
    (458, 4.4),
    (472, 5.6),
    (500, 8.0),
]
LEAN = [(50, 10.0), (65, 8.5), (95, 5.6), (126, 3.2), (160, 1.2), (200, 0.0), (440, 0.0), (466, -0.6), (500, -0.6)]
WAVE = [(20, 465.5), (42, 461.0), (57, 457.5), (76, 453.5), (95, 448.2), (125, 435.6), (155, 422.6), (185, 414.7), (220, 411.6), (250, 413.4), (273, 417.8), (300, 423.8), (327, 430.8), (353, 437.4), (374, 441.4),
        (392, 442.4), (405, 439.6), (414, 433.6), (422, 422.0), (428, 408.0), (434, 392.0)]  # fmt: skip
BOTTOM = [(30, 74.0), (66, 76.0), (100, 78.0), (176, 80.0), (218, 84.5), (262, 92.0), (350, 97.4), (440, 97.5)]
SCOOP = [
    (96, 79.0),
    (99, 88.0),
    (107, 98.0),
    (124, 105.0),
    (146, 109.0),
    (177, 110.4),
    (218, 108.0),
    (262, 104.0),
    (310, 101.4),
    (345, 98.6),
]
SEAM = [(50, 43.0), (75, 44.0), (195, 50.0), (260, 56.0), (350, 60.0), (430, 53.0), (468, 42.0), (500, 40.0)]
CREST = [
    (18, 485.8),
    (40, 488.2),
    (70, 491.6),
    (110, 496.0),
    (160, 498.0),
    (220, 494.0),
    (280, 484.6),
    (340, 470.0),
    (390, 453.0),
    (420, 438.0),
    (436, 426.0),
    (443, 418.0),
    (447, 410.0),
]
DIP = [(18, 0.0), (80, 4.0), (160, 9.0), (300, 11.0), (390, 8.0), (440, 1.5), (447, 0.0)]


def at(table, v):
    """Smooth curve through a table (monotone cubic, so that nothing overshoots)."""
    n = len(table)
    if v <= table[0][0]:
        return table[0][1]
    if v >= table[-1][0]:
        return table[-1][1]
    i = next(i for i in range(n - 1) if v <= table[i + 1][0])

    def rise(j):
        return (table[j + 1][1] - table[j][1]) / (table[j + 1][0] - table[j][0])

    def tangent(j):
        if j in (0, n - 1):
            return rise(0) if j == 0 else rise(n - 2)
        a, b = rise(j - 1), rise(j)
        return 0.0 if a * b <= 0 else 2 * a * b / (a + b)

    h = table[i + 1][0] - table[i][0]
    t = (v - table[i][0]) / h
    p, q = table[i][1], table[i + 1][1]
    return (
        (2 * t**3 - 3 * t**2 + 1) * p
        + (t**3 - 2 * t**2 + t) * h * tangent(i)
        + (3 * t**2 - 2 * t**3) * q
        + (t**3 - t**2) * h * tangent(i + 1)
    )


def seam(z):
    return at(SEAM, z)


def wave(y):
    return at(WAVE, y)


def bottom(y):
    return at(BOTTOM, y)


def front(x, z):
    return at(LEAN, z) + x * x / (2 * BOW)


def _straight(y, z):
    return WIDE - SLOPE * y - at(NARROW, z) * (1 - y / LONG)


def corner(z, t):
    """Point (x, y) of the front corner, t = 0 on the front to 1 on the side."""
    w = _straight(TURN, z)
    xc = w - 30.0
    a = (xc, front(xc, z))
    d = (TURN - a[1]) * 0.6
    b = (xc + 18.0, a[1] + 18.0 * xc / BOW)
    c = (_straight(TURN - d, z), TURN - d)
    e = (w, TURN)
    u = 1 - t
    return tuple(
        u**3 * p + 3 * u * u * t * q + 3 * u * t * t * r + t**3 * s for p, q, r, s in zip(a, b, c, e, strict=True)
    )


def side(y, z):
    if y >= TURN:
        return _straight(y, z)
    lo, hi = 0.0, 1.0
    for _ in range(26):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if corner(z, m)[1] < y else (lo, m)
    return corner(z, lo)[0]


def plan(z, y_end, n=9, k=7):
    """Half the outline at height z from the middle of the front to depth y_end on the side: n points on the front, k round the corner."""
    lo, hi = 0.0, 1.0
    for _ in range(26):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if corner(z, m)[1] < y_end else (lo, m)
    xc = corner(z, 0)[0]
    out = [(xc * i / n, front(xc * i / n, z)) for i in range(n)]
    return out + [corner(z, lo * i / k) for i in range(k + 1)]


def surface(x, z):
    """Depth of the front and of its corner at x."""
    xc = corner(z, 0)[0]
    if abs(x) <= xc:
        return front(x, z)
    lo, hi = 0.0, 1.0
    for _ in range(26):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if corner(z, m)[0] < abs(x) else (lo, m)
    return corner(z, lo)[1]


def brow(x):
    """Depth of the joint between the bezel and the translucent top at x."""
    return 20.5 + x * x / 1300.0


def lid_side(y):
    """Half the width of the translucent top at depth y: it follows the painted side, then turns round the rear corner."""
    if y <= SIDE_END + 1:
        return side(y, max(wave(y), RIM))
    r = REAR - SIDE_END - 1
    return _straight(SIDE_END, RIM) - r + math.sqrt(max(0.0, r * r - (y - SIDE_END - 1) ** 2))


def lid(x, y):
    """Height of the translucent top: two ridges with a dip between them, steep at both sides."""
    e = max(wave(y), RIM) if y < REAR else RIM
    c = max(at(CREST, y), e)
    q = min(1.0, abs(x) / lid_side(y))
    p = 4.0 - 1.5 * min(1.0, max(0.0, (y - 30) / 130))  # flat over the bezel, a soft cushion behind it
    z = e + (c - e) * max(0.0, 1 - q**p) ** 0.5
    if abs(x) < 84:
        z -= at(DIP, y) * 0.5 * (1 + math.cos(math.pi * x / 84))
    return max(z, RIM)


def girth(x, y, n=16):
    """Way along the top's skin from the middle to x at depth y."""
    s, at0 = 0.0, lid(0, y)
    for i in range(1, n + 1):
        z = lid(x * math.sin(math.pi / 2 * i / n), y)
        s += math.hypot(abs(x) * (math.sin(math.pi / 2 * i / n) - math.sin(math.pi / 2 * (i - 1) / n)), z - at0)
        at0 = z
    return math.copysign(s, x)


def way(y, n=60):
    """Way along the crest from y = 0 to y."""
    s, a = 0.0, at(CREST, 0)
    for i in range(1, n + 1):
        b = at(CREST, y * i / n)
        s += math.hypot(y / n, b - a)
        a = b
    return s


def rear_plan(inset=0.0, n=6):
    """Half the outline of the rear panel, from under the end of the side to the middle."""
    w = _straight(SIDE_END, 200)
    r = REAR - SIDE_END - 1
    cx, cy = w - r, SIDE_END + 1
    out = [(w - inset - 0.7, SIDE_END - 8.0), (w - inset - 0.7, SIDE_END + 0.4)]
    for i in range(1, n + 1):
        t = math.pi / 2 * i / n
        out.append((cx + (r - inset) * math.cos(t), cy + (r - inset) * math.sin(t)))
    return out
