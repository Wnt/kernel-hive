"""Where everything inside the Atari 1040STF sits. Plain data, read by atarist_inart.py and atarist_open.py.

The board is C070523-001 REV.D (1987), read off a squared photo of that very board. PX, PY are pixels of that frame, origin at the
rear left corner, PY towards the user; the scale was fitted to 22 rows of chip pins (2.54 mm) and to the case's own sockets.
Case frame as in atarist_case.py: x right, y depth from the front edge, z height. Sources: atarist.sources.md, "Inside".
"""

KX, KY = 4.16, 4.24  # pixels a millimetre
ZT, ZU = 12.0, 10.4  # top and underside of the board: ESTIMATE from the D connectors, +-1.5 mm


def X(px):
    return (px - 875) / KX


def Y(py):
    return 288.5 - py / KY


def px(x):
    return 875 + x * KX


def py(y):
    return (288.5 - y) * KY


W, H = 1836, 1062  # the board picture: PX -28..1808
LEFT = -28
OUTLINE = [(-16, 1060), (-16, 505), (0, 505), (0, 4), (1793, 4), (1793, 742), (1478, 742), (1478, 1060)]
# holes with a tinned ring: PX, PY, radius of the hole in mm, ring in mm. The case's posts pass the wide ones.
HOLES = [(72, 125, 2.3, 6.2), (640, 157, 2.3, 6.2), (1083, 82, 2.6, 6.2), (1535, 43, 2.0, 6.2), (1410, 95, 3.2, 6.2), (1705, 95, 3.2, 6.2), (1420, 493, 3.2, 6.2), (1712, 493, 3.2, 6.2),
         (98, 490, 2.0, 3.8), (637, 490, 2.0, 3.8), (108, 787, 2.0, 3.8), (1352, 1019, 2.0, 3.5), (737, 1032, 1.9, 2.4), (15, 1040, 1.9, 2.4), (1455, 1037, 1.9, 2.4), (1775, 718, 1.9, 2.4)]  # fmt: skip
OVAL = (892, 745, 34, 66)

MOT = "MCM6256AP15"
# ref, PX, PY of the middle, pins, width between the rows, turned (pins along x), socket, printed lines
CHIPS = [
    ("U4", 220, 280, 28, 15.24, 0, 1, ("C026160-001", "RP23256 0150", "7A5 A9")),
    ("U3", 327, 280, 28, 15.24, 0, 1, ("C026244-001", "RP23256 0156", "7D3 A1")),
    ("U2", 435, 280, 28, 15.24, 0, 1, ("C026245-001", "RP23256 0157", "7D2 A1")),
    ("U5", 226, 463, 28, 15.24, 0, 1, ("C026163-001", "RP23256 0153", "7A5 B1")),
    ("U6", 333, 463, 28, 15.24, 0, 1, ("C026246-001", "RP23256 0158", "7D3 A1")),
    ("U7", 440, 463, 28, 15.24, 0, 1, ("C026247-001", "RP23256 0159", "7D2 A1")),
    ("U37", 208, 115, 14, 7.62, 0, 0, ()),
    ("U40", 284, 115, 14, 7.62, 0, 0, ()),
    ("U36", 358, 115, 14, 7.62, 0, 0, ("SN74LS05N", "8708B")),
    ("U38", 431, 115, 14, 7.62, 0, 0, ()),
    ("U22", 75, 703, 20, 7.62, 0, 0, ("T74LS373B1",)),
    ("U26", 172, 703, 20, 7.62, 0, 0, ("T74LS244B1",)),
    ("U23", 236, 703, 20, 7.62, 0, 0, ("T74LS373B1",)),
    ("U27", 331, 703, 20, 7.62, 0, 0, ("T74LS244B1",)),
    ("U62", 586, 411, 14, 7.62, 0, 0, ("TL497ACN",)),
    ("U31", 782, 517, 40, 15.24, 1, 1, ("C025914-38",)),
    ("U17", 1144, 264, 28, 15.24, 0, 0, ("WDC", "WD1772-PH")),
    ("U18", 1266, 294, 40, 15.24, 0, 0, ("C025913-38",)),
    ("U19", 1377, 294, 40, 15.24, 0, 0, ("YAMAHA", "YM2149F", "6Y 21 82 6")),
    ("U20", 1494, 250, 24, 15.24, 0, 0, ("EF6850P", "8648 9")),
    ("U21", 1497, 400, 24, 15.24, 0, 0, ("EF6850P", "8640 9")),
    ("U13", 1596, 218, 14, 7.62, 0, 0, ("MC1489P", "RQQ8630E")),
    ("U14", 1599, 320, 14, 7.62, 0, 0, ("MC1488L", "QQ8643E")),
    ("U11", 1697, 317, 48, 15.24, 0, 0, ("MC68901P", "08F", "RQQK8705")),
    ("U10", 1552, 595, 64, 22.86, 1, 0, ("SC87896P8", "MC68000", "3A72E8711")),
]  # fmt: skip
RAM_X = [86.5 + 63.35 * i for i in range(16)]
RAM_ROWS = (
    ("U46 U47 U48 U49 U50 U51 U52 U53 U54 U55 U56 U57 U58 U59 U60 U61", 0, 861),
    ("U32 U33 U34 U38 U42 U43 U44 U45 U16 U17 U18 U24 U25 U28 U29 U30", 3, 969),
)
# 68-pin chips in square sockets; U15 is the MMU because the address resistors of the memory run from it (inferred), U12 then the GLUE
PLCC = [("U12", 1265, 680, ("C025915-38",)), ("U15", 1270, 915, ("C025912-38",))]
PARTS = {  # part id -> chips that leave the board with it
    "rom": ("U2", "U3", "U4", "U5", "U6", "U7"), "ic_shifter": ("U31",), "ic_cpu": ("U10",), "ic_dma": ("U18",), "ic_fdc": ("U17",), "ic_sound": ("U19",),
    "ic_acia": ("U20", "U21"), "ic_mfp": ("U11",),
}  # fmt: skip

