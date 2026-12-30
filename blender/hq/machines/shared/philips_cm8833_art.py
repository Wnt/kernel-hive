"""Printed matter of the Philips CM8833 monitor and the drawing helpers it shares with nms8250_art
(Pillow only, no photo is used). The Philips word mark and the cubes are traced shapes in their own
units; lettering is Helvetica Neue, Times and Avenir from macOS, else what fc-match gives.
A machine that borrows the monitor calls `monitor_prints(put)` while filling its own atlas."""

import math
import os

import art

PALE, BLACK = (190, 186, 178), (24, 24, 26)
SYS = "/System/Library/Fonts/"
FACES = {
    "reg": (SYS + "HelveticaNeue.ttc", "Regular", "Nimbus Sans"),
    "med": (SYS + "HelveticaNeue.ttc", "Medium", "Nimbus Sans"),
    "bold": (SYS + "HelveticaNeue.ttc", "Bold", "Nimbus Sans:bold"),
    "light": (SYS + "HelveticaNeue.ttc", "Light", "Nimbus Sans"),
    "lightit": (SYS + "HelveticaNeue.ttc", "Light Italic", "Nimbus Sans:italic"),
    "boldit": (SYS + "HelveticaNeue.ttc", "Bold Italic", "Nimbus Sans:bold:italic"),
    "serif": (SYS + "Times.ttc", "Bold", "Nimbus Roman:bold"),
    "geo": (SYS + "Avenir.ttc", "Book", "URW Gothic"),
}
_index = {}
WORD_W = 5.33


def face(name, px):
    path, style, spec = FACES[name]
    px = max(4, round(px))
    if not os.path.exists(path):
        return art.font(spec, px)
    if name not in _index:
        for i in range(24):
            try:
                if art.ImageFont.truetype(path, 10, index=i).getname()[1] == style:
                    _index[name] = i
                    break
            except OSError:
                break
        else:
            raise ValueError(f"no {style} in {path}")
    return art.ImageFont.truetype(path, px, index=_index[name])


def inked(mask, ink):
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.putalpha(mask)
    return im


def words(rows, cap, k, ink, width=None, lead=1.4, align="l", stretch=1.0):
    """Lines of text as a mask in ink. rows: [[(face, string), ...], ...]; cap = height of H in mm;
    `width` mm sets the longest line (letters are stretched to it)."""
    ss = 4
    u = k * ss
    lines = []
    for runs in rows:
        fs = [(face(n, cap * u * 100 / -face(n, 100).getbbox("H", anchor="ls")[1]), s) for n, s in runs]
        lines.append((fs, sum(f.getlength(s) for f, s in fs)))
    w = max(x for _, x in lines)
    pad = cap * 0.35 * u
    h = (len(rows) - 1) * lead * cap * u + cap * u
    im = art.Image.new("L", (round(w + 2 * pad), round(h + 2 * pad)), 0)
    d = art.ImageDraw.Draw(im)
    for i, (fs, ln) in enumerate(lines):
        x = pad + (0 if align == "l" else (w - ln) / 2)
        for f, s in fs:
            d.text((x, pad + cap * u + i * lead * cap * u), s, font=f, fill=255, anchor="ls")
            x += f.getlength(s)
    sx = stretch if width is None else width * u / w
    return inked(im.resize((max(1, round(im.width * sx / ss)), round(im.height / ss)), art.Image.LANCZOS), ink)


def disc(d, x, y, r, fill=255):
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def stroke(d, pts, w, fill=255):
    """Round-jointed, butt-ended line."""
    d.line(pts, fill=fill, width=round(w), joint="curve")
    for i, (x, y) in enumerate(pts):
        if min(math.dist((x, y), pts[0]), math.dist((x, y), pts[-1])) > w * 0.6:
            disc(d, x, y, w / 2 - 0.5, fill)


