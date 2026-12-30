"""Where everything sits inside the Power Mac G5 (June 2004, two air-cooled processors).

The board is read off a square photo of the emptied machine: `on` turns its pixels into the machine's frame. The scale rests on
the length of the DIMM and PCI-X sockets, and the card slots then fall within 3 mm of the openings in Apple's drawing of the
rear. What stands nearer the open side is read off a second square photo from the panel's two openings, whose height is
known. Good to about 3 mm. Depths (from the board to the open side) are ESTIMATED from standard sizes and Apple's take-apart
photos.

Everything is built looking into the open side: x from the front of the machine to its rear, y up from the desk, z towards the
viewer. That is the machine's own frame turned round once (x, y, z here = y, z, x there), so all numbers are the machine's.
"""

from machines.indy.layout import Board
from machines.fuel.layout import scatter


def on(px, py):
    return (px - 983) / 2.58, 331 - (py - 545) / 2.55


ORG = (432.2, 417.0)  # corner of the board in the photo
FACE = -79.0  # depth of the board's upper face
MAIN = Board((415.0, 266.2), (*on(*ORG), FACE))
STEP = (11.0, 155.0)  # its front edge steps back by 11 below this height


def page(px, py):
    return (px - ORG[0]) / 2.58, (py - ORG[1]) / 2.55


def _p(px, py, w, h, tall, kind, rot, *lines):
    return (*page(px, py), w, h, tall, kind, rot, lines)


PARTS = [
    *[_p(x, y, 6.6, 6, 2.3, "so:v", 0) for x, y in ((476, 846.7), (499.3, 846.7), (477.3, 876.7), (502.7, 876.7))],
    *[_p(941.7, y, 5.4, 3, 2, "so:h", 0) for y in (1008.3, 1020, 1031.7)],
    _p(576.7, 1055, 8, 4.4, 2.6, "box:tin", 0), _p(692, 1063.3, 5.8, 5.8, 3, "box:pale", 0), _p(882, 758.3, 7.8, 11.4, 6, "box:black", 0),
    _p(493.3, 596.7, 14, 13, 2.2, "qfp", 0, "Agere", "?"), _p(598, 447, 6, 5, 2, "so:v", 0), _p(813.3, 456.7, 6.6, 6, 2.3, "so:h", 0), _p(882, 478.3, 6.6, 6, 2.3, "so:h", 0),
    _p(757, 503.3, 5, 4, 2, "box:black", 0), _p(745, 600, 9, 7, 1.8, "ssop:v", 0, "?"), _p(723, 532, 7, 6, 2, "box:black", 0),
    _p(1443.3, 965, 14, 14, 2.4, "qfp", 0, "?"), _p(1420, 763.3, 8, 7.4, 2, "qfp", 0, "?"), _p(1413.3, 991.7, 6, 6, 3, "box:tant", 0), _p(1016, 903.3, 3.4, 6, 2, "so:h", 0),
    _p(1455, 562, 7, 5, 1.8, "ssop:v", 0, "?"), _p(1466, 475, 7, 6, 1.8, "ssop:v", 0, "?"), _p(1482, 452, 6, 5, 2, "box:black", 0), _p(1065, 431, 7, 6, 1.8, "so:h", 0),
    _p(1470, 745, 9, 8, 2, "ssop:v", 0, "?"), _p(1187, 903, 5, 5, 1.8, "ssop:v", 0), _p(1105, 1000, 6, 5, 1.8, "ssop:v", 0), _p(1000, 903, 3, 4, 1.6, "box:black", 0),
    *[_p(x, y, 3.2, 1.8, 1.4, "box:tin", 0) for x, y in ((926, 913), (938, 913), (640, 886), (656, 886), (1104, 1062), (1126, 1066))],
]  # fmt: skip
CHOKE = (765.7, 555, 11.6)  # round one in its square base
COILS = [(533, 869.6, 21.6), (908.3, 1014.6, 21.6)]  # yellow cores wound with three turns of copper: px, py, length
CANS = [(1413.3, 805, 3.3), (1435, 805, 3.3), (1421.7, 826.7, 3.3), (1413.3, 853.3, 3.3), (1435, 853.3, 3.3), (1448.3, 921.7, 3.2), (1386.7, 1018.3, 3.4), (1421.7, 1018.3, 4.7),
        (1461, 774, 2.3), (1475, 813, 2.3), (1448, 815, 2.2), (1455, 860, 2.2), (781.7, 436, 2.7), (786.7, 462.7, 1.8), (744.3, 483.3, 3.1), (1405.7, 475, 3.2), (1434, 475, 3.2), (1464, 489.3, 2.4),
        (1123.3, 587.3, 3.2), (1472.3, 584, 3.2)]  # fmt: skip
