"""Faces of the Ultra 20's connectors, drawn from close-ups.

Rear sockets, card bracket, power inlet, fan label: Ultra20_rear_zoom.jpg (Sun System Handbook).
USB plug: photographs of a Type 7 keyboard's own cable. Pin counts and pitches: the connector
standards (HD-15 2.29 mm, DVI-I 1.905 mm, USB A, 8P8C 1.02 mm, mini-DIN).
"""

import math

import art
import sun_mark

K = 20  # pixels a mm


class Face:
    """Drawing in mm from the centre, x to the right and z up as the viewer sees it."""

    def __init__(self, w, h, bg, k=K):
        self.w, self.h, self.k = w, h, k
        self.im = art.Image.new("RGBA", (round(w * k * 2), round(h * k * 2)), bg if len(bg) == 4 else (*bg, 255))
        self.d = art.ImageDraw.Draw(self.im)

    def q(self, x, z):
        return (x + self.w / 2) * self.k * 2, (self.h / 2 - z) * self.k * 2

    def box(self, x, z, w, h, c, r=0.0):
        a, b = self.q(x - w / 2, z + h / 2), self.q(x + w / 2, z - h / 2)
        self.d.rounded_rectangle((*a, *b), r * self.k * 2, fill=c)

    def dot(self, x, z, r, c, line=None):
        a, b = self.q(x - r, z + r), self.q(x + r, z - r)
        self.d.ellipse((*a, *b), fill=c, outline=line, width=round(0.12 * self.k * 2))

    def poly(self, pts, c):
        self.d.polygon([self.q(*p) for p in pts], fill=c)

    def line(self, pts, c, t):
        self.d.line([self.q(*p) for p in pts], fill=c, width=round(t * self.k * 2), joint="curve")

    def text(self, s, x, z, mm, c, spec="Lato:bold"):
        self.d.text(self.q(x, z), s, font=art.font(spec, mm * self.k * 2 * 1.36), fill=c, anchor="mm")

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)


def dvi():
    f = Face(25.4, 7.8, (231, 226, 212))
    hole, lip = (52, 38, 26), (196, 186, 164)
    for c in range(8):
        for r in (-1, 0, 1):
            x, z = -4.1 + 1.905 * c, 1.8 * r
            f.box(x, z, 1.35, 1.35, lip, 0.2)
            f.box(x, z, 1.0, 1.0, hole, 0.15)
    f.box(-8.9, 0, 5.2, 0.55, hole, 0.1)
    f.box(-8.9, 0, 0.5, 4.6, (120, 100, 78), 0.1)
    for x in (-10.2, -7.6):
        for z in (-1.35, 1.35):
            f.box(x, z, 1.3, 1.3, lip, 0.2)
            f.box(x, z, 0.95, 0.95, hole, 0.15)
    return f.done()


def vga():
    f = Face(7.0, 15.6, (84, 112, 192))
    for c, n in ((-1, 0), (0, -1.15), (1, 0)):
        for r in range(5):
            f.dot(1.98 * c, 4.7 - 2.29 * r + n, 0.62, (66, 90, 164))
            f.dot(1.98 * c, 4.7 - 2.29 * r + n, 0.5, (18, 20, 34))
    return f.done()


def rj45():
    f = Face(12.6, 14.0, (26, 26, 30))
    f.box(1.6, 0, 5.4, 10.4, (36, 38, 48), 0.3)
    f.box(1.3, -0.4, 3.0, 5.6, (38, 46, 84), 0.8)
    for i in range(8):
        z = 3.57 - 1.02 * i
        f.box(-3.4, z, 4.2, 0.45, (122, 100, 58))
        f.box(-1.5, z, 0.5, 0.6, (196, 194, 186))
    f.box(4.9, 0, 1.8, 6.4, (12, 12, 14), 0.2)
    f.box(5.7, 0, 0.35, 13, (160, 156, 146))
    return f.done()


def usb(white):
    """A receptacle standing on its end; the tongue is on the right, its contacts face left."""
    f = Face(5.0, 12.4, (44, 40, 34) if white else (18, 18, 20))
    f.box(1.0, 0, 1.9, 11.2, (222, 221, 216) if white else (36, 36, 40), 0.2)
    for z in (3.5, 1.25, -1.25, -3.5):
        f.box(-0.35, z, 0.7, 1.1, (176, 140, 74) if white else (92, 82, 60), 0.1)
    for z in (4.4, -4.4):
        f.box(-1.9, z, 0.5, 1.9, (150, 142, 124) if white else (70, 68, 64), 0.1)
    return f.done()


def svideo():
    f = Face(9.4, 9.4, (24, 24, 26))
    f.dot(0, 0, 4.6, (38, 38, 41))
    f.box(0, 2.2, 1.9, 1.7, (8, 8, 9), 0.1)
    for x, z in ((-2.4, 0.7), (2.4, 0.7), (-1.6, -1.6), (1.6, -1.6), (0, -0.4), (-2.9, -0.9), (2.9, -0.9)):
        f.dot(x, z, 0.5, (8, 8, 9))
    for x in (-3.9, 3.9):
        f.box(x, 1.6, 0.9, 0.8, (8, 8, 9))
    return f.done()


def cross(k=20):
    """Phillips recess in a nickel screw head."""
    f = Face(5.0, 5.0, (188, 189, 190), k)
    f.dot(0, 0, 1.75, (150, 151, 152))
    for w, h in ((3.0, 0.7), (0.7, 3.0)):
        f.box(0, 0, w, h, (44, 44, 46), 0.1)
    f.dot(0, 0, 0.6, (28, 28, 30))
    return f.done()


