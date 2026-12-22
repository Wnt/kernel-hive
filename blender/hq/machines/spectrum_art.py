"""Printed matter of the ZX Spectrum, its power supply and the raised lettering (Pillow only; no photo
is used). Places in millimetres were read off a square photo with a fitted camera: spectrum.sources.md.
Case frame: x = 0 the middle, y = 0 the front edge, 144 the rear; the faceplate is drawn unrolled,
so x there runs on round the bend at the sides.
"""

import os

import art

SYS = "/System/Library/Fonts/"
FACES = {
    "med": (SYS + "HelveticaNeue.ttc", 10, "Nimbus Sans:bold"),
    "bold": (SYS + "Helvetica.ttc", 1, "Nimbus Sans:bold"),
    "reg": (SYS + "Helvetica.ttc", 0, "Nimbus Sans"),
    "cond": (SYS + "HelveticaNeue.ttc", 4, "Nimbus Sans Narrow:bold"),
}
INK = {"b": (38, 116, 214), "r": (222, 50, 42), "m": (178, 66, 184), "g": (84, 204, 62), "c": (42, 172, 226), "y": (240, 200, 52),
       "w": (238, 238, 234), "k": (20, 20, 22)}  # fmt: skip
KEY = (74, 95, 107)
KEYRED = (212, 60, 44)
PLATE_BG = (17, 17, 19)
STRIPES = ((222, 34, 28), (246, 186, 14), (62, 168, 40), (6, 140, 212))
# plain small parts sample a flat patch of the decal atlas each: fewer draws
SWATCH = {"void": "#050506", "black": "#161618", "soft": "#222224", "rubber": "#19191a", "board": "#75693f", "gold": "#b59a55", "tan": "#b89a62",
          "red": "#a3231d", "lead": "#1a1a1c", "leadred": "#5e2224", "res": "#7a4a35", "nickel": "#b9b9b6", "screw": "#2c2b2a", "white": "#d6d6d2"}  # fmt: skip

ROWS = ("1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")
KW, KH = 14.0, 10.1  # a key at its foot


def keys():
    """(name, x, y, width) of the middles of all 40 keys."""
    out = []
    for row, x, step, y in zip(ROWS, (-97.4, -87.3, -82.35, -72.3), (19.92, 19.9, 19.9, 19.86), (81.8, 62.0, 42.1, 22.4), strict=True):
        out += [(c, x + step * i, y, KW) for i, c in enumerate(row)]
    return [*out, ("ENTER", 96.6, 42.1, KW), ("CAPS", -94.4, 22.4, 20.2), ("SYMBOL", 66.7, 22.4, KW), ("SPACE", 91.4, 22.4, 24.0)]


