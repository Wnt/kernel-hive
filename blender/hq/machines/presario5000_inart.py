"""Printed matter for the inside of the Presario 5000 tower, in one opaque atlas `pre_inside.png`: the system board, the
memory module, the tops of slots and chips, the supply's label and the stamped rails. Drawn from presario5000_layout.py.
Serial numbers, bar codes and dates of the photographed machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import presario5000_layout as lay
from machines.ibm5160_open_art import mix, pack, tracks, words

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

K = 4.8  # pixels a millimetre on the board
MASK, COPPER, SILK = (40, 84, 50), (92, 134, 82), (206, 214, 200)
COLOURS = {
    **PATCHES, "pcbg": (74, 106, 66), "cream": (218, 200, 160), "tan": (186, 150, 104), "nylon": (222, 220, 208), "slot": (58, 50, 46), "agp": (84, 58, 44), "chipres": (34, 34, 36),
    "chipcap": (176, 146, 112), "chiparr": (52, 50, 52), "tin": (196, 198, 194), "sink": (52, 48, 46), "alu": (150, 150, 146), "alulit": (206, 206, 200), "core": (206, 158, 40),
    "clip": (18, 122, 118), "orange": (216, 104, 34), "wred": (186, 38, 32), "wblack": (28, 28, 30), "wyellow": (218, 184, 44), "wwhite": (212, 208, 196), "wgrey": (128, 128, 128),
    "wblue": (42, 76, 156), "wbrown": (112, 74, 48), "steel2": (174, 178, 176), "drive": (168, 172, 170), "cast": (146, 148, 146), "plastic": (214, 212, 202), "fan": (38, 37, 37),
    "fanlit": (58, 56, 55), "pushpin": (232, 154, 28), "cells": (190, 190, 184), "zinc": (166, 170, 168), "pull": (44, 96, 168), "sub": (40, 72, 54), "spreader": (184, 186, 184),
    "dimmg": (26, 92, 58), "teal": (30, 130, 150), "magenta": (170, 44, 108), "shadow": (20, 21, 22), "stripe": (168, 60, 56),
}  # fmt: skip


def leads(d, a, b, u, v, sides, pitch=1.0):
    """Tinned legs of a chip as lines on the board."""
    k = K
    for along in sides:
        n = int((u if along == "a" else v) / pitch) - 1
        for i in range(n):
            o = (i - (n - 1) / 2) * pitch
            for s in (-1, 1):
                if along == "a":
                    p, q = (a + o, b + s * v / 2), (a + o, b + s * (v / 2 + 1.7))
                else:
                    p, q = (a + s * u / 2, b + o), (a + s * (u / 2 + 1.7), b + o)
                d.line((p[0] * k, (lay.H - p[1]) * k, q[0] * k, (lay.H - q[1]) * k), fill=(190, 192, 186), width=3)


def pins():
    """Through-hole joints of the slots and headers."""
    out = []
    for b in (*lay.PCI, lay.AGP):
        a0, a1 = lay.PCI_A if b != lay.AGP else lay.AGP_A
        for i in range(int((a1 - a0) / 2.54)):
            out += [(a0 + 1.5 + 2.54 * i, b - 2.5), (a0 + 1.5 + 2.54 * i, b + 2.5)]
    for a in lay.DIMMS:
        for i in range(52):
            out += [(a + s, lay.DIMM_B[0] + 5 + 2.54 * i) for s in (-2.4, 2.4)]
    for (a, b), n in ((lay.IDE[0], 20), (lay.IDE[1], 20), (lay.FDD, 17), (lay.FRONT, 8)):
        for i in range(n):
            out += [(a + s, b + (i - (n - 1) / 2) * 2.54) for s in (-1.27, 1.27)]
    for i in range(10):
        out += [(lay.ATX[0] + s, lay.ATX[1] + (i - 4.5) * 4.2) for s in (-2.75, 2.75)]
    out += [(a + s, b) for a, b, *_ in lay.CANS for s in (-1.8, 1.8)]
    out += [
        (lay.FAN[0] + 1.27 * (i - 9.5) * 1.6, lay.FAN[1] + 1.27 * (j - 9.5) * 1.6) for i in range(20) for j in range(20)
    ]
    return out


def board(back=False):
    k, w, h = K, lay.W, lay.H
    base = mix(MASK, (24, 64, 38), 0.35) if back else MASK
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(5320 + back)
    joints = pins()
    # broad copper areas, lighter where the ground plane lies under the mask
    for _ in range(26):
        a, b, u, v = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(12, 50), rng.uniform(8, 32)
        d.rectangle(
            [(a - u / 2) * k, (h - b - v / 2) * k, (a + u / 2) * k, (h - b + v / 2) * k],
            fill=mix(base, COPPER, rng.uniform(0.1, 0.34)),
        )
    more = [(rng.uniform(4, w - 4), rng.uniform(4, h - 4)) for _ in range(500)]
    tracks(d, rng, joints + more, w, h, k, base, COPPER, 620)
    if not back:
        for i in range(46):  # the memory bus: from the controller to the three memory slots, fanned out
            b0, b1 = lay.SINK[1] - 20 + i * 0.9, 92 + i * 2.7
            pts = [
                (lay.SINK[0] + 20, b0),
                (lay.SINK[0] + 26, b0),
                (lay.SINK[0] + 26 + min(24, abs(b1 - b0) * 0.6), b1),
                (180, b1),
            ]
            d.line([(x * k, (h - y) * k) for x, y in pts], fill=mix(base, COPPER, 0.85), width=2)
        for i in range(34):
            b = lay.AGP + 8 + i * 0.55
            d.line([(70 * k, (h - b) * k), (134 * k, (h - b) * k)], fill=mix(base, COPPER, 0.7), width=2)
    for _ in range(1500):
        x, y = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(150, 160, 142))
    r = 0.62 if back else 0.75
    for a, b in joints:
        x, y = a * k, (h - b) * k
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=(192, 196, 190))
    for a, b in lay.SCREWS:
        x, y = a * k, (h - b) * k
        d.ellipse((x - 4.2 * k, y - 4.2 * k, x + 4.2 * k, y + 4.2 * k), fill=(188, 190, 182))
        d.ellipse((x - 1.9 * k, y - 1.9 * k, x + 1.9 * k, y + 1.9 * k), fill=(24, 24, 24))
    if back:
        return im.transpose(Image.FLIP_LEFT_RIGHT)

    def frame(a, b, u, v, wide=2):
        d.rectangle(
            [(a - u / 2) * k, (h - b - v / 2) * k, (a + u / 2) * k, (h - b + v / 2) * k], outline=SILK, width=wide
        )

    for a, b, u, v, _t, sides, _s in lay.CHIPS:
        frame(a, b, u + 5, v + 5)
        leads(d, a, b, u, v, sides)
    for a, b, u, v in lay.EMPTY:
        frame(a, b, u + 5, v + 5)
        leads(d, a, b, u, v, "ab", 1.27)
    s = lay.SOUTH
    frame(s[0], s[1], s[2] + 3, s[2] + 3)
    for a, b, dia, kind in lay.ROUND:
        x, y, q = a * k, (h - b) * k, dia / 2 * k
        if kind == "mark":
            d.pieslice((x - q, y - q, x + q, y + q), 180, 360, fill=SILK)
        d.ellipse((x - q, y - q, x + q, y + q), outline=SILK, width=3)
        if kind != "mark":
            d.pieslice(
                (x - q, y - q, x + q, y + q), 90, 270, fill=mix(SILK, base, 0.25) if kind == "cap" else (22, 26, 24)
            )
        for t in (-1, 1):
            d.ellipse((x + t * q * 0.4 - 5, y - 5, x + t * q * 0.4 + 5, y + 5), fill=(200, 202, 196))
    for a, b, dia, _h in lay.CANS:
        x, y, q = a * k, (h - b) * k, (dia / 2 + 0.7) * k
        d.ellipse((x - q, y - q, x + q, y + q), outline=SILK, width=2)
    for a, b, turn, _kind in lay.small():
        u, v = (1.0, 2.6) if turn else (2.6, 1.0)
        d.rectangle(
            [(a - u / 2 - 0.3) * k, (h - b - v / 2 - 0.3) * k, (a + u / 2 + 0.3) * k, (h - b + v / 2 + 0.3) * k],
            outline=mix(base, SILK, 0.75),
        )
    n = 0
    for a, b, turn, kind in lay.small():
        n += 1
        if n % 3 == 0:
            words(
                im,
                k,
                h,
                a + (2.2 if turn else 0),
                b + (0 if turn else 1.7),
                f"{'R' if kind == 'chipres' else 'C'}{100 + n}",
                0.95,
                turn=90 if turn else 0,
            )
    for a, b, text, mm, turn in lay.WORDS:
        words(im, k, h, a, b, text, mm, turn=turn)
    for a, b, u, v in lay.LABELS:
        d.rectangle([(a - u / 2) * k, (h - b - v / 2) * k, (a + u / 2) * k, (h - b + v / 2) * k], fill=(226, 226, 218))
    return im


def slot(length, wide, body, inner, gold, key=(), pitch=1.27, k=8):
    """Top of an edge connector: the dark gap, two rows of springs, the keys that divide it (mm from its left end)."""
    im = Image.new("RGB", (round(length * k), round(wide * k)), body)
    d, h = ImageDraw.Draw(im), wide * k
    d.rectangle((2.0 * k, h * 0.33, (length - 2.0) * k, h * 0.67), fill=inner)
    for i in range(int((length - 6) / pitch)):
        x = (3.2 + i * pitch) * k
        for y in (0.2, 0.68):
            d.rectangle((x - 0.32 * k, h * y, x + 0.32 * k, h * (y + 0.13)), fill=gold)
    for x in key:
        d.rectangle(((x - 1.1) * k, 0, (x + 1.1) * k, h), fill=body)
    return im


def module(back=False, w=133.35, h=34.9, k=8):
    """168-pin memory module: contacts with both notches; the chips stand on it as boxes."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (26, 92, 58))
    d, rng = ImageDraw.Draw(im), random.Random(168)
    spots = [(rng.uniform(4, w - 4), rng.uniform(6, h - 3)) for _ in range(160)]
    tracks(d, rng, spots, w, h, k, (26, 92, 58), (54, 130, 84), 150)
    for i in range(84):
        x = 3.0 + i * 1.27 + (0.8 if i >= 10 else 0) + (17.5 if i >= 40 else 9.0 if i >= 10 else 0)
        x = 3.0 + (i + (1 if i >= 10 else 0) + (1 if i >= 40 else 0)) * (w - 7.3) / 86
        d.rectangle(((x - 0.45) * k, (h - 3.4) * k, (x + 0.45) * k, h * k), fill=(204, 168, 88))
    for i in range(8):  # rows of legs of the eight chips
        a = 10.6 + i * 16.0
        for j in range(9):
            y = 8.5 + j * 1.6
            d.line(((a - 6.6) * k, y * k, (a + 6.6) * k, y * k), fill=(188, 190, 184), width=3)
    for _ in range(40):
        x, y = rng.uniform(5, w - 5) * k, 26.5 * k
        d.rectangle((x - 6, y - 4, x + 6, y + 4), fill=(170, 140, 106))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def supply(w=104, h=76, k=9):
    """Blue label of the 250 W supply. Its bar code strip and serial number are left out."""
    from machines import deskproen_art as mv

    im = Image.new("RGB", (w * k, h * k), (38, 78, 214))
    d, ink = ImageDraw.Draw(im), (14, 20, 40)

    def put(x, y, s, mm, bold=False, anchor="la"):
        d.text(
            (x * k, y * k), s, font=art.font("Nimbus Sans" + (":bold" if bold else ""), mm * k), fill=ink, anchor=anchor
        )

    logo = mv.logo_mask(36 * k)
    im.paste(Image.new("RGB", logo.size, ink), (round(3.5 * k), round(4 * k)), logo.convert("L"))
    put(42, 4, "CE", 6.0, True)
    put(5, 13.0, "Product of China", 3.0)
    put(5, 18.0, "Series PDP116P", 3.0)
    put(54, 7.4, "Part NO.  243890-001", 2.8)
    put(54, 12.0, "Replace with Compaq Spare NO.  244166-001", 2.3)
    x0, y0 = 42.0, 16.4
    d.rectangle((x0 * k, y0 * k, (w - 2.4) * k, (h - 3) * k), outline=ink, width=4)

    def tri(x, y, s, sign="!"):
        p = [(x * k, (y + s) * k), ((x + s * 1.1) * k, (y + s) * k), ((x + s * 0.55) * k, y * k)]
        d.polygon(p, outline=ink, width=3)
        if sign:
            put(x + s * 0.55, y + s * 0.62, sign, s * 0.6, True, "mm")

    tri(66, 18.4, 10, None)
    d.polygon(
        [
            (q * k, z * k)
            for q, z in (
                (71.4, 20.8),
                (70.2, 24.8),
                (71.5, 24.5),
                (70.9, 27.6),
                (72.9, 23.6),
                (71.6, 23.9),
                (72.5, 20.8),
            )
        ],
        fill=ink,
    )
    rows = [("WARNING!", "HAZARDOUS AREA", "Do not remove this cover. No serviceable components inside."), ("ATTENTION!", "ZONE DANGEREUSE", "Ne retirez pas ce couvercle sous aucun pretexte."),
            ("VORSICHT!", "GEFAHR ZONE", "Diese Abdeckung auf keinen Fall abnehmen."), ("ATTENZIONE!", "ZONA PERICOLOSA", "Non rimuovere questa copertura."),
            ("PRECAUCION!", "AREA PELIGROSA", "No debe quitarse la tapa bajo ninguna circunstancia.")]  # fmt: skip
    for i, (a, b, c) in enumerate(rows):
        y = 30.0 + i * 8.6
        tri(x0 + 2, y, 5.2)
        put(x0 + 10, y - 0.2, a, 2.5)
        put(w - 4.4, y - 0.2, b, 2.5, False, "ra")
        put(x0 + 10, y + 3.0, c, 1.75)
    put(9, 26.0, "c", 3.0, True)
    for x in (12.0, 27.0):  # the approval marks, in outline
        t = art.text("R", "Nimbus Sans:bold", 7.4 * k, ink, 0).transpose(Image.FLIP_LEFT_RIGHT)
        im.paste(t, (round(x * k), round(24.6 * k)), t)
        put(x + 5.0, 23.0, "U", 7.4, True)
    d.ellipse((6 * k, 36 * k, 14 * k, 44 * k), outline=ink, width=4)
    put(10, 40.1, "N", 5.4, False, "mm")
    d.polygon([(24 * k, 44 * k), (34 * k, 44 * k), (29 * k, 36 * k)], outline=ink, width=8)
    d.line((0, 48 * k, x0 * k, 48 * k), fill=ink, width=4)
    for i, s in enumerate(("INPUT/ENTRADA", "100-240VAC, 3.6A", "50-60HZ", "OUTPUT/SAIDA/SALIDA", "250W MAX")):
        put(21, 51 + 4.6 * i, s, 2.7, False, "ma")
    return im


