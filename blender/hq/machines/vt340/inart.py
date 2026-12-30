"""Drawn boards, chip tops and metal inside the VT-340 (art stage, no Blender). Places come from layout.py."""

import random

import art
from inside_art import Board, grey_text, mix, pack, sheet
from machines.vt340 import art as vt340_art
from machines.vt340 import layout as lay
from machines.vt100.inside_art import EXTRA as VT100

# bare glass fibre with tinned tracks, as on the keyboard's own boards
GREEN, TRACE, SOLDER, SILK = (148, 161, 143), (104, 111, 106), (206, 208, 202), (232, 232, 224)
EXTRA = VT100 | {
    "redres": (150, 44, 34), "silver": (190, 192, 194), "zincs": (158, 160, 158), "coppers": (190, 104, 48), "nylonold": (222, 214, 190), "bakelite": (112, 70, 46),
    "clear": (206, 212, 210), "comb": (156, 159, 164), "tile": (28, 28, 30), "goldsteel": (176, 166, 110), "terracotta": (168, 88, 56), "alucan": (186, 188, 190),
    "canblue": (54, 88, 132), "wwire": (228, 226, 220), "tapey": (196, 168, 92), "steelgrey": (112, 110, 104), "seleniumred": (170, 60, 36), "lace": (150, 74, 50),
}  # fmt: skip


def chip_top(pins, wide, dark=True):
    k = 8
    w, h = round((pins / 2 * 2.54 + 0.6) * k), round((wide - 2) * k)
    bg = (42, 42, 45) if dark else (150, 146, 140)
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=mix(bg, (255, 255, 255), 0.1), width=2)
    d.pieslice((-k, h / 2 - k, k, h / 2 + k), -90, 90, fill=mix(bg, (0, 0, 0), 0.5))
    grey_text(d, w * 0.2, h * 0.32, w * 0.62, 2, 9, mix(bg, (255, 255, 255), 0.28), pins)
    return im.rotate(90, expand=True)


