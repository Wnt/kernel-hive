"""Where everything sits inside the Sinclair QL: main board of Issue 6, the two Microdrives, heat sink, keyboard plate.

SCALED     from the maker's own drawing of the Issue 6 board (QL Service Manual, October 1985, figure 5.2) in the pixels of its
           three pages: A = left, B = middle, C = right. Each page is laid along x so that the sockets meet the openings of the
           closed case; that stretches the board by up to 2 % in x and shortens it by 1.7 % in y. Chips keep their true size.
           Microdrive: figure 4.3, scaled by the 20 mm between the two motor location holes (figure 4.1).
Machine frame of ql_case.py: millimetres, x from the left end, y from the front edge, z from the underside.
"""

REAR = 129.6
ZB, THICK = 7.6, 1.6  # top of the board
PAGES = {
    "A": ((222, 89.1), (565, 136.85), (929, 185.8), (1127, 213.0), (1323, 239.8)),
    "B": ((203, 185.8), (403, 213.0), (601, 239.8), (797, 266.8), (1605, 379.3)),
    "C": ((340, 312.8), (817, 379.3), (989, 402.0), (1156, 424.6), (1347, 450.6)),
}
TOPS = {"A": 380, "B": 370, "C": 380}


def X(page, px):
    p = PAGES[page]
    i = max(0, min(len(p) - 2, sum(px >= q[0] for q in p) - 1))
    (a, u), (b, v) = p[i], p[i + 1]
    return u + (px - a) * (v - u) / (b - a)


def Y(page, py):
    return REAR - (py - TOPS[page]) / 7.46


def at(page, px, py):
    return X(page, px), Y(page, py)


BOARD = (89.1, 457.4, 16.2, REAR)  # frame of the board's pictures
POSTS = [(433.0, 119.0), (301.0, 117.6), (162.5, 116.0)]  # screw posts of the case that pass through it
OUTLINE = [  # counter-clockwise
    (89.1, 16.4), (323.0, 16.2), (323.0, 60.8), (449.8, 60.8), (449.8, 71.0), (457.4, 71.0), (457.4, 93.4), (449.8, 93.4),
    (449.8, 98.1), (457.4, 98.1), (457.4, REAR), (166.6, REAR), (159.2, 122.4), (112.0, 122.4), (107.8, REAR), (89.1, REAR),
]  # fmt: skip
BOARD_SCREWS = [(107.0, 74.0), (378.0, 65.0)]

# part, reference, page, middle in px, pins, wide, socket height, printed lines, logo
CHIPS = [
    ("ic_cpu", "IC18", "A", 455, 968, 48, True, 3.6, ("MC68008P8", "PR48440"), "motorola"),
    ("ic_8301", "IC22", "A", 602.5, 930, 40, True, 3.6, ("PS P B", "CLA2310", "Y8448D"), None),
    ("ic_8302", "IC23", "B", 835, 700, 40, True, 3.6, ("ZX8302", "©1983 SINCLAIR", "NCR 031725", "F811964N8422"), None),
    ("ic_8049", "IC24", "B", 1126, 1014, 40, True, 3.6, ("NEC   8441P8", "8049H111 ©SZX83V0-7"), "ireland"),
    ("roms", "IC33", "A", 1030, 705, 28, True, 3.6, ("444 VH 4403", "23256-1104", "QL.JM 0000", "© 1983 SINCLAIR", "KOREA-A"), "vti"),
    ("roms", "IC34", "A", 1216, 705, 28, True, 3.6, ("441 VA 4849", "23128-1233", "QL.JM 8000", "© 1983 SINCLAIR", "KOREA-A"), "vti"),
    ("mainboard", "IC19", "A", 687, 650, 16, False, 0, ("PORTUGAL 8406E", "SN74LS257AN"), "ti"),
    ("mainboard", "IC20", "A", 816.5, 688, 16, False, 0, ("PORTUGAL 8406E", "SN74LS257AN"), "ti"),
    ("mainboard", "IC21", "A", 909, 706, 20, False, 0, ("PORTUGAL 8306B", "SN74LS245N"), "ti"),
    ("mainboard", "IC38", "A", 1346, 631, 20, False, 0, ("HAL16L8CN 8440", "QLMOD"), None),
    ("mainboard", "IC25", "A", 1437, 604, 14, False, 0, ("ENGLAND 401BB", "MC1488", "SN75188N"), None),
    ("mainboard", "IC26", "B", 994, 819, 14, False, 0, ("TAIWAN 401B", "MC1489/75189N"), None),
    ("mainboard", "IC28", "B", 1264, 733, 20, False, 0, ("MC1377P", "T8439"), None),
]  # fmt: skip
RAM_LINES = ("W.GERMANY 8421", "HM4864P-2", "UND01TT")
CHIPS += [("mainboard", f"IC{i + 1}", "A", 723 + 92.8 * i, 952, 16, False, 0, RAM_LINES, "hitachi") for i in range(7)]
CHIPS += [("mainboard", f"IC{i + 9}", "A", 723 + 92.8 * i, 1117, 16, False, 0, RAM_LINES, "hitachi") for i in range(8)]
CHIPS += [("mainboard", "IC8", "A", 1462, 1111, 16, False, 0, RAM_LINES, "hitachi")]

