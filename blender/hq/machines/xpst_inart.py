"""Printed matter for the inside of the Dell Dimension XPS T500: boards, chip tops, pressed sheets and labels in one opaque
atlas, `xpst_inside.png`. Boards are drawn by the helpers of dim8100_inart.py from the places in xpst_layout.py.
Serial numbers, dates and owner's marks of single machines are left out."""

import math
import random

import art

from machines import dim8100_inart as base
from machines import dim8100_sheets as sheets
from machines import xpst_layout as lay
from machines.dim8100_inart import mix, sans
from machines.ibm5160_open_art import pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

ZINC = (166, 171, 176)
PAINT = (190, 190, 190)
# fmt: off
base.LOOK.update({"xpsmain": ((22, 66, 48), (52, 112, 82), 6.0), "xpsagp": ((20, 84, 58), (44, 124, 88), 5.6), "xpsmodem": ((22, 92, 62), (46, 128, 92), 5.6)})
COLOURS = {**base.COLOURS, "zinc": ZINC, "zincdark": (116, 121, 126), "psu": PAINT, "guide": (216, 209, 190), "guidedark": (176, 168, 148), "coilcan": (132, 120, 112), "bluecap": (40, 44, 86), "duct": (17, 18, 21),
           "agp": (84, 48, 34), "bga": (18, 74, 58), "wblue": (44, 84, 190), "wbrown": (112, 78, 66), "wpurple": (84, 60, 130), "chrome": (206, 210, 214), "fin": (186, 189, 192), "finwhite": (226, 228, 228), "lid": (184, 187, 190)}
# fmt: on


def metal(y0, y1, z0, z1, k, tint, seed):
    """Pressed sheet with a much finer grain than the helper gives."""
    s = sheets.Sheet(y0, y1, z0, z1, k, tint, seed)
    s.d.rectangle([0, 0, *s.im.size], fill=tint)
    r = random.Random(seed)
    for _ in range(int(s.im.width * s.im.height / 260)):
        x, y, n, v = r.uniform(0, s.im.width), r.uniform(0, s.im.height), r.uniform(3, 9), r.randint(-3, 3)
        s.d.ellipse([x, y, x + n, y + n * r.uniform(0.4, 1)], fill=tuple(c + v for c in tint))
    return s


def cage():
    """Near side of the drive cage, read off U5's square-on frame (places in its pixels) with U1's drives in it."""
    s = metal(*lay.CAGE, 4.4, ZINC, 11)

    def f(x, y):
        return 35 + (2990 - x + (y - 310) * 0.045) / 4.04, 427 - (y - 310) * 0.2615

    def span(x, y, w, h):
        (yb, zb), (ya, za) = f(x - w / 2, y - h / 2), f(x + w / 2, y + h / 2)
        return ya, yb, za, zb

    for x in (2491, 2820):
        s.bead(*span(x, 585, 52, 345), 6)
        for y in (605, 705):
            s.slit(*span(x + (y - 445) * 0.045, y, 24, 13), (34, 37, 40), 1.4)
        s.hole(*f(x, 445), 2.6, 1.6)
    for x, y, drive in (
        (2575, 467, 1),
        (2872, 460, 1),
        (2583, 625, 0),
        (2886, 620, 0),
        (2588, 735, 0),
        (2894, 730, 0),
        (2592, 838, 0),
        (2843, 837, 0),
    ):
        y0, y1, z0, z1 = span(x, y, 52, 40)
        s.slit(y0, y1, z0, z1, (150, 154, 157) if drive else (34, 37, 40), 1.6)
        s.slit(y0 + 1.4, y1 - 1.4, z0 - 0.2, z0 + 1.6, mix(ZINC, (255, 255, 255), 0.25), 0.3)
    for x, y, w, holes in ((2680, 728, 96, (2653, 2698)), (2683, 828, 98, (2660, 2705)), (2942, 823, 100, (2964,))):
        s.bead(*span(x, y, w, 50), 6)
        for u in holes:
            s.hole(*f(u, y - 2), 2.0)
    for u, t in ((2655, "HDD"), (2706, "FDD")):
        s.word(*f(u, 778), t, 4.4, 90)
    s.word(*f(2648, 390), "ALIGN", 4.4, 90)
    a, b = s.at(*f(2646, 320)), s.at(*f(2646, 358))
    s.d.line([a, b], fill=s.dark, width=2)
    x, v = s.at(*f(2923, 335))
    q = [(0, -44), (28, -12), (13, -12), (13, 42), (-13, 42), (-13, -12), (-28, -12)]
    s.d.line([(x + a * 0.9, v + b * 0.9) for a, b in [*q, q[0]]], fill=s.dark, width=3)
    for x, y in ((2950, 335), (2965, 497), (2975, 607)):
        s.slit(*span(x, y, 11, 30), (120, 124, 126), 0.8)
    return s.im


