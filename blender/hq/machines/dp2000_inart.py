"""Printed matter for the inside of the Compaq Deskpro 2000 desktop: both circuit boards, chip tops, connector tops and labels in
one opaque atlas, `dp_inside.png`. The boards are drawn from the places in dp2000_layout.py; the tracks follow the real bundles where
photos show them and are invented in their manner elsewhere. No photo is used in a picture.
"""

import math
import random

import art

from machines import dp2000_labels as labels
from machines import dp2000_layout as lay
from machines.dp2000_labels import HEAVY, Draft
from machines.gateway_inart import COLOURS as OLD
from machines.gateway_inart import header, legs, lines, qfp_pads, ribbon, slot, soic_pads
from machines.ibm5160_open_art import mix, pack

Image, ImageDraw = art.Image, art.ImageDraw
SILK, PAD, VIA = (206, 216, 206), (170, 178, 168), (120, 150, 124)
BASE, POUR, TRACK = (18, 56, 43), (62, 98, 58), (80, 116, 70)
R_BASE, R_POUR, R_TRACK = (22, 92, 58), (40, 128, 74), (44, 126, 78)
COLOURS = {
    **OLD,
    "chip": (42, 42, 44), "edge": (112, 142, 74), "redge": (52, 150, 88), "pci": (226, 216, 184), "slotbrown": (104, 84, 72), "dimm": (58, 58, 70), "latch": (232, 226, 200), "zif": (222, 212, 188),
    "sink": (24, 24, 26), "nylon": (224, 222, 208), "guide": (212, 196, 158), "guidedark": (150, 136, 104), "vgablue": (36, 84, 206), "purple": (92, 62, 66), "cantop": (196, 194, 192), "capyellow": (226, 164, 40),
    "resred": (150, 92, 62), "phenolic": (186, 104, 38), "casting": (186, 188, 188), "diskblack": (30, 31, 34), "motor": (186, 190, 190), "motorcap": (226, 224, 216), "ribbonside": (190, 187, 180), "foam": (222, 206, 160),
    "packblack": (24, 24, 26), "dipbrown": (62, 48, 42), "gold": (206, 166, 84), "worange": (232, 104, 40), "wred": (204, 38, 36), "wwhite": (226, 224, 212), "wgreen": (22, 122, 86), "substrate": (40, 88, 58),
    "ceramic": (92, 84, 90), "vent": (22, 24, 26), "screwhead": (198, 200, 200), "fuse": (92, 148, 118), "tie": (226, 224, 212), "inside": (98, 108, 106), "tin": (196, 198, 194), "zinc": (152, 160, 162),
}  # fmt: skip


def bundle(p, pts, n, pitch, tint, w=0.3):
    """n tracks side by side along a bent line."""
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        out = []
        for j, (a, h) in enumerate(pts):
            p0, p1 = pts[max(j - 1, 0)], pts[min(j + 1, len(pts) - 1)]
            d0, d1 = (a - p0[0], h - p0[1]), (p1[0] - a, p1[1] - h)
            l0, l1 = math.hypot(*d0) or 1, math.hypot(*d1) or 1
            n0, n1 = (-d0[1] / l0, d0[0] / l0), (-d1[1] / l1, d1[0] / l1)
            if j == 0:
                n0 = n1
            if j == len(pts) - 1:
                n1 = n0
            mx, my = n0[0] + n1[0], n0[1] + n1[1]
            q = mx * n0[0] + my * n0[1] or 1
            out.append((a + mx * o / q, h + my * o / q))
        p.d.line([p.xy(*q) for q in out], fill=tint, width=max(1, round(w * p.k)))
        for q in (out[0], out[-1]):
            p.dot(*q, 0.38, VIA)


def small(p, a, h, turn, w, t, body):
    """A chip part with silvery ends."""
    if turn:
        w, t = t, w
    p.rect(a, h, w, t, PAD)
    p.rect(a, h, *((w * 0.56, t) if not turn else (w, t * 0.56)), body)


def rpack(p, a, h, turn):
    """Resistor pack: a black body with four pads a side."""
    for i in range(4):
        for s in (-1, 1):
            x, y = (i - 1.5) * 0.85, s * 1.15
            if turn:
                x, y = y, x
            p.rect(a + x, h + y, *((0.9, 0.46) if turn else (0.46, 0.9)), PAD)
    p.rect(a, h, *((1.5, 3.3) if turn else (3.3, 1.5)), (30, 30, 32))


