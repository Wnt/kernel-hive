"""Printed matter of the Nokia 9300 (Pillow only; no photo is used). One skin atlas at 22 pixels a millimetre carries the
painted outer face, the keyboard deck and plain silver paint, and a smaller one the screens, labels and plain colours.
The NOKIA letters are traced from the type label in 388486561629/10. Legends are set in Fira Sans Condensed (OFL), the nearest
open relative of Nokia Sans.
"""

import math
import os

import art
from machines import nokia9300_layout as lay

try:
    import numpy as np
    from PIL import ImageChops, ImageFilter
except ImportError:
    np = ImageChops = ImageFilter = None

K, SS = 22, 2
RW, RH = 133.0, 53.0  # each big patch, mm
SILVER, DARK, KEY, DECKKEY, DECK = (148, 148, 144), (105, 106, 106), (145, 145, 143), (155, 154, 148), (149, 148, 143)
INK, BLUE, RED = (38, 38, 42), (20, 115, 165), (120, 30, 35)
SWATCH = {"void": "#060607", "rubber": "#b7b7b1", "inner": "#a5a59f", "sheet": "#8b8a84", "gold": "#b8924a", "black": "#18181a", "soft": "#1d1d1f",
          "pin": "#d0d0cc", "stick": "#aeada8", "ring": "#77777a", "band": "#a3a29c"}  # fmt: skip

# letters as polygons in units of the cap height / 27; None starts a hole
_O = [(5, 0), (30, 0), (35, 5), (35, 22), (30, 27), (5, 27), (0, 22), (0, 5)]
LETTERS = [
    [(0, 0), (16.5, 0), (29.5, 17), (29.5, 0), (37.5, 0), (37.5, 27), (24, 27), (9, 9), (9, 27), (0, 27)],
    [(41 + x, y) for x, y in _O],
    [(77.7, 0), (86.3, 0), (86.3, 12.3), (99.3, 0), (111, 0), (97, 13.2), (113.3, 27), (100, 27), (86.3, 14.8), (86.3, 27), (77.7, 27)],
    [(114.7, 0), (123.3, 0), (123.3, 27), (114.7, 27)],
    [(123.9, 27), (138, 0), (150, 0), (163, 27), (153.5, 27), (151, 22.3), (136, 22.3), (133.6, 27)],
]
HOLES = [[(50, 7.5), (67, 7.5), (67.8, 8.3), (67.8, 19.7), (67, 20.5), (50, 20.5), (49.2, 19.7), (49.2, 8.3)], [(144, 8.3), (147.6, 15.8), (140.4, 15.8)]]


def nokia(h, k):
    """The word as a mask, h mm high at k pixels a mm."""
    s = h * k * 4 / 27
    im = art.Image.new("L", (round(163 * s), round(27 * s)), 0)
    d = art.ImageDraw.Draw(im)
    for q, v in [(q, 255) for q in LETTERS] + [(q, 0) for q in HOLES]:
        d.polygon([(x * s, y * s) for x, y in q], fill=v)
    return im.resize((im.width // 4, im.height // 4), art.Image.LANCZOS)


def face(name, px):
    path = os.path.join(os.environ.get("HQ_FONTS", ""), name + ".ttf")
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)))
    return art.font("Nimbus Sans Narrow", px)


class Sheet:
    """A drawing in millimetres."""

    def __init__(self, w, h, bg, k=K * SS):
        self.k = k
        self.im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def poly(self, pts, c):
        self.d.polygon(self.p(pts), fill=c)

    def line(self, pts, c, w):
        self.d.line(self.p(pts), fill=c, width=max(1, round(w * self.k)), joint="curve")

    def circle(self, x, y, r, c, w=None):
        b = [v * self.k for v in (x - r, y - r, x + r, y + r)]
        self.d.ellipse(b, **({"fill": c} if w is None else {"outline": c, "width": round(w * self.k)}))

    def text(self, s, x, y, cap, c, anchor="ls", font="FiraSansCondensed-Regular"):
        f = face(font, cap * self.k / 0.689)
        self.d.text((x * self.k, y * self.k), s, font=f, fill=c, anchor=anchor)

    def stamp(self, mask, x, y, c):
        """`mask` with its middle at x, y."""
        self.im.paste(c, (round(x * self.k - mask.width / 2), round(y * self.k - mask.height / 2)), mask)

    def arrow(self, x, y, dx, dy, n, c, w=0.28, head=0.62):
        """Tip at x, y; pointing along dx, dy; n long."""
        bx, by = x - dx * n, y - dy * n
        self.line([(bx, by), (x - dx * head, y - dy * head)], c, w)
        self.poly([(x, y), (x - dx * head * 1.3 - dy * head * 0.75, y - dy * head * 1.3 + dx * head * 0.75), (x - dx * head * 1.3 + dy * head * 0.75, y - dy * head * 1.3 - dx * head * 0.75)], c)


