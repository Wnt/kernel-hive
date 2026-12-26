"""Printed matter of the Compaq Deskpro 386s/20 desk set, drawn with Pillow: badges, labels, moulded signs,
connector faces and key legends. The word mark is in deskpro386_mark.py. Small label text is set in Nimbus Sans, a
Helvetica cut like the original; the S, D, N and GS marks are traced, the other test marks simplified. Serial numbers are left out.
"""

import math

import art
import ports

try:
    from PIL import ImageChops, ImageFilter
except ImportError:  # the geometry stage runs without Pillow
    ImageChops = ImageFilter = None

from machines import deskpro386_mark as mark

INK = (30, 30, 33)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#1b1c1e", "void": "#070708", "black": "#141416", "gold": "#b79f5e", "led": "#4a4c50", "well": "#131314", "wheel": "#2b2b2d",
          "rubber": "#1a1b1e", "rocker": "#9f9d92", "cable": "#24272e", "cord": "#b9b4a6", "hood": "#2a2d33", "msgreen": "#0f6b57",
          "fanlabel": "#c9b51f", "mscase": "#cdc3a6", "mscord": "#1d1f22", "keyway": "#6b5a35", "lockring": "#5d6163", "rust": "#97816a"}  # fmt: skip


class Sheet:
    """A drawing in millimetres at twice the wanted resolution."""

    def __init__(self, w, h, k, bg, mode="RGB"):
        self.w, self.h, self.k = w, h, k * 2
        self.im = art.Image.new(mode, (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, x, y, cap, s, ink=INK, font="Nimbus Sans", squeeze=1.0, anchor="ls"):
        """Base line at y; `cap` is the height of the capitals."""
        f = art.font(font, cap * self.k / 0.729)
        if squeeze == 1.0:
            return self.d.text((x * self.k, y * self.k), s, font=f, fill=ink, anchor=anchor)
        w = f.getlength(s)
        a = art.Image.new("L", (round(w) + 8, round(cap * self.k * 2)), 0)
        art.ImageDraw.Draw(a).text((2, cap * self.k * 1.5), s, font=f, fill=255, anchor="ls")
        a = a.resize((max(1, round(a.width * squeeze)), a.height), art.Image.LANCZOS)
        left = x * self.k - {"l": 0, "m": a.width / 2, "r": a.width}[anchor[0]]
        self.im.paste(ink, (round(left), round((y - cap * 1.5) * self.k)), a)

    def line(self, pts, w, ink=INK, closed=False):
        p = [(x * self.k, y * self.k) for x, y in pts]
        self.d.line(p + p[:2] * closed, fill=ink, width=max(1, round(w * self.k)), joint="curve")

    def ring(self, x, y, r, w, ink=INK, fill=None):
        k = self.k
        self.d.ellipse(
            ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=ink, width=max(1, round(w * k)), fill=fill
        )

    def arc(self, x, y, r, a, b, w, ink=INK):
        k = self.k
        self.d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), a, b, fill=ink, width=max(1, round(w * k)))

    def rect(self, x0, y0, x1, y1, fill=None, ink=None, w=0.2, r=0.0):
        k = self.k
        self.d.rounded_rectangle(
            (x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=fill, outline=ink, width=max(1, round(w * k))
        )

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)


# --- badges and moulded signs ----------------------------------------------


def _shift(m, dx, dy):
    return ImageChops.offset(m, round(dx), round(dy))


def relief(s, m, face, light, shade, d=0.16):
    """Raised letters on an opaque sheet: a lit edge above, a shadow below, then the face."""
    q = d * s.k
    s.im.paste(shade, (0, 0), _shift(m, q, q))
    s.im.paste(light, (0, 0), _shift(m, -q * 0.6, -q * 0.6))
    s.im.paste(face, (0, 0), m)


STRIPE = ((0, (206, 192, 52)), (0.36, (198, 160, 48)), (0.5, (172, 92, 40)), (0.66, (126, 24, 38)), (1, (110, 10, 28)))


def stripe(s, x0, x1, y0, y1):
    """Yellow to red bar with its slanted right end."""
    k = s.k
    lean = (y1 - y0) * 0.45
    for px in range(round(x0 * k), round(x1 * k)):
        t = (px / k - x0) / (x1 - x0)
        for (a, ca), (b, cb) in zip(STRIPE, STRIPE[1:]):
            if a <= t <= b:
                q = (t - a) / (b - a)
                c = tuple(round(u + (v - u) * q) for u, v in zip(ca, cb))
        y = min(y1, y0 + (x1 - px / k) / lean * (y1 - y0)) if px / k > x1 - lean else y1
        s.d.line((px, y0 * k, px, y * k), fill=c)


