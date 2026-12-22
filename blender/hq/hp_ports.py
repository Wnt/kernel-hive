"""HP Visualize B160L: rear panel, connectors, plugs, badge and stickers.

Sources. Photo numbers are the project's reference folder (sellers' pictures, not in the repo);
the machine in them is the B180L, the same case with another number on the badge.

  whole plate, holes and slots   900157268690/08 and /09, straightened with six and seven shared points
                                 against /07; hole centres measured from the straightened pictures
  port row in its tray           126075050753/09: spacing set by the 47.04, 33.32 and 24.99 mm screw
                                 pitches of its D connectors; row order and legends, same photo
  SCSI recess, orange label      126075050753/09; screw between the sockets, same
  monitor socket                 126075050753/09: three rows of ten contacts and a cross block (EVC)
  card slots, mains inlet        900157268690/09
  handle, thumbscrews, loop      900157268690/07 to /09
  rating table, ESD mark         900157268690/09; the Swedish earthing note is left out as a local label
  badge, PA-RISC sticker         126075050753/07; the number is changed from B180L to B160L
ESTIMATED depth of the port tray (17 mm, from its parallax between two photos), depth of the SCSI
          recess and of the card bay; every plug (no photo of this machine with its cords on: PS/2,
          EVC and IEC plugs have their standard sizes); the monitor's whole rear face.
"""

import math

import art
import geo
import ports as pt
from parts import mark

W, D = 445.0, 452.0
Y = D / 2 + 0.7  # face of the plate
TRAY = Y - 17.0  # face of the recessed port panel
INK = (38, 38, 42)
CHAR = (40, 43, 54)
TEAL = (24, 142, 130)
SWATCH = {
    "dark": "#19191b", "black": "#101012", "gold": "#a8853c", "brass": "#b98a4c", "led": "#a6d420",
    "cable": "#a5a49e", "blue": "#2583b8", "strip": "#b9b8b4", "copper": "#c07a3a",
}  # fmt: skip


# --- art stage -------------------------------------------------------------


class Sheet:
    """Drawing in panel millimetres as seen from behind: x grows to the left."""

    def __init__(self, x0, z0, x1, z1, k, bg=None):
        self.box, self.k = (x0, z0, x1, z1), k
        size = (round((x0 - x1) * k), round((z1 - z0) * k))
        self.im = art.Image.new("RGBA", size, (*(bg or INK), 255 if bg else 0))
        self.d = art.ImageDraw.Draw(self.im)

    def at(self, x, z):
        return (self.box[0] - x) * self.k, (self.box[3] - z) * self.k

    def line(self, *pts, t=0.3, c=INK):
        self.d.line([self.at(*p) for p in pts], fill=(*c, 255), width=max(1, round(t * self.k)), joint="curve")

    def text(self, s, x0, x1, z, cap, bold=True, c=INK):
        """`s` between x0 and x1 with capitals `cap` tall, baseline at z."""
        f = art.font("Helvetica:style=Bold" if bold else "Helvetica:style=Regular", 200)
        a, b, e, g = f.getbbox(s, anchor="ls")
        pic = art.Image.new("L", (e - a + 8, g - b + 8))
        art.ImageDraw.Draw(pic).text((4 - a, 4 - b), s, font=f, fill=255, anchor="ls")
        q = cap * self.k / 143.5  # Helvetica's capitals are 0.7175 em
        pic = pic.resize((round((x0 - x1) * self.k), max(1, round(pic.height * q))), art.Image.LANCZOS)
        x, y = self.at(x0, z)
        self.im.paste((*c, 255), (round(x), round(y + (b - 4) * q)), pic)

    def dot(self, x, z, r, c=INK):
        u, v = self.at(x, z)
        self.d.ellipse((u - r * self.k, v - r * self.k, u + r * self.k, v + r * self.k), fill=(*c, 255))

    def rect(self, x0, z0, x1, z1, r=0.2, fill=INK, line=None, t=0.25):
        a, b = self.at(x0, z1), self.at(x1, z0)
        self.d.rounded_rectangle((*a, *b), r * self.k, fill=(*fill, 255) if fill else None,
                                 outline=(*line, 255) if line else None, width=max(1, round(t * self.k)))  # fmt: skip

    def poly(self, *pts, c=INK):
        self.d.polygon([self.at(*p) for p in pts], fill=(*c, 255))


SCSI = (188.0, 89.6, 68.0, 95.6)
LEGEND = (166.0, 60.2, -60.0, 67.6)


def scsi_legend(k=11):
    s = Sheet(*SCSI, k)
    s.line((185.5, 91.4), (185.5, 93.7), (184.9, 94.2), (134.4, 94.2))
    s.line((118.6, 94.2), (71.6, 94.2), (71.0, 93.7), (71.0, 91.4))
    s.text("Narrow - S.E.", 170.3, 154.9, 90.7, 1.7)
    s.text("Wide", 99.4, 94.0, 90.7, 1.7)
    s.text("SCSI", 127.4, 121.0, 92.9, 2.0)
    s.line((130.2, 95.2), (132.3, 93.4), (130.2, 91.6), t=0.35)  # the diamond with its arrow
    s.line((130.2, 95.2), (129.3, 94.4), t=0.35)
    s.line((130.2, 91.6), (129.3, 92.4), t=0.35)
    s.line((131.0, 93.4), (128.9, 93.4), t=0.5)
    s.poly((129.4, 94.0), (129.4, 92.8), (128.4, 93.4))
    return s.im


