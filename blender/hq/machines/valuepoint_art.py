"""Printed and moulded marks of the IBM PS/ValuePoint 466DX2/D desk set, drawn with Pillow.

The eight-bar IBM letters are traced: LOGO holds the measured edges of every bar in thousandths of the
width (the same table as in ibm5160_art.py). Small text is set in Nimbus Sans, a Helvetica cut, with the
real wording and line breaks. Serial numbers and dates are left out. Sources: valuepoint.sources.md.
"""

import math
import random

import art

from machines.deskpro386_art import Sheet
from machines.deskpro386_art import gs_mark as solid_gs

INK, PAPER, BLUE = (30, 31, 35), (222, 221, 212), (42, 56, 114)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"black": "#1d1e21", "void": "#070708", "dark": "#2a2b2e", "socket": "#222326", "teal": "#2f4650", "red": "#b5231f", "ledoff": "#26282a",
          "green": "#8fd43c", "gold": "#b7995a", "rubber": "#3a3936", "thumb": "#6b3a2f", "vcable": "#4a4f52", "kcable": "#777262", "mcable": "#c9c3b4",
          "beige": "#cbbf9c", "beigelow": "#a89d7c", "button": "#dedbd0", "blank": "#a7a69f", "wire": "#8f3a34", "floor": "#c9c3b0", "led": "#9adf3e",
          "mseat": "#878a81", "joint": "#8c7e6b", "tin": "#f1f2ef", "lockface": "#a6aaac", "bar": "#a39d8c"}  # fmt: skip

# bar by bar: (x at top left, x at top right, x at bottom right, x at bottom left)
_I = [[(0, 173, 173, 0)]] * 2 + [[(43, 131, 131, 43)]] * 4 + [[(0, 173, 173, 0)]] * 2
_B = [
    [(213, 415, 476, 213)], [(213, 500, 516, 213)], [(255, 348, 348, 255), (425, 520, 520, 425)], [(255, 503, 474, 255)],
    [(255, 472, 502, 255)], [(255, 348, 348, 255), (425, 520, 522, 425)], [(213, 518, 508, 213)], [(213, 482, 420, 213)],
]  # fmt: skip
_M = [
    [(551, 694, 703, 551), (857, 1000, 1000, 848)], [(551, 716, 725, 551), (836, 1000, 1000, 827)],
    [(594, 737, 746, 594), (815, 957, 957, 806)], [(594, 758, 767, 594), (793, 957, 957, 784)],
    [(594, 680, 680, 594), (696, 855, 843, 708), (866, 957, 957, 866)],
    [(594, 680, 680, 594), (717, 833, 821, 729), (866, 957, 957, 866)],
    [(551, 680, 680, 551), (738, 811, 800, 750), (866, 1000, 1000, 866)],
    [(551, 680, 680, 551), (759, 790, 777, 773), (866, 1000, 1000, 866)],
]  # fmt: skip
LOGO = [i + b + m for i, b, m in zip(_I, _B, _M, strict=True)]


def logo(d, x, y, w, ink, bar=0.0275):
    """IBM, w wide, its top left corner at x, y (pixels). `bar` is the height of a bar."""
    p, h = w * 0.0527, w * bar
    for r, bars in enumerate(LOGO):
        for a, b, c, e in bars:
            t = y + r * p
            d.polygon([(x + v * w / 1000, t + u) for v, u in ((a, 0), (b, 0), (c, h), (e, h))], fill=ink)


def sheet(w, h, bg, k):
    """A label blank at 2x."""
    mode = "RGBA" if len(bg) == 4 else "RGB"
    im = art.Image.new(mode, (round(w * k) * 2, round(h * k) * 2), bg)
    return im, art.ImageDraw.Draw(im), k * 2


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def write(d, k, x, y, size, s, spec="Nimbus Sans", ink=INK, anchor="ls"):
    """Text with cap height size*0.72; x, y in mm at the base line."""
    d.text((x * k, y * k), s, font=art.font(spec, size * k), fill=ink, anchor=anchor)


