"""Printed matter of the CBM 8032: badge strip, labels, key legends (Pillow only). Everything is drawn; wording and
positions are read from the photos in sources.md. The 8050 drive shares the atlas (cbm8050_art.pictures)."""

import math

import art
from machines.c64.art import _arc, done, face, plate

SILVER, INK, PAPER = (226, 227, 226), (40, 39, 46), (221, 219, 222)
KEY, LEGEND = (31, 32, 36), (226, 226, 224)
SWATCH = {"void": "#050505", "dark": "#17171a", "gold": "#94835c", "pcb": "#56605a", "ivory": "#d9d5c4", "white": "#d8d6d0",
          "led": "#3a8f80", "power": "#76564a", "inner": "#6d6a66", "alu": "#8f8d90", "blade": "#5c5a5e", "edge": "#8a8470", "teal": "#1c8f7c", "hood": "#8e8d86", "beige": "#a9a390", "lead": "#85837a", "foot": "#76726c"}  # fmt: skip


def text(d, k, x, y, size, t, ink=INK, anchor="ls", font="BarlowSemi-Medium.ttf", fat=0.0):
    st = round(fat * size * k)
    d.text((x * k, y * k), t, font=face(font, size * k), fill=ink, anchor=anchor, stroke_width=st, stroke_fill=ink)


def emblem(d, x, y, s, ink):
    """The C= emblem in an s-high box; the two halves of its flag stand a sixth of the flag's height apart."""
    r = s / 2
    cx, cy = x + r, y + r
    pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in _arc(78, 282)]
    pts += [(cx + 0.52 * r * math.cos(a), cy + 0.52 * r * math.sin(a)) for a in reversed(_arc(66, 294))]
    d.polygon(pts, fill=ink)
    for f in (-1, 1):
        d.polygon([(cx + a * r, cy + f * b * r) for a, b in ((0.30, 0.078), (0.30, 0.46), (1.18, 0.46), (0.82, 0.078))], fill=ink)


def word(d, x, y, w, s, ink, h, bold=0.03, gap=0.0, thin=0.012):
    """Word mark in Michroma, squeezed to exactly w wide; y = middle. Like the real lettering its uprights are heavier than its
    bars: `bold` widens the strokes sideways only, so that e, s and 5 stay open; `thin` is an outline all round (all of h)."""
    q = 6
    f = face("Michroma.ttf", h * q)
    st, wide_ = round(h * q * thin), round(h * q * bold)
    y0, y1 = f.getbbox(s, stroke_width=st)[1::2]
    im = art.Image.new("L", (round(h * q * 1.8 * len(s)), y1 - y0), 0)
    e, at = art.ImageDraw.Draw(im), st
    for c in s:
        box = f.getbbox(c, stroke_width=st)
        if c == " ":
            at += h * q * 0.62
            continue
        for i in range(0, wide_ + 1, 2):
            e.text((at - box[0] + i, -y0), c, font=f, fill=255, stroke_width=st, stroke_fill=255)
        at += box[2] - box[0] + wide_ + h * q * (0.055 + gap)
    im = im.crop(im.getbbox())
    im = im.resize((round(w), round(im.height / q)), art.Image.LANCZOS)
    d._image.paste(ink, (round(x), round(y - im.height / 2)), im)


def mark(d, x, y, w, h, ink=SILVER):
    """The heavy square "CBM", drawn: x, y its top left corner, w x h over all."""
    k, q = h / 100.0, w / 438.0  # units: 100 high, 438 wide; upright strokes are the heavier ones
    bg = d._image.getpixel((round(x), max(0, round(y - 0.1 * h))))

    def P(a, b):
        return (x + a * q, y + b * k)

    def box(a, b, c, e, rad=0, fill=ink):
        d.rounded_rectangle((*P(a, b), *P(c, e)), radius=rad * k, fill=fill)

    # C: a squarish ring, open to the right between two short lips
    box(0, 0, 120, 100, 34)
    box(33, 21, 88, 79, 13, bg)
    d.rectangle((*P(70, 37), *P(121, 63)), fill=bg)
    # B: straight stem, two bowls, the lower a little wider
    b = 134
    box(b + 40, 0, b + 126, 58, 22)
    box(b + 40, 44, b + 130, 100, 25)
    box(b, 0, b + 70, 100)
    box(b + 33, 19, b + 92, 40, 7, bg)
    box(b + 33, 59, b + 96, 81, 8, bg)
    # M: full posts and a V that reaches the foot
    b = 278
    d.polygon([P(b + a, c) for a, c in ((0, 0), (52, 0), (80, 58), (108, 0), (160, 0), (160, 100), (123, 100), (123, 32),
                                        (93, 100), (67, 100), (37, 32), (37, 100), (0, 100))], fill=ink)  # fmt: skip


