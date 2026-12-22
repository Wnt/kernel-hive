"""Printed matter of the IBM 14V (6324-001), all drawn with Pillow: badge, model name, control sign, rating label.

The IBM letters are the traced eight-bar table of the 5160, compared with the badge and the label of the 14V. A condensed Helvetica stands
in for the label's typeface. The serial number and the date of manufacture are left blank. Sources: mon_14v.sources.md.
"""

import art

from machines.ibm5160_art import INK, csa, done, logo, sheet, write

SWATCH = {"dark": "#1a1b1c", "void": "#0a0a0b", "gap": "#3a3833", "button": "#dedacd", "cord": "#b9b4a4", "lens": "#232625", "shade": "#6f6b62"}
LABEL = "Helvetica Neue:condensed:bold"
TEXT = (52, 51, 50)
BADGE = (28.0, 20.2)


def clear(w, h, k, ink):
    im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), (*ink, 0))
    return im, art.ImageDraw.Draw(im), k * 2


def badge():
    """Capsule plate; the letters climb 34 degrees, so that they also read when the badge of a tower is turned."""
    k, (w, h) = 40, BADGE
    im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), (163, 154, 138))
    lw, q = 17.4 * k * 2, k * 2
    pic = art.Image.new("RGBA", (round(lw), round(lw * 0.4)), (88, 90, 81, 0))
    logo(art.ImageDraw.Draw(pic), 0, 0, lw, (88, 90, 81, 255))
    pic = pic.rotate(34, art.Image.BICUBIC, expand=True)
    im.paste(pic, (round(im.width / 2 + 0.2 * q - pic.width / 2), round(im.height / 2 + 0.2 * q - pic.height / 2)), pic)
    return done(im)


def model():
    """"14 V", 14.6 x 7.6 mm, traced as polygons from the squared-up photo of the flap."""
    c = (150, 141, 118)
    im, d, k = clear(14.8, 7.8, 40, c)
    c = (*c, 255)

    def poly(*p):
        d.polygon([(x * k, y * k) for x, y in p], fill=c)

    poly((1.0, 0.1), (2.4, 0.1), (2.4, 7.7), (0.9, 7.7), (0.9, 2.3), (0.05, 2.3), (0.05, 1.3), (0.7, 1.0))
    poly((5.6, 0.1), (7.35, 0.1), (7.35, 4.9), (7.95, 4.9), (7.95, 6.1), (7.35, 6.1), (7.35, 7.7), (5.95, 7.7), (5.95, 6.1), (3.95, 6.1), (3.95, 4.9))
    d.polygon([(x * k, y * k) for x, y in ((5.95, 2.3), (5.95, 4.9), (5.1, 4.9))], fill=(*c[:3], 0))
    poly((10.6, 0.1), (12.1, 0.1), (12.65, 5.6), (13.2, 0.1), (14.6, 0.1), (13.4, 7.7), (11.8, 7.7))
    return done(im)


def standby():
    """Moulded power sign: a ring with an upright bar."""
    im, d, k = clear(8.4, 8.4, 40, (120, 114, 102))
    for off, c in ((0.16, (232, 229, 220, 235)), (0.0, (112, 107, 96, 255))):
        o = 4.2 + off
        d.ellipse(((o - 3.65) * k, (o - 3.65) * k, (o + 3.65) * k, (o + 3.65) * k), outline=c, width=round(0.36 * k))
        d.line((o * k, (o - 2.5) * k, o * k, (o + 2.5) * k), fill=c, width=round(0.36 * k))
    return done(im)


def etl(d, k, x, y, r):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=TEXT)
    d.ellipse(((x - r * 0.86) * k, (y - r * 0.86) * k, (x + r * 0.86) * k, (y + r * 0.86) * k), outline=(205, 201, 194), width=round(0.14 * k))
    write(d, k, x, y + r * 0.36, r * 1.0, "ETL", LABEL, (225, 222, 214), "ms")


def vcci(d, k, x0, y0, x1, y1):
    for i, w in ((0, 0.55), (1.5, 0.4)):
        d.rounded_rectangle(((x0 + i) * k, (y0 + i) * k, (x1 - i) * k, (y1 - i) * k), radius=(1.6 - i * 0.5) * k, outline=TEXT, width=round(w * k))
    for x, c in ((-3.0, "V"), (-0.75, "C"), (0.75, "C"), (2.7, "I")):  # the two C overlap
        write(d, k, (x0 + x1) / 2 + x, (y0 + y1) / 2 + 1.3, 3.6, c, LABEL, TEXT, "ms")


