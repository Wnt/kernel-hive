"""Printed cover of the SIMATIC IPC427C: a stroke alphabet, the SIEMENS plate, the band and the port legend.

Legend places are pixels of a squared-up photo of a 427C (14 px a mm, `spot` turns them into case millimetres):
the maker's drawing puts the legend's left frame line 12 mm further left than all photographed units have it.
Letters of the logo are laid out on a 50 px a mm grid measured from the outline in the maker's drawing, page 109.
"""

import math

import art

COVER = (1.7, 15.9, 258.6, 117.0)  # x, y, width, depth in the case frame
BAND = (71.0, 124.0)
K = 15.8  # texture pixels a millimetre
GREY, TEAL, PETROL, WHITE = (99, 102, 106), (134, 184, 188), (28, 158, 152), (236, 240, 240)

# glyph: width over cap height, strokes; a stroke is straight unless it starts with "~" (a smooth curve)
_O = [("~", (0.5, 1), (0.14, 0.86), (0, 0.5), (0.14, 0.14), (0.5, 0), (0.86, 0.14), (1, 0.5), (0.86, 0.86), (0.5, 1))]
_P = [((0, 0), (0, 1), (0.55, 1)), ("~", (0.55, 1), (0.9, 0.92), (1, 0.74), (0.9, 0.55), (0.55, 0.47)), ((0.55, 0.47), (0, 0.47))]
_C = [("~", (1, 0.8), (0.82, 0.96), (0.52, 1), (0.14, 0.86), (0, 0.5), (0.14, 0.14), (0.52, 0), (0.82, 0.04), (1, 0.2))]
_S = [("~", (0.93, 0.86), (0.7, 0.98), (0.44, 1), (0.14, 0.9), (0.07, 0.73), (0.22, 0.58), (0.5, 0.5), (0.82, 0.4), (0.96, 0.24),
       (0.82, 0.06), (0.48, 0), (0.22, 0.03), (0.02, 0.14))]  # fmt: skip
GLYPHS = {
    "A": (0.6, [((0, 0), (0.5, 1), (1, 0)), ((0.17, 0.33), (0.83, 0.33))]),
    "B": (0.52, [((0, 0), (0, 1), (0.5, 1)), ("~", (0.5, 1), (0.82, 0.94), (0.91, 0.77), (0.82, 0.59), (0.5, 0.53)), ((0.5, 0.53), (0, 0.53)),
                 ("~", (0.5, 0.53), (0.88, 0.47), (1, 0.27), (0.88, 0.06), (0.5, 0)), ((0.5, 0), (0, 0))]),
    "C": (0.54, _C),
    "D": (0.62, [((0.4, 0), (0, 0), (0, 1), (0.4, 1)), ("~", (0.4, 1), (0.82, 0.9), (1, 0.5), (0.82, 0.1), (0.4, 0))]),
    "E": (0.44, [((1, 0), (0, 0), (0, 1), (1, 1)), ((0, 0.52), (0.9, 0.52))]),
    "F": (0.43, [((0, 0), (0, 1), (1, 1)), ((0, 0.5), (0.88, 0.5))]),
    "G": (0.56, [("~", (0.98, 0.8), (0.8, 0.96), (0.5, 1), (0.14, 0.86), (0, 0.5), (0.14, 0.14), (0.5, 0), (0.8, 0.03), (1, 0.14)),
                 ((1, 0.14), (1, 0.47), (0.55, 0.47))]),
    "H": (0.52, [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 0.52), (1, 0.52))]),
    "I": (0.0, [((0, 0), (0, 1))]),
    "L": (0.42, [((0, 1), (0, 0), (1, 0))]),
    "M": (0.76, [((0, 0), (0.04, 1), (0.5, 0.12), (0.96, 1), (1, 0))]),
    "N": (0.54, [((0, 0), (0, 1), (1, 0), (1, 1))]),
    "O": (0.62, _O),
    "P": (0.54, _P),
    "R": (0.56, [*_P, ((0.56, 0.47), (1, 0))]),
    "S": (0.48, _S),
    "T": (0.48, [((0, 1), (1, 1)), ((0.5, 1), (0.5, 0))]),
    "U": (0.52, [((0, 1), (0, 0.32)), ("~", (0, 0.32), (0.12, 0.08), (0.5, 0), (0.88, 0.08), (1, 0.32)), ((1, 0.32), (1, 1))]),
    "V": (0.56, [((0, 1), (0.5, 0), (1, 1))]),
    "W": (1.12, [((0, 1), (0.25, 0), (0.5, 0.95), (0.75, 0), (1, 1))]),
    "X": (0.56, [((0, 0), (1, 1)), ((0, 1), (1, 0))]),
    "1": (0.22, [((0, 0.78), (0.95, 1), (0.95, 0))]),
    "2": (0.46, [("~", (0.02, 0.78), (0.16, 0.95), (0.5, 1), (0.86, 0.92), (0.96, 0.72), (0.8, 0.5), (0.36, 0.22), (0, 0)), ((0, 0), (1, 0))]),
    "3": (0.46, [("~", (0.03, 0.86), (0.25, 0.98), (0.5, 1), (0.84, 0.93), (0.93, 0.76), (0.8, 0.58), (0.4, 0.53)),
                 ("~", (0.4, 0.53), (0.84, 0.47), (1, 0.27), (0.86, 0.06), (0.48, 0), (0.2, 0.02), (0, 0.12))]),
    "4": (0.5, [((0.78, 0), (0.78, 1), (0, 0.28), (1, 0.28))]),
    "/": (0.3, [((0, -0.12), (1, 1.06))]),
    ".": (0.02, [((0, 0), (0, 0.04))]),
    "(": (0.16, [("~", (1, 1.12), (0.2, 0.84), (0, 0.5), (0.2, 0.16), (1, -0.12))]),
    ")": (0.16, [("~", (0, 1.12), (0.8, 0.84), (1, 0.5), (0.8, 0.16), (0, -0.12))]),
    "+": (0.4, [((0, 0.45), (1, 0.45)), ((0.5, 0.17), (0.5, 0.73))]),
    " ": (0.12, []),
}  # fmt: skip


