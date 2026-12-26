"""The service label under the lid of the Sun Fire V120: its panels, headings and notes as on the photo of it (doge-08). The hand drawings in
the panels are simplified to a few outlines. Stamps and the serial label are left out. Sources: v120.sources.md, "Inside".
"""

import random

from machines.dc5800_labels import Image, ImageDraw, put
from machines.dl380g9_inlabels import P, PB
from machines.v120_inprints import brand

W, D = 366.0, 322.0  # millimetres
K = 3.1
SEEN = 1860 / W / 1.045  # photo pixels a millimetre
INK, BLUE, GREY, DARK, PAPER, LINE = (34, 36, 42), (72, 108, 208), (150, 151, 158), (38, 40, 56), (244, 245, 247), (112, 136, 214)
STEEL = (141, 153, 166)
X0, Y0 = 24, 60  # corner of the label on the photo
# rows of panels: heading, number, left, top, bottom, edges of the panels (photo pixels)
ROWS = [
    (("Memory", "Insertion"), "1a", 160, 62, 172, (195, 390, 625, 862)), (("Memory", "Removal"), "1b", 150, 178, 290, (185, 398, 618, 632)), (("PCI Card", "Insertion"), "3a", 135, 296, 410, (172, 374, 532, 680, 860)),
    (("PCI Card", "Removal"), "3b", 122, 416, 536, (162, 546, 860)), (("CD/DVD", "Insertion"), "4a", 108, 542, 664, (148, 346, 484, 630, 780, 952)), (("CD/DVD", "Removal"), "4b", 94, 670, 796, (138, 362, 656, 952)),
    (("HDD Removal",), "5", 82, 802, 934, (118, 276, 450, 616)), (("PSU Removal",), "6", 66, 940, 1076, (102, 308, 456, 612)), (("SCC Reader/LED", "Board Removal"), "7", 50, 1084, 1226, (92, 264, 430, 606)),
    (("Fan 1 & 2", "Removal"), "8", 32, 1232, 1382, (76, 258, 476)), (("Fan 3", "Removal"), "9", 480, 1222, 1376, (516, 758, 912)), (("System Board", "Removal"), "11", 14, 1390, 1540, (58, 326, 552, 726, 922, 1070, 1270, 1424, 1612, 1784)),
]  # fmt: skip


class Page:
    def __init__(self):
        self.im = Image.new("RGB", (round(W * K), round(D * K)), STEEL)
        self.d = ImageDraw.Draw(self.im)

    def p(self, x, y):
        return ((x - 0) / 1808 * self.im.width, (y - 50) / 1500 * self.im.height)

    def box(self, x0, y0, x1, y1, fill=None, line=None, w=2, r=0):
        self.d.rounded_rectangle((*self.p(x0, y0), *self.p(x1, y1)), r, fill, line, w)

    def line(self, pts, ink=GREY, w=2):
        self.d.line([self.p(*q) for q in pts], fill=ink, width=w)

    def text(self, x, y, t, mm, ink=INK, spec=P, turn=0, anchor="lm"):
        put(self.im, *self.p(x, y), t, mm * K, ink, spec, turn, anchor)

    def dot(self, x, y, t):
        a, b = self.p(x, y)
        r = 2.3 * K
        self.d.ellipse((a - r, b - r, a + r, b + r), fill=DARK)
        put(self.im, a, b, t, 3.2 * K, PAPER, PB)

    def gem(self, x, y, t, mm=2.6):
        a, b = self.p(x, y)
        r = 3.1 * K
        self.d.polygon([(a - r, b), (a, b - r), (a + r, b), (a, b + r)], fill=PAPER, outline=INK)
        put(self.im, a, b, t, mm * K, INK, PB)


def sketch(p, x0, y0, x1, y1, rng):
    """A corner of the machine in outline with one blue arrow or part."""
    w, h = x1 - x0, y1 - y0
    a, b = x0 + w * rng.uniform(0.18, 0.3), y0 + h * rng.uniform(0.42, 0.55)
    q = [(a, b), (a + w * 0.42, y0 + h * 0.2), (x1 - w * 0.08, y0 + h * 0.5), (a + w * 0.3, y1 - h * 0.12)]
    p.line([*q, q[0]], GREY)
    p.line([(q[0][0], q[0][1] + h * 0.1), (q[3][0], min(y1 - 3, q[3][1] + h * 0.09)), (q[2][0], q[2][1] + h * 0.1)], GREY)
    for _ in range(4):
        x, y = rng.uniform(a + w * 0.18, x1 - w * 0.36), rng.uniform(y0 + h * 0.38, y0 + h * 0.62)
        s = w * rng.uniform(0.04, 0.09)
        p.line([(x, y), (x + s, y - s * 0.5), (x + 2 * s, y), (x + s, y + s * 0.5), (x, y)], GREY, 1)
    x, y, s = rng.uniform(x0 + w * 0.2, x1 - w * 0.35), y1 - h * 0.28, h * 0.075
    p.d.polygon([p.p(*q) for q in ((x, y), (x + s, y - s), (x + s, y - s * 0.5), (x + 3 * s, y - s * 0.5), (x + 3 * s, y + s * 0.5), (x + s, y + s * 0.5), (x + s, y + s))], fill=BLUE)


