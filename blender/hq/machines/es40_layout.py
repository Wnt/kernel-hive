"""Where every part sits on the boards inside the AlphaServer ES40. No Blender, no Pillow: the artwork and the
model both read these tables, so a chip always stands on its own printed pads.

cpu, mmb    pixels of one straight photo each, squared up (0.16 and 0.13 mm a pixel); size from the edge
            contacts, 130 a row at 1.27 mm, and the photo's own perspective
system      pixels of figure 1-6 in the Owner's Guide (1-7 in the Service Guide names the parts); its two scales are fitted to the card cage
backplane   pixels of figure 5-15 in the Owner's Guide; slots at the ten brackets of the rear, small parts from a photo
Sources and estimates: es40.sources.md, "Inside". Millimetres: a to the right, h upwards, from the lower left corner.
"""


class Board:
    def __init__(self, name, w, h, sx, sy=None, x0=0.0, y0=0.0):
        self.name, self.w, self.h = name, w, h
        self.k = (sx, sy or sx, x0, y0)
        self.parts, self.prints, self.outline, self.holes = [], [], None, []

    def mm(self, x, y):
        sx, sy, x0, y0 = self.k
        return (x - x0) * sx, self.h - (y - y0) * sy

    def put(self, kind, places, w, d, up, turn=0, label=""):
        """Parts with a body: w along a and d along h in mm before the quarter turn, `up` high."""
        for x, y in places:
            self.parts.append((kind, *self.mm(x, y), *((d, w) if turn else (w, d)), up, turn, label))

    def flat(self, kind, places, w, d, turn=0):
        """Parts so low that they are only printed."""
        for x, y in places:
            self.prints.append((kind, *self.mm(x, y), *((d, w) if turn else (w, d)), turn))


def row(y, *xs):
    return [(x, y) for x in xs]


def col(x, y0, y1, step):
    return [(x, y0 + step * i) for i in range(int((y1 - y0) / step) + 1)]


# --- memory motherboard 54-25582-01 --------------------------------------------------------------

MMB_FINGERS = ((21.0, 94.4), (98.8, 188.8))  # a of the two groups of contacts
SOCKET_A, SOCKET_L = 105.7, 148.5  # DIMM sockets: middle and length
SOCKETS = [149 - (740 - 68.5 * i) * 0.13 for i in range(8)]  # h of J1..J8


def mmb():
    b = Board("mmb", 208.0, 149.0, 0.13)
    b.outline = [(19.5, 0), (94.8, 0), (94.8, 13.5), (98.4, 13.5), (98.4, 0), (190.4, 0), (190.4, 31), (208, 31),
                 (206, 60), (203, 149), (5, 149), (2, 60), (0, 31), (19.5, 31)]  # fmt: skip
    b.holes = [(4.9, 35.5, 2.1), (203.7, 35.5, 2.1), (5.6, 135, 2.0), (202.4, 134.5, 2.0)]
    b.put(
        "tant",
        [(172, 122), (825, 125), (67, 422), (67, 695), (1540, 425), (1540, 693), (192, 975), (1313, 975)],
        6.6,
        7.2,
        4.2,
    )
    b.put("tssop", row(957, 336, 587, 835, 1085), 12.6, 6.2, 1.2)
    b.put("qfp", [(1393, 135)], 10, 10, 2.0)
    b.put("so8", [(127, 845)], 4, 5, 1.6)
    b.put("red", [(1478, 57), (1482, 170)], 3.4, 3.0, 2.4)
    b.put("cap", row(121, 305, 403, 517, 597, 690, 768, 872, 965, 1077, 1118, 1153, 1215), 3.4, 2.0, 1.5)
    b.put("cap", row(158, 305, 517, 770, 870), 3.4, 2.0, 1.5)
    b.put(
        "cap",
        [
            (310, 833),
            (525, 832),
            (772, 832),
            (877, 832),
            (1313, 833),
            *row(866, 310, 358, 412, 605, 648, 692, 928, 1037, 1085, 1187, 1312),
        ],
        3.4,
        2.0,
        1.5,
    )
    b.put("cap", [*row(787, 315, 525, 772, 877, 1285), *row(940, 463, 712, 962, 1238, 1387), *row(1002, 463, 712, 962, 1238, 1387), (1228, 45), (1228, 72), (1228, 97)], 3.4, 2.0, 1.5, 1)  # fmt: skip
    xs = (345, 390, 430, 475, 560, 605, 648, 690, 733, 906, 948, 990, 1032, 1076, 1119, 1162, 1205, 1248)
    for y in (158, 205, 787, 833):
        b.flat("rn", row(y, *xs), 4.2, 2.6)
    for x in (247, 428, 498, 678, 750, 923, 995, 1175):
        b.flat("res", col(x, 925, 1001, 18.7), 3.8, 1.7)
    b.flat("res", col(1520, 82, 312, 18), 3.8, 1.5)
    b.flat("res", row(1030, 298, 314, 330, 343, 360, 376, 533, 547, 565, 580, 595, 609, 625, 643, 783, 797, 812, 828, 843, 858, 872, 887, *range(1033, 1130, 15)), 3.0, 1.1, 1)  # fmt: skip
    b.flat("res", [(1283, 85), (1325, 80), (1275, 105), *row(150, 1300, 1318), *row(205, 1330, 1348)], 2.4, 1.2)
    return b


