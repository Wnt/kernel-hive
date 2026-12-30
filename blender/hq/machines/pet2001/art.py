"""Printed matter for the PET 2001: badge strip, labels, cassette lid and key plates (Pillow only).
Everything is drawn; positions and wording are read from the photos in sources.md."""

import math

import art
from machines.c64.art import chicken, done, face, plate, word

SILVER, INK = (190, 191, 191), (22, 22, 24)
SWATCH = {"void": "#060606", "dark": "#19191b", "gold": "#8c7748", "pcb": "#2f3024", "cream": "#e9dfc2",
          "ivory": "#e9e7dd", "sticker": "#6e6b64", "pcbin": "#8c4522"}  # fmt: skip
BLUE, GREY, SAND, RED, TEAL = (146, 175, 193), (168, 166, 178), (190, 187, 175), (142, 14, 32), (8, 84, 136)
# (label, graphic, plate colour, width in keys, height in keys)
MAIN = [
    [("!", "left4"), ('"', "low4"), ("#", "top1"), ("$", "bot1"), ("%", "lef1"), ("'", "rig1"), ("&", "chk"),
     ("\\", "chkL"), ("(", "chkD"), (")", "triUL"), ("<-", "triUR")],
    [("Q", "disc"), ("W", "ring"), ("E", "h.2"), ("R", "h.8"), ("T", "v.2"), ("Y", "v.8"), ("U", "aSE"),
     ("I", "aSW"), ("O", "LT"), ("P", "TR"), ("^", "pi")],
    [("A", "spade"), ("S", "heart"), ("D", "h.35"), ("F", "h.65"), ("G", "v.35"), ("H", "v.65"), ("J", "aNE"),
     ("K", "aNW"), ("L", "LB"), (":", "BR"), ("RETURN", None)],
    [("Z", "diam"), ("X", "club"), ("C", "h.5"), ("V", "x"), ("B", "v.5"), ("N", "up"), ("M", "dn"),
     (",", "qLR"), (";", "qLL"), ("?", "qD"), None],
    [("SHIFT", None), ("OFF\nRVS", None), ("@", "h.5"), ("[", "v.5h.5"), ("]", "v.5"), ("SPACE", None), None,
     ("<", "qUR"), (">", "qUL"), ("RUN\nSTOP", None), ("SHIFT", None)],
]  # fmt: skip
PAD = [
    [("CLR\nHOME", None), ("CRSRv", None), ("CRSRh", None), ("INST\nDEL", None)],
    [("7", "top2"), ("8", "top3"), ("9", "low3"), ("/", "low2")],
    [("4", "lef2"), ("5", "lef3"), ("6", "rig3"), ("*", "rig2")],
    [("1", "tU"), ("2", "tD"), ("3", "tL"), ("+", "tR")],
    [("0", "cSE"), (".", "cSW"), ("-", "cNE"), ("=", "cNW")],
]


