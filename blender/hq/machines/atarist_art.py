"""Printed and moulded marks of the Atari 1040STF, SM124 and STM1. All of it is drawn here:
logos are outlines traced point by point beside straightened photos (atarist.sources.md).
Pure Pillow, runs in the system Python."""

import math

import art

HELV = "/System/Library/Fonts/Helvetica.ttc"
FACES = {"r": (HELV, 0), "b": (HELV, 1)}
FALLBACK = {"r": "Nimbus Sans", "b": "Nimbus Sans:bold"}
BLUE, SILVER, INK = (44, 66, 158), (226, 230, 234), (104, 96, 88)
KEYBG, FINK = (211, 205, 188), (236, 232, 216)

# colours that need no texture: one patch each in the atlas
SWATCH = {
    "black": "#1b1b1d", "socket": "#26262a", "void": "#0b0b0c", "rubber": "#232326", "seam": "#3c3930",
    "reset": "#d2cdbd", "pad": "#dedcd4", "lens": "#8c2529", "green": "#2f7a3c", "cream": "#cfc4a4",
    "cord": "#c4bfb1", "mcord": "#b9b4a4", "power": "#2b2b2d", "fkey": "#beb9ab", "screwred": "#8d2f28",
    "deep": "#55524a", "ball": "#8d8a82", "rim": "#cbc8bd", "pin": "#e2dcc6",
}  # fmt: skip


def face(n, px):
    path, i = FACES[n]
    try:
        return art.ImageFont.truetype(path, round(px), index=i)
    except OSError:
        return art.font(FALLBACK[n], px)


def curve(pts):
    """Outline from points; ("c", b, c, d) is a cubic from the point before it."""
    out = []
    for p in pts:
        if p[0] == "c":
            a, b, c, d = out[-1], *p[1:]
            for i in range(1, 13):
                t = i / 12
                s = 1 - t
                out.append(tuple(s**3 * a[k] + 3 * s * s * t * b[k] + 3 * s * t * t * c[k] + t**3 * d[k] for k in (0, 1)))
        else:
            out.append(p)
    return out


def oval(cx, cy, rx, ry, sq=0.62):
    """Rounded-off rectangle-like ring outline (superellipse by cubics)."""
    a, b = rx * sq, ry * sq
    return [(cx, cy - ry), ("c", (cx + a, cy - ry), (cx + rx, cy - b), (cx + rx, cy)), ("c", (cx + rx, cy + b), (cx + a, cy + ry), (cx, cy + ry)),
            ("c", (cx - a, cy + ry), (cx - rx, cy + b), (cx - rx, cy)), ("c", (cx - rx, cy - b), (cx - a, cy - ry), (cx, cy - ry))]  # fmt: skip


# --- ATARI as printed on the monitor and the labels: units of the traced picture, 1880 x 441 ---
FUJI = [
    [(246, 37), (307, 37), (314, 398), (255, 398)],
    [(200, 37), (232, 37), (232, 215), ("c", (228, 300), (150, 372), (38, 398)), (38, 349), ("c", (140, 322), (196, 262), (200, 170))],
    [(324, 37), (355, 37), (359, 170), ("c", (366, 262), (420, 330), (528, 354)), (526, 402), ("c", (410, 376), (340, 300), (332, 215))],
]  # fmt: skip


def _a(x):
    return [[(x, 402), (x + 93, 65), ("c", (x + 108, 12), (x + 186, 12), (x + 204, 65)), (x + 314, 402), (x + 228, 402), (x + 206, 333), (x + 106, 333), (x + 85, 402)],
            [(x + 128, 261), (x + 181, 261), (x + 150, 158)]]  # fmt: skip


ATARI = [
    _a(615),
    [[(884, 30), (1124, 30), (1124, 96), (1050, 96), (1048, 402), (965, 402), (963, 96), (884, 96)]],
    _a(1088),
    [[(1440, 402), (1440, 95), ("c", (1440, 50), (1465, 30), (1505, 30)), (1570, 30), ("c", (1650, 30), (1690, 80), (1690, 135)), ("c", (1690, 185), (1660, 222), (1617, 236)),
      (1705, 402), (1616, 402), (1530, 260), (1524, 262), (1522, 402)],
     [(1527, 200), (1527, 120), ("c", (1527, 102), (1535, 98), (1552, 98)), ("c", (1590, 98), (1604, 120), (1604, 143)), ("c", (1604, 180), (1565, 186), (1527, 200))]],
    [[(1748, 30), (1832, 30), (1828, 402), (1746, 402)]],
]  # fmt: skip

# --- the badge of the 1040STF, millimetres from the top left of its 102 x 10 box ---
B_FUJI = [
    [(12.7, 1.1), (14.2, 1.1), (14.3, 8.95), (12.85, 8.95)],
    [(12.0, 1.1), (12.62, 1.1), (12.55, 4.6), ("c", (12.4, 6.6), (11.2, 8.5), (8.6, 8.9)), (8.35, 7.9), ("c", (10.6, 7.3), (11.9, 5.6), (12.0, 3.6))],
    [(14.35, 1.1), (15.2, 1.1), (15.2, 3.4), ("c", (15.4, 5.5), (16.7, 7.4), (18.65, 7.85)), (18.55, 8.95), ("c", (16.6, 8.7), (14.6, 7.0), (14.4, 4.4))],
]  # fmt: skip


