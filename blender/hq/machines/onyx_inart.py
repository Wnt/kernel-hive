"""Printed matter for the inside of the Onyx rack: six circuit boards, the midplane, tops of packages and heat sinks, labels, in
one opaque atlas `onyx_inside.png`. Boards are drawn from onyx_layout.py. Only wording that can be read in a photo is set;
part numbers, revisions and bar codes of single boards are left out."""

import math
import random

import art
from bits import PATCHES

from machines import onyx_layout as lay
from machines import onyx_plates as plates
from machines.ibm5160_open_art import mix, pack, words
from machines.onyx_art import word
from machines.onyx_marks import SILICON_GRAPHICS

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

K = 2.7  # pixels a millimetre of a board
SILK = (206, 214, 204)
TIN = (176, 180, 172)
MASK = {
    "mc3": (18, 48, 46),
    "ip25": (16, 70, 50),
    "io4": (18, 58, 52),
    "ge12": (34, 62, 50),
    "rm6": (28, 66, 50),
    "dg4": (36, 62, 52),
}
COLOURS = {
    **PATCHES, "canwhite": (206, 206, 198), "canpurple": (74, 62, 120), "canbody": (58, 36, 40), "cream": (214, 206, 180), "ivory": (216, 208, 186), "frame": (150, 160, 152),
    "alu": (168, 171, 175), "aludark": (140, 143, 146), "sink": (24, 24, 27), "sinkpurple": (40, 26, 38), "sinkblue": (24, 82, 132), "copper": (184, 108, 62), "ceramic": (42, 34, 32),
    "green": (20, 74, 54), "pcbg": (28, 96, 66), "carrier": (20, 20, 22), "zinc": (164, 170, 172), "zincdark": (112, 118, 120), "chrom": (178, 160, 98), "brassy": (150, 126, 66),
    "grey": (160, 162, 158), "blower": (26, 26, 28), "blade": (96, 96, 98), "hub": (176, 156, 92), "tab": (24, 132, 82), "label": (232, 232, 226), "drive": (28, 28, 31), "red": (168, 40, 46),
    "tant": (206, 158, 66), "dip": (74, 56, 50), "wwhite": (222, 216, 204), "worange": (206, 96, 44), "wyellow": (222, 184, 82), "sleeve": (22, 22, 24), "steeldark": (92, 96, 96), "simmsocket": (112, 58, 34), "violet": (176, 104, 184), "maroon": (104, 22, 40), "contact": (126, 92, 72), "zinclight": (232, 234, 232), "bay": (52, 55, 58), "orange": (206, 128, 34), "cord": (112, 96, 62), "void": (8, 8, 9),
}  # fmt: skip


def speckle(im, rng, n, tones, r=(0.6, 1.4)):
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, q = rng.uniform(0, im.width), rng.uniform(0, im.height), rng.uniform(*r)
        d.ellipse((x - q, y - q, x + q, y + q), fill=rng.choice(tones))


