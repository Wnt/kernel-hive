"""Where everything sits on the two circuit boards of the Oric Atmos (plain data, read by Blender and by the art stage).

SCALED off a video still of an Atmos board of 1984 (video-frames/oric/pcb/emolevy-irti-vLXb*, checked with emolevy-lahelta-FxXm* and
emolevy-irti-pFL_*), squared up on its four corners; the 0.1 inch pin rows give the scale. The board says ORIC-1, issue 4: the Atmos has
the board of the Oric-1. Pixel x runs from the modulator to the power socket and pixel y from the rear edge to the front, as one sees
the parts with the computer lying on its keys. The keyboard board is seen from its solder side in the same direction
(keyboard/piirilevy-kuoressa-vLXb*).

The parts of the main board hang downwards in the case, and the board slopes a little: its rear edge is screwed to three posts, its
front edge lies against a foam strip on the keyboard. `REAR_Z` comes from the sockets of the closed model, `LEAN` from the room over
the floor (ESTIMATE, 1.3 degrees).
"""

import math

BW, BH = 2000, 1340
SX, SY = 9.843, 9.897  # pixels a millimetre
THICK = 1.6
REAR_Y, REAR_Z, LEAN = 156.9, -13.65, 1.3


def X(px):
    return (px - BW / 2) / SX


def Y(py):
    return (BH / 2 - py) / SY


def frame():
    """Origin, x, y and z axis of the board in the case frame of oric_case.py; z points out of the parts side, downwards."""
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    v = (0.0, c, -s)
    h = BH / 2 / SY
    return (0.0, REAR_Y - h * c, REAR_Z + h * s), (-1.0, 0.0, 0.0), v, (0.0, -s, -c)


# node ("fixed" stays on the board), reference, x, y, pins, wide, turn (0 = notch to the rear, text runs to the front), in a socket, printed lines
CHIPS = [
    ("ic_ula", "IC7", 828, 591, 40, 1, 180, 1, ("HCS 10017", "CDI / 8F", "8350")),
    ("ic_rom", "IC9", 1657, 615, 28, 1, 0, 1, ("C3318-II", "MEXICO A", "ZI03", "8416")),
    ("ic_cpu", "IC5", 1711, 945, 40, 1, 90, 0, ("S  8411", "SY6502A")),
    ("ic_via", "IC6", 1711, 1132, 40, 1, 90, 0, ("S  8337", "SY6522A")),
    ("ic_sound", "IC4", 1227, 1133, 28, 1, 90, 0, ("SOUND", "AY-3-8912", "GI  8335 CDA")),
    *(("ram", f"IC{12 + i}", round(98 + 111.7 * i), 1082, 16, 0, 0, 0, ("TMS4164-15NLJ", "GAV 8410")) for i in range(8)),
    ("fixed", "IC8", 755, 921, 16, 0, 90, 0, ("P8312", "DM74LS257BN")), ("fixed", "IC20", 531, 921, 16, 0, 90, 0, ("P8312", "DM74LS257BN")),
    ("fixed", "IC21", 320, 921, 14, 0, 90, 0, ("SP8352", "DM74LS04N")), ("fixed", "IC22", 603, 234, 16, 0, 90, 0, ("T74LS365AB1", "98309")),
    ("fixed", "IC23", 243, 412, 16, 0, 180, 0, ("6301-1N 8411", "IC0071")), ("fixed", "IC24", 357, 423, 14, 0, 0, 0, ("4C1 8", "HD74LS74AP")),
    ("fixed", "IC25", 358, 622, 14, 0, 0, 0, ("PORTUGAL", "SN74LS04N")), ("fixed", "IC26", 207, 634, 16, 0, 0, 0, ("4A3 3", "HD74LS123P")),
    ("fixed", "IC27", 82, 645, 14, 0, 0, 0, ("4C1 8", "HD74LS74AP")), ("fixed", "IC3", 581, 447, 8, 0, 0, 0, ("LM358N", "L8410")),
    ("fixed", "IC2", 547, 685, 8, 0, 0, 0, ("M8352 LM", "386N-1")), ("fixed", "RL1", 1060, 152, 14, 0, 90, 0, ("OKI", "D51A05    37")),
]  # fmt: skip
EMPTY = [
    ("IC10", 1860, 618, 28, 1, 0),
    ("IC11", 1152, 945, 14, 0, 90),
]  # printed outline and pads, no chip: a second ROM and a gate

