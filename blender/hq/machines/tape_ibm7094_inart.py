"""Printed matter that only the opened IBM 729 shows. The words are those of the manual 223-6988, figures 7, 20 and 54."""

from machines import ibm7094_ink as ink
from machines import ibm7094_inprint as pr

GATE = (424, 720, 26, 10)  # field of the gate: width, height, places in a row, rows
INK = "#1c1d1f"


def ce_panel(k):
    """Rear CE panel: five key switches, the line switch and seven bit switches."""
    p = ink.Pic(440, 72, k, "#c3c4be")
    for i, (a, b) in enumerate(
        (("START", "RESET"), ("LOAD", "UNLOAD"), ("SET RD.", "SET WR."), ("TI ON", "TI OFF"), ("MAN", "BKWD"))
    ):
        x = 48 + 26 * i
        p.text(x, 17, a, 3.0, INK)
        p.text(x, 47, b, 3.0, INK)
        pr.dot(p, x, 32, 7.5, "#5d5e5b")
        if i == 3:
            p.text(x, 11, "TURN", 3.0, INK)
            p.text(x, 53, "TURN", 3.0, INK)
    p.text(174, 32, "AUTO", 3.0, INK)
    for i in range(7):
        pr.dot(p, 240 + 25.5 * i, 33, 7, "#5d5e5b")
    p.text(316, 14, "BIT SWITCHES", 3.0, INK)
    for a, b in ((232, 292), (340, 402)):
        p.rect(a, 13.6, b, 14.4, INK)
    p.text(228, 25, "1", 3.0, INK)
    p.text(228, 40, "0", 3.0, INK)
    return p.done()


def power_panel(k):
    p = ink.Pic(443, 122, k, "#8f928c")
    p.rect(180, 32, 296, 92, "#dcdbd2")
    for i, s in enumerate(("LINE VOLTAGE", "PRESENT WITH", "MACHINE POWER OFF")):
        p.text(238, 45 + 17 * i, s, 5.2, INK)
    return p.done()


def shoe(k):
    """Receptacle of a signal cable: a field of contacts."""
    p = ink.Pic(122, 108, k, "#141415")
    for j in range(15):
        for i in range(17):
            pr.dot(p, 6 + 6.9 * i, 5.6 + 6.9 * j, 1.5, "#8d8152")
    return p.done()


def raceway(k):
    p = ink.Pic(420, 78, k, "#c9cac5")
    for i, t in enumerate(("RT. CLUTCH", None, None, None, None, None)):
        x = 40 + 62 * i
        if t:
            p.text(x, 10, t, 3.2, INK)
            p.text(x, 16, "MOTOR", 3.2, INK)
    p.text(40, 62, "GATE", 3.2, INK)
    p.text(40, 68, "BLOWERS", 3.2, INK)
    return p.done()


def regulator(k):
    """Face of a regulator card in the supply: a pale plate with test points, four adjusters and a slot."""
    p = ink.Pic(62, 100, k, "#d5d4ca")
    for j in range(9):
        for i in (14, 26, 38, 50):
            pr.dot(p, i, 10 + 6 * j, 0.9, "#2a2a2c")
    for i in range(4):
        pr.dot(p, 11 + 13.3 * i, 76, 4.4, ("#5b5c5a", "#b9bab6", "#5b5c5a", "#26272a")[i])
    p.rect(14, 88, 44, 92, "#26272a")
    return p.done()


def control_front(k):
    p = ink.Pic(618, 168, k, "#c3c4be")
    p.rect(278, 52, 546, 70, "#77786f")
    p.rect(278, 34, 546, 35, INK)
    return p.done()


def sheet(a):
    s = ink.Sheet("tape_ibm7094_in", 2048, 2560, pr.FLAT)
    s.feed()
    w, h, cols, rows = GATE
    s.add("wires", pr.wrapped(1.75, w, h, cols, rows, 729, 520), 0.6)
    s.add("sockets", pr.sockets(1.75, w, h, cols, rows), 0.6)
    for i, seed in enumerate((3, 8, 21, 34)):
        s.add(f"card_{i}", pr.card(2.6, seed), 0.55)
    s.feed()
    s.add("card_back", pr.card(2.6, 5, True), 0.5)
    s.add("ce", ce_panel(3.4), 0.5)
    s.feed()
    s.add("front", control_front(1.6), 0.45)
    s.add("power", power_panel(2.1), 0.5)
    s.feed()
    s.add("raceway", raceway(2.0), 0.45)
    s.add("shoe", shoe(2.2), 0.6)
    s.add("regulator", regulator(2.6), 0.45)
    s.add("holes", pr.holes(2.4, 120, 80), 0.5, 0.2)
    s.add("plate", pr.plate(3, 40, 60), 0.4)
    s.add("lams", pr.stripes(2.4, 40, 60, 20), 0.45, 0.4)
    s.add("fins", pr.stripes(2.4, 60, 40, 14, "#4a4b4d", "#121213", "x"), 0.5, 0.2)
    s.add("winding", pr.stripes(2.4, 40, 40, 16, "#a2623a", "#6d3f24"), 0.45, 0.3)
    return {"in": s.save(a)}
