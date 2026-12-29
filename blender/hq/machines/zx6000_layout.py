"""Places on the system board of the HP Workstation zx6000 (A7231-66510): plain data in millimetres. The board stands in the tower with
its parts towards the left side; seen from there, a runs to the front (a = -y of the tower) and b up (b = z).

Read off Thomas Schanz's straight-on photograph of the board (Commons, SystemBoard 36, 1920 pixels wide). Scale and place come from the
rear sockets, whose heights in the rear wall are known. Sources: zx6000.sources.md, "Inside".
"""

import random

PX = 4.27  # pixels of the photograph to a millimetre
FACE = 38.0  # x of the board's component side; its height over it runs to -x


def at(px, py):
    """(a, b) of a pixel. The photograph shows the board upside down."""
    return (1885 - px) / PX - 327.0, 133.85 + py / PX


def spots(*pts):
    return [at(*p) for p in pts]


def box(px, py, w, h, *rest):
    """Middle and size in pixels to millimetres."""
    return (*at(px, py), w / PX, h / PX, *rest)


OUTLINE = spots((83, 1365), (83, 655), (90, 650), (90, 95), (248, 95), (248, 128), (288, 128), (288, 95), (805, 95), (805, 205), (938, 205), (948, 165), (1600, 165), (1660, 232), (1740, 232), (1816, 232),
                (1816, 830), (1858, 830), (1858, 1365), (1768, 1365), (1768, 1328), (1478, 1328), (1478, 1365))  # fmt: skip
BOX = (-321.0, 155.6, 95.5, 454.0)

SLOTS = [
    (x, y)
    for x, ys in ((475, (262, 304, 346)), (1262, (260, 302, 344)), (420, (418, 460, 502)), (1330, (416, 458, 500)))
    for y in ys
]
SLOTS = [at(*p) for p in SLOTS]
FITTED = [q for i, q in enumerate(SLOTS) if i % 3 != 1]  # eight modules; the middle slot of each group is empty

CPUS = [at(895, 1190), at(895, 875)]  # axles of the two fans, the upper processor first
COOLER = box(867, 578, 206, 276)  # plate over the chipset's sink
PINFIN = box(1628, 1067, 158, 158)
RISER = box(575, 118, 416, 66)

VRMS = [
    box(468, 795, 316, 6),
    box(442, 880, 386, 6),
    box(388, 1040, 500, 6),
    box(442, 1210, 388, 6),
    box(468, 1300, 336, 6),
]

# x, y, wide, deep, thick, picture
CHIPS = [
    box(1685, 325, 95, 95, 2.6, "agilent"),
    box(1515, 840, 80, 85, 2.6, "agilent"),
    box(1708, 490, 60, 60, 2.6, "nec"),
    box(1715, 620, 66, 64, 2.2, "bga"),
    box(1680, 818, 78, 78, 2.2, "broadcom"),
    box(1808, 862, 50, 78, 5.0, "pulse"),
    box(182, 772, 86, 62, 3.0, "qfp"),
    box(177, 895, 76, 50, 2.0, "tsop"),
    box(177, 970, 76, 50, 2.0, "tsop"),
    box(165, 1132, 88, 58, 3.0, "qfp"),
    box(480, 198, 50, 32, 2.2, "tsop"),
    box(1582, 205, 44, 44, 2.0, "turned"),
    box(1772, 1078, 32, 40, 2.0, "tsop"),
    box(1772, 1270, 28, 40, 2.0, "tsop"),
    box(342, 758, 38, 30, 2.0, "tsop"),
    box(290, 758, 26, 34, 2.0, "tsop"),
    box(608, 600, 26, 36, 2.0, "tsop"),
    box(1048, 688, 26, 34, 2.0, "tsop"),
    box(432, 1258, 52, 34, 2.0, "tsop"),
    box(296, 1155, 34, 38, 2.0, "tsop"),
    box(278, 152, 22, 34, 2.0, "tsop"),
    box(320, 146, 16, 34, 2.0, "tsop"),
    box(1770, 505, 18, 46, 2.0, "tsop"),
    box(1510, 1032, 22, 34, 2.4, "blank"),
    box(240, 718, 28, 18, 2.4, "tan"),
    box(115, 886, 18, 26, 2.4, "tan"),
]
CANS = [(*at(x, y), d / PX, h) for x, y, d, h in (
    (288, 196, 42, 11), (288, 836, 44, 12), (275, 938, 46, 12), (275, 994, 46, 12), (288, 1106, 46, 12), (336, 1104, 44, 12), (390, 1080, 46, 12), (470, 1094, 44, 12), (366, 1258, 46, 12),
    (1652, 934, 44, 8), (1718, 924, 44, 8), (1762, 392, 36, 9), (1766, 470, 36, 9))]  # fmt: skip
