"""Printed matter of the VT100, all drawn: badge, plates, stickers, raised words, key legends, grilles.
See vt100.sources.md for what each was traced from."""

import math

import art
import keyboard as kb
from machines import vt100_font as vf

try:
    from PIL import ImageChops, ImageFilter
except ImportError:  # inside Blender only the tables below are used
    ImageChops = ImageFilter = None

INK, WHITE, CAPBG = (26, 26, 26), (236, 234, 224), (37, 37, 39)
HELV = "Helvetica"
TOPCUT = (5.6, 5.4)


def canvas(w, h, ppm, bg=(0, 0, 0, 0)):
    return art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), bg)


def word(s, cap, ppm, color, spec=HELV, squeeze=1.0):
    """A line of type whose capitals are `cap` mm high."""
    return art.text(s, spec, cap * ppm / 0.715, color, 2, squeeze)


def put(im, pic, x, y, ppm, anchor="l"):
    """Paste with (x, y) mm at the left, centre or right middle of the picture."""
    px = x * ppm - {"l": 0, "c": pic.width / 2, "r": pic.width}[anchor]
    im.alpha_composite(pic, (max(0, round(px)), max(0, round(y * ppm - pic.height / 2))))


# --- the word mark --------------------------------------------------------------
# Traced from the PDP-11/70 cabinet plate; units of that picture: blocks 104 x 233, pitch 113.4.

BW, BH, PITCH = 104, 233, 113.4


def _arc(cx, cy, rx, ry, a, b, n=40):
    t = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
    return [(cx + rx * math.cos(q), cy - ry * math.sin(q)) for q in t]


S = 15.5  # pen; x from the block's left edge, y from its top
DOT_I = [("dot", (50, 69, 8.5, 9.5)), (S, [(51, 95), (51, 183)])]
LETTERS = [
    [(S, _arc(53, 139, 30, 38, 0, 360)), (S, [(82, 60), (82, 183)])],
    DOT_I,
    [(S, _arc(51, 136, 28, 35.5, 0, 360)), (S, [(79, 95), (79, 172), *_arc(50, 172, 29, 30, 0, -140)])],
    DOT_I,
    [(13.5, [(47, 60), (47, 162), *_arc(62, 162, 15, 14, 180, 270), (74, 176)]), (12, [(29, 100), (71, 100)])],
    [(14, _arc(46, 154, 20, 23, 0, 360)), (14, [*_arc(50, 124, 27, 24, 160, 0), (77, 183)]),
     (12, [(77, 131), (60, 134), (46, 131)])],
    [(S, [(52, 60), (52, 183)])],
]  # fmt: skip


def digital(h, block, ink):
    """The seven blocks, h px high."""
    ss, k = 3, h / BH
    w = round((6 * PITCH + BW) * k)
    im = art.Image.new("RGBA", (w * ss, h * ss), (*block, 0))
    d = art.ImageDraw.Draw(im)
    q = k * ss
    for i, strokes in enumerate(LETTERS):
        x = i * PITCH
        d.rounded_rectangle((x * q, 0, (x + BW) * q, h * ss - 1), 4 * q, fill=(*block, 255))
        for pen, pts in strokes:
            if pen == "dot":
                cx, cy, rx, ry = pts
                d.ellipse(((x + cx - rx) * q, (cy - ry) * q, (x + cx + rx) * q, (cy + ry) * q), fill=(*ink, 255))
            else:
                d.line([((x + a) * q, b * q) for a, b in pts], fill=(*ink, 255), width=round(pen * q), joint="curve")
    return im.resize((w, h), art.Image.LANCZOS)


def badge(ppm=20):
    """76 x 17 mm; the plate itself is geometry."""
    k = ppm * 3
    im = canvas(76, 17, k)
    d = art.ImageDraw.Draw(im)
    im.alpha_composite(digital(round(11 * k), (226, 229, 230), (18, 18, 18)), (round(5.0 * k), round(3.2 * k)))
    red, w = (186, 34, 26, 255), round(1.05 * k)
    b, t = 11.6, 4.9

    def ln(*p):
        d.line([(x * k, y * k) for x, y in p], fill=red, width=w, joint="curve")

    ln((45.0, t), (47.3, b - 0.3), (49.6, t))
    ln((50.9, t + 0.4), (55.5, t + 0.4))
    ln((53.2, t + 0.4), (53.2, b))
    ln((56.9, t + 1.5), (58.5, t + 0.2), (58.5, b))
    for cx in (62.8, 69.8):
        r = 3.45
        d.ellipse(((cx - r) * k, (8.25 - r) * k, (cx + r) * k, (8.25 + r) * k), outline=red, width=w)
    return im.resize((76 * ppm, 17 * ppm), art.Image.LANCZOS)


