"""Printed matter and raised lettering of the ZX81, its 16K RAM pack and its power supply (Pillow only; no photo is
used). Places in millimetres were read off photos squared up with a fitted camera: zx81.sources.md.
Keyboard frame: x = 0 the middle of the computer, y = distance from its front edge; one key is placed by its lower left corner.
"""

import math
import os

import art

SYS = "/System/Library/Fonts/"
FACES = {
    "reg": (SYS + "Helvetica.ttc", 0, "Nimbus Sans"),
    "bold": (SYS + "Helvetica.ttc", 1, "Nimbus Sans:bold"),
    "med": (SYS + "HelveticaNeue.ttc", 10, "Nimbus Sans:bold"),
    "wide": (os.environ.get("HQ_FONTS", "") + "/Michroma.ttf", 0, "Nimbus Sans"),
    "cond": (SYS + "HelveticaNeue.ttc", 4, "Nimbus Sans Narrow:bold"),
}
FILM, KEYTOP, INK, RED, WHITE = (19, 19, 21), (205, 208, 205), (22, 22, 24), (204, 48, 50), (226, 228, 226)
PSURED = (196, 52, 40)
# plain small parts sample a flat patch of the decal atlas each: fewer draws
SWATCH = {"void": "#050506", "black": "#151517", "soft": "#222224", "rubber": "#19191a", "board": "#8d8a68", "gold": "#b8965a", "tan": "#d3c4a2", "ring": "#2e2e31", "tin": "#a5a59f", "gasket": "#1b1d20",
          "lead": "#1a1a1c", "leadwhite": "#c4c4c0", "nickel": "#b9b9b6", "screw": "#2c2b2a", "white": "#d6d6d2", "alu": "#a9abad", "red": "#c8352b"}  # fmt: skip

KW, KH, PITCH = 11.15, 8.3, 14.05
ROWS = [("1234567890", -74.1, 51.75), ("QWERTYUIOP", -66.6, 38.35), ("ASDFGHJKL\n", -63.1, 24.9), ("^ZXCVBNM. ", -69.6, 11.55)]  # \n NEW LINE, ^ SHIFT, blank SPACE
FILM_BOX = (-81.0, 2.0, 81.0, 69.0)
PPM = 15.0

# white legends: above and below a key, with their left and right end from the key's left edge
ABOVE = {"Q": ("PLOT", 0.9, 6.8), "W": ("UNPLOT", 1.0, 10.35), "E": ("REM", 0.95, 5.85), "R": ("RUN", 1.05, 5.85), "T": ("RAND", 0.75, 7.05), "Y": ("RETURN", 0.85, 10.1),
         "U": ("IF", 1.0, 2.8), "I": ("INPUT", 1.2, 7.9), "O": ("POKE", 0.8, 6.9), "P": ("PRINT", 0.85, 7.6),
         "A": ("NEW", 0.85, 5.95), "S": ("SAVE", 0.95, 6.65), "D": ("DIM", 0.9, 5.0), "F": ("FOR", 0.95, 5.55), "G": ("GOTO", 0.75, 7.4), "H": ("GOSUB", 0.95, 9.25),
         "J": ("LOAD", 0.95, 7.0), "K": ("LIST", 1.05, 5.8), "L": ("LET", 1.0, 4.9),
         "Z": ("COPY", 0.9, 7.15), "X": ("CLEAR", 0.75, 8.2), "C": ("CONT", 0.85, 7.15), "V": ("CLS", 0.9, 5.3), "B": ("SCROLL", 0.85, 10.0), "N": ("NEXT", 1.1, 6.85),
         "M": ("PAUSE", 0.85, 8.25), " ": ("BREAK", 1.05, 8.45)}  # fmt: skip
