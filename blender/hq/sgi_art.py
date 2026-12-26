"""Silicon Graphics printed matter: badges, port icons, labels, granite specks, AT-101 legends."""

import math

import art
import keyboard as kb

INK = (28, 28, 32)

# INDY as brushed on the badge, outlined from the 1994 product guide; y runs down.
INDY = (
    ((105, 556), (78, 556), (64, 545), (61, 468), (107, 443), (97, 410), (116, 375), (108, 347),
     (130, 323), (134, 288), (168, 240), (161, 201), (204, 124), (196, 106), (205, 84), (239, 83),
     (280, 65), (330, 70), (356, 87), (362, 101), (362, 150), (349, 184), (310, 233), (307, 274),
     (283, 302), (263, 355), (246, 361), (212, 403), (187, 454), (150, 500), (144, 531)),
    ((593, 538), (568, 522), (554, 492), (617, 395), (635, 340), (636, 311), (670, 265), (681, 198),
     (714, 156), (681, 128), (682, 91), (705, 90), (727, 98), (741, 90), (783, 90), (885, 138),
     (933, 195), (963, 214), (987, 255), (1040, 313), (1058, 348), (1108, 391), (1125, 381),
     (1140, 325), (1180, 260), (1209, 192), (1259, 124), (1318, 99), (1341, 126), (1321, 137),
     (1291, 174), (1216, 302), (1205, 350), (1179, 390), (1179, 444), (1162, 470), (1171, 494),
     (1157, 510), (1073, 510), (1013, 473), (980, 441), (956, 399), (932, 398), (903, 339),
     (887, 334), (872, 320), (839, 262), (824, 257), (800, 235), (779, 254), (725, 349), (705, 357),
     (680, 410), (642, 448)),
    ((1578, 561), (1515, 550), (1482, 535), (1479, 517), (1498, 513), (1531, 522), (1579, 510),
     (1578, 464), (1588, 423), (1623, 320), (1633, 267), (1659, 206), (1658, 148), (1629, 137),
     (1590, 153), (1578, 140), (1589, 117), (1621, 106), (1648, 106), (1696, 80), (1710, 88),
     (1756, 79), (1792, 79), (1810, 87), (1880, 87), (1900, 96), (2017, 104), (2049, 129),
     (2086, 141), (2109, 163), (2132, 216), (2132, 276), (2142, 300), (2110, 370), (2061, 417),
     (2041, 427), (2025, 445), (2024, 456), (1927, 505), (1874, 526), (1855, 526), (1826, 544),
     (1802, 543), (1783, 553), (1594, 553)),
    ((2447, 686), (2408, 686), (2399, 677), (2400, 660), (2420, 630), (2466, 586), (2505, 492),
     (2505, 474), (2489, 453), (2478, 422), (2487, 401), (2486, 294), (2495, 271), (2477, 220),
     (2476, 177), (2457, 145), (2411, 125), (2387, 134), (2352, 134), (2343, 115), (2349, 107),
     (2458, 94), (2502, 68), (2541, 77), (2579, 103), (2583, 145), (2592, 165), (2583, 188),
     (2593, 215), (2593, 235), (2583, 256), (2592, 283), (2592, 350), (2584, 368), (2588, 395),
     (2644, 336), (2652, 310), (2680, 292), (2703, 224), (2728, 221), (2749, 163), (2768, 161),
     (2787, 146), (2812, 101), (2865, 75), (2901, 84), (2934, 77), (2922, 148), (2909, 152),
     (2862, 235), (2823, 253), (2795, 307), (2742, 356), (2732, 377), (2705, 393), (2697, 418),
     (2659, 456), (2641, 492), (2604, 527), (2579, 567), (2557, 580), (2518, 627), (2492, 642)),
)  # fmt: skip
INDY_D_HOLE = (
    (1640, 531), (1676, 521), (1730, 530), (1765, 504), (1796, 511), (1815, 496), (1824, 477),
    (1847, 486), (1882, 465), (1911, 437), (1927, 432), (1943, 405), (1967, 391), (2001, 337),
    (2017, 279), (2018, 244), (2027, 231), (2001, 165), (1985, 143), (1927, 119), (1877, 118),
    (1837, 141), (1805, 171), (1763, 262), (1728, 310), (1729, 326), (1707, 378), (1630, 492),
)  # fmt: skip


