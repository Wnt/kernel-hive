"""Printed matter of the PalmPilot Professional (3Com version) and its cradle: Pillow only, no photo is used.
Everything is drawn in millimetres. The outlines were traced on photos squared up by the picture's own 160 x 160 dots;
the frame is the handheld's: x = 0 the middle of the case, y up from its lower end (palm.sources.md).
"""

import math
import os

import art

PPM = 34  # texture pixels a millimetre
SS = 3
INK = (78, 60, 50)  # the silkscreen's brown black
GROUND = "#93a887"
WHITE = (236, 236, 230)
LABEL = (62, 72, 74)
# plain small parts sample a flat patch of the atlas: fewer draws
SWATCH = {"void": "#050506", "gold": "#b98d3c", "steel": "#a9aaa8", "screw": "#26272a", "board": "#c9c6b4", "teal": "#239f8d", "tealdark": "#0f6d62",
          "wheel": "#17181a", "pale": "#c4c4bc", "cord": "#5c5d62", "inner": "#383b3f", "pin": "#8d6f33"}  # fmt: skip
STRIP = (-30.9, 25.2, 33.3, 49.3)  # the printed part of the glass: left, bottom, right, top
EDGE = 47.7  # above it the print has the colour of the LCD's border, over dots that carry no picture
BORDER = "#9ea486"


class Sheet:
    """A drawing in millimetres: x to the right and y up from the lower left corner x0, y0."""

    def __init__(self, x0, y0, x1, y1, ppm=PPM, bg=(0, 0, 0, 0)):
        self.x0, self.y1, self.k, self.ppm = x0, y1, ppm * SS, ppm
        self.size = (round((x1 - x0) * ppm), round((y1 - y0) * ppm))
        self.im = art.Image.new("RGBA", (self.size[0] * SS, self.size[1] * SS), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, x, y):
        return ((x - self.x0) * self.k, (self.y1 - y) * self.k)

    def poly(self, pts, ink, soft=0):
        """Closed outline; `soft` rounds of corner cutting make it a curve."""
        for _ in range(soft):
            out = []
            for a, b in zip(pts, [*pts[1:], pts[0]], strict=True):
                out += [
                    (a[0] * 0.8 + b[0] * 0.2, a[1] * 0.8 + b[1] * 0.2),
                    (a[0] * 0.2 + b[0] * 0.8, a[1] * 0.2 + b[1] * 0.8),
                ]
            pts = out
        self.d.polygon([self.p(*q) for q in pts], fill=ink)

    def line(self, pts, w, ink):
        q = [self.p(*a) for a in pts]
        self.d.line(q, fill=ink, width=round(w * self.k), joint="curve")
        r = w * self.k / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=ink)

    def disc(self, x, y, r, ink, ry=None):
        (a, b), (c, e) = self.p(x - r, y + (ry or r)), self.p(x + r, y - (ry or r))
        self.d.ellipse((a, b, c, e), fill=ink)

    def arc(self, x, y, r, a0, a1, w, ink, ry=None, turn=0.0, n=40):
        """Angles in degrees, counter-clockwise from the right."""
        ry, t = ry or r, math.radians(turn)
        pts = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            u, v = r * math.cos(a), ry * math.sin(a)
            pts.append((x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t)))
        self.line(pts, w, ink)

    def rect(self, x0, y0, x1, y1, r, fill=None, line=None, w=0.0):
        self.d.rounded_rectangle((*self.p(x0, y1), *self.p(x1, y0)), r * self.k, fill, line, round(w * self.k))

    def word(self, s, spec, x, y, h, ink, width=None, turn=0.0, middle=False, fat=0):
        """Text with capitals h high, its lower left corner (or its middle) at x, y; `width` stretches it to fit."""
        f = face(spec, 200)
        top = f.getbbox("H")
        k = h * self.k / (top[3] - top[1])
        x0, y0, x1, y1 = f.getbbox(s)
        im = art.Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0)
        art.ImageDraw.Draw(im).text((4 - x0, 4 - y0), s, font=f, fill=255, stroke_width=fat)
        kx = width * self.k / (x1 - x0) if width else k
        im = im.resize((max(1, round(im.width * kx)), max(1, round(im.height * k))), art.Image.LANCZOS)
        px, py = self.p(x, y)
        if middle:
            im = im.rotate(turn, art.Image.BICUBIC, expand=True)
            at = (round(px - im.width / 2), round(py - im.height / 2))
        else:
            at = (round(px - 4 * kx), round(py - (top[3] - y0 + 4) * k))
        self.im.paste(art.Image.new("RGBA", im.size, (*ink, 255)), at, im)

    def round_word(self, s, spec, x, y, r, a0, a1, h, ink):
        """Letters along the lower arc of a circle, tops toward its middle, first and last letter at a0 and a1."""
        f = face(spec, 200)
        adv = [f.getlength(c) for c in s]
        at = [sum(adv[:i]) + adv[i] / 2 for i in range(len(s))]
        for c, u in zip(s, at, strict=True):
            a = a0 + (a1 - a0) * (u - at[0]) / (at[-1] - at[0])
            self.word(
                c,
                spec,
                x + r * math.cos(math.radians(a)),
                y + r * math.sin(math.radians(a)),
                h,
                ink,
                turn=a - 270,
                middle=True,
            )

    def done(self):
        return self.im.resize(self.size, art.Image.LANCZOS)


