"""Where everything inside the p5 550Q sits. No Blender, no Pillow: artwork and model both read these tables.

The system board's sockets are read off IBM's plan of it, iphah704, in pixels of an enlarged copy; the scale comes from the five PCI
slots, whose heights the drawing of the rear (iphau721) gives. All its other parts are read off a photo of this machine's own board,
squared up on those sockets. The stand-alone machine is the rack drawer on its side, so the board stands at the right, its parts looking
left. p5550q.sources.md, "Inside", says what is ESTIMATE. Millimetres in the machine's frame, or on a board: a to its right, h upwards,
from its lower left corner.
"""

from machines.es40_layout import Board
from machines.p5550q_kit import REAR
from machines.p5550q_rear import SLOTS

BOARD_X, BOARD_Y, BOARD_Z = 86.0, REAR - 5.0, 34.0  # parts side, rear edge, lower edge of the system board
K = 0.427  # mm to the pixel
PCB = [z + 6.5 for z in SLOTS]  # the parts' side of a card in each slot: it looks down
SHEETS = [z + 11.5 for z in SLOTS[1:]]  # the perforated dividers between the slots
SLOT = (165, 126.0)  # middle of a PCI slot in the plan (pixels) and its length
SLOT_ROWS = (786, 842, 898, 966, 1029)  # C1 to C5
REGULATORS = (460, 623)  # sockets of the 1.2 V regulator cards, C12 (for the upper processor card) and C11
CARD_BOXES = (557, 720)  # the long sockets of the two processor cards, C9 and C8
SUPPLY_PLUGS = (150, 315)
BAYS = (244.0, 176.0)  # upper face of the board of the upper and the lower processor card
COVER_Y = (-70.0, 257.0)  # ends of a processor card's cover
SUPPLY_Y = (-52.0, REAR - 11.0)
FANS = {
    "cpu": (-104.0, 240.0),
    "pci_a": (-104.0, 80.0),
    "pci_b": (-60.0, 80.0),
    "rear": (281.0, 240.0),
}  # y and z of the middle
FAN = 118.0

# --- system board, from the photo ----------------------------------------------------------------------

CANS = [(285, 246), (316, 247), (351, 249), (248, 185), (282, 173), (306, 188), (329, 174), (353, 189), (447, 333), (447, 308),
        (447, 283), (471, 283), (447, 256), (447, 230), (447, 170), (446, 36)]  # fmt: skip
VIOLET = [(216, 240), (233, 240), (250, 240), (198, 169), (214, 169), (230, 169), (488, 297), (488, 282), (437, 79), (108, 160), (113, 145)]  # fmt: skip
PADS = [(66, 249), (58, 139), (369, 263), (368, 168), (413, 333), (413, 390), (431, 203), (327, 60), (430, 62), (430, 16)]  # fmt: skip
SCREWS = [(51, 368), (212, 381), (208, 316), (350, 389), (349, 324), (175, 69), (26, 9), (470, 376), (470, 178), (470, 53), (498, 35)]  # fmt: skip
LIDS = [((104, 137), (206, 240)), ((131, 164), (137, 170)), ((208, 244), (19, 53))]  # bare metal lids
DIES = [((154, 180), (210, 238)), ((430, 460), (107, 136))]  # a die on a white carrier
SINK = ((207, 249), (72, 112))
FAN_SOCKETS = [(403, 208.6), (362, 39.5), (407, 39.5), (27, 197)]
GX = [(295.5, 40.8), (295.5, 13.0)]
MEZZ = [(144, 172), (184, 217), (22, 48), (59, 95)]  # h of the ivory sockets of the disk backplanes
EDGE = [(310, 373), (62, 147)]  # h of the two plugs at the front edge
SHIELDS = [  # the milky insulating sheets that lie over parts of the board
    [(6, 270), (243, 270), (243, 276), (417, 276), (417, 325), (404, 325), (404, 408), (6, 408)],
    [(6, 2), (320, 2), (320, 62), (316, 68), (316, 128), (298, 128), (298, 123), (174, 123), (163, 112), (6, 112)],
    [(438, 2), (494, 2), (494, 248), (428, 248), (428, 211), (440, 211), (440, 196), (418, 196), (418, 71), (438, 71)],
    [(457, 272), (496, 272), (496, 372), (478, 372), (460, 352), (457, 345)],
]  # fmt: skip


