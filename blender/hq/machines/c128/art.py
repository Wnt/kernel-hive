"""Printed and moulded lettering of the Commodore 128 set: badges, labels, key legends (Pillow only).

Word marks use Michroma squeezed to the measured width (c64_art.word), key tops the stroke
alphabet of font.py, the grey front legends Helvetica Bold (Lato when it is missing).
"""

import math
import os

import art
from machines.c64.art import chicken, face, plate, word
from machines.c128 import font as sf
from machines.c128.symbols import GFX, symbol

CASE = "#cbc6ba"
LIGHT, DARK = (209, 205, 194), (146, 142, 135)
INK, GREY = (50, 48, 46), (90, 96, 98)
BADGE, WHITE = (160, 154, 146), (240, 239, 233)
PPM = 10.5
SWATCH = {"black": "#1c1c1d", "dark": "#1b1918", "void": "#070707", "socket": "#5a5a5d", "groove": "#a19b8d", "seam": "#5c574d", "steelgrey": "#8d8d8b",
          "pcb": "#26402f", "gold": "#c0aa70", "cable": "#c3beb2", "reset": "#8f8f8b", "taupe": "#a39d92", "ledoff": "#3d423f", "ledgreen": "#6d7f76",
          "ledred": "#47403d", "ledmon": "#5e2b28", "bezel": "#8d887e", "bezelin": "#6f6a62", "foot": "#bcb5a6", "grey": "#77746d", "red": "#a01d18", "yellow": "#c9a52c", "white": "#d8d6cf",
          "tin": "#a9aaa8", "gap": "#3b3833"}  # fmt: skip


def helv(px, bold=True):
    for path, i in (("/System/Library/Fonts/Helvetica.ttc", 1 if bold else 0),):
        if os.path.exists(path):
            return art.ImageFont.truetype(path, round(px), index=i)
    return art.font("Lato:bold" if bold else "Lato:medium", px)


# --- keys --------------------------------------------------------------------


def _face(w, h, bg, draw):
    ss = 3
    k = PPM * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    draw(art.ImageDraw.Draw(im), k)
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def arrow(d, k, x, y, ln, way, st=0.42):
    """Thin arrow with an open head, middle at (x, y)."""
    ux, uy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
    a, b = (x - ux * ln / 2, y - uy * ln / 2), (x + ux * ln / 2, y + uy * ln / 2)
    w = round(st * k)
    d.line([(a[0] * k, a[1] * k), (b[0] * k, b[1] * k)], fill=INK, width=w)
    q = min(1.7, ln * 0.34)
    for s in (-1, 1):
        d.line([(b[0] * k, b[1] * k), ((b[0] - ux * q * 1.15 - uy * s * q * 0.62) * k, (b[1] - uy * q * 1.15 + ux * s * q * 0.62) * k)], fill=INK, width=w)


def top_art(key, w, h):
    s, bg = key["top"], LIGHT if key["tone"] == "light" else DARK
    x0 = 1.3

    def draw(d, k):
        def put(x, y, t, size, st=0.17, gap=0.2):
            return sf.text(d, x * k, (y + size * 0.05) * k, t, size * 1.07 * k, INK, st, gap)

        if s == "C=":
            chicken(d, 1.2 * k, 1.0 * k, 3.6 * k, INK)
        elif s == "^larr":
            arrow(d, k, 4.2, 2.9, 5.6, "l", 0.5)
        elif s == "^uarr":
            arrow(d, k, 3.0, 4.0, 5.2, "u", 0.5)
        elif s[0] == "^":
            arrow(d, k, 6.0, 5.4, 6.4, s[1], 0.6)
        elif s.startswith("CRSR"):
            size = 2.25
            n = sf.width("CRSR", size * 1.07, 0.2)
            cx = w / 2  # word and both arrows share the middle of the cap
            put(cx - n / 2, 6.1, "CRSR", size, 0.175)
            if s[-1] == "v":
                arrow(d, k, cx, 2.1, 2.9, "u")
                arrow(d, k, cx, 8.4, 2.9, "d")
            else:
                arrow(d, k, cx, 2.2, 4.9, "l")
                arrow(d, k, cx, 7.9, 4.9, "r")
        elif s == "ENTER|":  # upright letters under each other
            for i, c in enumerate("ENTER"):
                put(1.9, 3.6 + i * 2.95, c, 2.2, 0.175)
        elif "\n" in s:
            a, b = s.split("\n")
            if len(a) == 1:
                put(x0 + 0.5, 3.8, a, 3.2)
                put(x0 + 0.5, 8.6, b, 3.4)
            else:
                size = 2.25 if max(len(a), len(b)) < 6 else 1.9
                put(x0, 3.2, a, size, 0.175, 0.15)
                put(x0, 6.3, b, size, 0.175, 0.15)
        elif s == ".":
            d.ellipse((3.7 * k, 3.9 * k, 5.7 * k, 5.9 * k), fill=INK)
        elif len(s) == 1:
            put(x0 + (1.5 if s in "+-" else 0.3), 5.3, s, 4.2)
            if s == "0" and key["front"]:  # the zero of the number row is slashed
                d.line((2.0 * k, 5.2 * k, 3.9 * k, 1.2 * k), fill=INK, width=round(0.5 * k))
        elif s[0] == "F":
            put(x0, 4.4, s, 3.2, 0.175, 0.04 if s == "F1" else 0.14)
        else:
            put(x0, 3.3, s, 2.25, 0.175, 0.15)

    return _face(w, h, bg, draw)


