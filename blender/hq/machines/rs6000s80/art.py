"""Printed matter of the RS/6000 S80: faces and backs of its drawers, the operator panel and the power strip after IBM's line drawings. All drawn
here. The drawings give the places in their own pixels; rs6000s80_layout turns those into millimetres."""

import art
from art import Image, ImageDraw

from machines.rs6000s80 import layout as lay
from machines.deepblue.art import outlines
from machines.ibmz14.pic import look, Pic

SIZE = (3072, 2560)
CASE = ((38, 39, 42), 0.55, 0.0)  # black plastic of the drawers
CASE2 = ((31, 32, 34), 0.55, 0.0)
LINE = ((18, 18, 20), 0.6, 0.0)
ZINC = ((150, 153, 154), 0.38, 0.4)
ZINC2 = ((124, 127, 129), 0.42, 0.4)
FLAT = {
    "case": CASE, "case2": CASE2, "rack": ((30, 31, 33), 0.6, 0.0), "void": "void", "dark": "dark", "zinc": ZINC, "zinc2": ZINC2, "chassis": ((100, 102, 104), 0.65, 0.1), "bright": ((206, 207, 206), 0.26, 0.55), "white": ((232, 232, 228), 0.45, 0.0),
    "ibm": ((112, 124, 196), 0.45, 0.0), "cord": ((28, 28, 30), 0.45, 0.0), "cord2": ((92, 94, 98), 0.5, 0.0), "rio": ((34, 34, 38), 0.4, 0.0), "blue": ((46, 70, 150), 0.45, 0.0), "grey": ((112, 113, 115), 0.5, 0.0),
    "rubber": ((24, 24, 25), 0.75, 0.0), "lcd": ((58, 66, 52), 0.25, 0.0), "gold": ((178, 152, 88), 0.4, 0.4), "tray": ((44, 45, 48), 0.5, 0.0), "cream": ((206, 200, 182), 0.45, 0.0), "disk": ((172, 174, 173), 0.36, 0.4),
}  # fmt: skip


class Px:
    """Draws on a Pic in the pixels of the service drawing."""

    def __init__(self, pic, fx, fz):
        self.p, self.fx, self.fz = pic, fx, fz

    def box(self, x0, y0, x1, y1, c, r=0.0, line=None, wide=0.6):
        self.p.box(self.fx(x0), self.fz(y1), self.fx(x1), self.fz(y0), c, r, line, wide)

    def disc(self, x, y, r, c, line=None, wide=0.6):
        self.p.disc(self.fx(x), self.fz(y), r, c, line, wide)

    def text(self, s, x, y, size, c="white"):
        self.p.text(s, self.fx(x), self.fz(y), size, c)

    def line(self, pts, c, wide):
        self.p.line([(self.fx(x), self.fz(y)) for x, y in pts], c, wide)

    def checks(self, x0, y0, x1, y1, cols, rows, c="void", odd=0):
        """Square holes on every other place, as all grilles of the drawer have them."""
        px, py = (x1 - x0) / (cols - 0.18), (y1 - y0) / (rows - 0.18)
        for i in range(cols):
            for j in range(rows):
                if (i + j) % 2 == odd:
                    x, y = x0 + i * px, y0 + j * py
                    self.box(x, y, x + px * 0.82, y + py * 0.82, c, 0.3)

    def screw(self, x, y, r=5.2):
        self.disc(x, y, r + 0.9, LINE)
        self.disc(x, y, r, ZINC)
        self.box(x - 2, y - r * 1.5, x + 2, y + r * 1.5, "dark")


def grille(w=378, h=139, k=2.4):
    """Face of a blower."""
    p = Pic(w * lay.FPX[0], h * lay.FPX[1], k, CASE)
    d = Px(p, lambda x: x * lay.FPX[0], lambda y: (h - y) * lay.FPX[1])
    d.checks(70, 15, 312, 124, 22, 10, odd=1)
    return p


def face():
    """Lower eight units of a drawer from the front, without the parts that stand on it."""
    p = Pic(lay.PANEL_W, 8 * lay.U, 2.2, CASE)
    d = Px(p, lay.fx, lay.fz)
    for x0, x1 in ((150, 172), (968, 990)):
        for y in (423, 911):
            d.box(x0, y - 7, x1, y + 7, "void", 3)
        for y in (888, 938):
            d.disc((x0 + x1) / 2, y, 3.2, "void")
    d.box(186, 370, 957, 516, CASE2, 1)
    d.box(188, 528, 957, 958, CASE2, 1)
    return p


