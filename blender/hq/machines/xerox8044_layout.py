"""Places and sizes of the Xerox 8044 printer, millimetres: x right, y to the rear, z up, origin on the floor in the middle of the footprint.

SCALED from two pictures whose cameras were solved with the published box of 910 x 560 x 660: Xerox's colour photo of 1982 (P) and figure 2-17
of the service manual 600P88767 (F). Where they differ the photo wins. What has another source or none is said at the line; the rest of the
story is in xerox8044.sources.md.
"""

import math

W, D, H = 280.0, 330.0, 910.0  # half width, half depth, height: MEASURED (brochure page 4)
Z0 = 43.0  # lower edge of the covers
DOOR_TOP, LID = 834.0, 842.0  # the dark seam lies between them
LIP, RIDGE = 894.0, -262.0  # upper front edge of the top cover; y where its flat part begins
TILT = math.degrees(math.atan2(H - LIP, RIDGE + D))
DOOR_BACK = -292.0
SIDE_T = 18.0  # thickness of the side covers
SIDE_Y = (-284.0, 300.0)
REAR_Y = (304.0, 322.0)

# front recess: half width, z, z at the face; the same at the red panel; its depth
RECESS = (232.0, 314.0, 660.0)
FLOOR = (200.0, 352.0, 526.0)
DEEP = -275.0
GRILLE = (25, -179.0, 14.95, 6.0, 549.0, 631.0)  # count, first x, pitch, width, z
HOLE = [(-130, 490), (-130, 441.5), (-77, 441.5), (-77, 383), (187, 383), (187, 430), (136, 430), (136, 490)]
# cassettes: x, x, z, z of the front; what the label says
TRAYS = [((-119.0, 130.0, 448.0, 481.0), "8", "11"), ((-65.0, 184.0, 392.0, 425.0), "8", "14")]
TRAY_Y = (-276.5, 120.0)  # front all but flush with the red panel (P: black all round it); length ESTIMATE: room for a 14-inch sheet
TAB = (129.0, 231.0, 1.0, 22.5)  # paler field on the cassette front, from its lower left corner
LEVER = (-68.0, 10.0, -318.0, 432.0, 10.0)  # x, x, front end, z, thickness
STRIP = (-231.0, -121.0, 784.0, 799.0)

# console on the slope of the top cover: x, x, y, y
CONSOLE = (-125.0, 245.0, -325.0, -273.0)
WINDOW = (-113.0, -77.0, -314.0, -290.0)
KEYS = {str((i + 1) % 10): (-57 + 20.4 * (i % 5), -294 if i < 5 else -314) for i in range(10)}
KEYS |= {"C": (44, -304), "on": (122, -294), "off": (122, -314), "test": (216, -302)}
KEY = 14.6
LAMPS = {"lamp_online": (107.5, -294), "lamp_offline": (107.5, -314)}
CARDS = (-258.0, -131.0, -322.0, -250.0)
ACCESS = (116.0, -190.0, 177.0)  # the toner cover in the top: left edge, y, y

# left side: slots in the top cover and in the side cover, the opening of the output bin (P; F draws it twice as high)
SLOTS_LID = (20, 240.0, -22.2, 867.0, 895.0)
SLOTS_SIDE = (21, 243.0, -21.9, 783.0, 829.0)
OPENING = (-205.0, 242.0, 552.0, 752.0)
RAMP = [(-277.0, 552.0), (-201.0, 601.0)]  # louvred floor under the tray, x and z
EDGE = (-276.0, 650.0)  # outer edge of the output tray, x and z: the two pictures agree within 4 mm
SLOPE = math.radians(7.0)  # of the tray: ESTIMATE, low enough for the sheet to be read from beside the machine
EXIT = -56.0  # x of the inner wall with the exit slot: ESTIMATE, room for 8 1/2 inches
THICK = 3.0
PAPER = (215.9, 279.4)
SHEET_X, SHEET_Y = -270.5, 18.0  # outer edge and middle of the sheet

# rear, figure 2-6
MESH = (-145.0, -5.0, 662.0, 800.0)
NOTCH = (132.0, 54.0, 46.0)  # middle, width, height of the cable notch

# frame and engine: front plate, rear plate; all depths and most forms inside are ESTIMATE
FP, RP = -246.0, 270.0
ENGINE = (-135.0, 132.0, 488.0, 672.0)  # opening in the front plate
PSU = (-143.0, 58.0, 92.0, 248.0)
CASTERS = [(sx * 226.0, y) for sx in (-1, 1) for y in (-262.0, 262.0)]
DRUM = (75.0, 622.0, 40.0)
SCANNER = (-225.0, 95.0, 768.0, 826.0)
FAN = (-56.0, 704.0, 98.0)
PULLEYS = {
    "motor": (175, 116, 19),
    "a": (198, 629, 17),
    "big": (109, 512, 31),
    "b": (14, 446, 18),
    "c": (100, 389, 18),
    "d": (147, 314, 17),
    "e": (80, 644, 17),
    "f": (-81, 522, 14),
}


def slope(y):
    """Height of the top cover's front slope."""
    return LIP + (y + D) * (H - LIP) / (RIDGE + D)


def tray(x, up=0.0):
    """Height of the tray's upper face, or `up` above it."""
    return EDGE[1] + THICK + (x - EDGE[0]) * math.tan(SLOPE) + up


def sheet():
    """Outer and inner edge of the printed sheet, (x, z)."""
    w = PAPER[0] * math.cos(SLOPE)
    return [(x, tray(x, 0.6)) for x in (SHEET_X, SHEET_X + w)]


def board():
    """Plain logic board: no photo shows one, so its chips carry no names."""
    from machines.ibm5160_layout import Board

    w, h = 190.0, 240.0
    b = Board("x44", w, h, [(0, 0, 0, 0), (w, 0, w, 0), (w, h, w, h), (0, h, 0, h)])
    for r in range(7):
        for c in range(4):
            b.dip(30 + 43 * c, 26 + 31 * r, 16 if (r + c) % 3 else 14, "", 90)
    b.many("tantblue", [(30 + 43 * c, 41.5 + 31 * r) for r in range(6) for c in range(0, 4, 2)], 0)
    return b
