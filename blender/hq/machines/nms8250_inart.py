"""Philips NMS 8250, inside: the pictures of its three boards and the labels of the small parts, drawn from nms8250_layout."""

import math
import random

import art
import bits
from c64_art import face
from machines import nms8250_copper as copper
from machines import nms8250_layout as lay

FONT = "BarlowSemi-Medium.ttf"
SILK, SILK_B = (212, 222, 204), (226, 208, 176)
MASK, POUR, LINE = (20, 70, 50), (28, 88, 60), (38, 104, 70)
PAPER, PAPER_L = (148, 94, 42), (152, 97, 45)
TIN, DIM = (186, 184, 168), (118, 124, 104)


class Pen:
    """Draws on one board of the sheet in millimetres of the machine."""

    def __init__(self, im, name, ink):
        self.ox, self.oy, self.k, self.box = lay.SHEET[name]
        self.im, self.d, self.ink = im, art.ImageDraw.Draw(im), ink

    def p(self, x, y):
        return self.ox + (x - self.box[0]) * self.k, self.oy + (self.box[3] - y) * self.k

    def rect(self, x0, y0, x1, y1, fill=None, line=0.0, ink=None):
        a, b = self.p(min(x0, x1), max(y0, y1)), self.p(max(x0, x1), min(y0, y1))
        self.d.rectangle(
            (*a, *b), fill=fill, outline=(ink or self.ink) if line else None, width=max(1, round(line * self.k))
        )

    def path(self, pts, w, c):
        self.d.line([self.p(*q) for q in pts], fill=c, width=max(1, round(w * self.k)), joint="curve")

    def dot(self, x, y, r, c, hole=None):
        a, b = self.p(x, y)
        r *= self.k
        self.d.ellipse((a - r, b - r, a + r, b + r), fill=c)
        if hole:
            r *= 0.5
            self.d.ellipse((a - r, b - r, a + r, b + r), fill=hole)

    def ring(self, x, y, r, w=0.2):
        a, b = self.p(x, y)
        r *= self.k
        self.d.ellipse((a - r, b - r, a + r, b + r), outline=self.ink, width=max(1, round(w * self.k)))

    def word(self, x, y, s, mm, turn=-90, ink=None):
        """Text of `mm` height round (x, y); -90 reads from the rear to the front, as most of the printing does."""
        f = face(FONT, mm * self.k * 1.4)
        w = round(f.getlength(s)) + 6
        t = art.Image.new("L", (w, round(mm * self.k * 1.9)), 0)
        art.ImageDraw.Draw(t).text((w / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
        t = t.rotate(turn, expand=True) if turn else t
        a, b = self.p(x, y)
        self.im.paste(ink or self.ink, (round(a - t.width / 2), round(b - t.height / 2)), t)

    def outline(self, x, y, n):
        """Printed outline of a chip along x with its notch to -x."""
        a, b = n / 4 * 2.54 + 1.0, (15.24 if n >= 28 else 7.62) / 2 + 1.5
        self.rect(x - a, y - b, x + a, y + b, None, 0.22)
        self.path([(x - a, y - 1.2), (x - a + 1.6, y - 1.2), (x - a + 1.6, y + 1.2), (x - a, y + 1.2)], 0.22, self.ink)


def twigs(rnd, half, reach):
    """A short track away from a pin: straight, then aslant, then on."""
    ln, q = rnd.uniform(1.0, reach), rnd.choice((-1, 0, 1)) * rnd.uniform(0.6, 2.6)
    s = 1 if half > 0 else -1
    return [(0, 0), (0, s * ln), (q, s * (ln + abs(q))), (q, s * (ln + abs(q) + rnd.uniform(0, reach)))]


def main_board(im):
    rnd = random.Random(8250)
    b = Pen(im, "main", SILK)
    x0, y0, x1, y1 = lay.MAIN
    b.rect(x0, y0, x1, y1, MASK)
    chips = lay.main_chips()
    blank = [(*lay.PAGE[p](x, y), n, ref, name) for ref, p, x, y, n, name in lay.BLANK]
    for q in ((x0 + 1, y0 + 1, x1 - 1, y0 + 5), (x0 + 1, y0 + 1, x0 + 4, y1 - 1), (x1 - 4, y0 + 1, x1 - 1, y1 - 1), (x0 + 4, 296, -52, y1 - 1), (-78, 60, -60, 104), (108, 282, 141, y1 - 1),
              (64, 254, 96, 276), (-10, 292, 24, y1 - 2), (60, 40, 100, 58), (-84 + 6, 160, -60, 206), (110, 104, 141, 118), (-60, 74, 0, 104)):  # fmt: skip
        b.rect(*q, POUR)
    rows = sorted({round(c[3], 0) for c in chips})
    # bundles along the chip columns and between them
    for y in rows:
        for _ in range(3):
            n, a = rnd.randrange(3, 9), rnd.uniform(x0 + 8, 40)
            e, m = a + rnd.uniform(50, 130), rnd.uniform(0.2, 0.7)
            e = min(e, x1 - 8)
            off, j = rnd.uniform(-6, 6), rnd.choice((-1, 1)) * rnd.uniform(1.5, 5)
            for i in range(n):
                yy, mx = y + off + i * 0.78, a + (e - a) * m + i * 0.78
                b.path([(a + i * 1.3, yy), (mx, yy), (mx + abs(j), yy + j), (e - i * 1.7, yy + j)], 0.3, LINE)
    for _ in range(26):
        x, a, n = rnd.uniform(-60, 128), rnd.uniform(y0 + 8, 190), rnd.randrange(3, 8)
        e, j = min(a + rnd.uniform(40, 130), y1 - 10), rnd.choice((-1, 1)) * rnd.uniform(2, 7)
        for i in range(n):
            m = (a + e) / 2 + i * 0.8
            b.path(
                [
                    (x + i * 0.8, a + i * 1.2),
                    (x + i * 0.8, m),
                    (x + i * 0.8 + j, m + abs(j)),
                    (x + i * 0.8 + j, e - i * 1.4),
                ],
                0.3,
                LINE,
            )
    holes = [(c[2] + dx, c[3] + dy, dy) for c in chips for dx, dy in lay.pins(c[4])] + [
        (c[0] + dx, c[1] + dy, dy) for c in blank for dx, dy in lay.pins(c[2])
    ]
    vx, vy = lay.PAGE["B"](*lay.VDP[1:])
    holes += [(vx + dx, vy + dy, dy) for dx, dy in lay.pins(64, 19.05)]
    for x, y, half in holes:
        for _ in range(2 if rnd.random() < 0.4 else 1):
            b.path([(x + dx, y + dy) for dx, dy in twigs(rnd, half * rnd.choice((1, 1, -1)), 5)], 0.3, LINE)
    sx, sy = lay.PAGE["A"](*lay.MSX[1:])
    msx = [(dx, dy) for dx, dy, *_ in flat_pins()]
    for dx, dy in msx:
        g = math.hypot(dx, dy)
        q = rnd.uniform(4, 11)
        b.path([(sx + dx, sy + dy), (sx + dx * (1 + q / g), sy + dy * (1 + q / g))], 0.28, LINE)
    # vias stand between the chips
    bodies = [(c[2], c[3], c[4] * 0.635 + 1.4, (15.24 if c[4] >= 28 else 7.62) / 2 + 1.2) for c in chips] + [
        (vx, vy, 30, 12),
        (sx, sy, 13, 10),
    ]
    for _ in range(1500):
        x, y = rnd.uniform(x0 + 4, x1 - 4), rnd.uniform(y0 + 4, y1 - 24)
        if all(abs(x - q[0]) > q[2] or abs(y - q[1]) > q[3] for q in bodies):
            b.dot(x, y, 0.62, DIM, (62, 74, 58))
    for x, y, _ in holes:
        b.dot(x, y, 0.8, TIN, None)
    for x, y, _ in holes[len(holes) - 64 - sum(c[2] for c in blank) : -64]:
        b.dot(x, y, 0.42, (70, 80, 64))
    for dx, dy in msx:
        along = abs(dy) > 8
        b.rect(
            sx + dx - (0.2 if along else 1),
            sy + dy - (1 if along else 0.2),
            sx + dx + (0.2 if along else 1),
            sy + dy + (1 if along else 0.2),
            TIN,
        )
    for _, ref, x, y, n, _ in chips:
        b.outline(x, y, n)
        b.word(x - n / 4 * 2.54 + 2.6, y + (15.24 if n >= 28 else 7.62) / 2 + 2.9, ref, 1.5, 0)
    for x, y, n, ref, name in blank:
        b.outline(x, y, n)
        b.word(x - n / 4 * 2.54 + 2.6, y + (15.24 if n >= 28 else 7.62) / 2 + 2.9, ref, 1.5, 0)
        b.word(x, y, name, 2.4, 0)
    b.rect(vx - 30, vy - 12.4, vx + 30, vy + 12.4, None, 0.22)
    b.word(vx - 32, vy, "IC106", 1.7)
    b.rect(sx - 14, sy - 11, sx + 14, sy + 11, None, 0.22)
    b.word(sx - 15.6, sy, "IC101", 1.7)
    for i, (p, x, y) in enumerate(lay.DISCS):
        x, y = lay.PAGE[p](x, y)
        b.word(x, y - 4.9, f"C{124 + i}", 1.3, 0)
        for s in (-1, 1):
            b.dot(x, y + s * 2.5, 0.85, TIN)
    for i, (p, x, y, dia, *_) in enumerate(lay.CANS):
        x, y = lay.PAGE[p](x, y)
        b.ring(x, y, dia / 2 + 0.5)
        b.word(x + dia / 2 + 1.8, y, f"C{101 + i}", 1.5)
    for i, (p, x, y, along, kind) in enumerate(lay.AXIAL):
        x, y = lay.PAGE[p](x, y)
        b.word(
            x + (0 if along else 1.4),
            y + (1.5 if along else 0),
            f"{'D' if kind == 'd' else 'R'}{101 + i}",
            1.2,
            0 if along else -90,
        )
        for s in (-1, 1):
            b.dot(x + s * 5 * along, y + s * 5 * (1 - along), 0.8, TIN)
    for p, x, y, *_ in lay.SIPS:
        x, y = lay.PAGE[p](x, y)
        b.rect(x - 12, y - 1.7, x + 12, y + 1.7, None, 0.2)
    b.rect(-65.5, 306, -44, 313, None, 0.2)
    for s, x, y in lay.NAMES:
        b.word(*lay.A(x, y), s, 1.9)
    for n, p, x, y, c, pitch, along in lay.PLUGS:
        x, y = lay.PAGE[p](x, y)
        b.word(x + 5, y, n, 2.2)
        for i in range(c):
            d = (i - (c - 1) / 2) * pitch
            b.dot(x + d * along, y + d * (1 - along), 1.0, TIN)
    for n, p, x, y, c in lay.HEADERS:
        x, y = lay.PAGE[p](x, y)
        b.word(x - (0 if n == "MG" else c * 1.27 + 4), y + (c * 1.27 + 4 if n == "MG" else 0), n, 2.2)
    b.word(56, 40.4, "SANYO", 3.6, 0)
    b.word(96, 40.4, "MADE IN JAPAN", 2.0, 0)
    for p, x, y in lay.HOLES:
        x, y = lay.PAGE[p](x, y)
        b.dot(x, y, 3.6, TIN)
        b.dot(x, y, 1.7, (30, 30, 30))
    # solder side
    u = Pen(im, "main_u", SILK)
    u.rect(x0, y0, x1, y1, (24, 78, 54))
    for _ in range(170):
        x, y, n = rnd.uniform(x0 + 6, x1 - 40), rnd.uniform(y0 + 6, y1 - 6), rnd.randrange(2, 7)
        ln, j = rnd.uniform(20, 70), rnd.choice((-1, 1)) * rnd.uniform(2, 8)
        for i in range(n):
            u.path(
                [
                    (x, y + i * 0.9),
                    (min(x + ln, x1 - 12), y + i * 0.9),
                    (min(x + ln + abs(j), x1 - 4), y + i * 0.9 + j),
                ],
                0.36,
                LINE,
            )
    for x, y, _ in holes:
        u.dot(x, y, 0.95, (176, 178, 168))
    for q in (lay.DISCS, lay.CANS, lay.AXIAL):
        for p, x, y, *_ in q:
            x, y = lay.PAGE[p](x, y)
            for s in (-1, 1):
                u.dot(x, y + s * 2.5, 0.95, (176, 178, 168))
    for n, p, x, y, c in lay.HEADERS:
        x, y = lay.PAGE[p](x, y)
        for i in range(c):
            q = (i - (c - 1) / 2) * 2.54
            for s in (-1.27, 1.27):
                u.dot(*((x + s, y + q) if n == "MG" else (x + q, y + s)), 0.95, (176, 178, 168))
    for p, x, y in lay.HOLES:
        x, y = lay.PAGE[p](x, y)
        u.dot(x, y, 3.6, (176, 178, 168))
        u.dot(x, y, 1.7, (30, 30, 30))


def flat_pins():
    """Leads of the S-3527 round its middle: 30 along each long side (x), 20 along each short one, 0.65 mm apart."""
    out = [((i - 14.5) * 0.65, s * 9.0, 0, s) for i in range(30) for s in (-1, 1)]
    return out + [(s * 12.0, (i - 9.5) * 0.65, s, 0) for i in range(20) for s in (-1, 1)]


def brown(im, name, rnd):
    """Base of a phenolic board with its printing on the bare side; the copper is underneath."""
    b, u = Pen(im, name, SILK_B), Pen(im, name + "_u", SILK_B)
    x0, y0, x1, y1 = b.box
    b.rect(x0, y0, x1, y1, PAPER)
    for _ in range(60):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        b.rect(
            x,
            y,
            min(x1, x + rnd.uniform(8, 50)),
            min(y1, y + rnd.uniform(4, 24)),
            PAPER_L if rnd.random() < 0.5 else PAPER,
        )
    (copper.analog if name == "analog" else copper.supply)(u)
    return b


def analog_board(im):
    rnd = random.Random(41676)
    b = brown(im, "analog", rnd)
    hole = (74, 40, 18)
    for ref, p, x, y, n, turn, _ in lay.V_CHIPS:
        x, y = lay.PAGE[p](x, y)
        a, c = n / 4 * 2.54 + 1.2, 5.4
        a, c = (a, c) if turn == -90 else (c, a)
        b.rect(x - a, y - c, x + a, y + c, None, 0.24)
    for i, (p, x, y, dia, *_) in enumerate(lay.V_CANS):
        x, y = lay.PAGE[p](x, y)
        b.ring(x, y, dia / 2 + 0.5, 0.24)
        b.rect(x - dia / 2 - 2.6, y - 1, x - dia / 2, y + 1, SILK_B)
        b.word(x + dia / 2 + 2, y, f"C{lay.V_CAN_NO[i]}", 1.6, 90)
    for i, (p, x, y, turn) in enumerate(lay.V_TO92):
        x, y = lay.PAGE[p](x, y)
        b.word(x, y - 4.2, f"Q{lay.V_TO92_NO[i]}", 1.9, 0)
        b.word(x - 4, y - 1, "E", 1.4, 0)
        b.word(x + 4, y - 1, "B", 1.4, 0)
    for i, (p, x, y, up) in enumerate(lay.V_RES):
        x, y = lay.PAGE[p](x, y)
        b.word(x - 1.9 * up, y + 1.9 * (1 - up), f"R{no}" if (no := lay.V_RES_NO[i]) else "", 1.6, 90 * up)
        for s in (-1, 1):
            b.dot(x + s * 5 * (1 - up), y + s * 5 * up, 0.6, hole)
    for i, (p, xa, ya, xb, yb) in enumerate(lay.V_WIRE):
        q = [lay.PAGE[p](xa, ya), lay.PAGE[p](xb, yb)]
        up = xa == xb
        b.path(q, 0.25, SILK_B)
        b.word(
            (q[0][0] + q[1][0]) / 2 - 1.6 * up,
            (q[0][1] + q[1][1]) / 2 + 1.6 * (not up),
            f"J{no}" if (no := lay.V_WIRE_NO[i]) else "",
            1.6,
            90 * up,
        )
        for e in q:
            b.dot(*e, 0.6, hole)
    for i, (p, x, y) in enumerate(lay.V_DISC):
        x, y = lay.PAGE[p](x, y)
        b.word(x, y - 2.8, f"C{lay.V_DISC_NO[i]}", 1.6, 0)
    for n, p, x, y, c, pitch, along in lay.V_PLUGS:
        x, y = lay.PAGE[p](x, y)
        b.word(x + (0 if along else 5.4), y + (5 if along else 0), n, 2.2, 0)
    for s, p, x, y in lay.V_NAMES:
        b.word(*lay.PAGE[p](x, y), s, 2.0, 0)
    x, y = lay.PAGE["C"](605, 330)
    b.rect(x - 21, y - 7, x + 21, y + 9, None, 0.24)
    for p, x, y in lay.V_HOLES:
        x, y = lay.PAGE[p](x, y)
        b.ring(x, y, 4.2, 0.3)
        b.dot(x, y, 1.9, (60, 40, 26))


def supply_board(im):
    b = brown(im, "supply", random.Random(41674))
    for s, x, y, mm, turn in lay.P_TEXT:
        b.word(*lay.E(x, y), s, mm, turn)
    for s, x, y, mm in (
        ("CAUTION : FUSE", -103.9, 206, 2.1),
        ("(F1001) IS ALIVE EVEN", -106.8, 206, 1.3),
        ("WHEN POWER SWITCH IS", -109.2, 206, 1.3),
        ("OFF.", -111.6, 217, 1.3),
    ):
        b.word(x, y, s, mm)
    b.word(*lay.E(1125, 85), "41 674 B12", 1.9)
    for n, x, y, c, pitch, along in lay.P_PLUGS:
        x, y = lay.E(x, y)
        h = 16.2 if n == "PC" else c * pitch / 2 + (0.8 if n == "PO" else -0.6)
        w = (h, 2.1) if along else (2.1, h)
        b.rect(x - w[0], y - w[1], x + w[0], y + w[1], None, 0.22)
    for x, y, along in lay.P_FUSES:
        x, y = lay.E(x, y)
        w = (15.0, 4.0) if along else (4.0, 15.0)
        b.rect(x - w[0], y - w[1], x + w[0], y + w[1], None, 0.22)
    a = lay.SINK
    b.rect(*lay.E(a[0], a[1]), *lay.E(a[2], a[3]), None, 0.22)
    for x, y in lay.P_HOLES:
        x, y = lay.E(x, y)
        b.dot(x, y, 2.6, (188, 122, 54))
        b.dot(x, y, 1.7, (60, 40, 26))


# --- labels -----------------------------------------------------------------------


def chip(w, h, lines, k=16.0, bg=None, ink=(150, 150, 146), size=2.0, logo=False):
    """Face of a chip: h mm along its pins, notch at the left of the text, which reads towards the other end."""
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg or bits.PATCHES["chip"])
    d = art.ImageDraw.Draw(im)
    r = 1.0 * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=tuple(c // 2 for c in bg or bits.PATCHES["chip"]))
    rows = [s for s in lines if s]
    for i, s in enumerate(rows):
        y = im.height * (i + 1) / (len(rows) + 1) + (0 if len(rows) > 1 else k * 0.8)
        d.text((im.width * 0.54, y), s, font=face(FONT, size * k * 1.35), fill=ink, anchor="mm")
    if logo:  # maker's round mark and date before the name
        x, y, q = im.width * 0.2, im.height * 0.36, 0.7 * k
        d.ellipse((x - q, y - q, x + q, y + q), outline=ink, width=2)
        d.text((im.width * 0.6, im.height * 0.3), "7C3 1", font=face(FONT, 1.5 * k * 1.35), fill=ink, anchor="mm")
    return im.rotate(-90, expand=True)


def flat(w, h, rows, bg, ink, k=14.0):
    """Label that reads along x; rows are (text, size mm, x, y from the middle, turn)."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    for s, mm, x, y, turn in rows:
        f = face(FONT, mm * k * 1.4)
        t = art.Image.new("L", (round(f.getlength(s)) + 6, round(mm * k * 1.9)), 0)
        art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
        t = t.rotate(turn, expand=True) if turn else t
        im.paste(ink, (round(im.width / 2 + x * k - t.width / 2), round(im.height / 2 - y * k - t.height / 2)), t)
    return im


def bands(bg, cols):
    im = art.Image.new("RGB", (72, 16), bg)
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in cols:
        d.rectangle((x0 * 72, 0, x1 * 72, 16), fill=c)
    return im


def sleeve(bg, ink, words, minus=True):
    """Sleeve of a standing capacitor: x up it, y once round."""
    im = art.Image.new("RGB", (160, 220), bg)
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(words):
        d.text((80, 40 + i * 30), s, font=face(FONT, 28), fill=ink, anchor="mm")
    if minus:
        d.rectangle((0, 150, 160, 190), fill=ink)
        for x in range(12, 160, 40):
            d.rectangle((x, 166, x + 20, 174), fill=bg)
    return im


def artwork(a):
    sheet = art.Image.new("RGB", lay.SHEET_SIZE, (40, 70, 50))
    main_board(sheet)
    analog_board(sheet)
    supply_board(sheet)
    sheet.save(f"{a}/nms8250_boards.png")
    at = art.Atlas(2048, 1600, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    extra = {"tan": (196, 150, 98), "sky": (74, 138, 176), "sleeve": (24, 26, 32), "yellow": (222, 182, 40), "header": (22, 22, 24), "nylon": (220, 216, 200), "ceramic": (188, 104, 54),
             "cu": (166, 122, 92), "green": (70, 116, 78), "beige": (176, 168, 138), "sink": (22, 22, 24), "alu": (176, 178, 180), "tape": (150, 104, 48), "winding": (92, 58, 34), "orange": (212, 146, 36), "pink": (208, 160, 152), "wblue": (40, 88, 158), "brown": (88, 56, 38), "grey": (138, 138, 134), "blueplug": (34, 84, 168), "olive": (150, 132, 58), "ribbon": (128, 139, 163), "rpink": (178, 104, 146), "rblue": (66, 92, 178)}  # fmt: skip
    for n, c in {**bits.PATCHES, **extra}.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    todo = []

    def put(name, im):
        todo.append((name, im))

    for part, ref, _, _, n, text in lay.main_chips():
        wide = n >= 28
        k = 11.0 if wide else 13.0
        put(ref, chip(12.6 if wide else 5.6, n / 2 * 2.54 + 0.3, text, k, size=2.3 if wide else 1.5, logo=part is None))
    for ref, *_, n, _, text in lay.V_CHIPS:
        put(ref, chip(5.6, n / 2 * 2.54 + 0.3, text, 13.0, size=1.5))
    ink = (176, 176, 170)
    put("msx", flat(20, 14, [("MSX", 2.6, -5.6, 4.2, 0), ("S3527", 2.2, -4.8, 1.2, 0), ("8708 EAAA", 1.5, 4.6, 4.4, 0), ("YAMAHA", 2.0, 4.8, 1.2, 0), ("© 1984 MICROSOFT", 1.35, -1.5, -2.2, 0),
                             ("© 1984 ASCII  JAPAN", 1.35, -0.8, -4.7, 0)], bits.PATCHES["chip"], ink))  # fmt: skip
    put("vdp", flat(57.4, 17.0, [("YAMAHA  V9938", 2.0, 0, 7.0, 0)], bits.PATCHES["chip"], ink, 9))
    put(
        "heatsink",
        flat(
            34, 11.4, [("2P01402", 3.0, 0, 2.3, 0), ("Y3ED-A", 3.0, 0, -2.3, 0)], (206, 208, 208), (120, 124, 126), 11
        ),
    )
    put(
        "pt",
        flat(
            26,
            16,
            [("SANYO", 2.6, 0, 4.4, 0), ("PT0157", 2.6, 0, 0, 0), ("220 V  50 Hz", 1.9, 0, -4.4, 0)],
            (198, 190, 160),
            (52, 48, 40),
            10,
        ),
    )
    put(
        "extbasic",
        flat(20, 8.4, [("EXT. BASIC", 2.0, 0, 1.6, 0), ("V 2.01", 2.0, 0, -1.6, 0)], (226, 224, 216), (30, 30, 34), 14),
    )
    put("d61015", flat(30, 5.4, [("61015 C", 3.8, 0, 0, 0)], (150, 151, 149), (44, 44, 48), 10))
    put(
        "modlabel",
        flat(
            24,
            10,
            [("RF MODULATOR", 1.9, 0, 1.8, 0), ("UHF 30-39", 1.7, 0, -1.9, 0)],
            (214, 214, 208),
            (60, 62, 66),
            10,
        ),
    )
    tan, brn, red, blk = (202, 160, 108), (92, 54, 30), (160, 42, 34), (26, 24, 24)
    org, yel, grn, gold = (206, 106, 38), (214, 180, 48), (50, 110, 66), (186, 150, 70)
    for i, s in enumerate(((brn, blk, red), (yel, (110, 60, 130), brn), (red, red, org), (grn, (54, 84, 150), red))):
        put(
            f"res{i}",
            bands(tan, [*((0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)), (0.76, 0.84, gold)]),
        )
    put("diode", bands((168, 86, 60), [(0.66, 0.82, blk)]))
    put("bigdiode", bands((30, 30, 32), [(0.78, 0.9, (176, 176, 174))]))
    put("smalldiode", bands((60, 74, 92), [(0.7, 0.88, (186, 190, 194))]))
    put("can", sleeve((24, 26, 32), (170, 174, 176), ("ELNA", "85°C 16V", "47µF")))
    put("cansky", sleeve((66, 126, 164), (196, 214, 222), ("NP", "16V", "10µF")))
    put("bigcan", sleeve((20, 20, 22), (142, 142, 140), ("ELNA", "LP 25V", "15000µF"), False))
    put(
        "nicd",
        flat(
            55,
            15,
            [("SANYO", 4.0, -9, 2.4, 0), ("NI-CD  3.6V", 2.6, -9, -3.0, 0), ("+", 6.0, 22, 0, 0)],
            (62, 96, 168),
            (226, 228, 230),
            9,
        ),
    )
    for name, im in sorted(todo, key=lambda q: -q[1].height):  # tall ones first: the shelves fill better
        rects[name] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/nms8250_inside.png")
    return {"in_uv": uv, "in": rects}