def front_art(key, w, h):
    s, bg = key["front"], LIGHT if key["tone"] == "light" else DARK

    def draw(d, k):
        x0 = 3.7
        if s in GFX:
            b, gap = 3.3, 0.9
            for i, n in enumerate(GFX[s].split()):
                symbol(d, (x0 + i * (b + gap)) * k, 2.4 * k, b * k, n, GREY, bg, round(0.31 * k))
        elif s == "π":
            sf.text(d, x0 * k, 6.2 * k, s, 3.4 * k, GREY, 0.17)
        elif s[0] == "F":
            sf.text(d, x0 * k, 5.6 * k, s, 3.1 * k, INK, 0.16)
        else:
            for i, t in enumerate(s.split("\n")):
                d.text(((x0 + 0.1) * k, (3.5 + i * 2.8) * k), t, font=helv(3.1 * k), fill=GREY, anchor="ls")

    return _face(w, h, bg, draw)


# raised words and their widths in mm, from the brochure's side and rear views
RAISED = {"CONTROL PORT 1": 27.7, "CONTROL PORT 2": 27.7, "RESET": 11.4, "ON": 3.4, "OFF": 4.9, "POWER": 12.7, "I": None, "O": None, "EXPANSION PORT": 32.0,
          "CASSETTE": 19.2, "SERIAL": 12.8, "VIDEO": 10.8, "L-H": 7.1, "RF": 3.9, "RGBI": 8.9, "USER PORT": 20.7}  # fmt: skip


# --- lettering ---------------------------------------------------------------


def boss(s, h, wide=None, k=16, dark=(104, 98, 87), light=(243, 240, 231), fat=0.03):
    """Letters raised in the plastic: lit from above, a shade below and to the right."""
    f = face("Michroma.ttf", h * 1.36 * k)
    st = max(1, round(h * k * fat))
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=st)
    o = round(0.2 * k)
    size = (x1 - x0 + 4 * o, y1 - y0 + 4 * o)
    mask = art.Image.new("L", size, 0)
    art.ImageDraw.Draw(mask).text((2 * o - x0, 2 * o - y0), s, font=f, fill=255, stroke_width=st, stroke_fill=255)
    if wide:
        mask = mask.resize((round(wide * k) + 4 * o, mask.height), art.Image.LANCZOS)
    return _emboss(mask, k, None, dark, light)


def _emboss(mask, k, wide=None, dark=(104, 98, 87), light=(243, 240, 231)):
    o = round(0.2 * k)
    if wide:
        box = mask.getbbox()
        mask = mask.crop(box).resize((round(wide * k), box[3] - box[1]), art.Image.LANCZOS)
        im = art.Image.new("L", (mask.width + 4 * o, mask.height + 4 * o), 0)
        im.paste(mask, (2 * o, 2 * o))
        mask = im
    im = art.Image.new("RGBA", mask.size, (*dark, 0))
    chop = art.ImageChops if hasattr(art, "ImageChops") else __import__("PIL.ImageChops", fromlist=["x"])
    sh, hi = chop.offset(mask, o, o), chop.offset(mask, -o, -o)
    alpha = chop.lighter(sh, hi).point(lambda v: int(v * 0.95))
    alpha = chop.subtract(alpha, chop.darker(mask, mask).point(lambda v: int(v * 0.8)))
    col = art.Image.composite(art.Image.new("RGB", mask.size, light), art.Image.new("RGB", mask.size, dark), hi)
    im = col.convert("RGBA")
    im.putalpha(alpha)
    return im


