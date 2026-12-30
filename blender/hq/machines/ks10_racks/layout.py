"""Places of everything inside the KS10 cabinet: pure numbers, used by the artwork and by the model.

Cabinet frame as in case.py: x to the viewer's right, y from the front door's face to the rear, z up, millimetres.
Whatever hangs on the cabinet is counted from the closed model's own constants (rack planes, middle of the 19-inch
posts, console plate), so a corrected cabinet carries its insides along.

How the figures were found. C2 (front, doors open) was scaled by the 44.45 mm hole pitch of a front post (0.7408 mm a pixel)
and of a rear post seen through the cabinet: that puts the lens 2714 mm in front of the door, at x = 427, z = 1332. C6 (rear)
the same way: 2698 mm behind the rear door. `front` and `rear` turn a pixel of those two photos into millimetres at any depth.
"""

from machines.ks10_racks.case import D, RACK_BACK, RACK_FRONT
from machines.ks10_racks.rear import PLATE_X

FRONT_EYE = (427.4, -2714.0, 1332.0)
REAR_EYE = (540.0, D + 2698.0, 1048.0)


def front(px, py, y):
    """Pixel of the crop c2a (C2 from its pixel 320, 499, enlarged 1.7708) -> x, z at depth y."""
    s = 0.4062 * (2714 + y) / 2714
    return 427.4 + s * (px - 1830), 1332 - s * (py - 45)


RX = PLATE_X  # middle of the 19-inch posts
FACE = RACK_FRONT  # plane of the front posts

# --- the KS10 card cage: 29 slots, half an inch apart, numbered from the right ---
PITCH = 12.7
SLOT1 = RX + 248.9


def slot(n):
    return SLOT1 - PITCH * (n - 1)


CAGE = (RX - 127, RX + 274)  # outer sides
CARD_Y = FACE + 14  # front edge of the boards' stiffeners
CARD_Z = (262.0, 660.8)  # 398.8 mm: six rows of 66.5
LONG, SHORT = 313.1, 215.9  # extended (DEC's board drawings: 312.7 with its contacts) and regular hex boards
BACK_LONG, BACK_SHORT = CARD_Y + 312.8, CARD_Y + SHORT + 14
CAGE_BACK = FACE + 341
CAGE_Z = (146.0, 230.0, 258.0, 757.0)  # foot, blower opening's top, slot bar's top, top
HOOKS = [RX - 71.5 + 75.5 * i for i in range(5)]
TABS = (557.0, 494.0, 426.0, 361.0)  # number plates on the boards' front edges

# slot: (what, tabs, colour of the parts along the front edge). Order: KS10 Module Utilization, M2 p. 3; which slots are
# filled: C2 (memory in 1 to 7).
BOARDS = {
    **{n: ("M8629", t, c) for n, t, c in ((1, 15, "cyan"), (2, 6, "cyan"), (3, 7, "dgreen"), (4, 15, "cbrown"), (5, 6, "cyan"), (6, 15, "cred"), (7, 15, "cred"))},
    9: ("M8618", 14, "chip"), 11: ("M8623", 15, "chip"), 12: ("M8622", 15, "chip"), 13: ("M8620", 6, "chip"), 14: ("M8621", 14, "chip"),
    16: ("M8619", 14, "chip"), 18: ("M8616", 6, "chip"), 19: ("M8619", 6, "chip"),
}  # fmt: skip
REGULAR = {22: ("M7295", 6, "chip"), 23: ("M7294", 6, "chip")}  # full-height boards of the RH11
PULLED = (18, 13, 4)  # the three that slide out
# small RH11 boards with plastic handles: slot -> [(name, first row, rows)], row 0 = A at the top
SMALL = {
    21: (("M9014", 0, 2), ("M7297", 2, 2), ("M7296", 4, 2)),
    24: (("M5904", 2, 2),),
    25: (("M5904", 2, 2),),
    26: (("M5904", 2, 2),),
    28: (("M9300", 0, 2),),
    29: (("M9300", 0, 2),),
}
SINGLE = {24: ("M688", 4), 25: ("M688", 4), 27: ("G727", 3), 28: ("G727", 3), 29: ("G727", 3)}  # one-row cards: slot -> name, row  # fmt: skip
ROW = 66.5

# --- BA11-K option drawer ---
# depths from the front of its chassis: DEC drawing E-UA-BA11-K-0 (25.00 in deep, flush with the cabinet's rear rail)
DRAWER = (RX - 216, RX + 216, RACK_BACK - 635, RACK_BACK, 823.0, 1085.0)
GUIDES_Y = (DRAWER[2] + 12, DRAWER[2] + 419)  # the two frames that hold the card guides
WALL = DRAWER[2] + 478  # the supply section begins
FLANGE = (38.0, 40.0)  # turned-in upper edges, left and right
FRAME = (RX - 230, RX + 226, FACE - 21, FACE - 5, 823.0, 1088.0)
WINDOWS = ((-193, -70), (-50, 120), (134, 182))  # from RX
WINDOW_Z = (858.0, 1061.0)
GUIDE0 = RX - 159.6  # guide of slot 24 at the left; figure 5-4 of M1 has the four-slot unit there


def bay(n):
    return GUIDE0 + PITCH * (24 - n)


BAY_Y = DRAWER[2] + 18  # row F in front, row A at the rear
BAY_Z = (884.0, 1086.0)
OPTIONS = {1: (("M9014", 4, 2),), 8: (("M7819", 0, 6),), 11: (("M7296", 0, 2), ("M7297", 2, 2), ("M9202", 4, 2)),
           12: (("M7295", 0, 6),), 13: (("M7294", 0, 6),), 14: (("M688", 1, 1), ("M5904", 2, 2)), 15: (("M5904", 2, 2),), 16: (("M5904", 2, 2),),
           18: (("M9300", 4, 2),)}  # fmt: skip
GRANT = (*range(1, 8), 9, 17, 18, 19)  # G727 cards in row D of the empty slots
UNITS = ((21, 24), (11, 19), (1, 9))  # LP20's place, RH11, DD11-DK
OUT, PIVOT_Y, PIVOT_Z = 760.0, FACE + 396, 955.0  # travel; the slides' pivot with the drawer shut
# rear panel: slot groups by x from RX (rear view x runs the other way), rows of z
VENT_X = ((-199, -141), (-136, -79), (-73, -17), (18, 71), (78, 136), (141, 195))
VENT_Z = ((959, 990), (997, 1028), (1034, 1068))

# --- H7130 power supply on its swing mount ---
PSU = (RX - 204, RX - 75, RACK_BACK - 284, RACK_BACK - 60, 325.0, 645.0)
ROD = (RX - 231, RACK_BACK - 44)

# --- H317-E terminal distribution panels, along the right-hand side ---
PANELS = ((1250.0, 1383.0), (1010.0, 1143.0))
PANEL_X = RX + 354
PANEL_Y = (FACE + 46, FACE + 528.6)
CLAMP = (446.0, 1190.0)  # bar under the console plate: y, z
