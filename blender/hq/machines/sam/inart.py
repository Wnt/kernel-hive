"""Artwork for the inside of the SAM Coupé: both sides of the main board, the memory card, the controller card and the
circuit board of the disk drive, the keyboard membrane, chip tops and small labels.  Everything is drawn from
layout.py and layout_tracks.py; photos are only looked at.  No serial numbers."""

import random

import art
import bits
import inside_art as ia
from machines.c64.art import face
from machines.sam import art as prints
from machines.sam import layout as lay
from machines.sam import layout_tracks as tracks

MASK, TRACK, COPPER, SILK = (34, 108, 36), (104, 112, 40), (124, 104, 38), (234, 210, 44)
RING, TIN = (96, 122, 62), (176, 180, 166)
CHIP, INK = bits.PATCHES["chip"], (186, 186, 182)
FONT, THIN = "BarlowSemi-Medium.ttf", "Barlow-Medium.ttf"
EXTRA = {
    "disc": (38, 84, 44), "case": (217, 214, 205), "green": (38, 84, 44), "mint": (110, 168, 120), "violet": (150, 112, 168), "maroon": (120, 44, 38), "tan": (196, 158, 104), "delay": (16, 104, 62),
    "bluesw": (30, 120, 196), "cream": (212, 206, 184), "yellow": (222, 160, 44), "plccbrown": (84, 58, 46), "steel": (168, 170, 168), "steeldark": (112, 116, 118), "zincbolt": (196, 190, 160),
    "copper": (168, 104, 66), "wheel": (56, 50, 46), "belt": (22, 22, 23), "flex": (190, 118, 36), "ledamber": (226, 156, 40), "smdpcb": (16, 84, 48), "mat": (74, 78, 84), "plunger": (222, 222, 214),
    "backplate": (190, 186, 164), "cardback": (232, 206, 150), "choke": (52, 146, 108), "ejectblue": (24, 104, 176), "pushred": (190, 34, 34), "pcbedge2": (96, 104, 44), "bluesip": (44, 142, 204), "switchmetal": (134, 134, 130), "socketorange": (188, 104, 44), "dropgreen": (142, 190, 128), "silver": (204, 204, 198),
}  # fmt: skip


class Sheet:
    """A picture drawn in the units of a table: `px` turns them into pixels, k pixels a unit."""

    def __init__(self, w, h, k, x0=0.0, y0=0.0, bg=MASK):
        self.k, self.x0, self.y0 = k, x0, y0
        self.im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, x, y):
        return ((x - self.x0) * self.k, (y - self.y0) * self.k)

    def rect(self, x0, y0, x1, y1, **kw):
        self.d.rectangle((*self.p(x0, y0), *self.p(x1, y1)), **kw)

    def line(self, pts, w, c):
        self.d.line([self.p(*q) for q in pts], fill=c, width=max(1, round(w * self.k)), joint="curve")

    def dot(self, x, y, r, c):
        self.d.ellipse((*self.p(x - r, y - r), *self.p(x + r, y + r)), fill=c)

    def pad(self, x, y, r=6.0, square=False):
        if square:
            self.rect(x - r, y - r, x + r, y + r, fill=RING)
            self.rect(x - r * 0.75, y - r * 0.75, x + r * 0.75, y + r * 0.75, fill=TIN)
            return
        self.dot(x, y, r, RING)
        self.dot(x, y, r * 0.78, TIN)
        self.dot(x + r * 0.15, y + r * 0.15, r * 0.35, ia.mix(TIN, (0, 0, 0), 0.25))

    def word(self, s, x, y, cap, c, turn=0, width=None, name=THIN):
        f = face(name, cap * self.k * 1.42)
        b = f.getbbox(s, anchor="ls")
        t = art.Image.new("L", (b[2] - b[0] + 4, b[3] - b[1] + 4), 0)
        art.ImageDraw.Draw(t).text((2 - b[0], 2 - b[1]), s, font=f, fill=255, anchor="ls")
        if width:
            t = t.resize((round(width * self.k), t.height), art.Image.LANCZOS)
        t = t.rotate(turn, expand=True) if turn else t
        q = self.p(x, y)
        self.im.paste(c, (round(q[0] - t.width / 2), round(q[1] - t.height / 2)), t)


