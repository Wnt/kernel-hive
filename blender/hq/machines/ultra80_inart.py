"""Printed matter for the inside of the Sun Ultra 80: boards, chip tops, memory modules and labels in one opaque atlas,
`u80_inside.png`, together with what the enclosure shares with the Blade 1000 (ultra80_frame_art.py). All of it is drawn from
ultra80_layout.py; serial numbers and dates of single machines are left out."""

import math
import random

import art

from machines import ultra80_frame_art as shared
from machines import ultra80_layout as lay
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (198, 206, 198)
# board: base, copper, px a mm
LOOK = {"main": ((27, 62, 38), (66, 112, 62), 4.6), "riser": ((24, 58, 48), (52, 98, 78), 4.2), "cpu": ((24, 56, 40), (52, 98, 64), 3.6), "elite1": ((24, 46, 36), (48, 82, 60), 3.2),
        "elite2": ((24, 46, 36), (48, 82, 60), 3.2), "audio": ((22, 50, 42), (42, 80, 64), 4.0), "conv": ((22, 78, 58), (44, 110, 82), 3.6), "convtop": ((22, 96, 68), (48, 130, 94), 5.0)}  # fmt: skip
COLOURS = {**shared.COLOURS, "socket": (72, 50, 44), "foampad": (30, 31, 34), "tan": (168, 134, 98), "res": (24, 24, 26), "pad": (178, 182, 174), "crystal": (158, 161, 163), "platecream": (208, 206, 190), "plateedge": (174, 172, 158),
           "tile": (92, 98, 98), "sinkwhite": (214, 220, 220), "navy": (36, 38, 58)}  # fmt: skip


def sans(px, bold=True):
    return art.font("Helvetica Neue:style=Bold" if bold else "Helvetica Neue", max(5, px))


def tracks(d, b, k, base, copper, rng, n, flip=False):
    for _ in range(n):
        x, y, ln, lead = rng.uniform(4, b.w - 4), rng.uniform(4, b.h - 4), rng.uniform(12, 70), rng.uniform(4, 14)
        sx, sy, flat, tint = (
            rng.choice((-1, 1)),
            rng.choice((-1, 1)),
            rng.random() < 0.55,
            mix(base, copper, rng.uniform(0.4, 1.0)),
        )
        for j in range(rng.choice((2, 4, 6, 9, 14))):
            o = j * 0.62
            pts = [
                (x, y + o),
                (x + sx * ln, y + o),
                (x + sx * (ln + lead), y + o + sy * lead),
                (x + sx * (ln + lead), y + o + sy * (lead + 8)),
            ]
            if not flat:
                pts = [(x + q[1] - y, y + q[0] - x) for q in pts]
            d.line([(q[0] * k, q[1] * k) for q in pts], fill=tint, width=1)


def contacts(d, b, k, mirror=False):
    for x0, x1 in b.edge:
        n = int((x1 - x0) / 1.27)
        for j in range(n):
            x = x0 + (j + 0.5) * (x1 - x0) / n
            x = b.w - x if mirror else x
            for y0, y1 in ((0.6, 3.6), (4.4, 7.4)):
                d.rectangle([(x - 0.42) * k, (b.h - y1) * k, (x + 0.42) * k, (b.h - y0) * k], fill=(206, 166, 88))


