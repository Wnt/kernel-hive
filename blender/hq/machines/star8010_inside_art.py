"""Printed things inside the 8010's cabinet: drawn, never taken from a photo (art stage, no Blender)."""

import random

import art
import inside_art as ia
from machines import star8010_layout as lay
from machines import star8010_sa850 as sa

K = 3.5  # pixels a millimetre on the big boards

EXTRA = {
    "frame": (45, 42, 41), "gold": (188, 152, 78), "goldbar": (206, 172, 92), "steel": (166, 168, 168), "tinplate": (168, 170, 170), "alu": (172, 174, 174),
    "finger": (196, 154, 70), "ejector": (30, 30, 32), "opt_edge": (92, 92, 52), "green_edge": (74, 108, 78), "plug": (150, 148, 142), "nylon": (222, 222, 212),
    "wwhite": (216, 210, 196), "wviolet": (92, 52, 112), "worange": (214, 84, 34), "wgrey": (128, 128, 130), "wbrown": (92, 58, 40), "wlblue": (108, 150, 196),
    "lug": (212, 164, 40), "bluecap": (40, 110, 190), "rpack": (214, 142, 40), "rblue": (34, 56, 160), "teal": (44, 128, 122), "tanres": (176, 118, 74),
    "winding": (206, 120, 44), "varnish": (150, 78, 34), "cast": (158, 159, 157), "casting": (206, 206, 204), "j1": (176, 60, 38), "smokeglass": (206, 214, 214), "matt": (24, 24, 25),
    "header": (28, 28, 30), "tie": (208, 208, 200), "yellow": (232, 206, 40), "lam": (92, 88, 84), "lamdark": (66, 63, 60), "motor": (62, 64, 68), "belt": (38, 34, 32), "foamdark": (62, 42, 34),
}  # fmt: skip
INK, WHITE = (26, 26, 28), (226, 226, 220)


def lines(im, x, y, rows, px, ink, step=1.3, spec="Helvetica", w=None):
    ia.lines(im, x, y, rows, px, ink, w, step, spec)


def centred(im, cx, y, s, px, ink, spec="Helvetica"):
    t = ia.tight(s, px, ink, spec)
    im.paste(t, (round(cx - t.width / 2), round(y)), t)


# --- the six boards ---------------------------------------------------------------


