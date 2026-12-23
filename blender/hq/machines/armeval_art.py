"""Printed matter of the ARM Evaluation System's box: its two labels, both boards, chip tops (Pillow only, no photo is used)."""

import os
import random

import art
import bits
from machines import armeval_layout as lay
from machines.arc310_art import acorn_logo
from machines.bbc_inart import bands, offset_bus
from machines.bbc_psuart import put_text

CREAM, NAVY, FILM = (214, 214, 200), (33, 37, 50), (29, 30, 34)
MASK, LINE, SILK, PAD = (13, 58, 38), (44, 122, 88), (222, 226, 216), (176, 178, 168)
BACK, BLINE, TIN = (18, 84, 56), (58, 146, 104), (206, 208, 202)
EXTRA = {
    "nylon": (226, 222, 204), "cerdip": (62, 52, 50), "green": (24, 92, 72), "frame": (176, 174, 170), "goldlid": (206, 168, 88), "purple": (74, 46, 88),
    "orange": (214, 92, 46), "disc": (184, 108, 46), "disctan": (190, 112, 48), "tant": (222, 156, 36), "din": (222, 218, 202), "dinhole": (96, 62, 34), "grey": (150, 154, 156), "clip": (128, 138, 150),
    "wred": (178, 28, 32), "wblack": (24, 24, 26), "wblue": (44, 112, 176), "wbrown": (104, 62, 40), "wgreen": (122, 158, 52), "sleeve": (26, 26, 27),
    "cordw": (224, 222, 212), "plate": (164, 168, 170), "pcbg": (20, 104, 62), "copper": (184, 100, 40), "tie": (200, 196, 176), "yellowtape": (196, 160, 60),
    "tray": (19, 19, 21), "alu": (158, 160, 160), "canblue": (32, 48, 92), "sticker": (222, 214, 186), "plug": (152, 156, 158), "kraft": (120, 80, 40),
}  # fmt: skip
SUP = "/System/Library/Fonts/Supplemental/"


def face(kind, px):
    path, index, spec = {
        "bodoni": (SUP + "Bodoni 72.ttc", 2, "Libre Bodoni:bold"),
        "hand": (SUP + "Bradley Hand Bold.ttf", 0, "Comic Neue"),
        "slab": (SUP + "Rockwell.ttc", 2, "Rokkitt:bold"),
    }[kind]
    return art.ImageFont.truetype(path, round(px), index=index) if os.path.exists(path) else art.font(spec, px)


def fitted(d, x, y, s, kind, width, u, ink):
    """Text of a given width in mm, left end at x, baseline at y."""
    f = face(kind, 200)
    f = face(kind, 200 * width * u / f.getlength(s))
    d.text((x * u, y * u), s, font=f, fill=ink, anchor="ls")


def lid_label(k=11):
    """162 x 27.5 mm; places from the straight photo of the label."""
    u = 2 * k
    im = art.Image.new("RGB", (round(162 * u), round(27.5 * u)), NAVY)
    d = art.ImageDraw.Draw(im)
    acorn_logo(d, u, 8.0, 6.8, 42.0, CREAM, CREAM, NAVY)
    fitted(d, 72.5, 19.4, "The ARM Evaluation System", "bodoni", 85.0, u, CREAM)
    return im.resize((round(162 * k), round(27.5 * k)), art.Image.LANCZOS)


def rear_label(k=9):
    """168 x 39.6 mm, seen from behind; its left end is the box's right side."""
    u = 2 * k
    im = art.Image.new("RGB", (168 * u, round(39.6 * u)), FILM)

    def t(x, y, s, mm, name="helv", anchor="mm", wide=1.0):
        put_text(im, x * u, y * u, s, mm * u, CREAM, 0, anchor, name, wide)

    t(60.6, 2.3, "Power", 2.9)
    t(28.3, 8.8, "240V~", 3.0)
    t(43.2, 8.8, "On", 3.0)
    t(78.2, 8.6, "I", 3.0)
    t(77.8, 32.3, "O", 3.0)
    t(14.7, 32.3, "50-60Hz", 3.0)
    t(14.4, 36.9, "20W", 3.0)
    t(42.6, 32.3, "Off", 3.0)
    t(32.0, 32.3, "Fuse", 3.0)
    t(32.3, 37.0, "T1A6", 3.0)
    t(134.0, 10.4, "Made  in Great Britain by", 2.5, "helvb", wide=1.12)
    t(134.0, 17.3, "Acorn Computers Ltd", 2.5, "helvb", wide=1.12)
    t(123.8, 33.0, "The ARM Evaluation System", 2.6, "helvb", wide=1.16)
    return im.resize((168 * k, round(39.6 * k)), art.Image.LANCZOS)


