"""Printed matter for the inside of the ThinkPad X200: both sides of the system board from x200_layout.py, chip tops, foils and
labels. One opaque atlas, `x200_inside.png`, serves every inner part; `x200_shine.png` holds its roughness and metal. Labels are
set anew from wording that can be read in the photos; serial numbers, bar codes, addresses and dates are left out.
Sources: x200.sources.md, "Inside".
"""

import math
import random

from machines import x200_layout as lay
from machines.dc5800_labels import Image, ImageDraw, bars, put, tag
from machines.ibm5160_open_art import mix, pack

COLOURS = {
    "chip": (44, 45, 48), "socket": (28, 28, 30), "pin": (184, 186, 182), "solder": (205, 207, 204), "gold": (204, 168, 92), "captan": (150, 104, 70), "resistor": (46, 47, 50),
    "pcbg": (46, 92, 66), "mag": (138, 134, 126), "magdark": (56, 57, 56), "black": (30, 30, 32), "blackp": (38, 38, 41), "foam": (52, 53, 52), "steel": (138, 140, 143), "alu": (164, 167, 169),
    "copper": (172, 92, 54), "pipe": (150, 96, 64), "pipegrey": (128, 122, 112), "orange": (196, 108, 34), "cream": (222, 214, 190), "white": (232, 232, 228), "yellow": (214, 178, 40), "cellyellow": (218, 188, 26),
    "tant": (46, 48, 54), "tantyellow": (216, 160, 50), "coil": (120, 116, 110), "crystal": (112, 96, 84), "shunt": (206, 206, 196), "fetgrey": (112, 118, 130), "capgrey": (166, 170, 172), "die": (58, 50, 50),
    "cpugreen": (24, 74, 58), "gmch": (18, 48, 42), "ram": (28, 110, 60), "ichgreen": (24, 74, 40), "wred": (170, 44, 38), "wblack": (26, 26, 28), "wgrey": (150, 152, 154), "wblue": (60, 110, 170), "wwhite": (214, 214, 208),
    "blue2": (52, 72, 130), "rotor": (20, 20, 22), "fin": (156, 86, 52), "lcdgrey": (120, 124, 126), "tape": (196, 168, 66), "cardgreen": (28, 100, 62), "teal": (47, 143, 176), "pink": (184, 102, 95),
}  # fmt: skip
BARE = {"steel": (0.36, 0.8), "alu": (0.42, 0.75), "copper": (0.34, 0.75), "pipe": (0.36, 0.7), "pipegrey": (0.36, 0.75), "gold": (0.34, 0.7), "pin": (0.36, 0.7), "solder": (0.34, 0.7), "fin": (0.4, 0.7), "die": (0.14, 0.2),
        "keyback": (0.42, 0.72), "palm": (0.4, 0.6), "lcdback": (0.42, 0.7), "sheet": (0.4, 0.75)}  # fmt: skip
WHITE = (208, 218, 208)
MAG = COLOURS["mag"]


# --- the board --------------------------------------------------------------------------------------