def board(b):
    base, copper, k = LOOK[b.name]
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name)
    tracks(d, b, k, base, copper, rng, int(b.w * b.h / 620))
    for _ in range(int(b.w * b.h / 60)):
        x, y = rng.uniform(1, b.w - 1) * k, rng.uniform(1, b.h - 1) * k
        d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=mix(base, (170, 176, 150), 0.55))
    for i in b.items:
        a, y, w, dd = i["a"], b.h - i["h"], i["w"], i["d"]
        if i["kind"] == "can":
            r = w / 2 + 0.7
            d.ellipse([(a - r) * k, (y - r) * k, (a + r) * k, (y + r) * k], outline=SILK)
            continue
        d.rectangle(
            [(a - w / 2 - 1.6) * k, (y - dd / 2 - 1.6) * k, (a + w / 2 + 1.6) * k, (y + dd / 2 + 1.6) * k],
            outline=mix(SILK, base, 0.45),
        )
        if i["kind"] == "box" and w > 5:
            for q, flat in ((w, True), (dd, False)):
                n = int(q / 0.9) - 1
                for j in range(n):
                    t = (j - (n - 1) / 2) * 0.9
                    for s in (-1, 1):
                        u, v, hu, hv = (
                            (a + t, y + s * (dd / 2 + 0.6), 0.25, 0.7)
                            if flat
                            else (a + s * (w / 2 + 0.6), y + t, 0.7, 0.25)
                        )
                        if flat or w > 14:
                            d.rectangle([(u - hu) * k, (v - hv) * k, (u + hu) * k, (v + hv) * k], fill=(168, 172, 164))
    f = sans(1.1 * k)
    for n, (a, h, t, col) in enumerate(b.small):
        u, v = (0.5, 0.95) if t == 0 else (0.95, 0.5)
        x0, y0 = a * k, (b.h - h) * k
        d.rectangle([x0 - u * k, y0 - v * k, x0 + u * k, y0 + v * k], fill=(188, 192, 186))
        d.rectangle([x0 - 0.5 * k, y0 - 0.5 * k, x0 + 0.5 * k, y0 + 0.5 * k], fill=COLOURS[col])
        if n % 4 == 0:
            d.text(
                (x0 + 2.4 * k, y0),
                f"{'C' if col == 'tan' else 'R'}{1000 + n}",
                font=f,
                fill=mix(base, SILK, 0.7),
                anchor="mm",
            )
    for a, h, s, mm in b.words:
        d.text((a * k, (b.h - h) * k), s, font=sans(mm * 1.35 * k), fill=SILK, anchor="mm")
    contacts(d, b, k)
    if b.name == "main":
        fingers(d, b, k)
        d.rounded_rectangle([58 * k, (b.h - 8) * k, 90 * k, (b.h - 1) * k], 6, fill=(226, 228, 224))
        shared.bars(d, 61, b.h - 6.6, 26, 3, k, 12)
    if b.name == "riser":
        for h in (60, 74, 90, 104):  # places of four capacitors that were never fitted
            d.ellipse([10 * k, (b.h - h - 7) * k, 24 * k, (b.h - h + 7) * k], outline=SILK)
    return im


def fingers(d, b, k, mirror=False):
    """Two rows of test contacts at the front edge."""
    for h0, h1 in ((187, 303), (19, 36)):
        for j in range(int((h1 - h0) / 2.4)):
            y, x0, x1 = b.h - h0 - 1.2 - 2.4 * j, b.w - 7, b.w - 0.3
            x0, x1 = (b.w - x1, b.w - x0) if mirror else (x0, x1)
            d.rectangle([x0 * k, (y - 0.75) * k, x1 * k, (y + 0.75) * k], fill=(196, 188, 150))


def lidded(k=5):
    """Pale metal lid of the large chip beside the audio socket, with Sun's mark in faint print."""
    im = Image.new("RGB", (41 * k, 41 * k), (186, 182, 166))
    d = ImageDraw.Draw(im)
    for r in (0, 1):
        for s in (-1, 1):
            x, y = 20.5 + (s if r else 0) * 2.6, 13 + (0 if r else s) * 2.6
            d.polygon(
                [(x * k, (y - 2.2) * k), ((x + 2.2) * k, y * k), (x * k, (y + 2.2) * k), ((x - 2.2) * k, y * k)],
                fill=(158, 154, 140),
            )
    return im


