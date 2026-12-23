"""Solder sides of the two boards of the Spectravideo SVI-728, and the places of all their joints (svi728_layout.py).
The solder sides in the service manual were looked at for the outline, the broad fields and the direction of the runs only: the
fields here are simplified shapes, and every track is laid by rule between the joints. No track is a copy."""

import math
import random

import art
from machines import svi728_layout as lay
from machines.zx81_inart import Sheet, smooth

PAD, PAD_HI, HOLE = (186, 188, 178), (224, 226, 218), (30, 40, 34)
BROWN, COPPER, BARE_BROWN = (150, 92, 52), (176, 114, 68), (122, 70, 40)
UNDER_MASK, UNDER_EDGE, UNDER_TRACK, UNDER_POUR = (10, 80, 56), (6, 62, 44), (56, 134, 88), (82, 146, 84)


def chip_pads(x, y, pins, wide, lying, pitch=25.4):
    half, n = (76.2 if wide else 38.1), pins // 2
    out = []
    for s in (-1, 1):
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            out.append((x + t, y + s * half) if lying else (x + s * half, y + t))
    return out


def small_pads(axial, discs, cans, transistors):
    out = [p for q in axial for p in (q[:2], q[2:4])]
    out += [(x + s * 25 * (1 - a), y + s * 25 * a) for x, y, a, *_ in discs for s in (-1, 1)]
    out += [(x + s * 0.2 * d * 10, y) for x, y, d, *_ in cans for s in (-1, 1)]
    for x, y, rz in transistors:
        c, n = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        out += [(x + q * c, y - q * n) for q in (-18, 0, 18)]
    return out


def flat_pads():
    x0, x1, y, n = lay.FLAT
    return [(x0 + 30 + i * (x1 - x0 - 60) / (n - 1), y) for i in range(n)]


def pads():
    """Every hole of the main board with a lead in it, or waiting for one."""
    out = [p for c in lay.CHIPS for p in chip_pads(*c[2:7])] + [p for c in lay.EMPTY for p in chip_pads(*c[1:6])]
    out += small_pads(lay.AXIAL, lay.DISCS, lay.CANS, lay.TRANSISTORS) + flat_pads()
    for x0, x1, a, b in ((1449, 2060, 221, 273), (1396, 2006, 98, 126)):
        out += [(x0 + i * (x1 - x0) / 24, y) for i in range(25) for y in (a, b)]
    out += [(637 + i * 21.8, y) for i in range(7) for y in (107, 150)]
    for y0 in lay.JOY:
        out += [(131, y0 - 41 + 27.7 * i) for i in range(4)] + [(160, y0 - 55 + 27.7 * i) for i in range(5)]
    out += [(174, 122), (249, 122), (323, 122), (199, 146), (298, 146), (174, 170), (249, 170), (323, 170)]
    out += [(200, 450), (300, 450), (326, 450), (200, 526), (300, 526), (326, 526)]
    x, y = lay.TRIMMER
    out += [(x - 24, y), (x + 24, y), (lay.CRYSTAL[0], lay.CRYSTAL[1] - 25), (lay.CRYSTAL[0], lay.CRYSTAL[1] + 25)]
    return out + [(lay.P13[0], y) for y in lay.P13[1]] + [(lay.P14[0], y) for y in lay.P14[1]]


def rf_pads():
    out = [p for _, x, y, n, w, turn, _ in lay.R_CHIPS for p in chip_pads(x, y, n, w, abs(turn))]
    out += small_pads(lay.R_AXIAL, lay.R_DISCS, lay.R_CANS, lay.R_TRANSISTORS) + [p for q in lay.R_LINKS for p in q]
    out += [(x + s * 45, y) for x, y in lay.R_DIODES for s in (-1, 1)]
    out += [(x + (i - 1) * 25, 1290) for x in lay.REGULATORS for i in range(3)]
    out += [(lay.P1[0], y) for y in lay.P1[1]] + [(lay.P2[0], y) for y in lay.P2[1]]
    out += [(1040, y) for y in (350, 435, 500, 580, 650, 730, 810)] + [
        (140, 60),
        (145, 98),
        (200, 200),
        (980, 112),
        (980, 158),
        (980, 250),
    ]
    out += [(x + d, y + e) for x, y, _ in lay.R_POTS for d, e in ((-25, 26), (25, 26), (0, -26))]
    x, y = lay.R_TRIMMER
    return [*out, (x - 24, y), (x + 24, y), (lay.R_CRYSTAL[0], 862), (lay.R_CRYSTAL[0], 912)]


