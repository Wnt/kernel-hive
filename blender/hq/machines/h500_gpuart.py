"""Printed matter of the graphics card, an ASUS ROG Strix with the outputs of a GTX 1080: circuit board, back plate, fan hubs.
Places on the board are pixels of one photo of the bare card (gpu-strix1080-06, enlarged to 1500 pixels), scaled by its contact strip:
G(px, py) gives mm along the card from the bracket and mm up from the tip of the contacts. Sources: h500.sources.md, "Inside".
"""

import math
import random

import art
from machines.h500_art import Board

S = 4.76  # pixels a mm
LONG, TIP = 288.0, 1467  # the board ends 288 mm from the bracket plate; py of the contacts' tip
MASK, TRACE, INK = (38, 37, 37), (50, 49, 49), (190, 190, 188)
HIGH = 124.4  # tip of the contacts to the edge towards the glass


def G(px, py):
    return (px - 75) / S, (TIP - py) / S


CANS = [(912, 912 + 40 * i, 6.0, 7.4) for i in range(11)] + [(x, y, 7.6, 8.0) for x, y in ((1130, 920), (1133, 1018), (1143, 1060), (1145, 1100), (1145, 1140), (1148, 1180), (1147, 1222), (1148, 1265), (1152, 1308))]  # fmt: skip
CHOKES = [(965, 945 + 42.2 * i, 9.8, 7.6) for i in range(10)] + [(1190, 1054, 7, 7), (1190, 1108, 7, 7), (1193, 1183, 7, 7), (505, 1368, 7, 7), (360, 1305, 6, 6)]  # fmt: skip
FETS = [(1022, 945 + 42.2 * i, 5.6, 6.4) for i in range(10)] + [(1062, 945 + 42.2 * i, 5.0, 5.0) for i in range(10)]
CHIPS = [
    (1285, 1125, 9, 9),
    (1250, 1270, 12, 12),
    (268, 1100, 5, 5),
    (322, 1306, 6, 6),
    (1355, 1232, 8, 10),
    (270, 1165, 5, 4),
]
MEMORY = [(405, 1080, 14, 11), (405, 1170, 14, 11), (800, 1130, 11, 14), (800, 1240, 11, 14)]
GPU = (612, 1190, 39.0, 16.4, 18.6)
PLATE = [(95, 945), (370, 950), (415, 884), (440, 884), (490, 950), (872, 950), (872, 1312), (764, 1390), (744, 1370), (822, 1312), (822, 1086), (786, 1082), (786, 1020),
         (636, 1020), (626, 1076), (590, 1076), (582, 1020), (420, 1020), (416, 1058), (230, 1058), (230, 1010), (110, 1010)]  # fmt: skip
SCREWS = [(1165, 893), (1398, 985), (1422, 1382), (1093, 970), (1103, 1243), (286, 1372), (143, 1425), (476, 1058), (742, 1058), (472, 1190), (742, 1190), (470, 1325), (606, 1325), (742, 1325)]  # fmt: skip
POWER = [(1247, 950, 3), (1340, 945, 4)]  # middle of each power socket, contacts in a row


def outline():
    """Edge of the circuit board, counter-clockwise in (along, up)."""
    q = [(118, 1410), (250, 1410), (250, 1445), (302, 1445), (302, 1420), (306, 1420), (306, 1464), (309, 1467), (358, 1467), (358, 1425), (367, 1425), (367, 1467), (702, 1467), (706, 1463),
         (706, 1420), (718, 1420), (718, 1446), (775, 1446), (775, 1428), (756, 1428), (756, 1410), (1430, 1410), (1446, 1394), (1446, 1170), (1420, 1170), (1420, 940), (1408, 928), (1188, 928), (1188, 875), (126, 875), (118, 883)]  # fmt: skip
    return [G(*p) for p in q]


