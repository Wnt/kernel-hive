"""Printed matter for the inside of the Sun Ultra 40 where it differs from the Ultra 45's (ultra45_inart.artwork packs both): system
board, processor lid, cap of the coolers, slots, memory, disk and fan backplanes, graphics card, the yellow warning labels.
Everything is drawn; serial numbers, bar codes with numbers and dates are left out. Sources: ultra40.sources.md, "Inside".
"""

import math
import random

import sun_mark

from machines import ultra40_layout as lay
from machines import ultra45_inart as sister
from machines.dc5800_labels import Image, ImageDraw, bars, put, tag
from machines.ibm5160_open_art import mix
from machines.ultra45_labels import COLOURS as BASE
from machines.ultra45_labels import PB, P, canvas, supply_label

DARK, POUR, SILK = (22, 32, 36), (44, 98, 50), (196, 206, 202)
YELLOW = (240, 232, 60)
COLOURS = {
    "lace": (112, 44, 30), "grey": (150, 151, 154), "copper": (168, 104, 72), "ivory": (214, 210, 198), "slotblue": (42, 62, 124), "slotblack": (46, 42, 48), "white": (232, 231, 224),
    "sinklight": (206, 208, 211), "sinkblack": (30, 29, 34), "boardgreen": (34, 62, 48), "pcbg": (48, 86, 58), "violetnet": (74, 48, 112), "greennet": (112, 196, 96), "brownnet": (50, 40, 38),
    "flatred": (196, 30, 42), "shroud": (40, 41, 47), "shroudl": (74, 75, 82), "cardedge": (62, 66, 62), "beige": (150, 134, 104), "tie": (206, 206, 204), "clip": (222, 200, 60),
    "teal": (56, 140, 140),
}  # fmt: skip


def X(x, s):
    return (x - lay.X0) * s


def Y(y, s):
    return (y - lay.TOP) * s


def tracks(d, s, back):
    rng = random.Random("ways" + str(back))

    def run(a, b, n, gap, side, ink):
        dx, dy = b[0] - a[0], b[1] - a[1]
        c, sx, sy = min(abs(dx), abs(dy)), math.copysign(1, dx), math.copysign(1, dy)
        for i in range(n):
            o = (i - n / 2) * gap
            if abs(dx) > abs(dy):
                q = (abs(dx) - c) * side
                pts = [(a[0], a[1] + o), (a[0] + sx * q, a[1] + o), (a[0] + sx * (q + c), b[1] + o), (b[0], b[1] + o)]
            else:
                q = (abs(dy) - c) * side
                pts = [(a[0] + o, a[1]), (a[0] + o, a[1] + sy * q), (b[0] + o, a[1] + sy * (q + c)), (b[0] + o, b[1])]
            d.line([(X(x, s), Y(y, s)) for x, y in pts], fill=ink, width=max(1, round(0.7 * s)))

    lit = (46, 78, 66)
    for a, b, n, side in (((620, 740), (612, 890), 9, 0.7), ((640, 930), (720, 780), 14, 0.3), ((730, 1000), (900, 1000), 30, 0.4), ((640, 1115), (640, 1400), 16, 0.5), ((960, 1500), (990, 1700), 16, 0.3),
                          ((620, 1690), (620, 1770), 50, 0.5), ((760, 1690), (760, 1770), 40, 0.5), ((1385, 1530), (1140, 1480), 14, 0.5), ((445, 930), (520, 990), 8, 0.4), ((1300, 1700), (1180, 1760), 20, 0.5), ((900, 1700), (1000, 1740), 18, 0.5)):  # fmt: skip
        run(a, b, n, 3.0, side, lit)
    for _ in range(900):
        x, y = rng.uniform(380, 1600), rng.uniform(310, 1940)
        run((x, y), (x + rng.uniform(-90, 90), y + rng.uniform(-70, 70)), rng.choice((1, 1, 2, 3, 4)), 3.4, rng.random(), mix(DARK, lit, rng.uniform(0.3, 1)))  # fmt: skip
    for _ in range(2600):
        x, y, r = rng.uniform(372, 1620), rng.uniform(304, 1952), 1.2
        d.ellipse((X(x - r, s), Y(y - r, s), X(x + r, s), Y(y + r, s)), fill=(92, 112, 104))