def graphic(d, x, y, s, n, lw):
    """One graphics character of the PET set, s high."""

    def P(a, b):
        return (x + a * s, y + b * s)

    def r(a, b, c, e):
        d.rectangle((*P(a, b), *P(c, e)), fill=INK)

    fill = {"left4": (0, 0, .5, 1), "low4": (0, .5, 1, 1), "top1": (0, 0, 1, .14), "bot1": (0, .86, 1, 1),
            "lef1": (0, 0, .14, 1), "rig1": (.86, 0, 1, 1), "top2": (0, 0, 1, .25), "top3": (0, 0, 1, .38),
            "low3": (0, .62, 1, 1), "low2": (0, .78, 1, 1), "lef2": (0, 0, .25, 1), "lef3": (0, 0, .38, 1),
            "rig3": (.62, 0, 1, 1), "rig2": (.78, 0, 1, 1), "qLR": (.5, .5, 1, 1), "qLL": (0, .5, .5, 1),
            "qUR": (.5, 0, 1, .5), "qUL": (0, 0, .5, .5)}  # fmt: skip
    if n in ("spade", "heart", "diam", "club"):
        el, po = [], []
        if n == "heart":
            el, po = [(.28, .3, .24), (.72, .3, .24)], [[(.06, .4), (.94, .4), (.5, .98)]]
        if n == "spade":
            el, po = [(.27, .58, .23), (.73, .58, .23)], [[(.05, .5), (.95, .5), (.5, 0)], [(.5, .5), (.68, 1), (.32, 1)]]
        if n == "club":
            el, po = [(.5, .24, .22), (.24, .58, .22), (.76, .58, .22)], [[(.5, .4), (.68, 1), (.32, 1)]]
        if n == "diam":
            po = [[(.5, 0), (.92, .5), (.5, 1), (.08, .5)]]
        for a, b, q in el:
            d.ellipse((*P(a - q, b - q), *P(a + q, b + q)), fill=INK)
        for p in po:
            d.polygon([P(*q) for q in p], fill=INK)
        return
    if n == "pi":
        w = round(s * 0.15)
        d.line([P(0, .16), P(1, .16)], fill=INK, width=w)
        d.line([P(.32, .16), P(.24, .95)], fill=INK, width=w)
        d.line([P(.68, .16), P(.72, .95)], fill=INK, width=w)
        return
    if n in fill:
        r(*fill[n])
    if n == "qD":
        r(0, 0, .5, .5)
        r(.5, .5, 1, 1)
    if n[:3] == "chk":
        for i in range(8):
            for j in range(8):
                if (i + j) % 2 and not (n == "chkL" and i > 3) and not (n == "chkD" and j < 4):
                    r(i / 8, j / 8, (i + 1) / 8, (j + 1) / 8)
    if n[:3] == "tri":
        d.polygon([P(0, 0), P(1, 0), P(0, 1) if n == "triUL" else P(1, 1)], fill=INK)
    if n == "disc":
        d.ellipse((*P(0, 0), *P(1, 1)), fill=INK)
    if n == "ring":
        d.ellipse((*P(.1, .1), *P(.9, .9)), outline=INK, width=round(lw * 1.6))
    w = round(lw * 1.5)
    if n[0] in "hv" and n[1] == ".":
        for q in (n[:3], n[3:]) if n == "v.5h.5" else (n,):
            f = float(q[1:])
            d.line([P(0, f), P(1, f)] if q[0] == "h" else [P(f, 0), P(f, 1)], fill=INK, width=w)
    half = {"tU": "lru", "tD": "lrd", "tL": "udl", "tR": "udr", "cSE": "dr", "cSW": "dl", "cNE": "ur", "cNW": "ul"}
    for c in half.get(n, ""):
        d.line([P(.5, .5), P(*{"l": (0, .5), "r": (1, .5), "u": (.5, 0), "d": (.5, 1)}[c])], fill=INK, width=w)
    if n in ("x", "up"):
        d.line([P(0, 1), P(1, 0)], fill=INK, width=w)
    if n in ("x", "dn"):
        d.line([P(0, 0), P(1, 1)], fill=INK, width=w)
    corner = {"LT": "lt", "TR": "tr", "LB": "lb", "BR": "br"}.get(n, "")
    for c in corner:
        r(*{"l": (0, 0, .13, 1), "t": (0, 0, 1, .13), "r": (.87, 0, 1, 1), "b": (0, .87, 1, 1)}[c])
    if n[0] == "a":
        a, b = {"aSE": (1, 1), "aSW": (0, 1), "aNE": (1, 0), "aNW": (0, 0)}[n]
        q, st = .55, {"aSE": 180, "aSW": 270, "aNE": 90, "aNW": 0}[n]
        d.arc((*P(a - q, b - q), *P(a + q, b + q)), st, st + 90, INK, w)
    d.rectangle((*P(0, 0), *P(1, 1)), outline=INK, width=lw)


def glyph(d, cx, cy, t, h, ink, fat=0.09, wmax=None):
    """Text in the wide gothic of the machine, cap height h, centred."""
    f = face("Michroma.ttf", h * 1.38)
    st = max(1, round(h * fat))
    x0, _, x1, _ = f.getbbox(t, stroke_width=st)
    cap = f.getbbox("H")
    im = art.Image.new("L", (x1 - x0 + 4, round(h * 2.4)), 0)
    art.ImageDraw.Draw(im).text((2 - x0, h * 0.6 - cap[1]), t, font=f, fill=255, stroke_width=st, stroke_fill=255)
    if wmax and im.width > wmax:
        im = im.resize((round(wmax), im.height), art.Image.LANCZOS)
    d._image.paste(ink, (round(cx - im.width / 2), round(cy - h * 1.1)), im)