ALU = (178, 179, 178)


def badge_unit():
    """78.6 x 19.6 mm aluminium plate: the name line is outlined up to PRO and solid from 386 on."""
    s = Sheet(78.6, 19.6, 20, ALU)
    k = s.k
    names = mark.mask(s.im.size, mark.DESKPRO, 7.2 * k, 12.0 * k, 5.0 * k, 0.905, 8)
    inner = names.filter(ImageFilter.MinFilter(2 * round(0.24 * k) + 1))
    for m in (
        names,
        mark.mask(s.im.size, mark.NUMBER, 7.2 * k, 12.0 * k, 5.0 * k, 0.905, 8),
        mark.mask(s.im.size, mark.COMPAQ, 39.0 * k, 2.8 * k, 5.2 * k, 1.09),
    ):
        relief(s, m, (152, 150, 145), (236, 234, 230), (92, 88, 82), 0.13)
    s.im.paste((190, 189, 186), (0, 0), inner)
    stripe(s, 10.4, 68.8, 9.0, 10.6)
    return s.done()


def badge_small(w=55.0, h=14.6):
    """The oval insert of the display and the keyboard: moulded letters over the stripe, no name line."""
    s = Sheet(w, h, 20, (190, 186, 174))
    k = s.k
    m = mark.mask(s.im.size, mark.COMPAQ, 19.0 * k, 3.6 * k, 5.0 * k, 1.03)
    relief(s, m, (236, 234, 227), (252, 251, 247), (84, 77, 69), 0.24)
    stripe(s, 5.0, 46.8, 9.5, 10.9)
    return s.done()


def moulded(w, h, draw, k=16, up=True):
    """Sign moulded in the plastic, as see-through light and shade. `draw(sheet)` draws it white on black."""
    s = Sheet(w, h, k, 0, "L")
    draw(s)
    q = 0.13 * s.k
    a, b = _shift(s.im, -q, -q), _shift(s.im, q, q)
    hi, lo = ImageChops.subtract(a, s.im), ImageChops.subtract(b, s.im)
    out = art.Image.new("RGBA", s.im.size, (120, 112, 96, 0))
    out.paste((110, 100, 80, 46), (0, 0), s.im)  # the raised face, a shade darker than the wall
    out.paste((62, 56, 44, 150), (0, 0), lo)
    out.paste((255, 252, 240, 190), (0, 0), hi)
    s.im = out
    return s.done()


W = 255


def sign_keyboard(s):
    s.rect(0.6, 0.6, 12.4, 6.6, ink=W, w=0.45, r=0.6)
    for r in range(3):
        for i in range(10 - r % 2):
            s.rect(
                1.6 + i * 1.02 + 0.5 * (r % 2), 1.5 + r * 1.15, 2.2 + i * 1.02 + 0.5 * (r % 2), 2.1 + r * 1.15, fill=W
            )
    s.rect(3.4, 5.1, 9.6, 5.6, fill=W)


def sign_mouse(s):
    s.rect(0.6, 1.8, 5.0, 8.4, ink=W, w=0.45, r=1.0)
    s.rect(1.3, 2.4, 2.5, 3.9, ink=W, w=0.35, r=0.3)
    s.rect(3.1, 2.4, 4.3, 3.9, ink=W, w=0.35, r=0.3)
    s.line([(2.8, 1.8), (2.8, 1.2), (3.4, 0.4)], 0.4, W)


def sign_printer(s):
    s.line([(2.4, 3.6), (2.4, 0.8), (4.6, 0.8), (6.0, 2.0), (6.0, 3.8)], 0.45, W)
    s.line([(4.6, 0.8), (4.6, 2.0), (6.0, 2.0)], 0.35, W)
    s.line([(1.4, 3.8), (0.6, 5.4), (1.2, 6.4), (7.4, 6.4), (7.8, 5.6)], 0.45, W)
    s.line([(1.4, 3.8), (3.4, 3.8), (3.8, 4.6), (7.0, 4.6), (7.4, 3.6)], 0.4, W)
    s.line([(7.4, 5.4), (8.6, 4.6), (8.4, 5.6)], 0.4, W)