# ceramic discs: colour, x and y of the leads, diameter mm, which way they lie (0 = to the rear, counter-clockwise), lean from upright
DISCS = [
    *(("disc", x, 1207, 10.0, 180, 86) for x in (208, 432, 656, 880)),
    ("disc", 1318, 1036, 10.0, 0, 84), ("disc", 50, 912, 9.0, -90, 84), ("green", 1822, 1277, 7.8, 90, 84), ("green", 490, 338, 9.0, 90, 80),
    ("green", 382, 293, 7.4, 8, 14), ("green", 563, 365, 8.0, 0, 10), ("disc", 497, 484, 10.2, 0, 28), ("disc", 726, 222, 9.8, 84, -4),
    ("disc", 822, 207, 10.0, 6, 14), ("disc", 667, 482, 8.2, 84, 16), ("disc", 594, 558, 8.0, 84, 12), ("disc", 613, 702, 9.0, 84, 14),
    ("disc", 187, 952, 6.2, 0, 14), ("disc", 293, 648, 4.6, 90, 24), ("olive", 270, 662, 4.6, 90, 20), ("olive", 138, 693, 4.6, 90, 14),
    ("disc", 1907, 156, 9.8, 172, 30), ("green", 1569, 830, 8.2, 0, 34), ("bluedisc", 26, 137, 5.4, 90, 12)]  # fmt: skip
LONG = [  # two more on long bent leads: colour, x and y of the leads, middle of the disc, diameter
    ("green", 320, 1207, 318, 1279, 8.0),
    ("green", 508, 1207, 512, 1277, 8.0),
]
SMALL = (1912, 1280)  # drop with long legs added at the front corner; they end at the next two
SMALL_LEGS = ((1893, 1212), (1978, 1228))
BEADS = [(520, 557), (547, 790)]  # blue tantalum beads
CANS = [
    (675, 770, 8.0, 10.6, 16, 200),
    (1427, 150, 5.0, 11.0, 24, -40),
    (1945, 223, 6.3, 10.6, 14, 200),
]  # x, y, diameter, height, lean, towards
SIPS = [
    (603, 186, 19.4, 0),
    (628, 474, 20.0, 1),
    (1388, 122, 19.6, 0),
]  # flat blue resistor networks: x, y, length, 1 = along pixel y
# resistors: x, y, 1 = along pixel y, colour bands
AXIAL = [
    *((x, 366, 1, i % 4) for i, x in enumerate((52, 75, 99, 124, 148))), (505, 432, 1, 0), (632, 340, 0, 2), (800, 187, 0, 2), (805, 241, 0, 1),
    (904, 188, 1, 1), (693, 455, 1, 3), (717, 455, 1, 1), (523, 534, 0, 1), (535, 610, 0, 3), (147, 600, 1, 1), (270, 570, 1, 2), (375, 732, 0, 2),
    (375, 758, 0, 0), (187, 880, 1, 2), (210, 880, 1, 2), (952, 921, 1, 1), (1006, 1205, 0, 2), (790, 1264, 0, 2), (1349, 930, 1, 1), (478, 130, 1, 0)]  # fmt: skip
DIODE = (1045, 215)
TO92 = [(937, 176, 0), (938, 230, 0), (695, 560, 180)]
TRIMMER, VARICAP, XTAL, XTAL2 = (122, 488), (249, 784), (72, 809), (425, 610)
RESET, SINK, REG = (1908, 350), (1689, 232), (1740, 235)  # button; heat sink; body of the regulator
SPEAKER = (1254, 484)  # the closed model's place; its magnet fills a square hole
MAGNET, HOLE = 30.0, 31.0
CAN = (283, 142, 41.0, 27.0, 15.0)  # modulator: middle, width, depth, height
KEY_ROW = (808, 302, 14)  # PL3, whose long pins reach the keyboard's connector on the other side
SCREWS = [(28, 45), (937, 45), (1963, 43)]
HEAD_ROWS = (82, 106)
HEADERS = [(1168, 10), (1592, 17)]  # middle of the two rows of pins, columns
LINK = (1290, 934)

