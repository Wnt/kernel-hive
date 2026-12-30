"""Where everything sits inside the Silicon Graphics 540.

Two sources give the places. Figure 2-6 of the owner's guide (007-3882-001) shows the open machine straight from the side; `fig` reads
it. A photo of an open machine (sgistuff.net) shows the board itself; `ph` reads it at the depth of the board, where the battery cell,
the PCI sockets and the known height of the slots at the rear agree on 3.35 pixels a millimetre. Where the two differ (the drawing sets
the processors some 25 mm higher) the photo is followed. Depths from the board towards the open side are ESTIMATED from standard sizes.

Everything is built in the plane of that figure: x from the steel rear wall to the front, y up from the floor, z from the grey side
towards the open one. `sgi540_open` turns it into the machine's frame.
"""

from machines.indy.layout import Board

from machines.fuel.layout import scatter

WALL = 110.0  # x of the machine at z 0
Z = 13.0  # upper face of the system board
OPEN = 196.0  # sheet round the open side
SIDE, TOP = 8.0, 507.0  # rear and upper edge of the board


def fig(cx, cy):
    """Figure 2-6, twice enlarged."""
    return (cx - 163.2) / 2.262, (1580 - cy) / 2.262


def ph(px, py):
    """Board photo -> page of the board: x from its rear edge, y down from its upper edge."""
    return 47 + (px - 270) / 3.35, 9 + (py - 697) / 3.35


def on(x, y):
    """Page of the board -> plane."""
    return SIDE + x, TOP - y


MAIN = Board((454.0, 471.0), (SIDE, TOP, Z))
EDGE = [(0, 0), (0, 438), (318, 438), (318, 471), (454, 471), (454, 300), (430, 300), (430, 0)]

ISP = ("QLogic", "ISP1080", "2405136", "KOREA")


def _p(px, py, w, h, tall, kind, rot, *lines):
    return (*ph(px, py), w, h, tall, kind, rot, lines)


PARTS = [
    _p(990, 745, 6, 9, 1.8, "ssop:h", 0, "?"), _p(1165, 742, 8, 8, 2, "qfp", 0), _p(890, 830, 9, 18, 2.2, "so:h", 90, "?"), _p(740, 885, 8, 14, 2, "ssop:h", 90, "?"),
    _p(935, 835, 4, 10.5, 3.6, "box:xtal", 90), _p(1225, 795, 12, 6, 4.4, "box:relayyellow", 0), _p(950, 740, 5, 4, 1.6, "ssop:v", 0), _p(230, 1000, 13, 9, 2, "ssop:v", 0, "?"),
    _p(150, 1095, 10, 13, 2.4, "box:pale", 0), _p(172, 1052, 7, 11, 2, "so:h", 0), _p(130, 1055, 10, 10, 2.4, "qfp", 0), _p(268, 1152, 8, 14, 2.4, "so:h", 0, "?"),
    _p(198, 1115, 8, 5, 2.4, "box:pale", 0), _p(318, 1420, 30, 30, 3.6, "qfp", 180, "N", "PC87309", "?"), _p(205, 1392, 15, 15, 2.6, "qfp", 0, "?"), _p(197, 1480, 11, 11, 2.2, "qfp", 0, "?"),
    _p(277, 1517, 10, 11, 2.2, "qfp", 0, "?"), _p(210, 1543, 9, 7, 2, "ssop:v", 0), _p(390, 1555, 24, 24, 2.4, "box:chip", 0, "?"), _p(382, 1340, 4, 10, 3.4, "box:xtal", 90),
    _p(248, 1418, 10, 4, 3.4, "box:xtal", 0), _p(290, 1559, 10, 4, 3.4, "box:xtal", 0), _p(727, 1440, 5, 8, 2, "so:h", 0), _p(803, 1430, 11, 5, 4, "box:tin", 0),
    _p(922, 1948, 31, 31, 2.6, "box:chip", 180, *ISP), _p(880, 2055, 18, 11, 2, "ssop:v", 180, "?"), _p(925, 2108, 19, 8, 2, "ssop:h", 180, "?"), _p(1027, 1886, 11, 18, 2, "so:h", 90, "?"),
    _p(1020, 2020, 11, 9, 2.2, "ssop:v", 0, "?"), _p(1012, 2062, 7, 7, 2, "qfp", 0), _p(793, 1898, 7, 7, 2, "qfp", 0), _p(210, 1985, 6, 5, 1.8, "ssop:v", 0),
    *[_p(x, y, 7, 3.6, 1.6, "so:v", 0) for x, y in ((470, 1997), (585, 1997), (655, 1997), (430, 2066), (585, 2066), (655, 2066))],
    *[_p(1040 + 24 * i, 1080, 5, 3, 1.4, "box:cream", 0) for i in range(3)],
    _p(1125, 922, 5, 7, 2, "so:h", 0), _p(715, 1610, 7, 7, 2, "qfp", 0), _p(1500, 850, 4, 14, 1.6, "ssop:h", 0),
]  # fmt: skip
CANS = [(1075, 945, 1), (1172, 945, 0), (1234, 945, 1), (1296, 945, 1), (1355, 945, 1), (1417, 945, 1), (985, 790, 0), (1033, 790, 0), (870, 705, 0), (705, 1157, 1), (310, 1167, 1),
        (1020, 1110, 1), (1080, 1110, 1), (1138, 1110, 0), (1265, 1110, 0), (1325, 1110, 1), (1050, 1072, 1), (1108, 1072, 1), (1235, 1072, 1), (1293, 1072, 1), (1352, 1072, 1),
        (840, 1293, 1), (783, 1383, 1), (830, 1387, 1), (878, 1403, 1), (730, 1872, 0), (1060, 1938, 0), (1060, 1991, 0), (1107, 1991, 0)]  # fmt: skip
