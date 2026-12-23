"""Where everything sits on the system board of the HP Compaq dc5800 (spare 461536-001, "Cheetah REV.A"), read off one photo
from straight above. The photo was squared up by the board's corners to 266.7 x 246.4 mm (10.5 x 9.7 in); the four holes of the
processor cooler then come out 72.2 x 72.3 mm apart where Intel's drawing has 72. Places are given as the photo was read:
(quarter, x, y) at 12 pixels a mm, quarters 0 1 / 2 3. `at` takes out how much a part's top leans away from the lens.

Board frame: X mm from the front edge towards the rear panel, Y mm up from the lower edge, as the board stands in the tower
seen from its open side. The photo has the board turned by 180 degrees. Sources: dc5800.sources.md, "Inside".
"""

import random

W, H = 266.7, 246.4
LENS = (747, 737, 290.0)  # foot of the lens in the squared photo (6 pixels a mm) and its distance, mm
# outline, counter-clockwise: the upper rear is cut away, the diskette connector stands on the tongue
OUTLINE = ((0, 0), (W, 0), (W, 209.8), (222.6, 209.8), (222.6, 215.6), (75.6, 215.6), (75.6, H), (0, H))


def raw(n, x, y):
    return x / 2 + (800 if n & 1 else 0), y / 2 + (739 if n > 1 else 0)


def at(n, x, y, h=0.0):
    """(quarter, x, y) of a point h mm above the board -> X, Y."""
    px, py = raw(n, x, y)
    s = 1 - h / LENS[2]
    return W - (LENS[0] + (px - LENS[0]) * s) / 6, (LENS[1] + (py - LENS[1]) * s) / 6


# electrolytic capacitors: quarter, x, y of the top, diameter, height, sleeve
CANS = [
    *((0, x, y, 6.3, 8.0, "plum") for x, y in ((490, 140), (675, 160), (1455, 370), (655, 680), (165, 848), (250, 843), (165, 932), (248, 945), (1145, 1032))),
    *((0, x, y, 8.0, 10.0, "plum") for x, y in ((400, 150), (1080, 705), (1200, 870), (1055, 1030), (1240, 1030))),
    (0, 1130, 470, 8.0, 7.0, "polymer"),
    *((1, x, y, 6.3, 8.0, "plum") for x, y in ((15, 665), (85, 700), (22, 750), (1440, 50))),
    (1, 345, 730, 8.0, 10.0, "plum"),
    *((1, x, y, 10.0, 20.0, "ink") for x, y in ((860, 130), (1008, 130), (1140, 145), (1285, 140))),
    *((1, x, y, 8.0, 11.5, "yellow") for x, y in ((890, 600), (1000, 595), (1110, 600), (1220, 603), (1395, 1040), (1393, 1155), (1393, 1270))),
    *((2, x, y, 6.3, 8.0, "plum") for x, y in ((345, 198), (680, 250), (505, 890), (585, 905), (505, 972), (575, 970), (1580, 628), (1170, 950))),
    *((2, x, y, 8.0, 10.0, "plum") for x, y in ((770, 260), (1215, 210), (1215, 315), (1245, 630))),
    *((2, x, y, 10.0, 20.0, "ink") for x, y in ((1265, 1030), (1395, 1015))),
    *((3, x, y, 6.3, 9.0, "plum") for x, y in ((102, 635), (875, 645), (1000, 640), (300, 985), (965, 950))),
    *((3, x, y, 8.0, 10.0, "plum") for x, y in ((290, 325), (25, 960), (115, 955), (215, 965))),
    (3, 1445, 235, 10.0, 12.0, "ink"),
]  # fmt: skip
# ring coils: quarter, x, y, length along the ring's long side, across, turned, core colour
RINGS = ((0, 1055, 605, 13.5, 6.5, 0, "violet"), (0, 1265, 690, 16, 10, 0, "mint"), (2, 1045, 285, 16.5, 10, 0, "mint"),
         (2, 1530, 940, 13, 5.5, 1, "violet"), (3, 1530, 385, 12, 11, 0, "mint"))  # fmt: skip
