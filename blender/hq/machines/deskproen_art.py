"""Printed matter of the Compaq Deskpro EN desk set, drawn with Pillow. Photographs were only looked at:
nothing here is cut out of one. The COMPAQ letters are polygons read off a straight photo of the front.
Small type uses Lato and Nimbus Sans as stand-ins for Compaq's faces; the wording and the line breaks are
the real ones. Serial numbers, bar codes and owner labels are left out or left blank.
"""

import math

import art
import ports

from machines import deskproen_badges as badges

RED, GREY = (190, 38, 32), (72, 76, 80)
SEMI, SEMI_I, SANS, SANS_B = "Lato:semibold", "Lato:semibold:italic", "Nimbus Sans", "Nimbus Sans:bold"
SWATCH = {"dark": "#17181a", "black": "#1b1c1f", "void": "#070708", "gold": "#b39a5a", "led": "#2c352c", "ledon": "#9cff3a",
          "salmon": "#cf9a86", "switch": "#d97a62", "flap": "#8f897c", "green": "#1d8a4c", "groove": "#8d8d86", "plugblue": "#1f45a8", "vcable": "#d6d5cf", "cable": "#c3bfb2",
          "purple": "#6d5a94", "mint": "#2f8f63", "wheel": "#8b8c8b", "foot": "#a39c90", "ball": "#6f7374", "button": "#dcdbd3", "under": "#8f918f", "pad": "#9c9e8d"}  # fmt: skip

# corner lists: x, y and the radius of the corner, on a 1410 x 205 field, y down
_C = [[(215, 0, 0), (42, 0, 62), (-8, 205, 52), (170, 205, 0), (180, 160, 0), (62, 160, 24), (95, 45, 28), (202, 45, 0)]]
_O = [[(445, 0, 58), (245, 0, 64), (192, 205, 58), (392, 205, 64)], [(366, 45, 18), (296, 45, 26), (268, 160, 18), (338, 160, 26)]]
_M = [[(478, 0, 0), (562, 0, 0), (595, 100, 0), (672, 0, 0), (738, 0, 0), (695, 205, 0), (630, 205, 0), (654, 92, 0), (580, 182, 0),
       (556, 182, 0), (524, 84, 0), (494, 205, 0), (430, 205, 0)]]  # fmt: skip
_P = [[(770, 0, 0), (962, 0, 52), (931, 140, 58), (802, 140, 0), (788, 205, 0), (723, 205, 0)], [(823, 44, 0), (893, 44, 14), (882, 98, 20), (811, 98, 0)]]
_A = [[(1022, 0, 0), (1125, 0, 0), (1130, 205, 0), (1060, 205, 0), (1059, 166, 0), (992, 166, 0), (972, 205, 0), (902, 205, 0)],
      [(1060, 48, 0), (1059, 124, 0), (1014, 124, 0)]]  # fmt: skip
_Q = [[(1392, 0, 58), (1200, 0, 64), (1148, 205, 54), (1243, 205, 6), (1284, 172, 10), (1350, 158, 0)],
      [(1315, 45, 18), (1246, 45, 26), (1218, 160, 18), (1287, 160, 26)]]  # fmt: skip
_TAIL = [[(1296, 180, 30), (1350, 160, 0), (1416, 160, 0), (1403, 205, 0), (1312, 205, 40), (1252, 226, 0)]]
LOGO_W, LOGO_H = 1424, 226


def _round(poly, k):
    out = []
    for i, (x, y, r) in enumerate(poly):
        if not r:
            out.append((x * k, y * k))
            continue
        a, b = poly[i - 1], poly[(i + 1) % len(poly)]
        ends = []
        for q in (a, b):
            d = math.hypot(q[0] - x, q[1] - y)
            t = min(r, d * 0.5)
            ends.append((x + (q[0] - x) * t / d, y + (q[1] - y) * t / d))
        for j in range(9):
            t = j / 8
            out.append(tuple(((1 - t) ** 2 * ends[0][n] + 2 * t * (1 - t) * (x, y)[n] + t * t * ends[1][n]) * k for n in (0, 1)))
    return out


def logo_mask(w, only_q=False):
    """COMPAQ (or its Q alone) as a mask w pixels wide."""
    ss = 4
    shift, wide = (1138, 290) if only_q else (-8, LOGO_W)
    k = w * ss / wide
    im = art.Image.new("L", (w * ss, round(LOGO_H * k)), 0)
    d = art.ImageDraw.Draw(im)
    for letter in ([_Q, _TAIL] if only_q else [_C, _O, _M, _P, _A, _Q, _TAIL]):
        for i, poly in enumerate(letter):
            d.polygon(_round([(x - shift, y, r) for x, y, r in poly], k), fill=0 if i else 255)
    return im.resize((w, round(LOGO_H * w / wide)), art.Image.LANCZOS)


def tinted(mask, ink):
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.putalpha(mask)
    return im


