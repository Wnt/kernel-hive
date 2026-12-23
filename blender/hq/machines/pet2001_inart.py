"""Printed matter inside the PET 2001: both faces of the main board, chip faces, labels, small colour patches.
Everything is drawn from pet2001_layout.py; photographs only told where things are (pet2001.sources.md, "Inside")."""

import math
import random

import art
import bits
from c64_art import chicken, face
from machines import pet2001_layout as lay

K = 8.0  # pixels a millimetre on the main board
BX0, BX1, BY0, BY1 = -80.0, 194.0, 101.0, 467.0  # what the board pictures cover
MASK, LINE, POUR, TIN, GOLD = (40, 98, 74), (84, 142, 116), (92, 152, 125), (196, 202, 192), (190, 164, 98)
FONT = "BarlowSemi-Medium.ttf"
COLOURS = {
    "disc": (170, 98, 58), "amber": (212, 138, 50), "pale": (112, 154, 96), "ceramic": (226, 224, 216),
    "sheet": (27, 27, 30), "nylon": (226, 222, 198), "redconn": (156, 60, 40), "aqua": (66, 66, 70),
    "copper": (150, 72, 36), "band": (204, 132, 92), "yoke": (104, 172, 212), "flyback": (44, 124, 176),
    "tan": (208, 172, 134), "clip": (142, 144, 146), "led": (206, 24, 36), "bobbin": (24, 23, 25), "bolt": (170, 146, 92),
    "rust": (92, 74, 58), "core": (36, 38, 42), "film": (120, 18, 20), "shaft": (232, 220, 176), "cream": (222, 224, 216),
    "lug": (206, 30, 62), "coil": (150, 60, 40), "bluecan": (40, 60, 160), "maroon": (84, 40, 44), "cone": (150, 156, 158),
    "socket6": (182, 96, 78), "orangewire": (206, 104, 44), "greenbead": (20, 120, 74), "sleeve": (28, 28, 31),
}  # fmt: skip


def P(x, y, k=K):
    return ((x - BX0) * k, (BY1 - y) * k)


def print_at(im, x, y, s, mm, ink, turn=0, mirror=False, k=K, squeeze=1.0):
    """Text `mm` high with its middle at (x, y) of the board, turned anticlockwise."""
    f = face(FONT, mm * k * 1.4)
    a, b, c, d = f.getbbox(s)
    t = art.Image.new("L", (c - a + 4, d - b + 4), 0)
    art.ImageDraw.Draw(t).text((2 - a, 2 - b), s, font=f, fill=255)
    if squeeze != 1:
        t = t.resize((round(t.width * squeeze), t.height), art.Image.LANCZOS)
    if mirror:
        t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
    if turn:
        t = t.rotate(turn, expand=True)
    u, v = P(x, y, k)
    im.paste(ink, (round(u - t.width / 2), round(v - t.height / 2)), t)


def ground(size, base, seed):
    """Solder mask: one green with slow, weak clouds."""
    r = random.Random(seed)
    im = art.Image.new("L", (24, 32))
    im.putdata([128 + r.randrange(-20, 21) for _ in range(24 * 32)])
    im = im.resize(size, art.Image.BICUBIC)
    lo, hi = (art.Image.new("RGB", size, tuple(round(c * f) for c in base)) for f in (0.8, 1.2))
    return art.Image.composite(hi, lo, im)


