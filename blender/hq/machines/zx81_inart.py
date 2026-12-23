"""Artwork for the inside of the ZX81: both sides of the main board and of the RAM pack's board, and an atlas with chip faces,
labels and the membrane's tails. All drawn from zx81_layout.py; no photo is used."""

import math
import random

import art
import bits
from machines import zx81_layout as lay
from machines.zx81_art import face

K = 2048 / lay.W
SILK, PPM = (226, 230, 222), 14.0
MASK, TIN_TRACK, POUR = (39, 74, 66), (139, 144, 134), (142, 142, 134)
UNDER_MASK, UNDER_TRACK = (13, 92, 74), (20, 158, 132)
PAD, PAD_HI = (150, 152, 146), (206, 208, 202)
COLOURS = {
    **bits.PATCHES, "disc": (178, 92, 48), "discgreen": (72, 82, 62), "bluecan": (86, 152, 204), "silver": (196, 198, 200), "sip": (40, 104, 172),
    "resistor": (202, 168, 124), "pcbedge": (120, 134, 104), "cap": (28, 28, 31), "coil": (62, 62, 65), "former": (124, 40, 24), "screwdark": (34, 33, 32),
    "ceramic": (206, 206, 196), "sleeve": (168, 146, 140), "steel": (176, 176, 172),
}  # fmt: skip
BANDS = {"k": (28, 24, 22), "b": (104, 58, 32), "r": (186, 40, 34), "o": (218, 106, 34), "y": (222, 180, 40), "g": (52, 118, 60), "u": (50, 74, 140),
         "n": (128, 126, 124), "d": (176, 140, 66), "w": (226, 224, 214)}  # fmt: skip


def smooth(pts, per=8):
    """Dense points of a curve through pts, without swinging out between them."""
    if len(pts) < 3:
        return list(pts)
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:], strict=False):  # every corner becomes a bend
        cut = min(26.0, 0.5 * math.dist(a, b), 0.5 * math.dist(b, c))
        p, q = (tuple(b[i] + (e[i] - b[i]) * cut / max(math.dist(b, e), 1e-6) for i in (0, 1)) for e in (a, c))
        out += [
            tuple(p[i] * (1 - t) ** 2 + 2 * b[i] * t * (1 - t) + q[i] * t * t for i in (0, 1))
            for t in (j / per for j in range(per + 1))
        ]
    return [*out, pts[-1]]


