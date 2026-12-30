"""Printed matter for the inside of the MT-32: the main board, chip lids, the switch board, the display's board. One opaque sheet."""

import math
import random

import art
from machines.mt32 import board as bd
from machines.ibm5160.open_art import COLOURS, mix, pack, tracks

MASK, DEEP, COPPER, SILK = (24, 92, 58), (12, 62, 40), (96, 168, 118), (222, 228, 222)
MORE = {
    "film": (226, 142, 38), "discy": (226, 180, 104), "disco": (214, 112, 44), "teal": (70, 150, 150), "r1": (176, 92, 66), "r2": (186, 140, 104), "diode": (206, 92, 40), "brown": (104, 60, 40),
    "ceramic": (104, 92, 138), "eprom": (98, 88, 94), "lid": (196, 166, 92), "steel2": (184, 184, 176), "opto": (222, 218, 190), "xtal": (198, 190, 176), "swblue": (30, 122, 196), "swwhite": (232, 228, 220),
    "redtail": (196, 40, 44), "phen": (150, 98, 48), "phenb": (164, 116, 62), "amberplug": (206, 144, 62), "jackbody": (34, 34, 38), "grey": (142, 148, 134), "hexpost": (182, 178, 160), "bezel": (24, 24, 26),
    "reflect": (182, 186, 164), "lens": (220, 220, 214), "pot": (150, 152, 152), "tact": (52, 52, 56), "greenled": (84, 128, 80),
}  # fmt: skip


def text(im, s, x, y, mm, k, col=SILK, turn=0, spec="Nimbus Sans", w=None):
    """Printing centred on x, y (mm, y down), capitals mm high, w mm wide if given."""
    t = art.text(s, spec, mm * k * 1.37, col, 1)
    if w:
        t = t.resize((max(2, round(w * k)), t.height), art.Image.LANCZOS)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)


