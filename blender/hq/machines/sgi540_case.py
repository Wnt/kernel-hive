"""Outer case of the Silicon Graphics 540: grey front cover with its sliding panel, blue side cover, grey roof and side, floor and feet.

Shapes and sources: sgi540_kit.py, sgi540.sources.md."""

import math

import geo

from machines import sgi540_kit as k
from machines.fuel_kit import chain, inset, skin, smooth
from machines.sgi540_kit import FOOT, F

FRONT = [(-104, FOOT + 2), (-111, 184), (-113, 302), (-110, 391), (-102, 503), (-93, 597), (-86, 638), (-62, 654.5), (-50, 657), (-28, 659.4), (-5, 660), (21, 658.6),
         (51, 652), (77, 641), (98, 625), (108, 609), (113, 594), (115.5, 568), (118, 503), (120.6, 420), (121, 317), (118.6, 214), (114, 125), (107.5, 55), (105, FOOT + 2)]  # fmt: skip
DOOR = [F(*p) for p in ((608, 152), (680, 141), (760, 138), (850, 145), (950, 172), (1040, 225), (1095, 300), (1118, 370), (1115, 440), (1085, 510), (1030, 565), (950, 605), (850, 628),
                        (770, 634), (680, 630), (585, 618))]  # fmt: skip
LEFT = -76.0  # left edge of the opening, under the blue cover
SLIDE = 10.4  # degrees the panel turns about the front's own centre
CENTRE = (0.0, 720.0 + k.PROUD, k.MID)
DROP = (0.0, 6.0, 0.0)
SLOTS = [472.0 - 28.0 * i for i in range(16)]


def outline(grow=0.0):
    pts = smooth(DOOR, 8)
    top, low = pts[0][1] - 1.0, pts[-1][1] + 1.5
    ring = chain(pts, [(LEFT, low)], [(LEFT, top)], r=4.0, step=9.0)[::-1]  # counter-clockwise for `inset`
    return inset(ring, -grow) if grow else ring


def door_y(x, z):
    """The panel lies a little deeper than the cover, with the finger scoop along its upper edge."""
    return k.front(x, z) + 0.8


def slot_end(z):
    """The slots end behind the blade's edge: the straight front photo shows none of them."""
    return k.joint(z) - k.lerp([(40, 3), (260, 5), (480, 9)], z)


def cover_line():
    """Outline of the front cover, counter-clockwise, its two lower corners rounded by more than the edge radius."""
    r, z = 14.0, FOOT + 2
    turn = [math.pi / 2 * i / 6 for i in range(7)]
    left = [(-90.6 - r * math.sin(a), z + r - r * math.cos(a)) for a in turn]
    right = [(92.4 + r * math.cos(a), z + r - r * math.sin(a)) for a in turn]
    return [*left, *[p for p in smooth(FRONT, 9) if p[1] > z + r + 4], *right][::-1]


def front_cover(m):
    body = k.moulding("frontcover", cover_line(), k.front, k.seam, m["slate"], 12.0, 2.6, 26.0)
    hole = outline(0.5)
    geo.cut(body, [geo.prism("s", hole, "y", -20, 160, None)], m["slate"])
    cut = []
    for z in SLOTS:
        x1 = slot_end(z)
        pts = [
            (-140, z - 7),
            (x1 - 7, z - 7),
            (x1 - 2, z - 5),
            (x1, z - 0.5),
            (x1 - 2, z + 4),
            (x1 - 8, z + 7),
            (-140, z + 7),
        ]
        cut.append(geo.prism("s", pts, "y", -20, 70, None))
    geo.cut(body, cut[:-1], m["slate"])
    geo.cut(body, cut[-1:], m["slate"])
    geo.shade(body, math.radians(32))
    # the wall round the opening
    ring, inner = hole, inset(hole, -1.6)
    loops = [[(x, k.front(x, z) + 0.6, z) for x, z in ring], [(x, k.front(x, z) + 5.0, z) for x, z in ring],
             [(x, k.front(x, z) + 5.0, z) for x, z in inner], [(x, k.front(x, z) + 1.2, z) for x, z in inner]]  # fmt: skip
    rim = geo.loft("frontcover", [*loops, loops[0]], m["slate"], False, False)
    lx, lz = F(1055, 198)
    geo.cut(
        body,
        [
            geo.move(
                geo.box("s", (13.2, 60, 2.6), (0, 0, -1.3), None, 1.2, 2), (lx, k.front(lx, lz) + 10, lz), (0, 33, 0)
            )
        ],
        m["black"],
    )
    lamp = geo.move(
        geo.box("lamp", (12.8, 2.2, 2.2), (0, 0, -1.1), m["lampoff"], 0.9, 2),
        (lx, k.front(lx, lz) + 1.7, lz),
        (0, 33, 0),
    )
    return [body, rim], [lamp]


