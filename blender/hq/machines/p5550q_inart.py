"""Printed matter for the inside of the p5 550Q: boards, chip tops, contacts, labels and the plain colours, in one opaque atlas
`p5_inside.png`. The boards are drawn from p5550q_layout.py. Labels are set anew and carry no serial numbers.
"""

import math
import random

import art
from bits import PATCHES

from machines import es40_inart as ei
from machines import p5550q_art as shell
from machines import p5550q_layout as lay
from machines.ibm5160_open_art import mix, pack, words

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

COLOURS = {
    **PATCHES, "tant": (212, 176, 92), "redcap": (222, 66, 34), "ceramic": (176, 158, 130), "tin": (206, 206, 200), "ivory": (222, 212, 180),
    "zinc": (158, 162, 165), "zincdark": (112, 116, 119), "alu": (188, 190, 192), "aludark": (140, 142, 143), "pcbg": (20, 62, 52), "blade": (30, 30, 33),
    "pci": (226, 226, 214), "label": (236, 235, 228), "drivemetal": (164, 167, 168), "bgabody": (150, 146, 134), "lid": (188, 176, 156), "copper": (158, 80, 52),
    "copperlit": (188, 112, 78), "terra": (158, 54, 34), "ibmblue": (74, 104, 190), "guard": (186, 188, 188), "steel": (182, 186, 189), "greenlamp": (44, 66, 46),
    "amberlamp": (92, 70, 40), "void": (8, 8, 9), "clear": (188, 200, 190), "led": (150, 214, 60),
}  # fmt: skip
LOOK = {
    "p5sys": ((18, 62, 50), (44, 108, 84), 3.4),
    "p5cpu": ((16, 58, 56), (44, 104, 92), 5.0),
    "p5gfx": ((20, 66, 40), (52, 118, 74), 6.0),
    "p5back": ((20, 62, 46), (50, 110, 80), 4.0),
}


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def bare(b, back, k):
    """Mask over copper: planes, bundles of tracks and vias."""
    base, copper, _ = LOOK[b.name]
    w, h = round(b.w * k), round(b.h * k)
    im = Image.new("RGB", (w, h), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    for _ in range(int(b.w * b.h / 2600) + 3):
        x, y, u, v = rng.uniform(0, b.w), rng.uniform(0, b.h), rng.uniform(14, 60), rng.uniform(8, 34)
        d.rectangle((x * k, y * k, (x + u) * k, (y + v) * k), fill=mix(base, copper, rng.uniform(0.04, 0.16)))
    ends = [(q[1], q[2]) for q in b.parts if q[0] not in ("cap", "red")]
    for _ in range(int(b.w * b.h / 300)):
        x, y = rng.choice(ends)
        x += rng.uniform(-12, 12)
        dx, dy = rng.uniform(-90, 90), rng.uniform(-50, 50)
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        tint = mix(base, copper, rng.uniform(0.25, 0.7))
        for i in range(rng.choice((2, 4, 6, 9))):
            o = i * 0.85
            pts = [(x, y + o), (x + dx - sx * c, y + o), (x + dx, y + o + sy * c), (x + dx, y + dy + sy * 6)]
            d.line([(u * k, (b.h - v) * k) for u, v in pts], fill=tint, width=max(1, round(0.25 * k)))
    for _ in range(int(b.w * b.h / 45)):
        x, y, r = rng.uniform(2, b.w - 2) * k, rng.uniform(2, b.h - 2) * k, 0.32 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(((150, 146, 112), (112, 126, 104), (84, 100, 84))))
    return im, d


def tails(d, k, b, a, h, ln, rows):
    """Soldered pins of a connector on the back of a board."""
    for i in range(int(ln / 1.9)):
        for j in range(rows):
            x, y, r = (a - ln / 2 + 1.9 * i) * k, (b.h - h - (j - (rows - 1) / 2) * 2.2) * k, 0.6 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(192, 196, 188))


