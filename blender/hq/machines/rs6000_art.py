"""Printed matter of the IBM RS/6000 7020-40P, drawn with Pillow: badge, PowerPC sticker, rear label,
voltage caution label, stamped marks, connector faces and the zinc of the sheet metal.

The PowerPC letters and the badge follow the front photo squared up to 28 pixels a millimetre; the
eight-bar IBM letters are traced bar by bar. Small text is Nimbus Sans, a stand-in for IBM's Helvetica;
the wording is the real one. The serial number and the bars that spell it are left out.
"""

import math
import random

import art
import ports

INK, RED, YELLOW = (38, 38, 42), (192, 38, 30), (244, 207, 22)
SWATCH = {"dark": "#17181a", "void": "#070708", "plug": "#1f2022", "foam": "#b98d86", "gold": "#b39a5a", "red": "#c02a22",
          "white": "#e4e3dc", "fan": "#6d6c66", "lamp_off": "#3a4030", "nickel": "#b9b6a8"}  # fmt: skip

# bar by bar: (x at top left, x at top right, x at bottom right, x at bottom left), thousandths of the width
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

# PowerPC word, millimetres from its top left corner; a third value marks an off-curve point
_P = [(0, 8.75), (3.35, 0), (6.0, 0), (8.4, 0.15, 1), (8.55, 3.2, 1), (7.4, 6.2, 1), (3.5, 6.2), (3.95, 4.75), (5.6, 4.3, 1),
      (6.15, 1.95, 1), (4.75, 1.6, 1), (3.55, 5.2), (2.1, 8.75)]  # fmt: skip
WORD = [
    _P,
    [(7.7, 5.2), (8.7, 1.95, 1), (12.2, 1.75, 1), (14.1, 2.2, 1), (13.75, 5.2), (11.45, 5.2), (11.9, 3.6, 1), (10.5, 3.7, 1), (9.75, 5.2)],
    [(7.5, 5.58), (9.55, 5.58), (9.25, 7.15, 1), (10.7, 7.4, 1), (11.3, 5.58), (13.45, 5.58), (12.6, 9.0, 1), (6.9, 9.6, 1)],
    [(13.75, 8.75), (14.6, 2.05), (16.5, 2.05), (16.6, 4.4), (18.1, 2.05), (20.2, 2.05), (20.25, 4.5), (21.7, 2.05), (23.9, 2.05),
     (19.75, 8.75), (17.5, 8.75), (17.45, 6.6), (15.85, 8.75)],
    [(28.35, 6.95), (27.8, 8.8), (25.6, 8.8), (22.3, 8.6, 1), (22.6, 2.0, 1), (26.6, 1.95), (29.4, 1.9, 1), (29.1, 4.8, 1), (28.5, 6.55),
     (25.2, 6.55), (25.6, 5.1, 1), (26.9, 4.6, 1), (26.4, 3.5, 1), (25.2, 4.2, 1), (24.3, 6.95, 1), (25.9, 6.95)],
    [(28.2, 8.8), (30.6, 2.05), (32.75, 2.05), (32.45, 3.1), (33.4, 2.1, 1), (34.75, 2.1), (34.0, 4.65), (31.6, 4.6, 1), (30.1, 8.8)],
    [(p[0] + 32.95, *p[1:]) for p in _P],
    [(41.35, 4.1), (42.4, 0.05, 1), (46.0, 0.05), (48.4, 0.05), (47.6, 2.1), (45.0, 2.1, 1), (43.95, 4.1)],
    [(41.2, 4.48), (43.85, 4.48), (43.1, 6.7, 1), (45.2, 6.65), (46.05, 6.65), (45.2, 8.85), (43.8, 8.85), (40.4, 8.9, 1)],
]  # fmt: skip


