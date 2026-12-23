"""DEC PDP-7: all measures in millimetres. x = 0 in the middle of the middle bay, y = 0 the plane of the outer bays' front, floor z = 0, front -Y.
Where each number comes from: pdp7.sources.md. The two printed panels are laid out in the pixels of the figures of DEC F-77A (`PX` mm each)."""

import math

W, H, D = 1568.4, 1756.0, 687.4
END = 27.0  # end panel
BAY = (W - 2 * END) / 3
MID = -157.9  # front edge of the middle bay
IN = 482.6  # panels of 19 inches
FACE = -147.0  # front of the panels in the middle bay

# heights, from two solved photographs
STRIP1, STRIP0 = 1414.0, 1376.0  # name strip
CTRL0 = 1332.0  # lower edge of the DECtape control strip
TAPE0 = 1108.0  # lower edge of the DECtape unit
READ0 = 918.0  # floor of the tape reader's niche
NOTCH = (992.0, 1042.0)  # cut-outs in the sides for the tape
TABLE = 702.0
KICK, MID0 = 201.0, 50.0  # top of the plain metal panel, lower edge of the middle bay
HEAD = 1601.0  # lower edge of the panels on top of the outer bays
DOOR0, DOOR1 = 78.0, 1586.0
SKIRT = 56.0
RTAPE1 = 868.0  # top of the DECtape unit in the right-hand bay
RTAPE0 = RTAPE1 - (STRIP0 - TAPE0)
RDOOR1 = RTAPE0 - 24.0

# operator console: a sloping panel
SLOPE = 15.0
CON = (IN - 1.0, 211.0)
CON_TOP = (0.0, -98.0, 911.0)

PX = 0.311
CX, CY0 = 838.0, 275.0 - 29.0 / PX  # figure 2-1: middle, top edge
IX, IY0 = 837.5, 1247.0 - 47.0 / PX  # figure 2-2
IND = (IN + 18.0, H - 8.0 - HEAD)

BLOCK = 104.2  # three lamps


def triples(x0, n):
    return [(x0 + BLOCK * i, 101.5, 3) for i in range(n)]


# (x, width, lamps), y of the lamps, pattern; figure 2-1. The lit pattern follows the running machine at the Living Computers museum.
LAMPS = [
    (triples(214, 6), 275, "111111100111111111"),
    (triples(214, 6), 354, "111011111111101111"),
    (triples(214, 6), 433, "110111111000000000"),
    (
        [
            (908, 32, 1),
            (943, 32, 1),
            (977, 32, 1),
            (1046, 33, 1),
            (1116, 32, 1),
            (1185, 32, 1),
            (1254, 32, 1),
            (1323, 137, 4),
        ],
        275,
        "01110001111",
    ),
    (triples(944, 5), 354, "000101100110111"),
    (triples(944, 5), 433, "000101111111111"),
]
SWITCHES = [(triples(214, 6), 510, "000000000000000000"), (triples(944, 5), 510, "001111100111001")]
PAIRS = [(643, 599, "TRAP", 0, 0), (761, 599, "EXTEND", 0, 0), (911, 599, "PUNCH FEED", 0, None), (1030, 599, "SINGLE STEP", 0, 0),
         (1148, 599, "SINGLE INST", 0, 0), (1267, 599, "REPEAT", 0, 0), (1386, 599, "POWER", 1, 1)]  # fmt: skip
KEYS = [(230.5, "START"), (350, "STOP"), (469, "CONTINUE"), (588, "EXAMINE"), (707.5, "DEPOSIT"), (825.5, "READ - IN")]
KEY_Y = 747.5
KNOBS = [(1058, 752), (1218, 752)]
LOCK = (1445, 745.5)
CON_TEXT = [("MEMORY BUFFER", 525, 240), ("ACCUMULATOR", 526, 320), ("MULTIPLIER QUOTIENT", 526, 398), ("ACCUMULATOR", 526, 476), ("LINK", 923, 240),
            ("PIE", 958, 240), ("RUN", 993, 240), ("FETCH", 1062, 240), ("DEFER", 1131, 240), ("EXECUTE", 1201, 240), ("BREAK", 1269, 240),
            ("INSTRUCTION", 1391, 240), ("PROGRAM COUNTER", 1200, 318), ("MEMORY ADDRESS", 1200, 397), ("ADDRESS", 1200, 476), ("SPEED", 1134, 702),
            ("EXAMINE", 588, 790), ("NEXT", 588, 806), ("DEPOSIT", 706, 790), ("NEXT", 706, 806)]  # fmt: skip

# figure 2-2, lamps of the indicator panel
IB = 106.0