BELOW = {"Q": ("SIN", 1.05, 4.7), "W": ("COS", 0.8, 5.6), "E": ("TAN", 0.8, 5.05), "R": ("INT", 1.1, 4.55), "T": ("RND", 0.9, 5.65), "Y": ("STR$", 0.9, 6.55),
         "U": ("CHR$", 0.95, 7.1), "I": ("CODE", 1.05, 7.6), "O": ("PEEK", 0.75, 6.6), "P": ("TAB", 0.95, 5.1),
         "A": ("ARCSIN", 1.05, 9.55), "S": ("ARCCOS", 1.05, 10.7), "D": ("ARCTAN", 0.95, 9.9), "F": ("SGN", 1.05, 5.7), "G": ("ABS", 0.75, 5.15), "H": ("SQR", 0.95, 5.65),
         "J": ("VAL", 0.95, 4.95), "K": ("LEN", 1.0, 5.3), "L": ("USR", 1.0, 5.5),
         "Z": ("LN", 1.2, 3.95), "X": ("EXP", 1.0, 5.25), "C": ("AT", 0.9, 3.35), "B": ("IN KEY$", 1.05, 9.7), "N": ("NOT", 1.15, 5.65), "M": ("pi", 1.3, 2.95)}  # fmt: skip
# big letters: left and right end on the key
BIG = {"1": (2.2, 3.65), "2": (2.1, 4.6), "3": (2.0, 4.5), "4": (1.8, 4.45), "5": (1.9, 4.4), "6": (1.8, 4.35), "7": (2.1, 4.3), "8": (2.0, 4.65), "9": (2.05, 4.65), "0": (1.95, 4.6),
       "Q": (1.7, 4.85), "W": (1.25, 5.35), "E": (2.05, 4.5), "R": (1.95, 4.55), "T": (1.85, 4.35), "Y": (1.85, 4.55), "U": (2.0, 4.5), "I": (2.75, 3.55), "O": (1.75, 4.9), "P": (2.05, 4.6),
       "A": (1.75, 4.75), "S": (1.8, 4.6), "D": (1.8, 4.65), "F": (2.0, 4.4), "G": (1.4, 4.5), "H": (1.85, 4.5), "J": (2.0, 4.1), "K": (2.0, 4.8), "L": (2.05, 4.3),
       "Z": (1.8, 4.45), "X": (1.8, 4.65), "C": (1.55, 4.6), "V": (1.65, 4.45), "B": (1.95, 4.7), "N": (1.8, 4.5), "M": (1.8, 5.2)}  # fmt: skip
# block graphics: state of the quarters top left, top right, bottom left, bottom right: w white, k black, h chequered
BLOCKS = {"1": "kwww", "2": "wkww", "3": "wwwk", "4": "wwkw", "5": "kwkw", "6": "wwkk", "7": "kkww", "8": "wkwk", "Q": "wkkk", "W": "kwkk", "E": "kkkw", "R": "kkwk", "T": "wkkw", "Y": "kwwk",
          "A": "hhhh", "S": "hhww", "D": "wwhh", "F": "hhkk", "G": "kkhh", "H": "HHHH"}  # fmt: skip
# red words on the keys: their ends
WORDS = {"1": ("EDIT", 5.36, 10.3), "2": ("AND", 5.83, 10.4), "3": ("THEN", 4.5, 10.4), "4": ("TO", 7.5, 10.35), "9": ("GRAPHICS", 1.6, 9.9), "0": ("RUBOUT", 1.2, 10.25),
         "W": ("OR", 6.96, 10.16), "E": ("STEP", 4.47, 9.97), "A": ("STOP", 4.1, 9.9), "S": ("LPRINT", 2.2, 10.0), "D": ("SLOW", 3.5, 9.9), "F": ("FAST", 4.66, 10.0),
         "G": ("LLIST", 4.3, 10.2), "\n": ("FUNCTION", 1.5, 9.7)}  # fmt: skip


def face(name, px):
    path, index, spec = FACES[name]
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)), index=index)
    return art.font(spec, px)


def extent(f, s):
    """Left and right end of the ink itself; the font's own box counts the side bearings in."""
    m = 100
    im = art.Image.new("L", (round(f.getlength(s)) + 2 * m, round(f.size * 2)), 0)
    art.ImageDraw.Draw(im).text((m, f.size * 1.4), s, font=f, fill=255, anchor="ls")
    b = im.getbbox()
    return b[0] - m, b[2] - m