def outline(pts, n=8):
    """TrueType-style outline: off-curve points bend, with implied points halfway between two of them."""
    full = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        full.append(p)
        if len(p) == 3 and len(q) == 3:
            full.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    out = []
    for i, p in enumerate(full):
        if len(p) == 2:
            out.append(p)
            continue
        a, b = full[i - 1], full[(i + 1) % len(full)]
        for k in range(1, n):
            t = k / n
            out.append(tuple((1 - t) ** 2 * a[j] + 2 * t * (1 - t) * p[j] + t * t * b[j] for j in (0, 1)))
    return out


def logo(d, x, y, w, ink):
    """IBM, w wide, its top left corner at x, y (pixels)."""
    p, h = w * 0.0527, w * 0.0275
    for r, bars in enumerate(LOGO):
        for a, b, c, e in bars:
            t = y + r * p
            q = [(x + v * w / 1000, t + u) for v, u in ((a, 0), (b, 0), (c, h), (e, h))]
            if r in (0, 7) and a == 213:  # the shoulders of the B are curved
                q = [(x + v * w / 1000, t + u * h) for v, u in (
                    ((213, 0), (400, 0), (430, 0.14), (455, 0.45), (476, 1), (213, 1)) if r == 0
                    else ((213, 0), (482, 0), (462, 0.5), (440, 0.84), (410, 1), (213, 1)))]  # fmt: skip
            d.polygon(q, fill=ink)


def sheet(w, h, k, bg):
    mode = "RGBA" if len(bg) == 4 else "RGB"
    im = art.Image.new(mode, (round(w * k) * 2, round(h * k) * 2), bg)
    return im, art.ImageDraw.Draw(im), k * 2


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def write(d, k, x, y, cap, s, spec="Nimbus Sans", ink=INK, anchor="ls", wide=None, squeeze=1.0):
    """Text of cap height `cap` with its base line at x, y (mm); `wide` fits it to a width."""
    f = art.font(spec, cap / 0.72 * k)
    n = d.textlength(s, font=f)
    q = wide * k / n if wide else squeeze
    im = art.Image.new("L", (round(n) + 20, round(cap * 2.4 * k)), 0)
    art.ImageDraw.Draw(im).text((10, cap * 1.6 * k), s, font=f, fill=255, anchor="ls")
    im = im.resize((max(1, round(im.width * q)), im.height), art.Image.LANCZOS)
    x0 = x * k - 10 * q - {"l": 0, "m": n * q / 2, "r": n * q}[anchor[0]]
    d._image.paste(ink, (round(x0), round(y * k - cap * 1.6 * k)), im)


def badge(k=40, w=30.2, h=21.3, turn=33.0):
    """IBM over "RISC System/6000", both climbing 33 degrees, white on dark grey."""
    im, d, k = sheet(34, 34, k, (47, 44, 43))
    w0 = 18.9
    logo(d, 17 * k - w0 / 2 * k, 17 * k - 3.75 * k, w0 * k, (226, 228, 230))
    write(d, k, 11.2, 25.2, 1.85, "RISC System/6000", ink=(226, 228, 230), wide=18.4)
    im = im.rotate(turn, art.Image.BICUBIC, fillcolor=(47, 44, 43))
    # the centre of the letters lies 2.0 mm left of and 0.6 mm above the middle of the badge
    cx, cy = (17 + 2.0) * k, (17 + 0.6) * k
    im = im.crop((round(cx - w * k / 2), round(cy - h * k / 2), round(cx + w * k / 2), round(cy + h * k / 2)))
    return done(im)