def port_legend(k=9):
    s = Sheet(*LEGEND, k)
    s.text("Line In", 163.0, 154.8, 64.9, 1.9)
    s.dot(152.6, 65.8, 1.1)
    s.dot(148.3, 65.8, 1.1)
    s.text("Line Out", 146.2, 136.3, 64.9, 1.9)
    s.line((135.4, 65.8), (131.4, 65.8), t=0.2)
    s.text("Audio", 130.6, 123.0, 64.9, 2.0)
    s.poly((155.8, 63.6), (144.4, 63.6), (145.0, 60.9), (155.2, 60.9))  # the D of the parallel port
    s.rect(141.6, 61.7, 139.0, 64.1, 0.2, None, INK)  # printer: sheet over a tray
    s.line((141.0, 63.4), (139.8, 63.4), t=0.18)
    s.line((141.0, 62.7), (139.8, 62.7), t=0.18)
    s.line((142.2, 61.8), (142.2, 60.8), (138.4, 60.8), (138.4, 61.8), t=0.28)
    s.line((138.0, 62.0), (131.4, 62.0), t=0.2)
    s.text("Parallel", 130.5, 120.6, 61.2, 2.0)
    s.rect(106.4, 61.6, 102.2, 65.6, 0.4, None, INK, 0.25)  # monitor
    s.rect(105.8, 62.6, 102.8, 65.0, 0.2)
    s.line((105.2, 61.1), (103.4, 61.1), t=0.35)
    s.text("Monitor", 100.8, 91.0, 62.2, 2.0)
    s.text("TOC", 84.0, 78.8, 62.4, 2.0)
    s.line((78.0, 63.4), (76.6, 63.4), (76.2, 63.0), (76.2, 60.6), t=0.2)
    s.line((70.6, 65.9), (69.6, 65.9), (69.0, 65.2), t=0.18)  # mouse
    s.rect(68.9, 64.5, 65.6, 66.6, 0.4, None, INK, 0.22)
    s.line((67.6, 66.6), (67.6, 64.5), t=0.18)
    s.line((68.9, 65.5), (67.6, 65.5), t=0.18)
    s.rect(69.4, 60.8, 65.6, 63.4, 0.3, None, INK, 0.22)  # keyboard
    for i in range(5):
        for j in range(2):
            s.dot(68.8 - 0.65 * i, 62.8 - 0.65 * j, 0.17)
    s.line((68.2, 61.4), (66.7, 61.4), t=0.25)
    s.dot(63.0, 65.6, 1.15)
    s.dot(63.0, 62.1, 1.15)
    s.text("Mouse", 60.8, 52.6, 64.8, 1.95)
    s.text("Keyboard", 60.8, 48.0, 61.3, 1.95)
    s.line((41.2, 60.9), (41.2, 63.0), (40.8, 63.4), (28.6, 63.4), t=0.2)
    s.text("LAN-TP", 39.0, 31.0, 60.9, 1.75)
    s.line((26.9, 62.4), (10.6, 62.4), t=0.2)
    s.dot(26.9, 62.4, 0.6)
    for x, z in ((22.8, 64.7), (13.9, 64.7), (18.7, 61.0)):
        s.line((x, 62.4), (x, z), t=0.2)
        s.dot(x, z, 0.6)
    s.text("LAN", 20.6, 15.8, 64.3, 1.95)
    s.line((9.6, 63.4), (-1.6, 63.4), (-2.0, 63.0), (-2.0, 60.9), t=0.2)
    s.text("LAN-AUI", 9.0, 0.4, 60.9, 1.75)
    for n, z in (("1", 64.4), ("2", 61.2)):
        s.poly((-42.4, z + 2.3), (-46.8, z + 2.3), (-46.4, z), (-42.8, z))
        s.text(n, -44.2, -45.0, z + 0.45, 1.4, True, (205, 203, 196))
    s.text("Serial", -48.8, -56.0, 62.4, 1.9)
    return s.im


