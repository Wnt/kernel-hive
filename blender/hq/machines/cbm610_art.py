"""Printed matter of the CBM 610 set: word mark, plates, rear lettering, key legends (Pillow only). Everything is drawn;
sources are in cbm610.sources.md. The word mark is a drawing of its own, as no free font has its shapes."""

import math

import art
from c64_art import petscii
from machines import cbm610_keys as keys

BLUE, RED, INK = (16, 122, 190), (190, 40, 44), (30, 27, 32)
WHITE = (226, 226, 222)
LIGHT, DARK = (172, 165, 150), (122, 114, 104)  # key plastics
LIGHT_SIDE, DARK_SIDE = (138, 130, 116), (98, 90, 81)
LEGEND = (44, 40, 38)
PPM = 9.0
SWATCH = {"void": "#060606", "black": "#1b1a1b", "socket": "#2c2b2c", "fusecap": "#3b393a", "rubber": "#1c1c1e", "pcb": "#27503c", "gold": "#a98f58",
          "shield": "#5f635b", "red": "#b5232b", "ledred": "#7a1218", "cable": "#1c1c1d", "white": "#d8d6cf", "yellow": "#c9a52c", "knob": "#4a4540",
          "steelgrey": "#9a9b98", "green": "#63dc4e"}  # fmt: skip


# --- the Commodore marks -------------------------------------------------------


def _mask(w, h, draw, ss=4):
    im = art.Image.new("L", (round(w * ss), round(h * ss)), 0)
    draw(art.ImageDraw.Draw(im), ss)
    return im.resize((round(w), round(h)), art.Image.LANCZOS)


# glyph: width in x-heights, then strokes. "o" ring, "s" slab (x0, y0, x1, y1), "k" knock out; y runs up from the base line
V, H = 0.27, 0.215


def word_mask(w, h):
    """"commodore" in the wide square letters of the mark; h is the height with the d's stem, 1.27 x-heights."""

    def draw(d, ss):
        W, HH = w * ss, h * ss
        asc = 1.27
        k = HH / asc
        adv = {"c": 1.12, "o": 1.2, "m": 1.78, "d": 1.2, "r": 0.8, "e": 1.18}
        gap = 0.135
        total = sum(adv[c] for c in "commodore") + 8 * gap
        sx = W / total

        def box(x0, y0, x1, y1, r=0.0, fill=255, corners=(True,) * 4):
            p = (x0 * sx, HH - y1 * k, x1 * sx, HH - y0 * k)
            if r:
                d.rounded_rectangle(p, r * min(k, sx), fill=fill, corners=corners)
            else:
                d.rectangle(p, fill=fill)

        x = 0.0
        for c in "commodore":
            a = adv[c]
            if c in "code":
                box(x, 0, x + a, 1, 0.36)
                box(x + V, H, x + a - V, 1 - H, 0.17, 0)
            if c == "c":
                box(x + a - V - 0.02, 0.37, x + a + 0.01, 0.63, 0, 0)
            if c == "d":
                box(x + a - V, 0, x + a, asc)
            if c == "e":
                box(x + V * 0.5, 0.41, x + a - V * 0.5, 0.41 + H * 0.86)
                box(x + a - V - 0.02, 0.29, x + a + 0.01, 0.41, 0, 0)
            if c == "m":
                box(x, 0, x + a, 1, 0.34, corners=(True, True, False, False))
                box(x, 0.5, x + V, 1)
                t = (a - 3 * V) / 2
                for q in (0, 1):
                    x0 = x + V + q * (t + V)
                    box(x0, -0.01, x0 + t, 1 - H, 0.15, 0, (True, True, False, False))
            if c == "r":
                box(x, 0, x + V, 1)
                box(x, 1 - H, x + a, 1)
                box(x + a - V * 0.92, 0.66, x + a, 1, 0.12, corners=(False, True, False, False))
                d.pieslice(((x + V - 0.02) * sx, HH - (1 - H + 0.01) * k, (x + V + 0.26) * sx, HH - (1 - H - 0.25) * k), 180, 270, fill=255)
                d.ellipse(((x + V + 0.0) * sx, HH - (1 - H) * k, (x + V + 0.34) * sx, HH - (1 - H - 0.3) * k), fill=0)
                d.rectangle(((x + a - V * 0.92) * sx, HH - (1 - H) * k, (x + a) * sx, HH - 0.7 * k), fill=255)
            x += a + gap

    return _mask(w, h, draw)


