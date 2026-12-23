"""Artwork for the inside of the Amiga 1000 (Pillow only): both faces of both boards, chip labels, small labels.
All of it is drawn from the table in a1000_layout.py; no photograph is used."""

import random

import art
import bits
from machines import a1000_layout as lay
from machines.a500_inart import bands, plain, text

K, SK, DK, KEEP = (
    8.6,
    4.4,
    7.4,
    0.7,
)  # pixels a millimetre (component side, solder side, RAM board); that part of them is stored
MASK, POUR, LINE = (18, 68, 55), (28, 124, 92), (36, 116, 90)
WHITE, TIN, HOLE, GOLD, BARE = (222, 226, 214), (204, 206, 202), (20, 24, 24), (196, 178, 112), (176, 180, 178)
BLUE, RIM, FAINT = (24, 52, 64), (22, 128, 88), (62, 92, 74)
FONT = "BarlowSemi-Medium.ttf"
COLOURS = {"ceramic": (104, 78, 104), "sleeve": (126, 166, 214), "stripe": (36, 44, 128), "tan": (196, 142, 88), "goldlid": (190, 186, 172), "ribbon": (150, 150, 150), "wire_red": (184, 38, 50), "wire_orange": (222, 122, 44),
           "wire_violet": (104, 62, 142), "wire_grey": (96, 98, 102), "nylon": (222, 222, 214), "yellowed": (206, 200, 172), "brownhdr": (72, 50, 40), "green9": (48, 128, 84), "bluejack": (52, 92, 158), "earth": (150, 176, 52),
           "fdpcb": (24, 78, 54), "alu": (168, 170, 172), "coilgreen": (150, 158, 40), "cutgreen": (36, 104, 78), "dark": (24, 24, 26), "lever": (198, 188, 160)}  # fmt: skip
STRIPS = {
    "b": ("resb0", "resb1", "resb2", "resb3"),
    "r": ("resr",),
    "g": ("resg0", "resg1"),
    "y": ("resy",),
    "c": ("resc",),
    "C": ("resc",),
    "d": ("diode",),
    "n": ("coil",),
}


