"""Printed matter of the ELEA 9003: the tile fields of the panel and of the desk keyboard with the faces of their buttons, plates, reels,
the panel of the tape unit, plain colours. All drawn here; the 1950s olivetti letters are drawn from their proportions in photographs."""

import math
import os
import random

import art
from art import Image, ImageDraw
from machines.elea9003 import layout as lay

FONTS = os.environ.get("HQ_FONTS", "")
INK = (38, 38, 40)
PPM = 5.6  # pixels a millimetre of the big panel
# colour, roughness, metalness
FLAT = {
    "el_gloss": ("#0b0b0d", 0.13, 0.0), "el_black": ("#131315", 0.42, 0.0), "el_foot": ("#0e0e10", 0.5, 0.0), "el_void": ("#070708", 0.9, 0.0), "el_worn": ("#8f8c86", 0.45, 0.3),
    "el_white": ("#cfcec9", 0.42, 0.0), "el_cap": ("#aaa695", 0.45, 0.0), "el_capw": ("#d8d5ca", 0.42, 0.0), "el_capo": ("#9c8a48", 0.4, 0.0),
    "el_red": ("#760f18", 0.2, 0.0), "el_teal": ("#0c6f50", 0.42, 0.0), "el_teald": ("#085039", 0.5, 0.0), "el_navy": ("#22242e", 0.42, 0.0), "el_cream": ("#b9b6a9", 0.45, 0.0), "el_grey": ("#8d8c85", 0.45, 0.0),
    "el_louvre": ("#80878b", 0.5, 0.0), "el_gold": ("#8a6a42", 0.3, 0.2), "el_brown": ("#5e4226", 0.36, 0.15), "el_browntop": ("#26221f", 0.6, 0.0), "el_paper": ("#e6e0cf", 0.8, 0.0), "el_steel": ("#b5b4b0", 0.28, 1.0), "el_dull": ("#7d7d7b", 0.4, 0.8),
    "el_rubber": ("#161618", 0.7, 0.0), "el_reel": ("#c6c5c0", 0.32, 0.6), "el_tape": ("#3a2a22", 0.4, 0.0), "el_inner": ("#5d625c", 0.6, 0.0), "el_ruler": ("#a9a79f", 0.25, 0.2), "el_seam": ("#3a393a", 0.6, 0.0), "el_rim": ("#4c4a46", 0.4, 0.2),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def letters(s, cap):
    """A font whose capitals are `cap` px high; engraved DIN-like letters, another face for Greek and signs."""
    if all(ord(ch) < 0x100 and ch not in "÷" for ch in s):
        return art.ImageFont.truetype(f"{FONTS}/Barlow-Medium.ttf", round(cap / 0.70))
    return art.font("Arial Unicode MS", cap / 0.72)


def write(d, x, y, s, cap, ink=INK, anchor="mm", space=0.0, weight=0.024):
    """Text with its capitals centred on y. `space` spreads the letters, as the engraving machine did; `weight` times the height of the
    capitals goes on each side of a stroke, which makes it 0.185 of that height as in the photographs."""
    f = letters(s, cap)
    w = weight * cap
    if not space:
        base = y + cap / 2
        d.text((x, base), s, font=f, fill=ink, anchor=anchor[0] + "s", stroke_width=w)
        return
    ws = [f.getlength(ch) + space for ch in s]
    x -= {"m": sum(ws) / 2, "l": 0, "r": sum(ws)}[anchor[0]]
    for ch, a in zip(s, ws, strict=True):
        d.text((x + a / 2, y + cap / 2), ch, font=f, fill=ink, anchor="ms", stroke_width=w)
        x += a


def fit(d, x0, x1, y, s, cap, ink=INK):
    """Text spread so that it reaches from x0 to x1."""
    f = letters(s, cap)
    ws = [f.getlength(ch) for ch in s]
    gap = (x1 - x0 - sum(ws)) / (len(s) - 1)
    x = x0
    for ch, a in zip(s, ws, strict=True):
        d.text((x + a / 2, y + cap / 2), ch, font=f, fill=ink, anchor="ms", stroke_width=0.024 * cap)
        x += a + gap


def mark(d, x, y, k, ink, bg):
    """The word olivetti in the letters of the fifties; (x, y) top left of the ascenders, k px a unit, 1064 x 182 units."""
    def r(a, b, c, e, rad=0, fill=ink):
        d.rounded_rectangle((x + a * k, y + b * k, x + c * k, y + e * k), rad * k, fill=fill)

    def poly(*p):
        d.polygon([(x + a * k, y + b * k) for a, b in p], fill=ink)

    r(0, 50, 120, 182, 34)
    r(44, 84, 76, 148, 12, bg)
    r(180, 0, 228, 182, 3)
    for a in (290, 1016):
        r(a, 0, a + 50, 30, 3)
        r(a, 52, a + 50, 182, 3)
    poly((394, 52), (447, 52), (460, 128), (473, 52), (524, 52), (485, 182), (434, 182))
    r(573, 50, 692, 182, 34)
    r(615, 80, 650, 104, 8, bg)
    r(615, 126, 694, 146, 4, bg)
    r(660, 122, 696, 130, 0, bg)
    for a in (738, 875):
        r(a + 18, 2, a + 68, 182, 6)
        r(a + 24, 150, a + 86, 182, 10)
        r(a, 52, a + 86, 80, 3)


FACES = {  # rim, middle
    "k": ("#aba896", "#96948a"), "d": ("#908b76", "#68665b"), "y": ("#b9b27c", "#a19a62"), "w": ("#e2dfd5", "#dedbd2"), "o": ("#b39e52", "#a18d48"), "g": ("#94937c", "#7f7f6d"),
}  # fmt: skip


def button(d, x, y, q, legend, kind, r=7.2, cap=4.3):
    """The face of a round cap, looked at from the front, as the photographs show it: a paler rim round a flat disc."""
    def disc(rad, c, dx=0.0, dy=0.0):
        d.ellipse((x + (dx - rad) * q, y + (dy - rad) * q, x + (dx + rad) * q, y + (dy + rad) * q), fill=c)

    rim, mid = (rgb(c) for c in FACES[kind])
    disc(r + 0.4, rim)
    disc(r - 1.3, shade(mid, 0.9))
    disc(r - 1.6, mid)
    if legend:
        n = len(legend)
        ink = (40, 39, 36)
        if legend == "⌧":
            a = 2.2 * q
            d.rectangle((x - a, y - a, x + a, y + a), outline=ink, width=round(0.5 * q))
            d.line((x - a, y - a, x + a, y + a), fill=ink, width=round(0.5 * q))
            d.line((x - a, y + a, x + a, y - a), fill=ink, width=round(0.5 * q))
            return
        size = cap * (1 if n < 3 else 0.93 if n == 3 else 0.76)
        write(d, x, y, legend, size * q, ink)
        if legend == "0" and cap > 4.5:  # the underlined nought of the character keys
            d.line((x - 1.8 * q, y + 3.4 * q, x + 1.8 * q, y + 3.4 * q), fill=ink, width=round(0.45 * q))


def tiles(d, q, areas, rnd, gap):
    """Fields of 18 mm tiles: a fine dark joint, a hint of light on the upper edge, no two tiles quite alike."""
    T = lay.T
    for c0, r0, nc, nr, colour in areas:
        for c in range(c0, c0 + nc):
            for r in range(r0, r0 + nr):
                x, y = c * T * q, r * T * q
                k = 1 + rnd.uniform(-0.035, 0.035)
                col = shade(rgb(colour), k)
                d.rectangle((x, y, x + T * q, y + T * q), fill=shade(rgb(colour), gap))
                a = 0.17 * q
                d.rectangle((x + a, y + a, x + T * q - a, y + T * q - a), fill=col)
                d.line((x + a, y + a, x + T * q - a, y + a), fill=shade(col, 1.1), width=max(1, round(0.12 * q)))


CALC = ("0111001110010010", "0011000110101101", "0001100011011011", "0000011111000111")
BAND = ("1100000110011110", "0000011011011101", "0001101100011011", "0110110000001111")


def code_table(d, q, x0, y0):
    """The code table in the lower left field; 16.5 x 8 tiles, black with cream lines."""
    w, h = 16.5 * 18.0, 8 * 18.0
    ink = (196, 186, 150)
    P = lambda a, b: (x0 + a * w * q, y0 + b * h * q)  # noqa: E731
    d.rectangle((*P(0, 0), *P(1, 1)), fill=(12, 12, 12))

    def line(a, b, c, e, t=0.75):
        d.line((*P(a, b), *P(c, e)), fill=ink, width=round(t * q))

    d.rectangle((*P(0.006, 0.012), *P(0.994, 0.988)), outline=ink, width=round(1.1 * q))
    v1, v2 = 0.107, 0.207
    h1, h2 = 0.30, 0.715
    for y in (h1, h2):
        line(0.006, y, 0.994, y, 1.1)
    line(v1, 0.012, v1, 0.988)
    line(v2, 0.012, v2, 0.988, 1.1)
    line(0.155, h1, 0.155, h2, 0.4)
    for a, b, s in ((0.055, 0.11, "Codice"), (0.055, 0.205, "Calcolo"), (0.055, 0.80, "Codice"), (0.055, 0.895, "Banda")):
        write(d, *P(a, b), s, 3.6 * q, ink)
    xs = [0.232 + i * (0.968 - 0.232) / 15 for i in range(16)]
    for names, block, top, pitch in (("abcd", CALC, 0.05, 0.062), ("1234", BAND, 0.768, 0.059)):
        for i, bits in enumerate(block):
            y = top + pitch * i
            write(d, *P(0.182, y), names[i], 3.2 * q, ink)
            for x, s in zip(xs, bits, strict=True):
                write(d, *P(x, y), s, 3.1 * q, ink)
    write(d, *P(0.125, 0.262), "r", 3 * q, ink)
    write(d, *P(0.155, 0.262), "s", 3 * q, ink)
    write(d, *P(0.13, 0.745), "6", 3 * q, ink)
    write(d, *P(0.158, 0.745), "5", 3 * q, ink)
    for i, row in enumerate(lay.SYMBOLS):
        y = 0.355 + 0.103 * i
        for x, s in zip((0.131, 0.181), ("00", "01", "11", "10")[i], strict=True):
            write(d, *P(x, y), s, 3.2 * q, ink)
        for x, s in zip(xs, row, strict=True):
            if s == "⌧":
                cx, cy = P(x, y)
                a = 2.6 * q
                d.rectangle((cx - a, cy - a, cx + a, cy + a), outline=ink, width=round(0.7 * q))
                d.line((cx - a, cy - a, cx + a, cy + a), fill=ink, width=round(0.7 * q))
                d.line((cx - a, cy + a, cx + a, cy - a), fill=ink, width=round(0.7 * q))
            else:
                write(d, *P(x, y), s, 6.4 * q, ink)


def panel_print():
    ss, T = 2, lay.T
    q = PPM * ss
    im = Image.new("RGB", (round(720 * q), round(558 * q)), rgb(lay.BLACK))
    d = ImageDraw.Draw(im)
    rnd = random.Random(9003)
    for c in range(40):  # the black of the gaps is tiled too
        d.line((c * T * q, 0, c * T * q, 558 * q), fill=(24, 24, 26), width=round(0.2 * q))
    for r in range(31):
        d.line((0, r * T * q, 720 * q, r * T * q), fill=(24, 24, 26), width=round(0.2 * q))
    tiles(d, q, lay.fields(), rnd, 0.55)
    code_table(d, q, 0, 18 * T * q)
    at = lambda c, r: (c * T * q, (r + 0.5) * T * q)  # noqa: E731
    for c, r, s, sp in ((3, 0, "Cond. Mem. Acc.", 0.5), (11.4, 0, "Temporizzazioni", 0.5), (19, 0, "Fini Errori", 0.9), (23, 0, "Cond.Varie", 0.0), (3.9, 7, "Caratteri attuali", 1.4), (16.5, 7, "Registri governo", 2.0)):
        write(d, *at(c, r), s, 4.9 * q, space=sp * q)
    for r, two in ((0, ("Cond", "Tel.")), (7, ("Tel", "Fol."))):
        x, y = at(25.5, r)
        for k, s in enumerate(two):
            write(d, x, y + (-3.6 + 7.4 * k) * q, s, 4.3 * q)
    for i, s in enumerate("IP ID UI UE AT UA Rm".split()):
        write(d, *at(1.5 + i, 16), s, 4.6 * q)
    for i, s in enumerate("Ld Lu Wm Wc Wd Wu Ym Yc Yd Yu Vd Vu F".split()):
        write(d, *at(10.5 + i, 14), s, 4.6 * q)
    pale = (150, 160, 150)
    for i, s in enumerate(("L", "R", "Rv", "Pe")):
        write(d, *at(27.5, 1 + i), s, 4.6 * q, pale)
    for i, s in enumerate(("DM", "M", "C", "D", "U", "", "", "", "", "E", "E")):
        write(d, *at(28.5 + i, 10), s, 4.6 * q, pale)
    for i, s in enumerate(("UA", "UO", "E")):
        write(d, *at(29.5, 19 + i), s, 4.6 * q)
    plates = (  # text, its start and end and the middle of the sign before it, in parts of the plate (domus-2)
        ("PRIV.", 0.45, 0.86, 0.155), ("ALIM.", 0.37, 0.82, 0.155), ("CORPO CENT.", 0.15, 0.97, 0.065), ("GENERALE", 0.19, 0.97, 0.095),
        ("UN NASTRO", 0.24, 0.98, 0.11), ("", 0, 0, 0), ("MOT IN LINEA", 0.23, 0.985, 0.15), ("ALIM 48", 0.36, 0.91, 0.165),
    )  # fmt: skip
    for i, (s, a, b, sign) in enumerate(plates):
        x, y = at(1 + 5 * i, 30)
        if s:
            write(d, x + 54 * sign * q, y, "=" if i == 2 else "~", 7.5 * q)
            fit(d, x + 54 * a * q, x + 54 * b * q, y, s, 5.2 * q)
        n = "23456 87"[i]
        if n != " ":
            cx, cy = at(2.5 + 5 * i, 28)
            d.rectangle((cx - 4.6 * q, cy - 5.4 * q, cx + 4.6 * q, cy + 5.4 * q), fill=(24, 32, 48))
            write(d, cx, cy, n, 4.2 * q, (140, 150, 170))
    for (c, r), (s, kind) in lay.buttons().items():
        button(d, (c + 0.5) * T * q, (r + 0.5) * T * q, q, s, kind)
    return im.resize((round(720 * PPM), round(558 * PPM)), Image.LANCZOS)


def desk_print(ppm):
    ss, T = 2, lay.T
    q = ppm * ss
    im = Image.new("RGB", (round(360 * q), round(252 * q)))
    d = ImageDraw.Draw(im)
    tiles(d, q, lay.key_fields(), random.Random(5), 0.5)
    at = lambda c, r: ((c + 0.5) * T * q, (r + 0.5) * T * q)  # noqa: E731
    for i, s in enumerate(("TAMB.", "TS", "Fot", "Lett|fot", "Riav|fot", "Stop|fot")):
        x, y = at(1 + i, 2)
        two = s.split("|")
        for k, t in enumerate(two):
            write(d, x, y + ((-3.5 + 7 * k) if len(two) > 1 else 0) * q, t, (4.0 if s != "TAMB." else 3.8) * q)
    for i, s in enumerate(("ASE", "AE", "ASN", "AS", "SEP", "PS", "ISOL")):
        write(d, *at(11 + i, 2), s, 4.2 * q)
    for i, s in enumerate("1234"):
        write(d, *at(1 + i, 6), s, 4.4 * q)
        x, y = at(5 + i, 6)
        write(d, x - 1.6 * q, y, "E", 4.4 * q)
        write(d, x + 2.0 * q, y + 1.6 * q, s, 3.3 * q)
    for i, s in enumerate(("Man", "Auto", "Sing", "Cont", "PP")):
        write(d, *at(11 + i, 6), s, 4.2 * q)
    for (c, r), (s, kind) in lay.key_buttons().items():
        button(d, *at(c, r), q, s, kind, lay.DESK_CAP, 4.6)
    return im.resize((round(360 * ppm), round(252 * ppm)), Image.LANCZOS)


def name_plate(k):
    q = k * 2
    im = Image.new("RGB", (round(150 * q), round(37 * q)), (190, 183, 160))
    d = ImageDraw.Draw(im)
    f = art.font("Nimbus Sans:bold", 27 * q)  # the letters are wider than Helvetica's: drawn, then stretched
    b = f.getbbox("ELEA 9003")
    word = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0)
    ImageDraw.Draw(word).text((-b[0], -b[1]), "ELEA 9003", font=f, fill=255)
    word = word.resize((round(144 * q), round(19.6 * q)), Image.LANCZOS)
    im.paste((20, 20, 20), (round(3 * q), round(8.7 * q)), word)
    d.rectangle((0, 0, 150 * q - 1, 37 * q - 1), outline=(122, 116, 98), width=round(0.5 * q))
    return im.resize((round(150 * k), round(37 * k)), Image.LANCZOS)


