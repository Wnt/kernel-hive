"""Printed matter for the inside of the Power Mac G4 (FW 800): logic board, cards, chip tops, labels. One opaque atlas,
`g4hd_inside.png`. The board is drawn from g4hd_layout.py in the frame of the service manual's photo: rear edge on top, hinge
at the left. Labels are set anew from the wording in photos; serial numbers and dates of single machines are left out.
"""

import math
import random

import art

from machines import g4_inart as g4i
from machines import g4hd_layout as lay
from machines.g4_inart import BOLD, SANS, _mix, _t, barcode, chip, holes, label

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

BASE, POUR, SILK = (
    (20, 50, 96),
    (38, 92, 146),
    (222, 228, 232),
)  # production boards are blue, the sample in the manual green
COLOURS = {
    **g4i.COLOURS, "socket": (30, 33, 40), "agp": (96, 72, 58), "ribbon": (30, 30, 32), "cpug": (18, 88, 116), "ramg": (16, 84, 58), "cardg": (20, 88, 62), "modemg": (18, 88, 66),
    "cage": (186, 189, 191), "psu": (166, 173, 174), "batt": (178, 92, 184), "tant": (232, 184, 108), "fin": (104, 95, 87), "finlight": (190, 184, 176), "plated": (206, 204, 198),
    "foam": (60, 58, 56), "plug": (232, 230, 220), "orange": (206, 88, 34), "hotred": (178, 84, 66), "boxwhite": (228, 229, 227), "copper": (192, 116, 62), "bezel": (32, 32, 34),
    "bluegrey": (120, 150, 176), "teal": (52, 124, 126), "copperpad": (176, 122, 84), "ribred": (128, 36, 34), "boardgreen": (13, 72, 60),
}  # fmt: skip