def ink(s, name, cap, color, k, width=None, squeeze=False):
    """Text with capitals `cap` mm high at k pixels a mm, cropped to its ink. `width` mm is reached by spacing the
    letters, or by squeezing them. Returns the picture and how far it reaches below the base line (mm)."""
    ss = 4
    kk = k * ss
    f = face(name, 400)
    f = face(name, 400 * cap * kk / -f.getbbox("H", anchor="ls")[1])
    gap = 0.0
    if width and len(s) > 1 and not squeeze:
        x0, x1 = extent(f, s)
        gap = (width * kk - (x1 - x0)) / (len(s) - 1)
    size = (round(f.getlength(s) + abs(gap) * len(s) + 4 * cap * kk), round(3.2 * cap * kk))
    im = art.Image.new("L", size, 0)
    d = art.ImageDraw.Draw(im)
    x, base = cap * kk, 2 * cap * kk
    for i, c in enumerate(s):  # keeps the font's kerning
        d.text((x + f.getlength(s[: i + 1]) - f.getlength(c) + gap * i, base), c, font=f, fill=255, anchor="ls")
    b = im.getbbox()
    im = im.crop(b)
    w = im.width / ss if width is None else width * k
    im = im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out, (b[3] - base) / kk


def shapes(polys, w, h, color, k, lines=(), holes=()):
    """Filled polygons and (points, thickness) lines, y up, in a w x h mm picture."""
    ss = 5
    s = k * ss
    im = art.Image.new("L", (round(w * s), round(h * s)), 0)
    d = art.ImageDraw.Draw(im)
    for p in polys:
        d.polygon([(x * s, (h - y) * s) for x, y in p], fill=255)
    for p in holes:
        d.polygon([(x * s, (h - y) * s) for x, y in p], fill=0)
    for p, t in lines:
        d.line([(x * s, (h - y) * s) for x, y in p], fill=255, width=round(t * s), joint="curve")
    out = art.Image.new("RGBA", (round(w * k), round(h * k)), (*color, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def bar(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def less(x, w, h):
    return [(x + w, 0.1), (x + 0.1, h / 2), (x + w, h - 0.1)], 0.2


def more(x, w, h):
    return [(x, 0.1), (x + w - 0.1, h / 2), (x, h - 0.1)], 0.2


def equal(x, w):
    return [bar(x, 0.2, x + w, 0.4), bar(x, 1.3, x + w, 1.5)]


def wedge(x):
    return [(x, 1.2), (x + 0.5, 1.2), (x + 0.36, 0), (x + 0.12, 0)]


def star(cx):
    r = [0.78, 0.25] * 5
    return [(cx + r[i] * math.sin(math.pi * i / 5), 0.78 + r[i] * math.cos(math.pi * i / 5)) for i in range(10)]


def dot(y, n=16):
    return [(0.3 + 0.24 * math.cos(math.pi * i / 8), y + 0.24 * math.sin(math.pi * i / 8)) for i in range(n)]


def comma(y):
    return [*dot(y, 9), (0.12, y - 0.25), (0.25, y - 0.3), (0.22, y - 0.62), (0.45, y - 0.42), (0.54, y - 0.1)]


def sign(name, k):
    """Red signs that are drawn: (picture, left end, lower edge) on the key."""
    if name in "5678":
        r = [(0, 0.62), (2.55, 0.62), (2.55, 0.1), (4.75, 1.15), (2.55, 2.2), (2.55, 1.68), (0, 1.68)]
        u = [(0.12, 0.95), (2.45, 2.4), (4.8, 0.95), (3.55, 0.95), (3.55, 0.1), (1.35, 0.1), (1.35, 0.95)]
        p, x, y = {"8": (r, 5.3, 5.2), "5": ([(4.75 - a, b) for a, b in r], 5.45, 5.3), "7": (u, 5.3, 5.0), "6": ([(a, 2.5 - b) for a, b in u], 5.1, 5.15)}[name]
        p = [(a + 0.1, b) for a, b in p]
        return shapes([], 5.0, 2.5, RED, k, [([*p, p[0], p[1]], 0.17)]), x, y
    if name == "Q":
        return shapes([wedge(x) for x in (0, 0.85, 2.4, 3.25)], 3.8, 1.2, RED, k), 6.1, 6.0
    if name == "P":
        return shapes([wedge(x) for x in (0, 0.85)], 1.4, 1.2, RED, k), 7.85, 5.95
    if name == "R":
        return shapes(equal(3.4, 1.93), 5.4, 1.7, RED, k, [less(0, 2.35, 1.7)]), 4.5, 5.85
    if name == "T":
        return shapes([], 5.2, 1.7, RED, k, [less(0, 2.2, 1.7), more(2.95, 2.2, 1.7)]), 4.75, 5.85
    if name == "Y":
        return shapes(equal(3.2, 1.95), 5.2, 1.7, RED, k, [more(0, 2.3, 1.7)]), 4.9, 5.85
    if name == "J":
        return shapes([bar(0, 0, 1.95, 0.22)], 1.95, 0.22, RED, k), 7.6, 6.1
    if name == "K":
        return shapes([bar(0, 1.0, 2.25, 1.22), bar(1.02, 0, 1.24, 2.15)], 2.25, 2.15, RED, k), 7.2, 5.0
    if name == "L":
        return shapes([bar(0, 0, 2.15, 0.22), bar(0, 1.18, 2.15, 1.4)], 2.15, 1.4, RED, k), 7.4, 5.2
    if name == "N":
        return shapes([], 2.5, 1.9, RED, k, [less(0, 2.4, 1.9)]), 7.2, 5.3
    if name == "M":
        return shapes([], 2.5, 1.9, RED, k, [more(0, 2.4, 1.9)]), 7.25, 5.3
    if name == "H":
        return shapes([star(0.8), star(2.9)], 3.7, 1.6, RED, k), 6.4, 5.85
    if name == "B":
        return shapes([star(0.8)], 1.6, 1.6, RED, k), 8.0, 5.5
    if name == "V":
        return shapes([], 1.8, 3.4, RED, k, [([(0.12, 0), (1.65, 3.4)], 0.22)]), 7.25, 3.65
    if name == ".":
        return shapes([comma(0.95)], 0.6, 1.25, RED, k), 7.8, 5.5
    if name == "Z":
        return shapes([dot(2.55), dot(0.65)], 0.6, 2.85, RED, k), 8.1, 4.25
    if name == "X":
        return shapes([dot(2.55), comma(0.68)], 0.6, 2.85, RED, k), 8.4, 4.25
    s, cap, a, b, low = {"U": ("$", 2.05, 7.0, 8.8, 4.9), "I": ("(", 2.25, 7.8, 8.55, 4.4), "O": (")", 2.25, 8.1, 8.85, 4.4), "C": ("?", 2.25, 7.5, 9.0, 4.9), " ": ("£", 2.05, 7.15, 8.9, 5.0)}[name]
    return ink(s, "reg", cap, RED, k, b - a, True)[0], a, low


def block(state, k):
    """Block graphic, 3.1 mm square: thin black frame, quarters inside it."""
    n = round(3.12 * k * 4)
    im = art.Image.new("RGB", (n, n), KEYTOP)
    d = art.ImageDraw.Draw(im)
    c = n / 12  # chequers of a quarter of a millimetre
    for q, (x, y) in zip(state, ((0, 0), (1, 0), (0, 1), (1, 1)), strict=True):
        x0, y0 = x * n / 2, y * n / 2
        if q == "k":
            d.rectangle((x0, y0, x0 + n / 2, y0 + n / 2), fill=INK)
        elif q in "hH":
            t = 0.12 if q == "h" else -0.05  # the chequer of H prints lighter than that of A
            for i in range(6):
                for j in range(6):
                    if (i + j) % 2 == 0:
                        d.rectangle((x0 + (i - t) * c, y0 + (j - t) * c, x0 + (i + 1 + t) * c, y0 + (j + 1 + t) * c), fill=INK)
    d.rectangle((0, 0, n - 1, n - 1), outline=INK, width=round(0.17 * k * 4))
    m = round(3.12 * k)
    return im.resize((m, m), art.Image.LANCZOS).convert("RGBA")


def film(path):
    """The keyboard: one printed sheet with forty keys."""
    x0, y0, x1, y1 = FILM_BOX
    k = PPM
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), FILM)

    def put(pic, x, low):
        im.paste(pic, (round((x - x0) * k), round((y1 - low) * k) - pic.height), pic)

    def word(s, a, b, base, cap, color, font="reg", squeeze=False):
        pic, under = ink(s, font, cap, color, k, b - a, squeeze)
        put(pic, a, base - under)

    ss = 4
    shape = art.Image.new("L", (round(KW * k * ss), round(KH * k * ss)), 0)
    art.ImageDraw.Draw(shape).rounded_rectangle((0, 0, shape.width - 1, shape.height - 1), radius=0.95 * k * ss, fill=255)
    shape = shape.resize((round(KW * k), round(KH * k)), art.Image.LANCZOS)
    top = art.Image.new("RGBA", shape.size, (*KEYTOP, 0))
    top.putalpha(shape)
    for keys, kx, ky in ROWS:
        for i, c in enumerate(keys):
            x = kx + PITCH * i
            put(top, x, ky)
            if c in BIG:
                a, b = BIG[c]
                word(c, x + a, x + b, ky + 1.17, 4.02, INK, "cond", True)
                if c == "0":
                    put(shapes([], 1.7, 4.8, INK, k, [([(0.1, 0), (1.55, 4.75)], 0.28)]), x + 2.42, ky + 0.85)
            if c in BLOCKS:
                put(block(BLOCKS[c], k), x + 6.85, ky + 1.15)
            if c in WORDS:
                s, a, b = WORDS[c]
                tight = s in ("GRAPHICS", "FUNCTION")
                word(s, x + a, x + b, ky + (5.75 if c == "\n" else 6.05), 1.4, RED, "reg", tight)
            elif c != "^":
                pic, a, low = sign(c, k)
                put(pic, x + a, ky + low)
            if c == "^":
                word("SHIFT", x + 1.75, x + 9.6, ky + 3.0, 2.2, RED, "cond", True)
            elif c == "\n":
                word("NEW", x + 3.25, x + 8.05, ky + 3.3, 1.4, INK)
                word("LINE", x + 3.15, x + 8.1, ky + 1.1, 1.4, INK)
            elif c == " ":
                word("SPACE", x + 2.3, x + 9.3, ky + 1.35, 1.45, INK)
            elif c == ".":
                r = round(0.62 * k)
                p = art.Image.new("RGBA", (r * 4, r * 4), (*INK, 0))
                art.ImageDraw.Draw(p).ellipse((0, 0, r * 4 - 1, r * 4 - 1), fill=(*INK, 255))
                put(p.resize((r, r), art.Image.LANCZOS), x + 2.6, ky + 2.55)
            for table, base in ((ABOVE, KH + 0.48), (BELOW, -2.12)):
                if c not in table:
                    continue
                s, a, b = table[c]
                if s == "pi":
                    put(shapes([bar(0, 1.4, 1.65, 1.62), bar(0.3, 0, 0.52, 1.5), bar(1.1, 0.12, 1.32, 1.5), bar(1.1, 0, 1.62, 0.2)], 1.65, 1.62, WHITE, k), x + a, ky + base)
                else:
                    word(s, x + a, x + b, ky + base, 1.6, WHITE)
    im.save(path)


# --- raised lettering ----------------------------------------------------------------

# The sinclair mark, one closed outline a letter and last the hole of the a, y down. Its proportions were checked against the squared-up photos of
# the ZX81's lid: letters 7.4 mm, ascenders 9.7 mm, 76.9 mm long.
MARK = [[(43, 80), (323, 80), (323, 122), (95, 122), (95, 135), (323, 135), (323, 241), (43, 241), (43, 190), (275, 190), (275, 180), (43, 180)],
        [(343, 28), (387, 28), (387, 66), (343, 66)], [(343, 80), (387, 80), (387, 241), (343, 241)],
        [(405, 80), (683, 80), (683, 241), (636, 241), (636, 130), (448, 130), (448, 241), (405, 241)],
        [(703, 80), (978, 80), (978, 130), (747, 130), (747, 195), (978, 195), (978, 241), (703, 241)],
        [(997, 28), (1045, 28), (1045, 241), (997, 241)],
        [(1062, 80), (1336, 80), (1336, 241), (1062, 241), (1062, 184), (1062, 135), (1300, 135), (1300, 122), (1062, 122)],
        [(1356, 28), (1405, 28), (1405, 72), (1356, 72)], [(1356, 80), (1405, 80), (1405, 241), (1356, 241)],
        [(1422, 80), (1705, 80), (1705, 130), (1466, 130), (1466, 241), (1422, 241)],
        [(1107, 178), (1107, 190), (1300, 190), (1300, 178)]]  # fmt: skip


def sinclair(width):
    """Outlines of the mark in mm, y up from the feet of the letters."""
    s = width / 1662
    return [[((x - 43) * s, (241 - y) * s) for x, y in p] for p in MARK]


def sinclair_pic(width, color, k):
    *p, hole = sinclair(width)
    return shapes(p, width, max(y for q in p for _, y in q), color, k, holes=[hole])


def trace(on, w, h):
    """Outlines of the filled pixels, corners in pixels, y down."""
    edges = {}
    for y in range(h):
        for x in range(w):
            if on(x, y):
                for a, b, out in (((x, y), (x + 1, y), (x, y - 1)), ((x + 1, y), (x + 1, y + 1), (x + 1, y)), ((x + 1, y + 1), (x, y + 1), (x, y + 1)), ((x, y + 1), (x, y), (x - 1, y))):
                    if not on(*out):
                        edges.setdefault(a, []).append(b)
    loops = []
    while edges:
        start = p = next(iter(edges))
        loop = []
        while True:
            loop.append(p)
            q = edges[p].pop()
            if not edges[p]:
                del edges[p]
            p = q
            if p == start:
                break
        loops.append(loop)
    return loops


def simplify(p, eps):
    if len(p) < 3:
        return p
    (ax, ay), (bx, by) = p[0], p[-1]
    n = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    dist = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / n if n > 1e-6 else ((x - ax) ** 2 + (y - ay) ** 2) ** 0.5 for x, y in p]
    i = max(range(len(p)), key=dist.__getitem__)
    return [p[0], p[-1]] if dist[i] <= eps else simplify(p[: i + 1], eps)[:-1] + simplify(p[i:], eps)


