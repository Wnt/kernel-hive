"""Faces of chips, the modulator's lid, the speaker's cone, stickers and resistor stripes for mpf2_inart.py; drawn, no photo is used."""

import math
import random

import art
import bits
from machines import mpf2_layout as lay
from machines.zx81_art import face

PPM = 11.0
COLOURS = {
    **bits.PATCHES, "chip": (44, 43, 46), "ceramic": (98, 86, 84), "eprom": (112, 100, 96), "bead": (18, 58, 172), "resistor": (204, 158, 122), "bluebody": (104, 152, 196), "coil": (24, 122, 98),
    "sip": (186, 26, 38), "bluecan": (30, 88, 140), "disc": (226, 142, 66), "brown": (168, 100, 52), "tin": (178, 176, 168), "tindark": (120, 118, 110), "steel": (176, 176, 170), "brass": (190, 160, 84),
    "led": (206, 24, 34), "crystalgrey": (172, 170, 166), "koyo": (166, 166, 170), "cone": (40, 40, 42), "cone2": (52, 52, 55), "rim": (86, 84, 72), "magnet": (62, 62, 64), "cream": (214, 206, 186), "tan": (150, 118, 92),
    "slate": (76, 76, 92), "pcbedge": (104, 148, 104), "post": (206, 202, 186), "rubber": (24, 24, 25), "void": (8, 8, 9), "white": (224, 222, 212), "housing": (34, 35, 40), "solder": (190, 192, 188), "goldpin": (186, 160, 98),
}  # fmt: skip
BANDS = {
    "k": (28, 24, 22),
    "n": (112, 58, 30),
    "r": (188, 36, 32),
    "o": (222, 104, 34),
    "y": (226, 186, 44),
    "g": (46, 124, 62),
    "b": (44, 66, 150),
    "v": (112, 62, 142),
    "w": (226, 224, 216),
}


def chip_face(w, h, lines, wide=False, bg="chip", ink=(150, 152, 156)):
    """Face of a chip, h mm along its pins, the notch at the start of the lines; they read towards the front edge."""
    k = PPM * 1.15
    im = art.Image.new("RGB", (round(h * k), round(w * k)), COLOURS[bg])
    d = art.ImageDraw.Draw(im)
    r = (1.5 if wide else 1.05) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(18, 18, 19))
    d.ellipse(
        (im.width - 2.9 * k, im.height / 2 - 0.8 * k, im.width - 1.3 * k, im.height / 2 + 0.8 * k),
        fill=tuple(c - 9 for c in COLOURS[bg]),
    )
    for i, s in enumerate(lines):
        big = i == len(lines) - 1 and len(lines) > 1
        size = (1.35 if big else 1.05) if len(lines) < 3 else 1.0
        y = im.height / 2 + (i - (len(lines) - 1) / 2) * (1.95 if len(lines) < 3 else 1.5) * k
        f = face("cond", size * k / 0.72)
        x = im.width / 2 + (0.8 * k if big else 0)
        d.text((x, y), s, font=f, fill=ink, anchor="mm")
        if big and s.startswith("SN74"):  # TI's outline of the state of Texas
            a, q = x - f.getlength(s) / 2 - 1.2 * k, 0.62 * k
            pts = [
                (-0.4, -1),
                (0.1, -1),
                (0.1, -0.4),
                (0.9, -0.3),
                (0.9, 0.3),
                (0.3, 1),
                (0, 0.5),
                (-0.5, 0.5),
                (-1, 0),
                (-0.4, 0),
            ]
            d.polygon([(a + u * q, y + v * q) for u, v in pts], outline=ink, width=2)
    return im.rotate(-90, expand=True)


def ram_face(lines):
    im = chip_face(5.6, 20.6, (), False)
    im = im.rotate(90, expand=True)
    k, d = PPM * 1.15, art.ImageDraw.Draw(im)
    ink = (196, 198, 198)
    d.text((im.width * 0.63, im.height * 0.33), lines[0], font=face("cond", 1.5 * k / 0.72), fill=ink, anchor="mm")
    d.text((im.width * 0.84, im.height * 0.74), lines[1], font=face("cond", 1.2 * k / 0.72), fill=ink, anchor="mm")
    d.rectangle((3.6 * k, 0.9 * k, 4.2 * k, 4.4 * k), fill=ink)  # the maker's T, lying
    d.rectangle((4.2 * k, 2.35 * k, 7.0 * k, 2.95 * k), fill=ink)
    return im.rotate(-90, expand=True)