def _spot(d, x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def _small(d, rng, box, n):
    """Chip resistors and capacitors in a pixel box, on the grid of the photo."""
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = round(rng.uniform(x0, x1) / 6) * 6, round(rng.uniform(y0, y1) / 9) * 9
        w, h = (3.6, 2.0) if rng.random() < 0.5 else (2.0, 3.6)
        d.rectangle((x - w, y - h, x + w, y + h), fill=(208, 212, 206))
        c = rng.choice(((22, 24, 26), (22, 24, 26), (142, 118, 96), (84, 100, 120), (170, 146, 118)))
        d.rectangle((x - (w * 0.5 if w > h else w), y - (h * 0.5 if h > w else h), x + (w * 0.5 if w > h else w), y + (h * 0.5 if h > w else h)), fill=c)  # fmt: skip


def _tracks(d, rng, box, n, base, light):
    """Tracks in bundles: along, 45 degrees, along."""
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y, ln = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(20, 150)
        s, t, c, up = rng.choice((-1, 1)), rng.choice((-1, 1)), rng.uniform(5, 40), rng.random() < 0.55
        tint = _mix(base, light, rng.uniform(0.12, 0.5))
        for i in range(rng.choice((1, 2, 4, 6, 9))):
            o = i * 4.2
            q = [(x, y + o), (x + s * ln, y + o), (x + s * (ln + c), y + o + t * c)]
            if up:
                q = [(x + o, y), (x + o, y + t * ln), (x + o + s * c, y + t * (ln + c))]
            d.line(q, fill=tint, width=1)


def board(back=False):
    """The bare logic board, a pixel of the photo to a pixel; the solder side is drawn as if seen through it."""
    x0, y0, x1, y1 = lay.PIC
    im = Image.new("RGB", (x1 - x0, y1 - y0), BASE)
    d, rng = ImageDraw.Draw(im), random.Random(5 + back)

    def q(px, py):
        return (px - x0, py - y0)

    def mm(p):
        return q(706 + (p[1] - 197) * lay.SZ, 15 + (178 - p[0]) * lay.SY)

    _tracks(d, rng, (20, 20, 1360, 1290), 520, BASE, POUR)
    for a in lay.POURS:
        d.polygon([q(*p) for p in a], fill=_mix(BASE, POUR, 0.86))
    edge = [mm(p) for p in lay.OUTLINE]
    d.line([*edge, edge[0]], fill=_mix(BASE, POUR, 0.86), width=17)
    if not back:
        for i in range(56):  # the memory bus, from under the processor card to the sockets
            y = 330 + 5.4 * i
            d.line([q(632, y), q(676, y + rng.uniform(-14, 14)), q(740, 210 + 8.6 * i)], fill=_mix(BASE, POUR, 0.42))
        for i in range(40):  # and from the bridge chip under it to the slots
            d.line(
                [q(560 + 9 * i, 800), q(560 + 9 * i, 836 + 2 * i), q(990, 836 + 2.4 * i)], fill=_mix(BASE, POUR, 0.3)
            )
    for _ in range(1500):
        _spot(d, rng.uniform(16, 1360), rng.uniform(16, 1290), rng.choice((1.4, 1.4, 2.4)), (134, 160, 140))
    pins = [(p, 128, 2.9) for p in lay.PCI] + [(p, 142, 2.4) for p in lay.DIMM] + [(lay.AGP, 74, 2.4)]
    pins += [(lay.ATA33, 50, 2.0), (lay.ATA66, 50, 2.0)]
    for (px, py), long, wide in pins:  # soldered contacts of the sockets
        for i in range(int(long / 1.27)):
            for s in (-1, 1):
                _spot(d, *q(px + s * wide * lay.SZ, py + (i * 1.27 - long / 2) * lay.SY), 1.9, (196, 198, 190))
    for p, r in zip(lay.HOLES, (9, 9, 19, 5, 19, 19, 5, 5), strict=True):
        c = mm(p)
        _spot(d, *c, r, (206, 208, 200))
        _spot(d, *c, r * 0.55, (30, 34, 34))
    for px, py, w, h in lay.SLOTS_IN_BOARD:
        d.rounded_rectangle([*q(px - w / 2, py - h / 2), *q(px + w / 2, py + h / 2)], w / 2, fill=(150, 154, 152))
    if back:
        for f in lay.FIELDS:
            _small(d, rng, (f[0] - x0, f[1] - y0, f[2] - x0, f[3] - y0), f[4] // 3)
        return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    for f in lay.FIELDS:
        _small(d, rng, (f[0] - x0, f[1] - y0, f[2] - x0, f[3] - y0), f[4])
    for i in range(24):  # solder balls of the bridge chip show through between the parts under the processor card
        for j in range(18):
            _spot(d, *q(478 + 6.2 * i, 402 + 8.4 * j), 1.5, (190, 194, 184))
    for c in lay.CHIPS:
        px, py, w, h = c[:4]
        d.rectangle([*q(px - w / 2 - 7, py - h / 2 - 7), *q(px + w / 2 + 7, py + h / 2 + 7)], outline=SILK, width=1)
    for px, py, dia, *_ in lay.CANS:
        r = dia * lay.SZ / 2 + 4
        d.arc([*q(px - r, py - r), *q(px + r, py + r)], 20, 290, fill=SILK, width=2)
    d.rounded_rectangle([*q(640, 1186), *q(826, 1210)], 3, fill=(240, 240, 236))
    barcode(d, *(v / 4.5 for v in q(668, 1190)), 34, 2.2, rng, 4.5)
    _t(im, "HP58B  MATRIX", *q(728, 1206), 1.0, 4.5, (40, 40, 44))
    _spot(d, *q(631, 1197), 13, (240, 168, 84))
    for s, px, py, cap, turn in lay.WORDS:
        _t(im, s, *q(px, py), cap, 4.5, SILK, turn)
    for _ in range(130):  # part numbers beside the small parts
        f = rng.choice(lay.FIELDS)
        at = q(rng.uniform(f[0], f[2]), rng.uniform(f[1], f[3]))
        _t(im, rng.choice("CRL") + str(rng.randint(10, 999)), *at, 0.75, 4.5, (178, 196, 184), rng.choice((0, -90)))
    return im


def ata_top(n, w, h, k=8):
    """A pin header from above: black box, dark well, two rows of gold pins."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (38, 38, 40))
    d = ImageDraw.Draw(im)
    d.rectangle((1.2 * k, 1.2 * k, (w - 1.2) * k, (h - 1.2) * k), fill=(16, 16, 18))
    for i in range(n):
        for s in (-1.27, 1.27):
            x, y = (w / 2 + (i - (n - 1) / 2) * 2.54) * k, (h / 2 + s) * k
            d.rectangle((x - 2.4, y - 2.4, x + 2.4, y + 2.4), fill=(196, 160, 88))
    return im


def grid(cols, rows, pitch, k, bg, hole, r):
    im = Image.new("RGB", (round(cols * pitch * k), round(rows * pitch * k)), bg)
    d = ImageDraw.Draw(im)
    for i in range(cols):
        for j in range(rows):
            x, y = (i + 0.5) * pitch * k, (j + 0.5) * pitch * k
            d.rounded_rectangle((x - r * k, y - r * k, x + r * k, y + r * k), 0.3 * k, fill=hole)
    return im


def card_back(k=4.2):
    """Solder side of the ATI Radeon 9000 Pro, the bracket on the right; lettering after the photo in the manual."""
    y0, y1, x0, x1 = lay.CARD
    w, h = y1 - y0, x1 - x0
    base = COLOURS["cardg"]
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(12)
    _tracks(d, rng, (0, 0, im.width, im.height), 90, base, (70, 150, 112))
    for _ in range(420):
        _spot(d, rng.uniform(4, im.width - 4), rng.uniform(4, im.height - 4), 1.3, (150, 180, 150))
    for x, y, a in ((36, 21, 20), (36, 62, 20), (74, 60, 13)):  # memory chips on this side too
        d.rectangle(((x - a / 2) * k, (y - 7) * k, (x + a / 2) * k, (y + 7) * k), fill=(34, 34, 37))
    for x, y in ((13, 4), (38, 40)):
        d.rectangle((x * k, y * k, (x + 46) * k, (y + 4.6) * k), fill=(238, 238, 232))
        barcode(d, x + 2, y + 0.8, 42, 3.0, rng, k)
    for i in range(16):  # vias under the graphics chip
        for j in range(12):
            _spot(d, (92 + 1.7 * i) * k, (38 + 1.7 * j) * k, 1.6, (196, 200, 188))
    ink = (226, 236, 224)
    _t(im, "FC", 106 * k, 18 * k, 3.4, k, ink, spec=BOLD)
    _t(im, "CE", 118 * k, 18 * k, 3.4, k, ink, spec=BOLD)
    _t(im, "ATI", 100 * k, 73 * k, 3.0, k, (214, 70, 52), spec=BOLD)
    _t(im, "RADEON 9000 PRO", 122 * k, 73 * k, 1.8, k, ink)
    _small(d, rng, (4, 40, im.width - 80, im.height - 30), 210)
    _small(d, rng, (im.width - 110, 60, im.width - 20, im.height - 60), 60)
    return im


def card_front(k=3.2):
    y0, y1, x0, x1 = lay.CARD
    base = COLOURS["cardg"]
    im = Image.new("RGB", (round((y1 - y0) * k), round((x1 - x0) * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(21)
    _tracks(d, rng, (0, 0, im.width, im.height), 110, base, (70, 150, 112))
    _small(d, rng, (20, 16, im.width - 60, im.height - 24), 260)
    return im


def cpu_card(k=5.0):
    """Component side of the processor card in the frame of the photo: gold contact strips, tracks, small parts."""
    y0, y1, z0, z1 = lay.CPU_CARD
    base = COLOURS["cpug"]
    im = Image.new("RGB", (round((z1 - z0) * k), round((y1 - y0) * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(31)
    light = (52, 136, 164)
    _tracks(d, rng, (0, 0, im.width, im.height), 150, base, light)
    for _ in range(700):
        _spot(d, rng.uniform(4, im.width - 4), rng.uniform(4, im.height - 4), 1.4, (150, 176, 150))
    for box, n in (
        ((250, 90, 640, 180), 60),
        ((250, 330, 640, 380), 70),
        ((250, 520, 640, 640), 90),
        ((20, 20, 230, 640), 120),
        ((390, 180, 420, 330), 14),
    ):
        _small(d, rng, box, n)
    for x, y, w, h, n in (
        (30, 590, 130, 26, 5),
        (190, 640, 190, 26, 7),
        (196, 330, 26, 150, 6),
    ):  # rows of large ceramic capacitors
        for i in range(n):
            a, b = (x + i * w / n, y) if w > h else (x, y + i * h / n)
            c, e = (w / n - 5, h) if w > h else (w, h / n - 5)
            d.rectangle((a, b, a + c, b + e), fill=(228, 196, 128))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=_mix(base, light, 0.8), width=5)
    return im


def laser_label(k=5.0):
    """Large white label on top of the optical carrier."""

    def draw(im, d, k):
        d.rounded_rectangle((8 * k, 8 * k, 56 * k, 25 * k), 4 * k, outline=(74, 76, 80), width=round(1.6 * k))
        _t(im, "CLASS 1 LASER PRODUCT", 32 * k, 16.5 * k, 2.1, k, (60, 62, 66), spec=BOLD)
        for i in range(7):
            _t(im, "This device complies with Part 15 of the FCC rules. Operation is subject to two conditions.", 94 * k, (9 + 2.2 * i) * k, 0.9, k, (120, 122, 126))  # fmt: skip
        for i in range(6):
            for j in range(4):
                d.rectangle(((8 + 21 * i) * k, (30 + 1.7 * j) * k, (24 + 21 * i - 3 * j) * k, (30.5 + 1.7 * j) * k), fill=(176, 178, 180))  # fmt: skip

    return label(136, 40, k, [], bg=(238, 239, 238), extra=draw)


def psu_label(k=5.0):
    """The mains rating from Apple's user guide; the layout from the photos. ESTIMATE otherwise."""

    def draw(im, d, k):
        rng = random.Random(3)
        d.rectangle((0, 0, 20 * k, 11 * k), fill=(238, 206, 40))
        d.polygon([(2 * k, 9.4 * k), (9 * k, 9.4 * k), (5.5 * k, 2 * k)], fill=(40, 36, 20))
        d.ellipse((11 * k, 2 * k, 18.4 * k, 9.4 * k), outline=(40, 36, 20), width=5)
        d.line((12.4 * k, 8 * k, 17 * k, 3.4 * k), fill=(40, 36, 20), width=5)
        _t(im, "AcBel", 9 * k, 17 * k, 3.2, k, (30, 30, 34), spec=BOLD)
        barcode(d, 24, 2, 22, 5, rng, k)
        for i in range(4):
            d.line((3 * k, (38 + 5 * i) * k, 47 * k, (38 + 5 * i) * k), fill=(120, 122, 126), width=1)

    rows = [("AC INPUT", 3, 24, 1.7), ("100-120 V~  6.5 A", 3, 28, 1.6), ("200-240 V~  3.5 A", 3, 32, 1.6), ("DC OUTPUT", 3, 36, 1.6), ("+3.3 V", 4, 41, 1.6), ("+5 V", 4, 46, 1.6), ("+12 V", 4, 51, 1.6),
            ("+25 V  4 A", 28, 41, 1.6), ("-12 V", 28, 46, 1.6), ("CE", 30, 16, 3.6, BOLD), ("cURus", 38, 16, 2.4, BOLD)]  # fmt: skip
    return label(50, 60, k, rows, extra=draw)


def disk_label(k=5.0):
    def draw(im, d, k):
        rng = random.Random(9)
        barcode(d, 8, 40, 46, 4, rng, k)
        d.rectangle((4 * k, 14 * k, 72 * k, 36 * k), outline=(90, 92, 96), width=2)

    rows = [("120 GB", 6, 19, 3.2, BOLD), ("7200 RPM   Ultra ATA/100", 6, 25, 1.7), ("5 V 0.72 A    12 V 0.60 A", 6, 29.4, 1.5), ("Master / Slave / Cable select: see jumpers", 6, 33.4, 1.3),
            ("CE", 60, 43, 3.0, BOLD), ("Hard disk drive", 6, 8, 3.0, BOLD)]  # fmt: skip
    return label(76, 50, k, rows, bg=(240, 240, 238), extra=draw)


def bezel(k=5.0):
    """Black face of the SuperDrive: tray door, slot, eject hole. ESTIMATE from the photo of the drive in its carrier."""
    im = Image.new("RGB", (round(146 * k), round(41 * k)), (32, 32, 34))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * k, 4 * k, 143 * k, 25 * k), 1.0 * k, outline=(8, 8, 9), width=4)
    d.line((4 * k, 5 * k, 142 * k, 5 * k), fill=(74, 74, 78), width=2)
    d.rounded_rectangle((110 * k, 30 * k, 132 * k, 36 * k), 0.8 * k, outline=(10, 10, 11), width=3)
    d.line((110.6 * k, 30.8 * k, 131.4 * k, 30.8 * k), fill=(74, 74, 78), width=2)
    _spot(d, 98 * k, 33 * k, 0.8 * k, (6, 6, 7))
    _spot(d, 90 * k, 33 * k, 0.9 * k, (60, 66, 58))
    return im


