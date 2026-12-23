"""Drawn boards, chip prints and labels inside the HP Visualize B160L (art stage, no Blender).

Everything is drawn from the tables of b160l_layout.py; photos were only looked at.  Two pictures: `b160l_boards.png`
(main board, backplane, memory and cache module) and `b160l_inside.png` (chip tops,
labels and flat colours for bits.Kit).  Serial numbers, dates of single units and owners' stickers are left out.
"""

import math
import random

import art
from hp_art import hp_logo
from inside_art import PAD, SILK, Board, approvals, bars, contacts, grey_text, lines, mix, pack, sheet, tight, top, zinc
from machines import b160l_layout as lay

K = 7
BW, BH = 3072, 3072
COLOURS = {
    "shroud": (206, 204, 196), "fanblk": (30, 30, 32), "blade": (40, 40, 43), "yellowzn": (186, 170, 112), "hm": (222, 214, 196), "eisa": (96, 74, 58),
    "simmblk": (38, 38, 48), "violet": (84, 76, 96), "gold2": (206, 178, 96), "ledge": (150, 158, 166), "flat": (232, 234, 234), "round": (142, 142, 150),
    "gasket": (62, 72, 72), "cone": (50, 50, 53), "conecap": (62, 62, 64), "glue": (13, 13, 15), "laser": (240, 222, 40),
    "alu": (196, 200, 202), "capblue": (44, 74, 170), "disk": (188, 190, 188), "cdtop": (176, 178, 172), "knob": (178, 176, 174), "switch": (36, 86, 150), "ledhole": (24, 24, 26),
}  # fmt: skip