def board(side, k=8.6):
    """The board as one sees it: the top from above, the lower side from below, so with X running to the left."""
    x0, y0, x1, y1 = lay.AREA
    top = side == "top"
    w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    base, light = lay.GREEN[side]
    im = Image.new("RGB", (w, h), base)
    d, rng = ImageDraw.Draw(im), random.Random("x200" + side)

    def px(x, y):
        return ((x - x0) * k if top else (x1 - x) * k, (y1 - y) * k)

    def rect(x, y, a, b, **kw):
        u, v = px(x, y)
        d.rectangle((u - a * k / 2, v - b * k / 2, u + a * k / 2, v + b * k / 2), **kw)

    def dot(x, y, r, ink):
        u, v = px(x, y)
        d.ellipse((u - r * k, v - r * k, u + r * k, v + r * k), fill=ink)

    def run(a, b, n, gap, share, ink):
        """n parallel tracks: straight, slanting, straight."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        for i in range(n):
            o = (i - n / 2) * gap
            t = o * sx * sy * 0.41
            if abs(dx) > abs(dy):
                q = (abs(dx) - c) * share
                pts = [(a[0], a[1] + o), (a[0] + sx * q - t, a[1] + o), (a[0] + sx * (q + c) - t, b[1] + o), (b[0], b[1] + o)]  # fmt: skip
            else:
                q = (abs(dy) - c) * share
                pts = [(a[0] + o, a[1]), (a[0] + o, a[1] + sy * q - t), (b[0] + o, a[1] + sy * (q + c) - t), (b[0] + o, b[1])]  # fmt: skip
            d.line([px(*p) for p in pts], fill=ink, width=max(1, round(0.13 * k)))

    for _ in range(46):  # copper areas under the mask
        x, y, a, b = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(6, 26), rng.uniform(5, 18)
        d.rounded_rectangle((*px(x if top else x + a, y), *px(x + a if top else x, y - b)), 8, fill=mix(base, light, rng.uniform(0.1, 0.42)))  # fmt: skip
    for s, a, b, n, share in lay.TRUNKS:
        if s == side:
            run(a, b, n, 0.36, share, mix(base, light, 0.9))
    for _ in range(520):
        x, y = rng.uniform(x0 + 4, x1 - 4), rng.uniform(y0 + 4, y1 - 4)
        run((x, y), (x + rng.uniform(-16, 16), y + rng.uniform(-13, 13)), rng.choice((1, 2, 2, 3, 5)), 0.4, rng.random(), mix(base, light, rng.uniform(0.5, 1)))  # fmt: skip
    for _ in range(2600):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        dot(x, y, 0.24, mix(base, (170, 176, 140), 0.45))
        dot(x, y, 0.09, (24, 50, 36))
    for _ in range(330):  # bare copper test points, as the photo shows them all over
        dot(rng.uniform(x0, x1), rng.uniform(y0, y1), 0.42, (196, 122, 74))
    # white frames and lettering
    for s, a0, b0, a1, b1 in lay.FRAMES:
        if s == side:
            rect((a0 + a1) / 2, (b0 + b1) / 2, a1 - a0, b1 - b0, outline=WHITE, width=2)
    if top:  # outline of the coin cell and its holder
        (cx, cy, _) = lay.CELL
        u, v = px(cx, cy)
        d.arc((u - 10.6 * k, v - 10.6 * k, u + 10.6 * k, v + 10.6 * k), 0, 360, fill=WHITE, width=2)
    else:  # columns of part numbers between the memory sockets and the chip set
        for c in range(6):
            for r in range(22):
                put(im, *px(-35 - 3.6 * c, 2 - 2.0 * r), rng.choice("CRCRLU") + str(rng.randint(300, 699)), 1.25 * k, WHITE)  # fmt: skip
    for s, x, y, t, size, turn in lay.WORDS:
        if s == side:
            put(im, *px(x, y), t, size * k * 1.35, WHITE, turn=turn)
    # contact fields that show from the other side
    if top:
        for i in range(15):
            for j in range(8):
                dot(-49.6 + 1.4 * i, 21.8 + 1.4 * j + (i % 2) * 0.5, 0.42, (188, 190, 180))
        for i in range(28):
            dot(37.0 - 1.4, 4 + 1.32 * i, 0.45, (200, 196, 180))
            dot(33.6, -20 - 1.32 * i, 0.3, (190, 160, 90))
        rect(22.7, 16.0, 9.4, 9.4, outline=WHITE, width=2)
        for i in range(12):  # two empty footprints
            for s in (-1, 1):
                rect(22.7 + s * 4.6, 16 + (i - 5.5) * 0.7, 1.6, 0.4, fill=(196, 122, 74))
                rect(22.7 + (i - 5.5) * 0.7, 16 + s * 4.6, 0.4, 1.6, fill=(196, 122, 74))
                rect(29.0 + (i - 5.5) * 0.7, -7 + s * 1.9, 0.4, 1.0, fill=(204, 206, 200))
        rect(29.0, -7.0, 9.0, 2.2, fill=(204, 206, 200))
    # feet of every part
    for x, y, a, b, kind in lay.small(side):
        rect(x, y, a + 0.5, b + 0.4, outline=mix(base, WHITE, 0.6), width=1)
        rect(x, y, a, b, fill=(196, 199, 194))
        if min(a, b) > 0.8 and rng.random() < 0.5:
            put(im, *px(x, y + b / 2 + 0.9), rng.choice("CRRCQ") + str(rng.randint(10, 799)), 1.15 * k, WHITE)
    for name, x, y, a, b, _, legs, _, _ in lay.TOP_CHIPS if top else lay.LOW_CHIPS:
        out = {"lqfp": 1.9, "bios": 2.0, "so8": 1.8, "fet": 1.0, "qfn": 0.7, "tsop": 1.2}.get(name, 0.4)
        ax, ay = (out if legs in ("x", "q") else 0.2), (out if legs in ("y", "q") else 0.2)
        rect(x, y, a + 2 * ax, b + 2 * ay, outline=WHITE, width=2)
    for x, y, a, b, _, _, ends in lay.TOP_BLOCKS if top else lay.LOW_BLOCKS:
        rect(
            x,
            y,
            a + (2.4 if ends == "x" else 0.8),
            b + (2.4 if ends == "y" else 0.8),
            fill=base,
            outline=WHITE,
            width=2,
        )
        rect(x, y, a + (1.6 if ends == "x" else -a * 0.4), b + (1.6 if ends == "y" else -b * 0.4), fill=(200, 202, 196))
    big = (lay.ICH[0], lay.ICH[1], 31.0) if top else None
    for c in (big,) if top else (lay.CPU, lay.GMCH):
        rect(c[0], c[1], c[2] + 1.6, c[2] + 1.6, outline=WHITE, width=2)
    # copper round the holes, and the gold tongue at the front
    for x, y, r, pad in lay.HOLES:
        if y - r < lay.FRONT:
            continue
        if pad:
            dot(x, y, pad, (200, 124, 76))
            dot(x, y, r + 0.35, (150, 92, 58))
        dot(x, y, r, (16, 18, 17))
    for x, y, a, b in lay.SLOTS:
        rect(x, y, a + 2.8, b + 2.8, fill=(196, 120, 74))
    for i in range(12):
        rect(-79.0 + 1.03 * i, lay.FRONT + 2.0, 0.74, 3.6, fill=(196, 116, 66) if top else (204, 126, 74))
    return im


# --- chips -------------------------------------------------------------------------------------------


def chip(w, h, rows, k=14, body=(48, 49, 52), ink=(168, 170, 174), dot=True):
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    if dot:
        d.ellipse(
            (0.08 * w * k, 0.82 * h * k, 0.17 * w * k, 0.82 * h * k + 0.09 * w * k), fill=mix(body, (0, 0, 0), 0.45)
        )
    for x, y, s, mm in rows:
        put(im, x * w * k, y * h * k, s, mm * k, ink)
    return im


def ich(k=10):
    """82801IEM: black mould on a green package, the gold corner towards pin A1; the print reads upwards."""
    n = 31
    im = Image.new("RGB", (n * k, n * k), COLOURS["ichgreen"])
    d = ImageDraw.Draw(im)
    d.polygon([((n - 4.2) * k, (n - 3.0) * k), ((n - 2.8) * k, (n - 4.2) * k), ((n - 0.4) * k, (n - 1.6) * k), ((n - 1.4) * k, (n - 0.4) * k)], fill=(226, 172, 52))  # fmt: skip
    q = Image.new("RGB", (26 * k, 26 * k), (52, 53, 57))
    put(q, 13 * k, 7.0 * k, "intel", 8.4 * k, (156, 158, 162), "Nimbus Sans:bold")
    for i, s in enumerate(("AF82801IEM", "INTEL (M) (C) '06")):
        put(q, 13 * k, (15.0 + 3.0 * i) * k, s, 2.5 * k, (146, 148, 152))
    q = q.rotate(90)
    im.paste(q, (round(2.5 * k), round(2.5 * k)))
    return im


def package(size, body, die, strips, k=9):
    """Upper face of a chip without a lid: tracks fan out to the die, small capacitors stand round it."""
    im = Image.new("RGB", (round(size * k), round(size * k)), body)
    d, rng, c = ImageDraw.Draw(im), random.Random(size), size / 2 * k
    for i in range(150):
        a = math.tau * i / 150 + rng.uniform(-0.02, 0.02)
        r0, r1 = die * 0.62 * k, rng.uniform(0.36, 0.49) * size * k
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + r1 * math.cos(a), c + r1 * math.sin(a)), fill=mix(body, (110, 160, 140), rng.uniform(0.08, 0.3)), width=2)  # fmt: skip
    d.ellipse(
        (c - die * 0.95 * k, c - die * 0.62 * k, c + die * 0.75 * k, c + die * 0.62 * k),
        fill=mix(body, (0, 0, 0), 0.35),
    )
    d.polygon([(1, 1), (1.8 * k, 1), (1, 1.8 * k)], fill=(214, 172, 80))
    for x, s in strips:
        t = Image.new("RGB", (15 * k, 4 * k), (20, 20, 22))
        for j, line in enumerate(s):
            put(t, 7.5 * k, (1.2 + 1.7 * j) * k, line, 1.5 * k, (214, 214, 210))
        t = t.rotate(90, expand=True)
        im.paste(t, (round(x * k), round((size / 2 - 7.5) * k)))
    return im


# --- plates and foils ----------------------------------------------------------------------------------

FLOOR = (-146.0, -97.0, 146.0, 104.0)
VENTS = [  # air slots of the floor from inside: X0, Y0, X1, Y1
    (-134.0, 46.0, -119.0, 70.0), (-137.0, -57.0, -87.0, -42.0), (-32.0, -97.0, 4.0, -83.0), (38.0, -96.0, 80.0, -84.0), (108.0, -40.0, 122.0, -22.0), (108.0, -72.0, 122.0, -48.0), (101.0, -98.0, 122.0, -72.0),
]  # fmt: skip


def floor(k=5):
    """The case from inside: magnesium with moulded ribs, fine black mesh behind the air slots, a square grid in the disk bay."""
    x0, y0, x1, y1 = FLOOR
    im = Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), MAG)
    d, rng = ImageDraw.Draw(im), random.Random("floor")

    def px(x, y):
        return (x - x0) * k, (y1 - y) * k

    for _ in range(260):  # the uneven grey of the casting
        x, y, r = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(6, 24)
        d.ellipse((*px(x - r, y + r), *px(x + r, y - r)), fill=mix(MAG, (162, 158, 149) if rng.random() < 0.5 else (112, 109, 101), 0.04))  # fmt: skip
    dark, light = (104, 101, 94), (164, 160, 151)
    for i in range(1, 6):
        x = 47 + 16.5 * i
        d.line((*px(x, 58), *px(x, -14)), fill=dark, width=3)
    for i in range(1, 5):
        y = -14 + 14.6 * i
        d.line((*px(47, y), *px(145, y)), fill=dark, width=3)
    for a in (
        ((-70, 20), (45, 20)),
        ((-70, 36), (45, 36)),
        ((-66, -68), (30, -68)),
        ((30, -68), (30, -14)),
        ((82, -14), (82, -90)),
        ((-70, 62), (-70, 20)),
        ((-60, 48), (45, 48)),
    ):
        d.line((*px(*a[0]), *px(*a[1])), fill=light, width=5)
        d.line((px(*a[0])[0] + 4, px(*a[0])[1] + 4, px(*a[1])[0] + 4, px(*a[1])[1] + 4), fill=dark, width=3)
    for a, b, c, e in VENTS:
        d.rectangle((*px(a, e), *px(c, b)), fill=(30, 31, 30))
        y = b + 1.6
        while y < e - 1:
            x = a + 1.2
            while x < c - 5:
                d.rectangle((*px(x, y + 1.0), *px(x + 5.2, y)), fill=(12, 12, 13))
                x += 7.0
            y += 2.6
    return im


def keyback(k=6):
    """Back of the keyboard, seen from below: aluminium sheet with the punched feet of the keys, foil round the TrackPoint."""
    w, h = 288.0, 152.0  # x runs from the machine's right to its left
    im = Image.new("RGB", (round(w * k), round(h * k)), (186, 189, 190))
    d, rng = ImageDraw.Draw(im), random.Random("keys")
    for i in range(round(h * k)):  # brushed
        c = 186 + rng.randint(-5, 5)
        d.line((0, i, w * k, i), fill=(c, c + 3, c + 4))

    def r(x, y, a, b, ink):
        d.rectangle(((x - a / 2) * k, (y - b / 2) * k, (x + a / 2) * k, (y + b / 2) * k), fill=ink)

    dark = (46, 47, 48)
    for row in range(6):
        y = 24 + 18.4 * row if row else 13
        for i in range(15):
            x = 14 + 19.05 * i + (row * 5) % 12
            if x > w - 8:
                continue
            for dx, dy in ((-4.4, 0), (4.4, 0)):
                r(x + dx, y + dy, 3.0, 1.5, dark)
                r(x + dx + (0.9 if dx > 0 else -0.9), y + dy - 1.0, 1.2, 1.4, dark)
            for dx in (-3.6, 3.6):
                r(x + dx, y + 8.6, 1.4, 2.4, dark)
    for _ in range(26):
        x, y = rng.uniform(8, w - 8), rng.uniform(6, 116)
        d.ellipse(((x - 1.2) * k, (y - 1.2) * k, (x + 1.2) * k, (y + 1.2) * k), fill=(60, 61, 62))
    # clear film and foil round the pressure sensor
    r(153, 60, 52, 100, (166, 170, 174))
    r(158, 77, 30, 26, (150, 154, 158))
    r(158, 77, 11, 24, (196, 198, 198))
    for x in (147, 169):
        d.ellipse(((x - 2) * k, 75 * k, (x + 2) * k, 79 * k), fill=(110, 112, 114))
    # bare plate behind the TrackPoint buttons
    r(160, 137, 62, 28, (204, 205, 202))
    for x, y in ((134, 124), (186, 124), (160, 126), (133, 147), (187, 147), (150, 140), (171, 140)):
        d.ellipse(((x - 1.3) * k, (y - 1.3) * k, (x + 1.3) * k, (y + 1.3) * k), fill=(50, 50, 52))
    # the two paper labels
    t = tag(66, 18, [(18, 3.2, "PARTS NO  42T3733", 2.5), (18, 7.0, "FRU  NO  42T3766", 2.5), (47, 5, "MODEL NO  MP-89T0", 2.4), (33, 16.4, "Made in China", 1.4)], 6, None)  # fmt: skip
    bars(ImageDraw.Draw(t), 24, 60, 340, 30, "keyboard")
    im.paste(t, (round(20 * k), round(40 * k)))
    im.paste(
        tag(21, 24, [(10, 3, "42T3733AA", 2.6), (9, 7.5, "MP-07B83T0-442", 1.9), (7, 11, "MP-89T0", 1.9)], 6),
        (round(76 * k), round(58 * k)),
    )
    return im


def palm(k=4):
    """Underside of the palm rest from below: copper foil towards the machine's left, aluminium foil towards its right."""
    w, h = 268.0, 48.0  # x runs from the machine's right to its left
    im = Image.new("RGB", (round(w * k), round(h * k)), (34, 34, 36))
    d, rng = ImageDraw.Draw(im), random.Random("palm")
    d.rectangle((4 * k, 2 * k, 116 * k, (h - 3) * k), fill=(196, 199, 202))
    d.rectangle((117 * k, 4 * k, (w - 24) * k, (h - 3) * k), fill=(198, 126, 88))
    for x0, x1, c in ((5, 114, (178, 181, 184)), (119, w - 25, (176, 108, 74))):  # creases of the foil
        for _ in range(16):
            x, y, a, b = rng.uniform(x0 + 14, x1 - 14), rng.uniform(10, h - 10), rng.uniform(4, 13), rng.uniform(2, 7)
            q = [
                (x - a, y + rng.uniform(-b, b)),
                (x, y - b),
                (x + a, y + rng.uniform(-b, b)),
                (x + rng.uniform(-3, 3), y + b),
            ]
            d.polygon([(p * k, t * k) for p, t in q], fill=mix(im.getpixel((round(x * k), round(y * k))), c, 0.35))
    im.paste(tag(24, 6, [(12, 3, "60.47Q", 2.6)], k), (round(40 * k), round(16 * k)))
    return im


