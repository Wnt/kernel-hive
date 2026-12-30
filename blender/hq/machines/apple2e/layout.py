"""Where every part sits on the circuit boards inside the Apple IIe. No Blender, no Pillow: the artwork and the
model both read this table, so a chip always stands on its own printed pads.

Places are read off one photograph a board and turned into millimetres by `Board.mm` from four points. For the main
board the photo was squared up on ten points the closed model has too: the board's four rear screws and six
stand-offs, seen from below. Millimetres: a to the right, h to the rear (cards: a to the rear, h up) from the lower
left corner. Which photo: sources.md, "Inside".
"""

from machines.ibm5160 import layout as ibm5160_layout

# main board in the case frame of case.py: left edge, front edge, component side
BX, BY, BZ = -65.5, 144.0, 13.6
SLOT_H, SLOT_LEN, SLOT_TALL = 241.75, 75.0, 12.6  # middle of the seven slots, their body
TIP = BZ + 4.4  # lower edge of the contacts of a card in its slot
SKIRT = 8.6  # a card's body begins this much above the tip
CONTACT = 417.5  # case y of the rear end of the contacts in slots 1 to 7
AUX = (31.0, 102.3)  # middle of the auxiliary connector


def slot_a(n):
    return 47.7 + 19.05 * (n - 1)


class Board(ibm5160_layout.Board):
    def dip(self, x, y, pins, label="", turn=180, wide=None, kind="chip", socket=False, part=None):
        """turn 180: the notch points to the front. part: the open machine takes this chip out on its own."""
        super().dip(x, y, pins, label, turn, wide, kind, socket)
        if part:
            self.part[self.dips[-1][:2]] = part

    def __init__(self, *args):
        super().__init__(*args)
        self.part = {}