def slanted(w, h, k, bg, deg, paint):
    """Capsule face whose lettering climbs `deg`: paint(d, k) draws it level round the middle."""
    n = round(math.hypot(w, h) * k) * 2
    im = art.Image.new("RGB", (n, n), bg)
    paint(art.ImageDraw.Draw(im), k * 2, n / 2)
    im = im.rotate(deg, art.Image.BICUBIC)
    a, b = round(w * k), round(h * k)
    return done(im.crop((n // 2 - a, n // 2 - b, n // 2 + a, n // 2 + b)))


def badge_case():
    """PS/ValuePoint capsule, 34 x 24.6 mm: raised blue letters on warm grey."""

    def paint(d, k, c):
        for dx, dy, ink in ((0.12, 0.14, (44, 50, 92)), (-0.08, -0.1, (150, 158, 186)), (0, 0, BLUE)):
            logo(d, c + (-13.0 + dx) * k, c + (-5.9 + dy) * k, 22.6 * k, ink, 0.034)
            d.text((c + (-6.5 + dx) * k, c + (7.0 + dy) * k), "PS/ValuePoint", font=art.font("Nimbus Sans", 3.14 * k), fill=ink, anchor="ls", stroke_width=round(0.09 * k), stroke_fill=ink)

    return slanted(34, 24.6, 24, (178, 176, 162), 36, paint)


def badge_8513(front):
    """Capsules of the display: 28 x 20.5 mm in front (raised, light), 27 x 20 mm behind (printed)."""

    def paint(d, k, c):
        ink = (222, 224, 218) if front else (226, 224, 214)
        if front:
            logo(d, c + (-9.7 + 0.12) * k, c + (-5.6 + 0.15) * k, 18.6 * k, (120, 122, 115), 0.034)
        logo(d, c + (-9.3 if not front else -9.7) * k, c + (-4.6 if not front else -5.6) * k, (17.2 if not front else 18.6) * k, ink, 0.031)
        f = art.font("Nimbus Sans", (1.75 if front else 3.4) * k)
        if front:
            d.text((c - 8.4 * k, c + 4.4 * k), "Personal System/2", font=f, fill=ink, anchor="ls")
            d.text((c - 8.4 * k, c + 6.5 * k), "Color Display", font=f, fill=ink, anchor="ls")
        else:
            d.text((c + 0.7 * k, c + 5.9 * k), "8513", font=f, fill=ink, anchor="ls")

    return slanted(*((28, 20.5) if front else (27, 20)), 24, (126, 129, 122) if front else (122, 122, 114), 34, paint)


def badge_kbd():
    def paint(d, k, c):
        logo(d, c - 8.9 * k, c - 3.5 * k, 17.6 * k, (34, 35, 39), 0.028)

    return slanted(27, 19, 24, (200, 199, 190), 36, paint)


def ul(d, k, x, y, r):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=INK, width=round(0.3 * k))
    write(d, k, x - r * 0.62, y + r * 0.2, r * 1.05, "U", "Nimbus Sans:bold")
    write(d, k, x - r * 0.02, y + r * 0.6, r * 1.05, "L", "Nimbus Sans:bold")
    write(d, k, x + r * 0.85, y + r * 1.15, r * 0.5, "®")


def csa(d, k, x, y, r):
    """The CSA mark: a heavy C round S and A."""
    d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 42, 318, fill=INK, width=round(r * 0.32 * k))
    write(d, k, x - r * 0.62, y + r * 0.36, r * 1.05, "S", "Nimbus Sans:bold")
    write(d, k, x - r * 0.02, y + r * 0.36, r * 1.05, "A", "Nimbus Sans:bold")


def ce(d, k, x, y, h):
    """The CE letters: circle segments, h high, their left edge at x and top at y."""
    r, t = h / 2, h * 0.2
    for i, cx in enumerate((x + r, x + r + h * 0.82)):
        d.arc(((cx - r) * k, y * k, (cx + r) * k, (y + h) * k), 66, 294, fill=INK, width=round(t * k))
        if i:
            d.line(((cx - r + t) * k, (y + r) * k, (cx + 0.12 * h) * k, (y + r) * k), fill=INK, width=round(t * k))


def ringed(d, k, x, y, r, s, size):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=INK, width=round(0.3 * k))
    write(d, k, x, y + size * 0.36, size, s, "Nimbus Sans:bold", anchor="ms")


