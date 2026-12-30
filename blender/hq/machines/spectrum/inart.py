"""Artwork for the inside of the ZX Spectrum: both faces of the main board, chip labels, bands of the small parts and the
keyboard membrane. Everything is drawn from layout.py; no photo is used as a picture."""

import random

import art
import bits
from machines.c64.art import face
from machines.spectrum import art as spectrum_art
from machines.spectrum import layout as lay
from machines.spectrum.tracks import route, solder_points, TIN

SCALE = 3072 / lay.W
FONT = "BarlowSemi-Medium.ttf"
MASK, LINE, POUR, SILK = (64, 80, 69), (150, 158, 146), (152, 156, 146), (226, 228, 220)
MASK2, LINE2, POUR2 = (56, 138, 100), (84, 176, 140), (96, 184, 158)
HOLE = (34, 32, 26)
PATCHES = {
    "alu": (198, 199, 197), "foam": (112, 86, 58), "copper": (176, 102, 56), "canblue": (62, 122, 188), "brown": (92, 40, 24), "goldcap": (196, 176, 104),
    "label": (222, 220, 210), "ycap": (218, 158, 48), "clip": (200, 168, 92), "indigo": (40, 36, 118), "tuning": (70, 26, 22), "film": (160, 186, 190), "board": (110, 118, 82), "cone": (190, 180, 160), "greycan": (172, 177, 178),
}  # fmt: skip
_BR, _GO = (92, 38, 22), (196, 160, 70)
STRIPS = {
    "orange": (_BR, (_GO, (60, 22, 12), (226, 116, 34), (222, 110, 30))), "red": (_BR, (_GO, (176, 34, 26), (176, 34, 26), (150, 26, 20))),
    "violet": (_BR, (_BR, (140, 84, 46), (112, 60, 140), (226, 196, 50))), "yellow": (_BR, ((190, 34, 28), (190, 34, 28), (228, 200, 48), _GO)),
    "green5": (_BR, (_GO, (40, 22, 16), (52, 124, 80), (120, 62, 36))), "blue": (_BR, (_GO, (150, 74, 40), (120, 122, 126), (50, 92, 170))),
    "pink": ((222, 122, 114), ((196, 44, 38), (222, 104, 44), (124, 118, 130), (110, 46, 34))), "green": ((168, 182, 112), ((70, 124, 72), (34, 60, 44), (206, 204, 170), (150, 160, 70))),
    "grey": ((184, 166, 148), ((176, 44, 38), (40, 34, 32), (176, 44, 38), (120, 60, 44))),
}  # fmt: skip


def board(out):
    k = SCALE
    w, h = round(lay.W * k), round(lay.H * k)
    im = art.Image.new("RGB", (w, 2 * h), MASK)
    im.paste(top(k, w, h), (0, 0))
    im.paste(solder(k, w, h), (0, h))
    im.save(out)


def pen(im, k):
    d = art.ImageDraw.Draw(im)

    def path(pts, wd, col):
        d.line([(x * k, y * k) for x, y in pts], fill=col, width=max(2, round(wd * k)), joint="curve")
        r = wd * k / 2
        for x, y in (pts[0], pts[-1]):
            d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=col)

    def poly(pts, col):
        d.polygon([(x * k, y * k) for x, y in pts], fill=col)

    def dot(x, y, r, col):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=col)

    def word(x, y, s, px, col, turn=0, anchor="mm", mirror=False):
        f = face(FONT, px * k * 1.35)
        b = f.getbbox(s, anchor="ls")
        t = art.Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0)
        art.ImageDraw.Draw(t).text((4 - b[0], 4 - b[1]), s, font=f, fill=255, anchor="ls")
        if mirror:
            t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
        t = t.rotate(turn, expand=True)
        ox = 0 if anchor[0] == "l" else t.width / 2
        im.paste(col, (round(x * k - ox), round(y * k - t.height / 2)), t)

    return d, path, poly, dot, word


def jog(a, b):
    """Track from a to b: level, 45 degrees, level."""
    (x0, y0), (x1, y1) = a, b
    dy, m = y1 - y0, (x0 + x1) / 2
    s = min(abs(dy), abs(x1 - x0)) * (1 if x1 > x0 else -1) / 2
    return [a, (m - s, y0), (m + s, y1), b]


