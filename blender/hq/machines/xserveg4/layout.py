"""Where everything inside the Xserve G4 (Slot Load) sits. x as in the server's frame, d = millimetres behind the front of the bezel.

SCALED from two photos of Apple's: the straight top view of the open server (`top`: its pixels, enlarged five times) and the logic board in
the service guide, page 103 (`brd`: pixels of that page; its serial and Ethernet ports, whose places are known from the rear, set the scale).
Heights, and whatever lies under another part, are ESTIMATE."""


def top(px, py):
    return round((py - 570) * 0.424, 1), round((px - 37) * 0.4212, 1)


def brd(px, py):
    return round((px - 935) * 0.3006, 1), round(704 - (py - 490) * 0.3006, 1)


def mm(px):
    return round(px * 0.3006, 1)


ZB = 6.6  # component side of the logic board
CAGE_Z = 30.0  # upper face of the plate over the drives
CAGE = (-219.0, 9.0, 219.0, 252.0)

# --- logic board --------------------------------------------------------------------------------------------------------------------------

BOARD = tuple(brd(*q) for q in ((607, 1682), (832, 1682), (832, 1602), (850, 1584), (1140, 1584), (1155, 1602), (1155, 1676), (1330, 1676), (1325, 1300), (1318, 492), (703, 492), (700, 535),
                                (626, 535), (626, 622), (652, 645), (700, 652), (704, 1026), (668, 1030), (655, 1042), (655, 1096), (602, 1100)))  # fmt: skip
MAIN = (min(p[0] for p in BOARD), min(p[1] for p in BOARD), max(p[0] for p in BOARD), max(p[1] for p in BOARD))


def _c(rows):
    return tuple((*brd(r[0], r[1]), mm(r[2]), mm(r[3]), *r[4:]) for r in rows)


CHIPS = _c(((952, 1025, 86, 86, 2.2, "bridgechip"), (990, 626, 40, 40, 1.4, "chip"), (1264, 633, 38, 44, 1.4, "chip"), (815, 905, 48, 50, 1.6, "pmu"), (1267, 562, 62, 38, 6.0, "chip"), (966, 927, 26, 16, 1.4, "chip"), (843, 1158, 32, 16, 1.4, "chip"),
            (889, 1243, 20, 30, 1.4, "chip"), (865, 1310, 25, 42, 1.4, "chip"), (865, 1365, 25, 42, 1.4, "chip"), (858, 1460, 25, 42, 1.4, "chip"), (1160, 1337, 34, 64, 1.4, "rom"), (997, 1186, 18, 18, 1.0, "chip"), (773, 570, 42, 30, 1.8, "chip"),
            (930, 631, 20, 18, 1.0, "chip"), (1088, 600, 20, 24, 1.4, "chip"), (919, 795, 16, 16, 1.0, "chip"), (808, 1075, 30, 24, 1.4, "chip"), (748, 1072, 30, 32, 2.6, "chip")))  # fmt: skip
COILS = _c(((744, 664, 40, 38, 5.6), (806, 662, 40, 38, 5.6), (1052, 745, 48, 46, 6.0), (1116, 695, 32, 28, 4.0)))
CANS = tuple((*brd(x, y), 10.6 if big else 7.0, 11.5 if big else 7.5) for x, y, big in (
    (657, 576, 1), (704, 557, 1), (859, 655, 1), (750, 712, 1), (796, 712, 1), (841, 704, 1), (883, 702, 1), (750, 764, 1), (796, 764, 1), (748, 840, 1), (935, 853, 1), (1070, 667, 1), (1157, 692, 0), (1000, 738, 1),
    (1240, 716, 0), (748, 1033, 0), (1295, 1217, 0), (1267, 1243, 0), (1299, 1245, 0), (1282, 1486, 0), (1282, 1513, 0), (780, 1090, 0)))  # fmt: skip
TANTALS = _c(
    (
        (884, 574, 16, 28, 3.0),
        (919, 574, 16, 28, 3.0),
        (852, 752, 18, 28, 3.0),
        (870, 752, 18, 28, 3.0),
        (888, 752, 18, 28, 3.0),
        (818, 814, 28, 16, 3.0),
        (1283, 978, 18, 28, 3.0),
    )
)
CRYSTALS = _c(
    (
        (1300, 628, 16, 38, 3.4),
        (1205, 620, 18, 26, 3.0),
        (822, 857, 36, 14, 3.4),
        (809, 1038, 36, 14, 3.4),
        (856, 1112, 36, 14, 3.4),
        (1040, 628, 18, 22, 2.0),
        (1028, 566, 20, 28, 2.0),
        (1066, 566, 20, 28, 2.0),
        (1021, 914, 22, 16, 2.0),
    )
)
BUTTONS = tuple(brd(*q) for q in ((621, 1163), (621, 1204), (894, 888)))
PLUGS = _c(
    (
        (1077, 811, 102, 20, 4.0),
        (1028, 1028, 20, 100, 4.0),
        (946, 1100, 98, 20, 4.0),
        (1243, 1607, 152, 24, 5.0),
        (1243, 1640, 152, 24, 5.0),
    )
)  # cream connectors
CPU_PLUG = (*brd(967, 1517), mm(134), mm(52), 6.6)
KNOB = brd(963, 562)
POSTS = tuple(brd(*q) for q in ((964, 1221), (856, 1517), (1074, 1517)))
SCREWS = tuple(brd(*q) for q in ((621, 1667), (621, 1566), (614, 1114), (638, 549), (1313, 1560), (1309, 1114)))
BATTERY = (*brd(930, 712), mm(52), mm(112))
DIMMS = tuple(brd(x, 1400)[0] for x in (672, 707, 740, 771))
DIMM_D = (brd(0, 1640)[1], brd(0, 1168)[1])
FINGERS = (
    (brd(668, 0)[0], brd(0, 940)[1], brd(700, 0)[0], brd(0, 664)[1]),
    (brd(670, 0)[0], brd(0, 1010)[1], brd(700, 0)[0], brd(0, 957)[1]),
)
POWER_IN = (*brd(1316, 1368), mm(52), mm(206), 22.0)
STICKER = (*brd(626, 1440), mm(36), mm(158))
DENSE = tuple((*brd(a, d), *brd(c, b), n) for a, b, c, d, n in (
    (715, 545, 860, 640, 4), (715, 690, 900, 900, 3.4), (905, 540, 1130, 770, 3.6), (1130, 520, 1300, 700, 2.6), (800, 900, 910, 1130, 4), (1000, 860, 1110, 1000, 3), (1100, 870, 1240, 1170, 2.2), (830, 1180, 1000, 1290, 3),
    (890, 1290, 1130, 1480, 5), (1140, 1500, 1260, 1590, 3), (640, 1300, 655, 1660, 1), (720, 1040, 790, 1120, 4)))  # fmt: skip

