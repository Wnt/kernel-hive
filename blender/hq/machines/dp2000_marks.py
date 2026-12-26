"""Printed matter of the Compaq Deskpro 2000 desk set, drawn with Pillow: badges, labels, marks, connector faces.

The two COMPAQ word marks are traced corner by corner from straight photos (LOGO: the badge, the display and the
keyboard; LOGO_OLD: the display's rear label). Small label text is set in Nimbus Sans and Helvetica Neue, stand-ins
for the printed faces; wording and line breaks are the real ones. No serial numbers: their places stay blank.
"""

import math

import art

try:
    from PIL import ImageChops
except ImportError:  # Blender imports this module only for its tables
    ImageChops = None

INK, RED = (28, 28, 30), (158, 20, 32)
HN = "Helvetica Neue"
NARROW, NARROWB = "Arial Narrow", "Arial Narrow:bold"
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#17181a", "void": "#050506", "black": "#1d1d1f", "socket": "#232427", "rubber": "#26262a", "red": "#8e2320",
          "offgreen": "#253a1a", "off": "#2b2e2c", "klens": "#363a38", "well": "#121214", "wheel": "#5a5a58", "button": "#69635b", "groove": "#5e564b", "mbtn": "#8f8f89", "seam": "#5d5a52", "flap": "#aca591", "lens": "#9a9a94", "green": "#2f8a55",
          "orange": "#c9803a", "cord": "#c9c5b6", "vcord": "#2a2a2b", "gold": "#b39a5a", "steel2": "#a9aaa8", "blue": "#2c5fc4",
          "pad": "#dacfae", "ball": "#26272a"}  # fmt: skip

# (x, y, corner radius), hundredths of the word's width, y up from the base line; holes follow the outlines
LOGO = [
    ([(17.7, 17.5, 0.3), (4.4, 17.5, 4.5), (-1.3, 0, 3.5), (12, 0, 0.5), (13.3, 4.9, 0.4), (5.5, 4.8, 0.5), (8.2, 12.5, 1), (16.1, 12.2, 0.3)], []),
    ([(18.2, 17.4, 4.5), (33.3, 17.4, 4), (28.6, 0, 4.5), (13.3, 0, 3.5)], [(22.4, 13.3, 1), (27, 13.3, 1.2), (24.6, 3.8, 1.3), (19.3, 3.8, 0.6)]),
    ([(35.3, 17.2, 1), (42.2, 17.2, 1.2), (43.3, 12, 0.3), (48.3, 17.2, 1), (54.2, 17.2, 0.3), (48.2, 0.2, 0.4), (43.3, 0.2, 0.4),
      (46.4, 9.6, 0.2), (40.2, 3.2, 0.4), (39.5, 3.2, 0.4), (38.5, 10.8, 0.2), (34.3, 0.3, 0.4), (29.5, 0.3, 0.3)], []),
    ([(56, 17.2, 0.6), (69.2, 17.2, 3.5), (66.5, 4.7, 3.5), (56.8, 4.7, 0.8), (55, 0, 0.4), (50.2, 0, 0.3)],
     [(60, 13.3, 0.6), (64.2, 13.3, 1.3), (62.6, 8.6, 1.5), (58.3, 8.4, 0.2)]),
    ([(74.5, 17.2, 1.5), (80.7, 17.2, 0.3), (79.6, 0.2, 0.4), (75.1, 0.2, 0.4), (75, 3.5, 0.3), (70.2, 3.5, 0.4), (67.7, 0, 0.4), (62.6, 0, 0.3)],
     [(75.5, 12, 0.1), (75.3, 7.2, 0.1), (72.1, 7.2, 0.1)]),
    ([(86, 17.4, 3.5), (100, 17.4, 3.5), (95.8, 3.8, 0.2), (99.8, 3.8, 0.2), (98.7, 0, 0.5), (92, -0.2, 0.3), (86.8, -2.2, 0.1),
      (87.9, 1, 0.1), (86.3, 0.1, 1), (79.8, 0, 3.5)], [(89, 13.3, 1), (93.6, 13.3, 1), (90.4, 4.2, 1.2), (85.5, 4, 0.5)]),
]  # fmt: skip
LOGO_OLD = [
    ([(16.3, 17.7, 0.4), (7, 17.7, 4.5), (-0.8, 0, 3), (9.5, 0.2, 0.6), (11, 5, 0.3), (5.3, 5.5, 0.3), (8.6, 13, 0.6), (14.8, 13, 0.3)], []),
    ([(20, 17.7, 4.5), (32, 17.7, 3.5), (27, 0, 4.5), (12, 0, 3)], [(21.5, 13, 0.8), (25.7, 13, 0.3), (23, 5.2, 0.6), (18.6, 5.4, 0.3)]),
    ([(37, 17.6, 4.5), (54.5, 17.6, 3.5), (48.6, 0, 0.3), (43.7, 0, 0.3), (48.3, 12.5, 0.3), (45, 12.5, 0.3), (40.6, 0.1, 0.3), (36.3, 0.1, 0.3),
      (40.8, 12.5, 0.3), (37.7, 12.4, 0.6), (33.2, 0, 0.4), (28.6, 0, 0.4)], []),
    ([(60, 17.6, 4.5), (71, 17.5, 3), (66.5, 5.4, 4.5), (59.7, 5.6, 0.2), (60.5, 8.9, 0.3), (62.6, 9, 0.4), (64.3, 12.5, 0.3), (60, 12.4, 0.6),
      (55.5, 0, 0.4), (51, 0, 0.4)], []),
    ([(75, 17.5, 0.5), (81.5, 17.5, 0.6), (80.9, 0.2, 0.4), (76.8, 0.2, 0.4), (76.8, 2.8, 0.2), (73.3, 2.9, 0.3), (75.2, 7.3, 0.3), (76.8, 7.2, 0.2),
      (76.6, 11, 0.1), (70, 0, 0.5), (65, 0, 0.5)], []),
    ([(87.5, 17.4, 4), (101.5, 17.4, 3.5), (97.3, 5, 0.2), (100.5, 5, 0.2), (98.8, 0, 0.5), (81.5, 0, 3)],
     [(91, 12.6, 0.5), (95, 12.4, 0.3), (92.5, 5, 0.4), (88, 5, 0.3)]),
]  # fmt: skip


