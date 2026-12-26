"""What stands where inside the SPARCstation Voyager: plain data for its artwork and its Blender stage.

The places on the CPU board are pixels of a photo taken squarely from behind (1800 px wide), those on the video board pixels of a crop of
the photo from the front; `rear` and `front` turn them into millimetres. Everything else is in the machine's frame of voyager_layout.
Sources, scales and estimates: voyager.sources.md, "Inside".
"""

import random

# --- depths (y) of the layers, from the front to the rear
VIDEO_Y, WALL, CPU_Y = (
    12.5,
    (17.0, 18.0),
    25.0,
)  # component face of the video board; the sheet; component face of the CPU board
IO_Z, IR_Z = 9.6, 9.6  # upper faces of the two boards that lie flat

K, KV = 0.217, 0.1663  # mm to a pixel


def rear(px, py):
    """Photo from behind -> (a, h) on the CPU board: a runs to the right as seen from behind, so x = -a."""
    return 4.0 + (px - 900) * K, 96.0 + (675 - py) * K


def front(px, py):
    """Crop of the photo from the front -> (x, z) on the video board."""
    return (px - 979) * KV, 103.0 + (299 - py) * KV


def field(put, x0, y0, x1, y1):
    """Middle and size in mm of a pixel box."""
    (a, b), (c, d) = put(x0, y1), put(x1, y0)
    return (a + c) / 2, (b + d) / 2, c - a, d - b


# --- CPU board, in (a, h)
CPU = [(-163.5, 47.0), (-59.0, 47.0), (-59.0, 40.0), (112.0, 40.0), (112.0, 50.0), (152.0, 50.0), (152.0, 146.6), (62.0, 146.6), (62.0, 186.0), (36.5, 186.0), (36.5, 198.4), (-163.5, 198.4)]  # fmt: skip
CPU_BOX = (-163.5, 40.0, 152.0, 198.4)
EDGE = (12.0, 110.0, 31.0)  # tongue that stands in the I/O board's socket: from, to, its lower end; ESTIMATE

# picture, body in pixels, which sides have legs (q all, h upper and lower, v left and right), legs a side, height in mm
CHIPS = [
    ("doright", 584, 525, 706, 646, "q", 52, 3.4), ("pmc", 752, 512, 880, 640, "q", 22, 3.6), ("dbri", 930, 553, 1033, 656, "q", 40, 3.4), ("stp2001", 1238, 526, 1360, 648, "q", 40, 3.6),
    ("lsi", 672, 686, 766, 746, "q", 28, 3.0), ("stp2000", 655, 785, 779, 903, "q", 40, 3.6), ("adc", 794, 679, 844, 726, "q", 7, 3.4), ("level", 855, 774, 925, 843, "q", 11, 3.6), ("crystal", 1402, 558, 1476, 629, "q", 11, 3.6),
    ("fct", 638, 211, 670, 283, "v", 24, 2.2), ("fct", 639, 295, 671, 367, "v", 24, 2.2), ("osc", 696, 212, 733, 270, "v", 4, 3.2), ("dram", 634, 377, 667, 453, "v", 13, 2.8), ("dram", 682, 377, 715, 453, "v", 13, 2.8),
    ("fct240", 562, 758, 622, 793, "h", 10, 2.2), ("so8", 1030, 433, 1055, 456, "h", 4, 1.7), ("so8", 1063, 433, 1088, 456, "h", 4, 1.7), ("so8", 1008, 505, 1031, 527, "h", 4, 1.7), ("so14", 1053, 503, 1090, 524, "h", 7, 1.7), ("so8", 1108, 500, 1130, 524, "h", 4, 1.7),
    ("tiny", 1180, 554, 1200, 586, "v", 10, 1.5), ("tiny", 1180, 590, 1200, 620, "v", 10, 1.5), ("tiny", 1180, 624, 1200, 656, "v", 10, 1.5), ("reg", 1112, 554, 1139, 572, "v", 2, 2.3), ("reg", 1112, 575, 1139, 593, "v", 2, 2.3), ("vcr", 957, 442, 977, 480, "h", 1, 2.4),
    ("so14", 1473, 672, 1508, 693, "h", 7, 1.7), ("so14", 1434, 803, 1469, 825, "h", 7, 1.7), ("lm", 1413, 751, 1446, 794, "v", 9, 2.4), ("bel", 981, 882, 1031, 914, "h", 8, 2.4), ("so8", 1229, 834, 1247, 853, "h", 4, 1.7), ("reg", 902, 875, 926, 900, "v", 2, 2.4),
]  # fmt: skip
PGA = (742, 232, 944, 437, 838, 325, 87.0)  # processor: ceramic, middle and radius of its black lid
SOCKET = (1183, 672, 1268, 742)  # of the boot PROM, with a white label
CLOCK = (1286, 678, 1356, 868), (1293, 696, 1355, 858)  # carrier and timekeeper
MOLEX = (1057, 1165, 238, 355)
BLOCKS = [  # colour or picture of the top, body in pixels, height
    ("tmr", 978, 749, 1080, 812, 9.0), ("tmr", 1092, 749, 1194, 812, 9.0), ("relay", 907, 690, 973, 722, 6.0), ("relay", 1074, 848, 1140, 882, 6.0), ("relay", 1150, 846, 1216, 882, 6.0), ("xfmr", 1059, 888, 1124, 922, 7.0), ("xfmr", 1134, 888, 1198, 922, 7.0),
    ("coil", 1090, 600, 1148, 656, 5.6), ("white", 1056, 555, 1093, 584, 3.0), ("white", 1218, 882, 1247, 918, 3.0), ("white", 1299, 881, 1327, 918, 3.0), ("rnet", 571, 698, 617, 724, 2.0), ("crys", 800, 781, 822, 826, 3.6), ("crys", 820, 859, 864, 880, 3.6),
    ("crys", 945, 790, 962, 836, 3.6), ("crys", 1062, 610, 1078, 656, 3.6), ("crys", 1400, 652, 1444, 671, 3.6), ("crys", 1400, 677, 1444, 696, 3.6), ("tin", 942, 892, 963, 922, 3.0), ("tin", 1372, 815, 1391, 852, 3.0), ("cap2", 992, 814, 1018, 837, 2.6), ("cap2", 1032, 814, 1058, 837, 2.6), ("cap2", 1106, 814, 1131, 837, 2.6), ("cap2", 1146, 814, 1171, 837, 2.6), ("r68", 1455, 459, 1484, 474, 2.4),
]  # fmt: skip
TANTS = [(645, 472, 679, 492), (817, 473, 843, 488), (959, 284, 974, 312), (982, 284, 997, 311), (1055, 396, 1089, 414), (1108, 398, 1144, 416), (1108, 430, 1144, 450), (891, 554, 906, 582), (922, 505, 933, 523), (1025, 384, 1034, 400), (918, 740, 944, 754), (1141, 501, 1160, 535), (1169, 485, 1189, 519), (1203, 481, 1218, 508),
         (1408, 486, 1434, 501), (1466, 482, 1500, 501), (1466, 512, 1500, 531), (1260, 491, 1275, 499), (1297, 491, 1311, 499), (1345, 490, 1360, 498), (1383, 490, 1392, 508), (1490, 566, 1500, 584), (1511, 562, 1526, 571), (1489, 595, 1515, 610), (1470, 646, 1484, 656), (1202, 759, 1214, 785),
         (1369, 709, 1392, 723), (1417, 700, 1445, 719), (1418, 724, 1443, 739), (1365, 739, 1376, 770), (1382, 739, 1401, 770), (1277, 868, 1290, 876), (1462, 764, 1472, 780), (1538, 828, 1550, 850)]  # fmt: skip