def sign_serial(s):
    for x in (0.7, 6.9, 13.9):
        s.line([(x, 0.7), (x, 5.7)], 0.45, W)
    for x in (3.8, 10.4):
        s.ring(x, 3.2, 2.2, 0.45, W)


def sign_display(s):
    s.line([(0.5, 0.6), (0.5, 5.8)], 0.45, W)
    s.line([(7.5, 0.6), (7.5, 5.8)], 0.45, W)
    s.rect(1.6, 1.2, 6.4, 5.2, ink=W, w=0.45, r=1.2)


def sign_mains(s):
    s.line([(0.6 + i * 0.3, 1.9 - 1.1 * math.sin(i / 27 * 2 * math.pi)) for i in range(28)], 0.4, W)


def sign_lock(s, open_=False):
    x = 0.6
    s.rect(x, 2.7, x + 4.0, 5.8, fill=W, r=0.3)
    if open_:
        s.arc(x + 4.7, 2.0, 1.2, 180, 400, 0.6, W)
    else:
        s.arc(x + 2.0, 2.0, 1.25, 180, 360, 0.6, W)
        s.line([(x + 0.95, 2.0), (x + 0.95, 2.9)], 0.6, W)
        s.line([(x + 3.05, 2.0), (x + 3.05, 2.9)], 0.6, W)


def sign_disk(s):
    s.rect(0.5, 0.9, 3.5, 5.6, ink=W, w=0.35, r=0.9)
    s.line([(0.7, 2.3), (3.3, 2.3)], 0.3, W)
    s.line([(1.4, 1.0), (1.4, 1.9)], 0.3, W)
    s.line([(2.6, 1.0), (2.6, 1.9)], 0.3, W)


def sign_sun(s):
    s.ring(4, 4, 1.7, 0.45, W)
    for i in range(12):
        a = math.pi * i / 6
        s.line(
            [(4 + 2.5 * math.cos(a), 4 + 2.5 * math.sin(a)), (4 + 3.4 * math.cos(a), 4 + 3.4 * math.sin(a))], 0.45, W
        )


def sign_contrast(s):
    """A ring, the left half of its inside filled."""
    s.ring(3, 3, 2.45, 0.42, W)
    s.d.pieslice((1.8 * s.k, 1.8 * s.k, 4.2 * s.k, 4.2 * s.k), 90, 270, fill=W)


def oval_rear(s):
    """57 x 15.5 mm oval with the word mark and a thin line, all moulded in the rear."""
    s.im.paste(W, (0, 0), mark.mask(s.im.size, mark.COMPAQ, 21.2 * s.k, 4.2 * s.k, 5.2 * s.k))
    s.line([(5.6, 11.2), (50.2, 11.2)], 0.7, W)


# --- labels ------------------------------------------------------------------


