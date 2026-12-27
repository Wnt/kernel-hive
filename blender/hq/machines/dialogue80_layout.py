"""Measures and tables of the Ampex Dialogue 80, for both Pythons: no Blender, no Pillow. Sources: dialogue80.sources.md.

Display frame, millimetres: x to the viewer's right, y = 0 at the lower front edge of the black panel, z = 0 the desk.
Two tilted frames hang on it, both with their origin at that lower edge:
  box   (x, u, v)  the housing, whose axis falls TH degrees to the rear;
  panel (x, d, w)  the black front, which leans back T degrees; d is the depth behind it.
"""

import math

from machines.ibm5160_layout import Board

T, TH = 15.7, 6.2
A = math.radians(T - TH)  # the panel seen from the box
EDGE = 94.0  # height of the panel's lower edge
TERM = (0.0, -240.0, 0.0)  # moves the display frame so that the middle of the foot is the origin
PW, PH, PR = 390.0, 257.0, 21.0  # black panel
RIM = 10.8  # light rim round it
REAR = 410.0  # u of the rear wall
SEAM = 122.0  # v of the parting line
RING = 36.0  # depth of the front ring
HOLE = (-168.0, 107.0, 17.0, 236.0)  # recess in the panel
PIC = (-158.0, 92.0, 31.0, 224.0)  # opening round the glass
CX, CW = (PIC[0] + PIC[1]) / 2, (PIC[2] + PIC[3]) / 2
RADIUS, APEX = 500.0, 34.0
RASTER = (206.0, 135.0)
FOOT = (292.0, 114.0, 365.0)  # width, front and rear of the base
BU, BV = 347.0, -45.0  # component side of the logic board (u) and the lower edge of its tab (v)

# --- keyboard: flat frame, x and y on the plate, y = 0 the middle of the second key row, z = 0 the plate ------

U = 19.05
KX, KY = -190.5, 38.1  # middle of the key "1"
PLATE = (467.0, 179.0, 27.0, -2.5, 13.5)  # width, depth, corner, middle
KTILT, KMID = 10.5, 47.0  # slope, and height of the plate's middle above the desk
KEYS = (15.0, -200.0, 0.0)  # where the keyboard's middle stands in the display frame
KRIM = 7.2
CORD = (-66.0, 84.0)  # hole in the bottom shell, from the keyboard's middle
MAIN = [(-226.5, 50), (-226.5, -29), (-192, -29), (-192, -48), (29, -48), (29, -29), (68, -29), (68, 50)]
OPENINGS = [MAIN, [(74, 49), (74, -49), (136, -49), (136, 49)], [(74, 78), (74, 57), (136, 57), (136, 78)],
            [(141, 49), (141, -49), (221, -49), (221, 49)]]  # fmt: skip


def keys():
    """[(column of the left edge from the middle of "1", row, width, height, tone, words)]; a tone of "b" is blue-black."""
    k = []

    def run(x, row, spec, tone="a"):
        for e in spec:
            w, s = e if isinstance(e, tuple) else (1, e)
            k.append((x, row, w, 1, tone, s))
            x += w

    run(
        -1.75,
        0,
        [
            (1.25, "|/\\"),
            "!/1",
            '"/2',
            "#/3",
            "$/4",
            "%/5",
            "&/6",
            "'/7",
            "(/8",
            ")/9",
            "_/0",
            "*/:",
            "=/-",
            "`/@",
            "TAB",
        ],
    )
    run(-1.75, 1, [(1.75, "ESC"), *"QWERTYUIOP", "~/^", "LINE/FEED", (1.5, "RETURN")])
    run(-1.75, 2, ["CAPS//LOCK", "CTRL", *"ASDFGHJKL", "+/;", "{/[", "}/]", (1.25, "PAGE/NEW/LINE")])
    run(-1.75, 3, ["BREAK", (1.5, "SHIFT"), *"ZXCVBNM", "</,", ">/.", "?//", (1.5, "SHIFT"), (1.25, "DEL")])
    run(0, 4, [(1.75, "PROG A")], "b")
    run(1.75, 4, [(8, "")])
    run(9.75, 4, [(1.75, "PROG B")], "b")
    nav = {-1.5: ("PRINT", "SEND/LINE", "SEND/PAGE"), 0: ("BACK/TAB", "TAB/SET", "TAB/CLEAR"), 1: ("LINE/ERASE", "PAGE/ERASE", "CLEAR"),
           2: ("LINE/INS", "^u", "LINE/DEL"), 3: ("^l", "HOME", "^r"), 4: ("CHAR/INS", "^d", "CHAR/DEL")}  # fmt: skip
    for row, words in nav.items():
        for i, s in enumerate(words):
            run(14 + i, row, [s], "a" if s[0] == "^" or s == "HOME" else "b")
    pad = (
        ("PROT/MODE", "BLOCK=CONV", "WRITE/PROT", ""),
        ("7", "8", "9", "-"),
        ("4", "5", "6", "TAB"),
        ("1", "2", "3"),
        (",", "0", "."),
    )
    for row, words in enumerate(pad):
        run(17.5, row, words, "a" if row else "b")
    k.append((20.5, 3, 1, 2, "a", "ENTER>"))
    return k