# square coils of the processor's supply
CUBES = ((1, 828, 470, 0), (1, 1135, 470, 0), (1, 1400, 880, 0), (1, 1505, 1215, 0))
# chips: quarter, x, y, size along X, size along Y, height, sides with pins (x: the two ends in X, y, both), print
CHIPS = (
    (0, 235, 715, 5.6, 10.3, 2.3, "x", ""), (0, 243, 455, 10, 10, 0.9, "", "lan"), (0, 1548, 505, 5, 4, 1.5, "y", ""),
    (1, 470, 240, 8.2, 18.2, 1.1, "x", "clock"), (1, 670, 450, 5, 4, 1.5, "y", ""), (1, 955, 440, 5, 4, 1.5, "y", ""), (1, 1360, 750, 5, 4, 1.5, "y", ""),
    (1, 1338, 415, 7.4, 7.6, 0.9, "", ""), (2, 475, 270, 4.4, 9.2, 1.1, "x", ""), (2, 995, 150, 5, 4, 1.5, "y", ""), (2, 995, 535, 5, 4, 1.5, "y", ""),
    (2, 920, 860, 20, 14, 2.7, "both", "smsc"), (3, 475, 930, 4, 5, 1.5, "x", ""), (3, 1215, 1365, 5, 5, 0.9, "", ""), (1, 170, 570, 6, 5, 1.6, "", ""),
)  # fmt: skip
# power transistors: quarter, x, y, along X, along Y, side of the bright tab (0 none, 1 -X, 2 +X, 3 -Y, 4 +Y)
FETS = ((0, 235, 140, 5, 6, 2), (0, 180, 240, 6, 4, 0), (0, 1235, 545, 7, 6, 4), (0, 1440, 640, 6, 6, 0), (0, 1150, 1160, 6, 6, 1), (1, 170, 750, 6, 6, 3),
        (1, 890, 320, 8, 6.5, 0), (1, 1190, 310, 8, 6.5, 0), (1, 775, 340, 6, 8, 0), (1, 1070, 340, 6, 8, 0), (2, 590, 240, 5, 6, 2), (2, 895, 285, 6, 5.5, 4),
        (2, 1120, 385, 7, 6, 0), (2, 1155, 640, 6, 6, 4), (3, 1525, 140, 5, 7, 0), (1, 1525, 910, 5, 6, 0), (1, 1510, 1440, 7, 5.5, 0))  # fmt: skip
# bare copper fields, three by three: quarter, x, y, size
COPPER = ((0, 1325, 540, 6.0), (0, 1525, 635, 6.0), (0, 1492, 810, 3.6))
SCREWS = (
    (1, 258, 85),
    (0, 1548, 312),
    (0, 1065, 850),
    (0, 90, 800),
    (2, 707, 1003),
    (3, 1278, 1175),
    (1, 1522, 322),
    (0, 90, 314),
)
COOLER = ((1, 508, 627), (1, 1376, 630), (3, 512, 18), (3, 1376, 18))
CPU = at(1, 942, 1062)
BRIDGE, ICH, BATTERY = (133.5, 103.0), at(0, 725, 1185, 1.5), at(1, 180, 330, 6)
# expansion slots: X of the middle, Y of the card, length, kind
SLOTS = ((at(0, 1070, 0, 11)[0], 7.2, 90.0, "x16"), (at(0, 917, 255, 11)[0], at(0, 917, 255, 11)[1], 86.0, "pci"),
         (at(0, 625, 530, 11)[0], 47.2, 26.0, "x1"), (at(0, 625, 787, 11)[0], 67.5, 26.0, "x1"))  # fmt: skip
# memory sockets, lowest first (DIMM1..DIMM4): Y of the module; all share one X
DIMMS = tuple(at(3, 497, y, 9)[1] for y in (418, 517, 718, 817))
DIMM_X = at(3, 497, 500, 9)[0]
SATA = ((2, 580, 40, "sky"), (2, 810, 40, "ivory"), (2, 575, 160, "amber"), (2, 810, 160, "royal"))
ATX, ATX12 = at(2, 645, 430, 11), at(3, 1590, 640, 11)
FLOPPY, BUTTON = at(3, 840, 1175, 8), at(2, 965, 60, 3)
# pin headers: quarter, x, y, pins along X, along Y, housing colour or "" (bare), height of the housing
HEADERS = ((2, 315, 700, 2, 13, "", 0), (2, 505, 670, 2, 8, "ink", 9), (2, 640, 675, 2, 5, "ink", 9), (3, 1245, 953, 5, 2, "sun", 8.5), (3, 1085, 950, 5, 2, "", 0),
           (3, 1520, 890, 4, 2, "navy", 8), (3, 1500, 965, 4, 1, "ivory", 6), (3, 1565, 790, 2, 5, "", 0), (2, 275, 295, 1, 4, "maroon", 6), (1, 1520, 200, 4, 1, "maroon", 7))  # fmt: skip