# name, page, px, py, upright on the page, kind: r resistor, g glass capacitor, d diode, c ceramic, b blue resistor
AXIAL = []


def column(page, px, ys, names, kind="r", up=False):
    AXIAL.extend((n, page, px, y, up, kind) for n, y in zip(names.split(), ys, strict=True))


def steps(a, n, by=18.3):
    return [a + by * i for i in range(n)]


column("A", 446, steps(587, 8), "R5 R6 R3 R4 R2 R1 R7 R47")
column("A", 567, steps(587, 8), "R79 R77 R73 R72 R74 R76 R78 R75")
for i, (n, x, y) in enumerate(
    [
        ("DC1", 733, 630),
        ("DC2", 863, 628),
        ("DC3", 1104, 628),
        ("DC4", 1291, 628),
        ("DC5", 1392, 628),
        ("DC9", 372, 965),
        ("DC17", 377, 1132),
    ]
):
    AXIAL.append((n, "A", x, y, True, "g"))
AXIAL += [("R71", "A", 357, 1132, True, "r"), ("DC18", "A", 601, 1180, False, "g"), ("R92A", "A", 355, 513, True, "")]
AXIAL += [("C2", "A", 680, 801, True, "g"), ("R70", "A", 700, 801, True, "r")]
AXIAL += [(f"DC{10 + i}", "A", 677 + 92.8 * i, 965, True, "g") for i in range(7)]
AXIAL += [(f"DC{19 + i}", "A", 677 + 92.8 * i, 1132, True, "g") for i in range(7)]
AXIAL += [("DC26", "A", 1326, 1130, True, "g"), ("DC27", "A", 1418, 1130, True, "g")]
AXIAL += [("C53", "A", 1341, 822, False, "y"), ("R46", "A", 1341, 840, False, "r")]
AXIAL += [
    ("R68", "A", 1400, 1003, False, "r"),
    ("R69", "A", 1400, 1021, False, "r"),
    ("R96", "A", 1262, 505, False, "r"),
]
for x, n, y in ((908, "R9 DC6", 0), (928, "R8 R89", 0), (948, "R92 R90", 0)):
    a, b = n.split()
    AXIAL += [(a, "B", x, 456, True, "r"), (b, "B", x, 570, True, "g" if b == "DC6" else "r")]
