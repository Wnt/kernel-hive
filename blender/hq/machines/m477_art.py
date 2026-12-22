"""HP Color LaserJet Pro MFP M477fdw: printed and moulded marks, each traced from the photo named in m477.sources.md.

The HP mark is geometry: `MARK` holds the outlines of the letters on a circle of radius 1, measured from the
square-on close-up 366679373871/03. The moulded signs (no ink, only relief) are drawn as a lit and a shaded edge."""

import math

import art

INK = (44, 45, 50)
SWATCH = {
    "black": "#0c0c0d", "steel": "#9b9da1", "gold": "#a8853c", "grey": "#6b6d72", "jack": "#d3d4d2", "cord": "#17171a",
    "lead": "#b9bcc0", "tongue": "#e9e9e6", "led": "#f4f6f2", "green": "#4d7f5a", "foam": "#f1f2f0", "strip": "#97978f",
    "plate": "#8b918f", "blue": "#5570c4", "hair": "#25272b",
}  # fmt: skip
K = 20  # pixels a millimetre

# Letters of the mark, y up. Traced at 6 px a source pixel, centre (1284.5, 594.5), radius 105.8 source pixels.
_C = (1284.5, 594.5, 105.8)


def _n(*pts):
    return [((x - _C[0]) / _C[2], (_C[1] - y) / _C[2]) for x, y in pts]


H_OUT = _n((1277, 480), (1301, 480), (1267, 551), (1268, 554), (1287, 554), (1292, 556), (1295, 560), (1295, 566), (1293, 572),
           (1262, 636), (1259, 639), (1241.5, 639), (1240.5, 636), (1275, 570), (1275, 567), (1273, 566), (1259, 566),
           (1256.5, 568), (1225, 636), (1222, 639), (1205.5, 639), (1205, 635.5))  # fmt: skip
P_OUT = _n((1319, 555.5), (1362, 555.5), (1366, 558), (1368, 562), (1367.5, 567), (1337, 632), (1333, 637), (1328, 640),
           (1297, 640), (1293, 643), (1262, 710), (1241, 710), (1316, 558))  # fmt: skip
P_IN = _n((1333, 567.5), (1346, 567.5), (1346.5, 570), (1320, 625), (1316, 628.5), (1304, 628.5), (1303, 626), (1330, 570))


def relief(size, draw, soft=1.0, K=K):
    """A sign moulded in the plastic: shaded on its lower right edge, lit on the upper left. `draw` paints a mask, mm."""
    from PIL import ImageChops, ImageFilter

    w, h = (round(q * K) for q in size)
    im = art.Image.new("L", (w * 2, h * 2), 0)
    draw(art.ImageDraw.Draw(im), K * 2)
    im = im.resize((w, h), art.Image.LANCZOS)
    s = max(2, round(0.13 * K))
    up, down = ImageChops.offset(im, -s, -s), ImageChops.offset(im, s, s)
    dark, lit = ImageChops.subtract(im, up), ImageChops.subtract(im, down)
    out = art.Image.new("RGBA", (w, h), (226, 228, 228, 0))
    body = im.point(lambda v: round(v * 0.03))
    out.putalpha(body)
    for mask, c, q in ((lit, (255, 255, 255), 0.95), (dark, (96, 98, 104), 0.75 * soft)):
        mask = mask.filter(ImageFilter.GaussianBlur(0.6)).point(lambda v, q=q: round(v * q))
        lay = art.Image.new("RGBA", (w, h), (*c, 0))
        lay.putalpha(mask)
        out = art.Image.alpha_composite(out, lay)
    return out


def inked(size, draw, c, k=K):
    w, h = (round(q * k) for q in size)
    im = art.Image.new("L", (w * 3, h * 3), 0)
    draw(art.ImageDraw.Draw(im), k * 3)
    out = art.Image.new("RGBA", (w, h), (*c, 0))
    out.putalpha(im.resize((w, h), art.Image.LANCZOS))
    return out