# --- processor card ------------------------------------------------------------------------------

CPU_FINGERS = ((82.0, 151.2), (156.8, 249.6))
STUDS = ((146.6, 87.6), (169.8, 87.6))  # gold tipped studs of the processor under its heat sink
CPU_SINK = (108.0, 222.0, 39.0, 142.0)  # a0, a1, h0, h1
DC_SINK = (12.0, 72.0, 66.0, 146.0)


def cpu():
    b = Board("cpu", 256.0, 161.0, 0.16)
    b.outline = [(0, 3.8), (73.9, 3.8), (73.9, 15), (79.7, 15), (79.7, 0), (151.8, 0), (151.8, 15.4), (156.2, 15.4),
                 (156.2, 0), (251.5, 0), (251.5, 15.9), (256, 15.9), (256, 161), (0, 161)]  # fmt: skip
    b.holes = [(4.8, 7.7, 2.4), (11.7, 7.7, 3.2), (252.3, 21, 2.7), (80, 32, 1.6)]
    b.put("sram", [(558, 308), (557, 540), (1465, 350), (1475, 580)], 14, 18.6, 3.0)
    b.put("sram", [(1005, 60)], 14, 18.6, 3.0, 1)
    b.put("plcc", [(373, 710)], 11.6, 11.6, 3.6, 0, "srom")
    b.put("so14", [(260, 745), (400, 835), (472, 700)], 8.8, 4.2, 1.6)
    b.put("so14", [(328, 828)], 8.8, 4.2, 1.6, 1)
    b.put("so8", [(160, 815), (160, 855), (265, 680)], 4.6, 5.0, 1.6)
    b.put("tssop", [(488, 771)], 6.6, 4.6, 1.2, 1)
    b.put("tant", [(545, 716), (627, 857), (1358, 851), (1500, 851)], 7.0, 6.6, 4.0)
    b.put("red", [(470, 418), (648, 415), (1497, 78), (1497, 152), (1535, 228), (1548, 458), (1430, 851), (1176, 22),
                  (1131, 50), (1201, 50), (1362, 20), (1337, 50), (1461, 50), (648, 641)], 5.0, 3.2, 2.6)  # fmt: skip
    b.put("red", [(218, 840)], 5.0, 3.2, 2.6, 1)
    low = (762, 853, 844, 834, 864, 864, 897, 869, 775, 897, 839, 897, 877, 898, 953, 857, 1045, 898, 1107, 864, 1147, 864, 1121, 898, 1173, 898,
           1224, 898, 1276, 898, 1328, 898, 1379, 898, 1429, 898, 1481, 898, 1531, 898, 1247, 866, 1302, 873)  # fmt: skip
    b.put("cap", list(zip(low[::2], low[1::2], strict=True)), 3.2, 2.2, 1.5, 1)
    b.put("cap", [*col(487, 230, 612, 35), *col(636, 232, 602, 37), *col(1535, 268, 302, 33), *col(1555, 520, 632, 36), (527, 642), (583, 642),
                  (1535, 762), (1555, 762), (640, 895), (695, 897), (646, 787), (575, 820), (550, 857), (310, 773)], 3.2, 2.2, 1.5, 1)  # fmt: skip
    b.put(
        "cap",
        [(605, 693), (588, 747), (448, 870), (208, 787), (75, 779), (610, 806), *row(205, 512, 545, 572)],
        3.2,
        2.2,
        1.5,
    )
    for y in range(238, 620, 21):
        b.flat("rn", [(455, y)], 3.4, 2.6)
    b.flat(
        "rn",
        [*row(642, 455, 505, 553, 608), *row(428, 540, 610), *row(445, 575, 1530), (223, 664), (222, 690)],
        3.6,
        3.0,
    )
    b.flat("rn", [(x, y) for x in (1440, 1470, 1500, 1535, 1555) for y in (690, 712, 734)], 3.4, 2.4)
    b.flat("dots", [*row(900, *range(80, 240, 21)), *row(922, *range(80, 240, 21))], 2.0, 2.0)
    b.flat("dots", [*col(47, 800, 862, 10), *col(110, 800, 862, 10), *col(130, 800, 862, 10)], 1.6, 0.8)
    b.flat("dots", [*row(887, *range(258, 420, 17)), *row(947, *range(258, 420, 17))], 1.1, 2.4)
    b.flat("dots", [(x, y) for x in (140, 158, 176, 193) for y in (677, 742, 767)], 1.4, 2.4)
    b.flat("dots", [(x, y) for x in (523, 540, 553, 570) for y in (893, 907)], 1.4, 1.6)
    return b