def raised(s, h, wide):
    """boss() in the plain round sans of the computer's own words: letters keep their shape, the gaps give the width."""
    k, st = 16, 0.15
    gap = 0.24 if not wide or len(s) < 2 else (wide / h - sf.width(s, 1.0, 0)) / (len(s) - 1)
    full = round((sf.width(s, h, max(gap, 0.08)) + 0.2) * k)
    mask = art.Image.new("L", (full + 14, round(h * 1.1 * k) + 12), 0)
    sf.text(art.ImageDraw.Draw(mask), 6, round(h * k) + 6, s, h * k, 255, st, max(gap, 0.08))
    return _emboss(mask, k, (wide or full / k))


def badge128():
    """commodore 128 / PERSONAL COMPUTER, 77.3 x 11.8 mm."""
    im, d, k = plate(77.3, 11.8, BADGE)
    word(d, 8.6 * k, 4.5 * k, 41.5 * k, "commodore", WHITE, 4.5 * k, 0.045)
    word(d, 53.6 * k, 4.5 * k, 14.4 * k, "128", WHITE, 4.9 * k, 0.055)
    word(d, 8.4 * k, 8.9 * k, 59.8 * k, "PERSONAL  COMPUTER", WHITE, 2.9 * k, 0.0)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def _done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def label128():
    """Rating label under the case, 50 x 50 mm; the serial number stays blank."""
    im, d, k = plate(50, 50, (186, 186, 188), 14)
    ink = (38, 36, 40)

    def line(y):
        d.line((0.8 * k, y * k, 49.2 * k, y * k), fill=ink, width=round(0.22 * k))

    def t(x, y, s, size, w=None, bold=False):
        f = helv(size * k, bold)
        q = art.Image.new("L", (round(d.textlength(s, font=f)) + 4, round(size * k * 1.4)), 0)
        art.ImageDraw.Draw(q).text((2, size * k), s, font=f, fill=255, anchor="ls")
        if w:
            q = q.resize((round(w * k), q.height), art.Image.LANCZOS)
        im.paste(ink, (round(x * k), round((y - size) * k)), q)

    chicken(d, 5.2 * k, 0.9 * k, 5.2 * k, ink)
    word(d, 12.6 * k, 3.3 * k, 31.5 * k, "commodore", ink, 4.4 * k, 0.05)
    for y in (6.8, 10.6, 14.9, 18.7, 28.4, 45.4):
        line(y)
    t(1.2, 10.1, "MODEL NO.  C128", 3.7, 28.4)
    t(1.2, 14.1, "SERIAL NO.", 3.7, 18.8)
    t(1.2, 18.2, "MFG. DATE", 3.7, 18.4)
    for i, s in enumerate(("ATTEMPTED REPAIR BY", "UNAUTHORIZED PERSONS", "VOIDS WARRANTY")):
        t((11.4, 10.0, 14.6)[i], 22.0 + i * 2.8, s, 2.8, (28, 31, 22)[i])
    rows = ("THIS DEVICE COMPLIES WITH FCC RULE PART 15.", "OPERATION IS SUBJECT TO THE FOLLOWING TWO", "CONDITIONS: (1)THIS DEVICE MAY NOT CAUSE", "HARMFUL INTERFERENCE AND (2)THIS DEVICE",
            "MUST ACCEPT ANY INTERFERENCE THAT MAY BE", "RECEIVED INCLUDING INTERFERENCE THAT MAY", "CAUSE UNDESIRED OPERATION.")  # fmt: skip
    for i, s in enumerate(rows):
        t(1.2, 31.2 + i * 2.2, s, 2.2, 47.4 if i < 6 else 28)
    t(2.4, 48.9, "FCC ID: BR98YV C128", 3.0, 26)
    t(38.2, 48.7, "310418-01", 2.1, 10.2)
    d.ellipse((2.6 * k, 19.3 * k, 7.8 * k, 24.5 * k), outline=ink, width=round(0.3 * k))
    t(3.8, 22.2, "U", 2.6, bold=True)
    t(5.2, 23.4, "L", 2.6, bold=True)
    t(1.2, 26.1, "EDP EQUIP", 1.4, 7.4)
    t(1.2, 27.7, "900 J LISTED", 1.4, 8.4)
    d.arc((42.2 * k, 19.8 * k, 47.8 * k, 25.4 * k), 40, 320, fill=ink, width=round(0.5 * k))
    t(43.6, 23.6, "SA", 2.6, 4.2, bold=True)
    t(48.0, 21.8, "®", 1.6)
    return _done(im)