def pins():
    """(x, y) of every chip pin, chip by chip: [(middle, half sizes, [pins])]."""
    out = []
    rows = [(x, y, n, w, t) for _, _, x, y, n, w, t, _, _ in lay.CHIPS] + [
        (x, y, n, w, t) for _, x, y, n, w, t in lay.LOGIC
    ]
    for x, y, n, w, t in rows:
        q = []
        for s in (-1, 1):
            for i in range(n // 2):
                d = (i - (n / 2 - 1) / 2) * lay.P
                q.append((x + s * w / 2, y + d) if not t else (x + d, y + s * w / 2))
        a, b = w / 2 + 1, n / 4 * lay.P + 0.6
        out.append(((x, y), (b, a) if t else (a, b), q))
    return out


class Copper:
    """One face of the board."""

    def __init__(self, seed, base, k=K):
        self.k, self.r = k, random.Random(seed)
        self.im = ground((round((BX1 - BX0) * k), round((BY1 - BY0) * k)), base, seed)
        self.d = art.ImageDraw.Draw(self.im)

    def path(self, pts, w=0.36, c=LINE):
        self.d.line([P(*p, self.k) for p in pts], fill=c, width=max(1, round(w * self.k)), joint="curve")

    def rect(self, x0, y0, x1, y1, c=POUR):
        a, b = P(x0, y1, self.k)
        e, f = P(x1, y0, self.k)
        self.d.rectangle((a, b, e, f), fill=c)

    def dot(self, x, y, r=0.75, c=TIN):
        u, v, q = *P(x, y, self.k), r * self.k
        self.d.ellipse((u - q, v - q, u + q, v + q), fill=LINE)
        q *= 0.72
        self.d.ellipse((u - q, v - q, u + q, v + q), fill=c)

    def bundle(self, x0, x1, y, n, pitch=1.15, vias=True):
        """Parallel tracks along x that step up and down together at one or two places, some of them ending in a via."""
        r = self.r
        steps = sorted(r.uniform(x0 + 12, x1 - 12) for _ in range(2))
        for i in range(n):
            a, b = x0 + r.uniform(0, 22), x1 - r.uniform(0, 26)
            v, pts = y + i * pitch, []
            pts.append((a, v))
            for s, h in zip(steps, (1.3, -1.3), strict=True):
                s += i * pitch * 0.42 * (1 if h > 0 else -1)
                if a < s < b - 2:
                    pts += [(s, v), (s + 1.3, v + h)]
                    v += h
            pts.append((b, v))
            self.path(pts)
            if vias:
                self.dot(*pts[0], 0.62)
                self.dot(*pts[-1], 0.62)


def fingers(c, top):
    """Contacts on the tongues at the rear, on the right side and on the left edge."""
    for x0, x1, first, n, slits in lay.TONGUES:
        c.rect(x0, lay.Y1 - 2, x1, BY1, (96, 112, 72))
        for i in range(n):
            x = first - 3.96 * i
            c.rect(x - 1.4, lay.Y1 - 3.5, x + 1.4, BY1, GOLD)
            c.path([(x, lay.Y1 - 3), (x, lay.Y1 - 9 - (i % 3) * 2)], 0.9 if top else 0.6)
        c.rect(x0, lay.Y1 + 7.2, x1, lay.Y1 + 7.5, (150, 130, 80))
    m, n = lay.MEMORY
    for i in range(n):
        y = m + (i - (n - 1) / 2) * 2.54
        c.rect(lay.X1 - 7.5, y - 0.85, BX1, y + 0.85, GOLD)
    m, n, p = lay.TAPE
    for i in range(n):
        y = m + (i - (n - 1) / 2) * p
        c.rect(BX0, y - 1.3, lay.X0 + 4, y + 1.3, TIN)
        if top:
            c.path([(lay.X0 + 4, y), (lay.X0 + 14, y)], 0.8)


def small_pads(c):
    for x, y, t in lay.RES:
        for s in (-5.4, 5.4):
            c.dot(x + s * (1 - t), y + s * t, 0.9)
    for x, y, *_, turn, _ in lay.DISCS:
        t = math.radians(turn)
        for s in (-2.5, 2.5):
            c.dot(x + s * math.cos(t), y + s * math.sin(t), 0.9)
    for x, y, _ in lay.POWER_DISCS:
        for s in (-2.5, 2.5):
            c.dot(x + s, y, 1.1)
    for y in lay.DIODES:
        for x in (-64, -43):
            c.dot(x, y, 2.6)
    for x, y, *_ in lay.CANS:
        for s in (-2, 2):
            c.dot(x + s, y, 0.9)
    for (x, y, n), p, turned in ((lay.KEYS, 2.54, 0), (lay.VIDEO, 2.54, 1), (lay.SUPPLY, 3.96, 0)):
        for i in range(n):
            d = (i - (n - 1) / 2) * p
            c.dot(x + d * (1 - turned), y + d * turned, 0.95 if p < 3 else 1.5)
    for x, y in lay.SCREWS:
        c.dot(x, y, 4.2)


def top_side(path):
    c = Copper(1977, MASK)
    r, d = c.r, c.d
    # ground border along the front and the right side, planes of the power supply
    c.rect(lay.X0, lay.Y0, lay.X1, 110.5)
    c.rect(184.2, lay.Y0, lay.X1, 296)
    for q in (
        (-72, 168, -52.5, 197),
        (-67.5, 118, -52.5, 165),
        (-50.4, 168, -19, 197.5),
        (-50, 142.5, -13, 165),
        (-50, 113.5, -13, 140),
    ):
        c.rect(*q)
    c.rect(-72.3, 397, -46, 432, (58, 124, 98))
    # wide supply tracks: across the board between the rows, and down between the columns
    for x0, x1, y, w in ((-10, 184, 295.4, 1.4), (-34, 160, 276.6, 1.2), (-6, 184, 187.2, 1.6), (120, 184, 257.4, 1.4),
                         (118, 184, 235.6, 1.4), (-30, 150, 312.6, 1.4), (6, 170, 334.6, 1.4), (-30, 60, 371.5, 1.2),
                         (62, 180, 371.5, 1.2), (-24, 176, 404.4, 1.2), (24, 178, 215.4, 1.4)):  # fmt: skip
        c.path([(x0, y - 2), (x0 + 2, y), (x1 - 2, y), (x1, y - 2)], w)
    for x, y0, y1 in ((-28, 215, 300), (5.6, 112, 185), (166.6, 336, 372), (-24, 190, 214)):
        c.path([(x, y0), (x, y1)], 1.4)
    # signal bundles that run between the rows of chips
    for x0, x1, y, n in ((8, 176, 336.5, 8), (-6, 182, 299.2, 11), (-26, 128, 266.0, 8), (62, 178, 253.0, 3), (-34, 166, 374.4, 3),
                         (30, 176, 400.6, 2), (62, 176, 218.0, 2), (-8, 172, 434.0, 5), (8, 112, 209.6 + 9, 1), (-20, 60, 367.0, 3)):  # fmt: skip
        c.bundle(x0, x1, y, n)
    # the column of tracks to the memory connector, stepped where each turns
    for i in range(16):
        x, y = 170.5 + i * 0.86, 300 + i * 0.4
        c.path(
            [
                (x - 9 - i * 0.4, 297 + i * 0.95),
                (x - 2, y + 6),
                (x, y + 8),
                (x, 318 + i * 5.2),
                (x + 2, 320 + i * 5.2),
                (lay.X1 - 7, 320 + i * 5.2),
            ],
            0.3,
        )
    for q, (x, y, sx, sy, n) in enumerate(((168, 291, 1.15, 1.7, 10), (-27, 262, 1.5, -1.0, 9), (75, 270, 1.3, -0.9, 8), (72, 391, 1.4, -0.7, 9),
                                           (92, 304, 1.6, 1.1, 9), (40, 301, 1.6, 1.0, 5), (10, 372, 1.6, -0.9, 7), (166, 401, 0.4, -1.8, 6))):  # fmt: skip
        for i in range(n):
            c.dot(x + sx * i, y + sy * i, 0.66)
    for i in range(5):  # five short tracks with a via, right of the ROMs
        c.path([(167.4, 206 - i * 2.4), (171 + i * 1.3, 206 - i * 2.4), (174 + i * 1.5, 203.6 - i * 2.4)])
        c.dot(174 + i * 1.5, 203.6 - i * 2.4, 0.8)
    chips = pins()
    for (x, y), (a, b), q in chips:
        big = len(q) >= 22
        for u, v in q:
            along = b >= a  # pins along y: tracks leave sideways
            s = (1 if u > x else -1) if along else (1 if v > y else -1)
            ln, j = r.uniform(2.0, 3.6), r.choice((-1.1, 0, 1.1))
            if big and along:  # memory: each pin runs across to the next chip with one small step
                g = 4.4 if len(q) == 22 else 2.4
                c.path(
                    [(u, v), (u + s * g * 0.4, v), (u + s * (g * 0.4 + 0.9), v + 0.9), (u + s * g * 1.3, v + 0.9)], 0.32
                )
            elif along:
                c.path([(u, v), (u + s * ln, v), (u + s * (ln + 1), v + j)], 0.32)
                if r.random() < 0.3:
                    c.dot(u + s * (ln + 1), v + j, 0.6)
            else:
                c.path([(u, v), (u, v + s * ln), (u + j, v + s * (ln + 1.2)), (u + j, v + s * (ln + 3))], 0.32)
    free = lambda x, y: all(abs(x - m[0]) > h[0] + 1 or abs(y - m[1]) > h[1] + 1 for m, h, _ in chips)  # noqa: E731
    for _ in range(300):
        x, y = r.uniform(-25, 168), r.uniform(232, 440)
        if free(x, y):
            c.dot(x, y, 0.62)
            if r.random() < 0.5:
                c.path([(x, y), (x + r.choice((-2, 2)), y + 2), (x + r.choice((-2, 2)), y + 5)], 0.3)
    for _, _, q in chips:
        for u, v in q:
            c.dot(u, v, 0.78)
    small_pads(c)
    fingers(c, True)
    ink = (150, 202, 178)
    say = lambda *a, **kw: print_at(c.im, *a, **kw)  # noqa: E731
    for x, s in ((-7.6, "COPYRIGHT 1977"), (-3.2, "COMMODORE"), (1.2, "INTERNATIONAL")):
        say(x, 146, s, 2.5, ink, 90)
    say(181.6, 147, "PET MAIN LOGIC ASSY   320008", 2.5, ink, 90)
    for s, y in zip("HGFEDCBA", (200, 238, 263, 287, 322, 358, 387, 420), strict=True):
        say(174.4, y, s, 2.6, ink, 90)
    say(174.4, 164, "I", 2.6, ink, 90)
    say(174.4, 131, "J", 2.6, ink, 90)
    for i in range(9):
        say(-0.5 + 19.9 * i, 115.2, str(9 - i), 2.4, ink, 180)
    for i, s in enumerate("ABCDEFHJKLMNPRSTUVWX"[:10] + "0123456789"):
        say(lay.KEYS[0] + (9.5 - i) * -2.54, 214.4, s, 1.5, ink)
    for s, x, y in (("J5", -20, 209.5), ("J7", -40.5, 306), ("J8", -36, 201), ("J3", -53, 213)):
        say(x, y, s, 2.0, ink)
    for i, s in enumerate(("GND", "+5", "MOTOR", "READ", "WRITE", "SENSE")):
        say(-52, 235.9 - i * 3.96, s, 1.5, ink)
    d.rectangle((*P(lay.X0, lay.Y0 + 0.5), *P(lay.X1, lay.Y0)), fill=(120, 134, 96))
    c.im.save(path)


def solder_side(path):
    """The back: tracks mostly front to rear, every pin a tin dot. Drawn as if seen through the board.
    Its tracks are an ESTIMATE; the print is read from a video of another board of this number."""
    k = 5.0
    c = Copper(27, (44, 104, 78), k)
    r = c.r
    c.rect(lay.X0, lay.Y0, lay.X1, 110)
    c.rect(-72, 113, -14, 197, POUR)
    for x in [(a + b) / 2 for a, b in zip(lay.COL, lay.COL[1:], strict=False)] + [-14, 168]:
        n = 6 if x > 0 else 4
        for i in range(n):
            y0, y1 = r.uniform(116, 210), r.uniform(300, 440)
            m, h = r.uniform(y0 + 10, y1 - 10), r.choice((-1.2, 1.2))
            v = x + (i - n / 2) * 1.2
            c.path([(v, y0), (v, m), (v + h, m + 1.2), (v + h, y1)], 0.4)
            c.dot(v, y0, 0.7)
            c.dot(v + h, y1, 0.7)
    for y in (185, 213, 256, 296, 372, 405):
        c.path([(-30, y), (180, y)], 1.8)
    for _, _, q in pins():
        for u, v in q:
            if r.random() < 0.5:
                c.path([(u, v), (u + r.choice((-3, 3)), v)], 0.45)
            c.dot(u, v, 1.05)
    small_pads(c)
    fingers(c, False)
    print_at(c.im, 120, 440, "PET MAIN LOGIC   PART NO. 320027", 2.6, (156, 206, 182), 0, True, k)
    c.im.save(path)


# --- small faces -----------------------------------------------------------------

PPM = 11.5


def chip(w, h, lines, bg, ink, mm=1.5, turn=True):
    """Chip face w across the pins, h along them; the text runs along the chip, the notch at its start (towards -y)."""
    im = art.Image.new("RGB", (round(h * PPM), round(w * PPM)), bg)
    d = art.ImageDraw.Draw(im)
    q, dark = 0.9 * PPM, tuple(round(c * 0.55) for c in bg)
    d.pieslice((-q, im.height / 2 - q, q, im.height / 2 + q), -90, 90, fill=dark)
    if h > 34:  # ejector marks of the big moulded cases
        for x in (0.2, 0.8):
            d.ellipse(
                (im.width * x - 16, im.height / 2 - 16, im.width * x + 16, im.height / 2 + 16),
                outline=tuple(c + 14 for c in bg),
                width=2,
            )
    n = len(lines)
    for i, s in enumerate(lines):
        y = im.height / 2 + (i - (n - 1) / 2) * mm * PPM * 1.55
        if s == "mos":
            f = face("Michroma.ttf", mm * PPM * 1.5)
            d.text((im.width / 2, y), "mos", font=f, fill=ink, anchor="mm", stroke_width=1, stroke_fill=ink)
        else:
            d.text((im.width / 2, y), s, font=face(FONT, mm * PPM * 1.35), fill=ink, anchor="mm")
    return im.rotate(90, expand=True) if turn else im


def ceramic(w, h):
    """MCS 6550 in white ceramic: grey-brown lid in the middle, gilt tracks running to its corner."""
    im = art.Image.new("RGB", (round(h * PPM), round(w * PPM)), COLOURS["ceramic"])
    d = art.ImageDraw.Draw(im)
    W, H = im.size
    for i in range(4):
        d.line(
            (
                W * 0.03,
                H * (0.9 - i * 0.07),
                W * (0.24 - i * 0.04),
                H * (0.9 - i * 0.07),
                W * 0.36,
                H * (0.8 - i * 0.12),
            ),
            fill=(206, 176, 104),
            width=4,
        )
    d.rectangle((W * 0.33, H * 0.03, W * 0.72, H * 0.97), fill=(140, 132, 118))
    d.rectangle((W * 0.34, H * 0.06, W * 0.71, H * 0.94), fill=(158, 150, 136))
    for i, (s, z) in enumerate((("mos", 1.5), ("MCS 6550", 1.25), ("3778 A", 1.25))):
        f = face("Michroma.ttf" if s == "mos" else FONT, z * PPM * 1.3)
        d.text((W * 0.525, H * (0.27 + i * 0.23)), s, font=f, fill=(52, 48, 44), anchor="mm")
    d.ellipse((W * 0.12, H * 0.28, W * 0.26, H * 0.62), outline=(190, 188, 200), width=3)
    d.pieslice((-14, H / 2 - 16, 16, H / 2 + 16), -90, 90, fill=(30, 28, 28))
    return im.rotate(90, expand=True)


def strip(bg, bands, w=72, h=16):
    im = art.Image.new("RGB", (w, h), bg)
    for x0, x1, c in bands:
        art.ImageDraw.Draw(im).rectangle((x0 * w, 0, x1 * w, h), fill=c)
    return im


def lines(w, h, rows, bg, k=PPM):
    """Label with rows of (text, x and y as fractions, height mm, colour[, anchor])."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for s, x, y, mm, c, *a in rows:
        d.text((im.width * x, im.height * y), s, font=face(FONT, mm * k * 1.35), fill=c, anchor=a[0] if a else "mm")
    return im


def sleeve(w, h, rows, bg, ink, k=9):
    """Print of a lying round part, turned so that x runs along it."""
    return lines(w, h, [(s, 0.5, y, mm, ink) for s, y, mm in rows], bg, k)


def keyboard_back():
    """Brown phenolic board seen from below, 228 x 76 mm, its tab apart: rows of small holes."""
    k, r = 3.5, random.Random(73)
    im = ground((round(228 * k), round(76 * k)), (134, 62, 34), 73)
    d = art.ImageDraw.Draw(im)
    for _ in range(46):
        x, y, q = r.uniform(8, 220) * k, r.uniform(8, 68) * k, 0.95 * k
        d.ellipse((x - q, y - q, x + q, y + q), fill=(206, 130, 62))
    return im


def tape_label():
    """Label under the cassette unit; the line for the serial number stays empty."""
    im = art.Image.new("RGB", (round(54 * PPM), round(26 * PPM)), (206, 206, 204))
    d = art.ImageDraw.Draw(im)
    ink, k = (34, 34, 38), PPM
    chicken(d, 2.4 * k, 1.8 * k, 4.6 * k, ink)
    d.text(
        (8.4 * k, 4.2 * k),
        "commodore",
        font=face("Michroma.ttf", 4.4 * k),
        fill=ink,
        anchor="lm",
        stroke_width=1,
        stroke_fill=ink,
    )
    for i, (s, z) in enumerate((("DATASSETTE", 3.2), ("SERIAL NO.", 3.0), ("MADE IN TAIWAN", 2.7))):
        y = (7.4 + 6.2 * i) * k
        d.line((0, y, im.width, y), fill=ink, width=3)
        d.text((3 * k, y + 3.2 * k), s, font=face(FONT, z * k * 1.3), fill=ink, anchor="lm")
    return im


def tube_label():
    red, ink = (196, 40, 44), (44, 42, 46)
    rows = [("9VATP4", 0.2, 0.12, 5.0, ink), ("SERIAL NO.", 0.64, 0.12, 2.0, ink)]
    text = (
        "WARNING: THIS PICTURE TUBE EMPLOYS",
        "X-RADIATION AND IMPLOSION PROTECTION.",
        "REPLACE WITH A TUBE OF THE SAME",
        "TYPE NUMBER FOR CONTINUED SAFETY.",
    )
    rows += [(s, 0.06, 0.32 + i * 0.12, 2.3, red, "lm") for i, s in enumerate(text)]
    rows += [
        ("HIGH-VACUUM TUBE IS DANGEROUS TO HANDLE.", 0.06, 0.82, 1.9, ink, "lm"),
        ("REFER SERVICING TO QUALIFIED PERSONNEL.", 0.06, 0.92, 1.9, ink, "lm"),
    ]
    return lines(70, 40, rows, (232, 230, 222), 9)


def monitor_board(top):
    """Board of the monitor, 224 x 176 mm. Tracks are an ESTIMATE; colours after the photographs."""
    k, r = 3.5, random.Random(9 + top)
    base, line = ((112, 98, 66), (88, 116, 90)) if top else ((26, 96, 52), (56, 138, 84))
    im = ground((round(224 * k), round(176 * k)), base, 9 + top)
    d = art.ImageDraw.Draw(im)
    for _ in range(95 if top else 190):
        x, y, pts = r.uniform(6, 218), r.uniform(6, 170), []
        for i in range(r.randrange(2, 5)):
            pts.append((x * k, y * k))
            x, y = (x + r.uniform(-24, 24), y) if i % 2 else (x, y + r.uniform(-18, 18))
            x, y = min(219, max(5, x)), min(171, max(5, y))
        pts.append((x * k, y * k))
        d.line(pts, fill=line, width=r.choice((4, 6, 9)), joint="curve")
        for u, v in pts[:: len(pts) - 1]:
            d.ellipse((u - 5, v - 5, u + 5, v + 5), fill=TIN)
    if not top:
        for i in range(130):
            x, y = r.uniform(10, 740), r.uniform(10, 590)
            s = f"{r.choice('RCQD')}7{i % 90 + 10}"
            d.text((x, y), s, font=face(FONT, 12), fill=(224, 232, 222))
            d.rectangle((x - 3, y + 15, x + 26, y + 24), outline=(224, 232, 222), width=2)
        im = im.transpose(art.Image.FLIP_LEFT_RIGHT)
    return im


def artwork(a):
    top_side(f"{a}/pet_board.png")
    solder_side(f"{a}/pet_solder.png")
    at = art.Atlas(2048, 2304, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    pics = {}
    put = pics.__setitem__

    put("mon_top", monitor_board(1))
    put("mon_back", monitor_board(0))
    put("keyback", keyboard_back())
    put("tubelabel", tube_label())
    put("tapelabel", tape_label())
    black, print_, faint = bits.PATCHES["chip"], (196, 196, 192), (150, 150, 150)
    big, wide = 13.24, 8.16  # what Kit.dip lays the label on
    ln = lambda n: n / 2 * 2.54 + 0.3  # noqa: E731
    put("cpu", chip(big, ln(40), ("mos", "MCS 6502", "1978"), black, faint, 1.5))
    put("via", chip(big, ln(40), ("mos", "MPS 6522", "1178"), black, faint, 1.5))
    for n in ("pia1", "pia2"):
        put(n, chip(big, ln(40), ("mos", "MPS 6520", "1578"), black, faint, 1.5))
    put("chargen", chip(big, ln(28), ("mos", "MPS 6540", "010 1978"), black, faint, 1.7))
    for i, s in enumerate(lay.ROMS):
        put(f"rom{i}", chip(big, ln(28), ("mos", "MPS 6540", s) if s else (), black, print_, 1.9))
    put("ram", ceramic(wide, ln(22)))
    put("ramblack", chip(wide, ln(22), ("MOS", "MPS 6550", "1978"), black, faint, 1.4))
    for n, s, p in (
        ("lsa", "SN74LS00N", 14),
        ("lsb", "SN74LS157N", 14),
        ("lsc", "SN74LS74N", 14),
        ("ls244", "SN74LS244N", 20),
        ("ne555", "", 8),
    ):
        put(n, chip(5.62, ln(p), (s, "MALAYSIA 7808") if s else (), black, faint, 1.25))
    put("ls100", chip(big, ln(24), ("SN74100N", "MALAYSIA 7808"), black, print_, 1.7))
    put("ls154", chip(big, ln(24), ("DM74154N", "9311"), black, print_, 1.7))
    tan, gold = (206, 156, 92), (186, 146, 62)
    brown, blk, red, orange, yellow = (92, 52, 30), (24, 22, 22), (160, 44, 32), (206, 104, 36), (222, 186, 50)
    for i, s in enumerate(((brown, blk, red), (brown, blk, orange), (yellow, (110, 60, 130), red), (red, red, brown))):
        put(
            f"res{i}",
            strip(tan, [(0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.82, gold)]),
        )
    put("diode", strip((30, 30, 32), [(0.72, 0.86, (190, 190, 188))]))
    rows = [("MALLORY  MADE IN USA", 0.3, 5), ("TYPE CGS", 0.37, 5), ("23000MFD  15VDC", 0.44, 5), ("POS  +85°C", 0.51, 5),
            ("MAX SURGE 20VDC", 0.58, 5), ("20-98630", 0.65, 5), ("235-7838", 0.72, 5)]  # fmt: skip
    put("mallory", sleeve(100, 111, rows, (24, 132, 200), (14, 30, 60), 4.5))
    put(
        "np",
        sleeve(
            38,
            57,
            [("10MFD 25VNP", 0.25, 4), ("85°C 7812", 0.4, 3), ("10MFD 25VNP", 0.75, 4)],
            (186, 186, 180),
            (40, 40, 44),
            6,
        ),
    )
    can = art.Image.new("RGB", (120, 270), COLOURS["bluecan"])
    for y in (30, 165):  # pale stripe with its minus sign, twice round
        art.ImageDraw.Draw(can).rectangle((0, y, 120, y + 34), fill=(150, 170, 216))
        art.ImageDraw.Draw(can).rectangle((44, y + 14, 76, y + 20), fill=COLOURS["bluecan"])
    put("stripecan", can)
    put("cansmall", sleeve(14, 30, [("220uF", 0.3, 3)], (26, 26, 30), (190, 190, 190), 7))
    im = art.Image.new("RGB", (44, 508), (30, 30, 32))  # one rail of a chip socket, 20 contacts
    for i in range(20):
        art.ImageDraw.Draw(im).rectangle(
            (12, i * 25.4 + 7, 32, i * 25.4 + 18), fill=(120, 118, 108), outline=(10, 10, 10), width=2
        )
    put("rail", im)
    # the core seen from the side: thin laminations
    im = art.Image.new("RGB", (64, 256), COLOURS["core"])
    for i in range(0, 256, 4):
        art.ImageDraw.Draw(im).line((0, i, 64, i), fill=(62, 66, 72) if i % 8 else (22, 23, 26), width=2)
    put("lamina", im)
    im = art.Image.new("RGB", (64, 128), COLOURS["copper"])
    for i in range(0, 64, 3):
        art.ImageDraw.Draw(im).line((i, 0, i, 128), fill=(196, 108, 58), width=1)
    put("winding", im)
    for name, im in sorted(pics.items(), key=lambda p: -p[1].height):  # the shelves of the atlas fill best by height
        rects[name] = (at.add(im), im.width / im.height)
    for n, c in (bits.PATCHES | COLOURS).items():
        q = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    at.im.convert("RGB").save(f"{a}/pet_inside.png")
    return {"in_uv": uv, "in": rects}


if __name__ == "__main__":
    import sys

    artwork(sys.argv[1])