# --- system board --------------------------------------------------------------------------------

MMB_SLOTS = {1: 1204.5, 3: 1331.5, 0: 1460.0, 2: 1587.0}  # y in figure 1-6 of the Owner's Guide
CPU_SLOTS = {3: 1204.5, 2: 1326.0, 1: 1449.0, 0: 1570.0}
SLOT_L = 177.0


def system():
    b = Board("system", 453.0, 252.2, 0.476, 0.452, 186, 1065)
    w, q = b.w, 4.0
    edge = [0, 51, 57, 134, 144, 227, 234, 308, 317, 393, 400, 474, 482, 558]
    right = [
        (w - (0 if i % 4 in (0, 1) else q), b.h - y * 0.452)
        for i, y in enumerate((0, 48, 58, 136, 145, 225, 234, 308, 317, 390, 400, 473, 482, 558))
    ]
    left = [((0 if i % 4 in (0, 1) else q), b.h - y * 0.452) for i, y in enumerate(edge)]
    b.outline = [*right[::-1], *left]
    b.holes = [(6, 246, 2), (447, 246, 2), (6, 6, 2), (447, 6, 2), (216, 246, 2), (216, 6, 2)]
    b.put("bga", [(366.5, 1147), (479.5, 1147)], 32, 29, 2.6)
    b.put("bga", [(x, y) for x in (277.5, 371, 479.5, 572.5) for y in (1270.5, 1524)], 32, 29, 2.6)
    b.put("lid", [(535, 1398)], 41, 37, 5.0)
    b.put("bga", [(668.5, 1112), (904, 1116)], 30, 27, 3.0)
    b.put(
        "qfp",
        [(819.5, 1140), (960.5, 1129.5), (1078.5, 1104.5), (1094.5, 1155), (569, 1134), (536, 1134)],
        11,
        10.5,
        2.4,
    )
    b.put("plug", [(237, 1148)], 28, 7.4, 8.0, 1)
    b.put("plug", [(565.5, 1166.5), (1096, 1230)], 26, 7.4, 8.0)
    b.put("plug", [(808, 1092), (808, 1110.5)], 24, 4.8, 6.0)
    b.put("plug", row(1109.5, 533, 560, 586, 613), 9.4, 3.2, 5.0)
    b.put("plug", [(1067, 1195), (1090, 1195)], 11, 5.2, 6.0, 1)
    b.put("jumper", col(1074.5, 1397, 1420, 7.2), 9.6, 2.5, 6.0)
    b.put("jumper", col(1103.5, 1404, 1420, 7.4), 7.6, 2.5, 6.0)
    b.put(
        "tant",
        [
            (655, 1230),
            (655, 1300),
            (655, 1380),
            (655, 1450),
            (655, 1530),
            (1090, 1500),
            (1090, 1560),
            (640, 1590),
            (215, 1400),
            (215, 1260),
        ],
        6.6,
        7.0,
        4.0,
    )
    b.put(
        "red",
        [
            (700, 1262),
            (820, 1262),
            (940, 1262),
            (700, 1385),
            (820, 1385),
            (940, 1385),
            (700, 1508),
            (820, 1508),
            (940, 1508),
        ],
        5.0,
        3.2,
        2.6,
    )
    b.put("cap", [(x, y) for x in range(690, 1050, 24) for y in (1240, 1295, 1362, 1420, 1485, 1540)], 3.2, 2.2, 1.5)
    b.put("cap", [(x, y) for x in (324, 425, 526, 618) for y in (1250, 1270, 1290, 1504, 1524, 1544)], 3.2, 2.2, 1.5, 1)
    b.flat("rn", [(x, y) for x in range(700, 1045, 18) for y in (1230, 1350, 1475)], 4.0, 2.4)
    b.flat("rn", [(x, y) for x in range(250, 610, 17) for y in (1229, 1311, 1482, 1566)], 4.0, 2.4)
    b.flat("rn", [(x, y) for x in range(260, 470, 18) for y in (1370, 1400, 1430)], 4.0, 2.4)
    return b


# --- PCI backplane -------------------------------------------------------------------------------

SLOT_Z = [657.4 - 25.13 * i for i in range(10)]  # heights in the machine: the ten brackets of the rear
PCI_A, PCI_L = 230.0, 128.0  # middle and length of a 64-bit slot
PLANE_Z = 404.0