def rounded(poly, seg=6):
    """Corners (x, y, r) to points: a quadratic arc through the tangent points."""
    out, n = [], len(poly)
    for i, (px, py, r) in enumerate(poly):
        a, b = poly[i - 1], poly[(i + 1) % n]
        va, vb = (a[0] - px, a[1] - py), (b[0] - px, b[1] - py)
        la, lb = math.hypot(*va), math.hypot(*vb)
        ta, tb = min(r, la * 0.48) / la, min(r, lb * 0.48) / lb
        s, e = (px + va[0] * ta, py + va[1] * ta), (px + vb[0] * tb, py + vb[1] * tb)
        for k in range(seg + 1):
            q = k / seg
            out.append(tuple((1 - q) ** 2 * s[j] + 2 * q * (1 - q) * (px, py)[j] + q * q * e[j] for j in (0, 1)))
    return out


def word_mask(w, letters=LOGO):
    """The word mark as a mask `w` pixels wide, 0.21 w high, base line at 0.185 w."""
    s = 4
    im = art.Image.new("L", (round(w * s), round(w * 0.21 * s)), 0)
    d = art.ImageDraw.Draw(im)
    for outline, hole in letters:
        for poly, c in ((outline, 255), (hole, 0)):
            if poly:
                d.polygon([(x * w * s / 100.6, (18.3 - y) * w * s / 100.6) for x, y in rounded(poly)], fill=c)
    return im.resize((round(w), round(w * 0.21)), art.Image.LANCZOS)


class Sheet:
    """A label blank; all measures in millimetres from its upper left corner, drawn at twice the size."""

    def __init__(self, w, h, bg, k):
        self.k = k * 2
        self.im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, x, y, size, s, spec="Nimbus Sans", ink=INK, anchor="ls", fit=None):
        """`size` is the cap height; `fit` squeezes the line to that width."""
        k = self.k
        f = art.font(spec, size * k / 0.72)
        if fit is None:
            self.d.text((x * k, y * k), s, font=f, fill=ink, anchor=anchor)
            return
        w = max(1, round(self.d.textlength(s, font=f)), f.getbbox(s, anchor="ls")[2])  # an italic leans past its advance
        m = art.Image.new("L", (w, round(size * k * 2.2)), 0)
        art.ImageDraw.Draw(m).text((0, round(size * k * 1.5)), s, font=f, fill=255, anchor="ls")
        m = m.resize((round(fit * k), m.height), art.Image.LANCZOS)
        self.im.paste(ink, (round(x * k), round(y * k - size * k * 1.5)), m)

    def line(self, *p, w=0.25, ink=INK):
        self.d.line([v * self.k for v in p], fill=ink, width=max(1, round(w * self.k)))

    def rect(self, x0, y0, x1, y1, fill=None, w=0.0, r=0.0, ink=INK):
        self.d.rounded_rectangle([v * self.k for v in (x0, y0, x1, y1)], r * self.k, fill=fill, outline=ink if w else None, width=max(1, round(w * self.k)))

    def ring(self, x, y, r, w=0.25, fill=None, ink=INK):
        self.d.ellipse([v * self.k for v in (x - r, y - r, x + r, y + r)], fill=fill, outline=ink if w else None, width=max(1, round(w * self.k)))

    def poly(self, pts, ink=INK):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=ink)

    def arc(self, x, y, r, a, b, w=0.3, ink=INK):
        self.d.arc([v * self.k for v in (x - r, y - r, x + r, y + r)], a, b, fill=ink, width=max(1, round(w * self.k)))

    def logo(self, x, y, w, ink, letters=LOGO):
        """COMPAQ `w` wide, its base line at y."""
        m = word_mask(w * self.k, letters)
        self.im.paste(ink, (round(x * self.k), round((y - w * 0.182) * self.k)), m)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS).convert("RGBA")


