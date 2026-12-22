"""Printed matter for the Amiga 1000 set (Pillow only): badges, marks, moulded legends, labels, keytops.
Everything is drawn; the letter outlines are in a1000_marks.py. Sources: a1000.sources.md."""

import math

import art
from machines import a1000_marks as marks

SS = 3
SWATCH = {"dark": "#17181a", "void": "#060607", "socket": "#3c3f44", "red": "#a32219", "white": "#dcdad2", "yellow": "#cfa81e", "gold": "#b39a5a",
          "rubber": "#33363b", "lamp": "#43161a", "cord": "#a29c90", "coil": "#c3bbaa", "black": "#1d1d1f", "button": "#a9a192", "joint": "#35302a",
          "hood": "#b9b3a6", "line": "#a49d8f", "navy": "#27344f", "strip": "#cfc9ba", "fan": "#8d8a83", "green": "#d8dccb", "rim": "#6d675d", "peach": "#d6bd9c", "ball": "#d2d1cc"}  # fmt: skip
INK = (38, 50, 78)
WHITE, GREY = (203, 200, 192), (143, 140, 134)
BOLD, SANS = "Helvetica:bold", "Helvetica"


class Sheet:
    """Drawing in millimetres, y down."""

    def __init__(self, w, h, ppm, bg=None):
        self.w, self.h, self.k = w, h, ppm * SS
        size = (round(w * self.k), round(h * self.k))
        self.im = art.Image.new("RGB" if bg else "L", size, bg or 0)
        self.d = art.ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(x * self.k, y * self.k) for x, y in p]

    def poly(self, p, ink=255):
        self.d.polygon(self.pts(p), fill=ink)

    def line(self, p, w=0.3, ink=255):
        q = self.pts(p)
        self.d.line(q, fill=ink, width=max(1, round(w * self.k)), joint="curve")
        r = w * self.k / 2
        for x, y in q:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=ink)

    def ring(self, x, y, r, w=0.3, ink=255):
        self.d.ellipse([v * self.k for v in (x - r, y - r, x + r, y + r)], outline=ink, width=max(1, round(w * self.k)))

    def disc(self, x, y, r, ink=255):
        self.d.ellipse([v * self.k for v in (x - r, y - r, x + r, y + r)], fill=ink)

    def text(self, x, y, s, cap, w=None, font=SANS, ink=255, anchor="l", track=0.0):
        """Capitals `cap` mm high standing on y, squeezed to w mm when given."""
        f = art.font(font, cap / 0.716 * self.k)
        if track:
            for c in s:
                self.d.text((x * self.k, y * self.k), c, font=f, fill=ink, anchor="ls")
                x += f.getlength(c) / self.k + track
            return
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
        m = art.Image.new("L", (x1 - x0 + 2, y1 - y0 + 2), 0)
        art.ImageDraw.Draw(m).text((1 - x0, 1 - y0), s, font=f, fill=255, anchor="ls")
        if w:
            m = m.resize((max(1, round(w * self.k)), m.height), art.Image.LANCZOS)
        off = {"l": 0, "m": m.width / 2, "r": m.width}[anchor]
        self.im.paste(ink, (round(x * self.k - off), round(y * self.k + y0 - 1)), m)

    def mark(self, loops, x, y, w, ink=255):
        """Traced word mark, w mm wide, upper left corner at x, y."""
        m = art.Image.new("1", self.im.size, 0)
        from PIL import ImageChops

        for lp in loops:
            one = art.Image.new("1", self.im.size, 0)
            art.ImageDraw.Draw(one).polygon([((x + a * w / 1000) * self.k, (y + b * w / 1000) * self.k) for a, b in lp], fill=1)
            m = ImageChops.logical_xor(m, one)
        self.im.paste(ink, (0, 0), m.convert("L"))

    def done(self):
        return self.im.resize((self.im.width // SS, self.im.height // SS), art.Image.LANCZOS).convert("RGBA")

    def ink(self, color):
        """The drawing as see-through ink."""
        a = self.im.resize((self.im.width // SS, self.im.height // SS), art.Image.LANCZOS)
        out = art.Image.new("RGBA", a.size, (*color, 0))
        out.putalpha(a)
        return out

    def relief(self, deep=0.16, raised=True, dark=(74, 66, 54), light=(255, 251, 240)):
        """The drawing moulded in the plastic: only its lit and shaded edges show."""
        from PIL import ImageChops

        n = max(1, round(deep * self.k))
        up, down = (art.Image.new("L", self.im.size, 0) for _ in range(2))
        up.paste(self.im, (-n // 2, -n))
        down.paste(self.im, (n // 2, n))
        hi, lo = ImageChops.subtract(up, self.im), ImageChops.subtract(down, self.im)
        if not raised:
            hi, lo = lo, hi
        a = art.Image.new("RGBA", self.im.size, (*dark, 0))
        a.putalpha(ImageChops.lighter(lo.point(lambda v: v * 200 // 255), self.im.point(lambda v: v * 14 // 255)))
        b = art.Image.new("RGBA", self.im.size, (*light, 0))
        b.putalpha(hi.point(lambda v: v * 170 // 255))
        a = art.Image.alpha_composite(a, b)
        return a.resize((a.width // SS, a.height // SS), art.Image.LANCZOS)


# --- badges -------------------------------------------------------------------
RAINBOW = [(0.0, (238, 74, 62)), (0.30, (240, 104, 58)), (0.42, (246, 160, 52)), (0.56, (244, 204, 50)), (0.74, (226, 208, 52)), (0.80, (140, 184, 60)),
           (0.92, (62, 164, 74)), (1.0, (54, 160, 84))]  # fmt: skip
COLD = [(0.0, (92, 84, 176)), (0.25, (36, 98, 190)), (0.55, (0, 122, 196)), (0.78, (0, 150, 140)), (1.0, (40, 158, 90))]


def shade_of(table, t):
    for (a, p), (b, q) in zip(table, table[1:], strict=False):
        if t <= b:
            f = max(0, (t - a) / (b - a))
            return tuple(round(u + (v - u) * f) for u, v in zip(p, q, strict=True))
    return table[-1][1]


def tick(s, x, y, w):
    """The two-stroke tick, 12.3 units wide and 10 high; measured on the badge, square to the camera."""
    q = w / 12.35
    arms = [([(9.05, 0), (10.35, 0), (3.95, 9.95), (2.55, 9.95), (3.6, 8.75), (3.4, 8.3)], RAINBOW, 0, 10),
            ([(10.75, 0), (12.3, 0), (5.85, 9.95), (4.2, 9.95), (4.8, 8.75)], RAINBOW, 0, 10),
            ([(0.0, 6.05), (1.3, 6.05), (3.25, 8.85), (2.55, 9.95), (2.35, 9.95)], COLD, 6, 10),
            ([(1.6, 6.05), (3.05, 6.05), (4.05, 7.55), (3.4, 8.7)], COLD, 6, 10)]  # fmt: skip
    for p, table, a, b in arms:
        m = art.Image.new("L", s.im.size, 0)
        pts = [((x + u * q) * s.k, (y + v * q) * s.k) for u, v in p]
        d = art.ImageDraw.Draw(m)
        g = art.Image.new("RGB", s.im.size)
        e = art.ImageDraw.Draw(g)
        for j in range(math.floor((y + a * q) * s.k) - 1, math.ceil((y + b * q) * s.k) + 1):
            e.line((0, j, s.im.width, j), fill=tuple(round(v * v / 255 * 0.35 + v * 0.6) for v in shade_of(table, (j / s.k - y - a * q) / ((b - a) * q))))
        for o, c in ((0.12, (120, 118, 116)), (-0.1, (246, 246, 246))):  # it stands up from the plate
            d.polygon([(u + o * s.k * q, v + o * s.k * q) for u, v in pts], fill=255)
            s.im.paste(c, (0, 0), m)
            d.rectangle((0, 0, *m.size), fill=0)
        d.polygon(pts, fill=255)
        s.im.paste(g, (0, 0), m)


def lit(s):
    """The lower and right wall of the badge's recess catch the light."""
    s.line([(0.3, s.h - 0.18), (s.w - 0.18, s.h - 0.18), (s.w - 0.18, 0.3)], 0.36, (250, 248, 242))


def ribs(path, size=1024, n=100):
    """Normal map of fine upright ribs, `n` over one grain tile (60 mm), with the grain's plain mottle."""
    import os

    import numpy as np

    os.makedirs(path, exist_ok=True)
    x = np.sin(np.arange(size) * math.tau * n / size)
    v = np.stack([-0.75 * x, 0 * x, 1 + 0 * x], 1)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    row = ((v * 0.5 + 0.5) * 255).round().astype("uint8")
    art.Image.fromarray(np.repeat(row[None], 16, 0)).save(f"{path}/grain_n.png")
    art.Image.new("RGB", (16, 16), (255, 128, 0)).save(f"{path}/grain_r.png")


def badge_tick():
    s = Sheet(15, 15, 20, (207, 206, 205))
    tick(s, 1.35, 2.65, 12.3)
    lit(s)
    return s.done()


def badge_amiga():
    s = Sheet(34.5, 15.5, 18, (212, 208, 198))
    ink = (30, 32, 40)
    for o, q, c in ((0.24, 0.24, (150, 146, 138)), (-0.2, -0.2, (244, 242, 236)), (-0.14, -0.1, ink), (0.14, 0.1, ink), (0.14, -0.1, ink), (-0.14, 0.1, ink)):
        s.mark(marks.AMIGA, 3.4 + o, 4.6 + q, 28.2, c)
    lit(s)
    return s.done()


def badge_monitor():
    s = Sheet(63, 13, 16, (222, 221, 216))
    tick(s, 10.0, 1.7, 11.0)
    for o, q in ((-0.12, -0.08), (0.12, 0.08), (0.12, -0.08), (-0.12, 0.08)):
        s.mark(marks.AMIGA, 19.4 + o, 2.6 + q, 33.0, (30, 32, 40))
    return s.done()


BLUE, RED = (31, 62, 156), (206, 62, 52)


def word(s, x, y, w, h):
    """"Commodore" in the bold humanist gothic of the print, tightly set: w wide, h high over the ascender."""
    f = art.font("Verdana:bold", 300)
    m = art.Image.new("L", (3000, 460), 0)
    d, at = art.ImageDraw.Draw(m), 20
    for c in "Commodore":
        d.text((at, 340), c, font=f, fill=255, anchor="ls", stroke_width=3, stroke_fill=255)
        at += f.getlength(c) - 8
    m = m.crop(m.getbbox()).resize((round(w * s.k), round(h * s.k)), art.Image.LANCZOS)
    s.im.paste(255, (round(x * s.k), round((y - h) * s.k)), m)


def print_commodore():
    """70.5 x 11.6 mm: the C with its two flags, then the word."""
    w, h = 71.5, 12.4
    out = None
    for color, part in ((BLUE, 0), (RED, 1)):
        s = Sheet(w, h, 18)
        if part == 0:
            n = 40
            cx, cy, r = 6.5, 6.2, 5.75
            a0 = math.degrees(math.acos(1.7 / r))
            ri = 3.1
            b0 = math.degrees(math.acos(1.6 / ri))
            arc = [(cx + r * math.cos(math.radians(a0 + (360 - 2 * a0) * i / n)), cy - r * math.sin(math.radians(a0 + (360 - 2 * a0) * i / n))) for i in range(n + 1)]
            arc += [(cx + 0.1 + ri * math.cos(math.radians(360 - b0 - (360 - 2 * b0) * i / n)), cy - ri * 1.05 * math.sin(math.radians(360 - b0 - (360 - 2 * b0) * i / n))) for i in range(n + 1)]
            s.poly(arc)
            s.poly([(8.45, 3.75), (12.15, 3.75), (10.75, 5.9), (8.45, 5.9)])
            word(s, 14.9, 9.65, 55.6, 7.2)
        else:
            s.poly([(8.45, 6.6), (10.75, 6.6), (12.15, 8.75), (8.45, 8.75)])
        pic = s.ink(color)
        out = art.Image.alpha_composite(out, pic) if out else pic
    return out


# --- moulded legends ----------------------------------------------------------
PORTS = {"KYBD": 9.4, "PARALLEL PORT": 26, "DISK DRIVE": 19.5, "SERIAL PORT": 22, "RIGHT": 11, "LEFT": 8.6, "RGB": 8, "TV MOD": 14.5, "VIDEO": 11.6}
MON = {"AUDIO": 15.2, "VIDEO": 14.4, "CHROMA": 20, "RGB INPUT": 23.5, "V-HEIGHT": 18, "POWER": 13}


def legend(s, cap, w, font="Futura:medium", fat=0.0, deep=0.14, **kw):
    b = Sheet(w + 1, cap + 1.2, 18)
    b.text(0.5, cap + 0.6, s, cap, w, font)
    if fat:
        b.text(0.5 + fat, cap + 0.6, s, cap, w, font)
    return b.relief(deep, **kw)


def icon(name):
    s = Sheet(14, 12, 16)
    t = 0.32
    if name == "KYBD":
        s.line([(1, 2), (13, 2), (13, 9.4), (1, 9.4), (1, 2)], t)
        s.line([(2.4, 3.6), (11.6, 3.6), (10.6, 8), (3.6, 8), (2.4, 3.6)], t)
        for j in range(3):
            for i in range(8 - j):
                s.disc(3.6 + j * 0.45 + i, 4.5 + j * 1.2, 0.26)
    elif name == "PARALLEL PORT":
        s.line([(4.5, 6.8), (4.5, 0.8), (7.4, 0.8), (9.4, 2.8), (9.4, 6.8), (4.5, 6.8)], t)
        s.line([(7.4, 0.8), (7.4, 2.8), (9.4, 2.8)], t)
        s.line([(3.6, 7.6), (2.6, 7.6), (1, 10.2), (1, 11.2), (13, 11.2), (13, 10.2), (11.4, 7.6), (10.2, 7.6)], t)
        s.line([(1, 10.2), (13, 10.2)], t)
        s.line([(3.6, 6.8), (10.4, 6.8), (10.4, 8.6), (3.6, 8.6), (3.6, 6.8)], t)
    elif name == "DISK DRIVE":
        s.line([(2, 0.8), (12, 0.8), (12, 11.2), (2, 11.2), (2, 0.8)], t)
        s.line([(4, 0.8), (4, 2.9), (10, 2.9), (10, 0.8)], t)
        s.line([(6.4, 1.5), (7.6, 1.5)], t)
        s.ring(7, 6.6, 1.7, t)
        s.disc(7, 6.6, 0.55)
    elif name == "SERIAL PORT":
        s.line([(4.0, 0.9), (2.2, 2.2), (2.4, 5.2), (4.6, 8.6), (7.6, 10.9), (9.8, 11.2), (11.4, 9.9), (9.4, 7.6), (7.8, 8.4), (5.4, 5.6), (6.0, 3.6), (4.0, 0.9)], t)
        s.text(6.3, 5.4, "10101", 1.7, 5.4, BOLD)
    elif name in ("RIGHT", "LEFT"):
        p = [(10.6, 0.9), (10.6, 11.1), (5.6, 8.2), (3.2, 8.2), (3.2, 3.8), (5.6, 3.8), (10.6, 0.9)]
        q = [(5.6, 3.8), (5.6, 8.2)]
        flip = name == "LEFT"
        for z in (p, q):
            s.line([(14 - x if flip else x, y) for x, y in z], t)
    else:
        for x in (1, 13):
            s.line([(x, 0.8), (x, 11.2)], t)
        o = [(3.4, 1.7), (7, 1.35), (10.6, 1.7), (11.3, 2.6), (11.5, 6), (11.3, 9.4), (10.6, 10.3), (7, 10.65), (3.4, 10.3), (2.7, 9.4), (2.5, 6), (2.7, 2.6), (3.4, 1.7)]
        s.line(o, t)
        if name == "RGB":
            for x, y in ((7, 3.9), (4.9, 7.3), (9.1, 7.3)):
                s.disc(x, y, 1.15)
        elif name == "VIDEO":
            for x, y in ((7, 4.9), (6, 6.9), (8, 6.9)):
                s.ring(x, y, 1.6, 0.25)
    return s.relief(0.14)


def digit(c):
    s = Sheet(5, 6, 26)
    s.text(1.0, 5.0, c, 3.6, 2.6, "Rockwell:italic")
    return s.relief(0.24)


def rgb_mode():
    """Legend block over the monitor's mode switch, 36 x 24 mm."""
    s = Sheet(36, 24, 14)
    f, t = "Helvetica", 0.42
    s.line([(5, 1), (28, 1), (28, 7.4), (5, 7.4), (5, 1)], t)
    s.text(6.8, 5.9, "RGB MODE", 3.3, 19.6, f)
    s.text(1.0, 12.1, "DIGITAL", 3.3, 13.8, f)
    s.text(19.4, 12.1, "ANALOG", 3.3, 15.2, f)
    s.line([(13, 12.8), (13, 14.4)], t)
    s.line([(9.8, 15.6), (9.8, 14.4), (16.2, 14.4), (16.2, 15.6)], t)
    s.text(4.0, 19.6, "POS.", 3.2, 8, f)
    s.text(13.6, 19.6, "NEG.", 3.2, 8, f)
    s.line([(22.6, 12.8), (22.6, 21.4), (18.2, 21.4), (18.2, 23)], t)
    s.line([(9.4, 20.4), (9.4, 21.4), (13.6, 21.4), (13.6, 23)], t)
    s.line([(16, 20.4), (16, 23)], t)
    return s.relief(0.26)


def rocker():
    s = Sheet(20, 11, 20, (222, 219, 210))
    s.ring(5, 5.5, 2.0, 0.6, (26, 26, 28))
    s.poly([(14.7, 3.4), (15.4, 3.4), (15.4, 7.6), (14.7, 7.6)], (26, 26, 28))
    return s.done()


# --- labels -------------------------------------------------------------------


def plate_unit():
    """Rating plate of the German unit; the serial number is left out."""
    s = Sheet(132, 40, 9, (214, 219, 205))

    def rule(x0, x1, y, w=0.35):
        s.poly([(x0, y), (x1, y), (x1, y + w), (x0, y + w)], INK)

    serif = "Times New Roman:bold:italic"
    s.mark(marks.LOWER, 1.8, 1.6, 53, INK)
    for y in (10.0, 24.0, 29.0, 34.2):
        rule(1, 71.6, y)
    s.mark(marks.AMIGA, 1.0, 12.5, 21, INK)
    s.text(22.4, 14.3, "TM", 1.3, 3.0, BOLD, INK)
    s.text(27, 16.7, "1000", 4.2, 13.8, serif, INK)
    s.text(0.6, 21.3, "PERSONAL COMPUTER", 2.2, 36.8, BOLD, INK)
    s.text(0.6, 27.8, "Power", 3.0, 12.6, BOLD, INK)
    s.text(18.2, 27.8, "220-240V", 3.0, 19.2, BOLD, INK)
    s.text(39.6, 27.8, "~", 3.0, 4.4, BOLD, INK)
    s.text(47.5, 27.8, "50Hz", 3.0, 10.4, BOLD, INK)
    s.text(63.0, 27.8, "60W", 3.0, 8.4, BOLD, INK)
    s.text(0.6, 32.8, "Serial No.", 2.9, 21, BOLD, INK)
    s.text(0.4, 39.0, "Made in Japan", 1.9, 19.4, SANS, INK)
    s.text(76.5, 5.4, "ATTEMPTED REPAIR BY UNAUTHORIZED", 1.9, 51.2, SANS, INK)
    s.text(76.5, 8.4, "PERSONS VOIDS WARRANTY", 1.9, 36.4, SANS, INK)
    rule(76.5, 129.4, 10.3)
    s.text(76.5, 14.7, "Funkentstört nach DBP-Vfg.1046/84", 2.4, 52.4, BOLD, INK)
    rule(76.5, 129.4, 16.2)
    s.text(92.6, 38.6, "Commodore Business Machines,Inc.", 1.8, 36, SANS, INK)
    for r, c in ((5.6, (150, 150, 140)), (5.3, (196, 194, 182)), (4.3, (14, 14, 15))):  # the plate is cut out round a screw well
        s.poly([(84 + r * math.cos(t * math.tau / 40), 31.6 + r * math.sin(t * math.tau / 40)) for t in range(40)], c)
    return s.done()


def plate_keyboard():
    """70 x 51 mm; the serial number is left out."""
    s = Sheet(70, 51, 9, (208, 207, 200))
    s.mark(marks.LOWER, 3.4, 3.1, 52, INK)
    for y in (12.6, 26.8, 35.0):
        s.poly([(3, y), (67.2, y), (67.2, y + 0.4), (3, y + 0.4)], INK)
    s.text(2.8, 18.9, "KEYBOARD FOR AMIGA", 2.15, 36, SANS, INK)
    s.text(38.8, 17.9, "TM", 1.1, 2.2, SANS, INK)
    s.text(42.3, 18.9, "1000", 2.15, 6.4, SANS, INK)
    s.text(2.7, 23.0, "German", 2.1, 11, BOLD, INK)
    s.text(15.4, 23.0, "Version", 2.1, 10.4, SANS, INK)
    s.text(3.1, 32.3, "Serial No. MT", 2.9, 28.6, SANS, INK)
    s.text(30.2, 48.5, "Commodore Business Machines, Inc.", 1.65, 37.4, SANS, INK)
    return s.done()


def plate_monitor():
    """70 x 34 mm. What the photo cuts off is left blank."""
    s = Sheet(70, 34, 8, (178, 180, 184))
    ink = (34, 34, 38)
    s.text(2.4, 9.6, "MANUFACTURED:  NOVEMBER 1985", 2.0, 52, SANS, ink)
    s.poly([(2, 15.6), (68, 15.6), (68, 16.1), (2, 16.1)], ink)
    s.text(2.2, 20.4, "SERIAL NO.", 2.0, 16, SANS, ink)
    s.text(1.6, 29.6, "COMMODORE BUSINESS MACHINES, INC.", 1.5, 40, SANS, ink)
    s.text(1.6, 32.0, "West Chester, PA 19380", 1.5, 18, SANS, ink)
    return s.done()


def plate_hazard():
    """88 x 60 mm label on the hump of the 1080, for the 120 V model in the pictures."""
    s = Sheet(88, 60, 8, (216, 219, 214))
    ink = (34, 36, 42)

    def frame(x0, y0, x1, y1, w=0.5):
        s.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w, ink)

    s.mark(marks.AMIGA, 3.0, 2.4, 25.5, ink)
    s.text(3, 13.2, "MONITOR", 2.3, 17, BOLD, ink)
    frame(3, 15.2, 85, 25.8)
    s.text(9, 20.2, "WARNING:", 3.0, 24, BOLD, ink)
    s.text(48, 20.2, "SHOCK HAZARD", 2.6, 32, BOLD, ink)
    s.text(31, 24.8, "DO NOT OPEN", 2.3, 22, BOLD, ink)
    for i, (t, w) in enumerate((("Certified to comply with the limits for a Class B computing device", 71), ("pursuant to Subpart J of Part 15 of FCC Rules. See instructions if", 71), ("interference to radio reception is suspected.", 47))):
        s.text(9, 30.4 + 2.6 * i, t, 1.5, w, SANS, ink)
    s.text(5, 41.2, "120V  60Hz  1A NOM.", 1.9, 30, SANS, ink)
    frame(41, 38.4, 85, 48.6)
    s.text(43, 43.6, "FCC ID : AGI9XA-1080", 2.6, 39, SANS, ink)
    s.text(43.4, 47.2, "Made in Japan", 1.4, 15, SANS, ink)
    s.ring(12, 47, 4.6, 0.3, ink)
    s.text(9.4, 47.6, "U", 3.0, 2.6, BOLD, ink)
    s.text(12.0, 49.2, "L", 3.0, 2.2, BOLD, ink)
    s.ring(28, 46.6, 4.6, 1.0, ink)
    s.text(25.4, 48.0, "SA", 3.2, 5.6, BOLD, ink)
    for i, t in enumerate(("Listed", "EDP Equipt.")):
        s.text(8, 54.4 + 2.4 * i, t, 1.3, None, SANS, ink)
    return s.done()


def plate_mouse():
    """Label under the mouse; its number is left out."""
    s = Sheet(42, 11, 8, (206, 203, 194))
    s.line([(4, 1.4), (38, 1.4), (38, 9.6), (4, 9.6), (4, 1.4)], 0.3, (40, 40, 42))
    s.text(5.4, 3.9, "SERIAL NO.", 1.4, 10.5, BOLD, (40, 40, 42))
    return s.done()


def warning():
    """Seven moulded lines in a rounded frame on the hump of the 1080, 171 x 36 mm."""
    s = Sheet(171, 36, 7)
    r = 3
    s.line([(1, 35), (1, 1 + r), (1.9, 1.9), (1 + r, 1), (170 - r, 1), (169.1, 1.9), (170, 1 + r), (170, 35)], 0.5)
    rows = (("PRODUCT CERTIFIED TO COMPLY WITH DHHS RULES 21 CFR", 146), ("SUBCHAPTER J APPLICABLE AT DATE OF MANUFACTURE.", 135), ("CAUTION: TO PREVENT ELECTRIC SHOCK, DO NOT REMOVE BACK.", 146),
            ("NO USER-SERVICEABLE PARTS INSIDE.   REFER SERVICING TO", 146), ("QUALIFIED SERVICE PERSONNEL.", 75), ("WARNING: SHOCK HAZARD-DO NOT OPEN.", 100), ("AVIS: RISQUE DE CHOC ELECTRIQUE-NE PAS OUVRIR.", 121))  # fmt: skip
    for i, (t, w) in enumerate(rows):
        s.text(12, 6.6 + 4.55 * i, t, 3.1, w, "Helvetica")
    return s.relief(0.24)


# --- keytops ------------------------------------------------------------------


def key_top(k, w, h):
    """k["top"] is a list of (kind, x, y, size, value) in mm from the upper left corner of the keytop."""
    s = Sheet(w, h, 9, tuple(k["bg"]))
    red = (190, 52, 62)
    for kind, x, y, q, v in k["top"]:
        if kind in ("t", "b"):
            f = {"t": BOLD, "b": SANS}[kind]
            s.text(x, y, v, q * 1.14, None, f, INK)
            if kind == "t":  # the real print is a little fatter
                s.text(x + 0.09, y, v, q * 1.14, None, f, INK)
        elif kind == "arrow":  # line arrow; v is its direction, q its length
            dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[v]
            s.line([(x, y), (x + dx * q * 0.8, y + dy * q * 0.8)], 0.58, INK)
            a, b = (x + dx * q, y + dy * q), (x + dx * (q - 2.4), y + dy * (q - 2.4))
            s.poly([a, (b[0] - dy * 1.3, b[1] + dx * 1.3), (b[0] + dy * 1.3, b[1] - dx * 1.3)], INK)
        elif kind == "line":
            s.line(v, q, INK)
        elif kind == "dot":
            s.disc(x, y, q, (40, 38, 36))
        elif kind == "shift":
            s.line([(x + 1.6, y), (x + 3.2, y + 1.9), (x + 2.3, y + 1.9), (x + 2.3, y + 3.9), (x + 0.9, y + 3.9), (x + 0.9, y + 1.9), (x, y + 1.9), (x + 1.6, y)], 0.45, INK)
        elif kind == "A":
            a = [marks.AMIGA[0], marks.AMIGA[1]]
            s.mark(a, x, y - q, q / 0.242, red)
            if v:  # the right-hand key has only the outline
                from PIL import ImageFilter

                m = art.Image.new("L", s.im.size, 0)
                t = Sheet(w, h, 9)
                t.mark(a, x, y - q, q / 0.242)
                m = t.im.filter(ImageFilter.MinFilter(2 * round(0.23 * s.k) // 2 * 2 + 1))
                s.im.paste(tuple(k["bg"]), (0, 0), m)
    return s.done()


def shelves(pics, width, pad):
    """Order for the atlas: each shelf starts with the tallest picture left and is filled with the tallest that still fit."""
    left = sorted(pics.items(), key=lambda q: -q[1].height)
    x = pad
    while left:
        i = next((i for i, (_n, p) in enumerate(left) if x + p.width + pad <= width), None)
        if i is None:
            x = pad
            continue
        x += left[i][1].width + pad
        yield left.pop(i)


def artwork(a, keys, size):
    ribs(f"{a}/ribs")
    out, at, pics = {}, art.Atlas(2048, 2048, pad=5), {}

    def put(name, pic):
        pics[name] = pic

    for name, make in (("unit", plate_unit), ("badge", badge_amiga), ("kbd", plate_keyboard), ("monlab", plate_monitor), ("monbadge", badge_monitor),
                       ("tick", badge_tick), ("rocker", rocker), ("commodore", print_commodore), ("mode", rgb_mode), ("hazard", plate_hazard), ("warn", warning), ("mouselab", plate_mouse)):  # fmt: skip
        put(name, make())
    for n, w in PORTS.items():
        put(n, legend(n, 2.5, w, fat=0.12))
        put("i" + n, icon(n))
    for n, w in MON.items():
        put("m" + n, legend(n, 4.2 if n == "AUDIO" else 3.9, w, "Helvetica", 0.14, 0.26))
    for c in "12":
        put(c, digit(c))
    for n, pic in shelves(pics, 2048, 5):
        out[n] = (at.add(pic), pic.width / pic.height)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    ka = art.Atlas(2048, 1536, bg=(*WHITE, 255), pad=4)
    blank = {}
    for c in (WHITE, GREY):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[c] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["keys"] = [{"top": ka.add(key_top(k, *size(k))) if k["top"] else None, "blank": blank[tuple(k["bg"])]} for k in keys]
    at.im.save(f"{a}/a1000_decals.png")
    ka.im.convert("RGB").save(f"{a}/a1000_keys.png")
    return out