def gs_mark(d, k, x, y, h):
    """Geprueftes Sicherheit mark: a heavy italic G and S."""
    d.rounded_rectangle((x * k, y * k, (x + h * 1.42) * k, (y + h) * k), 0.5 * k, outline=INK, width=round(0.25 * k))
    write(d, k, x + 0.06 * h, y + h * 0.92, h * 0.92, "G", "Nimbus Sans:bold:italic")
    write(d, k, x + h * 0.7, y + h * 0.76, h * 0.92, "S", "Nimbus Sans:bold:italic")


def fitted(im, k, box, s, climb=0.0, mirror=False, heavy=0, ink=INK):
    """Bold capitals pressed into a box (mm); `climb` lifts the right end by that share of the width."""
    f = art.font("Nimbus Sans:bold", 200)
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=heavy)
    m = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(m).text((-x0, -y0), s, font=f, fill=255, stroke_width=heavy)
    if mirror:
        m = m.transpose(art.Image.FLIP_LEFT_RIGHT)
    w, h = round((box[2] - box[0]) * k), round((box[3] - box[1]) * k)
    up = round(climb * w)
    m = m.resize((w, h - up), art.Image.LANCZOS)
    if climb:
        m = m.transform((w, h), art.Image.AFFINE, (1, 0, 0, climb, 1, -up), art.Image.BICUBIC)
    im.paste(ink, (round(box[0] * k), round(box[1] * k)), m)


def bars(d, k, x0, x1, y0, y1, seed):
    rnd, x = random.Random(seed), x0
    while x < x1:
        w = rnd.choice((0.33, 0.33, 0.8))
        d.rectangle((x * k, y0 * k, min(x + w, x1) * k, y1 * k), fill=INK)
        x += w + rnd.choice((0.35, 0.35, 0.8))