SCOOP = [
    F(*p) for p in ((645, 146), (683, 176), (791, 176), (908, 196), (991, 226), (1057, 276), (1099, 330), (1117, 397))
]


def door(m):
    """The sliding panel. Along its upper edge runs the recess for the fingers: from a crisp line the surface falls back towards the edge."""
    ring = outline(-0.6)
    line = [SCOOP[0], *smooth(SCOOP[1:], 6)]
    i, j = (min(range(len(ring)), key=lambda n: math.dist(ring[n], p)) for p in (line[-1], line[0]))
    arc = ring[i : j + 1] if i < j else [*ring[i:], *ring[: j + 1]]  # upper edge, from the right to the left
    rest = ring[j + 1 : i] if j < i else [*ring[j + 1 :], *ring[:i]]
    face = [*rest, arc[0], *line[-2:0:-1], arc[-1]]
    ob = skin(
        "slidepanel", face, door_y, m["slate"], back=lambda x, z: door_y(x, z) + 4.0, r=0.7, wall=0, seg=1, step=9.0
    )
    geo.shade(ob, math.radians(35))

    def along(pts, t):
        size = [math.dist(p, q) for p, q in zip(pts, pts[1:], strict=False)]
        t *= sum(size)
        for p, q, d in zip(pts, pts[1:], size, strict=False):
            if t <= d:
                return p[0] + (q[0] - p[0]) * t / d, p[1] + (q[1] - p[1]) * t / d
            t -= d
        return pts[-1]

    low = [arc[0], *line[-2:0:-1], arc[-1]]
    n = 34
    rows = []
    for f, deep in ((0.0, 0.3), (0.25, 2.6), (0.5, 4.8), (0.75, 6.4), (1.0, 7.2), (1.0, 9.0)):
        row = []
        for q in range(n + 1):
            (a, b), (c, d) = along(low, q / n), along(arc, q / n)
            x, z = a + (c - a) * f, b + (d - b) * f
            row.append((x, door_y(x, z) + deep * min(1.0, q / 9, (n - q) / 2), z))
        rows.append(row)
    dip = geo.loft("slidepanel", rows, m["slate"], False, False, False)
    geo.shade(dip, math.radians(50))
    return [ob, dip]


def bow(p, q, n):
    return [p + (q - p) * i / n for i in range(n + 1)]


def blue_cover(m):
    """Blade and side in one ring lofted upwards, and the sloping top."""
    rows = []
    n, wall = 14, 3.0
    levels = [0.0, 0.004, *[i / n for i in range(1, n)], 0.996, 1.0]
    for f in levels:
        pull = 1.2 if f in (0.0, 1.0) else 0.0
        mid = FOOT + (652 - FOOT) * f

        def z_at(x, y, f=f):
            return k.blue_low(x) + (k.blue_top(x, y) - k.blue_low(x)) * f

        xj, xr = k.joint(mid), k.lerp(k.RIDGE, mid)
        outer, inner = [], []
        for x in bow(xj, xr + 3, 5):
            y = k.blade(x, mid)
            outer.append((x, y + pull, z_at(x, y)))
            inner.append((x, y + wall, z_at(x, y)))
        outer[0] = (xj - 1.0, outer[0][1], outer[0][2])
        outer.insert(0, (xj, k.blade(xj, mid) + 1.2 + pull, outer[0][2]))
        inner.insert(0, (xj, k.blade(xj, mid) + wall, inner[0][2]))
        y0, y1 = k.blade(xr, mid) + 2.0, k.rear(mid)
        ys = [y0, *bow(y0 + 12, 330, 5), *bow(340, 392, 5), *bow(415, y1 - 1.2, 4), y1]
        for j, y in enumerate(ys):
            x = k.blue_side(y, mid)
            end = 1.0 if j == len(ys) - 1 else 0.0
            outer.append((x + pull + end, y, z_at(x, y)))
            inner.append((x + wall, max(y, k.blade(xr, mid) + wall + 1), z_at(x, y)))
        rows.append(outer + inner[::-1])
    side = geo.loft("bluecover", rows, m["blue"])
    geo.shade(side, math.radians(24))
    loops = []
    a = [95.0, 97.0, *bow(125, 540, 9), 558.5, 560.0]
    for i, y in enumerate(a):
        t = (y - 95) / 465
        x0, x1 = k.blue_side(max(y, 100), 652) + 0.6, -50 - 15 * t
        dn = 1.0 if i in (0, len(a) - 1) else 0.0
        xs = bow(x0, x1, 3)
        if i < 2:
            yy = [k.blade(x, k.blue_top(x, 95)) + 0.3 + 2 * i for x in xs]
        else:
            yy = [y] * 4
        up = [(x, w, k.blue_top(x, y) + 0.2 - dn) for x, w in zip(xs, yy, strict=True)]
        low = [(x, w, z - 3.0 + dn) for x, w, z in up]
        lip = [(x1, yy[-1], low[-1][2] - 5.0), (x1 - 2, yy[-1], low[-1][2] - 5.0)]
        loops.append([*up, *lip, (x1 - 2, yy[-1], low[-1][2]), *low[2::-1]])
    top = geo.loft("bluecover", loops, m["blue"])
    geo.shade(top, math.radians(24))
    return [side, top]


