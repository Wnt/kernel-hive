"""Printed matter of the Acorn Archimedes 310, its keyboard and its RGB monitor (Pillow only; no photo is used).

Shapes were read off square-on views computed from the photographs named in arc310.sources.md; the
numbers below are millimetres on the machine unless a comment says otherwise.
"""

import math

import art
import ports

from machines import arc310_font as font

INK, TEAL, CREAM = (34, 33, 34), (28, 140, 146), (238, 232, 208)
LABEL = (224, 212, 148)
RED, YELLOW = (206, 62, 44), (240, 186, 40)
# plain small parts share the `plate` atlas and sample a flat patch each: fewer draws
SWATCH = {"black": "#19191b", "dark": "#101011", "void": "#050505", "socket": "#232326", "gold": "#b79a55", "cord": "#b9b6aa",
          "rubber": "#1d1d1f", "amber": "#6d4a1c", "keylamp": "#45383a", "white": "#e6e4dc", "mbutton": "#c3c0b4", "sheet": "#a9a89f",
          "grout": "#5d5850", "blackcord": "#1c1c1e", "tube": "#39413f", "tin": "#a8a8a4", "reset": "#8f8b80"}  # fmt: skip


def blank(w, h, k, bg=(0, 0, 0, 0)):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im)


def shrink(im, ss):
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


# --- the Archimedes mark -------------------------------------------------------

# "rchimedes": strokes in units of the x-height, slightly slanted humanist letters; x is given for each letter as printed
_a = font.arc
RCH = {
    "r": [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 0.62), *_a(0.42, 0.52, 0.42, 0.44, 165, 78, 8)]],
    "c": [_a(0.44, 0.5, 0.44, 0.5, 52, 308, 22)],
    "h": [[(0.0, 0.0), (0.0, 1.52)], [(0.0, 0.62), *_a(0.36, 0.62, 0.36, 0.36, 170, 0, 12), (0.72, 0.0)]],
    "i": [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 1.38), (0.0, 1.41)]],
    "m": [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 0.64), *_a(0.31, 0.66, 0.31, 0.32, 170, 0, 10), (0.62, 0.0)], [(0.62, 0.64), *_a(0.93, 0.66, 0.31, 0.32, 170, 0, 10), (1.24, 0.0)]],
    "e": [[(0.03, 0.5), (0.78, 0.55), *_a(0.4, 0.5, 0.4, 0.49, 6, 318, 22)]],
    "d": [font.ring(0.4, 0.49, 0.4, 0.48), [(0.8, 1.52), (0.8, 0.0)]],
    "s": [[*_a(0.3, 0.74, 0.27, 0.25, 35, 262, 14), *_a(0.28, 0.25, 0.3, 0.25, 82, -145, 14)]],
}  # fmt: skip
# left edge of every letter in mm from the left edge of the teal field (31.5 mm long, 9.0 high)
RUN = [("r", 0.75), ("c", 3.55), ("h", 6.65), ("i", 10.5), ("m", 11.95), ("e", 17.25), ("d", 20.9), ("e", 25.0), ("s", 27.85)]


def mark(k, field=TEAL, letters=CREAM, gap=LABEL):
    """The word with its A of a cut triangle: 39.8 x 9.0 mm."""
    ss = 4
    u = k * ss
    im, d = blank(39.8, 9.0, u, (*gap, 255))

    def poly(pts, ink):
        d.polygon([(x * u, y * u) for x, y in pts], fill=(*ink, 255))

    poly([(0, 0), (6.95, 0), (0, 8.9)], field)
    # right half of the A: red tip, then the yellow part with its rounded shoulder
    poly([(7.6, 1.2), (7.6, 4.3), (6.6, 3.95), (5.45, 3.95)], RED)
    poly([(0.9, 9.0), (4.75, 4.6), (5.5, 4.28), (6.4, 4.3), (7.1, 4.55), (7.6, 5.0), (7.6, 9.0)], YELLOW)
    d.rectangle((8.2 * u, 0, 39.8 * u, 9.0 * u), fill=(*field, 255))
    xh, base, slant = 3.5, 7.95, 0.05
    for c, x in RUN:
        lines = [[(a * xh * 0.93 + b * xh * slant, b * xh) for a, b in ln] for ln in RCH[c]]
        font.lay(d, u, lines, 8.2 + x + 0.25, base, 0.42, (*letters, 255))
    return shrink(im, ss)


