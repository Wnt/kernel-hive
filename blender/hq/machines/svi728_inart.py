"""Artwork for the inside of the Spectravideo SVI-728: the main board, the power and video board and the keyboard's board on both
sides, and an atlas with chip faces and labels. All drawn from svi728_layout.py; no photo and no page of the manual is used.
The bundles of tracks follow the runs of the real board in number and direction, not track by track."""

import math
import random

import art
import bits
from machines import svi728_layout as lay
from machines.zx81_art import face
from machines.zx81_inart import Sheet, bundle, smooth

SILK, PPM = (226, 232, 224), 11.0
MASK, TRACK, POUR = (14, 78, 54), (104, 160, 92), (112, 168, 90)
UNDER_MASK, UNDER_TRACK, UNDER_POUR = (10, 80, 56), (56, 134, 88), (82, 146, 84)
TIN, PAD, PAD_HI, HOLE = (186, 160, 104), (186, 188, 178), (224, 226, 218), (30, 40, 34)
BROWN, COPPER, BROWN_SILK = (150, 92, 52), (176, 114, 68), (226, 214, 196)
KB_BROWN = (138, 78, 26)
# fmt: off
COLOURS = {
    **bits.PATCHES, "disc": (184, 92, 48), "bluecan": (112, 176, 204), "coil": (30, 104, 200), "navy": (34, 36, 74), "capgrey": (164, 164, 156), "resistor": (208, 176, 134), "resistor2": (214, 190, 156),
    "pcbedge": (146, 160, 108), "phenol": (146, 78, 40), "yellow": (214, 208, 60), "glue": (208, 176, 70), "hotglue": (222, 226, 218), "lacquer": (150, 22, 20), "clear": (200, 204, 200), "steel": (182, 183, 180),
    "tinplate": (160, 161, 157), "alu": (158, 160, 159), "alu2": (150, 151, 150), "white": (226, 224, 214), "void": (8, 8, 9), "template": (30, 30, 32), "rubber": (206, 204, 192), "carbon": (40, 40, 42),
    "stem": (24, 24, 26), "foam": (24, 24, 25), "paste": (232, 232, 228), "relay": (206, 186, 136), "copper": (184, 112, 66), "goldpin": (190, 164, 98), "orange": (226, 108, 50), "crystal": (196, 197, 194),
    "case": (207, 202, 189), "fibre": (212, 206, 184),
}
BANDS = {"k": (28, 24, 22), "n": (104, 58, 32), "r": (186, 40, 34), "o": (214, 100, 34), "y": (222, 180, 40), "v": (116, 62, 140), "b": (110, 60, 34), "u": (36, 60, 150), "g": (52, 118, 60)}

