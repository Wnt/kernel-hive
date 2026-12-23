"""Where everything inside the LA120 sits: plain data, no Blender.

Boards: millimetres from the upper left corner of the parts side, x to the right, y down. The logic board is read off the
placement drawing M7081 in DEC's print set MP00663 (`P` turns its pixels into millimetres) and checked against a photo of a
real one. Mechanism: the housing's frame of la120_case.py (front -y, z up from the housing's bottom edge), from the plan view
B-B and section C-C of the same print set. See la120.sources.md, "Inside".
"""

LW, LH = 387.0, 291.0  # logic and power board M7081


def P(px, py):
    return (px - 440) / 2.8, (py - 288) / 2.8


# reference: drawing x, y, pins, row spacing, prints that a photo lets one read, kind ("c" chip, "r" chip in a socket, "p" bare pads)
_CHIPS = {
    "E45": (505, 773, 16, 7.62), "E48": (586, 775, 16, 7.62), "E25": (874, 767, 40, 15.24, ("AMI",), "c"),
    "E24": (940, 747, 28, 15.24, ("NEC", "uPB8228C"), "c"), "E22": (1008, 765, 40, 15.24, ("INS8080AN",), "r"),
    "E21": (1077, 720, 14, 7.62), "E20": (1132, 731, 16, 7.62), "E15": (1190, 734, 14, 7.62), "E11": (1231, 742, 8, 7.62),
    "E39": (585, 846, 14, 7.62), "E35": (668, 851, 16, 7.62), "E30": (750, 848, 14, 7.62), "E29": (792, 846, 16, 7.62),
    "E27": (825, 869, 14, 7.62), "E23": (942, 848, 16, 7.62), "E19": (1118, 838, 14, 7.62), "E16": (1156, 839, 14, 7.62),
    "E14": (1195, 839, 14, 7.62), "E10B": (1237, 829, 8, 7.62), "E3": (1403, 840, 14, 7.62), "E44": (490, 901, 16, 7.62),
    "E41": (544, 935, 14, 7.62), "E38": (582, 936, 14, 7.62), "E33": (629, 937, 14, 7.62), "E34": (668, 940, 16, 7.62),
    "E32": (710, 940, 16, 7.62), "E28": (777, 947, 28, 15.24), "E26": (825, 972, 14, 7.62), "E18": (1117, 919, 18, 7.62),
    "E10": (1195, 920, 18, 7.62), "E9": (1233, 921, 18, 7.62), "E7": (1312, 922, 18, 7.62), "E5": (1371, 926, 20, 7.62),
    "E2": (1413, 922, 16, 7.62), "E43": (489, 979, 8, 7.62), "E1": (1414, 997, 16, 7.62), "U1": (1455, 997, 16, 7.62),
    "E17": (1126, 1021, 24, 15.24, (), "p"), "E12": (1184, 1021, 24, 15.24, (), "p"), "E8": (1241, 1021, 24, 15.24, (), "p"),
    "E6": (1299, 1021, 24, 15.24, (), "r"), "E4": (1360, 1021, 24, 15.24, (), "r"),
}  # fmt: skip
CHIPS = {
    n: (*P(*q[:2]), q[2], q[3], q[4] if len(q) > 4 else (), q[5] if len(q) > 5 else "c") for n, q in _CHIPS.items()
}
BARE = [(*P(x, 782), 16, 7.62) for x in (692, 730, 768)]  # empty places beside E48
GRID = [(*P(x, 930), 40, 7.62) for x in (893, 1005)]  # option pads left and right of the crystal

LEFT_SINK = (*P(502, 318), *P(713, 645))  # aluminium brackets: x0, y0, x1, y1
RIGHT_SINK = (*P(876, 318), *P(1465, 645))
FLANGE = 34.0  # how far their upper and lower edges stand out, by the photo
TO3 = [(*P(589, 393), True), (*P(673, 393), True), (*P(630, 483), False), (*P(589, 580), True), (*P(670, 580), True),
       (*P(1343, 466), True), (*P(1425, 466), True)]  # fmt: skip
TO220 = (
    [(*P(523, y), "l") for y in (408, 446, 488, 525, 562)]
    + [(*P(1066, y), "r") for y in (512, 625)]
    + [(*P(x, 600), "d") for x in (1310, 1345, 1380, 1413, 1448)]
)
SINK_HOLES = [(498, 129), (528, 129), (583, 129), (613, 129), (512, 166), (597, 166), (512, 228), (550, 212), (550, 242), (597, 228), (512, 272), (597, 272),
              (498, 319), (528, 319), (583, 319), (613, 319), (512, 83), (597, 83), (512, 356), (597, 356), (654, 174), (654, 211), (654, 290), (654, 326)]  # fmt: skip