def pins(ref):
    _, _, x, y, n, wide, _, _ = next(c for c in lay.CHIPS if c[1] == ref)
    w = 76.2 if wide else 38.1
    ys = [y + (i - (n / 2 - 1) / 2) * 25.4 for i in range(n // 2)]
    return [(x - w, q) for q in ys], [(x + w, q) for q in ys]


def clear_of_chips(x, y, m=12):
    return all(
        abs(x - cx) > (76 if wd else 38) + m or abs(y - cy) > n * 6.35 + m for _, _, cx, cy, n, wd, _, _ in lay.CHIPS
    )


def frame(path, poly, line, pour):
    """The ground track that runs round the front of the board, and the RAM's supply rails."""
    path(
        [(24, 470), (12, 520), (12, 890), (22, 900), (12, 912), (12, 1160), (124, 1272), (1790, 1272), (1812, 1250)],
        17,
        pour,
    )
    path([(140, 1212), (152, 1232), (1000, 1232), (1030, 1250), (1560, 1250)], 9, line)
    path([(70, 1186), (930, 1186)], 7, line)
    path([(1130, 1186), (1560, 1186)], 7, line)
    path([(80, 962), (900, 962)], 7, line)


def top(k, w, h):
    im = art.Image.new("RGB", (w, h), MASK)
    d, path, poly, dot, word = pen(im, k)
    frame(path, poly, LINE, (128, 136, 124))
    # ground areas round the modulator, the colour circuit, the regulator and the speaker's transistor
    for pts in (
        [(27, 300), (335, 300), (335, 322), (60, 322), (60, 395), (27, 370)], [(110, 505), (170, 505), (170, 548), (110, 548)], [(182, 505), (245, 505), (245, 548), (182, 548)],
        [(104, 838), (206, 838), (228, 858), (292, 858), (270, 900), (104, 900)], [(505, 300), (690, 300), (690, 325), (655, 345), (655, 440), (512, 440)],
        [(485, 20), (490, 20), (490, 330), (485, 330)], [(236, 665), (270, 665), (300, 690), (236, 690)],
        [(1893, 22), (1955, 22), (1955, 105), (1985, 125), (2138, 125), (2138, 232), (1893, 232), (1893, 130), (1878, 122), (1893, 108)],
        [(1985, 22), (2010, 22), (2010, 112), (1985, 112)], [(1530, 1082), (1545, 1075), (1600, 1130), (1700, 1080), (1770, 1096), (1700, 1140), (1540, 1140), (1528, 1120)],
        [(2070, 378), (2138, 372), (2138, 395), (2085, 420), (2080, 442), (2062, 430)],
    ):  # fmt: skip
        poly(pts, POUR)
    # edge connector and the tracks behind it
    for i, x in enumerate(lay.FINGERS):
        if abs(x - lay.KEYWAY) < 14:
            continue
        poly([(x - 9, 2), (x + 9, 2), (x + 9, 58), (x - 9, 58)], (222, 224, 219))
        q = 70 + (i * 5 % 3) * 6
        path([(x, 58), (x, q)], 3, LINE)
        dot(x, q + 2, 7, TIN)
        dot(x, q + 2, 3, HOLE)
        if i % 3:
            path([(x, q), (x - 12, q + 14), (x - 12 - 30 * (i % 4), q + 14)], 3, LINE)
    path([(1868, 78), (1848, 98), (1240, 98)], 12, POUR)
    path([(1878, 117), (1530, 117), (1508, 98)], 13, POUR)
    path([(1070, 86), (1225, 86), (1245, 106)], 10, POUR)
    path([(1070, 122), (1205, 122), (1218, 135), (1395, 135), (1410, 122), (1640, 122)], 9, POUR)
    path([(690, 120), (800, 120), (820, 101), (900, 101)], 9, POUR)
    path([(690, 142), (866, 142), (905, 116), (1000, 116)], 6, POUR)
    path([(1790, 130), (1836, 178), (1836, 215), (1892, 272), (1925, 272)], 11, POUR)
    # address and data tracks: processor to ROM, multiplexers and RAM
    left, right = pins("IC2")
    rom_l, rom_r = pins("IC5")
    for a, b in zip(right[1:15], rom_l, strict=True):
        path(jog(a, b), 3, LINE)
    for i, a in enumerate(right[15:]):
        path([a, (a[0] + 22 + i * 7, a[1]), (a[0] + 34 + i * 7, a[1] + 14), (1660, a[1] + 14)], 3, LINE)
    for i, a in enumerate(rom_r[:9]):
        ex, ey = 1890 - i * 12, 305 + i * 18
        path([a, (a[0] + 14 + i * 4, a[1]), (ex, max(a[1], ey - 24)), (ex, ey)], 3, LINE)
        dot(ex, ey, 7, TIN)
        dot(ex, ey, 3, HOLE)
    for ref, n0 in (("IC26", 1), ("IC23", 11)):
        for a, b in zip(pins(ref)[1], left[n0:], strict=False):
            path(jog(a, b), 3, LINE)
    for a, b in (("IC3", "IC4"), ("IC4", "IC26"), ("IC25", "IC24"), ("IC24", "IC23")):
        for i, (p, q) in enumerate(zip(pins(a)[1], pins(b)[0], strict=False)):
            if i % 3 != 2:
                path(jog(p, (q[0], q[1])), 3, LINE)
    for x in (1068, 1212):
        path([(x - 28, 407), (x - 4, 407), (x + 10, 392), (x + 34, 392)], 12, POUR)
    path([(1330, 412), (1402, 412)], 12, POUR)
    path([(1172, 590), (1250, 590)], 12, TIN)
    for i in range(12):  # the wide bundle in front of the logic chips
        y = 600 + i * 7
        lx, rx = 940 + i * 9, 1330 + i * 2
        path(
            [
                (872, y - 22 + i * 2),
                (lx, y - 22 + i * 2),
                (lx + 22 - i * 2, y),
                (rx, y),
                (rx + 60 - i * 5, y - 60 + i * 5),
                (1404, y - 60 + i * 5),
            ],
            3,
            LINE,
        )
    for i in range(8):  # on to the upper RAM
        x = 1180 + i * 46
        path([(x, 676 - (i % 3) * 5), (x, 684), (x + 12, 696)], 3, LINE)
    ula_l, ula_r = pins("IC1")
    for i, a in enumerate(ula_r):
        y = a[1] + (i % 3 - 1) * 9
        path([a, (a[0] + 14, a[1]), (a[0] + 23, y), (a[0] + 34 + (i * 7 % 4) * 5, y)], 3, LINE)
    for i, a in enumerate(ula_l[8:]):
        path(jog((587 + 63.5, 600 + i * 24), a), 3, LINE)
    # rows of RAM: each pin runs on to the next chip
    for row in (
        [f"IC{13 - i}" for i in range(8)],
        [f"IC{22 - i}" for i in range(4)],
        [f"IC{18 - i}" for i in range(4)],
    ):
        for a, b in zip(row, row[1:], strict=False):
            for i, (p, q) in enumerate(zip(pins(a)[1], pins(b)[0], strict=True)):
                path(jog(p, (q[0], q[1] + (12 if i % 2 else 0))), 4, LINE)
    for i in range(6):  # between the RAM rows
        path(
            [(610 + i * 14, 884 + i * 7), (900 + i * 9, 884 + i * 7), (915 + i * 9, 899 + i * 7), (1560, 899 + i * 7)],
            3,
            LINE,
        )
        path(
            [(100, 875 + i * 5), (330 + i * 20, 875 + i * 5), (338 + i * 20, 883 + i * 5), (650, 883 + i * 5)],
            3 + 3 * (i == 2),
            LINE,
        )
    for i in range(5):  # keyboard socket to the pull-up resistors
        path([(446, 726 + i * 6), (500 + i * 2, 782 + i * 6), (524, 782 + i * 6)], 3, SILK if i < 3 else LINE)
    for i in range(8):  # keyboard diodes
        path([(1660, 640 + i * 25), (1610 - i * 3, 640 + i * 25), (1600 - i * 3, 650 + i * 25)], 3, LINE)
        path([(1806, 640 + i * 25), (1826, 640 + i * 25), (1836, 650 + i * 25)], 3, LINE)
    path([(1995, 505), (2115, 505), (2130, 520), (2130, 1010), (2070, 1072), (2050, 1072)], 5, LINE)
    path([(1640, 520), (1985, 520)], 7, POUR)
    path([(1830, 905), (1640, 905), (1620, 885)], 8, POUR)
    path([(1575, 1250), (1650, 1160), (1760, 1160)], 4, LINE)
    solder_points(dot, (112, 116, 108), 1)
    route(
        im,
        k,
        MASK,
        48,
        420,
        True,
        lambda pts: path(pts, 3.2, LINE),
        lambda x, y: (dot(x, y, 7, TIN), dot(x, y, 3, HOLE)),
    )
    silk(d, path, word, k)
    solder_points(dot, (112, 116, 108), 1)
    x, y = lay.EDGE_PATCH
    poly([(x - 12, y - 12), (x + 12, y - 12), (x + 12, y + 12), (x - 12, y + 12)], (112, 88, 50))
    return im


def sinclair(im, k, x, y, width, col, mirror=False):
    pic = spectrum_art.sinclair_pic(width / 10, (255, 255, 255), k * 10)
    a = pic.getchannel("A")
    if mirror:
        a = a.transpose(art.Image.FLIP_LEFT_RIGHT)
    im.paste(col, (round(x * k), round(y * k - a.height / 2)), a)


def silk(d, path, word, k):
    def box(x0, y0, x1, y1, w=4):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), outline=SILK, width=round(w * k))

    cols = {}
    for kind, x, y in lay.ACROSS:
        cols.setdefault(x, []).append((y, kind))
    for x, ys in cols.items():
        ys = sorted(ys)
        run = [ys[0][0]]
        for y, _ in ys[1:] + [(9999, "")]:
            if y - run[-1] < 34:
                run.append(y)
                continue
            box(x - 41, run[0] - 14, x + 41, run[-1] + 14)
            for a, b in zip(run, run[1:], strict=False):
                path([(x - 41, (a + b) / 2), (x + 41, (a + b) / 2)], 2, SILK)
            run = [y]
    box(498, 146, 680, 222)
    for x, y, turned, dia, ln in lay.CANS:
        a, b = ln * 5 + 12, dia * 5 + 6
        box(*((x - b, y - a, x + b, y + a) if turned else (x - a, y - b, x + a, y + b)))
        word(*((x + b + 14, y + a + 14) if turned else (x - a - 34, y - 18)), "+", 24, SILK)
    for _, ref, x, y, n, wide, lift, _ in lay.CHIPS:
        a, b = (70 if wide else 31), n * 6.35 + 13
        if not lift:
            path(
                [
                    (x - a, y + b),
                    (x - a, y - b),
                    (x - 9, y - b),
                    (x - 9, y - b + 9),
                    (x + 9, y - b + 9),
                    (x + 9, y - b),
                    (x + a, y - b),
                    (x + a, y + b),
                    (x - a, y + b),
                ],
                4,
                SILK,
            )
        if not wide:
            word(x + 26, y - b - 13, ref, 18, SILK)
    for s, x, y, turn in (
        ("IC1", 846, 400, -90), ("IC2", 1395, 142, 0), ("X1", 628, 283, 0), ("X2", 498, 372, 0), ("TR1", 66, 398, 0), ("TR2", 262, 384, 0), ("TR3", 450, 540, 0), ("KB1", 355, 706, 0),
        ("KB2", 1800, 830, 0), ("R65", 171, 848, 0), ("R56", 490, 708, 0), ("C53", 330, 813, 0), ("R63", 330, 839, 0), ("C33", 330, 866, 0), ("C1", 38, 941, 0), ("C2", 354, 912, 0),
        ("C3", 522, 910, 0), ("C5", 218, 1244, 0), ("C6", 430, 1244, 0), ("C7", 640, 1244, 0), ("C8", 846, 1244, 0), ("C64", 930, 985, 0), ("C63", 930, 1011, 0), ("R70", 930, 1037, 0), ("C45", 1097, 1088, 0),
        ("R8", 926, 662, 0), ("R16", 1072, 676, 0), ("R1", 1004, 867, 0), ("R10", 1010, 893, 0), ("R9", 862, 934, 0), ("C60", 1113, 896, 0), ("C59", 1262, 896, 0), ("C58", 1470, 908, 0), ("C57", 1590, 960, 0),
        ("C27", 1590, 700, 0), ("C56", 1162, 1240, 0), ("C55", 1320, 1240, 0), ("C62", 1470, 1240, 0), ("C80", 1652, 1157, 0), ("C79", 1545, 1050, 0), ("R30", 1652, 531, 0), ("R29", 1652, 557, 0),
        ("R28", 1652, 581, 0), ("R31", 1652, 608, 0), ("D1", 1652, 631, 0), ("D2", 1652, 658, 0), ("D3", 1652, 683, 0), ("C34", 2028, 440, 0), ("C50", 2030, 482, 0), ("C66", 2060, 508, 0), ("C46", 2068, 708, 0),
        ("D19", 2072, 780, 0), ("TR4", 1932, 860, 0), ("R26", 1735, 960, 0), ("R52", 1808, 960, 0), ("27", 1662, 1010, 0), ("D9", 1662, 1038, 0), ("TR7", 1762, 1064, 0), ("T1", 860, 10, 0), ("OK1", 980, 8, 0),
        ("L", 860, 36, 0), ("H", 860, 62, 0), ("3", 980, 36, 0), ("4", 980, 62, 0), ("1B", 1156, 10, 0), ("COIL", 2045, 390, 0), ("R37", 500, 100, 90), ("R24", 924, 280, 90), ("R32", 1050, 215, 90),
        ("TR8/9", 584, 497, 0), ("H", 2030, 933, 0), ("N", 1975, 997, 0), ("N", 2080, 997, 0), ("H", 2030, 1050, 0), ("C101", 1900, 310, 90),
    ):  # fmt: skip
        word(x, y, s, 17, SILK, turn)
    word(230, 1272, "8442", 26, SILK)
    word(516, 1272, "SRC168", 26, SILK)
    word(2130, 1130, "SRC166", 24, SILK, 90)
    sinclair(d._image, k, 830, 1270, 222, SILK)
    word(1082, 1272, "ZX SPECTRUM", 25, SILK, 0, "lm")
    word(1346, 1272, "© 1983  ISSUE 4B", 25, SILK, 0, "lm")
    x, y = lay.SPEAKER
    d.arc(((x - 138) * k, (y - 138) * k, (x + 138) * k, (y + 138) * k), 90, 292, fill=SILK, width=round(5 * k))
    for (cx, cy), a, b in (
        (lay.CRYSTALS["X1"], 62, 30),
        (lay.CRYSTALS["X2"], 74, 60),
        ((1772, 885), 134, 30),
        ((372, 743), 102, 30),
        (lay.COIL, 74, 66),
        (lay.POWER_R, 28, 72),
        ((2010, 868), 60, 34),
        ((1725, 1082), 42, 24),
    ):
        box(cx - a, cy - b, cx + a, cy + b)
    box(1908, 128, 2010, 228)
    box(520, 0, 638, 107)
    box(668, 0, 786, 107)
    box(1988, 955, 2068, 1032)
    d.arc(((520) * k, 488 * k, 662 * k, 572 * k), 0, 360, fill=SILK, width=round(4 * k))