def powerpc(k=26):
    """Cut-out sticker: red letters on a clear film with a pale edge."""
    from PIL import ImageFilter

    m = 1.5
    im, d, k = sheet(51.0 + 2 * m, 8.9 + 2 * m, k, (0, 0, 0, 0))
    film = art.Image.new("L", im.size, 0)
    f = art.ImageDraw.Draw(film)
    for poly in WORD:
        q = [((x + m) * k, (y + m) * k) for x, y in outline(poly)]
        f.polygon(q, fill=255)
        f.line([*q, q[0]], fill=255, width=round(2.1 * k), joint="curve")
        for x, y in q:
            r = 1.05 * k
            f.ellipse((x - r, y - r, x + r, y + r), fill=255)
    f.rounded_rectangle(((47 + m) * k, (-0.95 + m) * k, (51.7 + m) * k, (2.6 + m) * k), radius=k, fill=255)
    im.paste((150, 146, 138, 255), (0, 0), film)
    im.paste((206, 202, 194, 255), (0, 0), film.filter(ImageFilter.MinFilter(9)))
    for poly in WORD:
        d.polygon([((x + m) * k, (y + m) * k) for x, y in outline(poly)], fill=(*RED, 255))
    write(d, k, 49.0 + m, 0.95 + m, 0.8, "TM", "Nimbus Sans:bold", (*RED, 255))
    return done(im)


def ring_text(d, k, x, y, r, s, cap, t=0.35):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=INK, width=round(t * k))
    write(d, k, x - 0.2, y + cap / 2, cap, s, "Nimbus Sans:bold", anchor="ms", squeeze=0.8)


def label(k=20, w=151.0, h=26.6):
    """Type and approvals label; the serial number and its bar code digits are left blank."""
    im, d, k = sheet(w, h, k, (222, 222, 216))
    logo(d, 5.2 * k, 4.4 * k, 10.6 * k, (70, 70, 76))
    write(d, k, 16.3, 8.6, 0.9, "®")
    for i, s in enumerate(("Assembled in U.S.", "of U.S. and non-U.S.", "components.")):
        write(d, k, 22.3, 4.0 + 2.85 * i, 1.75, s, squeeze=0.86)
    for i, s in enumerate(
        (
            "Registered Trademark",
            "International Business",
            "Machines Corporation",
            "IBM Canada Ltd.",
            "Registered User.",
            "Marca Registrada",
        )
    ):
        write(d, k, 5.0, 13.6 + 2.25 * i, 1.4, s, squeeze=0.8)
    for i, s in enumerate(("This newly manufactured machine", "may contain used parts equivalent", "to new in performance at the time", "of manufacture.", "Contains copyrighted code and parts.", "© Copyright IBM 1990,1994.", "All Rights Reserved.")):  # fmt: skip
        write(d, k, 22.3, 12.0 + 2.25 * i, 1.4, s, squeeze=0.8)
    for i, s in enumerate(("This device complies with Part 15 of the FCC Rules. Operation is subject to the following", "two conditions: (1) this device may not cause harmful interference, and (2) this device must", "accept any interference received, including interference that may cause undesired operation.", "See Manual.")):  # fmt: skip
        write(d, k, 48.4, 4.0 + 2.25 * i, 1.4, s, wide=(61.0, 64.3, 66.2, 8.7)[i])
    for i, s in enumerate(("V 100-125  200-240", "A 2.0        1.0", "Hz 50/60", "IJ 1")):
        write(d, k, 50.0, 17.2 + 2.35 * i, 1.65, s, squeeze=0.82)
    x, y = 70.4, 9.4
    d.rounded_rectangle(
        (x * k, y * k, (x + 7.8) * k, (y + 6.8) * k), radius=round(k), outline=INK, width=round(0.18 * k)
    )
    write(d, k, x + 0.7, y + 5.8, 3.5, "G", "Nimbus Sans:bold")
    write(d, k, x + 4.1, y + 4.7, 3.5, "S", "Nimbus Sans:bold")
    write(d, k, x + 0.7, y + 1.4, 0.8, "2")
    for i, s in enumerate(("Listed", "EDP Equip.", "1676")):
        write(d, k, 82.4, 14.6 + 2.2 * i, 1.2, s, anchor="ms", squeeze=0.8)
    cy = 12.2
    for cx in (88.6, 93.4):  # the CE mark: two open circles, a bar in the second
        d.arc(
            ((cx - 2.8) * k, (cy - 2.8) * k, (cx + 2.8) * k, (cy + 2.8) * k), 95, 265, fill=INK, width=round(0.75 * k)
        )
    d.line((91.2 * k, cy * k, 93.0 * k, cy * k), fill=INK, width=round(0.75 * k))
    ring_text(d, k, 74.6, 21.4, 3.7, "UL", 3.1)
    ring_text(d, k, 90.0, 21.4, 3.7, "UL", 3.1)
    write(d, k, 68.6, 24.6, 1.7, "C")
    for cx in (78.8, 94.2):
        write(d, k, cx, 24.8, 0.9, "®")
    write(d, k, 118.8, 4.0, 1.9, "Type: 7020   Model: 1U0", wide=21.6)
    write(d, k, 118.8, 7.3, 1.9, "SN:", squeeze=0.82)
    write(d, k, 118.8, 10.6, 1.9, "FCC ID:ANO7020-S00D", wide=20.4)
    for e, r in ((0, 1.1), (0.85, 0.7)):  # the VCCI mark: two nested frames
        d.rounded_rectangle(
            ((140.8 + e) * k, (4.9 + e) * k, (148.6 - e) * k, (10.9 - e) * k),
            radius=round(r * k),
            outline=INK,
            width=round(0.32 * k),
        )
    write(d, k, 144.7, 8.9, 1.9, "VCCI", "Nimbus Sans:bold:italic", anchor="ms", squeeze=0.68)
    rnd, x = random.Random(7020), 96.0
    while x < 148.6:  # invented bars
        b = rnd.choice((0.28, 0.28, 0.75))
        d.rectangle((x * k, 13.4 * k, (x + b) * k, 20.6 * k), fill=(52, 52, 56))
        x += b + rnd.choice((0.3, 0.3, 0.7))
    write(d, k, 143.6, 22.6, 0.95, "DP")
    return done(im)