def fan(k=8):
    """Rotor seen through the round opening: hub, swept blades."""
    n = 50 * k
    im = Image.new("RGB", (n, n), (18, 18, 19))
    d, c = ImageDraw.Draw(im), n / 2
    for i in range(29):
        a = math.tau * i / 29
        pts = [
            (c + r * k * math.cos(a + t), c + r * k * math.sin(a + t))
            for r, t in ((9.5, 0), (15, 0.16), (20, 0.36), (24.6, 0.6))
        ]
        d.line(pts, fill=(74, 74, 76), width=round(0.9 * k))
        d.line([(x + 3, y + 3) for x, y in pts], fill=(42, 42, 44), width=round(0.6 * k))
    d.ellipse((c - 10 * k, c - 10 * k, c + 10 * k, c + 10 * k), fill=(52, 52, 54))
    return im


def fanlabel(k=10):
    im = Image.new("RGB", (17 * k, 17 * k), (196, 198, 199))
    d = ImageDraw.Draw(im)
    d.ellipse((0.4 * k, 0.4 * k, 16.6 * k, 16.6 * k), outline=(120, 120, 120), width=2)
    put(im, 8.5 * k, 5 * k, "BRUSHLESS", 1.7 * k, (50, 50, 54))
    put(im, 8.5 * k, 8.4 * k, "DC5V 0.38A", 1.8 * k, (50, 50, 54))
    put(im, 8.5 * k, 11.8 * k, "FAN", 2.0 * k, (50, 50, 54))
    return im


