"""Labels inside the Deskpro EN SFF, set anew after video frames. Serial numbers, bar codes with numbers and dates of single
machines are left out. Sources: deskproen.sources.md, "Inside".
"""

import math

import art

from machines import deskproen_art as closed
from machines.gateway_labels import HEAVY, SANS, Draft

Image, ImageDraw = art.Image, art.ImageDraw
INK, WHITE, GREEN = (34, 36, 40), (232, 234, 234), (30, 190, 88)


def left(p, x, y, s, mm, ink=INK, spec=SANS, anchor="ls", wide=None):
    """Words from x to the right, on the base line y (millimetres, up); `wide` squeezes them to that length."""
    f = art.font(spec, mm * p.k * 1.37)
    if wide:
        f = art.font(spec, mm * p.k * 1.37 * min(1.0, wide * p.k / p.d.textlength(s, font=f)))
    p.d.text(p.xy(x, y), s, font=f, fill=ink, anchor=anchor)


def logo(p, x, y, w, ink=INK):
    """COMPAQ, its lower left corner at x, y."""
    im = closed.tinted(closed.logo_mask(round(w * p.k)), ink)
    a, b = p.xy(x, y)
    p.im.paste(im, (round(a), round(b - im.height)), im)


def bars(p, x, y, w, h, seed=3, ink=INK):
    """Bar code that says nothing: the same few bars again and again."""
    a = x
    i = 0
    while a < x + w:
        t = (0.3, 0.6, 0.3, 0.9, 0.45)[(i * seed) % 5]
        p.d.rectangle((*p.xy(a, y + h), *p.xy(min(a + t, x + w), y)), fill=ink)
        a += t + (0.4, 0.3, 0.7, 0.35)[(i + seed) % 4]
        i += 1