def main_board():
    b = Board(
        "main",
        237.0,
        292.0,
        [(10, 10, 8.95, 274.46), (230, 10, 229.79, 274.57), (230, 270, 224.85, 10.24), (10, 270, 14.09, 11.06)],
    )
    for x, y, n, s in ((13.6, 115.1, 20, "SN74LS244N"), (32.3, 115.1, 20, "SN74LS245N"), (51.3, 115.1, 20, "SN74LS244N"), (108.1, 118.4, 14, "SN74LS02N"),
                       (108.1, 147, 14, "SN74LS10N"), (140.6, 119.1, 14, "SN74S02N"), (195, 144.6, 16, "SN74LS251N"), (13.6, 144.4, 16, "74F109N"),
                       (13.6, 204.4, 14, "SN74LS125N"), (50.9, 174.6, 20, "74LS374N"), (102.7, 259.1, 16, "74166N")):  # fmt: skip
        b.dip(x, y, n, s)
    b.dip(13.6, 173.9, 20, "HAL16L8", socket=True)
    b.dip(171.7, 139.9, 24, "74LS154N")
    b.dip(81.3, 130.3, 40, "65C02|G65SC02P-2", socket=True, part="cpu")
    b.dip(81.3, 186.3, 40, "344-0010-B|(c) Apple 82", socket=True, part="mmu")
    b.dip(111.7, 186.3, 40, "344-0020-A|(c) Apple 82", socket=True, part="iou")
    b.dip(140, 194.9, 28, "342-0304-A|(c) APPLE 84|CD", socket=True, part="rom")
    b.dip(170.6, 194.9, 28, "342-0303-A|(c) APPLE 84|EF", socket=True, part="rom")
    b.dip(198.9, 196.3, 24, "342-0132-B|(c) APPLE 82", socket=True, part="keyboard")
    b.dip(227.7, 186.3, 40, "AY-5-3600", socket=True, part="keyboard")
    b.dip(79.6, 253.9, 28, "342-0265-A|(c) APPLE 84", socket=True, part="video")
    for i in range(8):
        b.dip(118.9 + 12.6 * i, 259.4, 16, "@4264", socket=True, part="ram")
    # small parts; axial ones lie along a (turn 0) or along h (90)
    b.many("yellow", [(13.6, 132.3), (32.3, 132.6), (51.7, 132.9), (108.1, 132.9), (140.6, 132.6), (13.6, 158.4), (81.3, 158.9), (108.1, 158.4), (169.6, 159.1),
                      (193.9, 158.9), (13.6, 190.9), (50.9, 191.3), (13.6, 215.6), (81.3, 215.6), (110.3, 215.9), (140.3, 215.3), (169.6, 215.3), (197.7, 215.3),
                      (225.5, 214.5), (197.4, 177.3), (79.6, 272.9), (102.7, 272.9), (131, 272.9), (156, 272.9), (181, 272.9), (206, 272.9), (117.4, 245.7),
                      (143.1, 246), (168.1, 246), (193.1, 246), (206, 246), (25, 255.3), (25, 258.9), (49.1, 266.7), (36.4, 21.3), (36.4, 26.7), (36.4, 31.3),
                      (182.7, 22.7), (182.7, 74.9), (198.9, 77.3)])  # fmt: skip
    for i in range(7):
        b.bits.append(("yellow", slot_a(i + 1), SLOT_H - 41.2, 0, {}))
    b.many("yellow", [(56 + 18.9 * i, y) for i in range(6) for y in (34.5, 47)], 90)
    b.many("resistor", [(13.6, 220), (13.6, 223.9), (13.6, 227.3), (46, 148.9), (25, 248.1), (25, 251.7), (25, 262.7), (25, 266.3), (49.1, 263.1), (128.9, 242.7),
                        (169.6, 165.3), (14.9, 14.9), (34.6, 60.6), (34.6, 42.7), (197.7, 18.4), (197.7, 26.3), (197.7, 29.9), (197.7, 38), (197.7, 48.9),
                        (213.6, 27), (213.6, 54.1), (213.6, 65.3), (213.6, 69.1), (213.6, 76.3), (213.6, 79.1), (230.3, 45.1), (230.3, 49.9),
                        (227.7, 247.8), (227.7, 251.9), (227.7, 256.2), (227.7, 260.4)])  # fmt: skip
    b.many("resistor", [(183.1, y) for y in (30.3, 33.7, 38, 41.6, 45.1, 49.1, 53)])
    b.many(
        "black",
        [
            (18.6, 17.7),
            (18.6, 22),
            (18.6, 26.3),
            (18.6, 30.4),
            (217.9, 21),
            (129.6, 149.6),
            (38.9, 137),
            (48.9, 271.6),
            (225.2, 226.8),
        ],
    )
    b.many("disc", [(30.7, 34.4), (37.7, 34.4), (31.7, 47.7), (38.6, 49.9), (213.6, 31.4)])
    b.many("orange", [(218.1, 58.1), (218.1, 61.4), (218.1, 72), (228.1, 81.3)])
    b.bit("mica", 213.6, 39.9)
    b.bit("coil", 213.6, 49.1)
    b.bit("power", 39, 5.0)
    b.bit("ferrite", 14.6, 68.4)
    b.many("ferrite", [(12.4, 79), (18, 79)], 90)
    b.many("transistor", [(226, 38.4), (232.4, 38.4), (35.7, 248.4), (35.7, 264.1), (222.7, 244.6)])
    b.many("led", [(32.9, 13.4), (231.3, 5.5)])
    b.bit("crystal", 43.6, 255.6)
    for x, y in ((92.4, 142.7), (182.1, 142), (61, 256.3)):
        b.bit("sip", x, y, 90)
    b.dip(184, 64.1, 8, "MM741CN")
    b.dip(198.9, 63.4, 16, "NE558N")
    b.bit("game", 228.6, 62.4)
    b.bit("header", 208.4, 137.7, 90, n=11, col="redbrown")
    b.bit("header", 233.9, 26.3, 90, n=4, col="redbrown")
    b.bit("keys", 230, 132, 90)
    b.bit("plug", 15, 52, 90)
    b.bit("speaker", 231.5, 268.9)
    return b


