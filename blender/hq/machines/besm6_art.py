"""Printed matter of the BESM-6: label strips over the rows of cards, the ends of the cards with their lamps, key tops, varnished wood and plain
colours on one sheet; the engraving of the desks on another (besm6_prints.py). All drawn here."""

import math
import random

from art import Image, ImageDraw
from machines import besm6_layout as lay
from machines import besm6_prints as prints
from machines.besm6_glyphs import write

SIZE = 4096
KS = 3.2  # pixels a millimetre on the strips
KC = 6.8  # on the card ends
# colour, roughness, metalness
FLAT = {
    "bm_pale": ("#a4a8a1", 0.5, 0.0), "bm_grey": ("#5b5a5b", 0.55, 0.0), "bm_black": ("#1b1b1d", 0.45, 0.0), "bm_void": ("#0b0b0c", 0.9, 0.0),
    "bm_steel": ("#b9bab8", 0.3, 0.9), "bm_dull": ("#a3a4a0", 0.4, 0.25), "bm_card": ("#3b3b3d", 0.6, 0.2), "bm_mesh": ("#5b4029", 0.5, 0.3),
    "bm_lens": ("#99949a", 0.12, 0.0), "bm_wood": ("#683719", 0.3, 0.0), "bm_edge": ("#46241a", 0.35, 0.0), "bm_red": ("#8d5a52", 0.6, 0.0), "bm_brass": ("#8a6a42", 0.4, 0.5),
    "bm_g": ("#2c7a63", 0.4, 0.0), "bm_b": ("#1e5f9c", 0.4, 0.0), "bm_y": ("#d3c63c", 0.4, 0.0), "bm_o": ("#dd7a22", 0.4, 0.0),
    "bm_c": ("#e6d3b3", 0.4, 0.0), "bm_w": ("#ebe9e6", 0.4, 0.0), "bm_k": ("#222224", 0.4, 0.0), "bm_glint": ("#cfd2cc", 0.4, 0.0), "bm_seam": ("#4a4b48", 0.7, 0.0),
}  # fmt: skip
# large words on the strips: (strip, x from the middle, height, spread to, half of the strip: 0 upper, 1 lower, text)
WORDS = (
    ((0, -172, 13, 28, 1, "РП"), (0, -105, 13, 24, 1, "РЗ"), (0, 63, 13, 36, 1, "РП"), (1, -168, 13, 28, 0, "РП"), (1, -97, 13, 24, 0, "РЗ"), (1, 72, 13, 36, 0, "РП"), (1, -154, 17, 124, 1, "БРЧ"),
     (2, -154, 16, 124, 0, "БРС"), (2, -154, 17, 124, 1, "БРЗ"), (3, -159, 16, 124, 0, "БРЗ")),
    ((0, -381, 15, 32, 1, "М"), (0, 200, 15, 32, 1, "М"), (1, -381, 15, 32, 0, "М"), (1, 201, 15, 32, 0, "М"), (1, -417, 14, 78, 1, "БАЗ"), (2, -419, 14, 78, 0, "БАЗ"), (3, -101, 14, 32, 1, "М")),
    (),
    ((0, -497, 14, 46, 1, "БС"), (0, 162, 14, 78, 1, "Б~С"), (1, -500, 14, 46, 0, "БС"), (1, 157, 14, 80, 0, "Б~С"), (2, 32, 13, 88, 1, "БЛУС"), (3, 20, 13, 88, 0, "БЛУС"), (3, -484, 14, 66, 1, "БСЛ")),
)  # fmt: skip