def poly(d, k, pts, t=None, close=False):
    q = [(x * k, y * k) for x, y in pts]
    if t is None:
        d.polygon(q, fill=255)
        return
    d.line([*q, q[0]] if close else q, fill=255, width=round(t * k), joint="curve")
    for x, y in q if not close else []:
        d.ellipse((x - t * k / 2, y - t * k / 2, x + t * k / 2, y + t * k / 2), fill=255)


def ring(d, k, x, y, r, t, a0=0, a1=360):
    d.arc([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], a0, a1, fill=255, width=round(t * k))


def rect(d, k, x0, y0, x1, y1, t=None, r=0.0):
    d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=255 if t is None else None, outline=255, width=round((t or 0.1) * k))


# --- the signs, millimetres, y down ---


def power(d, k):  # 6 x 6: broken ring, bar through the gap
    ring(d, k, 3, 3.2, 2.35, 0.62, -58, 238)
    rect(d, k, 2.69, 0.5, 3.31, 3.4)


def nfc(d, k):  # 16 x 11, card and two arcs, before it is turned on the deck
    rect(d, k, 5.4, 4.7, 15.2, 9.7, 0.5, 0.7)
    d.ellipse((12.4 * k, 6.8 * k, 13.4 * k, 7.8 * k), fill=255)
    ring(d, k, 5.3, 4.8, 4.7, 0.5, 118, 345)
    ring(d, k, 5.3, 4.8, 2.7, 0.5, 118, 345)


def trident(d, k):  # 11 x 5
    poly(d, k, [(1.4, 2.6), (9.2, 2.6)], 0.4)
    poly(d, k, [(9.0, 1.7), (10.6, 2.6), (9.0, 3.5)])
    d.ellipse((0.5 * k, 1.8 * k, 2.1 * k, 3.4 * k), fill=255)
    poly(d, k, [(3.2, 2.6), (4.8, 1.0), (6.2, 1.0)], 0.4)
    d.ellipse((6.0 * k, 0.4 * k, 7.2 * k, 1.6 * k), fill=255)
    poly(d, k, [(4.4, 2.6), (6.0, 4.1), (7.4, 4.1)], 0.4)
    rect(d, k, 7.2, 3.5, 8.4, 4.7)


def network(d, k):  # 9 x 7: one box over two
    rect(d, k, 3.1, 0.3, 5.9, 2.5, 0.4)
    poly(d, k, [(0.4, 3.6), (8.6, 3.6)], 0.4)
    for x in (4.5,):
        poly(d, k, [(x, 2.5), (x, 3.6)], 0.4)
    for x in (2.3, 6.7):
        poly(d, k, [(x, 3.6), (x, 4.4)], 0.4)
        rect(d, k, x - 1.4, 4.4, x + 1.4, 6.6, 0.4)


def handset(d, k):  # 10 x 8: telephone handset over its cradle
    ring(d, k, 5, 5.0, 4.0, 0.45, 185, 355)
    ring(d, k, 5, 6.2, 3.2, 0.45, 195, 345)
    poly(d, k, [(1.0, 4.9), (1.2, 6.2), (2.0, 5.6)], 0.4)
    poly(d, k, [(9.0, 4.9), (8.8, 6.2), (8.0, 5.6)], 0.4)
    poly(d, k, [(2.2, 6.4), (1.6, 7.6), (8.4, 7.6), (7.8, 6.4)], 0.4)


def line_socket(d, k):  # 10 x 13: a wall socket, its lead going to the right
    poly(d, k, [(1, 7.6), (1, 1), (8.6, 1), (8.6, 7.6)], 0.5)
    poly(d, k, [(1, 7.6), (2.7, 7.6), (2.7, 9.4), (6.9, 9.4), (6.9, 7.6), (8.6, 7.6)], 0.5)
    poly(d, k, [(4.8, 9.4), (4.8, 11.4), (8.0, 11.4)], 0.45)