def shift(s, x, y, c=INK):
    q = [(0, 0), (1.25, -1.35), (2.5, 0), (1.85, 0), (1.85, 1.3), (0.65, 1.3), (0.65, 0), (0, 0)]
    s.line([(x + a, y + b) for a, b in q] + [(x + 0.4, y - 0.4)], c, 0.2)


# --- outer face -----------------------------------------------------------------------------------


def front():
    """Outer face as in the photo, earpiece up; the caller turns it."""
    s = Sheet(RH, RW, SILVER)

    def q(px, py):
        x, y = lay.outer(px, py)
        return -y + 0.5, 66.5 - x

    def at(name):
        pts = lay.phone_keys()[name]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return 0.5 - (min(ys) + max(ys)) / 2, 66.5 - (min(xs) + max(xs)) / 2

    shape = [q(*p) for p in lay.ARCH] + [(RH, q(545, 380)[1]), (RH, 0), (q(232, 40)[0], 0)]
    s.poly(shape, DARK)
    # the plate grows lighter towards the keypad
    h = s.im.height
    ramp = art.Image.new("L", (1, h))
    a, b = q(0, 380)[1] * s.k, q(0, 520)[1] * s.k
    ramp.putdata([round(225 * min(1, max(0, (y - a) / (b - a)))) for y in range(h)])
    mask = art.Image.new("L", s.im.size, 0)
    art.ImageDraw.Draw(mask).polygon(s.p(shape), fill=255)
    lift = ImageChops.multiply(mask, ramp.resize(s.im.size))
    s.im.paste((142, 142, 140), (0, 0), lift)
    s.line([q(232, 40), q(228, 400)], (70, 70, 72), 0.12)
    s.line([q(*p) for p in lay.RING], (206, 206, 202), 0.32)
    s.line([q(*p) for p in lay.RING], (72, 72, 74), 0.1)
    # fine slanted lines in the ring round the keypad
    ring = art.Image.new("L", s.im.size, 0)
    rd = art.ImageDraw.Draw(ring)
    rd.polygon([(x * s.k, y * s.k) for x, y in [q(*p) for p in [*lay.RING, (512, 330), (498, 330), (479, 404)]] + [q(*p) for p in lay.ARCH_IN[::-1]]], fill=255)
    lines = art.Image.new("L", s.im.size, 0)
    ld = art.ImageDraw.Draw(lines)
    for i in range(-10, 60):
        px, py = q(215, 420 + i * 9.4)
        ld.line([(px * s.k, py * s.k), ((px + 48) * s.k, (py - 48 * 0.42) * s.k)], fill=190, width=round(0.09 * s.k))
    s.im.paste((92, 93, 94), (0, 0), ImageChops.multiply(ring, art.Image.new("L", s.im.size, 190)))
    s.im.paste((205, 206, 204), (0, 0), ImageChops.multiply(ring, lines))
    # display window: outline, dots that close up towards the display, black border
    x0, y0 = q(lay.WINDOW[0], lay.WINDOW[1])
    x1, y1 = q(lay.WINDOW[2], lay.WINDOW[3])
    s.d.rounded_rectangle([v * s.k for v in (x0, y0, x1, y1)], radius=2.2 * s.k, outline=(62, 62, 64), width=round(0.11 * s.k))
    (lx, ly), side = lay.LCD
    cx, cy = -ly + 0.5, 66.5 - lx
    step, half = 0.42, side / 2
    n = 64
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if (i + j) % 2:
                continue
            x, y = cx + i * step / 1.4, cy + j * step / 1.4
            out = max(abs(x - cx), abs(y - cy)) - half
            if out < -0.6 or not (x0 + 0.7 < x < x1 - 0.7 and y0 + 0.7 < y < y1 - 0.7):
                continue
            r = 0.27 * max(0.0, 1 - max(0, out - 0.3) / 3.3) ** 0.55
            if r > 0.05:
                s.circle(x, y, r, (16, 16, 18))
    e = half + 0.75
    s.d.rounded_rectangle([v * s.k for v in (cx - e, cy - e, cx + e, cy + e)], radius=0.3 * s.k, fill=(10, 10, 12))
    x, y = q(354, 88)
    s.d.rounded_rectangle([v * s.k for v in (x - 5.2, y - 0.93, x + 5.2, y + 0.93)], radius=0.35 * s.k, fill=(88, 89, 92), outline=(156, 157, 158), width=round(0.13 * s.k))
    x, y = q(419.5, 143.5)
    s.stamp(nokia(2.35, s.k), x, y, (30, 30, 33))
    # keys: paint, then what is printed on them
    for n, pts in lay.phone_keys().items():
        s.poly([(-b + 0.5, 66.5 - a) for a, b in lay.inset(pts, -0.35)], KEY)
    for n, low in (("2", "abc"), ("3", "def"), ("4", "ghi"), ("5", "jkl"), ("6", "mno"), ("7", "pqrs"), ("8", "tuv"), ("9", "wxyz"), ("1", "")):
        x, y = at(n)
        s.text(n, x, y - 0.15, 2.5, INK, "ms")
        if low:
            s.text(low, x, y + 2.3, 1.9, INK, "ms")
        else:
            for u in (-0.85, 0.85):
                s.circle(x + u, y + 1.75, 0.55, INK, 0.2)
            s.line([(x - 0.85, y + 2.24), (x + 0.85, y + 2.24)], INK, 0.2)
    x, y = at("0")
    s.text("0", x, y + 0.2, 2.5, INK, "ms")
    s.line([(x - 0.95, y + 1.3), (x - 0.95, y + 1.85), (x + 0.95, y + 1.85), (x + 0.95, y + 1.3)], INK, 0.22)
    x, y = at("*")
    s.text("*", x + 0.6, y + 1.5, 3.4, INK, "ms")
    s.text("+", x + 2.7, y + 2.9, 2.2, INK, "ms")
    x, y = at("#")
    s.text("#", x - 0.2, y + 0.4, 2.6, INK, "ms")
    shift(s, x - 3.6, y + 1.7)
    for n, m in (("softl", 1), ("softr", -1)):  # a bar with one end turned down
        x, y = at(n)
        s.line([(x - 1.9 * m, y - 0.3), (x + 1.9 * m, y - 0.3), (x + 1.9 * m, y + 0.55)], (0, 90, 150), 0.42)
    x, y = at("send")
    s.line([(x - 1.9, y + 0.5), (x - 1.9, y - 0.7), (x + 1.2, y - 0.7), (x + 1.9, y - 0.1), (x + 1.9, y + 0.8)], (40, 140, 60), 0.42)
    x, y = at("end")
    s.line([(x - 1.9, y + 0.55), (x - 1.9, y - 0.15), (x - 1.2, y - 0.8), (x + 1.9, y - 0.8), (x + 1.9, y + 0.55)], RED, 0.42)
    s.line([(x - 1.9, y + 0.5), (x + 0.4, y + 0.5), (x + 0.4, y - 0.1), (x - 1.3, y - 0.1)], RED, 0.36)
    return s.im.rotate(-90, expand=True)


