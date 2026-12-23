"""Artwork for the inside of the Amiga 3000 (Pillow only): both faces of the main board, the daughterboard, chip faces, labels.
All of it is drawn from the tables in a3000_layout.py; no photograph is used, and serial numbers are left out."""

import random

import art
import bits

from machines import a3000_layout as lay
from machines.a500_art import emblem
from machines.a500_inart import bands, chip, plain, text

K, SK, DK = 9.0, 5.0, 9.0  # drawn pixels a millimetre: component side, solder side, daughterboard
KEEP = 0.72  # of that is stored
MASK, DEEP, LINE, LIGHT = (20, 82, 50), (14, 64, 40), (36, 112, 70), (44, 122, 76)
WHITE, TIN, HOLE, GOLD = (228, 232, 222), (198, 200, 194), (18, 20, 18), (206, 172, 88)
COLOURS = {"packblue": (74, 140, 196), "amber": (208, 142, 48), "coil": (70, 104, 176), "navy": (38, 58, 112), "sky": (104, 150, 200), "battery": (34, 62, 150), "ivory": (226, 222, 206),
           "chinon": (152, 146, 128), "alu": (186, 188, 188), "gilt": (196, 164, 84), "foam": (206, 194, 146), "ribbon": (150, 152, 158), "dbpcb": (20, 92, 60), "contact": (150, 130, 84),
           "trimblue": (40, 116, 190), "trimyellow": (222, 178, 40), "brown": (128, 72, 36), "steel": (168, 171, 172), "hddpcb": (28, 72, 48)}  # fmt: skip
# where the traces run side by side, in scan pixels: x0, y0, x1, y1, way
_T = (
    (312, 110, 332, 420, "y"), (352, 110, 372, 420, "y"), (354, 465, 366, 860, "y"), (318, 470, 330, 860, "y"), (375, 205, 392, 420, "y"), (632, 210, 662, 440, "y"), (610, 340, 660, 680, "y"),
    (486, 520, 540, 640, "y"), (478, 640, 546, 720, "x"), (470, 725, 552, 860, "y"), (540, 640, 660, 745, "y"), (500, 390, 600, 418, "x"), (560, 420, 660, 520, "y"), (648, 640, 672, 830, "y"),
    (520, 215, 660, 250, "x"), (385, 255, 520, 270, "x"), (400, 380, 500, 415, "y"), (500, 340, 560, 415, "y"), (660, 385, 690, 470, "y"), (756, 480, 784, 690, "y"), (672, 700, 860, 770, "x"),
    (672, 800, 868, 876, "x"), (555, 838, 660, 880, "x"), (110, 480, 134, 880, "y"), (148, 560, 162, 880, "y"), (190, 520, 206, 880, "y"), (224, 600, 244, 880, "y"), (266, 640, 286, 880, "y"),
    (298, 560, 316, 880, "y"), (150, 410, 196, 520, "y"), (284, 410, 316, 520, "y"), (60, 260, 88, 420, "y"), (140, 260, 290, 300, "x"), (276, 110, 296, 280, "y"), (20, 870, 380, 886, "x"),
    (676, 160, 822, 256, "y"), (820, 100, 852, 260, "y"), (380, 60, 520, 98, "y"), (545, 60, 700, 95, "y"), (150, 60, 380, 80, "x"), (12, 585, 112, 850, "y"),
)  # fmt: skip
TRACES = [(lay.bx(a), lay.by(d), lay.bx(c), lay.by(b), w) for a, b, c, d, w in _T]