def key_art(t, g, w, h, colour, k=22):
    im, d, k = plate(w, h, colour, k)
    cx = w * k / 2
    if g is None:
        light = (232, 226, 226)
        if t == "RETURN":
            for i, c in enumerate(t):
                glyph(d, cx, (h / 2 + (i - 2.5) * 2.75) * k, c, 1.75 * k, light, 0.05)
        elif t[:4] == "CRSR":
            glyph(d, cx, h * k / 2, "CRSR", 1.75 * k, light, 0.04, 7.9 * k)
            for s in (-1, 1):
                y, a, b = h * k / 2 + s * 2.75 * k, 1.5 * k, 0.8 * k
                lw = round(0.24 * k)
                if t[-1] == "v":
                    d.line([(cx - a, y - s * b * 0.3), (cx, y + s * b * 0.9), (cx + a, y - s * b * 0.3)], fill=light, width=lw)
                    for q in (-1, 1):
                        d.line([(cx + q * a * .4, y - s * b * 0.9), (cx + q * a * .4, y + s * b * .2)], fill=light, width=lw)
                else:
                    d.line([(cx + s * a * .4, y - b), (cx + s * a * 1.4, y), (cx + s * a * .4, y + b)], fill=light, width=lw)
                    for q in (-1, 1):
                        d.line([(cx - s * a * 1.2, y + q * b * .42), (cx + s * a * .9, y + q * b * .42)], fill=light, width=lw)
        else:
            rows = t.split("\n")
            for i, s in enumerate(rows):
                size = 2.0 if t != "SPACE" else 2.1
                glyph(d, cx, (h / 2 + (i - (len(rows) - 1) / 2) * 3.7) * k, s, size * k, light, 0.03,
                      (7.7 if t != "SPACE" else 13.5) * k)  # fmt: skip
        return done(im)
    graphic(d, cx - 1.45 * k, 0.85 * k, 2.9 * k, g, max(1, round(0.17 * k)))
    y = 6.35 * k
    if t == "<-":
        d.line([(cx - 1.5 * k, y), (cx + 1.7 * k, y)], fill=INK, width=round(0.42 * k))
        d.polygon([(cx - 1.9 * k, y), (cx - .5 * k, y - .85 * k), (cx - .5 * k, y + .85 * k)], fill=INK)
    elif t == "^":
        d.line([(cx, y - 1.0 * k), (cx, y + 1.6 * k)], fill=INK, width=round(0.42 * k))
        d.polygon([(cx, y - 1.7 * k), (cx - .85 * k, y - .3 * k), (cx + .85 * k, y - .3 * k)], fill=INK)
    elif t == "0":
        glyph(d, cx, y, "0", 2.5 * k, INK, 0.07, 2.9 * k)
        d.line([(cx - 1.5 * k, y + 1.6 * k), (cx + 1.5 * k, y - 1.6 * k)], fill=INK, width=round(0.38 * k))
    elif t == '"':
        for s in (-1, 1):
            d.line([(cx + (s * .55 + .2) * k, y - 1.3 * k), (cx + (s * .55 - .2) * k, y + 1.0 * k)], fill=INK, width=round(0.55 * k))
    elif t == "'":
        d.line([(cx + .25 * k, y - 1.3 * k), (cx - .2 * k, y + .3 * k)], fill=INK, width=round(0.6 * k))
    elif t == "!":
        d.line([(cx + .35 * k, y - 1.4 * k), (cx - .05 * k, y + .45 * k)], fill=INK, width=round(0.6 * k))
        d.ellipse((cx - .6 * k, y + .75 * k, cx + .1 * k, y + 1.4 * k), fill=INK)
    elif t == "*":
        for a in (0, 60, 120):
            u, v = 1.35 * k * math.cos(math.radians(a)), 1.35 * k * math.sin(math.radians(a))
            d.line([(cx - u, y - v), (cx + u, y + v)], fill=INK, width=round(0.55 * k))
    elif t in "+-=":
        for q in {"=": (-.5, .5)}.get(t, (0,)):
            d.line([(cx - 1.4 * k, y + q * k), (cx + 1.4 * k, y + q * k)], fill=INK, width=round(0.62 * k))
        if t == "+":
            d.line([(cx, y - 1.4 * k), (cx, y + 1.4 * k)], fill=INK, width=round(0.62 * k))
    elif t == ".":
        d.rectangle((cx - .5 * k, y + .2 * k, cx + .5 * k, y + 1.2 * k), fill=INK)
    else:
        glyph(d, cx, y, t, 2.5 * k, INK, {"S": 0.045, "$": 0.03, "@": 0.03, "&": 0.03}.get(t, 0.075 if t in "25689G" else 0.1), 5.7 * k)
    return done(im)


