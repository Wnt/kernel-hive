"""Artwork for the inside of the Oric Atmos (Pillow only): both faces of the main board and of the keyboard board, the labels of the
modulator and the chips. Drawn from layout.py; colours by eye from the photos named in sources.md. No serial numbers."""

import art
import bits
from machines.c64.art import face
from machines.c64.inside_art import rotated, strip
from machines.oric import art as prints
from machines.oric import layout as lay
from machines.oric import layout_tracks as tracks

MASK, LINE, SILK, TIN, DIM = (26, 140, 92), (108, 198, 154), (222, 238, 228), (206, 210, 202), (112, 124, 112)
UMASK, ULINE = (46, 164, 120), (28, 116, 88)
KMASK, KLINE = (38, 150, 112), (14, 54, 42)
UNDER = 0.7  # the solder side is drawn this much smaller, below the parts side
KS = 0.75  # the keyboard board likewise
BARE = 0.4  # the side of the keys is drawn this much smaller than the solder side, below it
PATCHES = bits.PATCHES | {
    "disc": (181, 80, 44), "green": (58, 92, 52), "olive": (98, 86, 62), "bluedisc": (30, 104, 168), "blue": (52, 90, 166), "lightblue": (92, 158, 206),
    "resistor": (218, 166, 142), "socket": (24, 24, 26), "pcbedge": (46, 128, 92), "phenolic": (194, 162, 122), "tin": (200, 202, 200), "silver": (170, 171, 170),
    "steel": (150, 152, 152), "dark": (52, 53, 55), "red": (196, 44, 40), "insulator": (112, 48, 40), "cone": (40, 39, 42), "ribbon": (184, 182, 190),
    "edge": (190, 60, 60), "plug": (26, 92, 74), "foam": (24, 24, 26), "plunger": (222, 222, 216), "copper": (196, 128, 92), "clear": (170, 188, 184),
    "brass": (186, 152, 84), "spring": (112, 82, 54), "white": (206, 206, 200), "captop": (164, 166, 170), "solder": (176, 178, 178)}  # fmt: skip


def word(im, xy, s, px, ink, turn=0, name="BarlowSemi-Medium.ttf", mirror=False):
    f = face(name, px)
    t = art.Image.new("L", (round(f.getlength(s)) + 12, round(px * 1.5)), 0)
    art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
    t = t.rotate(turn, expand=True)
    if mirror:
        t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
    im.paste(ink, (round(xy[0] - t.width / 2), round(xy[1] - t.height / 2)), t)


# --- main board -----------------------------------------------------------------------------------