# --- keyboard -------------------------------------------------------------------------------------
# legends of the Nordic keyboard: with shift (upper right) and with Chr (blue)
TOP = {"1": "!", "2": '"', "3": "#", "4": "€", "5": "%", "6": "&", "7": "/", "8": "(", "9": ")", "0": "=", "+": "?", "-": "_", ",": ";", ".": ":"}
SIDE = {"1": "'", "2": "@", "3": "£", "4": "$", "5": "<", "6": ">", "7": "{", "8": "[", "9": "]", "0": "}", "P": "~", "Å": "*", "-": "\\"}


def lens(s, x, y, sign):
    s.circle(x, y, 1.0, BLUE, 0.22)
    s.line([(x - 0.75, y + 0.75), (x - 2.1, y + 2.0)], BLUE, 0.42)
    s.line([(x - 0.55, y), (x + 0.55, y)], BLUE, 0.2)
    if sign > 0:
        s.line([(x, y - 0.55), (x, y + 0.55)], BLUE, 0.2)


def drops(s, x, y):
    """Synchronise: two comma-shaped drops chasing each other, the left one filled."""

    def drop(m):  # round head, tail swung along the circle
        head = [(0.62 * math.cos(t) - 0.62, 0.62 * math.sin(t) - 0.35) for t in [math.pi * (0.15 - i / 9) for i in range(10)]]
        outer = [(1.42 * math.cos(t), 1.42 * math.sin(t)) for t in [math.pi * (1.12 - 0.72 * i / 10) for i in range(11)]]
        inner = [(0.55 * math.cos(t) + 0.1, 0.62 * math.sin(t) + 0.55) for t in [math.pi * (0.45 + 0.75 * i / 7) for i in range(8)]]
        return [(x + m * a, y + m * b) for a, b in [*head, *outer, *inner]]

    s.poly(drop(1), BLUE)
    q = drop(-1)
    s.line([*q, q[0], q[1]], BLUE, 0.18)