def embossed(mask, d=2, light=(255, 255, 252), low=(112, 112, 106), face=None):
    """A raised or sunk marking in the colour of the plastic: a lit edge below, a shaded edge above."""
    pad = d + 2
    big = art.Image.new("L", (mask.width + 2 * pad, mask.height + 2 * pad), 0)
    big.paste(mask, (pad, pad))
    ch = art.ImageChops if hasattr(art, "ImageChops") else __import__("PIL.ImageChops", fromlist=["x"])
    up, dn = ch.offset(big, -d // 2 or -1, -d), ch.offset(big, d // 2 or 1, d)
    im = art.Image.new("RGBA", big.size, (*low, 0))
    for m, c, s in ((ch.subtract(up, big), low, 0.75), (ch.subtract(dn, big), light, 0.85), (ch.subtract(big, dn), low, 0.35)):
        layer = art.Image.new("RGBA", big.size, (*c, 0))
        layer.putalpha(m.point(lambda v, s=s: round(v * s)))
        im = art.Image.alpha_composite(im, layer)
    if face:
        layer = art.Image.new("RGBA", big.size, (*face[:3], 0))
        layer.putalpha(big.point(lambda v: round(v * face[3])))
        im = art.Image.alpha_composite(layer, im)
    return im


class Pad:
    """Drawing board in millimetres, y down, drawn at 3x."""

    def __init__(self, w, h, k, bg=(0, 0, 0, 0)):
        self.w, self.h, self.out, self.k = w, h, k, k * 3
        self.im = art.Image.new("RGBA", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def s(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def line(self, pts, t, ink):
        p = self.s(pts)
        self.d.line(p, fill=ink, width=max(1, round(t * self.k)), joint="curve")

    def poly(self, pts, ink):
        self.d.polygon(self.s(pts), fill=ink)

    def oval(self, x, y, rx, ry=None, fill=None, ink=None, t=0.3):
        ry = ry or rx
        self.d.ellipse([*self.s([(x - rx, y - ry), (x + rx, y + ry)])[0], *self.s([(x + rx, y + ry)])[0]], fill=fill, outline=ink, width=round(t * self.k))

    def box(self, x, y, w, h, r=0.0, fill=None, ink=None, t=0.2):
        a, b = self.s([(x, y), (x + w, y + h)])
        self.d.rounded_rectangle((*a, *b), r * self.k, fill=fill, outline=ink, width=max(1, round(t * self.k)))

    def arc(self, x, y, r, a, b, t, ink):
        self.d.arc([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], a, b, fill=ink, width=round(t * self.k))

    def text(self, s, x, y, mm, spec=SANS, ink=(30, 31, 34), anchor="ls", fit=None):
        f = art.font(spec, mm * self.k * 1.38)  # mm is the height of a capital
        if fit:
            f = art.font(spec, mm * self.k * 1.38 * min(1, fit * self.k / f.getlength(s)))
        self.d.text((x * self.k, y * self.k), s, font=f, fill=ink, anchor=anchor)

    def paste(self, im, x, y, w):
        im = im.resize((round(w * self.k), round(w * self.k * im.height / im.width)), art.Image.LANCZOS)
        self.im.alpha_composite(im, (round(x * self.k), round(y * self.k)))

    def done(self):
        return self.im.resize((round(self.w * self.out), round(self.h * self.out)), art.Image.LANCZOS)

    def mask(self):
        return self.done().getchannel("A")


BLACK = (22, 23, 26)


def icon(kind):
    """Moulded front symbols, 5 mm square."""
    p, w = Pad(5, 5, 22), (255, 255, 255, 255)
    if kind == "power":
        p.arc(2.5, 2.7, 1.8, -50, 230, 0.55, w)
        p.line([(2.5, 0.4), (2.5, 2.7)], 0.55, w)
    elif kind == "disk":
        p.box(1.1, 0.8, 2.8, 3.5, 0.3, None, w, 0.4)
        p.arc(2.5, 2.2, 0.75, 0, 360, 0.35, w)
        p.line([(1.6, 3.6), (3.4, 3.6)], 0.35, w)
    elif kind == "mic":
        p.box(1.7, 0.4, 1.6, 2.7, 0.8, None, w, 0.35)
        p.arc(2.5, 2.4, 1.5, 0, 180, 0.35, w)
        p.line([(2.5, 3.9), (2.5, 4.7)], 0.35, w)
    elif kind == "phones":
        p.arc(2.5, 2.7, 1.8, 180, 360, 0.4, w)
        for x in (0.5, 3.4):
            p.box(x, 2.5, 1.1, 1.7, 0.4, w)
    elif kind == "eject":
        p.poly([(1.4, 2.9), (3.6, 2.9), (2.5, 1.5)], w)
    return p.mask()


def cd_mark():
    """The Compact Disc letters, pressed into the front of the drive."""
    p, w = Pad(14, 9, 16), (255, 255, 255, 255)
    p.text("COMPACT", 7.4, 2.0, 1.3, SANS_B, w, "ms")
    p.box(0.5, 4.0, 3.6, 4.0, 1.0, None, w, 0.8)
    p.line([(3.7, 2.4), (3.7, 8.0)], 0.8, w)
    p.line([(5.4, 4.0), (5.4, 8.0)], 0.9, w)
    p.line([(9.2, 4.4), (6.9, 4.4), (6.9, 5.9), (9.0, 5.9), (9.0, 7.6), (6.5, 7.6)], 0.8, w)
    p.line([(13.2, 4.4), (10.6, 4.4), (10.6, 7.6), (13.2, 7.6)], 0.8, w)
    return p.mask()


def psu_label():
    p = Pad(39.4, 17.4, 22)
    p.box(0, 0, 39.4, 17.4, 1.0, (226, 227, 224, 255))
    p.text("CONNECT ONLY TO GROUNDED OUTLET.", 1.2, 3.6, 1.45, SEMI, BLACK, fit=36.8)
    p.text("ANSLUT ENDAST TILL ETT JORDAT UTTAG.", 1.2, 6.0, 1.45, SEMI, BLACK, fit=37.2)
    for i, (a, b) in enumerate((("Hz", "50-60"), ("A", "3.0/1.25"), ("V", "100-127/200-240"))):
        p.text(a, 4.4, 9.2 + i * 2.4, 1.35, SEMI, BLACK, "rs")
        p.text(b, 6.4, 9.2 + i * 2.4, 1.35, SEMI, BLACK)
    p.text("314194-004", 38.2, 16.6, 1.0, SANS, BLACK, "rs")
    return p.done()


IO_W, IO_H = 250.0, 9.6
IO = {"a": -97.6, "out": -71.5, "mic": -59.0, "lpt": -23.0, "lan": 14.3, "b": 40.0, "usb": 65.3, "vga": 91.5, "kb": 115.5, "ms": 132.0}


def io_strip():
    """Port names on the ledge below the connectors; x as seen from behind, 0 the middle of the case."""
    p = Pad(IO_W, IO_H, 15, (214, 212, 198, 255))
    x0, y, w = 109.0, 4.7, (238, 238, 232, 255)

    def pill(x, wide, c, h=5.2):
        p.box(x + x0 - wide / 2, y - h / 2, wide, h, h / 2, c)
        return x + x0

    for port, s in (("a", "A"), ("b", "B")):
        x = pill(IO[port] - 1, 19, (30, 144, 164, 255))
        for i, c in enumerate("IOIOI"):
            q = x - 6 + i * 3
            if c == "I":
                p.line([(q, y - 1.5), (q, y + 1.5)], 0.4, w)
            else:
                p.oval(q, y, 1.2, 1.5, None, w, 0.4)
        p.text(s, x + 11.0, y + 1.5, 2.9, SANS, BLACK)
    for port, c in (("out", (150, 206, 170, 255)), ("mic", (96, 152, 204, 255))):
        x = IO[port] + x0
        p.oval(x, y, 4.1, 3.6, c, BLACK, 0.35)
        p.line([(x - 2.8, y), (x - 0.4, y)], 0.38, BLACK)  # arrow: out of the machine to the left, into it to the right
        tip, d = (x - 2.9, 1) if port == "out" else (x - 0.2, -1)
        p.line([(tip + d, y - 0.9), (tip, y), (tip + d, y + 0.9)], 0.38, BLACK)
        p.oval(x + 0.7, y + 1.4, 0.85, 0.65, BLACK)
        p.line([(x + 1.4, y + 1.4), (x + 1.4, y - 2.0), (x + 2.6, y - 0.9)], 0.4, BLACK)
    x = pill(IO["lpt"], 21, (186, 48, 138, 255))
    p.box(x - 1.9, y - 0.4, 3.8, 1.9, 0.2, None, w, 0.35)
    p.poly([(x - 1.1, y - 0.4), (x - 1.1, y - 1.8), (x + 0.6, y - 1.8), (x + 1.2, y - 1.2), (x + 1.2, y - 0.4)], w)
    x = pill(IO["lan"] + 1.8, 19.4, (44, 45, 48, 255))
    for q in (-2.6, 2.6):
        p.box(x + q - 1.3, y - 1.8, 2.6, 1.7, 0.1, None, w, 0.3)
        p.line([(x + q, y - 0.1), (x + q, y + 0.9)], 0.3, w)
    p.line([(x - 4.6, y + 0.9), (x + 4.6, y + 0.9)], 0.3, w)
    p.oval(x - 11.4, y - 0.3, 3.4, 2.6, (236, 220, 40, 255), BLACK, 0.25)
    p.line([(x - 13.4, y + 1.4), (x - 9.4, y - 2.0)], 0.35, BLACK)
    p.arc(x - 11.4, y + 0.8, 1.7, 200, 340, 0.6, BLACK)
    for i in (0, 1):
        x, q = IO["usb"] + x0 + i * 0.6, y - 1.9 + i * 3.8
        p.box(x - 4.7, q - 1.6, 9.4, 3.2, 0.2, (40, 41, 44, 255))
        p.line([(x - 3, q), (x + 3, q)], 0.28, w)
        p.oval(x - 3, q, 0.55, fill=w)
        p.line([(x - 1.6, q), (x - 0.6, q - 0.9), (x + 1, q - 0.9)], 0.24, w)
        p.line([(x - 0.8, q), (x + 0.2, q + 0.9), (x + 1.6, q + 0.9)], 0.24, w)
        p.poly([(x + 3.7, q), (x + 2.7, q - 0.5), (x + 2.7, q + 0.5)], w)
    x = pill(IO["vga"], 20.5, (38, 68, 178, 255))
    p.box(x - 2.4, y - 1.8, 4.8, 3.2, 0.2, None, w, 0.4)
    p.line([(x - 1.2, y + 1.9), (x + 1.2, y + 1.9)], 0.35, w)
    x = pill(IO["kb"], 13, (146, 118, 212, 255))
    p.box(x - 3.6, y - 1.5, 7.2, 3.0, 0.2, None, w, 0.25)
    for r in range(3):
        for i in range(8):
            p.box(x - 3.0 + i * 0.76, y - 1.0 + r * 0.8, 0.45, 0.35, 0, w)
    x = pill(IO["ms"], 13, (62, 184, 142, 255))
    p.box(x - 0.9, y - 1.4, 4.4, 2.8, 0.5, None, w, 0.3)  # the mouse lies on its side, tail to the left
    p.line([(x + 0.5, y - 1.4), (x + 0.5, y + 1.4)], 0.25, w)
    p.line([(x - 0.9, y), (x + 0.5, y)], 0.25, w)
    p.line([(x - 0.9, y), (x - 2.0, y - 0.5), (x - 3.0, y + 0.5), (x - 4.2, y)], 0.25, w)
    return p.done().convert("RGB")


def approvals(p, x, y, s, names):
    """A row of test marks as plain letter marks, each s high."""
    for n in names:
        if n in ("S", "D", "N", "FI"):
            p.oval(x + s / 2, y - s / 2, s * 0.52, None, None, BLACK, s * 0.07)
            p.text(n, x + s / 2, y - s * 0.24, s * 0.5, SANS, BLACK, "ms")
            x += s * 1.35
        else:
            p.text(n, x, y, s * 0.8, SANS_B, BLACK)
            x += art.font(SANS_B, s * 0.8 * p.k * 1.38).getlength(n) / p.k + s * 0.45


def monitor_label():
    p = Pad(63, 46, 17)
    p.box(0, 0, 63, 46, 0.4, (218, 220, 220, 255), (170, 172, 172), 0.2)
    p.text("Compaq Computer Corporation", 2, 3.6, 1.9, SANS_B, BLACK, fit=36)
    p.text("MV540 Color Monitor   Model : CO1054T", 2, 6.4, 1.4, SANS, BLACK)
    p.text("Product of Malaysia (City of Seremban)", 2, 9.2, 1.7, SANS_B, BLACK, fit=40)
    p.text("Compaq is a Trademark of Compaq Computer Corporation P.O. Box 692000,", 2, 11.7, 1.3, SANS, BLACK, fit=58)
    p.text("Houston. Texas 77269", 2, 14.0, 1.3, SANS, BLACK)
    for i, (a, b) in enumerate((("Serial No.", ""), ("Manufactured", "NOVEMBER  2000"), ("Ass'y No.", "153722–006"), ("Spares No.", "154798–006"))):
        p.text(a, 2, 17.4 + i * 2.8, 1.4, SANS, BLACK)
        p.text(b, 17, 17.4 + i * 2.8, 1.6, SANS_B, BLACK)
    p.text("AC 100-240V~ 60/50Hz 1.4A", 2, 28.8, 1.2, SANS, BLACK)
    p.text("Apparatet må kun tilkoples jordet stikkontakt.", 2, 31.0, 1.2, SANS, BLACK)
    p.text("Apparaten skall anslutas till jordat uttag när den ansluts till ett nätverk.", 2, 33.0, 1.2, SANS, BLACK, fit=46)
    p.text("Chassis Code : DPH", 60, 31.0, 1.2, SANS, BLACK, "rs")
    y = 34.6  # the test marks: FCC, TCO, CSA, TUV and GS
    p.box(2, y, 12.6, 4.6, 0, None, BLACK, 0.18)
    p.text("F", 2.8, y + 3.5, 2.4, SANS_B, BLACK)
    p.arc(6.2, y + 2.3, 1.3, 45, 315, 0.42, BLACK)
    p.arc(6.4, y + 2.3, 0.65, 45, 315, 0.35, BLACK)
    p.text("Tested to Comply", 8.0, y + 2.0, 0.55, SANS, BLACK, fit=6.2)
    p.text("With FCC Standards", 8.0, y + 3.0, 0.55, SANS, BLACK, fit=6.2)
    p.text("FOR HOME OR OFFICE USE", 2.4, y + 4.3, 0.5, SANS_B, BLACK, fit=11.6)
    x, h = 20.2, 2.3
    p.poly([(x - 3.3, y + h), (x, y - 0.4), (x + 3.3, y + h), (x, y + 2 * h + 0.4)], BLACK)
    p.oval(x, y + h, 2.4, fill=BLACK)
    p.oval(x, y + h, 1.7, fill=(218, 220, 220, 255))
    p.text("TCO", x, y + h + 0.1, 0.95, SANS_B, BLACK, "ms")
    p.text("99", x, y + h + 1.15, 0.8, SANS_B, BLACK, "ms")
    p.arc(28.6, y + h, 2.2, 40, 320, 0.55, BLACK)
    p.text("SA", 28.9, y + h + 0.95, 1.8, SANS_B, BLACK, "ms")
    p.text("LR50298", 28.6, y + 5.3, 0.6, SANS, BLACK, "ms")
    p.box(36, y + 0.2, 6.4, 3.6, 0, None, BLACK, 0.2)
    p.box(42.6, y + 0.2, 10.4, 3.6, 0, None, BLACK, 0.2)
    p.text("TÜV", 43.2, y + 2.9, 1.9, SANS_B, BLACK)
    p.text("GS", 48.8, y + 3.0, 2.2, SANS_B, BLACK)
    for i in range(3):
        p.line([(36.6, y + 1.1 + i * 0.9), (41.8, y + 1.1 + i * 0.9)], 0.18, BLACK)
    p.line([(1.5, 42.6), (61, 42.6)], 0.2, BLACK)
    p.text("BH68-00291H-03  PL", 60, 42.0, 1.1, SANS, BLACK, "rs")
    return p.done()


def caution():
    p, w = Pad(92, 12.4, 15), (255, 255, 255, 255)
    p.box(0.4, 0.4, 91.2, 11.6, 0.4, None, w, 0.45)  # the edge of its sunk field
    rows = (("CAUTION", "TO PREVENT ELECTRIC SHOCK, DO NOT REMOVE COVER. NO USER-SERVICEABLE PARTS INSIDE."), ("", "REFER SERVICING TO QUALIFIED SERVICE PERSONNEL."),
            ("ATTENTION", "AFIN D'EVITER TOUT RISQUE D'ELECTROCUTION, NE PAS ENLEVER L'ARRIERE. AUCUNE PIECE"),
            ("", "REPARABLE PAR L'USAGER A L'INTERIEUR. POUR REPARATIONS, APPELER UN TECHNICIEN QUALIFIE."))  # fmt: skip
    for i, (a, b) in enumerate(rows):
        p.text(a, 1.5, 3.0 + i * 2.4, 1.45, SANS, w)
        p.text(b, 13, 3.0 + i * 2.4, 1.45, SANS, w, fit=77)
    return p.mask()


def jack_signs():
    """Moulded signs below the microphone and the loudspeaker jack of the monitor, 21 mm apart."""
    p, w = Pad(31, 9, 16), (255, 255, 255, 255)
    p.oval(5, 1.4, 1.1, 0.9, None, w, 0.35)
    p.line([(4.7, 2.3), (4.3, 5.0)], 0.7, w)
    p.line([(4.2, 5.2), (4.7, 5.9), (3.9, 6.4), (4.4, 7.2)], 0.3, w)
    p.line([(24, 0.7), (24, 4.3), (25.6, 3.2), (27, 3.2), (27, 1.8), (25.6, 1.8), (24, 0.7)], 0.35, w)
    p.line([(22.6, 5.8), (28.6, 5.8)], 0.5, w)
    for x in (22.6, 24.9, 27.1):
        p.line([(x, 7.0), (x + 1.5, 7.0)], 0.5, w)
    return p.mask()


def tco():
    """TCO 99 mark: an eye with black corners, red ring, narrow heavy letters with the T's bar over C and O."""
    p = Pad(26.6, 23.0, 21)
    c, red, w, blue = (13.3, 11.5), (196, 34, 30, 255), (240, 238, 234, 255), (24, 48, 150, 255)

    def eye(r, wide, ink):
        a = math.degrees(math.acos(r / wide))
        p.poly([(c[0] + wide, c[1]), *_arc(*c, r, a, 180 - a), (c[0] - wide, c[1]), *_arc(*c, r, 180 + a, 360 - a)], ink)

    eye(11.1, 13.1, (226, 225, 220, 255))
    eye(10.7, 12.5, BLACK)
    p.oval(*c, 10.35, fill=red)
    p.oval(*c, 7.1, fill=w)
    x, y = c
    p.poly([(x - 4.8, y - 4.4), (x + 4.1, y - 5.0), (x + 4.1, y - 3.6), (x - 4.7, y - 3.0)], blue)
    p.poly([(x - 3.4, y - 3.4), (x - 1.6, y - 3.5), (x - 1.5, y + 1.8), (x - 3.2, y + 1.8)], blue)
    p.line([(x + 1.0, y - 2.4), (x - 0.4, y - 2.4), (x - 0.4, y + 1.1), (x + 1.0, y + 1.1)], 1.15, blue)
    p.box(x + 1.4, y - 3.0, 2.9, 4.7, 0.5, None, blue, 1.0)
    for i in (0, 1):
        p.text("9", x - 1.1 + i * 2.2, y + 5.5, 2.9, SANS_B, BLACK, "ms")

    def round_text(s, a0, a1, flip):
        f = art.font(SANS_B, 100)
        wide = [f.getlength(ch) + 14 for ch in s]
        at, turn = 0.0, (a1 - a0) / sum(wide)
        for ch, q in zip(s, wide, strict=True):
            a = math.radians(a0 + turn * (at + q / 2))
            at += q
            if ch == " ":
                continue
            t = art.text(ch, SANS_B, 1.75 * p.k * 1.38, (244, 244, 242), 2)
            t = t.resize((max(1, round(t.width * 0.78)), t.height)).rotate(-math.degrees(a) - 90 + (180 if flip else 0), art.Image.BICUBIC, expand=True)
            px, py = c[0] + 8.7 * math.cos(a), c[1] + 8.7 * math.sin(a)
            p.im.alpha_composite(t, (round(px * p.k - t.width / 2), round(py * p.k - t.height / 2)))

    round_text("ECOLOGY ENERGY", -163, -17, False)
    round_text("EMISSIONS ERGONOMICS", 172, 8, True)
    return p.done()


def mv540():
    return art.text("MV540", "Lato:bold:italic", 130, GREY)


def screw_pit():
    """Hollow in the monitor's top with a brass screw at its deep front end; it runs out to the rear (photos 09, 10)."""
    p = Pad(11, 32, 14)
    shape = [(1.6, 5.4), *_arc(5.5, 5.4, 3.9, 180, 360), (9.4, 5.4), (8.3, 24), *_arc(5.5, 25.5, 2.7, 0, 180), (2.7, 24)]
    p.line([(x + 0.25, y + 0.25) for x, y in [*shape, shape[0]]], 0.7, (252, 251, 246, 200))
    for i in range(14):  # deep and dark in front, level with the shell behind
        k = i / 14
        p.poly([(5.5 + (x - 5.5) * (1 - k * 0.25), 1.5 + (y - 1.5) * (1 - k * 0.72)) for x, y in shape], (112, 109, 100, 34))
    p.line([*shape[:22]], 0.35, (120, 117, 108, 200))
    p.oval(5.5, 6.0, 2.5, fill=(92, 80, 52, 255))
    p.oval(5.5, 6.0, 2.2, fill=(186, 158, 96, 255))
    p.line([(4.2, 4.7), (6.8, 7.3)], 0.5, (70, 58, 34, 255))
    p.line([(6.8, 4.7), (4.2, 7.3)], 0.5, (70, 58, 34, 255))
    return p.done()


def groove(p, pts, t=0.55):
    """A joint between two mouldings: dark line with a lit lower edge."""
    p.line([(x + 0.1, y + 0.4) for x, y in pts], t, (250, 249, 244, 220))
    p.line(pts, t, (120, 119, 112, 255))


def _arc(x, y, r, a, b, n=20):
    return [(x + r * math.cos(math.radians(a + (b - a) * i / n)), y + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def mic_cover():
    """Microphone cover at the top of the monitor: a bulb in a wide moat that closes above the pin hole, and three moulded
    slots with a round dark opening behind them (photo 06)."""
    p = Pad(36, 48, 14)
    left = [(12.3, 7.2), (12.2, 9.4), (11.4, 12.0), (9.6, 14.8), (7.2, 17.6), (5.4, 20.7)]
    right = [(36 - x, y) for x, y in left]
    ring = [*_arc(18, 7.2, 5.7, 180, 360, 20), *right, *_arc(18, 28, 14.5, -30, 210, 50), *reversed(left)]
    p.line([(18 + (x - 18) * 1.05, 22 + (y - 22) * 1.035) for x, y in ring], 0.7, (255, 254, 249, 230))
    p.line(ring, 2.3, (176, 173, 163, 190))
    p.line([(18 + (x - 18) * 0.985, 22 + (y - 22) * 0.985) for x, y in ring], 1.1, (138, 134, 123, 190))
    p.im = p.im.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(0.45 * p.k))
    p.d = art.ImageDraw.Draw(p.im)
    p.line([(18 + (x - 18) * 0.955, 22 + (y - 22) * 0.965) for x, y in ring], 0.4, (92, 88, 78, 220))
    p.oval(18, 6.6, 1.7, 1.1, fill=(74, 70, 62, 255))
    slots = ((13.6, 26.2, 36.4), (18, 24.6, 37.4), (22.4, 26.2, 36.4))
    for x, y0, y1 in slots:
        p.box(x - 1.75, y0 - 0.2, 3.5, y1 - y0 + 0.7, 1.7, (252, 251, 246, 240))
        p.box(x - 1.45, y0, 2.9, y1 - y0, 1.45, (170, 166, 154, 255))
    hole = art.Image.new("RGBA", p.im.size, (0, 0, 0, 0))
    a = art.Image.new("L", p.im.size, 0)
    b = a.copy()
    k = p.k
    art.ImageDraw.Draw(a).ellipse((12.4 * k, 24.4 * k, 23.6 * k, 34.0 * k), fill=255)
    for x, y0, y1 in slots:
        art.ImageDraw.Draw(b).rounded_rectangle(((x - 1.3) * k, (y0 + 0.2) * k, (x + 1.3) * k, y1 * k), 1.3 * k, fill=255)
    hole.paste((24, 23, 22, 255), (0, 0), art.Image.composite(a, art.Image.new("L", a.size, 0), b))
    p.im.alpha_composite(hole)
    return p.done()


def osd():
    """Round the picture buttons, which are geometry: the dark gap about them and the hollow the menu button stands in."""
    p, k = Pad(56, 32, 16), (40, 41, 44, 255)
    for i in range(24):  # the hollow: in shadow above, light below
        r = 10.7 - i * 0.18
        for a in range(0, 360, 10):
            v = math.sin(math.radians(a + 5))
            p.arc(28, 11.6, r, a, a + 11, 0.25, (40, 38, 36, int(95 * -v * (1 - i / 30))) if v < 0 else (255, 255, 250, int(70 * v)))
    p.oval(28, 11.6, 6.6, fill=k)
    p.line([(17.6, 12.6), (10.3, 12.6), *_arc(10.3, 20.6, 8.0, -90, -270), (45.7, 28.6), *_arc(45.7, 20.6, 8.0, 90, -90), (38.4, 12.6)], 0.75, k)
    p.line(_arc(28, 11.6, 10.6, 180, 0), 0.75, k)
    p.line([(28, 21.8), (28, 28.6)], 0.8, k)
    return p.done()


def menu_sign():
    p, k = Pad(8, 8, 30), (46, 47, 50, 255)
    p.line([(4, 0.8), (7.2, 4), (4, 7.2), (0.8, 4), (4, 0.8), (4.6, 1.4)], 0.72, k)
    p.line([(4, 2.5), (4, 5.5)], 0.8, k)
    return p.done()


def power_ring():
    """Keyhole-shaped outline round the monitor's lamp and power button, and the button's sign."""
    p = Pad(40, 20, 18)
    groove(p, [*_arc(27, 10, 9.0, 140, -140, 30), (12, 5.6), *_arc(7.5, 10, 4.9, -60, -300, 14), (20.1, 15.8)])
    p.oval(27, 9.6, 7.1, fill=(58, 57, 54, 255))  # the gap round the button
    p.oval(7.9, 10, 2.5, fill=(120, 118, 108, 255))
    return p.done()


def grille():
    """Rear vent of the monitor: 29 ribs, dark cells between them, cut to the outline of the photo. Ribs are geometry."""
    w, h, k = 184, 240, 8
    im = art.Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for i in range(29):
        for j in range(38):
            u, v = (i - 14) / 14, (j + 0.5) / 38
            y = 4 + (h - 24) * v + 16 * (1 - u * u)
            x = w / 2 + (i - 14) * 6.15
            d.rectangle(((x - 1.7) * k, (y - 1.9) * k, (x + 1.7) * k, (y + 2.1) * k), fill=(236, 235, 228, 170))
            d.rectangle(((x - 1.7) * k, (y - 1.9) * k, (x + 1.7) * k, (y + 1.5) * k), fill=(34, 34, 34, 255))
    return im.resize((w * 4, h * 4), art.Image.LANCZOS)


def side_holes():
    """Square holes in the side of the monitor's foot box: 22 columns, cut off by the curve of the shell. Rear is on the right."""
    p = Pad(136, 86.5, 9)  # 22 columns, from 2 to 10 holes high
    for i in range(22):
        for j in range(round(2 + 8 * (i / 21) ** 1.15)):
            y = 80.5 - j * 5.9
            if y > 0:
                x = 3.4 + i * 6.05
                p.box(x - 0.1, y - 0.1, 3.4, 3.7, 0.3, (250, 249, 244, 200))
                p.box(x, y, 3.2, 3.2, 0.3, (38, 38, 38, 255))
    return p.done()


def lid_holes():
    """13 x 10 round holes of 2.1 mm, 3.5 mm apart, with a lit lower edge."""
    p = Pad(47, 36.5, 12)
    for i in range(13):
        for j in range(10):
            x, y = 2.5 + 3.5 * i, 2.5 + 3.5 * j
            p.oval(x, y + 0.14, 1.12, fill=(250, 250, 246, 150))
            p.oval(x, y, 1.05, fill=(30, 30, 31, 255))
    return p.done()


def usb_pins():
    p = Pad(10, 1.3, 20)
    for x in (1.5, 4.0, 6.0, 8.5):
        p.box(x - 0.5, 0.2, 1.0, 0.9, 0, (190, 160, 90, 255))
    return p.done()


def cross():
    p = Pad(4, 4, 20)
    p.box(1.65, 0.5, 0.7, 3.0, 0.2, (40, 38, 36, 230))
    p.box(0.5, 1.65, 3.0, 0.7, 0.2, (40, 38, 36, 230))
    return p.done()


def hd15():
    im = [(x * 2.3 + (1.15 if j == 1 else 0), (1 - j) * 2.0, 0.55) for j in range(3) for x in range(-2, 3)]
    im = [(x - 0.4, z, r) for x, z, r in im]
    return ports.face_art(16.4, 8.0, im, bg=(48, 134, 206))


def earth():
    p, w = Pad(9, 9, 16), (255, 255, 255, 255)
    p.oval(4.5, 4.5, 3.9, ink=w, t=0.35)
    p.line([(4.5, 2), (4.5, 4.8)], 0.35, w)
    p.line([(2.6, 4.8), (6.4, 4.8)], 0.35, w)
    return p.mask()


def kb_panel():
    """Lamp field of the keyboard with the red maker's name."""
    p = Pad(76, 12.5, 16)
    p.box(0.2, 0.2, 75.6, 12.1, 0.3, (204, 203, 196, 255), (150, 150, 144, 255), 0.2)
    p.paste(tinted(logo_mask(700), RED), 32, 1.6, 32)
    for x, s in ((6, "1"), (31, "A"), (56, "↓")):
        p.oval(x + 3, 9.6, 0.9, fill=(70, 84, 66, 255))
        p.box(x + 6.4, 8.2, 2.5, 2.8, 0.2, None, BLACK, 0.2)
        if s == "↓":
            p.line([(x + 7.65, 8.7), (x + 7.65, 10.4)], 0.22, BLACK)
        else:
            p.text(s, x + 7.65, 10.4, 1.5, SANS, BLACK, "ms")
    return p.done()


def kb_warning():
    p = Pad(58, 9, 14)
    p.text("⚠", 18.5, 3.2, 2.2, "Apple Symbols", BLACK, "ms")
    p.text("WARNING", 31, 3.2, 1.9, SANS, BLACK, "ms")
    for i, s in enumerate(("To reduce the risk of serious injury to hands, wrists or other", "joints, read Safety & Comfort Guide.")):
        p.text(s, 29, 5.6 + i * 2.0, 1.05, SANS, BLACK, "ms")
    return p.done()


def windows(d, x, y, s, ink):
    for i in range(2):
        for j in range(2):
            q = s * 0.46
            d.polygon([(x + i * s * 0.54, y + j * s * 0.5 - i * s * 0.05), (x + i * s * 0.54 + q, y + j * s * 0.5 - i * s * 0.05 - s * 0.05),
                       (x + i * s * 0.54 + q, y + j * s * 0.5 + q * 0.9 - i * s * 0.05), (x + i * s * 0.54, y + j * s * 0.5 + q * 0.95 - i * s * 0.05)], fill=ink)  # fmt: skip


def menu(d, x, y, s, ink):
    d.rectangle((x, y, x + s, y + s * 0.9), outline=ink, width=max(1, round(s * 0.09)))
    for i in range(3):
        d.line((x + s * 0.22, y + s * (0.25 + i * 0.2), x + s * 0.78, y + s * (0.25 + i * 0.2)), fill=ink, width=max(1, round(s * 0.09)))


def shift(d, x, y, s, ink):
    q = [(0.5, 0), (1, 0.5), (0.72, 0.5), (0.72, 1), (0.28, 1), (0.28, 0.5), (0, 0.5)]
    d.line([(x + a * s, y + b * s) for a, b in [*q, q[0]]], fill=ink, width=max(1, round(s * 0.1)))


def artwork(a):
    out = {}
    at, dt = art.Atlas(4096, 2048, bg=(205, 204, 196, 255), pad=6), art.Atlas(4096, 2048, pad=6)

    marks = {}

    def put(name, pic, atlas=None):
        if atlas:
            out[name] = (atlas.add(pic), pic.width / pic.height)
        else:
            marks[name] = pic

    put("bottom", badges.bottom().rotate(90, expand=True), at)
    put("monlabel", monitor_label(), at)
    put("kbpanel", kb_panel(), at)
    put("io", io_strip(), at)
    put("db25", ports.face_art(39.3, 8.7, [q for x, z, _r in ports.rows(25) for q in ((x, z, 0.78),)], [(0, 0, 37.4, 0.5, (120, 118, 114))], bg=(66, 65, 66)), at)
    put("vga", hd15(), at)
    put("minidin", badges.minidin(), at)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/dp_plates.png")
    put("grille", grille())
    put("sideholes", side_holes())
    put("logored", tinted(logo_mask(900), RED))
    put("logogrey", tinted(logo_mask(760), GREY))
    put("logoemb", embossed(logo_mask(700), 6))
    put("bigq", embossed(logo_mask(640, True), 8))
    put("deskpro", art.text("Deskpro  EN", "Lato:bold:italic", 130, (92, 104, 110)))
    put("mv540", mv540())
    for n, f in (("win", badges.windows), ("intel", badges.intel), ("psu", psu_label), ("tco", tco), ("miccover", mic_cover), ("screwpit", screw_pit),
                 ("osd", osd), ("osign", menu_sign), ("pring", power_ring), ("cross", cross), ("kbwarn", kb_warning)):  # fmt: skip
        put(n, f())
    for n in ("power", "disk", "mic", "phones", "eject"):
        put("i" + n, embossed(icon(n), 4, low=(86, 84, 80), face=(150, 147, 140, 0.55)))
    put("lidholes", lid_holes())
    put("v230", art.text("230", SANS_B, 90, (244, 226, 220)))
    put("usbpins", usb_pins())
    put("cd", embossed(cd_mark(), 2))
    put("caution", embossed(caution(), 2))
    put("jacksigns", embossed(jack_signs(), 2))
    put("earth", embossed(earth(), 2))
    put("psign", tinted(icon("power"), GREY))
    for name, pic in sorted(marks.items(), key=lambda q: -q[1].height):  # tall ones first: the shelves pack tighter
        if pic.height > 780:
            pic = pic.resize((round(pic.width * 780 / pic.height), 780), art.Image.LANCZOS)
        put(name, pic, dt)
    dt.im.save(f"{a}/dp_decals.png")
    import keyboard as kb

    from machines import deskproen_desk

    out["keys"] = kb.legends(deskproen_desk.layout(), f"{a}/dp_keys.png", (44, 45, 48), SANS, deskproen_desk.TOP, 7.4, (2048, 1024))
    return out