def media(primary):
    """The cover of the media bay: indicator panel, diskette and CD-ROM drives, and the bay for a tape drive."""
    w, h = 295, 421
    p = Pic(w * lay.FPX[0], h * lay.FPX[1], 3.2, CASE)
    d = Px(p, lambda x: (x - 194) * lay.FPX[0], lambda y: (953 - y) * lay.FPX[1])
    for x in (211, 441):
        d.checks(x, 591, x + 32, 740, 3, 14)
    d.disc(264, 636, 9.0, LINE)
    d.disc(264, 636, 8.0, CASE2, "grey", 0.4)
    d.box(323, 635, 435, 669, LINE, 1)
    d.box(327, 639, 431, 665, FLAT["lcd"], 0.6)
    if primary:
        d.box(250, 691, 433, 742, LINE, 1)
        d.box(209, 746, 474, 827, LINE, 1)
        d.box(211, 748, 472, 825, CASE2, 1)
        d.box(228, 757, 448, 784, CASE, 0.8, LINE, 0.5)
        d.disc(238, 811, 1.9, "void", "grey", 0.4)
        d.box(266, 808, 290, 815, "dark", 0.5)
        d.line([(272, 803), (287, 803), (287, 798), (272, 803)], "grey", 0.35)
        d.text("disc", 434, 799, 4.4, "grey")
        d.box(419, 806, 448, 811, "dark", 0.4, "grey", 0.3)
    else:
        d.box(250, 691, 433, 742, CASE2, 1, LINE, 0.8)
        d.box(211, 748, 472, 825, CASE2, 1, LINE, 0.8)
    d.box(211, 832, 472, 909, CASE2, 1, LINE, 0.8)
    if primary:  # the tape drive in its half-high bay
        d.box(228, 850, 392, 874, "void", 1.2)
        d.box(231, 853, 389, 871, CASE, 1)
        d.box(418, 850, 452, 862, CASE, 1, LINE, 0.4)
    return p


def disks():
    """The twelve hot-swap disks of banks C and D. Their latches carry an arrow; the numbers in the drawing are its own notes."""
    p = Pic(450 * lay.FPX[0], 372 * lay.FPX[1], 2.6, "void")
    d = Px(p, lambda x: (x - 505) * lay.FPX[0], lambda y: (952 - y) * lay.FPX[1])
    for x in (507, 732):
        for i in range(6):
            y = 580 + i * 61.4
            d.box(x, y, x + 221, y + 58, LINE)
            d.box(x + 8, y + 27, x + 214, y + 57, CASE)
            d.box(x + 14, y + 36, x + 150, y + 52, CASE2, 1)
            d.box(x + 46, y + 4, x + 219, y + 30, ((58, 59, 62), 0.45, 0.0), 2)
            d.line([(x + 62, y + 18), (x + 84, y + 18)], "pale", 1.0)
            d.line([(x + 68, y + 12), (x + 60, y + 18), (x + 68, y + 24)], "pale", 1.0)
            d.box(x + 170, y + 31, x + 195, y + 48, CASE2, 0.6, "grey", 0.4)
            d.disc(x + 183, y + 39.5, 1.7, "dark", "grey", 0.3)
    return p


def inlet(d, x0, y0, x1, y1):
    """Socket for a mains lead, seen from the rear."""
    d.box(x0, y0, x1, y1, CASE2, 1.2, LINE, 0.5)
    d.box(x0 + 7, y0 + 8, x1 - 7, y1 - 8, "void", 1.6)
    m = (x0 + x1) / 2
    for x, y in ((m, y0 + 14), (m - 12, y0 + 22), (m + 12, y0 + 22)):
        d.box(x - 1.6, y - 4, x + 1.6, y + 6, "bright")


def dsub(d, x0, y0, x1, y1, female, c=ZINC):
    tall = y1 - y0 > x1 - x0
    d.box(x0 - 3, y0 - (12 if tall else 3), x1 + 3, y1 + (12 if tall else 3), ZINC2, 1)
    d.box(x0, y0, x1, y1, c, 1.8, LINE, 0.4)
    d.box(x0 + 3, y0 + 3, x1 - 3, y1 - 3, "blue2" if female == "blue" else "dark" if female else "steel2", 1.2)
    for s in (y0 - 7, y1 + 7) if tall else ():
        d.disc((x0 + x1) / 2, s, 1.7, "bright")


