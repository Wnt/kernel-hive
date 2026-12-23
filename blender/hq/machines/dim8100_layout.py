"""Where everything sits inside the Dell Dimension 8100: plain data, millimetres in the tower frame of dim8100_case.

The system board is read off one photograph from straight above (PW-B, 640 x 435 px): places are kept in its pixels.
Scale from the PCI connectors (84.84 mm long, 20.32 mm apart): 0.64 mm a pixel. The photo's left edge is the lower edge
of the board in the tower and its upper edge the rear one. `Main.a` stretches the 45 px between graphics slot and network
socket by 3.7 mm, because the closed model has its card slots that much lower than the board puts them.
The two cards are read off video frames squared by their contact edges. Sources: dim8100.sources.md, "Inside".
"""

import random

BOARD_X = 86.0  # component side of the system board; it looks to -X, the open side
CARD_X = 79.0  # lower edge of a card's contacts
CARD_Y = 390.0  # rear edge of a card
CARD_DZ = 6.6  # component side of a card above the middle of its bracket
FAN_Y = (386.0, 411.0)


class Board:
    """w, h in mm; items stand on the board, `print` is only drawn on it."""

    def __init__(self, name, w, h, mm, scale):
        self.name, self.w, self.h, self.mm, self.scale = name, w, h, mm, scale
        self.items, self.small, self.prints = [], [], []

    def box(self, x, y, w, d, z, col="chip", text=None, legs="", turn=0, lift=0.0):
        a, h = self.mm(x, y)
        s = self.scale
        self.items.append(
            dict(kind="box", a=a, h=h, w=w * s, d=d * s, z=z, col=col, text=text, legs=legs, turn=turn, lift=lift)
        )

    def can(self, x, y, dia, z, col, top="captop"):
        a, h = self.mm(x, y)
        self.items.append(dict(kind="can", a=a, h=h, w=dia, d=dia, z=z, col=col, top=top))

    def part(self, kind, x, y, w, d, **kw):
        a, h = self.mm(x, y)
        self.items.append(dict(kind=kind, a=a, h=h, w=w * self.scale, d=d * self.scale, z=0, **kw))

    def ink(self, kind, x, y, w=0, d=0, **kw):
        a, h = self.mm(x, y)
        self.prints.append(dict(kind=kind, a=a, h=h, w=w * self.scale, d=d * self.scale, **kw))

    def free(self, a, h, m=0.6):
        return not any(
            abs(a - i["a"]) < max(i["w"], i["d"] if i.get("turn") else 0) / 2 + m
            and abs(h - i["h"]) < max(i["d"], i["w"] if i.get("turn") else 0) / 2 + m
            for i in self.items
        )

    def scatter(self, x0, y0, x1, y1, n, seed):
        """Small surface-mounted parts in rows, as thick as in the photo; every few of them stands out in the round."""
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            a, h = self.mm(x, y)
            a, h = round(a / 1.7) * 1.7, round(h / 1.7) * 1.7
            t = r.random() < 0.5
            if self.free(a, h) and not any(abs(a - p[0]) < 1.6 and abs(h - p[1]) < 1.6 for p in self.small[-160:]):
                self.small.append((a, h, t, r.choice(("tan", "tan", "res", "res", "res", "pad")), r.random() < 0.3))


# fmt: off
def main_a(x):
    """Pixel across the photo -> z in the tower."""
    if x <= 225:
        return 38.0 + (x - 67.9) * 0.6395
    if x <= 270:
        return 138.5 + (x - 225) * 0.7533
    return 172.4 + (x - 270) * 0.65


Z0 = main_a(38)
Y0 = 163.8
WIDTH, HEIGHT = main_a(600) - Z0, 242.2
STEP = (main_a(252) - Z0, (411 - 62) * 0.6425)  # the corner behind the card slots is cut away

RIMMS = (476, 497, 518, 547)
PCI = (67.9, 98.9, 130.9, 162.6, 194.0)
AGP = (226.5, 215.5)
VRM = (262.5, 178.0)
CPU = (351.0, 168.0)
IDE = ((348, 405.5), (348, 385))
DSKT = (586, 284)
ATX = ((588.5, 101, 8), (581, 181, 12))
BATTERY = (81.7, 381)
MCH = (392.5, 296)