def back(b):
    """Solder side, seen from behind: pins of what goes through the board. No photo shows it."""
    base, copper, _ = LOOK[b.name]
    k = 2.2
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + "back")
    tracks(d, b, k, base, copper, rng, int(b.w * b.h / 900))
    for _ in range(int(b.w * b.h / 40)):
        d.point((rng.uniform(0, b.w) * k, rng.uniform(0, b.h) * k), fill=(150, 156, 140))

    def pin(a, h, r):
        x, y = (b.w - a) * k, (b.h - h) * k
        d.ellipse([x - r * k, y - r * k, x + r * k, y + r * k], fill=(188, 191, 186))

    for i in b.items:
        a, h, w, dd = i["a"], i["h"], i["w"], i["d"]
        if i["kind"] in ("pci", "dimm"):
            for j in range(int(w / 2)):
                for s in (-1.9, 1.9):
                    pin(a - w / 2 + (j + 0.5) * 2, h + s, 0.5)
        elif i["kind"] == "power":
            for j in range(i["n"]):
                for s in (-1, 1) if i["rows"] == 2 else (0,):
                    pin(a + (j - (i["n"] - 1) / 2) * w / i["n"], h + s * 2.1, 0.9)
        elif i["kind"] == "header":
            for j in range(i["n"]):
                for s in (-1.27, 1.27):
                    t = (j - (i["n"] - 1) / 2) * 2.54
                    pin(*((a + t, h + s) if w > dd else (a + s, h + t)), 0.6)
        elif i["kind"] in ("can", "coil"):
            for s in (-1.8, 1.8):
                pin(a + s, h, 0.8)
    contacts(d, b, k, True)
    return im


def chip_top(i):
    k = 11
    im = Image.new("RGB", (round(i["w"] * k), round(i["d"] * k)), COLOURS[i["col"]])
    if i.get("turn") == 90:
        im = im.rotate(90, expand=True)
    d, n = ImageDraw.Draw(im), len(i["text"])
    light, bga = i["col"] == "cream", i["col"] == "pcbg"
    if bga:
        q = 0.14 * im.width
        d.rectangle([q, q, im.width - q, im.height - q], fill=(26, 30, 30))
    ink = (54, 56, 58) if light else (186, 190, 190)
    for j, s in enumerate(i["text"]):
        px = min(im.height * 0.5 / n, im.width * 0.95 / max(4, len(s)))
        d.text((im.width / 2, im.height * (j + 0.7) / (n + 0.4)), s, font=sans(px, j == 0), fill=ink, anchor="mm")
    d.ellipse(
        [0.05 * im.width, 0.86 * im.height, 0.05 * im.width + 8, 0.86 * im.height + 8],
        fill=mix(COLOURS[i["col"]], (255, 255, 255), 0.2),
    )
    if i.get("turn"):
        im = im.rotate(90 if i["turn"] == 90 else i["turn"], expand=True)
    return im


def dimm(front=True, k=6):
    """Memory module 152 x 53 mm: ten chips above eight, the register in the middle of the lower row, as in the photo."""
    w, h = 152.0, 53.0
    im = Image.new("RGB", (round(w * k), round(h * k)), (27, 66, 54))
    d, rng = ImageDraw.Draw(im), random.Random(f"dimm{front}")
    for _ in range(90):
        x, y = rng.uniform(0, w), rng.uniform(2, h - 8)
        for j in range(rng.choice((3, 6, 9))):
            d.line([(x * k, (y + j * 0.6) * k), ((x + 12) * k, (y + j * 0.6) * k)], fill=(44, 92, 74), width=1)
    spots = [(12 + 14.2 * i, 14, 10.4, 17) for i in range(10)] + [
        (12 + 14.2 * i, 34, 10.4, 17) for i in (0, 1, 2, 3, 6, 7, 8, 9)
    ]
    if front:
        spots.append((76, 36, 11, 11))
    for x, y, a, b in spots:
        for s in (-1, 1):
            if b > 12:
                d.rectangle(
                    [(x - a / 2) * k, (y + s * b / 2 - 0.9) * k, (x + a / 2) * k, (y + s * b / 2 + 0.9) * k],
                    fill=(176, 180, 172),
                )
                for j in range(12):
                    q = x - a / 2 + 0.2 + j * a / 12
                    d.rectangle(
                        [(q + 0.42) * k, (y + s * b / 2 - 0.9) * k, (q + 0.8) * k, (y + s * b / 2 + 0.9) * k],
                        fill=(27, 66, 54),
                    )
        d.rectangle([(x - a / 2) * k, (y - b / 2 + 0.5) * k, (x + a / 2) * k, (y + b / 2 - 0.5) * k], fill=(40, 42, 44))
    for j in range(100):
        x = 6 + j * 1.41
        d.rectangle([(x - 0.4) * k, (h - 4.4) * k, (x + 0.4) * k, (h - 0.4) * k], fill=(206, 166, 88))
    return im


