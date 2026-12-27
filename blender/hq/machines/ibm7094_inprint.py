"""Pictures for the insides of the IBM 7094 set, drawn by a rule: SMS cards, sockets, wrapped wires, sheet with holes, windings."""

import math
import random

from machines import ibm7094_ink as ink

FLAT = {
    "void": ("#0b0b0c", 0.9, 0.0), "black": ("#1a1a1c", 0.45, 0.0), "rubber": ("#1e1e1f", 0.75, 0.0), "belt": ("#242323", 0.8, 0.0), "motor": ("#232427", 0.4, 0.2),
    "steel": ("#a9aba8", 0.36, 0.7), "bright": ("#d2d3d0", 0.25, 0.85), "alu": ("#c0c1bd", 0.35, 0.6), "cast": ("#a3a59c", 0.6, 0.1), "sheet": ("#b7b8b2", 0.45, 0.3),
    "paint": ("#c3c4be", 0.5, 0.0), "gate": ("#b4b5ae", 0.45, 0.2), "dark": ("#3a3a3b", 0.6, 0.1), "brass": ("#b69a52", 0.35, 0.7), "copper": ("#a2623a", 0.4, 0.6),
    "phenol": ("#33231b", 0.5, 0.0), "coil": ("#8a5a34", 0.6, 0.0), "white": ("#dddacd", 0.55, 0.0), "cable": ("#8f9189", 0.6, 0.0), "tie": ("#cdbf9b", 0.8, 0.0),
    "yellow": ("#c9b13a", 0.5, 0.0), "red": ("#b3352a", 0.45, 0.0), "blue": ("#3b5f9c", 0.5, 0.0), "green": ("#3f7a4d", 0.5, 0.0), "orange": ("#c8702c", 0.5, 0.0),
    "res": ("#b98a5a", 0.5, 0.0), "resdark": ("#5a3a2a", 0.5, 0.0), "cardedge": ("#a8763c", 0.6, 0.0), "can": ("#a4a7a8", 0.35, 0.5), "lampred": ("#a3281f", 0.3, 0.0),
}  # fmt: skip
CARD = (114, 64)


def dot(p, x, y, r, c):
    p.d.ellipse([(x - r) * p.k, (y - r) * p.k, (x + r) * p.k, (y + r) * p.k], fill=ink.rgb(c))


def line(p, pts, w, c):
    p.d.line([(x * p.k, y * p.k) for x, y in pts], fill=ink.rgb(c), width=max(1, round(w * p.k)), joint="curve")


def card(k, seed, back=False):
    """SMS card: phenolic board, 16 contacts at the left end, parts in no particular circuit."""
    rnd = random.Random(seed)
    w, h = CARD
    p = ink.Pic(w, h, k, "#a87638" if not back else "#9a6a30")
    for i in range(16):
        y = 3 + 3.9 * i
        p.rect(0, y, 9, y + 2.2, "#c9b98d")
        if back:
            x = rnd.uniform(24, 100)
            y2 = min(h - 3, max(3, y + rnd.uniform(-16, 16)))
            line(p, [(9, y + 1), (rnd.uniform(12, 20), y + 1), (x - 6, y2), (x, y2)], 1.6, "#b9a878")
            dot(p, x, y2, 1.9, "#c9c0a0")
    if not back:
        for _ in range(13):
            x, y = rnd.uniform(18, 100), rnd.uniform(6, h - 6)
            n = 5.2
            line(p, [(x - 9, y), (x + 9, y)], 0.5, "#cfcfca")
            p.rect(x - n, y - 1.8, x + n, y + 1.8, rnd.choice(("#8a5030", "#b98a5a", "#6a3d28", "#cdbf9b", "#3a3a3c")))
            for q in (-3, -1, 1):
                p.rect(x + q, y - 1.8, x + q + 0.8, y + 1.8, rnd.choice(("#c9b13a", "#b3352a", "#26272a", "#d8d6cc")))
        for _ in range(3):
            x, y = rnd.uniform(24, 98), rnd.uniform(9, h - 9)
            dot(p, x, y, 5.2, "#6f7272")
            dot(p, x, y, 4.2, "#b6b8b6")
    return p.done()


