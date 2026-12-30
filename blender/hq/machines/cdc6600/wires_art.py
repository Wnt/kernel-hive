"""The wiring side of a CDC 6600 logic chassis, drawn: twisted pairs between two rows of white supply modules, with the large bundles
where they hang in serial 1. Drawn units are 1.25 mm; the picture spans X by Y below, x to the right as one looks at the open wing."""

import math
import random

import art

X, Y = (144, 806), (108, 1452)
WHITE, BLACK = (196, 194, 186), (30, 28, 30)
RED, ORANGE, PURPLE = (146, 46, 60), (184, 88, 44), (104, 82, 146)
GREEN, YELLOW, BLUE, CREAM = (62, 112, 74), (206, 178, 48), (44, 92, 156), (222, 212, 180)
PAIRS = {"purple": (PURPLE, (58, 44, 88)), "red": (RED, (78, 22, 34)), "white": ((206, 203, 194), (112, 107, 101)), "blue": (BLUE, (24, 48, 96)), "black": (WHITE, BLACK),
         "orange": (ORANGE, (54, 30, 26)), "lilac": ((140, 118, 184), (92, 74, 136)), "rose": ((182, 84, 106), (112, 42, 60))}  # fmt: skip
MODULES = [(202, 247), (333, 380), (465, 513), (599, 647), (730, 778)]
PLUGS = (263, 286, 399, 416, 531, 548, 661, 681, 796)


def curve(p, step=3.0):
    """Catmull-Rom through p, a point about every `step` units."""
    q = [(2 * p[0][0] - p[1][0], 2 * p[0][1] - p[1][1]), *p, (2 * p[-1][0] - p[-2][0], 2 * p[-1][1] - p[-2][1])]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:], strict=False):
        n = max(2, round(math.dist(b, c) / step))
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3) for k in (0, 1)))
    return [*out, p[-1]]


