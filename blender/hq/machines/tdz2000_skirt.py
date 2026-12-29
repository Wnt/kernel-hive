"""Skirt round the foot of the TDZ 2000: a rounded front with a sloping face, and two sides whose upper edge falls towards the front, with a
fan of long flat ribs behind. Tower frame of tdz2000_dim.py."""

import math

from machines.tdz2000_dim import DEPTH, HALF, SEAM, grid, spread, table

UPPER = [
    (-30, 57.0),
    (0, 58.0),
    (12, 63.0),
    (25, 72.0),
    (66, 88.0),
    (121, 100.0),
    (209, 106.0),
    (304, 110.0),
    (395, 105.0),
    (513, 95.0),
]
LOWER = [(46, 0.0), (90, 15.0), (148, 29.0), (200, 43.0), (300, 62.0), (400, 76.0), (513, 87.0)]
# (share of the height, how far out at the sides, how far out in front)
SECTION = [(1.0, 0.0, 19.5), (0.985, 1.8, 21.5), (0.93, 3.6, 23.0), (0.8, 5.0, 24.4), (0.6, 6.2, 26.4), (0.4, 7.0, 28.2), (0.2, 7.4, 29.2), (0.05, 7.0, 29.0), (0.0, 6.2, 27.8)]  # fmt: skip
R = 24.0
RIBS = (60.0, 40.0, 18.0, 0.0)  # heights of the ribs' lines at the rear; they meet at MEET
MEET = (148.0, 3.0)


def low_front(x):
    """The front edge arches up in the middle."""
    return 9.0 * max(0.0, 1 - (x / 82.0) ** 2) ** 1.3


def front_y(x, z):
    """Face of the front slope at height z."""
    lo = low_front(x)
    t = (z - lo) / (58.0 - lo)
    for a, b in zip(SECTION, SECTION[1:], strict=False):
        if t >= b[0]:
            k = (t - b[0]) / (a[0] - b[0])
            return -(b[2] + (a[2] - b[2]) * k)
    return -SECTION[-1][2]


def path(level, front):
    """Points of one level: (x, y, z). The front runs from the left seam round to the right one; a side from seam to rear, right side."""
    t, side, out = level
    cx, cy = HALF + side - R, -out + R
    if not front:
        pts = [(HALF + side, y) for y in (*spread(SEAM, 210, 9), *spread(210, DEPTH, 7)[1:])]
    else:
        ring = [(cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a))) for a in spread(0, 90, 7)]
        half = [(HALF + side, SEAM), (HALF + side, (SEAM + cy) / 2), *ring]
        mid = [(cx * q, -out) for q in (0.8, 0.6, 0.4, 0.2)]
        half += mid
        pts = [*[(-x, y) for x, y in half], (0.0, -out), *half[::-1]]
    done = []
    for x, y in pts:
        hi = table(UPPER, y)
        lo = low_front(x) if front and y < -10 else (table(LOWER, y) if y > LOWER[0][0] else 0.0)
        done.append((x, y, lo + (hi - lo) * t))
    return done


def front(m):
    rows = [path(q, True) for q in SECTION]
    a = [(x * 0.97, y + 6, z) for x, y, z in rows[0]]
    return [
        grid(
            "skirt",
            [a, *rows],
            m["blue"],
            lambda p: (p.x if abs(p.x) > 90 else 0, -30.0 if p.y < 0 else 0, 8),
            angle=50,
        )
    ]


def side(m, s):
    """One side with its ribs."""
    k = m["blue"]
    rows = [[(s * x, y, z) for x, y, z in path(q, False)] for q in SECTION]
    out = [grid("skirt", rows, k, (s, 0, 0.15), angle=50)]
    top = [(q[0], q[1], q[2]) for q in rows[0]]
    end = [r[-1] for r in rows]
    out.append(grid("skirt_end", [end, [(s * (HALF - 1.5), y, z) for _x, y, z in end]], k, (0, 1, 0)))
    ys = spread(LOWER[0][0], DEPTH, 14)

    def line(i, y):
        if i == 0:
            return table(LOWER, y)
        h = RIBS[i - 1]
        t = (y - MEET[0]) / (DEPTH - MEET[0])
        return max(0.0, min(MEET[1] + (h - MEET[1]) * t, table(LOWER, y))) if t > 0 else 0.0

    for i in range(4):  # each rib slopes outwards and ends in a small step
        a = [(s * (HALF + 0.6), y, line(i, y)) for y in ys]
        b = [(s * (HALF + 3.0), y, line(i + 1, y) + 0.6 * (i < 3)) for y in ys]
        c = [(s * (HALF + 0.6), y, line(i + 1, y)) for y in ys]
        b = [(p[0], p[1], min(p[2], q[2])) for p, q in zip(b, a, strict=True)]
        out.append(grid("rib", [a, b, c], k, (s, 0, 0.1), angle=25))
        out.append(grid("rib_end", [[a[-1], b[-1], c[-1]], [(s * HALF - s, DEPTH, a[-1][2]), (s * HALF - s, DEPTH, b[-1][2]), (s * HALF - s, DEPTH, c[-1][2])]], k, (0, 1, 0)))  # fmt: skip
    return out + [grid("skirt_lip", [top, [(s * (HALF - 0.5), y, z) for _x, y, z in top]], k, (0, 0, 1))]


__all__ = ["front", "front_y", "side"]
