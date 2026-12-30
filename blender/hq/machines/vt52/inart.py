"""Drawn boards, chip tops, labels and metal inside the VT52 (art stage, no Blender).

Places come from layout.py, photos were only looked at.  `vt52_boards.png`: the boards, component and solder side;
`vt52_inside.png`: chip tops, labels and flat colours for bits.Kit.
"""

import math
import random

import art
from inside_art import Board, contacts, grey_text, lines, mix, pack, sheet
from machines.vt52 import art as vt52_art
from machines.vt52 import layout as lay
from machines.vt100.inside_art import EXTRA as VT100

K = 4.4
BEIGE, SHADE, ORANGE = (214, 186, 140), (150, 124, 86), (214, 132, 84)
GREEN, TRACE, SOLDER = (92, 142, 122), (112, 104, 78), (204, 206, 198)

EXTRA = VT100 | {
    "darkblue": (34, 62, 104), "trimred": (206, 44, 44), "lilac": (150, 146, 206), "yellow": (222, 210, 120), "terracotta": (168, 88, 56),
    "memory": (118, 116, 120), "chipblue": (38, 74, 108), "capwhite": (222, 224, 224), "capblue": (32, 98, 196), "lamin": (128, 128, 130),
    "foil": (204, 112, 48), "brassplate": (150, 140, 104), "wviolet": (142, 82, 130), "wteal": (52, 128, 124), "nut": (84, 58, 160),
    "sinkgrey": (62, 64, 76), "paste": (226, 228, 232), "nylonold": (222, 214, 190), "bobbin": (92, 40, 34), "keyframe": (24, 24, 25),
    "wwire": (228, 226, 220), "copperwire": (206, 112, 46), "silver": (190, 192, 194), "greentape": (22, 92, 66), "slot": (58, 60, 58),
    "bakelite": (150, 108, 76), "bluewire": (38, 84, 150), "zincs": (150, 156, 164), "clear": (206, 212, 210), "wgrn": (32, 128, 82),
}  # fmt: skip


def chip_top(pins, wide, kind=""):
    """Moulded chip top; its print cannot be read in any picture, so it is only two lines of grey letters."""
    k = 8
    w, h = round((pins / 2 * 2.54 + 0.6) * k), round((wide - 2) * k)
    bg = {"m": EXTRA["memory"], "b": EXTRA["chipblue"]}.get(kind, (42, 42, 45))
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=mix(bg, (255, 255, 255), 0.1), width=2)
    d.pieslice((-k, h / 2 - k, k, h / 2 + k), -90, 90, fill=mix(bg, (0, 0, 0), 0.5))
    grey_text(d, w * 0.2, h * 0.32, w * 0.62, 2, 9, mix(bg, (255, 255, 255), 0.28), pins)
    return im.rotate(90, expand=True)


