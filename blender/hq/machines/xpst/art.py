"""Printed matter of the Dell Dimension XPS T500 desk set, drawn with Pillow: the Dell mark, the badge
plate, the three factory stickers, the display's rating plate and the small see-through marks.

The Dell mark is traced off a straightened photo of the front badge (LOGO, thousandths of its width).
Nimbus Sans, Nimbus Roman and URW Gothic stand in for the makers' faces; wording and line breaks are
the real ones. No serial numbers or service tags: their places are left blank.
"""

import math

import art

INK = (30, 32, 38)
BLUE = (54, 70, 146)
GREY = (122, 126, 132)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#1a1b1d", "void": "#060607", "black": "#141416", "gold": "#b3924a", "silver": "#dcdee1", "blue": "#3a4a98",
          "psu": "#bcb8bb", "bracket": "#b9b1a4", "copper": "#b79a86", "red": "#c8372c", "cream": "#cfc8b2", "purple": "#4f42a6",
          "teal": "#2d8f80", "vgablue": "#2b3f8c", "led": "#9fc22a", "ledoff": "#6e7068", "wheel": "#75777a", "brass": "#a58a4c",
          "white": "#e4e2da", "rubber": "#5c6056", "ferrite": "#dcd7c8", "steelp": "#a9a9a6", "button": "#dcd7ca", "groove": "#77736a", "knobc": "#d8d2bf",
          "baroff": "#47474a", "diagoff": "#4e494b", "tray": "#3a3b3f", "well": "#08080a", "doorback": "#8f8c84"}  # fmt: skip

# x 0..1000 along the mark, y in the same unit from the top of the letters down
D_OUT = [(0, 0), (160, 0), (205, 12), (238, 40), (262, 88), (267, 163), (246, 202), (214, 236), (170, 252), (0, 252)]
D_IN = [(92, 62), (140, 62), (170, 82), (183, 126), (172, 172), (140, 192), (92, 192)]
E_OUT = [(258, 88), (421, -2), (467, 23), (330, 104), (371, 135), (513, 50), (554, 73), (421, 160), (457, 186), (612, 98),
         (612, 166), (431, 268), (262, 170)]  # fmt: skip
L1 = [(613, 4), (691, 4), (691, 196), (791, 196), (787, 258), (613, 258)]
L2 = [(828, 0), (913, 0), (913, 192), (1000, 192), (996, 252), (828, 252)]
ASPECT = 1000 / 270  # width over height of the picture


def logo(d, x, y, w, ink, hole):
    """The Dell mark, w pixels wide, its top left corner at x, y; `hole` fills the eye of the D."""
    k = w / 1000

    def poly(p, c):
        d.polygon([(x + a * k, y + (b + 2) * k) for a, b in p], fill=c)

    for p in (D_OUT, E_OUT, L1, L2):
        poly(p, ink)
    poly(D_IN, hole)


class Sheet:
    """A drawing board in millimetres, drawn at twice the size it is kept at."""

    def __init__(self, w, h, k, bg):
        self.w, self.h, self.k, self.mode = w, h, k * 2, "RGBA" if len(bg) == 4 else "RGB"
        self.im = art.Image.new(self.mode, (round(w * k) * 2, round(h * k) * 2), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def w_(self, t):
        return max(1, round(t * self.k))

    def text(self, x, y, size, s, spec="Nimbus Sans", ink=INK, anchor="ls", track=0.0, wide=1.0):
        """`size` is the type size (cap height about 0.72 of it); `wide` stretches, `track` spreads."""
        f = art.font(spec, size * self.k)
        if wide != 1.0:
            pad = 8
            x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
            t = art.Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (*ink[:3], 0))
            art.ImageDraw.Draw(t).text((pad - x0, pad - y0), s, font=f, fill=(*ink[:3], 255), anchor="ls")
            t = t.resize((round(t.width * wide), t.height), art.Image.LANCZOS)
            left = x * self.k - (t.width / 2 if anchor[0] == "m" else t.width if anchor[0] == "r" else pad * wide)
            self.im.paste(t, (round(left), round(y * self.k + y0 - pad)), t)
            return
        if track:
            n = sum(self.d.textlength(c, font=f) / self.k + track for c in s) - track
            x -= {"m": n / 2, "r": n}.get(anchor[0], 0)
            for c in s:
                self.d.text((x * self.k, y * self.k), c, font=f, fill=ink, anchor="ls")
                x += self.d.textlength(c, font=f) / self.k + track
            return
        self.d.text((x * self.k, y * self.k), s, font=f, fill=ink, anchor=anchor)

    def line(self, pts, t, ink=INK):
        self.d.line(self.p(pts), fill=ink, width=self.w_(t), joint="curve")

    def poly(self, pts, ink=INK):
        self.d.polygon(self.p(pts), fill=ink)

    def rect(self, x0, y0, x1, y1, ink=None, t=0.0, line=INK, r=0.0):
        a = {"fill": ink, "outline": line if t else None, "width": self.w_(t) if t else 0}
        self.d.rounded_rectangle((x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k), r * self.k, **a)

    def oval(self, x, y, rx, ry=None, ink=None, t=0.0, line=INK):
        ry = rx if ry is None else ry
        box = ((x - rx) * self.k, (y - ry) * self.k, (x + rx) * self.k, (y + ry) * self.k)
        self.d.ellipse(box, fill=ink, outline=line if t else None, width=self.w_(t) if t else 0)

    def arc(self, x, y, r, a, b, t, ink=INK, ry=None):
        ry = r if ry is None else ry
        self.d.arc(
            ((x - r) * self.k, (y - ry) * self.k, (x + r) * self.k, (y + ry) * self.k), a, b, fill=ink, width=self.w_(t)
        )

    def logo(self, x, y, w, ink, hole):
        logo(self.d, x * self.k, y * self.k, w * self.k, ink, hole)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS).convert("RGBA")