COILS = spots((185, 130), (157, 192), (285, 632), (478, 620), (566, 973))
TOROIDS = [
    (*at(x, y), r)
    for x, y, r in (
        (475, 1180, 5.4),
        (565, 1180, 5.4),
        (500, 1268, 5.4),
        (570, 1268, 5.4),
        (480, 862, 3.8),
        (565, 862, 3.8),
        (440, 1016, 3.8),
        (555, 1016, 3.8),
    )
]
BATTERY = at(180, 1278)
SINK = box(338, 960, 54, 76)

# sockets: middle and size, height, colour, contacts along and across
HEADERS = [
    box(379, 697, 204, 42, 12.0, "cream", 12, 2),
    box(100, 150, 30, 72, 12.0, "black", 2, 4),
    box(98, 245, 28, 76, 12.0, "black", 2, 4),
    box(206, 196, 28, 78, 12.0, "black", 2, 5),
    box(226, 602, 34, 40, 12.0, "black", 2, 2),
    box(110, 326, 36, 24, 8.0, "black", 4, 2),
    box(620, 703, 204, 34, 5.5, "nylon", 25, 2),
    box(1316, 698, 256, 32, 8.0, "brown", 34, 2),
    box(1615, 698, 134, 24, 5.0, "nylon", 25, 2),
    box(530, 742, 96, 22, 7.0, "black", 8, 1),
    box(1640, 1208, 210, 26, 9.0, "black", 34, 2),
    box(1640, 1278, 210, 26, 9.0, "black", 34, 2),
    box(282, 1255, 26, 58, 7.0, "black", 2, 5),
    box(1650, 892, 50, 18, 6.0, "black", 4, 1),
    box(1808, 916, 56, 22, 7.0, "black", 5, 1),
]
POSTS = spots((1542, 768), (1541, 1146))
GREENS = [box(225, 610, 60, 110), box(420, 1160, 112, 74), box(1140, 690, 72, 28)]  # bare light green fields
GOLDS = [box(1530, 850, 140, 160), box(1735, 950, 96, 90)]
LABELS = [box(1296, 196, 76, 34), box(1398, 192, 96, 26), box(1522, 612, 180, 34)]
HOLES = spots((875, 412), (92, 1180))
WORDS = [
    (*at(108, 112), "HDD", 2.6),
    (*at(236, 170), "FANS 2-3", 2.4),
    (*at(104, 302), "PANEL", 2.6),
    (*at(122, 250), "PWR", 2.2),
    (*at(500, 766), "FANS", 2.6),
    (*at(430, 594), "MEMORY CELL", 2.6),
    (*at(1382, 590), "MEMORY CELL", 2.6),
    (*at(1310, 670), "IDE", 2.8),
    (*at(1610, 670), "ECI", 2.8),
    (*at(1590, 645), "BMC", 2.4),
    (*at(1620, 1184), "SCSI CHANNEL A", 2.8),
    (*at(1620, 1254), "SCSI CHANNEL B", 2.8),
    (*at(870, 215), "Fab Made in Germany", 2.0),
    (*at(870, 230), "A7231-66510", 2.0),
    (*at(1790, 352), "SERIAL J15", 1.8),
    (*at(1796, 1312), "STBY PWR", 2.0),
]
for _i, (_x, _y) in enumerate(
    (
        (160, 238),
        (160, 275),
        (160, 358),
        (112, 436),
        (112, 478),
        (112, 517),
        (930, 240),
        (930, 318),
        (930, 350),
        (1650, 460),
        (1650, 480),
        (1650, 516),
    )
):
    WORDS.append(
        (*at(_x, _y), "DIMM " + ("0B", "4B", "2B", "0A", "4A", "2A", "1B", "5B", "3B", "1A", "5A", "3A")[_i], 1.6)
    )