# upper side of the main board: number of tracks, course of the first one and of the last one (same frame as the layout)
TOP = [
    (2, [(384, 47), (430, 30), (455, 60), (458, 120), (512, 166), (790, 166), (815, 197), (945, 197), (985, 216), (1110, 216), (1130, 160), (1180, 150), (1230, 118)],
        [(146, 184), (330, 184), (390, 150), (450, 168), (520, 212), (590, 230), (670, 228)]),
    (4, [(545, 200), (940, 203), (985, 226), (1115, 226), (1140, 170), (1220, 165)], [(700, 216), (800, 232), (945, 236), (990, 250), (1130, 250), (1150, 190), (1400, 182)]),
    (6, [(1215, 80), (1260, 52), (1400, 52), (1440, 95)], [(1190, 100), (1215, 118), (1290, 116), (1330, 92), (1390, 92), (1460, 122)]),
    (2, [(1470, 38), (2110, 38), (2175, 122), (2255, 122)], [(1645, 72), (1660, 56), (2105, 56), (2190, 158), (2255, 160)]),
    (3, [(1270, 160), (1405, 158), (1430, 142), (1590, 140), (1610, 126)], [(1310, 180), (1350, 172), (1610, 172), (1620, 143), (2110, 143)]),
    (5, [(560, 276), (900, 262), (960, 290), (1110, 288), (1150, 300), (1330, 300)], [(610, 330), (820, 330), (900, 360), (1110, 366), (1300, 340)]),
    (5, [(1140, 268), (1165, 300), (1230, 312), (1420, 292), (1560, 298)], [(1130, 340), (1300, 330), (1420, 328), (1480, 340), (1550, 350)]),
    (3, [(1600, 298), (1730, 300), (1900, 318), (2090, 296)], [(1640, 316), (1700, 330), (1960, 332), (2100, 326)]),
    (4, [(1240, 380), (1400, 372), (1480, 396), (1700, 396), (1740, 382), (1860, 380)], [(1250, 412), (1400, 408), (1480, 428), (1640, 428), (1780, 404), (1900, 406)]),
    (5, [(380, 340), (640, 332), (800, 352)], [(380, 440), (620, 440), (800, 462)]),
    (4, [(866, 470), (1130, 474), (1330, 498), (1540, 500), (1590, 470), (2170, 462)], [(866, 514), (1130, 504), (1330, 526), (1590, 528), (1650, 510), (1820, 512)]),
    (3, [(1590, 540), (1660, 548), (1900, 520), (2210, 508), (2235, 480), (2235, 400), (2216, 380)], [(1590, 560), (1700, 566), (1900, 540), (2220, 522), (2246, 490), (2246, 390), (2220, 356)]),
    (9, [(110, 580), (420, 592), (720, 586), (1040, 600), (1150, 622), (1420, 622), (1560, 580), (1720, 584), (1790, 620)],
        [(60, 666), (400, 668), (560, 640), (800, 650), (980, 678), (1160, 684), (1320, 676), (1500, 640), (1620, 634)]),
    (3, [(800, 720), (1100, 726), (1700, 726), (1800, 748), (2060, 748)], [(560, 736), (760, 742), (960, 744), (1540, 744), (1750, 766), (2030, 770)]),
    (5, [(170, 742), (380, 748), (450, 740), (760, 728)], [(170, 790), (300, 796), (440, 780), (600, 756), (780, 746)]),
    (6, [(100, 866), (180, 850), (280, 846), (400, 860), (520, 856), (620, 884), (780, 886)], [(110, 906), (240, 872), (380, 900), (520, 888), (620, 912), (900, 912)]),
    (8, [(860, 884), (1160, 890), (1400, 876), (1640, 886), (1900, 872), (2080, 900)], [(800, 936), (1000, 962), (1160, 968), (1420, 958), (1560, 938), (1900, 930), (2150, 960)]),
    (6, [(290, 946), (430, 962), (660, 966), (780, 960), (900, 930)], [(260, 990), (420, 1002), (700, 1000), (800, 990), (870, 966)]),
    (6, [(400, 1040), (540, 1012), (590, 1032), (780, 1012), (1060, 1010)], [(420, 1056), (520, 1046), (560, 1062), (800, 1044), (1050, 1052)]),
    (6, [(1240, 1020), (1360, 1018), (1420, 1050), (1500, 1026), (1700, 1010), (1920, 1012)], [(1240, 1060), (1380, 1062), (1440, 1084), (1560, 1070), (1700, 1080), (1800, 1066)]),
    (6, [(1640, 1140), (1800, 1132), (1900, 1100), (2160, 1080)], [(1540, 1178), (1680, 1186), (1990, 1170), (2120, 1118)]),
    (4, [(310, 1140), (640, 1144), (700, 1100), (680, 1060)], [(360, 1168), (720, 1164), (900, 1150), (1000, 1160)]),
    (3, [(880, 1160), (1160, 1176), (1460, 1180), (1740, 1180), (1990, 1184)], [(960, 1200), (1160, 1200), (1320, 1192), (1570, 1190)]),
    (7, [(240, 1244), (640, 1256), (700, 1236), (860, 1238)], [(220, 1330), (480, 1332), (680, 1318), (840, 1326)]),
    (6, [(1440, 1206), (1600, 1212), (1900, 1204), (2130, 1240)], [(1480, 1310), (1600, 1338), (1760, 1326), (1990, 1312), (2140, 1270)]),
    (3, [(860, 1290), (1050, 1290), (1100, 1330), (1230, 1330)], [(870, 1344), (1080, 1354), (1170, 1376), (1460, 1370), (1480, 1336)]),
    (4, [(1180, 1210), (1420, 1214)], [(1170, 1250), (1420, 1244)]),
    (3, [(800, 1386), (1100, 1378), (1200, 1384), (1280, 1402)], [(820, 1470), (900, 1448), (1100, 1452), (1190, 1424)]),
    (3, [(770, 1790), (1000, 1786), (1240, 1770), (1500, 1790)], [(800, 1808), (1200, 1806), (1600, 1800), (1700, 1786)]),
]
# broad copper: width, course
WIDE = [
    (26, [(126, 440), (126, 492), (400, 492), (430, 512), (730, 512), (770, 552)]), (22, [(150, 552), (180, 574), (320, 580), (360, 536), (420, 536)]), (22, [(666, 552), (670, 532), (720, 532), (740, 552)]),
    (20, [(360, 316), (660, 316)]), (22, [(180, 304), (232, 304), (256, 342), (300, 342), (328, 302)]), (26, [(126, 780), (134, 820), (200, 820), (230, 806), (330, 820), (370, 802), (510, 794), (530, 818), (720, 818), (740, 844)]),
    (26, [(585, 796), (780, 788), (880, 802), (912, 772), (940, 794), (1210, 796)]), (26, [(1108, 844), (1220, 836), (1236, 816), (1520, 816), (1548, 796)]), (22, [(1222, 872), (1500, 882), (1604, 880)]),
    (22, [(906, 1112), (1090, 1114), (1106, 1140)]), (24, [(906, 944), (960, 944), (1090, 958), (1106, 978)]), (22, [(906, 1278), (1080, 1278), (1104, 1302)]), (22, [(906, 1428), (1090, 1428)]), (24, [(70, 1100), (620, 1100)]),
    (26, [(130, 1056), (150, 1052), (250, 1050), (300, 1016), (420, 1018)]), (24, [(260, 948), (300, 976), (636, 976)]), (30, [(0, 1186), (780, 1182), (800, 1198), (850, 1198), (860, 1164), (890, 1200), (960, 1200)]),
    (22, [(1290, 1106), (1370, 1104), (1390, 1088), (1550, 1088)]), (24, [(1614, 1032), (1900, 1028), (2104, 1026)]), (24, [(1576, 1190), (2210, 1190), (2262, 1136), (2262, 760)]), (22, [(1650, 1080), (1740, 1086), (1850, 1092)]),
    (24, [(1400, 168), (2168, 168), (2170, 340), (2262, 342), (2262, 700)]), (20, [(1430, 184), (2140, 184)]), (22, [(1470, 340), (1700, 342), (1956, 340)]), (24, [(1390, 480), (1560, 478), (1590, 464), (1890, 462), (1910, 444), (1996, 444), (2010, 470), (2140, 470), (2164, 446)]),
    (20, [(950, 446), (960, 422), (1106, 420)]), (20, [(1000, 612), (1050, 620), (1240, 620), (1290, 642)]), (22, [(1620, 698), (1786, 698), (1800, 720), (1830, 722)]), (18, [(1912, 690), (2170, 692)]),
    (30, [(150, 1366), (230, 1366), (240, 1342), (290, 1366), (430, 1368), (450, 1352), (480, 1370), (590, 1372), (620, 1352), (660, 1372), (850, 1372), (890, 1398), (910, 1396)]), (24, [(152, 1370), (152, 1276), (190, 1276)]),
    (34, [(1560, 1404), (1900, 1402)]), (26, [(880, 1534), (890, 1512), (1572, 1512), (1574, 1536), (1590, 1536)]), (30, [(640, 1746), (800, 1736), (820, 1754), (1590, 1756), (1630, 1728), (1760, 1732)]), (24, [(1612, 1446), (1836, 1446)]),
]
POURS = [
    [(66, 0), (334, 0), (330, 96), (116, 96), (116, 306), (0, 306), (0, 118), (50, 114), (66, 90)], [(460, 0), (2282, 0), (2282, 16), (1186, 16), (1186, 96), (1160, 128), (1140, 140), (1118, 160), (1118, 204), (985, 204), (800, 186), (790, 160), (790, 74), (812, 60), (812, 16), (500, 14)],
    [(486, 66), (560, 66), (570, 80), (570, 142), (556, 154), (506, 154), (486, 136)], [(2180, 0), (2282, 0), (2282, 94), (2180, 94)], [(134, 880), (204, 876), (216, 890), (216, 940), (204, 952), (144, 950), (134, 936)],
    [(0, 1262), (124, 1262), (132, 1274), (132, 1330), (124, 1338), (0, 1338)], [(0, 1712), (106, 1712), (120, 1726), (120, 1814), (0, 1814)], [(1776, 1722), (1900, 1722), (1900, 1814), (1776, 1814)],
    [(2180, 1226), (2282, 1226), (2282, 1342), (1880, 1342), (1880, 1322), (2180, 1322)], [(1878, 1322), (1902, 1322), (1902, 1814), (1878, 1814)], [(0, 306), (12, 306), (12, 1814), (0, 1814)], [(2272, 90), (2282, 90), (2282, 1340), (2272, 1340)],
    [(0, 1800), (1900, 1800), (1900, 1814), (0, 1814)], [(2180, 880), (2196, 870), (2244, 870), (2246, 940), (2234, 948), (2200, 944), (2180, 920)], [(508, 1742), (694, 1742), (694, 1770), (546, 1776), (546, 1814), (508, 1814)], [(1390, 972), (1440, 970), (1474, 1016), (1452, 1034), (1420, 1024)],
]
BARE = [  # tinned or lacquer-free corners
    [(66, 0), (334, 0), (330, 80), (116, 96), (100, 170), (0, 180), (0, 118), (50, 114), (66, 90)], [(820, 20), (960, 20), (970, 104), (1000, 124), (1100, 126), (1100, 190), (820, 176)], [(0, 1712), (106, 1712), (120, 1726), (120, 1814), (0, 1814)],
    [(1776, 1722), (1900, 1722), (1900, 1814), (1776, 1814)], [(2180, 1226), (2282, 1226), (2282, 1322), (2180, 1322)], [(2180, 880), (2196, 870), (2244, 870), (2246, 940), (2234, 948), (2200, 944), (2180, 920)], [(134, 880), (204, 876), (216, 890), (216, 940), (204, 952), (144, 950), (134, 936)],
]
# fmt: on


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


