"""Where everything inside the p5 550Q sits. No Blender, no Pillow: artwork and model both read these tables.

The system board is read off IBM's plan of it, iphah704, in pixels of an enlarged copy; the scale comes from the five PCI slots, whose
heights the drawing of the rear (iphau721) gives. The stand-alone machine is the rack drawer on its side, so the board stands at the
right, its parts looking left. Where the drawings give no measure it is ESTIMATE; p5550q.sources.md, "Inside", says which.
Millimetres in the machine's frame, or on a board: a to its right, h upwards, from its lower left corner.
"""

from machines.es40_layout import Board, col, row
from machines.p5550q_kit import REAR
from machines.p5550q_rear import SLOTS

BOARD_X, BOARD_Y, BOARD_Z = 86.0, REAR - 5.0, 34.0  # parts side, rear edge, lower edge of the system board
K = 0.427  # mm to the pixel
PCB = [z + 6.5 for z in SLOTS]  # the parts' side of a card in each slot: it looks down
SHEETS = [z + 11.5 for z in SLOTS[1:]]  # the perforated dividers between the slots
SLOT = (165, 126.0)  # middle of a PCI slot in the plan (pixels) and its length
SINKS = [
    (90, 490, 157, 566),
    (189, 497, 265, 573),
    (301, 495, 367, 572),
    (102, 658, 190, 749),
    (440, 787, 533, 879),
    (600, 793, 685, 921),
    (440, 925, 533, 1018),
    (947, 752, 1023, 828),
]
CARD_PLUGS = (460, 623)  # rows of the two processor cards' connectors, C12 and C11
CARD_BOXES = (557, 720)  # the long sockets below them, C9 and C8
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


def system():
    b = Board("p5sys", 509.0, 411.0, K, x0=-57, y0=108)
    b.outline = [(0, 0), (509, 0), (509, 397), (460, 397), (460, 411), (0, 411)]
    b.holes = [
        (a, h, 2.2)
        for a, h in (
            (14, 7),
            (170, 7),
            (330, 7),
            (495, 7),
            (14, 403),
            (170, 403),
            (330, 403),
            (450, 403),
            (495, 215),
            (170, 214),
            (330, 214),
        )
    ]
    b.put("bga", [(395, 717)], 13, 13, 3.0)
    b.put("plug", [(400, 189), (747, 180), (840, 180)], 22, 5, 7)
    b.put("plug", [(491, 221)], 51, 10, 9)
    b.put("plug", [(623, 221)], 41, 10, 9)
    b.put("plug", [(838, 225)], 35, 7, 8)
    b.put("plug", [(887, 582), (791, 978), (896, 978)], 9, 20, 9)
    b.put("plug", [(635, 975), (635, 1040)], 53, 16, 8)
    b.put("plug", [(274, 682), (274, 715)], 30, 10, 8)
    b.put("jumper", [(930, 335)], 11, 7, 4)
    b.put("qfp", [(560, 710), (880, 700), (800, 860), (90, 900 - 200)], 20, 20, 2.0)
    b.put("qfp", [(730, 640), (905, 460), (60, 460)], 14, 14, 1.6)
    b.put(
        "tssop",
        [(800, 330), (560, 470), (620, 470), (840, 400), (380, 900), (380, 970), (730, 860), (1000, 640), (1000, 900)],
        12.6,
        6.2,
        1.2,
    )
    b.put(
        "so8",
        [
            (360, 260),
            (420, 260),
            (700, 300),
            (760, 300),
            (900, 860),
            (860, 900),
            (30, 560),
            (30, 620),
            (380, 830),
            (720, 940),
            (1060, 500),
        ],
        5,
        4,
        1.6,
    )
    b.put(
        "tant",
        [
            *row(270, 480, 512, 544, 576, 608),
            *row(395, 120, 160, 200, 240, 280, 320, 360, 480, 520, 560, 600),
            *row(600, 480, 520, 560, 600, 640, 680),
            *col(570, 800, 1000, 40),
        ],
        7.3,
        4.3,
        3.0,
    )
    b.put(
        "cap",
        [
            *row(420, 130, 145, 160, 230, 245, 300, 315, 420, 435, 450),
            *row(590, 100, 125, 210, 235, 320, 345, 420),
            *row(770, 450, 470, 490, 510, 620, 640, 660),
            *row(1050, 60, 90, 120, 150, 180, 210, 450, 470, 490),
            *row(690, 830, 850, 940, 960, 980),
        ],
        3.4,
        2.0,
        1.5,
    )
    for y in (812, 870, 932, 996):
        b.flat("rn", row(y, *range(30, 310, 20)), 4.0, 2.2)
        b.flat("res", row(y - 12, *range(40, 300, 26)), 2.4, 1.2)
    b.flat(
        "res",
        [
            *col(395, 500, 660, 16),
            *col(410, 760, 1010, 18),
            *col(560, 800, 1010, 18),
            *col(720, 760, 930, 16),
            *col(925, 480, 720, 18),
            *col(1080, 250, 1010, 26),
        ],
        2.6,
        1.3,
    )
    b.flat("dots", [(q, 1055) for q in range(20, 1100, 27)], 1.6, 1.6)
    return b


