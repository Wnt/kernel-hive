"""Labels, sheet metal and small printed faces for the inside of the p5 550Q; p5550q_inart.py packs them into its atlas. Labels are set
anew: no serial numbers, and small print whose words are not known stays a row of grey bars."""

import random

import art

from machines.ibm5160_open_art import mix

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

LABEL = (236, 235, 228)
STEEL = (176, 180, 183)
ZINC = (150, 154, 157)
INK = (34, 36, 40)


def write(im, k, x, y, s, mm, ink=(34, 36, 40), font="Nimbus Sans"):
    t = art.text(s, font, mm * k * 1.37, ink, 1)
    im.paste(t, (round(x * k), round(y * k)), t)


def bars(d, k, x0, x1, y0, y1, seed):
    rng, x = random.Random(seed), x0
    while x < x1:
        t = rng.choice((0.3, 0.5, 0.8))
        d.rectangle((x * k, y0 * k, min(x + t, x1) * k, y1 * k), fill=(30, 30, 32))
        x += t + rng.choice((0.3, 0.5, 0.8))


def supply_label(k=8):
    """Rating plate and bar code of a supply, with the two yellow warnings beside it."""
    im = Image.new("RGB", (152 * k, 40 * k), STEEL)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1 * k, 74 * k, 40 * k), fill=LABEL)
    d.rectangle((80 * k, 0, 142 * k, 17 * k), fill=LABEL)
    # only what can be read in the photograph is set in words, the rest is grey bars
    for i, (s, q) in enumerate((("INPUT VOLTAGE  200-240V", "7A max"), ("INPUT VOLTAGE  100-127V", "10A max"))):
        write(im, k, 3, 2.6 + 3.4 * i, s, 1.8)
        write(im, k, 50, 2.6 + 3.4 * i, q, 1.8)
    d.line((2 * k, 10.5 * k, 72 * k, 10.5 * k), fill=(60, 62, 70), width=2)
    for x in (24, 48):
        d.line((x * k, 10.5 * k, x * k, 18.5 * k), fill=(60, 62, 70), width=2)
    for x in (4, 26, 50):
        for i in range(3):
            y = 11.8 + 2.4 * i
            d.rectangle((x * k, y * k, (x + 7) * k, (y + 1) * k), fill=(120, 122, 130))
            d.rectangle(((x + 12) * k, y * k, (x + 17) * k, (y + 1) * k), fill=(120, 122, 130))
    write(im, k, 3, 19.4, "OUTPUT POWER", 1.8)
    write(im, k, 44, 19.4, "1050W max", 1.8)
    for i, w in enumerate((42, 46, 36)):
        d.rectangle((3 * k, (23.4 + 2.2 * i) * k, (3 + w) * k, (24.4 + 2.2 * i) * k), fill=(120, 122, 130))
    write(im, k, 14, 31, "CE", 4.6)
    for x in (4, 26, 37):  # marks of approval, as rings only
        d.ellipse((x * k, 31 * k, (x + 6) * k, 37 * k), outline=(34, 36, 40), width=k // 2)
    write(im, k, 52, 31, "COMPONENT", 2.2)
    write(im, k, 52, 34.4, "IEC 60950", 2.2)
    bars(d, k, 84, 128, 6, 12, "psu")
    for x in (78, 114):
        d.rectangle((x * k, 21 * k, (x + 24) * k, 37 * k), fill=(232, 222, 52))
        for i in range(5):
            d.rectangle(
                ((x + 2) * k, (24 + 2.4 * i) * k, (x + 21 - 3 * (i % 2)) * k, (24.7 + 2.4 * i) * k), fill=(120, 112, 30)
            )
    return im


def card_label(k=9):
    """Label on a processor card's cover: which lamp belongs to which part (FC 8285)."""
    im = Image.new("RGB", (124 * k, 36 * k), STEEL)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 72 * k, 22 * k), 8, fill=LABEL)
    d.rectangle((0, 17 * k, 123 * k, 36 * k), fill=LABEL)
    bars(d, k, 4, 46, 7, 13, "cpu")
    for i in range(3):
        d.rectangle((52 * k, (4 + 3.4 * i) * k, (66 - 3 * i) * k, (5.4 + 3.4 * i) * k), fill=(120, 122, 126))
    names = ["C11/C12", *(f"M{i}=C{i}" for i in range(8, 0, -1)), "!"]
    for i, s in enumerate(names):
        x = 7 + 12 * i
        t = art.text(s, "Nimbus Sans", 2.0 * k * 1.37, INK, 1).rotate(90, expand=True)
        im.paste(t, (round(x * k - t.width / 2), round(25.6 * k - t.height)), t)
        d.line((x * k, 26 * k, x * k, 29 * k), fill=(30, 30, 32), width=round(0.4 * k))
        d.polygon([((x - 0.9) * k, 28 * k), ((x + 0.9) * k, 28 * k), (x * k, 30 * k)], fill=(30, 30, 32))
        d.ellipse(((x - 1.5) * k, 31 * k, (x + 1.5) * k, 34 * k), fill=(20, 44, 30))
    return im