def through():
    """Pins that go through the board: x, y, radius in pixels."""
    out = []
    for a, b, y, _ in lay.SLOTS:
        out += [
            (a + 12 + 4.5 * i, y + (i % 2 - 0.5) * 10 + q, 1.6) for i in range(int((b - a - 24) / 4.5)) for q in (-6, 6)
        ]
    for y, _ in lay.DIMMS:
        out += [(lay.DIMM_X - 290 + 5.8 * i, y + q * 8, 1.6) for i in range(100) for q in (-0.5, 0.5)]
    for x, y, a, b in lay.HEADERS:
        out += [(x + (i - (a - 1) / 2) * 11.5, y + (j - (b - 1) / 2) * 11.5, 3) for i in range(a) for j in range(b)]
    for x, y, a, _, up, _ in lay.COILS:
        out += [(x + (q * 24 if up else 0), y + (0 if up else q * 24), 4) for q in (-1, 1)]
    for n, (y0, y1) in lay.EDGE.items():
        if n != "fp1":
            pitch = 19 if n[0] in "pg" else 11.5
            out += [
                (1566 - 13 * q, y0 + 9 + pitch * i, 4.4 if pitch > 12 else 2.8)
                for i in range(int((y1 - y0 - 8) / pitch))
                for q in (0, 1)
            ]
    return out


