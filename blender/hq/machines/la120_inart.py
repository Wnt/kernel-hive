"""Drawn boards, chip tops and labels inside the LA120 (art stage, no Blender).

Places come from la120_layout.py; photos and drawings were only looked at.  `la120_boards.png`: the four boards, both sides;
`la120_inside.png`: chip tops, labels and flat colours for bits.Kit.
"""

import math
import random

import art
from inside_art import PAD, Board, lines, mix, pack, sheet, tight
from machines import la120_layout as lay
from machines.vt100_inside_art import chip_name, dip_top

K = 8  # pixels a millimetre of the logic board
SIZE = (4096, 4096)
GREEN, TIN = (52, 86, 58), (172, 182, 158)

EXTRA = {
    "alu": (190, 192, 190), "aludark": (138, 141, 141), "chromate": (178, 160, 104), "motorgrey": (126, 132, 134), "nylon": (226, 222, 206),
    "yellowcap": (222, 188, 40), "bluecap": (24, 84, 150), "jblue": (22, 82, 190), "cement": (24, 24, 26), "band0": (176, 128, 84),
    "band1": (120, 72, 46), "band2": (196, 156, 110), "copper": (176, 98, 48), "winding": (150, 78, 40), "lamination": (92, 92, 94), "varnish": (96, 62, 34),
    "canblue": (52, 88, 132), "canblack": (34, 34, 38), "fuseglass": (186, 192, 190), "foam": (26, 26, 27), "inkribbon": (22, 20, 22), "gearblack": (30, 30, 32),
    "beltblack": (26, 26, 28), "ralu": (150, 152, 152), "switchblack": (24, 24, 26), "plate": (34, 35, 37), "beige": (214, 206, 180), "spool": (168, 170, 168),
    "wgrey": (150, 150, 152), "wwhite": (222, 220, 210), "wbrown": (104, 62, 40), "orangew": (222, 108, 40), "tie": (228, 226, 216), "wpink": (232, 186, 190), "clipdark": (66, 64, 60), "capor": (206, 150, 60),
}  # fmt: skip