def caution(k=24):
    """Yellow voltage label, 36.6 x 31: hatched rim, 115v/230v box, pointing hand, question mark."""
    w, h = 36.6, 31.0
    im, d, k = sheet(w, h, k, (0, 0, 0, 0))
    y0 = (*YELLOW, 255)
    ink = (22, 21, 14, 255)
    x0 = 5.6  # the main part starts here, the tab lies left of it
    hatch = art.Image.new("RGBA", im.size, y0)
    e = art.ImageDraw.Draw(hatch)
    for i in range(-20, 40):  # stripes rise to the left
        a = i * 2.35
        e.polygon(
            [(a * k, 0), ((a + 1.15) * k, 0), ((a + 1.15 + h * 0.62) * k, h * k), ((a + h * 0.62) * k, h * k)], fill=ink
        )
    mask = art.Image.new("L", im.size, 0)
    f = art.ImageDraw.Draw(mask)
    f.rounded_rectangle((x0 * k, 0, w * k - 1, h * k - 1), radius=round(4.6 * k), fill=255)
    im.paste(hatch, (0, 0), mask)
    d.rounded_rectangle(((x0 + 2.3) * k, 2.3 * k, (w - 2.3) * k, (h - 2.3) * k), radius=round(3.4 * k), fill=y0)
    d.rectangle((0.0, 7.8 * k, (x0 + 4) * k, 23.0 * k), fill=y0)
    t = round(0.22 * k)
    d.line([(q[0] * k, q[1] * k) for q in ((1.9, 9.3), (1.9, 22.0), (7.9, 15.2), (1.9, 9.3))], fill=ink, width=t)
    d.line(
        [
            (q[0] * k, q[1] * k)
            for q in outline(
                [
                    (1.9, 13.9),
                    (4.2, 14.9, 1),
                    (6.4, 14.2, 1),
                    (8.0, 13.2),
                    (8.0, 13.6),
                    (6.4, 15.0, 1),
                    (4.2, 15.6, 1),
                    (1.9, 14.4),
                ]
            )
        ],
        fill=ink,
        width=round(0.5 * k),
    )
    d.polygon([(q[0] * k, q[1] * k) for q in ((9.4, 12.0), (6.6, 12.7), (8.2, 14.9))], fill=ink)
    d.rectangle((10.9 * k, 9.2 * k, 30.9 * k, 13.2 * k), outline=ink, width=t)
    d.line((20.9 * k, 9.2 * k, 20.9 * k, 13.2 * k), fill=ink, width=t)
    write(d, k, 15.9, 12.0, 1.6, "115v", ink=ink, anchor="ms")
    write(d, k, 25.9, 12.0, 1.6, "230v", ink=ink, anchor="ms")
    for a, b in ((18.8, 13.0), (22.8, 28.6)):
        s = 1 if b > a else -1
        d.line((a * k, 14.8 * k, (b - s) * k, 14.8 * k), fill=ink, width=round(0.75 * k))
        d.polygon([(b * k, 14.8 * k), ((b - 1.9 * s) * k, 13.8 * k), ((b - 1.9 * s) * k, 15.8 * k)], fill=ink)
    hand = [
        (9.2, 21.9),
        (11.0, 17.2, 1),
        (12.9, 16.6),
        (14.4, 16.4, 1),
        (15.0, 17.6),
        (16.0, 17.1, 1),
        (16.9, 19.0),
        (20.0, 15.6, 1),
        (21.0, 15.2, 1),
        (21.8, 15.6, 1),
        (18.9, 22.2),
        (20.9, 21.8, 1),
        (20.6, 23.2, 1),
        (17.6, 25.0, 1),
        (14.8, 25.4, 1),
        (11.4, 27.6),
    ]
    q = outline(hand)
    d.line([(x * k, y * k) for x, y in q[: q.index((11.4, 27.6)) + 1]], fill=ink, width=round(0.26 * k), joint="curve")
    write(d, k, 29.4, 26.2, 4.1, "?", "Nimbus Sans:bold", ink, "ms")
    return done(im)


