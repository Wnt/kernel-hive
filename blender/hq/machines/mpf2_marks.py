"""Drawing board and the marks of Multitech for mpf2_art.py: the hexagon with the scholar's head, the MULTITECH letters and
the wide MPF-II, as outlines traced by eye from straight photos (mpf2.sources.md). Pillow only.
"""

import math
import os

import art

K = 15.0  # pixels a millimetre


# --- drawing board ---------------------------------------------------------------------


def font(name, px):
    if name == "slab":  # Besley (SIL OFL): the nearest open Clarendon
        p = os.path.join(os.environ.get("HQ_FONTS", ""), "Besley.ttf")
        if os.path.exists(p):
            f = art.ImageFont.truetype(p, max(4, round(px)))
            f.set_variation_by_axes([900])
            return f
        return art.font("P052:bold", px)
    return art.font({"reg": "Nimbus Sans", "bold": "Nimbus Sans:bold", "cond": "Nimbus Sans Narrow", "serif": "P052", "serifb": "P052:bold", "ital": "P052:italic", "slant": "Nimbus Sans:bold:italic"}[name], px)


class Board:
    """A picture of w x h mm at K pixels a mm, drawn four times as large; y runs up."""

    S = 4

    def __init__(self, w, h, ground=None, k=K):
        self.w, self.h, self.k = w, h, k * self.S
        self.im = art.Image.new("RGBA", (round(w * self.k), round(h * self.k)), (*ground, 255) if ground else (128, 128, 128, 0))
        self.mask_only, self.void = ground is None, ground  # void: what a hole in a letter shows
        self.d = art.ImageDraw.Draw(self.im)

    def pt(self, x, y):
        return x * self.k, (self.h - y) * self.k

    def poly(self, pts, c):
        self.d.polygon([self.pt(*p) for p in pts], fill=(*c, 255) if c else (0, 0, 0, 0))

    def rect(self, x0, y0, x1, y1, c=None, line=None, r=0.0):
        a, b = self.pt(x0, y1), self.pt(x1, y0)
        kw = {"fill": (*c, 255)} if line is None and c else {"outline": (*c, 255), "width": max(1, round((line or 0) * self.k))}
        self.d.rounded_rectangle((*a, *b), radius=r * self.k, **kw)

    def line(self, pts, w, c):
        self.d.line([self.pt(*p) for p in pts], fill=(*c, 255), width=max(1, round(w * self.k)), joint="curve")

    def disc(self, x, y, rx, ry, c, line=None, arc=None):
        a, b = self.pt(x - rx, y + ry), self.pt(x + rx, y - ry)
        if arc:
            self.d.arc((*a, *b), *arc, fill=(*c, 255), width=round(line * self.k))
        elif line:
            self.d.ellipse((*a, *b), outline=(*c, 255), width=round(line * self.k))
        else:
            self.d.ellipse((*a, *b), fill=(*c, 255))

    def text(self, s, x, base, cap, c, f="reg", width=None, gap=0.0, at="m", ref="H"):
        """`cap` mm high capitals; `width` squeezes the ink to that; at l, m, r = which end x is."""
        ft = font(f, 300)
        b = ft.getbbox(ref, anchor="ls")
        ft = font(f, 300 * cap * self.k / (b[3] - b[1]))
        g = gap * cap * self.k
        n = round(sum(ft.getlength(q) + g for q in s) + 4 * cap * self.k)
        m = art.Image.new("L", (n, round(4 * cap * self.k)), 0)
        d, o, px, by = art.ImageDraw.Draw(m), 0, 2 * cap * self.k, 2.6 * cap * self.k
        if g:
            for q in s:
                d.text((px + o, by), q, font=ft, fill=255, anchor="ls")
                o += ft.getlength(q) + g
        else:
            d.text((px, by), s, font=ft, fill=255, anchor="ls")
        x0, y0, x1, y1 = m.getbbox()
        m = m.crop((x0, y0, x1, y1))
        if width:
            m = m.resize((max(1, round(width * self.k)), m.height), art.Image.LANCZOS)
        px, py = self.pt(x, base)
        px -= {"l": 0, "m": m.width / 2, "r": m.width}[at]
        self.im.paste((*c, 255), (round(px), round(py + y0 - by)), m)

    def out(self):
        size = (max(1, round(self.im.width / self.S)), max(1, round(self.im.height / self.S)))
        if not self.mask_only:
            return self.im.resize(size, art.Image.LANCZOS)
        import numpy as np  # colours bleed outward so that edges keep their own ink

        q = np.asarray(self.im, dtype=np.float32)
        al = q[..., 3:] / 255
        box = lambda v: v.reshape(size[1], self.S, size[0], self.S, -1).mean((1, 3))  # noqa: E731
        q, al = q[: size[1] * self.S, : size[0] * self.S], al[: size[1] * self.S, : size[0] * self.S]
        col, cov = box(q[..., :3] * al), box(al)
        mean = (q[..., :3] * al).sum((0, 1)) / max(al.sum(), 1e-6)
        col = np.where(cov > 0.004, col / np.maximum(cov, 0.004), mean)
        return art.Image.fromarray(np.dstack([col, cov * 255]).clip(0, 255).round().astype("uint8"), "RGBA")