def pins():
    """Every pin of the chips and of the two places left empty: (x, y, first of its chip)."""
    out = []
    for _, x, y, n, wide, turn in [(c[1], *c[2:7]) for c in lay.CHIPS] + [e for e in lay.EMPTY]:
        half = 75.6 if wide else 37.8
        for i in range(n // 2):
            q = (i - (n / 2 - 1) / 2) * 25.1
            for s in (-1, 1):
                a, b = {0: (s * half, q), 180: (-s * half, -q), 90: (q, -s * half)}[turn]
                out.append((x + a, y + b, i == 0 and s == -1))
    return out


def leads():
    """Solder joints of everything else."""
    out = []
    for x, y, t, _ in lay.AXIAL:
        out += [(x + s * 50 * (not t), y + s * 50 * t) for s in (-1, 1)]
    for _, x, y, _, way, _ in lay.DISCS:
        up = 45 <= abs(way) <= 135
        out += [(x + s * 25 * (not up), y + s * 25 * up) for s in (-1, 1)]
    out += [
        *[(x + s * 25, y) for _, x, y, *_ in lay.LONG for s in (-1, 1)],
        *lay.SMALL_LEGS,
        *[(x + s * 12, y) for x, y in lay.BEADS for s in (-1, 1)],
        *[(x + s * 12, y) for x, y, *_ in lay.CANS for s in (-1, 1)],
    ]
    for x, y, ln, t in lay.SIPS:
        n = round(ln / 2.54)
        out += [(x + (i - (n - 1) / 2) * 25.1 * (not t), y + (i - (n - 1) / 2) * 25.1 * t) for i in range(n)]
    out += [(x + s * 14, y) for x, y, _ in lay.TO92 for s in (-1, 0, 1)] + [
        (lay.DIODE[0] + s * 40, lay.DIODE[1]) for s in (-1, 1)
    ]
    x, y, n = lay.KEY_ROW
    out += [(x + (i - (n - 1) / 2) * 25.1, y) for i in range(n)]
    for x, n in lay.HEADERS:
        out += [(x + (i - (n - 1) / 2) * 25.1, y) for i in range(n) for y in lay.HEAD_ROWS]
    out += [(x, y) for x in (560, 585, 622, 648, 762, 790, 826, 852) for y in (28,)] + [
        (x, 98) for x in (556, 640, 768, 850)
    ]
    out += [(1845, lay.REG[1] + s * 25) for s in (-1, 0, 1)] + [
        (1905 + a, 50 + b) for a, b in ((-20, 0), (20, 0), (0, 40))
    ]
    out += [(lay.RESET[0] + a * 50, lay.RESET[1] + b * 25) for a in (-1, 1) for b in (-1, 1)] + [
        (x, 292) for x in (70, 180, 300, 420)
    ]
    out += [
        (150, 780),
        (150, 836),
        (425, 585),
        (425, 635),
        (226, 742),
        (272, 742),
        (250, 828),
        (80, 455),
        (80, 515),
        (160, 485),
    ]
    out += [
        (1384, 879),
        (1382, 922),
        (1400, 960),
        (1400, 1030),
        (1427, 880),
        (1427, 1108),
        (975, 1020),
        (975, 1228),
        (550, 860),
        (470, 820),
        (590, 850),
        (346, 818),
        (690, 690),
    ]
    return out


def bundle(d, P, spec, colour, wide):
    n, sx, sy, pts = spec
    for i in range(n):
        d.line([P(x + sx * i, y + sy * i) for x, y in pts], fill=colour, width=wide, joint="curve")


def board(out):
    w, h = lay.BW, lay.BH
    im = art.Image.new("RGB", (w, h + round(h * UNDER)), (24, 92, 66))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=MASK)

    def P(x, y):
        return (x, y)

    def line(pts, wide=4, c=LINE):
        d.line(pts, fill=c, width=wide, joint="curve")

    def dot(x, y, r=8.0, ring=DIM, core=TIN):
        d.ellipse((x - r, y - r, x + r, y + r), fill=ring)
        d.ellipse((x - r * 0.72, y - r * 0.8, x + r * 0.6, y + r * 0.55), fill=core)

    # wide supply tracks round the edges and between the rows
    pour = (58, 162, 118)
    for pts, wide in (([(12, 520), (12, 1322), (1985, 1322), (1985, 430)], 20), ([(962, 1012), (962, 1185)], 18), ([(1310, 660), (1310, 885), (1395, 955), (1362, 1032)], 11), ([(1200, 1210), (1200, 1315)], 7), ([(1460, 1210), (1460, 1315)], 7),
                      ([(1984, 90), (1984, 330)], 14), ([(20, 285), (20, 500), (170, 500), (170, 520)], 12), ([(420, 270), (460, 300), (460, 640)], 14), ([(500, 0), (500, 165)], 12),
                      ([(905, 110), (905, 150)], 14), ([(45, 860), (170, 860), (200, 838)], 10), ([(645, 820), (645, 860)], 9)):  # fmt: skip
        line(pts, wide, pour)
    d.rectangle((0, 455, 40, 490), fill=pour)
    for r in ((1012, 1222, 1192, 1310), (1210, 1222, 1452, 1310)):
        d.rectangle(r, outline=pour, width=6)
    for x, a, b in tracks.table(tracks.TOP_VERT):
        line([(x, a), (x, b)])
    for pts in lay.tops():
        line(pts)
    for x, y in lay.VIAS:
        dot(x, y, 6)
    for spec in lay.BUNDLES:
        bundle(d, P, spec, LINE, 4)
    for x in (112, 225, 337, 448, 560, 672, 783):  # two address lines between each pair of memory chips
        line([(x + 42, 985), (x + 42, 1168)], 3)
        line([(x + 52, 985), (x + 52, 1168)], 3)
    for i in range(7):  # from the first row of small chips down to the memory
        line(
            [(250 + i * 25, 962), (250 + i * 25, 985), (205 + i * 112, 1010)]
            if i < 2
            else [(470 + i * 25, 962), (470 + i * 25 + 12, 1000)],
            3,
        )
    # printed
    for ref, x, y, n, wide, turn in lay.EMPTY:
        a, b = (62 if wide else 24), n * 6.3 + 2
        a, b = (b, a) if turn == 90 else (a, b)
        d.rectangle((x - a, y - b, x + a, y + b), outline=SILK, width=6 if ref == "IC10" else 9)
    x, y = lay.LINK
    d.rectangle((x - 28, y - 17, x + 28, y + 17), outline=SILK, width=5)
    line([(x - 14, y - 3), (x + 14, y - 3)], 5, SILK)
    line([(x - 14, y + 4), (x + 14, y + 4)], 5, SILK)
    d.arc((212, 747, 304, 839), 300, 130, fill=SILK, width=3)
    for x0, x1 in ((1003, 1330), (1340, 1846)):
        line([(x0, 85), (x0, 113), (x1, 113), (x1, 85)], 4, SILK)
    d.rectangle((1830, 300, 1984, 420), outline=SILK, width=4)
    for x, y, t, _ in lay.AXIAL:
        line([(x - 44 * (not t), y - 44 * t), (x + 44 * (not t), y + 44 * t)], 3, SILK)
    for s, x, y, size, turn in lay.WORDS:
        word(
            im,
            (x, y),
            s,
            size * 1.42,
            SILK,
            turn,
            "BarlowSemi-SemiBold.ttf" if s == "ORIC-1" else "BarlowSemi-Medium.ttf",
        )
    for x, y, first in pins():
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(150, 162, 152))
        dot(x, y, 7)
        if first:
            d.rectangle((x - 9, y - 9, x + 9, y - 5), fill=TIN)
    for x, y in leads():
        dot(x, y)
    for x, y in lay.SCREWS:
        dot(x, y, 27, (170, 178, 170), (170, 178, 170))
    for text, x0, x1, y, size in lay.TITLE:  # wide letters on one left edge
        f = art.font("Nimbus Sans:bold", 60)
        a, b, c, e = f.getbbox(text)
        t = art.Image.new("L", (c - a, e - b), 0)
        art.ImageDraw.Draw(t).text((-a, -b), text, font=f, fill=255)
        t = t.resize((x1 - x0, size), art.Image.LANCZOS)
        im.paste(SILK, (x0, round(y - size / 2)), t)
    solder_side(im, h)
    im.save(out)