def ampersand(s, r, base):
    """Nokia's own form: a 3 turned round, with a stroke through its waist."""
    k = 2.1 / 10
    pts = lay.smooth([(6.2, 1.2), (4.2, 0.2), (1.9, 0.6), (1.0, 2.4), (1.9, 4.2), (4.0, 4.8)], 5), lay.smooth([(4.0, 4.8), (1.4, 5.0), (0.3, 7.2), (1.2, 9.3), (3.6, 10.0), (5.7, 9.2), (6.2, 7.2), (6.2, 4.8)], 5), [(3.6, 4.8), (7.8, 4.8)]
    for p in pts:
        s.line([(r - 8.0 * k + a * k, base - 2.1 + b * k) for a, b in p], INK, 0.27)


def deck():
    s = Sheet(RW, RH, DECK)
    for n, x0, x1, y0, y1 in lay.board():
        ent = (n, x0, x1, y0, y1)
        s.poly([(a + 66.5, 0.5 - b) for a, b in lay.inset(lay.board_key(ent), -0.3)], DECKKEY)
        near = (y1 if y1 is not None else lay.foot((x0 + x1) / 2) - 0.2) + 0.5
        x, r, f = x0 + 66.5 + 1.0, x1 + 66.5 - 0.95, y0 + 0.5
        if n in lay.APPS:
            s.text(n, (x + r) / 2, near - 1.75, 1.72, INK, "ms")
        elif n in TOP:
            s.text(n, x, near - 1.25, 2.35, INK)
            if n == "6":
                ampersand(s, r, f + 2.75)
            elif n == "-":
                s.line([(r - 1.7, f + 1.15), (r, f + 1.15)], INK, 0.24)
            else:
                s.text(TOP[n], r, f + 2.75, 2.1, INK, "rs")
        elif n in ("Esc", "Caps", "Menu", "Ctrl"):
            s.text(n, x + (1.4 if n == "Ctrl" else 0), near - (2.1 if n == "Ctrl" else 1.3), 2.15, INK)
        elif n == "Chr":
            s.text(n, x, near - 1.35, 2.15, BLUE)
        elif len(n) == 1:
            s.text(n, x, near - 1.25, 2.4, INK)
            if n in "ÖÄ":
                s.text({"Ö": "Ø", "Ä": "Æ"}[n], r, near - 1.25, 2.4, INK, "rs")
        if n in SIDE:
            s.text(SIDE[n], x + (3.0 if n in "PÅ" else 2.6), near - 1.25, 2.2, BLUE)
        if n == "+":  # synchronise: two swirling drops
            cx, cy = x + 3.6, near - 2.3
            drops(s, cx + 0.25, cy)
        elif n == ".":
            cx, cy = x + 2.6, near - 2.35
            s.text("?", cx, cy + 1.05, 2.0, BLUE, "ms")
            for m in (-1, 1):
                arc = [(cx + m * 1.55 * math.cos(t), cy + m * 1.2 * math.sin(t)) for t in [i * 0.3 - 1.0 for i in range(8)]]  # curved arrows hug the mark
                s.line(arc, BLUE, 0.2)
                (ax, ay), (bx, by) = arc[-2:]
                q = math.hypot(bx - ax, by - ay)
                s.arrow(bx + (bx - ax) / q * 0.35, by + (by - ay) / q * 0.35, (bx - ax) / q, (by - ay) / q, 0.4, BLUE, 0.2, 0.5)
        elif n == "space":
            cx, cy = x + 1.2, near - 2.1
            s.circle(cx, cy, 0.72, BLUE, 0.2)
            for i in range(8):
                c, d = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
                s.line([(cx + 1.0 * c, cy + 1.0 * d), (cx + 1.5 * c, cy + 1.5 * d)], BLUE, 0.22)
        elif n in ("up", "down"):
            m = -1 if n == "up" else 1
            s.arrow(x + 0.4, (near + f) / 2 + 0.6 + m * 1.15, 0, m, 2.3, INK)
            lens(s, x + 4.3, (near + f) / 2 - 0.35, 1 if n == "up" else -1)
        elif n in ("left", "right"):
            m = -1 if n == "left" else 1
            s.arrow(x + 1.15 + m * 1.35, f + 1.45, m, 0, 2.7, INK)
            cy = near - 2.5
            if n == "left":
                cx = x + 3.9
                s.d.ellipse([v * s.k for v in (cx - 1.15, cy - 1.65, cx + 1.15, cy + 1.65)], fill=BLUE)
                s.line([(cx - 0.55, cy - 0.55), (cx + 0.55, cy + 0.55), (cx, cy + 1.15), (cx, cy - 1.15), (cx + 0.55, cy - 0.55), (cx - 0.55, cy + 0.55)], DECKKEY, 0.2)
            else:
                cx = x + 2.4
                s.line([(cx, cy - 1.3), (cx, cy + 1.3), (cx + 0.5, cy + 1.3), (cx + 0.5, cy - 1.3), (cx, cy - 1.3)], BLUE, 0.17)
                s.d.pieslice([v * s.k for v in (cx - 0.4, cy - 0.85, cx + 1.3, cy + 0.85)], -90, 90, fill=BLUE)
                for i in range(3):
                    s.line([(cx + 1.75 + i * 0.7, cy - 0.45), (cx + 1.75 + i * 0.7, cy + 0.45)], BLUE, 0.34)
        elif n.startswith("shift"):
            shift(s, x + 0.1, near - 2.5)
        elif n == "tab":
            for y, m in ((near - 2.6, -1), (near - 1.6, 1)):
                e = x + 0.15 if m < 0 else x + 4.7
                s.arrow(e, y, m, 0, 4.5, INK, 0.2, 0.45)
                s.line([(e + m * 0.12, y - 0.55), (e + m * 0.12, y + 0.55)], INK, 0.2)
        elif n == "back":
            s.arrow(x + 0.1, near - 1.95, -1, 0, 4.0, INK, 0.34, 0.8)
        elif n == "enter":
            s.line([(x + 4.0, f + 1.3), (x + 4.0, near - 4.6), (x + 1.4, near - 4.6)], INK, 0.42)
            s.arrow(x + 0.7, near - 4.6, -1, 0, 1.6, INK, 0.34, 0.8)
        if n in "FJ":
            c = (x0 + x1) / 2 + 66.5
            s.line([(c - 3.3, f + 0.85), (c + 3.3, f + 0.85)], (226, 226, 220), 0.14)
            s.line([(c - 3.3, f + 1.02), (c + 3.3, f + 1.02)], (138, 137, 131), 0.12)
    return s.im