def module(front, k=9):
    """One side of a 204-pin memory module, 67.6 x 30 mm, contacts below."""
    w, h = 67.6, 30.0
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["ram"])
    d, rng = ImageDraw.Draw(im), random.Random(4)
    for _ in range(240):
        x, y = rng.uniform(2, w - 2), rng.uniform(2, h - 5)
        d.line(
            (x * k, y * k, (x + rng.uniform(-6, 6)) * k, (y + rng.choice((0, 0, 2))) * k), fill=(48, 134, 80), width=1
        )
    for i in range(102):
        x = 1.4 + 0.6 * i + (3.0 if i > 35 else 0)
        d.rectangle((x * k, (h - 2.6) * k, (x + 0.42) * k, h * k), fill=(212, 172, 88))
    for i in range(30):
        x, y = rng.uniform(4, w - 5), rng.choice((h - 5.4, 2.4, h - 7.6))
        d.rectangle((x * k, y * k, (x + 1.5) * k, (y + 0.8) * k), fill=(196, 196, 190))
        d.rectangle(
            ((x + 0.4) * k, y * k, (x + 1.1) * k, (y + 0.8) * k), fill=(140, 108, 80) if i % 2 else (40, 40, 42)
        )
    if not front:
        put(im, 34 * k, 3 * k, "94V-0", 1.6 * k, WHITE)
    return im