def badge():
    """Strip 374 x 32.6; the kit cuts the corners. x from the middle, v up from the lower edge."""
    im, d, k = plate(374, 32.6, (23, 24, 29), 7)

    def at(x, v):
        return (187 + x) * k, (32.6 - v) * k

    emblem(d, *at(-177.2, 26.2), 14.2 * k, SILVER)
    x, y = at(-157.2, 19.0)
    word(d, x, y, 89.0 * k, "commodore", SILVER, 9.6 * k, 0.09, -0.035)
    mark(d, *at(-8.6, 29.6), 57.4 * k, 13.2 * k)
    x, y = at(-8.7, 8.9)
    word(d, x, y, 59.6 * k, "Model 8032", SILVER, 6.4 * k, 0.05)
    x, y = at(108.4, 17.4)
    word(d, x, y, 68.6 * k, "computer", SILVER, 9.4 * k, 0.06)
    x, y = at(50.4, 26.8)
    text(d, k, x / k, y / k, 4.0, "TM", SILVER, "ls")
    return done(im)


def rating(w, h, model, volts, amps, hz="60 Hz"):
    """Silver type plate with its dark border; the serial number is left blank."""
    im, d, k = plate(w, h, (62, 62, 68), 18)
    x0, y0, x1, y1 = 1.5, 1.5, w - 1.5, h - 1.5
    d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=2.0 * k, fill=PAPER)
    u = (y1 - y0) / 42.0
    y = [y0 + u * q for q in (9.0, 14.0, 22.8, 31.0, 38.6 if h < 40 else 39.0)]
    y = [y0 + (y1 - y0) * f for f in (0.215, 0.33, 0.505, 0.67, 0.835)]
    for q in y:
        d.line([(x0 * k, q * k), (x1 * k, q * k)], fill=INK, width=round(0.3 * k))
    c = x0 + (x1 - x0) * 0.825
    d.line([(c * k, y[0] * k), (c * k, y[2] * k)], fill=INK, width=round(0.3 * k))
    s, big = (w - 3) / 63.0, h > 40
    emblem(d, (x0 + 7.4 * s) * k, (y0 + 1.5 * u) * k, 6.4 * u * k, INK)
    word(d, (x0 + 16.4 * s) * k, (y0 + 4.8 * u) * k, 39.6 * s * k, "commodore", INK, 5.6 * u * k, *((0.09, 0.0) if h > 40 else (0.14, 0.1)))
    f = "Barlow-Medium.ttf"
    m = (x0 + c) / 2
    text(d, k, m, y[1] - 1.0 * u, 4.2 * u, "MODEL NO.", INK, "ms", f)
    text(d, k, (c + x1) / 2, y[1] - 1.0 * u, 4.2 * u, "REV." if big else "REV", INK, "ms", f)
    if big:
        text(d, k, m, y[2] - 1.7 * u, 6.0 * u, model, INK, "ms", f)
    else:
        word(d, (m - 21.5 * s) * k, (y[1] + y[2]) / 2 * k, 43 * s * k, model, INK, 4.3 * u * k, 0.17, 0.03)
    v = y[3] - 1.7 * u
    text(d, k, x0 + 6.4 * s if big else x0 + 1.6, v, 5.7 * u, volts, INK, "ls", f)
    text(d, k, x0 + (33.6 if big else 29) * s, v, 5.7 * u, amps, INK, "ms", f)
    text(d, k, x0 + 57.4 * s if big else x1 - 1.6, v, 5.7 * u, hz, INK, "rs", f)
    text(d, k, x0 + 1.6 * s if big else x0 + 6, y[4] - 1.6 * u, 5.0 * u, "SERIAL NO.", INK, "ls", f)
    if big:
        text(d, k, w / 2, y1 - 1.6 * u, 5.8 * u, "MADE  IN  U.S.A.", INK, "ms", f)
    else:
        word(d, (w / 2 - 20 * s) * k, (y[4] + y1) / 2 * k, 40 * s * k, "MADE IN U.S.A.", INK, 4.8 * u * k, 0.13, 0.03)
    return done(im)


