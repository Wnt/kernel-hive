"""Sizes and places of the IBM 3033 Processor, Model U16, in millimetres: front -Y, up +Z, floor at 0, middle of the outline at x = y = 0.

IBM's plan (GC22-7004-14, pages for the 3033) counts in inches from the left edge of frame 04 and from the front covers.
"""

IN = 25.4
END = 2.25  # an end cover
WIDE, DEEP = 66 * 3 + 18.5 + 2 * END, 116.75
H = 78 * IN  # over the raised grilles
SKIN = 1.25 * IN  # doors and side covers
GAP = 8.5  # between two covers, installation book page INST 355
BOT, TOP = 62, 1800  # doors
BAND0, BAND1 = 1812, 1905  # front of the top housings
RAIL = 45  # square tube of the frames
FOOT = 70  # underside of the bottom rails


def x(inch):
    return (inch + END - WIDE / 2) * IN


def y(inch):
    return (inch - DEEP / 2) * IN


# covers included, without end covers: x0, x1, y0, y1 in inches
PLAN = {
    "04": (0, 66, 0, 20.75), "03": (66, 132, 0, 20.75), "08": (132, 150.5, 0, 20.75), "02": (150.5, 216.5, 0, 20.75),
    "01": (130.875, 151.625, 20.75, 84.75), "07": (120, 150.5, 84.75, 116.75), "05": (150.5, 210.5, 84.75, 116.75),
}  # fmt: skip
FRAMES = {n: (x(a), x(b), y(c), y(d)) for n, (a, b, c, d) in PLAN.items()}
FRONT = y(0)
BACK = y(20.75)
IN0, IN1 = FRONT + SKIN + 4, BACK - SKIN - 4  # the frames of the front row, front to rear

# gate A of frames 02 and 03: four columns A to D of five boards, cards to the front, pins to the rear (INST 260, 400)
GATE_W = 1200
COL = GATE_W / 4
ROW = 283  # a fifth of the dc bus of frame 03 (INST 291)
ROWS_TOP = 1747
BOARD_H = 190
PLANE = -1190  # front face of the boards
CARDS = 12
PITCH = 15.2
CARD_D = 112
REG = (18, 70)  # a regulator inside its column
BOARD = (76, 262)
DUCT = (264, 298)  # cables
GATE_X = {"03": x(66 + 11.2), "02": x(150.5 + 6.2)}


def row_top(r):
    return ROWS_TOP - ROW * r - 10


# supplies of frame 04 as seen from the front, from the figure on INST 291: name, x0, x1 in parts of the frame's width, z0, z1
X4, W4 = FRAMES["04"][0], 66 * IN
Z4 = 1730 / 520  # mm for a pixel of the figure


def z4(px):
    return 1800 - (px - 248) * Z4


SUPPLIES = [(f"PS{5 + i}", 0.305, 0.635, z4(357 + 69.2 * (i + 1)), z4(357 + 69.2 * i)) for i in range(5)]
SUPPLIES += [(f"PS{1 + i}", 0.645, 0.95, z4(421 + 66.2 * (i + 1)), z4(421 + 66.2 * i)) for i in range(4)]
VOLTS = {
    "PS1": "-3 / +1.25 V", "PS2": "-3 / +1.25 V", "PS3": "-3 / +1.25 V", "PS4": "+8.5 V", "PS5": "+3.3 V",
    "PS6": "+3.5 V", "PS7": "+3.5 V", "PS8": "+3.3 V", "PS9": "+8.5 V", "PS10": "+3.5 V",
}  # fmt: skip


def x4(part):
    return X4 + W4 * part


# doors that open: name -> frame, x0, x1, side of the hinge
DOORS = {
    "door_04_left": ("04", x(0), x(33), "l"), "door_04_right": ("04", x(33), x(66), "r"),
    "door_03_left": ("03", x(66), x(99), "l"), "door_03_right": ("03", x(99), x(132), "r"),
    "door_08": ("08", x(132), x(150.5), "l"),
    "door_02_left": ("02", x(150.5), x(183.5), "l"), "door_02_right": ("02", x(183.5), x(216.5), "r"),
}  # fmt: skip