def tone(t, g, pad):
    if g is None:
        return TEAL if t in ("OFF\nRVS", "RUN\nSTOP", "CRSRv", "CRSRh") else RED
    if pad:
        return SAND if t in "0123456789." else BLUE
    return GREY if t.isalpha() or t == ":" else BLUE


def keys():
    """(col, row, width, height, name) of every key: main block x 0-10, keypad x 20-23."""
    for x0, rows in ((0, MAIN), (20, PAD)):
        for j, row in enumerate(rows):
            for i, ent in enumerate(row):
                if ent:
                    w, h = (2, 1) if ent[0] == "SPACE" else (1, 2) if ent[0] == "RETURN" else (1, 1)
                    yield x0 + i, j, w, h, ent


def badge():
    """The black strip as its bounding box; the kit cuts the trapezoid. y runs down, 47 mm."""
    im, d, k = plate(376, 47, (13, 13, 15), 7)

    def put(x0, x1, v, t, h, fat):  # x from the middle, v up from the lower edge of the strip
        word(d, (188 + x0) * k, (47 - v) * k, (x1 - x0) * k, t, SILVER, h * k, fat)

    chicken(d, (188 - 168.3) * k, (47 - 29.6) * k, 13.8 * k, SILVER)
    put(-149.3, -73.3, 22.4, "commodore", 10.6, 0.035)
    # PET: heavy square letters, traced as fractions of 57.3 x 15 mm from the badge photo; r rounds the right side of the P
    x, y, s = (188 - 13.7) * k, 11.4 * k, 57.3 / 794 * k
    for x0, y0, x1, y1, r in ((0, 0, 254, 156, 44), (0, 0, 61, 208, 4), (275, 0, 336, 208, 4), (275, 0, 504, 50, 4), (275, 84, 494, 124, 4),
                              (275, 164, 504, 208, 4), (537, 0, 794, 52, 4), (632, 0, 694, 208, 4)):  # fmt: skip
        d.rounded_rectangle((x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s), radius=r * s, fill=SILVER)
    d.rectangle((x, y, x + 61 * s, y + 60 * s), fill=SILVER)
    d.rounded_rectangle((x + 61 * s, y + 52 * s, x + 194 * s, y + 106 * s), radius=18 * s, fill=(13, 13, 15))
    d.rectangle((x + 61 * s, y + 52 * s, x + 90 * s, y + 106 * s), fill=(13, 13, 15))
    word(d, x + 813 * s, y - 5 * s, 66 * s, "TM", SILVER, 29 * s, 0.03)
    put(-12, 42.4, 13.8, "2001 Series", 6.6, 0.035)
    put(100, 153, 30.0, "personal", 8.4, 0.035)
    put(100.4, 162.4, 20.4, "computer", 8.4, 0.035)
    return done(im)


def text(d, k, x, y, s, size, t, ink=INK, anchor="ls", font="BarlowSemi-Medium.ttf", fat=0.0):
    f = face(font, size * k)
    st = round(fat * size * k)
    d.text((x * k, y * k), t, font=f, fill=ink, anchor=anchor, stroke_width=st, stroke_fill=ink)