FREE = [(1060, 2064), (1060, 2116), (1107, 2116)]  # places without a capacitor
CAN = 4.9  # their radius
FIELDS = [
    (1130, 797, 11, 4),
    (1335, 787, 9, 5),
    (1310, 910, 14, 4),
    (1020, 910, 6, 4),
    (1455, 910, 5, 5),
    (830, 2115, 5, 3),
    (180, 1975, 3, 9),
    (1085, 2070, 3, 9),
]  # copper squares: middle, columns, rows

DIMM_X = {"a": 91.5, "b": 154.5, "c": 216.5}  # middle of the three columns
DIMM_Y = {"a": (421, 405, 389, 373), "b": (439, 423, 407, 391), "c": (421, 405, 389, 373)}
DIMM = (59.0, 25.0)
SOCKETS = [(DIMM_X[c], y + s * 3.7) for c in "abc" for y in DIMM_Y[c] for s in (1, -1)]  # 24
PCI = [179.0 - 19.85 * i for i in range(6)]
PCI_X = (55.0, 185.0)
CPU = [247.0 + 47.0 * i for i in range(4)]  # foot of each processor, the primary one below
CPU_X = (265.0, 416.0)
RAIL_X = (250.0, 430.0)
VRM = [
    (380, 486),
    (298, 451),
    (380, 451),
    (204, 265),
    (214, 234),
    (297, 234),
    (380, 234),
]  # middle of each regulator's socket
CELL = ph(1202, 697)
FAN = (185.0, 134.0)  # middle of the fan on the shelf: x, z
SHELF = 198.0
GRILLES = (428.0, 310.0)  # heights of the two front fans
DISKS = (145.0, 94.0, 42.0)
DISK_X = (351.0, 452.6)
SUPPLY = (6.2, 160.0, 417.0, 612.0, 48.0, 192.0)  # x, x, y, y, z, z
CAGE = (286.0, 421.0, 514.0, 627.0, 19.0, 176.0)
IDE, FDD, POWER = (140, 228), (209, 491), ((197, 476), (197, 459))
VIDEO = (251.0, 220.0)  # the two boards of the SD1100
GOLD, COOLER = ph(285, 1267), ph(590, 1277)  # heat sinks of the two large chips

VRMB = Board((78.0, 58.0), (0, 0, 0))
VIDEOB = Board((102.0, 152.0), (0, 0, 0))


def points():
    busy = [q[:4] for q in PARTS] + [(*ph(x, y), 11, 11) for x, y, _ in CANS] + [(*ph(x, y), 11, 11) for x, y in FREE]
    busy += [(x - SIDE, TOP - y, 66, 6.4) for x, y in SOCKETS] + [(112, TOP - y, 132, 9) for y in PCI]
    busy += [(x - SIDE, TOP - y, 86, 9) for x, y in VRM] + [(332, TOP - y - 11, 160, 16) for y in CPU]
    busy += [
        (*CELL, 26, 22),
        (*GOLD, 33, 46),
        (*COOLER, 42, 42),
        (132, 285, 54, 8),
        (75, 285, 62, 9),
        (189, 31, 54, 9),
        (189, 48, 54, 9),
        (201, 16, 30, 9),
    ]
    busy += [(*ph(x, y), n * 3.0, m * 3.2) for x, y, n, m in FIELDS] + [
        (159, 456, 322, 40),
        (443, 150, 30, 304),
        (18, 290, 40, 420),
        (318, 380, 26, 150),
        (390, 400, 120, 140),
    ]
    return {"sgi540_main": scatter(MAIN.size, busy, 1500, 3600, 540), "sgi540_video": scatter(VIDEOB.size, [(50, 40, 30, 30), (60, 100, 40, 30)], 260, 500, 541),
            "sgi540_vrm": scatter(VRMB.size, [(39, 54, 70, 8)], 60, 160, 542)}  # fmt: skip
