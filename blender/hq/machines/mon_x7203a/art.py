"""Prints of the Sun X7203A display. Mark, legends and labels scaled from Sun's own two pictures and a dealer's photo."""

import math

import art as pic
from machines.ultra20 import art as ultra_art
from machines.ultra20 import ports_art as upa

BLUE = (72, 98, 140)
INK = (52, 54, 58)
PAINT = {
    "dark": "#17181a",
    "void": "#070708",
    "black": "#1c1d1f",
    "blue": "#10212f",
    "slot": "#1f2020",
    "rib": "#8f918e",
    "greenoff": "#3b413e",
    "rca_g": "#2f8a4a",
    "rca_b": "#2b55a8",
    "rca_r": "#b5302c",
    "rca_y": "#d6b32c",
}
# widths of the legends over the six keys in Sun's picture, mm; the words cannot be read there
KEYS = (147.6, 163.9, 179.8, 195.6, 211.2, 227.0)
POWER = 254.4
WORDS = ((0, 5.6), (3, 6.6), (4, 7.6), (5, 3.2))


def legend():
    """Strip over the keys, 124 x 13 mm, centred at x 200: strokes as wide as the words, the sun, the arrows, the power sign."""
    f = upa.Face(124, 13, (*INK, 0), 8)
    c = (*INK, 255)

    def at(x):
        return x - 200

    for i, w in WORDS:
        n = max(3, round(w / 1.25))
        for k in range(n):  # broken up like letters
            f.box(at(KEYS[i]) - w / 2 + (k + 0.5) * w / n, 4.6, w / n * 0.72, 1.25, c, 0.15)
    a, b = at(KEYS[1]), at(KEYS[2])
    mid = (a + b) / 2
    for x, s in ((a, 1), (b, -1)):
        f.line([(x, 4.2), (x, 5.4), (mid - s * 2.6, 5.4)], c, 0.3)
    f.dot(mid, 5.3, 0.7, c)
    for i in range(8):
        t = math.pi * i / 4
        f.line(
            [(mid + 1.05 * math.cos(t), 5.3 + 1.05 * math.sin(t)), (mid + 1.6 * math.cos(t), 5.3 + 1.6 * math.sin(t))],
            c,
            0.25,
        )
    for x, s in ((a, -1), (b, 1)):
        f.poly([(x - 0.9, -4.6 - 0.7 * s), (x + 0.9, -4.6 - 0.7 * s), (x, -4.6 + 0.8 * s)], c)
    x = at(POWER)
    f.line(
        [
            (x + 1.1 * math.cos(math.radians(120 + 12.5 * i)), 4.7 + 1.1 * math.sin(math.radians(120 + 12.5 * i)))
            for i in range(25)
        ],
        c,
        0.3,
    )
    f.line([(x, 4.8), (x, 6.1)], c, 0.3)
    return f.done()


def name():
    f = upa.Face(36, 4, (*INK, 0), 14)
    f.text("24.1 in LCD Monitor", 0, 0, 2.5, (*INK, 255), "Lato:bold")
    return f.done()


def bars(f, x0, x1, z, h, seed):
    x = x0
    while x < x1:
        seed = (seed * 73 + 41) % 1009
        w = 0.25 + (seed % 4) * 0.16
        f.box(x + w / 2, z, w, h, INK)
        x += w + 0.3 + ((seed // 7) % 4) * 0.14


def rating():
    """Sun's rating label, 91 x 46 mm: the layout of the photo, without the numbers that cannot be read."""
    f = upa.Face(91, 46, (226, 227, 224), 7)
    b = ultra_art.brand(round(9 * 14), INK)
    f.im.paste(b, (28, 24), b)
    for i, s in enumerate(("Sun 24.1-inch LCD Monitor", "Model BR24CS", "PN 365-1427-01")):
        f.text(s, -20, 9 - 4.2 * i, 2.5, INK, "Lato:medium")
    for i in range(6):
        f.box(24 - (i % 3) * 3, 18 - 3 * i, 30 - (i % 3) * 6, 0.9, (128, 128, 126))
    for i in range(3):
        f.box(-14, -5.5 - 2.6 * i, 52 - 9 * i, 0.9, (128, 128, 126))
    for s, x in (("CE", -36), ("UL", -20), ("FC", -5), ("TCO", 12), ("VCCI", 30)):
        f.text(s, x, -17, 3.6, INK, "Lato:black")
    return f.done()


def serial():
    f = upa.Face(84, 14, (228, 229, 226), 7)
    bars(f, -36, 38, 2.6, 5.0, 11)
    bars(f, -36, 6, -3.8, 3.4, 23)
    return f.done()


def caution():
    """The framed print under the bar code: only its frame and lines of text are visible in the photo."""
    f = upa.Face(91, 14, (*INK, 0), 7)
    c = (96, 98, 98, 255)
    f.line([(-45, -6.5), (45, -6.5), (45, 6.5), (-45, 6.5), (-45, -6.5)], c, 0.35)
    for z, w in ((3.4, 62), (0, 66), (-3.4, 44)):
        f.box(11 - (66 - w) / 2, z, w, 0.8, c)
        if z >= 0:
            f.box(-37, z, 10, 0.8, c)
    return f.done()


def artwork(a):
    out = {"swatch": {}}
    dt, at = pic.Atlas(2048, 1024, pad=6), pic.Atlas(1024, 1024, bg=(200, 200, 200, 255), pad=6)
    clear = (("logo", ultra_art.brand(520, BLUE)), ("legend", legend()), ("name", name()), ("caution", caution()), ("cross", upa.cross(10)))  # fmt: skip
    solid = (("rating", rating()), ("serial", serial()), ("dvi", upa.dvi()), ("vga", upa.vga()), ("svid", upa.svideo()), ("usbk", upa.usb(False)))  # fmt: skip
    for atlas, prints in ((dt, clear), (at, solid)):
        for n, im in prints:
            out[n] = (atlas.add(im if atlas is dt else im.convert("RGB")), im.width / im.height)
    for n, c in PAINT.items():
        r = at.add(pic.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    dt.im.save(f"{a}/x7203a_decals.png")
    at.im.convert("RGB").save(f"{a}/x7203a_prints.png")
    return out
