"""Printed matter, perforations and textures of the NZXT H500 desk set, drawn with Pillow.

NZXT mark: outline read off the manual's title page (piirros-ohje-s1.png), checked beside the front print and the
embossing on the cable bar. I/O plate: laid out in the pixel frame of the squared-up photo of the N7 Z370's own plate
(valk-taka-io-ja-tuuletin). Hole patterns: pitches and counts off squared-up photos, see h500.sources.md.
No serial numbers: the case label keeps the part number and leaves the S/N line blank.
"""

import math

import art
import ultra_ports_art as ua

WHITE = (228, 229, 232)
BLACK = (68, 68, 72)
SWATCH = {
    "void": "#050506", "dark": "#121214", "black": "#1b1b1e", "rubber": "#161618", "grey": "#47484c", "mid": "#77787c", "light": "#c6c8cc",
    "white": "#dcdde1", "gold": "#b8954a", "usb3": "#2457b4", "purple": "#4a2fb0", "copper": "#a4714a", "nickel": "#a9aaae",
    "pcb": "#17181b", "slot": "#26262a", "lime": "#59b24a", "amber": "#b98a2e",
}  # fmt: skip

# --- the NZXT mark, in units of its height; x runs right, y down
_N = [(152, 197), (237, 197), (340, 345), (340, 197), (427, 197), (427, 497), (343, 497), (238, 345), (238, 497), (152, 497)]
_Z = [(478, 197), (719, 197), (602, 420), (719, 420), (719, 497), (472, 497), (586, 272), (478, 272)]
_X = [(752, 197), (850, 197), (896, 274), (942, 197), (1040, 197), (943, 345), (1040, 497), (942, 497), (896, 418), (850, 497), (752, 497), (848, 345)]
_T = [(1067, 197), (1312, 197), (1312, 275), (1233, 275), (1233, 497), (1143, 497), (1143, 275), (1067, 275)]
MARK = [[((x - 152) / 300, (y - 197) / 300) for x, y in g] for g in (_N, _Z, _X, _T)]
MARK_W = 1160 / 300


