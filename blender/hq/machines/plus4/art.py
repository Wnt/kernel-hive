"""Printed matter of the Commodore Plus/4 and its 1551 drive (Pillow only): badges, plates, port labels, key legends.

Marks are outlines from marks.py; the running text of plates and keys is in Nimbus Sans, the free
Helvetica, which is what the photographs show. The 1702's own prints come from c64/art.py unchanged.
Everything goes into c64_decals.png, the name commodore.materials() looks for, so that computer,
drive and monitor share one picture. Serial numbers are left blank.
"""

import math

import art
from machines.c64 import art as c64

from machines.c128 import symbols as c128_symbols
from machines.plus4 import marks

INK, SILVER, KEY, FKEY = (30, 29, 28), (222, 224, 230), (217, 211, 198), (136, 140, 139)
FRONT = (124, 129, 143)
HB, HM = "Nimbus Sans:bold", "Nimbus Sans"
BADGE = (145.0, 11.0)
STRIPES4 = [(48, 144, 216)] * 5 + [(58, 150, 62)] * 7 + [(182, 204, 60)] * 3 + [(252, 226, 28)] * 10 + [(246, 190, 46)] * 3 + [(224, 116, 54)] * 3 + [(206, 44, 58)] * 6
STRIPES1 = [(48, 128, 192)] * 5 + [(44, 124, 118)] + [(40, 128, 56)] * 7 + [(104, 154, 52)] * 3 + [(176, 182, 52)] * 2 + [(230, 192, 48)] * 6 + [(228, 128, 40)] * 3 + [(222, 64, 40)] * 11 + [(196, 32, 34)] * 3
SWATCH = c64.SWATCH | {"socket": "#5a5a5e", "dark": "#1a1918", "grey": "#8a8f90", "led4": "#5a1420", "pcb": "#6b7263", "gold": "#a98a5c", "seam": "#171615",
                       "cable": "#383735", "paddle": "#3a3937", "cream": "#d8cfb8", "rubber": "#26282b", "rfcore": "#5a322c", "ramp": "#262523", "zinc": "#b4b7b8"}


def sheet(w, h, bg, k):
    return c64.plate(w, h, bg, k)


def cap(d, k, x, y, s, size, ink, font=HM, anchor="ls", w=None, space=0.0, fat=0.0):
    """Text by its cap height in mm, baseline at (x, y) mm; `w` squeezes it to a measured width."""
    f, st = art.font(font, size / 0.729 * k), round(fat * k)
    if space:
        for c in s:
            d.text((x * k, y * k), c, font=f, fill=ink, anchor="ls", stroke_width=st, stroke_fill=ink)
            x += d.textlength(c, font=f) / k + space
        return
    if w is None:
        d.text((x * k, y * k), s, font=f, fill=ink, anchor=anchor, stroke_width=st, stroke_fill=ink)
        return
    n = d.textlength(s, font=f)
    t = art.Image.new("L", (round(n) + 4, round(size * k * 2)), 0)
    art.ImageDraw.Draw(t).text((2, size * k * 1.4), s, font=f, fill=255, anchor="ls")
    t = t.resize((round(w * k), t.height), art.Image.LANCZOS)
    d._image.paste(ink, (round(x * k), round((y - size * 1.4) * k)), t)


def badge4():
    """Name strip in the recess above the function keys, laid out in the pixels of .../267855432066/01.webp."""
    im, d, k = sheet(*BADGE, (57, 56, 60), 13.5)
    q = BADGE[0] / 646

    def put(mask, x0, y0, x1, y1):
        marks.put(im, mask, (x0 - 250) * q * k, (y0 - 283.6) * q * k, (x1 - x0) * q * k, (y1 - y0) * q * k, SILVER)

    put(marks.emblem(2), 256.5, 289, 292.5, 323)
    put(marks.word(1, 34), 299, 296.6, 507, 315)
    put(marks.strip4(2), 778.8, 299.2, 889, 322.6)
    for i, c in enumerate(STRIPES4):
        x = 514.6 + 6.97 * i
        d.rectangle((round((x - 250) * q * k), (299.6 - 283.6) * q * k, round((x + 3.7 - 250) * q * k), (321.4 - 283.6) * q * k), fill=c)
    return c64.done(im)


