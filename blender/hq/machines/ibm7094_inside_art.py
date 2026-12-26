"""Printed matter for the inside of the 7151 console: pins, wires, small parts and cards, drawn by a rule."""

import random

from machines import ibm7094_ink as ink
from machines.ibm7094_art import FLAT


def relays(k):
    """Wiring side of the contact gate behind the kick plate: five rows of pins, each with its laced bundle of yellow wire."""
    rnd = random.Random(7151)
    w, h = 400, 440
    p = ink.Pic(w, h, k, "#1d1c1c")
    q = p.k
    for r in range(5):
        top = 8 + 86 * r
        p.rect(6, top, w - 6, top + 80, "#232222")
        for i in range(6):
            for c in range(38):
                x, y = 16 + 9.8 * c, top + 6 + 12.5 * i
                p.rect(x, y, x + 2.6, y + 5, "#8d8a80")
        yb = top + 26
        for c in range(38):
            x = 17 + 9.8 * c
            y = top + rnd.choice((46, 58, 70))
            p.d.line(
                [(x * q, y * q), ((x + 2) * q, (yb + 14) * q), ((x + 8) * q, yb * q)],
                fill=ink.rgb(rnd.choice(("#c99a22", "#d3a830", "#b98a1c"))),
                width=max(1, round(1.3 * q)),
            )
        p.d.line(
            [(14 * q, (yb + 4) * q), (120 * q, (yb - 3) * q), (w * q, (yb + 5) * q)],
            fill=ink.rgb("#c4951f"),
            width=round(8 * q),
            joint="curve",
        )
        for c in range(14):
            x = 24 + 27 * c
            p.rect(x, yb - 6, x + 1.4, yb + 9, "#8a6512")
    return p.done()


def components(k):
    """Rows of resistors and wires in the power section."""
    rnd = random.Random(60)
    w, h = 400, 210
    p = ink.Pic(w, h, k, "#33241b")
    q = p.k
    for r in range(4):
        y = 6 + 51 * r
        p.rect(0, y + 42, w, y + 46, "#a9aaa4")
        for c in range(16):
            x = 6 + 24.6 * c
            t = rnd.choice(("#7d4f31", "#9a9b96", "#2a2a2c", "#8a2d25", "#6b4a33"))
            p.rect(x, y + 4, x + 17, y + 4 + rnd.choice((9, 14, 18)), t)
            p.rect(x + 3, y + 26, x + 7, y + 40, "#c3c4be")
            p.rect(x + 11, y + 26, x + 15, y + 40, rnd.choice(("#c3c4be", "#9a5f3a")))
    for _ in range(26):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        c = rnd.choice(("#c99a22", "#9a2f28", "#33507c", "#1b1b1c"))
        p.d.line(
            [
                (x * q, y * q),
                ((x + rnd.uniform(-60, 60)) * q, (y + rnd.uniform(10, 50)) * q),
                ((x + rnd.uniform(-90, 90)) * q, (y + 70) * q),
            ],
            fill=ink.rgb(c),
            width=round(1.6 * q),
            joint="curve",
        )
    return p.done()


def cube(k):
    """Two rows of plug-in cards in one of the eight rear gates."""
    rnd = random.Random(8)
    w, h = 150, 280
    p = ink.Pic(w, h, k, "#1f1d1b")
    for r in range(4):
        for c in range(11):
            x, y = 4 + 13 * c, 5 + 69 * r
            if rnd.random() < 0.08:
                continue
            p.rect(x, y, x + 2.4, y + 58, rnd.choice(("#9a7743", "#8a6838", "#a5834e")))
            p.rect(x, y + 1, x + 7, y + 6, "#c9b98d")
            for i in range(6):
                yy = y + 9 + 8 * i
                p.rect(
                    x + 2.4,
                    yy,
                    x + rnd.choice((6, 8, 9.5)),
                    yy + 5,
                    rnd.choice(("#b6b8b8", "#7d4f31", "#2a2a2c", "#8e9396")),
                )
    return p.done()


def inside(a):
    """The sheet of the openable version."""
    s = ink.Sheet("ibm7094_in", 1664, 896, FLAT)
    s.feed()
    s.add("relays", relays(1.8), 0.6)
    s.add("components", components(1.6), 0.6)
    s.add("cube", cube(1.6), 0.6)
    return {"in": s.save(a)}
