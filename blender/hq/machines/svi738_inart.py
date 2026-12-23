"""Artwork for the inside of the Spectravideo SVI-738: both sides of the main board, the power supply board, the back of the keyboard,
and an atlas with chip faces and labels. All drawn from svi738_layout.py; no photo is used. No serial numbers."""

import math
import random

import art
import bits
from machines import svi738_layout as lay
from machines.zx81_art import face
from machines.zx81_inart import Sheet

SILK, PPM = (218, 228, 218), 9.0
MASK, TRACK, POUR, EDGE = (15, 70, 47), (33, 104, 70), (26, 116, 66), (30, 112, 68)
UNDER_MASK, UNDER_TRACK, UNDER_POUR = (18, 84, 56), (38, 124, 82), (30, 112, 70)
PAD, PAD_HI, HOLE = (158, 160, 152), (214, 216, 210), (22, 34, 28)
BROWN, BROWN_DARK, BROWN_INK = (126, 58, 28), (104, 46, 24), (226, 214, 196)
COLOURS = {
    **bits.PATCHES, "disc": (152, 86, 44), "captop": (150, 152, 155), "pcbedge": (96, 122, 74), "resistor": (206, 176, 134), "teal": (96, 158, 158), "sky": (96, 160, 214), "ocean": (22, 104, 150), "capgrey": (150, 150, 152),
    "mylar": (26, 84, 36), "yellow": (196, 190, 60), "copper": (178, 96, 56), "copperlight": (206, 130, 82), "steel": (158, 160, 160), "tin": (160, 162, 160), "astec": (128, 126, 128), "sink": (24, 24, 27),
    "brownedge": (92, 44, 24), "keyphen": (92, 34, 22), "xtal": (152, 146, 136), "xblue": (96, 156, 208), "gold": (190, 156, 84), "brass": (148, 136, 88), "blueplastic": (34, 84, 164),
    "film": (190, 194, 190), "ribbon": (150, 150, 154), "ribbondark": (122, 122, 127), "nylon": (224, 222, 210), "rubber": (80, 85, 94), "void": (8, 8, 9), "relay": (196, 190, 178), "relaycore": (190, 120, 76),
    "glue": (196, 178, 104), "wyellow": (201, 169, 44), "wbrown": (74, 52, 48), "wblue": (47, 134, 192), "wred": (176, 31, 58), "worange": (190, 60, 34), "green": (24, 96, 56), "lacquer": (150, 24, 30),
    "dark": (20, 20, 21), "drivepcb": (74, 66, 50),
}  # fmt: skip
BANDS = {
    "k": (28, 24, 22),
    "b": (104, 58, 32),
    "r": (186, 40, 34),
    "o": (218, 106, 34),
    "y": (222, 180, 40),
    "g": (52, 118, 60),
    "u": (50, 74, 140),
    "v": (116, 62, 140),
}
W, H = lay.X1 - lay.X0, lay.Y1 - lay.Y0


def U(x):
    return x - lay.X0


def V(y):
    return lay.Y1 - y


def dip_pads(x, y, pins, wide, lying, pitch=2.54):
    n = pins // 2
    t = [(i - (n - 1) / 2) * pitch for i in range(n)]
    return [(x + q, y + s * wide / 2) if lying else (x + s * wide / 2, y + q) for s in (-1, 1) for q in t]


def pads(small=True):
    """Every soldered hole; without `small` only chips, sockets and connectors."""
    out = [p for c in lay.CHIPS for p in dip_pads(*c[2:7])]
    x, y, pins, pitch, wide = lay.VDP
    out += dip_pads(x, y, pins, wide, 1, pitch)
    for x, y, turned, d, _ in lay.AXIAL if small else ():
        out += [(x, y + s * d / 2) if turned else (x + s * d / 2, y) for s in (-1, 1)]
    for x, y, turned, *_ in lay.DISCS if small else ():
        out += [(x, y + s * 2.5) if turned else (x + s * 2.5, y) for s in (-1, 1)]
    out += [(x + s * 1.3, y) for x, y, *_ in (lay.CANS if small else ()) for s in (-1, 1)]
    out += [(lay.J8[0] + s * 1.27, lay.J8[1] + (i - 8) * 2.54) for i in range(17) for s in (-1, 1)]
    out += [(lay.J16[0] + (i - 10.5) * 2.54, lay.J16[1]) for i in range(22)]
    x, y, n = lay.SLOT
    out += [(x + (i - (n - 1) / 2) * 2.54, y + s * 2.54) for i in range(n) for s in (-1, 1)]
    out += [(lay.J9[0], lay.J9[1] + (i - 3) * 2.54) for i in range(7)]
    for x, n in ((43.0, 7), (100.1, 13), (149.9, 5)):  # rear sockets, soldered in two rows
        out += [
            (x + (i - (n - 1) / 2) * 2.77 + s * 0.7, (259.6 if x < 50 else 268.4) + s * 1.2)
            for i in range(n)
            for s in (-1, 1)
        ]
    out += [(162.6, y + (i - 2) * 2.77) for y in (72.6, 104.2) for i in range(5)]
    out += [(160.6 + 3 * (i % 2), 126 + i * 1.8) for i in range(8)]
    return out


