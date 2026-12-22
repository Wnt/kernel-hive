"""Printed matter of the DEC GT40, all drawn: console prints, control panel, rear legends, key tops.
What each print was traced from, and which ones are stand-ins, is in gt40.sources.md."""

import math

import art
import keyboard as kb

WHITE, INK = (232, 230, 222), (30, 30, 30)
# read from the colour photos of 2026 (gt40.sources.md): gold print on black, olive-gold tiles
GOLD, PALE, YELLOW = (184, 154, 34), (216, 200, 130), (206, 178, 16)
TILE, TILE_HI = (108, 94, 14), (150, 128, 8)
CREAM, COVER = (236, 227, 188), (226, 220, 203)  # the masthead's label; the case, for its corners
CAP = (56, 57, 60)
HELV = "Helvetica"
U = kb.U
TOPCUT = (6.4, 5.6)


def canvas(w, h, ppm, bg=(0, 0, 0, 0)):
    return art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), bg)


def word(s, cap, ppm, color, spec=HELV, squeeze=1.0):
    """A line of type whose capitals are `cap` mm high."""
    return art.text(s, spec, cap * ppm / 0.715, color, 2, squeeze)


def fit(pic, w, ppm, slant=0.0):
    """The picture cropped, made `w` mm wide and leaned over by `slant` (share of its height)."""
    pic = pic.crop(pic.getbbox())
    pic = pic.resize((round(w * ppm), pic.height), art.Image.LANCZOS)
    d = round(pic.height * slant)
    return pic.transform((pic.width + d, pic.height), art.Image.AFFINE, (1, slant, -d, 0, 1, 0), art.Image.BICUBIC) if d else pic


def put(im, pic, x, y, ppm, anchor="l"):
    """Paste with (x, y) mm at the left, centre or right middle of the picture."""
    px = x * ppm - {"l": 0, "c": pic.width / 2, "r": pic.width}[anchor]
    im.alpha_composite(pic, (max(0, round(px)), max(0, round(y * ppm - pic.height / 2))))


# --- the round "dec graphic 11" letters: strokes, x height 1, y up from the base line ------------


def _arc(cx, cy, r, a, b, n=48):
    t = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
    return [(cx + r * math.cos(q), cy + r * math.sin(q)) for q in t]


_O = _arc(0.5, 0.5, 0.5, 0, 360)
GLYPH = {  # width, strokes
    "d": (1.0, [_O, [(1, 0), (1, 1.5)]]),
    "e": (1.0, [[(0, 0.5), (1, 0.5), *_arc(0.5, 0.5, 0.5, 0, 318)]]),
    "c": (0.9, [_arc(0.5, 0.5, 0.5, 44, 316)]),
    "g": (1.0, [_O, [(1, 1), (1, 0), *_arc(0.5, 0.0, 0.5, 0, -150)]]),
    "r": (0.6, [[(0, 0), (0, 1)], _arc(0.5, 0.5, 0.5, 180, 85)]),
    "a": (1.0, [_O, [(1, 0), (1, 1)]]),
    "p": (1.0, [_O, [(0, 1), (0, -0.5)]]),
    "h": (0.9, [[(0, 0), (0, 1.5)], [*_arc(0.45, 0.55, 0.45, 180, 0), (0.9, 0)]]),
    "i": (0.0, [[(0, 0), (0, 1)], [(0, 1.32), (0, 1.36)]]),
    "1": (0.3, [[(0.3, 0), (0.3, 1), (0.04, 0.84)]]),
    "t": (0.62, [[(0.22, 1.42), (0.22, 0.22), *_arc(0.44, 0.22, 0.22, 180, 270), (0.62, 0)], [(0, 1.0), (0.6, 1.0)]]),
    "4": (1.0, [[(0.72, 0), (0.72, 1), (0.0, 0.28), (1.02, 0.28)]]),
    "0": (1.0, [_O]),
    "l": (0.0, [[(0, 0), (0, 1.5)]]),
    "q": (1.0, [_O, [(1, 1), (1, -0.5)]]),
    "u": (0.86, [[(0, 1), *_arc(0.43, 0.43, 0.43, 180, 360), (0.86, 1)], [(0.86, 0), (0.86, 1)]]),
    "n": (0.86, [[(0, 0), (0, 1)], [*_arc(0.43, 0.57, 0.43, 180, 0), (0.86, 0)]]),
    "m": (1.4, [[(0, 0), (0, 1)], [*_arc(0.35, 0.65, 0.35, 180, 0), (0.7, 0)], [*_arc(1.05, 0.65, 0.35, 180, 0), (1.4, 0)]]),
    "o": (1.0, [_O]),
    "s": (0.6, [[*_arc(0.32, 0.74, 0.26, 40, 270), *_arc(0.28, 0.24, 0.24, 90, -140)]]),
    "y": (0.8, [[(0, 1), (0.42, 0.05)], [(0.8, 1), (0.2, -0.5)]]),
    ".": (0.0, [[(0, 0.45), (0, 0.5)]]),
    " ": (0.3, []),
}


