"""Key legends of HP's KU-0316 keyboard, US layout, for art.keytop. Sizes and places SCALED from video frames of a KB-0316 and
photographs of a KU-0316 (the same mouldings), against the key pitch: capital letter 0.225, figure 0.18, words 0.15.
"""

import math

W = 2.75  # height of a capital in the words


def thick(s, f):
    return max(1, round(s * f))


def left(d, x, y, s, ink, bar=False):
    """Arrow to the left with a filled head, `s` long; with a bar in front of it for Tab."""
    d.line((x + s * 0.2, y, x + s, y), fill=ink, width=thick(s, 0.075))
    d.polygon([(x + s * 0.06, y), (x + s * 0.36, y - s * 0.17), (x + s * 0.36, y + s * 0.17)], fill=ink)
    if bar:
        d.line((x, y - s * 0.2, x, y + s * 0.2), fill=ink, width=thick(s, 0.075))


def back(d, x, y, s, ink):
    left(d, x, y, s, ink)


def tab(d, x, y, s, ink):
    left(d, x, y, s, ink, True)
    q = y + s * 0.95
    d.line((x, q, x + s * 0.8, q), fill=ink, width=thick(s, 0.075))
    d.polygon([(x + s * 0.94, q), (x + s * 0.64, q - s * 0.17), (x + s * 0.64, q + s * 0.17)], fill=ink)
    d.line((x + s, q - s * 0.2, x + s, q + s * 0.2), fill=ink, width=thick(s, 0.075))


def enter(d, x, y, s, ink):
    left(d, x, y, s, ink)
    d.line((x + s, y + thick(s, 0.075) / 2, x + s, y - s * 0.5), fill=ink, width=thick(s, 0.075))


def shift(d, x, y, s, ink):
    """Hollow arrow upwards."""
    p = [(0.5, 0), (1, 0.52), (0.72, 0.52), (0.72, 1.2), (0.28, 1.2), (0.28, 0.52), (0, 0.52)]
    p = [(x + a * s, y + b * s) for a, b in p]
    d.line([*p, p[0], p[1]], fill=ink, width=thick(s, 0.1), joint="curve")


def windows(d, x, y, s, ink):
    """Sunk round field with the waving flag in white."""
    d.ellipse((x, y, x + s, y + s), fill=(17, 17, 18), outline=(74, 75, 78), width=thick(s, 0.035))
    cx, cy, w = x + s / 2, y + s / 2, s * 0.29

    def at(u, v):
        return (cx + (u - v * 0.16) * w, cy + (v * 0.86 + 0.15 * math.sin((u + 1) * math.pi)) * w)

    for i in (0, 1):
        for j in (0, 1):
            u0, u1 = ((-1.0, -0.07), (0.07, 1.0))[i]
            v0, v1 = ((-1.0, -0.08), (0.08, 1.0))[j]
            n = [k / 8 for k in range(9)]
            d.polygon([at(u0 + (u1 - u0) * t, v0) for t in n] + [at(u1 + (u0 - u1) * t, v1) for t in n], fill=ink)


def menu(d, x, y, s, ink):
    w = thick(s, 0.07)
    d.rectangle((x, y, x + s * 0.76, y + s), outline=ink, width=w)
    for i in range(4):
        d.line((x + s * 0.16, y + (0.2 + 0.2 * i) * s, x + s * 0.6, y + (0.2 + 0.2 * i) * s), fill=ink, width=w)
    d.polygon([(x + s * 0.5, y + s * 0.42), (x + s * 1.0, y + s * 0.86), (x + s * 0.5, y + s * 1.06)], fill=ink)


def rule(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=thick(s, 0.03))


def homing(d, x, y, s, ink):
    """Raised black bar: only its lit edge shows."""
    d.rounded_rectangle((x, y, x + s, y + s * 0.2), radius=s * 0.1, fill=(10, 10, 11))
    d.line((x + s * 0.05, y, x + s * 0.95, y), fill=(112, 113, 116), width=thick(s, 0.04))


def legend(s):
    """Items for one keycap, from the short codes of dc5800_kbd.keys()."""
    special = {
        "TAB": [("t", 1.9, 6.6, W, "Tab"), ("fn", 10.4, 4.0, 5.2, tab)],
        "SHIFT": [("fn", 1.9, 3.6, 3.2, shift), ("t", 6.4, 7.0, W, "Shift")],
        "BKSP": [("fn", 1.9, 5.8, 5.0, back), ("t", 8.2, 7.0, W, "Backspace")],
        "ENTER": [("fn", 1.9, 6.4, 5.0, enter), ("t", 8.2, 7.0, W, "Enter")],
        "WIN": [("fn", 4.9, 3.0, 7.6, windows)],
        "MENU": [("fn", 6.2, 4.4, 4.6, menu)],
        "Print\nScreen\nSysRq": [("mid", 0, 3.7, 2.35, "Print"), ("mid", 0, 6.9, 2.35, "Scrn"), ("fn", 1.6, 7.7, 9.6, rule), ("mid", 0, 11.2, 2.35, "SysRq")],
        "Pause\nBreak": [("mid", 0, 5.0, 2.5, "Pause"), ("fn", 1.6, 6.2, 9.6, rule), ("mid", 0, 9.8, 2.5, "Break")],
    }
    if s in special:
        return special[s]
    if s.startswith("arr:"):
        return [("a", 3.8, 4.4, 5.2, s[4:])]
    if s.startswith("num:"):
        n, t = s[4:].split("|")
        out = [("t", 1.9, 5.8, 4.1, n)]
        if t in ("l", "r", "u", "d"):
            out.append(("a", 1.9, 7.7, 4.4, t))
        elif t:
            out.append(("t", 1.9, 11.6, 2.45, t))
        return [*out, ("fn", 4.6, 11.6, 3.6, homing)] if n == "5" else out
    if len(s) == 1 and s in "/*-+":
        return [("mid", 0, 9.6 if s == "*" else 8.0, 4.0, s)]
    if len(s) == 1:
        return [("t", 1.9, 6.7, 4.3, s), *([("fn", 4.6, 11.8, 3.6, homing)] if s in "FJ" else [])]
    if "\n" in s:
        a, b = s.split("\n")[:2]
        if len(a) == 1:
            return [("t", 1.9, 4.6, 2.9, a), ("t", 1.9, 12.3, 3.45, b)]
        return [("mid", 0, 5.0, 2.6, a), ("mid", 0, 8.9, 2.6, b)]
    if s in ("Esc", "Insert", "Home", "Delete", "End") or (s[0] == "F" and s[1:].isdigit()):
        return [("mid", 0, 6.9, W if s != "Delete" else 2.6, s)]
    return [("t", 2.2, 6.9, W, s)]