def board(b):
    base = MASK[b.name]
    k, rng = K, random.Random(b.name)
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d = ImageDraw.Draw(im)
    copper, plane = mix(base, (96, 160, 120), 0.5), mix(base, (150, 170, 130), 0.42)
    R = lambda a, h, w, t: ((a - w / 2) * k, (b.h - h - t / 2) * k, (a + w / 2) * k, (b.h - h + t / 2) * k)  # noqa: E731
    for i in range(1, 9):  # split lines of the inner planes shine through
        d.line((i * 45 * k, 0, i * 45 * k, im.height), fill=plane, width=1)
        d.line((0, i * 41 * k, im.width, i * 41 * k), fill=plane, width=1)
    if b.name == "mc3":  # bare field without parts in the revision photographed in the rack
        field = R(29, 280, 46, 130)
        d.rectangle(field, fill=(38, 128, 86), outline=(120, 170, 130))
    spots = [(q[1], q[2]) for q in (*b.parts, *b.prints)]
    for _ in range(420):  # track bundles from part to part
        x, y = rng.choice(spots)
        x, y = x + rng.uniform(-14, 14), y + rng.uniform(-14, 14)
        dx, dy = rng.uniform(-46, 46), rng.uniform(-46, 46)
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        for i in range(rng.choice((2, 3, 5, 8))):
            o = i * 1.1
            pts = [(x, y + o), (x + dx - sx * c, y + o), (x + dx, y + o + sy * c), (x + dx, y + dy)]
            d.line([(u * k, (b.h - v) * k) for u, v in pts], fill=mix(base, copper, rng.uniform(0.4, 0.8)), width=1)
    for _ in range(1500):  # plated holes, small resistors and capacitors
        x, y = rng.uniform(3, b.w - 14) * k, rng.uniform(3, b.h - 3) * k
        if rng.random() < 0.72:
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(118, 132, 108))
        else:
            w, h = rng.choice(((5, 3), (3, 5)))
            d.rectangle((x, y, x + w, y + h), fill=TIN)
            d.rectangle(
                (x + 1, y + 1, x + w - 1, y + h - 1), fill=rng.choice(((36, 36, 38), (150, 116, 70), (36, 36, 38)))
            )
    for kind, a, h, w, t in b.prints:
        q = R(a, h, w, t)
        if kind == "bare":  # empty place of a pin grid array
            d.rectangle(q, fill=(146, 148, 128))
            n = int(w / 1.6)
            for i in range(n):
                for j in range(n):
                    x, y = q[0] + (i + 0.5) * (q[2] - q[0]) / n, q[1] + (j + 0.5) * (q[3] - q[1]) / n
                    d.point((x, y), fill=(84, 92, 74))
            d.rectangle(R(a, h, w * 0.5, t * 0.5), fill=mix(base, (0, 0, 0), 0.25), outline=(120, 124, 104))
            continue
        side = {"tant": (190, 188, 178), "empty": (124, 134, 118)}.get(kind, TIN)
        long_a = w >= t
        if kind in ("empty", "chip"):
            for s in (-1, 1):
                d.rectangle(R(a + s * w * 0.46, h, w * 0.08, t * 0.86), fill=side)
                d.rectangle(R(a, h + s * t * 0.46, w * 0.86, t * 0.08), fill=side)
        elif long_a:
            for s in (-1, 1):
                d.rectangle(R(a, h + s * t * 0.42, w * 0.94, t * 0.16), fill=side)
        else:
            for s in (-1, 1):
                d.rectangle(R(a + s * w * 0.42, h, w * 0.16, t * 0.94), fill=side)
        if kind == "empty":
            d.rectangle(R(a, h, w * 0.78, t * 0.78), fill=mix(base, (0, 0, 0), 0.12))
        else:
            f = (206, 158, 66) if kind == "tant" else (46, 47, 50)
            e = (0.84, 0.72) if long_a else (0.72, 0.84)
            e = (0.84, 0.84) if kind == "chip" else e
            d.rectangle(R(a, h, w * e[0], t * e[1]), fill=f)
            if kind == "chip":
                d.line([(q[0] + 5, (q[1] + q[3]) / 2), (q[2] - 5, (q[1] + q[3]) / 2)], fill=(118, 118, 116), width=1)
    for a, h, dia, *_ in b.cans:
        r = (dia / 2 + 0.9) * k
        d.ellipse((a * k - r, (b.h - h) * k - r, a * k + r, (b.h - h) * k + r), outline=SILK, width=1)
    for kind, a, h, w, t, *_ in b.parts:
        if kind in ("sinkp", "sinkb"):  # solder tails of the package under the heat sink
            d.rectangle(R(a, h, w + 5, t + 5), fill=TIN)
            d.rectangle(R(a, h, w + 2.6, t + 2.6), fill=(60, 62, 62))
    if b.name == "mc3":  # white printed grid and round stamps on the bare field
        d.rectangle(field, fill=(38, 128, 86), outline=SILK, width=2)
        x0, y0, x1, y1 = field
        for i in (0.25, 0.5, 0.75):
            d.line((x0, y0 + (y1 - y0) * i, x1, y0 + (y1 - y0) * i), fill=SILK, width=2)
        d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=SILK, width=2)
        for u, v in ((0.3, 0.36), (0.75, 0.36), (0.3, 0.75), (0.75, 0.88)):
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            d.ellipse((x - 13, y - 13, x + 13, y + 13), outline=(18, 62, 42), width=2)
            d.line((x - 7, y, x + 7, y), fill=(18, 62, 42), width=2)
    if b.name == "dg4":
        logo(im, k, b.h, 168, 150, 66, 90)
    elif b.name == "ge12":
        logo(im, k, b.h, 208, 266, 48, 90)
    elif b.name == "ip25":
        logo(im, k, b.h, 88, 167, 42, 90)
    elif b.name == "io4":
        logo(im, k, b.h, 126, 221, 62)
        cube(im, 119 * k, (b.h - 226) * k, 6 * k)
        words(im, k, b.h, 160, 215, "Computer Systems", 4, SILK)
    return im


