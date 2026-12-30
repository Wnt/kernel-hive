"""Artwork of the SGI Fuel, all drawn: marks from traced outlines (marks.py), signs as strokes in millimetres, the rear label set in type.
The unit's own number and bar code on the rear label are left out: the white sticker is blank.
"""

import math

import art
import ports

from machines.fuel import marks

SWATCH = {  # plain colours that share one material
    "void": (9, 9, 10), "black": (24, 24, 26), "blank": (26, 24, 28), "ivory": (201, 195, 181), "shade": (120, 114, 103), "grey": (112, 114, 116),
    "cream": (205, 198, 178), "green": (52, 78, 44), "amber": (150, 130, 52), "gold": (176, 142, 72), "rubber": (30, 30, 31),
    "blueplug": (38, 62, 150), "whiteplug": (206, 203, 194), "cable": (33, 33, 35), "dark": (30, 30, 32), "blade": (38, 38, 41),
}  # fmt: skip
INK = (47, 50, 56)
TILE = (3.58, 4.08)  # two columns and two rows of the perforated sheet


def polys(shapes, w, h, ppm, colour=(255, 255, 255)):
    """Even-odd filled outlines on a clear sheet of w x h mm."""
    from PIL import ImageChops

    k = ppm * 3
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    for p in shapes:
        one = art.Image.new("L", im.size, 0)
        art.ImageDraw.Draw(one).polygon([(x * k, y * k) for x, y in p], fill=255)
        im = ImageChops.difference(im, one)
    im = im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*colour, 0))
    out.putalpha(im)
    return out