def eprom_face(lines):
    """Ceramic EPROM, rear edge up: notch, raised lid, the window under black lacquer, print at the front end."""
    k = 14
    im = art.Image.new("RGB", (round(14.6 * k), round(36.2 * k)), COLOURS["eprom"])
    d, q = art.ImageDraw.Draw(im), random.Random(len(lines[0]) + ord(lines[0][-1]))
    w = im.width
    d.ellipse((w / 2 - 1.2 * k, -1.2 * k, w / 2 + 1.2 * k, 1.2 * k), fill=(60, 52, 50))
    d.rounded_rectangle(
        (1.0 * k, 9.4 * k, w - 1.0 * k, 26.2 * k), 6, fill=(122, 110, 106), outline=(78, 70, 68), width=3
    )
    cx, cy = w / 2, 18.0 * k
    pts = [
        (
            cx + (6.0 + q.uniform(-0.5, 0.4)) * k * math.cos(math.radians(a)),
            cy + (6.0 + q.uniform(-0.5, 0.4)) * k * math.sin(math.radians(a)),
        )
        for a in range(0, 360, 12)
    ]
    d.polygon(pts, fill=(34, 32, 34))
    d.ellipse(
        (cx - 4.7 * k, cy - 4.7 * k, cx + 4.7 * k, cy + 4.7 * k), fill=(20, 19, 20), outline=(66, 63, 64), width=4
    )
    for _ in range(40):
        a, r = q.uniform(0, 6.3), q.uniform(0, 4) * k
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line((x, y, x + q.uniform(-9, 9), y + q.uniform(-9, 9)), fill=(48, 46, 48), width=2)
    for i, t in enumerate((*lines, "JAPAN")):
        d.text(
            ((4.1 if i < 2 else 6.0) * k, (28.6 + 2.2 * i) * k),
            t,
            font=face("cond", 1.45 * k / 0.72),
            fill=(214, 208, 202),
            anchor="lm",
        )
    return im


def tin(w, h, seed, base=(182, 180, 172)):
    im = art.Image.new("RGB", (w, h), base)
    d, q = art.ImageDraw.Draw(im), random.Random(seed)
    for _ in range(300):
        x, y, c = q.uniform(0, w), q.uniform(0, h), q.choice((-6, -3, 4, 6))
        d.line((x, y, x + q.uniform(-40, 40), y + q.uniform(-8, 8)), fill=tuple(b + c for b in base), width=2)
    return im


def can_lid():
    """The modulator from above, rear edge up: four holes, ASTEC's label, the inspectors' stickers."""
    k = 14
    w, h = (lay.CAN[1] - lay.CAN[0]) * k, (lay.CAN[3] - lay.CAN[2]) * k
    im = tin(round(w), round(h), 5)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((1.4 * k, 1.4 * k, w - 1.4 * k, h - 1.6 * k), 12, outline=(140, 138, 130), width=5)
    d.rounded_rectangle((1.6 * k, 1.6 * k, w - 1.2 * k, h - 1.4 * k), 12, outline=(214, 212, 204), width=2)
    for x, y in ((20.4, 6.0), (6.0, 16.4), (45.4, 7.6), (31.0, 25.0)):
        d.ellipse(
            ((x - 2.4) * k, (y - 2.4) * k, (x + 2.4) * k, (y + 2.4) * k),
            fill=(38, 35, 32),
            outline=(118, 114, 106),
            width=4,
        )
    lab = art.Image.new("RGB", (round(28.5 * k), round(16.4 * k)), (226, 222, 214))
    e = art.ImageDraw.Draw(lab)  # drawn the way it reads, then turned: the print stands on its head seen from the front
    e.rectangle((0, 0, lab.width, 3.1 * k), fill=(200, 34, 30))
    e.rectangle((0, 3.1 * k, lab.width, 6.0 * k), fill=(30, 28, 30))
    for i in range(5):
        x = (1.4 + i * 1.3) * k
        e.polygon(
            [(x, 2.4 * k), (x + 1.4 * k, 0.8 * k), (x + 1.9 * k, 0.8 * k), (x + 0.5 * k, 2.4 * k)], fill=(236, 226, 220)
        )
    e.text((1.2 * k, 4.6 * k), "ASTEC", font=face("bold", 1.7 * k / 0.72), fill=(232, 228, 220), anchor="lm")
    e.text((13.8 * k, 10.0 * k), "UM 1286", font=face("med", 1.8 * k / 0.72), fill=(52, 48, 60), anchor="mm")
    im.paste(lab.rotate(180), (round(w - 32 * k), round(h - 21.4 * k)))
    x, y, r = 42.6 * k, 24.4 * k, 7.6 * k  # green round one, across the label's edge
    d.ellipse((x - r, y - r, x + r, y + r), fill=(72, 152, 92))
    d.text((x, y), "15", font=face("bold", 4.8 * k / 0.72), fill=(226, 236, 224), anchor="mm")
    ok = art.Image.new("RGBA", (round(13.4 * k), round(7.4 * k)), (160, 200, 140, 255))
    e = art.ImageDraw.Draw(ok)
    e.rectangle((8, 8, ok.width - 8, ok.height - 8), outline=(38, 60, 40), width=4)
    for i, t in enumerate(("TEST", "OK")):
        e.text((ok.width / 2, (2.4 + 2.7 * i) * k), t, font=face("med", 1.9 * k / 0.72), fill=(38, 56, 42), anchor="mm")
    ok = ok.rotate(8, expand=True)
    im.paste(ok, (round(0.8 * k), round(h - 9.6 * k)), ok)
    return im