def joints(s, at, r=9.6):
    for x, y in at:
        s.dot(x, y, r, PAD)
        s.dot(x - 1.5, y - 1.5, r * 0.62, PAD_HI)
        s.dot(x + 1, y + 1, r * 0.3, (120, 124, 116))


def cutout(s, pts, w, h):
    """What lies outside the outline."""
    k = s.k
    m = art.Image.new("L", s.im.size, 255)
    art.ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=0)
    s.im.paste((16, 22, 18), (0, 0), m)


def field(s, points, ink, gap, w=9):
    """Broad copper with a clear gap round it."""
    s.line([*points, points[0], points[1]], 2 * w, gap)
    s.poly(points, ink)


def hatch(s, box, ink, ground, step=44.0, bare=0.42):
    """Rectangle of copper with slanting openings."""
    x0, y0, x1, y1 = (round(q * s.k) for q in box)
    im = art.Image.new("RGB", (x1 - x0, y1 - y0), ink)
    d, h, q = art.ImageDraw.Draw(im), y1 - y0, step * s.k
    for i in range(-int(h / q) - 1, int((x1 - x0) / q) + 1):
        x = i * q
        d.polygon([(x + h, 0), (x + h + q * bare, 0), (x + q * bare, h), (x, h)], fill=ground)
    s.im.paste(im, (x0, y0))


def angled(p, q):
    """From p to q with one leg at 45 degrees."""
    (x, y), (u, v) = p, q
    if abs(v - y) > abs(u - x):
        return [p, (u, y + math.copysign(abs(u - x), v - y)), q]
    return [p, (x + math.copysign(abs(v - y), u - x), v), q]


