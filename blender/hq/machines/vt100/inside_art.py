"""Drawn boards, chip prints, labels and metal inside the VT100 terminal (art stage, no Blender).

Places come from layout.py, photos were only looked at.  `vt100_boards.png`: the four boards; `vt100_inside.png`:
chip tops, labels and flat colours for bits.Kit; `vt100_chrome.png`: yellow-chromated steel; `vt100_perf.png`: the
punched shelf, holes see-through.
"""

import math
import random

import art
from inside_art import PAD, SILK, Board, contacts, lines, mix, pack, sheet, tight
from machines.vt100 import art as vt100_art
from machines.vt100 import layout as lay

K = 7
BW, BH = 4096, 2560
CHIP = (40, 40, 43)

EXTRA = {
    "bluecap": (92, 142, 196), "bigblue": (28, 120, 178), "violet": (104, 94, 160), "teal": (20, 160, 140), "dipblue": (12, 92, 166),
    "capor": (232, 112, 30), "nylon": (222, 220, 208), "redbrown": (120, 40, 30), "copper": (176, 98, 48), "winding": (206, 178, 104),
    "purple": (92, 60, 120), "danger": (226, 92, 44), "ceramicgrey": (74, 72, 76), "band0": (196, 156, 112), "band1": (150, 104, 66),
    "band2": (214, 176, 132), "band3": (128, 84, 56), "band4": (178, 132, 88), "diode": (196, 84, 60), "finblack": (30, 29, 36),
    "toroid": (196, 44, 54), "ferrite": (56, 54, 56), "wgrey": (150, 150, 152), "wwhite": (222, 220, 210), "worange": (222, 108, 40),
    "wbrown": (104, 62, 40), "wpurple": (104, 66, 130), "alu": (196, 200, 204), "plug": (40, 34, 32), "tape": (214, 128, 34),
    "anode": (112, 40, 26), "collar": (196, 194, 186), "sockettan": (166, 134, 98), "supplyblack": (26, 26, 28),
}  # fmt: skip


def dip_top(pins, wide, rows, kind):
    """Chip top, read along its pins; turned so that bits.Kit.dip with rz=-90 shows it upright."""
    k = 9
    w, h = round((pins / 2 * 2.54 + 0.6) * k), round((wide - 2) * k)
    bg = (72, 70, 74) if kind == "g" else CHIP
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=mix(bg, (255, 255, 255), 0.1), width=2)
    r = 1.0 * k
    d.pieslice((-r, h / 2 - r, r, h / 2 + r), -90, 90, fill=mix(bg, (0, 0, 0), 0.5))
    if pins >= 24 and kind != "g":  # marks of the mould
        for x in (0.14, 0.86):
            d.ellipse(
                (x * w - 1.6 * k, h / 2 - 1.6 * k, x * w + 1.6 * k, h / 2 + 1.6 * k), fill=mix(bg, (0, 0, 0), 0.25)
            )
    ink = (176, 178, 176)
    px = 1.75 * k if wide > 10 else 1.5 * k
    y = (h - len(rows) * px * 1.25) / 2
    for s in rows:
        t = tight(s, px * 1.25, ink, "Helvetica", w * 0.7)
        im.paste(t, (round((w - t.width) / 2), round(y)), t)
        y += px * 1.25
    return im.rotate(90, expand=True)


def chip_name(q):
    return "-".join(("t", *(str(v) for v in q[4]), str(q[2]), q[5])).replace(" ", "")