def badge_plate():
    """ "Dimension XPS T500", 32.4 x 11.2 mm, satin silver."""
    s = Sheet(32.4, 11.2, 36, (196, 200, 205))
    for i, c in enumerate("Dimension"):
        x = (2.05, 6.15, 7.95, 12.7, 16.1, 19.4, 22.7, 24.7, 28.1)[i]
        for o, ink in ((0.13, (232, 236, 245)), (0.0, BLUE)):
            for q in range(-3, 4):  # the squeeze thins the stems: 0.3 mm wider again, 1.0 mm as on the plate
                s.text(x - o + 0.05 * q, 5.6 - o, 5.5, c, "Nimbus Sans:bold", ink, wide=0.84)
    for x, c in zip((5.97, 9.06, 12.06, 17.1, 20.1, 22.8, 25.6), "XPST500", strict=True):
        s.text(x, 9.7, 3.7, c, "Nimbus Sans Narrow:bold", (66, 68, 77))
    return s.done()


def zinc(a, n=256):
    """Tile for `speck`: galvanised sheet as on U1's rear, pale grey with soft clouds and fine rolling marks."""
    import numpy as np

    rng = np.random.default_rng(500)
    fy, fx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, indexing="ij")

    def cloud(sx, sy):  # smooth noise that joins at the edges
        f = np.fft.fft2(rng.normal(0, 1, (n, n))) * np.exp(-((fx / sx) ** 2) - (fy / sy) ** 2)
        v = np.fft.ifft2(f).real
        return v / v.std()

    v = 238 + 2.6 * cloud(9, 9) + 2.4 * cloud(26, 26) + 2.0 * cloud(6, 70) + rng.normal(0, 2, (n, n))
    warm = 0.8 * cloud(7, 7)
    rgb = np.stack([v + warm, v, v - 1 - warm], -1)
    art.Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).save(f"{a}/xpst_zinc.png")


def star(s, x, y, r, ink, turn=0.0):
    pts = []
    for i in range(10):
        a, q = math.radians(-90 + 36 * i) + turn, r if i % 2 == 0 else r * 0.4
        pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    s.poly(pts, ink)


def europe():
    """Round "Made in Europe" label, 25 mm: twelve stars, the Dell mark, the words along the foot."""
    bg = (206, 202, 190)
    s = Sheet(25, 25, 34, bg)
    s.oval(12.5, 12.5, 12.4, t=0.12, line=(176, 172, 160))
    for i in range(12):
        a = math.radians(30 * i + 3)
        star(s, 12.5 + 8.9 * math.cos(a), 12.2 + 8.9 * math.sin(a), 1.35, INK, 0.05)
    s.logo(6.5, 10.7, 11.4, INK, bg)
    s.text(18.2, 11.6, 1.1, "TM", ink=INK)
    im = s.im
    f = art.font("Nimbus Roman:bold", 2.15 * s.k)
    words = "Made in Europe"
    for i, c in enumerate(words):
        a = 172 - (i + 0.5) * 164 / len(words)
        t = art.Image.new("RGBA", (round(4 * s.k),) * 2, (*INK, 0))
        art.ImageDraw.Draw(t).text((2 * s.k, 2 * s.k), c, font=f, fill=INK, anchor="mm")
        t = t.rotate(-(a - 90), art.Image.BICUBIC)
        q = math.radians(a)
        x, y = 12.5 + 11.15 * math.cos(q), 12.5 + 11.15 * math.sin(q)
        im.paste(t, (round((x - 2) * s.k), round((y - 2) * s.k)), t)
    return s.done()