WORDS = tuple(WORDS)


def taken():
    out = []

    def add(x, y, w, h, g=1.0):
        out.append((x - w / 2 - g, y - h / 2 - g, x + w / 2 + g, y + h / 2 + g))

    for x, y in SLOTS:
        add(x, y, 142, 8)
    for q in (*CHIPS, *HEADERS, *VRMS, *GREENS, *GOLDS, *LABELS, SINK, PINFIN, COOLER, RISER):
        add(*q[:4])
    for x, y, d, _ in CANS:
        add(x, y, d + 1, d + 1)
    for x, y in (*COILS, *HOLES, *POSTS):
        add(x, y, 11, 11)
    for x, y, r in TOROIDS:
        add(x, y, 2 * r, 2 * r)
    add(*BATTERY, 26, 26)
    x0, y0 = at(1480, 1365)
    x1, y1 = at(640, 742)
    out.append((x0, y1, x1, y0))
    for x, y, t, mm in WORDS:
        add(x, y, len(t) * mm * 0.7, mm + 1)
    x0, _ = at(1870, 0)
    x1, _ = at(1745, 0)
    out.append((x0, 150, x1, 460))
    return out


def inside(x, y, pts=OUTLINE):
    hit = False
    for (a, b), (c, d) in zip(pts, [*pts[1:], pts[0]], strict=True):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            hit = not hit
    return hit


KINDS = (
    (1.7, 0.9, "tan"),
    (1.7, 0.9, "chip"),
    (2.2, 1.3, "tan"),
    (1.7, 0.9, "tan"),
    (3.4, 1.8, "tan"),
    (2.6, 2.4, "chip"),
)
FIELDS = (
    (-240, 160, 90, 194, 0.5),
    (-60, 160, 94, 200, 0.5),
    (-300, 256, 94, 306, 1.0),
    (-314, 306, -230, 440, 0.8),
    (-34, 306, 92, 444, 1.0),
)


def small(fields=FIELDS, pts=OUTLINE, busy=None, seed="mckinley", per=5.0):
    """Chip capacitors and resistors in short rows: (x, y, wide, deep, colour). How thickly follows the photo, single places are drawn
    by lot, always the same way."""
    rng, busy, out = random.Random(seed), list(taken() if busy is None else busy), []
    for x0, y0, x1, y1, thick in fields:
        for _ in range(int((x1 - x0) * (y1 - y0) * thick / per / 3)):
            a, b, c = KINDS[min(5, int(rng.triangular(0, 6, 0.6)))]
            if rng.random() < 0.5:
                a, b = b, a
            x, y, along = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.random() < 0.5
            for i in range(rng.choice((1, 2, 3, 4, 6))):
                p = (x + i * (a + 0.8), y) if along else (x, y + i * (b + 0.8))
                q = (p[0] - a / 2 - 0.3, p[1] - b / 2 - 0.3, p[0] + a / 2 + 0.3, p[1] + b / 2 + 0.3)
                if not all(inside(u, v, pts) for u in (q[0] - 1, q[2] + 1) for v in (q[1] - 1, q[3] + 1)):
                    break
                if any(q[0] < t[2] and q[2] > t[0] and q[1] < t[3] and q[3] > t[1] for t in busy):
                    break
                busy.append(q)
                out.append((*p, a, b, c))
    return out


# --- the riser of the card cage: a to the front, b away from the board (the tower's -x), its parts face down ------------------

RISER_Z = 153.0
RISER_BOX = (-300.0, -40.0, 38.0, 40.0)
PCI = [
    (-225.0, b) for b in (-30.6, -8.8, 9.0)
]  # middles of the three PCI slots, by the closed rear; the graphics slot is nearest the cover
AGP = (-206.0, 28.5)
# power pod of a processor: rows of power transistors, a and b from its middle
FETS = [(s * 21 + q * 6.4, t) for s in (-1, 1) for q in (-1, 1) for t in (-23, -13, 2, 13, 25)]

STATUS = (283.0, 170.0, 316.0, 316.0)  # the board of the lamps: a0, b0, a1, b1
SCSI_Y = -140.0  # plane of the disk backplane