def emblem_masks(s):
    """The C and its two flags as masks of s x s*1.12: (C, upper flag, lower flag)."""
    w = s * 1.12

    def ring(d, ss):
        r = s * ss / 2
        d.pieslice((0, 0, 2 * r, 2 * r), 0, 360, fill=255)
        q = r * 0.53
        d.ellipse((r - q, r - q, r + q, r + q), fill=0)
        d.rectangle((r * 1.22, 0, 3 * r, 2 * r), fill=0)

    def flag(sign):
        def draw(d, ss):
            r = s * ss / 2
            x0, x1, x2 = r * 1.26, r * 2.22, r * 1.86
            d.polygon([(x0, r - sign * 0.045 * r), (x0, r - sign * 0.45 * r), (x1, r - sign * 0.45 * r), (x2, r - sign * 0.045 * r)], fill=255)

        return draw

    return [_mask(w, s, f) for f in (ring, flag(1), flag(-1))]


def mark(w_mm, k, inks, ratio=(10.1, 9.1, 12.6, 75.2, 5.7, 2.2)):
    """Emblem and word on a clear ground. ratio: emblem width, emblem height, start of the word, total width, height of the
    word, how high its base line stands over the emblem's foot."""
    ew, eh, wx, tw, wh, base = [q * w_mm / ratio[3] for q in ratio]
    im = art.Image.new("RGBA", (round(w_mm * k), round(eh * k)), (*inks[0], 0))
    for mask, ink in zip(emblem_masks(eh * k), inks[:3], strict=True):
        im.paste((*ink, 255), (0, 0), mask.resize((round(ew * k), mask.height), art.Image.LANCZOS))
    mask = word_mask((tw - wx) * k, wh * k)
    im.paste((*inks[0], 255), (round(wx * k), round((eh - base - wh) * k)), mask)
    return im


def raised(inks, k, grow=0.0, pad=0.8):
    """The mark with `pad` mm of clear ground round it, its shapes `grow` mm fatter: the silver flank round the blue face."""
    lg = mark(76, k, inks)
    p = round(pad * k)
    im = art.Image.new("RGBA", (lg.width + 2 * p, lg.height + 2 * p), (*inks[0], 0))
    for i in range(16 if grow else 1):
        a = math.tau * i / 16
        im.alpha_composite(lg, (round(p + math.cos(a) * grow * k * bool(grow)), round(p + math.sin(a) * grow * k * bool(grow))))
    return im


def solid(im, bg):
    out = art.Image.new("RGB", im.size, bg)
    out.paste(im, (0, 0), im)
    return out


# --- plates --------------------------------------------------------------------


def text(d, x, y, s, size, w=None, ink=INK, spec="Nimbus Sans", bold=0.0, anchor="l"):
    """s with capitals `size` mm high on the base line y, stretched to w mm; d = (image, scale)."""
    im, k = d
    f = art.font(spec, size * k * 1.39)
    st = max(0, round(bold * k))
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls", stroke_width=st)
    t = art.Image.new("L", (x1 - x0 + 4, y1 - y0 + 4), 0)
    art.ImageDraw.Draw(t).text((2 - x0, 2 - y0), s, font=f, fill=255, anchor="ls", stroke_width=st, stroke_fill=255)
    if w:
        t = t.resize((max(1, round(w * k)), t.height), art.Image.LANCZOS)
    ox = {"l": 0, "m": t.width / 2, "r": t.width}[anchor]
    im.paste(ink, (round(x * k - ox), round(y * k + y0 - 2)), t)


def plate(w, h, bg, k):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, k