def label(k):
    """Front label, 74.8 x 16.2 mm: the mark, 310 and the POWER lamp."""
    ss = 2
    im, d = blank(74.8, 16.2, k * ss, (*LABEL, 255))
    u = k * ss
    im.paste(mark(k * ss), (round(2.9 * u), round(2.2 * u)))
    ink = (76, 112, 118, 255)
    # 310: light slanted figures, 3.6 mm high, on the baseline of the word
    three = [[*_a(0.27, 0.77, 0.24, 0.23, 150, -88, 14), *_a(0.24, 0.27, 0.29, 0.27, 88, -140, 16)]]
    one, nought = [[(0, 0), (0, 1)]], [font.ring(0.3, 0.5, 0.3, 0.5)]
    for g, x in ((three, 45.6), (one, 48.9), (nought, 50.0)):
        lines = [[(a * 3.65 + b * 3.65 * 0.1, b * 3.65) for a, b in ln] for ln in g]
        font.lay(d, u, lines, x, 10.05, 0.42, ink)
    p = font.word("POWER", 1.62, 0.27, u, INK, 8.1, True, 0.3)
    im.alpha_composite(p, (round(64.2 * u), round(4.5 * u)))
    return shrink(im, ss)


def strip(k):
    """Label on the right-hand box of the keyboard, 110.6 x 16.2 mm: MOUSE, RESET and the mark."""
    im, d = blank(110.6, 16.2, k, (*LABEL, 255))
    for s, x in (("MOUSE", 8.9), ("RESET", 30.6)):
        p = pointer(s, k)
        im.alpha_composite(p, (round((x - 6) * k), round(3.4 * k)))
    im.paste(mark(k), (round(66.6 * k), round(3.4 * k)))
    return im


# --- rear ---------------------------------------------------------------------


def sticker(k):
    """Paper label over the unused network socket, 28.6 x 23.4 mm."""
    ss = 3
    u = k * ss
    im, d = blank(28.6, 23.4, u, (214, 205, 186, 255))
    f = art.font("Nimbus Roman:bold", 4.45 * u)
    for s, y, w in (("ECONET", 9.0, 16.6), ("NOT FITTED", 19.2, 24.6)):
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
        t = art.Image.new("L", (x1 - x0, y1 - y0), 0)
        art.ImageDraw.Draw(t).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
        t = t.resize((round(w * u), t.height), art.Image.LANCZOS)
        im.paste((*INK, 255), (round((14.3 - w / 2) * u), round(y * u) - t.height), t)
    return shrink(im, ss)


