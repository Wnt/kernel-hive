"""Printed matter of the 7151 console: lamp panels, engineer's panel, meters, key legends. The wording is IBM's, from photos and from the
manuals; places measured in photos (ibm7094_layout.py)."""

from art import Image, ImageDraw
from machines import ibm7094_ink as ink
from machines import ibm7094_layout as lay

DARK, MID, OLIVE = "#4c4d50", "#87888a", "#7f8175"
FLAT = {
    "cream": ("#cfcdc0", 0.5, 0.0), "desk": ("#85877f", 0.55, 0.0), "table": ("#dcdbd2", 0.42, 0.0), "dark": (DARK, 0.55, 0.0),
    "mid": (MID, 0.55, 0.0), "kick": ("#48494b", 0.6, 0.0), "white": ("#e4e3db", 0.35, 0.0), "rocker": ("#54575c", 0.35, 0.0),
    "rocker2": ("#e2e1da", 0.35, 0.0), "void": ("#0c0c0d", 0.9, 0.0), "lens": ("#6e6c5c", 0.3, 0.0), "steel": ("#b5b6b3", 0.3, 0.7),
    "alu": ("#a9aaa7", 0.4, 0.6), "red": ("#a3201c", 0.4, 0.0), "capred": ("#8e2723", 0.4, 0.0), "capyellow": ("#cfc77c", 0.45, 0.0),
    "capwhite": ("#c5c3b6", 0.45, 0.0), "capblack": ("#1d1d1f", 0.35, 0.0), "frame": ("#8d8f8c", 0.5, 0.2), "relay": ("#26272a", 0.5, 0.0),
    "coil": ("#7b4a2c", 0.5, 0.2), "yellow": ("#c99a22", 0.6, 0.0), "brown": ("#6b4a33", 0.7, 0.0), "phenol": ("#5b3823", 0.6, 0.0),
    "gold": ("#b79a55", 0.4, 0.5), "wirered": ("#9a2f28", 0.6, 0.0), "wireblue": ("#33507c", 0.6, 0.0), "can": ("#9da0a2", 0.35, 0.6),
    "gate": ("#a7a89f", 0.5, 0.1), "meter": ("#dfe0da", 0.25, 0.0), "black": ("#161617", 0.5, 0.0), "blue": ("#2c4a80", 0.5, 0.0),
}  # fmt: skip
P = lay.P


def stripes(p, edges, tones, y0, y1):
    for a, b, t in zip(edges, edges[1:], tones, strict=False):
        p.rect(a, y0, b, y1, DARK if t else MID)


def digits(p, xs, nums, y):
    for x, n in zip(xs, nums, strict=True):
        p.text(x, y, str(n), 2.6)


def index_edges(x0):
    e = [x0 + P * (i - 0.5) for i in (3, 6, 9, 12)]
    return [0, *e, x0 + 14 * P + 14]


def box(k):
    """Face of the index register display on top of the console."""
    w = lay.BOX["x"][1] - lay.BOX["x"][0]
    p = ink.Pic(w, lay.BOX["h"], k, DARK)
    x0 = 28.5
    e = index_edges(x0)
    stripes(p, e, (0, 1, 0, 1, 0), 0, lay.BOX["h"])
    for c, y in zip("DEFG", lay.BOX["rows"], strict=True):
        digits(p, [x0 + x for x in lay.INDEX], range(3, 18), y - 8.6)
        p.text(x0 + 7 * P, y - 14.2, f"INDEX {c}", 2.9, width=58)
    p.text(367, 47, "MULTIPLE", 3.4)
    p.text(367, 53, "TAG MODE", 3.4)
    for x in (313.5, 421.5, 529.5, 637.5):
        p.rect(x - 0.5, 0, x + 0.5, lay.BOX["h"], "#1a1a1b")
    return p.done()