def pins():
    """Every solder pad: (x, y) in board millimetres, y down."""
    out = []
    dips = [(x, y, n, w, t) for x, y, n, w, t, *_ in bd.DIPS.values()] + [(*bd.CPU, 0)]
    for x, y, n, w, turn in dips:
        for s in (-1, 1):
            for i in range(n // 2):
                a, b = s * w / 2, (i - (n / 2 - 1) / 2) * 2.54
                out.append((x + b, y + a) if turn in (90, -90) else (x + a, y + b))
    x, y, w = bd.LA32
    out += [
        (x + (i - 5) * 2.54, y + (j - 5) * 2.54) for i in range(11) for j in range(11) if min(i, j, 10 - i, 10 - j) < 3
    ]
    for x, y, turn, _ in bd.AXIALS:
        out += [(x - 5, y), (x + 5, y)] if turn == 0 else [(x, y - 5), (x, y + 5)]
    out += [(x + s * 2.5, y) for x, y, *_ in (*bd.CANS, *bd.DISCS) for s in (-1, 1)]
    for x, y, w, d, ow, od, nx, ny in bd.QFPS.values():
        out += [
            (x - w / 2 + (i + 0.5) * w / nx, y + s * (od / 2 + 1.6 + (i % 3) * 1.4))
            for i in range(0, nx, 2)
            for s in (-1, 1)
        ]
    for x, y, w, _ in bd.PLUGS.values():
        n = round(w / 2.6)
        out += [(x + (i - (n - 1) / 2) * 2.5, y) for i in range(n)]
    out += [(bd.CN5[0], bd.CN5[1] + (i - 4.5) * 2.5) for i in range(10)]
    return [(x, y) for x, y in out if 1.5 < x < bd.W - 1.5 and 1.5 < y < bd.D - 1.5]


def board(back, k=8):
    im = art.Image.new("RGB", (round(bd.W * k), round(bd.D * k)), MASK)
    d, rng, pads = art.ImageDraw.Draw(im), random.Random("mt32" + str(back)), pins()

    def area(pts, col):
        d.polygon([(x * k, y * k) for x, y in pts], fill=col)

    light = mix(MASK, COPPER, 0.55)
    # the ground planes of the analogue corner and round the crystals
    area([(1, 1), (100, 1), (100, 30), (108, 44), (98, 62), (62, 66), (48, 74), (12, 84), (1, 86)], light)
    area([(0.8, 98), (4, 98), (4, 124), (0.8, 124)], light)
    area([(52, 131), (59, 131), (59, 140), (54, 142)], light)
    area([(108, 122), (132, 122), (134, 150), (108, 150)], light)
    area([(186, 14), (222, 14), (222, 40), (201, 40), (186, 34)], mix(MASK, COPPER, 0.35))
    area([(231, 96), (238, 96), (238, 124), (231, 112)], light)
    area([(98, 63), (146, 63), (146, 67.6), (98, 67.6)], light)
    for col, n in ((DEEP, 260), (COPPER, 330)):
        tracks(
            d,
            rng,
            [(x, bd.D - y) for x, y in pads],
            bd.W,
            bd.D,
            k,
            MASK if col == COPPER else mix(MASK, DEEP, 0.6),
            col,
            n,
        )
    if not back:
        # the bundles that run between the reverb chip, the memories and the synthesizer chip
        for i in range(26):
            y, c = 92 + i * 0.95, mix(MASK, COPPER, 0.8)
            pts = [
                (10 + i * 0.4, y),
                (52 + i * 0.35, y),
                (62 + i * 0.6, y + 9 + i * 0.1),
                (68 + i * 0.9, y + 9 + i * 0.1),
            ]
            d.line([(a * k, b * k) for a, b in pts], fill=c, width=2)
        for i in range(13):
            y = 156.6 - i * 0.62
            d.line(
                [(60 * k, y * k), ((200 - i) * k, y * k), ((216 - i) * k, (y - 14) * k)],
                fill=mix(MASK, COPPER, 0.6),
                width=2,
            )
    for x, y in pads:
        r = 0.9 * k
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=(204, 206, 196))
    for _ in range(230):
        x, y, r = rng.uniform(50, 235), rng.uniform(88, 150), 0.6 * k
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=(196, 202, 190))
    for x, y in bd.SCREWS:
        d.rectangle(
            [q * k for q in (max(0.6, x - 4), max(0.6, y - 4), min(bd.W - 0.6, x + 4), min(bd.D - 0.6, y + 4))],
            fill=(196, 128, 82),
        )
    d.rectangle([q * k for q in (110.4, 136, 118.4, 144)], fill=(196, 128, 82))
    d.ellipse([q * k for q in (112.5, 138, 116.5, 142)], fill=(30, 30, 30))
    if back:
        return im.transpose(art.Image.FLIP_LEFT_RIGHT).reduce(2)
    for x, y in ((4.3, 94.3), (234.5, 60.5), (234.5, 94)):
        for r, c in ((2.3, SILK), (2.0, MASK), (1.4, (200, 202, 190))):
            d.ellipse([q * k for q in (x - r, y - r, x + r, y + r)], fill=c)
    text(im, "MT-32 MAIN BOARD ASSY", 89.5, 155, 3.4, k, spec="Nimbus Mono PS", w=62)
    text(im, "79377310 00", 141, 155, 3.4, k, spec="Nimbus Mono PS", w=32)
    text(im, "ROLAND", 122.5, 65.4, 3.0, k, spec="Nimbus Mono PS", w=18.6)
    d.rectangle([q * k for q in (70, 92, 89.6, 95.7)], outline=SILK, width=2)
    for x in (76.8, 79.8, 82.6):
        d.line((x * k, 92 * k, x * k, 95.7 * k), fill=SILK, width=2)
    text(im, "M", 78.3, 93.9, 2.0, k)
    text(im, "1", 81.2, 93.9, 2.0, k)
    for n, (x, y) in bd.NAMES.items():
        text(im, n, x, y, 1.75, k, spec="Nimbus Mono PS:bold")
    for x, y, _, w, turn, *_ in bd.DIPS.values():
        q = 2.0 * k
        ox, oy = {90: (-1, 0), -90: (1, 0), 0: (0, -1), 180: (0, 1)}[turn]
        ln = next(v[2] for v in bd.DIPS.values() if v[0] == x and v[1] == y) * 0.635 + 0.6
        cx, cy = (x + ox * ln) * k, (y + oy * ln) * k
        d.arc((cx - q, cy - q, cx + q, cy + q), 0, 360, fill=SILK, width=2)
    return im


