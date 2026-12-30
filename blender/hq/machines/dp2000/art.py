"""Compaq Deskpro 2000: labels, badges and plates, drawn from the photos listed in sources.md."""

import math
import random

import art
import ports
from machines.dp2000.marks import ce, csa, gs, HN, ImageChops, INK, LOGO_OLD, NARROW, NARROWB, nordic, RED, ru, Sheet, SWATCH, tuv, ul, vcci, word_mask  # noqa: F401


def badge():
    """Name plate, 74 x 17 mm (its pill outline is cut by the mesh)."""
    s = Sheet(74, 17, (164, 156, 141), 22)
    s.logo(19.9, 8.3, 35.5, (140, 12, 22))
    s.text(27.9, 13.9, 3.15, "DESKPRO", "Nimbus Sans:bold:italic", (50, 47, 43), fit=26.6)
    return s.done()


def swirl(s, cx, cy, a, b, ink):
    """The open oval of the Intel mark: thin at its start, thicker along the top and the right."""
    def run(t0, t1, w0, w1, da=0.0):
        n, out, inn = 40, [], []
        for i in range(n + 1):
            q = i / n
            t = math.radians(t0 + (t1 - t0) * q)
            w = w0 + (w1 - w0) * q
            c, d = math.cos(t), math.sin(t)
            out.append((cx + (a + da + w / 2) * c, cy - (b + da + w / 2) * d))
            inn.append((cx + (a + da - w / 2) * c, cy - (b + da - w / 2) * d))
        s.poly(out + inn[::-1], ink)

    run(183, 62, 0.5, 1.35, 0.5)
    run(56, -178, 1.15, 0.55)
    s.arc(cx + a * 0.43, cy - b * 0.83, 0.42, 0, 360, 0.09, (235, 235, 238))
    s.text(cx + a * 0.43, cy - b * 0.83 + 0.21, 0.42, "R", HN + ":style=Medium", (235, 235, 238), anchor="ms")


def intel():
    """Sticker of the MMX machines, 18.5 x 23.5 mm."""
    w, h = 18.5, 23.5
    s = Sheet(w, h, (172, 173, 180), 34)
    rnd = random.Random(5)
    for i in range(0, s.im.width + s.im.height, 3):  # brushed metal
        v = round(rnd.gauss(0, 5))
        s.d.line((i, 0, i - s.im.height, s.im.height), fill=(172 + v, 173 + v, 180 + v), width=3)
    ink = (22, 20, 44)
    pts = [(1.7, 1.2)]
    n = 24
    for i in range(n + 1):  # purple corner that turns red along the top, its hollow edge follows the oval
        q = i / n
        pts.append((14.2 - 12.5 * q ** 0.8, 1.2 + 6.1 * q ** 2.0))
    m = art.Image.new("L", s.im.size, 0)
    art.ImageDraw.Draw(m).polygon([(x * s.k, y * s.k) for x, y in pts], fill=255)
    ramp = art.Image.new("RGB", s.im.size)
    rd = art.ImageDraw.Draw(ramp)
    for x in range(s.im.width):
        q = min(1, max(0, (x / s.k - 4) / 6.5))
        rd.line((x, 0, x, s.im.height), fill=tuple(round(a + (b - a) * q) for a, b in zip((74, 26, 128), (190, 26, 44), strict=True)))
    s.im.paste(ramp, (0, 0), m)
    s.text(2.0, 2.9, 1.45, "MMX", HN + ":style=Medium", (236, 232, 240), fit=5.1)
    s.text(7.2, 2.1, 0.6, "TM", HN + ":style=Medium", (236, 232, 240))
    swirl(s, 9.4, 10.4, 7.3, 6.0, ink)
    for x, y, t, wd in ((3.9, 10.9, "intel", 7.6), (5.8, 14.2, "inside", 9.9)):
        k = s.k
        f = art.font("Marker Felt:style=Wide", 5.1 * k)
        W = round(s.d.textlength(t, font=f))
        lay = art.Image.new("L", (W + 40, round(8 * k)), 0)
        art.ImageDraw.Draw(lay).text((20, round(6 * k)), t, font=f, fill=255, anchor="ls")
        lay = lay.resize((round(wd * k), lay.height), art.Image.LANCZOS)
        lay = lay.transform((lay.width, lay.height), art.Image.AFFINE, (1, 0, 0, 0.13, 1, -0.0), art.Image.BICUBIC)
        s.im.paste(ink, (round(x * k), round((y - 6) * k)), lay)
    s.text(1.4, 20.4, 2.35, "pentium", HN + ":style=Bold", ink, fit=15.0)
    s.ring(17.0, 18.0, 0.5, 0.1, ink=ink)
    s.text(17.0, 18.27, 0.54, "R", HN + ":style=Bold", ink, anchor="ms")
    for i, c in enumerate("PROCESSOR"):
        s.text(2.5 + 1.72 * i, 22.4, 0.85, c, HN + ":style=Bold", ink, anchor="ms")
    s.rect(0.1, 0.1, w - 0.1, h - 0.1, w=0.18, r=1.0, ink=(120, 121, 128))
    return s.done()