def hot(k=8.0):
    """Red triangle on the end of the heat sink: hot surface."""
    im = Image.new("RGB", (round(26 * k), round(24 * k)), COLOURS["finlight"])
    d = ImageDraw.Draw(im)
    red, c = COLOURS["hotred"], COLOURS["finlight"]
    d.polygon([(1 * k, 22 * k), (25 * k, 22 * k), (13 * k, 1.4 * k)], fill=red)
    d.polygon([(3.6 * k, 20.6 * k), (22.4 * k, 20.6 * k), (13 * k, 4.4 * k)], fill=c)
    for i in (-1, 0, 1):
        pts = [((13 + 3 * i + 0.9 * math.sin(j * 0.9)) * k, (11 + 0.9 * j) * k) for j in range(8)]
        d.line(pts, fill=red, width=round(0.9 * k))
    d.line((8 * k, 19 * k, 18 * k, 19 * k), fill=red, width=round(0.9 * k))
    return im


def cage_side(k=5.0):
    """Side of the two-bay carrier: ribs, clusters of holes, slots along the joints, screws' tabs."""
    x0, x1, y0, y1, z0, z1 = lay.CAGE
    w, h = y1 - y0, z1 - z0
    bg, ink, lo, hi = COLOURS["cage"], (30, 32, 34), (140, 144, 147), (216, 219, 220)
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    for b in (0, 1):
        t = (6 + 42 * b) * k
        d.rounded_rectangle((4 * k, t, (w - 6) * k, t + 26 * k), 3 * k, outline=lo, width=3)
        d.line((7 * k, t + 2, (w - 9) * k, t + 2), fill=hi, width=2)
        for j in range(5):
            for i in range(9):
                x = 12 + 5.0 * i + (2.5 if j % 2 else 0)
                if not (18 < x < 34 and j > 2) and x < 54 - 3 * (j % 3):
                    _spot(d, x * k, t + (5.4 + 4.3 * j) * k, 1.75 * k, ink)
        for x in (30, 100):  # tabs with a screw
            d.rounded_rectangle(((x - 9) * k, t + 14 * k, (x + 9) * k, t + 25 * k), 1.4 * k, outline=lo, width=3)
            _spot(d, x * k, t + 19 * k, 2.4 * k, (228, 230, 230))
            _spot(d, x * k, t + 19 * k, 0.8 * k, (90, 94, 96))
        for j in range(4):
            _spot(d, (w - 14) * k, t + (5 + 5.4 * j) * k, 1.6 * k, ink)
        for i in range(7):
            a = (14 + 21 * i) * k
            d.rounded_rectangle((a, t + 29.4 * k, a + (13 if i % 2 else 8) * k, t + 32.4 * k), 1.4 * k, fill=ink)
        d.line((0, t + 34.6 * k, w * k, t + 34.6 * k), fill=lo, width=3)
    return im


