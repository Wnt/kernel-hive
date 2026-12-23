"""Printed matter of the PDP-7: name strip, operator console, indicator panel, DECtape control strip, keytops, badge and plain colours. All drawn
here. The letters of the name strip are strokes after photos of two machines; positions on the panels follow figures 2-1 and 2-2 of DEC F-77A."""

import math
import os

import art
from art import Image
from machines import pdp7_layout as lay

FONTS = os.environ.get("HQ_FONTS", "")
INK = (38, 36, 36)
K = 6.5  # pixels a millimetre
# colour, roughness, metalness
FLAT = {
    "p7_alu": ("#c4c4bf", 0.55, 0.0), "p7_edge": ("#d3d3cf", 0.4, 0.4), "p7_kick": ("#b4b1aa", 0.42, 0.45), "p7_plate": ("#a9a69e", 0.4, 0.6),
    "p7_dark": ("#1f1f21", 0.6, 0.0), "p7_rib": ("#2c2c30", 0.55, 0.0), "p7_void": ("#0b0b0c", 0.9, 0.0), "p7_black": ("#141315", 0.5, 0.0), "p7_chrome": ("#d8d8d6", 0.18, 0.9),
    "p7_cream": ("#dcd8ca", 0.45, 0.0), "p7_white": ("#e9e7e1", 0.4, 0.0), "p7_lit": ("#fff0cf", 0.35, 0.0), "p7_unlit": ("#a7a49c", 0.3, 0.0),
    "p7_red": ("#b0221c", 0.35, 0.0), "p7_core": ("#5d4534", 0.6, 0.0), "p7_band": ("#dbd8ce", 0.4, 0.0), "p7_foot": ("#8b857c", 0.4, 0.6), "p7_key": ("#77776f", 0.5, 0.0),
    "p7_tape": ("#5b3426", 0.4, 0.0), "p7_paper": ("#f0ede4", 0.8, 0.0), "p7_rubber": ("#1f1e1e", 0.8, 0.0), "p7_steel": ("#7d7e7e", 0.4, 0.7), "p7_cord": ("#4a4844", 0.6, 0.0),
    "p7_cap": ("#d9d2bb", 0.5, 0.0), "p7_plate33": ("#bdbdb4", 0.5, 0.0), "p7_pan": ("#8d9091", 0.5, 0.2), "p7_stand": ("#8b897f", 0.55, 0.1), "p7_body": ("#d0cab9", 0.5, 0.0),
    "p7_head": ("#b9b5aa", 0.35, 0.3),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def font(name, px):
    return art.ImageFont.truetype(f"{FONTS}/{name}", round(px))


def spaced(d, s, x, y, size, ink=INK, gap=0.13, name="Barlow-Medium.ttf", fat=0.02):
    """Capitals `size` px high, letterspaced, centred on (x, y)."""
    f = font(name, size * 1.43)
    w = [f.getlength(c) + gap * size for c in s]
    x -= (sum(w) - gap * size) / 2
    for c, a in zip(s, w, strict=True):
        d.text((x, y), c, font=f, fill=ink, anchor="lm" if c != "-" else "lm", stroke_width=round(fat * size))
        x += a


# --- wide slab letters: strokes in a box 1 high; an arc is ("o", cx, cy, rx, ry, from, to) in degrees, clockwise from the right -------------
def _bar(x, y, r=0.17):
    return [(x - r, y), (x + r, y)]


GLYPH = {
    "I": (0.5, [[(0.25, 0), (0.25, 1)], [(0.02, 0), (0.48, 0)], [(0.02, 1), (0.48, 1)]]),
    "D": (1.3, [[(0.25, 0), (0.25, 1)], [(0, 0), (0.7, 0)], [(0, 1), (0.7, 1)], ("o", 0.7, 0.5, 0.55, 0.5, -90, 90)]),
    "G": (1.35, [("o", 0.65, 0.5, 0.62, 0.5, 40, 325), [(1.12, 0.0), (1.12, 0.28)], [(1.12, 0.82), (1.12, 0.56)], [(0.75, 0.56), (1.3, 0.56)]]),
    "T": (1.3, [[(0.65, 0), (0.65, 1)], [(0.04, 0), (1.26, 0)], [(0.04, 0), (0.04, 0.3)], [(1.26, 0), (1.26, 0.3)], _bar(0.65, 1, 0.26)]),
    "A": (1.45, [[(0.2, 1), (0.7, 0)], [(0.7, 0), (1.25, 1)], [(0.38, 0.68), (1.06, 0.68)], _bar(0.2, 1, 0.2), _bar(1.25, 1, 0.2), _bar(0.62, 0, 0.18)]),
    "L": (1.15, [[(0.25, 0), (0.25, 1)], _bar(0.25, 0, 0.25), [(0, 1), (1.1, 1)], [(1.1, 1), (1.1, 0.68)]]),
    "E": (1.25, [[(0.25, 0), (0.25, 1)], [(0, 0), (1.15, 0)], [(1.15, 0), (1.15, 0.28)], [(0, 1), (1.2, 1)], [(1.2, 1), (1.2, 0.72)], [(0.25, 0.49), (0.8, 0.49)], [(0.8, 0.32), (0.8, 0.66)]]),
    "Q": (1.35, [("o", 0.65, 0.5, 0.62, 0.5, 0, 360), [(0.72, 0.7), (1.15, 1.12)]]),
    "O": (1.35, [("o", 0.65, 0.5, 0.62, 0.5, 0, 360)]),
    "C": (1.3, [("o", 0.65, 0.5, 0.62, 0.5, 40, 322), [(1.15, 0.0), (1.15, 0.3)]]),
    "U": (1.35, [[(0.24, 0), (0.24, 0.55)], ("o", 0.66, 0.55, 0.42, 0.45, 0, 180), [(1.08, 0), (1.08, 0.55)], _bar(0.24, 0, 0.24), _bar(1.08, 0, 0.24)]),
    "P": (1.25, [[(0.25, 0), (0.25, 1)], [(0, 0), (0.8, 0)], [(0.25, 0.58), (0.8, 0.58)], ("o", 0.8, 0.29, 0.38, 0.29, -90, 90), _bar(0.27, 1, 0.27)]),
    "R": (1.4, [[(0.25, 0), (0.25, 1)], [(0, 0), (0.8, 0)], [(0.25, 0.54), (0.8, 0.54)], ("o", 0.8, 0.27, 0.36, 0.27, -90, 90), _bar(0.25, 1, 0.25), [(0.72, 0.54), (1.08, 1)], [(1.05, 1), (1.36, 1)]]),
    "M": (1.65, [[(0.24, 0), (0.24, 1)], [(0.24, 0), (0.8, 0.8)], [(0.8, 0.8), (1.36, 0)], [(1.36, 0), (1.36, 1)], _bar(0.12, 0, 0.14), _bar(1.48, 0, 0.14), _bar(0.24, 1, 0.24), _bar(1.36, 1, 0.24)]),
    "N": (1.45, [[(0.24, 0), (0.24, 1)], [(0.24, 0), (1.14, 1)], [(1.14, 0), (1.14, 1)], _bar(0.12, 0, 0.14), _bar(1.14, 0, 0.24), _bar(0.24, 1, 0.24)]),
    "S": (1.1, [("o", 0.52, 0.26, 0.44, 0.26, 90, 320), ("o", 0.55, 0.75, 0.46, 0.25, -90, 140), [(0.92, 0), (0.92, 0.3)], [(0.08, 0.7), (0.08, 1)]]),
    " ": (1.6, []),
}  # fmt: skip


def path(s, x, y, h):
    if s[0] != "o":
        return [(x + a * h, y + b * h) for a, b in s]
    _, cx, cy, rx, ry, a0, a1 = s
    n = max(6, round(abs(a1 - a0) / 9))
    t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(x + (cx + rx * math.cos(q)) * h, y + (cy + ry * math.sin(q)) * h) for q in t]