def board(w, h, chips, seed, k=5.0, back=False, loose=0):
    """One side of a two-sided board: straight tracks down on one side and across on the other, a pad for every pin.
    The back is drawn as seen through the board, as `vt52_boards.pcb` lays it on."""
    b = Board(w, h, GREEN, lambda u, v: (u * k, v * k), seed, TRACE, k)
    r = random.Random(seed + back)
    rows = sorted({round(c[1]) for c in chips})
    cols = sorted({round(c[0]) for c in chips})
    lane = mix(GREEN, TRACE, 0.8)
    if back:
        for x in cols:  # bundles along the length
            for i in range(-7, 8):
                a, c = r.uniform(8, h * 0.4), r.uniform(h * 0.55, h - 8)
                p = [(x + i * 1.27, a), (x + i * 1.27, (a + c) / 2), (x + i * 1.27 + r.choice((-2.54, 0, 2.54)), (a + c) / 2 + 3), (x + i * 1.27 + 0, c)]
                b.d.line([b.px(*q) for q in p], fill=lane, width=3)
    else:
        for y in rows:  # bundles across, between the rows of chips
            for i in range(9):
                a, c = r.uniform(6, w * 0.4), r.uniform(w * 0.5, w - 6)
                yy = y + 9.6 + i * 0.95
                b.d.line([b.px(a, yy), b.px(c, yy), b.px(min(c + 4, w - 2), yy + r.choice((-3, 3)))], fill=lane, width=3)
        for x, y, n, wd in chips:
            if r.random() < 0.6:
                j = r.randrange(n // 2)
                b.d.line([b.px(x - wd / 2, y + (j - n / 4) * 2.54), b.px(x - wd / 2 - 5, y + (j - n / 4) * 2.54 + 4)], fill=lane, width=3)
    for x, y, n, wd in chips:
        for i in range(n // 2):
            for s in (-1, 1):
                b.dot(x + s * wd / 2, y + (i - (n / 2 - 1) / 2) * 2.54, 0.85, SOLDER, None if back else (90, 90, 84))
    for _ in range(loose or round(w * h / 90)):
        b.dot(r.uniform(5, w - 5), r.uniform(5, h - 5), 0.6, mix(TRACE, SOLDER, 0.5), mix(GREEN, (0, 0, 0), 0.6))
    return b


def fingers(b, w, n):
    """Gilt contacts along the plug edge (upper edge of the picture)."""
    for i in range(n):
        x = 12 + (w - 24) * (i + 0.5) / n
        b.rect(x, 5.5, (w - 24) / n * 0.62, 9.5, fill=(206, 172, 92))


def key_switches():
    """Solder side of the switch board, which shows below the switches: rows of round joints and long tracks across."""
    w, h = lay.KEYS
    b = Board(w, h, GREEN, lambda u, v: (u * 5, v * 5), 5, TRACE, 5)
    r = random.Random(4)
    for row in range(7):
        y = 12 + row * 19.05
        for i in range(6):
            a, c = r.uniform(6, 120), r.uniform(180, w - 6)
            b.d.line([b.px(a, y + 3 + i * 1.9), b.px(c, y + 3 + i * 1.9)], fill=mix(GREEN, TRACE, 0.8), width=3)
        for col in range(17):
            x = 17 + col * 19.05
            for dx, dy in ((-3.8, 0), (-1.27, 0), (1.27, 0), (3.8, 0)):
                b.dot(x + dx, y + dy, 1.0, SOLDER)
    b.word(300, 139, "VD-42", 3, ink=(60, 70, 50))
    return b.im


def backplane():
    """Wire side: a field of square pins with wrapped wires."""
    w, h, k = 222, 78, 7
    im, d = sheet(w, h, k, (74, 78, 58))
    r = random.Random(3)
    for i in range(3 * 2):
        y = (9.5 + 24 * (i // 2) + (5 if i % 2 else 0)) * k
        for j in range(42):
            x = (12 + j * 4.7) * k
            d.rectangle((x - 4, y - 4, x + 4, y + 4), fill=(206, 184, 120))
    tones = ((196, 60, 44), (222, 216, 200), (58, 96, 150), (226, 196, 70), (70, 130, 84), (40, 40, 42))
    for _ in range(330):
        x, y = (12 + r.randrange(42) * 4.7) * k, (9.5 + 24 * r.randrange(3) + 5 * r.randrange(2)) * k
        x1, y1 = (12 + r.randrange(42) * 4.7) * k, (9.5 + 24 * r.randrange(3) + 5 * r.randrange(2)) * k
        c = r.choice(tones)
        ym = (y + y1) / 2 + r.uniform(-60, 60)
        for off, col in ((2, mix(c, (0, 0, 0), 0.6)), (0, c)):
            d.line([(x, y + off), (x + r.uniform(-14, 14), ym + off), (x1, ym + off), (x1, y1 + off)], fill=col, width=3)
    return im


def lamination():
    im, d = sheet(60, 60, 8, (112, 110, 104))
    for i in range(0, 480, 5):
        d.line((0, i, 480, i), fill=(66, 64, 60) if i % 2 else (150, 148, 140), width=1)
    return im


def winding():
    im, d = sheet(60, 30, 10, EXTRA["coppers"])
    for i in range(75):
        d.line((i * 8, 0, i * 8, 300), fill=mix(EXTRA["coppers"], (70, 26, 6), 0.45), width=2)
    return im.rotate(90, expand=True)


def open_art(a):
    made = vt340_art.artwork(a)
    at = art.Atlas(4096, 3840, bg=(*GREEN, 255), pad=6)
    rects = {}
    (w, h), (kw, kh) = lay.BOARD, lay.KEYS
    pics = []
    for i in range(3):
        chips = lay.logic(i)
        for back in (False, True):
            b = board(w, h, chips, 20 + i, 4, back)
            fingers(b, w, 43)
            if not back:
                b.word(190, 292, f"VT 340  {i + 1}", 3.4, ink=SILK)
            pics.append((f"logic{i}" + ("_under" if back else ""), b.im))
    vw, vh = lay.VIDEO
    spots = [(40 + 34 * i, 24, 14, 7.62) for i in range(4)]
    pics += [("video", board(vw, vh, spots, 41, 4).im), ("video_under", board(vw, vh, spots, 41, 4, True, 700).im)]
    # the chips of the keyboard board lie along it: drawn on end and turned
    ends = [(y, kw - x, n, wd) for x, y, n, wd in lay.KEY_CHIPS]
    keys, keys_under = (board(kh, kw, ends, 51, 4, back).im.rotate(-90, expand=True) for back in (False, True))
    pics += [("keylogic", keys), ("keylogic_under", keys_under), ("keyboard", key_switches()), ("backplane", backplane())]
    for n, im in sorted(pics, key=lambda q: -q[1].height):
        rects[n] = at.add(im)
    q = at.add(art.Image.new("RGB", (16, 16), (172, 174, 140)))
    rects["edge"] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    at.im.convert("RGB").save(f"{a}/vt340_boards.png")
    tops = [(f"t{n}", chip_top(n, wd)) for n, wd in ((14, 7.62), (16, 7.62), (24, 15.24))]
    uv, inside = pack([*tops, ("lamin", lamination()), ("winding", winding())], f"{a}/vt340_inside.png", (2048, 1024), EXTRA)
    return made | {"in_uv": uv, "in_rects": inside, "in_boards": rects}