def spread(s, font, width):
    """The letters of a text `width` mm long with their left and right ends."""
    f = face(font, 1000)
    x0, x1 = extent(f, s)
    q, out = width / (x1 - x0), []
    for i, c in enumerate(s):
        if c != " ":
            x = f.getlength(s[: i + 1]) - f.getlength(c) - x0
            a, b = extent(f, c)
            out.append((c, (x + a) * q, (x + b) * q))
    return out


def outlines(letters, font, cap, eps=0.03, k=40, thin=0):
    """Text as outlines in mm (outer ones and holes): letters = (sign, left end, right end), base line at 0.
    thin: pixels taken off every edge, the outer size kept, for strokes lighter than the font's."""
    from PIL import ImageFilter

    out, t = [], thin / k
    for s, a, b in letters:
        a, b = a - t, b + t
        pic, under = ink(s, font, cap + 2 * t, (0, 0, 0), k, b - a, True)
        under -= t
        al = pic.getchannel("A")
        if thin:
            wide = art.Image.new("L", (al.width + 2, al.height + 2), 0)  # an empty rim, so that the outer edges move too
            wide.paste(al, (1, 1))
            al = wide.filter(ImageFilter.MinFilter(2 * thin + 1)).crop((1, 1, al.width + 1, al.height + 1))
        px, (w, h) = al.load(), al.size
        for p in trace(lambda x, y: 0 <= x < w and 0 <= y < h and px[x, y] > 127, w, h):
            far = max(range(len(p)), key=lambda i: (p[i][0] - p[0][0]) ** 2 + (p[i][1] - p[0][1]) ** 2)
            q = simplify(p[: far + 1], eps * k)[:-1] + simplify([*p[far:], p[0]], eps * k)[:-1]
            out.append([(a + x / k, (h - y) / k - under) for x, y in q])
    return out