def label610():
    """Silver plate on the panel, after 298321265925/08; the 220 V text of 168852198237/06. The number is left blank."""
    d = plate(58, 28.6, (203, 201, 199), 14)
    lg = mark(51.6, 14, (INK, INK, INK), (8.1, 7.8, 8.8, 51.6, 4.5, 2.3))
    d[0].paste(lg, (round(3.0 * 14), round(1.9 * 14)), lg)
    text(d, 14.2, 12.6, "MODEL", 3.1, 15.2, bold=0.13)
    text(d, 35.8, 12.4, "610", 3.3, 7.6)
    text(d, 11.4, 21.0, "220 V~", 2.4, 10.2, bold=0.06)
    text(d, 26.8, 21.0, "50 Hz", 2.4, 8.4, bold=0.06)
    text(d, 39.6, 21.0, "60 W", 2.4, 7.6, bold=0.06)
    text(d, 11.4, 24.6, "SER. NO. WG", 2.3, 18.9, bold=0.06)
    text(d, 13.8, 27.6, "MADE IN W.- GERMANY", 2.0, 28.6, bold=0.05)
    return d[0]


def label_fuse():
    d = plate(62, 15.4, (206, 206, 204), 13)
    art.ImageDraw.Draw(d[0]).line((18.2 * 13, 0, 18.2 * 13, 15.4 * 13), fill=INK, width=4)
    text(d, 1.6, 9.0, "T 400mA", 2.7, 15.1)
    text(d, 40.1, 4.0, "WARNING", 2.5, 17.6, anchor="m")
    for i, s in enumerate(("For continued protection", "against fire, replace only with", "same type and ratings of fuse.")):
        text(d, 40.1, 7.7 + i * 3.15, s, 1.95, (29.4, 37, 39)[i], anchor="m")
    return d[0]


def label_bottom():
    d = plate(53, 23.5, (212, 214, 214), 10)
    g = art.ImageDraw.Draw(d[0])
    g.rectangle((12, 12, 518, 223), outline=INK, width=4)
    text(d, 26.5, 7.4, "WARNING", 2.9, 26, bold=0.12, anchor="m")
    for i, s in enumerate(("HIGH VOLTAGE INSIDE. DO", "NOT OPEN CABINET. REFER", "TO QUALIFIED PERSONNEL.")):
        text(d, 5.4, 12.2 + i * 3.7, s, 2.05, 42 if i < 2 else 40, bold=0.04)
    return d[0]


def philips(w, k, ink):
    """The word PHILIPS as on the badge: heavy upright capitals, all of one stroke. Drawn, w mm wide."""
    adv, gap, st, tall = {"P": 0.74, "H": 0.8, "I": 0.27, "L": 0.62, "S": 0.7}, 0.15, 0.27, 1.0
    word = "PHILIPS"
    total = sum(adv[c] for c in word) + gap * (len(word) - 1)

    def draw(d, ss):
        u = w * k * ss / total

        def box(x0, y0, x1, y1, fill=255, r=0.0, corners=(True,) * 4):
            d.rounded_rectangle((x0 * u, y0 * u, x1 * u, y1 * u), r * u, fill=fill, corners=corners)

        x = 0.0
        for c in word:
            a = adv[c]
            if c in "PHIL":
                box(x, 0, x + st, tall)
            if c == "P":
                box(x, 0, x + a, 0.64, 255, 0.31, (False, True, True, False))
                box(x + st, 0.19, x + a - st * 0.95, 0.45, 0, 0.12, (False, True, True, False))
            elif c == "H":
                box(x + a - st, 0, x + a, tall)
                box(x, 0.39, x + a, 0.61)
            elif c == "L":
                box(x, tall - 0.21, x + a, tall)
            elif c == "S":  # an upper and a lower bow that share the middle stroke
                box(x, 0, x + a, 0.6, 255, 0.29)
                box(x, 0.4, x + a, tall, 255, 0.29)
                box(x + st * 0.95, 0.19, x + a + 0.01, 0.4, 0, 0.09, (True, False, False, True))
                box(x - 0.01, 0.6, x + a - st * 0.95, 0.81, 0, 0.09, (False, True, True, False))
                box(x + a * 0.5, 0.19, x + a + 0.01, 0.32, 0)
                box(x - 0.01, 0.68, x + a * 0.5, 0.81, 0)
            x += a + gap

    mask = _mask(w * k, w * k * tall / total, draw)
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.paste((*ink, 255), (0, 0), mask)
    return im