def board(name):
    mask, copper, heads = lay.BOARDS[name]
    b = ia.Board(
        lay.LONG, lay.HIGH, mask, lambda u, z: (u * K, (lay.HIGH - z) * K), len(name) * 7 + ord(name[0]), copper, K
    )
    b.fabric(900 if lay.chips(name) else 700, 2.54, 0.34)
    pale = ia.mix(mask, (0, 0, 0), 0.25)
    for u, z, pins, _, _ in lay.chips(name):
        ln, wide, span = lay.body(pins)
        b.rect(u, z, ln, wide, fill=pale)
        for i in range(pins // 2):
            for s in (-1, 1):
                b.dot(u + (i - (pins / 2 - 1) / 2) * 2.54, z + s * span / 2, 0.75, ia.PAD)
    for u, z, up, _ in lay.small(name):
        for s in (-1, 1):
            b.dot(u + (0 if up else s * 6.3), z + (s * 6.3 if up else 0), 0.7, ia.PAD)
    for z0, z1, n in heads:
        for i in range(n // 2):
            for s in (0, 1):
                b.dot(16.4 + 2.54 * s, (z0 + z1) / 2 + (i - (n / 2 - 1) / 2) * 2.54, 0.75, ia.PAD)
    words = {"IOP": [(120, 262, "IOP", 4.6)], "OPT": [(156, 33, "OPT A/W 140P11870A", 4.4)], "CP": [(47, 255, "CP", 4.2), (44, 248, "A/W 140P12069A", 3.6)],
             "HSIO": [(26, 225, "HSIO", 4.2)]}.get(name, [])  # fmt: skip
    for u, z, s, mm in words:
        b.word(u, z, s, mm, 90 if name == "HSIO" else 0)
    for i, q in enumerate(heads):
        b.word(
            22, q[1] - 3, {"IOP": "P11 P12 P13 P14", "OPT": "P21 P22", "HSIO": "P41 P42 P43"}[name].split()[i], 3.2, 90
        )
    d, w = b.d, b.im.width
    for i in range(90):  # plated holes along the fingers, then the fingers in two blocks with the slot between
        z = 4 + 2.92 * i
        if 128 < z < 143:
            continue
        for s in (0, 1):
            b.dot(368.5 + 2.4 * s, z + 1.46 * s, 0.8, (196, 176, 110), (30, 40, 30))
    d.rectangle((371.8 * K, 0, w, b.im.height), fill=mask)
    for z0, z1 in ((6, 128), (144, 265)):
        for i in range(int((z1 - z0) / 2.54)):
            b.rect(376.8, z0 + 1.3 + i * 2.54, 8.4, 1.7, fill=EXTRA["finger"])
    b.d.rectangle((371.8 * K, (lay.HIGH - 142) * K, w, (lay.HIGH - 130) * K), fill=(12, 12, 12))
    return b.im


def solder_side():
    b = ia.Board(lay.LONG, lay.HIGH, (30, 66, 42), lambda u, z: (u * 2.5, (lay.HIGH - z) * 2.5), 5, (96, 150, 112), 2.5)
    b.fabric(420, 2.54, 0.2)
    r = random.Random(3)
    for i in range(11):
        for j in range(17):
            u, z = 48 + 29 * i, 14 + 15 * j
            for q in range(r.choice((7, 8, 10))):
                for s in (-1, 1):
                    b.dot(u + q * 2.54, z + s * 3.8, 0.75, (186, 190, 184))
    return b.im


def legs():
    """Twenty legs over the board: each chip takes as many as it has on a side."""
    k = 10
    im, d = ia.sheet(50.8, 3.4, k, (26, 38, 30))
    for i in range(20):
        x = (i * 2.54 + 1.27) * k
        d.rectangle((x - 7, 0, x + 7, 15), fill=(190, 190, 184))
        d.rectangle((x - 3, 15, x + 3, 34), fill=(172, 172, 166))
    return im


def chip_name(pins, col, text):
    return "c_" + "_".join([str(pins), col, *text])


def tops():
    out = {}
    for n in lay.SLOTS:
        for _, _, pins, col, text in lay.chips(n):
            key = chip_name(pins, col, text)
            if col in "ob" or key in out:
                continue
            ln, wide, _ = lay.body(pins)
            if col == "w":  # white label on a programmed chip: its number is hand-written, so left off
                im = ia.top(ln, wide, [], 0, "soh", 8)
                art.ImageDraw.Draw(im).rectangle((21, 6, im.width - 21, im.height - 6), fill=(222, 222, 214))
            else:
                im = ia.top(ln, wide, text, 0, "soh", 8)
            out[key] = im
    return list(out.items())


# --- mains distribution board -------------------------------------------------------


def ac_board():
    x, y0, y1, z0, z1 = lay.AC
    k = 7
    im, d = ia.sheet(y1 - y0, z1 - z0, k, (24, 104, 70))
    lit, yel = (108, 178, 138), (214, 200, 60)

    def p(y, z):
        return ((y - y0) * k, (z1 - z) * k)

    def run(*pts):
        d.line([p(*q) for q in pts], fill=lit, width=17, joint="curve")

    run((120, 440), (120, 428), (132, 420), (132, 404), (120, 396))
    run((184, 428), (166, 412), (166, 400), (159, 392))
    run((132, 386), (152, 386), (159, 392))
    run((205, 432), (240, 432), (247, 426))
    run((272, 428), (290, 428), (290, 396), (280, 388))
    run((190, 450), (150, 450), (142, 444))
    d.ellipse((*p(156, 449), *p(170, 435)), outline=yel, width=7)
    d.line([p(165, 446.5), p(161, 442), p(165, 442.4), p(160.5, 437)], fill=yel, width=7)
    for i, y in enumerate(lay.FUSES):
        d.rectangle((*p(y - 4, 417), *p(y + 4, 380)), outline=ia.mix((24, 104, 70), yel, 0.4), width=2)
        lines(im, *p(y + 5.5, 402), [f"F{i + 1}", "250V"], 14, yel)
    for n, (y, across, _) in lay.AC_PLUGS.items():
        lines(im, *p(y - 3, 453.5), [n], 14, yel)
        w = across * 5.6 / 2 + 4
        d.rectangle((*p(y - w, 449), *p(y + w, 424)), outline=yel, width=2)
    t = ia.tight(
        "FOR CONTINUED PROTECTION AGAINST FIRE REPLACE ONLY WITH SAME TYPE AND RATING OF FUSE",
        15,
        yel,
        "Helvetica:bold",
        126 * k,
    )
    im.paste(t, (round(51 * k), round(71.5 * k)), t)
    for y, z in ((85, 381), (311, 381)):
        a, b = p(y, z)
        d.ellipse((a - 9, b - 9, a + 9, b + 9), fill=(170, 172, 160), outline=(20, 40, 30), width=4)
    return im


# --- power supply -----------------------------------------------------------------------


def chromate(w, h, k, seed, base=(214, 194, 124)):
    """Yellow chromate on steel: clouds of gold, olive, rose and green with rolling marks."""
    r = random.Random(seed)
    tints = [
        (222, 200, 126),
        (202, 190, 122),
        (216, 180, 132),
        (192, 188, 128),
        (232, 212, 144),
        (208, 172, 130),
        base,
        base,
    ]
    im = art.Image.new("RGB", (9, 14))
    im.putdata([r.choice(tints) for _ in range(9 * 14)])
    im = im.resize((round(w * k), round(h * k)), art.Image.BICUBIC)
    d = art.ImageDraw.Draw(im, "RGBA")
    for _ in range(round(w * h / 60)):
        x, y, n = r.uniform(0, im.width), r.uniform(0, im.height), r.uniform(10, 90)
        d.line((x, y, x + r.uniform(-3, 3), y + n), fill=(255, 246, 210, r.randint(8, 34)), width=1)
    return im


def danger(k):
    im, d = ia.sheet(29, 33, k, (232, 230, 220))
    d.ellipse((3 * k, 2 * k, 26 * k, 25 * k), fill=INK)
    d.ellipse((5 * k, 4 * k, 24 * k, 23 * k), fill=EXTRA["yellow"])
    d.polygon(
        [
            (a * k, b * k)
            for a, b in (
                (16.6, 5.6),
                (11, 13.6),
                (14.4, 13.4),
                (12.6, 18.6),
                (11.2, 18.2),
                (13.2, 22),
                (16, 18.8),
                (14.4, 18.8),
                (17.6, 11.6),
                (14.4, 11.9),
            )
        ],
        fill=INK,
    )
    centred(im, 14.5 * k, 27.6 * k, "DANGER", 2.7 * k, INK, "Helvetica:bold")
    return im


def psu_plate():
    y0, y1, z0, z1 = lay.PSU_PLATE
    k = 4.5
    im = chromate(y1 - y0, z1 - z0, k, 4)
    d = art.ImageDraw.Draw(im)

    def p(y, z):
        return ((y - y0) * k, (z1 - z) * k)

    im.paste(danger(k), tuple(round(v) for v in p(488.7, 511)))
    # the maker's label; its serial number and date are left off
    a, b = p(464, 477)
    lab, q = ia.sheet(75, 30, k, (226, 226, 218))
    q.rectangle((0, 0, 75 * k, 5.6 * k), fill=INK)
    q.rectangle((17 * k, 0.6 * k, 58 * k, 5 * k), fill=(226, 226, 218))
    centred(lab, 37.5 * k, 1.0 * k, "XEROX POWER SUPPLY", 3.3 * k, INK)
    centred(lab, 37.5 * k, 6.4 * k, "XEROX P/N", 1.9 * k, INK)
    centred(lab, 37.5 * k, 8.8 * k, "105S10427A", 3.0 * k, INK, "Courier")
    centred(lab, 37.5 * k, 13.6 * k, "MANUFACTURER", 1.9 * k, INK)
    centred(lab, 37.5 * k, 16.4 * k, "POWER SYSTEM CENTER", 2.8 * k, INK)
    for z in (13, 20.6):
        q.line((0, z * k, 75 * k, z * k), fill=INK, width=3)
    q.line((37.5 * k, 20.6 * k, 37.5 * k, 30 * k), fill=INK, width=3)
    lines(lab, 5 * k, 21.4 * k, ["MFG. DATE"], 1.9 * k, INK)
    lines(lab, 48 * k, 21.4 * k, ["SERIAL NO."], 1.9 * k, INK)
    q.rectangle((0, 0, lab.width - 1, lab.height - 1), outline=INK, width=3)
    im.paste(lab, (round(a), round(b)))
    for z, s in ((471, "J2"), (446, "J3")):
        x, y = p(421, z)
        d.line((x, y, x + 5 * k, y), fill=INK, width=4)
        d.polygon([(x, y), (x + 2 * k, y - 0.9 * k), (x + 2 * k, y + 0.9 * k)], fill=INK)
        lines(im, x + 7 * k, y - 1.6 * k, [s], 3.1 * k, INK)
    lines(im, *p(541, 396), ["5V RTN"], 3.3 * k, INK)
    lines(im, *p(536, 313), ["+5V DC"], 3.3 * k, INK)
    lines(
        im, *p(449, 331), ["WARNING: SECURE UNIT IN PLACE", "BEFORE APPLYING INPUT POWER"], 3.0 * k, INK, 1.35, w=71 * k
    )
    t = ia.tight("WARNING:", 12 * k, INK, "Helvetica:bold", 73 * k)
    im.paste(t, tuple(round(v) for v in p(448, 321)), t)
    lines(
        im,
        *p(449, 308),
        ["WAIT TWO MINUTES MINIMUM AFTER", "DISCONNECTING INPUT POWER", "BEFORE REMOVING UNIT"],
        3.0 * k,
        INK,
        1.35,
        w=71 * k,
    )
    for y, z in ((463, 486), (537, 486), (463, 410), (535, 410), (463, 278), (531, 276)):
        a, b = p(y, z)
        d.ellipse((a - 11, b - 11, a + 11, b + 11), fill=(206, 176, 96), outline=(92, 78, 40), width=4)
    return im


# --- labels, faces ------------------------------------------------------------------------


def disk_label():
    k = 12
    im, d = ia.sheet(54, 31, k, EXTRA["yellow"])
    lines(im, 7 * k, 1.8 * k, ["LOCKING SCREW SHOULD", "BE REMOVED BEFORE", "ENERGIZING SPINDLE", "AND INSTALLED BEFORE", "MOVING THE DRIVE.", "ROTATE IN A CLOCKWISE", "DIRECTION ONLY"],
          2.9 * k, INK, 1.33)  # fmt: skip
    d.polygon([(0.6 * k, 15.5 * k), (5.4 * k, 8 * k), (5.4 * k, 23 * k)], fill=INK)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=INK, width=6)
    return im.rotate(-90, expand=True)


def matrix_label():
    """White modification label 63P137: numbers 1 to 225. The owner's marks and the serial number are left off."""
    k = 6
    im, d = ia.sheet(75, 157, k, (232, 232, 230))
    for i in range(10):
        d.line(((8 + 6.4 * i) * k, 12 * k, (8 + 6.4 * i) * k, 147 * k), fill=(120, 120, 120), width=1)
    for j in range(26):
        d.line((8 * k, (12 + 5.4 * j) * k, 65.6 * k, (12 + 5.4 * j) * k), fill=(120, 120, 120), width=1)
    for i in range(9):
        for j in range(25):
            lines(im, (8.9 + 6.4 * i) * k, (13.2 + 5.4 * j) * k, [str(25 * i + j + 1)], 2.5 * k, INK)
    lines(im, 9 * k, 6 * k, ["63P137"], 3 * k, INK)
    lines(im, 9 * k, 150 * k, ["SERIAL NO. __________"], 3 * k, INK)
    return im.rotate(-90, expand=True)


def corcom():
    k = 6
    im = art.Image.new("RGB", (round(102 * k), round(82 * k)), (166, 168, 168))
    d = art.ImageDraw.Draw(im, "RGBA")
    r = random.Random(8)
    for _ in range(500):
        y = r.randrange(im.height)
        d.line((0, y, im.width, y), fill=(255, 255, 255, r.randint(0, 26)))
    lines(im, 16 * k, 54 * k, ["corcom"], 12 * k, (40, 44, 48), 1.3, "Helvetica:bold")
    lines(im, 24 * k, 70 * k, ["MADE IN MEXICO"], 4 * k, (40, 44, 48))
    lines(im, 80 * k, 60 * k, ["LOAD"], 4.4 * k, (40, 44, 48), 1.3, "Helvetica:bold")
    return im.rotate(180)


def pulley():
    im, d = ia.sheet(31, 31, 12, (170, 172, 172))
    for i in range(30):
        q = 6 * i
        d.ellipse(
            (q, q, 371 - q, 371 - q), outline=(150 + 26 * (i % 2), 154 + 24 * (i % 2), 156 + 22 * (i % 2)), width=6
        )
    d.ellipse((160, 160, 212, 212), fill=(140, 104, 74))
    centred(im, 186, 70, "60 HZ", 44, INK)
    d.ellipse((318, 170, 342, 194), fill=(28, 28, 30))
    return im


def backplane(rear):
    k, w, h = 4, 128.0, 268.0
    im, d = ia.sheet(w, h, k, (30, 86, 58))
    r = random.Random(2)
    for n in range(6):
        x = (w / 2 + (lay.slot(n + 1) - lay.slot(3.5)) * (-1 if rear else 1)) * k
        for z0, z1 in ((9, 124), (142, 262)):
            if rear:
                for i in range(round((z1 - z0) / 2.54)):
                    for s in (-1, 1):
                        y = (z0 + i * 2.54 + 1.2) * k
                        d.ellipse((x + s * 12 - 5, y - 5, x + s * 12 + 5, y + 5), fill=(192, 194, 184))
            else:
                d.rectangle((x - 18, z0 * k, x + 18, z1 * k), fill=(34, 34, 36))
                d.rectangle((x - 5, (z0 + 4) * k, x + 5, (z1 - 4) * k), fill=(8, 8, 8))
        if rear:
            for z in (4, 262):
                centred(im, x, z * k, str(n + 1), 3.4 * k, (214, 216, 200))
    if rear:
        for _ in range(110):
            x, y, n = r.randrange(im.width), r.randrange(im.height), r.randint(60, 420)
            d.line((x, y, x, y + n), fill=(58, 118, 84), width=3)
        lines(im, 10 * k, 128 * k, ["GRD", "12V"], 3 * k, (214, 216, 200))
    return im


def mesh():
    """Expanded metal, black."""
    im, d = ia.sheet(60, 28, 12, (12, 12, 12))
    for j in range(20):
        for i in range(24):
            x, y = (i * 2.7 + (j % 2) * 1.35) * 12, j * 1.6 * 12
            d.polygon([(x - 17, y), (x, y - 10), (x + 17, y), (x, y + 10)], outline=(74, 72, 70), width=5)
    return im


def ribbon():
    im, d = ia.sheet(50, 8, 8, (150, 152, 154))
    for i in range(50):
        d.line((i * 8 + 1, 0, i * 8 + 1, 64), fill=(120, 122, 124), width=2)
    return im


def green(w, h, k, seed, rows, mask=(30, 92, 58), prints=()):
    """Smaller board with rows of generic parts drawn as pads: the parts themselves are solids."""
    b = ia.Board(w, h, mask, lambda x, y: (x * k, (h - y) * k), seed, (104, 160, 120), k)
    b.fabric(rows, 2.54, 0.3)
    for x, y, s, mm in prints:
        b.word(x, y, s, mm)
    return b.im


def floppy_board():
    """Underside board of the SA850, as seen from below with the front at the right."""
    k = 2.9
    b = ia.Board(192, 192, (26, 84, 52), lambda x, y: (x * k, (192 - y) * k), 12, (112, 168, 124), k)
    b.fabric(260, 2.54, 0.22)
    s = sa.S
    for u, v, pins, _ in sa.CHIPS:
        x, y = (u - 300) * s, 192 - (v - 338) * s
        for i in range(pins // 2):
            for q in (-1, 1):
                b.dot(x + (i - (pins / 2 - 1) / 2) * 2.54, y + q * 4, 0.75, ia.PAD)
    for u, v, up in sa.SMALL:
        x, y = (u - 300) * s, 192 - (v - 338) * s
        for q in (-1, 1):
            b.dot(x + (0 if up else q * 5), y + (q * 5 if up else 0), 0.7, ia.PAD)
    for i, u in enumerate((415, 510, 610, 712, 806, 882)):
        for v in (358, 1003):
            b.word((u - 300) * s, 192 - (v - 338) * s, "FEDCBA"[i], 3)
    for i, v in enumerate((437, 513, 590, 665, 742, 803, 880, 957)):
        b.word((564 - 300) * s, 192 - (v - 338) * s, str(i + 1), 3)
    for i in range(25):  # fingers of P1 at the rear edge
        b.rect(4.6, 192 - (574 + i * 8.7 - 338) * s, 8, 1.5, fill=EXTRA["finger"])
    return b.im


def fan_hub():
    im, d = ia.sheet(40, 40, 9, (34, 34, 36))
    d.ellipse((6, 6, 353, 353), fill=(178, 178, 172), outline=INK, width=4)
    ia.grey_text(d, 90, 120, 190, 6, 17, INK, 4)
    return im


def windings():
    im, d = ia.sheet(26, 28, 10, EXTRA["winding"])
    r = random.Random(6)
    for i in range(70):
        d.line(
            (0, i * 4, 260, i * 4 + r.randint(-3, 3)),
            fill=ia.mix(EXTRA["winding"], r.choice((EXTRA["varnish"], (240, 176, 80))), r.uniform(0.1, 0.7)),
            width=3,
        )
    return im


def artwork(a):
    pics = [(f"b_{n}", board(n)) for n in lay.SLOTS if lay.chips(n)]
    plain = board("MCC")
    pics.append(("b_plain", plain.resize((plain.width // 2, plain.height // 2), art.Image.BOX)))
    pics += [("solder", solder_side()), ("legs", legs()), *tops(), ("ac", ac_board()), ("psu", psu_plate()), ("disk_label", disk_label()), ("matrix", matrix_label()),
             ("corcom", corcom()), ("pulley", pulley()), ("bp_front", backplane(False)), ("bp_rear", backplane(True)), ("mesh", mesh()), ("ribbon", ribbon()),
             ("gold", chromate(204, 24, 6, 9)), ("diskboard", green(290, 190, 2.5, 11, 420)), ("floppyboard", floppy_board()), ("panelboard", green(200, 44, 6, 13, 160)),
             ("hub", fan_hub()), ("winding", windings()), ("supplyboard", green(150, 270, 2, 14, 300, (42, 92, 52)))]  # fmt: skip
    less = {
        "pulley": 0.42,
        "hub": 0.45,
        "winding": 0.5,
        "mesh": 0.55,
        "disk_label": 0.68,
        "gold": 0.5,
        "panelboard": 0.6,
        "corcom": 0.8,
        "matrix": 0.88,
        "diskboard": 0.72,
        "solder": 0.62,
    }
    pics = [
        (n, im.resize((round(im.width * less[n]), round(im.height * less[n])), art.Image.LANCZOS) if n in less else im)
        for n, im in pics
    ]
    uv, rects = ia.pack(pics, f"{a}/star8010_inside.png", (4096, 4096), EXTRA)
    return {"in_uv": uv, "in": rects}