def board(back=False, k=4.0):
    s = k / lay.K
    im, d = canvas(lay.W, lay.H, k, DARK)
    rng = random.Random("silk" + str(back))

    def rect(x, y, a, b, **kw):
        d.rectangle((X(x - a / 2, s), Y(y - b / 2, s), X(x + a / 2, s), Y(y + b / 2, s)), **kw)

    def ring(x, y, r, **kw):
        d.ellipse((X(x - r, s), Y(y - r, s), X(x + r, s), Y(y + r, s)), **kw)

    tracks(d, s, back)
    for pts in lay.POURS:
        d.polygon([(X(x, s), Y(y, s)) for x, y in pts], fill=POUR)
    if back:
        for x, y in (((a + b) / 2, (c + e) / 2) for a, b, c, e in lay.FEET):
            for i in range(31):
                for j in range(31):
                    if max(abs(i - 15), abs(j - 15)) > 5:
                        ring(x + (i - 15) * 5.75, y + (j - 15) * 5.75, 1.6, fill=(150, 168, 156))
        for _ in range(520):  # small parts of the solder side; no photo shows it
            x, y = rng.uniform(390, 1600), rng.uniform(320, 1940)
            a, b = rng.choice(((8, 4.4), (4.4, 8)))
            rect(x, y, a + 3, b + 3, fill=(186, 190, 186))
            rect(x, y, a * 0.6, b, fill=BASE[rng.choice(("tan", "chip"))])
    else:
        for x, y, a, b, c in lay.small():
            rect(x, y, a + 4, b + 4, outline=mix(DARK, SILK, 0.7), width=1)
            rect(x, y, a + 1, b, fill=(186, 188, 184)) if a > b else rect(x, y, a, b + 1, fill=(186, 188, 184))
            rect(x, y, a * (0.62 if a > b else 1), b * (1 if a > b else 0.62), fill=BASE[c])
            if rng.random() < 0.22:
                put(im, X(x, s), Y(y - b / 2 - 5, s), rng.choice("CRRCQLU") + str(rng.randint(10, 999)), 4.6 * s, SILK)
        for x, y, a, b, *_ in (*lay.CHIPS, *lay.SINKS, *((*q, 0) for q in lay.PLUGS)):
            rect(x, y, a + 10, b + 10, outline=SILK, width=2)
        for x, y, t in lay.FETS:
            rect(x, y, 34, 37, fill=(178, 182, 178), outline=SILK, width=2)
            u, v = {"n": (0, 1), "s": (0, -1), "e": (-1, 0), "w": (1, 0)}[t]
            for q in (-1, 1):
                rect(x + u * 25 + v * q * 11, y + v * 25 + u * q * 11, 9, 9, fill=(214, 216, 212))
        rect(*lay.BIGFET, 58, 52, fill=(178, 182, 178), outline=SILK, width=2)
        for x, y, a, b, up, _ in lay.COILS:
            rect(x, y, *((b * 4.5 + 10, a * 4.5 + 8) if up else (a * 4.5 + 8, b * 4.5 + 10)), outline=SILK, width=2)
        for x, y, dia, _, _ in lay.CANS:
            ring(x + 1, y, dia * 2.26 + 4, fill=(18, 24, 26), outline=SILK, width=2)
        for a, b, y, _ in lay.SLOTS:
            rect((a + b) / 2, y, b - a + 8, 40, outline=SILK, width=2)
        for x0, x1, y0, y1 in lay.FEET:
            rect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + 6, y1 - y0 + 6, outline=SILK, width=2)
        for x, y in lay.BUTTONS:
            rect(x, y, 52, 32, fill=(176, 178, 172), outline=SILK, width=2)
        ring(*lay.BATTERY, 50, outline=SILK, width=3)
    for x, y, r in through():
        ring(x, y, r + 1.2, fill=(180, 186, 180))
        if not back:
            ring(x, y, r * 0.5, fill=(34, 40, 38))
    for x, y in lay.SCREWS:  # tinned ring in four parts
        ring(x, y, 20, fill=(20, 28, 30))
        ring(x, y, 18, fill=(214, 216, 210))
        ring(x, y, 12, fill=(20, 28, 30))
        rect(x, y, 40, 3.4, fill=(20, 28, 30))
        rect(x, y, 3.4, 40, fill=(20, 28, 30))
    if back:
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for x, y, q in lay.STICKERS:
        ring(x, y, 21, outline=(150, 156, 152), width=2)
        ring(x, y, 17, fill=(52, 140, 92) if q == "g" else (178, 180, 178))
        if q == "w":
            put(im, X(x, s), Y(y - 4, s), "QA", 15 * s, (70, 74, 74), PB, 30)
            put(im, X(x + 5, s), Y(y + 8, s), "PASS", 7 * s, (70, 74, 74), PB, 30)
    rect(388, 1904, 34, 88, outline=SILK, width=3)
    for x, y, t, mm, turn in lay.WORDS:
        put(im, X(x, s), Y(y, s), t, mm * k * 1.25, SILK, PB if mm > 2 else P, turn)
    logo = sun_mark.brand(400, SILK)
    w = round(122 * s)
    logo = logo.resize((w, round(logo.height * w / logo.width)), Image.LANCZOS)
    im.paste(logo, (round(X(680, s) - w / 2), round(Y(782, s) - logo.height / 2)), logo)
    # paper labels, their numbers left out
    for x, y, a, b, turn, ink in ((602, 390, 28, 112, 0, (226, 228, 226)), (557, 390, 28, 112, -8, (226, 228, 226)), (622, 1292, 30, 118, 0, (222, 160, 70))):  # fmt: skip
        p = Image.new("RGBA", (round(a * s * 2), round(b * s * 2)), (*ink, 255))
        bars(ImageDraw.Draw(p), a * s * 0.36, b * s * 0.24, a * s * 0.8, b * s * 1.5, "u40" + str(x))
        p = p.rotate(turn, expand=True, resample=Image.BICUBIC).resize((round(a * s * (1.5 if turn else 1)), round(b * s * (1.03 if turn else 1))), Image.LANCZOS)  # fmt: skip
        im.paste(p, (round(X(x, s) - p.width / 2), round(Y(y, s) - p.height / 2)), p)
    rect(440, 1700, 68, 104, fill=(206, 208, 212))
    for i in range(16):
        rect(428, 1660 + 4.4 * i, 28, 1.4 + (i * 7 % 3), fill=(60, 60, 64))
    return im


# --- chips, slots, modules --------------------------------------------------------------------------------


def lid(k=6):
    """Metal lid of the Opteron with its engraved name; the lines with the model and date are left out."""
    im, d = canvas(37, 37, k, (190, 191, 192))
    d.rectangle((0, 0, 37 * k - 1, 37 * k - 1), outline=(160, 161, 163), width=4)
    put(im, 18 * k, 10 * k, "AMD Opteron", 4.6 * k, (104, 106, 110), PB)
    d.rectangle((6 * k, 15 * k, 30 * k, 15.3 * k), fill=(150, 151, 153))
    d.polygon([(1.6 * k, 35.4 * k), (4.6 * k, 35.4 * k), (1.6 * k, 32.4 * k)], fill=(120, 122, 124))
    return im