def logo(im, k, h, a, z, mm, turn=0):
    """Traced two-word mark, `mm` wide, its lower left corner at a, z; turned by quarter turns."""
    t = word(SILICON_GRAPHICS, mm, k * 5, SILK)
    t = t.resize((round(t.width / 5), round(t.height / 5)), Image.LANCZOS).rotate(turn, expand=True)
    im.paste(t, (round(a * k), round((h - z) * k - t.height)), t)


def cube(im, x, y, r):
    """The maker's cube of bent tube, as a small outline print."""
    d = ImageDraw.Draw(im)
    p = [(x + r * math.sin(math.pi * i / 3), y - r * math.cos(math.pi * i / 3)) for i in range(6)]
    w = max(2, round(r * 0.24))
    d.line([*p, p[0]], fill=SILK, width=w, joint="curve")
    for i in (1, 3, 5):
        d.line((x, y, x + (p[i][0] - x) * 0.72, y + (p[i][1] - y) * 0.72), fill=SILK, width=w)


def deck(b, i):
    """One of the two boards that ride on the I/O board: a cut from the same drawing."""
    a, h, w, t = b.decks[i]
    im = board(b).crop([round(v * K) for v in (a - w / 2, b.h - h - t / 2, a + w / 2, b.h - h + t / 2)])
    if not i:
        logo(im, K, t, w - 26, t * 0.34, 58, 90)
        cube(im, (w - 21) * K, (t * 0.66 + 7) * K, 5.5 * K)
        for u, s, mm in (
            (12, "Computer Systems", 4.4),
            (33, "MEZ SCIP", 3.4),
            (39, "COPYRIGHT SILICON GRAPHICS INC", 3),
        ):
            words(im, K, t, w - u, t * 0.56, s, mm, SILK, 90)
    return im


def pga(lid=None):
    """Pin side of an LSI package: near-black field with fine light pins, a metal lid or the stepped bare middle."""
    k, n = 6, 25
    im = Image.new("RGB", (n * k, n * k), (34, 27, 25))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            u, v = abs(i - 12), abs(j - 12)
            if lid or not (u < 7 and v < 4 or u < 4 and v < 7 or u < 6 and v < 6):
                d.ellipse((i * k + 2, j * k + 2, i * k + 4, j * k + 4), fill=(158, 150, 132))
    if lid:
        d.rectangle((48, 48, 101, 101), fill=lid, outline=mix(lid, (30, 16, 8), 0.45), width=2)
        for i in range(12):
            d.line((50, 50 + 4 * i, 99, 50 + 4 * i), fill=mix(lid, (255, 226, 180), 0.12 + 0.1 * math.sin(i)), width=3)
        t = art.text("LSI", "Nimbus Sans", 15, mix(lid, (30, 16, 8), 0.7), 1)
        im.paste(t, (56, 54), t)
    else:
        for box in ((32, 50, 117, 99), (50, 32, 99, 117), (38, 38, 111, 111)):
            d.rectangle(box, fill=(17, 14, 15))
    return im