def wall():
    """Fixed side of the case from the open side: two long beads, square and round holes for clips. After R4, U3 and U1."""
    s = metal(*lay.WALL, 3.0, ZINC, 12)

    def f(x, y):  # R4's pixels, scaled by the board's holes
        return 425 - (10.16 + (1413 - y) * 0.3475), 21.5 + 143.5 - (x - 558) * 0.3457

    s.bead(44, 418, 73, 86, 5)
    s.bead(44, 418, 190, 201, 5)
    s.bead(52, 66, 300, 418, 6)
    s.bead(150, 164, 292, 418, 6)
    for x, y in (
        (555, 532),
        (680, 592),
        (915, 522),
        (895, 587),
        (360, 535),
        (360, 598),
        (555, 765),
        (905, 755),
        (175, 865),
        (555, 862),
        (905, 860),
    ):
        y0, z0 = f(x, y)
        s.slit(y0 - 2.6, y0 + 2.6, z0 - 2.4, z0 + 2.4, (30, 33, 36), 0.4)
    for y, z in ((104, 402), (104, 330), (196, 380), (196, 330), (215, 300)):
        s.slit(y - 7, y + 7, z - 6, z + 6, (30, 33, 36), 1)
    for y, z, r in (
        (82, 118, 3.4),
        (118, 268, 3.2),
        (240, 396, 3),
        (300, 330, 2.4),
        (92, 366, 2.4),
        (92, 384, 2.4),
        (270, 250, 4),
    ):
        s.hole(y, z, r, 0.8)
    for y, z in ((226, 262), (226, 150), (380, 262), (380, 60), (230, 40)):
        s.bead(y - 4, y + 4, z - 4, z + 4, 4)
    return s.im


def floor():
    """Bottom of the case from above: right is the front, up the open side; a field of holes of two sizes (U1)."""
    y0, y1, x0, x1 = lay.FLOOR
    s = metal(y0, y1, -x1, -x0, 3.0, (150, 155, 160), 13)
    for j in range(5):
        for i in range(12):
            big = (i + 2 * j) % 5 == 0
            s.hole(92 + i * 7.4 + (j % 2) * 3.7, -66 + j * 7, 2.9 if big else 1.8)
    s.bead(44, 418, 44, 47, 1)
    for y in (208, 300, 372):
        s.bead(y, y + 26, 30, 35, 2)
        s.slit(y + 30, y + 38, 28, 37, (34, 36, 38), 0.6)
    return s.im


def front():
    """Lower front of the frame behind the bezel; no frame shows it, so its pressings are kept few (ESTIMATE)."""
    s = metal(-79, 78, 30.2, 234, 5.0, ZINC, 18)
    s.slit(2, 48, 158, 220, (30, 31, 33), 1.5)  # opening for the small board behind the buttons
    for z in (204, 166):
        a, b = s.at(29, z + 4), s.at(21, z - 4)
        s.d.rectangle([*a, *b], fill=(20, 20, 22))
    for x in (-72, 70):
        for z in (222, 132, 44):
            s.slit(x - 2, x + 2, z - 5, z + 5, (34, 36, 38), 0.4)
    s.bead(-60, 60, 138, 142, 2)
    s.bead(-60, 60, 52, 56, 2)
    for x in (-52, 0, 52):
        for z in (118, 80):
            s.hole(x, z, 2.2)
    return s.im


