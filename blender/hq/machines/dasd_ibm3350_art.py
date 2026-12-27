"""Printed matter of the IBM 3350: type plate, power panel, keys of the operator panel, address labels, HDA label, filters. Drawn after photos."""

import random

from machines import dasd_ibm3350_layout as lay
from machines import ibm7094_ink as ink

try:
    from PIL import Image, ImageDraw
except ImportError:  # Blender's own Python, which only reads the tables
    Image = ImageDraw = None

FLAT = {
    "blue": ("#4283ba", 0.5, 0.0), "white": ("#dcdad0", 0.55, 0.0), "char": ("#232629", 0.5, 0.0), "trim": ("#121314", 0.5, 0.0), "under": ("#c9bda4", 0.6, 0.0),
    "void": ("#0a0a0b", 0.9, 0.0), "panel": ("#1a1b1d", 0.45, 0.0), "gloss": ("#141414", 0.18, 0.0), "steel": ("#a9aba8", 0.35, 0.7), "bright": ("#d0d1ce", 0.22, 0.85),
    "disk": ("#a0522f", 0.3, 0.1), "diskface": ("#4a2214", 0.2, 0.1), "bar": ("#3b3d3f", 0.4, 0.2), "green": ("#1f8a74", 0.35, 0.0), "keyblue": ("#3f86cc", 0.35, 0.0), "grey": ("#7d8084", 0.45, 0.0),
    "ivory": ("#e2e0d6", 0.45, 0.0), "red": ("#a3262a", 0.45, 0.0), "lens": ("#b9b9b0", 0.35, 0.0), "zinc": ("#b3b4ad", 0.42, 0.4), "motor": ("#26272a", 0.4, 0.2),
    "rubber": ("#1d1d1e", 0.75, 0.0), "foam": ("#55564f", 0.9, 0.0), "cable": ("#77797a", 0.6, 0.0), "cast": ("#8f918c", 0.55, 0.3), "copper": ("#a2623a", 0.4, 0.6),
}  # fmt: skip
CLEAR = {"window": (13, 13, 14, 242), "inner": (82, 68, 52, 150), "smoke": (46, 38, 34, 92), "dim": (20, 18, 17, 150)}
INK = "#101112"
PALE = "#d9dad6"


def badge(k):
    """Black plate: striped IBM at the left, a thin 3350 at the right with Disk Storage under it (photo commons-3350b)."""
    x0, x1, z0, z1 = lay.BADGE
    w, h = x1 - x0, z1 - z0
    p = ink.Pic(w, h, k, "#111213")
    ink.ibm_block(p, 4, h * 0.5, 11.5, "#b9bbb8")
    for i in range(8):
        y = h * 0.5 - 6.1 + 1.52 * (i + 0.55)
        p.rect(3, y, 40, y + 0.5, "#111213")
    p.text(w - 4 - 17.5, h * 0.40, "3350", 9.8, PALE)
    p.text(w - 4 - 15, h * 0.84, "Disk Storage", 3, PALE, face="BarlowSemi-Medium.ttf")
    return p.done()


def power(k):
    """Power panel of the A2 with the string switch: Enable and Disable for interfaces A and B at the left."""
    x0, x1, z0, z1 = lay.POWER
    w, h = x1 - x0 + 16, z1 - z0 + 16
    p = ink.Pic(w, h, k, "#131415")
    for x, s in ((16, "A"), (44, "B")):
        p.text(x - 4, 17, s, 3, PALE)
        p.text(x + 7, 13, "Enable", 2, PALE)
        p.text(x + 7, 31, "Disable", 2, PALE)
    return p.done()


def key(k, w, h, ground, lines, fg, cap=2.2, x=0.5, face=ink.SANS):
    p = ink.Pic(w, h, k, ground)
    for i, (y, s) in enumerate(lines):
        p.text(w * x, h * y, s, cap, fg, face=face)
    return p.done()