def rear_cover(k=4.0):
    """Sliding screen at the back of the carrier: bright sheet, two staggered rows of holes, two dimples."""
    im = Image.new("RGB", (round(150 * k), round(84 * k)), (196, 199, 201))
    d = ImageDraw.Draw(im)
    for i in range(17):
        for j in range(3):
            _spot(d, (12 + 7.8 * i + (3.9 if j % 2 else 0)) * k, (28 + 7 * j) * k, 2.3 * k, (34, 36, 38))
    for x, y in ((20, 14), (20, 62), (128, 14), (128, 62)):
        _spot(d, x * k, y * k, 5 * k, (150, 154, 157))
        _spot(d, x * k, y * k, 4 * k, (208, 211, 212))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(140, 144, 147), width=3)
    return im


def fan_label(name, k=6):
    im = Image.new("RGB", (round(42 * k),) * 2, COLOURS["fanhub"])
    d = ImageDraw.Draw(im)
    d.ellipse((1 * k, 1 * k, 41 * k, 41 * k), fill=(226, 228, 228))
    _t(im, name, 21 * k, 13 * k, 4.0, k, (40, 42, 48), spec=BOLD)
    _t(im, "DC BRUSHLESS", 21 * k, 21 * k, 2.2, k, (50, 56, 62))
    _t(im, "DC 12V", 21 * k, 26 * k, 2.2, k, (50, 56, 62))
    _t(im, "CE", 21 * k, 33 * k, 3.4, k, (40, 42, 48), spec=BOLD)
    return im