# --- processor module ---------------------------------------------------------------------------------------------------------------------


def _m(px, py):
    """Place in the tenfold enlargement of the top view from pixel (168, 60)."""
    return round((60 + py / 10 - 114) * 2.12, 1), round((168 + px / 10 - 7.4) * 2.106, 1)


CPU_Z = 15.6
CPU = tuple(
    _m(*q) for q in ((195, 345), (195, 800), (265, 805), (265, 970), (795, 970), (795, 700), (732, 700), (730, 345))
)[::-1]
CPU_BOX = (min(p[0] for p in CPU), min(p[1] for p in CPU), max(p[0] for p in CPU), max(p[1] for p in CPU))
CORES = (_m(435, 462), _m(435, 628))
CACHE = (_m(566, 455), _m(566, 632))
CPU_SCREWS = (_m(265, 413), _m(265, 722), _m(670, 568))
FETS = tuple(_m(*q) for q in ((518, 805), (582, 805), (518, 910), (582, 910), (365, 820), (365, 920)))
TORUS = (_m(690, 803), _m(680, 942))
CPU_CAN = _m(692, 875)
CPU_TANTS = (
    tuple(_m(640, y) for y in (712, 736))
    + tuple(_m(x, 725) for x in (680, 704, 728, 752))
    + tuple(_m(766, y) for y in (802, 830, 856, 882, 908, 934))
    + (_m(642, 445), _m(653, 612))
)
SINK = (-44.0, 377.0, 93.0, 508.0)
SINK_Z = (18.6, 41.4)

# --- the rest -----------------------------------------------------------------------------------------------------------------------------

PANEL = ((-210, 18), (-69, 18), (-69, 52.6), (-210, 52.6))
PANEL_BOX = (-210.0, 18.0, -69.0, 52.6)
PANEL_Z = 33.0
BLOWERS = ((-155.0, 321.0), (17.0, 321.0))
BLOWER_R = 46.5
STRUT = (-102.0, 315.0, -32.0, 328.0)
BRIDGE = (70.0, 279.0, 119.0, 370.0)
BRIDGE_Z = 19.0
CLIPS = (285.0, 361.0)
LINK = (
    (-191, 254),
    (203, 254),
    (203, 302),
    (122, 302),
    (122, 296),
    (66, 296),
    (60, 276),
    (-28, 276),
    (-36, 296),
    (-78, 296),
    (-98, 280),
    (-191, 280),
)  # drive interconnect board
LINK_BOX = (-191.0, 254.0, 203.0, 302.0)
LINK_Z = 12.4
FLEX = (97.0, 127.0)
OPTICAL = ((92, 6), (219, 6), (219, 96), (195, 132), (92, 132))
OPTICAL_Z = (30.3, 42.6)
PSU = (121.5, 376.0, 218.0, 703.0)
PSU_LABEL = (171.5, 589.0, 81.0, 84.0)
SHADE = (-212.0, 370.0, -102.0, 700.0)  # black film on the floor beside the logic board
RISER_X = (-89.0, 113.0)
RISER_D = (521.0, 652.0)
CARDS = {
    "fc": (-196.0, 560.0, -103.5, 706.0),
    "lan": (-196.0, 575.0, -103.5, 706.0),
    "video": (9.0, 540.0, 96.0, 706.0),
}
CARD_Z = {
    "fc": 33.8,
    "lan": 16.6,
    "video": 33.2,
}  # component side; it looks down, as on any PCI card whose edge points to the right seen from the front

# --- where the parts lie at the end: desk x, y of their middle ------------------------------------------------------------------------------

SLIDE = 150.0  # how far the server comes forward in its rack
EXTRA = 140.0
REST = {
    "mainboard": (-606, 288), "psu": (-430, 266), "heatsink": (-296, 400), "cpu": (-154, 395), "bridge": (-50, 408), "blower_1": (-316, 262), "blower_2": (-200, 262), "ram": (-108, 246), "riser_1": (-50, 246), "riser_2": (-8, 246),
    "video": (-662, 6), "fc": (-546, 6), "lan": (-430, -10), "interconnect": (-350, -200), "front_board": (-292, 60), "lock_rod": (-196, -34), "ribbon": (-155, -34), "lead": (-112, -34), "flex": (-36, -26), "optical": (-640, -178),
    "drive_1": (-72, -365), "drive_2": (662, -311), "drive_3": (662, -73), "drive_4": (662, 165),
}  # fmt: skip
LID = (-724.0, 494.0)  # left edge of the cover on its long side, and the middle of its thickness
