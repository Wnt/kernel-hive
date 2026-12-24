"""Artwork for the inside of the DataRover 840: both sides of the main board, faces of the chips and cans, stickers and moulded lettering in one
atlas. Drawn from datarover_board.py; no photo is used. Rear sheet: u to the right, v up; display side: a = 178.4 - u to the right."""

import math
import random

import art
import bits
from machines import datarover_board as lay
from machines.datarover_art import NARROW, rabbit
from machines.palm_art import Sheet

MASK, POUR, TRACK, DEEP = (20, 96, 52), (34, 126, 68), (52, 142, 78), (13, 74, 40)
SILK, TIN, COPPER, RIM = (206, 228, 222), (196, 200, 196), (206, 122, 66), (150, 86, 40)
WHITE, GREY = (226, 228, 226), (150, 152, 154)
COLOURS = {
    **bits.PATCHES, "chip": (40, 40, 43), "cream": (232, 220, 190), "creamlow": (196, 180, 146), "tin": (176, 178, 174), "silver": (176, 178, 176), "steel": (172, 168, 160), "bronze": (164, 146, 122),
    "res": (42, 40, 42), "cap": (132, 104, 92), "beige": (188, 176, 154), "green": (40, 126, 92), "blue": (92, 150, 196), "yellow": (212, 156, 40), "sleeve": (28, 30, 34), "purple": (74, 56, 168), "brown": (86, 62, 58),
    "coil": (36, 74, 116), "potted": (150, 178, 192), "coilred": (196, 74, 34), "ferrite": (52, 52, 52), "tape": (232, 206, 28), "former": (30, 30, 32), "ledge": (178, 190, 196), "alu": (194, 198, 202), "copper": (206, 122, 66), "goldpin": (200, 150, 66),
    "pcbedge": (150, 176, 96), "pcb": MASK, "plastic": (31, 32, 36), "plastichi": (44, 45, 50), "flex": (226, 230, 232), "flexgrey": (120, 124, 124), "flexbrown": (120, 72, 34), "solder": (190, 192, 188), "brass": (196, 164, 84), "wirered": (188, 24, 30), "wireblack": (22, 22, 24),
    "screwblack": (34, 34, 37), "lcdframe": (150, 153, 152), "lcdback": (178, 180, 176), "cell": (26, 26, 29), "cellsteel": (168, 168, 164), "foam": (128, 128, 144), "cone": (52, 48, 44), "rubber": (62, 63, 65),
}  # fmt: skip
PLAIN, BOLD = "Nimbus Sans", "Nimbus Sans:bold"


def ways(s, a, b, n, pa, pb, mid, w=0.13, ink=TRACK):
    """A bundle of n tracks from a to b, spaced pa and pb along x, bending at the height `mid`."""
    for i in range(n):
        k = i - (n - 1) / 2
        x0, x1 = a[0] + k * pa, b[0] + k * pb
        d, up = abs(x1 - x0) / 2, 1 if b[1] > a[1] else -1
        s.line([(x0, a[1]), (x0, mid - up * d), (x1, mid + up * d), (x1, b[1])], w, ink)


def side(s, a, b, n, pa, pb, mid, w=0.13, ink=TRACK):
    """The same for bundles that leave sideways."""
    for i in range(n):
        k = i - (n - 1) / 2
        y0, y1 = a[1] + k * pa, b[1] + k * pb
        d, up = abs(y1 - y0) / 2, 1 if b[0] > a[0] else -1
        s.line([(a[0], y0), (mid - up * d, y0), (mid + up * d, y1), (b[0], y1)], w, ink)


def frame(s, x, y, w, h, t=0.16, ink=SILK):
    s.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 0, None, (*ink, 255), t)


def vias(s, d, box, n, keep):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = d.uniform(x0, x1), d.uniform(y0, y1)
        if all(abs(x - a) > w / 2 + 0.5 or abs(y - b) > h / 2 + 0.5 for a, b, w, h in keep):
            s.disc(x, y, 0.36, RIM if d.random() < 0.55 else TIN)
            s.disc(x, y, 0.17, (10, 26, 18))


def edges(s, x0, x1):
    """Mouse bites where the board was broken out of its panel."""
    for x, y in ((x0 + 10, 100.8), (x0 + 60, 100.8), (x1 - 8, 100.8)):
        for i in range(7):
            s.disc(x + 1.2 * i, y, 0.35, (150, 170, 110))


def small(s, rows):
    for x, y, ln, w, lying, _ in rows:
        a, b = (ln + 1.1, w + 0.8) if lying else (w + 0.8, ln + 1.1)
        frame(s, x, y, a, b)