BANKS = ([699, 721, 743, 765], [965, 987.3, 1009.3, 1031.7])  # four DIMM sockets each
DIMM_X = (490, 843)
DIMM = (133.4, 30.0)
PCI = [448.3, 505, 560]  # PCI-X
PCI_X = (1095, 1448)
AGP = (1122, 1418, 618)
CELL = (1015, 478.3)  # half-size lithium cell in its holder
MEZZ = [(1036.7, 762), (1036, 983.3)]  # where the processor boards plug in
BELLOWS = (1430, 1070)  # power socket at the foot
POSTS = [
    (1035, 843),
    (1035, 864),
    (1357, 843),
    (1357, 864),
    (936.7, 1070),
    (1034, 1070),
    (1348, 1070),
    (1035, 640),
    (1357, 640),
]
PAD = [
    (1023.3, 555, 21),
    (880, 873, 36),
    (1142, 762, 30),
    (1125, 965, 24),
    (1190, 905, 20),
    (1110, 1040, 18),
    (1187, 1035, 20),
    (656, 800, 16),
    (668, 910, 18),
]  # chips on the other side: points only
HOLES = [(x, y) for x in (843.3, 913.3) for y in (515, 543, 567, 590, 616)]

SHELF = 294.0  # the divider between processors and cards
CARD_Y = 307.0

CARD = Board((168.0, 106.0), (0, 0, 0))  # x from the bracket towards the front, y from the free edge to the fingers
CARD_PARTS = [
    (58, 50, 38, 38, 2.6, "box:chip", 0, ("ATI", "RADEON 9600", "?")), (100, 26, 14, 20, 1.4, "tsop:h", 0, ("?",)), (100, 54, 14, 20, 1.4, "tsop:h", 0, ("?",)), (56, 88, 20, 12, 1.4, "tsop:v", 0, ("?",)),
    (86, 88, 20, 12, 1.4, "tsop:v", 0, ("?",)), (128, 40, 9, 7, 2, "so:v", 0, ("?",)), (134, 60, 12, 12, 3.6, "box:iron", 0, ()), (22, 60, 9, 9, 1.8, "qfp", 0, ("?",)), (150, 30, 8, 6, 2, "so:v", 0, ()),
]  # fmt: skip
CARD_CANS = [
    (12, 9, 3.6),
    (22, 12, 3.4),
    (30, 9, 3.4),
    (38, 13, 3.0),
    (118, 10, 4.2),
    (126, 10, 4.2),
    (138, 12, 3.4),
    (148, 9, 4.0),
    (158, 14, 3.0),
]

CPU = Board((150.0, 88.0), (0, 0, 0))  # seen from below, as it lies on a table
MODEM = Board((56.0, 31.0), (0, 0, 0))


def _busy(parts, more):
    return [q[:4] for q in parts] + more


def points():
    main = [(*page(x, y), 2 * r + 2, 2 * r + 2) for x, y, r in CANS] + [(*page(x, y), 13, n + 2) for x, y, n in COILS]
    main += [(*page(666.5, y), 146, 9) for b in BANKS for y in b] + [(*page(1271.5, y), 142, 10) for y in PCI]
    main += [
        (*page(1270, AGP[2]), 120, 10),
        (*page(*CELL), 37, 18),
        (*page(*BELLOWS), 40, 15),
        (*page(*CHOKE[:2]), 13, 13),
    ]
    main += [(*page(*q), 18, 42) for q in MEZZ] + [(*page(*q), 8, 8) for q in POSTS] + [(3, 215, 16, 112)]
    main += [(*page(x, y), 7, 5) for x, y in HOLES] + [(*page(700, 873), 48, 8), (*page(1180, 690), 200, 30)]
    main += [(*page(x, y), s, s) for x, y, s in PAD]
    return {"g5_main": scatter(MAIN.size, _busy(PARTS, main), 700, 1500, 11), "g5_card": scatter(CARD.size, _busy(CARD_PARTS, [(x, y, 9, 9) for x, y, _ in CARD_CANS] + [(66, 103, 90, 10)]), 240, 500, 13),
            "g5_cpu": scatter(CPU.size, [(30, 44, 26, 50), (125, 44, 50, 88), (80, 44, 34, 34)], 260, 500, 14)}  # fmt: skip
