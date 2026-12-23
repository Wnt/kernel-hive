"""Drawing tools for the insides of machines that open (art stage, no Blender): circuit boards, chip tops, labels.

`Board` draws one board from the machine's own table of places; `pack` lays chip tops, labels and the flat colours of
bits.Kit on one sheet.  Photos are only looked at.  Leave serial numbers out.
"""

import random

import art
import bits
import sun_mark

K = 8  # pixels a millimetre on a board, unless it says otherwise

SILK, PAD, GOLD = (196, 200, 186), (176, 178, 170), (190, 150, 82)

CHIP = bits.PATCHES["chip"]

EXTRA = {
    "ribbon": (150, 152, 156), "rubberblue": (40, 62, 130), "zinc": (150, 156, 156), "zincdark": (104, 110, 112), "psu": (140, 145, 136), "cdgrey": (134, 144, 144), "tant": (208, 160, 62),
         "tantmark": (168, 112, 36), "ceramic": (74, 66, 88), "dimmpcb": (20, 88, 52), "beige": (206, 200, 178), "latch": (222, 218, 204),
         "natural": (214, 214, 200), "smdc": (150, 128, 98), "smdr": (34, 34, 36), "tin": (188, 188, 182), "rubber": (24, 24, 26), "hdd": (26, 27, 30),
         "jacket": (198, 192, 176), "orange": (214, 96, 36), "wred": (190, 34, 30), "wblack": (26, 26, 28), "wyellow": (214, 190, 40),
         "wgreen": (40, 120, 66), "wblue": (44, 62, 130), "tan": (190, 144, 78), "rim": (178, 150, 84), "cone": (30, 30, 32), "sticker": (226, 220, 150),
         "foam": (222, 186, 112), "socketbrown": (58, 46, 40), "lcase": (139, 140, 151), "paper": (228, 228, 222)}  # fmt: skip


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


def tight(s, px, ink, spec="Helvetica:bold", w=None):
    im = art.text(s, spec, px, ink, 1)
    return im.resize((round(w), im.height), art.Image.LANCZOS) if w and im.width > w else im


def bars(w, h, seed, ink=(24, 24, 26), bg=None):
    im = art.Image.new("RGBA", (round(w), round(h)), (*(bg or (0, 0, 0)), 255 if bg else 0))
    d, r, x = art.ImageDraw.Draw(im), random.Random(seed), 0
    while x < w:
        t = r.choice((1, 2, 2, 4)) * max(1, w / 420)
        d.rectangle((x, 0, x + t - 0.5, h), fill=(*ink, 255))
        x += t + r.choice((1, 2, 3)) * max(1, w / 420)
    return im


class Board:
    """w, h in mm. `px` turns a table position into picture pixels; everything else works in those."""

    def __init__(self, w, h, mask, px, seed, copper, k=K):
        self.k = k  # pixels a millimetre
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), mask)
        self.d, self.px, self.mask, self.copper = art.ImageDraw.Draw(self.im), px, mask, copper
        self.rng = random.Random(seed)

    def fabric(self, n, pitch=1.27, dots=0.3):
        r, (w, h) = self.rng, self.im.size
        for _ in range(n):  # bundles of tracks under the mask
            x, y, lanes = r.randrange(w), r.randrange(h), r.randint(2, 10)
            a, c, b = r.randint(40, 340), r.randint(40, 300), r.choice((-1, 1)) * r.randint(16, 90)
            tint, flat = mix(self.mask, self.copper, r.uniform(0.18, 0.55)), r.random() < 0.5
            for i in range(lanes):
                o = i * 5
                p = [(0, o), (a, o), (a + abs(b), o + b), (a + abs(b) + c, o + b)]
                self.d.line([(x + q, y + s) if flat else (x + s, y + q) for q, s in p], fill=tint, width=2)
        s, y = pitch * self.k, 4.0
        ring, hole = mix(self.mask, self.copper, 0.75), mix(self.mask, (0, 0, 0), 0.55)
        while y < h:
            x = 4.0
            while x < w:
                if r.random() < dots:
                    self.d.ellipse((x - 2.4, y - 2.4, x + 2.4, y + 2.4), fill=ring)
                    self.d.point((x, y), fill=hole)
                x += s
            y += s

    def rect(self, x, y, w, h, **kw):
        a, b = self.px(x, y)
        self.d.rectangle((a - w * self.k / 2, b - h * self.k / 2, a + w * self.k / 2, b + h * self.k / 2), **kw)

    def dot(self, x, y, r, fill, hole=None):
        a, b = self.px(x, y)
        self.d.ellipse((a - r * self.k, b - r * self.k, a + r * self.k, b + r * self.k), fill=fill)
        if hole:
            q = r * 0.55
            self.d.ellipse((a - q * self.k, b - q * self.k, a + q * self.k, b + q * self.k), fill=hole)

    def word(self, x, y, s, mm=1.5, turn=0, ink=SILK, spec="Helvetica"):
        t = art.text(s, spec, mm * self.k * 1.35, ink, 1)
        t = t.rotate(turn, expand=True) if turn else t
        a, b = self.px(x, y)
        self.im.paste(t, (round(a - t.width / 2), round(b - t.height / 2)), t)

    def chip(self, ref, q, name=True):
        (x, y, w, h), kind, n = q[0], q[1], q[2]
        o = {"qfp": 1.9, "plcc": 0.9, "sov": 1.5, "soh": 1.5}[kind]
        for s in (-1, 1):  # solder pads
            for i in range(n):
                t = (i + 0.5) / n - 0.5
                if kind != "sov":
                    self.rect(x + s * (w / 2 + o * 0.55), y + t * h * 0.95, o, h * 0.5 / n, fill=PAD)
                if kind != "soh":
                    self.rect(x + t * w * 0.95, y + s * (h / 2 + o * 0.55), w * 0.5 / n, o, fill=PAD)
        if kind in ("qfp", "plcc"):
            self.rect(x, y, w + 2 * o + 1.2, h + 2 * o + 1.2, outline=SILK, width=2)
        if name:
            a, b = self.px(x, y)
            self.im_word(a, b - (h / 2 + o + 1.5) * self.k, ref)

    def im_word(self, a, b, s, mm=1.3):
        t = art.text(s, "Helvetica", mm * self.k * 1.35, SILK, 1)
        self.im.paste(t, (round(a - t.width / 2), round(b - t.height / 2)), t)

    def two(self, x, y, w, h, along, frame=True):
        """Pads and outline of a two-ended part."""
        ex, ey = (w / 2, 0) if along else (0, h / 2)
        for s in (-1, 1):
            self.rect(x + s * ex, y + s * ey, 1.5 if along else w * 1.05, h * 1.05 if along else 1.5, fill=PAD)
        if frame:
            self.rect(
                x,
                y,
                w + (2.4 if along else 1.2),
                h + (1.2 if along else 2.4),
                outline=mix(self.mask, SILK, 0.75),
                width=1,
            )