def slab(d, text, x0, x1, y, h, ink, pen=0.17):
    """`text` in wide slab letters from x0 to x1, capitals from y down to y + h."""
    gap = ((x1 - x0) / h - sum(GLYPH[c][0] for c in text)) / max(1, len(text) - 1)
    x, w = x0, max(1, round(pen * h))
    for c in text:
        for s in GLYPH[c][1]:
            q = path(s, x, y + pen * h / 2, h * (1 - pen))
            d.line(q, fill=ink, width=w, joint="curve")
        x += (GLYPH[c][0] + gap) * h


def outline(d, polys, x, y, k, line, w):
    for p in polys:
        q = [(x + a * k, y + b * k) for a, b in p]
        d.line([*q, q[0], q[1]], fill=line, width=w, joint="curve")


def bow(cx, cy, rx, ry, n=10):
    return [
        (cx + rx * math.cos(math.radians(-90 + 180 * i / n)), cy + ry * math.sin(math.radians(-90 + 180 * i / n)))
        for i in range(n + 1)
    ]


def wordmark(d, x, y, k, line, w):
    """PDP-7 in outline, 100 units high and 552 wide."""
    P = [
        [
            (0, 0),
            *bow(72, 34, 34, 34),
            (48, 68),
            (48, 76),
            (58, 76),
            (58, 100),
            (0, 100),
            (0, 76),
            (10, 76),
            (10, 24),
            (0, 24),
        ],
        [(48, 24), *bow(66, 34, 8, 10), (48, 44)],
    ]
    D = [
        [(0, 0), *bow(66, 50, 50, 50), (0, 100), (0, 76), (10, 76), (10, 24), (0, 24)],
        [(48, 26), *bow(62, 50, 16, 24), (48, 74)],
    ]
    seven = [[(6, 0), (106, 0), (106, 24), (52, 100), (8, 100), (60, 26), (30, 26), (30, 38), (6, 38)]]
    dash = [[(0, 44), (54, 44), (54, 64), (0, 64)]]
    for g, dx in ((P, 0), (D, 125), (P, 258), (dash, 376), (seven, 446)):
        outline(d, g, x + dx * k, y, k, line, w)


