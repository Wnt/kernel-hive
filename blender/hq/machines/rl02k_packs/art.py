"""Prints of the RL02K-DC disk packs: the plate, bar and slide of the handle, and the paper label on the rim, written by hand."""

import math

import art
from art import Image

from machines.shared import handwritten as pen
from machines.pdp1.art import font, rgb
from machines.vt100.art import digital

SWATCH = {
    "pk_blue": "#1f98ac",
    "pk_deep": "#17788a",
    "pk_beige": "#cbc5b3",
    "pk_floor": "#aeada2",
    "pk_dark": "#26241f",
}
PLATE = (98.0, 52.0)  # picture of the blue plate, its far edge up; the pack's middle lies 79 mm below its lower edge
BAR = (88.0, 24.0)
LABEL = (212.0, 27.0)
NAMES = {"rt11": "RT-11 V5.3", "rsx11m": "RSX-11M V4.2", "rstse": "RSTS/E V9.6"}
W, H = 1024, 1024


def arc_text(im, s, radius, cap, k, ink, face, gap, broad=1.0, mid=0.0):
    """Capitals set round the pack's middle, feet towards it, `broad` times as wide as the face; `mid` mm along the arc from its middle."""
    f = font(face, cap * k / 0.7)
    wide = [f.getlength(c) * broad + gap * cap * k for c in s]
    run = mid * k - sum(wide) / 2
    for c, a in zip(s, wide, strict=True):
        turn = (run + a / 2) / (radius * k)
        run += a
        n = round(cap * k * 3)
        one = Image.new("L", (n, n), 0)
        art.ImageDraw.Draw(one).text((n / 2, n / 2), c, font=f, fill=255, anchor="mm")
        one = one.transform((n, n), Image.AFFINE, (1 / broad, 0, n / 2 * (1 - 1 / broad), 0, 1, 0), Image.BICUBIC)
        one = one.rotate(-math.degrees(turn), Image.BICUBIC)
        x = PLATE[0] / 2 * k + radius * k * math.sin(turn)
        y = (PLATE[1] + 79) * k - radius * k * math.cos(turn)
        im.paste(Image.new("RGB", (n, n), ink), (round(x - n / 2), round(y - n / 2)), one)


def plate(k):
    q = k * 2
    im = Image.new("RGB", (round(PLATE[0] * q), round(PLATE[1] * q)), rgb(SWATCH["pk_blue"]))
    ink = (190, 199, 190)
    arc_text(im, "DATA CARTRIDGE", 117.5, 5.3, q, ink, "BarlowSemi-Medium.ttf", 0.16, 1.2)
    arc_text(im, "RL02K-DC", 104.5, 8.6, q, ink, "BarlowSemi-Medium.ttf", 0.13, 1.25)
    arc_text(im, "PAT. PEND.", 96.5, 1.9, q, ink, "Barlow-Medium.ttf", 0.16, 1.1, 32.0)
    d = art.ImageDraw.Draw(im)
    r, y = 88.5 * q, (PLATE[1] + 79) * q
    d.ellipse((PLATE[0] / 2 * q - r, y - r, PLATE[0] / 2 * q + r, y + r), fill=rgb(SWATCH["pk_beige"]))
    return im.resize((round(PLATE[0] * k), round(PLATE[1] * k)), Image.LANCZOS)


def bar(k):
    """Beige bar with the maker's seven blocks raised in its own colour, and the red dot with the size in megabytes."""
    q = k * 2
    base = rgb(SWATCH["pk_beige"])
    im = Image.new("RGB", (round(BAR[0] * q), round(BAR[1] * q)), base)
    low, high = (tuple(round(c * f) for c in base) for f in (0.84, 1.08))
    mark = digital(round(16.6 * q), (255, 255, 255), (0, 0, 0)).convert("RGBA")
    mark = mark.resize((round(61 * q), mark.height), Image.LANCZOS)
    shape = Image.alpha_composite(Image.new("RGBA", mark.size, (0, 0, 0, 255)), mark).convert("L")
    x, y = round(12.0 * q), round(3.8 * q)
    for d, c in ((0.28, low), (-0.28, high), (0, base)):
        im.paste(Image.new("RGB", shape.size, c), (x + round(d * q), y + round(d * q)), shape)
    d = art.ImageDraw.Draw(im)
    x, y, r = 80.5 * q, 11.2 * q, 4.8 * q
    d.ellipse((x - r, y - r, x + r, y + r), fill=(196, 40, 34))
    d.text((x, y), "10", font=font("BarlowSemi-Medium.ttf", 4.6 * q / 0.7), fill=(236, 226, 214), anchor="mm")
    return im.resize((round(BAR[0] * k), round(BAR[1] * k)), Image.LANCZOS)


def label(s, k):
    q = k * 2
    im = Image.new("RGB", (round(LABEL[0] * q), round(LABEL[1] * q)), (226, 222, 208))
    cap = min(19.0, (LABEL[0] - 16) / pen.width(s))
    x = (LABEL[0] - pen.width(s) * cap) / 2
    pen.write(im, s, x * q, (LABEL[1] / 2 + cap / 2) * q, cap * q, (30, 30, 36), 2.7 * q, 5)
    return im.resize((round(LABEL[0] * k), round(LABEL[1] * k)), Image.LANCZOS)


def artwork(a):
    art.grain(a)
    sheet = Image.new("RGB", (W, H), rgb(SWATCH["pk_beige"]))
    out = {}

    def add(n, im, x, y):
        sheet.paste(im.resize((im.width + 4, im.height + 4)), (x - 2, y - 2))
        sheet.paste(im, (x, y))
        out[n] = ((x + 1) / W, 1 - (y + im.height - 1) / H, (x + im.width - 1) / W, 1 - (y + 1) / H)

    for i, (n, s) in enumerate(NAMES.items()):
        add(n, label(s, 4.7), 8, 8 + 184 * i)
    add("plate", plate(5.4), 8, 564)
    add("bar", bar(5.0), 552, 564)
    flat = {}
    for i, (n, c) in enumerate(SWATCH.items()):
        add(n, Image.new("RGB", (32, 32), rgb(c)), 560 + 48 * i, 720)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/rl02k_print.png")
    return out | {"swatch": flat}
