"""Graphic symbols on the key fronts of the Commodore 128, drawn after "Commodore-128.jpg" (Evan-Amos, CC BY-SA 3.0).

Every symbol is a thin square with its lines, bars or a filled suit on the light cap. Units: one side of the square, y down.
"""

import math

# left symbol and right symbol of each key
GFX = {
    "Q": "teeR disc", "W": "teeL ring", "E": "teeU h.29", "R": "teeD h.77", "T": "top.18 v.24", "Y": "top.36 v.76",
    "U": "top.47 aSE", "I": "bot.52 aSW", "O": "bot.4 left.25+top.22", "P": "bot.32 right.25+top.22", "@": "bot.18 right.25+bot.22",
    "*": "triUR h.5", "A": "cSE spade", "S": "cSW heart", "D": "qSE h.36", "F": "qSW h.66", "G": "left.2 v.34",
    "H": "left.35 v.68", "J": "left.46 aNE", "K": "left.54 aNW", "L": "right.45 left.25+bot.22", "Z": "cNE diam", "X": "cNW club",
    "C": "qNE h.48", "V": "qNW x", "B": "qNW+qSE v.46", "N": "right.33 up", "M": "right.2 dn", "+": "chk plus",
    "-": "chkL v.46", "£": "chkD triUL",
}  # fmt: skip
CORNER = {"SE": (1, 1), "SW": (0, 1), "NE": (1, 0), "NW": (0, 0)}


def symbol(d, x, y, s, name, ink, bg, lw):
    """Draw one symbol, upper left corner at (x, y), side s, line width lw, all in pixels."""
    for part in name.split("+") if name != "+" else ():
        _part(d, x, y, s, part, ink, bg, lw)
    d.rectangle((x, y, x + s, y + s), outline=ink, width=lw)


def _part(d, x, y, s, name, ink, bg, lw):
    def box(a, b, c, e, col=ink):
        d.rectangle((x + a * s, y + b * s, x + c * s, y + e * s), fill=col)

    def line(*p):
        d.line([(x + a * s, y + b * s) for a, b in p], fill=ink, width=lw)

    def poly(*p):
        d.polygon([(x + a * s, y + b * s) for a, b in p], fill=ink)

    def dot(a, b, r, col=ink):
        d.ellipse((x + (a - r) * s, y + (b - r) * s, x + (a + r) * s, y + (b + r) * s), fill=col)

    kind, _, num = name.partition(".")
    q = float("0." + num) if num else 0.5
    if kind in ("top", "bot", "left", "right"):
        box(*{"top": (0, 0, 1, q), "bot": (0, 1 - q, 1, 1), "left": (0, 0, q, 1), "right": (1 - q, 0, 1, 1)}[kind])
    elif kind == "h":
        line((0, q), (1, q))
    elif kind == "v":
        line((q, 0), (q, 1))
    elif name in ("teeR", "teeL"):
        line((0.5, 0), (0.5, 1))
        line((0.5, 0.5), (1 if name == "teeR" else 0, 0.5))
    elif name in ("teeU", "teeD"):
        line((0, 0.5), (1, 0.5))
        line((0.5, 0.5), (0.5, 0 if name == "teeU" else 1))
    elif name == "plus":
        line((0, 0.5), (1, 0.5))
        line((0.5, 0), (0.5, 1))
    elif name in ("x", "up", "dn"):
        if name != "up":
            line((0, 0), (1, 1))
        if name != "dn":
            line((0, 1), (1, 0))
    elif name[0] in "acq" and name[1:] in CORNER:
        a, b = CORNER[name[1:]]
        e, f = abs(a - 0.45), abs(b - 0.45)
        if name[0] == "c":  # small open square in the corner
            line((a, f), (e, f), (e, b))
            dot(e, f, lw / s / 2)
        elif name[0] == "q":
            box(min(a, e), min(b, f), max(a, e), max(b, f))
        else:  # quarter circle round the corner
            line(*[(a + (0.45 if a == 0 else -0.45) * math.cos(t / 20 * math.pi / 2), b + (0.45 if b == 0 else -0.45) * math.sin(t / 20 * math.pi / 2)) for t in range(21)])
    elif name in ("triUR", "triUL"):
        poly((0, 0), (1, 0), (1, 1) if name == "triUR" else (0, 1))
    elif name.startswith("chk"):  # light dots in a dark ground, four to a side
        box(0, 0 if name != "chkD" else 0.45, 1 if name != "chkL" else 0.55, 1)
        lo, step = 0.17, 0.22
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 and not (name == "chkL" and i > 1) and not (name == "chkD" and j < 2):
                    dot(lo + i * step, lo + j * step, 0.105, bg)
    elif name == "disc":
        dot(0.5, 0.5, 0.4)
    elif name == "ring":
        dot(0.5, 0.5, 0.41)
        dot(0.5, 0.5, 0.41 - lw / s * 1.1, bg)
    elif name == "heart":
        dot(0.32, 0.33, 0.2)
        dot(0.68, 0.33, 0.2)
        poly((0.13, 0.39), (0.5, 0.28), (0.87, 0.39), (0.5, 0.92))
    elif name == "spade":
        dot(0.33, 0.57, 0.19)
        dot(0.67, 0.57, 0.19)
        poly((0.15, 0.5), (0.5, 0.08), (0.85, 0.5), (0.5, 0.68))
        poly((0.5, 0.5), (0.63, 0.92), (0.37, 0.92))
    elif name == "club":
        for a, b in ((0.5, 0.29), (0.29, 0.59), (0.71, 0.59)):
            dot(a, b, 0.185)
        poly((0.5, 0.4), (0.62, 0.92), (0.38, 0.92))
    elif name == "diam":
        poly((0.5, 0.1), (0.84, 0.5), (0.5, 0.9), (0.16, 0.5))
    else:
        raise ValueError(name)