def ramlabel(k=9):
    im = tag(46, 9, [(20, 2.4, "2GB 2Rx8 PC3-8500S", 2.7), (20, 5.4, "DDR3 SO-DIMM", 2.0)], k)
    bars(ImageDraw.Draw(im), 4 * k, 7.0 * k, 34 * k, 1.5 * k, "ram")
    return im


def wlan(k=9):
    """Label of the wireless card, 47 x 24 mm."""
    im = tag(46, 25, [(17, 3.4, "Intel WiFi Link 5100", 2.8), (15, 7.2, "Model: 512AN_HMW", 2.0), (13, 10.4, "FCC / IC approved", 1.6), (12, 13.0, "3.3 V", 1.6)], k)  # fmt: skip
    d = ImageDraw.Draw(im)
    bars(d, 4 * k, 17 * k, 28 * k, 4.4 * k, "wlan")
    d.ellipse((36 * k, 17 * k, 44 * k, 22.6 * k), outline=(40, 80, 150), width=4)
    put(im, 40 * k, 19.8 * k, "intel", 2.4 * k, (40, 80, 150))
    return im


def disk_label(k=8):
    """Generic label of a 2.5 in disk: the photos show several makers."""
    im = tag(62, 56, [(31, 5, "2.5 in  SATA 3.0 Gb/s", 4.0), (31, 11, "160 GB   5400 RPM", 4.0), (31, 17, "5 V  0.7 A", 3.2), (31, 38, "DO NOT COVER THE HOLE", 2.4), (31, 43, "WARRANTY VOID IF REMOVED", 2.2)], k)  # fmt: skip
    d = ImageDraw.Draw(im)
    bars(d, 6 * k, 22 * k, 50 * k, 7 * k, "disk")
    d.rectangle((0, 50 * k, 62 * k, 56 * k), fill=(40, 76, 130))
    return im