def type_label():
    """Rear label of the 6384 model 933, 97 x 50.5 mm; the serial number is left blank."""
    im, d, k = sheet(97, 50.5, PAPER, 17)
    b = "Nimbus Sans:bold"
    logo(d, 3.4 * k, 3.2 * k, 9.6 * k, INK)
    write(d, k, 13.2, 7.2, 1.7, "®")
    for i, t in enumerate(("Registered Trademark of", "International Business", "Machines Corporation")):
        write(d, k, 4.0, 9.7 + 1.5 * i, 1.62, t, b)
    d.line((4 * k, 14.0 * k, 20.5 * k, 14.0 * k), fill=INK, width=round(0.2 * k))
    write(d, k, 4.0, 16.0, 1.62, "Marca Registrada", b)
    for i, t in enumerate(("110 – 120V   ~", "4A", "200 – 240V   ~", "2A", "50/60 Hz")):
        write(d, k, 4.8, 21.6 + 1.95 * i, 2.1, t)
    ce(d, k, 5.4, 34.0, 5.4)
    write(d, k, 14.6, 39.8, 3.6, "94", b)
    gs_mark(d, k, 19.4, 34.2, 5.0)
    d.ellipse((5.0 * k, 43.0 * k, 11.0 * k, 46.6 * k), outline=INK, width=round(0.25 * k))
    write(d, k, 8.0, 45.6, 2.0, "ÖVE", b, anchor="ms")
    d.rectangle((14.6 * k, 42.0 * k, 22.6 * k, 47.4 * k), outline=INK, width=round(0.35 * k))
    d.rounded_rectangle((15.5 * k, 42.9 * k, 21.7 * k, 46.5 * k), 0.8 * k, outline=INK, width=round(0.25 * k))
    write(d, k, 18.6, 45.7, 2.5, "VCCI", b, anchor="ms")
    x = 27.4
    for y, s, t in ((5.0, 2.12, "Assembled by"), (6.95, 2.12, "International Business Machines Corporation"), (8.9, 2.12, "Armonk, New York"),
                    (12.8, 1.86, "COPYRIGHTED CODE AND PARTS CONTAINED HEREIN."), (14.8, 1.86, "© COPYRIGHT 1981, 1993 IBM CORP. ALL RIGHTS RESERVED"),
                    (18.4, 1.98, "This device complies with Part 15 of the FCC Rules."), (20.2, 1.98, "Operation is subject to the following two conditions:"),
                    (22.0, 1.98, "(1) this device may not cause harmful interference, and"), (23.8, 1.98, "(2) this device must accept  any interference received,"),
                    (25.6, 1.98, "including interference that may cause undesired operation.")):  # fmt: skip
        write(d, k, x, y, s, t, b)
    write(d, k, 52.0, 8.9, 2.12, "Assembled In USA", b)
    write(d, k, x, 30.1, 2.12, "FCC ID:  ANO6384", b)
    write(d, k, x, 34.7, 2.3, "S/N", b)
    write(d, k, 73.0, 30.1, 2.12, "Machine Type", b, anchor="rs")
    write(d, k, 76.0, 30.1, 2.5, "6384", b)
    write(d, k, 73.0, 34.7, 2.12, "Model Number", b, anchor="rs")
    write(d, k, 76.0, 34.7, 2.5, "933", b)
    bars(d, k, 27.6, 77.5, 38.8, 46.6, 6384)
    csa(d, k, 78.4, 6.4, 3.1)
    ul(d, k, 88.6, 6.4, 3.5)
    for i, t in enumerate(("LISTED", "EDP Equip.", "167G")):
        write(d, k, 85.0, 12.4 + 1.9 * i, 1.98, t, b)
    fitted(im, k, (85.0, 21.2, 92.8, 26.2), "NOM")
    d.line((85 * k, 20.4 * k, 93 * k, 20.4 * k), fill=INK, width=round(0.3 * k))
    d.line((85 * k, 27 * k, 93 * k, 27 * k), fill=INK, width=round(0.3 * k))
    for i, t in enumerate(("D", "FI", "N", "S")):
        ringed(d, k, 86.4 + 5.6 * (i % 2), 30.6 + 5.6 * (i // 2), 2.45, t, 3.0)
    write(d, k, 94.6, 49.2, 1.3, "DP", b, anchor="rs")
    return done(im)


def port_icon(d, k, x, y, kind, ink=INK):
    """The signs over the rear connectors, about 8 mm wide round x, y."""
    w = round(0.5 * k)

    def ln(*p):
        d.line([((x + a) * k, (y + b) * k) for a, b in p], fill=ink, width=w, joint="curve")

    def bx(a, b, c, e, r=0.0):
        d.rounded_rectangle(((x + a) * k, (y + b) * k, (x + c) * k, (y + e) * k), max(r * k, 1), outline=ink, width=w)

    if kind == "kbd":
        bx(-4.3, -2.5, 4.3, 2.5)
        for j in range(3):
            for i in range(7):
                q = 0.36
                if j < 2 or i in (0, 6):
                    a, b = -3.0 + i, -1.3 + 1.25 * j
                    d.rectangle(((x + a - q) * k, (y + b - q) * k, (x + a + q) * k, (y + b + q) * k), fill=ink)
        ln((-1.9, 1.2), (1.9, 1.2))
    elif kind == "mouse":
        bx(-2.2, -2.2, 2.2, 3.0, 2.0)
        d.rectangle(((x - 2.2) * k, (y - 2.2) * k, (x + 2.2) * k, y * k), fill=ink)
        d.rectangle(((x - 1.7) * k, (y - 1.7) * k, (x + 1.7) * k, (y + 0.1) * k), fill=(232, 233, 219))
        for s in (-1, 1):  # two small buttons, apart from each other and from the outline
            d.rectangle(((x + s * 0.8 - 0.38) * k, (y - 1.2) * k, (x + s * 0.8 + 0.38) * k, (y - 0.1) * k), fill=ink)
        ln((0, -3.4), (0, -2.2))
    elif kind == "serial":
        for s in (-1, 1):  # two square waves, one mirrored under the other
            p = [(-4.0, 0.5), (-2.6, 0.5), (-2.6, 2.4), (-1.1, 2.4), (-1.1, 0.5), (1.1, 0.5), (1.1, 2.4), (2.6, 2.4), (2.6, 0.5), (4.0, 0.5)]
            ln(*[(a, s * (b + 0.35)) for a, b in p])
    elif kind == "printer":
        ln((-1.7, 0.6), (-1.7, -3.1), (0.7, -3.1), (1.9, -1.9), (1.9, 0.6))
        ln((0.6, -3.1), (0.6, -1.8), (1.9, -1.8))
        ln((-1.7, 0.4), (-3.2, 0.4), (-3.2, 2.6), (3.2, 2.6), (3.2, 0.4), (1.9, 0.4))
        ln((-3.2, 1.3), (3.2, 1.3))
        ln((4.2, 2.9), (4.2, 2.0))
    else:
        bx(-2.7, -2.5, 2.7, 2.5, 1.2)
        for s in (-1, 1):
            ln((s * 4.0, -2.4), (s * 4.0, 2.4))


def port_strip():
    """Cream strip over the connectors, 190 x 11 mm; u runs from its left end."""
    im, d, k = sheet(190, 11, (232, 233, 219), 14)
    for u, kind in ((8, "kbd"), (26, "mouse"), (52, "serial"), (84.5, "serial"), (130, "printer"), (175, "screen")):
        port_icon(d, k, u, 5.4, kind)
    for u, t in ((45.4, "B"), (77.9, "A")):
        write(d, k, u, 7.0, 4.9, t, anchor="ms")
    return done(im)


def label_8513():
    """Rear label of the 8513 model 002, 67 x 76 mm; the serial number panel is left out."""
    im, d, k = sheet(67, 76, (214, 205, 180), 12)
    s = 2.75
    for i, t in enumerate(("Manufactured by", "IBM United Kingdom Ltd", "Greenock", "Scotland", "United Kingdom")):
        write(d, k, 1.8, 4.3 + 2.9 * i, s, t)
    write(d, k, 34.4, 4.3, s, "Type/Model 8513002")
    logo(d, 1.9 * k, 18.0 * k, 16.4 * k, INK, 0.036)
    write(d, k, 18.8, 25.6, 2.6, "®")
    for i, t in enumerate(("200-240 V~", "0.7 A", "50 Hz")):
        write(d, k, 1.8, 29.4 + 3.05 * i, s, t)
    # the TUV Rheinland mark: heavy letters climbing to the right
    fitted(im, k, (32.4, 16.2, 45.4, 27.0), "TÜV", 0.16, heavy=13)
    write(d, k, 34.6, 29.3, 1.8, "RHEINLAND", "Nimbus Sans:bold")
    d.rounded_rectangle((47.6 * k, 16.4 * k, 62.6 * k, 30.4 * k), 3 * k, outline=(120, 116, 100), width=round(0.2 * k))
    mark = Sheet(16, 14, k, (214, 205, 180))
    solid_gs(mark, 1.2, 0.4, 0.113)
    im.paste(mark.im.crop((0, 0, 14 * mark.k, 12 * mark.k)).resize((14 * k, 12 * k), art.Image.LANCZOS), (round(48.2 * k), round(17.4 * k)))
    for i, t in enumerate(("S", "D", "N", "FI")):
        ringed(d, k, 34.8 + 8.35 * i, 33.4, 2.45, t, 3.0)
    write(d, k, 1.8, 40.4, 2.85, "DESIGN PROTECTION APPLIED FOR")
    for i, t in enumerate(("Die in diesem Geraet entstehende", "Roentgenstrahlung ist ausreichend", "abgeschirmt. Beschleunigungsspannung", "max. 28 kV")):
        write(d, k, 1.8, 54.6 + 3.5 * i, 2.98, t)
    write(d, k, 18.4, 70.2, 3.4, "BW/257/86/Roe")
    return done(im)


def label_kbd():
    """Underside label of the keyboard, 105 x 50 mm; identity number and date are left out."""
    im, d, k = sheet(105, 50, (214, 211, 198), 9)
    for i, (t, v) in enumerate((("Part No", "1391401"), ("ID No", ""), ("Date", ""), ("Plt No", "F4"))):
        write(d, k, 5, 9.6 + 5.6 * i, 4.3, t)
        write(d, k, 25, 10.4 + 5.6 * i, 5.4, v, "Courier")
    write(d, k, 39, 26.4, 4.0, "Model")
    write(d, k, 55, 27.2, 5.4, "M", "Courier")
    logo(d, 73 * k, 3.6 * k, 23.5 * k, INK, 0.034)
    write(d, k, 97.4, 13.4, 2.8, "®")
    ul(d, k, 80, 17.6, 2.6)
    csa(d, k, 89, 17.6, 2.6)
    write(d, k, 70, 25.6, 3.5, "© IBM Corp. 1984", "Nimbus Sans:bold")
    return done(im)


def contacts(pins, w, h, k=22):
    """Face of a female D connector; three rows of five for the HD-15."""
    im, d, k = sheet(w, h, (26, 27, 30), k)
    if pins == 15:
        spots = [((i - 2) * 2.29 + (0.6 if j != 1 else -0.55), (j - 1) * 1.98) for j in range(3) for i in range(5)]
    else:
        spots = [((i - (n - 1) / 2) * 2.77, (j - 0.5) * 2.84) for j, n in enumerate((13, 12)) for i in range(n)]
    for x, y in spots:
        for r, c in ((0.85, (62, 63, 68)), (0.68, (4, 4, 5))):
            d.ellipse(((w / 2 + x - r) * k, (h / 2 + y - r) * k, (w / 2 + x + r) * k, (h / 2 + y + r) * k), fill=c)
    return done(im)


def socket6():
    """Face of the 6-pin socket, 10 mm: black well, dark grey insert, key slot on top, square holes."""
    im, d, k = sheet(10, 10, (9, 9, 10), 20)
    d.ellipse([c * k for c in (0.85, 0.85, 9.15, 9.15)], fill=(82, 85, 90))
    for x, z, a, b in ((0, 3.6, 0.85, 0.85), (0, 0.65, 0.72, 1.0), (-2.15, 1.15, 0.6, 0.6), (2.15, 1.15, 0.6, 0.6), (-2.5, -0.85, 0.6, 0.6), (2.5, -0.85, 0.6, 0.6),
                       (-1.05, -2.6, 0.6, 0.6), (1.05, -2.6, 0.6, 0.6)):  # fmt: skip
        d.rectangle([c * k for c in (5 + x - a, 5 - z - b, 5 + x + a, 5 - z + b)], fill=(4, 4, 5))
    return done(im)


# --- see-through marks -----------------------------------------------------


def clear(w, h, k):
    return sheet(w, h, (128, 128, 128, 0), k)


def text_blue():
    im, d, k = clear(36, 8, 24)
    write(d, k, 1, 6.3, 6.35, "466DX2/D", ink=(66, 78, 146, 255))
    return done(im)



def curve(pts, n=10):
    """Smooth line through the points (Catmull-Rom), any number of values a point."""
    q = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - E) * t * t + (3 * B - A - 3 * C + E) * t**3) for A, B, C, E in zip(a, b, c, e, strict=True)))
    return [*out, tuple(pts[-1])]