def ring(s, x, y, w, h):
    s.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 0.2, (*COPPER, 255))
    for i in range(5):
        s.disc(x + (i - 2) * w * 0.19, y + (0.2 if i % 2 else -0.3) * h, 0.5, (222, 150, 96))


def rear():
    s = Sheet(45.8, 0, 178.4, 101.1, 14, (*MASK, 255))
    d = random.Random(840)
    for x0, y0, x1, y1 in ((100, 8, 124, 21), (47, 80, 60, 100), (125, 84, 178, 100), (60, 24, 72, 34), (70, 66, 84, 76), (46, 2, 74, 14)):
        s.rect(x0, y0, x1, y1, 1.0, POUR)
    for x0, y0, x1, y1 in ((86, 24, 94, 78), (138, 32, 169, 63)):
        s.rect(x0, y0, x1, y1, 0.5, DEEP)
    cu, cv = lay.AT["CPU"]
    (hu, hv), (lu, lv) = lay.AT["ROM_H"], lay.AT["ROM_L"]
    side(s, (cu - 15, cv), (hu + 11.5, hv + 12), 34, 0.5, 0.42, 136)
    side(s, (cu - 15, cv + 9), (lu + 11.5, lv - 9), 16, 0.5, 0.5, 133)
    ways(s, (cu, cv + 15), (cu - 4, 78), 40, 0.5, 0.62, 69)
    ways(s, (cu, cv - 15), (cu + 2, 22), 36, 0.5, 0.6, 28)
    side(s, (hu - 11, hv + 15), (94.5, 51), 46, 0.34, 0.8, 100)
    ways(s, (hu, hv + 6.5), (lu, lv - 6.5), 26, 0.8, 0.8, 50)
    side(s, (86, 60), (70, 63), 18, 0.5, 0.4, 81)
    side(s, (86, 38), (76, 30), 12, 0.5, 0.5, 82)
    for i in range(9):
        s.line([(60, 78.6 + 0.4 * i), (84 + i, 78.6 + 0.4 * i), (88 + i, 82 + 0.4 * i), (124, 82 + 0.4 * i)], 0.13, TRACK)
    for i in range(6):
        s.line([(60 + 0.7 * i, 16), (60 + 0.7 * i, 24 + 0.7 * i), (66 + 0.7 * i, 30 + 0.7 * i)], 0.4, TRACK)
    keep = [(cu, cv, 32, 32), (hu, hv, 20, 13), (lu, lv, 20, 13), (lay.AT["CNPC"][0], 51.5, 9, 52), (*lay.AT["INV"], 34, 20)]
    vias(s, d, (47, 16, 86, 82), 150, keep)
    vias(s, d, (95, 23, 137, 80), 260, keep)
    vias(s, d, (138, 10, 177, 98), 130, keep)
    # rows of bare contacts for other memory chips
    for v in (hv - 0.4 + 9.7, lv + 9.8, hv - 0.2, lv):
        for i in range(12):
            for x in (hu - 12.4 + 0.45 * i, hu + 7.3 + 0.45 * i):
                s.rect(x - 0.13, v - 0.35, x + 0.13, v + 0.35, 0, COPPER)
    small(s, lay.SMALL)
    for x, y in lay.PADS:
        ring(s, x, y, 10, 4.8)
    for x, y in lay.LUGS:
        s.rect(min(x, 45.8), y - 2.8, x + 1, y + 2.8, 0, (*COPPER, 255))
        s.disc(x, y, 2.9, COPPER)
    pts = lay.FILM
    s.line([*pts, pts[0]], 0.16, SILK)
    for n, w, h in (("RELAY", 10.4, 9), ("TRS", 13.6, 8.6), ("TTO", 14.4, 14.6), ("OPTO", 5, 7), ("OSC", 12, 5.2), ("CNPC", 8.6, 53), ("INV", 33, 19.6)):
        frame(s, *lay.AT[n], w, h)
    for x, y, *_ in lay.CANS:
        s.word("+", BOLD, x + 4.2, y + 2.6, 1.2, SILK, middle=True)
    for t, x, y, turn in lay.LABELS:
        s.word(t, NARROW, x, y, 1.3, SILK, turn=turn, middle=True, fat=3)
    edges(s, 45.8, 178.4)
    return s.done()