def weave(s, seed, boxes, col, gap=1.27, w=0.42, shade=None):
    """Bundles of fine tracks that fill boxes (x0, x1, y0, y1, 1 = running along y): straight, one common jog, some of them ending in a via."""
    d, ends = random.Random(seed), []
    for x0, x1, y0, y1, up in boxes:
        a0, a1, b0, b1 = (x0, x1, y0, y1) if up else (y0, y1, x0, x1)
        jog, at, step = d.choice((-2.54, -1.27, 1.27, 2.54)), b0 + (b1 - b0) * d.uniform(0.3, 0.7), a0
        while step < a1:
            step += gap * d.choice((1, 1, 1, 2, 3))
            lo, hi = (
                (b0, b1)
                if d.random() < 0.6
                else (b0 + d.uniform(0, 0.4) * (b1 - b0), b1 - d.uniform(0, 0.4) * (b1 - b0))
            )
            m = max(lo + 1, min(hi - 1 - abs(jog), at + (step - a0) * (1 if jog > 0 else -1) * 0.5))
            pts = (
                [(step, lo), (step, m), (step + jog, m + abs(jog)), (step + jog, hi)]
                if hi - lo > 8
                else [(step, lo), (step, hi)]
            )
            pts = [(U(p), V(q)) if up else (U(q), V(p)) for p, q in pts]
            if shade:
                s.line(pts, w * 2.0, shade)
            s.line(pts, w, col)
            ends += [q for q in (pts[0], pts[-1]) if d.random() < 0.5]
    for x, y in ends:
        via(s, x, y)


def via(s, x, y, r=0.62):
    if 1 < x < W - 1 and 1 < y < H - 1 and not (x > U(lay.XS) - 1 and y < V(lay.YS) + 1):
        s.dot(x, y, r, PAD)
        s.dot(x - 0.1, y - 0.12, r * 0.62, PAD_HI)
        s.dot(x, y, r * 0.36, HOLE)


TOP_WEAVE = [(-62, 60, 101, 127, 1), (-46, 80, 76, 98, 1), (-60, 60, 128, 156, 1), (52, 160, 124, 142, 1), (60, 122, 79, 108, 1), (60, 150, 98, 106, 0), (36, 150, 166, 206, 1), (30, 166, 222, 256, 1), (-104, 20, 160, 186, 0),
             (8, 34, 188, 256, 1), (-100, -8, 200, 236, 1), (112, 150, 143, 168, 1), (88, 150, 48, 57, 0), (-104, -97, 60, 150, 1), (124, 146, 76, 108, 1), (-90, -36, 97, 101, 0), (30, 120, 192, 202, 0)]  # fmt: skip
UNDER_WEAVE = [
    (-104, 176, 48, 74, 0),
    (-104, 176, 76, 106, 0),
    (-104, 176, 108, 140, 0),
    (-104, 176, 142, 172, 0),
    (-104, 164, 174, 204, 0),
    (-104, 164, 206, 232, 0),
    (30, 164, 234, 260, 0),
    (-60, 60, 60, 160, 1),
    (60, 160, 100, 200, 1),
]
POURS = [[(-108.2, 45), (180.3, 45), (180.3, 48.6), (76, 48.6), (73, 51), (-58, 51), (-60, 57), (-104, 57), (-104, 160), (-108.2, 160)], [(157, 45), (180.3, 45), (180.3, 66), (170, 66), (166, 60), (157, 60)],
         [(76, 133), (102, 133), (102, 151), (88, 151), (82, 156), (76, 150)], [(158, 134), (180.3, 134), (180.3, 156), (160, 156), (158, 152)], [(171, 156), (180.3, 156), (180.3, 202), (171, 202)],
         [(-108.2, 200), (-98, 200), (-98, 234), (-108.2, 234)], [(-56, 236), (0, 236), (0, 241), (-56, 241)], [(-108.2, 258), (-76, 258), (-76, 272.4), (-108.2, 272.4)], [(12, 166), (24, 166), (24, 180), (12, 186)]]  # fmt: skip


