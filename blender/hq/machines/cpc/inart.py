"""Artwork for the inside of the CPC 6128 (Pillow only): both faces of the main board, the labels of the chips and small parts, the
control board of the disc drive. Drawn from layout.py; colours by eye from the photos named in sources.md. No serial numbers."""

import random

import art
import bits
from machines.c64.art import face
from machines.c64.inside_art import rotated, strip
from machines.cpc import art as cpc_art
from machines.cpc import layout as lay

K = 1.3  # board picture: pixels per layout pixel, 9.1 a millimetre
MASK, POUR, LINE, SILK = (17, 86, 73), (47, 136, 82), (38, 122, 98), (206, 224, 212)
PAD, DIM = (204, 206, 190), (120, 140, 118)
UNDER = 0.5  # the solder side is drawn this much smaller, below the top side
PATCHES = bits.PATCHES | {
    "disc": (206, 92, 52), "resistor": (200, 138, 92), "socket": (24, 24, 26), "white": (222, 218, 200), "cream": (206, 200, 176), "navy": (30, 38, 62),
    "blue": (44, 54, 150), "violet": (104, 92, 190), "film": (138, 142, 132), "washer": (204, 104, 66), "tan": (178, 168, 146), "yellow": (222, 196, 40),
    "red": (190, 40, 44), "orange": (214, 92, 44), "greywire": (128, 122, 116), "phenolic": (72, 44, 40), "rubber": (24, 24, 25), "brass": (176, 142, 78),
    "pcbedge": (74, 128, 84), "steelgrey": (150, 153, 152), "silver": (188, 190, 188), "green": (36, 120, 70), "amber": (150, 96, 48), "can": (168, 170, 168),
    "brown": (112, 70, 46)}  # fmt: skip


def word(im, xy, s, px, ink, turn=0, name="BarlowSemi-Medium.ttf", anchor="mm"):
    f = face(name, px)
    if not turn:
        art.ImageDraw.Draw(im).text(xy, s, font=f, fill=ink, anchor=anchor)
        return
    t = art.Image.new("L", (round(f.getlength(s)) + 12, round(px * 1.5)), 0)
    art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
    t = t.rotate(turn, expand=True)
    im.paste(ink, (round(xy[0] - t.width / 2), round(xy[1] - t.height / 2)), t)