def ul():
    im, d, k = plate(53.5, 34, PAPER, 16)
    f, g = "Barlow-Medium.ttf", (110, 106, 116)
    text(d, k, 17.0, 4.7, 3.2, "LISTED", g, "ms", f)
    text(d, k, 13.4, 32.7, 3.1, "800J", g, "ms", f)
    d.ellipse((5.9 * k, 5.9 * k, 28.1 * k, 28.1 * k), outline=g, width=round(0.4 * k))
    w = round(1.0 * k)
    d.line([(12.0 * k, 10.0 * k), (12.0 * k, 16.8 * k)], fill=g, width=w)
    d.line([(16.4 * k, 10.0 * k), (16.4 * k, 16.8 * k)], fill=g, width=w)
    d.arc((11.5 * k, 14.4 * k, 16.9 * k, 19.4 * k), 0, 180, g, w)
    d.line([(18.8 * k, 14.4 * k), (18.8 * k, 23.2 * k), (22.8 * k, 23.2 * k)], fill=g, width=w)
    d.ellipse((13.2 * k, 21.8 * k, 16.2 * k, 24.8 * k), outline=g, width=round(0.25 * k))
    text(d, k, 14.7, 24.1, 2.2, "R", g, "ms", f)
    text(d, k, 41.6, 16.6, 3.2, "BUSINESS", g, "ms", f)
    text(d, k, 41.6, 19.8, 3.2, "EQUIPMENT", g, "ms", f)
    return done(im)


def fuse_label(w, h, amps, volts):
    im, d, k = plate(w, h, PAPER, 16)
    rows = ["REPLACE ONLY WITH SAME", f"TYPE {amps}, {volts} SLO-BLO FUSE", None, "REMPLACER UNIQUEMENT PAR", "UN FUSIBLE A FUSION RETARDEE", f"DE {amps}, {volts}"]  # fmt: skip
    y = h * 0.225
    for t in rows:
        if t:
            text(d, k, w / 2 - 0.4, y, h * 0.122, t, INK, "ms", fat=0.012)
        y += h * (0.142 if t else 0.07)
    text(d, k, w - 4.6, h - 2.6, h * 0.075, "B1", INK, "ms")
    return done(im)