def rating(k=16):
    s = Sheet(0, 0, -16.6, 29, k)
    s.rect(-0.3, 0.3, -16.3, 28.7, 1.4, None, INK, 0.3)
    for z in (24.4, 17.2, 11.6, 6.0):
        s.line((-0.3, z), (-16.3, z), t=0.28)
    s.line((-8.6, 17.2), (-8.6, 0.3), t=0.28)
    s.text("~AC LINE 1", -1.6, -13.0, 25.7, 1.6)
    s.dot(-14.2, 26.4, 0.85)
    s.dot(-14.2, 26.4, 0.45, (196, 192, 181))
    s.line((-13.4, 25.4), (-15.0, 27.4), t=0.22)
    s.text("50-60Hz", -4.3, -12.2, 21.6, 1.35, False)
    s.text("300W MAX", -3.2, -13.4, 18.6, 1.35, False)
    s.text("~ACV", -2.0, -7.2, 13.6, 1.45)
    s.text("A MAX", -9.4, -15.6, 13.6, 1.45)
    s.text("100-120", -1.4, -7.7, 8.2, 1.25, False)
    s.text("5.0 A", -10.4, -14.6, 8.2, 1.35, False)
    s.text("220-240", -1.4, -7.7, 2.6, 1.25, False)
    s.text("3.0 A", -10.4, -14.6, 2.6, 1.35, False)
    return s.im


def esd(k=13):
    s = Sheet(0, 0, -18.4, 19.4, k)
    pale = (196, 192, 181)
    s.poly((-8.2, 19.2), (-1.8, 8.6), (-14.6, 8.6))
    s.line((-2.6, 15.0), (-14.6, 15.0), t=0.7, c=pale)
    s.line((-11.6, 13.6), (-7.2, 9.0), t=1.6, c=pale)  # the reaching hand
    for i in range(3):
        s.line((-6.0 - i, 12.6 - 0.6 * i), (-7.4 - i, 10.6 - 0.4 * i), t=0.55, c=pale)
    s.line((-12.6, 15.6), (-9.4, 12.2), t=0.6, c=pale)
    for i, (t, w) in enumerate((("ELECTROSTATIC", 17.6), ("SENSITIVE", 11.0), ("DEVICES INSIDE", 16.8))):
        s.text(t, -0.4, -0.4 - w, 5.6 - 2.6 * i, 1.55)
    return s.im


def lan_label(k=16):
    s = Sheet(0, 0, -15.4, 9.0, k)
    s.rect(0, 0, -15.4, 9.0, 1.8, (228, 228, 224))
    s.text("10BT/", -3.4, -12.4, 5.2, 2.5, False)
    s.text("100BTX", -1.6, -13.8, 1.6, 2.5, False)
    return s.im


def orange(k=12):
    s = Sheet(0, 0, -49.4, 7.2, k, (232, 122, 84))
    s.text("ULTRA WIDE-SE SCSI", -10.4, -40.4, 2.6, 2.1, True, (104, 52, 44))
    return s.im


