"""Marks of the TDZ 2000, drawn from close photos: the Z, the TDZ oval, and the strokes of the raised INTERGRAPH letters."""

import math

import art

PURPLE, WHITE, BLUE = (82, 44, 80), (222, 220, 212), (34, 48, 112)

# The Z of the door in units of the oval: x by half its width, y by half its height, + up. A third number marks a sharp corner; the others
# lie on curves.
Z = [
    (-0.160, 0.705, 1), (0.437, 0.690, 1), (0.338, 0.561), (0.265, 0.467), (0.192, 0.369), (0.100, 0.212), (0.009, 0.056), (-0.032, -0.090),
    (0.000, -0.165), (0.060, -0.210), (0.130, -0.227), (0.843, -0.240, 1), (0.852, -0.256, 1), (0.843, -0.272, 1), (0.500, -0.288), (0.130, -0.325),
    (-0.150, -0.365), (-0.400, -0.420), (-0.690, -0.500, 1), (-0.718, -0.490, 1), (-0.720, -0.455, 1), (-0.540, -0.300), (-0.265, -0.038), (-0.009, 0.223),
    (0.100, 0.334), (0.174, 0.432), (0.247, 0.516), (0.276, 0.590), (0.255, 0.622), (0.200, 0.625), (0.120, 0.600), (0.000, 0.540), (-0.165, 0.430, 1),
]  # fmt: skip
# The same in the small TDZ oval, by its own half sizes.
Z2 = [
    (-0.120, 0.740, 1), (0.478, 0.670, 1), (0.326, 0.460), (0.180, 0.267), (0.052, 0.090), (-0.014, -0.094), (0.037, -0.220), (0.120, -0.262), (0.210, -0.280),
    (0.880, -0.300, 1), (0.890, -0.320, 1), (0.880, -0.340, 1), (0.200, -0.345), (-0.150, -0.365), (-0.720, -0.440, 1), (-0.745, -0.415, 1), (-0.730, -0.375, 1), (-0.366, -0.150),
    (-0.078, 0.100), (0.124, 0.294), (0.254, 0.490), (0.315, 0.595), (0.280, 0.630), (0.200, 0.630), (0.060, 0.600), (-0.125, 0.520, 1),
]  # fmt: skip
T2 = [
    (-0.860, 0.160, 1), (-0.850, 0.300, 1), (-0.780, 0.460, 1), (-0.680, 0.560, 1), (-0.530, 0.680, 1), (-0.560, 0.480, 1), (-0.620, 0.420, 1), (-0.690, -0.200, 1), (-0.800, -0.220, 1), (-0.730, 0.380, 1),
    (-0.790, 0.330, 1), (-0.815, 0.200, 1),
]  # fmt: skip
D2 = [
    (-0.500, 0.690, 1), (-0.320, 0.720, 1), (-0.200, 0.640, 1), (-0.170, 0.480, 1), (-0.210, 0.260, 1), (-0.320, 0.060, 1), (-0.480, -0.080, 1), (-0.640, -0.120, 1), (-0.600, 0.300, 1), (-0.500, 0.330, 1), (-0.530, 0.050, 1),
    (-0.430, 0.110, 1), (-0.330, 0.250, 1), (-0.290, 0.430, 1), (-0.320, 0.540, 1), (-0.400, 0.560, 1), (-0.520, 0.530, 1),
]  # fmt: skip


def z_oval(k=9, w=128, h=68):
    """Door emblem: purple all over, the oval itself is a moulded part; painted 4 times too large and shrunk."""
    return _oval([Z], k, w, h)


def tdz_oval(k=17, w=38.6, h=20.2):
    return _oval([Z2, T2, D2], k, w, h)


def curve(pts, n=6):
    """Outline with its unmarked points joined by a smooth line."""
    out = []
    for i, b in enumerate(pts):
        a, c, d = pts[i - 1], pts[(i + 1) % len(pts)], pts[(i + 2) % len(pts)]
        for k in range(n):
            t = k / n
            m = [(c[j] - a[j]) / 2 for j in (0, 1)]
            e = [(d[j] - b[j]) / 2 for j in (0, 1)]
            if len(b) > 2:
                m = [c[j] - b[j] for j in (0, 1)]
            if len(c) > 2:
                e = [c[j] - b[j] for j in (0, 1)]
            h = (2 * t**3 - 3 * t * t + 1, t**3 - 2 * t * t + t, -2 * t**3 + 3 * t * t, t**3 - t * t)
            out.append(tuple(h[0] * b[j] + h[1] * m[j] + h[2] * c[j] + h[3] * e[j] for j in (0, 1)))
    return out


def _oval(shapes, k, w, h):
    s = 3
    im = art.Image.new("RGB", (round(w * k * s), round(h * k * s)), PURPLE)
    d = art.ImageDraw.Draw(im)
    for p in map(curve, shapes):
        d.polygon([((x + 1) / 2 * im.width, (1 - y) / 2 * im.height) for x, y in p], fill=WHITE)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def _bow(cx, cy, rx, ry, a, b, n=7):
    return [
        (cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n)))
        for i in range(n + 1)
    ]


def letters():
    """INTERGRAPH as the middle lines of its strokes: x from 0 to 1486, y from 0 (foot) to 204 (top), the line under it at -34.
    Units are picture points of the maker's own logo, seen in one of its press pictures."""
    m, t, f = 102, 194, 0
    return [
        [(10, f), (10, 204)], [(66, f), (66, 200), (204, 6), (204, 204)], [(228, t), (364, t)], [(296, 204), (296, f)],
        [(506, t), (391, t), (391, 10), (506, 10)], [(391, m), (506, m)],
        [(530, f), (530, m), *_bow(598, 148, 50, 46, -90, 90), (520, t)], [(560, m - 4), (620, 70), (660, 40), (690, 0)],
        [(836, t), (752, t), *_bow(752, 102, 90, 92, 90, 270)[1:], (828, 10), (828, m), (750, m)],
        [(868, f), (868, m), *_bow(940, 148, 50, 46, -90, 90), (856, t)], [(898, m - 4), (960, 70), (1000, 40), (1030, 0)],
        [(982, f), (1070, 190), (1160, 6), (1176, 6), (1176, m), *_bow(1250, 148, 48, 46, -90, 90), (1170, t)],
        [(1335, f), (1335, 204)], [(1476, f), (1476, 204)], [(1335, m), (1476, m)], [(0, -34), (1486, -34)],
    ]  # fmt: skip
