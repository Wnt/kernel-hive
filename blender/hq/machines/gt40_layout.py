"""Where things sit inside the GT40: plain numbers, no Blender. Sources: gt40.sources.md, "Inside".

Frame of gt40_display.py: x right, y = 0 at the lower front edge of the display cover, z = 0 the desk, millimetres.
Boards keep the pixels of their component drawings (GT40 and PDP-11/05 engineering drawings); `uv` turns them into
millimetres from the middle of the board, u towards contact row A and v towards the handles.
"""

import random

HEX, QUAD, DEEP = 398.5, 265.2, 214.0  # 15.69, 10.44 and 8.44 in
FINGER = 12.7
CAGE_X, CAGE_Y = -98.0, 216.5  # middle of a hex module in the card cage
PITCH, TOP_Z = 12.7, 116.8  # slots are half an inch apart; upper face of the board in slot 1


def slot_z(n):
    return TOP_Z - (n - 1) * PITCH


def grid(xs, ys, skip=(), pins=14, up=False):
    """DIPs on a grid: up = pins in two vertical rows."""
    return [("d", x, y, pins, up) for y in ys for x in xs if (x, y) not in skip]


def dips(places, pins=14, up=False):
    return [("d", x, y, pins, up) for x, y in places]


def cans(places, r=4.6, col="can"):
    return [("t", x, y, r, col) for x, y in places]


def scatter(seed, n, box, taken, mm, long=(6.4, 6.4, 9.5), step=2.54, near=2.2):
    """Small resistors and capacitors in the free places of a discrete area. Their number and mean size follow the
    drawing, the single places do not: ESTIMATE."""
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    out, busy = [], list(taken)
    for _ in range(n * 40):
        if len(out) >= n:
            break
        x, y, up = r.uniform(x0, x1), r.uniform(y0, y1), r.random() < 0.55
        ln = r.choice(long)
        w, h = (3.0, ln + 4) if up else (ln + 4, 3.0)
        if any(
            abs(x - a) * mm < (w + c) / 2 + near - 2 and abs(y - b) * mm < (h + d) / 2 + near - 2 for a, b, c, d in busy
        ):
            continue
        busy.append((x, y, w, h))
        out.append(("r", x, y, ln, up, r.choice(("res", "res", "res", "res2", "diode", "tantal"))))
    return out


def room(parts):
    """Rough footprint in mm of each part."""
    out = []
    for q in parts:
        if q[0] == "d":
            a, b = q[3] / 2 * 2.54 + 1, (16.5 if q[3] >= 24 else 9.0)
            out.append((q[1], q[2], *((b, a) if q[4] else (a, b))))
        elif q[0] == "t":
            out.append((q[1], q[2], 2 * q[3], 2 * q[3]))
        elif q[0] == "b":
            out.append((q[1], q[2], q[3], q[4]))
        elif q[0] == "r":
            out.append((q[1], q[2], *((3, q[3] + 3) if q[4] else (q[3] + 3, 3))))
    return out


# --- the modules ----------------------------------------------------------------------------------------------