def grid(s, col, w):
    """Straight buses of the three groups of memory chips: the same shape repeated from chip to chip."""
    for i in range(14):
        y = 1364 + i * 25.4
        for x0, x1 in ((74, 226), (252, 404), (430, 584), (612, 764)):
            if x0 != 612 or i % 3:
                s.line(smooth([(x0, y), (x0 + 60, y), (x0 + 86, y - 13), (x1 - 34, y - 13), (x1 - 12, y)]), w, col)
        if i % 3 == 0:
            s.line(smooth([(764, y), (800, y + 10), (840, 1450 + i * 12)]), w, col)
    xs = [c[2] for c in lay.CHIPS if c[0] == "ram"]
    for i in range(1, 8):
        y = 1531 + i * 25.4
        for x in xs:
            s.line(smooth([(x - 38, y), (x - 12, y + 2), (x + 8, y + 14), (x + 30, y + 14), (x + 38, y + 24)]), w, col)
            s.line(smooth([(x + 38, y), (x + 64, y)]), w, col)
    for i in range(9):
        y = 1444 + i * 25.4
        s.line(smooth([(1629, y), (1660, y), (1680, y - 12), (1705, y)]), w, col)
        s.line(smooth([(1705, y), (1730, y + 4), (1755, y)]), w, col)
        s.line(smooth([(1755, y), (1780, y + 12), (1810, y - 4), (1831, y)]), w, col)