def front():
    s = Sheet(0, 0, 132.6, 101.1, 14, (*MASK, 255))
    d = random.Random(1998)
    for x0, y0, x1, y1 in ((0, 84, 80, 101), (16, 86, 60, 98), (108, 12, 132, 30), (64, 6, 82, 16), (112, 74, 131, 100)):
        s.rect(x0, y0, x1, y1, 1.0, POUR)
    g1, g2 = lay.FRONT_AT["GLACIER_1"], lay.FRONT_AT["GLACIER_2"]
    d1, d2 = lay.FRONT_AT["DRAM_1"], lay.FRONT_AT["DRAM_2"]
    s.rect(50, 38, 98, 68, 0.6, DEEP)
    ways(s, (g1[0], g1[1] + 9.5), (g1[0] + 4, 78), 32, 0.4, 0.62, 67)
    ways(s, (g2[0], g2[1] + 9.5), (g2[0] - 4, 78), 32, 0.4, 0.62, 67)
    ways(s, (g1[0], g1[1] - 9.5), (g1[0] + 5, 28), 32, 0.4, 0.5, 38)
    ways(s, (g2[0], g2[1] - 9.5), (g2[0] - 3, 28), 32, 0.4, 0.5, 38)
    side(s, (g1[0] - 9.5, g1[1]), (d1[0] + 11.5, 49.5), 28, 0.4, 0.8, 46)
    side(s, (g1[0] + 9.5, g1[1]), (g2[0] - 9.5, g2[1]), 28, 0.4, 0.4, 73)
    side(s, (g2[0] + 9.5, g2[1]), (100, 54), 28, 0.4, 0.55, 97)
    ways(s, (30, 78), (36, 95), 12, 0.7, 0.9, 86, 0.3)
    ways(s, (22, 64), (30, 34), 6, 0.4, 0.4, 49)
    side(s, (13, 34), (19, 34), 40, 0.5, 0.5, 16)
    keep = [(*g1, 20, 20), (*g2, 20, 20), (*d1, 21, 12), (*d2, 21, 12)]
    vias(s, d, (44, 24, 100, 80), 330, keep)
    vias(s, d, (98, 10, 130, 96), 170, keep)
    vias(s, d, (4, 10, 44, 34), 70, keep)
    small(s, lay.FRONT_SMALL)
    for x, y, turn, n, ln, w, _ in lay.FRONT_SOP:
        if n == 2 and ln < 5:
            frame(s, x, y, 5.0, 4.2) if turn == 0 else frame(s, x, y, 4.2, 5.0)
    for t, x, y, turn, h in lay.FRONT_LABELS:
        s.word(t, NARROW, x, y, h, SILK, turn=turn, middle=True, fat=3)
    s.rect(75.8, 86.2, 80.8, 90.0, 0, (*SILK, 255))
    s.rect(31.4, 12.8, 45.2, 17.2, 0, None, (*SILK, 255), 0.18)
    s.rect(39.8, 13.0, 45.0, 17.0, 0, (*SILK, 255))
    s.word("2", BOLD, 42.4, 15.0, 2.4, (30, 60, 46), middle=True)
    s.word("OKI", "Besley.ttf", 47.4, 11.4, 2.3, (236, 240, 238), middle=True, fat=16)
    s.word("97NK 5D03", NARROW, 63.5, 32.8, 2.4, (12, 40, 26), middle=True)
    s.arc(76.0, 37.4, 3.9, 0, 360, 0.22, (12, 40, 26, 255))
    s.word("NZ", NARROW, 76.0, 37.4, 2.0, (12, 40, 26), turn=14, middle=True)
    for x, y in ((6.0, 95.9), (6.0, 85.7), (3.4, 3.6), (66.6, 10.8), (78.6, 10.8)):
        s.disc(x, y, 1.4, TIN)
    x, y = 129.8, 88.2
    s.disc(x, y, 2.9, COPPER)
    edges(s, 0, 132.6)
    return s.done()


def chip(w, h, rows, ppm=22, ink=GREY, ground=None, dots=()):
    """Face of a chip with rows of (text, x, y, height, turn[, width])."""
    s = Sheet(-w / 2, -h / 2, w / 2, h / 2, ppm, (*(ground or COLOURS["chip"]), 255))
    for t, x, y, k, turn, *wide in rows:
        s.word(t, BOLD if t in ("TOSHIBA", "NEC") else PLAIN, x, y, k, ink, wide[0] if wide else None, turn=turn, middle=True, fat=2)
    for x, y, r in dots:
        s.disc(x, y, r, (24, 24, 27))
    return s