def disk_board(k=7):
    """Circuit side of the disk."""
    im = Image.new("RGB", (round(98 * k), round(69 * k)), (150, 153, 154))
    d, rng = ImageDraw.Draw(im), random.Random("db")
    d.polygon(
        [(q[0] * k, q[1] * k) for q in ((1, 4), (46, 4), (54, 14), (54, 52), (46, 65), (1, 65))], fill=(24, 70, 82)
    )
    d.ellipse((60 * k, 21 * k, 88 * k, 49 * k), fill=(128, 131, 132), outline=(90, 92, 94), width=4)
    for x, y, a, b in ((16, 18, 14, 14), (34, 22, 9, 9), (20, 40, 11, 7), (38, 44, 6, 6)):
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=(36, 37, 40))
    for _ in range(120):
        x, y = rng.uniform(4, 50), rng.uniform(8, 60)
        d.rectangle(
            (x * k, y * k, (x + 1.4) * k, (y + 0.7) * k),
            fill=rng.choice(((170, 150, 120), (190, 192, 188), (40, 40, 42))),
        )
    return im


def lcdback(k=4):
    """ESTIMATE: back of the flat panel, plain metal with one label; no photo shows it."""
    im = Image.new("RGB", (274 * k, 176 * k), (176, 179, 181))
    d, rng = ImageDraw.Draw(im), random.Random("lcd")
    for i in range(176 * k):
        c = 176 + rng.randint(-3, 3)
        d.line((0, i, 274 * k, i), fill=(c, c + 2, c + 3))
    for x in (90, 180):
        d.line((x * k, 4 * k, x * k, 150 * k), fill=(158, 161, 163), width=3)
    d.rectangle((0, 158 * k, 274 * k, 176 * k), fill=(40, 96, 66))
    for i in range(16):
        d.rectangle(((12 + 16 * i) * k, 162 * k, (18 + 16 * i) * k, 166 * k), fill=(36, 37, 40))
    im.paste(tag(62, 16, [(31, 4, "12.1 in WXGA TFT LCD", 3.4), (31, 8.6, "1280 x 800", 3.0)], k), (24 * k, 128 * k))
    return im


