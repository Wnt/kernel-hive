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


def meter(k=10):
    """Elapsed time meter: a small square face, six figures, TOTAL HOURS (figure 4-17)."""
    im, d = new(34, 34, k, (16, 16, 18))
    d.rectangle([q * k for q in (3, 11, 31, 18.5)], fill=(4, 4, 4), outline=(120, 118, 110), width=2)
    for i in range(6):
        put(im, k, "0", 5.9 + 4.45 * i, 14.8, 3.9, (220, 218, 208), "Helvetica:bold", "m")
    put(im, k, "TOTAL HOURS", 17, 23, 2.5, (200, 198, 190), anchor="m")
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
    """Top of the fan housing: three small grids of slots, a pair of screws between them (figures 4-26, 4-27)."""
    w, h = lay.PSU_BACK - lay.PSU_X[0] - 64, lay.PSU_Y[1] - lay.TRAFO_Y - 2
    im, d = new(w, h, k, (24, 24, 27))
    for g in range(3):
        y0 = h / 6 * (2 * g + 1)
        for i in range(11):
            for j in range(3):
                x, y = w / 2 - 33 + 23 * j, y0 - 25 + 5 * i
                d.rounded_rectangle([q * k for q in (x, y, x + 20, y + 2.2)], k, fill=(2, 2, 2))
    for g in range(4):
        y = min(max(h / 3 * g, 5), h - 5)
        for x in (6, w - 6):
            for s in (-5, 5) if 0 < g < 3 else (0,):
                d.ellipse([q * k for q in (x - 2.4, y + s - 2.4, x + 2.4, y + s + 2.4)], fill=(170, 166, 154))
        if 0 < g < 3:
            d.line((0, y * k, w * k, y * k), fill=(8, 8, 9), width=2)
    return im


def trafotop(k=2):
    """Lid of the transformer end: slots over fan 1, six screws."""
    w, h = lay.PSU_X[1] - lay.PSU_X[0], lay.TRAFO_Y - lay.PSU_Y[0]
    im, d = new(w, h, k, (24, 24, 27))
    for i in range(12):
        for j in range(2):
            x, y = w / 2 - 26 + 27 * j, h / 2 - 32 + 5.6 * i
            d.rounded_rectangle([q * k for q in (x, y, x + 25, y + 2.4)], k, fill=(2, 2, 2))
    for x in (6, w - 6):
        for y in (6, h / 2, h - 6):
            d.ellipse([q * k for q in (x - 2.6, y - 2.6, x + 2.6, y + 2.6)], fill=(170, 166, 154))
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
    """Rear of the memory frame: six groups of air vents, each row shorter than the one above; mains box, figure 4-29."""
    im, d = new(426.8, 256, k, (24, 24, 27))

    def slots(x, y, n):
        for i in range(n):
            d.rounded_rectangle([q * k for q in (x + 9 * i, y, x + 9 * i + 3.4, y + 22)], 1.6 * k, fill=(2, 2, 2))

    for x, right, counts in (
        (20, 0, (5, 4, 3)),
        (92, 0, (2, 1, 1)),
        (184, 1, (5, 3, 2)),
        (232, 0, (4, 3, 3)),
        (312, 0, (2, 1, 1)),
        (408, 1, (4, 3, 1)),
    ):
        for j, n in enumerate(counts):
            slots(x - 9 * (n - 1) - 3.4 if right else x, 18 + 32 * j, n)
    d.rectangle([q * k for q in (154, 126, 272, 246)], fill=(34, 34, 38), outline=(92, 90, 86), width=2)
    slots(166, 134, 3)
    slots(240, 134, 3)
    for x, n in ((186, 3), (224, 4)):  # J2, J1
        d.rectangle([q * k for q in (x, 186, x + 11, 224)], fill=(190, 178, 140))
        for i in range(n):
            y = 186 + 38 * (i + 0.5) / n
            d.ellipse([q * k for q in (x + 3, y - 2.5, x + 8, y + 2.5)], fill=(20, 20, 22))
    d.rectangle([q * k for q in (239, 178, 266, 228)], fill=(8, 8, 9), outline=(120, 118, 112), width=2)
    for y in (186, 206):
        d.rounded_rectangle(
            [q * k for q in (244, y, 261, y + 12)], 3 * k, fill=(52, 52, 56), outline=(130, 128, 120), width=2
        )
    for x, y in ((228, 178), (262, 172), (160, 238), (266, 238)):
        d.ellipse([q * k for q in (x - 2.6, y - 2.6, x + 2.6, y + 2.6)], fill=(176, 172, 160))
    return im


def rl_rear(k=2):
    """Rear panel of an RL02 after figure 2-26 of its user guide: fan guard, terminal covers, breaker, cable sockets."""
    im, d = new(432, 230, k, (66, 67, 67))
    wire, dark = (170, 168, 160), (14, 14, 16)

    def ring(x, y, r, **kw):
        d.ellipse([q * k for q in (x - r, y - r, x + r, y + r)], **kw)

    ring(104, 76, 54, fill=dark)
    for r in (53, 45, 37, 29, 21, 13):
        ring(104, 76, r, outline=wire, width=3)
    for sx in (-1, 1):
        d.line([q * k for q in (104 - 47 * sx, 29, 104 + 47 * sx, 123)], fill=wire, width=5)
        for sy in (-1, 1):  # the four eyes it is screwed down with
            ring(104 + 48 * sx, 76 + 48 * sy, 6, fill=wire)
            ring(104 + 48 * sx, 76 + 48 * sy, 2.6, fill=(40, 40, 42))
    for x in (46, 100):
        d.rectangle([q * k for q in (x, 146, x + 44, 184)], fill=(88, 89, 88), outline=(30, 30, 32), width=2)
        d.rectangle([q * k for q in (x + 18, 166, x + 36, 171)], fill=dark)
        for px, py in ((x + 22, 155), (x + 5, 140), (x + 22, 191)):
            ring(px, py, 2.6, fill=(150, 148, 140))
    d.rectangle([q * k for q in (196, 140, 238, 196)], fill=(80, 81, 80), outline=(30, 30, 32), width=2)
    d.rectangle([q * k for q in (207, 152, 227, 184)], fill=(10, 10, 12), outline=(140, 138, 130), width=2)
    d.rounded_rectangle([q * k for q in (212, 156, 222, 172)], 2 * k, fill=(120, 118, 112))
    ring(272, 84, 11, fill=(20, 20, 22), outline=(120, 118, 112), width=2)
    for y in (32, 66):
        d.rounded_rectangle([q * k for q in (312, y, 400, y + 20)], 3 * k, fill=(20, 20, 22), outline=wire, width=2)
        for i in range(20):
            for j in range(2):
                x, z = 317 + 4.05 * i, y + 6 + 6 * j
                d.rectangle([q * k for q in (x, z, x + 1.6, z + 1.6)], fill=(206, 190, 130))
    for x in (11, 421):
        for y in (14, 100, 214):
            ring(x, y, 4, fill=(180, 178, 168))
            d.line([q * k for q in (x - 2.6, y, x + 2.6, y)], fill=(60, 58, 54), width=2)
            d.line([q * k for q in (x, y - 2.6, x, y + 2.6)], fill=(60, 58, 54), width=2)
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