def gothic(s, cap, k, width=None, ink=(52, 52, 56), spec="URW Gothic"):
    """Printing on the power supply: a geometric sans with wide word spaces."""
    ss = 3
    px = 100 * cap * k * ss / -art.font(spec, 100).getbbox("H", anchor="ls")[1]
    f = art.font(spec, px)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    t = art.Image.new("L", (x1 - x0 + 2 * ss, y1 - y0 + 2 * ss), 0)
    art.ImageDraw.Draw(t).text((ss - x0, ss - y0), s, font=f, fill=255, anchor="ls")
    t = t.resize((round(width * k) if width else t.width // ss, t.height // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", t.size, (*ink, 0))
    out.putalpha(t)
    return out


def supply(k):
    """Print of the power supply face as seen from behind, 72 x 66 mm; the sockets and the switch cover their places."""
    im, d = blank(72, 66, k)

    def put(s, x, base, cap, w=None):
        p = gothic(s, cap, k, w)
        drop = round(0.25 * cap * k) if any(c in s for c in ",;") else 0
        im.alpha_composite(p, (round(x * k), round(base * k) - p.height + drop))

    put("UNSWITCHED O/P  220-240V~", 0.6, 2.4, 1.75, 38)
    put("50Hz  0.5A", 23.4, 4.8, 1.75, 12.6)
    put("O", 53.0, 3.2, 2.0)
    put("I", 54.0, 30.4, 2.6)
    put("WARNING:", 41.2, 36.0, 2.5, 15.6)
    put("THIS APPARATUS", 41.2, 39.1, 1.9, 19.2)
    put("MUST BE EARTHED", 41.2, 42.6, 1.9, 22)
    put("MANUFACTURED FOR", 41.2, 49.6, 1.8, 23.6)
    put("ACORN COMPUTERS", 41.2, 53.0, 1.8, 22)
    put("LTD.", 41.2, 56.7, 1.8, 4.6)
    put("I/P 220-240V~", 0.6, 60.6, 1.9, 21.2)
    put("50Hz  0.9A", 23.8, 60.2, 1.9, 13.4)
    return im


SUPPLY = {"s_top": (0, 0, 40, 6), "s_switch": (50, 0, 58, 32), "s_warn": (40, 32, 66, 58), "s_foot": (0, 57, 40, 62)}


def cross(k):
    """Recess of a cross-head screw."""
    im, d = blank(4, 4, k * 4)
    u = k * 4
    for a, b in ((0.48, 1.9), (1.9, 0.48)):
        d.rounded_rectangle(((2 - a) * u, (2 - b) * u, (2 + a) * u, (2 + b) * u), radius=0.3 * u, fill=(16, 15, 15, 255))
    return shrink(im, 4)


# --- keyboard -------------------------------------------------------------------


def bbc_plate(k):
    """Name plate in front of the keypad, 75.5 x 19.8 mm: two lines and the owl."""
    ss = 3
    u = k * ss
    im, d = blank(75.5, 19.8, u, (*LABEL, 255))
    ink = (40, 30, 22)
    a = font.word("BRITISH BROADCASTING CORPORATION", 2.2, 0.34, u, ink, 51.0, True, 0.36)
    b = font.word("MICROCOMPUTER SYSTEM", 3.0, 0.56, u, ink, 51.0, True, 0.42)
    im.alpha_composite(a, (round(3.4 * u), round(4.0 * u)))
    im.alpha_composite(b, (round(3.2 * u), round(11.0 * u)))
    step, dot = 0.62, 0.92
    for j, row in enumerate(OWL):
        for i in row:
            x, y = 58.6 + i * step, 3.2 + j * step
            d.ellipse((x * u, y * u, (x + dot) * u, (y + dot) * u), fill=(*ink, 255))
    return shrink(im, ss)


# the owl of the BBC Micro: dots per half row, columns in half steps 0..16 (as on the bbc model)
OWL = [
    (0, 2, 4, 6, 8, 10, 12, 14, 16), (1, 7, 9, 15), (0, 4, 8, 12, 16), (3, 5, 11, 13), (0, 4, 12, 16),
    (1, 7, 9, 15), (0, 2, 8, 14, 16), (1, 3, 13), (0, 2, 4, 6, 8, 10, 12, 16), (1, 3, 5, 7), (0, 2, 4, 6, 8, 16),
    (1, 3, 5, 7), (2, 4, 6, 8, 16), (3, 5, 7, 9), (4, 6, 8, 10, 16), (5, 7, 9, 11), (6, 8, 10, 12, 16),
    (7, 11, 13), (6, 10, 14, 16), (1, 3, 5, 7, 9, 11, 15), (16,),
]  # fmt: skip


def pointer(s, k):
    """MOUSE or RESET with its triangle, 12 x 6 mm, on the right-hand box of the keyboard."""
    ss = 3
    u = k * ss
    im, d = blank(12, 6, u)
    d.polygon([(4.2 * u, 2.5 * u), (6 * u, 0.3 * u), (7.8 * u, 2.5 * u)], fill=(*INK, 255))
    p = font.word(s, 1.9, 0.3, u, INK, 10.2, True, 0.3)
    im.alpha_composite(p, ((im.width - p.width) // 2, round(3.0 * u)))
    return shrink(im, ss)


def legend(s, w, h):
    """keytop items of one key. `s`: one sign, two signs (shifted first), or a word drawn small."""

    def item(text, size, x, base, wd):
        wd = 0.8 if text in ",.:;'`\"" else wd  # points and commas are printed as fat dots

        def draw(d, _x, _y, k, ink):
            font.lay(d, k, font.strokes(text, size)[1], x, base, wd, ink)

        return ("fn", 0, 0, 1, draw)

    def lines(paths, wd=0.42):
        def draw(d, _x, _y, k, ink):
            font.lay(d, k, paths, 0, 0, wd, ink)

        return ("fn", 0, 0, 1, draw)

    if not s:
        return []
    if s[:2] == "a:":  # arrow, centred
        way, cx, cy = s[2:], w / 2, 5.6
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, 1), "d": (0, -1), "b": (-1, 0)}[way]
        p = [[(cx - 2.2 * dx, -cy - 2.2 * dy), (cx + 1.8 * dx, -cy + 1.8 * dy)]]
        head = [(cx + 2.4 * dx, -cy + 2.4 * dy), *((cx + 0.8 * dx + q * dy, -cy + 0.8 * dy + q * dx) for q in (-0.9, 0.9))]
        p += [[head[0], head[1], head[2], head[0]], [head[0], (cx + 0.9 * dx, -cy + 0.9 * dy)]]
        if way == "b":
            p.append([(cx + 2.4, -cy - 1.1), (cx + 2.4, -cy + 1.1)])
        return [lines(p, 0.5)]
    if len(s) == 1:
        return [item(s, 3.7, 1.7, 5.1, 0.54)]
    if len(s) == 2 and s[0] != "F":
        return [item(s[0], 2.9, 1.8, 4.2, 0.5), item(s[1], 3.1, 1.8, 8.9, 0.52)]
    size, out = 2.15, []
    s = s.lstrip("*")  # the keys with a lamp
    if s == "Tab":
        out += [item("Tab", size, 1.5, 6.4, 0.34)]
        for y, d in ((-3.4, -1), (-7.4, 1)):
            x0, x1 = 9.2, 13.6
            a, b = (x1, x0) if d < 0 else (x0, x1)
            out.append(lines([[(a, y), (b, y)], [(b, y - 1), (b, y + 1)], [(b - 0.4 * d, y), (b - 1.6 * d, y - 0.6), (b - 1.6 * d, y + 0.6), (b - 0.4 * d, y)]], 0.36))
        return out
    x = 1.5
    if s == "Shift":
        x = 4.6
        o = [(2.9, -3.6), (1.5, -5.2), (2.3, -5.2), (2.3, -6.7), (3.5, -6.7), (3.5, -5.2), (4.3, -5.2), (2.9, -3.6)]
        out.append(lines([o], 0.34))
    if s == "Return":
        x = 5.6
        out.append(lines([[(1.7, -5.6), (4.8, -5.6), (4.8, -4.4)], [(1.7, -5.6), (3.0, -5.0), (3.0, -6.2), (1.7, -5.6)]], 0.4))
    rows = s.split("\n")
    base = 6.4 if len(rows) == 1 else 5.0
    if s == "Enter":
        base, x = h / 2 + 1, 2.4
    fit = min(1.0, (w - x - 0.7) / max(font.strokes(r, size)[0] for r in rows))
    for i, r in enumerate(rows):
        out.append(item(r, size * fit, x, base + 3.4 * i, 0.38))
    return out


# --- monitor --------------------------------------------------------------------


def fit(s, spec, cap, w, u, ink):
    """One word of cap height `cap` set to a printed width `w`, both mm."""
    f = art.font(spec, 100 * cap * u / -art.font(spec, 100).getbbox("H", anchor="ls")[1])
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    t = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(t).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
    t = t.resize((round(w * u), t.height), art.Image.LANCZOS)
    out = art.Image.new("RGBA", t.size, (*ink, 0))
    out.putalpha(t)
    return out


def acorn_logo(d, u, x0, y0, width, ink, green, bg):
    """The Acorn word and mark, outlines traced point by point from the large print on brochure APP147 p. 1.
    Traced on a 1594 x 550 unit field (x 42..1636, y 40..590); `width` is its width in mm."""
    s = width / 1594 * u

    def t(pts):
        return [(x0 * u + (x - 42) * s, y0 * u + (y - 40) * s) for x, y in pts]

    def poly(*pts, c=ink):
        d.polygon(t(pts), fill=(*c, 255))

    def oval(cx, cy, rx, ry, c=ink):
        d.ellipse([q for p in t([(cx - rx, cy - ry), (cx + rx, cy + ry)]) for q in p], fill=(*c, 255))

    def foot(a, b, y=478):
        poly((a, y - 5), (b, y - 5), (b, y + 5), (a, y + 5))

    # A
    poly((213, 72), (360, 466), (390, 479), (390, 488), (238, 488), (238, 479), (288, 468), (188, 180), (200, 110))
    poly((213, 72), (80, 474), (98, 474), (205, 150))
    foot(42, 148, 483)
    poly((126, 342), (250, 342), (255, 357), (122, 357))
    # c
    oval(478, 365, 116, 127)
    oval(505, 365, 82, 118, bg)
    poly((512, 285), (610, 285), (610, 408), (512, 408), c=bg)
    oval(533, 300, 31, 30)
    # o
    oval(696, 365, 115, 127)
    oval(696, 365, 58, 118, bg)
    # r
    poly((808, 243), (892, 238), (892, 478), (848, 478), (848, 253), (808, 250))
    foot(806, 936)
    poly((890, 350), (890, 300), (912, 264), (938, 242), (966, 235), (970, 250), (945, 258), (920, 288), (904, 322))
    oval(965, 268, 31, 33)
    # n
    poly((1010, 243), (1090, 238), (1090, 478), (1040, 478), (1040, 253), (1010, 250))
    foot(1005, 1122)
    poly((1088, 308), (1110, 268), (1140, 245), (1172, 237), (1210, 243), (1234, 262), (1243, 295), (1243, 478), (1188, 478),
         (1188, 300), (1182, 272), (1165, 257), (1140, 260), (1115, 282), (1097, 322), (1088, 350))  # fmt: skip
    foot(1155, 1275)
    # the acorn: tall dome, white line, cup, stalk and the slanting twig
    arc = [math.radians(q) for q in range(0, 181, 6)]
    poly(*((1454 + 152 * math.cos(q), 310 - 270 * math.sin(q)) for q in arc), c=green)
    poly(*((1454 + 161 * math.cos(q), 338 + 144 * math.sin(q)) for q in arc), c=green)
    poly((1440, 476), (1470, 476), (1464, 520), (1444, 512), c=green)
    poly((1284, 465), (1292, 462), (1636, 570), (1610, 590), (1440, 520), (1284, 475), c=green)


def mouse_socket(k):
    """Nine-way mini-DIN of the keyboard's rear, 12 x 12 mm of black plastic: rows of 3, 4 and 2, key on top."""
    sq = [(-2.5, 1.27), (-0.5, 1.27), (2.5, 1.27), (-2.7, -0.55), (-0.8, -0.55), (1.05, -0.55), (2.9, -0.55), (-0.75, -2.4), (1.2, -2.4)]
    im = ports.face_art(12, 12, slots=[(x, z, 1.1, 1.1, (6, 6, 7)) for x, z in sq] + [(0.1, 4.0, 1.0, 1.5, (6, 6, 7))], bg=(58, 59, 62))
    d = art.ImageDraw.Draw(im)
    q = im.width / 12
    d.ellipse((0.95 * q, 0.95 * q, 11.05 * q, 11.05 * q), outline=(150, 151, 154), width=round(0.22 * q))
    return im.resize((12 * k, 12 * k), art.Image.LANCZOS)


def badge(k):
    """Silver Acorn plate on the monitor, 37 x 10.6 mm."""
    ss = 3
    u = k * ss
    im, d = blank(37, 10.6, u, (206, 207, 202, 255))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(150, 150, 146, 255), width=round(0.25 * u))
    acorn_logo(d, u, 7.0, 1.5, 21.8, (12, 13, 15), (24, 158, 84), (206, 207, 202))
    return shrink(im, ss)


def power_sign(k):
    im, d = blank(6, 6, k * 4)
    u = k * 4
    d.ellipse((0.9 * u, 0.9 * u, 5.1 * u, 5.1 * u), outline=(*INK, 105), width=round(0.42 * u))
    d.line([(3 * u, 1.9 * u), (3 * u, 4.1 * u)], fill=(*INK, 105), width=round(0.42 * u))
    return shrink(im, 4)


def rocker(k):
    """O and I on the mains switch, 23 x 20.5 mm."""
    ss = 3
    im, d = blank(23, 20.5, k * ss)
    u = k * ss
    d.ellipse((10.9 * u, 5.7 * u, 14.1 * u, 8.9 * u), outline=(226, 226, 222, 255), width=round(0.5 * u))
    d.line([(13.2 * u, 13.4 * u), (13.9 * u, 16.6 * u)], fill=(236, 236, 232, 255), width=round(0.75 * u))
    return shrink(im, ss)


def scart(k):
    """Contacts of the EURO CONNECTOR, 46 x 12 mm, twenty slots in two rows."""
    slots = [(-19 + 3.81 * i + (1.9 if r else 0), z, 0.8, 3.6, (4, 4, 5)) for r, z in enumerate((2.8, -2.8)) for i in range(10)]
    return ports.face_art(46, 12, slots=slots).resize((552, 144))


def artwork(a):
    from machines import arc310_kbd as kbd

    out, plates, inks = {}, [], []

    def put(where, name, pic):
        where.append((name, pic.convert("RGBA")))

    put(plates, "label", label(15))
    put(plates, "strip", strip(13))
    put(plates, "sticker", sticker(12))
    put(plates, "bbc", bbc_plate(14))
    put(plates, "badge", badge(16))
    for n, pins in (("de9f", 9), ("db25f", 25)):
        w, h, _ = ports.DSUB[pins]
        put(plates, n, ports.face_art(w + 0.4, h + 0.4, [(-x, z, r) for x, z, r in ports.rows(pins)], bg=(20, 20, 22)))
    put(plates, "minidin", mouse_socket(20))
    put(plates, "scart", scart(20))
    din = [(5.0 * math.cos(math.radians(t)) * 0.8, 5.0 * math.sin(math.radians(t)) * 0.8, 0.75) for t in (0, 45, 90, 135, 180, 225, 315)]
    put(plates, "din", ports.face_art(13, 13, din))
    k = 16
    for n, s, w, cap in (("t_head", "HEADPHONES", 24.4, 2.75), ("t_mono", "MONO VIDEO", 23.6, 2.75), ("t_rgb", "ANALOGUE RGB", 28.3, 2.75),
                         ("t_rs", "RS423", 9.3, 2.65), ("t_par", "PARALLEL PRINTER", 34.4, 2.75)):  # fmt: skip
        put(inks, n, font.word(s, cap, 0.42, k, INK, w, True, 0.3))
    ohm = font.word("32", 2.6, 0.4, k, INK, 3.4, True)
    om = gothic("Ω", 2.6, k, 2.5, INK, "Nimbus Roman:bold")
    im = art.Image.new("RGBA", (ohm.width + om.width + k, max(ohm.height, om.height)), (*INK, 0))
    im.alpha_composite(ohm, (0, im.height - ohm.height))
    im.alpha_composite(om, (ohm.width + k, im.height - om.height))
    put(inks, "t_ohm", im)
    whole = supply(14)
    for n, (x0, y0, x1, y1) in SUPPLY.items():
        put(inks, n, whole.crop(tuple(round(q * 14) for q in (x0, y0, x1, y1))))
    put(inks, "cross", cross(24))
    put(inks, "rocker", rocker(12))
    put(inks, "rgbmon", fit("RGB Colour Monitor", "C059", 5.0, 64, 14, (124, 126, 131)))
    put(inks, "power", power_sign(18))
    for n, s in (("m_audio", "AUDIO IN"), ("m_ttl", "TTL.RGB"), ("m_euro", "EURO CONNECTOR"), ("m_vh", "V.HEIGHT"), ("m_vc", "V.CENTERING"), ("m_hw", "H.WIDTH"), ("m_hc", "H.CENTERING"), ("m_bright", "BRIGHTNESS"), ("m_contrast", "CONTRAST"), ("m_volume", "VOLUME"), ("m_green", "GREEN")):
        put(inks, n, gothic(s, 2.2, 14, None, INK, "Nimbus Sans"))
    for s in ("Pause", "End", "Action"):
        put(inks, "f_" + s, font.word(s, 2.15, 0.34, 16, INK))
    for pics, size, bg, file in ((plates, (2048, 1024), (120, 118, 110, 255), "plates"), (inks, (2048, 1024), (0, 0, 0, 0), "decals")):
        at = art.Atlas(*size, bg=bg, pad=6)
        if file == "plates":
            out["swatch"] = {}
            for n, c in SWATCH.items():
                r = at.add(art.Image.new("RGB", (18, 18), c))
                out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
        for name, pic in sorted(pics, key=lambda p: -p[1].height):
            out[name] = (at.add(pic), pic.width / pic.height)
        im = at.im
        (im.convert("RGB") if file == "plates" else im).save(f"{a}/arc_{file}.png")

    import keyboard as kb

    out["keys"] = kb.legends(kbd.keys(), f"{a}/arc_keys.png", (30, 29, 30), "Nimbus Sans", kbd.TOP, 8.0, (2048, 1024))
    return out
