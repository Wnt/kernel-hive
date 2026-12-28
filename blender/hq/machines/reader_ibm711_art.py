"""Printed matter of the IBM 711 card reader: badge, keys, lamps, the wired control panel, relays and terminal strips."""

from machines import ibm71x_parts as parts
from machines import ibm7094_ink as ink

FLAT = parts.FLAT
KEYS = {"start": "START", "stop": "STOP", "feed": "FEED"}
LAMPS = {
    "selected": "SELECT",
    "ready": "READY",
    "fuse": "FUSE",
    "card_feed_stop": "CARD/FEED/STOP",
    "power": "POWER/ON",
}


def deck(k, w, h, n=60):
    """The long edges of a deck of cards."""
    import random

    rnd = random.Random(711)
    p = ink.Pic(w, h, k, "#cdbb8e")
    for i in range(n):
        y = h * i / n
        p.rect(0, y, w, y + h / n * 0.55, rnd.choice(("#d8c79c", "#c7b484", "#dccca4", "#b9a677")))
    return p.done()


def card(k):
    """Face of a card with the twelve rows of figures."""
    p = ink.Pic(187, 83, k, "#dccba0")
    for r in range(10):
        for c in range(80):
            p.text(7.5 + 2.21 * c, 20 + 6.35 * r, str(r), 1.7, "#a08a60")
    return p.done()


def artwork(a):
    s = ink.Sheet("reader_ibm711", 2048, 2048, FLAT)
    s.feed()
    parts.keywords(s, KEYS, LAMPS)
    s.add("badge", ink.badge("711", "CARD READER", 66, 18, 8), 0.4)
    parts.shared(s)
    s.add("deck", deck(3, 187, 22), 0.75)
    s.add("card", card(3.2), 0.75)
    f = [
        (0.01, 0.01, 0.58, 0.1),
        (0.01, 0.1, 0.45, 0.4),
        (0.01, 0.4, 0.92, 0.49),
        (0.01, 0.49, 0.92, 0.6),
        (0.01, 0.6, 0.92, 0.68),
        (0.01, 0.68, 0.92, 0.79),
        (0.01, 0.79, 0.92, 0.88),
        (0.01, 0.88, 0.92, 0.99),
        (0.92, 0.4, 0.99, 0.99),
    ]
    s.add("plugboard", parts.plugboard(2.9, 196, 292, 22, 34, 711, f), 0.5)
    return s.save(a)
