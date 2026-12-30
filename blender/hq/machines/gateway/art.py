"""Printed matter of the Gateway 2000 P5-133 desk set, drawn with Pillow: logos, badges, labels, legends, connector faces.

The three-line G is traced point by point from a straight photo (a rear plate of another Gateway display). The GATEWAY2000 letters, the
P5-133 badge and VIVITRON are Times cuts, condensed and sheared to the measured widths: stand-ins for the real faces.
The lot, serial and date fields of the labels are left blank on purpose.
"""

import math

import art
import ports

INK, GOLD = (27, 27, 30), (150, 112, 62)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#17181a", "void": "#060607", "black": "#1a1b1d", "socket": "#1d1f23", "red": "#a82a2c", "led": "#1d2320",
          "green": "#1c6b34", "yellow": "#c9bb3a", "orange": "#c4581f", "cable": "#c6c2b0", "mcord": "#b7b4a2", "seam": "#6a6557", "cord": "#77736e", "wheel": "#3c3f45",
          "rubber": "#4a4844", "groove": "#8d8570", "swivel": "#a39d8b", "wellk": "#6f6b61", "gold": "#b39a5a", "hood": "#bdb9a8",
          "white": "#d9d8d2", "chassis": "#a9b0b2", "psu": "#9aa3a7", "button": "#cfcdc3", "tray": "#d6d2c6", "caseback": "#c3c1b5", "caseedge": "#85837b", "monin": "#c6c2b3"}  # fmt: skip

G_OUT = [(330, 693), (212, 848), (290, 962), (420, 962), (458, 805)]
G_IN = [(428, 693), (302, 855), (338, 895), (363, 895), (382, 805)]


def mark(px, gold=GOLD, line=None, gap=0.035):
    """The G of three parallel strokes, px high, on a clear ground."""
    ss, k = 4, px / 269.0
    w = round(246 * k)
    im = art.Image.new("RGBA", (w * ss, px * ss), (*gold, 0))
    d = art.ImageDraw.Draw(im)

    def at(t):
        return [
            ((a + (c - a) * t - 212) * k * ss, (b + (e - b) * t - 693) * k * ss)
            for (a, b), (c, e) in zip(G_OUT, G_IN, strict=True)
        ]

    for i in range(3):
        a, b = at(i / 3 + (gap if i else 0)), at((i + 1) / 3 - (gap if i < 2 else 0))
        d.polygon([*a, *b[::-1]], fill=(*gold, 255))
        if line:
            d.line(a, fill=(*line, 255), width=ss * 2)
    return im.resize((w, px), art.Image.LANCZOS)


def letters(runs, height, ink, shear=0.2, squeeze=0.86, track=0.0, stroke=0.0):
    """runs: (text, font, size). One line of capitals on a common base line, condensed, then sheared; returned at `height` px."""
    ss = 3
    fs = [(t, art.font(f, s * ss)) for t, f, s in runs]
    big = max(s for _, _, s in runs) * ss
    im = art.Image.new("L", (round(big * 14), round(big * 1.5)), 0)
    d = art.ImageDraw.Draw(im)
    x = big * 0.4
    for t, f in fs:
        for c in t:
            d.text((x, big * 1.1), c, font=f, fill=255, anchor="ls", stroke_width=round(stroke * ss))
            x += d.textlength(c, font=f) + track * ss
    im = im.transform(
        im.size, art.Image.AFFINE, (1, shear / squeeze, -shear / squeeze * big * 1.1, 0, 1, 0), art.Image.BICUBIC
    )
    im = im.crop(im.getbbox())
    im = im.resize((round(im.width * squeeze * height / im.height), height), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


BOLD = "Times New Roman:bold"


def word(k, ink=INK):
    """GATEWAY2000 alone, 111 x 14.8 mm: broad, heavy, sloping letters that nearly touch; the figures take 36 %."""
    im = art.Image.new("RGBA", (round(111 * k), round(14.8 * k)), (*ink, 0))
    a = letters((("G", BOLD, 100), ("ATEWAY", BOLD, 80)), im.height, ink, 0.2, 1.0, -7, 1.6)
    b = letters((("2000", BOLD, 100),), im.height, ink, 0.2, 1.0, -5, 1.6)
    im.alpha_composite(a.resize((round(74 * k), im.height), art.Image.LANCZOS))
    im.alpha_composite(b.resize((round(40 * k), im.height), art.Image.LANCZOS), (im.width - round(40 * k), 0))
    return im


MARKW, MARKH, WORDX, WORDY, LOGOW = 26.8, 29.3, 30.0, 11.8, 141.0  # the G, where the word begins, the whole width


def wordmark(k=16, g=GOLD, edge=(196, 160, 104), ink=INK):
    im = art.Image.new("RGBA", (round(LOGOW * k), round(MARKH * k)), (90, 80, 60, 0))
    im.alpha_composite(mark(round(MARKH * k), g, edge))
    im.alpha_composite(word(k, ink), (round(WORDX * k), round(WORDY * k)))
    return im


def vivitron(k=30):
    """VIVITRON over a dark strip with 1572 in spaced figures, 37.6 x 11.7 mm."""
    w, h, grey = 37.6, 11.7, (66, 68, 72)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*grey, 0))
    t = letters((("V", BOLD, 100), ("IVITRON", BOLD, 80)), round(7.4 * k), grey, 0.0, 0.8, 1)
    im.alpha_composite(t.resize((round(w * k), t.height), art.Image.LANCZOS))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, round(8.2 * k), im.width, im.height), fill=(*grey, 255))
    f = art.font("Times New Roman:italic", 3.9 * k)
    for x, c in ((2.5, "1"), (13.0, "5"), (24.4, "7"), (34.8, "2")):
        d.text((x * k, 11.2 * k), c, font=f, fill=(222, 222, 214, 255), anchor="ms")
    return im


