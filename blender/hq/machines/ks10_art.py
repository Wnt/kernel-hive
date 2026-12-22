"""Printed matter of the KS10 cabinet, all drawn: word marks, switch legends, labels, socket faces.
See ks10.sources.md for what each was traced from."""

import math
import random

import art
from machines import vt100_art as va

try:  # drawn by the system Python; Blender's has no Pillow
    from PIL import ImageChops, ImageFilter
except ImportError:
    ImageChops = ImageFilter = None

WHITE, BLACK, PAPER, INK = (240, 240, 236), (20, 20, 22), (214, 215, 216), (34, 34, 36)
BOLD = "Helvetica:bold"
FLAT = {"ks_black": "#101012", "ks_char": "#2c2c31", "ks_rubber": "#3a3a3c", "ks_white": "#e9e9e4", "ks_red": "#a5121f",
        "ks_lens": "#4a0a16", "ks_cable": "#8e9291", "ks_hood": "#a9b8b2", "ks_foam": "#3f3a30", "ks_foot": "#b9b39c",
        "ks_nylon": "#c9c8bd", "ks_face": "#2d2d30", "ks_zinc": "#7d7a70"}  # fmt: skip

# DECSYSTEM 2020, traced from the square-on front photo in its own pixels (0.130 mm each): caps from
# y 72 to 362, pen 47; the photo's two halves are joined at x + 1620.
TOP, LOW, PEN, MM = 72, 362, 47, 0.130
WORD = (107, 3099)  # left and right ends


def arc(cx, cy, r, a, b, n=60):
    t = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
    return [(cx + r * math.cos(q), cy - r * math.sin(q)) for q in t]


