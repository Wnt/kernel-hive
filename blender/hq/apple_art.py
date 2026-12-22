"""Apple printed matter: rainbow badge, Macintosh plate, rating plate, port icons, M0110 legends.

Badge and wordmark outlines TRACED from Commons "Macintosh 128K - Badge direct
(3655727515).jpg" by Marcin Wichary; units are a thousandth of the badge's height.
"""

import art
import keyboard as kb

INK = (52, 50, 46)
SHADE = (96, 90, 72)  # moulded-in icons read as a slightly darker line
STRIPES = ((362, "#3da648"), (487, "#f3b62c"), (590, "#ef7a25"), (712, "#dc4640"), (815, "#813a95"), (1000, "#0b86c9"))
BODY = ((524, 303), (580, 292), (640, 266), (715, 258), (785, 284), (828, 320), (778, 375), (752, 450), (757, 530),
        (795, 610), (858, 662), (838, 755), (785, 850), (735, 898), (670, 920), (605, 912), (545, 889), (486, 888),
        (420, 915), (350, 920), (285, 890), (235, 825), (180, 715), (146, 620), (133, 520), (145, 425), (185, 345),
        (250, 288), (330, 264), (420, 264), (480, 290))  # fmt: skip
LEAF = ((524, 288), (514, 165), (535, 170), (595, 105), (678, 66), (684, 112), (664, 180), (612, 250), (565, 280))
WORD = (
    ((3125, 808), (3095, 802), (3086, 792), (3086, 778), (3115, 752), (3122, 720), (3122, 453), (3113, 428), (3097,
     412), (3076, 404), (3036, 404), (3008, 416), (2984, 443), (2974, 475), (2974, 731), (2978, 744), (3007, 775),
     (3007, 790), (2998, 800), (2987, 802), (2879, 802), (2867, 798), (2859, 788), (2863, 771), (2891, 750), (2895,
     737), (2901, 536), (2904, 345), (2899, 280), (2893, 250), (2870, 229), (2868, 218), (2875, 207), (2945, 168),
     (2956, 168), (2963, 176), (2971, 199), (2974, 373), (2983, 380), (3055, 351), (3117, 353), (3148, 365), (3163,
     378), (3181, 398), (3194, 430), (3200, 479), (3200, 739), (3211, 763), (3230, 773), (3234, 788), (3225, 800),
     (3208, 804), (3142, 802)),
    ((343, 821), (297, 819), (283, 807), (287, 786), (310, 771), (323, 750), (332, 602), (340, 288), (336, 261),
     (306, 233), (306, 216), (326, 204), (405, 204), (424, 213), (440, 231), (503, 445), (537, 593), (549, 613),
     (556, 606), (579, 534), (613, 390), (666, 225), (693, 204), (765, 204), (799, 213), (800, 225), (773, 238),
     (757, 256), (755, 337), (772, 739), (781, 763), (815, 790), (815, 805), (805, 815), (720, 812), (701, 817),
     (672, 815), (660, 803), (662, 788), (692, 765), (698, 706), (694, 532), (683, 449), (681, 381), (672, 363),
     (662, 377), (615, 581), (590, 659), (560, 784), (554, 799), (540, 808), (522, 799), (514, 782), (404, 400),
     (392, 382), (385, 390), (380, 748), (387, 763), (423, 792), (423, 805), (403, 817)),
    ((1559, 319), (1536, 315), (1518, 290), (1518, 271), (1526, 252), (1555, 236), (1578, 243), (1594, 263), (1592,
     297), (1578, 312)),
    ((2167, 810), (2125, 804), (2099, 780), (2092, 767), (2088, 746), (2090, 468), (2084, 422), (2062, 392), (2067,
     373), (2086, 352), (2088, 339), (2115, 303), (2113, 299), (2131, 268), (2142, 268), (2151, 282), (2149, 301),
     (2156, 309), (2162, 364), (2169, 372), (2210, 368), (2228, 377), (2218, 399), (2174, 408), (2156, 419), (2154,
     578), (2147, 600), (2154, 608), (2158, 720), (2182, 747), (2203, 734), (2225, 707), (2231, 707), (2240, 718),
     (2240, 742), (2224, 771), (2193, 798)),
    ((2712, 810), (2665, 806), (2626, 786), (2613, 729), (2613, 693), (2620, 672), (2633, 666), (2649, 686), (2675,
     739), (2697, 762), (2720, 770), (2752, 768), (2783, 744), (2796, 712), (2796, 686), (2783, 657), (2744, 618),
     (2674, 567), (2632, 530), (2613, 500), (2609, 470), (2630, 407), (2663, 372), (2703, 355), (2748, 349), (2773,
     351), (2811, 363), (2827, 379), (2838, 428), (2834, 462), (2820, 471), (2816, 469), (2802, 456), (2789, 426),
     (2769, 401), (2746, 389), (2720, 387), (2699, 397), (2681, 417), (2677, 453), (2688, 477), (2714, 503), (2805,
     571), (2834, 602), (2857, 653), (2861, 691), (2844, 750), (2818, 779), (2769, 802)),
    ((2036, 806), (1934, 806), (1921, 797), (1921, 782), (1946, 754), (1954, 718), (1959, 659), (1957, 481), (1940,
     430), (1913, 408), (1886, 399), (1858, 399), (1824, 418), (1802, 445), (1787, 492), (1785, 636), (1789, 722),
     (1796, 752), (1806, 769), (1829, 786), (1829, 792), (1807, 806), (1794, 802), (1706, 806), (1690, 797), (1692,
     782), (1717, 758), (1715, 752), (1724, 733), (1726, 496), (1715, 451), (1698, 432), (1696, 422), (1700, 409),
     (1716, 395), (1742, 385), (1756, 368), (1778, 368), (1801, 399), (1811, 389), (1828, 385), (1854, 368), (1862,
     370), (1875, 357), (1900, 355), (1962, 368), (1990, 390), (2014, 443), (2018, 727), (2029, 761), (2054, 790),
     (2051, 800)),
    ((2432, 812), (2383, 808), (2347, 793), (2289, 739), (2274, 718), (2264, 689), (2253, 574), (2270, 481), (2293,
     430), (2315, 403), (2360, 368), (2381, 365), (2390, 357), (2417, 365), (2426, 357), (2443, 355), (2448, 358),
     (2440, 367), (2447, 374), (2453, 368), (2475, 365), (2504, 380), (2533, 407), (2552, 434), (2571, 470), (2584,
     511), (2588, 593), (2582, 663), (2560, 714), (2535, 754), (2519, 772), (2483, 798)),
    ((936, 821), (888, 817), (849, 788), (838, 761), (842, 712), (865, 667), (898, 632), (1029, 530), (1041, 487),
     (1041, 453), (1033, 417), (1019, 399), (998, 393), (962, 401), (940, 424), (914, 487), (897, 513), (877, 526),
     (860, 529), (849, 517), (846, 487), (870, 441), (924, 391), (998, 359), (1049, 359), (1086, 381), (1101, 419),
     (1107, 739), (1123, 753), (1159, 726), (1166, 735), (1166, 758), (1143, 797), (1108, 817), (1081, 817), (1066,
     810), (1030, 770), (979, 806)),
    ((1350, 819), (1318, 819), (1280, 806), (1236, 769), (1211, 733), (1198, 699), (1190, 640), (1190, 574), (1207,
     496), (1230, 447), (1247, 424), (1275, 395), (1309, 378), (1356, 361), (1396, 359), (1419, 368), (1444, 392),
     (1450, 430), (1444, 464), (1439, 469), (1424, 467), (1399, 422), (1381, 404), (1367, 395), (1331, 391), (1293,
     426), (1270, 481), (1262, 528), (1260, 585), (1272, 665), (1300, 731), (1318, 751), (1345, 766), (1373, 764),
     (1412, 735), (1440, 699), (1443, 681), (1453, 679), (1461, 691), (1454, 735), (1421, 786), (1377, 812)),
    ((1621, 808), (1513, 808), (1501, 799), (1501, 786), (1524, 763), (1529, 752), (1537, 650), (1535, 489), (1526,
     456), (1505, 430), (1503, 413), (1517, 399), (1578, 368), (1592, 373), (1596, 394), (1599, 729), (1615, 769),
     (1637, 786), (1637, 797)),
    ((2429, 780), (2462, 766), (2478, 748), (2490, 720), (2510, 642), (2514, 564), (2505, 496), (2482, 428), (2451,
     395), (2428, 385), (2409, 385), (2379, 397), (2353, 430), (2334, 487), (2325, 585), (2336, 674), (2357, 737),
     (2377, 762), (2403, 779)),
    ((957, 765), (985, 753), (1016, 722), (1031, 697), (1037, 638), (1033, 602), (1023, 588), (975, 615), (935,
     659), (925, 682), (918, 714), (923, 742), (939, 762)),
)  # fmt: skip

