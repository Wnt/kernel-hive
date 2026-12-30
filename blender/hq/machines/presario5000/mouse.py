"""Compaq wheel mouse of the Presario 5000 set, made by Logitech (M-S69). Local frame: x 0 the middle, y towards
the cord, z 0 the desk. Plan and layout from listing 407218902937, photos 07, 08 and 16; size SCALED, height ESTIMATE.
"""

import math

import geo

W = [(-59, 1.5), (-58, 8.0), (-56, 11.8), (-53, 15.0), (-47.3, 19.8), (-41, 23.6), (-35.6, 25.8), (-24, 28.7), (-6.4, 30.6), (11, 30.5), (23, 29.8), (34.6, 28.6), (46.3, 26.6), (52, 25.4),
     (55.5, 24.7), (57.3, 24.0), (58, 23.0)]  # fmt: skip
H = [(-59, 7), (-58, 12.5), (-56, 16.4), (-53, 20.0), (-47.3, 25.0), (-41, 29.0), (-35.6, 31.4), (-24, 34.4), (-6.4, 36.4), (11, 35.2), (23, 32.0), (34.6, 28.0), (46.3, 23.0), (52, 20.2),
     (55.5, 18.2), (57.3, 16.0), (58, 13.0)]  # fmt: skip
HALF = (0.0, 0.2, 0.4, 0.58, 0.74, 0.86, 0.93)  # the stations across the top; the last is its edge over the side wall
CORD = (0.0, 57.0, 9.0)


def _at(tab, y):
    for (a, p), (b, q) in zip(tab, tab[1:], strict=False):
        if y <= b:
            return p + (q - p) * max(0.0, (y - a) / (b - a))
    return tab[-1][1]


def bow(x, w):
    """The front end is a shallow arc in plan: its two corners stand back from the middle."""
    return 6.0 * (x / w) ** 2


def top(x, y, lift=0.0):
    w, h = _at(W, y), _at(H, y)
    edge = 6.0 + (h - 6.0) * 0.6
    over = min(1.0, max(0.0, abs(x) / w - HALF[-1]) / (1 - HALF[-1]))  # beyond the edge: down the wall
    return edge + (h - edge) * max(0.0, 1 - (x / (w * HALF[-1])) ** 2) - (edge - 6.0) * over + lift


def body(m):
    """The shell: a vaulted top with an edge along both sides, and steep walls under it."""
    loops = []
    for y, w in W:
        f = max(0.0, (y - 20) / 38)
        half = [(w, 6.0), (w * 0.985, 6.0 + (top(w * HALF[-1], y) - 6.0) * 0.55), *((w * q, top(w * q, y)) for q in reversed(HALF))]
        loops.append([geo.Vector((x, y - f * bow(x, w), z)) for x, z in [*half, *((-x, z) for x, z in half[-2::-1])]])
    shell = geo.loft("mtop", loops, m["cream"])
    under = [[geo.Vector((p.x * k, p.y * k2, z)) for p in ([r[0] for r in loops] + [r[-1] for r in reversed(loops)])] for k, k2, z in ((0.985, 1, 6.2), (0.985, 0.995, 3.0), (0.93, 0.96, 1.0))]
    return [shell, geo.loft("mbase", under, m["base"])]


def groove(name, pts, m, rad=0.32):
    p = []
    for x, y in pts:
        f = max(0.0, (y - 20) / 38)
        p.append((x, y - f * bow(x, _at(W, y)), top(x, y, 0.02)))
    return geo.tube(name, p, rad, m["dark"], 4, 2)


def mouse(m, arts):
    out = body(m)
    out.append(groove("mseam", [(-28.75, 33.4), (-26.9, 31.4), (-20, 26), (-12, 22.6), (0, 21.0), (12, 22.6), (20, 26), (26.9, 31.4), (28.75, 33.4)], m))
    out.append(groove("msplit", [(0, 21), (0, 27.6)], m, 0.4))
    out.append(groove("msplit", [(0, 43.2), (0, 50), (0, 56.6)], m, 0.4))
    y, z = 35.4, top(0, 35.4)
    a = math.degrees(math.atan2(top(0, 43) - top(0, 28), 15))

    def oval(k, lift, grow=0.0):
        """Outline of the wheel's visible part, bent like the wheel itself."""
        return geo.xy([(p * k, q * k) for p, q in geo.rrect(9.8 + grow, 14.2 + grow, 4.7 + grow / 2, 4)], lambda _x, q: lift - q * q / 34)

    parts = [geo.loft("mslot", [oval(1, 1.0, 1.5), oval(1, 1.05, 0.0)], m["dark"], False, False), geo.loft("mwheel", [oval(1.0, 0.6), oval(0.95, 1.3), oval(0.78, 1.7), oval(0.4, 1.9)], m["wheel"], False, True)]
    out += [geo.move(p, (0, y, z), (a, 0, 0)) for p in parts]
    rect, asp = arts["mmark"]

    def at(u, v):
        x = -14.2 + u * 21
        yy = 15.6 + v * 21 / asp + 0.0 * u
        return geo.Vector((x, yy, top(x, yy, 0.12)))

    out.append(geo.wrap_decal("d_mmark", at, m["decal"], rect, 8, 3))
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        x, yy = (sx * 18.5, 45) if sy > 0 else (sx * 15, -33)
        out.append(geo.cylinder("mpad", 4.2, 0, 1.4, "z", m["rubber"], (x, yy), 10))
    out.append(geo.cylinder("mring", 19, 0.8, 1.2, "z", m["base"], (0, -4), 28))
    out.append(geo.cylinder("mball", 7.4, 0.5, 0.9, "z", m["ball"], (0, -4), 18))
    out.append(geo.cylinder("mrelief", 2.8, 54, 64, "y", m["cord"], (0, CORD[2]), 10))
    return out


def far(mat):
    pts = [(W[i][1] * s, W[i][0]) for s, r in ((1, range(len(W))), (-1, range(len(W) - 1, -1, -1))) for i in r][::2]
    a = geo.xy(pts, 1)
    b = [geo.Vector((x, y, 6 + (_at(H, y) - 6) * 0.5)) for x, y in pts]
    c = [geo.Vector((x * 0.55, y * 0.86, top(x * 0.55, y * 0.86))) for x, y in pts]
    return [geo.loft("f", [a, b, c], mat, False)]