def solder(k, w, h):
    """Seen from above like the other face, so words are mirrored: the board is looked at from below."""
    rnd = random.Random(82)
    im = art.Image.new("RGB", (w, h), MASK2)
    d, path, poly, dot, word = pen(im, k)
    frame(path, poly, LINE2, POUR2)
    foil = [
        [(30, 28), (478, 28), (478, 190), (690, 190), (690, 268), (505, 268), (505, 330), (660, 330), (660, 420), (575, 480), (575, 640), (510, 640), (510, 880), (420, 900), (420, 700), (380, 700), (380, 560),
         (250, 560), (250, 880), (40, 880), (40, 600), (24, 560)],
        *[[(150 + i * 103, 965), (172 + i * 103, 990), (172 + i * 103, 1180), (128 + i * 103, 1180), (128 + i * 103, 1000), (110 + i * 103, 965)] for i in range(7)],
        *[[(1218 + i * 103.7, 960), (1240 + i * 103.7, 990), (1240 + i * 103.7, 1190), (1196 + i * 103.7, 1190), (1196 + i * 103.7, 1000), (1180 + i * 103.7, 975)] for i in range(3)],
    ]  # fmt: skip
    for p in foil:
        poly(p, POUR2)
    for _ in range(900):  # the solder under the mask lies in wrinkles
        x, y = rnd.randrange(30, 690), rnd.randrange(30, 1190)
        q = im.getpixel((round(x * k), round(y * k)))
        if q != POUR2:
            continue
        a, c = rnd.uniform(6, 16), rnd.choice(((118, 200, 174), (62, 146, 120), (100, 186, 160)))
        s = rnd.choice((-1, 1))
        path([(x, y), (x + a, y + s * a * 0.6), (x + 2 * a, y + s * a * 0.4)], 2.5, c)
    for i, x in enumerate(lay.FINGERS):
        if abs(x - lay.KEYWAY) < 14:
            continue
        poly([(x - 9, 2), (x + 9, 2), (x + 9, 58), (x - 9, 58)], (188, 178, 164))
        path([(x, 58), (x, 74 + i % 3 * 7), (x - 14, 90 + i % 3 * 7), (x - 14, 140 + i * 4)], 3.4, LINE2)
        dot(x, 74 + i % 3 * 7, 6, TIN)
    path(
        [
            (2090, 60),
            (2010, 92),
            (2010, 150),
            (1960, 190),
            (1960, 420),
            (2010, 470),
            (2010, 760),
            (1900, 860),
            (1900, 990),
        ],
        13,
        POUR2,
    )
    path([(2120, 240), (2120, 520), (2090, 560), (2130, 620), (2130, 1160), (2040, 1270)], 15, POUR2)
    path([(1560, 1240), (1610, 1200), (1610, 700), (1580, 660), (1580, 200)], 10, POUR2)
    for x, y, r in lay.pads():
        dot(x, y, r + 3, MASK2)
    solder_points(dot, (176, 172, 160), 2)
    route(
        im,
        k,
        MASK2,
        82,
        520,
        False,
        lambda pts: path(pts, 3.4, LINE2),
        lambda x, y: (dot(x, y, 6, (176, 182, 168)), dot(x, y, 2.6, HOLE)),
    )
    solder_points(dot, (176, 172, 160), 2)
    for x, y in (
        (2070, 20),
        (2030, 20),
        (2050, 62),
        (2085, 62),
        (520, 30),
        (600, 30),
        (560, 72),
        (610, 72),
        (690, 72),
        (748, 30),
    ):
        poly([(x - 15, y - 13), (x + 15, y - 13), (x + 15, y + 13), (x - 15, y + 13)], (190, 188, 178))
    word(1916, 86, "SRC167", 22, (188, 200, 180), 90, mirror=True)
    word(1330, 1240, "PCB", 24, LINE2, 0, mirror=True)
    return im