def perforated(w=60, h=40, k=6, pitch=5.774, r=2.2, col=None):
    im = Image.new("RGB", (w * k, h * k), col or ZINC)
    d, y, odd = ImageDraw.Draw(im), pitch * 0.45, 0
    while y < h:
        x = pitch / 4 + odd * pitch / 2
        while x < w:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(26, 27, 28))
            x += pitch
        y, odd = y + pitch * 0.866, 1 - odd
    return im


def divider(w=330, h=120, k=4):
    """PCI divider: a sheet with round holes of two sizes, as IBM draws it (iphak722)."""
    im = metal(w, h, k, ZINC, "divider")
    d = ImageDraw.Draw(im)
    for j in range(5):
        for i in range(14):
            x, y, r = 14 + 23 * i + (11 if j % 2 else 0), 13 + 23 * j, 6.6 if (i + j) % 3 else 4.2
            if x < w - 8:
                box = lambda q, dx=0.0: ((x - q + dx) * k, (y - q + dx) * k, (x + q + dx) * k, (y + q + dx) * k)  # noqa: B023, E731
                d.ellipse(box(r + 0.5, 0.2), fill=(204, 207, 209))
                d.ellipse(box(r), fill=(20, 21, 22))
    return im


def metal(w, h, k, col, seed):
    """Zinc-coated sheet: faint patches and fine lines along it."""
    rng = random.Random(seed)
    im = Image.new("RGB", (round(w * k), round(h * k)), col)
    d = ImageDraw.Draw(im)
    for _ in range(int(w * h / 26)):
        x, y, a, b = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(1, 9), rng.uniform(0.3, 1.6)
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=mix(col, rng.choice(((255, 255, 255), (70, 74, 78))), rng.uniform(0.02, 0.09)))  # fmt: skip
    return im


def grey_lines(d, k, x, y, w, n, step=2.6, ink=(120, 122, 126), seed="l"):
    rng = random.Random(seed + str(x) + str(y))
    for i in range(n):
        d.rectangle((x * k, (y + step * i) * k, (x + w * rng.uniform(0.6, 1.0)) * k, (y + step * i + step * 0.42) * k), fill=ink)  # fmt: skip


def disk_top(k=7):
    """Lid of a pSeries disk (03N5260): the large label with a bar code, the round groove beside it."""
    w, h = 91, 141
    im = metal(w, h, k, (158, 160, 158), "disk")
    d = ImageDraw.Draw(im)
    for q, c in ((0, (120, 122, 120)), (0.7, (196, 198, 196))):
        d.arc(((2 + q) * k, (20 + q) * k, (89 + q) * k, (107 + q) * k), 100, 290, fill=c, width=round(0.7 * k))
        d.line(((60 + q) * k, 128 * k, (80 + q) * k, 104 * k), fill=c, width=round(0.7 * k))
    d.rounded_rectangle((20 * k, 6 * k, 84 * k, 100 * k), 2 * k, fill=(238, 238, 234))
    write(im, k, 40, 9, "eserver", 4.6)
    write(im, k, 52, 15, "pSeries", 2.6)
    d.rectangle((27 * k, 9 * k, 35 * k, 30 * k), fill=(214, 226, 236))
    t = art.text("IBM", "Nimbus Sans", 5 * k, (70, 96, 170), 1).rotate(90, expand=True)
    im.paste(t, (round(28.4 * k), round(13 * k)), t)
    write(im, k, 40, 24, "73 GB", 2.6)
    bars(d, k, 40, 80, 19, 22, "a")
    bars(d, k, 26, 78, 34, 40, "b")
    bars(d, k, 24, 44, 46, 49, "c")
    grey_lines(d, k, 52, 46, 26, 3)
    grey_lines(d, k, 24, 54, 30, 4)
    for i, (x, y) in enumerate(((26, 70), (40, 70), (26, 82), (40, 82))):
        d.ellipse((x * k, y * k, (x + 8) * k, (y + 8) * k), outline=INK, width=round(0.6 * k))
        d.line(((x + 2) * k, (y + 4) * k, (x + 6) * k, (y + 4 - i % 2) * k), fill=INK, width=round(0.5 * k))
    d.polygon([(64 * k, 58 * k), (76 * k, 58 * k), (70 * k, 68 * k)], fill=INK)
    d.rectangle((68.6 * k, 66 * k, 71.4 * k, 73 * k), fill=INK)
    grey_lines(d, k, 56, 78, 26, 7, 2.2)
    d.rounded_rectangle((8 * k, 112 * k, 34 * k, 122 * k), k, fill=(238, 238, 234))
    bars(d, k, 10, 32, 114, 119, "e")
    return im