def board(w, h, ground=None, k=K):
    """Sizes rounded up to whole pixels."""
    return Board(math.ceil(w * k) / k, math.ceil(h * k) / k, ground, k)


# --- the Multitech marks -------------------------------------------------------------------


def hexagon(b, x, y, h, ink, void=None):
    """The uP mark, `h` mm high, middle at x, y: hexagon with the scholar's head left out and the letters in it."""
    s = h / 700
    at = lambda u, v: (x + u * s, y + v * s)  # noqa: E731
    b.poly([at(0, 350), at(300, 172), at(300, -172), at(0, -350), at(-300, -172), at(-300, 172)], ink)
    head = [(-170, -178), (-170, -33), (-220, -33)]
    head += [(-218 * math.cos(math.pi * i / 24), 50 + 212 * math.sin(math.pi * i / 24)) for i in range(25)]
    b.poly([at(*p) for p in [*head, (214, -178)]], void)
    b.text("P", *at(74, -123), 245 * s, ink, "serif", width=172 * s)
    b.text("µ", *at(-86, -84), 172 * s, ink, "ital", width=160 * s)


HALF = 117.5


def _stem(b, at, x0, x1, c, top=0.0, foot=235.0):
    r = min((x1 - x0) / 2, 24)
    p = [(x0 + r - r * math.cos(math.pi * i / 10), top + r - r * math.sin(math.pi * i / 10)) for i in range(11)]
    p[5:6] = [(x0 + r, top), (x1 - r, top)]
    p = [(x0, top + r), *[(x0 + r - r * math.cos(math.pi / 2 * i / 5), top + r - r * math.sin(math.pi / 2 * i / 5)) for i in range(6)],
         *[(x1 - r + r * math.sin(math.pi / 2 * i / 5), top + r - r * math.cos(math.pi / 2 * i / 5)) for i in range(6)]]  # fmt: skip
    b.poly([at(*q) for q in [*p, *[(x, foot - (y - top)) for x, y in reversed(p)]]], c)


def _letter(b, at, c, q):
    """One letter of the wordmark in a cell from x = 0; height 235 units, y down."""
    p = lambda *v: b.poly([at(*z) for z in v], c)  # noqa: E731
    st = lambda *v: _stem(b, at, *v[:2], c, *v[2:])  # noqa: E731

    def ring(w, holes=()):
        for t in range(2):
            pts = []
            i0 = (0, 0, w, 0, 235, 52) if not t else (22, 0, 0, 0, 0, 0)
            x0, x1, y0, y1, r = (0, w, 0, 235, 58) if not t else (i0[0], w - 50, 18, 217, 34)
            for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                pts += [(cx + r * math.cos(math.radians(a + 15 * i)), cy + r * math.sin(math.radians(a + 15 * i))) for i in range(7)]
            b.poly([at(*z) for z in pts], c if not t else b.void)
        return w

    if q == "M":
        p((0, 235), (0, 60), (14, 10), (34, 0), (56, 8), (98, 120), (134, 14), (150, 0), (170, 0), (182, 14), (182, 150), (130, 150), (130, 100), (92, 222), (82, 222), (20, 70), (16, 235))
        st(130, 184)
        return 184
    if q == "U":
        st(0, 54)
        p((0, 150), (54, 150), (56, 200), (70, 218), (92, 218), (108, 204), (112, 180), (112, 4), (122, 0), (134, 4), (134, 185), (124, 220), (100, 235), (46, 235), (14, 222), (0, 196))
        return 134
    if q == "L":
        st(0, 54)
        p((8, 235), (8, 180), (54, 180), (58, 206), (84, 214), (120, 218), (118, 235))
        return 116
    if q == "T":
        p((0, 0), (150, 0), (148, 14), (118, 18), (108, 34), (108, 90), (50, 90), (50, 34), (36, 18), (2, 14))
        _stem(b, at, 50, 108, c, 10, 235)
        return 142
    if q == "I":
        st(0, 56)
        return 56
    if q == "E":
        st(0, 58)
        p((14, 0), (108, 0), (108, 15), (74, 18), (58, 34), (58, 98), (72, 104), (110, 106), (110, 122), (70, 124), (58, 132), (58, 190), (74, 212), (136, 218), (136, 235), (24, 235), (4, 210), (4, 24))
        return 132
    if q in "COD":
        w = ring(134)
        if q == "C":
            b.poly([at(*z) for z in ((78, 104), (140, 104), (140, 138), (78, 138))], b.void)
            for cy in (92, 150):
                b.disc(*at(109, cy), 25 * abs(at(1, 0)[0] - at(0, 0)[0]), 24 * abs(at(1, 0)[0] - at(0, 0)[0]), c)
        return w
    if q == "H":
        st(0, 56)
        p((112, 0), (130, 0), (130, 235), (112, 235), (112, 122), (50, 122), (50, 104), (112, 104))
        return 130
    if q == "N":
        p((0, 235), (0, 10), (20, 0), (44, 6), (112, 150), (112, 0), (130, 0), (130, 224), (116, 235), (96, 226), (18, 70), (18, 235))
        return 130
    if q == "S":
        p((130, 60), (112, 60), (106, 24), (84, 16), (50, 18), (46, 60), (120, 126), (134, 160), (130, 210), (104, 235), (30, 235), (4, 214), (0, 170), (20, 170), (26, 208), (48, 218), (78, 216), (84, 180), (14, 112), (0, 76), (4, 26), (30, 0), (100, 0), (126, 20))
        return 134
    if q == "R":
        p((0, 235), (0, 50), (12, 12), (44, 0), (92, 0), (122, 12), (132, 46), (130, 90), (112, 110), (130, 126), (134, 235), (116, 235), (112, 136), (96, 120), (54, 120), (54, 104), (80, 102), (82, 24), (58, 18), (54, 235))
        return 134
    if q == "P":
        st(0, 54)
        p((10, 0), (92, 0), (122, 12), (132, 46), (130, 104), (112, 130), (50, 132), (50, 116), (78, 112), (82, 28), (58, 18), (20, 20))
        return 132
    if q == "A":
        p((0, 235), (52, 16), (74, 0), (96, 10), (140, 215), (130, 235), (100, 235), (88, 180), (38, 180), (40, 164), (84, 164), (62, 56), (18, 235))
        return 140
    return 60