# white print of the main board: r1 x, y, words, height of the capitals, turn
PRINT = [(208, 98, "X1 X2 X3 X4 X5", 1.8, 0), (156.7, 112, "X7", 1.8, 0), (32, 101, "LS245", 1.7, 0), (13.6, 101, "LS244", 1.7, 0), (51, 101, "LS244", 1.7, 0),
         (140, 105.5, "S02", 1.7, 0), (193, 131, "LS251", 1.7, 0), (22.5, 142, "S109", 1.5, 90), (21.8, 173, "HAL", 1.7, 90), (22, 204, "LS125", 1.7, 90),
         (38, 178, "AUX. CONNECTOR", 1.9, 90), (203, 150, "NUMERIC KEY PAD", 1.7, -90), (222.5, 137, "KEYBOARD", 1.7, -90), (81, 219, "MMU", 1.8, 0),
         (81, 222.5, "344-0010", 1.8, 0), (112, 219, "IOU", 1.8, 0), (112, 222.5, "344-0020", 1.8, 0), (79, 231.5, "VIDEO ROM", 1.7, 0), (79, 234.4, "342-0265", 1.7, 0),
         (140, 173.8, "CD ROM", 1.7, 0), (171, 173.8, "EF ROM", 1.7, 0), (196, 175.4, "KEYBOARD ROM", 1.7, 0), (218, 159.5, "AY3600", 1.7, 0), (102, 245.6, "LS166", 1.7, 0),
         (164, 241.8, "RAM", 1.6, 0), (71.5, 257, "RP3", 1.7, -90), (98.6, 147, "RP1", 1.7, -90), (27, 91, "L6", 1.7, 90), (228, 273, "J18", 1.7, 0),
         (181, 9.4, "J9    J10", 1.6, 0), (181, 12.4, "IN    OUT", 1.6, 0), (181, 15.4, "CASSETTE", 1.6, 0), (201, 15, "VIDEO JACK", 1.6, 0), (155, 11, "J8", 1.7, 0),
         (155, 8, "PADDLE", 1.6, 0), (224, 14, "CR2", 1.6, 0), (28.5, 15.7, "CR1", 1.6, 0), (32, 9, "POWER    ON", 1.6, 0), (23, 6.6, "R16", 1.6, 0),
         (237, 60, "GAME I/O", 1.7, -90), (237, 34, "MODULATOR", 1.7, -90), (184, 78.5, "MM741", 1.6, 0), (198, 81.5, "NE558", 1.6, 0),
         (4.4, 32, "C17 C15 C12 C9", 1.6, 90), (4.8, 218, "R29 R28 C63", 1.6, 90), (96, 22, "26", 1.9, 0), (112.5, 22, "25", 1.9, 0),
         (96, 81.6, "50", 1.9, 0), (112.5, 81.6, "1", 1.9, 0), (36, -3.2, "APPLE IIe", 3.4, 0), (36, 1.0, "(c) 1982", 2.4, 0),
         (104, 1.5, "607-0164", 1.9, 0)]  # fmt: skip
HOLES = [
    (12.1, 281),
    (74.4, 281),
    (133.6, 281),
    (215.9, 281),
    (33.4, 191.9),
    (99.5, 183.6),
    (159.6, 183.8),
    (9, 16.4),
    (152.6, 56.9),
    (214.2, 15),
]


def card(name, w, h, frame, a1, n):
    return Board(name, w, h, frame, (a1, n, SKIRT))