def badge1551():
    """Name strip of the drive, in the pixels of open-sources-2026-12-22/plus4/ch-32124-105735.jpg."""
    im, d, k = sheet(188, 20.5, (45, 44, 42), 10)
    q = 1 / 3.71

    def put(mask, x0, y0, x1, y1):
        marks.put(im, mask, (x0 - 25) * q * k, (y0 - 37) * q * k, (x1 - x0) * q * k, (y1 - y0) * q * k, (218, 217, 212))

    put(marks.emblem(2), 45.5, 60, 80.5, 95.5)
    put(marks.word(1), 89.3, 64.5, 316, 88.6)
    put(marks.n1551(1), 619.6, 68.2, 705, 95.6)
    for i, c in enumerate(STRIPES1):
        x = 326 + 6.93 * i
        d.rectangle((round((x - 25) * q * k), (64.5 - 37) * q * k, round((x + 4 - 25) * q * k), (90 - 37) * q * k), fill=c)
    return c64.done(im)


def plate4():
    """White rating plate, 50 mm square, in the pixels of .../267855432066/12.webp; the number stays blank."""
    q = 50 / 800
    im, d, k = sheet(50, 50, (226, 227, 233), 12)
    ink = (62, 56, 68)

    def P(x, y):
        return (x - 446) * q, (y - 248) * q

    def text(x, y, s, size, w):
        a, b = P(x, y)
        cap(d, k, a, b, s, size * q, ink, HM, w=w * q)

    def rule(x0, y0, x1, y1, t=2.5):
        (a, b), (c, e) = P(x0, y0), P(x1, y1)
        d.line((a * k, b * k, c * k, e * k), fill=ink, width=max(1, round(t * q * k)))

    for m, x0, y0, x1, y1 in ((marks.emblem(2), 484, 277, 645, 423), (marks.plus4(1), 968, 279, 1206, 334)):
        a, b = P(x0, y0)
        marks.put(im, m, a * k, b * k, (x1 - x0) * q * k, (y1 - y0) * q * k, ink)
    text(699, 295, "264", 21, 58)
    text(698, 331, "series", 21, 101)
    text(851, 331, "Model", 22, 99)
    text(1019, 398, "5V", 24, 40)
    text(1139, 398, "1.7A", 24, 70)
    text(850, 441, "Power", 22, 105)
    text(1020, 441, "9V", 24, 41)
    text(1170, 441, "1A", 24, 38)
    for x0, x1, y in ((1080, 1126, 381), (1080, 1090, 391), (1097, 1108, 391), (1115, 1126, 391)):
        rule(x0, y, x1, y)
    wave = [P(1080 + 47 * i / 20, 431 - 7 * math.sin(math.tau * i / 20)) for i in range(21)]
    d.line([(a * k, b * k) for a, b in wave], fill=ink, width=round(3 * q * k))
    text(479, 543, "Serial No.", 22, 168)
    for x0, y0, x1, y1 in ((680, 262, 678, 440), (828, 280, 828, 333), (698, 351, 1209, 352), (480, 457, 1210, 458), (478, 560, 1213, 561), (476, 664, 1213, 665), (474, 740, 1213, 740)):
        rule(x0, y0, x1, y1)
    for x0, y0, x1, y1 in ((678, 473, 1211, 473), (678, 544, 1211, 544), (678, 473, 678, 544), (1211, 473, 1211, 544)):
        rule(x0, y0, x1, y1, 1.6)
    text(478, 602, "Attempted repair by unauthorized persons", 21, 736)
    text(478, 646, "voids warranty.", 21, 260)
    text(934, 646, "Made in W-Germany", 15, 277)
    text(475, 714, "Funkentstört n. DBP-Vfg. 1046/84", 30, 742)
    text(1067, 1026, "255042-34", 14, 149)
    return c64.done(im)


def tag(w, h, k=10.5, bg=(38, 36, 34)):
    return sheet(w, h, bg, k)


