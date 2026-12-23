"""Artwork for the inside of the Atari 800XL: both sides of the main board, the back of the keyboard and the labels of
small parts. Everything is drawn from atari800xl_layout.py; no photo goes in."""

import math
import random

import art
import bits
from c64_art import face
from machines import atari800xl_art as closed
from machines import atari800xl_layout as lay

FONT = "BarlowSemi-Medium.ttf"
SILK = (214, 224, 214)
MASK, COPPER, POUR = (38, 98, 78), (86, 164, 138), (76, 154, 128)
BMASK, BCOPPER, BPOUR = (74, 160, 122), (160, 232, 204), (150, 226, 196)
TIN, PAD, HOLE = (182, 184, 182), (188, 190, 186), (24, 34, 30)
PPM = 9.0
KB = (-168.0, 134.0, -99.5, 9.0)  # keyboard board on the key plane: left, right, front, rear (mm)
KPPM = 6.2

EXTRA = {
    "orange": (196, 122, 40), "tan": (190, 150, 106), "navy": (28, 34, 62), "teal": (34, 122, 104), "brown": (124, 72, 46),
    "ribbon": (214, 212, 204), "cream": (213, 205, 179), "foam": (24, 24, 25),
    "sip": (164, 34, 30), "crystalgrey": (150, 148, 142), "led": (196, 24, 20), "zinc": (166, 170, 172), "mask": (82, 142, 98), "styrene": (196, 206, 196),
    "contact": (170, 140, 82), "stem": (52, 50, 48),
}  # fmt: skip


def offset(pts, d):
    """The polyline moved `d` to the right of its travel (y runs down), with mitred corners."""
    out = []
    for i, p in enumerate(pts):
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(pts):
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                ln = math.hypot(dx, dy) or 1
                n.append((-dy / ln, dx / ln))
        mx, my = sum(q[0] for q in n) / len(n), sum(q[1] for q in n) / len(n)
        k = d / max(0.35, mx * mx + my * my)
        out.append((p[0] + mx * k, p[1] + my * k))
    return out


def span(kind, x, y, turned, half=65):
    """The two pads of a lying part."""
    return [(x + s * half * (not turned), y + s * half * turned) for s in (-1, 1)]