def cube_paths(r=1.0):
    """Centre lines of the cube logo in a circle of radius r: three bent bars, each closing
    a triangle on both sides."""
    s = 0.135  # half the spacing between neighbouring bars
    g, ln = s / math.cos(math.radians(30)), 0.80
    x1, y1 = -ln * math.cos(math.radians(30)), g + ln / 2
    y2 = y1 + (-s - x1) * math.tan(math.radians(30))
    half = [(-s, g + s * math.tan(math.radians(30)) + 0.03), (-s, y2), (x1, y1)]
    path = [*half, (0, g), *[(-x, y) for x, y in reversed(half)]]
    out = []
    for k in range(3):
        a = math.radians(120 * k)
        c, n = math.cos(a) * r, math.sin(a) * r
        out.append([(x * c - y * n, x * n + y * c) for x, y in path])
    return out


# --- artwork ---------------------------------------------------------------


def cube_flat(px, color):
    im = art.Image.new("L", (px * 4, px * 4), 0)
    d = art.ImageDraw.Draw(im)
    w = px * 4 * 0.053
    for path in cube_paths(px * 1.9):
        q = [(px * 2 + x, px * 2 - y) for x, y in path]
        d.line(q, fill=255, width=round(w * 1.85), joint="curve")
        for x, y in q[1:-1]:
            d.ellipse((x - w * 0.9, y - w * 0.9, x + w * 0.9, y + w * 0.9), fill=255)
    out = art.Image.new("RGBA", (px, px), (*color, 0))
    out.putalpha(im.resize((px, px), art.Image.LANCZOS))
    return out


def specks(path, base, dark, light, n=1024, mm=180.0, seed=3, dens=1.0):
    """Tileable granite: chips of two colours in a tinted ground. Multiplied by the
    material colour, so `base` is the ground's share of it."""
    import numpy as np

    rng = np.random.default_rng(seed)
    ss = 2
    im = art.Image.new("RGB", (n * ss, n * ss), base)
    d = art.ImageDraw.Draw(im)
    k = n * ss / mm
    for cols, count, lo, hi in ((dark, 2400, 0.10, 0.42), (light, 1900, 0.09, 0.30)):
        for _ in range(int(count * dens)):
            x, y = rng.uniform(0, n * ss, 2)
            r = (lo + (hi - lo) * rng.random() ** 3) * k
            c = cols[rng.integers(len(cols))]
            t = rng.uniform(0.35, 1.0)
            c = tuple(round(a + (b - a) * t) for a, b in zip(base, c, strict=True))
            pts = [
                (r * q * math.cos(a), r * q * math.sin(a))
                for a, q in zip(np.linspace(0, 6.28, 7)[:-1], rng.uniform(0.6, 1.3, 6), strict=True)
            ]
            for ox in (-n * ss, 0, n * ss):
                for oy in (-n * ss, 0, n * ss):
                    if abs(x + ox - n) < n + 40 and abs(y + oy - n) < n + 40:
                        d.polygon([(x + ox + a, y + oy + b) for a, b in pts], fill=c)
    im.resize((n, n), art.Image.LANCZOS).save(path)