# --- small atlas ----------------------------------------------------------------------------------


def idle():
    """Outer display, 128 x 128 dots: a plain idle screen of our own."""
    im = art.Image.new("RGB", (128, 128))
    d = art.ImageDraw.Draw(im)
    for y in range(128):
        t = y / 127
        d.line((0, y, 127, y), fill=(round(196 - 54 * t), round(214 - 48 * t), round(232 - 30 * t)))
    ink = (24, 34, 58)
    for i in range(4):  # signal and battery
        d.rectangle((3, 96 - i * 17, 5 + i * 2, 108 - i * 17), fill=ink)
        d.rectangle((122 - i * 2, 96 - i * 17, 124, 108 - i * 17), fill=ink)
    f = {k: face("FiraSansCondensed-" + w, px) for k, (w, px) in {"big": ("Medium", 34), "mid": ("Regular", 14), "soft": ("Medium", 14)}.items()}
    d.fontmode = "1"
    d.text((64, 50), "12:30", font=f["big"], fill=ink, anchor="mm")
    d.text((64, 76), "Sat 26 Sep", font=f["mid"], fill=ink, anchor="mm")
    d.rectangle((0, 113, 127, 127), fill=(58, 78, 122))
    d.text((3, 120), "Menu", font=f["soft"], fill=(240, 244, 250), anchor="lm")
    d.text((125, 120), "Names", font=f["soft"], fill=(240, 244, 250), anchor="rm")
    return im.resize((896, 896), art.Image.NEAREST)