def drive_label(w=70, h=44, k=8):
    im = Image.new("RGB", (w * k, h * k), (228, 228, 222))
    d, ink = ImageDraw.Draw(im), (40, 42, 46)
    d.text((4 * k, 4 * k), "HARD DISK DRIVE", font=art.font("Nimbus Sans:bold", 4.4 * k), fill=ink)
    for i, s in enumerate(("3.5 inch, Ultra ATA", "+5V  +12V", "Do not cover the breather hole", "Handle with care")):
        d.text((4 * k, (13 + 6 * i) * k), s, font=art.font("Nimbus Sans", 2.8 * k), fill=ink)
    d.rectangle((k, k, (w - 1) * k, (h - 1) * k), outline=ink, width=3)
    return im


def disk_board(w=100, h=92, k=6):
    im = Image.new("RGB", (w * k, h * k), (24, 74, 58))
    d, rng = ImageDraw.Draw(im), random.Random(35)
    tracks(
        d,
        rng,
        [(rng.uniform(3, w - 3), rng.uniform(3, h - 3)) for _ in range(300)],
        w,
        h,
        k,
        (24, 74, 58),
        (54, 122, 92),
        320,
    )
    for a, b, s in ((30, 40, 20), (66, 58, 16), (68, 26, 13)):
        d.rectangle(
            ((a - s / 2) * k, (b - s / 2) * k, (a + s / 2) * k, (b + s / 2) * k),
            fill=(36, 36, 38),
            outline=(180, 182, 176),
            width=4,
        )
    return im


