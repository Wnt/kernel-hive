"""Printed matter of the CRAY X-MP: name plate, control panel, the edge of the module stack, the label of a power supply, plain colours.
All drawn here. The Cray letters are strokes traced from a straight photo of the maker's sign; RESEARCH, INC. is Michroma, made bolder."""

import os

import art
from art import Image

FONTS = os.environ.get("HQ_FONTS", "")
BLACK, STEEL = (22, 21, 23), (186, 187, 186)
# colour, roughness, metalness
FLAT = {
    "cx_frame": ("#443d44", 0.36, 0.85), "cx_black": ("#17171a", 0.6, 0.0), "cx_roof": ("#26262c", 0.5, 0.25), "cx_alu": ("#a2a3a3", 0.42, 0.7),
    "cx_bright": ("#cfcecc", 0.18, 1.0), "cx_box": ("#aaa8a2", 0.42, 0.7), "cx_copper": ("#7f5a47", 0.38, 0.75), "cx_braid": ("#9fa1a1", 0.42, 0.55), "cx_brass": ("#b8944a", 0.35, 0.8),
    "cx_red": ("#9c1c28", 0.5, 0.0), "cx_white": ("#dcdad2", 0.5, 0.0), "cx_wire": ("#17171a", 0.5, 0.0), "cx_foam": ("#1d1d20", 0.9, 0.0),
    "cx_bar": ("#686464", 0.42, 0.6), "cx_void": ("#0a0a0b", 0.9, 0.0), "cx_lens": ("#6d0b11", 0.2, 0.0), "cx_glow": ("#4c0a0e", 0.3, 0.0), "cx_edge": ("#93a2a5", 0.2, 0.0), "cx_grey": ("#8d8f8f", 0.55, 0.3),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def font(name, px):
    return art.ImageFont.truetype(f"{FONTS}/{name}", round(px))


def cray(d, x, y, k, ink):
    """The word CRAY; (x, y) its top left corner, k pixels a unit. It is 955 x 131 units."""
    w = 35

    def arc(cx, cy, r, a0, a1, n=14):
        import math

        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    strokes = [
        [(268, 906), *arc(127, 953.5, 47.5, 270, 90), (268, 1001)],
        [(318, 1001), (318, 906), *arc(470, 941, 35, 270, 450), (336, 976)],
        [(470, 976), (505, 1001)],
        [(549, 1001), (677, 912), (808, 1001)],
        [(596, 976), (760, 976)],
        [(798, 908), (905, 966), (998, 908)],
        [(905, 966), (905, 1001)],
    ]
    for s in strokes:
        q = [((x + (a - 62) * k), y + (b - 888) * k) for a, b in s]
        d.line(q, fill=ink, width=round(w * k), joint="curve")
        for a, b in q:
            r = w * k / 2
            d.ellipse((a - r, b - r, a + r, b + r), fill=ink)
    q = lambda a, b: (x + (a - 62) * k, y + (b - 888) * k)  # noqa: E731
    d.polygon([q(640, 916), q(677, 888), q(716, 916)], fill=ink)  # the A has a sharp top, the R a square shoulder
    d.rounded_rectangle((*q(300.5, 888.5), *q(336, 924)), 7 * k, fill=ink)


def brushed(w, h, tone=STEEL, seed=3):
    import numpy as np

    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, 1)) * 2.2 + rng.normal(0, 1, (h, w)) * 1.2
    a = np.clip(np.array(tone)[None, None, :] + n[..., None], 0, 255).astype("uint8")
    return Image.fromarray(a)