def shell(m, i0, i1, name):
    """Roof or side of the grey case, a hollow moulding from the seam to the rear."""
    ts = [0.0, 0.004, *bow(0.1, 0.9, 7), 0.985, 1.0]
    rows = []
    fine = []
    for i in range(i0, i1):
        near = 3 if 2 <= i <= 9 else 2 if i < 2 else 1
        fine += [(i, j / near) for j in range(near)]
    fine.append((i1 - 1, 1.0))
    lines = []
    for t in ts:
        line = []
        for i, u in fine:
            p, q = k.section_point(i, t), k.section_point(i + 1, t)
            r, s = k.section_point(max(0, i - 1), t), k.section_point(min(len(k.AT_SEAM) - 1, i + 2), t)
            line.append(
                tuple(
                    0.5
                    * (
                        2 * p[c]
                        + (q[c] - r[c]) * u
                        + (2 * r[c] - 5 * p[c] + 4 * q[c] - s[c]) * u * u
                        + (3 * p[c] - r[c] - 3 * q[c] + s[c]) * u**3
                    )
                    for c in (0, 1)
                )
            )
        lines.append(line)
    ins = [k.inward(ln, 2.6) for ln in lines]
    lip = [k.inward(ln, 1.0) for ln in lines]
    for j in range(len(fine)):
        z0 = lines[0][j][1]
        y0, y1 = k.seam(0, z0) + 0.35, k.rear(z0)

        def at(tab, n, j=j, y0=y0, y1=y1):
            x, z = tab[n][j]
            y = y0 + (y1 - y0) * ts[n]
            return x, y, z + k.rise(y, z)

        out = [at(lip if n in (0, len(ts) - 1) else lines, n) for n in range(len(ts))]
        back = [at(ins, n) for n in range(len(ts) - 1, -1, -1)]
        rows.append(out + back)
    ob = geo.loft(name, rows, m["slate"])
    geo.shade(ob, math.radians(26))
    return ob


def grey_case(m):
    return [shell(m, 0, k.SPLIT, "roof"), shell(m, k.SPLIT, len(k.AT_SEAM) - 1, "side")]


def feet(m):
    """Four swivel feet, turned as in the photo. Their shape: figures 1-5, 2-1 and 2-6, front photo."""
    out = []
    for x, y, turn in ((-42, 128, -108), (46, 128, -72), (-42, 470, 108), (46, 470, 72)):
        long, w = 104.0, 74.0

        def pad(d, long=long, w=w):
            r = w / 2 - d
            a = [
                (long - w / 2 - 10 + r * math.cos(t), r * math.sin(t))
                for t in [math.pi * (i / 8 - 0.5) for i in range(9)]
            ]
            b = [
                (-14 + (22 - d) * math.cos(t), (22 - d) * math.sin(t))
                for t in [math.pi * (i / 5 + 0.5) for i in range(6)]
            ]
            return a + b

        loops = [geo.xy(pad(q), z) for q, z in ((3, 0), (0.6, 1.4), (0, 4), (0.4, 10), (3.5, 12.5))]
        ob = geo.loft("foot", loops, m["slate"])
        neck = geo.loft(
            "foot",
            [
                geo.xy([(px * s, py * s) for px, py in pad(5)], z)
                for s, z in ((0.96, 11.5), (0.74, 18), (0.62, 24), (0.6, FOOT + 0.5))
            ],
            m["slate"],
        )
        out += [geo.move(o, (x, y, 0), (0, 0, turn)) for o in (ob, neck)]
    return out


def floor(m):
    """Underside: a steel tray behind the front cover. The guide shows it only from the side: ESTIMATE."""
    out = [geo.box("floor", (208, 462, 1.6), (6, 104 + 231, FOOT + 0.8), m["zinc"], 0.4, 1)]
    for y in (108, 552):
        out.append(geo.box("floor", (206, 6, 3), (6, y, FOOT - 0.6), m["zinc"], 0.6, 1))
    lip = [(98, FOOT + 2.4), (110.4, FOOT + 2.4), (112.8, 72), (115.2, 125), (117.2, 214), (98, 214)]
    out.append(geo.prism("floor", lip, "y", 77, 79, m["slate"]))  # closes the gap beside the front cover's narrow foot
    return out


__all__ = ["CENTRE", "DROP", "SLIDE", "blue_cover", "door", "feet", "floor", "front_cover", "grey_case"]