def face(spec, px):
    if spec.endswith(".ttf"):
        return art.ImageFont.truetype(os.path.join(os.environ.get("HQ_FONTS", "."), spec), px)
    return art.font(spec, px)


def on(x0, y0, k):
    """Reader's pixels of a squared-up close-up (k a millimetre) to millimetres."""
    return lambda pts: [(x0 + x / k, y0 - y / k) for x, y in pts]


# --- the marks -------------------------------------------------------------


def palmpilot(s, x, y, h, ink):
    """The PalmPilot mark; x, y is the lower left corner of the P and h the height of the capitals."""
    s.word("Palm", "LeagueGothic.ttf", x, y, h, ink, 1.80 * h, fat=3)
    s.word("Pilot", "LeagueGothic.ttf", x + 2.10 * h, y, h, ink, 1.80 * h, fat=3)
    w = 0.075 * h
    s.line(
        [
            (x + 1.80 * h, y + 0.385 * h),
            (x + 1.985 * h, y + 0.385 * h),
            (x + 2.0 * h, y - 0.155 * h),
            (x + 3.9 * h, y - 0.155 * h),
        ],
        w,
        ink,
    )


def threecom(s, x, y, w, ink, under):
    """3Com: a white square with Com cut out of it and the 3 standing on its left; x, y the square's lower left corner."""
    k = w / 7.05
    s.rect(x, y, x + w, y + 7.25 * k, 0.18 * k, ink)
    s.word("Com", "Nimbus Sans:bold", x - 0.05 * k, y + 0.93 * k, 1.98 * k, under, 7.1 * k)
    s.word("3", "Nimbus Sans:bold", x - 1.93 * k, y + 0.75 * k, 2.35 * k, ink, 1.92 * k)


# --- silkscreen under the picture ------------------------------------------