def sticker(k=12):
    """Paper label over the first chip of a memory module."""
    im = Image.new("RGB", (18 * k, 13 * k), (226, 228, 226))
    d = ImageDraw.Draw(im)
    for y, t, mm, ink in (
        (6.8, "256MB", 2.2, (50, 50, 54)),
        (10.2, "501-4743", 2.0, (50, 50, 54)),
    ):
        d.text((9 * k, y * k), t, font=sans(mm * k), fill=ink, anchor="mm")
    shared.bars(d, 2.5, 1.6, 13, 2.8, k, "dimm")
    return im


def slot(n, w, col, k=6, gaps=()):
    """Top of a card connector: a dark groove with contacts on both sides."""
    im = Image.new("RGB", (round(w * k), round(9 * k)), COLOURS[col])
    d = ImageDraw.Draw(im)
    d.rectangle([2.5 * k, 3.5 * k, (w - 2.5) * k, 5.5 * k], fill=(18, 18, 18))
    for j in range(n):
        x = 4 + (w - 8) * (j + 0.5) / n
        for y in (2.5, 5.6):
            d.rectangle([(x - 0.3) * k, y * k, (x + 0.3) * k, (y + 0.9) * k], fill=(196, 160, 90))
    for g in gaps:
        d.rectangle([(g * w - 1) * k, 3.4 * k, (g * w + 1) * k, 5.6 * k], fill=COLOURS[col])
    return im


def conv_label(k=9):
    im = Image.new("RGB", (44 * k, 14 * k), (232, 234, 232))
    d = ImageDraw.Draw(im)
    for y, s, mm in ((3, "SONY", 3.4), (6.8, "MODEL NO.  DPS-60", 2.0), (10.6, "MADE IN JAPAN", 2.0)):
        d.text((2 * k, y * k), s, font=sans(mm * 1.36 * k, mm > 3), fill=(40, 42, 44), anchor="lm")
    d.text((38 * k, 8 * k), "CE", font=sans(5 * k, False), fill=(40, 42, 44), anchor="mm")
    return im


def strip_label(k=9):
    im = Image.new("RGB", (52 * k, 8 * k), (232, 232, 226))
    d = ImageDraw.Draw(im)
    shared.bars(d, 2, 1, 48, 3.6, k, 31)
    d.text((26 * k, 6.2 * k), "300-1407", font=sans(2.2 * k), fill=(50, 50, 52), anchor="mm")
    return im


def nvram(k=10):
    im = Image.new("RGB", (15 * k, 30 * k), (196, 168, 84))
    d = ImageDraw.Draw(im)
    t = Image.new("RGB", (30 * k, 15 * k), (196, 168, 84))
    q = ImageDraw.Draw(t)
    q.text((15 * k, 5 * k), "M48T59", font=sans(3.4 * k), fill=(48, 40, 24), anchor="mm")
    q.text((15 * k, 10 * k), "TIMEKEEPER", font=sans(2.4 * k), fill=(48, 40, 24), anchor="mm")
    im.paste(t.rotate(90, expand=True), (0, 0))
    d.rectangle([0, 0, im.width - 1, im.height - 1], outline=(150, 124, 60), width=4)
    return im