def silk(s):
    def frame(x0, y0, x1, y1, w=0.32):
        s.box(U(x0), V(y1), U(x1), V(y0), None, SILK, w)

    def word(x, y, t, h=2.3, turn=0):
        s.word(U(x), V(y), t, h, SILK, turn, spread=0.35, kind="med")

    beside = {"IC1", "IC2", "IC8", "IC21", "IC28", "IC38", "IC30", "IC32", "IC34", "IC40"}
    for _, ref, x, y, pins, wide, lying, _, _ in lay.CHIPS:
        ln, h = pins / 4 * 2.54 + 1.0, wide / 2 - 1.2
        a, b = (ln, wide / 2 + 1.5) if lying else (h, ln)
        frame(x - a, y - b, x + a, y + b)
        if lying:
            word(x + {"IC35": 15, "IC52": -8}.get(ref, 6), y + (-b - 2.6 if ref == "IC46" else b + 2.6), ref, 2.6)
        elif ref == "IC64":
            word(x, y - b - 6.0, ref, 2.3)
        elif ref in beside:
            word(x - wide / 2 - 4.2, y - 2, ref, 2.4, 90)
        elif not 48 < int(ref[2:]) < 61:
            word(
                x,
                y
                + (
                    b + 2.4
                    if ref in ("IC41", "IC42", "IC14", "IC15", "IC16", "IC17", "IC18", "IC26", "IC13", "IC36", "IC39")
                    else -min(b + 2.4, y - 46.8)
                ),
                ref,
                2.3,
            )
    x, y, pins, pitch, wide = lay.VDP
    frame(x - 31, y - 11.4, x + 31, y + 11.4)
    word(-94.6, 112, "IC37", 2.8, 90)
    word(5, 47.4, "4164X(B)-(IC53-IC60)", 2.2)
    for x0, x1 in ((-36, -18), (28, 40)):
        s.line([(U(x0), V(47.4)), (U(x1), V(47.4))], 0.35, SILK)
    for x, y, turned, d, _ in lay.AXIAL:
        a, b = (1.5, 3.6) if turned else (3.6, 1.5)
        frame(x - a, y - b, x + a, y + b, 0.24)
    for x, y, turned, *_ in lay.DISCS:
        a, b = (1.5, 3.8) if turned else (3.8, 1.5)
        frame(x - a, y - b, x + a, y + b, 0.24)
    for n, (x, y) in lay.TESTPOINTS.items():
        frame(x - 1.3, y - 1.3, x + 1.3, y + 1.3, 0.28)
        s.dot(U(x), V(y), 0.8, PAD_HI)
        word(x + 4.4, y, n, 1.2)
    x0, x1, y0, y1 = lay.J17
    frame(x0, y0, x1, y1, 0.36)
    for i in range(17):
        for q in (0, 1):
            for k in (0, 1):
                via(s, U(x0 + 2.2 + 5.2 * q + 2.5 * k), V(y0 + 3.6 + 2.54 * i + 1.0 * k + 1.0 * q), 0.75)
    word(31, 216, "J17", 2.4, 90)
    word(10.8, 218, "J8", 2.4, 90)
    word(100, 261, "J3", 2.4)
    word(148, 261, "J4", 2.4)
    word(-96.6, 254.6, "J1", 2.4)
    word(157.6, 128, "J13", 2.4, 90)
    word(116, 55.4, "J16", 2.0)

    word(-94, 153.4, "VDP CLK", 1.6)
    word(-86.4, 150.6, "XT3", 2.0, 90)
    frame(93.4, 48.8, 150.6, 53.4)
    frame(77, 266.6, 123, 272.2)
    frame(136, 266.6, 164, 272.2)
    frame(159.6, 156.2, 176.4, 168)
    frame(-108, 203, -99, 217)
    frame(-108, 254, -76, 271.6)
    for i in range(6):  # hatching beside the modulator
        s.box(U(-75.4 + 0.5 * i), V(247.6 - 1.5 * i), U(-72.4), V(246.9 - 1.5 * i), SILK)
    for _, x, y, *_ in lay.CRYSTALS:
        frame(x - 6, y - 7.4, x + 6, y + 7.8, 0.28)
    for i, t in enumerate(("+5V", "GND", "+12V")):
        word(-20.4, 205 - 2.3 * i, t, 1.2)