def main():
    b = Board("board", WIDTH, HEIGHT, lambda x, y: (main_a(x) - Z0, (411 - y) * 0.6425), 0.6425)
    for x in PCI:
        b.part("pci", x, 186, 13, 132)
    b.part("agp", *AGP, 13, 118)
    b.part("vrmslot", *VRM, 15, 156)
    for x in RIMMS:
        b.part("rimm", x, 228.5, 11.5, 233)
    b.part("socket", *CPU, 91, 91)
    for y in (102.5, 229):
        b.part("clamp", 354.5, y, 117, 24)
    b.part("mch", *MCH, 53, 53, turn=45)
    for x, y, n in ATX:
        b.part("atx", x, y, 15, 55 if n == 8 else 82, n=n)
    b.part("header", *IDE[0], 92, 17, n=20, col="cream")
    b.part("header", *IDE[1], 92, 17, n=20, col="cream")
    b.part("header", *DSKT, 16, 80, n=17, col="cream", turn=90)
    b.part("header", 234.7, 407, 43, 16, n=8, col="black")
    b.part("battery", *BATTERY, 34, 34)
    b.can(80, 345.5, 12.2, 8.5, "black", "black")  # loudspeaker
    # connectors of the rear, behind the faces of the closed model
    b.box(269.5, 50, 27, 36, 26, "steel")
    b.box(315, 46, 20, 27, 15.6, "steel")
    b.box(341, 49, 8, 30, 6, "black")
    b.box(361, 49, 22, 32, 26, "steel")
    b.part("db25", 538, 47, 108, 33)
    # chips
    b.box(178.7, 88.7, 27, 27, 1.6, "chip", ["3Com", "920-ST03", "40-0664"], "")
    b.box(104.7, 81, 13, 22, 2.4, "chip", None, "we")
    b.box(254.5, 353, 37, 37, 1.0, "bga", None)
    b.box(254.5, 353, 25, 25, 1.0, "chip", ["intel"], lift=1.0)
    b.box(181, 341, 20, 20, 3.4, "chip", None, "nsew")
    b.box(181, 341, 14, 15, 0.12, "white", ["ST Micro", "(c) DELL", "1984-", "2000"], lift=3.4)
    b.box(182.5, 285.6, 30, 14, 2.3, "chip", ["i"], "ns")
    b.box(522, 371, 21, 33, 2.0, "chip", ["SMSC"], "nsew")
    for x, y, w, d, legs in ((240, 79, 7, 7, ""), (230, 92.5, 8, 10, "we"), (232.5, 112, 10, 11, "we"), (230.5, 127, 9, 9, "we"), (124.5, 106, 9, 9, "ns"),
                             (477.5, 104, 10, 13, "we"), (533.7, 84.5, 14, 8, "ns"), (440.7, 170, 11, 8, "ns"), (454, 199, 8, 8, "ns"), (557, 207.5, 8, 10, "we"),
                             (500, 108, 8, 7, "ns"), (531.7, 107, 8, 7, "ns"), (434.5, 350, 9, 9, "we"), (456, 342, 9, 9, "we"), (483, 354, 6, 13, "we"),
                             (552.5, 352, 6, 13, "we"), (478.7, 391, 8, 8, "nsew"), (112.5, 366, 8, 8, "nsew"), (124.5, 377.5, 8, 8, "nsew"), (139, 366, 8, 8, "nsew"),
                             (162, 377.5, 8, 8, "nsew"), (182.5, 392.5, 8, 8, "nsew"), (118, 348, 8, 8, "nsew"), (213.7, 371, 6, 10, "we"), (260, 389, 10, 7, "ns"),
                             (250, 270, 9, 9, "ns"), (250, 283, 9, 9, "ns"), (103, 106, 9, 9, ""), (460, 338, 7, 7, "")):
        b.box(x, y, w, d, 1.7, "chip", None, legs)
    b.box(205, 286, 7, 17, 3.6, "crystal")
    for x, y, w, d in ((570.5, 96, 6, 14), (533.7, 263.7, 7, 13), (567.5, 268, 12, 7), (568.7, 328.7, 11, 7), (530.7, 338.7, 10, 7), (554.5, 398.7, 4, 8), (293.7, 47, 7, 12), (293.7, 62, 7, 10)):
        b.box(x, y, w, d, 2.8, "tantal")
    for y in (212, 232):
        b.part("coil", 456.7, y, 19, 17)
    # capacitors: purple ones at the processor's supply, big ones behind the rear connectors
    for x, y in ((277, 155.7), (287.5, 166), (277, 174), (277, 188.7), (276.5, 202), (288.5, 209.5), (277.2, 221.5), (277.5, 236), (290.7, 248.7), (423, 207.5)):
        b.can(x, y, 7.6, 12, "purple")
    for x, y in ((278, 83.7), (303.7, 74), (323, 70.5)):
        b.can(x, y, 12.5, 20, "browncap")
    for x, y, d in ((460.5, 180, 10), (565.4, 230.5, 12.5), (451, 255, 11), (415, 355.5, 11), (298, 265, 8), (73, 109, 6)):
        b.can(x, y, d, 13 if d > 8 else 7, "cap")
    b.can(332.5, 357.5, 7.6, 4, "crystal", "captop")
    for x, y in ((61.5, 84), (246.5, 151), (148.7, 262), (55, 381), (441.7, 398), (585, 398), (460, 122), (570, 122)):
        b.part("clip", x, y, 9, 27)
    # drawn only: empty places, bare pads, words
    for x, y, r in ((53.7, 290, 9), (53.7, 326.7, 9), (84.5, 262, 9), (84.5, 280, 9), (84.5, 299, 9), (116.7, 261, 7), (116.7, 279.5, 7), (305.7, 250, 8), (325, 250, 8),
                    (382.5, 58.7, 7), (383, 74, 7), (405.5, 72.5, 7), (460.7, 164, 8), (389, 363, 10), (530.7, 326, 6)):
        b.ink("ring", x, y, 2 * r, 2 * r)
    for x, y, w, d in ((56, 308, 17, 17), (90, 319, 17, 17), (425, 90, 9, 9), (298, 128, 6, 6), (440, 113, 1, 1)):
        b.ink("pad", x, y, w, d)
    b.ink("pads", 442.5, 115, 12, 42, n=12)
    b.ink("holes", 415.5, 42.5, 58, 12, n=17)
    b.ink("dell", 326.5, 315, 44, 12)
    b.ink("barcode", 303, 279, 80, 9)
    b.ink("barcode", 290.5, 291, 38, 10)
    for x, y, s, mm in ((326, 325, "(c) 2000", 1.5), (326, 329.5, "DELL COMPUTER CORP.", 1.3), (82, 403.5, "BATTERY  POSITIVE SIDE UP", 1.7), (150, 401, "SSC OFF   INTRUDER", 1.4),
                        (536, 112, "RIMM", 1.4), (537, 205, "RIMM SOCKETS", 1.4), (561, 117, "TAPI", 1.4), (237, 100, "VRM", 1.5), (212, 152, "AGP", 1.5)):
        b.ink("word", x, y, text=s, mm=mm)
    for i, x in enumerate(PCI):
        b.ink("word", x, 116.5, text=f"PCI{5 - i}", mm=1.4)
    for i, x in enumerate(RIMMS):
        b.ink("word", x + 9, 126, text=f"RIMM{i + 1}", mm=1.2)
    for poly in ([(65, 268), (80, 232), (118, 232), (118, 330), (80, 330), (65, 318)], [(268, 98), (300, 98), (300, 118), (420, 118), (420, 212), (300, 212), (296, 262), (260, 300), (236, 300), (236, 285), (262, 262), (268, 160)],
                 [(410, 257), (470, 250), (470, 118), (577, 118), (577, 335), (470, 335), (450, 330)], [(400, 345), (440, 345), (440, 385), (400, 385)]):
        b.prints.append(dict(kind="ground", pts=[b.mm(*p) for p in poly]))
    for x0, y0, x1, y1, n in ((110, 66, 232, 118, 520), (42, 335, 300, 405, 1500), (400, 60, 482, 128, 460), (482, 68, 578, 108, 420), (425, 130, 470, 250, 190), (440, 342, 594, 408, 760),
                              (120, 258, 228, 330, 420), (226, 66, 300, 132, 160), (76, 120, 220, 250, 420), (268, 100, 304, 260, 60), (340, 250, 445, 345, 260), (555, 130, 575, 330, 90),
                              (483, 130, 545, 325, 130), (300, 330, 330, 378, 60), (335, 145, 372, 192, 90), (330, 34, 350, 80, 40), (374, 50, 482, 64, 160), (42, 240, 62, 285, 40)):
        b.scatter(x0, y0, x1, y1, n, x0 * 7 + y0)
    return b