def lidded():
    im = Image.new("RGB", (120, 120), (78, 100, 38))
    d = ImageDraw.Draw(im)
    for i in range(20):
        for j in (*range(3), *range(17, 20)):
            for x, y in ((i, j), (j, i)):
                d.point((x * 6 + 3, y * 6 + 3), fill=(188, 184, 120))
    d.rounded_rectangle((28, 28, 92, 92), 6, fill=(14, 15, 17), outline=(150, 150, 104), width=2)
    for i in range(4):
        d.line((42, 44 + 10 * i, 72 - 6 * (i % 2), 44 + 10 * i), fill=(176, 178, 176), width=3)
    return im


def simm():
    """Face of a memory module: dark chips side by side, only thin green lines between them."""
    im = Image.new("RGB", (560, 96), (34, 78, 62))
    d = ImageDraw.Draw(im)
    for i in range(12):
        x = 7 + 45.6 * i
        for y in (8, 46):
            for j in range(9):
                d.rectangle((x + 3 + 4.4 * j, y, x + 5 + 4.4 * j, y + 33), fill=(150, 154, 146))
            d.rectangle((x + 1, y + 4, x + 42, y + 29), fill=(38, 39, 41))
            d.line((x + 5, y + 14, x + 26, y + 14), fill=(78, 80, 80), width=2)
    for i in range(100):
        d.rectangle((6 + 5.5 * i, 86, 9 + 5.5 * i, 95), fill=(170, 126, 62))
    return im


def foam():
    rng = random.Random(3)
    im = Image.new("RGB", (450, 320), (104, 102, 98))
    speckle(im, rng, 7000, ((124, 122, 118), (78, 77, 75), (140, 138, 133)), (0.6, 1.8))
    speckle(im, rng, 1700, ((236, 236, 230), (190, 190, 184)), (0.4, 0.9))
    return im


def pins(n, k, base, tip, cell=0.62, shade=(0, 0, 0)):
    """Pin-fin heat sink from above."""
    im = Image.new("RGB", (n * k, n * k), mix(base, shade, 0.6))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            x, y, q = i * k, j * k, k * (1 - cell) / 2
            d.rectangle((x + q, y + q, x + k - q, y + k - q), fill=tip)
    return im


def sinkd():
    im = Image.new("RGB", (170, 170), (22, 18, 22))
    d = ImageDraw.Draw(im)
    for i in range(24):
        d.line((4 + 7 * i, 0, 4 + 7 * i, 170), fill=(52, 40, 46), width=2)
    for r, c in ((13, (132, 88, 60)), (9, (206, 158, 116)), (4, (150, 100, 66))):
        d.ellipse((85 - r, 85 - r, 85 + r, 85 + r), fill=c)
    return im


def din():
    """Three-row 96-way connector, seen end on; its long side runs down the picture."""
    k = 5
    im = Image.new("RGB", (13 * k, 97 * k), (214, 206, 180))
    d = ImageDraw.Draw(im)
    for i in range(32):
        for x in (3.9, 6.5, 9.1):
            y = 9 + i * 2.54
            d.rectangle((x * k - 3, y * k - 3, x * k + 3, y * k + 3), fill=(120, 108, 82))
    return im


def sticker(lines, w, h, mm, k=7, head=None):
    """White label; the lines read upwards on the machine, so it is drawn lying down."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (234, 234, 230))
    rows = ([(head, mm * 1.35)] if head else []) + [(s, mm) for s in lines]
    for i, (s, m) in enumerate(rows):
        t = art.text(
            s, "Helvetica:bold:oblique" if head and i == 0 else "Helvetica:oblique", m * k * 1.37, (36, 36, 38), 1
        )
        im.paste(
            t, (round(im.width / 2 - t.width / 2), round((i + 0.7) * im.height / (len(rows) + 0.4) - t.height / 2)), t
        )
    return im


def bars(w, h, k, n, ink=(120, 120, 118)):
    """Print too small to read in the photo: grey lines instead of words."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (232, 232, 226))
    d, rng = ImageDraw.Draw(im), random.Random(n)
    for i in range(n):
        y = (i + 0.7) * im.height / (n + 0.4)
        d.line((3, y, im.width * rng.uniform(0.6, 0.95), y), fill=ink, width=max(1, round(h * k / n * 0.28)))
    return im