BITS = (29, 41)  # arithmetic unit, over the lowest cards: first place from the left, first number


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def label_strip(cab, n, h, seed):
    """One strip: a cell for each slot with its number (75 at the left), frames round groups of cells, and what fills them as mere strokes."""
    r = random.Random(seed)
    w = lay.SLOTS * lay.PITCH
    im = Image.new("RGB", (round(w * KS), round(h * KS)), (214, 203, 182))
    d = ImageDraw.Draw(im)
    if cab == 2:  # the right hand two thirds are of yellowed paper
        d.rectangle((im.width * 0.34, 0, im.width, im.height), fill=(212, 184, 132))
    elif cab == 0:
        d.rectangle((0, 0, im.width, im.height), fill=(204, 190, 162))
    line, faint = (112, 100, 86), (166, 152, 130)
    p = lay.PITCH * KS
    if h < 12:
        for i in range(lay.SLOTS):
            d.line((i * p, 0, i * p, im.height), fill=faint)
            write(d, str(lay.SLOTS - i), (i + 0.5) * p, im.height / 2, 2.6 * KS, (90, 80, 74))
        return im
    half = 2 if h > 45 else 1
    rh = im.height / half
    if half == 2:
        d.line((0, im.height / 2, im.width, im.height / 2), fill=line, width=2)
    for j in range(half):
        words = [q for q in WORDS[cab] if q[0] == n and (half == 1 or q[4] == j)]
        y0 = j * rh
        i = 0
        while i < lay.SLOTS:
            if (cab, n, j) == (2, 3, 1) and i == BITS[0]:  # bit numbers of the mantissa, read in a photo; thicker lines after every third
                for c in range(BITS[1]):
                    x, bit = (i + c) * p, BITS[1] - c
                    d.line((x, y0 + 2, x, y0 + rh - 3), fill=line if bit % 3 == 0 or c == 0 else faint, width=3 if bit % 3 == 0 or c == 0 else 1)
                    write(d, str(lay.SLOTS - i - c), x + p / 2, y0 + rh * 0.2, 2.5 * KS, (92, 82, 76))
                    write(d, f"{bit}Р", x + p / 2, y0 + rh * 0.62, 3.2 * KS, (72, 62, 58), 0.14)
                i += BITS[1]
                continue
            span = min(r.choice((1, 1, 2, 3, 3, 4, 6, 9)), lay.SLOTS - i)
            if (cab, n, j) == (2, 3, 1) and i < BITS[0]:
                span = min(span, BITS[0] - i)
            x0, x1 = i * p, (i + span) * p
            d.rectangle((x0, y0 + 2, x1, y0 + rh - 3), outline=line if span > 1 else faint)
            clear = not any(abs((x0 + x1) / 2 / KS - w / 2 - q[1]) < q[3] / 2 + (x1 - x0) / 2 / KS for q in words)
            for c in range(span):
                x = (i + c + 0.5) * p
                ink = (168, 74, 60) if r.random() < 0.08 else (92, 82, 76)
                write(d, str(lay.SLOTS - i - c), x, y0 + rh * (0.2 if clear else 0.12), 2.5 * KS, ink)
                if clear and r.random() < 0.72:
                    for q in range(r.choice((1, 2))):
                        a = r.uniform(3.4, 5.4) * KS
                        y = y0 + rh * (0.5 + 0.24 * q)
                        d.line((x - a, y, x + a, y), fill=(124, 112, 100), width=round(1.7 * KS))
                        for b in range(1, 4):
                            t = x - a + 2 * a * b / 4
                            d.line((t, y - 4, t, y + 4), fill=(204, 192, 170), width=2)
            i += span
    for _, x, cap, wide, j, s in (q for q in WORDS[cab] if q[0] == n):
        y = rh * (j + 0.58) if half == 2 else rh * 0.62
        write(d, s, (x + w / 2) * KS, y, cap * KS, (48, 40, 38), 0.12, width=wide * KS)
    return im


def lens(d, x, y, r):
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(20, 20, 21))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(88, 86, 80))
    d.ellipse((x - r * 0.5, y - r * 0.6, x + r * 0.2, y), fill=(150, 148, 140))


def loose_lens():
    """The same dark lens for the lamps that are parts of their own (besm6_live.py)."""
    im = Image.new("RGB", (32, 32), (88, 86, 80))
    lens(ImageDraw.Draw(im), 15.5, 15.5, 15)
    ImageDraw.Draw(im).rectangle((0, 0, 0, 0), fill=(88, 86, 80))
    return im