# --- plates and stickers ----------------------------------------------------------


def rating(ppm=15):
    """Two silver labels side by side; the serial number is left blank on purpose."""
    im = canvas(88, 16.5, ppm)
    d = art.ImageDraw.Draw(im)
    for x0, x1, dy in ((0, 56.5, 0), (56.7, 88, 0.2)):
        d.rounded_rectangle((x0 * ppm, dy * ppm, x1 * ppm - 1, (16.3 + dy) * ppm - 1), 0.8 * ppm, fill=(200, 201, 201, 255))
    im.alpha_composite(digital(round(5.3 * ppm), (24, 24, 24), (205, 206, 206)), (round(1.3 * ppm), round(1.4 * ppm)))
    for s, x, y, c, a in (("MODEL", 35.5, 2.7, 2.1, "c"), ("VT100 - AA", 35.8, 6.6, 2.1, "c"), ("115 VOLT", 23.8, 10.1, 1.75, "r"),
                          ("50/60 HZ", 23.8, 13.6, 1.75, "r"), ("PH", 32.6, 13.6, 1.75, "c"), ("3.0 AMP", 50.4, 10.1, 1.75, "r"),
                          ("WIRE", 50.4, 13.6, 1.75, "r"), ("SER. NO.", 72, 3.4, 1.8, "c")):  # fmt: skip
        put(im, word(s, c, ppm, INK), x, y, ppm, a)
    for x, y0, y1 in ((25.2, 9, 15.4), (36.3, 11.4, 15.4)):
        d.line((x * ppm, y0 * ppm, x * ppm, y1 * ppm), fill=(*INK, 255), width=round(0.32 * ppm))
    for s, x in (("3613210-01", 54.3), ("3613210-02", 85.6)):
        put(im, word(s, 1.25, ppm, INK).rotate(90, expand=True), x, 8.6, ppm, "c")
    return im


def raised(lines, cap, ppm=16, pitch=1.75, spec=HELV):
    """Moulded words: lit upper edge, shaded lower edge, no ink. Lines end flush right."""
    pics = [word(s, cap, ppm, (0, 0, 0), spec) for s in lines]
    w = max(p.width for p in pics) + 8
    step = round(cap * pitch * ppm)
    h = step * (len(pics) - 1) + max(p.height for p in pics) + 8
    m = art.Image.new("L", (w, h), 0)
    for i, p in enumerate(pics):
        m.paste(p.getchannel("A"), (w - 4 - p.width, 4 + i * step))
    o = max(1, round(0.16 * ppm))
    sh = ImageChops.subtract(ImageChops.offset(m, o, o), m).filter(ImageFilter.GaussianBlur(0.09 * ppm))
    hi = ImageChops.subtract(m, ImageChops.offset(m, o, o))
    out = art.Image.new("RGBA", (w, h), (92, 82, 62, 0))
    out.putalpha(sh.point(lambda v: round(v * 0.8)))
    top = art.Image.new("RGBA", (w, h), (246, 240, 220, 0))
    top.putalpha(hi.point(lambda v: round(v * 0.62)))
    out.alpha_composite(top)
    return out