def field(p, rng, a0, h0, a1, h1, da, dh, way):
    x = a0
    while x <= a1 + 0.01:
        y = h0
        while y <= h1 + 0.01:
            r = rng.random()
            a, h = x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.2, 0.2)
            if r < 0.22:
                p.dot(a, h, 0.42, VIA)
            else:
                body = (30, 30, 31) if r < 0.62 else (150, 124, 92) if r < 0.9 else (132, 82, 58)
                small(p, a, h, way == "v", 1.9, 1.0, body)
            y += dh
        x += da


def gnd(p, a, h, turn, ref):
    """Test points: a framed pair of pads, GND beside one of them, a star at the other."""
    w, t = (3.0, 7.4) if turn else (7.4, 3.0)
    p.rect(a, h, w, t, None, SILK, 2)
    for s in (-1, 1):
        x, y = (0, s * 2.5) if turn else (s * 2.5, 0)
        if s < 0:
            p.rect(a + x, h + y, 1.4, 1.4, PAD)
        else:
            p.dot(a + x, h + y, 0.75, PAD)
    p.words(*((a + 2.8, h + 2, "GND", 1.3) if turn else (a + 1.6, h - 2.6, "GND", 1.3)), SILK, 90 if turn else 0)
    p.words(*((a - 2.8, h - 1.6, ref, 1.3) if turn else (a, h + 2.6, ref, 1.3)), SILK, 90 if turn else 0)
    p.words(*((a, h - 5.4) if turn else (a - 5.2, h - 0.4)), "*", 2.4, SILK)


def speed_tables(p):
    """The two printed tables of SW1, bus speed and multiplier."""
    t = 2.45
    for a0, cols, heads, rows in (
        (203.2, (5.6, 5.4, 4.8), ("S1", "S2", "BUS"), ("OFF OFF 60", "OFF ON 66", "ON OFF 50", "ON ON TRI")),
        (219.6, (5.6, 5.4, 5.2), ("S3", "S4", "MUL"), ("OFF OFF 3.5", "OFF ON 3.0", "ON OFF 2.0", "ON ON 2.5")),
    ):
        for i, row in enumerate((heads, *(r.split() for r in rows))):
            a, h = a0, lay.H - 154.0 - t * (i + 0.5)
            for c, s in zip(cols, row, strict=True):
                p.rect(a + c / 2, h, c, t, None, SILK, 2)
                p.words(a + c / 2, h, s, 1.3, SILK)
                a += c