def silkscreen():
    x0, y0, x1, y1 = STRIP
    s = Sheet(x0, y0, x1, y1, bg=GROUND)
    ink, paper = (*INK, 255), GROUND
    s.rect(x0 - 1, EDGE, x1 + 1, y1 + 1, 0, BORDER)
    s.rect(-17.15, 26.95, 20.42, 46.92, 0.6, None, ink, 0.22)
    s.poly([(4.45, 46.8), (5.75, 46.8), (5.08, 45.75)], ink)
    s.poly([(4.3, 27.05), (5.65, 27.05), (5.0, 28.15)], ink)
    for c, x, y, t, h in (("a", -16.1, 30.15, -16, 2.3), ("b", -14.6, 29.9, -38, 2.3), ("c", -13.45, 28.5, -58, 2.3)):
        s.word(c, "EBGaramond.ttf", x, y, h, INK, turn=t, middle=True)
    for c, x, y, t in (("1", 16.85, 28.35, 62), ("2", 17.85, 29.4, 46), ("3", 18.95, 30.45, 30)):
        s.word(c, "EBGaramond.ttf", x, y, 1.75, INK, turn=t, middle=True)
    s.disc(-15.9, 28.3, 0.47, ink)
    s.disc(19.13, 28.2, 0.5, ink)
    a, b = on(-31, 49, 44), on(20 - 661 / 44, 49, 44)
    # Applications: the turning arrow
    s.disc(-23.45, 43.55, 3.48, ink)
    s.poly(a([(282, 120), (340, 124), (396, 146), (445, 180), (441, 232), (420, 280), (380, 322), (377, 285), (371, 243), (352, 238), (322, 256), (296, 290),
              (276, 330), (268, 361), (238, 338), (205, 297), (192, 256), (212, 226), (248, 196), (290, 170), (330, 158), (306, 140)]), paper, 1)  # fmt: skip
    s.round_word("APPLICATIONS", "Nimbus Sans:bold", -23.4, 43.45, 5.0, 197, 339, 1.08, INK)
    # Menu: a menu bar with its list
    s.disc(-23.95, 32.15, 3.5, ink)
    s.poly(
        a(
            [
                (177, 696),
                (215, 674),
                (275, 649),
                (340, 632),
                (400, 624),
                (430, 642),
                (446, 671),
                (400, 667),
                (340, 676),
                (282, 700),
                (222, 742),
            ]
        ),
        paper,
    )
    s.poly(a([(203, 704), (240, 681), (277, 665), (290, 689), (252, 706), (223, 722)]), ink)
    s.poly(a([(243, 741), (300, 713), (372, 695), (398, 735), (413, 780), (360, 812), (299, 841), (270, 790)]), paper)
    for q in ([(280, 749), (312, 731)], [(289, 778), (340, 756)], [(303, 808), (347, 792)]):
        s.line(a(q), 0.19, ink)
    for q in ([(348, 716), (357, 712)], [(366, 744), (375, 740)], [(384, 775), (393, 771)]):
        s.line(a(q), 0.22, ink)
    s.round_word("MENU", "Nimbus Sans:bold", -23.95, 32.15, 4.85, 253, 287, 0.98, INK)
    # Calculator: four keys
    s.disc(26.1, 43.4, 3.55, ink)
    for q in ([(806, 187), (850, 159), (897, 137), (922, 170), (949, 212), (905, 235), (864, 263), (838, 222)],
              [(904, 131), (945, 116), (990, 110), (1014, 143), (1029, 178), (990, 191), (961, 205), (936, 166)],
              [(980, 233), (1015, 215), (1045, 203), (1055, 238), (1053, 270), (1032, 305), (1004, 331), (995, 282)],
              [(882, 273), (930, 252), (971, 240), (987, 285), (991, 340), (950, 355), (906, 369), (896, 322)]):  # fmt: skip
        s.poly(b(q), paper)
    for q in ([(856, 213), (905, 189)], [(869, 179), (893, 223)], [(947, 165), (999, 148)], [(1006, 263), (1037, 241)], [(1011, 291), (1042, 268)],
              [(908, 291), (969, 345)], [(955, 271), (926, 345)], [(953, 132), (959, 130)], [(985, 176), (991, 174)]):  # fmt: skip
        s.line(b(q), 0.2, ink)
    s.round_word("CALCULATOR", "Nimbus Sans:bold", 26.1, 43.4, 5.0, 204, 336, 1.08, INK)
    # Find: a magnifying glass
    s.disc(26.12, 32.15, 3.55, ink)
    x, y = b([(966, 700)])[0]
    s.poly([(x + 1.62 * math.cos(i / 20 * math.pi), y + 1.72 * math.sin(i / 20 * math.pi)) for i in range(40)], paper)
    s.poly(b([(884, 753), (911, 762), (876, 808), (834, 848), (822, 836), (846, 792)]), paper, 1)
    x, y = b([(960, 690)])[0]
    s.arc(x, y, 1.42, 212, 352, 0.17, ink, 1.36)
    s.arc(x, y, 0.98, 95, 200, 0.2, ink, 0.86, 25)
    s.round_word("FIND", "Nimbus Sans:bold", 26.12, 32.15, 4.85, 255, 284, 0.98, INK)
    return s.done()


# --- buttons ---------------------------------------------------------------


