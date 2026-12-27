"""Printed matter for the inside of the Power Macintosh G3 All-in-One: logic board, card, analog board, chip tops, labels, perforated steel.
One opaque atlas, `g3_inside.png`, serves every inner part. The board is drawn from g3aio_layout.py in the frame of its photograph. Labels are
set anew from the wording in the photographs, without serial numbers."""

import math
import random

import art
from bits import PATCHES
from machines import g3aio_layout as lay
from machines.ibm5160_open_art import mix, pack
from machines.quadra800_inart import pinrow
from machines.quadra800_marks import SERIF, Label

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
MASK, COPPER, SILK, TIN = (16, 92, 48), (42, 132, 74), (222, 230, 220), (188, 192, 186)
PHENOL, PHENOL_LIT = (176, 118, 44), (196, 142, 66)
COLOURS = {
    **PATCHES, "body": (40, 40, 43), "wwhite": (226, 224, 214), "molex": (228, 224, 206), "simmdark": (24, 24, 27), "tin": (186, 188, 186), "steel": (160, 165, 168), "alu": (196, 199, 202), "brownslot": (92, 62, 48),
    "copper": (190, 104, 48), "wred": (190, 34, 38), "wyellow": (228, 194, 48), "wblack": (26, 26, 28), "wblue": (52, 84, 150), "worange": (222, 110, 40), "wgrey": (150, 152, 158), "ivory": (232, 228, 212), "tant": (222, 160, 52),
    "edge": (74, 128, 84), "phenoledge": (150, 98, 40), "blackplastic": (28, 28, 30), "capblue": (92, 172, 190), "capgreen": (124, 196, 92), "discblue": (40, 146, 190), "xcap": (106, 142, 190), "xyellow": (214, 186, 60), "foam": (124, 122, 118), "dag": (38, 39, 42), "glue": (232, 230, 220),
    "beige": (206, 200, 178), "ceramic": (74, 62, 96), "die": (206, 208, 212), "module": (22, 88, 50), "vrm": (190, 184, 60), "cone": (36, 35, 35), "conecap": (58, 57, 56), "darksteel": (88, 72, 60), "bronze": (138, 90, 56), "frame": (214, 210, 200), "coil": (156, 88, 46), "resist": (60, 60, 64),
}  # fmt: skip


def put(im, k, x, y, s, mm, ink=SILK, turn=0, spec=FONT):
    t = art.text(s, spec, mm * k * 1.38, ink, 1, 1.0)
    t = t.rotate(turn, expand=True, resample=Image.BICUBIC) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)


def legs(name, box, _h, nv, nu, _p):
    """(u, v from above, along) of the solder pads of a chip."""
    u, v, w, d = lay.area(*box)
    v = lay.H - v
    for n, along in ((nv, "u"), (nu, "v")):
        for i in range(n):
            p = min(1.27, ((d if along == "u" else w) - 1.4) / max(n - 1, 1))
            q = (i - (n - 1) / 2) * p
            for s in (-1, 1):
                yield (
                    (u + s * (w / 2 + 0.9), v + q, 2.0, p * 0.55)
                    if along == "u"
                    else (u + q, v + s * (d / 2 + 0.9), p * 0.55, 2.0)
                )


def pins():
    for boxes, rows, pitch in (
        (lay.DIMMS, (-2.6, -0.9, 0.9, 2.6), 1.27),
        ([lay.ROM, lay.PERCH], (-2.4, -0.8, 0.8, 2.4), 1.27),
        (lay.PCI, (-3.4, -1.2, 1.2, 3.4), 1.27),
    ):
        for b in boxes:
            u, v, _w, d = lay.area(*b)
            n = int((d - 6) / pitch)
            for i in range(n):
                for r in rows:
                    yield u + r, lay.H - v + (i - (n - 1) / 2) * pitch
    for _c, b, _h, rows, n in lay.HEADERS:
        u, v, w, d = lay.area(*b)
        for i in range(n):
            for r in range(rows):
                a, q = (i - (n - 1) / 2) * 2.54, (r - (rows - 1) / 2) * 2.54
                yield (u + a, lay.H - v + q) if w > d else (u + q, lay.H - v + a)