def pins(chip):
    _, _, x, y, n, wide, _, turned, *_ = chip
    half = 76.2 if wide else 38.1
    for i in range(n // 2):
        a = (i - (n / 2 - 1) / 2) * 25.4
        for s in (-1, 1):
            yield (x + s * half, y + a) if turned else (x + a, y + s * half)


class Sheet:
    """A picture in the pixel frame of the layout."""

    def __init__(self, width, bg):
        x0, y0, x1, y1 = lay.PX
        self.k, self.o = width / (x1 - x0), (x0, y0)
        self.im = art.Image.new("RGB", (width, round((y1 - y0) * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, x, y):
        return (x - self.o[0]) * self.k, (y - self.o[1]) * self.k

    def rect(self, r, **kw):
        self.d.rectangle((*self.p(*r[:2]), *self.p(*r[2:])), **kw)

    def dot(self, x, y, r, c):
        self.d.ellipse((*self.p(x - r, y - r), *self.p(x + r, y + r)), fill=c)

    def copper(self, table, col):
        for pts, n, pitch, w in table:
            for i in range(n):
                q = [self.p(2 * x, 2 * y) for x, y in offset(pts, i * pitch)]
                self.d.line(q, fill=col, width=max(2, round(2 * w * self.k)), joint="curve")

    def pour(self, table, col, gap):
        for pts in table:
            q = [self.p(2 * x, 2 * y) for x, y in pts]
            self.d.polygon(q, fill=col)
            self.d.line([*q, q[0]], fill=gap, width=max(2, round(5 * self.k)))

    def word(self, x, y, s, mm, col=SILK, turn=0, mirror=False):
        f = face(FONT, mm * 10 * self.k * 1.35)
        x0, y0, x1, y1 = f.getbbox(s)
        t = art.Image.new("L", (x1 - x0 + 6, y1 - y0 + 6), 0)
        art.ImageDraw.Draw(t).text((3 - x0, 3 - y0), s, font=f, fill=255)
        if mirror:
            t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
        if turn:
            t = t.rotate(turn, expand=True)
        cx, cy = self.p(x, y)
        self.im.paste(col, (round(cx - t.width / 2), round(cy - t.height / 2)), t)

    def frame(self, x0, y0, x1, y1, w=3):
        self.rect((x0, y0, x1, y1), outline=SILK, width=max(2, round(w * self.k)))

    def grain(self, seed):
        """Slightly uneven solder mask."""
        rnd = random.Random(seed)
        w, h = self.im.size
        n = art.Image.new("L", (24, 14))
        n.putdata([rnd.randrange(104, 150) for _ in range(24 * 14)])
        n = n.resize((w, h), art.Image.BICUBIC)
        dark = art.Image.eval(self.im, lambda v: int(v * 0.86))
        self.im = art.Image.composite(self.im, dark, n.point(lambda v: min(255, max(0, (v - 90) * 4))))
        self.d = art.ImageDraw.Draw(self.im)


def pads():
    """(x, y, radius) of every soldered hole."""
    out = []
    for c in lay.CHIPS:
        out += [(x, y, 8.5) for x, y in pins(c)]
    for q in lay.SMALL:
        out += [(x, y, 9.5) for x, y in span(*q)]
    for x, y, dia in lay.CANS:
        g = 25 if dia > 8 else 12
        out += [(x - g, y, 9), (x + g, y, 9)]
    for x, y in lay.PACKS:
        out += [(x, y + (i - 4.5) * 25.4, 8) for i in range(10)]
    for x, y in lay.TRANSISTORS:
        out += [(x + i * 14, y, 7) for i in (-1, 0, 1)]
    for x, y, _ in lay.CRYSTALS:
        out += [(x + 72, y - 24, 8), (x + 72, y + 24, 8)]
    x, y, n = lay.CARTRIDGE
    out += [(x + (i - (n - 1) / 2) * 25.4, y + s * 26, 8) for i in range(n) for s in (-1, 1)]
    x, y, n = lay.KEYS
    out += [(x, y + (i - (n - 1) / 2) * 25.4, 9) for i in range(n)]
    out += [(x, 975, 13) for x in (1104, 1180, 1256, 1333)] + [(x, 270, 13) for x in (873, 921, 970)]
    x, _, n = lay.SIO
    out += [(x + (i - (n - 1) / 2) * 17, 352 + 32 * (i % 2), 8) for i in range(n)]
    for y in lay.PORTS:
        out += [(lay.CONTACTS + 26 * (i % 2), y + (i - 4) * 14, 7) for i in range(9)]
    out += [(1835 + a, b, 9) for a, b in ((-60, 330), (-30, 355), (0, 330), (30, 355), (60, 330))]
    out += [(626 + a, b, 9) for a, b in ((-60, 330), (-30, 372), (0, 340), (30, 372), (60, 330))]
    out += [(x, y, 9) for x in (262, 298) for y in (235, 285)]
    x, y = lay.TRIMMER
    return [*out, (x - 40, y, 9), (x + 30, y - 35, 9), (x + 30, y + 35, 9)]


def contacts(s, y1):
    x, n = lay.BUS
    s.rect((lay.OUTLINE[3][0], 200, lay.OUTLINE[4][0], 275), fill=(140, 136, 120))
    for i in range(n):
        q = x + (i - (n - 1) / 2) * 25.4
        s.rect((q - 8, 200, q + 8, y1), fill=(176, 178, 174))
        s.dot(q, y1 + 14, 9, PAD)
        s.dot(q, y1 + 14, 4, HOLE)


def drill(s):
    for x, y, r in lay.HOLES:
        s.dot(x, y, r + 5, TIN)
        s.dot(x, y, r, HOLE)
    for q in lay.SLOTS:
        s.rect(q, fill=HOLE)


def names(s):
    """Outlines and references in white, as far as they show beside the parts."""
    for c in lay.CHIPS:
        _, ref, x, y, n, wide, _, turned, *_ = c
        a, b = n / 4 * 25.4 + 12, (62 if wide else 32)
        if turned:
            s.frame(x - b, y - a, x + b, y + a)
            s.word(x - b - 26, y - a + 24, ref, 2.0, turn=90)
        else:
            s.frame(x - a, y - b, x + a, y + b)
            s.word(x - a - 20, y + b - 10, ref, 2.0, turn=90)
    count = {}
    for kind, x, y, turned in lay.SMALL:
        letter = {"o": "C", "e": "C", "s": "C", "t": "L", "b": "L", "d": "CR", "w": "W"}.get(kind, "R")
        count[letter] = count.get(letter, 0) + 1
        a, b = (16, 38) if turned else (38, 16)
        s.frame(x - a, y - b, x + a, y + b, 2)
        s.word(x + 24 * turned, y - 22 * (not turned), f"{letter}{count[letter]}", 1.35, turn=90 * turned)
    for x, y, dia in lay.CANS:
        r = dia * 5 + 5
        s.d.ellipse((*s.p(x - r, y - r), *s.p(x + r, y + r)), outline=SILK, width=3)
        s.word(x - r - 8, y - r, "+", 2.6)
    for t, x, y, mm, turn in (("J1", 3568, 370, 2.2, 0), ("13", 3085, 395, 1.8, 0), ("1", 3600, 395, 1.8, 0), ("J2", 1720, 330, 2.2, 0),
                              ("J5", 3664, 765, 2.2, 0), ("J6", 3664, 1160, 2.2, 0), ("J8", 3450, 1075, 2.2, 0), ("24", 3488, 1745, 1.8, 0),
                              ("S2", 830, 262, 2.0, 0), ("RN1", 3312, 1300, 1.8, 90), ("RN2", 3412, 1300, 1.8, 90), ("RN3", 3312, 1592, 1.8, 90),
                              ("RN4", 3412, 1592, 1.8, 90), ("R.F. MOD.", 1480, 350, 2.4, 0), ("R38", 262, 1770, 2.0, 0), ("Y1", 560, 800, 2.0, 0),
                              ("5", 3560, 860, 1.6, 0), ("1", 3560, 1030, 1.6, 0), ("5", 3560, 1258, 1.6, 0), ("1", 3560, 1430, 1.6, 0)):  # fmt: skip
        s.word(x, y, t, mm, turn=turn)
    s.frame(3400, 1125, 3478, 1745)
    s.frame(1730, 660, 2200, 782)


def board(top, back):
    s = Sheet(3072, MASK)
    s.pour(lay.POURS, POUR, (24, 70, 54))
    s.copper(lay.TOP, COPPER)
    rnd = random.Random(800)
    for c in lay.CHIPS:  # short ends that leave the pins
        for x, y in pins(c):
            if rnd.random() < 0.55:
                ln, sx = rnd.randrange(18, 48), 1 if y > c[3] else -1
                q = (
                    [(x, y), (x + rnd.choice((-14, 0, 0, 14)), y + sx * ln)]
                    if not c[7]
                    else [(x, y), (x + (1 if x > c[2] else -1) * ln, y + rnd.choice((-12, 0, 12)))]
                )
                s.d.line([s.p(*p) for p in q], fill=COPPER, width=max(2, round(3.4 * s.k)))
    for i in range(7):  # the memory rows are joined pin to pin
        for j in range(8):
            x, y = 468 + (j - 3.5) * 25.4, 702 + 127.1 * i
            s.d.line(
                [s.p(*p) for p in ((x, y + 38), (x, y + 52), (x + 12, y + 62), (x + 12, y + 78), (x, y + 89))],
                fill=COPPER,
                width=max(2, round(3.4 * s.k)),
            )
    s.grain(1)
    for r in lay.TINNED:
        s.rect(r, fill=TIN)
    contacts(s, 262)
    names(s)
    for x, y, r in [*pads(), *((2 * x, 2 * y, 8) for x, y in lay.VIAS)]:
        s.dot(x, y, r, PAD)
        s.dot(x, y, r * 0.45, HOLE)
    drill(s)
    s.im.save(top)
    s = Sheet(2048, BMASK)
    s.pour(lay.POURS_BACK, BPOUR, (56, 130, 98))
    s.copper(lay.BACK, BCOPPER)
    s.grain(2)
    for r in lay.TINNED_BACK:
        s.rect(r, fill=TIN)
    contacts(s, 292)
    for x, y, r in [*pads(), *((2 * x, 2 * y, 7) for x, y in lay.VIAS)]:
        s.dot(x, y, r * 1.05, (128, 132, 126))
        s.dot(x - r * 0.15, y - r * 0.2, r * 0.75, (206, 208, 204))
    for t, x, y, mm in (
        ("800XL", 2420, 1162, 2.4),
        ("CO61851  REV D", 2436, 1204, 2.4),
        ("GX-211  VO", 2420, 1246, 2.4),
        ("4284", 2404, 1284, 2.8),
    ):
        s.word(x, y, t, mm, (150, 214, 190), mirror=True)
    drill(s)
    s.im.save(back)


def label(w, h, lines, bg, ink, size, bar=False, notch=True):
    """Chip face, w x h mm with h along the pins; it reads along the pins, the notch at the left."""
    k = PPM * 2
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    mid = im.height / 2
    if notch:
        r = 1.2 * k
        d.ellipse((-r, mid - r, r, mid + r), fill=tuple(c // 2 for c in bg))
    if bar:
        d.rectangle((im.width * 0.17, 0, im.width * 0.2, im.height), fill=(116, 116, 116))
    f = face(FONT, size * k * 1.35)
    wide = max(d.textlength(s, font=f) for s in lines)
    x = im.width * 0.27 if bar else (im.width - wide) / 2 + 0.6 * k
    for i, s in enumerate(lines):
        d.text((x, mid + (i - (len(lines) - 1) / 2) * size * 1.35 * k), s, font=f, fill=ink, anchor="lm")
    return im.rotate(-90, expand=True).resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def strip(bg, bands, w=72, h=16):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in bands:
        d.rectangle((x0 * w, 0, x1 * w, h), fill=c)
    return im


def sticker(w, h, ppm, bg, rows, turn=0):
    """Flat label: rows of (text, x, y, size mm, colour)."""
    k = ppm * 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for s, x, y, mm, c in rows:
        d.text((x * k, y * k), s, font=face(FONT, mm * k * 1.35), fill=c, anchor="mm")
    im = im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)
    return im.rotate(turn, expand=True) if turn else im


def keyboard_back():
    """Solder side of the keyboard, as one sees it from below: the right-hand end of the keys is at the left."""
    x0, x1, y0, y1 = KB
    k = KPPM
    green, copper = (82, 142, 98), (164, 236, 196)
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), green)
    d = art.ImageDraw.Draw(im)

    def p(x, y):
        return (x1 - x) * k, (y1 - y) * k

    def line(pts, w):
        d.line([p(*q) for q in pts], fill=copper, width=max(1, round(w * k)), joint="curve")

    keys = [q for q in closed.keys() if q.name]
    rnd = random.Random(61)
    rows = [y - i * 0.95 + 2 for y, n in ((2.5, 5), (-20.5, 5), (-39.5, 6), (-58.5, 7), (-77.0, 8)) for i in range(n)]
    for i, y in enumerate(rows):  # bundles between the rows of keys, each to its place in the ribbon
        a, pin = x0 + 8 + rnd.randrange(0, 60), -17 - i * 23 / (len(rows) - 1) * 2.54
        m, j = rnd.randrange(-90, 60), 1.4 * (i % 2) * (y < -30)
        line([(a, y + j * 0.3), (m, y + j * 0.3), (m + 1, y), (119 - abs(y - pin), y), (119, pin), (123, pin)], 0.42)
    for i, q in enumerate(keys):
        x, y = q.x + q.w / 2, -(q.y + q.h / 2)
        line([(x - 3.4, y - 1.4), (x - 3.4, y - 6)], 0.45)
        line([(x + 3.4, y + 1.6), (x + 3.4, y + 6.4), (x + 6, y + 8)], 0.45)
        if i % 3:
            line([(x - 3, y + 1.6), (x + 3, y + 1.6)], 1.7)
        for dx, dy in ((-3.4, 1.6), (3.4, 1.6), (-3.4, -1.4), (3.4, -1.4), *(((8.2, 4.4),) if i % 2 else ())):
            cx, cy = p(x + dx, y + dy)
            r = 1.05 * k
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(92, 92, 86))
            d.ellipse((cx - r * 0.7, cy - r * 0.8, cx + r * 0.5, cy + r * 0.4), fill=(214, 214, 208))
        d.text(p(x + 7.4, y - 0.6), str(i + 1), font=face(FONT, 1.9 * k * 1.35), fill=(200, 214, 200), anchor="mm")
    for i in range(24):  # where the ribbon leaves
        cx, cy = p(123, -17 - i * 2.54)
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(210, 210, 204))
    line([(-160, -9), (-160, -20), (-152, -34), (-152, -52), (-146, -66)], 2.4)
    line([(-165, -5), (-165, -90), (-158, -97), (60, -97)], 0.6)
    a, b = p(-83, -74.4)
    d.rectangle((a, b, a + 24 * k, b + 8.4 * k), fill=(214, 204, 178), outline=(120, 110, 90))
    d.line((a, b + 4.2 * k, a + 24 * k, b + 4.2 * k), fill=(90, 84, 70))
    for s, x, y, mm, c in (("P/N  C061983-003", 12, 2.1, 2.0, (52, 46, 40)), ("MADE IN JAPAN", 12, 6.3, 2.0, (52, 46, 40)), ("ALPS", 5, 11.6, 2.2, (232, 244, 232)),
                           ("12KF061B", 20, 11.6, 2.9, (232, 244, 232)), ("TW-8494V-0", 45, 10.8, 1.7, (232, 244, 232)), ("600XLKB", 55, 13.4, 1.7, (232, 244, 232))):  # fmt: skip
        d.text((a + x * k, b + y * k), s, font=face(FONT, mm * k * 1.35), fill=c, anchor="mm")
    return im