# lying parts: PX, PY of the middle, span in PX/PY, 1 = along y, look (atlas strip or colour), length and radius in mm
RES, GREEN, CHOKE = (5.8, 1.15), (4.2, 1.15), (6.0, 1.6)


def _row(x, y, dx, dy, n, span, along, look, size):
    return [(x + i * dx, y + i * dy, span, along, look, *size) for i in range(n)]


AXIAL = [
    *_row(118, 73, 10.7, 0, 4, 52, 1, "res_noo", RES), *_row(160, 115, 11, 0, 2, 52, 1, "res_brr", RES), (238, 112, 52, 1, "res_bko", *RES), (248, 112, 48, 1, "green", *GREEN),
    (206, 57, 44, 0, "green", *GREEN), (116, 34, 40, 0, "green", *GREEN), (415, 65, 48, 0, "res_brr", *RES), (398, 38, 62, 0, "bead", 6.4, 2.2),
    *_row(508, 63, 10.8, 0, 5, 52, 1, "res_noy", RES), (460, 62, 44, 1, "green", *GREEN), (497, 62, 44, 1, "green", *GREEN),
    *[(x, 172, 46, 0, "green", *GREEN) for x in (212, 293, 372, 447)], (120, 177, 40, 1, "green", *GREEN), (132, 187, 52, 1, "res_brr", *RES), (53, 186, 52, 1, "res_brr", *RES), (64, 186, 52, 1, "res_brr", *RES),
    (531, 188, 56, 0, "res_ror", *RES), (596, 183, 54, 1, "res_brr", *RES), (72, 230, 44, 0, "green", *GREEN), (87, 247, 66, 0, "bead", 6.4, 2.2),
    (550, 340, 50, 0, "res_goy", *RES), (538, 407, 56, 1, "lime", *GREEN), (549, 407, 56, 1, "res_bkr", *RES), (560, 407, 56, 1, "res_brk", *RES), (616, 408, 60, 1, "green", *GREEN),
    *[(x, 376, 44, 0, "green", *GREEN) for x in (212, 331, 432)], *[(x, 558, 46, 0, "green", *GREEN) for x in (225, 326, 427)], (547, 504, 48, 0, "green", *GREEN), (511, 577, 40, 1, "green", *GREEN), (522, 577, 40, 1, "lime", *GREEN),
    (751, 77, 52, 1, "res_kww", *RES), (767, 77, 52, 1, "diode", 4.0, 1.0), (783, 77, 52, 1, "res_ykb", *RES), (840, 77, 52, 1, "res_ykb", *RES), (856, 77, 52, 1, "res_ror", *RES),
    *[(x, 733, 44, 1, "green", *GREEN) for x in (123, 203, 283, 363)], (32, 743, 82, 1, "coilorange", 11.0, 2.4),
    *_row(1013, 114, 11, 0, 5, 44, 1, "ferrite", (5.0, 1.5)), *_row(1080, 114, 11, 0, 7, 44, 1, "ferrite", (5.0, 1.5)), *_row(1318, 82, 12, 0, 6, 44, 1, "ferrite", (5.0, 1.5)),
    *_row(1460, 82, 12, 0, 3, 44, 1, "ferrite", (5.0, 1.5)), *_row(1626, 82, 12, 0, 5, 44, 1, "ferrite", (5.0, 1.5)), *_row(1746, 82, 11, 0, 2, 44, 1, "ferrite", (5.0, 1.5)),
    (1490, 118, 52, 0, "res_brr", *RES), (1555, 139, 50, 0, "lime", *GREEN), (1555, 148, 50, 0, "lime", *GREEN), (1655, 139, 52, 0, "lime", *GREEN), (1655, 148, 52, 0, "lime", *GREEN),
    (1730, 139, 52, 0, "res_brr", *RES), (1730, 148, 52, 0, "res_noo", *RES), *[(x, 172, 48, 0, "green", *GREEN) for x in (1384, 1452, 1702)], (1520, 173, 52, 0, "res_brr", *RES), (1465, 151, 62, 0, "bead", 6.4, 2.2),
    (1747, 206, 54, 1, "res_brr", *RES), (1438, 327, 54, 1, "res_bko", *RES), (1470, 328, 46, 0, "green", *GREEN), (1567, 311, 44, 1, "green", *GREEN), (1620, 311, 44, 1, "green", *GREEN), (1640, 316, 56, 1, "res_brr", *RES),
    *_row(1326, 453, 0, 10, 4, 56, 0, "res_brr", RES), *_row(1597, 453, 0, 9, 2, 54, 0, "lime", GREEN),
    (1558, 532, 40, 0, "green", *GREEN), (1730, 622, 40, 1, "green", *GREEN), (1452, 653, 52, 0, "res_yry", *RES), (1739, 671, 62, 0, "bead", 6.4, 2.2),
    (1427, 742, 40, 1, "green", *GREEN), (1287, 794, 42, 0, "green", *GREEN), (1329, 815, 56, 0, "diode", 4.0, 1.0), (1363, 862, 64, 1, "bead", 6.4, 2.2), (1355, 924, 44, 1, "lime", *GREEN), (1385, 936, 44, 1, "green", *GREEN), (1403, 926, 62, 1, "bead", 6.4, 2.2),
    (1179, 892, 44, 1, "green", *GREEN), *_row(1115, 827, 0, 10.6, 3, 54, 0, "res_bnw", RES), (1115, 870, 54, 0, "res_kbw", *RES), *_row(1111, 910, 0, 10.8, 9, 54, 0, "res_oor", RES),
    # inside the Shifter's box
    *_row(678, 604, 10.7, 0, 14, 52, 1, "res_bor", RES), (841, 606, 52, 1, "bead", 6.4, 2.2), (888, 603, 44, 1, "lime", *GREEN), (917, 607, 46, 1, "green", *GREEN), (932, 604, 48, 1, "res_oor", *RES),
    *_row(897, 524, 10.6, 0, 3, 52, 1, "res_oob", RES), *_row(929, 524, 10.6, 0, 2, 52, 1, "lime", GREEN), *_row(951, 524, 10.6, 0, 2, 52, 1, "res_brr", RES), *_row(972, 524, 10.6, 0, 2, 52, 1, "lime", GREEN), (994, 524, 52, 1, "res_oor", *RES),
    (930, 565, 62, 0, "bead", 6.4, 2.2), (995, 604, 50, 1, "res_brk", *RES), (1015, 604, 50, 1, "res_oob", *RES),
    *_row(700, 408, 11, 0, 8, 50, 1, "res_bor", RES), *_row(800, 408, 11, 0, 5, 50, 1, "res_yvr", RES), (893, 410, 44, 1, "green", *GREEN), (1015, 420, 44, 1, "green", *GREEN),
]  # fmt: skip
AXIAL += [(x + 31, 878 + i * 106, 58, 1, "green", 6.0, 1.7) for i in (0, 1) for x in RAM_X]
# red resistor packs: PX, PY, length in mm, 1 = along y
PACKS = [
    (161, 245, 23.5, 1),
    (172, 245, 23.5, 1),
    (273, 270, 23.5, 1),
    (286, 262, 23.5, 1),
    (1423, 257, 23.5, 1),
    (1487, 532, 23.5, 0),
    (1636, 537, 23.5, 0),
    (1543, 655, 23.5, 0),
    (1682, 687, 23.5, 0),
]
# lying electrolytics: PX, PY, length and diameter in mm, turn in degrees, colour
CANS = [(480, 75, 14, 6.4, 90, "bluecan"), (577, 75, 14, 6.4, 90, "bluecan"), (195, 33, 13, 5.2, 0, "navy"), (290, 57, 14, 5, 0, "navy"), (510, 135, 17, 6, 0, "navy"), (610, 318, 14, 5, 0, "navy"), (517, 410, 13, 5.5, 90, "navy"),
        (635, 398, 13, 5.5, 90, "navy"), (560, 474, 13, 5, 0, "navy"), (862, 606, 14, 7, 86, "navy"), (472, 712, 34, 13, 76, "cap"), (25, 885, 22.5, 13, 90, "cap")]  # fmt: skip