def intel():
    """Intel inside, Pentium III: the swirl on satin silver, 19 x 25.4 mm."""
    s = Sheet(19, 25.4, 34, (158, 162, 170))
    s.rect(0.15, 0.15, 18.85, 25.25, t=0.25, line=(186, 190, 196))
    c = (43, 47, 62)
    # the swirl: a loop left open at the upper right, thicker below
    pts = [
        (
            9.6 + (7.3 + 0.35 * math.sin(math.radians(a))) * math.cos(math.radians(a)),
            10.9 + 6.1 * math.sin(math.radians(a)),
        )
        for a in range(-52, 292, 8)
    ]
    s.line(pts, 0.75, c)
    s.line([(12.0, 4.0), (14.4, 4.3), (15.9, 5.4), (16.0, 7.0)], 0.75, c)
    s.text(8.6, 10.5, 3.8, "intel", "URW Gothic:semibold", c, "ms")
    s.text(14.7, 7.2, 1.5, "®", ink=c)
    s.text(9.5, 14.2, 3.7, "inside", "URW Gothic:semibold", c, "ms")
    s.text(1.6, 22.2, 3.1, "pentium", "Nimbus Sans", c, wide=1.1)
    s.text(14.0, 20.8, 1.2, "®", ink=c)
    for i in range(3):
        x = 15.0 + 1.15 * i
        s.poly([(x, 18.6), (x + 0.8, 18.6), (x + 0.62, 21.2), (x + 0.2, 21.2)], (52, 140, 76))
        s.oval(x + 0.4, 22.0, 0.36, ink=(52, 140, 76))
    return s.done()


def windows():
    """Designed for Microsoft Windows NT, Windows 98: 19 x 25.4 mm, gold on the camera, silver to the eye."""
    s = Sheet(19, 25.4, 34, (187, 181, 170))
    s.rect(0.15, 0.15, 18.85, 25.25, t=0.25, line=(216, 211, 200))
    c = (32, 30, 34)
    s.text(9.5, 3.5, 2.5, "Designed for", ink=c, anchor="ms", track=0.1)

    def wave(x):
        return 0.55 * math.sin((x - 8.6) / 7.2 * 2 * math.pi)

    def pane(x0, x1, y0, y1, ink):
        n = 8
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        s.poly([(x, y0 + wave(x)) for x in xs] + [(x, y1 + wave(x)) for x in reversed(xs)], ink)

    pane(8.6, 16.2, 5.4, 14.2, c)
    for x0, y0, ink in (
        (9.4, 6.4, (200, 74, 52)),
        (12.9, 6.4, (96, 160, 84)),
        (9.4, 10.2, (76, 116, 190)),
        (12.9, 10.2, (226, 196, 66)),
    ):
        pane(x0, x0 + 2.6, y0, y0 + 2.9, ink)
    for i in range(5):  # the flag breaks up into squares towards the left
        for j in range(7):
            q = 0.95 - 0.13 * i
            x, y = 7.6 - 1.35 * i, 5.8 + 1.22 * j + wave(8.6 - i * 0.9)
            ink = c if j in (0, 3, 6) else (204, 104, 76) if j < 3 else (110, 140, 200)
            s.rect(x - q / 2, y - q / 2, x + q / 2, y + q / 2, ink)
    s.text(9.4, 17.6, 2.95, "Microsoft", ink=c, anchor="ms", track=0.13)
    s.line([(2.4, 18.4), (16.6, 18.4)], 0.18, c)
    s.text(2.5, 21.0, 2.5, "Windows NT", ink=c, track=-0.02)
    s.text(2.5, 23.7, 2.5, "Windows 98", ink=c, track=-0.02)
    s.text(15.6, 15.4, 1.1, "®", ink=c)
    s.text(16.0, 19.9, 1.1, "®", ink=c)
    s.text(11.7, 22.4, 1.1, "®", ink=c)
    return s.done()


