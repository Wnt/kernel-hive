"""Printed matter of the IBM 729 tape units: reels, hub, keys, type plate, legends, and the boards and panels behind the covers."""

import math
import random

from machines import ibm7094_ink as ink

try:
    from PIL import Image, ImageDraw
except ImportError:  # Blender's own Python, which only reads the tables
    Image = ImageDraw = None

FLAT = {
    "white": ("#d9d6c9", 0.42, 0.0), "side": ("#5b5853", 0.5, 0.05), "trim": ("#b3b4b1", 0.32, 0.6), "bar": ("#c6c7c4", 0.28, 0.6), "black": ("#161617", 0.4, 0.0),
    "void": ("#0b0b0c", 0.9, 0.0), "deck": ("#2b2927", 0.62, 0.0), "deck2": ("#1f1e1d", 0.6, 0.0), "blue": ("#2f62ab", 0.38, 0.0), "column": ("#99a196", 0.4, 0.0),
    "steel": ("#b9bab7", 0.25, 0.8), "cap_yellow": ("#c9c163", 0.4, 0.0), "cap_grey": ("#8f917e", 0.4, 0.0), "cap_red": ("#a3372c", 0.4, 0.0), "band": ("#b9b7a5", 0.4, 0.0),
    "clear": ("#8d9094", 0.25, 0.0), "reelwhite": ("#dcd8c8", 0.4, 0.0), "tape": ("#40291d", 0.35, 0.0), "tapeedge": ("#2e211b", 0.5, 0.0), "taperim": ("#38231a", 0.35, 0.0), "rubber": ("#1c1c1d", 0.7, 0.0),
    "frame": ("#a9a99f", 0.5, 0.2), "sheet": ("#b7b8b2", 0.45, 0.3), "motor": ("#2b2c2e", 0.45, 0.2), "belt": ("#19191a", 0.7, 0.0), "pulley": ("#9b9d9d", 0.3, 0.7),
    "can": ("#a4a7a8", 0.35, 0.5), "wire_y": ("#c8a02d", 0.6, 0.0), "wire_r": ("#9a2f28", 0.6, 0.0), "wire_b": ("#2a2b2d", 0.6, 0.0), "copper": ("#9a5f3a", 0.45, 0.5), "gate": ("#a8a99f", 0.5, 0.1),
}  # fmt: skip
KEYS = ("LOAD REWIND", "START", "CHANGE DENSITY", "UNLOAD", "RESET")
CAPS = {  # lamp: (words, column, half: -1 left, 0 whole, 1 right, colour)
    "selected": ("SELECT", 0, 0, "cap_yellow"), "ready": ("READY", 1, 0, "cap_grey"), "density_low": ("LOW DENSITY", 2, -1, "cap_red"), "density_high": ("HIGH DENSITY", 2, 1, "cap_grey"),
    "file_protect": ("FILE_PROTECT", 3, 0, "cap_red"), "tape_indicate": ("TAPE INDICATE", 4, -1, "cap_grey"), "fuse": ("FUSE", 4, 1, "cap_red"),
}  # fmt: skip