def psu_side():
    """Painted side of the power supply (U1): folded edge with its notch, twelve slots, the checker's stamp without its date."""
    _, _, y0, y1, z0, z1 = lay.PSU
    s = metal(y0, y1, z0, z1, 6.0, PAINT, 14)
    im = s.im
    im.paste(PAINT, (0, 0, im.width, im.height))
    f = lambda x, y: (y1 - (x - 358) * (y1 - y0) / 878, z1 - (y - 362) * (z1 - z0) / 530)  # noqa: E731
    for x in range(12):
        c = 694 + 37 * x
        (yb, zb), (ya, za) = f(c - 9, 640), f(c + 9, 822)
        s.slit(ya, yb, za, zb, (44, 45, 48), 1.4)
    a, b = s.at(*f(358, 412)), s.at(*f(1236, 430))
    s.d.line([a, b], fill=s.dark, width=3)
    s.d.line([(a[0], a[1] + 4), (b[0], b[1] + 4)], fill=s.light, width=3)
    a, b = s.at(*f(542, 362)), s.at(*f(618, 452))
    s.d.rectangle([*a, *b], fill=(40, 40, 42))
    x, v = s.at(*f(584, 440))
    s.d.pieslice([x - 26, v - 22, x + 26, v + 30], 180, 360, fill=(196, 190, 170))
    for x in (490, 1105):
        (yb, zb), (ya, za) = f(x - 10, 838), f(x + 10, 888)
        s.bead(ya, yb, za, zb, 1.4)
    k, ink = 6.0, (70, 72, 82)
    t = Image.new("RGB", (round(38 * k), round(24 * k)), PAINT)
    d = ImageDraw.Draw(t)
    d.rectangle([3, 3, t.width - 4, t.height - 4], outline=ink, width=3)
    for q in (0.36, 0.66):
        d.line([(3, t.height * q), (t.width - 4, t.height * q)], fill=ink, width=2)
    d.text((t.width / 2, t.height * 0.19), "QC 08 b", font=sans(6 * k), fill=ink, anchor="mm")
    d.text((t.width / 2, t.height * 0.83), "FOXCONN", font=sans(5.4 * k), fill=ink, anchor="mm")
    t = t.rotate(-90, expand=True)
    x, v = s.at(*f(460, 604))
    im.paste(t, (round(x - t.width / 2), round(v - t.height / 2)))
    return im


def beam():
    """Support beam from the open side: long dimple, a row of holes, pressed warning (U5)."""
    y0, y1, z0, z1 = lay.BEAM
    s = metal(y0, y1, z0, z1, 6.0, mix(ZINC, (255, 255, 255), 0.12), 15)
    zm = (z0 + z1) / 2
    f = lambda x: y1 - (x - 1315) * (y1 - y0) / 1750  # noqa: E731
    s.bead(f(1684), f(1597), zm - 4.4, zm + 4.4, 4.4)
    s.hole(f(1754), zm, 3.6, 0.8)
    for i in range(26):
        if i != 2:
            s.hole(f(1699 + 21.5 * i + (12 if i > 2 else 0)), zm, 1.6, 0.5)
    s.word(f(2380), zm, "HANDLE", 8.5, 180)
    s.word(f(2712), zm, "NOT", 8.5, 180)
    s.word(f(2562), zm, "A", 8.5, 180)
    s.hole(f(2605), zm, 4.0, 0.6)
    x, v = s.at(f(2812), zm)
    q = [(-38, -40), (38, -40), (0, 34)]
    for c, o in ((s.light, 2), (s.dark, 0)):
        s.d.line([(x + a + o, v + b + o) for a, b in [*q, q[0]]], fill=c, width=3)
    s.d.line([(x, v - 26), (x, v + 4)], fill=s.dark, width=4)
    a, b = s.at(f(2950), zm + 7), s.at(f(3034), zm - 7)
    s.d.rounded_rectangle([*a, *b], 26, outline=s.dark, width=5)
    s.hole(f(3005), zm, 2.0)
    return s.im


def bracket():
    y0, y1, z0, z1 = lay.BRACKET
    s = metal(y0, y1, z0, z1, 5.0, ZINC, 16)
    s.hole((y0 + y1) / 2 - 8, z1 - 7, 2.0, 1.0)
    s.slit(y1 - 20, y1 - 12, z1 - 5, z1 - 1.5, (40, 42, 44), 0.5)
    s.bead(y0 + 6, y1 - 24, z1 - 15, z1 - 13, 0.8)
    s.hole(y0 + 14, z0 + 5, 1.8, 0.6)
    return s.im


def floppy_side():
    _, _, y0, y1, z0, z1 = lay.FLOPPY_BOX
    s = metal(y0, y1, z0, z1, 6.0, (184, 187, 188), 17)
    s.slit(y1 - 26, y1 - 12, z0 + 3, z0 + 11, (104, 72, 42), 0.4)
    s.slit(y0 + 2, y1 - 2, z0 + 11.6, z0 + 12.4, s.dark, 0.2)
    s.bead(y1 - 34, y1 - 30, z0 + 15, z0 + 19, 0.4)
    s.hole(y1 - 40, z0 + 6, 1.5, 1.0)
    s.hole(y1 - 100, z0 + 6, 1.5, 0.8)
    return s.im