# fmt: off
UNDER_FIELDS = [
    [(76, 0), (363, 0), (363, 90), (115, 90), (115, 218), (0, 218), (0, 118), (76, 118)], [(830, 0), (965, 0), (990, 122), (1160, 122), (1172, 0), (1216, 26), (1216, 60), (1110, 208), (830, 208)], [(514, 54), (594, 54), (594, 144), (572, 172), (514, 172)],
    [(2030, 0), (2282, 0), (2282, 126), (2030, 118)], [(2256, 760), (2282, 760), (2282, 1338), (1882, 1338), (1882, 1312), (2198, 1312), (2198, 1242), (2256, 1242)], [(1880, 1336), (1902, 1336), (1902, 1814), (1786, 1814), (1786, 1706), (1880, 1706)],
    [(0, 1000), (36, 1000), (36, 1724), (540, 1724), (540, 1788), (1800, 1788), (1800, 1814), (0, 1814)], [(130, 864), (220, 864), (220, 938), (130, 938)],
]
UNDER_HATCH = [(846, 20, 952, 200), (952, 140, 1064, 200), (110, 1738, 526, 1796)]
SUPPLY = [  # supply runs along the gaps between the columns of chips: width, course
    (20, [(388, 230), (388, 480)]), (20, [(505, 300), (505, 500)]), (20, [(655, 200), (655, 540)]), (18, [(712, 280), (712, 520)]), (20, [(290, 560), (318, 600), (318, 820)]), (20, [(895, 780), (895, 1160), (918, 1190), (918, 1220)]),
    (20, [(1122, 840), (1122, 1300)]), (20, [(1205, 800), (1205, 1390)]), (24, [(1590, 540), (1570, 860), (1578, 1180)]), (20, [(1545, 320), (1545, 780)]), (22, [(1905, 590), (1922, 640), (1905, 700), (1905, 1050)]), (20, [(1842, 720), (1842, 1030)]),
    (22, [(178, 1330), (178, 1730)]), (22, [(354, 1340), (354, 1730)]), (22, [(534, 1340), (534, 1790)]), (20, [(692, 1350), (692, 1740)]), (22, [(1572, 1330), (1572, 1730)]), (22, [(1350, 1500), (1350, 1720)]), (22, [(2176, 300), (2200, 420), (2200, 820)]),
    (20, [(2262, 470), (2262, 745)]),
]
RF_FIELDS = [
    [(0, 0), (1215, 0), (1215, 118), (1296, 118), (1296, 1332), (690, 1332), (690, 1298), (1140, 1298), (1200, 1250), (1276, 1250), (1276, 1010), (1196, 1010), (1196, 846), (1266, 846), (1266, 610), (1250, 330), (1220, 316), (1220, 96), (1114, 88), (1114, 32), (94, 32), (94, 112), (134, 140), (134, 304), (108, 330), (0, 330)],
    [(272, 132), (950, 132), (950, 362), (386, 362), (386, 230), (272, 230)], [(0, 1284), (62, 1284), (62, 1318), (690, 1318), (690, 1332), (0, 1332)], [(46, 866), (134, 866), (134, 940), (46, 940)],
    [(1010, 326), (1212, 326), (1212, 366), (1126, 366), (1126, 390), (1010, 390)], [(1010, 462), (1126, 462), (1126, 500), (1052, 546), (1010, 546)], [(1140, 520), (1206, 520), (1206, 556), (1140, 556)], [(1070, 720), (1184, 720), (1184, 824), (1070, 824)], [(460, 1254), (522, 1254), (522, 1300), (460, 1300)],
]
RF_RUNS = [  # width, course
    (30, [(585, 446), (990, 446), (1020, 420)]), (30, [(790, 508), (965, 508), (965, 580)]), (18, [(560, 412), (586, 384), (980, 384), (1000, 300), (1060, 300)]), (18, [(728, 446), (728, 560), (680, 610), (680, 626)]), (16, [(780, 590), (880, 590), (910, 640), (910, 790), (818, 830), (818, 930)]),
    (24, [(1010, 580), (1150, 580), (1186, 650), (1186, 700)]), (24, [(1010, 640), (1030, 690), (1030, 810)]), (22, [(1232, 340), (1232, 580), (1206, 620), (1206, 840)]), (14, [(200, 748), (570, 748)]), (14, [(170, 790), (520, 790), (520, 1000), (500, 1120)]),
    (14, [(30, 1180), (30, 1250), (150, 1250), (330, 1160), (420, 1160)]), (14, [(60, 1290), (380, 1290)]), (14, [(640, 1160), (740, 1160), (900, 1270), (1100, 1270), (1262, 1190), (1262, 1060)]), (16, [(800, 830), (800, 1040), (720, 1040)]),
]
# fmt: on


def main_under(path):
    """Solder side in the frame of the upper side: its tracks run from the rear to the front."""
    s = Sheet(lay.W, lay.H, 1350 / lay.W, UNDER_MASK)
    d, at = random.Random(31), pads()
    for x in range(120, 2200, 25):  # from pad to pad between the rows
        y, end = 230 + d.uniform(0, 60), 1300 if x > 1860 else 1700 if x < 560 else 1770
        while y < end - 40:
            ln = d.choice((120, 180, 260, 420, 560))
            j = d.choice((-25, -12, 0, 12, 25))
            q = [(x, y), (x, y + ln * 0.35), (x + j, y + ln * 0.35 + abs(j)), (x + j, min(y + ln, end))]
            if d.random() < 0.86:
                s.line(smooth(q), 12, UNDER_EDGE)
                s.line(smooth(q), 6, UNDER_TRACK)
                for e in (q[0], q[-1]):
                    s.dot(*e, 9.5, PAD)
            y += ln + d.uniform(14, 40)
    for i in range(25):  # between the cartridge connector and the expansion header
        a, b = 1396 + i * 25.4, 1449 + i * 25.4
        s.line(smooth([(a, 126), (a + 2, 156), (b - 3, 196), (b, 221)]), 7, UNDER_TRACK)
    for p in UNDER_FIELDS:
        field(s, p, UNDER_POUR, UNDER_EDGE, 7)
    for q in ((0, 0, 7, 1000), (1172, 0, 2040, 22), (2274, 120, 2282, 770)):
        s.box(*q, UNDER_POUR)
    for q in UNDER_HATCH:
        hatch(s, q, UNDER_POUR, UNDER_MASK, 52)
    for w, p in SUPPLY:
        s.line(smooth(p), w + 9, UNDER_EDGE)
        s.line(smooth(p), w, UNDER_POUR)
    for y in lay.P13[1]:  # broad ends for the supply leads
        s.line([(lay.P13[0] - 14, y), (lay.P13[0] + 26, y)], 24, UNDER_POUR)
    joints(s, at, 13)
    for x, y in lay.JOY_PINS:
        s.dot(x, y, 19, PAD)
        s.dot(x, y, 11, PAD_HI)
    for x, y in [*lay.SCREWS, *lay.STANDOFFS]:
        s.dot(x, y, 36, (168, 170, 160))
        s.dot(x, y, 18, HOLE)
    for q in lay.SLOTS:
        s.box(*q, HOLE)
    cutout(s, lay.OUTLINE, lay.W, lay.H)
    s.save(path)