def drive_label(w, h, seed, k=7):
    """Rating label of a drive; only the kind of drive is known, the rest is grey bars."""
    im = Image.new("RGB", (w * k, h * k), LABEL)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w * k - 1, h * k - 1), outline=(170, 170, 166), width=k // 2)
    grey_lines(d, k, 5, 5, w * 0.5, 4, 3.0, INK, seed)
    bars(d, k, 5, w * 0.72, h * 0.34, h * 0.34 + 7, seed)
    grey_lines(d, k, 5, h * 0.52, w * 0.8, 4, 2.6, seed=seed)
    for i in range(4):
        x, y = 6 + i * w * 0.2, h * 0.78
        d.ellipse((x * k, y * k, (x + 8) * k, (y + 8) * k), outline=INK, width=round(0.6 * k))
    bars(d, k, w * 0.5, w * 0.94, h * 0.92, h * 0.97, seed + "b")
    return im


def vrm_label(k=8):
    im = Image.new("RGB", (62 * k, 15 * k), (238, 238, 234))
    d = ImageDraw.Draw(im)
    bars(d, k, 4, 40, 2.4, 6, "v1")
    bars(d, k, 4, 30, 9, 12, "v2")
    grey_lines(d, k, 44, 2.4, 14, 4)
    return im


SERVICE = (320, 340)