def spline(p, per=8):
    p = [tuple(2 * a - b for a, b in zip(p[0], p[1], strict=True)), *p, tuple(2 * a - b for a, b in zip(p[-1], p[-2], strict=True))]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(per):
            t = i / per
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3) for k in (0, 1)))  # fmt: skip
    return [*out, tuple(p[-2])]


class Pen:
    """Draws in millimetres through `to` (mm -> pixels) with round joints."""

    def __init__(self, im, to, scale, ink):
        self.d, self.to, self.k, self.ink = art.ImageDraw.Draw(im), to, scale, ink

    def line(self, pts, w, closed=False):
        q = [self.to(*p) for p in pts]
        if closed:
            q.append(q[0])
        r = w * self.k / 2
        self.d.line(q, fill=self.ink, width=max(1, round(2 * r)))
        for x, y in q:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=self.ink)

    def ring(self, x, y, r, w):
        self.line([(x + r * math.cos(a * math.pi / 24), y + r * math.sin(a * math.pi / 24)) for a in range(48)], w, True)

    def text(self, s, x0, x1, y, cap, w):
        """`s` on the baseline y from x0 to x1, the gaps shared out evenly."""
        x0, x1 = x0 + w / 2, x1 - w / 2
        cap -= w
        wide = [GLYPHS[c][0] * cap for c in s]
        gap = (x1 - x0 - sum(wide)) / max(1, len(s) - 1)
        x = x0
        for c, g in zip(s, wide, strict=True):
            self.glyph(c, x, g, y + w / 2, cap, w)
            x += g + gap

    def glyph(self, c, x, g, y, cap, w, turn=None):
        """One letter with its corner at x, y; `turn` = x of the baseline when the text climbs along y."""
        for st in GLYPHS[c][1]:
            pts = spline(st[1:]) if st[0] == "~" else st
            q = [(x + a * g, y + b * cap) for a, b in pts]
            self.line(q if turn is None else [(turn - (v - y), u) for u, v in q], w)