def _ba(x):
    return [[(x, 9.1), (x + 2.0, 2.2), ("c", (x + 2.3, 1.2), (x + 3.6, 1.2), (x + 3.9, 2.2)), (x + 5.95, 9.1), (x + 4.7, 9.1), (x + 4.1, 7.2), (x + 1.6, 7.2), (x + 1.05, 9.1)],
            [(x + 2.0, 6.0), (x + 3.7, 6.0), (x + 2.85, 3.2)]]  # fmt: skip


B_ATARI = [
    _ba(19.9),
    [[(24.9, 1.35), (29.6, 1.35), (29.6, 2.6), (27.95, 2.6), (27.95, 9.1), (26.55, 9.1), (26.55, 2.6), (24.9, 2.6)]],
    _ba(28.7),
    [[(35.3, 9.1), (35.25, 3.0), ("c", (35.25, 1.8), (35.9, 1.4), (36.8, 1.4)), ("c", (38.9, 1.4), (39.9, 2.4), (39.9, 3.8)), ("c", (39.9, 5.0), (39.3, 5.7), (38.3, 6.1)),
      (40.1, 9.1), (38.7, 9.1), (37.1, 6.5), ("c", (36.8, 5.8), (37.0, 5.1), (37.8, 4.9)), ("c", (38.5, 4.7), (38.7, 4.3), (38.7, 3.8)), ("c", (38.7, 2.9), (38.0, 2.6), (37.2, 2.6)),
      ("c", (36.7, 2.6), (36.5, 2.8), (36.5, 3.3)), (36.5, 9.1)]],
    [[(40.65, 1.35), (41.9, 1.35), (42.0, 9.1), (40.75, 9.1)]],
]  # fmt: skip
B_1040 = [
    [[(60.1, 1.3), (61.0, 1.2), ("c", (62.0, 1.2), (62.3, 1.6), (62.3, 2.5)), (62.45, 9.05), (61.05, 9.05), (61.05, 3.2), ("c", (61.05, 2.7), (60.9, 2.55), (60.5, 2.6)), (60.1, 2.6)]],
    [oval(65.4, 5.2, 2.65, 4.0, 0.7), oval(65.4, 5.1, 1.3, 2.7, 0.7)],
    [[(70.3, 1.3), (73.3, 1.3), (73.4, 9.05), (72.0, 9.05), (72.0, 6.65), (69.6, 6.65), ("c", (68.6, 6.6), (68.2, 6.0), (68.5, 5.1))], [(71.75, 1.6), (69.95, 5.2), (71.95, 5.2)]],
    [oval(76.45, 5.2, 2.65, 4.0, 0.7), oval(76.45, 5.1, 1.3, 2.7, 0.7)],
    [[(85.5, 1.1), (85.6, 3.5), ("c", (84.4, 2.8), (82.9, 2.8), (82.6, 3.3)), ("c", (82.4, 3.8), (83.2, 4.0), (84.0, 4.4)), ("c", (85.4, 5.1), (85.9, 5.7), (85.9, 6.7)),
      ("c", (85.9, 8.4), (84.6, 9.2), (82.9, 9.2)), ("c", (81.6, 9.2), (80.7, 9.0), (80.0, 8.6)), (80.0, 6.7), ("c", (81.2, 7.3), (82.6, 7.3), (82.95, 6.7)),
      ("c", (83.1, 6.1), (82.3, 5.9), (81.6, 5.5)), ("c", (80.3, 4.9), (79.8, 4.2), (79.8, 3.3)), ("c", (79.8, 1.9), (81.2, 1.0), (83.0, 1.0))]],
    [[(86.0, 1.2), (92.5, 1.2), (92.6, 3.5), (90.7, 3.5), (90.75, 9.05), (87.95, 9.05), (87.9, 3.5), (86.0, 3.5)]],
    [[(93.7, 1.2), (95.5, 1.2), (95.5, 1.65), (94.35, 1.65), (94.35, 2.15), (95.4, 2.15), (95.4, 2.65), (94.35, 2.65), (94.35, 3.5), (93.75, 3.5)]],
]  # fmt: skip

SM124 = [
    [[(312, 92), (312, 158), ("c", (270, 148), (215, 148), (200, 166)), ("c", (196, 182), (230, 194), (262, 208)), ("c", (305, 228), (320, 255), (320, 292)), ("c", (320, 356), (270, 388), (190, 388)),
      ("c", (150, 388), (118, 384), (92, 372)), (92, 302), ("c", (130, 316), (180, 318), (204, 304)), ("c", (210, 286), (180, 276), (150, 262)), ("c", (105, 240), (88, 212), (88, 172)),
      ("c", (88, 112), (140, 84), (215, 84))]],
    [[(338, 388), (338, 150), ("c", (340, 108), (372, 86), (410, 86)), ("c", (455, 86), (480, 105), (494, 145)), (530, 230), (558, 150), ("c", (575, 104), (610, 84), (650, 84)), ("c", (700, 84), (722, 112), (722, 150)),
      (722, 386), (624, 386), (622, 276), (590, 356), ("c", (575, 398), (490, 398), (476, 356)), (446, 268), (440, 386)]],
    [[(766, 90), (812, 88), ("c", (842, 88), (848, 108), (848, 140)), (846, 388), (790, 388), (790, 150), (766, 146)]],
    [[(870, 180), ("c", (866, 122), (900, 90), (952, 90)), ("c", (1012, 90), (1044, 126), (1044, 172)), ("c", (1044, 230), (1000, 276), (940, 340)), (1040, 340), (1040, 388), (862, 388), (862, 344),
      ("c", (930, 280), (994, 218), (994, 172)), ("c", (994, 146), (978, 136), (955, 136)), ("c", (930, 136), (918, 150), (918, 180))]],
    [[(1130, 92), (1232, 92), (1226, 388), (1172, 388), (1172, 300), (1070, 300), ("c", (1040, 298), (1036, 272), (1046, 250))], [(1172, 150), (1104, 252), (1172, 252)]],
]  # fmt: skip