class Sign:
    """Line drawing in millimetres, y down."""

    def __init__(self, w, h, ppm=22, colour=INK, pen=0.4):
        self.k, self.ppm, self.w, self.h, self.pen, self.colour = ppm * 3, ppm, w, h, pen, colour
        self.im = art.Image.new("L", (round(w * self.k), round(h * self.k)), 0)
        self.d = art.ImageDraw.Draw(self.im)

    def line(self, *pts, pen=None, ink=255):
        r = (pen or self.pen) * self.k / 2
        q = [(x * self.k, y * self.k) for x, y in pts]
        self.d.line(q, fill=ink, width=max(1, round(2 * r)))
        for x, y in q:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=ink)

    def shut(self, *pts, pen=None):
        self.line(*pts, pts[0], pen=pen)

    def arc(self, cx, cy, r, a0=0, a1=360, pen=None, ry=None, n=40):
        ry = ry or r
        turn = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        self.line(*[(cx + r * math.cos(t), cy + ry * math.sin(t)) for t in turn], pen=pen)

    def poly(self, *pts, ink=255):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=ink)

    def disc(self, x, y, r, ink=255):
        self.d.ellipse(((x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k), fill=ink)

    def done(self):
        im = self.im.resize((round(self.w * self.ppm), round(self.h * self.ppm)), art.Image.LANCZOS)
        out = art.Image.new("RGBA", im.size, (*self.colour, 0))
        out.putalpha(im)
        return out


def typed(s, spec, cap, ppm, colour=INK):
    """One line whose capitals are `cap` mm high."""
    f = art.font(spec, 200)
    _, y0, _, y1 = f.getbbox("H")
    return art.text(s, spec, 200 * cap * ppm / (y1 - y0), colour, 2)


def signs():
    """The printed signs of the rear panel; key -> picture. Sizes in mm come from the straightened rear photo."""
    out = {}
    s = Sign(7, 3.6)  # keyboard
    s.shut((0.3, 0.3), (6.7, 0.3), (6.7, 3.3), (0.3, 3.3), pen=0.34)
    s.line((1.5, 1.45), (5.6, 1.45), pen=0.34)
    s.line((1.5, 2.2), (5.6, 2.2), pen=0.34)
    out["kbd"] = s
    s = Sign(8.4, 4.2)  # mouse
    s.arc(2.2, 2.1, 1.9, 90, 270, 0.34)
    s.line((2.2, 0.2), (4.6, 0.2), (4.6, 4.0), (2.2, 4.0), pen=0.34)
    s.line((3.4, 0.2), (3.4, 4.0), pen=0.3)
    s.line((3.4, 1.4), (4.6, 1.4), pen=0.3)
    s.line((3.4, 2.7), (4.6, 2.7), pen=0.3)
    s.line((4.6, 2.05), (5.7, 1.7), (6.3, 2.2), (7.0, 1.8), (8.1, 1.7), pen=0.34)
    out["mouse"] = s
    s = Sign(7.2, 4.6)  # USB trident
    s.disc(0.7, 2.4, 0.62)
    s.line((0.7, 2.4), (6.0, 2.4), pen=0.36)
    s.poly((5.6, 1.85), (7.1, 2.4), (5.6, 2.95))
    s.line((1.9, 2.4), (3.1, 0.7), (4.4, 0.7), pen=0.32)
    s.disc(4.7, 0.7, 0.5)
    s.line((2.7, 2.4), (3.8, 4.0), (4.8, 4.0), pen=0.32)
    s.poly((4.6, 3.55), (5.5, 3.55), (5.5, 4.45), (4.6, 4.45))
    out["usb"] = s
    s = Sign(2.8, 8.0)  # serial: I O I O I on end
    for y in (0.3, 4.0, 7.7):
        s.line((0.3, y), (2.5, y), pen=0.34)
    for y in (2.15, 5.85):
        s.arc(1.4, y, 1.05, pen=0.34)
    out["serial"] = s
    s = Sign(2.4, 3.6)
    s.line((0.35, 1.0), (0.6, 0.5), (1.2, 0.25), (1.8, 0.5), (2.0, 1.1), (1.7, 1.8), (0.3, 3.35), (2.1, 3.35), pen=0.36)
    out["two"] = s
    s = Sign(1.4, 3.2)
    s.line((0.3, 0.7), (0.95, 0.25), (0.95, 3.0), pen=0.36)
    out["one"] = s
    s = Sign(4.4, 4.6)
    s.line((0.3, 4.3), (1.9, 0.3), pen=0.32)
    s.line((2.4, 4.3), (4.0, 0.3), pen=0.32)
    out["par"] = s
    s = Sign(7.6, 6.0)  # network
    for x, y in ((3.8, 0.95), (2.1, 5.0), (5.6, 5.0)):
        s.shut((x - 0.75, y - 0.75), (x + 0.75, y - 0.75), (x + 0.75, y + 0.75), (x - 0.75, y + 0.75), pen=0.3)
    s.line((0.2, 3.0), (7.4, 3.0), pen=0.32)
    s.line((3.8, 1.7), (3.8, 3.0), pen=0.3)
    s.line((2.1, 3.0), (2.1, 4.2), pen=0.3)
    s.line((5.6, 3.0), (5.6, 4.2), pen=0.3)
    out["net"] = s
    s = Sign(13.9, 3.3)  # L1 PORT, single strokes as printed
    p = 0.36
    s.line((0.3, 0.3), (0.3, 3.0), (1.7, 3.0), pen=p)
    s.line((2.3, 0.8), (2.9, 0.3), (2.9, 3.0), pen=p)
    s.line((5.1, 3.0), (5.1, 0.3), (6.2, 0.3), (6.7, 0.7), (6.7, 1.3), (6.2, 1.7), (5.1, 1.7), pen=p)
    s.line((7.6, 1.1), (7.8, 0.5), (8.4, 0.28), (9.0, 0.5), (9.2, 1.1), (9.2, 2.2), (9.0, 2.8), (8.4, 3.02), (7.8, 2.8), (7.6, 2.2), (7.6, 1.1), pen=p)
    s.line((10.1, 3.0), (10.1, 0.3), (11.1, 0.3), (11.6, 0.7), (11.6, 1.2), (11.1, 1.6), (10.1, 1.6), pen=p)
    s.line((10.9, 1.6), (11.7, 3.0), pen=p)
    s.line((12.0, 0.3), (13.6, 0.3), pen=p)
    s.line((12.8, 0.3), (12.8, 3.0), pen=p)
    out["l1"] = s
    s = Sign(4.4, 3.6)  # monitor
    s.shut((0.3, 0.3), (4.1, 0.3), (4.1, 2.4), (0.3, 2.4), pen=0.4)
    s.line((2.2, 2.4), (2.2, 3.1), pen=0.7)
    s.line((1.2, 3.25), (3.2, 3.25), pen=0.4)
    out["display"] = s
    s = Sign(5.6, 3.2)  # stereo glasses
    s.shut((0.4, 2.2), (0.9, 1.6), (1.9, 1.7), (2.0, 2.5), (1.3, 3.0), (0.6, 2.8), pen=0.3)
    s.poly((3.0, 1.6), (4.4, 0.6), (5.1, 0.9), (4.9, 1.9), (3.9, 2.5), (3.1, 2.3))
    s.line((1.9, 1.8), (3.1, 1.8), pen=0.34)
    s.line((0.4, 2.2), (1.0, 1.0), pen=0.26)
    s.line((4.4, 0.6), (4.0, 0.2), pen=0.26)
    out["stereo"] = s
    s = Sign(8, 8, colour=(108, 22, 32), pen=0.62)  # moulded power sign on the red button
    s.arc(4, 4.3, 2.7, -55, 235)
    s.line((4, 0.9), (4, 4.2))
    out["power"] = s
    s = Sign(4.8, 5.4, colour=(232, 229, 220), pen=0.42)
    s.arc(2.4, 2.4, 1.75, 150, 390)
    s.line((0.85, 3.0), (0.85, 4.6), pen=0.95)
    s.line((3.95, 3.0), (3.95, 4.6), pen=0.95)
    out["phones"] = s
    return {k: v.done() for k, v in out.items()}


def disc_logo():
    """The Compact Disc mark of the drive tray, moulded in the ivory: only its shadow lines show."""
    s = Sign(12, 8.4, colour=(158, 151, 136), pen=0.5)
    s.line((1.2, 0.8), (1.2, 3.4), pen=0.8)
    for x in (2.6, 5.2, 7.8, 10.4):
        s.shut((x - 0.8, 0.8), (x + 0.6, 0.8), (x + 0.6, 2.2), (x - 0.8, 2.2), pen=0.34)
    s.line((5.0, 3.4), (1.4, 3.4), (1.0, 4.0), (1.0, 6.0), (1.4, 6.6), (5.0, 6.6), pen=1.05)
    s.line((6.6, 3.4), (10.2, 3.4), (10.9, 4.0), (10.9, 6.0), (10.2, 6.6), (6.6, 6.6), (6.6, 3.4), pen=1.05)
    s.line((1.0, 7.9), (10.9, 7.9), pen=0.42)
    return s.done()


def lens():
    """Clear light bar without power: the dark lamp board shows through its left half, the right half is a light mauve wall; both ends are frosted."""
    from PIL import ImageFilter

    w, h, k = 8, 140, 12
    im = art.Image.new("RGB", (w * k, h * k))
    d = art.ImageDraw.Draw(im)

    def mix(a, b, t):
        return tuple(round(p + (q - p) * max(0.0, min(1.0, t))) for p, q in zip(a, b, strict=True))

    for y in range(h):
        end = max((16 - y) / 7, (y - 98) / 14)  # frosted ends
        board = mix((46, 50, 57), (122, 114, 124), end)
        wall = mix((158, 112, 125), (150, 126, 136), end)
        for x in range(w * k):
            t = x / (w * k)
            c = board if t < 0.47 else mix(board, (206, 176, 186), (t - 0.47) / 0.05) if t < 0.56 else wall if t < 0.9 else mix(wall, (200, 164, 174), (t - 0.9) / 0.1)
            d.rectangle((x, y * k, x, y * k + k), fill=c)
    for i in range(6):
        y = (22 + i * 12.6) * k
        d.rectangle((0.04 * w * k, y, 0.40 * w * k, y + 4.6 * k), fill=(40, 41, 50))
        d.rectangle((0.16 * w * k, y + 1.4 * k, 0.29 * w * k, y + 3.0 * k), fill=(122, 118, 116))
    return im.filter(ImageFilter.GaussianBlur(5)).resize((56, 980), art.Image.LANCZOS)


def mesh_tile(path):
    """Bright perforated steel: holes in staggered columns, 2.04 mm apart up and down, columns 1.79 mm apart, 1.53 mm wide (0.75 of the pitch in two photos)."""
    n = 512
    im = art.Image.new("RGB", (n, n), (146, 144, 137))
    d = art.ImageDraw.Draw(im)
    kx, kz = n / TILE[0], n / TILE[1]

    def spot(x, z, r, c, dx=0.0, dz=0.0):
        for a in (-TILE[0], 0, TILE[0]):
            for b in (-TILE[1], 0, TILE[1]):
                u, v = x + a + dx, z + b + dz
                d.ellipse(((u - r) * kx, (v - r) * kz, (u + r) * kx, (v + r) * kz), fill=c)

    for x, z in ((0.9, 0.51), (0.9, 2.55), (2.69, 1.53), (2.69, 3.57)):
        spot(x, z, 0.80, (110, 109, 105))
        spot(x, z, 0.765, (205, 203, 194), 0.02, 0.04)  # the lit lower edge of the hole
        spot(x, z, 0.74, (24, 25, 27), -0.02, -0.03)
    im.save(path)


def zinc(path, seed=3):
    """Faint cloudy grey of galvanised sheet, tileable."""
    import numpy as np

    rng = np.random.default_rng(seed)
    n = 512
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
    q = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * ((k > 5) & (k < 60)) / np.maximum(k, 1) ** 0.7).real
    q = 245 + 2.0 * q / q.std()
    art.Image.fromarray(np.clip(q, 0, 255).astype("uint8")).convert("RGB").save(path)