def pads(b, x, y, pins, wide, r=0.72):
    for i in range(pins // 2):
        for s in (-1, 1):
            b.dot(x + (i - (pins / 2 - 1) / 2) * 2.54, y + s * wide / 2, r, PAD)


def tracks(b, places, n, tint, seed):
    """Runs from pin to pin, right-angled with cut corners, as on the photos."""
    r = random.Random(seed)
    pts = [
        (x + (i - (p / 2 - 1) / 2) * 2.54, y + s * w / 2)
        for x, y, p, w in places
        for i in range(p // 2)
        for s in (-1, 1)
    ]
    for _ in range(n):
        x0, y0 = r.choice(pts)
        near = [p for p in pts if 6 < abs(p[0] - x0) + abs(p[1] - y0) < 62]
        if not near:
            continue
        x1, y1 = r.choice(near)
        off = r.choice((-3.2, -2.4, -1.6, 1.6, 2.4, 3.2))
        c = 1.2
        mid = y0 + off
        sx = 1 if x1 > x0 else -1
        sy = 1 if y1 > mid else -1
        if abs(x1 - x0) < 2 * c or abs(y1 - mid) < c:
            continue
        line = [
            (x0, y0),
            (x0, mid - math.copysign(c, off)),
            (x0 + sx * c, mid),
            (x1 - sx * c, mid),
            (x1, mid + sy * c),
            (x1, y1),
        ]
        b.d.line([b.px(*p) for p in line], fill=tint, width=2, joint="curve")
        b.dot(x1, y1 - sy * 2.2, 0.55, mix(b.mask, SILK, 0.7), mix(b.mask, (0, 0, 0), 0.4))


def body_pads(b, table):
    for q in table:
        x, y = lay.P(*q[:2])
        up = len(q) > 6
        for s in (-1, 1):
            b.dot(x + (0 if up else s * q[4] / 2), y + (s * q[4] / 2 if up else 0), 0.8, PAD)


def main():
    b = Board(lay.BW, lay.BH, (158, 160, 84), lambda u, v: (u * K, v * K), 5, (176, 178, 120), K)
    b.fabric(150, dots=0.0)
    grey, lite = (168, 170, 152), (184, 186, 146)
    # wide supply conductors along the lower and the finger edge, as in the photo
    for x0, y0, x1, y1 in ((216, 16, 975, 30), (940, 30, 982, 256), (905, 240, 982, 258), (118, 470, 141, 653), (122, 676, 154, 690),
                           (142, 690, 154, 770), (140, 805, 146, 860), (870, 330, 884, 400), (150, 160, 138, 262)):  # fmt: skip
        a, c = b.px(*lay.P(min(x0, x1), y0)), b.px(*lay.P(max(x0, x1), y1))
        b.d.rectangle((*a, *c), fill=grey)
    places = [(*lay.P(q[0], q[1]), q[2], q[3]) for q in lay.CHIPS]
    tracks(b, places, 520, lite, 9)
    for x, y, p, w in places:
        pads(b, x, y, p, w)
    body_pads(b, lay.AXIAL)
    for px, py in lay.RADIAL:
        x, y = lay.P(px, py)
        for s in (-1, 1):
            b.dot(x, y + s * 2.6, 0.8, PAD)
    for i in range(lay.J1[2]):
        x, y = lay.P(lay.J1[0], lay.J1[1])
        for s in (-1, 1):
            b.dot(x + s * 1.9, y + (i - 12) * 3.81, 0.9, PAD)
    for px, py, r in lay.HOLES:
        b.dot(*lay.P(px, py), r / lay.K * 1.25, (196, 198, 176))
        b.dot(*lay.P(px, py), r / lay.K, (24, 24, 20))
    for s, x, y, turn in (("E4", 737, 60, 90), ("E8", 868, 168, 90), ("E12", 393, 168, 90), ("E11", 500, 183, 90), ("E14", 303, 230, 90),
                          ("E13", 402, 226, 90), ("E17", 501, 238, 90), ("E19", 303, 285, 90), ("E24", 307, 335, 90), ("E29", 306, 385, 90),
                          ("E31", 595, 425, 90), ("E38", 294, 542, 90), ("E39", 217, 620, 90), ("E44", 217, 675, 90), ("E43", 343, 695, 90),
                          ("E32", 871, 515, 90), ("E36", 590, 608, 90), ("E40", 832, 695, 90), ("E45", 830, 730, 90), ("E55", 344, 800, 90),
                          ("E49", 222, 800, 90), ("E54", 590, 860, 90), ("E52", 827, 840, 90), ("E56", 826, 880, 90), ("E61", 202, 897, 90),
                          ("J9", 148, 165, 90), ("J8", 144, 262, 90), ("J3", 192, 424, 90), ("J5", 127, 662, 90), ("J1", 488, 765, 90),
                          ("J2", 168, 900, 90), ("Q5", 192, 165, 90), ("Q4", 194, 198, 90), ("Q6", 163, 232, 90), ("Q3", 210, 260, 90),
                          ("Q2", 196, 300, 90), ("Q1", 188, 325, 90), ("W5", 740, 125, 0), ("W4", 830, 130, 0), ("Y1", 822, 460, 90),
                          ("W2", 555, 500, 0), ("49 50", 511, 414, 0), ("1 2", 511, 765, 0)):  # fmt: skip
        b.word(*lay.P(x, y), s, 2.1, turn)
    b.word(*lay.P(118, 830), "CSXABCDEFHJKLMNPRS", 2.6, 90)
    b.word(*lay.P(143, 910), "SIDE 1", 2.6, 90)
    b.word(*lay.P(740, 935), "5413009   5012008H-P2", 2.6)
    b.word(*lay.P(560, 940), "VT100 BASIC VIDEO", 2.2)
    b.word(*lay.P(983, 860), "d i g i t a l", 3.4, 90)
    b.rect(*lay.P(990, 855), 6.6, 52, outline=SILK, width=2)
    x, y = lay.P(983, 645)  # paper label, bars only, no number
    b.rect(x, y, 8.6, 36, fill=(230, 228, 218))
    r, v = random.Random(4), -15.0
    while v < 15:
        w = r.choice((0.3, 0.3, 0.7))
        b.rect(x - 0.6, y + v, 5.4, w, fill=(30, 30, 32))
        v += w + r.choice((0.35, 0.7))
    return b.im


def avo():
    b = Board(lay.AW, lay.AH, (86, 130, 90), lambda u, v: (u * K, v * K), 7, (150, 166, 130), K)
    b.fabric(40, dots=0.0)
    places = [(q[0], q[1], q[2], q[3]) for q in lay.AVO]
    tracks(b, places, 230, (164, 176, 146), 3)
    for i in range(25):
        y = lay.AVO_PINS[2] + i * 3.81
        x0 = 104 + (i * 7) % 16
        b.d.line([b.px(x0, y), b.px(lay.AVO_PINS[0], y)], fill=(164, 176, 146), width=2)
        for x in lay.AVO_PINS[:2]:
            b.dot(x, y, 1.0, PAD)
    for x, y, p, w in places:
        pads(b, x, y, p, w)
    for x, y in (*lay.AVO_POSTS, (116, 11.6), (105, 125)):
        b.dot(x, y, 2.3, (196, 198, 186), (24, 26, 24))
    b.word(82, 124, "5413097", 2.6)
    b.word(88, 127.6, "5013096CP3", 2.2)
    b.word(37, 123.6, "CSXABCDEFHJKLMN", 2.4)
    b.word(46, 127.6, "SIDE 1", 2.2)
    for s, x, y in (("E24", 124, 18), ("E16", 126, 50), ("E12", 123, 64), ("E11", 98, 60), ("E9", 101, 79), ("E14", 67, 49), ("E13", 38, 69),
                    ("E10", 66, 78), ("E8", 38, 82), ("E7", 66, 95), ("E6", 124, 95), ("E4", 121, 118)):  # fmt: skip
        b.word(x, y, s, 2.2, 90)
    return b.im


def monitor():
    b = Board(lay.MW, lay.MH, (182, 142, 98), lambda u, v: (u * K, v * K), 13, (204, 166, 120), K)
    r = random.Random(2)
    for _ in range(46):  # shadows of the wide tracks on the other side
        x, y, w, h = r.uniform(6, 168), r.uniform(6, 88), r.uniform(6, 30), r.uniform(1.4, 4.5)
        if r.random() < 0.4:
            w, h = h, w
        b.rect(x, y, w, h, fill=mix(b.mask, (136, 104, 66), r.uniform(0.25, 0.6)))
    for x, y, up in lay.MRES:
        b.rect(x, y, *((3.6, 9.4) if up else (9.4, 3.6)), outline=SILK, width=2)
        for s in (-1, 1):
            b.dot(x + (0 if up else s * 5.1), y + (s * 5.1 if up else 0), 1.0, (206, 206, 198))
    for x, y, d, _, _ in lay.ELCO:
        b.dot(x, y, d / 2 + 0.7, SILK)
        b.dot(x, y, d / 2 + 0.3, b.mask)
    for x, y, d in lay.MDISC:
        for s in (-1, 1):
            b.dot(x + s * d * 0.3, y, 1.0, (206, 206, 198))
    for i, (s, x, y) in enumerate((("R468", 22, 74), ("C403", 4, 77), ("R401", 63, 91.5), ("C435", 50, 90.5), ("C440", 94.6, 82.7), ("C434", 94.6, 86),
                                   ("S103", 92, 44), ("C439", 102, 56), ("C437", 60, 73), ("R468", 38, 58), ("YEL", 152, 69.6), ("BRN", 173, 70),
                                   ("BLU", 128, 26), ("CR402", 28, 46), ("R416", 163, 41))):  # fmt: skip
        b.word(x, y, s, 1.9, 0 if i % 4 else 90)
    b.word(80, 91.6, "5014130 D-P1", 2.3)
    b.word(12, 92.5, "CSXABCDEF", 2.2)
    b.word(8, 66, "SIDE 1", 2.0, 90)
    b.d.line(
        [b.px(*p) for p in ((97, 65), (99.6, 65), (99.6, 91.6), (104, 91.6), (112, 89.6), (170, 90))],
        fill=(222, 222, 214),
        width=6,
    )
    for i in range(10):
        b.rect(lay.JAXIS[0] + 3.4 + i * 3.96, 93.0, 2.4, 4.0, fill=(206, 206, 198))
    return b.im


def supply():
    """Component side, seen from the rear: the gold fingers at the left."""
    b = Board(lay.SW, lay.SH, (118, 148, 104), lambda u, v: ((lay.SW - u) * K, v * K), 17, (150, 168, 130), K)
    b.fabric(80, dots=0.0)
    shade = (140, 164, 124)
    for x0, y0, x1, y1 in ((20, 0, 262, 5), (176, 90, 238, 128), (8, 122, 92, 137), (200, 30, 216, 44), (238, 28, 262, 46), (4, 28, 48, 34),
                           (118, 52, 196, 56), (110, 6, 142, 30)):  # fmt: skip
        a, c = b.px(max(x0, x1), y0), b.px(min(x0, x1), y1)
        b.d.rectangle((*a, *c), fill=shade)
    for x, y, p in lay.SUPDIP:
        pads(b, x, y, p, 7.62)
    for x, y, up in lay.SUPRES:
        for s in (-1, 1):
            b.dot(x + (0 if up else s * 5), y + (s * 5 if up else 0), 0.9, PAD)
    b.word(158, 124, "H7831", 2.4)
    b.word(60, 62, "5012995", 2.4)
    for x, y in ((267, 4), (253, 22), (253, 117), (207, 49), (207, 75), (269, 134)):
        b.dot(x, y, 2.0, PAD, (24, 24, 22))
    for i in range(18):  # edge connector
        b.rect(268.4, 29 + (i + 0.5) * 3.96, 7.2, 2.6, fill=(204, 160, 78))
    return b.im


def solder(w, h, places, mask, lines_, seed, more=()):
    """Solder side seen through the board: pads of every part and wide runs, at half the size."""
    k = 3.5
    b = Board(w, h, mask, lambda u, v: (u * k, v * k), seed, lines_, k)
    tracks(b, places, 260, lines_, seed)
    for x, y, p, q in places:
        pads(b, x, y, p, q, 0.95)
    for x, y in more:
        b.dot(x, y, 1.0, (200, 202, 196))
    return b.im


def boards(a):
    im = art.Image.new("RGB", (BW, BH), (60, 60, 40))
    out = {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / BW, 1 - (y + pic.height) / BH, (x + pic.width) / BW, 1 - y / BH)

    put("main", main(), 0, 0)
    put("supply", supply(), 1872, 0)
    put("avo", avo(), 1872, 990)
    put("monitor", monitor(), 2860, 990)
    both = lambda table: [  # noqa: E731
        (*(p + s * q / 2 * t for p, t in zip(lay.P(x, y), (0, 1) if up else (1, 0), strict=True)),)
        for x, y, q, up in ((r[0], r[1], r[4], len(r) > 6) for r in table) for s in (-1, 1)]  # fmt: skip
    head = [(lay.U(lay.J1[0]) + s * 1.9, lay.V(lay.J1[1]) + (i - 12) * 3.81) for i in range(25) for s in (-1, 1)]
    put("under_main", solder(lay.BW, lay.BH, [(*lay.P(q[0], q[1]), q[2], q[3]) for q in lay.CHIPS], (146, 152, 78), (182, 186, 126), 4,
                             [*both(lay.AXIAL), *head]), 0, 1590 + 300)  # fmt: skip
    put("under_avo", solder(lay.AW, lay.AH, [q[:4] for q in lay.AVO], (60, 98, 64), (142, 160, 124), 8), 940, 1910)
    r = random.Random(3)
    dots = [(r.uniform(5, 170), r.uniform(5, 90)) for _ in range(150)]
    put(
        "under_monitor",
        solder(lay.MW, lay.MH, [(22.5, 80, 8, 7.62), (120, 40, 14, 20)], (150, 116, 74), (186, 168, 128), 8, dots),
        1440,
        1910,
    )
    dots = [
        *((lay.SW - x + s * 5, y) for x, y, _ in lay.SUPRES for s in (-1, 1)),
        *((lay.SW - x, y) for x, y, *_ in (*lay.SILVER, *lay.TOROID, *lay.BIGCAPS)),
    ]
    under = solder(
        lay.SW,
        lay.SH,
        [(lay.SW - x, y, p, 7.62) for x, y, p in lay.SUPDIP] + [(106, 62, 14, 34)],
        (52, 120, 72),
        (104, 164, 118),
        6,
        dots,
    )
    d = art.ImageDraw.Draw(under)
    for x, y, w, h in ((272 - 238, 90, 62, 38), (0, 30, 14, 100), (182, 122, 90, 16), (30, 0, 34, 12)):  # tinned planes
        d.rectangle((x * 3.5, y * 3.5, (x + w) * 3.5, (y + h) * 3.5), fill=(134, 178, 144))
    put("under_supply", under, 2070, 1910)
    art.ImageDraw.Draw(im).rectangle((3100, 1920, 3130, 1950), fill=(170, 164, 110))
    out["edge"] = (3115 / BW, 1 - 1935 / BH)
    im.save(f"{a}/vt100_boards.png")
    return out


# --- labels and metal ------------------------------------------------------------------


def danger():
    """Red label of the supply's end plate (V 12m15s)."""
    im, d = sheet(74, 40, 12, (222, 54, 52))
    ink = (24, 18, 18)
    k = 12
    for x in (13, 61):
        d.polygon([(x * k, 3 * k), ((x + 4) * k, 9.6 * k), ((x - 4) * k, 9.6 * k)], outline=ink, width=6)
        d.line([(x * k + 5, 5 * k), (x * k - 5, 7.2 * k), (x * k + 5, 7.2 * k), (x * k - 3, 9 * k)], fill=ink, width=4)

    def mid(s, y, px, spec="Helvetica:bold"):
        t = tight(s, px * k, ink, spec, 68 * k)
        im.paste(t, (round((im.width - t.width) / 2), round(y * k)), t)

    mid("DANGER", 2.6, 6.6)
    for i, s in enumerate(("STORED HIGH VOLTAGE", "REFER TO MANUAL", "FOR SERVICE INSTRUCTIONS", "HAUTE TENSION EMMAGASINÉE", "SE RAPPORTER AU MANUEL POUR",
                           "LES INSTRUCTIONS D'UTILISATION")):  # fmt: skip
        mid(s, 11.4 + i * 4.5, 3.5)
    return im


def blank_label():
    """Part label with its ruled lines; the hand-written numbers are left out."""
    k = 11
    im, d = sheet(74, 21, k, (214, 212, 202))
    ink = (40, 42, 58)
    for i, (s, x1) in enumerate((("P/N", 70), ("C.S. REV.", 34), ("MFG.", 34))):
        y = (3.4 + i * 5) * k
        lines(im, 2 * k, y - 1.2 * k, [s], 2.4 * k, ink)
        d.line((15 * k, y + 1.6 * k, x1 * k, y + 1.6 * k), fill=ink, width=3)
    lines(im, 37 * k, 7.2 * k, ["ECO"], 2.4 * k, ink)
    d.line((44 * k, 10 * k, 70 * k, 10 * k), fill=ink, width=3)
    lines(im, 37 * k, 16 * k, ["TEST"], 2.4 * k, ink)
    d.line((45 * k, 18.6 * k, 70 * k, 18.6 * k), fill=ink, width=3)
    g = vt100_art.digital(round(3.4 * k), ink, (214, 212, 202))
    im.paste(g, (2 * k, round(16 * k)), g if g.mode == "RGBA" else None)
    return im


def high_voltage():
    k = 12
    im, _ = sheet(46, 40, k, (226, 104, 50))
    for i, s in enumerate(("DANGER", "HIGH", "VOLTAGE")):
        t = tight(s, 8 * k, (60, 30, 22), "Helvetica:bold", 40 * k)
        im.paste(t, (round((im.width - t.width) / 2), round((5 + i * 11) * k)), t)
    return im


def tube_label():
    k = 8
    im, d = sheet(30, 62, k, (222, 220, 210))
    red, ink = (186, 48, 40), (60, 60, 62)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=red, width=5)
    for i, s in enumerate(("WARNING", "AVIS", "ACHTUNG")):
        y = (3 + i * 20) * k
        lines(im, 2 * k, y, [s], 3.4 * k, red, 26 * k, spec="Helvetica:bold")
        for j in range(6):
            d.line(
                (2 * k, y + (6 + j * 2.1) * k, (27 - (j == 5) * 11) * k, y + (6 + j * 2.1) * k),
                fill=mix(ink, (222, 220, 210), 0.35),
                width=5,
            )
    return im


def bolt():
    """Red high-voltage flash label on the bulb."""
    k = 9
    im, d = sheet(26, 26, k, (214, 62, 40))
    d.polygon(
        [(15 * k, 3 * k), (7 * k, 14 * k), (12 * k, 14 * k), (9 * k, 23 * k), (19 * k, 11 * k), (14 * k, 11 * k)],
        fill=(28, 20, 20),
    )
    return im


def fins(n, w=40, h=24, k=8):
    im, d = sheet(w, h, k, (22, 21, 28))
    for i in range(n):
        x = (i + 0.5) * w / n * k
        d.rectangle((x - 0.18 * w / n * k, 0, x + 0.18 * w / n * k, h * k), fill=(74, 70, 92))
    return im


def winding(col, k=10):
    """One lap of wire side by side."""
    im, d = sheet(24, 12, k, col)
    for i in range(40):
        x = i * 6
        d.line((x, 0, x + 3, 120), fill=mix(col, (0, 0, 0), 0.42), width=2)
        d.line((x + 3, 0, x + 6, 120), fill=mix(col, (255, 255, 255), 0.22), width=1)
    return im


def edge_slot(n, w, h):
    """Mouth of the edge connector."""
    return contacts(w, h, n, 3.96, (30, 28, 30), h * 0.42, (190, 150, 84), 9)


def chrome(path, size=512, drift=1.0):
    """Yellow-chromated zinc: gold with drifting green and pink (`drift`: how strong); repeats."""
    r = random.Random(21)
    waves = [(r.randint(-3, 3), r.randint(-3, 3), r.uniform(0, 6.3), r.uniform(0.5, 1)) for _ in range(7)]
    waves2 = [(r.randint(-4, 4), r.randint(-4, 4), r.uniform(0, 6.3), r.uniform(0.4, 1)) for _ in range(7)]
    n = 128
    im = art.Image.new("RGB", (n, n))
    q = 2 * math.pi / n
    px = []
    for y in range(n):
        for x in range(n):
            s = sum(a * math.sin((i * x + j * y) * q + p) for i, j, p, a in waves) / 3.2
            t = sum(a * math.sin((i * x + j * y) * q + p) for i, j, p, a in waves2) / 3.2
            base = (212, 194, 146)
            c = mix(base, (170, 188, 128) if s > 0 else (222, 160, 148), min(1, abs(s)) * 0.34 * drift)
            c = mix(c, (226, 206, 150) if t > 0 else (176, 150, 96), min(1, abs(t)) * 0.22 * drift)
            px.append(c)
    im.putdata(px)
    im = im.resize((size, size), art.Image.BICUBIC)
    im.save(path)


SHELF_MM = (268, 116)


def shelf(path):
    """Punched field of the shelf and the row of paired slots at its front edge; the holes are clear."""
    k = 5
    w, h = SHELF_MM[0] * k, SHELF_MM[1] * k
    r = random.Random(5)
    im = art.Image.new("RGBA", (w, h), (210, 184, 124, 255))
    d = art.ImageDraw.Draw(im)
    for _ in range(500):
        x, y = r.randrange(w), r.randrange(h)
        d.ellipse(
            (x - 5, y - 3, x + 5, y + 3),
            fill=(*mix((210, 184, 124), r.choice(((170, 172, 104), (212, 158, 122))), 0.3), 255),
        )
    clear = (0, 0, 0, 0)
    col, x = 0, 6.0
    while x < SHELF_MM[0] - 5:  # square holes, every other column half a hole lower
        y = 22.0 + (3.9 if col % 2 else 0)
        while y < SHELF_MM[1] - 8:
            d.rectangle((x * k, y * k, (x + 5.4) * k, (y + 5.4) * k), fill=clear)
            y += 7.8
        x += 7.8
        col += 1
    for i in range(8):
        for v in (5.5, 12.5):
            d.rounded_rectangle(((14 + i * 32) * k, v * k, (24 + i * 32) * k, (v + 3.6) * k), 1.6 * k, fill=clear)
    im.save(path)


def open_art(a):
    chrome(f"{a}/vt100_chrome.png", drift=0.4)
    shelf(f"{a}/vt100_perf.png")
    pics, seen = [], set()
    for q in (*lay.CHIPS, *lay.AVO):
        n = chip_name(q)
        if q[5] in "crg" and q[4] and n not in seen:
            seen.add(n)
            pics.append((n, dip_top(q[2], q[3], q[4], q[5])))
    for x, _, p in lay.SUPDIP:
        pics.append((f"sup{x}", dip_top(p, 7.62, {8: ("LM393",), 14: ("LM339N",)}[p], "c")))
    pics += [("danger", danger()), ("partlabel", blank_label()), ("highvolt", high_voltage()), ("tubelabel", tube_label()), ("bolt", bolt()),
             ("fins", fins(9)), ("copperwind", winding((178, 102, 52))), ("yellowwind", winding((206, 178, 104))),
             ("slot22", edge_slot(22, 92, 9)), ("slot18", edge_slot(18, 76, 9)), ("slot10", edge_slot(10, 44, 9))]  # fmt: skip
    uv, rects = pack(pics, f"{a}/vt100_inside.png", (2048, 2048), EXTRA)
    return {"in_boards": boards(a), "in_uv": uv, "in_rects": rects}