def shape(im, glyphs, k, ox=0.0, oy=0.0):
    """Fill traced outlines in an L mask; later contours of a glyph are holes."""
    d = art.ImageDraw.Draw(im)
    for g in glyphs:
        for i, c in enumerate(g):
            d.polygon([((x - ox) * k, (y - oy) * k) for x, y in curve(c)], fill=0 if i else 255)
    return im


SS = 3


def mask(w, h):
    return art.Image.new("L", (round(w), round(h)), 0)


def small(im):
    return im.resize((max(1, round(im.width / SS)), max(1, round(im.height / SS))), art.Image.LANCZOS)


def inked(m, ink):
    out = art.Image.new("RGBA", m.size, (*ink, 0))
    out.putalpha(m)
    return out


def shifted(m, dx, dy):
    return art.Image.eval(m, lambda v: v).transform(m.size, art.Image.AFFINE, (1, 0, -dx, 0, 1, -dy))


def relief(m, k, up=0.16, light=170, dark=165, body=26):
    """A raised mark in the colour of its case: lit upper left edges, shaded lower right ones.
    `m` is the mask at SS times the final size, `up` the width of the flanks in mm."""
    from PIL import ImageChops, ImageFilter

    s = max(1, round(up * k * SS))
    m = m.filter(ImageFilter.GaussianBlur(s * 0.35))
    q = max(1, round(s * 0.45))  # lit from above: the 45 degree strokes of the cubes keep both flanks
    a, b = shifted(m, q, s), shifted(m, -q, -s)
    hi, lo = small(ImageChops.subtract(m, a)), small(ImageChops.subtract(m, b))
    top = small(m)
    n = hi.size
    out = art.Image.new("RGBA", n, (255, 255, 255, 0))
    hp, lp, tp, px = hi.load(), lo.load(), top.load(), out.load()
    for y in range(n[1]):
        for x in range(n[0]):
            h, q = hp[x, y] * light // 255, lp[x, y] * dark // 255
            t = tp[x, y] * body // 255
            if q > h:
                px[x, y] = (58, 52, 42, q)
            elif h or t:
                px[x, y] = (246, 242, 230, max(h, t))
            else:
                px[x, y] = (150, 145, 132, 0)
    return out


def textmask(s, cap, k, n="r", track=0.0, squeeze=1.0):
    """One line as a mask at SS times k px/mm, cap height `cap` mm."""
    kk = k * SS
    px = cap * kk * 100 / -face(n, 100).getbbox("H", anchor="ls")[1]
    f = face(n, px)
    w = sum(f.getlength(c) + track * kk for c in s) if track else f.getlength(s)
    im = mask(w + kk * 0.8, cap * 1.7 * kk)
    d, x = art.ImageDraw.Draw(im), kk * 0.4
    for c in s if track else (s,):
        d.text((x, cap * 1.25 * kk), c, font=f, fill=255, anchor="ls")
        x += f.getlength(c) + track * kk
    return im.resize((round(im.width * squeeze), im.height), art.Image.LANCZOS) if squeeze != 1 else im


# --- moulded pictures: lines in units of millimetres, y down -----------------------------


def rhomb(cx, cy, a, b, w=1.0):
    """Isometric tile: half width a, half height b."""
    return [(cx, cy - b), (cx + a, cy), (cx, cy + b), (cx - a, cy)]


