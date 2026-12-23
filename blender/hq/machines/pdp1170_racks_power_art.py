"""PDP-11/70, opened: drawn pictures of the power supplies, power control, fans and rear panels, and the pen they
are drawn with. The rest and the sheet: pdp1170_racks_inside_art.py."""

import random

import art
from machines import pdp1170_racks_layout as lay

INK, WHITE = (24, 24, 26), (232, 230, 222)


def new(w, h, k, c):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), c)
    return im, art.ImageDraw.Draw(im)


def put(im, k, s, x, y, cap, ink=INK, spec="Helvetica", anchor="l"):
    """Print with capitals `cap` mm high, middle height y."""
    art.ImageDraw.Draw(im).text(
        (x * k, (y + cap / 2) * k), s, font=art.font(spec, cap * k / 0.72), fill=ink, anchor=anchor + "s"
    )


def dec_mark(im, k, x, y, h):
    """The small upright "digital" on the regulator fronts: white blocks, one letter each."""
    d = art.ImageDraw.Draw(im)
    s = h / 7
    for i, c in enumerate("digital"):
        y0 = y + h - s * (i + 1)
        d.rectangle([q * k for q in (x, y0 + 0.2, x + s * 1.25, y0 + s - 0.2)], fill=WHITE)
        t = art.text(c, "Helvetica:bold", s * 0.95 * k, (20, 20, 22), 0).rotate(90, expand=True)
        im.paste(t, (round((x + s * 0.62) * k - t.width / 2), round((y0 + s / 2) * k - t.height / 2)), t)


def h744(k=6):
    """Regulator front: pin list, adjustment label, name."""
    w, h, _ = lay.REG
    im, d = new(w, h, k, (18, 18, 21))
    put(im, k, "PIN", 6, 12, 2.2, WHITE)
    rows = ["N C", "AC INPUT 20-30 VAC", "AC INPUT 20-30 VAC", "+ 5V OUTPUT", "GND", "GND", "+ 5V OUTPUT", "N C"]
    for i, s in enumerate(rows):
        y = 8 + 6.6 * i
        d.rectangle([q * k for q in (13, y, 17.6, y + 6.1)], fill=(214, 208, 190))
        d.rectangle([q * k for q in (18, y, 55, y + 6.1)], fill=(214, 208, 190))
        put(im, k, str(8 - i), 15.3, y + 3.1, 2.3, anchor="m")
        put(im, k, s, 19.4, y + 3.1, 2.1)
    d.rectangle([q * k for q in (15, 63, 46, 81)], fill=(214, 208, 190))
    put(im, k, "VOLTAGE", 30.5, 69, 2.5, anchor="m")
    put(im, k, "ADJUSTMENT", 30.5, 75, 2.5, anchor="m")
    d.rectangle([q * k for q in (48, 64, 57, 81)], fill=(2, 2, 2))
    d.ellipse([q * k for q in (50, 74, 54, 78)], fill=(168, 164, 150))
    dec_mark(im, k, 6, 96, 26)
    put(im, k, "power supply", 15, 100, 4.0, WHITE, "Helvetica:bold")
    put(im, k, "h744", 16, 111.5, 4.4, WHITE, "Helvetica:bold")
    put(im, k, "5V 25A", 16, 119, 2.4, WHITE)
    return im


def danger(k=2.6):
    w, h = lay.TRAFO_Y - lay.PSU_Y[0] - 4, lay.PSU_H - 6
    im, _ = new(w, h, k, (21, 21, 24))
    for y, s, c in (
        (66, "DANGER HIGH VOLTAGE", 4.6),
        (78, "UNPLUG POWER BEFORE OPENING COVER", 2.6),
        (84, "REPAIRS SHOULD BE MADE BY TRAINED PERSONNEL", 2.6),
    ):
        put(im, k, s, w - 10, y, c, (206, 204, 196), anchor="r")
    return im