def rowed(x, y, n, wide, turn):
    """Pins of a two-row part: (x, y)."""
    out = []
    for i in range(n):
        a = (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            out.append((x + a, y + s * wide / 2) if turn == lay.H else (x + s * wide / 2, y + a))
    return out


def pads():
    out = []
    for _, _, x, y, n, wide, turn, _, _ in lay.CHIPS:
        out += rowed(x, y, n // 2, wide, turn)
    for x, y in lay.ROMHOLES:
        out += rowed(x, y, 20, 15.24, lay.H)
    for _, _, x, y, n, sock, _ in lay.PLCC:
        m = (n + 3) // 2 if sock else 0
        out += [
            (x + (i - (m - 1) / 2) * 2.54, y + (j - (m - 1) / 2) * 2.54)
            for i in range(m)
            for j in range(m)
            if min(i, j, m - 1 - i, m - 1 - j) < 2
        ]
    for _, x, y, ln, n in lay.SLOTS:
        out += [(x + s * 2.54, y + (i - (n - 1) / 2) * 2.54) for i in range(n) for s in (-1, 1)]
    x, y, ln = lay.FAST
    out += [(x + (i - 49.5) * 1.27, y + (1.9 if i % 2 else -1.9) * s) for i in range(100) for s in (-1, 1)]
    for x, y, step, rows in lay.ZIP:
        out += [
            (x + (i - 9.5) * 1.27, y - r * step + (1.27 if i % 2 else -1.27)) for r in range(rows) for i in range(20)
        ]
    for x, y, n in (lay.SCSI, lay.FLOPPY):
        out += rowed(x, y, n, 2.54, lay.H)
    out += [(lay.POWER[0] + (i - 1) * 5.08, lay.POWER[1] + (j - 2) * 4.2) for i in range(3) for j in range(5)]
    for x, y, ln, t, _ in lay.PACKS:
        n = round(ln / 2.54)
        out += [(x + (i - (n - 1) / 2) * 2.54, y) if t else (x, y + (i - (n - 1) / 2) * 2.54) for i in range(n)]
    return out


def leads():
    out = []
    for x, y, t in lay.RESISTORS:
        out += [(x + s * 5.6, y) if t else (x, y + s * 5.6) for s in (-1, 1)]
    for x, y, t in lay.CAPS:
        out += [(x + s * 3.8, y) if t else (x, y + s * 3.8) for s in (-1, 1)]
    for x0, x1, y, n, _ in lay.FILTERS:
        out += [(x0 + i * (x1 - x0) / (n - 1), y + s * 3.8) for i in range(n) for s in (-1, 1)]
    return out


def bodies():
    out = []
    for _, _, x, y, n, wide, turn, _, _ in lay.CHIPS:
        a, b = n * 0.635 + 0.6, wide / 2 + 0.9
        out.append((x, y, a, b) if turn == lay.H else (x, y, b, a))
    return out + [(x, y, n * 0.8 + 0.9, n * 0.8 + 0.9) for _, _, x, y, n, _, _ in lay.PLCC]


def bundles(d, P, k, rnd, line, step=1.05, w=0.42):
    """Traces side by side with a jog or two; some stop at a via."""
    for x0, y0, x1, y1, way in TRACES:
        a0, a1, b0, b1 = (x0, x1, y0, y1) if way == "x" else (y0, y1, x0, x1)
        n = max(2, int((b1 - b0) / step))
        jogs = sorted(rnd.uniform(a0 + 2, a1 - 2) for _ in range(rnd.randrange(1, 4)))
        offs = [rnd.choice((-1, 1)) * rnd.uniform(1.0, 5) for _ in jogs]
        for i in range(n):
            b = b0 + (i + 0.5) * step
            lo, hi = (
                a0 + rnd.choice((0, 0, 0.05, 0.2, 0.4)) * (a1 - a0),
                a1 - rnd.choice((0, 0, 0.05, 0.2, 0.35)) * (a1 - a0),
            )
            pts, c = [(lo, b)], b
            for j, o in zip(jogs, offs, strict=True):
                e = min(max(c + o, b0 + 0.3), b1 - 0.3)
                q = j + (i if o < 0 else -i) * step * 0.4
                if pts[-1][0] < q < hi - abs(e - c):
                    pts += [(q, c), (q + abs(e - c), e)]
                    c = e
            pts.append((hi, c))
            q = [P(*(p if way == "x" else (p[1], p[0]))) for p in pts]
            d.line(q, fill=line, width=max(1, round(w * k)), joint="curve")
            for e in (q[0], q[-1]):
                d.ellipse((e[0] - 0.45 * k, e[1] - 0.45 * k, e[0] + 0.45 * k, e[1] + 0.45 * k), fill=TIN)


def frame(k):
    def P(x, y):
        return ((x - lay.BX[0]) * k, (lay.BY[1] - y) * k)

    return (round((lay.BX[1] - lay.BX[0]) * k), round((lay.BY[1] - lay.BY[0]) * k)), P


def store(im, path):
    im.resize((round(im.width * KEEP), round(im.height * KEEP)), art.Image.LANCZOS).save(path)


def component_side(path):
    rnd, k = random.Random(3000), K
    size, P = frame(k)
    im = art.Image.new("RGB", size, MASK)
    d = art.ImageDraw.Draw(im)

    def rect(x0, y0, x1, y1, **kw):
        d.rectangle((*P(x0, y1), *P(x1, y0)), **kw)

    for x0, y0, x1, y1, _ in TRACES:
        rect(x0, y0, x1, y1, fill=DEEP)
    for r in (
        (5, 45, 140, 260),
        (835, 240, 880, 440),
        (850, 48, 886, 220),
        (380, 838, 470, 912),
        (10, 405, 60, 470),
        (400, 405, 480, 465),
        (840, 800, 886, 910),
    ):  # open copper
        rect(lay.bx(r[0]), lay.by(r[3]), lay.bx(r[2]), lay.by(r[1]), fill=(28, 96, 58))
    bundles(d, P, k, rnd, LINE)
    clear = bodies()
    for x, y, a, b in clear:  # fans from the pin rows
        n = int(max(a, b) * 2 / 2.54)
        for i in range(n):
            q = (i - (n - 1) / 2) * 2.54
            for s in (-1, 1):
                ln, jog = rnd.uniform(1, 4.5), rnd.choice((-1.27, 0, 1.27))
                p = (
                    [(x + q, y + s * b), (x + q, y + s * (b + ln)), (x + q + jog, y + s * (b + ln + 1.3))]
                    if a >= b
                    else [(x + s * a, y + q), (x + s * (a + ln), y + q), (x + s * (a + ln + 1.3), y + q + jog)]
                )
                d.line([P(*c) for c in p], fill=LIGHT, width=round(0.36 * k))

    def dot(x, y, r=0.7, ring=DEEP, col=TIN):
        d.ellipse((*P(x - r - 0.25, y + r + 0.25), *P(x + r + 0.25, y - r - 0.25)), fill=ring)
        d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=col)

    for _ in range(900):  # vias
        x0, y0, x1, y1, _w = rnd.choice(TRACES)
        x, y = rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 0.5, y1 - 0.5)
        if not any(abs(x - a) < c + 1 and abs(y - b) < e + 1 for a, b, c, e in clear):
            dot(x, y, 0.42, DEEP, (150, 172, 148))
    for x, y in pads() + leads():
        dot(x, y, 0.66)

    def outline(x0, y0, x1, y1):
        rect(x0, y0, x1, y1, outline=WHITE, width=2)

    for x, y, a, b in clear:
        outline(x - a, y - b, x + a, y + b)
    for x, y in lay.ROMHOLES:
        outline(x - 27, y - 8.6, x + 27, y + 8.6)
    for _, x, y, ln, _ in lay.SLOTS:
        outline(x - 5.6, y - ln / 2 - 1.6, x + 5.6, y + ln / 2 + 1.6)
    x, y, ln = lay.FAST
    outline(x - ln / 2 - 1, y - 4.6, x + ln / 2 + 1, y + 4.6)
    for x, y, ln, t, _ in lay.PACKS:
        a, b = (ln / 2 + 0.8, 1.7) if t else (1.7, ln / 2 + 0.8)
        outline(x - a, y - b, x + a, y + b)
    for i, (x, y, t) in enumerate(lay.RESISTORS):
        text(im, P(x + (0 if t else 2.2), y + (1.95 if t else 0)), f"R{101 + i}", 1.0 * k, WHITE, 0 if t else 90)
    for i, (x, y, t) in enumerate(lay.CAPS):
        text(im, P(x + (0 if t else 2.3), y + (2.1 if t else 0)), f"C{200 + i}", 1.0 * k, WHITE, 0 if t else 90)
    for x, y, r, _ in lay.CANS:
        d.ellipse((*P(x - r / 2 - 0.6, y + r / 2 + 0.6), *P(x + r / 2 + 0.6, y - r / 2 - 0.6)), outline=WHITE, width=2)
    for _, ref, x, y, n, wide, turn, _, _ in lay.CHIPS:
        flat = turn == lay.H
        text(
            im,
            P(x + (0 if flat else wide / 2 + 2.2), y + (-wide / 2 - 2.4 if flat else n * 0.635 - 4)),
            ref,
            1.3 * k,
            WHITE,
            0 if flat else 90,
        )
    for s, x, y, h, turn in lay.SILK:
        text(im, P(x, y), s, h * k, WHITE, turn)
    for x, y in lay.HOLES:
        for r, c in ((5.9, (188, 192, 186)), (5.1, (206, 209, 204)), (2.0, HOLE)):
            d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=c)
    store(im, path)