def strip(w, h, k):
    ss = 2
    q = k * ss
    im = Image.new("RGB", (round(w * q), round(h * q)), (236, 234, 228))
    d = art.ImageDraw.Draw(im)
    for s, a, b in (("DIGITAL", 0.045, 0.196), ("EQUIPMENT", 0.229, 0.442), ("CORPORATION", 0.474, 0.738)):
        slab(d, s, a * w * q, b * w * q, 3.2 * q, 6.6 * q, (52, 47, 44))
    x = 0.777 * w
    d.rectangle((x * q, 0, w * q, h * q), fill=(190, 92, 38))
    slab(d, "DATA PROCESSOR", (x + 5) * q, (w - 5) * q, 1.9 * q, 4.8 * q, (66, 30, 20), 0.18)
    d.rectangle((x * q, 8.3 * q, w * q, 9.0 * q), fill=(236, 206, 178))
    wordmark(d, (x + 4.5) * q, 14.3 * q, 0.176 * q, (246, 228, 206), round(0.95 * q))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def brushed(w, h, tone, seed=3):
    import numpy as np

    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, 1)) * 0.9 + rng.normal(0, 1, (h, w)) * 0.8
    return Image.fromarray(np.clip(np.array(tone)[None, None, :] + n[..., None], 0, 255).astype("uint8"))


PANEL = (198, 198, 193)


class Board:
    """A printed metal panel, drawn at twice its size in figure pixels."""

    def __init__(self, w, h, at, seed):
        self.w, self.h, self.at, self.q = w, h, at, K * 2
        self.im = brushed(round(w * self.q), round(h * self.q), PANEL, seed)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, x, y):
        a, b = self.at(x, y)
        return (a + self.w / 2) * self.q, b * self.q

    def rect(self, x, y, w, h, c):
        self.d.rectangle((*self.p(x, y), *self.p(x + w, y + h)), fill=c)

    def disc(self, x, y, r, c, ring=None):
        a, b = self.p(x, y)
        r *= lay.PX * self.q
        self.d.ellipse((a - r, b - r, a + r, b + r), fill=c, outline=ring, width=round(0.25 * self.q))

    def text(self, s, x, y, size=8.6):
        spaced(self.d, s, *self.p(x, y), size * lay.PX * self.q)

    def lamps(self, rows, half=20):
        for row in rows:
            for x, w, _ in row[0]:
                self.rect(x, row[1] - half, w, 2 * half, (22, 20, 21))
            for (x, y), bit in lay.spots(row):
                if bit == "1":
                    for r, c in ((15.6, (92, 38, 17)), (14.4, (176, 84, 36))):
                        self.disc(x, y, r, c)
                else:
                    self.disc(x, y, 13.4, (74, 71, 68))

    def done(self):
        return self.im.resize((round(self.w * K), round(self.h * K)), Image.LANCZOS)


