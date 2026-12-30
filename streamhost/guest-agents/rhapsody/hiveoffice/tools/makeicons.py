#!/usr/bin/env python3
"""makeicons.py <hivepaint folder> <hivewrite folder>: draws the icons of both programs. Needs Pillow.
Each strip is one row of squares, in the order of the enums in the sources."""

import math
import sys

from PIL import Image, ImageDraw, ImageFont

K = 8  # drawn at eight times the size, then reduced
INK, BLUE, RED, GREEN = (28, 30, 40), (46, 74, 168), (200, 40, 40), (30, 136, 66)
AMBER, STEEL, WHITE, WOOD = (240, 170, 30), (176, 184, 200), (255, 255, 255), (226, 176, 100)
GROUND = (216, 218, 225)  # a button's colour: soft edges are mixed with it


class Strip:
    def __init__(self, side):
        self.side, self.icons = side, []

    def new(self):
        im = Image.new("RGBA", (self.side * K, self.side * K), (0, 0, 0, 0))
        self.icons.append(im)
        d = ImageDraw.Draw(im)

        def pen(kind, points, colour=INK, width=1.6, fill=None):
            p = [(x * K, y * K) for x, y in points]
            if kind == "line":
                d.line(p, fill=colour, width=int(width * K), joint="curve")
                r = width * K / 2
                for x, y in (p[0], p[-1]):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=colour)
            elif kind == "poly":
                if fill:
                    d.polygon(p, fill=fill)
                if width:
                    d.line(p + p[:2], fill=colour, width=int(width * K), joint="curve")
            else:
                getattr(d, kind)(p[0] + p[1], fill=fill, outline=colour if width else None, width=int(width * K))

        return pen

    def text(self, s, size, colour=INK, font="Bold", dy=0.0, slant=0.0):
        self.new()
        im = self.icons[-1]
        f = ImageFont.truetype("fontit/Besley-Black.ttf" if font == "Bold" else "fontit/EBGaramond-BoldItalic.ttf", size * K)
        ImageDraw.Draw(im).text((self.side * K / 2, (self.side / 2 + dy) * K), s, font=f, fill=colour, anchor="mm")

    def save(self, name):
        out = Image.new("RGBA", (self.side * len(self.icons), self.side), (0, 0, 0, 0))
        for i, im in enumerate(self.icons):
            im = im.resize((self.side, self.side), Image.BOX)
            for y in range(self.side):
                for x in range(self.side):
                    r, g, b, a = im.getpixel((x, y))
                    if a > 24:
                        mix = tuple((c * a + q * (255 - a)) // 255 for c, q in zip((r, g, b), GROUND))
                        out.putpixel((i * self.side + x, y), mix + (255,))
        out.save(name)


def star(cx, cy, r, inner=0.4):
    return [(cx + (r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / 5),
             cy - (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / 5)) for i in range(10)]


def tools(name):
    s = Strip(22)
    p = s.new()  # select
    for i in range(3, 19, 4):
        for a, b in (((i, 4), (i + 2, 4)), ((i, 17), (i + 2, 17)), ((3, i + 1), (3, i + 2.5)), ((19, i + 1), (19, i + 2.5))):
            p("line", [a, b], INK, 1.3)
    p = s.new()  # lasso
    p("ellipse", [(3, 3), (19, 13)], BLUE, 1.8)
    p("line", [(7, 12), (6, 16), (9, 19)], BLUE, 1.8)
    p = s.new()  # eraser
    p("poly", [(3, 14), (12, 4), (19, 9), (10, 19)], INK, 1.2, (240, 150, 160))
    p("poly", [(3, 14), (7, 9.6), (14, 14.6), (10, 19)], INK, 1.2, WHITE)
    p = s.new()  # bucket
    p("poly", [(4, 11), (11, 4), (18, 11), (11, 18)], INK, 1.3, STEEL)
    p("poly", [(5.5, 11), (16.5, 11), (11, 17)], RED, 0, RED)
    p("line", [(11, 9), (9, 2.5)], INK, 1.3)
    p("ellipse", [(17, 13), (20.5, 19)], RED, 0, RED)
    p = s.new()  # picker
    p("line", [(4, 18), (12, 10)], INK, 3.6)
    p("line", [(4.6, 17.4), (12, 10)], (150, 210, 240), 1.6)
    p("line", [(10, 7.5), (14.5, 12)], INK, 2.6)
    p("line", [(13.5, 8.5), (17, 5)], INK, 5)
    p = s.new()  # magnifier
    p("line", [(13, 13), (18.5, 18.5)], WOOD, 3.6)
    p("ellipse", [(3, 3), (15, 15)], INK, 1.8, (208, 232, 250))
    p = s.new()  # pencil
    p("poly", [(4, 18), (5.5, 12.5), (15, 3), (19, 7), (9.5, 16.5)], INK, 1.2, AMBER)
    p("poly", [(4, 18), (5.5, 12.5), (9.5, 16.5)], INK, 1, (246, 220, 180))
    p("ellipse", [(3.4, 16.4), (5.6, 18.6)], INK, 0, INK)
    p = s.new()  # brush
    p("line", [(18, 3), (11, 11)], WOOD, 3)
    p("line", [(12, 10), (10, 12)], STEEL, 4)
    p("poly", [(11.5, 13), (9, 10.5), (5, 13), (3, 19), (9, 17.5)], BLUE, 0, BLUE)
    p = s.new()  # airbrush
    p("rectangle", [(10, 8), (17, 19)], INK, 1.2, GREEN)
    p("rectangle", [(11.6, 4.5), (15.4, 8)], INK, 1.2, STEEL)
    for x, y in ((8, 5), (5, 3), (5, 6), (2.5, 2), (2.5, 5), (2.5, 8), (5, 9)):
        p("ellipse", [(x - 0.9, y - 0.9), (x + 0.9, y + 0.9)], INK, 0, INK)
    s.text("A", 20, INK)
    p = s.new()
    p("line", [(4, 18), (18, 4)], INK, 2)
    p = s.new()
    p("line", [(3 + i * 0.8, 11 - 7 * math.sin(i * math.pi / 10)) for i in range(21)], INK, 2)
    p = s.new()
    p("rectangle", [(3, 5), (19, 17)], INK, 1.8, (150, 190, 240))
    p = s.new()
    s.icons[-1] = Image.new("RGBA", (22 * K, 22 * K), (0, 0, 0, 0))
    ImageDraw.Draw(s.icons[-1]).rounded_rectangle([3 * K, 5 * K, 19 * K, 17 * K], 4 * K, fill=(150, 190, 240), outline=INK, width=14)
    p = s.new()
    p("ellipse", [(2.5, 5), (19.5, 17)], INK, 1.8, (150, 190, 240))
    p = s.new()
    p("poly", [(11, 3), (19, 18), (3, 18)], INK, 1.8, (160, 220, 160))
    p = s.new()
    p("poly", [(11, 2), (19, 11), (11, 20), (3, 11)], INK, 1.8, (160, 220, 160))
    p = s.new()
    p("poly", star(11, 11.6, 9.5), INK, 1.4, (255, 214, 70))
    p = s.new()
    p("poly", [(2, 8), (11, 8), (11, 3), (20, 11), (11, 19), (11, 14), (2, 14)], INK, 1.5, (250, 180, 90))
    p = s.new()
    h = [(11 + 0.52 * 16 * math.sin(t) ** 3, 10.4 - 0.55 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
         for t in [i * math.pi / 30 for i in range(60)]]
    p("poly", h, INK, 1.4, (235, 80, 90))
    p = s.new()
    p("poly", [(6, 13), (5, 20), (12, 14)], INK, 1.5, WHITE)
    p("ellipse", [(2, 3), (20, 15)], INK, 1.5, WHITE)
    p("poly", [(7, 12.6), (6.4, 17.4), (11, 13.4)], WHITE, 0, WHITE)
    p = s.new()
    p("poly", [(4, 5), (12, 8), (18, 3), (17, 17), (6, 18)], INK, 1.7, (200, 170, 230))
    s.save(name)


def bar(name):
    s = Strip(18)
    page = [(4, 2), (11, 2), (14, 5), (14, 16), (4, 16)]
    p = s.new()  # 0 new
    p("poly", page, INK, 1.2, WHITE)
    p("line", [(11, 2.5), (11, 5), (14, 5)], INK, 1)
    p = s.new()  # 1 open
    p("poly", [(2, 4), (7, 4), (8.5, 6), (15, 6), (15, 15), (2, 15)], INK, 1.2, (240, 196, 90))
    p("poly", [(4.5, 8.5), (17, 8.5), (15, 15), (2, 15)], INK, 1.2, (255, 222, 130))
    p = s.new()  # 2 save
    p("rectangle", [(2.5, 2.5), (15.5, 15.5)], INK, 1.2, BLUE)
    p("rectangle", [(5, 2.6), (13, 7.5)], INK, 0.8, STEEL)
    p("rectangle", [(4.6, 9.4), (13.4, 15)], INK, 0.8, WHITE)
    p = s.new()  # 3 print
    p("rectangle", [(5, 1.6), (13, 8)], INK, 1.1, WHITE)
    p("rectangle", [(1.6, 7), (16.4, 13)], INK, 1.2, STEEL)
    p("rectangle", [(4.6, 11), (13.4, 16.4)], INK, 1.1, WHITE)
    p("line", [(6.5, 13.6), (11.5, 13.6)], BLUE, 1)
    for flip in (0, 1):  # 4 undo, 5 redo
        p = s.new()
        m = (lambda x: 18 - x) if flip else (lambda x: x)
        p("line", [(m(x), y) for x, y in ((5, 7), (11, 7), (14.5, 9.5), (14, 13), (10, 15))], BLUE, 2.2)
        p("poly", [(m(x), y) for x, y in ((1.6, 7), (7, 2.6), (7, 11.4))], BLUE, 0, BLUE)
    p = s.new()  # 6 cut
    p("line", [(6, 2), (11, 11)], INK, 1.8)
    p("line", [(12, 2), (7, 11)], INK, 1.8)
    p("ellipse", [(3, 10.4), (8, 15.6)], RED, 1.6)
    p("ellipse", [(10, 10.4), (15, 15.6)], RED, 1.6)
    p = s.new()  # 7 copy
    p("rectangle", [(2, 2), (10.5, 12)], INK, 1.2, WHITE)
    p("rectangle", [(7, 6), (15.5, 16)], INK, 1.2, WHITE)
    for y in (9, 11.3, 13.5):
        p("line", [(9.4, y), (13, y)], BLUE, 0.9)
    p = s.new()  # 8 paste
    p("rectangle", [(2.5, 3), (13, 16)], INK, 1.2, WOOD)
    p("rectangle", [(5, 1.6), (10.5, 4.6)], INK, 1, STEEL)
    p("rectangle", [(7, 7), (15.6, 16.4)], INK, 1.1, WHITE)
    for sign in "-+":  # 9 smaller, 10 larger
        p = s.new()
        p("line", [(11, 11), (15.6, 15.6)], WOOD, 3)
        p("ellipse", [(2, 2), (13, 13)], INK, 1.5, (208, 232, 250))
        p("line", [(5, 7.5), (10, 7.5)], INK, 1.5)
        if sign == "+":
            p("line", [(7.5, 5), (7.5, 10)], INK, 1.5)
    s.text("B", 15)  # 11
    s.text("I", 18, font="Italic")  # 12
    s.text("U", 13, dy=-1)  # 13
    ImageDraw.Draw(s.icons[-1]).rectangle([4 * K, 15 * K, 14 * K, 16.2 * K], fill=INK)
    for rows in ("left", "centre", "right", "both"):  # 14 to 17
        p = s.new()
        for i, n in enumerate((14, 9, 13, 8, 12)):
            n = 14 if rows == "both" else n
            x = {"left": 2, "centre": 9 - n / 2, "right": 16 - n, "both": 2}[rows]
            p("line", [(x + 0.5, 3 + 3 * i), (x + n - 0.5, 3 + 3 * i)], INK, 1.2)
    p = s.new()  # 18 bullets
    for y in (4, 9, 14):
        p("ellipse", [(1.6, y - 1.6), (4.8, y + 1.6)], BLUE, 0, BLUE)
        p("line", [(7.5, y), (16, y)], INK, 1.4)
    p = s.new()  # 19 picture
    p("rectangle", [(1.6, 3), (16.4, 15)], INK, 1.2, (160, 210, 250))
    p("poly", [(2.4, 14.2), (7, 7.5), (10.5, 12), (12.5, 10), (15.6, 14.2)], GREEN, 0, GREEN)
    p("ellipse", [(11, 4.6), (14, 7.6)], AMBER, 0, AMBER)
    s.text("A", 19, (232, 90, 30))  # 20 WordArt: a letter with its shadow
    im = s.icons.pop()
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shadow.paste(BLUE + (255,), (2 * K, K), im)
    s.icons.append(Image.alpha_composite(shadow, im))
    p = s.new()  # 21 a new page
    p("poly", [(4, 1.5), (14, 1.5), (14, 7), (4, 7)], INK, 1.1, WHITE)
    p("poly", [(4, 11), (14, 11), (14, 16.5), (4, 16.5)], INK, 1.1, WHITE)
    for x in (2, 6, 10, 14):
        p("line", [(x, 9), (x + 2, 9)], RED, 1.2)
    s.save(name)


def program(name, draw_it):
    s = Strip(48)
    draw_it(s.new())
    s.save(name)


def paint(p):
    p("ellipse", [(3, 10), (43, 44)], INK, 1.6, (222, 176, 112))
    p("ellipse", [(25, 31), (34, 39)], INK, 1.4, GROUND)
    for x, y, c in ((9, 24, RED), (14, 14.5, AMBER), (24, 12.5, GREEN), (10, 33, BLUE), (33, 17, (150, 60, 170))):
        p("ellipse", [(x, y), (x + 8, y + 7)], INK, 0.8, c)
    p("line", [(45, 3), (29, 22)], INK, 5)
    p("line", [(45, 3), (29, 22)], (200, 60, 50), 3)
    p("line", [(29, 22), (26, 25.6)], STEEL, 6)
    p("poly", [(28, 27), (24, 23.4), (19, 27), (16, 35), (24, 32)], INK, 1, BLUE)


def write(p):
    p("poly", [(8, 5), (32, 5), (40, 13), (40, 46), (8, 46)], (90, 94, 108), 0, (120, 124, 138))
    p("poly", [(5, 2), (29, 2), (37, 10), (37, 43), (5, 43)], INK, 1.5, WHITE)
    p("poly", [(29, 2), (29, 10), (37, 10)], INK, 1.2, STEEL)
    p("line", [(9, 23), (13, 8), (17, 18), (21, 8), (25, 23)], (150, 60, 30), 5)
    p("line", [(8, 22), (12, 7), (16, 17), (20, 7), (24, 22)], (250, 150, 40), 4)
    for y in (28, 32, 36):
        p("line", [(10, y), (32 if y < 36 else 22, y)], BLUE, 1.5)
    p("poly", [(27, 42), (29, 35), (43, 19), (47, 23), (33, 39)], INK, 1.3, AMBER)
    p("poly", [(27, 42), (29, 35), (33, 39)], INK, 1, (246, 220, 180))


tools(sys.argv[1] + "/Tools.tiff")
bar(sys.argv[1] + "/Bar.tiff")
bar(sys.argv[2] + "/Bar.tiff")
program(sys.argv[1] + "/HivePaint.tiff", paint)
program(sys.argv[2] + "/HiveWrite.tiff", write)
cross = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for i in range(15):
    if abs(i - 7) > 1:
        for a in (6, 7, 8):
            c = (0, 0, 0, 255) if a == 7 else (255, 255, 255, 255)
            cross.putpixel((i, a), c)
            cross.putpixel((a, i), c)
cross.save(sys.argv[1] + "/Cross.tiff")
