"""Printed matter of what the Sun Ultra 80 and the Sun Blade 1000 share inside (ultra80_frame.py): colours, perforated sheets,
drive faces, labels. `pictures()` goes into each machine's own atlas together with `COLOURS`. No serial numbers, no dates."""

import math
import random

import art
from bits import PATCHES

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = ImageDraw = ImageFilter = None

ZINC = (160, 169, 171)
PURPLE = (90, 85, 148)
# fmt: off
COLOURS = {**PATCHES, "chip": (38, 39, 41), "zinc": ZINC, "zincdark": (112, 119, 122), "zinclight": (186, 194, 196), "steel": (164, 167, 168), "purple": PURPLE, "purpledark": (66, 62, 114),
           "purplelight": (112, 107, 172), "foam": (62, 55, 44), "fan": (43, 42, 40), "fanlight": (62, 61, 58), "grille": (18, 18, 19), "lid": (180, 187, 186), "ivory": (222, 214, 184),
           "nylon": (226, 226, 218), "cast": (142, 146, 148), "hdblack": (32, 33, 36), "sink": (34, 33, 38), "pcbg": (22, 76, 60), "pcbd": (30, 38, 34), "green": (44, 186, 84), "cream": (216, 217, 200), "putty": (195, 203, 197),
           "wred": (196, 34, 48), "wblue": (32, 66, 158), "wblack": (28, 28, 30), "worange": (222, 96, 36), "wbrown": (112, 66, 42), "wwhite": (222, 220, 212), "wgrey": (140, 142, 146), "wyellow": (214, 190, 50),
           "gold": (196, 166, 92), "copper": (172, 110, 66), "alu": (172, 176, 178), "aludark": (118, 122, 125), "clear": (150, 156, 158)}
# fmt: on


def canvas(w, h, k, col):
    im = Image.new("RGB", (round(w * k), round(h * k)), col)
    return im, ImageDraw.Draw(im)


def say(d, x, y, s, mm, ink, k, anchor="mm", bold=True):
    d.text(
        (x * k, y * k),
        s,
        font=art.font("Helvetica Neue:style=Bold" if bold else "Helvetica Neue", max(6, mm * 1.36 * k)),
        fill=ink,
        anchor=anchor,
    )


def honeycomb(w, h, k=5, pitch=6.1, hole=4.6, metal=ZINC, border=3.0):
    """Sheet steel with rows of round holes, each row half a pitch aside."""
    s = 2
    im, d = canvas(w, h, k * s, metal)
    y, odd = border + hole / 2, 0
    while y < h - border - hole / 2:
        x = border + hole / 2 + odd * pitch / 2
        while x < w - border - hole / 2:
            for r, c in ((hole / 2 + 0.25, tuple(q + 22 for q in metal)), (hole / 2, (24, 25, 26))):
                d.ellipse([(x - r) * k * s, (y - r) * k * s, (x + r) * k * s, (y + r) * k * s], fill=c)
            x += pitch
        y, odd = y + pitch * 0.866, 1 - odd
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def bars(d, x, y, w, h, k, seed):
    r, q = random.Random(seed), x
    while q < x + w - 0.6:
        b = r.choice((0.25, 0.25, 0.5))
        d.rectangle([q * k, y * k, (q + b) * k, (y + h) * k], fill=(46, 46, 48))
        q += b + r.choice((0.3, 0.3, 0.55))