def main_board(back=False, k=5.8):
    p = Draft(0, 0, lay.W, lay.H, k, BASE)
    rng = random.Random(6761 + back)
    pins = lay.through()
    if back:
        lines(p, rng, pins, 420, BASE, TRACK, 90)
        for x, y in pins:
            p.dot(x, y, 0.7, PAD)
        for a, h in lay.HOLES:
            p.dot(a, h, 4.4, PAD)
            p.dot(a, h, 2.0, (8, 8, 8))
        return p.im.transpose(Image.FLIP_LEFT_RIGHT)
    for poly in lay.POUR:
        p.d.polygon([p.xy(*q) for q in poly], fill=mix(BASE, POUR, 0.7))
    flat = lay.QFP + [(q[0], q[1], q[2], q[3], q[4], q[5]) for q in lay.QFP_EMPTY]
    ends = [
        q for a, h, w, t, *_ in flat for q in lay.grid(a, h, 2, 9, w + 3, t / 9) + lay.grid(a, h, 9, 2, w / 9, t + 3)
    ]
    ends += [q for a, h, _, wide, n, pitch, turn, *_ in lay.SOIC for q in lay.rows(a, h, n, pitch, wide + 2, turn)]
    lines(p, rng, ends + pins[::5], 420, BASE, mix(BASE, TRACK, 0.75), 50)
    for pts, n, pitch in lay.BUNDLES:
        bundle(p, pts, n, pitch, mix(TRACK, POUR, 0.25))
    for _ in range(1500):
        p.dot(rng.uniform(3, lay.W - 3), rng.uniform(3, lay.H - 3), 0.32, VIA)
    for x, y in pins:
        p.dot(x, y, 0.6, PAD)
    a, h, w = lay.BGA  # rows of vias round the north bridge
    for q in lay.grid(a + w / 2 + 5, h + 2, 4, 13, 1.7, 1.75) + lay.grid(a - w / 2 - 9, h - 13, 10, 2, 1.6, 1.7):
        p.dot(*q, 0.42, PAD)
    p.rect(a, h, w + 1.4, w + 1.4, None, SILK, 3)
    for a, h, w, t, nx, ny, *_ in flat:
        qfp_pads(p, a, h, w, t, nx, ny, PAD)
    for a, h, w, t, *_ in lay.QFP_EMPTY:
        for q in lay.grid(a, h, 3, 9, 2.6, 1.9):
            p.dot(*q, 0.4, PAD)
    for a, h, ln, wide, n, pitch, turn, *_ in lay.SOIC + lay.SOIC_EMPTY:
        soic_pads(p, a, h, wide, n, pitch, turn, PAD)
    for f in lay.FIELDS:
        field(p, rng, *f)
    for a, h, turn in lay.PACKS:
        rpack(p, a, h, turn)
    for a, h, turn in lay.CHIPCAPS:
        small(p, a, h, turn, 3.0, 1.6, (166, 128, 86))
    for a, h in lay.LCOILS:
        p.rect(a, h, 4.0, 2.2, PAD)
        p.rect(a, h, 2.8, 2.2, (26, 26, 28))
    for a, h in lay.HOLES:
        p.dot(a, h, 5.0, mix(BASE, POUR, 0.4))
        p.dot(a, h, 4.0, PAD)
    p.dot(*lay.GUIDE, 1.6, (12, 12, 12))
    # frames printed round connectors
    for a, h, w, t in (
        (*lay.IDE[0][:2], 60, 11.4), (*lay.IDE[1][:2], 60, 11.4), (*lay.FLOPPY, 53, 11), (*lay.VIDEO_A, 52, 9), (*lay.VIDEO_B, 49, 7), (*lay.VESA, 35, 7), (*lay.DIP, 11, 12), (*lay.LAMPS, 4, 17),
        (*lay.EROW, 27, 4), (*lay.RISER[:2], 123, 11), (*lay.CACHE[:2], 110, 11), (278.4, 5.4, 11, 8), (285.6, 5.4, 9, 8), (294.8, 5.4, 11, 8), (192.4, 79.6, 12.4, 5.6), (5.0, 21.4, 20, 34),
    ):  # fmt: skip
        p.rect(a, h, w, t, None, SILK, 2)
    for a, h in lay.CRYSTAL[:1]:
        for s in (-1, 1):
            for d in (-1.8, 1.8):
                p.rect(a + d, h + s * 5.2, 1.2, 4.0, (196, 200, 196))
                p.rect(a + d + 0.2, h + 10 + s * 2.4, 1.2, 3.6, (196, 200, 196))
    for a, h, turn, ref in lay.GND:
        gnd(p, a, h, turn, ref)
    for a, h, s, mm, turn in lay.SILK:
        p.words(a, h, s, mm, SILK, turn)
    p.mark(192.4, lay.H - 155.4, 15.4, SILK)
    speed_tables(p)
    p.rect(228.0, 8.6, 15.6, 11.4, (36, 46, 40), SILK, 2)
    p.path([(228, 2.9), (228, 14.3)], SILK, 0.3)
    p.path([(220.2, 8.6), (235.8, 8.6)], SILK, 0.3)
    p.rect(190.4, 6.8, 34.0, 8.4, (222, 224, 224))  # the assembly's label, its number and bar code left out
    for i, (x, s) in enumerate(
        ((176.0, "278747-001"), (176.0, "006762-000"), (195.0, "006761-101"), (195.0, "REV 0D"))
    ):
        p.line(x, 5.6 - 2.2 * (i % 2), s, 1.1)
    for a, h, t in ((174.0, lay.H - 145.2, 0), (171.4, lay.H - 157.0, 26)):  # inspection stickers, left blank
        q = Image.new("RGBA", (round(8 * k), round(4.2 * k)), (214, 216, 210, 255)).rotate(t, expand=True)
        x, y = p.xy(a, h)
        p.im.paste(q, (round(x - q.width / 2), round(y - q.height / 2)), q)
    p.rect(161.6, lay.H - 157.4, 3.6, 9.0, (214, 216, 210))
    return p.im