def mainboard():
    b = Board(
        lay.BX1 - lay.BX0,
        lay.BY1 - lay.BY0,
        (27, 30, 28),
        lambda x, y: ((x - lay.BX0) * K, (lay.BY1 - y) * K),
        5,
        (84, 94, 52),
        K,
    )
    d, r = b.d, random.Random(4)
    b.fabric(120, dots=0.07)
    green, lime = (92, 116, 52), (150, 196, 58)
    # guard traces round the sound section at the front, and round the frame of the front segment
    for q, w in (([(168, -45), (110, -45), (104, -60), (104, -108)], 5), ([(150, -118), (150, -134), (110, -140), (96, -156), (52, -156)], 9),
                 ([(190, -118), (150, -118)], 9), ([(200, 124), (170, 118), (150, 92), (138, 88)], 4)):  # fmt: skip
        d.line([b.px(*p) for p in q], fill=green, width=w, joint="curve")
    for x0, x1, y0, y1 in ((56, 88, -118, -94), (184, 198, 184, 200)):  # hatched copper
        for i in range(int((x1 - x0) / 1.9)):
            for j in range(int((y1 - y0) / 1.9)):
                if (i + j) % 2:
                    b.rect(x0 + i * 1.9, y0 + j * 1.9, 1.25, 1.25, fill=(196, 190, 110))
    x, y, w, h = lay.GREEN
    b.rect(x, y, w, h, fill=lime)
    for i in range(26):  # bus from the big chip to the memory sockets, bent at 45 degrees
        t = i * 0.62
        p = [(72, 46 - t), (62 - t * 0.4, 46 - t), (40 - t * 0.4, 58 - t * 0.6)]
        d.line([b.px(*q) for q in p], fill=mix(b.mask, green, 0.8), width=2)
    for q in lay.HOLES:
        b.dot(*q, 3.0, (150, 152, 148), (12, 12, 12))
    for ref, q in lay.CHIPS.items():
        b.chip(ref, q, False)
        (x, y, w, h), _, _, _, _, _ = q
        b.word(x - w / 2 - 3.6, y, ref, 1.3, -90)
    for i, (x, y, w, h) in enumerate(lay.TANT):
        b.two(x, y, w, h, w > h)
        b.word(x - max(w, 4) / 2 - 2, y, f"C{(211 + i * 37) % 900}", 1.0, -90)
    for x, y, along in lay.SMD:
        b.two(x, y, 3.0 if along else 1.7, 1.7 if along else 3.0, along, False)
    x, y, w = lay.CPU
    for i in range(20):
        for j in range(20):
            b.dot(x + (i - 9.5) * 2.4, y + (j - 9.5) * 2.4, 0.6, PAD)
    b.rect(x, y, w + 2, w + 2, outline=SILK, width=2)
    for x, y in lay.POSTS:  # brass nuts of the heat sink
        b.dot(x, y, 3.4, (188, 160, 96), (30, 30, 30))
        b.rect(x, y + 5, 2.2, 6, fill=lime)
    for n, xx in enumerate(lay.SIMMS):
        for j in range(72):
            b.dot(xx + (1.3 if j % 2 else -1.3), lay.SIMM_Y[0] + 3 + j * 1.5, 0.36, PAD)
        b.word(xx - 5.6, 44.6, ("0B", "0A", "1B", "1A", "2B", "2A")[n], 3.0, -90)
    for xx, s in zip(lay.CACHES, "AB", strict=True):
        b.word(xx - 5.6, -115.6, s, 3.4, -90)
    for j in range(15):  # places for test plugs, never fitted
        for i in range(3):
            b.dot(12 - j * 1.27, -108.4 - i * 2.2, 0.5, PAD)
            b.dot(-24 - j * 1.27, -114.8 - i * 2.2, 0.5, PAD)
    b.word(*lay.at(-55, -100), "J23", 1.6, -90)
    b.rect(*lay.at(-37, 104), 17, 40, outline=SILK, width=2)
    a = [
        (-41.5, 113),
        (-33.5, 104),
        (-36, 102),
        (-28.5, 98.5),
        (-30.5, 106.5),
        (-32.5, 105),
        (-40.5, 114.5),
        (-41.5, 113),
    ]
    d.line([b.px(*lay.at(p, q - 12)) for p, q in a], fill=SILK, width=3)
    x, y = lay.at(-34, 74.5)
    d.ellipse((*b.px(x - 4.4, y + 4.5), *b.px(x + 4.4, y - 4.5)), outline=SILK, width=2)
    b.word(*lay.at(-34, 74.4), "FVM", 2.0, -90)
    for x, y, w, h, s in (
        (*lay.at(-51, 98), 9, 42, 0),
        (*lay.at(-51, 60), 7.4, 18, 1),
        (*lay.at(-55, 28), 6, 40, 2),
    ):  # paper labels
        b.rect(x, y, w, h, fill=(220, 220, 214))
        if s == 2:
            b.word(x, y, "A4190-66513", 2.5, -90, (40, 40, 42), "Helvetica:bold")
        else:
            t = bars(h * K * 0.88, w * K * 0.42, 3 + s).rotate(-90, expand=True)
            q = b.px(x - w * 0.16, y)
            b.im.paste(t, (round(q[0] - t.width / 2), round(q[1] - t.height / 2)), t)
            b.word(x + w * 0.28, y, "Made in MAL", 1.7, -90, (40, 40, 42))
    logo = hp_logo(34, (150, 152, 140)).rotate(-90, expand=True)
    q = b.px(*lay.at(-55, 52))
    b.im.paste(logo, (round(q[0] - 17), round(q[1] - logo.height / 2)), logo)
    for y, s in ((-15, "ROM 0"), (-35, "EEPROM 0"), (-56, "EEPROM 1"), (-77, "ROM 1")):
        b.word(*lay.at(86.4, y), s, 1.6, -90)
    b.word(*lay.at(120, -181), "MIC IN & MUTE", 1.3, -90)
    b.word(*lay.at(53, -199), "SAFETY", 1.6, -90)
    b.word(*lay.at(78, 40), "SCSI", 1.4, -90)
    x, y, w, h = lay.HEADER
    b.rect(x, y, w + 2, h + 6, outline=SILK, width=2)
    for i in range(60):  # vias in loose rows
        xx, yy = r.uniform(-60, 190), r.uniform(-120, 200)
        for j in range(r.randint(3, 9)):
            b.dot(xx, yy + j * 1.6, 0.38, (150, 150, 120), (24, 24, 22))
    return b.im


def backplane():
    (y0, y1), (z0, z1) = lay.PLANE_Y, lay.PLANE_Z
    b = Board(
        y1 - y0, z1 - z0, (30, 88, 52), lambda y, z: ((y1 - y) * K, (z1 - z) * K), 41, (96, 150, 90), K
    )  # seen from -x
    b.fabric(80, dots=0.16)
    b.chip("U1", ((26, 78, 26, 26), "qfp", 40), False)
    for i in range(26):
        b.two(98 - i * 5.2, 20 + (i % 3) * 5, 1.8, 3.2, 0, False)
    b.rect(-100, 84, 30, 6, fill=(222, 222, 216))
    t = bars(26 * K, 3 * K, 12)
    q = b.px(-100, 84)
    b.im.paste(t, (round(q[0] - t.width / 2), round(q[1] - t.height / 2)), t)
    return b.im