def solder_side(path):
    """Seen from below; drawn in the frame of the component side, so the model mirrors it."""
    rnd, k = random.Random(3001), SK
    size, P = frame(k)
    im = art.Image.new("RGB", size, (24, 122, 56))
    d = art.ImageDraw.Draw(im)
    for x0, y0, x1, y1, _ in TRACES:
        d.rectangle((*P(x0, y1), *P(x1, y0)), fill=(14, 88, 42))
    bundles(d, P, k, rnd, (40, 146, 72), 1.3, 0.55)
    for x, y in pads() + leads():
        d.ellipse((*P(x - 0.8, y + 0.8), *P(x + 0.8, y - 0.8)), fill=(150, 160, 150))
        d.ellipse((*P(x - 0.45, y + 0.6), *P(x + 0.4, y - 0.25)), fill=(222, 226, 220))
    for x, y in lay.HOLES:
        for r, c in ((5.6, (206, 209, 204)), (2.0, HOLE)):
            d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=c)
    store(im, path)


def daughter(path):
    """Component side above, solder side below it; u runs to the right in both."""
    rnd, k = random.Random(701), DK
    h = lay.DZ1 - lay.FZ
    size = (round(lay.DLEN * k), round(2 * h * k))
    im = art.Image.new("RGB", size, (18, 96, 62))
    d = art.ImageDraw.Draw(im)
    for side in (0, 1):

        def P(u, z, side=side):
            return (u * k, (lay.DZ1 - z + side * h) * k)

        for u0, u1 in ((3, 141), (147, 279)):
            for i in range(int((u1 - u0) / 1.27)):
                u = u0 + i * 1.27
                z0 = rnd.choice((30, 32, 48, 68))
                d.line([P(u, z0), P(u, rnd.choice((52, 73, 93, 100)))], fill=(30, 118, 78), width=round(0.45 * k))
        for start, ln, n in lay.FINGERS:
            for i in range(n):
                u = start + (i + 0.5) * ln / n
                d.rectangle((*P(u - 0.85, 28.0), *P(u + 0.85, lay.FZ)), fill=GOLD)
                d.line([P(u, 28), P(u, 31)], fill=(30, 118, 78), width=round(0.5 * k))
        for u, ln, z, n, name in lay.DCONN:
            for i in range(n):
                q = u + 3 + (i + 0.5) * (ln - 6) / n
                for s in (-1, 1):
                    d.ellipse((*P(q - 0.6, z + s * 2.5 + 0.6), *P(q + 0.6, z + s * 2.5 - 0.6)), fill=TIN)
            if not side:
                d.rectangle((*P(u - 0.6, z + 5.2), *P(u + ln + 0.6, z - 5.2)), outline=WHITE, width=2)
                text(im, P(u + ln * 0.5, z - 7.2), name, 1.7 * k, WHITE)
                text(im, P(u + 5, z - 7.2), "1", 2 * k, WHITE)
        if not side:
            text(im, P(66, 105.4), "COMMODORE A3000 DAUGHTER BD REV 7/01", 2.5 * k, WHITE)
            text(im, P(58, 101.0), "COPYRIGHT 1989 COMMODORE AMIGA INC.", 1.8 * k, WHITE)
    im.resize((round(im.width * 0.52), round(im.height * 0.52)), art.Image.LANCZOS).save(path)