# --- moulded and printed texts -----------------------------------------------------------


def embossed(rows, width, height, k=14.0, extra=()):
    """Moulded lettering in black plastic: each letter as a lit upper and a dark lower edge. rows: (picture, x, lower edge)."""
    from PIL import ImageChops, ImageFilter

    mask = art.Image.new("L", (round(width * k), round(height * k)), 0)
    for pic, x, low in rows:
        mask.paste(255, (round(x * k), round((height - low) * k) - pic.height), pic.getchannel("A"))
    d = art.ImageDraw.Draw(mask)
    for a, b, c, e in extra:
        d.rectangle((a * k, (height - e) * k, c * k, (height - b) * k), fill=255)
    s = (max(1, round(0.08 * k)), max(1, round(0.12 * k)))  # steeper than the diagonal of an N, which would vanish along it
    soft = mask.filter(ImageFilter.GaussianBlur(0.05 * k))
    lit = ImageChops.subtract(soft, ImageChops.offset(soft, *s))
    dark = ImageChops.subtract(soft, ImageChops.offset(soft, -s[0], -s[1]))
    out = art.Image.new("RGBA", mask.size, (100, 102, 106, 0))
    out.putalpha(lit.point(lambda v: round(v * 0.75)))
    under = art.Image.new("RGBA", mask.size, (3, 3, 4, 0))
    under.putalpha(dark.point(lambda v: round(v * 0.9)))
    return art.Image.alpha_composite(under, out)