def mon_badge(k=16):
    """Black plate at the left of the chin: the word, and the small shield in outline at the right end."""
    im = art.Image.new("RGB", (round(43.5 * k), round(8.2 * k)), (24, 22, 21))
    lg = philips(18.6, k, (176, 172, 164))
    im.paste(lg, (round(2.3 * k), round(1.7 * k)), lg)
    d = art.ImageDraw.Draw(im)
    x, y, g = 35.6 * k, 1.8 * k, (112, 107, 100)
    d.rounded_rectangle((x, y, x + 5.0 * k, y + 4.9 * k), 0.9 * k, outline=g, width=5, corners=(False, False, True, True))
    for i in range(3):  # its waves
        yy = y + (1.75 + i * 0.75) * k
        d.line([(x + 0.8 * k + j * k * 3.4 / 16, yy - math.sin(j * math.tau / 16) * 0.24 * k) for j in range(17)], fill=g, width=4)
    return im


def mon_name(w=50.4, k=20, ink=(38, 34, 32)):
    """"COMPUTER MONITOR" in the thin square letters of the chin: every letter as tall as the next, open strokes."""
    h, lw = 3.5, 0.5
    # strokes in letter widths and heights, y downwards; "q" = corners that are rounded
    glyph = {"c": [[(1, 0), (0, 0), (0, 1), (1, 1)]], "o": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0), (0.2, 0)]], "m": [[(0, 1), (0, 0), (1, 0), (1, 1)], [(0.5, 0), (0.5, 1)]],
             "p": [[(0, 1), (0, 0), (1, 0), (1, 0.62), (0, 0.62)]], "u": [[(0, 0), (0, 1), (1, 1), (1, 0)]], "t": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
             "e": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, 0.52), (0, 0.52)]], "r": [[(0, 1), (0, 0), (1, 0)]], "n": [[(0, 1), (0, 0), (1, 0), (1, 1)]], "i": [[(0, 0), (0, 1)]]}  # fmt: skip
    wide = {"m": 4.1, "r": 2.0, "t": 2.6, "i": 0.0, " ": 0.8}
    word = "computer monitor"
    natural = sum(wide.get(c, 2.8) for c in word) + 0.95 * (len(word) - 1)

    def draw(d, ss):
        q = k * ss
        sx = (w - 2 * lw) / natural
        x = lw
        for c in word:
            a = wide.get(c, 2.8) * sx
            for line in glyph.get(c, ()):
                pts = [((x + px * a) * q, (lw + py * h) * q) for px, py in line]
                d.line(pts, fill=255, width=round(lw * q), joint="curve")
            x += a + 0.95 * sx

    mask = _mask(w * k, (h + 2 * lw) * k, draw)
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.paste((*ink, 255), (0, 0), mask)
    return im


def mon_sign(name, k=26, ink=(38, 34, 32)):
    """Signs over the three knobs: on/off, volume wedge, brightness sun, contrast disc; 4.4 mm squares."""

    def draw(d, ss):
        q = k * ss
        c, lw = 2.2 * q, round(0.36 * q)
        ring = lambda r: (c - r * q, c - r * q, c + r * q, c + r * q)  # noqa: E731
        if name == "on":
            d.arc(ring(1.5), -55, 235, fill=255, width=lw)
            d.line((c, 0.35 * q, c, 2.2 * q), fill=255, width=lw)
        elif name == "vol":
            p = [(0.3 * q, 3.4 * q), (4.0 * q, 3.4 * q), (4.0 * q, 1.4 * q)]
            d.line([*p, p[0], p[1]], fill=255, width=lw, joint="curve")
        elif name == "sun":
            d.ellipse(ring(1.05), outline=255, width=lw)
            for i in range(8):
                a = math.tau * i / 8
                d.line((c + 1.4 * q * math.cos(a), c + 1.4 * q * math.sin(a), c + 2.15 * q * math.cos(a), c + 2.15 * q * math.sin(a)), fill=255, width=round(0.3 * q))
        else:
            d.ellipse(ring(1.55), outline=255, width=lw)
            d.pieslice(ring(1.5), -90, 90, fill=255)

    mask = _mask(4.4 * k, 4.4 * k, draw)
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.paste((*ink, 255), (0, 0), mask)
    return im