def psu_label(k=7):
    """After the label on the supply of U4 and k7: maker's rows in short, codes and dates left out."""
    im = Image.new("RGB", (96 * k, 60 * k), (214, 216, 220))
    d, ink = ImageDraw.Draw(im), (34, 34, 40)
    t = base.outer.dell(7 * k, ink)
    im.paste(t, (4 * k, 4 * k), t)
    for y, s, mm in ((15, "INPUT: 100-120V~ / 200-240V~   50-60Hz", 2.7), (20, "MAX. TOTAL OUTPUT 200W", 3.2), (26, "+5V   +12V   +3.3V   -5V   -12V   +5V FP", 2.7),
                     (34, "CAUTION: NO SERVICEABLE COMPONENTS INSIDE.", 2.2), (38, "REFER SERVICING TO QUALIFIED PERSONNEL.", 2.2), (44, "ACHTUNG: NUR DURCH FACHPERSONAL OFFNEN.", 2.2)):  # fmt: skip
        d.text((4 * k, y * k), s, font=sans(mm * k, mm > 3), fill=ink)
    for x in (62, 74, 86):
        d.polygon([(x * k, 11 * k), ((x + 4) * k, 4 * k), ((x + 8) * k, 11 * k)], outline=ink, width=4)
    d.line([(66 * k, 6.4 * k), (66 * k, 9 * k)], fill=ink, width=4)
    d.rectangle([2, 2, im.width - 3, im.height - 3], outline=ink, width=2)
    return im


def cpu_side(k=6):
    """Back of the processor's cartridge: black, finely grained; its marking runs along the edge, not here."""
    im = Image.new("RGB", (round(125 * k), round(62 * k)), (33, 33, 36))
    d, r = ImageDraw.Draw(im), random.Random(3)
    for _ in range(5000):
        x, y, v = r.uniform(0, im.width), r.uniform(0, im.height), r.randint(26, 42)
        d.point((x, y), fill=(v, v, v + 2))
    d.rounded_rectangle([5 * k, 6 * k, 120 * k, 54 * k], 4 * k, outline=(48, 48, 52), width=5)
    d.rounded_rectangle([42 * k, 14 * k, 84 * k, 46 * k], 2 * k, outline=(46, 46, 50), width=4)
    return im


def cpu_edge(k=9):
    """Upper edge of the cartridge, the side that looks out of the case: marking in own words, no lot number."""
    im = Image.new("RGB", (round(125 * k), round(8.6 * k)), (34, 34, 37))
    d, ink = ImageDraw.Draw(im), (176, 178, 180)
    d.text((8 * k, 4.3 * k), "500/512/100/2.0V", font=sans(3.0 * k), fill=ink, anchor="lm")
    d.text((62 * k, 4.3 * k), "intel  pentium III", font=sans(3.4 * k, True), fill=ink, anchor="lm")
    return im


def cpu_board(k=6):
    """Contacts of the cartridge's own board, 242 in two rows a side."""
    im = Image.new("RGB", (round(125 * k), round(12 * k)), (24, 92, 64))
    d = ImageDraw.Draw(im)
    for x0, x1 in ((2, 75), (79, 123)):
        for j in range(int(x1 - x0)):
            d.rectangle([(x0 + j + 0.18) * k, 4 * k, (x0 + j + 0.82) * k, 12 * k], fill=(206, 164, 84))
    return im


def dimm(back=False, k=6):
    """168-pin module with eight chips a side; the label is a plain one."""
    w, h = 133.35, 31.8
    im = Image.new("RGB", (round(w * k), round(h * k)), (20, 88, 58))
    d, r = ImageDraw.Draw(im), random.Random(5 + back)
    for _ in range(46):
        x, y = r.uniform(4, 120) * k, r.uniform(3, 26) * k
        d.line([(x, y), (x + 40, y), (x + 60, y + 20)], fill=(38, 116, 80), width=1)
    for i in range(8):
        for j in range(4):
            x = (9.5 + 15 * i + (4 if i > 3 else 0) + 2 * j) * k
            d.rectangle([x, 25 * k, x + 7, 26 * k], fill=(190, 160, 120))
    for x0, x1 in ((3, 13.5), (17, 51), (55.5, 130)):
        for j in range(int((x1 - x0) / 1.27)):
            x = x0 + 1.27 * j
            d.rectangle([(x + 0.18) * k, 28.4 * k, (x + 1.08) * k, h * k], fill=(206, 166, 88))
    return im