class Sheet:
    """Picture of one board; places are given in the units of the layout, sizes in millimetres."""

    def __init__(self, bx, by, k, bg):
        self.bx, self.by, self.k = bx, by, k
        self.im = art.Image.new("RGB", (round((bx[1] - bx[0]) * k), round((by[1] - by[0]) * k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def at(self, px, py):
        x, y = lay.mm(px, py)
        return (x - self.bx[0]) * self.k, (self.by[1] - y) * self.k

    def rect(self, x0, y0, x1, y1, **kw):
        self.d.rectangle((*self.at(x0, y0), *self.at(x1, y1)), **kw)

    def frame(self, px, py, w, h, width=0.22, ink=WHITE):
        x, y = self.at(px, py)
        a, b = w * self.k / 2, h * self.k / 2
        self.d.rectangle((x - a, y - b, x + a, y + b), outline=ink, width=max(1, round(width * self.k)))

    def fill(self, px, py, w, h, ink):
        x, y = self.at(px, py)
        a, b = w * self.k / 2, h * self.k / 2
        self.d.rectangle((x - a, y - b, x + a, y + b), fill=ink)

    def dot(self, px, py, r, ink=TIN, ring=None, dx=0.0, dy=0.0):
        x, y = self.at(px, py)
        x, y = x + dx * self.k, y - dy * self.k
        for q, c in ((r + 0.3, ring), (r, ink)):
            if c:
                self.d.ellipse((x - q * self.k, y - q * self.k, x + q * self.k, y + q * self.k), fill=c)

    def say(self, px, py, s, cap, ink=WHITE, turn=0):
        text(self.im, self.at(px, py), s, cap * self.k, ink, turn)

    def save(self):
        return self.im.resize((round(self.im.width * KEEP), round(self.im.height * KEEP)), art.Image.LANCZOS)


def chip_pads(px, py, n, wide):
    return [(px, py, s * wide / 2, (i - (n / 2 - 1) / 2) * 2.54) for i in range(n // 2) for s in (-1, 1)]


def pads():
    """Every pin that goes through the main board: (px, py, dx mm, dy mm)."""
    out = []
    for _, _, px, py, n, wide, *_ in lay.CHIPS:
        out += chip_pads(px, py, n, wide)
    for _, px, py in lay.EMPTY:
        out += chip_pads(px, py, 28, 15.24)
    for px, py, n, up in lay.PINS:
        out += [
            (px, py, 0 if up else (i - (n - 1) / 2) * 2.54, (i - (n - 1) / 2) * 2.54 if up else 0) for i in range(n)
        ]
    for px, py, ln, up in lay.PACKS:
        n = round(ln / 2.54)
        out += [
            (px, py, 0 if up else (i - (n - 1) / 2) * 2.54, (i - (n - 1) / 2) * 2.54 if up else 0) for i in range(n)
        ]
    out += [(*lay.FLOPPY, (i - 8) * 2.54, s * 1.27) for i in range(17) for s in (-1, 1)]
    out += [(*lay.POWER, 0, (i - 3) * 3.96) for i in range(7)] + [(*lay.FDPOWER, 0, (i - 1.5) * 2.5) for i in range(4)]
    for px, kind, n in lay.REAR:
        out += [(px, 135 + 15 * q, (i - (n // 2 - q) / 2) * 2.77, 0) for i in range(n // 2 + 1) for q in (0, 1) if n]
    for py in lay.JOYS:
        out += [(1850 - 15 * q, py, 0, (i - (4 - q) / 2) * 2.77) for i in range(5) for q in (0, 1) if i < 5 - q]
    return out


def leads():
    out = []
    for (px, py), up, kind in lay.AXIAL:
        a = 7.6 if kind in "tFC" or (px, py) in lay.LONG else 6.35
        out += [(px, py, 0 if up else s * a, s * a if up else 0) for s in (-1, 1)]
    out += [(px, py, s * d / 4, 0) for px, py, d, _ in lay.BIG for s in (-1, 1)]
    out += [(px, py, s * 1.27, 0) for px, py, _ in lay.TO92 for s in (-1, 0, 1)]
    return out


def traces(s, rnd, fields, line, step=7.2, w=0.3):
    """Traces side by side, each with a jog or two, and some that stop at a via."""
    for x0, y0, x1, y1, way in fields:
        a0, a1, b0, b1 = (x0, x1, y0, y1) if way == "x" else (y0, y1, x0, x1)
        n = int((b1 - b0) / step)
        jogs = sorted(rnd.uniform(a0 + 8, a1 - 8) for _ in range(rnd.randrange(1, 4)))
        offs = [rnd.choice((-1, 1)) * rnd.uniform(8, 26) for _ in jogs]
        for i in range(n):
            c = b0 + (i + 0.5) * step
            lo, hi = a0 + rnd.choice((0, 0, 0, 0.1, 0.35)) * (a1 - a0), a1 - rnd.choice((0, 0, 0, 0.1, 0.3)) * (a1 - a0)
            p = [(lo, c)]
            for j, o in zip(jogs, offs, strict=True):
                e = min(max(c + o, b0 + 2), b1 - 2)
                q = j + (i if o < 0 else -i) * step * 0.4
                if p[-1][0] < q < hi - abs(e - c):
                    p += [(q, c), (q + abs(e - c), e)]
                    c = e
            p.append((hi, c))
            s.d.line(
                [s.at(*(t if way == "x" else t[::-1])) for t in p],
                fill=line,
                width=max(1, round(w * s.k)),
                joint="curve",
            )
            if lo > a0 or hi < a1:
                t = p[0] if lo > a0 else p[-1]
                s.dot(*(t if way == "x" else t[::-1]), 0.55, TIN, MASK)


def edges(s):
    """Gold contacts of the two edge connectors, tinned pads, slots and holes."""
    x0, step, n = lay.EDGE
    s.rect(258, 1658, 947, 1722, fill=(64, 88, 70))
    for i in range(n):
        s.rect(x0 + i * step - 7.5, 1663, x0 + i * step + 7.5, 1716, fill=GOLD)
        s.rect(x0 + i * step - 2, 1650, x0 + i * step + 2, 1664, fill=LINE)
        s.dot(x0 + i * step, 1654, 0.7, TIN, MASK)
    y0, step, n = lay.SIDE
    s.rect(1862, 450, 1930, 1034, fill=(92, 92, 74))
    for i in range(n):
        s.rect(1872, y0 + i * step - 4.6, 1915, y0 + i * step + 4.6, fill=(190, 178, 134))
        s.dot(1856, y0 + i * step, 0.6, TIN, MASK)
    for px, py, screw in lay.PADS:
        s.fill(px, py, 8.6, 9.6, BARE)
        if screw:
            s.dot(px, py, 3.0, (188, 190, 188))
        s.dot(px, py, 1.75, HOLE)
    for px, py, flat in lay.SLOTS:
        s.fill(px, py, *((6.6, 1.9) if flat else (1.9, 6.6)), BARE)
        s.fill(px, py, *((5.6, 1.1) if flat else (1.1, 5.6)), HOLE)
    for px, py, r in lay.SMALL:
        s.dot(px, py, r * lay.SX, HOLE, BARE if r == 9 and px > 1700 else MASK)


def component_side():
    rnd = random.Random(1000)
    s = Sheet(lay.BX, lay.BY, K, MASK)
    for r in lay.POURS:
        s.rect(*r, fill=POUR)
    for *r, _ in lay.TRACES:
        s.rect(*r, fill=MASK)
    traces(s, rnd, lay.TRACES, LINE)
    for px, py, up, kind in ((*p, u, k) for p, u, k in lay.AXIAL):  # dark patches round the leads
        a = 7.6 if kind in "tFC" or (px, py) in lay.LONG else 6.35
        for q in (-1, 1):
            x, y = px + (0 if up else q * a / lay.SX), py + (q * a / lay.SY if up else 0)
            s.fill(x, y, 3.0, 3.0, MASK)
    for _, _, px, py, n, wide, *_ in lay.CHIPS:  # a short trace from every pin
        for x, y, dx, dy in chip_pads(px, py, n, wide):
            q = 1 if dx > 0 else -1
            x, y, ln, jog = x + dx / lay.SX, y - dy / lay.SY, rnd.uniform(4, 16), rnd.choice((-7, 0, 7))
            s.d.line(
                [s.at(*p) for p in ((x, y), (x + q * ln, y), (x + q * (ln + 7), y + jog))],
                fill=LINE,
                width=round(0.3 * K),
            )
    taken = [(px, py, wide / 2 / lay.SX + 8, n * 0.635 / lay.SX * 2 / 2 + 8) for _, _, px, py, n, wide, *_ in lay.CHIPS]
    for _ in range(620):
        x0, y0, x1, y1, _ = rnd.choice(lay.TRACES)
        x, y = rnd.uniform(x0 + 5, x1 - 5), rnd.uniform(y0 + 5, y1 - 5)
        if not any(abs(x - a) < c and abs(y - b) < e for a, b, c, e in taken):
            s.dot(x, y, 0.62, TIN, MASK)
    for _ in range(90):  # vias in the ground area
        x0, y0, x1, y1 = rnd.choice(lay.POURS[6:11])
        s.dot(rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0.85, TIN)
    for x, y, dx, dy in [*pads(), *leads()]:
        s.dot(x, y, 0.8, TIN, MASK, dx, dy)
    prints(s)
    edges(s)
    s.rect(1235, 1594, 1343, 1643, fill=BARE)
    s.rect(1072, 1595, 1236, 1640, fill=(188, 190, 188))
    s.dot(1110, 1612, 1.75, HOLE)
    s.fill(540, 597, 7.4, 7.4, BARE)
    s.fill(1777 + 86, 325, 11.6, 17.8, BARE)
    s.fill(1856, 325, 1.4, 5.6, HOLE)
    return s.save()


def prints(s):
    """White legend: outlines, names, numbers along the edges."""
    for _, ref, px, py, n, wide, *_ in lay.CHIPS:
        s.frame(px, py, wide - 2.2, n * 1.27 + 1.4)
        if ref[1] not in "89" or ref in ("U8I", "U9I"):
            s.say(px + (wide / 2 + 2.6) / lay.SX, py + (n * 0.635 - 4) / lay.SY, ref, 1.6, WHITE, 90)
    for ref, px, py in lay.EMPTY:
        s.frame(px, py, 13.0, 35.0)
        s.dot(px, py + 93, 1.3, MASK, WHITE)
        s.say(px - 66, py - 74, ref, 1.6, WHITE, 90)
    count = {"R": 1, "C": 1, "FB": 1}
    for (px, py), up, kind in lay.AXIAL:
        w, h = (2.9, 9.0) if up else (9.0, 2.9)
        s.frame(px, py, w, h)
        name = "R" if kind in "bg" else "FB" if kind in "fF" else "C"
        count[name] += 1
        if (count[name] % 3 or not up) and kind != "n":  # names stand at the end of a row or beside the part
            x, y = (px, py - 9.4 / lay.SY) if up else (px + 10.0 / lay.SX, py)
            s.say(x, y, f"{name}{count[name]}", 1.25, WHITE, 90 * up)
    for px, py, dia, _ in lay.BIG:
        s.frame(px, py, dia + 3, dia + 2)
        s.say(px - (dia / 2 + 3) / lay.SX, py - 12, "+", 1.8)
    for px, py, ln, up in lay.PACKS:
        s.frame(px, py, *((3.2, ln + 1.6) if up else (ln + 1.6, 3.2)))
    for px, py, n, up in lay.PINS[:8]:
        s.frame(px, py, 2.9, n * 2.54 + 0.6)
    for px, kind, n in lay.REAR:
        if kind == "d":
            s.frame(px, 105, 49 if n == 23 else 52, 15.5)
    for word, px, py, cap, turn in lay.SILK:
        s.say(px, py, word, cap, WHITE, turn)
    for word, px, py in lay.ETCHED:
        s.say(px, py, word, 3.4, LINE)
    s.fill(1590, 1677, 39, 6.6, (222, 212, 200))  # paper label; the number on it is left out


def solder_side():
    """Seen from below; drawn in the frame of the component side, so the model mirrors it."""
    rnd = random.Random(1001)
    s = Sheet(lay.BX, lay.BY, SK, (15, 78, 60))
    for r in (
        (10, 68, 80, 1640),
        (80, 840, 700, 900),
        (440, 440, 960, 860),
        (570, 200, 1045, 440),
        (80, 1285, 660, 1310),
        (170, 1440, 690, 1460),
        (640, 1110, 1110, 1130),
        (1160, 1595, 1905, 1718),
        (1840, 280, 1905, 400),
        (230, 600, 290, 830),
    ):
        s.rect(*r, fill=(24, 122, 90))
    fields = [
        (90, 900, 640, 1270, "x"),
        (190, 1310, 620, 1580, "y"),
        (640, 900, 1150, 1110, "x"),
        (1150, 460, 1850, 700, "x"),
        (1190, 700, 1850, 1030, "y"),
        (680, 1300, 1130, 1600, "x"),
        (1240, 1040, 1700, 1420, "x"),
        (1080, 160, 1840, 300, "y"),
        (90, 170, 560, 440, "y"),
        (1600, 1300, 1840, 1590, "x"),
    ]
    traces(s, rnd, fields, (27, 108, 82), 9, 0.45)
    for x, y, dx, dy in [*pads(), *leads()]:
        s.dot(x, y, 0.95, (120, 130, 124), None, dx, dy)
        s.dot(x, y, 0.5, (224, 228, 224), None, dx - 0.15, dy + 0.2)
    edges(s)
    for i in range(12):
        x, y = s.at(14, 880 + i * 60)
        s.d.line((x, y, x + 5 * SK, y + 8 * SK), fill=TIN, width=round(1.1 * SK))
    return s.save()


def ram_board():
    """Both faces of the Kickstart RAM board side by side: left what is seen from above, right the side with the chips."""
    rnd, out = random.Random(328), []
    for top in (True, False):
        s = Sheet(lay.DX, lay.DY, DK, BLUE if top else (18, 72, 58))
        pins = [q for px, py, n, *_ in lay.DCHIPS for q in chip_pads(px, py, n, 7.62)]
        line = FAINT if top else (30, 112, 82)
        for i in range(46):  # address and data lines run along the rows of chips
            y = (1290 if i < 12 else 1125 if i < 20 else 1435 if i < 30 else 775 if i < 38 else 604) + (i % 12) * 3.6
            x0, x1 = (
                (200, 590)
                if i < 12
                else (660, 1090)
                if i < 20
                else (180, 1000)
                if i < 30
                else (690, 1270)
                if i < 38
                else (900, 1300)
            )
            s.d.line(
                [s.at(x0 + rnd.uniform(0, 40), y), s.at(x1 - rnd.uniform(0, 60), y)],
                fill=line,
                width=max(1, round(0.3 * DK)),
            )
        for px, py, n, *_ in lay.DCHIPS:
            for x, y, dx, dy in chip_pads(px, py, n, 7.62):
                q = 1 if dx > 0 else -1
                x, y = x + dx / lay.SX, y - dy / lay.SY
                s.d.line(
                    [
                        s.at(*p)
                        for p in (
                            (x, y),
                            (x + q * 12, y),
                            (x + q * 19, y + rnd.choice((-7, 0, 7))),
                            (x + q * rnd.uniform(24, 40), y + rnd.choice((-7, 0, 7))),
                        )
                    ],
                    fill=line,
                    width=max(1, round(0.3 * DK)),
                )
        n = len(lay.DOUT)
        for i in range(n):  # bare rim where the ground copper stops short of the edge
            s.d.line(
                [s.at(*lay.DOUT[i]), s.at(*lay.DOUT[(i + 1) % n])],
                fill=RIM if top else (28, 104, 78),
                width=round(5.2 * DK),
            )
        for _ in range(110):
            px, py, *_ = rnd.choice(lay.DCHIPS)
            s.dot(px + rnd.choice((-1, 1)) * rnd.uniform(28, 46), py + rnd.uniform(-60, 60), 0.75, TIN, BLUE)
        for x, y, dx, dy in pins:
            s.dot(x, y, 1.0, (180, 180, 176), BLUE if top else MASK, dx, dy)
            s.dot(x, y, 0.45, (232, 232, 228), None, dx - 0.15, dy + 0.15)
        for px, py, up in lay.DCAPS:
            for q in (-1, 1):
                s.dot(px, py, 0.9, TIN, None, 0 if up else q * 6.35, q * 6.35 if up else 0)
        if top:
            for px, py, n, name, _ in lay.DCHIPS:
                s.frame(px, py, 4.4, n * 1.27 + 1.0, 0.3)
                x, y = s.at(px, py)
                y += (n * 0.635 + 0.5) * DK
                s.d.pieslice(
                    (x - 1.1 * DK, y - 1.1 * DK, x + 1.1 * DK, y + 1.1 * DK),
                    180,
                    360,
                    fill=BLUE,
                    outline=WHITE,
                    width=round(0.3 * DK),
                )
                if name and name != "HDR":
                    s.say(px + 37, py + 30, name, 1.7, WHITE, 90)
            for px, py, up in lay.DCAPS:
                s.frame(px, py, *((2.4, 7.0) if up else (7.0, 2.4)), 0.3)
            for px, py in lay.DCANS:
                s.frame(px, py, 11, 10, 0.3)
            for px, py, w, h in (
                (675, 823, 16, 3.6),
                (1062, 1504, 7, 4.6),
                (690, 1425, 3.2, 28),
                (647, 1299, 11, 3.4),
                (757, 688, 5.6, 3.4),
                (713, 763, 5.6, 4.4),
                (1222, 836, 6, 3.4),
            ):
                s.frame(px, py, w, h, 0.3)
            for word, px, py, cap, turn in lay.DSILK:
                s.say(px, py, word, cap, WHITE, turn)
            s.fill(1099, 1167, 7.2, 42, (222, 214, 196))  # paper label, its number left out
        else:
            s.say(1050, 1250, "328106-01  REV A", 2.6, WHITE, 90)
            for px, py, n, name, _ in lay.DCHIPS:
                s.frame(px, py, 6.0, n * 1.27 + 1.0, 0.25)
        for px, py, kind in lay.DHOLES:
            s.dot(px, py, (0, 2.0, 3.2)[kind] or 0.1, HOLE, TIN if kind else None)
        out.append(s.save())
    w, h = out[0].size
    im = art.Image.new("RGB", (2 * w, h))
    im.paste(out[0], (0, 0))
    im.paste(out[1], (w, 0))
    return im


def chip(w, h, lines, bg, ink, cap, ceramic=False):
    """Chip face, h along the pins; the notch at the upper end, the text reads downwards."""
    k = 14
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    cy, r = im.height / 2, min(1.5, w * 0.16) * k
    if ceramic:  # gold stripe from the lid to pin 1
        d.rectangle((0, cy - 1.6 * k, im.width * 0.4, cy - 0.7 * k), fill=(206, 170, 96))
    d.ellipse((-r, cy - r, r, cy + r), fill=(206, 170, 96) if ceramic else (22, 22, 23))
    if not ceramic:
        for i, line in enumerate(lines):
            mark(im, line, im.width * 0.52, im.height * (i + 1) / (len(lines) + 1), cap * k, ink)
        if h > 60:
            for x in (0.13, 0.87):
                c, q = x * im.width, 2.8 * k
                d.ellipse((c - q, cy - q, c + q, cy + q), outline=(58, 57, 60), width=3)
    return im.rotate(-90, expand=True).resize((round(w * 7), round(h * 7)), art.Image.LANCZOS)


def mark(im, line, x, y, px, ink):
    """One line of print; "MOS" becomes the block mark: bars, disc, bars."""
    if line != "MOS":
        text(im, (x, y), line, px, ink)
        return
    d = art.ImageDraw.Draw(im)
    for q in (-1, 1):
        for j in range(3):
            a, b = x + q * px * 1.5, y + (j - 1.5) * px * 0.38
            d.rectangle((a - px * 0.62, b, a + px * 0.62, b + px * 0.25), fill=ink)
    d.ellipse((x - px * 0.6, y - px * 0.6, x + px * 0.6, y + px * 0.6), fill=ink)


def inside():
    at = art.Atlas(2048, 1536, bg=(40, 40, 42, 255), pad=5)
    uv, rects, faces = {}, {}, {}
    for n, c in (bits.PATCHES | COLOURS).items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        faces[name] = im

    ink, done = (176, 176, 172), set()
    small = [
        (20, lay.N, ("74LS244",)),
        (18, lay.N, ("NEC JAPAN", "D41464C-15")),
        (16, lay.N, ("74F257",)),
        (14, lay.N, ("74LS393",)),
        (20, lay.N, ("PAL16L8",)),
    ]
    for pins, wide, lines, kind in sorted(
        [(c[4], c[5], c[8], c[9]) for c in lay.CHIPS] + [(*s, "") for s in small], key=lambda c: -c[0]
    ):
        if (pins, lines) in done:
            continue
        done.add((pins, lines))
        bg = COLOURS["ceramic"] if kind else bits.PATCHES["chip"]
        put(
            f"chip{pins}" + "|".join(lines),
            chip(wide - 2.0, pins * 1.27 + 0.3, lines, bg, ink, 1.9 if wide > 9 else 1.4, bool(kind)),
        )
        if kind:
            im = art.Image.new("RGB", (200, 200), COLOURS["goldlid"])
            for i, line in enumerate(lines):
                mark(im, line, 100, 70 + i * 60, 24, (84, 80, 78))
            put("lid" + lines[1], im.rotate(-90))
    dark = (72, 72, 74)
    put(
        "osc",
        plain(
            19,
            11.6,
            (192, 188, 180),
            (
                ("CXO-043A", 9.5, 2.0, 1.3, dark),
                ("28.6363MHz", 9.5, 4.6, 1.4, dark),
                ("KSS JAPAN", 9.5, 9.4, 1.3, dark),
            ),
        ).rotate(180),
    )
    br, bk, rd, og, ye, vi = (92, 54, 30), (28, 26, 26), (160, 40, 32), (212, 112, 36), (214, 180, 50), (104, 60, 124)
    silver, gold = (206, 206, 202), (190, 152, 70)
    for name, cols, bg in (("resb0", (br, bk, rd, gold), (190, 132, 88)), ("resb1", (ye, vi, og, gold), (190, 132, 88)), ("resb2", (rd, rd, br, gold), (194, 128, 84)), ("resb3", (og, og, bk, gold), (188, 136, 92)), ("resr", (silver, bk, rd, br), (216, 116, 116)),
                           ("resg0", (br, silver, bk, br), (112, 124, 116)), ("resg1", (og, ye, silver, br), (112, 124, 116)), ("resy", (silver, br, rd, bk), (212, 192, 132)), ("resc", (bk, ye, bk, rd), (112, 178, 210)),
                           ("diode", (rd, rd, bk, (190, 60, 50)), (176, 56, 48)), ("coil", (br, bk, silver, br), (150, 158, 40))):  # fmt: skip
        put(name, bands(cols, bg))
    im = art.Image.new("RGB", (90, 120), COLOURS["sleeve"])
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 9, 120), fill=COLOURS["stripe"])
    for i in range(3):
        text(im, (56, 22 + i * 38), "16V 100", 12, COLOURS["stripe"])
    put("sleeve", im.rotate(90, expand=True))
    cream, black = (232, 228, 212), (52, 50, 48)
    im = plain(
        75,
        62,
        cream,
        (
            ("130569SXD", 37.5, 8, 5.0, black),
            ("THE VIKING GROUP, INC.", 37.5, 17, 3.2, black),
            ("SHINDENGEN ELECTRIC MFG. CO., LTD.", 37.5, 55, 2.9, black),
        ),
    )
    d = art.ImageDraw.Draw(im)
    for i in range(14):  # the table of year and months
        d.rectangle((60 + i * 45, 300, 105 + i * 45, 410), outline=black, width=2)
        text(im, (82 + i * 45, 328), ["85", *map(str, range(4, 13)), "86", "1", "2", "3"][i], 24, black)
    d.line((60, 356, 690, 356), fill=black, width=2)
    put("psu", im)
    put(
        "drive",
        plain(
            46,
            15,
            (226, 222, 206),
            (
                ("MODEL   JU-363-03", 23, 3.4, 2.4, black),
                ("POWER  DC 12V 0.12A/5V 0.22A", 23, 8.4, 1.6, black),
                ("MATSUSHITA  MADE IN JAPAN", 23, 12, 1.5, black),
            ),
        ),
    )
    put("fan", plain(34, 34, (216, 214, 206), (("ETRI", 17, 12, 5.0, black),)))
    im = art.Image.new("RGB", (400, 200), BARE)  # perforated tin over the clock circuit
    d = art.ImageDraw.Draw(im)
    for i in range(20):
        for j in range(10):
            d.ellipse((i * 20 + 6, j * 20 + 6, i * 20 + 14, j * 20 + 14), fill=(38, 40, 42))
    put("mesh", im)
    for name, im in sorted(faces.items(), key=lambda q: -q[1].height):  # tall ones first: the atlas fills in rows
        rects[name] = (at.add(im), im.width / im.height)
    return at.im.convert("RGB"), {"in_uv": uv, "in": rects}


def artwork(a):
    component_side().save(f"{a}/a1000_board.png")
    solder_side().save(f"{a}/a1000_solder.png")
    ram_board().save(f"{a}/a1000_ramboard.png")
    im, out = inside()
    im.save(f"{a}/a1000_inside.png")
    return out