def pins():
    """Every pin of the chips: (x, y, first of its chip)."""
    out = []
    for _, _, x, y, n, wide, _ in lay.CHIPS:
        half = 53.3 if wide else 26.7
        for i in range(n // 2):
            q = x + (i - (n / 2 - 1) / 2) * 17.78
            out += [(q, y + half, i == 0), (q, y - half, False)]
    return out


def leads():
    """Pads of the small parts, the headers and the edge connectors."""
    out = []
    for _, x, y, t in lay.AXIAL:
        out += [(x + s * 40 * (not t), y + s * 40 * t) for s in (-1, 1)]
    out += [(x, y + s * 17) for x, y, _ in lay.DISCS for s in (-1, 1)] + [
        (x + s * 17, y) for x, y, _ in lay.FLAT for s in (-1, 1)
    ]
    out += [(x + s * 9, y) for x, y, _, _ in lay.CANS for s in (-1, 1)] + [
        (x + s * 9, y) for x, y in lay.TO92 for s in (-1, 0, 1)
    ]
    for x, y, ln in lay.SIPS:
        n = round(ln / 2.54)
        out += [(x + (i - (n - 1) / 2) * 17.78, y) for i in range(n)]
    out += [(1951 + (i - 6) * 17.78, 199 + s * 9) for i in range(13) for s in (-1, 1)]
    out += [(276, 697 + i * 19.8) for i in range(10)] + [(256, 697 + i * 19.8) for i in range(10)]
    for x, _, _, n in lay.EDGES:
        out += [(lay.px(x) + (i - (n - 1) / 2) * 17.78 + dx, y) for i in range(n) for dx, y in ((0, 88), (8, 116))]
    return out


def board(out):
    rnd = random.Random(6128)
    w, h = round(lay.BW * K), round(lay.BH * K)
    im = art.Image.new("RGB", (w, h + round(h * UNDER)), MASK)
    d = art.ImageDraw.Draw(im)

    def P(p):
        return (p[0] * K, p[1] * K)

    def rect(x0, y0, x1, y1, **kw):
        d.rectangle((*P((x0, y0)), *P((x1, y1))), **kw)

    def line(pts, wide=3.2, c=LINE):
        d.line([P(p) for p in pts], fill=c, width=max(1, round(wide * K)), joint="curve")

    def dot(x, y, r=6.0, ring=DIM, core=PAD):
        d.ellipse((*P((x - r, y - r)), *P((x + r, y + r))), fill=ring)
        d.ellipse((*P((x - r * 0.7, y - r * 0.75)), *P((x + r * 0.6, y + r * 0.55))), fill=core)

    # copper areas along the edges
    for r in ((105, 60, 210, 105), (105, 72, 215, 130), (528, 60, 727, 118), (600, 110, 690, 225), (270, 150, 372, 232), (1195, 60, 1262, 120),
              (1240, 33, 1520, 130), (1640, 33, 1750, 135), (1660, 72, 1750, 160), (2067, 72, 2122, 225), (1395, 105, 1520, 215), (222, 1072, 2215, 1115),
              (222, 925, 322, 1115), (2168, 225, 2215, 1115), (12, 225, 44, 915), (12, 893, 215, 915), (1380, 1060, 1560, 1115), (1545, 910, 1640, 1115),
              (1745, 905, 1790, 1115), (1790, 1040, 1870, 1115), (0, 225, 60, 300)):  # fmt: skip
        rect(*r, fill=POUR)
    d.polygon([P(p) for p in ((1470, 975), (1545, 910), (1640, 925), (1640, 1090), (1470, 1090))], fill=POUR)
    rect(1395, 1000, 1465, 1072, fill=MASK)
    rect(1650, 1040, 1756, 1085, fill=MASK)
    # traces
    gaps = [(345, 8, 960, 1160), (318, 6, 1390, 1600), (440, 7, 960, 1000), (655, 5, 330, 540), (655, 3, 700, 1000), (1086, 3, 330, 1380), (150, 6, 740, 1180),
            (325, 5, 640, 1080), (505, 4, 1640, 1760), (620, 6, 1640, 2150), (742, 4, 1420, 1830), (752, 4, 1420, 1830), (905, 4, 1420, 1830), (870, 7, 1790, 2160),
            (1074, 4, 1880, 2150), (500, 5, 1780, 2150), (344, 4, 1770, 2150), (140, 5, 420, 600), (928, 2, 330, 700), (832, 2, 330, 700), (175, 4, 1660, 2100)]  # fmt: skip
    for y0, n, a, b in gaps:
        for i in range(n):
            y = y0 + i * 7.4
            p, q = a + rnd.randrange(0, 70), b - rnd.randrange(0, 70)
            m = rnd.randrange(int(p) + 5, max(int(p) + 6, int(q) - 30))
            j = rnd.choice((-1, 1)) * rnd.randrange(5, 14)
            line([(p, y), (m, y), (m + abs(j), y + j), (q, y + j)])
    for x0, n, a, b in ((975, 5, 340, 1070), (720, 3, 670, 1070), (1392, 4, 330, 1000), (1640, 9, 430, 660), (1745, 6, 580, 900), (1795, 7, 600, 940), (1815, 4, 330, 900),
                        (2135, 4, 500, 900), (1366, 4, 330, 1070), (640, 6, 320, 520), (195, 3, 330, 640), (1000, 3, 340, 1070), (1060, 6, 330, 440), (912, 4, 680, 1070),
                        (1180, 3, 120, 330), (2146, 3, 540, 760)):  # fmt: skip
        for i in range(n):
            x = x0 + i * 7.4
            p, q = a + rnd.randrange(0, 60), b - rnd.randrange(0, 60)
            m = rnd.randrange(int(p) + 5, max(int(p) + 6, int(q) - 30))
            j = rnd.choice((-1, 1)) * rnd.randrange(4, 12)
            line([(x, p), (x, m), (x + j, m + abs(j)), (x + j, q)])
    for x, y, _ in pins():
        if rnd.random() < 0.75:
            s, ln, j = rnd.choice((-1, 1)), rnd.randrange(14, 30), rnd.choice((-8, 0, 8))
            line([(x, y), (x, y + s * ln), (x + j, y + s * (ln + 8))], 2.8)
    for x, w_, _, n in lay.EDGES:
        for i in range(n):
            q = lay.px(x) + (i - (n - 1) / 2) * 17.78
            line([(q, 56), (q, 90), (q + 8, 116), (q + rnd.choice((-8, 8, 16)), 134)], 3)
    body = [(x, y, n * 9 + 6, 60 if wide else 34) for _, _, x, y, n, wide, _ in lay.CHIPS]
    for _ in range(520):
        x, y = rnd.randrange(330, 2160), rnd.randrange(130, 1080)
        if all(abs(x - a) > c or abs(y - b) > e for a, b, c, e in body):
            dot(x, y, 3.6, (40, 110, 84), (110, 160, 130))
    # finger strips of the edge connectors
    for x, w_, _, n in lay.EDGES:
        a, b = lay.px(x - w_ / 2), lay.px(x + w_ / 2)
        rect(a, 0, b, 62, fill=(88, 100, 70))
        for i in range(n):
            q = (i - (n - 1) / 2) * 2.54
            rect(lay.px(x + q) - 5.2, 1, lay.px(x + q) + 5.2, 62, fill=(176, 166, 132))
    # silk screen
    thin = max(2, round(1.9 * K))

    def box(x0, y0, x1, y1):
        rect(x0, y0, x1, y1, outline=SILK, width=thin)

    for _, ref, x, y, n, wide, _ in lay.CHIPS:
        a, b = n * 4.445 + 6, 66 if wide else 38.2
        box(x - a, y - b, x + a, y + b)
        word(im, P((x + a - 34, y + b + 9)), ref, 13 * K, SILK)
        for q, s in ((x - a + 14, "1"), (x + a - 14, str(n // 2))):
            if ref not in ("IC204",) and not (ref.startswith("IC1") and wide == 0 and x in (1110, 1287)):
                word(im, P((q, y + b + 8)), s, 11 * K, SILK)
    for kind, x, y, t in lay.AXIAL:
        if (x, y) != (1893, y) and x not in (962,):
            line([(x - 40 * (not t), y - 40 * t), (x + 40 * (not t), y + 40 * t)], 1.8, SILK)
    for i, (x, y, _) in enumerate(lay.DISCS):
        if i % 3 == 0:
            rect(x - 9, y - 40, x + 9, y - 26, outline=SILK, width=thin)
            word(im, P((x, y - 33)), "BC", 9 * K, SILK)
        word(im, P((x + 15, y)), f"C{101 + i}", 10 * K, SILK, 90)
    for i, y in enumerate((700, 752, 796, 832, 853, 895, 953, 992, 1040, 1060)):
        word(im, P((960, y - 12)), f"R{146 + i}", 10 * K, SILK)
    for x, y, ln in lay.SIPS:
        box(x - ln * 3.5 - 3, y - 11, x + ln * 3.5 + 3, y + 11)
    box(319, 638, 488, 655)  # row of holes left empty below the sound chip
    box(122, 138, 277, 252)
    box(1264, 130, 1348, 200)
    box(1816, 172, 2086, 226)
    box(1754, 176, 1812, 206)
    box(1415, 942, 1550, 970)
    for i in range(6):
        for j in range(4):
            for x0 in (1421, 1506):
                dot(x0 + i * 6.4, 947 + j * 6, 1.4, SILK, SILK)
    word(im, P((1470, 956)), "M", 17 * K, SILK)
    word(im, P((1492, 956)), "1", 17 * K, SILK)
    for s, x, y, px, turn in lay.WORDS:
        word(im, P((x, y)), s, px * K * 1.25, SILK, turn, "BarlowSemi-Medium.ttf")
    mark = art.Image.new(
        "L", (round(385 * K), round(126 * K)), 0
    )  # the outline letters are wider and lower than the word mark
    cpc_art.amstrad(art.ImageDraw.Draw(mark), 3 * K, 2 * K, 379 * K, 255, 0, 2.6 * K)
    im.paste(SILK, (round(1167 * K), round(337 * K)), mark.resize((mark.width, round(77 * K)), art.Image.LANCZOS))
    d.polygon(
        [P(p) for p in ((335, 162), (337, 142), (342, 147), (356, 134), (363, 141), (349, 154), (354, 160))], fill=SILK
    )
    for x, y in ((290, 1096), (1782, 1096)):
        d.polygon([P(p) for p in ((x - 12, y - 12), (x + 10, y - 12), (x - 12, y + 10))], fill=SILK)
    # pads last
    for x, y, first in pins():
        dot(x, y, 6.4)
        if first:
            rect(x - 6, y - 6, x + 6, y - 4, fill=PAD)
    for x, y in leads():
        dot(x, y, 5.2)
    for x, y in ((145, 98), (578, 98), (694, 98), (1240, 98), (1700, 100)):
        dot(x, y, 9, PAD, PAD)
    for x, y in lay.SCREWS:
        dot(x, y, 25, (150, 158, 140), (168, 174, 156))
    rect(960, 1071, 1152, 1111, fill=(214, 206, 178))  # paper label: its number is left out
    for y0, y1 in ((632, 775), (878, 1016)):  # slots along the right edge
        rect(2184, y0, 2190, y1, fill=(192, 186, 150))
        rect(2186, y0 + 4, 2188.5, y1 - 4, fill=(30, 40, 34))
    underside(im, h)
    im.save(out)


def underside(im, top):
    """Solder side, seen through the board: the geometry mirrors it."""
    k = K * UNDER
    d = art.ImageDraw.Draw(im)
    rnd = random.Random(210)
    d.rectangle((0, top, im.width, im.height), fill=(12, 30, 24))
    d.rectangle((0, top, lay.BW * k, im.height), fill=(20, 92, 70))

    def P(x, y):
        return (x * k, top + y * k)

    for r in (
        (12, 225, 60, 915),
        (105, 72, 700, 125),
        (1240, 33, 1750, 160),
        (222, 1070, 2215, 1112),
        (2170, 225, 2215, 1112),
        (222, 930, 300, 1112),
    ):
        d.rectangle((*P(*r[:2]), *P(*r[2:])), fill=(44, 128, 78))
    every = [(x, y) for x, y, _ in pins()] + leads()
    for x, y in every:
        way = rnd.choice(((0, 1), (0, -1), (1, 0), (-1, 0)))
        n = rnd.randrange(30, 190)
        a = (min(max(x + way[0] * n, 20), 2200), min(max(y + way[1] * n, 80), 1100))
        d.line([P(x, y), P(*a), P(a[0] + 14, min(a[1] + 14, 1100))], fill=(38, 122, 88), width=2)
    for x, _, _, n in lay.EDGES:
        for i in range(n):
            q = (i - (n - 1) / 2) * 2.54
            d.rectangle((*P(lay.px(x + q) - 5.2, 1), *P(lay.px(x + q) + 5.2, 62)), fill=(176, 166, 132))
    for x, y in every:
        c = P(x, y)
        d.ellipse((c[0] - 4.2, c[1] - 4.2, c[0] + 4.2, c[1] + 4.2), fill=(150, 156, 150))
        d.ellipse((c[0] - 2.8, c[1] - 3.0, c[0] + 1.6, c[1] + 1.4), fill=(214, 216, 210))


# --- control board of the drive, seen from below, rear edge up: 93 x 140 mm -----------------------------

DW, DH, DK = 93.0, 140.0, 6.0


def drive_board():
    """After dataserve-retro.co.uk's photo of the board marked PT NO 30001; its pixels are 6.2 a millimetre."""
    rnd = random.Random(30001)
    im = art.Image.new("RGB", (round(DW * DK), round(DH * DK)), (30, 74, 46))
    d = art.ImageDraw.Draw(im)

    def P(x, y):
        return ((x - 45) / 6.12 * DK, (y - 50) / 6.2 * DK)

    def rect(x0, y0, x1, y1, c):
        d.rectangle((*P(x0, y0), *P(x1, y1)), fill=c)

    line, tin, black = (66, 122, 62), (190, 194, 184), (40, 40, 42)
    rect(40, 580, 78, 900, (74, 136, 66))
    rect(62, 780, 200, 960, (52, 108, 60))
    for i in range(24):
        x, y = 170 + i * 7, 130 + i * 4
        d.line([P(x, 95), P(x, y), P(x - 60 + i * 5, y + 90), P(x - 60 + i * 5, 330)], fill=line, width=2)
        d.line(
            [
                P(345, 380 + i * 5),
                P(380 + i * 2, 420 + i * 5),
                P(380 + i * 2, 560 + i * 3),
                P(470 + i * 4, 600 + i * 7),
            ],
            fill=line,
            width=2,
        )
        d.line(
            [P(60 + i * 5, 420), P(60 + i * 5, 560), P(100 + i * 7, 600), P(190 + i * 3, 600 + i * 8)],
            fill=line,
            width=2,
        )
    for r in range(70, 118, 8):
        c = P(331, 620)
        d.arc((c[0] - r * 0.97, c[1] - r * 0.97, c[0] + r * 0.97, c[1] + r * 0.97), 60, 290, fill=line, width=2)

    def smd(x, y, up, c=black):
        a, b = (9, 15) if up else (15, 9)
        rect(x - a, y - b, x + a, y + b, tin)
        a, b = (9, 6) if up else (6, 9)
        rect(x - a, y - b, x + a, y + b, c)

    spots = [
        (x, y)
        for x in range(430, 610, 33)
        for y in list(range(140, 300, 32)) + list(range(330, 540, 38)) + list(range(630, 950, 34))
    ]
    spots += [(x, y) for x in range(70, 330, 36) for y in (125, 160, 200, 240)] + [
        (x, y) for x in range(80, 230, 34) for y in (530, 560, 640, 680, 740, 800, 850, 900)
    ]
    spots += [(x, y) for x in range(300, 420, 34) for y in (760, 800, 845, 890)]
    for x, y in spots:
        if rnd.random() < 0.72 and not (390 < x < 480 and 320 < y < 500):
            smd(
                x + rnd.randrange(-5, 6),
                y + rnd.randrange(-5, 6),
                rnd.random() < 0.6,
                rnd.choice((black, black, (120, 86, 56), (188, 180, 150))),
            )
    for _ in range(210):
        x, y = P(rnd.randrange(55, 610), rnd.randrange(110, 940))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(36, 112, 92))
    for x0, n, y0, dx, dy in ((165, 13, 68, 17.3, 0), (165, 13, 88, 17.3, 0), (466, 3, 95, 16, 0), (530, 4, 95, 16, 0), (405, 8, 345, 0, 19), (458, 8, 345, 0, 19),
                              (538, 5, 555, 14, 0), (538, 5, 571, 14, 0), (58, 5, 258, 0, 15.5), (82, 5, 655, 0, 22)):  # fmt: skip
        for i in range(n):
            x, y = x0 + i * dx, y0 + i * dy
            rect(x - 9, y - 9, x + 9, y + 9, tin)
            c = P(x, y)
            d.ellipse((c[0] - 3.4, c[1] - 3.4, c[0] + 3.4, c[1] + 3.4), fill=(96, 92, 80))
    for i in range(16):  # pins of the flat pack; its body is modelled
        rect(234 + i * 7, 370, 238 + i * 7, 503, tin)
        rect(210, 384 + i * 7, 350, 388 + i * 7, tin)
    rect(184, 297, 324, 366, (206, 206, 200))
    word(im, P(254, 312), "PT  NO.30001", 15, (50, 50, 52), 180)
    rect(330, 122, 355, 235, tin)
    word(im, P(343, 178), "DSO", 20, (40, 60, 44), 90)
    return im


def ribbon():
    """The 26 ways side by side: white insulation, green stripes, a red edge."""
    im = art.Image.new("RGB", (26 * 12, 16), (204, 200, 184))
    d = art.ImageDraw.Draw(im)
    for i in range(26):
        c = (196, 60, 72) if i == 0 else (104, 170, 128) if i % 5 in (2, 3) and i % 2 else (206, 202, 188)
        d.rectangle((i * 12, 0, i * 12 + 9, 15), fill=c)
        d.rectangle((i * 12 + 10, 0, i * 12 + 11, 15), fill=(130, 126, 112))
    return im


def sticker(w, h, lines, bg, ink, px, ppm=10):
    im = art.Image.new("RGB", (round(w * ppm), round(h * ppm)), bg)
    for i, s in enumerate(lines):
        word(im, (im.width / 2, im.height * (i + 1) / (len(lines) + 1)), s, px, ink)
    return im


def mottle(size=128):
    """Bright sheet metal with faint blotches, for the cans of the motors."""
    rnd = random.Random(155)
    small = art.Image.new("L", (size // 8, size // 8))
    small.putdata([rnd.randrange(182, 208) for _ in range(small.width * small.height)])
    fine = art.Image.new("L", (size, size))
    fine.putdata([rnd.randrange(182, 208) for _ in range(size * size)])
    g = art.Image.blend(small.resize((size, size), art.Image.BICUBIC), fine, 0.35)
    return art.Image.merge("RGB", (g, g, g.point(lambda v: round(v * 0.975))))


def face_ppm(im, n):
    """Pixels a millimetre of a chip face with n pins."""
    return im.height / (n / 2 * 2.54 + 0.3)


def triangle(im, text, px):
    """Maker's triangle before the number of the 74LS chips; the face is turned, so its text runs downwards."""
    f = face("BarlowSemi-Medium.ttf", px)
    y = im.height * 0.52 - f.getlength(text) / 2 - px * 0.75
    x, r = im.width / 2, px * 0.34
    art.ImageDraw.Draw(im).polygon([(x + r, y), (x - r, y - r), (x - r, y + r)], fill=(160, 160, 158))
    return im


def motor_top():
    im = mottle(256)
    d = art.ImageDraw.Draw(im)
    d.ellipse((44, 44, 211, 211), outline=(120, 122, 122), width=5)
    word(im, (128, 110), "Q J N 2", 30, (44, 46, 52))
    word(im, (132, 145), "7 G 2 7", 30, (44, 46, 52))
    d.ellipse((90, 190, 106, 206), fill=(20, 20, 22))
    return im


def keyboard_label():
    """Paper label on the keyboard's back plate; the numbers are left out."""
    im = art.Image.new("RGB", (380, 240), (216, 212, 192))
    d = art.ImageDraw.Draw(im)
    word(im, (20, 60), "PT NO.", 38, (44, 44, 46), anchor="lm")
    for y in (90, 150, 210):
        d.line([(16, y), (364, y)], fill=(120, 118, 108), width=2)
    return im


def artwork(a):
    board(f"{a}/cpc_board.png")
    at = art.Atlas(2048, 1664, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in PATCHES.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    put("driveboard", drive_board())
    seen = {}
    for _, ref, _, _, n, wide, text in lay.CHIPS:
        if (text, n) in seen:
            rects[ref] = rects[seen[text, n]]
            continue
        seen[text, n] = ref
        face_of = rotated(
            (15.24 if wide else 7.62) - 2.0,
            n / 2 * 2.54 + 0.3,
            text,
            bits.PATCHES["chip"],
            (188, 188, 184) if wide else (160, 160, 158),
            (2.0 if len(text) > 3 else 2.4) if wide else 1.7,
        )
        put(
            ref,
            triangle(face_of, text[0], 1.7 * face_ppm(face_of, n) * 1.35) if text[0].startswith("74LS") else face_of,
        )
    tan, gold = PATCHES["resistor"], (186, 150, 70)
    sets = [((150, 40, 32), (150, 40, 32), (110, 30, 24)), ((90, 54, 30), (24, 22, 22), (196, 96, 36)), ((214, 100, 40), (214, 100, 40), (90, 54, 30)),
            ((226, 190, 50), (110, 60, 130), (150, 40, 32))]  # fmt: skip
    for i, s in enumerate(sets):
        put(
            f"res{i}",
            strip(72, 16, tan, [(0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.82, gold)]),
        )
    put(
        "resg",
        strip(
            72, 16, (190, 190, 176), [(0.2, 0.3, (90, 90, 88)), (0.42, 0.52, (130, 60, 40)), (0.64, 0.74, (90, 90, 88))]
        ),
    )
    put("diode", strip(72, 16, (168, 86, 60), [(0.66, 0.82, (24, 24, 26))]))
    put("sleeve", strip(64, 64, PATCHES["blue"], [(0.0, 1.0, PATCHES["blue"]), (0.1, 0.9, (52, 62, 164))]))
    put("ribbon", ribbon())
    put("motor", motor_top())
    put("mottle", mottle())
    put(
        "relay", sticker(22, 16, ("OMRON", "G4S-1112P", "5VDC"), PATCHES["navy"], (150, 158, 176), 26).rotate(180)
    )  # upside down, as on the board
    put("xtal", sticker(8, 13, ("16MHz",), PATCHES["tan"], (96, 88, 74), 22))
    put("kbdlabel", keyboard_label())
    put("volume", sticker(20, 24, ("", "", "", "", "MC0022C"), (30, 108, 84), SILK, 34))
    at.im.convert("RGB").save(f"{a}/cpc_inside.png")
    return {"in_uv": uv, "in": rects}
