"""Upper board of the opened KC 85/4 with its tin boxes, screws and ribbon cables, for kc85_open.py.

SCALED     outlines and places: kc85_layout.py.
ESTIMATED  the heights of the parts above the boards."""

import math

import geo
from machines import kc85_inart as prints
from machines import kc85_layout as lay
from machines.kc85_parts import ZM, ZU, Kit, T, board, header, resistor


def faces():
    """How the two faces of the upper board lie in their picture: (x, y) in mm to uv, for the upper and the lower side."""
    h = lay.UH + 95
    top = lambda x, y: ((91.5 - x) * 10 / lay.UW, 1 - 0.5 * (y - 125.0) * 10 / h)  # noqa: E731
    low = lambda x, y: ((91.5 - x) * 10 / lay.UW, 0.5 * (1 - ((245.5 - y) * 10 + 95) / h))  # noqa: E731
    return top, low


def tongues(m, uv, rects):
    """The two edge connectors at the rear and the pins of the three ribbons beside them. They belong to the board; a part
    of their own only because they lie in the shade behind the rear slots."""
    k = Kit(uv, rects)
    for x, y in lay.UP_RIBBONS:
        header(k, *lay.upper(x, y), ZU, -1)
    out = [k.make("bits_headers", m["bits"])]
    for i, (x0, x1, far) in enumerate(lay.TONGUES):
        pts = [lay.upper(*p) for p in ((x0, 0), (x0, -far), (x1, -far), (x1, 0))]
        out.append(board(f"bits_tongue{i}", pts, ZU, ZU + T, m["upperpcb"], *faces(), (0.001, 0.999)))
    return out


def upper_board(m, uv, rects):
    X = lambda x: lay.upper(x, 0)[0]  # noqa: E731
    Y = lambda y: lay.upper(0, y)[1]  # noqa: E731
    outline = [(0, lay.UH), (0, 0)]  # the two tongues are a part of their own, `tongues`
    outline += [(lay.UW - 39, 0), (lay.UW, 136), (lay.UW, lay.UH)]
    top, low = faces()
    ob = board("bits_upper", [lay.upper(*p) for p in outline], ZU, ZU + T, m["upperpcb"], top, low, (0.001, 0.999))
    hx, hy = lay.upper(*lay.HOLE)
    geo.cut(ob, [geo.cylinder("t", 2.4, ZU - 3, ZU + 5, "z", None, (hx, hy), 16)])
    k = Kit(uv, rects)
    hang = lambda x, y, rz=0, z=0: k.at(X(x), Y(y), ZU - z, rz, 180)  # noqa: E731 parts hang down
    for words, _, x, y, n in lay.UP_CHIPS:
        hang(x, y, 180)
        k.dip(n, 7.62, f"{words}{n}")
    for r in lay.rows(lay.UP_RESISTORS):
        resistor(k, lay.upper, *r, z=ZU, hang=True)
    for i, (x, y) in enumerate(lay.rows(lay.UP_RED)):
        big = i < 3
        hang(x + (0 if big else 6), y, 0, 0)
        if big:  # bent flat over the chips
            k.box(8.2, 11.4, 1.0, "redcap", z=5.2, floor=True, taper=0.2)
            for s in (-1, 1):
                k.wire([(-4.2, s * 2.5, -0.2), (-4.0, s * 2.4, 4.6), (-2.5, s * 2.2, 5.6)], 0.28, "pin", 3)
        else:
            k.flag(i, 6, 7)
    for t, col, d in ((lay.UP_BLUE, "bluecap", 4.6),):
        for x, y in lay.rows(t):
            hang(x, y)
            k.drop(col, d)
    for x, y in lay.rows(lay.UP_CUBES):
        hang(x, y)
        k.box(2.3, 4.2, 5.2, "blue", z=0.6, taper=0.2)
    for x, y in lay.rows(lay.UP_TO92):
        hang(x, y)
        k.to92()
    for x, y, d in lay.UP_CANS:
        hang(x, y)
        k.can(d, 11.5)
    hang(606, 203)  # power transistor in a metal can under red lacquer
    k.tube([(3.3, 0.5), (3.3, 4.6), (2.2, 5.2, "lacquer"), (2.0, 6.6), (1.0, 7.0)], "tin", "z", 14)
    for x, y, w, d in ((880, 825, 2.4, 13.6), (1171, 832, 4.4, 11.4)):
        hang(x, y)
        k.box(w, d, 6.5, "black", z=0.5, taper=0.2)
    hang(157, 950, 20)
    k.box(8, 8, 3.2, "black", z=2, floor=True)
    # the 58-way connectors for modules: they stand out in front of the board, their legs bend into it
    for c in lay.SLOT_PLUGS:
        x = X(c)
        k.at(x, 125.0 - 1.6, ZU - 10.6).box(86.0, 11.0, 10.2, "greydirect", floor=True)
        k.box(93.6, 6.0, 7.0, "greydirect", y=2, z=1.6, floor=True)
        z0, z1, y0 = 0.6, 9.6, -5.55
        k.quad([(-42, y0, z0), (42, y0, z0), (42, y0, z1), (-42, y0, z1)], "comb")
        for s in (-1, 1):
            k.at(x + s * 45.2, 125.0 - 1.6 - 1.05, ZU - 5.4).tube([(1.4, -0.06), (1.4, 0)], "black", "y", 8)
        for i in range(29):
            q = X(c + (i - 14) * 25 - (15 if c < 1000 else 0))
            for v, zz in ((1032, 4.0), (1084, 7.6)):
                k.at().wire(
                    [
                        (q + (0.5 if v > 1050 else 0), 128.6, ZU - zz),
                        (q + (0.5 if v > 1050 else 0), Y(v) - 0.6, ZU - zz),
                        (q, Y(v), ZU + 0.9),
                    ],
                    0.3,
                    "pin",
                    3,
                )
    for x, y in prints.pins([(*c, "v") for c in lay.UP_CHIPS]):
        k.at(X(x), Y(y), ZU + T).box(0.7, 0.7, 0.9, "solder", taper=0.2)
    above(k, X, Y)
    return [ob, *tins(m, uv, rects), k.make("bits_upperparts", m["bits"])]