STANDING = [(1757, 548, 7, 11, "cap")]  # C71; the round place C35 is empty on REV.D, a lying one took over
CRYSTALS = [(965, 615, 40, 58, "32.0424"), (1605, 394, 60, 42, "2.4576")]  # PX, PY, size in PX
TRANSISTORS = [(809, 52, 0), (738, 545, 0), (1040, 470, 90), (1112, 604, 90)]
BOX = (660, 1156, 376, 656, 13.6)  # the Shifter's tin frame and its height in mm: height ESTIMATE
BARE = (705, 953, 20, 345)  # tinned frame where other models carry their TV modulator
HEADERS = {
    "J10": (578, 529, 62, 24, 6),
    "J4": (672, 222, 16, 44, 4),
    "J9": (1756, 606, 16, 84, 8),
    "J5": (985, 222, 36, 190, 34),
}
WIRE_A = [
    (550, 317),
    (590, 327),
    (670, 340),
    (760, 352),
    (900, 352),
    (985, 345),
    (1025, 300),
    (1120, 215),
    (1215, 172),
    (1335, 156),
    (1395, 136),
    (1470, 132),
    (1530, 146),
    (1590, 165),
    (1612, 205),
    (1614, 270),
]  # red and blue twist
WIRE_B = [
    (566, 566),
    (610, 600),
    (650, 640),
    (720, 680),
    (830, 698),
    (940, 696),
    (1040, 680),
    (1140, 666),
    (1180, 620),
    (1215, 575),
    (1290, 572),
    (1335, 590),
    (1366, 650),
    (1430, 706),
]
GLUE = [(970, 352, 30, 22), (1275, 566, 32, 32)]
WORDS = [("C070523-001", 600, 770, 10.5, 0), ("REV.D", 716, 766, 22, 0), ("AVO", 545, 793, 12, 0), ("1887", 598, 793, 16, 0), ("ATARI", 505, 768, 15, 0), ("MAIN", 632, 531, 8, 0), ("POWER", 632, 542, 8, 0), ("SUPPLY", 632, 553, 8, 0),
         ("POINT", 632, 564, 8, 0), ("J10", 596, 547, 8, 0), ("J4", 653, 113, 8, 0), ("J7", 1386, 68, 8, 0), ("J8", 1692, 68, 8, 0), ("J1", 84, 358, 9, 90), ("J3", 52, 70, 9, 90), ("J2", 46, 172, 9, 90), ("SW1", 86, 50, 9, 90),
         ("JP3", 520, 316, 9, 90), ("JP2", 525, 372, 9, 90), ("JP4", 1452, 694, 9, 0), ("JP5", 588, 614, 9, 0), ("C35", 563, 612, 9, 0), ("C71", 1742, 530, 9, 0), ("Y1", 1548, 402, 9, 90)]  # fmt: skip