RATING = [
    "J applicable at date of manufacture.This device complies with part 15 of the", "FCC Rules. Operation is subject to the following two conditions:",
    "(1) This device may not cause harmful interference. and", "(2) This device must accept any interference received, including interference",
    "       that may cause undesired operation.", "This class B digital apparatus complies with Canadian ICES-003",
    "Cet appareil numérique de la classe B est conforme à la norme", "NMB-003 du Canada.",
    "Die in diesen Gerät enistehende Röntgenstrahlung ist durch eine", "eigensichere Kathodenstrahlröhre nach Anlage III Röntgenverordung",
    "ausreichend abgeschirmt. Beschleunigungsspannung: Maximal 27.5 kV", "Apparatet ma kun tilkoples jordet stikkontakt.",
    "Apparaten skall anslutas till jordat uttag när den ansluts till ett nätverk", "Laite on liitettävä suojakosketinpistorasiaan.",
]  # fmt: skip


def marks_plate(s, p):
    """The approval marks on the right half of the rating plate; `p` turns picture places into mm."""

    def ring(x, y, c, spec="Nimbus Roman:bold"):
        a, b = p(x, y)
        s.oval(a, b, 3.35, t=0.28)
        s.text(a, b + 1.75, 5.2, c, spec, anchor="ms")

    ring(1070, 638, "N")
    ring(1166, 637, "FI", "Nimbus Sans:bold")
    ring(1070, 713, "S")
    ring(1166, 711, "D")
    a, b = p(1028, 455)
    s.rect(a - 3.8, b - 2.7, a + 3.8, b + 2.7, t=0.22, r=0.9)
    s.rect(a - 3.2, b - 2.1, a + 3.2, b + 2.1, t=0.18, r=0.6)
    s.text(a, b + 1.1, 3.2, "VCI", "Nimbus Sans:oblique", anchor="ms")
    a, b = p(1150, 452)
    s.line(
        [
            (a - 3.6, b - 2.4),
            (a - 2.6, b - 3.2),
            (a + 2.6, b - 3.2),
            (a + 3.6, b - 2.4),
            (a + 0.8, b + 3.2),
            (a - 0.8, b + 3.2),
            (a - 3.6, b - 2.4),
        ],
        0.32,
    )
    s.text(a, b + 0.9, 4.2, "B", "Nimbus Roman:bold", anchor="ms")
    a, b = p(1266, 460)
    s.text(a, b, 3.7, "NOM", "Nimbus Sans Narrow:bold", anchor="ms", wide=1.05)
    s.text(a, b + 3.0, 3.4, "166", "Nimbus Sans:bold", anchor="ms")
    s.line([(a + 3.6, b - 2.9), (a + 6.8, b - 2.9), (a + 6.8, b - 0.4), (a + 3.6, b - 0.4), (a + 3.6, b - 2.9)], 0.18)
    s.line([(a + 5.2, b - 3.6), (a + 5.2, b - 1.6), (a + 7.4, b - 1.6)], 0.18)
    s.text(a + 5.3, b + 0.7, 1.2, "NYCE", "Nimbus Sans:bold", anchor="ms")
    a, b = p(857, 543)
    s.rect(a - 4.9, b - 4.7, a + 4.9, b + 4.7, t=0.35)
    s.line([(a + 3.2, b - 3.4), (a - 2.6, b - 0.2), (a + 3.6, b - 0.9), (a - 2.8, b + 3.4)], 0.55)
    s.line([(a - 2.6, b - 0.2), (a - 3.4, b + 0.8), (a - 1.2, b + 0.8), (a + 3.6, b - 0.9)], 0.3)
    t = art.text("982015-00", "Nimbus Sans", 1.9 * s.k, INK, 2).rotate(90, expand=True)
    s.im.paste(t, (round(p(787, 0)[0] * s.k), round((b - t.height / s.k / 2) * s.k)), t)
    a, b = p(975, 545)
    for q in (0, 5.4):
        s.arc(a + 0.6 + q, b, 2.8, 95, 265, 0.75)
    s.line([(a + 3.3, b), (a + 5.6, b)], 0.75)
    a, b = p(1115, 547)
    s.oval(a, b, 2.9, ink=INK)
    s.arc(a + 0.6, b - 0.4, 1.4, 100, 330, 0.55, (214, 213, 214))
    s.poly([(a - 1.0, b), (a + 0.7, b + 1.9), (a + 0.9, b + 0.9), (a - 0.3, b - 0.3)], (214, 213, 214))
    a, b = p(1168, 521)
    s.logo(a, b, 18.2, INK, (214, 213, 214))
    s.text(a + 17.9, b + 0.5, 0.9, "®")
    a, b = p(746, 646)
    s.oval(a, b, 3.2, t=0.4)
    s.text(a - 0.9, b + 0.7, 3.6, "U", anchor="ms")
    s.text(a + 1.0, b + 1.9, 3.6, "L", anchor="ms")
    for i, t in enumerate(("64E9", "Listed", "UL1950", "E118405")):
        s.text(*p(785, 634 + 12.2 * i), 1.45, t)
    a, b = p(890, 645)
    s.arc(a, b, 2.7, 40, 320, 1.0)
    s.text(a + 0.6, b + 1.0, 3.0, "SA", "Nimbus Sans:bold", anchor="ms")
    s.text(*p(937, 643), 1.55, "LR58447")
    s.text(*p(733, 738), 2.0, "ST", "Nimbus Roman:bold")
    a, b = p(855, 720)
    s.oval(a, b, 3.5, ink=(64, 64, 70))
    s.oval(a, b, 2.4, ink=(214, 213, 214))
    s.text(a, b + 0.8, 2.3, "TCO", "Nimbus Roman:bold", anchor="ms")
    a, b = p(968, 720)
    s.text(a - 2.6, b + 1.6, 4.6, "P", "Nimbus Sans", anchor="ms")
    s.arc(a + 0.3, b, 2.4, 40, 330, 0.55)
    s.text(a + 2.6, b + 1.0, 2.8, "T", anchor="ms")
    for y in (633, 707):
        a, b = p(1218, y - 27)
        s.rect(a, b, a + 13.8, b + 6.3, t=0.22, r=0.6)
        s.line([(a + 6.2, b), (a + 6.2, b + 6.3)], 0.22)
        s.line([(a + 3.2, b + 0.8), (a + 1.2, b + 4.0), (a + 5.2, b + 4.0), (a + 3.2, b + 0.8)], 0.32)
        s.text(a + 3.1, b + 5.5, 0.9, "TÜV Rheinland", anchor="ms")
        if y == 633:
            s.arc(a + 8.5, b + 3.7, 1.5, 60, 290, 1.0)
            s.line([(a + 8.6, b + 3.6), (a + 9.8, b + 3.6), (a + 9.8, b + 5.8)], 0.9)
            s.line(
                [
                    (a + 12.6, b + 1.0),
                    (a + 10.7, b + 1.2),
                    (a + 10.7, b + 2.6),
                    (a + 12.8, b + 2.9),
                    (a + 12.8, b + 4.2),
                    (a + 10.4, b + 4.4),
                ],
                1.0,
            )
        else:
            for i, t in enumerate(("ERGONOMIE", "GEPRÜFT", "ERGONOMICS", "APPROVED")):
                s.text(a + 10.0, b + 1.6 + 1.3 * i, 1.05, t, "Nimbus Sans:bold", anchor="ms")


