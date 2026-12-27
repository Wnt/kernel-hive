"""Printed matter that only the opened IBM 3037 needs: names of the parts in the AC compartment, as in figure INST 82, and the tailgate."""

from machines import ibm7094_ink as ink
from machines.pcdu_ibm3037_art import FLAT, grid


def terminal3():
    p = ink.Pic(130, 14, 6, "#1c1c1d")
    for i in range(8):
        p.text(12 + 15.2 * i, 7, str(i + 1), 4.4, "#dcdad0")
    return p.done()


def tag(s, w=26, h=10):
    p = ink.Pic(w, h, 4, "#dcdad0")
    p.text(w / 2, h / 2, s, h * 0.5, "#17181a")
    return p.done()


def tailgate():
    """Sockets of the sequence and control cables behind the bolted cover."""
    p = ink.Pic(400, 300, 2, "#8f9088")
    for r in range(4):
        for c in range(6):
            x, y = 12 + 64 * c, 10 + 72 * r
            p.rect(x, y, x + 56, y + 60, "#1d1e1f")
            for i in range(6):
                for j in range(4):
                    p.rect(x + 7 + 8 * i, y + 9 + 12 * j, x + 10 + 8 * i, y + 12 + 12 * j, "#b79d5a")
    return p.done()


TAGS = (
    "K1",
    "K2",
    "K3",
    "K4",
    "T1",
    "T2",
    "T3",
    "T4",
    "PS1",
    "PS2",
    "TB1",
    "TB2",
    "TB4",
    "BB1",
    "BB2",
    "BB3",
    "BB4",
    "BB14",
    "BB15",
    "A1K1",
    "A2K1",
    "A3K1",
    "A4K1",
    "A5K1",
)


def pcb():
    """Regulator card: tracks and rows of small parts, drawn by a rule."""
    p = ink.Pic(200, 150, 3, "#3f6b45")
    for r in range(9):
        p.rect(8, 10 + 15 * r, 184, 11 + 15 * r, "#8a9a62")
        for c in range(11):
            x = 12 + 16 * c + 5 * (r % 2)
            col = ("#a2743f", "#c9b58a", "#2a2a2b", "#7d2f27")[(r * 5 + c * 3) % 4]
            p.rect(x, 12.5 + 15 * r, x + 9, 16.5 + 15 * r, col)
    for i in range(22):
        p.rect(12 + 8 * i, 144, 17 + 8 * i, 150, "#c4a550")
    return p.done()


def tubes():
    p = ink.Pic(100, 100, 4, "#8b9296")
    k = p.k
    p.d.ellipse((6 * k, 6 * k, 94 * k, 94 * k), fill=ink.rgb("#a58a55"))
    for r in range(-9, 10):
        for c in range(-9, 10):
            x, y = 50 + 4.6 * (c + (r % 2) / 2), 50 + 4 * r
            if (x - 50) ** 2 + (y - 50) ** 2 < 39**2:
                p.d.ellipse(((x - 1.6) * k, (y - 1.6) * k, (x + 1.6) * k, (y + 1.6) * k), fill=ink.rgb("#c07a4a"))
                p.d.ellipse(((x - 1.1) * k, (y - 1.1) * k, (x + 1.1) * k, (y + 1.1) * k), fill=ink.rgb("#141210"))
    return p.done()


def sheet(a):
    s = ink.Sheet("pcdu_ibm3037_in", 2048, 1024, FLAT)
    s.feed()
    s.add("tailgate", tailgate(), 0.5, 0.1)
    s.add("pcb", pcb(), 0.45)
    s.add("tubes", tubes(), 0.45, 0.4)
    s.add("grid", grid(), 0.55)
    s.add("tb3", terminal3(), 0.5)
    for t in TAGS:
        s.add("tag_" + t, tag(t, 30 if len(t) > 3 else 22), 0.5)
    return {"in": s.save(a)}