def bars(s, x, y, w, h, seed):
    """Stripes like those of a bar code; they encode nothing."""
    rng = np.random.default_rng(seed)
    t = 0.0
    while t < w:
        b = 0.14 * rng.integers(1, 4)
        s.poly([(x + t, y), (x + t + b, y), (x + t + b, y + h), (x + t, y + h)], (24, 24, 26))
        t += b + 0.14 * rng.integers(1, 4)


def label():
    """Type label under the battery, without its numbers. 38 x 33 mm, lower right corner missing."""
    s = Sheet(38, 33, (165, 165, 159), 28)
    s.d.rounded_rectangle([v * s.k for v in (0, 0, 38, 20.5)], radius=1.6 * s.k, fill=(222, 226, 230))
    s.d.rounded_rectangle([v * s.k for v in (0, 0, 20.5, 33)], radius=1.6 * s.k, fill=(222, 226, 230))
    c = (24, 24, 26)
    s.stamp(nokia(1.75, s.k), 7.2, 3.2, c)
    s.text("Model: 9300", 13.6, 4.1, 1.55, c)
    s.text("Type: RAE-6", 26.6, 4.1, 1.55, c)
    s.line([(1.6, 4.8), (36.5, 4.8)], c, 0.16)
    s.text("MADE IN FINLAND", 1.6, 7.0, 1.45, c)
    bars(s, 1.6, 7.6, 24, 2.2, 3)
    s.text("IMEI:", 1.6, 11.9, 1.45, c)
    bars(s, 1.6, 12.6, 13.5, 2.2, 5)
    s.text("CODE:", 1.6, 16.8, 1.45, c)
    s.text("BT:", 1.6, 18.8, 1.45, c)
    s.text("FCC ID: PYARAE-6", 1.6, 20.8, 1.45, c)
    s.text("IC: 661V-RAE6", 1.6, 22.8, 1.45, c)
    for x in (23.6, 26.7):  # CE mark, then the number of the body that approved it
        s.d.arc([v * s.k for v in (x, 9.4, x + 3.8, 13.2)], 90, 270, fill=c, width=round(0.5 * s.k))
    s.line([(27.0, 11.3), (28.5, 11.3)], c, 0.5)
    s.text("168", 29.6, 13.2, 3.6, c)
    s.line([(9.6, 24.2), (16.6, 24.2), (16.6, 30.0), (15.2, 31.8), (9.6, 31.8), (9.6, 24.2)], c, 0.25)
    s.text("SIM", 13.1, 26.8, 1.9, c, "ms")
    s.poly([(12.3, 27.4), (13.9, 27.4), (13.9, 29.6), (14.9, 29.6), (13.1, 31.3), (11.3, 29.6), (12.3, 29.6)], c)
    s.poly([(2.6, 31.0), (6.6, 31.0), (6.6, 31.8), (2.6, 31.8)], c)
    s.line([(3.3, 26.0), (3.8, 29.8), (5.6, 29.8), (6.0, 26.0), (3.0, 26.0)], c, 0.2)
    for a, b in ((2.2, 7.0), (7.0, 2.2)):
        s.line([(a, 25.0), (b, 30.4)], c, 0.2)
    return s.im