def rating():
    im, d, k = plate(51, 32, (226, 224, 226), 18)
    chicken(d, 4.0 * k, 2.2 * k, 3.6 * k, (44, 42, 50))
    word(d, 10.2 * k, 4.0 * k, 36.5 * k, "commodore", (44, 42, 50), 4.9 * k, 0.03)
    ink = (44, 42, 50)
    for y in (6.7, 13.2, 19.7, 26.0):
        d.line([(0, y * k), (51 * k, y * k)], fill=ink, width=round(0.2 * k))
    d.line([(24.4 * k, 13.2 * k), (24.4 * k, 19.7 * k)], fill=ink, width=round(0.2 * k))
    text(d, k, 4, 11.6, 0, 4.6, "PET  2001\u2013 8 C", ink, fat=.02)
    text(d, k, 4, 18.0, 0, 3.75, "Voltage 220V", ink, fat=.02)
    text(d, k, 26.4, 18.0, 0, 3.75, "Current  0.6 A", ink, fat=.02)
    text(d, k, 4, 24.4, 0, 4.0, "Serial No.", ink, fat=.02)
    text(d, k, 4, 30.2, 0, 3.4, "Made in USA", ink, fat=.02)
    return done(im)


def notice(w, h, rows, bg, size, first):
    im, d, k = plate(w, h, bg, 18)
    ink = (44, 42, 50)
    d.rounded_rectangle((2.6 * k, 2.4 * k, (w - 2.6) * k, (h - 2.4) * k), radius=3.4 * k, outline=ink, width=round(0.3 * k))
    for i, t in enumerate(rows):
        text(d, k, w / 2, first + i * size * 1.27, 0, size, t, ink, "ms", fat=.012)
    return done(im)


def lid():
    """Cassette lid, 117 x 72: silver frame, window outline and the three marks."""
    im, d, k = plate(117, 72, (15, 15, 16), 9)
    d.rounded_rectangle((1.2 * k, 2.6 * k, 115.8 * k, 68.8 * k), radius=3 * k, outline=SILVER, width=round(0.75 * k))
    d.rounded_rectangle((19.2 * k, 13.4 * k, 97.8 * k, 51 * k), radius=3.4 * k, outline=SILVER, width=round(0.75 * k))
    g = (62, 62, 64)
    d.rounded_rectangle((19 * k, 54 * k, 45.6 * k, 57.4 * k), radius=1.6 * k, outline=g, width=round(0.3 * k))
    d.line([(69 * k, 56 * k), (62 * k, 57.4 * k), (47.5 * k, 57.4 * k), (46.6 * k, 55.7 * k), (47.5 * k, 54 * k), (60 * k, 54 * k), (69 * k, 55.6 * k)], fill=g, width=round(0.3 * k))  # fmt: skip
    d.rounded_rectangle((70.4 * k, 54 * k, 97.4 * k, 57.4 * k), radius=1.0 * k, outline=g, width=round(0.3 * k))
    return done(im)


def controls():
    """The aluminium strip of the cassette unit, 120 x 15.4."""
    im, d, k = plate(120, 15.4, (200, 199, 197), 15)
    ink, o = (38, 38, 42), 60.6

    def t(x, y, s):
        text(d, k, x + o, y, 0, 3.5, s, ink, "ls", fat=.012)

    def tri(x, y, s, way):
        p = {1: [(0, -s), (0, s), (1.9 * s, 0)], -1: [(1.9 * s, -s), (1.9 * s, s), (0, 0)], 0: [(0, s), (2 * s, s), (s, -s)]}[way]
        d.polygon([((x + o + a) * k, (y + b) * k) for a, b in p], fill=ink)

    t(-48.8, 8.9, "REC")
    tri(-34.2, 7.7, 1.15, -1)
    tri(-31.8, 7.7, 1.15, -1)
    t(-29.0, 8.9, "REW")
    t(-16.4, 8.9, "F.FWD")
    tri(-6.8, 7.7, 1.15, 1)
    tri(-4.4, 7.7, 1.15, 1)
    t(4.6, 8.9, "PLAY")
    tri(13.0, 7.7, 1.15, 1)
    d.rectangle(((24 + o) * k, 4.4 * k, (25.7 + o) * k, 6.1 * k), fill=ink)
    t(26.4, 6.4, "STOP")
    tri(24, 9.2, 0.95, 0)
    t(26.4, 10.3, "EJECT")
    d.rounded_rectangle(((43.2 + o) * k, 2.7 * k, (53.4 + o) * k, 12.0 * k), radius=1.8 * k, outline=ink, width=round(0.35 * k))
    chicken(d, (44.9 + o) * k, 4.2 * k, 6.2 * k, ink)
    return done(im)