def csa(w, h, tag=(0.46, 0.93)):
    """CSA mark: a C round the S and the A, both cut from one disc; beside it the file number. `tag` = place of the small B1."""
    im, d, k = plate(w, h, PAPER, 14)
    big = art.Image.new("L", (820, 820), 0)
    e = art.ImageDraw.Draw(big)

    def disc(r, c):
        e.ellipse((410 - r, 410 - r, 410 + r, 410 + r), fill=c)

    disc(268, 255)
    e.rectangle((0, 0, 438, 820), fill=0)  # the A: right part of the disc less its two openings
    for p in ([(508, 232), (560, 268), (618, 372), (508, 372)], [(508, 436), (622, 436), (574, 532), (640, 574), (720, 640), (720, 720), (508, 720)]):
        e.polygon(p, fill=0)
    left = art.Image.new("L", big.size, 0)
    art.ImageDraw.Draw(left).polygon([(388, 100), (388, 302), (318, 302), (318, 230), (242, 290), (388, 430), (388, 700), (300, 700), (60, 484),
                                      (214, 478), (250, 545), (322, 598), (322, 474), (155, 322), (60, 250), (250, 100)], fill=255)  # fmt: skip
    full = art.Image.new("L", big.size, 0)
    art.ImageDraw.Draw(full).ellipse((142, 142, 678, 678), fill=255)
    none = art.Image.new("L", big.size, 0)
    big.paste(255, (0, 0), art.Image.composite(left, none, full))  # the S, cut by the same disc
    art.ImageDraw.Draw(big).arc((48, 48, 772, 772), 40, 320, 255, 72)
    u = h / 33.0
    n = round(22.6 * u * k * 820 / 724)
    big = big.resize((n, n), art.Image.LANCZOS)
    im.paste(INK, (round(w * 0.286 * k - n / 2), round(h * 0.51 * k - n / 2)), big)
    f = face("Barlow-Medium.ttf", 100)
    a, b, c, g = f.getbbox("LR41532")
    t = art.Image.new("L", (c - a, g - b), 0)
    art.ImageDraw.Draw(t).text((-a, -b), "LR41532", font=f, fill=255)
    t = t.resize((round(w * 0.44 * k), round(4.7 * u * k)), art.Image.LANCZOS)
    im.paste(INK, (round(w * 0.507 * k), round(h * 0.505 * k - t.height / 2)), t)
    text(d, k, w * tag[0], h * tag[1], h * 0.075, "B1", INK, "ms")
    return done(im)


def boxed(w, h, rows, border=1.6):
    """Notice with a thin frame: rows of (size, baseline, text, fatness)."""
    im, d, k = plate(w, h, PAPER, 14)
    d.rectangle((border * k, border * k, (w - border) * k, (h - border) * k), outline=INK, width=round(0.35 * k))
    for size, y, t, fat in rows:
        text(d, k, w / 2, y, size, t, INK, "ms", "Barlow-Medium.ttf", fat)
    return done(im)


FCC = ["\u201cThis equipment complies with the requirements in", "Part 15 of FCC Rules for a Class A computing device.",
       "Operation of this equipment in a residential area may", "cause unacceptable interference to radio and TV recep-",
       "tion requiring the operator to take whatever steps are", "necessary to correct the interference.\u201d"]  # fmt: skip


def perforated(w, h, k=6):
    im, d, k = plate(w, h, (43, 45, 54), k)
    for j in range(int(h / 2.7)):
        for i in range(int(w / 3.1)):
            x, y = 1.6 + 3.1 * i + (1.55 if j % 2 else 0), 1.6 + 2.7 * j
            if x < w - 0.8:
                d.ellipse(((x - 0.85) * k, (y - 0.85) * k, (x + 0.85) * k, (y + 0.85) * k), fill=(4, 4, 4))
    return done(im)


# --- keys ---------------------------------------------------------------------


def wide(d, cx, cy, t, cap, ink=LEGEND, fat=0.03, wmax=None):
    """Extended gothic, `cap` high in pixels, centred on (cx, cy)."""
    f = face("Michroma.ttf", cap * 1.38)
    x0, y0, x1, y1 = f.getbbox("H")
    s = cap * 1.38 * cap / (y1 - y0)
    f = face("Michroma.ttf", s)
    x0, y0, x1, y1 = f.getbbox("H")
    st = max(1, round(cap * fat)) if fat else 0
    a, _, b, _ = f.getbbox(t, stroke_width=st)
    im = art.Image.new("L", (b - a + 4, round(cap * 3)), 0)
    art.ImageDraw.Draw(im).text((2 - a, cap - y0), t, font=f, fill=255, stroke_width=st, stroke_fill=255)
    if wmax and im.width > wmax:
        im = im.resize((round(wmax), im.height), art.Image.LANCZOS)
    d._image.paste(ink, (round(cx - im.width / 2), round(cy - cap * 1.5)), im)