def card_board(k=6):
    b = Board(LONG, HIGH, k, MASK)

    def p(x, y):
        a, h = G(x, y)
        return a, HIGH - h

    rng = random.Random("strix")
    for _ in range(520):
        x, y = rng.uniform(22, 284), rng.uniform(3, 110)
        a, e = rng.choice(((1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7))), rng.uniform(3, 13)
        b.line([(x, y), (x + a[0] * e, y + a[1] * e)], TRACE, 0.2)
    for x0, y0, x1, y1, n in ((210, 1070, 350, 1390, 150), (1160, 930, 1430, 1390, 330), (985, 930, 1100, 1360, 150), (430, 1340, 580, 1400, 40), (880, 1350, 1010, 1395, 30), (130, 900, 340, 942, 30), (310, 1395, 700, 1408, 40)):  # fmt: skip
        for _ in range(n):
            x, y = p(rng.uniform(x0, x1), rng.uniform(y0, y1))
            w, h = rng.choice(((1.6, 0.8), (0.8, 1.6), (1.0, 0.6), (2.2, 1.3)))
            b.box(
                x - w / 2 - 0.3 * (w > h),
                y - h / 2 - 0.3 * (h > w),
                x + w / 2 + 0.3 * (w > h),
                y + h / 2 + 0.3 * (h > w),
                (196, 196, 192),
            )
            b.box(
                x - w / 2, y - h / 2, x + w / 2, y + h / 2, rng.choice(((150, 122, 92), (170, 142, 108), (40, 40, 42)))
            )
    for q in (*CHOKES, *FETS, *CHIPS, *MEMORY):
        x, y = p(*q[:2])
        b.box(x - q[2] / 2 - 0.9, y - q[3] / 2 - 0.5, x + q[2] / 2 + 0.9, y + q[3] / 2 + 0.5, (176, 176, 172))
    x, y = p(*GPU[:2])
    b.line([(x - 27, y - 27), (x + 27, y - 27), (x + 27, y + 27), (x - 27, y + 27), (x - 27, y - 27)], INK, 0.2)
    b.ring(x, y, 46, 0.2, (90, 89, 88))
    for q in SCREWS:
        x, y = p(*q)
        b.dot(x, y, 3.0, (198, 130, 96))
        b.dot(x, y, 1.6, (14, 14, 15))
    for i in range(82):  # contacts
        a = 306 + 4.86 * i
        if not 354 < a < 370:
            x, y = p(a, 1435)
            b.box(x, y, x + 0.72, y + 6.7, (214, 178, 86))
    for x0, x1 in ((192, 255), (310, 372)):  # the two multi-card contacts on the upper edge
        for i in range(13):
            x, y = p(x0 + (x1 - x0) * i / 13, 878)
            b.box(x, y, x + 0.7, y + 4.6, (214, 178, 86))
    x, y = p(750, 1438)
    b.text("ASUS", x, y, 2.6, (214, 178, 86), "Inter:black:italic")
    b.text("PCI EXPRESS GRAPHICS", *p(1010, 890), 1.6, INK, "Menlo")
    return b.done()


EYE = [
    [(1044, 418), (1092, 470), (1078, 474), (1058, 452)],
    [
        (1084, 442),
        (1118, 446),
        (1158, 388),
        (1224, 360),
        (1316, 352),
        (1296, 362),
        (1232, 384),
        (1180, 420),
        (1132, 488),
        (1142, 514),
        (1112, 482),
    ],
    [
        (1160, 480),
        (1196, 424),
        (1250, 392),
        (1328, 372),
        (1316, 394),
        (1258, 408),
        (1222, 430),
        (1196, 470),
        (1252, 480),
        (1274, 442),
        (1204, 462),
        (1230, 432),
        (1312, 408),
        (1272, 500),
        (1240, 508),
    ],
]