def riser_board(back=False, k=7.2):
    W, H = lay.RW, lay.RH
    p = Draft(0, 0, W, H, k, R_BASE)
    rng = random.Random(7090 + back)
    pins = []
    for a, h in lay.R_ISA:
        pins += [q for q in lay.grid(a, h, 49, 2, 2.54, 4.6)]
    for a, h in [lay.R_PCI, *lay.R_PCI_BACK]:
        pins += lay.grid(a, h, 60, 4, 1.27, 2.2)
    e0, e1, e2, e3, deep = lay.R_EDGE
    feet = [(a, deep + 3 + rng.uniform(0, 8)) for a in range(26, 130, 2)]
    p.d.polygon([p.xy(*q) for q in ((28, 9), (60, 9), (74, 22), (104, 22), (104, 31), (40, 31), (28, 24))], fill=R_POUR)
    lines(p, rng, pins[::3] + feet * 3, 330, R_BASE, R_TRACK, 60)
    for _ in range(260):
        p.dot(rng.uniform(26, 128), rng.uniform(9, 30), 0.4, VIA)
    for q in pins:
        p.dot(*q, 0.52, PAD)
    for a, h in lay.R_CANS:
        for s in (-1, 1):
            p.dot(a + 1.4 * s, h - 2, 0.7, PAD)
    for a, h in lay.R_HOLES:
        p.dot(a, h, 3.6, (190, 188, 176))
        p.dot(a, h, 2.1, (10, 10, 10))
    if not back:
        for a, h in lay.R_CAPS:
            p.rect(a, h, 6.4, 3.0, None, SILK, 2)
        for x in (92.0, 111.0):
            p.rect(x, 13.6 + 0.3, 15.0, 4.8, None, SILK, 2)
        for x, y in ((108.6, 65.4), (108.4, 42.8)):  # places without a capacitor
            q = p.xy(x, y)
            p.d.ellipse((q[0] - 3.1 * k, q[1] - 3.1 * k, q[0] + 3.1 * k, q[1] + 3.1 * k), outline=SILK, width=2)
        for a, h, s, mm, turn in lay.R_SILK:
            p.words(a, h, s, mm, SILK, turn)
        p.mark(136.8, 17.4, 15, SILK, 90)
        p.rect(138.6, 34.6, 5.4, 37, (222, 224, 224))
        p.words(138.0, 34.6, "278006-001   007090-001", 1.2, labels.INK, 90)
        p.words(140.0, 34.6, "ASSEMBLED IN CHINA  REV C", 1.1, labels.INK, 90)
    for a0, a1 in ((e0, e1), (e2, e3)):
        n = round((a1 - a0) / 1.17)
        p.rect((a0 + a1) / 2, deep / 2, a1 - a0, deep, (58, 74, 40))
        for i in range(n):
            p.rect(a0 + (i + 0.5) * (a1 - a0) / n, deep / 2 + 0.3, 0.82, deep, (206, 164, 82))
    if back:
        p.im.paste(p.im.transpose(Image.FLIP_LEFT_RIGHT))
        for a, h, s in ((139.8, 32, "BD.007092-001"), (139.8, 58, "A/W B   FAB C")):
            p.words(W - a, h, s, 1.5, SILK, 90)
        p.words(W - 108, 25, "Q15", 2.0, SILK)
    return p.im


# --- chips ----------------------------------------------------------------------------------


def amd(p, a, h, w, ink):
    """AMD with its arrow, w wide, lower left corner at (a, h)."""
    t = w * 0.24
    f = art.font("Arial Black", t * p.k * 1.4)
    word = Image.new("RGBA", (round(p.d.textlength("AMD", font=f)) + 4, round(t * p.k * 1.1)), (*ink, 0))
    ImageDraw.Draw(word).text((2, word.height - 2), "AMD", font=f, fill=(*ink, 255), anchor="ls")
    word = word.resize((round(w * 0.72 * p.k), word.height), Image.LANCZOS)
    x, y = p.xy(a, h)
    p.im.paste(word, (round(x), round(y - word.height + 2)), word)
    x0, s = a + w * 0.76, t / 100
    for q in (((0, 100), (100, 100), (100, 0), (72, 28), (72, 72), (28, 72)), ((0, 58), (0, 0), (58, 0), (84, -0), (58, 26), (26, 26), (26, 84))):  # fmt: skip
        p.d.polygon([p.xy(x0 + u * s, h + v * s) for u, v in q], fill=ink)