def round_word(s, width, ppm, pen, gap, colors):
    """`s` drawn `width` mm wide; `pen` and `gap` in x heights, `colors` one a letter."""
    xs, x = [], 0.0
    for ch in s:
        xs.append(x)
        x += GLYPH[ch][0] + gap
    total = x - gap + pen
    k = width * ppm / total * 3  # pixels an x height
    im = art.Image.new("RGBA", (round(width * ppm * 3), round((2.0 + 2 * pen) * k)), (0, 0, 0, 0))
    base = (1.5 + pen / 2) * k
    for ch, x0, col in zip(s, xs, colors, strict=True):
        lay = art.Image.new("RGBA", im.size, (*col, 0))
        d = art.ImageDraw.Draw(lay)
        for st in GLYPH[ch][1]:
            pts = [((x0 + pen / 2 + a) * k, base - b * k) for a, b in st]
            d.line(pts, fill=(*col, 255), width=round(pen * k), joint="curve")
            r = pen * k / 2
            for a, b in pts:
                d.ellipse((a - r, b - r, a + r, b + r), fill=(*col, 255))
        im.alpha_composite(lay)
    return im.resize((im.width // 3, im.height // 3), art.Image.LANCZOS)


# --- console --------------------------------------------------------------------------------------

GRID = (222.8, 23.0)  # x from the left edge of cell 15; y from the top line of the upper row
PITCH = 13.93
GROUPS = ((0, 1), (1, 4), (4, 7), (7, 10), (10, 13), (13, 16))


def grid(ppm=9.0):
    """ADDRESS/DATA: word, the row of dark lamp windows, the row of numbered cells."""
    from PIL import ImageFilter

    im = canvas(GRID[0], GRID[1], ppm)
    d = art.ImageDraw.Draw(im)
    x0, t, m, b = 0.4, 4.4, 13.1, 22.4
    line = round(0.55 * ppm)
    put(im, fit(word("ADDRESS/DATA", 2.3, ppm, GOLD), 27, ppm), GRID[0] / 2, 1.6, ppm, "c")
    lit = art.Image.new("RGBA", im.size, (0, 0, 0, 0))
    glow = art.ImageDraw.Draw(lit)
    for i in range(16):
        light = i in (1, 2, 3, 7, 8, 9, 13, 14, 15)
        x = x0 + i * PITCH * 0.995
        w = PITCH * 0.995
        d.rectangle((x * ppm, m * ppm, (x + w) * ppm, b * ppm), fill=(*(TILE if light else (17, 16, 17)), 255), outline=(*GOLD, 255), width=2)
        put(im, word(str(15 - i), 2.4, ppm, PALE), x + w / 2, (m + b) / 2 - 0.4, ppm, "c")
        # the smoked window with the lamp of this bit shining behind it
        d.rectangle((x * ppm, t * ppm, (x + w) * ppm, m * ppm), fill=(40, 13, 10, 255))
        for r, c in ((4.6, (74, 16, 11)), (3.3, (120, 20, 13)), (2.2, (186, 30, 18)), (1.2, (232, 62, 34))):
            q, z = (x + w / 2) * ppm, (t + m) / 2 * ppm
            glow.ellipse((q - r * 1.25 * ppm, z - r * 0.72 * ppm, q + r * 1.25 * ppm, z + r * 0.72 * ppm), fill=(*c, 255))
    im.alpha_composite(lit.filter(ImageFilter.GaussianBlur(0.5 * ppm)))
    for a, c in GROUPS:
        w = PITCH * 0.995
        d.rectangle(((x0 + a * w) * ppm, t * ppm, (x0 + c * w) * ppm, m * ppm), outline=(*GOLD, 255), width=line)
    return im


FUNCS = ("LOAD\nADRS", "EXAM", "CONT", "ENABLE\nHALT", "START")


def tiles(names, w, h=9.6, ppm=15):
    """Light legend tiles, rounded upper corners, hair lines between them."""
    n = len(names)
    im = canvas(w * n, h, ppm)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height + 3 * ppm), 1.7 * ppm, fill=(*TILE, 255))
    for i, s in enumerate(names):  # brighter than its neighbours in the front photo
        if s.startswith("ENABLE"):
            d.rectangle((i * w * ppm, 0, (i + 1) * w * ppm, im.height), fill=(*TILE_HI, 255))
    d.rounded_rectangle((0, 0, im.width - 1, im.height + 3 * ppm), 1.7 * ppm, outline=(*GOLD, 255), width=round(0.45 * ppm))
    for i, s in enumerate(names):
        if i:
            d.line((i * w * ppm, 0, i * w * ppm, im.height), fill=(*GOLD, 255), width=round(0.3 * ppm))
        rows = s.split("\n")
        split = s.startswith("ENABLE")
        for j, r in enumerate(rows):
            y = (2.6 + 4.6 * j) if split else 2.4 + 2.5 * j
            put(im, word(r, 1.55, ppm, PALE, squeeze=0.94), (i + 0.5) * w, y, ppm, "c")
        if split:
            d.line((i * w * ppm, 4.9 * ppm, (i + 1) * w * ppm, 4.9 * ppm), fill=(*GOLD, 255), width=round(0.25 * ppm))
    return im