def wordmark(s, px, ink, weight="Black", track=0.0):
    """Silicon Graphics lettering: a heavy condensed grotesque, slanted 11 degrees. The one-word mark is set tight and black;
    the two words on the monitors are lighter and wider spaced (`weight="Bold", track=0.05`). `track` is a share of `px`."""
    f = art.font(f"Helvetica Neue:style=Condensed {weight}", px * 3)
    im = art.Image.new("L", (round(f.getlength(s) + (2 + len(s) * track) * px * 3), px * 4), 0)
    d, x = art.ImageDraw.Draw(im), px * 1.5
    for i, c in enumerate(s):
        d.text((x, px * 3), c, font=f, fill=255, anchor="ls")
        x += f.getlength(s[i : i + 2]) - f.getlength(s[i + 1 : i + 2]) + track * px * 3
    im = im.transform(im.size, art.Image.Transform.AFFINE, (1, 0.2, -0.6 * px, 0, 1, 0), art.Image.Resampling.BICUBIC)
    x0, y0, x1, y1 = im.getbbox()
    im = im.crop((x0 - 18, y0 - 18, x1 + 18, y1 + 18))
    im = im.resize((im.width // 3, im.height // 3), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def rear_icon(kind, px=64):
    """The rear panel's pictograms, black line art."""
    n = px * 4
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    f, w = (*INK, 255), n // 16

    def r(a, b, c, e, **k):
        d.rounded_rectangle((a * n, b * n, c * n, e * n), radius=n * 0.06, **k)

    if kind == "screen":
        r(0.05, 0.15, 0.95, 0.75, outline=f, width=w)
        d.line((0.3 * n, 0.88 * n, 0.7 * n, 0.88 * n), fill=f, width=w)
    elif kind == "mouse":
        r(0.2, 0.3, 0.8, 0.98, outline=f, width=w)
        d.line((0.2 * n, 0.55 * n, 0.8 * n, 0.55 * n), fill=f, width=w // 2)
        d.line((0.5 * n, 0.3 * n, 0.5 * n, 0.55 * n), fill=f, width=w // 2)
        d.line((0.5 * n, 0.3 * n, 0.55 * n, 0.12 * n, 0.75 * n, 0.05 * n), fill=f, width=w // 2)
    elif kind == "keys":
        r(0.02, 0.3, 0.98, 0.75, outline=f, width=w // 2)
        for i in range(3):
            y = (0.42 + 0.1 * i) * n
            d.line((0.12 * n, y, 0.88 * n, y), fill=f, width=w // 2)
    elif kind in "12":
        d.ellipse((0.08 * n, 0.08 * n, 0.92 * n, 0.92 * n), outline=f, width=w)
        d.text((0.5 * n, 0.52 * n), kind, font=art.font("Lato:bold", n * 0.6), fill=f, anchor="mm")
    elif kind == "phones":
        d.arc((0.15 * n, 0.15 * n, 0.85 * n, 0.95 * n), 180, 360, fill=f, width=w)
        d.ellipse((0.08 * n, 0.5 * n, 0.25 * n, 0.8 * n), fill=f)
        d.ellipse((0.75 * n, 0.5 * n, 0.92 * n, 0.8 * n), fill=f)
    elif kind == "mic":
        d.ellipse((0.35 * n, 0.05 * n, 0.65 * n, 0.5 * n), fill=f)
        d.arc((0.22 * n, 0.1 * n, 0.78 * n, 0.7 * n), 0, 180, fill=f, width=w)
        d.line((0.5 * n, 0.7 * n, 0.5 * n, 0.95 * n), fill=f, width=w)
    elif kind == "line":
        for i in range(3):
            q = 0.14 + 0.13 * i
            for a in (-45, 135):
                d.arc(((0.5 - q) * n, (0.5 - q) * n, (0.5 + q) * n, (0.5 + q) * n), a, a + 90, fill=f, width=w)
    elif kind == "cam":
        r(0.12, 0.42, 0.72, 0.85, fill=f)
        d.ellipse((0.1 * n, 0.08 * n, 0.42 * n, 0.42 * n), fill=f)
        d.ellipse((0.42 * n, 0.08 * n, 0.74 * n, 0.42 * n), fill=f)
        d.polygon([(0.72 * n, 0.62 * n), (0.95 * n, 0.45 * n), (0.95 * n, 0.82 * n)], fill=f)
    elif kind == "phone":
        d.pieslice((0.05 * n, 0.12 * n, 0.95 * n, 0.8 * n), 180, 360, fill=f)
        d.polygon([(0.3 * n, 0.4 * n), (0.7 * n, 0.4 * n), (0.85 * n, 0.88 * n), (0.15 * n, 0.88 * n)], fill=f)
    elif kind == "net":
        for a, b in ((0.2, 0.2), (0.8, 0.2), (0.5, 0.8)):
            d.rectangle(((a - 0.11) * n, (b - 0.11) * n, (a + 0.11) * n, (b + 0.11) * n), fill=f)
        d.line((0.05 * n, 0.5 * n, 0.95 * n, 0.5 * n), fill=f, width=w)
    elif kind == "par":
        r(0.05, 0.1, 0.95, 0.9, outline=f, width=w)
        d.line((0.25 * n, 0.25 * n, 0.5 * n, 0.75 * n), fill=f, width=w)
        d.line((0.5 * n, 0.25 * n, 0.75 * n, 0.75 * n), fill=f, width=w)
    elif kind == "scsi":
        d.polygon([(0.5 * n, 0.1 * n), (0.9 * n, 0.5 * n), (0.5 * n, 0.9 * n), (0.1 * n, 0.5 * n)], outline=f, width=w)
        d.line((0.35 * n, 0.5 * n, n, 0.5 * n), fill=f, width=w)
    return im.resize((px, px), art.Image.LANCZOS)


REAR_ICONS = "screen mouse keys 1 2 phones mic line cam phone net par scsi".split()
STRIP = ("RESET", "CTRL", "C.TEMP", "CONV.", "GEOM.", "SIZE", "CENT.", "SELECT", "POWER\nSAVING")


def d_outline(w, h, k, r=1.7):
    """Corners of a D-sub face, wide side up, rounded; pixels at k a millimetre."""
    dx = (h - 2 * r) * math.tan(math.radians(10))
    c = ((r, r), (w - r, r), (w - r - dx, h - r), (r + dx, h - r))
    arcs = ((180, 270), (270, 360), (0, 80), (100, 180))
    pts = []
    for (x, y), (a, b) in zip(c, arcs, strict=True):
        for i in range(7):
            t = math.radians(a + (b - a) * i / 6)
            pts.append(((x + r * math.cos(t)) * k, (y + r * math.sin(t)) * k))
    return pts


def holes(d, pts, rad, k, slot=False):
    """Contact openings: pale moulded rim below, black inside."""
    for x, y in pts:
        x, y, r = x * k, y * k, rad * k
        d.ellipse((x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35), fill=(104, 104, 106, 255))
        d.ellipse((x - r * 1.3, y - r * 1.45, x + r * 1.3, y + r * 1.1), fill=(34, 34, 36, 255))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(4, 4, 5, 255))
        if slot:
            d.rectangle((x - r * 0.35, y - r * 0.1, x + r * 0.35, y + r * 0.6), fill=(150, 122, 62, 255))


def faces():
    """Mating faces of the rear connectors, name -> picture. Sizes are the connector standards'."""
    out, up = {}, 3

    def dsub(name, w, h, rows, rad, k=14):
        k *= up
        im = art.Image.new("RGBA", (round(w * k), round(h * k)), (34, 34, 36, 0))
        d = art.ImageDraw.Draw(im)
        d.polygon(d_outline(w, h, k), fill=(34, 34, 36, 255))
        for n, pitch, x0, y in rows:
            holes(d, [(x0 + pitch * i, y) for i in range(n)], rad, k)
        out[name] = im.resize((im.width // up, im.height // up), art.Image.LANCZOS)

    def row(n, pitch, w, y, off=0.0):
        return n, pitch, (w - pitch * (n - 1)) / 2 + off, y

    dsub("f_d15", 24.2, 8.0, [row(8, 2.77, 24.2, 2.6), row(7, 2.77, 24.2, 5.44)], 0.62)
    dsub("f_d25", 38.0, 8.0, [row(13, 2.77, 38, 2.6), row(12, 2.77, 38, 5.44)], 0.62)
    dsub("f_13w3", 38.0, 8.0, [row(5, 2.3, 38, 2.6, -3.3), row(5, 2.3, 38, 5.44, -4.4)], 0.62)
    dsub("f_d60", 24.2, 8.0, [row(15, 1.4, 24.2, 1.6 + 1.6 * i, 0.35 * (-1) ** i) for i in range(4)], 0.4, 18)
    dsub("f_scsi", 36.0, 6.2, [row(25, 1.27, 36, 2.1), row(25, 1.27, 36, 4.1)], 0.38, 16)

    def din(name, pins, key):
        k = 16 * up
        im = art.Image.new("RGBA", (10 * k, 10 * k), (42, 42, 45, 0))
        d = art.ImageDraw.Draw(im)
        d.ellipse((0.4 * k, 0.4 * k, 9.6 * k, 9.6 * k), fill=(42, 42, 45, 255))
        for a in (90, 215, 325):  # guides in the shell
            x, y = 5 + 4.5 * math.cos(math.radians(a)), 5 + 4.5 * math.sin(math.radians(a))
            d.ellipse(((x - 0.75) * k, (y - 0.75) * k, (x + 0.75) * k, (y + 0.75) * k), fill=(168, 166, 158, 255))
        d.rectangle([v * k for v in key], fill=(4, 4, 5, 255))
        holes(d, pins, 0.5, k)
        out[name] = im.resize((160, 160), art.Image.LANCZOS)

    din("f_ps2", [(3.3, 6.9), (6.7, 6.9), (2.4, 4.7), (7.6, 4.7), (3.9, 2.7), (6.1, 2.7)], (4.3, 3.9, 5.7, 5.4))
    din(
        "f_ser",
        [(3.9, 7.4), (6.1, 7.4), (2.4, 5.2), (5, 5.2), (7.6, 5.2), (3, 3.0), (5, 3.0), (7, 3.0)],
        (4.4, 1.1, 5.6, 1.9),
    )
    din("f_svid", [(3.4, 6.6), (6.6, 6.6), (3, 4.2), (7, 4.2)], (4.0, 7.4, 6.0, 8.2))
    # 8-way jack seen into its mouth: gold springs under the roof
    im = art.Image.new("RGBA", (260, 230), (10, 10, 11, 255))
    d = art.ImageDraw.Draw(im)
    for i in range(8):
        x = 48 + i * 22
        d.polygon([(x, 0), (x + 9, 0), (x + 9, 96), (x, 96)], fill=(176, 138, 62, 255))
        d.rectangle((x, 96, x + 9, 108), fill=(92, 70, 34, 255))
    out["f_rj"] = im
    return out


def type_plate():
    """The monitor's rating plate, line for line as in the straight photo of a GDM-17E11's back; ten pixels a millimetre."""
    im = art.Image.new("RGBA", (1710, 480), (196, 196, 182, 255))
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, px, spec="Nimbus Sans"):
        d.text((x - 40, y - 18), s, font=art.font(spec, px), fill=(*INK, 255), anchor="lm")

    def ring(box, w=4, r=8):
        d.rounded_rectangle([box[0] - 40, box[1] - 18, box[2] - 40, box[3] - 18], radius=r, outline=INK, width=w)

    d.rectangle((14, 78, 1698, 82), fill=INK)
    ring((76, 110, 435, 255))
    ring((448, 110, 803, 255))
    ring((818, 113, 890, 166), 3, 10)
    ring((824, 119, 884, 160), 3, 8)
    ring((492, 168, 647, 242), 3, 12)
    rows = [
        (78, 50, "MODEL : GDM-17E11", 28), (78, 79, "COLOR GRAPHIC DISPLAY", 28), (84, 133, "100-120V    50/60Hz   2.7A", 27),
        (457, 133, "220-240V    50-60Hz  1.5A", 27), (194, 164, "LISTED 13C1", 17), (194, 181, "INFORMATION", 17),
        (194, 198, "TECHNOLOGY", 17), (194, 215, "EQUIPMENT", 17), (122, 236, "E73362", 15), (322, 236, "LR56035", 15),
        (575, 199, "ERGONOMIE", 12), (575, 211, "GEPRÜFT", 12), (832, 140, "VCCI", 22),
        (88, 283, "FCC ID : INZ17E11", 20), (88, 308, "This device complies with Part 15 of the FCC rules.", 20),
        (88, 332, "Operation is subject to the following two conditions:(1)", 20),
        (88, 356, "this device may not cause harmful interference, and (2)", 20),
        (88, 380, "this device must accept any interference received,", 20),
        (88, 404, "including interference that may cause undesired operation.", 20), (90, 452, "MANUFACTURED BY SONY CORP.", 20),
        (1018, 128, "Product complies with DHHS Rules-21CFR-Subchapter", 20), (1018, 152, "J-applicable at date of manufacture.", 20),
        (1018, 176, "SONY CORPORATION", 21), (1018, 201, "7-35 Kitashinagawa 6-chome, Shinagawa-ku, Tokyo, 141 Japan", 16),
        (1018, 232, "INY MANUFACTURED :", 20), (1018, 275, "Product complies with radiation emitting devices", 20),
        (1018, 299, "regulations applicable at date of manufacture.", 20), (1018, 323, "Ichinomiya, Japan", 20),
        (1552, 321, "SCC-G28S-A", 20), (1712, 319, "K", 17), (1018, 375, "Die in diesem Gerät entstehenden Röntgenstrahlen werden durch", 20),
        (1018, 398, "die eigensichere Kathodenstrahlröhre ausreichend abgeschirmt.", 20), (1018, 452, "MADE IN JAPAN", 20),
        (1018, 480, "FABRIQUE AU JAPON", 20), (1595, 479, "4-041-633-41", 21),
    ]  # fmt: skip
    for row in rows:
        t(*row)
    ring((1709, 308, 1730, 330), 2, 0)
    for x in (202, 584):  # the sign for alternating current
        d.arc((x - 40, 105, x - 22, 124), 180, 360, fill=INK, width=3)
        d.arc((x - 24, 105, x - 6, 124), 0, 180, fill=INK, width=3)
    d.ellipse((78, 139, 138, 199), outline=INK, width=5)
    t(133, 184, "U", 30, "Nimbus Sans:bold")
    t(150, 194, "L", 30, "Nimbus Sans:bold")
    d.arc((283, 141, 339, 203), 40, 320, fill=INK, width=6)
    t(333, 190, "SA", 34, "Nimbus Sans Narrow:bold")
    d.polygon([(468, 199), (491, 159), (515, 199)], outline=INK, width=6)
    d.line((528, 150, 528, 224), fill=INK, width=2)
    d.ellipse((625, 152, 717, 224), fill=INK)
    d.text((671, 191), "GS", font=art.font("Nimbus Sans:bold", 50), fill=(196, 196, 182, 255), anchor="mm")
    return im


def caution_label():
    """Yellow sticker at the foot of the monitor's back, from the same photo."""
    im = art.Image.new("RGBA", (496, 148), (226, 220, 28, 255))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(("CAUTION:See Instruction Manual", "for proper selection of the Power", "Supply Cord.")):
        d.text((20, 36 + 38 * i), s, font=art.font("Nimbus Sans Narrow", 35), fill=(*INK, 255), anchor="lm")
    d.polygon([(220, 118), (244, 104), (268, 118), (244, 132)], outline=INK, width=3)
    d.text((302, 122), "4-033-056-02", font=art.font("Nimbus Sans", 25), fill=(*INK, 255), anchor="lm")
    return im


def slot_row(n=67, w=1640, h=32):
    """The row of slots over the monitor's sockets: upright in the middle, leaning outwards to both ends."""
    im = art.Image.new("RGBA", (w * 2, h * 2), (60, 58, 54, 0))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        u = 2 * i / (n - 1) - 1
        x, lean = w + u * (w - 46), -30 * u
        d.polygon([(x + lean - 15, 0), (x + lean + 13, 0), (x - lean + 13, 2 * h), (x - lean - 15, 2 * h)], fill=(30, 29, 28, 255))
    return im.resize((w, h), art.Image.LANCZOS)


def artwork(a):
    white = (236, 238, 238)
    at = art.Atlas(2048, 2048)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    x0, y0 = 40, 50
    im = art.Image.new("L", (2934, 660), 0)
    d = art.ImageDraw.Draw(im)
    for p in INDY:
        d.polygon([(x - x0, y - y0) for x, y in p], fill=255)
    d.polygon([(x - x0, y - y0) for x, y in INDY_D_HOLE], fill=0)
    im = im.resize((800, 180), art.Image.LANCZOS)
    pic = art.Image.new("RGBA", im.size, (*white, 0))
    pic.putalpha(im)
    put("indy", pic)
    put("sgw", wordmark("SiliconGraphics", 120, white))
    put("sgk", wordmark("SiliconGraphics", 120, INK))
    put("silicon", wordmark("Silicon", 110, INK, "Bold", 0.05))
    put("graphics", wordmark("Graphics", 110, INK, "Bold", 0.05))
    put("cube", cube_flat(220, INK))
    for k in REAR_ICONS:
        put("r_" + k, rear_icon(k))
    grey = (74, 74, 72)
    for s in STRIP:
        rows = [art.text(t, "Nimbus Sans", 30, grey, 3) for t in s.split("\n")]
        w = max(r.width for r in rows)
        pic = art.Image.new("RGBA", (w, sum(r.height for r in rows)), (*grey, 0))
        y = 0
        for r in rows:
            pic.paste(r, (0, y))
            y += r.height
        put("m_" + s.split("\n")[0], pic)
    for s in ("Num\nLock", "Caps\nLock", "Scroll\nLock"):
        pic = art.Image.new("RGBA", (120, 84), (*INK, 0))
        art.ImageDraw.Draw(pic).multiline_text((4, 2), s, font=art.font("Nimbus Sans:italic", 34), fill=(*INK, 255))
        put("k_" + s.split("\n")[0], pic)
    im = art.Image.new("RGBA", (90, 420), (238, 238, 234, 255))  # serial number label
    d = art.ImageDraw.Draw(im)
    x = 90
    while x < 350:
        w = 2 + (x * 7919) % 5
        d.rectangle((22, x, 62, x + w), fill=INK)
        x += w + 2 + (x * 104729) % 4
    put("label", im)
    for name, pic in faces().items():
        put(name, pic)
    im = art.Image.new("RGBA", (560, 70), (*INK, 0))  # corner marks round the rear logo
    d = art.ImageDraw.Draw(im)
    d.line((3, 60, 3, 3, 50, 3), fill=(*INK, 255), width=5)
    d.line((510, 3, 556, 3, 556, 60), fill=(*INK, 255), width=5)
    put("corners", im)
    put("type", type_plate())
    put("caution", caution_label())
    put("slots", slot_row())
    at.im.save(f"{a}/sgi_decals.png")
    specks(f"{a}/speck_blue.png", (165, 165, 165), [(66, 40, 110), (52, 56, 84), (70, 62, 104)],
           [(255, 255, 235), (215, 255, 240)], seed=5, dens=1.5)  # fmt: skip
    specks(f"{a}/speck_gran.png", (226, 226, 226), [(96, 104, 128), (120, 118, 116), (80, 84, 110)],
           [(255, 255, 255), (250, 250, 240)], seed=9)  # fmt: skip
    out["at101"] = kb.legends(at101_keys(), f"{a}/at101.png", (38, 40, 48), "Helvetica Neue:style=Medium Italic", TOPCUT)
    return out


# --- AT-101 keyboard ---

TOPCUT = (6.6, 5.2)
S = 2.15


def hollow(d, x, y, s, ink):
    """Outlined Shift arrow."""
    p = ((0.5, 0), (1, 0.5), (0.75, 0.5), (0.75, 1), (0.25, 1), (0.25, 0.5), (0, 0.5), (0.5, 0))
    d.line([(x + a * s, y + b * s) for a, b in p], fill=ink, width=max(1, round(s * 0.08)), joint="curve")


def tabs(d, x, y, s, ink):
    """Tab arrows running into their stops."""
    w = max(1, round(s * 0.07))
    for yy, a, b in ((0.22, 1, 0.12), (0.75, 0, 0.88)):
        k = 0.17 if b < a else -0.17
        d.line((x + a * s, y + yy * s, x + b * s, y + yy * s), fill=ink, width=w)
        d.polygon(
            [(x + b * s, y + yy * s), (x + (b + k) * s, y + (yy - 0.11) * s), (x + (b + k) * s, y + (yy + 0.11) * s)],
            fill=ink,
        )
        e = b - k * 0.6
        d.line((x + e * s, y + (yy - 0.18) * s, x + e * s, y + (yy + 0.18) * s), fill=ink, width=w)


def at101_keys():
    """Origin: top-left of the ` key. y grows toward the typist."""
    t, big, u, keys = "t", 3.2, kb.U, []

    def add(x, y, spec, **kw):
        keys.extend(kb.row(x, y, spec, **kw)[0])

    def al(c):
        return [(t, 1.4, 4.4, big, c)]

    def two(a, b):
        return [(t, 1.7, 3.9, 2.7, a), (t, 1.7, 10.2, 2.7, b)]

    def word(s, y=3.6):
        return [(t, 1.1, y, S, s)]

    def arr(w, x=3.4, y=1.2, s=5.0):
        return [("a", x, y, s, w)]

    nums = "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 _- +=".split()
    bksp = [("a", 1.2, 1.5, 3.4, "l"), (t, 5.2, 3.9, S, "Backspace")]
    add(0, 0, [*[(1, two(c[0], c[1])) for c in nums], (2, bksp, "m")], row=1)
    tab = [(t, 1.1, 3.8, S, "Tab"), ("fn", 7.6, 1.2, 7.2, tabs)]
    mid = [(1, al(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]"))]
    add(0, u, [(1.5, tab, "m"), *mid, (1.5, two("|", "\\"))], row=2)
    ret = [("a", 1.4, 1.5, 3.6, "l"), (t, 5.8, 3.9, S, "Enter")]
    home = [(1, al(c)) for c in "ASDFGHJKL"] + [(1, two(":", ";")), (1, two('"', "'"))]
    add(0, 2 * u, [(1.75, word("Caps Lock"), "m"), *home, (2.25, ret, "m")], row=3)
    shift = [("fn", 1.1, 1.0, 3.8, hollow), (t, 5.4, 3.9, S, "Shift")]
    low = [(1, al(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, shift, "m"), *low, (2.75, shift, "m")], row=3)
    ctl, alt = (1.5, word("Ctrl"), "m"), (1.5, word("Alt"), "m")
    add(0, 4 * u, [ctl, (1, None), alt], row=4)
    keys.append(kb.Key(4 * u, 4 * u, 7 * u, u, [], "a", 4, -0.7))
    add(11 * u, 4 * u, [alt, (1, None), ctl], row=4)
    nav, num = 15.25 * u, 18.5 * u
    add(nav, 0, [(1, word(w), "m") for w in ("Insert", "Home", "Page\nUp")], row=1)
    add(nav, u, [(1, word(w), "m") for w in ("Delete", "End", "Page\nDown")], row=2)
    add(nav + u, 3 * u, [(1, arr("u"), "m")], row=3)
    add(nav, 4 * u, [(1, arr(w), "m") for w in "ldr"], row=4)
    add(num, 0, [(1, word("Num\nLock"), "m"), *[(1, [(t, 3.6, 4.6, 3.2, c)], "m") for c in "/*-"]], row=1)

    def pad(d, w):
        return al(d) + (arr(w, 1.8, 6.6, 4.6) if len(w) == 1 else [(t, 1.4, 10.6, S, w)])

    add(num, u, [(1, pad("7", "Home")), (1, pad("8", "u")), (1, pad("9", "Pg Up"))], row=2)
    add(num, 2 * u, [(1, pad("4", "l")), (1, al("5")), (1, pad("6", "r"))], row=3)
    add(num, 3 * u, [(1, pad("1", "End")), (1, pad("2", "d")), (1, pad("3", "Pg Dn"))], row=3)
    add(num, 4 * u, [(2, pad("0", "Ins")), (1, pad(".", "Del"))], row=4)
    keys.append(kb.Key(num + 3 * u, u, u, 2 * u, [(t, 3.8, 4.8, 3.2, "+")], "m", 2))
    keys.append(kb.Key(num + 3 * u, 3 * u, u, 2 * u, word("Enter"), "m", 3))
    fy = -2 * u
    add(0, fy, [(1, word("Esc"), "m")], row=0)
    for k, x in enumerate((1.95, 6.37, 10.8)):
        add(x * u, fy, [(1, word(f"F{4 * k + i}", 4.2)) for i in range(1, 5)], row=0)
    add(nav, fy, [(1, word(w), "m") for w in ("Print\nScreen", "Scroll\nLock", "Pause")], row=0)
    return keys