def plan(p):
    """The open machine with its numbers, and the board with its jumpers."""
    c = [(1200, 680), (1390, 556), (1628, 664), (1440, 876)]
    p.line([*c, c[0]], INK, 3)
    p.line([(1200, 680), (1200, 706), (1440, 902), (1628, 690), (1628, 664)], INK, 3)
    p.d.polygon([p.p(*q) for q in ((1390, 556), (1628, 656), (1622, 676), (1384, 572))], fill=BLUE)
    p.d.polygon([p.p(*q) for q in ((1534, 630), (1400, 694), (1448, 726), (1548, 640))], fill=BLUE)
    p.line([(1310, 600), (1470, 690), (1300, 760)], INK)
    p.line([(1296, 640), (1370, 676), (1300, 726)], INK)
    for x, y, t, turn in ((1280, 664, "PSU", 30), (1384, 596, "HDD1", -26), (1440, 626, "HDD0", -26), (1334, 698, "MEMORY", 32), (1400, 718, "CPU", -26), (1306, 742, "NVRAM", -30), (1500, 734, "System Board", -30), (1420, 800, "PCI Card", -36)):
        p.text(x, y, t, 2.6, INK, PB, turn, "mm")
    for x, y, t in ((1526, 520, "9"), (1546, 556, "4"), (1586, 596, "7")):
        p.gem(x, y, t)
    for x, y, t in ((1562, 520, "Fan 3"), (1584, 556, "CD/DVD"), (1604, 588, "SCC Reader"), (1604, 604, "/ LED Board"), (1646, 634, "SCC"), (1334, 548, "Fan 4"), (1190, 764, "Fan 2"), (1190, 782, "Fan 1")):
        p.text(x, y, t, 3.0)
    p.gem(1312, 548, "10", 2.2)
    p.gem(1172, 774, "8")
    p.box(1586, 850, 1710, 888, GREY)
    p.text(1592, 860, "Attach anti-static", 2.6)
    p.text(1592, 876, "wrist strap.", 2.6)
    p.box(972, 924, 1590, 1206, None, LINE)
    p.d.polygon([p.p(*q) for q in ((980, 922), (1180, 922), (1194, 952), (974, 952))], fill=BLUE)
    p.text(990, 930, "System Board Jumper", 2.6, PAPER, PB)
    p.text(990, 944, "Locations and Default Settings", 2.6, PAPER, PB)
    b = [(1020, 974), (1198, 974), (1198, 966), (1332, 966), (1332, 1158), (1248, 1158), (1248, 1168), (1186, 1168), (1186, 1156), (1118, 1156), (1118, 998), (1020, 998)]
    p.line([*b, b[0]], INK, 3)
    for i in range(4):
        p.box(1124 + 9 * i, 1020, 1130 + 9 * i, 1124, None, INK, 1)
    for x, y, s in ((1186, 1030, 38), (1246, 998, 28), (1246, 1048, 28), (1190, 1092, 26), (1226, 1092, 26), (1260, 1108, 30)):
        p.box(x, y, x + s, y + s * 1.05, None, INK, 1)
    for x, y, t in ((1326, 942, "JP17"), (994, 1022, "JP13"), (992, 1068, "JP16"), (1000, 1108, "JP9"), (980, 1132, "Pin 1"), (1000, 1172, "JP14"), (1108, 1194, "JP15")):
        p.text(x, y, t, 3.0)
    for y, n, a, c_, pin in ((918, "JP7", "(Setting for", "650MHz CPU)", "Pin 1"), (990, "JP7", "(Setting for", "550MHz CPU)", "Pin 5"), (1072, "JP8", "(Setting for", "Sun Fire V120)", "Pin 3"), (1144, "JP8", "(Setting for", "Netra 120)", "Pin 1")):
        p.box(1384, y, 1556, y + 68, PAPER, INK, 2)
        p.text(1396, y + 12, n, 3.0)
        p.text(1440, y + 14, a, 2.6)
        p.text(1440, y + 32, c_, 2.6)
        p.text(1446, y + 56, pin, 3.0, INK, PB)
        for i in range(3 if n == "JP7" else 2):
            for j in range(2):
                q = p.p(1404 + 14 * j, y + 28 + 13 * i)
                p.d.ellipse((q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4), fill=INK if (i + j) % 2 else PAPER, outline=INK)


