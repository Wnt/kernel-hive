"""The hp mark of 2008, traced from the large print on the dc5800 brochure and checked against the pressed one on the case
side and the front badge. Units: hundredths of a pixel grid, y down; `X` undoes the brochure picture's sideways stretch.
Also the cells of the punched fan guard at the rear. No Blender and no Pillow in here: both stages import it.
"""

import math

X = 1.066
DISC = (703 / X, 750.0, 622.0)  # middle and radius
TOP, LOW = 45.0, 1445.0  # where the two stems and their dark sides are cut off
HIGH = LOW - TOP


def _p(*q):
    return [(x / X, y) for x, y in q]


def _arc(a, c, b, n=5):
    """Quadratic corner from a to b with its control point c."""
    return [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]


H = _p((550, 45), (712, 45), (570, 470), *_arc((680, 470), (782, 470), (747, 600)), (590, 1020), (440, 1020), (598, 562), (532, 562), (372, 1020), (208, 1020))
P = _p((870, 470), *_arc((1140, 470), (1255, 470), (1215, 600)), *_arc((1086, 960), (1062, 1030), (1000, 1030)), (830, 1030), (690, 1445), (528, 1445))
EYE = _p((1000, 560), (1070, 560), (930, 952), (865, 952))
# the dark field beside the stems, where they leave the disc
BANDS = (_p((485, 45), (785, 45), (762, 132), (700, 400), (420, 400), (455, 155)), _p((640, 1100), (840, 1100), (785, 1370), (762, 1445), (455, 1445), (492, 1352)))


def disc(n=48):
    cx, cy, r = DISC
    return [(cx + r * math.cos(math.tau * i / n), cy + r * math.sin(math.tau * i / n)) for i in range(n)]


# --- rear fan guard: three rows of openings between slim ribs that wind out from a round hub. Traced on the straightened photo
# `kotelo-takaa-02.jpg`, unrolled round the middle: the first cell of each row as (degrees clockwise seen from behind, share of
# the radius) corners, averaged over the row; the row repeats every `step` degrees.
CELLS = (
    (72.0, ((19.0, 0.330), (22.5, 0.317), (57.0, 0.317), (69.0, 0.347), (81.0, 0.402), (101.0, 0.535), (41.5, 0.535), (33.0, 0.440), (25.0, 0.370))),
    (36.0, ((14.0, 0.590), (37.5, 0.587), (43.0, 0.635), (51.5, 0.770), (27.5, 0.780), (20.0, 0.690))),
    (36.0, ((33.75, 0.832), (57.5, 0.832), (62.5, 0.870), (69.5, 1.0), (43.0, 1.0), (37.0, 0.910))),
)


def grown(pts, d):
    """A clockwise outline moved outwards by d."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        na, nb = ((o[1] - q[1], q[0] - o[0]) for o, q in ((a, p), (p, b)))
        la, lb = math.hypot(*na), math.hypot(*nb)
        na, nb = (na[0] / la, na[1] / la), (nb[0] / lb, nb[1] / lb)
        k = -d / max(0.5, 1 + na[0] * nb[0] + na[1] * nb[1])
        out.append((p[0] + (na[0] + nb[0]) * k, p[1] + (na[1] + nb[1]) * k))
    return out


def eased(pts, corner, t):
    """Each marked corner replaced by a short curve that starts t before it."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % n]
        turn = math.atan2((p[0] - ax) * (by - p[1]) - (p[1] - ay) * (bx - p[0]), (p[0] - ax) * (bx - p[0]) + (p[1] - ay) * (by - p[1]))
        if not corner[i] or abs(turn) < 0.6:  # a mere bend in a rib needs no rounding
            out.append(p)
            continue
        ends = []
        for q in (pts[i - 1], pts[(i + 1) % n]):
            ln = math.dist(p, q)
            f = min(t, ln * 0.45) / ln
            ends.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        out += _arc(ends[0], p, ends[1], 2)
    return out


def guard(cx, cz, r):
    """Openings of the guard as lists of (u, z), u to the viewer's right from behind; corners rounded, sides curved."""
    out = []
    for step, cell in CELLS:
        fine, corner = [], []
        for i, (a, q) in enumerate(cell):
            b, w = cell[(i + 1) % len(cell)]
            for k in range(n := max(1, round(abs(b - a) * q / 6))):
                fine.append((a + (b - a) * k / n, q + (w - q) * k / n))
                corner.append(k == 0)
        for i in range(round(360 / step)):
            pts = [(cx + r * q * math.sin(math.radians(a + i * step)), cz + r * q * math.cos(math.radians(a + i * step))) for a, q in fine]
            out.append(eased(grown(pts, 0.35), corner, 1.0))
    return out