CRYSTALS = ((0, 78, 505, 4.4, 11.0), (1, 470, 78, 11.0, 4.4))
# half white, half green rings where a capacitor was left out
EMPTY = (
    (0, 875, 430),
    (0, 1257, 450),
    (0, 130, 125),
    (0, 1050, 1290),
    (1, 120, 185),
    (1, 458, 490),
    (1, 745, 625),
    (1, 1420, 1345),
    (1, 1255, 540),
)
# print that can be read: quarter, x, y, text, height, turned (0 or 90 as the photo lies)
WORDS = ((0, 1240, 822, "CLIP3", 2.0, 0), (0, 450, 1350, "CLIP5", 2.0, 0), (0, 920, 1390, "U4", 2.0, 0), (1, 375, 850, "CLIP2", 2.2, 90), (1, 490, 1366, "XU1", 2.2, 0),
         (1, 1368, 268, "CPUFAN CHFAN", 2.0, 0), (1, 52, 210, "BATTERY", 2.0, 90), (3, 325, 182, "CLIP1", 2.2, 0), (3, 596, 226, "U13", 1.8, 0), (3, 1195, 320, "DIMM1", 2.0, 0),
         (3, 1195, 346, "DIMM2", 2.0, 0), (3, 1112, 612, "DIMM3", 2.0, 0), (3, 1112, 640, "DIMM4", 2.0, 0), (3, 125, 1038, "Cheetah REV.A", 2.2, 0), (3, 1090, 903, "P150", 2.0, 0),
         (3, 1240, 903, "FRONT_USB", 1.5, 0), (3, 1194, 1067, "P24", 2.2, 0), (3, 1383, 1382, "HP Engineering", 1.9, 0), (3, 925, 1385, "P10", 2.2, 90), (2, 1268, 105, "CLIP4", 2.2, 90),
         (0, 690, 430, "PRODUCT OF CHINA", 1.7, 0), (0, 455, 530, "J32", 2.0, 0), (0, 455, 770, "J31", 2.0, 0), (2, 1338, 318, "XMM1", 1.5, 0),
         (2, 1338, 340, "XMM2", 1.5, 0), (3, 1236, 1408, "U14", 1.5, 0), (0, 105, 1450, "USB", 1.8, 0))  # fmt: skip


def boxes():
    """Areas (X0, Y0, X1, Y1) that larger parts cover: no small parts are scattered there."""
    out = []

    def add(p, w, h):
        out.append((p[0] - w / 2, p[1] - h / 2, p[0] + w / 2, p[1] + h / 2))

    for n, x, y, d, h, _ in CANS:
        add(at(n, x, y, h), d + 1, d + 1)
    for n, x, y, a, b, t, _ in RINGS:
        add(at(n, x, y, 8), *((b, a) if t else (a, b)))
    for n, x, y, _ in CUBES:
        add(at(n, x, y, 9), 12, 12)
    for n, x, y, a, b, h, _, _ in CHIPS:
        add(at(n, x, y, h), a + 3, b + 3)
    for n, x, y, a, b, _ in FETS:
        add(at(n, x, y, 2), a + 2, b + 2)
    for n, x, y, d in COPPER:
        add(at(n, x, y), d + 0.6, d + 0.6)
    for p in SCREWS:
        add(at(*p), 11, 11)
    for p in COOLER:
        add(at(*p), 17, 17)
    add(CPU, 53, 62)
    add(BRIDGE, 41, 50)
    add(ICH, 34, 34)
    add(BATTERY, 22, 24)
    for x, y, w, _ in SLOTS:
        add((x, y), w + 2, 9.6)
    for y in DIMMS:
        add((DIMM_X, y), 162, 8.6)
    for n, x, y, _ in SATA:
        add(at(n, x, y, 8), 19.5, 7.5)
    add(ATX, 56, 12)
    add(ATX12, 12, 12)
    add(FLOPPY, 9.6, 52)
    add(BUTTON, 7, 7)
    for n, x, y, a, b, _, h in HEADERS:
        add(at(n, x, y, h), a * 2.54 + 2, b * 2.54 + 2)
    for n, x, y, a, b in CRYSTALS:
        add(at(n, x, y, 3), a + 1, b + 1)
    out += [
        (74, 213.5, 224, H),
        (221, 207.8, W, H),
        (251, 80, W, 210),
        (-1, 60, 4.5, H),
        (0, -1, W, 6.5),
        (76, 209, 222, 216),
        (24, 209, 76, 247),
        (0, 238, 76, 247),
        (4, 213, 19, 247),
        (238, 200, W, 210),
    ]
    return out