def decal(unit, k=4):
    """Table on the rear plate of the drawer: which regulator feeds what."""
    im, d = new(124, 134, k, (22, 22, 25))
    c = (212, 210, 202)
    put(im, k, f"{unit} POWER SUPPLY", 4, 7, 4.2, c, "Helvetica:bold")
    put(im, k, "h7420", 4, 15, 4.4, c, "Helvetica:bold")
    heads = {"UPPER": [("E", "NOT/USED"), ("D", "RH70/& SPC"), ("C", "CENTRAL/PROCESSOR/& MEMORY/MGMT"), ("B", "CENTRAL/PROCESSOR"), ("A", "FLOATING/POINT")],
             "LOWER": [("L", "RH70"), ("K", "RH70"), ("J", "CACHE/& MEMORY/MGMT"), ("H", "CACHE")]}[unit]  # fmt: skip
    rows = {
        "D": "36 37 38/39 40 41/42 43 44",
        "C": "10 11 12/13 14 15",
        "B": "1 6 7/8 9",
        "A": "2 3/4 5",
        "L": "29 30 31/32 33/34 35",
        "K": "24 25/26 27/28",
        "J": "16 17 18",
        "H": "20 21 22",
    }
    w = 96 / len(heads)
    d.rectangle([q * k for q in (4, 21, 120, 130)], outline=c, width=2)
    for i, (n, s) in enumerate(heads):
        x = 4 + w * i
        d.line([q * k for q in (x + w, 21, x + w, 130)], fill=c, width=2)
        put(im, k, "REGULATOR", x + w / 2, 25, 1.9, c, anchor="m")
        put(im, k, n, x + w / 2, 31, 4, c, "Helvetica:bold", "m")
        for j, t in enumerate(s.split("/")):
            put(im, k, t, x + w / 2, 42 + 4 * j, 1.9, c, anchor="m")
        if n in rows:
            for j, t in enumerate(["+5V TO", "ROWS", *rows[n].split("/")]):
                put(im, k, t, x + w / 2, 72 + 5 * j, 2.1, c, anchor="m")
    d.line([q * k for q in (4, 64, 100, 64)], fill=c, width=2)
    put(im, k, "BULK", 110, 27, 2.0, c, anchor="m")
    put(im, k, "SUPPLY", 110, 31, 2.0, c, anchor="m")
    for i, t in enumerate(
        ("+15V", "+8V", "AC LOW", "DC LOW", "CLOCK") if unit == "UPPER" else ("-15V", "AC LOW", "DC LOW")
    ):
        put(im, k, t, 110, 46 + 12 * i, 2.1, c, anchor="m")
    return im


def meter(k=8):
    im, d = new(42, 42, k, (16, 16, 18))
    d.rectangle([q * k for q in (6, 16, 36, 24)], fill=(4, 4, 4), outline=(120, 118, 110), width=2)
    for i in range(6):
        put(im, k, "0", 9 + 4.8 * i, 20, 4, (220, 218, 208), "Helvetica:bold", "m")
    put(im, k, "TOTAL HOURS", 21, 29, 2.6, (200, 198, 190), anchor="m")
    return im


def outlet(d, k, x, y, w=22, h=16):
    d.rounded_rectangle(
        [q * k for q in (x - w / 2, y - h / 2, x + w / 2, y + h / 2)],
        5 * k,
        fill=(52, 50, 48),
        outline=(110, 106, 98),
        width=2,
    )
    for s in (-1, 1):
        d.rectangle([q * k for q in (x + s * 4 - 0.7, y - 5, x + s * 4 + 0.7, y + 0.5)], fill=(4, 4, 4))
    d.ellipse([q * k for q in (x - 1.8, y + 2, x + 1.8, y + 5.6)], fill=(4, 4, 4))