def rings(s, mirror=False):
    for x, y in [*lay.BOARD_SCREWS, *lay.DRIVE_SCREWS]:
        x, y = U(x), V(y)
        s.dot(x, y, 4.0, (170, 174, 168))
        for i in range(12):
            a = math.pi * i / 6
            s.dot(x + 5.4 * math.cos(a), y + 5.4 * math.sin(a), 0.85, (178, 182, 176))
            s.dot(x + 5.4 * math.cos(a), y + 5.4 * math.sin(a), 0.4, HOLE)
        s.dot(x, y, 1.7, (12, 14, 13))
    for x, y in lay.VDP_HOLES:
        s.dot(U(x), V(y), 2.9, (190, 190, 182))
        s.dot(U(x), V(y), 1.7, (12, 14, 13))


def mainboard(path, under=False):
    s = Sheet(W, H, 2560 / W if not under else 1152 / W, UNDER_MASK if under else MASK)
    for p in POURS:
        s.poly([(U(x), V(y)) for x, y in p], UNDER_POUR if under else POUR)
    if under:
        weave(s, 21, UNDER_WEAVE, UNDER_TRACK, 2.54, 0.6, (12, 66, 44))
        for y in (74.6, 107.0, 141.0, 173.0, 205.4, 233.0):
            s.line([(U(-100), V(y)), (U(162), V(y))], 1.9, UNDER_POUR)
    else:
        weave(s, 8, TOP_WEAVE, TRACK, 1.27, 0.42, (11, 57, 38))
        for x, y0, y1 in ((60.6, 52, 134), (-28, 76, 128), (55, 134, 176), (112.4, 140, 200), (-44.5, 58, 96)):
            s.line([(U(x), V(y0)), (U(x), V(y1))], 1.8, EDGE)
    d = random.Random(4)
    for _ in range(330 if not under else 420):
        via(s, U(d.uniform(-100, 164)), V(d.uniform(50, 262)))
    for i in range(20):  # stitching down the left edge
        via(s, U(-106.2), V(60 + i * 5.1), 0.9)
        if i < 9:
            via(s, U(-101.4), V(50 + i * 5.1), 0.8)
            via(s, U(177.6), V(140 + i * 6.6), 0.8)
    if not under:
        silk(s)
    for x, y in pads():
        r = 0.95 if not under else 1.05
        s.dot(U(x), V(y), r, PAD)
        s.dot(U(x) - 0.14, V(y) - 0.16, r * 0.62, PAD_HI)
    rings(s)
    s.save(path)