def cutout(s, pts, w, h):
    """What lies outside the outline."""
    k = s.k
    m = art.Image.new("L", s.im.size, 255)
    art.ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=0)
    s.im.paste((16, 22, 18), (0, 0), m)


def joints(s, at, r=9.6):
    for x, y in at:
        s.dot(x, y, r, PAD)
        s.dot(x - 1.5, y - 1.5, r * 0.62, PAD_HI)
        s.dot(x + 1, y + 1, r * 0.3, (120, 124, 116))


def mottle(s, polys, base, seed):
    d = random.Random(seed)
    for p in polys:
        s.poly(p, base)
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        for _ in range(int((max(xs) - min(xs)) * (max(ys) - min(ys)) / 420)):
            x, y = d.uniform(min(xs) + 6, max(xs) - 6), d.uniform(min(ys) + 6, max(ys) - 6)
            px = s.im.getpixel((min(int(x * s.k), s.im.width - 1), min(int(y * s.k), s.im.height - 1)))
            if px[0] > base[0] - 20 and abs(px[2] - base[2]) < 22:
                c = round(d.uniform(-10, 12))
                s.dot(x, y, d.uniform(2, 5), tuple(max(0, min(255, b + c)) for b in base))


def svi_box(s, x0, y0, x1, y1, ink, ground):
    """The small sign SVI 728 PERSONAL COMPUTER on the board."""
    s.box(x0, y0, x1, y1, ink)
    m = x0 + (x1 - x0) * 0.375
    s.box(m, y0 + 6, x1 - 6, y1 - 6, ground)
    h, y = y1 - y0, (y0 + y1) / 2
    s.word((x0 + m) / 2 + 2, y, "SVI", h * 0.62, ground, spread=2, kind="bold")
    s.word(m + h * 0.88, y, "728", h * 0.46, ink, spread=2, kind="med")
    for i, t in enumerate(("PERSONAL", "COMPUTER")):
        s.word(m + h * 2.32, y + (i - 0.5) * h * 0.36, t, h * 0.17, ink, spread=0.6, kind="med")


def main_top(path):
    s = Sheet(lay.W, lay.H, 2150 / lay.W, MASK)
    for p in POURS:
        s.poly(p, POUR)
    for n, a, b in TOP:
        for t in bundle(n, a, b):
            s.line(t, 11, (10, 64, 45))
            s.line(t, 5.6, TRACK)
    grid(s, TRACK, 5.6)
    for w, p in WIDE:
        s.line(smooth(p), w + 6, (10, 64, 45))
        s.line(smooth(p), w, POUR)
    mottle(s, BARE, TIN, 4)
    d = random.Random(7)
    vias = [p for n, a, b in TOP for t in bundle(n, a, b) for p in (t[0], t[-1])]
    vias += [(d.uniform(840, 2150), y + d.uniform(-9, 9)) for y in (590, 736, 880, 1008, 1186, 1346) for _ in range(26)]
    vias += [(d.uniform(150, 790), y + d.uniform(-8, 8)) for y in (590, 660, 746, 880, 1040, 1230) for _ in range(14)]
    for x, y in vias:
        s.dot(x, y, 9.5, (190, 186, 142))
        s.dot(x, y, 4.2, HOLE)
        if d.random() < 0.25:
            s.line([(x, y), (x + d.choice((-20, 20)), y + d.choice((-20, 0, 20)))], 5.6, TRACK)

    def frame(x0, y0, x1, y1, w=4):
        s.box(x0, y0, x1, y1, None, SILK, w)

    for name, x, y, pins, wide, lying in [*[q[1:7] for q in lay.CHIPS], *lay.EMPTY]:
        ln, h = pins / 4 * 25.4 + 7, 60 if wide else 27
        if lying:
            frame(x - ln, y - h, x + ln, y + h)
            s.word(
                x + (0 if wide else 6),
                y + h + 14 if name in ("IC39", "IC32", "IC33", "IC55") else y - h - (44 if wide else 36),
                name,
                17,
                SILK,
                spread=2,
            )
        else:
            frame(x - h, y - ln, x + h, y + ln)
            row = {"IC05": (x + 57, y - 12, -90), "IC04": (x + 57, y - 3, -90)}.get(name)
            if row:
                s.word(row[0], row[1], name, 17, SILK, row[2], spread=2)
            elif 1500 < y:
                s.word(x, 1493 if pins == 16 else 1752, name, 17, SILK, spread=2)
    for x, y, along, *_ in lay.DISCS:
        a, b = (14, 34) if along else (34, 14)
        s.d.ellipse([q * s.k for q in (x - a, y - b, x + a, y + b)], outline=SILK, width=round(3.5 * s.k))
    for x0, y0, x1, y1, _ in lay.AXIAL:
        s.line([(x0, y0), (x1, y1)], 3.5, SILK)
    # fmt: off
    WORDS = [
        ("C98", 1002, 522), ("R33", 811, 736), ("C72", 896, 736), ("C104", 902, 871), ("C86", 896, 1031), ("C79", 882, 1291), ("C82", 870, 1363), ("R62", 886, 1178), ("R29", 1462, 764), ("C24", 1510, 786), ("C83", 1610, 779), ("C78", 1588, 698),
        ("R22", 1564, 938), ("XT02", 1468, 1020), ("C25", 1628, 950), ("C107", 1520, 1168), ("C120", 1694, 1076), ("L1", 1854, 1022), ("D01", 1494, 1304), ("R37", 1494, 1388), ("R35", 1624, 1304), ("R36", 1624, 1388), ("J6", 1470, 1418), ("J5", 1522, 1418),
        ("C53", 822, 1752), ("C54", 926, 1752), ("C55", 1029, 1752), ("C56", 1132, 1752), ("C74", 280, 690), ("R81", 82, 1198), ("V.GND", 2143, 570), ("GND", 2152, 611), ("+12", 2157, 655), ("+5", 2163, 690), ("-12", 2160, 735), ("SW1", 2154, 776), ("SW2", 2154, 811), ("C102", 800, 520), ("R4", 146, 243), ("R3", 146, 328), ("R70", 495, 228), ("R40", 1222, 126),
    ]
    # fmt: on
    for t, x, y in WORDS:
        s.word(x, y, t, 16, SILK, spread=2)
    svi_box(s, 1491, 469, 1798, 530, SILK, MASK)
    s.word(1664, 548, "SPECTRAVIDEO", 17, SILK, spread=5)
    s.word(1712, 580, "INT'L LTD", 17, SILK, spread=5)
    s.word(1644, 612, "© Copyright", 17, SILK, spread=4, kind="med")
    s.word(1160, 330, "Made in Hong Kong", 14, SILK, spread=2, kind="med")
    s.word(1098, 361, "Version 1.4", 14, SILK, spread=2, kind="med")
    svi_box(s, 206, 1720, 434, 1766, POUR, MASK)
    for x in (1470, 1522):  # links J5, J6
        for q in (-1, 1):
            s.d.pieslice(
                [v * s.k for v in (x - 14, 1448 + q * 3 - 14, x + 14, 1448 + q * 3 + 14)],
                *((180, 360) if q < 0 else (0, 180)),
                fill=PAD,
            )
    joints(s, pads())
    for x, y in [*lay.SCREWS, *lay.STANDOFFS]:
        s.dot(x, y, 34, TIN)
        s.dot(x, y, 18, HOLE)
    for q in lay.SLOTS:
        s.box(*q, HOLE)
    cutout(s, lay.OUTLINE, lay.W, lay.H)
    s.save(path)