def toner(d, k):  # 9 x 8: open box with grains
    poly(d, k, [(0.7, 0.6), (1.5, 0.6), (1.5, 7.3), (7.5, 7.3), (7.5, 0.6), (8.3, 0.6)], 0.42)
    for x, y in ((4.5, 1.9), (3.7, 3.5), (5.3, 3.5), (2.9, 5.2), (4.5, 5.2), (6.1, 5.2)):
        d.ellipse(((x - 0.45) * k, (y - 0.45) * k, (x + 0.45) * k, (y + 0.45) * k), fill=255)


def jam(d, k):  # 11 x 9: two rollers and a crumpled sheet
    ring(d, k, 2.8, 2.3, 1.9, 0.4)
    ring(d, k, 2.8, 6.6, 1.9, 0.4)
    poly(d, k, [(5.2, 5.0), (6.0, 1.0), (6.9, 5.4), (7.8, 8.0), (8.6, 4.0), (10.2, 4.0)], 0.42)


def numeral(n):
    def go(d, k):
        if n == 1:
            poly(d, k, [(1.2, 3.1), (3.2, 1.0), (4.5, 1.0), (4.5, 14.4), (2.9, 14.4), (2.9, 3.4), (1.9, 4.5)])
            return
        a = [(5 + 3.9 * math.cos(math.radians(t)), 4.8 + 3.9 * math.sin(math.radians(t))) for t in range(190, 395, 12)]
        poly(d, k, [*a, (1.6, 13.8), (9.0, 13.8)], 1.5)

    return go


def back(d, k):  # 6 x 6
    poly(d, k, [(2.6, 0.5), (0.4, 2.0), (2.6, 3.5)])
    poly(d, k, [(2.2, 2.0), (3.9, 2.0)], 0.75)
    ring(d, k, 3.9, 3.55, 1.92, 0.75, -90, 90)
    poly(d, k, [(3.9, 5.1), (1.3, 5.1)], 0.75)


def home(d, k):
    poly(d, k, [(0.7, 2.7), (3, 0.7), (5.3, 2.7)], 0.65)
    poly(d, k, [(1.15, 2.4), (1.15, 5.3), (4.85, 5.3), (4.85, 2.4)], 0.6)
    rect(d, k, 2.35, 3.3, 3.65, 5.4, None, 0.4)


def query(d, k):
    ring(d, k, 3, 2.1, 1.55, 0.75, 180, 400)
    poly(d, k, [(4.1, 3.2), (3.0, 3.9), (3.0, 4.4)], 0.75)
    d.ellipse((2.5 * k, 4.95 * k, 3.5 * k, 5.95 * k), fill=255)