def can(ink, k=9):
    """Top of a surface-mount can with its coloured mark."""
    c = Image.new("RGB", (100, 100), COLOURS["can"])
    d = ImageDraw.Draw(c)
    d.chord((0, 0, 100, 100), 150, 290, fill=ink)
    _t(c, "330", 58, 52, 2.0, k, (70, 60, 90))
    _t(c, "16", 58, 74, 2.0, k, (70, 60, 90))
    return c


def atlas(a):
    at = art.Atlas(2560, 3200, (*COLOURS["steelgrey"], 255))
    rects, uv, queue = {}, {}, {}
    put = queue.__setitem__
    put("board", board())
    put("back", board(True))
    put("cardback", card_back())
    put("cardfront", card_front())
    put("cpucard", cpu_card())
    put("cageside", cage_side())
    put("rearcover", rear_cover())
    put("laser", laser_label())
    put("bezel", bezel())
    put("psu", psu_label())
    put("disk", disk_label())
    put("hot", hot())
    put("dimm", g4i.strip(140, 7.6, "dimm"))
    for n, w, kind, tint in (("pci", 128, "dimm", None), ("agp", 74, "agp", (104, 78, 62))):
        im = g4i.strip(w, 9.0, kind, 6 if n == "pci" else 7)
        if tint:
            im = Image.composite(
                Image.new("RGB", im.size, tint), im, im.convert("L").point(lambda v: 255 * (45 < v < 70))
            )
        put(n, im)
    put("ata", ata_top(20, 57.0, 9.0))
    put("tenpin", ata_top(5, 18.0, 9.0))
    put("socketgrid", grid(28, 11, 1.27, 8, (238, 228, 198), (202, 178, 126), 0.34))
    put("powertop", grid(12, 2, 4.2, 8, COLOURS["ivory"], (120, 108, 82), 1.5))
    put("fanlabel", fan_label("120 mm"))
    put("fanlabel2", fan_label("DELTA"))
    put("hex", holes(150, 64, 4.4, 7.4, 2.5, (170, 174, 177)))
    put("shelf", holes(150, 150, 3.2, 9.4, 2.5, (176, 180, 183)))
    put("slotholes", holes(88, 16, 5, 5.4, 1.9, (178, 182, 185)))
    put("speck", holes(70, 40, 4, 9.0, 2.9, (172, 176, 179)))
    put("tab", label(40, 13, 7, [("FOXCONN", 3, 4.6, 2.2, BOLD), ("ATA FLAT CABLE", 3, 9, 1.8)]))
    mag = chip(
        20,
        13,
        [("BI", 5, 3.6, 1.9), ("0238", 13, 3.6, 1.4), ("HS00-99540", 10, 8, 1.7)],
        bg=(46, 44, 48),
        ink=(214, 214, 212),
        dot=False,
    )
    put("mag", mag.rotate(-90, expand=True))
    put(
        "agere",
        chip(25, 25, [("agere", 12.5, 6.6, 3.2), ("SYSTEMS", 12.5, 10.6, 1.2)], bg=(56, 56, 60), ink=(176, 178, 182)),
    )
    put("phy", chip(12, 12, [("BROADCOM", 6, 4.4, 1.2)], bg=(52, 50, 58)))
    put("flash", chip(14, 10, [("AMD", 7, 4, 1.8), ("FLASH", 7, 7, 1.1)], bg=(40, 38, 40)))
    put("reg", chip(13.5, 10.6, [], bg=(38, 38, 40)))
    put(
        "cpu",
        chip(
            26,
            26,
            [("MPC7455", 13, 3.0, 1.8), ("PowerPC", 13, 23.2, 1.5)],
            bg=(120, 96, 80),
            ink=(226, 220, 208),
            dot=False,
        ),
    )
    put("l3", chip(20, 14, [("SRAM", 10, 5, 1.6), ("DDR", 10, 8.4, 1.3)]))
    put(
        "sdram",
        chip(
            18.4, 10.2, [("DDR SDRAM", 9.2, 4, 1.3), ("32M x 8", 9.2, 6.4, 1.1)], bg=(42, 41, 44), ink=(136, 134, 136)
        ),
    )
    put("rlabel", label(40, 9, 8, [("256 MB  PC2700U", 2, 2.8, 1.5, BOLD), ("DDR SDRAM DIMM", 2, 6.0, 1.3)]))
    put(
        "rage",
        chip(
            31,
            31,
            [("ATI", 15.5, 10, 4.4), ("RADEON", 15.5, 17, 2.6), ("9000 PRO", 15.5, 21.4, 2.0)],
            6,
            bg=(40, 40, 44),
            ink=(204, 204, 208),
        ),
    )

    def code(im, d, k):
        barcode(d, 15, 1.0, 24, 4.6, random.Random(4), k)
        _t(im, "CE", 7 * k, 3.6 * k, 4.0, k, (30, 30, 32), spec=BOLD)

    put("modem", label(42, 8, 8, [("56K V.92  DATA/FAX", 15, 7.0, 0.9)], extra=code))
    put("agerewhite", label(16, 11, 9, [("agere", 2, 3.4, 1.8), ("DELPHI", 2, 6.6, 1.2)]))
    put(
        "battery",
        chip(
            28,
            14,
            [("TADIRAN", 14, 4.6, 2.2), ("LITHIUM INORGANIC", 14, 7.6, 1.0), ("3.6 V  1/2 AA", 14, 10.4, 1.4)],
            bg=COLOURS["batt"],
            ink=(60, 24, 66),
            dot=False,
        ),
    )
    put("canteal", can((96, 170, 176)))
    put("canviolet", can((110, 50, 150)))
    put("candot", can((186, 82, 74)))
    rb = Image.new("RGB", (16, 240), COLOURS["ribbon"])
    dr = ImageDraw.Draw(rb)
    for i in range(80):
        dr.line((0, i * 3, 16, i * 3), fill=(52, 52, 55))
    put("ribbon", rb)
    for n, im in sorted(queue.items(), key=lambda q: -q[1].height):
        rects[n] = [at.add(im.convert("RGBA")), im.width / im.height]
    for n, c in COLOURS.items():
        r = at.add(Image.new("RGBA", (12, 12), (*c, 255)))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    print("[hq] g4hd inside atlas uses", at.y + at.shelf + at.pad, "of", at.im.height)
    at.im.convert("RGB").save(f"{a}/g4hd_inside.png")
    return {"inside": {"rects": rects, "uv": uv}}


__all__ = ["COLOURS", "SANS", "atlas"]