_LS = ([(300, 163), (272, 157), (245, 156), (210, 160), (187, 172), (168, 192), (163, 216), (170, 243), (187, 262), (231, 284), (257, 294),
        (263, 305), (255, 318), (228, 323), (198, 321), (166, 312)],
       [(166, 352), (198, 359), (229, 361), (262, 358), (290, 347), (311, 325), (316, 296), (308, 270), (288, 252), (253, 234), (218, 217),
        (213, 207), (220, 196), (245, 190), (272, 193), (300, 203)])  # fmt: skip
_LE = [(0, 159), (144, 159), (144, 196), (54, 196), (54, 239), (132, 239), (132, 271), (54, 271), (54, 318), (145, 318), (145, 355), (0, 355)]
_LM = [(629, 159), (700, 159), (748, 282), (799, 159), (868, 159), (868, 355), (814, 355), (814, 222), (759, 358), (725, 358), (668, 222),
       (668, 355), (629, 355)]  # fmt: skip
_LN = [(1096, 159), (1160, 159), (1226, 288), (1226, 159), (1265, 159), (1265, 355), (1204, 355), (1135, 228), (1135, 355), (1096, 355)]


def siemens(d, at, k, ink):
    """The word mark; its plate's top left corner at pixel `at`, k pixels a millimetre."""

    def poly(p, dx=0):
        d.polygon([(at[0] + (x + dx - 41) / 50 * k, at[1] + (y - 55) / 50 * k) for x, y in p], fill=ink)

    s = spline(_LS[0], 6) + spline(_LS[1], 6)
    poly(s)
    poly(s, 1135)
    poly([(344, 159), (401, 159), (401, 355), (344, 355)])
    poly(_LE, 449)
    poly(_LE, 916)
    poly(_LM)
    poly(_LN)


def spot(px, py):
    return 131 + px / 14, 56.97 - py / 14


def box(x0, y0, x1, y1, r=(0, 0, 0, 0)):
    """Outline in photo pixels, corner radii top left, top right, bottom right, bottom left."""
    out = []
    for (cx, cy, sx, sy, a0), q in zip(((x0, y0, 1, 1, 180), (x1, y0, -1, 1, 270), (x1, y1, -1, -1, 0), (x0, y1, 1, -1, 90)), r, strict=True):
        n = 6 if q else 0
        for i in range(n + 1):
            a = math.radians(a0 + (90 * i / n if n else 45))
            out.append((cx + sx * q + q * math.cos(a), cy + sy * q + q * math.sin(a)))
    return out