STICKERS = [("dev", 717, 543, 747, 643), ("dash", 626, 662, 656, 760), ("uk", 1280, 460, 1390, 474)]
PINS = [(980, 224), (885, 716), (1562, 844)]  # heads of the wall's pins, in keyholes
FRAMES = [(544, 512, 556, 528), (1440, 700, 1560, 800)]
CAGE = (-164.0, -75.0, 58.0, 135.0)  # a and h of the cage for two cards
HOLDER = (-157.0, -58.0, 134.6, 202.0)
CARD = (-152.6, -67.0, 148.0, 201.6)  # 85.6 x 54 mm
FLEX_A, FLEX_H = (-150.0, -59.0), (47.5, 58.0)
CONTACTS = (150.0, 166.0, 72.0, 136.0)  # bracket with three copper springs

# --- video board, in (x, z)
VIDEO = [(-152.0, 96.4), (-108.0, 96.4), (-104.0, 57.0), (44.0, 57.0), (44.0, 148.6), (-160.0, 148.6)]
VIDEO_BOX = (-160.0, 57.0, 44.0, 148.6)
VCHIPS = [
    ("vram", 88, 82, 246, 141, "h", 20, 2.8), ("vram", 276, 82, 435, 141, "h", 20, 2.8), ("vram", 108, 204, 268, 260, "h", 20, 2.8), ("vram", 288, 204, 446, 260, "h", 20, 2.8), ("colorbuf", 500, 77, 595, 172, "q", 24, 3.4), ("bt445", 526, 355, 683, 503, "q", 40, 3.6),
    ("ls244", 366, 335, 450, 378, "h", 10, 2.4), ("mot", 408, 510, 458, 555, "q", 5, 2.8), ("so8", 672, 142, 700, 162, "h", 4, 1.7), ("so14", 693, 270, 742, 296, "h", 7, 1.7),
]  # fmt: skip
VBLOCKS = [
    ("white", 957, 177, 1006, 216, 3.0), ("white", 1016, 177, 1066, 216, 3.0), ("white", 1075, 177, 1125, 216, 3.0), ("white", 1134, 177, 1184, 216, 3.0), ("crys", 634, 112, 656, 172, 3.6), ("crys", 463, 424, 486, 484, 3.6), ("chip", 1070, 104, 1122, 120, 3.0), ("chip", 1066, 128, 1118, 145, 3.0),
    ("chip", 838, 533, 852, 555, 2.4),
]  # fmt: skip
VTANTS = [
    (464, 238, 491, 283),
    (340, 409, 369, 449),
    (496, 533, 538, 556),
    (743, 539, 782, 561),
    (1032, 540, 1069, 561),
    (1174, 110, 1215, 137),
    (1194, 168, 1218, 213),
    (1190, 262, 1213, 306),
    (1187, 328, 1209, 372),
]
VSOCKET = (533, 214, 654, 315)
VPGA = (767, 261, 1041, 526)
VCONN = [(1077, 246, 1118, 560), (1131, 246, 1173, 560)]  # the two sockets of the flex cable
VPINS = [(46, 50), (84, 310), (374, 552)]
SPEAKER = (-152.0, -109.6, 57.0, 95.0)

