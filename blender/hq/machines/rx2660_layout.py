"""Places inside the HP Integrity rx2660: plain data in millimetres, in the server's own frame (middle x = 0, bezel face y = -330.35,
rear wall y = 330.35, underside z = 0). The system board follows a photo of board AB419 from the rear, solved from its vanishing
point and the known rear sockets, checked against four square chips and a second photo. Sources: rx2660.sources.md, "Inside".
"""

import random

ZB = 8.0  # component side of the system board
BOX = (-210.0, -153.0, 100.0, 330.0)

# clockwise from the front right corner; the notches on the left clear the power bay's fixings
OUTLINE = [(99, -152), (99, 304), (69, 304), (69, 329.6), (46, 329.6), (46, 306), (6, 306), (6, 328), (-209, 328), (-209, 194), (-178, 194), (-178, 130),
           (-203, 130), (-203, 93), (-196, 82), (-189, 49), (-205, 40), (-205, -152)]  # fmt: skip

DIMM_A = [(x, -82.0) for x in (-163, -173, -183, -193)]
DIMM_B = [(x, 2.0) for x in (-98, -109, -120, -131)]
DIMMS = DIMM_A + DIMM_B
FITTED = [(-163, -82.0), (-183, -82.0), (-98, 2.0), (-120, 2.0)]  # which slots are filled is an estimate
STRIPS = [-94 - 8.2 * i for i in range(6)]  # grey air guides before the second group

CAGE = (-77.0, 87.0, -146.0, 22.0, ZB + 0.4, 54.0)  # processor cage
CPUS = [(-36.0, "PROCESSOR 1"), (46.0, "PROCESSOR 0")]  # middle of a module, words pressed into the plate

RISER_SLOT = (91.0, -5.0, 123.0)
SAS = [(91.0, 128.0, 184.0, "CHANNEL 0"), (91.0, 196.0, 251.0, "CHANNEL 1")]
HEADER = (80.0, 254.0, 288.0)
CARD_SLOTS = [(30.0, 208.0, 270.0), (-1.5, 190.0, 278.0)]  # slot of an optional disk controller
LEVERS = [(2.0, 183.0), (-3.0, 291.0)]
POWER = (-119.0, 101.0, 96.0)  # connector of the power backplane
IDC = (-178.0, 130.0, 186.0)

# x, y, wide, deep, thick, picture
CHIPS = [(47, 177, 31, 31, 2.4, "sas"), (-13, 172, 26, 26, 2.2, "pink"), (-66, 175, 26, 26, 2.2, "pink"), (-75, 220, 27, 27, 2.2, "ati"), (-74, 259, 27, 27, 2.2, "nic"), (-147, 253, 27, 27, 2.2, "bga"),
         (-178, 220, 28, 28, 2.6, "qfp"), (-73, 287, 24, 18, 2.4, "qfp"), (56, 228, 25, 25, 2.4, "qfp"), (-37, 128, 16, 13, 1.8, "qfp"), (-88, 136, 20, 14, 2.0, "qfp"), (-114, 142, 13, 13, 1.8, "white1"),
         (-133, 142, 13, 13, 1.8, "white1"), (-145, 169, 13, 14, 1.8, "qfp"), (-138, 196, 13, 10, 1.6, "qfp"), (-118, 219, 12, 20, 1.4, "tsop"), (-45, 253, 15, 19, 1.6, "tsop"), (-102, 259, 13, 20, 1.4, "tsop"),
         (-119, 259, 17, 19, 1.8, "white1"), (-193, 244, 18, 12, 1.4, "tsop"), (-193, 261, 17, 13, 1.8, "white1"), (-172, 279, 14, 13, 1.6, "qfp"), (36, 281, 17, 14, 4.2, "mag"), (54, 281, 15, 14, 4.2, "mag"),
         (-34, 228, 8, 9, 2.4, "blank"), (-39, 270, 9, 9, 2.4, "blank"), (-28, 282, 8, 9, 2.4, "blank"), (-105, 235, 9, 9, 2.4, "blank"), (-170, 257, 10, 9, 2.4, "blank"), (-110, 104, 20, 8, 1.8, "blank"),
         (70, 146, 18, 6, 1.6, "blank"), (50, 146, 14, 6, 1.6, "white1")]  # fmt: skip
CANS = [
    (-60, 148),
    (-86, 153),
    (-90, 181),
    (-46, 181),
    (-17, 191),
    (-43, 207),
    (-43, 216),
    (-167, 236),
    (-121, 235),
    (-46, 281),
    (-54, 273),
    (-3, 82),
    (-83, -11),
    (-140, -18),
    (-143, 19),
    (-153, -62),
    (-85, 33),
]
BLACK = [
    (72, 116),
    (46, 112),
    (76, 38),
    (44, 38),
    (-42, 33),
    (-79, 297),
    (-88, 297),
    (-140, 113),
    (-166, 113),
    (-100, 113),
]
VRMS = [
    (66, 54, 30),
    (28, 59, 34),
    (-26, 54, 30),
    (57, 100, 30),
    (32, 102, 32),
]  # small upright power boards: x, y, long
WHITE = [
    (-79, 52, 9, 12, 12),
    (-162, 72, 24, 13, 13),
    (92.8, -139, 9.6, 22, 13),
    (-152, 24, 14, 6, 2),
    (-20, 132, 13, 8, 6),
]  # x, y, wide, deep, high
RED = (-14, 130)
TANTS = [(-23, 183), (-31, 170), (66, 160), (12, 140)]
HOLES = [(-21, 269), (-19, 146), (69, 150), (92, -72), (92, -104)]
KEYS = [
    (-103, 290),
    (-202, 296),
    (-202, 205),
    (-101, 167),
    (89, 288),
    (92, 22),
    (92, -122),
]  # keyholes on the chassis studs
SINKCARD = (-181.0, 27.0, 44.0)  # memory power board, upright, along y
WORDS = [(92, -90, "DISK BACKPLANE POWER", 2.0, 90), (97, 60, "45 ohms", 2.0, 90), (97, 218, "SAS DISK BACKPLANE", 2.0, 90), (14, 232, "SLOT 4", 2.4, 90), (-150, 44, "DIMMS", 2.4, 0)]  # fmt: skip


