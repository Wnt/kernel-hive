"""Printed matter for the inside of the Gateway 2000 P5-133: both circuit boards, chip tops, labels, connector tops. One opaque
atlas, `gw_inside.png`, serves every small inner part. The boards are drawn from the places in gateway_layout.py; the tracks
between the pads are invented in the manner of the real ones. Labels are set anew; numbers and dates of single machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import gateway_layout as lay
from machines.gateway_labels import HEAVY, SANS, SILK, Draft, bios_label, disc_label, plain, power_label, stickers
from machines.ibm5160_open_art import mix, pack

Image, ImageDraw = art.Image, art.ImageDraw
PAD, VIA = (168, 176, 168), (112, 142, 116)
MAIN = {"base": (12, 82, 56), "pour": (42, 138, 78), "track": (36, 120, 74)}
ATI = {"base": (50, 88, 52), "pour": (108, 146, 78), "track": (84, 126, 72)}
COLOURS = {
    **PATCHES, "chip": (40, 40, 42), "board": (14, 84, 58), "edge": (84, 116, 72), "pci": (226, 212, 160), "simm": (222, 218, 200), "coast": (142, 100, 78), "zif": (224, 214, 194), "zif2": (206, 178, 140),
    "nylon": (228, 226, 212), "zinc": (166, 170, 170), "brassy": (196, 160, 88), "tant": (226, 160, 52), "maroon": (66, 36, 38), "ferrite": (92, 94, 98), "wred": (196, 32, 34), "wyellow": (222, 182, 30),
    "wblack": (26, 26, 28), "worange": (222, 104, 34), "wblue": (38, 98, 186), "wgreen": (30, 132, 66), "wwhite": (222, 222, 216), "wgrey": (146, 146, 148), "wviolet": (110, 72, 130), "ribbon": (192, 188, 182),
    "beige": (214, 208, 190), "beigedark": (176, 170, 152), "fan": (24, 24, 26), "blade": (34, 34, 37), "hole": (5, 5, 6), "cdtop": (176, 182, 182), "label": (226, 226, 220), "cone": (184, 176, 116), "sink": (22, 22, 24),
    "gilt": (204, 164, 80), "hub": (98, 176, 160), "steel": (190, 192, 190), "shadow": (70, 74, 76), "flash": (56, 56, 58), "osc": (176, 172, 160), "copper": (178, 110, 62), "floppy": (150, 154, 154),
}  # fmt: skip


def qfp_pads(p, a, h, w, t, nx, ny, colour):
    """Pads round a flat pack: nx along the upper and lower side, ny along the others."""
    px, py = (w - 1.6) / (nx - 1), (t - 1.6) / (ny - 1)
    for s in (-1, 1):
        for i in range(nx):
            p.rect(a + (i - (nx - 1) / 2) * px, h + s * (t / 2 + 1.1), px * 0.56, 1.9, colour)
        for i in range(ny):
            p.rect(a + s * (w / 2 + 1.1), h + (i - (ny - 1) / 2) * py, 1.9, py * 0.56, colour)


def soic_pads(p, a, h, wide, n, pitch, turn, colour):
    for x, y in lay.rows(a, h, n, pitch, wide + 2.0, turn):
        p.rect(x, y, *((1.9, pitch * 0.5) if turn else (pitch * 0.5, 1.9)), colour)


def field(p, rng, a0, h0, a1, h1, da, dh, way):
    """Rows of small resistors and capacitors; now and then a place is empty."""
    x = a0
    while x <= a1 + 0.01:
        y = h0
        while y <= h1 + 0.01:
            r, w, t = rng.random(), 1.9, 1.05
            if way == "v":
                w, t = t, w
            p.rect(x, y, w, t, PAD if r > 0.2 else VIA)
            if r > 0.2:
                body = (26, 26, 28) if r < 0.6 else (150, 112, 82) if r < 0.93 else (128, 66, 48)
                p.rect(x, y, *((w * 0.52, t) if way == "h" else (w, t * 0.52)), body)
            y += dh
        x += da


def lines(p, rng, pins, n, base, track, reach=70.0):
    """Tracks in bundles: along, 45 degrees, across."""
    for _ in range(n):
        x0, y0 = rng.choice(pins)
        near = [q for q in rng.sample(pins, min(80, len(pins))) if 5 < abs(q[0] - x0) + abs(q[1] - y0) < reach]
        if not near:
            continue
        x1, y1 = rng.choice(near)
        tint, flat = mix(base, track, rng.uniform(0.35, 1)), rng.random() < 0.55
        sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
        c = min(abs(x1 - x0), abs(y1 - y0))
        for i in range(rng.choice((2, 4, 6, 8, 10, 14))):
            o = i * 0.62
            pts = (
                [(x0, y0 + o), (x1 - sx * c, y0 + o), (x1, y0 + o + sy * c), (x1, y1)]
                if flat
                else [(x0 + o, y0), (x0 + o, y1 - sy * c), (x0 + o + sx * c, y1), (x1, y1)]
            )
            p.d.line([p.xy(*q) for q in pts[:3]], fill=tint, width=max(1, round(0.24 * p.k)))


def table(p, x, y, cols, heads, rows):
    """A printed table of jumper settings."""
    t = 2.6
    for i, s in enumerate(heads):
        p.words(x + sum(cols) / 2, y + 1.6 + 2.6 * i, s, 1.7)
    w = sum(cols)
    for i, r in enumerate(rows):
        p.rect(x + w / 2, y - t * (i + 0.5), w, t, None, SILK, 2)
        a = x
        for c, s in zip(cols, r, strict=True):
            p.rect(a + c / 2, y - t * (i + 0.5), c, t, None, SILK, 1)
            p.words(a + c / 2, y - t * (i + 0.5), s, 1.35)
            a += c


def main_board(back=False, k=5.6):
    c = MAIN
    base = c["base"]
    p = Draft(0, 0, lay.W, lay.H, k, base)
    rng = random.Random(82437 + back)
    pins = lay.through()
    if back:
        lines(p, rng, pins, 420, base, c["track"], 110)
        for x, y in pins:
            p.dot(x, y, 0.8, PAD)
        for a, h in lay.HOLES:
            p.dot(a, h, 5.0, PAD)
            p.dot(a, h, 2.0, (8, 8, 8))
        return p.im.transpose(Image.FLIP_LEFT_RIGHT)
    for poly in lay.POUR:
        p.d.polygon([p.xy(*q) for q in poly], fill=c["pour"])
    ends = [
        q
        for a, h, w, t, *_ in lay.QFP + lay.QFP_EMPTY
        for q in lay.grid(a, h, 2, 9, w + 3, t / 9) + lay.grid(a, h, 9, 2, w / 9, t + 3)
    ]
    ends += [
        q
        for a, h, _, wide, n, pitch, turn, *_ in lay.SOIC + lay.SOIC_EMPTY
        for q in lay.rows(a, h, n, pitch, wide + 2, turn)
    ]
    lines(p, rng, ends + pins[::5], 560, base, c["track"])
    for _ in range(1500):
        p.dot(rng.uniform(3, lay.W - 3), rng.uniform(3, lay.H - 3), 0.36, VIA)
    for poly in lay.POUR:  # vias in the copper areas
        a, h = zip(*poly, strict=True)
        for _ in range(12):
            p.dot(rng.uniform(min(a), max(a)), rng.uniform(min(h), max(h)), 0.4, VIA)
    for x, y in pins:
        p.dot(x, y, 0.72, PAD)
    for a, h, w, t, nx, ny, *_ in lay.QFP_EMPTY:
        p.rect(a, h, w, t, mix(base, (0, 0, 0), 0.12) if w < 28 else c["pour"], SILK if w >= 28 else None, 2)
        for q in lay.grid(a, h, 2, max(3, round(t / 1.7)), w * 0.78, 1.5):
            p.dot(*q, 0.42, PAD)
        p.dot(a, h, 1.1, PAD if w < 28 else (150, 108, 84))
    for a, h, w, t, nx, ny, *_ in lay.QFP + lay.QFP_EMPTY:
        qfp_pads(p, a, h, w, t, nx, ny, PAD)
    for a, h, ln, wide, n, pitch, turn, *_ in lay.SOIC + lay.SOIC_EMPTY:
        soic_pads(p, a, h, wide, n, pitch, turn, PAD)
    for a, h, ln, wide, n, pitch, turn, ref in lay.SOIC_EMPTY:
        p.rect(a, h, *((wide - 1, ln) if turn else (ln, wide - 1)), None, SILK, 2)
        p.words(*((a, h + ln / 2 + 1.6, ref, 1.3) if turn else (a - ln / 2 - 2.4, h, ref, 1.4)), turn=0 if turn else 90)
    for f in lay.FIELDS:
        field(p, rng, *f)
    for a, h in lay.SMD_CAN_PADS:
        for s in (-1, 1):
            p.rect(a + 3.1 * s, h, 3.4, 2.2, PAD)
        p.rect(a, h, 6.8, 6.6, None, SILK, 2)
    for a, h in lay.HOLES:
        p.dot(a, h, 5.2, PAD)
    for a, h, w, t in (
        (*lay.GAMEPORT, 18, 42),
        (77, 146, 111, 10.4),
        (60, 290.1, 64, 13.2),
        (76.5, 121.6, 0, 0),
        (202, 158.7, 6, 45),
        (234, 185, 14, 68),
    ):
        if w:
            p.rect(a, h, w, t, None, SILK, 2)
    x, y = p.xy(228.3, 229.5)
    r = 6.1 * k
    p.d.ellipse((x - r, y - r, x + r, y + r), outline=SILK, width=3)
    for h, a1 in ((238.8, 39.5), (113.5, 43.5)):  # white strips for the maker's stickers
        p.rect(240, h, 7.4, a1, (222, 224, 218))
    p.rect(240.3, 71.5, 3.6, 44, (222, 224, 218))
    p.rect(51, 220.5, 12, 4.6, (214, 214, 208))  # blank sticker
    for a, h, w, t, *_, ref in lay.QFP + lay.QFP_EMPTY:
        p.words(a + w / 2 + 3.6, h - t / 2 - 0.5, ref, 1.6, turn=90)
    for a, h, ln, wide, *_, turn, _s, ref in lay.SOIC:
        p.words(*((a, h - ln / 2 - 2.0, ref, 1.5) if turn else (a - ln / 2 - 2, h, ref, 1.5)), turn=0 if turn else 90)
    for a, h, s, mm, turn in lay.SILK:
        p.words(a, h, s, mm, turn=turn)
    for t in lay.TABLES:
        table(p, *t)
    for i, s in enumerate("ABCDEFGHJKLM"):  # letters and figures along two edges give each part its address
        p.words(242.6, 12 + 25.4 * i, s, 1.6)
        p.words(1.8, 12 + 25.4 * i, s, 1.6)
    for i in range(10):
        p.words(14 + 24.4 * i, 303.6, str(i + 1), 1.6)
    return p.im


def card_board(back=False, k=8):
    c = ATI
    a0, u0, a1, u1 = lay.CARD
    low = lay.CARD_EDGE[-1]
    p = Draft(a0, low, a1, u1, k, c["base"])
    rng = random.Random(40100 + back)
    ends = [
        q
        for a, h, w, t, *_ in lay.CARD_QFP
        for q in lay.grid(a, h, 2, 11, w + 3, t / 11) + lay.grid(a, h, 11, 2, w / 11, t + 3)
    ]
    ends += (
        lay.grid(lay.CARD_HEADER[0], lay.CARD_HEADER[1], 20, 2, 2.54, 2.54)
        + lay.grid(72, 17, 40, 1, 1.6, 0)
        + lay.grid(*lay.CARD_BIOS, 14, 2, 2.54, 15.2)
    )
    p.d.polygon(
        [p.xy(*q) for q in ((a0, 112), (106, 112), (94, 99), (90, 94), (22, 94), (22, 100), (a0, 100))], fill=c["pour"]
    )
    p.d.polygon([p.xy(*q) for q in ((108, 112), (179, 112), (179, 108), (112, 107))], fill=c["pour"])
    lines(p, rng, ends, 260, c["base"], c["track"], 60)
    for _ in range(620):
        p.dot(rng.uniform(4, 176), rng.uniform(18, 98), 0.34, VIA)
    if not back:
        for f in lay.CARD_FIELDS:
            field(p, rng, *f)
        for a, h, w, t, nx, ny, *_ in lay.CARD_QFP:
            p.rect(a, h, w + 5.6, t + 5.6, None, SILK, 2)
            qfp_pads(p, a, h, w, t, nx, ny, PAD)
        for a, h, _, wide, n, pitch, turn, *_ in lay.CARD_SOIC:
            soic_pads(p, a, h, wide, n, pitch, turn, PAD)
        for a, h in ((64.5, 60), (99, 60), (66.5, 26), (101, 26.5)):  # bare copper marks at the corners of the big chip
            p.d.polygon(
                [p.xy(a + x, h + y) for x, y in ((-2.2, 0), (0, 1.8), (2.2, 0), (0, -1.8))], fill=(168, 142, 108)
            )
        for a, h, s, mm, turn in lay.CARD_SILK:
            p.words(a, h, s, mm, turn=turn)
        p.rect(lay.CARD_HEADER[0], 87.5, 57, 11, None, SILK, 2)
        p.rect(25.7, 103.9, 13.4, 8.6, None, SILK, 3)
        for i, s in enumerate(("A", "T", "I")):
            p.words(22.6 + 3.1 * i, 103.4, s, 4.6, SILK, 0, SANS + ":bold:italic")
    rows = (
        lay.grid(143.5, 84.8, 26, 2, 2.6, 2.54)
        + lay.grid(145, 19, 26, 2, 2.6, 2.54)
        + lay.grid(*lay.CARD_BIOS, 14, 2, 2.54, 15.2)
    )
    for q in rows + (lay.grid(lay.CARD_HEADER[0], lay.CARD_HEADER[1], 20, 2, 2.54, 2.54) if back else []):
        p.dot(*q, 0.85, PAD)
    for b0, b1 in lay.CARD_EDGE[:2]:
        for i in range(round((b1 - b0) / 1.27)):
            p.rect(b0 + 0.9 + 1.27 * i, low + 4.6, 0.95, 9.2 if i % 2 else 8.0, (208, 170, 88))
    return p.im.transpose(Image.FLIP_LEFT_RIGHT) if back else p.im


# --- chips ----------------------------------------------------------------------------------


def intel(p, a, h, mm, ink):
    """The old mark: small letters with the e hung lower."""
    x = a
    for s, drop in (("i", 0), ("n", 0), ("t", 0), ("e", 0.22), ("l", 0)):
        w = p.d.textlength(s, font=art.font(HEAVY, mm * p.k * 1.37)) / p.k
        base = p.xy(x, h - drop * mm)
        p.d.text(base, s, font=art.font(HEAVY, mm * p.k * 1.37), fill=ink, anchor="ls")
        x += w * 0.93
    p.words(x + 0.7, h + 0.2, "\u00ae", 1.1, ink)


def big_chip(key, w, t, k):
    ink, body = (208, 210, 210), (47, 46, 48)
    p = Draft(0, 0, w, t, k, body)
    if key in ("piix", "tsc"):
        for a, h in ((3, 3), (w - 3, 3), (3, t - 3), (w - 3, t - 3)):
            p.dot(a, h, 1.0, (30, 30, 31))
        intel(p, 10, 19.6, 5.4, ink)
        rows = (
            "PCIset",
            "SB82371FB" if key == "piix" else "SB82437FX66",
            "SZ997" if key == "piix" else "SZ999",
            "INTEL (M)\u00a9 '94",
        )
        for i, s in enumerate(rows):
            p.d.text(p.xy(8, 15 - 2.9 * i), s, font=art.font(SANS, 1.95 * k * 1.37), fill=ink, anchor="ls")
    elif key == "tdp":  # drawn lying; turned to the chip's stand
        p = Draft(0, 0, t, w, k, body)
        dim = (128, 124, 118)
        for a in (3.4, t - 3.4):
            p.dot(a, w / 2, 1.0, (30, 30, 31))
        intel(p, 5.6, 9.2, 2.6, dim)
        for i, s in enumerate(("PCIset", "SB82438FX", "SU084", "INTEL (M)\u00a9 '94")):
            p.words(t / 2, 6.9 - 1.9 * i, s, 1.15, dim)
    elif key == "sio":
        dim = (168, 146, 122)
        p.dot(3, 3, 1.1, (28, 28, 29))
        for i, s in enumerate(("PC87306-IBE/VUL", "\u00a995AM MEGATRENDS", "\u00a9(M)NSC 1994")):
            p.d.text(p.xy(4.5, 14.6 - 2.7 * i), s, font=art.font(SANS, 1.55 * k * 1.37), fill=dim, anchor="ls")
        p.words(9, 18.4, "National", 1.7, dim)
    elif key == "rage":
        wht = (196, 196, 194)
        x, y = 9.4, 17.6
        for pts in (
            ((-4.2, 0.2), (0.2, 6.6), (4.4, 5.4), (0.2, -0.6)),
            ((-4.2, -0.8), (0, -7), (4.4, -1.8), (0.4, 4.0)),
        ):
            p.d.polygon([p.xy(x + a, y + b) for a, b in pts], fill=wht)
        p.words(x + 0.1, y + 3.3, "3D", 2.5, body, 0, HEAVY)
        p.words(x, y - 2.6, "ATI", 2.2, body, 0, HEAVY)
        for i, s in enumerate(("3D RAGE II+DVD", "215GT2UB23", "TAIWAN")):
            t_ = art.text(s, SANS, 1.45 * k * 1.37, wht, 1).rotate(90, expand=True)
            q = p.xy(15.6 + 2.2 * i, 6.5)
            p.im.paste(t_, (round(q[0]), round(q[1] - t_.height)), t_)
    else:
        p = Draft(0, 0, t, w, k, (38, 38, 40))
        dim = (116, 100, 88)
        for i, s in enumerate(("HM5283206FP10", "JAPAN")):
            p.words(t / 2, 8.6 - 2.4 * i, s, 1.25, dim)
        p.dot(2.4, 2.4, 0.7, (26, 26, 27))
    return p.im


def small_chip(label, ln, wide, k=9):
    p = Draft(0, 0, ln, wide - 0.6, k, (44, 44, 46))
    p.rect(0.5, wide / 2, 0.5, wide, (30, 30, 31))
    if label:
        p.words(ln * 0.52, (wide - 0.6) / 2, label, min(1.5, wide * 0.3, ln * 1.05 / len(label)), (138, 136, 130))
    return p.im


def legs(n, k=4):
    im = Image.new("RGB", (n * 2 * k, 14), (24, 34, 30))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle(((2 * i + 0.45) * k, 0, (2 * i + 1.55) * k, 14), fill=(176, 178, 174))
    return im


def flash(k=9):
    p = Draft(0, 0, 11.4, 14, k, (44, 44, 46))
    for i, (s, mm) in enumerate((("FLASH", 1.8), ("28F001", 1.5), ("BXT120", 1.5))):
        p.words(3.6 + 2.6 * i, 7, s, mm, (176, 176, 172), 90, HEAVY if not i else SANS)
    return p.im


# --- connectors -----------------------------------------------------------------------------


def slot(w, t, body, gap, contact, n, pitch, off=0.0, k=6, key=None, rows=(0.27, 0.73), deep=0.2):
    im = Image.new("RGB", (round(w * k), round(t * k)), body)
    d = ImageDraw.Draw(im)
    d.rectangle((1.5 * k, (0.5 - deep) * t * k, (w - 1.5) * k, (0.5 + deep) * t * k), fill=gap)
    for i in range(n):
        x = w / 2 + off + (i - (n - 1) / 2) * pitch
        for r in rows:
            d.rectangle(
                ((x - pitch * 0.24) * k, (r - 0.09) * t * k, (x + pitch * 0.24) * k, (r + 0.09) * t * k), fill=contact
            )
    if key is not None:
        d.rectangle(((key - 1.1) * k, 0, (key + 1.1) * k, t * k), fill=body)
    return im


def header(nx, ny, w, h, body, deep, k=8, gap=(196, 164, 92)):
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    d.rectangle((1.3 * k, 1.3 * k, (w - 1.3) * k, (h - 1.3) * k), fill=deep)
    for x, y in lay.grid(w / 2, h / 2, nx, ny, 2.54, 2.54):
        d.rectangle(((x - 0.33) * k, (y - 0.33) * k, (x + 0.33) * k, (y + 0.33) * k), fill=gap)
    return im


def power_top(k=9):
    im = Image.new("RGB", (round(44 * k), round(11.6 * k)), (226, 224, 210))
    d = ImageDraw.Draw(im)
    for x, y in lay.grid(22, 5.8, 10, 2, 4.2, 5.2):
        d.rectangle(((x - 1.7) * k, (y - 1.9) * k, (x + 1.7) * k, (y + 1.9) * k), fill=(104, 100, 90))
        d.rectangle(((x - 0.55) * k, (y - 0.55) * k, (x + 0.55) * k, (y + 0.55) * k), fill=(206, 200, 176))
    return im


def simm_board(k=8):
    p = Draft(0, 0, 108, 25.4, k, (20, 92, 62))
    rng = random.Random(72)
    lines(p, rng, lay.grid(54, 13, 40, 4, 2.6, 5), 60, (20, 92, 62), (48, 128, 84), 40)
    for i in range(72):
        p.rect(54 + (i - 35.5) * 1.27 + (3.0 if i > 35 else -3.0) * 0.6, 1.9, 0.98, 3.8, (190, 190, 180))
    for i in range(8):
        x = 8.4 + 11.9 * i + (5.6 if i > 3 else 0)
        for s in (-1, 1):
            p.rect(x + 3.9 * s, 14.2, 1.2, 16.6, (178, 182, 172))
    for x in (54, 56.5, 51.5):
        p.rect(x, 9, 1.1, 2.0, (150, 112, 82))
    return p.im


def soj(k=9):
    p = Draft(0, 0, 17.1, 7.5, k, (38, 38, 40))
    p.words(8.5, 4.7, "HM514400", 1.3, (112, 108, 104))
    p.words(8.5, 2.5, "CLS6", 1.2, (112, 108, 104))
    p.dot(1.4, 1.4, 0.5, (24, 24, 25))
    return p.im


def ribbon(n):
    im = Image.new("RGB", (16, n * 9), (198, 194, 188))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 9, 16, i * 9), fill=(134, 130, 126), width=2)
        d.line((0, i * 9 + 5, 16, i * 9 + 5), fill=(216, 212, 206), width=2)
    d.rectangle((0, 0, 16, 7), fill=(176, 66, 140))
    return im


def crimp(n, k=10):
    """Top of a black ribbon plug: the row of crimp contacts along its middle."""
    w = n * 1.27 + 8
    im = Image.new("RGB", (round(w * k), round(6 * k)), (28, 28, 30))
    d = ImageDraw.Draw(im)
    for i in range(n):
        x = (w / 2 + (i - (n - 1) / 2) * 1.27) * k
        d.ellipse((x - 3.6, 2.6 * k, x + 3.6, 3.4 * k), fill=(196, 196, 190))
    return im


def artwork(a):
    pics = {
        "main": main_board(),
        "main_b": main_board(True, 2.4),
        "card": card_board(),
        "card_b": card_board(True, 4),
        "simm": simm_board(),
    }
    for key, w, t in (
        ("tdp", 14, 20),
        ("tsc", 28, 28),
        ("piix", 28, 28),
        ("sio", 28, 28),
        ("rage", 28, 28),
        ("sgram", 14, 20),
    ):
        pics["q:" + key] = big_chip(key, w, t, 11)
    for ln, wide, s in {(q[2], q[3], q[7]) for q in lay.SOIC + lay.CARD_SOIC}:
        pics[f"s:{s}:{ln}"] = small_chip(s, ln, wide)
    pics |= {f"legs{n}": legs(n) for n in (3, 4, 7, 8, 10, 14, 16, 20, 30, 40, 52)}
    pics |= {
        "flash": flash(),
        "powertronic": power_label(),
        **stickers(),
        "soj": soj(),
        "bios": bios_label(),
        "ribbon40": ribbon(40),
        "ribbon34": ribbon(34),
        "crimp40": crimp(40),
        "crimp34": crimp(34),
    }
    pics["pci"] = slot(86, 9.6, (226, 212, 160), (70, 56, 36), (112, 88, 54), 63, 1.27, 0, 6, 68.6)
    pics["isa"] = slot(138, 9.0, (28, 28, 30), (6, 6, 7), (178, 126, 84), 52, 2.54, 0, 5, 87.0, (0.3, 0.7), 0.16)
    pics["simmtop"] = slot(114, 7.6, (222, 218, 200), (92, 88, 78), (150, 146, 126), 80, 1.27, 0, 5, 57, (0.74,), 0.12)
    pics["coasttop"] = slot(
        110, 9.2, (142, 100, 78), (40, 26, 20), (176, 130, 84), 80, 1.27, 0, 6, 42, (0.3, 0.7), 0.16
    )
    pics |= {
        "ideblack": header(2, 20, 9.2, 58, (30, 30, 32), (12, 12, 13)),
        "floppytop": header(2, 17, 9.2, 50, (224, 214, 188), (150, 136, 106)),
        "powertop": power_top(),
    }
    pics["fanhub"] = disc_label(
        (
            ("BETA SL", 1.5, 3.6),
            ("12 V DC", 6.6, 1.7),
            ("0.17 Amp", 10, 1.6),
            ("MADE IN TAIWAN", -5.4, 1.5),
            ("BALL BEARING", -8.6, 1.5),
        ),
        16,
        (98, 176, 160),
        (24, 50, 48),
    )
    pics["coolhub"] = disc_label(
        (("KWI", 0, 3.0), ("CPU COOLER", 8.0, 1.9, 155, 14), ("BALL BEARING", 8.0, 1.7, 205, -11.5)),
        11.5,
        (36, 36, 39),
        (206, 206, 202),
        16,
        4.4,
    )
    pics["cell"] = disc_label(
        (("CR2032", 1.5, 2.4), ("LITHIUM BATTERY", -3, 1.5), ("3V", -6.2, 2.0), ("+", 6, 3.2)),
        10,
        (178, 180, 178),
        (84, 86, 86),
    )
    pics["cantop"] = plain(5.6, 5.6, 12, (204, 206, 204), ((2.8, 3.6, "220", 1.2), (2.8, 1.8, "6V", 1.1)), (60, 60, 62))
    pics["bigcan"] = disc_label((), 6, (190, 192, 192), (120, 122, 122))
    pics["osctop"] = plain(
        13, 19, 10, (186, 182, 170), ((3.4, 9.5, "Ardin 96H", 1.6), (6.4, 9.5, "29.4989M", 1.7)), (72, 66, 56), SANS, 90
    )
    pics["coil"] = plain(
        13, 12, 10, (30, 30, 32), ((3, 6, "PE-53662", 1.8), (6.2, 6, "PAT.PEND.", 1.6)), (176, 128, 74), SANS, 90
    )
    d = ImageDraw.Draw(pics["bigcan"])
    n = pics["bigcan"].width
    d.line((n * 0.1, n / 2, n * 0.9, n / 2), fill=(236, 238, 238), width=4)
    d.line((n / 2, n * 0.1, n / 2, n * 0.9), fill=(236, 238, 238), width=4)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3000, 4200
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
    im.save(f"{a}/gw_inside.png")
    print("[hq] gw_inside used", used, "of", w)
    return {"gwin": {"rects": rects, "patch": patch}}