def disk_face(k=11):
    """Front of a disk carrier, 111 x 29 mm: bright handle with a paper label, dark latch, Sun's mark in relief at its foot."""
    w, h = 111.0, 29.0
    im, d = canvas(w, h, k, (112, 113, 108))
    d.rectangle([0, 0, 18 * k, h * k], fill=(78, 79, 78))
    cx, cy = 9.0, h / 2
    for i in (-1, 1):  # the diamond as four small ones
        for j in (-1, 1):
            x, y = cx + (i + j) * 2.6, cy + (i - j) * 2.6
            d.polygon(
                [(x * k, (y - 2.3) * k), ((x + 2.3) * k, y * k), (x * k, (y + 2.3) * k), ((x - 2.3) * k, y * k)],
                fill=(56, 57, 57),
            )
    d.rectangle([16 * k, 0, 82 * k, 5.4 * k], fill=(150, 151, 146))
    d.rectangle([16 * k, 23.6 * k, 82 * k, h * k], fill=(150, 151, 146))
    d.rounded_rectangle([19.5 * k, 6 * k, 80.5 * k, 23 * k], 2 * k, fill=(226, 230, 236))
    bars(d, 25, 8, 49, 4.2, k, 3)
    bars(d, 25, 16, 29, 4.2, k, 8)
    say(d, 25, 14.2, "540-4177", 1.7, (60, 60, 64), k, "lm")
    say(d, 60, 18.2, "18 GB", 2.2, (60, 60, 64), k, "lm")
    d.rectangle([82 * k, 0, w * k, h * k], fill=(66, 64, 74))
    d.rounded_rectangle([82 * k, 6 * k, 98 * k, 23 * k], 7 * k, fill=(46, 45, 54))
    d.rounded_rectangle([84 * k, 8 * k, 96 * k, 21 * k], 6 * k, fill=(78, 76, 88))
    d.line([(103 * k, 12.5 * k), (105 * k, 14.5 * k), (103 * k, 16.5 * k)], fill=(140, 140, 150), width=round(0.4 * k))
    return im


def disk_label(k=6):
    w, h = 74.0, 52.0
    im, d = canvas(w, h, k, (196, 200, 202))
    say(d, 4, 8, "HARD DISK DRIVE", 3.2, (40, 42, 46), k, "lm")
    for i, s in enumerate(("18 GB   10000 RPM", "UltraSCSI   SCA-2", "+5V  +12V")):
        say(d, 4, 17 + 7 * i, s, 2.4, (50, 52, 56), k, "lm", False)
    bars(d, 4, 40, 52, 7, k, 21)
    return im


def cd_face(k=9):
    """Front of the 32x CD-ROM drive: tray, volume wheel, headphone socket, lamp and the eject key."""
    w, h = 146.0, 41.4
    im, d = canvas(w, h, k, (205, 208, 198))
    d.rounded_rectangle([8 * k, 7 * k, 138 * k, 22 * k], 1.2 * k, outline=(120, 122, 118), width=round(0.45 * k))
    d.line([(8 * k, 9 * k), (138 * k, 9 * k)], fill=(226, 228, 220), width=round(0.4 * k))
    say(d, 118, 18.5, "COMPACT", 1.7, (110, 112, 112), k)
    say(d, 118, 14.4, "disc", 4.2, (110, 112, 112), k)
    d.ellipse([12 * k, 29 * k, 17 * k, 34 * k], fill=(40, 40, 42))
    d.ellipse([13.2 * k, 30.2 * k, 15.8 * k, 32.8 * k], fill=(12, 12, 13))
    d.rounded_rectangle([24 * k, 30 * k, 36 * k, 33.4 * k], 0.6 * k, fill=(54, 55, 56))
    d.rectangle([98 * k, 31 * k, 102 * k, 32.6 * k], fill=(120, 150, 70))
    d.rounded_rectangle([118 * k, 28.6 * k, 134 * k, 34.4 * k], 0.8 * k, outline=(118, 120, 116), width=round(0.4 * k))
    d.polygon([(126 * k, 29.8 * k), (128 * k, 31.8 * k), (124 * k, 31.8 * k)], fill=(100, 102, 100))
    d.rectangle([124 * k, 32.4 * k, 128 * k, 33 * k], fill=(100, 102, 100))
    return im


def floppy_face(k=9):
    w, h = 101.6, 25.4
    im, d = canvas(w, h, k, (205, 208, 198))
    d.rounded_rectangle([4 * k, 6.4 * k, 97.6 * k, 12.4 * k], 0.8 * k, fill=(172, 176, 168))
    d.rectangle([5 * k, 8.4 * k, 96.6 * k, 10.4 * k], fill=(18, 18, 19))
    d.polygon(
        [(38 * k, 4.6 * k), (64 * k, 4.6 * k), (60 * k, 15 * k), (42 * k, 15 * k)],
        outline=(130, 132, 126),
        width=round(0.4 * k),
    )
    d.rectangle([5 * k, 8.4 * k, 96.6 * k, 10.4 * k], fill=(18, 18, 19))
    d.rounded_rectangle([80 * k, 16.4 * k, 92 * k, 21.4 * k], 0.6 * k, outline=(120, 122, 116), width=round(0.45 * k))
    d.rectangle([9 * k, 18 * k, 12.4 * k, 19.6 * k], fill=(120, 150, 70))
    return im


