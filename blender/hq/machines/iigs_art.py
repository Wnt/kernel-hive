"""Printed and moulded marks of the Apple IIGS desk set (Pillow only). Everything is drawn; the word
"Apple IIGS" was traced over two photos rectified to the plane of the lid (see iigs.sources.md).
The pictograms serve the monitor, keyboard, mouse and drive modules as well.
"""

import math

import apple_art
import art
from apple_art import apple_mask, smooth

INK, GREYINK = (62, 58, 60), (74, 72, 78)
NARROW, NBOLD, SERIF = "Nimbus Sans Narrow:oblique", "Nimbus Sans Narrow:bold:oblique", "Nimbus Roman"
SWATCH = {"black": "#1b1b1d", "void": "#060606", "socket": "#26262a", "groove": "#a29b8c", "gold": "#b8a06a", "alu": "#a9aaa8",
          "lead": "#b4b1a9", "leadline": "#8f8c85", "video": "#83837e", "videoline": "#5f5f5b", "cable": "#a5a39b", "din": "#8d857c", "lamp": "#55d010", "lampoff": "#4a4641",
          "foot": "#c9b8a4", "pad": "#bfb0ac", "rocker": "#2c2d31", "white": "#dedcd4", "blank": "#cfc5a8", "ball": "#8a8984",
          "wheel": "#bdb8aa", "dark": "#404145", "shade": "#b5ad9e"}  # fmt: skip

# --- the word on the lid: 50 units a millimetre, y down, baseline 462, capitals 62 to 462 -------

C = 1  # corner flag
P_OUT = ((332, 198, C), (362, 186), (388, 165, C), (394, 167, C), (396, 193, C), (422, 172), (455, 159), (492, 172), (526, 214), (547, 268),
         (552, 320), (543, 382), (520, 427), (490, 453), (455, 464), (425, 461), (401, 452, C), (401, 545), (412, 567), (445, 579, C),
         (445, 592, C), (328, 592, C), (328, 579, C), (355, 567), (364, 545), (363, 240), (354, 216), (334, 208, C))  # fmt: skip