def sheet(w, h, bg, k):
    im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), bg)
    return im, art.ImageDraw.Draw(im), k * 2


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def write(d, k, x, y, size, s, spec="Helvetica", ink=INK, anchor="ls"):
    d.text((x * k, y * k), s, font=art.font(spec, size * k), fill=ink, anchor=anchor)


def model_badge():
    """P5-133, 29.6 x 29.5 mm: silver-grey, black letters with a gilt edge."""
    k = 24
    im = art.Image.new("RGBA", (round(29.6 * k), round(29.5 * k)), (176, 181, 190, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(214, 216, 220), width=round(0.35 * k))
    runs = (("P5-133", "Times New Roman", 100),)
    for dx, dy, ink in ((1.4, 1.4, (140, 104, 52)), (0, 0, (24, 22, 22))):
        t = letters(runs, round(7.8 * k), ink, 0.24, 0.8, 2)
        t = t.resize((round(23.6 * k), t.height), art.Image.LANCZOS)
        im.alpha_composite(t, (round(2.7 * k + dx * 2), round(10.2 * k + dy * 2)))
    return im


def gold_badge():
    k = 24
    im = art.Image.new("RGBA", (round(24.9 * k), round(24.3 * k)), (186, 176, 134, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(112, 103, 70), width=round(0.35 * k))
    h = round(20.0 * k)
    low, top = mark(h, (92, 84, 50)), mark(h, (232, 222, 182), gap=0.055)
    x, y = (im.width - top.width) // 2, round(2.0 * k)
    im.alpha_composite(low, (x + 11, y + 9))
    im.alpha_composite(top, (x, y))
    return im


HAND = {"i": ([(0, 0), (0, 1)], [(0, 1.38), (0, 1.42)]), "n": ([(0, 0), (0, 1)], [(0, 0.62), (0.22, 0.95), (0.45, 0.95), (0.56, 0.7), (0.56, 0)]),
        "t": ([(0.26, 1.5), (0.22, 0.25), (0.34, 0.02), (0.55, 0.05)], [(-0.02, 1.0), (0.56, 1.04)]), "l": ([(0.02, 1.65), (0, 0)],),
        "e": ([(0.05, 0.48), (0.56, 0.58), (0.5, 0.88), (0.28, 1.0), (0.06, 0.78), (0, 0.35), (0.2, 0.02), (0.55, 0.12)],),
        "s": ([(0.5, 0.88), (0.25, 1.0), (0.06, 0.78), (0.42, 0.34), (0.3, 0.02), (0, 0.1)],),
        "d": ([(0.54, 0.75), (0.28, 1.0), (0.02, 0.62), (0.06, 0.12), (0.3, 0.02), (0.54, 0.3)], [(0.56, 1.62), (0.54, 0)])}  # fmt: skip


def pentium():
    """The intel inside / pentium sticker, 15.8 x 19.4 mm on the machine, traced from A 01 and V 6NbnhbTsYHc 00m16s: blue ink on clear film.
    Coordinates are those of the enlarged photo, 40 to the millimetre."""
    k, blue = 0.7, (32, 92, 146)
    im = art.Image.new("RGBA", (round(585 * k), round(645 * k)), (*blue, 0))
    d = art.ImageDraw.Draw(im)

    def dot(x, y, r):
        d.ellipse(((x - r) * k, (y - 530 - r) * k, (x + r) * k, (y - 530 + r) * k), fill=(*blue, 255))

    for i in range(1500):  # the swirl: heavy where it starts above, tucked under itself where it ends
        t = 48 + 377 * i / 1500
        s = max(0.0, (t - 345) / 80) ** 1.3
        r = 12 + 13 * max(0.0, 1 - (t - 48) / 120) + 9 * math.exp(-(((t - 375) / 30) ** 2))
        dot(301 + (266 - 40 * s) * math.cos(math.radians(t)), 755 - (196 - 88 * s) * math.sin(math.radians(t)), r)
    for text, x, y, step in (("intel", 112, 792, 1.0), ("inside", 190, 896, 1.0)):
        for c in text:
            for run in HAND[c]:
                for (ax, ay), (bx, by) in zip(run, run[1:], strict=False):
                    for i in range(25):
                        px, py = x + 66 * (ax + (bx - ax) * i / 24), 72 * (ay + (by - ay) * i / 24)
                        dot(px, y - py - 0.19 * (px - x), 9.2)
            w = {"i": 32, "l": 34, "t": 58}.get(c, 62) * step
            x, y = x + w, y - 0.19 * w
    f = art.font("Helvetica Neue:bold", 116 * k)
    l, top, r, low = f.getbbox("pentium", anchor="ls")
    t = art.Image.new("RGBA", (r - l, low - top), (*blue, 0))
    art.ImageDraw.Draw(t).text((-l, -top), "pentium", font=f, fill=(*blue, 255), anchor="ls")
    t = t.resize((round(545 * k), t.height), art.Image.LANCZOS)
    im.alpha_composite(t, (round(5 * k), round((1112 - 530) * k + top)))
    f = art.font("Helvetica:bold", 21 * k)
    for i, c in enumerate("PROCESSOR"):
        d.text(((170 + 45 * i) * k, (1168 - 530) * k), c, font=f, fill=(*blue, 255), anchor="ms")
    return im


def ul(d, k, x, y, r):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=INK, width=round(0.3 * k))
    write(d, k, x - r * 0.62, y + r * 0.2, r * 1.05, "U", "Helvetica:bold")
    write(d, k, x + r * 0.0, y + r * 0.62, r * 1.05, "L", "Helvetica:bold")


def fit(im, k, x0, x1, y, size, s, spec="Helvetica"):
    """Text squeezed or stretched to run from x0 to x1, base line at y."""
    f = art.font(spec, size * k)
    l, _, r, _ = f.getbbox(s)
    t = art.Image.new("RGBA", (r - l + 4, round(size * 1.4 * k)), (*INK, 0))
    art.ImageDraw.Draw(t).text((2 - l, size * k), s, font=f, fill=(*INK, 255), anchor="ls")
    t = t.resize((round((x1 - x0) * k), t.height), art.Image.LANCZOS)
    im.paste(t, (round(x0 * k), round((y - size) * k)), t)


def type_label():
    """Rear label, 100.7 x 23.5 mm (turned a quarter on the machine)."""
    im, d, k = sheet(100.7, 23.5, (238, 239, 235), 14)
    for x0, x1, y, size, s in ((0.8, 29, 3.0, 2.9, "GATEWAY 2000, INC."), (32.7, 49.6, 3.0, 2.9, "MODEL NO."), (0.8, 32.7, 9.2, 2.9, "INPUT: 100-120/220-240 V."), (22, 32.7, 12.0, 2.9, "50/60Hz."),
                               (43.4, 50.0, 9.2, 2.9, "Amp."), (0.8, 6.6, 13.3, 2.9, "I.T.E."), (14.4, 25, 17.2, 2.9, "LISTED"), (14.6, 21.6, 20.3, 2.9, "8L82"), (25.0, 26.3, 20.6, 2.6, "c"), (37.4, 50, 19.6, 2.9, "E143540")):  # fmt: skip
        fit(im, k, x0, x1, y, size, s)
    for x0, x1, y, s in ((33.4, 38.6, 6.3, "BATC"), (36.2, 44.6, 13.0, "4.2/2.3")):
        fit(im, k, x0, x1, y, 3.0, s, "Arial Narrow:bold")
    fit(im, k, 45.0, 50, 22.7, 2.4, "MLC", "Times New Roman")
    ul(d, k, 9.0, 18.4, 4.2)
    ul(d, k, 31.0, 18.4, 4.2)
    d.line((51.2 * k, 0, 51.2 * k, 23.5 * k), fill=INK, width=round(0.3 * k))
    fit(im, k, 71, 82, 2.0, 1.7, "Gateway 2000")
    rows = (("This device complies with the FCC, part 15 rules. Operation is", 0, 98.6), ("subject to the following two conditions:", 0, 81), ("1) This device may not cause harmful interference", 0, 90),
            ("2) This device must accept any interference received including", 0, 98.6), ("interference that may cause undesired operation.", 2.2, 91))  # fmt: skip
    for i, (t, q, x1) in enumerate(rows):
        fit(im, k, 52.4 + q, x1, 3.9 + 1.75 * i, 1.75, t)
    fit(im, k, 52.4, 63, 13.6, 2.6, "FCC ID:")
    fit(im, k, 68, 96.6, 13.8, 3.3, "HWYTHP5133BATC", "Arial Narrow:bold")
    rows = (("Le présent appareil numérique n'émet pas de bruits radioélec-", 98.6), ("triques dépassant les limites applicables aux appareils", 98.6), ("numériques de la classe B prescrites dans le Règlement sur le", 98.6),
            ("brouillage Radioélectrique édicté par le ministère des", 98.6), ("Communication du Canada.   Made in U.S.A.", 89))  # fmt: skip
    for i, (t, x1) in enumerate(rows):
        fit(im, k, 52.4, x1, 15.8 + 1.75 * i, 1.75, t)
    return done(im)


def cpd_label():
    """Rating plate of the display, 147 x 77 mm. Serial number and date fields stay empty."""
    im, d, k = sheet(147, 77, (206, 206, 214), 13.5)
    w = round(0.35 * k)
    write(d, k, 5, 7.6, 5.0, "MODEL: CPD-15F13")
    write(d, k, 5, 13.2, 5.0, "COLOR COMPUTER DISPLAY")
    d.line((3 * k, 15.4 * k, 143 * k, 15.4 * k), fill=INK, width=w)
    write(d, k, 6, 21, 2.5, "SER. NO.")
    write(d, k, 6, 29, 2.5, "MANUFACTURED:")
    for y in (22, 30.2):
        d.rectangle((3 * k, y * k, 40 * k, (y + 4.6) * k), fill=(196, 192, 184))
    for x0, x1, t in ((48, 86, "100-120V ~  50/60Hz  1.8A"), (87, 124, "220-240V ~  50-60Hz  1.0A")):
        d.rectangle((x0 * k, 19.4 * k, x1 * k, 34.4 * k), outline=INK, width=w)
        write(d, k, x0 + 1, 23, 2.6, t)
    ul(d, k, 55.4, 28.4, 3.0)
    for i, t in enumerate(("LISTED 13C1", "INFORMATION", "TECHNOLOGY", "EQUIPMENT")):
        write(d, k, 60.4, 26.4 + 2 * i, 1.9, t)
    write(d, k, 52, 33.8, 1.7, "E73362")
    dark = (206, 206, 214)
    d.arc((75.2 * k, 25.0 * k, 82.8 * k, 32.6 * k), 40, 320, fill=INK, width=round(1.1 * k))  # CSA: a C round SA
    write(d, k, 79.4, 30.4, 3.9, "SA", "Helvetica:bold", anchor="ms")
    d.rounded_rectangle((109.6 * k, 24.4 * k, 119.4 * k, 33.4 * k), radius=1.6 * k, fill=INK)  # GS
    d.polygon(
        [(112.2 * k, 27.2 * k), (114.5 * k, 24.9 * k), (116.8 * k, 27.2 * k)], outline=dark, width=round(0.25 * k)
    )
    write(d, k, 114.5, 32.4, 6.2, "GS", "Helvetica:bold", dark, "ms")
    for r in (4.6, 3.4):
        d.ellipse(((134 - r) * k, (24.6 - r) * k, (134 + r) * k, (24.6 + r) * k), outline=INK, width=round(0.3 * k))
    d.rectangle(
        (131.4 * k, 23.0 * k, 136.6 * k, 26.4 * k), fill=(150, 150, 156)
    )  # its small letters cannot be read in the frame
    write(d, k, 6, 39.2, 2.7, "FCC ID: AK8CPD15SF1")
    left = (
        "This device complies with Part 15 of the FCC rules.",
        "Operation is subject to the following two conditions:",
        "(1) this device may not cause harmful interference, and",
        "(2) this device must accept any interference received,",
        "including interference that may cause undesired operation.",
    )
    for i, t in enumerate(left):
        write(d, k, 6, 41.8 + 2.05 * i, 1.95, t)
    for y, t in (
        (53.0, "This class B digital apparatus meets all requirements of the Canadian"),
        (54.8, "Interference-Causing Equipment Regulations."),
        (57.2, "Cet appareil numérique de la classe B respecte toutes les exigences du"),
        (59.0, "Règlement sur le matériel brouilleur du Canada."),
    ):
        write(d, k, 6, y, 1.5, t)
    for x, y, z, t in ((71, 38.4, 2.0, "Product complies with DHHS Rules-21CFR-Subchapter"), (71, 40.9, 2.0, "J-applicable at date of manufacture."), (71, 43.3, 2.0, "SONY CORPORATION"),
                       (71, 45.4, 1.7, "7-35 Kitashinagawa 6-chome, Shinagawa-Ku, Tokyo, 141 Japan"), (71, 48.4, 2.6, "VTM"), (71, 52.0, 2.0, "Product complies with radiation emitting devices"),
                       (71, 54.4, 2.0, "regulations applicable at date of manufacture."), (71, 57.2, 2.0, "Tijuana, MEXICO"), (117, 56.4, 2.4, "SCC-H01C-A"),
                       (71, 61.2, 2.0, "Die in diesem Gerät entstehenden Röntgenstrahlen werden durch"), (71, 63.4, 2.0, "die eigensichere Kathodenstrahlröhre ausreichend abgeschirmt."),
                       (71, 66.8, 2.0, "FUNKENTSTÖRT NACH DBP VFG.243/1991"), (71, 70.4, 2.0, "ASSEMBLED IN MEXICO"), (71, 72.9, 2.0, "ASSEMBLE AU MEXIQUE"),
                       (32, 71.0, 1.4, "The Energy Star emblem does not represent"), (32, 72.6, 1.4, "EPA endorsement of any product or service."), (6, 75.0, 2.0, "MANUFACTURED BY SONY CORP.")):  # fmt: skip
        write(d, k, x, y, z, t)
    d.rounded_rectangle((7 * k, 63.6 * k, 13.6 * k, 68.4 * k), radius=0.6 * k, outline=INK, width=w)
    d.rounded_rectangle((7.8 * k, 64.4 * k, 12.8 * k, 67.6 * k), radius=0.4 * k, outline=INK, width=round(0.2 * k))
    write(d, k, 10.3, 66.9, 2.2, "VCI", "Helvetica:bold", anchor="ms")
    r = 2.1
    for x in (21, 25.4):
        d.arc(((x - r) * k, (66 - r) * k, (x + r) * k, (66 + r) * k), 90, 270, fill=INK, width=round(0.6 * k))
    d.line((23.4 * k, 66 * k, 25.2 * k, 66 * k), fill=INK, width=round(0.6 * k))
    d.arc((33 * k, 61.6 * k, 45 * k, 73 * k), 185, 355, fill=INK, width=w)  # Energy Star: arch, script and star
    d.line((32.6 * k, 68.4 * k, 45.4 * k, 68.4 * k), fill=INK, width=w)
    write(d, k, 38, 67.4, 3.6, "energy", "Snell Roundhand:bold", anchor="ms")
    star5 = [
        (43.4 + q * math.sin(math.radians(36 * i)), 65.0 - q * math.cos(math.radians(36 * i)))
        for i in range(10)
        for q in ((2.1, 0.85)[i % 2],)
    ]
    d.polygon([(x * k, y * k) for x, y in star5], outline=INK, width=round(0.25 * k))
    return done(im)


def bar_label():
    """Gateway's bar code label; the bars are invented and the number is left out."""
    im, d, k = sheet(57, 9.4, (208, 208, 206), 14)
    g = mark(round(7 * k), INK)
    im.paste(art.Image.new("RGB", g.size, INK), (round(2 * k), round(1.2 * k)), g)
    x, i = 13.0, 0
    while x < 52:
        w = 0.28 + 0.28 * ((i * 7 + i // 3) % 3)
        d.rectangle((x * k, 3.6 * k, (x + w) * k, 8.4 * k), fill=INK)
        x += w + 0.3 + 0.25 * ((i * 5) % 3)
        i += 1
    return done(im)


def lot_label():
    im, d, k = sheet(64, 15.4, (238, 239, 235), 14)
    for i, s in enumerate(("LOT:", "SERIAL NO:", "MFG DATE:")):
        write(d, k, 3, 4.2 + 4.2 * i, 2.9, s, "Helvetica:bold")
    return done(im)


def ce_label():
    im, d, k = sheet(19, 12.8, (238, 239, 235), 14)
    r = 2.9
    for x in (6.2, 12.2):
        d.arc(((x - r) * k, (6.4 - r) * k, (x + r) * k, (6.4 + r) * k), 90, 270, fill=INK, width=round(0.75 * k))
    d.line((12.2 * k - r * k, 6.4 * k, 11.6 * k, 6.4 * k), fill=INK, width=round(0.75 * k))
    return done(im)


def volt_label():
    im, d, k = sheet(19.3, 7.3, (238, 239, 235), 16)
    write(d, k, 9.65, 4.7, 3.3, "115 VOLT", "Helvetica:bold", anchor="ms")
    return done(im)


def icon_label(kind):
    im, d, k = sheet(6.4, 19, (238, 239, 235), 16)
    w = round(0.32 * k)
    c = lambda *p: tuple(v * k for v in p)  # noqa: E731
    if kind == "net":  # two computers one above the other, joined to a third on the right
        for x, y in ((2.0, 8.0), (2.0, 11.0), (4.7, 9.5)):
            d.rectangle(c(x - 0.8, y - 0.9, x + 0.8, y + 0.4), outline=INK, width=w)
            d.line(c(x - 1.0, y + 0.8, x + 1.0, y + 0.8), fill=INK, width=w)
        d.line(c(2.8, 8.0, 3.4, 8.0, 3.4, 11.0, 2.8, 11.0), fill=INK, width=w)
        d.line(c(3.4, 9.5, 3.9, 9.5), fill=INK, width=w)
    elif kind == "mon":
        d.rounded_rectangle(c(1.7, 6.9, 4.7, 11.9), radius=0.5 * k, outline=INK, width=w)
    else:
        d.polygon(c(2.6, 7.7, 4.2, 9.3, 2.6, 10.9, 1.0, 9.3), outline=INK, width=w)
        d.ellipse(c(2.1, 8.8, 3.1, 9.8), fill=INK)
        d.line(c(2.6, 9.3, 5.6, 9.3), fill=INK, width=round(0.5 * k))
    return done(im)


def icon(w, h, draw, ink=(34, 34, 38), k=30, alpha=255):
    im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), (*ink, 0))
    k *= 2
    d = art.ImageDraw.Draw(im)
    draw(d, lambda *p: tuple(v * k for v in p), k, (*ink, alpha))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def moulded(im, by=2):
    """A sign raised in the plastic: no ink, only a shaded side and a lit one."""
    from PIL import ImageChops  # Blender imports this file too, and has no Pillow

    a = im.getchannel("A")
    out = art.Image.new("RGBA", im.size, (150, 148, 138, 0))
    for shift, ink, cover in ((by, (246, 245, 238), 0.75), (-by, (96, 94, 86), 0.8), (0, (200, 198, 187), 1.0)):
        q = art.Image.new("RGBA", im.size, (*ink, 0))
        q.putalpha(ImageChops.offset(a, shift, shift).point(lambda v, c=cover: round(v * c)))
        out.alpha_composite(q)
    return out


def i_com(d, c, k, q):
    t = round(0.38 * k)
    d.rounded_rectangle(c(0.2, 0.2, 7.8, 3.6), radius=0.7 * k, outline=q, width=t)
    for x in (1.2, 4.0, 6.8):
        d.line(c(x, 1.0, x, 2.8), fill=q, width=t)
    for x in (2.6, 5.4):
        d.ellipse(c(x - 0.9, 1.0, x + 0.9, 2.8), outline=q, width=t)


def i_mouse(d, c, k, q):
    t = round(0.38 * k)
    d.rounded_rectangle(c(0.2, 2.0, 3.8, 7.0), radius=0.9 * k, outline=q, width=t)
    d.line(c(0.2, 4.0, 3.8, 4.0), fill=q, width=t)
    d.line(c(2.0, 0.2, 2.0, 4.0), fill=q, width=t)


def i_keys(d, c, k, q):
    t = round(0.38 * k)
    d.rounded_rectangle(c(0.2, 0.2, 8.8, 3.8), radius=0.5 * k, outline=q, width=t)
    for r in range(3):
        for i in range(7):
            d.rectangle(c(1.1 + i, 0.75 + r * 0.7, 1.6 + i, 1.1 + r * 0.7), fill=q)
    d.rectangle(c(1.8, 2.95, 7.4, 3.3), fill=q)


def i_printer(d, c, k, q):
    """Printer from the side with a sheet, one corner folded, coming out at the top."""
    t = round(0.38 * k)
    d.polygon(c(2.0, 4.4, 2.0, 0.2, 4.9, 0.2, 6.2, 1.5, 6.2, 4.4), outline=q, width=t)
    for y in (1.9, 2.8):
        d.line(c(2.8, y, 5.2, y), fill=q, width=round(0.28 * k))
    d.line(c(2.0, 4.4, 0.2, 4.4, 0.2, 7.0, 8.2, 7.0, 8.2, 4.4, 6.2, 4.4), fill=q, width=t)
    d.line(c(1.2, 5.6, 7.2, 5.6), fill=q, width=t)


def i_power(d, c, k, q):
    t = round(0.5 * k)
    d.arc(c(0.5, 0.9, 5.5, 5.9), -55, 235, fill=q, width=t)
    d.line(c(3, 0.2, 3, 3.6), fill=q, width=t)


def i_reset(d, c, k, q):
    t = round(0.55 * k)
    d.arc(c(0.5, 0.6, 5.5, 5.6), -40, 235, fill=q, width=t)
    d.polygon(c(4.0, 0.3, 5.7, 0.5, 5.2, 2.2), fill=q)


def i_eject(d, c, k, q):
    d.line(c(0.3, 2.3, 2.0, 0.4, 3.7, 2.3, 0.3, 2.3), fill=q, width=round(0.3 * k), joint="curve")


def i_phones(d, c, k, q):
    t = round(0.35 * k)
    d.arc(c(0.4, 0.4, 4.4, 5.4), 160, 380, fill=q, width=t)
    for x in (0.4, 3.5):
        d.rounded_rectangle(c(x, 3.4, x + 1.0, 5.6), radius=0.3 * k, outline=q, width=t)


def i_wedge(d, c, k, q):
    d.line(c(0.2, 1.8, 9, 0.2, 9, 1.8, 0.2, 1.8), fill=q, width=round(0.3 * k))


def compact_disc():
    """The COMPACT disc mark, moulded in the tray door: open block letters over one base line."""
    k, ink = 40, (120, 120, 112)

    def draw(d, c, k, q):
        f = art.font("Helvetica:bold", 1.75 * k)
        for i, s in enumerate("COMPACT"):
            d.text(((3.5 + 1.22 * i) * k, 1.55 * k), s, font=f, fill=q, anchor="ls")
        w = round(0.95 * k)
        for run in (
            (2.6, 0.5, 2.6, 5.9, 0.7, 5.9, 0.7, 2.7, 2.6, 2.7),
            (4.5, 2.2, 4.5, 6.4),
            (8.6, 2.7, 6.4, 2.7, 6.4, 4.3, 8.4, 4.3, 8.4, 5.9, 6.0, 5.9),
            (12.2, 2.7, 10.2, 2.7, 10.2, 5.9, 12.2, 5.9),
        ):
            d.line(c(*run), fill=q, width=w, joint="curve")

    return icon(12.5, 6.5, draw, ink, k, 210)


def perforation(k=8):
    """36 rows of 3 and 4 holes of 3.6 mm in turn; drawn lying down: along x the rows, 214 x 24 mm."""
    im = art.Image.new("RGBA", (round(214 * k) * 2, round(24 * k) * 2), (10, 10, 11, 0))
    d, k = art.ImageDraw.Draw(im), k * 2
    for j in range(36):
        x = 3.05 + 5.94 * j
        for y in (3.0, 8.95, 14.9, 20.9) if j % 2 else (6.0, 12.0, 18.0):
            r = 1.95
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(196, 199, 192, 255))
            r = 1.8
            d.ellipse(((x - r) * k - 1.5, (y - r) * k, (x + r) * k - 1.5, (y + r) * k), fill=(9, 9, 10, 255))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def holes(nx, nz, pitch, step, k=4.6):
    """Field of staggered holes in the front plate: nx columns, every other one half a step down."""
    w, h = nx * pitch, nz * step
    im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), (10, 10, 11, 0))
    d, k = art.ImageDraw.Draw(im), k * 2
    for i in range(nx):
        for j in range(i % 2, nz, 2):
            x, z = (i + 0.5) * pitch, (j + 0.5) * step
            d.ellipse(((x - 2) * k, (z - 2) * k, (x + 2) * k, (z + 2) * k), fill=(9, 9, 10, 255))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def vga_face(w, h):
    p = [((i - 2) * 2.29 + s, z, 0.55) for s, z in ((0.57, 1.98), (-0.57, 0), (0.57, -1.98)) for i in range(5)]
    return ports.face_art(w, h, p, bg=(34, 40, 52))