def pins(k=5):
    """Pin side of the processor: 31 rows of 31 with an empty middle, less 21 at the corners and edges."""
    im, d = canvas(40, 40, k, (48, 86, 58))
    for i in range(31):
        for j in range(31):
            if max(abs(i - 15), abs(j - 15)) > 2 and (min(i, 30 - i), min(j, 30 - j)) != (0, 0):
                x, y = (1.0 + 1.27 * i) * k, (1.0 + 1.27 * j) * k
                d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=(210, 182, 104))
    return im


def cap(k=7):
    """Bare cap of the cooler: an arrow to the rear and two words, pressed in and hard to see."""
    im, d = canvas(69, 68, k, (224, 226, 228))
    rng = random.Random("cap")
    for _ in range(500):
        x, y = rng.uniform(0, 69) * k, rng.uniform(0, 68) * k
        d.line((x, y, x + rng.uniform(8, 60), y), fill=rng.choice(((220, 222, 224), (228, 230, 231))))
    y, lo, hi = 34, (206, 208, 211), (240, 241, 242)
    for o, ink in ((0.25, hi), (0, lo)):
        pts = [(27, y), (33, y - 4), (33, y - 2), (39, y - 2), (39, y + 2), (33, y + 2), (33, y + 4)]
        d.line([((p + o) * k, (q + o) * k) for p, q in (*pts, pts[0])], fill=ink, width=3)
        put(im, (47.5 + o) * k, (y + o) * k, "Air Flow", 4.6 * k, ink, PB)
    return im


def socket(k=4.4):
    im, d = canvas(50, 50, k, (164, 148, 116))
    for i in range(31):
        for j in range(31):
            if max(abs(i - 15), abs(j - 15)) > 2:
                x, y = (5.9 + 1.27 * i) * k, (5.9 + 1.27 * j) * k
                d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(66, 56, 40))
    return im


# --- small boards ---------------------------------------------------------------------------------------------


def field(w, h, k, margins=2.0, pitch=3.0):
    """Dark green board with the grid of square green spots both backplanes have."""
    im, d = canvas(w, h, k, (18, 44, 34))
    for i in range(int((w - 2 * margins) / pitch)):
        for j in range(int((h - 2 * margins) / pitch)):
            x, y = (margins + pitch * (i + 0.5)) * k, (margins + pitch * (j + 0.5)) * k
            d.rectangle((x - 0.62 * k, y - 0.62 * k, x + 0.62 * k, y + 0.62 * k), fill=(44, 108, 60))
    return im, d


def disk_backplane(k=8):
    """Front of the disk backplane, 92 x 142 mm: grid, the pairs of tracks to the four sockets, mark and names."""
    w, h = 92, 142
    im, d = field(w, h, k)
    f, lit = w / 1000, (74, 112, 92)

    def pts(*q):  # in the pixels of a crop of the photo, 1000 wide
        return [((x - 40) * f * k, (y - 40) * h / 1440 * k) for x, y in q]

    for way in (((60, 540), (240, 400), (400, 385), (408, 180), (480, 112), (620, 112), (645, 140)), ((60, 560), (340, 450), (470, 370), (472, 170), (520, 125), (600, 125)), ((60, 610), (300, 598), (390, 580), (490, 478), (610, 478), (645, 500)),
                ((60, 655), (365, 648), (430, 600), (530, 500), (600, 500)), ((60, 935), (180, 915), (410, 928), (470, 860), (620, 860), (645, 890)), ((60, 950), (180, 970), (360, 970), (445, 950), (520, 880), (600, 880)),
                ((120, 1160), (205, 1256), (600, 1256), (645, 1280)), ((200, 1160), (280, 1244), (610, 1244), (645, 1270)), ((155, 1010), (240, 1068), (300, 1068), (398, 1172))):  # fmt: skip
        d.line(pts(*way), fill=lit, width=5, joint="curve")
    for x, y in ((835, 92), (525, 752), (925, 1415)):
        ((a, b),) = pts((x, y))
        d.ellipse((a - 5.6 * k, b - 4.8 * k, a + 5.6 * k, b + 4.8 * k), fill=(58, 142, 74))
        d.ellipse((a - 1.4 * k, b - 3.2 * k, a + 4.6 * k, b + 3.2 * k), fill=(20, 24, 24))
        d.ellipse((a - 5 * k, b - 2.4 * k, a - 0.4 * k, b + 2.4 * k), fill=(196, 196, 186))
    (a, b), (c, e) = pts((148, 98), (214, 686))
    d.rectangle((a, b, c, e), fill=(212, 214, 218))
    for i in range(60):
        d.rectangle(
            (a + 1.2 * k, b + 4 * k + i * 0.86 * k, c - 2.4 * k, b + 4 * k + i * 0.86 * k + (1 + i * 5 % 3)),
            fill=(50, 52, 54),
        )
    logo = sun_mark.brand(600, SILK)
    logo = logo.crop((round(logo.height * 1.06), 0, logo.width, logo.height))  # the word alone, without the diamond
    wide = round(17 * k)
    logo = logo.resize((wide, round(logo.height * wide / logo.width)), Image.LANCZOS)
    ((a, b),) = pts((150, 1105))
    im.paste(logo, (round(a - wide / 2), round(b - logo.height / 2)), logo)
    (a, b), (c, e) = pts((228, 1400), (228, 1442))
    put(im, a, b, "PCB:PWA-Chicago_HDD BD.", 2.9 * k, SILK, "Lato", 0, "lm")
    return im