def big_mark(d, k):  # 94 x 94: the mark as raised outlines on the rear door
    r, c = 45.8, 47.0

    def pts(p):
        return [(c + r * x, c - r * y) for x, y in p]

    n = 96
    ring_ = [(c + r * math.cos(2 * math.pi * i / n), c + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for p, wipe in ((ring_, False), (pts(H_OUT), True), (pts(P_OUT), True), (pts(P_IN), False)):
        q = [(x * k, y * k) for x, y in p]
        if wipe:
            d.polygon(q, fill=0)
        d.line([*q, q[0], q[1]], fill=255, width=round(0.9 * k), joint="curve")
    big = art.Image.new("L", (round(94 * k), round(94 * k)), 255)  # the letters run open through the rim: wipe what is beyond it
    art.ImageDraw.Draw(big).ellipse([(c - r - 0.5) * k, (c - r - 0.5) * k, (c + r + 0.5) * k, (c + r + 0.5) * k], fill=0)
    d.bitmap((0, 0), big, fill=0)


def labels():
    """Two labels inside the front door, 256 x 78 mm on black. Wording from the maker's setup film; no serial number,
    the small print of the right-hand label and the service drawings are only suggested (request 225)."""
    k = 7
    im = art.Image.new("RGB", (256 * k, 78 * k), (14, 14, 15))
    d = art.ImageDraw.Draw(im)
    pale, ink = (226, 228, 230), (24, 24, 26)

    def box(x0, y0, x1, y1):
        d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), 2 * k, fill=pale)

    def text(x, y, s, h, bold=True):
        d.text((x * k, y * k), s, font=art.font("Helvetica:style=Bold" if bold else "Helvetica:style=Regular", round(h * k * 1.38)), fill=ink, anchor="ls")

    def bars(x, y, w, h, seed):
        import random

        r, u = random.Random(seed), x
        while u < x + w:
            t = r.choice((0.3, 0.3, 0.6, 0.9))
            d.rectangle((u * k, y * k, (u + t) * k, (y + h) * k), fill=ink)
            u += t + r.choice((0.35, 0.6))

    def mark(cx, cy, r):
        d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=ink)
        for p, c in ((H_OUT, pale), (P_OUT, pale), (P_IN, ink)):
            d.polygon([((cx + r * 0.98 * x) * k, (cy - r * 0.98 * y) * k) for x, y in p], fill=c)

    for x0 in (2, 130):
        box(x0, 2, x0 + 124, 45)
        box(x0, 48, x0 + 124, 76)
    mark(7.5, 7.5, 3.4)
    for i, s in enumerate(("11311 CHINDEN BLVD", "BOISE, IDAHO 83714 USA")):
        text(12.5, 7 + i * 2.6, s, 1.5)
    bars(7, 12, 34, 5.5, 3)
    d.rectangle((7 * k, 19 * k, 46 * k, 23 * k), outline=ink, width=2)
    text(8, 22, "Serial No.", 1.6, False)
    for i, s in enumerate(("Numéro de Série", "Numéro du Produit", "Product No. CF379A")):
        text(7, 26.5 + i * 2.7, s, 1.7)
    bars(7, 33.5, 23, 4, 5)
    text(7, 41, "Made in Vietnam", 1.4)
    for i, s in enumerate(("110-127V - AC", "50/60Hz, 7.0A")):
        text(50, 7.5 + i * 2.7, s, 1.7)
    for i, s in enumerate(("Numéro Réglementaire du Modèle", "Regulatory Model Number:", "BOISB-1407-03", "CAN-ICES-3 (B)/NMB-3(B)")):
        text(73, 6.5 + i * 2.8, s, 1.6, i < 3)
    for i, s in enumerate(("Complies with FDA performance", "standards for laser products except for", "deviations pursuant to Laser Notice No.", "50, dated June 24, 2007.")):
        text(73, 21 + i * 2.4, s, 1.4)
    text(73, 40, "FC", 5)
    for cx, s in ((102, "UL"),):
        d.ellipse([(cx - 4) * k, 33 * k, (cx + 4) * k, 41 * k], outline=ink, width=4)
        text(cx - 2.2, 38.4, s, 2.2)
    mark(135.5, 7.5, 3.2)
    for i in range(7):  # small print, not legible in any picture
        d.rectangle((146 * k, (9 + i * 4) * k, (188 - (i * 7) % 11) * k, (9.8 + i * 4) * k), fill=(120, 122, 124))
        d.rectangle((196 * k, (9 + i * 4) * k, (240 - (i * 5) % 13) * k, (9.8 + i * 4) * k), fill=(120, 122, 124))
    mark(9, 68, 4)
    text(15, 56, "410A", 2.6)
    text(15, 60, "410X", 2.6)
    for i, x in enumerate((28, 62, 96, 134, 174, 214)):  # service steps: printer outlines with an arrow
        text(x, 56, str(i % 3 + 1), 4)
        d.rectangle(((x + 6) * k, 56 * k, (x + 26) * k, 71 * k), outline=ink, width=4)
        d.polygon([(px * k, py * k) for px, py in ((x + 6, 64), (x + 26, 64), (x + 30, 70), (x + 2, 70))], fill=(92, 94, 97))
    return im


