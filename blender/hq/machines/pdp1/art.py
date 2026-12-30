"""Printed matter of the PDP-1: operator panel, header, typewriter keys, plates, plain colours. All drawn here with free fonts; the layout
of the panels is measured from photos."""

import os

import art
from art import Image
from machines.shared import handwritten as pen
from machines.pdp1 import layout as lay

FONTS = os.environ.get("HQ_FONTS", "")
INK = (226, 230, 226)
PANEL = "#386380"
HEADER = "#355e80"
# colour, roughness, metalness
FLAT = {
    "pd_panel": (PANEL, 0.42, 0.0), "pd_header": (HEADER, 0.45, 0.0), "pd_frame": ("#8f918c", 0.42, 0.45), "pd_light": ("#c9c8c0", 0.4, 0.3), "pd_kick": ("#6d6f6d", 0.5, 0.1),
    "pd_top": ("#55585a", 0.5, 0.2), "pd_shelf": ("#a9a8a1", 0.4, 0.0), "pd_edge": ("#85857f", 0.5, 0.0), "pd_leg": ("#434d4c", 0.45, 0.1), "pd_foot": ("#858883", 0.5, 0.2),
    "pd_alu": ("#b9b8b2", 0.34, 0.6), "pd_alu2": ("#a3a29d", 0.38, 0.6), "pd_chrome": ("#d6d6d3", 0.14, 0.7), "pd_steel": ("#b4b5b2", 0.28, 0.6), "pd_brass": ("#c2ad78", 0.25, 0.9),
    "pd_black": ("#1b1b1d", 0.5, 0.0), "pd_void": ("#0b0b0c", 0.9, 0.0), "pd_lamp": ("#7c7750", 0.35, 0.0),
    "pd_red": ("#b52a26", 0.45, 0.0), "pd_rack": ("#1f74b0", 0.35, 0.0), "pd_tape": ("#d3c263", 0.8, 0.0), "pd_tape2": ("#bdb99f", 0.8, 0.0), "pd_paper": ("#e9e7de", 0.8, 0.0),
    "pd_key": ("#67645e", 0.42, 0.0), "pd_deck": ("#c8c3b5", 0.6, 0.0), "pd_tan": ("#a08b72", 0.5, 0.0), "pd_knob": ("#7d7d7a", 0.5, 0.0), "pd_red2": ("#7d1d1b", 0.8, 0.0), "pd_seam": ("#232a30", 0.8, 0.0), "pd_door2": ("#2b4a63", 0.45, 0.0),
    "pd_rubber": ("#161617", 0.55, 0.0), "pd_post": ("#b4b4ae", 0.5, 0.2),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def font(name, px):
    return art.ImageFont.truetype(f"{FONTS}/{name}", max(4, round(px)))


def spaced(d, x, y, s, cap, width, ink, k, anchor="m", face="Barlow-Medium.ttf", gap=0.27, bold=0):
    """`s` in capitals `cap` mm high, tracked out to `width` mm (None: a plain gap); (x, y) mm is the middle or the left end of the line's middle."""
    f = font(face, cap * k / 0.7)
    w = [f.getlength(c) for c in s]
    gap = gap * cap * k if width is None else (width * k - sum(w)) / max(1, len(s) - 1)
    total = sum(w) + gap * (len(s) - 1)
    px = x * k - (total / 2 if anchor == "m" else 0)
    for c, a in zip(s, w, strict=True):
        d.text((px, y * k), c, font=f, fill=ink, anchor="lm", stroke_width=bold)
        px += a + gap


def bracket(d, x0, x1, y, ticks, k, drop=3.6):
    """The white line over a row, with a tick down at each octal digit."""
    t = 0.75 * k
    d.rectangle((x0 * k, y * k, x1 * k, y * k + t), fill=INK)
    for x in (x0, *ticks, x1):
        end = 1.35 if x in (x0, x1) else 1
        d.rectangle((x * k - t / 2, y * k, x * k + t / 2, (y + drop * end) * k), fill=INK)


def operator(k):
    """Face of the operator panel, 505 x 242 mm; x from its left edge, y down from the top edge."""
    ss = 2
    q = k * ss
    w, h = 2 * lay.WB, 242.1
    im = Image.new("RGB", (round(w * q), round(h * q)), rgb(PANEL))
    d = art.ImageDraw.Draw(im)
    ox = lay.WB
    p = lay.PITCH
    c0 = lay.COL[0] + ox
    edge = lambda i: c0 + p * (i - 0.5)  # noqa: E731
    for name, left, ext in (
        ("pc", "PROGRAM COUNTER", True),
        ("ma", "MEMORY ADDRESS", True),
        ("mb", "MEMORY BUFFER", False),
        ("ac", "ACCUMULATOR", False),
        ("io", "IN - OUT", False),
        ("ad", "ADDRESS", True),
        ("tw", "TEST WORD", False),
    ):
        v = lay.ROWS[name] - 7.9
        y = v - 5.0
        if ext:
            bracket(d, edge(2) + 0.2, edge(6) - 1.0, v, [edge(3)], q)
            bracket(d, edge(6) + 0.8, edge(18) + 1.3, v, [edge(i) for i in (9, 12, 15)], q)
            spaced(d, edge(4), y, "EXTENSION", 2.9, 27.5, INK, q)
            spaced(
                d, edge(12) - (0 if name != "ad" else -1), y, left, 2.9, {"pc": 48.4, "ma": 47, "ad": 23}[name], INK, q
            )
            if name == "ad":
                spaced(d, c0 + 1.5, y, "EXTEND", 2.9, 18.8, INK, q)
        else:
            bracket(d, edge(0), edge(18) + 1.3, v, [edge(i) for i in (3, 6, 9, 12, 15)], q)
            spaced(d, edge(9) + 1.0, y, left, 2.9, {"mb": 42.8, "ac": 37, "io": 21, "tw": 28.5}[name], INK, q)
    for x in (34.0, 106.4):
        d.rectangle(((x + ox - 0.8) * q, 50.5 * q, (x + ox + 0.8) * q, 201 * q), fill=INK)
    for v, s in zip(
        lay.MID_V,
        (
            "RUN",
            "CYCLE",
            "DEFER",
            "H.S. CYCLE",
            "BRK. CTR. 1",
            "BRK. CTR. 2",
            "OVER FLOW",
            "READ IN",
            "SEQ. BREAK",
            "EXTEND",
            "I - O HALT",
            "I - O COM'DS",
            "I - O SYNC",
        ),
        strict=True,
    ):
        spaced(d, 58.3 + ox, v, s, 2.9, None, INK, q, "l")
    for v, s in ((49.0, "POWER"), (61.4, "SINGLE STEP"), (74.2, "SINGLE INST.")):
        spaced(d, 152.7 + ox, v - 0.8, s, 2.9, None, INK, q, "l")
    for v in (87.0, 141.4):
        d.rectangle(((123.4 + ox) * q, (v - 0.55) * q, (187.3 + ox) * q, (v + 0.55) * q), fill=INK)
    spaced(d, 155 + ox, 95.7, "SENSE SWITCHES", 2.9, 45, INK, q)
    spaced(d, 155.9 + ox, 149.0, "PROGRAM FLAGS", 2.9, 43, INK, q)
    spaced(d, 150.1 + ox, 178.0, "INSTRUCTION", 2.9, 33.4, INK, q)
    for i, x in enumerate(lay.RIGHT_X):
        for v in (132.5, 167.7):
            spaced(d, x + 0.5 + ox, v, str(i + 1), 2.9, None, INK, q)
    bracket(d, 117.5 + ox, 182.0 + ox, 183.0, [155.2 + ox], q)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def ledge(k):
    ss = 2
    q = k * ss
    w, h = 2 * lay.WB, 58.4
    im = Image.new("RGB", (round(w * q), round(h * q)), rgb(PANEL))
    d = art.ImageDraw.Draw(im)
    for x, s in lay.LEDGE:
        spaced(d, x + lay.WB + (1.5 if x < 100 else 0.2), lay.LEDGE_TEXT, s, 2.9, None, INK, q)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


HP = 12.55  # lamp pitch of the header
HX0 = -108.6


def header_lamps():
    """(x, z) of every lamp of the header, row by row."""
    row = [1715.6, 1687.8, 1660.2, 1632.6]
    a = [(HX0 + HP * i, row[0]) for i in range(18)]
    b = [(HX0 + 23.9 * i, row[1]) for i in range(5)] + [(26.5 + 26.4 * i, row[1]) for i in range(4)]
    c = [(-84.6 + 23.9 * i, row[2]) for i in range(4)] + [(HX0 + HP * i, row[2]) for i in range(12, 18)]
    d = (
        [(-107.6 + 11.7 * i, row[3]) for i in range(5)]
        + [(-37.0 + 11.7 * i, row[3]) for i in range(3)]
        + [(11.0, row[3]), (35.5, row[3]), (76.5, row[3]), (103.8, row[3])]
    )
    return a, b, c, d


def header(k):
    """The lettering of the in-out half of the header."""
    ss = 2
    q = k * ss
    x0, x1, z0, z1 = lay.HEAD
    im = Image.new("RGB", (round((x1 - x0) * q), round((z1 - z0) * q)), rgb(HEADER))
    d = art.ImageDraw.Draw(im)
    a, b, c, e = header_lamps()
    X, Y = lambda x: x - x0, lambda z: z1 - z  # noqa: E731
    t = 3.2  # in photo O a letter is a quarter of the lamp pitch high
    small = {"gap": 0.17, "face": "BarlowSemi-Medium.ttf", "bold": 1}

    def under(pts, names, dz=8.6):
        for (x, z), s in zip(pts, names, strict=True):
            spaced(d, X(x), Y(z - dz), s, t, None, INK, q, **small)

    def over(s, u0, u1, z):
        bracket(d, X(u0), X(u1), Y(z + 7.2), [], q, 2.6)
        spaced(d, X((u0 + u1) / 2), Y(z + 11.2), s, t, None, INK, q, **small)

    over("TAPE READER", a[0][0] - 6, a[-1][0] + 6, a[0][1])
    under(a, [str(i) for i in range(18)])
    over("TAPE READER", b[0][0] - 6, b[4][0] + 6, b[0][1])
    over("MEMORY", b[5][0] - 6, b[8][0] + 6, b[0][1])
    under(b, ["BINARY", "NAC", "RC 1", "RC 2", "CLUTCH", "READ", "STROBE", "INHIBIT", "WRITE"])
    over("TYPEWRITER", c[0][0] - 6, c[-1][0] + 6, c[0][1])
    under(c, ["STATUS", "BLACK", "TYO", "NAC", "12", "13", "14", "15", "16", "17"])
    over("TAPE PUNCH", e[0][0] - 6, e[9][0] + 6, e[0][1])
    under(e[8:], ["ON", "NAC", "DEFER 2", "OV 2"])
    return im.resize((round((x1 - x0) * k), round((z1 - z0) * k)), Image.LANCZOS)


def dec_plate(w, h, k):
    """Silver plate: `digital` in seven black boxes, EQUIPMENT / CORPORATION beside it."""
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(h * q)), (186, 187, 184))
    d = art.ImageDraw.Draw(im)
    bw = 0.415 * w / 7
    f = font("BarlowSemi-Medium.ttf", h * 0.8 * q)
    for i, c in enumerate("digital"):
        x = 0.03 * w + bw * i
        d.rectangle((x * q, 0.09 * h * q, (x + bw * 0.9) * q, 0.91 * h * q), fill=(12, 12, 13))
        d.text(((x + bw * 0.44) * q, 0.62 * h * q), c, font=f, fill=(228, 229, 226), anchor="ms")
    for s, y in (("EQUIPMENT", 0.33), ("CORPORATION", 0.68)):
        spaced(d, 0.475 * w, y * h, s, 0.21 * h, 0.485 * w, (40, 41, 44), q, "l", "Barlow-Medium.ttf")
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def scale(w, h, k):
    """Scale on the front of the typewriter's carriage where it stands clear of the shell: a tick a character, a figure every five."""
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(h * q)), (20, 20, 21))
    d = art.ImageDraw.Draw(im)
    for i in range(38):
        x, five = 2 + 2.54 * i, i % 5 == 1
        d.line((x * q, 2 * q, x * q, (5.4 if five else 3.6) * q), fill=INK, width=round(0.35 * q))
        if five:
            spaced(d, x, 8.2, str(104 + i), 2.2, None, INK, q)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def soroban(w, h, k):
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(h * q)), (20, 20, 22))
    d = art.ImageDraw.Draw(im)
    f = font("EBGaramond-Italic.ttf", 0.5 * h * q)
    d.text((0.1 * w * q, 0.52 * h * q), "Soroban", font=f, fill=INK, anchor="ls")
    for i in range(4):  # the abacus
        x = (0.52 + 0.11 * i) * w * q
        d.line((x, 0.08 * h * q, x, 0.55 * h * q), fill=INK, width=max(1, round(0.12 * q)))
    d.line((0.45 * w * q, 0.24 * h * q, 0.92 * w * q, 0.24 * h * q), fill=INK, width=max(1, round(0.12 * q)))
    spaced(d, w / 2, 0.70 * h, "ENGINEERING, INC.", 0.1 * h, 0.75 * w, INK, q)
    spaced(d, w / 2, 0.87 * h, "MELBOURNE, FLORIDA", 0.1 * h, 0.85 * w, INK, q)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def display_window(w, h, k):
    """The indicator window in the left cabinet panel of the display table."""
    q = k * 2
    im = Image.new("RGB", (round(w * q), round(h * q)), (30, 44, 56))
    d = art.ImageDraw.Draw(im)
    for x0, n, y, s in (
        (14, 10, 0.24, "HORIZONTAL"),
        (14, 10, 0.62, "VERTICAL"),
        (112, 1, 0.24, "PEN"),
        (106, 3, 0.62, "INTENSITY"),
    ):
        bracket(d, x0, x0 + 8 * n, y * h, [], q, 1.8)
        spaced(d, x0 + 4 * n, y * h - 3.2, s, 1.6, None, INK, q)
        for i in range(n):
            x, y1 = x0 + 4 + 8 * i, y * h + 7
            d.ellipse(((x - 2.2) * q, (y1 - 2.2) * q, (x + 2.2) * q, (y1 + 2.2) * q), fill=(196, 192, 150))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def brushed(w, h, tone=(186, 184, 177), seed=3):
    import numpy as np

    rng = np.random.default_rng(seed)
    n = np.repeat(rng.normal(0, 1, (h, w // 24 + 1)), 24, axis=1)[:, :w] * 2.6 + rng.normal(0, 1, (h, w)) * 1.3
    return Image.fromarray(np.clip(np.array(tone)[None, None, :] + n[..., None], 0, 255).astype("uint8"))


def turned(n, tone=(196, 195, 190)):
    """The turned face of a knob: light fans out from the middle."""
    import numpy as np

    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    a = np.arctan2(y, x)
    r = np.hypot(x, y)
    v = 26 * np.cos(2 * (a - 0.9)) + 5 * np.cos(9 * a) + 3 * np.sin(r * 1.6)
    return Image.fromarray(np.clip(np.array(tone)[None, None, :] + v[..., None], 0, 255).astype("uint8"))


def sign(d, c, x, y, s, q, ink):
    """One character of a typewriter key, `s` mm high, its middle at (x, y) mm; the signs of logic are drawn as strokes."""
    h = s / 2
    strokes = {
        "or": [[(-h, -h), (0, h), (h, -h)]], "and": [[(-h, h), (0, -h), (h, h)]], "<": [[(h, -h), (-h, 0), (h, h)]], ">": [[(-h, -h), (h, 0), (-h, h)]],
        "up": [[(0, h), (0, -h)], [(-h * 0.6, -h * 0.4), (0, -h), (h * 0.6, -h * 0.4)]], "right": [[(-h, 0), (h, 0)], [(h * 0.4, -h * 0.6), (h, 0), (h * 0.4, h * 0.6)]],
        "over": [[(-h, 0), (h, 0)]], "minus": [[(-h * 0.7, 0), (h * 0.7, 0)]], "bar": [[(0, -h), (0, h)]], "under": [[(-h, h * 0.7), (h, h * 0.7)]],
        "times": [[(-h * 0.7, -h * 0.7), (h * 0.7, h * 0.7)], [(-h * 0.7, h * 0.7), (h * 0.7, -h * 0.7)]], "dot": [[(-0.1, 0), (0.1, 0)]],
        "tilde": [[(-h, h * 0.2), (-h * 0.5, -h * 0.25), (0, 0), (h * 0.5, h * 0.25), (h, -h * 0.2)]], "sub": [[(-h, -h * 0.7), (h * 0.2, -h * 0.7), (h * 0.8, 0), (h * 0.2, h * 0.7), (-h, h * 0.7)]],
    }  # fmt: skip
    if c in strokes:
        for p in strokes[c]:
            d.line([((x + a) * q, (y + b) * q) for a, b in p], fill=ink, width=max(1, round(0.42 * q)), joint="curve")
    else:
        d.text((x * q, y * q), c, font=font("BarlowSemi-Medium.ttf", s * q / 0.7), fill=ink, anchor="mm")


def keycap(w, h, items, k, ink, ground):
    """Top of a typewriter key: ("L", letter), ("2", upper, lower), ("W", row, row ..) or ("S",) for a shift with its arrow."""
    q = k * 3
    im = Image.new("RGB", (round(w * q), round(h * q)), ground)
    d = art.ImageDraw.Draw(im)
    x, y = w / 2, h / 2
    if items[0] == "L":
        sign(d, items[1], x, y, 4.2, q, ink)
    elif items[0] == "2":
        sign(d, items[1], x, y - 2.5, 2.8, q, ink)
        sign(d, items[2], x, y + 2.3, 2.6, q, ink)
    else:  # ("S", way): the shift arrow points to -1 up or 1 down
        rows = ("SHIFT",) if items[0] == "S" else items[1:]
        for i, r in enumerate(rows):
            spaced(d, x, y + 2.5 * (i - (len(rows) - 1) / 2), r, 1.6, None, ink, q)
        if items[0] == "S":
            d.line((x * q, (y - 5) * q, x * q, (y - 1.8) * q), fill=ink, width=round(0.4 * q))
            d.line((x * q, (y + 1.8) * q, x * q, (y + 5) * q), fill=ink, width=round(0.4 * q))
            e = items[1]
            d.polygon([((x + a) * q, (y + b * e) * q) for a, b in ((-0.9, 3.7), (0.9, 3.7), (0, 5.4))], fill=ink)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def tape(i, k):
    """The front of the i-th folded tape in the holder, laid down with its top end to the left: the holes that drive it, its folds and what is
    written on it. The two at the ends are white leaders printed with an arrow and TOP."""
    q = k * 3
    white, name = i in (0, 7), lay.TAPES.get(i)
    long, wide = lay.TAPE
    ground = rgb(FLAT["pd_tape2" if white else "pd_tape"][0])
    im = Image.new("RGB", (round(long * q), round(wide * q)), ground)
    d = art.ImageDraw.Draw(im)
    hole = tuple(round(c * 0.42) for c in ground)
    for n in range(int(long / 2.54)):  # ten to the inch, off the middle: three tracks lie on one side of them and five on the other
        x, y = (n + 0.5) * 2.54, 9.9
        d.ellipse([c * q for c in (x - 0.58, y - 0.58, x + 0.58, y + 0.58)], fill=hole)
    fold = tuple(round(c * 0.86) for c in ground)
    d.rectangle((62 * q, 0, 62.5 * q, wide * q), fill=fold)
    ink = (44, 46, 58)
    if white:
        for x in (184,) if name else (70, 184):
            line = [(x, 12.7), (x + 6, 8.4), (x + 6, 10.9), (x + 17, 10.9), (x + 17, 14.5), (x + 6, 14.5), (x + 6, 17), (x, 12.7)]
            d.line([(a * q, b * q) for a, b in line], fill=ink, width=round(0.5 * q), joint="curve")
            spaced(d, x + 21, 12.7, "TOP", 5.0, None, ink, q, "l", "Barlow-Medium.ttf")
    if name:
        cap = min(12.0, 176 / pen.width(name))
        pen.write(im, name, 40 * q, 19.6 * q, cap * q, (38, 40, 62), 1.15 * q, i)
    return im.resize((round(long * k), round(wide * k)), Image.LANCZOS)


def artwork(a):
    from machines.pdp1 import typewriter as tw

    W, HH = 2048, 3072
    sheet = Image.new("RGB", (W, HH), (120, 120, 120))
    shine = Image.new("RGB", (W, HH), (255, 140, 0))
    out = {}

    def add(n, im, x, y, rough, metal):
        sheet.paste(im.resize((im.width + 4, im.height + 4)), (x - 2, y - 2))  # margin, so that no edge line shows from afar
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + im.width, y + im.height))
        e = 1.2  # a hair inside the picture, so that no neighbour shines in
        out[n] = ((x + e) / W, 1 - (y + im.height - e) / HH, (x + im.width - e) / W, 1 - (y + e) / HH)

    add("operator", operator(4.0), 4, 4, 0.42, 0.0)
    add("ledge", ledge(4.0), 4, 980, 0.42, 0.0)
    add("header", header(5.6), 4, 1222, 0.45, 0.0)
    add("plate", dec_plate(79, 15, 7.0), 1356, 1222, 0.85, 0.0)
    add("soroban", soroban(27, 16, 9.0), 1356, 1336, 0.3, 0.0)
    add("scale", scale(97, 12, 2.9), 1756, 1488, 0.6, 0.0)
    add("window", display_window(150, 62, 2.6), 1356, 1488, 0.25, 0.0)
    add("brushed", brushed(512, 256), 1356, 1660, 0.36, 0.62)
    add("turned", turned(128), 1612, 1336, 0.3, 0.8)
    for i in range(8):
        add(f"tape_{i}", tape(i, 4.2), 4 + 1012 * (i % 2), 2590 + 114 * (i // 2), 0.8, 0.0)
    # typewriter keys
    white = (225, 222, 212)
    ink_on = rgb(FLAT["pd_key"][0])
    keys, x, y, tall = [], 4, 1926, 0
    for k in tw.keys():
        w, h = k.w - tw.TOP[0], k.h - tw.TOP[1]
        if not k.items:
            keys.append(None)
            continue
        im = keycap(w, h, k.items, 7.0, white, ink_on)
        if x + im.width > 1980:
            x, y, tall = 4, y + tall + 4, 0
        add("k", im, x, y, 0.45, 0.0)
        keys.append(out.pop("k"))
        x, tall = x + im.width + 4, max(tall, im.height)
    flat = {}
    for i, (n, (c, rough, metal)) in enumerate(FLAT.items()):
        x, y = 4 + 36 * (i % 50), 2510 + 36 * (i // 50)
        add(n, Image.new("RGB", (32, 32), rgb(c)), x, y, rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    out["keys"] = [k or (*flat["pd_key"], *flat["pd_key"]) for k in keys]
    sheet.save(f"{a}/pdp1_print.png")
    shine.save(f"{a}/pdp1_shine.png")
    return out | {"flat": flat}