# printed on the board: text, x, y, height of the capitals in pixels, turn
WORDS = [
       ("issue 4", 1548, 1254, 13, 0),
    ("SK1", 594, 156, 15, 0), ("SK2", 930, 98, 16, 0), ("RP2", 742, 178, 14, 0), ("R13", 806, 176, 13, 0), ("R25", 887, 197, 13, 90), ("R24", 810, 268, 15, 0),
    ("PL3", 880, 273, 16, 0), ("TR2", 947, 271, 16, 0), ("TR3", 947, 135, 14, 0), ("IC22", 557, 316, 15, 0), ("R26", 722, 345, 15, 0), ("RP3", 660, 364, 15, 0),
    ("R7", 689, 382, 13, 90), ("R8", 725, 396, 13, 90), ("C25", 678, 420, 13, 90), ("R3", 442, 540, 14, 0), ("TR1", 698, 614, 15, 90), ("R1", 547, 632, 13, 0),
    ("IC26", 237, 531, 14, 0), ("IC25", 368, 529, 13, 0), ("IC27", 98, 552, 13, 0), ("XT1", 45, 747, 14, 0), ("C33", 140, 750, 14, 0), ("CV", 184, 762, 14, 0),
    ("1", 190, 787, 14, 0), ("C32", 280, 722, 13, 60), ("C31", 298, 612, 13, 90), ("R21", 373, 780, 14, 0), ("XT2", 441, 688, 14, 90), ("C2", 648, 706, 13, 90),
    ("C1", 684, 699, 14, 0), ("C3", 506, 776, 14, 0), ("+", 585, 750, 18, 0), ("IC21", 262, 858, 14, 0), ("IC20", 478, 856, 14, 0), ("IC8", 690, 857, 14, 0),
    ("IC7", 903, 872, 15, 0), ("C12", 20, 916, 14, 90), ("R9", 181, 906, 13, 90), ("C26", 148, 962, 13, 90), ("IC12", 104, 974, 14, 0), ("IC19", 888, 972, 14, 0),
    ("C14", 200, 1192, 13, 0), ("C15", 312, 1192, 13, 0), ("C16", 424, 1192, 13, 0), ("C17", 531, 1192, 13, 0), ("C18", 645, 1192, 13, 0), ("C20", 870, 1192, 13, 0),
    ("R12", 789, 1249, 13, 0), ("R2", 933, 924, 14, 90), ("R4", 1003, 1184, 13, 0), ("IC11", 1049, 959, 14, 90), ("LK", 1292, 899, 14, 0), ("R6", 1356, 868, 14, 90),
    ("IC5", 1443, 986, 15, 90), ("IC6", 1443, 1172, 15, 90), ("IC4", 1041, 1166, 15, 90), ("IC9", 1617, 428, 14, 0), ("IC10", 1798, 433, 15, 0),
    ("SW1", 1792, 381, 13, 0), ("PL1", 1212, 128, 14, 0), ("PL2", 1532, 131, 14, 0), ("RP1", 1336, 162, 13, 0), ("C21", 1465, 177, 14, 0), ("IC1", 1815, 172, 13, 0),
    ("C8", 1936, 279, 16, 0), ("C13", 1945, 168, 12, 0), ("MO1", 14, 96, 11, 0), ("C29", 14, 292, 12, 90),  ("C34", 1535, 846, 12, 0)]  # fmt: skip

TITLE = [
    ("ORIC-1", 1005, 1150, 1257, 30),
    ("Designed by", 1007, 1170, 1289, 22),
    ("TANGERINE COMPUTER SYSTEMS Ltd", 1007, 1575, 1315, 24),
]  # left, right, middle, height

