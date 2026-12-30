"""Pillow helpers for the marks of the Quadra 800 desk set: paper labels, moulded pictograms, socket faces.
Everything is drawn here; shared by art.py, shared/apple_16_display.py and shared/apple_ext2_input.py.
"""

import math

import art
from apple_art import apple_mask

INK = (58, 60, 72)
NARROW, NBOLD, SERIF, SANS = "Nimbus Sans Narrow:oblique", "Nimbus Sans Narrow:bold:oblique", "Times New Roman", "Nimbus Sans"


def _img(size, c):
    return art.Image.new("RGBA", size, (*c, 0))


def pressed(draw, w, h, k=16, deep=0.13, dark=(78, 74, 68), light=(255, 254, 248)):
    """Lettering sunk in the case's own colour: only its shaded and its lit edges show. draw(d, pixels a mm)."""
    from PIL import ImageChops

    ss = 3
    size = (round(w * k) * ss, round(h * k) * ss)
    mask = art.Image.new("L", size, 0)
    draw(art.ImageDraw.Draw(mask), k * ss)
    off = max(1, round(deep * k * ss))
    up, down = art.Image.new("L", size, 0), art.Image.new("L", size, 0)
    up.paste(mask, (-off // 2, -off))
    down.paste(mask, (off // 2, off))
    lit, shade = ImageChops.subtract(down, mask), ImageChops.subtract(mask, down)
    out = _img(size, dark)
    out.putalpha(ImageChops.lighter(mask.point(lambda v: v * 40 // 255), shade.point(lambda v: v * 205 // 255)))
    hi = _img(size, light)
    hi.putalpha(lit.point(lambda v: v * 150 // 255))
    return art.Image.alpha_composite(out, hi).resize((size[0] // ss, size[1] // ss), art.Image.LANCZOS)


def _arc(cx, cy, r, a, b, n=10):
    return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def icon_paths(kind):
    """(open lines, filled polygons) in a unit square, y down."""
    ln, pg = [], []

    def box(x0, y0, x1, y1, r=0.08):
        ln.append(_arc(x1 - r, y0 + r, r, -90, 0, 4) + _arc(x1 - r, y1 - r, r, 0, 90, 4) + _arc(x0 + r, y1 - r, r, 90, 180, 4) + _arc(x0 + r, y0 + r, r, 180, 270, 4) + [(x1 - r, y0)])

    def dot(x, y, s=0.05):
        pg.append([(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)])

    if kind == "power":
        ln += [_arc(0.5, 0.5, 0.44, 0, 360, 28), [(0.5, 0.26), (0.5, 0.74)]]
    elif kind == "video":
        box(0.2, 0.16, 0.8, 0.84, 0.16)
        ln += [[(0.02, 0.12), (0.02, 0.88)], [(0.98, 0.12), (0.98, 0.88)]]
    elif kind == "scsi":
        ln += [[(0.72, 0.34), (0.42, 0.06), (0.0, 0.5), (0.42, 0.94), (0.72, 0.66)], [(0.42, 0.5), (1.0, 0.5)]]
    elif kind == "ether":
        ln += [[(0.24, 0.22), (0.02, 0.5), (0.24, 0.78)], [(0.76, 0.22), (0.98, 0.5), (0.76, 0.78)]]
        for x in (0.32, 0.5, 0.68):
            dot(x, 0.5)
    elif kind == "printer":
        ln += [[(0.22, 0.72), (0.22, 0.06), (0.72, 0.06), (0.72, 0.72)], [(0.0, 0.72), (0.94, 0.72), (0.94, 0.9), (0.0, 0.9), (0.0, 0.72)]]
        ln += [[(0.34, y), (0.62, y)] for y in (0.22, 0.38, 0.54)]
    elif kind == "modem":
        pg.append([(0.02, 0.16), (0.16, 0.08), (0.26, 0.3), (0.18, 0.4), (0.44, 0.72), (0.58, 0.68), (0.76, 0.84), (0.66, 0.98), (0.42, 0.96), (0.14, 0.64), (0.02, 0.34)])
        for i in range(3):
            dot(0.46 + 0.17 * i, 0.5 - 0.15 * i)
            dot(0.4 + 0.17 * i, 0.3 - 0.1 * i, 0.04)
    elif kind == "adb":
        ln += [[(0.04, 0.5), (0.96, 0.5)], [(0.24, 0.5), (0.42, 0.18), (0.62, 0.18)], [(0.4, 0.5), (0.56, 0.82), (0.76, 0.82)]]
        for x, y in ((0.05, 0.5), (0.95, 0.5), (0.65, 0.18), (0.79, 0.82)):
            dot(x, y, 0.07)
    elif kind == "speaker":
        pg.append([(0.0, 0.38), (0.12, 0.38), (0.32, 0.18), (0.32, 0.82), (0.12, 0.62), (0.0, 0.62)])
        ln += [_arc(0.3, 0.5, r, -44, 44) for r in (0.24, 0.42, 0.6)]
    elif kind == "mic":
        pg.append(_arc(0.5, 0.18, 0.13, 180, 360) + _arc(0.5, 0.46, 0.13, 0, 180))
        ln += [[(0.24, 0.36), (0.24, 0.46), *_arc(0.5, 0.48, 0.26, 180, 0), (0.76, 0.36)], [(0.5, 0.74), (0.5, 0.94)], [(0.28, 0.94), (0.72, 0.94)]]
    elif kind == "phones":
        ln.append(_arc(0.5, 0.48, 0.42, 160, 380, 16))
        for x in (0.12, 0.7):
            box(x, 0.56, x + 0.18, 0.96, 0.06)
    elif kind == "sun":
        ln.append(_arc(0.5, 0.5, 0.22, 0, 360, 20))
        ln += [[(0.5 + a * math.cos(t), 0.5 + a * math.sin(t)) for a in (0.34, 0.48)] for t in (i * math.pi / 4 for i in range(8))]
    elif kind == "contrast":
        ln.append(_arc(0.5, 0.5, 0.42, 0, 360, 28))
        pg.append(_arc(0.5, 0.5, 0.4, 90, 270, 14))
    elif kind == "chain":
        for y0, y1 in ((0.0, 0.3), (0.35, 0.65), (0.7, 1.0)):  # links seen flat, joined by links on edge
            box(0.24, y0, 0.76, y1, 0.08)
        ln += [[(0.5, 0.16), (0.5, 0.49)], [(0.5, 0.51), (0.5, 0.84)]]
    elif kind == "wave":
        ln.append([(i / 20, 0.5 - 0.15 * math.sin(i / 20 * 6.283)) for i in range(21)])
    elif kind == "left":
        ln.append([(0.86, 0.14), (0.14, 0.5), (0.86, 0.86), (0.86, 0.14)])
    elif kind == "ring":
        ln.append(_arc(0.5, 0.5, 0.42, 0, 360, 24))
        dot(0.5, 0.5, 0.08)
    else:
        raise KeyError(kind)
    return ln, pg


def draw_icon(d, q, kind, s, w, x0=0.6, y0=0.6):
    """Icon of s mm with w mm strokes at x0, y0 mm; q pixels a mm."""
    lines, polys = icon_paths(kind)
    for p in lines:
        pts = [((x0 + x * s) * q, (y0 + y * s) * q) for x, y in p]
        d.line(pts, fill=255, width=max(1, round(w * q)), joint="curve")
    for p in polys:
        d.polygon([((x0 + x * s) * q, (y0 + y * s) * q) for x, y in p], fill=255)


def icon(kind, s, w=0.4, k=18):
    """Moulded pictogram, picture s + 1.2 mm square."""
    return pressed(lambda d, q: draw_icon(d, q, kind, s, w), s + 1.2, s + 1.2, k)


def sunk_apple(s, k=16):
    def draw(d, q):
        from PIL import ImageChops, ImageFilter

        m = apple_mask(round(s * q))
        e = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(max(3, round(0.34 * q) | 1))))
        d._image.paste(e, (round(0.6 * q), round(0.6 * q)))

    return pressed(draw, s + 1.2, s + 1.2, k)


def words(d, q, x, y, s, h, font=SANS, w=None, fill=255):
    """Text with its baseline at y and capitals h high, x its middle (mm); w sets the width."""
    f = art.font(font, h / 0.72 * q)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    im = art.Image.new("L", (max(1, x1 - x0), max(1, y1 - y0)), 0)
    art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
    if w:
        im = im.resize((max(1, round(w * q)), im.height), art.Image.LANCZOS)
    d._image.paste(fill, (round(x * q - im.width / 2), round(y * q + y0)), im)


class Label:
    """Paper label, w x h mm, k pixels a mm. text(): baseline y, capitals h, optional exact width."""

    def __init__(self, w, h, k, bg, ink=INK):
        self.k, self.ink, self.bg = k * 2, ink, bg
        self.im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, x, y, s, h, w=None, font=NARROW, ink=None):
        k = self.k
        f = art.font(font, h / 0.72 * k)
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
        im = art.Image.new("L", (max(1, x1 - x0), max(1, y1 - y0)), 0)
        art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
        if w:
            im = im.resize((max(1, round(w * k)), im.height), art.Image.LANCZOS)
        self.im.paste(ink or self.ink, (round(x * k), round(y * k + y0)), im)

    def lines(self, x, y, step, h, rows, font=NARROW):
        """rows: (text, width) pairs."""
        for i, (s, w) in enumerate(rows):
            self.text(x, y + i * step, s, h, w, font)

    def apple(self, x, y, s):
        n = round(s * self.k)
        self.im.paste(self.ink, (round(x * self.k), round(y * self.k)), apple_mask(n))

    def box(self, x0, y0, x1, y1, w=0.25, fill=None):
        self.d.rectangle([v * self.k for v in (x0, y0, x1, y1)], outline=self.ink, width=max(1, round(w * self.k)), fill=fill)

    def rule(self, x0, y0, x1, y1, w=0.2):
        self.d.line([v * self.k for v in (x0, y0, x1, y1)], fill=self.ink, width=max(1, round(w * self.k)))

    def round_mark(self, cx, cy, r, s, h, font=SANS):
        k = self.k
        self.d.ellipse([v * k for v in (cx - r, cy - r, cx + r, cy + r)], outline=self.ink, width=round(0.3 * k))
        w = art.font(font, h / 0.72 * k).getlength(s) / k
        self.text(cx - w / 2, cy + h / 2, s, h, font=font)

    def triangle(self, cx, cy, s, solid=True):
        k = self.k
        p = [(cx, cy - s * 0.58), (cx + s * 0.55, cy + s * 0.36), (cx - s * 0.55, cy + s * 0.36)]
        self.d.polygon([(x * k, y * k) for x, y in p], outline=self.ink, fill=self.ink if solid else None, width=round(0.35 * k))

    def ru(self, x, y, h):
        """The recognised-component mark: a mirrored R joined to a U, both slanted."""
        k = self.k
        f = art.font("Nimbus Sans:bold", h / 0.72 * k)
        n = round(h * 2.2 * k)
        a = art.Image.new("L", (n, n), 0)
        art.ImageDraw.Draw(a).text((n * 0.2, n * 0.72), "R", font=f, fill=255, anchor="ls")
        a = art.ImageOps.mirror(a) if hasattr(art, "ImageOps") else a.transpose(0)
        art.ImageDraw.Draw(a).text((n * 0.74, n * 0.72), "U", font=f, fill=255, anchor="ls")
        a = a.transform(a.size, art.Image.AFFINE, (1, 0.18, -0.12 * n, 0, 1, 0), art.Image.BICUBIC)
        self.im.paste(self.ink, (round(x * k - n * 0.3), round(y * k - n * 0.72)), a)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS).convert("RGBA")


def vivid(im):
    """The stripes of the moulded apple are deeper than its printed colours."""
    from PIL import ImageEnhance

    a = im.getchannel("A")
    im = ImageEnhance.Brightness(ImageEnhance.Color(im.convert("RGB")).enhance(1.6)).enhance(0.74).convert("RGBA")
    im.putalpha(a)
    return im


# --- socket faces, 20 pixels a mm ----------------------------------------------------------------

DIN = {8: [(-2.0, 2.1), (0, 2.1), (2.0, 2.1), (-2.5, 0.1), (0, 0.1), (2.5, 0.1), (-1.0, -1.9), (1.0, -1.9)],
       4: [(-1.1, 2.1), (1.1, 2.1), (-2.6, 0.0), (2.6, 0.0)], 7: [(-1.1, 2.1), (1.1, 2.1), (-2.6, 0.0), (2.6, 0.0), (-1.2, -0.9), (1.2, -0.9), (0, 0.6)]}  # fmt: skip


def din_face(pins, body=(222, 221, 216), k=20):
    """Mini-DIN insert, 9.6 mm: grey body in a dark gap, square holes, the key slot at the bottom."""
    n = round(9.6 * k * 2)
    im = art.Image.new("RGB", (n, n), (14, 14, 15))
    d = art.ImageDraw.Draw(im)
    q = k * 2

    def p(x, z):
        return (4.8 + x) * q, (4.8 - z) * q

    d.ellipse((*p(-3.7, 3.7), *p(3.7, -3.7)), fill=body)
    for x, z in DIN[pins]:
        d.rectangle((*p(x - 0.45, z + 0.45), *p(x + 0.45, z - 0.45)), fill=(12, 12, 13))
    w = 1.3 if pins != 8 else 1.6
    d.rectangle((*p(-w, -2.5), *p(w, -3.6)), fill=(10, 10, 11))
    return im.resize((n // 2, n // 2), art.Image.LANCZOS).convert("RGBA")


def slots(length, height, k, pitch, rib, vertical=False, ribs=(126, 118, 98), hole=(16, 15, 14)):
    """Bottom of a cooling groove: dark openings between thin ribs."""
    n, h = round(length * k), max(4, round(height * k))
    im = art.Image.new("RGB", (n * 2, h * 2), hole)
    d = art.ImageDraw.Draw(im)
    for i in range(int(length / pitch) + 1):
        x = (i + 0.5) * pitch * k * 2
        d.rectangle((x - rib * k, 0, x + rib * k, h * 2), fill=ribs)
    im = im.resize((n, h), art.Image.LANCZOS).convert("RGBA")
    return im.rotate(90, expand=True) if vertical else im


def patches(put, colours):
    """12 pixel patches of plain paint for commodore.swatch: name -> (u, v)."""
    out = {}
    for n, c in colours.items():
        r = put(art.Image.new("RGB", (12, 12), c).convert("RGBA"))
        out[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    return out