def top(w, h, rows, turn, kind, k=13):
    """Moulded chip top with its print."""
    im = art.Image.new("RGB", (max(8, round(w * k)), max(8, round(h * k))), CHIP)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=mix(CHIP, (255, 255, 255), 0.09), width=max(1, k // 5))
    r = 0.09 * min(im.size)
    if kind in ("qfp", "plcc"):
        for q in ((0.1, 0.9), (0.9, 0.1)) if kind == "qfp" else ((0.5, 0.08),):
            x, y = q[0] * im.width, q[1] * im.height
            d.ellipse((x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5), fill=mix(CHIP, (0, 0, 0), 0.35))
    else:
        d.ellipse((r, im.height - 3 * r, 3 * r, im.height - r), fill=mix(CHIP, (0, 0, 0), 0.35))
    if not rows:
        return im
    ink = (184, 184, 180)
    tw, th = (im.height, im.width) if turn in (90, -90) else im.size
    t = art.Image.new("RGBA", (tw, th), (*ink, 0))
    q = art.ImageDraw.Draw(t)
    if rows[0] == "Sun":
        g = sun_mark.brand(round(th * 0.24), ink, sub=False)
        s = min(1, tw * 0.62 / g.width)
        g = g.resize((round(g.width * s), round(g.height * s)), art.Image.LANCZOS)
        t.paste(g, (round(tw * 0.12), round(th * 0.62)), g)
        y, step = th * 0.12, th * 0.1
        rows = rows[1:]
    else:
        y, step = th * (0.14 if len(rows) > 2 else 0.2), th * (0.78 if len(rows) < 3 else 0.72) / (len(rows) + 0.6)
    for i, s in enumerate(rows):
        big = i == 0 and s in ("LSI", "Bt", "Q", "CRYSTAL", "LSI LOGIC", "LEVEL ONE")
        px = min(step * (1.55 if big else 0.86), th * 0.3)
        spec = (
            "Times New Roman:bold" if s in ("LSI", "Bt", "LSI LOGIC", "Q") else "Helvetica:bold" if big else "Helvetica"
        )
        f = art.font(spec, px)
        if f.getlength(s) > tw * 0.8:
            px *= tw * 0.8 / f.getlength(s)
            f = art.font(spec, px)
        q.text((tw * 0.12, y), s, font=f, fill=(*ink, 255))
        if s == "LSI":
            e = px * 0.12
            q.rectangle(
                (tw * 0.12 - e, y, tw * 0.12 + f.getlength(s) + e, y + px * 1.18),
                outline=(*ink, 255),
                width=max(2, round(px * 0.07)),
            )
        if s == "CRYSTAL":  # the name is cut by fine lines
            for j in range(5):
                yy = y + px * (0.3 + j * 0.17)
                q.line((tw * 0.1, yy, tw * 0.92, yy), fill=(*ink, 0), width=max(1, round(px * 0.05)))
        y += px * 1.25 if big else step
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (0, 0), t)
    return im


def sheet(w, h, k=10, bg=(224, 226, 230)):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im)