LINING = (514.0, 434.0)  # sheet inside the access panel, mm


def lining(k=2):
    """Bare steel sheet inside the access panel, front edge at the left: pressed field, row of welds, mesh, the pads' own marks."""
    w, h = LINING
    im = Image.new("RGB", (round(w * k), round(h * k)), shared.ZINC)
    d = ImageDraw.Draw(im)
    light, dark = (186, 194, 196), (104, 112, 115)
    for o, col in ((0, dark), (1.4, light)):  # pressed field
        d.rounded_rectangle([(251 + o) * k, (34 + o) * k, (430 - o) * k, (128 - o) * k], 7 * k, outline=col, width=2)
    for i in range(17):  # welds
        for x, y in ((30, 18 + 21 * i), (477, 22 + 21 * i), (26 + 28 * i, 13)):
            if y < 420 and x < 500:
                d.ellipse([(x - 1.4) * k, (y - 1.4) * k, (x + 1.4) * k, (y + 1.4) * k], fill=dark)
    for x0, x1, n in ((8, 24, 8), (488, 506, 9)):  # spring fingers at both ends
        for i in range(n):
            y = 12 + 21 * i
            d.rounded_rectangle([x0 * k, y * k, x1 * k, (y + 17) * k], 3 * k, fill=(178, 186, 188), outline=dark)
    y, odd = 280.0, 0
    while y < h - 8:  # mesh
        x = 319 + 4.6 * odd
        while x < 452:
            d.ellipse([(x - 3) * k, (y - 3) * k, (x + 3) * k, (y + 3) * k], fill=(22, 23, 24))
            x += 9.2
        y, odd = y + 7.4, 1 - odd
    d.rounded_rectangle([252 * k, 345 * k, 287 * k, 360 * k], 2 * k, fill=(224, 226, 224))
    shared.bars(d, 256, 348, 27, 4, k, 4)
    d.ellipse([42 * k, 140 * k, 54 * k, 152 * k], fill=(214, 220, 222))
    d.ellipse([45 * k, 143 * k, 51 * k, 149 * k], fill=(40, 42, 44))
    return im