def above(k, X, Y):
    """Solder side: the aerial lead with its spool, the wires and four resistors put on by hand."""
    z = ZU + T
    F = lambda x, y: (91.5 - x * 0.17, 125.0 + y * 0.17)  # noqa: E731 pixels of the photo of this side
    sx, sy = lay.upper(*lay.SPOOL)
    hx, hy = lay.upper(*lay.HOLE)
    k.at(sx, sy, z)
    k.tube([(10.8, 0.1), (10.8, 1.1)], "tan", "z", 28)
    k.tube([(5.0, 1.1), (5.0, 6.4)], "black", "z", 14)
    k.tube([(10.8, 6.4), (10.8, 7.4)], "tan", "z", 28)
    k.tube([(3.1, 7.4), (3.1, 9.2), (2.7, 9.6)], "tin", "z", 14)
    k.box(5.2, 0.8, 0.08, "black", z=9.6)
    for i in range(3):  # turns of the lead
        r = 8.4
        k.wire(
            [(r * math.cos(t), r * math.sin(t), 2.2 + i * 1.5) for t in (math.pi / 9 * j for j in range(19))],
            1.25,
            "wgrey",
            6,
        )
    k.at().lead(
        [
            (hx, hy, ZU - 1.5),
            (hx - 0.4, hy, z + 0.8),
            (hx + 4, hy + 5, z + 3.2),
            (hx + 20, hy + 13, z + 3.4),
            (hx + 55, hy + 18, z + 3.2),
            (sx - 20, sy - 10, z + 3.0),
            (sx - 6, sy - 9.4, z + 3.4),
            (sx + 3, sy - 8.0, z + 3.6),
        ],
        1.3,
        "wgrey",
        7,
    )
    pts = [
        (*F(145, 98), z + 0.4),
        (*F(160, 98), z + 1.5),
        (*F(360, 90), z + 1.8),
        (*F(560, 87), z + 1.7),
        (*F(800, 80), z + 1.8),
        (*F(972, 100), z + 1.4),
        (*F(988, 101), z + 0.4),
    ]
    k.lead(pts, 0.75, "wyellow", 6)
    k.lead(
        [(*F(365, 405), z + 0.4), (*F(340, 425), z + 1.4), (*F(290, 485), z + 1.4), (*F(228, 522), z + 0.4)],
        0.6,
        "wblue",
        5,
    )
    for i in range(4):
        x, y = F(1352 + i * 16, 36)
        k.at(x, y, z, 62).axial(6.4, 1.1, 9.6, "bodyb", f"res_{'yygo'[i]}", n=7)