def simplate():
    """Pressed steel over the card slots, 41 wide (y) x 57 long (x), battery side up; drawn as flat shapes."""
    s = Sheet(41, 57, (165, 165, 159), 22)
    steel, dark, edge = (158, 157, 151), (20, 20, 21), (108, 107, 101)
    s.poly([(6, 0.8), (34, 0.8), (34, 55), (6, 55)], steel)
    s.poly([(34, 0), (41, 0), (41, 27), (34, 27)], (172, 171, 164))
    s.d.rounded_rectangle([v * s.k for v in (23.5, 27.5, 41, 55)], radius=1.8 * s.k, fill=(166, 165, 160), outline=edge, width=5)
    s.d.rounded_rectangle([v * s.k for v in (8.3, 2.8, 16.6, 14.4)], radius=0.4 * s.k, outline=(168, 167, 160), width=5)
    for x in (9.8, 12.3, 14.8):
        for y in (5.0, 12.0):
            s.circle(x, y, 0.95, dark)
            s.circle(x, y, 0.6, (196, 150, 74))
    for i in range(6):
        s.circle(9.3, 34.0 + i * 2.6, 0.95, dark)
        s.circle(9.3, 34.0 + i * 2.6, 0.6, (196, 150, 74))
    s.poly([(10.4, 25.0), (11.5, 23.6), (20.5, 21.6), (21.8, 22.6), (19.0, 26.0), (12.0, 26.6)], dark)
    s.poly([(24.8, 21.0), (33, 20.8), (33, 22.6), (24.8, 22.8)], dark)
    for y in (29.0, 47.0):
        s.poly([(12.2, y), (18.8, y), (18.8, y + 0.8), (13.4, y + 0.8), (13.4, y + 2.8), (18.8, y + 2.8), (18.8, y + 3.6), (12.2, y + 3.6)], dark)
    s.poly([(28.2, 32.4), (30.2, 32.4), (31.4, 34.2), (31.4, 46.2), (30.2, 48), (28.2, 48), (27, 46.2), (27, 34.2)], (96, 95, 91))
    return flakes(s.im, 9, 1.8)