def plate1571():
    """commodore 1571 / DISK DRIVE, 45.4 x 9.4 mm."""
    im, d, k = plate(45.4, 9.4, BADGE)
    word(d, 2.75 * k, 3.1 * k, 27.8 * k, "commodore", WHITE, 3.3 * k, 0.035)
    word(d, 32.2 * k, 3.1 * k, 10.5 * k, "157I", WHITE, 3.3 * k, 0.035)
    # thin letters set far apart: left edge and width of each, from the photo
    for x, w, c in ((2.9, 2.4, "D"), (7.95, 0.3, "I"), (10.8, 2.5, "S"), (15.5, 2.5, "K"), (23.1, 2.4, "D"), (27.7, 2.4, "R"), (32.55, 0.3, "I"), (34.6, 3.1, "V"), (40.3, 2.4, "E")):
        word(d, x * k, 6.75 * k, w * k, c, WHITE, 2.4 * k, 0.0)
    return _done(im)


def label1571():
    """Rating label under the drive, 52 x 52 mm, text and places as on the real one; the serial number stays blank."""
    im, d, k = plate(52, 52, (186, 186, 190), 15)
    ink = (38, 36, 40)

    def t(x0, x1, y, s, cap=1.4, bold=False):
        """One line of text from x0 to x1, baseline y, capitals `cap` high."""
        f = helv(cap / 0.72 * k, bold)
        q = art.Image.new("L", (round(d.textlength(s, font=f)), round(cap * 1.7 * k)), 0)
        art.ImageDraw.Draw(q).text((0, cap * 1.3 * k), s, font=f, fill=255, anchor="ls")
        q = q.resize((round((x1 - x0) * k), q.height), art.Image.LANCZOS)
        im.paste(ink, (round(x0 * k), round((y - cap * 1.3) * k)), q)

    word(d, 2.7 * k, 3.6 * k, 34.6 * k, "commodore", ink, 3.7 * k, 0.0)
    word(d, 38.4 * k, 3.6 * k, 9.9 * k, "1571", ink, 3.7 * k, 0.0)
    for y in (5.8, 9.8, 13.9, 26.3):
        d.line((1.9 * k, y * k, 50 * k, y * k), fill=ink, width=round(0.24 * k))
    rows = [
        (3.1, 9.4, 8.4, "Power"), (12.0, 20.6, 8.6, "117 V ~"), (29.1, 37.2, 8.8, "350 mA"), (43.0, 48.3, 8.9, "60Hz"),
        (2.9, 11.8, 12.6, "Serial No."), (2.6, 13.6, 16.2, "CAUTION"), (36.4, 49.6, 16.2, "ATTENTION"),
        (2.7, 49.5, 18.8, "Disconnect from power supply before servicing."), (2.7, 45.0, 20.9, "Deconnecter avant de passer aloperation"),
        (2.6, 25.0, 23.1, "dentretien. Attempted"), (27.3, 34.8, 23.1, "repairby"), (37.1, 49.8, 23.1, "unauthorized"), (2.6, 26.1, 25.3, "persons voids warranty."),
        (3.9, 45.0, 28.3, "Certified to comply with the limits for a"), (2.8, 42.6, 30.5, "Class B computing device pursuant to"),
        (2.8, 40.0, 32.6, "Subpart J of Part 15 of FCC Rules."), (2.8, 43.3, 34.8, "See instructions if interference to radio"), (2.8, 26.5, 37.0, "reception is suspected"),
        (5.8, 24.3, 40.0, "FCC ID: BR96V9 1571"), (5.8, 23.9, 44.7, "Made in Taiwan R.O.C."), (3.2, 14.4, 48.9, "354015-06"), (33.1, 51.2, 48.4, "Made in Taiwan R.O.C."),
        (37.6, 50.8, 38.9, "EDP EQUIPMENT"), (42.2, 46.4, 41.1, "46J3"), (42.2, 46.3, 43.2, "CET"), (41.8, 47.4, 45.3, "LISTED"),
    ]  # fmt: skip
    for x0, x1, y, s in rows:
        t(x0, x1, y, s)
    d.rectangle((2.7 * k, 37.7 * k, 27.4 * k, 46.0 * k), outline=ink, width=round(0.42 * k))
    word(d, 5.5 * k, 41.9 * k, 19.0 * k, "commodore", ink, 2.1 * k, 0.0)
    d.ellipse((29.9 * k, 37.8 * k, 37.4 * k, 45.3 * k), outline=ink, width=round(0.36 * k))
    t(31.5, 33.7, 42.3, "U", 3.4, True)
    t(33.9, 35.7, 43.8, "L", 3.4, True)
    t(31.8, 33.2, 44.4, "®", 1.2)
    return _done(im)