def stroke(d, pts, w, k, ink=255):
    """A pen line as one outline, flat at both ends: PIL's own joints leave hairline cracks."""
    n = len(pts)
    sides = ([], [])
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        u, v = b[0] - a[0], b[1] - a[1]
        q = math.hypot(u, v)
        for side, e in zip(sides, (1, -1), strict=True):
            side.append(((x - e * v / q * w / 2) * k, (y + e * u / q * w / 2) * k))
    d.polygon(sides[0] + sides[1][::-1], fill=ink)
    run = [0]
    for p, q in zip(pts, pts[1:], strict=False):
        run.append(run[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    for (x, y), t in zip(pts, run, strict=True):  # corners
        if w / 2 <= t <= run[-1] - w / 2:
            d.ellipse([(c + e * w / 2) * k for e in (-1, 1) for c in (x, y)], fill=ink)


def oval(cx, cy, rx, ry, a, b, n=30):
    return [(cx + rx * math.cos(t), cy - ry * math.sin(t)) for t in (math.radians(a + (b - a) * i / n) for i in range(n + 1))]


# The company mark, traced from the square-on front photo in its own pixels (0.72 mm each)
BLOCKS = ((9, 32.5), (35, 57.5), (60, 82.5), (85, 107.3), (110, 132), (135, 157.3), (160, 182.5))


def digital(h, block, ink):
    """Seven blocks, h px high; block and ink are RGBA (an ink of alpha 0 leaves the letters open)."""
    ss, k = 4, h * 4 / 52
    m = art.Image.new("L", (round(173.5 * k), h * ss), 0)  # letters
    f = art.Image.new("L", m.size, 0)  # blocks
    d, e = art.ImageDraw.Draw(m), art.ImageDraw.Draw(f)

    def at(p):
        return [((x - 9) * k, (y - 5) * k) for x, y in p]

    def bar(x0, y0, x1, y1):
        d.polygon(at([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), fill=255)

    def ring(cx, cy, rx, ry, ix, iy, ir, iq):
        d.polygon(at(oval(cx, cy, rx, ry, 0, 360, 80)), fill=255)
        d.polygon(at(oval(ix, iy, ir, iq, 0, 360, 80)), fill=0)

    def pen(p, w):
        stroke(d, at(p), w * k, 1)

    for x0, x1 in BLOCKS:
        e.rectangle(((x0 - 9) * k, 0, (x1 - 9) * k, h * ss), fill=255)
    ring(20.4, 36.4, 8.4, 10.5, 20.4, 36.3, 4.7, 7.1)
    bar(25, 18.4, 28.7, 46.1)
    for x in (44.1, 94.3):
        bar(x, 18.4, x + 3.9, 22.7)
        bar(x, 26.4, x + 3.9, 46.1)
    ring(70.8, 35.6, 7.9, 9.7, 70.8, 35.7, 4.4, 6.3)
    pen([(77, 26.3), (77, 44.5), *oval(70.6, 44.5, 6.4, 6.0, 0, -152)], 3.4)
    pen([(119.8, 18.4), (119.8, 41), *oval(123.2, 41, 3.4, 3.3, 180, 270, 12), (125.4, 44.3)], 3.6)
    bar(116, 26, 125, 28.8)
    pen([*oval(146.3, 33.2, 5.2, 5.6, 172, 0), (151.5, 44)], 3.4)
    pen([(152, 34.6), (149.5, 35.7), (146.5, 36.4), *oval(145.6, 41.1, 4.9, 3.9, 95, 285), (149.5, 43.6), (152, 41.5)], 3.3)
    bar(150.6, 42.9, 153.9, 46.1)
    bar(167.6, 18, 171.1, 46.1)
    size = (round(173.5 * k / ss), h)
    m, f = m.resize(size, art.Image.LANCZOS), f.resize(size, art.Image.LANCZOS)
    out = art.Image.new("RGBA", size, tuple(block[:3]) + (0,))
    over = art.Image.new("RGBA", size, tuple(ink))
    if len(ink) == 4 and ink[3] == 0:
        out.putalpha(ImageChops.subtract(f, m))
        return out
    out = art.Image.composite(over, art.Image.new("RGBA", size, (*block[:3], 255)), m)
    out.putalpha(f)
    return out


def decsystem(ppm=9):
    k = ppm * MM * 3
    x0, y0 = WORD[0], 60
    w, h = round((WORD[1] - x0) * k), round(312 * k)
    im = art.Image.new("L", (w, h), 0)
    d = art.ImageDraw.Draw(im)

    def at(p):
        return [((x - x0) * k, (y - y0) * k) for x, y in p]

    def poly(*p, ink=255):
        d.polygon(at(p), fill=ink)

    def bar(a, b, c, e):
        poly((a, b), (c, b), (c, e), (a, e))

    def disc(cx, cy, r, ink=255):
        d.ellipse([q for p in at([(cx - r, cy - r), (cx + r, cy + r)]) for q in p], fill=ink)

    def pen(p, w=PEN):
        stroke(d, at(p), w * k, 1)

    def e(x):
        bar(x, TOP, x + PEN, LOW)
        for y, t in ((TOP, 45), (196, 44), (LOW - 45, 45)):
            bar(x, y, x + 143, y + t)

    def s(x):
        """x = left edge of the upper bowl; ends cut level."""
        up, lo = (x + 81, 144), (x + 85, 287)
        a, b = arc(*up, 57, 0, 212, 50), arc(*lo, 60, 32, -180, 50)
        (px, py), (qx, qy) = a[-1], b[0]
        c = [(px, py), (px + 19, py + 30), (qx - 19, qy - 30), (qx, qy)]
        spine = [tuple(sum(w * p[i] for w, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3), c, strict=True)) for i in (0, 1))
                 for t in (j / 24 for j in range(1, 24))]  # fmt: skip
        pen([*a, *spine, *b])

    def ring(cx, cy=214.5):
        disc(cx, cy, 152)
        disc(cx, cy, 104, 0)

    ring(663, 217)  # C first: its mouth is wiped before the neighbours are drawn
    poly((663, 150), (840, 150), (840, 291), (663, 291), ink=0)
    # D
    poly((107, TOP), (208, TOP), *reversed(arc(208, 217, 145, -90, 90)), (208, LOW), (107, LOW))
    poly((154, 118), (208, 118), *reversed(arc(208, 217, 99, -90, 90)), (208, 316), (154, 316), ink=0)
    e(360)
    s(807)
    poly((950, TOP), (1004, TOP), (1063, 201), (1121, TOP), (1177, TOP), (1086, 258), (1086, LOW), (1038, LOW), (1038, 258))
    s(1156)
    bar(1316, TOP, 1470, 113)
    bar(1370, TOP, 1418, LOW)
    e(1478)
    m = 1620
    poly(*((m + x, y) for x, y in ((9, TOP), (80, TOP), (160, 272), (242, TOP), (312, TOP), (312, LOW), (263, LOW),
                                   (263, 145), (177, LOW), (145, LOW), (57, 145), (57, LOW), (9, LOW))))  # fmt: skip
    for q in (m, m + 499):  # each 2 on its own sheet, trimmed square at its foot, then laid down
        one = art.Image.new("L", im.size, 0)
        g, cx, cy = art.ImageDraw.Draw(one), q + 574, 160
        stroke(g, at([(cx - 72.5, 174), *arc(cx, cy, 72.5, 180, -42, 60), (q + 478, 375)]), PEN * k, 1)
        g.polygon(at([(q + 478, 315), (q + 672, 315), (q + 672, LOW), (q + 478, LOW)]), fill=255)
        (x1, y1), (x2, y2) = at([(q + 478, TOP - 12), (q + 672, LOW)])
        keep = art.Image.new("L", im.size, 0)
        keep.paste(one.crop((round(x1), 0, round(x2), round(y2))), (round(x1), 0))
        im.paste(ImageChops.lighter(im, keep))
    for q in (m, m + 499):  # the noughts last: trimming a 2 must not bite the one before it
        ring(q + 825)
    im = im.resize((w // 3, h // 3), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*WHITE, 0))
    out.putalpha(im)
    return out


def see_digital(h):
    """The word mark as printed on the header: white blocks, the letters left open."""
    return digital(h, WHITE, (*WHITE, 0))


def line(items, w, h, ppm=16, cap=3.1, spec=BOLD, ink=WHITE):
    """Words at (x mm from the left, anchor) on one see-through strip."""
    im = va.canvas(w, h, ppm, (*ink, 0))
    for s, x, y, a in items:
        va.put(im, va.word(s, cap, ppm, ink, spec, 0.96), x, y, ppm, a)
    return im


def leader(w, h, way, ppm=16):
    """The thin line from a word to the lock: a short leg on its left end, 'd'own, 'u'p or none."""
    im = va.canvas(w, h, ppm, (*WHITE, 0))
    d = art.ImageDraw.Draw(im)
    t = 0.75 * ppm
    y = {"d": 0, "u": h * ppm - t, "-": (h * ppm - t) / 2}[way]
    d.rectangle((0, y, w * ppm, y + t), fill=(*WHITE, 255))
    if way != "-":
        d.rectangle((0, 0, t, h * ppm), fill=(*WHITE, 255))
    return im


def rating(ppm=13):
    """97 x 19.6 mm label; captions printed, values typed in thinner. The values are read from the same label on
    the rack's rear top rail, where they are legible; the serial number is left blank."""
    im = va.canvas(97, 19.6, ppm, (*PAPER, 255))
    im.alpha_composite(digital(round(6.6 * ppm), (24, 24, 24), (*PAPER, 255)), (round(1.2 * ppm), round(1.4 * ppm)))
    for s, x, y, c, a in (("VOLT", 24.5, 11.4, 1.5, "r"), ("HZ", 21.3, 16, 1.5, "r"), ("PH", 39, 7.2, 1.5, "l"),
                          ("WIRE", 39, 11.4, 1.5, "l"), ("CAB", 60, 11.4, 1.5, "l"), ("AMP", 39, 16, 1.5, "l"),
                          ("SN", 49, 16, 1.5, "l"), ("MODEL", 48.5, 7, 2.5, "l")):  # fmt: skip
        va.put(im, va.word(s, c, ppm, INK), x, y, ppm, a)
    for s, x, y, c, a in (("120", 14, 11.4, 1.9, "r"), ("60", 14, 16, 1.9, "r"), ("1", 37, 7.2, 1.9, "r"), ("2", 37, 11.4, 1.9, "r"),
                          ("10", 37, 16, 1.9, "r"), ("+GRD", 48.5, 11.4, 1.7, "l"), ("KS10-AA", 66, 7, 2.0, "l")):  # fmt: skip
        va.put(im, va.word(s, c, ppm, (112, 112, 116)), x, y, ppm, a)
    return im


def approval(ppm=13):
    """Black label left of the rating plate: CSA mark and the word mark."""
    bg = (52, 52, 57)
    im = va.canvas(31, 14, ppm, (*bg, 255))
    d = art.ImageDraw.Draw(im)
    d.arc((1.2 * ppm, 3 * ppm, 7.8 * ppm, 9.6 * ppm), 40, 320, fill=PAPER, width=round(0.7 * ppm))
    va.put(im, va.word("SA", 2.2, ppm, PAPER, BOLD, 0.8), 5.0, 6.3, ppm, "c")
    im.alpha_composite(digital(round(5.8 * ppm), PAPER, (*bg, 255)), (round(11.6 * ppm), round(3.2 * ppm)))
    return im


def pouch(ppm=6):
    """User information card (75 x 130 mm) in its clear sleeve, 83 x 134 with the sleeve's edge, which only
    glints. The grey small print is partly hidden by glare in the photo: its missing words are filled in."""
    im = va.canvas(83, 134, ppm, (205, 205, 205, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0.3 * ppm, 17 * ppm, 82.6 * ppm, 133.6 * ppm), 4 * ppm, fill=(170, 170, 172, 50), outline=(196, 196, 196, 150), width=round(0.9 * ppm))
    x0, y0, x1, y1 = 4, 1, 79, 131
    d.rectangle((x0 * ppm, y0 * ppm, x1 * ppm, y1 * ppm), fill=(226, 225, 220, 255))
    d.rectangle((x0 * ppm, y0 * ppm, x1 * ppm, 19.5 * ppm), fill=(205, 128, 100, 255))
    t = va.word("Important", 11, ppm * 3, (240, 238, 232), "Helvetica:bold:italic", 1.0)
    fat = t.getchannel("A").filter(ImageFilter.MaxFilter(2 * round(0.42 * ppm * 1.5) + 1))
    t = art.Image.new("RGBA", t.size, (240, 238, 232, 0))
    t.putalpha(fat)
    box = t.getbbox()
    t = t.crop(box).resize((round(70.5 * ppm), round(14.4 * ppm)), art.Image.LANCZOS)
    im.alpha_composite(t, (round(6.2 * ppm), round(3.4 * ppm)))
    for i, s in enumerate(("User", "Information")):
        va.put(im, va.word(s, 3.0, ppm, (70, 70, 74)), 21.5, 25.5 + 5.2 * i, ppm)
    for i, s in enumerate(("This booklet contains important infor-", "mation about installation, mainte-", "nance and use of this equipment.")):
        va.put(im, va.word(s, 1.5, ppm, (150, 149, 146)), 21.5, 40.5 + 3.3 * i, ppm)
    for i, s in enumerate(("This booklet must be kept with the", "equipment.")):
        va.put(im, va.word(s, 1.6, ppm, (90, 90, 92)), 21.5, 52.2 + 3.3 * i, ppm)
    im.alpha_composite(digital(round(6 * ppm), (40, 40, 42), (226, 225, 220, 255)), (round(21.5 * ppm), round(110 * ppm)))
    return im


def tape(s, ppm=18):
    """Embossed black label tape with white letters."""
    im = va.canvas(3.4 * len(s) + 2, 5, ppm, (14, 14, 15, 255))
    for i, ch in enumerate(s):
        va.put(im, va.word(ch, 2.5, ppm, WHITE, BOLD), 2.6 + 3.4 * i, 2.5, ppm, "c")
    return im


def zif(ppm=14):
    """Contact field of a Massbus connector: three bars, each two rows of eighteen, 60 x 27 mm."""
    im = va.canvas(60, 27, ppm, (28, 28, 30, 255))
    d = art.ImageDraw.Draw(im)
    for b in range(3):
        y = 2.4 + 8.1 * b
        d.rectangle((0.6 * ppm, y * ppm, 59.4 * ppm, (y + 6.2) * ppm), fill=(10, 10, 11, 255))
        d.line((0, (y - 0.7) * ppm, 60 * ppm, (y - 0.7) * ppm), fill=(62, 62, 66, 255), width=round(0.4 * ppm))
        for r in range(2):
            for c in range(18):
                x, v = 2.6 + 3.22 * c, y + 0.9 + 2.7 * r
                d.rectangle((x * ppm - 0.45 * ppm, (v - 0.35) * ppm, (x + 2.1) * ppm, (v + 2.15) * ppm), fill=(44, 44, 47, 255))
                d.rectangle((x * ppm, v * ppm, (x + 1.65) * ppm, (v + 1.75) * ppm), fill=(3, 3, 3, 255))
                d.rectangle(((x + 0.6) * ppm, (v + 0.6) * ppm, (x + 1.1) * ppm, (v + 1.2) * ppm), fill=(110, 88, 44, 255))
    return im


def dface(ppm=22):
    """25 sockets, 13 over 12, on dark insulation."""
    im = va.canvas(38.4, 8.4, ppm, (30, 58, 52, 255))
    d = art.ImageDraw.Draw(im)
    for n, y in ((13, 2.8), (12, 5.6)):
        for i in range(n):
            x = 19.2 + (i - (n - 1) / 2) * 2.77
            d.ellipse(((x - 0.8) * ppm, (y - 0.8) * ppm, (x + 0.8) * ppm, (y + 0.8) * ppm), fill=(150, 124, 62, 255))
            d.ellipse(((x - 0.5) * ppm, (y - 0.5) * ppm, (x + 0.5) * ppm, (y + 0.5) * ppm), fill=(4, 4, 4, 255))
    return im


def outlet(ppm=12):
    """NEMA 5-20 face, earth hole up: 33.5 x 28.5 mm."""
    im = va.canvas(33.5, 28.5, ppm, (26, 26, 28, 0))
    d = art.ImageDraw.Draw(im)

    def hole(x0, y0, x1, y1):
        d.rectangle((x0 * ppm, y0 * ppm, x1 * ppm, y1 * ppm), fill=(2, 2, 2, 255))

    hole(9.4, 13.4, 11.6, 22.4)  # hot
    hole(21.6, 13.4, 23.8, 22.4)  # neutral, with its side slot
    hole(17.2, 16.8, 23.8, 19.0)
    d.pieslice((14.0 * ppm, 4.2 * ppm, 19.5 * ppm, 10.6 * ppm), 180, 360, fill=(2, 2, 2, 255))
    hole(14.0, 7.2, 19.5, 9.4)
    return im


def off(ppm=20):
    return line([("OFF", 3, 1.6, "c")], 6, 3.2, ppm, 2.0)


def strip861(ppm=6):
    """Legend strip of the 861C power control, 443 x 19 mm."""
    im = va.canvas(443, 19, ppm, (*BLACK, 255))
    d = art.ImageDraw.Draw(im)
    lw = round(0.7 * ppm)

    def frame(x0, x1):
        d.rounded_rectangle((x0 * ppm, 1 * ppm, x1 * ppm, 18 * ppm), 2.4 * ppm, outline=PAPER, width=lw)

    frame(1, 155)
    frame(350, 442)
    d.line((1 * ppm, 7.2 * ppm, 155 * ppm, 7.2 * ppm), fill=PAPER, width=lw)
    d.line((350 * ppm, 7.2 * ppm, 442 * ppm, 7.2 * ppm), fill=PAPER, width=lw)
    d.rectangle((157 * ppm, 0.6 * ppm, 164.5 * ppm, 18.4 * ppm), fill=(*PAPER, 255))
    va.put(im, va.word("dec", 5.2, ppm, INK).rotate(90, expand=True), 160.8, 9.5, ppm, "c")
    small = [("SWITCHED", 77, 4.3), ("UNSWITCHED", 396, 4.3), ("REMOTE", 257, 4.4), ("ON", 257, 8.8), ("OFF", 274, 8.8),
             ("LOCAL", 291, 4.4), ("ON", 291, 8.8)]  # fmt: skip
    for x, n in ((26, "TWO"), (64, "TWO"), (102, "ONE"), (140, "ONE"), (379, "TWO"), (418, "ONE")):
        small += [("CIRCUIT", x, 10.2), (n, x, 14.4)]
    for s, x, y in small:
        va.put(im, va.word(s, 2.6, ppm, PAPER, BOLD), x, y, ppm, "c")
    for x in (257, 274, 291):
        d.rectangle(((x - 0.35) * ppm, 12 * ppm, (x + 0.35) * ppm, 17 * ppm), fill=(*PAPER, 255))
    for i, s in enumerate(("POWER CONTROL 861C", "INPUT 120V 50-60 HZ", "2 POLE 3 WIRE 24A")):
        va.put(im, va.word(s, 2.9, ppm, PAPER, BOLD), 167, 4.2 + 5 * i, ppm)
    return im


def rail(ppm=3):
    """Five rack units of EIA holes on a see-through strip: 5/8, 5/8, 1/2 in."""
    im = va.canvas(20, 222.25, ppm, (12, 11, 8, 0))
    d = art.ImageDraw.Draw(im)
    for u in range(5):
        for j, dz in enumerate((6.35, 22.225, 38.1)):
            z = u * 44.45 + dz
            d.ellipse((2.6 * ppm, (z - 3.6) * ppm, 9.8 * ppm, (z + 3.6) * ppm), fill=(12, 11, 8, 255))
    return im


def plain(path):
    """One patch a colour; `commodore.swatch` points faces at them."""
    im = art.Image.new("RGB", (16 * len(FLAT), 16))
    d = art.ImageDraw.Draw(im)
    out = {}
    for i, (n, c) in enumerate(FLAT.items()):
        d.rectangle((16 * i, 0, 16 * i + 15, 15), fill=c)
        out[n] = ((i + 0.5) / len(FLAT), 0.5)
    im.save(path)
    return out


def chromate(path, w=256, h=1024):
    """Tile of yellow-chromated zinc: pale gold with soft pink and green patches drawn out along the rail, as in C2 and C6.
    Repeats on all sides."""
    r = random.Random(20)

    def noise(nx, ny):
        g = art.Image.new("L", (nx, ny))
        g.putdata([r.randrange(256) for _ in range(nx * ny)])
        big = art.Image.new("L", (3 * nx, 3 * ny))
        for i in range(9):
            big.paste(g, (i % 3 * nx, i // 3 * ny))
        return big.resize((3 * w, 3 * h), art.Image.BICUBIC).crop((w, h, 2 * w, 2 * h)).tobytes()

    hue, fine, light = noise(3, 7), noise(8, 26), noise(16, 40)
    stops = ((198, 205, 160), (207, 204, 150), (212, 201, 146), (214, 194, 150), (212, 180, 158))
    px = []
    for a, b, c in zip(hue, fine, light, strict=True):
        t = min(max((0.72 * a + 0.28 * b - 128) / 128 * 0.95 + 0.5, 0.0), 0.999) * 4
        i = int(t)
        g = 0.94 + 0.12 * c / 255
        px.append(tuple(round(min((p + (q - p) * (t - i)) * g, 255)) for p, q in zip(stops[i], stops[i + 1], strict=True)))
    im = art.Image.new("RGB", (w, h))
    im.putdata(px)
    im.save(path)


def artwork(a):
    at = art.Atlas(4096, 2048)
    out = {}

    def add(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    for n, pic in (("rail", rail()), ("pouch", pouch()), ("zif", zif()), ("outlet", outlet()), ("rating", rating()),
                   ("dface", dface()), ("dec2020", decsystem()), ("approval", approval()), ("digital", see_digital(round(37.8 * 9)))):
        add(n, pic)  # tall ones first: the atlas packs in shelves
    add("strip861", strip861())
    for s in ("KLINIK", "CTY", "LP", "TAPE", "DISK"):
        add("t_" + s, tape(s))
    add("lights", line([("STATE", 6, 2, "c"), ("FAULT", 48.5, 2, "c"), ("POWER", 91, 2, "c"), ("REMOTE", 133.5, 2, "c")], 144, 4))
    add("switches", line([("BOOT", 8, 2, "c"), ("LOCK", 31.2, 2, "c"), ("RESET", 54.4, 2, "c"), ("POWER", 77.7, 2, "c")], 87, 4))
    add("remote", line([("REMOTE", 13, 2.1, "c"), ("DIAGNOSIS", 13, 7.1, "c")], 26, 9.2))
    for n, s in (("disable", "DISABLE"), ("protect", "PROTECT"), ("enable", "ENABLE")):
        add(n, line([(s, 0, 2, "l")], 22, 4))
    add("lead_d", leader(17.2, 2.0, "d"))
    add("lead_u", leader(17.2, 2.0, "u"))
    add("lead_p", leader(2.8, 0.8, "-"))
    add("one", line([("1", 1.5, 2, "c")], 3, 4))
    add("zero", line([("0", 1.5, 2, "c")], 3, 4))
    add("off", off())
    add("noload", line([("NOT FOR EXTERNAL LOADS", 0, 2, "l")], 60, 4, 10, 2.4, "Helvetica", INK))
    at.im.save(f"{a}/ks10_decals.png")
    chromate(f"{a}/ks10_chromate.png")
    out["flat"] = plain(f"{a}/ks10_plain.png")
    return out