def plate1551():
    """Black rating plate of the drive, in the pixels of .../plus4/ch-32124-119799.jpg; number blank."""
    im, d, k = tag(48.6, 38)
    q, ink = 48.6 / 226, (224, 222, 216)

    def text(x, y, s, size, w, font=HM):
        cap(d, k, (x - 290) * q, (y - 77) * q, s, size * q, ink, font, w=w * q)

    def P(x, y):
        return (x - 290) * q * k, (y - 77) * q * k

    d.rectangle((*P(300, 86), *P(507, 239)), outline=ink, width=round(0.22 * k))
    for y in (105, 149, 167, 191):
        d.line((*P(300, y), *P(507, y)), fill=ink, width=round(0.2 * k))
    marks.put(im, marks.emblem(1), *P(337, 88.5), 17 * q * k, 14 * q * k, ink)
    marks.put(im, marks.word(1), *P(358, 88.5), 111 * q * k, 13 * q * k, ink)
    text(326, 120, "Single Drive Floppy Disk", 9, 153)
    text(326, 145, "Model 1551", 18, 156, HB)
    text(306, 164, "Power", 9, 42)
    text(357, 164, "220V~", 9, 47)
    text(412, 164, "250mA", 9, 45)
    text(467, 164, "50Hz", 9, 34)
    text(306, 189, "Serial No.", 9, 55)
    d.rectangle((*P(363, 171), *P(499, 188)), fill=ink)
    for y, s, w in ((203, "Attempted repair by", 92), (213, "unauthorized persons", 99), (224, "voids warranty.", 72), (235, "IKA    Made in Japan", 100)):
        text(308, y, s, 7, w)
    text(380, 250, "255050-24", 6, 47)
    return c64.done(im)


def warning1551():
    im, d, k = tag(53, 20.4)
    q, ink = 53 / 247, (224, 222, 216)
    for x, y, s, size, w in ((749, 101, "WARNING", 12, 94), (683, 120, "FOR CONTINUED PROTECTION AGAINST", 10, 226), (682, 138, "FIRE, REPLACE ONLY WITH SAME TYPE", 10, 226),
                             (681, 157, "AND RATINGS OF FUSE T500mA 250V", 10, 228), (774, 169, "1010019-04", 5, 43)):  # fmt: skip
        cap(d, k, (x - 670) * q, (y - 80) * q, s, size * q, ink, HB, w=w * q)
    return c64.done(im)


def funk1551():
    im, d, k = tag(50.7, 20)
    q, ink = 50.7 / 236, (224, 222, 216)
    d.rectangle((1 * k, 0.9 * k, 49.6 * k, 17 * k), outline=ink, width=round(0.2 * k))
    cap(d, k, (688 - 678) * q, (227 - 194) * q, "Funkentstört nach", 17 * q, ink, w=217 * q)
    cap(d, k, (688 - 678) * q, (262 - 194) * q, "DBP Vfg. 1046/84", 17 * q, ink, w=217 * q)
    cap(d, k, (776 - 678) * q, (285 - 194) * q, "255054-02", 5 * q, ink, w=38 * q)
    return c64.done(im)


