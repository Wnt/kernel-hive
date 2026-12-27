"""Printed faces inside the IBM 3350: MST/SLT boards from both sides, cards, CE panels, sequence panel, tailgate.

Words and layout of the CE panel: LOC 6 of the maintenance manual. Names of the cards: LOC 2. Wire runs and parts are drawn by a rule."""

import random

from machines import ibm7094_ink as ink
from machines import ibm7094_inprint as pr

BOARD = (420, 290)
COLS = "ABCDEFGHJKLMNPQRSTUV"
DARK = "#1b1c1e"


def ce_panel(k):
    """CE panel of the A2, LOC 6."""
    p = ink.Pic(130, 222, k, "#d6d4c8")
    p.rect(0, 0, 130, 1, DARK)

    def row(y, title):
        p.text(8, y, title, 3, DARK, anchor="l")
        for g in (0, 1):
            x = 7 + 60 * g
            p.rect(x, y + 4, x + 56, y + 20, DARK)
            p.rect(x + 0.7, y + 4.7, x + 55.3, y + 19.3, "#d6d4c8")
            for i in range(4):
                p.text(x + 8 + 13.3 * i, y + 8, str(4 * g + i), 2.6, DARK)
                pr.dot(p, x + 8 + 13.3 * i, y + 14.6, 3, DARK)
                pr.dot(p, x + 8 + 13.3 * i, y + 14.6, 2.2, "#6d2a26")

    row(7, "Program Control")
    row(33, "Data")
    p.text(8, 60, "Data Entry", 3, DARK, anchor="l")
    p.text(50, 58, "CE Dr", 2.2, DARK)
    p.text(50, 61.5, "Selected", 2.2, DARK)
    p.text(92, 60, "Execute Request", 2.2, DARK)
    pr.dot(p, 66, 64, 3, DARK)
    pr.dot(p, 66, 64, 2.2, "#6d2a26")
    import math

    for cx in (34, 96):
        pr.dot(p, cx, 90, 23, DARK)
        pr.dot(p, cx, 90, 22.3, "#d6d4c8")
        for i, c in enumerate("0123456789ABCDEF"):
            t = math.tau * i / 16
            p.text(cx + 18.5 * math.sin(t), 90 - 18.5 * math.cos(t), c, 2.6, DARK)
        pr.dot(p, cx, 90, 12, "#2a2b2d")
    p.text(65, 115, "Execute", 3, DARK)
    p.text(8, 138, "Power Mode", 3, DARK, anchor="l")
    p.text(15, 145, "Remote", 2.4, DARK)
    p.text(56, 150, "Local", 2.4, DARK)
    pr.dot(p, 36, 164, 17, DARK)
    pr.dot(p, 36, 164, 16.2, "#d6d4c8")
    pr.dot(p, 36, 164, 10, "#2a2b2d")
    p.text(98, 142, "Interface", 3, DARK)
    p.text(98, 147, "Select", 3, DARK)
    p.text(86, 155, "B", 2.6, DARK)
    p.text(110, 155, "A", 2.6, DARK)
    p.text(8, 191, "Parity Check", 3, DARK, anchor="l")
    p.rect(7, 195, 123, 211, DARK)
    p.rect(7.7, 195.7, 122.3, 210.3, "#d6d4c8")
    for x, a, b in ((36, "CTL-I", "Tag Bus"), (64, "CTL-I", "Bus Out"), (93, "DEV-I", "Bus In")):
        pr.dot(p, x, 203, 3, DARK)
        pr.dot(p, x, 203, 2.2, "#6d2a26")
        p.text(x + 5, 201, a, 2, DARK, anchor="l")
        p.text(x + 5, 205, b, 2, DARK, anchor="l")
    return p.done()


def ce_mode(k):
    p = ink.Pic(130, 58, k, "#d6d4c8")
    for x, a, b, on, off in ((42, "CE", "Mode", "", "Off"), (90, "Service", "Bypass", "On", "Off")):
        p.text(x, 8, a, 2.8, DARK)
        p.text(x, 13, b, 2.8, DARK)
        p.text(x + (17 if on else 0), 19 if on else 48, on or off, 2.6, DARK)
        if on:
            p.text(x + 17, 43, off, 2.6, DARK)
        p.rect(x - 11, 20, x + 11, 42, DARK)
        p.rect(x - 10.4, 20.6, x + 10.4, 41.4, "#c4c2b6")
    p.text(26, 31, "B", 2.8, DARK)
    p.text(58, 31, "A", 2.8, DARK)
    return p.done()


def card_side(k, w, h, seed):
    """Board with its card sockets, columns A to V, as in LOC 2; row letters along the top."""
    p = ink.Pic(w, h, k, "#3c4a3f")
    dx = (w - 24) / 20
    for i, c in enumerate(COLS):
        x = 12 + dx * i
        p.text(x + dx / 2, 5, c, 3.2, "#d9dad0")
        for r in range(4):
            y = 40 + (h - 60) / 4 * r
            p.rect(x + 3, y, x + dx - 3, y + (h - 60) / 4 - 5, "#141516")
            for q in range(12):
                p.rect(x + 5, y + 3 + 4.4 * q, x + 7, y + 5 + 4.4 * q, "#b09a55")
                p.rect(x + dx - 7, y + 3 + 4.4 * q, x + dx - 5, y + 5 + 4.4 * q, "#b09a55")
    return p.done()