def card(kind, seed):
    """End of one card: cast grey frame, notched above and below. All lamps are dark."""
    r = random.Random(seed)
    w, h = round(lay.CARD_W * KC), round(lay.CARD_H * KC)
    g = 54 + r.randint(-8, 10)
    im = Image.new("RGB", (w, h), (g, g, g + 2))
    d = ImageDraw.Draw(im)
    for _ in range(260):  # the grain of the casting
        x, y, t = r.randrange(w), r.randrange(h), r.randint(-10, 12)
        d.line((x, y, x + r.randint(0, 5), y + r.randint(4, 30)), fill=(g + t,) * 3)
    d.line((1, 0, 1, h), fill=(g + 34,) * 3, width=3)
    d.line((w - 2, 0, w - 2, h), fill=(g - 34,) * 3, width=3)
    void = (12, 12, 13)
    for y0, y1 in ((0, 3.6), (149.4, 153)):
        d.rectangle((3.9 * KC, y0 * KC, 9.1 * KC, y1 * KC), fill=void)
    cx = w / 2
    if kind == "U":
        word = r.choice(("У", "У", "У", "УР", "УР", "УИП", "СМ"))
        write(d, word, cx, 12.6 * KC, 4.6 * KC, (205, 204, 198), 0.15, width=(3.2 if len(word) == 1 else 7.6) * KC)
        for i in range(4):
            lens(d, cx, lay.LENSES["U"][0][i] * KC, 2.2 * KC)
            y = (38 + 31 * i) * KC
            a, b = 4.9 * KC, 10 * KC
            tone = (116, 119, 119) if r.random() < 0.75 else (124, 116, 98)
            d.rounded_rectangle((cx - a, y - b, cx + a, y + b), a, fill=tone, outline=(40, 40, 42), width=2)
            d.rounded_rectangle((cx - a * 0.5, y - b * 0.66, cx + a * 0.5, y + b * 0.66), a * 0.5, fill=(74, 72, 64))
            for t in (-0.36, 0, 0.36):
                d.line((cx - a * 0.4, y + t * b, cx + a * 0.4, y + t * b), fill=(186, 178, 150), width=3)
            write(d, "П" + str(4 - i), cx - a * 0.74, y, 1.5 * KC, (30, 30, 32), 0.2, width=3)
        y = 143 * KC
        d.ellipse((cx - 2.5 * KC, y - 2.5 * KC, cx + 2.5 * KC, y + 2.5 * KC), fill=(150, 150, 148), outline=(28, 28, 30), width=3)
        d.ellipse((cx - 1.1 * KC, y - 1.1 * KC, cx + 1.1 * KC, y + 1.1 * KC), fill=(56, 56, 58))
    else:
        write(d, r.choice(("СМ", "УР", "У")), cx, 12.6 * KC, 4.6 * KC, (190, 189, 184), 0.15, width=7 * KC)
        for y0, y1 in ((17.4, 73), (79, 134.7)):  # two pale plates with four lamps and four small sockets each
            d.rounded_rectangle((1.6 * KC, y0 * KC, 11.4 * KC, y1 * KC), 1.6 * KC, fill=(74 + g // 8, 81 + g // 8, 84 + g // 8), outline=(40, 41, 43), width=2)
        for i, v in enumerate(lay.LENSES["P"][0]):
            lens(d, cx, v * KC, 2 * KC)
            y = (v - 6.4 if i < 4 else v + 6.6) * KC  # the sockets, numbered 4 to 1 in each plate
            d.ellipse((cx - 1.1 * KC, y - 1.1 * KC, cx + 1.1 * KC, y + 1.1 * KC), fill=(42, 43, 45), outline=(120, 124, 124), width=2)
            write(d, str(4 - i % 4), cx + 2.9 * KC, y, 1.7 * KC, (34, 35, 38), 0.2)
        y = 143 * KC
        d.ellipse((cx - 3.2 * KC, y - 3.2 * KC, cx + 3.2 * KC, y + 3.2 * KC), fill=(166, 166, 162), outline=(28, 28, 30), width=3)
        d.ellipse((cx - 1.9 * KC, y - 1.9 * KC, cx + 1.9 * KC, y + 1.9 * KC), fill=(30, 30, 32))
    return im


def cap(colour, word):
    im = Image.new("RGB", (80, 80), rgb(FLAT["bm_" + colour][0]))
    d = ImageDraw.Draw(im)
    ink = {"g": (206, 214, 200), "k": (206, 204, 198), "b": (22, 52, 92)}.get(colour, (52, 44, 42))
    if word.startswith("#"):  # two lines of lettering nobody can read in the photos
        n = int(word[1:])
        for i in range(n):
            y = 32 + 20 * i if n > 1 else 38
            d.line((14, y, 66, y), fill=ink, width=11)
            for t in (24, 36, 47, 57):
                d.line((t, y - 6, t, y + 6), fill=im.getpixel((2, 2)), width=3)
    elif word:
        write(d, word, 40, 36, 30, ink, 0.17, width=min(60, 17 * len(word) + 6))
    return im


def wood(w, h):
    """Varnished board, its long side downward."""
    r = random.Random(6)
    im = Image.new("RGB", (w, h))
    px = im.load()
    ph = [(r.uniform(0.05, 0.9), r.uniform(0, 6), r.uniform(0.3, 1)) for _ in range(14)]
    for y in range(h):
        for x in range(w):
            u = x + 6 * math.sin(y / 260) + 2 * math.sin(y / 90 + x / 60)
            v = sum(a * math.sin(u * f + p) for f, p, a in ph) / 5
            k = 1 + 0.07 * v + 0.03 * math.sin(y / 97 + 2 * v) + r.uniform(-0.03, 0.03)
            px[x, y] = tuple(max(0, min(255, round(c * k))) for c in (92, 50, 31))
    return im


def artwork(a):
    sheet = Image.new("RGB", (SIZE, SIZE), (90, 90, 90))
    shine = Image.new("RGB", (SIZE, SIZE), (255, 140, 0))
    out = {"strips": [], "cards": {"U": [], "P": []}, "caps": {}}

    def add(im, x, y, rough, metal=0.0, inset=0.0):
        assert x + im.width <= SIZE and y + im.height <= SIZE, (x, y, im.size)
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + im.width, y + im.height))
        return ((x + inset) / SIZE, 1 - (y + im.height - inset) / SIZE, (x + im.width - inset) / SIZE, 1 - (y + inset) / SIZE)

    y = 2
    for cab in range(4):
        row = []
        for n, (z0, z1) in enumerate(lay.STRIPS):
            im = label_strip(cab, n, z1 - z0, 10 * cab + n)
            row.append(add(im, 2, y, 0.55))
            y += im.height + 3
        out["strips"].append(row)
    x = 2
    for kind, count, n in (("U", 26, 4), ("P", 16, 9)):
        for i in range(count):
            im = card(kind, 100 * n + i)
            out["cards"][kind].append(add(im, x, y, 0.5, 0.1, 0.5))
            x += im.width + 3
    y += im.height + 4
    out["lens"] = add(loose_lens(), 3630, 1420, 0.5, 0.1)
    out["wood"] = add(wood(440, 1240), 3630, 2, 0.24, 0, 2)
    flat = {}
    for i, (n, (c, rough, metal)) in enumerate(FLAT.items()):
        q = add(Image.new("RGB", (40, 40), rgb(c)), 3630 + 44 * (i % 10), 1260 + 44 * (i // 10), rough, metal)
        flat[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    x = 2
    from machines import besm6_keys as keys

    for colour, word in sorted({(k[3], k[4]) for k in keys.table()}):
        if x + 84 > SIZE:
            x, y = 2, y + 84
        out["caps"][colour + word] = add(cap(colour, word), x, y, 0.4, 0, 1)
        x += 84
    sheet.save(f"{a}/besm6_print.png")
    shine.save(f"{a}/besm6_shine.png")
    out["decals"] = prints.artwork(f"{a}/besm6_decal.png")
    return out | {"flat": flat}