def stamped(w, h, k, draw, soft=False):
    """A mark pressed into sheet or moulded in plastic: a light and a dark line half a stroke apart."""
    im, d, k = sheet(w, h, k, (0, 0, 0, 0))
    a = 120 if soft else 190
    for o, c in ((0.09, (255, 255, 252, a)), (-0.09, (44, 44, 40, a))):
        lay = art.Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw(art.ImageDraw.Draw(lay), k, o, c)
        im.alpha_composite(lay)
    return done(im)


def marks(put):
    def line(d, k, o, c, *pts, t=0.3, closed=False):
        q = [((x + o) * k, (y + o) * k) for x, y in pts]
        d.line([*q, q[0]] if closed else q, fill=c, width=round(t * k), joint="curve")

    def circle(d, k, o, c, x, y, r, t=0.3, a0=0, a1=360):
        d.arc(((x - r + o) * k, (y - r + o) * k, (x + r + o) * k, (y + r + o) * k), a0, a1, fill=c, width=round(t * k))

    def power(d, k, o, c):  # a ring round a lying S of two arrows
        circle(d, k, o, c, 3, 3, 2.6, 0.22)
        line(d, k, o, c, (1.3, 3.4), (2.2, 2.1), (3.1, 3.2), (4.0, 3.9), (4.7, 2.6), t=0.3)
        line(d, k, o, c, (1.0, 2.6), (1.3, 3.5), (2.1, 3.1), t=0.22)

    def onoff(d, k, o, c):
        circle(d, k, o, c, 3, 3, 2.6, 0.26)
        line(d, k, o, c, (3, 1.5), (3, 4.5), t=0.3)

    def eject(d, k, o, c):
        line(d, k, o, c, (0.6, 2.2), (1.9, 0.7), (3.2, 2.2), t=0.22, closed=True)

    def disk(d, k, o, c):
        d.ellipse(((0.7 + o) * k, (0.5 + o) * k, (4.7 + o) * k, (2.1 + o) * k), outline=c, width=round(0.22 * k))
        line(d, k, o, c, (0.8, 1.3), (0.8, 5.0), t=0.22)
        line(d, k, o, c, (4.6, 1.3), (4.6, 5.0), t=0.22)
        d.arc(((0.7 + o) * k, (4.2 + o) * k, (4.7 + o) * k, (5.8 + o) * k), 0, 180, fill=c, width=round(0.22 * k))

    def mic(d, k, o, c):
        circle(d, k, o, c, 3.5, 1.3, 0.95)
        line(d, k, o, c, (2.9, 2.2), (1.6, 5.2), t=0.5)
        line(d, k, o, c, (3.9, 2.3), (4.2, 4.0), (3.2, 5.3), t=0.3)

    def speaker(way):
        def f(d, k, o, c):
            d.rectangle(((0.5 + o) * k, (1.6 + o) * k, (1.9 + o) * k, (4.2 + o) * k), outline=c, width=round(0.3 * k))
            line(d, k, o, c, (2.3, 2.0), (3.9, 0.9), (3.9, 4.9), (2.3, 3.8), closed=True)
            if way:
                line(d, k, o, c, (4.3, 2.9), (6.0, 2.9))
                line(d, k, o, c, (5.3, 2.3), (6.0, 2.9), (5.3, 3.5))

        return f

    def phones(d, k, o, c):
        circle(d, k, o, c, 3, 3, 2.3, 0.35, 150, 390)
        for x in (1.0, 5.0):
            d.rounded_rectangle(
                ((x - 0.6 + o) * k, (3.2 + o) * k, (x + 0.6 + o) * k, (5.3 + o) * k),
                radius=round(0.4 * k),
                outline=c,
                width=round(0.3 * k),
            )

    def earth(d, k, o, c):
        circle(d, k, o, c, 4, 4, 3.6, 0.25)
        line(d, k, o, c, (4, 1.6), (4, 4.3))
        for y, r in ((4.3, 2.0), (5.1, 1.4), (5.9, 0.7)):
            line(d, k, o, c, (4 - r, y), (4 + r, y))

    def lock(d, k, o, c):
        d.rectangle(((0.6 + o) * k, (2.6 + o) * k, (3.8 + o) * k, (5.4 + o) * k), outline=c, width=round(0.3 * k))
        circle(d, k, o, c, 3.4, 2.0, 1.2, 0.3, 180, 380)

    def text(s, wide, spec="Nimbus Sans"):
        def f(d, k, o, c):
            write(d, k, 0.4 + o, 2.9 + o, 2.5, s, spec, c, wide=wide)

        return f

    put("i_power", stamped(6, 6, 30, power, True))
    put("i_onoff", stamped(6, 6, 30, onoff, True))
    put("i_eject", stamped(3.8, 3, 26, eject, True))
    put("i_phones2", stamped(6.2, 6, 26, phones, True))
    put("i_disk", stamped(5.6, 6.2, 30, disk, True))
    put("i_mic", stamped(5.6, 6, 26, mic))
    put("i_lineout", stamped(6.4, 6, 26, speaker(True)))
    put("i_linein", stamped(6.4, 6, 26, speaker(False)))
    put("i_phones", stamped(6.2, 6, 26, phones))
    put("i_earth", stamped(8, 8, 24, earth, True))
    put("i_lock", stamped(5, 6, 24, lock))
    for n, s, w in (
        ("t_scsi", "SCSI", 9.8),
        ("t_s1", "S1", 4.0),
        ("t_s2", "S2", 4.0),
        ("t_m", "M", 3.0),
        ("t_k", "K", 2.4),
    ):
        put(n, stamped(w + 0.9, 3.5, 26, text(s, w)))