def perforated(w=100, h=28, k=5, p=4.4, bg=(170, 174, 172)):
    im = Image.new("RGB", (w * k, h * k), bg)
    d, odd, y = ImageDraw.Draw(im), 0, p / 2
    while y < h:
        x = p / 2 + odd * p / 2
        while x < w:
            d.ellipse(((x - 1.6) * k, (y - 1.6) * k, (x + 1.6) * k, (y + 1.6) * k), fill=(26, 27, 28))
            x += p
        y, odd = y + p * 0.87, 1 - odd
    return im


def ribbon(col, dark, n=20, w=16):
    im = Image.new("RGB", (w, n * 6), col)
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 6, w, i * 6), fill=dark, width=2)
    return im


def artwork(a):
    bs = lay.boards()
    pics = {n: board(b) for n, b in bs.items()}
    pics |= {f"io4_{i}": deck(bs["io4"], i) for i in (0, 1)}
    pics |= {f"solder_{n}": plates.solder(b) for n, b in bs.items()}
    front = [lay.slot_x(n) for n in (2, 4, 6, 8, 10)] + list(lay.POWER_X)
    rear = [lay.slot_x(n) for n in (*range(1, 12, 2), *range(12, 22))]
    ground = COLOURS["carrier"]
    caution = sticker(
        ("This assembly is part of the cooling system.", "Remove only when replacing with a PCB assembly."),
        120,
        18.4,
        3.5,
        head="CAUTION",
    )
    yellow = Image.new("RGB", (216, 60), (222, 184, 40))
    d = ImageDraw.Draw(yellow)
    for i in range(7):  # black print on the yellow label, too small in the photo to read
        d.rectangle((14 + 28 * i, 14, 32 + 28 * i, 34), fill=(28, 26, 22))
    d.line((14, 47, 180, 47), fill=(40, 36, 28), width=4)
    pics |= {
        "mid_front": plates.midplane(front, False), "mid_rear": plates.midplane(rear, True), "scsi_plane": plates.scsi_plane(), "vme_plane": plates.vme_plane(),
        "sinkp": pins(12, 9, (38, 26, 36), (64, 46, 58)), "sinkb": pins(14, 9, (22, 78, 126), (54, 132, 190)), "sinkd": sinkd(), "pga": pga((196, 112, 58)), "pgag": pga((212, 176, 92)), "pgab": pga(), "lidded": lidded(),
        "simm": simm(), "din": din(), "foam": foam(), "dividers": plates.dividers(), "perf": perforated(), "bezel": plates.bezel(), "back": plates.panel_back(), "chromate": plates.chromate(), "holes": perforated(60, 60, 5, 5.2, (160, 166, 166)),
        "caution": plates.rounded(caution, 20, ground), "tag": plates.rounded(bars(54, 11, 6, 3), 8, ground), "drivelabel": bars(74, 36, 6, 7), "drivelabel2": bars(38, 18, 6, 4), "yellow": yellow, "plugtag": bars(26, 6, 6, 1),
        "dip": bars(26, 9, 6, 2), "blowerlabel": bars(62, 26, 6, 5), "ribbon": ribbon((168, 170, 168), (128, 130, 130)), "sleeve": plates.sleeve(), "mesh": perforated(60, 60, 5, 3.4, (74, 70, 60)), "meshb": perforated(108, 94, 3, 3.6, (138, 122, 110)),
        "meshd": perforated(114, 110, 3, 3.0, (72, 62, 50)), "sidewall": plates.sidewall(), "cantop": plates.cantop(), "pincon": plates.pincon(), "rim": Image.new("RGB", (14, 14), (214, 220, 218)),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 3720
    at, used = pack(pics, w, 5200)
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
    im.save(f"{a}/onyx_inside.png")
    plates.shine(pics, at, w, h, f"{a}/onyx_inside_shine.png")
    print("[hq] onyx_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
