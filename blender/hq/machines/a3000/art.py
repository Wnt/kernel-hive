"""Printed matter of the Amiga 3000 desk set, drawn with Pillow: badges, labels, port legends, connector
faces, key legends.

The words Commodore, AMIGA and 3000 are traced off the badge (marks.py), the C= emblem off the keyboard's label.
Fonts, SIL OFL from github.com/google/fonts, looked up in $HQ_FONTS: EB Garamond italic (the A of the Amiga keys) and
Michroma (1950); Nimbus Sans for the rest. No serial numbers: their places are left blank, bar codes are invented.
"""

import math
import os
import random

import art
import ports

from machines.a500 import art as a500_art
from machines.a3000 import marks

PRINT, INK, GREY = (103, 116, 143), (30, 32, 36), (95, 90, 92)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#1b1b1d", "void": "#060607", "black": "#1d1d1f", "cable": "#b9b4a8", "gold": "#a58c4e", "red": "#b32a2c",
          "white": "#dcdad2", "raw": "#cbc9c2", "cork": "#a98a5e", "hub": "#8f9ba8", "blue": "#2f86c4", "led": "#6a625c", "lens": "#24493a", "caplens": "#5b5d55", "green": "#4fbe6e", "rubber": "#33312f",
          "button": "#85817a", "zinc": "#b9bdbb", "groove": "#8f8b80", "seam": "#5f5b52", "slate": "#3d4249",
          "mbutton": "#aaa090", "mgroove": "#8f8676", "felt": "#d9d3c4", "ball": "#8f9294"}  # fmt: skip


def face(name, px, *axes):
    path = os.path.join(os.environ.get("HQ_FONTS", ""), name)
    if not os.path.exists(path):
        return art.font("P052" if name.startswith("EB") else "Lato:black", px)
    f = art.ImageFont.truetype(path, round(px))
    if axes:
        f.set_variation_by_axes(list(axes))
    return f


def ink(s, f, colour, w=None, h=None, stroke=0):
    """`s` cropped to its ink; w and h stretch it to that many pixels."""
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=stroke)
    im = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255, stroke_width=stroke)
    im = im.resize(
        (round(w or im.width * (h or im.height) / im.height), round(h or im.height * (w or im.width) / im.width)),
        art.Image.LANCZOS,
    )
    out = art.Image.new("RGBA", im.size, (*colour, 0))
    out.putalpha(im)
    return out


def traced(word, colour, w):
    """A traced word, w pixels wide."""
    asp, shapes = word
    k = w * 4 / 2000
    im = art.Image.new("L", (round(w * 4), round(w * 4 * asp)), 0)
    d = art.ImageDraw.Draw(im)
    for hole, pts in shapes:
        d.polygon([tuple(float(q) * k for q in p.split(",")) for p in pts.split()], fill=0 if hole else 255)
    im = im.resize((round(w), round(w * asp)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*colour, 0))
    out.putalpha(im)
    return out