def module(w, h, chips, seed, mask):
    """Memory or cache board, contacts at the bottom: chips are (x, y, w, h) from its lower left corner."""
    b = Board(w, h, mask, lambda x, y: (x * K, (h - y) * K), seed, (110, 146, 84), K)
    b.fabric(18, dots=0.12)
    for i in range(int((w - 8) / 1.5)):
        b.rect(4.8 + i * 1.5, 1.9, 0.95, 3.2, fill=(206, 176, 104))
    for q in chips:
        b.chip("", (q, "soh" if q[2] < q[3] else "sov", 14), False)
    return b.im


def boards(a):
    im, out = art.Image.new("RGB", (BW, BH), (34, 60, 44)), {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / BW, 1 - (y + pic.height) / BH, (x + pic.width) / BW, 1 - y / BH)

    x = 0
    for name, pic in (
        ("main", mainboard()),
        ("plane", backplane().rotate(90, expand=True)),
    ):
        put(name, pic, x, 0)
        x += pic.width + 8
    x0 = x
    put("simm", module(108, 34, SIMM, 7, (30, 82, 50)).rotate(90, expand=True), x0, 0)
    put("cache", module(132, 36, CACHE, 8, (34, 40, 32)).rotate(90, expand=True), x0 + 244, 0)
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(((112, 118, 74), (40, 46, 36))):  # sawn edge of a board, its underside
        d.rectangle((x0 + i * 40, 1000, x0 + 30 + i * 40, 1030), fill=c)
        out[("edge", "under")[i]] = ((x0 + 15 + i * 40) / BW, 1 - 1015 / BH)
    im.save(f"{a}/b160l_boards.png")
    return out


SIMM = [(10 + 11.0 * i, 17, 7.4, 17) for i in range(4)] + [(65 + 11.0 * i, 17, 7.4, 17) for i in range(4)]
CACHE = [(22, 18, 14, 20), (52, 18, 14, 20), (80, 18, 14, 20), (110, 18, 14, 20)]


# --- labels -------------------------------------------------------------------


def cpu(k=12):
    """PA-7300LC: violet ceramic with a gilt lid, chip capacitors in its four edges."""
    im, d = sheet(51, 51, k, (62, 54, 84))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(88, 80, 112), width=5)
    for i in range(38):
        for q in (2.0, 3.2):  # gilt dots along the outer edge
            d.ellipse(
                ((51 - q) * k - 3, (3 + i * 1.22) * k - 3, (51 - q) * k + 3, (3 + i * 1.22) * k + 3),
                fill=(196, 178, 120),
            )
    d.rectangle((9.4 * k, 11.0 * k, 39.0 * k, 40.6 * k), fill=(178, 148, 72))
    for i in range(27):  # soft sheen over the lid
        q = 10.6 + i
        d.rectangle(
            (10.6 * k, (q + 1.4) * k, 37.8 * k, (q + 2.5) * k),
            fill=mix((214, 188, 108), (238, 220, 160), abs(math.sin(i * 0.16))),
        )
    for x, y, w, h in ((16, 5.6, 17, 2.4), (16, 44.0, 17, 2.4), (4.2, 17, 2.2, 17), (43.4, 17, 2.2, 17)):
        d.rectangle((x * k, y * k, (x + w) * k, (y + h) * k), outline=(196, 178, 120), width=2)
        for i in range(5):
            t = 1.4 + i * 3.4
            q = (x + t, y + 0.4, x + t + 1.4, y + 2.0) if w > h else (x + 0.3, y + t, x + 1.9, y + t + 1.4)
            d.rectangle([v * k for v in q], fill=(126, 88, 66))
    for y, s in ((1.4, "1FE4-0001 SINGAPORE"), (47.2, "")):
        d.rounded_rectangle((12 * k, y * k, 38 * k, (y + 3.2) * k), 18, fill=(226, 226, 226))
        if not s:  # second strip: digits that no frame resolves
            grey_text(d, 15 * k, (y + 1.1) * k, 20 * k, 1, 1.3 * k, (90, 90, 110), 3)
            continue
        t = tight(s, 2.0 * k, (40, 40, 60), "Helvetica:bold", 23 * k)
        im.paste(t, (round(25 * k - t.width / 2), round((y + 0.8) * k)), t)
    return im.rotate(-90, expand=True)