def bars(s, x0, x1, y0, y1, seed=3):
    x, n = x0, seed
    while x < x1:
        n = (n * 73 + 41) % 1009
        w = 0.2 + 0.2 * (n % 3)
        s.rect(x, y0, min(x + w, x1), y1, fill=INK)
        x += w + 0.2 + 0.2 * (n // 7 % 3)


def tuv(s, x, y, w, h, ergo=False):
    s.rect(x, y, x + w, y + h, ink=INK, w=0.25, r=h * 0.28)
    c = x + w * 0.24
    s.line([(c, y + h * 0.16), (c + h * 0.3, y + h * 0.66), (c - h * 0.3, y + h * 0.66)], 0.45, INK, True)
    s.line([(c - h * 0.13, y + h * 0.56), (c + h * 0.13, y + h * 0.56)], 0.4)
    s.text(c, y + h * 0.92, h * 0.1, "TÜV Rheinland", squeeze=0.8, anchor="ms")
    s.line([(x + w * 0.48, y), (x + w * 0.48, y + h)], 0.25)
    if ergo:
        s.text(x + w * 0.53, y + h * 0.46, h * 0.12, "ERGONOMIE", font="Nimbus Sans:bold", squeeze=0.8)
        s.text(x + w * 0.53, y + h * 0.66, h * 0.12, "GEPRÜFT", font="Nimbus Sans:bold", squeeze=0.8)
    else:
        gs_mark(s, x + w * 0.435, y + h * 0.08, h * 0.0098)


def semko(s, x, y, r):
    s.ring(x, y, r, 0.35)
    s.arc(x, y, r * 0.68, 110, 250, 0.45)
    s.arc(x, y, r * 0.68, 290, 430, 0.45)
    s.line([(x, y - r * 0.75), (x, y + r * 0.75)], 0.55)
    s.arc(x + r * 0.12, y - r * 0.35, r * 0.3, 180, 330, 0.5)
    s.arc(x - r * 0.12, y + r * 0.35, r * 0.3, 0, 150, 0.5)


def letter_ring(s, x, y, r, t, cap, font="Nimbus Sans:bold"):
    s.ring(x, y, r, 0.45)
    s.text(x, y + cap / 2, cap, t, font=font, anchor="ms")


# strokes traced from M/15; unit: the ring's radius, y down
MARKS = {
    "S": (0.10, [[(0.40, -0.54), (-0.02, -0.56), (-0.24, -0.50), (-0.30, -0.34), (-0.18, -0.20), (0.22, 0.10), (0.44, 0.28), (0.42, 0.46), (0.26, 0.54), (-0.40, 0.54)]]),
    "D": (0.10, [[(-0.34, -0.48), (0.10, -0.48)], [(-0.34, 0.48), (0.10, 0.48)]]),
    "N": (0.10, [[(-0.52, -0.55), (-0.22, -0.55)], [(0.22, -0.55), (0.56, -0.55)], [(-0.52, 0.54), (-0.14, 0.54)], [(-0.33, -0.52), (-0.33, 0.52)], [(0.40, -0.52), (0.40, 0.52)]]),
}  # fmt: skip


def approval(s, x, y, r, v):
    """Round test mark. S is a thin even line; D and N have serifs in the photo; FI is plain and bold."""
    s.ring(x, y, r, 0.27 if v == "S" else 0.45)
    if v == "FI":
        return s.text(x, y + 1.35, 2.7, v, font="Nimbus Sans:bold", anchor="ms")
    w, paths = MARKS[v]
    for p in paths:
        s.line([(x + a * r, y + b * r) for a, b in p], w * r)
    if v == "N":
        s.line([(x - 0.36 * r, y - 0.5 * r), (x + 0.40 * r, y + 0.5 * r)], 0.2 * r)
    if v == "D":
        s.line([(x - 0.14 * r, y - 0.5 * r), (x - 0.14 * r, y + 0.5 * r)], 0.22 * r)
        bow = [(0.08 + 0.36 * math.cos(math.pi * i / 16), 0.44 * math.sin(math.pi * i / 16)) for i in range(-8, 9)]
        s.line([(x + a * r, y + b * r) for a, b in bow], 0.17 * r)


def gs_mark(s, x, y, k):
    """The solid "GS" of the safety mark, two fat hooks in one piece (M/15); unit: 1/100 of the box's height."""

    def fat(pts, w):
        s.line([(x + a * k, y + b * k) for a, b in pts], w * k)

    def arc(cx, cy, r, a, b, n=14):
        return [
            (cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n)))
            for i in range(n + 1)
        ]

    fat([(51, 40), *arc(39, 61, 21, -80, -270)[0:], (52, 82)], 21)
    fat([(47, 56), (47, 92)], 16)
    fat([(34, 57), (55, 57)], 5)
    fat([(91, 13), *arc(73, 27, 14, -90, -260), *arc(84, 55, 14, -80, 80), (54, 69)], 17)
    for i, v in enumerate(("geprüfte", "Sicherheit")):
        s.text(x + 58 * k, y + (87 + 13 * i) * k, 8 * k, v, squeeze=0.8)


def label_rear():
    """50 x 30 mm label in the rear recess: the number under the bar code is left out."""
    s = Sheet(50, 30, 16, (221, 218, 208))
    s.text(14.5, 6.6, 2.5, "256 VGA", squeeze=1.2)
    bars(s, 10.6, 37, 8.3, 13.0)
    s.text(2.6, 16.8, 2.2, "S/N:", font="Nimbus Sans:bold", squeeze=0.95)
    s.line([(2.6, 18.6), (47.4, 18.6)], 0.5)
    for y, a, b in ((22.3, "Hz", "50/60"), (25.0, "V", "120/220-240~"), (27.7, "A", "3,0")):
        s.text(2.6, y, 1.6, a)
        s.text(27, y, 1.6, b, anchor="rs")
    return s.done()