def circle(p, x, y, r, c, w=None):
    q = p.k
    box = [(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q]
    if w:
        p.d.ellipse(box, outline=ink.rgb(c), width=max(1, round(w * q)))
    else:
        p.d.ellipse(box, fill=ink.rgb(c))


def white_reel(k, turn):
    """Front flange of the machine reel: three windows near the hub."""
    p = ink.Pic(268, 268, k, "#dcd8c8")
    c = 134
    circle(p, c, c, 130, "#cfcbbb", 1.2)
    circle(p, c, c, 52, "#c3bfae", 1.0)
    for i in range(3):
        a = math.radians(turn + 120 * i)
        pts = []
        for r, w in ((58, 0.17), (84, 0.16)):
            pts += [(r, a - w), (r, a + w)][:: 1 if r < 70 else -1]
        p.d.polygon(
            [((c + r * math.cos(t)) * p.k, (c + r * math.sin(t)) * p.k) for r, t in pts], fill=ink.rgb("#24211f")
        )
        for w in (-0.24, 0.2):  # the two raised lines beside each window
            p.d.line(
                [
                    ((c + r * math.cos(a + w * 60 / r)) * p.k, (c + r * math.sin(a + w * 60 / r)) * p.k)
                    for r in (60, 122)
                ],
                fill=ink.rgb("#c6c2b2"),
                width=round(1.1 * p.k),
            )
    a = math.radians(turn + 62)
    circle(p, c + 88 * math.cos(a), c + 88 * math.sin(a), 11, "#2c6a9c")  # the library's sticker
    circle(p, c + 88 * math.cos(a), c + 88 * math.sin(a), 7.5, "#dfe6ea", 0.6)
    return p.done()


def clear_reel(k):
    """File reel of clear plastic: the wound tape shows through it."""
    p = ink.Pic(268, 268, k, "#8d9094")
    c = 134
    circle(p, c, c, 131, "#a7abae", 3)
    circle(p, c, c, 112, "#2b2422")
    rnd = random.Random(729)
    for _ in range(26):
        r = rnd.uniform(62, 111)
        circle(p, c, c, r, rnd.choice(("#332a27", "#251f1d", "#3a302b")), 0.6)
    circle(p, c, c, 60, "#a9adb0")
    circle(p, c, c, 60, "#d2d5d6", 1.4)
    for i in range(12):
        a = math.radians(30 * i)
        circle(p, c + 55 * math.cos(a), c + 55 * math.sin(a), 1.7, "#5c5f61")
    p.rect(c + 80, c - 13, c + 116, c + 13, "#e4e0d2")  # the paper label on the flange, its words our own
    p.rect(c + 80, c - 13, c + 116, c - 8, "#9c3a34")
    for i, w in enumerate((28, 22, 25)):
        p.rect(c + 84, c - 4 + 5 * i, c + 84 + w, c - 2.8 + 5 * i, "#5a5752")
    return p.done()


def hub(k):
    p = ink.Pic(100, 100, k, "#b3b4b1")
    circle(p, 50, 50, 48, "#8e908e", 1)
    q = p.k
    for s, c in ((24, "#4c4d4c"), (22.6, "#c3c4c1")):
        p.d.polygon(
            [
                (
                    (50 + s * math.sqrt(2) * math.cos(math.radians(a))) * q,
                    (50 + s * math.sqrt(2) * math.sin(math.radians(a))) * q,
                )
                for a in (58, 148, 238, 328)
            ],
            fill=ink.rgb(c),
        )
    return p.done()


def key(k, word):
    p = ink.Pic(50, 20, k, "#e4e1d5")
    p.text(25, 4.8, word, 3.1, "#17171a")
    for i in range(6):
        p.rect(0, 9.5 + 1.7 * i, 50, 10.1 + 1.7 * i, "#a9a69a")
    return p.done()


def cards(k, w, h, rows, n, seed):
    """Cards in their sockets, on edge; no particular type."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, "#1e1c1a")
    dy, dx = (h - 8) / rows, (w - 8) / n
    for r in range(rows):
        for c in range(n):
            x, y = 4 + dx * c, 4 + dy * r
            p.rect(x, y + dy * 0.9, x + dx, y + dy * 0.95, "#6b6a64")
            if rnd.random() < 0.08:
                continue
            p.rect(x + dx * 0.1, y, x + dx * 0.3, y + dy * 0.86, rnd.choice(("#9a7743", "#8a6838", "#a5834e")))
            p.rect(x + dx * 0.05, y + 1, x + dx * 0.55, y + 5, "#c9b98d")
            for i in range(6):
                yy = y + dy * (0.14 + 0.115 * i)
                p.rect(
                    x + dx * 0.3,
                    yy,
                    x + dx * rnd.uniform(0.5, 0.85),
                    yy + dy * 0.07,
                    rnd.choice(("#b6b8b8", "#7d4f31", "#2a2a2c", "#8e9396")),
                )
    return p.done()


def plate(k, w, h, seed, knobs, ground="#b9bab4"):
    """Service panel with switches and jacks, unlettered: its words cannot be read in the manual's photo."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, ground)
    for i in range(knobs):
        x, y = 14 + (w - 28) * ((i % 4) / 3), 14 + (h - 28) * (i // 4) / max(1, (knobs - 1) // 4)
        r = rnd.choice((4, 5, 6.5))
        circle(p, x, y, r + 1.4, "#77776f")
        circle(p, x, y, r, rnd.choice(("#1d1d1f", "#1d1d1f", "#8c2a22")))
    return p.done()


def terminals(k):
    """Terminal board of a power supply with its wires."""
    rnd = random.Random(12)
    p = ink.Pic(150, 200, k, "#b9bbb6")
    p.rect(20, 30, 70, 170, "#35302a")
    for i in range(10):
        y = 38 + 13.4 * i
        circle(p, 32, y, 3.4, "#c9cac4")
        circle(p, 58, y, 3.4, "#c9cac4")
        c = ink.rgb(rnd.choice(("#c8a02d", "#9a2f28", "#26272a", "#3a5688", "#4a7a4a")))
        p.d.line(
            [(58 * p.k, y * p.k), (84 * p.k, (y + 5) * p.k), (100 * p.k, (190 - 8 * i) * p.k), (104 * p.k, 200 * p.k)],
            fill=c,
            width=round(2.2 * p.k),
            joint="curve",
        )
    circle(p, 125, 28, 9, "#2a2a2c")
    circle(p, 125, 28, 5, "#77776f")
    for x, y in ((8, 8), (142, 8), (8, 192), (142, 192)):
        circle(p, x, y, 3, "#85867f")
    return p.done()


def words(a):
    """Legends that lie clear over the lit caps, and the address figures."""
    W, H, k = 2048, 512, 9
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    out, x, y = {}, 4, 4
    for n, w, h in [*((c, 24 if CAPS[c][2] else 50, 20) for c in CAPS), *((i, 40, 40) for i in "123")]:
        pw, ph = w * k, h * k
        if x + pw + 4 > W:
            x, y = 4, y + 20 * k + 6
        c = (30, 28, 26)
        im.paste((*c, 0), (x, y, x + pw, y + ph))
        if n in CAPS:
            lines = [t.replace("_", " ") for t in CAPS[n][0].split()]
            for i, t in enumerate(lines):
                d.text(
                    (x + pw / 2, y + ph / 2 + (i - (len(lines) - 1) / 2) * 4.2 * k),
                    t,
                    font=ink.font(ink.SANS, (2.6 if w > 30 else 2.1) * k / 0.7),
                    fill=(*c, 255),
                    anchor="mm",
                )
        else:
            d.text((x + pw / 2, y + ph / 2), n, font=ink.font("Besley.ttf", 27 * k / 0.7), fill=(*c, 255), anchor="mm")
        out[n] = [[x / W, 1 - (y + ph) / H, (x + pw) / W, 1 - y / H], [w, h]]
        x += pw + 4
    im.save(f"{a}/tape_ibm7094_legend.png")
    Image.new("RGBA", (16, 16), (34, 38, 38, 46)).save(f"{a}/tape_ibm7094_glass.png")
    return out


def artwork(a):
    s = ink.Sheet("tape_ibm7094", 2048, 2048, FLAT)
    s.feed()
    s.add("reel_white", white_reel(2.3, 20), 0.4)
    s.add("reel_clear", clear_reel(2.3), 0.22)
    s.add("hub", hub(4), 0.32, 0.6)
    s.add("terminals", terminals(1.7), 0.5)
    s.add("badge", ink.badge("729 II", "MAGNETIC TAPE UNIT", 78, 21, 8), 0.4)
    for i, w in enumerate(KEYS):
        s.add(f"key_{i}", key(7, w), 0.45)
    s.add("preamp", cards(1.6, 170, 420, 6, 9, 5), 0.6)
    s.add("logic", cards(1.6, 420, 420, 6, 28, 6), 0.6)
    s.add("ce", plate(2.6, 116, 130, 3, 16), 0.45)
    s.add("clutch", plate(2.6, 100, 160, 4, 16, "#3a3a3a"), 0.5)
    s.add("breakers", plate(2, 180, 150, 5, 12, "#c4c5bf"), 0.45)
    return s.save(a) | {"legend": words(a)}