def supply(path):
    """Upper half: the component side with its white print. Lower half: the solder side, mirrored back by its texture coordinates."""
    x0, x1, y0, y1 = lay.PSU
    w, h = x1 - x0, y1 - y0
    s = Sheet(w * 2, h, 1024 / (w * 2), BROWN)
    d = random.Random(12)
    for _ in range(300):
        c = d.choice((-5, 4, 6))
        x, y = d.uniform(0, w), d.uniform(0, h)
        s.line([(x, y), (x, y + d.uniform(2, 9))], 0.4, tuple(v + c for v in BROWN))
    s.box(w, 0, 2 * w, h, (118, 84, 34))

    def P(x, y):
        return x - x0, y1 - y

    def frame(a, b, c, e, k=0.5):
        s.box(*P(a, e), *P(c, b), None, BROWN_INK, k)

    frame(-167, 262.4, -141.6, 272.4)
    frame(-138.6, 259.6, -114.8, 267)
    frame(-168, 166.6, -146.6, 256)
    frame(-150, 241, -144, 249.6)
    frame(-146.4, 212, -140.8, 233)
    frame(-146, 176.4, -128.6, 210)
    for _, x, y, dia, _ in lay.PSU_CANS:
        s.dot(*P(x, y), dia / 2 + 1.1, BROWN_INK)
        s.dot(*P(x, y), dia / 2 + 0.6, BROWN)
    for t, (x, y, _) in lay.PSU_PADS.items():
        s.dot(*P(x, y), 2.2, BROWN_INK)
        s.dot(*P(x, y), 1.6, BROWN_DARK)
        s.dot(*P(x, y), 1.1, PAD_HI)
        s.word(*P(x, y - 4.4), t.strip(), 1.5, BROWN_INK, kind="med")
    for t, x, y, turn in (
        ("C7", -163.6, 137, 90),
        ("C6", -146.8, 144, 0),
        ("R4", -137.4, 141.8, 0),
        ("C17", -134.6, 137.6, 0),
        ("R3", -119.4, 140.6, 0),
        ("IC2", -152.6, 163, 90),
        ("C13", -126.2, 151, 90),
        ("C11", -127, 181, 90),
        ("R2", -146.4, 235.2, 90),
        ("C10", -137.8, 231.6, 90),
    ):
        s.word(*P(x, y), t, 1.9, BROWN_INK, turn, kind="med")
    for x, y in lay.PSU_SCREWS:
        s.dot(*P(x, y), 4.4, (130, 30, 26))
    # solder side: wide copper areas under a clear lacquer, ESTIMATE
    for a, b, c, e in (
        (3, 4, 24, 40),
        (27, 4, 52, 24),
        (3, 44, 20, 92),
        (23, 28, 52, 58),
        (23, 62, 36, 100),
        (39, 62, 52, 112),
        (3, 96, 20, 146),
        (23, 104, 36, 146),
        (39, 116, 52, 146),
    ):
        s.box(w + a, b, w + c, e, (152, 106, 40))
    spots = (
        [(x + q, y) for _, x, y, *_ in lay.PSU_CANS for q in (-2.5, 2.5)]
        + [(x, y) for x, y, _ in lay.PSU_PADS.values()]
        + [(x + q, y) for x, y, *_ in lay.PSU_GREEN for q in (-3, 3)]
    )
    spots += (
        [(-148, 214 + 2.5 * i) for i in range(8)]
        + [(-147 + 2.5 * i, 163) for i in range(3)]
        + [(-160 + 6 * i, 260) for i in range(3)]
        + [(-126.6 + 3 * i, 264 + 4 * i) for i in range(3)]
    )
    for x, y in spots:
        s.dot(w + (x1 - x), y1 - y, 1.7, PAD)
        s.dot(w + (x1 - x) - 0.3, y1 - y - 0.3, 1.0, PAD_HI)
    s.save(path)


def keyboard_back(path):
    """Red-brown phenolic board under the keyboard as seen from below (x mirrored by its texture coordinates): rows of soldered switches."""
    from machines import svi738_art as keys

    x0, x1, y0, y1 = lay.KB
    s = Sheet(x1 - x0, y1 - y0, 2048 / (x1 - x0), (88, 32, 22))
    d = random.Random(3)
    for _ in range(240):
        c = d.choice((-4, 3, 5))
        x, y = d.uniform(0, x1 - x0), d.uniform(0, y1 - y0)
        s.line([(x, y), (x + d.uniform(4, 30), y)], 0.5, (88 + c, 32 + c, 22 + c))
    spots = []
    for _, r, x, w, _, _ in keys.keys():
        spots.append((keys.X0 + (x + w / 2) * keys.U, keys.ROWS[r]))
    spots += [(keys.X0 + 8.5 * keys.U, keys.ROWS[5]), (143, 106), (133, 76), (153.4, 76), (143, 47)]
    for r in range(6):  # row lines
        y = y1 - keys.ROWS[r] + 5
        s.line([(8, y), (x1 - x0 - 60, y), (x1 - x0 - 50, y + 4)], 0.9, (112, 50, 30))
    for x, y in spots:
        for a, b in ((-2.5, 4.6), (2.5, 4.6)):
            s.dot(x + a - x0, y1 - y - b, 1.2, PAD)
            s.dot(x + a - x0 - 0.2, y1 - y - b - 0.2, 0.7, PAD_HI)
        s.dot(x - x0, y1 - y, 1.6, (58, 20, 15))
        s.line([(x - 2.5 - x0, y1 - y - 4.6), (x - 2.5 - x0, y1 - y + 6)], 0.6, (112, 50, 30))
    for i in range(22):
        x = lay.J16[0] + (i - 10.5) * 2.54 - x0
        s.dot(x, y1 - 24.0, 0.95, PAD_HI)
        s.line([(x, y1 - 24.0), (x, y1 - 30.0), (x - 6, y1 - 36.0)], 0.6, (112, 50, 30))
    s.save(path)