def warning(k=12):
    im, d = sheet(24, 27, k, (238, 186, 34))
    im2, d = sheet(27, 24, k, (238, 186, 34))
    t = tight("WARNING", 3.4 * k, (30, 28, 20), "Helvetica:bold", 21 * k)
    im2.paste(t, (round(13.5 * k - t.width / 2), round(1.2 * k)), t)
    rows = [
        "Replace cell with the same",
        "3 V lithium type only.",
        "Use of another cell may",
        "present a risk of fire",
        "or explosion.",
        "See the owner's manual for",
        "safety instructions.",
    ]
    lines(im2, 2 * k, 6 * k, rows, 1.75 * k, (40, 36, 24), 23 * k, 1.4, "Helvetica:bold")
    return im2.rotate(-90, expand=True)


def psu_warning(k=8):
    im, d = sheet(66, 74, k, (240, 214, 36))
    d.polygon([(6 * k, 13 * k), (11 * k, 4 * k), (16 * k, 13 * k)], outline=(24, 24, 24), width=5)
    d.line((11.4 * k, 6.6 * k, 10.2 * k, 9.6 * k, 11.8 * k, 9.4 * k, 10.6 * k, 12 * k), fill=(24, 24, 24), width=4)
    y = 4.0
    for i, (s, n) in enumerate((("WARNING", 3), ("ATTENTION", 4), ("ACHTUNG", 4), ("ATTENZIONE", 4), ("CUIDADO", 4))):
        t = tight(s, 3.0 * k, (24, 24, 24), "Helvetica:bold")
        x = 20 if i == 0 else 4
        im.paste(t, (round(x * k), round(y * k)), t)
        grey_text(d, x * k, (y + 4.6) * k, (62 - x) * k, n, 1.5 * k, (60, 54, 24), 31 + i)
        y += 4.6 + n * 2.2 + 1.4
    return im


def psu_rating(k=9):
    ink = (34, 34, 38)
    im, d = sheet(62, 58, k, (232, 232, 230))
    d.polygon([(3 * k, 11 * k), (9 * k, 2 * k), (15 * k, 11 * k)], fill=ink)
    d.ellipse((6.4 * k, 6 * k, 11.6 * k, 10 * k), outline=(232, 232, 230), width=6)
    approvals(im, 21 * k, 3.4 * k, 6 * k, ink)
    mono = "Courier New:bold"
    lines(im, 3 * k, 13 * k, ["DELTA ELECTRONICS, INC."], 3.6 * k, ink, 48 * k, spec=mono)
    lines(im, 3 * k, 17.4 * k, ["MODEL : DPS-200QB A", "REV: 03"], 2.2 * k, ink, spec=mono)
    lines(im, 17 * k, 24.4 * k, ["HP P/N:"], 2.6 * k, ink, spec=mono)
    t = bars(24 * k, 3.6 * k, 61)
    im.paste(t, (32 * k, round(23.6 * k)), t)
    lines(im, 34 * k, 28 * k, ["0950-3021"], 2.6 * k, ink, spec=mono)
    rows = ["AUTORANGING INPUT", "100-120V/200-240V ~ 47-66Hz  5.0A.", "MAX. OUTPUT 200W."]
    lines(im, 3 * k, 33.4 * k, rows, 2.7 * k, ink, 57 * k, spec=mono)
    rows = [
        "(TOTAL OUTPUT CURRENT ON +5V & +3.3V: 47A MAX.)",
        "OUTPUT  +5V / 22Amax,   +3.3V / 32Amax,",
        "       +12V / 3.5Amax,  +5VST / 0.1A,",
        "       -12V / 0.5A",
    ]
    lines(im, 3 * k, 44.6 * k, rows, 2.2 * k, ink, 56 * k, spec=mono)
    return im