P_IN = ((401, 214, C), (425, 192), (455, 182), (483, 197), (503, 235), (513, 290), (512, 345), (502, 400), (482, 434), (455, 448), (425, 441), (401, 420, C))
WORD = (
    (((204, 60, C), (211, 60, C), (299, 420), (313, 442), (343, 451, C), (343, 462, C), (243, 462, C), (243, 451, C), (264, 443), (270, 424), (246, 322, C),
      (149, 322, C), (128, 422), (134, 442), (159, 451, C), (159, 462, C), (62, 462, C), (62, 451, C), (87, 440), (104, 414)),
     ((191, 160, C), (235, 307, C), (153, 307, C))),
    (P_OUT, P_IN),
    (tuple((q[0] + 232, *q[1:]) for q in P_OUT), tuple((q[0] + 235, *q[1:]) for q in P_IN)),
    (((795, 69, C), (828, 57), (856, 38, C), (862, 40, C), (862, 425), (870, 443), (899, 451, C), (899, 462, C), (789, 462, C), (789, 451, C), (817, 443),
      (826, 425), (826, 92), (816, 80), (796, 78, C)),),
    (((1088, 299, C), (1092, 268), (1085, 226), (1065, 185), (1034, 163), (1000, 157), (960, 170), (925, 210), (905, 262), (900, 320), (908, 375), (934, 425),
      (970, 455), (1010, 464), (1048, 452), (1073, 425), (1092, 390, C), (1080, 384, C), (1064, 410), (1040, 431), (1012, 441), (980, 428), (956, 392), (944, 350), (941, 299, C)),
     ((943, 284, C), (947, 243), (960, 205), (980, 180), (1002, 171), (1025, 181), (1041, 208), (1048, 245), (1048, 284, C))),
    (((1182, 64, C), (1404, 64, C), (1404, 78, C), (1384, 82), (1370, 93), (1367, 112), (1367, 420), (1375, 442), (1412, 451, C), (1412, 463, C), (1184, 463, C),
      (1184, 451, C), (1212, 443), (1222, 424), (1224, 112), (1216, 92), (1200, 82), (1182, 78, C)),
     ((1262, 112), (1266, 92), (1282, 83), (1305, 83), (1321, 92), (1325, 112), (1325, 420), (1320, 440), (1306, 448), (1280, 448), (1266, 440), (1262, 420))),
    (((1587, 238, C), (1575, 238, C), (1562, 200), (1542, 177), (1519, 170), (1494, 180), (1466, 215), (1452, 265), (1448, 315), (1458, 370), (1480, 414),
      (1508, 440), (1534, 441), (1551, 426), (1556, 400), (1556, 348), (1548, 332), (1522, 323, C), (1522, 312, C), (1590, 317), (1612, 310, C), (1618, 325, C), (1601, 338),
      (1597, 360), (1595, 422, C), (1573, 448), (1545, 463), (1514, 465), (1480, 452), (1444, 415), (1418, 370), (1410, 310), (1418, 250), (1445, 200), (1480, 168),
      (1515, 156), (1550, 161), (1580, 175, C), (1586, 205)),),
    (((1773, 238, C), (1763, 238, C), (1752, 205), (1734, 180), (1711, 170), (1685, 174), (1666, 192), (1661, 216), (1672, 245), (1702, 272), (1746, 305), (1780, 343),
      (1795, 382), (1789, 417), (1766, 445), (1735, 462), (1700, 465), (1665, 456), (1640, 447, C), (1635, 415), (1635, 378, C), (1645, 378, C), (1660, 412), (1685, 440),
      (1710, 448), (1738, 440), (1755, 415), (1755, 385), (1740, 355), (1705, 325), (1665, 295), (1638, 255), (1632, 215), (1645, 182), (1672, 162), (1705, 156),
      (1740, 163), (1768, 175, C), (1773, 205)),),
)  # fmt: skip
WORD_W, WORD_H = (1799 - 58) / 50, (596 - 34) / 50  # millimetres of the print