def board(back=False, k=8.0):
    w, h = lay.W, lay.H
    base = mix(MASK, (0, 0, 0), 0.1) if back else MASK
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(991 + back)
    lit = mix(base, COPPER, 0.8)
    for x0, y0, x1, y1 in (
        (210, 40, 272, 100),
        (4, 6, 34, 60),
        (150, 40, 190, 62),
        (40, 104, 100, 112),
        (225, 172, 270, 200),
    ):
        d.rectangle([v * k for v in (x0, y0, x1, y1)], fill=mix(base, COPPER, 0.35))
    if not back:
        for n, pitch, *pts in lay.TRACKS:
            for i in range(n):
                line = [((x - 70) / lay.K * k, ((y - 215) / lay.K + i * pitch) * k) for x, y in pts]
                if abs(pts[0][0] - pts[-1][0]) < 4:
                    line = [((x - 70) / lay.K * k + i * pitch * k, (y - 215) / lay.K * k) for x, y in pts]
                d.line(line, fill=lit, width=round(0.35 * k))
    holes = list(pins())
    marks = holes + [(q[0], q[1]) for c in lay.CHIPS for q in legs(*c)]
    for _ in range(900):
        x0, y0 = rng.choice(marks)
        near = [p for p in rng.sample(marks, 40) if 4 < abs(p[0] - x0) + abs(p[1] - y0) < 46]
        if not near:
            continue
        x1, y1 = rng.choice(near)
        c = min(abs(x1 - x0), abs(y1 - y0), 5.0)
        sx, sy = math.copysign(1, x1 - x0), math.copysign(1, y1 - y0)
        pts = (
            [(x0, y0), (x1 - sx * c, y0), (x1, y0 + sy * c), (x1, y1)]
            if rng.random() < 0.6
            else [(x0, y0), (x0, y1 - sy * c), (x0 + sx * c, y1), (x1, y1)]
        )
        d.line([(x * k, y * k) for x, y in pts], fill=mix(base, COPPER, rng.uniform(0.4, 0.9)), width=round(0.28 * k))
    for _ in range(1300):
        x, y, r = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k, 0.34 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 160, 126))
    # the field of plated holes between the processor and the edge, plain in the photographs
    for i in range(11):
        for j in range(26):
            x, y = (120 - 70) / lay.K + (i % 4) * 2.54, 6 + j * 2.54 * 1.6 + (i // 4) * 1.2
            d.ellipse([(v) * k for v in (x - 0.8, y - 0.8, x + 0.8, y + 0.8)], fill=(150, 168, 150))
    r = (0.62 if back else 0.5) * k
    for x, y in holes:
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=TIN)
    if not back:
        fine(im, d, k, rng)
    for x, y in lay.SCREWS:
        u, v = (x - 70) / lay.K, (y - 215) / lay.K
        for q, col in ((4.6, TIN), (2.0, (14, 16, 14))):
            d.ellipse([t * k for t in (u - q, v - q, u + q, v + q)], fill=col)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def fine(im, d, k, rng):
    """Feet, the many small parts between the chips, outlines and words."""
    taken = (
        [lay.area(*c[1]) for c in lay.CHIPS]
        + [
            lay.area(*b)
            for b in (
                *lay.DIMMS,
                *lay.PCI,
                lay.ROM,
                lay.SODIMM,
                lay.PERCH,
                lay.VRM,
                lay.BATTERY,
                lay.POWER,
                lay.SINK,
                lay.MODULE,
            )
        ]
        + [lay.area(*b[1]) for b in lay.HEADERS + lay.REAR]
    )
    for c in lay.CHIPS:
        for u, v, a, b in legs(*c):
            d.rectangle([t * k for t in (u - a / 2, v - b / 2, u + a / 2, v + b / 2)], fill=TIN)
        u, v, w, t = lay.area(*c[1])
        v = lay.H - v
        d.rectangle(
            [q * k for q in (u - w / 2 - 2.6, v - t / 2 - 2.6, u + w / 2 + 2.6, v + t / 2 + 2.6)],
            outline=mix(MASK, SILK, 0.7),
            width=2,
        )
    done = 0
    while done < 640:
        u, v = rng.uniform(3, lay.W - 3), rng.uniform(3, lay.H - 3)
        if u > 216 and 8 < lay.H - v < 0:
            continue
        if any(abs(u - q[0]) < q[2] / 2 + 2 and abs(lay.H - v - q[1]) < q[3] / 2 + 2 for q in taken) or (
            u > 205 and v < 78 and rng.random() < 0.93
        ):
            continue
        done += 1
        a, b = (1.7, 0.9) if rng.random() < 0.5 else (0.9, 1.7)
        col = rng.choice(((42, 42, 46), (42, 42, 46), (150, 126, 100), (198, 170, 130)))
        d.rectangle([t * k for t in (u - a / 2, v - b / 2, u + a / 2, v + b / 2)], fill=TIN)
        e = (0.5 if a > b else 0, 0 if a > b else 0.5)
        d.rectangle([t * k for t in (u - a / 2 + e[0], v - b / 2 + e[1], u + a / 2 - e[0], v + b / 2 - e[1])], fill=col)
        if rng.random() < 0.3:
            put(im, k, u + 1.6, v + 1.8, rng.choice("RCL") + str(rng.randint(10, 320)), 0.8)
    for s, x, y, mm, turn in lay.SILK:
        put(im, k, (x - 70) / lay.K, (y - 215) / lay.K, s, mm, SILK, turn, BOLD if mm > 2 else FONT)
    from apple_art import apple_mask

    m = apple_mask(round(8 * k)).rotate(180)
    im.paste(SILK, (round((845 - 70) / lay.K * k - m.width / 2), round((448 - 215) / lay.K * k - m.height / 2)), m)
    d.ellipse([t * k for t in (214, 66, 221, 73)], fill=(240, 196, 36))


