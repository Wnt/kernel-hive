"""Artwork of the insides of the CM-2: a processor board after a photo from straight above, the backplane, rails, cables, breakers.
The chips carry no lettering here; the marks on the card rail are as read in a photo."""

import random

from art import Image, ImageDraw
from machines import cm2_art as prints

FLAT = {
    "alu": ("#a9a9a6", 0.38, 0.75), "black": ("#161517", 0.55, 0.0), "dark": ("#0c0c0d", 0.9, 0.0), "pcbedge": ("#8a7a3c", 0.55, 0.0),
    "pcbback": ("#3c3a1c", 0.55, 0.0), "chip": ("#262628", 0.5, 0.0), "gold": ("#c79a35", 0.28, 0.8), "purple": ("#5a4658", 0.5, 0.0),
    "vlsi": ("#39393c", 0.5, 0.0), "resistor": ("#b98a2a", 0.5, 0.0), "simm": ("#2c4030", 0.55, 0.0), "pin": ("#b7b6b0", 0.35, 0.8),
    "socket": ("#1b1b1d", 0.5, 0.0), "lens": ("#8c1a18", 0.25, 0.0), "grey": ("#85878a", 0.55, 0.0), "tan": ("#b39a63", 0.6, 0.0),
    "zinc": ("#b3a873", 0.35, 0.7), "yellow": ("#cfae2f", 0.55, 0.0), "white": ("#d4d2c8", 0.55, 0.0), "foam": ("#3a3835", 0.95, 0.0),
    "fan": ("#1d1d1f", 0.5, 0.0), "steel": ("#8f9090", 0.42, 0.6), "greenedge": ("#2f5a43", 0.55, 0.0),
}  # fmt: skip
W, D = 466.0, 402.0  # the board: along the row of lamps, and from the lamps to the backplane
PX = 2.06  # pixels of the photo a millimetre
X0, Y0 = 28.0, 858.0  # its lower left corner in the photo
LABELS = [f"CM{n}" for n in range(8, 16)] + ["I/O1", "", "UC0", "I/O0"] + [f"CM{n}" for n in range(7, -1, -1)]


def _grid():
    """The parts of a board: (kind, x, y, width, depth) in mm from its lower left corner, read from the photo."""
    out = []

    def add(kind, x, y, w, h):
        out.append((kind, (x + w / 2 - X0) / PX, (Y0 - y - h / 2) / PX, w / PX, h / PX))

    cols = (78, 373, 660)
    for i, x in enumerate(cols):
        for y in ((187, 398, 610), (321, 530, 738), (398, 604))[i]:
            for k in range(4):
                add("gold" if k % 2 == 0 else "lid", x + 73 * k, y, 69, 69)
        for y in ((265, 475, 688), (251, 460, 670), (475, 682))[i]:
            for k in range(4):
                add("vlsi", x + 5 + 64 * k, y, 60, 60)
            add("chip", x + 266, y + 2, 14, 56)
        for y in ((338, 547, 760), (208, 418, 628), (548, 757))[i]:
            for r in range(2):
                add("simm", x + 14, y + 22 * r, 252, 15)
            for k in range(4):
                add("chip", x + 6 + 74 * k, y + (39 if i != 1 else -21), 62, 11)
    for r in range(4):
        for k in range(8):
            add("chip", 80 + 73 * k + (6 if k > 3 else 0), 84 + 25 * r, 62, 14)
            add("res", 80 + 73 * k + (6 if k > 3 else 0), 100 + 25 * r, 62, 4)
    for r in range(13):
        if r in (9, 10):
            continue
        for k in range(4):
            if not (r < 2 and k == 2):
                add("chip", 664 + 71 * k, 66 + 25 * r, 60, 14)
    add("dark40", 808, 62, 82, 30)
    for k in range(8):
        for r in range(3):
            add("res", 76 + 72 * k, 60 + 7 * r, 68, 4.5)
    return out


GRID = _grid()


def board(k=2.6):
    im = Image.new("RGB", (round(W * k), round(D * k)), (92, 76, 34))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)

    def r(x0, y0, x1, y1, c):
        d.rectangle((x0 * k, (D - y1) * k, x1 * k, (D - y0) * k), fill=c)

    for _ in range(1500):  # traces
        x, y, ln = rnd.uniform(14, W - 14), rnd.uniform(14, D - 14), rnd.uniform(6, 60)
        c = rnd.choice(((104, 88, 42), (80, 66, 30), (118, 100, 52)))
        if rnd.random() < 0.6:
            r(x, y, min(x + ln, W - 12), y + 0.4, c)
        else:
            r(x, y, x + 0.4, min(y + ln, D - 8), c)
    r(0, 0, 14, D, (118, 100, 50))
    r(W - 14, 0, W, D, (118, 100, 50))
    for kind, x, y, w, h in GRID:
        r(x - w / 2 - 0.8, y - h / 2 - 1.6, x + w / 2 + 0.8, y + h / 2 + 1.6, (66, 56, 30))
        n = int(w / 2.54)
        if kind in ("chip", "dark40") and w > h:
            for i in range(n):
                px = x - w / 2 + (i + 0.5) * w / n
                for s in (-1, 1):
                    r(px - 0.6, y + s * (h / 2 + 0.9) - 0.7, px + 0.6, y + s * (h / 2 + 0.9) + 0.7, (190, 188, 178))
        r(x - w / 2, y - h / 2, x + w / 2, y + h / 2, (30, 30, 32) if kind != "res" else (178, 134, 42))
    for i in range(18):
        for x in (7, W - 7):
            y = 16 + i * 21
            r(x - 2, y - 4, x + 2, y + 4, (176, 174, 162))
    return im