# --- the rest
TUNNEL = (-167.0, 71.0, -62.5, 1.4, 2.0, 42.4)
SUPPLY = (-172.0, 68.0, -60.9, -0.2, 3.2, 41.0)
DRIVE = (64.0, 140.4, 7.9, 16.4, 57.0, 149.0)  # diskette drive behind its bezel
DISK = (84.0, 154.0, -56.0, 45.6, 19.4, 38.0)
IR = [(73.0, -61.0), (172.6, -61.0), (172.6, -42.0), (164.0, -34.0), (92.0, -34.0), (92.0, 0.0), (73.0, 0.0)]
IR_BOX = (73.0, -61.0, 172.6, 0.0)
IO = [(-166.0, 5.0), (166.0, 5.0), (166.0, 61.0), (-166.0, 61.0)]
IO_BOX = (-166.0, 5.0, 166.0, 61.0)
SOCKET_IO = (-112.0, -10.0, 21.4, 27.6, 36.0)  # x from, to; y from, to; its top
CONVERTER = (-157.0, -67.0, 36.0, 150.6, 197.0)  # x from, to; y of the face; z from, to
STUDS = [(-154.0, 152.6), (-154.0, 194.6), (-86.0, 152.6), (-86.0, 194.6)]


def small(put, box, taken, n, seed, step=9):
    """Small parts by lot in rows on the free places of a board: (x, y, w, h, colour) in mm. Their number and rows are ESTIMATE."""
    rng, out = random.Random(seed), []
    for _ in range(n * 6):
        if len(out) >= n:
            break
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        up, m = rng.random() < 0.6, rng.randint(1, 5)
        for i in range(m):
            q = (x + step * 2 * i, y) if up else (x, y + step * 2 * i)
            a, b = put(*q)
            w, h = (1.4, 2.6) if up else (2.6, 1.4)
            if (
                q[0] > box[2]
                or q[1] > box[3]
                or any(u0 - 9 < q[0] < u1 + 9 and v0 - 9 < q[1] < v1 + 9 for u0, v0, u1, v1 in taken)
            ):
                continue
            if any(abs(a - r[0]) < 3.2 and abs(b - r[1]) < 3.6 for r in out):
                continue
            out.append((a, b, w, h, rng.choice(("tan", "tan", "chip", "tan", "tin"))))
    return out


def cpu_small():
    taken = (
        [c[1:5] for c in (*CHIPS, *BLOCKS)]
        + TANTS
        + [s[1:] for s in STICKERS]
        + [
            PGA[:4],
            SOCKET,
            CLOCK[0],
            (1040, 200, 1700, 455),
            (100, 180, 630, 860),
            (1370, 855, 1700, 940),
            (1505, 815, 1560, 900),
            (870, 690, 900, 755),
            (1535, 830, 1590, 880),
            (965, 210, 1050, 275),
        ]
    )
    fixed = [(*rear(px, py), 1.4, 2.6, c) for px, py, c in ((984, 610, "tin"), (984, 640, "tin"), (1046, 610, "tin"))]
    rows = [(*rear(1545, 488 + 13.6 * i), 3.4, 1.5, "tan" if i % 2 else "tin") for i in range(24)]
    return [*fixed, *rows, *small(rear, (640, 215, 1525, 915), taken, 210, "voyager cpu")]


def video_small():
    taken = (
        [c[1:5] for c in (*VCHIPS, *VBLOCKS)]
        + VTANTS
        + VCONN
        + [
            VSOCKET,
            VPGA,
            (780, 10, 1240, 100),
            (40, 300, 340, 600),
            (360, 455, 455, 505),
            (20, 30, 70, 130),
            (60, 250, 105, 330),
            (350, 500, 390, 570),
        ]
    )
    rows = [
        (*front(740 + 18.6 * i, y), 1.3, 2.4, "tin" if (i + n) % 3 else "tan")
        for n, y in enumerate((112, 134, 160, 180, 206, 224))
        for i in range(11)
    ]
    rows += [
        (*front(x, y), 2.6, 1.5, "tan")
        for y, xs in (
            (58, (126, 176, 232, 286, 333, 380, 426)),
            (171, (118, 164, 206, 252, 298, 344, 388, 432)),
            (281, (136, 192, 268, 316, 354, 392, 436)),
        )
        for x in xs
    ]
    return [*rows, *small(front, (350, 40, 1220, 565), taken + [(735, 100, 945, 235)], 70, "voyager video")]
