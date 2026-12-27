"""Printed matter of the IBM 3033 Processor: plates, grilles, boards with their cards, regulators, supplies, connectors."""

import random

from machines import ibm7094_ink as ink

COVER = "#4283ba"  # the blue of the room, measured from an IBM 3350; IBM listed white, rose, blue, yellow, grey, brown and green covers, and its leaflet shows red ones
FLAT = {
    "blue": (COVER, 0.46, 0.0), "offwhite": ("#dcdad0", 0.5, 0.0), "charcoal": ("#232629", 0.55, 0.0), "liner": ("#8f928f", 0.7, 0.0), "joint": ("#101011", 0.8, 0.0),
    "frame": ("#33363a", 0.5, 0.1), "void": ("#0c0c0d", 0.9, 0.0), "rubber": ("#1b1b1c", 0.7, 0.0), "steel": ("#a9acac", 0.35, 0.6), "tin": ("#8c8b80", 0.4, 0.5),
    "plastic": ("#1c1c1e", 0.42, 0.0), "deep": ("#0b0b0c", 0.7, 0.0), "card": ("#4e3524", 0.55, 0.0), "module": ("#c2c5c5", 0.35, 0.4), "smallred": ("#7c2f22", 0.5, 0.0),
    "smallgreen": ("#2f6a55", 0.5, 0.0), "edge": ("#7d8a8c", 0.5, 0.0), "copper": ("#b0745a", 0.38, 0.5), "brass": ("#b79a55", 0.35, 0.6), "can": ("#b5b7b5", 0.3, 0.6),
    "board": ("#5a7a4c", 0.55, 0.0), "flatcable": ("#a9aba6", 0.55, 0.0), "flatdark": ("#85888a", 0.55, 0.0), "tie": ("#c8682c", 0.5, 0.0), "hose": ("#202224", 0.6, 0.0),
    "yellow": ("#cda32c", 0.5, 0.0), "resistor": ("#c9b257", 0.5, 0.0), "chassis": ("#9a9c96", 0.45, 0.3), "coil": ("#6c4327", 0.5, 0.1), "core": ("#4a4d50", 0.5, 0.2),
    "white": ("#dedcd2", 0.45, 0.0), "red": ("#a3302a", 0.45, 0.0), "wireblack": ("#17181a", 0.55, 0.0), "wirered": ("#8f2b26", 0.55, 0.0), "foam": ("#3b281e", 0.9, 0.0),
    "blower": ("#6d706f", 0.45, 0.3), "gold": ("#b79a55", 0.35, 0.6), "phenol": ("#5b3423", 0.55, 0.0),
}  # fmt: skip
LETTERS = "ABCDEFGHJKLM"


def plate(k):
    """The small square IBM plate: letters in the upper third, the lower part light. The photos cannot be read any further."""
    p = ink.Pic(56, 56, k, "#d9d8d0")
    f = ink.font("Besley.ttf", 17 * p.k / 0.7)
    w = f.getlength("IBM")
    big = ink.Image.new("L", (round(w * 1.05), round(17 * p.k * 1.5)), 0)
    ink.art.ImageDraw.Draw(big).text(
        (w * 0.025, big.height / 2),
        "IBM",
        font=f,
        fill=255,
        anchor="lm",
        stroke_width=round(p.k * 0.5),
        stroke_fill=255,
    )
    big = big.crop(big.getbbox()).resize((round(48 * p.k), round(18 * p.k)))
    d = ink.art.ImageDraw.Draw(big)
    for i in range(1, 8):  # the eight bars
        yy = big.height * i / 8
        d.rectangle((0, yy - 0.42 * p.k, big.width, yy + 0.42 * p.k), fill=0)
    p.im.paste(ink.rgb("#33363a"), (round(4 * p.k), round(5 * p.k)), big)
    return p.done()


def grid(k):
    """Black egg crate grid of the tops: a piece of 100 x 100 mm that repeats."""
    p = ink.Pic(100, 100, k, "#0a0a0b")
    for i in range(10):
        p.rect(i * 10, 0, i * 10 + 1.6, 100, "#3f4244")
        p.rect(0, i * 10, 100, i * 10 + 1.6, "#3f4244")
    return p.done()


def louvre(k):
    p = ink.Pic(100, 100, k, "#0c0c0d")
    for i in range(8):
        p.rect(0, i * 12.5, 100, i * 12.5 + 4, "#55585a")
    return p.done()


def cards(k, seed):
    """Twelve cards of one board on edge: black tops in two halves, a white letter between them."""
    rnd = random.Random(seed)
    p = ink.Pic(182, 186, k, "#09090a")
    for i in range(12):
        x = 1.6 + 15.2 * i
        if rnd.random() < 0.06:
            continue
        for a, b in ((4, 86), (100, 182)):
            p.rect(x, a, x + 11.4, b, "#232426")
            p.rect(x + 0.8, a + 1, x + 2, b - 1, "#3a3c3f")
        p.rect(x + 2, 86, x + 9, 100, "#18191a")
        p.rect(x + 11.6, 6, x + 13.2, 180, rnd.choice(("#5b3424", "#2d5c4c", "#6d6f6e")))
        p.rect(x + 2.6, 88, x + 8.8, 98, "#d6d4ca")
        p.text(x + 5.7, 93, LETTERS[i], 5, "#202022", face=ink.SANS)
    return p.done()