def label_base():
    """105 x 78 mm type label on the base pan, 168783813808/14."""
    s = Sheet(105, 78, 11, (232, 226, 214))
    for y, c, t in ((8.8, 3.1, "Compaq Computer Corporation"), (14.0, 3.1, "DP 386s/20"), (19.5, 3.1, "Product of the U.K."),
                    (23.4, 2.3, "COMPAQ,  Registered U.S. Patent and Trademark Office")):  # fmt: skip
        s.text(8.2, y, c, t)
    s.text(98, 14.0, 3.1, "Model:2535", anchor="rs")
    s.line([(8.2, 25.6), (99.5, 25.6)], 0.3)
    for i, t in enumerate(("THIS DEVICE COMPLIES WITH PART 15 OF THE FCC RULES. OPERATION IS SUBJECT TO",
                           "THE FOLLOWING TWO CONDITIONS: (1) THIS DEVICE MAY NOT CAUSE HARMFUL INTER-",
                           "FERENCE, AND (2) THIS DEVICE MUST ACCEPT ANY INTERFERENCE RECEIVED, IN-",
                           "CLUDING INTERFERENCE THAT MAY CAUSE UNDESIRED OPERATION.")):  # fmt: skip
        s.text(8.2, 28.7 + i * 2.65, 1.45, t, font="Nimbus Sans:bold", squeeze=0.88)
    s.text(38.8, 40.3, 2.1, "FCC ID:CNT75M9E7")
    for i, t in enumerate(("This product may be covered by one or more of the following U.S Patents:3,720,920; 3,787,673; 4,175,284; 4,326,265;",
                           "4,485,455;4,471,460; 4,499,531; 4,503,511; 4,574,279; 4,727,491; 4,787,032; 4,807,266; 4,835,681; 4,851,614; 4,891,740;",
                           "4,933,829; 4,942,606; Re.31,864; CA RD/ENR 1989; GB Rd. 1055458; TW Reg. Des. No. 19827; JP 1512914; TW 23932;", "Pat/MX.")):  # fmt: skip
        s.text(8.4, 43.6 + i * 2.05, 1.05, t, squeeze=0.93)
    s.line([(8.2, 50.6), (99.5, 50.6)], 0.3)
    s.line([(37, 52.2), (37, 77)], 0.3)
    s.text(8.8, 56.2, 2.9, "AUTOMATIC", squeeze=0.98)
    s.text(8.2, 60.0, 2.2, "LINE SWITCHING", squeeze=0.98)
    for y, a, b in ((64, "Hz", "60/50"), (67.2, "V", "120/220-240~"), (70.4, "A", "3/1.5")):
        s.text(8.2, y, 1.9, a)
        s.text(35, y, 1.9, b, anchor="rs")
    s.text(8.4, 77.2, 2.1, "126574-002")
    semko(s, 47, 60.5, 6.4)
    s.text(47, 71.2, 1.1, "0871-B/P", anchor="ms")
    letter_ring(s, 59.6, 59.5, 3.3, "SA", 2.4)
    s.text(59.6, 65.2, 0.9, "LR 56895C", anchor="ms")
    letter_ring(s, 68.6, 59.5, 3.4, "N", 3.2, "Nimbus Roman:bold")
    letter_ring(s, 80, 57.5, 3.6, "UL", 2.8)
    s.text(80, 53.4, 1.1, "63H0", anchor="ms")
    s.text(80, 63.6, 1.2, "LISTED EDP", anchor="ms")
    s.text(80, 65.8, 1.2, "EQUIPMENT", anchor="ms")
    letter_ring(s, 91.6, 58.8, 3.2, "FI", 2.6)
    tuv(s, 55, 67, 16.5, 7.6)
    s.rect(76.6, 67, 95.4, 74.6, ink=INK, w=0.6, r=0.8)
    s.ring(81, 69.8, 1.9, 0.8)
    s.line([(78.2, 72.6), (83.8, 72.6)], 0.9)
    s.text(84.8, 73.2, 4.2, "Z")
    s.text(88.6, 70.4, 2.0, "A304")
    s.text(88.6, 73.6, 2.0, "098X")
    s.text(97.6, 77.4, 1.2, "DP")
    return s.done()