def minidin_face():
    """PS/2 socket as it lies on this board: a quarter turn, the key slot towards the right."""
    p = [(x, z, 0.5) for x, z in ((-2.3, 1.0), (-2.3, -1.0), (-0.5, 2.1), (-0.5, -2.1), (1.4, 1.75), (1.4, -1.75))]
    return ports.face_art(9.6, 9.6, p, [(1.0, 0, 2.2, 1.1, (6, 6, 7)), (3.6, 0, 1.0, 0.9, (6, 6, 7))])


def svideo_face():
    """S-VID OUT as in A 15: wide key slot on top, a row of four, a row of three, a notch below."""
    p = [(x, 0.1, 0.5) for x in (-2.5, -0.85, 0.85, 2.5)] + [(x, -1.75, 0.5) for x in (-1.7, 0, 1.7)]
    return ports.face_art(9.6, 9.6, p, [(0, 2.35, 4.0, 1.3, (6, 6, 7)), (0, -4.1, 1.3, 1.0, (120, 120, 118))])


def words(rows, size, ink=INK, k=26, spec="Helvetica:italic"):
    f = art.font(spec, size * k * 2)
    probe = art.ImageDraw.Draw(art.Image.new("L", (4, 4)))
    w = max(probe.textlength(r, font=f) for r in rows) + 8
    im = art.Image.new("RGBA", (round(w), round(size * 1.05 * k * 2 * len(rows))), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    for i, r in enumerate(rows):
        d.text((w / 2, (0.84 + 1.03 * i) * size * k * 2), r, font=f, fill=(*ink, 255), anchor="ms")
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def artwork(a):
    out = {}
    at = art.Atlas(2048, 2560, bg=(150, 150, 145, 255), pad=6)
    dt = art.Atlas(2048, 2560, pad=6)

    late = []  # the decals, placed all at once at the end: tall ones first

    def put(name, pic, atlas=at):
        if atlas is dt:
            late.append((name, pic))
            return
        out[name] = (atlas.add(pic), pic.width / pic.height)

    plates = (("type", type_label()), ("lot", lot_label()), ("p5133", model_badge().resize((500, 499), art.Image.LANCZOS)), ("gbadge", gold_badge()), 
                      ("cpd", cpd_label()), ("bars", bar_label()), ("ce", ce_label()), ("volt", volt_label()), ("net", icon_label("net")), ("mon", icon_label("mon")), ("joy", icon_label("joy")),
                      ("db25", ports.face_art(39.3, 8.7, ports.rows(25))), ("vga", vga_face(17.3, 8.7)),
                      ("minidin", minidin_face()), ("svideo", svideo_face()))  # fmt: skip
    for name, pic in sorted(plates, key=lambda q: -q[1].height):  # tall ones first: fuller shelves
        put(name, pic)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/gw_plates.png")
    put("gwword", word(12), dt)
    put("gwmark", mark(330, (160, 142, 100), (112, 96, 60)), dt)
    put("gwgrey", wordmark(12, (74, 74, 74), (150, 144, 128), (62, 63, 68)), dt)  # the display carries it in dark grey
    put("perf", perforation(), dt)
    put("pentium", pentium(), dt)
    put("fp_up", holes(15, 19, 6.3, 3.05), dt)
    put("fp_low", holes(12, 34, 6.3, 3.5), dt)
    put("fp_side", holes(4, 34, 6.3, 3.5), dt)
    put("vivitron", vivitron(), dt)
    put("saving", words(("POWER", "SAVING"), 2.0, (150, 146, 134), 26, "Helvetica"), dt)
    soft = (118, 116, 106)
    for n, w, h, fn, ink in (("i_com", 8, 3.8, i_com, INK), ("i_mouse", 4, 7.2, i_mouse, INK), ("i_keys", 9, 4, i_keys, INK), ("i_print", 8.4, 7.2, i_printer, INK),
                             ("i_power", 6, 6.2, i_power, soft), ("i_reset", 6, 6.2, i_reset, soft), ("i_eject", 4, 2.7, i_eject, soft),
                             ("i_phones", 4.8, 6, i_phones, soft), ("i_wedge", 9.2, 2, i_wedge, soft)):  # fmt: skip
        pic = icon(w, h, fn, ink)
        put(n, moulded(pic) if ink == soft else pic, dt)
    put("disc", moulded(compact_disc(), 3), dt)
    cross = art.Image.new("RGBA", (64, 64), (20, 20, 22, 0))
    d = art.ImageDraw.Draw(cross)
    d.rectangle((27, 8, 37, 56), fill=(20, 20, 22, 235))
    d.rectangle((8, 27, 56, 37), fill=(20, 20, 22, 235))
    put("cross", cross, dt)
    for n, rows in (
        ("l_num", ("NUM", "LOCK")),
        ("l_caps", ("CAPS", "LOCK")),
        ("l_scroll", ("SCROLL", "LOCK")),
        ("l_prog", ("PROGRAM",)),
    ):
        put(n, words(rows, 3.0), dt)
    put("microsoft", words(("Microsoft",), 5.0, (52, 52, 54), 26, "Helvetica Neue:bold:italic"), dt)
    for n, s in (
        ("t_A", "A"),
        ("t_B", "B"),
        ("t_115", "115"),
        ("t_svid", "S-VID OUT"),
        ("t_comp", "COMP OUT"),
        ("t_I", "I"),
        ("t_O", "O"),
    ):
        put(n, words((s,), 3.0, (235, 225, 220) if n == "t_115" else INK, 26, "Helvetica:bold"), dt)
    for name, pic in sorted(late, key=lambda q: -q[1].height):
        out[name] = (dt.add(pic), pic.width / pic.height)
    dt.im.save(f"{a}/gw_decals.png")

    import keyboard as kb

    from machines.gateway import kbd as gateway_kbd

    out["keys"] = kb.legends(
        gateway_kbd.keys(), f"{a}/gw_keys.png", (52, 51, 50), "Helvetica", gateway_kbd.TOP, 10.0, (2048, 1536)
    )
    return out