def hitachi(d, x, y, r, ink):
    for q in (r, r * 0.62):
        d.ellipse((x - q, y - q, x + q, y + q), outline=ink, width=max(1, round(r * 0.16)))
    d.line((x - r, y, x + r, y), fill=ink, width=max(1, round(r * 0.16)))
    d.line((x, y - r, x, y + r), fill=ink, width=max(1, round(r * 0.16)))


def chip_face(w, h, lines, wide):
    """Face of a chip, w x h mm with h along its pins; the lines read from the notch on."""
    k = PPM
    im = art.Image.new("RGB", (round(h * k), round(w * k)), COLOURS["chip"])
    d = art.ImageDraw.Draw(im)
    spectra = lines[0] == "SPECTRAVIDEO"
    ink, r = ((212, 214, 212) if spectra else (156, 160, 162)), (1.3 if wide else 0.9) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(20, 20, 21))
    if lines[0] == "LM311P":  # a white sticker on this one
        d.rectangle((0.06 * im.width, 0.08 * im.height, 0.96 * im.width, 0.92 * im.height), fill=(222, 222, 216))
        ink = (90, 90, 94)
    if wide:
        for x in (0.2, 0.8):
            q = 1.5 * k
            d.ellipse(
                (x * im.width - q, im.height / 2 - q, x * im.width + q, im.height / 2 + q),
                fill=(33, 32, 35),
                outline=(52, 51, 54),
            )
    size = (2.1 if spectra else 1.75) if wide else 1.45
    gap = size * 1.55
    for i, s in enumerate(lines):
        y, x = im.height / 2 + (i - (len(lines) - 1) / 2) * gap * k, im.width / 2
        if s.startswith("HIT "):
            hitachi(d, x - 4.4 * k, y, 0.95 * k, ink)
            s = s[4:]
        elif s.startswith("TI "):
            s = s[3:]
            q = x - d.textlength(s, font=face("cond", size * k / 0.72)) / 2 - 2.2 * k
            d.polygon(
                [(q, y - 0.6 * k), (q + 1.1 * k, y - 0.8 * k), (q + 1.5 * k, y + 0.2 * k), (q + 0.7 * k, y + 0.8 * k)],
                fill=ink,
            )
        kind = "bold" if s in ("ZILOG", "OKI", "NEC JAPAN  8615X7") else "cond"
        d.text((x, y), {"ZILOG": "Zilog"}.get(s, s), font=face(kind, size * k / 0.72), fill=ink, anchor="mm")
    return im.rotate(-90, expand=True)


def paper(w, h, lines, bg=(226, 224, 214), ink=(40, 38, 36), size=1.5, k=13):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text(
            (im.width / 2, im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.65 * k),
            t,
            font=face("cond", size * k / 0.72),
            fill=ink,
            anchor="mm",
        )
    return im


def astec():
    """The modulator's label as read from the rear: the maker's strip in black and red."""
    im = paper(32, 17.6, (), (222, 222, 216))
    d, k = art.ImageDraw.Draw(im), 13
    d.rectangle((0, 0, im.width, 4.4 * k), fill=(196, 44, 62))
    d.rectangle((0, 4.4 * k, im.width, 8.2 * k), fill=(22, 22, 24))
    for i in range(5):
        x = (2.6 + 1.7 * i) * k
        d.polygon(
            [(x, 2.2 * k), (x + 0.8 * k, 1.1 * k), (x + 1.6 * k, 2.2 * k), (x + 0.8 * k, 3.3 * k)],
            outline=(236, 226, 224),
            width=3,
        )
    d.text((2.4 * k, 6.3 * k), "ASTEC", font=face("bold", 2.0 * k / 0.72), fill=(236, 236, 232), anchor="lm")
    d.text((13 * k, 6.3 * k), "INTERNATIONAL", font=face("med", 1.2 * k / 0.72), fill=(236, 236, 232), anchor="lm")
    for y, t in ((11.0, "UM1286-2"), (14.6, "MALAYSIA  8622")):
        d.text((9 * k, y * k), t, font=face("med", 1.7 * k / 0.72), fill=(70, 70, 72), anchor="lm")
    return im.rotate(180)