def fan_label():
    """Delta AFB0912 label, upside down as the fan is mounted. No serial or date codes."""
    f = Face(30, 30, (186, 188, 192), 10)
    k = (52, 53, 56)
    f.text("DELTA ELECTRONICS, INC.", 0, 8.6, 1.35, k)
    f.text("MADE IN CHINA", 0, 10.9, 1.2, k)
    f.text("DC BRUSHLESS", 0, -4.6, 1.8, k)
    f.text("MODEL", -9.6, -1.4, 1.2, k)
    f.text("AFB0912HH", 1.6, -1.5, 2.5, k)
    f.text("CE", -6.8, 3.6, 4.2, k, "Lato:black")
    f.text("UL", 0.6, 3.6, 3.4, k, "Lato:black")
    f.poly([(5.6, 1.9), (10.6, 1.9), (8.1, 5.9)], k)
    f.poly([(7.0, 2.6), (9.2, 2.6), (8.1, 4.5)], (186, 188, 192))
    f.poly([(-3.2, -7.4), (3.2, -7.4), (0, -12.4)], k)
    f.dot(0, -9.0, 1.1, (186, 188, 192))
    return f.done().rotate(180)


def rocker(sign):
    """Glyphs of the mains switch, light on nothing."""
    f = Face(6, 6, (190, 194, 200, 0))
    c = (190, 194, 200, 255)
    if sign == "I":
        f.box(0, 0, 0.55, 3.6, c)
    else:
        f.dot(0, 0, 1.7, c)
        f.dot(0, 0, 1.25, (190, 194, 200, 0))
    return f.done()


def usb_grip():
    """Moulded panel, trident and two dots on the flat of the keyboard's USB plug."""
    f = Face(12, 22, (98, 100, 100, 0), 12)
    c, h = (104, 106, 107, 230), (222, 223, 221, 230)
    for o, col in ((0.18, h), (0.0, c)):
        z0, z1, x = 9.4 - o, -4.8 - o, 4.6
        f.line([(-x + o, z0), (x + o, z0), (x + o, z1), (-x + o, z1), (-x + o, z0)], col, 0.3)
        f.line([(o, -2.6 - o), (o, 6.4 - o)], col, 0.7)
        f.poly([(-1.1 + o, 6.0 - o), (1.1 + o, 6.0 - o), (o, 8.2 - o)], col)
        f.line([(o, -0.8 - o), (-2.5 + o, 1.4 - o), (-2.5 + o, 3.4 - o)], col, 0.6)
        f.line([(o, 0.6 - o), (2.5 + o, 2.6 - o), (2.5 + o, 4.2 - o)], col, 0.6)
        f.dot(o, -3.0 - o, 1.25, col)
        f.dot(-2.5 + o, 3.8 - o, 0.95, col)
        f.box(2.5 + o, 4.6 - o, 1.7, 1.7, col)
    for x in (-3, 3):
        f.dot(x, -7.6, 0.42, (58, 60, 62, 255))
    return f.done()


def eye(f, x, z, s, green=(118, 185, 0), pale=(240, 242, 240)):
    """nVidia's eye: a green field on the right, half-rings on the left."""
    f.box(x + 1.0 * s, z, 3.2 * s, 3.4 * s, green)
    for r, c in ((1.75, green), (1.35, pale), (0.95, green), (0.45, pale)):
        f.d.ellipse((*f.q(x - r * 1.35 * s, z + r * s), *f.q(x + r * 1.35 * s, z - r * s)), fill=c)
    f.box(x + 1.55 * s, z + 1.2 * s, 2.1 * s, 1.0 * s, green)


def nv_hub():
    f = Face(24, 24, (24, 24, 25), 9)
    f.dot(0, 0, 10.6, (30, 30, 31), (96, 98, 96))
    eye(f, 0, 2.2, 1.9)
    f.text("nVIDIA", 0, -4.2, 2.6, (226, 228, 226), "Lato:bold:italic")
    return f.done()


def nv_badge():
    f = Face(24, 27, (232, 233, 236), 10)
    eye(f, 0, 7.6, 1.8)
    f.text("nVIDIA.", 0, 1.8, 2.5, (40, 40, 42), "Lato:medium:italic")
    f.poly([(-12, -1.2), (12, -1.2), (12, -13.5), (-12, -13.5)], (30, 52, 142))
    f.d.ellipse((*f.q(-13, 0.6), *f.q(13, -3.2)), fill=(232, 233, 236))
    f.text("Quadro", 0, -5.6, 3.5, (242, 243, 246), "Lato:black")
    f.text("FX", 0, -9.9, 3.7, (242, 243, 246), "Lato:black:italic")
    return f.done()


OPAQUE = {
    "dvi": dvi, "vga": vga, "rj": rj45, "usbk": lambda: usb(False), "usbw": lambda: usb(True), "svid": svideo,
    "cross": cross, "fanlbl": fan_label,
}  # fmt: skip
CLEAR = {"swi": lambda: rocker("I"), "swo": lambda: rocker("O"), "grip": usb_grip}


def shine(px):
    """The front badge: raised silver mark, lit from above on the left, on speckled slate."""
    b = sun_mark.brand(px, (0, 0, 0))
    return b, math.ceil(px * 0.018)
