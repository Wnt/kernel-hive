"""Drawing board for the inside of the Nokia 9300: colours, scales and a page with its own units."""

import art
import bits
from machines.nokia9300_art import face

try:
    import numpy as np
    from PIL import ImageChops
except ImportError:  # inside Blender only the tables are read
    np = ImageChops = None

SS = 2
BK, PK = 0.8, 13.5  # atlas pixels to a photo pixel of the boards; to a millimetre of the plan sheets
PX0, PY1, PW, PH = -67.0, 1.0, 134.0, 53.0  # what a plan sheet shows
COLOURS = {
    **bits.PATCHES, "cap": (176, 150, 118), "resistor": (34, 33, 34), "whitecer": (214, 212, 204), "pcbedge": (150, 148, 92), "steel": (178, 180, 180), "canside": (176, 150, 98), "goldlid": (206, 180, 116), "magnesium": (140, 140, 136),
    "flex": (196, 112, 24), "flexdark": (110, 52, 26), "plastic": (40, 40, 43), "case": (150, 151, 147), "caseback": (120, 122, 121), "dome": (216, 218, 218), "rubber": (26, 26, 28), "clear": (198, 200, 202),
    "gasket": (150, 128, 78), "coax": (226, 226, 222), "tantal": (44, 44, 48), "chipside": (34, 34, 37), "grey": (92, 94, 98), "lcdback": (150, 153, 156), "battery": (47, 53, 58), "sim": (232, 232, 228), "mmc": (44, 60, 92),
    "blue": (40, 64, 150), "green": (26, 78, 48), "void": (8, 8, 9), "copper": (184, 118, 74), "lcdframe": (24, 24, 27), "ivory": (222, 218, 202), "pane": (120, 124, 128),
}  # fmt: skip
MASK, MASK2, TRACK, TRACK2 = (33, 74, 46), (28, 92, 54), (41, 86, 54), (36, 106, 63)
GOLD, GOLD_HI, TINNED = (196, 164, 88), (226, 192, 112), (204, 206, 204)
INK = {"chip": (118, 118, 122), "metal": (112, 112, 112), "tantal": (196, 196, 196)}


class Page:
    """A drawing in its own units, `k` pixels a unit."""

    def __init__(self, w, h, k, bg, to=lambda x, y: (x, y)):
        self.k, self.to = k * SS, to
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def q(self, pts):
        return [tuple(c * self.k for c in self.to(*p)) for p in pts]

    def poly(self, pts, c):
        self.d.polygon(self.q(pts), fill=c)

    def line(self, pts, c, w):
        self.d.line(self.q(pts), fill=c, width=max(1, round(w * self.k)), joint="curve")

    def box(self, x0, y0, x1, y1, c, r=0.0, edge=None, w=0.0):
        (a, b), (e, f) = self.q([(x0, y0), (x1, y1)])
        z = [min(a, e), min(b, f), max(a, e), max(b, f)]
        self.d.rounded_rectangle(z, r * self.k, fill=c, outline=edge, width=max(1, round(w * self.k)) if edge else 0)

    def dot(self, x, y, r, c, edge=None, w=0.0):
        ((a, b),) = self.q([(x, y)])
        r *= self.k
        self.d.ellipse(
            [a - r, b - r, a + r, b + r], fill=c, outline=edge, width=max(1, round(w * self.k)) if edge else 0
        )

    def word(self, x, y, s, h, c, turn=0, font="FiraSansCondensed-Regular", fit=None):
        """Text with its middle at x, y; h is the height of a capital; `turn` clockwise."""
        f = face(font, h * self.k / 0.689)
        a, b, e, g = f.getbbox(s)
        im = art.Image.new("L", (e - a + 8, g - b + 8), 0)
        art.ImageDraw.Draw(im).text((4 - a, 4 - b), s, font=f, fill=255)
        if fit and im.width > fit * self.k:
            im = im.resize((max(1, round(fit * self.k)), im.height), art.Image.LANCZOS)
        self.stamp(im.rotate(-turn, expand=True, resample=art.Image.BICUBIC), x, y, c)

    def stamp(self, mask, x, y, c):
        ((a, b),) = self.q([(x, y)])
        self.im.paste(c, (round(a - mask.width / 2), round(b - mask.height / 2)), mask)

    def done(self):
        return self.im.resize((self.im.width // SS, self.im.height // SS), art.Image.LANCZOS)


def shade(c, d):
    return tuple(max(0, min(255, q + d)) for q in c)


def grain(im, amount, seed):
    """Fine unevenness of cast and etched metal."""
    a = np.asarray(im).astype("f4")
    n = np.random.default_rng(seed).standard_normal(a.shape[:2])
    n = n + np.roll(n, 1, 0) + np.roll(n, 1, 1)
    return art.Image.fromarray(np.clip(a + (n * amount)[..., None], 0, 255).astype("uint8"))