def rail(length, wide, k=5, every=24.6):
    """Zinc strip with stamped tongues and a few keyhole slots, as round the open side."""
    im = Image.new("RGB", (round(length * k), round(wide * k)), (176, 181, 180))
    d, rng = ImageDraw.Draw(im), random.Random(int(length))
    for _ in range(int(length * 3)):
        x, y = rng.uniform(0, im.width), rng.uniform(0, im.height)
        v = rng.randint(-7, 7)
        d.ellipse((x - 7, y - 5, x + 7, y + 5), fill=(176 + v, 181 + v, 180 + v))
    n = int(length / every)
    for i in range(n):
        x, y = (i + 0.5) * length / n * k, im.height / 2
        a, b = 6.4 * k, 0.27 * wide * k
        if i % 4 == 1:  # slot for a hook of the panel
            d.polygon(
                [
                    (x - a, y - b * 0.7),
                    (x + a, y - b * 0.7),
                    (x + a, y + b * 0.1),
                    (x + a * 0.2, y + b * 0.1),
                    (x, y + b * 0.7),
                    (x - a, y + b * 0.7),
                ],
                fill=(20, 21, 22),
            )
        else:
            d.rounded_rectangle((x - a, y - b, x + a, y + b), radius=int(b * 0.6), fill=(40, 41, 42))
            d.rounded_rectangle(
                (x - a - 2, y - b * 0.6, x + a * 0.86, y + b * 0.6), radius=int(b * 0.5), fill=(196, 200, 198)
            )
            d.ellipse((x + a * 0.5 - 4, y - 4, x + a * 0.5 + 4, y + 4), fill=(226, 228, 226))
    return im


