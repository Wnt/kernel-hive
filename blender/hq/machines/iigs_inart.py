"""Printed matter for the inside of the Apple IIGS: main board, memory card, supply board, chip tops, labels.

One opaque atlas, `iigs_inside.png`, serves every inner part. Nothing is taken from a picture: the boards are drawn from
the places in iigs_layout.py, labels are set anew from the wording in the photos. Serial numbers, dates of single
machines and the sticker of the seller are left out. The solder sides are ESTIMATES except for the pads.
"""

import math
import random

import art
from apple_art import apple_mask
from bits import PATCHES

from machines import iigs_labels as labels
from machines import iigs_layout as lay
from machines.ibm5160_open_art import mix, pack, words
from machines.iigs_tracks import Taken, bundle

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

MASK, COPPER, GROUND, BARE, SILK = (28, 82, 76), (84, 142, 130), (74, 100, 106), (18, 124, 86), (228, 232, 226)
CARD, CARDLINE, PHENOL = (22, 104, 58), (62, 150, 92), (214, 164, 112)
COLOURS = {
    **PATCHES, "captop": (212, 214, 214), "canline": (178, 180, 180), "chip": (47, 46, 48), "orange": (224, 146, 34), "teal": (40, 150, 134), "lime": (150, 176, 62), "redglass": (150, 62, 40), "conngrey": (178, 178, 172),
    "connred": (176, 48, 42), "nylon": (226, 222, 206), "ceramic": (228, 228, 222), "bead": (52, 53, 57), "tin": (196, 194, 184), "pcbedge": (24, 92, 62), "cardedge": (40, 122, 70),
    "phenoledge": (176, 128, 84), "purple": (138, 40, 152), "batgreen": (60, 176, 74), "batorange": (232, 112, 30), "spring": (190, 188, 178), "blueres": (112, 150, 182),
    "fuse": (212, 116, 48), "brass": (190, 158, 90), "chromate": (166, 144, 104), "contact": (192, 178, 154), "magsteel": (176, 172, 160), "cone": (30, 30, 31), "copperfoil": (190, 104, 36), "tape": (168, 96, 24), "lamin": (62, 58, 36),
    "amber": (118, 54, 18), "bluecap": (24, 128, 202), "redcan": (124, 24, 36), "redfilm": (150, 34, 32), "greydark": (92, 94, 100), "white": (232, 230, 222), "steelgrey": (168, 168, 164),
    "wblack": (26, 26, 28), "ledlens": (196, 40, 32), "phenlug": (190, 142, 84), "greencap": (52, 116, 74), "glassfuse": (206, 212, 208), "tan": (176, 148, 112), "wyellow": (226, 178, 48), "wgreen": (48, 156, 74),
}  # fmt: skip
NAMES = list(lay.silk_boxes())  # kept clear of vias
K = {"board": 9.0, "board_b": 4.6, "card": 8.6, "card_b": 4.6, "psub": 6.6, "psub_b": 3.6}


class Sheet:
    """A drawing in millimetres: x to the right, y up, the lower left corner at (x0, y0)."""

    def __init__(self, x0, y0, x1, y1, k, ground):
        self.x0, self.y1, self.k, self.h = x0, y1, k, y1 - y0
        self.im = Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), ground)
        self.d = ImageDraw.Draw(self.im)

    def px(self, x, y):
        return (x - self.x0) * self.k, (self.y1 - y) * self.k

    def line(self, pts, col, w):
        self.d.line([self.px(*p) for p in pts], fill=col, width=max(1, round(w * self.k)), joint="curve")

    def rect(self, x0, y0, x1, y1, **kw):
        a, b = self.px(min(x0, x1), max(y0, y1)), self.px(max(x0, x1), min(y0, y1))
        self.d.rectangle((*a, *b), **kw)

    def dot(self, x, y, r, **kw):
        a, b = self.px(x, y)
        self.d.ellipse((a - r * self.k, b - r * self.k, a + r * self.k, b + r * self.k), **kw)

    def text(self, x, y, s, mm, turn=0, ink=SILK, spec="Nimbus Sans"):
        if s:
            words(self.im, self.k, self.h, x - self.x0, y - (self.y1 - self.h), s, mm, ink, turn, spec)