def resample(pts, n):
    """n points evenly along the line."""
    run = [0.0]
    for a, b in zip(pts, pts[1:], strict=False):
        run.append(run[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        s = run[-1] * i / (n - 1)
        while j < len(pts) - 2 and run[j + 1] < s:
            j += 1
        t = (s - run[j]) / max(run[j + 1] - run[j], 1e-6)
        out.append(tuple(pts[j][q] + (pts[j + 1][q] - pts[j][q]) * t for q in (0, 1)))
    return out


def bundle(n, first, last):
    """The n tracks between the first and the last one."""
    if n == 1 or not last:
        return [smooth(first)]
    a, b = resample(first, 25), resample(last, 25)
    return [
        smooth([tuple(p[q] + (r[q] - p[q]) * i / (n - 1) for q in (0, 1)) for p, r in zip(a, b, strict=True)], 3)
        for i in range(n)
    ]


class Sheet:
    """A board's picture; positions in the frame of the layout, drawn at twice the size."""

    def __init__(self, w, h, k, bg):
        self.k = k * 2
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def line(self, pts, w, col):
        q = [(x * self.k, y * self.k) for x, y in pts]
        r = w * self.k / 2
        self.d.line(q, fill=col, width=max(1, round(2 * r)), joint="curve")
        for x, y in (q[0], q[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def dot(self, x, y, r, col):
        k = self.k
        self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=col)

    def box(self, x0, y0, x1, y1, fill=None, line=None, w=5):
        k = self.k
        self.d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=fill, outline=line, width=max(1, round(w * k)))

    def poly(self, pts, col):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=col)

    def word(self, x, y, s, size, col=SILK, turn=0, mirror=False, spread=0.0, kind="bold"):
        """`size` is the height of the capitals; x, y the middle."""
        f = face(kind, size * self.k / 0.72)
        gap = spread * self.k
        wid = sum(f.getlength(c) + gap for c in s)
        t = art.Image.new("L", (round(wid) + 20, round(f.size * 1.5)), 0)
        d, at = art.ImageDraw.Draw(t), 10.0
        for c in s:
            d.text((at, t.height / 2), c, font=f, fill=255, anchor="lm")
            at += f.getlength(c) + gap
        if mirror:
            t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
        t = t.rotate(turn, expand=True)
        self.im.paste(col, (round(x * self.k - t.width / 2), round(y * self.k - t.height / 2)), t)

    def save(self, path, size=None):
        self.im.resize(size or (self.im.width // 2, self.im.height // 2), art.Image.LANCZOS).save(path)


def chip_pads(x, y, pins, wide, pitch=35.45, half=None):
    n, half = pins // 2, half or (106.5 if wide else 53.3)
    return [(x + s * half, y + (i - (n - 1) / 2) * pitch) for s in (-1, 1) for i in range(n)]


def pads():
    out = []
    for _, _, x, y, pins, wide, socket, sy, _ in lay.CHIPS:
        out += chip_pads(x, sy if socket else y, max(pins, socket), wide)
    for x, y, n, along in lay.ROWS:
        out += [(x + i * lay.PITCH * along, y + i * lay.PITCH * (1 - along)) for i in range(n)]
    for x0, y0, x1, y1, _ in lay.AXIAL:
        out += [(x0, y0), (x1, y1)]
    out += [(x, lay.DIODES[0][1]) for x, _, _ in lay.DIODES]
    for x, y, d, turned, _ in lay.DISCS:
        out += [(x + s * 35 * (1 - turned), y + s * 35 * turned) for s in (-1, 1)]
    return [p for p in out if 4 < p[0] < lay.W - 4 and 4 < p[1] < lay.H - 4]


def jack_pads():
    from machines import zx81_case as case

    return [(x, lay.py(y) + dy) for y in case.JACKS.values() for x, dy in ((44, 0), (108, -48), (108, 44))]


def holes(s, ring, hollow):
    for x, y in lay.HOLES:
        s.dot(lay.px(x), lay.py(y), 38, ring)
        s.dot(lay.px(x), lay.py(y), 25, hollow)


def main_top(path):
    s = Sheet(lay.W, lay.H, K, MASK)
    d = random.Random(81)
    for n, a, b in lay.TOP:
        for t in bundle(n, a, b):
            s.line(t, 13.5, (30, 60, 53))
            s.line(t, 7.4, TIN_TRACK)
    for w, pts in lay.TOP_WIDE:
        s.line(smooth(pts), w, POUR)
    # contacts, bare towards the edge
    for i in lay.WAYS:
        x = lay.WAY1 + i * lay.PITCH
        s.box(x - 8.5, 16, x + 8.5, 118, (166, 158, 146))
        s.box(x - 8.5, 16, x + 8.5, 24, (120, 112, 100))
        s.line([(x + d.uniform(-3, 3), 34), (x + d.uniform(-3, 3), 60)], 2, (112, 104, 94))
    for x, y in lay.VIAS:
        s.dot(x, y, 12.5, PAD)
        s.dot(x, y, 6.5, (12, 14, 13))

    # silk screen under the pads
    def frame(x0, y0, x1, y1, w=6):
        s.box(x0, y0, x1, y1, None, SILK, w)

    for _, _, x, y, pins, wide, socket, sy, _ in lay.CHIPS:
        n = max(pins, socket)
        cy = sy if socket != 24 else sy - lay.PITCH  # the place for the memory is two pins longer
        ln = (n + 4 if socket == 24 else n) / 4 * lay.PITCH + 10
        frame(x - 124, cy - ln, x + 124, cy + ln)
        s.d.pieslice(((x - 24) * s.k, (cy - ln - 24) * s.k, (x + 24) * s.k, (cy - ln + 24) * s.k), 0, 180, fill=SILK)
    frame(1331, 553, 1485, 882)
    s.d.pieslice((1384 * s.k, 529 * s.k, 1432 * s.k, 577 * s.k), 0, 180, fill=SILK)
    for r in ((1259, 470, 1299, 830), (696, 548, 738, 838), (852, 582, 896, 866), (1334, 1058, 1692, 1098), (1368, 1154, 1656, 1198), (1404, 1262, 1614, 1310),
              (1652, 1330, 1940, 1384), (722, 490, 842, 518), (228, 1063, 334, 1094), (232, 1111, 345, 1142), (406, 1093, 513, 1124), (200, 1201, 318, 1232),
              (447, 1288, 480, 1410), (1362, 345, 1386, 462), (1478, 345, 1502, 462), (1546, 345, 1570, 462), (298, 710, 328, 836), (286, 918, 398, 950), (216, 1154, 334, 1186),
              (438, 1156, 556, 1188), (668, 92, 698, 210), (745, 340, 775, 455), (836, 374, 954, 402), (836, 418, 954, 446), (936, 640, 984, 954)):  # fmt: skip
        frame(*r, 4.6)
    frame(-20, 14, 345, 636)
    for y in (lay.py(q) for q in (111.5, 97.7, 83.3)):
        frame(12, y - 80, 140, y + 74, 4.6)
    frame(12, 1356, 156, 1430, 4.6)
    for x, y, r in ((lay.TRANSISTORS[0][0], 30, 60), (lay.TRANSISTORS[1][0], 342, 54)):
        s.d.rounded_rectangle(
            [q * s.k for q in (x - r, y - 24, x + r, y + 24)], 18 * s.k, outline=SILK, width=round(4.6 * s.k)
        )
    for x, y, turned in (
        (465, 70, 0),
        (795, 78, 1),
        (722, 270, 1),
        (828, 470, 0),
        (230, 990, 0),
        (232, 890, 1),
        (1204, 1180, 0),
        (1770, 1032, 0),
    ):  # the two bars of a capacitor
        for q in (-11, 11):
            a, b = (34, 4) if turned else (4, 34)
            s.box(
                x + q * (1 - turned) - a / 2,
                y + q * turned - b / 2,
                x + q * (1 - turned) + a / 2,
                y + q * turned + b / 2,
                SILK,
            )
    s.poly([(246, 1016), (246, 1050), (272, 1033)], SILK)
    s.line([(222, 1033), (308, 1033)], 4.5, SILK)
    s.box(270, 1016, 275, 1050, SILK)
    s.line([(300, 1024), (330, 1000)], 4.5, SILK)
    s.line([(334, 1064), (378, 1034)], 4.5, SILK)
    s.line([(345, 1112), (352, 1070), (378, 1052)], 4.5, SILK)
    for x, y in [*pads(), *jack_pads(), (45, 1390), (88, 1390), (132, 1390), (180, 1296), (180, 1338), (180, 1382)]:
        s.dot(x, y, 14.5, PAD)
        s.dot(x - 2, y - 2, 9.5, PAD_HI)
        s.dot(x + 1, y + 1, 5, (120, 122, 118))
    for x, y in ((1887, 725), (1887, 752), (1887, 792)):  # links L1 and L2
        s.dot(x, y, 14, (166, 160, 150))
    holes(s, (50, 92, 78), (10, 14, 13))
    for t, x, y, turn, gap in (("SINCLAIR", 1232, 200, 0, 6), ("ZX81", 1458, 200, 0, 6), ("ISSUE", 1076, 376, 0, 5), ("ONE", 1238, 376, 0, 5), ("1A", 1166, 145, 0, 2), ("23A", 1938, 133, 0, 2),
                               ("USA 1", 364, 518, 90, 3), ("R1", 384, 66, 0, 2), ("C1", 420, 113, 0, 2), ("TR1", 608, 76, 0, 2), ("C2", 744, 40, 0, 2), ("C3", 940, 113, 0, 2), ("R2", 628, 125, 0, 2),
                               ("C4", 740, 146, 0, 2), ("R4", 792, 180, 0, 2), ("C5", 890, 230, 0, 2), ("TR2", 890, 298, 0, 2), ("R5", 944, 348, 0, 2), ("R6", 916, 470, 0, 2), ("R3", 832, 545, 0, 2),
                               ("RP1", 942, 517, 0, 2), ("R7", 770, 607, 0, 2), ("R10", 784, 675, 0, 2), ("R11", 814, 742, 0, 2), ("-R14", 802, 790, 0, 2), ("RP2", 1306, 426, 0, 2), ("C", 1282, 454, 0, 0),
                               ("R15", 1378, 286, 0, 2), ("R16", 1476, 286, 0, 2), ("R17", 1580, 286, 0, 2), ("IC4b", 1397, 660, -90, 2), ("IC4a", 1686, 530, 0, 2), ("L1", 1940, 731, 0, 2), ("L2", 1950, 774, 0, 2),
                               ("R33", 497, 937, 0, 2), ("C10", 290, 897, 0, 2), ("D9", 344, 977, 0, 2), ("R32", 412, 1012, 0, 2), ("R31", 420, 1048, 0, 2), ("R30", 524, 1072, 0, 2), ("R29", 410, 1212, 0, 2),
                               ("R28", 552, 1212, 0, 2), ("R27", 364, 1248, 0, 2), ("REG", 534, 1328, 0, 3), ("SW", 224, 1254, 0, 2), ("R", 350, 748, 0, 0), ("34", 350, 784, 0, 0), ("+", 940, 52, 0, 0),
                               ("C", 154, 1004, 0, 0), ("11", 154, 1036, 0, 0), ("R18-R22", 1476, 1032, 0, 2), ("C9", 1828, 1081, 0, 2), ("R23-R26", 1514, 1131, 0, 2), ("D1-D8", 1806, 1168, 0, 2), ("RP3", 1454, 1242, 0, 2),
                               ("C8", 1204, 1290, 0, 2)):  # fmt: skip
        s.word(x, y, t, 22, SILK, turn, spread=gap)
    s.save(path)


def main_under(path):
    s = Sheet(lay.W, lay.H, K, UNDER_MASK)
    # tin before mask: the wide tracks have a crumpled gleam
    d = random.Random(3506)
    s.box(lay.WAY1 - 36, 0, lay.W - 20, 122, (104, 122, 96))
    for pts in lay.BOTTOM_FILL:
        s.poly(pts, UNDER_TRACK)
    for w, pts in lay.BOTTOM_WIDE:
        s.line(smooth(pts), w + 5, (9, 74, 60))
        s.line(smooth(pts), w, (158, 160, 156) if w >= 50 else UNDER_TRACK)
    for n, a, b in lay.BOTTOM:
        for t in bundle(n, a, b):
            s.line(t, 13, (10, 78, 64))
            s.line(t, 7, UNDER_TRACK)
    for w, pts in lay.BOTTOM_WIDE:
        q = smooth(pts)
        for _ in range(len(q) * 3 if w < 50 else 0):
            i = d.randrange(len(q) - 1)
            t = d.random()
            x, y = (q[i][j] + (q[i + 1][j] - q[i][j]) * t + d.uniform(-w / 3, w / 3) for j in (0, 1))
            s.line(
                [(x, y), (x + d.uniform(-7, 7), y + d.uniform(-7, 7))], 1.6, d.choice(((60, 192, 168), (14, 136, 114)))
            )
    for i in lay.WAYS:
        x = lay.WAY1 + i * lay.PITCH
        w = 26 if i == 3 else 8.5
        s.box(x - w, 14, x + 8.5, 118, (184, 184, 178))
        s.line([(x + 1, 20), (x + 1, 66)], 5, (218, 218, 214))
    for x, y in lay.VIAS:
        s.dot(x, y, 12, UNDER_TRACK)
        s.dot(x, y, 6.5, (8, 26, 22))
    bed = (74, 104, 90)
    for _, _, x, _, pins, wide, socket, sy, _ in lay.CHIPS:
        q = chip_pads(x, sy, max(pins, socket), wide)
        half = len(q) // 2
        for col in (q[:half], q[half:]):
            s.line([col[0], col[-1]], 38, bed)
    for x, y, n, along in lay.ROWS:
        s.line([(x, y), (x + (n - 1) * lay.PITCH * along, y + (n - 1) * lay.PITCH * (1 - along))], 36, bed)
    s.line([(40, 1382), (190, 1382)], 40, (128, 132, 128))
    for x, y in [*pads(), *jack_pads(), (45, 1382), (88, 1382), (132, 1382), (180, 1296), (180, 1338), (180, 1382)]:
        s.dot(x, y, 14.5, (138, 140, 136))
        s.dot(x - 2, y - 3, 8.5, (214, 216, 212))
        s.dot(x + 1, y + 2, 4, (92, 94, 92))
    for x, y in ((144, 82), (144, 632), (266, 68)):
        s.dot(x, y, 27, (150, 148, 140))
        s.dot(x - 4, y - 4, 14, (208, 208, 202))
    holes(s, (96, 116, 96), (10, 20, 18))
    teal = (32, 172, 146)
    # reads from below, along the long side of the modulator
    s.word(212, 310, "sinclair", 26, teal, -90, True, 7, "med")
    s.word(148, 510, "1980", 24, teal, -90, True, 4)
    s.word(168, 300, "ISSUE ONE", 22, (62, 104, 92), -90, True, 4)
    s.word(90, 350, "PCB", 28, teal, -90, True, 14, "med")
    s.d.ellipse([q * s.k for q in (206, 500, 270, 564)], outline=teal, width=round(7 * s.k))
    s.word(238, 532, "c", 22, teal, -90, True)
    s.save(path)


def ram_board(path, under):
    k = 14.0
    s = Sheet(lay.RW, lay.RH, k, (13, 92, 74) if under else (34, 72, 60))
    track = UNDER_TRACK if under else (112, 128, 114)
    d = random.Random(163 + under)

    def y(v):
        return lay.RH - v

    for i in range(9):
        s.line([(3 + i * 0.9, y(8)), (3 + i * 0.9, y(20 + i * 3)), (8 + i * 1.1, y(24 + i * 3)), (8 + i * 1.1, y(62))] if i < 3 else
               [(4 + i * 5.6, y(9)), (4 + i * 5.6, y(13)), (10 + i * 4.6, y(17)), (10 + i * 4.6, y(41))], 0.5, track)  # fmt: skip
    for i in range(6):
        for q in range(8):
            x0 = 7.2 + 10.16 * i + 3.8
            if i < 5:
                a = y(53.2 + (q - 3.5) * 2.54)
                s.line([(x0, a), (x0 + 1.0, a + 0.9), (x0 + 2.54, a + 0.2)], 0.45, track)
    for i in range(7):
        s.line(
            [(4, y(41.4 + i * 0.75)), (24, y(41.4 + i * 0.75)), (28, y(40.6 + i * 0.75)), (46, y(40.6 + i * 0.75))],
            0.42,
            track,
        )
    s.line([(1.2, y(60)), (1.2, y(20)), (3, y(12))], 1.1, track)
    s.line([(46, y(12)), (61, y(12.4))], 3.0, (118, 122, 116))
    for _ in range(46):
        x, v = d.uniform(2, 60), d.uniform(10, 66)
        s.dot(x, y(v), 0.8, track)
        s.dot(x, y(v), 0.4, (10, 20, 18))
    if not under:
        s.word(32, y(68.4), "SINCLAIR ZX16K RAM ISSUE 3", 1.7, SILK, spread=0.12)
        for n, x, v, pins, _, _ in lay.RCHIPS:
            h = pins / 2 * 1.27 + 1.0
            s.box(x - 2.9, y(v + h), x + 2.9, y(v - h), None, SILK, 0.35)
        for i in range(6):
            s.word(12.3 + 10.16 * i if i < 5 else 63.0, y(56), f"IC{i + 1}", 1.6, SILK, -90)
        for t, x, v in (
            ("C2", 23, 65.0),
            ("C4", 41, 65.0),
            ("C6", 47.4, 65.2),
            ("C9", 13, 40.4),
            ("C10", 25.2, 40.4),
            ("C7", 42, 36.4),
            ("TR1", 69, 20.8),
            ("R1", 63.8, 22.4),
            ("COIL", 45.6, 11.2),
        ):
            s.word(x, y(v), t, 1.4)
        s.box(45.6, y(26.4), 61.4, y(11.6), None, SILK, 0.45)
        for a in (2.0, 10.0):
            for i in range(12):
                s.line([(1.6 + i * 5.2, y(a)), (4.2 + i * 5.2, y(a))], 0.45, SILK)
    pts = [(58.44 - i * 2.54, v) for i in range(23) for v in (3.6, 8.4) if i != 2]
    for _, x, v, pins, _, _ in lay.RCHIPS:
        pts += [(x + q * 3.81, v + (i - (pins / 2 - 1) / 2) * 2.54) for q in (-1, 1) for i in range(pins // 2)]
    for x, v in pts:
        s.dot(x, y(v), 0.95, PAD)
        s.dot(x - 0.1, y(v) - 0.1, 0.6, PAD_HI)
    for x, v in lay.RHOLES:
        s.dot(x, y(v), 3.0, (32, 104, 74))
        s.dot(x, y(v), 1.5, (10, 14, 13))
    s.save(path, (1024, round(1024 * lay.RH / lay.RW)))


def chip_face(w, h, lines, bg, ink, size, turn=-90, dimples=()):
    """Face of a chip, w x h mm with h along its pins; the lines read along it."""
    k = PPM
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    r = 1.3 * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=tuple(c // 2 for c in bg))
    for x in dimples:
        d.ellipse(
            (x * im.width - 1.6 * k, im.height / 2 - 1.6 * k, x * im.width + 1.6 * k, im.height / 2 + 1.6 * k),
            fill=tuple(c + 9 for c in bg),
        )
    for i, s in enumerate(lines):
        f = face("cond", size * k / 0.72)
        d.text(
            (im.width * 0.5, im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.65 * k),
            s,
            font=f,
            fill=ink,
            anchor="mm",
        )
    return im.rotate(turn, expand=True)


def modulator_label():
    """ASTEC UM1233: 15.2 x 30 mm, its long side along the machine's depth; words read from front to rear."""
    k = 16
    im = art.Image.new("RGB", (30 * k, round(15.2 * k)), (222, 218, 204))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, 3.6 * k), fill=(214, 46, 32))
    d.rectangle((0, 3.6 * k, im.width, 6.2 * k), fill=(24, 24, 25))
    for i in range(5):  # five diamonds
        x, y, r = (1.6 + i * 1.35) * k, 1.8 * k, 1.05 * k
        d.polygon([(x - r * 0.9, y), (x, y - r), (x + r * 0.9, y), (x, y + r)], outline=(236, 232, 224), width=4)
    d.text((1.0 * k, 4.9 * k), "ASTEC", font=face("bold", 2.0 * k / 0.72), fill=(240, 238, 232), anchor="lm")
    d.text((10.7 * k, 5.15 * k), "INTERNATIONAL", font=face("med", 1.15 * k / 0.72), fill=(240, 238, 232), anchor="lm")
    at = 7.2 * k
    for c in "UM1233":
        d.text((at, 10.0 * k), c, font=face("reg", 2.0 * k / 0.72), fill=(38, 38, 40), anchor="mm")
        at += 2.55 * k
    d.text((21.2 * k, 14.2 * k), "PHILIPPINES", font=face("reg", 0.95 * k / 0.72), fill=(60, 58, 56), anchor="lm")
    d.text((7.4 * k, 13.6 * k), "8209", font=face("med", 1.6 * k / 0.72), fill=(214, 66, 66), anchor="lm")
    return im.rotate(90, expand=True)


def tails():
    """The two tails of the membrane: 51.7 mm across, eight tracks on the right, five on the left; along it plain."""
    k = 12
    im = art.Image.new("RGB", (round(51.7 * k), 24), (112, 118, 124))
    d = art.ImageDraw.Draw(im)
    for x in (*(6.0 + 2.54 * i for i in range(5)), *(23.7 + 2.54 * i for i in range(8))):
        d.rectangle(((x - 0.62) * k, 0, (x + 0.62) * k, 24), fill=(206, 200, 184))
    return im


def strip(bg, bands):
    im = art.Image.new("RGB", (72, 14), bg)
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(bands):
        d.rectangle((13 + i * 13, 0, 18 + i * 13, 14), fill=BANDS[c])
    return im


def can(bg, stripe, words):
    im = art.Image.new("RGB", (150, 200), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 150, 24), fill=stripe)
    f = face("bold", 26)
    for y, t in ((90, words[0]), (150, words[1])):
        d.text((75, y), t, font=f, fill=stripe, anchor="mm")
    return im


def artwork(a):
    main_top(f"{a}/zx81_board.png")
    main_under(f"{a}/zx81_under.png")
    ram_board(f"{a}/zx81_ramtop.png", False)
    ram_board(f"{a}/zx81_ramunder.png", True)
    at = art.Atlas(2048, 1024, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {"astec": modulator_label(), "tails": tails()}
    chip = COLOURS["chip"]
    for _, ref, _, _, pins, _, _, _, lines in lay.CHIPS:
        pics[ref] = chip_face(
            13.2, pins / 2 * 2.54 + 0.3, lines, chip, (142, 142, 140), 1.9, dimples=() if ref == "IC1" else (0.2, 0.8)
        )
    for lines, colour in {(q[4], q[5]) for q in lay.RCHIPS}:
        n = next(q[3] for q in lay.RCHIPS if q[4] == lines)
        pics["r_" + lines[0]] = chip_face(
            5.6,
            n / 2 * 2.54 + 0.3,
            lines,
            (112, 152, 188) if colour == "blue" else chip,
            (24, 28, 40) if colour == "blue" else (150, 150, 148),
            1.15,
        )
    for b in {q[4] for q in lay.AXIAL} | {"bkoo"}:
        pics["res_" + b] = strip(COLOURS["resistor"], b)
    pics["diode"] = strip((184, 84, 40), "yby")
    pics["can_blue"] = can(COLOURS["bluecan"], (28, 40, 92), ("22µF", "16V"))
    pics["can_silver"] = can((34, 34, 38), (190, 190, 190), ("1µF", "50V"))
    im = art.Image.new("RGB", (150, 170), COLOURS["transistor"])
    for i, t in enumerate(("NEC JAPAN", "7805", "K2208G")):
        art.ImageDraw.Draw(im).text(
            (75, 36 + 46 * i), t, font=face("cond", 28 if i != 1 else 40), fill=(180, 180, 178), anchor="mm"
        )
    pics["reg"] = im.rotate(-90, expand=True)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/zx81_inside.png")
    return {"in_uv": uv, "in": rects}