GAPS = {"M": 27, "U": 25, "L": -7, "T": 29, "I": 18, "E": 25, "C": 32, "H": 20}


def wordmark(b, s, x, base, h, ink, width=None):
    """MULTITECH and its kin; left end x, base line; `width` mm fits the whole word."""
    k = h / 235

    def run(k_x, dry):
        u = 0.0
        for q in s:
            if dry:
                w = {"M": 184, "U": 134, "L": 116, "T": 142, "I": 56, "E": 132, "H": 130, "N": 130, "S": 134, "R": 134, "P": 132, "A": 140, " ": 60}.get(q, 134)
            else:
                w = _letter(b, lambda a, v, u=u: (x + (u + a) * k_x, base + (235 - v) * k), ink, q)
            u += w + GAPS.get(q, 26)
        return u - GAPS.get(s[-1], 26)

    total = run(k, True)
    run(width / total if width else k, False)
    return width or total * k


def mpf_ii(b, x, base, w, h, ink):
    """The wide square MPF-II of the case; drawn from the enlarged one on the carton."""
    s, u = 0.27 * h, w / 6.35
    y = lambda v: base + v * h  # noqa: E731
    t = 0.30
    # M
    b.poly([(x, y(0)), (x, y(1)), (x + 0.42 * u, y(1)), (x + 0.72 * u, y(0.52)), (x + 1.02 * u, y(1)), (x + 1.44 * u, y(1)), (x + 1.44 * u, y(0)), (x + 1.08 * u, y(0)),
            (x + 1.08 * u, y(0.55)), (x + 0.82 * u, y(0.12)), (x + 0.62 * u, y(0.12)), (x + 0.36 * u, y(0.55)), (x + 0.36 * u, y(0))], ink)  # fmt: skip
    # P
    a = x + 1.56 * u
    b.poly([(a, y(0)), (a, y(1)), (a + 1.15 * u, y(1)), (a + 1.35 * u, y(0.86)), (a + 1.35 * u, y(0.38)), (a + 1.15 * u, y(0.24)), (a + 0.36 * u, y(0.24)), (a + 0.36 * u, y(0))], ink)
    b.poly([(a + 0.36 * u, y(0.5)), (a + 0.36 * u, y(1 - t)), (a + 0.96 * u, y(1 - t)), (a + 0.96 * u, y(0.5))], None)
    # F
    a = x + 3.03 * u
    b.poly([(a, y(0)), (a, y(1)), (a + 1.2 * u, y(1)), (a + 1.2 * u, y(1 - t)), (a + 0.36 * u, y(1 - t)), (a + 0.36 * u, y(0.62)), (a + 1.1 * u, y(0.62)), (a + 1.1 * u, y(0.34)), (a + 0.36 * u, y(0.34)),
            (a + 0.36 * u, y(0))], ink)  # fmt: skip
    b.rect(x + 4.5 * u, y(0.36), x + 4.95 * u, y(0.62), ink)
    a = x + 5.2 * u
    for v in (0, 1 - 0.27):
        b.rect(a, y(v), a + 1.15 * u, y(v) + s, ink)
    for q in (0.16, 0.68):
        b.rect(a + q * u, y(0), a + (q + 0.31) * u, y(1), ink)