def raised(s, h, w, space=1.0, k=22):
    """Moulded lettering: the letters in case colour, lit on the upper edges, in shadow on the lower."""
    f = art.font(HM, h / 0.729 * k)
    n = [f.getlength(c) + space * k for c in s]
    m = art.Image.new("L", (round(sum(n)) + 2 * k, round(h * k * 1.5)), 0)
    d, x = art.ImageDraw.Draw(m), k
    for c, a in zip(s, n, strict=True):
        d.text((x, h * k * 1.25), c, font=f, fill=255, anchor="ls", stroke_width=round(0.05 * k), stroke_fill=255)
        x += a
    im = art.Image.new("RGBA", m.size, (70, 67, 63, 0))
    o = round(0.16 * k)
    for dx, dy, c, a in ((o, o, (24, 23, 22), 230), (-o, -o, (122, 118, 111), 200), (0, 0, (74, 71, 66), 255)):
        im.paste((*c, a), (dx, dy), m.point(lambda v, a=a: v * a // 255))
    return im.resize((round(w * 16), round(h * 1.5 * 16)), art.Image.LANCZOS)


PORTS = {"POWER": 12.6, "SERIAL": 13.0, "CASSETTE": 11.6, "USER PORT": 22, "MEMORY EXPANSION": 39, "JOY 0": 10.6, "JOY 1": 10.6, "VIDEO": 11.6,
         "RESET": 7.4, "OFF": 4.0, "ON": 3.0, "RF": 3.6, "H-L": 4.6}  # fmt: skip


def edge50():
    """Mating face of a 50-way edge socket: two rows of 25 gold springs in a black body (.../257884241295/05.webp)."""
    im, d, k = sheet(48.4, 9.2, (22, 22, 24), 12)
    d.rectangle((1.6 * k, 1.4 * k, 46.8 * k, 7.8 * k), fill=(6, 6, 7))
    for i in range(25):
        x = 24.2 + (i - 12) * 1.78
        for y0, y1 in ((1.7, 4.0), (5.0, 7.3)):
            d.rectangle(((x - 0.55) * k, y0 * k, (x + 0.55) * k, y1 * k), fill=(150, 116, 58))
            d.rectangle(((x - 0.3) * k, y0 * k, (x + 0.35) * k, y1 * k), fill=(206, 166, 92))
        if i:
            d.rectangle(((x - 1.0) * k, 1.4 * k, (x - 0.78) * k, 7.8 * k), fill=(44, 44, 47))
    d.rectangle((1.6 * k, 4.25 * k, 46.8 * k, 4.8 * k), fill=(4, 4, 5))
    return c64.done(im)


def springs():
    """Shield springs behind the three windows of the 1551's plug."""
    im, d, k = sheet(10.4, 8.2, (20, 20, 20), 10)
    for i in range(3):
        for j in range(24):
            t = j / 23
            v = round(70 + 150 * math.sin(math.pi * t) ** 1.5)
            x = 0.4 + i * 3.3 + 3.0 * t
            d.rectangle((x * k, 0.5 * k, (x + 0.2) * k, 7.7 * k), fill=(v, v, v - 6))
    return c64.done(im)


def on_black(pic):
    """Opaque, on the colour of the black parts: the far bake shows the clear pixels of a loose print white."""
    out = art.Image.new("RGBA", pic.size, (31, 31, 32, 255))
    out.alpha_composite(pic.convert("RGBA"))
    return out


def fusecap():
    """Print on the drive's fuse holder: arrow above, FUSE below with the letters' feet to the middle."""
    n, ink = 480, (226, 226, 222, 255)
    im = art.Image.new("RGBA", (n, n), (*ink[:3], 0))
    d, c = art.ImageDraw.Draw(im), n / 2
    d.arc((44, 44, n - 44, n - 44), 232, 300, fill=ink, width=16)
    d.polygon([(100, 118), (152, 62), (164, 116)], fill=ink)
    f = art.font(HB, 72)
    for i, s in enumerate("FUSE"):
        a = 38 + 24 * i  # clockwise from the right, y down
        t = art.Image.new("L", (110, 110), 0)
        art.ImageDraw.Draw(t).text((55, 55), s, font=f, fill=255, anchor="mm")
        t = t.rotate(-90 - a, art.Image.BICUBIC)
        im.paste(ink, (round(c + 184 * math.cos(math.radians(a)) - 55), round(c + 184 * math.sin(math.radians(a)) - 55)), t)
    for w, h in ((96, 14), (14, 96)):
        d.rectangle((c - w / 2, c - h / 2, c + w / 2, c + h / 2), fill=(4, 4, 4, 255))
    return im.resize((200, 200), art.Image.LANCZOS)


def emblem_plate(bg, ink, edge):
    im, d, k = sheet(28, 28, bg, 9)
    d.rounded_rectangle((0.3 * k, 0.3 * k, 27.7 * k, 27.7 * k), 2.2 * k, outline=edge, width=round(0.35 * k))
    for o, c in ((-0.22, edge), (0.22, tuple(v + 26 for v in ink)), (0, ink)):
        marks.put(im, marks.emblem(2), (2.6 + o) * k, (3.7 + o) * k, 22.9 * k, 20.6 * k, c)
    return c64.done(im)


# --- keys ---------------------------------------------------------------------

SOLID = {"disc", "ring", "spade", "heart", "diam", "club"}


def symbol(d, x, y, s, name, lw):
    """Playing-card signs, disc and ring stand free on this machine, without the C64's box."""

    def dot(a, b, q, ink=FRONT):
        d.ellipse((x + (a - q) * s, y + (b - q) * s, x + (a + q) * s, y + (b + q) * s), fill=ink)

    def poly(*p):
        d.polygon([(x + a * s, y + b * s) for a, b in p], fill=FRONT)

    if name == "disc":
        dot(0.5, 0.5, 0.48)
    if name == "ring":
        d.ellipse((x, y, x + s, y + s), outline=FRONT, width=lw)
    if name == "heart":
        dot(0.27, 0.3, 0.25)
        dot(0.73, 0.3, 0.25)
        poly((0.05, 0.42), (0.95, 0.42), (0.5, 1))
    if name == "spade":
        dot(0.27, 0.6, 0.24)
        dot(0.73, 0.6, 0.24)
        poly((0.05, 0.52), (0.95, 0.52), (0.5, 0))
        poly((0.5, 0.5), (0.68, 1), (0.32, 1))
    if name == "club":
        for a, b in ((0.5, 0.25), (0.23, 0.6), (0.77, 0.6)):
            dot(a, b, 0.24)
        poly((0.5, 0.4), (0.66, 1), (0.34, 1))
    if name == "diam":
        poly((0.5, 0.08), (0.9, 0.5), (0.5, 0.92), (0.1, 0.5))


def script_pi(d, k, x, y):
    """The slanted pi with a waved bar beside the left arrow, 3.3 x 2.7 mm."""

    def brush(pts):
        for a, b, w in pts:
            d.ellipse(((x + a - w / 2) * k, (y + b - w / 2) * k, (x + a + w / 2) * k, (y + b + w / 2) * k), fill=FRONT)

    n = 60
    brush([(0.15 + 3.05 * t / n, 0.42 - 0.26 * math.sin(min(1, t / n * 2.2) * math.pi / 2) + 0.05 * math.sin(t / n * 6), 0.44) for t in range(n + 1)])
    brush([(1.25 - 0.95 * t / n, 0.3 + 2.2 * t / n, 0.32 + 0.12 * t / n) for t in range(n + 1)])
    brush([(2.35 - 0.42 * math.sin(t / n * math.pi / 2), 0.3 + 1.9 * t / n, 0.42) for t in range(n + 1)])
    brush([(1.93 + 0.75 * t / n, 2.2 + 0.28 * math.sin(t / n * math.pi), 0.36 - 0.12 * t / n) for t in range(n + 1)])


def face(w, h, bg, draw, ppm=11.0):
    ss = 3
    k = ppm * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    draw(art.ImageDraw.Draw(im), k)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def top(key, w, h):
    """Legends sit in the upper left corner of the key top; places from .../267855432066/02.webp."""
    s = key["top"]

    def draw(d, k):
        x = 1.5
        if s == "C=":
            marks.put(d._image, marks.emblem(1), x * k, 1.5 * k, 5.2 * k, 4.6 * k, INK)
        elif s == "up0":
            cap(d, k, x + 1.6, 9.0, "0", 3.4, INK, HM, "ms", fat=0.08)
            d.line(((x + 0.5) * k, 8.8 * k, (x + 2.7) * k, 5.8 * k), fill=INK, width=round(0.34 * k))
            art.arrow(d, (x - 0.2) * k, 1.1 * k, 3.6 * k, "u", INK, round(0.5 * k))
        elif s == "*":  # six arms on this machine
            for q in range(3):
                c, e = 1.75 * math.cos(math.pi * q / 3), 1.75 * math.sin(math.pi * q / 3)
                d.line(((3.9 - c) * k, (3.7 - e) * k, (3.9 + c) * k, (3.7 + e) * k), fill=INK, width=round(0.55 * k))
        elif len(s) == 1 and s in "+-=@£":
            cap(d, k, x + 0.5, 5.6, s.replace("-", "–"), 4.0 if s != "@" else 3.5, INK, HM, fat=0.15 if s != "@" else 0.03)
        elif len(s) == 1:
            cap(d, k, x, 6.0, s, 4.4, INK, HM, fat=0.15)
        elif len(s) == 3 and s[1] == "\n":
            cap(d, k, x + 1.6, 4.0 if s[0] in "[]" else 4.6, s[0], 3.0 if s[0] in "[]" else 3.3, INK, HM, "ms", fat=0.08)
            cap(d, k, x + 1.6, 9.2 if s[2].isdigit() else 8.8, s[2], 3.4, INK, HM, "ms", fat=0.08)
        else:
            for i, t in enumerate(s.split("\n")):
                cap(d, k, x + key.get("dx", 0), 3.9 + 3.5 * i, t, 2.3, INK, HM, space=0.3, fat=0.05)

    return face(w, h, KEY, draw)


def front(key, w, h):
    s = key["front"]

    def draw(d, k):
        if s in c128_symbols.GFX:  # the same pairs as on the C128, compared key by key
            b, gap, y = 3.0, 1.0, 2.15
            for i, n in enumerate(c128_symbols.GFX[s].split()):
                at = ((w / 2 - b - gap / 2 + i * (b + gap)) * k, y * k, b * k)
                if n in SOLID:
                    symbol(d, *at, n, round(0.26 * k))
                else:
                    c128_symbols.symbol(d, *at, n, FRONT, KEY, round(0.24 * k))
        elif s == "pi":
            script_pi(d, k, w / 2 - 3.8, 2.4)
            x, y = w / 2 + 0.3, 3.75
            for p in (((x, y), (x + 3.5, y)), ((x + 1.2, y - 0.95), (x, y), (x + 1.2, y + 0.95))):
                d.line([(a * k, b * k) for a, b in p], fill=FRONT, width=round(0.36 * k), joint="curve")
        else:
            for i, t in enumerate(s.split("\n")):
                cap(d, k, 3.7 + 1.1 * i, 4.3 + 3.1 * i, t, 2.25, FRONT, HM, fat=0.07)

    return face(w, h, KEY, draw)


def fkey(s, w, h):
    def draw(d, k):
        cap(d, k, 0.8, 3.7, s, 2.7, (14, 15, 16), HM, space=0.25, fat=0.12)

    return face(w, h, FKEY, draw)


def artwork(a, keys, top_size, front_size, fkeys):
    out = {}
    at = art.Atlas(2048, 2048, pad=5)

    def put(name, pic):
        out[name] = (at.add(pic.convert("RGBA")), pic.width / pic.height)

    label = c64.label1702()  # tall ones first: the atlas fills shelf by shelf
    put("rear1702", label.resize((round(label.width * 0.86), round(label.height * 0.86)), art.Image.LANCZOS))
    put("jacks1702", c64.jacks1702())
    put("plate4", plate4())
    put("plate1551", plate1551())
    put("warning1551", warning1551())
    put("funk1551", funk1551())
    put("badge4", badge4())
    put("badge1551", badge1551())
    put("embdrive", emblem_plate((49, 48, 46), (42, 41, 40), (28, 27, 26)))
    put("embplug", emblem_plate((38, 37, 36), (62, 62, 62), (24, 23, 23)))
    put("fusecap", on_black(fusecap()))
    put("b1702", c64.badge1702())
    put("edge50", edge50())
    put("springs", springs())
    put("m1702", c64.tag1702())
    for s in ("VIDEO", "AUDIO", "POWER"):
        put("d" + s, c64.ink_only(s, 3.6, (44, 40, 38)))
    for s in ("TINT", "COLOR", "BRIGHT", "CONTRAST", "H.POSITION", "V.HOLD", "VOLUME"):  # behind the door of the 1702
        put("k" + s, c64.ink_only(s, 2.6, (134, 126, 114)))
    for s in ("I-on", "O-off"):
        put(s, on_black(c64.ink_only(s, 4.4, (226, 226, 222))))
    for s, w in PORTS.items():
        put(s, raised(s, 1.9, w, 0.35 if s == "CASSETTE" else 1.0))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/c64_decals.png")

    ka = art.Atlas(2048, 2048, bg=(*KEY, 255), pad=4)
    blank = {}
    for c in (KEY, FKEY):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[c] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["keys"] = [{"top": ka.add(top(q, *top_size(q["w"]))) if q["top"] else None,
                    "front": ka.add(front(q, *front_size(q["w"]))) if q["front"] else None} for q in keys]  # fmt: skip
    out["fkeys"] = [ka.add(fkey(*q)) for q in fkeys]
    out["blank"], out["fblank"] = blank[KEY], blank[FKEY]
    ka.im.convert("RGB").save(f"{a}/plus4_keys.png")
    return out
