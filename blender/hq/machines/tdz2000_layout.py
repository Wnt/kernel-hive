"""Places inside the TDZ 2000, millimetres in the tower's frame (tdz2000_dim.py). The main board stands on the right wall: `a` runs from its
rear edge to the front, `h` is the height z. The lower half is scaled from frames of the 1997 video by the pitch of the PCI slots, the
upper half from the press picture of the opened tower. Sources: tdz2000.sources.md, "Inside"."""

from machines.tdz2000_dim import REAR
from machines.tdz2000_rear import SLOTS

BX, BY = 82.0, 485.0  # component side of the main board; its rear edge
SIZE = (0.0, 32.0, 282.0, 516.0)  # a0, h0, a1, h1
FRAME = ((BX, BY, 0.0), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))
SHIFT = 4.0  # a card's board lies this far from the middle of its bracket
AGP_H, PCI_H, ISA_H = SLOTS[0] + SHIFT, [SLOTS[i] + SHIFT for i in range(1, 7)], SLOTS[7] - SHIFT
AGP_A, PCI_A, ISA_A = (34.0, 107.0), (26.0, 110.8), (17.0, 155.0)
CPU_A, CPU_H = (100.0, 235.0), (462.0, 404.0)
DIMM_A, DIMM_H = (92.0, 232.0), (374.0, 363.0, 352.0, 341.0)
FITTED = (0, 1)
# middle a, h; size along a and h; thickness; picture; legs on each side
CHIPS = [
    (148, 127.6, 28, 28, 3.4, "qfp_a", 40), (147, 172, 31, 31, 2.6, "bga", 0), (200, 155, 32, 32, 3.4, "qfp_b", 44), (213, 200, 28, 28, 3.4, "smc", 40),
    (221, 306, 35, 35, 2.8, "bga", 0), (200, 92, 14, 14, 1.6, "qfp_s", 20), (60, 296, 22, 22, 2.6, "qfp_s", 26), (44, 246, 24, 24, 2.6, "qfp_s", 26),
    (150, 250, 32, 32, 3.4, "qfp_b", 44), (62, 128, 14, 20, 1.6, "qfp_s", 0), (106, 302, 15, 12, 4.0, "rom", 0), (110, 262, 14, 28, 3.0, "qfp_s", 0),
]  # fmt: skip
SMALL = [(162 + 15 * i, 46 + 11.5 * j) for i in range(8) for j in range(4) if not (i in (2, 3) and j == 3)]
SMALL += [(248 + 14 * (i % 2), 222 + 12 * (i // 2)) for i in range(8)] + [(118 + 15 * i, 324) for i in range(5)]
TANTS = [(q, h - 10.2) for h in PCI_H[:5] for q in (42, 62, 84)] + [
    (118, 146),
    (120, 190),
    (178, 176),
    (118, 58),
    (134, 58),
    (182, 240),
    (240, 330),
]
CANS = [
    (56, 440),
    (56, 426),
    (68, 433),
    (56, 398),
    (68, 392),
    (250, 470),
    (250, 456),
    (252, 420),
    (252, 406),
    (30, 330),
    (84, 338),
]
SWITCHES = [(172, 100), (189, 105)]
SCREWS = [
    (12, 64),
    (14, 94),
    (123, 148),
    (156, 88),
    (164, 40),
    (272, 40),
    (14, 186),
    (270, 250),
    (120, 384),
    (270, 508),
    (14, 508),
    (76, 508),
]
HEADERS = [
    (240, 262, 92, 9.0, "sblack"),
    (262, 160, 9.0, 48.0, "sblack"),
    (204, 232, 52, 9.0, "sblue"),
]  # a, h, size: SCSI, diskette, IDE
POWER = [(262, 372, 11, 52), (262, 438, 10, 26)]  # white power sockets
FAN_PINS = [(278, 110), (92, 494)]
BATTERY = (246, 196)
EDGE = 78.0  # x of the contact edge of a card in its slot
CARD_Y = REAR - 4.0  # rear end of a card's board
SUPPLY = (-86.0, 10.0, 352.0, 505.0, 230.0, 359.0)  # its box: x, y, z
BRACE_Z = 217.0
CAGE_Y = 192.0
DISK_Y, DISK_X = (27.0, 173.6), (-72.0, 29.6)
DISK_Z = (312.0, 277.0)  # undersides of the two disks fitted
FAN_FRONT = (0.0, 108.0)

# --- cards ---
# size (a from the bracket, u away from the slot), contact edge (first a, last a, pitch, gaps), chips and other parts: all ESTIMATES

PCI_EDGE = (44.0, 127.0, 1.27, ((92.0, 96.0),))
ISA_EDGE = (36.0, 174.0, 2.54, ((116.0, 124.0),))
CARDS = {
    "video": {"size": (175.0, 106.0), "edge": PCI_EDGE, "chips": [(78, 52, 30, 30, "MGA", 44), (40, 60, 24, 24, "", 30), (132, 82, 12, 20, "", 0), (132, 58, 12, 20, "", 0), (152, 82, 12, 20, "", 0), (152, 58, 12, 20, "", 0), (46, 88, 32, 14, "rom", 0)], "name": "MATROX"},
    "scsi": {"size": (166.0, 106.0), "edge": PCI_EDGE, "chips": [(84, 50, 28, 28, "AIC", 40), (52, 84, 14, 12, "rom", 0), (118, 50, 10, 8, "", 0), (40, 40, 10, 6, "", 0), (40, 54, 10, 6, "", 0), (40, 68, 10, 6, "", 0)], "name": "adaptec"},
    "net": {"size": (138.0, 98.0), "edge": PCI_EDGE, "chips": [(76, 46, 26, 26, "digital", 36), (56, 78, 14, 14, "", 16), (100, 78, 24, 10, "rom", 0)], "name": "digital"},
    "sound": {"size": (208.0, 106.0), "edge": ISA_EDGE, "chips": [(70, 44, 20, 14, "", 20), (112, 48, 24, 24, "", 30), (62, 78, 14, 12, "", 16), (152, 40, 24, 9, "", 0), (152, 58, 24, 9, "", 0), (40, 50, 10, 6, "", 0)], "name": "CREATIVE"},
}  # fmt: skip