def rating_plate():
    """Rear plate of the M770, 140 x 73 mm; the maker's identity plate without its serial label."""
    s = Sheet(140, 73, 12, (214, 213, 214))

    def p(x, y):  # places read off the straightened photo
        return x / 10, (y - 240) / 8.63

    r, b = "Nimbus Roman", "Nimbus Roman:bold"
    s.text(*p(22, 334), 3.5, "Dell", b)
    s.text(*p(76, 322), 1.9, "®", b)
    s.text(*p(100, 334), 3.5, "Computer Corporation", b)
    s.text(*p(22, 361), 3.5, "One Dell Way", b)
    s.text(*p(22, 390), 3.5, "Round Rock, Texas 78682", b)
    s.text(*p(603, 395), 3.45, "www.dell.com", b)
    s.text(*p(1357, 390), 3.3, "MODEL NO: M770", b, anchor="rs")
    a, q = p(993, 344)
    s.oval(a, q, 4.95, ink=(236, 235, 230))
    s.text(a + 0.2, q + 1.6, 4.6, "ES", ink=INK, anchor="ms", wide=1.1)
    s.line([p(14, 402), p(1372, 402)], 0.35)
    s.text(*p(24, 431), 2.2, "RATING: AC 100-240V", r)
    a, q = p(256, 426)
    s.line(
        [
            (a + 1.8 * math.sin(i / 8 * math.pi) * 0 + (i - 8) * 0.22, q - 0.45 * math.sin(i / 8 * math.pi))
            for i in range(17)
        ],
        0.2,
    )
    s.text(*p(281, 431), 2.2, "60-50 Hz 1.8-0.9A", r)
    for i, t in enumerate(["X-Ray emission: Monitor complies with DHHS rules 21 CFR subchapter", *RATING]):
        s.text(*p(24, 450.5 + 20.75 * i), 2.28, t, r, wide=0.94)
    s.line([p(695, 415), p(695, 760)], 0.3)
    s.text(*p(723, 437), 1.95, "FCC ID: A3KM076", b)
    a, q = p(725, 444)
    s.rect(a, q, a + 18, q + 2.9, t=0.18)
    s.text(a + 0.5, q + 2.35, 2.35, "[  ] [  ] 4872A216", "Nimbus Sans")
    marks_plate(s, p)
    s.line([p(20, 755), p(1372, 755)], 0.35)
    s.text(*p(26, 792), 3.15, "Chassis No.: CM2317", b)
    s.text(*p(348, 794), 3.15, "Manufactured:", b)
    s.text(*p(582, 800), 2.95, "June  1999", "Nimbus Sans:bold")
    s.text(*p(1363, 789), 3.4, "Made in Hungary HD1", b, anchor="rs")
    return s.done()