def label_monitor():
    """141 x 47.5 mm type label of the 420SC, 168783813808/15; the serial number is left out."""
    s = Sheet(141, 47.5, 13, (205, 200, 188))
    k = 0.1401

    def t(px, py, cap, v, **kw):
        s.text((px - 135) * k, (py - 200) * k, cap, v, **kw)

    t(180, 258, 2.3, "Compaq Computer Corporation")
    t(180, 286, 2.3, "Video Graphics Color Monitor")
    t(180, 306, 1.45, "Manufactured in Finland")
    t(180, 326, 1.45, "COMPAQ, Registered U.S. Patent and Trademark Office.")
    s.line([((180 - 135) * k, 136 * k), ((790 - 135) * k, 136 * k)], 0.2)
    t(648, 292, 2.3, "Model: 420SC")
    for y, v in ((372, "SERIAL  NO:"), (390, "PART NO:"), (408, "MFD. DATE:")):
        t(268, y, 1.45, v, anchor="rs")
    s.rect((280 - 135) * k, 163 * k, (466 - 135) * k, 221 * k, fill=(226, 222, 212))
    t(294, 394, 1.6, "106995-202", font="Nimbus Mono PS:bold", squeeze=1.15)
    t(180, 438, 1.45, "220-240V~   0.6A   50 Hz")
    t(182, 466, 0.95, "118528-001")
    t(567, 380, 1.45, "Reduced Emissions Product:", font="Nimbus Sans:bold")
    for i, v in enumerate(
        (
            "Complies with the emissions",
            "recommendations of the Swedish",
            "MPR 1990 documents (Includes",
            "SSI guidelines).",
        )
    ):
        t(567, 399 + i * 18.4, 1.45, v)
    for y, v in ((287, "S"), (344, "D"), (399, "N"), (453, "FI")):
        approval(s, (941 - 135) * k, (y - 200) * k, 3.1, v)
    tuv(s, (990 - 135) * k, 61 * k, 17.4, 8.0)
    semko(s, (1045 - 135) * k, 165 * k, 5.4)
    s.text((1042 - 135) * k, 220 * k, 0.9, "0871-B/P", anchor="ms")
    tuv(s, (984 - 135) * k, 227 * k, 17.4, 7.8, True)
    return s.done()


def label_warning():
    """45 x 24.5 mm paper sticker beside the cable hole."""
    s = Sheet(45, 24.5, 14, (216, 186, 142))
    f = "Nimbus Mono PS:bold"
    s.text(2.2, 5.0, 2.0, "Får endast anslutas till", font=f, squeeze=0.78)
    s.text(2.2, 7.9, 2.0, "skyddsjordat uttag", font=f, squeeze=0.78)
    for i, t in enumerate(("Die in diesem gerät entstehende", "Röntgenstrahlung ist ausreichend", "adgeschirmt.", "Beschleunigungsspannung max.  24 kV",
                           "Strahlstrom             max. 0.4 mA")):  # fmt: skip
        s.text(1.6, 13.0 + i * 2.7, 1.6, t, font=f, squeeze=0.745)
    return s.done()


def perforated():
    """Base vent under the supply: staggered 2 mm holes in bare steel, 290 x 46 mm."""
    s = Sheet(290, 46, 8, (176, 178, 184))
    for r in range(13):
        for i in range(72):
            x, y = 3 + i * 3.95 + (r % 2) * 1.97, 2.6 + r * 3.25
            s.ring(x, y, 1.0, 1.0, (18, 18, 20), (18, 18, 20))
    return s.done()