def label_monitor():
    """The rear of this monitor is seen in no photo: a plain plate with what its front says."""
    d = plate(74, 40, (30, 29, 30), 9)
    w = (214, 214, 210)
    art.ImageDraw.Draw(d[0]).rectangle((9, 9, 657, 351), outline=w, width=4)
    lg = philips(26, 9, w)
    d[0].paste(lg, (36, 36), lg)
    text(d, 4, 17, "COMPUTER MONITOR", 2.3, 34, w)
    text(d, 4, 22.4, "220 V~  50 Hz", 2.3, None, w)
    return d[0]


def mesh():
    """Fine woven screen behind the top slots: 168852198237/02 and 298321265925/10."""
    n, p = 384, 8
    im = art.Image.new("RGB", (n, 64), (74, 67, 58))
    d = art.ImageDraw.Draw(im)
    for i in range(0, n, p):
        for j in range(0, 64, p):
            d.ellipse((i + 1, j + 1, i + p - 1.6, j + p - 1.6), fill=(16, 14, 13))
    return im


def ink(s, size, w, color=WHITE, k=14, spec="Nimbus Sans", bold=0.03):
    f = art.font(spec, size * k * 1.39)
    st = round(bold * k)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls", stroke_width=st)
    im = art.Image.new("RGBA", (x1 - x0 + 4, y1 - y0 + 4), (*color, 0))
    art.ImageDraw.Draw(im).text((2 - x0, 2 - y0), s, font=f, fill=(*color, 255), anchor="ls", stroke_width=st, stroke_fill=(*color, 255))
    return im.resize((round(w * k), im.height), art.Image.LANCZOS)


# rear lettering: text, height of capitals, width, x and z of its middle (mm on the panel), read from the squared-up photo
REAR = [("RESET", 2.7, 12.3, 175.6, 52.6), ("RS 232 C", 2.7, 17.4, 148.4, 29.0), ("VIDEO", 2.6, 12.0, 111.6, 35.8), ("CASSETTE", 2.7, 21.6, 70.0, 23.9),
        ("CARTRIDGE", 2.7, 25.2, 7.8, 34.2), ("GND", 2.7, 9.4, -37.6, 12.3), ("AUDIO", 2.7, 14.0, -50.9, 10.3), ("POWER", 2.7, 16.4, -82.7, 53.8),
        ("I", 2.4, 1.0, -92.6, 50.8), ("O", 2.6, 2.7, -116.0, 50.8), ("ON", 2.6, 6.2, -92.8, 31.2), ("OFF", 2.6, 8.2, -116.2, 31.2), ("IEEE - 488", 2.7, 20.6, -100.3, 23.7),
        ("sI", 2.3, 0.9, -91.9, 40.2), ("s0", 2.5, 1.7, -116.9, 40.2)]  # fmt: skip


# --- keys ------------------------------------------------------------------------