def iso(kind):
    """List of ("p", points) raised faces and ("h", points) sunk ones for each picture, 8 x 10 mm."""
    c = 4.0
    lf = lambda t, h, q=0.0: [(c - 3.4, t), (c - 0.25, t + 3.1), (c - 0.25, t + 3.1 + h), (c - 3.4, t + h)]  # noqa: E731
    rt = lambda t, h: [(c + 0.25, t + 3.1), (c + 3.4, t), (c + 3.4, t + h), (c + 0.25, t + 3.1 + h)]  # noqa: E731
    top = rhomb(c, 3.5, 3.4, 3.2)
    if kind == "harddisk":
        return [("p", top), ("h", [(1.5, 3.4), ("c", (2.3, 1.8), (4.6, 1.8), (5.4, 3.2)), ("c", (5.7, 3.9), (5.2, 4.7), (4.0, 6.0))]), ("p", lf(4.1, 2.2)), ("p", rt(4.1, 2.2)), ("h", [(2.6, 7.2), (3.0, 7.5), (3.0, 7.9), (2.6, 7.6)])]
    if kind == "floppy":
        return [("p", top), ("h", [(1.6, 3.6), (3.9, 1.7), (5.9, 3.7), (4.0, 5.8)]), ("p", [(3.45 + 0.85 * math.cos(t / 2), 3.35 + 0.85 * math.sin(t / 2)) for t in range(13)]), ("p", [(3.5, 4.1), (4.2, 3.4), (5.1, 4.3), (4.4, 5.0)]), ("h", [(3.45 + 0.4 * math.cos(t / 2), 3.35 + 0.4 * math.sin(t / 2)) for t in range(13)]),
                ("p", lf(4.1, 0.7)), ("p", [(0.6, 5.5), (1.3, 6.7), (2.6, 7.4), (3.7, 8.7), (3.7, 9.3), (0.6, 6.3)]), ("p", rt(4.1, 2.2))]  # fmt: skip
    if kind == "monitor":
        return [("p", rhomb(c, 2.9, 2.8, 2.7)), ("p", [(1.0, 3.5), (3.8, 6.2), (3.8, 8.8), (1.0, 6.3)]), ("h", [(1.3, 4.2), (3.4, 6.2), (3.4, 7.9), (1.3, 6.0)]), ("p", [(4.2, 6.2), (7.0, 3.5), (7.0, 6.3), (4.2, 8.8)])]
    if kind == "printer":
        return [("p", [(2.6, 1.6), ("c", (2.6, 0.2), (3.4, 0.3), (3.9, 0.9)), (6.0, 2.9), ("c", (5.7, 3.4), (5.8, 4.2), (6.3, 4.5)), (4.1, 6.3), (1.7, 3.8), (2.6, 3.0)]),
                ("p", [(0.6, 3.3), (2.1, 1.9), (2.4, 2.2), (1.2, 3.5), (4.0, 6.6), (6.3, 4.6), (6.6, 4.9), (4.0, 7.2)]), ("p", [(0.6, 4.0), (3.75, 7.2), (3.75, 8.9), (0.6, 5.7)]),
                ("p", [(4.2, 7.4), (6.7, 5.6), (6.7, 6.2), (5.2, 7.4), (6.7, 7.4), (4.2, 9.0)])]  # fmt: skip
    if kind == "phone":
        return [("p", [(0.9, 3.0), (1.5, 2.3), (2.6, 4.0), (2.2, 4.8), (4.9, 7.0), (5.6, 6.6), (7.2, 7.4), (6.4, 8.6), ("c", (3.6, 8.4), (0.7, 5.6), (0.9, 3.0))]),
                ("p", [(2.0, 2.0), (2.4, 1.8), (3.3, 3.4), (3.0, 3.7)]), ("p", [(5.8, 5.9), (6.0, 5.6), (7.7, 6.4), (7.5, 6.9)])]  # fmt: skip
    if kind == "slashes":
        return [("p", [(0.4, 7.4), (3.4, 1.6), (5.1, 1.6), (2.1, 7.4)]), ("p", [(3.3, 7.4), (6.3, 1.6), (8.0, 1.6), (5.0, 7.4)])]
    if kind == "joystick":
        return [("p", [(4.0, 2.0), (7.0, 4.7), (4.0, 7.4), (1.0, 4.7)]), ("h", [(2.9, 3.0), (5.1, 3.0), (5.1, 5.4), ("c", (4.9, 6.2), (3.1, 6.2), (2.9, 5.4))]), ("p", [(3.3, 2.2), (4.7, 2.2), (4.7, 5.2), ("c", (4.5, 5.8), (3.5, 5.8), (3.3, 5.2))]),
                ("p", [(4.0 + 0.8 * math.cos(t / 2), 1.1 + 0.7 * math.sin(t / 2)) for t in range(13)]), ("p", [(0.9, 5.3), (3.8, 7.9), (3.8, 8.9), (0.9, 6.3)]), ("p", [(4.2, 7.9), (7.1, 5.3), (7.1, 6.3), (4.2, 8.9)])]  # fmt: skip
    if kind == "mouse":
        return [("p", [(0.6, 3.2), (2.0, 2.0), (3.6, 3.5), (2.2, 4.8)]), ("p", [(2.3, 1.7), (3.5, 0.7), (5.1, 2.2), (3.9, 3.3)]), ("p", [(2.5, 5.1), (5.4, 2.5), (8.0, 4.9), (5.2, 7.5)]), ("p", [(5.4, 7.9), (8.2, 5.3), (8.2, 6.6), (5.4, 9.1)]), ("p", [(0.4, 3.8), (5.0, 8.0), (5.0, 9.0), (0.4, 4.8)])]
    if kind == "note":
        return [("p", [(3.0, 0.8), (3.6, 0.6), ("c", (3.8, 2.0), (5.6, 2.2), (5.4, 4.6)), ("c", (5.0, 3.2), (4.2, 3.2), (3.7, 3.2)), (3.7, 7.2), ("c", (3.6, 8.8), (1.0, 9.2), (1.0, 7.8)), ("c", (1.0, 6.6), (2.4, 6.3), (3.0, 6.7))])]
    out = kind == "out"
    arrow = [(1.4, 4.6), (3.6, 2.6), (3.6, 3.8), (6.0, 3.8), (6.0, 5.4), (3.6, 5.4), (3.6, 6.6)]
    if not out:
        arrow = [(7.4 - x, y) for x, y in arrow]
    return [("p", [(0.8, 1.2), (7.6, 1.2), (7.6, 8.0), (0.8, 8.0), (0.8, 7.5), (7.1, 7.5), (7.1, 1.7), (0.8, 1.7)]), ("p", arrow)]