def zinc():
    """17.6 x 107 mm slot cover: galvanised sheet, uneven, brighter towards the foot (M/05)."""
    im = art.Image.effect_noise((12, 40), 34).resize((71, 430), art.Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    fine = art.Image.effect_noise((71, 430), 10)
    out = art.Image.new("RGB", im.size)
    px, a, b = out.load(), im.load(), fine.load()
    for y in range(im.height):
        g = 176 + 30 * (y / im.height) ** 1.5
        for x in range(im.width):
            v = g + (a[x, y] - 128) * 0.07 + (b[x, y] - 128) * 0.25 + 12 * math.sin(x / im.width * math.pi)
            out_v = max(0, min(255, round(v)))
            px[x, y] = (out_v - 5, out_v, min(255, out_v + 4))
    return out


INSERT = (84, 88, 95)  # the sockets' dark grey plastic


def vga_face():
    """Three rows of five holes."""
    h = [((i - 2) * 2.29 + dx, z, 0.52) for z, dx in ((1.98, 0.57), (0, -0.57), (-1.98, 0.57)) for i in range(5)]
    return ports.face_art(16.6, 8.6, h, bg=INSERT)


def md6_face():
    r6 = [(-1.3, 2.4), (1.3, 2.4), (-3.2, 0.1), (3.2, 0.1), (-2.1, -2.3), (2.1, -2.3)]
    return ports.face_art(9.6, 9.6, [(x, z, 0.55) for x, z in r6], [(0, 0.3, 1.5, 2.2, (5, 5, 6))], bg=INSERT)


def switch_marks(s):
    s.ring(3.0, 3.0, 2.0, 0.42, (52, 52, 54, 255))
    s.line([(17.0, 0.7), (17.0, 5.3)], 0.5, (52, 52, 54, 255))


# --- keyboard ------------------------------------------------------------------

BIG, SMALL = "Nimbus Sans", "Andale Mono"


def pen(font, cap, x, base, s, squeeze=1.0):
    """Legend item: text with its capitals `cap` mm high, base line `base` mm below the top edge."""

    def fn(d, _x, _y, size, ink):
        k = size / cap
        f = art.font(font, cap * 1.06 * k / 0.72)
        d.text((x * k, base * k), s, font=f, fill=ink, anchor="ls", stroke_width=round(0.11 * k), stroke_fill=ink)

    return ("fn", 0, 0, cap, fn)


def strokes(x, y, paths, w=0.42):
    def fn(d, _x, _y, k, ink):
        for p in paths:
            d.line([((x + a) * k, (y + b) * k) for a, b in p], fill=ink, width=max(1, round(w * k)), joint="curve")

    return ("fn", 0, 0, 1.0, fn)


def tip(x, y, way, ln=4.2, w=0.45):
    """Arrow with a solid head; x, y is its middle. way: l r u d or h (up and left)."""

    def fn(d, _x, _y, k, ink):
        a = {"r": 0, "d": 90, "l": 180, "u": 270, "h": 225}[way]
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))

        def p(u, v):
            return ((x + u * c - v * s) * k, (y + u * s + v * c) * k)

        d.line([p(-ln / 2, 0), p(ln / 2 - 1.2, 0)], fill=ink, width=round(w * k))
        d.polygon([p(ln / 2, 0), p(ln / 2 - 1.7, 0.85), p(ln / 2 - 1.7, -0.85)], fill=ink)

    return ("fn", 0, 0, 1.0, fn)


SHIFT = [[(0, 2.2), (2.0, 0), (4.0, 2.2), (2.9, 2.2), (2.9, 4.6), (1.1, 4.6), (1.1, 2.2), (0, 2.2)]]


def legend(s):
    if not s:
        return ()
    if s == "TAB":
        return (
            tip(18.2, 5.4, "l", 4.0),
            strokes(16.0, 3.6, [[(0, 0), (0, 3.6)]]),
            tip(18.2, 10.0, "r", 4.0),
            strokes(20.4, 8.2, [[(0, 0), (0, 3.6)]]),
        )
    if s == "CAPS":
        ring = [(2.0 + 1.75 * math.cos(math.pi * i / 12), 3.4 + 2.0 * math.sin(math.pi * i / 12)) for i in range(25)]
        bow = [(2.0 + 1.0 * math.cos(math.pi * i / 8), 1.6 - 1.4 * math.sin(math.pi * i / 8)) for i in range(9)]
        return (
            strokes(
                1.0,
                4.2,
                [ring, bow, [(1.2, 2.5), (2.8, 2.5)], [(2.0, 2.5), (2.0, 4.5)], [(1.2, 4.5), (2.8, 4.5)]],
                0.36,
            ),
        )
    if s == "SHIFT":
        return (strokes(1.0, 4.6, SHIFT),)
    if s == "BKSP":
        return (tip(3.0, 6.4, "l"),)
    if s == "ENTER":
        return (tip(3.0, 6.6, "l"), strokes(4.4, 5.2, [[(0, 1.4), (0.5, 1.4), (0.5, 0)]]))
    if s[:2] == "w:":  # small words, one or two lines, an arrow after "Pag"
        t = s[2:].split("|")
        out = [pen(SMALL, 2.35, 0.9, 7.3 + 3.7 * i, v.rstrip("^v")) for i, v in enumerate(t)]
        if t[0][-1] in "^v":
            out.append(tip(8.7, 6.2, "u" if t[0][-1] == "^" else "d", 3.6))
        return tuple(out)
    if s[:2] == "a:":
        return (tip(3.2, 6.4, s[2]),)
    if s[:2] == "n:":  # numeric pad: figure, then its second meaning
        n, sub = s[2:].split("|")
        out = [pen(BIG, 4.4, 0.9, 5.8, n)]
        if sub in ("l", "r", "u", "d", "h"):
            out.append(tip(2.6, 9.9, sub, 3.8))
        elif sub:
            out.append(pen(SMALL, 2.2, 0.9, 11.0, sub.rstrip("^v")))
            if sub[-1] in "^v":
                out.append(tip(8.2, 10.0, "u" if sub[-1] == "^" else "d", 3.4))
        return tuple(out)
    if s[:2] == "m:":
        return (pen(BIG, 4.6, 1.6, 8.2, s[2:]),)
    if "\n" in s:
        a, b = s.split("\n")
        return (pen(BIG, 4.0, 0.9, 5.4, a), pen(BIG, 4.0, 0.9, 11.4, b))
    return (pen(BIG, 4.1, 0.9, 6.0, s),)


