"""Places on the outside of the hp workstation c3700, in the machine's own frame: x 0 in the middle and to the right seen from the
front, y 0 in the plane of the bezel's front corners and to the rear, z 0 the desk. Millimetres.

Front: the isometric line drawing of HP's service handbook (figure 1, solved from the width and the height), details from a photo
straightened with eight points of that drawing. Rear: the handbook's orthogonal drawing at 8.735 pixels a millimetre.
Sources: c3700.sources.md.
"""

HALF, TOP = 114.5, 445.0
BOW = 9.5  # the front's middle stands this far ahead of its corners
REAR = 498.6  # rear edge of the cover
R = 493.6  # bare rear plate, drawn in from that edge
POCKET = 481.0  # plate of the card slots

# --- front: x0, x1, z0, z1 ------------------------------------------------------------------------------------
IN = 101.65  # half width of the openings
NAME = (-42.4, 42.4, 425.4, 439.2)
LOUVERS = [(-IN, IN, 405.2, 420.1), (12.9, IN, 384.8, 399.6), (12.9, IN, 364.3, 379.1)]
LOUVERS += [(-IN, IN, 253.8 - 20.03 * i - 14.8, 253.8 - 20.03 * i) for i in range(11)]
CONTROL = (-IN, 3.9, 364.3, 399.6)
DRIVES = (-IN, IN, 265.2, 349.3)
FOOT_TOP, FOOT_CUT = 33.4, 21.0
LATCHES = (356.8, 90.8)  # release buttons on the right side, z
LATCH_Y = 10.8

FACE = 4.0  # depth of the drives and the blue frame
CD = (-86.8, 61.6, 305.4, 347.2)
DOOR = (-79.8, 54.6, 328.2, 344.7)
JACK, PIN = (-68.7, 314.4), (-4.8, 326.3)
WHEEL, LAMP, EJECT = (-56.4, -41.8, 313.2, 317.2), (-33.7, -26.5, 314.6, 317.1), (31.9, 48.4, 313.2, 317.9)
PILLAR = (-99.9, -89.4, 267.6, 347.2)
LOCK = (63.4, 100.4, 305.0, 347.2)
KEY = (82.3, 326.2, 7.9)
STRIP = (-88.9, 15.0, 296.2, 304.4)
BLANK = (-88.2, 14.3, 268.0, 294.9)
VENT = (16.2, 100.4, 267.6, 304.0)
VENTS = [(27.3, 90.2, 288.8, 295.8), (27.3, 90.2, 276.6, 283.8)]

LEAN = 0.24  # the control panel leans back by this much for each millimetre of height
BUTTON = (-95.4, -85.6, 375.0, 389.0)
LCD = (-77.6, -8.4, 373.8, 391.2)
GLASS = (-74.6, -11.6, 376.7, 388.0)

# --- rear -----------------------------------------------------------------------------------------------------
PITCH, HOLE = 6.41, 2.78  # punched field: step in a row, radius


def rows():
    """The punched field as (x, z), read row by row from the drawing."""
    out = []
    for i in range(22):  # beside the card slots
        even = i % 2 == 0
        n, x = (11, -97.98) if i == 2 else (12, -104.28 if even else -101.07)
        out += [(x + 6.307 * k, 434.5 - 5.462 * i) for k in range(n)]
    ends = [(-57.11, 8), (-60.2, 13), (-63.4, 14), (-66.5, 15), (-69.7, 16), (-72.79, 17), (-76.0, 18), (-79.09, 19), (-76.0, 19), (-79.09, 19), (-76.0, 19), (-79.09, 19), (-76.0, 19), (-79.09, 19), (-76.0, 18), (-72.79, 17), (-69.7, 16),
            (-66.5, 15), (-63.4, 14), (-60.2, 13), (-57.11, 11), (-60.2, 11), (-63.4, 11), (-72.79, 13), (-76.0, 14), (-79.09, 15), (-82.29, 16), (-85.39, 17), (-88.59, 18), (-91.68, 19), (-94.89, 19), (-91.68, 19), (-94.89, 19), (-91.68, 19), (-94.89, 19),
            (-91.68, 19), (-88.59, 18), (-85.39, 17), (-82.29, 16), (-79.09, 15), (-76.0, 14), (-72.79, 13), (-69.7, 12)]  # fmt: skip
    for i, (x, n) in enumerate(ends):  # before the two fans
        out += [(x + 6.307 * k, 296.2 - 5.462 * i) for k in range(n)]
    return out


FANS = ((-20.7, 241.3), (-36.6, 120.8))  # middles; 120 x 120 x 38 mm
RIVETS = [
    (31.6, 294.3),
    (-73.6, 294.3),
    (31.6, 189.2),
    (-73.6, 189.2),
    (16.6, 173.7),
    (-88.4, 173.7),
    (16.6, 68.5),
    (-88.4, 68.5),
]
HOLES = [(44.8, 291), (44.8, 279), (44.8, 270), (45, 215), (44.8, 160), (44.2, 105.6), (44.8, 51.8), (44.8, 30.9), (45.8, 18.2), (105.2, 19.3), (-86.6, 248), (-86.6, 205.6), (-37, 309.2),
         (-24.8, 50.8), (-24.8, 34.6), (-39.5, 53), (-57, 53), (-74.4, 53), (-91.8, 53), (-39, 17), (-48, 14), (-68.8, 10.4), (-81.4, 9.8)]  # fmt: skip
THUMBS = [(-107.4, 421.4), (-107.4, 24.6)]

SLOT_X = (-15.2, 84.6)
SLOTS = [(416.0 - 20.32 * i, 428.3 - 20.32 * i) for i in range(6)]  # lower and upper edge, slot 1 on top
BARS = [412.0 - 20.32 * i for i in range(5)]
CAGE = (-15.2, 112.0, 305.6, 441.0)  # the pocket of the slots
FLANGE_HOLES = [(-24.2, z) for z in (432.3, 408.7, 385.0, 361.5, 338.0, 314.2)]
LEDGE_HOLES = [(x, 300.0) for x in (101.9, 81.2, 60.4, 39.8, 18.8, -1.9)]

IO = (54.0, 98.0, 23.0, 286.0)  # connector plate of the system board
COM = ((85.6, 270.9), (66.4, 270.9))  # serial 2, serial 1
USB = ((87.5, 245.0), (79.2, 245.0))
TOC = (87.9, 230.2)
LAN = (85.8, 212.7)
PAR = (85.6, 172.6)
AUDIO = [(84.7, z) for z in (137.8, 125.3, 112.4, 99.7)]  # line in, line out, microphone, headphones
LVD, NSE = (87.4, 56.6), (66.4, 62.5)
SIGNS = (98.6, 112.2, 25.0, 293.0)
LOCKSIGN = (-111.0, -96.6, 112.0, 278.0)
INLET = (-77.6, 36.3)
CARD = SLOTS[1]
DVI, STEREO, VGA = 6.6, 32.6, 59.0  # x of the sockets on the graphics card's bracket


def bow(x):
    return -BOW * (1 - min(1.0, abs(x) / HALF) ** 2.2)


def seam(x):
    """Rear edge of the bezel's top, where the cover begins."""
    return 22.0 + 15.0 * (1 - min(1.0, abs(x) / HALF) ** 2)