def upper(k):
    x0, x1, y0, y1 = lay.UPPER
    p = ink.Pic(x1 - x0, y1 - y0, k, DARK)
    X, Y = lambda x: x - x0, lambda y: y - y0
    stripes(p, index_edges(-x0), (0, 1, 0, 1, 0), 0, y1 - y0)
    for c, y in zip("ABC", (-150.5, -114.5, -78.5), strict=True):
        digits(p, [X(x) for x in lay.INDEX], range(3, 18), Y(y) - 9)
        p.text(X(7 * P), Y(y) - 16.5, f"INDEX {c}", 3.1, width=58)
    p.rect(X(280.7), 0, X(364), y1 - y0, "#434447")
    p.rect(X(364), Y(-135), X(x1), Y(-100), MID)
    for x, s in zip(
        lay.STATUS,
        ("TRAP", "SIMULATE", "ACCUMULATOR OVERFLOW", "QUOTIENT OVERFLOW", "READ/WRITE SELECT", "DIVIDE CHECK"),
        strict=True,
    ):
        w = s.split()
        for i, t in enumerate(w):
            p.text(X(x), Y(-160.2) - 5.4 * (len(w) - 1 - i), t, 2.5)
    for x in (399.6, 437.9, 475.9, 513.8, 551.9, 590):
        p.rect(X(x) - 0.4, Y(-168), X(x) + 0.4, Y(-145), ink.WHITE)
    p.text(X(657.5), Y(-166), "SENSE", 2.6, width=17)
    digits(p, [X(x) for x in lay.FLAGS], range(1, 5), Y(-158.5))
    p.text(X(19.05 * 28.5), Y(-130), "INSTRUCTION", 3.3, width=92)
    digits(p, [X(x) for x in lay.cols(20, 18)], ["S", *range(1, 18)], Y(-122.7))
    for c in (20, 23, 26, 29, 31, 34):
        p.rect(X((c + 0.5) * P) - 0.4, Y(-125), X((c + 0.5) * P) + 0.4, Y(-109), ink.WHITE)
    p.text(X(19.05 * 30), Y(-93.5), "INSTRUCTION COUNTER", 3.3, width=160)
    digits(p, [X(x) for x in lay.cols(23, 15)], range(21, 36), Y(-86.3))
    for c in (25, 28, 31, 34):
        p.rect(X((c + 0.5) * P) - 0.4, Y(-89), X((c + 0.5) * P) + 0.4, Y(-73), ink.WHITE)
    return p.done()


def lower(k):
    x0, x1, y0, y1 = lay.LOWER
    p = ink.Pic(x1 - x0, y1 - y0, k, DARK)
    X, Y = lambda x: x - x0, lambda y: y - y0
    e = [0, *(X((c - 0.5) * P) for c in (1, 3, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35)), x1 - x0]
    stripes(p, e, [i % 2 for i in range(14)], 0, y1 - y0)
    for y, first, n, t, mid, w in (
        (0, "S", 0, "STORAGE", 17, 60),
        (36, "SQP", 0, "ACCUMULATOR", 17, 100),
        (72, "S", 0, "M-Q", 17, 16),
    ):
        digits(p, [X(P * i) for i in range(len(first))], first, Y(y) - 9)
        digits(p, [X(P * i) for i in range(3, 38)], range(1, 36), Y(y) - 9)
        p.text(X(P * mid), Y(y) - 16.8, t, 3.1, width=w)
    return p.done()


def right(k):
    x0, x1, y0, y1 = lay.RIGHT
    p = ink.Pic(x1 - x0, y1 - y0, k, DARK)
    X, Y = lambda x: x - x0, lambda y: y - y0
    p.rect(0, Y(-101.5), X(929), y1 - y0, OLIVE)
    p.rect(X(929), 0, x1 - x0, y1 - y0, "#434447")
    p.text(X(803), Y(-167), "EMERGENCY", 2.7)
    p.text(X(803), Y(-161), "POWER OFF", 2.7)
    p.text(X(888), Y(-92), "TRAP", 2.6)
    p.text(X(888), Y(-87), "CONTROL", 2.6)
    p.text(X(840), Y(-66.5), "I/O CHANNEL", 2.8, width=52)
    for x, c in zip(lay.CHANNEL, "ABCDEFGH", strict=True):
        p.text(X(x), Y(-59.5), c, 2.6)
        p.rect(X(x) - 0.35, Y(-56), X(x) + 0.35, Y(-41), ink.WHITE)
    for y, s, w in zip(
        lay.CHANNEL_ROWS,
        ("CHANNEL SELECT", "COMMAND TRAP", "TAPE CHECK TRAP", "CHANNEL TAPE CHECK"),
        (68, 62, 72, 86),
        strict=True,
    ):
        p.text(X(840), Y(y) - 10, s, 2.6, width=w)
    return p.done()


CEX = [16 + 22 * i for i in range(5)]
CEY = [27, 45.5, 64, 91, 114, 139, 163]