# --- logic board, component side; a from its left edge, h from the lower edge of the tab ---------------------

BW, BH = 385.0, 302.0
OUTLINE = [(58.5, 5), (66, 0.5), (268, 0.5), (268, 22.5), (304.5, 22.5), (304.5, 0.5), (328, 0.5), (334, 7), (334, 38), (340, 43),
           (365, 43), (385, 62), (385, 280), (361, 302), (28, 302), (1.5, 280), (1.5, 62), (22, 43), (53, 43), (58.5, 37)]  # fmt: skip
SOCKETS = {"J1": 152.6, "J2": 218.7}  # a of the DB-25s, 19 mm up
JH = 19.0
DIPSW = [(87.0, 8.7), (87.0, 24.0), (157.6, 277.0), (265.5, 259.8), (301.2, 186.0)]  # SW1 SW2 SW3 SW4 SW5
DIPDOWN = (
    (6, 7, 9),
    (5,),
    (3, 4, 8),
    (1, 4, 5, 7, 8),
    (4, 5, 6, 7, 8, 9, 10),
)  # sliders that stand at OFF in the photo
INLET = (286.0, 11.5)  # the notch in the tab: room for a mains inlet

DIPS = [
    # x, pins, turn, kind, [(y, label)]: photo pixels of the picture 3736 wide
    (232, 16, 90, "chip", [(y, "4027") for y in (372, 490, 610, 730, 850, 975, 1092, 1212, 1330, 1450, 1576, 1696)]),
    (227, 18, 90, "blue", [(1840, "")]), (222, 14, 90, "chip", [(1986, "")]),
    (507, 18, 90, "blue", [(1843, "")]), (497, 14, 90, "chip", [(1988, ""), (2138, "")]), (522, 18, 90, "chip", [(2413, "")]),
    (885, 20, 90, "chip", [(556, "DM74LS374N"), (690, "DM74LS241N"), (835, ""), (975, ""), (1118, ""), (1262, ""), (1412, "")]),
    (857, 14, 90, "chip", [(1555, ""), (1695, ""), (1838, "DM74S10N"), (1988, ""), (2270, "")]), (857, 16, 90, "chip", [(2128, "")]),
    (848, 14, 90, "white", [(2413, "")]), (991, 8, 90, "chip", [(205, "")]), (1280, 8, 90, "chip", [(215, "")]),
    (1208, 16, 90, "chip", [(405, "SN74LS424N"), (1265, "DM74LS151N"), (1412, "DM74LS151N"), (1550, "SN74LS253N"), (1693, "SN74LS253N")]),
    (1233, 20, 90, "chip", [(552, "DM74LS374N"), (1125, "DM74LS373N")]),
    (1213, 18, 90, "chip", [(695, "P2111A-4"), (833, "P2111A-4"), (975, "P2111A-4")]),
    (1195, 14, 90, "chip", [(1838, ""), (1983, ""), (2123, "SN74S74N"), (2266, "SN74LS74AN")]),
    (1550, 14, 90, "chip", [(135, "DM74LS00N")]), (1547, 14, 90, "chip", [(415, "DS1488N")]),
    (1558, 24, 0, "chip", [(640, "MM52116")]), (1558, 40, 0, "chip", [(1080, "SMC CRT-5037")]), (1562, 16, 90, "chip", [(1412, "DM74LS283N")]),
    (1560, 20, 90, "chip", [(1550, "DM74LS241N"), (1696, "DM74LS241N")]),
    (1525, 14, 90, "chip", [(1858, "DM74LS04N"), (1978, "SN74LS74AN"), (2266, "SN74LS32N"), (2408, "DM74LS10N")]), (1525, 16, 90, "chip", [(2123, "")]),
    (1895, 14, 90, "chip", [(135, "DM74LS04N"), (275, "SN74LS03N"), (420, "DM74LS00N"), (565, "SN7425N")]), (1898, 16, 90, "chip", [(700, "SN74LS166N")]),
    (1913, 40, 0, "chip", [(1080, "SMC COM8017")]), (1925, 20, 90, "chip", [(1550, "DM74LS241N"), (1696, "DM74LS373N")]),
    (1910, 14, 90, "chip", [(1841, ""), (2263, "DM74LS10N")]), (1910, 16, 90, "chip", [(1980, "SN74LS14N"), (2121, "SN74LS175N")]), (1905, 14, 90, "white", [(2400, "")]),
    (2251, 14, 90, "chip", [(145, "DM74LS04N"), (285, "DM74LS10N"), (427, "DM74LS00N"), (567, "DM74LS02N"), (707, "DM74LS00N"), (848, "SN74LS86N")]),
    (2255, 40, 0, "chip", [(1200, "")]), (2246, 20, 90, "chip", [(1548, "SN74LS245N"), (1695, "DM74LS241N")]),
    (2246, 16, 90, "chip", [(1833, "DM74LS138N"), (2113, "")]), (2240, 14, 90, "chip", [(1976, ""), (2262, ""), (2403, "")]),
    (2580, 14, 90, "chip", [(150, ""), (573, "MC1489A"), (715, "SN7425N"), (850, "SN74LS74AN"), (1270, "SN74S04N"), (1410, "DM74LS04N")]),
    (2614, 20, 90, "chip", [(990, "DM74LS373N"), (1130, "DM74LS373N")]), (2608, 18, 90, "chip", [(1553, "MM2114N"), (1700, "MM2114N")]),
    (2581, 24, 0, "chip", [(1983, "MM52116")]), (2920, 16, 90, "chip", [(160, "")]),
    (2913, 14, 90, "chip", [(297, ""), (440, ""), (573, "DM74LS00N"), (715, "SN74S74N"), (855, "DM74S10N"), (995, "DM74LS04N"), (1693, "")]),
    (2912, 14, 90, "white", [(1270, "")]), (2923, 20, 90, "chip", [(1410, "DM74LS241N"), (1555, "DM74LS374N")]),
    (2796, 24, 0, "chip", [(1933, "MM52116")]), (3006, 24, 0, "chip", [(1928, "MM52116"), (2308, "MM52116")]), (3213, 24, 0, "chip", [(1928, "MM52116"), (2308, "MM52116")]),
    (3243, 14, 90, "chip", [(305, "SN74LS05N"), (445, ""), (580, ""), (715, "SN74S74N"), (990, "DM74S10N"), (1130, ""), (1410, ""), (1553, "")]),
    (3245, 16, 90, "chip", [(855, "SN74LS174N"), (1270, "DM74LS163N")]),
    (3578, 14, 90, "chip", [(497, "DM7406N"), (860, "DM74LS04N"), (990, ""), (1130, ""), (1430, "")]), (3588, 16, 90, "chip", [(1245, "")]),
]  # fmt: skip
# places without a chip: x, pins, turn, [y]
BARE = [(513, 16, 90, (385, 505, 625, 745, 862, 980, 1100, 1220, 1337, 1457, 1576, 1693)), (235, 16, 90, (2125,)), (3570, 14, 90, (720,)),
        (3583, 16, 90, (1968, 2108)), (3253, 14, 90, (1690,)), (2571, 24, 0, (2298,)), (2781, 24, 0, (2298,))]  # fmt: skip