def solder_side(im, top):
    """Seen through the board; the geometry mirrors it."""
    k = UNDER
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, top, lay.BW * k, im.height), fill=UMASK)

    def P(x, y):
        return (x * k, top + y * k)

    for wide, pts in lay.HEAVY:
        d.line([P(*p) for p in pts], fill=ULINE, width=round(wide * k), joint="curve")
    for spec in lay.UNDER:
        bundle(d, P, spec, ULINE, 3)
    every = [(x, y) for x, y, _ in pins()] + leads()
    for i, (x, y) in enumerate(every):  # short runs from joint to joint (ESTIMATE)
        far = [(abs(a - x) + abs(b - y), a, b) for a, b in every[i + 1 :] if abs(a - x) > 9 and abs(b - y) > 30]
        near = min((q for q in far if q[0] < 260), default=None)
        if near and i % 5 < 3:
            _, a, b = near
            m, s = min(abs(a - x), abs(b - y)), 1 if b > y else -1
            d.line([P(x, y), P(x, b - s * m), P(a, b)], fill=ULINE, width=3)
    for x, y in every:
        cx, cy = P(x, y)
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(150, 170, 158))
    for x, y in lay.SCREWS:
        cx, cy = P(x, y)
        d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=(172, 180, 172))
    word(im, P(302, 60), "8415", 46, (26, 36, 34), 0, "BarlowSemi-SemiBold.ttf", True)


# --- keyboard board ---------------------------------------------------------------------------------


def key_pads():
    out = []
    for _, a, b, row, _, _ in prints.keys():
        x, y = lay.kpx(prints.QX + (a + b) / 2 * prints.U), lay.kpy(prints.QY + (2 - row) * prints.U)
        out += [(x + p, y + q) for p, q in lay.KEY_PADS]
    return out


def small_pads():
    return tracks.table(tracks.KEY_JOINTS)


