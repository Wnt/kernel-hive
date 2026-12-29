"""Printed matter of the Apple ProFile: front badges, READY plate, the two rear labels and plain colours on one sheet.

The proFile word is drawn from its own strokes, measured on a straight-on close-up of the badge; the
labels follow a straight-on photo of the rear (part 825-0114-E and 825-0113-B). The serial number is left blank.
"""

import math

import apple_art
import art
from machines.lisa_art import Sheet, rainbow

SIZE = (2048, 1088)
PANEL = (87, 82, 75)  # the paint of the rear plates: the upper strip of both labels has the same colour
PLATE = (46, 43, 38)
WHITE = (226, 226, 218)
INK = (96, 90, 82)
YELLOW = (234, 190, 62)
COLOURS = {
    "void": (8, 8, 8), "dark": (22, 22, 23), "steel": (170, 168, 160), "zinc": (176, 182, 182), "grey": (112, 110, 104), "rubber": (38, 39, 44),
    "ivory": (206, 202, 188), "ribbon": (190, 188, 180), "stripe": (92, 90, 86), "cord": (34, 32, 31), "lens": (92, 12, 12), "brass": (165, 131, 74),
    "shade": (52, 47, 40), "pinhole": (26, 25, 23), "pink": (150, 60, 50), "plate": PLATE, "gold": (190, 150, 80), "case": (203, 194, 170),
}  # fmt: skip


def word(h, ink=WHITE):
    """proFile: hollow "pro", solid "File". Drawn on the grid of the photo, 1040 x 300 units, `h` pixels high."""
    from PIL import ImageChops

    k = 2
    x0, y0, w, hh = 212, 196, 1026, 290

    def sheet():
        im = art.Image.new("L", (w * k, hh * k), 0)
        return im, art.ImageDraw.Draw(im)

    def q(*p):
        return [((x - x0) * k, (y - y0) * k) for x, y in p]

    def rect(d, a, b, c, e, fill=255):
        d.rectangle([v for p in q((a, b), (c, e)) for v in p], fill=fill)

    def oval(d, cx, cy, rx, ry, fill=255):
        d.ellipse([v for p in q((cx - rx, cy - ry), (cx + rx, cy + ry)) for v in p], fill=fill)

    out = art.Image.new("L", (w * k, hh * k), 0)

    def hollow(im, by=15):
        thin = im
        for i in range(24):
            a = math.pi * i / 12
            thin = ImageChops.darker(
                thin, ImageChops.offset(im, round(by * k * math.cos(a)), round(by * k * math.sin(a)))
            )
        return ImageChops.subtract(im, thin)

    # p: bowl first, its counter, then the stem in front of it
    bowl, d = sheet()
    rect(d, 262, 249, 325, 421)
    oval(d, 325, 335, 86, 86)
    rect(d, 285, 299, 325, 371, 0)
    oval(d, 325, 335, 36, 36, 0)
    rect(d, 220, 249, 285, 478)
    out = ImageChops.lighter(out, hollow(bowl))
    arm, d = sheet()
    rect(d, 424, 312, 490, 421)
    d.pieslice([v for p in q((424, 249), (556, 381)) for v in p], 180, 270, fill=255)
    rect(d, 489, 249, 533, 300)
    out = ImageChops.lighter(out, hollow(arm))
    ring, d = sheet()
    oval(d, 632, 335, 98, 88)
    oval(d, 632, 335, 48, 44, 0)
    out = ImageChops.lighter(out, hollow(ring, 14))
    d = art.ImageDraw.Draw(out)
    d.pieslice([v for p in q((741, 203), (861, 323)) for v in p], 180, 270, fill=255)
    rect(d, 741, 262, 805, 425)
    rect(d, 800, 203, 859, 251)
    rect(d, 800, 304, 859, 353)
    rect(d, 879, 250, 941, 425)
    rect(d, 965, 203, 1028, 425)
    d.pieslice([v for p in q((1040, 250), (1216, 426)) for v in p], 90, 270, fill=255)
    d.pieslice([v for p in q((1098, 297), (1180, 378)) for v in p], 90, 270, fill=0)
    d.polygon(q((1126, 250), (1230, 250), (1230, 292), (1192, 364), (1138, 364), (1176, 298), (1126, 298)), fill=255)
    rect(d, 1127, 378, 1228, 425)
    pic = art.Image.new("RGBA", out.size, (*ink, 0))
    pic.putalpha(out)
    return pic.resize((round(w * h / hh), h), art.Image.LANCZOS)


def badge(k=18):
    im = art.Image.new("RGBA", (round(45 * k), round(16.6 * k)), (*PLATE, 255))
    pic = word(round(9.65 * k))
    im.alpha_composite(pic, (round(5.55 * k), round(3.8 * k)))
    return im


