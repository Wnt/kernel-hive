"""Where the parts sit on the boards of the Apollo DN10000. Millimetres; u from the front of the machine to its rear, v from the edge bar
into the machine. Three boards were each photographed from above while half drawn out: their tables hold pixels of those photos, turned
into millimetres here. What the cage hid (v above 285) is an ESTIMATE. (kind, u, v, wide, high, print)"""

W, H = 330.0, 345.0


def px(items, left, bar, k):
    return [(kind, (x - left) / k, (bar - y) / k, w / k, h / k, t) for kind, x, y, w, h, t in items]


def rows(kind, xs, ys, w, h, t=""):
    return [(kind, x, y, w, h, t) for x in xs for y in ys]


def upto(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# --- processor: photo of the board with the two BIT floating point chips ---------------------------------------------------------------
CPU = [
    ("pga", 1455, 295, 122, 122, "gold"), ("pga", 1447, 517, 122, 120, "gold"), ("pga", 1704, 530, 120, 120, "gold"), ("pga", 1697, 163, 118, 118, "gold"),
    ("pga", 1265, 160, 95, 95, "grey"), ("pga", 1395, 158, 106, 106, ""), ("pga", 1540, 158, 106, 106, ""), ("sink", 1285, 602, 118, 118, "black"), ("sink", 1284, 743, 118, 118, "black"),
    ("fp", 1136, 605, 100, 98, "dark"), ("fp", 1142, 742, 104, 98, "rose"), ("bar", 1472, 415, 785, 12, ""), ("can", 1172, 822, 20, 32, ""), ("socket8", 1833, 812, 44, 30, ""),
]  # fmt: skip
CPU += rows("chip", (1103, 1187), upto(233, 390, 7), 64, 18) + rows("chip", (1103, 1187), (165, 188), 60, 18)
CPU += rows("chip", (1265, 1345), upto(240, 383, 6), 44, 17) + rows("chip", (1567, 1665), upto(240, 385, 6), 62, 18)
CPU += rows("chip", (1745,), upto(240, 385, 6), 38, 17) + rows("chip", (1822,), upto(158, 385, 10), 64, 17)
CPU += rows("chip", (1105, 1187, 1265), upto(446, 502, 3), 58, 17) + rows(
    "chip", (1410, 1500), upto(620, 830, 10), 58, 17
)
CPU += rows("chip", (1573,), upto(446, 830, 17), 46, 17) + rows("chip", (1660, 1742), upto(620, 830, 10), 52, 17)
CPU += rows("chip", (1822,), upto(446, 745, 12), 50, 17) + rows("chip", (1628, 1700, 1762), (443,), 44, 17)
CPU += rows("chip", (1412, 1470, 1525), (384,), 44, 17)
CPU += (
    rows("pack", (1265, 1345), (312,), 60, 6, "o")
    + rows("pack", (1398, 1480, 1540), (222,), 66, 6, "o")
    + rows("pack", (1400, 1470), (436,), 72, 6, "o")
)
CPU += (
    rows("pack", (1500,), (633, 748), 50, 6, "o")
    + rows("pack", (1822,), (516, 575, 664, 720), 56, 6, "o")
    + rows("pack", (1285,), (676, 822), 100, 6, "o")
)
CPU += (
    rows("pack", (1325, 1335, 1465, 1478), (180,), 7, 84, "o")
    + rows("pack", (1628, 1636), (530,), 6, 90, "o")
    + rows("pack", (1530,), (290,), 7, 90, "o")
)
CPU += rows("cap", (1148, 1226, 1305, 1531, 1615, 1700, 1780), upto(240, 385, 6), 7, 12) + rows(
    "cap", (1370, 1455, 1540, 1615, 1700, 1780), upto(620, 830, 10), 7, 12
)
CPU_WIRES = [
    [
        (1255, 490),
        (1310, 494),
        (1362, 500),
        (1358, 560),
        (1360, 598),
        (1480, 604),
        (1608, 606),
        (1614, 700),
        (1612, 800),
        (1700, 808),
        (1770, 806),
        (1786, 828),
    ],
    [(1430, 604), (1455, 590), (1466, 574)],
]

# --- graphics: photo of the board with the long rows of memory chips ---------------------------------------------------------------------
GFX = [("pga", x, 254, 82, 80, "grey") for x in (213, 325, 437, 550, 667)] + [("pga", 427, 155, 82, 80, "grey")]
GFX += [
    ("pga", 820, 187, 96, 94, ""),
    ("pga", 257, 613, 95, 95, ""),
    ("pga", 413, 616, 95, 93, ""),
    ("pga", 586, 617, 95, 93, ""),
]
GFX += [
    ("pga", 812, 404, 110, 110, "gold"),
    ("pga", 811, 557, 109, 109, "gold"),
    ("sink", 736, 667, 84, 84, "metal"),
    ("dip40", 725, 740, 108, 30, ""),
    ("bar", 514, 473, 718, 12, ""),
]
GFX += rows("ram", (190, 238, 294, 342, 410, 461, 497), (322, 358, 404, 445, 495, 533, 553), 21, 32)
GFX += rows("chip", (540, 580, 625, 655), (322, 358, 404, 445, 495, 540), 16, 24)
GFX += rows("chip", (185, 210, 245, 285, 340, 380, 405, 440, 512, 532, 552), (690, 758), 17, 27) + rows(
    "chip", (185, 218, 340, 512), (725,), 17, 24
)
GFX += (
    rows("chip", (180,), (585, 630), 18, 26)
    + rows("chip", (340, 512), (590, 634), 17, 27)
    + rows("chip", (780, 820, 858), (262, 305), 24, 22)
    + rows("chip", (738,), (210, 240), 20, 26)
)
GFX += (
    rows("chip", (738,), (270, 306), 36, 16)
    + rows("chip", (570, 600), (140, 178), 24, 22)
    + rows("chip", (520, 685, 715, 745), (150, 178), 18, 24)
    + rows("chip", (240, 275), (185,), 17, 24)
)
GFX += rows("chip", (727,), upto(345, 445, 5), 17, 22) + rows("chip", (730,), (495, 530, 565, 595), 20, 24)
GFX += rows("tant", (693,), upto(345, 450, 6), 13, 16) + [
    ("tant", x, y, 14, 14, "")
    for x, y in (
        (313, 595),
        (313, 640),
        (485, 600),
        (485, 660),
        (690, 565),
        (690, 595),
        (287, 725),
        (155, 690),
        (338, 145),
        (358, 185),
        (197, 190),
    )
]
GFX += (
    rows("pack", (160,), (275, 330, 385, 430, 500, 535), 7, 46, "o")
    + rows("pack", (724,), (722, 764), 100, 6, "o")
    + rows("pack", (822,), (338,), 60, 6, "o")
)
GFX += rows("axial", upto(806, 866, 6), upto(638, 768, 8), 7, 12) + rows("axial", upto(585, 655, 7), (735, 755), 7, 12)
GFX += [
    ("redplug", 647, 792, 138, 18, ""),
    ("greyplug", 374, 787, 128, 16, ""),
    ("can", 494, 617, 16, 24, ""),
    ("can", 611, 212, 14, 22, ""),
    ("dark", 656, 685, 22, 36, ""),
]
GFX_WIRES = [
    [(512, 140), (505, 190), (507, 270), (520, 298), (600, 294), (662, 296), (680, 316), (682, 390), (680, 458)],
    [(392, 660), (460, 668), (560, 670), (640, 666), (640, 590), (690, 578), (720, 560)],
]

# --- memory carrier: one of its four places is filled in the photo, the others are named 1, 2 and 3 --------------------------------------
MEM = [("pga", 378, 1140, 118, 112, "gold"), ("pga", 603, 1138, 118, 112, "gold"), ("pga", 205, 1130, 85, 85, "grey")]
MEM += (
    rows("chip", (490,), (1150, 1178, 1202), 62, 18)
    + rows("chip", (278, 398, 606), (1234, 1258), 56, 17)
    + rows("chip", (205,), (1228, 1258), 66, 17)
)
MEM += (
    rows("chip", (706, 776), upto(1120, 1250, 6), 54, 17)
    + rows("pack", upto(150, 440, 5), (1277,), 60, 6, "o")
    + rows("pack", upto(545, 835, 5), (1275,), 60, 6, "o")
)
MEM += (
    rows("axial", (133, 352, 462, 508, 561, 662, 854), (1240,), 11, 26)
    + rows("grid", (295, 682), (1303,), 366, 22)
    + rows("bar", (295, 682), (1326,), 372, 14)
)
# daughter board: its own lower left corner at (490, 1752), 393 x 402 pixels
DAUGHTER = [
    ("pga", 582, 1428, 122, 118, "gold"),
    ("pga", 783, 1428, 122, 118, "gold"),
    ("chip", 686, 1405, 20, 56, ""),
    ("pack", 668, 1405, 8, 56, "o"),
    ("label", 652, 1428, 12, 90, ""),
    ("label", 709, 1428, 16, 128, ""),
]
DAUGHTER += rows("ram", (520, 566, 618, 660, 710, 755, 806, 850), upto(1543, 1742, 10), 39, 18) + rows(
    "chip", (520, 566, 618, 660, 710, 808), (1510,), 28, 24
)
DAUGHTER += rows("axial", (744, 756, 768, 780, 846, 858, 870), (1510,), 7, 20) + [("bar", 686, 1346, 393, 28, "")]
DW, DH = 393 / 2.38, 402 / 2.38
BOARDS = {
    "cpu": px(CPU, 1055, 848, 2.485), "gfx": px(GFX, 142, 795, 2.258), "mem": px(MEM, 97, 1762, 2.38), "daughter": px(DAUGHTER, 490, 1752, 2.38),
}  # fmt: skip
# The board above the processors, "Processor - I/O board" in the maker's list: no photo shows its face, an ESTIMATE in the same style
IO = [
    ("pga", 60, 70, 45, 45, "gold"),
    ("pga", 60, 135, 45, 45, "gold"),
    ("plcc", 130, 60, 34, 34, ""),
    ("plcc", 130, 110, 34, 34, ""),
    ("bar", 165, 172, 312, 5, ""),
    ("osc", 190, 40, 20, 12, ""),
]
IO += rows("chip", (230, 262, 294), upto(30, 155, 8), 24, 7) + rows(
    "chip", (40, 72, 104, 136, 168, 200, 232, 264, 296), upto(192, 300, 7), 24, 7
)
IO += (
    rows("chip", (180,), upto(70, 155, 5), 24, 7)
    + rows("pack", (60, 180, 262), (182, 310), 50, 2.6, "o")
    + rows("cap", (216, 248, 280, 312), upto(30, 155, 8), 3, 5)
)
BOARDS["io"] = IO
WIRES = {
    n: [[((x - a) / k, (b - y) / k) for x, y in w] for w in src]
    for n, src, a, b, k in (("cpu", CPU_WIRES, 1055, 848, 2.485), ("gfx", GFX_WIRES, 142, 795, 2.258))
}
# VME cards, 6U: faces unseen, ESTIMATE
VW, VH = 233.0, 160.0
VME = rows("chip", upto(24, 210, 7), upto(18, 128, 7), 20, 7) + [
    ("plcc", 60, 146, 26, 20, ""),
    ("plcc", 120, 146, 26, 20, ""),
    ("osc", 180, 146, 20, 12, ""),
]
AW, AH = 330.0, 107.0
AT = rows("chip", upto(24, 310, 11), upto(20, 90, 6), 20, 7) + [("osc", 40, 100, 20, 9, "")]