def holes(w, h, k=5, pitch=7.0, r=2.1):
    im = Image.new("RGB", (round(w * k), round(h * k)), (168, 172, 170))
    d, y, odd = ImageDraw.Draw(im), pitch / 2, 0
    while y < h - 1:
        x = pitch / 2 + odd * pitch / 2
        while x < w - 1:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(16, 17, 18))
            x += pitch
        y, odd = y + pitch * 0.87, 1 - odd
    return im


def ribbon(n=40, bg=(150, 150, 148)):
    im = Image.new("RGB", (16, n * 8), bg)
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 16, i * 8), fill=(122, 122, 122), width=2)
        d.line((0, i * 8 + 4, 16, i * 8 + 4), fill=(170, 170, 168), width=2)
    d.rectangle((0, 0, 16, 9), fill=(168, 70, 66))
    return im


def chip(u, v, text="", k=12):
    im = Image.new("RGB", (round(u * k), round(v * k)), (46, 44, 44))
    d = ImageDraw.Draw(im)
    d.ellipse((1.0 * k, (v - 2.2) * k, 2.2 * k, (v - 1.0) * k), fill=(30, 29, 29))
    if text:
        t = art.text(text, "Helvetica:bold", 0.26 * v * k, (168, 168, 164), 1)
        im.paste(t, (round(im.width / 2 - t.width / 2), round(im.height * 0.3 - t.height / 2)), t)
    return im


