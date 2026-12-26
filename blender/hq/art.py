"""2D artwork for the HQ machines: grain tile, decal atlases, keycap legends.
Pure Pillow, so it runs outside Blender: python3 blender/hq/art.py <outdir>.
"""

import subprocess
from functools import lru_cache

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # inside a Blender without Pillow only the geometry stage runs
    Image = ImageDraw = ImageFont = None


@lru_cache(None)
def font_file(spec):
    """(file, face): macOS keeps the italic and the bold as later faces of one .ttc file."""
    found = subprocess.run(["fc-match", "-f", "%{file}\t%{index}", spec], capture_output=True, text=True, check=True)
    path, face = found.stdout.split("\t")
    return path, int(face) & 0xFFFF


def font(spec, px):
    path, face = font_file(spec)
    return ImageFont.truetype(path, round(px), index=face)


class Atlas:
    """Shelf-packed RGBA atlas; `add` returns the (u0,v0,u1,v1) of the picture."""

    def __init__(self, w, h, bg=(0, 0, 0, 0), pad=4):
        self.im = Image.new("RGBA", (w, h), bg)
        self.x = self.y = pad
        self.shelf = 0
        self.pad = pad

    def add(self, pic):
        w, h = pic.size
        if w + 2 * self.pad > self.im.width:
            raise ValueError(f"picture of {w} px is wider than the atlas of {self.im.width} px")
        if self.x + w + self.pad > self.im.width:
            self.x, self.y, self.shelf = self.pad, self.y + self.shelf + self.pad, 0
        if self.y + h + self.pad > self.im.height:
            raise ValueError("atlas full")
        self.im.paste(pic, (self.x, self.y))
        W, H = self.im.size
        rect = (self.x / W, 1 - (self.y + h) / H, (self.x + w) / W, 1 - self.y / H)
        self.x += w + self.pad
        self.shelf = max(self.shelf, h)
        return rect


def text(s, spec, px, color, pad=6, squeeze=1.0):
    f = font(spec, px)
    x0, y0, x1, y1 = f.getbbox(s)
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (*color, 0))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), s, font=f, fill=(*color, 255))
    if squeeze != 1.0:
        im = im.resize((round(im.width * squeeze), im.height), Image.LANCZOS)
    return im


def grain(path, size=512, seed=7):
    """Tileable fine moulded-ABS texture as a normal map, and a roughness mottle."""
    import numpy as np

    rng = np.random.default_rng(seed)

    def noise(lo, hi, power=0.0):
        f = np.fft.fft2(rng.standard_normal((size, size)))
        k = np.hypot(*np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size))
        f *= ((k >= lo) & (k <= hi)) / np.maximum(k, 1) ** power
        n = np.fft.ifft2(f).real
        return n / n.std()

    h = noise(28, 110, 0.6)
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.10
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.10
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).round().astype("uint8")).save(f"{path}/grain_n.png")
    m = 0.9 + 0.0072 * noise(2, 9, 1.0) + 0.0216 * noise(20, 90)  # stronger clouds read as stains; the mean is the dullest a material can be
    g = (np.clip(m, 0, 1) * 255).astype("uint8")
    Image.fromarray(np.dstack([g * 0 + 255, g, g * 0])).save(f"{path}/grain_r.png")


# --- keyboards ------------------------------------------------------------


def arrow(d, x, y, s, way, ink, w):
    """Small line arrow in an s-sized box whose top-left is x, y."""
    dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
    cx, cy, k = x + s / 2, y + s / 2, s / 2
    tip = (cx + dx * k, cy + dy * k)
    neck = (cx + dx * k * 0.1, cy + dy * k * 0.1)
    d.line([(cx - dx * k, cy - dy * k), neck], fill=ink, width=w)
    px, py = -dy * k * 0.62, dx * k * 0.62
    d.polygon([tip, (neck[0] + px, neck[1] + py), (neck[0] - px, neck[1] - py)], fill=ink)


def keytop(w_mm, h_mm, items, ink, spec, ppm, bg=(255, 255, 255)):
    """One keycap face. items: (kind, x_mm, y_mm, size_mm, value); y runs down.
    kind: 't' text (value may hold newlines), 'a' arrow l/r/u/d, 'dot' LED/diamond,
    'fn' callable(draw, x, y, s, ink)."""
    ss = 3
    k = ppm * ss
    im = Image.new("RGB", (round(w_mm * k), round(h_mm * k)), bg)
    d = ImageDraw.Draw(im)
    for kind, x, y, s, v in items:
        if kind == "t":
            f = font(spec, s * k * 1.36)
            for i, line in enumerate(v.split("\n")):
                d.text(
                    (x * k, (y + i * s * 1.38) * k),
                    line, font=f, fill=ink, anchor="ls",
                )  # fmt: skip
        elif kind == "a":
            arrow(d, x * k, y * k, s * k, v, ink, max(1, round(0.36 * k)))
        elif kind == "dot":
            d.ellipse((x * k, y * k, (x + s) * k, (y + s) * k), fill=ink)
        elif kind == "dia":
            c = s / 2
            d.polygon(
                [((x + a) * k, (y + b) * k) for a, b in ((c, 0), (s, c), (c, s), (0, c))],
                fill=ink,
            )
        elif kind == "fn":
            v(d, x * k, y * k, s * k, ink)
    return im.resize((round(w_mm * ppm), round(h_mm * ppm)), Image.LANCZOS)


# --- Sun ------------------------------------------------------------------


def sun_logo(px, color):
    """The interlocked-U diamond, drawn from the badge on the Type 5 mouse photo."""
    ss = 4
    n = px * ss
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    unit = n / (8 + 8 * 0.42) / math_sqrt2()
    t, g = unit, unit * 0.42
    q = 4 * t + 4 * g
    o = (n - 2 * q + g) / 2

    def u_shape(x, y, way):
        # way: up = open top; the U is 2t+g wide and 4t+3g long
        w, ln = 2 * t + g, 4 * t + 3 * g
        layer = Image.new("L", (round(w), round(ln)), 0)
        e = ImageDraw.Draw(layer)
        e.rounded_rectangle((0, -w, w, ln), radius=w * 0.46, fill=255)
        e.rounded_rectangle((t, -w, t + g, ln - t), radius=g / 2, fill=0)
        layer = layer.rotate({"up": 0, "down": 180, "right": 90, "left": -90}[way], expand=True)
        im.paste(255, (round(x), round(y)), layer)

    s = 2 * t + 2 * g
    for qx, qy, kind in ((1, 0, "v"), (0, 1, "v"), (0, 0, "h"), (1, 1, "h")):
        x, y = o + qx * q, o + qy * q
        if kind == "v":
            u_shape(x, y, "up")
            u_shape(x + s, y, "down")
        else:
            u_shape(x, y, "right")
            u_shape(x, y + s, "left")
    del d
    im = im.rotate(-45, Image.BICUBIC).resize((px, px), Image.LANCZOS)
    out = Image.new("RGBA", (px, px), (*color, 0))
    out.putalpha(im)
    return out


def math_sqrt2():
    return 1.41421356


def hstack(pics, gap, color):
    h = max(p.height for p in pics)
    im = Image.new("RGBA", (sum(p.width for p in pics) + gap * (len(pics) - 1), h), (*color, 0))
    x = 0
    for p in pics:
        im.paste(p, (x, (h - p.height) // 2))
        x += p.width + gap
    return im