def logo(w, h, k, bg, ink, part=0.81):
    """A plate w x h mm with the olivetti letters over `part` of its width."""
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(h * q)), bg)
    u = part * w * q / 1064
    mark(ImageDraw.Draw(im), (w * q - 1064 * u) / 2, (h * q - 182 * u) / 2, u, ink, bg)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def reel(k, full):
    """A 267 mm reel seen from the front: aluminium flange with three windows, the tape behind them; sheet colour outside."""
    q, R = k * 2, 133.5
    n = round(2 * R * q)
    im = Image.new("RGB", (n, n), rgb(FLAT["el_reel"][0]))
    d = ImageDraw.Draw(im)
    c = n / 2
    for i in range(60):  # turned metal: faint rings
        r = (R - 2 * i) * q
        t = 196 + (7 if i % 3 else -5)
        d.ellipse((c - r, c - r, c + r, c + r), fill=(t, t - 1, t - 5))
    tape = rgb(FLAT["el_tape"][0]) if full else (60, 60, 58)
    for i in range(3):
        a0 = 90 + 120 * i
        pts = [(c + r * q * math.cos(math.radians(a)), c + r * q * math.sin(math.radians(a))) for r, a in ((62, a0 - 22), (66, a0 - 24), (106, a0 - 20), (110, a0 - 17), (110, a0 + 17), (106, a0 + 20), (66, a0 + 24), (62, a0 + 22))]
        d.polygon(pts, fill=tape)
        d.line([*pts, pts[0]], fill=(120, 119, 114), width=round(1.2 * q))
    for r, t in ((133, 120), (54, 150), (48, 110)):
        d.ellipse((c - r * q, c - r * q, c + r * q, c + r * q), outline=(t, t, t - 4), width=round(1.0 * q))
    word = logo(46, 8, k * 2, rgb("#c4c3bf"), (70, 70, 70), 0.98)
    im.paste(word, (round(c - 23 * q), round(c - 92 * q)))
    return im.resize((round(2 * R * k), round(2 * R * k)), Image.LANCZOS)


