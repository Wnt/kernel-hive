"""Where everything sits inside the PalmPilot Professional. Plain data.

SCALED  from two video frames of the opened machine (Stk9m9JULFc 12m20s and 08m20s) squared up on the front moulding's rim, whose size is the
        closed model's: millimetres seen from behind, u to the right (u = -x of palm_unit.py) and z up from the lower end of the contacts' tab.
        The battery compartment, contacts, wheel and third screw of the closed model fall on theirs within 1.5 mm.
Heights and the side of the board that faces the display are ESTIMATE. More: palm.sources.md, "Inside"."""

TOP = -7.3  # rear side of the board, in palm_unit's y; the contrast wheel lies just above it
THICK = 1.0
BOARD = [(-31, 3.5), (31, 3.5), (31, 8.6), (35, 8.6), (35, 11.5), (37.9, 11.5), (37.9, 18.9), (-14.9, 18.9), (-14.9, 46.7), (37.3, 46.7), (37.3, 116), (-32.8, 116),
         (-32.8, 76.5), (-32.0, 76.5), (-32.0, 50), (-32.8, 50), (-32.8, 11.2), (-31, 11.2)]  # fmt: skip
BOARD_BOX = (-34, 2.5, 39, 117)
HOLES = [(-30.7, 113.8, 1.5), (34.3, 113.5, 1.5), (27.5, 51.6, 2.0), (-28.3, 6.3, 1.4)]

CARD = (-28.1, 84.2, 32.3, 115.6)  # memory card: 72 contacts, 1.27 mm apart in two rows
CARD_Y = (1.75, 2.75)  # over the board
CPU = (3.4, 62.7, 20.0, 1.5)  # middle, side, height
RAMS = [("U1", -17.5), ("U2", -2.9)]  # 32 pins, 1.27 mm apart
RAM = (104.0, 9.7, 20.4)
ROM = (22.3, 102.8, 10.2, 16.6)  # 44 pins, 0.8 mm

# chip capacitors and resistors: u, z, length, width, lying (1: along u), look
SMALL = [
    (-31.3, 24.5, 3.0, 1.6, 0, "res"), (-31.3, 19.0, 3.0, 1.6, 0, "res"), (-31.0, 14.8, 3.0, 1.6, 0, "res"),
    *((-25.6 + 2.15 * i, 6.1, 2.9, 1.5, 0, "res") for i in range(4)), (-10.3, 15.3, 4.6, 1.9, 0, "bead"),
    *((-7.2 + 2.28 * i, 16.6, 3.9, 1.6, 0, "zener") for i in range(8)),
    *((14.5, 17.7 - 2.15 * i, 3.1, 1.5, 1, "res") for i in range(4)),
    *((17.0 + 2.35 * i, 6.1, 3.0, 1.5, 0, "ccap") for i in range(6)), (32.0, 13.6, 2.8, 1.5, 1, "ccap"), (31.6, 10.2, 2.8, 1.5, 1, "res"),
    (36.1, 15.4, 2.8, 1.5, 1, "ccap"), (36.1, 13.2, 2.8, 1.5, 1, "ccap"), (26.0, 72.4, 2.7, 1.4, 0, "res"), (33.2, 48.6, 2.4, 1.5, 0, "res"), (35.8, 48.6, 2.4, 1.5, 0, "res"),
]  # fmt: skip
# moulded tantalum capacitors: u, z, length, width, height, colour
TANTALS = [(-18.5, 75.8, 8.4, 4.0, 2.9, "tantal"), (-25.8, 34.7, 9.0, 4.2, 2.9, "tantal"), (-25.8, 30.1, 9.0, 4.2, 2.9, "tantal"), (20.3, 60.8, 4.2, 2.1, 1.8, "tantal"),
           (-27.3, 46.7, 8.2, 3.9, 2.8, "tantaldark")]  # fmt: skip