def top(c, k=12):
    _n, box, _h, nv, nu, words = c
    _u, _v, w, h = lay.area(*box)
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["body"])
    d = ImageDraw.Draw(im)
    ink = (200, 200, 202)
    rows = words.split("|") if words else []
    if words == "@lid":
        im.paste((26, 74, 52), (0, 0, im.width, im.height))
        q = im.width * 0.26
        d.rectangle((q, q, im.width - q, im.height - q), fill=(212, 214, 218))
        put(im, k, w / 2, h / 2 - 1.2, "MOTOROLA", 1.1, (90, 90, 94))
        put(im, k, w / 2, h / 2 + 1.2, "XPC106ARX66CG", 0.9, (90, 90, 94))
        return im.rotate(180)
    y = h / 2 - (len(rows) - 1) * 1.1
    if rows and rows[0] == "@apple":
        from apple_art import apple_mask

        m = apple_mask(round(5.4 * k))
        im.paste(ink, (round(w / 2 * k - m.width / 2), round(4 * k)), m)
        rows, y = rows[1:], h / 2 + 2.4
    elif rows and rows[0] == "@ati":
        put(im, k, w / 2, h * 0.24, "ATI", 4.0, ink, 0, BOLD)
        rows, y = rows[1:], h * 0.46
    for i, s in enumerate(rows):
        put(im, k, w / 2, y + i * 2.6, s.replace("(M)", "\u00a9"), min(1.7, w * 0.88 / max(4, len(s)) * 1.25), ink)
    d.ellipse([t * k for t in (0.8, 0.8, 1.9, 1.9)], fill=(24, 24, 26))
    return im.rotate(180)