def rating():
    """Rear label, 214.5 x 31.4 mm: three fields between two rules."""
    im, d, k = sheet(214.5, 31.4, (200, 196, 188), 17)
    dx, dy = -0.75, -0.55  # the figures below are measured from the corner of the recess

    def t(x, y, s, size=2.15, spec=LABEL):
        write(d, k, x + dx, y + dy, size, s, spec, TEXT)

    logo(d, (8.2 + dx) * k, (3.6 + dy) * k, 14.4 * k, TEXT)
    t(23.6, 9.4, "®", 2.6)
    t(8.3, 11.5, "Marca Registrada", 1.95)
    t(8.4, 17.4, "Machine Type:  6324 – 001")
    t(9.6, 19.8, "Date of mfg.:")
    t(8.4, 26.9, "Manufactured by International Business Machines Corporation")
    t(8.4, 29.4, "Armonk, New York, USA")
    for i, (a, b) in enumerate((("V:", "100 – 125"), ("A:", "1.7"), ("Hz:", "50  –  60"))):
        t(60.8, 5.5 + 2.45 * i, a)
        t(63.4, 5.5 + 2.45 * i, b)
    t(59.0, 17.3, "S/N:")
    t(59.0, 19.8, "P/N: 39G6234")
    for x in (78.5, 150.5):
        d.line(((x + dx) * k, (2.4 + dy) * k, (x + dx) * k, (31.2 + dy) * k), fill=TEXT, width=round(0.38 * k))
    for y, s in ((5.5, "Copyrighted code contained herein."), (7.7, "© Copyright 1993 IBM Corp. All rights reserved."), (11.3, "This device complies with Part 15 of the FCC Rules. Operation is subject"),
                 (13.7, "to the following two conditions: (1) this device may not cause harmful"), (16.2, "interference, and (2) this device must accept any interference received,"),
                 (18.6, "including interference that may cause undesired operation.")):  # fmt: skip
        t(81.5, y, s)
    vcci(d, k, 81.6 + dx, 21.5 + dy, 93.7 + dx, 30.3 + dy)
    t(95.4, 24.4, "®", 2.2)
    d.rectangle(((110.7 + dx) * k, (20.7 + dy) * k, (129.1 + dx) * k, (25.2 + dy) * k), outline=TEXT, width=round(0.35 * k))
    t(112.0, 23.8, "FCC ID: ANO6324", 2.2)
    t(94.8, 28.6, "Certified to comply with DHHS rules 21 CFR subchapter J.")
    for y, s in ((4.9, "®  Registered Trademark of International"), (7.3, "Business Machines Corporation."), (9.7, "IBM Canada Limited Registered User")):
        t(153.5, y, s)
    t(159.7, 12.9, "LISTED", 1.6)
    etl(d, k, 162.4 + dx, 16.6 + dy, 3.3)
    t(166.6, 19.4, "®", 1.9)
    csa(d, k, 177.8 + dx, 16.6 + dy, 3.0)
    t(181.4, 19.4, "®", 1.9)
    t(153.5, 26.0, "A sample of this type was tested and complied with the")
    t(153.5, 28.5, "guidelines in the Swedish document  MPR 1990: 10")
    logo(d, (197.3 + dx) * k, (2.9 + dy) * k, 13.4 * k, TEXT)
    t(211.4, 8.2, "®", 2.4)
    t(197.4, 10.6, "Marca Registrada", 1.85)
    t(210.4, 29.8, "DP", 2.3)
    return done(im)


def artwork(a):
    out = {}
    at, dt = art.Atlas(4096, 2048, bg=(150, 146, 136, 255), pad=6), art.Atlas(1024, 512, pad=6)

    def put(name, pic, atlas):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("rating", rating(), at)
    put("badge", badge(), at)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/v14_plates.png")
    put("model", model(), dt)
    put("standby", standby(), dt)
    dt.im.save(f"{a}/v14_decals.png")
    return out


__all__ = ["INK", "SWATCH", "artwork"]