def digits(k, s):
    """Three white figures with serifs on black tabs."""
    p = ink.Pic(29, 10, k, "#0d0d0e")
    for i, c in enumerate(s):
        p.text(5 + 9.4 * i, 5, c, 6.4, "#eceae2", face="Besley.ttf")
    return p.done()


def native(k):
    p = ink.Pic(88, 28, k, "#0e0e0f")
    p.text(27, 10, "3350", 4.2, "#e8e8e4", anchor="l")
    p.text(27, 16.5, "Native Mode", 3.4, "#e8e8e4", anchor="l")
    return p.done()


def pleats(k, w, h, n=0):
    """Fibre filter in a card frame behind an expanded metal grille."""
    rnd = random.Random(33)
    p = ink.Pic(w, h, k, "#8b8c84")
    p.rect(9, 9, w - 9, h - 9, "#4d4f4b")
    for _ in range(int(w * h / 26)):
        x, y = rnd.uniform(9, w - 11), rnd.uniform(9, h - 11)
        p.rect(x, y, x + 2, y + 0.7, rnd.choice(("#5e605b", "#3f413d", "#6c6e68")))
    for i in range(int((w + h) / 11)):
        for s in (-1, 1):
            a = 11 * i
            x0, y0 = (a, 0) if s > 0 else (w - a, 0)
            p.d.line(
                [(x0 * p.k, y0 * p.k), ((x0 - s * h) * p.k, h * p.k)], fill=ink.rgb("#a4a69e"), width=round(p.k * 0.9)
            )
    for q in ((0, 0, w, 9), (0, h - 9, w, h), (0, 0, 9, h), (w - 9, 0, w, h)):
        p.rect(*q, "#9b9c94")
    return p.done()


def grille(k):
    p = ink.Pic(440, 40, k, "#121314")
    for i in range(6):
        p.rect(0, 3 + 6.4 * i, 440, 5 + 6.4 * i, "#33363a")
    return p.done()


def clear(a):
    im = Image.new("RGBA", (16 * len(CLEAR), 16))
    d, uv = ImageDraw.Draw(im), {}
    for i, (n, c) in enumerate(CLEAR.items()):
        d.rectangle((16 * i, 0, 16 * i + 15, 15), fill=c)
        uv[n] = ((i + 0.5) / len(CLEAR), 0.5)
    im.save(f"{a}/dasd_ibm3350_clear.png")
    return uv


def artwork(a):
    s = ink.Sheet("dasd_ibm3350", 2048, 2048, FLAT)
    s.feed()
    s.add("badge", badge(9), 0.35)
    s.add("power", power(6), 0.45)
    s.feed()
    s.add("ready", key(14, 24, 16, "#1f8a74", ((0.22, "Ready"),), INK), 0.35)
    s.add("attention", key(14, 24, 16, "#3f86cc", ((0.22, "Attention"),), "#e6ecf2", 2), 0.35)
    s.add("rw", key(14, 24, 16, "#7d8084", ((0.3, "R/W"), (0.72, "READ")), "#e8e8e4", 2, 0.3), 0.45)
    s.add("start", key(14, 24, 17, "#e2e0d6", ((0.27, "START"), (0.75, "STOP")), INK, 2.1, 0.32), 0.45)
    s.add("power_on", key(12, 26, 21, "#b9b9b0", ((0.42, "Power On"),), INK, 2.6), 0.35)
    s.add("power_sw", key(12, 26, 19, "#a3262a", ((0.2, "ON"), (0.5, "POWER"), (0.8, "OFF")), "#f0ece6", 2, 0.28), 0.45)
    s.feed()
    for t in lay.ADDRESS:
        s.add(f"digits_{t}", digits(12, t), 0.6)
    s.add("native", native(9), 0.4)
    s.feed()
    s.add("prefilter", pleats(1.7, 290, 330), 0.8)
    s.add("dcfilter", pleats(1.7, 200, 230), 0.8)
    s.add("grille", grille(2), 0.6)
    return {**s.save(a), "clear": clear(a)}