def caution(ppm=16):
    im = canvas(33.4, 13.2, ppm, (38, 37, 36, 255))
    c = (208, 206, 198)
    rows = [("CAUTION:", 1.35), ("USE CORRECT", 1.15), ("VOLTAGE SETTING", 1.15), ("ATTENTION:", 1.35),
            ("UTILISER TENSION ET", 1.15), ("FUSIBLE APPROPRIES", 1.15)]  # fmt: skip
    for i, (s, h) in enumerate(rows):
        put(im, word(s, h, ppm, c, squeeze=0.93), 0.7, 1.3 + 2.1 * i, ppm)
    d = art.ImageDraw.Draw(im)
    cx, cy, r = 26.8, 4.9, 4.7
    d.ellipse(((cx - r) * ppm, (cy - r) * ppm, (cx + r) * ppm, (cy + r) * ppm), outline=c, width=round(0.75 * ppm))
    q = [(cx + 4.3 * math.cos(math.radians(a)), cy + 4.3 * math.sin(math.radians(a))) for a in (90, 210, 330, 90, 210)]
    d.line([(x * ppm, y * ppm) for x, y in q], fill=c, width=round(0.75 * ppm), joint="curve")
    put(im, word("STOP", 1.0, ppm, c), cx, cy - 0.75, ppm, "c")
    return im


def ul(ppm=15):
    im = canvas(45, 11.8, ppm, (226, 222, 208, 255))
    d = art.ImageDraw.Draw(im)
    d.ellipse((3.0 * ppm, 0.8 * ppm, 13.2 * ppm, 11.0 * ppm), outline=INK, width=round(0.5 * ppm))
    put(im, word("U", 3.7, ppm, INK), 6.9, 5.0, ppm, "c")
    put(im, word("L", 3.7, ppm, INK), 9.8, 7.0, ppm, "c")
    put(im, word("\u00ae", 1.1, ppm, INK), 8.1, 9.9, ppm, "c")
    for s, y, c in (("LISTED E.D.P. EQUIP.", 3.0, 1.25), ("708A.", 5.6, 1.5), ("NFPA TYPE II", 8.4, 1.8)):
        put(im, word(s, c, ppm, INK, "Helvetica:bold"), 15.6, y, ppm)
    return im


def csa(ppm=15):
    paper = (226, 222, 208)
    im = canvas(31, 13.2, ppm, (*paper, 255))
    d = art.ImageDraw.Draw(im)
    d.arc((2.4 * ppm, 2.4 * ppm, 8.0 * ppm, 8.0 * ppm), 40, 320, fill=INK, width=round(0.6 * ppm))
    put(im, word("SA", 2.0, ppm, INK, "Helvetica:bold", 0.8), 5.6, 5.2, ppm, "c")
    im.alpha_composite(digital(round(4.7 * ppm), (24, 24, 24), paper), (round(10.6 * ppm), round(3.0 * ppm)))
    put(im, word("SP", 1.0, ppm, INK), 2.0, 10.8, ppm)
    return im


def disc(s, ppm=26):
    k = ppm * 3
    im = canvas(7.5, 7.5, k)
    art.ImageDraw.Draw(im).ellipse((0, 0, 7.5 * k - 1, 7.5 * k - 1), fill=(24, 24, 24, 255))
    put(im, word(s, 4.2, k, WHITE), 3.75, 3.75, k, "c")
    return im.resize((round(7.5 * ppm),) * 2, art.Image.LANCZOS)


def fuse(ppm=26):
    im = canvas(16, 16, ppm)
    d = art.ImageDraw.Draw(im)
    d.ellipse((4.2 * ppm, 4.2 * ppm, 11.8 * ppm, 11.8 * ppm), fill=(16, 16, 16, 255), outline=(48, 48, 48, 255), width=3)
    for s, y in (("3A", 6.8), ("250V", 9.3)):
        put(im, word(s, 1.6, ppm, WHITE, "Helvetica:bold"), 8, y, ppm, "c")
    for s, a0 in (("FUSE", 40), ("FUSE", -140)):  # moulded into the cap, hardly visible
        for i, ch in enumerate(s):
            one = canvas(16, 16, ppm)
            put(one, word(ch, 1.55, ppm, (74, 74, 74)), 8, 1.9, ppm, "c")
            im.alpha_composite(one.rotate(a0 - 22 * i, art.Image.BICUBIC))
    return im


def volts(ppm=24):
    im = canvas(10.6, 5.2, ppm, (14, 14, 14, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0.9 * ppm, 0.5 * ppm, 5.1 * ppm, 4.7 * ppm), fill=(44, 44, 44, 255))
    put(im, word("115", 1.7, ppm, (205, 204, 198)).rotate(90, expand=True), 3.0, 2.6, ppm, "c")
    return im