def backplane():
    b = Board("plane", 341.0, 341.0, 0.99, 0.872, 809, 770)
    b.outline = [(0, 0), (341, 0), (341, 283.5), (289, 283.5), (289, 341), (0, 341)]
    b.holes = [(5, 5, 2), (336, 5, 2), (5, 336, 2), (284, 336, 2)]
    b.put("plug", [(839.5, 785), (894.5, 785)], 44, 8.6, 8.0)
    b.put("plug", [(889.5, 808), (970, 810.5)], 56, 6.6, 8.0)
    b.put("plug", [(882, 797), (947.5, 796), (841, 809)], 14, 4.4, 5.0)
    b.put("qfp", [(846.5, 838.5)], 36, 28, 3.2)
    b.put("qfp", [(1052, 812)], 24, 24, 2.6)
    b.put("qfp", [(997, 829)], 13, 12, 2.4)
    z = lambda y: b.h - (657.4 - PLANE_Z - (y - 153) * 0.264)  # noqa: E731
    spot = lambda x, y: (809 + (165 + (x - 600) / 3.85) / 0.99, 770 + z(y) / 0.872)  # noqa: E731
    b.put("qfp", [spot(330, 485), spot(360, 835), spot(320, 275)], 13, 13, 2.4)
    b.put("so14", [spot(x, y) for x in (405, 475) for y in range(375, 530, 24)], 8.8, 4.2, 1.6)
    b.put("so14", [spot(340, 895), spot(340, 930), spot(390, 895), spot(390, 930)], 8.8, 4.2, 1.6)
    b.put("reg", [spot(135, y) for y in (330, 455, 605, 725, 845)], 18, 22, 4.6)
    b.put(
        "red",
        [
            spot(360, 315),
            spot(560, 455),
            spot(1160, 140),
            spot(1155, 328),
            spot(210, 800),
            spot(212, 880),
            spot(210, 565),
        ],
        3.2,
        5.0,
        2.6,
    )
    b.put("jumper", [spot(548, y) for y in (595, 683, 768, 855)], 3.6, 5.0, 5.0)
    b.put("cap", [spot(x, y) for x in (300, 510) for y in range(100, 420, 26)], 3.2, 2.0, 1.5)
    b.flat("rn", [spot(x, y) for x in (240, 255) for y in range(590, 780, 14)], 3.4, 2.4)
    b.flat("res", [spot(x, y) for x in range(620, 1080, 24) for y in (380, 415)], 2.6, 1.3)
    b.battery = b.mm(*spot(150, 950))
    b.screws = [b.mm(*spot(x, y)) for x, y in ((593, 97), (1198, 95), (555, 305), (1120, 292), (587, 570), (118, 1025), (1180, 570), (1180, 1000), (590, 1000), (90, 395), (230, 60))]  # fmt: skip
    return b


def cage_board():
    """Rear of the disk cage, 189 x 150 mm: connectors from the guides' figures, the small parts are an ESTIMATE."""
    b = Board("plane", 189.0, 150.0, 1.0)
    b.put("plug", [(49, 63)], 54, 8, 8.0, 1)
    b.put("plug", [(120, 44)], 26, 11, 9.0)
    b.put("plug", [(160, 92)], 12, 7, 7.0)
    b.put("qfp", [(88, 100), (122, 112)], 14, 14, 2.4)
    b.put("so14", [(80, 30), (80, 40), (80, 50), (150, 120), (150, 130), (20, 120), (20, 130)], 8.8, 4.2, 1.6)
    b.put("tant", [(20, 20), (32, 20), (170, 30), (170, 42), (100, 132)], 6.6, 7.0, 4.0)
    b.put("red", [(70, 70), (100, 80), (140, 70), (60, 120)], 5.0, 3.2, 2.6)
    b.put("cap", [(x, y) for x in range(76, 180, 11) for y in (18, 60, 88, 142)], 3.2, 2.2, 1.5)
    b.flat("rn", [(x, y) for x in range(72, 180, 9) for y in (24, 66, 76)], 4.0, 2.4)
    return b


def boards():
    return {b.name: b for b in (mmb(), cpu(), system(), backplane())}


# --- frame of the machine: x to the right from the front, y back from the cabinet's front, z up -----

SYS_X, SYS_Y, SYS_Z = 49.5, 690.0, 579.0  # right and rear edge, component side
SEAT = 582.0  # lower edge of the cards


def slot_x(py):
    return SYS_X - (py - 1065) * 0.452


MMB_Y = 471.0  # front edge of a memory motherboard
CPU_Y = 200.3  # front edge of a processor card
PLANE_X, PLANE_Y = 70.0, 349.0