def flex(k=8, whole=True):
    """Display lead: gilt mesh along one half, plain white along the other, orange film with print at the board's end."""
    im = Image.new("RGB", (30 * k, 17 * k), (168, 92, 32))
    d = ImageDraw.Draw(im)
    for i in range(-20, 60):
        d.line((i * k * 0.9, 0, (i * 0.9 + 17) * k, 17 * k), fill=(194, 126, 62), width=2)
        d.line((i * k * 0.9, 17 * k, (i * 0.9 + 17) * k, 0), fill=(194, 126, 62), width=2)
    if not whole:
        return im
    im.paste((206, 178, 120), (0, 0, 30 * k, 17 * k))
    for i in range(-20, 34):
        d.line((i * k * 0.9, 0, (i * 0.9 + 9) * k, 9 * k), fill=(104, 76, 44), width=3)
        d.line((i * k * 0.9, 9 * k, (i * 0.9 + 9) * k, 0), fill=(104, 76, 44), width=3)
    d.rectangle((0, 9 * k, 30 * k, 17 * k), fill=(222, 218, 208))
    d.rectangle((0, 0, 7.4 * k, 17 * k), fill=(168, 84, 28))
    for i in range(4):
        d.line(((1.4 + i * 1.3) * k, 3 * k, (1.4 + i * 1.3) * k, (12 - i * 1.6) * k), fill=(226, 206, 180), width=3)
    return im