def drive_rear(k=7):
    """Rear of the CD drive: audio pins, address jumpers, 50-way SCSI, power."""
    w, h = 146.0, 41.4
    im, d = canvas(w, h, k, (168, 173, 172))
    d.rectangle([8 * k, 22 * k, 138 * k, 36 * k], fill=(120, 124, 124))
    d.rectangle([46 * k, 23.6 * k, 113 * k, 33 * k], fill=(24, 24, 26))
    for i in range(25):
        for y in (27, 29.6):
            d.rectangle([(49 + 2.54 * i) * k, y * k, (49.8 + 2.54 * i) * k, (y + 0.8) * k], fill=(190, 160, 90))
    d.rectangle([116 * k, 23.6 * k, 137 * k, 33.6 * k], fill=(214, 212, 200))
    for i in range(4):
        d.ellipse([(118.4 + 4.6 * i) * k, 26.6 * k, (121.6 + 4.6 * i) * k, 29.8 * k], fill=(40, 40, 40))
    for i in range(7):
        d.rectangle([(26 + 2.54 * i) * k, 27 * k, (27 + 2.54 * i) * k, 31 * k], fill=(190, 160, 90))
    return im


def psu_front(w, h, k=4):
    """Front end of supply 300-1357 from its photo: outlet of the leads at the top, two fans behind their grilles below it."""
    im, d = canvas(w, h, k, ZINC)
    for cy in (h * 0.42, h * 0.74):
        cx, r = w / 2, 40
        d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=(26, 26, 27))
        d.ellipse([(cx - 17) * k, (cy - 17) * k, (cx + 17) * k, (cy + 17) * k], fill=(52, 52, 52))
        for i in range(7):
            a = math.radians(i * 360 / 7)
            d.line(
                [
                    ((cx + 17 * math.cos(a)) * k, (cy + 17 * math.sin(a)) * k),
                    ((cx + 38 * math.cos(a + 0.5)) * k, (cy + 38 * math.sin(a + 0.5)) * k),
                ],
                fill=(58, 58, 58),
                width=9 * k,
            )
        for r in (38, 31, 24, 17):
            d.ellipse(
                [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], outline=(196, 200, 200), width=round(1.5 * k)
            )
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line(
                [((cx + 8 * c) * k, (cy + 8 * s) * k), ((cx + 46 * c) * k, (cy + 46 * s) * k)],
                fill=(196, 200, 200),
                width=round(1.6 * k),
            )
    d.rounded_rectangle([22 * k, 5 * k, (w - 10) * k, 88 * k], 3 * k, fill=(20, 20, 21))
    for y in (26, 50, 72):  # tabs of the clear cover round the leads
        d.rectangle([(w - 9) * k, y * k, (w - 4) * k, (y + 8) * k], fill=(188, 194, 196))
    return im


def psu_label(k=8):
    """Rating label and part number label on top of the supply, from the photo. The serial number is left out."""
    w, h = 80.0, 62.0
    im, d = canvas(w, h, k, ZINC)
    for y0, y1 in ((0, 31), (33, 62)):
        d.rounded_rectangle([0, y0 * k, w * k, y1 * k], 1.4 * k, fill=(222, 224, 224))
    ink = (34, 36, 40)

    def put(x, y, t, mm=1.7, bold=False):
        say(d, x, y, t, mm, ink, k, "lm", bold)

    put(3, 3, "MODEL NUMBER : APS-112")
    put(45, 3, "MANUFACTURED IN JAPAN")
    put(45, 5.6, "BY SONY")
    put(3, 9.4, "INPUT  :  100-120 / 200-240V AC")
    put(14.5, 12, "9A / 4A    47-63Hz")
    put(3, 14.8, "OUTPUT :")
    for i, (v, c) in enumerate(
        (("+3.3VDC", "90A"), ("+5.0VDC", "70A"), ("+12VDC", "8A"), ("-12VDC", "0.4A"), ("5SBDC", "1.5A"))
    ):
        put(14.5, 14.8 + 2.6 * i, v)
        put(26, 14.8 + 2.6 * i, c)
    put(3, 28.6, "TOTAL MAX CONTINUOUS : 670W")
    put(46, 14, "c", 2.4, True)
    put(49, 13.4, "UR", 4.6, True)
    put(57.5, 14, "US", 2.4, True)
    put(68, 13.4, "CE", 5)
    put(46, 19.6, "LEVEL 5", 1.5)
    d.rectangle([46 * k, 22.6 * k, 62 * k, 29 * k], outline=ink, width=round(0.3 * k))
    put(47, 25.8, "TUV", 3, True)
    d.polygon([(64 * k, 29.4 * k), (76 * k, 29.4 * k), (70 * k, 18.6 * k)], fill=ink)
    d.line(
        [(71 * k, 22 * k), (69 * k, 25.2 * k), (71 * k, 25.2 * k), (69.4 * k, 28.4 * k)],
        fill=(222, 224, 224),
        width=round(0.6 * k),
    )
    bars(d, 5, 38, 38, 7, k, "300-1357")
    put(5, 48.4, "300-1357", 2.6)
    return im