def service():
    p = Page()
    p.box(158, 54, 868, 1100, PAPER, r=10)
    for x0, y0, y1 in ((0, 1100, 1548), (40, 940, 1300), (90, 540, 1000)):
        p.box(x0 + 6, y0, 960, y1, PAPER, r=8)
    p.box(860, 488, 1700, 1500, PAPER, r=10)
    p.box(900, 900, 1786, 1548, PAPER, r=10)
    rng = random.Random("service")
    for head, num, x, y0, y1, xs in ROWS:
        p.d.polygon([p.p(*q) for q in ((x + 6, y0), (xs[0] - 2, y0 - 4), (xs[0] - 10, y1), (x, y1))], fill=BLUE)
        m = (x + xs[0]) / 2
        for i, t in enumerate(head):
            p.text(m + (i - (len(head) - 1) / 2) * 17, (y0 + y1) / 2 - 12, t, 2.9, PAPER, PB, 90, "mm")
        p.gem(m - 6, y1 - 10, num, 2.2)
        p.box(xs[0], y0, xs[-1], y1, None, LINE)
        for i, (a, b) in enumerate(zip(xs, xs[1:], strict=False)):
            p.line([(b, y0), (b, y1)], LINE)
            if num != "1b" or i < 2:
                if num != "11" or i:
                    sketch(p, a + 4, y0 + 4, b - 4, y1 - 2, rng)
                p.dot(a + 18, y0 + 14, str(i + 1))
    p.d.polygon([p.p(*q) for q in ((638, 178), (664, 176), (658, 290), (630, 290))], fill=BLUE)
    p.text(648, 222, "NVRAM Removal", 2.4, PAPER, PB, 90, "mm")
    p.gem(646, 278, "2")
    sketch(p, 668, 182, 860, 288, rng)
    p.box(618, 798, 954, 1218, GREY, LINE)
    p.box(630, 808, 942, 1080, STEEL, r=12)
    t = brand(47 * K, INK)
    q = p.p(780, 1150)
    p.im.paste(t, (round(q[0] - t.width / 2), round(q[1] - t.height / 2)), t)
    names = (("1a", "Memory", "Insertion"), ("1b", "Memory", "Removal"), ("2", "NVRAM", "Removal"), ("3a", "PCI Card", "Insertion"), ("3b", "PCI Card", "Removal"), ("4a", "CD/DVD", "Insertion"), ("4b", "CD/DVD", "Removal"), ("5", "HDD", "Removal"), ("6", "PSU", "Removal"))
    for i, (n, a, b) in enumerate(names):
        y = 513 + 35 * i
        p.gem(990, y + 6, n, 2.2)
        p.text(1012, y, a, 3.0, INK, PB)
        p.text(1012, y + 14, b, 3.0)
    p.gem(998, 842, "7")
    for i, a in enumerate(("System", "Configuration", "Card (SCC)", "Reader/LED Board")):
        p.text(1018, 832 + 16 * i, a, 3.0, INK, PB)
    p.text(1018, 897, "Removal", 3.0)
    for i, (n, a) in enumerate((("8", "Fan 1 & 2"), ("9", "Fan 3"), ("10", "Fan 4"), ("11", "System Board"))):
        y = 514 + 36 * i
        p.gem(1122, y + 6, n, 2.2)
        p.text(1144, y, a, 3.0, INK, PB)
        p.text(1144, y + 14, "Removal", 3.0)
    plan(p)
    p.box(1574, 924, 1748, 1202, GREY, INK)
    p.text(1661, 944, "Tools Needed:", 3.4, INK, PB, 0, "mm")
    p.text(1676, 1050, "#2 Phillips", 3.2, INK, PB, 0, "mm")
    p.text(1661, 1158, "5mm Nut Driver", 3.2, INK, PB, 0, "mm")
    p.text(1661, 1180, "(For System Board Only)", 2.3, INK, P, 0, "mm")
    for y in (1016, 1112):
        p.line([(1616, y + 30), (1650, y)], INK, 5)
        p.line([(1652, y - 2), (1682, y - 30)], PAPER, 16)
    p.box(958, 1218, 1152, 1372, None, LINE)
    p.box(960, 1220, 1150, 1256, GREY)
    p.text(966, 1231, "Note: If Fan 4 fails, replace", 2.4)
    p.text(966, 1246, "the PSU, see 6.", 2.4)
    p.d.polygon([p.p(*q) for q in ((928, 1224), (958, 1222), (956, 1370), (924, 1370))], fill=BLUE)
    p.text(942, 1290, "Fan 4 Removal", 2.9, PAPER, PB, 90, "mm")
    p.gem(940, 1356, "10", 2.2)
    sketch(p, 964, 1262, 1146, 1366, rng)
    p.box(1162, 1216, 1766, 1360, DARK, r=14)
    p.text(1480, 1254, "WARNING!", 8.6, PAPER, PB, 0, "mm")
    p.d.polygon([p.p(*q) for q in ((1318, 1272), (1366, 1272), (1342, 1232))], fill=PAPER)
    p.text(1342, 1256, "!", 6.0, DARK, PB, 0, "mm")
    p.text(1462, 1302, "Use of non-approved parts (such as Memory", 5.0, PAPER, PB, 0, "mm")
    p.text(1462, 1332, "or HDDs) may void the warranty.", 5.0, PAPER, PB, 0, "mm")
    p.text(92, 1408, "First Remove:", 3.4, INK, PB)
    for x, y, t in ((66, 1444, "Memory"), (66, 1482, "PCI Card"), (66, 1520, "HDD(s)"), (198, 1444, "Fan 1 & 2"), (198, 1482, "Fan 3")):
        p.text(x, y, "• " + t, 3.0, INK, PB)
    return p.im