def front_label(k=22):
    im, d, k = sheet(29, 6.6, k, (226, 226, 220))
    write(d, k, 14.5, 2.9, 1.35, "Type: 7020 – 1U0", anchor="ms", squeeze=0.9)
    write(d, k, 9.6, 5.1, 1.35, "S/N:", squeeze=0.9)
    return done(im)


def hd15(w=16.3, h=7.9):
    return ports.face_art(
        w, h, [((i - 2) * 2.29 + (-0.57 if j != 1 else 0.57), (1 - j) * 1.98, 0.5) for j in range(3) for i in range(5)]
    )


def scsi(w=32.4, h=6.2):
    """High-density 50: two rows of 25 contacts, 1.27 mm apart."""
    im, d, k = sheet(w, h, 24, (26, 26, 29))
    for i in range(25):
        for z in (0.4, -1.9):
            x, y = w / 2 + (i - 12) * 1.27, h / 2 - z
            d.ellipse(((x - 0.42) * k, (y - 0.42) * k, (x + 0.42) * k, (y + 0.42) * k), fill=(6, 6, 7))
            d.ellipse(((x - 0.22) * k, (y - 0.22) * k, (x + 0.22) * k, (y + 0.22) * k), fill=(196, 188, 170))
    return done(im)


def minidin(d=9.6):
    """Six contacts with the key above, as the photo shows them."""
    pins = [(-2.1, 2.1), (2.1, 2.1), (-3.25, -0.1), (3.25, -0.1), (-1.3, -2.3), (1.3, -2.3)]
    im = ports.face_art(d, d, [(x, z, 0.45) for x, z in pins], [(0, 1.9, 1.9, 2.4, (4, 4, 5))])
    return im