def word(k, ink=INK):
    """k pixels a millimetre; the picture spans units x 58 to 1799, y 34 to 596."""
    ss = 4
    q = k * ss / 50
    im = art.Image.new("L", (round(WORD_W * k) * ss, round(WORD_H * k) * ss), 0)
    d = art.ImageDraw.Draw(im)
    for glyph in WORD:
        for i, pts in enumerate(glyph):
            seg = [math.dist(p[:2], pts[j - 1][:2]) for j, p in enumerate(pts)]  # a long straight next to a small arc: no overshoot
            seg.append(seg[0])
            sharp = [j for j, p in enumerate(pts) if len(p) > 2 or max(seg[j], seg[j + 1]) > 4 * min(seg[j], seg[j + 1])]
            d.polygon([((x - 58) * q, (y - 34) * q) for x, y in smooth([p[:2] for p in pts], sharp, 6)], fill=0 if i else 255)
    out = art.Image.new("RGBA", (im.width // ss, im.height // ss), (*ink, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def pressed(draw, w, h, k=16, raised=False, dark=(84, 76, 62), light=(255, 251, 238), deep=0.13, fill=26):
    """Lettering moulded in the case's own colour: only its lit and its shaded edges show."""
    ss = 3
    size = (round(w * k) * ss, round(h * k) * ss)
    mask = art.Image.new("L", size, 0)
    draw(art.ImageDraw.Draw(mask), k * ss)
    off = max(1, round(deep * k * ss))
    ch = art.Image.new("L", size, 0)
    up, down = ch.copy(), ch.copy()
    up.paste(mask, (-off // 2, -off))
    down.paste(mask, (off // 2, off))
    if raised:
        up, down = down, up
    from PIL import ImageChops

    lit, shade = ImageChops.subtract(down, mask), ImageChops.subtract(mask, down)
    face_ = mask.point(lambda v: v * fill // 255)
    out = art.Image.new("RGBA", size, (*dark, 0))
    a = ImageChops.lighter(face_, shade.point(lambda v: v * 190 // 255))
    out.putalpha(a)
    hi = art.Image.new("RGBA", size, (*light, 0))
    hi.putalpha(lit.point(lambda v: v * 150 // 255))
    del up
    return art.Image.alpha_composite(out, hi).resize((size[0] // ss, size[1] // ss), art.Image.LANCZOS)


# --- moulded pictograms: line drawings in a unit square, drawn with mm-wide strokes ---------------


def pen(d, q, s, w):
    """Helpers in units of the icon size s (mm); q = pixels a mm; margin 0.6 mm."""

    def p(x, y):
        return ((0.6 + x * s) * q, (0.6 + y * s) * q)

    wd = max(1, round(w * q))

    def ln(*pts, ink=255):
        d.line([p(*a) for a in pts], fill=ink, width=wd, joint="curve")

    def bx(x0, y0, x1, y1, r=0.05, fill=None):
        d.rounded_rectangle((*p(x0, y0), *p(x1, y1)), radius=r * s * q, outline=255, width=wd, fill=fill)

    def el(cx, cy, r, fill=None):
        d.ellipse((*p(cx - r, cy - r), *p(cx + r, cy + r)), outline=255, width=wd, fill=fill)

    def pg(*pts):
        d.polygon([p(*a) for a in pts], fill=255)

    return ln, bx, el, pg


def draw_icon(kind, ln, bx, el, pg, solid=False):
    if kind == "phones":
        arc = [(0.5 + 0.36 * math.cos(math.radians(a)), 0.46 - 0.36 * math.sin(math.radians(a))) for a in range(-35, 216, 10)]
        ln(*arc)
        bx(0.68, 0.6, 0.84, 0.98, 0.04)
        bx(0.16, 0.6, 0.32, 0.98, 0.04)
    elif kind == "phone":
        ln((0.02, 0.12), (0.1, 0.4), (0.3, 0.72), (0.62, 0.98), (0.8, 0.98), (0.86, 0.86), (0.66, 0.72), (0.52, 0.78), (0.3, 0.5), (0.24, 0.32), (0.32, 0.2), (0.2, 0.02), (0.02, 0.12))
        for i in range(4):
            x, y = 0.44 + i * 0.15, 0.36 - i * 0.08
            ln((x, y), (x + 0.07, y - 0.12))
            ln((x, y), (x + 0.13, y - 0.07))
    elif kind == "printer":
        ln((0.2, 0.62), (0.1, 0.06), (0.72, 0.06), (0.8, 0.62))
        for i in range(3):
            ln((0.26 + 0.02 * i, 0.2 + 0.13 * i), (0.6 - 0.1 * (i == 2), 0.2 + 0.13 * i))
        bx(0.04, 0.62, 0.96, 0.92, 0.08)
        ln((0.96, 0.8), (1.0, 0.72))
    elif kind == "stick":
        bx(0.08, 0.54, 0.92, 0.96, 0.03, 255)
        pg((0.5, 0.5), (0.62, 0.52), (0.74, 0.14), (0.86, 0.08), (0.78, 0.0), (0.6, 0.12), (0.62, 0.3))
    elif kind == "disk":
        bx(0.04, 0.04, 0.96, 0.96, 0.04, 255 if solid else None)
        el(0.5, 0.42, 0.09, 255)
        ln((0.5, 0.42), (0.5, 0.88))
    elif kind in ("rgb", "mono"):
        bx(0.13, 0.19, 0.87, 0.81, 0.15)
        ln((0.02, 0.2), (0.02, 0.8))
        ln((0.98, 0.2), (0.98, 0.8))
        if kind == "rgb":
            el(0.5, 0.38, 0.1)
            el(0.38, 0.62, 0.075, 255)
            el(0.62, 0.62, 0.075, 255)
    elif kind == "adb":
        ln((0.06, 0.1), (0.36, 0.14), (0.46, 0.22), (0.46, 0.36))
        ln((0.46, 0.46), (0.6, 0.46), (0.66, 0.54), (0.98, 0.5))
        ln((0.98, 0.5), (0.9, 0.62))
        ln((0.06, 0.74), (0.34, 0.74), (0.44, 0.82), (0.44, 0.96))
    elif kind == "chain":
        for y in (0.0, 0.35, 0.7):  # three links on end
            bx(0.32, y, 0.68, y + 0.3, 0.12)
        for y in (0.22, 0.57):
            ln((0.5, y), (0.5, y + 0.21))
    elif kind == "chain2":  # the monitor's links lie across
        for a, b in ((0.1, 0.56), (0.48, 0.16)):
            ln((a, b + 0.18), (a + 0.18, b), (a + 0.34, b + 0.06), (a + 0.3, b + 0.2), (a + 0.14, b + 0.3), (a, b + 0.18))
    elif kind == "power":
        bx(0.02, 0.02, 0.98, 0.98, 0.03)
        el(0.5, 0.5, 0.28)
        ln((0.5, 0.34), (0.5, 0.66))
    elif kind == "sun":
        bx(0.02, 0.02, 0.98, 0.98, 0.03)
        el(0.5, 0.5, 0.17)
        for i in range(8):
            c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
            ln((0.5 + 0.25 * c, 0.5 + 0.25 * s), (0.5 + 0.34 * c, 0.5 + 0.34 * s))
    elif kind == "contrast":
        bx(0.02, 0.02, 0.98, 0.98, 0.03)
        el(0.5, 0.5, 0.28)
        ln((0.5, 0.23), (0.5, 0.77))
        pg(*[(0.5 + 0.38 * math.sin(i * math.pi / 14), 0.5 - 0.38 * math.cos(i * math.pi / 14)) for i in range(15)])
    elif kind in ("vsize", "vhold", "hhold"):
        bx(0.02, 0.1, 0.98, 0.9, 0.1)
        bx(0.16, 0.24, 0.84, 0.76, 0.12)
        if kind == "vsize":
            ln((0.5, 0.3), (0.5, 0.7))
            ln((0.42, 0.4), (0.5, 0.3), (0.58, 0.4))
            ln((0.42, 0.6), (0.5, 0.7), (0.58, 0.6))
        elif kind == "vhold":
            ln((0.5, 0.3), (0.5, 0.7))
            ln((0.4, 0.42), (0.5, 0.3))
        else:
            ln(*[(0.24 + 0.52 * i / 12, 0.5 + 0.06 * math.sin(i * 1.57)) for i in range(13)])
    elif kind == "wave":
        ln(*[(i / 20, 0.5 - 0.17 * math.sin(i / 20 * 6.283)) for i in range(21)])
    elif kind == "bar":
        ln((0.5, 0.05), (0.5, 0.95))
    elif kind == "ring":
        el(0.5, 0.5, 0.46)
    elif kind == "tri":
        ln((0.1, 0.5), (0.86, 0.08), (0.86, 0.92), (0.1, 0.5), (0.4, 0.33))


def icon(kind, s, w=0.32, k=18, deep=0.13, solid=False, fill=26):
    return pressed(lambda d, q: draw_icon(kind, *pen(d, q, s, w), solid), s + 1.2, s + 1.2, k, deep=deep, fill=fill)


STRIPES = ((362, "#1c7d22"), (487, "#dda00c"), (590, "#d4600a"), (712, "#bb2020"), (815, "#641c74"), (1000, "#0c5da2"))


def rainbow(n=320):
    """Six deep colours lying in a sunk outline: its upper left edge is in shade, its lower right edge catches the light."""
    from PIL import ImageChops, ImageFilter

    im = art.Image.new("RGBA", (n, n), (120, 112, 96, 0))
    m = apple_mask(n)
    grow = m.filter(ImageFilter.MaxFilter(round(n * 0.028) | 1))
    s = round(n * 0.012)
    rim = ImageChops.subtract(grow, m)
    lit = ImageChops.subtract(grow, ImageChops.offset(grow, -s, -s))
    y, paint = 0, art.Image.new("RGB", (n, n))
    d = art.ImageDraw.Draw(paint)
    for y1, col in STRIPES:
        d.rectangle((0, y, n, y1 * n / 1000), fill=col)
        y = y1 * n / 1000
    im.paste((74, 66, 54, 255), (0, 0), rim)
    im.paste((250, 246, 234, 255), (0, 0), ImageChops.multiply(rim, lit))
    im.paste(paint, (0, 0), m)
    return im


#        inside width of the shell, contacts in the long row
DFACE = {9: (15.9, 5), 15: (24.2, 8), 19: (29.7, 10)}


def dsub_face(pins, w, row, k=15):
    """Mating face of a female D-sub: dark insulator, each contact a black hole in a paler ring."""
    h, ss = 7.0, 3
    q = k * ss
    im = art.Image.new("RGBA", (round(w * q), round(h * q)), (58, 59, 64, 0))
    d = art.ImageDraw.Draw(im)
    lean = h * math.tan(math.radians(10))
    d.polygon([(0, 0), (w * q, 0), ((w - lean) * q, h * q), (lean * q, h * q)], fill=(58, 59, 64, 255))
    for n, z in ((row, 1.42), (pins - row, -1.42)):
        for i in range(n):
            x, y = w / 2 + (i - (n - 1) / 2) * 2.77, h / 2 - z
            for r, c in ((1.02, (112, 113, 118, 255)), (0.72, (6, 6, 7, 255))):
                d.ellipse([v * q for v in (x - r, y - r, x + r, y + r)], fill=c)
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def sunk_apple(s, k=16):
    """Apple outline pressed into plastic: the mouse, the video plug, the rating marks."""

    def draw(d, q):
        m = apple_mask(round(s * q))
        from PIL import ImageChops, ImageFilter

        e = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(max(3, round(0.42 * q) | 1))))
        d._image.paste(e, (round(0.6 * q), round(0.6 * q)))

    return pressed(draw, s + 1.2, s + 1.2, k)


def printed(kind, px, ink):
    ss = 3
    im = art.Image.new("L", (px * ss, px * ss), 0)
    q = px * ss / 11.2
    draw_icon(kind, *pen(art.ImageDraw.Draw(im), q, 10, 1.0))
    out = art.Image.new("RGBA", (px, px), (*ink, 0))
    out.putalpha(im.resize((px, px), art.Image.LANCZOS))
    return out


# --- labels --------------------------------------------------------------------------------------


class Label:
    """Paper label, w x h mm, k pixels a mm. Text: baseline y, cap height h, optional exact width."""

    def __init__(self, w, h, k, bg=(214, 212, 208), ink=GREYINK):
        self.ss, self.k, self.ink = 2, k * 2, ink
        self.im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, x, y, s, h, w=None, font=NARROW, ink=None):
        k = self.k
        f = art.font(font, h / 0.72 * k)
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
        im = art.Image.new("L", (max(1, x1 - x0), max(1, y1 - y0)), 0)
        art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
        if w:
            im = im.resize((max(1, round(w * k)), im.height), art.Image.LANCZOS)
        self.im.paste(ink or self.ink, (round(x * k), round(y * k + y0)), im)

    def apple(self, x, y, s):
        n = round(s * self.k)
        self.im.paste(self.ink, (round(x * self.k), round(y * self.k)), apple_mask(n))

    def box(self, x0, y0, x1, y1, w=0.25, fill=None):
        self.d.rectangle([v * self.k for v in (x0, y0, x1, y1)], outline=self.ink, width=max(1, round(w * self.k)), fill=fill)

    def ul(self, cx, cy, r):
        k = self.k
        self.d.ellipse(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), outline=self.ink, width=round(0.3 * k))
        self.text(cx - 0.55 * r, cy + 0.2 * r, "U", 0.85 * r, font="Nimbus Sans")
        self.text(cx + 0.02 * r, cy + 0.55 * r, "L", 0.85 * r, font="Nimbus Sans")

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS).convert("RGBA")


def label_iigs():
    """Under the computer, 128.5 x 67 mm. The number and its barcode are left out."""
    a = Label(128.5, 67, 8)
    a.apple(10.6, 6.6, 10.6)
    w = word(8 * 2 * 0.555, GREYINK)
    a.im.paste(w, (round(26.2 * a.k), round(7.6 * a.k)), w)
    a.text(45.6, 10.2, "TM", 1.0, font="Nimbus Sans")
    a.text(26.4, 18.4, "Apple Computer, Inc.", 1.75, 20, SERIF)
    a.text(26.4, 21.0, "Cupertino, California", 1.75, 18.4, SERIF)
    a.text(26.4, 29.8, "Model No. A2S6000", 1.6, 18.6)
    a.text(26.4, 35.2, "Serial No.", 1.6, 9)
    a.ul(94.2, 18.6, 4.1)
    a.text(90.2, 25.2, "126Z", 1.6)
    a.text(101.8, 17.0, "Listed Office", 1.6, 11)
    a.text(101.8, 19.6, "Equipment", 1.6, 9.2)
    for i, s in enumerate(("120V ~", "50\u201360 Hz", "1 Amp")):
        a.text(101.8, 28.6 + i * 2.4, s, 1.6)
    a.box(91, 40.6, 124.2, 47.6)
    a.text(92, 43.6, "FCC ID: BCG6DSA2S6000", 1.9, 31.2, NBOLD)
    a.text(92, 46.6, "Made in Singapore.", 1.9, 22.6, NBOLD)
    for i, s in enumerate(("Certified to comply with Class B limits,", "Part 15 of FCC Rules. See instructions", "if interference to radio reception", "is suspected.")):
        a.text(91.4, 52.4 + i * 2.45, s, 1.5, (33.4, 33.2, 28, 11)[i])
    a.text(9.2, 64.4, "ZC", 1.5)
    for i, s in enumerate(("\u00a9 1987 Apple Computer, Inc.", "Apple and the Apple logo are registered trademarks of Apple Computer, Inc.", "Apple IIGS is a trademark of Apple Computer, Inc.")):
        a.text(26.6, 62.2 + i * 1.95, s, 1.25, (20.4, 53.4, 34.4)[i])
    a.text(117, 65, "825-1267-B", 1.4)
    return a.done()


def lid_slots(k=1.3):
    """Rows of round-ended slots in the metal shield under the lid, 262 x 152 mm."""
    ss = 3
    q = k * ss
    im = art.Image.new("RGBA", (round(262 * q), round(152 * q)), (14, 14, 14, 0))
    d = art.ImageDraw.Draw(im)
    for i in range(26):
        for j in range(10):
            x, y = 131 + (i - 12.5) * 10, 8 + j * 15
            d.rounded_rectangle([v * q for v in (x - 2.2, y - 5.6, x + 2.2, y + 5.6)], 2.2 * q, fill=(14, 14, 14, 255))
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def prints(put, k=20):
    """Marks of the computer itself."""
    put("apple", rainbow())
    put("word", word(k))
    put("lid_slots", lid_slots())
    for name, s, w in (("phones", 6, 0.55), ("phone", 6, 0.4), ("printer", 6.6, 0.4), ("stick", 5.6, 0.4), ("disk", 6, 0.4), ("rgb", 8.6, 0.42), ("mono", 8.6, 0.42),
                       ("adb", 5.8, 0.6), ("chain", 6.2, 0.5), ("wave", 6.4, 0.5), ("bar", 4.8, 0.5), ("ring", 5.0, 0.45)):  # fmt: skip
        put("i_" + name, icon(name, s, w * 1.2, fill=130 if name == "stick" else 215))
    for pins, (sw, row) in DFACE.items():
        put(f"dsub{pins}", dsub_face(pins, sw, row))
    for n in ("bar", "ring"):
        put("sw_" + n, printed(n, 64, (222, 222, 224)))
    put("label", label_iigs())


def swatches(put_raw, swatch=SWATCH):
    out = {}
    for n, c in swatch.items():
        r = put_raw(art.Image.new("RGB", (12, 12), c).convert("RGBA"))
        out[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    return out


__all__ = ["Label", "SWATCH", "apple_art", "icon", "label_iigs", "printed", "prints", "sunk_apple", "swatches", "word"]