def threes(x0, n, last=0):
    out = [(x0 + IB * i, 103.0, 3) for i in range(n)]
    return out + ([(x0 + IB * n, 32.0 if last == 1 else 68.0, last)] if last else [])


ILAMPS = [
    (threes(210, 5, 1), 1247, "0001000000000000"),
    (threes(209, 5, 1), 1328, "1101111000000000"),
    ([(1123, 33, 1), (1192, 68, 2), (1262, 102, 3), (1366, 102, 3)], 1248, "010001111"),
    ([(984, 32, 1), (1054, 32, 1), (1123, 33, 1), (1192, 68, 2), (1262, 102, 3), (1366, 102, 3)], 1328, "10010000001"),
    (
        [
            (208, 33, 1),
            (243, 33, 1),
            (314, 33, 1),
            (385, 33, 1),
            (420, 33, 1),
            (631, 33, 1),
            (702, 33, 1),
            (772, 33, 1),
        ],
        1408,
        "10010000",
    ),
    ([(843 + 105 * i, 102, 3) for i in range(6)], 1408, "110000000000000001"),
]
ITEXT = [("BREAK STARTED", 491, 1217), ("CHANNEL ON", 491, 1298), ("READ", 242, 1378), ("INH", 331, 1378), ("WRITE", 419, 1378), ("RUN", 649, 1378),
         ("BINARY", 720, 1378), ("FLAG", 789, 1378), ("P T R BUFFER", 1157, 1378), ("ACT", 999, 1297), ("BINARY", 1070, 1297), ("FLAG", 1138, 1297),
         ("P T P BUFFER", 1329, 1297), ("FLAG", 1138, 1217), ("T T BUFFER", 1330, 1217)]  # fmt: skip


def spots(row):
    """Middles of the lamps or switches of a row, in figure pixels."""
    blocks, y, bits = row
    out = []
    for x, w, n in blocks:
        step = 34.6
        out += [(x + w / 2 + (i - (n - 1) / 2) * step, y) for i in range(n)]
    return list(zip(out, bits, strict=True))


def con(x, y):
    """Figure 2-1 -> (across, down) in mm from the middle of the console's top edge."""
    return (x - CX) * PX, (y - CY0) * PX


def ind(x, y):
    return (x - IX) * PX, (y - IY0) * PX


# DECtape Type 555, from the left edge and the top of the control strip
HUBS = (81.0, 186.0, 295.0, 400.0)
HUB_Z = 134.0 + 44.0 - 0.5
HEADS = (133.0, 346.0)
TOGGLES = (63.0, 139.0, 336.0, 413.0)
DIALS = (190.0, 284.0)
LAMP = 238.0

# table, half plan: (x, y); right angles at the end of the wing
T0, T1 = 172.0, 663.0
WING = [(303.0, -T0), (875.5, -501.0), (663.0, -869.0), (306.0, -T1)]
THICK = 48.0

# teleprinter: Teletype Model 33 KSR
TW, TD, TH = 473.0, 470.0, 212.7
STAND = 625.0
TURN = 30.0
TIP = (-290.0, -1222.0)  # floor point between the tips of the feet


def keyrows():
    """(legend, x, row, width) of the keyboard, x of the key's middle from the middle of the machine."""
    u, x0 = 19.05, -175.0
    r1 = ["1|!", '2|"', "3|#", "4|$", "5|%", "6|&", "7|'", "8|(", "9|)", "0", ":|*", "-|=", "HERE;IS"]
    r2 = ["ALT;MODE", "Q", "W", "E", "R", "T", "Y", "U", "I|TAB", "O|\u2190", "P|@", "LINE;FEED", "RE-;TURN"]
    r3 = ["CTRL", "A", "S", "D", "F", "G|BELL", "H", "J", "K", "L", ";|+", "RUB;OUT"]
    r4 = ["SHIFT", "Z", "X", "C", "V", "B", "N|\u2191", "M", ",|<", ".|>", "/|?", "SHIFT"]
    out = [(s, x0 + u * i, 0, 1) for i, s in enumerate(r1)] + [(s, x0 - 10 + u * i, 1, 1) for i, s in enumerate(r2)]
    out += [(s, x0 - 7 + u * i + (0 if i else -2), 2, 1 if i else 1.25) for i, s in enumerate(r3)] + [
        ("REPT", x0 + 229, 2, 1),
        ("BREAK", x0 + 248, 2, 1),
    ]
    return out + [
        (s, x0 + 3 + u * i + {0: -2, 11: 2}.get(i, 0), 3, 1.25 if i in (0, 11) else 1) for i, s in enumerate(r4)
    ]


def rad(a):
    return math.radians(a)