def label(ppm=12.6):
    """Rear label, 154 x 51.3 mm; (0, 0) is rx 26.9, ry 108.5 of the straightened photo."""
    w, h, k = 154.0, 51.3, ppm * 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (228, 230, 232))
    d = art.ImageDraw.Draw(im)
    ink = (62, 60, 62)

    def put(pic, x, y):
        im.paste(pic, (round(x * k), round(y * k)), pic)

    def line(s, x, y, cap, spec="Helvetica", right=False, wide=None, colour=ink):
        """Baseline at y; `wide` spreads the words to a measured width."""
        b = art.font(spec, 100).getbbox("H")
        f = art.font(spec, 100 * cap * k / (b[3] - b[1]))
        if wide:
            words = s.split()
            ln = [f.getlength(q) for q in words]
            gap = (wide * k - sum(ln)) / max(1, len(words) - 1)
            p = x * k
            for q, a in zip(words, ln, strict=True):
                d.text((p, y * k), q, font=f, fill=colour, anchor="ls")
                p += a + gap
        else:
            d.text((x * k, y * k), s, font=f, fill=colour, anchor="rs" if right else "ls")

    dark = (54, 50, 52)
    q = 16.2 / 28.98
    put(polys([[(x * q, y * q) for x, y in p] for p in marks.SGI], 16.4, 13.7, k, dark), 4.1, 6.3)
    q = 50.6 / 79.3
    put(polys([[(x * q, y * q) for x, y in p] for p in marks.WORD + marks.FUEL], 50.9, 6.6, k, dark), 4.0, 26.7)
    d.rectangle((3.9 * k, 36.9 * k, 59.6 * k, 46.6 * k), outline=ink, width=round(0.22 * k))
    d.rounded_rectangle((4.7 * k, 37.5 * k, 52.2 * k, 46.3 * k), 1.0 * k, fill=(236, 236, 235))
    line("B1", 1.1, 49.6, 1.0)
    x, t = 76.4, 1.13
    for i, s in enumerate(("This device complies with Part 15 of the FCC rules. Operation is subject to the following",
                           "two conditions: (1) This device may not cause harmful interference, and (2) This device must",
                           "accept any interference received, including interference that may cause undesired operation.")):  # fmt: skip
        line(s, x, 4.7 + 2.22 * i, t, wide=75.6 if i < 2 else 74.2)
    japanese = ("この装置は、商工業地域で使用されるべき第一種情報装置です。", "住宅地域又はその隣接した地域で使用するとラジオ、テレビジョン受", "信機等に受信障害を与えることがあります。")
    for i, s in enumerate(japanese):
        f = art.font("Hiragino Kaku Gothic ProN", 1.95 * k)
        step = (75.4 if i < 2 else 53.0) / len(s)
        for j, c in enumerate(s):
            d.text(((x + j * step) * k, (12.3 + 2.85 * i) * k), c, font=f, fill=ink, anchor="ls")
    line("This Class A digital apparatus meets all requirements of the Canadian Interference-Causing", x, 20.95, t, wide=75.4)
    line("Equipment Regulations.", x, 23.15, t)
    line("Cet appareil numérique de la classe A respecte toutes les exigences du Règlements sur le", x, 26.15, t, wide=75.4)
    line("matériel brouilleur du Canada.", x, 28.35, t)
    s = Sign(8.2, 7.6, ppm * 2, ink, 0.55)  # CSA
    s.arc(3.4, 3.4, 3.0, 38, 322, 0.62)
    s.line((2.75, 2.3), (2.3, 1.95), (1.65, 2.2), (1.6, 2.95), (2.6, 3.7), (2.65, 4.5), (2.0, 4.85), (1.4, 4.5), pen=0.5)
    s.line((3.3, 4.85), (4.35, 1.9), (5.4, 4.85), pen=0.5)
    s.line((3.7, 3.9), (5.0, 3.9), pen=0.42)
    s.arc(7.1, 3.4, 0.72, pen=0.16)
    s.line((6.9, 3.8), (6.9, 3.0), (7.25, 3.05), (7.25, 3.4), (6.9, 3.4), pen=0.14)
    put(s.done(), 76.6, 30.0)
    line("C", 76.4, 37.4, 1.05, "Helvetica:bold")
    line("US", 83.0, 37.4, 1.05, "Helvetica:bold")
    line("LR63100", 77.5, 38.5, 0.95)
    s = Sign(6.9, 6.9, ppm * 2, ink)  # C-tick
    s.disc(3.4, 3.4, 3.3)
    s.poly((2.2, 1.7), (3.3, 4.5), (6.9, 0.2), (5.4, -0.4), (3.5, 2.6), (3.2, 1.6), ink=0)
    s.poly((6.8, 1.0), (5.0, 3.0), (6.9, 4.0), ink=0)
    put(s.done(), 94.3, 30.0)
    line("ACN 006770789", 92.2, 38.6, 0.95, wide=10.7)
    s = Sign(9.6, 7.0, ppm * 2, ink, 0.95)
    s.arc(3.6, 3.5, 2.95, 95, 265)
    s.arc(9.1, 3.5, 2.95, 95, 265)
    s.line((6.3, 3.5), (8.5, 3.5))
    put(s.done(), 108.3, 30.0)
    line("VCCI", 76.2, 42.9, 2.0)
    line("Class A", 76.7, 45.5, 1.45)
    line("100-240 VAC", 89.9, 42.9, 1.5)
    line("4-2A, 50-60 Hz", 88.8, 45.5, 1.5)
    line("CISPR 22", 108.0, 42.7, 1.45)
    line("Class A", 109.1, 45.4, 1.45)
    din, thin = "DIN Alternate", (92, 90, 92)  # the printed face is lighter than the type at hand
    line("Model No.: CMN017", 76.0, 49.6, 1.7, din, wide=20.2, colour=thin)
    line("Made in the USA", 100.7, 49.6, 1.7, din, wide=17.3, colour=thin)
    for s, y in (("Silicon Graphics, Inc.", 32.1), ("100 North Cashman Drive", 34.3), ("Chippewa Falls, WI   54729", 36.5), ("www.sgi.com", 39.9),
                 ("Copyright 2002 Silicon Graphics, Inc.", 43.5), ("All rights reserved", 46.0), ("024-1686-001", 49.8)):  # fmt: skip
        line(s, 151.9, y, 1.42, din, True, colour=thin)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def cross():
    """Cross recess of a screw."""
    n = 96
    im = art.Image.new("L", (n * 2, n * 2), 0)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((n * 0.78, n * 0.2, n * 1.22, n * 1.8), 14, fill=255)
    d.rounded_rectangle((n * 0.2, n * 0.78, n * 1.8, n * 1.22), 14, fill=255)
    out = art.Image.new("RGBA", (n, n), (34, 34, 36, 0))
    out.putalpha(im.resize((n, n), art.Image.LANCZOS))
    return out