LOCK = (26.0, 23.0)  # the print left of the lock; its right edge is 2 mm short of the lock's rim


def lock(ppm=15):
    im = canvas(*LOCK, ppm)
    d = art.ImageDraw.Draw(im)
    w = round(0.45 * ppm)

    def ln(*p):
        d.line([(x * ppm, y * ppm) for x, y in p], fill=(*GOLD, 255), width=w)

    put(im, word("PANEL LOCK", 1.8, ppm, PALE), 0.3, 2.0, ppm)
    ln((22.0, 2.0), (24.9, 2.0), (24.9, 5.5))
    put(im, word("POWER", 1.8, ppm, PALE), 0.3, 11.2, ppm)
    ln((14.6, 11.2), (22.8, 11.2))
    put(im, word("OFF", 1.8, ppm, PALE), 0.3, 21.0, ppm)
    ln((8.6, 21.0), (24.9, 21.0), (24.9, 17.4))
    return im


LABEL = (229.5, 14.5)  # front photo in colour


def masthead(ppm=8.5):
    """The cream label on the light upper edge: thin rounded frame, decgraphic11, the maker's line in round small letters."""
    w, h = LABEL
    k = ppm * 2
    im = canvas(w, h, k, (*COVER, 255))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 2.6 * k, fill=(*CREAM, 255), outline=(150, 138, 84, 255), width=round(0.35 * k))
    im = im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)
    olive, faint = (100, 90, 8), (190, 187, 170)
    im.alpha_composite(round_word("decgraphic11", 71.0, ppm, 0.2, 0.1, [olive] * 3 + [faint] * 7 + [olive] * 2), (round(15.5 * ppm), round(0.1 * ppm)))
    small = "digital equipment corporation . maynard massachusetts"
    pic = round_word(small, 136.0, ppm, 0.15, 0.24, [(112, 98, 24)] * len(small))
    im.alpha_composite(pic, (round(89.5 * ppm), round(5.4 * ppm)))
    return im


# --- display ----------------------------------------------------------------------------------------

PANEL = (66.0, 190.0)  # printed control panel; the white outline is 62 x 186


