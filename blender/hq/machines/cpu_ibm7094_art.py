"""Printed matter of the frames of the IBM 7094: type plates, cap legends, wiring side and card side of the logic gates."""

import random

from machines import ibm7094_ink as ink
from machines.ibm7094_art import legends

FLAT = {
    "blue": ("#41659a", 0.42, 0.0), "blue2": ("#3a5a8b", 0.45, 0.0), "strip": ("#73746f", 0.5, 0.0), "dark": ("#3b3c3f", 0.55, 0.0), "side": ("#4b4c4f", 0.55, 0.0),
    "trim": ("#a9aaa6", 0.38, 0.5), "mesh": ("#5b5c5c", 0.5, 0.4), "void": ("#0c0c0d", 0.9, 0.0), "black": ("#161617", 0.5, 0.0), "capframe": ("#dedcd2", 0.35, 0.0),
    "capblack": ("#1d1e20", 0.35, 0.0), "capgreen": ("#15453b", 0.35, 0.0), "capcream": ("#bdb998", 0.4, 0.0), "capred": ("#a02a2e", 0.38, 0.0),
    "gate": ("#a8a99f", 0.5, 0.1), "frame": ("#8f918e", 0.5, 0.2), "steel": ("#b4b5b2", 0.3, 0.7), "rubber": ("#1c1c1d", 0.7, 0.0), "yellow": ("#c99a22", 0.6, 0.0),
    "card": ("#8a6a3c", 0.6, 0.0), "cardtop": ("#c9b98d", 0.5, 0.0), "can": ("#a3a6a8", 0.35, 0.6), "transistor": ("#b9bbbb", 0.3, 0.7), "resistor": ("#7d4f31", 0.6, 0.0),
    "gold": ("#b79a55", 0.4, 0.5), "coil": ("#6c4327", 0.5, 0.2), "cable": ("#2a2b2d", 0.6, 0.0), "cable2": ("#5a5c60", 0.6, 0.0), "shoe": ("#c8c3b0", 0.5, 0.0),
    "wirered": ("#9a2f28", 0.6, 0.0), "wireblue": ("#33507c", 0.6, 0.0), "blower": ("#6d706f", 0.45, 0.3),
}  # fmt: skip
WIRES = ("#c89b2a", "#d0a63a", "#b98a20", "#b0702c", "#8d3a2c", "#3a5688", "#d6cfb8", "#25262a")
PANEL = (392, 686)  # one panel of a gate: ten rows of 28 card sockets


def sockets(p, cells):
    """Backs of the card sockets: ten rows of 28, sixteen pins each."""
    w, h = PANEL
    for r in range(10):
        y = 14 + r * 66
        p.rect(8, y, w - 8, y + 56, "#2b2320")
        for c in range(28):
            x = 11 + c * 13.3
            cells(p, r, c, x, y)


def wiring(k):
    """Pin side of a gate panel with its wrapped wires; the run of the wires is drawn at random."""
    rnd = random.Random(7110)
    w, h = PANEL
    p = ink.Pic(w, h, k, "#3a3531")

    def pins(p, r, c, x, y):
        for i in range(16):
            p.rect(x + 3.4 + 3 * (i % 2), y + 3 + 3.2 * i, x + 4.8 + 3 * (i % 2), y + 4.6 + 3.2 * i, "#b8a46a")

    sockets(p, pins)
    q = p.k
    for _ in range(1500):
        r, c = rnd.randrange(10), rnd.randrange(28)
        x0, y0 = 15 + c * 13.3, 14 + r * 66 + rnd.uniform(3, 52)
        c1, r1 = (
            min(27, max(0, c + rnd.choice((-9, -5, -3, -2, -1, 1, 2, 3, 6, 12)))),
            min(9, max(0, r + rnd.choice((0, 0, 0, 0, 1, -1, 2)))),
        )
        x1, y1 = 15 + c1 * 13.3, 14 + r1 * 66 + rnd.uniform(3, 52)
        ink_ = ink.rgb(rnd.choice(WIRES[:5] if rnd.random() < 0.8 else WIRES))
        ym = y0 + rnd.uniform(-4, 4) if r1 == r else 14 + max(r, r1) * 66 - rnd.uniform(1, 9)
        p.d.line(
            [(a * q, b * q) for a, b in ((x0, y0), (x0 + (4 if x1 > x0 else -4), ym), (x1, ym), (x1, y1))],
            fill=ink_,
            width=max(1, round(0.8 * q)),
            joint="curve",
        )
    return p.done()


def cards(k):
    """Card side of a gate panel: upright cards in their sockets, seen on their edges."""
    rnd = random.Random(7606)
    w, h = PANEL
    p = ink.Pic(w, h, k, "#1f1d1b")
    tones = ("#9a7743", "#8a6838", "#a5834e", "#7b5c34")

    def edge(p, r, c, x, y):
        if rnd.random() < 0.05:
            return
        t = rnd.choice(tones)
        p.rect(x + 1, y, x + 3, y + 56, t)
        p.rect(x + 0.4, y + 1, x + 6.4, y + 5, "#c9b98d")
        for i in range(6):
            tone = rnd.choice(("#b6b8b8", "#b6b8b8", "#7d4f31", "#2a2a2c", "#8e9396", "#a8622f"))
            yy = y + 8 + 7.8 * i
            p.rect(x + 3, yy, x + rnd.choice((6.5, 8, 9.5)), yy + rnd.choice((3, 4.5, 6)), tone)

    sockets(p, edge)
    return p.done()


def mesh(k):
    """Expanded metal of the kick plates."""
    p = ink.Pic(120, 60, k, "#1b1b1c")
    q = p.k
    for i in range(-10, 40):
        for s in (1, -1):
            a = i * 6
            p.d.line((a * q, 0, (a + s * 90) * q, 60 * q), fill=(112, 113, 112), width=round(1.5 * q))
    return p.done()


LEGENDS = {"power": ("POWER", 1)}


def tailgate(k):
    """Part of the rear connector field: ten rows of cable sockets."""
    rnd = random.Random(29)
    p = ink.Pic(300, 300, k, "#6d6e6b")
    for r in range(10):
        for c in range(6):
            x, y = 8 + 48.5 * c, 6 + 29.6 * r
            p.rect(x, y, x + 42, y + 24, "#201d1b")
            if rnd.random() < 0.55:
                p.rect(x + 3, y + 3, x + 39, y + 21, "#bdb7a2")
                p.rect(x + 14, y + 7, x + 28, y + 17, "#2c2d2f")
            else:
                for i in range(10):
                    p.rect(x + 4 + 3.6 * i, y + 5, x + 5.4 + 3.6 * i, y + 19, "#ad9a62")
    return p.done()


def artwork(a):
    s = ink.Sheet("cpu_ibm7094", 2048, 2048, FLAT)
    s.feed()
    s.add("wiring", wiring(2.1), 0.6)
    s.add("cards", cards(2.1), 0.6)
    s.add("mesh", mesh(2.4), 0.5, 0.2)
    s.add("badge_7606", ink.badge("7606", "MULTIPLEXOR"), 0.4)
    s.add("badge_7110", ink.badge("7110", "INSTRUCTION PROCESSING UNIT"), 0.4)
    for n in ("01", "03"):
        p = ink.Pic(40, 6, 6, "#1b1b1d")
        p.text(20, 3, f"FRAME {n}", 3.2, "#c9c9c2", width=28)
        s.add(f"frame_{n}", p.done(), 0.4)
    s.add("tailgate", tailgate(1.8), 0.6)
    return s.save(a) | {"legend": legends(a, "cpu_ibm7094", LEGENDS, 256, 256)}