AXIAL += [("R10", "B", 990, 418, False, "r"), ("C48", "B", 990, 437, False, "r")]
AXIAL += [("R61", "B", 1124, 404, False, "r"), ("C36", "B", 1124, 423, False, "g")]
column("B", 995, (650, 668, 686, 705, 723), "R17 R80 R91 C1 R48")
AXIAL += [
    ("DC8", "B", 1040, 806, True, "g"),
    ("R86", "B", 1167, 779, False, "r"),
    ("R85", "B", 1205, 623, False, "r"),
]
column("B", 832, steps(984, 12), "R66 R65 R64 R63 R62 D11 D10 D9 D8 D7 D6 D5")
column("B", 948, steps(984, 12), "R67 D3 D2 D1 R24 R23 R22 R21 R20 R19 R18 R94")
AXIAL += [("R98", "B", 1048, 1020, True, "y"), ("D4", "B", 1040, 1142, True, "d")]
column("B", 1362, (623, 642, 660, 679, 697, 716, 761, 780, 798, 816), "C43 R50 R51 R54 C29 C31 C26 C28 C27 R25")
column("B", 1479, steps(634, 9, 18.5), "R52 R53 C45 R55 C33 C34 C30 C32 R26")
AXIAL += [
    ("R28", "B", 1490, 838, False, "r"),
    ("R32", "B", 1490, 857, False, "r"),
    ("L3", "B", 1506, 448, True, "green"),
]
AXIAL += [("D25", "C", 910, 442, True, "d"), ("D26", "C", 1068, 453, True, "d"), ("R14", "C", 1088, 453, True, "r")]
AXIAL += [
    ("R15", "C", 1339, 484, False, "r"),
    ("R16", "C", 1152, 530, True, "r"),
    ("L5", "C", 1197, 602, False, "coil"),
]
AXIAL += [("C44", "C", 1077, 560, False, "g"), ("C44A", "C", 1077, 577, False, "g"), ("R49", "C", 806, 691, False, "r")]
column("C", 776, steps(523, 6, 18.4), "R87 R88 R56 R57 R58 R59")
column("C", 1077, (690, 708, 727), "R11 R12 R95")
column("C", 1193, steps(690, 6, 18.4), "D29 R99 R27 R29 R33 D17")
column("C", 889, (786, 805, 824), "R104 D16 C19")
AXIAL += [("R103", "C", 889, 860, False, "r"), ("D28", "C", 1005, 855, False, "d"), ("C46", "C", 1122, 855, False, "g")]
AXIAL += [("C20", "C", 1240, 838, False, "g"), ("R102", "C", 1240, 857, False, "r")]
AXIAL = [
    (n, p, x, y, u, "d" if n[0] == "D" and n[1] != "C" else "g" if n[0] == "C" and k == "r" else k)
    for n, p, x, y, u, k in AXIAL
]