def control(ppm=10):
    """Outline, BRIGHTNESS with its arrow, the tick and POWER OFF, from the GT40 front photo."""
    k = ppm * 2
    im = canvas(*PANEL, k)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((2 * k, 2 * k, 64 * k, 188 * k), 8.5 * k, outline=(*GOLD, 255), width=round(1.0 * k))
    put(im, fit(word("BRIGHTNESS", 2.8, k, GOLD), 24.0, k, 0.16), 3.8, 45.9, k)
    cx, cy, r = 17.5, 61.4, 10.6
    d.arc(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), 228, 300, fill=(*GOLD, 255), width=round(1.3 * k))
    a = math.radians(300)
    tx, ty = cx + (r - 0.45) * math.cos(a), cy + (r - 0.45) * math.sin(a)
    u, v = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    d.polygon([((tx + u[0] * p + v[0] * q) * k, (ty + u[1] * p + v[1] * q) * k) for p, q in ((3.0, 0), (-0.2, 1.7), (-0.2, -1.7))], fill=(*GOLD, 255))
    d.rectangle((17.0 * k, 70.6 * k, 18.1 * k, 77.0 * k), fill=(*GOLD, 255))
    put(im, fit(word("POWER OFF", 2.8, k, GOLD), 20.0, k, 0.16), 3.8, 80.4, k)
    return im.resize((round(PANEL[0] * ppm), round(PANEL[1] * ppm)), art.Image.LANCZOS)


def line(s, cap, ppm=14, color=INK):
    return word(s, cap, ppm, color)