def dimm_slot():
    """168-pin socket from above, lying along the board's height."""
    im = sheets.slot(7.2, 140, (34, 34, 37), (92, 74, 48), 70, (110, 92, 62)).copy()
    return im.rotate(90, expand=True)


def approval(k=9):
    """Label of the modem's line module: signs and a blue field; approval numbers and the country's name are left out."""
    im = Image.new("RGB", (52 * k, 34 * k), (216, 217, 219))
    d, ink = ImageDraw.Draw(im), (52, 54, 60)
    d.rectangle([2 * k, 26 * k, 24 * k, 32 * k], fill=(48, 78, 176))
    d.text((13 * k, 29 * k), "APPROVED", font=sans(3 * k, True), fill=(210, 216, 236), anchor="mm")
    for y, s in ((6, "MODEM LINE MODULE"), (11, "FOR CONNECTION TO TELEPHONE"), (15, "NETWORKS WITH TONE DIALLING")):
        d.text((3 * k, y * k), s, font=sans(2 * k), fill=ink, anchor="lm")
    d.ellipse([28 * k, 18 * k, 33 * k, 23 * k], outline=ink, width=4)
    d.text((40 * k, 21 * k), "CE", font=sans(5 * k, True), fill=ink, anchor="mm")
    d.rectangle([38 * k, 4 * k, 48 * k, 12 * k], fill=ink)
    d.rectangle([40 * k, 6 * k, 46 * k, 10 * k], fill=(216, 217, 219))
    return im