def curve(pts, n=14):
    """Catmull-Rom through the points."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, e in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t**3) for j in (0, 1)))  # fmt: skip
    return [*out, pts[-1]]


def word(d, x0, y0, h, on=255, off=0):
    """PHILIPS, h high, top-left corner at x0, y0. Drawn in units of the letter height, y down."""
    q = lambda x, y: (x0 + x * h, y0 + y * h)  # noqa: E731

    def bar(a, b, c, e):
        d.rectangle((*q(a, b), *q(c, e)), fill=on)

    for x in (0.0, 3.745):
        bar(x, 0, x + 0.27, 1)
        for a, b, c, e, col in ((x, 0, x + 0.82, 0.785, on), (x + 0.27, 0.235, x + 0.55, 0.55, off)):
            r = (e - b) / 2
            arc = [q(c - r + r * math.cos(t), b + r + r * math.sin(t)) for t in (math.pi * (i / 24 - 0.5) for i in range(25))]
            d.polygon([q(a, b), *arc, q(a, e)], fill=col)
    bar(0.96, 0, 1.23, 1)
    bar(1.54, 0, 1.81, 1)
    bar(1.2, 0.39, 1.6, 0.61)
    bar(2.045, 0, 2.325, 1)
    bar(2.56, 0, 2.83, 1)
    bar(2.6, 0.775, 3.115, 1)
    bar(3.24, 0, 3.51, 1)
    s = curve([(5.27, 0.13), (5.17, 0.128), (5.05, 0.125), (4.83, 0.17), (4.78, 0.31), (4.93, 0.45), (5.13, 0.56), (5.205, 0.71), (5.1, 0.85), (4.9, 0.875), (4.77, 0.875), (4.66, 0.875)])
    stroke(d, [q(*p) for p in s], 0.25 * h, on)


def canvas(w, h, k, ss=4):
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    return im, art.ImageDraw.Draw(im), k * ss


def done(im, ink, ss=4):
    return inked(im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS), ink)


def wordmark(h, k, ink):
    im, d, u = canvas(WORD_W * h + 0.2, h + 0.2, k)
    word(d, 0.1 * u, 0.1 * u, h * u)
    return done(im, ink)


def cubes(w, k):
    """Three small cubes, each with a blue, a red and a green face."""
    ss = 4
    u = w * k * ss / 4.0
    im = art.Image.new("RGBA", (round(4.0 * u), round(3.62 * u)), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    c30 = math.cos(math.radians(30))
    for cx, cy in ((2.0, 0.98), (1.02, 2.62), (2.98, 2.62)):
        r = 0.98
        g = 0.05
        ctr, top, bot = (cx, cy), (cx, cy - r), (cx, cy + r)
        ul, ur = (cx - r * c30, cy - r / 2), (cx + r * c30, cy - r / 2)
        ll, lr = (cx - r * c30, cy + r / 2), (cx + r * c30, cy + r / 2)
        for pts, col in (((top, ctr, ll, ul), (38, 80, 170)), ((top, ur, lr, ctr), (206, 44, 40)), ((ctr, lr, bot, ll), (36, 150, 88))):
            mx, my = sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4
            d.polygon([((mx + (x - mx) * (1 - 2 * g)) * u, (my + (y - my) * (1 - 2 * g)) * u) for x, y in pts], fill=(*col, 255))
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def drawn(w, h, k, ink, fn):
    """A small line symbol: fn(draw, scale) in millimetres."""
    im, d, u = canvas(w, h, k)
    fn(d, u)
    return done(im, ink)


def relief(pic, face_c=(196, 192, 183), shade=(120, 116, 106), lit=(240, 238, 232)):
    """Raised lettering in the colour of its panel: a lit upper left and a shaded lower right edge."""
    from PIL import ImageChops

    a = pic.getchannel("A")
    o = max(1, round(pic.height / 22))
    big = art.Image.new("L", (a.width + 4 * o, a.height + 4 * o), 0)
    big.paste(a, (2 * o, 2 * o))
    out = art.Image.new("RGBA", big.size, (*shade, 0))
    out.putalpha(ImageChops.offset(big, o, o))
    for col, off in ((lit, -o), (face_c, 0)):
        lay = art.Image.new("RGBA", big.size, (*col, 0))
        lay.putalpha(ImageChops.offset(big, off, off))
        out.alpha_composite(lay)
    return out


def sheet(w, h, k, bg):
    ss = 2
    u = k * ss
    im = art.Image.new("RGB", (round(w * u), round(h * u)), bg)
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, cap, n="reg", ink=BLACK, anchor="ls", width=None):
        px = cap * u * 100 / -face(n, 100).getbbox("H", anchor="ls")[1]
        f = face(n, px)
        if width:
            m = art.Image.new("L", (round(f.getlength(s)) + 4, round(cap * u * 1.6)), 0)
            art.ImageDraw.Draw(m).text((2, cap * u * 1.2), s, font=f, fill=255, anchor="ls")
            m = m.resize((round(width * u), m.height), art.Image.LANCZOS)
            im.paste(ink, (round(x * u), round((y - cap * 1.2) * u)), m)
        else:
            d.text((x * u, y * u), s, font=f, fill=ink, anchor=anchor)

    def end():
        return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS).convert("RGBA")

    return im, d, u, t, end


def square_mark(d, u, x, y, s):
    d.rectangle((x * u, y * u, (x + s) * u, (y + s) * u), outline=BLACK, width=round(0.42 * u))
    d.rectangle(((x + s * 0.29) * u, (y + s * 0.29) * u, (x + s * 0.71) * u, (y + s * 0.71) * u), outline=BLACK, width=round(0.38 * u))


def rating_mon(k):
    """Type plate of the monitor, 53.5 x 35 mm; the serial number is left blank."""
    im, d, u, t, end = sheet(53.5, 35, k, (231, 230, 226))
    t(2.4, 5.2, "TYPE CM8833/00G", 3.0, "bold", width=39)
    t(2.8, 10.2, "220V", 2.9, "bold")
    d.line([((13.0 + 0.45 * i) * u, (8.7 - 0.8 * math.sin(i * math.pi / 5)) * u) for i in range(11)], fill=BLACK, width=round(0.3 * u))
    t(19.4, 10.2, "50Hz", 2.9, "bold")
    t(38.4, 10.2, "75W", 2.9, "bold")
    word(d, 14.6 * u, 14.2 * u, 3.8 * u, BLACK, (231, 230, 226))
    for i, s in enumerate(("N", "FI", "S")):
        x = 12.6 + 6.1 * i
        d.ellipse(((x - 2.4) * u, 19.9 * u, (x + 2.4) * u, 24.7 * u), outline=BLACK, width=round(0.28 * u))
        t(x, 23.4, s, 2.2, "light", anchor="ms")
    d.ellipse((28.6 * u, 19.4 * u, 32.4 * u, 24.8 * u), outline=BLACK, width=round(0.28 * u))
    t(30.5, 22.0, "+", 1.8, "bold", anchor="ms")
    t(30.5, 24.2, "S", 1.6, "bold", anchor="ms")
    t(33, 24.6, "PZ1", 1.9, "light", width=6.4)
    square_mark(d, u, 40.6, 18.8, 5.8)
    t(3, 28.4, "Made in Taiwan", 2.6, "bold", width=28.5)
    return end()


def approval(k):
    """Grey four-language radiation notice, 75 x 73 mm (stuck on at 0.72 of that)."""
    im, d, u, t, end = sheet(75, 73, k, (150, 147, 152))
    ink = (30, 30, 36)
    y = -0.6
    for head, lines in (
        ("General approbation Vfg 1046/1984", ("The X-radiation occurring in this apparatus", "is adequately screened.", "Max. accelerating voltage 25.0 KV.")),
        ("Allgemeine Genehmigung Vfg 1046/1984", ("Die in diesem Gerät entstehende", "Röntgenstrahlung ist ausreichend abgeschirmt.",
                                                  "Beschleunigungsspannung max. 25.0 KV.", "Zulassung NDS 601/86 RO.")),
        ("Approbation général Vfg 1046/1984", ("La protection contre les rayons-X", "engendrés par cet appareil est efficacement assurée.",
                                               "Tension d’accélération maxi. 25.0 KV.")),
        ("Aprobación general Vfg 1046/1984", ("La protección contra la radiación X generada", "en este aparato es más que suficiente.",
                                              "Tensión de aceleración: 25.0 KV máx.")),
    ):  # fmt: skip
        if y > 1:
            d.line([(3 * u, (y + 0.2) * u), (72 * u, (y + 0.2) * u)], fill=ink, width=round(0.3 * u))
        t(3, y + 3.9, head, 2.05, "bold", ink)
        for i, s in enumerate(lines):
            t(3, y + 7.3 + 3.35 * i, s, 2.05, "reg", ink)
        y += 17.5 + 3.35 * (len(lines) - 3)
    return end()


def monitor_prints(put):
    """Hands every print of the monitor to `put(name, picture, pixels per mm)`."""
    k = 16
    put("philips_mon", wordmark(6.0, k, BLACK), k)
    put("cubes", cubes(9.6, 28), 28)
    put("m_personal", words([[("geo", "PERSONAL MONITOR")]], 3.1, k, (52, 50, 54), 35.4), k)
    put("m_cm", words([[("bold", "CM 8833")]], 3.7, k, BLACK, 22.6), k)
    for n, s, w in (("m_in2", "INPUT  II", 13.6), ("m_in1", "INPUT  I", 13.2), ("m_green", "GREEN", 9.6)):
        put(n, words([[("light", s)]], 2.2, 24, BLACK, w), 24)

    def sym(name, w, h, fn, ink=(40, 40, 42)):
        put(name, drawn(w, h, 28, ink, fn), 28)

    ln = lambda d, u, pts, w=0.26: d.line([(x * u, y * u) for x, y in pts], fill=255, width=round(w * u), joint="curve")  # noqa: E731
    el = lambda d, u, x, y, r, **kw: d.ellipse(((x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u), **kw)  # noqa: E731

    def shift(d, u):
        d.rounded_rectangle((0.15 * u, 0.15 * u, 3.4 * u, 2.6 * u), radius=0.5 * u, outline=255, width=round(0.26 * u))
        d.rounded_rectangle((1.2 * u, 0.55 * u, 3.0 * u, 2.2 * u), radius=0.7 * u, outline=255, width=round(0.26 * u))

    def sun(d, u):
        el(d, u, 1.6, 1.6, 0.8, outline=255, width=round(0.26 * u))
        for i in range(8):
            a = math.pi / 4 * i
            ln(d, u, [(1.6 + 1.1 * math.cos(a), 1.6 + 1.1 * math.sin(a)), (1.6 + 1.5 * math.cos(a), 1.6 + 1.5 * math.sin(a))])

    def half(d, u):
        el(d, u, 1.4, 1.4, 1.2, outline=255, width=round(0.26 * u))
        d.pieslice((0.2 * u, 0.2 * u, 2.6 * u, 2.6 * u), -90, 90, fill=255)

    def dots(d, u):
        el(d, u, 1.4, 1.4, 1.2, outline=255, width=round(0.24 * u))
        for i in range(3):
            a = math.pi * 2 / 3 * i - math.pi / 2
            el(d, u, 1.4 + 0.55 * math.cos(a), 1.4 + 0.55 * math.sin(a), 0.42, fill=255 if i else None, outline=255, width=round(0.2 * u))

    sym("m_shift", 3.6, 2.8, shift)
    sym("m_sun", 3.2, 3.2, sun)
    sym("m_half", 2.8, 2.8, half)
    sym("m_dots", 2.8, 2.8, dots)
    sym("m_vol", 3.6, 1.6, lambda d, u: ln(d, u, [(0.2, 1.4), (3.4, 1.4), (3.4, 0.2), (0.2, 1.4), (3.4, 1.4)]))

    def rgb(d, u):
        el(d, u, 1.3, 0.55, 0.45, outline=255, width=round(0.2 * u))
        el(d, u, 0.55, 1.6, 0.45, outline=255, width=round(0.2 * u))
        el(d, u, 1.75, 1.6, 0.45, fill=255)

    sym("m_rgb", 2.4, 2.2, rgb)
    sym("m_out", 3.2, 1.4, lambda d, u: ln(d, u, [(0.1, 1.25), (0.8, 1.25), (0.8, 0.15), (2.4, 0.15), (2.4, 1.25), (3.1, 1.25)]))
    sym("m_in", 3.2, 1.6, lambda d, u: ln(d, u, [(0.1, 1.4), (0.8, 1.4), (0.8, 0.15), (2.4, 0.15), (2.4, 1.4), (3.1, 1.4), (0.1, 1.4)]))

    def power(d, u):
        el(d, u, 1.4, 1.4, 1.2, outline=255, width=round(0.24 * u))
        ln(d, u, [(1.4, 0.7), (1.4, 2.1)])

    sym("m_power", 2.8, 2.8, power)
    sym("m_led", 1.8, 1.8, lambda d, u: el(d, u, 0.9, 0.9, 0.85, fill=255), (20, 46, 26))
    put("rating_mon", rating_mon(10.5), 10.5)
    put("approval", approval(9), 9)
    # raised lettering of the rear panel
    for n, s, w in (("e_status", "STATUS", 12.2), ("e_rgb", "RGB", 6.4), ("e_cvbs", "CVBS IN", 12.0), ("e_audio", "AUDIO IN", 13.0),
                    ("e_ttl", "TTL  RGB", 13.4), ("e_vcr", "VCR", 5.6), ("e_vh", "V. HEIGHT", 14.2), ("e_vc", "V. CENTERING", 19.4), ("e_hw", "H. WIDTH", 12.4)):  # fmt: skip
        put(n, relief(words([[("med", s)]], 2.2, 18, BLACK, w)), 18)
    tv = lambda d, u: d.rounded_rectangle((0.3 * u, 0.3 * u, 6.7 * u, 4.7 * u), radius=0.9 * u, outline=255, width=round(0.5 * u))  # noqa: E731

    def esym(name, fn, w=7.0, h=5.0):
        put(name, relief(drawn(w, h, 18, BLACK, fn)), 18)

    esym("e_tv", tv)

    def note(d, u):
        el(d, u, 1.2, 4.2, 0.8, outline=255, width=round(0.45 * u))
        ln(d, u, [(1.9, 4.2), (1.9, 0.3), (3.4, 2.2)], 0.5)

    esym("e_note", note, 4.0, 5.2)
    esym("e_tvh", lambda d, u: (tv(d, u), ln(d, u, [(2.7, 1.0), (2.7, 4.0)], 0.4), ln(d, u, [(4.3, 1.0), (4.3, 4.0)], 0.4), ln(d, u, [(3.5, 1.0), (3.5, 4.0)], 0.5)))
    esym("e_tvc", lambda d, u: (tv(d, u), ln(d, u, [(0.6, 2.4), (6.4, 2.4)], 0.5), ln(d, u, [(1.4, 0.4), (1.4, 2.4)], 0.5), ln(d, u, [(5.6, 0.4), (5.6, 2.4)], 0.5)))
    esym("e_tvw", lambda d, u: (tv(d, u), ln(d, u, [(0.6, 2.0), (6.4, 2.0)], 0.4), ln(d, u, [(0.6, 3.0), (6.4, 3.0)], 0.4)))
    ink = (40, 40, 42)
    for n, w, s, legs in (("s_in1", 18.5, "INPUT  I", False), ("s_in2", 56.0, "INPUT  II", True)):
        im, d, u, t, end = sheet(w, 5.2, 18, (214, 211, 203))
        t(w / 2, 3.7, s, 2.3, "reg", ink, "ms")
        if legs:
            for a, b in ((8, 18), (39, 53)):
                d.line([(a * u, 2.6 * u), (b * u, 2.6 * u)], fill=ink, width=round(0.35 * u))
            d.line([(53 * u, 2.6 * u), (53 * u, 4.6 * u)], fill=ink, width=round(0.35 * u))
            d.line([(8 * u, 2.6 * u), (8 * u, 4.6 * u)], fill=ink, width=round(0.35 * u))
        put(n, end(), 18)