def slot(n, w=9.0, pitch=2.54, k=9):
    """Mating face of an edge connector: a row of small windows on both sides of the long slit."""
    im = art.Image.new("RGB", (round(n * pitch * k), round(w * k)), (30, 30, 32))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, im.height * 0.38, im.width, im.height * 0.62), fill=(8, 8, 9))
    for i in range(n):
        x = (i + 0.5) * pitch * k
        for a, b in ((0.1, 0.36), (0.64, 0.9)):
            d.rectangle((x - 0.72 * k, a * im.height, x + 0.72 * k, b * im.height), fill=(10, 10, 11))
            d.rectangle((x - 0.36 * k, a * im.height, x + 0.36 * k, b * im.height), fill=(150, 124, 74))
    return im


def perforated(w, h, bg, pitch=4.7, r=1.5, k=6):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    j, y = 0, pitch / 2
    while y < h - r:
        x = pitch / 2 + (pitch / 2 if j % 2 else 0)
        while x < w - r:
            d.ellipse(
                ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k),
                fill=(26, 26, 27),
                outline=(120, 124, 124),
                width=2,
            )
            x += pitch
        y += pitch * 0.87
        j += 1
    return im


def supply_label():
    blue, bg = (40, 62, 128), (206, 210, 214)
    im = plain(64, 72, bg, (
        ("TAIWAN LITON ELECTRONIC CO., LTD.", 32, 3.4, 2.1, blue), ("MODEL NO.   PE-5161-1", 19, 8.2, 1.5, blue), ("INPUT       120V~ 4A   60Hz", 24, 12.2, 1.5, blue), ("5V/17.25A   12V/3A", 32, 16.0, 1.5, blue),
        ("OUTPUT      -5V/0.2A   -12V/0.3A", 26, 19.8, 1.5, blue), ("DC OUTPUT  135W", 15, 24.2, 1.5, blue), ("SERIAL NO.", 10, 28.6, 1.5, blue), ("LEVEL 3", 55, 28.6, 1.5, blue),
        ("CAUTION: DISCONNECT POWER BEFORE SERVICING", 31, 33.2, 1.3, blue), ("Made in Taiwan, R.O.C.", 17, 38.0, 1.7, blue), ("ATTENTION!     ZONE DANGEREUSE", 24, 43, 1.5, blue), ("Ne pas ouvrir.", 10, 46.6, 1.2, blue),
        ("VORSICHT!     GEFAHRENZONE", 22, 51, 1.5, blue), ("ATTENZIONE!     PERICOLO", 21, 57, 1.5, blue), ("PRECAUCION!     AREA PELIGROSA", 24, 63, 1.5, blue)))  # fmt: skip
    d = art.ImageDraw.Draw(im)
    for y in (6, 22.2, 26.4, 31, 35.4):
        d.line((8, y * 10, im.width - 8, y * 10), fill=blue, width=2)
    d.rectangle((3, 3, im.width - 4, im.height - 4), outline=blue, width=4)
    return im