def draw(k, runs=None, seed=6600):
    """The picture at k pixels a drawn unit; `runs` = bundles of another chassis, whose names may also be pairs of colours."""
    rnd = random.Random(seed)
    q = k * 2
    W, HH = X[1] - X[0], Y[1] - Y[0]
    im = art.Image.new("RGB", (round(W * q), round(HH * q)), (20, 17, 18))
    d = art.ImageDraw.Draw(im)

    def box(x0, x1, y0, y1, c, line=None):
        d.rectangle(((x0 - X[0]) * q, (y0 - Y[0]) * q, (x1 - X[0]) * q, (y1 - Y[0]) * q), fill=c, outline=line, width=round(q * 0.5))

    def pair(p, c, dim=1.0, w=2.5):
        """One twisted pair: a dark edge, then short slanting dashes of its two colours."""
        pts = [((x - X[0]) * q, (y - Y[0]) * q) for x, y in curve(p)]
        a, b = (tuple(round(v * dim) for v in t) for t in c)
        d.line(pts, fill=(10, 9, 10), width=round((w + 1.1) * q), joint="curve")
        d.line(pts, fill=a, width=round(w * q))
        o = rnd.randint(0, 1)
        for i in range(o, len(pts) - 1, 2):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            d.line((x0, y0, x1, y1), fill=b, width=round(w * q * 0.86))

    def some(*names):
        return PAIRS[rnd.choice(names)]

    # connector strips and their coloured leads at the top and the bottom
    for y0, y1, t in ((112, 164, 1), (1398, 1446, -1)):
        box(144, 806, y0 - 4, y1 + 4, (34, 32, 34))
        for i in range(6):
            x = 218 + 98 * i
            box(x, x + 95, y0 + 14, y1, (66, 65, 70), (30, 29, 32))
            for _ in range(16):
                u = x + rnd.uniform(14, 70)
                c = rnd.choice((RED, YELLOW, ORANGE, (150, 40, 40)))
                y = y0 + 4 if t > 0 else y1 - 2
                e = y + t * rnd.uniform(12, 26)
                d.line([((u + rnd.uniform(-9, 9) - X[0]) * q, (y - Y[0]) * q), ((u - X[0]) * q, (e - Y[0]) * q)], fill=c, width=round(1.3 * q))
        for j in range(14):
            y = (y0 if t > 0 else y1) + t * rnd.uniform(-2, 7)
            c = rnd.choice((RED, YELLOW, BLUE, ORANGE, (120, 40, 50)))
            pts = [(230 + 58 * n, y + rnd.uniform(-3, 3)) for n in range(11)]
            d.line([((x - X[0]) * q, (v - Y[0]) * q) for x, v in curve(pts)], fill=c, width=round(1.1 * q))
    # white sheet with the supply modules, rows A-B and D-E
    for y0, y1, m0, m1 in ((168, 300, 190, 292), (370, 492, 378, 490)):
        box(150, 806, y0, y1, (196, 194, 188))
        box(150, 806, y0, y0 + 5, (120, 118, 116))
        for x in range(152, 806, 9):
            box(x, x + 2, y0 + 1.5, y0 + 3.5, (36, 34, 36))
        for a, b in MODULES:
            box(a - 24, a - 23, y0, y1, (90, 88, 86))
            box(b + 26, b + 27, y0, y1, (90, 88, 86))
            box(a + 3, b + 5, m0 + 4, m1 + 5, (96, 94, 92))
            box(a, b, m0, m1, (232, 231, 226), (150, 148, 144))
            for y in (m0 + 28, m0 + 52, m0 + 88):
                box(a - 9, a - 1, y, y + 3, (120, 118, 116))
        for x in PLUGS:
            box(x - 7, x + 7, y0 + 46, y1 - 6, (30, 29, 30), (70, 68, 66))
    # plug rows behind the wires
    for y in range(512, 1396, 34):
        box(150, 806, y, y + 9, (58, 56, 58))
        for x in range(152, 806, 6):
            if rnd.random() < 0.7:
                box(x, x + 3, y + 2, y + 6, (20, 19, 20))
    # deep layer
    for _ in range(1500):
        x, y = rnd.uniform(150, 806), rnd.uniform(500, 1392)
        far = rnd.gauss(0, 95)
        x1 = min(804, max(150, x + far))
        y1 = min(1394, max(500, y + rnd.uniform(-10, 120)))
        sag = rnd.uniform(4, 40)
        pair([(x, y), ((x + x1) / 2, max(y, y1) + sag * 0.6), (x1, y1)], some("black", "black", "black", "black", "orange", "purple"), rnd.uniform(0.45, 0.8), 2.0)
    # leads out of the plugs of both rows, gathered below them
    for y0, reach in ((216, 74), (418, 90)):
        for x in PLUGS:
            c = ("orange", "black") if x in (263, 399, 531, 661) else ("black", "black", "black")
            for i in range(20):
                a = (x + rnd.uniform(-5, 5), y0 + i * 2.6)
                e = x + rnd.choice((-1, 1)) * rnd.uniform(14, 90)
                y = y0 + reach + rnd.uniform(18, 60)
                pair([a, (x + (e - x) * 0.25, a[1] + reach * 0.45), (max(152, min(802, e)), min(y, y0 + 160)), (max(152, min(802, e + (e - x) * 0.7)), y + rnd.uniform(0, 26))], some(*c), rnd.uniform(0.7, 1), 2.1)
    # rows C to F between the lower modules: droops that hide the white sheet there, swags from side to side over the modules' tops
    ends = [(150, MODULES[0][0]), *((p[1], q[0]) for p, q in zip(MODULES, MODULES[1:], strict=False)), (MODULES[-1][1], 804)]
    for x0, x1 in ends:
        for _ in range(round((x1 - x0) * 1.5)):
            x = rnd.uniform(x0 + 1, x1 - 1)
            y = rnd.uniform(322, 420)
            e = min(803, max(152, x + rnd.gauss(0, 13)))
            pair([(x, y), ((x + e) / 2 + rnd.uniform(-8, 8), y + 45), (e, y + rnd.uniform(90, 170))], some("black", "black", "black", "orange", "orange", "red"), rnd.uniform(0.6, 1), 2.1)
    for _ in range(70):
        x = rnd.uniform(160, 560)
        e, y = min(800, x + rnd.uniform(90, 240)), rnd.uniform(328, 366)
        pair([(x, y), ((x + e) / 2, y + rnd.uniform(10, 34)), (e, y + rnd.uniform(-8, 12))], some("black", "black", "orange", "purple"), rnd.uniform(0.65, 1), 2.1)
    # the orange and red fan from the middle of row F down to row K
    for _ in range(150):
        x, y = rnd.uniform(330, 560), rnd.uniform(500, 640)
        e = x + rnd.uniform(20, 150)
        pair([(x, y), (x + (e - x) * 0.3, y + rnd.uniform(70, 130)), (e, y + rnd.uniform(170, 330))], some("orange", "orange", "red", "black"), rnd.uniform(0.65, 1), 2.1)
    # near layer: fans that leave the right rail in tiers, long droops, uprights
    for row in range(26):
        y = 506 + 34 * row
        for _ in range(12):
            a = rnd.uniform(735, 803)
            e = rnd.uniform(590, 740)
            pair([(a, y + rnd.uniform(-4, 6)), (a - 24, y + rnd.uniform(14, 30)), (e, min(1394, y + rnd.uniform(10, 50)))], some("black", "black", "black", "blue" if 8 < row < 17 else "black"), rnd.uniform(0.72, 1), 2.1)
    for _ in range(420):
        x, y = rnd.uniform(200, 640), rnd.uniform(500, 1330)
        w = rnd.choice((-1, 1)) * rnd.uniform(40, 170)
        s = rnd.uniform(14, 66)
        e = max(154, min(790, x + w))
        c = some("black", "black", "orange", "orange", "red", "purple") if y < 900 else some("black", "black", "black", "purple", "purple", "orange")
        pair([(x, y), (x + (e - x) * 0.3, y + s * 0.9), (x + (e - x) * 0.7, y + s), (e, y + rnd.uniform(-10, 40))], c, rnd.uniform(0.6, 1), 2.1)
    for _ in range(90):
        x, y = rnd.uniform(200, 780), rnd.uniform(330, 1000)
        a = rnd.choice((GREEN, YELLOW, BLUE))
        pair([(x, y), (x + rnd.uniform(-40, 40), y + 60), (x + rnd.uniform(-60, 60), y + rnd.uniform(90, 240))], (a, WHITE), rnd.uniform(0.7, 1), 1.8)
    for _ in range(110):
        x, y = rnd.uniform(260, 480), rnd.uniform(560, 900)
        pair([(x, y), (x + rnd.uniform(-16, 16), y + 180), (x + rnd.uniform(-30, 30), min(1390, y + rnd.uniform(320, 480)))], some("purple", "purple", "black"), rnd.uniform(0.55, 0.9), 2.2)
    # red leads that loop along the right edge in the lower rows, photo KC
    for _ in range(46):
        y = rnd.uniform(960, 1360)
        pair([(803, y), (rnd.uniform(782, 796), y + rnd.uniform(12, 26)), (802, y + rnd.uniform(30, 60))], some("red", "rose", "red"), rnd.uniform(0.75, 1), 1.9)
    # the bundles under the modelled ones
    for name, path, n, wide in runs or bundles():
        for _ in range(n):
            j = [rnd.gauss(0, wide * loose(i, len(path))) for i in range(len(path))]
            m = rnd.gauss(0, wide * 0.8)
            g = [m * loose(i, len(path)) for i in range(len(path))]
            pair([(x + u + v * 0.6, y + v * 0.8 - u * 0.4) for (x, y), v, u in zip(path, j, g, strict=True)], PAIRS.get(kin(name, rnd), name), rnd.uniform(0.6, 1), 2.3)
    return im.resize((round(W * k), round(HH * k)), art.Image.LANCZOS)