# on the faceplate: text, ink, left and right end, base line
LEGENDS = [
    ("BLUE", "b", -104.9, -97.6, 91.6), ("RED", "r", -85.6, -80.2, 91.6), ("MAGENTA", "m", -65.4, -52.1, 91.6), ("GREEN", "g", -44.8, -35.2, 91.6),
    ("CYAN", "c", -24.2, -16.9, 91.6), ("YELLOW", "y", -4.1, 6.6, 91.6), ("WHITE", "w", 15.6, 24.4, 91.6),
    ("EDIT", "w", -104.5, -98.1, 87.9), ("CAPS LOCK", "w", -85.2, -70.0, 87.9), ("TRUE VIDEO", "w", -65.1, -49.6, 87.9),
    ("INV. VIDEO", "w", -44.8, -31.6, 87.9), ("GRAPHICS", "w", 55.8, 69.3, 87.9), ("DELETE", "w", 75.8, 86.5, 87.9),
    ("DEF FN", "r", -104.8, -94.8, 73.5), ("FN", "r", -85.0, -81.2, 73.5), ("LINE", "r", -64.7, -58.5, 73.5), ("OPEN #", "r", -44.5, -34.3, 73.5),
    ("CLOSE #", "r", -24.4, -12.4, 73.5), ("MOVE", "r", -4.5, 3.5, 73.5), ("ERASE", "r", 15.1, 24.0, 73.5), ("POINT", "r", 35.1, 43.2, 73.5),
    ("CAT", "r", 55.2, 60.3, 73.5), ("FORMAT", "r", 75.2, 86.4, 73.5),
    ("SIN", "g", -94.4, -89.7, 68.35), ("COS", "g", -74.3, -68.4, 68.35), ("TAN", "g", -53.9, -48.8, 68.35), ("INT", "g", -34.0, -29.7, 68.35),
    ("RND", "g", -13.9, -8.4, 68.35), ("STR $", "g", 5.7, 13.0, 68.35), ("CHR $", "g", 25.4, 33.6, 68.35), ("CODE", "g", 45.7, 53.2, 68.35),
    ("PEEK", "g", 65.9, 72.9, 68.35), ("TAB", "g", 85.8, 90.9, 68.35),
    ("ASN", "r", -94.5, -88.9, 53.4), ("ACS", "r", -74.4, -68.7, 53.4), ("ATN", "r", -54.2, -49.0, 53.4), ("VERIFY", "r", -34.1, -24.6, 53.4),
    ("MERGE", "r", -14.4, -4.7, 53.4), ("[", "r", 5.3, 6.0, 53.4), ("]", "r", 25.1, 25.9, 53.4), ("IN", "r", 45.4, 48.0, 53.4),
    ("OUT", "r", 65.5, 71.1, 53.4), ("©", "r", 85.1, 87.6, 53.4),
    ("READ", "g", -89.5, -82.2, 48.5), ("RESTORE", "g", -69.1, -56.8, 48.5), ("DATA", "g", -49.2, -42.6, 48.5), ("SGN", "g", -29.2, -23.4, 48.5),
    ("ABS", "g", -9.3, -4.0, 48.5), ("SQR", "g", 10.7, 16.4, 48.5), ("VAL", "g", 30.6, 35.4, 48.5), ("LEN", "g", 50.6, 55.9, 48.5),
    ("USR", "g", 70.7, 76.3, 48.5),
    ("~", "r", -89.4, -86.9, 33.9), ("|", "r", -69.7, -69.2, 33.9), ("\\", "r", -49.5, -48.2, 33.9), ("{", "r", -29.5, -28.8, 33.9),
    ("}", "r", -9.7, -9.0, 33.9), ("CIRCLE", "r", 10.2, 20.0, 33.9), ("VAL $", "r", 30.2, 37.7, 33.9), ("SCREEN $", "r", 50.3, 63.5, 33.9),
    ("ATTR", "r", 70.4, 77.5, 33.9),
    ("LN", "g", -79.3, -75.9, 28.5), ("EXP", "g", -59.3, -54.1, 28.5), ("L PRINT", "g", -39.3, -29.5, 28.5), ("L LIST", "g", -19.2, -11.3, 28.5),
    ("BIN", "g", 0.7, 5.1, 28.5), ("IN KEY $", "g", 20.5, 31.6, 28.5), ("PI", "g", 40.6, 43.1, 28.5),
    ("BEEP", "r", -79.5, -72.3, 13.6), ("INK", "r", -59.5, -55.2, 13.6), ("PAPER", "r", -39.7, -30.9, 13.6), ("FLASH", "r", -19.7, -10.7, 13.6),
    ("BRIGHT", "r", 0.5, 10.6, 13.6), ("OVER", "r", 20.4, 27.8, 13.6), ("INVERSE", "r", 40.2, 51.9, 13.6),
]  # fmt: skip
CAPS_H = 2.1  # height of the capitals on the plate

