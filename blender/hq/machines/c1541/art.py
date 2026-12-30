"""Artwork for the inside of the 1541: main board, chip labels, zinc-plated steel."""

import math
import random

import art
import bits
from machines.c1541 import layout as lay
from machines.c64.art import face
from machines.c64.inside_art import rotated, SILK, sleeve, strip

EXTRA = {
    "sky": (126, 170, 210), "navy": (34, 62, 142), "inductor": (128, 140, 196), "orange": (222, 92, 38), "amber": (196, 124, 52),
    "bobbin": (222, 196, 130), "winding": (124, 90, 66), "wgreen": (40, 128, 84), "wblue": (40, 66, 150), "worange": (214, 116, 64),
    "wred": (170, 44, 42), "yellow": (214, 184, 60), "sink": (34, 32, 42), "lam": (128, 126, 114), "coreedge": (62, 60, 54), "motorplate": (92, 94, 98), "gilt": (164, 152, 104), "paper": (206, 198, 172),
    "steelgrey": (168, 176, 174), "alu": (166, 168, 170), "darkarm": (40, 41, 44), "belt": (26, 26, 27), "greenpart": (58, 128, 104),
}  # fmt: skip


def board(out):
    rnd = random.Random(1541)
    im = art.Image.new("RGB", (lay.BW, lay.BH), (40, 142, 104))
    d = art.ImageDraw.Draw(im)
    pour, line = (54, 104, 58), (30, 118, 86)

    def poly(*pts, c=pour):
        d.polygon(pts, fill=c)

    # ground areas as on the photo
    poly((0, 90), (110, 14), (290, 14), (290, 400), (420, 400), (420, 590), (60, 590), (0, 470))
    poly((0, 590), (130, 590), (320, 720), (320, 1130), (240, 1180), (90, 1180), (90, 1060), (0, 1000))
    poly((290, 0), (850, 0), (850, 388), (310, 388))
    poly((1118, 86), (1748, 86), (1748, 378), (1118, 378))
    poly((1645, 1100), (1795, 1100), (1795, 1172), (1645, 1172))
    poly((1760, 130), (1880, 130), (1880, 830), (1780, 830), (1780, 400), (1760, 380))
    poly((1440, 900), (1500, 900), (1500, 1090), (1470, 1110), (1440, 1090))

    def path(pts, w=3, c=line):
        d.line(pts, fill=c, width=w, joint="curve")

    for x0, x1, y0, n in ((500, 1200, 590, 5), (500, 1200, 765, 5), (500, 1200, 925, 3), (780, 1200, 405, 4), (1210, 1460, 595, 5), (330, 780, 395, 5),
                          (1080, 1900, 14, 5), (1210, 1500, 1110, 4), (330, 500, 1060, 6)):  # fmt: skip
        for i in range(n):
            y, m, j = y0 + i * 7, rnd.randrange(x0 + 60, x1 - 60), rnd.choice((-1, 1)) * rnd.randrange(6, 20)
            path([(x0 + rnd.randrange(40), y), (m, y), (m + abs(j), y + j), (x1 - rnd.randrange(40), y + j)])
    for x0, n in ((1086, 8), (1205, 3), (320, 4), (770, 2)):
        for i in range(n):
            x = x0 + i * 9
            path(
                [(x, 40 + i * 9), (x, 395 - i * 5), (x + 24, 420 - i * 5)]
                if x0 == 1086
                else [(x, 420), (x, 1080 - i * 20)]
            )

    def dot(x, y, r=7):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 156, 148))
        d.ellipse((x - r * 0.75, y - r * 0.8, x + r * 0.6, y + r * 0.55), fill=(206, 208, 202))

    def box(x0, y0, x1, y1):
        d.rectangle((x0, y0, x1, y1), outline=SILK, width=3)

    def word(x, y, s, px=20, anchor="mm", c=SILK):
        d.text((x, y), s, font=face("BarlowSemi-Medium.ttf", px * 1.3), fill=c, anchor=anchor)

    rows = [(x, y, n, 60 if w else 30, u) for _, u, x, y, n, w, _ in lay.CHIPS] + [
        (x, y, n, 30, u) for u, x, y, n in lay.EMPTY
    ]
    for x, y, n, half, u in rows:
        ln = n / 4 * 20
        box(x - ln - 4, y - half + 8, x + ln + 4, y + half - 8)
        word(x + ln - 26, y - half - 17, u)
        for i in range(n // 2):
            for s in (-1, 1):
                dot(x + (i - (n / 2 - 1) / 2) * 20, y + s * half)
    for _ in range(330):
        x, y = rnd.randrange(330, 1880), rnd.randrange(20, 1100)
        if all(abs(x - cx) > n * 5 + 12 or abs(y - cy) > h + 12 for cx, cy, n, h, _ in rows) and not (
            290 < x < 860 and y < 390
        ):
            dot(x, y, 5)
    for i, (kind, x, y, t) in enumerate(lay.AXIAL):
        for s in (-1, 1):
            dot(x + s * 48 * (1 - t), y + s * 48 * t, 8)
        word(
            x + (22 if t else 34),
            y - (30 if t else 18),
            f"{'CR' if kind in 'dk' else 'L' if kind == 'b' else 'R'}{i + 1}",
            13,
        )
    for i, (x, y, _, t) in enumerate(lay.DISCS):
        for s in (-1, 1):
            dot(x + s * 20 * (1 - t), y + 8 + s * 20 * t, 8)
        word(x + 30, y + 26, f"C{i + 18}", 14)
    for x, y, *_ in lay.CANS:
        d.ellipse((x - 36, y - 36, x + 36, y + 36), outline=SILK, width=3)
        word(x - 40, y + 34, "+", 24)
    for r in ((92, 716, 316, 1100), (58, 425, 425, 588), (300, 6, 852, 386), (1270, 130, 1450, 248)):
        box(*r)
    for i, (x, y, n) in enumerate(lay.HEADERS):
        box(x - n * 10 - 8, y - 22, x + n * 10 + 8, y + 24)
        word(x - n * 10 - 24, y - 18, f"P{i + 4}")
    gold = (150, 150, 84)
    word(1190, 24, "PCB  NO  251830     COPYRIGHT  1984", 17, "lm", gold)
    word(1206, 52, "REV.A       R-7HB     MADE  IN  JAPAN  ASSY 250442", 17, "lm", gold)
    word(108, 1130, "LOT NO", 17, "lm")
    box(100, 1142, 202, 1168)
    d.ellipse((78, 1046, 144, 1112), outline=SILK, width=4)
    for i in range(8):
        a = math.tau * i / 8
        d.line((111, 1079, 111 + 32 * math.cos(a), 1079 + 32 * math.sin(a)), fill=SILK, width=3)
    for x, y in lay.SCREWS:
        d.ellipse((x - 32, y - 32, x + 32, y + 32), fill=(156, 160, 152))
    im.save(out)


def zinc(out):
    """Yellow chromate on steel: gold with rose and green clouds."""
    rnd = random.Random(7)
    n = 48
    im = art.Image.new("RGB", (n, n))
    tones = [
        (196, 170, 104),
        (172, 150, 98),
        (208, 158, 142),
        (164, 176, 118),
        (208, 184, 112),
        (186, 142, 146),
        (152, 158, 118),
    ]
    for x in range(n):
        for y in range(n):
            im.putpixel((x, y), tones[rnd.randrange(len(tones))])
    im = im.resize((13, 13), art.Image.BILINEAR).resize((512, 512), art.Image.BICUBIC)
    im.save(out)


def paper(w, h, lines, bg, ink, k=14):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for x, y, s, t in lines:
        d.text((x * k, y * k), t, font=face("BarlowSemi-Medium.ttf", s * k), fill=ink, anchor="mm")
    return im


def artwork(a):
    board(f"{a}/c1541_board.png")
    zinc(f"{a}/c1541_zinc.png")
    at = art.Atlas(2048, 1024, bg=(40, 40, 42, 255), pad=5)
    uv, rects, pics = {}, {}, {}
    for n, c in {**bits.PATCHES, **EXTRA}.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        pics[name] = im

    for _, ref, _, _, pins, wide, text in lay.CHIPS:
        w = (15.24 if wide else 7.62) - 2.0
        put(ref, rotated(w, pins / 2 * 2.54 + 0.3, text, bits.PATCHES["chip"], (190, 190, 186), 2.6 if wide else 1.7))
    tan, gold = (206, 178, 136), (186, 150, 70)
    sets = [((150, 40, 32), (150, 40, 32), (110, 30, 24)), ((90, 54, 30), (24, 22, 22), (196, 96, 36)),
            ((214, 120, 40), (214, 120, 40), (90, 54, 30)), ((226, 190, 50), (110, 60, 130), (24, 22, 22))]  # fmt: skip
    for i, s in enumerate(sets):
        put(
            f"res{i}",
            strip(72, 16, tan, [(0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.82, gold)]),
        )
    put(
        "resg",
        strip(
            72,
            16,
            (120, 134, 166),
            [(0.2, 0.3, (60, 70, 110)), (0.42, 0.52, (190, 90, 50)), (0.64, 0.74, (60, 60, 70))],
        ),
    )
    put("diode", strip(72, 16, (150, 50, 40), [(0.66, 0.82, (24, 24, 26))]))
    put("diodek", strip(72, 16, (30, 30, 32), [(0.70, 0.82, (200, 200, 198))]))
    put("cap16", sleeve((160, 158, 158), (34, 32, 32), ("Nitsuko", "CE02W", "16V4700µF")))
    put("cap25", sleeve((160, 158, 158), (34, 32, 32), ("Nitsuko", "CE02W", "25V6800µF")))
    put(
        "xtal",
        paper(19, 11.4, [(9.5, 3.6, 2.8, "43C 16M"), (9.5, 7.8, 2.8, "KSS 4J3")], (186, 182, 172), (70, 66, 62)).rotate(
            -90, expand=True
        ),
    )
    put(
        "reg12",
        paper(12, 12, [(6, 4, 1.9, "UA7812KM"), (6, 7, 1.9, "8429")], (170, 164, 150), (66, 60, 56)).rotate(-90),
    )
    put(
        "reg5",
        paper(12, 12, [(6, 4, 1.9, "MC7805CK"), (6, 7, 1.9, "RQ8424")], (180, 180, 172), (66, 60, 56)).rotate(-90),
    )
    grey, dark = (168, 176, 174), (40, 42, 44)
    put(
        "mitsumi",
        paper(
            46,
            20,
            [(9, 4, 3.4, "D500"), (24, 9.5, 3.6, "MITSUMI ELEC. CO., LTD."), (17, 15.2, 3.4, "Newtronics Co., Ltd.")],
            grey,
            dark,
            10,
        ),
    )
    silver = (222, 224, 224)
    put(
        "stepper",
        paper(
            44,
            17,
            [
                (22, 3.6, 3.6, "STEP. MOTOR  M68SP-1"),
                (22, 8, 2.8, "DC 12 V   33 Ω   1.8° / STEP"),
                (22, 14, 2.2, "MITSUMI ELECTRIC CO., LTD."),
            ],
            silver,
            dark,
            10,
        ),
    )
    band = art.Image.new("RGB", (900, 170), (206, 198, 172))
    d = art.ImageDraw.Draw(band)
    for x in (150, 600):
        d.text((x, 46), "DC MOTOR", font=face("BarlowSemi-Medium.ttf", 30), fill=dark, anchor="mm")
        d.text((x, 94), "COPAL", font=face("Michroma.ttf", 44), fill=dark, anchor="mm")
        d.text((x, 140), "LC-177   JAPAN", font=face("BarlowSemi-Medium.ttf", 32), fill=dark, anchor="mm")
    put("copal", band)
    put(
        "servo",
        paper(40, 6, [(20, 3, 3.4, "NEWTRONICS CO., LTD.")], EXTRA["amber"], (240, 226, 190), 10).rotate(
            -90, expand=True
        ),
    )
    for name, im in sorted(pics.items(), key=lambda q: -q[1].height):  # shelves of like heights
        rects[name] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/c1541_inside.png")
    return {"in_uv": uv, "in": rects}