def graphics():
    """GeForce2 MX card of the machine in the video; its television socket is left out, as the rear photo has none."""
    s = 0.1165
    b = Board("geforce", 161.0, 106.0, lambda x, y: ((x - 110) * s, (2290 - y) * s), s)
    b.box(965, 1925, 268, 268, 2.2, "chip", ["nVIDIA", "GeForce2 MX", "TAIWAN"])
    for x, y, w, d, g in ((895, 1585, 160, 110, "we"), (1135, 1592, 160, 110, "we"), (1358, 1802, 110, 165, "ns"), (1355, 2062, 110, 165, "ns")):
        b.box(x, y, w, d, 1.2, "chip", None, g)
    b.box(455, 1953, 120, 120, 1.8, "chip", None, "nsew")
    b.box(618, 1995, 98, 108, 3.2, "chip", ["SST", "MPF"], "nsew")
    b.part("header", 390, 1437, 270, 58, n=13, col="bare")
    b.can(505, 1575, 8, 9, "capgrey")
    b.can(630, 1472, 5, 6, "capgrey")
    b.box(612, 1600, 92, 80, 4.4, "chip")
    b.box(418, 1557, 60, 50, 3, "chip")
    b.box(740, 1625, 38, 62, 3, "chip")
    for y, x in ((1822, 320), (2105, 455)):
        b.box(x, y, 86, 38, 3.6, "crystal")
    for x, y in ((688, 2130), (716, 2130), (805, 2150), (805, 2172), (550, 2125), (1195, 2170), (1275, 1590), (1380, 1935)):
        b.box(x, y, 26, 34, 1.6, "tan")
    b.ink("label", 708, 1427, 155, 50)
    b.ink("barcode", 1180, 1447, 430, 55)
    b.ink("pads", 490, 1712, 60, 60, n=8)
    b.ink("holes", 210, 1610, 60, 70, n=5)
    for x, y in ((830, 1472), (1318, 1572), (716, 1715), (358, 1770), (1290, 2195), (170, 2195), (1182, 2028)):
        b.ink("hole", x, y, 28, 28, ring=True)
    for x, y in ((220, 1510), (200, 1710), (1448, 1468), (1122, 1778), (1110, 2090), (795, 2070)):
        b.ink("hole", x, y, 30, 30)
    for x0, y0, x1, y1, n in ((235, 1840, 400, 2140, 260), (330, 1470, 470, 1760, 110), (640, 1440, 780, 1500, 24), (800, 1500, 1250, 1512, 18), (800, 1660, 1250, 1680, 20), (1262, 1720, 1290, 1900, 14),
                              (1262, 1960, 1290, 2170, 16), (1430, 1660, 1450, 2170, 26), (870, 2100, 1130, 2175, 50), (700, 1900, 760, 2110, 14), (420, 1810, 620, 1840, 20), (1130, 1840, 1240, 1990, 16)):
        b.scatter(x0, y0, x1, y1, n, x0 + y0)
    b.edge = [(625, 820), (838, 1000), (1018, 1222)]
    b.edge = [((p - 110) * s, (q - 110) * s) for p, q in b.edge]
    b.low, b.gold = 11.0, 9.6
    return b