def psu_label(k=8):
    """Label under the power supply, 61 x 38 mm; the serial and date fields stay empty."""
    u = 3 * k
    im = art.Image.new("RGB", (61 * u, 38 * u), (232, 230, 226))
    d = art.ImageDraw.Draw(im)
    red, ink = (196, 40, 44), (52, 50, 54)
    fitted(d, 2.5, 8.2, "ACORN", "slab", 29, u, red)
    put_text(im, 34 * u, 4.0 * u, "COMPUTERS", 2.3 * u, ink, anchor="lm", name="helvb")
    put_text(im, 34 * u, 7.6 * u, "LTD", 2.3 * u, ink, anchor="lm", name="helvb")
    d.line([(0, 9.8 * u), (61 * u, 9.8 * u)], fill=red, width=round(0.4 * u))
    put_text(im, 11 * u, 13.0 * u, "P/N:0831,113", 3.0 * u, ink, anchor="lm", name="helv")
    for x, y, s in ((3, 17.6, "AC INPUT"), (23, 17.6, "DC OUTPUT"), (3, 21.6, "210-264V"), (3, 24.6, "47-440Hz"), (3, 28.0, "AC/L  BROWN"), (3, 31.0, "AC/N  BLUE"), (3, 34.0, "GND  Y/G"),
                    (23, 24.6, "RED    + 5V"), (23, 29.0, "BLACK  DC  COM"), (42, 35.4, "MADE IN TAIWAN")):  # fmt: skip
        put_text(im, x * u, y * u, s, 1.5 * u, ink, anchor="lm", name="helvb")
    for x in (21, 41):
        d.line([(x * u, 16.5 * u), (x * u, 34 * u)], fill=ink, width=round(0.3 * u))
    d.line([(41 * u, 25.5 * u), (61 * u, 25.5 * u)], fill=ink, width=round(0.3 * u))
    return im.resize((61 * k, 38 * k), art.Image.LANCZOS)


def ribbon(k=8):
    """Forty grey conductors side by side, the first one red."""
    im = art.Image.new("RGB", (40 * k, 24), (150, 148, 150))
    d = art.ImageDraw.Draw(im)
    for i in range(40):
        c = (178, 34, 58) if i == 0 else (168, 166, 168)
        d.rectangle((i * k + 1, 0, i * k + k - 2, 24), fill=c)
        d.rectangle((i * k + 3, 0, i * k + 4, 24), fill=tuple(min(255, q + 18) for q in c))
        d.line([(i * k, 0), (i * k, 24)], fill=(92, 88, 94), width=1)
    return im


# --- boards -------------------------------------------------------------------