SAFETY = ("CONNECT ONLY TO GROUNDED OUTLET.", "APPARATET MÅ KUN TILKOPLES JORDET STIKKONTAKT.", "APPARATEN SKALL ANSLUTAS TILL JORDAT NÄTTUTAG.",
          "LIGUE SOMENTE A UMA TOMADA ATERRADA.", "ENCHUFAR SOLAMENTE A UNA TOMA DE TIERRA.")  # fmt: skip


def psu_label():
    s = Sheet(43, 25.5, (222, 221, 216), 24)
    for i, (t, w) in enumerate(zip(SAFETY, (30, 40.4, 40.4, 33, 36.6), strict=True)):
        s.text(1.0, 3.4 + 2.35 * i, 1.35, t, NARROW, fit=w)
    s.line(0.8, 13.7, 42, 13.7)
    s.text(1.0, 16.9, 1.35, "INPUT", NARROW)
    s.line(1.0, 17.4, 4.6, 17.4, w=0.16)
    for i, (a, b) in enumerate((("Hz", "50-60"), ("A", "5/3"), ("V", "100-120/220-240~"))):
        s.text(1.0, 19.6 + 2.0 * i, 1.35, a, NARROW)
        s.text(6.4, 19.6 + 2.0 * i, 1.35, b, NARROW)
    s.text(42, 23.6, 1.2, "243036-001", NARROW, anchor="rs")
    return s.done()


def bars(s, x0, x1, y0, y1, seed, unit=0.24):
    rnd, x = random.Random(seed), x0
    while x < x1:
        w = rnd.choice((1, 1, 2)) * unit
        s.d.rectangle((x * s.k, y0 * s.k, min(x + w, x1) * s.k, y1 * s.k), fill=INK)
        x += w + rnd.choice((1, 1, 2)) * unit


def barcode_label():
    s = Sheet(55, 7, (226, 225, 220), 16)
    bars(s, 2.4, 31, 1.5, 5.6, 11)
    return s.done()


def side_label():
    """Clear strip on the cover's side with its model line; the second line was a serial number."""
    im = art.Image.new("RGBA", (65 * 16, 7 * 16), (226, 222, 208, 70))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(120, 118, 108, 190), width=2)
    d.text((1.4 * 16, 3.1 * 16), "DP2000 5200MMX 3200 DOM", font=art.font("Nimbus Sans:bold", 2.5 * 16), fill=(40, 40, 42, 255), anchor="ls")
    return im


def port_strip():
    """Cream strip over the ports, 210 x 12.8 mm: x 0 is u 219.6 of the rear."""
    s = Sheet(210, 12.8, (214, 205, 180), 17)

    def pill(x, y, wide, h, **kw):
        s.rect(x - wide / 2, y - h / 2, x + wide / 2, y + h / 2, r=h / 2, **kw)

    pill(20.4, 6.3, 17, 6, w=0.32)
    for i, c in enumerate("IOIOI"):
        s.text(20.4 + (i - 2) * 2.15, 7.7, 2.8, c, HN + ":style=Light", anchor="ms")
    pill(62.8, 6.3, 17, 6, w=0.32)
    x, y = 62.8, 6.3  # printer: sheet, body, tray
    s.poly([(x - 1.0, y - 1.7), (x + 0.4, y - 1.7), (x + 1.0, y - 1.0), (x + 1.0, y + 0.5), (x - 1.0, y + 0.5)])
    s.poly([(x - 0.6, y - 1.3), (x + 0.2, y - 1.3), (x + 0.6, y - 0.8), (x + 0.6, y + 0.4), (x - 0.6, y + 0.4)], (214, 205, 180))
    s.rect(x - 1.8, y + 0.4, x + 1.8, y + 1.7, fill=INK)
    s.rect(x - 1.2, y + 0.9, x + 1.0, y + 1.3, fill=(214, 205, 180))
    s.ring(x + 2.6, y + 1.2, 0.3, 0, fill=INK)
    white = (240, 236, 224)
    pill(93, 5, 11, 6.4, fill=(214, 128, 56))
    s.rect(89.8, 3.2, 96.2, 6.8, w=0.22, r=0.3, ink=white)
    for j in range(3):
        for i in range(8):
            s.rect(90.4 + 0.68 * i, 3.75 + 0.95 * j, 90.85 + 0.68 * i, 4.3 + 0.95 * j, fill=white)
    pill(110.4, 5.2, 11, 6.4, fill=(28, 124, 72))
    s.rect(110.2, 3.6, 114, 6.9, w=0.24, r=0.7, ink=white)
    s.line(111.5, 3.6, 111.5, 5.0, w=0.2, ink=white)
    s.line(110.2, 5.0, 111.5, 5.0, w=0.2, ink=white)
    s.arc(108.6, 4.5, 0.9, 180, 360, 0.24, white)
    s.line(109.5, 4.5, 109.6, 5.6, w=0.24, ink=white)
    s.arc(107.2, 4.5, 0.55, 0, 180, 0.24, white)
    for cy in (3.9, 10.0):  # USB tridents, boxed
        s.rect(125.8, cy - 2.5, 137, cy + 2.5, w=0.26)
        s.line(127.6, cy, 135, cy, w=0.26)
        s.ring(128.1, cy, 0.7, 0, fill=INK)
        s.poly([(134.4, cy - 0.55), (135.8, cy), (134.4, cy + 0.55)])
        s.line(129.6, cy, 131, cy - 1.35, 132.6, cy - 1.35, w=0.24)
        s.ring(132.8, cy - 1.35, 0.42, 0, fill=INK)
        s.line(130.6, cy, 132, cy + 1.35, 133.4, cy + 1.35, w=0.24)
        s.rect(133.2, cy + 0.95, 134, cy + 1.75, fill=INK)
    s.rect(185.4, 2.4, 195.6, 10.9, fill=INK)
    s.rect(186.5, 3.5, 194.5, 9.8, fill=(214, 205, 180))
    s.rect(188.0, 4.6, 193.0, 8.7, w=0.9, r=1.0)
    t = art.text("278772", NARROWB, 2.3 * s.k, INK, 2).rotate(90, expand=True)
    s.im.paste(t, (round(201.2 * s.k), round(5.2 * s.k)), t)
    return s.done()