def rating(maker, model, w, h, ppm=13):
    """Silver type plate. The serial number is left blank on purpose."""
    from machines import vt100_art

    im = canvas(w, h, ppm, (198, 199, 198, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(150, 150, 150, 255), width=2)
    im.alpha_composite(vt100_art.digital(round(h * 0.36 * ppm), (24, 24, 24), (205, 206, 206)), (round(2 * ppm), round(1.4 * ppm)))
    put(im, word(maker, 1.5, ppm, INK), w * 0.36, h * 0.26, ppm)
    put(im, word("MAYNARD, MASSACHUSETTS", 1.1, ppm, INK), 2, h * 0.6, ppm)
    put(im, word(model, 1.5, ppm, INK), 2, h * 0.84, ppm)
    d.rectangle((w * 0.70 * ppm, 1.2 * ppm, w * 0.715 * ppm, (h - 1.2) * ppm), fill=(*INK, 255))
    put(im, word("SER. NO.", 1.2, ppm, INK), w * 0.74, h * 0.25, ppm)
    return im


def power_label(ppm=14):
    """Only the line that can be read in the rear photo; two smaller ones under it cannot."""
    im = canvas(23, 4, ppm)
    c = (206, 205, 198)
    put(im, word("power control", 2.4, ppm, c, "Helvetica:bold"), 0.3, 1.9, ppm)
    return im


def honeycomb(dia, ppm=11):
    """Punched fan guard. Rear photo: light shows through the holes in the middle and at the edge, the ring of the fan between them is dark."""
    k = ppm * 2
    im = canvas(dia, dia, k, (30, 30, 31, 255))
    d = art.ImageDraw.Draw(im)
    p = 6.2
    c = dia / 2
    for j in range(-12, 13):
        for i in range(-12, 13):
            x, y = c + (i + (j % 2) / 2) * p, c + j * p * 0.866
            if math.hypot(x - c, y - c) < c - 4.2:
                pts = [((x + 2.85 * math.sin(math.radians(60 * q))) * k, (y + 2.85 * math.cos(math.radians(60 * q))) * k) for q in range(6)]
                lit = not 22 < math.hypot(x - c, y - c) < 36
                d.polygon(pts, fill=(*((126, 125, 118) if lit else (8, 8, 9)), 255))
    return im.resize((round(dia * ppm),) * 2, art.Image.LANCZOS)


def amphenol(pins, w, h, ppm=16):
    """Face of a ribbon connector: the slot with its two rows of contacts."""
    im = canvas(w, h, ppm, (22, 44, 40, 255))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((1.2 * ppm, 1.6 * ppm, (w - 1.2) * ppm, (h - 1.6) * ppm), 1.2 * ppm, fill=(8, 10, 10, 255))
    n = pins // 2
    for i in range(n):
        x = w / 2 + (i - (n - 1) / 2) * 2.16
        for y in (1.9, h - 3.3):
            d.rectangle(((x - 0.5) * ppm, y * ppm, (x + 0.5) * ppm, (y + 1.4) * ppm), fill=(206, 172, 96, 255))
    return im


def socket(ppm=14):
    """Middle of the round three-blade twist-lock outlet, 22 x 22 mm, in the colour of the outlet itself."""
    k = ppm * 2
    im = canvas(22, 22, k, (*SWATCH["bake"], 255))
    d = art.ImageDraw.Draw(im)
    d.ellipse((9.9 * k, 9.9 * k, 12.1 * k, 12.1 * k), fill=(150, 148, 140, 255))
    for a in (90, 210, 330):
        d.arc((1.6 * k, 1.6 * k, 20.4 * k, 20.4 * k), a - 20, a + 20, fill=(3, 3, 3, 255), width=round(1.9 * k))
    return im.resize((22 * ppm, 22 * ppm), art.Image.LANCZOS)


def dsub(ppm=16):
    im = canvas(39, 8.4, ppm, (18, 18, 18, 255))
    d = art.ImageDraw.Draw(im)
    for n, y in ((13, 2.8), (12, 5.6)):
        for i in range(n):
            x = 19.5 + (i - (n - 1) / 2) * 2.76
            d.ellipse(((x - 0.5) * ppm, (y - 0.5) * ppm, (x + 0.5) * ppm, (y + 0.5) * ppm), fill=(210, 178, 104, 255))
    return im


# --- keyboard -------------------------------------------------------------------------------------

ROWS = (  # start in key widths from the left of the bottom row, legends (upper, lower) or one
    (-0.25, [("{", "["), ("!", "1"), ('"', "2"), ("#", "3"), ("$", "4"), ("%", "5"), ("&", "6"), ("'", "7"), ("(", "8"), (")", "9"),
             "0/", ("=", "-"), ("_", "\u2014"), ("}", "]")]),
    (-0.75, ["TAB", "ALT", *"QWERTYUIOP", ("`", "@"), "LF", "CR"]),
    (-0.5, ["CTRL", ("~", "^"), *"ASDFGHJKL", ("+", ";"), ("*", ":"), "RUB\nOUT"]),
    (0.0, ["SHIFT\nLOCK", "SHIFT", *"ZXCVBNM", ("<", ","), (">", "."), ("?", "/"), "SHIFT", ("|", "\\")]),
)  # fmt: skip
PAD = ((">u", ">d"), (">l", ">r"), ("EOS", "EOL"), ("HOME", "LOCK"))
KX = 116.2  # left edge of the bottom row from the left side of the case
PX = 25.4  # left edge of the cursor pad
SPACE = (159.0, 172.0, 17.0)  # left edge, width, depth


def keys():
    """Caps in mm: x from the middle of the case, y toward the typist from the back of the top row."""
    out = []

    def add(x, y, leg, r, w=U, h=U):
        out.append(kb.Key(x - 211.15, y, w, h, leg, "a", r, 0.55 if w == U else 0))

    for r, (x0, legs) in enumerate(ROWS):
        for i, g in enumerate(legs):
            add(KX + (x0 + i) * U, r * U, g, r)
    for r, pair in enumerate(PAD):
        for i, g in enumerate(pair):
            add(PX + i * U, r * U, g, r)
    add(SPACE[0], 4 * U + 0.8, "", 4, SPACE[1], SPACE[2])
    return out


def legend(s, h, k, c, *font):
    """Key lettering, wider than the font: H is 5.4 mm and 2 is 3.0 on the photo of the same keyboard on a GT41."""
    pic = word(s, h, k, c, *font)
    return pic.resize((round(pic.width * (1.17 if h > 4 else 1.27)), pic.height), art.Image.LANCZOS)


# widths on the same photo, in mm (key pitch 19.05); the other words take the mean stretch of these
WORDS = {"CTRL": 7.8, "HOME": 8.6, "TAB": 6.3, "SHIFT": 9.3}


def small_word(s, k):
    """Thin, even capitals 1.9 mm high."""
    def trim(t):
        pic = word(t, 1.9, k, WHITE)
        return pic.crop(pic.getbbox())

    pic = trim(s)
    fit = sum(w * k / trim(t).width for t, w in WORDS.items()) / len(WORDS)
    return pic.resize((round(WORDS[s] * k) if s in WORDS else round(pic.width * fit), pic.height), art.Image.LANCZOS)


SIGNS = {  # strokes in mm round the middle, y down; widths from the GT41 photo
    "+": [[(-2.2, 0), (2.2, 0)], [(0, -2.2), (0, 2.2)]],
    "*": [[(-2.2, 0), (2.2, 0)], [(-1.1, -1.9), (1.1, 1.9)], [(1.1, -1.9), (-1.1, 1.9)]],
    "^": [[(-3.3, 1.25), (0, -1.25), (3.3, 1.25)]],
    "~": [[(-2.4 + 4.8 * i / 24, -0.75 * math.sin(2 * math.pi * i / 24)) for i in range(25)]],
    "<": [[(2.4, -1.7), (-2.4, 0), (2.4, 1.7)]],
    ">": [[(-2.4, -1.7), (2.4, 0), (-2.4, 1.7)]],
}


def keytop(leg, w, h, ppm):
    k = ppm * 3
    im = canvas(w, h, k, (*CAP, 255))
    d = art.ImageDraw.Draw(im)
    cx = w / 2

    def sign(s, y):
        if s not in SIGNS:
            put(im, legend(s, 3.2, k, WHITE), cx, y, k, "c")
            return
        r = 0.29 * k
        for st in SIGNS[s]:
            pts = [((cx + a) * k, (y + b) * k) for a, b in st]
            d.line(pts, fill=(*WHITE, 255), width=round(2 * r), joint="curve")
            for a, b in (pts[0], pts[-1]):
                d.ellipse((a - r, b - r, a + r, b + r), fill=(*WHITE, 255))

    if isinstance(leg, (tuple, list)):
        sign(leg[0], h * 0.29)
        sign(leg[1], h * 0.72)
    elif leg == "0/":
        put(im, legend("0", 4.6, k, WHITE), cx, h * 0.5, k, "c")
        d.line(((cx - 1.9) * k, (h * 0.5 + 2.2) * k, (cx + 1.9) * k, (h * 0.5 - 2.2) * k), fill=(*WHITE, 255), width=round(0.5 * k))
    elif leg.startswith(">"):
        art.arrow(d, (cx - 2.6) * k, (h / 2 - 2.6) * k, 5.2 * k, leg[1], (*WHITE, 255), round(0.75 * k))
    elif len(leg) == 1:
        put(im, legend(leg, 4.7, k, WHITE), cx, h * 0.5, k, "c")
    elif leg:
        rows = leg.split("\n")
        for i, s in enumerate(rows):
            put(im, small_word(s, k), cx, h * 0.5 + (i - (len(rows) - 1) / 2) * 2.9, k, "c")
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


SWATCH = {
    "dark": (22, 22, 23), "void": (4, 4, 4), "cord": (24, 24, 25), "grey": (150, 149, 144), "ring": (196, 194, 186), "knob": (24, 24, 25),
    "lens": (206, 26, 20), "led": (214, 34, 22), "bake": (30, 28, 27), "sw": (222, 217, 202), "green": (52, 92, 66), "brass": (176, 146, 78),
    "red": (150, 40, 30), "tag": (214, 212, 204), "tab": (226, 223, 212), "wire": (166, 164, 156), "gap": (12, 12, 12),
    "hood": (84, 83, 80), "ochre": (92, 74, 22), "sleeve": (18, 18, 19),
}  # fmt: skip


def lit_picture():
    """gt40_screen.webp: the station's own Moonlander picture with its one-pixel lines drawn as thick and bright as the
    beam of a real VR14 shows them in the photo of a running GT40. The mouse pointer is left out."""
    import pathlib

    from PIL import ImageChops, ImageFilter

    here = pathlib.Path(__file__).resolve().parent
    g = art.Image.open(here.parents[2] / "spa/public/posters/gt40/desktop.webp").convert("RGB").getchannel("G")
    g.paste(0, (0, 0, 40, 40))
    top = g.getextrema()[1]
    g = g.point(lambda v: min(255, round(v * 255 / top)))
    core = g.filter(ImageFilter.MaxFilter(7)).point(lambda v: min(255, round(v * 1.65)))
    fine = g.filter(ImageFilter.MaxFilter(3))  # letters stay legible
    for box in ((90, 212, 850, 246), (800, 300, 858, 330), (820, 596, 940, 819)):
        core.paste(fine.crop(box), box[:2])
    core = core.filter(ImageFilter.GaussianBlur(0.7))
    halo = core.filter(ImageFilter.GaussianBlur(7))
    lay = [core.point(lambda v, c=c: v * c // 255) for c in (20, 255, 84)]
    soft = [halo.point(lambda v, c=c: min(255, v * c // 255)) for c in (3, 150, 48)]
    pic = art.Image.merge("RGB", [ImageChops.add(a, b) for a, b in zip(lay, soft, strict=True)])
    pic.save(here / "gt40_screen.webp", quality=92)


def artwork(a):
    lit_picture()
    out, pics = {}, {}
    at = art.Atlas(2048, 2560, pad=6)

    def one(name, pic):
        pics[name] = pic

    one("grid", grid())
    one("masthead", masthead())
    one("funcs", tiles(FUNCS, PITCH * 0.985))
    one("dep", tiles(("DEP",), 13.0))
    one("lock", lock())
    one("gt40", round_word("gt40", 24.0, 24, 0.235, 0.3, [YELLOW] * 4))
    one("run", word("RUN", 1.8, 18, PALE))
    one("control", control().rotate(-90, expand=True))  # lies on its side: its top is at the right
    one("fan", honeycomb(110, 5))
    one("socket", socket())
    one("amph24", amphenol(24, 34, 9))
    one("amph14", amphenol(14, 22, 9))
    one("dsub", dsub())
    one("plate_vr", rating("EQUIPMENT CORP.", "MODEL VR14-LC", 67, 13.5))
    one("plate_11", rating("EQUIPMENT CORP.", "MODEL GT40", 70, 15.5))
    one("power", power_label())
    one("on", word("ON", 2.4, 18, WHITE))
    for n, s, c in (("vac", "115 VAC", 2.4), ("yin", "Y INPUT", 2.2), ("xin", "X INPUT", 2.2), ("inp", "INPUT", 2.2), ("kbd", "KEYBOARD", 2.2),
                    ("zin", "Z INPUT", 2.2), ("zsel", "Z SELECT", 2.2), ("zdir", "Z DIRECT", 2.2), ("line", "LINE 7ASB", 2.2),
                    ("ten", "10 AFB", 2.2), ("pos", "POS", 2.2), ("neg", "NEG", 2.2), ("plus", "+", 2.6), ("minus", "\u2013", 2.6)):  # fmt: skip
        one(n, line(s, c))
    for n, s in (("p10", "10 A SB"), ("p7", "7 A SB")):
        one(n, line(s, 2.0))
    first = ("control", "fan", "socket", "gt40", "lock", "grid", "masthead", "plate_vr", "plate_11")
    rest = sorted((n for n in pics if n not in first), key=lambda n: -pics[n].height)
    for n in (*first, *rest):  # shelves of like heights
        pic = pics[n]
        out[n] = (at.add(pic), pic.width / pic.height)
    sw = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (18, 18), (*c, 255)))
        sw[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["swatch"] = sw
    at.im.save(f"{a}/gt40_decals.png")
    flat = at.im.convert("RGBA")
    bg = art.Image.new("RGBA", flat.size, (24, 24, 24, 255))
    bg.alpha_composite(flat)
    bg.convert("RGB").save(f"{a}/gt40_flat.png")

    ka = art.Atlas(2048, 1024, bg=(*CAP, 255), pad=4)
    r = ka.add(art.Image.new("RGB", (18, 18), CAP))
    white = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    ppm, rects = 12, []
    for k in keys():
        rects.append(ka.add(keytop(k.items, k.w - TOPCUT[0], k.h - TOPCUT[1], ppm)) if k.items else white)
    ka.im.convert("RGB").save(f"{a}/gt40_keys.png")
    out["keys"] = {"white": white, "rects": rects}
    return out