# --- approval marks, each at x, y (centre) with radius r ----------------------------------------


def ul(s, x, y, r):
    s.ring(x, y, r, r * 0.12)
    s.text(x - r * 0.58, y + r * 0.2, r * 0.8, "U", "Nimbus Sans:bold")
    s.text(x + r * 0.02, y + r * 0.58, r * 0.8, "L", "Nimbus Sans:bold")


def csa(s, x, y, r):
    s.arc(x, y, r, 40, 320, r * 0.3)
    s.text(x - r * 0.6, y + r * 0.36, r * 0.74, "S", "Nimbus Sans:bold")
    s.text(x - r * 0.02, y + r * 0.36, r * 0.74, "A", "Nimbus Sans:bold")


def ce(s, x, y, r):
    for dx in (0, r * 1.75):
        s.arc(x + dx, y, r, 90 + 25, 270 - 25 + 0, r * 0.26)
        s.arc(x + dx, y, r, 80, 280, r * 0.26)
    s.line(x + r * 0.85, y, x + r * 1.55, y, w=r * 0.24)


def gs(s, x, y, w):
    h = w * 0.76
    s.rect(x, y, x + w, y + h, fill=INK, r=w * 0.2)
    bg = s.im.getpixel((2, 2))
    s.arc(x + w * 0.32, y + h * 0.58, w * 0.2, 0, 300, w * 0.1, bg)
    s.text(x + w * 0.52, y + h * 0.56, h * 0.42, "S", "Nimbus Sans:bold", bg)
    s.rect(x + w * 0.5, y + h * 0.68, x + w * 0.92, y + h * 0.92, fill=bg)


def ru(s, x, y, h):
    """Recognized component: a mirrored R leaning into a U, `h` high, its lower left corner at x, y."""
    k = s.k
    w, t = round(h * 0.78 * k), round(h * k)
    r = art.Image.new("L", (w, t * 2), 0)
    art.ImageDraw.Draw(r).text((w / 2, t * 1.5), "R", font=art.font("Nimbus Sans:bold", h * k / 0.72), fill=255, anchor="ms")
    r = r.transpose(art.Image.FLIP_LEFT_RIGHT)
    u = art.Image.new("L", (w, t * 2), 0)
    art.ImageDraw.Draw(u).text((w / 2, t * 1.5), "U", font=art.font("Nimbus Sans:bold", h * k / 0.72), fill=255, anchor="ms")
    for im, dx in ((r, 0), (u, h * 0.7)):
        im = im.transform(im.size, art.Image.AFFINE, (1, 0.22, -0.22 * t * 1.1, 0, 1, 0), art.Image.BICUBIC)
        s.im.paste(INK, (round((x + dx) * k), round(y * k - t * 1.5)), im)


def tuv(s, x, y, w):
    h = w * 0.78
    s.rect(x, y, x + w, y + h, w=w * 0.03)
    s.text(x + w * 0.08, y + h * 0.5, h * 0.36, "TÜV", "Nimbus Sans:bold", fit=w * 0.84)
    s.line(x, y + h * 0.58, x + w, y + h * 0.58, w=w * 0.02)
    s.text(x + w * 0.08, y + h * 0.82, h * 0.15, "PRODUCT SERVICE", NARROW, fit=w * 0.84)


def vcci(s, x, y, w):
    s.rect(x, y, x + w, y + w * 0.66, w=w * 0.035, r=w * 0.08)
    s.rect(x + w * 0.1, y + w * 0.1, x + w * 0.9, y + w * 0.56, w=w * 0.03, r=w * 0.05)
    s.text(x + w * 0.2, y + w * 0.44, w * 0.2, "VCI", NARROW, fit=w * 0.6)
    s.arc(x + w * 0.52, y + w * 0.34, w * 0.055, 60, 300, w * 0.025)


def nordic(s, x, y, r, step, order):
    for i, c in enumerate(order):
        s.ring(x + i * step, y, r, r * 0.12)
        s.text(x + i * step, y + r * 0.42, r * (0.86 if len(c) == 1 else 0.66), c, "Nimbus Sans", anchor="ms")


# --- system unit ----------------------------------------------------------------------------