def emboss(w, h, k, draw, soft=1.0):
    """Raised lettering on a see-through ground: lit upper edge, shaded lower edge."""
    m = art.Image.new("L", (round(w * k), round(h * k)), 0)
    draw(art.ImageDraw.Draw(m), k)
    im = art.Image.new("RGBA", m.size, (0, 0, 0, 0))
    off = max(1, round(0.1 * k))
    for d, c, a in ((off, (70, 66, 56), 0.62 * soft), (-off, (255, 252, 240), 0.75 * soft)):
        lay = art.Image.new("RGBA", m.size, (*c, 0))
        moved = art.Image.new("L", m.size, 0)
        moved.paste(m, (d // 2, d))
        edge = ImageChops.subtract(moved, m)
        lay.putalpha(edge.point(lambda v, a=a: round(v * a)))
        im = art.Image.alpha_composite(im, lay)
    return im


def raised_text(s, size, w, spec="Nimbus Sans:bold", k=24, h=None):
    h = h or size * 1.6

    def draw(d, k):
        d.text((w / 2 * k, (h + size) / 2 * k), s, font=art.font(spec, size * k / 0.72), fill=255, anchor="ms")

    return emboss(w, h, k, draw)


def lamp_mark(d, k):
    """The lamp that marks the power light, 7 x 7 mm."""
    c, w = 3.5 * k, round(0.42 * k)
    d.ellipse((c - 1.35 * k, c - 1.35 * k, c + 1.35 * k, c + 1.35 * k), outline=255, width=w)
    d.rectangle((c - 0.55 * k, c + 1.3 * k, c + 0.55 * k, c + 2.5 * k), outline=255, width=w)
    for i in range(7):
        a = math.radians(-200 + 36.6 * i)
        d.line([(c + math.cos(a) * r * k, c + math.sin(a) * r * k) for r in (2.05, 3.1)], fill=255, width=w)


def disk_mark(d, k):
    w = round(0.36 * k)
    d.ellipse((0.8 * k, 0.6 * k, 4.2 * k, 2.0 * k), outline=255, width=w)
    d.arc((0.8 * k, 4.0 * k, 4.2 * k, 5.4 * k), 0, 180, fill=255, width=w)
    for x in (0.98, 4.02):
        d.line((x * k, 1.3 * k, x * k, 4.7 * k), fill=255, width=w)


def power_mark(d, k):
    c, w = 3 * k, round(0.42 * k)
    d.arc((c - 1.9 * k, c - 1.6 * k, c + 1.9 * k, c + 2.2 * k), -55, 235, fill=255, width=w)
    d.line((c, c - 2.3 * k, c, c + 0.4 * k), fill=255, width=w)


def sun_mark(d, k):
    c, w = 4 * k, round(0.3 * k)
    d.ellipse((c - 1.3 * k, c - 1.3 * k, c + 1.3 * k, c + 1.3 * k), outline=255, width=w)
    for i in range(8):
        a = math.radians(45 * i)
        d.line([(c + math.cos(a) * r * k, c + math.sin(a) * r * k) for r in (2.0, 3.2)], fill=255, width=w)


def contrast_mark(d, k):
    c, w = 4 * k, round(0.3 * k)
    d.ellipse((c - 2 * k, c - 2 * k, c + 2 * k, c + 2 * k), outline=255, width=w)
    d.pieslice((c - 2 * k, c - 2 * k, c + 2 * k, c + 2 * k), 90, 270, fill=255)


def marks(which):
    """Plus and minus either side of a control's mark, 24 x 8 mm."""

    def draw(d, k):
        w = round(0.3 * k)
        for x in (3, 21):
            d.line(((x - 1.6) * k, 4 * k, (x + 1.6) * k, 4 * k), fill=255, width=w)
        d.line((3 * k, 2.4 * k, 3 * k, 5.6 * k), fill=255, width=w)
        m = art.Image.new("L", (round(8 * k), round(8 * k)), 0)
        which(art.ImageDraw.Draw(m), k)
        d._image.paste(255, (round(8 * k), 0), m)

    return draw


def underside():
    """Regulatory label of the pan, 46 x 185 mm."""
    s = Sheet(46, 185, (226, 224, 214), 11)
    f = NARROW
    rows = [(5.2, "COMPAQ COMPUTER CORPORATION", 36), (8.4, "PRODUCT OF THE U.S.A.", 24), (11.6, "COMPAQ IS A REGISTERED TRADEMARK OF", 43),
            (14.8, "COMPAQ COMPUTER CORPORATION", 36), (18.9, "THIS PRODUCT ALONE OR IN CERTAIN", 34.6), (21.5, "COMBINATIONS IS COVERED BY THE FOLLOWING", 44),
            (24.1, "U.S. PATENTS:", 12.8), (27.1, "4,574,279; 5,381,530; 5,101,497; 5,389,947.", 41.6), (29.7, "OTHER U.S. AND FOREIGN PATENTS MAY APPLY.", 42.8),
            (33.3, "SEE INSTALLATION INSTRUCTIONS BEFORE", 39), (35.9, "CONNECTING TO THE SUPPLY.", 26.6), (39.8, "SERIES 3564", 11.6)]  # fmt: skip
    rows += [(43.6 + 2.45 * i, t, w) for i, (t, w) in enumerate(zip(SAFETY, (32, 44, 43.6, 35, 38.6), strict=True))]
    rows += [(56.4, "COMPLIES WITH CANADIAN ICES-003 CLASS B.", 41), (59.9, "INPUT:", 5.4), (62.6, "Hz   50-60", 9.4), (65.3, "A     5/3", 7), (68.3, "V    100-120/220-240~", 21)]
    for y, t, w in rows:
        s.text(1.0, y, 1.75, t, f, fit=w)
    for y in (16.0, 31.0, 37.4, 41.0, 54.0, 57.6):
        s.line(0.6, y, 45, y, w=0.22)
    s.line(0.6, 69.6, 23, 69.6, 23, 57.8, w=0.22)
    csa(s, 32.4, 63, 4.4)
    s.text(28, 70.4, 1.1, "LR 56895C", f)
    s.rect(1, 73.6, 11, 74.2, fill=INK)
    s.text(1.2, 80.6, 5.2, "NOM", NARROWB, fit=9.6)
    s.rect(1, 81.4, 11, 82, fill=INK)
    s.text(6, 84.6, 1.2, "No. 264", f, anchor="ms")
    s.rect(15.4, 75, 20.4, 79.6, w=0.3)
    s.line(13.8, 77.3, 21.6, 77.3, w=0.7)
    s.text(18, 82.8, 1.5, "NYCE", NARROWB, anchor="ms")
    ul(s, 32.6, 79, 4.4)
    s.text(32.6, 85.6, 1.2, "LISTED ITE", f, anchor="ms")
    s.poly([(1, 88.4), (12, 88.4), (6.5, 97.6)])
    s.poly([(2.2, 89.1), (10.8, 89.1), (6.5, 96.3)], (226, 224, 214))
    s.text(6.5, 93.6, 3.4, "B", "Nimbus Sans:bold", anchor="ms")
    tuv(s, 19, 88.6, 13.6)
    gs(s, 33.4, 88.6, 11)
    ce(s, 7, 106.4, 4)
    vcci(s, 28, 102.4, 12.6)
    nordic(s, 5, 118, 4.2, 11, "S D N FI".split())
    s.text(16, 133, 6.6, "FC", "Nimbus Sans", fit=11.6)
    s.arc(24.6, 129.7, 1.9, 60, 300, 0.8)
    s.text(22.6, 136.4, 1.1, "Tested To Comply With FCC Standards", f, anchor="ms")
    s.text(22.6, 138.2, 1.1, "FOR HOME OR OFFICE USE", f, anchor="ms")
    s.text(1.4, 183, 1.3, "278779-008    S1", f)
    return s.done()


def part_label():
    s = Sheet(47, 20, (226, 225, 218), 10)
    bars(s, 3, 44, 2, 7.4, 3)
    s.text(23.5, 12.4, 2.7, "278727-001", "Nimbus Sans:bold", anchor="ms")
    bars(s, 5, 42, 14, 18, 4)
    return s.done()


def fan_label():
    """Hub of the supply's fan, 36 mm across: a white band between two blue-grey fields."""
    s = Sheet(36, 36, (142, 172, 178), 16)
    s.rect(0, 11, 36, 20, fill=(206, 210, 208))
    s.text(18, 9.4, 4.2, "NMB", "Nimbus Sans:bold", (120, 152, 160), anchor="ms")
    for y, t in ((14.0, "MODEL"), (16.4, "12V  DC"), (23.0, "BRUSHLESS FAN MOTOR"), (25.6, "MINEBEA CO., LTD.")):
        s.text(18, y, 1.5, t, NARROW, (70, 84, 90), anchor="ms")
    return s.done()


# --- display ----------------------------------------------------------------------------------


def name151():
    s = Sheet(54, 15.5, (226, 224, 224), 26)
    s.logo(10.6, 10.5, 34.6, (140, 34, 46))
    return s.done()


def flap():
    """White strip inside the open flap, 108 x 13.5 mm; x 0 is 97 mm from the glass's left edge."""
    s = Sheet(108, 13.5, (208, 207, 202), 20)
    grey = (30, 29, 30)
    for i in range(10):
        x = 14.4 + 9.44 * i
        s.ring(x, 3.0, 1.05, 0.34, ink=grey)
        s.line(x, 4.0, x, 5.6, w=0.36, ink=grey)
        if i > 7:
            wd = (5.6, 9.0)[i - 8]
            s.text(x - wd / 2, 9.4, 2.15, ("Reset", "Function")[i - 8], NARROWB, grey, fit=wd)
            continue
        s.rect(x - 2.5, 6.4, x + 2.5, 9.8, w=0.36, r=0.8, ink=grey)
        if i in (0, 1):
            d = -0.8 if i == 0 else 0.8
            s.rect(x - 1.6 + d, 6.8, x + 1.6 + d, 9.4, w=0.32, r=0.7, ink=grey)
        elif i in (2, 3, 4, 5):
            for q in (-1, 1):
                out = 1 if i in (2, 4) else -1
                a, b = (0.5, 1.9) if out > 0 else (1.9, 0.5)
                if i < 4:
                    s.line(x + q * a, 8.1, x + q * b, 8.1, w=0.36, ink=grey)
                    s.poly([(x + q * b, 8.1), (x + q * (b - 0.7 * out), 7.6), (x + q * (b - 0.7 * out), 8.6)], grey)
                else:
                    a, b = a * 0.72, b * 0.72
                    s.line(x, 8.1 + q * a, x, 8.1 + q * b, w=0.36, ink=grey)
                    s.poly([(x, 8.1 + q * b), (x - 0.45, 8.1 + q * (b - 0.6 * out)), (x + 0.45, 8.1 + q * (b - 0.6 * out))], grey)
        else:
            d = -0.9 if i == 6 else 0.9
            s.rect(x - 1.8, 6.9 + d, x + 1.8, 9.3 + d, w=0.32, r=0.5, ink=grey)
    return s.done()


def label151():
    """Rear label of the display, 110 x 62 mm (E/05), without its serial number."""
    s = Sheet(110, 62, (206, 198, 176), 15)
    b, c = "Nimbus Sans:bold", "Menlo"
    s.logo(3, 8.4, 33.6, INK, LOGO_OLD)
    s.text(39.4, 5.2, 2.3, "COMPAQ COMPUTER CORP.", b, fit=37.6)
    s.text(39.4, 8.8, 2.3, "P.O.Box 692000.Houston,TX, 77269, U.S.A.", b, fit=57)
    for y, t, w, v, x, vw in ((12.0, "MODEL NO.:", 9.6, "444", 16.6, 5.2), (14.8, "SERIAL NO.:", 9.8, "", 0, 0), (17.6, "POWER:", 6.4, "100-240VAC 50-60Hz 1.6A", 14.2, 40.6),
                              (20.2, "SPARES:", 7, "147265-601", 12.6, 17.4)):  # fmt: skip
        s.text(3, y, 1.35, t, b, fit=w)
        if v:
            s.text(x, y, 1.9, v, c, fit=vw)
    for y, t, w, v, x, vw in ((12.0, "MANUFACTURED:", 13.8, "OCTOBER,1995", 77.6, 21), (15.0, "FCC ID:", 6, "BR8SM-1557", 70, 17.4), (17.8, "ASS'Y NO.", 8, "147254-601", 72.6, 17)):
        s.text(60, y, 1.35, t, b, fit=w)
        s.text(x, y, 1.9, v, c, fit=vw)
    s.text(68.6, 20.6, 1.75, "MADE IN CHINA", "Nimbus Sans", fit=18.6)
    s.text(102, 20.6, 1.6, "PL", "Nimbus Sans")
    s.line(2.6, 22, 107, 22, w=0.2)
    text = [("THIS DEVICE COMPLIES WITH PART 15 OF THE FCC RULES. OPERATION IS SUBJECT TO THE FOLLOWING TWO", 102),
            ("CONDITIONS: (1) THIS DEVICE MAY NOT CAUSE HARMFUL INTERFERENCE. AND (2) THIS DEVICE MUST ACCEPT", 102),
            ("ANY INTERFERENCE RECEIVED. INCLUDING INTERFERENCE THAT MAY CAUSE UNDESIRED OPERATION.", 90),
            ("CONNECT ONLY TO GROUNDED OUTLET. LAITE ON LIITETTÄVÄ SUOJAKOSKETINPISTORASIAAN.", 80.4),
            ("APPARATET MÅ KUN TILKOPLES JORDET STIKKONTAKT. APPARATEN SKALL ANSLUTAS TILL JORDAT NÄTTUTAG.", 95),
            ("THIS PRODUCT COMPLIES WITH DHHS RULES 21 CFR SUBCHAPTER J APPLICABLE AT DATE OF MANUFACTURE.", 101),
            ("Die erzeugten Röntgenstrahlen werden durch die eigensichere Kathodenstrahlröhre", 67),
            ("ausreichend abgeschirmt. Nach RöV vom 08.01.1987 Anlage III. Anodenspannung:max   26   KV.", 83.6),
            ("X-RAY EMISSION IS SUFFICIENTLY SHIELDED BY SELF SECURE CRT ACCORDING TO \"RöV vom 08.01.87 ANLAGE III\".", 101),
            ("Reduced Emissions product:", 21.6), ("Complies with the emissions recommendations of the Swedish MPR 1990 documents.", 66.6)]  # fmt: skip
    for i, (t, w) in enumerate(text):
        s.text(3, 24.4 + 2.0 * i + (0.5 if i > 4 else 0), 1.2, t, b, fit=w)
    s.text(3, 51.4, 1.75, "Funkentstört nach BMPT Vfg 243/1991", b, fit=46)
    nordic(s, 80, 45.4, 2.75, 7, "S FI N D".split())
    ul(s, 6, 56.2, 2.7)
    for i, t in enumerate(("LISTED", "INFO TECH EQUIP", "28F8", "E130893")):
        s.text(9.6, 54.4 + 1.65 * i, 1.1, t, b)
    csa(s, 30.4, 55.8, 2.5)
    s.text(35.6, 57.8, 1.5, "LR103156C", c, fit=8)
    vcci(s, 52.6, 53.6, 8.6)
    tuv(s, 64.2, 46.2, 6)
    gs(s, 64.2, 50.9, 13)
    s.ring(86, 55.4, 5.6, 0.2)
    s.ring(86, 55.4, 3.8, 0.2)
    for i, t in enumerate(("EMISSION", "MPR", "1990:10")):
        s.text(86, 54.6 + 1.6 * i, 0.95, t, b, anchor="ms")
    ce(s, 97, 55.4, 2.4)
    s.text(103, 60.4, 0.95, "TY", b)
    return s.done()


def caution(d, k):
    f = art.font("Nimbus Sans", 2.2 * k / 0.72)
    for i, t in enumerate(("CAUTION: SEE INSTRUCTION", "MANUAL BEFORE", "CONNECTING CORDS")):
        d.text(((0 if i == 0 else 9) * k, (3 + 3.3 * i) * k), t, font=f, fill=255, anchor="ls")


# --- keyboard and mouse -----------------------------------------------------------------------


def padlock(s, x, y, ink):
    s.rect(x - 1.0, y - 1.15, x + 1.0, y + 0.4, fill=ink, r=0.2)
    s.arc(x, y - 1.3, 0.72, 180, 360, 0.36, ink)
    s.rect(x - 0.72, y - 1.35, x - 0.4, y - 1.0, fill=ink)
    s.rect(x + 0.4, y - 1.35, x + 0.72, y - 1.0, fill=ink)


def kbd_label():
    s = Sheet(74, 21, (208, 207, 198), 22)
    ink = (52, 52, 56)
    s.rect(0.15, 0.15, 73.85, 20.85, w=0.16, r=1.2, ink=(150, 148, 138))
    s.line(0.2, 10.4, 73.8, 10.4, w=0.24, ink=(96, 96, 100))
    s.logo(34, 8.2, 29.5, (196, 30, 40))
    for i, t in enumerate(("1", "A", "")):
        x = 11.2 + 24.2 * i
        s.rect(x - 2.4, 13.0, x + 2.4, 15.4, fill=(54, 58, 56), r=1.2)
        if t:
            s.text(x + 5.6, 15.4, 2.2, t, "Nimbus Sans", ink, anchor="ms")
        else:
            s.line(x + 5.6, 12.8, x + 5.6, 14.6, w=0.3, ink=ink)
            s.poly([(x + 4.7, 13.9), (x + 6.5, 13.9), (x + 5.6, 15.0)], ink)
            s.line(x + 4.6, 15.4, x + 6.6, 15.4, w=0.3, ink=ink)
        padlock(s, x + 8.8, 15.0, ink)
    return s.done()


def mouse_label():
    """Label of the underside, 42.4 x 27.4 mm; the model cuts it out round the ball ring. The CT number is left out."""
    bg = (152, 149, 150)
    s = Sheet(42.4, 27.4, bg, 18)
    s.logo(1.9, 5.2, 14.9, INK)
    a = "Arial"
    s.text(1.7, 7.8, 1.1, "M/N : M–S34", a, fit=10.9)
    s.text(14.2, 7.5, 1.3, "-6MD", "Arial:bold", fit=5.7)
    for y, t, w in ((9.8, "This device complies with", 19), (11.3, "Part 15 of the FCC Rules.", 18.6), (12.9, "See instruction manual.", 17.2)):
        s.text(1.6, y, 1.05, t, a, fit=w)
    s.text(1.4, 17.8, 0.85, "CT:", a)
    s.rect(0.9, 22.6, 3.5, 24.7, w=0.16, r=0.3)
    s.text(1.3, 24.2, 1.15, "SN", a, fit=1.8)
    s.text(23.7, 3.6, 1.0, "Rating : 5V", a, fit=8.1)
    s.line(32.4, 2.6, 35.7, 2.6, w=0.17)
    for i in range(3):
        s.line(32.4 + 1.25 * i, 3.25, 33.2 + 1.25 * i, 3.25, w=0.17)
    s.text(36.6, 3.6, 1.0, ".30mA", a, fit=4.5)
    s.rect(23.7, 4.2, 41.2, 7.8, w=0.13)
    s.text(24.7, 5.7, 1.0, "FCC ID : DZL210472", a, fit=15.5)
    s.text(24.7, 7.3, 1.0, "MADE IN CHINA", a, fit=12.4)
    s.text(23.6, 9.8, 1.05, "Patent Pending", a, fit=10.2)
    s.rect(23.4, 10.6, 28.2, 14.4, fill=INK, r=1.0)
    s.text(23.8, 13.9, 2.0, "G", "Arial:bold", bg)
    s.text(25.8, 13.0, 2.0, "S", "Arial:bold", bg)
    ru(s, 29.9, 14.2, 2.7)
    s.ring(29.4, 13.8, 0.35, 0.1)
    s.text(35.2, 14.2, 0.75, "M", a)
    csa(s, 38.0, 12.5, 1.55)
    for x, t, w in ((23.4, "K720690", 4.6), (30, "E145474", 4.6), (36.3, "LR103615", 5.4)):
        s.text(x, 15.8, 0.75, t, a, fit=w)
    s.text(23.4, 18.1, 1.0, "Spares P/N : 141189–201", a, fit=17.8)
    ce(s, 37.4, 20.9, 1.65)
    s.ring(39.8, 24.1, 0.95, 0.14)
    s.line(39.8, 23.5, 39.8, 24.8, w=0.16)
    s.line(39.3, 23.5, 40.3, 23.5, w=0.16)
    for x, y in ((36.3, 0.8), (1.3, 26.1)):  # two small punched holes
        s.ring(x, y, 0.6, 0, fill=(214, 210, 198))
    return s.done()


def mouse_lines(d, k):
    """Moulded lines of the mouse's underside, seen from below: recesses of label and pads, ball ring with two arrows."""
    from machines.dp2000 import mouse as mo

    w, h = mo.LINES
    line = round(0.34 * k)

    def px(x, y):
        return ((w / 2 + x) * k, (h / 2 - y) * k)

    def outline(pts):
        q = [px(*p) for p in pts]
        d.line([*q, q[0], q[1]], fill=255, width=line, joint="curve")

    outline([(x, y + mo.LABEL_Y) for x, y in mo.label_outline(0.9)])
    y, ln, b = mo.PAD_F
    outline(mo.geo.rrect(ln + 2, b + 2, (b + 2) * 0.49, 6, 0, y))
    y, r0, r1 = mo.PAD_R
    outline([(a, y + q) for a, q in mo.pad_u(r0 - 1, r1 + 1, 24)])
    cx, cy = px(0, mo.BALL_Y)

    def circle(r, lw):
        d.ellipse((cx - r * k, cy - r * k, cx + r * k, cy + r * k), outline=255, width=lw)

    circle(18.6, round(0.36 * k))
    circle(7.7, line)
    for turn in (0, 180):  # both arrows run anticlockwise
        def pt(r, a):
            a = math.radians(a + turn)
            return (cx + r * k * math.cos(a), cy + r * k * math.sin(a))

        band = [pt(14.7, 222 - 5 * i) for i in range(13)] + [pt(16.2, 162), pt(13.0, 145), pt(10.4, 162)] + [pt(12.2, 162 + 5 * i) for i in range(13)]
        d.line([*band, band[0], band[1]], fill=255, width=line, joint="curve")
    for pts in (((-4.0, -17.2), (-4.9, -12.5), (-5.5, -7.7)), ((4.8, -17.2), (3.5, -12.5), (3.0, -7.7)), ((-3.9, 7.4), (-4.4, 12.5), (-5.6, 17.6)), ((4.7, 7.4), (4.6, 12.5), (3.3, 17.8))):
        d.line([(cx + x * k, cy + y * k) for x, y in pts], fill=255, width=line, joint="curve")


def vga_face():
    """HD-15 receptacle, 15.6 x 7.6 mm, seen from the front: three rows of five."""
    rows = [((i - 2) * 2.29 + s, z, 0.55) for z, s in ((1.98, 0.55), (0, -0.55), (-1.98, 0.55)) for i in range(5)]
    return ports.face_art(15.8, 7.9, rows, bg=(38, 92, 206))


def usb_face():
    """Type A receptacle, 12.6 x 5.2 mm, contacts on the lower side of the tongue."""
    return ports.face_art(12.6, 5.2, slots=[(0, 0, 12.4, 5.0, (8, 8, 9)), (0, 0.75, 10.8, 1.7, (62, 62, 66)), *((x, -0.35, 1.2, 0.6, (186, 170, 120)) for x in (-3.5, -1, 1, 3.5))])


def minidin_face():
    """6-pin mini-DIN socket, 9.6 mm across: the shared pattern on a grey that lets the holes show."""
    pins = [(-1.3, 2.4), (1.3, 2.4), (-3.2, 0.1), (3.2, 0.1), (-2.1, -2.3), (2.1, -2.3)]
    return ports.face_art(9.6, 9.6, [(x, z, 0.55) for x, z in pins], [(0, 0.3, 1.5, 2.2, (6, 6, 7)), (0, -4.2, 1.7, 1.0, (6, 6, 7))], bg=(40, 40, 43))


def decal_word(s, size, ink, spec="Nimbus Sans", k=26):
    return art.text(s, spec, size * k / 0.72, ink)


def logo_decal(w, ink, k):
    m = word_mask(w * k)
    im = art.Image.new("RGBA", m.size, (*ink, 0))
    im.putalpha(m)
    return im


def artwork(a):
    out = {}
    at = art.Atlas(4096, 4096, bg=(168, 160, 146, 255), pad=6)
    dt = art.Atlas(2048, 1536, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("underside", underside().rotate(90, expand=True))
    put("ports", port_strip())
    put("label151", label151())
    put("badge", badge())
    put("name151", name151())
    put("flap", flap())
    put("kbdlabel", kbd_label())
    put("psu", psu_label())
    put("intel", intel())
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25), bg=(24, 24, 26)))
    put("fan", fan_label())
    put("mouselabel", mouse_label())
    put("partlabel", part_label())
    put("barcode", barcode_label())
    put("vga", vga_face())
    put("usb", usb_face())
    put("minidin", minidin_face())
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/dp_plates.png")

    put("side", side_label(), dt)
    put("caution", emboss(44, 11, 16, caution, 0.8), dt)
    put("m151fs", decal_word("151FS", 5.4, (128, 126, 124), "Nimbus Sans:italic"), dt)
    put("compaqmouse", logo_decal(25, (198, 28, 54), 24), dt)
    put("mouselines", emboss(46, 104, 9.6, mouse_lines, 0.9).rotate(90, expand=True), dt)
    put("contrast", emboss(24, 8, 22, marks(contrast_mark), 0.9), dt)
    put("bright", emboss(24, 8, 22, marks(sun_mark), 0.9), dt)
    put("lampmark", emboss(7, 7, 34, lamp_mark), dt)
    put("diskmark", emboss(5, 6, 34, disk_mark), dt)
    put("power", emboss(6, 6, 34, power_mark), dt)
    put("v115", raised_text("115", 3.0, 9), dt)
    put("v230", raised_text("230", 3.0, 9), dt)
    put("tilde", raised_text("~", 5.0, 8), dt)
    put("plugmark", decal_word("1", 2.6, (40, 40, 42), "Nimbus Sans:bold"), dt)
    k = 40
    cross = art.Image.new("RGBA", (4 * k, 4 * k), (20, 20, 22, 0))
    d = art.ImageDraw.Draw(cross)
    for b in ((0.4, 1.65, 3.6, 2.35), (1.65, 0.4, 2.35, 3.6)):
        d.rectangle([v * k for v in b], fill=(20, 20, 22, 255))
    put("cross", cross, dt)
    torx = art.Image.new("RGBA", (4 * k, 4 * k), (20, 20, 22, 0))
    d = art.ImageDraw.Draw(torx)
    d.polygon([(2 * k + k * (1.7 if i % 2 else 1.15) * math.cos(math.pi * i / 6), 2 * k + k * (1.7 if i % 2 else 1.15) * math.sin(math.pi * i / 6)) for i in range(12)], fill=(20, 20, 22, 255))
    put("torx", torx, dt)
    dt.im.save(f"{a}/dp_decals.png")

    import keyboard as kb

    from machines.dp2000 import kbd as dp2000_kbd

    out["keys"] = kb.legends(dp2000_kbd.keys(), f"{a}/dp_keys.png", (46, 46, 50), HN + ":style=Regular", dp2000_kbd.TOP, 9.0, (4096, 1024))
    return out