ROWS = [
    ["<-", "!|1", '"|2', "#|3", "$|4", "%|5", "&|6", "'|7", "(|8", ")|9", "|O", "*|:", "=|-", "^", "CRSRh", "RUN\nSTOP"],
    ["TAB", *"QWERTYUIOP", "[", "\\", "CRSRv", "INST\nDEL"],
    ["ESC", "SHIFT\nLOCK", *"ASDFGHJKL", "+|;", "@", "]", "RETURN"],
    ["OFF\nRVS", "SHIFT", *"ZXCVBNM", "<|,", ">|.", "?|/", "SHIFT", "REPEAT", "CLR\nHOME"],
]  # fmt: skip
START, WIDE = (0, 0, -0.25, -0.25), {"TAB": 1.5, "SHIFT": 1.5, "RETURN": 2.0}
PAD = ["789", "456", "123", ["O", "."]]
PADX = 16.69


def layout():
    """(x, row, width) in key units and the legend of each of the 73 keys; the space bar has none."""
    for j, row in enumerate(ROWS):
        x = START[j]
        for t in row:
            w = WIDE.get(t, 1.0)
            yield x, j, w, t
            x += w
    for j, row in enumerate(PAD):
        for i, t in enumerate(row):
            yield PADX + (i if j < 3 else 2 * i), j, 2.0 if (j, i) == (3, 0) else 1.0, "n" + t


def slashed(d, cx, cy, h, k):
    wide(d, cx, cy, "0", h * k, wmax=h * 1.25 * k)
    d.line([(cx - h * 0.62 * k, cy + h * 0.5 * k), (cx + h * 0.62 * k, cy - h * 0.5 * k)], fill=LEGEND, width=round(0.42 * k))


def arrow(d, cx, cy, a, b, way, lw):
    """Hollow cursor arrow: two parallel lines and an open head; a long, b half high."""
    for q in (-1, 1):
        p = [(-a, q * b * 0.42), (a * 0.72, q * b * 0.42)]
        d.line([_turn(cx, cy, *v, way) for v in p], fill=LEGEND, width=lw)
    d.line([_turn(cx, cy, *v, way) for v in ((a * 0.35, -b), (a, 0), (a * 0.35, b))], fill=LEGEND, width=lw)


def _turn(cx, cy, x, y, way):
    return {"r": (cx + x, cy + y), "l": (cx - x, cy + y), "u": (cx + y, cy - x), "d": (cx + y, cy + x)}[way]


def key_art(t, w, h, k=15):
    im, d, k = plate(w, h, KEY, k)
    cx, lw = w * k / 2, round(0.42 * k)
    top = 5.6 * k  # middle of a single letter
    if t[0] == "n":
        t = t[1:]
        slashed(d, cx, 5.6 * k, 3.9, k) if t == "O" else wide(d, cx, (5.6 if t != "." else 5.4) * k, t, 4.2 * k)
    elif t == "<-" or t == "^":
        a, way = 2.6 * k, "l" if t == "<-" else "u"
        y = 5.0 * k
        d.line([_turn(cx, y, -a, 0, way), _turn(cx, y, a * 0.3, 0, way)], fill=LEGEND, width=round(0.5 * k))
        d.polygon([_turn(cx, y, *v, way) for v in ((a * 0.05, -1.15 * k), (a, 0), (a * 0.05, 1.15 * k))], fill=LEGEND)
    elif t[:4] == "CRSR":
        wide(d, cx, 5.3 * k, "CRSR", 2.6 * k, fat=0.015, wmax=(w - 2.0) * k)
        for way, y in ((("l", 1.9), ("r", 8.8)) if t[-1] == "h" else (("u", 1.6), ("d", 9.0))):
            arrow(d, cx, y * k, 2.0 * k if way in "lr" else 1.35 * k, 1.05 * k if way in "lr" else 1.75 * k, way, round(0.36 * k))
    elif "\n" in t or t == "REPEAT":
        rows = t.split("\n")
        for i, s in enumerate(rows):
            wide(d, cx, (3.0 + i * 4.5 if len(rows) > 1 else 5.6) * k, s, 2.9 * k if len(rows) > 1 else 2.6 * k, fat=0.015 if len(rows) > 1 else 0, wmax=(w - 2.0) * k)
    elif "|" in t:
        a, b = t.split("|")
        for s, y in ((a, 2.9), (b, 7.7)):
            if not s:
                continue
            if s == "O":
                slashed(d, cx, 7.0 * k, 3.4, k)
            elif s == '"':
                for q in (-1, 1):
                    d.line([(cx + q * 0.85 * k, (y - 1.6) * k), (cx + q * 0.85 * k, (y + 1.5) * k)], fill=LEGEND, width=lw)
            elif s in "=-":
                for q in ((-0.75, 0.75) if s == "=" else (0,)):
                    d.line([(cx - 1.75 * k, (y + q) * k), (cx + 1.75 * k, (y + q) * k)], fill=LEGEND, width=round(0.48 * k))
            elif s == "'":
                d.line([(cx + 0.4 * k, (y - 1.2) * k), (cx - 0.4 * k, (y + 0.7) * k)], fill=LEGEND, width=lw)
            else:
                wide(d, cx, y * k, s, (3.3 if s.isdigit() else 3.1) * k, wmax=5.2 * k)
    elif t == "\\":
        d.line([(cx - 1.5 * k, 3.4 * k), (cx + 1.5 * k, 7.8 * k)], fill=LEGEND, width=round(0.5 * k))
    elif len(t) > 1:
        f = (w - 2.2) * k if t == "ESC" else {"TAB": 12.4, "SHIFT": 17.4, "RETURN": 20.8}[t] * k
        word(d, cx - f / 2, 5.6 * k, f, t, LEGEND, 4.1 * k, 0.05, 0.05)
    else:
        wide(d, cx, top, t, (4.2 if t.isalpha() else 3.3) * k)
    return done(im)