def icon(kind, k):
    im = mask(8.6 * k * SS, 10 * k * SS)
    d = art.ImageDraw.Draw(im)
    for t, pts in iso(kind):
        d.polygon([(x * k * SS, y * k * SS) for x, y in curve(pts)], fill=255 if t == "p" else 0)
    return relief(im, k)


# --- badges and labels --------------------------------------------------------------------


def badge(k):
    kk = k * SS
    im = art.Image.new("RGB", (round(102 * kk), round(10 * kk)), (178, 183, 189))
    d = art.ImageDraw.Draw(im)
    silver = shape(mask(*im.size), [[c] for c in B_FUJI] + B_1040, kk)
    im.paste((112, 116, 124), (round(0.09 * kk), round(0.11 * kk)), silver)  # shade of the raised foil
    im.paste((238, 241, 244), (0, 0), silver)
    im.paste((62, 84, 172), (0, 0), shape(mask(*im.size), B_ATARI, kk))
    d.line([(0, im.height), (10 * kk, 0), (im.width, 0)], fill=(60, 58, 54), width=round(0.35 * kk))
    return small(im)


def sm_badge(k):
    """The sunk panel of the SM124, transparent: only the marks and the engraved outline."""
    kk = k * SS
    w, h = 120, 12.7
    ink = art.Image.new("RGBA", (round(w * kk), round(h * kk)), (150, 145, 132, 0))
    d = art.ImageDraw.Draw(ink)
    p = [(x * kk, y * kk) for x, y in ((1, 12.2), (13, 0.5), (119, 0.5), (107, 12.2))]
    d.line([p[0], p[1], p[2]], fill=(84, 78, 68, 230), width=round(0.4 * kk))
    d.line([p[2], p[3], p[0]], fill=(112, 105, 93, 200), width=round(0.3 * kk))
    u, v = 7.25 / 372, 6.9 / 304  # ATARI is 7.25 mm high, SM124 6.9
    fuji = shape(mask(*ink.size), [[c] for c in FUJI], u * kk, 38 - 9.6 / u, 30 - 2.7 / u)
    word = shape(mask(*ink.size), ATARI, u * kk, 615 - 21.2 / u, 30 - 2.7 / u)
    sm = shape(mask(*ink.size), SM124, v * kk, 88 - 77.5 / v, 84 - 2.9 / v)
    for m, c in ((fuji, SILVER), (sm, (134, 129, 118))):
        ink.paste((92, 90, 88, 255), (round(0.1 * kk), round(0.12 * kk)), m)
        ink.paste((*c, 255), (0, 0), m)
    ink.paste((*BLUE, 255), (0, 0), word)
    return small(ink)


def logo(k, h, ink, reg=True):
    """Fuji and ATARI in one colour, h mm high."""
    kk = k * SS
    u = h / 372
    im = shape(mask((1900 * u + h * 0.35) * kk, h * 1.14 * kk), [[c] for c in FUJI] + ATARI, u * kk, 20, 6)
    if reg:
        d = art.ImageDraw.Draw(im)
        r = h * 0.1 * kk
        x, y = (1868 * u + h * 0.1) * kk, r * 1.4
        d.ellipse((x - r, y - r, x + r, y + r), outline=255, width=max(1, round(r * 0.18)))
        d.text((x, y), "R", font=face("b", r * 1.25), fill=255, anchor="mm")
    return inked(small(im), ink)


class Plate:
    """A label: text and lines placed in millimetres."""

    def __init__(self, w, h, k, bg, ink):
        self.k, self.ink = k * SS, ink
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)
        self.raw = k

    def text(self, x, y, s, cap, n="r", anchor="ls", width=None, ink=None):
        px = cap * self.k * 100 / -face(n, 100).getbbox("H", anchor="ls")[1]
        f = face(n, px)
        ink = ink or self.ink
        if width:
            w = f.getlength(s)
            m = mask(w + 4, px * 1.6)
            art.ImageDraw.Draw(m).text((2, px * 1.2), s, font=f, fill=255, anchor="ls")
            q = width * self.k / w
            m = m.resize((round(m.width * q), m.height), art.Image.LANCZOS)
            x0 = {"l": x * self.k, "m": x * self.k - m.width / 2, "r": x * self.k - m.width}[anchor[0]]
            self.im.paste(ink, (round(x0), round(y * self.k - px * 1.2)), m)
        else:
            self.d.text((x * self.k, y * self.k), s, font=f, fill=ink, anchor=anchor)

    def line(self, *pts, w=0.25):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=self.ink, width=max(1, round(w * self.k)))

    def frame(self, x0, y0, x1, y1, r, w=0.25):
        self.d.rounded_rectangle([v * self.k for v in (x0, y0, x1, y1)], radius=r * self.k, outline=self.ink, width=max(1, round(w * self.k)))

    def mark(self, x, y, h, reg=True):
        m = logo(self.raw * SS, h, self.ink, reg)
        self.im.paste(self.ink, (round(x * self.k), round(y * self.k)), m.getchannel("A"))

    def done(self):
        return small(self.im)