_a320 = (
    grid((412, 492, 575, 656, 738, 820), (687, 744, 803, 860))
    + dips(((423, 540), (423, 580), (500, 580), (423, 620), (500, 620)))
    + dips(((903, 650), (900, 700), (915, 770), (915, 850)), 16)
    + dips(((817, 405), (1050, 530), (1287, 605), (1290, 415), (1308, 520), (1382, 632), (1417, 632), (838, 618)), 8, True)
    + [("b", 1050, 763, 64.4, 94.0, 9.6, "dac", "dac"), ("b", 1235, 763, 64.4, 94.0, 9.6, "dac", "dac")]
    + [("j", 1405, 483, 21.5, 66.0, 9.0), ("p", 1373, 748), ("p", 1432, 748)]
    + [("b", 473, 410, 9.5, 9.5, 6, "pot", None), ("b", 513, 530, 9.5, 9.5, 6, "pot", None), ("b", 770, 540, 9.5, 9.5, 6, "pot", None)]
    + cans(((852, 380), (1087, 515)), 4.8, "adjust")
    + cans(((1197, 405), (1208, 522), (1124, 613), (1028, 397), (910, 415), (625, 622)))
    + cans(((408, 408), (434, 408), (442, 468), (583, 483), (606, 480), (629, 478), (652, 470), (680, 468), (720, 390), (754, 390), (776, 390),
            (767, 468), (790, 468), (883, 410), (885, 440), (990, 378), (990, 405), (1070, 467), (1105, 467), (1112, 402), (948, 512), (960, 532),
            (875, 545), (902, 542), (927, 540), (905, 565), (925, 563), (970, 567), (690, 583), (720, 583), (765, 585), (537, 555), (566, 618),
            (980, 618), (1002, 618), (1100, 615), (1128, 588), (1115, 568), (1065, 572), (1375, 672), (1377, 690), (1422, 665), (1422, 690),
            (1402, 808)), 2.4, "small")
)  # fmt: skip
_a320 += scatter(3, 150, (380, 350, 1350, 640), room(_a320), 0.358) + scatter(
    4, 22, (1348, 660, 1455, 890), room(_a320), 0.358
)

_c13 = (372, 477, 573, 673, 765, 865, 967, 1067, 1167, 1267, 1367)
_m7013 = grid(
    _c13,
    (390, 433, 477, 520, 565, 608, 653, 697, 740, 798, 842),
    {
        (573, 477),
        (573, 520),
        (1167, 477),
        (1167, 520),
        (573, 608),
        (865, 608),
        (477, 390),
        (1367, 390),
        (1167, 653),
        (1067, 697),
    },
)
_m7013 += dips(((573, 500), (1162, 500)), 24) + dips(((1175, 653), (1077, 697)), 8)
_m7013 += [
    ("b", 1335, 385, 13, 9, 7, "switch", None),
    ("b", 1378, 385, 13, 9, 7, "switch", None),
    ("b", 640, 410, 9.5, 6, 6, "pot", None),
]
_m7013 += [("r", x, 885, 9.5, False, "tantal") for x in (420, 610, 800, 990, 1180, 1370)]
_m7013 += [("r", 573 + d, 608, 6.4, True, "res") for d in (-24, -12, 0, 12, 24)] + [
    ("r", 865 + d, 608, 6.4, True, "res") for d in (-24, -12, 0, 12, 24)
]