def apple(k=18):
    n = round(16.5 * k)
    im = art.Image.new("RGBA", (n, n), (*PLATE, 255))
    s = round(14.2 * k)
    pic = rainbow(s)
    im.paste(pic, ((n - s) // 2 + round(0.2 * k), round(1.0 * k)), apple_art.apple_mask(s))
    return im


def ready(k=20):
    s = Sheet(16.2, 16.4, k, PLATE)
    pic = art.text("READY", "Nimbus Sans:bold", round(2.95 * k * 1.372), WHITE, 0)
    pic = pic.crop(pic.getbbox()).resize((round(12.8 * k), round(2.95 * k)), art.Image.LANCZOS)
    s.im.alpha_composite(pic, (round(1.7 * k), round(4.4 * k)))
    return s.im


def ul(s, x, y, r):
    s.ring(x, y, r, 0.12, INK)
    s.text(x - 0.85, y + 0.7, "U", 2.5, False, INK, "ms")
    s.text(x + 1.1, y + 1.6, "L", 2.5, False, INK, "ms")


def rating(k=11):
    """151 x 33 mm: black-grey strip with the word, then the sand-coloured field."""
    s = Sheet(151, 33, k, PANEL)
    s.im.alpha_composite(word(round(6.3 * k)), (round(1.5 * k), round(0.9 * k)))
    s.text(23.6, 2.6, "TM", 1.3, True, WHITE)
    s.apple(141.2, 0.5, 6.4, WHITE)
    s.d.rectangle((0, 8.6 * k, 151 * k, 33 * k), fill=(201, 192, 168))
    s.text(1.4, 11.6, "Model Number", 1.55, False, INK)
    s.text(27, 11.6, "Serial Number", 1.55, False, INK)
    s.text(1.4, 16.8, "A9M0005", 2.6, False, INK)
    for i, t in enumerate(("Apple Computer, Inc.", "Cupertino, CA 95014", "Made in USA")):
        s.text(75, 11.8 + 2.35 * i, t, 1.45, False, INK, "ms")
    s.line((1.2, 18.5), (148, 18.5), w=0.75, ink=(238, 236, 226))
    s.line((93.4, 8.6), (93.4, 18.5), w=0.75, ink=(238, 236, 226))
    s.text(148.2, 15.6, "FCC ID: BCG9GRA9M0005", 2.95, False, INK, "rs")
    # approval marks
    s.d.arc([v * k for v in (12, 20.2, 18.4, 26.6)], 48, 312, fill=INK, width=round(0.6 * k))
    s.text(15.4, 24.8, "SA", 2.7, True, INK, "ms")
    s.ring(20, 23.4, 0.8, 0.1, INK)
    ul(s, 27.8, 23.4, 3.35)
    s.text(27.8, 28.6, "LISTED", 1.1, False, INK, "ms")
    s.text(27.8, 30.4, "126Z", 1.1, False, INK, "ms")
    for i, t in enumerate(("OFFICE", "EQUIPMENT", "120V 60Hz 1A")):
        s.text(49.4, 23.4 + 2.9 * i, t, 1.95, False, INK, "ms")
    s.text(59.6, 29.2, "B1", 1.2, False, INK)
    for i, t in enumerate(("Certified to comply with the limits for a Class B computing device pursuant to",
                           "Subpart J of Part 15 of FCC Rules. See instructions if interference to radio",
                           "reception is suspected.")):  # fmt: skip
        s.text(70.4, 21.8 + 2.45 * i, t, 1.42, False, INK)
    s.text(148, 30.6, "825-0114-E", 1.35, False, INK, "rs")
    return s.im


def caution(k=11):
    """108.8 x 32 mm."""
    s = Sheet(108.8, 32, k, PANEL)
    f = art.font("Nimbus Sans:bold", 4.5 * k * 1.372)
    s.d.text(
        (7.4 * k, 5.9 * k), "Caution", font=f, fill=YELLOW, anchor="ls", stroke_width=round(0.1 * k), stroke_fill=YELLOW
    )
    s.d.rectangle((0, 8.2 * k, 108.8 * k, 32 * k), fill=(208, 206, 192))
    out, inn = [(21.4, 12.0), (29.0, 25.2), (13.8, 25.2)], [(21.4, 15.9), (25.6, 23.2), (17.2, 23.2)]
    s.d.polygon([(x * k, y * k) for x, y in out], fill=YELLOW)
    s.d.polygon([(x * k, y * k) for x, y in inn], fill=(208, 206, 192))
    s.text(7.0, 28.6, "825-0113-B", 1.3, True, INK)
    s.line((45.8, 8.2), (45.8, 32), w=0.35, ink=INK)
    s.line((54.8, 18.4), (108.8, 18.4), w=0.35, ink=INK)
    for y, t in ((13.2, "Delicate Instrument"), (16.6, "Handle with Care"), (22.2, "Connect this unit"), (25.5, "only to specified"),
                 (28.8, "Apple Computer interface")):  # fmt: skip
        s.text(54.8, y, t, 2.25, True, INK)
    return s.im


def rocker(k=10):
    """The words on the mains switch, 11 x 25 mm."""
    s = Sheet(11, 25, k, (24, 24, 25))
    s.text(5.6, 8.6, "ON", 1.8, True, WHITE, "ms")
    s.text(5.2, 22.4, "OFF", 1.8, True, WHITE, "ms")
    return s.im


def ribbon(k=8):
    """Flat cable, 32 mm of 25 conductors across the picture, the first one marked."""
    im = art.Image.new("RGB", (32 * k, 16), (193, 191, 183))
    d = art.ImageDraw.Draw(im)
    for i in range(26):
        x = (0.1 + i * 31.8 / 25) * k
        d.line((x, 0, x, 16), fill=(142, 140, 134), width=2)
    d.rectangle((2, 0, 1.2 * k, 16), fill=(120, 118, 112))
    return im


def artwork(a):
    at = art.Atlas(*SIZE)
    out = {}
    for name, pic in (("badge", badge()), ("apple", apple()), ("ready", ready()), ("rating", rating()), ("caution", caution()),
                      ("rocker", rocker()), ("ribbon", ribbon())):  # fmt: skip
        out[name] = (at.add(pic), pic.width / pic.height)
    out["swatch"] = {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/lisapro_sheet.png")
    return out