def loose(i, n):
    """A bundle is gathered where it starts and spreads on its way down."""
    return 0.8 + 1.1 * i / max(1, n - 1)


def kin(name, rnd):
    """The strands of one bundle are not all of one shade."""
    other = {"purple": "lilac", "red": "rose"}.get(name)
    return other if other and rnd.random() < 0.4 else name


def bundles():
    """(colour, path, number of pairs, half width)."""
    return [
        ("orange", [(200, 322), (300, 335), (420, 318), (470, 330)], 22, 7),
        ("white", [(162, 182), (178, 300), (190, 430), (180, 620), (172, 800), (178, 1010)], 60, 11),
        ("white", [(214, 560), (240, 620), (300, 668), (430, 690)], 14, 4),
        ("red", [(694, 322), (600, 326), (500, 330), (440, 344), (430, 460), (424, 600), (440, 720)], 34, 9),
        ("red", [(694, 322), (706, 400), (712, 560), (716, 700), (736, 860)], 24, 9),
        ("red", [(440, 720), (490, 800), (505, 900), (490, 1020)], 18, 11),
        ("purple", [(604, 352), (606, 480), (612, 640), (622, 820), (636, 1000), (634, 1180), (612, 1330)], 90, 15),
        ("blue", [(797, 366), (752, 396), (738, 450), (752, 516)], 12, 4),
    ]


def strip(name, w=96, h=16):
    """The two colours of a pair along 60 mm of it, for the modelled strands."""
    a, b = PAIRS.get(name, name)
    im = art.Image.new("RGB", (w * 2, h * 2), a)
    d = art.ImageDraw.Draw(im)
    n = 6
    for i in range(-1, n + 1):
        x = i * w * 2 / n
        d.polygon([(x, h * 2), (x + w / n, h * 2), (x + w * 1.6 / n, 0), (x + w * 0.6 / n, 0)], fill=b)
    return im.resize((w, h), art.Image.LANCZOS)