def cardtag(k=8):
    """Barcode label of the memory-card reader; the bars mean nothing."""
    im, rng = Image.new("RGB", (24 * k, 27), (226, 226, 222)), random.Random(8)
    d, x = ImageDraw.Draw(im), 10
    while x < 24 * k - 10:
        d.rectangle((x, 10, x + rng.choice((0, 1, 2)), 24), fill=(40, 40, 42))
        x += rng.choice((3, 4, 5))
    return im


def green_card(w, h, seed, k=7, base=(30, 98, 60)):
    """A small circuit board with parts drawn on it: the photos show such cards only from afar."""
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(seed)
    for _ in range(int(w * h / 14)):
        x, y = rng.uniform(1, w - 3), rng.uniform(1, h - 3)
        d.line((x * k, y * k, (x + rng.uniform(-8, 8)) * k, y * k), fill=mix(base, (120, 180, 130), 0.4), width=1)
    for _ in range(int(w * h / 22)):
        x, y = rng.uniform(1.5, w - 3), rng.uniform(1.5, h - 3)
        a, b = rng.choice(((1.6, 0.8), (0.8, 1.6)))
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=(196, 198, 194))
        d.rectangle(
            ((x + a * 0.25) * k, (y + b * 0.25) * k, (x + a * 0.75) * k, (y + b * 0.75) * k),
            fill=rng.choice(((150, 110, 76), (40, 40, 42))),
        )
    return im


def artwork(a):
    pics = {
        "top": board("top"), "low": board("low"), "ich": ich(), "floor": floor(), "keyback": keyback(), "palm": palm(), "fan": fan(), "fanlabel": fanlabel(),
        "cpu": package(35, COLOURS["cpugreen"], 11, ((0.6, ("INTEL (M) (C) '06", "CORE 2 DUO")), (30.4, ("P8400", "2.26 / 3M / 1066")))), "gmch": package(34, COLOURS["gmch"], 13, ()),
        "ic:qfp": chip(12, 12, []), "ic:bios": tag(7, 9, [(3.5, 3.4, "LMC", 2.6)], 12).rotate(90, expand=True), "ic:so": chip(5, 4, [], 12), "ic:qfn": chip(5, 5, [], 12),
        "ic:kbc": chip(13, 13, []), "kbctag": tag(8, 8, [(4, 2.6, "LMC", 2.6), (4, 5.6, "KBC", 2.6)], 12),
        "module_a": module(True), "module_b": module(False), "ramlabel": ramlabel(), "wlan": wlan(), "disk": disk_label(), "diskboard": disk_board(), "lcdback": lcdback(), "flex": flex(), "ribbon": flex(3, False).resize((60, 30)),
        "celltag": tag(17, 9, [(8.5, 2.8, "CR2032  3V", 2.4), (8.5, 6.2, "92P1210", 2.2)], 10, None, (240, 238, 220)), "cardtag": cardtag(), "socktag": tag(40, 4.6, [], 8, "sock"),
        "iocard": green_card(60, 68, "io"), "modem": tag(38, 26, [(19, 5, "MODEM DAUGHTER CARD", 2.6), (17, 10, "V.92  56K", 2.6)], 7, "mdc"), "inverter": green_card(98, 9.4, "inv"), "bt": green_card(38, 11, "bt"),
        "flextag": tag(24, 5, [(12, 2.5, "FRU 44C9991", 2.6)], 8), "anttag": tag(34, 5, [(17, 2.5, "WLAN / WWAN ANTENNA", 2.2)], 8),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (24, 24), c) for n, c in COLOURS.items()}
    w, h = 3160, 4400
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im, sh = Image.new("RGB", (w, h), (30, 31, 33)), Image.new("RGB", (w // 4, h // 4), (255, 142, 0))
    ds = ImageDraw.Draw(sh)
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        key = n.removeprefix("c:")
        if key in BARE:
            rough, metal = BARE[key]
            ds.rectangle(
                (x // 4, y // 4, (x + p.width) // 4, (y + p.height) // 4),
                fill=(255, round(rough * 255), round(metal * 255)),
            )
        if n.startswith("c:"):
            patch[key] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/x200_inside.png")
    sh.save(f"{a}/x200_shine.png")
    print("[hq] x200_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
