"""Places in the IBM 3830-2, millimetres: origin on the floor under the middle, front -Y.

Outside: GC22-7064-10, page 3830.3. Inside: the isometric figures LOC 2 to LOC 16 of the maintenance library, volume R03, read at 1.97 mm a
pixel (150 dots an inch), proven by the frame's three edges against the size in the planning manual.
"""

import math

from machines.pcdu_ibm3037_kit import Works

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

W, D, H = 787.4, 406.4, 1524.0  # half width, half depth, height
FX, FY = 750.0, 353.0  # half width and half depth of the frame
Z0, Z1 = 100.0, 1493.0
T = 25.4
WALL = -80.0  # sheet wall between the power part in front and the gate behind
MID = 737.0  # middle of the rail round the frame
DECK = 1205.0  # rail between the regulators and their blowers
DOOR = 45.0  # thickness of a door
DX = 756.0  # outer edge of the doors
DZ = (84.0, 1512.0)
GRILLE = (115.0, 374.0)
# Frame posts of the front, as distances from the left end of the frame
FRONT_POSTS = (0, 253, 1105, 1474.6)
MIDPOST = (146.0, 171.4)  # post between the two rear bays
# Gate A: hinge line, box
HINGE = (125.0, 345.0)
GATE = (-658.0, 125.0, 130.0, 340.0, 440.0, 1350.0)
BOARD_Y = 250.0
BOARDS = {
    "A1": (-95, 1030),
    "A2": (-95, 805),
    "A3": (-95, 580),
    "B1": (-462, 1030),
    "B2": (-462, 805),
    "B3": (-462, 580),
}
BW, BH = 352.0, 206.0
COLUMNS = "VUTSRQPNMLKJHGFEDCBA"
# INTR 007, all features: f both halves, t upper, b lower, s two half cards
CARDS = {
    "B1": {"U": "b", "T": "b", "R": "t", "C": "s", "B": "s", **dict.fromkeys("SQPNMLKJHGFED", "f")},
    "A1": {**dict.fromkeys("UTSRQPNMLKJ", "f"), **dict.fromkeys("HGFED", "s")},
    "B2": {"P": "t", **dict.fromkeys("TSQNMLKJHGFEDCB", "f")},
    "B3": {"D": "t", **dict.fromkeys("UTLKJHGFC", "f")},
}  # fmt: skip
CE = (-266.0, 1243.0, 760.0, 194.5)  # middle x, middle z, width, height of the CE panel
CE_Y = 150.0
# Power boxes at the right end, both hinged at their rear edge
SEQ = (1105.0, 1468.0)
CTL = (655.0, 1100.0)
BOX = (580.0, 748.0, -345.0, 340.0)
PANEL = (10.0, 1412.0, 250.0, 88.0)  # power sequence panel on the end: middle y, middle z, width, height
# Diskette drive 23FD in the right rear bay
MPL = (215.0, 445.0, 890.0, 1240.0)
MPL_Y = 236.0
# Regulators: name, left edge, lower edge, upside down
PSW, PSH = 112.0, 147.0
SUPPLIES = {
    "PS3": (-12, 1056, 0),
    "PS4": (-12, 906, 0),
    "PS5": (-12, 756, 0),
    "PS6": (232, 906, 1),
    "PS7": (232, 756, 1),
}
ONE = "PS5"  # the regulator that comes out
CARD = ("B1", "N")  # the logic card that comes out
BULK = {"window": (-595, -322), "one": (-322, 195), "cp": (195, 316), "two": (316, 605)}
BULK_Z = (362.0, 671.0)


def column(board, letter):
    """x of a card column; V is at the free end of the gate, A at its hinge."""
    x, _ = BOARDS[board]
    return x + (COLUMNS.index(letter) - 9.5) * (BW - 12) / 20


class Kit(Works):
    """Draws towards -Y; out_as() turns the finished object to the side of the machine where it belongs."""

    def out_as(self, name, side="front"):
        deg = {"front": 0, "end": 90, "rear": 180, "left": -90}[side]
        ob = self.out(name)
        if deg:
            ob.data.transform(Matrix.Rotation(math.radians(deg), 4, "Z"))
        return ob


def ce_at(px, py):
    """Place on the CE panel, from its middle, of a pixel of figure PANEL 10 (whose panel is 1368 x 350 at 120, 295)."""
    _, _, w, h = CE
    return ((px - 120) / 1368 - 0.5) * w, (0.5 - (py - 295) / 350) * h


CE_LAMPS = {
    "mpl_power": (249, 366), "address_p0": (292, 366), **{f"address_{i}": (x, 366) for i, x in enumerate((348, 371, 393, 415, 461, 485, 509, 533, 578, 602, 627, 652, 696, 720, 744, 768))},
    "address_p1": (814, 366), "register_p": (970, 366), **{f"register_{i}": (x, 366) for i, x in enumerate((1016, 1040, 1064, 1088, 1130, 1154, 1178, 1202))},
    "channel_disabled": (1332, 366), "dc_ready": (1448, 366), "clock_stopped": (1234, 411), "compare_sw": (167, 492), "compare_acr": (249, 492), "check_1": (1210, 492), "check_2": (1258, 492),
}  # fmt: skip
CE_TOGGLES = ((167, 392, 0), (249, 410, 1), (892, 412, 1), (1084, 411, -1), (1388, 366, -1), (167, 557, 0), (249, 557, 0), (1211, 552, 1), (1258, 552, 1), (1211, 618, 1), (1258, 618, 1))  # fmt: skip
CE_KNOBS = (
    (380, "3", 0),
    (497, "C", 0),
    (614, "0", 0),
    (734, "0", 0),
    (893, None, 40),
    (1086, None, 40),
    (1391, None, 0),
)