def disk_card():
    b = card(
        "disk",
        113.0,
        80.5,
        [(180, 708, 0, 8.5), (1228, 655, 103.2, 8.5), (1310, 0, 113, 77.5), (150, 0, 0, 78)],
        103.2,
        25,
    )
    for x, y, n, s, kind in ((570, 105, 16, "HD74LS174P", "chip"), (600, 265, 20, "341-0028|(c) APPLE 78", "grey"), (610, 425, 20, "SN74LS323N", "chip"),
                             (610, 583, 20, "341-0027-00|Apple 1979", "tag"), (880, 95, 14, "SN74LS132N", "chip"), (880, 250, 14, "HD74LS05P", "chip"),
                             (890, 412, 16, "9334PC", "chip"), (885, 568, 14, "NE556N", "chip")):  # fmt: skip
        b.dip(x, y, n, s, 90, kind=kind, socket=n == 20)
    b.bit("bluecan", 283, 200, 90)
    b.many("resistor", [(485, 187), (885, 175), (885, 633)])
    b.many("resistor", [(367, 260), (370, 430), (377, 570), (980, 165)], 90)
    b.many("transistor", [(410, 245), (415, 443), (320, 620)], 90)
    b.bit("orange", 290, 365, size=(5.3, 3.4, 3.0))
    b.bit("orange", 255, 680, size=(5.0, 1.9, 3.0))
    b.bit("orange", 994, 557, 90, size=(3.4, 1.4, 4.4))
    b.bit("orange", 1010, 612, 90, size=(3.4, 1.4, 4.4))
    for y in (120, 490):
        b.bit("drive", 1135, y)
    return b


def mouse_card():
    b = card(
        "mouse",
        180.0,
        74.5,
        [(127, 600, 0, 74.5), (1187, 355, 180, 74.5), (1313, 725, 180, 8.6), (205, 998, 0, 8.6)],
        174.4,
        25,
    )
    for x, y, n, s in ((690, 530, 20, "342-0268-A|(c) APPLE 1983"), (1030, 475, 40, "MC6821P"), (715, 745, 28, "342-0285-A|(c) APPLE 83"), (932, 672, 20, "DM74LS245N"),
                       (1148, 640, 24, "342-0270-C|(c) APPLE 83"), (498, 822, 14, "DM74LS74AN")):  # fmt: skip
        b.dip(x, y, n, s, 90, socket=n in (28, 24))
    b.many("resistor", [(1125, 525), (1130, 548), (1130, 569)])
    b.many("resistor", [(568, 580), (803, 525), (828, 520), (853, 513), (568, 790)], 90)
    b.many("yellow", [(594, 567), (525, 690), (834, 692), (857, 780), (587, 779), (1027, 642), (1184, 440)], 90)
    b.many("yellow", [(1092, 756), (1165, 737), (1255, 700)])
    b.bit("plug10", 488, 705, 90)
    return b


def memory_card():
    b = card(
        "memory",
        128.0,
        74.5,
        [(85, 545, 0, 8.6), (890, 850, 128, 8.6), (1235, 520, 128, 74.5), (414, 106, 0, 74.5)],
        81.2,
        30,
    )
    for i in range(8):
        b.dip(468 + 79.5 * i, 332 + 34 * i, 16, "@4264", 0, socket=True)
    b.dip(352, 475, 20, "HAL16L8", 90, socket=True)
    b.dip(540, 555, 16, "BECKMAN|898-3-R100", 90, kind="tan", socket=True)
    b.dip(728, 640, 20, "SN74LS374N", 90, socket=True)
    b.many("resistor", [(375, 290), (345, 330)])
    b.many("green", [(410, 402), (490, 437), (570, 470), (650, 508), (728, 543), (795, 577), (872, 603), (942, 634)])
    b.many("green", [(245, 430), (628, 587)], 90)
    b.bit("jumper", 172, 495)
    return b


def boards():
    return {b.name: b for b in (main_board(), disk_card(), mouse_card(), memory_card())}


CARD_AT = {
    "disk": (slot_a(6) + BX, CONTACT - 103.2),
    "mouse": (slot_a(4) + BX, CONTACT - 174.4),
    "memory": (AUX[0] + BX, BY + AUX[1] + 38.1 - 81.2),
}


def outline(b):
    """Edge of a card: body, contacts below it, the memory card's cut corner."""
    a1, n, low = b.edge
    a0 = a1 - n * 2.54
    pts = [(0, low), (a0, low), (a0, 0.7), (a0 + 0.7, 0), (a1 - 0.7, 0), (a1, 0.7), (a1, low), (b.w, low), (b.w, b.h)]
    return [*pts, (30, b.h), (0, b.h - 12)] if b.name == "memory" else [*pts, (0, b.h)]
