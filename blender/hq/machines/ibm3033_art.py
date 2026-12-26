"""Printed matter of the IBM 3278 Model 2, all drawn: badge, switch texts, plates, key legends, connector faces.

See ibm3033.sources.md for what each was drawn from. The eight-bar IBM letters come from ibm5160_art.LOGO,
which was traced from a straight photo of a badge. No serial numbers: their places stay blank.
"""

import math
from pathlib import Path

import art
import keyboard as kb
from machines import vt100_font as vf
from machines.ibm5160_art import logo

try:
    from PIL import ImageChops, ImageFilter
except ImportError:  # inside Blender only the tables below are used
    ImageChops = ImageFilter = None

WHITE_CAP, DARK_CAP = (233, 231, 223), (48, 50, 54)
INK, CREAM = (28, 32, 46), (232, 224, 198)
PLATE = (26, 27, 29)
SANS = "Helvetica"
TOPCUT, BACK = (5.6, 5.2), 1.3  # how much narrower a key's top is than its pitch, and how far back it sits
# plain small parts sample one patch each of the decal atlas: fewer materials, fewer draws
SWATCH = {"red": "#c42a14", "ledoff": "#4a120f", "blue": "#2f78ad", "white": "#dcdad2", "disc": "#a5683c", "slate": "#8d9092",
          "gold": "#c2a052", "zinc": "#b9bab8", "ferrule": "#b7bab9", "braid": "#8b8676"}  # fmt: skip


def canvas(w, h, k, bg=(0, 0, 0, 0)):
    return art.Image.new("RGBA", (round(w * k), round(h * k)), bg)