def system():
    b = Board("p5sys", 509.0, 411.0, K, x0=-57, y0=108)
    b.outline = [
        (0, 0),
        (509, 0),
        (509, 249),
        (478, 249),
        (478, 263),
        (509, 263),
        (509, 397),
        (460, 397),
        (460, 411),
        (0, 411),
    ]
    b.holes = [(a, h, 2.2) for a, h in ((14, 403), (495, 7), (504, 390))]
    b.k = (1.0, 1.0, 0.0, 0.0)  # from here on in millimetres
    at = lambda *p: [(a, b.h - h) for a, h in p]  # noqa: E731
    b.put("qfp", at((395, 92), (84, 230)), 19, 19, 2.4)
    b.put("qfp", at((187, 188), (72, 126), (190, 222)), 9, 9, 1.4)
    b.put("tssop", at((372, 94), (38, 230), (31, 164), (408, 117), (268, 134), (122, 178)), 12.4, 6.4, 1.3, 1)
    b.put("tssop", at((22, 150), (150, 186), (196, 148)), 14, 6.2, 1.3)
    b.put("so8", at((347, 103), (372, 80), (400, 68), (410, 74), (178, 132), (40, 178), (52, 214), (24, 236), (112, 192), (120, 250), (426, 220)), 5, 4, 1.7)  # fmt: skip
    b.put("plug", at((174, 150), (62, 172)), 20, 13, 12)
    b.put("plug", at((343, 377), (384, 378)), 26, 6.6, 9)
    b.put("plug", at((16, 128), (420, 372)), 8, 12, 9)
    b.put("coil", at((368, 113), (412, 100), (351, 84), (351, 74), (379, 58), (388, 72), (408, 58), (378, 22), (402, 22), (378, 12), (355, 20)), 7, 6.4, 3.6)  # fmt: skip
    b.put("tant", at(*[(352 + 13 * (i % 5), 64 - 8.6 * (i // 5)) for i in range(10)], *[(362 + 12 * i, 9) for i in range(5)], (92, 200), (100, 196), (150, 200), (187, 236), (187, 244), (270, 236), (264, 262)), 7.0, 4.2, 3.0)  # fmt: skip
    b.put("cap", at(*[(344 + 7 * i, 110 - 9 * j) for i in range(4) for j in range(4)], *[(270 + 9 * i, 262) for i in range(10)], *[(256 + 8 * i, 202) for i in range(12)], *[(180, 212 + 7 * i) for i in range(5)], *[(170 + 7 * i, 180) for i in range(4)], *[(20 + 8 * i, 246) for i in range(4)], *[(30 + 9 * i, 212) for i in range(5)], *[(398, 224 + 9 * i) for i in range(7)], *[(380 + 9 * i, 130) for i in range(4)], *[(392, 150 + 11 * i) for i in range(4)], *[(100 + 8 * i, 134) for i in range(4)]), 3.4, 1.9, 1.5)  # fmt: skip
    b.put("jumper", at((44, 142), (420, 186)), 5, 9, 5)
    b.flat("res", at(*[(215 + 5 * i, 134) for i in range(28)], *[(334 + 6 * (i % 4), 6 + 6 * (i // 4)) for i in range(20)], *[(380 + 5 * i, 126 - 5 * j) for i in range(8) for j in range(2)], *[(16 + 5 * i, 222 - 6 * j) for i in range(5) for j in range(3)], *[(246 + 6 * i, 268) for i in range(16)], *[(144 + 5 * i, 178) for i in range(5)], *[(386 + 6 * i, 188 - 9 * j) for i in range(3) for j in range(3)], *[(420, 226 + 8 * i) for i in range(5)]), 2.4, 1.2)  # fmt: skip
    b.flat("rn", at(*[(376 + 7 * i, 34 + 5 * j) for i in range(4) for j in range(2)], *[(178 + 6 * i, 204) for i in range(4)], *[(96 + 7 * i, 184) for i in range(4)], *[(28 + 7 * i, 186) for i in range(5)]), 4.0, 2.2)  # fmt: skip
    b.k = (K, K, -57, 108)
    return b


# --- processor card and its regulator, from photos of FC 8285, FC 8286 and the 1.2 V card -----------------

RAM_A, RAM_H = (
    86.0,
    ([7.5, 17.5, 27.5, 37.5], [76.0, 86.0, 96.0, 106.0]),
)  # middle of the sockets; those by the cover, those by the plug
CPU_A = COVER_Y[1] - 3.0  # y of the card's rear edge
PLUG_A = (163.0, 311.0)  # the grey plug along the inner edge
COPPER = [(234.0, 312.0, 5.0, 49.0), (234.0, 312.0, 59.0, 102.0)]


def cpu():
    """Board of a processor card, seen from its parts: a runs from the rear end to the front, h from the cover to the system board."""
    b = Board("p5cpu", 321.0, 128.0, 1.0)
    at = lambda *p: [(a, b.h - h) for a, h in p]  # noqa: E731
    b.put("tssop", at((36, 120), (74, 121), (104, 120)), 12.6, 6.2, 1.2)
    b.put("qfp", at((140, 119), (222, 54)), 9, 9, 1.6)
    b.put("so8", at((20, 119), (52, 122), (88, 118), (122, 121), (8, 86), (8, 98), (220, 44), (176, 44)), 5, 4, 1.6)
    b.put("plug", at((60, 117)), 14, 6, 6)
    b.put("tant", at((8, 74), (8, 34), (174, 104), (174, 94), (174, 14), (174, 24), (226, 108), (318, 20), (318, 60), (318, 92)), 4.3, 7.0, 3.0)  # fmt: skip
    b.put("cap", at(*[(14 + 9 * i, 113) for i in range(16)], *[(167 + 7 * i, 70) for i in range(4)], *[(4, 8 + 7 * i) for i in range(8)], *[(230, 8 + 8 * i) for i in range(12)]), 3.4, 2.0, 1.5)  # fmt: skip
    b.flat("rn", at(*[(24 + 11 * i, 2.6) for i in range(13)], *[(24 + 11 * i, 70.6) for i in range(12)]), 4.0, 2.0)
    b.flat("res", at(*[(14 + 5 * i, 117.6) for i in range(28)], *[(172 + 5 * i, 100 - 6 * j) for i in range(4) for j in range(3)]), 2.4, 1.2)  # fmt: skip
    b.holes = [(6, 6, 2.0), (6, 122, 2.0), (155, 122, 2.0), (316, 6, 2.0), (316, 122, 2.0)]
    return b


VRM = (150.0, 66.0)
VRM_CANS = [(33, 18), (46, 17), (78, 17), (92, 17), (109, 18), (127, 18)]


def vrm():
    """The 1.2 V regulator card: a along its contacts, h away from them."""
    b = Board("p5vrm", *VRM, 1.0)
    at = lambda *p: [(a, b.h - h) for a, h in p]  # noqa: E731
    b.outline = [(7, 0), (143, 0), (143, 8), (150, 8), (150, 66), (0, 66), (0, 8), (7, 8)]
    b.put("so8", at((9, 24), (140, 38), (141, 50)), 5, 4, 1.7)
    b.put("cap", at((18, 26), (18, 22), (60, 13), (65, 13), (138, 26), (142, 26), (138, 60)), 3.4, 2.0, 1.5)
    b.flat("res", at(*[(136 + 4 * (i % 3), 30 + 5 * (i // 3)) for i in range(15)], *[(8 + 4 * i, 14) for i in range(5)]), 2.0, 1.0)  # fmt: skip
    b.holes = [(5, 26, 1.8), (145, 61, 1.8), (145, 13, 1.8)]
    return b


def graphics():
    """GXT135P: a Matrox G550 card, after photos of FC 2849."""
    b = Board("p5gfx", 168.0, 98.0, 1.0)
    b.outline = [(0, 8), (32, 8), (32, 0), (47, 0), (47, 8), (49, 8), (49, 0), (103, 0), (103, 8), (105, 8), (105, 0), (117, 0), (117, 8), (168, 8), (168, 98), (0, 98)]  # fmt: skip
    at = lambda *p: [(a, b.h - h) for a, h in p]  # noqa: E731
    b.put("qfp", at((90, 26)), 20, 20, 2.2)
    b.put("qfp", at((143, 54), (108, 84)), 20, 14, 1.6)
    b.put("reg", at((150, 88), (142, 22), (50, 90)), 10, 9, 4.4, 1)
    b.put("tant", at((136, 88), (130, 20), (118, 14), (78, 14), (72, 92), (60, 78), (50, 20)), 7.0, 4.2, 3.0)
    b.put("so8", at((76, 74), (54, 34), (150, 36)), 5, 4, 1.6)
    b.put("cap", at(*[(152 + 5 * i, 70 - 7 * j) for i in range(3) for j in range(4)], *[(34 + 6 * i, 24) for i in range(4)], *[(128, 74 + 4 * i) for i in range(4)]), 3.0, 1.8, 1.4)  # fmt: skip
    b.flat("res", at(*[(36 + 4 * (i % 8), 52 + 3.4 * (i // 8)) for i in range(48)], *[(66 + 4 * i, 18) for i in range(10)], *[(150 + 4 * i, 12) for i in range(4)], *[(130 + 4 * i, 93) for i in range(5)], *[(60 + 4 * i, 42) for i in range(7)]), 2.2, 1.1)  # fmt: skip
    b.holes = [(30, 88, 2.4), (30, 46, 2.4)]
    return b


GFX_CANS = [(86, 74), (80, 66), (80, 58), (72, 60), (72, 50), (80, 44), (86, 40), (64, 52)]


def backplane():
    """Four SCA sockets towards the disks. The board of the sister 28D2 (520, OpenPower 720); IBM's drawing of ours, iphau750 no. 26, has
    the same sockets and the same pair of plugs at the edge."""
    b = Board("p5back", 112.0, 128.0, 1.0)
    at = lambda *p: [(a, b.h - h) for a, h in p]  # noqa: E731
    b.put("qfp", at((94, 31)), 12, 12, 1.8)
    b.put("so8", at((14, 30), (26, 30), (94, 62), (94, 96), (12, 64), (12, 98)), 5, 4, 1.6)
    b.put("tssop", at((60, 31), (60, 97)), 12, 6, 1.2)
    b.put("cap", at(*[(20 + 9 * i, h) for h in (23, 56, 71, 105, 122) for i in range(8)]), 3.4, 2.0, 1.5)
    b.flat("res", at(*[(16 + 5 * i, h) for h in (7, 40, 74, 90, 108) for i in range(15)]), 2.4, 1.2)
    b.holes = [(5, 5, 1.8), (107, 5, 1.8), (5, 123, 1.8), (107, 123, 1.8)]
    return b


def panel():
    """Board behind the operator panel, after the photo of 97P4935."""
    b = Board("p5pan", 142.0, 34.0, 1.0)
    at = lambda *p: [(a, b.h - h) for a, h in p]  # noqa: E731
    b.put("tssop", at((68, 9), (96, 26)), 10, 5, 1.2)
    b.put("so8", at((48, 9), (56, 9), (108, 9), (100, 18)), 5, 4, 1.6)
    b.put("cap", at(*[(8 + 6 * i, 28) for i in range(5)], *[(100 + 6 * i, 5) for i in range(4)], *[(20 + 5 * i, 6) for i in range(4)]), 3.0, 1.8, 1.4)  # fmt: skip
    b.flat("res", at(*[(12 + 4 * i, 14) for i in range(6)], *[(40 + 4 * i, 3) for i in range(18)], *[(112 + 4 * i, 20) for i in range(6)]), 2.2, 1.1)  # fmt: skip
    b.holes = [(14, 9, 2.0), (120, 26, 2.0)]
    return b


def boards():
    return {b.name: b for b in (system(), cpu(), vrm(), graphics(), backplane(), panel())}
