"""Where every part sits on the circuit boards inside the IBM 5160. No Blender, no Pillow: the artwork
and the model both read this table, so a chip always stands on its own printed pads.

Places are pixels of one photograph a board, turned into millimetres by `Board.mm` from four points of
known size (SCALED). Millimetres: a to the right, h upwards, from the lower left corner of the photo.
Which photo: ibm5160.sources.md, "Inside". Part numbers are read off the same photos; chips whose print
the photo does not show carry a plain top.
"""

import math


def solve(rows, rhs):
    """Gauss elimination, so that both Pythons can use this file as it is."""
    n = len(rhs)
    a = [[*map(float, r), float(b)] for r, b in zip(rows, rhs, strict=True)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        for r in range(n):
            if r != i:
                q = a[r][i] / a[i][i]
                a[r] = [x - q * y for x, y in zip(a[r], a[i], strict=True)]
    return [a[i][n] / a[i][i] for i in range(n)]


class Board:
    def __init__(self, name, w, h, frame, edge=None):
        """frame: four (px, py, a, h). edge: (a of the last contact, contacts, body's lower edge) of a card."""
        self.name, self.w, self.h, self.edge = name, w, h, edge
        rows, rhs = [], []
        for x, y, u, v in frame:
            rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
            rhs += [u, v]
        self.k = solve(rows, rhs)
        self.dips, self.bits = [], []

    def mm(self, x, y):
        k = self.k
        d = k[6] * x + k[7] * y + 1
        return (k[0] * x + k[1] * y + k[2]) / d, (k[3] * x + k[4] * y + k[5]) / d

    def dip(self, x, y, pins, label="", turn=90, wide=None, kind="chip", socket=False):
        """turn 90: the chip lies along a, its notch to the left. 0: upright, notch up."""
        a, h = self.mm(x, y)
        wide = wide or (15.24 if pins >= 24 else 7.62)
        self.dips.append((a, h, pins, wide, turn, label, kind, socket))

    def row(self, y, items, turn=90, **kw):
        for x, pins, label in items:
            self.dip(x, y, pins, label, turn, **kw)

    def bit(self, kind, x, y, turn=0, **kw):
        self.bits.append((kind, *self.mm(x, y), turn, kw))

    def many(self, kind, places, turn=0, **kw):
        for x, y in places:
            self.bit(kind, x, y, turn, **kw)

    def pins(self):
        """Every solder joint of the chips, in mm."""
        for a, h, n, wide, turn, *_ in self.dips:
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            for i in range(n // 2):
                y = (i - (n / 2 - 1) / 2) * 2.54
                for x in (-wide / 2, wide / 2):
                    yield a + x * c - y * s, h + x * s + y * c


def system_board():
    b = Board("main", 305.0, 216.0, [(95, 178, 0, 216), (1492, 150, 305, 216), (1515, 1158, 305, 0), (88, 1155, 0, 0)])
    b.row(253, [(303, 40, "")], kind="empty")
    b.row(345, [(303, 40, "P8088-2")], socket=True)
    b.row(424, [(205, 18, "D8284A"), (332, 20, "74LS245N")])
    for y, s in ((238, "8288D"), (300, "74LS373N"), (362, "74LS244N"), (420, "74LS373N")):
        b.dip(499, y, 20, s)
    b.dip(650, 236, 28, "5000027", socket=True)
    b.dip(655, 342, 28, "1501512", socket=True)
    b.dip(637, 422, 16, "", kind="switch")
    b.dip(868, 258, 40, "P8255A-5")
    b.dip(868, 357, 40, "AM9517A-5PC")
    columns = (1060, 1168, 1283, 1396)
    table = [
        (187, (16, "74LS138N"), (14, "74LS32N"), (14, "74LS74AN"), (14, "SN74LS04N")),
        (243, (16, "N82S129N"), (16, "=898-1-R4.7K"), (14, "74LS74AN"), (16, "SN74LS175N")),
        (303, (16, "74LS138N"), (14, "SN74LS20N"), (14, "74LS10N"), (14, "SN74S08N")),
        (364, (16, "74LS138N"), (16, "74S138N"), (14, "SN74LS04N"), (14, "74LS74AN")),
        (424, (20, "74LS244N"), (14, "74S08N"), (14, "74S74N"), (14, "#BELFUSE")),
        (483, (16, "74LS158N"), (16, "916C300X2"), (14, "74S00N"), (8, "SN75477P")),
        (540, (16, "74LS158N"), (16, "916C300X2"), (14, "7407N"), None),
    ]
    for y, *cells in table:
        for x, c in zip(columns, cells, strict=True):
            if c:
                kind = {"=": "white", "#": "black"}.get(c[1][0], "chip")
                b.dip(x, y, c[0], c[1].strip("=#"), kind=kind)
    b.dip(1408, 535, 14, "", kind="empty")
    b.dip(812, 455, 20, "SN74LS322AN")
    b.dip(823, 533, 24, "D8253C-5")
    b.dip(825, 635, 28, "P8259A")
    for y, n, s in ((505, 20, "74LS244N"), (570, 20, "74LS244N"), (633, 20, "74LS245N"), (697, 20, "74LS244N"), (762, 14, "74LS243N"),
                    (826, 20, "74LS244N"), (890, 20, "74LS373N"), (955, 16, "74LS670N"), (1015, 16, "916C472X2"), (1075, 20, "74LS245N")):  # fmt: skip
        b.dip(650 if n == 20 else 635, y, n, s)
    for y, n, s in ((717, 14, "74LS00N"), (778, 14, "74LS27N"), (836, 14, "74LS04N"), (897, 16, "74LS175N"), (958, 16, "916C822X2"),
                    (1020, 14, "74LS08N"), (1077, 14, "SN74S280N")):  # fmt: skip
        b.dip(866, y, n, s)
    rows = (596, 656, 716, 776, 837, 896, 957, 1017, 1080)
    for y in rows:
        b.row(y, [(x, 16, "IMS2600P-15") for x in (980, 1108, 1240, 1378)])
    blue = {(1037, 716), (1168, 776), (1303, 716), (1440, 776), (1037, 1080), (1303, 1080)}
    for x in (1037, 1168, 1303, 1440):
        for y in rows:
            b.bit("tantblue" if (x, y) in blue else "tant", x, y + 4, 90)
    b.many("tant", [(490, 185), (707, 172), (232, 510), (543, 517), (540, 701), (543, 891), (540, 1082), (130, 790), (125, 915), (162, 912),
                    (605, 1108), (905, 535), (130, 232), (1455, 280), (1333, 210)])  # fmt: skip
    b.many("tantblue", [(145, 1110), (440, 187), (780, 205), (172, 355), (172, 372)])
    b.many("resistor", [(915, 413), (145, 461), (145, 485), (787, 182)], 0)
    b.bit("redcap", 940, 455)
    b.bit("crystal", 147, 527)
    b.bit("trimmer", 165, 612)
    b.bit("header", 1475, 985, 90, n=4)
    return b


ISA_A, ISA_H, ISA_PITCH = 60.0, 151.5, 20.32  # middle of the connector next to the power supply; the others below it
DIN = (0.0, 193.0)
POWER = (48.5, 211.0)


def cga():
    # the photo stands on its side: the bracket is at its lower edge, the contacts to the left
    b = Board(
        "cga",
        334.0,
        107.0,
        [(289, 20, 0, 3), (557, 30, 0, 107), (555, 885, 334, 107), (284, 885, 334, 3)],
        (318.5, 31, 3.0),
    )
    tops = "74LS86N 74S74N 74LS02N 74LS04N 74S04N 74LS00N 74LS174N 74LS02N 74LS86N 74S08N 74LS51N 74LS32N 74S74N 74LS393N 74LS04N 74LS151N 74LS139N 74S174N 74LS04N 74LS02N 74LS08N 74S00N 74LS32N"
    ys = (
        56,
        83,
        112,
        147,
        180,
        212,
        243,
        278,
        310,
        345,
        376,
        410,
        440,
        490,
        540,
        572,
        605,
        640,
        672,
        705,
        740,
        775,
        805,
    )
    for y, s in zip(ys, tops.split(), strict=True):
        b.dip(519, y, 14 if s in ("74S74N", "74LS02N") else 16, s, 0)
    for y, s in ((48, "74LS157N"), (78, "74LS157N"), (108, "74LS157N"), (142, "74LS157N")):
        b.dip(446, y, 16, s, 0)
        b.dip(383, y, 16, s, 0)
        b.dip(331, y, 16, "74LS153N" if y != 142 else "74LS04N", 0)
    b.dip(422, 188, 24, "5788005", 0)
    for y, s in ((230, "74LS273N"), (270, "74LS273N"), (310, "74LS244N"), (352, "74LS374N")):
        b.dip(413, y, 20, s, 0)
    for y in (185, 208, 230, 252, 277, 302, 325, 355):
        b.dip(327, y, 16, "MK4516N-12", 0)
    b.dip(327, 387, 14, "", 0, kind="empty")
    b.dip(329, 416, 16, "74LS166N", 0)
    for y in (455, 492, 515, 545, 575):
        b.dip(336, y, 20, "74LS374N", 0)
    b.dip(418, 440, 40, "MC6845P", 90)
    b.dip(420, 535, 16, "74LS175N", 0)
    b.dip(420, 577, 14, "74LS32N", 0)
    for y in (643, 678, 710, 743, 777, 805):
        b.dip(382, y, 16, "74LS138N" if y < 700 else "74LS174N", 0)
        b.dip(446, y, 16, "74LS244N" if y < 700 else "74LS02N", 0)
    b.many("tant", [(299, y) for y in (174, 208, 240, 308, 335, 364)] + [(546, y) for y in (54, 124, 283, 450, 608, 812, 848)]
           + [(419, 50), (481, 38), (478, 84), (371, 405), (388, 497), (365, 592), (479, 707), (367, 761), (353, 792), (416, 745), (357, 740)])  # fmt: skip
    b.many("resistor", [(x, y) for x in (360, 446, 490) for y in (828, 837, 846)], 90)
    b.many("tant", [(396, 862), (404, 862), (412, 862), (420, 862), (530, 838)])
    return b


def xebec():
    b = Board(
        "xebec",
        334.0,
        107.0,
        [(24, 22, 0, 107), (924, 20, 334, 107), (924, 291, 334, 3), (22, 291, 0, 3)],
        (318.5, 31, 3.0),
    )
    names = iter(
        "DM74LS240N 74LS174N 74LS04N 74LS74AN 74LS273N 74S174N 74S174N 74S08N 74LS125N 74LS04N 74LS174N 74LS51N 74LS00N 74LS74AN 74LS32N 74LS174N".split()
        * 8
    )
    rows = {
        42: ((132, 20), (207, 14)),
        71: ((78, 16), (207, 14)),
        100: ((72, 20), (140, 16), (207, 16)),
        128: ((73, 16), (140, 16), (207, 16)),
        155: (
            (73, 14),
            (140, 16),
            (207, 16),
            (277, 16),
            (349, 16),
            (418, 16),
            (483, 14),
            (551, 16),
            (622, 16),
            (712, 16),
            (782, 16),
            (861, 16),
        ),
        182: (
            (73, 16),
            (140, 16),
            (207, 16),
            (275, 16),
            (350, 14),
            (420, 14),
            (485, 14),
            (551, 14),
            (622, 16),
            (703, 20),
            (785, 20),
            (872, 20),
        ),
        210: ((140, 14), (207, 16), (273, 16), (349, 14), (413, 16), (484, 16), (625, 16), (703, 20), (785, 20)),
        238: ((132, 20), (207, 16), (275, 14), (420, 14), (484, 14), (556, 16), (625, 16), (703, 20), (785, 20)),
        265: ((132, 20), (207, 16), (275, 14), (487, 16), (556, 16), (625, 16)),
    }
    for y, cells in rows.items():
        for x, n in cells:
            b.dip(x, y, n, next(names))
    b.dip(143, 71, 16, "898-5-R220", kind="blue")
    b.dip(557, 210, 16, "898-1-R4.7K", kind="blue")
    b.dip(373, 121, 16, "DM74S00N")
    b.dip(861, 122, 16, "DM74S04N")
    b.dip(613, 48, 24, "XEBEC 1064")
    b.dip(733, 48, 40, "XEBEC 3198-0009")
    b.dip(572, 110, 40, "D780C-1")
    b.dip(740, 108, 40, "8237")
    b.dip(881, 222, 24, "5000059")
    b.many("pot", [(308, 45), (306, 70), (306, 100)], 90)
    b.many("crystal", [(268, 100), (846, 76)], 90)
    b.bit("to220", 535, 40)
    b.bit("can", 405, 40, r=5.0)
    b.many("tant", [(467, 47), (533, 62), (685, 270), (262, 65), (364, 239), (886, 72)])
    b.many("resistor", [(428 + 11 * i, 118) for i in range(9)], 90, col="teal")
    b.many(
        "resistor",
        [(262 + 10 * i, 47) for i in range(4)]
        + [(330 + 10 * i, 96) for i in range(5)]
        + [(862 + 11 * i, 95) for i in range(5)],
        90,
    )
    b.many("resistor", [(88 + 9 * i, 246) for i in range(2)], 90)
    b.bit("yellowcap", 407, 70, 90)
    b.bit("header", 40, 115, 90, n=34, name="J1")
    b.bit("header", 40, 246, 90, n=20, name="J2")
    b.bit("header", 72, 246, 90, n=20, name="J3")
    return b


def diskette_adapter():
    b = Board(
        "fdc",
        235.0,
        107.0,
        [(55, 178, 0, 107), (1760, 115, 235, 107), (1722, 862, 235, 3), (18, 903, 0, 3)],
        (230.5, 31, 3.0),
    )
    up = {"turn": 0}
    for x, y, n, s in (
        (322, 258, 16, "74LS109AN"), (455, 243, 14, "74LS93N"), (570, 238, 14, "74LS08N"), (705, 232, 14, "SN74LS08N"), (1318, 225, 16, "MC3487P"),
        (1432, 210, 14, "SN7438N"), (180, 435, 14, "SN7438N"), (317, 440, 16, "74LS153N"), (455, 432, 16, "SN74LS175N"), (707, 415, 14, "SN74LS04N"),
        (957, 405, 14, "74LS32N"), (1073, 403, 14, "74LS08N"), (1212, 398, 14, "SN7438N"), (1327, 393, 14, "SN7438N"), (1452, 415, 20, "SN74LS273N"),
        (1567, 412, 20, "SN74LS240N"), (175, 665, 16, "SN74LS191N"), (250, 655, 14, "MC4024P"), (350, 650, 14, "MC4044P"), (452, 660, 16, "SN74LS112AN"),
        (627, 655, 16, "SN74LS161AN"), (728, 650, 16, "74S153N"), (825, 645, 16, "SN74LS112AN"), (963, 630, 14, "SN74LS02N"), (1087, 638, 16, "SN74LS175N"),
        (1223, 622, 14, "74LS30N"), (1345, 618, 14, "SN74LS02N"), (1467, 643, 20, "SN74LS245N")):  # fmt: skip
        b.dip(x, y, n, s, **up)
    b.dip(1550, 210, 16, "898-5-R220", 0, kind="greyblue")
    b.dip(565, 427, 16, "898-1-R2K", 0, kind="white")
    b.dip(1008, 232, 40, "D765AC")
    b.bit("osc", 185, 255)
    b.many("tant", [(255, 205), (372, 295), (622, 195), (1252, 262), (1620, 248), (245, 410), (380, 385), (635, 377), (888, 365), (1140, 360),
                    (247, 560), (387, 705), (537, 605), (673, 600), (892, 595), (1152, 585), (88, 648)], 90)  # fmt: skip
    b.many("tantbig", [(1088, 738), (1615, 715)])
    b.many("resistor", [(225, 775), (225, 815), (410, 787), (410, 808)], 0, col="teal")
    b.bit("resistor", 1692, 235, 90)
    b.bit("jumper", 92, 203)
    return b


def async_card():
    b = Board(
        "async",
        132.0,
        107.0,
        [(325, 115, 0, 107), (1418, 120, 132, 107), (1430, 955, 132, 8.5), (265, 950, 0, 8.5)],
        (113.0, 31, 8.5),
    )
    up = {"turn": 0}
    for x, y, n, s in ((378, 415, 14, "74LS00N"), (612, 345, 40, "INS8250N-B"), (965, 180, 8, "uA75150TC"), (965, 285, 8, "uA75150TC"), (1145, 222, 16, "SN75154N"),
                       (782, 440, 14, "74LS125APC"), (960, 440, 14, "7406N"), (1142, 455, 16, "SN75154N"), (365, 665, 20, "74LS245N"), (563, 700, 14, "74LS30PC"),
                       (770, 700, 14, "SN74LS04N"), (958, 668, 8, "6N136")):  # fmt: skip
        b.dip(x, y, n, s, **up)
    b.dip(785, 222, 16, "10ALS2S2", 0, kind="yellow")
    b.dip(1243, 195, 8, "", 0, kind="empty")
    b.dip(1143, 712, 16, "", 0, kind="empty")
    b.bit("osc", 385, 208)
    b.many("tantbig", [(522, 162), (912, 162), (1213, 800)])
    b.many("tant", [(1072, 172), (1068, 300), (700, 402), (512, 635), (672, 748)], 90)
    b.many("resistor", [(1047, 572), (1047, 600)], 0, col="teal")
    b.bit("resistor", 877, 675, 90)
    b.bit("jumper", 1040, 500)
    return b


def tandon():
    """Board on top of the diskette drive. a runs to the rear, h to the left of the machine."""
    b = Board("tandon", 143.0, 131.0, [(295, 437, 0, 131), (838, 437, 143, 131), (828, 940, 143, 0), (255, 940, 0, 0)])
    for x, y, n, s in ((525, 505, 14, "DM74LS74N"), (595, 510, 14, "DM74LS00N"), (664, 498, 14, "7438N"), (350, 558, 14, "UA733CN"), (446, 595, 14, "7414N"),
                       (521, 593, 14, "74LS20N"), (735, 585, 14, "SN7438N"), (441, 683, 14, "7407N"), (517, 681, 14, "MC3470P"), (588, 682, 14, "7404N"),
                       (659, 682, 14, "7402N"), (341, 702, 14, "LM339CN"), (437, 758, 14, "7406N"), (656, 758, 14, "SN74LS123N"), (727, 856, 14, "SN7438N"),
                       (451, 515, 8, ""), (589, 571, 8, ""), (660, 556, 8, ""), (511, 765, 8, "")):  # fmt: skip
        b.dip(x, y, n, s, 0)
    b.dip(727, 750, 16, "898-3-R150", 0, kind="blue")
    b.dip(654, 852, 14, "", 0, kind="empty")
    b.many(
        "transistor",
        [(516, 816), (560, 805), (375, 848), (415, 850), (497, 868), (382, 918), (580, 888), (617, 885), (540, 888)],
    )
    b.many(
        "resistor",
        [(330, 790 + 11.4 * i) for i in range(10)]
        + [(388, 820 + 11 * i) for i in range(8)]
        + [(456, 805 + 11 * i) for i in range(10)],
        0,
    )
    b.many(
        "resistor",
        [
            (302, 757),
            (302, 768),
            (302, 779),
            (366, 757),
            (366, 768),
            (366, 779),
            (316, 605),
            (316, 617),
            (436, 475),
            (540, 907),
            (600, 907),
        ],
        0,
    )
    b.many(
        "resistor",
        [(526 + 10.2 * i, 845) for i in range(11)]
        + [(700 + 12 * i, 650) for i in range(7)]
        + [(306, 555), (300, 680), (316, 682), (398, 680), (420, 675), (470, 675)],
        90,
    )
    b.many(
        "resistor",
        [
            (608, 620),
            (620, 620),
            (632, 620),
            (545, 620),
            (570, 620),
            (687, 570),
            (698, 570),
            (763, 590),
            (598, 782),
            (609, 782),
            (685, 705),
            (696, 705),
            (545, 765),
            (582, 745),
            (685, 845),
        ],
        90,
    )
    b.many("tant", [(335, 507), (378, 505), (383, 558), (383, 582), (383, 612), (571, 525), (621, 515), (555, 572), (478, 605), (692, 618), (735, 518), (755, 482), (308, 710), (375, 738),
                    (416, 780), (488, 680), (537, 660), (535, 712), (500, 722), (692, 768), (625, 755), (625, 798), (578, 798), (688, 860)])  # fmt: skip
    b.many(
        "tantblue",
        [
            (383, 467),
            (480, 478),
            (552, 473),
            (697, 478),
            (714, 473),
            (718, 512),
            (613, 565),
            (317, 570),
            (325, 642),
            (340, 648),
            (363, 641),
            (610, 661),
            (608, 701),
            (296, 740),
            (283, 798),
        ],
    )
    b.bit("brownr", 470, 748, 90)
    return b


def boards():
    return {b.name: b for b in (system_board(), cga(), xebec(), diskette_adapter(), async_card(), tandon())}