def chip(w, h, lines, big):
    """Face of a chip with its pins along the picture's height; the text reads downwards."""
    k = 22
    bg = (42, 42, 44)
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    r = 1.0 * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(20, 20, 21))
    if big:
        for x in (0.22, 0.8):
            d.ellipse(
                (im.width * x - 1.4 * k, im.height / 2 - 1.4 * k, im.width * x + 1.4 * k, im.height / 2 + 1.4 * k),
                fill=(35, 35, 37),
            )
    n = len(lines)
    size = {2: 2.0, 3: 2.5, 4: 2.2}[n] if big else 1.65
    ink = (182, 186, 188) if big else (158, 160, 160)
    for i, s in enumerate(lines):
        y = im.height * ((i + 1) / (n + 1) if big else (0.32, 0.7)[i])
        x = im.width * (0.6 if big else 0.55)
        if lines[0].startswith("Z84"):
            x = im.width * 0.66
        d.text((x, y), s, font=face(FONT, size * k * 1.3), fill=ink, anchor="mm")
    if lines[0].startswith("Z84"):  # Zilog's square with its slanting bars
        s, x, y = 6.2 * k, im.width * 0.38, im.height * 0.42
        d.rectangle((x, y - s / 2, x + s, y + s / 2), fill=(120, 124, 126))
        for q in (0.0, 0.2, 0.4):
            d.line([(x + s * (0.1 + q), y + s / 2), (x + s * (0.6 + q), y - s / 2)], fill=bg, width=round(s * 0.07))
        d.text((x + s / 2, y + s * 0.72), "Zilog", font=face(FONT, 2.4 * k), fill=(120, 124, 126), anchor="mm")
    return im.rotate(-90, expand=True).resize((round(w * 11), round(h * 11)), art.Image.LANCZOS)