def glacier():
    s = chip(14, 14, [("©GMI JAPAN", 1.5, 0.3, 1.0, 90, 8.2), ("GLACIER-01", 3.3, 0.3, 1.0, 90, 8.2), ("F840276", 5.1, -0.6, 1.0, 90, 5.8)], 26, dots=((-5.4, 5.4, 0.9), (5.6, -5.2, 0.6)))
    logo = Sheet(0, 0, 6, 5.4, 26)
    rabbit(logo, 0.3, 0.2, 5.0, (*GREY, 255), 0.55)
    im, turned = s.done(), logo.done().rotate(90, expand=True)
    x, y = round((14 / 2 - 5.9) * 26), round((14 / 2 - 0.4 - 3.0) * 26)
    im.paste(turned, (x, y), turned)
    return im


def lid(rows, band=None, ground=(196, 199, 202), ink=(40, 40, 44)):
    """Top of a can: a dark or violet segment, then the figures."""
    s = Sheet(-5, -5, 5, 5, 20, (*ground, 255))
    if band:
        s.d.pieslice((*s.p(-5, 5), *s.p(5, -5)), 90, 270, fill=band)
        s.rect(-2.2, -5, 0, 5, 0, (*ground, 255))
    for t, x, y, k in rows:
        s.word(t, PLAIN, x, y, k, ink, middle=True, fat=2)
    return s


def vent():
    s = lid([])
    for a in (90, 210, 330):
        x, y = art_dir(a)
        s.line([(0, 0), (4.6 * x, 4.6 * y)], 0.28, (120, 122, 126))
    return s.done()


def art_dir(deg):
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def inverter():
    s = Sheet(0, 0, 14.6, 19, 22, (*COLOURS["alu"], 255))
    s.rect(1.0, 1.2, 13.2, 17.8, 1.0, (222, 224, 226), (70, 70, 72, 255), 0.12)
    ink = (34, 34, 38)
    for t, x, y, k in (("INV-TH-205(1)", 5.6, 9.6, 1.9), ("9805", 10.0, 9.2, 2.2), ("NC", 12.2, 4.0, 1.1), ("I", 12.2, 16.0, 1.1), ("G", 2.3, 16.0, 1.1), ("O", 2.3, 2.8, 1.1)):
        s.word(t, NARROW, x, y, k, ink, turn=90, middle=True)
    return s.done()


def cr123():
    s = Sheet(0, 0, 34, 53, 9, (*COLOURS["cell"], 255))
    s.rect(0, 0, 3.2, 53, 0, (168, 168, 164, 255))
    for y in (9, 35):
        s.word("Lithium", "EBGaramond-Italic.ttf", 17, y + 5, 4.0, WHITE, middle=True, fat=4)
        s.word("CR123A", BOLD, 17, y - 1, 3.0, WHITE, middle=True)
        s.word("3V", BOLD, 27, y - 5, 1.8, GREY, middle=True)
    return s.done()


def mould(w, h, rows, box=None):
    s = Sheet(0, 0, w, h, 14)
    for dx, ink in ((0.12, (16, 17, 19)), (0, (74, 76, 82))):
        for t, x, y, k, turn in rows:
            s.word(t, NARROW, x + dx, y - dx, k, ink, turn=turn, middle=True, fat=2)
        if box:
            s.rect(box[0] + dx, box[1] - dx, box[2] + dx, box[3] - dx, 0, None, (*ink, 255), 0.2)
    return s.done()


def flex(w, h, rows):
    s = Sheet(0, 0, w, h, 10, (*COLOURS["flex"], 255))
    for i in range(round(w / 1.0)):
        s.line([(0.5 + i, 0), (0.5 + i, h)], 0.35, (200, 206, 210))
    for t, x, y in rows:
        s.word(t, PLAIN, x, y, 1.8, (70, 150, 200), turn=90, middle=True)
    return s.done()