def rating(k):
    p = Plate(200, 51, k, (166, 164, 150), (236, 236, 230))
    p.mark(5, 4.2, 9.4)
    p.line((5, 15.8), (96, 15.8))
    p.text(5, 21.6, "1040STF", 2.7, "b")
    p.frame(5, 24, 43, 33.6, 0.9)
    for i, s in enumerate(("FCC ID : EBA72R1040STF", "ATARI CORP.", "MADE IN TAIWAN")):
        p.text(6.2, 26.9 + i * 2.95, s, 1.9)
    p.text(5, 39.4, "CERTIFIED TO COMPLY WITH CLASS B LIMITS. PART 15 OF FCC RULES.", 1.6, width=84)
    p.text(5, 42.0, "SEE INSTRUCTIONS IF INTERFERENCE TO RADIO RECEPTION IS SUSPECTED.", 1.6, width=91)
    p.d.ellipse([v * p.k for v in (100, 4.4, 109, 13.4)], outline=p.ink, width=round(0.45 * p.k))
    p.text(103.4, 9.6, "U", 3.4, "b", "ms")
    p.text(105.8, 11.6, "L", 3.4, "b", "ms")
    for i, s in enumerate(("Listed", "BUSINESS", "EQUIPMENT", "75K4")):
        p.text(111, 6.2 + i * 2.15, s, 1.35)
    for x, s in ((127, "~ 117V"), (146.5, "60Hz"), (163, "0.8A")):
        p.text(x, 8.2, s, 2.0)
    p.line((96, 15.8), (189, 15.8))
    p.d.rectangle([v * p.k for v in (100, 18.6, 189, 21.4)], fill=p.ink)
    bg = (152, 152, 137)
    p.text(101, 21.0, "CAUTION", 2.0, "b", ink=bg)
    p.text(151, 21.0, "WARNING", 2.0, "b", "ms", ink=bg)
    p.text(188, 21.0, "AVIS", 2.0, "b", "rs", ink=bg)
    for i, s in enumerate(("To prevent electrical shock, do not", "remove cover. Refer servicing to", "qualified service personnel.")):
        p.text(100, 26.2 + i * 2.95, s, 1.7)
    for i, s in enumerate(("Risque de choc electrique", "Ne pas ouvrir")):
        p.text(189, 26.2 + i * 2.75, s, 1.7, anchor="rs")
    p.line((100, 34.4), (189, 34.4))
    p.text(189, 38.6, "ATARI CORP. SUNNYVALE, CA. 94086", 2.3, anchor="rs", width=61)
    p.text(100, 48.2, "SERIAL NUMBER:", 2.3, "b", width=29)
    p.line((130, 48.6), (189, 48.6))
    return p.done()


def sm_rating(k):
    p = Plate(242, 65, k, (177, 174, 163), (238, 238, 232))
    p.mark(90.5, 5.0, 9.8)
    p.text(91, 22.7, "MODEL NO: SM124", 2.3, "b", width=34)
    p.text(91, 30.4, "POWER:  220V ~  50Hz 0.26A", 1.8)
    p.text(91, 34.8, "SERIAL NO:", 1.8)
    p.text(91, 40.2, "ATARI CORP", 1.8)
    p.text(91, 43.8, "1196 BORREGAS AVENUE SUNNYVALE", 1.8, width=54.5)
    p.text(91, 47.3, "CA 94086", 1.8)
    p.text(91, 52.4, "MANUFACTURED", 1.8)
    p.text(91, 60.0, "MADE IN KOREA", 1.8)
    p.frame(171, 14.2, 238, 59.4, 2.0, 0.3)
    for y, s in ((19.4, "FUNKENSTÖRT NACH"), (24.4, "DBP-VERFÜGUNG 1046/84."), (35.8, "DIE IN DEM GERÄT ENTSTEHENDE"), (40.8, "RÖNTGENSTRAHLUNG IST"), (45.8, "AUSREICHEND ABGESCHIRMT"), (50.8, "ORTSDOSISLEISTUNG"), (55.8, "KLEINER ALS 10 µR/h.")):
        p.text(174, y, s, 2.2)
    return p.done()


def mouse_label(k):
    p = Plate(45.5, 13.8, k, (214, 212, 204), (28, 28, 30))
    p.mark(0.9, 0.7, 3.1, False)
    p.line((1, 4.5), (44.6, 4.5))
    p.text(1, 6.4, "ATARI STM1", 0.95)
    p.frame(1, 6.9, 14.4, 10.6, 1.1, 0.16)
    p.text(7.7, 9.2, "ATARI CORPORATION", 0.75, anchor="ms")
    p.text(16, 8.0, "SERIAL NUMBER", 0.85)
    p.line((16, 12.6), (44.6, 12.6))
    return p.done()


# --- connector faces, seen by the user of the port ---------------------------------------


def dsub(k, w, h, rows, male, dark=(30, 30, 33), pitch=2.77):
    """Face of a D connector: rows = pins above and below; pins gold or holes black."""
    kk = k * SS
    im = art.Image.new("RGB", (round(w * kk), round(h * kk)), (16, 16, 18) if male else dark)
    d = art.ImageDraw.Draw(im)
    for n, y in zip(rows, (-1.42, 1.42), strict=True):
        for i in range(n):
            cx, cy = (w / 2 + (i - (n - 1) / 2) * pitch) * kk, (h / 2 + y) * kk
            for r, c in ((0.72, (44, 42, 40)), (0.5, (196, 186, 150)), (0.24, (236, 230, 206))) if male else ((0.72, (62, 62, 66)), (0.56, (5, 5, 6))):
                d.ellipse((cx - r * kk, cy - r * kk, cx + r * kk, cy + r * kk), fill=c)
    return small(im)