RIM = 0.8


def rim(width=76.9, k=14.0):
    """The dark line round the raised mark, where it meets the plastic; RIM mm wider than the mark all round."""
    from PIL import ImageFilter

    pic = sinclair_pic(width, (0, 0, 0), k).getchannel("A")
    e = round(RIM * k)
    m = art.Image.new("L", (pic.width + 2 * e, pic.height + 2 * e), 0)
    m.paste(pic, (e, e))
    fat = m.filter(ImageFilter.MaxFilter(2 * round(0.28 * k) + 1)).filter(ImageFilter.GaussianBlur(0.1 * k))
    out = art.Image.new("RGBA", m.size, (2, 2, 3, 0))
    out.putalpha(fat.point(lambda v: round(min(255, v * 1.3))))
    return out


UNDER = (36.0, 18.0)


def underside():
    k, c = 16.0, (0, 0, 0)

    def t(s, cap, a, b, low):
        return ink(s, "reg", cap, c, k, b - a)[0], a, low

    return embossed([(sinclair_pic(34.4, c, k), 0.4, 13.2), t("ZX81 Personal Computer", 2.0, 0.4, 34.5, 8.6), t("USE ONLY APPROVED AC ADAPTOR", 1.4, 0.4, 34.7, 5.9),
                     t("PATENT PENDING", 1.4, 7.6, 26.6, 3.2), t("MADE IN UK", 1.4, 9.8, 24.2, 0.4)], *UNDER, k)  # fmt: skip