# --- see-through marks -----------------------------------------------------


def clear(w, h, k=24, ink=(255, 255, 255)):
    return Sheet(w, h, k, (*ink, 0))


def plain_logo(w, ink, k=24):
    s = clear(w, w / ASPECT, k, ink)
    s.logo(0, 0, w, (*ink, 255), (*ink, 0))
    return s.done()


def words(rows, w, h, k=24, ink=INK, **kw):
    s = clear(w, h, k, ink)
    for x, y, size, t in rows:
        s.text(x, y, size, t, ink=ink, **kw)
    return s.done()


def emboss(w, h, draw, k=24, d=0.12, deep=(112, 106, 94, 235), light=(250, 247, 238, 235), face=None):
    """A mark moulded in the plastic: lit from above, so its lower right edge is in shade."""
    s = clear(w, h, k, (150, 145, 132))
    draw(s, d, deep)
    draw(s, -d, light)
    if face:
        draw(s, 0, face)
    return s.done()


BODY = (208, 203, 190, 255)


def disc_mark(s, o, c):
    s.text(7.5 + o, 2.4 + o, 2.4, "COMPACT", "Nimbus Sans:bold", c, "ms", track=0.12)
    s.text(6.6 + o, 8.4 + o, 7.8, "disc", "Nimbus Sans:bold", c, "ms", wide=0.98)


def dvd_mark(s, o, c):
    s.text(9 + o, 5.6 + o, 6.6, "DVD", "Nimbus Sans:bold:oblique", c, "ms", wide=1.2)
    s.arc(9 + o, 7.6 + o, 8.4, 0, 360, 0.5, c, 1.1)
    s.text(9 + o, 11.4 + o, 2.4, "ROM", "Nimbus Sans:bold", c, "ms", track=0.9)


def phones(s, o, c):
    s.arc(2 + o, 2.2 + o, 1.4, 160, 380, 0.25, c)
    for q in (-1, 1):
        s.line([(2 + q * 1.35 + o, 2.3 + o), (2 + q * 1.2 + o, 3.6 + o)], 0.5, c)


def wedge(s, o, c):
    s.line([(0.5 + o, 2 + o), (4.5 + o, 2 + o), (4.5 + o, 0.5 + o), (0.5 + o, 2 + o)], 0.2, c)


def eject(s, o, c):
    s.line([(0.5 + o, 1.6 + o), (3.5 + o, 1.6 + o), (2 + o, 0.4 + o), (0.5 + o, 1.6 + o)], 0.2, c)
    s.line([(0.5 + o, 2.2 + o), (3.5 + o, 2.2 + o)], 0.2, c)


def disk_icon(s, o, c):
    s.rect(0.5 + o, 0.5 + o, 4.1 + o, 5.1 + o, t=0.24, line=c, r=1.0)
    s.line([(0.6 + o, 1.7 + o), (4.0 + o, 1.3 + o)], 0.24, c)
    s.line([(2.1 + o, 1.7 + o), (2.1 + o, 4.4 + o)], 0.24, c)