def artwork(a):
    out = {}
    at = art.Atlas(4096, 2048, bg=(30, 31, 34, 255), pad=6)
    dt = art.Atlas(2048, 1024, pad=6)
    bt = art.Atlas(2048, 1024, bg=(*ALU, 255), pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("monlabel", label_monitor())
    put("baselabel", label_base())
    put("perf", perforated())
    put("rearlabel", label_rear())
    put("warning", label_warning())
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25), bg=INSERT))
    put("de9", ports.face_art(17.3, 8.7, ports.rows(9)))
    put("vga", vga_face())
    put("md6", md6_face())
    put("zinc", zinc())
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/dp_plates.png")
    put("unit", badge_unit(), bt)
    put("small", badge_small(), bt)
    bt.im.convert("RGB").save(f"{a}/dp_badges.png")
    signs = {"s_keyboard": (13, 7.4, sign_keyboard), "s_mouse": (5.8, 9, sign_mouse), "s_printer": (9.4, 7.2, sign_printer),
             "s_serial": (14.6, 6.4, sign_serial), "s_display": (8, 6.4, sign_display), "s_mains": (9.4, 4, sign_mains),
             "s_lock": (5.4, 6.4, sign_lock), "s_unlock": (7.4, 6.4, lambda s: sign_lock(s, True)), "s_disk": (4, 6.4, sign_disk),
             "s_sun": (8, 8, sign_sun), "s_contrast": (6, 6, sign_contrast), "oval": (57, 15.5, oval_rear)}  # fmt: skip
    for n, (w, h, f) in signs.items():
        put(n, moulded(w, h, f), dt)
    for n in "1234":
        put("s_" + n, moulded(5, 6.4, lambda s, n=n: s.text(2.5, 5.4, 4.4, n, W, anchor="ms")), dt)
    s = Sheet(20, 6, 16, (52, 52, 54, 0), "RGBA")
    switch_marks(s)
    put("switch", s.done(), dt)
    put("ms", moulded(23, 4.6, lambda s: s.text(0.6, 3.7, 2.6, "MICROSOFT", W, squeeze=1.02), 24), dt)
    s = Sheet(4, 4, 20, (40, 42, 44, 0), "RGBA")
    s.line([(0.5, 2), (3.5, 2)], 0.75, (40, 42, 44, 255))
    s.line([(2, 0.5), (2, 3.5)], 0.75, (40, 42, 44, 255))
    put("cross", s.done(), dt)
    for n in ("[", "]", "@", "#", "R Sist", "Inter"):
        t = art.text(n, BIG, 90, (40, 60, 120) if len(n) == 1 else (34, 33, 32), 4)
        put("f_" + n, t.resize((max(1, t.width // 2), t.height // 2), art.Image.LANCZOS), dt)
    dt.im.save(f"{a}/dp_decals.png")

    import keyboard as kb

    from machines import deskpro386_kbd

    out["keys"] = kb.legends(
        deskpro386_kbd.layout(), f"{a}/dp_keys.png", (34, 33, 32), BIG, deskpro386_kbd.TOP, 7.8, (2048, 1024)
    )
    return out