FACE = "Montserrat:medium"


def name():
    """Model name, 71.4 mm wide in the photo; the letters are Gotham, drawn with Avenir Next Medium set to its width."""
    f = art.ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", 220, index=5) if _mac() else art.font(FACE, 200)
    # each word between its own two edges in 366679373871/03 (thousandths of the whole width)
    words = (("Color", 0, 160), ("LaserJet", 181, 434), ("Pro", 454, 556), ("MFP", 575, 705), ("M477fdw", 724, 1000))
    w, h = round(71.4 * K), round(330 * 3.25 * K / (0.708 * 220))
    mask = art.Image.new("L", (w, h), 0)
    for s, a, b in words:
        x0, _, x1, _ = f.getbbox(s, anchor="ls")
        im = art.Image.new("L", (x1 - x0, 330), 0)
        art.ImageDraw.Draw(im).text((-x0, 240), s, font=f, fill=255, anchor="ls")
        mask.paste(im.resize((round((b - a) * w / 1000), h), art.Image.LANCZOS), (round(a * w / 1000), 0))
    out = art.Image.new("RGBA", (w, h), (*INK, 0))
    out.putalpha(mask)
    return out


def _mac():
    import os

    return os.path.exists("/System/Library/Fonts/Avenir Next.ttc")


def artwork(a):
    at = art.Atlas(2048, 2048, (226, 228, 228, 0), 8)
    out = {}

    def put(n, pic):
        out[n] = [at.add(pic), pic.width / pic.height]

    put("name", name())
    n = inked((16, 11), nfc, (112, 114, 118)).rotate(-43, art.Image.BICUBIC, expand=True)
    put("nfc", n)
    put("power", inked((6, 6), power, (88, 90, 96), 30))
    for key, size, fn in (("usb", (11, 5), trident), ("net", (9, 7), network), ("tel", (10, 8), handset),
                          ("line", (10, 13), line_socket), ("toner", (9, 8), toner), ("jam", (11, 9), jam),
                          ("one", (6, 15.4), numeral(1)), ("two", (10, 15.4), numeral(2))):  # fmt: skip
        put(key, relief(size, fn))
    put("bighp", relief((94, 94), big_mark, 1.0, 10))
    for key, fn in (("back", back), ("home", home), ("help", query)):
        put(key, inked((6, 6), fn, (226, 228, 230), 24))
    at.im.save(f"{a}/m477_decals.png")
    # far version: the name and the rear mark get a sheet of their own, and its bake sees the case without them
    marks = art.Image.new("RGBA", (1024, 640), (226, 228, 228, 0))
    x = 4
    out["far_marks"] = {}
    blank = at.im.copy()
    for n, w, up in (("name", 720, 550), ("bighp", 520, 8)):
        u0, v0, u1, v1 = out[n][0]
        box = tuple(round(q * 2048) for q in (u0, 1 - v1, u1, 1 - v0))
        pic = at.im.crop(box)
        h = round(w * pic.height / pic.width)
        marks.paste(pic.resize((w, h), art.Image.LANCZOS), (x, up))
        out["far_marks"][n] = (x / 1024, 1 - (up + h) / 640, (x + w) / 1024, 1 - up / 640)
        blank.paste((226, 228, 228, 0), box)
    marks.save(f"{a}/m477_farmarks.png")
    blank.save(f"{a}/m477_decals_far.png")
    pa = art.Atlas(2048, 1024, (120, 122, 126, 255), 6)
    lab = labels()
    out["label"] = [pa.add(lab.convert("RGBA")), lab.width / lab.height]
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = pa.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pa.im.convert("RGB").save(f"{a}/m477_print.png")
    return out