def p861(k=4):
    """Breaker side of the 861-D, after figure 4-11."""
    w, h = 411, 126
    im, d = new(w, h, k, (28, 28, 31))
    c = (206, 204, 196)
    for x, y, s in (
        (38, 32, "PHASE 3"),
        (38, 92, "CIRCUIT 2"),
        (80, 92, "CIRCUIT 1"),
        (112, 92, "PHASE 2"),
        (150, 92, "PHASE 1"),
    ):
        d.rectangle([q * k for q in (x - 14, y - 11, x + 14, y + 11)], fill=(10, 10, 12), outline=(92, 90, 86), width=2)
        for t in (-7, 7):
            d.rounded_rectangle([q * k for q in (x + t - 4.4, y - 8, x + t + 4.4, y + 5)], 2 * k, fill=(196, 194, 184))
        put(im, k, s, x, y - 15, 2.4, c, anchor="m")
    for i, s in enumerate(("POWER CONTROL 861-D", "INPUT 120V 50/60 HZ", "3 PHASE 5 WIRE 24A/PHASE")):
        put(im, k, s, 78, 12 + 5 * i, 2.6, c)
    d.ellipse([q * k for q in (112, 42, 124, 54)], fill=(150, 148, 142))
    d.line([q * k for q in (118, 48, 118, 38)], fill=(210, 208, 200), width=round(2.4 * k))
    for x, y, s in ((98, 40, "REMOTE ON"), (118, 34, "OFF"), (140, 40, "LOCAL ON")):
        put(im, k, s, x, y, 2.2, c, anchor="m")
    for i in range(3):
        x = 202 + 26 * i
        put(im, k, str(i + 1), x, 14, 3, c, anchor="m")
        d.ellipse([q * k for q in (x - 6.5, 20, x + 6.5, 33)], fill=(176, 54, 34), outline=(150, 146, 138), width=3)
    put(im, k, "MAIN POWER", 228, 40, 2.6, c, anchor="m")
    d.rectangle([q * k for q in (196, 46, 262, 88)], fill=(10, 10, 12), outline=(92, 90, 86), width=2)
    for i in range(4):
        d.rounded_rectangle([q * k for q in (199 + 16 * i, 52, 211 + 16 * i, 74)], 2 * k, fill=(196, 194, 184))
    put(im, k, "PHASE 1 - CIRCUIT 1  UNSWITCHED", 340, 10, 2.4, c, anchor="m")
    for x in (318, 366):
        for y in (38, 82):
            outlet(d, k, x, y, 34, 26)
    for x, y in ((6, 10), (6, 116), (405, 10), (405, 116), (285, 116)):
        d.ellipse([q * k for q in (x - 3.4, y - 3.4, x + 3.4, y + 3.4)], fill=(170, 166, 154))
    return im


def p861b(k=1.8):
    im, d = new(411, 126, k, (28, 28, 31))
    d.rectangle([q * k for q in (12, 14, 116, 112)], fill=(36, 36, 40), outline=(96, 94, 88), width=2)
    for i in range(5):
        for y in (46, 88):
            outlet(d, k, 176 + 48 * i, y, 34, 28)
    put(im, k, "PHASE 1        PHASE 2        PHASE 3", 272, 18, 3.4, (206, 204, 196), anchor="m")
    return im


def breaker(k=4):
    im, d = new(98, 90, k, (21, 21, 24))
    d.rectangle([q * k for q in (52, 14, 84, 62)], fill=(12, 12, 14), outline=(80, 78, 74), width=2)
    for x in (58, 71):
        d.rounded_rectangle(
            [q * k for q in (x, 28, x + 8, 46)], 2 * k, fill=(34, 34, 36), outline=(120, 118, 112), width=2
        )
    for x in (58, 78):
        for y in (18, 58):
            d.ellipse([q * k for q in (x - 2, y - 2, x + 2, y + 2)], fill=(176, 172, 160))
    return im


def h7420_side(k=4):
    im, _ = new(122, 50, k, (21, 21, 24))
    dec_mark(im, k, 8, 6, 34)
    c = (206, 204, 196)
    put(im, k, "power supply", 20, 11, 5, c, "Helvetica:bold")
    put(im, k, "h7420 a", 20, 21, 5, c, "Helvetica:bold")
    put(im, k, "120 VAC 50/60 HZ", 20, 30, 2.8, c)
    return im


def vents(k=2):
    im, d = new(100, 300, k, (24, 24, 27))
    for g in range(3):
        for i in range(9):
            for j in range(2):
                y = 14 + 96 * g + 8 * i
                d.rounded_rectangle([q * k for q in (12 + 40 * j, y, 46 + 40 * j, y + 3.4)], 1.6 * k, fill=(2, 2, 2))
    return im