def backplane(w=440, h=480, k=1.6):
    """Rear of a backplane: green, rows of pins at every slot, connectors in three rows."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (34, 62, 46))
    d = ImageDraw.Draw(im)
    for s in range(20):
        x = 27 + 20.32 * s
        for a, b in ((12, 150), (168, 306), (324, 462)):
            d.rectangle(((x - 6) * k, a * k, (x + 6) * k, b * k), fill=(26, 46, 36))
            for i in range(int((b - a - 6) / 4)):
                for q in (-3.2, 0, 3.2):
                    y = a + 4 + 4 * i
                    d.point(((x + q) * k, y * k), fill=(196, 190, 150))
                    d.point(((x + q) * k + 1, y * k), fill=(140, 134, 100))
    for y in (6, 159, 315, 474):
        d.rectangle((6 * k, (y - 2.5) * k, (w - 6) * k, (y + 2.5) * k), fill=(150, 146, 128))
    return im


def rail(w=414, h=13, k=4):
    im = Image.new("RGB", (round(w * k), round(h * k)), (170, 170, 167))
    d = ImageDraw.Draw(im)
    f = prints.font("Barlow-Medium.ttf", 5.4 * k)
    for i, s in enumerate(LABELS):
        x = w / 2 + (i - 9.5) * 20.32
        d.text((x * k, h * k * 0.62), s, font=f, fill=(34, 34, 36), anchor="mm")
        d.rectangle(((x - 1.4) * k, 0, (x + 1.4) * k, 2.6 * k), fill=(40, 40, 42))
    return im


def edge(k=3, w=9.0):
    """Row of 32 lamps in black holders on the front edge of a board."""
    im = Image.new("RGB", (round(w * k), round(W * k)), (20, 20, 22))
    d = ImageDraw.Draw(im)
    for r in range(32):
        y = (W / 2 + (r - 15.5) * 12.7) * k
        d.rectangle((0, y - 5.6 * k, w * k, y + 5.6 * k), outline=(44, 44, 47))
        d.ellipse((w * k / 2 - 2.5 * k, y - 2.5 * k, w * k / 2 + 2.5 * k, y + 2.5 * k), fill=(118, 22, 22))
        d.ellipse((w * k / 2 - 1.2 * k, y - 1.4 * k, w * k / 2 + 0.6 * k, y + 0.2 * k), fill=(196, 84, 78))
    return im


def braid(s=64):
    im = Image.new("RGB", (s, s), (84, 62, 52))
    d = ImageDraw.Draw(im)
    for i in range(-s, 2 * s, 8):
        d.line((i, 0, i + s, s), fill=(122, 94, 78), width=3)
        d.line((i + s, 0, i, s), fill=(58, 42, 36), width=2)
    return im


def ribbon(s=64):
    im = Image.new("RGB", (s, s), (150, 151, 150))
    d = ImageDraw.Draw(im)
    for i in range(0, s, 4):
        d.line((i, 0, i, s), fill=(112, 113, 113), width=1)
    return im


def breakers(w=350, h=80, k=2.4):
    """Face of the power distribution box: knobs of fuses and two rows of black breakers, without lettering."""
    im = Image.new("RGB", (round(w * k), round(h * k)), prints.rgb(FLAT["zinc"][0]))
    d = ImageDraw.Draw(im)

    def b(x, y, bw, bh):
        d.rectangle((x * k, y * k, (x + bw) * k, (y + bh) * k), fill=(22, 22, 24))
        d.rectangle(((x + 2) * k, (y + bh * 0.4) * k, (x + bw - 2) * k, (y + bh * 0.62) * k), fill=(70, 70, 72))

    for i in range(3):
        b(20 + 17 * i, 32, 14, 30)
    for i in range(10):
        b(110 + 17 * i, 36, 14, 30)
    for i in range(5):
        x, y = 118 + 26 * i, 18
        d.ellipse(((x - 6) * k, (y - 6) * k, (x + 6) * k, (y + 6) * k), fill=(30, 30, 32), outline=(150, 144, 110))
    for x in (6, w - 6):
        for y in (8, h - 8):
            d.ellipse(((x - 2.5) * k, (y - 2.5) * k, (x + 2.5) * k, (y + 2.5) * k), fill=(196, 194, 180))
    return im


def fan(s=300):
    im = Image.new("RGB", (s, s), (24, 24, 26))
    d = ImageDraw.Draw(im)
    d.ellipse((s * 0.04, s * 0.04, s * 0.96, s * 0.96), fill=(8, 8, 9))
    for a in range(0, 360, 72):
        d.pieslice((s * 0.07, s * 0.07, s * 0.93, s * 0.93), a, a + 44, fill=(38, 38, 41))
    d.ellipse((s * 0.32, s * 0.32, s * 0.68, s * 0.68), fill=(20, 20, 22), outline=(60, 60, 62), width=2)
    return im


def artwork(a):
    pics = {
        "edge": (edge(), 0.45, 0.0), "board": (board(), 0.45, 0.0), "backplane": (backplane(), 0.5, 0.0), "rail": (rail(), 0.4, 0.6),
        "fan": (fan(), 0.5, 0.0), "breakers": (breakers(), 0.4, 0.3), "braid": (braid(), 0.7, 0.2), "ribbon": (ribbon(), 0.6, 0.0),
    }  # fmt: skip
    return {"inside": prints.sheet(a, "cm2_inside", FLAT, pics, (2048, 2048))}