def dvi():
    """DVI-I socket face: 24 square contacts and the analogue cross."""
    ivory, hole = (190, 176, 146), (74, 56, 34)
    s = [(-10.3 + i * 1.93, 1.95 - j * 1.95, 1.05, 1.05, hole) for i in range(8) for j in range(3)]
    s += [(8.3, 0, 5.2, 0.5, (96, 74, 44))] + [(x, z, 0.95, 0.95, hole) for x in (7.0, 9.6) for z in (1.3, -1.3)]
    return ports.face_art(25.4, 8.2, slots=s, bg=ivory)


def ps2():
    """Keyboard and mouse socket: a mini-DIN turned a quarter, the key on the viewer's right."""
    pins = [(2.4, -1.3), (2.4, 1.3), (0.1, -3.3), (0.1, 3.3), (-2.4, -2.1), (-2.4, 2.1)]
    return ports.face_art(9.6, 9.6, [(x, z, 0.62) for x, z in pins], [(1.2, 0, 2.6, 1.6, (6, 6, 7))])


def stereo():
    return ports.face_art(9.6, 9.6, [(-2.4, -0.4, 0.6), (2.4, -0.4, 0.6)], [(0, 1.7, 1.7, 1.2, (8, 8, 9)), (0, -2.6, 2.2, 2.0, (8, 8, 9))], bg=(44, 47, 58))


