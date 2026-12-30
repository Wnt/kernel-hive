"""Prints of the HP L1825 display, all drawn: badge, name, legends of the keys, connector faces, punched vents. Read off a dealer's
straight-on photographs. The labels on the back are left as plain plates: their small print cannot be read there."""

import math

import art
from machines.ultra20 import ports_art as faces

from machines.dc5800 import mark as hp
from machines.dc5800.art import poly
from machines.dl380g9.art import canvas, done, tri, write
from machines.rx2660.art import line

INK = (58, 60, 64)
SWATCH = {
    "dark": (18, 19, 20),
    "key": (208, 210, 210),
    "blue": (112, 170, 208),
    "label": (196, 198, 186),
    "white": (228, 229, 228),
    "black": (24, 25, 26),
    "vgablue": (38, 70, 170),
}
KEYS = (-25.9, -9.1, 8.5, 25.2, 44.2)
AUTO, POWER = -55.8, 118.6


def badge():
    """17 x 10 mm: the light mark on HP's blue field."""
    k = 50
    im = art.Image.new("RGB", (17 * k, 10 * k), (62, 104, 164))
    s = 7.6 / (2 * hp.DISC[2]) * k
    ox, oy = hp.DISC[0] - im.width / 2 / s, hp.DISC[1] - im.height / 2 / s
    d = art.ImageDraw.Draw(im)
    for p, c in (
        (hp.disc(96), (226, 230, 236)),
        *((b, (226, 230, 236)) for b in hp.BANDS),
        (hp.H, (62, 104, 164)),
        (hp.P, (62, 104, 164)),
        (hp.EYE, (226, 230, 236)),
    ):
        poly(d, p, s, ox, oy, c)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def legends():
    """Signs over the keys, 190 x 14 mm: x from -65 to 125, the keys' middles 9.5 mm below the top edge's words."""
    im, d, q = canvas(190, 14, None, 16)
    c = (*INK, 255)

    def say(s, x, y, size, font="Futura:medium"):
        write(im, s, (x + 65) * q, y * q, size * q, INK, font)

    say("AUTO", AUTO, 4.6, 2.3)
    say("INPUT", (KEYS[0] + KEYS[1]) / 2, 4.6, 2.3)
    say("MENU", KEYS[2], 4.6, 2.3)
    for x, way in ((KEYS[0], "l"), (KEYS[1], "r"), (KEYS[3], "d"), (KEYS[4], "u")):
        tri(d, (x + 65) * q, 4.6 * q, 2.0 * q, way, c)
    x = (KEYS[3] + KEYS[4]) / 2 + 65  # the sun
    d.ellipse(((x - 0.7) * q, 3.9 * q, (x + 0.7) * q, 5.3 * q), outline=c, width=round(0.25 * q))
    for i in range(8):
        t = math.pi * i / 4
        line(
            d,
            q,
            [(x + 1.0 * math.cos(t), 4.6 + 1.0 * math.sin(t)), (x + 1.45 * math.cos(t), 4.6 + 1.45 * math.sin(t))],
            INK,
            0.2,
        )
    x = 104.7 + 65  # the screen with its bar beside the power key
    d.rectangle(((x - 2.0) * q, 9.0 * q, (x + 2.0) * q, 11.0 * q), outline=c, width=round(0.3 * q))
    line(d, q, [(x - 1.1, 10.0), (x + 1.1, 10.0)], INK, 0.5)
    return done(im)


def name():
    im, d, q = canvas(24, 5, None, 24)
    write(im, "hp", 4.6 * q, 2.4 * q, 4.4 * q, INK, "Futura:bold")
    write(im, "1825", 15.2 * q, 2.4 * q, 4.2 * q, INK, "Futura:medium")
    return done(im)


def vent(w, h, rows=26):
    """Slanting rows of short oval openings, as on either side of the back."""
    im, d, q = canvas(w, h, None, 8)
    dz = h / rows
    for r in range(rows):
        n = 0
        x = 3.4 + (4.6 if r % 2 else 0)
        while x < w - 3:
            z = (r + 0.5) * dz
            d.rounded_rectangle(
                ((x - 3.0) * q, (z - 1.6) * q, (x + 3.0) * q, (z + 1.6) * q), 1.6 * q, fill=(8, 9, 9, 255)
            )
            x += 9.2
            n += 1
    return done(im)


def slits(w, h, step=4.3):
    im, d, q = canvas(w, h, None, 8)
    for i in range(int(w / step)):
        x = (i + 0.5) * step
        d.rounded_rectangle(((x - 1.1) * q, 0.4 * q, (x + 1.1) * q, (h - 0.4) * q), 1.1 * q, fill=(8, 9, 9, 255))
    return done(im)


def artwork(a):
    dec = {
        "legends": legends(),
        "name": name(),
        "vent": vent(50, 196),
        "side": slits(300, 11),
        "top": slits(236, 9, 4.1),
        "grate": slits(58, 15, 3.9),
        "grate2": slits(9, 15, 4.4),
    }
    pics = {"badge": badge(), "dvi": faces.dvi(), "vga": faces.vga().rotate(90, expand=True)} | {
        "sw_" + n: art.Image.new("RGB", (14, 14), c) for n, c in SWATCH.items()
    }
    out = {}
    for sheet, at, path in (
        (dec, art.Atlas(3072, 2560, pad=5), "l1825_decals"),
        (pics, art.Atlas(1024, 1024, bg=(40, 40, 42, 255), pad=5), "l1825_print"),
    ):
        for n in sorted(sheet, key=lambda n: -sheet[n].height):
            out[n] = (at.add(sheet[n].convert("RGBA")), sheet[n].width / sheet[n].height)
        (at.im if sheet is dec else at.im.convert("RGB")).save(f"{a}/{path}.png")
    return out