# blue electrolytics lying down: name, page, px, py, along x, length, diameter
LYING = [
    ("C4", "A", 1405, 512, True, 13.0, 5.6), ("C35", "B", 1066, 580, False, 17.0, 7.6), ("C23", "B", 1119, 580, False, 14.0, 6.0),
    ("C24", "B", 1140, 700, True, 14.0, 5.8), ("C25", "B", 1140, 747, True, 14.0, 5.8), ("C37", "C", 938, 571, False, 19.0, 10.2),
]  # fmt: skip
# standing: name, page, px, py, diameter, height, colour
STANDING = [
    ("C39", "C", 1065, 795, 10.4, 17.0, "capblue"), ("C41", "C", 1292, 605, 5.6, 7.6, "bead2"), ("C42", "C", 1296, 648, 5.0, 7.6, "bead2"),
    ("C22", "C", 1165, 660, 5.6, 8.0, "capblue"), ("C47", "C", 1216, 660, 5.6, 8.0, "capblue"), ("C38", "C", 868, 655, 5.6, 8.0, "capblue"),
    ("C40", "C", 865, 725, 5.6, 8.0, "capblue"), ("C21", "C", 810, 729, 5.6, 8.0, "capblue"),
]  # fmt: skip
SMALL = [  # transistors and small regulators: name, page, px, py, turn
    ("TR8", "A", 1212, 537, 0), ("TR9", "C", 775, 648, 180), ("TR1", "C", 910, 680, 180), ("IC37", "C", 984, 667, 0), ("TR6", "C", 757, 732, 90),
    ("TR3", "C", 895, 760, 0), ("TR7", "C", 962, 770, -90), ("TR5", "C", 996, 770, 90), ("TR4", "C", 1160, 810, 0),
    ("TR2", "C", 1242, 405, 0), ("IC36", "C", 1196, 488, 0),
]  # fmt: skip
CRYSTALS = [("X1", "A", 779, 797, True), ("X4", "B", 928, 838, False), ("X3", "B", 1362, 738, True)]
X2 = ("B", 915, 700)
MOD = (321.4, 361.4, 97.2, 126.0, 24.2)  # tin box of the modulator: x0, x1, y0, y1, top
ROWS = [("J11", "B", 599, 808, 9), ("J12", "B", 812, 1058, 11)]  # membrane sockets, contacts
ROW_Y = Y("B", 936)
LED_PLUG = (X("B", 1021), Y("B", 562))
MOLEX = (411.0, 109.1)
SWITCH = (X("C", 1167), 455.4, Y("C", 580), Y("C", 505))
HBC = [(X("C", 734), Y("C", 810)), (X("C", 1267), Y("C", 808))]
WORDS = [  # text, page, px, py, height in mm, turn
    ("QL", "A", 950, 545, 2.0, 0), ("1984 ©", "A", 1133, 526, 1.5, 0), ("ISS.6", "A", 1172, 507, 1.7, 0), ("PCP", "A", 262, 428, 1.6, 0),
    ("A B", "A", 262, 470, 1.4, 0), ("J1", "A", 330, 985, 1.7, 90), ("J2", "A", 372, 442, 1.6, 0), ("J3", "A", 925, 500, 1.6, 0),
    ("J4", "A", 1080, 500, 1.6, 0), ("J5", "A", 1240, 500, 1.6, 0), ("J6", "B", 715, 498, 1.6, 0), ("J11", "B", 700, 893, 1.6, 0),
    ("J12", "B", 860, 893, 1.6, 0), ("M1", "B", 1240, 398, 1.6, 0), ("J7", "C", 860, 526, 1.6, 0), ("HBC1", "C", 775, 846, 1.4, 0),
    ("HBC2", "C", 1290, 780, 1.4, 0), ("TR8", "A", 1180, 548, 1.3, 0),
]  # fmt: skip
WORDS += [(r, p, x + 34, y, 1.3, 0) for r, p, x, y in (("IC38", "A", 1346, 520), ("IC25", "A", 1437, 520))]
SINCLAIR = ("A", 995, 521, 21.5)

# --- Microdrive ----------------------------------------------------------------------------------
MDV_X, MDV_Y, PITCH, PX = 323.2, 17.9, 73.8, 8.26
DECK_Z = 32.4  # top of the chassis; the cartridge slides over it


def M(px, py):
    """Place on the chassis of drive 1, from figure 4.3."""
    return MDV_X + (px - 420) / PX, MDV_Y + (1066 - py) / PX


ROLLER = M(582, 877)
MOTOR_R, MOTOR_Z = 14.5, (10.2, 30.6)
HEAD = (M(674, 841), M(757, 747))
FIX_TOP = [M(841, 787), M(509, 1040)]  # drive screws from above
FIX_LOW = (356.8, 31.0)  # the third one, from below; drive 2: + 74.9
SPEAKER = (385.0, 30.5, 11.5)
CARD = (325.0, 395.4, 59.7, 61.3)  # small board: x0, x1, front and rear face
CARD_Z = (9.2, 40.9)


def D(px, py):
    """Place on the small board of drive 1 (page C): x and height; the drawing shows it hanging, its lower edge is the top."""
    return CARD[0] + (px - 432) / 7.65, CARD_Z[0] + (py - 918) / 7.46


CARD_OUTLINE = [(432, 918), (895, 918), (895, 1037), (970, 1037), (970, 1100), (947, 1100), (947, 1115), (970, 1115), (970, 1147),
                (780, 1147), (780, 1154), (620, 1154), (620, 1147), (466, 1147), (466, 1103), (432, 1103)]  # fmt: skip
CARD_AXIAL = [("C17", 500, 1057, False, "g"), ("DC28", 608, 1057, False, "g"), ("R44", 742, 935, False, "r"), ("C15", 742, 953, False, "g"), ("R100", 765, 971, False, "r"),
              ("C5", 742, 1010, False, "g"), ("R34", 809, 962, True, "r"), *((n, 828 + 18.6 * i, 980, True, k) for i, (n, k) in enumerate((("R42", "r"), ("C13", "g"), ("C51", "g"), ("C49", "g")))),
              ("D14", 788, 1092, True, "d"), *((n, 813 + 19 * i, 1092, True, k) for i, (n, k) in enumerate((("R36", "r"), ("R40", "r"), ("R38", "r"), ("D12", "d"))))]  # fmt: skip