def strip(look):
    if look == "d":
        im = art.Image.new("RGB", (72, 14), (186, 96, 60))
        art.ImageDraw.Draw(im).rectangle((50, 0, 58, 14), fill=(24, 22, 24))
        return im
    im = art.Image.new("RGB", (72, 14), COLOURS["resistor"])
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(look + "d"):
        d.rectangle((13 + i * 13, 0, 18 + i * 13, 14), fill=BANDS.get(c, (176, 140, 66)))
    return im


def sleeve(bg, ink, words, w=260, h=190):
    im = art.Image.new("RGB", (w, h), COLOURS[bg])
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(words):
        d.text((w / 2, h * (0.42 + 0.22 * i)), s, font=face("bold", h * 0.15), fill=ink, anchor="mm")
    d.rectangle((0, 0, w, h * 0.12), fill=tuple(round(c * 0.72) for c in COLOURS[bg]))
    return im


def winding():
    """Copper wire side by side."""
    im = art.Image.new("RGB", (256, 32), COLOURS["copper"])
    d = art.ImageDraw.Draw(im)
    for i in range(32):
        d.line((i * 8, 0, i * 8, 32), fill=(122, 60, 36), width=2)
        d.line((i * 8 + 4, 0, i * 8 + 4, 32), fill=(208, 134, 90), width=2)
    return im


def ribbon():
    """34 grey wires."""
    im = art.Image.new("RGB", (408, 16), COLOURS["ribbon"])
    d = art.ImageDraw.Draw(im)
    for i in range(34):
        d.rectangle((i * 12, 0, i * 12 + 3, 16), fill=(104, 104, 110) if i < 33 else (150, 44, 40))
        d.rectangle((i * 12 + 6, 0, i * 12 + 8, 16), fill=(184, 184, 188))
    return im


def aluminium(w=560, h=150):
    im = art.Image.new("RGB", (w, h), (158, 159, 160))
    d, q = art.ImageDraw.Draw(im), random.Random(5)
    for _ in range(500):
        x, y, c = q.uniform(0, w), q.uniform(0, h), q.choice((-9, -5, 5, 9))
        d.line((x, y, x + q.uniform(-26, 26), y + q.uniform(-7, 7)), fill=(158 + c,) * 3, width=2)
    return im


def artwork(a):
    mainboard(f"{a}/svi738_board.png")
    mainboard(f"{a}/svi738_solder.png", True)
    supply(f"{a}/svi738_supply.png")
    keyboard_back(f"{a}/svi738_kbback.png")
    at = art.Atlas(2048, 1408, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {"astec": astec(), "winding": winding(), "ribbon": ribbon(), "aluminium": aluminium()}
    for c in lay.CHIPS:
        pics["f_" + "|".join(c[8])] = chip_face(13.9 if c[5] > 8 else 6.3, c[4] / 2 * 2.54 + 1, c[8], c[5] > 8)
    for i in range(3):  # the maker's paper labels; the handwritten numbers are left out
        pics[f"rom{i}"] = paper(
            24,
            9.6,
            ("SPECTRAVIDEO INTERNATIONAL", "Version No.          Part No.", "(C) Copyright 1985"),
            (206, 200, 204),
            (54, 48, 60),
            1.2,
            11,
        ).rotate(-90, expand=True)
    for look in {q[4] for q in lay.AXIAL}:
        pics["a_" + look] = strip(look)
    pics["l_teal"] = sleeve("teal", (24, 60, 66), ("2200µF", "25V"))
    pics["l_sky"] = sleeve("sky", (18, 26, 60), ("470µF", "25V"), 380, 260)
    pics["l_ocean"] = sleeve("ocean", (206, 220, 230), ("100µF", "16V"))
    pics["l_capgrey"] = sleeve("capgrey", (44, 44, 48), ("47µF", "16V"))
    for n, t, col in (
        ("x8", ("8.000",), "xtal"),
        ("x18", ("1.8432", "KDS"), "xtal"),
        ("x21", ("21.47727", "KDS"), "xblue"),
        ("xpal", ("KDS", "4.43"), "xtal"),
    ):
        pics[n] = paper(9.6, 10, t, COLOURS[col], (34, 34, 44), 1.7)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/svi738_inside.png")
    return {"in_uv": uv, "in": rects}