# on a key, from its middle: keyword and its left and right end; red sign, its ends and base line
ON_KEYS = {
    "Q": ("PLOT", -2.3, 4.5, "<=", -0.3, 3.0), "W": ("DRAW", -3.4, 4.6, "<>", 0.1, 3.6), "E": ("REM", -0.6, 5.1, ">=", -0.9, 2.8),
    "R": ("RUN", -0.2, 5.4, "<", 1.9, 3.3), "T": ("RAND", -2.3, 5.1, ">", 1.5, 3.0), "Y": ("RETURN", -5.5, 5.1, "AND", 0.2, 5.1),
    "U": ("IF", 3.0, 5.1, "OR", 1.7, 5.2), "I": ("INPUT", -2.2, 5.4, "AT", 2.7, 5.5), "O": ("POKE", -1.5, 5.4, ";", 4.0, 4.7),
    "P": ("PRINT", -2.6, 5.1, '"', 3.2, 4.5),
    "A": ("NEW", -1.5, 4.7, "STOP", -1.6, 4.6), "S": ("SAVE", -2.2, 4.4, "NOT", -0.7, 4.1), "D": ("DIM", 0.2, 5.0, "STEP", -1.0, 4.9),
    "F": ("FOR", -0.3, 4.9, "TO", 1.8, 4.9), "G": ("GOTO", -2.3, 5.2, "THEN", -1.3, 5.0), "H": ("GOSUB", -4.5, 4.8, "^", 0.7, 2.9),
    "J": ("LOAD", -1.5, 5.2, "-", 1.9, 3.7), "K": ("LIST", -0.2, 5.0, "+", 2.2, 4.0), "L": ("LET", 0.6, 5.2, "=", 2.3, 4.1),
    "Z": ("COPY", -2.3, 4.7, ":", 1.7, 2.3), "X": ("CLEAR", -3.5, 5.1, "£", 1.3, 3.5), "C": ("CONT", -2.0, 5.5, "?", 1.6, 3.5),
    "V": ("CLS", -0.2, 4.9, "/", 1.1, 3.1), "B": ("BORDER", -5.5, 5.2, "*", 1.0, 3.4), "N": ("NEXT", -1.8, 5.3, ",", 2.4, 3.2),
    "M": ("PAUSE", -2.5, 5.6, ".", 3.7, 4.3),
}  # fmt: skip
# digits: left and right end, lower right corner of the block graphic, its dark quarters, red sign and ends
ON_DIGITS = {
    "1": (-5.6, -4.0, 3.5, ("tr",), "!", 1.4, 2.0), "2": (-6.0, -3.2, 3.5, ("tl",), "@", 0.3, 3.6), "3": (-5.4, -2.6, 3.8, ("top",), "#", 0.8, 3.2),
    "4": (-5.4, -2.6, 3.7, ("br",), "$", 0.7, 2.9), "5": (-5.2, -2.5, 3.9, ("right",), "%", 1.1, 3.3), "6": (-5.6, -2.8, 3.6, ("tl", "br"), "&", 1.0, 3.3),
    "7": (-5.4, -2.8, 3.6, ("top", "right"), "'", 1.9, 2.4), "8": (-5.3, -2.4, 4.1, (), "(", 2.0, 3.0), "9": (-5.2, -2.3, None, (), ")", 3.5, 4.5),
    "0": (-5.0, -2.2, None, (), "_", -0.4, 4.6),
}  # fmt: skip


def face(name, px):
    path, index, spec = FACES[name]
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)), index=index)
    return art.font(spec, px)