def dinface(k, r, kind):
    """Round insert of radius r with its key way and contact slots."""
    kk = k * SS
    im = art.Image.new("RGB", (round(2 * r * kk),) * 2, (40, 40, 44))
    d = art.ImageDraw.Draw(im)

    def at(x, y):
        return ((r + x) * kk, (r - y) * kk)

    def hole(x, y, q=0.8):
        a, b = at(x, y)
        d.ellipse((a - q * kk, b - q * kk, a + q * kk, b + q * kk), fill=(6, 6, 7))

    def slot(x, y, ang, ln=1.6, wd=0.42):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d.polygon([at(x + c * p - s * q, y + s * p + c * q) for p, q in ((-ln, -wd), (ln, -wd), (ln, wd), (-ln, wd))], fill=(6, 6, 7))

    key = {5: 1.2, 13: 1.1, 14: 1.35}[kind]
    d.polygon([at(-key, r), at(key, r), at(key, r - 2.2), at(-key, r - 2.2)], fill=(6, 6, 7))
    if kind == 5:
        for a in (0, -45, -90, -135, 180):
            x, y = 3.75 * math.cos(math.radians(a)), 3.75 * math.sin(math.radians(a))
            slot(x, y, a, 1.5)
            hole(x, y, 0.78)
    elif kind == 14:
        for a in (131, 167, 189, 217, 245, 270, 295, 323, 351, 13, 49):
            x, y = 5.4 * math.cos(math.radians(a)), 5.4 * math.sin(math.radians(a))
            slot(x, y, a, 1.7)
            hole(x, y, 0.82)
        for x, y in ((-2.2, 1.0), (2.2, 1.0), (0, -0.8)):
            slot(x, y, 90, 1.7)
            hole(x, y, 0.82)
    else:
        for x in (-3.8, -1.27, 1.27, 3.8):
            for y in (2.45, 0.0, -2.45):
                hole(x, y, 0.95)
        hole(0, -4.45, 0.95)
    return small(im)


def edge_slot(k):
    """Cartridge port: 2 x 20 contacts in a black moulding, 43 x 9.6 mm, 2 mm pitch."""
    kk = k * SS
    im = art.Image.new("RGB", (round(43 * kk), round(9.6 * kk)), (30, 30, 33))
    d = art.ImageDraw.Draw(im)
    d.rectangle([v * kk for v in (1.5, 2.6, 41.5, 7.0)], fill=(7, 7, 8))
    for i in range(20):
        x = 21.5 + (i - 9.5) * 2.0
        for y0, y1 in ((2.0, 4.0), (5.6, 7.6)):
            d.rectangle([v * kk for v in (x - 0.65, y0, x + 0.65, y1)], fill=(12, 12, 13))
            d.rectangle([v * kk for v in (x - 0.36, y0 + 0.2, x + 0.36, y1 - 0.2)], fill=(50, 49, 46))
            d.rectangle([v * kk for v in (x - 0.36, y0 + 0.5, x + 0.36, y0 + 0.8)], fill=(112, 107, 94))
    return small(im)


def lamp(k):
    """Drive or power lamp, 11 x 2 mm: a dark window that glows in the middle."""
    im = art.Image.new("RGB", (round(11 * k), round(2 * k)))
    px = im.load()
    for x in range(im.width):
        t = math.exp(-(((x / k - 5.5) / 1.9) ** 2))
        for y in range(im.height):
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip((62, 48, 50), (232, 74, 104), strict=True))
    return im


def cross(k):
    kk = k * SS
    im = art.Image.new("RGB", (round(6 * kk),) * 2, (140, 141, 142))
    d = art.ImageDraw.Draw(im)
    for a, b in ((1.3, 0.5), (0.5, 1.3)):
        d.rectangle([(3 + s * v) * kk for s, v in ((-1, a), (-1, b), (1, a), (1, b))], fill=(24, 24, 26))
    return small(im)


def grip(k):
    """Ribbed finger grip with its arrow on the mouse's ball ring, 5.8 x 15 mm."""
    im = mask(5.8 * k * SS, 15 * k * SS)
    d = art.ImageDraw.Draw(im)
    kk = k * SS
    for i in range(12):
        d.rectangle([v * kk for v in (0.4, 0.4 + i, 5.4, 0.9 + i)], fill=255)
    d.polygon([(x * kk, y * kk) for x, y in ((0.6, 12.4), (5.2, 12.4), (2.9, 14.6))], fill=255)
    return relief(im, k, 0.14)


def ballring(k):
    """Ring and door round the mouse's ball, 50 x 50 mm, the cable upwards."""
    kk = k * SS
    im = mask(50 * kk, 50 * kk)
    d = art.ImageDraw.Draw(im)
    d.ellipse([0.6 * kk, 0.6 * kk, 49.4 * kk, 49.4 * kk], outline=255, width=round(0.55 * kk))
    d.ellipse([2.2 * kk, 2.2 * kk, 47.8 * kk, 47.8 * kk], outline=255, width=round(0.4 * kk))
    bulge = lambda r, y: [(r * math.sin(a), y - r * math.cos(a)) for a in (math.radians(i) for i in range(-48, 49, 6))]  # noqa: E731
    # the door with the notch of its catch, and below it the opening it slides in
    door = [(-17.8, -10.6), (-17.8, 5), (-16.6, 8.6), (-11, 15.4), (-8.6, 16.6), (-3.4, 16.6), (-3.4, 15.2), (3.4, 15.2), (3.4, 16.6), (8.6, 16.6), (11, 15.4), (16.6, 8.6), (17.8, 5), (17.8, -10.6), *bulge(14.6, 0)[::-1], (-17.8, -10.6)]
    slot = [(-17.8, -10.6), (-17.8, -13.8), *bulge(16.4, -2.8), (17.8, -13.8), (17.8, -10.6)]
    for pts in (door, slot):
        d.line([((25 + x) * kk, (25 - y) * kk) for x, y in pts], fill=255, width=round(0.5 * kk), joint="curve")
    return relief(im, k, 0.2)


