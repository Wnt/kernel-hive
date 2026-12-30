"""Artwork for the inside of the Kaypro II: the main board in the pixel frame of layout.py, chip labels,
and one sheet with everything small. The boards of the units are in inart2.py."""

import random

import art
import bits
from machines.c64.art import face
from machines.c64.inside_art import rotated, strip

from machines.kaypro import inart2 as units
from machines.kaypro import layout as lay

K = 7.0  # px a millimetre of the main board
SILK = (226, 230, 222)
MED = "BarlowSemi-Medium.ttf"

EXTRA = {
    "nylon": (222, 212, 178), "brown": (92, 44, 32), "cream": (216, 206, 168), "steel": (134, 136, 134), "cast": (158, 158, 154), "castdark": (104, 104, 101),
    "copper": (176, 92, 48), "winding": (150, 62, 30), "band": (150, 146, 136), "aquadag": (52, 50, 48), "skirt": (112, 114, 110), "neck": (128, 134, 132), "wyellow": (212, 176, 40),
    "wgreen": (36, 122, 74), "wblue": (44, 72, 150), "wred": (168, 40, 36), "wbrown": (96, 58, 38), "wwhite": (222, 216, 200), "worange": (206, 104, 44),
    "ribbon": (158, 162, 168), "rededge": (176, 44, 48), "pink": (206, 128, 122), "phenolic": (116, 76, 44), "boardedge": (150, 156, 104), "dipped": (134, 60, 42),
    "kraft": (190, 140, 66), "copperband": (190, 104, 40), "plugred": (206, 66, 38), "skyblue": (40, 128, 196), "capyellow": (226, 176, 36), "strobe": (226, 216, 180),
    "disc": (176, 116, 74), "belt": (24, 24, 25), "grommet": (170, 40, 34), "fan": (124, 130, 132), "fandark": (70, 74, 76), "zinc": (146, 154, 162), "foil": (186, 140, 116), "keygreen": (150, 162, 104),
    "solderside": (34, 88, 58), "resgreen": (80, 134, 110), "carbon": (112, 62, 34), "crystalcase": (188, 184, 172), "screenbox": (178, 172, 150), "teal": (40, 110, 104), "sky": (126, 170, 210), "navy": (84, 100, 130), "sheetwhite": (226, 222, 208),
}  # fmt: skip