_c14 = [round(505 + 57.2 * i) for i in range(19)]
_m7014 = grid(_c14, (381, 484, 585, 680, 775), {(505, 381), (505, 484), (505, 775)}, up=True)
_m7014 += (
    dips(((505, 533),), 8, True)
    + cans(((476, 433), (533, 433), (488, 737)), 4.6)
    + [("b", 491, 842, 13, 13, 6, "crystal", None)]
)
_m7014 += [("r", x, 845, 6.4, True, "res" if (x // 15) % 5 else "tantal") for x in range(560, 1550, 17)]

_c60 = (387, 429, 473, 520, 571, 617, 667, 726, 783, 846, 892, 998, 1061, 1113, 1169, 1221, 1264, 1313, 1366)
_r60 = (473, 534, 608, 700, 790, 880)
_skip = (
    {(x, 473) for x in (429, 473, 998, 1061, 1113, 1313, 1366)}
    | {(x, y) for x in (1169,) for y in _r60}
    | {(x, y) for x in (387, 429, 473) for y in (790, 880)}
)
_skip |= {(1113, 534), (1113, 608), (473, 534), (1061, 534), (1061, 608), (1313, 473), (1366, 473), (1264, 473)}
_m7260 = grid(_c60, _r60, _skip, 16, True) + [("d", 1340, 462, 24, False), ("d", 1105, 585, 40, True)]
_m7260 += [("d", 1172, y, 24, True) for y in (604, 695, 784, 872)] + [("h", 1050, 445, 66, 14.6)]
_m7260 += cans(((432, 458),), 5) + [("b", 460, 475, 9, 9, 6, "pot", None), ("b", 477, 540, 13, 13, 9, "switch", None)]
_m7260 += scatter(9, 30, (380, 810, 500, 905), [], 0.384)

_c61 = (325, 425, 520, 610, 715, 820, 913, 1005, 1093, 1178, 1258, 1328)
_r61 = (353, 400, 448, 496, 550, 598, 647, 694, 742, 790)
_skip = {(913, 353), (913, 400), (1178, 353), (325, 598), (325, 647), (325, 694), (520, 598), (520, 647), (1328, 353)}
_m7261 = grid(_c61, _r61, _skip, 14) + dips(((345, 640), (521, 623)), 24)
_m7261 += scatter(5, 16, (885, 340, 950, 415), [], 0.3683) + scatter(6, 10, (1140, 340, 1205, 372), [], 0.3683)
_m7261 += [("r", x, 824, 9.5, False, "tantal") for x in (380, 560, 740, 920, 1100, 1280)]

_cs = (
    505,
    551,
    597,
    642,
    717,
    798,
    845,
    895,
    945,
    997,
    1043,
    1122,
    1170,
    1219,
    1271,
    1318,
    1365,
    1417,
    1469,
    1514,
    1560,
)
_g231 = grid(_cs, (500,), pins=16, up=True) + [("b", x, 567, 11, 13, 6, "former", None) for x in _cs if x != 717]
_g231 += dips(((717, 570), (717, 628), (697, 725), (749, 725), (697, 795), (749, 795), (527, 765), (618, 765), (822, 765), (921, 765), (1020, 765),
               (1145, 765), (1246, 765), (1343, 765), (1443, 765), (1542, 765)))  # fmt: skip
_g231 += dips([(x, 855) for x in (487, 529, 577, 622, 657, 697, 753, 805, 852, 899)], 14, True)
_g231 += cans(
    (
        (1040, 868),
        (1145, 867),
        (1190, 878),
        (1264, 838),
        (1325, 838),
        (1355, 840),
        (1385, 838),
        (1427, 838),
        (1455, 828),
        (1497, 825),
        (1552, 825),
        (1320, 868),
        (1320, 892),
    )
)
_g231 += scatter(7, 60, (470, 620, 1590, 730), room(_g231), 0.343)

_g110 = grid((1038, 1120, 1203, 1300), (490, 540, 590, 640, 687, 738, 780)) + grid(
    (1234, 1306), (292, 328, 366, 402, 440)
)
_g110 += grid((308, 382, 452, 528, 630, 705, 776, 854, 921), (353, 395))
_g110 += [("b", x, 470, 16, 16, 7, "former", None) for x in (363, 507, 684, 841)] + [
    ("b", x, 606, 16, 13, 7, "former", None) for x in (378, 522, 699, 854)
]
_g110 += [("b", x, 658, 14, 11, 6, "former", None) for x in (304, 370, 448, 514, 626, 692, 773, 840)]
_g110 += cans([(285 + i * 38, 508 if i % 2 else 516) for i in range(16)]) + cans(((268, 292), (268, 323)))
_g110 += [("b", 1083, 370, 65, 23, 9, "delay", None), ("b", 1128, 437, 24, 10, 6, "delay", None)]
_g110 += [("r", x, y, 6.4, True, "diode") for x in range(300, 960, 18) for y in (700, 745)]

_h213 = dips(((836, 365), (887, 382), (1048, 385), (1110, 370), (595, 445)))
_h213 += dips(
    (
        (608, 522),
        (608, 632),
        (606, 688),
        (606, 742),
        (606, 798),
        (1340, 457),
        (1327, 530),
        (1326, 640),
        (1326, 695),
        (1325, 750),
        (1325, 805),
    )
)
_h213 += [("b", 967.5, 625, 188, 129, 12, "cover", "corecover")]

_m7800 = grid(
    (960, 1037, 1118, 1200), (280, 335, 395, 468, 527, 595, 670, 742, 800, 865, 925, 987), {(960, 670)}, up=False
)
_m7800 = [("d", q[1], q[2], q[3], True) for q in _m7800] + dips(
    ((860, 742), (860, 800), (755, 800), (755, 865), (860, 865), (755, 925), (860, 925), (755, 987), (860, 987)),
    14,
    True,
)
_m7800 += [
    ("d", 727, 423, 40, False),
    ("h", 792, 290, 14.6, 56),
    ("b", 740, 680, 13, 13, 7, "crystal", None),
    ("b", 770, 605, 13, 13, 9, "switch", None),
    ("b", 825, 605, 13, 13, 9, "switch", None),
]
_m7800 += cans(((800, 470), (800, 512)), 4)

_m930 = [("r", x, y, 6.4, True, "res") for x in range(12, 125, 7) for y in (50, 90)]

# name: (slot, contact rows, width, picture box x0 y0 x1 y1, turn of the drawing, parts)
BOARDS = {
    "a320": (1, "hex", HEX, (360, 335, 1473, 955), 0, _a320),
    "m7013": (2, "hex", HEX, (312, 335, 1432, 955), 0, _m7013),
    "m7014": (3, "hex", HEX, (462, 287, 1582, 925), 0, _m7014),
    "m7800": (4, "quad", QUAD, (670, 240, 1290, 1030), 90, _m7800),
    "h213": (5, "quad", QUAD, (568, 313, 1370, 975), 0, _h213),
    "m930": (5, "dual", 132.0, (0, 0, 132, 214), 0, _m930),
    "g231": (6, "hex", HEX, (451, 328, 1612, 953), 180, _g231),
    "g110": (7, "hex", HEX, (238, 240, 1382, 866), 0, _g110),
    "m7261": (8, "hex", HEX, (285, 308, 1367, 890), 0, _m7261),
    "m7260": (9, "hex", HEX, (360, 417, 1397, 973), 0, _m7260),
}  # fmt: skip
SHIFT = {"hex": 0.0, "quad": (QUAD - HEX) / 2, "dual": (HEX - 132.0) / 2}  # rows C to F are the front four


def uv(name, x, y):
    """Drawing pixels -> mm from the middle of the board."""
    _, _, w, (x0, y0, x1, y1), turn, _ = BOARDS[name]
    s, t = (x - x0) / (x1 - x0) - 0.5, 0.5 - (y - y0) / (y1 - y0)
    if turn == 90:  # drawn with the handles to the left and row C on top
        return t * w, -s * DEEP
    if turn == 180:
        s, t = -s, -t
    return s * w, t * DEEP


# --- power supply H740 -------------------------------------------------------------------------------------------
SX0, SX1, SY0, SY1 = 58.0, 187.0, 23.0, 400.0  # drawn 9 percent shorter than its 416, like the closed cabinet
REG_Y = (74.0, 314.0)  # regulator board 5409728: 265 long in reality
REG_Z = 84.0
FAN_Y = (24.0, 64.0)

# --- VR14 -----------------------------------------------------------------------------------------------------------
WALL_X = 11.5  # centre wall between the two halves of the chassis
DECK_Y = 303.0  # front edge of the centre wall
SINK = (-203.0, -134.0, 367.0, 494.0, 228.5, 329.0)  # deflection amplifiers
CARDS = (("a225x", -176.6), ("a225y", -164.5), ("w684", -147.4), ("g840", -131.7))
REGSINK = (77.0, 169.0, 311.0, 376.0, 240.0, 330.0)
HV = (83.0, 178.0, 156.0, 293.0)