def howto(k=6):
    """White instruction label of the storage tray's cover: five small drawings with numbered arrows."""
    w, h = 356, 78
    ink = (52, 54, 58)
    im, d = sheet(w, h, k, (232, 233, 234))

    def pl(pts, c=ink, wd=3, fill=None):
        q = [(x * k, y * k) for x, y in pts]
        if fill:
            d.polygon(q, fill=fill)
        d.line([*q, q[0]], fill=c, width=wd, joint="curve")

    def arrow(x0, y0, x1, y1):
        a = math.atan2(y1 - y0, x1 - x0)
        d.line((x0 * k, y0 * k, x1 * k, y1 * k), fill=(20, 20, 22), width=round(1.3 * k))
        t = [(x1 + 3.4 * math.cos(a), y1 + 3.4 * math.sin(a))]
        t += [(x1 + 2.0 * math.cos(a + s * 1.9), y1 + 2.0 * math.sin(a + s * 1.9)) for s in (-1, 1)]
        d.polygon([(x * k, y * k) for x, y in t], fill=(20, 20, 22))

    def num(n, x, y):
        d.ellipse(((x - 3.2) * k, (y - 3.2) * k, (x + 3.2) * k, (y + 3.2) * k), outline=ink, width=3)
        t = tight(str(n), 3.8 * k, ink)
        im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)

    heads = (
        ("TOP COVER", "REMOVAL"),
        ("DISK DRIVE", "REMOVAL"),
        ("MEMORY RETAINER", "REMOVAL"),
        ("FLOPPY CABLE", "REMOVAL"),
        ("SYSTEM BOARD", "REMOVAL"),
    )
    for i, rows in enumerate(heads):
        c = 38 + i * 70
        for j, s in enumerate(rows):
            t = tight(s, 4.0 * k, ink, "Helvetica:bold:italic" if i == 0 else "Helvetica:bold")
            im.paste(t, (round(c * k - t.width / 2), round((5 + j * 5) * k)), t)
        light, grey = (246, 246, 246), (150, 152, 156)
        if i == 0:
            pl([(c - 22, 44), (c - 8, 34), (c + 26, 58), (c + 14, 70)], fill=light)
            pl([(c - 22, 44), (c + 14, 70), (c + 14, 73), (c - 22, 50)], fill=light)
            arrow(c - 32, 58, c - 25, 52)
            num(1, c - 33, 64)
            arrow(c + 4, 32, c - 4, 38)
            num(1, c + 9, 27)
            arrow(c - 16, 34, c - 16, 26)
            num(2, c - 22, 27)
        elif i == 1:
            pl([(c - 24, 50), (c + 2, 34), (c + 26, 44), (c, 64)], fill=light)
            pl([(c - 24, 50), (c, 64), (c, 71), (c - 24, 57)], fill=light)
            pl([(c, 64), (c + 26, 44), (c + 26, 50), (c, 71)], fill=grey)
            arrow(c + 10, 44, c + 2, 49)
            num(1, c + 15, 40)
            arrow(c - 4, 38, c - 4, 29)
            num(2, c - 10, 28)
            arrow(c - 32, 64, c - 26, 60)
            num(1, c - 33, 70)
        elif i == 2:
            pl([(c - 16, 34), (c + 12, 26), (c + 28, 40), (c + 28, 60), (c + 2, 48)], fill=light)
            pl([(c - 28, 56), (c - 2, 38), (c + 12, 50), (c - 12, 70)], fill=grey)
            for q in (0.3, 0.65):
                d.line(
                    ((c - 28 + 16 * q) * k, (56 + 14 * q) * k, (c - 2 + 14 * q) * k, (38 + 12 * q) * k),
                    fill=ink,
                    width=4,
                )
            arrow(c + 14, 32, c + 6, 38)
            num(1, c + 20, 30)
            arrow(c + 18, 54, c + 24, 60)
            num(1, c + 30, 66)
            arrow(c + 6, 68, c - 2, 73)
            num(2, c + 12, 67)
        elif i == 3:
            pl([(c - 8, 28), (c + 14, 26), (c + 16, 50), (c - 4, 56)], fill=light)
            for q in range(8):
                d.line(
                    ((c - 3 + q * 2.4) * k, (51 - q * 0.6) * k, (c - 3 + q * 2.4) * k, (56 - q * 0.6) * k),
                    fill=ink,
                    width=2,
                )
            pl([(c - 16, 62), (c + 18, 52), (c + 22, 56), (c - 10, 69)], fill=grey)
            arrow(c - 14, 56, c - 14, 47)
            num(1, c - 20, 54)
            arrow(c + 24, 50, c + 24, 41)
            num(1, c + 30, 46)
            arrow(c + 4, 36, c + 4, 28)
            num(2, c - 14, 32)
        else:
            pl([(c - 30, 38), (c - 14, 30), (c + 20, 48), (c + 4, 58)], fill=light)
            pl([(c - 26, 56), (c + 2, 60), (c + 30, 46), (c + 30, 56), (c + 4, 71), (c - 26, 60)], fill=light)
            arrow(c - 2, 44, c - 10, 38)
            num(2, c + 6, 42)
            arrow(c - 8, 66, c - 16, 71)
            num(3, c - 2, 68)
            arrow(c + 22, 64, c + 28, 69)
            num(1, c + 32, 62)
    return im