def back(primary):
    """Eight units of a drawer from the rear."""
    p = Pic(lay.PANEL_W, 8 * lay.U, 2.2, ZINC)
    d = Px(p, lay.rx, lay.rz)
    d.box(1180, 104, 1972, 734, ZINC2)
    d.box(1192, 118, 1960, 238, ZINC, 1, LINE, 0.4)
    d.line([(1230, 126), (1922, 126)], LINE, 0.4)
    for x0, x1 in ((1143, 1165), (1987, 2009)):
        for y in (169, 670):
            d.box(x0, y - 7, x1, y + 7, "void", 3)
        d.screw((x0 + x1) / 2, 214, 4)
        d.screw((x0 + x1) / 2, 624, 4)
        for y in (647, 698):
            d.disc((x0 + x1) / 2, y, 3.2, "void")
    for x in (1193, 1958):
        d.screw(x, 131, 3.6)
    for x in (1216, 1935):
        d.screw(x, 131, 5.2)
    d.box(1190, 243, 1962, 458, ZINC, 0.8, LINE, 0.6)
    for x in (1203, 1948):
        d.screw(x, 298, 3.4)
        d.screw(x, 362, 3.4)
    slots = [1230 + 35.5 * i for i in range(8)] + [1719 + 36.2 * i for i in range(6)]
    for x in slots:
        d.box(x - 1.5, 246, x + 23.5, 429, "void")
        d.box(x, 247, x + 22, 428, ((176, 178, 178), 0.3, 0.5), 0.6)
        d.box(x + 2, 243, x + 20, 249, "steel2")
        d.disc(x + 5, 246, 1.6, "bright")
    d.disc(1524, 270, 1.6, "bright")
    d.disc(1524, 370, 1.6, "bright")
    if primary:
        dsub(d, 1518, 278, 1530, 363, True)
        for x, y in ((1557, 291), (1586, 291)):
            d.disc(x, y, 6.9, ZINC2, LINE, 0.4)
            d.disc(x, y, 4.9, "dark")
            d.box(x - 2.4, y - 2.4, x + 2.4, y + 2.4, "void")
        dsub(d, 1545, 328, 1560, 367, False)
        dsub(d, 1578, 326, 1592, 366, False)
        dsub(d, 1537, 395, 1588, 409, True)
        for x in (1266, 1302):  # the two Ultra SCSI adapters
            d.box(x + 5, 300, x + 17, 372, ZINC2, 1.4, LINE, 0.4)
            d.box(x + 8, 306, x + 14, 366, "dark", 0.8)
        x = 1372  # graphics adapter of the console
        d.box(x + 4, 300, x + 18, 350, ZINC2, 1.6, LINE, 0.4)
        d.box(x + 7, 306, x + 15, 344, "blue2", 1)
        x = 1408  # Ethernet
        d.box(x + 4, 312, x + 18, 332, CASE2, 0.4, LINE, 0.4)
        x = 1479  # service processor
        d.box(x + 5, 306, x + 17, 352, ZINC2, 1.4, LINE, 0.4)
        d.box(x + 8, 311, x + 14, 347, "dark", 0.8)
    else:
        d.box(1512, 256, 1606, 414, ZINC2, 1, LINE, 0.8)
        for x, y in ((1520, 264), (1598, 264), (1520, 406), (1598, 406)):
            d.disc(x, y, 1.8, "bright")
    for x in (1638, 1668):
        d.disc(x, 306, 6.2, ZINC2, LINE, 0.4)
        d.disc(x, 306, 4.4, "dark")
    dsub(d, 1628, 350, 1642, 390, False)
    dsub(d, 1662, 350, 1676, 390, False)
    d.box(1693, 260, 1707, 357, ZINC2, 0.5, LINE, 0.4)
    for x0 in (1525, 1618):
        d.box(x0, 420, x0 + 72, 434, ZINC2, 0.6, LINE, 0.4)
        d.box(x0 + 5, 423, x0 + 67, 431, "dark", 0.5)
    d.box(1184, 460, 1968, 486, ZINC2, 0.5, LINE, 0.6)
    for x in (1240, 1912):
        d.screw(x, 472, 3)
    d.box(1558, 486, 1592, 716, LINE)
    d.box(1570, 486, 1580, 716, ZINC2)
    for x in (1190, 1594):
        d.box(x, 487, x + 366, 715, ZINC, 1, LINE, 0.8)
        d.checks(x + 54, 550, x + 304, 665, 22, 10)
        d.disc(x + 182, 534, 3.4, LINE)
        inlet(d, x + 288, 494, x + 344, 539)
        d.box(x + 269, 540, x + 366, 573, CASE2, 1)
        d.box(x + 117, 687, x + 251, 713, "void", 1.5)
    return p