def sticker(w, h, k=8, seed=1):
    """Bar code label without a readable number."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (226, 227, 225))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    x = 0.12 * im.width
    while x < 0.88 * im.width:
        n = r.choice((2, 2, 3, 5))
        d.rectangle([x, 0.3 * im.height, x + n, 0.72 * im.height], fill=(44, 44, 48))
        x += n + r.choice((2, 3, 4))
    d.rectangle([0.12 * im.width, 0.12 * im.height, 0.5 * im.width, 0.18 * im.height], fill=(120, 120, 122))
    d.rectangle([0.12 * im.width, 0.82 * im.height, 0.62 * im.width, 0.88 * im.height], fill=(120, 120, 122))
    return im


def card_back(b, extra):
    """Solder side of a card as seen from above, with its labels."""
    im = base.back(b)
    k = im.width / b.w
    for name, x, y, w, h, turn in extra:
        t = sticker(w, h, 8, len(name) + w).resize((round(w * k), round(h * k)))
        t = t.rotate(turn, expand=True)
        im.paste(t, (round((b.w - x) * k - t.width / 2), round((b.h - y) * k - t.height / 2)))
    return im


def wire_ribbon(word):
    """Grey 40-wire ribbon, wire 1 red, with the word that stands on it (U1, U5)."""
    im = Image.new("RGB", (1500, 280), (196, 195, 190))
    d = ImageDraw.Draw(im)
    for i in range(40):
        d.line((0, i * 7, 1500, i * 7), fill=(158, 157, 153), width=2)
        d.line((0, i * 7 + 4, 1500, i * 7 + 4), fill=(212, 211, 206), width=1)
    d.rectangle((0, 0, 1500, 7), fill=(196, 84, 96))
    if word:
        t = art.text(word, "Helvetica Neue", 92, (96, 96, 98), 3)
        im.paste(t, (700, 92), t)
    return im


def cd_rear():
    """Rear of the optical drive from outside: cream plate with one long opening for all the plugs (U1)."""
    k = 8
    im = Image.new("RGB", (146 * k, 41 * k), (150, 152, 153))
    d = ImageDraw.Draw(im)
    box = lambda x0, y0, x1, y1, c: d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], fill=c)  # noqa: E731
    box(1, 16, 145, 40, (206, 200, 182))
    box(4, 24, 141, 37, (24, 24, 26))
    for a, b in ((6, 26), (45, 104), (109, 132)):  # sound, ribbon, power
        box(a, 25.5, b, 35.5, (40, 40, 42))
        box(a + 1.4, 27, b - 1.4, 34, (12, 12, 13))
    for i in range(20):
        for v in (29, 32):
            box(49 + i * 2.54, v, 49.7 + i * 2.54, v + 0.7, (176, 150, 92))
    for i in range(4):
        box(113 + i * 5, 29.5, 114.6 + i * 5, 31.1, (176, 150, 92))
    return im


def pictures():
    disk = sheets.drive_label(
        94,
        62,
        5,
        "HARD DISK DRIVE",
        ("13.6 GB   IDE / ATA", "+5V   +12V", "Warranty void if seal is broken", "Do not cover the breather hole"),
        bars=True,
    )
    # fmt: off
    return {
        "pci": sheets.slot(8.4, 84.8, (228, 222, 200), (110, 70, 56), 60, (120, 104, 84), 0.8), "agp": sheets.slot(8.4, 76, COLOURS["agp"], (24, 14, 11), 66, (120, 84, 56), 0.37),
        "isa": sheets.slot(8.8, 139, (30, 30, 32), (10, 10, 11), 49, (150, 128, 92), 0.63), "slot1": sheets.slot(10, 138, (28, 28, 30), (8, 8, 9), 60, (120, 100, 66), 0.36).rotate(90, expand=True), "dimmslot": dimm_slot(),
        "cage": cage(), "wall": wall(), "floor": floor(), "front": front(), "psu_side": psu_side(), "beam": beam(), "bracket": bracket(), "floppy_side": floppy_side(), "psu_label": psu_label(), "cd_rear": cd_rear(), "laser": sheets.laser(),
        "fan_label": fan_label(), "ribbon": sheets.ribbon(), "ribbon_fd": sheets.ribbon(34, True), "ribbon_cp": sheets.ribbon(16, True), "ribbon_cd": wire_ribbon("CD2"), "ribbon_hd": wire_ribbon("HD1"),
        "cpu_side": cpu_side(), "cpu_edge": cpu_edge(), "cpu_board": cpu_board(), "dimm": dimm(), "dimm_b": dimm(True), "approval": approval(), "sticker": sticker(44, 12), "sticker2": sticker(40, 16, seed=4),
        "cd_label": sheets.drive_label(112, 62, 4, "DVD-ROM DRIVE", ("DC 5V  12V", "CLASS 1 LASER PRODUCT", "Complies with 21 CFR 1040.10")), "disk_label": disk,
    }
    # fmt: on


def fan_label():
    from machines import xpst_labels

    return xpst_labels.fan_label()


def artwork(a):
    bs = lay.boards()
    pics = {b.name: base.board(b) for b in bs}
    main, agp, modem = bs
    pics["xpsmain_b"] = base.back(main)
    pics["xpsagp_b"] = card_back(agp, [("one", 146, 66, 40, 12, 90)])
    pics["xpsmodem_b"] = card_back(modem, [("two", 128, 70, 46, 22, 0)])
    for b in bs:
        for i in b.items:
            if i["kind"] == "box" and i["text"]:
                t = i["text"][0]
                pics[f"ic:{b.name}:{t}"] = chip(t) if t in INTEL else base.chip_top(i)
    pics |= pictures()
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    pics = {n: p.convert("RGB") for n, p in pics.items()}
    w = 4096
    at, used = pack(pics, w, 6000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/xpst_inside.png")
    print("[hq] xpst_inside used", used)
    return {"dim": {"rects": rects, "patch": patch}}


# item in the layout: size, the small line as read in U4's and U5's frames
INTEL = {"443BX": (28, 28, "FW82443BX"), "PIIX4E": (23, 23, "FW82371EB"), "FLASH": (18.4, 9, "E28F008S5")}


def chip(name):
    """Top of an Intel chip: the maker's word large, the type small."""
    w, h, small = INTEL[name]
    k = 14
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["chip"])
    d, ink = ImageDraw.Draw(im), (150, 152, 152)
    w, h = im.size
    if name != "FLASH":
        for x, y in ((0, 0), (w, 0), (0, h), (w, h)):  # corners cut off show the green carrier
            q = 2.4 * k
            d.polygon([(x, y), (x + (q if x == 0 else -q), y), (x, y + (q if y == 0 else -q))], fill=COLOURS["bga"])
    d.text((w * 0.4, h * 0.32), "intel", font=sans(h * (0.17 if w == h else 0.34), True), fill=ink, anchor="mm")
    d.text((w * 0.4, h * 0.62), small, font=sans(h * (0.09 if w == h else 0.2)), fill=ink, anchor="mm")
    return im.rotate(-90) if w == h else im