def rf_under():
    """Short broad runs with round ends, a border of earth, and bundles from the rear corner and through the middle."""
    s = Sheet(lay.RW, lay.RH, 1024 / lay.RW, BARE_BROWN)
    d, at = random.Random(12), sorted(rf_pads())
    seen = set()
    for i, p in enumerate(at):
        near = sorted(at, key=lambda q: math.dist(q, p))[1:9]
        for q in d.sample(near, 2 if i % 2 else 1):
            if 14 < math.dist(q, p) < 190 and frozenset((p, q)) not in seen:
                seen.add(frozenset((p, q)))
                w = d.choice((10, 10, 13, 16))
                s.line(angled(p, q), w + 9, BARE_BROWN)
                s.line(angled(p, q), w, COPPER)

    def bundle(n, a, b, w=8):
        """n runs side by side between the courses a and b."""
        rows = [[(p[0] + (q[0] - p[0]) * i / (n - 1), p[1] + (q[1] - p[1]) * i / (n - 1)) for p, q in zip(a, b, strict=True)] for i in range(n)]  # fmt: skip
        for r in rows:
            s.line(smooth(r), w + 12, BARE_BROWN)
        for r in rows:
            s.line(smooth(r), w, COPPER)

    bundle(
        4,
        [(960, 52), (290, 52), (236, 84), (236, 216), (410, 390), (410, 480), (410, 540)],
        [(960, 112), (290, 112), (268, 130), (268, 200), (450, 382), (454, 480), (454, 540)],
    )
    bundle(
        4,
        [(120, 330), (46, 400), (46, 460), (92, 540), (92, 840), (170, 930), (280, 880)],
        [(130, 420), (92, 440), (92, 470), (134, 540), (134, 830), (190, 880), (270, 830)],
    )
    bundle(
        4,
        [(230, 700), (300, 640), (460, 560), (560, 548), (640, 610), (690, 720), (780, 850)],
        [(300, 720), (420, 660), (490, 600), (560, 600), (600, 650), (650, 760), (740, 900)],
    )
    bundle(3, [(740, 1050), (960, 1240), (1010, 1210)], [(690, 1070), (900, 1262), (980, 1262)])
    for w, p in RF_RUNS:
        s.line(p, w + 14, BARE_BROWN)
        s.line(p, w, COPPER)
        for e in (p[0], p[-1]):
            s.dot(*e, w * 0.8, COPPER)
    for p in RF_FIELDS:
        field(s, p, COPPER, BARE_BROWN)
    for q in ((330, 146, 896, 190), (400, 200, 456, 344), (400, 322, 930, 346), (884, 260, 936, 322)):
        hatch(s, q, COPPER, BARE_BROWN)
    s.box(456, 204, 868, 306, BARE_BROWN)
    for t, x, y, h in (("SVI-728", 648, 230, 14), ("POWER & VIDEO", 592, 260, 14), ("VERSION 1.3", 612, 290, 14), ("SVI", 790, 248, 34)):  # fmt: skip
        s.word(x, y, t, h, COPPER, mirror=True, spread=3)
    s.box(1064, 852, 1190, 956, BARE_BROWN)  # window without copper
    joints(s, at, 14)
    for x, y in lay.R_SCREWS:
        s.dot(x, y, 32, COPPER)
        s.dot(x, y, 17, HOLE)
    cutout(s, lay.R_OUTLINE, lay.RW, lay.RH)
    return s.im.resize((1024, 1052), art.Image.LANCZOS)
