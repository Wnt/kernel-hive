"""Printed faces inside the IBM 3036: logic boards from both sides, cards, supplies, labels. Card and board patterns are drawn by a rule;
the boards and cards are drawn as on the IBM 3350 of the same years, because no photo of the inside of a 3036 was found."""

import random

from machines import dasd_ibm3350_inart as board
from machines import ibm7094_ink as ink
from machines import ibm7094_inprint as pr

BW, BH = 366.0, 214.0  # one board
FLAT = {
    **pr.FLAT, "pcb": ("#56664f", 0.5, 0.0), "zinc": ("#b3b4ad", 0.42, 0.4), "foil": ("#cfcfc8", 0.5, 0.0), "bell": ("#1c1d1f", 0.35, 0.1), "glassneck": ("#9fa9a6", 0.12, 0.0),
    "offwhite": ("#dcdad0", 0.55, 0.0), "braid": ("#b9a888", 0.6, 0.3), "bezelcoat": ("#212224", 0.38, 0.0),
}  # fmt: skip


def sockets(k):
    """Card side of a board: twenty columns with letters, two cards high."""
    p = ink.Pic(BW, BH, k, "#3c4a3f")
    dx = (BW - 24) / 20
    for i, c in enumerate(board.COLS):
        x = 12 + dx * i
        p.text(x + dx / 2, 5, c, 3.2, "#d9dad0")
        for y in (12, 60, 112, 160):
            p.rect(x + 3, y, x + dx - 3, y + 44, "#141516")
            for q in range(10):
                p.rect(x + 4.6, y + 2 + 4.2 * q, x + 6.4, y + 4 + 4.2 * q, "#b09a55")
                p.rect(x + dx - 6.4, y + 2 + 4.2 * q, x + dx - 4.6, y + 4 + 4.2 * q, "#b09a55")
    return p.done()


def components(k, w, h, seed, ground="#5f6b4c"):
    """Analog card: resistors, small capacitors and tracks."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, ground)
    for _ in range(int(w * h / 420)):
        x, y = rnd.uniform(6, w - 40), rnd.uniform(6, h - 10)
        pr.line(
            p, [(x, y), (x + rnd.uniform(10, 34), y), (x + rnd.uniform(16, 36), y + rnd.uniform(-8, 8))], 1.1, "#8c9a70"
        )
    for _ in range(int(w * h / 300)):
        x, y = rnd.uniform(5, w - 14), rnd.uniform(5, h - 8)
        c = rnd.choice(("#b98a5a", "#7c4a2c", "#8d8f8c", "#a7552e", "#2a2b2d"))
        p.rect(x, y, x + 9, y + 3, c)
        p.rect(x + 2, y, x + 2.8, y + 3, "#d8c04a")
    return p.done()


def label(k, w, h, lines, ground="#d6d4c8", fg="#1b1c1e", cap=3.2):
    p = ink.Pic(w, h, k, ground)
    for i, s in enumerate(lines):
        p.text(w / 2, h * (i + 0.5) / len(lines), s, cap, fg)
    return p.done()


def warning(k):
    """The red label of the high voltage parts. The catalogue lists it without its wording, so there are only lines."""
    p = ink.Pic(90, 26, k, "#c43a24")
    for x0, x1, y, h in ((8, 46, 4, 5), (8, 82, 13, 3), (8, 70, 19, 3)):
        p.rect(x0, y, x1, y + h, "#f0ede2")
    return p.done()


def disk(k=3.0):
    """8 inch diskette in its jacket, without any words of ours."""
    p = ink.Pic(203, 203, k, "#1c1c1e")
    pr.dot(p, 101.5, 101.5, 28, "#33302c")
    pr.dot(p, 101.5, 101.5, 19, "#8f8f8a")
    p.rect(95, 137, 108, 194, "#4a2c1c")
    pr.dot(p, 78, 78, 3.2, "#4a2c1c")
    p.rect(8, 8, 92, 40, "#e3e0d2")
    for i in range(3):
        p.rect(12, 16 + 7 * i, 88, 16.5 + 7 * i, "#9db1c4")
    return p.done()


def sheet(a):
    s = ink.Sheet("desk_ibm3036_in", 2048, 1536, FLAT)
    s.feed()
    s.add("wires", pr.wrapped(2.3, BW, BH, 20, 4, 3036, 460), 0.6)
    s.add("sockets", sockets(2.3), 0.6)
    s.feed()
    for i, seed in enumerate((36, 12, 77)):
        s.add(f"card_{i}", board.card(2.35, seed), 0.5, 0.1)
    s.add("analog", components(2.0, 270, 250, 7), 0.55)
    s.add("driver", components(2.2, 200, 120, 9, "#8a7440"), 0.55)
    s.feed()
    s.add("diskette", disk(2.0), 0.5)
    s.add("holes", pr.holes(2.0, 160, 80), 0.5, 0.2)
    s.add("fins", pr.stripes(2.4, 60, 40, 14, "#4a4b4d", "#121213", "x"), 0.5, 0.2)
    s.add("lams", pr.stripes(2.4, 40, 60, 20), 0.45, 0.4)
    s.add("winding", pr.stripes(2.4, 60, 60, 24, "#a2623a", "#6d3f24"), 0.45, 0.3)
    s.add("plate", pr.plate(3, 40, 30), 0.4)
    s.add("cans", _cans(2.4), 0.45, 0.2)
    for t in ("A", "B", "C"):
        s.add(f"name_{t}", label(3, 46, 9, (f"GATE {t}",)), 0.5)
    s.feed()
    s.add("volts", warning(3), 0.5)
    for i in range(4):
        s.add(f"t{i}", label(3, 24, 9, (f"T-0{i + 1}",)), 0.5)
    return {"in": s.save(a)}


def _cans(k):
    """Top of a row of large capacitors with their screws."""
    p = ink.Pic(100, 50, k, "#2b2c2e")
    for i in range(2):
        pr.dot(p, 25 + 50 * i, 25, 22, "#a9abaa")
        pr.dot(p, 25 + 50 * i, 25, 20, "#2a1d17")
        for s in (-8, 8):
            pr.dot(p, 25 + 50 * i + s, 25, 4, "#c9a95c")
    return p.done()