def ink(s, name, cap, color, k, width=None, gap=0.0):
    """Text with capitals `cap` mm high at k pixels a mm, cropped to its ink; `width` mm squeezes it.
    Returns the picture and how far its lower edge lies under the base line (mm)."""
    ss = 3
    f = face(name, 200)
    y0, y1 = f.getbbox("H", anchor="ls")[1], 0
    f = face(name, 200 * cap * k * ss / (y1 - y0))
    lay = sum(f.getlength(c) + gap * cap * k * ss for c in s)
    im = art.Image.new("L", (round(lay + 6 * cap * k * ss), round(3 * cap * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    x, base = 2 * cap * k * ss, 2 * cap * k * ss
    if gap:
        for c in s:
            d.text((x, base), c, font=f, fill=255, anchor="ls")
            x += f.getlength(c) + gap * cap * k * ss
    else:
        d.text((x, base), s, font=f, fill=255, anchor="ls")
    b = im.getbbox()
    im = im.crop(b)
    w = im.width / ss if width is None else width * k
    im = im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out, (b[3] - base) / (k * ss)


def polygons(pts, w, h, color, k):
    """Filled shapes, y up, in a w x h mm picture."""
    ss = 4
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    for p in pts:
        d.polygon([(x * k * ss, (h - y) * k * ss) for x, y in p], fill=255)
    out = art.Image.new("RGBA", (round(w * k), round(h * k)), (*color, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def framed(d, box, w, fill):
    d.rectangle(box, outline=fill, width=max(1, round(w)))


# --- faceplate ------------------------------------------------------------------

FLAT = (-124.0, 1.0, 124.0, 99.0)  # part of the unrolled sheet that is drawn
PPM = 15.0


def stripe(y):
    """Left edge of the red stripe at y on the unrolled sheet."""
    return 78.78 + 0.445 * y


def arrow_pts(way):
    """Hollow arrow of the cursor keys, 4.3 x 2.0 mm, pointing right before it is turned."""
    if way in "lr":
        p = [(0, 0.45), (2.4, 0.45), (2.4, 0), (4.4, 1.0), (2.4, 2.0), (2.4, 1.55), (0, 1.55)]
        return p if way == "r" else [(4.4 - x, y) for x, y in p]
    p = [(0, 1.05), (1.95, 0), (3.9, 1.05), (2.95, 1.05), (2.95, 2.0), (0.95, 2.0), (0.95, 1.05)]
    return p if way == "u" else [(x, 2.0 - y) for x, y in p]


def plate(path):
    ss = 2
    x0, y0, x1, y1 = FLAT
    k = PPM * ss

    def at(x, y):
        return (x - x0) * k, (y1 - y) * k

    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), PLATE_BG)
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(STRIPES):
        a, b = i * 3.3, (i + 1) * 3.3
        d.polygon([at(stripe(y0) + a, y0), at(stripe(y0) + b, y0), at(stripe(y1) + b, y1), at(stripe(y1) + a, y1)], fill=c)
    im = im.resize((round((x1 - x0) * PPM), round((y1 - y0) * PPM)), art.Image.LANCZOS)
    k = PPM

    def put(pic, x, low):
        """Left end x, lower edge at `low`."""
        im.paste(pic, (round((x - x0) * k), round((y1 - low) * k) - pic.height), pic)

    for s, c, a, b, y in LEGENDS:
        if s == "~":
            wave = [(0, 0.3), (0.75, 1.15), (1.6, 0.6), (2.4, 1.5), (2.4, 1.1), (1.6, 0.15), (0.75, 0.75), (0, -0.05)]
            put(polygons([[(x, v + 0.1) for x, v in wave]], 2.5, 1.7, INK[c], k), a, y)
            continue
        if s == "|":
            put(polygons([[(0, 0), (0.42, 0), (0.42, 1.8), (0, 1.8)]], 0.45, 1.8, INK[c], k), a, y)
            continue
        if s == "\\":
            put(polygons([[(1.0, 0), (1.45, 0), (0.45, 1.8), (0, 1.8)]], 1.5, 1.8, INK[c], k), a, y)
            continue
        if s in "{}[]":
            pic, under = ink(s, "med", CAPS_H * 0.95, INK[c], k, b - a)
            put(pic, a, y - 0.35)
            continue
        pic, under = ink(s, "med", CAPS_H, INK[c], k, b - a)
        put(pic, a, y - under)
    for way, x, y in (("l", -24.0, 88.0), ("d", -3.9, 88.0), ("u", 15.8, 88.0), ("r", 35.6, 88.0)):
        w, h, ss = 4.6, 2.2, 6
        q = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
        p = [((px + 0.1) * k * ss, (py + 0.1) * k * ss) for px, py in arrow_pts(way)]
        art.ImageDraw.Draw(q).line([*p, p[0], p[1]], fill=255, width=round(0.34 * k * ss), joint="curve")
        out = art.Image.new("RGBA", (round(w * k), round(h * k)), (*INK["w"], 0))
        out.putalpha(q.resize(out.size, art.Image.LANCZOS))
        put(out, x, y - 0.1)
    d = art.ImageDraw.Draw(im)
    d.rectangle(((75.8 - x0) * k, (y1 - 94.9) * k, (87.1 - x0) * k, (y1 - 91.4) * k), fill=INK["w"])
    pic, _ = ink("BLACK", "med", CAPS_H, INK["k"], k, 8.6)
    put(pic, 77.1, 92.05)
    im.save(path)


# --- keys --------------------------------------------------------------------------

KPPM = 16.0


def sign(s, a, b):
    """Red sign of a key, drawn for its ends a and b: picture and height of its lower edge."""
    k = KPPM
    thin = "med"
    if s in ("AND", "OR", "AT", "STOP", "NOT", "STEP", "TO", "THEN"):
        return ink(s, "med", 1.75, KEYRED, k, b - a)[0], 0.75
    bars = {"-": [((0, 0), (1.7, 0.36))], "=": [((0, 0), (1.7, 0.36)), ((0, 0.8), (1.7, 1.16))], "+": [((0, 0.7), (1.8, 1.08)), ((0.71, 0), (1.09, 1.8))],
            "_": [((0, 0), (4.8, 0.42))]}  # fmt: skip
    if s in bars:
        w, h = max(q[0] for _, q in bars[s]), max(q[1] for _, q in bars[s])
        low = {"-": 1.6, "=": 1.15, "+": 0.85, "_": -1.7}[s]
        return polygons([[p, (q[0], p[1]), q, (p[0], q[1])] for p, q in bars[s]], w, h, KEYRED, k), low
    if s == "^":  # up arrow
        return polygons([[(0.9, 0), (1.25, 0), (1.25, 1.9), (0.9, 1.9)], [(1.07, 2.5), (2.1, 1.45), (1.85, 1.2), (1.07, 1.95), (0.3, 1.2), (0.05, 1.45)]],
                        2.15, 2.5, KEYRED, k), 0.5  # fmt: skip
    cap = {"<": 1.9, ">": 1.9, "<=": 1.9, "<>": 1.9, ">=": 1.9, "*": 4.6, "@": 2.5, "&": 2.5, "'": 2.5, '"': 2.4}.get(s, 2.5)
    pic, under = ink(s, thin, cap, KEYRED, k, b - a)
    low = {";": 0.3, ":": 0.7, ",": 0.6, ".": 1.4, "*": 0.5, '"': 0.6, "£": 0.1, "?": 0.1, "/": 0.2, "'": -2.6, "@": -3.7, "(": -3.7, ")": -3.7}
    base = 0.8 if s[0] in "<>" else -3.5
    return pic, low.get(s, base)


def block(size, dark):
    """Block graphic: white frame, dark quarters inside it."""
    k = KPPM * 4
    im = art.Image.new("RGB", (round(size[0] * k), round(size[1] * k)), INK["w"])
    d = art.ImageDraw.Draw(im)
    w, h, f = im.width, im.height, 0.24 * k
    for q in dark:
        x0, x1 = (w / 2, w - f) if q in ("tr", "br", "right") else (f, w / 2)
        y0, y1 = (h / 2, h - f) if q == "br" else (f, h / 2)
        if q == "top":
            x1 = w - f
        if q == "right":
            y1 = h - f
        d.rectangle((x0, y0, x1, y1), fill=KEY)
    return im.resize((round(size[0] * KPPM), round(size[1] * KPPM)), art.Image.LANCZOS).convert("RGBA")


def keytop(name, w):
    k = KPPM
    im = art.Image.new("RGB", (round(w * k), round(KH * k)), KEY)

    def put(pic, x, low):
        im.paste(pic, (round((x + w / 2) * k), round((KH / 2 - low) * k) - pic.height), pic)

    def word(s, a, b, base, cap, ink_="w", font="med"):
        c = KEYRED if ink_ == "r" else INK[ink_]
        pic, under = ink(s, font, cap, c, k, b - a)
        put(pic, a, base - under)

    if name in ON_DIGITS:
        a, b, gx, dark, red, ra, rb = ON_DIGITS[name]
        word(name, a, b, -1.45, 3.5)
        if name == "0":
            put(polygons([[(0, 0), (0.42, 0), (1.9, 3.1), (1.48, 3.1)]], 1.95, 3.1, INK["w"], k), (a + b) / 2 - 0.95, -1.25)
        if gx:
            put(block((3.2, 2.7), dark), gx - 3.2, 0.75)
        pic, low = sign(red, ra, rb)
        put(pic, ra, low)
    elif name in ON_KEYS:
        text, a, b, red, ra, rb = ON_KEYS[name]
        lw = {"I": 0.85, "W": 5.4, "M": 4.4, "Q": 4.1, "O": 4.1, "G": 3.9, "N": 3.7, "C": 3.8}.get(name, 3.4)
        word(name, -5.5, -5.5 + lw, -0.9, 4.0)
        word(text, a, b, -3.7, 1.95)
        pic, low = sign(red, ra, rb)
        put(pic, ra, low)
    elif name == "ENTER":
        word("ENTER", -4.4, 4.4, -1.0, 2.05)
    elif name == "CAPS":
        word("CAPS", -4.6, 4.6, 0.35, 2.45)
        word("SHIFT", -5.0, 5.0, -3.4, 2.5)
    elif name == "SYMBOL":
        word("SYMBOL", -5.3, 5.3, 0.35, 2.3, "r")
        word("SHIFT", -3.9, 3.9, -3.1, 2.3, "r")
    else:
        word("BREAK", -4.4, 4.4, 0.5, 2.2)
        word("SPACE", -6.3, 6.3, -3.4, 3.0)
    return im


# --- raised lettering ----------------------------------------------------------------

# the sinclair mark, one closed outline a letter, traced from a square photo: thirds of a pixel, y down
_S = [[(43, 80), (323, 80), (323, 122), (95, 122), (95, 135), (323, 135), (323, 241), (43, 241), (43, 190), (275, 190), (275, 180), (43, 180)],
      [(343, 28), (387, 28), (387, 66), (343, 66)], [(343, 80), (387, 80), (387, 241), (343, 241)],
      [(405, 80), (683, 80), (683, 241), (636, 241), (636, 130), (448, 130), (448, 241), (405, 241)],
      [(703, 80), (978, 80), (978, 130), (747, 130), (747, 195), (978, 195), (978, 241), (703, 241)],
      [(997, 28), (1045, 28), (1045, 241), (997, 241)],
      [(1062, 80), (1336, 80), (1336, 241), (1062, 241), (1062, 195), (1300, 195), (1300, 178), (1107, 178), (1107, 190), (1062, 190), (1062, 135), (1300, 135),
       (1300, 122), (1062, 122)],
      [(1356, 28), (1405, 28), (1405, 72), (1356, 72)], [(1356, 80), (1405, 80), (1405, 241), (1356, 241)],
      [(1422, 80), (1705, 80), (1705, 130), (1466, 130), (1466, 241), (1422, 241)]]  # fmt: skip
# the lower slit of the a is closed at both ends
_S[6] = [(1062, 80), (1336, 80), (1336, 241), (1062, 241), (1062, 184), (1107, 184), (1107, 190), (1300, 190), (1300, 178), (1107, 178), (1107, 183), (1062, 183),
         (1062, 135), (1300, 135), (1300, 122), (1062, 122)]  # fmt: skip


def sinclair(width=84.15):
    """Letters of the mark as outlines in mm, y up from the feet of the letters."""
    s = width / 1662
    return [[((x - 43) * s, (241 - y) * s) for x, y in p] for p in _S]


def sinclair_pic(width, color, k):
    s = sinclair(width)
    return polygons(s, width, max(y for p in s for _, y in p), color, k)


def trace(mask):
    """Outlines of the filled shapes of a mask (list of rows of bool), corners in pixels, y down."""
    h, w = len(mask), len(mask[0])
    on = lambda x, y: 0 <= x < w and 0 <= y < h and mask[y][x]  # noqa: E731
    edges = {}
    for y in range(h):
        for x in range(w):
            if not on(x, y):
                continue
            for a, b, out in (((x, y), (x + 1, y), (x, y - 1)), ((x + 1, y), (x + 1, y + 1), (x + 1, y)), ((x + 1, y + 1), (x, y + 1), (x, y + 1)),
                              ((x, y + 1), (x, y), (x - 1, y))):  # fmt: skip
                if not on(*out):
                    edges.setdefault(a, []).append(b)
    loops = []
    while edges:
        start = next(iter(edges))
        p, loop = start, []
        while True:
            loop.append(p)
            nxt = edges[p].pop()
            if not edges[p]:
                del edges[p]
            p = nxt
            if p == start:
                break
        loops.append(loop)
    return loops


def simplify(p, eps):
    if len(p) < 3:
        return p
    (ax, ay), (bx, by) = p[0], p[-1]
    n = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 or 1e-9
    dist = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / n if n > 1e-6 else ((x - ax) ** 2 + (y - ay) ** 2) ** 0.5 for x, y in p]
    i = max(range(len(p)), key=dist.__getitem__)
    if dist[i] <= eps:
        return [p[0], p[-1]]
    return simplify(p[: i + 1], eps)[:-1] + simplify(p[i:], eps)


def outlines(s, font, cap, width, eps=0.045):
    """Text as outlines in mm (outer ones and holes), left end at 0, base line at 0."""
    k = 40
    pic, under = ink(s, font, cap, (0, 0, 0), k, width)
    a = pic.getchannel("A")
    px = a.load()
    loops = trace([[px[x, y] > 127 for x in range(a.width)] for y in range(a.height)])
    out = []
    for p in loops:
        far = max(range(len(p)), key=lambda i: (p[i][0] - p[0][0]) ** 2 + (p[i][1] - p[0][1]) ** 2)
        q = simplify(p[: far + 1], eps * k)[:-1] + simplify([*p[far:], p[0]], eps * k)[:-1]
        out.append([(x / k, (a.height - y) / k - under) for x, y in q])
    return out


# --- everything ----------------------------------------------------------------------


def embossed(rows, k=14.0, width=41.0, height=23.0):
    """Moulded lettering in black plastic: each letter as a lit upper and a dark lower edge."""
    mask = art.Image.new("L", (round(width * k), round(height * k)), 0)
    for pic, low in rows:
        mask.paste(255, ((mask.width - pic.width) // 2, round((height - low) * k) - pic.height), pic.getchannel("A"))
    from PIL import ImageChops, ImageFilter

    d = max(1, round(0.09 * k))
    soft = mask.filter(ImageFilter.GaussianBlur(0.05 * k))
    lit = ImageChops.subtract(soft, ImageChops.offset(soft, d, d))
    dark = ImageChops.subtract(soft, ImageChops.offset(soft, -d, -d))
    out = art.Image.new("RGBA", mask.size, (128, 128, 132, 0))
    out.putalpha(lit.point(lambda v: round(v * 0.95)))
    under = art.Image.new("RGBA", mask.size, (3, 3, 4, 0))
    under.putalpha(dark.point(lambda v: round(v * 0.9)))
    return art.Image.alpha_composite(under, out)


def underside():
    k, w = 14.0, (0, 0, 0)
    t = lambda s, cap, width, low: (ink(s, "med", cap, w, k, width)[0], low)  # noqa: E731
    return embossed([(sinclair_pic(40.4, w, k), 17.3), t("ZX SPECTRUM", 4.0, 40.4, 12.2), t("PERSONAL COMPUTER", 2.6, 40.4, 8.3),
                     t("USE ONLY APPROVED AC ADAPTOR", 1.7, 40.4, 5.2), t("PATENT PENDING", 2.2, 24.5, 1.9 + 0.7), t("MADE IN UK", 1.9, 17.3, 0.1)], k)  # fmt: skip


def psu_label():
    """Rating plate of the UK 1400: red print on a glossy black sticker."""
    k, w, h = 20.0, 36.0, 26.0
    red = (214, 84, 58)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (14, 12, 13, 255))

    def put(s, cap, x, base, width=None, font="med", gap=0.06):
        pic, under = ink(s, font, cap, red, k, width, gap)
        im.paste(pic, (round(x * k), round((h - base + under) * k) - pic.height), pic)

    put("IN: 240v AC", 1.45, 2.4, 21.6, 13.4)
    put("50Hz", 1.45, 27.4, 21.6, 5.4)
    put("OUT: 9v DC", 1.45, 2.4, 18.1, 13.2)
    put("AT 1·4A", 1.45, 26.2, 18.1, 7.6)
    put("DISCONNECT FROM MAINS", 1.45, 2.4, 14.2, 31.4)
    put("WHEN NOT IN USE.", 1.45, 2.4, 10.7, 20.4)
    put("FOR INDOOR USE ONLY.", 1.45, 2.4, 7.2, 25.0)
    put("UK 1400", 2.1, 12.6, 2.4, 13.0, "bold")
    import math

    d = art.ImageDraw.Draw(im)
    pts = [((17.4 + 8.2 * i / 24) * k, (h - 22.3 - 1.0 * math.sin(2 * math.pi * i / 24)) * k) for i in range(25)]
    d.line(pts, fill=red, width=round(0.42 * k), joint="curve")
    d.line([(17 * k, (h - 19.3) * k), (25 * k, (h - 19.3) * k)], fill=red, width=round(0.3 * k))
    for i in range(3):
        d.line([((17 + 2.9 * i) * k, (h - 18.2) * k), ((19.2 + 2.9 * i) * k, (h - 18.2) * k)], fill=red, width=round(0.3 * k))
    framed(d, (28.4 * k, (h - 12.3) * k, 34.0 * k, (h - 6.7) * k), 0.3 * k, red)
    framed(d, (30.0 * k, (h - 10.7) * k, 32.4 * k, (h - 8.3) * k), 0.3 * k, red)
    return im


def artwork(a, tv):
    """All artwork; `tv` holds the television's pictures: name -> (picture, height in mm)."""
    plate(f"{a}/spectrum_plate.png")
    at = art.Atlas(2048, 1024, bg=(*KEY, 255), pad=6)
    out = {"keys": {}}
    for name, _, _, w in keys():
        out["keys"][name] = at.add(keytop(name, w))
    at.im.convert("RGB").save(f"{a}/spectrum_keys.png")

    red, k = (178, 42, 36), 18.0
    pics = dict(tv)
    for s, cap, w in (("9V DC", 2.6, 11.7), ("MIC", 2.75, 7.6), ("EAR", 2.75, 8.2), ("TV", 2.65, 5.5)):
        pics[s] = (ink(s, "med", cap, red, k, w)[0], cap)
    pics["under"] = (underside(), 23.0)
    st = art.Image.new("RGBA", (round(22.5 * 14), round(15 * 14)), (236, 160, 44, 255))
    t, _ = ink("48K", "bold", 5.6, (24, 20, 16), 14.0, 15.4)
    st.paste(t, ((st.width - t.width) // 2, (st.height - t.height) // 2), t)
    pics["48K"] = (st, 15.0)
    pics["psu"] = (ink("ZX POWER SUPPLY", "bold", 3.2, (206, 44, 32), k, 46.0)[0], 3.2)
    pics["psulabel"] = (psu_label(), 26.0)
    at = art.Atlas(2048, 2048)
    out["swatch"] = {}
    for n, c in {**SWATCH, **out_swatch(tv)}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, h) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/spectrum_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    out["zx"] = outlines("ZX Spectrum", "bold", 4.0, 31.8)
    out["sinclair"] = sinclair()
    return out


def out_swatch(_tv):
    from machines import tv_fidelity14_art

    return tv_fidelity14_art.SWATCH