def big_chip(key, w, t, k=11):
    ink, body, dim = (200, 206, 208), (46, 47, 50), (150, 150, 146)
    p = Draft(0, 0, w, t, k, body)
    if key == "amd645":
        for a, h in ((3, t - 3), (w - 3, 3), (w - 3, t - 3)):
            p.dot(a, h, 1.1, (38, 39, 41))
        p.dot(1.8, 1.8, 0.5, (20, 20, 21))
        amd(p, 3.4, 19.6, 22, ink)
        for i, s in enumerate(("AMD-645\u2122", "AMD-645KC\\W", "S7-SB", "", "\u24c2 AMD 1997")):
            p.line(3.6, 15.6 - 2.7 * i, s, 1.6, ink)
    elif key == "s3":
        for a, h in ((3, 3), (w - 3, 3), (3, t - 3), (w - 3, t - 3)):
            p.dot(a, h, 1.1, (38, 39, 41))
        p.line(2.2, 18.0, "S3", 5.0, ink, "Arial Black")
        p.line(12.2, 18.0, "\u00aeTrio64V2/GX\u2122", 1.55, ink, "Times New Roman:bold")
        p.rect(18.6, 16.9, 12.6, 0.3, ink)
        for x, h, s in ((12.8, 14.0, "Q5A3CD"), (3.0, 11.4, "86C785"), (3.0, 6.4, "KOREA")):
            p.line(x, h, s, 1.7, ink)
    elif key == "sio":
        for i, s in enumerate(("SMC", "FDC37C93xFR", "SUPER I/O")):  # name not readable in the photos
            p.words(w / 2, 17.4 - 3.6 * i, "" if i < 2 else "", 1.8, dim)
        p.dot(2.4, 2.4, 0.9, (28, 28, 30))
        p.dot(w - 3, t - 3, 1.1, (38, 39, 41))
    elif key == "vram":
        p = Draft(0, 0, t, w, k, body)
        for a, h in ((3, w - 3), (t - 3, 3)):
            p.dot(a, h, 0.9, (64, 65, 68))
        p.words(t / 2, w / 2, "", 1.4, dim)
    elif key == "winbond":
        for a, h in ((2.4, 2.4), (w - 2.4, t - 2.4)):
            p.dot(a, h, 0.8, (36, 37, 39))
        p.words(w / 2 + 1.6, 9.8, "Winbond", 2.2, ink, 0, HEAVY)
        x, y = p.xy(4.4, 9.9)
        p.d.ellipse((x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k), outline=ink, width=5)
        p.path([(3.2, 10.9), (5.6, 8.9)], ink, 0.4)
        p.words(w / 2, 6.2, "W25P010AD-7", 1.6, ink)
    return p.im


def north(k=11):
    """The black cap of the AMD-640, a square with cut corners, on its green plate."""
    p = Draft(0, 0, 27, 27, k, (36, 82, 54))
    c = 3.4
    q = [(1.6 + c, 1.6), (25.4 - c, 1.6), (25.4, 1.6 + c), (25.4, 25.4 - c), (25.4 - c, 25.4), (1.6 + c, 25.4), (1.6, 25.4 - c), (1.6, 1.6 + c)]  # fmt: skip
    p.d.polygon([p.xy(*x) for x in q], fill=(46, 46, 49))
    amd(p, 6.4, 18.0, 15.6, (206, 210, 212))
    for i, s in enumerate(("AMD-640\u2122", "AMD-640AC", "S7-NB", "", "\u24c2 AMD 1997")):
        p.line(6.6, 14.8 - 2.2 * i, s, 1.4, (206, 210, 212))
    return p.im


def small_chip(label, ln, wide, k=9):
    p = Draft(0, 0, ln, wide - 0.6, k, (46, 46, 48))
    p.dot(1.0, 1.0, 0.45, (28, 28, 29))
    if label.startswith("CY2267"):
        for i, s in enumerate((label, "KOR", "CYP")):
            p.line(2.6, 4.7 - 2.0 * i, s, 1.4, (176, 176, 172))
    elif label:
        p.words(ln * 0.52, (wide - 0.6) / 2, label, min(1.5, wide * 0.3), (120, 118, 112))
    return p.im