def fan_backplane(k=10):
    """Front of the fan tray's backplane, 38.5 x 54 mm."""
    im, d = field(38.5, 54, k, 1.6, 2.0)
    for x, y in ((31, 5.4), (31, 47)):
        d.ellipse(((x - 4.4) * k, (y - 4.4) * k, (x + 4.4) * k, (y + 4.4) * k), fill=(58, 142, 74))
        d.ellipse(((x - 4) * k, (y - 2.6) * k, (x + 1) * k, (y + 2.6) * k), fill=(24, 28, 28))
        d.ellipse(((x - 1.2) * k, (y - 2.4) * k, (x + 3.6) * k, (y + 2.4) * k), fill=(200, 200, 192))
    logo = sun_mark.brand(400, SILK)
    logo = logo.resize((round(24 * k), round(logo.height * 24 * k / logo.width)), Image.LANCZOS).rotate(90, expand=True)
    im.paste(logo, (round(29.6 * k - logo.width / 2), round(26 * k - logo.height / 2)), logo)
    return im


def rail(k=8):
    """Numbers scratched in the partition's edge, one to a slot, from 7 under the module to 0 at the floor."""
    im, d = canvas(9.4, 314.4, k, (176, 179, 179))
    for i, n in enumerate("76543210"):
        y = (22 + 35.1 * i + (10 if i > 3 else 0)) * k
        put(im, 4.7 * k, y, n, 6 * k, (120, 123, 124), P)
        d.line((2 * k, y + 17.5 * k, 7.4 * k, y + 17.5 * k), fill=(140, 143, 144), width=2)
    return im


# --- labels ---------------------------------------------------------------------------------------------------


def warning(d, x, y, r, k):
    ink = (30, 30, 28)
    d.polygon([((x + r * p) * k, (y + r * q) * k) for p, q in ((0, -0.95), (1.05, 0.85), (-1.05, 0.85))], fill=ink)
    d.polygon([((x + r * p) * k, (y + r * q) * k) for p, q in ((0, -0.6), (0.74, 0.66), (-0.74, 0.66))], fill=YELLOW)
    d.polygon(
        [((x + r * p) * k, (y + r * q) * k) for p, q in ((-0.1, -0.25), (0.1, -0.25), (0.06, 0.28), (-0.06, 0.28))],
        fill=ink,
    )
    d.ellipse(((x - 0.1 * r) * k, (y + 0.36 * r) * k, (x + 0.1 * r) * k, (y + 0.56 * r) * k), fill=ink)


def cables_label(k=8):
    """Yellow label on the module's side: disconnect the cables first."""
    im, d = canvas(100, 23.4, k, YELLOW)
    ink = (34, 34, 30)
    d.polygon(
        [(p * k, q * k) for p, q in ((2.4, 11.7), (6, 8), (6, 10), (12, 10), (12, 13.4), (6, 13.4), (6, 15.4))],
        fill=ink,
    )
    d.rectangle((16 * k, 4.4 * k, 42 * k, 20 * k), fill=(236, 236, 230), outline=ink, width=2)
    for q in (
        ((18, 7), (31, 6), (31, 12), (18, 12)),
        ((20, 18), (24, 13), (31, 12), (38, 14), (41, 18)),
        ((24, 13), (27, 9), (29, 10), (28, 13)),
    ):
        d.line([(p * k, r * k) for p, r in (*q, q[0])], fill=ink, width=3)
    warning(d, 49, 7, 4.2, k)
    for i, (t, spec) in enumerate(
        (("WARNING:", PB), ("DISCONNECT CABLES", P), ("BEFORE EJECTING DVD", P), ("MODULE.", P))
    ):
        put(im, (56 if i < 2 else 46) * k, (4.2 + 4.9 * i) * k, t, 3.7 * k, ink, spec, 0, "lm")
    return im