# upper shield, PX PY: openings seen in the photo of the assembled unit
STEP_Y = 365  # behind this line the sheet is raised over the connectors
PSU_OPEN = (62, 640, -20, 541)  # open towards the rear panel
DRIVE_OPEN = (1045, 1830, 72, 520)  # runs on under the connector cover
SHIELD_Z = (
    26.2,
    36.4,
    22.6,
)  # main sheet, raised rear part, front edge: ESTIMATE, bounded by the parts beneath and the keyboard above
SLOTS3 = [(785, 200), (847, 200), (910, 200)]
SLOTS2 = [(1322, 880), (1408, 880)]
DRIVE = (
    82.0,
    234.0,
    168.0,
    270.0,
    27.0,
    59.0,
)  # case mm; length after the cover beside it, width after the screws and the slot of the case

STEPS = [
    "Turn out the seven screws underneath", "Lift off the top case", "Lift out the keyboard and unplug its lead", "Undo two screws and take off the power supply's shield",
    "Take off the connector cover, undo three screws from below and lift out the disk drive", "Lift the shielded electronics out of the base", "Take out the power supply",
    "Untwist the lugs and part the two shields from the main board", "Open the Shifter's box and draw the chips",
]  # fmt: skip

# where the parts end up: x, y (to the rear), z in mm
LIFT = 55
LID = (0, 335, 400)
KEYS = (0, -205, -30)
HOOD = (0, 125, 350)
DRV = (0, 125, 300)
ASSEMBLY = (0, 15, 50)
UPPER = (0, 95, 165)
PSU = (0, 105, 245)
BOARD = (0, 15, 55)