def card(k, seed):
    """Two-high logic card: grey-green board with aluminium module cans."""
    rnd = random.Random(seed)
    p = ink.Pic(82, 118, k, "#56664f")
    for i in range(30):
        y = rnd.uniform(6, 112)
        x = rnd.uniform(4, 40)
        pr.line(
            p, [(x, y), (x + rnd.uniform(8, 36), y), (x + rnd.uniform(20, 38), y + rnd.uniform(-9, 9))], 0.5, "#7f8d6e"
        )
    for r in range(7):
        for c in range(5):
            if rnd.random() < 0.86:
                x, y = 8 + 14.2 * c, 6 + 15.4 * r
                p.rect(x, y, x + 11.5, y + 11.5, "#8f9190")
                p.rect(x + 0.7, y + 0.7, x + 10.4, y + 10.4, "#b9bbb9")
            else:
                x, y = 8 + 14.2 * c, 9 + 15.4 * r
                p.rect(x, y, x + 9, y + 4, rnd.choice(("#8a5030", "#22324f", "#b98a5a")))
    p.rect(0, 0, 3, 118, "#c3b06a")
    return p.done()


def sequence(k):
    """Relay board of the sequence panel."""
    rnd = random.Random(4)
    p = ink.Pic(230, 290, k, "#9a7a3c")
    for _ in range(46):
        x, y = rnd.uniform(8, 200), rnd.uniform(8, 280)
        q = rnd.choice(((30, 0), (0, 30), (16, 16)))
        pr.line(p, [(x, y), (x + q[0], y + q[1])], 1.2, "#b99a58")
    for r in range(4):
        for c in range(5):
            x, y = 14 + 42 * c, 18 + 52 * r
            p.rect(x, y, x + 30, y + 34, "#26272a")
            p.rect(x + 1.5, y + 1.5, x + 28.5, y + 32.5, "#8d9294")
            p.rect(x + 5, y + 6, x + 25, y + 12, "#c9cac6")
    for i in range(24):
        x = 12 + 9 * i
        c = rnd.choice(("#8a5030", "#b98a5a", "#3b3b3d"))
        p.rect(x, 232, x + 4, 246, c)
        pr.dot(p, x + 2, 262, 1.8, "#c8c9c2")
    for i, s in enumerate(("#6d2a26",) * 6):
        pr.dot(p, 30 + 30 * i, 278, 2.6, s)
    return p.done()


def tailgate(k):
    """Tailgate of the control module: rows for the channel cables."""
    p = ink.Pic(150, 230, k, "#c3c4be")
    for i, s in enumerate(("TAG IN", "BUS IN", "TAG OUT", "BUS OUT")):
        p.text(24, 22 + 46 * i, s, 3.2, DARK)
    p.text(24, 214, "EPO", 3.2, DARK)
    return p.done()


def names(k, text, w=30, h=8):
    p = ink.Pic(w, h, k, "#d6d4c8")
    p.text(w / 2, h / 2, text, 3.4, DARK)
    return p.done()


def sheet(a):
    s = ink.Sheet(
        "dasd_ibm3350_in",
        2048,
        2560,
        {
            **pr.FLAT,
            "pcb": ("#56664f", 0.5, 0.0),
            "zinc": ("#b3b4ad", 0.42, 0.4),
            "under": ("#c9bda4", 0.6, 0.0),
            "foil": ("#cfcfc8", 0.5, 0.0),
        },
    )
    s.feed()
    w, h = BOARD
    s.add("wires", pr.wrapped(2.2, w, h, 20, 6, 3350, 620), 0.6)
    s.add("sockets", card_side(2.2, w, h, 1), 0.6)
    s.feed()
    for i, seed in enumerate((3, 8, 21, 34, 55)):
        s.add(f"card_{i}", card(3.4, seed), 0.5, 0.1)
    s.add("ce_mode", ce_mode(4), 0.5)
    s.feed()
    s.add("ce", ce_panel(4), 0.5)
    s.add("sequence", sequence(2.4), 0.55)
    s.add("tailgate", tailgate(3), 0.5)
    s.feed()
    s.add("holes", pr.holes(2.4, 160, 80), 0.5, 0.2)
    s.add("plate", pr.plate(3, 40, 60), 0.4)
    s.add("lams", pr.stripes(2.4, 40, 60, 20), 0.45, 0.4)
    s.add("fins", pr.stripes(2.4, 60, 40, 14, "#4a4b4d", "#121213", "x"), 0.5, 0.2)
    s.add("winding", pr.stripes(2.4, 60, 60, 24, "#a2623a", "#6d3f24"), 0.45, 0.3)
    s.add("pleat", pr.stripes(2.4, 120, 60, 40, "#d8d6c8", "#9c9a8c", "x"), 0.7)
    for t in ("A1", "A2"):
        s.add(f"name_{t}", names(4, t), 0.5)
    return {"in": s.save(a)}