def relief(w, h, k, paint, light=(250, 248, 238, 150), low=(52, 50, 42, 165), body=(126, 122, 108, 70)):
    """A sign moulded in the plastic: a lit upper edge and a shaded lower one."""
    im, d, k = clear(w, h, k)
    for o, ink in ((-0.13, light), (0.13, low), (0, body)):
        lay, e, _ = clear(w, h, k / 2)
        paint(e, k, o, ink)
        im = art.Image.alpha_composite(im, lay)
    return done(im)


def sign(kind):
    """Moulded signs of the case front: padlock, fixed disk, power."""

    def paint(d, k, o, ink):
        t = round(0.68 * k)

        def p(*q):
            return [((a + o) * k, (b + o) * k) for a, b in q]

        if kind == "lock":
            d.rectangle([c for q in p((1.0, 4.6), (4.6, 7.6)) for c in q], outline=ink, width=t)
            d.line(p((4.4, 4.6), (4.4, 2.6)), fill=ink, width=t)
            d.arc([c for q in p((4.2, 0.9), (7.2, 4.2)) for c in q], 180, 360, fill=ink, width=t)
            d.line(p((7.0, 2.6), (7.0, 3.8)), fill=ink, width=t)
        elif kind == "disk":
            d.arc([c for q in p((1.6, 0.9), (6.4, 2.9)) for c in q], 0, 360, fill=ink, width=t)
            d.line(p((1.8, 1.9), (1.8, 6.4)), fill=ink, width=t)
            d.line(p((6.2, 1.9), (6.2, 6.4)), fill=ink, width=t)
            d.arc([c for q in p((1.6, 5.4), (6.4, 7.4)) for c in q], 0, 180, fill=ink, width=t)
        elif kind == "power":
            d.ellipse([c for q in p((0.8, 0.8), (7.2, 7.2)) for c in q], outline=ink, width=t)
            d.line(p((4, 2.2), (4, 5.8)), fill=ink, width=t)
        elif kind == "sun":
            d.ellipse([c for q in p((2.6, 2.6), (5.4, 5.4)) for c in q], outline=ink, width=t)
            for i in range(8):
                a = math.radians(45 * i)
                d.line(p(*[(4 + r * math.cos(a), 4 + r * math.sin(a)) for r in (2.2, 3.4)]), fill=ink, width=t)
        elif kind == "contrast":
            d.ellipse([c for q in p((1.6, 1.6), (6.4, 6.4)) for c in q], outline=ink, width=t)
            d.line(p((4, 1.8), (4, 6.2)), fill=ink, width=round(1.4 * t))
        elif kind == "off":
            d.ellipse([c for q in p((1.6, 1.6), (6.4, 6.4)) for c in q], outline=ink, width=t)
        elif kind == "on":
            d.line(p((4, 1.8), (4, 6.2)), fill=ink, width=t)

    return relief(8, 8, 18, paint)