def board(out):
    """Solder mask, wide copper rails, traces, pads and white print."""
    rnd = random.Random(81240)
    k = K / lay.PXMM
    px0, py0 = 977 + lay.X0 * lay.PXMM, 769 + (lay.Y0 - lay.Y1) * lay.PXMM
    im = art.Image.new("RGB", (round((lay.X1 - lay.X0) * K), round((lay.Y1 - lay.Y0) * K)), (18, 66, 50))
    d = art.ImageDraw.Draw(im)
    rail, line = (40, 104, 74), (30, 88, 64)

    def P(x, y):
        return ((x - px0) * k, (y - py0) * k)

    def path(pts, w=1.1, c=line):
        d.line([P(*p) for p in pts], fill=c, width=max(1, round(w * k)), joint="curve")

    # bundles of traces between the rows of chips and across them
    cols = [(330, 434), (441, 539), (564, 671), (681, 900), (912, 1185)]
    for x0, x1 in cols:
        for y in range(120, 736, 43):
            for i in range(rnd.randrange(2, 5)):
                a, b, q = x0 + rnd.randrange(4, 20), x1 - rnd.randrange(4, 20), y - 4 + i * 3
                m, j = rnd.uniform(a + 10, b - 10), rnd.choice((-1, 1)) * rnd.randrange(3, 12)
                path([(a, q), (m, q), (m + abs(j), q + j), (b, q + j)])
        for i in range(rnd.randrange(5, 9)):
            x = x0 + 8 + i * 4 + rnd.randrange(0, max(2, (x1 - x0) // 2))
            a, b = rnd.randrange(80, 360), rnd.randrange(420, 730)
            path([(x, a), (x, (a + b) / 2), (x + 9, (a + b) / 2 + 9), (x + 9, b)])
    for x, y0, y1, n in (
        (585, 380, 560, 12),
        (690, 300, 440, 10),
        (930, 480, 590, 8),
        (800, 75, 130, 26),
    ):  # the fans of traces in the empty fields
        for i in range(n):
            path([(x + i * 5, y0), (x + i * 5, (y0 + y1) / 2), (x + i * 5 + 14 - i * 2, y1)])
    for a, b in lay.RAILS:
        d.rectangle((*P(a, 45), *P(b, 768)), fill=rail)
    d.rectangle((*P(219, 737), *P(1209, 768)), fill=rail)
    d.rectangle((*P(219, 45), *P(690, 68)), fill=rail)

    def dot(x, y, r=2.6):
        d.ellipse((*P(x - r, y - r), *P(x + r, y + r)), fill=(150, 160, 148))
        d.ellipse((*P(x - r * 0.7, y - r * 0.75), *P(x + r * 0.55, y + r * 0.5)), fill=(206, 210, 202))

    def box(x0, y0, x1, y1, w=1.0):
        d.rectangle((*P(x0, y0), *P(x1, y1)), outline=SILK, width=max(1, round(w * k)))

    def word(x, y, s, px=7.0, anchor="mm", turn=0):
        f = face(MED, px * k * 1.35)
        if not turn:
            d.text(P(x, y), s, font=f, fill=SILK, anchor=anchor)
            return
        t = art.Image.new("L", (round(px * k * len(s) * 0.95) + 8, round(px * k * 1.7)), 0)
        art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
        t = t.rotate(turn, expand=True)
        cx, cy = P(x, y)
        im.paste(SILK, (round(cx - t.width / 2), round(cy - t.height / 2)), t)

    pitch = 2.54 * lay.PXMM
    spots = [(x, y, n, 25.9 if ref in lay.WIDE else 12.95, ref) for _, ref, x, y, n, _ in lay.CHIPS] + [
        (x, y, n, 12.95, r) for r, x, y, n in lay.EMPTY
    ]
    for x, y, n, half, ref in spots:
        ln = n / 4 * pitch
        box(x - ln - 2, y - half + 3, x + ln + 2, y + half - 3)
        word(x - ln - 7, y + half - 2, ref, 6.4)
        for i in range(n // 2):
            for s in (-1, 1):
                px = x + (i - (n / 2 - 1) / 2) * pitch
                dot(px, y + s * half)
                if rnd.random() < 0.7:
                    q = rnd.choice((-5, 0, 5))
                    path(
                        [
                            (px, y + s * (half + 3)),
                            (px + q, y + s * (half + 3 + abs(q))),
                            (px + q, y + s * (half + rnd.randrange(6, 16))),
                        ]
                    )
    for _ in range(420):  # vias, clear of the chips
        x, y = rnd.randrange(236, 1184), rnd.randrange(76, 734)
        if all(abs(x - cx) > n / 4 * pitch + 6 or abs(y - cy) > h + 5 for cx, cy, n, h, _ in spots):
            dot(x, y, 1.9)
    for i, (x, y, up, _) in enumerate(lay.RES):
        a, b = (3.6, 11) if up else (11, 3.6)
        box(x - a, y - b, x + a, y + b, 0.8)
        for s in (-1, 1):
            dot(x + s * 20 * (1 - up), y + s * 20 * up)
        word(x + (0 if up else 30), y - (26 if up else 0), f"R{i + 1}", 5.6)
    for i, (x, y) in enumerate(lay.DISCS):
        d.rounded_rectangle(
            (*P(x - 6, y - 2), *P(x + 6, y + 14)), radius=5 * k, outline=SILK, width=max(1, round(0.9 * k))
        )
        for s in (0, 12):
            dot(x, y + s, 2.4)
        word(x - 13, y + 12, f"C{i + 1}", 5.6)
    for name, x, y, *_ in lay.CANS:
        d.ellipse((*P(x - 11, y - 11), *P(x + 11, y + 11)), outline=SILK, width=2)
        word(x + 15, y - 12, name, 5.6)
        word(x - 13, y - 9, "+", 8)
    # connectors at the edges
    j2, j3, j4 = 771, 937, 1079
    box(j2 - 111, 46, j2 + 111, 134)
    box(j3 - 25, 48, j3 + 25, 98)
    box(j4 - 90, 46, j4 + 90, 122)
    for s, x, y in (("J2", j2 - 88, 142), ("36", j2 + 100, 142), ("J3", j3 - 18, 106), ("J4", j4 + 78, 130), ("25", j4 - 60, 130), ("J1", 350, 62), ("J5", 1172, 240),
                    ("J6", 1176, 590), ("J7", 1190, 640), ("U76", 1146, 432), ("Y1", 262, 204), ("Y2", 836, 750), ("Y3", 1052, 516), ("34", 1160, 415)):  # fmt: skip
        word(x, y, s, 7)
    for i, s in enumerate(("+5 V 6", "5", "GND 4", "+12 V 3", "-12 V 2", "1")):
        y = 162 + i * 13.4
        word(1170, y, s, 6, "rm")
        dot(1179, y, 3.4)
    for i in range(6):
        dot(707 + i * 9, 128)
    word(729, 118, "E1 2 3 4 5 E6", 6)
    for i in range(14):
        dot(751 + i * 8.6, 238)
    for i in range(6):
        for y in (276, 285):
            dot(1114 + i * 8.6, y)
    word(1110, 263, "E26", 6)
    word(1160, 263, "E36", 6)
    word(996, 390, "E38", 6)
    word(1035, 590, "E39", 6)
    dot(1192, 753, 7)
    for x, y in (*lay.SCREWS, lay.BOLT):
        d.ellipse((*P(x - 13, y - 13), *P(x + 13, y + 13)), fill=(158, 166, 154))
    im.save(out)


def brushed(out):
    """Bright brushed aluminium of the drive cage, warm as in photographs 07 and 08; the grain runs along the picture's height."""
    rnd = random.Random(184)
    w, h = 512, 512
    row = [0.0] * w
    im = art.Image.new("RGB", (w, h))
    px = im.load()
    bands = [rnd.gauss(0, 2.4) for _ in range(w)]
    for y in range(h):
        for x in range(w):
            row[x] = row[x] * 0.93 + rnd.gauss(0, 1.2)
            v = bands[x] + row[x]
            px[x, y] = tuple(max(0, min(255, round(c + v))) for c in (212, 204, 184))
    im.save(out)


def lines_label(w, h, text, bg, ink, k=9.0):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for x, y, s, t in text:
        d.text((x * k, y * k), t, font=face(MED, s * k * 1.35), fill=ink, anchor="mm")
    return im


def small_parts(pics):
    chip, grey = bits.PATCHES["chip"], (128, 129, 128)
    for part, ref, _, _, pins, text in lay.CHIPS:
        w = (15.24 if ref in lay.WIDE else 7.62) - 2.0
        ln = pins / 2 * 2.54 + 0.3
        if part == "rom":  # white paper label over the window
            im = art.Image.new("RGB", (round(ln * 9), round(w * 9)), (58, 52, 48))
            d = art.ImageDraw.Draw(im)
            d.rounded_rectangle((2.6 * 9, 0.7 * 9, (ln - 1.6) * 9, (w - 0.7) * 9), radius=12, fill=(232, 226, 204))
            d.text((im.width * 0.53, im.height / 2), text[0], font=face(MED, 5.2 * 9), fill=(52, 50, 50), anchor="mm")
            pics[ref] = im.rotate(-90, expand=True)
        else:
            pics[ref] = rotated(w, ln, text, chip, grey, 2.4 if ref in lay.WIDE else 1.9 if len(text) == 1 else 1.45)
    for i, (_, _, pins, text) in enumerate(lay.DCHIPS):
        if text not in ("", "SOCKET", "SHUNT"):
            pics[f"d{i}"] = rotated(5.6, pins / 2 * 2.54 + 0.3, (text,), chip, grey, 1.8)
    for i, (_, _, pins, text) in enumerate(lay.KCHIPS):
        if text:
            pics[f"k{i}"] = rotated(
                (15.24 if pins == 40 else 7.62) - 2.0, pins / 2 * 2.54 + 0.3, (text,), chip, grey, 2.0
            )
    tan, gold = (198, 160, 112), (186, 150, 70)
    sets = [((150, 40, 32), (150, 40, 32), (110, 30, 24)), ((90, 54, 30), (24, 22, 22), (196, 96, 36)), ((214, 120, 40), (214, 120, 40), (90, 54, 30)),
            ((110, 160, 120), (60, 100, 150), (24, 22, 22))]  # fmt: skip
    for i, s in enumerate(sets):
        pics[f"res{i}"] = strip(
            72,
            16,
            tan if i < 3 else (96, 150, 140),
            [(0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.82, gold)],
        )
    pics["diode"] = strip(72, 16, (168, 70, 50), [(0.66, 0.8, (24, 24, 26))])
    metal, ink = EXTRA["crystalcase"], (78, 72, 66)
    pics["xtal13"] = lines_label(13, 10, [(6.5, 3.2, 2.0, "FOX 139"), (6.5, 6.6, 2.0, "13.977 MHz")], metal, ink)
    pics["xtal20"] = lines_label(10, 13, [(5, 5, 2.0, "20.000"), (5, 8, 2.0, "MHz")], metal, ink)
    pics["xtal5"] = lines_label(
        14, 11, [(7, 2.8, 2.0, "5.0688 MHz"), (7, 5.6, 2.0, "KCK"), (7, 8.4, 2.0, "2D25")], metal, ink
    )
    pics["amp"] = lines_label(42, 11, [(21, 5.5, 2.6, "AMP  207869-1")], (30, 30, 32), (190, 190, 186), 7)


def artwork(a):
    board(f"{a}/kay_board.png")
    brushed(f"{a}/kay_cage.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=5)
    uv, rects, pics, seen = {}, {}, {}, {}
    for n, c in {**bits.PATCHES, **EXTRA}.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    small_parts(pics)
    units.pictures(pics)
    for name, im in sorted(pics.items(), key=lambda q: -q[1].height):  # shelves of like heights
        same = (im.size, im.tobytes())  # chips of one type share a picture
        seen[same] = seen.get(same) or (at.add(im), im.width / im.height)
        rects[name] = seen[same]
    at.im.convert("RGB").save(f"{a}/kay_inside.png")
    return {"in_uv": uv, "in": rects}