def tins(m, uv, rects):
    """Two tin boxes under the board: the one with the buzzer over the video part, and the television modulator."""
    k = Kit(uv, rects)
    x0, x1, y0, y1 = 83.0, 26.0, 156.0, 214.0  # right-hand one
    hang = lambda x, y: k.at(x, y, ZU, 0, 180)  # noqa: E731
    hang((x0 + x1) / 2, (y0 + y1) / 2)
    k.box(x0 - x1, y1 - y0, 17.4, "can", z=0.5, taper=0.3, top="tinplate")
    for x, y, r in ((561, 467, 3.0), (461, 749, 3.0), (185, 807, 3.0), (333, 822, 1.7)):
        q = lay.upper(x, y)
        hang(q[0], q[1]).tube([(r, 17.85), (r, 17.95)], "black", "z", 16)
    bx, by = lay.upper(346, 578)
    hang(bx, by)
    k.tube(
        [(14.6, 17.9), (14.6, 18.5), (12.2, 18.6), (11.8, 19.0), (10.6, 19.0), (10.4, 18.8, "piezo")], "brass", "z", 32
    )
    for s in (-1, 1):  # soldered on at two places
        for i in range(3):
            k.at(bx + s * 14.8, by + (i - 1) * 3.4, ZU, 0, 180).tube(
                [(2.2, 17.8), (1.7, 18.9), (0.8, 19.4)], "solder", "z", 8
            )
    k.at(bx, by, ZU, 0, 180).tube([(2.6, 18.8), (2.0, 19.8), (0.7, 20.3)], "solder", "z", 9)
    fx, fy = lay.upper(356, 6)
    k.at().lead(
        [
            (bx, by, ZU - 20),
            (bx + 5, by + 1, ZU - 21),
            (bx + 12, by + 8, ZU - 20.6),
            (bx + 9, by + 24, ZU - 20.4),
            (bx + 1, by + 40, ZU - 16),
            (fx, fy - 6, ZU - 9),
            (fx, fy - 2, ZU - 0.5),
        ],
        0.45,
        "wblue",
        5,
    )
    # modulator
    a, b = lay.upper(1613, 168), lay.upper(2206, 748)
    cx, cy, w, d = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[0] - b[0], a[1] - b[1]
    hang(cx, cy)
    k.box(w - 0.6, d - 0.6, 19.0, "can", z=0.4)
    k.box(w, d - 0.6, 5.0, "can", z=14.6, floor=True, top="tinplate")
    for x, y, r in ((1739, 559, 1.8), (2080, 549, 4.1)):
        q = lay.upper(x, y)
        hang(q[0], q[1]).tube([(r, 19.62), (r, 19.7)], "black", "z", 20)
    for x in (1770, 2060):
        for y, s in ((168, 1), (748, -1)):
            q = lay.upper(x, y)
            hang(q[0], q[1]).box(4.2, 1.2, 3.8, "tin", z=15.6, floor=True, taper=0.3)
    # grey lead from its side round to the hole
    p = [
        lay.upper(x, y)
        for x, y in (
            (2190, 410),
            (2245, 425),
            (2282, 500),
            (2268, 640),
            (2180, 760),
            (1960, 832),
            (1740, 815),
            (1610, 735),
            (1568, 620),
            (1572, 545),
        )
    ]
    zz = [8, 8, 8, 8, 8, 8, 8, 8, 7, 0]
    k.at().lead([(x, y, ZU - z) for (x, y), z in zip(p, zz, strict=True)], 1.3, "wgrey", 8)
    return [k.make("bits_tins", m["bits"])]


def upper_screws(m, uv):
    """Three slotted screws under red lacquer."""
    k = Kit(uv)
    for i, (x, y) in enumerate(lay.SCREWS):
        k.at(*lay.upper(x, y), ZU + T, 30 + 50 * i)
        k.tube([(3.4, 0), (3.4, 0.2)], "lacquer", "z", 12)
        k.tube([(2.9, 0.2), (2.9, 1.6), (2.5, 2.1)], "tin", "z", 14)
        k.box(4.6, 0.8, 0.08, "black", z=2.1)
        k.tube([(0.4, -6.0), (1.3, -5.4), (1.3, 0)], "tin", "z", 7)
    return [k.make("bits_upperscrews", m["bits"])]


def ribbons(m, uv, rects):
    """Three grey ribbons with a white connector at each end, folded between the boards."""
    k = Kit(uv, rects)
    for (x, y), (u, v) in zip(lay.RIBBONS, lay.UP_RIBBONS, strict=True):
        (ax, ay), (bx, by) = lay.main(x, y), lay.upper(u, v)
        z0, z1 = ZM + 2.7, ZU - 2.7
        k.at(ax, ay, z0).box(40.2, 9.2, 6.6, "white", floor=True, taper=0.3, top="idc")
        k.at(bx, by, z1, 0, 180).box(40.2, 9.2, 6.6, "white", floor=True, taper=0.3, top="idc")
        k.at()
        a, b = z0 + 6.7, z1 - 6.7
        gap = b - a
        path = [
            (ay - 4.8, a - 2.5),
            (ay - 5.4, a + 0.6),
            (ay - 3.0, a + gap * 0.25),
            (ay + 5, a + gap * 0.4),
            (ay + 8.5, a + gap * 0.6),
            (by + 6.0, b - gap * 0.15),
            (by + 5.4, b - 0.4),
            (by + 4.8, b + 2.5),
        ]
        u0, v0, u1, v1 = rects["ribbon"][0]
        for i in range(len(path) - 1):
            (p, q), (r, s) = path[i], path[i + 1]
            t0, t1 = (ax + (bx - ax) * j / (len(path) - 1) for j in (i, i + 1))
            ln = math.hypot(r - p, s - q)
            ny, nz = (s - q) / ln * 0.35, -(r - p) / ln * 0.35
            for f, way in ((0, 1), (1, -1)):
                c = [
                    (t0 + 16.5, p + ny * f, q + nz * f),
                    (t0 - 16.5, p + ny * f, q + nz * f),
                    (t1 - 16.5, r + ny * f, s + nz * f),
                    (t1 + 16.5, r + ny * f, s + nz * f),
                ]
                n = k._add(c)
                e = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                k.poly([n + j for j in (range(4) if way < 0 else reversed(range(4)))], e if way < 0 else e[::-1])
    return [k.make("bits_ribbons", m["bits"])]