def pal(line):
    im = art.Image.new("RGB", (72, 208), bits.PATCHES["chip"])
    lab = plain(5.4, 14.6, (226, 226, 220), (), 10).rotate(90, expand=True)
    text(lab, (73, 17), "\u00a9 1989 CBM", 13, (60, 60, 64))
    text(lab, (73, 37), line, 13, (60, 60, 64))
    im.paste(lab.rotate(-90, expand=True), (9, 40))
    return im


def rom(line):
    im = art.Image.new("RGB", (108, 408), bits.PATCHES["chip"])
    lab = art.Image.new("RGB", (196, 82), bits.PATCHES["chip"])
    d = art.ImageDraw.Draw(lab)
    d.rounded_rectangle((0, 0, 195, 81), 9, fill=(232, 216, 204))
    for i, s in enumerate(("Kickstart 2.04", "Amiga 3000", line)):
        text(lab, (98, 16 + 25 * i), s, 15, (96, 74, 70))
    im.paste(lab.rotate(-90, expand=True), (13, 120))
    return im


def inside(path):
    at = art.Atlas(2048, 2304, bg=(40, 40, 42, 255), pad=4)
    uv, rects, wait = {}, {}, []
    for n, c in (bits.PATCHES | COLOURS).items():
        r = at.add(art.Image.new("RGB", (14, 14), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im, turn=0):
        im = im.rotate(turn, expand=True) if turn else im
        wait.append((name, im))  # packed at the end, the tallest first

    body, ink = bits.PATCHES["chip"], (176, 178, 176)
    done = set()
    for _, _, _, _, pins, wide, _, _, lines in sorted(lay.CHIPS, key=lambda c: -c[4]):
        if (lines, pins) not in done:
            done.add((lines, pins))
            name = f"chip{pins}" + "|".join(lines)
            if lines[0] == "PALLABEL":
                put(name, pal(lines[1]))
            elif lines[0] == "ROMLABEL":
                put(name, rom(lines[1]))
            else:
                put(name, chip(wide - 2.0, pins * 1.27 + 0.3, lines, body, ink, 1.9 if wide > 9 else 1.5))
    for _, ref, _, _, _, _, lines in lay.PLCC:
        im = art.Image.new("RGB", (240, 240), (52, 50, 54))
        d = art.ImageDraw.Draw(im)
        for i, s in enumerate(lines):
            text(im, (120, 88 + 32 * i), s, 20, ink)
        if lines[0] == "CSG":
            emblem(d, 72, 76, 22, ink)
        d.ellipse((22, 22, 36, 36), fill=(34, 34, 36))
        put("sq" + ref, im)
    im = art.Image.new("RGB", (210, 210), (50, 50, 56))
    for i, s in enumerate(("MC68030FE25B", "MOTOROLA")):
        text(im, (105, 112 + 26 * i), s, 17, (150, 152, 156))
    d = art.ImageDraw.Draw(im)
    d.ellipse((88, 58, 122, 92), outline=(150, 152, 156), width=4)
    text(im, (105, 76), "M", 17, (150, 152, 156))
    put("cpu", im)
    for n in (18, 31, 43, 50):
        put(f"slot{n}", slot(n))
    put("fast", slot(100, 8.0, 1.27))
    im = art.Image.new("RGB", (264, 44), (24, 24, 26))
    d = art.ImageDraw.Draw(im)
    for i in range(20):
        x, y = 11 + 12.7 * i, 8 if i % 2 else 26
        d.rectangle((x - 3, y, x + 3, y + 10), fill=(168, 160, 136))
    put("zip", im)
    put(
        "hybrid",
        plain(
            58, 17, (34, 32, 36), (("390229-03", 22, 6, 3.0, (150, 148, 150)), ("NMB", 20, 11.4, 3.4, (150, 148, 150)))
        ),
    )
    tan = (192, 156, 112)
    br, bk, rd, og, ye, vi = (92, 54, 30), (28, 26, 26), (160, 40, 32), (212, 112, 36), (214, 180, 50), (104, 60, 124)
    for i, c in enumerate(((br, bk, rd), (ye, vi, og), (rd, rd, br), (og, og, bk))):
        put(f"res{i}", bands((*c, (186, 150, 70)), tan))
    put(
        "sleeve",
        plain(12, 18, (34, 52, 104), (("16V 22", 6, 5, 1.6, (168, 182, 214)), ("SE(M)", 6, 14, 1.6, (168, 182, 214)))),
    )
    for i, c in enumerate(lay.CRYSTALS):
        put(
            f"xtal{i}",
            plain(
                19,
                11.4,
                (200, 196, 180),
                (
                    ("DOC-70", 9.5, 2.4, 1.4, (90, 86, 80)),
                    (c[2], 9.5, 5.6, 1.6, (90, 86, 80)),
                    ("JAPAN", 9.5, 8.8, 1.4, (90, 86, 80)),
                ),
            ),
        )
    put(
        "varta",
        plain(
            18,
            44,
            COLOURS["battery"],
            (
                ("VARTA", 9, 10, 2.8, (190, 204, 236)),
                ("3.6V 60mAh", 9, 17, 1.8, (190, 204, 236)),
                ("VARTA", 9, 32, 2.8, (190, 204, 236)),
            ),
        ),
    )
    for name, s in (("cna", "DT10721"), ("cnb", "DT11726"), ("cnc", "DK11351")):
        put(
            name,
            plain(
                16,
                9,
                (36, 36, 38),
                [(t, 8, 1.9 + i * 2.6, 1.5, (178, 178, 174)) for i, t in enumerate(("FOXCONN", s, "01 9212"))],
            ),
        )
    steel = COLOURS["steel"]
    put("perftop", perforated(100, 86, steel))
    put("perfside", perforated(140, 14, steel))
    put("perffront", perforated(34, 17, steel, 3.4, 1.05, 9))
    put("supply", supply_label())
    tag = plain(50, 6.4, (226, 196, 60), (("390500-02", 13, 3.2, 2.5, (40, 40, 40)),))
    art.ImageDraw.Draw(tag).rectangle((265, 0, 500, 64), fill=(150, 152, 154))
    text(tag, (380, 32), "120V~", 25, (40, 40, 40))
    put("supplytag", tag)
    blk, wh = (24, 24, 26), (206, 208, 208)
    put(
        "quantum",
        plain(
            74,
            24,
            blk,
            (
                ("Quantum", 58, 13, 5.2, wh),
                ("ProDrive\u2122", 60, 7.4, 2.3, wh),
                ("POWER REQ: 5/12V", 54, 2.6, 2.0, wh),
                ("PATENTS PENDING", 14, 20, 1.2, wh),
            ),
            7,
        ),
        180,
    )
    put(
        "seal",
        plain(
            20,
            20,
            (198, 199, 198),
            (
                ("WARRANTY VOID", 10, 6, 1.7, (60, 60, 62)),
                ("IF SEAL", 10, 10, 1.7, (60, 60, 62)),
                ("BROKEN", 10, 14, 1.7, (60, 60, 62)),
            ),
            7,
        ),
    )
    put(
        "stamp",
        plain(
            34, 11, COLOURS["chinon"], (("313315-01", 17, 3, 2.4, (70, 66, 58)), ("03/90", 17, 8, 2.4, (70, 66, 58))), 8
        ),
        180,
    )
    put(
        "chinonlabel",
        plain(
            56,
            11.4,
            (222, 222, 216),
            (
                ("REV E   MODEL FB-354", 20, 2.2, 1.9, (34, 34, 36)),
                ("SERIAL NO.", 9, 5.4, 1.5, (34, 34, 36)),
                ("CHINON  IND., INC.  MADE IN JAPAN", 27, 8.8, 1.9, (34, 34, 36)),
            ),
            9,
        ),
    )
    for name, im in sorted(wait, key=lambda q: -q[1].height):
        rects[name] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(path)
    return {"in_uv": uv, "in": rects}


def artwork(a):
    component_side(f"{a}/a3000_board.png")
    solder_side(f"{a}/a3000_solder.png")
    daughter(f"{a}/a3000_daughter.png")
    return inside(f"{a}/a3000_inside.png")