def cpu_top(k=14, s=31.0):
    im = Image.new("RGB", (round(s * k), round(s * k)), (184, 186, 184))
    for i, (t, mm) in enumerate((("INTEL", 3.4), ("PENTIUM 4", 3.0))):
        w = art.text(t, "Helvetica", mm * k, (112, 114, 114), 1)
        im.paste(w, (round(im.width / 2 - w.width / 2), round((8 + 6 * i) * k)), w)
    return im


def cpu_pins(k=8, s=35.0):
    im = Image.new("RGB", (round(s * k), round(s * k)), (58, 96, 70))
    d = ImageDraw.Draw(im)
    for i in range(26):
        for j in range(26):
            if 7 < i < 18 and 7 < j < 18:
                continue
            x, y = (1.6 + i * 1.27) * k, (1.6 + j * 1.27) * k
            d.ellipse((x - 2.6, y - 2.6, x + 2.6, y + 2.6), fill=(206, 176, 104))
    return im


def socket(k=8, s=39.0):
    im = Image.new("RGB", (round(s * k), round(s * k)), (222, 214, 190))
    d = ImageDraw.Draw(im)
    for i in range(26):
        for j in range(26):
            if 7 < i < 18 and 7 < j < 18:
                continue
            x, y = (3.6 + i * 1.27) * k, (3.6 + j * 1.27) * k
            d.ellipse((x - 2.4, y - 2.4, x + 2.4, y + 2.4), fill=(50, 46, 40))
    d.rectangle((13.6 * k, 13.6 * k, 25.4 * k, 25.4 * k), fill=(60, 92, 66))
    return im