def badge():
    """Raised plate on the battery cover, 16.8 x 3.6 mm: its middle, with outlined letters in relief."""
    k = 60
    im = art.Image.new("RGB", (round(15.4 * k), round(2.9 * k)), (160, 160, 156))
    m = nokia(2.1, k)
    at = ((im.width - m.width) // 2, (im.height - m.height) // 2)
    for off, c in ((-3, (222, 222, 218)), (5, (74, 73, 70))):
        im.paste(c, (at[0] + off, at[1] + off), m)
    im.paste((166, 166, 162), at, m)
    return im


def rating():
    """Rating label of the charger ACP-12E, without its maker's code and serial line. 15.4 x 22 mm, white on black."""
    s = Sheet(15.4, 22.0, (29, 29, 31), 48)
    c, line = (206, 206, 202), (52, 52, 55)
    s.d.rounded_rectangle([v * s.k for v in (0.3, 0.3, 15.1, 21.7)], radius=1.0 * s.k, outline=line, width=round(0.16 * s.k))
    s.stamp(nokia(1.75, s.k), 9.0, 2.6, c)
    f = "FiraSansCondensed-Regular"
    s.text("ACP-12E", 0.9, 5.9, 1.1, c, font=f)
    for t, y in (("Input: 100-240V~/", 5.9), ("50-60Hz/125mA", 7.7), ("Output: DC 5.7V/800mA", 9.6)):
        s.text(t, 14.6, y, 0.76 if y == 5.9 else 1.12 if y < 9 else 0.83, c, "rs", f)
    s.text("Made in", 6.0, 11.5, 1.12, c, font=f)
    s.text("CHINA", 6.0, 13.2, 1.12, c, font=f)
    for e in (0, 1.0):
        s.d.rectangle([v * s.k for v in (1.9 + e, 16.0 + e, 5.7 - e, 19.8 - e)], outline=c, width=round(0.32 * s.k))
    for x in (6.8, 10.6):  # CE
        s.d.arc([v * s.k for v in (x, 15.9, x + 4.2, 20.1)], 90, 270, fill=c, width=round(0.6 * s.k))
    s.line([(11.0, 18.0), (12.4, 18.0)], c, 0.55)
    return s.im


def power():
    s = Sheet(5, 5, (190, 189, 186), 60)
    s.circle(2.5, 2.5, 1.25, (140, 50, 54), 0.24)
    s.line([(2.5, 1.85), (2.5, 3.15)], (140, 50, 54), 0.26)
    return s.im


def charger_mark():
    s = Sheet(17, 4, (29, 29, 31), 50)
    s.stamp(nokia(2.5, s.k), 8.5, 2.0, (9, 9, 10))
    return s.im


def flakes(im, seed, amount=1.0):
    """Metallic paint: fine irregular grain and a few brighter flakes."""
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype("f4")
    n = rng.standard_normal(a.shape[:2]).astype("f4")
    n = n + np.roll(n, 1, 0) + np.roll(n, 1, 1)
    spark = (rng.random(a.shape[:2]) > 0.985) * 13.0
    lum = a.mean(2) / 150
    return art.Image.fromarray(np.clip(a + ((n * 4.0 + spark * 1.6 - 0.2) * amount * lum * (lum > 0.45))[..., None], 0, 255).astype("uint8"))


def artwork(a):
    w, h = round(RW * K), round(RH * K)
    pad = 6
    im = art.Image.new("RGB", (w + 2 * pad, 3 * h + 4 * K + 5 * pad), SILVER)
    fr, dk = front().resize((w, h), art.Image.LANCZOS), deck().resize((w, h), art.Image.LANCZOS)
    im.paste(fr, (pad, pad))
    im.paste(dk, (pad, h + 2 * pad))
    x, y = pad, 3 * h + 4 * pad
    logo = Sheet(17, 4, SILVER)
    logo.stamp(nokia(2.45, logo.k), 8.5, 2.0, (112, 111, 107))
    lg = logo.im.resize((17 * K, 4 * K), art.Image.LANCZOS)
    im = flakes(im, 4)
    im.paste(flakes(lg, 5), (x, y))
    dark = art.Image.new("RGB", (66 * K, 4 * K), DARK)
    im.paste(flakes(dark, 6), (x + 18 * K, y))
    im.paste(SWATCH["void"], (x + 86 * K, y, x + 90 * K, y + 4 * K))  # sides of the keys, so that a key is one draw
    im.save(f"{a}/nokia9300_skin.jpg", quality=90, subsampling=0)
    W, H = im.size

    def rect(x, y, w, h):
        return (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)

    out = {"front": rect(pad, pad, w, h), "deck": rect(pad, h + 2 * pad, w, h), "plain": rect(pad, 2 * h + 3 * pad, w, h), "logo": (rect(x, y, 17 * K, 4 * K), 4.25), "dark": rect(x + 18 * K, y, 66 * K, 4 * K), "night": rect(x + 86 * K, y, 4 * K, 4 * K)}
    # gloss: the dark window plate is clear plastic, the rest satin paint
    g = np.asarray(im.convert("L").resize((W // 4, H // 4)).filter(ImageFilter.MedianFilter(5))).astype("f4")
    rough = np.where(g < 122, 0.26, 0.42)
    rough[(h + 2 * pad) // 4 :] = 0.42
    r = art.Image.fromarray((rough * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))
    z = art.Image.new("L", r.size, 255)
    art.Image.merge("RGB", (z, r, z)).save(f"{a}/nokia9300_rough.png")

    at = art.Atlas(2048, 2900, bg=(60, 60, 60, 255), pad=8)
    pics = {"idle": idle(), "label": label(), "simplate": simplate(), "badge": badge(), "rating": rating(), "power": power(), "charger": charger_mark()}
    out["swatch"] = {}
    for n, c in SWATCH.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, p in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(p), p.width / p.height)
    at.im.convert("RGB").save(f"{a}/nokia9300_bits.png")
    return out