def screw(kind, ppm=20):
    im = canvas(6, 6, ppm)
    d = art.ImageDraw.Draw(im)
    boxes = ((0, 2.5, 6, 3.5),) if kind == "slot" else ((1.4, 2.6, 4.6, 3.4), (2.6, 1.4, 3.4, 4.6))
    for b in boxes:
        d.rectangle([v * ppm for v in b], fill=(40, 37, 33, 255))
    return im


def grille(w, h, px, py, hw, hh, ppm, color, margin=2.5):
    """Perforated sheet, staggered rows: clear holes, so what is behind shows through."""
    im = canvas(w, h, ppm, (*color, 255))
    d = art.ImageDraw.Draw(im)
    ny, nx = int((h - 2 * margin) / py), int((w - 2 * margin) / px)
    for j in range(ny):
        y = (h - ny * py) / 2 + py * (j + 0.5)
        for i in range(nx):
            x = (w - nx * px) / 2 + px * (i + 0.5 + (0.25 if j % 2 else -0.25))
            d.rectangle(((x - hw / 2) * ppm, (y - hh / 2) * ppm, (x + hw / 2) * ppm, (y + hh / 2) * ppm), fill=(*color, 0))
    return im


STRIP = (171.7, 18.3)  # indicator strip
STRIP_X = 1.39  # its left end, in key pitches from the middle of ESC
UPPER = {"ON LINE": 3.94, "LOCAL": 4.70, "KBD LOCKED": 5.50, "L1": 6.29, "L2": 7.07, "L3": 7.83, "L4": 8.62}
LOWER = ((2.25, "SET/CLEAR", "TAB"), (3.25, "CLEAR ALL", "TABS"), (4.23, "LINE/LOCAL", ""), (5.21, "SETUP A/B", ""),
         (6.19, "TOGGLE 1/0", ""), (7.17, "TRANSMIT", "SPEED"), (8.13, "RECEIVE", "SPEED"), (9.09, "80/132", "COLUMNS"),
         (10.06, "RESET", ""))  # fmt: skip


def strip(ppm=11):
    im = canvas(*STRIP, ppm, (56, 58, 63, 255))
    c = (196, 197, 194)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, im.width - 2, im.height - 2), 1.0 * ppm, outline=(112, 114, 116, 150), width=2)
    for s, u in UPPER.items():
        put(im, word(s, 1.4, ppm, c), (u - STRIP_X) * kb.U, 3.6, ppm, "c")
    for u, a, b in LOWER:
        x = (u - STRIP_X) * kb.U
        put(im, word(a, 1.35, ppm, c), x, 12.6 if b else 15.2, ppm, "c")
        if b:
            put(im, word(b, 1.35, ppm, c), x, 15.0, ppm, "c")
    return im