def main_under(path):
    """Solder side in the frame of the upper side: its tracks run from the rear to the front."""
    s = Sheet(lay.W, lay.H, 1350 / lay.W, UNDER_MASK)
    for p in [*POURS[:1], *POURS[3:4], *POURS[6:12]]:
        s.poly(p, UNDER_POUR)
    s.box(0, 1786, 1900, 1814, UNDER_POUR)
    s.box(0, 0, lay.W, 34, UNDER_POUR)
    d, at = random.Random(31), pads()
    for x in range(120, 2200, 25):  # from pad to pad between the rows
        y, end = 230 + d.uniform(0, 60), 1330 if x > 1890 else 1780
        while y < end:
            ln = d.choice((120, 180, 260, 420, 560))
            j = d.choice((-25, -12, 0, 12, 25))
            q = [(x, y), (x, y + ln * 0.35), (x + j, y + ln * 0.35 + abs(j)), (x + j, min(y + ln, end))]
            if d.random() < 0.86:
                s.line(smooth(q), 12, (6, 62, 44))
                s.line(smooth(q), 6, UNDER_TRACK)
                for e in (q[0], q[-1]):
                    s.dot(*e, 9.5, PAD)
            y += ln + d.uniform(14, 40)
    for i in range(25):  # between the cartridge connector and the expansion header
        s.line(
            smooth([(1396 + i * 25.4, 126), (1398 + i * 25.4, 160), (1446 + i * 25.4, 196), (1449 + i * 25.4, 221)]),
            6,
            UNDER_TRACK,
        )
    for w, p in ((26, [(1180, 700), (1180, 1500), (1240, 1520), (1240, 1790)]), (24, [(1470, 520), (1450, 900), (1470, 1250), (1440, 1420), (1440, 1790)]), (24, [(1890, 700), (1890, 1100), (1960, 1110)]),
                 (26, [(130, 460), (180, 540), (190, 900)]), (24, [(480, 330), (480, 520)]), (24, [(770, 860), (790, 1250), (800, 1370)]), (24, [(590, 1370), (590, 1790)]), (24, [(410, 1370), (410, 1790)])):  # fmt: skip
        s.line(smooth(p), w + 8, (6, 62, 44))
        s.line(smooth(p), w, UNDER_POUR)
    joints(s, at, 13)
    for x, y in [*lay.SCREWS, *lay.STANDOFFS]:
        s.dot(x, y, 36, (168, 170, 160))
        s.dot(x, y, 18, HOLE)
    for q in lay.SLOTS:
        s.box(*q, HOLE)
    cutout(s, lay.OUTLINE, lay.W, lay.H)
    s.save(path)