TOP = (6.2, 5.0)  # how much narrower the top of a cap is than its pitch
U = 19.05


def artwork(a):
    from machines.shared import cbm8050_art

    pics = {
        "badge": badge(), "plate8032": rating(66, 45, "8032", "117V", "1.0A"), "ul": ul(), "fuse": fuse_label(52.5, 31, "1.6A", "125V"),
        "csa": csa(52.5, 33, (0.94, 0.9)), "fcc": boxed(90, 22, [(2.75, 4.9 + i * 2.75, t, 0) for i, t in enumerate(FCC)]),
        "caution": boxed(59, 23, [(6.6, 7.6, "CAUTION", 0.03), (4.7, 12.4, "HIGH VOLTAGE INSIDE", 0.022),
                                  (3.4, 16.0, "Only qualified personnel", 0.022), (3.4, 19.4, "should disassemble", 0.022)]),
        "hv": boxed(56, 25, [(5.8, 7.8, "WARNING", 0.022), (4.1, 12.6, "HIGH VOLTAGE INSIDE. DO", 0.022),
                             (4.1, 17.0, "NOT OPEN CABINET. REFER", 0.022), (4.1, 21.4, "TO QUALIFIED PERSONNEL", 0.022)]),
        "perf1": perforated(45, 121).rotate(90, expand=True), "perf2": perforated(45, 144).rotate(90, expand=True),
        "perf3": perforated(79, 194, 4).rotate(90, expand=True),
        **cbm8050_art.pictures(),
    }  # fmt: skip
    at = art.Atlas(4096, 2600, (18, 18, 20, 255), pad=6)
    out = {}
    for n, p in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(p), p.width / p.height)
    sw = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (16, 16), c))
        sw[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["swatch"] = sw
    at.im.convert("RGB").save(f"{a}/cbm_print.png")
    ka = art.Atlas(2048, 2048, (*KEY, 255), pad=4)
    mid = ka.add(art.Image.new("RGBA", (16, 16), KEY))
    out["blank"] = ((mid[0] + mid[2]) / 2, (mid[1] + mid[3]) / 2)
    out["keys"] = [ka.add(key_art(t, w * U - TOP[0], U - TOP[1])) for x, j, w, t in layout()]
    ka.im.convert("RGB").save(f"{a}/cbm_keys.png")
    return out