def sockets(k, w, h, n, rows=1):
    """Empty card sockets: a dark slot with contacts for each place."""
    p = ink.Pic(w, h, k, "#201f1e")
    dx, dy = w / n, h / rows
    for r in range(rows):
        p.rect(0, r * dy, w, r * dy + dy * 0.05, "#8f9089")
        for i in range(n):
            x = dx * (i + 0.5)
            p.rect(x - dx * 0.3, r * dy + dy * 0.09, x + dx * 0.3, r * dy + dy * 0.93, "#2e2c2a")
            p.rect(x - dx * 0.09, r * dy + dy * 0.11, x + dx * 0.09, r * dy + dy * 0.91, "#0c0c0c")
            for q in range(16):
                y = r * dy + dy * (0.13 + 0.049 * q)
                p.rect(x - dx * 0.2, y, x - dx * 0.1, y + dy * 0.02, "#a89a66")
                p.rect(x + dx * 0.1, y, x + dx * 0.2, y + dy * 0.02, "#a89a66")
    return p.done()


def wrapped(k, w, h, cols, rows, seed, wires=340, tones=("#c9b83c", "#b7a632", "#d6c85a", "#a5952c")):
    """Wire side of a gate: a field of pins, bus bars between the rows, and yellow wires in every direction."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, "#24221f")
    dx, dy = w / cols, h / rows

    def pin():
        c, r, q = rnd.randrange(cols), rnd.randrange(rows), rnd.randrange(16)
        return dx * (c + 0.35 + 0.3 * (q % 2)), dy * (r + 0.12 + 0.05 * q)

    for r in range(rows):
        p.rect(0, dy * r, w, dy * (r + 0.055), "#8d8c84")
        for c in range(cols):
            for q in range(16):
                dot(p, dx * (c + 0.35 + 0.3 * (q % 2)), dy * (r + 0.12 + 0.05 * q), 0.75, "#b0a878")
    for i in range(wires):
        (x0, y0), (x1, y1) = pin(), pin()
        if i % 3:
            y1 = y0 + (y1 - y0) * 0.3
        if i % 5 == 0:
            x1 = x0 + rnd.uniform(-dx, dx)
        my = y0 + (y1 - y0) * rnd.uniform(0.2, 0.8)
        pts = [(x0, y0), (x0 + (x1 - x0) * 0.12, my), (x0 + (x1 - x0) * 0.88, my), (x1, y1)]
        line(p, [(x + 0.5, y + 0.6) for x, y in pts], 1.1, "#14130f")
        line(p, pts, 0.85, rnd.choice(tones))
    return p.done()


def holes(k, w, h, pitch=5.0, r=1.4, ground="#b7b8b2"):
    p = ink.Pic(w, h, k, ground)
    for j in range(int(h / pitch)):
        for i in range(int(w / pitch)):
            dot(p, pitch * (i + 0.5 + 0.5 * (j % 2) - 0.25), pitch * (j + 0.5), r, "#1d1d1d")
    return p.done()


def stripes(k, w, h, n, a="#7e807e", b="#3b3c3c", along="y"):
    """Laminations, fins or the turns of a winding."""
    p = ink.Pic(w, h, k, a)
    for i in range(n):
        if along == "y":
            p.rect(0, h * (i + 0.55) / n, w, h * (i + 1) / n, b)
        else:
            p.rect(w * (i + 0.55) / n, 0, w * (i + 1) / n, h, b)
    return p.done()


def plate(k, w, h, ground="#26272a", fg="#b9bab6", rows=6):
    """Data plate of a motor: the words of ours cannot be read, so there are only lines."""
    p = ink.Pic(w, h, k, ground)
    for i in range(rows):
        y = h * (0.12 + 0.8 * i / rows)
        p.rect(w * 0.08, y, w * 0.92, y + h * 0.4 / rows, fg if i % 2 else ground)
        p.rect(w * 0.1, y + h * 0.08 / rows, w * 0.4, y + h * 0.3 / rows, "#55565a")
    return p.done()


def circle_steps(n):
    return [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