def video_card(back, w=150.0, h=84.0, k=6):
    """Graphics card. No photo of its faces: a plain board, ESTIMATE."""
    base = (30, 92, 62)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(70 + back)
    spots = [(rng.uniform(4, w - 4), rng.uniform(12, h - 4)) for _ in range(300)]
    tracks(d, rng, spots, w, h, k, base, (64, 136, 92), 330)
    for x, y in spots[::2]:
        d.ellipse((x * k - 3, (h - y) * k - 3, x * k + 3, (h - y) * k + 3), fill=(178, 182, 174))
    for i in range(60):
        x = 47.0 + i * 1.27
        if 47 <= i + 1 <= 49:
            continue
        d.rectangle(((x - 0.45) * k, (h - 7.5) * k, (x + 0.45) * k, h * k), fill=(204, 168, 88))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def artwork(a):
    pics = {"pres": board(), "pres_b": board(True), "dimm": module(), "dimm_b": module(True), "psu": supply(), "hdlabel": drive_label(), "hdboard": disk_board(),
            "pci": slot(84.8, 8.4, (218, 200, 160), (60, 50, 40), (150, 122, 70), (62.5,)), "agp": slot(73.5, 8.4, (84, 58, 44), (20, 15, 13), (150, 120, 70), (43.0,), 1.0),
            "dimmslot": slot(lay.DIMM_B[1] - lay.DIMM_B[0], 6.8, (58, 50, 46), (18, 16, 15), (132, 116, 84), (17.5, 57.5)), "riser": slot(78.5, 9.0, (40, 37, 37), (12, 12, 12), (150, 140, 118)),
            "rail_long": rail(330, 12.5), "rail_rear": rail(326, 11, every=24), "holes": holes(98, 132), "vents": holes(60, 60, pitch=5, r=1.4), "ribbon": ribbon(), "cputop": cpu_top(),
            "cpupins": cpu_pins(), "socket": socket(), "video": video_card(False), "video_b": video_card(True)}  # fmt: skip
    for i, (_a, _b, u, v, _h, _s, text) in enumerate(lay.CHIPS):
        pics[f"chip{i}"] = chip(u, v, text)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 4096
    at, used = pack(pics, w, h)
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
    im.save(f"{a}/pre_inside.png")
    print("[hq] pre_inside used", used)
    return {"pin": {"rects": rects, "patch": patch}}