# bundles of tracks on the parts side: number, step x and y, points
BUNDLES = [
    (9, 8.3, 0, ((1465, 104), (1505, 160), (1505, 250), (1565, 312), (1565, 325))),
    (4, 9, 0, ((310, 855), (310, 818), (356, 772), (356, 745))),
    (6, 25, 0, ((1477, 1030), (1477, 1036), (1500, 1048))),
    (7, 25, 0, ((1625, 1030), (1650, 1048), (1650, 1054))),
    (5, 7, 0, ((1405, 1075), (1405, 1160), (1392, 1230))),
    (4, 9, 0, ((700, 820), (700, 862))),
    (3, 8, 8, ((610, 275), (650, 275), (650, 292))),
    (8, 9, 0, ((860, 845), (860, 965))),
    (3, 9, 6, ((440, 846), (482, 806), (482, 780))),
    (5, 24.5, 0, ((1633, 1210), (1633, 1278))),
]


def tops():
    """Tracks of the parts side round the loudspeaker, the ROM and the chips in front of them, read off the squared-up still.
    Their ends under the loudspeaker are an ESTIMATE."""
    out = [[(904, 553), (947, 553), (947, 728), (982, 763), (982, 958)]]
    for i in range(8):  # from the ULA to the rear end of the sound chip
        x, y = 955 + 8 * i, 718 - 5 * i
        a, u, e = 993 + 7.7 * i, 528 - 25.1 * i, 1178 - 12 * i
        out.append([(904, u), (x, u), (x, y), (a, y + a - x), (a, e - 6), (a + 6, e), (1052, e)])
    out += [[(1025, 660), (1025, 690), (1066, 731), (1066, 1050)]]
    out += [[(x, y), (x, 1050)] for x, y in ((1090, 672), (1115, 684), (1140, 696))]
    out += [[(a - 60, y - 60), (a, y), (a, 1050)] for a, y in ((1165, 787), (1190, 797), (1214, 808), (1240, 820))]
    out += [[(1377, 690), (1377, 876)], [(1388, 672), (1388, 856), (1403, 871), (1403, 876)]]
    out += [
        [(1415, 690), (1415, 880), (1425, 891), (1425, 1105)],
        [(1424, 672), (1424, 874), (1435, 886), (1435, 1055)],
    ]
    for i in range(10):  # down to the rear row of the 6502A, on either side of the ROM
        x, t = 1494 + 8 * i, 1472 + 12.6 * i
        out.append([(x, 420 + 14 * i), (x, 846 - abs(x - t)), (t, 846), (t, 868)])
        x = 1612 + 9.6 * i
        out.append([(x, 335), (x, 798 + 1.5 * i), (x + 38, 836 + 1.5 * i), (x + 38, 868)])
    out += [[(1592, 335), (1592, 441), (1581, 452)], [(1602, 335), (1602, 466), (1581, 477)]]
    out += [[(1712, 335), (1712, 379), (1748, 415), (1748, 828), (1770, 850), (1770, 868)]]
    out += [[(1720, 335), (1720, 376), (1759, 415), (1759, 826), (1783, 850), (1783, 868)]]
    jog = (600, 588, 560, 566, 572, 577, 550, 540, 0, 0)
    for i in range(10):  # from under the heat sink through the empty ROM place
        a, e, y = 1728 + 8.3 * i, 1806 + 9 * i, 372 - 3.0 * i
        low = jog[i] or 838
        out.append(
            [
                (a, 335),
                (a, y),
                (a + 45, y + 45),
                (e, y + 45 + 0.35 * (e - a - 45)),
                (e, low),
                (e + 12, low + 12),
                (e + 12, 868),
            ]
        )
    return out