def fanport(k=4):
    im, d = new(52, 28, k, (5, 5, 6))
    d.rectangle([q * k for q in (16, 9, 28, 20)], fill=(190, 178, 140))
    for i, c in enumerate(((160, 34, 44), (208, 202, 184))):
        d.line([q * k for q in (28, 12 + 5 * i, 40, 10 + 7 * i, 50, 18 + 4 * i)], fill=c, width=round(1.4 * k))
    return im


def fan(k=4):
    im, d = new(114, 114, k, (27, 27, 30))
    d.ellipse([q * k for q in (4, 4, 110, 110)], fill=(8, 8, 9))
    for i in range(5):  # blades
        d.pieslice([q * k for q in (9, 9, 105, 105)], 72 * i, 72 * i + 46, fill=(62, 60, 52))
        d.arc([q * k for q in (9, 9, 105, 105)], 72 * i, 72 * i + 46, fill=(92, 90, 80), width=3)
    d.ellipse([q * k for q in (33, 33, 81, 81)], fill=(20, 20, 22))
    return im


def mj_rear(k=1.6):
    """Rear of the memory frame: groups of air vents and the mains box, figure 4-29."""
    im, d = new(426.8, 256, k, (24, 24, 27))
    for x0 in (24, 92, 300, 366):
        for y0 in (30, 74, 118):
            for i in range(5):
                d.rounded_rectangle(
                    [q * k for q in (x0 + 8 * i, y0, x0 + 8 * i + 3.4, y0 + 34)], 1.6 * k, fill=(2, 2, 2)
                )
    d.rectangle([q * k for q in (168, 150, 262, 226)], fill=(34, 34, 38), outline=(92, 90, 86), width=2)
    d.rectangle([q * k for q in (178, 168, 196, 192)], fill=(190, 178, 140))
    d.rectangle([q * k for q in (202, 168, 220, 192)], fill=(190, 178, 140))
    d.rectangle([q * k for q in (228, 164, 250, 196)], fill=(8, 8, 9), outline=(120, 118, 112), width=2)
    return im


def rl_rear(k=1.8):
    """Rear panel of an RL02 after figure 1-2 of its manual: fan, terminal covers, breaker, two cable sockets."""
    im, d = new(432, 230, k, (66, 67, 67))
    for r in (52, 44, 36, 28, 20, 12):
        d.ellipse(
            [q * k for q in (118 - r, 84 - r, 118 + r, 84 + r)],
            outline=(170, 168, 160) if r < 52 else (18, 18, 20),
            width=2,
            fill=(14, 14, 16) if r == 52 else None,
        )
    for x in (60, 116):
        d.rectangle([q * k for q in (x, 156, x + 40, 186)], fill=(80, 81, 80), outline=(30, 30, 32), width=2)
    d.rectangle([q * k for q in (200, 150, 232, 196)], fill=(10, 10, 12), outline=(140, 138, 130), width=2)
    for y in (58, 92):
        d.rectangle([q * k for q in (300, y, 392, y + 18)], fill=(20, 20, 22), outline=(170, 166, 154), width=2)
        for i in range(20):
            for j in (0, 1):
                d.rectangle(
                    [q * k for q in (305 + 4.2 * i, y + 5 + 6 * j, 306.6 + 4.2 * i, y + 6.6 + 6 * j)],
                    fill=(206, 190, 130),
                )
    d.ellipse([q * k for q in (262, 132, 280, 150)], fill=(20, 20, 22))
    for x, y in ((10, 12), (10, 216), (422, 12), (422, 216)):
        d.ellipse([q * k for q in (x - 3, y - 3, x + 3, y + 3)], fill=(180, 178, 168))
    return im


def zinctop(k=1.4):
    """Bare zinc with its dull patches: lid of the 861."""
    r = random.Random(861)
    size = (round(411 * k), round(290 * k))
    out = art.Image.new("RGB", size, (128, 124, 113))
    for n, a in ((9, 0.5), (34, 0.45), (120, 0.35)):  # stains of three sizes
        im = art.Image.new("RGB", (n, n * 7 // 10))
        im.putdata(
            [
                r.choice(((104, 100, 90), (150, 147, 137), (128, 118, 98), (134, 131, 122)))
                for _ in range(im.width * im.height)
            ]
        )
        out = art.Image.blend(out, im.resize(size, art.Image.BICUBIC), a)
    return out