def mouse_logo():
    return relief(19, 8, 20, lambda d, k, o, ink: logo(d, (0.7 + o) * k, (0.6 + o) * k, 17.4 * k, ink, 0.03), light=(255, 252, 240, 130), low=(112, 98, 78, 120), body=(178, 168, 148, 50))


def rating():
    def paint(d, k, o, ink):
        d.text(((0.4 + o) * k, (3.1 + o) * k), "RATING 230V   0.6A MAX", font=art.font("Nimbus Sans", 3.0 * k), fill=ink, anchor="ls")

    return relief(37, 4, 18, paint, light=(255, 255, 255, 170), low=(40, 42, 46, 190), body=(110, 112, 116, 60))


def selector():
    """The figure on the voltage selector, turned as on the machine."""
    im, d, k = clear(8, 4, 24)
    write(d, k, 4, 3.3, 3.6, "115", ink=(240, 226, 220, 255), anchor="ms")
    return done(im).rotate(-90, expand=True)


def mouse_label():
    """Underside of the mouse, 50 x 36 mm of clear film; the serial number is left out."""
    im, d, k = clear(50, 36, 18)
    ink, b = (62, 54, 46, 235), "Nimbus Sans:bold"
    d.rounded_rectangle((0.4 * k, 0.4 * k, 49.6 * k, 24.6 * k), 1.6 * k, fill=(255, 255, 250, 22), outline=(110, 100, 84, 90), width=round(0.15 * k))
    for i, t in enumerate(("Manufactured for", "International Business", "Machines Corporation", "Armonk, New York")):
        write(d, k, 1.6, 3.6 + 1.95 * i, 1.95, t, b, ink)
    for i, t in enumerate(("MODEL 33G5430", "ASM P/N 33G5410")):
        write(d, k, 28.6, 4.0 + 2.4 * i, 2.2, t, b, ink)
    write(d, k, 1.6, 12.4, 1.9, "This device complies with part 15 of FCC rules. See", b, ink)
    write(d, k, 1.6, 14.4, 2.0, "instruction manual.", b, ink)
    d.rectangle((1.2 * k, 15.4 * k, 23 * k, 20.6 * k), outline=ink, width=round(0.3 * k))
    write(d, k, 1.8, 17.8, 2.1, "FCC ID: DZL33G5430", b, ink)
    write(d, k, 1.8, 20.0, 2.0, "Made in Taiwan", b, ink)
    write(d, k, 37.6, 18.4, 2.0, "IBM FRU P/N", b, ink, "ms")
    write(d, k, 37.6, 20.8, 2.0, "33G5420", b, ink, "ms")
    d.polygon([(15.6 * k, 24.2 * k), (12.8 * k, 28.8 * k), (18.4 * k, 28.8 * k)], outline=ink, width=round(0.25 * k))
    write(d, k, 15.6, 28.2, 1.7, "VDE", b, ink, "ms")
    d.arc((20.4 * k, 24.4 * k, 24.6 * k, 28.6 * k), 42, 318, fill=ink, width=round(0.6 * k))
    write(d, k, 22.8, 27.4, 1.7, "SA", b, ink, "ms")
    d.arc((6.5 * k, 13.4 * k, 43.5 * k, 35.8 * k), 1, 179, fill=(110, 100, 84, 150), width=round(0.15 * k))
    fitted(im, k, (28.4, 24.6, 31.4, 28.2), "R", 0, True, 0, ink)  # the recognised-component mark: a reversed R joined to a U
    fitted(im, k, (30.9, 24.2, 33.8, 27.8), "U", ink=ink)
    return done(im)