def console():
    b = Board(*lay.CON, lay.con, 3)
    b.lamps(lay.LAMPS)
    for row in lay.SWITCHES:
        for x, w, _ in row[0]:
            b.rect(x, row[1] - 20, w, 40, (22, 20, 21))
    for x, y, s, _, lit in lay.PAIRS:
        b.rect(x, y - 19.5, 77, 39, (22, 20, 21))
        if lit is not None:
            for r, c in ((15.6, (92, 38, 17)), (14.4, (176, 84, 36))) if lit else ((13.4, (74, 71, 68)),):
                b.disc(x + 58, y, r, c)
        b.text(s, x + 38, y - 34)
    for x, s in lay.KEYS:
        b.rect(x - 30, lay.KEY_Y - 30, 60, 60, (24, 22, 23))
        b.disc(x, lay.KEY_Y, 23, (58, 56, 55))
        b.text(s, x, 703)
    x, y = lay.LOCK
    b.rect(x - 30, y - 30, 60, 60, (150, 149, 146))
    b.disc(x, y, 27, (72, 70, 68))
    for a in (-62, -31, 0, 31, 62):
        t = math.radians(a - 90)
        q = [b.p(lay.KNOBS[0][0] + r * math.cos(t), lay.KNOBS[0][1] + r * math.sin(t)) for r in (42, 58)]
        b.d.line(q, fill=INK, width=round(0.55 * b.q))
    for s, x, y in lay.CON_TEXT:
        b.text(s, x, y)
    return b.done()


def indicator():
    b = Board(*lay.IND, lay.ind, 4)
    b.lamps(lay.ILAMPS)
    for s, x, y in lay.ITEXT:
        b.text(s, x, y, 8.0)
    octal = [o for o in range(18) if o not in (8, 9)]
    for (x, _), n in zip([s[0] for s in lay.spots(lay.ILAMPS[1])], octal, strict=True):
        b.text(str(n), x, 1358, 7.4)
    for i, (x, _) in enumerate(s[0] for s in lay.spots(lay.ILAMPS[5])):
        b.text(str(i), x, 1438, 7.4)
    for x, s in ((224, "1"), (260, "2"), (402, "1"), (437, "2")):
        b.text(s, x, 1438, 7.4)
    return b.done()


def dectape():
    """Control strip of the DECtape Transport Type 555."""
    w, h = lay.IN - 1, lay.STRIP0 - lay.CTRL0
    q = K * 2
    im = brushed(round(w * q), round(h * q), PANEL, 5)
    d = art.ImageDraw.Draw(im)
    y = 0.52 * h

    def put(s, x, z, size=1.75):
        spaced(d, s, x * q, z * q, size * q, gap=0.18)

    for i in (0, 3):
        x = lay.TOGGLES[i]
        put("AUTO", x, y - 12.5)
        for s, t in ((-1, "REV"), (1, "FWD")):
            put(t, x + s * 20, y + 4.6)
            d.line(
                [((x + s * a) * q, (y + b) * q) for a, b in ((12, -8), (15, 0), (12, 6.5), (12, -8))],
                fill=INK,
                width=round(0.3 * q),
            )
    for i, s in ((1, -1), (2, 1)):
        x = lay.TOGGLES[i]
        put("ON", x, y - 11.5)
        put("WRITE", x + s * 18, y - 11.5)
        put("WRITE LOCK", x + s * 21, y)
        put("OFF", x + s * 15, y + 11.5)
    for x in lay.DIALS:
        for n in range(8):
            t = math.radians(-205 + 230 * n / 7)
            put(str(n + 1), x + 20.5 * math.cos(t), y + 17.5 * math.sin(t))
    spaced(d, "DECtape", (lay.LAMP - 5) * q, (h - 4.4) * q, 3.0 * q, gap=0.3, name="BarlowSemi-Medium.ttf")
    spaced(d, "555", (lay.LAMP + 26) * q, (h - 4.4) * q, 3.0 * q, gap=0.3, name="BarlowSemi-Medium.ttf")
    put("DIGITAL EQUIPMENT CORPORATION", w - 48, 5.2, 1.7)
    return im.resize((round(w * K), round(h * K)), Image.LANCZOS)