def cpu():
    """Board of a processor card, seen from its parts: a runs from the rear end to the front, h from the cover to the connector."""
    b = Board("p5cpu", 321.0, 128.0, 1.0, y0=0)
    b.put("qfp", [(38, 20), (38, 60)], 14, 14, 1.6)
    b.put("tssop", [(200, 12), (216, 12), (200, 116), (216, 116)], 12.6, 6.2, 1.2)
    b.put("tant", [(x, y) for x in (12, 22) for y in range(16, 120, 12)], 4.3, 7.3, 3.0)
    b.put("cap", [(x, y) for x in (188, 194, 311) for y in range(14, 120, 6)], 2.0, 3.4, 1.5)
    b.flat("rn", [(x, y) for x in range(52, 184, 12) for y in (6, 122)], 4.0, 2.2)
    b.flat("res", [(x, 126 - 4) for x in range(230, 306, 7)], 1.3, 2.6)
    b.holes = [(5, 5, 1.8), (316, 5, 1.8), (5, 123, 1.8), (316, 123, 1.8)]
    return b


def graphics():
    """GXT135P: no picture of it was found; an ordinary short PCI card with one graphics chip and four memories, ESTIMATE."""
    b = Board("p5gfx", 168.0, 98.0, 1.0)
    b.outline = [
        (0, 8),
        (32, 8),
        (32, 0),
        (76, 0),
        (76, 8),
        (79, 8),
        (79, 0),
        (117, 0),
        (117, 8),
        (168, 8),
        (168, 98),
        (0, 98),
    ]
    b.put("bga", [(74, 48)], 31, 31, 3.0)
    b.put("tssop", [(114, 26), (114, 40), (114, 56), (114, 70)], 22, 10, 1.2)
    b.put("so8", [(30, 74), (150, 30), (150, 44)], 5, 4, 1.6)
    b.put("plcc", [(146, 72)], 14, 12, 3.4)
    b.put("tant", [(30, 14), (30, 26), (140, 84), (28, 40)], 7.3, 4.3, 3.0)
    b.put("cap", [*row(18, 60, 68, 76, 84, 92), *row(76, 58, 66, 74, 82, 90), *row(88, 100, 110, 120)], 3.4, 2.0, 1.5)
    b.flat("res", [*col(48, 24, 74, 5), *col(98, 24, 74, 5), *row(90, *range(40, 100, 6))], 2.4, 1.2)
    return b


def backplane():
    """Four SCA sockets towards the disks; only the outline of it is drawn by IBM (iphau750, 25 and 26)."""
    b = Board("p5back", 112.0, 128.0, 1.0)
    b.put("qfp", [(24, 112)], 14, 14, 1.6)
    b.put("so8", [(50, 114), (64, 114), (84, 114)], 5, 4, 1.6)
    b.put("cap", [(x, y) for y in (30, 62, 95) for x in range(16, 100, 9)], 3.4, 2.0, 1.5)
    b.flat("res", [(x, y) for y in (26, 58, 90) for x in range(12, 104, 6)], 2.4, 1.2)
    b.holes = [(5, 5, 1.8), (107, 5, 1.8), (5, 123, 1.8), (107, 123, 1.8)]
    return b


def boards():
    return {b.name: b for b in (system(), cpu(), graphics(), backplane())}