RAMBACK = (49.0, 17.0)


def ram_back():
    k, c = 24.0, (0, 0, 0)
    made, _ = ink("MADE IN ENGLAND", "wide", 3.0, c, k, 46.4, True)
    frame = [(0.4, 0.3, 48.5, 0.5), (0.4, 7.2, 48.5, 7.4), (0.4, 0.3, 0.6, 7.4), (48.3, 0.3, 48.5, 7.4)]  # a low plate behind the words
    return embossed([(sinclair_pic(46.8, c, k), 0.9, 9.9), (made, 1.2, 2.6)], *RAMBACK, k, frame)


LABEL = (28.4, 22.0)


def psu_label():
    """Rating plate of the UK 700: red print on a dark sticker with a fine border."""
    k, (w, h) = 24.0, LABEL
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (24, 24, 26, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(8, 8, 9), width=round(0.25 * k))

    def put(s, cap, x, base, width, font="med"):
        pic, under = ink(s, font, cap, PSURED, k, width)
        im.paste(pic, (round(x * k), round((h - base + under) * k) - pic.height), pic)

    put("IN: 240v AC", 1.25, 1.1, 18.2, 10.4)
    put("50Hz.", 1.25, 19.4, 18.2, 4.8)
    put("OUT: 9v DC", 1.25, 1.1, 15.3, 10.0)
    put("AT 0·7A", 1.25, 18.8, 15.3, 6.4)
    put("DISCONNECT FROM MAINS", 1.25, 1.1, 12.4, 24.2)
    put("WHEN NOT IN USE.", 1.25, 1.1, 9.7, 16.4)
    put("FOR INDOOR USE ONLY.", 1.2, 1.1, 7.0, 19.6)
    put("UK 700", 2.0, 8.6, 2.6, 9.6, "bold")
    t = round(0.24 * k)
    pts = [((13.2 + 5.4 * i / 24) * k, (h - 18.9 - 0.9 * math.sin(2 * math.pi * i / 24)) * k) for i in range(25)]
    d.line(pts, fill=PSURED, width=t, joint="curve")
    d.line([(12.8 * k, (h - 16.3) * k), (18.4 * k, (h - 16.3) * k)], fill=PSURED, width=t)
    for i in range(3):
        d.line([((12.8 + 2.05 * i) * k, (h - 15.5) * k), ((14.3 + 2.05 * i) * k, (h - 15.5) * k)], fill=PSURED, width=t)
    for a, b, c, e in ((21.9, 5.0, 26.2, 9.3), (23.1, 6.2, 25.0, 8.1)):
        d.rectangle((a * k, (h - e) * k, c * k, (h - b) * k), outline=PSURED, width=t)
    return im