# blue decoupling capacitors
CAPS = [(125, y) for y in (372, 485, 600, 733, 850, 970, 1085, 1210, 1330, 1455, 1576, 1696)] + [
    (350, y) for y in (487, 610, 733, 853, 970, 1087, 1215, 1330, 1450, 1573, 1690)
] + [(620, y) for y in (370, 495, 610, 748, 850, 975, 1080, 1210, 1330, 1455, 1575, 1660)] + [
    (415, 380), (172, 2035), (438, 2070), (1003, 385), (792, 750), (792, 1055), (788, 1185), (790, 1470), (783, 1740), (795, 2070),
    (808, 2345), (1135, 628), (1143, 762), (1140, 1165), (1145, 2055), (1150, 2345), (1505, 322), (1440, 408), (1435, 985), (1475, 2075),
    (1475, 2350), (1715, 530), (1772, 860), (1820, 1430), (1840, 612), (1845, 2055), (1850, 2310), (2205, 325), (2215, 633), (2190, 1900),
    (2190, 2330), (2530, 190), (2530, 645), (2535, 1030), (2695, 560), (2718, 560), (2748, 560), (2775, 135), (2870, 378), (2870, 625),
    (2875, 908), (2880, 1190), (3045, 160), (3205, 380), (3205, 630), (3208, 912), (3208, 1190), (3208, 1503), (3208, 1605), (3545, 640),
    (3545, 912), (3510, 430), (2672, 2202), (2897, 1820), (3092, 1820), (3318, 1828), (2902, 2196), (3110, 2193), (3525, 2030),
]  # fmt: skip
CAPS_UP = {p for p in CAPS if p[0] in (125, 350, 620, 1440, 1435, 1772, 1715, 2695, 2718, 2748, 2775, 3045, 2672, 2897, 3092, 3318, 2902, 3110)}  # fmt: skip
# two blue repair wires laid over the board, photo pixels and height
PATCH = [
    [(1257, 351, 1.0), (1300, 354, 1.4), (1420, 362, 6.2), (1540, 372, 6.2), (1680, 376, 1.4), (1705, 230, 1.4), (1740, 205, 1.4), (2050, 226, 5.6),
     (2394, 222, 1.4), (2412, 300, 1.4), (2416, 720, 1.4), (2440, 772, 1.4), (2500, 783, 1.4), (2940, 778, 1.4), (3030, 800, 1.4), (3056, 860, 1.4),
     (3082, 1080, 1.4), (3084, 1220, 1.4), (3130, 1440, 1.4), (3180, 1475, 1.4), (3215, 1479, 1.0)],
    [(1048, 2712, 1.0), (1046, 2690, 1.4), (1035, 2300, 1.4), (1026, 1800, 1.4), (1034, 1660, 1.4), (1062, 1622, 1.4), (1110, 1616, 1.4), (1800, 1630, 1.4),
     (2335, 1644, 1.4), (2358, 1625, 1.4), (2372, 1572, 1.4), (2412, 1556, 1.4), (2424, 1500, 1.4), (2428, 1350, 1.4), (2450, 1330, 1.4), (2800, 1350, 1.4),
     (2835, 1345, 1.4), (2848, 1312, 1.0)],
]  # fmt: skip
RESISTORS = [(x, 210) for x in (812, 836, 860, 934)] + [(x, 215) for x in (1057, 1080, 1103)] + [(x, y) for x in (1118, 1142, 1165, 1195) for y in (145, 290)] + [
    (x, 225) for x in (1225, 1343)] + [(x, 305) for x in (2505, 2528, 2551, 2575, 2597, 2618, 2642, 2665)] + [
    (x, 180) for x in (3135, 3158, 3180, 3315, 3337, 3360, 3382)] + [(728, 530), (1080, 450), (1745, 295), (3458, 400)]  # fmt: skip