def words(w, h, bg, ink, lines, k=16, turn=0):
    """Small label: lines of (text, height in mm, x, y as shares)."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for s, mm, x, y in lines:
        d.text((im.width * x, im.height * y), s, font=face(FONT, mm * k * 1.35), fill=ink, anchor="mm")
    return im.rotate(turn, expand=turn % 90 == 0, fillcolor=bg)


def astec():
    w, h, k = 33.0, 18.6, 18
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (221, 218, 206))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, 5.0 * k), fill=(232, 74, 30))
    d.rectangle((0, 5.0 * k, im.width, 9.6 * k), fill=(24, 22, 24))
    for i in range(5):
        x = (3.2 + i * 1.55) * k
        d.line([(x, 3.4 * k), (x + 1.3 * k, 2.1 * k)], fill=(240, 236, 226), width=round(0.75 * k))
    d.text((3.0 * k, 7.4 * k), "ASTEC", font=face(FONT, 3.3 * k), fill=(240, 238, 230), anchor="lm")
    d.text((11.4 * k, 7.6 * k), "INTERNATIONAL", font=face(FONT, 1.9 * k), fill=(240, 238, 230), anchor="lm")
    d.text((17.0 * k, 11.7 * k), "UM1233 E36", font=face(FONT, 3.2 * k), fill=(40, 38, 40), anchor="mm")
    d.text((3.2 * k, 16.6 * k), "MALAYSIA", font=face(FONT, 2.0 * k), fill=(60, 58, 58), anchor="lm")
    d.text((19.5 * k, 15.6 * k), "8309", font=face(FONT, 3.0 * k), fill=(104, 104, 168), anchor="mm")
    return im


def strip(bg, bands):
    im = art.Image.new("RGB", (72, 16), bg)
    d = art.ImageDraw.Draw(im)
    for x, c in zip((0.12, 0.34, 0.5, 0.72), bands, strict=True):
        d.rectangle((x * 72, 0, (x + 0.1) * 72, 16), fill=c)
    return im


def sleeve(bg, ink):
    """Once round a capacitor, from its + end."""
    im = art.Image.new("RGB", (160, 220), bg)
    d = art.ImageDraw.Draw(im)
    for y in (0, 110):
        d.text((84, y + 24), "22µF 25V", font=face(FONT, 21), fill=ink, anchor="mm")
        d.line([(104, y + 66), (116, y + 74), (104, y + 82)], fill=ink, width=3)
        d.line([(120, y + 66), (132, y + 74), (120, y + 82)], fill=ink, width=3)
    return im


FILM, INK = (108, 176, 196), (226, 231, 230)
SHEET = (219.0, 78.0)


def membrane():
    """ESTIMATE: no photo shows this face. A contact under each key, joined into five and eight lines."""
    k = 6.2
    w, h = SHEET
    im = art.Image.new("RGB", (round(w * k), round(h * k)), FILM)
    d = art.ImageDraw.Draw(im)

    def P(x, y):
        return ((x + w / 2) * k, (93.0 - y) * k)

    keys = {n: (x, y) for n, x, y, _ in spectrum_art.keys()}
    rows = [list("1234567890"), list("QWERTYUIOP"), [*"ASDFGHJKL", "ENTER"], ["CAPS", *"ZXCVBNM", "SYMBOL", "SPACE"]]

    def line(pts, col=INK):
        d.line([P(*p) for p in pts], fill=col, width=round(0.9 * k), joint="curve")

    for r, row in enumerate(rows):  # eight half rows, each on a line of the right-hand tail
        for right, side in enumerate((row[:5], row[5:])):
            y = keys[side[0]][1] + (6.6 if r == 3 else -6.6)
            out = 62.1 + (3 - r + 4 * right if right else 3 - r) * 2.54
            for n in side:
                line([keys[n], (keys[n][0], y)])
            line([(keys[side[0]][0], y), (keys[side[-1]][0], y)])
            if r == 0 and right:
                line([(out, y), (out, 93)])
    for i in range(5):  # five columns, each on a line of the left-hand tail
        for half in (0, 5):
            pts = [keys[row[i + half] if not half else row[9 - i]] for row in rows]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
                line([(x0 + 3, y0), (x0 + 7, y0 - 4), (x0 + 7, y1 + 9), (x1, y1)], (188, 212, 216))
    for x, y in keys.values():
        a, b = P(x, y)
        d.ellipse((a - 4.2 * k, b - 4.2 * k, a + 4.2 * k, b + 4.2 * k), fill=INK, outline=(140, 164, 170), width=3)
        d.ellipse((a - 2.6 * k, b - 2.6 * k, a + 2.6 * k, b + 2.6 * k), outline=(176, 190, 190), width=3)
    return im


def tail(n):
    """Ribbon of the membrane, across x and along y; the bare end is at the bottom."""
    k, w, ln = 8, n * 2.54 + 2.2, 44
    im = art.Image.new("RGB", (round(w * k), ln * k), FILM)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, (ln - 6) * k, im.width, im.height), fill=(66, 74, 82))
    for i in range(n):
        x = (w / 2 + (i - (n - 1) / 2) * 2.54) * k
        d.rectangle((x - 0.62 * k, 0, x + 0.62 * k, im.height), fill=INK)
    return im


def artwork(a):
    board(f"{a}/spectrum_board.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in {**bits.PATCHES, **PATCHES}.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {}
    for _, ref, _, _, n, wide, _, text in lay.CHIPS:
        pics[ref] = chip((15.24 if wide else 7.62) - 2.0, n / 2 * 2.54 + 0.3, text, wide)
    pics |= {"st_" + n: strip(*v) for n, v in STRIPS.items()}
    pics["st_diode"] = strip((176, 78, 42), ((28, 20, 20), (52, 24, 20), (96, 38, 24), (196, 92, 52)))
    pics["st_bluediode"] = strip((44, 122, 196), ((20, 26, 40), (44, 122, 196), (30, 50, 90), (44, 122, 196)))
    pics["st_black"] = strip((28, 28, 30), ((28, 28, 30),) * 3 + ((176, 176, 172),))
    pics["st_power"] = strip((104, 44, 26), ((206, 172, 60), (30, 20, 18), (60, 150, 90), (110, 48, 28)))
    pics["sleeve"], pics["sleeve_black"] = (
        sleeve(PATCHES["indigo"], (150, 150, 196)),
        sleeve((26, 26, 30), (168, 172, 180)),
    )
    pics["astec"] = astec()
    pics["speaker"] = words(
        13,
        13,
        PATCHES["goldcap"],
        (52, 44, 28),
        (("20 mW", 1.9, 0.5, 0.3), ("40 OHM", 1.9, 0.5, 0.52), ("TAIWAN", 1.9, 0.5, 0.74)),
        18,
        12,
    )
    pics["x2"] = words(
        13, 10, PATCHES["greycan"], (40, 44, 48), (("4.433619", 2.4, 0.5, 0.34), ("KDS", 2.4, 0.5, 0.7)), 16, 180
    )
    pics["reg"] = words(
        9.6, 8.4, (38, 38, 40), (170, 172, 172), (("7805", 2.4, 0.5, 0.36), ("CV", 2.0, 0.5, 0.7)), 16, 90
    )
    pics["membrane"], pics["tail5"], pics["tail8"] = membrane(), tail(5), tail(8)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/spectrum_inside.png")
    return {"in_uv": uv, "in": rects}
