"""Printed matter for the inside of the Sun Ultra 45: system board, chip tops, connector faces, labels. One opaque atlas,
`u45_inside.png`, serves every inner part. The board is drawn from ultra45_layout.py. Labels are set anew from the wording that can be
read in the photos and the service manual; serial numbers, bar codes and dates are left out. Sources: ultra45.sources.md, "Inside".
"""

import math
import random

import sun_mark

from machines import ultra45_layout as lay
from machines.dc5800_labels import Image, ImageDraw, bars, disk_board, put, tag
from machines.ibm5160_open_art import mix, pack
from machines.ultra45_labels import (
    fan_label,
    supply_label,
    screw_label,
    fan_text,
    pull,
    hdd,
    latch_text,
    mark,
    disk_front,
    disk_top,
    lands,
    lid,
    socket,
    honeycomb,
    hub,
    COLOURS,
    P,
    PB,
    canvas,
)

GREEN, DEEP, SILK = (30, 78, 52), (22, 58, 40), (206, 216, 206)


# --- the board -------------------------------------------------------------------------------


def tracks(d, s, back):
    """Buses between the large chips, then short tracks everywhere; their courses are invented."""
    rng = random.Random("tracks" + str(back))
    base, light = (DEEP, (44, 96, 68)) if back else (GREEN, (58, 122, 84))
    dim = [y for y, _ in lay.DIMMS]

    def run(a, b, n, gap, side):
        dx, dy = b[0] - a[0], b[1] - a[1]
        c, sx, sy = min(abs(dx), abs(dy)), math.copysign(1, dx), math.copysign(1, dy)
        for i in range(n):
            o = (i - n / 2) * gap
            if abs(dx) > abs(dy):
                q = (abs(dx) - c) * side
                pts = [(a[0], a[1] + o), (a[0] + sx * q - o * sx * sy * 0.41, a[1] + o), (a[0] + sx * (q + c) - o * sx * sy * 0.41, b[1] + o), (b[0], b[1] + o)]  # fmt: skip
            else:
                q = (abs(dy) - c) * side
                pts = [(a[0] + o, a[1]), (a[0] + o, a[1] + sy * q - o * sx * sy * 0.41), (b[0] + o, a[1] + sy * (q + c) - o * sx * sy * 0.41), (b[0] + o, b[1])]  # fmt: skip
            d.line(
                [((x - 97) * s, (y - 67) * s) for x, y in pts],
                fill=mix(base, light, rng.uniform(0.4, 1)),
                width=max(1, round(0.3 * s)),
            )

    for a, b, n, side in (((360, 170), (340, dim[1]), 110, 0.3), ((360, 380), (380, dim[5]), 110, 0.3), ((300, 210), (217, 334), 50, 0.5), ((300, 330), (217, 340), 60, 0.5), ((217, 340), (386, 532), 40, 0.4),
                          ((386, 532), (476, 520), 26, 0.5), ((386, 540), (250, 558), 40, 0.5), ((434, 645), (270, 645), 60, 0.4), ((434, 640), (386, 540), 34, 0.5), ((133, 541), (166, 500), 30, 0.4), ((217, 340), (133, 541), 40, 0.6),
                          ((505, 628), (560, 610), 34, 0.5)):  # fmt: skip
        run(a, b, n, 0.8, side)
    for _ in range(1500):
        x, y = rng.uniform(104, 570), rng.uniform(74, 692)
        run(
            (x, y), (x + rng.uniform(-44, 44), y + rng.uniform(-30, 30)), rng.choice((1, 1, 2, 3, 5)), 0.9, rng.random()
        )
    for _ in range(3800):
        x, y, r = rng.uniform(100, 574) - 97, rng.uniform(70, 696) - 67, 0.45
        d.ellipse(((x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s), fill=(122, 150, 128))


def through():
    """Pins that go through the board: x, y, radius, all in the photo's pixels."""
    out = []
    for a, b, y, kind in lay.SLOTS:
        pitch = 2.19 if kind == "pcix" else 1.72
        out += [
            (a + 5 + pitch * i, y + (i % 2 - 0.5) * 4 + q, 0.75)
            for i in range(int((b - a - 10) / pitch))
            for q in (-2.2, 2.2)
        ]
    for y, _ in lay.DIMMS:
        out += [(lay.DIMM_X - 110 + 2.19 * i + q, y + q * 3.2, 0.75) for i in range(100) for q in (-0.5, 0.5)]
    for x, y, a, b in lay.HEADERS:
        out += [(x + (i - (a - 1) / 2) * 4.37, y + (j - (b - 1) / 2) * 4.37, 1.2) for i in range(a) for j in range(b)]
    for x, y, dia, _, _ in lay.CANS:
        out += [(x + q * dia * 0.4, y, 1.1) for q in (-1, 1)]
    for x, y, a, _, up, _ in lay.COILS:
        out += [(x + (0 if up else q * a * 0.6), y + (q * a * 0.6 if up else 0), 1.5) for q in (-1, 1)]
    for n, (y0, y1) in lay.EDGE.items():
        pitch = 7.2 if n in ("p1", "p2") else 4.37
        out += [
            (556 - 5 * q, y0 + 4 + pitch * i, 1.6 if pitch > 5 else 1.1)
            for i in range(int((y1 - y0 - 4) / pitch))
            for q in (0, 1)
        ]
    for y0, y1 in ((139, 160), (176, 228), (243, 295), (311, 331), (351, 371), (390, 440)):
        out += [(q, y0 + 3 * i, 1.0) for q in (112, 117) for i in range(int((y1 - y0) / 3))]
    return out


def board(back=False, k=4.0):
    s = k / lay.K
    im, d = canvas(lay.W, lay.H, k, DEEP if back else GREEN)
    rng = random.Random("silk" + str(back))

    def X(x):
        return (x - 97) * s

    def Y(y):
        return (y - 67) * s

    def rect(x, y, a, b, **kw):
        d.rectangle((X(x - a / 2), Y(y - b / 2), X(x + a / 2), Y(y + b / 2)), **kw)

    def ring(x, y, r, **kw):
        d.ellipse((X(x - r), Y(y - r), X(x + r), Y(y + r)), **kw)

    def grid(x, y, n, m, pitch, r, ink, hole=0):
        for i in range(n):
            for j in range(m):
                a, b = (i - (n - 1) / 2) * pitch, (j - (m - 1) / 2) * pitch
                if max(abs(a), abs(b)) >= hole:
                    ring(x + a, y + b, r, fill=ink)

    tracks(d, s, back)
    pads = (150, 170, 152)
    if back:
        for x, y, n in (
            (360, 205, 31),
            (360, 336, 31),
            (217, 334, 28),
            (386, 532, 26),
            (434, 645, 26),
            (133, 541, 24),
            (476, 520, 20),
            (505, 628, 18),
        ):
            grid(x, y, n, n, 2.19, 0.6, pads)
        for _ in range(520):  # small parts of the solder side; no photo shows it
            x, y = rng.uniform(110, 560), rng.uniform(84, 684)
            a, b = rng.choice(((3, 1.6), (1.6, 3)))
            rect(x, y, a + 1.4, b + 1.4, fill=(190, 194, 188))
            rect(x, y, a * 0.6, b, fill=COLOURS[rng.choice(("tan", "chip"))])
    else:
        for (x, y), h in (((360, 210), 120), ((360, 336), 120)):
            rect(x, y, 158, h, outline=SILK, width=2)
        for x, y, a, b, c in lay.small():
            rect(x, y, a + 1.5, b + 1.5, outline=mix(GREEN, SILK, 0.75), width=1)
            rect(x, y, a + 0.5, b + 0.1, fill=(188, 190, 184)) if a > b else rect(
                x, y, a + 0.1, b + 0.5, fill=(188, 190, 184)
            )
            rect(x, y, a * (0.62 if a > b else 1), b * (1 if a > b else 0.62), fill=COLOURS[c])
            if rng.random() < 0.3:
                put(im, X(x), Y(y - b / 2 - 1.8), rng.choice("CRRCQLU") + str(rng.randint(10, 999)), 1.7 * s, SILK)
        for x, y, a, b, _, _, _ in lay.CHIPS:
            rect(x, y, a + 5, b + 5, outline=SILK, width=2)
        for x, y, a, b, *_ in lay.SINKS:
            rect(x, y, a + 3, b + 3, outline=SILK, width=2)
        for x, y, _ in lay.FETS:
            rect(x, y, 13, 14, fill=(176, 182, 172), outline=SILK, width=2)
        for x, y, a, b, up, _ in lay.COILS:
            rect(x, y, *((b * 1.72 + 3, a * 1.72 + 3) if up else (a * 1.72 + 3, b * 1.72 + 3)), outline=SILK, width=2)
        for x, y, dia, _, _ in lay.CANS:
            ring(x, y, dia * 0.86 + 1.4, fill=DEEP, outline=SILK, width=2)
        for a, b, y, _ in lay.SLOTS:
            rect((a + b) / 2, y, b - a + 4, 17, outline=SILK, width=2)
        for y, _ in lay.DIMMS:
            rect(lay.DIMM_X, y, 246, 14, outline=mix(GREEN, SILK, 0.7), width=1)
        for i in range(7):  # empty pad field, two rows
            for j in range(20):
                if i in (0, 1, 5, 6):
                    rect(lay.FIELD[0] + (j - 9.5) * 2.1, lay.FIELD[1] + (i - 3) * 1.1, 1.2, 0.9, fill=(196, 198, 190))
        ring(*lay.BATTERY, 19, outline=SILK, width=3)
    for x, y, r in through():
        ring(x, y, r + 0.5, fill=(186, 192, 184))
        if not back:
            ring(x, y, r * 0.5, fill=(34, 44, 38))
    for x, y in lay.SCREWS:
        ring(x, y, 9.6, fill=(56, 118, 80))
        for i in range(8):
            t = math.tau * i / 8
            ring(x + 7 * math.cos(t), y + 7 * math.sin(t), 1.5, fill=(200, 204, 198))
        ring(x, y, 4, fill=(16, 18, 17))
    if back:
        put(im, X(330), Y(120), "SOLDER SIDE", 5 * s, SILK)
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for x, y, q in lay.STAMPS:
        if q:
            ring(x, y, 7.4, outline=SILK, width=3)
        rect(x, y, 6.4, 6.4, fill=(214, 200, 66))
        put(im, X(x), Y(y), rng.choice("AKRT") + str(rng.randint(2, 9)), 3.6 * s, (60, 60, 40))
    for x, y in lay.RINGS:
        ring(x, y, 7.4, outline=SILK, width=3)
    for x, y, t, mm, turn in lay.WORDS:
        put(im, X(x), Y(y), t, mm * k, SILK, PB, turn)
    logo = sun_mark.brand(round(14 * s), SILK)
    im.paste(logo, (round(X(120) - logo.width / 2), round(Y(612) - logo.height / 2)), logo)
    rect(275, 609, 32, 10, fill=(216, 220, 214))
    put(im, X(275), Y(609), "COMPEQ", 6.4 * s, (40, 60, 48), PB)
    return im


# --- chips, sockets, modules ---------------------------------------------------------------------


def chip(w, h, rows, k=9, bg=None, edge=True):
    im, d = canvas(w, h, k, bg or COLOURS["chip"])
    if edge:
        d.rectangle(
            (0, 0, im.width - 1, im.height - 1),
            outline=mix(bg or COLOURS["chip"], (0, 0, 0), 0.35),
            width=max(1, k // 3),
        )
        d.ellipse((0.7 * k, (h - 1.7) * k, 1.7 * k, (h - 0.7) * k), fill=(30, 31, 33))
    for x, y, t, mm, spec, ink in rows:
        put(im, x * w * k, y * h * k, t, mm * k, ink, spec, 0, "lm")
    return im


def uli():
    """South bridge, its print as far as the photo shows it, without the lot number."""
    w = lay.BGA["uli"][2] / lay.K
    e = (190, 192, 194)
    im = chip(
        w,
        w,
        [
            (0.13, 0.28, "ULi", 6.4, PB, e),
            (0.62, 0.3, "mu", 3.8, PB, e),
            (0.13, 0.48, "M1575 A1", 2.7, P, e),
            (0.13, 0.76, "TWN", 2.7, P, e),
        ],
        9,
        (62, 60, 61),
        False,
    )
    return im.rotate(90)


def dimm(face, name="1GB PC2700R ECC REG"):
    """Registered DDR module, 133.35 x 30.5 mm: nine chips a side, two registers in front. Its label is an estimate."""
    k = 5.4
    im, d = canvas(133.35, 30.5, k, (26, 92, 58))
    rng = random.Random("dimm" + str(face))
    for _ in range(300):
        x, y = rng.uniform(2, 128) * k, rng.uniform(3, 25) * k
        d.line((x, y, x + rng.uniform(-6, 6) * k, y), fill=(40, 116, 76), width=1)
    for i in range(92):
        x = 3.4 + 1.27 * i + (5.6 if i > 51 else 0) * 0.6
        d.rectangle((x * k, 27.4 * k, (x + 0.95) * k, 30.2 * k), fill=(206, 170, 88))
    for i in range(24):
        x = 6 + i * 5.2
        d.rectangle((x * k, 24.4 * k, (x + 1.6) * k, 25.2 * k), fill=(150, 122, 92))
    if face:
        for x, w in ((58, 60), (68, 0)):
            if w:
                d.rectangle((44 * k, 1.4 * k, 90 * k, 8.4 * k), fill=(236, 236, 230))
                put(im, 67 * k, 3.6 * k, name, 2.6 * k, (50, 50, 54), PB)
                bars(d, 48 * k, 5.4 * k, 38 * k, 2.2 * k, "dimm")
    else:
        d.rectangle((52 * k, 16 * k, 84 * k, 22 * k), outline=(150, 176, 156), width=1)
    return im


def slot(ln, wide, body, rows, pitch, gap=None, gold=(190, 158, 84)):
    """Slot seen from its mouth."""
    k = 5
    im, d = canvas(ln, wide, k, body)
    dark = mix(body, (0, 0, 0), 0.72)
    d.rectangle((2 * k, (wide / 2 - 1) * k, (ln - 2) * k, (wide / 2 + 1) * k), fill=(14, 14, 16))
    for i in range(int((ln - 6) / pitch)):
        x = 3 + i * pitch
        for s in rows:
            d.rectangle(
                (x * k, (wide / 2 + s - 0.55) * k, (x + pitch * 0.55) * k, (wide / 2 + s + 0.55) * k), fill=dark
            )
        for s in (-0.8, 0.8):
            d.rectangle((x * k, (wide / 2 + s - 0.2) * k, (x + pitch * 0.5) * k, (wide / 2 + s + 0.2) * k), fill=gold)
    if gap:
        d.rectangle(((gap - 1) * k, (wide / 2 - 1.2) * k, (gap + 1) * k, (wide / 2 + 1.2) * k), fill=body)
    return im


def cells(n, m, pitch, body, hole=0.62, k=6):
    """Mouth of a plug or a header with n x m contacts."""
    im, d = canvas(n * pitch + 1.6, m * pitch + 1.6, k, body)
    for i in range(n):
        for j in range(m):
            x, y, r = 0.8 + (i + 0.5) * pitch, 0.8 + (j + 0.5) * pitch, pitch * hole / 2
            d.rectangle(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(16, 16, 18))
            d.rectangle(((x - 0.3) * k, (y - 0.3) * k, (x + 0.3) * k, (y + 0.3) * k), fill=(196, 166, 92))
    return im


def ribbon(k=4, mark=(168, 52, 48)):
    im, d = canvas(6, 50, k, COLOURS["ribbon"])
    for i in range(40):
        d.line((0, (0.6 + 1.25 * i) * k, 6 * k, (0.6 + 1.25 * i) * k), fill=(128, 128, 127), width=1)
    d.line((0, 1 * k, 6 * k, 1 * k), fill=mark, width=3)
    return im


# --- cards and small boards ----------------------------------------------------------------------


def small_board(w, h, name, k=5, seed=0, chips=(), green=(26, 92, 62), n=120):
    im, d = canvas(w, h, k, green)
    rng, lit = random.Random(name + str(seed)), mix(green, (120, 190, 140), 0.32)
    for _ in range(int(n * 2.2)):
        x, y = rng.uniform(2, w - 2), rng.uniform(2, h - 2)
        dx, dy = rng.uniform(-14, 14), rng.choice((-4, 0, 4))
        d.line(
            [(x * k, y * k), ((x + dx) * k, y * k), ((x + dx + abs(dy) * (1 if dx > 0 else -1)) * k, (y + dy) * k)],
            fill=lit,
            width=1,
        )
    for _ in range(n):
        x, y = rng.uniform(3, w - 3), rng.uniform(3, h - 3)
        a, b = rng.choice(((1.8, 1.0), (1.0, 1.8), (2.6, 1.4)))
        d.rectangle(
            ((x - a / 2 - 0.3) * k, (y - b / 2) * k, (x + a / 2 + 0.3) * k, (y + b / 2) * k), fill=(196, 199, 192)
        )
        d.rectangle(
            ((x - a / 3) * k, (y - b / 2) * k, (x + a / 3) * k, (y + b / 2) * k),
            fill=COLOURS[rng.choice(("tan", "chip"))],
        )
    for _ in range(n * 2):
        x, y = rng.uniform(2, w - 2) * k, rng.uniform(2, h - 2) * k
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(150, 176, 156))
    for x, y, a, b in chips:
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), outline=SILK, width=2)
    if name:
        put(im, w * k / 2, 3.4 * k, name, 2.6 * k, SILK, PB)
    return im