COILS = [(-19.2, 46.8, 3.3, 1), (-22.8, 40.3, 2.9, 0), (-20.6, 21.9, 3.1, 0)]  # u, z, radius, white dot
CAN = (-14.8, 59.7, 4.3, 3.9)  # the backup capacitor under the round bulge of the case
CRYSTAL = (-5.7, 49.3, 8.0, 1.15)
SWITCH = (20.3, 53.2, 6.0)
SOCKET2 = (-29.8, 52.0, 74.6)  # P2 for the display's flat lead: its open side, lower and upper end
P2_PINS = (20, 1.0)
J1 = ((28.8, 69.6), (28.8, 75.2))  # red and black lead of the sounder
SOUNDER = (5.8, 57.2, 9.8)
SPRINGS = ((-17.6, 39.9), (-17.6, 28.4))  # solder joints of the two springs (J3)
VR1 = [(26.6, 55.6 + 1.9 * i) for i in range(5)]

# rear side of the display: driver board, seen from behind like the rest. SCALED roughly from two small frames (6sOor8-CGVA 00m59s, 01m00s)
REAR = (-36.4, 21.5, 34.6, 112.8)
DRIVER = [(-35.8, 47.2), (34.0, 47.2), (34.0, 111.9), (-35.8, 111.9)]
DRIVER_Y = (-13.2, -12.1)  # its two sides in palm_unit's y
SOPS = [
    (-2.2, 66.0, 10.0, 5.4, 8),
    (9.0, 66.0, 8.6, 5.4, 7),
    (-3.0, 57.0, 8.6, 5.4, 7),
]  # u, z, length, width, legs a side
DRIVES = [(-9.6 + 4.6 * i, 90.0) for i in range(6)]  # row of six under the upper tape
PASSIVES = [
    *((u, 53.5 + 2.6 * i) for u in (-12.6, -10.2) for i in range(8)),
    *((u, 53.4 + 2.6 * i) for u in (5.0, 8.2, 11.4, 14.6) for i in range(3)),
]
NOTCH = (102.4, 1.6)  # the memory card's two half-round notches for the latches: z, radius

# silkscreen: text, u, z, height, turn
PRINT = [
    ("P2", -31.9, 77.4, 1.3, 0), ("C1", -11.6, 76.0, 1.5, 0), ("C2", -18.7, 52.7, 1.5, 0), ("L3", -22.0, 51.2, 1.5, 0), ("P1", 20.2, 75.6, 1.4, 0), ("R78", 23.4, 72.4, 1.4, 90),
    ("J1", 32.0, 72.4, 1.6, 90), ("VR1", 22.4, 66.2, 1.5, 0), ("C10", 17.6, 63.3, 1.5, 0), ("U1", 11.8, 48.6, 1.5, 0), ("S2", 15.6, 49.6, 1.4, 90), ("R111", 27.0, 48.0, 1.3, 0),
    ("J3", -15.9, 25.0, 1.4, 90), ("C5", -21.5, 26.9, 1.4, 0), ("U53", -23.4, 15.6, 1.5, 90), ("L2", -18.0, 16.6, 1.5, 90), ("R79", -31.4, 21.75, 0.75, 0), ("Q5", -29.3, 9.0, 1.2, 0),
    ("R74M", -25.6, 10.6, 1.4, 90), ("R74L", -23.45, 10.6, 1.4, 90), ("R75M", -21.3, 10.6, 1.4, 90), ("R75L", -19.15, 10.6, 1.4, 90), ("FB2", -13.2, 16.8, 1.5, 90), ("J4", -13.2, 12.2, 1.4, 90),
    *((f"Z{8 - i}", -7.2 + 2.28 * i, 12.7, 1.5, 90) for i in range(8)), ("R97", 17.4, 14.8, 1.3, 90), ("R99", 14.5, 9.0, 1.3, 0),
    ("R4L", 17.0, 9.2, 1.1, 90), ("R4M", 19.35, 9.2, 1.1, 90), ("C8", 21.9, 8.6, 1.1, 0), ("C9", 24.3, 8.6, 1.1, 0), ("C6", 26.8, 8.6, 1.1, 0), ("C68", 32.2, 11.95, 1.0, 0),
    ("U2", 18.4, 17.6, 1.2, 0), ("Q4", 29.3, 18.1, 1.0, 0),
]  # fmt: skip
STEPS = [
    "Pull out the stylus and turn the handheld round",
    "Slide off the battery cover and take out the two cells",
    "Slide off the memory door",
    "Undo the three screws",
    "Open the back like a book",
    "Free the memory card and lift it out",
    "Take the front off",
    "Unplug the display and lift the main board off",
    "Take off the buttons and turn the display to the front",
]