def service(k=4):
    """Service label inside the side cover, after the one of a 9133-55A: black ground, five drawings in white fields under blue headings.
    The rack's top is the tower's left side, so the label lies on its side here."""
    w, h = SERVICE
    im = Image.new("RGB", (w * k, h * k), (20, 21, 24))
    d = ImageDraw.Draw(im)
    blue, red, line = (54, 84, 170), (196, 84, 50), (96, 102, 112)

    def field(x, y, a, b, name):
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=blue)
        d.rectangle(((x + 2) * k, (y + 9) * k, (x + a - 2) * k, (y + b - 2) * k), fill=(238, 240, 242))
        t = art.text(name, "Nimbus Sans:bold", 4.2 * k * 1.37, (238, 240, 244), 1)
        im.paste(t, (round((x + a / 2) * k - t.width / 2), round((y + 2.4) * k)), t)

    def solid(x, y, a, b, c, fill=(206, 210, 216)):
        """A box in slanted view, as such labels draw every unit."""
        q = c * 0.5
        d.polygon([(u * k, v * k) for u, v in ((x, y), (x + q, y - q), (x + a + q, y - q), (x + a, y))], fill=(226, 229, 233), outline=line)  # fmt: skip
        d.polygon([(u * k, v * k) for u, v in ((x + a, y), (x + a + q, y - q), (x + a + q, y + b - q), (x + a, y + b))], fill=(178, 184, 192), outline=line)  # fmt: skip
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=fill, outline=line, width=2)

    field(2, 4, 152, 78, "FANS, POWER SUPPLIES AND PROCESSOR CARDS")
    solid(70, 60, 60, 14, 30)
    for i, x in enumerate((12, 26, 44, 134)):
        y = 24 if i < 3 else 34
        solid(x, y, 11, 12, 5)
        d.ellipse(((x + 1.6) * k, (y + 2) * k, (x + 9.4) * k, (y + 10) * k), outline=line, width=2)
        d.line(((x + 6) * k, (y + 12) * k, (80 + 10 * i) * k, 50 * k), fill=red, width=2)
    solid(66, 28, 26, 9, 10)
    solid(102, 26, 24, 12, 12)
    field(156, 4, 162, 78, "MEDIA")
    solid(224, 34, 66, 26, 28)
    solid(180, 58, 30, 14, 12)
    solid(170, 32, 22, 8, 10)
    field(100, 90, 126, 82, "SYSTEM BOARD LAYOUT")
    d.rectangle((118 * k, 104 * k, 206 * k, 166 * k), outline=line, width=2)
    for i in range(5):
        d.rectangle((166 * k, (108 + 4.4 * i) * k, 192 * k, (109.8 + 4.4 * i) * k), fill=INK)
        d.line((193 * k, (109 + 4.4 * i) * k, 214 * k, (109 + 4.4 * i) * k), fill=red, width=2)
    for y in (128, 142):
        d.rectangle((138 * k, y * k, 162 * k, (y + 4) * k), fill=INK)
        d.rectangle((160 * k, (y + 6) * k, 186 * k, (y + 8) * k), fill=INK)
        d.line((104 * k, (y + 2) * k, 137 * k, (y + 2) * k), fill=blue, width=2)
    for y in (152, 162):
        d.rectangle((150 * k, (y - 1) * k, 168 * k, (y + 2) * k), fill=INK)
        d.line((169 * k, y * k, 214 * k, y * k), fill=red, width=2)
    for x in (14, 246):
        d.rectangle((x * k, 90 * k, (x + 60) * k, 116 * k), fill=STEEL, outline=(214, 216, 218), width=k)
        d.polygon(
            [(u * k, v * k) for u, v in ((x + 6, 95), (x + 54, 95), (x + 49, 111), (x + 11, 111))], fill=(140, 144, 148)
        )
    field(2, 178, 100, 96, "REMOVE COVERS")
    solid(14, 226, 54, 18, 40)
    d.ellipse((56 * k, 192 * k, 78 * k, 214 * k), outline=line, width=3)
    for x in (12, 22):
        d.polygon([(u * k, v * k) for u, v in ((x, 262), (x + 8, 256), (x + 8, 260), (x + 14, 260), (x + 14, 264), (x + 8, 264), (x + 8, 268))], fill=blue)  # fmt: skip
    field(104, 178, 104, 96, "FRONT LOCATION CODES")
    d.rectangle((114 * k, 214 * k, 198 * k, 248 * k), fill=(206, 210, 216), outline=line, width=2)
    for i in range(8):
        d.rectangle(((117 + 5.6 * i) * k, 218 * k, (121 + 5.6 * i) * k, 240 * k), fill=(120, 126, 134))
        d.line(((119 + 5.6 * i) * k, 196 * k, (119 + 5.6 * i) * k, 217 * k), fill=red, width=2)
    d.rectangle((166 * k, 218 * k, 195 * k, 227 * k), outline=line, width=2)
    d.rectangle((166 * k, 229 * k, 195 * k, 240 * k), outline=line, width=2)
    field(210, 178, 108, 96, "REAR LOCATION CODES")
    d.rectangle((218 * k, 212 * k, 310 * k, 248 * k), fill=(206, 210, 216), outline=line, width=2)
    d.rectangle((248 * k, 215 * k, 276 * k, 240 * k), fill=(110, 116, 124))
    for i in range(5):
        d.rectangle(((282 + 5.4 * i) * k, 218 * k, (285 + 5.4 * i) * k, 244 * k), fill=(120, 126, 134))
        d.line(((283.5 + 5.4 * i) * k, 244 * k, (283.5 + 5.4 * i) * k, 264 * k), fill=red, width=2)
    for x in (221, 234):
        d.rectangle((x * k, 215 * k, (x + 10) * k, 236 * k), fill=(110, 116, 124))
    d.rectangle((2 * k, 280 * k, 318 * k, 316 * k), fill=blue)
    d.polygon([(8 * k, 298 * k), (28 * k, 298 * k), (18 * k, 283 * k)], fill=(20, 21, 24))
    for i in range(6):
        grey_lines(d, k, 34 + 47 * i, 284, 42, 9, 3.2, (176, 190, 226))
    t = art.text("System Service Information", "Nimbus Sans", 12 * k * 1.37, (236, 238, 240), 1)
    im.paste(t, (round((w * k - t.width) / 2), round(320 * k)), t)
    return im.rotate(90, expand=True)