def service(k=4):
    """Label with the five steps of adding processors and memory. Layout after the photo; the small drawings are simplified, words left out."""
    w, h = 139.0, 214.0
    im = Image.new("RGB", (round(w * k), round(h * k)), (228, 227, 214))
    d = ImageDraw.Draw(im)
    ink, soft = (104, 108, 104), (150, 154, 148)

    def line(*p, col=ink, width=0.7):
        d.line([(x * k, y * k) for x, y in p], fill=col, width=round(width * k))

    def ring(x, y, r, col=ink, width=0.6, fill=None):
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], outline=col, fill=fill, width=round(width * k))

    def block(x, y, a, b, c):  # a box seen from above at an angle
        p = [(x, y), (x + a, y + a * 0.35), (x + a + b, y + a * 0.35 - b * 0.45), (x + b, y - b * 0.45)]
        line(*p, p[0], width=0.5)
        low = [(u, v + c) for u, v in p[:3]]
        line(*low, width=0.5)
        for q, r in zip(p, low, strict=False):
            line(q, r, width=0.5)

    line((8, 8), (131, 8), (131, 203), (8, 203), (8, 8), width=1.2)
    line((8, 72), (131, 72), width=1.2)
    line((8, 137), (131, 137), width=1.2)
    line((48, 72), (82, 137), width=1.2)
    line((48, 137), (82, 203), width=1.2)
    for n, x, y in ((1, 15, 16), (2, 15, 80), (3, 62, 80), (4, 15, 145), (5, 64, 145)):
        ring(x, y, 3.2, fill=ink)
        d.text((x * k, y * k), str(n), font=sans(4.4 * k), fill=(228, 227, 214), anchor="mm")
    d.pieslice([54 * k, -10 * k, 86 * k, 26 * k], 0, 180, outline=ink, width=round(0.8 * k))
    ring(33, 26, 11, soft)
    line((26, 28), (32, 21), (40, 24), (34, 31), (26, 28), col=(110, 186, 130), width=1.4)
    ring(108, 48, 12, soft)
    block(100, 48, 10, 6, 4)
    line((88, 17), (124, 17), (124, 28), (88, 28), (88, 17))
    line((92, 21), (120, 21), (120, 24), (92, 24), (92, 21), width=0.5)
    block(34, 52, 34, 30, 12)
    block(48, 46, 14, 12, 4)
    block(16, 112, 18, 18, 8)
    ring(26, 102, 6, soft)
    ring(50, 92, 6, soft)
    block(82, 106, 22, 16, 12)
    line((92, 100), (98, 84), (104, 82), (102, 94), (96, 104))
    line((110, 98), (116, 82), (124, 80), (122, 90))
    block(18, 180, 24, 20, 10)
    block(36, 160, 14, 10, 14)
    for y in (158, 186):
        line((88, y), (124, y), (124, y + 6), (88, y + 6), (88, y))
        for j in range(11):
            line((91 + 3 * j, y + 1.4), (91 + 3 * j, y + 4.6), width=0.4)
    ring(106, 160, 9, width=1.4)
    line((99.6, 153.6), (112.4, 166.4), width=1.4)
    for x in (90, 122):
        for y in (146, 176):
            line((x, y), (x, y + 6), width=1)
            line((x - 2, y + 4), (x, y + 7), (x + 2, y + 4), width=1)
    return im


def floor_label(k=5):
    """Chassis label on the floor of the board side. Its serial number and date are left out."""
    im = Image.new("RGB", (100 * k, 50 * k), (226, 227, 224))
    d = ImageDraw.Draw(im)
    d.text((50 * k, 9 * k), "QUASAR CHASSIS", font=sans(7 * k), fill=(48, 50, 52), anchor="mm")
    shared.bars(d, 14, 26, 72, 14, k, "quasar")
    return im


def tiles(k=6):
    """Low grey heat sink seen from the open side: five blocks with deep grooves between them."""
    im = Image.new("RGB", (78 * k, 15 * k), (52, 57, 58))
    d = ImageDraw.Draw(im)
    for i in range(5):
        d.rectangle([(1 + 15.4 * i) * k, k, (14.6 + 15.4 * i) * k, 14 * k], fill=(96, 102, 103))
    return im


def artwork(a):
    bs = lay.boards()
    pics = {b.name: board(b) for b in bs} | {b.name + "_b": back(b) for b in bs}
    for b in bs:
        for i in b.items:
            if i["kind"] == "box" and i["text"]:
                pics[f"ic:{b.name}:{i['text'][-1]}"] = chip_top(i)
    pics |= {"dimm_f": dimm(), "dimm_r": dimm(False), "dimmlabel": sticker(), "slot_ivory": slot(90, 136, "ivory", gaps=(0.7, 0.8)), "slot_socket": slot(80, 113, "socket"), "m_lining": lining(), "service": service(), "floorlabel": floor_label(), "slot_black": slot(90, 134, "black"),
             "slot_dimm": slot(100, 164, "ivory"), "convlabel": conv_label(), "convstrip": strip_label(), "nvram": nvram(), "lidded": lidded(), "tiles": tiles()}  # fmt: skip
    pics |= shared.pictures()
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 4096
    at, used = pack(pics, w, 6000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/u80_inside.png")
    print("[hq] u80_inside used", used)
    return {"u80": {"rects": rects, "patch": patch}}