class Sheet:
    """A board seen from above, or through itself from below when `back`: mm in, pixels out."""

    def __init__(self, x0, y0, w, h, ppm, bg):
        self.x0, self.y1, self.k = x0, y0 + h, ppm
        self.im = art.Image.new("RGB", (round(w * ppm), round(h * ppm)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, x, y):
        return (x - self.x0) * self.k, (self.y1 - y) * self.k

    def dot(self, x, y, r, col, hole=None):
        a, b = self.p(x, y)
        for q, c in ((r, col), (r * 0.45, hole)):
            if c:
                q *= self.k
                self.d.ellipse((a - q, b - q, a + q, b + q), fill=c)

    def run(self, pts, col, n=1, pitch=0.9, w=0.3):
        offset_bus(self.d, [self.p(*q) for q in pts], n, pitch * self.k, max(2, round(w * self.k)), col)

    def rect(self, x0, y0, x1, y1, w=0.25):
        (a, b), (c, e) = self.p(x0, y1), self.p(x1, y0)
        self.d.rectangle((a, b, c, e), outline=SILK, width=max(2, round(w * self.k)))

    def word(self, x, y, s, mm, turn=0, name="helv", wide=1.0):
        put_text(self.im, *self.p(x, y), s, mm * self.k, SILK, turn, name=name, wide=wide)


def memory_field(s, xs, ys, col, w=0.26):
    """Address lines that step from chip to chip through the memory rows, and the slanted fans between two rows."""
    for x in xs:
        for a, b in zip(ys, ys[1:], strict=False):
            gap = b - a
            for i in range(8):
                t = x + (i - 3.5) * 2.54
                s.run([(t, a + 3.81), (t, a + 5.0), (t + 1.27, a + 6.2), (t + 1.27, b - 3.9 - min(1.2, gap - 9)), (t, b - 3.81)], col, w=w)
    for x0, x1 in zip(xs, xs[1:], strict=False):
        m = (x0 + x1) / 2
        s.run([(m, ys[0] - 6), (m, ys[-1] + 6)], col, 3, 0.8, w)


def finish(s, chips, extra, rnd, back, area, keep):
    """Pads, vias and short links; `keep` are boxes without vias."""
    line = BLINE if back else LINE
    x0, y0, x1, y1 = area
    for _ in range(420):
        x, y = rnd.uniform(x0 + 3, x1 - 3), rnd.uniform(y0 + 3, y1 - 3)
        if any(abs(x - c[0]) < c[2] * 0.64 + 1.5 and abs(y - c[1]) < c[3] + 2 for c in chips) or any(a < x < c and b < y < e for a, b, c, e in keep):
            continue
        ln, q = rnd.uniform(4, 22), rnd.choice((-2.5, 2.5))
        way = [(x, y), (x, y + ln), (x + q, y + ln + abs(q))] if not back else [(x, y), (x + ln, y), (x + ln + abs(q), y + q)]
        if x0 + 2 < way[-1][0] < x1 - 2 and way[-1][1] < y1 - 2:
            s.run(way, line)
        s.dot(x, y, 0.65, TIN if back else PAD, None if back else (70, 84, 72))
    for x, y, n, half, _ in chips:
        for px, py in lay.pads(x, y, n, half):
            s.dot(px, py, 0.95 if back else 0.8, TIN if back else PAD)
    for x, y in extra:
        s.dot(x, y, 0.8, TIN if back else PAD)


def holes():
    out = list(lay.socket_pads())
    u, v, n = lay.SKT2
    x = lay.X(v)
    out += [(x + q, lay.Y(u) + (i - (n - 1) / 2) * 2.54) for i in range(n) for q in (-1.27, 1.27)]
    out += [(lay.X(lay.PLUG[1]) + (i - 9.5) * 2.54, lay.Y(lay.PLUG[0]) + q) for i in range(20) for q in (-1.27, 1.27)]
    for u, v, _ in lay.DISCS:
        out += [(lay.X(v) + q, lay.Y(u)) for q in (-2.5, 2.5)]
    return out


def main_board(path):
    chips = lay.main_chips()
    area = (lay.X0, lay.Y0, lay.X0 + lay.W, lay.Y0 + lay.H)
    ax, ay = lay.X(lay.ARM[1]), lay.Y(lay.ARM[0])
    sx = lay.X(lay.SKT2[1])
    for back in (False, True):
        rnd = random.Random(1986 + back)
        s = Sheet(lay.X0, lay.Y0, lay.W, lay.H, 11 if not back else 7, BACK if back else MASK)
        line = BLINE if back else LINE
        xs, ys = [lay.X(v) for v in lay.RAM_V], [lay.Y(u) for u in lay.RAM_U]
        memory_field(s, xs, ys, line)
        # bundles between the processor, the latches and the memory connector
        for pts, n in (([(ax + 24, ay - 40), (ax + 24, ay + 34)], 9), ([(ax - 16, ay - 24), (ax - 16, ay - 56), (ax - 30, ay - 70)], 8), ([(ax + 8, ay - 22), (ax + 8, ay - 62)], 10),
                       ([(ax + 22, ay + 18), (ax + 30, ay + 26), (sx - 6, ay + 26)], 8), ([(ax - 22, ay + 24), (ax - 22, ay + 60)], 9), ([(ax + 4, ay + 22), (ax + 4, ay + 40), (ax + 12, ay + 48)], 9),
                       ([(ax + 21, ay - 8), (sx - 5, ay - 8)], 10), ([(sx - 6, ay + 48), (sx - 6, ay + 86)], 5), ([(-92, 200), (-92, 300)], 4), ([(-60, 142), (-30, 142), (-14, 158)], 8),
                       ([(ax - 24, ay + 6), (-88, ay + 6), (-94, ay)], 6), ([(-20, 128), (-20, 146), (-10, 156)], 7), ([(-92, 170), (-92, 196)], 5)):  # fmt: skip
            s.run(pts, line, n)
        keep = [(xs[0] - 12, ys[0] - 6, xs[-1] + 12, ys[11] + 6), (ax - 20, ay - 20, ax + 20, ay + 20), (ax + 18, ay - 16, sx - 4, ay + 34)]
        finish(s, chips, holes(), rnd, back, area, keep)
        for u, v in lay.SCREWS:
            s.dot(lay.X(v), lay.Y(u), 4.0, PAD)
        if back:
            s.im.save(path + "_back.png")
            continue
        for x, y, n, half, ref in chips:
            h = n * 0.635 + 0.6
            s.rect(x - h, y - half - 0.9, x + h, y + half + 0.9, 0.2)
            s.word(x - h + 3.4, y - half - 2.2 if half < 5 else y - half - 2.6, ref, 1.35)
        # name of the board: reads from the rear to the front, foot to the left
        t = lambda x, y, w, mm, wide: s.word(x, y, w, mm, -90, "helv", wide)  # noqa: E731
        t(-15.2, 255.0, "ACORN", 2.7, 1.25)
        t(-20.4, 252.0, "COMPUTERS", 2.7, 1.25)
        t(-15.4, 203.0, "ARM  EVALUATION", 2.8, 1.3)
        t(-20.4, 199.0, "SYSTEM", 2.8, 1.3)
        t(-25.0, 198.0, "0148,000  ISS 1  SS", 2.6, 1.3)
        mark = art.Image.new("L", (260, 300), 0)
        q = art.ImageDraw.Draw(mark)
        q.pieslice((20, 10, 240, 290), 180, 360, fill=255)
        q.pieslice((14, 60, 246, 270), 0, 180, fill=255)
        q.rectangle((0, 150, 260, 166), fill=0)
        q.line([(130, 262), (150, 296)], fill=255, width=20)
        mark = mark.resize((round(8 * 11), round(9 * 11)), art.Image.LANCZOS).rotate(-90, expand=True)
        a, b = s.p(-16.6, 233.0)
        s.im.paste(SILK, (round(a - mark.width / 2), round(b - mark.height / 2)), mark)
        s.rect(sx - 5.6, lay.Y(lay.SKT2[0]) - 47.6, sx + 5.6, lay.Y(lay.SKT2[0]) + 47.6)
        s.rect(ax - 21, ay - 21, ax + 21, ay + 21)
        s.word(ax + 14, ay + 22.5, "IC13", 1.4)
        s.word(sx - 7, lay.Y(lay.SKT2[0]), "SKT2", 1.4, -90)
        for x, y, w in ((ax - 24, lay.Y(1018), "X1"), (-66, lay.Y(1140), "LK4"), (-52, lay.Y(1140), "LK5"), (-94, 131, "PL1"), (-83, 153, "C3"), (-90, 214, "R4")):
            s.word(x, y, w, 1.4)
        s.word(68, 113, "0248,000", 2.8, 180, wide=1.3)
        s.word(38, 113, "ISS 1  S2", 2.6, 180, wide=1.2)
        s.im.save(path + "_top.png")


def card(path):
    x0, y0, x1, y1 = lay.CARD
    chips = lay.card_chips()
    s = Sheet(x0, y0, x1 - x0, y1 - y0, 9, MASK)
    memory_field(s, lay.CARD_X, lay.CARD_Y, LINE)
    for y in (170, 196, 222):
        s.run([(-3, y), (-9, y + 6), (-9, y + 24)], LINE, 7, 0.8)
    pins = [(lay.X(lay.SKT2[1]) + q, lay.Y(lay.SKT2[0]) + (i - 15.5) * 2.54) for i in range(32) for q in (-1.27, 1.27)]
    finish(s, chips, pins, random.Random(150), False, lay.CARD, [(-97, 110, -5, 280)])
    for x, y, _, _, ref in chips:
        s.rect(x - 10.6, y - 4.4, x + 10.6, y + 4.4, 0.18)
    sx = lay.X(lay.SKT2[1])
    s.rect(sx - 4, lay.Y(lay.SKT2[0]) - 48, sx + 4, lay.Y(lay.SKT2[0]) + 48)
    s.word(-50, 277.4, "2 MBYTE EXTENSION CARD", 2.7, wide=1.25)
    s.word(-34, 112.6, "0148,001  ISS 1  SS", 2.6, wide=1.25)
    s.word(-84, 112.6, "ACORN", 2.2, wide=1.2)
    s.word(1.5, 272, "PL2", 1.5, 90)
    for u, v in lay.SPACERS:
        s.dot(lay.X(v), lay.Y(u), 4.2, PAD)
    s.im.save(path)


def warning(k=8):
    """Stamp on the steel sheet of the power supply; it reads from the front of the box."""
    im = art.Image.new("RGB", (200 * k, 82 * k), EXTRA["plate"])
    px, rnd = im.load(), random.Random(3)
    for _ in range(26000):  # dull rolled steel
        x, y = rnd.randrange(im.width - 9), rnd.randrange(im.height)
        c = tuple(q + rnd.randrange(-6, 7) for q in EXTRA["plate"])
        for i in range(9):
            px[x + i, y] = c
    d = art.ImageDraw.Draw(im)
    ink = (92, 94, 108)
    cx, cy = 101 * k, 42 * k
    d.rectangle((cx - 46 * k, cy - 10 * k, cx + 46 * k, cy + 10 * k), outline=ink, width=4)
    put_text(im, cx, cy - 4 * k, '"WARNING"', 4.6 * k, ink, wide=1.25)
    put_text(im, cx, cy + 5.4 * k, "HIGH VOLTAGES PRESENT UNDER THE LABEL", 2.4 * k, ink, wide=1.02)
    return im


def solder_side(k=6):
    """Copper side of the power supply's board, drawn after the later Acorn supply of the same shape."""
    w, h = 200, 82
    im = art.Image.new("RGB", (w * k, h * k), EXTRA["pcbg"])
    d = art.ImageDraw.Draw(im)
    rnd, lit = random.Random(831), (56, 176, 112)
    for i in range(7):
        y = 12 + i * 7
        d.line([(q * k, r * k) for q, r in ((8, y), (28 + i * 4, y), (44 + i * 4, y + 9 - i), (92, y + 9 - i))], fill=lit, width=round(rnd.uniform(1.2, 3.4) * k), joint="curve")
    for p in (((96, 14), (128, 12), (128, 32), (112, 36), (112, 52), (98, 52)), ((92, 58), (124, 56), (132, 70), (90, 72)), ((140, 12), (188, 12), (188, 26), (150, 30))):
        d.polygon([(x * k, y * k) for x, y in p], fill=lit)
    for _ in range(150):
        x, y, r = rnd.uniform(5, 195), rnd.uniform(5, 77), rnd.uniform(0.7, 1.7)
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=TIN)
    put_text(im, 166 * k, 48 * k, "CAUTION", 5 * k, lit, wide=1.2)
    return im