class Board:
    """Drawing in millimetres from the top left corner, x right and y down, kept at k pixels a millimetre."""

    def __init__(self, w, h, k, bg):
        self.w, self.h, self.k = w, h, k * 2
        self.im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), bg if len(bg) == 4 else (*bg, 255))
        self.d = art.ImageDraw.Draw(self.im)

    def box(self, x0, y0, x1, y1, c, r=0.0):
        k = self.k
        self.d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=c)

    def dot(self, x, y, r, c):
        k = self.k
        self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)

    def ring(self, x, y, r, t, c, a0=0, a1=360):
        k = self.k
        self.d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), a0, a1, fill=c, width=max(1, round(t * k)))

    def poly(self, pts, c):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=c)

    def line(self, pts, c, t):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=c, width=max(1, round(t * self.k)), joint="curve")

    def text(self, s, x, y, cap, c, spec="Inter:semibold", anchor="mm", wide=1.0):
        """`cap` is the height of the capitals in mm; `wide` stretches the letters sideways."""
        if wide != 1.0:
            f = art.font(spec, cap * self.k / 0.727)
            w, h = round(f.getlength(s)) + 8, round(cap * self.k * 2.4)
            m = art.Image.new("L", (w, h), 0)
            art.ImageDraw.Draw(m).text((4, h // 2), s, font=f, fill=255, anchor="lm")
            m = m.resize((round(w * wide), h), art.Image.LANCZOS)
            x0 = x * self.k - {"l": 4 * wide, "m": m.width / 2, "r": m.width - 4 * wide}[anchor[0]]
            self.im.paste(c, (round(x0), round(y * self.k - h / 2)), m)
            return
        self.d.text((x * self.k, y * self.k), s, font=art.font(spec, cap * self.k / 0.727), fill=c, anchor=anchor)

    def mark(self, x, y, w, c, line=0.0):
        """The NZXT mark, w mm wide from (x, y); `line` draws the outline only."""
        s = w / MARK_W
        for g in MARK:
            p = [(x + a * s, y + b * s) for a, b in g]
            self.line([*p, p[0], p[1]], c, line) if line else self.poly(p, c)

    def done(self, turn=0):
        im = self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)
        return im.rotate(turn, expand=True) if turn else im


def trident(b, x, y, w, c, ss=False):
    """USB trident lying on its side, w mm wide, its middle at (x, y)."""
    a, z = x - w / 2, x + w / 2
    if ss:
        b.text("SS", a - w * 0.1, y, w * 0.24, c, "Inter:bold:italic", "rm")
    b.line([(a + w * 0.1, y), (z - w * 0.15, y)], c, w * 0.07)
    b.dot(a + w * 0.1, y, w * 0.1, c)
    b.poly([(z - w * 0.2, y - w * 0.1), (z, y), (z - w * 0.2, y + w * 0.1)], c)
    b.line([(x - w * 0.2, y), (x, y - w * 0.2), (x + w * 0.14, y - w * 0.2)], c, w * 0.06)
    b.dot(x + w * 0.16, y - w * 0.2, w * 0.075, c)
    b.line([(x - w * 0.08, y), (x + w * 0.1, y + w * 0.2), (x + w * 0.24, y + w * 0.2)], c, w * 0.06)
    b.box(x + w * 0.2, y + w * 0.13, x + w * 0.34, y + w * 0.27, c)


# --- rear I/O plate of the N7 Z370, 44.45 x 158.75 mm, from the squared-up photo (10 px a mm) -----------

IOW, IOH = 44.45, 158.75
USB2 = [(8.0, 14.3), (16.7, 14.3), (8.3, 73.9), (8.3, 116.2), (16.8, 116.2)]
USB3 = [(8.3, 93.9), (16.8, 93.9), (25.3, 93.9), (34.0, 93.9)]
JACKS = [(10.2, 136.9), (21.7, 136.9), (32.9, 136.9), (10.3, 148.9), (21.7, 148.9), (32.9, 148.9)]
IO = {"cmos": (9.0, 31.5), "dp": (8.3, 51.2), "hdmi": (23.0, 51.4), "spdif": (35.7, 51.2), "lan": (28.5, 116.3)}


def io_plate():
    b = Board(IOW, IOH, 14, (50, 50, 53))
    c = (214, 215, 219)
    for x0, x1, y in ((7.7, 16.6, 4.7), (7.8, 16.6, 106.4)):  # brackets that tie a pair of sockets to their trident
        b.line([(x0, y + 1.6), (x0, y), (x0 + 2.6, y)], c, 0.22)
        b.line([(x1 - 2.6, y), (x1, y), (x1, y + 1.6)], c, 0.22)
        trident(b, (x0 + x1) / 2, y, 3.6, c)
    y = 84.3
    b.line([(7.7, y + 1.8), (7.7, y), (17.2, y)], c, 0.22)
    b.line([(24.6, y), (33.8, y), (33.8, y + 1.8)], c, 0.22)
    trident(b, 21.6, y, 3.6, c, True)
    trident(b, 7.8, 64.9, 3.8, c)
    b.text("CMOS", 13.8, 29.8, 1.5, c, "Inter:medium", "lm")
    b.text("CLR", 13.8, 32.3, 1.5, c, "Inter:medium", "lm")
    b.text("HDMI", 23.4, 40.2, 1.5, c, "Inter:black")
    b.text("S/PDIF", 35.4, 40.2, 1.35, c, "Inter:medium")
    b.box(13.2, 49.6, 16.7, 52.8, c, 1.4)  # DisplayPort's P in its rounded tile
    b.box(14.0, 50.6, 14.6, 51.9, (50, 50, 53))
    b.box(15.0, 50.3, 15.4, 52.2, (50, 50, 53))
    b.mark(16.9, 68.9, 21.0, (226, 227, 231))
    x, y = 37.9, 116.4  # network symbol
    b.box(x - 0.8, y - 1.8, x + 0.8, y - 0.5, c)
    b.box(x - 0.45, y - 1.45, x + 0.45, y - 0.85, (50, 50, 53))
    b.line([(x - 1.9, y + 0.1), (x + 1.9, y + 0.1)], c, 0.22)
    b.line([(x, y - 0.5), (x, y + 0.1)], c, 0.22)
    for s in (-1.1, 1.1):
        b.line([(x + s, y), (x + s, y + 0.6)], c, 0.22)
        b.box(x + s - 0.7, y + 0.5, x + s + 0.7, y + 1.7, c)
        b.box(x + s - 0.35, y + 0.85, x + s + 0.35, y + 1.35, (50, 50, 53))
    arcs = [None, None, (186, 104, 66), (190, 84, 98), (150, 170, 150), (70, 116, 190)]
    for (x, y), t, ink in zip(JACKS, ("SIDE", "REAR", "C/SUB", "MIC", "LINE-OUT", "LINE-IN"), arcs, strict=True):
        b.text(t, x + 0.6, y - 5.9, 1.05, c, "Inter:medium")
        b.ring(x + 0.5, y, 5.6, 0.45, ink or (128, 128, 133), -65, 55)
    return b.done()


def cable_face(w, h, tongue, bg=(10, 10, 12)):
    f = ua.Face(w, h, bg)
    f.box(*tongue)
    return f


def usb3():
    f = cable_face(5.0, 12.4, (1.0, 0, 1.9, 11.2, (38, 92, 196), 0.2))
    for z in (3.5, 1.25, -1.25, -3.5):
        f.box(-0.35, z, 0.7, 1.1, (170, 150, 96), 0.1)
    return f.done()


def usb_purple():
    f = cable_face(5.0, 12.4, (1.0, 0, 1.9, 11.2, (66, 44, 172), 0.2))
    for z in (3.5, 1.25, -1.25, -3.5):
        f.box(-0.35, z, 0.7, 1.1, (176, 168, 190), 0.1)
    return f.done()


def dp_face():
    """DisplayPort standing on its end: the tongue with its 20 contacts."""
    f = cable_face(4.8, 16.0, (0.5, 0, 1.5, 13.2, (30, 30, 33), 0.1))
    for i in range(10):
        f.box(-0.35, 5.4 - 1.2 * i, 0.35, 0.55, (168, 140, 76))
    return f.done()


def hdmi_face():
    f = cable_face(4.6, 14.0, (0.4, 0, 1.4, 11.0, (34, 34, 38), 0.1))
    for i in range(10):
        f.box(-0.45, 4.5 - 1.0 * i, 0.35, 0.5, (168, 140, 76))
    return f.done()


def spdif():
    f = ua.Face(9.6, 9.6, (24, 24, 27))
    f.box(0.6, -0.4, 6.4, 7.0, (92, 94, 100), 0.5)
    f.box(0.9, -0.4, 5.0, 5.6, (136, 138, 146), 0.4)
    for z in (3.0, -3.8):
        f.box(0.2, z, 2.2, 0.8, (10, 10, 11))
    return f.done()


def dvi_d():
    """DVI-D dual link: 24 holes and the flat blade."""
    f = ua.Face(25.4, 7.8, (226, 226, 224))
    for c in range(8):
        for r in (-1, 0, 1):
            f.box(-4.1 + 1.905 * c, 1.8 * r, 1.2, 1.2, (28, 28, 30), 0.2)
    f.box(-8.9, 0, 5.2, 0.75, (28, 28, 30), 0.1)
    return f.done()


# --- labels --------------------------------------------------------------


def case_label():
    b = Board(66, 14.5, 12, (236, 236, 236))
    b.text("CA-H500B-W1", 32, 2.9, 2.3, (24, 24, 26), "Liberation Sans:bold")
    x, i = 7.0, 0
    widths = (1, 2, 1, 1, 3, 1, 2, 2, 1, 3, 1, 1, 2, 1, 3, 2, 1, 1)
    while x < 58.5:
        w = 0.2 * widths[i % 18]
        if i % 2 == 0:
            b.box(x, 5.2, x + w, 10.0, (24, 24, 26))
        x, i = x + w, i + 1
    b.text("S/N", 7.2, 12.2, 1.5, (24, 24, 26), "Liberation Sans", "lm")
    return b.done()


def fan_label():
    """Hub of the exhaust fan, seen through the grille: white NZXT in a purple ring."""
    b = Board(40, 40, 12, (28, 28, 31))
    b.ring(20, 20, 19.4, 1.4, (86, 66, 170))
    b.mark(6.6, 13.2, 26.8, (222, 223, 228))
    for y, s in ((23.6, "DC BRUSHLESS FAN"), (26.4, "120 mm   12 V DC"), (29.4, "RoHS   CE   UL")):
        b.text(s, 20, y, 1.3, (170, 171, 178), "Inter:medium")
    return b.done()


# --- textures of what shows through the glass -----------------------------------


def dots(b, x0, y0, cols, rows, pitch, r0, r1, c=(24, 24, 27), across=True):
    """Field of holes whose size runs from r0 to r1."""
    for i in range(cols):
        for j in range(rows):
            t = i / max(1, cols - 1) if across else j / max(1, rows - 1)
            b.dot(x0 + i * pitch, y0 + j * pitch, r0 + (r1 - r0) * t, c)


COVER = (222, 223, 228)


def cover_corner():
    """The N7's white cover round the processor, 145 x 131 mm: an L with rows of holes that shrink outwards."""
    b = Board(145, 131, 6, (18, 18, 20))
    b.box(0, 0, 145, 23, COVER)
    b.box(0, 0, 36, 131, COVER)
    for j in range(5):
        for i in range(43 - (0 if j < 3 else 0)):
            b.dot(18 + i * 2.95, 8.0 + j * 3.3, 0.5 + 0.16 * j, (28, 28, 31))
    for i in range(7):
        for j in range(33):
            b.dot(12.5 + i * 3.2, 15.5 + j * 3.4, 0.42 + 0.12 * i, (28, 28, 31))
    # the bare board round the socket: chokes, capacitors and the socket's frame
    b.box(36, 23, 145, 131, (20, 21, 24))
    for i in range(7):
        b.box(40, 28 + i * 11, 48.5, 36.6 + i * 11, (52, 53, 57), 0.8)
        b.box(50, 29 + i * 11, 54, 35 + i * 11, (30, 30, 34))
    for i in range(6):
        b.box(58 + i * 11, 26, 66.6 + i * 11, 34, (52, 53, 57), 0.8)
    for x, y in ((62, 122), (76, 122), (90, 124), (104, 122)):
        b.dot(x, y, 2.6, (66, 67, 72))
    b.box(66, 46, 128, 108, (40, 41, 45), 2)
    return b.done()


def cover_ram():
    """White plate that holds the memory and the 24-pin socket, 75 x 172 mm."""
    b = Board(75, 172, 6, COVER)
    b.box(8, 6, 44, 158, (22, 22, 25), 1)
    for i in range(4):
        b.box(11.0 + 9.4 * i - 3.2, 12, 11.0 + 9.4 * i + 3.2, 152, (34, 34, 38))
    b.box(59, 27, 74, 63, (20, 20, 23), 1)
    b.box(59, 80, 74, 140, (20, 20, 23), 1)
    b.dot(68, 156, 2.4, (22, 22, 25))
    return b.done()


def cover_low():
    """The lower half of the cover with its slots, 245 x 137 mm, from the upper x1 slot to the board's edge."""
    b = Board(245, 137, 5.6, COVER)

    def s(px, py):  # pixel of the crop c3.jpg (squared to the board) -> mm on this sheet
        return (px - 200) * 0.309, (py - 736) * 0.274

    def hole(x0, y0, x1, y1, c=(24, 24, 27), r=1.6):
        b.box(*s(x0, y0), *s(x1, y1), c, r)

    def seam(x0, y0, x1, y1):
        p = [s(x0, y0), s(x1, y0), s(x1, y1), s(x0, y1)]
        b.line([*p, p[0]], (150, 151, 157), 0.35)

    seam(283, 740, 697, 780)
    b.mark(*s(455, 748), 24, (206, 207, 213))
    seam(415, 806, 697, 850)
    hole(298, 782, 430, 815)
    b.box(*s(330, 790), *s(418, 806), (58, 59, 63))
    hole(300, 1050, 703, 1088)
    hole(640, 1032, 703, 1088)
    b.box(*s(328, 1062), *s(690, 1078), (56, 57, 61))
    seam(235, 1090, 732, 1165)
    hole(303, 1182, 490, 1215)
    b.box(*s(312, 1190), *s(480, 1206), (52, 53, 57))
    seam(742, 1000, 990, 1126)
    for i in range(8):
        for j in range(7):
            x, y = s(752 + i * 19.5, 1022 + j * 15.6)
            b.dot(x, y, 0.95 - 0.07 * i, (28, 28, 31))
    for x, y in ((233, 1208), (737, 1205), (972, 1202), (225, 802), (970, 797)):
        b.dot(*s(x, y), 3.0, (22, 22, 25))
    return b.done()


def board_strip():
    """Lower edge of the bare board: headers and the two lit buttons, 245 x 14 mm."""
    b = Board(245, 14, 8, (16, 17, 20))
    for x, w in ((96, 26), (126, 20), (150, 26), (180, 18), (202, 24), (229, 12)):
        b.box(x, 3, x + w, 7.6, (32, 32, 36))
        for i in range(int(w / 2.54)):
            b.dot(x + 1.6 + 2.54 * i, 5.3, 0.45, (150, 132, 84))
    for x in (52, 67):
        b.dot(x, 5, 4.6, (208, 210, 216))
        b.dot(x, 5, 3.9, (30, 30, 33))
    b.box(49.6, 4.1, 54.4, 5.9, (208, 210, 216), 0.5)
    b.dot(67, 5, 2.0, (208, 210, 216))
    return b.done()


def gpu_side():
    """Long edge of the graphics card towards the glass, 298 x 44 mm: board edge, fins behind, three-fan shroud in front."""
    b = Board(298, 44, 8, (14, 14, 16))
    b.box(0, 0, 286, 1.6, (52, 53, 57))  # back plate
    b.box(8, 3.6, 286, 5.2, (150, 140, 88))  # circuit board, edge on
    for x0, x1 in ((24, 176), (188, 246)):
        b.box(x0, 8, x1, 26, (92, 88, 86))
        i = x0
        while i < x1:
            b.box(i, 8, i + 0.62, 26, (38, 36, 36))
            i += 1.5
    for x in (60, 176, 208, 232):
        b.box(x, 5, x + 4, 9, (150, 151, 156), 0.6)
    s = (38, 39, 42)
    b.poly([(4, 24), (74, 22), (90, 31), (134, 33), (140, 44), (20, 44), (4, 36)], s)
    b.poly([(126, 33), (146, 10), (196, 10), (204, 20), (246, 24), (298, 22), (298, 44), (126, 44)], s)
    b.line([(4, 24), (74, 22), (90, 31), (134, 33)], (74, 75, 80), 0.5)
    b.line([(126, 33), (146, 10), (196, 10), (204, 20), (246, 24), (298, 22)], (70, 71, 76), 0.5)
    for i in range(4):
        b.poly([(10 + 5 * i, 32), (12 + 5 * i, 32), (16 + 5 * i, 25), (14 + 5 * i, 25)], (150, 151, 156))
    b.text("STRIX", 58, 28.8, 3.3, (128, 129, 135), "Inter:black:italic")
    b.text("REPUBLIC OF GAMERS", 224, 34, 2.0, (104, 105, 110), "Inter:bold")
    for i in range(3):
        b.poly([(143 - 5 * i, 15 + 5 * i), (160 - 5 * i, 15 + 5 * i), (158 - 5 * i, 17.4 + 5 * i), (141 - 5 * i, 17.4 + 5 * i)], (22, 22, 25))
    b.box(196, 37, 246, 39.2, (18, 18, 20), 1)
    return b.done()


def gpu_back():
    """The card's back plate, seen from above through the glass, 298 x 134 mm."""
    b = Board(298, 134, 3, (32, 33, 36))
    b.line([(8, 126), (90, 126), (130, 80), (200, 80), (240, 30), (292, 30)], (62, 63, 68), 1.2)
    b.line([(8, 120), (86, 120), (126, 74), (196, 74), (236, 24), (292, 24)], (50, 51, 55), 0.6)
    b.text("ROG STRIX", 150, 104, 9, (96, 97, 102), "Inter:black:italic")
    for x, y in ((12, 10), (286, 10), (12, 124), (286, 124), (96, 44), (160, 44), (96, 100), (160, 60)):
        b.dot(x, y, 2.4, (112, 113, 118))
        b.dot(x, y, 1.0, (24, 24, 26))
    return b.done()


def radiator_side():
    """End face of the radiator's long side, 275 x 27 mm lying down (its top end on the left): three screws, embossed mark."""
    b = Board(275, 27, 8, (30, 30, 33))
    b.box(0, 0, 275, 0.8, (52, 53, 57))
    b.box(0, 26.2, 275, 27, (16, 16, 18))
    for x in (24, 135, 247):
        b.dot(x, 14, 3.4, (18, 18, 20))
        b.ring(x, 14, 3.4, 0.4, (70, 71, 76), 20, 200)
        b.dot(x, 14, 1.5, (62, 63, 68))
    for d, c in ((0.35, (14, 14, 16)), (-0.25, (66, 67, 72))):
        b.mark(38 + d, 7 + d, 55, c, 0.4)
    b.mark(38, 7, 55, (31, 31, 34))
    for d, c in ((0.3, (16, 16, 18)), (-0.1, (58, 59, 64))):
        b.mark(38 + d, 7 + d, 55, c, 0.3)
    return b.done()


def psu_grille():
    """Rear of the E850 round its honeycomb, 150 x 86 mm (ESTIMATED: a round field of hexagons, inlet and rocker beside it)."""
    b = Board(150, 86, 8, (52, 52, 56))
    cx, cy, p = 62, 43, 5.2
    for i in range(-9, 10):
        for j in range(-8, 9):
            x, y = cx + (i + (j % 2) / 2) * p, cy + j * p * 0.866
            if math.hypot(x - cx, y - cy) < 36.5:
                h = [(x + 2.6 * math.sin(math.pi / 3 * q), y + 2.6 * math.cos(math.pi / 3 * q)) for q in range(6)]
                b.poly(h, (7, 7, 8))
    return b.done()


def psu_side():
    """Side of the E850 that shows with the right door off, rear edge on the right."""
    b = Board(150, 86, 6, (38, 38, 41))
    b.mark(11, 24, 52, (24, 24, 26))
    b.text("E850", 103, 30, 11.5, (150, 151, 156), "Inter:semibold")
    return b.done()


# --- light: rings, memory bars, power ring (one emissive sheet) --------------------------


def hue(t):
    """The colour wheel of the photo's rings: 0..1 -> bright, slightly washed RGB."""
    r = [0.5 + 0.5 * math.cos(2 * math.pi * (t - q)) for q in (0, 1 / 3, 2 / 3)]
    return tuple(round(255 * (0.16 + 0.84 * x**0.8)) for x in r)


RAMS = [(0.93, 0.86), (0.56, 0.42), (0.17, 0.10), (0.24, 0.13)]  # colours of the four sticks, top and bottom


def glow_sheet():
    at = art.Atlas(1024, 1024, bg=(0, 0, 0, 255), pad=4)
    out = {}

    def ramp(stops, n=512, h=24):
        im = art.Image.new("RGB", (n, h))
        d = art.ImageDraw.Draw(im)
        for x in range(n):
            t = x / (n - 1) * (len(stops) - 1)
            i = min(int(t), len(stops) - 2)
            a, b, f = stops[i], stops[i + 1], t - int(min(t, len(stops) - 2 + 1e-9) if t >= len(stops) - 1 else t)
            f = t - i
            d.line((x, 0, x, h), fill=tuple(round(p + (q - p) * f) for p, q in zip(a, b, strict=True)))
        return im

    pink, lilac, blue, sky, white = (232, 96, 214), (170, 140, 255), (60, 96, 255), (90, 200, 250), (214, 226, 250)
    out["ring_rear"] = at.add(ramp([lilac, pink, lilac, white, blue, sky, blue, lilac, lilac]))
    out["ring_top"] = at.add(ramp([lilac, blue, sky, blue, lilac, pink, lilac, blue, lilac]))
    for i, (a, b) in enumerate(RAMS):
        out[f"ram{i}"] = at.add(ramp([hue(a + (b - a) * q / 5) for q in range(6)]))
    out["pwr"] = at.add(art.Image.new("RGB", (24, 24), (176, 184, 255)))
    b = Board(80, 80, 6, (0, 0, 0, 255))
    for i in range(180):  # the pump's ring: green at the upper left, violet, then red below
        t = i / 180
        b.ring(40, 40, 28.2, 1.3, hue(0.36 + 0.62 * ((t + 0.12) % 1)), -200 + 2 * i, -200 + 2 * i + 3)
    b.mark(26.8, 36.6, 26.4, (240, 92, 56))
    out["pump"] = at.add(b.done().convert("RGB"))
    return at.im, out


# --- perforations and see-through prints ---------------------------------------------


def holes(w, h, k, sheet, spots, slots=()):
    """A sheet w x h mm with round holes [(x, y, r)] and long holes [(x0, y0, x1, y1, r)] cut out of it."""
    s = 4
    a = art.Image.new("L", (round(w * k * s), round(h * k * s)), 255)
    d = art.ImageDraw.Draw(a)
    q = k * s
    for x, y, r in spots:
        d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=0)
    for x0, y0, x1, y1, r in slots:
        d.line((x0 * q, y0 * q, x1 * q, y1 * q), fill=0, width=round(2 * r * q))
        for x, y in ((x0, y0), (x1, y1)):
            d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=0)
    a = a.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (*sheet, 255))
    out.putalpha(a)
    return out