def base(w, h, seed):
    """Unprinted paper laminate with the maker's orange marks in columns, as on every board of the machine."""
    b = Board(w, h, BEIGE, lambda u, v: (u * K, v * K), seed, SHADE, K)
    r = random.Random(seed)
    noise = art.Image.effect_noise((round(w * K / 40), round(h * K / 40)), 40).resize(b.im.size, art.Image.BICUBIC)
    dirt = art.Image.new("RGB", b.im.size, mix(BEIGE, (120, 90, 54), 0.4))
    b.im.paste(dirt, (0, 0), noise.point(lambda v: max(0, min(34, v - 120))))
    b.d = art.ImageDraw.Draw(b.im)
    word = art.text("MA7FR", "Courier New:bold", 4.6 * K, ORANGE, 1).rotate(90, expand=True)
    faint = word.getchannel("A").point(lambda v: v * 0.9)
    for i, x in enumerate(range(14, int(w), 27)):
        for y in range(16 + (i % 3) * 14, int(h) - 12, 44):
            if (i + y // 44) % 4 == 3:
                a, c = b.px(x, y)
                for q in range(12):  # round mark
                    t = 2 * math.pi * q / 12
                    b.d.line(
                        (a + 6 * math.cos(t), c + 6 * math.sin(t), a + 12 * math.cos(t), c + 12 * math.sin(t)),
                        fill=mix(BEIGE, ORANGE, 0.8),
                        width=2,
                    )
            else:
                a, c = b.px(x + r.uniform(-1, 1), y)
                b.im.paste(word, (round(a), round(c)), faint)
    return b


def wires(b, runs, flat=False):
    """Bridges of bare wire with the shade they throw."""
    for x, a, c in runs:
        p, q = ((a, x), (c, x)) if flat else ((x, a), (x, c))
        for off, col, w in ((0.28, SHADE, 3), (0, (96, 94, 90), 3), (-0.09, (206, 206, 202), 1)):
            b.d.line([b.px(p[0] + off, p[1] + off), b.px(q[0] + off, q[1] + off)], fill=col, width=w)
        for e in (p, q):
            b.dot(*e, 0.42, (84, 74, 58))


def rut():
    b = base(lay.BW, lay.RUT_D, 3)
    keep = [(x, y, 19, 19) for x, y in lay.ROTARY] + [(x, y, 9, 18) for x, y in lay.SLIDES] + [(*lay.PLUG_KEYS, 5, 16), (*lay.CARD_EIA, 77, 26),
            (*lay.CRYSTAL, 13, 13), *((x, y, 7, 13) for x, y in lay.RUT_EMPTY)]  # fmt: skip
    wires(b, lay.jumpers(lay.RUT, lay.BW, lay.RUT_D, 820, 11, keep))
    for x, y in (*lay.discs(lay.RUT, lay.BW, lay.RUT_D), (190.6, 9), (330, 150)):
        b.dot(x, y, 0.6, (84, 74, 58))
    for x, y in lay.RUT_EMPTY:  # places for four more ROMs, not fitted
        for i in range(8):
            for s in (-1, 1):
                b.dot(x + s * 3.81, y + (i - 3.5) * 2.54, 0.45, (84, 74, 58))
    b.dot(238, 164, 3.2, (30, 28, 26))
    return b.im


def dp():
    b = base(lay.BW, lay.DP_D, 5)
    keep = [
        (*lay.CARD_CHAR, 77, 27),
        (*lay.HEADER_DP, 4, 17),
        ((lay.EDGE_DP[0] + lay.EDGE_DP[1]) / 2, lay.EDGE_DP[2], 42, 8),
        (*lay.SILVER_DP, 4, 12),
        (*lay.SHIELD_DP, 14, 14),
        *((x, y, 7, 7) for x, y in lay.NUTS),
    ]
    wires(b, lay.jumpers([*lay.DP, *lay.MEMORY], lay.BW, lay.DP_D, 1080, 17, keep))
    b.word(lay.HALF + 11, 47, "54-11745-00", 3.4, -90, (52, 44, 36), "Helvetica")
    return b.im


def monitor():
    b = base(lay.BW, lay.MH, 9)
    r = random.Random(4)
    for _ in range(90):  # short bridges between the parts
        x, y = r.uniform(8, lay.BW - 8), r.uniform(8, lay.MH - 26)
        if abs(x - lay.HALF) > 52:
            wires(b, [(x, y, y + r.choice((7.6, 10.2, 12.7)))])
    for x, y in lay.MON_RES:
        for s in (-1, 1):
            b.dot(x, y + s * 5, 0.5, (84, 74, 58))
    for x, y in lay.CAP_HOLES:  # the terminals of the big capacitors come through here
        b.dot(x, y, 5.2, (20, 19, 18))
    for x in (28, lay.HALF, lay.BW - 28):
        b.dot(x, lay.MH - 0.5, 5.0, (24, 22, 20))
    return b.im


def keyboard():
    b = base(lay.KEY_W, lay.KEY_H, 7)
    chips = [(q[0] - lay.KEY_X0, lay.KEY_Q1 - q[1], q[2], q[3]) for q in lay.KEY_CHIPS]
    turned = [(y, x, n, w) for x, y, n, w in chips]
    wires(b, lay.jumpers(turned, 92, lay.KEY_W, 330, 23), True)
    wires(b, [(x + 176, a, c) for x, a, c in lay.jumpers([], 24, lay.KEY_W, 40, 29)], True)
    return b.im


def solder(w, h, seed, chips, k=3.0):
    """Green solder side: bundles of dark tracks that turn at 45 degrees, rows of solder joints."""
    b = Board(w, h, GREEN, lambda u, v: (u * k, v * k), seed, TRACE, k)
    r = random.Random(seed)
    much = w * h / 91000  # as many as on the keyboard board, by area
    for _ in range(round(150 * much)):
        x, y = r.uniform(8, w - 60), r.uniform(6, h - 20)
        a, c, s = r.uniform(20, 90), r.uniform(10, 50), r.choice((-1, 1)) * r.uniform(5, 22)
        for i in range(r.randint(2, 8)):
            o = i * 2.0
            p = [
                (x + o * 0.4, y + o),
                (x + a + o * 0.4, y + o),
                (x + a + abs(s) + o * 0.4, y + s + o),
                (x + a + abs(s) + c, y + s + o),
            ]
            b.d.line([b.px(*q) for q in p], fill=mix(GREEN, TRACE, 0.85), width=2)
    for x, y, n, wd in chips:
        for i in range(n // 2):
            for t in (-1, 1):
                b.dot(x + (i - (n / 2 - 1) / 2) * 2.54, y + t * wd / 2, 0.75, SOLDER)
    for _ in range(round(260 * much)):
        x, y = r.uniform(6, w - 6), r.uniform(6, h - 6)
        for i in range(r.choice((1, 2, 2, 4))):
            b.dot(x + i * 2.54, y, 0.8, SOLDER)
    return b


def small_card(rows, seed, chips):
    b = Board(152.4, 50.8, GREEN, lambda u, v: (u * 3, v * 3), seed, TRACE, 3)
    r = random.Random(seed)
    for x0 in (12, 44, 84, 116):  # nested tracks that turn at right angles
        n, up = r.randint(6, 9), r.choice((-1, 1))
        for i in range(n):
            y = 25.4 + up * (3 + i * 2.3)
            p = [
                (x0 - 4, y),
                (x0 + 6 + i * 2.2, y),
                (x0 + 6 + i * 2.2, 25.4 - up * (18 - i * 1.6)),
                (x0 + 30, 25.4 - up * (18 - i * 1.6)),
            ]
            b.d.line([b.px(*q) for q in p], fill=TRACE, width=3)
    for x, y, n, wd in chips:
        for i in range(n // 2):
            for t in (-1, 1):
                b.dot(x + (i - (n / 2 - 1) / 2) * 2.54, y + t * wd / 2, 0.8, SOLDER)
    for x in (4, 148.4):  # the pins to the board below
        for i in range(12):
            b.dot(x, 11.4 + i * 2.54, 0.8, SOLDER)
    for x, y, s, mm in rows:
        b.word(x, y, s, mm, 0, (222, 226, 214), "Helvetica")
    return b.im


def warning():
    """The notice on the bulb; its words can be read in the photograph."""
    im, d = sheet(100, 20, 10, (232, 228, 218))
    red = (178, 44, 38)
    d.rectangle((0, 0, 999, 199), outline=red, width=5)
    rows = [
        "THIS PICTURE TUBE EMPLOYS INTEGRAL IMPLOSION",
        "PROTECTION. REPLACE WITH A TUBE OF SAME TYPE",
        "NUMBER FOR CONTINUED SAFETY.",
    ]
    lines(im, 24, 20, rows, 36, red, 950, 1.5, "Times New Roman:bold")
    return im


def tube_label():
    im, d = sheet(70, 20, 8, (226, 228, 228))
    d.rectangle((0, 0, 559, 26), fill=(120, 124, 130))
    grey_text(d, 20, 60, 500, 5, 12, (120, 122, 128), 5)
    return im


def filter_top():
    im, d = sheet(52, 30, 12, (196, 198, 202))
    lines(im, 60, 50, ["CORCOM", "EMI FILTER"], 74, (40, 40, 44), 500, 1.4, "Helvetica:bold")
    grey_text(d, 60, 270, 500, 3, 22, (70, 70, 74), 8)
    return im


def foil():
    im, d = sheet(50, 100, 8, EXTRA["foil"])
    r = random.Random(3)
    for _ in range(300):
        x = r.uniform(0, 400)
        d.line(
            (x, 0, x + r.uniform(-20, 20), 800),
            fill=mix(EXTRA["foil"], (255, 214, 160) if r.random() < 0.5 else (110, 44, 14), r.uniform(0.05, 0.3)),
            width=2,
        )
    return im


def sheets_of_steel():
    im, d = sheet(46, 40, 10, EXTRA["lamin"])
    for i in range(80):
        d.line((0, i * 5, 460, i * 5), fill=(70, 70, 74) if i % 2 else (176, 176, 178), width=2)
    return im


def winding():
    im, d = sheet(60, 30, 10, EXTRA["copperwire"])
    for i in range(75):  # along the axis of the tube
        d.line((i * 8, 0, i * 8, 300), fill=mix(EXTRA["copperwire"], (70, 26, 6), 0.45), width=2)
        d.line((i * 8 + 3, 0, i * 8 + 3, 300), fill=mix(EXTRA["copperwire"], (255, 210, 160), 0.4), width=1)
    return im.rotate(90, expand=True)


def paste():
    """White heat paste, wiped on by hand, on the flange that touches the rear plate."""
    im, d = sheet(28, 213, 6, EXTRA["sinkgrey"])
    r = random.Random(8)
    for y0, y1 in ((40, 160), (250, 620), (690, 1180)):
        side = [[(x + r.uniform(-9, 9), y) for y in range(y0, y1, 14)] for x in (26, 136)]
        d.polygon([*side[0], *side[1][::-1]], fill=EXTRA["paste"])
        for _ in range(60):  # strokes of the finger or the spatula
            x, y, n = r.uniform(30, 128), r.uniform(y0, y1 - 40), r.uniform(20, 90)
            d.line(
                (x, y, x + r.uniform(-4, 4), min(y + n, y1)),
                fill=mix(EXTRA["paste"], EXTRA["sinkgrey"], r.uniform(0.05, 0.22)),
                width=r.choice((1, 2, 4)),
            )
    return im


def open_art(a):
    made = vt52_art.artwork(a)
    sheet_ = art.Atlas(4096, 3072, bg=(*BEIGE, 255), pad=6)
    rects = {}
    kc = [(q[0] - lay.KEY_X0, lay.KEY_Q1 - q[1], q[2], q[3]) for q in lay.KEY_CHIPS]
    under = solder(lay.KEY_W, lay.KEY_H, 13, kc)
    free = art.Image.new(
        "RGB", (300, 96), GREEN
    )  # clear field with the words of the photograph, mirrored: seen from below
    for y, s in ((8, "VT51/VT50H KEYBOARD"), (52, "5411170")):
        word = art.text(s, "Courier New:bold", 24, mix(GREEN, (20, 34, 30), 0.75), 1).transpose(
            art.Image.FLIP_LEFT_RIGHT
        )
        free.paste(word, (292 - word.width, y), word)
    under.im.paste(free, (820, 500))
    for n, im in (("dp", dp()), ("rut", rut()), ("monitor", monitor()), ("keys", keyboard()), ("under_keys", under.im), ("under_plain", solder(lay.BW, lay.RUT_D, 19, [], 2.2).im),
                  ("char", small_card([(118, 44, "8K CHAR GEN", 3.4), (30, 46, "SIDE 2", 2.4)], 31, [(76, 20, 24, 15.24), (30, 22, 14, 7.62), (122, 18, 14, 7.62)])),
                  ("eia", small_card([], 37, [(50, 20, 14, 7.62), (104, 22, 14, 7.62)])),
                  ("card", base(152.4, 50.8, 41).im)):  # fmt: skip
        rects[n] = sheet_.add(im)
    for n, c in (("edge", (188, 160, 112)), ("under", GREEN)):
        q = sheet_.add(art.Image.new("RGB", (16, 16), c))
        rects[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    sheet_.im.convert("RGB").save(f"{a}/vt52_boards.png")
    pics = [
        (f"t{n}{k}", chip_top(n, wd, k))
        for n, wd, k in (
            (8, 7.62, ""),
            (14, 7.62, ""),
            (16, 7.62, ""),
            (24, 15.24, ""),
            (40, 15.24, ""),
            (16, 7.62, "m"),
            (24, 15.24, "b"),
        )
    ]
    pics += [("warning", warning()), ("tubelabel", tube_label()), ("filter", filter_top()), ("foil", foil()), ("lamin", sheets_of_steel()),
             ("winding", winding()), ("paste", paste()), ("strip", contacts(27, 9, 11, 2.3, (226, 224, 214), 5))]  # fmt: skip
    uv, inside = pack(pics, f"{a}/vt52_inside.png", (2048, 2048), EXTRA)
    made |= {"in_uv": uv, "in_rects": inside, "in_boards": rects}
    return made