def disks_label(k=7):
    """Yellow label on the lower rail."""
    im, d = canvas(108, 32, k, YELLOW)
    warning(d, 12, 16, 7, k)
    put(im, 62 * k, 13.4 * k, "WARNING: SATA disks ONLY.", 5.6 * k, (34, 34, 30), PB)
    put(im, 63 * k, 19.6 * k, "DO NOT install SAS, SCSI or Fibre Channel disks.", 3.5 * k, (34, 34, 30), PB)
    return im


def grip(k=8):
    """The green pull tab of the DVD cable."""
    im, _ = canvas(20, 42, k, (36, 110, 52))
    put(im, 11 * k, 12 * k, "M/B", 8 * k, (22, 30, 24), P, -90)
    return im


def net(c, thin, k=10):
    """Braided sleeve: threads crossing over the wires."""
    im, d = canvas(12, 12, k, c)
    for i in range(-12, 24):
        d.line((i * k, 0, (i + 12) * k, 12 * k), fill=thin, width=3)
        d.line(((i + 12) * k, 0, i * k, 12 * k), fill=mix(c, (0, 0, 0), 0.4), width=3)
    return im


def artwork(a):
    white, C = (236, 236, 230), COLOURS
    psu = supply_label(4, ("", "", "1000 W"))
    pics = {
        "board": board(), "board_b": board(True, 2.2), "battery": tag(20, 20, [(6, 4.6, "+", 6), (10, 7.4, "FDK", 3), (10, 10.6, "LITHIUM BATTERY", 1.8), (10, 13.2, "CR2032", 2.4), (10, 16, "3V", 2.2)], 8, None, (178, 180, 182)),
        "dimm1": sister.dimm(True, "1GB PC3200R ECC REG"), "dimm0": sister.dimm(False), "s:pcie": sister.slot(89, 8, C["ivory"], (-2.6, 2.6), 1.0, 14.5, (140, 116, 80)), "s:x8": sister.slot(56, 8, C["ivory"], (-2.6, 2.6), 1.0, 14.5, (140, 116, 80)),
        "s:x4": sister.slot(39, 7.4, C["slotblack"], (-2.4, 2.4), 1.0, 14.5, (66, 60, 62)), "s:pci": sister.slot(84.4, 9, C["ivory"], (-3, 3), 1.27, 66, (140, 116, 80)), "s:blue": sister.slot(136, 7, C["slotblue"], (-2.4, 2.4), 1.27, 74, (52, 60, 96)), "s:black": sister.slot(136, 7, C["slotblack"], (-2.4, 2.4), 1.27, 74, (66, 60, 62)),
        "p6w": sister.cells(3, 2, 4.2, C["white"]), "ihs": lid(), "lands": pins(), "cap": cap(), "socket": socket(), "hdbp": disk_backplane(), "fanbp": fan_backplane(), "rail": rail(), "cables": cables_label(), "disks": disks_label(), "grip": grip(), "ribbon": sister.ribbon(4, (128, 128, 127)), "amph": tag(8, 34, [], 6, None, (38, 38, 41)),
        "p3": tag(10, 14, [(5, 7, "P 3", 6)], 8, None, white), "p4": tag(10, 16, [(5, 8, "P 4", 6)], 8, None, white), "card": sister.small_board(214, 98, "", 3, 0, (), (34, 40, 38), n=260), "card_b": sister.small_board(214, 98, "", 3, 1, (), (34, 40, 38), n=420),
        "supply": psu.crop((228, 0, 660, 368)), "supply2": psu.crop((0, 80, 225, 361)), "n:violet": net((70, 44, 108), (120, 96, 60)), "n:green": net((92, 176, 84), (40, 60, 40)), "n:brown": net((46, 38, 38), (104, 74, 44)),
    }  # fmt: skip
    put(pics["amph"], 24, 102, "Amphenol", 30, (62, 62, 66), PB, -90)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
    return sister.artwork(a, pics)