def mainboard(solder, k):
    x0, y0, x1, y1 = lay.FRAME
    s = Sheet(x1 - x0, y1 - y0, k, lay.MIRROR - x1 if solder else x0, y0)
    side = "BOTTOM" if solder else "TOP"

    def rows(what):
        return tracks.rows(getattr(tracks, f"{side}_{what}"))

    for r in lay.GROUND if solder else lay.POWER:
        s.rect(*r, fill=COPPER)
    for x, a, b in rows("VERT"):
        s.line([(x, a), (x, b)], 3.0, TRACK)
    for y, a, b in rows("LEVEL"):
        s.line([(a, y), (b, y)], 3.0, TRACK)
    for a, b, c, d in rows("SLANT"):
        s.line([(a, b), (c, d)], 3.0, TRACK)
    if not solder:
        for pts in lay.FAN:
            s.line(pts, 3.0, TRACK)
    if solder:
        s.word("GORDON 1989", 1031, 268, 13, TRACK, width=122)
    else:
        for w, x, y, cap, turn in lay.ETCHED:
            s.rect(x - len(w) * cap * 0.42, y - cap * 0.75, x + len(w) * cap * 0.42, y + cap * 0.75, fill=MASK)
            s.word(w, x, y, cap, TRACK, turn)
    flip = (lambda x: lay.MIRROR - x) if solder else (lambda x: x)
    pads = rows("PADS")
    ax, ay = lay.ASIC
    want = [
        (flip(x + (i - (n / 2 - 1) / 2) * 16.1), y + q * (48.3 if wide else 24.15))
        for _, _, x, y, n, wide, *_ in lay.CHIPS
        for i in range(n // 2)
        for q in (-1, 1)
    ]
    want += [
        (flip(ax - 3 + u), ay - 3 + v)
        for r in (95.5, 79.4)
        for t in [(i - 5) * 16.1 for i in range(11)]
        for u, v in ((t, r), (t, -r), (r, t), (-r, t))
    ]
    want += [(flip(x + (i - 7.5) * 16.15), y + q) for _, x, y in lay.DRIVE_PLUGS for i in range(16) for q in (-8, 8)]
    pads += [w for w in want if all(abs(w[0] - x) > 9 or abs(w[1] - y) > 9 for x, y in pads)]
    for x, y in pads:
        u = flip(x)
        ring = 70 < max(abs(u - ax + 3), abs(y - ay + 3)) < 104
        plug = any(abs(u - q[1]) < 128 and abs(y - q[2]) < 14 for q in lay.DRIVE_PLUGS)
        s.pad(x, y, 4.9 if ring or plug else 4.7, ring or plug)
    for x, y in lay.SCREWS:
        s.dot(flip(x), y, 21, (150, 140, 60) if (x, y) == lay.SCREWS[5] else MASK)
    for plug in lay.DRIVE_PLUGS:
        for i in range(16):
            for y in (-8, 8):
                s.pad(flip(plug[1] + (i - 7.5) * 16.15), plug[2] + y, 4.9, True)
    if solder:
        return s.im
    for x, y, r in [(lay.POST_HOLE[0], lay.POST_HOLE[1], lay.POST_HOLE[2] + 5)]:
        s.dot(x, y, r, ia.mix(MASK, (160, 220, 90), 0.3))
    for b in lay.BOXES:
        s.rect(*b, outline=SILK, width=max(2, round(2.2 * k)))
    for _, _, x, y, pins, wide, _, _, _ in lay.CHIPS:
        w, h = pins * 4.03 + 4, 60 if wide else 36
        s.rect(x - w, y - h, x + w, y + h, outline=SILK, width=max(2, round(2.2 * k)))
    q = 113
    s.line(
        [
            (ax - q + 38, ay - q),
            (ax + q, ay - q),
            (ax + q, ay + q),
            (ax - q, ay + q),
            (ax - q, ay - q + 38),
            (ax - q + 38, ay - q),
        ],
        2.4,
        SILK,
    )
    for name, x, y, up, _ in lay.AXIAL:
        a, b = (7, 25) if up else (25, 7)
        s.rect(x - a, y - b, x + a, y + b, outline=SILK, width=max(1, round(1.8 * k)))
        if name in ("R72", "R54", "D17", "R51", "R10", "R35", "R9", "R5"):
            s.word(name, x + (0 if up else 44), y + (50 if up else 0), 9, SILK)
    for name, x, y, up in lay.CANS:
        s.d.ellipse((*s.p(x - 17, y - 17), *s.p(x + 17, y + 17)), outline=SILK, width=max(1, round(1.8 * k)))
        s.word("+", x + (-22 if not up else 0), y - (22 if up else 0), 12, SILK)
        s.word(name, x + 26, y + 22, 9, SILK)
    for name, x, y, up, *_ in lay.DISCS:
        a, b = (7, 21) if up else (21, 7)
        s.rect(x - a, y - b, x + a, y + b, outline=SILK, width=max(1, round(1.8 * k)))
        s.word(name, x + (22 if up else 0), y + (0 if up else 17), 9, SILK)
    for name, x, y, up in lay.SMALL:
        s.d.arc((*s.p(x - 16, y - 16), *s.p(x + 16, y + 16)), 0, 360, fill=SILK, width=max(1, round(1.8 * k)))
        s.word(name, x + 26, y + (16 if up else -16), 9, SILK)
    for w, x, y, cap, turn in lay.WORDS:
        s.word(w, x, y, cap, SILK, turn, {22: 604, 30: 416}.get(cap))
    return s.im


def memory_card(back):
    x0, x1, y0, y1 = lay.CARD
    k = 9
    s = Sheet(x1 - x0, y1 - y0, k)
    w, h = x1 - x0, y1 - y0
    r = random.Random(5 + back)
    s.rect(0.6, 0.6, w - 0.6, h - 0.6, outline=COPPER, width=round(1.2 * k))
    for i in range(9):
        x = 6 + i * 2.65
        a, b = r.uniform(7, 15), r.uniform(38, 54)
        s.line(
            [(x, 3.5), (x, a), (x + 1.3, a + 1.3), (x + 1.3, b)]
            if not back
            else [(3, a + i * 4.6), (w - 3 - i, a + i * 4.6)],
            0.45,
            TRACK,
        )
    for i in range(13):
        s.pad((w / 2 + (12 - 2 * i) / 2 * 2.65), 3.2, 0.95)
        s.pad((w / 2 + (12 - 2 * i) / 2 * 2.65), 5.9, 0.95)
    for _, cx, cy in lay.CARD_CHIPS:
        for i in range(10):
            for q in (-1, 1):
                x = cx - x0 + (i - 4.5) * 2.65
                s.pad(w - x if back else x, y1 - cy + q * 3.97, 0.95)
        if not back:
            s.rect(cx - x0 - 14, y1 - cy - 5, cx - x0 + 14, y1 - cy + 5, outline=SILK, width=2)
    return s.im


def controller(back):
    """Card between the drive and the main board, real mm."""
    x0, x1, y0, y1 = lay.CARD2
    w, h = x1 - x0, y1 - y0
    s = Sheet(w, h, 10, bg=(44, 122, 40))

    def at(x, y):
        return (x1 - x if back else x - x0), y1 - y

    r = random.Random(17 + back)
    for a in (
        (1.6, 1.6, w - 1.6, 2.8),
        (1.6, 1.6, 2.8, h - 1.6),
        (w - 2.8, 6, w - 1.6, h - 1.6),
        (1.6, h - 2.8, w - 1.6, h - 1.6),
    ):
        s.rect(*a, fill=COPPER)
    for i in range(12):
        x, a = 7 + i * 2.2 + 0.4 * r.random(), 9 + 0.9 * (i % 6)
        if back:
            s.line([(x, 34 - a / 3), (x, 26), (x + 4, 22), (x + 4, 12 + a / 3)], 0.4, TRACK)
        else:
            s.line([(x + 26, 33), (x + 26, 29 - i % 4), (x + 22, 25 - i % 4), (x + 22, a)], 0.4, TRACK)
    for i in range(14):
        for q in (-7.62, 7.62):
            s.pad(*at(lay.FDC[0] + (i - 6.5) * 2.54, lay.FDC[1] + q), 0.95)
    for _, x, y, _ in lay.LOGIC2:
        for i in range(7):
            for q in (-3.81, 3.81):
                s.pad(*at(x + (i - 3) * 2.54, y + q), 0.95)
    for i in range(lay.HEADER2[2]):
        for q in (-1.27, 1.27):
            s.pad(*at(lay.HEADER2[0] + (i - 6) * 2.54, lay.HEADER2[1] + q), 0.95)
    for i in range(16):
        for q in (0, 2.54):
            s.pad(*at(lay.PLUG2[0] + (i - 7.5) * 2.54, 155.2 + q), 0.95)
    for x, y in ((34, 158), (97, 158), (97, 153), (36, 122)):
        s.dot(*at(x, y), 1.4, (24, 40, 24))
    if not back:

        def frame(cx, cy, a, b):
            (u, v), (p, q) = at(cx - a, cy + b), at(cx + a, cy - b)
            s.rect(u, v, p, q, outline=(232, 206, 60), width=4)

        frame(*lay.HEADER2[:2], 17.4, 2.8)
        frame(lay.PLUG2[0], 156.5, 21, 3.4)
        for x, y, up in lay.AXIAL2:
            frame(x, y, *((1.6, 4.6) if up else (4.6, 1.6)))
    return s.im


DRIVE_WORDS = [("R72", 74, 5), ("R73", 72, 5), ("IC6", 66, 8), ("IC5", 53, 8.6), ("J9", 38, 4), ("J7", 30, 6), ("R80", 32, 9), ("LED1", 15, 8), ("R85", 33, 34), ("C39", 57, 114), ("C101", 42, 100.6), ("L3", 76, 101),
               ("C102", 76, 97), ("R31", 74, 107), ("C32", 88, 107), ("C37", 94, 118), ("OSC2", 93, 132 - 5), ("TR9", 78, 122), ("R32", 70, 118), ("L102", 54, 116), ("L101", 47, 116), ("CN1", 53, 117), ("PH1", 34, 106),
               ("VR1", 36, 102), ("R62", 46, 95), ("IC4", 79, 121)]  # fmt: skip


def drive_board():
    """SMD board of the Citizen mechanism from above, real mm; x runs to the right, the front edge is below."""
    s = Sheet(lay.DRIVE_W, lay.DRIVE_D, 5, bg=(18, 92, 50))
    r = random.Random(9)
    pour, white, h = (40, 150, 66), (222, 226, 216), lay.DRIVE_D
    for x, y, a, b in ((60, 66, 16, 9), (72, 78, 8, 20), (24, 48, 14, 20), (55, 98, 34, 13), (30, 122, 20, 7)):
        s.rect(x - a / 2, h - y - b / 2, x + a / 2, h - y + b / 2, fill=pour)
    for _ in range(95):
        x, y, n = r.uniform(4, 92), r.uniform(4, 124), r.randint(2, 7)
        for i in range(n):
            a, b = r.uniform(4, 14), r.uniform(2, 6)
            s.line([(x + i * 0.9, y), (x + i * 0.9, y + a), (x + i * 0.9 + b, y + a + b)], 0.28, (30, 116, 58))
    for _ in range(170):  # small resistors and capacitors
        x, y, up = r.uniform(5, 97), r.uniform(4, 126), r.random() < 0.5
        a, b = (0.7, 1.5) if up else (1.5, 0.7)
        s.rect(x - a, y - b, x + a, y + b, fill=(204, 206, 200))
        s.rect(
            x - a * (1 if up else 0.55),
            y - b * (0.55 if up else 1),
            x + a * (1 if up else 0.55),
            y + b * (0.55 if up else 1),
            fill=r.choice(((38, 38, 40), (44, 40, 40), (138, 108, 78))),
        )
    for _ in range(150):
        s.dot(r.uniform(3, 98), r.uniform(3, 127), 0.5, (170, 186, 160))
    for t, x, y in DRIVE_WORDS:
        s.word(t, x, h - y, 1.5, white)
    s.rect(44, h - 99.5, 60.5, h - 92.5, fill=(222, 218, 196))
    s.word("V-0", 40, h - 96, 1.6, white)
    return s.im


def key_places():
    """(x, distance up the slope) of the middle of every key."""
    out = [((x0 + x1) / 2, prints.ROW_TOP - (r + 0.5) * prints.ROW_H, r) for r, x0, x1, *_ in prints.keys()]
    return [*out, ((prints.RETURN[1] + prints.RETURN[2]) / 2, prints.ROW_TOP - 2 * prints.ROW_H, 1.5)]


# holes of the membrane, where the frame's posts go through: x, distance up the slope, radius
MEMBRANE_HOLES = [(-165, 98, 4), (-128, 138, 4), (-90, 99, 2.2), (-52, 157, 4), (-20, 118, 4), (12, 158, 2.2), (48, 98, 4), (60, 138, 4), (96, 118, 2.2), (103, 157, 4), (125, 98, 4), (146, 138, 4), (168, 158, 4)]  # fmt: skip


def membrane():
    """Green foils with conductors printed in a grey paste."""
    x0, x1, s0, s1 = -177.0, 177.0, 77.0, 181.5
    s = Sheet(x1 - x0, s1 - s0, 5.5, bg=(26, 150, 118))
    r, paste = random.Random(3), (126, 112, 102)

    def at(x, u):
        return x - x0, s1 - u

    for _ in range(420):  # where the foils touch each other they look darker
        x, y, q = r.uniform(0, 354), r.uniform(0, 104), r.uniform(1, 6)
        s.d.ellipse(
            (*s.p(x - q, y - q * 0.5), *s.p(x + q, y + q * 0.5)),
            fill=ia.mix((26, 150, 118), (10, 116, 92), r.uniform(0.15, 0.6)),
        )
    keys = key_places()
    for x, u, row in keys:  # columns: from key to key of the next row
        below = [k for k in keys if 0.9 < k[2] - row < 1.6]
        if below:
            bx, bu, _ = min(below, key=lambda k: abs(k[0] - x))
            if abs(bx - x) < 16:
                s.line([at(x, u), at(x, u - 7), at(bx, bu + 6), at(bx, bu)], 1.1, paste)
    for i in range(7):  # rows, in a bundle that goes round the keys to the tails
        u = 178.5 - i * 1.15
        s.line(
            [
                at(-172 + i * 1.2, 82),
                at(-172 + i * 1.2, u - 4),
                at(-168 + i * 1.2, u),
                at(60 + i * 2.5, u),
                at(64 + i * 2.5, 180),
            ],
            0.6,
            paste,
        )
        s.line(
            [
                at(172 - i * 1.2, 84),
                at(172 - i * 1.2, u - 4),
                at(168 - i * 1.2, u),
                at(100 - i * 2.5, u),
                at(97 - i * 2.5, 180),
            ],
            0.6,
            paste,
        )
        s.line(
            [
                at(-60 + i * 1.7, 168),
                at(-60 + i * 1.7, 112 + i),
                at(-54 + i * 1.7, 106 + i),
                at(-20, 106 + i),
                at(-12 + i, 114 + i),
                at(-12 + i, 170),
            ],
            0.6,
            paste,
        )
    for x, u, _ in keys:
        s.dot(*at(x, u), 4.4, (120, 150, 186))
        s.dot(*at(x, u), 3.5, (26, 150, 118))
        s.dot(*at(x, u), 3.0, paste)
        for a in (-1, 1):
            c = at(x + a * 3.8, u)
            s.rect(c[0] - 0.9, c[1] - 0.5, c[0] + 0.9, c[1] + 0.5, fill=(196, 186, 156))
    for x, u, q in MEMBRANE_HOLES:
        s.dot(*at(x, u), q, (22, 40, 40))
    return s.im


def chiptop(w, h, rows, logo=None, k=16):
    """Top of a chip, w across the pins and h along them. The text reads away from the notch."""
    im = art.Image.new("RGB", (round(h * k), round(w * k)), CHIP)
    d = art.ImageDraw.Draw(im)
    q = im.height
    d.rectangle((0, 0, im.width - 1, q - 1), outline=ia.mix(CHIP, (255, 255, 255), 0.09), width=3)
    d.ellipse((-0.16 * q, 0.38 * q, 0.1 * q, 0.62 * q), fill=(20, 20, 21))
    n = len(rows)
    for i, t in enumerate(rows):
        px = min(q * 0.8 / max(n, 2), 2.3 * k)
        f = face(FONT, px)
        ln = f.getlength(t)
        if ln > im.width * 0.76:
            f = face(FONT, px * im.width * 0.76 / ln)
        x, y = im.width * (0.56 if logo else 0.5), q * (0.5 + (i - (n - 1) / 2) * 0.72 / max(n, 2))
        d.text((x, y), t, font=f, fill=INK, anchor="mm")
        if logo == "ti" and i == 0:
            a = x - f.getlength(t) / 2 - 0.22 * q
            d.polygon([(a - 0.1 * q, y), (a, y - 0.12 * q), (a + 0.1 * q, y), (a, y + 0.14 * q)], fill=INK)
    if logo == "vlsi":
        mark(d, im.width * 0.3, q * 0.24, q * 0.2)
        rest = face("Barlow-Medium.ttf", q * 0.24)
        d.text((im.width * 0.38, q * 0.24), "VLSI", font=rest, fill=INK, anchor="lm")
    return im.rotate(-90, expand=True)


def mark(d, x, y, s):
    """VLSI's ball: a disc cut by slanted lines."""
    r = s / 2
    d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    for i in (-2, -1, 0, 1, 2):
        d.line(
            (x + i * r * 0.42 - r * 0.5, y + r, x + i * r * 0.42 + r * 0.5, y - r),
            fill=CHIP,
            width=max(2, round(s * 0.05)),
        )


def asictop(k=20, mm=29.0):
    im = art.Image.new("RGB", (round(mm * k), round(mm * k)), (52, 51, 53))
    d = art.ImageDraw.Draw(im)
    q = im.width
    d.rectangle((0, 0, q - 1, q - 1), outline=(70, 69, 71), width=5)
    mark(d, q * 0.26, q * 0.27, q * 0.15)
    d.text((q * 0.36, q * 0.27), "VLSI", font=face(FONT, q * 0.2), fill=INK, anchor="lm")
    for i, t in enumerate(lay.ASIC_LINES):
        d.text((q * 0.2, q * (0.47 + i * 0.085)), t, font=face(FONT, q * 0.078), fill=INK, anchor="lm")
    d.ellipse((q * 0.48, q * 0.05, q * 0.52, q * 0.09), fill=(30, 30, 31))
    return im


def band(bg, bands, w=72, h=16):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in bands:
        d.rectangle((x0 * w, 0, x1 * w, h), fill=c)
    return im


def small():
    """[(name, picture)] of chip tops, stripes and labels."""
    out = []
    for _, ref, _, _, pins, wide, _, _, rows in lay.CHIPS:
        logo = "ti" if rows and rows[0].startswith("TMS") else None
        out.append((ref, chiptop(15.24 - 2.0 if wide else 5.6, pins * 1.27 + 0.3, rows, logo)))
    out.append(("card", chiptop(5.6, 25.7, lay.CHIPS[2][8], "ti")))
    out.append(("FDC", chiptop(13.2, 35.8, ("", *lay.FDC_LINES), "vlsi")))
    out += [(n, chiptop(5.6, 18.1, rows, "ti" if rows else None)) for n, _, _, rows in lay.LOGIC2]
    out.append(("ASIC", asictop()))
    tan, red, org, brn, blk, gold = (
        (206, 172, 128),
        (176, 48, 36),
        (214, 112, 44),
        (96, 58, 34),
        (28, 26, 26),
        (190, 152, 70),
    )
    for i, c in enumerate(((org, org, red), (brn, blk, org), (red, red, red), (org, blk, brn))):
        out.append(
            (
                f"a{i}",
                band(tan, [(0.18 + j * 0.16, 0.27 + j * 0.16, x) for j, x in enumerate(c)] + [(0.78, 0.86, gold)]),
            )
        )
    out.append(("b0", band((128, 96, 66), [(0.2, 0.28, blk), (0.36, 0.44, red), (0.52, 0.6, org), (0.76, 0.84, gold)])))
    out.append(
        ("c0", band((112, 158, 196), [(0.2, 0.28, brn), (0.36, 0.44, blk), (0.52, 0.6, blk), (0.76, 0.84, brn)]))
    )
    out.append(("g0", band((92, 122, 88), [(0.2, 0.28, org), (0.36, 0.44, blk), (0.52, 0.6, brn), (0.76, 0.84, gold)])))
    out.append(("d0", band((150, 62, 40), [(0.68, 0.84, blk)])))
    out.append(("k0", band((52, 146, 108), [(0.24, 0.32, brn), (0.42, 0.5, blk), (0.6, 0.68, gold)])))
    im = art.Image.new("RGB", (128, 96), (28, 28, 32))
    art.ImageDraw.Draw(im).rectangle((0, 40, 128, 52), fill=(150, 150, 148))
    out.append(("can", im))
    im = art.Image.new("RGB", (330, 540), EXTRA["delay"])
    d = art.ImageDraw.Draw(im)
    for i, t in enumerate(("50452", "V8969", "PHILIPS", "390nsec", "1100Ω")):
        d.text((26, 70 + i * 52), t, font=face(FONT, 50), fill=(206, 222, 206), anchor="lm")
    out.append(("delay", im))
    im = art.Image.new("RGB", (860, 170), EXTRA["cream"])
    d = art.ImageDraw.Draw(im)
    d.ellipse((360, 20, 500, 150), outline=(226, 122, 56), width=14)
    d.rectangle((420, 10, 440, 160), fill=EXTRA["cream"])
    for x, t in ((180, "09 4 1C"), (690, "0823 132 6931")):
        d.text((x, 86), t, font=face(FONT, 62), fill=(226, 122, 56), anchor="mm")
    out.append(("harting", im))
    im = art.Image.new("RGB", (380, 176), (226, 228, 226))
    d = art.ImageDraw.Draw(im)
    for t, y, px, spec in (
        ("U0DC-09A", 36, 54, "Helvetica"),
        ("CITIZEN.", 92, 54, "Times New Roman:bold"),
        ("MADE IN JAPAN", 146, 34, "Helvetica"),
    ):
        d.text((190, y), t, font=art.font(spec, px), fill=(28, 28, 30), anchor="mm")
    out.append(("citizen", im))
    im = art.Image.new("RGB", (760, 130), (232, 230, 214))
    im.paste(ia.bars(440, 70, 4, bg=(232, 230, 214)).convert("RGB"), (120, 8))
    art.ImageDraw.Draw(im).text((330, 104), "C09A", font=face(FONT, 44), fill=(28, 28, 30), anchor="mm")
    out.append(("barcode", im))
    return out


def artwork(a):
    at = art.Atlas(4096, 3392, bg=(*MASK, 255), pad=6)
    boards = {}
    for n, im in (("top", mainboard(False, 1.6)), ("solder", mainboard(True, 1.3)), ("ctl", controller(False)), ("membrane", membrane()), ("smd", drive_board()), ("ctlback", controller(True)),
                  ("card", memory_card(False)), ("cardback", memory_card(True))):  # fmt: skip
        boards[n] = at.add(im)
    e = at.add(art.Image.new("RGB", (18, 18), EXTRA["pcbedge2"]))
    boards["edge"] = ((e[0] + e[2]) / 2, (e[1] + e[3]) / 2)
    at.im.convert("RGB").resize((3392, 2809), art.Image.LANCZOS).save(f"{a}/sam_boards.png")
    uv, rects = ia.pack(small(), f"{a}/sam_inside.png", (2048, 1536), EXTRA)
    return {"in_uv": uv, "in": rects, "boards": boards}