def engineer(k):
    """The customer engineer's panel behind the door, 230 x 268 mm."""
    p = ink.Pic(230, 268, k, "#55585b")
    p.text(64, 9, "ADDRESS REGISTER", 3.0)
    for r in range(3):
        digits(p, CEX, [3 + r + 3 * i for i in range(5)], CEY[r] - 9)
    for i in range(4):
        p.rect(CEX[i] + 11.4, 16, CEX[i] + 12, 72, ink.WHITE)
    p.text(CEX[1] + 12, 77.5, "CYCLE TIME", 3.0)
    p.text(CEX[4], 75.5, "MULT TIME", 2.6)
    p.text(CEX[4], 80.5, "ERROR", 2.6)
    for x, s in zip(CEX, "ILEB", strict=False):
        p.text(x, 83, s, 2.6)
    p.rect(CEX[0], 90.7, CEX[4], 91.3, ink.WHITE)
    p.text(CEX[1], 102, "TALLY COUNTER", 2.6)
    for y, row in ((105.5, ("1", "2", "3", "DP2", "DP1")), (130, ("CARRY", "FP", "9 CARRY", "ACC-9P", "Q CARRY"))):
        for x, s in zip(CEX, row, strict=True):
            p.text(x, y, s, 2.3)
    for x, s in zip(CEX, ("MSTR STOP", "END OPER", "DIAG", "OVLP", "II"), strict=True):
        for i, t in enumerate(s.split()):
            p.text(x, 154.5 - 4.2 * (len(s.split()) - 1 - i), t, 2.3)
    for x, up, dn in (
        (24, "I/O INTLK", "MANUAL"),
        (62, "CONTINUOUS ENTER", "INSTRUCTION"),
        (102, "MULT STEP", "HIGH SPEED"),
    ):
        p.text(x, 179, up, 2.2)
        p.text(x, 184, dn, 2.2)
    p.text(24, 214, "AUTOMATIC", 2.2)
    p.text(102, 211, "LOW SPEED", 2.2)
    for x, y, s in ((24, 232, "MEM DIAG"), (62, 224, "NO"), (62, 229, "OVERLAP"), (102, 224, "DISPLAY"), (102, 229, "IBR"), (198, 25, "MEMORY"), (198, 30, "NULLIFY"),
                    (198, 35, "24 K"), (198, 63, "16 K"), (144, 83, "MEM BIAS"), (144, 88, "ODD"), (144, 108, "EVEN"), (156, 172, "MACHINE"), (156, 177, "CYCLE"),
                    (198, 176, "DC ON"), (198, 202, "OFF"), (156, 214, "AUXILIARY"), (156, 219, "START & RESET"), (198, 228, "PHONE")):  # fmt: skip
        p.text(x, y, s, 2.3)
    return p.done()