def card(back=False, k=7.0):
    """Audio and video card, 145 x 104 mm: u from the rear bracket forward, upper edge above."""
    w, h = 145, 104
    im = Image.new("RGB", (round(w * k), round(h * k)), MASK)
    d, rng = ImageDraw.Draw(im), random.Random(971 + back)
    for _ in range(420):
        x, y = rng.uniform(4, w - 4), rng.uniform(6, h - 12)
        a, b = rng.uniform(-22, 22), rng.uniform(-16, 16)
        c = min(abs(a), abs(b))
        d.line(
            [(t[0] * k, t[1] * k) for t in ((x, y), (x + math.copysign(abs(a) - c, a), y), (x + a, y + b))],
            fill=mix(MASK, COPPER, rng.uniform(0.4, 0.9)),
            width=2,
        )
    for _ in range(560):
        x, y = rng.uniform(4, w - 4), rng.uniform(10, h - 12)
        a, b = (1.7, 0.9) if rng.random() < 0.5 else (0.9, 1.7)
        d.rectangle([t * k for t in (x - a / 2, y - b / 2, x + a / 2, y + b / 2)], fill=TIN)
        d.rectangle(
            [t * k for t in (x - a / 5, y - b / 5, x + a / 5, y + b / 5)],
            fill=rng.choice(((40, 40, 44), (160, 134, 104))),
        )
    if back:
        for x0, n in ((16, 22), (62, 34)):
            for i in range(n):
                for j in (0, 2.54):
                    d.ellipse([t * k for t in (x0 + i * 2.0, 5 + j, x0 + i * 2.0 + 1.3, 6.3 + j)], fill=TIN)
        put(im, k, 66, 14, "FC  Tested to comply with FCC Standards", 1.7)
        put(im, k, 66, 17, "FOR HOME OR OFFICE USE", 1.4)
        put(im, k, 88, 15, "CE", 3.4, SILK, 0, BOLD)
        d.rectangle([t * k for t in (96, 11, 132, 15.4)], fill=(236, 236, 232))
        for i in range(56):
            if i * 7 % 5 < 3:
                d.rectangle([t * k for t in (98 + i * 0.58, 11.7, 98.3 + i * 0.58, 14.6)], fill=(20, 20, 20))
    else:
        put(im, k, 78, 3.4, "APPLE COMPUTER, INC. \u00a9 1997,1998  820-0971-A   DAV", 1.6)
        put(im, k, 30, 3.4, "AIO", 1.6)
    d.rectangle([t * k for t in (0, h - 8, w, h - 6.8)], fill=mix(MASK, COPPER, 0.8))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def analog(back=False, k=4.6):
    """Phenolic analog board, 304 x 128 mm: u from the front edge to the rear, upper edge above."""
    w, h = lay.ANALOG[2] - lay.ANALOG[1], lay.ANALOG[4] - lay.ANALOG[3]
    im = Image.new("RGB", (round(w * k), round(h * k)), PHENOL)
    d, rng = ImageDraw.Draw(im), random.Random(17 + back)
    if back:
        for _ in range(150):
            x, y = rng.uniform(4, w - 30), rng.uniform(4, h - 20)
            pts = [
                (x, y),
                (x + rng.uniform(4, 40), y),
                (x + rng.uniform(4, 40), y + rng.uniform(3, 18)),
                (x, y + rng.uniform(3, 18)),
            ]
            d.polygon([(a * k, b * k) for a, b in pts], fill=mix((58, 92, 48), PHENOL, rng.uniform(0, 0.3)))
        for _ in range(700):
            x, y = rng.uniform(4, w - 4), rng.uniform(4, h - 4)
            d.ellipse([t * k for t in (x - 0.9, y - 0.9, x + 0.9, y + 0.9)], fill=TIN)
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for _ in range(330):
        x, y = rng.uniform(5, w - 5), rng.uniform(5, h - 5)
        a = rng.choice((5.0, 7.6, 10.0))
        up = rng.random() < 0.6
        d.line([t * k for t in ((x, y, x, y + a) if up else (x, y, x + a, y))], fill=(206, 206, 198), width=3)
        if rng.random() < 0.4:
            put(im, k, x + 2, y + 1, rng.choice("RCDJ") + str(rng.randint(101, 799)), 1.3, (240, 232, 214))
    for i, c in enumerate("FEDCB"):
        put(im, k, 20 + i * 62, 5, c, 4.0, (240, 232, 214))
    put(im, k, w - 60, h - 5, "94V-0  6870T088A12", 1.8, (240, 232, 214))
    d.rectangle([t * k for t in (120, 30, 190, 84)], outline=(240, 232, 214), width=2)
    return im