TOP_P, TOP_N = 4.27, 16  # top vent: pitch, holes each side of the middle one (33 x 33)
TOP_HALF = TOP_P * (TOP_N + 0.5)
SIDE_P, SIDE_ROWS = 4.03, 17  # side vent: 8 x 102 holes in six equal patches
GRID_P = 5.97  # rear grille: hole pitch
GRID_HALF = 57.0


def top_quarter(sheet):
    """Quarter of the top vent, its inner corner (the middle of the vent) at the bottom right. Holes shrink towards the first
    and last columns only (along the depth), and a slot for the fan's screw runs outwards at 45 degrees."""
    r = {16: 0.55, 15: 0.85, 14: 1.12, 13: 1.32}
    slot = (TOP_HALF - 52.2 - 11.0, TOP_HALF - 52.2 - 11.0, TOP_HALF - 52.2, TOP_HALF - 52.2, 1.9)
    spots = []
    for i in range(TOP_N + 1):
        for j in range(TOP_N + 1):
            x, y = TOP_HALF - i * TOP_P, TOP_HALF - j * TOP_P
            t = min(1, max(0, ((x - slot[0]) + (y - slot[1])) / 22.0))
            if math.hypot(x - slot[0] - 11 * t, y - slot[1] - 11 * t) < 3.9:
                continue
            spots.append((x, y, r.get(i, 1.46)))
    return holes(TOP_HALF, TOP_HALF, 14, sheet, spots, [slot, (slot[2], slot[3], slot[2] + 0.01, slot[3], 2.9)])