def graphics(d, s, name, lw):
    """One front graphic, s px square; keys share names with c64_art.petscii where the shape is the same."""
    own = {"h1b": [((0, .24), (1, .24))], "h2b": [((0, .76), (1, .76))], "v1b": [((.24, 0), (.24, 1))], "v2b": [((.76, 0), (.76, 1))],
           "hh": [((0, .4), (1, .4)), ((0, .6), (1, .6))], "vv": [((.4, 0), (.4, 1)), ((.6, 0), (.6, 1))]}  # fmt: skip
    bars = {"cTL": ((0, 0, 1, .2), (0, 0, .2, 1)), "cTR": ((0, 0, 1, .2), (.8, 0, 1, 1)), "cBL": ((0, .8, 1, 1), (0, 0, .2, 1)), "cBR": ((0, .8, 1, 1), (.8, 0, 1, 1))}
    tri = {"triUL": ((0, 0), (1, 0), (0, 1)), "triUR": ((0, 0), (1, 0), (1, 1))}
    o = lw
    q = s - 2 * lw
    if name in own or name in bars or name in tri:
        d.rectangle((o, o, o + q, o + q), outline=WHITE, width=lw)
        for a, b in own.get(name, ()):
            d.line((o + a[0] * q, o + a[1] * q, o + b[0] * q, o + b[1] * q), fill=WHITE, width=lw)
        for x0, y0, x1, y1 in bars.get(name, ()):
            d.rectangle((o + x0 * q, o + y0 * q, o + x1 * q, o + y1 * q), fill=WHITE)
        if name in tri:
            d.polygon([(o + x * q, o + y * q) for x, y in tri[name]], fill=WHITE)
    elif name in ("disc", "ring"):  # white disc or ring that nearly fills its white frame: only the corners stay dark
        d.rectangle((o, o, o + q, o + q), outline=WHITE, width=lw)
        r = q * 0.485
        c = o + q / 2
        d.ellipse((c - r, c - r, c + r, c + r), fill=WHITE)
        if name == "ring":
            r *= 0.6
            d.ellipse((c - r, c - r, c + r, c + r), fill=(*WHITE, 0))
    elif name in ("spade", "heart", "club", "diam"):  # white on the bare key
        suit(d, o, q, name)
    else:
        petscii(d, o, o, q, name, WHITE, LIGHT_SIDE, lw)


def suit(d, o, s, name):
    def el(x, y, r):
        d.ellipse((o + (x - r) * s, o + (y - r) * s, o + (x + r) * s, o + (y + r) * s), fill=WHITE)

    def poly(*p):
        d.polygon([(o + x * s, o + y * s) for x, y in p], fill=WHITE)

    if name == "heart":
        el(0.28, 0.32, 0.27)
        el(0.72, 0.32, 0.27)
        poly((0.04, 0.44), (0.96, 0.44), (0.5, 1))
    elif name == "spade":
        el(0.27, 0.6, 0.25)
        el(0.73, 0.6, 0.25)
        poly((0.05, 0.5), (0.95, 0.5), (0.5, 0))
        poly((0.5, 0.5), (0.7, 1), (0.3, 1))
    elif name == "club":
        el(0.5, 0.26, 0.25)
        el(0.25, 0.62, 0.25)
        el(0.75, 0.62, 0.25)
        poly((0.5, 0.4), (0.68, 1), (0.32, 1))
    else:
        poly((0.5, 0), (0.9, 0.5), (0.5, 1), (0.1, 0.5))