def cover(k, seed):
    """Tinned cover over the cards of a board, dull and stained."""
    from PIL import ImageFilter

    rnd = random.Random(seed)
    p = ink.Pic(186, 190, k, "#8e8d81")
    for _ in range(260):
        x, y, r = rnd.uniform(-10, 186), rnd.uniform(-10, 190), rnd.uniform(6, 34)
        g = rnd.uniform(-5, 5)
        c = tuple(int(v + g) for v in (142, 141, 129))
        p.d.ellipse([v * p.k for v in (x, y, x + r, y + r * 0.7)], fill=c)
    p.im = p.im.filter(ImageFilter.GaussianBlur(4 * p.k))
    p.d = ink.art.ImageDraw.Draw(p.im)
    for a in (0, 187.4):
        p.rect(0, a, 186, a + 2.6, "#5f5e55")
    return p.done()


def pins(k):
    """Pin side of a board with its yellow wires, drawn by a rule."""
    rnd = random.Random(3033)
    p = ink.Pic(186, 190, k, "#3f3425")
    for i in range(60):
        for j in range(62):
            p.rect(3 + 3.05 * i, 2 + 3.05 * j, 3.9 + 3.05 * i, 2.9 + 3.05 * j, "#a8935a")
    for _ in range(230):
        x, y = rnd.uniform(6, 180), rnd.uniform(6, 184)
        x1, y1 = (
            min(180, max(6, x + rnd.choice((-60, -30, -12, 12, 30, 60)))),
            min(184, max(6, y + rnd.choice((-50, -20, 20, 50)))),
        )
        c = ink.rgb(rnd.choice(("#d0a52e", "#d8b040", "#c4962a", "#c06a2a", "#d8d2bc")))
        p.d.line([(a * p.k, b * p.k) for a, b in ((x, y), (x, y1), (x1, y1))], fill=c, width=max(1, round(0.8 * p.k)))
    return p.done()


def fins(k):
    p = ink.Pic(120, 55, k, "#2a2c2d")
    for i in range(40):
        p.rect(i * 3, 3, i * 3 + 1.2, 52, "#9da0a0")
    p.rect(0, 0, 120, 3, "#8a8d8d")
    p.rect(0, 52, 120, 55, "#8a8d8d")
    return p.done()


def holes(k):
    """Perforated sheet of a power supply."""
    p = ink.Pic(100, 60, k, "#a4a69f")
    for j in range(10):
        for i in range(17):
            x, y = 3 + 6 * i + (3 if j % 2 else 0), 3 + 6 * j
            p.d.ellipse([v * p.k for v in (x - 2, y - 2, x + 2, y + 2)], fill=ink.rgb("#1a1b1c"))
    return p.done()


def regulator(k):
    """Edge of a regulator as it stands in its column: black rails, the copper cold plate between them."""
    p = ink.Pic(52, 190, k, "#1d1d1f")
    p.rect(20, 0, 34, 190, "#aa7058")
    p.rect(34, 6, 44, 184, "#50704a")
    for i in range(6):
        p.rect(8, 14 + 28 * i, 20, 32 + 28 * i, "#aeb1b0")
    p.rect(0, 0, 6, 190, "#2b2c2e")
    p.rect(46, 0, 52, 190, "#2b2c2e")
    return p.done()


def sockets(k):
    """Field of cable connectors: three wide, eight high, some in use."""
    rnd = random.Random(270)
    p = ink.Pic(120, 200, k, "#6a6c68")
    for r in range(8):
        for c in range(3):
            x, y = 4 + 39 * c, 3 + 24.6 * r
            p.rect(x, y, x + 34, y + 19, "#141415")
            for i in range(12):
                p.rect(x + 3 + 2.4 * i, y + 4, x + 4 + 2.4 * i, y + 15, "#a48d52")
            if rnd.random() < 0.6:
                p.rect(x + 2, y + 2, x + 32, y + 17, "#2a2b2d")
                p.rect(x + 5, y + 5, x + 22, y + 11, "#cfcdc3")
    return p.done()


def tag(text, w, h, cap, k=6, bg="#d9d7cc", fg="#1c1c1d"):
    p = ink.Pic(w, h, k, bg)
    p.text(w / 2, h / 2, text, cap, fg)
    return p.done()


def artwork(a):
    s = ink.Sheet("cpu_ibm3033", 2048, 2048, FLAT)
    s.feed()
    s.add("plate", plate(8), 0.3, 0.4)
    s.add("grid", grid(2.4), 0.55, 0.1)
    s.add("louvre", louvre(1.6), 0.5, 0.2)
    s.add("holes", holes(3), 0.45, 0.3)
    s.add("fins", fins(2.4), 0.4, 0.4)
    s.add("regulator", regulator(2.4), 0.45)
    s.feed()
    for i in range(3):
        s.add(f"cards{i}", cards(2.3, i + 1), 0.42)
    s.add("pins", pins(2.3), 0.55)
    s.feed()
    for i in range(2):
        s.add(f"cover{i}", cover(1.9, i), 0.4, 0.5)
    s.add("sockets", sockets(2.2), 0.5)
    s.feed()
    for i in range(1, 11):
        s.add(f"PS{i}", tag(f"PS{i}", 34, 13, 7.5), 0.5)
    for n in ("E1", "E2"):
        s.add(n, tag(n, 16, 10, 5.5, bg="#1d1e20", fg="#d8d6cc"), 0.5)
    for n in ("TR1", "TR2", "TR3", "J22", "J23", "J24", "J25"):
        s.add(n, tag(n, 26, 11, 6), 0.5)
    s.feed()
    for c in "KJHGFEDCBA":
        s.add(f"bus{c}", tag(c, 14, 14, 8), 0.5)
    for c in LETTERS:
        s.add(f"card{c}", tag(c, 7, 11, 5.4, 6), 0.5)
    s.feed()
    for c in "ABCD":
        for r in "12345":
            s.add(f"at{c}{r}", tag(c + r, 20, 14, 7, bg="#1b1b1c", fg="#e6e4da"), 0.5)
    return s.save(a)