def shade1902():
    """The monitor's plinth from the shadow under the control strip (top) down to the desk."""
    im = art.Image.new("RGB", (16, 96))
    base = (201, 193, 174)
    for y in range(96):
        q = 0.5 + 0.26 * min(1.0, y / 60) ** 0.8
        art.ImageDraw.Draw(im).line((0, y, 15, y), fill=tuple(round(c * q) for c in base))
    return im


def emblem():
    """C= standing up in a sunk square, 11.6 mm."""
    im = art.Image.new("RGBA", (240, 240), (150, 144, 132, 0))
    d = art.ImageDraw.Draw(im)
    chicken(d, 21, 26, 184, (120, 114, 102, 190))
    chicken(d, 13, 18, 184, (240, 236, 226, 190))
    chicken(d, 17, 22, 184, (205, 200, 188, 255))
    return im.resize((180, 180), art.Image.LANCZOS)


def badge_mon():
    """commodore on the monitor's front, 43.5 x 9.3 mm."""
    im, d, k = plate(43.5, 9.3, (165, 160, 146))
    word(d, 4.6 * k, 4.6 * k, 34.0 * k, "commodore", (232, 230, 220), 4.4 * k, 0.03)
    return _done(im)


def ink(rows, w, h, color=INK, k=16, fat=0.065):
    """Printed lines straight on plastic: rows of (x, y middle, width, size, text)."""
    im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), (255, 255, 255))
    d = art.ImageDraw.Draw(im)
    for x, y, tw, size, s in rows:
        word(d, x * k * 2, y * k * 2, tw * k * 2, s, (0, 0, 0), size * k * 2, fat)
    g = im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("L")
    out = art.Image.new("RGBA", g.size, (*color, 0))
    out.putalpha(g.point(lambda v: 255 - v))
    return out


def label_mouse():
    """MODEL : 1351 / commodore / MADE IN HONG KONG in a thin round-cornered frame, 51 x 15 mm."""
    im, d, k = plate(51, 15, (206, 203, 193), 14)
    dark = (34, 33, 36)
    d.rounded_rectangle((2.2 * k, 2.2 * k, 48.6 * k, 12.8 * k), radius=1.6 * k, outline=dark, width=round(0.22 * k))
    f = helv(2.3 * k)
    for y, s, w in ((5.2, "MODEL : 1351", 20.4), (12.0, "MADE IN HONG KONG", 27.4)):
        n = d.textlength(s, font=f)
        gap = (w * k - n) / (len(s) - 1)
        x = (26 - w / 2) * k
        for c in s:
            d.text((x, y * k), c, font=f, fill=dark, anchor="ls")
            x += d.textlength(c, font=f) + gap
    chicken(d, 5.2 * k, 5.2 * k, 6.0 * k, dark)
    word(d, 13.0 * k, 7.9 * k, 32.4 * k, "commodore", dark, 3.7 * k, 0.05)
    return _done(im)