def zinc(path, size=1024, seed=40):
    """Tileable galvanised sheet: soft crystals and fine rolling lines round white."""
    import numpy as np

    rng = np.random.default_rng(seed)

    def noise(lo, hi, power, stretch=1.0):
        f = np.fft.fft2(rng.standard_normal((size, size)))
        kx, ky = np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size)
        k = np.hypot(kx * stretch, ky)
        f *= ((k >= lo) & (k <= hi)) / np.maximum(k, 1) ** power
        n = np.fft.ifft2(f).real
        return n / n.std()

    v = 0.955 + 0.01 * noise(6, 60, 1.0) + 0.014 * noise(50, 260, 0.4) + 0.012 * noise(30, 300, 0.3, 14)
    patch = noise(3, 26, 0.9)  # pale oxide bloom in patches, a few of them dark
    v = v - 0.015 + 0.02 * np.clip(patch - 0.55, 0, 1.3) - 0.02 * np.clip(-patch - 0.9, 0, 1.2)
    g = np.clip(v, 0.55, 1)
    art.Image.fromarray((np.dstack([g, g * 1.0, g * 0.992]) * 255).astype("uint8")).save(path)


def artwork(a):
    out = {}
    at = art.Atlas(4096, 2048, bg=(30, 31, 34, 255), pad=6)
    dt = art.Atlas(2560, 1024, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("label", label())
    put("badge", badge())
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)))
    put("da15", ports.face_art(25.6, 8.7, ports.rows(15)))
    put("hd15", hd15(16.7, 8.3))
    put("hd50", scsi())
    put("md6", minidin())
    put("flabel", front_label())
    im, d, k = sheet(12.6, 5.6, 30, (196, 44, 36))
    write(d, k, 0, 0, 1, "")
    put("vsel", done(im))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/rs_plates.png")
    put("ppc", powerpc(), dt)
    put("caution", caution(), dt)
    n115, d, k = sheet(4.6, 2.6, 40, (0, 0, 0, 0))
    write(d, k, 2.3, 2.2, 1.7, "115", ink=(240, 236, 230, 255), anchor="ms")
    put("n115", done(n115).rotate(90, expand=True), dt)
    marks(lambda n, p: put(n, p, dt))
    dt.im.save(f"{a}/rs_decals.png")
    zinc(f"{a}/rs_zinc.png")
    assert math.isclose(out["badge"][1], 30.2 / 21.3, rel_tol=0.01)
    return out
