"""The mouse in the B180L photos c38 and c02: nearly straight across the front, hollow on the left, round and
narrower behind, with short buttons, a round collar for the lead and a low joint line.  hp.py's older mouse stays with the c3700.
Sources: b160l.sources.md, "Second look".
"""

import math

import geo
from parts import mark

# y towards the lead, left and right edge there, mm; the width is scaled from c38, the length is an ESTIMATE
EDGE = [(58, -13, 14), (56.6, -22, 23), (53, -28, 28.6), (46, -31, 31.2), (34, -31.4, 32.4), (20, -30.4, 33), (4, -28.8, 33.2),
        (-12, -27.6, 32.8), (-26, -26.6, 31.4), (-38, -24.4, 28.6), (-48, -19.4, 23.4), (-55, -11.6, 15.4), (-58, -2.4, 6)]  # fmt: skip
SEAM = [(-40, 38.6), (-20, 40), (0, 40.6), (20, 40), (40, 38.6)]  # joint between buttons and back
CX, CY = 1.0, -2.0


def outline(k=1.0, n=56):
    """Even points round the edge, k times its size about the middle."""
    pts = [(r, y) for y, _, r in EDGE] + [(x, y) for y, x, _ in reversed(EDGE)]
    m, fine = len(pts), []
    for i in range(m):  # a smooth closed curve through the table
        a, b, c, d = (pts[(i + j) % m] for j in (-1, 0, 1, 2))
        for t in (0, 0.25, 0.5, 0.75):
            fine.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t
                                     + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t**3) for q in (0, 1)))  # fmt: skip
    fine.append(fine[0])
    run = [0.0]
    for p, q in zip(fine, fine[1:], strict=False):
        run.append(run[-1] + math.dist(p, q))
    out, j = [], 0
    for i in range(n):
        s = run[-1] * i / n
        while run[j + 1] < s:
            j += 1
        f = (s - run[j]) / max(run[j + 1] - run[j], 1e-9)
        x, y = (fine[j][q] + (fine[j + 1][q] - fine[j][q]) * f for q in (0, 1))
        out.append((CX + (x - CX) * k, CY + (y - CY) * k))
    return out


def dome(k, y):
    """Height at outline scale k: highest behind the middle, lower at the buttons."""
    ridge = 35.5 - 0.0042 * (y + 10) ** 2
    return 9 + (ridge - 9) * max(0.0, 1 - k**2.8) ** (1 / 2.1)


def mouse(m, arts):
    low = (
        (0.93, 1),
        (0.98, 2.4),
        (1, 5),
        (1, 7.2),
        (0.965, 7.3),
        (0.965, 8.1),
        (1, 8.3),
    )  # the joint line runs round low down
    loops = [geo.xy(outline(q), z) for q, z in low]
    for k in (0.997, 0.985, 0.96, 0.925, 0.875, 0.8, 0.7, 0.57, 0.42, 0.26, 0.1):
        loops.append(geo.xy(outline(k), lambda x, y, k=k: dome(k, y)))
    body = geo.loft("mbody", loops, m["mouse"])
    band = SEAM + [(x, y - 0.7) for x, y in reversed(SEAM)]
    geo.cut(body, [geo.prism("g", band, "z", 12.5, 60, m["dark"])], m["dark"])
    geo.cut(body, [geo.box("g", (0.9, 7, 40), (0.6, 43.6, 15), m["dark"], 0)], m["dark"])
    ring = [(7.6 * math.cos(a), 7.6 * math.sin(a)) for a in (math.pi * (1 + i / 12) for i in range(13))]
    ring += [(x * 0.88, y * 0.88) for x, y in reversed(ring)]
    geo.cut(body, [geo.prism("g", [(0.6 + x, 54 + y) for x, y in ring], "z", 12, 60, m["dark"])], m["dark"])
    geo.shade(body, math.radians(58))
    _, at, n, _ = body.ray_cast((-18.5, 29, 60), (0, 0, -1))
    right, up = (n.z, 0, -n.x), (0, n.z, -n.y)
    logo = mark(m, arts, "hplogo", 4.8, tuple(at + n * 0.35), right, up)
    boot = geo.cylinder("boot", 2.6, 50, 62, "y", m["cable"], (0.6, 11), 14, 0.6)
    return [body, logo, boot]


def far_mouse(m):
    return [
        geo.loft("f", [geo.xy(outline(q, 14), z) for q, z in ((0.97, 2), (1, 9), (0.8, 24), (0.4, 33))], m["mouse"])
    ]