def disk_label(k=8):
    ink = (30, 30, 34)
    im, d = sheet(66, 90, k, (234, 234, 232))
    g = hp_logo(round(9 * k), ink)
    im.paste(g, (3 * k, 4 * k), g)
    lines(im, 18 * k, 4 * k, ["HEWLETT", "PACKARD"], 4.0 * k, ink, spec="Helvetica:bold")
    lines(im, 3 * k, 16 * k, ["SCSI DISK DRIVE"], 3.3 * k, ink, 60 * k, 1.5, "Helvetica:bold")
    for y, w, s in ((29, 46, 1), (39, 58, 2)):
        t = bars(w * k, 6 * k, 70 + s)
        im.paste(t, (3 * k, y * k), t)
    d.line((0, 49 * k, im.width, 49 * k), fill=ink, width=4)
    approvals(im, 4 * k, 52 * k, 6 * k, ink)
    d.rectangle((3 * k, 62 * k, 40 * k, 86 * k), outline=ink, width=3)
    for i in range(6):
        for j in range(2):
            d.ellipse(((8 + i * 5) * k, (68 + j * 6) * k, (10 + i * 5) * k, (70 + j * 6) * k), fill=ink)
    grey_text(d, 43 * k, 62 * k, 20 * k, 9, 1.5 * k, (80, 80, 84), 14)
    return im


def small_label(w, h, rows, seed, k=10, bg=(228, 226, 214)):
    im, d = sheet(w, h, k, bg)
    t = bars(w * k * 0.84, h * k * 0.26, seed)
    im.paste(t, (round(w * k * 0.08), round(h * k * 0.1)), t)
    lines(im, w * k * 0.08, h * k * 0.44, rows, min(h * k * 0.16, 3.4 * k), (36, 36, 40), w * k * 0.84)
    return im


def ribbon(n, pitch, base, edge, k=14):
    """Across a flat cable of round wires, one of them red."""
    im = art.Image.new("RGB", (round(n * pitch * k), 8))
    d = art.ImageDraw.Draw(im)
    for x in range(im.width):
        t = (x / (pitch * k)) % 1
        q = math.sin(math.pi * min(1, t * 1.02)) ** 0.6
        c = edge if x < pitch * k else base
        d.line((x, 0, x, 8), fill=mix(tuple(round(v * 0.42) for v in c), c, q))
    return im


def hm(n, rows=5, k=9):
    """Face of a 2 mm backplane connector: square holes in blocks of five."""
    im, d = sheet(rows * 2 + 2, n * 2, k, COLOURS["hm"])
    for i in range(n):
        for j in range(rows):
            x, y = 2 + j * 2, 1 + i * 2
            d.rectangle(((x - 0.45) * k, (y - 0.45) * k, (x + 0.45) * k, (y + 0.45) * k), fill=(92, 84, 70))
        if i % 5 == 4:
            d.line((0, (i + 1) * 2 * k, im.width, (i + 1) * 2 * k), fill=(170, 160, 140), width=3)
    return im


def battery(k=14):
    im, d = sheet(24, 24, k, (180, 182, 180))
    for i, g in enumerate((206, 188, 200)):
        q = i * 1.4
        d.ellipse((q * k, q * k, (24 - q) * k, (24 - q) * k), fill=(g, g, g - 2))
    t = tight("+", 5 * k, (110, 110, 112))
    im.paste(t, (round(12 * k - t.width / 2), round(4 * k)), t)
    return im


def rom(s, k=13):
    im = top(14, 11.4, [], 0, "plcc", k)
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.6 * k, 1.2 * k, 12.4 * k, 10.2 * k), fill=(232, 230, 206))
    t = art.Image.new("RGBA", (9 * k, 10 * k), (0, 0, 0, 0))
    lines(t, 6, 8, [s], 2.2 * k, (50, 50, 50), 8 * k)
    t = t.rotate(-90, expand=True)
    im.paste(t, (2 * k, round(1.4 * k)), t)
    return im


