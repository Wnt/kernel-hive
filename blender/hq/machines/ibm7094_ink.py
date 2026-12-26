"""Drawing of the printed sheets of the IBM 7094 set (console, frames, tape units). Everything is drawn here with free fonts."""

import os

import art
from art import Image

FONTS = os.environ.get("HQ_FONTS", "")
SANS = "Barlow-Medium.ttf"
WHITE = (226, 227, 222)


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def font(name, px):
    return art.ImageFont.truetype(f"{FONTS}/{name}", max(4, round(px)))


class Pic:
    """A picture in millimetres, y down from its upper left corner, drawn at twice the size."""

    def __init__(self, w, h, ppm, bg):
        self.w, self.h, self.k = w, h, ppm * 2
        self.im = Image.new("RGB", (round(w * self.k), round(h * self.k)), rgb(bg) if isinstance(bg, str) else bg)
        self.d = art.ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, ink):
        k = self.k
        self.d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=rgb(ink) if isinstance(ink, str) else ink)

    def text(self, x, y, s, cap, ink=WHITE, width=None, anchor="m", face=SANS):
        """Capitals `cap` mm high, tracked out to `width` mm; (x, y) is the middle (or the left end) of the line's middle."""
        k = self.k
        s, f = str(s), font(face, cap * k / 0.7)
        ink = rgb(ink) if isinstance(ink, str) else ink
        if width is None:
            self.d.text((x * k, y * k), s, font=f, fill=ink, anchor=f"{anchor}m")
            return
        w = [f.getlength(c) for c in s]
        gap = (width * k - sum(w)) / max(1, len(s) - 1)
        px = x * k - (width * k / 2 if anchor == "m" else 0)
        for c, a in zip(s, w, strict=True):
            self.d.text((px, y * k), c, font=f, fill=ink, anchor="lm")
            px += a + gap

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), Image.LANCZOS)


class Sheet:
    """One sheet of prints and one of their shine (green roughness, blue metalness), with a patch for every plain colour."""

    def __init__(self, name, w, h, flat):
        self.name, self.W, self.H = name, w, h
        self.sheet = Image.new("RGB", (w, h), (90, 90, 90))
        self.shine = Image.new("RGB", (w, h), (255, 140, 0))
        self.rects, self.flat = {}, {}
        self.x = self.y = 4
        self.shelf = 0
        for n, (c, rough, metal) in flat.items():
            u0, v0, u1, v1 = self.add(n, Image.new("RGB", (24, 24), rgb(c)), rough, metal)
            self.rects.pop(n)
            self.flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)

    def add(self, name, im, rough=0.5, metal=0.0):
        if self.x + im.width + 4 > self.W:
            self.x, self.y, self.shelf = 4, self.y + self.shelf + 4, 0
        x, y = self.x, self.y
        if y + im.height + 4 > self.H or im.width + 8 > self.W:
            raise ValueError(f"no room for {name}, {im.size}, at {x}, {y}")
        self.sheet.paste(im, (x, y))
        self.shine.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + im.width, y + im.height))
        self.x, self.shelf = x + im.width + 4, max(self.shelf, im.height)
        e = 0.8  # a hair inside the picture, so that no neighbour shines in
        r = ((x + e) / self.W, 1 - (y + im.height - e) / self.H, (x + im.width - e) / self.W, 1 - (y + e) / self.H)
        self.rects[name] = [r, list(im.size)]
        return r

    def feed(self):
        """Start a new shelf."""
        self.x, self.y, self.shelf = 4, self.y + self.shelf + 4, 0

    def save(self, a):
        self.sheet.save(f"{a}/{self.name}_print.png")
        self.shine.save(f"{a}/{self.name}_shine.png")
        return {"flat": self.flat, "rects": self.rects}


def ibm_block(p, x, y, h, ink, stripe=None):
    """The IBM letters of 1956 with slab serifs, `h` mm high, from x to the right; returns their width."""
    f = font("Besley.ttf", h * p.k / 0.7)
    w = f.getlength("IBM") / p.k
    p.d.text(
        (x * p.k, y * p.k),
        "IBM",
        font=f,
        fill=rgb(ink),
        anchor="lm",
        stroke_width=round(h * p.k * 0.035),
        stroke_fill=rgb(ink),
    )
    return w


def outline(p, x, y, s, cap, ink, ground, face="Barlow-Medium.ttf", width=None):
    """Figures in open outline, as on IBM's type plates; (x, y) is the left end of the line's middle."""
    f = font(face, cap * p.k / 0.7)
    t = max(1, round(cap * p.k * 0.07))
    gap = 0 if width is None else (width * p.k - f.getlength(s)) / max(1, len(s) - 1)
    px = x * p.k
    for c in s:
        p.d.text((px, y * p.k), c, font=f, fill=rgb(ground), anchor="lm", stroke_width=t, stroke_fill=rgb(ink))
        px += f.getlength(c) + gap


def badge(number, name, w=78, h=21, ppm=5):
    """Type plate of a frame: IBM on a light field, the number in outline on black, the unit's name below on light."""
    p = Pic(w, h, ppm, "#c9cbc8")
    p.rect(w * 0.40, 0, w, h * 0.66, "#17181a")
    ibm_block(p, 3, h * 0.35, 8.2, "#5a6268")
    outline(p, w * 0.46, h * 0.34, number, 7.6, "#c9cbc8", "#17181a", width=w * 0.44)
    p.text(w * 0.70, h * 0.84, name, 2.5, "#33383c")
    return p.done()