def dip_switch(k=16):
    p = Draft(0, 0, 10.4, 7.2, k, (66, 52, 46))
    p.line(0.7, 5.7, "ON", 1.0, (214, 214, 206))
    p.line(7.6, 5.7, "CTS", 1.0, (214, 214, 206))
    for i in range(4):
        a = 1.7 + 2.35 * i
        p.rect(a, 3.4, 1.5, 3.0, (28, 22, 20))
        p.rect(a, 4.2 if i in (1, 3) else 2.6, 1.4, 1.4, (224, 222, 210))
        p.words(a, 0.9, str(i + 1), 0.9, (214, 214, 206))
    return p.im


def dimm_top(k=6):
    """Upper face of a 168-way socket: a slot between two rows of contacts, two keys."""
    p = Draft(0, 0, 134, 7.8, k, (62, 62, 76))
    p.rect(67, 3.9, 130, 1.9, (12, 12, 15))
    for i in range(84):
        x = 4.6 + i * 1.27 + (4.6 if i >= 10 else 0) + (6.0 if i >= 40 else 0)
        for s in (-1, 1):
            p.rect(x, 3.9 + s * 2.0, 0.46, 2.0, (14, 14, 17))
    for x in (19.0, 60.4):
        p.rect(x, 3.9, 2.4, 7.8, (62, 62, 76))
    return p.im


def module(k=8):
    """32 MB module, eight chips on each side; the bar code sticker of an owner is left out."""
    w, t = 133.4, 25.4
    base, track = (30, 96, 56), (52, 128, 72)
    p = Draft(0, 0, w, t, k, base)
    rng = random.Random(278031)
    ends = [(x, y) for x in range(8, 128, 3) for y in (4, 21)] + [
        (66 + i, y) for i in (-4, 0, 4) for y in (6, 10, 14, 18)
    ]
    lines(p, rng, ends, 90, base, track, 34)
    for i in range(84):
        x = 4.4 + i * 1.27 + (4.6 if i >= 10 else 0) + (6.0 if i >= 40 else 0)
        p.rect(x, 1.6, 0.96, 3.2, (206, 168, 88))
    for i in range(8):
        x = 10.4 + 15.2 * i + (6.2 if i > 3 else 0)
        for s in (-1, 1):
            for j in range(11):
                p.rect(x + s * 6.4, 5.6 + 1.6 * j, 1.8, 0.8, PAD)
    for j in range(12):
        for x in (64.0, 69.6):
            p.rect(x, 5.6 + 1.5 * j, 1.8, 0.7, (150, 120, 88))
    return p.im


def sdram(kind=0, k=10):
    p = Draft(0, 0, 17.6, 10.6, k, (44, 45, 48))
    if kind:
        p.rect(8.8, 5.3, 12.4, 7.6, (222, 222, 216))
        p.mark(8.8, 7.0, 10, labels.INK)
        p.words(8.8, 3.8, "278031-002", 1.3, labels.INK)
    else:
        for i, s in enumerate(("HY57V16801", "TC-10", "KOREA")):
            p.words(8.8, 7.6 - 2.3 * i, s, 1.3, (120, 120, 118))
    return p.im


def cpu_top(k=8):
    """Pentium MMX: green plate with a black cap. No photo shows this one: plain words only, ESTIMATE."""
    p = Draft(0, 0, 49.4, 49.4, k, (34, 78, 52))
    p.rect(24.7, 24.7, 28, 28, (38, 38, 41))
    p.words(24.7, 28.6, "pentium", 4.0, (196, 198, 198), 0, HEAVY)
    p.words(24.7, 23.4, "w/ MMX\u2122 tech", 2.0, (196, 198, 198))
    p.d.polygon([p.xy(*q) for q in ((1.2, 1.2), (4.4, 1.2), (1.2, 4.4))], fill=(206, 166, 84))
    return p.im


def socket_top(k=6):
    """Socket 7 without its processor, from the guide's drawings."""
    p = Draft(0, 0, 52, 52, k, (222, 212, 188))
    for x, y in lay.grid(26, 26, 19, 19, 2.54, 2.54):
        if max(abs(x - 26), abs(y - 26)) > 13:
            p.dot(x, y, 0.62, (54, 48, 40))
    p.rect(26, 26, 24, 24, (120, 110, 92))
    p.rect(26, 26, 21.6, 21.6, (24, 62, 46))
    return p.im