def side_patch(sheet):
    w, h = 8 * SIDE_P, SIDE_ROWS * SIDE_P
    return holes(w, h, 14, sheet, [((i + 0.5) * SIDE_P, (j + 0.5) * SIDE_P, 1.36) for i in range(8) for j in range(SIDE_ROWS)])


def rear_quarter(sheet):
    """Quarter of the exhaust grille: round holes in a close-packed field, corner cut out for the screw."""
    spots = []
    for i in range(11):
        for j in range(11):
            x, y = i * GRID_P * 0.866, (j + (0.5 if i % 2 else 0)) * GRID_P
            if y < (38 if i > 8 else 55):
                spots.append((GRID_HALF - x, GRID_HALF - y, 2.5))
    return holes(GRID_HALF, GRID_HALF, 14, sheet, spots)


def slot_cover(sheet):
    """Perforated middle of a slot cover, 90 x 12.6 mm: the field of holes is cut off by an oval with round ends."""
    spots = [(45 + (i + (0.5 if j % 2 else 0)) * 3.7, 6.3 + j * 3.2, 1.55) for j in range(-2, 3) for i in range(-13, 14)]
    im = holes(90, 12.6, 14, sheet, spots)
    oval = art.Image.new("L", (im.width * 2, im.height * 2), 255)
    art.ImageDraw.Draw(oval).rounded_rectangle((3, 3, oval.width - 4, oval.height - 4), oval.height / 2 - 4, fill=0)
    im.paste((*sheet, 255), (0, 0), oval.resize(im.size, art.Image.LANCZOS))
    return im