def artwork(a, keys, size):
    from machines.atarist_art_keys import fkeys, keytop

    out, pics = {}, []

    def put(name, pic, k):
        """The entry holds the print's rect and its true width and height in mm."""
        pics.append((name, pic.convert("RGBA"), k))

    put("rating", rating(12), 12)
    put("smrating", sm_rating(10), 10)
    put("badge", badge(18), 18)
    put("smbadge", sm_badge(16), 16)
    put("moulabel", mouse_label(16), 16)
    k = 20
    for n in ("phone", "printer", "harddisk", "floppy", "monitor", "slashes", "joystick", "mouse", "note", "in", "out"):
        put("i_" + n, icon(n, k), k)
    for s in ("Modem", "Printer", "Hard Disk", "Floppy Disk", "Monitor", "Power", "Reset", "Out", "Midi", "In", "Video"):
        put("w_" + s, relief(textmask(s, 2.45, k, squeeze=1.08), k, 0.13), k)
    m = mask(5 * k * SS, 5 * k * SS)
    d = art.ImageDraw.Draw(m)
    d.ellipse([v * k * SS for v in (0.6, 0.6, 4.4, 4.4)], fill=255)
    d.ellipse([v * k * SS for v in (1.6, 1.6, 3.4, 3.4)], fill=0)
    put("i_O", relief(m, k), k)
    m = mask(2.4 * k * SS, 5 * k * SS)
    art.ImageDraw.Draw(m).rectangle([v * k * SS for v in (0.8, 0.6, 1.6, 4.4)], fill=255)
    put("i_I", relief(m, k), k)
    m = mask(11 * k * SS, 5 * k * SS)
    d = art.ImageDraw.Draw(m)
    p = [((0.9 + 9.2 * i / 40) * k * SS, (2.5 - 1.3 * math.sin(math.tau * i / 40)) * k * SS) for i in range(41)]
    d.line(p, fill=255, width=round(0.95 * k * SS), joint="curve")
    put("i_ac", relief(m, k), k)
    m = shape(mask(13.4 * k * SS, 10 * k * SS), [[c] for c in FUJI], 9.4 / 372 * k * SS, 20, 26)
    put("i_fuji", relief(m, k, 0.2), k)
    m = shape(mask(6.7 * k * SS, 5 * k * SS), [[c] for c in FUJI], 4.7 / 372 * k * SS, 20, 26)
    put("i_fujis", relief(m, k, 0.14), k)
    for s in ("Brightness", "Contrast", "On/Volume"):
        put("w_" + s, inked(small(textmask(s, 2.3, k)), (232, 231, 224)), k)
    put("db25m", dsub(12, 38.4, 7.9, (13, 12), True), 12)
    put("db25f", dsub(12, 38.4, 7.9, (13, 12), False), 12)
    put("db19f", dsub(12, 30.1, 7.9, (10, 9), False), 12)
    put("db9f", dsub(14, 16.3, 7.6, (5, 4), False, (112, 108, 98)), 14)
    put("din5", dinface(14, 6.1, 5), 14)
    put("din13", dinface(14, 6.1, 13), 14)
    put("din14", dinface(14, 7.7, 14), 14)
    put("edge", edge_slot(9), 9)
    put("cross", cross(12), 12)
    put("lamp", lamp(16), 16)
    for s in ("Power", "Video"):  # cut deeper on the monitor
        put("m_" + s, relief(textmask(s, 2.6, k, squeeze=1.08), k, 0.2, 250, 250, 40), k)
    put("grip", grip(16), 16)
    put("ballring", ballring(9), 9)
    for i, pic in enumerate(fkeys(20)):
        put(f"F{i + 1}", pic, 20)
    for n, c in SWATCH.items():
        put("s_" + n, art.Image.new("RGB", (12, 12), c), 12)
    at = art.Atlas(4096, 2048, pad=4)
    for name, pic, kk in sorted(pics, key=lambda q: -q[1].height):
        out[name] = (at.add(pic), pic.width / kk, pic.height / kk)
    # transparent texels carry the case colour, so that mipmaps do not fringe
    at.im.save(f"{a}/atarist_prints.png")
    ks = art.Atlas(2048, 2048, bg=(*KEYBG, 255), pad=3)
    caps = [keytop(*(size(kk) if kk["label"] else (6, 6)), kk["label"]).convert("RGBA") for kk in keys]  # a blank cap needs no room
    tops = [None] * len(caps)
    for i in sorted(range(len(caps)), key=lambda i: -caps[i].height):
        tops[i] = ks.add(caps[i])
    ks.im.convert("RGB").save(f"{a}/atarist_keys.png")
    mid = lambda r: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)  # noqa: E731
    return {"p": out, "keys": tops, "blank": (0.999, 0.001), "swatch": {n: mid(out["s_" + n][0]) for n in SWATCH}}