def button(name):
    s = Sheet(-4.1, -4.1, 4.1, 4.1, 36)
    w = (*WHITE, 255)
    hole = (0, 0, 0, 0)
    a = {"memo": None, "date": on(-303 / 60, 350 / 60, 60), "phone": on(-1135 / 60, 350 / 60, 60), "todo": on(-300 / 60, 1055 / 60, 60),
         "sync": on(-757 / 58, 378 / 58, 58)}[name]  # fmt: skip
    if name == "date":
        for q in ([(104, 270), (180, 210), (250, 171), (325, 155), (355, 190), (300, 212), (228, 246), (145, 315)], [(150, 344), (170, 310), (205, 293), (218, 326)],
                  [(212, 280), (292, 243), (316, 292), (264, 333), (229, 330)], [(302, 235), (374, 207), (399, 256), (336, 286)], [(282, 336), (325, 308), (359, 368), (328, 386)],
                  [(345, 300), (412, 272), (431, 318), (381, 354)], [(387, 378), (440, 342), (457, 390), (408, 438)], [(340, 405), (372, 388), (387, 455), (350, 479)]):  # fmt: skip
            s.poly(a(q), w)
        s.disc(*a([(230, 445)])[0], 1.72, w)
        s.line(a([(178, 435), (232, 447), (241, 381)]), 0.2, hole)
    elif name == "phone":
        s.poly(
            a(
                [
                    (966, 225),
                    (990, 203),
                    (1025, 234),
                    (1048, 290),
                    (1080, 340),
                    (1130, 395),
                    (1185, 450),
                    (1196, 488),
                    (1145, 478),
                    (1085, 440),
                    (1030, 386),
                    (990, 320),
                ]
            ),
            w,
            2,
        )
        s.poly(a([(998, 194), (1025, 176), (1062, 205), (1083, 248), (1064, 270), (1040, 243)]), w, 2)
        s.poly(a([(1118, 366), (1150, 347), (1190, 370), (1211, 412), (1195, 439), (1160, 406)]), w, 2)
        s.line(a([(1172, 478), (1196, 484), (1214, 463), (1212, 490), (1217, 514), (1240, 504), (1262, 500)]), 0.42, w)
    elif name == "todo":
        s.poly(
            a(
                [
                    (118, 965),
                    (200, 910),
                    (280, 872),
                    (360, 855),
                    (410, 910),
                    (455, 990),
                    (490, 1100),
                    (440, 1150),
                    (340, 1210),
                    (230, 1253),
                    (240, 1200),
                    (215, 1110),
                    (170, 1025),
                ]
            ),
            w,
        )
        for q in (
            [(200, 979), (236, 995), (262, 921)],
            [(296, 958), (365, 932)],
            [(336, 1035), (405, 1003)],
            [(376, 1125), (436, 1086)],
        ):
            s.line(a(q), 0.23, hole)
        for x, y, r in ((273, 1058, 30), (303, 1155, 28)):
            t = math.radians(-20)
            q = [
                (x + r * (u * math.cos(t) - v * math.sin(t)), y + r * (u * math.sin(t) + v * math.cos(t)))
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))
            ]
            s.line(a(q), 0.25, hole)
    elif name == "memo":
        # a sheet torn off along its top, three lines and a pencil; drawn level, then turned as on the button
        c, t = (480, 1007), math.radians(28)

        def a(pts):
            q = [((x - c[0]) / 68, (c[1] - y) / 68) for x, y in pts]
            return [(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) for x, y in q]

        s.poly(a([(350, 1180), (366, 1080), (370, 980), (362, 900), (347, 850), (358, 818), (390, 804), (424, 822), (436, 806), (465, 800), (497, 820), (512, 804),
                  (545, 804), (567, 830), (564, 870), (572, 920), (578, 966), (655, 924), (686, 934), (698, 974), (682, 1004), (578, 1073), (570, 1130), (556, 1170)]), w, 1)  # fmt: skip
        for x in (388, 445, 506):
            s.line(a([(x, 852), (x + 16, 842), (x + 40, 850), (x + 38, 864), (x + 20, 888)]), 0.17, hole)
        for q, k in (([(406, 948), (528, 945)], 0.27), ([(406, 1003), (522, 999)], 0.27), ([(412, 1062), (460, 1054)], 0.33), ([(650, 972), (545, 1040)], 0.26),
                     ([(545, 1040), (472, 1105)], 0.17)):  # fmt: skip
            s.line(a(q), k, hole)
    else:
        rim = [
            (757 + 153 * math.cos(math.radians(t)), 378 - 156 * math.sin(math.radians(t))) for t in range(-84, 70, 9)
        ]
        inner = [
            (748 + 124 * math.cos(math.radians(t)), 388 - 128 * math.sin(math.radians(t))) for t in range(38, -72, -9)
        ]
        q = [*rim, (762, 276), (728, 275), (728, 355), (812, 355), (812, 328), *inner]
        s.poly(a(q), w)
        s.poly([(-x, -y) for x, y in a(q)], w)
    return s.done()


# --- rear label, battery cover ---------------------------------------------