CTRL = (496.0, 172.0)


def tape_panel(k):
    """The control panel of a tape unit: pale enamel with fine scales round the knobs. Its small letters cannot be read: strokes only."""
    q = k * 2
    w, h = CTRL
    im = Image.new("RGB", (round(w * q), round(h * q)), rgb("#c9c6ba"))
    d = ImageDraw.Draw(im)
    ink = (96, 94, 88)
    for x, y, r in ((170, 96, 27), (322, 84, 31), (440, 84, 31)):
        for i in range(5):
            a = math.radians(-150 + 30 * i)
            d.line([(x + s * r * math.cos(a)) * q if j == 0 else (y + s * r * math.sin(a)) * q for s in (1.0, 1.12) for j in (0, 1)], fill=ink, width=round(0.7 * q))
            d.line(((x + 1.3 * r * math.cos(a) - 3) * q, (y + 1.3 * r * math.sin(a)) * q, (x + 1.3 * r * math.cos(a) + 3) * q, (y + 1.3 * r * math.sin(a)) * q), fill=ink, width=round(0.8 * q))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def slots(w, h, k, pitch, bar, void, along):
    """Rows of slots: `along` "z" for upright ones."""
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(h * q)), bar)
    d = ImageDraw.Draw(im)
    span = w if along == "z" else h
    for i in range(int(span / pitch)):
        a, b = (i + 0.22) * pitch * q, (i + 0.72) * pitch * q
        d.rectangle((a, 0, b, h * q) if along == "z" else (0, a, w * q, b), fill=void)
        s = (b, 0, b, h * q) if along == "z" else (0, b, w * q, b)
        d.line(s, fill=shade(bar, 1.35), width=round(0.5 * q))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