def hub(k=9):
    """Sticker on the motor plate, side of the boards, read from the photo of the bare fan assembly. Its date code is left out."""
    w = 39.4
    im, d = canvas(w, w, k, COLOURS["fan"])
    d.ellipse([0.7 * k, 0.7 * k, (w - 0.7) * k, (w - 0.7) * k], fill=(214, 220, 52))
    d.chord([0.7 * k, 0.7 * k, (w - 0.7) * k, (w - 0.7) * k], 40, 140, fill=(228, 230, 226))
    for y, t, mm in (
        (11, "Silent Fan", 3.8),
        (15.4, "MODEL SCNDM12B4-904", 1.7),
        (18.2, "BRUSHLESS DC FAN BALL BEARING TYPE", 1.2),
        (21.6, "DC12V   0.5A   7W", 1.9),
        (25, "JAPAN SERVO CO.,LTD.", 1.8),
        (27.8, "MADE IN INDONESIA", 1.2),
    ):
        say(d, w / 2, y, t, mm, (34, 34, 36), k)
    return im


def ribbon(n=50):
    """SCSI cable in clear film: grey conductors, one edge blue, a bright streak along it."""
    im = Image.new("RGB", (16, n * 6), (142, 148, 150))
    d = ImageDraw.Draw(im)
    for i in range(n):
        v = 14 * math.sin(i * 0.31) + (34 if i % 17 in (5, 6) else 0)
        d.line((0, i * 6 + 3, 16, i * 6 + 3), fill=tuple(round(q + v) for q in (166, 172, 174)), width=3)
    d.rectangle((0, 0, 16, 7), fill=(60, 84, 150))
    return im


def backplane(w, h, k=3):
    """SCSI board behind the disks, seen from the disks' side; only its connectors are known."""
    im, d = canvas(w, h, k, COLOURS["pcbg"])
    r = random.Random(9)
    for _ in range(46):
        x, y = r.uniform(4, w - 30), r.uniform(4, h - 10)
        for j in range(r.choice((3, 5, 8))):
            d.line(
                [(x * k, (y + j) * k), ((x + 14) * k, (y + j) * k), ((x + 20) * k, (y + j + 6) * k)],
                fill=(34, 96, 76),
                width=2,
            )
    for _ in range(150):
        x, y = r.uniform(3, w - 3), r.uniform(3, h - 3)
        d.ellipse([(x - 0.5) * k, (y - 0.5) * k, (x + 0.5) * k, (y + 0.5) * k], fill=(150, 158, 140))
    return im


def pictures(perf_floor=(102, 140), perf_front=(182, 268), supply=(90, 401), plane=(130, 216)):
    return {
        "f_floor": honeycomb(*perf_floor), "f_front": honeycomb(*perf_front, 3.6, 6.4, 4.4), "f_disk": disk_face(), "f_disklabel": disk_label(), "f_cd": cd_face(), "f_fd": floppy_face(),
        "f_cdrear": drive_rear(), "f_psu": psu_front(*supply), "f_psulabel": psu_label(), "f_hub": hub(), "f_ribbon": ribbon(), "f_plane": backplane(*plane),
    }  # fmt: skip