def speaker_plate(k=8):
    """Yellow-chromated front plate of the loudspeaker, rosy towards its edges, with four holes (c21)."""
    w, h = 45.6, 66
    im = art.Image.new("RGB", (round(w * k), round(h * k)))
    px = im.load()
    for i in range(im.width):
        for j in range(im.height):
            x, y = i / im.width * 2 - 1, j / im.height * 2 - 1
            e = max(abs(x), abs(y)) ** 6
            q = 0.5 + 0.5 * math.sin(x * 5 + y * 4 + 2 * math.sin(y * 3))
            px[i, j] = mix(mix((182, 164, 100), (150, 152, 98), q), (176, 118, 104), min(1, e * (0.35 + 0.65 * q)))
    d = art.ImageDraw.Draw(im)
    for x in (4.1, w - 4.1):
        for y in (4.4, h - 4.0):
            d.ellipse(((x - 2) * k, (y - 1.9) * k, (x + 2) * k, (y + 1.9) * k), fill=(26, 26, 28))
            d.ellipse(((x - 1.0) * k, (y - 0.3) * k, (x + 1.0) * k, (y + 1.6) * k), fill=(168, 168, 162))
    return im


def drive_strip(k=8):
    """White strip on the CD-ROM drive's lid: cells and jumper dots only, its print cannot be read in c85."""
    im, d = sheet(82, 14, k, (232, 232, 228))
    for i in range(4):
        x = (3 + i * 20) * k
        d.rectangle((x, 3 * k, x + 15 * k, 9 * k), outline=(90, 90, 94), width=2)
        for j in range(5):
            d.ellipse((x + (2 + j * 2.6) * k, 5.4 * k, x + (3 + j * 2.6) * k, 6.4 * k), fill=(60, 60, 64))
    grey_text(d, 3 * k, 10.6 * k, 70 * k, 1, 1.3 * k, (110, 110, 112), 5)
    return im


def open_art(a):
    zinc(f"{a}/b160l_zinc.png")
    pics = [("cpu", cpu()), ("warning", warning()), ("psu_warn", psu_warning()), ("psu_rating", psu_rating()), ("howto", howto()),
            ("disk", disk_label()), ("spkplate", speaker_plate()), ("cdstrip", drive_strip()), ("battery", battery())]  # fmt: skip
    for ref, (q, kind, _, _, rows, turn) in lay.CHIPS.items():
        if ref in lay.ROMS:
            continue
        if rows and rows[0] == "hp":
            im = top(q[2], q[3], ["", "", *rows[1:]], turn, kind, 13)
            g = hp_logo(70, (176, 176, 172))
            im.paste(g, (round(im.width * 0.12), round(im.height * 0.16)), g)
        else:
            im = top(q[2], q[3], rows, turn, kind, 10)
        pics.append((ref, im))
    pics += [("rom0", rom("ROM 0")), ("rom1", rom("EEPROM 1"))]
    pics += [("hm50", hm(50)), ("hm25", hm(25)), ("grey", ribbon(50, 1.27, (158, 158, 166), (150, 60, 58)))]
    pics.append(("simmslot", contacts(112, 6.4, 72, 1.5, COLOURS["simmblk"], 3.4, k=7).rotate(90, expand=True)))
    pics.append(("cacheslot", contacts(122, 6.4, 78, 1.5, (222, 218, 204), 3.4, k=7).rotate(90, expand=True)))
    pics.append(("pcislot", contacts(85, 8, 60, 1.27, (226, 224, 214), 3.6, k=7)))
    pics.append(("eisaslot", contacts(128, 9, 90, 1.27, COLOURS["eisa"], 3.8, k=7)))
    pics.append(("gscslot", contacts(62, 8, 40, 1.27, (30, 30, 33), 3.6, k=7)))
    pics.append(
        ("cdlabel", small_label(60, 40, ["HEWLETT PACKARD", "CD-ROM DRIVE  SCSI-2", "CLASS 1 LASER PRODUCT"], 81))
    )
    uv, rects = pack(pics, f"{a}/b160l_inside.png", (3072, 2560), COLOURS)
    return {"in_uv": uv, "in": rects, "boards": boards(a)}