def rf_top():
    s = Sheet(lay.RW, lay.RH, 1024 / lay.RW, BROWN)
    ink = BROWN_SILK
    for x0, y0, x1, y1, _ in lay.R_AXIAL:
        s.line([(x0, y0), (x1, y1)], 3.5, ink)
        a, b, h = (x0 + x1) / 2, (y0 + y1) / 2, 15
        s.box(*((a - 34, b - h, a + 34, b + h) if y0 == y1 else (a - h, b - 34, a + h, b + 34)), None, ink, 3.5)
    for a, b in lay.R_LINKS:
        s.line([a, b], 4, ink)
    for _, x, y, n, _, turn, _ in lay.R_CHIPS:
        ln = n / 4 * 25.4 + 8
        s.box(*((x - ln, y - 28, x + ln, y + 28) if turn else (x - 28, y - ln, x + 28, y + ln)), None, ink, 4)
    for x, y, dia, *_ in lay.R_CANS:
        r = min(dia, 12) * 5.4
        s.d.ellipse([q * s.k for q in (x - r, y - r, x + r, y + r)], outline=ink, width=round(3.5 * s.k))
    for q in (lay.MODULATOR, lay.INLET, lay.SWITCH, lay.PHONO):
        s.box(*q, None, ink, 4)
    for x in lay.REGULATORS:
        s.box(x - 54, 1262, x + 54, 1310, None, ink, 4)
    # fmt: off
    for t, x, y, h in (
        ("VERSION 1.3", 1010, 60, 12), ("SV-728", 1040, 92, 14), ("RF", 1160, 150, 14), ("T5", 85, 1246, 15), ("T10", 552, 1284, 15), ("VR2", 366, 1296, 14), ("VR3", 622, 1300, 14), ("IC1", 440, 806, 15), ("IC2", 590, 1162, 15), ("IC3", 1028, 1078, 14),
        ("Power", 1169, 562, 15), ("Socket", 1174, 584, 15), ("Switch", 1168, 850, 15), ("XT01", 612, 846, 13), ("C89", 970, 1270, 13), ("R12", 528, 896, 13), ("R11", 528, 958, 13), ("R52", 712, 896, 13), ("D3", 940, 446, 13), ("D2", 940, 520, 13), ("D1", 940, 594, 13),
        ("D4", 940, 670, 13), ("D6", 940, 746, 13), ("D5", 940, 822, 13), ("L1", 380, 528, 13), ("L2", 264, 818, 13), ("R15", 234, 962, 13), ("R16", 176, 1102, 13), ("R20", 412, 1052, 13), ("R42", 896, 1174, 13), ("R41", 1250, 1062, 13), ("R45", 1250, 1118, 13),
        ("R9", 508, 664, 13), ("R10", 508, 612, 13), ("ZD2", 730, 650, 13), ("R43", 730, 725, 13), ("(R17)", 350, 836, 13), ("(T11)", 268, 836, 13), ("P2", 60, 420, 14), ("P1", 100, 850, 14), ("C95", 735, 1216, 13), ("C94", 838, 1300, 13), ("C93", 912, 1300, 13),
    ):  # fmt: skip
        s.word(x, y, t, h, ink, spread=1.5, kind="med")
    # fmt: on
    joints(s, rf_pads(), 10)
    for x, y in lay.R_SCREWS:
        s.dot(x, y, 30, (170, 120, 80))
        s.dot(x, y, 17, HOLE)
    cutout(s, lay.R_OUTLINE, lay.RW, lay.RH)
    return s.im.resize((1024, 1052), art.Image.LANCZOS)


def rf_under():
    """Broad copper with narrow gaps; the runs are laid between the leads by rule, only the large fields follow the real board."""
    s = Sheet(lay.RW, lay.RH, 1024 / lay.RW, (128, 74, 42))
    for p in ([(0, 0), (1215, 0), (1215, 118), (1296, 118), (1296, 330), (1110, 330), (1110, 44), (130, 40), (130, 330), (0, 330)], [(274, 130), (955, 130), (955, 370), (395, 370), (395, 230), (274, 230)], [(1010, 330), (1230, 330), (1230, 540), (1010, 540)],
              [(1200, 330), (1296, 330), (1296, 1010), (1200, 1010)], [(1020, 580), (1220, 580), (1220, 840), (1020, 840)], [(1010, 850), (1200, 850), (1200, 970), (1060, 970)], [(0, 1300), (1296, 1300), (1296, 1332), (0, 1332)], [(1200, 1250), (1296, 1230), (1296, 1332), (1200, 1332)],
              [(46, 866), (134, 866), (134, 940), (46, 940)]):  # fmt: skip
        s.poly(p, COPPER)
    s.box(474, 204, 868, 304, (128, 74, 42))
    for t, x, y, h in (
        ("SVI-728", 648, 230, 14),
        ("POWER & VIDEO", 592, 260, 14),
        ("VERSION 1.3", 612, 290, 14),
        ("SVI", 790, 248, 34),
    ):
        s.word(x, y, t, h, COPPER, mirror=True, spread=3)
    d, at = random.Random(12), sorted(rf_pads())
    for i, (x, y) in enumerate(at):
        near = sorted(at, key=lambda q: math.dist(q, (x, y)))[1:9]
        for q in d.sample(near, 2 if i % 2 else 1):
            if 14 < math.dist(q, (x, y)) < 190:
                m = (
                    (q[0], y + math.copysign(abs(q[0] - x), q[1] - y))
                    if abs(q[1] - y) > abs(q[0] - x)
                    else (x + math.copysign(abs(q[1] - y), q[0] - x), q[1])
                )
                s.line([(x, y), m, q], 10, COPPER)
    for i in range(5):
        s.line(
            smooth(
                [
                    (105, 372 + i * 25),
                    (60 + i * 14, 440 + i * 8),
                    (90 + i * 14, 560),
                    (130 + i * 13, 640),
                    (130 + i * 13, 860),
                    (180 + i * 8, 930 - i * 10),
                    (330, 930 - i * 12),
                ]
            ),
            7,
            COPPER,
        )
    joints(s, at, 14)
    for x, y in lay.R_SCREWS:
        s.dot(x, y, 32, COPPER)
        s.dot(x, y, 17, HOLE)
    cutout(s, lay.R_OUTLINE, lay.RW, lay.RH)
    return s.im.resize((1024, 1052), art.Image.LANCZOS)