LOUVRE = (506.0, 146.0)  # half of the plinth under a cabinet: its height, and the length of its lower edge
SLOT = 8.1  # pitch of its slots


def louvre(k):
    """Half a plinth: grey sheet with upright slots right up to its sloping end, which the mesh cuts off; the joint is at the left."""
    q = k * 3
    w, h = LOUVRE
    grey = (128, 135, 139)
    im = Image.new("RGB", (round(w * q), round(h * q)), grey)
    d = ImageDraw.Draw(im)
    for i in range(int((w - 6) / SLOT)):
        x = 6 + SLOT * i
        d.rectangle((x * q, 18 * q, (x + 4.2) * q, 124 * q), fill=(9, 10, 12))
        d.line(((x + 4.6) * q, 18 * q, (x + 4.6) * q, 124 * q), fill=shade(grey, 1.25), width=round(0.5 * q))
    d.rectangle((0, 0, 0.9 * q, h * q), fill=(24, 25, 27))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


ROWS = ("1234567890-/", "QWERTYUIOP=%", "ASDFGHJKL*()", "ZXCVBNM,.:?+")


def type_keys(k):
    """The key tops of the teleprinter, 12 x 4 cells of 14 mm, white on black; which letter sits where is a guess."""
    q = k * 2
    im = Image.new("RGB", (round(168 * q), round(56 * q)), rgb(FLAT["el_gloss"][0]))
    d = ImageDraw.Draw(im)
    for r, row in enumerate(ROWS):
        for c, s in enumerate(row):
            x, y = (14 * c + 7) * q, (14 * r + 7) * q
            write(d, x, y, s, 4.4 * q, (170, 168, 160), weight=0)
    return im.resize((round(168 * k), round(56 * k)), Image.LANCZOS)