SINK_HOLES = [
    ((x - 45) / 2.8, (y - 32) / 2.8) for x, y in SINK_HOLES
]  # these in pixels of the photo, squared to the board's edges
CEMENT = [(*P(1343, 355), 48.2, 12.0), (*P(1343, 390), 48.2, 12.0), *((*P(1240, y), 32.2, 7.2) for y in (431, 468, 507, 544, 581)),
          (*P(1090, 350), 21.4, 7.2), (*P(1147, 506), 32.2, 7.2), (*P(1147, 619), 32.2, 7.2)]  # fmt: skip
WATT = [(*P(x, 700), 21.5, 3.2) for x in (478, 507, 533, 560, 588, 697, 789)] + [
    (*P(722, y), 20.5, 3.2) for y in (364, 445, 526, 602)
]
YELLOW = [
    (*P(x, y), 17.5, 5.6)
    for x, y in ((767, 385), (785, 385), (803, 385), (752, 620), (770, 620), (788, 620), (805, 620))
]
BLUE = [(*P(870, 1072), 20.5, 7.4, False), (*P(1005, 1073), 20.5, 7.4, False), (*P(1488, 628), 20, 7.0, True), (*P(1488, 709), 20, 7.0, True),
        (*P(1488, 790), 20, 7.0, True), (*P(475, 780), 20, 6.4, True)]  # fmt: skip
FILM = [
    (*P(1349, 795), 14.5, 34.5),
    (*P(1262, 842), 7, 21),
    (*P(1284, 842), 7, 21),
    (*P(1291, 706), 7, 20),
    (*P(1314, 706), 7, 20),
]  # yellow box capacitors
METALCAN = [
    P(x, y)
    for x, y in (
        (1275, 757),
        (1313, 757),
        (1275, 789),
        (1313, 789),
        (1457, 790),
        (1457, 838),
        (1457, 882),
        (1457, 933),
        (487, 843),
    )
]
UPRIGHT = [P(x, y) for x, y in ((1336, 706), (1356, 706), (1378, 706), (1396, 706))]
CRYSTAL = (*P(938, 915), 12.5, 18.0)
E42 = P(541, 839)
FUSES = [(*P(1490, 380), 33), (*P(1490, 515), 33)]
J5, J4, J6, J3, J2, J8, J9, J7 = (
    P(797, 348),
    P(1184, 376),
    P(778, 498),
    P(1383, 560),
    P(1437, 707),
    P(660, 1020),
    P(972, 915),
    P(812, 712),
)
SCREWS = [
    P(x, y) for x, y in ((534, 356), (533, 624), (1447, 365), (1447, 560), (493, 1045), (944, 1048), (1466, 1053))
]
# rows of small resistors, diodes and capacitors: x, y, pitch, how many, upright, colours in turn
ROWS = [
    ((492, 685), 28, 5, True, "rd"), ((752, 440), 13, 4, True, "drg"), ((745, 467), 12.5, 6, True, "grr"), ((740, 532), 12, 7, True, "wgr"),
    ((752, 570), 11, 5, True, "drg"), ((1210, 684), 9, 4, True, "r"), ((1250, 684), 9, 4, True, "r"), ((1101, 715), 9, 2, True, "g"),
    ((566, 785), 9, 1, True, "r"), ((1052, 712), 10, 1, True, "r"), ((830, 730), 9, 3, True, "gr"), ((524, 880), 10, 4, True, "r"),
    ((608, 855), 10, 4, True, "rd"), ((690, 868), 10, 4, True, "r"), ((467, 880), 45, 3, True, "r"), ((517, 890), 45, 3, True, "r"),
    ((568, 830), 30, 2, False, "c"), ((665, 813), 38, 2, False, "c"), ((560, 888), 42, 4, False, "c"), ((545, 980), 41, 5, False, "c"),
    ((1117, 803), 39, 3, False, "c"), ((1117, 880), 39, 5, False, "c"), ((1117, 968), 39, 7, False, "c"), ((1130, 1075), 58, 5, False, "c"),
    ((1138, 930), 38, 2, True, "r"), ((1270, 895), 12, 2, True, "r"), ((1270, 945), 12, 2, True, "r"), ((1435, 855), 48, 1, True, "r"),
    ((1483, 850), 8, 2, True, "r"), ((1483, 885), 8, 2, True, "r"), ((1483, 935), 8, 2, True, "r"), ((1435, 910), 1, 1, True, "r"),
    ((1300, 830), 9, 3, True, "r"), ((1300, 865), 9, 3, True, "r"), ((1375, 812), 10, 2, True, "r"), ((1043, 995), 10, 5, True, "w"),
    ((1066, 807), 1, 2, False, "c"), ((855, 846), 160, 2, False, "c"), ((938, 806), 1, 1, False, "c"), ((936, 884), 1, 1, False, "c"),
]  # fmt: skip
SMALL = [
    (*P(x + (i * dx if up else i * dx), y), up, col[i % len(col)]) for (x, y), dx, n, up, col in ROWS for i in range(n)
]