def back_plate(k=5):
    """Brushed back plate with its lines, the maker's eye and four fields of open parts, after gpu-strix1080-02. That photo looks at
    the plate with the bracket on the left, as one does here from above with the contacts away from the viewer."""
    s = 4.52
    b = Board(284, 118, k, (44, 45, 48))

    def p(x, y):
        return (x - 88) / s, (y - 145) / s

    for i in range(590):
        c = 41 + (i * 31) % 8
        b.line([(0, i * 0.2), (284, i * 0.2)], (c, c, c + 2), 0.08)
    grey = (104, 106, 112)
    for q, t in (
        ([(200, 152), (278, 246), (300, 278), (346, 288), (346, 344), (124, 528), (124, 516), (330, 340)], 0.5),
        ([(176, 310), (242, 376), (242, 404), (150, 494)], 0.35),
        ([(476, 356), (354, 464), (400, 440), (476, 370), (476, 440)], 0.5),
        ([(364, 154), (450, 196), (536, 250), (632, 250), (700, 160)], 0.45),
        ([(860, 154), (744, 250), (696, 320), (696, 378), (744, 392), (790, 430), (790, 470), (880, 548)], 0.7),
        ([(794, 200), (794, 290), (868, 362)], 0.35),
        ([(1196, 154), (1000, 270), (1000, 300), (952, 364), (952, 520), (1024, 580), (1050, 650)], 0.9),
        ([(1080, 154), (1080, 190), (1010, 250), (1010, 330), (960, 420)], 0.45),
        ([(378, 612), (540, 466), (664, 466), (720, 500), (850, 602), (930, 602)], 0.6),
        ([(320, 580), (430, 500), (480, 500), (366, 580), (320, 580)], 0.4),
        ([(86, 600), (190, 500), (230, 470)], 0.35),
        ([(690, 500), (800, 580), (850, 612)], 0.35),
    ):
        b.line([p(*v) for v in q], grey, t)
    for g in EYE:
        b.poly([p(*v) for v in g], (232, 233, 236))
    b.text("ASUS", *p(498, 636), 6.4, (86, 88, 94), "Inter:black:italic")
    b.line([p(605, 620), p(605, 652)], (86, 88, 94), 0.4)
    b.text("STRIX", *p(740, 634), 7.0, (92, 94, 100), "Inter:black:italic", wide=1.25)
    for y in (262, 362, 472, 584):
        x0, y0 = p(870, y - 37)
        b.box(x0, y0, x0 + 10.6, y0 + 16.4, (16, 16, 18), 0.8)
        for j in range(3):
            b.box(x0 + 1.4, y0 + 0.8 + 5 * j, x0 + 9.2, y0 + 4.9 + 5 * j, (40, 41, 44))
    for x, y in ((463, 221), (725, 220), (458, 477), (722, 477)):
        b.dot(*p(x, y), 4.9, (192, 112, 74))
        b.dot(*p(x, y), 3.3, (58, 60, 64))
    for x, y in ((159, 160), (288, 174), (593, 217), (742, 178), (458, 346), (722, 346), (588, 477), (111, 561), (396, 645), (837, 580), (1358, 168), (1377, 551), (1152, 648)):  # fmt: skip
        b.dot(*p(x, y), 2.1, (206, 207, 210))
        b.dot(*p(x, y), 0.9, (40, 40, 42))
    for x, y in ((1070, 297), (1076, 566)):
        b.dot(*p(x, y), 3.4, (14, 14, 16))
        b.dot(*p(x, y), 2.4, (92, 88, 84))
    x, y = p(1063, 622)
    b.box(x, y, x + 13, y + 9, (18, 18, 20), 0.6)
    return b.done()


def fins(k=8):
    """Edges of the cooler's fins, 40 x 24 mm."""
    b = Board(40, 24, k, (46, 42, 40))
    for i in range(22):
        b.box(1.86 * i, 0, 1.86 * i + 0.5, 24, (172, 166, 160))
    return b.done()


def side_word(k=10):
    """Long side of the shroud: slashes, STRIX and the maker's words."""
    b = Board(120, 11, k, (70, 70, 74))
    for i in range(4):
        b.poly([(4 + 5 * i, 8.4), (6.2 + 5 * i, 8.4), (9.4 + 5 * i, 2.6), (7.2 + 5 * i, 2.6)], (150, 151, 156))
    b.text("STRIX", 42, 5.6, 4.4, (150, 151, 156), "Inter:black:italic", wide=1.2)
    b.text("REPUBLIC OF GAMERS", 92, 5.6, 2.4, (112, 113, 118), "Inter:bold")
    return b.done()


def fan_hub(kind, k=12):
    """Print on a fan's hub, 30 mm: a thin ring and the maker's name or its eye."""
    b = Board(30, 30, k, (30, 30, 32))
    b.ring(15, 15, 14.0, 0.5, (160, 162, 166))
    if kind == "ASUS":
        b.text("ASUS", 15, 15, 5.0, (206, 208, 212), "Inter:black:italic")
    else:
        for g in EYE:
            b.poly([(15 + (x - 1186) * 0.076, 15 + (y - 432) * 0.076) for x, y in g], (206, 208, 212))
    for i in range(40):
        t = math.tau * i / 40
        if i % 10 > 6:
            b.dot(15 + 12.2 * math.cos(t), 15 + 12.2 * math.sin(t), 0.22, (120, 122, 126))
    return b.done()


assert art