def moulded(im, k):
    """Raised letters in the colour of the case: a lit upper left edge and a shaded lower right one, k pixels wide."""
    from PIL import ImageChops

    n = art.Image.new("L", (im.width + 4 * k, im.height + 4 * k), 0)
    n.paste(im.getchannel("A"), (2 * k, 2 * k))
    low = ImageChops.subtract(ImageChops.offset(n, k, k), n)
    lit = ImageChops.subtract(ImageChops.offset(n, -k, -k), n)
    out = art.Image.new("RGBA", n.size, (96, 90, 78, 0))
    out.putalpha(low.point(lambda v: v * 200 // 255))
    top = art.Image.new("RGBA", n.size, (250, 247, 238, 0))
    top.putalpha(lit)
    out.paste(top, (0, 0), lit)
    return out


def emblem(size, colour):
    """The C= mark, traced off the keyboard's label; `size` is the height in pixels."""
    k = 4
    r = size * k / 2
    im = art.Image.new("L", (round(r * 2.26), round(2 * r)), 0)
    d = art.ImageDraw.Draw(im)

    def arc(q, cut):
        a = math.acos(cut / q)
        return [
            (r + r * q * math.cos(t), r - r * q * math.sin(t))
            for t in (a + (2 * math.pi - 2 * a) * i / 60 for i in range(61))
        ]

    d.polygon(arc(1.0, 0.31) + arc(0.56, 0.31)[::-1], fill=255)
    for f in (-1, 1):
        d.polygon(
            [(r * (1 + x), r * (1 + f * z)) for x, z in ((0.34, 0.05), (0.34, 0.38), (1.2, 0.38), (0.88, 0.05))],
            fill=255,
        )
    im = im.resize((im.width // k, im.height // k), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*colour, 0))
    out.putalpha(im)
    return out


def commodore(w, colour, f=0.135, gap=0.045):
    """Emblem and word, w pixels wide in all."""
    e = emblem(w * f, colour)
    t = traced(marks.COMMODORE, colour, w * (1 - gap) - e.width)
    im = art.Image.new("RGBA", (round(w), max(e.height, t.height) + 4), (*colour, 0))
    im.paste(e, (0, (im.height - e.height) // 2))
    im.paste(t, (im.width - t.width, (im.height - t.height) // 2 - round(t.height * 0.04)))
    return im


def amiga(w, colour):
    return traced(marks.AMIGA, colour, w)


def logo_front(k=24):
    """Print on the badge field of the case, 53 x 25 mm. Places off Amiga_3000_Front_Enhanced."""
    im = art.Image.new("RGBA", (round(52.4 * k), round(24.6 * k)), (*PRINT, 0))

    def put(p, x, y):
        im.paste(p, (round(x * k), round(y * k)), p)

    put(commodore(33.2 * k, PRINT, 0.142), 8.5, 0)
    put(amiga(34.4 * k, PRINT), 8.8, 5.5)
    art.ImageDraw.Draw(im).rectangle((0, 14.6 * k, 52 * k, 14.95 * k), fill=(*PRINT, 255))
    put(traced(marks.N3000, PRINT, 19.6 * k), 16.1, 16.7)
    return im


def logo_keyboard(k=24):
    im = art.Image.new("RGBA", (round(34 * k), round(12.4 * k)), (*GREY, 0))
    c = commodore(33 * k, GREY, 0.142)
    im.paste(c, (0, 0), c)
    p = amiga(33.6 * k, GREY)
    im.paste(p, (0, round(5.4 * k)), p)
    return im


def badge1950(k=20):
    w, h = 66.6, 13.9
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (146, 147, 143))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(170, 171, 167), width=round(0.25 * k))
    c = commodore(39.4 * k, (240, 241, 238), 0.142)
    im.paste(c, (round(4 * k), round(6.9 * k - c.height / 2)), c)
    # Michroma's 1 stands on a foot; the real one is a bare stem with a flag
    x, y, hi = 43.9 + 0.6, 6.75 - 2.2, 4.4
    one = art.Image.new("L", (im.width * 4, im.height * 4), 0)
    pts = [
        (x + 1.85, y),
        (x + 3.2, y),
        (x + 3.2, y + hi),
        (x + 1.85, y + hi),
        (x + 1.85, y + 1.45),
        (x, y + 2.05),
        (x, y + 0.85),
    ]
    art.ImageDraw.Draw(one).polygon([(p * 4 * k, q * 4 * k) for p, q in pts], fill=255)
    im.paste((240, 241, 238), (0, 0), one.resize(im.size, art.Image.LANCZOS))
    n = ink("950", face("Michroma.ttf", 200), (240, 241, 238), 14.4 * k, hi * k, 11)
    im.paste(n, (round((x + 3.9) * k), round(y * k)), n)
    corner = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(corner).rounded_rectangle((0, 0, im.width - 1, im.height - 1), round(0.8 * k), fill=255)
    out = art.Image.new("RGB", im.size, (159, 157, 159))  # colour of the rim
    out.paste(im, (0, 0), corner)
    return out.convert("RGBA")


def wide(s, w, h, colour=INK, bold=False, thin=False):
    """The extended grotesque of Commodore's rear panel, w x h pixels (h the capitals)."""
    return ink(s, art.font("Nimbus Sans" + (":bold" if bold else ""), 200), colour, w, h, 0 if bold or thin else 3)


class Sheet:
    """A label drawn in mm at twice the size."""

    def __init__(self, w, h, bg, k):
        self.k = k * 2
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, s, x, y, w, h, bold=True, anchor="l", ink_=INK):
        p = wide(s, w * self.k, h * self.k, ink_, bold)
        x -= {"l": 0, "m": w / 2, "r": w}[anchor]
        self.im.paste(p, (round(x * self.k), round(y * self.k)), p)

    def rule(self, x0, x1, y, t=0.22):
        self.d.rectangle((x0 * self.k, y * self.k, x1 * self.k, (y + t) * self.k), fill=INK)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS).convert("RGBA")


def rating(k=20):
    """Rear label, 49 x 38 mm; proportions off the close-up, the serial number left out."""
    s = Sheet(49, 38, (158, 152, 162), k)
    c = commodore(31.6 * s.k, INK, 0.148, 0.09)
    s.im.paste(c, (round(8 * s.k), round(1.4 * s.k)), c)
    for y in (6.6, 9.3, 12.0, 15.9, 21.6, 30.7):
        s.rule(0, 49, y)
    s.text("MODEL  A3000", 24.6, 7.45, 16.2, 1.3, anchor="m")
    s.text("120  VAC   3A   60 Hz", 24.6, 10.1, 21, 1.35, anchor="m")
    s.text("SERIAL NO.", 3.6, 13.2, 14.6, 1.7)
    s.text("FCC  ID. NO.  BR9A3000-16", 24.6, 16.8, 34, 1.7, anchor="m")
    s.text("MADE  IN  HONG  KONG", 24.6, 19.4, 24.6, 1.5, anchor="m")
    rows = (
        "This device complies with Part 15 of the FCC rules. Operation is",
        "subject to two conditions: (1) This device may not cause harmful",
        "interference, and (2) This device must accept any interference re-",
        "ceived, including interference that may cause undesired operation.",
    )
    for i, t in enumerate(rows):
        s.text(t, 2.2, 22.5 + 2.02 * i, 44 + 0.4 * i, 1.35, False)
    s.text("ATTEMPTED REPAIR BY", 25, 31.5, 22.4, 1.45, anchor="m")
    s.text("UNAUTHORIZED PERSONS", 25, 33.5, 25, 1.45, anchor="m")
    s.text("VOIDS WARRANTY", 25, 35.5, 18, 1.45, anchor="m")
    s.d.ellipse((4.8 * s.k, 31.4 * s.k, 8.6 * s.k, 35.0 * s.k), outline=INK, width=round(0.3 * s.k))
    s.text("U", 5.6, 32.1, 1.0, 1.4)
    s.text("L", 6.9, 32.8, 0.9, 1.4)
    s.text("LISTED COMPUTER", 2.4, 35.6, 8.2, 0.75)
    s.text("800 J", 2.4, 36.7, 2.6, 0.75)
    s.d.arc((40.4 * s.k, 31.4 * s.k, 44.2 * s.k, 35 * s.k), 42, 318, fill=INK, width=round(0.5 * s.k))
    s.text("SA", 41.5, 32.5, 2.4, 1.3)
    s.text("LR 88432", 40, 35.9, 5, 0.8)
    return s.done()


def sticker(k=16):
    s = Sheet(44.6, 10.6, (240, 231, 206), k)
    s.text("A3000", 7.6, 2.6, 7.4, 1.6)
    s.text("25/50", 22.6, 2.6, 6.8, 1.6)
    s.text("NTSC", 12.6, 6.6, 7.4, 1.6)
    return s.done()


def barcode(w, h, k=16, words=(), x0=11.0, x1=34.8, y0=2.4, y1=8.4):
    """White label with an invented code and no number under it."""
    s = Sheet(w, h, (250, 250, 250), k)
    rnd, x = random.Random(3000), x0
    while x < x1:
        t = rnd.choice((0.18, 0.18, 0.42))
        s.d.rectangle((x * s.k, y0 * s.k, (x + t) * s.k, y1 * s.k), fill=(66, 66, 70))
        x += t + rnd.choice((0.2, 0.2, 0.45))
    for t, x, y, tw in words:
        s.text(t, x, y, tw, 1.5, False, ink_=(110, 110, 114))
    return s.done()


def hd15():
    p = [((i - 2) * 2.29 + (0.0, 0.76, 0.0)[r] - 0.38, (1 - r) * 1.98, 0.55) for r in range(3) for i in range(5)]
    return ports.face_art(17.3, 8.7, coax=p, bg=(88, 89, 96))


def din5(k=24):
    """Keyboard socket seen from outside: five holes over 180 degrees below, key slot on top."""
    im = art.Image.new("RGB", (15 * k * 2, 15 * k * 2), (38, 38, 41))
    d = art.ImageDraw.Draw(im)
    c = 15 * k
    d.ellipse((c - 7.4 * 2 * k, c - 7.4 * 2 * k, c + 7.4 * 2 * k, c + 7.4 * 2 * k), fill=(8, 8, 9))
    d.ellipse((c - 6.3 * 2 * k, c - 6.3 * 2 * k, c + 6.3 * 2 * k, c + 6.3 * 2 * k), fill=(46, 46, 50))
    for a in (180, 225, 270, 315, 360):
        x, y = c + 4.6 * 2 * k * math.cos(math.radians(a)), c - 4.6 * 2 * k * math.sin(math.radians(a))
        ux, uy = (x - c) / (9.2 * k), (y - c) / (9.2 * k)
        for r, f in ((1.4, (92, 92, 97)), (1.2, (4, 4, 5))):  # a round hole with a slot towards the middle
            d.ellipse((x - r * 2 * k, y - r * 2 * k, x + r * 2 * k, y + r * 2 * k), fill=f)
            d.line((x, y, x - ux * 5.0 * k, y - uy * 5.0 * k), fill=f, width=round((1.5 if r > 1.3 else 1.1) * k))
    d.rectangle((c - 1.4 * 2 * k, c - 6.5 * 2 * k, c + 1.4 * 2 * k, c - 4.4 * 2 * k), fill=(4, 4, 5))
    return im.resize((15 * k, 15 * k), art.Image.LANCZOS)


def floor_holes(k=14):
    """The 32 holes in the lip under the slots, seen from above, 101 x 13 mm."""
    im = art.Image.new("RGBA", (101 * k, 13 * k), (12, 12, 14, 0))
    d = art.ImageDraw.Draw(im)
    for row, (n, x0) in enumerate(((11, 5.5), (10, 10.0), (11, 5.5))):
        for i in range(n):
            x, y = x0 + 9 * i, 2.2 + 4.3 * row
            d.ellipse(((x - 1.75) * k, (y - 1.75) * k, (x + 1.75) * k, (y + 1.75) * k), fill=(12, 12, 14, 255))
    return im


def modes(k=22):
    """Colour switch legend of the 1950: GRA A 64 16 8 over TEXT N and three colour marks, 30.6 x 7.6 mm."""
    im = art.Image.new("RGBA", (round(30.6 * k), round(7.6 * k)), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    for s, x, y, w in (
        ("GRA", 0, 0.6, 4.6),
        ("A", 9, 0.6, 1.5),
        ("64", 14.4, 0.6, 2.7),
        ("16", 21, 0.6, 2.5),
        ("8", 27.6, 0.6, 1.3),
        ("TEXT", 0, 5.0, 5.8),
        ("N", 9, 5.0, 1.5),
    ):
        p = wide(s, w * k, 2.1 * k, (62, 66, 84), True)
        im.paste(p, (round(x * k), round(y * k)), p)
    for x, c in ((14.4, (38, 86, 160)), (20.9, (214, 146, 40)), (27.2, (52, 124, 62))):
        d.rectangle((x * k, 4.7 * k, (x + 2.6) * k, 7.3 * k), fill=(*c, 255))
    d.ellipse((15.1 * k, 5.4 * k, 16.3 * k, 6.6 * k), fill=(222, 222, 224, 255))
    return im


def power_mark(k=22):
    im = art.Image.new("RGBA", (round(5.2 * k), round(5.2 * k)), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((0.3 * k, 0.3 * k, 4.9 * k, 4.9 * k), outline=(40, 42, 52, 255), width=round(0.42 * k))
    d.rectangle((2.38 * k, 1.3 * k, 2.82 * k, 3.9 * k), fill=(40, 42, 52, 255))
    return im


def label_keyboard(k=8):
    """Underside label of the keyboard, 82 x 51 mm, drawn as 76 x 47, its serial left out."""
    s = Sheet(76, 47, (221, 217, 212), k)
    c = commodore(48 * s.k, (44, 52, 62), 0.15, 0.08)
    s.im.paste(c, (round(3 * s.k), round(2.4 * s.k)), c)
    s.text("USED ON:", 3, 11.4, 16, 2.1)
    s.text("A3000", 24.6, 11.6, 11.2, 2.1)
    s.rule(3, 73, 15.2, 0.3)
    s.text("Commodore part no.", 41.8, 17.4, 29.6, 2.5)
    s.text("Model No.", 3.2, 22, 14, 1.8)
    s.text("KKQ-E94YC", 20, 21.8, 20, 2.3)
    s.text("313323-02", 47.4, 21.8, 19.6, 2.3)
    s.d.rectangle((3.2 * s.k, 27.6 * s.k, 40 * s.k, 40.8 * s.k), outline=INK, width=round(0.35 * s.k))
    s.text("SERIAL NO.", 5, 28.9, 12.8, 1.5)
    s.text("Commodore Business", 50.8, 36.6, 21.8, 1.5)
    s.text("Machines, Inc.", 50.8, 39.1, 14.2, 1.5)
    s.rule(3, 72, 43, 0.3)
    s.text("Made in Malaysia", 50.8, 44.4, 18, 1.5)
    return s.done()


# --- keyboard legends: (kind, x, y, size, value) of art.keytop, y at the base line -------------

BIG, MID, SMALL = 5.05, 3.5, 2.45


def shift_arrow(d, x, y, s, c):
    p = [
        (x + a * s, y + b * s)
        for a, b in ((0.5, 0), (1, 0.5), (0.74, 0.5), (0.74, 1), (0.26, 1), (0.26, 0.5), (0, 0.5))
    ]
    d.line([*p, p[0], p[1]], fill=c, width=round(s * 0.13), joint="curve")


def tab_arrows(d, x, y, s, c):
    w = round(s * 0.11)
    for yy, f in ((y, -1), (y + s * 1.35, 1)):
        a, b = (x, x + s) if f > 0 else (x + s, x)
        d.line((a, yy, b, yy), fill=c, width=w)
        d.polygon([(b, yy), (b - f * s * 0.36, yy - s * 0.2), (b - f * s * 0.36, yy + s * 0.2)], fill=c)
        d.line((b, yy - s * 0.27, b, yy + s * 0.27), fill=c, width=w)


def word(text, weight):
    """Regular Nimbus Sans, thickened by `weight` of its size; y at the base line. The keys' letters lie between regular and bold."""

    def draw(d, x, y, s, c):
        d.text(
            (x, y),
            text,
            font=art.font("Nimbus Sans", s * 1.36),
            fill=c,
            stroke_width=round(s * weight),
            stroke_fill=c,
            anchor="ls",
        )

    return draw


def arrow(way):
    def draw(d, x, y, s, c):
        u, v = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        cx, cy, k = x + s / 2, y + s / 2, s / 2
        d.line((cx - u * k, cy - v * k, cx + u * k * 0.6, cy + v * k * 0.6), fill=c, width=round(s * 0.11))
        a, b = cx + u * k, cy + v * k
        d.polygon(
            [
                (a, b),
                (a - u * k * 0.62 - v * k * 0.42, b - v * k * 0.62 - u * k * 0.42),
                (a - u * k * 0.62 + v * k * 0.42, b - v * k * 0.62 + u * k * 0.42),
            ],
            fill=c,
        )

    return draw


def return_arrow(d, x, y, s, c):
    w = round(s * 0.05)
    d.line((x + s, y - s * 0.95, x + s, y, x + s * 0.2, y), fill=c, width=w, joint="curve")
    d.polygon([(x, y), (x + s * 0.27, y - s * 0.13), (x + s * 0.27, y + s * 0.13)], fill=c)


def amiga_a(outline):
    def draw(d, x, y, s, c):
        f = face("EBGaramond-Italic.ttf", s * 1.5, 800)
        if outline:
            d.text(
                (x, y),
                "A",
                font=f,
                fill=(255, 255, 255),
                stroke_width=max(1, round(s * 0.05)),
                stroke_fill=c,
                anchor="ls",
            )
        else:
            d.text((x, y), "A", font=f, fill=c, anchor="ls")

    return draw


FN = {"SHIFT": (shift_arrow, 1.5, 1.2, 4.9), "TAB": (tab_arrows, 0.9, 2.7, 5.3), "AMIGA": (amiga_a(False), 1.3, 5.9, 4.6),
      "AMIGA2": (amiga_a(True), 1.3, 5.9, 4.6), "BKSP": (arrow("l"), 2.0, 1.2, 5.2)}  # fmt: skip


def legend(s):
    """Items for one keycap, from a short code."""
    if s in FN:
        fn, x, y, z = FN[s]
        return [("fn", x, y, z, fn)]
    if s.startswith("arrow:"):
        return [("fn", 3.0, 1.2, 5.0, arrow(s[6:]))]
    if s == "CAPS":
        return [("t", 0.9, 8.0, 2.4, "Caps"), ("t", 0.9, 11.9, 2.4, "Lock")]
    if s == "ENTER2":
        return [("t", 3.0, 3.4 + 2.9 * i, 2.0, c) for i, c in enumerate("Enter")]
    if "\n" in s:
        a, b = s.split("\n")
        return [("fn", 1.3, 4.6, MID, word(a, 0.028)), ("fn", 1.3, 12.0, MID, word(b, 0.028))]
    if len(s) == 1:
        return [("fn", 1.4, 6.9, BIG, word(s, 0.012))]
    return [("t", 0.9, 3.9, SMALL, s)]


WORDS = {  # rear panel legends: text, width, capital height (mm), off 900137589486/04, /05
    "serial": ("SERIAL PORT", 21.0, 2.0), "floppy": ("FLOPPY DISK DRIVE", 32.0, 2.0), "scsi": ("SCSI PORT", 16.4, 1.9),
    "parallel": ("PARALLEL PORT", 25.4, 2.0), "k15": ("15  KHz", 11.6, 2.0), "video": ("VIDEO", 9.7, 2.0), "k31": ("31  KHz", 11.6, 2.0),
    "disable": ("DISABLE", 14.0, 2.0), "enable": ("ENABLE", 13.0, 2.0), "audio": ("AUDIO", 10.2, 2.0), "right": ("RIGHT", 9.8, 2.0),
    "left": ("LEFT", 8.2, 2.0),
}  # fmt: skip


def artwork(a):
    from machines.a3000 import mon_art as a3000_mon_art

    out = {}
    at = art.Atlas(2048, 3072, bg=(30, 31, 34, 255), pad=6)
    dt = art.Atlas(2048, 3072, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic.convert("RGBA")), pic.width / pic.height)

    put("b1950", badge1950())
    put("rating", rating())
    put("ntsc", sticker())
    put("code", barcode(41.4, 13.2, words=(("A3000", 2.4, 4.0, 5.0), ("MA", 2.4, 8.4, 2.2))))
    put("klabel", label_keyboard())
    put("ulabel", barcode(90, 37, 8, x0=8, x1=80, y0=6, y1=26))
    for n in (25, 23):
        w = 38.9 if n == 25 else 36.2
        put(f"db{n}", ports.face_art(w + 0.4, 8.7, coax=ports.rows(n, r=0.8), bg=(88, 89, 96)))
    put("hd15", hd15())
    put("din5", din5())
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    put("under_mouse", a500_art.mouse_label())
    a3000_mon_art.add(put, dt)
    at.im.convert("RGB").save(f"{a}/a3000_plates.png")

    put("front", logo_front(), dt)
    put("kbd", logo_keyboard(), dt)
    k = 20
    for n, (s, w, h) in WORDS.items():
        put(n, wide(s, w * k, h * k, (34, 35, 38)), dt)
    put("power", moulded(wide("POWER", 12.6 * k, 2.9 * k), 5), dt)
    put("hard", moulded(wide("HARD  DISK", 20 * k, 2.9 * k), 5), dt)
    put("io", wide("I/O", 9.6 * k, 5.0 * k, (104, 101, 95), thin=True), dt)
    put("floor", floor_holes(), dt)
    put("modes", modes(), dt)
    put("onoff", power_mark(), dt)
    cross = art.Image.new("RGBA", (96, 96), (30, 30, 32, 0))
    d = art.ImageDraw.Draw(cross)
    for q in ((8, 40, 88, 56), (40, 8, 56, 88)):
        d.rounded_rectangle(q, 5, fill=(34, 34, 36, 255))
    put("cross", cross, dt)
    put(
        "plug", a500_art.pressed(lambda q, s: a500_art.emblem(q, 0.9 * s, 1.2 * s, 6.6 * s, 255), 9, 9, raised=True), dt
    )
    for s in ("NumL", "ScrL", "PrtSc", "Home", "Pg Up", "End", "Pg Dn", "Ins", "Del"):
        put("low_" + s, ink(s, art.font("Nimbus Sans:bold:italic", 200), (44, 44, 48), h=48), dt)
    for w in "udlr":
        im = art.Image.new("RGBA", (96, 96), (44, 44, 48, 0))
        arrow(w)(art.ImageDraw.Draw(im), 4, 4, 88, (44, 44, 48, 255))
        put("low_" + w, im, dt)
    dt.im.save(f"{a}/a3000_decals.png")

    import keyboard as kb

    from machines.a3000 import kbd as a3000_kbd

    out["keys"] = kb.legends(
        a3000_kbd.layout(), f"{a}/a3000_keys.png", (36, 36, 40), "Nimbus Sans:bold", a3000_kbd.TOP, 10.0, (2048, 2048)
    )
    return out