SB_CAPS = ((485, 268, 34), (553, 265, 34), (630, 285, 22), (673, 290, 22), (750, 280, 22), (715, 325, 20), (783, 318, 22), (830, 275, 22), (887, 278, 20), (928, 270, 20), (345, 360, 20), (342, 412, 20),
           (362, 480, 32), (365, 550, 32), (572, 408, 20), (632, 360, 22), (630, 410, 22), (630, 455, 22), (585, 550, 22), (633, 572, 22), (583, 604, 22), (595, 655, 24), (527, 665, 36), (530, 735, 34),
           (727, 565, 22), (770, 545, 22), (865, 512, 22), (852, 645, 22), (763, 790, 34), (763, 862, 32), (542, 898, 28), (680, 930, 24), (1330, 885, 30), (1378, 312, 24))


def sound():
    """Sound Blaster Live! of the machine in the video."""
    s = 0.1035
    b = Board("sblive", 137.0, 104.0, lambda x, y: ((x - 160) * s, (1080 - y) * s), s)
    b.box(1022, 765, 200, 200, 3.0, "chip", ["CREATIVE", "EMU10K1-JFF", "(c) CREATIVE TECH 97"], "nsew", -90)
    b.box(777, 435, 74, 74, 1.4, "chip", None, "nsew")
    for x, y, w, d, g in ((510, 385, 40, 88, "we"), (512, 520, 40, 42, "we"), (700, 657, 66, 40, "ns"), (1138, 300, 40, 74, "we"), (1008, 492, 40, 55, "we"), (1275, 490, 50, 78, "we"),
                          (1285, 650, 44, 88, "we"), (1285, 745, 44, 50, "we"), (400, 690, 62, 60, ""), (665, 790, 44, 40, "e"), (665, 870, 44, 40, "e")):
        b.box(x, y, w, d, 1.7, "chip", None, g)
    b.box(1003, 405, 104, 44, 3.6, "crystal")
    for x, y, r in SB_CAPS:
        b.can(x, y, r * 2 * s, 5.4 if r < 30 else 7, "bluecap")
    for x, w, d, c in ((437, 215, 90, "white"), (620, 118, 110, "wgreen"), (752, 118, 110, "black"), (920, 118, 120, "white"), (1108, 72, 110, "black")):
        b.box(x, 140, w, d, 8.5, c)
    b.part("header", 1435, 490, 44, 370, n=20, col="bare", turn=90)
    b.part("header", 1452, 790, 44, 120, n=6, col="bare", turn=90)
    b.ink("creative", 1318, 165, 205, 170)
    for x, y, t, mm in ((720, 995, "(c) COPYRIGHT CREATIVE TECHNOLOGY LTD 2000", 1.3), (1065, 982, "ASSEMBLED IN SINGAPORE", 1.1), (1110, 50 + 45, "CD_SPDIF", 1.2)):
        b.ink("word", x, y, text=t, mm=mm)
    for x0, y0, x1, y1, n in ((300, 220, 480, 960, 210), (500, 440, 720, 640, 60), (640, 330, 900, 620, 90), (800, 620, 900, 900, 50), (1080, 220, 1400, 560, 150), (1160, 600, 1400, 860, 90), (900, 540, 1130, 640, 40),
                              (900, 890, 1130, 950, 20)):
        b.scatter(x0, y0, x1, y1, n, x0 + y0)
    b.edge = [((p - 160) * s, (q - 160) * s) for p, q in ((553, 1175), (1200, 1345))]
    b.low, b.gold = 9.6, 8.2
    return b