def mono(s, h, spec, c, w):
    """A word `h` pixels tall and `w` wide, ink to ink."""
    f = art.font(spec, 300)
    pic = art.Image.new("L", (300 * len(s) + 200, 600))
    art.ImageDraw.Draw(pic).text((100, 100), s, font=f, fill=255)
    pic = pic.crop(pic.getbbox()).resize((round(w), round(h)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", pic.size, (*c, 0))
    out.putalpha(pic)
    return out


def shear(pic, k):
    w = round(pic.width + k * pic.height)
    return pic.transform((w, pic.height), art.Image.AFFINE, (1, k, -k * pic.height, 0, 1, 0), art.Image.BICUBIC)


def badge(model, logo, k=24, w=71.0, h=10.2):
    """Raised plate: charcoal logo, the maker's name in a wide grotesque, VISUALIZE with its teal eye."""
    s = 2
    q = k * s
    im = art.Image.new("RGBA", (round(w * q), round(h * q)), (206, 205, 201, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(120, 119, 115), width=round(0.22 * q))
    pic = logo(round(6.9 * q), CHAR).resize((round(12.2 * q), round(6.9 * q)), art.Image.LANCZOS)
    im.alpha_composite(pic, (round(2.4 * q), round(1.65 * q)))
    wide = "Helvetica:style=Bold"
    for t, x, y, ww in (("HEWLETT", 16.4, 1.75, 21.6), ("PACKARD", 16.4, 5.25, 21.2)):
        im.alpha_composite(mono(t, 2.9 * q, wide, CHAR, ww * q), (round(x * q), round(y * q)))
    # VISUALIZE: slanted, a tall V, the Z an eye between two teal arcs
    x, base, cap = 43.6, 4.95, 2.45
    for t, ww, hh in (("V", 3.5, 3.2), ("I", 0.62, cap), ("S", 2.3, cap), ("U", 2.4, cap), ("A", 2.8, cap),
                      ("L", 1.9, cap), ("I", 0.62, cap), ("*", 2.9, cap), ("E", 2.1, cap)):  # fmt: skip
        if t == "*":
            cx, cy, r = (x + 1.5) * q, (base - cap / 2) * q, 1.25 * q
            box = (cx - r * 1.1, cy - r, cx + r * 1.1, cy + r)
            d.arc(box, 200, 335, fill=(70, 160, 172, 255), width=round(0.42 * q))
            d.arc(box, 20, 155, fill=(70, 160, 172, 255), width=round(0.42 * q))
            d.ellipse((cx - 0.28 * q, cy - 0.28 * q, cx + 0.28 * q, cy + 0.28 * q), fill=(*CHAR, 255))
        else:
            g = shear(mono(t, hh * q, wide, CHAR, ww * q), 0.2)
            y = base - cap + (0 if t == "V" else 0)
            im.alpha_composite(g, (round(x * q), round((y if t != "V" else base - cap) * q)))
        x += ww + 0.42
    im.alpha_composite(
        mono(model, 2.35 * q, "Helvetica Neue:style=Light", (112, 142, 148), 13.4 * q),
        (round(50.4 * q), round(6.1 * q)),
    )
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def parisc(k=36, w=12.4, h=11.6):
    """PA-RISC POWERED sticker: three white arches sweep out of a teal block."""
    n = 4
    q = k * n / 58.0  # traced in the photo's own units, 58 wide
    im = art.Image.new("RGB", (round(w * k * n), round(h * k * n)), (201, 201, 200))
    d = art.ImageDraw.Draw(im)
    white, u = (201, 201, 200), w * q

    def p(x, y):
        return x / 100 * w * k * n, y / 100 * w * k * n

    d.polygon([p(*v) for v in ((33, 9), (74, 9), (74, 47), (60, 47), (33, 47))], fill=TEAL)

    def arch(x0, y0, xm, ym, x1, y1, t, c):
        up, lo = [], []
        for i in range(25):
            f = i / 24
            x = (1 - f) ** 2 * x0 + 2 * f * (1 - f) * xm + f * f * x1
            y = (1 - f) ** 2 * y0 + 2 * f * (1 - f) * ym + f * f * y1
            g = t * math.sin(min(1, f * 1.25) * math.pi / 2)
            up.append(p(x, y))
            lo.append(p(x + 0.1 * g, y + g))
        d.polygon(up + lo[::-1], fill=c)

    # teal sweeps, then the white between them
    arch(20, 34, 32, 13, 52, 12, 9, TEAL)
    arch(22, 36, 38, 15, 58, 15, 9.5, white)
    d.ellipse((*p(54, 15), *p(68, 26)), fill=white)
    arch(16, 49, 32, 22, 55, 22.5, 7, TEAL)
    arch(17.5, 50, 36, 29, 54, 28.5, 9.5, white)
    d.ellipse((*p(50, 28.5), *p(64, 40)), fill=white)
    arch(13, 63, 28, 36, 51, 35.5, 7.5, TEAL)
    arch(15, 63, 34, 44, 56, 42.5, 12, white)
    d.polygon([p(*v) for v in ((61, 30), (74, 26), (74, 47), (60, 47), (57, 41), (63, 38))], fill=TEAL)
    del u
    ink, spec = (30, 78, 76), "Helvetica:style=Bold"
    x = 13.5
    for t, ww in (("P", 9.6), ("A", 11), ("-", 5), ("R", 10.4), ("I", 3), ("S", 9.6), ("C", 10)):
        hh = 1.8 if t == "-" else 9.2
        g = mono(t, hh / 100 * w * k * n, spec, ink, ww / 100 * w * k * n)
        at = p(x, 66 + (4 if t == "-" else 0))
        im.paste(g, (round(at[0]), round(at[1])), g)
        if t in "RISC":  # these four are outlines
            i = mono(t, (hh - 2.0) / 100 * w * k * n, spec, white, (ww - (1.6 if t == "I" else 2.4)) / 100 * w * k * n)
            j = p(x + (0.8 if t == "I" else 1.2), 67)
            im.paste(i, (round(j[0]), round(j[1])), i)
        x += ww + 2.2
    x = 14
    for t in "POWERED":
        g = mono(t, 5.4 / 100 * w * k * n, spec, ink, 6.6 / 100 * w * k * n)
        im.paste(g, tuple(round(v) for v in p(x, 80)), g)
        x += 11.1
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def cross(px=90):
    im = art.Image.new("RGBA", (px, px), (20, 20, 22, 0))
    d = art.ImageDraw.Draw(im)
    c, a, b = px / 2, px * 0.42, px * 0.09
    d.rounded_rectangle((c - a, c - b, c + a, c + b), b * 0.6, fill=(20, 20, 22, 255))
    d.rounded_rectangle((c - b, c - a, c + b, c + a), b * 0.6, fill=(20, 20, 22, 255))
    return im


def evc_art():
    pins = [(-10.6 + 1.9 * i, 1.9 * (1 - j), 0.42) for i in range(10) for j in range(3)]
    slots = [(9.6, 0, 5.6, 0.5, (8, 8, 9)), (9.6, 0, 0.5, 5.6, (8, 8, 9))]
    pins += [(9.6 + 1.6 * a, 1.6 * b, 0.45) for a in (-1, 1) for b in (-1, 1)]
    return pt.face_art(25.6, 8.7, pins, slots)


def prints(put, opaque, logo, model):
    """`put` fills the transparent atlas, `opaque` the print sheet."""
    put("scsi", scsi_legend())
    put("rear", port_legend())
    put("ac", rating())
    put("esd", esd())
    put("cross", cross())
    put("lan", lan_label())
    for s in "12":
        put(s, art.text(s, "Helvetica:style=Bold", 110, (24, 24, 27), 2))
    opaque("bunit", badge(model, logo))
    opaque("parisc", parisc())
    opaque("orange", orange())
    opaque("evc", evc_art())
    opaque("db25", pt.face_art(39.3, 8.7, pt.rows(25)))
    opaque("da15", pt.face_art(25.6, 8.7, pt.rows(15)))
    opaque("hd50", pt.comb_art(34, 6.6, 25))
    opaque("hd68", pt.comb_art(45.6, 6.6, 34))
    opaque("minidin", pt.minidin_art(9.6, 6))


# --- geometry --------------------------------------------------------------


def _row(x, z, n, step, small=(), r=2.75):
    return [(x - i * step, z, 2.25 if i in small else r) for i in range(n)]


HOLES = [
    *_row(58.9, 104.5, 3, 8.0), *_row(18.7, 104.6, 11, 8.12),
    *_row(46.7, 97.8, 2, 8.0), *_row(22.7, 97.8, 11, 8.09, (4, 9)),
    *_row(42.5, 91.1, 14, 8.03, (4, 9)), *_row(38.4, 84.5, 13, 8.0, (7, 12)),
    *_row(42.2, 78.0, 14, 7.96), *_row(38.0, 71.3, 13, 7.92),
    *((x, z, 2.75) for x, z in ((184.4, 105.1), (145.4, 105.1), (99.0, 104.5), (86.4, 104.5), (92.3, 99.6), (79.9, 99.6))),
    # beside the mains block
    *_row(-125.4, 51.5, 8, 7.72), *_row(-129.2, 45.8, 8, 7.76, (0, 4)), *_row(-125.2, 40.0, 8, 7.72),
    *_row(-128.8, 34.4, 8, 7.72, (3, 6)), *_row(-125.0, 28.6, 8, 7.68), *_row(-128.4, 22.9, 8, 7.68, (4,)),
    *(h for i, h in enumerate(_row(-124.6, 17.3, 8, 7.63)) if i != 6),
    # right edge
    *((x, z, r) for x, z, r in (
        (-199.8, 87.3, 2.75), (-208.0, 87.5, 2.25), (-203.0, 80.5, 2.75), (-211.1, 80.5, 2.75), (-198.0, 74.0, 2.75),
        (-206.1, 74.0, 2.75), (-214.2, 74.0, 2.75), (-201.2, 67.4, 2.75), (-209.2, 67.4, 2.75), (-204.2, 60.8, 2.75),
        (-212.3, 60.8, 2.75), (-207.3, 54.3, 2.75), (-194.5, 47.9, 2.75), (-202.5, 47.9, 2.25), (-210.3, 47.9, 2.75),
        (-197.7, 41.5, 2.75), (-192.9, 35.1, 2.75), (-200.7, 35.1, 2.75), (-196.0, 28.9, 2.75))),
    # the small ones at the left edge
    *((x, z, 1.55) for x, z in (
        (211.6, 85.0), (210.8, 79.2), (209.9, 73.4), (209.0, 67.7), (208.2, 62.0), (198.0, 62.0), (187.6, 62.0),
        (202.7, 59.2), (192.3, 59.2), (207.3, 56.3), (197.1, 56.3), (201.8, 53.6), (191.6, 53.5), (206.5, 50.7),
        (196.3, 50.7), (201.1, 47.9), (190.8, 48.1), (195.5, 45.2), (190.1, 42.5), (194.8, 39.7), (189.3, 36.9),
        (188.7, 31.5), (187.9, 26.1), (187.2, 20.7))),
]  # fmt: skip
SLOTS = [
    (193, 106),
    (110, 105.6),
    (30, 105.5),
    (-138.7, 106),
    (169, 17.8),
    (124, 18),
    (78, 18),
    (40, 18),
    (-35.6, 17.4),
    (-169, 12.5),
]
EDGE = [(205, 110.6), (205, 98), (214.6, 96.6), (212.6, 20), (193, 19.4), (190.6, 9), (-203, 8), (-203, 28.6),
        (-219.6, 30.4), (-219.6, 92), (-206.6, 92), (-206.6, 110.6)]  # fmt: skip


def _open(ob, y, x0, x1, z0, z1, deep=30.0, inner=None):
    geo.cut(ob, [geo.box("c", (abs(x1 - x0), deep, z1 - z0), ((x0 + x1) / 2, y, z0), None, 0)], inner)


def _drop_back(ob, y):
    """Remove the faces that lie in the plane y: nobody sees the inside of the plate."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gone = [f for f in bm.faces if all(abs(v.co.y - y) < 0.02 for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def thumb(m, x, z, y, ln=11.0):
    """Knurled thumbscrew with a coin slot."""
    n, out = 28, []
    for r, yy in ((5.1, y), (5.6, y + 0.8), (5.6, y + ln - 1), (4.9, y + ln)):
        out.append(([(( r - 0.32 * (i % 2)) * math.cos(2 * math.pi * i / n), (r - 0.32 * (i % 2)) * math.sin(2 * math.pi * i / n))
                     for i in range(n)], yy))  # fmt: skip
    ob = pt.turned("thumb", out, m["steel"], x, z, False, True)
    slot = geo.move(geo.box("c", (14, 3.2, 1.3), (0, y + ln, -0.65), None, 0), rot=(0, 24, 0))
    geo.move(slot, (x, 0, z))
    geo.cut(ob, [slot], m["dark"])
    return ob


def dee(m, arts, x, z, y):
    """The AUI socket with its slide latch."""
    lat = geo.box("latch", (46.5, 1.2, 14.4), (x + 0.6, y + 0.6, z - 7.4), m["steel"], 0.4, 1)
    _open(lat, y, x - 14.4, x + 14.4, z - 5.7, z + 5.7)
    p = [lat, *pt.dsub(m, arts, 15, x, z, y, "da15", posts=False)]
    for q in (-1, 1):
        p.append(geo.box("rail", (1.0, 4.2, 13.4), (x + 0.6 + q * 22.6, y + 2.1, z - 6.9), m["steel"], 0.3, 1))
        p.append(geo.cylinder("aui", 2.5, y, y + 3.0, "y", m["copper"], (x + q * 16.66, z), 14, 0.4))
        p.append(geo.box("auis", (4.6, 0.3, 0.7), (x + q * 16.66, y + 3.0, z - 0.35), m["dark"], 0))
    return p


def high_density(m, arts, name, x, z, y, w, outer):
    """SCSI socket: drawn shell with a keyed mouth and the contact comb inside."""
    h = 6.4
    s = [
        (pt.dshape(outer, h + 4.2, 1.2), y - 0.5),
        (pt.dshape(outer, h + 4.2, 1.2), y + 4.4),
        (pt.dshape(outer - 1, h + 3.2, 1), y + 5),
    ]
    s += [(pt.dshape(w, h, 0.8), y + 5), (pt.dshape(w, h, 0.8), y + 1)]
    return [pt.turned("hdshell", s, m["steel"], x, z),
            pt.plate("hdface", pt.dshape(w, h, 0.8), x, z, y + 3.4, m["print"], arts[name][0], (w + 0.5, h + 0.2))]  # fmt: skip


def rear(m, arts):
    """Seen from behind, so +x is on the left."""
    left, up = (-1, 0, 0), (0, 0, 1)
    back = Y - 2.2
    plate = geo.prism("plate", EDGE, "y", back, Y, m["case"])
    core = geo.prism("core", EDGE, "y", Y - 30, back - 2.5, m["case"])
    pl_dark = m["dark"]
    core.data.materials.append(pl_dark)
    for f in core.data.polygons:  # what shows through the holes
        if f.normal.y * f.center.y > 0 and abs(f.normal.y) > 0.9 and f.center.y > Y - 10:
            f.material_index = 1
    p = [plate, core]
    # openings: port tray, SCSI recess, card bay with the mains inlet below it
    for x0, x1, z0, z1, deep in ((-58, 177, 22.6, 59.4, 17), (60.4, 194, 71.2, 88.6, 7), (-188.6, -86, 58, 101.6, 15),
                                 (-119.4, -86, 17.6, 58.5, 15)):  # fmt: skip
        _open(plate, Y, x0, x1, z0, z1)
        _open(
            core,
            Y - deep / 2,
            x0 - 0.05,
            x1 + 0.05,
            z0 - 0.05,
            z1 + 0.05,
            deep + 0.01,
            m["rear"] if deep != 15 else None,
        )
    for x, z in SLOTS:
        _open(plate, Y, x - 3.1, x + 3.1, z - 1.6, z + 1.6, 12)
    _open(plate, Y, 122.6, 136.0, 98.4, 114, 12)  # notch for the upper thumbscrew's clip
    # room behind the network socket and the mains inlet
    geo.cut(
        core,
        [
            geo.box("c", (15, 30, 13.5), (43.8, TRAY, 27.2), None, 0),
            geo.box("c", (18.8, 30, 26.6), (-104.6, Y - 15, 33), None, 0),
        ],
    )
    holes = []
    for x, z, r in HOLES:
        holes.append(geo.prism("h", pt.circle(r, 10 if r > 2 else 8, x, z), "y", Y - 6, Y + 3, None))
    geo.cut(plate, holes)
    _drop_back(plate, back)
    geo.shade(plate, math.radians(38))

    def box(name, w, h, x, z, y, d, mat, r=0.0):
        p.append(geo.box(name, (w, d, h), (x, y - d / 2, z - h / 2), m[mat], r, 1))

    # raised strips that carry the legends
    p.append(geo.box("legend", (134.5, 0.8, 7.0), (127.3, Y + 0.1, 89.1), m["case"], 0.25, 1))
    p.append(geo.box("legend", (242.6, 0.8, 8.2), (58.8, Y + 0.1, 59.7), m["case"], 0.25, 1))
    for name, (x0, z0, x1, z1) in (("scsi", SCSI), ("rear", LEGEND)):
        p.append(
            geo.decal(
                "d_" + name,
                x0 - x1,
                z1 - z0,
                ((x0 + x1) / 2, Y + 0.56, (z0 + z1) / 2),
                left,
                up,
                m["decal"],
                arts[name][0],
            )
        )
    # SCSI: narrow, a screw, wide with its flag label
    y = Y - 7
    box("bracket", 55.6, 13.2, 163.6, 79.4, y + 0.8, 0.8, "steel", 0.2)
    p.extend(high_density(m, arts, "hd50", 164.2, 79.6, y + 0.8, 33.4, 38.2))
    for x, q in ((186.2, 1), (142.4, -1)):
        p.append(geo.box("hdear", (1.6, 7.0, 11.6), (x - q * 0.6, y + 4, 73.8), m["steel"], 0.3, 1))
        for z in (73.8, 84.6):
            p.append(geo.box("hdear", (5.4, 7.0, 0.9), (x + q * 1.8, y + 4, z), m["steel"], 0, 1))
        p += pt.screw(m, arts, x + q * 3.0, 79.6, y + 0.8, 1.9, 1.4, n=10)
    p.append(geo.cylinder("torx", 3.7, y, y + 2.6, "y", m["brass"], (131.2, 79.6), 18, 0.9))
    p.append(mark(m, arts, "cross", 4.4, (131.2, y + 2.65, 79.6), left))
    box("bracket", 65.0, 13.2, 93.6, 79.0, y + 0.8, 0.8, "steel", 0.2)
    p.extend(high_density(m, arts, "hd68", 94.2, 78.6, y + 0.8, 45.0, 49.6))
    p += [pt.standoff(m, x, 78.8, y + 0.8, 5.2, 2.7) for x in (122.6, 65.0)]
    flag = geo.decal("flag", 49.4, 7.2, (94.4, y + 6.6, 84.3), left, (0, -0.05, 1), m["print"], arts["orange"][0])
    p.append(flag)
    # port tray: a grey steel sheet, two rows of sockets
    y = TRAY
    for x, r in ((161.0, 0), (144.6, 0)):  # line in, line out in their hexagon nuts
        p.append(
            pt.turned("jnut", [(pt.circle(4.9, 6), y), (pt.circle(4.9, 6), y + 2.2)], m["brass"], x, 53.6, False, True)
        )
        p += pt.jack(m, x, 53.6, y + 2, 3.2, 1.9, 2.4, "brass")
        p[-1] = pt.plate("ahole", pt.circle(1.9, 12), x, 53.6, y + 3.2, m["black"])
    p += pt.dsub(m, arts, 25, 152.0, 34.0, y, "db25")
    p += pt.dsub(m, arts, 0, 102.0, 34.0, y, "evc", size=(25.2, 8.3, 34.8))
    vents = (
        [(121 - 8 * i, 58.0) for i in range(5)]
        + [(117 - 8 * i, 51.4) for i in range(4)]
        + [(121 - 8 * i, 44.2) for i in range(5)]
    )
    vents += [(48.6 - 8 * i, 57.0) for i in range(10)]
    for x, z in vents:
        p.append(pt.plate("vent", pt.circle(2.75, 10), x, z, y + 0.05, m["black"]))
    p.append(pt.plate("vent", pt.circle(1.5, 10), 77.2, 51.4, y + 0.05, m["black"]))
    p.append(geo.cylinder("toc", 1.5, y, y + 1.2, "y", m["blue"], (77.2, 34.0), 10, 0.3))
    for z in (50.6, 35.6):
        ring = [
            (pt.circle(6.7, 20), y - 0.5),
            (pt.circle(6.7, 20), y + 1.6),
            (pt.circle(6.0, 20), y + 2.4),
            (pt.circle(4.8, 20), y + 1.0),
            (pt.circle(4.8, 20), y - 1),
        ]
        p.append(pt.turned("ps2ring", ring, m["steel"], 65.0, z))
        p.append(pt.plate("ps2", pt.circle(4.8, 20), 65.0, z, y + 0.3, m["print"], arts["minidin"][0], (9.6, 9.6)))
    p += pt.rj45(m, 43.8, 34.0, y + 0.8, 17.0, 14.8)
    p.append(mark(m, arts, "lan", 9.0, (44.6, y + 0.08, 48.6), left))
    p += pt.screw(m, arts, 30.0, 50.0, y, 2.9, 1.8)
    p += dee(m, arts, 5.0, 34.4, y)
    for z in (52.6, 34.4):
        p += pt.dsub(m, arts, 9, -40.6, z, y, male=True)
    # card bay: two covers in their slots, a stud between them
    y = Y - 15
    box("bay", 100, 34, -137, 84.6, y + 0.6, 0.6, "rear")
    for z in (92.6, 75.4):
        box("slot", 90, 12.6, -140.5, z, y + 0.9, 0.3, "black")
        p.append(geo.box("cover", (87.6, 1.4, 10.4), (-140.8, y + 0.7, z - 5.4), m["steel"], 0.5, 1))
    p.append(geo.cylinder("stud", 1.6, -187, -180.5, "x", m["brass"], (y + 5, 84.2), 10))
    # mains inlet on end, with the ledge below it
    well = geo.box("inlet", (19.6, 14, 27.4), (-104.6, y - 4.6, 32.6), m["black"], 0.6, 1)
    hole = [(-c, a) for a, c in pt.iec_outline(24.6, 16.8, 4.6)]
    geo.cut(well, [geo.prism("c", pt.at(hole, -104.6, 46.3), "y", y - 10, y + 8, None)])
    p.append(well)
    for b in pt.blades(m, 0, 0, y + 1.8):
        p.append(geo.move(b, (-104.6, 0, 46.3), (0, 90, 0)))
    p.append(geo.prism("ledge", [(-88, 33), (-88, 29.6), (-93.4, 29.6), (-95.4, 26.6), (-113.8, 26.6), (-115.8, 29.6), (-119, 29.6), (-119, 33)],
                       "y", y - 1, y + 7, m["case"], 0.4, 1))  # fmt: skip
    # labels
    p.append(mark(m, arts, "ac", 29.0, (-73.2, Y + 0.06, 46.0), left))
    p.append(mark(m, arts, "esd", 19.4, (-190.4, Y + 0.06, 19.8), left))
    p.append(mark(m, arts, "1", 6.0, (-79.0, Y + 0.06, 93.4), left))
    p.append(mark(m, arts, "2", 6.0, (-78.0, Y + 0.06, 73.4), left))
    # handle, thumbscrews, the lock loop
    pts = [
        (-71.4, Y - 2, 98.4),
        (-71.0, Y + 12, 98.4),
        (-69.6, Y + 22, 94),
        (-69.4, Y + 24, 60),
        (-69.6, Y + 22, 28),
        (-71, Y + 12, 23.4),
        (-71.4, Y - 2, 23.4),
    ]
    p.append(geo.tube("handle", pts, 3.9, m["steel"], 12, 4))
    clip = [(136, 111), (136, 102.4), (134, 99.6), (129.3, 98.6), (124.6, 99.6), (122.6, 102.4), (122.6, 111)]
    p.append(geo.prism("clip", clip, "y", Y - 3.4, Y - 1.6, m["steel"], 0.2, 1))
    for x, z, yy in ((129.3, 105, Y - 1.6), (205.4, 26.6, Y), (-213.4, 101.6, Y - 8), (-210.6, 21.4, Y - 8)):
        p.append(thumb(m, x, z, yy))
    for z in (101.4, 19):  # the corners behind the right-hand thumbscrews
        p.append(geo.box("corner", (13, 1.5, 18), (-213, Y - 9, z - 9), m["steel"], 0.3, 1))
    loop = [
        (166 + 11.2 * math.cos(a), Y - 2 + 14 * max(0, math.sin(a)) ** 0.7)
        for a in [math.pi * i / 14 for i in range(15)]
    ]
    hole = [
        (166 + 7.4 * math.cos(a), Y + 0.4 + 7.6 * max(0, math.sin(a)) ** 0.7)
        for a in [math.pi * i / 14 for i in range(15)]
    ]
    ring = geo.prism("loop", loop, "z", 105.4, 107.6, m["steel"])
    geo.cut(ring, [geo.prism("c", hole, "z", 100, 112, None)])
    p.append(ring)
    return p


MAINS, VIDEO = (-40, -54), (56, -52)  # sockets of the monitor, in its own axes


def monitor_rear(m, arts, back, y=493.0):
    """ESTIMATED: no photo of the A4033A from behind. Vents, mains inlet, picture socket."""
    geo.cut(back, [geo.box("rs", (3, 12, 46), ((i - 8.5) * 8, y, 8), None, 0) for i in range(18)], m["dark"])
    geo.cut(back, [geo.box("c", (33, 40, 26), (MAINS[0], y, MAINS[1] - 13), None, 0)], m["black"])
    geo.cut(back, [geo.box("c", (48, 8, 19), (VIDEO[0], y, VIDEO[1] - 9.5), None, 0)], m["steel"])
    shroud = geo.box("mains", (32.4, 18, 25.4), (MAINS[0], y - 9.4, MAINS[1] - 12.7), m["black"], 0.5, 1)
    geo.cut(shroud, [geo.prism("c", pt.at(pt.iec_outline(25, 17, 5), *MAINS), "y", y - 16, y + 3, None)])
    p = [shroud, *pt.blades(m, *MAINS, y - 1.4), *pt.dsub(m, arts, 15, *VIDEO, y - 4.6, "da15")]
    p.append(geo.box("typeplate", (78, 0.8, 22), (-22, y + 0.2, -100), m["strip"], 0.3, 1))
    return p


def upright_iec(m, x, z, y):
    """Mains plug for the inlet that stands on end."""
    return geo.move(pt.iec_plug(m, 0, 0, y), (x, 0, z), (0, 90, 0))