def disk_label(k=8):
    """Top of the hard disk, 101.6 x 146 mm: cast case, raised rim and the white label between them."""
    w, h = 101.6, 146.0
    p = Draft(0, 0, w, h, k, (166, 158, 142))
    d = p.d
    cover = [(31, 140), (70, 140), (84, 136), (92, 126), (95, 110), (93, 98), (87, 89), (88, 80), (95, 70), (98, 56), (97, 40), (90, 22), (78, 10), (62, 4.5), (50, 3.6), (36, 5), (20, 13), (8, 28), (4, 46), (5, 62), (9, 74), (12, 84), (9, 92), (6, 104), (7, 120), (14, 134)]  # fmt: skip
    ring = art_round(cover)
    for grow, ink in ((2.4, (120, 112, 98)), (1.7, (214, 210, 200)), (0.8, (150, 142, 128)), (0, WHITE)):
        mid = (w / 2, h / 2)
        pts = [(x + (x - mid[0]) * grow / 52, y + (y - mid[1]) * grow / 72) for x, y in ring]
        d.polygon([p.xy(*q) for q in pts], fill=ink)
    for x, y in ((4.4, 141.5), (96.6, 142), (4.6, 86.5), (96.6, 82.4), (9.4, 9), (92, 11.4)):
        p.dot(x, y, 3.4, (142, 136, 122))
        p.dot(x, y, 2.6, (206, 204, 196))
        for i in range(6):
            p.dot(x + 1.0 * math.cos(i * 1.047), y + 1.0 * math.sin(i * 1.047), 0.4, (92, 88, 80))
        p.dot(x, y, 0.9, (92, 88, 80))
    for x, y in ((4.6, 132.4), (80.6, 7.4)):
        p.dot(x, y, 2.4, (24, 24, 25))
    p.dot(13.6, 98.4, 1.4, (150, 142, 128))
    # maker's mark: two interlocked loops
    for cx, s in ((25.0, 1), (28.4, 1)):
        for r, ink in ((2.6, INK), (1.5, WHITE)):
            p.d.ellipse((*p.xy(cx - r * 0.9, 128.4 + r), *p.xy(cx + r * 0.9, 128.4 - r)), fill=ink)
    left(p, 31.4, 126.4, "Seagate", 3.7, spec=HEAVY)
    left(p, 20.8, 120.2, "Barracuda ATA III", 2.5, spec="Nimbus Sans:italic")
    left(p, 20.4, 114.4, "Model ST320414A", 2.0, spec=HEAVY)
    left(p, 20.4, 110.8, "20 Gbytes", 2.0, spec=HEAVY)
    small = ("Caution. Product warranty is void if the top", "cover, or any seal or label is removed, or if the", "drive experiences shock in excess of 350 Gs.", "This drive is manufactured", "by Seagate for OEM distribution.",
             "For product information or", "technical support please", "contact your system OEM.")  # fmt: skip
    for i, s in enumerate(small):
        left(p, 20.4, 107.0 - 2.35 * i, s, 1.1, wide=38 if i < 3 else 34)
    for x, s in ((20.6, "UL"), (28.4, "CSA"), (36, "CE"), (43.4, "C")):
        left(p, x, 85.0, s, 2.3, spec=HEAVY)
    left(p, 20.4, 80.6, "Product of SINGAPORE", 1.2)
    p.rect(48.8, 78.0, 24, 3, None, INK, 2)
    p.words(48.8, 78.0, "+5V        +12V", 1.2, INK)
    # the fish of the name
    fish = [(67, 118), (72, 121.6), (78, 123.6), (81.4, 122.4), (80, 125), (73.4, 128.6), (77, 124.6), (70.6, 121.6)]
    d.polygon([p.xy(*q) for q in fish], fill=INK)
    d.polygon([p.xy(*q) for q in ((72, 129.4), (73.4, 124.4), (78.6, 124.2))], fill=INK)
    left(p, 62.2, 122.8, "BARRACUDA ATA", 0.9, spec="Nimbus Sans:italic")
    d.polygon(
        [p.xy(*q) for q in ((67.4, 114), (76, 115.8), (73.6, 113.4), (80.4, 113.6), (70.6, 110.8), (73.2, 113))],
        fill=INK,
    )
    left(p, 67, 106.8, "ULTRA", 3.4, spec=HEAVY, wide=13)
    p.rect(72, 93.6, 17, 23, (240, 222, 96))
    d.polygon([p.xy(*q) for q in ((64.8, 99.6), (69, 100.6), (69, 92.6), (66.4, 95.6))], fill=INK)
    p.rect(76.6, 92.6, 15.2, 30.4, (246, 246, 244))
    t = Draft(0, 0, 30, 15, k, (246, 246, 244))
    left(t, 1.6, 12.2, "Replace with Compaq spare", 1.0)
    left(t, 1.6, 10.2, "20 GB UATA 100/7200 RPM, QUIET", 1.1, wide=27)
    left(t, 1.6, 8.2, "[180476-001]", 1.2)
    bars(t, 2.0, 1.8, 26, 5)
    q = t.im.rotate(90, expand=True)
    a, b = p.xy(69.1, 107.4)
    p.im.paste(q, (round(a), round(b)))
    p.rect(51.4, 70, 54, 8, None, INK, 2)
    left(p, 26.6, 71.6, "DRIVE PARAMETERS", 1.2)
    left(p, 27, 69.2, "(CHS) 16,383 Cylinders 16 Heads 63 Sectors", 1.15)
    left(p, 40, 66.9, "39,102,336 Addressable Sectors", 1.15)
    bars(p, 30, 60, 34, 4.6)
    left(p, 30, 54, "CPN: 216610-001", 1.4)
    for i, (s, v) in enumerate(
        (
            ("Model Number:", "ST320414A"),
            ("Part Number:", "9R3004-031"),
            ("Firmware Number:", "3.25"),
            ("Configuration Level:", "ADD-03"),
        )
    ):
        left(p, 30, 47.4 - 6.4 * i, s, 1.2)
        left(p, 31.6, 45.2 - 6.4 * i, v, 1.3)
        bars(p, 51, 45.2 - 6.4 * i, (24, 25, 13, 16)[i], 2.2, i + 2)
    return p.im