def wide(s, h, w, ink, bold):
    """Michroma, h px high capitals squeezed or stretched to w px, as an RGBA picture."""
    f = font("Michroma.ttf", h * 1.42)
    b = f.getbbox(s, stroke_width=bold)
    im = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0)
    art.ImageDraw.Draw(im).text((-b[0], -b[1]), s, font=f, fill=255, stroke_width=bold)
    im = im.resize((round(w), im.height), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def name_plate(w, h, k):
    """The plate on the end cabinet: CRAY / RESEARCH, INC. / X-MP between two black rails; k is pixels a millimetre."""
    ss = 2
    q = k * ss
    im = brushed(round(w * q), round(h * q))
    d = art.ImageDraw.Draw(im)
    for y in (0, h - 7):
        d.rectangle((0, y * q, w * q, (y + 7) * q), fill=BLACK)
    u = (h - 14) / 100
    cw = 0.70 * w
    cray(d, 0.15 * w * q, (7 + 14 * u) * q, cw * q / 955, BLACK)
    d.rectangle((0, (7 + 45 * u) * q, w * q, (7 + 66 * u) * q), fill=BLACK)
    t = wide("RESEARCH, INC.", 11.6 * u * q, 0.655 * w * q, (205, 206, 206), round(0.75 * q))
    im.paste(t, (round(0.17 * w * q), round((7 + 49.6 * u) * q)), t)
    t = wide("X-MP", 13 * u * q, 0.165 * w * q, BLACK, round(0.85 * q))
    im.paste(t, (round(0.43 * w * q), round((7 + 73.5 * u) * q)), t)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


# "LPN" lamps, two to a processor: CPU 2 and CPU 0 above, CPU 3 and CPU 1 below
LAMPS = [(x, y) for y in (41, 90) for x in (15.5, 28, 52.5, 66)]
SWITCHES = [(23.7, 59), (60, 59), (97, 59), (124, 59), (169, 59), (208, 59), (253, 59), (281, 59), (23.7, 108), (60, 108), (169, 108), (208, 108)]
KNOB = (272, 108)
SCREWS = [(21, 15), (149, 15), (282, 15)]


def control(w, h, k):
    ss = 2
    q = k * ss
    im = brushed(round(w * q), round(h * q), (190, 188, 183), 5)
    d = art.ImageDraw.Draw(im)
    f = {s: font("BarlowSemi-Medium.ttf", s * q * 1.43) for s in (2.7, 3.1)}
    zero = "\u00d8"

    def put(s, x, y, size=2.7, a="mm"):
        d.text((x * q, y * q), s, font=f[size], fill=(30, 28, 30), anchor=a, stroke_width=round(0.1 * q))

    put("CPU CONTROL", 42, 28, 3.1)
    put("MEMORY CONTROL", 187, 28, 3.1)
    put("CLOCK CONTROL", 262, 28, 3.1)
    for x, (n0, n1) in ((21.7, "23"), (59.2, "01")):
        for y, n in ((34.5, n0), (83.5, n1)):
            put("LPN", x, y)
            put("ENABLE", x + 1, y + 15)
            put("CPU " + n.replace("0", zero), x + 8.5, y + 24.6, a="lm")
            put("IDLE", x + 1, y + 34)
    for x in (97, 124, 253, 281):
        put("1", x, 50)
        put(zero, x, 68)
    put("MASTER SELECT", 110.5, 75)
    for x, s in ((169, "CPU"), (208, "SSD")):
        put(s, x, 39.5)
        put("ERROR CORR", x, 45)
        put("ON", x, 50.3)
        put("OFF", x, 68)
    put("BANK SELECT", 169, 94.5)
    put("64", 169, 99.5)
    put("LO 32", 177, 108.6, a="lm")
    put("UP 32", 169, 117.2)
    put("ERROR MAINT", 208, 94.5)
    put("ON", 208, 99.5)
    put("OFF", 208, 117.2)
    put("CLOCK SELECT", 266, 43.5)
    put("S", 239, 75.5)
    for i, (s, a, b) in enumerate((("SLOW", zero, zero), ("SLOW", zero, "1"), ("NORM", "1", zero), ("FAST", "1", "1"))):
        y = 75.5 + 5.2 * i
        put(s, 253, y)
        put(a, 269.5, y)
        put(b, 281, y)
    for x in (144.5, 230):
        d.rectangle(((x - 0.35) * q, 0, (x + 0.35) * q, h * q), fill=(40, 38, 40))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def stack(w, h, k, n):
    """What lies round n modules, seen into an open column: red and black leads left, white and red ones right, the aluminium strip.
    The bright edges of the modules themselves are modelled."""
    import random

    rnd = random.Random(48)
    ss = 2
    q = k * ss
    im = Image.new("RGB", (round(w * q), round(h * q)), (70, 68, 68))
    d = art.ImageDraw.Draw(im)

    def box(x0, x1, y0, y1, c):
        d.rectangle((x0 * q, y0 * q, x1 * q, y1 * q), fill=c)

    box(4, 26, 0, h, (74, 66, 66))
    box(26, 203, 0, h, (12, 11, 13))
    box(203, 226, 0, h, (74, 68, 68))
    box(226, w, 0, h, (158, 159, 159))
    p = h / n
    for i in range(n):
        for j in (0, 1):
            y = (i + 0.5 * j + 0.25) * p
            t = rnd.uniform(-0.7, 0.7)
            c = rnd.choice(((150, 26, 34), (122, 20, 28), (176, 40, 46), (60, 24, 26)))
            box(6, 11, y - 2.4, y + 2.4, (120, 112, 108))
            box(11, 22 + t, y - 2.6, y + 2.6, c)
            box(209 + t, 220, y - 2.6, y + 2.6, c)
            box(220, 225, y - 2.2, y + 2.2, (128, 122, 116))
            for o in (-1.6, 1.4):
                g = rnd.randint(26, 46)
                d.line([(21 * q, (y + o) * q), (33 * q, (y + o - 2 + t) * q), (49 * q, (y + o + t) * q)], fill=(g, g, g), width=round(1.5 * q), joint="curve")
        y = (i + 0.5) * p
        box(50, 178, y + 0.36 * p, y + 0.5 * p, (30, 26, 25))
        for x in (92, 135):
            box(x - 0.8, x + 0.8, y - p / 2, y + p / 2, (62, 40, 38))
            if rnd.random() < 0.5:
                box(x - 1, x + 1, y - 1.5, y + 1, (150, 44, 48))
    for i in range(7):  # clips on the strip
        y = (i + 0.5) * h / 7
        d.line((227 * q, y * q, 247 * q, y * q), fill=(112, 112, 112), width=round(0.8 * q))
        d.ellipse((235.5 * q, (y + 20) * q, 238.5 * q, (y + 23) * q), fill=(70, 70, 70))
    d.line((247 * q, 0, 247 * q, h * q), fill=(120, 121, 121), width=round(0.8 * q))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def supply(w, h, k):
    """Print of a power supply, read as far as the photo allows; it stands on its side."""
    q = k * 2
    im = Image.new("RGB", (round(h * q), round(w * q)), rgb(FLAT["cx_box"][0]))
    d = art.ImageDraw.Draw(im)
    rows = ("POWER SUPPLY", "INPUT 208V 4-WIRE 400HZ", "PHASE A - BLACK", "PHASE B - BROWN", "PHASE C - RED", "NEUTRAL - WHITE", "OUTPUT 5.4VDC AT 600ADC",
            "MANUFACTURED BY", "SCHOTT CORPORATION", "MINNEAPOLIS, MINN.")  # fmt: skip
    f = font("Barlow-Medium.ttf", 4.6 * q)
    for i, s in enumerate(rows):
        d.text((h * q / 2, (22 + 7.2 * i) * q), s, font=f, fill=(52, 48, 50), anchor="mm")
    return im.rotate(-90, expand=True).resize((round(w * k), round(h * k)), Image.LANCZOS)


def artwork(a):
    from machines import crayxmp_layout as lay

    W, HH = 2048, 2560
    sheet = Image.new("RGB", (W, HH), (120, 120, 120))
    shine = Image.new("RGB", (W, HH), (255, 140, 0))
    out = {}

    def add(n, im, x, y, rough, metal):
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + im.width, y + im.height))
        out[n] = (x / W, 1 - (y + im.height) / HH, (x + im.width) / W, 1 - y / HH)

    w, h = lay.PANEL[1] - lay.PANEL[0], lay.PANEL[3] - lay.PANEL[2]
    add("plate", name_plate(w, h, 6.4), 4, 4, 0.36, 0.45)
    add("control", control(w, h, 6.4), 4, 774, 0.36, 0.45)
    add("stack", stack(256, 18 * lay.PITCH, 2.85, 18), 4, 1544, 0.5, 0.0)
    add("supply", supply(130, 118, 4.0), 760, 1544, 0.45, 0.35)
    flat = {}
    for i, (n, (c, rough, metal)) in enumerate(FLAT.items()):
        x, y = 1320 + 44 * (i % 8), 1544 + 44 * (i // 8)
        im = Image.new("RGB", (40, 40), rgb(c))
        add(n, im, x, y, rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/crayxmp_print.png")
    shine.save(f"{a}/crayxmp_shine.png")
    return out | {"flat": flat}