def shroud_patch():
    """The punched roof of the power supply's shroud: seen only through the glass or slot covers, so its holes are paint."""
    b = Board(56, 52, 10, (62, 62, 66))
    for j in range(8):
        for i in range(-1, 9):
            b.dot((i + 0.5 * (j % 2) + 0.25) * 7.0, (j + 0.5) * 6.5, 2.35, (6, 6, 7))
    return b.done()


def print_only(w, h, k, draw):
    b = Board(w, h, k, (255, 255, 255, 0))
    draw(b)
    return b.done()


def front_mark(b):
    b.mark(0.5, 0.5, 46, (201, 203, 208, 255))


def emboss_mark(b):
    """The outline pressed into the white cable bar."""
    b.mark(0.8, 0.8, 76.8, (255, 255, 255, 120), 0.6)
    b.mark(0.5, 0.5, 76.8, (140, 142, 150, 150), 0.42)


def symbol(kind):
    def draw(b):
        c = (188, 190, 196, 255)
        if kind == "drive":
            b.line([(1.1, 1.4), (1.1, 4.2)], c, 0.32)
            b.line([(3.9, 1.4), (3.9, 4.2)], c, 0.32)
            for y in (0.7, 3.5):
                k = b.k
                b.d.ellipse((1.0 * k, y * k, 4.0 * k, (y + 1.3) * k), outline=c, width=round(0.32 * k))
        elif kind == "mic":
            b.poly([(1.0, 1.7), (2.2, 0.8), (3.0, 1.8), (1.9, 2.8)], c)
            b.line([(2.2, 2.2), (4.2, 4.4)], c, 0.5)
            b.line([(1.2, 3.4), (1.2, 4.6), (3.0, 4.6)], c, 0.3)
        else:
            b.ring(2.5, 2.6, 1.7, 0.34, c, 170, 370)
            for x in (0.7, 3.4):
                b.box(x, 2.6, x + 0.95, 4.5, c, 0.3)

    return draw