def modem():
    """No photo shows this card's face: only its bracket and its lower edge. Plain on purpose."""
    b = Board("modem", 122.0, 80.0, lambda x, y: (x, y), 1.0)
    b.box(64, 42, 20, 20, 1.6, "chip", None, "nsew")
    b.box(92, 46, 14, 9, 2.4, "chip", None, "ns")
    b.box(8, 68.3, 17, 25, 11.6, "black")
    b.box(36, 60, 12, 14, 11, "black")
    b.box(33, 22, 16, 8, 8, "white")
    b.can(50, 22, 6.3, 8, "cap")
    b.box(94, 28, 11, 4.5, 3.6, "crystal")
    b.scatter(22, 14, 114, 66, 150, 5)
    b.edge = [(40.5, 105.0), (107.5, 122.0)]
    b.low, b.gold = 9.6, 8.2
    return b


def boards():
    return [main(), graphics(), sound(), modem()]


# --- sheet metal, all in tower millimetres -----------------------------------------------------
PSU_BOX = (-90.0, -4.0, 271.0, 410.4, 276.0, 428.0)  # x0 x1 y0 y1 z0 z1
PSU_PLATE = (198.0, 410.0, 272.0, 438.4)  # y0 y1 z0 z1
CAGE = (10.0, 138.0, 248.0, 436.0)
HANGER = (10.0, 145.0, 150.0, 247.0)
DISK = (-79.0, 22.6, 12.0, 159.0, 157.5, 183.6)  # x0 x1 y0 y1 z0 z1
# outline of the graphics card's brace, y and z of its upper edge, from the photo of the open side (AT-S)
BRACE = [(401, 156), (222, 156), (184, 127), (47, 127)]
DUCT = [(384, -66), (350, -70), (318, -68), (292, -58), (276, -40), (270, -18), (270, 18)]  # seen from above: y, x of its outer wall
DUCT_Z = (167.0, 262.0)
# fmt: on