def mouse_cover():
    """Ball cover of the mouse seen from below, lead up, 54 x 48 mm: grooves and grips as light and shade.
    Middle of the ball at (27, 26)."""
    k = 24
    im = art.Image.new("RGBA", (54 * k, 48 * k), (96, 90, 80, 0))
    d = art.ImageDraw.Draw(im)
    dark, light = (92, 87, 77, 235), (236, 232, 222, 235)
    cx, cy = 27 * k, 26 * k

    def path(pts, w=0.28, c=dark):
        d.line([(cx + x * k, cy + y * k) for x, y in pts], fill=c, width=round(w * k), joint="curve")

    def arc(r, a, b, y=0.0):
        return [(r * math.cos(math.radians(t)), y + r * math.sin(math.radians(t))) for t in range(a, b + 1, 4)]

    for o, c in ((0.3, light), (0.0, dark)):
        path([(x + o, y + o) for x, y in [(-26, 16.4), *arc(26, 180, 360), (26, 16.4)]], 0.25, c)
    # recess below the cover, then the edge of the cover itself
    low = [(-19, 11), (-10.5, 11), *[(x, y) for x, y in reversed(arc(14.7, 48, 132, 0.4))], (10.5, 11), (19, 11), (19, 16.4), (11.6, 16.4), *arc(17.0, 48, 132, 3.0), (-11.6, 16.4), (-19, 16.4)]
    d.polygon([(cx + x * k, cy + y * k) for x, y in low], fill=(104, 98, 87, 150))
    path([(-19, 11), (-19, -1.6), (-17, -8), (-9.8, -16.6), (-3.4, -16.8), (-3.4, -16), (3.4, -16), (3.4, -16.8), (10.2, -16.6), (17, -8), (19, -1.6), (19, 11)], 0.34)
    for x0 in (-16.1, 9.4):
        d.rectangle((cx + x0 * k, cy - 7.2 * k, cx + (x0 + 6.4) * k, cy + 8.6 * k), fill=(120, 113, 101, 110), outline=dark, width=round(0.16 * k))
        for i in range(13):
            y = -6.6 + i * 0.95
            path([(x0 + 0.6, y), (x0 + 5.8, y)], 0.3, light)
            path([(x0 + 0.6, y + 0.35), (x0 + 5.8, y + 0.35)], 0.2, dark)
        path([(x0 + 0.7, 5.9), (x0 + 5.7, 5.9), (x0 + 3.2, 8.0), (x0 + 0.7, 5.9)], 0.3, light)
    d.ellipse((cx - 8.9 * k, cy - 8.9 * k, cx + 8.9 * k, cy + 8.9 * k), outline=light, width=round(0.35 * k))
    d.ellipse((cx - 8.2 * k, cy - 8.2 * k, cx + 8.2 * k, cy + 8.2 * k), fill=(0, 0, 0, 0))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


# --- atlas -------------------------------------------------------------------


def artwork(a, keys, top, front):
    out = {"swatch": {}}
    at = art.Atlas(2048, 2048, pad=5)

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("label128", label128())
    put("label1571", label1571())
    put("emblem", emblem())
    put("badge128", badge128())
    put("plate1571", plate1571())
    put("badgemon", badge_mon())
    put("model1902", ink([(1, 2.2, 31, 2.9, "VIDEO MONITOR"), (1, 6.4, 27.4, 2.9, "MODEL  1902A")], 33, 8.6))
    put("monpower", ink([(0.6, 1.4, 9.4, 2.0, "POWER")], 10.6, 2.8))
    for s in ("tint", "brightness", "contrast", "color", "sharpness", "volume", "rgb", "green"):  # behind the door of the 1902A
        put("c" + s, ink([(0.3, 1.1, 1.5 * len(s), 1.8, s)], 1.5 * len(s) + 0.6, 2.2, (40, 38, 36), fat=0.03))
    put("mouselabel", label_mouse())
    put("mousecover", mouse_cover())
    for s, w in RAISED.items():
        put("e" + s, raised(s, 2.3, w))
    put("kPOWER", raised("POWER", 2.6, 14.8))
    put("dPOWER", boss("POWER", 2.0, 12.8))
    put("dDRIVE", boss("DRIVE", 2.0, 11.9, fat=0.055))
    put("plinth", shade1902())
    for s in ("CVBS", "AUDIO", "1", "2", "VCR", "V-HEIGHT", "V-CENTRE", "H-CENTRE", "H-WIDTH"):
        put("m" + s, ink([(0.3, 1.2, 1.5 * len(s), 1.9, s)], 1.5 * len(s) + 0.6, 2.4, (40, 38, 36)))
    for t in ("1-on", "0-off"):
        put("w" + t, ink([(0.2, 1.4, 5.4, 2.3, t)], 5.8, 2.8, (226, 226, 220)))
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/c128_decals.png")

    ka = art.Atlas(2048, 2048, bg=(*LIGHT, 255), pad=4)
    blank = {}
    for t, c in (("light", LIGHT), ("dark", DARK)):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[t] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    fronts = [ka.add(front_art(k, *front(k))) if k["front"] else None for k in keys]
    order = sorted(range(len(keys)), key=lambda i: keys[i]["h"])  # the tall key last: a shelf is as high as its highest
    rects = {i: ka.add(top_art(keys[i], *top(keys[i]))) for i in order}
    tops = [rects[i] for i in range(len(keys))]
    out["keys"] = [{"top": t, "front": f, "blank": blank[k["tone"]]} for k, t, f in zip(keys, tops, fronts, strict=True)]
    ka.im.convert("RGB").save(f"{a}/c128_keys.png")
    out["capblank"] = blank["light"]
    return out