def lid(lines, n, wide, body=(46, 47, 50), ink=(176, 178, 178)):
    """Top of a plastic chip, notch at the rear end; printed lengthwise."""
    k = 9
    w, ln = round((wide - 2.0) * k), round((n * 1.27 + 0.3) * k)
    im = art.Image.new("RGB", (ln, w), body)
    d = art.ImageDraw.Draw(im)
    dark, r = mix(body, (0, 0, 0), 0.4), 0.9 * k
    d.pieslice((-r, w / 2 - r, r, w / 2 + r), -90, 90, fill=dark)
    if n >= 28 and wide > 10:
        for x in (0.14, 0.86):
            d.ellipse((ln * x - 16, w / 2 - 16, ln * x + 16, w / 2 + 16), fill=dark)
    step = w / (len(lines) + (0.6 if len(lines) > 1 else 0.4))
    for i, s in enumerate(lines):
        big = s in ("Roland", "PCM54HP")
        px = min(step * (1.02 if big else 0.72), 1.6 * ln * (0.8 if n < 24 else 0.62) / len(s))
        t = art.text(s, "Nimbus Sans", px, ink, 1)
        im.paste(
            t, (round(ln * 0.52 - t.width / 2), round(w / 2 + (i - (len(lines) - 1) / 2) * step - t.height / 2)), t
        )
    return im.rotate(-90, expand=True)


def eprom(letter):
    """Control ROM in its windowed case: the white label covers the window; rows of figures with the version dotted red."""
    k, w, ln = 9, 13.24, 35.86
    im = art.Image.new("RGB", (round(ln * k), round(w * k)), (98, 88, 94))
    d = art.ImageDraw.Draw(im)
    d.pieslice((-9, im.height / 2 - 9, 9, im.height / 2 + 9), -90, 90, fill=(60, 52, 58))
    x0, x1, y0, y1 = 5.4, 26.0, 0.8, 12.2
    d.rounded_rectangle([q * k for q in (x0, y0, x1, y1)], 6, fill=(238, 238, 234))
    dots = {"A": (1, 0, 7), "B": (1, 0, 6), "C": (2, 0, 0)}[letter]
    # the figures stand across the case, so the label is drawn upright and turned
    lab = art.Image.new("RGB", (round((y1 - y0) * k * 2), round((x1 - x0) * k * 2)), (238, 238, 234))
    e, q = art.ImageDraw.Draw(lab), 2 * k
    t = art.text(f"{letter} MT-32", "Nimbus Sans", 1.9 * q * 1.3, (40, 42, 48), 1)
    lab.paste(t, (round(1.6 * q), round(0.7 * q)), t)
    for g in range(3):
        y = 4.0 + g * 5.5
        e.line((0.6 * q, y * q, (y1 - y0 - 0.6) * q, y * q), fill=(90, 92, 98), width=3)
        for r in range(2):
            for i in range(5):
                n = i + 5 * r
                if g == 0 and n == 0:
                    continue
                cx, cy = (1.9 + i * 1.95) * q, (y + 1.5 + r * 2.4) * q
                if n == dots[g]:
                    e.ellipse((cx - 0.95 * q, cy - 0.95 * q, cx + 0.95 * q, cy + 0.95 * q), fill=(196, 44, 48))
                u = art.text(str(n), "Nimbus Sans", 1.5 * q * 1.37, (40, 42, 48), 1)
                lab.paste(u, (round(cx - u.width / 2), round(cy - u.height / 2)), u)
    lab = lab.rotate(90, expand=True).resize((round((x1 - x0) * k), round((y1 - y0) * k)), art.Image.LANCZOS)
    im.paste(lab, (round(x0 * k), round(y0 * k)))
    return im.rotate(-90, expand=True)


def la32(k=12):
    """Lid of the LA32: metal on violet ceramic, printed on end."""
    n = round(21.7 * k)
    im = art.Image.new("RGB", (n, n), (142, 138, 128))
    for s, y, mm in (("Roland", 5.4, 3.1), ("R15229851", 10.0, 1.8), ("MB87136A", 13.2, 1.8), ("JAPAN", 16.4, 1.8)):
        text(im, s, 9.6 if s == "Roland" else 10.0, y, mm, k, (52, 50, 48))
    im = im.rotate(90)
    art.ImageDraw.Draw(im).rectangle((0, 0, n - 1, n - 1), outline=(214, 212, 204), width=8)
    return im