def fine_grain(a):
    """The kit's grain at half its size: the plastic of the ZX81 is finer than that."""
    os.makedirs(f"{a}/fine", exist_ok=True)
    for n in ("grain_n.png", "grain_r.png"):
        tile = art.Image.open(f"{a}/{n}")
        w, h = tile.size
        out = art.Image.new(tile.mode, (2 * w, 2 * h))
        for i in range(4):
            out.paste(tile, (i % 2 * w, i // 2 * h))
        out.resize((w, h), art.Image.LANCZOS).save(f"{a}/fine/{n}")


def artwork(a, tv, tvswatch):
    """All artwork; `tv` holds the television's pictures: name -> (picture, height in mm)."""
    film(f"{a}/zx81_film.png")
    fine_grain(a)
    k = 20.0
    pics = dict(tv)
    for s, cap, w in (("TV", 2.1, 3.9), ("EAR", 1.9, 5.6), ("MIC", 1.9, 5.2), ("9V DC", 1.9, 7.6)):
        pics["side " + s] = (ink(s, "med", cap, (206, 207, 204), k, w)[0], cap)
    pics["under"] = (underside(), UNDER[1])
    pics["rim"] = (rim(), 9.86 + 2 * RIM)
    pics["ramback"] = (ram_back(), RAMBACK[1])
    pics["psulabel"] = (psu_label(), LABEL[1])
    at = art.Atlas(2048, 2048)
    out = {"swatch": {}}
    for n, c in {**SWATCH, **tvswatch}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/zx81_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    out["sinclair"] = sinclair(76.9)
    out["sinclair_ram"] = sinclair(33.9)
    out["sinclair_psu"] = sinclair(48.6)
    out["zx81"] = outlines([("Z", 0.0, 6.7), ("X", 7.5, 14.6), ("8", 15.1, 21.6), ("I", 22.95, 24.5)], "bold", 8.15, thin=4)
    out["ram16"] = outlines(spread("ZX I6K RAM", "bold", 21.7), "bold", 2.75, 0.012, 100)  # the 1 is a plain bar, as on the case
    out["psutext"] = outlines(spread("ZX POWER SUPPLY", "med", 35.2), "med", 2.9, 0.012, 100)
    return out
