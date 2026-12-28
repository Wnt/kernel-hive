"""Printed matter of the IBM 3037: emergency switch, coolant panel, gauges, legends of the power compartment.

Words come from IBM's installation instructions (part 8271600) and planning manual (GC22-7004); which control carries which word on the
coolant panel is an ESTIMATE, see pcdu_ibm3037.sources.md.
"""

import math

from machines import ibm7094_ink as ink

FLAT = {
    "blue": ("#4283ba", 0.5, 0.0), "offwhite": ("#dcdad0", 0.5, 0.0), "charcoal": ("#232629", 0.5, 0.0), "inner": ("#c3c1b6", 0.6, 0.0), "steelframe": ("#3b3e41", 0.5, 0.0),
    "zinc": ("#b9b7a8", 0.42, 0.45), "zinc2": ("#a7a698", 0.45, 0.45), "sheet": ("#b7b6ac", 0.45, 0.35), "void": ("#0b0b0c", 0.9, 0.0), "black": ("#141415", 0.45, 0.0), "black2": ("#212223", 0.5, 0.0),
    "bright": ("#c6c7c5", 0.28, 0.8), "steel": ("#a5a7a7", 0.35, 0.7), "brass": ("#b08a45", 0.35, 0.75), "copper": ("#b4693d", 0.35, 0.8), "pipe": ("#a96a41", 0.4, 0.6), "wheel": ("#a2322a", 0.45, 0.0),
    "phenol": ("#5a2d1f", 0.5, 0.0), "white": ("#dedbd0", 0.5, 0.0), "coil": ("#8a5a33", 0.5, 0.0), "core": ("#46484a", 0.55, 0.2), "winding": ("#7c3d24", 0.5, 0.1), "tape": ("#cdbb7e", 0.6, 0.0),
    "can": ("#8f9498", 0.32, 0.6), "rubber": ("#1b1b1c", 0.75, 0.0), "foam": ("#2b2c2e", 0.95, 0.0), "cable": ("#222325", 0.6, 0.0), "cablegrey": ("#6b6d70", 0.6, 0.0), "yellow": ("#cfa52a", 0.55, 0.0),
    "red": ("#a8302a", 0.5, 0.0), "wireblue": ("#2f528c", 0.55, 0.0), "orange": ("#d9502a", 0.4, 0.0), "motor": ("#5c6a70", 0.45, 0.1), "casting": ("#7f868a", 0.5, 0.3), "shell": ("#8b9296", 0.42, 0.2),
    "tank": ("#c4c6c4", 0.35, 0.5), "lens": ("#5b2320", 0.3, 0.0), "lens2": ("#9b9a8d", 0.3, 0.0), "glass": ("#a9bcc0", 0.12, 0.0), "water": ("#6e8d95", 0.15, 0.0), "plug": ("#2c2d30", 0.45, 0.0),
    "green": ("#2e6b4b", 0.6, 0.0),
}  # fmt: skip


def emergency():
    """The switch panel behind the window: the wording and the look are those of the console of the same complex."""
    p = ink.Pic(190, 130, 4, "#161718")
    p.rect(66, 22, 164, 108, "#232629")
    p.text(117, 38, "Unit", 5, "#e4e3dc", anchor="l")
    p.text(117, 47, "Emergency", 5, "#e4e3dc", anchor="l")
    p.text(117, 66, "Power Enable", 3.8, "#e4e3dc", anchor="l")
    p.text(117, 92, "Power Off", 3.8, "#e4e3dc", anchor="l")
    return p.done()


def dial(size, title, lo, hi, step, limits=False, unit="°F"):
    """Round gauge with a 270 degree scale."""
    p = ink.Pic(size, size, 6, "#dcdad0")
    k, c = p.k, size / 2

    def at(t, r):
        a = math.radians(225 - 270 * t)
        return ((c + r * math.cos(a)) * k, (c - r * math.sin(a)) * k)

    p.d.ellipse((0, 0, size * k, size * k), fill=ink.rgb("#17181a"))
    p.d.ellipse((size * 0.05 * k,) * 2 + (size * 0.95 * k,) * 2, fill=ink.rgb("#e9e7dd"))
    n = (hi - lo) // step
    for i in range(n * 5 + 1):
        t = i / (n * 5)
        big = i % 5 == 0
        p.d.line(
            (*at(t, c * 0.84), *at(t, c * (0.7 if big else 0.77))),
            fill=(20, 20, 22),
            width=round(k * (0.9 if big else 0.4)),
        )
        if big:
            x, y = at(t, c * 0.56)
            p.text(x / k, y / k, str(lo + step * (i // 5)), size * 0.055, "#17181a")
    for j, w in enumerate(title.split("|")):
        p.text(c, size * (0.775 + 0.065 * j), w, size * 0.036, "#17181a")
    p.text(c, size * 0.32, unit, size * 0.05, "#17181a")

    def hand(t, col, w, r):
        p.d.line((c * k, c * k, *at(t, c * r)), fill=ink.rgb(col), width=round(k * w))

    if limits:
        hand(0.42, "#2c7a46", 1.4, 0.72)
        hand(0.58, "#b0302a", 1.4, 0.72)
    hand(0.0, "#17181a", 1.5, 0.74)
    p.d.ellipse(((c - 3) * k, (c - 3) * k, (c + 3) * k, (c + 3) * k), fill=ink.rgb("#17181a"))
    return p.done()


CE_W, CE_H = 350, 320


def coolant():
    """Left part of the coolant unit's CE panel. (x, y) in mm from its upper left corner; pcdu_ibm3037_water.py stands the controls on it."""
    p = ink.Pic(CE_W, CE_H, 4, "#c9c7bb")
    p.text(63, 152, "CDU", 4.2, "#17181a")
    p.text(60, 160, "Local     Remote", 4.2, "#17181a", width=62)
    p.text(116, 186, "Flush Control", 4.2, "#17181a")
    p.text(116, 195, "Norm", 4.2, "#17181a")
    p.text(174, 143, "Local Pump Select", 4.2, "#17181a")
    p.text(174, 151, "A   Off/Reset   B", 4.2, "#17181a", width=62)
    p.text(118, 137, "Pump Available", 4.2, "#17181a")
    p.text(118, 146, "A     B", 4.2, "#17181a")
    return p.done()


def grid():
    """Perforated sheet: rows of round holes."""
    p = ink.Pic(96, 96, 3, "#232629")
    k = p.k
    for r in range(16):
        for c in range(16):
            x, y = 3 + 6 * c + (3 if r % 2 else 0), 3 + 6 * r
            p.d.ellipse(((x - 2) * k, (y - 2) * k, (x + 2) * k, (y + 2) * k), fill=(6, 6, 7))
    return p.done()


def sheet(a):
    s = ink.Sheet("pcdu_ibm3037", 2048, 2048, FLAT)
    s.feed()
    s.add("coolant", coolant(), 0.5)
    s.add("dial_system", dial(100, "SYSTEM WATER|TEMPERATURE", 40, 100, 10, True), 0.25)
    s.add("emergency", emergency(), 0.45)
    s.add("dial_temp", dial(70, "CUSTOMER|WATER TEMP", 30, 80, 10), 0.25)
    s.add("dial_flow", dial(70, "CUSTOMER|WATER FLOW", 0, 50, 10, unit="GPM"), 0.25)
    s.add("grid", grid(), 0.55)
    return s.save(a)