def board(b, back=False):
    k = LOOK[b.name][2] * (0.62 if back else 1.0)
    im, d = bare(b, back, k)
    if not back:
        for q in b.parts:
            ei.pads(d, k, b.h, q)
        for q in b.prints:
            ei.low(d, k, b.h, q)
    if b.name == "p5sys":
        if back:
            for y in (786, 842, 898, 966, 1029):
                tails(d, k, b, *b.mm(lay.SLOT[0], y), lay.SLOT[1] - 6, 3)
            for y in lay.CARD_PLUGS:
                tails(d, k, b, *b.mm(315, y), 126, 5)
            for y in lay.CARD_BOXES:
                tails(d, k, b, *b.mm(615, y), 142, 4)
            for y in lay.SUPPLY_PLUGS:
                tails(d, k, b, *b.mm(592, y), 84, 4)
        else:
            say = lambda x, y, s, mm=3.0: words(im, k, b.h, *b.mm(x, y), s, mm, ei.SILK)  # noqa: E731
            for i, y in enumerate((786, 842, 898, 966, 1029)):
                say(345, y, f"C{i + 1}")
            for x, y, s in (
                (750, 128, "E1"),
                (750, 295, "E2"),
                (530, 458, "C12"),
                (530, 622, "C11"),
                (815, 557, "C9"),
                (815, 720, "C8"),
                (887, 545, "A4"),
                (791, 940, "A1"),
                (896, 940, "A2"),
                (980, 330, "SW1"),
            ):
                say(x, y, s)
    elif b.name == "p5gfx":
        gold = (208, 172, 82)
        for a0, a1 in ((33, 75), (80, 116)):
            for i in range(int((a1 - a0) / 1.27)):
                x = a0 + 0.3 + 1.27 * i
                d.rectangle((x * k, (b.h - 7) * k, (x + 0.8) * k, (b.h - 0.4) * k), fill=gold)
        words(im, k, b.h, 60, 92, "GXT135P", 3.0, ei.SILK)
    for a, h, r in b.holes:
        for q, f in ((r + 1.2, (156, 152, 120)), (r, (14, 16, 15))):
            d.ellipse(((a - q) * k, (b.h - h - q) * k, (a + q) * k, (b.h - h + q) * k), fill=f)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def dimm(w=133.35, h=30.0, k=6):
    """DDR2 module: nine memories and the two register chips."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (22, 88, 62))
    d = ImageDraw.Draw(im)
    for i in range(9):
        x = 9.0 + 12.6 * i + (4 if i > 4 else 0)
        d.rectangle(((x - 5.6) * k, 5 * k, (x + 5.6) * k, 18 * k), fill=(34, 34, 37), outline=(60, 60, 62))
        d.ellipse(((x - 4.8) * k, 16 * k, (x - 4.0) * k, 16.8 * k), fill=(70, 70, 72))
        d.rectangle(((x - 4) * k, 20 * k, (x - 2.6) * k, 22.4 * k), fill=(176, 158, 130))
        d.rectangle(((x + 1) * k, 20 * k, (x + 2.4) * k, 22.4 * k), fill=(176, 158, 130))
    d.rectangle((42 * k, 1.2 * k, 92 * k, 4.4 * k), fill=(232, 232, 226))
    for i in range(120):
        x = 5 + i * 1.02 + (3 if i > 63 else 0)
        d.rectangle((x * k, (h - 3.4) * k, (x + 0.7) * k, (h - 0.3) * k), fill=(208, 172, 82))
    return im


def grille(k=8, n=2):
    """Front end of a supply: two round openings with rings and struts, seen from outside."""
    w, h = 97, 56
    im = Image.new("RGB", (w * k, h * k), COLOURS["steel"])
    d = ImageDraw.Draw(im)
    for i in range(n):
        cx, cy = (26 + 45 * i) * k, 28 * k
        for r, f in ((20.5, (24, 24, 26)), (16.4, "z"), (14.6, (24, 24, 26)), (10.6, "z"), (8.8, (24, 24, 26))):
            r *= k
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=COLOURS["steel"] if f == "z" else f)
        for j in range(4):
            t = math.pi / 4 + j * math.pi / 2
            d.line(
                (
                    cx + 7 * k * math.cos(t),
                    cy + 7 * k * math.sin(t),
                    cx + 20.4 * k * math.cos(t),
                    cy + 20.4 * k * math.sin(t),
                ),
                fill=COLOURS["steel"],
                width=2 * k,
            )
        d.ellipse((cx - 5 * k, cy - 5 * k, cx + 5 * k, cy + 5 * k), fill=(52, 52, 55))
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * 18 * k, cy + sy * 20 * k
                d.ellipse((x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k), fill=(60, 62, 64))
    return im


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
    im = Image.new("RGB", (152 * k, 40 * k), COLOURS["steel"])
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1 * k, 74 * k, 40 * k), fill=COLOURS["label"])
    d.rectangle((80 * k, 0, 142 * k, 17 * k), fill=COLOURS["label"])
    for i, s in enumerate(
        ("INPUT 200-240 V~  50/60 Hz", "OUTPUT  1475 W", "+12 V   +5 V STANDBY", "POWER SUPPLY 7889")
    ):
        write(im, k, 3, 3.5 + 5.4 * i, s, 2.5)
    for i, s in enumerate(("CE", "UL", "N", "S")):
        write(im, k, 5 + 14 * i, 29, s, 4.6)
    write(im, k, 82, 1.6, "IBM", 2.8)
    bars(d, k, 84, 128, 6, 12, "psu")
    for x in (78, 114):
        d.rectangle((x * k, 21 * k, (x + 24) * k, 37 * k), fill=(232, 222, 52))
        for i in range(5):
            d.rectangle(
                ((x + 2) * k, (24 + 2.4 * i) * k, (x + 21 - 3 * (i % 2)) * k, (24.7 + 2.4 * i) * k), fill=(120, 112, 30)
            )
    return im


def card_label(k=9):
    """Label on a processor card's cover: which lamp belongs to which part."""
    im = Image.new("RGB", (124 * k, 36 * k), COLOURS["steel"])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 62 * k, 20 * k), 8, fill=COLOURS["label"])
    d.rectangle((0, 18 * k, 123 * k, 36 * k), fill=COLOURS["label"])
    write(im, k, 3, 2, "PROCESSOR CARD", 2.6)
    bars(d, k, 4, 46, 7, 13, "cpu")
    names = ["VRM", *(f"C{i}" for i in range(8, 0, -1)), "!"]
    for i, s in enumerate(names):
        x = 7 + 12 * i
        write(im, k, x - 2.4, 19, s, 2.2)
        d.line((x * k, 23 * k, x * k, 27 * k), fill=(30, 30, 32), width=round(0.5 * k))
        d.polygon([((x - 1.1) * k, 26 * k), ((x + 1.1) * k, 26 * k), (x * k, 28.6 * k)], fill=(30, 30, 32))
        d.ellipse(((x - 1.5) * k, 30 * k, (x + 1.5) * k, 33 * k), fill=(40, 34, 26))
    return im