def pins():
    """Every plated hole that carries a lead: (x, y)."""
    for px, py, n, row, *_ in lay.DIPS.values():
        x, y = lay.mm(px, py)
        for i in range(n // 2):
            for s in (-1, 1):
                yield x + s * row / 2, y + (i - (n / 2 - 1) / 2) * 2.54
    for x in lay.SLOT_X:
        for i in range(25):
            for s in (-2.54, 2.54):
                yield x + s, lay.SLOT_Y + (i - 12) * 2.54
    x, y = lay.mm(*lay.MEM[:2])
    for i in range(22):
        for s in (-2.54, 2.54):
            yield x + s, y + (i - 10.5) * 2.54
    for (px, py), n, rows, turn in (
        (lay.KBD, 13, 2, 1),
        (lay.PAD, 11, 1, 1),
        (lay.J25, 7, 1, 1),
        (lay.J17, 2, 1, 1),
        (lay.POWER14, 3, 2, 1),
        (lay.GAME, 8, 0, 1),
    ):
        x, y = lay.mm(px, py)
        for i in range(n):
            for s in (0,) if rows == 1 else (-3.81, 3.81) if not rows else (-1.27, 1.27):
                yield x + s, y + (i - (n - 1) / 2) * (4.2 if n == 3 else 2.54)
    x, y = lay.mm(*lay.POWER)
    for i in range(7):
        yield x, y + (i - 3) * 3.96
    for px, py, dia, _ in lay.CANS:
        x, y = lay.mm(px, py)
        q = 1.27 if dia < 8 else 3.8
        yield x - q, y
        yield x + q, y
    for px, py, along, *_, span in lay.AXIAL:
        x, y = lay.mm(px, py)
        for s in (-span / 2, span / 2):
            yield (x + s, y) if along else (x, y + s)


def board():
    sh = Sheet(lay.X0, lay.Y0, lay.X1, lay.Y1, K["board"], MASK)
    rng = random.Random(1986)
    # the greyish areas are ground copper under the mask
    for x0, y0, x1, y1 in ((1010, 0, 1150, 330), (1180, 60, 1400, 375), (640, 160, 760, 760), (330, 760, 780, 1060), (800, 40, 960, 380), (1480, 200, 1765, 420), (1190, 960, 1660, 1080),
                           (980, 780, 1200, 1060), (1180, 780, 1480, 960), (780, 640, 930, 800), (1520, 720, 1690, 990)):  # fmt: skip
        sh.rect(*lay.mm(x0, y0), *lay.mm(x1, y1), fill=mix(MASK, GROUND, 0.62))
    for x0, y0, x1, y1 in lay.CLEAR:
        sh.rect(*lay.mm(x0, y0), *lay.mm(x1, y1), fill=BARE)
    for i in range(50):  # the slot bus, contact by contact
        y = lay.SLOT_Y + (i // 2 - 12) * 2.54 + (0.5 if i % 2 else -0.5)
        sh.line([(lay.SLOT_X[0] - 6, y), (lay.SLOT_X[6] + 6, y)], mix(MASK, COPPER, 0.85), 0.34)
    taken = Taken(sh)
    for n, pitch, path in lay.BUNDLES:
        bundle(sh, taken, n, pitch, path, mix(MASK, COPPER, rng.uniform(0.7, 1.0)))
    spots = list(pins())
    for _ in range(150):  # short links near the chips
        x, y = rng.choice(spots)
        dx, dy = rng.choice((-1, 1)) * rng.uniform(3, 9), rng.choice((-1, 1)) * rng.uniform(3, 14)
        c = min(abs(dx), abs(dy))
        p = [(x, y), (x + math.copysign(c, dx), y + math.copysign(c, dy)), (x + dx, y + dy)]
        if clear(p) and taken.free(p):
            sh.line(p, mix(MASK, COPPER, 0.8), 0.3)
    for _, _, path in lay.BUNDLES:  # vias where a bundle ends
        for end, prev in ((path[0], path[1]), (path[-1], path[-2])):
            dx, dy = end[0] - prev[0], end[1] - prev[1]
            ln = math.hypot(dx, dy) or 1
            for i in range(rng.randint(4, 8)):
                o = (i - 3) * 12
                x, y = lay.mm(
                    end[0] - dy / ln * o + (i % 2) * 7 * dx / ln, end[1] + dx / ln * o + (i % 2) * 7 * dy / ln
                )
                via(sh, x, y)
    for px, py, _, nx, ny, *_ in lay.PLCCS.values():  # and round the square chips
        for _ in range((nx + ny) // 2):
            a, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.1, 1.5) * (62 if nx > 20 else 60 if nx > 12 else 42)
            via(sh, *lay.mm(px + max(-r, min(r, 1.6 * r * math.cos(a))), py + max(-r, min(r, 1.6 * r * math.sin(a)))))
    for _ in range(330):
        via(sh, *lay.mm(rng.uniform(340, 1700), rng.uniform(15, 1050)))
    for x, y in spots:
        sh.dot(x, y, 0.82, fill=(178, 182, 172))
    print_silk(sh)
    for px, py, d, w in lay.CUTS:
        x, y = lay.mm(px, py)
        sh.rect(x - w / 2 - 0.6, y - d / 2 - 0.6, x + w / 2 + 0.6, y + d / 2 + 0.6, fill=mix(MASK, BARE, 0.6))
    for px, py in lay.ROUND:
        sh.dot(*lay.mm(px, py), 3.3, fill=mix(MASK, BARE, 0.4))
    for i in range(lay.CONTACTS):  # test contacts at the front left corner
        x = -83.5 + i * 3.1
        sh.rect(x - 0.8, 32, x + 0.8, 39.5, fill=(196, 190, 164))
    return sh.im


def clear(p):
    """No name under this short link?"""
    return not any(
        a < x0 + (x1 - x0) * t / 8 < c and b < y0 + (y1 - y0) * t / 8 < d
        for (x0, y0), (x1, y1) in zip(p, p[1:], strict=False)
        for t in range(9)
        for a, b, c, d in NAMES
    )


def via(sh, x, y):
    if any(a < x < c and b < y < d for a, b, c, d in NAMES):
        return
    sh.dot(x, y, 0.52, fill=(196, 200, 192))
    sh.dot(x, y, 0.2, fill=(92, 104, 98))


def print_silk(sh):
    for n in ("UI8", "UI10", "UL14", "UC2"):
        px, py, c, row, *_ = lay.DIPS[n]
        x, y = lay.mm(px, py)
        sh.rect(x - row / 2 - 2, y - c * 0.635 - 1.3, x + row / 2 + 2, y + c * 0.635 + 1.3, outline=SILK, width=2)
    for x in lay.SLOT_X:
        sh.rect(
            x - 5.6,
            lay.SLOT_Y - lay.SLOT_L / 2 - 0.7,
            x + 5.6,
            lay.SLOT_Y + lay.SLOT_L / 2 + 0.7,
            outline=SILK,
            width=3,
        )
    x, y = lay.mm(*lay.MEM[:2])
    sh.rect(x - 5.6, y - lay.MEM[2] / 2 - 0.7, x + 5.6, y + lay.MEM[2] / 2 + 0.7, outline=SILK, width=3)
    for x0, y0, x1, y1 in lay.FRAMES:
        if x1 > x0:
            sh.rect(*lay.mm(x0, y0), *lay.mm(x1, y1), outline=SILK, width=3)
    for x0, y0, x1, y1 in lay.BRACKETS:
        a, b = lay.mm(x0, y0), lay.mm(x1, y1)
        sh.line([(a[0], a[1] - 2.4), a, b, (b[0], b[1] - 2.4)], SILK, 0.42)
    for px, py, dia, _ in lay.CANS:
        sh.dot(*lay.mm(px, py), dia / 2 + 0.7, outline=SILK, width=2)
    for x, y, s, mm, turn in lay.silk():
        sh.text(x, y, s, mm, turn, spec="DejaVu Sans Mono" if len(s) > 8 and mm > 2 else "Nimbus Sans")
    for x, y, s, mm, turn in lay.STAMPS:
        sh.text(x, y, s, mm, turn, (30, 44, 40), "DejaVu Sans Mono")
    ink = (22, 34, 32)  # tester's stamp in black ink
    x, y = lay.mm(1119, 361)
    sh.dot(x, y, 6.4, outline=ink, width=4)
    sh.text(x, y, "ICT", 4.0, 90, ink)


def solder(sh, spots, ground, copper, seed, n):
    """Solder side: pads that belong to the parts, tracks invented."""
    rng, spots = random.Random(seed), list(spots)
    for _ in range(n):
        x, y = rng.choice(spots)
        for i in range(rng.choice((1, 2, 4, 6))):
            o, ln, v = i * 1.27, rng.uniform(12, 60), rng.random() < 0.6
            c = rng.uniform(2, 8) * rng.choice((-1, 1))
            p = [(x + o, y), (x + o, y + ln), (x + o + c, y + ln + abs(c)), (x + o + c, y + ln * 1.5)]
            sh.line(
                p if v else [(x + (q[1] - y), y + (q[0] - x)) for q in p],
                mix(ground, copper, rng.uniform(0.6, 1)),
                0.36,
            )
    for x, y in spots:
        sh.dot(x, y, 0.95, fill=(204, 207, 200))


def board_back():
    sh = Sheet(lay.X0, lay.Y0, lay.X1, lay.Y1, K["board_b"], mix(MASK, BARE, 0.25))
    solder(sh, pins(), mix(MASK, BARE, 0.25), COPPER, 7, 420)
    rng = random.Random(3)
    for _ in range(700):
        sh.dot(rng.uniform(lay.X0 + 3, lay.X1 - 3), rng.uniform(lay.Y0 + 6, lay.Y1 - 3), 0.45, fill=(176, 182, 172))
    return sh.im.transpose(Image.FLIP_LEFT_RIGHT)


def card_spots():
    for px, py, n, *_ in lay.CARD_DIPS:
        x, y = lay.card(px, py)
        for i in range(n // 2):
            for s in (-3.81, 3.81):
                yield x + s, y + (i - (n / 2 - 1) / 2) * 2.54


def card(back=False):
    ground = mix(CARD, (0, 0, 0), 0.1) if back else CARD
    sh = Sheet(0, -15, lay.CARD_W, lay.CARD_H, K["card_b" if back else "card"], ground)
    rng = random.Random(166)
    if back:
        solder(sh, card_spots(), ground, CARDLINE, 11, 200)
    else:
        for x0, y0, x1, y1 in ((95, 425, 1330, 560), (95, 600, 1330, 740)):
            sh.rect(*lay.card(x0, y0), *lay.card(x1, y1), fill=mix(CARD, (20, 60, 44), 0.7))
        for y0 in (440, 566, 598, 742):
            for i in range(5):
                sh.line(
                    [
                        lay.card(120, y0 + i * 6),
                        lay.card(1200 + 9 * i, y0 + i * 6),
                        lay.card(1230 + 9 * i, y0 + 24 + i * 6),
                    ],
                    CARDLINE,
                    0.36,
                )
        for i in range(16):
            for j in range(4):
                x = 176 + 63 * i + 7 * j
                sh.line([lay.card(x, 430), lay.card(x, 735)], CARDLINE, 0.34)
        for i in range(14):
            sh.line(
                [
                    lay.card(1112 + 25 * i, 762),
                    lay.card(1112 + 25 * i, 750 - 5 * i),
                    lay.card(1190 + 20 * i, 660 - 9 * i),
                ],
                CARDLINE,
                0.36,
            )
        for _ in range(60):
            via(sh, *lay.card(rng.uniform(120, 1460), rng.choice((575, 586, 748, 430))))
        for x, y in card_spots():
            sh.dot(x, y, 0.85, fill=(196, 198, 188))
    for i in range(22):  # contacts
        x = 163.2 + 1.27 + 2.45 * i
        sh.rect(x - 0.85, -7.7, x + 0.85, -0.4, fill=(212, 172, 72))
    if back:
        return sh.im.transpose(Image.FLIP_LEFT_RIGHT)
    for px, py, n, _l, _c, name in lay.CARD_DIPS:
        x, y = lay.card(px, py)
        sh.rect(x - 4.7, y - n * 0.635 - 0.8, x + 4.7, y + n * 0.635 + 0.8, outline=SILK, width=2)
        if name[:2] in ("UA", "UB") and int(name[2:]) < 17:
            sh.text(*lay.card(px + 4, 417 if py < 560 else 753.5), name, 1.45)
    n = round(7.4 * sh.k)
    sh.im.paste(SILK, tuple(round(v) for v in sh.px(8.6, 66.6)), apple_mask(n))
    for x0, x1, y, t, mm in (
        (179, 267, 374, "apple", 3.9),
        (270, 277, 357, "\u00ae", 1.3),
        (279, 425, 374, "computer", 3.9),
    ):
        t = art.text(t, "Arial Rounded MT Bold", mm * sh.k * 1.37, SILK, 1)
        t = t.resize((round((x1 - x0) / lay.CARD_K * sh.k), t.height), Image.LANCZOS)
        a, b = sh.px(*lay.card(x0, y))
        sh.im.paste(t, (round(a), round(b - t.height / 2)), t)
    for x, y, s, mm, turn in ((535, 363, "BCGS6DSA26002", 1.9, 0), (543, 379, "MADE IN SINGAPORE", 1.9, 0), (686, 368, "LAYER", 1.9, 0), (962, 366, "670-0025-", 1.9, 0), (1035, 363, "A", 2.2, 0),
                              (99, 554, "\u00a9APPLE IIGS MEMORY EXPANSION", 1.8, 270), (1498, 625, "APPLE COMPUTER", 1.9, 90), (1520, 620, "820-0166-B \u00a9 1986", 1.9, 90), (1275, 445, "74F04", 1.8, 90),
                              (1370, 700, "74F139", 1.8, 90), (1448, 696, "74F245", 1.8, 90), (1090, 755, "23", 1.6, 0), (1475, 752, "44", 1.6, 0),
                              (1214, 426, "UA18", 1.5, 0), (1150, 417, "RP1", 1.6, 0), (1161, 593, "RP2", 1.6, 0), (1233, 733, "UB18", 1.5, 0), (1324, 746, "UB19", 1.5, 0), (1448, 612, "UB20", 1.8, 90),
                              (1386, 483, "C21", 1.6, 0), (1381, 511, "R1", 1.6, 0), (1383, 529, "R3", 1.6, 0), (1427, 530, "C19", 1.6, 0)):  # fmt: skip
        sh.text(*lay.card(x, y), s, mm, turn)
    for i in range(4):
        sh.rect(*lay.card(727 + 24 * i, 360), *lay.card(750 + 24 * i, 384), outline=SILK, width=2)
    sh.rect(*lay.card(828, 352), *lay.card(905, 390), fill=(228, 230, 222))
    for i, (px, py) in enumerate(lay.CARD_CAPS[:19]):  # the last two have their names in the list above
        name = f"C{2 * i + 1 if i < 9 else 2 * (i - 8)}"
        sh.text(
            *lay.card(px - 46 if i < 8 else px - 14 if i == 8 else px, py + (4 if i < 8 else -22 if i == 8 else -15)),
            name,
            1.5,
        )
    return sh.im


def psu_board(back=False):
    x0, x1, y0, y1 = -122.5, -40.5, 62.0, 331.0
    ground = (26, 88, 60) if back else PHENOL
    sh = Sheet(x0, y0, x1, y1, K["psub_b" if back else "psub"], ground)
    ink = (92, 66, 48)
    spots = [
        lay.psu(px + dx, py + dy)
        for px, py, *_ in [*lay.PSU_CANS, *lay.PSU_FLAT, *lay.PSU_DIODES]
        for dx, dy in ((-26, 0), (26, 0))
    ] + [lay.psu(px, py + d) for px, py in lay.PSU_RES for d in (-34, 34)]
    if back:
        rng = random.Random(9)
        for _ in range(46):  # broad copper areas
            x, y = rng.uniform(x0 + 6, x1 - 6), rng.uniform(y0 + 8, y1 - 8)
            sh.rect(
                x - rng.uniform(3, 11),
                y - rng.uniform(4, 22),
                x + rng.uniform(3, 11),
                y + rng.uniform(4, 22),
                fill=mix(ground, (74, 146, 96), rng.uniform(0.6, 1)),
            )
        for x, y in spots:
            sh.dot(x, y, 1.3, fill=(206, 208, 200))
        return sh.im.transpose(Image.FLIP_LEFT_RIGHT)
    for px, py, d, *_ in lay.PSU_CANS:
        sh.dot(*lay.psu(px, py), d / 2 + 0.8, outline=ink, width=2)
    for px, py in lay.PSU_RES:
        a, b = lay.psu(px - 10, py - 38), lay.psu(px + 10, py + 38)
        sh.rect(*a, *b, outline=ink, width=1)
    for px, py, w, h in (
        (180, 520, 0, 0),
        (325, 745, 100, 250),
        (100, 690, 190, 90),
        (100, 810, 240, 70),
        (1770, 520, 60, 200),
        (1140, 770, 160, 130),
    ):
        if w:
            sh.rect(*lay.psu(px - w / 2, py - h / 2), *lay.psu(px + w / 2, py + h / 2), outline=ink, width=2)
    for px, py, s, mm in ((195, 305, "THIS POWER SUPPLY IS PROTECTED", 2.0), (170, 324, "BY U.S. PATENT NO.4323961", 2.0), (335, 565, "ASTEC", 3.0), (80, 890, "WARNING", 3.6), (250, 890, "FOR CONTINUED", 2.6),
                          (240, 912, "PROTECTION", 2.6), (640, 880, "AGAINST FIRE HAZARD REPLACE ONLY", 2.6), (640, 901, "WITH SAME TYPE AND RATING OF FUSE", 2.6), (130, 852, "250V", 2.4),
                          (335, 620, "C1", 2.0), (110, 700, "L10", 2.0), (230, 700, "L9", 2.0), (250, 820, "F1", 2.0), (35, 592, "D4", 2.0), (120, 560, "D2", 2.0), (185, 590, "D3", 2.0), (252, 585, "D1", 2.0),
                          (260, 545, "L2B", 2.0), (190, 648, "J3", 2.0), (1370, 300, "D14", 2.0), (1790, 700, "12V", 2.0), (965, 793, "T1", 2.2), (1015, 893, "R13", 1.8), (1225, 890, "R14", 1.8),
                          (1330, 893, "J19 D16", 1.8), (1440, 893, "R25 R32", 1.8), (1560, 893, "IC1", 1.8), (1660, 893, "C19 C16", 1.8), (1850, 893, "R44 J25", 1.8), (1650, 305, "R30R23R20R31", 1.8)):  # fmt: skip
        sh.text(*lay.psu(px, py), s, mm, 270, ink)
    for x, y in spots:
        sh.dot(x, y, 0.6, fill=(150, 112, 74))
    return sh.im


# --- chips and labels ------------------------------------------------------------------------------------------------------------


def cap(w, h, rows, k=12, kind="chip", mm=None, dots=(), squeeze=0.86):
    """Top of a chip with its rows of print, w x h millimetres, reading from the lower edge."""
    body = {"white": COLOURS["ceramic"], "orange": COLOURS["orange"], "label": (232, 232, 226)}.get(
        kind, COLOURS["chip"]
    )
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    dark = mix(body, (0, 0, 0), 0.4)
    for x, y, r in dots:
        d.ellipse(((x - r) * k, (h - y - r) * k, (x + r) * k, (h - y + r) * k), fill=dark)
    ink = (96, 92, 84) if kind in ("white", "label") else (168, 169, 166)
    mm = mm or min(2.0, h * 0.72 / max(len(rows), 1) / 1.45)
    top = h / 2 + (len(rows) - 1) * mm * 0.75
    for i, s in enumerate(rows):
        t = art.text(s, "Nimbus Sans", mm * k * 1.37, ink, 1)
        wide = min(t.width * squeeze, w * k * 0.86)
        t = t.resize((max(1, round(wide)), t.height), Image.LANCZOS)
        im.paste(t, (round(w * k / 2 - t.width / 2), round((h - top + i * mm * 1.5) * k - t.height / 2)), t)
    return im


def dip_top(n, row, rows, kind):
    """As `cap`, with the notch; the picture's top is the end of pin 1, the print reads from the left side of the chip's row."""
    ln, w = n * 1.27 + 1.0, row - 2.0
    dots = (
        [(ln * q, w * 0.55, 1.5) for q in (0.18, 0.82)]
        if n == 40
        else [(ln - 2.2, w * 0.3, 0.7), (2.0, w * 0.72, 0.7)]
        if n < 30 and kind == "chip"
        else ()
    )
    im = cap(ln, w, rows, 11 if n > 20 else 13, kind, dots=dots, mm=1.45 if row < 9 else None)
    if kind != "orange":
        d, k = ImageDraw.Draw(im), im.width / ln
        r = 1.5 if row > 9 else 1.0
        d.ellipse((-r * k, (w / 2 - r) * k, r * k, (w / 2 + r) * k), fill=(20, 20, 21))
    else:
        for i, s in enumerate(("4116R-001", "390", "BOURNS")):
            words(im, im.width / ln, w, ln * 0.7, w * (0.72 - 0.2 * i), s, 0.8, (164, 92, 16), 180)
    return im.rotate(-90, expand=True)


def resistor(bands, body, k=10):
    """Unrolled body of a resistor with its colour rings."""
    im = Image.new("RGB", (64, 16), body)
    d = ImageDraw.Draw(im)
    for x, c in zip((8, 19, 30, 50), bands, strict=False):
        d.rectangle((x, 0, x + 5, 16), fill=c)
    return im


def pictures():
    p = {
        "board": board(),
        "board_b": board_back(),
        "card": card(),
        "card_b": card(True),
        "psub": psu_board(),
        "psub_b": psu_board(True),
    }
    for n, (_, _, c, row, _, rows, kind, _) in lay.DIPS.items():
        key = f"{'/'.join(rows)}:{c}:{row}:{kind}"
        if "ic:" + key not in p:
            p["ic:" + key] = dip_top(c, row, rows, kind)
        assert n
    for _, _, c, rows, kind, _ in lay.CARD_DIPS:
        p.setdefault(f"ic:{'/'.join(rows)}:{c}:7.62:{kind}", dip_top(c, 7.62, rows, kind))
    for n, (_, _, s, _, _, turn, rows) in lay.PLCCS.items():
        im = cap(s, s, rows, 11, mm=min(2.1, s * 0.075 + 0.5), dots=[(2.6, s - 2.6, 1.0)])
        if n == "UI12":
            im.paste(cap(s - 4.4, s - 4.4, rows, 11, "label", 1.6), (round(2.2 * 11),) * 2)
        p["sq:" + n] = im.rotate(turn, expand=True) if turn else im
    w, d, *_, turn, rows = lay.QFP[2:]
    p["sq:QFP"] = cap(w, d, rows, 13, mm=1.2, dots=[(1.6, d - 1.6, 0.6)]).rotate(turn, expand=True)
    for _, _, n, w, _, _, s in lay.SOICS:
        p.setdefault(
            f"so:{s}", cap(n * 0.635 + 0.4, w - 0.4, (s,), 14, mm=1.2, dots=[(1.1, 1.0, 0.4)]).rotate(-90, expand=True)
        )
    p["caution"], p["rating"], p["model"], p["battery"], p["magnet"] = (
        labels.caution().rotate(90, expand=True),
        labels.rating(),
        labels.model_label(),
        labels.battery(),
        labels.magnet(),
    )
    p["cement"] = cap(26, 10, ("5PS  27\u03a9J", "MICRON 74"), 9, "label", 2.6)
    p["film"] = cap(13, 5, ("220n K 100-", "MKT4 353 FQN"), 10, "label", 1.1)
    p["dsub"] = cap(40, 6, ("60078 SAXY",), 6, mm=2.6)
    p["r1"] = resistor(((176, 44, 34), (176, 44, 34), (196, 92, 30), (196, 160, 70)), (196, 150, 104))
    p["r2"] = resistor(((116, 64, 34), (24, 24, 26), (176, 44, 34), (196, 160, 70)), (202, 160, 116))
    p["r3"] = resistor(((90, 60, 140), (60, 110, 60), (24, 24, 26), (180, 140, 60)), (150, 172, 188))
    return p


def artwork(a):
    pics = pictures()
    for n, c in COLOURS.items():
        pics["patch:" + n] = Image.new("RGB", (14, 14), c)
    for size in ((4096, 3072), (4096, 3584), (4096, 4096)):
        try:
            places, used = pack(pics, *size)
            break
        except ValueError:
            continue
    w, h = size[0], math.ceil(used / 16) * 16
    size = (w, h)
    im = Image.new("RGB", size, MASK)
    rects, patch = {}, {}
    for n, (x, y) in places.items():
        q = pics[n]
        for o in (4, 2):  # spread the edge colour a little, against seams in the smaller mip levels
            im.paste(q.resize((q.width + 2 * o, q.height + 2 * o)), (x - o, y - o))
        im.paste(q, (x, y))
        if n.startswith("patch:"):
            patch[n[6:]] = ((x + 7) / w, 1 - (y + 7) / h)
        else:
            rects[n] = ((x / w, 1 - (y + q.height) / h, (x + q.width) / w, 1 - y / h), q.width / q.height)
    im.save(f"{a}/iigs_inside.png")
    print("[hq] iigs_inside", size, "used", used, flush=True)
    return {"inside": {"rects": rects, "patch": patch}, "ink": labels.ink(a)}