def perf():
    """One side of the perforated underside of the 8513, 112 x 37 mm."""
    im, d, k = clear(112, 37, 5.5)
    for j in range(5):
        for i in range(17):
            x, y = 56 + (i - 8) * 6.5 + (1.6 if j % 2 else -1.6), 3.5 + 7.5 * j
            d.rounded_rectangle([c * k for c in (x - 1.8, y - 2.3, x + 1.8, y + 2.3)], 0.6 * k, fill=(16, 16, 17, 255))
    return done(im)


def cross():
    im, d, k = clear(4, 4, 24)
    for q in ((1.6, 0.5, 2.4, 3.5), (0.5, 1.6, 3.5, 2.4)):
        d.rectangle([c * k for c in q], fill=(20, 20, 22, 235))
    return done(im)


def lock_panel():
    """The three lamp fields of the keyboard, 76 x 21.5 mm."""
    im, d, k = sheet(76, 21.5, (150, 149, 138), 16)
    for i, t in enumerate(("Num", "Caps", "Scroll")):
        x = 25.33 * i
        if i:
            d.line((x * k, 0, x * k, im.height), fill=(44, 44, 46), width=round(0.8 * k))
        write(d, k, x + 3.4, 6.0, 3.9, t)
        write(d, k, x + 3.4, 9.7, 3.9, "Lock")
        d.rectangle(((x + 3.2) * k, 16.3 * k, (x + 7.8) * k, 18.2 * k), fill=(82, 80, 82))
    return done(im)