LABEL = (at(3, 895, 285), 36.0, 7.6)  # paper label: middle, size
# how thickly the small parts lie: quarter, x0, y0, x1, y1, share of the full density. The bus fields round the processor and
# the memory carry tracks and hardly any parts.
THICK = ((0, 0, 0, 480, 1478, 1.0), (0, 480, 460, 1600, 860, 0.75), (0, 900, 860, 1320, 1478, 0.85), (0, 480, 860, 900, 1478, 0.35), (1, 0, 380, 420, 600, 0.9), (1, 400, 0, 1600, 520, 0.8),
         (1, 1430, 520, 1600, 1478, 0.9), (1, 0, 600, 420, 1478, 0.3), (2, 0, 0, 1200, 1100, 1.0), (2, 1150, 180, 1600, 320, 0.7), (2, 1180, 580, 1600, 1100, 0.8), (3, 0, 580, 1600, 660, 0.7), (3, 0, 870, 760, 1050, 0.6),
         (3, 860, 860, 1600, 1478, 0.8), (3, 0, 180, 1600, 350, 0.12))  # fmt: skip


def small():
    """Chip capacitors, resistors and little transistors, in rows as on the photo: (X, Y, along X, along Y, height, colour).
    The photo shows about where and how thickly they lie; the single places are drawn by lot, always the same way."""
    rng, taken, out = random.Random("cheetah"), boxes(), []
    x, y = LABEL[0]
    taken.append((x - 19, y - 5, x + 19, y + 5))
    for n, x, y, t, h, turned in WORDS:  # nor on the print
        (x, y), a, b = at(n, x, y), len(t) * h * 0.36, h * 0.6
        a, b = (b, a) if turned else (a, b)
        taken.append((x - a, y - b, x + a, y + b))
    kinds = (
        (1.6, 0.8, 0.8, "tan"),
        (1.6, 0.8, 0.45, "ink"),
        (1.6, 0.8, 0.8, "tan"),
        (2.0, 1.25, 1.0, "tan"),
        (2.9, 1.5, 1.0, "ink"),
        (3.2, 1.6, 0.55, "ink"),
    )

    def free(b):
        return (
            1.5 < b[0]
            and b[2] < W - 1.5
            and 1.5 < b[1]
            and b[3] < H - 1.5
            and not any(b[0] < q[2] and b[2] > q[0] and b[1] < q[3] and b[3] > q[1] for q in taken)
        )

    for n, x0, y0, x1, y1, thick in THICK:
        (bx, ay), (ax, by) = at(n, x0, y0), at(n, x1, y1)
        for _ in range(int((bx - ax) * (by - ay) * thick / 10)):
            a, b, h, c = kinds[min(5, int(rng.triangular(0, 6, 0.6)))]
            if rng.random() < 0.5:
                a, b = b, a
            x, y, along = rng.uniform(ax, bx), rng.uniform(ay, by), rng.random() < 0.5
            for i in range(rng.choice((1, 2, 3, 3, 4, 6))):
                p = (x + i * (a + 0.7), y) if along else (x, y + i * (b + 0.7))
                q = (p[0] - a / 2 - 0.25, p[1] - b / 2 - 0.25, p[0] + a / 2 + 0.25, p[1] + b / 2 + 0.25)
                if not free(q):
                    break
                taken.append(q)
                out.append((*p, a, b, h, c))
    return out