RW, RH = 190.5, 131.75  # regulator board 54-13044, the long edge with the power transistors below


def R(px, py):
    """Print set sheet 21: the board stands on its side there."""
    return (887 - py) * RW / 408, (px - 1130) * RH / 288


REG_TO3 = [R(1361, y) for y in (538, 630, 724, 817)]
REG_CHIPS = [(*R(1203, 612), 14, 7.62, (), "c"), (*R(1203, 692), 8, 7.62, (), "c")]
REG_CANS = [(*R(1289, y), 11.5) for y in (717, 762, 826, 862)] + [(*R(1159, 836), 11.5)]
REG_POWER = [(*R(1251, 614), 50, 9), (*R(1251, 819), 50, 9)]
REG_J1, REG_J2 = R(1256, 514), R(1214, 764)
REG_BOX = [
    (*R(1284, 656), 27, 10),
    (*R(1293, 582), 18, 7),
    (*R(1230, 704), 17, 6),
    (*R(1189, 517), 8, 10),
    (*R(1213, 517), 8, 10),
    (*R(1296, 516), 20, 6),
]
REG_SMALL = [R(x, y) for x, y in ((1155, 613), (1163, 613), (1172, 611), (1181, 611), (1155, 658), (1164, 658), (1173, 658), (1182, 658), (1195, 656),
                                  (1214, 657), (1222, 657), (1231, 657), (1223, 611), (1231, 611), (1267, 610), (1276, 611), (1166, 519), (1157, 541), (1173, 543),
                                  (1173, 580), (1165, 562), (1163, 700), (1172, 700), (1181, 700), (1149, 748), (1163, 748), (1171, 750), (1171, 798), (1180, 798),
                                  (1187, 838), (1206, 838), (1226, 838), (1267, 838), (1269, 750), (1269, 792), (1281, 580), (1220, 570))]  # fmt: skip

KW, KH = (
    335.3,
    146.0,
)  # keyboard board 54-12642; the drawing says 152.4 deep, which does not fit under the closed model's panel
KEY_X, KEY_S = -174.4, 143.0  # its upper left corner on the slope of the keyboard panel
KEY_CHIPS = [
    ((px - 288) / 4.128, (345 - 281) / 4.128, 14, 7.62, (), "c") for px in (427, 685, 843, 986, 1160, 1275, 1391, 1533)
]
KEY_J = [((538 - 288) / 4.128, 129.0), ((1484 - 288) / 4.128, 128.5)]
KEY_SMALL = [
    ((px - 288) / 4.128, 15.5)
    for px in (
        337,
        347,
        490,
        502,
        514,
        526,
        538,
        550,
        562,
        574,
        586,
        598,
        610,
        622,
        765,
        776,
        786,
        903,
        914,
        925,
        1061,
        1072,
        1083,
        1094,
        1102,
        1218,
        1333,
        1449,
        1480,
        1597,
        1630,
    )
]
NW, NH = 101.6, 139.7  # number pad board 54-12644
PAD_X, PAD_S = 176.0, 142.0
PAD_CHIPS = [((px - 1318) / 4.035, (py - 409) / 4.035, 16, 7.62, (), "c") for px, py in ((1487, 911), (1635, 911))]
PAD_J = ((1350 - 1318) / 4.035, (911 - 409) / 4.035)

# --- mechanism, housing frame ---------------------------------------------------------------------
PLATE_X = 221.5
REAR_SHAFT, FRONT_SHAFT = (6.4, 40.0), (-45.0, 46.0)  # carriage shafts, half an inch thick: (y, z)
HEAD_X = -150.0  # where the closed model has its head
KNOB_AXIS, IDLER, PINION = (39.0, 140.0), (84.0, 114.0), (101.0, 80.0)
GEAR_X = (-246.0, -240.0)
SERVO = (268.0, 46.0, 28.5)  # carriage motor: axis x, z, radius
DRIVE = (-260.0, 46.0)  # ribbon drive shaft, which also carries the left pulley of the timing belt
BELT_Y = (-54.0, -41.0)
SPOOLS = ((-49.0, 107.0), (47.0, 107.0))
CORNERS = ((-229.0, 2.0), (227.0, -2.0), (-229.0, 142.0), (228.0, 138.0))
POSTS = ((-96.0, 144.0), (95.0, 142.0))
DECK = 34.0  # top of the ribbon deck
FLOOR = -10.0  # top of the cabinet's base
SPEAKER, GROMMET = (-256.0, -145.0), (257.0, 178.0)
DIVIDER = -88.5
BOARD_AT = (303.0, 50.0, -40.0)  # upper left corner of the logic board as one looks in from the rear
FAN = (-68.0, 168.0, -140.0)
SUPPLY = (-268.0, -98.0, 244.0, -376.0, -46.0)  # tray of the power supply: x0, x1, its flat face, bottom, top