def card(back, k=3.2):
    """XVR-100 graphics card, 167.6 x 98 mm with its gold edge below; the course of its tracks is invented."""
    w, h = 163, 98
    im = small_board(w, h, "", k, back, () if back else ((58, 34, 32, 32), (100, 30, 22, 12), (100, 48, 22, 12)), n=220)
    d = ImageDraw.Draw(im)
    if back:
        for i in range(26):
            for j in range(26):
                x, y = 61 + 1.05 * i, 37 + 1.05 * j
                d.ellipse((x * k - 2, y * k - 2, x * k + 2, y * k + 2), fill=(170, 190, 172))
        put(im, 120 * k, 12 * k, "XVR-100", 5 * k, SILK, PB)
    return im


def fingers(k=6):
    im, d = canvas(128, 8, k, (26, 92, 62))
    for i in range(94):
        x = 0.8 + 1.27 * i + (3.6 if i > 48 else 0) + (3.0 if i > 61 else 0)
        d.rectangle((x * k, 0.4 * k, (x + 0.9) * k, 8 * k), fill=(212, 176, 92))
    return im


# --- labels --------------------------------------------------------------------------------------


def artwork(a, own=None):
    """`own` holds the pictures a sister machine draws otherwise."""
    C = COLOURS
    white = (236, 236, 230)
    pics = {
        "board": board(), "board_b": board(True, 2.2), "uli": uli(), "sas": tag(16, 16, [], 9, None, (206, 208, 208)),
        "plcc": tag(12, 12, [], 9, "plcc", white), "flash": tag(17, 9, [], 9, "flash", white), "blank": tag(9, 8, [], 8, None, white),
        "nvram": tag(25, 9, [], 9, "nvram", (226, 176, 48)).rotate(90, expand=True), "battery": tag(20, 20, [(10, 5, "+", 6), (10, 10.6, "CR2032", 3), (10, 14.8, "3V", 2.6)], 8, None, (196, 198, 198)),
        "dimm1": dimm(True), "dimm0": dimm(False), "s:pcie": slot(97, 8, C["ivory"], (-2.6, 2.6), 1.0, 15), "s:short": slot(56, 8, C["ivory"], (-2.6, 2.6), 1.0, 15), "s:pcix": slot(128, 9, C["slotgreen"], (-3, 3), 1.27, 63),
        "s:blue": slot(136, 7, C["slotblue"], (-2.4, 2.4), 1.27, 74), "s:black": slot(136, 7, C["slotblack"], (-2.4, 2.4), 1.27, 74), "j42": cells(34, 2, 1.6, C["ink"]), "j11": cells(25, 2, 2.54, C["ink"]), "j3": cells(11, 2, 2.4, C["ink"]),
        "p12": cells(12, 2, 4.2, C["white"]), "p9": cells(8, 2, 4.2, C["white"]), "p6": cells(3, 2, 4.2, C["ink"]), "ribbon": ribbon(), "card": card(False), "card_b": card(True), "fingers": fingers(),
        "ati": chip(27, 27, [(0.14, 0.28, "ATI", 6, PB, (200, 201, 202)), (0.14, 0.52, "RADEON 7000", 3, PB, (200, 201, 202))], 7), "hdbp": small_board(150, 112, "DISK BACKPLANE", 3.6, n=70), "hdbp_b": small_board(150, 112, "", 3, 1, n=110),
        "fanbp": small_board(40, 26, "FAN BACKPLANE", 6, n=16), "iobd": small_board(160, 126, "AUDIO / USB", 3.2, n=150, chips=((60, 50, 12, 12),)), "fan": fan_label(), "supply": supply_label().crop((228, 0, 660, 368)), "supply2": supply_label().crop((0, 80, 225, 361)), "screwtag": screw_label(), "fantext": fan_text(), "pull": pull(),
        "latchtext": latch_text(), "disc": mark(15, 26, C["pale"], (126, 130, 132)), "sledmark": mark(11, 16, C["sledd"], (172, 175, 177)), "diskfront": disk_front(), "disktop": disk_top(), "diskboard": disk_board(),
        "dvd": tag(110, 80, [(55, 16, "DVD-DUAL DRIVE", 7), (55, 30, "+5V  1.6A", 4), (55, 44, "CLASS 1 LASER PRODUCT", 4.4), (55, 54, "LASER KLASSE 1", 4)], 4, None, white), "lands": lands(), "ihs": lid(), "socket": socket(), "honey": honeycomb(), "hub": hub(), "p1": tag(10, 12, [(5, 6, "P1.", 6)], 8, None, white), "p2": tag(10, 12, [(5, 6, "P2.", 6)], 8, None, white),
    }  # fmt: skip
    pics |= {f"hdd{i}": hdd(i) for i in range(4)}
    pics |= {f"legs{n}": legs(n) for n in (8, 14, 20, 24)}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
    pics |= own or {}
    w = 2700
    at, used = pack(pics, w, 5000)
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
    im.save(f"{a}/u45_inside.png")
    print("[hq] u45_inside", w, h)
    return {"rects": rects, "patch": patch}


def legs(n, k=8):
    """Row of n bent legs over the board."""
    im = Image.new("RGB", (n * k * 2, 3 * k), GREEN)
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle(((2 * i + 0.5) * k, 0, (2 * i + 1.5) * k, 3 * k), fill=(192, 194, 190))
    return im