def boxes():
    out = [
        (CAGE[0] - 2, CAGE[2] - 2, CAGE[1] + 2, CAGE[3] + 2),
        (84, -153, 100, 300),
        (POWER[0] - 50, 92, POWER[0] + 50, 109),
        (IDC[0] - 6, 128, IDC[0] + 8, 189),
        (-190, 0, -174, 52),
        (-140, -150, -90, -66),
    ]

    def add(x, y, w, h, g=1.0):
        out.append((x - w / 2 - g, y - h / 2 - g, x + w / 2 + g, y + h / 2 + g))

    for x, y in DIMMS:
        add(x, y, 7.4, 142)
    for q in (*CHIPS, *WHITE):
        add(*q[:4])
    for x, y in (*CANS, *BLACK, *HOLES, *KEYS, *LEVERS):
        add(x, y, 11, 11)
    for x, y, ln in VRMS:
        add(x, y, 14, ln)
    for x, y0, y1 in (*CARD_SLOTS, HEADER):
        add(x, (y0 + y1) / 2, 9, y1 - y0 + 4)
    for x, y in TANTS:
        add(x, y, 8, 6)
    for x, y, t, mm, turn in WORDS:
        n = len(t) * mm * 0.75
        add(x, y, *((mm + 1, n) if turn else (n, mm + 1)))
    add(-105, 322, 220, 22)
    add(58, 316, 20, 32)
    return out


def inside(x, y, pts=OUTLINE):
    hit = False
    for (a, b), (c, d) in zip(pts, [*pts[1:], pts[0]], strict=True):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            hit = not hit
    return hit


KINDS = (
    (1.7, 0.9, "tan"),
    (1.7, 0.9, "chip"),
    (2.2, 1.3, "tan"),
    (1.7, 0.9, "chip"),
    (3.4, 1.8, "chip"),
    (2.6, 2.4, "chip"),
)
FIELDS = (
    (-206, 130, 60, 305, 0.7),
    (-70, 26, 84, 130, 0.9),
    (-150, 40, -74, 98, 0.5),
    (0, 200, 80, 300, 0.5),
    (-206, -150, -134, 40, 0.3),
)


def small(fields=FIELDS, pts=OUTLINE, taken=None, seed="madison", per=5.0):
    """Chip capacitors and resistors in short rows: (x, y, wide, deep, colour). How thickly follows the photo, single places are drawn
    by lot, always the same way."""
    rng, taken, out = random.Random(seed), list(boxes() if taken is None else taken), []
    for x0, y0, x1, y1, thick in fields:
        for _ in range(int((x1 - x0) * (y1 - y0) * thick / per / 3)):
            a, b, c = KINDS[min(5, int(rng.triangular(0, 6, 0.6)))]
            if rng.random() < 0.5:
                a, b = b, a
            x, y, along = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.random() < 0.5
            for i in range(rng.choice((1, 2, 3, 4, 6))):
                p = (x + i * (a + 0.8), y) if along else (x, y + i * (b + 0.8))
                q = (p[0] - a / 2 - 0.3, p[1] - b / 2 - 0.3, p[0] + a / 2 + 0.3, p[1] + b / 2 + 0.3)
                if not all(inside(u, v, pts) for u in (q[0] - 1, q[2] + 1) for v in (q[1] - 1, q[3] + 1)):
                    break
                if any(q[0] < t[2] and q[2] > t[0] and q[1] < t[3] and q[3] > t[1] for t in taken):
                    break
                taken.append(q)
                out.append((*p, a, b, c))
    return out


# --- fans --------------------------------------------------------------------------------------------------

FZ = 20.4  # upper face of both fan boards
FANS = [(x, y) for y in (-259.0, -209.0) for x in (-172.0, -106.0, -40.0, 26.0)]
FANS2 = [(x, y) for y in (-113.0, -63.0) for x in (126.6, 183.9)]
FAN_BOARD = (-208.0, -300.0, 58.0, -157.0)
FAN_BOARD2 = (100.5, -142.0, 212.6, -36.0)

# --- disk backplane: x and z, seen from the front ------------------------------------------------------------

BP = (66.0, 5.0, 208.0, 80.0)
BP_Y = -186.0
BP_X = [74.9 + 17.86 * i for i in range(8)]
DISK_END = -200.0

# --- I/O backplane: y and z, seen from the right, parts towards the viewer -------------------------------------

RISER_X = 91.8
RISER = [
    (-15, 25),
    (-4, 25),
    (-4, 14),
    (58, 14),
    (58, 17),
    (61, 17),
    (61, 14),
    (122, 14),
    (122, 25),
    (304, 25),
    (304, 80),
    (-15, 80),
]
RISER_BOX = (-15, 14, 304, 80)
RISER_SLOTS = [72.0, 49.0, 31.0]
RISER_Y = (156.0, 284.0)
YELLOW = [(110, 70), (112, 50), (94, 33)]  # chips in yellow frames

# --- power backplane: x and z, seen from the rear ------------------------------------------------------------

PB = (-206.0, 25.0, -38.0, 76.0)
PB_Y = 107.0
PSU_Y = 121.0