def brushed(a, n=1024):
    """Tile of silver anodised aluminium, 512 mm wide: smooth, soft clouds and a bare hint of the rolling."""
    import numpy as np

    rng = np.random.default_rng(59)

    def noise(sx, sy):
        f = np.fft.fft2(rng.standard_normal((n, n)))
        y, x = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, indexing="ij")
        f *= np.exp(-((x / sx) ** 2) - (y / sy) ** 2)
        v = np.fft.ifft2(f).real
        return v / v.std()

    v = 188 + 0.3 * noise(400, 6) + 0.3 * noise(120, 3) + 0.7 * noise(5, 4)
    c = np.clip(v[..., None] * np.array((1.0, 0.998, 0.985)), 0, 255).astype("uint8")
    Image.fromarray(c).save(f"{a}/elea9003_alu.png")
    r = np.clip(112 + 1.2 * noise(300, 5) + 5 * noise(6, 4), 60, 200).astype("uint8")
    Image.fromarray(np.dstack([r * 0 + 255, r, r * 0 + 130])).save(f"{a}/elea9003_alu_shine.png")


class Packer:
    """Rows of pictures in several free rectangles (x, y, w, h) of one sheet."""

    def __init__(self, *rooms):
        self.rooms = [[*r, 0, 0, 0] for r in rooms]  # and the pen: x, y, height of the row

    def place(self, w, h):
        for r in self.rooms:
            x, y, tall = r[4], r[5], r[6]
            if x + w > r[2]:
                x, y, tall = 0, y + tall + 6, 0
            if w <= r[2] and y + h <= r[3]:
                r[4], r[5], r[6] = x + w + 6, y, max(tall, h)
                return r[0] + x, r[1] + y
        raise ValueError(f"no room for {w} x {h}")


