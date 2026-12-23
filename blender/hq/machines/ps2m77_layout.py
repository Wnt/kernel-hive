"""Where every part sits on the circuit boards inside the IBM PS/2 Model 77. No Blender, no Pillow: the
artwork and the model both read this table, so a chip always stands on its own printed pads.

Three boards, each in its own frame in millimetres: `a` to the right and `h` upwards from the lower left
corner of the picture it was read from, components towards the viewer.
  main    planar FRU 39G6086 (486DX2), from a flat scan: rear edge up, front edge down
  riser   FRU 87F4836, from a photo square to it: rear to the left
  xga     XGA-2 display adapter FRU 87F4774, squared up from a video frame: bracket to the left
Sources and what is estimated: ps2m77.sources.md, "Inside".
"""

# main board: scan pixels (frame 2211 wide) to mm; the scan is not evenly stretched
PX, PY, X0, Y0, X1, Y1 = 0.12966, 0.1367, 20, 65, 2200, 1605


class Board:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.chips, self.bits, self.text, self.holes = [], [], [], []

    def chip(self, ref, a, h, w, d, n=(0, 0), top="", lead=1.1, high=1.9, kind="chip", turn=-90, pitch=1.27):
        """Body w x d mm with n = (pins on each upright side, pins on each level side); `top` is its print, lines
        divided by "/", reading in the direction `turn`."""
        self.chips.append(dict(ref=ref, a=a, h=h, w=w, d=d, n=n, top=top, lead=lead, high=high, kind=kind, turn=turn, pitch=pitch))  # fmt: skip

    def bit(self, kind, a, h, turn=0, **kw):
        self.bits.append((kind, a, h, turn, kw))


def mm(x, y):
    return PX * (x - X0), PY * (Y1 - y)


SO = {
    8: (30, 37),
    14: (30, 65),
    16: (30, 74),
    116: (46, 76),
    120: (46, 94),
    128: (60, 132),
}  # pins (+100: wide): body, px
SMALL = [  # reference, x, y, pins, print
    ("U1", 130, 234, 14, ""), ("U2", 226, 215, 14, ""), ("U3", 352, 215, 14, ""), ("U5", 772, 194, 8, ""), ("U6", 772, 240, 8, ""),
    ("U7", 872, 240, 8, ""), ("U8", 980, 258, 16, ""), ("U9", 1057, 222, 14, ""), ("U10", 1135, 222, 14, ""), ("U13", 1627, 215, 14, ""),
    ("U14", 220, 339, 128, "SONY JAPAN/CXK5864BM-10LL"), ("U16", 555, 339, 120, "LS245"), ("U17", 666, 298, 14, ""), ("U18", 745, 322, 16, "F138"),
    ("U19", 1090, 340, 128, "SONY JAPAN/CXK58257AM-12L"), ("U21", 668, 377, 16, "74F139"), ("U22", 752, 408, 14, ""), ("U28", 555, 457, 116, "DALLAS/DS1210S"),
    ("U29", 666, 455, 14, ""), ("U30", 752, 493, 14, ""), ("U37", 462, 550, 16, "F138"), ("U38", 549, 548, 14, "74F04D"), ("U39", 655, 550, 120, "TL 74F760D"),
    ("U40", 1613, 543, 8, "LM386"), ("U41", 1838, 535, 16, "MC3448AD"), ("U82", 970, 1365, 14, ""), ("U66", 1322, 1097, 14, ""), ("U68", 1411, 1095, 14, ""),
    ("U69", 1497, 1095, 14, ""), ("U70", 1585, 1095, 14, ""), ("U72", 1672, 1095, 14, ""), ("U74", 1760, 1095, 14, ""), ("U75", 1849, 1095, 14, ""),
    ("U67", 1322, 1178, 16, ""), ("U71", 1642, 1197, 14, ""), ("U73", 1738, 1200, 120, "TL 74F760D"), ("U80", 432, 1462, 14, ""), ("U81", 848, 1460, 16, ""),
    ("U83", 1750, 1445, 14, ""), ("U85", 1870, 1548, 14, ""), ("U86", 1965, 1548, 14, ""),
]  # fmt: skip
FINE = [  # shrunk outline, 20 leads
    ("U4", 675, 222, "F245"), ("U11", 1310, 237, ""), ("U25", 82, 455, ""), ("U26", 178, 455, ""), ("U27", 275, 455, "F245"), ("U34", 178, 547, ""),
    ("U35", 276, 547, ""), ("U36", 372, 547, ""), ("U52", 395, 985, ""), ("U56", 395, 1048, ""), ("U44", 973, 758, ""), ("U45", 1090, 758, "F245"),
    ("U47", 1194, 758, "F245"), ("U43", 973, 830, ""), ("U46", 1090, 830, "F543"), ("U50", 1090, 903, ""), ("U51", 1194, 895, ""), ("U53", 973, 968, ""),
    ("U54", 1090, 972, ""), ("U55", 1194, 968, ""), ("U57", 973, 1040, ""), ("U58", 1090, 1046, ""), ("U59", 1194, 1040, ""), ("U61", 967, 1124, ""),
    ("U63", 1090, 1120, ""), ("U62", 963, 1191, ""), ("U64", 1090, 1192, ""), ("U77", 972, 1262, ""),
]  # fmt: skip
FLAT = [  # quad flat packs: x, y, leads a side, lead pitch, print
    ("U24", 1979, 464, (20, 30), 0.65, "84F8324/CF62068APJ", (102, 142)), ("U31", 1091, 554, (36, 36), 0.65, "33F6715/IBM 53 98", (212, 198)),
    ("U32", 1414, 554, (36, 36), 0.65, "15F6903/IBM 53 98", (212, 198)), ("U42", 407, 784, (52, 52), 0.5, "10G4672/IBM 53 52", (209, 199)),
    ("U60", 407, 1257, (52, 52), 0.5, "64F8781/IBM/JAPAN", (209, 199)), ("U78", 1182, 1421, (40, 40), 0.65, "89F5724/IBM 98/JAPAN", (215, 198)),
    ("U79", 1529, 1422, (40, 40), 0.65, "89F5415/IBM 98/JAPAN", (205, 200)),
]  # fmt: skip
OSC = [(1350, 362, "25MHZ"), (1475, 362, "32MHZ"), (507, 1025, "22.11MHZ"), (1540, 1205, "66MHZ"), (1862, 1205, "24MHZ"), (1757, 1330, "40MHZ"), (290, 1527, "14.3MHZ")]  # fmt: skip
SIMMS = {"J9": 66, "J10": 206, "J11": 602, "J12": 740}  # x of the memory sockets
SIMM_Y = (612, 1480)
MCA = (857, 373, 1403)  # brown socket of the riser: x, both ends
CPU = (1835, 774)
BIOS = (1207, 1162)
POWER = {"P1": (2128, 812), "P2": (2117, 636), "J19": (2134, 482)}
SCSI, FLOPPY = (1802, 307), (1901, 1000)
SCREWS = [(85, 345), (855, 345), (2137, 325), (85, 1572), (915, 1572), (2137, 1566)]