def label():
    """The label in its recess, seen from behind: x from the left as one looks at the back. No serial number: the bars are made up."""
    s = Sheet(-6.4, 48.05, 35.25, 66.7, bg=(*LABEL, 255))
    w = (*WHITE, 255)
    s.rect(-6.4, 60.35, 35.25, 66.7, 0.1, w)
    x, n = -0.9, 7
    while x < 28.5:
        n = (n * 73 + 41) % 251
        t = (0.17, 0.17, 0.34, 0.17, 0.42)[n % 5]
        s.rect(x, 63.1, x + t, 65.85, 0.01, (20, 20, 20, 255))
        x += t + (0.19, 0.34, 0.19, 0.44)[n // 5 % 4]
    threecom(s, -3.65, 53.75, 6.2, WHITE, LABEL)
    palmpilot(s, 7.1, 57.45, 2.42, WHITE)
    s.word("PROFESSIONAL", "Nimbus Sans Narrow:bold", 17.45, 57.4, 1.78, WHITE, 14.4)
    s.word("MADE IN USA", "Nimbus Sans:bold", 7.1, 55.2, 1.5, WHITE, 14.3)
    # VCCI: a V, two nested C and an I
    s.line([(-5.35, 52.1), (-4.55, 49.6), (-2.95, 52.35)], 0.5, w)
    s.arc(-0.65, 51.0, 1.75, 62, 298, 0.5, w)
    s.arc(-0.35, 51.0, 0.75, 55, 305, 0.45, w)
    s.line([(1.15, 49.8), (1.15, 52.2)], 0.5, w)
    # CE
    for cx in (4.35, 8.1):
        s.arc(cx, 51.45, 2.05, 97, 263, 0.55, w)
    s.line([(6.4, 51.45), (7.95, 51.45)], 0.55, w)
    # FCC
    s.line([(10.3, 49.6), (10.3, 53.45), (12.9, 53.45)], 0.62, w)
    s.line([(10.3, 51.6), (12.0, 51.6)], 0.6, w)
    s.arc(14.9, 51.5, 2.05, 45, 315, 0.55, w)
    s.arc(15.0, 51.5, 1.0, 45, 315, 0.5, w)
    s.word("RESET", "Nimbus Sans:bold", 17.9, 50.05, 1.25, WHITE, 5.9)
    return s.done()


def sticker():
    """The warning inside the battery cover."""
    s = Sheet(0, 0, 36, 15.4, 22)
    s.rect(0, 0, 36, 15.4, 2.2, (178, 40, 26, 255))
    for i, t in enumerate(
        ("IMPORTANT:", "Device may lose data if", "batteries are removed", "for more than a minute.")
    ):
        s.word(t, "Nimbus Sans Narrow:bold", 2.6, 11.5 - 3.25 * i, 2.0, WHITE)
    return s.done()


def single(draw, x0, y0, x1, y1, ppm=40):
    s = Sheet(x0, y0, x1, y1, ppm)
    draw(s)
    return s.done()


def dsub():
    """Mating face of the DE-9 socket: five holes over four. See-through: the dark insert behind it has the shape of the D."""
    s = Sheet(-8.6, -4.2, 8.6, 4.2, 30)
    for n, y in ((5, 1.42), (4, -1.42)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2.74
            s.disc(x, y, 0.72, (52, 52, 54, 255))
            s.disc(x, y, 0.5, (0, 0, 0, 255))
    return s.done()


def cells():
    """Marks on the floor of the battery compartment: one outline a cell, with its plus end."""
    s = Sheet(0, 0, 40, 21, 16)
    k = (24, 25, 27, 255)
    for y in (3.0, 13.4):
        s.rect(9, y, 31, y + 4.8, 0.6, None, k, 0.16)
        x = 4.4 if y > 10 else 33.8  # the cells lie opposite ways: the upper one has its plus end at the springs
        s.rect(x, y + 1.2, x + 1.8, y + 3.6, 0.3, None, k, 0.16)
    return s.done()


def artwork(a):
    under = (46, 48, 52)
    pics = {
        "silk": silkscreen(), "label": label(), "sticker": sticker(), "dsub": dsub(), "cells": cells(),
        "logo": single(lambda s: palmpilot(s, 0.2, 1.0, 4.1, WHITE), 0, 0, 16.4, 5.4),
        "threecom": single(lambda s: threecom(s, 2.1, 0.1, 6.7, WHITE, under), 0, 0, 9.0, 7.2),
        "threegrey": single(lambda s: threecom(s, 2.1, 0.1, 6.7, (128, 129, 132), under), 0, 0, 9.0, 7.2),
        **{n: button(n) for n in ("date", "phone", "todo", "memo", "sync")},
    }  # fmt: skip
    at = art.Atlas(3072, 2048)
    out = {"swatch": {}}
    for n, c in SWATCH.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, pic in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/palm_decals.png")
    return out