def operator():
    """The operator panel after the User's Guide. The place of the serial number stays empty."""
    x0, x1, z0, z1 = lay.PANEL
    w, h = x1 - x0, z1 - z0
    p = Pic(w, h, 5.0, CASE)
    d = Px(p, lambda x: (x - 1418) / 355 * w, lambda y: (876 - y) / 550 * h)
    d.box(1418, 326, 1773, 470, CASE2)
    d.line([(1418, 470), (1773, 470)], LINE, 0.8)
    d.box(1442, 480, 1655, 592, "dark", 1.2, "grey", 0.3)
    d.box(1457, 495, 1544, 535, "void", 0.6)
    d.box(1460, 498, 1541, 532, FLAT["lcd"], 0.4)
    for x, y in ((1589, 517), (1626, 517), (1626, 577)):
        d.disc(x, y, 5.0, LINE)
    for x, s in ((1589, 1), (1626, -1)):
        y = 498
        d.line([(x, y + 6 * s), (x, y - 5 * s)], "white", 0.8)
        d.line([(x - 4, y), (x, y - 6 * s), (x + 4, y)], "white", 0.8)
    d.line([(1632, 553), (1632, 559), (1619, 559)], "white", 0.8)
    d.line([(1623, 555), (1618, 559), (1623, 563)], "white", 0.8)
    d.box(1439, 608, 1492, 661, LINE, 1)
    d.disc(1507, 635, 3.1, "white")
    d.disc(1507, 635, 2.5, CASE)
    d.line([(1507, 631), (1507, 639)], "white", 0.6)
    d.line([(1592, 626), (1587, 636), (1595, 634), (1590, 645)], "white", 0.7)
    d.box(1442, 708, 1511, 727, FLAT["cream"], 0.3)
    return p


def strip():
    """The power strip of a rack: six outlets with their breakers."""
    x0, x1, z0, z1 = lay.PDU
    w, h = x1 - x0, z1 - z0
    p = Pic(w, h, 2.6, CASE2)
    d = Px(p, lambda x: (x - 1334) / 26 * w, lambda y: (1032 - y) / 255 * h)
    for i in range(6):
        y = 793 + 34.7 * i
        d.box(1336.5, y - 8, 1357, y + 8, LINE, 1.5, "grey", 0.4)
        d.box(1339, y - 5.5, 1354.5, y + 5.5, "void", 1.5)
        for x in (1342.5, 1346.7, 1351):
            d.box(x - 0.5, y - 2.4, x + 0.5, y + 1.6, "bright")
        d.disc(1346.7, y + 17, 6.0, "steel2", LINE, 0.5)
        d.disc(1346.7, y + 17, 3.6, "dark")
        d.p.text(f"CP{i + 1}", d.fx(1355.5), d.fz(y + 17), 3.6, "white")
    for x in (1340, 1346.7, 1353):
        d.disc(x, 996, 3.4, "dark", "grey", 0.5)
    return p


def louvre():
    """A slice of the filler panels, one louvre high: stretched along the panel."""
    p = Pic(12, 11.1, 4, CASE)
    p.box(0, 2.2, 12, 6.2, "void")
    p.box(0, 6.2, 12, 7.2, ((54, 55, 58), 0.5, 0.0))
    return p


def tile(path, metal):
    """Perforated sheet: 4 x 4 round holes of 4 mm, staggered, 6.35 mm apart; the pitch is ESTIMATE from the rows seen in the photograph."""
    n, ss = 512, 3
    im = Image.new("RGBA", (n * ss, n * ss), (*metal, 255))
    d = ImageDraw.Draw(im)
    px, pz = n * ss / 4, n * ss / 4
    a, b = 2.0 / HOLE[0] * px, 2.0 / HOLE[1] * pz
    for r, c in ((1.16, (*(int(q * 0.55) for q in metal), 255)), (1.0, (*metal, 0))):
        for i in range(-1, 5):
            for j in range(-1, 5):
                for u in (0.25, 0.75):
                    x, z = (i + u) * px, (j + u) * pz
                    d.ellipse((x - a * r, z - b * r, x + a * r, z + b * r), fill=c)
    im.resize((n, n), Image.LANCZOS).save(path)


HOLE = (6.35, 11.0)  # pitch of the perforation: one column, two rows


def artwork(a):
    sheet, shine = art.Atlas(*SIZE), art.Atlas(*SIZE)
    pics = {
        "grille": grille(), "face": face(), "media1": media(True), "media2": media(False), "disks": disks(), "back1": back(True), "back2": back(False), "operator": operator(), "strip": strip(), "louvre": louvre(),
    }  # fmt: skip
    done = {n: p.done() for n, p in pics.items()}
    out = {}
    for n in sorted(done, key=lambda n: -done[n][0].height):
        out[n] = [sheet.add(done[n][0].convert("RGBA")), done[n][0].size]
        shine.add(done[n][1].convert("RGBA"))
    flat = {}
    for n, c in FLAT.items():
        col, r, m = look(c)
        x0, y0, x1, y1 = sheet.add(Image.new("RGBA", (24, 24), (*col, 255)))
        shine.add(Image.new("RGBA", (24, 24), (255, round(r * 255), round(m * 255), 255)))
        flat[n] = [(x0 + x1) / 2, (y0 + y1) / 2]
    sheet.im.convert("RGB").save(f"{a}/s80_print.png")
    shine.im.convert("RGB").save(f"{a}/s80_shine.png")
    tile(f"{a}/s80_mesh.png", (47, 49, 52))
    return {"s80": out, "s80_flat": flat, "s80_name": outlines("RS/6000", "Bodoni 72:style=Bold", 0.92)}
