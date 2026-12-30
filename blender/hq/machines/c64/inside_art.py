"""Artwork for the inside of the C64: the printed board and the labels of small parts."""

import random

import art
import bits
from machines.c64 import inside as lay
from machines.c64.art import face

SCALE = 3072 / (lay.BW[1] - lay.BW[0])
PPM = 9.0
SILK = (222, 226, 218)


def rotated(w, h, lines, bg, ink, sizes=None, notch=True):
    """Chip face, w x h mm with h along the pins; text reads downwards as on the board."""
    k = PPM * 2
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    if notch:
        r = 1.1 * k
        d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=tuple(c // 2 for c in bg))
    n = len(lines)
    for i, s in enumerate(lines):
        px = (sizes or 2.3) * k * (0.92 if n > 2 else 1)
        f = face("BarlowSemi-Medium.ttf", px * 1.35)
        y = im.height * (i + 1) / (n + 1)
        x = im.width * 0.52
        if s == "MOS":
            for q in range(3):
                d.rectangle((x - 2.4 * k, y + (q - 1.4) * 0.75 * k, x + 2.4 * k, y + (q - 0.85) * 0.75 * k), fill=ink)
        else:
            d.text((x, y), s, font=f, fill=ink, anchor="mm")
    return im.rotate(-90, expand=True).resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def strip(w, h, bg, bands):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in bands:
        d.rectangle((x0 * w, 0, x1 * w, h), fill=c)
    return im


def sleeve(bg, ink, words):
    """Printed sleeve of a lying capacitor: x along it, y once round."""
    im = art.Image.new("RGB", (270, 340), bg)
    d = art.ImageDraw.Draw(im)
    for y in (0, 170):
        for i, s in enumerate(words):
            d.text((135, y + 36 + i * 38), s, font=face("BarlowSemi-Medium.ttf", 34), fill=ink, anchor="mm")
        d.rectangle((20, y + 140, 250, y + 154), fill=ink)
        for x in (60, 130, 200):
            d.polygon([(x, y + 134), (x + 26, y + 147), (x, y + 160)], fill=ink)
    return im


def board(out):
    """Solder mask, copper, silk screen and pads, in the pixel frame of the reference photo."""
    rnd = random.Random(64)
    W, H = lay.BW[1] - lay.BW[0], lay.BH[1] - lay.BH[0]
    k = SCALE
    im = art.Image.new("RGB", (round(W * k), round(H * k)), (24, 58, 48))
    d = art.ImageDraw.Draw(im)

    def P(x, y):
        return ((x - lay.BW[0]) * k, (y - lay.BH[0]) * k)

    def rect(x0, y0, x1, y1, **kw):
        d.rectangle((*P(x0, y0), *P(x1, y1)), **kw)

    pour, line = (22, 104, 66), (32, 98, 68)
    for r in ((122, 182, 280, 880), (122, 1190, 270, 1740), (1475, 95, 2100, 175), (1960, 1600, 2110, 1740), (2690, 400, 3010, 640),
              (2900, 640, 3080, 800), (3130, 430, 3440, 690), (2930, 820, 3280, 1240), (3400, 95, 3700, 420), (3460, 1380, 3700, 1740),
              (3080, 1240, 3420, 1420), (250, 190, 335, 240), (2070, 805, 2900, 1460)):  # fmt: skip
        rect(*r, fill=pour)

    # traces: bundles that run along the rows of chips and drop between them
    def path(pts, w=3, c=line):
        d.line([P(*p) for p in pts], fill=c, width=max(1, round(w * k)), joint="curve")

    for y0, n, x0, x1 in ((870, 7, 300, 1560), (935, 5, 420, 1560), (1190, 5, 300, 1950), (1225, 6, 420, 1950), (1545, 5, 300, 1900),
                          (1600, 9, 300, 1880), (330, 3, 300, 1500), (205, 6, 420, 1480), (1640, 6, 2120, 3080), (750, 6, 1720, 2650)):  # fmt: skip
        for i in range(n):
            y, a, b = y0 + i * 9, x0 + rnd.randrange(0, 160), x1 - rnd.randrange(0, 200)
            m = rnd.randrange(a + 60, b - 60)
            j = rnd.choice((-1, 1)) * rnd.randrange(8, 30)
            path([(a, y), (m, y), (m + abs(j), y + j), (b, y + j)])
    rows = [(x, y, n, w) for _, _, x, y, n, w, _, _ in lay.CHIPS]
    for x, y, n, wide in rows:
        half = 72 if wide else 36
        for i in range(n // 2):
            py = y + (i - (n / 2 - 1) / 2) * 24
            for s in (-1, 1):
                ln = rnd.randrange(14, 46)
                q = rnd.choice((-12, 0, 12))
                path([(x + s * half, py), (x + s * (half + ln), py), (x + s * (half + ln + 10), py + q)], 2.6)
                if rnd.random() < 0.3:
                    path([(x + s * half, py), (x + s * (half - 26), py), (x + s * (half - 30), py + 60)], 2.6)
    for i in range(16):
        x = 1880 + i * 9
        path([(x, 560 + i * 6), (x, 1180 - i * 5), (x + 30, 1210 - i * 5), (x + 30, 1500 - i * 7)])
    for i in range(12):
        x = 3420 + i * 9
        path([(x, 700 + i * 4), (x, 1400 - i * 8), (x - 60, 1460 - i * 8), (x - 60, 1690 - i * 6)])

    silver, dim = (206, 208, 202), (150, 156, 148)

    def dot(x, y, r=7):
        d.ellipse((*P(x - r, y - r), *P(x + r, y + r)), fill=dim)
        d.ellipse((*P(x - r * 0.75, y - r * 0.8), *P(x + r * 0.6, y + r * 0.55)), fill=silver)

    for _ in range(420):  # vias keep clear of the chip bodies
        x, y = rnd.randrange(300, 2040), rnd.randrange(200, 1650)
        if all(abs(x - cx) > (92 if w else 56) or abs(y - cy) > n * 6 + 14 for cx, cy, n, w in rows):
            dot(x, y, 6)
    for _ in range(60):
        dot(rnd.randrange(2930, 3440), rnd.randrange(440, 1680), 6)

    def box(x0, y0, x1, y1):
        rect(x0, y0, x1, y1, outline=SILK, width=max(2, round(3 * k)))

    def word(x, y, s, px, anchor="mm", turn=0):
        f = face("BarlowSemi-Medium.ttf", px * k * 1.35)
        if not turn:
            d.text(P(x, y), s, font=f, fill=SILK, anchor=anchor)
            return
        t = art.Image.new("L", (round(px * k * len(s) * 0.9) + 8, round(px * k * 1.7)), 0)
        art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
        t = t.rotate(turn, expand=True)
        cx, cy = P(x, y)
        im.paste(SILK, (round(cx - t.width / 2), round(cy - t.height / 2)), t)

    for _, ref, x, y, n, wide, _, _ in lay.CHIPS:
        w, h = (94 if wide else 58), n * 6 + 10
        box(x - w, y - h, x + w, y + h)
        word(x - w - 14, y - h + 26, ref, 21, turn=90)
        for i in range(n // 2):
            for s in (-1, 1):
                dot(x + s * (72 if wide else 36), y + (i - (n / 2 - 1) / 2) * 24, 8)
    for i, (kind, x, y, turned) in enumerate(lay.AXIAL):
        a, b = (38, 13) if not turned else (13, 38)
        box(x - a, y - b, x + a, y + b)
        for s in (-1, 1):
            dot(x + s * 61 * (1 - turned), y + s * 61 * turned, 11)
        name = f"{'FB' if kind == 'b' else 'CR' if kind == 'd' else 'R'}{i + 1}"
        word(x + turned * 28, y - 24 * (1 - turned), name, 17, turn=90 * turned)
    for i, (x, y) in enumerate(lay.DISCS):
        t = (x, y) in lay.TURNED
        a, b = (36, 12) if not t else (12, 36)
        box(x - a, y - 14 - b, x + a, y - 14 + b)
        word(x + (30 if t else 0), y + (-14 if t else 12), f"C{i + 1}", 16, turn=90 * t)
        for s in (-1, 1):
            dot(x + s * 24 * (not t), y - 14 + s * 24 * t, 9)
    for x, y in lay.CANS:
        d.ellipse((*P(x - 40, y - 40), *P(x + 40, y + 40)), outline=SILK, width=2)
        word(x - 40, y - 40, "+", 24)
    for r in ((2980, 825, 3090, 1220), (3140, 825, 3250, 1220), (3320, 940, 3470, 1333), (3068, 698, 3455, 768), (3180, 455, 3340, 663),
              (3305, 780, 3425, 900), (3510, 552, 3700, 832), (3510, 842, 3700, 1200), (3550, 230, 3700, 415), (1560, 75, 1750, 268),
              (1840, 75, 2030, 268), (2060, 795, 2910, 1470), (2790, 412, 3310, 444)):  # fmt: skip
        box(*r)
    for s, x, y, px in (("CN1", 200, 612, 22), ("CN2", 392, 203, 20), ("CN3", 1237, 230, 20), ("CN4", 1660, 290, 20), ("CN5", 1945, 288, 20),
                        ("CN6", 3030, 460, 20), ("RP3", 625, 242, 20), ("F1", 3395, 682, 20), ("L4", 3150, 656, 20), ("VR1", 2975, 1262, 20),
                        ("VR2", 3392, 1538, 20), ("CR4", 3447, 838, 20), ("C88", 3110, 800, 18), ("C90", 3272, 800, 18), ("C19", 3460, 915, 18)):  # fmt: skip
        word(x, y, s, px, turn=90 if s in ("CN1", "C88", "C90", "C19") else 0)
    word(1668, 1608, "© 1983 COMMODORE INTL  COMMODORE 64", 27, "lm")
    word(2098, 1652, "ASSY NO.250407", 27, "lm")
    word(2555, 1650, "ARTWORK NO.251137 REV.B", 27, "lm")
    word(2146, 716, "SHORT     OPEN", 17, "mm")
    word(2146, 740, "G.PAL     I.PAL", 17, "mm")
    # edge connectors: 12 and 6 contacts at 3.96 mm
    for x0, x1, n, tin in ((312, 788, 12, 0), (1110, 1360, 6, 1)):
        rect(x0, 78, x1, 165, fill=(116, 122, 84))
        for i in range(n):
            x = (x0 + x1) / 2 + (i - (n - 1) / 2) * 37.4
            rect(x - 12, 80, x + 12, 164, fill=(196, 194, 184) if tin else (212, 190, 128))
            path([(x, 165), (x, 200 + (i % 3) * 12)], 5, (24, 140, 80))
    for x, y in lay.SCREWS:
        d.ellipse((*P(x - 34, y - 34), *P(x + 34, y + 34)), fill=(150, 156, 146))
    im.save(out)


def artwork(a):
    board(f"{a}/c64_board.png")
    at = art.Atlas(2048, 1024, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in bits.PATCHES.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    chip = bits.PATCHES["chip"]
    for _, ref, _, _, pins, wide, _, text in lay.CHIPS:
        w = (15.24 if wide else 7.62) - 2.0
        ink = (
            (206, 206, 202) if text[0] == "MOS" else (196, 120, 116) if text[0].startswith("9012") else (164, 164, 162)
        )
        put(ref, rotated(w, pins / 2 * 2.54 + 0.3, text, chip, ink, 2.6 if wide else 1.7))
    tan, gold = (196, 150, 100), (186, 150, 70)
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
            (206, 214, 160),
            [(0.2, 0.3, (60, 110, 70)), (0.42, 0.52, (190, 90, 50)), (0.64, 0.74, (60, 110, 70))],
        ),
    )
    put("diode", strip(72, 16, (168, 86, 60), [(0.66, 0.82, (24, 24, 26))]))
    put("can", strip(64, 64, (28, 28, 32), []))
    put("cap50", sleeve((156, 152, 146), (34, 32, 32), ("Nitsuko", "CE02W", "50V 470µF")))
    put("cap16", sleeve((26, 26, 30), (206, 206, 204), ("CE02W", "85°C", "16V 2200µF")))
    for n, s in (("D880", "D880"), ("7812", "AN7812"), ("7805", "AN7805")):
        im = art.Image.new("RGB", (94, 80), bits.PATCHES["transistor"])
        art.ImageDraw.Draw(im).text(
            (47, 40), s, font=face("BarlowSemi-Medium.ttf", 24), fill=(190, 190, 188), anchor="mm"
        )
        put("reg" + n, im)
    at.im.convert("RGB").save(f"{a}/c64_inside.png")
    return {"in_uv": uv, "in": rects}