def artwork(a, extra=None):
    """Writes the sheets and returns {name: (rect, aspect)}; `extra` adds the desk mates' pictures."""
    made = {}

    def sheet(file, size, pics, bg, mode):
        at = art.Atlas(*size, bg=bg, pad=6)
        for name, pic in sorted(pics.items(), key=lambda q: -q[1].height):
            if name in ("topq", "topq2", "side", "side2", "rearq", "rearq2", "slotp"):
                # tiles that meet edge to edge: run their edge pixels on, or the seam shows as a dark line
                e = 8
                big = art.Image.new("RGBA", (pic.width + 2 * e, pic.height + 2 * e))
                big.paste(pic.resize(big.size), (0, 0))
                w, h = pic.size
                big.paste(pic.crop((0, 0, 1, h)).resize((e, h)), (0, e))
                big.paste(pic.crop((w - 1, 0, w, h)).resize((e, h)), (w + e, e))
                big.paste(pic.crop((0, 0, w, 1)).resize((w, e)), (e, 0))
                big.paste(pic.crop((0, h - 1, w, h)).resize((w, e)), (e, h + e))
                big.paste(pic, (e, e))
                u0, v0, u1, v1 = at.add(big)
                du, dv = e / size[0], e / size[1]
                made[name] = ((u0 + du, v0 + dv, u1 - du, v1 - dv), pic.width / pic.height)
                continue
            made[name] = (at.add(pic), pic.width / pic.height)
        at.im.convert(mode).save(f"{a}/{file}")

    solid = {
        "ioplate": io_plate().rotate(90, expand=True), "corner": cover_corner(), "ram": cover_ram(), "low": cover_low(), "strip": board_strip(),
        "gpuside": gpu_side(), "gpuback": gpu_back(), "radside": radiator_side(), "psuface": psu_grille(), "psuside": psu_side(),
        "label": case_label(), "fanlabel": fan_label(), "shroud": shroud_patch(), "usb3": usb3(), "usb2": ua.usb(False), "usbp": usb_purple(), "dp": dp_face(),
        "hdmi": hdmi_face(), "spdif": spdif(), "dvi": dvi_d(), "rj": ua.rj45(), "cross": ua.cross(),
    }  # fmt: skip
    solid |= {"sw_" + k: art.Image.new("RGB", (24, 24), c) for k, c in SWATCH.items()}
    clear = {
        "topq": top_quarter(WHITE), "topq2": top_quarter((150, 151, 156)), "side": side_patch(WHITE), "side2": side_patch((150, 151, 156)),
        "rearq": rear_quarter(BLACK), "rearq2": rear_quarter((32, 32, 35)), "slotp": slot_cover(BLACK),
        "frontmark": print_only(47, 12.9, 24, front_mark), "emboss": print_only(78.6, 21.6, 14, emboss_mark),
        "swi": ua.rocker("I"), "swo": ua.rocker("O"), "grip": ua.usb_grip(),
        **{"sym_" + s: print_only(5, 5.4, 24, symbol(s)) for s in ("drive", "mic", "phones")},
    }  # fmt: skip
    if extra:
        solid |= extra["solid"]
        clear |= extra["clear"]
    sheet("h500_print.png", (4096, 3072), solid, (20, 20, 22, 255), "RGB")
    sheet("h500_clear.png", (4096, 2560), clear, (0, 0, 0, 0), "RGBA")
    im, rects = glow_sheet()
    im.convert("RGB").save(f"{a}/h500_glow.png")
    made |= {"g_" + k: (r, 1.0) for k, r in rects.items()}
    return made