def setup(ppm=4.4):
    """The SET-UP crib glued under the keyboard, its pencil boxes empty."""
    im = canvas(194, 95, ppm, (222, 214, 172, 0))  # drawn at 0.89 of its 214 x 107 mm
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 6 * ppm, fill=(222, 214, 172, 255))

    def ln(*p):
        d.line([(x * ppm, y * ppm) for x, y in p], fill=INK, width=2)

    im.alpha_composite(digital(round(7 * ppm), (24, 24, 24), (222, 214, 172)), (round(163 * ppm), round(5 * ppm)))
    put(im, word("SET-UP", 3.4, ppm, INK), 163, 18, ppm)
    for i, t in enumerate(("USE A PENCIL", "TO RECORD THE", "SET-UP FEATURES", "YOU HAVE SELECTED.")):
        put(im, word(t, 1.4, ppm, INK), 163, 23 + 2.4 * i, ppm)
    put(im, word("T SPEED", 1.8, ppm, INK), 132, 37, ppm)
    put(im, word("R SPEED", 1.8, ppm, INK), 163, 37, ppm)
    ln((146, 38), (155, 38))
    ln((177, 38), (187, 38))
    up = (("SCROLL", "AUTOREPEAT", "SCREEN", "CURSOR"), None, ("(SHIFTED)", "WRAP AROUND", "NEW LINE", "INTERLACE"), None)
    down = (None, ("AUTO XON XOFF", "ANSI/VT52", "KEYCLICK", "MARGIN BELL"), None, ("POWER", "BITS PER CHAR.", "PARITY", "PARITY SENSE"))
    for i, x in enumerate((9, 35, 61, 87, 111)):
        put(im, word(str(i + 1), 2.0, ppm, INK), x - 3.6, 37, ppm)
        for j in range(4):
            d.rectangle(((x + 3 * j) * ppm, 34 * ppm, (x + 3 * j + 3) * ppm, 39 * ppm), outline=INK, width=2)
        for j, t in enumerate(up[i] or () if i < 4 else ()):
            ln((x + 1.5 + 3 * j, 34), (x + 1.5 + 3 * j, 8 + 6.5 * j), (x + 13.5, 8 + 6.5 * j))
            put(im, word(t, 1.7, ppm, INK), x + 14, 8 + 6.5 * j, ppm)
        for j, t in enumerate(down[i] or () if i < 4 else ()):
            ln((x + 10.5 - 3 * j, 39), (x + 10.5 - 3 * j, 46 + 6.5 * j), (x + 13.5, 46 + 6.5 * j))
            put(im, word(t, 1.7, ppm, INK), x + 14, 46 + 6.5 * j, ppm)
    put(im, word("OPTIONAL", 1.3, ppm, INK), 117, 41.2, ppm, "c")
    for x, y, t in ((9, 76, "TABS SET AT"), (9, 78.6, "POSITIONS"), (61, 76, "ANSWER BACK"), (61, 78.6, "MESSAGE"),
                    (117, 76, "80 CHARACTERS PER LINE"), (117, 79, "132 CHARACTERS PER LINE"),
                    (117, 83.4, "TO INCREASE INTENSITY"), (117, 86.6, "TO DECREASE INTENSITY")):  # fmt: skip
        put(im, word(t, 1.4, ppm, INK), x, y, ppm)
    return im


# --- keys -------------------------------------------------------------------------


def keys():
    """x and y in mm from the middle of ESC, y toward the typist. Returns 82 caps, the low steps
    beside CAPS LOCK and SHIFT as (x0, x1, row) in pitches, and the L-shaped RETURN."""
    u, out = kb.U, []

    def add(x, r, w=1.0, items=(), h=1.0, row=None):
        mid = (w * u - TOPCUT[0]) / 2
        its = [(i[0], i[1], mid + i[2], *i[3:]) for i in items]
        out.append(kb.Key((x - w / 2) * u, (r - 0.5) * u, w * u, h * u, its, "a", r if row is None else row, 0.8))

    def one(c, cap=5.0, y=9.4):
        return [("w", c, 0, y, cap)]

    def two(a, b):
        return [("w", a, 0, 5.9, 3.6), ("w", b, 0, 11.6, 3.9)]

    def words(*w, cap=2.3):
        if len(w) == 1:
            return [("w", w[0], 0, 8.0, cap)]
        return [("w", w[0], 0, 6.4, cap), ("w", w[1], 0, 9.8, cap)]

    add(0.25, 0, 1.5, words("SET-UP"))
    for i, a in enumerate("udlr"):
        add(11 + i, 0, 1, [("a", a, 0, 6.9, 6.4)])
    for i in range(4):
        add(17 + i, 0, 1, words(f"PF{i + 1}", cap=2.8))
    add(0, 1, 1, words("ESC", cap=2.6))
    for i, (a, b) in enumerate(zip("!@#$%^&*()_+~", "1234567890-=`", strict=True)):
        it = two(a, b)
        if b == "3":
            it = [("w", "#", -2.9, 5.9, 3.5), ("w", "\u00a3", 2.7, 5.9, 3.5), ("w", "3", 0, 11.6, 3.9)]
        add(1 + i, 1, 1, it)
    add(14, 1, 1, words("BACK", "SPACE"))
    add(15, 1, 1, words("BREAK"))
    add(0.25, 2, 1.5, words("TAB", cap=2.6))
    for i, c in enumerate("QWERTYUIOP"):
        add(1.5 + i, 2, 1, one(c))
    add(11.5, 2, 1, two("{", "["))
    add(12.5, 2, 1, two("}", "]"))
    add(14.5, 2, 1, words("DELETE", cap=2.1))
    add(-0.75, 3, 1, words("CTRL", cap=2.5))
    add(0.25, 3, 1, words("CAPS", "LOCK"))
    for i, c in enumerate("ASDFGHJKL"):
        add(1.75 + i, 3, 1, [("w", "BELL", 0, 5.2, 2.4), ("w", "G", 0, 11.2, 4.0)] if c == "G" else one(c))
    add(10.75, 3, 1, two(":", ";"))
    add(11.75, 3, 1, two('"', "'"))
    add(14.5, 3, 1, two("|", "\\"))
    add(-0.75, 4, 1, words("NO", "SCROLL", cap=2.1))
    add(0.92, 4, 1.05, words("SHIFT", cap=2.5))
    for i, c in enumerate("ZXCVBNM"):
        add(2.25 + i, 4, 1, one(c))
    for i, (a, b) in enumerate(("<,", ">.", "?/")):
        add(9.25 + i, 4, 1, two(a, b))
    add(12.75, 4, 1.05, words("SHIFT", cap=2.5))
    add(14.25, 4, 1, words("LINE", "FEED"))
    for r, line in enumerate(("789-", "456,", "123"), 1):
        for i, c in enumerate(line):
            add(17 + i, r, 1, one(c, 5.6, 9.7))
    add(17.5, 4, 2, one("0", 5.6, 9.7))
    add(19, 4, 1, one(".", 5.6, 9.7))
    add(20, 3, 1, [("w", "ENTER", 0, 17.5, 2.5)], 2, 4)
    out.append(kb.Key(2.3 * u, 4.5 * u, 8.75 * u, u, [], "a", 5, -0.5))
    steps = [(-0.25, 1.25, 3), (-0.25, 1.75, 4), (11.75, 13.75, 4)]
    ret = {"x": (12.25, 13.0, 14.0), "y": (1.5, 2.5, 3.5), "items": [("w", "RETURN", 16.6, 29.8, 2.5)]}
    return out, steps, ret