def artwork(a):
    SW, SH = 4096, 2320
    brushed(a)
    pan = panel_print()
    big = Image.new("RGB", (4096, 3136), rgb(FLAT["el_black"][0]))
    big.paste(pan, (4, 4))
    big.save(f"{a}/elea9003_panel.png")
    out = {"panel": (4 / 4096, 1 - (4 + pan.height) / 3136, (4 + pan.width) / 4096, 1 - 4 / 3136)}
    sheet = Image.new("RGB", (SW, SH), (60, 60, 60))
    shine = Image.new("RGB", (SW, SH), (255, 120, 0))
    pack = Packer((4, 4, 2522, 1766), (2534, 4, 1556, 1766), (4, 1778, 4086, 266), (4, 2052, 4086, 264))

    def add(n, im, rough, metal):
        x, y = pack.place(*im.size)
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x - 2, y - 2, x + im.width + 2, y + im.height + 2))
        out[n] = (x / SW, 1 - (y + im.height) / SH, (x + im.width) / SW, 1 - y / SH)

    add("keys", desk_print(7.0), 0.4, 0.0)
    add("ctrl", tape_panel(2.8), 0.45, 0.0)
    add("reel1", reel(2.7, True), 0.36, 0.45)
    add("reel2", reel(2.7, False), 0.36, 0.45)
    add("type", type_keys(6.0), 0.13, 0.0)
    add("plate", name_plate(6.0), 0.4, 0.25)
    add("sign", logo(258, 63, 3.6, (17, 17, 19), (214, 212, 206)), 0.4, 0.0)
    add("badge", logo(48, 11, 11, (196, 190, 168), (34, 32, 30), 0.9), 0.4, 0.2)
    add("small", logo(34, 13, 11, (150, 148, 142), (20, 20, 22), 0.8), 0.35, 0.5)
    add("cover", logo(62, 12, 8, rgb("#1b1b1e"), (190, 188, 182), 0.96), 0.45, 0.0)
    add("vent", slots(480, 96, 1.8, 9.0, rgb(FLAT["el_teal"][0]), (4, 40, 38), "z"), 0.5, 0.0)
    add("grille", slots(700, 150, 1.7, 14.0, (26, 26, 28), (5, 5, 6), "z"), 0.6, 0.0)
    add("airgrille", slots(450, 92, 1.8, 7.0, (138, 134, 125), (44, 41, 39), "z"), 0.5, 0.0)
    add("louvre", louvre(1.75), 0.5, 0.0)
    flat = {}
    for n, (c, rough, metal) in FLAT.items():
        add(n, Image.new("RGB", (28, 28), rgb(c)), rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/elea9003_print.png")
    shine.save(f"{a}/elea9003_shine.png")
    return out | {"flat": flat}