def vents(w, h, n, rows, turn, k=6):
    """Wall of the supply with its rows of slots."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (178, 186, 188))
    d = ImageDraw.Draw(im)
    for r in range(rows):
        for i in range(n):
            x, y = w * (0.12 + 0.8 * i / n), h * (0.12 + 0.42 * r)
            q = [(x, y), (x + 3.2, y), (x + 3.2 + turn, y + h * 0.33), (x + turn, y + h * 0.33)]
            d.polygon([(a * k, b * k) for a, b in q], fill=(18, 20, 22))
    return im


def plug_top(nx, ny, w, h, body, hole, k=9):
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    for x, y in lay.grid(w / 2, h / 2, nx, ny, 4.2, 4.2):
        d.rectangle(((x - 1.5) * k, (y - 1.5) * k, (x + 1.5) * k, (y + 1.5) * k), fill=hole)
    return im


def artwork(a):
    pics = {
        "main": main_board(),
        "main_b": main_board(True, 2.4),
        "riser": riser_board(),
        "riser_b": riser_board(True, 5.6),
        "module": module(),
        "north": north(),
        "supply": labels.supply(),
        "supply2": labels.supply_white(),
        "battcaution": labels.battery_caution(),
        "coverlabel": labels.cover_label(),
        "cpu": cpu_top(),
        "socket7": socket_top(),
        "dipsw": dip_switch(),
        "dimmtop": dimm_top(),
        "sdram": sdram(),
        "sdramlabel": sdram(1),
        "vents": vents(134, 94, 16, 2, 3.2),
        **labels.drive_labels(),
    }
    for key, w, t in {(q[6], q[2], q[3]) for q in lay.QFP}:
        pics["q:" + key] = big_chip(key, w, t)
    for ln, wide, s in {(q[2], q[3], q[7]) for q in lay.SOIC}:
        pics[f"s:{s}:{ln}"] = small_chip(s, ln, wide)
    pics |= {f"legs{n}": legs(n) for n in (4, 7, 10, 14, 20, 24, 30, 52)}
    pics |= {"ribbon40": ribbon(40), "ribbon34": ribbon(34)}
    pics["pci"] = slot(85, 8.6, (226, 216, 184), (70, 58, 40), (120, 98, 62), 60, 1.27, 0, 6, 67)
    pics["isa"] = slot(137, 9.0, (30, 30, 33), (6, 6, 7), (178, 126, 84), 49, 2.54, 0, 5, 84.0, (0.3, 0.7), 0.16)
    pics["risertop"] = slot(120, 8.8, (104, 84, 72), (24, 18, 16), (166, 128, 84), 91, 1.17, 0, 5, 57, (0.3, 0.7), 0.14)
    pics["cachetop"] = slot(107, 8.6, (104, 84, 72), (24, 18, 16), (166, 128, 84), 80, 1.27, 0, 5, 55, (0.3, 0.7), 0.14)
    pics |= {
        "idetop": header(20, 2, 57, 8.8, (34, 34, 37), (12, 12, 13)),
        "fdtop": header(17, 2, 49.6, 8.6, (34, 34, 37), (12, 12, 13)),
        "video_a": header(25, 2, 50, 7.4, (34, 34, 37), (14, 14, 15)),
        "video_b": slot(47, 5.2, (36, 36, 39), (36, 36, 39), (10, 10, 11), 25, 1.8, 0, 9, None, (0.3, 0.7), 0.01),
        "powertop": plug_top(10, 2, 47, 11.4, (226, 224, 210), (110, 106, 96)),
        "hdpins": header(20, 2, 56, 8.0, (30, 31, 34), (10, 10, 11)),
    }
    pics["crystal"] = labels.gateway_labels.plain(
        9.8, 3.6, 14, (196, 200, 200), ((4.9, 1.8, "D14.318I", 1.5),), (60, 62, 64)
    )
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3000, 4400
    at, used = pack(pics, w, h)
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
    im.save(f"{a}/dp_inside.png")
    print("[hq] dp_inside used", used, "of", w)
    return {"dpin": {"rects": rects, "patch": patch}}