def speaker_face():
    k = 9
    n = round(2 * lay.SPEAKER[2] * k)
    im = art.Image.new("RGB", (n, n), COLOURS["rim"])
    d, c = art.ImageDraw.Draw(im), n / 2
    disc = lambda r, col: d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), fill=col)  # noqa: E731
    disc(27.6, (30, 30, 32))
    disc(26.2, (58, 58, 61))
    disc(25.4, (34, 34, 36))
    for i in range(20):
        disc(24.6 - i * 0.8, tuple(round(47 - i * 0.55) + q for q in (0, 0, 2)))
    disc(8.2, (24, 24, 25))
    disc(7.4, (50, 50, 52))
    disc(6.2, (30, 30, 31))
    disc(5.2, (44, 44, 46))
    for a, r in ((62, 13.4), (-22, 14.8)):  # tarred joints of the coil's leads
        t = art.Image.new("RGBA", (round(8.6 * k), round(3.4 * k)), (0, 0, 0, 0))
        e = art.ImageDraw.Draw(t)
        e.ellipse((0, 0, t.width - 1, t.height - 1), fill=(14, 14, 15, 255))
        e.line((t.width * 0.2, t.height * 0.5, t.width * 0.8, t.height * 0.42), fill=(120, 122, 124, 255), width=4)
        t = t.rotate(a, expand=True)
        x, y = c + r * k * math.cos(math.radians(a)), c - r * k * math.sin(math.radians(a))
        im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)
    return im


def label(w, h, lines, bg, ink, size, k=16):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        d.text(
            (im.width / 2, im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.6 * k),
            s,
            font=face("cond", size * k / 0.72),
            fill=ink,
            anchor="mm",
        )
    return im


def koyo():
    im = label(14, 10.6, ("", "", "4.433619", "MHZ"), COLOURS["koyo"], (42, 42, 48), 1.7)
    d, k = art.ImageDraw.Draw(im), 16
    c = im.width / 2
    d.polygon(
        [(c - 2.8 * k, 2.2 * k), (c - 1.7 * k, 1.1 * k), (c + 1.7 * k, 1.1 * k), (c + 2.8 * k, 2.2 * k), (c, 4.6 * k)],
        outline=(42, 42, 48),
        width=3,
    )
    d.text((c, 2.35 * k), "koyo", font=face("med", 1.2 * k / 0.72), fill=(42, 42, 48), anchor="mm")
    return im


def qa():
    """Yellow slip and the round inspection sticker on the back of the power socket."""
    k = 16
    im = art.Image.new("RGB", (13 * k, 12 * k), COLOURS["black"])
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.6 * k, 2.2 * k, 10.4 * k, 11.2 * k), fill=(206, 184, 62))
    d.ellipse((2.6 * k, 0.4 * k, 11.0 * k, 8.8 * k), fill=(224, 224, 214))
    d.line((2.9 * k, 4.6 * k, 10.7 * k, 4.6 * k), fill=(48, 122, 70), width=3)
    for t, y in (("II", 3.1), ("QA", 6.3)):
        d.text((6.8 * k, y * k), t, font=face("med", 1.9 * k / 0.72), fill=(48, 122, 70), anchor="mm")
    return im


def strip(look):
    if look == "diode":
        im = art.Image.new("RGB", (72, 14), (164, 52, 36))
        art.ImageDraw.Draw(im).rectangle((52, 0, 60, 14), fill=(22, 20, 22))
        return im
    if look == "coil":
        im, cols = art.Image.new("RGB", (72, 14), COLOURS["coil"]), "ynk"
    elif look.startswith("blue"):
        im, cols = art.Image.new("RGB", (72, 14), COLOURS["bluebody"]), look[4:]
    else:
        im, cols = art.Image.new("RGB", (72, 14), COLOURS["resistor"]), look[1:] + "d"
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        d.rectangle((12 + i * 13, 0, 17 + i * 13, 14), fill=BANDS.get(c, (178, 142, 66)))
    return im


def sleeve(words):
    im = art.Image.new("RGB", (300, 190), COLOURS["bluecan"])
    d = art.ImageDraw.Draw(im)
    for q in (0.25, 0.7):
        y, x = 40, 300 * q
        d.line((x - 34, y, x + 14, y), fill=(222, 228, 232), width=9)
        d.polygon([(x + 12, y - 14), (x + 38, y), (x + 12, y + 14)], fill=(222, 228, 232))
        d.text((x, 84), words[0], font=face("bold", 30), fill=(222, 228, 232), anchor="mm")
        d.text((x, 128), words[1], font=face("bold", 30), fill=(222, 228, 232), anchor="mm")
    return im