def art_round(pts, n=6):
    """Closed smooth curve through the points."""
    out = []
    for i in range(len(pts)):
        a, b, c, e = (pts[(i + j) % len(pts)] for j in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(
                tuple(
                    b[m]
                    + (c[m] - a[m]) * 0.5 * t
                    + (2 * a[m] - 5 * b[m] + 4 * c[m] - e[m]) * 0.5 * t * t
                    + (3 * b[m] - a[m] - 3 * c[m] + e[m]) * 0.5 * t**3
                    for m in (0, 1)
                )
            )
    return out


def turned(p, im, x, y, deg):
    im = im.rotate(deg, expand=True, resample=Image.BICUBIC)
    a, b = p.xy(x, y)
    p.im.paste(im, (round(a - im.width / 2), round(b - im.height / 2)), im if im.mode == "RGBA" else None)


def arrow(p, pts, w=2.6):
    """Green arrow through points, its head at the last."""
    d = p.d
    d.line([p.xy(*q) for q in pts], fill=GREEN, width=round(w * p.k), joint="curve")
    (x0, y0), (x1, y1) = pts[-2:]
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    d.polygon(
        [
            p.xy(x1 + ux * w * 1.5, y1 + uy * w * 1.5),
            p.xy(x1 - uy * w * 1.2, y1 + ux * w * 1.2),
            p.xy(x1 + uy * w * 1.2, y1 - ux * w * 1.2),
        ],
        fill=GREEN,
    )


def outline(p, pts, width=2, fill=(240, 241, 241)):
    q = [p.xy(*v) for v in pts]
    p.d.polygon(q, fill=fill)
    p.d.line([*q, q[0]], fill=INK, width=width, joint="curve")


def supply_label(k=10):
    """Opening instructions on top of the power supply, 68 x 116 mm. Drawn lying, 116 wide, as the frame shows it, then turned."""
    p = Draft(0, 0, 116, 68, k, (238, 240, 240))
    d = p.d
    p.rect(9.3, 51.2, 13.4, 28.6, (250, 228, 62))
    for y, s in ((57, "!"), (44.6, "z")):
        d.line(
            [p.xy(*q) for q in ((4.4, y + 5.4), (4.4, y - 5.4), (14, y), (4.4, y + 5.4), (4.4, y - 5.4))],
            fill=INK,
            width=round(0.7 * k),
            joint="curve",
        )
        if s == "!":
            p.rect(8.4, y, 4.4, 1.0, INK)
            p.dot(11.6, y, 0.7, INK)
        else:
            d.line(
                [p.xy(*q) for q in ((5.6, y + 0.8), (8.6, y - 0.6), (8.2, y + 1.2), (11.4, y - 0.4))],
                fill=INK,
                width=round(0.7 * k),
            )
    d.line([p.xy(65.4, 47.6), p.xy(65.4, 5.6)], fill=INK, width=round(0.7 * k))
    x, y = 66.6, 57.4  # no tools
    d.ellipse((*p.xy(x - 6.4, y + 6.4), *p.xy(x + 6.4, y - 6.4)), outline=INK, width=round(0.6 * k))
    d.line([p.xy(x - 5.4, y + 4), p.xy(x + 1, y - 0.6)], fill=INK, width=round(0.5 * k))
    d.line([p.xy(x + 1, y - 0.6), p.xy(x + 4.6, y - 3)], fill=INK, width=round(1.7 * k))
    d.line([p.xy(x - 4.6, y - 4.4), p.xy(x + 4.4, y + 4.6)], fill=INK, width=round(0.8 * k))
    # machine with the power supply and the drives swung up
    outline(p, ((30, 58), (39, 66), (57, 62), (59.6, 54), (56, 44), (46, 42), (43, 56)))
    outline(p, ((38.4, 56), (38.4, 66), (52, 63), (52, 53)))
    for a, b in ((42, 61), (45, 60.4), (42, 58), (45, 57.4), (55, 52), (50, 50)):
        d.ellipse((*p.xy(a - 0.7, b + 0.7), *p.xy(a + 0.7, b - 0.7)), outline=INK, width=2)
    outline(p, ((29, 39), (33, 47.6), (43, 49), (46.4, 45), (45, 37), (33, 35.6)))
    for i in range(3):
        for j in range(3):
            q = (35 + 3 * i, 38.6 + 2.4 * j - 0.2 * i)
            d.rectangle((*p.xy(q[0], q[1] + 1.4), *p.xy(q[0] + 2, q[1])), outline=INK, width=2)
    outline(p, ((31, 34), (34, 22), (39, 16.4), (49, 30), (50, 38), (46, 38)), fill=(248, 249, 249))
    outline(p, ((37, 18), (49, 38.6), (50, 32), (39.4, 15.4)))
    outline(p, ((53, 26), (55, 27), (56, 21), (62, 27), (63.4, 26), (62, 15), (57, 11), (54.6, 13)))
    d.line([p.xy(37, 17), p.xy(27, 8)], fill=INK, width=round(1.5 * k))
    for a, b in ((14.4, 21.4), (26.8, 9)):
        r = 10.6 if a < 20 else 2.4
        d.ellipse((*p.xy(a - r, b + r), *p.xy(a + r, b - r)), outline=INK, width=round(0.5 * k))
    outline(p, ((8.6, 18), (12, 25.6), (18, 23), (21, 27), (24, 23), (17, 13.6)))
    # hood lifted off, close view
    for q in (
        ((72, 54), (72, 40), (84, 16)),
        ((77, 54), (81, 40), (88, 26)),
        ((97, 40), (92, 52)),
        ((71, 32), (74, 14), (86, 12)),
        ((88, 22), (86, 12)),
    ):
        d.line([p.xy(*v) for v in q], fill=INK, width=2)
    for y in (45, 37):
        outline(p, ((70, y + 2), (77, y + 2), (77, y - 2), (70, y - 2)))
        outline(p, ((71.8, y + 1), (75.2, y + 1), (75.2, y - 1), (71.8, y - 1)))
    outline(p, ((100, 42), (103, 44.6), (107, 36), (107, 24), (103, 18), (99, 17), (97, 32)))
    d.line([p.xy(101, 40), p.xy(102, 20)], fill=INK, width=round(0.9 * k))
    outline(p, ((84, 44), (87, 40), (89, 30), (92, 28), (91, 40), (86, 46)))
    arrow(p, ((38, 45), (35.6, 48), (37, 51)))
    arrow(p, ((52, 39), (56, 39.6), (58.4, 42)))
    arrow(p, ((31.4, 25), (31.4, 20), (36, 20)), 1.4)
    arrow(p, ((46, 20), (50.6, 20)), 1.4)
    arrow(p, ((11.6, 28), (14, 23)))
    arrow(p, ((31, 11), (35, 9), (34, 6)))
    arrow(p, ((83, 34), (85.4, 41)), 1.8)
    arrow(p, ((89, 26), (94, 26)), 1.8)
    for x, y, s in (
        (29.6, 53, "2"),
        (61, 40.4, "3"),
        (28, 29, "5"),
        (51.4, 17, "1"),
        (7.4, 21, "4a"),
        (38, 10, "4b"),
        (79, 29, "1"),
        (92.6, 18, "2"),
    ):
        turned(p, art.text(s, "Nimbus Sans:italic", 4.4 * k * 1.37, INK, 1), x, y, -90)
    lg = Draft(0, 0, 21, 4, k, (238, 240, 240))
    logo(lg, 0.4, 0.4, 20)
    turned(p, lg.im, 106.6, 56, -90)
    turned(p, art.text("314196-001", SANS, 0.9 * k * 1.37, INK, 1), 106.4, 14, -90)
    return p.im.rotate(90, expand=True)


def supply_side(k=10):
    """Rating plate on the outer side of the power supply, 100 x 40 mm. Words that no frame shows clearly are thin lines."""
    p = Draft(0, 0, 100, 40, k, (238, 240, 240))
    grey = (120, 124, 128)
    logo(p, 11, 34.6, 22)
    p.words(20, 32.6, "Product of China", 1.2, INK)
    p.words(20, 30.6, "Series PDP-115", 1.2, INK)
    for x in (8, 17):
        left(p, x, 26, "UR", 2.6, spec="Nimbus Sans:bold:italic")
    p.d.ellipse((*p.xy(26.4, 29), *p.xy(30, 25.4)), outline=INK, width=3)
    p.rect(36, 27.2, 8.4, 2.8, None, INK, 2)
    p.d.line([p.xy(5, 24.4), p.xy(41, 24.4)], fill=INK, width=2)

    def grey_line(x, y, w):
        p.d.line([p.xy(x, y), p.xy(x + w, y)], fill=grey, width=round(0.34 * k))

    for i, (x, w) in enumerate(((14, 16), (12, 20), (14, 14), (10, 24), (13, 16), (8, 30), (8, 28), (8, 32), (10, 24))):
        grey_line(x, 22 - 2 * i, w)
    for i, (x, w) in enumerate(((70, 20), (70, 17), (70, 19))):
        grey_line(x, 37.6 - 1.9 * i, w)
    p.rect(69.5, 16.2, 55, 28, None, INK, 3)
    areas = ("HAZARDOUS AREA", "ZONE DANGEREUSE", "", "ZONA PERICOLOSA", "AREA PELIGROSA", "")
    for i, s in enumerate(areas):
        y = 25.6 - 4.4 * i
        p.d.polygon([p.xy(*q) for q in ((43.6, y - 0.4), (47, y - 0.4), (45.3, y + 2.6))], outline=INK, width=2)
        for j, w in enumerate((22, 26, 24)):
            grey_line(49, y + 1.8 - 1.3 * j, w - 3 * (i % 2))
        if s:
            left(p, 95.6, y + 0.6, s, 1.1, anchor="rs")
    p.d.polygon([p.xy(*q) for q in ((64, 26.6), (69, 26.6), (66.5, 30))], outline=INK, width=2)
    return p.im


def cd_label(k=8):
    """Label on the lid of the CD-ROM drive, 97.6 x 76.6 mm, after frame gq_pBDOTGX0 04m30s. The bar code number and the month of
    that one drive are left out; the Korean approval text, unreadable there, stands as thin lines."""
    p = Draft(0, 0, 97.6, 76.6, k, (236, 238, 238))
    at = lambda x, y: ((x - 243) * 0.1446, (728 - y) * 0.1446)  # noqa: E731  pixels of the squared-up frame

    def put(x, y, s, mm, spec=SANS, wide=None):
        left(p, *at(x, y), s, mm, spec=spec, wide=wide and wide * 0.1446)

    def rule(x0, x1, y):
        p.d.line([p.xy(*at(x0, y)), p.xy(*at(x1, y))], fill=INK, width=2)

    def ring(x, y, r, width=4):
        (a, b), r = at(x, y), r * 0.1446
        p.d.ellipse((*p.xy(a - r, b + r), *p.xy(a + r, b - r)), outline=INK, width=width)

    bars(p, *at(334, 284), 41.6, 7.2)
    put(334, 334, "COMPAQ PART NO 217393-670", 1.9, wide=243)
    for i, t in enumerate(("CED-8120B(M21)", "OPAL", "STYLE 2")):
        put(672, 250 + 27 * i, t, 2.6, wide=204 if not i else None)
    for y, x1 in ((380, 400), (480, 678), (524, 564), (630, 590)):
        rule(250, x1, y)
    p.dot(*at(269, 400), 1.9, INK)
    put(290, 408, "LG", 2.6, HEAVY)
    put(264, 430, "5V", 1.7)
    put(318, 430, "1.4A", 1.7)
    put(256, 448, "12V", 1.7)
    put(318, 448, "0.6A", 1.7)
    for y in (424, 442):
        rule(290, 312, y - 2)
        rule(290, 312, y + 2)
    x, y = at(543, 430)
    p.rect(x, y, 39, 14.2, None, INK, 2)
    a, b = at(448, 430)
    p.d.ellipse((*p.xy(a - 4.8, b + 2.8), *p.xy(a + 4.8, b - 2.8)), outline=INK, width=4)
    put(430, 436, "MIC", 1.9, HEAVY)
    for i, n in enumerate((170, 150, 140, 125, 145)):
        rule(494, 494 + n, 388 + 21 * i)
    put(252, 520, "FC", 5.6, HEAVY)
    for i, t in enumerate(("Tested To Comply", "With FCC Standards", "FOR HOME OR OFFICE USE")):
        put(322, 490 + 14 * i, t, 1.35)
    ring(266, 548, 13)
    put(261, 554, "S", 1.6, HEAVY)
    ring(314, 547, 13)
    put(345, 555, "TUV", 3.0, HEAVY)
    x, y = at(386, 547)
    p.rect(x, y, 12.2, 5.2, None, INK, 2)
    ring(468, 551, 19, 6)
    put(454, 557, "SA", 2.2, HEAVY)
    put(504, 568, "CE", 5.4, HEAVY)
    ring(643, 536, 32, 7)
    put(627, 545, "UL", 3.6, HEAVY)
    put(609, 590, "LISTED", 2.4, HEAVY, 68)
    x, y = at(326, 606)
    p.rect(x, y, 20, 5, None, INK, 2)
    ring(424, 599, 12)
    small = (
        "This Class B digital apparatus meets all requirements of the Canadian",
        "Interference-Causing Equipment Regulations.",
        "PRODUCT COMPLIES WITH DHHS RULES 21 CFR, SUBCHAPTER J IN EFFECT AT",
        "DATE OF MANUFACTURE.",
    )
    for y, t in zip((640, 651, 675, 686), small, strict=True):
        put(252, y, t, 1.05, wide=336)
    put(252, 712, "LG Electronics Inc.", 1.1)
    put(514, 710, "MADE IN KOREA", 1.1)
    x, y = at(802, 496)
    p.rect(x, y, 33.4, 34.4, (238, 220, 84))
    panels = (
        (441, ("CLASS 1 LASER", "PRODUCT TO IEC 825", "LASER KLASSE 1", "PRODUKT NACH IEC 825")),
        (557, ("CAUTION - INVISIBLE LASER RADIATION WHEN", "OPEN. AVOID EXPOSURE TO BEAM", "", "")),
    )
    for y, words in panels:
        p.rect(*at(802, y), 31.8, 15.6, (44, 42, 34))
        p.rect(*at(802, y), 27.2, 10.6, (238, 220, 84))
        rule(712, 892, y)
        for i, t in enumerate(words):
            if t:
                put(
                    738 if y < 500 else 716, y - 18 + 12 * i + (8 if i > 1 else 0), t, 1.25, wide=min(170, 9.2 * len(t))
                )
            else:
                rule(730, 880, y - 20 + 12 * i + 8)
    for i, (t, v) in enumerate((("F/W:", "1.09"), ("H/W:", "D"), ("MECHA:", "C"))):
        put(684, 660 + 23.5 * i, t, 2.3)
        put(824, 660 + 23.5 * i, v, 2.3)
    return p.im


def spare_label(k=8):
    """Small sticker near the front of the same lid."""
    p = Draft(0, 0, 26, 17, k, (238, 239, 238))
    left(p, 13, 13.8, "REPLACE WITH", 1.5, anchor="ms")
    left(p, 13, 11.8, "COMPAQ SPARE", 1.5, anchor="ms")
    left(p, 13, 9.0, "217824-001", 1.9, anchor="ms")
    bars(p, 5, 1.6, 16, 5.8)
    return p.im


MAP = [  # the board as the label shows it: left, top, right, bottom in pixels of the frame, squared up to 100 x 124 mm
    (13.2, 20.2, 43.8, 21.6), (13.2, 22.2, 43.8, 23.6), (13.2, 24.4, 43.8, 25.8), (41.4, 17.6, 43.2, 18.6), (57.8, 18.4, 79.6, 20.6), (14.6, 28.6, 16.4, 29.8), (16.4, 32.4, 30.2, 46.0), (20.8, 35.2, 27.4, 41.2),
    (34.0, 29.4, 42.0, 36.6), (52.2, 28.2, 57.0, 30.8), (52.2, 35.8, 57.0, 38.2), (59.0, 24.0, 71.8, 35.6), (74.4, 24.4, 79.2, 26.8), (74.4, 28.2, 79.2, 30.6), (74.4, 32.2, 79.2, 34.6), (74.4, 35.6, 79.2, 38.0),
    (58.6, 37.2, 61.0, 42.4), (62.6, 37.2, 65.0, 42.4), (66.2, 37.2, 68.6, 42.4), (70.0, 37.2, 72.4, 42.4), (67.0, 43.0, 68.4, 43.6), (75.4, 43.0, 79.8, 45.2), (49.4, 47.0, 55.8, 53.4), (66.2, 54.8, 70.4, 58.2),
    (75.0, 55.6, 79.2, 58.2), (73.0, 60.4, 75.6, 62.4), (23.4, 53.6, 25.4, 65.2), (39.6, 53.0, 41.2, 56.4), (26.4, 63.0, 38.8, 65.0), (39.4, 62.8, 51.4, 65.0), (52.0, 61.6, 57.2, 64.2), (57.8, 62.4, 59.4, 64.2),
    (16.2, 62.2, 19.0, 64.4), (10.6, 51.4, 13.2, 53.8), (10.6, 55.0, 13.2, 57.4), (84.6, 19.6, 87.6, 22.4), (84.6, 23.2, 87.6, 26.0), (84.0, 26.8, 87.6, 33.0), (83.6, 33.6, 87.6, 36.8), (84.6, 37.4, 87.6, 43.0),
    (82.0, 43.6, 87.6, 46.8), (84.6, 47.4, 87.6, 58.4), (84.8, 59.4, 87.6, 61.2), (84.8, 61.8, 87.6, 63.6),
]  # fmt: skip
TAGS = [("DIMM Sockets", 2.6, 13.4, 28.6, 20.6), ("AUX", 29.2, 8.6, None, 0), ("Power", 27.4, 11.2, 42.4, 17.6), ("LED", 30.2, 13.8, None, 0), ("CMOS Switch", 44.6, 7.4, 55.2, 43.4), ("Password Header", 53.0, 11.2, 67.6, 43.2), ("Riser Connector", 61.0, 14.6, 61.6, 19.4),
        ("Floating COM 1", 79.8, 11.6, 77.6, 44.0), ("Header", 79.8, 14.2, None, 0), ("CPU", 4.4, 30.6, 24, 38), ("Socket", 2.2, 33.2, None, 0), ("Battery", 1.9, 38.2, 30.8, 57.4), ("CD ROM", 8.4, 68.4, 17.6, 63.4), ("Audio", 8.4, 71.0, None, 0),
        ("Floppy", 21.0, 73.0, 24.4, 60), ("Primary IDE", 24.4, 68.0, 33.0, 64), ("Secondary IDE", 34.0, 70.6, 44, 64), ("Power", 52.2, 67.4, 55, 63), ("Connector", 52.2, 69.8, None, 0), ("CPU Fan Header", 56.0, 72.6, 40.4, 55),
        ("Speaker", 66.0, 67.0, 58.8, 63.4), ("Connector", 66.0, 69.4, None, 0), ("Hoodlock", 79.4, 67.0, 74.4, 61.6), ("Connector", 79.4, 69.4, None, 0)]  # fmt: skip
LIGHTS = [("LED", "COLOR", "LED ACTIVITY", "STATE/MESSAGE"), ("Power", "Green", "On", "(S0) Computer On"), ("Power", "Green", "1 Blink every 1 second", "(S1) Normal Suspend Mode"), ("Power", "Green", "1 Blink every 2 seconds", "(S3) Suspend to RAM"),
          ("Power", "Green", "1 Blink every 4 seconds", "(S4) Suspend to Disk (If applicable)"), ("Power", "Clear", "OFF", "(S5) Computer OFF"), ("Power", "Red", "4 Blinks every 1 second *1", "CPU Thermal Shutdown"), ("", "", "or Computer turns OFF *2", ""),
          ("Power", "Red", "On", "CPU Not Installed"), ("Power", "Red", "1 Blink every 1 second", "ROM Error"), ("Power", "Red", "1 Blink every 2 seconds", "Power Supply Crow Bar"), ("Num Lock", "Green", "Flashing (Beeps - 1S, 2L)", "Memory Error"),
          ("Caps Lock", "Green", "Flashing (Beeps - 1L, 2S)", "No Video"), ("Scroll Lock", "Green", "Flashing (Beeps - 2L, 1S)", "System Board Failure, Prior to Video")]  # fmt: skip


def hood_label(k=11):
    """Service label inside the hood, 100 x 124 mm: board map and lamp signals, word for word after frame NB-2ROTBIxk 03m05s."""
    h = 124
    p = Draft(0, 0, 100, h, k, (238, 239, 238))
    d = p.d
    at = lambda x, y: p.xy(x, h - y)  # noqa: E731
    logo(p, 70, h - 5.4, 25)
    edge = [(11.8, 17.4), (87.6, 17.4), (87.6, 65.4), (13.0, 65.4), (12.6, 49.4), (11.2, 49.4)]
    d.line([at(*q) for q in [*edge, edge[0]]], fill=INK, width=3)
    for x0, y0, x1, y1 in MAP:
        d.rectangle((*at(x0, y0), *at(x1, y1)), outline=INK, width=2)
    for x, y, r in ((55.2, 43.6, 1.5), (30.4, 56.8, 2.4)):
        d.ellipse((*at(x - r, y - r), *at(x + r, y + r)), outline=INK, width=3)
    for s, x, y, tx, ty in TAGS:
        left(p, x, h - y, s, 1.35)
        if tx is not None:
            n = d.textlength(s, font=art.font(SANS, 1.35 * k * 1.37)) / k
            near = x - 0.6 if tx < x + n * 0.4 and y > 5 and x > 40 else x + n + 0.6 if x < 20 else x + n / 2
            low = y - 0.6 if near < x or near > x + n else (y - 2 if ty < y else y + 0.6)
            d.line([at(near, low), at(tx, ty)], fill=INK, width=2)
    p.words(50, h - 77, "DIAGNOSTIC INDICATOR LIGHTS", 2.0, INK, 0, HEAVY)
    cols, top, step = (6.6, 16.8, 25, 54.4), 81.6, 2.62
    for i, row in enumerate(LIGHTS):
        for x, s in zip(cols, row, strict=True):
            left(p, x, h - (top + step * i), s, 1.25, spec=HEAVY if not i else SANS)
    bottom = top + step * 13 + 0.9
    for x in (2.0, 5.8, 16.0, 24.2, 53.6, 97):
        d.line([at(x, top - 2), at(x, bottom)], fill=INK, width=2)
    for y in (top - 2, top + 0.8, top + step * 10 + 0.8, bottom):
        d.line([at(2.0, y), at(97, y)], fill=INK, width=2)
    p.words(3.9, h - 96, "COMPUTER LEDS", 1.1, INK, 90, HEAVY)
    p.words(3.9, h - 113, "KEYS", 1.1, INK, 90, HEAVY)
    left(p, 2.2, h - 119.4, "Note: *1 AS#010700 & AS#010633; *2 AS#011311 & AS#011308", 1.15)
    left(p, 97, h - 119.4, "191885-003", 1.5, anchor="rs")
    return p.im


def floppy_label(k=8):
    p = Draft(0, 0, 44, 16, k, (228, 230, 228))
    left(p, 2, 11, "3.5-INCH DISKETTE DRIVE  1.44 MB", 1.6, wide=40)
    left(p, 2, 7.6, "DC 5V", 1.4)
    bars(p, 14, 2.4, 26, 5.4)
    return p.im


def arrow_label(k=12):
    p = Draft(0, 0, 21, 11, k, (28, 170, 84))
    p.d.polygon(
        [p.xy(*q) for q in ((10.5, 10), (5.6, 5.4), (8.8, 5.4), (8.8, 1.2), (12.2, 1.2), (12.2, 5.4), (15.4, 5.4))],
        fill=(244, 246, 244),
    )
    return p.im


def barcode(k=10):
    p = Draft(0, 0, 48, 7, k, (240, 241, 241))
    bars(p, 3, 1.4, 42, 4.2)
    return p.im