def perforated(w=60, h=40, k=6, pitch=5.774, r=2.2, col=None):
    im = Image.new("RGB", (w * k, h * k), col or COLOURS["zinc"])
    d, y, odd = ImageDraw.Draw(im), pitch * 0.45, 0
    while y < h:
        x = pitch / 4 + odd * pitch / 2
        while x < w:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(26, 27, 28))
            x += pitch
        y, odd = y + pitch * 0.866, 1 - odd
    return im


def divider(w=330, h=100, k=3):
    """PCI divider: a sheet with round holes of two sizes, as IBM draws it (iphak722)."""
    im = Image.new("RGB", (w * k, h * k), COLOURS["zinc"])
    d = ImageDraw.Draw(im)
    for j in range(4):
        for i in range(13):
            x, y, r = 18 + 24.5 * i + (12 if j % 2 else 0), 14 + 24 * j, 6.4 if (i + j) % 3 else 4.2
            if x < w - 8:
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(26, 27, 28))
    return im


def disk_top(k=5):
    im = Image.new("RGB", (100 * k, 146 * k), (168, 171, 172))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * k, 4 * k, 97 * k, 120 * k), 3 * k, outline=(130, 133, 134), width=k)
    d.rectangle((16 * k, 24 * k, 84 * k, 84 * k), fill=COLOURS["label"])
    write(im, k, 22, 29, "73.4 GB  15 000 RPM", 4.4)
    write(im, k, 22, 39, "ULTRA320 SCSI  80 PIN", 3.6)
    bars(d, k, 22, 74, 52, 62, "disk")
    for x, y in ((6, 8), (94, 8), (6, 116), (94, 116)):
        d.ellipse(((x - 2) * k, (y - 2) * k, (x + 2) * k, (y + 2) * k), fill=(90, 92, 94))
    return im


def service(k=4):
    """Service label inside the side cover: drawings are only grey fields, its small print is not known."""
    im = Image.new("RGB", (300 * k, 200 * k), (226, 228, 230))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 300 * k, 22 * k), fill=(40, 60, 110))
    write(im, k, 90, 5, "System Service Information", 7.4, (236, 238, 240))
    for i in range(3):
        for j in range(2):
            x, y = 10 + 97 * i, 32 + 84 * j
            d.rectangle(
                (x * k, y * k, (x + 86) * k, (y + 60) * k), fill=(206, 212, 220), outline=(120, 128, 140), width=2
            )
            d.rectangle(((x + 14) * k, (y + 16) * k, (x + 60) * k, (y + 46) * k), outline=(80, 86, 96), width=3)
            for n in range(2):
                d.rectangle(
                    (x * k, (y + 65 + 6 * n) * k, (x + 80 - 20 * n) * k, (y + 67 + 6 * n) * k), fill=(110, 114, 120)
                )
    return im


def artwork(a):
    pics = {}
    for n, b in lay.boards().items():
        pics[n], pics[n + "_b"] = board(b), board(b, True)
    chip = ei.chip
    pics |= {
        "bga": ei.said(chip(31, 31, (150, 146, 134), 7, edge=0.6), ("IBM",), (70, 68, 62), 4.0, 7), "qfp": chip(10, 10, (40, 40, 43)), "tssop": chip(12.6, 6.2, (46, 46, 48)), "so": chip(8.8, 4.2, (50, 48, 48)),
        "cap": ei.cap((178, 160, 130), (212, 212, 206)), "red": ei.cap((224, 68, 36), (208, 206, 200)), "tant": ei.cap((212, 176, 92), (204, 204, 198)), "srom": chip(8.4, 8.4, (60, 60, 62), dot=False),
        "pcislot": ei.slot(lay.SLOT[1], 9, (226, 226, 214), (60, 56, 46), (0.36, 0.48)), "sock": ei.slot(136, 7.0, (30, 31, 34), (6, 6, 8), (0.5,), pin=(120, 104, 62)),
        "dimm": dimm(), "grille": grille(), "psulabel": supply_label(), "cardlabel": card_label(), "perf": perforated(), "divider": divider(), "fan": ei.fan_label(), "disktop": disk_top(), "service": service(),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    pics |= {"c:p_" + n: Image.new("RGB", (14, 14), rgb(c)) for n, c in shell.PAINT.items()}
    w = 2900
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
    im.save(f"{a}/p5_inside.png")
    print("[hq] p5_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