def cpu(k=9):
    """8095 in violet ceramic: gilt lid at the middle, the index line down to it."""
    w, ln = 13.24, 61.26
    im = art.Image.new("RGB", (round(w * k), round(ln * k)), (100, 88, 134))
    d = art.ImageDraw.Draw(im)
    d.rectangle([q * k for q in (4.2, 0, 4.7, 24)], fill=(188, 160, 92))
    d.rectangle([q * k for q in (0.9, 23.6, 12.3, 37.2)], fill=(202, 170, 92), outline=(168, 138, 70), width=3)
    t = art.Image.new("RGB", (round(21 * k), round(9 * k)), (100, 88, 134))
    text(t, "C8095-90", 8, 2.2, 1.9, k, (166, 156, 190))
    text(t, "INTEL", 6, 6.4, 1.7, k, (166, 156, 190))
    im.paste(t.rotate(90, expand=True), (round(2.4 * k), round(39 * k)))
    return im


def qfp(w, h, lines, k=11):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (44, 45, 50))
    d = art.ImageDraw.Draw(im)
    for x, y in ((2.2, 2.6), (w - 2.6, h - 2.4)):
        d.ellipse([q * k for q in (x - 0.9, y - 0.9, x + 0.9, y + 0.9)], fill=(22, 22, 25))
    for s, x, y, mm, ww in lines:
        text(im, s, x, y, mm, k, (186, 188, 188), w=ww)
    return im


def flatpins(n, k=16):
    """A row of n fine leads on the board, seen from above."""
    im = art.Image.new("RGB", (n * k, 48), (28, 74, 50))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((i * k + 4, 0, i * k + 11, 47), fill=(178, 172, 154))
    return im


def phenolic(w, h, seed, copper, k=5):
    """Single-sided brown board: solder side with green mask, or its bare upper side."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (38, 92, 58) if copper else (166, 118, 62))
    d, rng = art.ImageDraw.Draw(im), random.Random(seed)
    if copper:
        pts = [(rng.uniform(4, w - 4), rng.uniform(3, h - 3)) for _ in range(round(w * 0.55))]
        tracks(d, rng, pts, w, h, k, (38, 92, 58), (112, 164, 104), round(w * 0.4))
        for x, y in pts:
            d.ellipse((x * k - 5, (h - y) * k - 5, x * k + 5, (h - y) * k + 5), fill=(206, 206, 196))
    return im


def open_art(a):
    pics = {"main": board(False), "main_b": board(True), "la32": la32(), "cpu": cpu(), "sw": phenolic(151, 35, 5, False).reduce(2), "sw_b": phenolic(151, 35, 5, True), "vr_b": phenolic(35, 22, 6, True),
            "lcd_b": phenolic(90, 25, 7, True), "row": flatpins(30),
            "IC17": qfp(20, 14, (("BOSS", 9.8, 3.8, 2.4, 9.6), ("R15229863", 8.2, 6.8, 1.35, None), ("HG61H20R36F", 9.4, 9.0, 1.35, None), ("JAPAN", 13.0, 11.2, 1.2, None))),
            "IC35": qfp(20, 14, (("Roland", 9.4, 4.0, 1.9, 7.6), ("R15229858", 8.6, 6.8, 1.35, None), ("HG61H15B59F", 9.6, 9.0, 1.35, None), ("JAPAN", 13.0, 11.2, 1.2, None))).rotate(90, expand=True)}  # fmt: skip
    for n, (_, _, p, w, _, _, lines) in bd.DIPS.items():
        if isinstance(lines, str):
            pics[n] = eprom(lines)
        elif f"{lines}{p}" not in pics:
            pics[f"{lines}{p}"] = lid(lines, p, w, (206, 202, 172), (90, 88, 74)) if n == "IC20" else lid(lines, p, w)
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE).items()}
    w = 2048
    at, used = pack(pics, w, 4096)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/mt32_inside.png")
    print("[hq] mt32_inside", w, h)
    return {"in": {"rects": rects, "patch": patch}}