COUNTERS = (10, 11)  # the bowls of o and a


def smooth(pts, sharp=(), per=8):
    """Closed Catmull-Rom through pts; indices in `sharp` stay corners."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b, c, d = (pts[(i + k) % n] for k in (-1, 0, 1, 2))
        a = b if i in sharp else a
        d = c if (i + 1) % n in sharp else d
        for s in range(per):
            t = s / per
            out.append(tuple(
                0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s_) * t * t + (3 * q - p - 3 * r + s_) * t**3)
                for p, q, r, s_ in zip(a, b, c, d, strict=True)
            ))  # fmt: skip
    return out


def apple_mask(n):
    ss = 4
    im = art.Image.new("L", (n * ss, n * ss), 0)
    d = art.ImageDraw.Draw(im)
    k = n * ss / 1000
    for pts in (smooth(BODY, (0, 5, 10)), smooth(LEAF, (0, 4))):
        d.polygon([(x * k, y * k) for x, y in pts], fill=255)
    return im.resize((n, n), art.Image.LANCZOS)


def rainbow(n, ground=None):
    im = art.Image.new("RGB", (n, n), "#ffffff")
    d = art.ImageDraw.Draw(im)
    y = 0
    for y1, col in STRIPES:
        d.rectangle((0, y, n, y1 * n / 1000), fill=col)
        y = y1 * n / 1000
    out = art.Image.new("RGBA", (n, n), ground or (128, 128, 110, 0))
    out.paste(im, (0, 0), apple_mask(n))
    return out


def apple_line(n, ink, ground=0):
    """Moulded apple in its square: soft shade below, light above."""
    from PIL import ImageChops, ImageFilter

    m = apple_mask(n)
    e = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(5)), m.filter(ImageFilter.MinFilter(5)))
    a = e.point(lambda v: v * 6 // 10)
    im = art.Image.new("RGBA", (n, n), (*ink, 0))
    im.putalpha(a)
    return im


def rim(im):
    """Round the corners and draw the worn silver edge of the two badges."""
    im = im.convert("RGBA")
    n = im.height
    box, rad = (0, 0, im.width - 1, n - 1), n // 9
    m = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(m).rounded_rectangle(box, rad, fill=255)
    art.ImageDraw.Draw(im).rounded_rectangle(box, rad, outline=(190, 185, 176, 255), width=n // 36)
    im.putalpha(m)
    return im


def plate(h=200):
    """Grey rear plate with the raised silver wordmark."""
    k = h / 1000
    ss = 3
    w = round(3300 * k)
    im = art.Image.new("RGB", (w * ss, h * ss), (150, 143, 134))
    m = art.Image.new("L", im.size, 0)
    d = art.ImageDraw.Draw(m)
    for i, pts in enumerate(WORD):
        d.polygon([((x - 95) * k * ss, y * k * ss) for x, y in pts], fill=0 if i in COUNTERS else 255)
    sh = art.Image.new("L", im.size, 0)
    sh.paste(m, (ss * 2, ss * 2))
    im.paste((96, 88, 82), (0, 0), sh)
    im.paste((232, 229, 226), (0, 0), m)
    return rim(im.resize((w, h), art.Image.LANCZOS))


def rating(k=8):
    """Rating plate of a US machine, 78 x 82 mm. Set from a seller photo of an M0001; no serial."""
    im = art.Image.new("RGBA", (78 * k, 82 * k), (208, 200, 172, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle(
        (2, 2, 78 * k - 3, 82 * k - 3), radius=3 * k, fill=(208, 200, 172), outline=(166, 158, 134), width=2
    )

    def put(x, y, s, px=2.0, spec="Nimbus Sans:bold", anchor="ls"):
        d.text((x * k, y * k), s, font=art.font(spec, px * k * 1.36), fill=INK, anchor=anchor)

    for i, s in enumerate(("Apple Computer, Inc.", "Cupertino, California 95014", "Made in U.S.A.")):
        put(18, 6 + 3.1 * i, s)
    put(54, 6, "Model Number:")
    put(54, 9.6, "M0001", 2.5)
    d.rectangle((18 * k, 15 * k, 58 * k, 19.4 * k), outline=INK, width=2)
    put(20, 18.3, "FCC ID: BCG9GRM0001", 2.2)
    rows = ("Certified to comply with Class B limits, Part", "15 of FCC Rules. See instructions if inter-",
            "ference to radio reception is suspected.", "", "This product complies with DHHS Rules 21",
            "CFR Subchapter J applicable at date of", "manufacture.")  # fmt: skip
    for i, s in enumerate(rows):
        put(18, 24.5 + 2.9 * i, s, 1.75)
    d.ellipse((18 * k, 45 * k, 24 * k, 51 * k), outline=INK, width=3)
    put(21, 49.2, "UL", 2.0, anchor="ms")
    put(26, 47.5, "Listed", 1.7)
    put(26, 50.3, "Office Equip.", 1.7)
    put(26, 53.1, "126Z", 1.7)
    put(4, 60.2, "Warning", 1.9)
    d.ellipse((50 * k, 45 * k, 56 * k, 51 * k), outline=INK, width=3)
    put(53, 49.0, "SA", 2.0, anchor="ms")
    d.rectangle((4 * k, 54 * k, 16 * k, 57.6 * k), fill=INK)
    d.text((10 * k, 56.7 * k), "CAUTION", font=art.font("Nimbus Sans:bold", 2.3 * k), fill=(203, 197, 176), anchor="ms")
    for x in (7, 13):
        d.polygon([((x - 2) * k, 66 * k), ((x + 2) * k, 66 * k), (x * k, 62.4 * k)], fill=INK)
    for i, s in enumerate(("To prevent electrical shock, do not", "remove cover. No user serviceable",
                           "parts inside. Refer servicing to", "qualified service personnel.")):  # fmt: skip
        put(18, 56.6 + 2.9 * i, s, 1.8)
    for i, s in enumerate(("Apple and the Apple", "logo are registered", "trademarks of", "Apple Computer, Inc.")):
        put(18, 70.2 + 2.7 * i, s, 1.7)
    for i, s in enumerate(("120 VAC", "50-60 Hz", "1 Amp", "60 W")):
        put(54, 70.2 + 2.7 * i, s, 1.9)
    return im


def icon(kind, px=96):
    """Moulded pictograms in their rounded frames."""
    n = px * 3
    im = art.Image.new("RGBA", (n, n), (*SHADE, 0))
    d = art.ImageDraw.Draw(im)
    f, w = (*SHADE, 165), n // 26

    def ln(*p, **kw):
        d.line([(x * n, y * n) for x, y in p], fill=f, width=w, joint="curve", **kw)

    def bx(a, b, c, e, r=0.03):
        d.rounded_rectangle((a * n, b * n, c * n, e * n), radius=r * n, outline=f, width=w)

    if kind not in ("ac", "warn"):
        bx(0.03, 0.03, 0.97, 0.97, 0.1)
    if kind == "mouse":
        bx(0.34, 0.36, 0.66, 0.84)
        bx(0.42, 0.42, 0.58, 0.54)
        ln((0.5, 0.36), (0.5, 0.24), (0.7, 0.18))
    elif kind == "disk":
        bx(0.16, 0.3, 0.84, 0.72)
        bx(0.5, 0.42, 0.74, 0.54)
        ln((0.24, 0.48), (0.5, 0.48))
    elif kind == "print":
        bx(0.18, 0.5, 0.82, 0.78)
        ln((0.32, 0.5), (0.32, 0.2), (0.6, 0.2), (0.6, 0.5))
        ln((0.6, 0.3), (0.72, 0.38), (0.72, 0.5))
    elif kind == "phone":
        ln((0.22, 0.3), (0.3, 0.6), (0.52, 0.8), (0.8, 0.8))
        ln((0.22, 0.3), (0.36, 0.24), (0.42, 0.42), (0.36, 0.5), (0.52, 0.66), (0.62, 0.6), (0.8, 0.68), (0.8, 0.8))
        ln((0.5, 0.42), (0.6, 0.36), (0.62, 0.44), (0.8, 0.24))
    elif kind == "note":
        d.ellipse((0.26 * n, 0.6 * n, 0.5 * n, 0.8 * n), outline=f, width=w)
        ln((0.49, 0.7), (0.49, 0.2), (0.7, 0.34), (0.68, 0.5))
    elif kind == "sun":
        d.ellipse((0.32 * n, 0.32 * n, 0.68 * n, 0.68 * n), outline=f, width=w)
        for a, b in ((0.5, 0.14), (0.5, 0.78), (0.14, 0.5), (0.78, 0.5)):
            ln((a, b), (a + (0.08 if b == 0.5 else 0), b + (0 if b == 0.5 else 0.08)))
        for a, b in ((0.22, 0.22), (0.72, 0.72), (0.22, 0.78), (0.72, 0.28)):
            ln((a, b), (a + 0.06, b + (0.06 if a == b else -0.06)))
    elif kind == "lock":
        for q in (0, 0.2):
            bx(0.2 + q, 0.52 - q, 0.5 + q, 0.7 - q, 0.09)
    elif kind == "ac":
        ln(*[(0.1 + 0.8 * i / 24, 0.5 - 0.16 * __import__("math").sin(i / 24 * 6.283)) for i in range(25)])
    elif kind == "warn":
        ln((0.5, 0.15), (0.9, 0.85), (0.1, 0.85), (0.5, 0.15), (0.6, 0.32))
        ln((0.5, 0.4), (0.5, 0.65))
    elif kind == "keys":
        bx(0.12, 0.34, 0.88, 0.7)
        for i in range(2):
            ln((0.2, 0.46 + 0.12 * i), (0.8, 0.46 + 0.12 * i))
    return im.resize((px, px), art.Image.LANCZOS)


ICONS = "mouse disk print phone note sun lock ac warn keys".split()


def command(d, x, y, s, ink):
    """The looped square of the command key."""
    w = max(1, round(s * 0.11))
    r, a, b = s * 0.17, s * 0.33, s * 0.67
    for cx, cy in ((a - r, a - r), (b + r, a - r), (a - r, b + r), (b + r, b + r)):
        d.ellipse(
            (x + cx - r - w / 2, y + cy - r - w / 2, x + cx + r + w / 2, y + cy + r + w / 2), outline=ink, width=w
        )
    for q in (a, b):
        d.line((x + q, y + a - r, x + q, y + b + r), fill=ink, width=w)
        d.line((x + a - r, y + q, x + b + r, y + q), fill=ink, width=w)


TOPCUT = (6.4, 6.0)


def m0110_keys():
    """58 keys, 14.5 units wide. Origin: top-left of the ` key."""
    t, u, keys = "t", kb.U, []

    def add(x, y, spec, **kw):
        keys.extend(kb.row(x, y, spec, **kw)[0])

    def al(c):
        return [(t, 2.0, 4.2, 2.75, c)]

    def two(a, b):
        return [(t, 2.2, 4.0, 2.4, a), (t, 2.2, 10.2, 2.4, b)]

    def word(s):
        return [(t, 1.9, 3.7, 1.95, s)]

    nums = "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 \u2014- +=".split()
    add(0, 0, [*[(1, two(c[0], c[1])) for c in nums], (1.5, word("Backspace"))], row=1)
    mid = [(1, al(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]")), (1, two("|", "\\"))]
    add(0, u, [(1.5, word("Tab")), *mid], row=2)
    home = [(1, al(c)) for c in "ASDFGHJKL"] + [(1, two(":", ";")), (1, two('"', "'"))]
    add(0, 2 * u, [(1.75, word("Caps Lock")), *home, (1.75, word("Return"))], row=3)
    low = [(1, al(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, word("Shift")), *low, (2.25, word("Shift"))], row=3)
    cmd = [("fn", 1.9, 1.2, 3.0, command)]
    add(u, 4 * u, [(1, word("Option")), (1.5, cmd)], row=4)
    keys.append(kb.Key(3.5 * u, 4 * u, 7.5 * u, u, [], "a", 4, -0.6))
    add(11 * u, 4 * u, [(1.5, word("Enter")), (1, word("Option"))], row=4)
    return keys


def artwork(a):
    at = art.Atlas(2048, 1024)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("rating", rating())
    put("plate", plate(200))
    put("badge", rim(rainbow(240, (150, 143, 134, 255))))
    put("front", rainbow(240))
    put("apple", apple_line(220, SHADE))
    rock = art.Image.new("RGBA", (40, 136), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(rock)
    d.line((20, 28, 20, 44), fill=INK, width=4)
    d.ellipse((11, 100, 29, 118), outline=INK, width=4)
    put("rock", rock)
    for k in ICONS:
        put("i_" + k, icon(k))
    at.im.save(f"{a}/apple_decals.png")
    out["m0110"] = kb.legends(m0110_keys(), f"{a}/m0110.png", (46, 46, 52), "Nimbus Sans:bold", TOPCUT)
    return out