def keyboard(out):
    k = KS
    w, h = round(lay.KW * k), round(lay.KH * k)
    im = art.Image.new("RGB", (w, h + round(h * BARE)), PATCHES["phenolic"])
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h - 1), fill=KMASK)
    for pts in tracks.lines(tracks.KEY_LINES):
        d.line([(x * k, y * k) for x, y in pts], fill=KLINE, width=4, joint="curve")
    for pads, r in ((small_pads(), 9), (key_pads(), 11)):
        for x, y in pads:
            d.ellipse(((x - r - 3) * k, (y - r - 3) * k, (x + r + 3) * k, (y + r + 3) * k), fill=(222, 230, 222))
            d.ellipse(
                ((x - r * 0.7) * k, (y - r * 0.7) * k, (x + r * 0.7) * k, (y + r * 0.7) * k), fill=(120, 126, 120)
            )
    for x, y in lay.KEY_SCREWS + lay.KEY_BOLTS:
        d.ellipse(((x - 26) * k, (y - 26) * k, (x + 26) * k, (y + 26) * k), fill=(30, 122, 90))
    for i, s in enumerate(("KUOTIANG", "3394V-0")):
        word(im, (2318 * k, (70 + 35 * i) * k), s, 25 * k * 1.25, KLINE, 0, "BarlowSemi-SemiBold.ttf")
    im.paste(key_side(round(w * BARE), round(h * BARE)), (0, h))
    im.save(out)


def key_side(w, h):
    """Bare laminate under the keys, seen through the board. It lies in the shade along the edge of the opening for the keys."""
    from PIL import ImageChops, ImageFilter

    im = art.Image.new("RGB", (w, h), PATCHES["phenolic"])
    k = w / lay.KW
    hole = art.Image.new("L", (w + 40, h + 40), 0)
    d = art.ImageDraw.Draw(hole)
    for row in range(1, 6):
        ks = [q for q in prints.keys() if q[3] == row]
        x0, x1 = (prints.QX + v * prints.U for v in (max(q[2] for q in ks), min(q[1] for q in ks)))
        y = prints.QY + (2 - row) * prints.U
        box = (lay.kpx(x0), lay.kpy(y + prints.U / 2), lay.kpx(x1), lay.kpy(y - prints.U / 2))
        d.rectangle(tuple(q * k + 20 for q in box), fill=255)
    r = round(4.5 * lay.KSX * k) * 2 + 1
    wide, slim = hole.filter(ImageFilter.MaxFilter(r)), hole.filter(ImageFilter.MinFilter(r))
    shade = ImageChops.subtract(wide, slim)
    d = art.ImageDraw.Draw(shade)
    side = [prints.QX + v * prints.U for v in (12.3, -1.3)]
    for x0, x1, y0, y1 in (
        (*side, 111, 125),  # behind the numbers, seen between the keys
        (prints.QX + 9.3 * prints.U, prints.QX + 1.2 * prints.U, 38, 43.5),  # behind the space bar
    ):
        d.rectangle((lay.kpx(x0) * k + 20, lay.kpy(y1) * k + 20, lay.kpx(x1) * k + 20, lay.kpy(y0) * k + 20), fill=255)
    shade = shade.filter(ImageFilter.GaussianBlur(1.0 * lay.KSX * k))
    im.paste((22, 19, 17), (0, 0), shade.crop((20, 20, w + 20, h + 20)))
    return im


# --- labels -------------------------------------------------------------------------------------------


def astec():
    """Paper label of the modulator."""
    im = art.Image.new("RGB", (620, 344), (222, 220, 212))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 620, 68), fill=(206, 46, 44))
    d.rectangle((0, 74, 620, 136), fill=(30, 30, 32))
    for i in range(5):
        x = 80 + i * 26
        d.polygon([(x, 18), (x + 12, 34), (x, 50), (x - 12, 34)], outline=(226, 224, 216), width=5)
    word(im, (128, 104), "ASTEC", 50, (228, 226, 218), 0, "BarlowSemi-SemiBold.ttf")
    word(im, (320, 108), "INTERNATIONAL", 28, (228, 226, 218), 0, "BarlowSemi-SemiBold.ttf")
    word(im, (170, 184), "UM1233  E36", 50, (206, 104, 96))
    word(im, (200, 254), "8411   MALAYSIA", 50, (206, 104, 96))
    return im