def key_atlas(path):
    ks, _, ret = keys()
    at = art.Atlas(2048, 1024, bg=(*CAPBG, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (16, 16), CAPBG))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    ppm, ink = 9.2, (228, 224, 206)
    rects = [at.add(vf.face(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items, ppm, CAPBG, ink)) if k.items else mid for k in ks]
    w, h = (ret["x"][2] - ret["x"][0]) * kb.U, (ret["y"][2] - ret["y"][0]) * kb.U
    full = at.add(vf.face(w, h, ret["items"], ppm, CAPBG, ink))
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects, "ret": full}


def artwork(a):
    at = art.Atlas(2048, 2048)
    out = {}

    def add(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    add("mesh", grille(245, 116, 4.0, 4.0, 2.6, 2.6, 3, (118, 116, 106)))
    add("brass", grille(97, 269, 8.2, 8.6, 5.6, 6.0, 3, (178, 158, 98)).transpose(art.Image.Transpose.TRANSPOSE))
    add("strip", strip())
    add("badge", badge())
    add("csa", csa())
    add("rating", rating())
    add("ul", ul())
    add("warning", raised(["WARNING: FOR CONTINUED PROTECTION AGAINST FIRE HAZARD.",
                           "REPLACE ONLY WITH THE SAME TYPE AND RATING OF FUSE"], 1.95, 15))  # fmt: skip
    add("caution", caution())
    add("fuse", fuse())
    add("one", disc("1"))
    add("zero", disc("0"))
    add("setup", setup())
    for n, s in (("comm", "COMM."), ("vin", "VIDEO IN"), ("vout", "VIDEO OUT"), ("kbd", "KEYBOARD"), ("opt", "20 mA. OPTION")):
        add(n, raised([s], 2.6, 18))
    add("arrow", raised(["\u2193"], 2.4, 18, spec="Menlo"))
    add("volts", volts())
    add("slot", screw("slot"))
    add("cross", screw("cross"))
    at.im.save(f"{a}/vt100_decals.png")
    out["keys"] = key_atlas(f"{a}/vt100_keys.png")
    return out