def key_board(contacts):
    """Phenolic board of the keyboard, 359 x 118.4 mm with its front edge down. Contact side: carbon fields under the keys;
    back: bare, the fields shine through."""
    w, y0, y1 = lay.KB_PCB
    k = 2048 / w
    im = art.Image.new("RGB", (2048, round((y1 - y0) * k)), KB_BROWN)
    d, q = art.ImageDraw.Draw(im), random.Random(9 + contacts)

    def P(x, y):
        return (x + w / 2) * k, (y1 - y) * k

    for x, y in lay.key_spots():
        a, b = P(x, y)
        if contacts:
            for s in (-1, 1):
                d.line([(a, b), (a + s * 9 * k, b)], fill=(120, 60, 26), width=8)
            d.ellipse((a - 4.2 * k, b - 4.2 * k, a + 4.2 * k, b + 4.2 * k), fill=(34, 33, 34))
            for i in (-2, 0, 2):
                d.line((a + i * k, b - 3.4 * k, a + i * k, b + 3.4 * k), fill=KB_BROWN, width=3)
        else:
            d.ellipse((a - 3.4 * k, b - 3.4 * k, a + 3.4 * k, b + 3.4 * k), fill=(148, 66, 28))
    if contacts:
        for i in range(8):
            y = 2 + i * 13.4
            pts = [
                P(-172, y),
                P(-60 + i * 4, y),
                P(-54 + i * 4, y + 3),
                P(60 + i * 5, y + 3),
                P(66 + i * 5, y),
                P(172, y),
            ]
            d.line(pts, fill=(120, 60, 26), width=8, joint="curve")
    for _ in range(46):
        a, b = P(q.uniform(-172, 172), q.uniform(y0 + 6, y1 - 6))
        d.ellipse((a - 4, b - 4, a + 4, b + 4), fill=(120, 60, 28) if q.random() < 0.7 else (40, 26, 18))
    return im


def boards(path):
    """One sheet: power and video board from above and below, then the two sides of the keyboard's board."""
    top, low = key_board(1), key_board(0)
    im = art.Image.new("RGB", (2048, 1052 + 2 * top.height + 8), BROWN)
    im.paste(rf_top(), (0, 0))
    im.paste(rf_under(), (1024, 0))
    im.paste(top, (0, 1056))
    im.paste(low, (0, 1060 + top.height))
    im.save(path)
    h = im.height
    v = [1 - q / h for q in (0, 1052, 1056, 1056 + top.height, 1060 + top.height, 1060 + 2 * top.height)]
    return {
        "rf_top": (0, v[1], 0.5, v[0]),
        "rf_under": (0.5, v[1], 1, v[0]),
        "kb_top": (0, v[3], 1, v[2]),
        "kb_under": (0, v[5], 1, v[4]),
    }


def chip_face(w, h, lines, wide):
    """Face of a chip, w x h mm with h along its pins; the lines read from the notch on."""
    k = PPM
    im = art.Image.new("RGB", (round(h * k), round(w * k)), COLOURS["chip"])
    d = art.ImageDraw.Draw(im)
    ink, r = (152, 154, 152), (1.3 if wide else 0.9) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(20, 20, 21))
    if wide:
        for x in (0.2, 0.8):
            q = 1.7 * k
            d.ellipse(
                (x * im.width - q, im.height / 2 - q, x * im.width + q, im.height / 2 + q),
                fill=(33, 32, 35),
                outline=(54, 53, 56),
            )
    size = 1.75 if wide else 1.5
    for i, s in enumerate(lines):
        y = im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.5 * k
        d.text((im.width / 2, y), s, font=face("cond", size * k / 0.72), fill=ink, anchor="mm")
    return im.rotate(-90, expand=True)


def strip(look):
    """Colour bands of a resistor; the bodies of the diodes."""
    solid = {"diode": ((34, 32, 34), (190, 190, 186)), "zener": ((190, 96, 50), (30, 26, 26))}.get(look)
    im = art.Image.new("RGB", (72, 14), solid[0] if solid else COLOURS["resistor2"])
    d = art.ImageDraw.Draw(im)
    if solid:
        d.rectangle((50, 0, 58, 14), fill=solid[1])
        return im
    for i, c in enumerate(look + "d"):
        d.rectangle((13 + i * 13, 0, 18 + i * 13, 14), fill=BANDS.get(c, (176, 140, 66)))
    return im