def can_top(k=9):
    """Top of a surface-mounted capacitor: silver with a black field and three rows of small marks."""
    im = Image.new("RGB", (17 * k, 17 * k), (202, 204, 206))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 17 * k, 17 * k), fill=(212, 214, 216), outline=(160, 162, 164), width=k // 2)
    d.rectangle((2.4 * k, 6 * k, 5.6 * k, 11.4 * k), fill=(40, 41, 44))
    grey_lines(d, k, 7.4, 4.6, 6.4, 3, 3.0, (70, 72, 76))
    return im


def violet_top(whole=True, k=9):
    """Top of a violet capacitor: scored silver; the flat kind has half of it printed violet."""
    im = Image.new("RGB", (10 * k, 10 * k), (206, 206, 210))
    d = ImageDraw.Draw(im)
    if whole:
        d.ellipse((0, 0, 10 * k, 10 * k), fill=(214, 214, 218), outline=(104, 84, 168), width=k)
        d.line((5 * k, 1.6 * k, 5 * k, 8.4 * k), fill=(160, 160, 166), width=k // 3)
        d.line((1.6 * k, 5 * k, 8.4 * k, 5 * k), fill=(160, 160, 166), width=k // 3)
    else:
        d.pieslice((0, 0, 10 * k, 10 * k), 90, 270, fill=(88, 62, 150))
        grey_lines(d, k, 5.4, 3, 3.4, 2, 2.4, (80, 80, 90))
    return im


def sleeve(k=8):
    """Violet sleeve of a capacitor, unrolled: the light stripe with the marks of its minus side."""
    im = Image.new("RGB", (20 * k, 32 * k), (92, 74, 158))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 10 * k, 20 * k, 16 * k), fill=(176, 166, 214))
    for i in range(3):
        d.rectangle(((3 + 6 * i) * k, 12.4 * k, (6 + 6 * i) * k, 13.6 * k), fill=(70, 54, 130))
    grey_lines(d, k, 4, 22, 12, 2, 4.0, (176, 166, 214))
    return im


def pin_field(k=6):
    """Floor of a processor card's socket: fifteen rows of brown contacts in black."""
    im = Image.new("RGB", (145 * k, 18 * k), (28, 24, 22))
    d = ImageDraw.Draw(im)
    for i in range(60):
        for j in range(10):
            x, y = 1.2 + 2.4 * i, 0.7 + 1.8 * j
            d.rectangle((x * k, y * k, (x + 1.3) * k, (y + 0.8) * k), fill=mix((120, 82, 48), (176, 134, 78), (i * 7 + j * 3) % 5 / 5))  # fmt: skip
    return im


def pin_holes(k=6):
    """Mating face of an ivory press-fit socket: five rows of square holes."""
    im = Image.new("RGB", (30 * k, 16 * k), (222, 212, 180))
    d = ImageDraw.Draw(im)
    for i in range(15):
        for j in range(6):
            x, y = 0.7 + 2 * i, 1.6 + 2.4 * j
            d.rectangle((x * k, y * k, (x + 0.9) * k, (y + 0.9) * k), fill=(70, 62, 46))
    return im


def contacts(k=6):
    """Two rows of gold contacts in the bottom of an empty memory socket."""
    im = Image.new("RGB", (130 * k, 4 * k), (12, 12, 13))
    d = ImageDraw.Draw(im)
    for i in range(120):
        for y in (0.3, 2.7):
            d.rectangle(((1 + 1.07 * i) * k, y * k, (1.5 + 1.07 * i) * k, (y + 1.0) * k), fill=(150, 124, 72))
    return im


def flat_cable(n=34):
    """Grey flat cable, across: one wire a stripe, the first one red."""
    im = Image.new("RGB", (16, n * 8), (176, 178, 180))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((0, i * 8, 16, i * 8 + 1), fill=(128, 130, 134))
    d.rectangle((0, 0, 16, 9), fill=(176, 60, 50))
    return im