def small(im, n):
    return im.resize((im.width // n, im.height // n), art.Image.LANCZOS)


def write(d, k, x, y, cap, s, ink, spec=SANS, anchor="ls"):
    d.text((x * k, y * k), s, font=art.font(spec, cap * k / 0.715), fill=(*ink, 255), anchor=anchor)


# --- front panel ---------------------------------------------------------------


def badge(k=66):
    im = canvas(25.5, 15, k, (*PLATE, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(60, 61, 63, 255), width=round(0.35 * k))
    logo(d, 2.65 * k, 3.35 * k, 20.2 * k, (214, 216, 216, 255))
    return small(im, 3)


def lights(k=60):
    """Window over the two status lights, 19 x 26 mm."""
    im = canvas(19, 26, k, (22, 23, 25, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(58, 60, 62, 255), width=round(0.3 * k))
    for x, s in ((5.0, "1"), (14.0, "2")):
        write(d, k, x, 5.6, 2.5, s, (176, 178, 176), anchor="ms")
        d.ellipse(((x - 1.25) * k, 6.7 * k, (x + 1.25) * k, 9.2 * k), fill=(74, 18, 15, 255))  # dark: the lens lies over it
    return small(im, 3)


def guide(k=5):
    """Cover of the Problem Determination Guide, 244 x 48 mm, with the holes and wire of its binding along the front edge."""
    im = canvas(244, 48, k, (226, 222, 210, 255))
    d = art.ImageDraw.Draw(im)
    ink = (52, 52, 54)
    write(d, k, 20, 9, 2.6, "Systems", ink)
    logo(d, 20 * k, 27 * k, 17 * k, (*ink, 255))
    for y, s in ((29, "3278 Display Station"), (34, "Problem Determination Guide")):
        write(d, k, 53, y, 2.6, s, ink)
    for i in range(48):
        x = 4.5 + i * 5
        d.rectangle((x * k, 40.5 * k, (x + 1.8) * k, 43 * k), fill=(60, 56, 50, 255))
        d.rectangle(((x + 0.3) * k, 41.5 * k, (x + 1.2) * k, 48 * k), fill=(38, 36, 34, 255))
    return im


def rocker(k=60):
    """Face of the mains rocker, 11.6 x 34 mm: I above, O below."""
    im = canvas(11.6, 34, k, (196, 42, 20, 255))  # on its own red: the far bake reads swatch-coloured parts as white
    d = art.ImageDraw.Draw(im)
    w = (244, 242, 236, 255)
    d.rounded_rectangle((5.15 * k, 2.6 * k, 6.45 * k, 10.4 * k), 0.3 * k, fill=w)
    d.ellipse((2.5 * k, 20.6 * k, 9.1 * k, 27.8 * k), outline=w, width=round(1.35 * k))
    return small(im, 3)


def module(k=48):
    """The two-switch plate at the right: 18.5 x 54, texts above and below each switch."""
    im = canvas(18.5, 54, k, (24, 25, 27, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(10, 10, 11, 255), width=round(0.5 * k))
    ink = (214, 214, 208)
    d.line((0, 27.6 * k, im.width, 27.6 * k), fill=(10, 10, 11, 255), width=round(0.4 * k))
    for y, cap, s in ((7.0, 3.6, "A,a"), (26.0, 3.6, "A"), (33.4, 2.0, "Normal"), (51.6, 2.0, "Test")):  # flush with the switches
        write(d, k, 3.7, y, cap, s, ink)
    return small(im, 3)


def knob(kind, k=66):
    im = canvas(12, 12, k)
    d = art.ImageDraw.Draw(im)
    ink, c = (238, 236, 226, 255), 6
    box = lambda r: ((c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k)  # noqa: E731
    if kind == "contrast":  # half disc, the filled side below left
        d.ellipse(box(4.6), outline=ink, width=round(0.6 * k))
        d.pieslice(box(4.6), 35, 215, fill=ink)
    else:
        d.ellipse(box(2.75), outline=ink, width=round(0.75 * k))
        for i in range(8):
            a = math.radians(45 * i + 22.5)
            p = [((c + r * math.cos(a)) * k, (c + r * math.sin(a)) * k) for r in (3.4, 4.8)]
            d.line(p, fill=ink, width=round(0.75 * k))
    return small(im, 3)


def model(k=48):
    """Holder for the slip-in characters, lower left: only the type and model are kept, the rest is blank."""
    im = canvas(26, 21.5, k, (27, 28, 30, 255))
    d = art.ImageDraw.Draw(im)
    for y0, y1 in ((7.3, 14.4), (15.6, 20.9)):
        d.rectangle((0.6 * k, y0 * k, 25.4 * k, y1 * k), fill=(17, 18, 19, 255), outline=(52, 53, 55, 255), width=round(0.25 * k))
    for s, x in (("3278", 1.9), ("2", 20.6)):
        write(d, k, x, 13.1, 4.5, s, (222, 222, 216), "Helvetica:medium")
    for i in range(4):  # empty windows of the holder
        d.rectangle(((0.6 + 6.3 * i) * k, 0.5 * k, (6.5 + 6.3 * i) * k, 6.4 * k), fill=(19, 20, 21, 255), outline=(52, 53, 55, 255), width=round(0.25 * k))
    return small(im, 3)


# --- plates --------------------------------------------------------------------


def rating(k=42):
    """Silver label on the low-voltage shield, the serial number left out."""
    im = canvas(78, 27, k, (188, 189, 190, 255))
    d = art.ImageDraw.Draw(im)
    for i, (a, b) in enumerate((("Type/Mod.", "3278"), ("kVA", ".16"), ("V", "120"), ("A", "1.3"), ("Hz", "60"), ("\u03c6", "1"))):
        y = 4.6 + 3.9 * i
        write(d, k, 3.4, y, 2.15, a, (24, 25, 28), "Helvetica:bold")
        x = 3.4 + d.textlength(a, font=art.font("Helvetica:bold", 2.15 * k / 0.715)) / k + 2.0
        write(d, k, x, y, 2.15, b, (24, 25, 28), "Helvetica:bold")
    logo(d, 48 * k, 3.0 * k, 23 * k, (24, 25, 28, 255))
    return small(im, 3)


def nameplate(k=42):
    """Silver plate on the rear: IBM at one end, 3278 at the other."""
    im = canvas(56, 14, k, (198, 198, 193, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(96, 96, 94, 255), width=round(0.3 * k))
    logo(d, 2.6 * k, 3.7 * k, 16 * k, (38, 38, 40, 255))
    write(d, k, 36, 10.1, 5.6, "3278", (38, 38, 40), SANS)
    return small(im, 3)


def approval(k=42):
    """Approval label beside the rating label."""
    im = canvas(39, 20.6, k, (188, 189, 190, 255))
    d = art.ImageDraw.Draw(im)
    ink = (24, 25, 28)
    logo(d, 11.2 * k, 1.9 * k, 16.4 * k, (*ink, 255))
    d.arc((1.3 * k, 11.0 * k, 9.3 * k, 19.0 * k), 35, 325, fill=(*ink, 255), width=round(0.75 * k))
    write(d, k, 5.7, 16.6, 3.2, "SA", ink, "Helvetica:bold", "ms")
    for n, t in enumerate(("CERTIFIED ONLY TO CE CODE", "CERTIFIE EN VERTU DU CCE", "SEULEMENT")):
        write(d, k, 10.2, 13.2 + 2.4 * n, 1.25, t, ink, SANS)
    return small(im, 3)


def pressed(s, cap, k=40, spec="Helvetica"):
    """Letters stamped into sheet metal: a dark upper edge and a light lower one, no ink."""
    pic = art.text(s, spec, cap * k / 0.715, (0, 0, 0), 6)
    m = pic.getchannel("A")
    o = max(1, round(0.14 * k))
    lo = ImageChops.subtract(m, ImageChops.offset(m, 0, o)).filter(ImageFilter.GaussianBlur(0.05 * k))
    hi = ImageChops.subtract(ImageChops.offset(m, 0, o), m).filter(ImageFilter.GaussianBlur(0.05 * k))
    out = art.Image.new("RGBA", m.size, (40, 32, 14, 0))
    out.putalpha(ImageChops.lighter(lo.point(lambda v: round(v * 0.85)), m.point(lambda v: round(v * 0.28))))
    top = art.Image.new("RGBA", m.size, (255, 246, 206, 0))
    top.putalpha(hi.point(lambda v: round(v * 0.7)))
    out.alpha_composite(top)
    return out


def pins(male, k=26):
    """Mating face of a 25-way D connector, 40 x 9.4 mm, lying down."""
    im = canvas(40, 9.4, k, (18, 18, 19, 255))
    d = art.ImageDraw.Draw(im)
    for n, y, x0 in ((13, 3.25, 20 - 6 * 2.77), (12, 6.1, 20 - 5.5 * 2.77)):
        for i in range(n):
            x = x0 + 2.77 * i
            r = 0.5 if male else 0.72
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(196, 164, 88, 255) if male else (3, 3, 3, 255))
    return small(im, 2)


def inlet(k=26):
    """Mains inlet: a dark well with three pins, 13 x 34 mm."""
    im = canvas(13, 34, k, (13, 12, 12, 255))
    d = art.ImageDraw.Draw(im)
    for y in (8.5, 17, 25.5):
        d.ellipse((5.0 * k, (y - 1.5) * k, 8.0 * k, (y + 1.5) * k), fill=(150, 146, 136, 255))
        d.ellipse((5.7 * k, (y - 1.0) * k, 7.3 * k, (y + 0.6) * k), fill=(205, 202, 192, 255))
    return small(im, 2)


def slot(k=40):
    im = canvas(9, 9, k)
    art.ImageDraw.Draw(im).rounded_rectangle((0.6 * k, 3.8 * k, 8.4 * k, 5.2 * k), 0.4 * k, fill=(30, 28, 24, 235))
    return small(im, 2)


# --- key legends -----------------------------------------------------------------

G = vf.G | {
    "\u00ac": (3.8, [[(0, 3.8), (3.8, 3.8), (3.8, 2.0)]]),
    "\u00a2": (3.4, [[(1.8, 3, 1.8, 2.0, 50, 310)], [(1.8, 6.0), (1.8, 0)]]),
    "\u00a6": (0.2, [[(0.1, 6.5), (0.1, 3.9)], [(0.1, 2.1), (0.1, -0.5)]]),
    "1": (1.5, [[(0, 4.7), (1.4, 6), (1.4, 0)]]),
    "a": (2.9, [[(1.45, 2.8, 1.3, 1.2, 160, 0), (2.75, 0)], [(1.4, 1.2, 1.35, 1.15, 0, 360)]]),  # two storeys
    "|": (0.2, [[(0.1, 1.2), (0.1, 5.2)]]),  # the short bar of key 1
}


def draw(d, s, cx, base, cap, k, ink, pen):
    """IBM's key letters are broader than the engraving set they start from."""
    u, gap = cap / 6, 1.45
    f = 1.2 if cap > 4 else 1.1
    x = cx - (sum(G[c][0] * f for c in s) + gap * (len(s) - 1)) * u / 2
    for c in s:
        w = pen * k * (1.45 if c in ".,:;" else 1)
        adv, strokes = G[c]
        for st in strokes:
            p = [((x + a * f * u) * k, (base - b * u) * k) for a, b in vf.path(st)]
            d.line(p, fill=ink, width=max(1, round(w)), joint="curve")
            r = w * (0.8 if len(p) == 2 and math.dist(*p) < 0.03 * cap * k else 0.5)
            for q in (p[0], p[-1]):
                d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=ink)
        x += (adv * f + gap) * u


def symbol(d, kind, cx, cy, k, ink):
    """Line symbols of the function keys, centred at (cx, cy) mm, y down."""

    def ln(*p, w=0.48, close=False):
        q = [((cx + x) * k, (cy + y) * k) for x, y in p]
        d.line([*q, q[0], q[1]] if close else q, fill=ink, width=round(w * k), joint="curve")

    def head(x, y, dx, dy, s=1.15):
        q = [(x, y), (x - dx * s * 1.7 - dy * s * 0.85, y - dy * s * 1.7 + dx * s * 0.85),
             (x - dx * s * 1.7 + dy * s * 0.85, y - dy * s * 1.7 - dx * s * 0.85)]  # fmt: skip
        d.polygon([((cx + a) * k, (cy + b) * k) for a, b in q], fill=ink)

    def arrow(x0, y0, x1, y1):
        n = math.dist((x0, y0), (x1, y1))
        dx, dy = (x1 - x0) / n, (y1 - y0) / n
        ln((x0, y0), (x1 - dx, y1 - dy))
        head(x1, y1, dx, dy)

    if kind == "left":
        arrow(3.2, 0, -3.2, 0)
    elif kind == "right":
        arrow(-3.2, 0, 3.2, 0)
    elif kind == "up":
        arrow(0, 3.2, 0, -3.2)
    elif kind == "down":
        arrow(0, -3.2, 0, 3.2)
    elif kind == "tab":
        arrow(-3.8, 0, 2.6, 0)
        ln((3.1, -1.8), (3.1, 1.8), w=0.7)
    elif kind == "backtab":
        arrow(3.8, 0, -2.6, 0)
        ln((-3.1, -1.8), (-3.1, 1.8), w=0.7)
    elif kind == "return":
        ln((3.2, -1.9), (3.2, 0.9), (-1.8, 0.9))
        head(-3.0, 0.9, -1, 0)
    elif kind == "shift":
        ln((0, -3.1), (3.1, 0.2), (1.35, 0.2), (1.35, 3.0), (-1.35, 3.0), (-1.35, 0.2), (-3.1, 0.2), close=True)
    elif kind == "lock":
        ln((-1.9, -0.4), (1.9, -0.4), (1.9, 2.8), (-1.9, 2.8), close=True)
        ln((-1.2, -0.4), *[(1.2 * math.cos(a), -1.5 + 1.4 * math.sin(a)) for a in (math.pi + math.pi * i / 10 for i in range(11))], (1.2, -0.4))
        ln((0, 0.9), (0, 2.2), w=0.5)
        head(0, 0.1, 0, -1, 0.62)
    elif kind == "insert":
        draw(d, "a", cx, cy + 2.7, 4.6, k, ink, 0.5)
        ln((-3.0, 0.2), (0, -2.8), (3.0, 0.2))
    elif kind == "delete":
        draw(d, "a", cx - 0.95, cy + 3.0, 5.4, k, ink, 0.5)
        # the proof-reader's delete stroke with its loop
        ln((-2.8, 3.5), (0.7, -0.8), (1.3, -1.8), (1.5, -2.5), (1.4, -3.1), (1.1, -3.5), (0.6, -3.6), (0.15, -3.3), (-0.1, -2.7),
           (-0.05, -2.1), (0.35, -1.65), (0.9, -1.6), (1.5, -1.85), (2.8, -3.1), w=0.44)
    elif kind == "ident":
        ln((-3.9, -1.0), (-2.1, -1.0), (-1.7, 0), (-2.1, 1.0), (-3.9, 1.0), (-4.3, 0), close=True)
        ln((-1.6, 0), (0.6, 0))
        d.ellipse([(c + e) * k for c, e in ((cx, -0.75), (cy, -0.5), (cx, 0.25), (cy, 0.5))], fill=ink)
        ln((1.1, -1.4), (4.1, -1.4), (4.1, 1.3), (2.6, 1.0), (1.1, 1.6), close=True)
    elif kind == "click":
        ln((-3.9, 0.0), (3.9, -1.9), (3.9, 1.9), (-3.9, 1.9), close=True)
        d.polygon([((cx + a) * k, (cy + b) * k) for a, b in ((-1.6, 0.6), (-0.3, -0.3), (-0.3, 1.4))], fill=ink)
        for i in range(3):
            ln((0.5 + 0.85 * i, -0.1 - 0.25 * i), (0.5 + 0.85 * i, 1.1 + 0.1 * i), w=0.36)
    elif kind == "home":
        ln((-2.0, -1.5), (0, -1.8), (2.0, -1.5), (2.2, 0), (2.0, 1.5), (0, 1.8), (-2.0, 1.5), (-2.2, 0), close=True, w=0.42)
        ln((-1.0, -0.6), (0.2, -0.6), w=0.5)
    elif kind in ("fastleft", "fastright"):
        s = -1 if kind == "fastleft" else 1
        ln((-3.4 * s, 0), (1.4 * s, 0))
        head(3.4 * s, 0, s, 0, 1.0)
        head(1.5 * s, 0, s, 0, 1.0)


def face(w, h, items, k, bg, ink):
    q = k * 4
    im = art.Image.new("RGB", (round(w * q), round(h * q)), bg)
    d = art.ImageDraw.Draw(im)
    for kind, v, cx, y, cap in items:
        if kind == "w":
            draw(d, v, cx, y, cap, q, ink, 0.98 if cap > 5 else 0.86 if cap > 4.3 else 0.66 if cap > 3 else 0.5)
        else:
            symbol(d, v, cx, y, q, ink)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


X0 = -140.5  # left edge of the main block
ROW0 = 148.5  # y of the middle of the top row, on the deck
FRONT = {"1": "PF1", "2": "PF2", "3": "PF3", "4": "PF4", "5": "PF5", "6": "PF6", "7": "PF7", "8": "PF8", "9": "PF9", "0": "PF10",
         "-": "PF11", "=": "PF12", "ATTN": "SYS/REQ", "CURSR/SEL": "CLEAR", "BLANK2": "ERASE/INPUT", "CURSR/BLINK": "ALT/CURSR",
         "ident": "IDENT", "click": "TEST", "DUP": "PA1", "FIELD/MARK": "PA2", "left2": "*fastleft", "right2": "*fastright",
         "backtab": "*home", "RESET": "DEV CNCL"}  # fmt: skip


STEPS = ((1.443, 0.917), (12.36, 0.897))  # (left edge, width) of the low blank halves of RESET and ENTER, in pitches


def keys():
    """75-key typewriter keyboard. Returns white caps, dark caps and the fronts [(key, words)]."""
    u = kb.U
    white, dark, fronts = [], [], []

    def add(tone, x, r, w=1.0, items=(), name=None, h=1.0, row=None, dish=0.9):
        mx, my = (w * u - TOPCUT[0]) / 2, 0
        its = [(i[0], i[1], mx + i[2], my + i[3], i[4]) for i in items]
        k = kb.Key(x, (r - 0.5) * u, w * u, h * u, its, "a", r if row is None else row, dish)
        (white if tone == "w" else dark).append(k)
        if name in FRONT:
            fronts.append((k, tone, FRONT[name]))

    def one(c):
        return [("w", c, 0, 9.4, 5.2)]

    def two(a, b):
        return [("w", a, 0, 5.8, 4.2), ("w", b, 0, 12.2, 4.5)]

    def words(s):
        p = s.split("/")
        return [("w", t, 0, 8.1 + 3.4 * (i - (len(p) - 1) / 2), 2.3) for i, t in enumerate(p)]

    def sym(s):
        return [("s", s, 0, 6.9, 0)]

    for i, (a, b) in enumerate(zip("~|@#$%\u00ac&*()_+", "`1234567890-=", strict=True)):
        add("w", X0 + i * u, 0, 1, two(a, b), b)
    add("d", X0 + 13 * u, 0, 1.75, sym("left"))
    add("d", X0, 1, 1.5, sym("tab"))
    for i, c in enumerate("QWERTYUIOP"):
        add("w", X0 + (1.5 + i) * u, 1, 1, one(c))
    add("w", X0 + 11.5 * u, 1, 1, two("!", "\u00a2"))
    add("w", X0 + 12.5 * u, 1, 1, two("\u00a6", "\\"))
    add("d", X0 + 13.5 * u, 1, 1.25, sym("backtab"), "backtab")
    add("d", X0, 2, 1.75, sym("lock"))
    for i, c in enumerate("ASDFGHJKL"):
        add("w", X0 + (1.75 + i) * u, 2, 1, one(c))
    for i, (a, b) in enumerate(((":", ";"), ('"', "'"), ("}", "{"))):
        add("w", X0 + (10.75 + i) * u, 2, 1, two(a, b))
    add("d", X0 + 13.75 * u, 2, 1, [("s", "return", 0, 15.5, 0)], None, 2, 2.5)
    add("d", X0, 3, 1.25, sym("shift"))
    add("w", X0 + 1.25 * u, 3, 1, two(">", "<"))
    for i, c in enumerate("ZXCVBNM"):
        add("w", X0 + (2.25 + i) * u, 3, 1, one(c))
    for i, (a, b) in enumerate(((",", ","), (".", "."), ("?", "/"))):
        add("w", X0 + (9.25 + i) * u, 3, 1, two(a, b))
    add("d", X0 + 12.25 * u, 3, 1.5, sym("shift"))
    # bottom row: RESET and ENTER are stepped keys, a blank low half beside the lettered one
    add("d", X0 + 0.12 * u, 4, 1.36, words("RESET"), "RESET", 0.92, 4, 0.3)
    add("d", X0 + 11.3 * u, 4, 1.0, words("ALT"), None, 0.92, 4, 0.3)
    add("d", X0 + 13.22 * u, 4, 1.36, words("ENTER"), None, 0.92, 4, 0.3)
    left = [["ATTN", "CURSR/SEL"], ["", "BLANK2"], ["CURSR/BLINK", "ERASE/EOF"], ["ident", "click"]]
    right = [["DUP", "FIELD/MARK"], ["insert", "delete"], ["up", "down"], ["left2", "right2"]]
    for x0, block in ((-192.9, left), (150.4, right)):
        for r, line in enumerate(block):
            for i, s in enumerate(line):
                t = s.rstrip("2")
                its = () if s in ("", "BLANK2") else sym(t) if t.islower() else words(s)
                add("d", x0 + i * u, r, 1, its, s)
    return white, dark, fronts


def bordered(at, pic, bg, n=5):
    """Into the atlas with a border of its own colour: the edge of a white cap must not pick up the dark ground beside it."""
    big = art.Image.new("RGB", (pic.width + 2 * n, pic.height + 2 * n), bg)
    big.paste(pic, (n, n))
    u0, v0, u1, v1 = at.add(big)
    return (u0 + n / at.im.width, v0 + n / at.im.height, u1 - n / at.im.width, v1 - n / at.im.height)


def key_atlas(path):
    white, dark, _ = keys()
    at = art.Atlas(2048, 1280, bg=(*DARK_CAP, 255), pad=3)
    out = {}
    for name, ks, bg, ink in (("w", white, WHITE_CAP, INK), ("d", dark, DARK_CAP, CREAM)):
        r = at.add(art.Image.new("RGB", (16, 16), bg))
        mid = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
        out[name] = {"white": mid, "rects": [
            bordered(at, face(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items, 9.6, bg, ink), bg) if k.items else mid for k in ks]}  # fmt: skip
    at.im.convert("RGB").save(path)
    return out


def front(s, tone, k=11):
    """Words on the sloping front of a cap, 15 x 6.4 mm."""
    q = k * 4
    im = canvas(15, 6.4, q)
    d = art.ImageDraw.Draw(im)
    ink = (*(INK if tone == "w" else CREAM), 255)
    if s[0] == "*":
        symbol(d, s[1:], 7.5, 3.2, q, ink)
    else:
        p = s.split("/")
        cap = 2.0 if len(p) > 1 or len(s) > 6 else 2.3
        for i, t in enumerate(p):
            draw(d, t, 7.5, 3.2 + cap / 2 + 2.9 * (i - (len(p) - 1) / 2), cap, q, ink, 0.34)
    return small(im, 4)


def crop_screen():
    """The station's still shows a terminal window on a black desk. Kept: its 80 columns, 24 rows and status line, without
    frame and scroll bar, on black. Filling the raster stretches the characters upwards by a fifth: a real 3278 Model 2
    fills the same 4:3 raster with the same 80 x 24 and has such tall characters."""
    here = Path(__file__).resolve().parent
    pic = art.Image.open(here.parents[2] / "spa/public/posters/mvs38/desktop.webp").convert("RGB")
    if pic.size != (1024, 768):
        raise SystemExit(f"mvs38/desktop.webp has changed to {pic.size}: find the terminal window again")
    text = pic.crop((103, 129, 908, 639)).point(lambda v: 0 if v < 30 else round((v - 30) * 255 / 225))  # its grey ground to black
    out = art.Image.new("RGB", (821, 528))
    out.paste(text, (8, 9))
    out.save(here / "ibm3033_screen.webp", lossless=True)


def artwork(a):
    crop_screen()
    pics, out = {}, {}

    def add(name, pic):
        pics[name] = pic

    for n, f in (("module", module), ("badge", badge), ("rating", rating), ("model", model), ("lights", lights), ("rocker", rocker),
                 ("nameplate", nameplate), ("approval", approval), ("inlet", inlet), ("slot", slot), ("guide", guide)):  # fmt: skip
        add(n, f())
    add("contrast", knob("contrast"))
    add("bright", knob("bright"))
    add("dfemale", pins(False))
    add("dmale", pins(True))
    for n, s, c in (("t_io", "I/O", 5), ("t_prtr", "PRTR", 5), ("t_rdr", "RDR", 5), ("t_keybd", "KEYBD", 5),
                    ("t_c", "C", 3.4), ("t_j1", "J1", 3.4), ("t_b", "B", 3.4), ("t_f1", "F1", 3.6), ("t_2a", "2A SB", 3.6)):  # fmt: skip
        add(n, pressed(s, c, 24))
    for i, (_, tone, s) in enumerate(keys()[2]):
        add(f"front{i}", front(s, tone))
    for n, c in SWATCH.items():
        add("sw_" + n, art.Image.new("RGBA", (12, 12), (*(int(c[i : i + 2], 16) for i in (1, 3, 5)), 255)))
    tall = ("module", "rocker", "rating", "lights")  # these fill the first shelf from side to side
    at = art.Atlas(2048, 2304)
    for n, pic in sorted(pics.items(), key=lambda q: -q[1].height - (900 if q[0] in tall else 0)):  # tallest first packs the shelves
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/ibm3033_decals.png")
    out["swatch"] = {}
    for n in SWATCH:
        r = out.pop("sw_" + n)[0]
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["keys"] = key_atlas(f"{a}/ibm3033_keys.png")
    return out