def big_chip(ref, n, text):
    """Face of a chip whose maker's mark is drawn: Synertek's square S, or the letters and mould marks of General Instrument."""
    k = 18
    w, h = 13.24 * k, (n / 2 * 2.54 + 0.3) * k
    ink = (196, 196, 190)
    im = art.Image.new("RGB", (round(h), round(w)), bits.PATCHES["chip"])
    d = art.ImageDraw.Draw(im)
    cx, cy = h / 2, w / 2
    d.ellipse((-20, cy - 20, 20, cy + 20), fill=(20, 20, 21))
    if ref == "IC4":
        for x, c in ((0.215, (26, 26, 28)), (0.79, (214, 214, 210))):
            d.ellipse((h * x - 36, cy - 36, h * x + 36, cy + 36), fill=c)
        for s, y in zip(text[:2], (0.25, 0.42), strict=True):
            word(im, (cx, w * y), s, 46, ink)
        word(im, (cx - 88, w * 0.74), "GI", 104, (150, 144, 176), 0, "BarlowSemi-SemiBold.ttf")
        word(im, (cx + 64, w * 0.74), text[2].removeprefix("GI").strip(), 46, ink)
    else:
        x, y, a, t = cx - 88, w * 0.36, 26, 9
        d.rectangle((x - a, y - a, x + a, y + a), fill=ink)
        dark = bits.PATCHES["chip"]
        d.rectangle((x - a + t, y - 14, x + a, y - 5), fill=dark)
        d.rectangle((x - a, y + 5, x + a - t, y + 14), fill=dark)
        word(im, (cx + 24, y), text[0].removeprefix("S").strip(), 56, ink)
        word(im, (cx - 8, w * 0.64), text[1], 56, ink)
    return im.rotate(-90, expand=True).resize((round(w / 2), round(h / 2)), art.Image.LANCZOS)


def plain(w, h, lines, bg, ink, px, turn=0):
    im = art.Image.new("RGB", (w, h), bg)
    for i, s in enumerate(lines):
        word(im, (w / 2, h * (i + 1) / (len(lines) + 1)), s, px, ink)
    return im.rotate(turn, expand=True)


def cone():
    """Paper cone of the loudspeaker with its fine weave."""
    im = art.Image.new("RGB", (320, 320), (44, 43, 46))
    d = art.ImageDraw.Draw(im)
    for i in range(0, 320, 5):
        for j in range(0, 320, 5):
            d.point((i + (j % 2) * 3, j), fill=(70, 68, 72))
            d.point((i + 1 + (j % 2) * 3, j), fill=(58, 56, 60))
    return im


def ribbon():
    im = art.Image.new("RGB", (14 * 14, 16), PATCHES["ribbon"])
    d = art.ImageDraw.Draw(im)
    for i in range(14):
        d.rectangle((i * 14, 0, i * 14 + 1, 15), fill=(150, 148, 158))
    d.rectangle((191, 0, 195, 15), fill=PATCHES["edge"])
    return im


def artwork(a):
    board(f"{a}/oric_board.png")
    keyboard(f"{a}/oric_keyboard.png")
    at = art.Atlas(1536, 1280, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in PATCHES.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    seen = {}
    for _, ref, _, _, n, wide, _, _, text in lay.CHIPS:
        if (text, n) in seen:
            rects[ref] = rects[seen[text, n]]
            continue
        seen[text, n] = ref
        if ref in ("IC4", "IC5", "IC6"):
            put(ref, big_chip(ref, n, text))
            continue
        ink = (196, 196, 190) if wide else (168, 168, 166)
        put(
            ref,
            rotated(
                (15.24 if wide else 7.62) - 2.0,
                n / 2 * 2.54 + 0.3,
                text,
                bits.PATCHES["chip"],
                ink,
                2.1 if wide else 1.6,
            ),
        )
    put("4051", rotated(5.62, 20.6, ("HCF4051BE",), bits.PATCHES["chip"], (168, 168, 166), 1.7))
    red, black, brown, orange, yellow = (188, 40, 36), (26, 24, 24), (104, 60, 34), (214, 104, 40), (222, 186, 60)
    for i, s in enumerate(
        ((brown, black, orange), (red, red, red), (orange, orange, brown), (yellow, (110, 60, 130), red))
    ):
        put(
            f"res{i}",
            strip(
                72,
                16,
                PATCHES["resistor"],
                [(0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.82, (186, 146, 60))],
            ),
        )
    put("diode", strip(72, 16, (178, 70, 54), [(0.66, 0.82, (24, 24, 26))]))
    put("sleeve", strip(64, 64, PATCHES["blue"], [(0.0, 1.0, PATCHES["blue"]), (0.1, 0.9, (54, 92, 178))]))
    put("astec", astec())
    put("cone", cone())
    put("ribbon", ribbon())
    put("xtal", plain(150, 110, ("12.000", "U N I", "84-A"), PATCHES["silver"], (60, 60, 62), 30))
    put("regulator", plain(150, 130, ("TDB", "2905SP", "8328"), PATCHES["transistor"], (176, 176, 172), 32, 90))
    at.im.convert("RGB").save(f"{a}/oric_inside.png")
    return {"in_uv": uv, "in": rects}
