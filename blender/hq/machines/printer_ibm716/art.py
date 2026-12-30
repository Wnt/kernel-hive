"""Printed matter of the IBM 716 printer: badge, keys, lamps, carriage buttons, type wheels, the wired control panel and one form of paper."""

from machines.shared import ibm71x_parts as parts
from machines.ibm7094 import ink

FLAT = parts.FLAT
KEYS = {"start": "START", "print": "PRINT", "stop": "STOP"}
LAMPS = {"selected": "SELECT", "ready": "READY", "fuse": "FUSE", "form_stop": "FORM/STOP", "power": "POWER/ON"}
CARRIAGE = {"restore": "RESTORE", "halt": "STOP", "space": "SPACE"}
PAPER = (377.8, 330.0)  # 14 7/8 in wide; the length of the visible web
TYPE = "ABCDEFGHI&.-JKLMNOPQR$*/STUVWXYZ,%#0123456789@+"


def wheels(k, w=320, h=92, n=60, rows=22):
    """The bank of type wheels, every second one drawn: 47 characters and a blank go round each."""
    p = ink.Pic(w, h, k, "#4b4a46")
    d, e = w / n, h / rows
    for c in range(n):
        p.rect(c * d, 0, c * d + 0.5, h, "#171716")
        for r in range(rows):
            p.text(
                (c + 0.5) * d, (r + 0.5) * e, TYPE[(r + 7 * c) % len(TYPE)], 2.9, "#c3c1b6", face="Barlow-Medium.ttf"
            )
    return p.done()


def paper(k):
    """Blank fan-fold with its feed holes. The hall writes the lines on it."""
    w, h = PAPER
    p = ink.Pic(w, h, k, "#ebe8dc")
    q = p.k
    for i in range(round(h / 12.7)):
        for x in (6.4, w - 6.4):
            y = 6.35 + 12.7 * i
            p.d.ellipse([(x - 2) * q, (y - 2) * q, (x + 2) * q, (y + 2) * q], fill=ink.rgb("#8d8a80"))
    for x in (12.7, w - 12.7):
        for i in range(round(h / 4)):
            p.rect(x - 0.1, i * 4, x + 0.1, i * 4 + 2, "#cfccbf")
    return p.done()


def artwork(a):
    s = ink.Sheet("printer_ibm716", 2048, 2048, FLAT)
    s.feed()
    parts.keywords(s, KEYS, LAMPS)
    for n, w in CARRIAGE.items():
        s.add(f"carriage_{n}", parts.key(w, 26, 18, 7, "#1b1b1d", "#d8d6cc"), 0.4)
    s.add("badge", ink.badge("716", "PRINTER", 96, 26, 7), 0.4)
    parts.shared(s)
    s.add("wheels", wheels(4), 0.6)
    f = [
        (0.01, 0.01, 0.48, 0.24),
        (0.01, 0.24, 0.48, 0.66),
        (0.01, 0.66, 0.48, 0.78),
        (0.01, 0.78, 0.48, 0.99),
        (0.51, 0.01, 0.99, 0.12),
        (0.51, 0.12, 0.99, 0.27),
        (0.51, 0.27, 0.99, 0.61),
        (0.51, 0.61, 0.99, 0.78),
        (0.51, 0.78, 0.99, 0.99),
    ]
    s.add("plugboard", parts.plugboard(2.4, 276, 400, 32, 44, 716, f), 0.5)
    paper(3).save(f"{a}/p716_paper.png")
    return s.save(a)