def artwork(a):
    violet = (128, 74, 176)
    pics = {
        "rear": rear(), "front": front(), "f_glacier": glacier(), "f_inv": inverter(), "cr123": cr123(), "f_vent": vent(),
        "f_cpu": chip(28, 28, [("TOSHIBA", 0, -3.2, 1.6, 180, 9.2), ("TMPR3902U", 0, -0.9, 2.0, 180, 14.2), ("9804YBI", 0, 1.2, 1.3, 180, 5.8), ("JAPAN", 0, 2.9, 1.3, 180, 4.8)], 20, (168, 178, 188), dots=((-9.2, -9.4, 2.0), (9.0, 9.4, 2.0), (9.0, -9.4, 2.0))).done(),
        "f_romh": chip(18.2, 10, [("OKI  PIC31H", 0, 0, 1.5, 180, 9.8)], 22, (150, 140, 122), dots=((7.9, 3.8, 0.4),)).done(),
        "f_roml": chip(18.2, 10, [("OKI  PIC31L", 0, 0, 1.5, 180, 9.8)], 22, (150, 140, 122), dots=((7.9, 3.8, 0.4),)).done(),
        "f_dram": chip(20.9, 11.6, [("JAPAN C0AC", 0.6, 2.4, 1.3, 0, 10.2), ("9843 6NN", 0.6, 0.6, 1.3, 0, 8.4), ("51W16160TT6", -0.6, -1.4, 1.3, 0, 10.6)], 22, (134, 116, 92)).done(),
        "f_ucb": chip(7, 7, [("TAIWAN", 2.0, -0.4, 0.8, -90), ("UCB1100BE", 1.0, 0, 0.8, -90), ("F13120", 0, 0, 0.8, -90), ("8125", -1.0, 1.2, 0.8, -90)], 26, dots=((2.4, -2.5, 0.8),)).done(),
        "f_lt1510": chip(10, 3.9, [("9744", -1.6, 0.8, 0.9, 180), ("LT1510CS", 0.6, -0.8, 0.9, 180)], 26).done().rotate(-90, expand=True), "f_ltc1143": chip(3.9, 10, [("9823", 0.8, 0.6, 0.9, -90), ("LTC1143CS", -0.8, 0.4, 0.9, -90)], 26).done(),
        "f_la5318": chip(10, 4.4, [("LA5318", 0.6, 0.7, 1.1, 180), ("7Z7", 0.6, -0.9, 1.1, 180)], 26).done().rotate(-90, expand=True), "f_lc157": chip(4.4, 5.4, [("LC157A", 0.8, 0, 0.8, -90), ("72J", -0.2, -0.6, 0.8, -90)], 26).done(),
        "f_relay": chip(9.2, 6.8, [("ITC137P", 0, 1.9, 1.2, 0), ("CP Clare", 0, 0.1, 1.2, 0), ("9707T7849", 0, -1.7, 1.1, 0)], 22, WHITE).done(), "f_opto": chip(4.2, 5.4, [("8 D", 0, -1.0, 1.1, 180), ("GU", 0, 0.9, 1.1, 180)], 22, WHITE).done(),
        "f_diode": chip(4.6, 3.6, [("P31B", 0, 0, 1.2, 180)], 22, (96, 96, 100)).done(), "f_101": chip(6, 6, [("101", 0, 0, 1.3, 180)], 20, ground=COLOURS["coil"]).done(), "f_470": chip(6, 6, [("470", 0, 0, 1.3, 180)], 20, ground=COLOURS["coil"]).done(),
        "f_tto": chip(5.6, 13.6, [("TTO-01", -1.0, 0.4, 1.8, 90), ("32628", 1.4, 0.0, 1.8, 90)], 20, (30, 30, 24), COLOURS["tape"]).done(),
        "f_22": lid([("86K", 1.2, 2.6, 1.3), ("22", 0.8, 0.6, 1.7), ("35v", 0.8, -1.8, 1.7)], (40, 40, 46)).done(), "f_47": lid([("8PK", 1.2, 2.6, 1.3), ("47", 0.8, 0.6, 1.7), ("16v", 0.8, -1.8, 1.7)], (60, 44, 76)).done(),
        "f_100": lid([("86K", 1.2, 2.6, 1.3), ("100", 0.8, 0.6, 1.7), ("6.3v", 0.8, -1.8, 1.7)], (60, 44, 76)).done(), "f_10": lid([("86K", 1.2, 2.6, 1.3), ("10", 0.8, 0.6, 1.7), ("50v", 0.8, -1.8, 1.7)], (40, 40, 46)).done(),
        "f_oscon": lid([("10", 1.6, 1.4, 1.6), ("16", 1.6, -1.0, 1.6)], violet).done(), "f_big": lid([], None, (206, 212, 220)).done(), "f_plain": lid([], None, (178, 172, 170)).done(),
        "t_cr": mould(26, 9, [("CR123A", 9.6, 4.5, 3.2, 0), ("+", 21, 4.5, 5.0, 0)], (2.2, 2.2, 17.0, 6.8)), "t_abs": mould(30, 5, [(">ABS+PC-FR<", 15, 2.5, 3.0, 0)]),
        "flex": flex(26, 22, [("FUJIKURA-R", 4, 11), ("AWM 2896", 11, 11), ("FUJIKURA-R", 18, 11), ("AWM 2896", 23.5, 11)]),
    }  # fmt: skip
    at = art.Atlas(2560, 4096, bg=(*MASK, 255), pad=5)
    uv, rects = {}, {}
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGBA", (18, 18), (*c, 255)))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/datarover_inside.png")
    return {"in_uv": uv, "in": rects}