def chip_top(pins, wide, kind, text):
    """Top of a chip as `bits.Kit.dip` wants it: pin 1 up, so words that read across the box run downwards."""
    k = 18 if kind != "ram" else 12
    ln, w = pins / 2 * 2.54 + 0.3, wide - 2.0
    bg = {"wide": bits.PATCHES["chip"], "label": (40, 38, 40), "rom": EXTRA["cerdip"]}.get(kind, (38, 38, 41))
    im = art.Image.new("RGB", (round(ln * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    r = 0.9 * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=tuple(c // 2 for c in bg))
    if isinstance(text, str):
        a, b = (0.13, 0.9) if pins == 28 else (0.1, 0.94)
        d.rectangle((im.width * a, im.height * 0.14, im.width * b, im.height * 0.86), fill=(226, 221, 204))
        f = face("hand", w * k * (0.3 if pins == 28 else 0.62))
        d.text((im.width * (a + b) / 2, im.height * 0.5), text, font=f, fill=(66, 64, 70), anchor="mm")
    else:
        grey, n = (158, 160, 160), len(text)
        for i, s in enumerate(text):
            px = min(im.height * 0.84 / n / 1.25, im.width * 0.72 / max(1, len(s)) / 0.68)
            put_text(im, im.width * 0.55, im.height * (i + 1) / (n + 1), s, px, grey, name="helv")
    return im.rotate(-90, expand=True)


def arm_lid(k=16):
    """Gold lid of the processor, 19 mm square: the maker's sign, date code and part number."""
    im = art.Image.new("RGB", (21 * k, 21 * k), EXTRA["goldlid"])
    d = art.ImageDraw.Draw(im)
    ink = (58, 44, 22)
    d.rectangle((3, 3, 21 * k - 4, 21 * k - 4), outline=(160, 122, 56), width=3)
    for i in range(3):  # the V with its three bars, then L and I
        d.rectangle((2.2 * k, (3.4 + i * 0.8) * k, (5.4 + i * 0.4) * k, (3.8 + i * 0.8) * k), fill=ink)
    d.polygon([(x * k, y * k) for x, y in ((2.2, 5.8), (6.4, 5.8), (6.4, 9.2))], fill=ink)
    d.rectangle((6.9 * k, 3.4 * k, 7.9 * k, 9.2 * k), fill=ink)
    d.rectangle((8.2 * k, 5.8 * k, 10.2 * k, 9.2 * k), fill=ink)
    d.rectangle((10.6 * k, 3.4 * k, 11.6 * k, 9.2 * k), fill=ink)
    for x, y, s in ((13.0, 5.0, "8625V"), (13.0, 8.4, "VC012"), (6.4, 12.6, "VC2588-0001"), (6.4, 16.4, "AUTUMN")):
        put_text(im, x * k, y * k, s, 1.55 * k, ink, anchor="lm", name="helvb", wide=1.1)
    return im


def artwork(a):
    """Outside: `arm_print.png`."""
    at = art.Atlas(2048, 1024, bg=(*NAVY, 255), pad=6)
    out = {n: at.add(im) for n, im in (("rear", rear_label()), ("lid", lid_label()), ("psu", psu_label()), ("ribbon", ribbon()))}
    at.im.convert("RGB").save(f"{a}/arm_print.png")
    return {"arm": out}


def inside(a):
    main_board(f"{a}/arm_board")
    card(f"{a}/arm_card.png")
    at = art.Atlas(3072, 2048, bg=(38, 38, 41, 255), pad=5)
    pics = [("warning", warning()), ("copper", solder_side()), ("armlid", arm_lid())]
    for ref, _, _, _, pins, kind, text in lay.CHIPS:
        pics.append((ref, chip_top(pins, 15.24 if kind == "wide" else 7.62, "rom" if ref == "IC19" else kind, text)))
    pics.append(("ram", chip_top(16, 7.62, "ram", ("W-GER.  8617TBK", "TMM41256P-15"))))
    tan = (198, 172, 128)
    red, yel, brn, blk, blu, gold = (170, 36, 30), (222, 186, 50), (92, 54, 30), (24, 22, 22), (44, 84, 160), (186, 150, 70)
    pics += [("res0", bands((red, red, yel, gold), tan)), ("res1", bands((brn, blk, red, gold), tan)), ("res2", bands((red, blu, brn, gold), tan))]
    pics.append(("can", bands(((60, 40, 30),), EXTRA["orange"])))
    rects, uv = {}, {}
    for name, im in sorted(pics, key=lambda p: -p[1].height):
        rects[name] = (at.add(im), im.width / im.height)
    for n, c in {**bits.PATCHES, **EXTRA}.items():
        q = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    at.im.convert("RGB").save(f"{a}/arm_inside.png")
    return {"arm_uv": uv, "arm_in": rects}