def artwork(a):
    out = {}
    at = art.Atlas(4096, 2048, bg=(150, 148, 140, 255), pad=6)
    dt = art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    from machines import valuepoint_sticker as sticker

    # shelf by shelf, the tallest first
    for name, pic in (("vp_type", type_label()), ("vp_badge", badge_case()), ("vp_mbadge", badge_8513(True)), ("vp_mrear", badge_8513(False)),
                      ("vp_8513label", label_8513()), ("vp_klabel", label_kbd()), ("vp_kbadge", badge_kbd()), ("vp_locks", lock_panel()),
                      ("vp_hd15", contacts(15, 17.3, 8.7)), ("vp_ports", port_strip()), ("vp_db25", contacts(25, 39.3, 8.7)), ("vp_md6", socket6())):  # fmt: skip
        put(name, pic)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/vp_plates.png")
    for name, pic in (("vp_mlabel", mouse_label()), ("vp_intel", sticker.intel()), ("vp_mlogo", mouse_logo()), ("vp_perf", perf()), ("vp_466", text_blue()), ("vp_115", selector()), ("vp_rating", rating()),
                      ("cross", cross())):  # fmt: skip
        put(name, pic, dt)
    for s in ("lock", "disk", "power", "sun", "contrast", "off", "on"):
        put("vp_s_" + s, sign(s), dt)
    dt.im.save(f"{a}/vp_decals.png")

    import keyboard as kb

    from machines import valuepoint_modelm as mm

    out["vp_keys"] = kb.legends(mm.layout(), f"{a}/vp_keys.png", (36, 37, 44), "Nimbus Sans", mm.TOP, 10.0, (4096, 1024))
    return out