def artwork(a):
    board(f"{a}/atari800xl_board.png", f"{a}/atari800xl_back.png")
    at = art.Atlas(2048, 1344, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in (bits.PATCHES | EXTRA).items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    pics = {}
    put = pics.__setitem__
    put("keyback", keyboard_back())
    chip = bits.PATCHES["chip"]
    faint = {
        "U23": (82, 82, 82),
        "U22": (86, 86, 86),
        "U3": (104, 104, 104),
        "U20": (84, 84, 84),
        "U29": (112, 112, 116),
    }
    for _, ref, _, _, n, wide, _, _, text, bar in sorted(lay.CHIPS, key=lambda c: -c[4]):
        put(
            ref,
            label(
                (15.24 if wide else 7.62) - 2.0,
                n / 2 * 2.54 + 0.3,
                text,
                chip,
                faint.get(ref, (158, 158, 156)),
                2.0 if wide else 1.75,
                bar,
            ),
        )
    red, brown, black, org, yel, vio, blu, gold = (
        (168, 44, 30),
        (96, 56, 34),
        (30, 26, 26),
        (206, 104, 40),
        (214, 184, 50),
        (104, 62, 120),
        (50, 76, 140),
        (180, 146, 66),
    )
    sets = [
        (red, red, org),
        (org, org, brown),
        (brown, black, red),
        (yel, vio, brown),
        (red, vio, brown),
        (blu, red, red),
    ]

    def at3(s, bg):
        return strip(bg, [(0.16 + j * 0.15, 0.25 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.83, gold)])

    for i, s in enumerate(sets):
        put(f"r{i}", at3(s, (194, 156, 114)))
    for i, s in enumerate(((yel, vio, black), (org, black, brown))):
        put(f"y{i}", at3(s, (206, 200, 128)))
    put("p0", at3((red, vio, black), (196, 112, 104)))
    put(
        "t0",
        strip(
            (38, 124, 106),
            [(0.18, 0.26, black), (0.36, 0.44, brown), (0.54, 0.62, black), (0.76, 0.84, (170, 170, 164))],
        ),
    )
    put("d0", strip((176, 84, 52), [(0.66, 0.82, (28, 26, 26))]))
    put("w0", strip((160, 158, 150), [(0.45, 0.57, (30, 30, 30))]))
    put(
        "e0",
        strip(
            (30, 36, 64),
            [(0.08, 0.13, (22, 26, 48)), (0.3, 0.36, (150, 156, 176)), (0.44, 0.47, (120, 126, 150))],
            72,
            48,
        ),
    )
    im = sticker(31, 17, 12, (204, 204, 200), [("LUNGHWA", 17, 5.0, 3.0, (40, 40, 40)), ("P/NO  C061659", 14, 10.4, 1.9, (60, 60, 60)), ("LVM2E  3/4A", 13, 13.0, 1.9, (60, 60, 60)),
                                               ("8443  TAIWAN", 14, 15.5, 1.9, (56, 78, 150))])  # fmt: skip
    art.ImageDraw.Draw(im).rectangle((0, 7.4 * 12, 31 * 12, 8.2 * 12), fill=(190, 44, 34))
    put("modlabel", im.rotate(-90, expand=True))
    for _, _, name in lay.CRYSTALS:
        put(
            name,
            sticker(
                13,
                10,
                10,
                EXTRA["crystalgrey"],
                [(name, 6.5, 3.4, 2.1, (54, 52, 50)), ("KOYO", 6.5, 6.8, 2.1, (54, 52, 50))],
            ),
        )
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/atari800xl_inside.png")
    return {"in_uv": uv, "in": rects}


__all__ = ["KB", "artwork"]