def perf(k=12, hole=(40, 42, 44), sheet=(176, 182, 184)):
    """One field of the perforated steel, 44 x 32 mm; it repeats."""
    im = Image.new("RGB", (44 * k, 32 * k), sheet)
    d = ImageDraw.Draw(im)
    for j in range(5):
        for i in range(5):
            x, y, r = i * 11 + (5.5 if j % 2 else 0), j * 8, 2.4
            d.ellipse([t * k for t in (x - r, y - r, x + r, y + r)], fill=mix(hole, sheet, 0.45))
            d.ellipse([t * k for t in (x - r * 0.9, y - r, x + r * 0.9, y + r * 0.76)], fill=hole)
    return im


def louvre(k=8):
    im = Image.new("RGB", (204 * k // 2, 124 * k // 2), (186, 190, 192))
    d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(14):
            x, y = (i + 0.6 + 0.5 * (j % 2)) * 7 * k, (j + 0.6) * 7.4 * k
            d.rounded_rectangle((x - 2.3 * k, y - 2.6 * k, x + 2.3 * k, y + 2.6 * k), k, fill=(44, 46, 50))
            d.arc((x - 2.3 * k, y - 2.6 * k, x + 2.3 * k, y + 2.6 * k), 20, 160, fill=(232, 234, 236), width=3)
    return im


def labels():
    out = {}

    def bar(a, x0, y0, x1, y1, seed=3):
        rng, x = random.Random(seed), x0
        while x < x1:
            w = rng.choice((0.3, 0.3, 0.6))
            a.d.rectangle([v * a.k for v in (x, y0, x + w, y1)], fill=a.ink)
            x += w + rng.choice((0.3, 0.6))

    a = Label(84, 72, 6, (236, 236, 242), (40, 40, 60))
    a.apple(76, 3, 5)
    a.text(20, 6, "100MB Z100i  655-0537", 2.0, 40)
    a.text(48, 14, "SCSI Address Setting", 2.0, 30)
    a.text(48, 18, "* Factory Setting", 1.7, 24)
    a.box(30, 24, 74, 33, 0.3)
    a.box(44, 26, 72, 31, 0.25)
    a.text(6, 14, "+5 --- 0.8A. Max.", 2.0, 26)
    a.text(6, 18, "MODEL: Z100Si ZIP", 2.0, 27, BOLD)
    a.text(16, 45, "CE", 4.4, 8)
    a.ru(28, 45, 3.6)
    a.lines(48, 42, 2.8, 1.6, (("Assembled in MALAYSIA", 28), ("with foreign and", 20), ("USA components", 20)))
    a.text(6, 58, "iomega", 3.0, 16, BOLD)
    bar(a, 30, 54, 74, 62)
    out["l_zip"] = a.done()
    a = Label(62, 27, 7, (238, 237, 232), (36, 36, 40))
    a.text(3, 5, "Panasonic", 2.6, 16, BOLD)
    a.text(3, 10, "JU-268A016C", 3.0, 24)
    bar(a, 3, 12, 52, 17, 5)
    a.text(3, 20, "Matsushita Communication Industrial Co., Ltd.", 1.6, 44)
    a.text(3, 24.6, "Made in The Philippines", 1.8, 20)
    a.ru(48, 25, 3.0)
    a.round_mark(57, 23.4, 2.4, "SA", 1.8)
    out["l_floppy"] = a.done()
    a = Label(72, 33, 8, (240, 240, 244), (24, 24, 30))
    a.text(4, 6, "Quantum\u00ae", 3.4, 22, SERIF)
    a.lines(
        30,
        3.6,
        1.6,
        0.95,
        (
            ("COVERED UNDER U.S. PATENTS: 4,538,193; 4,669,004;", 32),
            ("4,675,652; 4,730,321; 4,772,974; 4,783,705; 4,819,153;", 32),
            ("4,882,671; 5,005,089; 5,119,254; 5,170,299; 5,231,545;", 32),
            ("5,475,540; 5,521,945; 5,530,326; OTHER PATENTS PENDING", 32),
        ),
    )
    a.text(30, 11.6, "POWER REQ: 5/12V --- 650/720mA", 1.4, 32)
    a.rule(2, 13, 64, 13)
    a.text(4, 18.6, "CE", 3.6, 7)
    a.apple(12.4, 14.4, 4.6)
    a.text(20, 19.8, "4.0GB FBSEA 655-0511", 1.7, 24)
    bar(a, 22, 14, 62, 17, 8)
    a.text(27, 24.4, "Quantum Fireball\u2122SE", 2.2, 22)
    a.text(22, 28, "Made in Japan", 1.7, 13)
    a.text(46, 28, "3.5 SERIES", 2.0, 15, BOLD)
    a.text(8, 31.6, "WARNING: REMOVAL OF LABEL, COVER, OR TOP SCREWS VOIDS WARRANTY", 1.2, 48)
    out["l_disk"] = a.done()
    a = Label(80, 40, 6, (236, 236, 232), (36, 36, 40))
    a.apple(4, 3, 6)
    a.text(14, 7, "CD-ROM DRIVE UNIT  24x ATAPI", 2.6, 54, BOLD)
    a.text(14, 12, "CLASS 1 LASER PRODUCT", 2.2, 40)
    a.box(4, 15, 76, 27, 0.4)
    a.lines(7, 19, 3.4, 1.7, (("CAUTION: INVISIBLE LASER RADIATION WHEN OPEN.", 60), ("DO NOT STARE INTO BEAM.", 34)))
    a.text(4, 33, "DC +5V 1.2A   DC +12V 0.9A", 2.0, 40)
    bar(a, 4, 35, 50, 38.4, 4)
    out["l_cd"] = a.done()
    a = Label(
        71, 124, 5, (188, 192, 196), (66, 70, 74)
    )  # end plate of the power supply, seen from the rear: the outer side is on the left
    a.d.rectangle([v * a.k for v in (37, 1, 70, 123)], fill=(168, 173, 178), outline=(120, 124, 128), width=3)
    a.d.rectangle([v * a.k for v in (49, 8, 60, 46)], fill=(238, 238, 232))
    for i in range(48):
        if i * 5 % 7 < 4:
            a.d.rectangle([v * a.k for v in (50, 9 + i * 0.75, 55, 9.4 + i * 0.75)], fill=(20, 20, 22))
    a.d.ellipse([v * a.k for v in (8, 4, 24, 20)], fill=(208, 212, 214), outline=(120, 124, 128), width=2)
    im = a.done()
    for x, y, s, mm, turn in (
        (42, 76, "SHIELD POWER", 3.4, 90),
        (47, 86, "PA581", 3.4, 90),
        (4, 26, "FENCE POWER", 3.0, 90),
        (18, 112, "605-1653-02", 2.6, 0),
    ):
        put(im, 5, x, y, s, mm, (242, 244, 246), turn)
    out["l_psu"] = im
    a = Label(30, 11, 6, (240, 240, 236), (30, 30, 34))
    a.text(4, 5, "6174Z-1009A", 2.6, 22)
    a.text(8, 9.4, "3TD 09", 2.4, 13)
    out["l_flyback"] = a.done()
    a = Label(54, 12, 6, (240, 240, 236), (30, 30, 34))
    a.text(8, 4, "APPLE P/N: 620-1076-A", 2.0, 34)
    bar(a, 5, 5, 48, 11, 6)
    out["l_chassis"] = a.done()
    a = Label(24, 8, 7, (238, 238, 240), (40, 44, 80))
    bar(a, 1.6, 1.2, 15, 5, 9)
    a.text(1.6, 7.2, "266 / 66 / 2:1", 1.5, 14)
    out["l_cpu"] = a.done()
    for key, n in (("ram", 8), ("rom", 4)):  # memory module, 133 x 25 mm
        im = Image.new("RGB", (133 * 5, 25 * 5), (24, 96, 56))
        d = ImageDraw.Draw(im)
        for i in range(n):
            x = 8 + (i * 15.4 if n == 8 else 12 + i * 28)
            d.rectangle([v * 5 for v in (x - 0.8, 5, x + 11.2, 19)], fill=TIN)
            d.rectangle([v * 5 for v in (x, 4.4, x + 10.4, 19.6)], fill=(38, 38, 42))
            put(im, 5, x + 5.2, 11, "HYUNDAI" if n == 8 else "APPLE", 1.3, (190, 190, 194))
        for i in range(84):
            d.rectangle([v * 5 for v in (3 + i * 1.52, 22.4, 4 + i * 1.52, 25)], fill=(206, 174, 88))
        out["l_" + key] = im
    return out


def gratings():
    """Upper faces of sockets: rows of contacts in their body colour."""
    out = {}
    for name, w, h, n, col, rows in (
        ("dimm", 150, 6, 84, (26, 26, 29), 2),
        ("pci", 88, 9.6, 60, (232, 228, 214), 2),
        ("perch", 125, 8, 80, (96, 66, 52), 2),
    ):
        im = Image.new("RGB", (w * 6, round(h * 6)), col)
        d = ImageDraw.Draw(im)
        d.rectangle((9, h * 2.5, w * 6 - 9, h * 3.5), fill=mix(col, (0, 0, 0), 0.6))
        for i in range(n):
            x = (4 + i * (w - 8) / (n - 1)) * 6
            for r in range(rows):
                y = h * 6 * (0.27 + 0.46 * r)
                d.rectangle((x - 2, y - h * 0.5, x + 2, y + h * 0.5), fill=mix(col, (30, 24, 14), 0.75))
        out["s_" + name] = im
    im = Image.new("RGB", (60, 240), (228, 224, 206))
    d = ImageDraw.Draw(im)
    for i in range(10):
        for j in range(2):
            d.rounded_rectangle((8 + j * 24, 6 + i * 23.4, 26 + j * 24, 22 + i * 23.4), 4, fill=(70, 62, 48))
    out["s_power"] = im
    return out


def artwork(a):
    pics = (
        {
            "board": board(),
            "board_b": board(True, 4.0),
            "card": card(),
            "card_b": card(True),
            "analog": analog(),
            "analog_b": analog(True, 3.0),
            "louvre": louvre(),
        }
        | labels()
        | gratings()
    )
    im = Image.new("RGB", (40, 700), (188, 188, 192))
    d = ImageDraw.Draw(im)
    for i in range(50):
        d.rectangle((0, i * 14, 40, i * 14 + 3), fill=(142, 142, 148))
    d.rectangle((0, 686, 40, 700), fill=(176, 40, 130))
    pics["ribbon"] = im
    for c in lay.CHIPS:
        pics["ic:" + c[0]] = top(c)
        for n in c[3:5]:
            if n:
                pics.setdefault(f"pins{n}", pinrow(n, 0.8))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    pics = {n: p.convert("RGB") for n, p in pics.items()}
    w = 3400
    at, used = pack(pics, w, 5000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/g3_inside.png")
    perf().save(f"{a}/g3_perf.png")
    print("[hq] g3_inside", w, "x", h)
    return {"xt": {"rects": rects, "patch": patch}}