def power_arc(s, o, c):
    s.arc(8 + o, 8 + o, 4.2, -52, 232, 0.5, c)


def reset_icon(s, o, c):
    s.oval(4.5 + o, 4.5 + o, 2.5, t=0.26, line=c)
    s.line(
        [(2.1 + o, 4.1 + o), (3.6 + o, 4.5 + o), (4.5 + o, 5.7 + o), (5.4 + o, 4.5 + o), (6.9 + o, 4.1 + o)], 0.26, c
    )


def lock_icon(s, o, c):
    s.rect(0.6 + o, 0.8 + o, 4.6 + o, 5.2 + o, t=0.25, line=c, r=0.4)
    s.text(2.6 + o, 4.6 + o, 4.6, "K", ink=c, anchor="ms")
    s.arc(6 + o, 3 + o, 1.2, 180, 360, 0.3, c)
    s.rect(4.8 + o, 3 + o, 7.2 + o, 5.2 + o, t=0.25, line=c, r=0.3)


def osd(kind):
    """Moulded symbol on a display button."""

    def draw(s, o, c):
        q = {"menu": lambda: [s.line([(1.8 + o, y + o), (4.2 + o, y + o)], 0.3, c) for y in (2.2, 3.0, 3.8)],
             "ok": lambda: s.line([(1.9 + o, 3.1 + o), (2.8 + o, 4.0 + o), (4.3 + o, 2.0 + o)], 0.36, c),
             "minus": lambda: s.line([(1.8 + o, 3 + o), (4.2 + o, 3 + o)], 0.36, c),
             "plus": lambda: [s.line([(1.8 + o, 3 + o), (4.2 + o, 3 + o)], 0.36, c), s.line([(3 + o, 1.8 + o), (3 + o, 4.2 + o)], 0.36, c)],
             "enter": lambda: s.line([(4.2 + o, 2 + o), (4.2 + o, 3.4 + o), (1.9 + o, 3.4 + o), (2.6 + o, 2.8 + o)], 0.3, c)}  # fmt: skip
        q[kind]()

    return emboss(6, 6, draw, 24, 0.08)


def big_power(s, o, c):
    s.arc(4.5 + o, 4.7 + o, 2.7, -50, 230, 0.4, c)
    s.line([(4.5 + o, 1.2 + o), (4.5 + o, 4.4 + o)], 0.4, c)


def artwork(a):
    from machines.xpst import input_art as keys
    from machines.xpst import labels as lab

    out = {}
    at = art.Atlas(4096, 3072, bg=(60, 60, 62, 255), pad=6)
    dt = art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("rating", rating_plate())
    for n, f in (("windows", windows), ("intel", intel), ("europe", europe)):
        put(n, f())
    lab.add(put)
    put("badge", badge_plate())
    put("leds", keys.led_panel())
    put("kblabel", keys.type_label())
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/xpst_plates.png")
    for n, pic in (("dell", plain_logo(32, GREY)), ("dellk", plain_logo(26, (140, 142, 147), 30)),
                   ("quietkey", words([(0.5, 5.6, 6.0, "QuietKey")], 28, 8, 24, (150, 152, 156), spec="URW Gothic:light")),
                   ("microsoft", keys.microsoft()),
                   ("disc", emboss(15, 10, disc_mark, face=BODY)), ("dvd", emboss(18, 13, dvd_mark, face=BODY)),
                   ("phones", emboss(4, 4.4, phones)), ("wedge", emboss(5, 2.6, wedge)), ("eject", emboss(4, 2.8, eject)),
                   ("disk", emboss(4.6, 5.6, disk_icon)), ("parc", emboss(16, 16, power_arc)), ("reset", emboss(9, 9, reset_icon)),
                   ("bigpower", emboss(9, 9, big_power)), ("lock", emboss(7.6, 5.8, lock_icon, deep=(84, 84, 84, 230), light=(214, 214, 212, 220))),
                   *(("o" + n, osd(n)) for n in ("menu", "ok", "minus", "plus", "enter"))):  # fmt: skip
        put(n, pic, dt)
    lab.add_clear(lambda n, p: put(n, p, dt))
    dt.im.save(f"{a}/xpst_decals.png")
    out["keys"] = keys.legends(a)
    return out