def lines(im, x, y, rows, px, ink, w=None, step=1.3, spec="Helvetica"):
    for s in rows:
        if s:
            t = tight(s, px, ink, spec, w)
            im.paste(t, (round(x), round(y)), t)
        y += px * step


def grey_text(d, x, y, w, n, px, ink, seed):
    """Small print that cannot be read in the photos: letter shapes of the right size, no words."""
    r = random.Random(seed)
    f = art.font("Helvetica", px * 1.05)
    for i in range(n):
        q, end = x, x + w * (0.55 if i == n - 1 else r.uniform(0.88, 1))
        while True:
            t = "".join(r.choice("aceimnorstuvlhd") for _ in range(r.randint(2, 9)))
            u = d.textlength(t + " ", font=f)
            if q + u > end:
                break
            d.text((q, y + i * px * 1.45 - px * 0.6), t, font=f, fill=ink)
            q += u


def approvals(im, x, y, s, ink):
    """UL recognised, CSA and TUV marks in outline."""
    d = art.ImageDraw.Draw(im)
    t = tight("RU", s, ink, "Helvetica:bold:italic").transpose(art.Image.FLIP_LEFT_RIGHT)
    im.paste(t, (round(x), round(y)), t)
    d.ellipse((x + s * 1.7, y, x + s * 2.7, y + s), outline=ink, width=max(2, round(s * 0.09)))
    lines(im, x + s * 1.85, y + s * 0.26, ["SA"], s * 0.46, ink, spec="Helvetica:bold")
    d.ellipse((x + s * 3.2, y - s * 0.1, x + s * 4.4, y + s * 1.1), outline=ink, width=max(2, round(s * 0.06)))
    c = (x + s * 3.8, y + s * 0.5)
    d.polygon(
        [(c[0], c[1] - s * 0.4), (c[0] + s * 0.36, c[1] + s * 0.26), (c[0] - s * 0.36, c[1] + s * 0.26)],
        outline=ink,
        width=max(2, round(s * 0.08)),
    )


def contacts(w, h, n, pitch, body, deep, metal=(120, 116, 100), k=11):
    """Mating face of a socket: the slot and its two rows of springs."""
    im, d = sheet(w, h, k, body)
    d.rectangle((2 * k, (h - deep) / 2 * k, (w - 2) * k, (h + deep) / 2 * k), fill=mix(body, (0, 0, 0), 0.45))
    for i in range(n):
        x = (w / 2 + (i - (n - 1) / 2) * pitch) * k + (0 if n < 80 else (12 if i > 39 else -4))
        for s in (-1, 1):
            y = (h / 2 + s * deep * 0.27) * k
            d.rectangle(
                (x - 0.3 * pitch * k, y - deep * 0.2 * k, x + 0.3 * pitch * k, y + deep * 0.2 * k),
                fill=metal,
                outline=mix(body, (0, 0, 0), 0.7),
            )
    d.rectangle((2 * k, h / 2 * k - 2, (w - 2) * k, h / 2 * k + 2), fill=(20, 20, 20))
    return im


def zinc(path, size=512):
    """Tile of galvanised sheet: faint crystals and a rolling direction. Repeats every 150 mm."""
    r = random.Random(12)
    pts = [(r.random() * size, r.random() * size, r.uniform(-3.5, 3.5)) for _ in range(420)]
    cell, q = 32, {}
    for p in pts:
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                q.setdefault((int((p[0] + ox) // cell), int((p[1] + oy) // cell)), []).append(
                    (p[0] + ox, p[1] + oy, p[2])
                )
    px = []
    for y in range(size):
        for x in range(size):
            best = min(
                (
                    ((a - x) ** 2 + ((b - y) * 1.5) ** 2, v)
                    for i in (-2, -1, 0, 1, 2)
                    for j in (-2, -1, 0, 1, 2)
                    for a, b, v in q.get((x // cell + i, y // cell + j), ())
                ),
                default=(0, 0),
            )
            px.append(round(236 + best[1]))
    g = art.Image.new("L", (size, size))
    g.putdata(px)
    g = (
        g.filter(art.ImageFilter.GaussianBlur(0.8))
        if hasattr(art, "ImageFilter")
        else g.resize((size // 2, size // 2), art.Image.BOX).resize((size, size), art.Image.BICUBIC)
    )
    art.Image.merge("RGB", (g.point(lambda v: v - 4), g, g.point(lambda v: v + 3))).save(path)


def pack(pics, path, size=(3072, 2048), extra=None):
    """[(name, picture)] and every flat colour on one sheet: (uv of the colours, rects of the pictures) for bits.Kit."""
    at = art.Atlas(*size, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    pics = [
        *pics,
        *(("~" + n, art.Image.new("RGB", (18, 18), c)) for n, c in (bits.PATCHES | EXTRA | (extra or {})).items()),
    ]
    for n, im in sorted(pics, key=lambda q: -q[1].height):  # tall ones first: the shelves pack tighter
        r = at.add(im)
        if n[0] == "~":
            uv[n[1:]] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
        else:
            rects[n] = (r, im.width / im.height)
    at.im.convert("RGB").save(path)
    return uv, rects