VIAS = [
    (1845, 500),
    (1823, 535),
    (1878, 512),
    (1870, 537),
    (1901, 488),
    (1896, 561),
    (1820, 698),
    (1793, 722),
    (1960, 822),
    (1490, 748),
    (1499, 688),
]
VIAS += [t[0] for t in tops() if 640 < t[0][1] < 770 or 1490 < t[0][0] < 1570]
# on the solder side: bundles in the same pixels (seen through the board), after video still pcb/emolevy-alta-vLXb*
UNDER = [
    (10, 5.6, 0, ((1012, 680), (1012, 262), (1048, 226))), (10, 0, 6.6, ((1046, 226), (1396, 226), (1480, 140))), (8, 0, 13, ((700, 372), (842, 372), (856, 384), (880, 384))),
    (8, 0, 13, ((700, 540), (842, 540), (856, 528), (880, 528))), (12, 0, 25, ((915, 440), (1006, 440))), (7, 6, 6, ((445, 445), (470, 400), (560, 320), (600, 320))),
    (3, 0, 12, ((450, 232), (740, 232), (760, 250))), (5, 6, 6, ((455, 870), (560, 790), (700, 780), (880, 770))), (7, 0, 13, ((110, 1010), (160, 1020), (330, 1010), (880, 1010))),
    (14, 24.9, 0, ((1477, 1026), (1477, 1050))), (9, 0, 9, ((1000, 1060), (1400, 1060), (1440, 1020), (1475, 1020))), (10, 9, 0, ((1590, 460), (1590, 780), (1640, 860))),
]  # fmt: skip
HEAVY = [  # wide supply tracks underneath: width, points
    (22, ((445, 325), (445, 62), (890, 62), (918, 92), (958, 92), (1018, 26), (1985, 26), (1985, 1310), (22, 1310), (22, 150), (60, 118))),
    (20, ((22, 552), (440, 552), (470, 500))), (14, ((40, 962), (440, 942), (900, 912))), (14, ((40, 795), (220, 780), (290, 715), (440, 712))),
]  # fmt: skip

# --- keyboard board, solder side ------------------------------------------------------------------

KW, KH = 2660, 1300
KSX, KSY, KX0, KREAR = 10.07, 9.87, 1322, 148.6
KZ = (-1.2, 0.4)  # solder side and switch side in the case frame


def KX(px):
    return (KX0 - px) / KSX


def KY(py):
    return KREAR - py / KSY


def kpx(x):
    return KX0 - x * KSX


def kpy(y):
    return (KREAR - y) * KSY


SLOT = (912, 140, 1340, 232)
RIBBON = (957, 1312)
KEY_BOLTS = [
    (30, 425),
    (20, 990),
    (1379, 230),
    (2607, 417),
    (2603, 1175),
]  # hold the keyboard to five posts of the case
KEY_SCREWS = [(289, 342), (1250, 342), (2200, 338), (80, 725), (722, 678), (1285, 715), (1872, 674), (2433, 715), (322, 1067), (1278, 1097), (2537, 1055), (165, 1258), (555, 1258),
              (2046, 1212), (2297, 1252)]  # fmt: skip
PEG = (1415, 415)
FOAM = (529, 1884, 22.4, 34.8)  # pixels, then case y
IC = (1938, 187)  # 4051 on the switch side
# wire links on the switch side: x, y from, y to (each end is a pad here)
LINKS = [
    *((x, 163, 274) for x in (1590, 1620, 1646, 1684, 1712, 1747, 2075, 2151)), *((x, 50, 160) for x in (408, 445)), *((x, 122, 235) for x in (760, 787)),
    *((x, 147, 260) for x in (848, 876)), (735, 100, 210), (808, 160, 273), (705, 175, 287), (1810, 185, 298), (2115, 150, 262), (2252, 176, 286),
    (2428, 176, 286), (2493, 163, 273), (2517, 163, 273), (1440, 190, 304), (1645, 52, 163), (1725, 26, 137), (1775, 38, 150), (1803, 38, 150), (1830, 38, 150),
    (257, 288, 400), (448, 285, 400), (640, 285, 400), (830, 285, 400), (1022, 285, 400), (1213, 285, 400)]  # fmt: skip
KEY_PADS = ((-12, 9), (20, -9))  # solder joints of a key switch, from its middle
HOLES = [(29, 202, 9), (1975, 1165, 20), (700, 1165, 20), (2577, 1244, 9)]  # x, y, radius