def hub(r, k):
    """Eight pressed petals of a DECtape hub, black on black."""
    n = round(2 * r * k * 2)
    im = Image.new("RGB", (n, n), (24, 23, 24))
    d = art.ImageDraw.Draw(im)
    c = n / 2
    for i in range(8):
        a = math.radians(45 * i + 10)

        def at(u, v, a=a):
            return c + (u * math.cos(a) - v * math.sin(a)) * c, c + (u * math.sin(a) + v * math.cos(a)) * c

        p = [at(0.16, 0), at(0.42, 0.17), at(0.72, 0.13), at(0.9, 0), at(0.72, -0.13), at(0.42, -0.17)]
        d.polygon(p, fill=(44, 42, 42))
        d.line([*p, p[0]], fill=(92, 89, 87), width=max(2, n // 110))
        d.line([p[0], p[3]], fill=(66, 63, 62), width=max(1, n // 160))
    d.ellipse(
        (c - 0.12 * c, c - 0.12 * c, c + 0.12 * c, c + 0.12 * c), fill=(70, 67, 66), outline=(120, 117, 114), width=2
    )
    return im.resize((n // 2, n // 2), Image.LANCZOS)


def ribs(w, h, k):
    """Fine horizontal ribs of the punch's cover."""
    im = Image.new("RGB", (round(w * k), round(h * k)), rgb(FLAT["p7_rib"][0]))
    d = art.ImageDraw.Draw(im)
    p = 2.6 * k
    for i in range(int(h * k / p) + 1):
        d.rectangle((0, i * p, w * k, i * p + 0.34 * p), fill=(35, 35, 38))
        d.rectangle((0, i * p + 0.62 * p, w * k, i * p + 0.85 * p), fill=(52, 52, 57))
    return im


def teletype_mark(w, k):
    """The Teletype sign: a bar with two hooks, a wave in a circle between them, the name in small letters above."""
    q = k * 3
    h = w * 0.40
    im = Image.new("RGB", (round(w * q), round(h * q)), rgb(FLAT["p7_cap"][0]))
    d = art.ImageDraw.Draw(im)
    u = w * q / 100
    ink = (52, 42, 34)
    for i, c in enumerate("TELETYPE"):
        d.text(((9 + 11.7 * i) * u, 5 * u), c, font=font("Barlow-Medium.ttf", 8.4 * u), fill=ink, anchor="mm")
    d.rectangle((12 * u, 11.5 * u, 88 * u, 17 * u), fill=ink)
    d.rectangle((28 * u, 11.5 * u, 72 * u, 38 * u), fill=ink)
    d.rectangle((17 * u, 34 * u, 83 * u, 38.5 * u), fill=ink)
    bg = rgb(FLAT["p7_cap"][0])
    for s in (-1, 1):
        x = 50 + s * 32
        d.ellipse(((x - 13) * u, 14 * u, (x + 13) * u, 36 * u), fill=bg)
        x = 50 + s * 45
        d.polygon(
            [(x * u, 24 * u), ((x - s * 9) * u, 11.5 * u), ((x - s * 12) * u, 16 * u), ((x - s * 4) * u, 25 * u)],
            fill=ink,
        )
    d.ellipse((37 * u, 13.5 * u, 63 * u, 36.5 * u), fill=bg)
    d.line(
        [(a * u, b * u) for a, b in ((41, 28), (45, 28), (45, 20), (50, 20), (50, 30), (55, 30), (55, 22), (59, 22))],
        fill=ink,
        width=round(2.4 * u),
        joint="curve",
    )
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def power_on(w, h, k):
    im = Image.new("RGB", (w * k, h * k), rgb(FLAT["p7_alu"][0]))
    spaced(art.ImageDraw.Draw(im), "POWER ON", (w / 2 + 2.5) * k, 20 * k, 2.0 * k)
    return im


def raised(w, h, k):
    """T E L E T Y P E, spaced along the front of the Model 33: raised letters in the colour of the case, seen by their shade."""
    q = k * 2
    im = Image.new("RGB", (round(w * q), round(h * q)), rgb(FLAT["p7_body"][0]))
    d = art.ImageDraw.Draw(im)
    f = font("BarlowSemi-Medium.ttf", 9.5 * q)
    for i, c in enumerate("TELETYPE"):
        x = (37 + i * 38) * q
        for o, ink in ((0.45, (96, 90, 78)), (0, (226, 220, 205))):
            d.text((x + o * q, h * q / 2 + o * q), c, font=f, fill=ink, anchor="mm")
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def keytop(s, w, k):
    """Round keytop of the Model 33: white letters; second meaning above."""
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(w * q)), rgb(FLAT["p7_key"][0]))
    d = art.ImageDraw.Draw(im)
    ink = (240, 238, 230)
    f = lambda size: font("Barlow-Medium.ttf", size * q * 1.43)  # noqa: E731
    c = w * q / 2
    if ";" in s[1:]:
        for i, t in enumerate(s.split(";")):
            d.text((c, c + (i * 2 - 1) * 1.75 * q), t, font=f(2.0), fill=ink, anchor="mm")
    elif len(s) > 3 and "|" not in s:
        d.text((c, c), s, font=f(2.1), fill=ink, anchor="mm")
    elif "|" in s and s[0] != "|":
        a, b = s.split("|")
        up = ord(b[0]) in (0x2190, 0x2191)
        d.text((c, c + 2.2 * q), a, font=f(3.5), fill=ink, anchor="mm")
        if up:
            art.arrow(d, c - 1.6 * q, c - 4.4 * q, 3.2 * q, "l" if b == "\u2190" else "u", ink, round(0.5 * q))
        else:
            d.text((c, c - 2.7 * q), b, font=f(1.8 if len(b) > 1 else 2.9), fill=ink, anchor="mm")
    else:
        d.text((c, c), s, font=f(3.9), fill=ink, anchor="mm")
    return im.resize((round(w * k), round(w * k)), Image.LANCZOS)


def artwork(a):
    W, HH = 4096, 4096
    sheet = Image.new("RGB", (W, HH), (90, 90, 90))
    shine = Image.new("RGB", (W, HH), (255, 128, 0))
    out = {}
    at = {"x": 4, "y": 4, "row": 0}

    def add(n, im, rough, metal, x0=4):
        if at["x"] + im.width + 4 > W:
            at.update(x=x0, y=at["y"] + at["row"] + 6, row=0)
        x, y = at["x"], at["y"]
        if y + im.height > HH:
            raise ValueError("sheet full")
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + im.width, y + im.height))
        out[n] = (x / W, 1 - (y + im.height) / HH, (x + im.width) / W, 1 - y / HH)
        at["x"], at["row"] = x + im.width + 6, max(at["row"], im.height)

    def line():
        at.update(x=4, y=at["y"] + at["row"] + 6, row=0)

    add("console", console(), 0.62, 0.0)
    line()
    add("indicator", indicator(), 0.62, 0.0)
    line()
    add("ribs", ribs(lay.IN, H_RIB, 2.6), 0.5, 0.0)
    add("hub", hub(31.5, 7), 0.4, 0.0)
    add("mark", teletype_mark(40, 9), 0.5, 0.0)
    add("power_on", power_on(65, 94, 8), 0.62, 0.0)
    add("raised", raised(349, 56, 4), 0.5, 0.0)
    line()
    add("strip", strip(lay.IN, lay.STRIP1 - lay.STRIP0, 7.5), 0.35, 0.0)
    line()
    add("dectape", dectape(), 0.62, 0.0)
    line()
    keys = {}
    for s in dict.fromkeys(k[0] for k in lay.keyrows()):
        add("k", keytop(s, 13.6, 8), 0.5, 0.0)
        keys[s] = out.pop("k")
    flat = {}
    for n, (c, rough, metal) in FLAT.items():
        add(n, Image.new("RGB", (40, 40), rgb(c)), rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/pdp7_print.png")
    shine.save(f"{a}/pdp7_shine.png")
    return out | {"flat": flat, "keys": keys}


H_RIB = lay.H - 8 - lay.STRIP1