def meter(k, scale):
    """Dial of a direct current voltmeter of the marginal check panel."""
    import math

    p = ink.Pic(106, 80, k, "#e3e3dc")
    cx, cy, r = 53, 78, 52
    q = p.k
    p.d.arc(((cx - r) * q, (cy - r) * q, (cx + r) * q, (cy + r) * q), 222, 318, fill=(30, 30, 30), width=round(0.5 * q))
    p.d.arc(
        ((cx - r + 4) * q, (cy - r + 4) * q, (cx + r - 4) * q, (cy + r - 4) * q),
        222,
        318,
        fill=(150, 150, 146),
        width=round(2.4 * q),
    )
    n = len(scale)
    for i in range((n - 1) * 5 + 1):
        a = math.radians(222 + 96 * i / ((n - 1) * 5))
        big = i % 5 == 0
        c, s = math.cos(a), math.sin(a)
        e = r + (5 if big else 2.6)
        p.d.line(
            ((cx + r * c) * q, (cy + r * s) * q, (cx + e * c) * q, (cy + e * s) * q),
            fill=(30, 30, 30),
            width=round(0.45 * q),
        )
        if big:
            p.text(cx + (r + 9) * c, cy + (r + 9) * s, str(scale[i // 5]), 2.6, "#1e1e1e")
    p.text(cx, 48, "D. C. VOLTS", 2.6, "#1e1e1e")
    p.d.line((cx * q, 74 * q, (cx + 0) * q, 24 * q), fill=(20, 20, 20), width=round(0.6 * q))
    return p.done()


def sign(k):
    p = ink.Pic(488, 33, k, "#c9cac4")
    p.rect(0, 0, 80, 33, "#a9adae")
    ink.ibm_block(p, 8, 16.5, 20, "#f0f0ea")
    p.rect(80, 0, 204, 33, "#1a1a1c")
    ink.outline(p, 93, 16.5, "7094", 18, "#e6e6e0", "#1a1a1c", width=98)
    p.text(360, 23, "DATA PROCESSING SYSTEM", 8.2, "#3c3e40", width=218)
    return p.done()


def words(k, w, h, bg, items, tone="#33353a"):
    p = ink.Pic(w, h, k, bg)
    for x, s, cap, wide in items:
        p.text(x, h / 2, s, cap, tone, width=wide)
    return p.done()


LEGENDS = {
    "program_stop": ("PROGRAM STOP", 0), "io_check": ("I/O CHECK", 0), "ready": ("READY", 0), "automatic": ("AUTOMATIC", 0),
    "power": ("POWER", 1), "mod_check_plus_6": ("+6 MOD_CHK", 0), "mod_check_minus_12": ("-12 MOD_CHK", 0), "cpr_power_check": ("CEN_CPR PWR_CHK", 0),
    "io_power_check": ("I/O PWR_CHK", 0), "console_power": ("CONSOLE POWER ON", 1), "normal_off": ("NORMAL OFF", 1), "power_on": ("POWER ON", 1),
    "clear": ("CLEAR", 1), "reset": ("RESET", 1), "display_indicators": ("DISPLAY INDICATORS", 1), "display_effective": ("DISPLAY EFFECTIVE ADDRESS", 1),
    "load_tape": ("LOAD TAPE", 1), "load_cards": ("LOAD CARDS", 1), "start": ("START", 1), "multiple_step": ("MULTIPLE STEP", 1), "single_step": ("SINGLE STEP", 1),
    "enter_mq": ("ENTER MQ", 1), "enter_instruction": ("ENTER INSTRUCTION", 1), "display_storage": ("DISPLAY STORAGE", 1), "pull": ("P U L L", 1),
}  # fmt: skip


def legends(a, name, table, W=2048, H=768, k=9, w=25, cap=2.3):
    """Words on a clear ground, so that the cap behind them can light up."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    out, x, y = {}, 4, 4
    ph = round(20 * k)
    pw = round(w * k)
    for n, (s, light) in table.items():
        if x + pw + 4 > W:
            x, y = 4, y + ph + 4
        c = (232, 232, 226) if light else (32, 32, 34)
        im.paste((*c, 0), (x, y, x + pw, y + ph))
        lines = [t.replace("_", " ") for t in s.split()]
        step = 3.9 if n != "pull" else 4.6
        for i, t in enumerate(lines):
            f = ink.font(ink.SANS, cap * k / 0.7)
            d.text(
                (x + pw / 2, y + ph / 2 + (i - (len(lines) - 1) / 2) * step * k), t, font=f, fill=(*c, 255), anchor="mm"
            )
        out[n] = [[x / W, 1 - (y + ph) / H, (x + pw) / W, 1 - y / H], [w, 20]]
        x += pw + 4
    im.save(f"{a}/{name}_legend.png")
    return out


def artwork(a):
    s = ink.Sheet("ibm7094", 2560, 2560, FLAT)
    k = 3.4
    for n, im in (
        ("box", box(k)),
        ("upper", upper(k)),
        ("lower", lower(k)),
        ("right", right(k)),
        ("engineer", engineer(k)),
    ):
        s.add(n, im, 0.62)
    s.add("volts_low", meter(k, [9, 10, 11, 12, 13, 14, 15]), 0.3)
    s.add("volts_high", meter(k, [0, 10, 20, 30, 40, 50, 60, 70]), 0.3)
    s.add("sign", sign(k), 0.5)
    desk = FLAT["desk"][0]
    p = ink.Pic(230, 40, k, desk)
    p.text(120, 6, "I/O CHANNEL", 2.6, "#33353a")
    for i, t in enumerate(("METX", "STOR", 1, 2, 3, 4, 5, 6, 7, 8, "CONS")):
        p.text(24 + 17.6 * i, 14, str(t), 2.3, "#33353a")
    s.add("marginal", p.done(), 0.55)
    rx = (lay.ROCK[1] - lay.ROCK[0]) / 36
    s.add(
        "titles",
        words(
            k,
            640,
            6,
            desk,
            [(78, "OPERATION", 3, 74), (263, "DECREMENT", 3, 77), (386, "INDEX", 3, 38), (571, "ADDRESS", 3, 65)],
        ),
        0.55,
    )
    s.add(
        "numbers",
        words(k, 740, 5, desk, [(6 + rx * (i + 0.5), t, 2.5, None) for i, t in enumerate(["S", *range(1, 36)])]),
        0.55,
    )
    s.add("sense", words(k, 60, 6, desk, [(30, "SENSE", 3, 40)]), 0.55)
    s.add("sense_n", words(k, 130, 5, desk, [(16 + 19.7 * i, str(i + 1), 2.5, None) for i in range(6)]), 0.55)
    for n in ("AUTOMATIC", "MANUAL", "RESET"):
        s.add(n.lower(), words(k, 30, 5, desk, [(15, n, 2.4, None)]), 0.55)
    s.add("hours", words(k, 34, 9, "#1c1c1d", [(4 + 5.2 * i, "0", 4.4, None) for i in range(6)], "#dcdcd6"), 0.4)
    return s.save(a) | {"legend": legends(a, "ibm7094", LEGENDS)}