def pins(x, y, n, wide, up):
    """Pin places of a chip whose rows run up the board (`up`) or across it."""
    out = []
    for i in range(n // 2):
        t = (i - (n / 2 - 1) / 2) * 2.54
        for s in (-1, 1):
            out.append((x + s * wide / 2, y + t) if up else (x + t, y + s * wide / 2))
    return out


def tracks(b, pts, n, tint, seed, far=52, wide=2):
    """Runs from pin to pin with cut corners."""
    r = random.Random(seed)
    for _ in range(n):
        x0, y0 = r.choice(pts)
        near = [p for p in pts if 5 < abs(p[0] - x0) + abs(p[1] - y0) < far]
        if not near:
            continue
        x1, y1 = r.choice(near)
        off, c = r.choice((-3.4, -2.6, -1.8, 1.8, 2.6, 3.4)), 1.2
        mid = x0 + off
        sy, sx = (1 if y1 > y0 else -1), (1 if x1 > mid else -1)
        if abs(y1 - y0) < 2 * c or abs(x1 - mid) < c:
            continue
        run = [
            (x0, y0),
            (mid - math.copysign(c, off), y0),
            (mid, y0 + sy * c),
            (mid, y1 - sy * c),
            (mid + sx * c, y1),
            (x1, y1),
        ]
        b.d.line([b.px(*p) for p in run], fill=tint, width=wide, joint="curve")
        if r.random() < 0.5:
            b.dot(mid, (y0 + y1) / 2, 0.5, TIN, mix(b.mask, (0, 0, 0), 0.5))


def run(b, pts, w, tint):
    b.d.line([b.px(*p) for p in pts], fill=tint, width=round(w * b.k), joint="curve")


def all_pins():
    return [p for q in lay.CHIPS.values() for p in pins(q[0], q[1], q[2], q[3], True)]


def logic():
    b = Board(lay.LW, lay.LH, GREEN, lambda u, v: (u * K, v * K), 5, TIN, K)
    dim, lite = mix(GREEN, (150, 160, 70), 0.28), mix(GREEN, TIN, 0.72)
    r = random.Random(8)
    for _ in range(330):  # the other side's runs show through the laminate as olive lines, most of them level
        x, y = r.uniform(4, 370), r.uniform(134, 284)
        n, ln = r.randint(1, 6), r.uniform(12, 70)
        for i in range(n):
            run(b, [(x, y + i * 1.27), (min(x + ln, 384), y + i * 1.27)], 0.4, dim)
    pts = all_pins()
    tracks(b, pts, 900, lite, 9)
    for x, n in ((174, 11), (199, 9), (221, 8), (146, 7)):  # bus bundles down from the processor to the memory
        for i in range(n):
            u = x + (i - n / 2) * 1.27
            run(
                b,
                [(u, 176 + abs(i - n / 2) * 1.2), (u, 232), (u + (i - n / 2) * 2.2, 240), (u + (i - n / 2) * 2.2, 262)],
                0.45,
                lite,
            )
    for w, p in ((1.6, [(112, 141), (120, 133), (344, 133)]), (1.2, [(108, 146), (118, 136), (300, 136)]), (1.2, [(60, 133), (40, 155), (22, 155)]),
                 (3.0, [(4, 283), (120, 283)]), (3.0, [(150, 283), (300, 283)]), (2.2, [(372, 120), (372, 270)]), (1.4, [(4, 262), (70, 262), (80, 272), (170, 272)]),
                 (1.6, [(96, 130), (96, 158), (108, 170)]), (1.2, [(232, 246), (232, 283)]), (2.0, [(377, 130), (377, 284)])):  # fmt: skip
        run(b, p, w, TIN)
    for u0, u1 in ((104.0, 106.6), (139.5, 142.2), (145, 147.6)):  # tinned bars between the heat sinks
        b.d.rectangle((*b.px(u0 + 30, 38), *b.px(u1 + 30, 122)), fill=TIN)
    for v in (52, 72, 88, 104, 118):  # motor current runs under the parts between the sinks
        run(b, [(100, v), (112, v), (118, v + 5), (132, v + 5)], 1.8, lite)
    for x, y, n, w in [*lay.BARE, *lay.GRID]:
        for p in pins(x, y, n, w, True):
            b.dot(*p, 0.75, TIN, mix(GREEN, (0, 0, 0), 0.5))
    for p in pts:
        b.dot(*p, 0.75, PAD, mix(GREEN, (0, 0, 0), 0.4))
    for x, y, up, _ in lay.SMALL:
        for s in (-1, 1):
            b.dot(x + (0 if up else s * 4.4), y + (s * 4.4 if up else 0), 0.7, PAD)
    for x, y in (
        *lay.SCREWS,
        *(
            ((x - 45) / 2.8, (y - 32) / 2.8)
            for x, y in ((136, 797), (413, 798), (543, 798), (669, 800), (669, 522), (136, 519), (414, 520))
        ),
    ):
        b.dot(x, y, 2.6, TIN, (16, 18, 16))
    x, y, w, h = lay.CRYSTAL
    b.rect(x, y, w + 3.4, h + 3.4, outline=TIN, width=9)
    word = {"SIDE 1": (483, 783), "C8 CDEFHK": (546, 780), "5012080 JP3": (655, 773), "J11": (492, 806), "J12": (629, 806), "E43": (82, 780), "E41": (134, 822),
            "E28": (380, 824), "E26": (418, 827), "E23": (534, 827), "E17": (708, 827), "E12": (765, 824), "E8": (829, 822), "E6": (888, 822), "E4": (947, 822),
            "J8": (356, 795), "J7": (408, 492)}  # fmt: skip
    for s, (px, py) in word.items():  # only what the photo lets one read
        b.word((px - 45) / 2.8, (py - 32) / 2.8, s, 2.5)
    w, h = 6.2, 37
    x, y = b.px((57 - 45) / 2.8, 102)
    lab, d = sheet(h, w, K, (232, 230, 220))
    lines(lab, 3 * K, 1.2 * K, ["M7081-00"], 2.6 * K, (40, 40, 44))
    b.im.paste(lab.rotate(90, expand=True), (round(x - w * K / 2), round(y - h * K / 2)))
    return b.im


def solder(w, h, pts, mask, seed, k, n=500, more=()):
    """Solder side as one sees it after turning the board over from left to right."""
    b = Board(w, h, mask, lambda u, v: ((w - u) * k, v * k), seed, TIN, k)
    tint = mix(mask, TIN, 0.6)
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.choice(pts)
        s, ln = r.choice((-1, 1)), r.uniform(6, 48)
        x1 = min(max(x + s * ln, 3), w - 3)
        run(b, [(x, y), (x1, y), (x1 + s, y + r.choice((-1, 1)))], 0.5, tint)
    for q in more:
        b.d.rectangle((*b.px(max(q[0], q[2]), q[1]), *b.px(min(q[0], q[2]), q[3])), fill=tint)
    for p in pts:
        b.dot(*p, 0.95, (204, 206, 200))
    return b.im


def regulator():
    """Almost all of side 1 is one ground plane, cut out round the pads (print set sheet 22)."""
    k = 7
    mask = mix(GREEN, TIN, 0.12)
    b = Board(lay.RW, lay.RH, mask, lambda u, v: (u * k, v * k), 4, TIN, k)
    isle = mix(GREEN, (22, 34, 24), 0.45)
    for x, y, *_ in lay.REG_BOX:
        b.rect(x, y, 10, 9, fill=isle)
    for x, y in lay.REG_SMALL:
        for s in (-1, 1):
            b.dot(x + s * 4.4, y, 1.6, isle)
    for x, y, n, w, *_ in lay.REG_CHIPS:
        b.rect(x, y, n * 1.27 + 5, w + 5, fill=isle)
        for p in pins(x, y, n, w, False):
            b.dot(*p, 0.75, PAD)
    for (x, y), a, c in ((lay.REG_J1, 27, 20), (lay.REG_J2, 20, 16)):
        b.rect(x, y, a, c, fill=isle)
    run(b, [(188, 6), (188, 100)], 1.2, isle)
    run(b, [(6, 5), (186, 5), (189, 9)], 1.4, isle)
    run(b, [(6, 5), (3, 9), (3, 44), (14, 56), (60, 56)], 1.4, isle)
    for x, y in lay.REG_SMALL:
        for s in (-1, 1):
            b.dot(x + s * 4.4, y, 0.8, PAD)
    b.word(96, 58, "SIDE 1", 2.4)
    b.word(96, 65, "CS CDEF", 2.4)
    b.word(150, 3, "5413044", 2.0)
    for s, (x, y) in (("J1", lay.REG_J1), ("J2", lay.REG_J2)):
        b.word(x - 15, y, s, 2.2, 90)
    return b.im


def keyboard(w, h, chips, small):
    k = 4
    b = Board(w, h, GREEN, lambda u, v: (u * k, v * k), 6, TIN, k)
    pts = [p for q in chips for p in pins(q[0], q[1], q[2], q[3], False)]
    r = random.Random(3)
    for _ in range(170 if w > 200 else 60):
        x, y, ln = r.uniform(4, w - 40), r.uniform(26, h - 8), r.uniform(12, 90)
        run(b, [(x, y), (min(x + ln, w - 4), y), (min(x + ln, w - 4), min(y + 12, h - 3))], 0.5, mix(GREEN, TIN, 0.55))
    if pts:
        tracks(b, pts, 90, mix(GREEN, TIN, 0.65), 2, 90, 1)
    for p in pts:
        b.dot(*p, 0.8, PAD)
    for x, y in small:
        for s in (-1, 1):
            b.dot(x, y + s * 4.4, 0.8, PAD)
    return b.im


def switch_pads(w, h, k=3):
    """Solder side of a key board: a pair of joints under every key, runs in rows and columns."""
    b = Board(w, h, (44, 78, 52), lambda u, v: ((w - u) * k, v * k), 7, TIN, k)
    tint = mix((44, 78, 52), TIN, 0.6)
    y = 30.0
    while y < h - 6:
        run(b, [(6, y), (w - 6, y)], 0.8, tint)
        x = 14.0 + (y * 0.31) % 9
        while x < w - 6:
            run(b, [(x, y), (x + 4, y - 5), (x + 4, y - 15)], 0.6, tint)
            b.dot(x, y, 1.3, (206, 208, 202))
            b.dot(x + 4, y - 5, 1.3, (206, 208, 202))
            x += 19.05
        y += 19.05
    return b.im


def boards(a):
    im = art.Image.new("RGB", SIZE, (60, 80, 60))
    out = {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / SIZE[0], 1 - (y + pic.height) / SIZE[1], (x + pic.width) / SIZE[0], 1 - y / SIZE[1])

    put("logic", logic(), 0, 0)
    pts = [
        *all_pins(),
        *((x + (0 if up else s * 4.4), y + (s * 4.4 if up else 0)) for x, y, up, _ in lay.SMALL for s in (-1, 1)),
    ]
    planes = [(4, 8, 96, 60), (4, 66, 96, 124), (168, 8, 300, 40), (306, 8, 380, 122), (180, 60, 290, 122)]
    put("under_logic", solder(lay.LW, lay.LH, pts, (44, 78, 52), 12, 4, 900, planes), 0, 2340)
    put("regulator", regulator(), 1560, 2340)
    flat = [(x + s * 4.4, y) for x, y in lay.REG_SMALL for s in (-1, 1)]
    put(
        "under_regulator",
        solder(lay.RW, lay.RH, flat, (44, 78, 52), 15, 4, 60, [(6, 92, 60, 128), (66, 92, 184, 128), (20, 40, 80, 60)]),
        2900,
        2340,
    )
    put("keyboard", keyboard(lay.KW, lay.KH, lay.KEY_CHIPS, lay.KEY_SMALL), 1560, 3270)
    put("under_keyboard", switch_pads(lay.KW, lay.KH), 2910, 2880)
    put("pad", keyboard(lay.NW, lay.NH, lay.PAD_CHIPS, []), 3100, 0)
    put("under_pad", switch_pads(lay.NW, lay.NH), 3510, 0)
    art.ImageDraw.Draw(im).rectangle((3110, 700, 3140, 730), fill=(150, 158, 104))
    out["edge"] = (3125 / SIZE[0], 1 - 715 / SIZE[1])
    im.save(f"{a}/la120_boards.png")
    return out


# --- labels ----------------------------------------------------------------------------------------


def motor_label():
    """Wrap-round label of the carriage motor; the small print cannot be read in the photo and is drawn as bars."""
    k = 14
    im, d = sheet(62, 34, k, (206, 208, 206))
    red, ink = (176, 32, 40), (60, 60, 64)
    d.rectangle((0, 0, 62 * k, 9 * k), fill=red)
    d.rectangle((0, 28 * k, 62 * k, 34 * k), fill=red)
    lines(im, 4 * k, 2.6 * k, ["PERMANENT MAGNET MOTOR"], 3.6 * k, (236, 232, 226), 54 * k, spec="Helvetica:bold")
    lines(im, 4 * k, 29.3 * k, ["HITACHI, LTD."], 2.8 * k, (236, 232, 226), spec="Helvetica:bold")
    r = random.Random(2)
    for i in range(6):
        x = 4.0
        while x < 56:
            w = r.uniform(3, 9)
            d.rectangle(
                (x * k, (11.4 + i * 2.7) * k, min(x + w, 58) * k, (12.4 + i * 2.7) * k),
                fill=mix(ink, (206, 208, 206), 0.35),
            )
            x += w + 1.6
    return im


def hand_label():
    """Yellow warning sign: a hand in a ring, struck through."""
    k = 14
    im, d = sheet(24, 24, k, (236, 194, 30))
    ink = (30, 28, 26)
    d.ellipse((4 * k, 4 * k, 20 * k, 20 * k), outline=ink, width=round(1.3 * k))
    d.rounded_rectangle((9 * k, 11 * k, 15 * k, 16.6 * k), 1.4 * k, fill=ink)
    for i in range(4):
        d.rounded_rectangle(
            ((9 + i * 1.6) * k, (7.4 - (i in (1, 2)) * 0.8) * k, (10.2 + i * 1.6) * k, 12 * k), 0.6 * k, fill=ink
        )
    d.line((6.4 * k, 6.4 * k, 17.6 * k, 17.6 * k), fill=ink, width=round(1.3 * k))
    return im


def head_label():
    """Cream label on the print head: a dozen centred lines too small to read in the photo."""
    k = 16
    im, d = sheet(24, 30, k, (222, 218, 202))
    r = random.Random(6)
    for i in range(11):
        w = r.uniform(12, 20)
        x = 12 - w / 2
        while x < 12 + w / 2:
            q = r.uniform(1.4, 3.4)
            d.rectangle(
                (x * k, (3 + i * 2.35) * k, min(x + q, 12 + w / 2) * k, (3.9 + i * 2.35) * k), fill=(74, 72, 70)
            )
            x += q + 0.7
    return im


def fan_label():
    im, d = sheet(36, 36, 8, (196, 198, 196))
    for i in range(5):
        d.rectangle((60, 70 + i * 34, 228 - (i % 3) * 30, 82 + i * 34), fill=(84, 86, 90))
    return im


def warning():
    k = 12
    im, d = sheet(60, 30, k, (226, 224, 214))
    d.rectangle((0, 0, 60 * k - 1, 30 * k - 1), outline=(170, 40, 36), width=8)
    t = tight("CAUTION", 7 * k, (170, 40, 36), "Helvetica:bold", 46 * k)
    im.paste(t, (round((im.width - t.width) / 2), 3 * k), t)
    for i in range(4):
        d.rectangle((6 * k, (14 + i * 3.6) * k, (54 - (i == 3) * 18) * k, (15.3 + i * 3.6) * k), fill=(74, 74, 78))
    return im


def gear_face():
    """Side of the fine-toothed gears: a web with holes."""
    k = 12
    im, d = sheet(44, 44, k, (34, 34, 36))
    d.ellipse((3 * k, 3 * k, 41 * k, 41 * k), fill=(24, 24, 26))
    d.ellipse((14 * k, 14 * k, 30 * k, 30 * k), fill=(38, 38, 40))
    return im


def paint_roll():
    """End of a wound ribbon spool: fine rings."""
    k = 8
    im, d = sheet(75, 75, k, (26, 24, 26))
    for i in range(24):
        q = 37 - i
        d.ellipse(
            ((37.5 - q) * k, (37.5 - q) * k, (37.5 + q) * k, (37.5 + q) * k),
            outline=(44, 40, 44) if i % 3 else (62, 58, 62),
            width=2,
        )
    return im


def windings():
    im, d = sheet(24, 12, 10, (150, 78, 40))
    for i in range(40):
        d.line((i * 6, 0, i * 6 + 3, 120), fill=(92, 44, 22), width=2)
        d.line((i * 6 + 3, 0, i * 6 + 6, 120), fill=(196, 122, 74), width=1)
    return im


def laminations():
    im, d = sheet(20, 20, 10, (96, 96, 98))
    for i in range(50):
        d.line((0, i * 4, 200, i * 4), fill=(66, 66, 68) if i % 2 else (120, 120, 120), width=2)
    return im


def artwork(a):
    pics, seen = [], set()
    for q in (*lay.CHIPS.values(), *lay.REG_CHIPS, *lay.KEY_CHIPS, *lay.PAD_CHIPS):
        n = chip_name(q)
        if q[5] in "cr" and n not in seen:
            seen.add(n)
            pics.append((n, dip_top(q[2], q[3], q[4], q[5])))
    pics += [("motorlabel", motor_label()), ("hand", hand_label()), ("headlabel", head_label()), ("fanlabel", fan_label()), ("caution", warning()), ("gear", gear_face()),
             ("roll", paint_roll()), ("wound", windings()), ("lams", laminations())]  # fmt: skip
    uv, rects = pack(pics, f"{a}/la120_inside.png", (2048, 2048), EXTRA)
    return {"in_boards": boards(a), "in_uv": uv, "in_rects": rects}


__all__ = ["artwork"]
