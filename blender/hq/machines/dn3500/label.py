"""The maker's long label over the slots of the Apollo DN3500, 193 x 25 mm. Measures are pixels of the close photo, 7.07 to a millimetre.
The serial number and its bar code are left out."""

import art

from machines.dn3500.art import BOLD, fit, INK, rounded, SANS

K = 10 / 7.07
PALE = (250, 250, 247)
MEDIUM = "Helvetica Neue:style=Medium"


def at(x, y):
    return (x - 25) * K, (y - 57) * K


class Pen:
    """Strokes of even width with square ends, drawn big and set down in one colour."""

    def __init__(self, x0, y0, x1, y1, wide, big=6):
        self.o, self.k, self.wide, self.big = (x0, y0), K * big, wide, big
        self.im = art.Image.new("L", (round((x1 - x0) * self.k), round((y1 - y0) * self.k)), 0)
        self.d = art.ImageDraw.Draw(self.im)

    def bar(self, x0, y0, x1, y1):
        (a, b), k = self.o, self.k
        self.d.rectangle(((x0 - a) * k, (y0 - b) * k, (x1 - a) * k, (y1 - b) * k), fill=255)

    def arc(self, x, y, r, a=0, b=360, ry=None):
        """Part of a ring round (x, y), outer radius r; degrees clockwise from the right."""
        (p, q), k, ry = self.o, self.k, ry or r
        box = ((x - r - p) * k, (y - ry - q) * k, (x + r - p) * k, (y + ry - q) * k)
        self.d.arc(box, a, b, fill=255, width=round(self.wide * k))

    def set(self, im, ink):
        t = self.im.resize((self.im.width // self.big, self.im.height // self.big), art.Image.LANCZOS)
        x, y = at(*self.o)
        im.paste(art.Image.new("RGB", t.size, ink), (round(x), round(y)), t)


def name(im):
    """The words "apollo computer inc." on one line: rings, bars and arches of one size, as in the photo."""
    p = Pen(44, 74, 338, 112, 3.2)
    base, r = 101.8, 8.8
    y, top, w = base - r, base - 2 * r, 3.2

    def stem(x, a, b):
        p.bar(x, a, x + w, b)

    def arch(x, wide):  # from the stem at x to the stem at x + wide
        h = (wide + w) / 2
        p.arc(x + h, top + h, h, 180, 360)
        stem(x, top, base)
        stem(x + wide, top + h, base)

    for x in (56.1, 77.0, 127.2, 172.4, 218.0):  # a, p, o; then o and p of the second word
        p.arc(x, y, r)
    stem(62.0, top, base)
    stem(68.2, top, base + 5.4)
    p.arc(98.0, y, r)
    stem(108.6, 80.0, base)
    stem(113.6, 80.0, base)
    p.arc(155.4, y, r, 48, 312)
    arch(183.8, 9.2)
    arch(193.0, 9.2)
    stem(209.2, top, base + 5.4)
    h = 6.6  # u: the arch turned over
    p.arc(230.0 + h, base - h, h, 0, 180)
    stem(230.0, top, base - h)
    stem(230.0 + 2 * h - w, top, base)
    stem(248.2, 80.0, base)
    p.bar(245.2, top, 254.2, top + 2.6)
    p.arc(263.6, y, r, 40, 360)
    p.bar(255.6, y - 1.2, 272.4, y + 1.4)
    stem(274.4, top, base)
    p.arc(282.0, top + 7.6, 7.6, 180, 262)
    stem(289.6, top, base)
    p.bar(289.6, 79.4, 292.8, 82.6)
    arch(296.4, 10.0)
    p.arc(320.0, y, r, 48, 312)
    p.bar(330.6, base - 3.2, 333.8, base)
    p.set(im, INK)


def gs(im):
    """The two letters of the safety mark: the S stands a step higher than the G and runs into it."""
    q = lambda v: v / 4  # noqa: E731  read off the photo four times enlarged
    p = Pen(1118, 100, 1198, 166, q(42))

    def bar(x0, y0, x1, y1):
        p.bar(1030 + q(x0), 85 + q(y0), 1030 + q(x1), 85 + q(y1))

    def arc(x, y, r, a, b):
        p.arc(1030 + q(x), 85 + q(y), q(r), a, b)

    arc(445, 228, 83, 90, 270)
    bar(444, 145, 498, 187)
    bar(444, 269, 493, 311)
    bar(451, 207, 493, 311)
    bar(432, 207, 498, 240)
    arc(546, 124, 46, 90, 270)
    bar(545, 78, 600, 120)
    bar(545, 142, 598, 170)
    arc(598, 195, 53, 270, 90)
    bar(545, 142, 598, 184)
    bar(500, 206, 598, 248)
    p.set(im, INK)
    d = art.ImageDraw.Draw(im)
    (x0, y0), (x1, y1) = at(1118, 102.5), at(1195.5, 165.5)
    d.rounded_rectangle((x0, y0, x1, y1), 28, outline=INK, width=2, corners=(False, True, True, True))
    for i, s in enumerate(("geprüfte", "Sicherheit")):
        fit(im, s, BOLD, (*at(1156, 148.5 + 6 * i), *at(1182 + 2 * i, 153.5 + 6 * i)), INK)


def marks(im):
    """Test marks at the right end of the label."""
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((*at(1041, 98), *at(1202, 171)), 6, outline=INK, width=2)
    d.polygon([at(1047, 137), at(1049, 124), at(1112, 109), at(1104, 148), at(1047, 148)], fill=INK)
    d.polygon([at(1064, 116), at(1065, 109), at(1086, 105), at(1085, 112)], fill=INK)
    d.rectangle((*at(1050, 137), *at(1062, 160)), fill=INK)
    d.rectangle((*at(1064, 149.5), *at(1104, 160.5)), fill=INK)
    for a, b in (
        ((1062, 125), (1062, 148)),
        ((1074, 105), (1074, 133)),
        ((1088, 121), (1086, 148)),
        ((1097, 114), (1093, 140)),
    ):
        d.line((*at(*a), *at(*b)), fill=PALE, width=2)
    fit(im, "RHEINLAND", BOLD, (*at(1066, 151.5), *at(1102, 158.5)), PALE)
    gs(im)
    x, y = at(1257, 115)
    d.ellipse((x - 32, y - 32, x + 32, y + 32), outline=INK, width=5)
    fit(im, "U", BOLD, (x - 18, y - 21, x + 2, y + 6), INK)
    fit(im, "L", BOLD, (x + 1, y - 6, x + 17, y + 21), INK)
    x, y = at(1253, 202)
    d.arc((x - 30, y - 30, x + 30, y + 30), 40, 320, fill=INK, width=8)
    fit(im, "SA", BOLD, (x - 16, y - 13, x + 22, y + 13), INK)
    for i, s in enumerate(("LISTED", "EDP", "EQUIP.")):
        fit(im, s, SANS, (*at(1296, 82 + 17 * i), *at(1296 + (22 if s == "EDP" else 45), 95 + 17 * i)), INK)
    for a, b, c, e in ((1296, 134, 1326, 145), (1296, 196, 1340, 207)):  # figures that no photo lets one read
        d.rectangle((*at(a, b), *at(c, e)), fill=(150, 150, 146))


def maker():
    im = rounded(1930, 250, PALE, 10)

    def put(s, spec, x0, y0, x1, y1):
        fit(im, s, spec, (*at(x0, y0), None if x1 is None else at(x1, 0)[0], at(0, y1)[1]), INK)

    name(im)
    put("MODEL NO.", SANS, 49, 128, 158, 141)
    put("DOMAIN SERIES 3500", MEDIUM, 199, 117, 507, 139)
    put("SERIAL NO.", SANS, 51, 183, 160, 196)
    put("V~100-120/220-240", SANS, 720, 69, 920, 86)
    put("A 7.0/3.5", SANS, 719, 102, 811, 118)
    put("MADE IN USA", SANS, 719, 153, 833, 166)
    put("Hz 50-60", SANS, 948, 67, 1038, 83)
    put("W 350", SANS, 948, 101, 1014, 116)
    put("01", SANS, 949, 134, 969, 150)
    for n, x in ((7, 260), (6, 405), (5, 546), (4, 689), (3, 835), (2, 979), (1, 1122)):
        put(str(n), SANS, x - (4 if n == 1 else 8), 203, None, 227)
    marks(im)
    return im