def artwork(a):
    from machines.fuel import keys_art as fuel_keys_art

    out = {}
    at = art.Atlas(2048, 1024, pad=6)

    def put(n, pic):
        out[n] = (at.add(pic), pic.width / pic.height)

    word = polys(marks.WORD, 79.3, 10.03, 20)
    word.alpha_composite(polys(marks.FUEL, 79.3, 10.03, 20, (240, 134, 40)))
    put("word", word)
    put("sgi", polys(marks.SGI, 28.98, 24.3, 14))
    for n, p in signs().items():
        put(n, p)
    put("disc", disc_logo())
    put("cross", cross())
    for n, s in (("t_swap", "Swap Ready"), ("t_genlock", "Genlock"), ("t_r", "R"), ("t_l", "L")):
        put(n, typed(s, "DIN Alternate", 1.7, 26))
    put("t_m3", typed("M 3", "DIN Alternate", 3.6, 14, (104, 114, 114)))
    fuel_keys_art.decals(put)
    at.im.save(f"{a}/fuel_decals.png")

    sheets = []  # packed by height, the tallest first

    def sheet(n, pic):
        sheets.append((n, pic.convert("RGB")))

    sheet("label", label())
    sheet("lens", lens().resize((56, 330)))
    for n, pic in (("db25", ports.face_art(39.3, 8.7, ports.rows(25, r=0.6))), ("dvi", dvi()), ("ps2", ps2()), ("din3", stereo())):
        sheet(n, pic.resize((pic.width // 2, pic.height // 2), art.Image.LANCZOS))
    fuel_keys_art.plates(sheet)
    sh = art.Atlas(2048, 1024, bg=(128, 128, 128, 255), pad=6)
    for n, pic in sorted(sheets, key=lambda s: -s[1].height):
        out[n] = (sh.add(pic), pic.width / pic.height)
    patch = {}
    for n, c in SWATCH.items():
        r = sh.add(art.Image.new("RGB", (16, 16), c))
        patch[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    sh.im.convert("RGB").save(f"{a}/fuel_plates.png")
    out["swatch"] = patch
    mesh_tile(f"{a}/fuel_mesh.png")
    zinc(f"{a}/fuel_zinc.png")
    out.update(fuel_keys_art.legends(a))
    return out