def legend(pen):
    ln, tx = 0.36, 0.29

    def shape(pts, closed=True, w=ln):
        pen.line([spot(*p) for p in pts], w, closed)

    def ring(x, y, r):
        pen.ring(*spot(x, y), r / 14, ln)

    def word(s, x0, x1, y0, y1):
        a, b = spot(x0, y1), spot(x1, y0)
        pen.text(s, a[0], b[0], a[1], b[1] - a[1], tx)

    fins = []
    for i in range(14):
        c = 618 + 44 * i
        fins += [(c - 15, 372), (c - 8, 322), (c - 5, 319), (c + 5, 319), (c + 8, 322), (c + 15, 372), (c + 19, 380), (c + 25, 380)]
    frame = box(120, 77, 1692, 380, (20, 20, 0, 0))
    shape([(594, 380), *fins[:-2], (1212, 380), (1692, 380), *frame[7:14][::-1], *frame[:7][::-1], (120, 380)])
    shape(box(162, 223, 215, 327))
    x, y = spot(188, 263)
    pen.line([(x + 0.95 * math.cos(math.radians(a)), y + 0.95 * math.sin(math.radians(a))) for a in range(38, 323, 12)], ln)
    shape([(188, 263), (205, 263)], False)
    shape([(173, 296), (204, 296)], False)
    word("DC 24V", 292, 413, 125, 158)
    word("4A", 366, 410, 169, 201)
    shape([(298, 180), (348, 180)], False, 0.24)
    for q in (298, 317, 336):
        shape([(q, 190), (q + 12, 190)], False, 0.24)
    shape([(321, 217), (386, 217), (386, 265), (418, 265), (418, 306), (290, 306), (290, 265), (321, 265)])
    word("NEC CLASS 2", 436, 665, 271, 304)
    word("L+", 306, 343, 322, 355)
    word("M", 369, 403, 322, 355)
    word("DVI / VGA", 515, 688, 127, 160)
    shape(box(517, 170, 680, 230, (8, 8, 20, 20)))
    for q in (498, 698):
        ring(q, 201, 10)
    word("USB X1", 822, 948, 127, 160)
    for q, (x, y0, y1) in enumerate(((773, 172, 222), (773, 235, 287), (902, 172, 222), (902, 235, 287)), 1):
        shape(box(x, y0, x + 100, y1))
        word(f"P{q}", x + 34, x + (62 if q == 1 else 73), (y0 + y1) / 2 - 16, (y0 + y1) / 2 + 16)
    word("PN/IND. ETHERNET", 1070, 1418, 88, 121)
    word("(LAN) X2", 1163, 1318, 128, 161)
    for q, x in ((1, 1121), (2, 1247)):
        shape(box(x, 172, x + 112, 241))
        word(f"P{q}", x + 36, x + (68 if q == 1 else 78), 191, 223)
    word("COM1", 1290, 1393, 254, 287)
    word("FIELDBUS X3", 1436, 1668, 127, 160)
    for x, y in ((1283, 297), (1488, 174)):
        d = [(8, 0), (112, 0), (117, 2), (120, 8), (108, 56), (103, 63), (96, 65), (24, 65), (17, 63), (12, 56), (0, 8), (3, 2)]
        shape([(x + a, y + b) for a, b in d])
        for q in (-16, 137):
            ring(x + q, y + 33, 10)
    shape([(1495, 268), (1642, 268), (1642, 362), (1495, 362), (1495, 351), (1476, 351), (1476, 359), (1469, 359), (1469, 272), (1476, 272),
           (1476, 279), (1495, 279)])  # fmt: skip
    word("BATT.", 1513, 1617, 300, 332)
    for x in (122, 424):
        shape([(x, 590), (x, 412), (x + 92, 412), (x + 92, 590)], False)
        for y in (457, 531):
            ring(x + 46, y, 22)
    word("PWR", 232, 317, 440, 475)
    word("WD", 232, 294, 514, 549)
    word("L1", 371, 402, 440, 475)
    word("L2", 371, 409, 514, 549)
    word("SF", 531, 572, 440, 475)
    word("RUN/STOP", 531, 724, 514, 549)


# start and end of each letter along the case's y, from the squared-up photo
WORDS = [("S", 29.2, 32.7), ("I", 34.4, 35.0), ("M", 36.6, 42.6), ("A", 43.4, 48.7), ("T", 49.4, 53.4), ("I", 54.3, 54.9), ("C", 56.2, 60.8),
         ("M", 63.9, 70.4), ("I", 72.0, 72.6), ("C", 73.9, 78.4), ("R", 79.8, 83.8), ("O", 84.7, 90.4), ("B", 91.6, 95.5), ("O", 96.5, 102.1),
         ("X", 102.7, 107.5), ("P", 110.2, 114.2), ("C", 115.3, 120.0)]  # fmt: skip


def cover(path):
    """The whole painted sheet, seen from above."""
    import numpy as np

    x0, y0, w, h = COVER
    k = K * 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), GREY)
    d = art.ImageDraw.Draw(im)

    def to(x, y):
        return (x - x0) * k, (y0 + h - y) * k

    d.rectangle((to(BAND[0], 0)[0], 0, to(BAND[1], 0)[0], im.height), fill=TEAL)
    pen = Pen(im, to, k, WHITE)
    s = 0.62
    for c, p, q in WORDS:
        pen.glyph(c, p + s / 2, q - p - s, 0, 6.0 - s, s, 116.1 - s / 2)
    legend(pen)
    p = to(13.1, 122.9)
    d.rectangle((p[0], p[1], p[0] + 30 * k, p[1] + 8 * k), fill=PETROL)
    siemens(d, p, k, (240, 246, 245))
    im = im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)
    rng = np.random.default_rng(4)
    n = np.asarray(art.Image.fromarray((rng.random((im.height // 3, im.width // 3)) * 255).astype("uint8")).resize(im.size, art.Image.BICUBIC), "f4")
    v = np.asarray(im, "f4") * (1 + 0.05 * (n / 255 - 0.5))[..., None]
    art.Image.fromarray(v.clip(0, 255).astype("uint8")).save(path)