def planar():
    b = Board("main", PX * (X1 - X0), PY * (Y1 - Y0))
    for ref, x, y, n, top in SMALL:
        w, d = SO[n]
        n %= 100
        b.chip(ref, *mm(x, y), w * PX, d * PY, (n // 2, 0), top, high=2.4 if w > 40 else 1.6)
    for ref, x, y, top in FINE:
        b.chip(ref, *mm(x, y), 5.3, 7.2, (10, 0), top, 1.2, 1.9, pitch=0.65)
    for ref, x, y, n, p, top, (w, d) in FLAT:
        b.chip(ref, *mm(x, y), w * PX, d * PY, n, top, 1.7, 3.5, pitch=p)
    b.chip("U12", *mm(1467, 176), 24.0, 23.4, (17, 17), "N80C188-16/INTEL", 0.7, 4.1)
    b.chip("U76", *mm(2047, 1163), 24.0, 24.0, (17, 17), "N82077/NEC", 0.7, 4.1)
    b.chip("U15", *mm(427, 352), 11.4, 11.4, (7, 7), "DALLAS/DS1285Q", 0.7, 4.1, turn=0)
    b.chip("U33", *mm(1615, 440), 9.0, 9.0, (5, 5), "", 0.7, 4.1)
    b.chip("U20", *mm(1225, 345), 11.4, 13.9, (9, 7), "39G2066/IBM", 0.7, 3.3, "label")
    b.chip("U23", *mm(1728, 465), 10.2, 25.4, (14, 0), "HM514280LJP8", 0.6, 3.4)
    b.chip("U84", *mm(1942, 1408), 29.2, 29.2, (0, 0), "", 0.0, 3.6, "metal")
    for i, (x, y, f) in enumerate(OSC):
        b.chip(f"OS{(1, 2, 3, 5, 6, 7, 8)[i]}", *mm(x, y), 7.0, 13.0, (2, 0), "", 0.8, 4.0, "osc", pitch=7.6)
        b.text.append((*mm(x + 34, y - 74), f, 1.5, 0))
    for ref, x, y, kind in (("RN1", 973, 358, "tan"), ("RN2", 368, 460, "tan"), ("RN3", 455, 460, "tan"), ("RN5", 290, 1017, "chip"), ("RN12", 1745, 1540, "chip")):  # fmt: skip
        b.chip(ref, *mm(x, y), 5.6, 11.2, (8, 0), "", 1.0, 2.2, kind)
    for x, y in (
        (200, 170),
        (250, 183),
        (300, 172),
        (420, 190),
        (1700, 210),
        (1716, 210),
        (1700, 235),
        (1716, 235),
        (1700, 258),
        (1716, 258),
    ):
        b.bit("smd", *mm(x, y), 90, w=2.0, d=1.25, c="smdtan")
    for x, y in ((420, 175), (610, 180), (975, 200), (1810, 375), (1810, 400), (1810, 430), (1845, 365), (1870, 372), (1845, 405), (1870, 415), (1845, 445), (1870, 480),
                 (1335, 1255), (1302, 1255), (960, 1325), (2040, 710), (2040, 725)):  # fmt: skip
        b.bit("smd", *mm(x, y), 90, w=3.0, d=1.5, c="smdblack")
    for i in range(18):  # resistors round the two bus chips
        b.bit(
            "smd", *mm(1000, 1420 + 11 * i) if i < 6 else mm(1012 + 22 * (i - 6), 1562), 0, w=1.8, d=0.9, c="smdblack"
        )
        b.bit("smd", *mm(1350, 1300 + 13 * i), 0, w=1.8, d=0.9, c="smdblack")
        b.bit("smd", *mm(1060 + 15 * i, 1255 + 8 * (i % 2)), 90, w=1.6, d=0.8, c="smdblack")
    b.bit("smd", *mm(1345, 1238), 0, w=3.2, d=1.8, c="smdblue")
    b.bit("smd", *mm(2118, 1282), 0, w=3.2, d=1.8, c="smdblue")
    b.bit("disc", *mm(65, 195), 0, r=4.7)
    b.bit("disc", *mm(2100, 232), 0, r=3.0)
    b.bit("diode", *mm(2042, 222), 90)
    b.bit("diode", *mm(2040, 712), 90)
    b.bit("sip", *mm(1861, 196), 0)
    b.bit("sip", *mm(1861, 229), 0)
    b.bit("crystal", *mm(333, 315), 90)
    b.bit("plug", *mm(122, 822))
    b.bit("jumper", *mm(650, 1530), 90)
    b.holes = [(*mm(x, y), 2.0) for x, y in SCREWS] + [(*mm(2165, 208), 1.6), (*mm(162, 1520), 1.5), (*mm(122, 912), 1.2), (*mm(122, 1040), 1.2), (*mm(2117, 1424), 1.2)]  # fmt: skip
    b.text += [(*mm(x, y), s, m, t) for x, y, s, m, t in (
        (120, 1310, "© IBM CORP", 3.0, 90), (148, 1310, "1992", 3.0, 90), (50, 600, "J9", 2.8, 0), (190, 600, "J10", 2.8, 0), (560, 1392, "J11", 2.6, 0), (770, 1470, "J12", 2.6, 0),
        (2120, 195, "J6", 2.6, 0), (2070, 604, "J18", 2.2, 0), (2042, 860, "J17", 2.2, 0), (2130, 1046, "J16", 2.2, 0), (1820, 598, "U49", 2.4, 0),
        (1266, 735, "U48", 2.2, 0), (500, 1535, "J20", 2.0, 90), (536, 1530, "JMP2", 1.8, 90), (700, 1530, "JMP1", 2.0, 90), (610, 1510, "1", 1.8, 0), (610, 1550, "0", 1.8, 0),
        (46, 1540, "(0,0)", 1.4, 0), (340, 140, "J3", 2.2, 90), (800, 140, "J4", 2.2, 90), (1075, 140, "J5", 2.2, 90), (2118, 1392, "F2", 2.0, 0), (208, 1547, "F4", 2.0, 0))]  # fmt: skip
    return b


# --- riser: millimetres from its own photo, 7.9 pixels a millimetre ---------------------------------------


def rmm(x, y):
    return (x - 165) / 7.9, (905 - y) / 7.9


RISER_SLOTS = [
    (785, 852, 300, 1350),
    (625, 690, 340, 1350),
    (463, 530, 418, 1350),
    (303, 370, 418, 1350),
    (140, 205, 418, 1350),
]  # slots 1 to 5: y, y, x, x
FINGERS = [(365, 466), (474, 914), (922, 1330)]


def riser():
    b = Board("riser", *rmm(1465, 135))
    for i, x in enumerate((825, 997, 1168)):
        b.chip(f"RN{i + 1}", *rmm(x, 420), 11.2, 5.6, (0, 8), "", 1.0, 2.2, "tan", 0)
    b.chip("RN4", *rmm(825, 573), 11.2, 5.6, (0, 8), "", 1.0, 2.2, "tan", 0)
    for x, y in ((400, 275), (1315, 262), (343, 548), (402, 873), (680, 877), (1008, 872), (1377, 872)):
        b.bit("elco", *rmm(x, y), 0, c="fdblack")
    b.holes = [(*rmm(x, y), 1.9) for x, y in ((208, 270), (1422, 275), (205, 727), (1420, 730))]
    b.text = [(*rmm(x, y), s, m, t) for x, y, s, m, t in ((343, 222, "SLOT 5", 2.4, 0), (590, 290, "SLOT 4", 2.4, 0), (565, 437, "SLOT 3", 2.4, 0), (585, 712, "SLOT 2", 2.4, 0), (730, 742, "SLOT 1", 2.4, 0),
              (355, 172, "© IBM CORP 1992", 1.5, 0), (214, 575, "IBM FRU #", 2.0, 90), (236, 575, "87F4836", 2.0, 90), (398, 180, "J5", 1.8, 90), (398, 340, "J4", 1.8, 90), (398, 492, "J3", 1.8, 90),
              (318, 645, "J2", 1.8, 90), (284, 810, "J1", 1.8, 90), (320, 326, "BT1", 1.8, 0))]  # fmt: skip
    return b


# --- display adapter: a from the bracket to the front, h from its outer edge towards the riser ------------

XGA = (200.0, 78.0)  # size without the contacts
XGA_EDGE = (29.0, 162.0, 86.0)  # contacts: from, to, their end
ZIPS = [33.0 + 6.0 * i for i in range(8)]


def xga():
    b = Board("xga", *XGA)
    for a in (53, 71.5, 89.5, 106, 122.5, 140):
        b.chip("", a, 66, 12.8, 7.5, (0, 10), "", 1.3, 2.4, turn=180)
    b.chip("U5", 52, 36, 28, 28, (40, 40), "", 1.7, 3.6, pitch=0.65)
    b.chip("U11", 131, 34, 32, 31, (52, 52), "02G1397 JAPAN/IBM 14", 2.2, 3.6, turn=180, pitch=0.5)
    b.chip("U2", 23, 15.5, 18.2, 8.6, (0, 14), "SONY", 1.4, 2.4, turn=180)
    b.chip("U4", 87.5, 11.6, 12.4, 7.5, (0, 10), "", 1.3, 2.4, turn=180)
    for a, h in ((88.5, 48.5), (101, 48), (101, 38), (101, 28.5), (101, 11.5)):
        b.chip("", a, h, 8.7, 3.9, (0, 7), "", 1.1, 1.6, turn=180)
    for a, h, t in ((8, 65, -28), (16.5, 67, -50), (32, 69, -58), (66, 15, -62), (107, 12.5, -45), (144, 11, -22)):
        b.bit("elcolay", a, h, t)
    b.bit("elco", 194, 19)
    b.bit("can", 84, 25)
    for a in (62, 80, 114, 130.5):
        for h in (67.5, 60.5):
            b.bit("smd", a, h, 90, w=3.2, d=1.7, c="smdtan")
    for a in (4, 8, 13):
        b.bit("smd", a, 75, 90, w=2.4, d=1.6, c="smdtan")
    for a, h in ((74, 5), (152, 17), (154, 40), (36, 25), (24, 69.5), (70, 48)):
        b.bit("smd", a, h, 90, w=2.0, d=1.2, c="smdblack")
    b.bit("disc", 195, 9, 0, r=3.4)
    b.text = [(132, 2.2, "FRU NO. 87F4774", 2.4, 180), (118, 6.5, "Y2", 1.6, 180), (61, 5.5, "J1", 1.6, 180)]
    b.holes = [(3.2, 43, 1.6), (3.2, 18, 1.6)]
    return b