def keytop(k):
    w, h = keys.top_size(k)
    q = PPM * 3
    dark = k["dark"]
    im = art.Image.new("RGB", (round(w * q), round(h * q)), DARK if dark else LIGHT)
    d = (im, q)
    g = art.ImageDraw.Draw(im)
    s = k["text"]
    ways = {"up": "u", "down": "d", "left": "l", "right": "r"}

    def arrow(x, y, ln, way):
        """Open-headed arrow as on the caps."""
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        lw = round(0.42 * q)
        tip = ((x + dx * ln / 2) * q, (y + dy * ln / 2) * q)
        g.line(((x - dx * ln / 2) * q, (y - dy * ln / 2) * q, *tip), fill=LEGEND, width=lw)
        e = ln * 0.36
        for sg in (-1, 1):
            g.line((*tip, tip[0] + (-dx * e - dy * sg * e) * q, tip[1] + (-dy * e - dx * sg * e) * q), fill=LEGEND, width=lw)

    if s in ways:
        arrow(w / 2, h / 2, 4.6, ways[s])
    elif s == "C=":
        for m in emblem_masks(4.6 * q):
            im.paste(LEGEND, (round((w / 2 - 2.5) * q), round((h / 2 - 2.4) * q)), m)
    elif "\n" in s:
        a, b = s.split("\n")
        if len(a) > 2 or len(b) > 2 and b != "left":
            x = w / 2 - (0.6 if k["w"] > 25 else 0)
            for i, t in enumerate((a, b)):
                text(d, x, h / 2 - 0.5 + i * 3.2, t, 2.5, None, LEGEND, "Nimbus Sans Narrow", 0.02, "m")
        else:
            if a == "up":
                arrow(w / 2, h / 2 - 2.9, 3.0, "u")
            else:
                text(d, w / 2, h / 2 - (1.2 if a in ":<>" else 1.0), a, 3.1, None, LEGEND, bold=0.06, anchor="m")
            if b == "left":
                arrow(w / 2, h / 2 + 2.6, 3.4, "l")
            else:
                text(d, w / 2, h / 2 + (3.2 if b in ",.;" else 4.2), b, 4.1, None, LEGEND, bold=0.07, anchor="m")
    elif len(s) > 2 and s[0] != "F":
        text(d, w / 2 - (0.5 if k["w"] > 25 and s != "RETURN" else 0), h / 2 + 1.2 if s != "RETURN" else 6.4, s, 2.6, None, LEGEND, "Nimbus Sans Narrow", 0.02, "m")
    elif s:
        n = {"*": 5.6, "00": 3.9, "CE": 3.7, "π": 4.6, "–": 5.0}.get(s, 3.3 if s[0] == "F" and len(s) > 1 else 4.6)
        y = {"*": 4.4, "–": 1.9, "+": 2.2, ".": 0.5}.get(s, 2.1)
        text(d, w / 2, h / 2 + y, s, n, None, LEGEND, "Nimbus Sans" if s != "π" else "Nimbus Roman:bold:italic", 0.07, "m")
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def artwork(a):
    art.grain(a)
    out = {}
    at = art.Atlas(2048, 1792, pad=5)

    def put(name, pic):
        pic = pic.convert("RGBA")
        out[name] = (at.add(pic), pic.width / pic.height)

    put("mark", raised((BLUE, BLUE, RED), 15))
    put("mark_edge", raised(((214, 217, 219),) * 3, 12, 0.42))
    put("mark_foot", raised(((120, 124, 128),) * 3, 8, 0.42))
    put("label610", label610())
    put("label_fuse", label_fuse())
    put("label_bottom", label_bottom())
    put("label_mon", label_monitor())
    put("mesh", mesh())
    put("mon_badge", mon_badge())
    put("mon_name", mon_name())
    for s in ("on", "vol", "sun", "con"):
        put("mon_" + s, mon_sign(s))
    for s, size, w, *_ in REAR:
        put("t" + s, ink(s.lstrip("s") if len(s) == 2 and s[0] == "s" else s, size, w))
    for s, w in (("VIDEO IN", 9.5), ("V-HOLD", 8.4), ("HEIGHT", 8.2), ("WIDTH", 7.4)):
        put("n" + s, ink(s, 2.0, w, (60, 55, 50), 16, "Nimbus Sans", 0.0))
    for name in {k["front"] for k in keys.key_list() if k["front"]}:
        n = 132
        im = art.Image.new("RGBA", (round(n * 1.2), n), (*WHITE, 0))
        sq = art.Image.new("RGBA", (n, n), (*WHITE, 0))
        graphics(art.ImageDraw.Draw(sq), n, name, 7)
        im = sq.resize((round(n * 1.2), n), art.Image.LANCZOS)
        put("g_" + name, im.resize((58, 48), art.Image.LANCZOS))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c).convert("RGBA"))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/cbm_prints.png")

    ka = art.Atlas(2048, 1280, bg=(*LIGHT, 255), pad=3)
    flat = []
    for c in (LIGHT, DARK, LIGHT_SIDE, DARK_SIDE):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        flat.append(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2))
    out["blank"], out["side"] = flat[:2], flat[2:]
    out["keys"] = [ka.add(keytop(k)) if k["text"] else None for k in keys.key_list()]
    ka.im.convert("RGB").save(f"{a}/cbm_keys.png")
    return out


__all__ = ["artwork", "math"]