def fuse():
    """Front of the fuse cap, 14.5 mm: FUSE twice round the rim, two arrows."""
    im, d, k = plate(14.5, 14.5, (25, 25, 27), 26)
    c, white = 7.25 * k, (214, 214, 206)
    f = face("Barlow-Medium.ttf", 2.7 * k)
    for base in (212, 32):
        for i, ch in enumerate("FUSE"):
            a = base + i * 27
            g = art.Image.new("L", (round(3 * k), round(3 * k)), 0)
            art.ImageDraw.Draw(g).text((1.5 * k, 1.5 * k), ch, font=f, fill=255, anchor="mm")
            g = g.rotate(-(a + 90), art.Image.BICUBIC)
            x, y = c + 4.9 * k * math.cos(math.radians(a)), c + 4.9 * k * math.sin(math.radians(a))
            im.paste(white, (round(x - 1.5 * k), round(y - 1.5 * k)), g)
        a0 = base - 50
        d.arc((c - 4.9 * k, c - 4.9 * k, c + 4.9 * k, c + 4.9 * k), a0 - 18, a0 + 18, white, round(0.3 * k))
        a = math.radians(a0 - 18)
        x, y = c + 4.9 * k * math.cos(a), c + 4.9 * k * math.sin(a)
        tx, ty = math.sin(a), -math.cos(a)
        d.polygon([(x + tx * 1.5 * k, y + ty * 1.5 * k), (x + ty * .7 * k, y - tx * .7 * k), (x - ty * .7 * k, y + tx * .7 * k)], fill=white)
    d.ellipse((c - .9 * k, c - .9 * k, c + .9 * k, c + .9 * k), fill=(10, 10, 11))
    return done(im)


def perforated(w, h, k=9):
    """Punched vent field of the bottom sheet."""
    im, d, k = plate(w, h, (30, 30, 34), k)
    for j in range(int(h / 2.7)):
        for i in range(int(w / 3.1)):
            x, y = 1.6 + 3.1 * i + (1.55 if j % 2 else 0), 1.6 + 2.7 * j
            if x < w - .8:
                d.ellipse(((x - .78) * k, (y - .78) * k, (x + .78) * k, (y + .78) * k), fill=(4, 4, 4))
    return done(im)


def artwork(a):
    out = {}
    at = art.Atlas(2700, 2048, (18, 18, 20, 255), pad=6)

    def put(n, pic):
        out[n] = (at.add(pic), pic.width / pic.height)

    put("badge", badge())
    put("lid", lid())
    put("rating", rating())
    put("fusewarn", notice(56.5, 25, ["WARNING", "For continued protection", "against fire, replace only with", "same type and ratings of fuse."], (226, 224, 226), 3.5, 7.4))  # fmt: skip
    put("hv", notice(56, 24, ["WARNING", "HIGH VOLTAGE INSIDE. DO", "NOT OPEN CABINET. REFER", "TO QUALIFIED PERSONNEL"], (204, 203, 208), 3.4, 7.2))  # fmt: skip
    put("controls", controls())
    put("fuse", fuse())
    put("perf1", perforated(50, 53, 6))
    put("perf2", perforated(50, 200, 4).rotate(90, expand=True))
    sw = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (16, 16), c))
        sw[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["swatch"] = sw
    at.im.convert("RGB").save(f"{a}/pet_print.png")
    ka = art.Atlas(2048, 2048, (*GREY, 255), pad=4)
    white = ka.add(art.Image.new("RGBA", (16, 16), SWATCH["cream"]))
    out["cream"] = ((white[0] + white[2]) / 2, (white[1] + white[3]) / 2)
    out["keys"] = [
        (x, y, w, h, ka.add(key_art(t, g, 9.1 + (w - 1) * 13.9, 9.1 + (h - 1) * 13.9, tone(t, g, x > 15))))
        for x, y, w, h, (t, g) in keys()
    ]
    ka.im.convert("RGB").save(f"{a}/pet_keys.png")
    return out