FLAT = [(3575, 553), (3575, 577), (3575, 602), (3575, 627), (3500, 1345), (3500, 1368), (3510, 1898), (3385, 2201)]

# reference numbers printed on the board, as far as the photo shows them: photo pixels of their middle; UP reads upwards
MARKS = """U14 185 440 U13 185 560 U12 185 677 U11 185 798 U10 185 917 U29 445 445 U28 445 562 U27 445 680 U26 445 798 U25 445 918
U42 795 610 U40 790 895 U59 1140 472 U56 1138 898 U55 1138 1037 U70 1490 475 U67 1490 1468 U83 1835 198 U81 1832 478 U79 1832 758
U78 1890 820 U97 2190 203 U95 2190 480 U93 2190 765 U91 2275 942 U113 2517 765 U112 2517 907 U110 2517 1185 U109 2522 1328 U108 2545 1467
U125 2853 212 U123 2853 492 U121 2853 768 U118 2830 1467 U135 3184 492 U133 3184 770 U132 3122 868 U131 3118 997 U66 1468 1607 U65 1468 1750
U64 1468 1915 U62 1470 2178 U60 1470 2460 U50 1143 1750 U47 1143 2180 U16 440 2185 U15 443 2470 RP4 1830 2458 J3 1050 2370 U77 1810 1607
U90 2150 1607 U107 2522 1607 U117 2833 1607 U76 1810 1750 U89 2150 1750 U106 2522 1750 U75 1815 1890 U87 2220 2030 U73 1835 2175 U86 2173 2172
U84 2175 2455 U102 2575 1813 U103 2802 1760 U104 2982 1760 U105 3162 1760 U98 2580 2140 U99 2805 2137 U100 3022 2137 U101 3192 2137
J6 3432 1805 1 3492 1768 2 3529 1768 R42 3507 1876 R43 3382 2178 C98 3595 2036 C70 2254 1903 C63 1916 2046 C62 1916 2326 C69 2254 2324""".split()
MARKS_UP = """U41 742 698 U39 742 980 U38 742 1135 U58 1090 580 U57 1090 700 U54 1090 1125 U44 970 288 U45 1280 285 U71 1443 135 U80 1785 560
U96 2142 290 U94 2142 580 U92 2142 852 U115 2468 168 U114 2468 570 U111 2468 995 U124 2803 292 U122 2803 572 U120 2803 845 U119 2803 990
U136 3135 297 U134 3135 575 U130 3138 1150 U129 3138 1270 U128 3142 1410 U145 3468 492 U143 3472 860 U142 3472 995 U141 3472 1125 U140 3475 1250
U139 3478 1460 U63 1418 1980 U61 1418 2290 U127 3138 1550 U116 2783 1705 U88 2125 1840 U74 1785 1988 U72 1788 2260 U85 2128 2257""".split()
J6 = (3454, 1783, 3568, 1858)  # outline of J6; the photo shows two pads joined by a wire link and no plug


def board():
    b = Board("d80", BW, BH, [(70, 18, 0, 302), (3730, 62, 385, 302), (3730, 2451, 385, 43), (70, 2486, 0, 43)])
    for x, pins, turn, kind, rows in DIPS:
        for y, label in rows:
            b.dip(x, y, pins, label, turn, kind=kind, socket=pins >= 40)
    b.many("bluecap", CAPS)
    b.many("resistor", RESISTORS, 90)
    b.many("resistor", FLAT)
    return b


def empty(b):
    """Middle of every empty place in mm, its turn, pins and pitch across."""
    for x, pins, turn, ys in BARE:
        for y in ys:
            yield *b.mm(x, y), turn, pins, 7.62 if pins < 24 else 15.24


def bare(b):
    """Pads of the empty places, mm."""
    for x, pins, turn, ys in BARE:
        for y in ys:
            a, h = b.mm(x, y)
            wide = 7.62 if pins < 24 else 15.24
            for i in range(pins // 2):
                t = (i - (pins / 2 - 1) / 2) * 2.54
                for s in (-wide / 2, wide / 2):
                    yield (a + t, h + s) if turn else (a + s, h + t)