# --- heat sink ------------------------------------------------------------------------------------
SINK = (363.4, 457.4, 79.0, 114.4)
SINK_Z = (19.2, 21.6, 39.4)
FINS = [363.9 + 5.45 * i for i in range(8)] + [420.4 + 5.2 * i for i in range(8)]

# --- keyboard --------------------------------------------------------------------------------------
PLATE = (12.0, 319.0, 16.2, 127.0)
NOTCH = (237.0, 304.0, 119.5)  # rear edge stands back where the tails come round
PLATE_Z = 25.2
PLATE_SCREWS = [(45.0, 38.2), (39.7, 86.5), (125.0, 69.0), (216.7, 66.3), (301.0, 42.0), (268.0, 81.5)]
PLATE_HOLES = [(71, 37.5), (143.6, 68.3), (198.6, 67), (62, 86), (187, 27.6), (61.5, 107.7)]


def pads():
    """{(reference, pin): (x, y)} of every lead of the main board; the pins of a chip as usual from the rear left corner."""
    out = {}
    for _, ref, page, px, py, n, wide, *_ in CHIPS:
        x, y = at(page, px, py)
        for i in range(n // 2):
            u = y + (n / 4 - 0.5 - i) * 2.54
            for s in (-1, 1):
                out[ref, i + 1 if s < 0 else n - i] = (x + s * (7.62 if wide else 3.81), u)
    for name, page, px, py, up, _ in AXIAL:
        x, y = at(page, px, py)
        for i, s in enumerate((-1, 1)):
            out[name, i] = (x, y + s * 5.08) if up else (x + s * 5.08, y)
    for name, page, px, py, flat, ln, _ in LYING:
        x, y = at(page, px, py)
        for i, s in enumerate((-1, 1)):
            h = ln / 2 + 1.6
            out[name, i] = (x + s * h, y) if flat else (x, y + s * h)
    for name, page, px, py, dia, *_ in STANDING:
        x, y = at(page, px, py)
        out[name, 0], out[name, 1] = (x - dia * 0.24, y), (x + dia * 0.24, y)
    for name, page, px, py, turn in SMALL:
        x, y = at(page, px, py)
        for i, s in enumerate((-1, 0, 1)):
            out[name, i] = (x, y + s * 1.9) if turn % 180 else (x + s * 1.9, y)
    for name, page, px, py, flat in CRYSTALS:
        x, y = at(page, px, py)
        for i, s in enumerate((-1, 1)):
            out[name, i] = (x + s * 2.45, y) if flat else (x, y + s * 2.45)
    for i in range(32):  # expansion connector: two rows
        for r in (0, 1):
            out["J1", 2 * i + r] = (95.6 + 2.54 * r, 105.2 - 2.54 * i)
    for i in range(16):  # ROM connector
        for r in (0, 1):
            out["J2", 2 * i + r] = (117.2 + 2.54 * i, 106.4 + 2.3 * r)
    for name, page, a, b, n in ROWS:
        x = (X(page, a) + X(page, b)) / 2
        for i in range(n):
            out[name, i] = (x + (i - (n - 1) / 2) * 2.54, ROW_Y)
    for i in range(6):
        out["J6", i] = (LED_PLUG[0], LED_PLUG[1] + (i - 2.5) * 2.54)
        for j, x in enumerate((185.8, 213.0, 239.8, 266.8)):
            out[f"J{j + 3}", i] = (x + (i - 2.5) * 1.9, 117.4 + 2.2 * (i % 2))
    for q, (x, y) in enumerate(HBC):
        for i in range(7):
            for r in (0, 1):
                out[f"HBC{q + 1}", 2 * i + r] = (x + (i - 3) * 2.54, y + (r - 0.5) * 2.54)
    for i in range(3):
        out["IC35", i] = (MOLEX[0] + (i - 1) * 2.54, MOLEX[1])
    return out