def sleeve(bg, ink, words, w=260, h=190):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, h * 0.02, w, h * 0.16), fill=tuple(round(c * 0.82) for c in bg))
    for q in range(3):
        d.line((w * (0.24 + 0.3 * q), h * 0.09, w * (0.32 + 0.3 * q), h * 0.09), fill=ink, width=6)
    for i, s in enumerate(words):
        d.text((w / 2, h * (0.42 + 0.22 * i)), s, font=face("bold", h * 0.17), fill=ink, anchor="mm")
    return im


def label(w, h, lines, bg, ink, size, k=16):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        y = im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.6 * k
        d.text((im.width / 2, y), s, font=face("cond", size * k / 0.72), fill=ink, anchor="mm")
    return im


def modulator_lid():
    """67 x 34.8 mm, rear edge up: four tuning holes, and the maker's label upside down."""
    k = 9
    im = art.Image.new("RGB", (67 * k, round(34.8 * k)), (168, 169, 165))
    d, q = art.ImageDraw.Draw(im), random.Random(8)
    for _ in range(160):
        x, y, c = q.uniform(0, im.width), q.uniform(0, im.height), q.choice((-4, 3, 5))
        d.line((x, y, x + q.uniform(-24, 24), y + q.uniform(-6, 6)), fill=(168 + c, 169 + c, 165 + c), width=1)
    for x, y in ((19.5, 5.2), (43, 8.0), (5.6, 15.0), (28.6, 24.6)):
        d.ellipse(
            [(v + s * 2.1) * k for s in (-1, 1) for v in (x, y)], fill=(20, 20, 20), outline=(140, 141, 138), width=2
        )
    lab = art.Image.new("RGB", (28 * k, 15 * k), (206, 206, 200))
    e = art.ImageDraw.Draw(lab)
    e.rectangle((0, 0, lab.width, 2.6 * k), fill=(176, 44, 34))
    e.rectangle((0, 2.6 * k, lab.width, 6.4 * k), fill=(32, 30, 30))
    e.text((3 * k, 4.5 * k), "ASTEC", font=face("bold", 1.7 * k / 0.72), fill=(230, 230, 224), anchor="lm")
    e.text((3 * k, 9 * k), "UM1286-2", font=face("med", 1.6 * k / 0.72), fill=(40, 38, 38), anchor="lm")
    e.text((3 * k, 12.4 * k), "MALAYSIA", font=face("med", 1.5 * k / 0.72), fill=(40, 38, 38), anchor="lm")
    im.paste(lab.rotate(180), (round(35.4 * k), round(15.4 * k)))
    return im


def heat_plate():
    """White painted aluminium on the video chip: a red stroke near the notch, two beads of yellow glue across it."""
    k = 10
    im = art.Image.new("RGB", (round(51.6 * k), round(13.8 * k)), (214, 216, 214))
    d = art.ImageDraw.Draw(im)
    d.line((3.6 * k, 1.2 * k, 2.8 * k, 11.4 * k), fill=(190, 36, 34), width=17)
    return im


def artwork(a):
    main_top(f"{a}/svi728_board.png")
    main_under(f"{a}/svi728_under.png")
    sheet = boards(f"{a}/svi728_boards.png")
    at = art.Atlas(2048, 1408, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {"modlid": modulator_lid(), "heat": heat_plate()}
    for *_, pins, wide, _, lines in lay.CHIPS:
        pics["f_" + "|".join(lines) + str(pins)] = chip_face(13.2 if wide else 5.6, pins / 2 * 2.54 + 0.3, lines, wide)
    for _, _, _, pins, _, _, lines in lay.R_CHIPS:
        pics["f_" + "|".join(lines) + str(pins)] = chip_face(5.6, pins / 2 * 2.54 + 0.3, lines, 0)
    for look in {q[4] for q in [*lay.AXIAL, *lay.R_AXIAL]}:
        pics["a_" + look] = strip(look)
    pics["l_cap"] = sleeve((34, 34, 40), (206, 206, 210), ("2200µF", "25V"), 420, 300)
    pics["l_bluecan"] = sleeve(COLOURS["bluecan"], (24, 40, 66), ("4700µF", "16V"), 420, 300)
    pics["l_capgrey"] = sleeve(COLOURS["capgrey"], (40, 40, 42), ("470µF", "25V"))
    pics["l_navy"] = sleeve(COLOURS["navy"], (206, 206, 214), ("470µF", "25V"))
    for n, bg, ink in (
        ("bluecan", COLOURS["bluecan"], (24, 40, 66)),
        ("cap", (34, 34, 40), (206, 206, 210)),
        ("navy", COLOURS["navy"], (206, 206, 214)),
    ):
        pics["s_" + n] = sleeve(bg, ink, ("10µF", "25V"), 200, 150)
    pics["regulator"] = label(10, 9, ("TIP31",), COLOURS["transistor"], (170, 170, 168), 1.7)
    pics["regulator2"] = label(10, 9, ("TIP32",), COLOURS["transistor"], (170, 170, 168), 1.7)
    pics["romqc"] = label(9, 7, ("PASS",), (222, 218, 200), (60, 60, 110), 1.6)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/svi728_inside.png")
    return {"in_uv": uv, "in": rects, "in_sheet": sheet}
