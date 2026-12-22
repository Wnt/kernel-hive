"""Key legends of the IBM KB-7953: which signs go where on a keytop. Sources: pc300pl.sources.md."""

import math

TOP = (6.4, 5.0)  # what the keytop is smaller than the key
INK = (40, 40, 44)


def tab_key(d, x, y, s, ink):
    w = round(s * 0.07)
    for yy, f in ((y, -1), (y + s * 0.85, 1)):
        x0, x1 = (x, x + s) if f > 0 else (x + s, x)
        d.line((x0, yy, x1, yy), fill=ink, width=w)
        d.polygon([(x1 - f * w, yy), (x1 - f * s * 0.36, yy - s * 0.13), (x1 - f * s * 0.36, yy + s * 0.13)], fill=ink)
        d.line((x1, yy - s * 0.18, x1, yy + s * 0.18), fill=ink, width=w)


def shift_key(d, x, y, s, ink):
    p = [(0.5, 0), (1, 0.5), (0.72, 0.5), (0.72, 0.95), (0.28, 0.95), (0.28, 0.5), (0, 0.5)]
    q = [(x + a * s, y + b * s) for a, b in p]
    d.line([*q, q[0], q[1]], fill=ink, width=max(1, round(s * 0.09)))


def back_key(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=round(s * 0.07))
    d.polygon([(x, y), (x + s * 0.35, y - s * 0.12), (x + s * 0.35, y + s * 0.12)], fill=ink)


def enter_key(d, x, y, s, ink):
    back_key(d, x, y, s, ink)
    d.line((x + s, y, x + s, y - s * 0.28), fill=ink, width=round(s * 0.07))


def win_key(d, x, y, s, ink):
    """The waving flag: a heavy outline with its cross, and the tail breaking up into dashes."""
    def at(u, v):
        return (x + (0.3 + 0.7 * u) * s, y + (0.1 + 0.72 * v + 0.07 * math.sin((u * 1.15 - 0.1) * 2 * math.pi)) * s)

    w = max(1, round(s * 0.07))
    us = [i / 10 for i in range(11)]
    for a in (0, 0.5, 1):
        d.line([at(u, a) for u in us], fill=ink, width=w, joint="curve")
        d.line([at(a, v) for v in us], fill=ink, width=w)
    for i in range(4):
        u, v = (i % 2) * 0.5, (i // 2) * 0.5
        d.polygon([at(u + a, v + b) for a, b in ((0.1, 0.1), (0.4, 0.1), (0.4, 0.4), (0.1, 0.4))], fill=(96, 96, 100))
    for j in range(6):
        px, py = at(0, j / 5)
        for i, h in enumerate((0.07, 0.055, 0.04)):
            q = px - (0.1 + 0.1 * i) * s
            d.rectangle((q - 0.035 * s, py - h / 2 * s, q + 0.035 * s, py + h / 2 * s), fill=ink)


def homing(d, x, y, s, ink):
    """The raised bar of F, J and 5: a light top and the shadow under it."""
    h = s * 0.16
    d.rounded_rectangle((x, y, x + s, y + 2 * h), radius=h, fill=(150, 148, 142))
    d.rounded_rectangle((x, y, x + s, y + 1.3 * h), radius=h * 0.65, fill=(255, 255, 255))


def rule(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=max(1, round(s * 0.035)))


def menu_key(d, x, y, s, ink):
    w = max(1, round(s * 0.07))
    d.rectangle((x, y, x + s * 0.7, y + s * 0.8), outline=ink, width=w)
    for i in range(3):
        d.line((x + s * 0.12, y + (0.2 + 0.2 * i) * s, x + s * 0.58, y + (0.2 + 0.2 * i) * s), fill=ink, width=w)
    d.polygon([(x + s * 0.5, y + s * 0.45), (x + s, y + s * 0.8), (x + s * 0.76, y + s * 0.84), (x + s * 0.88, y + s * 1.08), (x + s * 0.64, y + s * 0.98)], fill=ink)


def legend(s):
    """Items for one keycap, from a short code. Sizes from the straight-down photo K/01, against the key pitch."""
    w = 2.55  # words
    fn = {"TAB": [("t", 1.2, 7.2, w, "Tab"), ("fn", 11.0, 4.0, 7.0, tab_key)], "SHIFT": [("fn", 1.6, 3.4, 4.6, shift_key), ("t", 8.0, 7.4, w, "Shift")],
          "BKSP": [("fn", 1.6, 6.2, 5.4, back_key), ("t", 8.4, 7.2, w, "Backspace")], "ENTER": [("t", 1.4, 6.2, w, "Enter"), ("fn", 1.6, 10.4, 7.0, enter_key)],
          "WIN": [("fn", 1.6, 4.4, 6.6, win_key)], "MENU": [("fn", 1.8, 3.8, 5.6, menu_key)],
          "Print\nScreen\nSysRq": [("t", 1.3, 3.7, 2.3, "Print"), ("t", 1.3, 7.4, 2.3, "Screen"), ("fn", 1.3, 8.4, 9.6, rule), ("t", 1.3, 11.4, 2.3, "SysRq")],
          "Pause\nBreak": [("t", 1.4, 6.0, 2.45, "Pause"), ("fn", 1.4, 7.2, 9.4, rule), ("t", 1.4, 10.6, 2.45, "Break")]}  # fmt: skip
    if s in fn:
        return fn[s]
    if s.startswith("arr:"):
        return [("a", 3.4, 4.2, 5.6, s[4:])]
    if s.startswith("num:"):  # number pad: figure above, its second function below
        n, t = s[4:].split("|")
        it = [("t", 1.7, 6.0, 4.1, n)]
        if t in ("l", "r", "u", "d"):
            it.append(("a", 1.8, 8.0, 4.4, t))
        elif t:
            it.append(("t", 1.6, 11.8, 2.4, t))
        if n == "5":
            it.append(("fn", 4.4, 11.2, 3.8, homing))
        return it
    if len(s) == 1:
        if s in "/*-+":
            return [("t", 5.2, 8.8 if s != "*" else 10.0, 3.6, s)]
        return [("t", 1.4, 6.8, 4.35, s)] + ([("fn", 4.4, 11.6, 3.8, homing)] if s in "FJ" else [])
    if "\n" in s:
        a, b = s.split("\n")[:2]
        if len(a) == 1:
            return [("t", 1.5, 4.8, 2.9, a), ("t", 1.5, 12.4, 3.5, b)]
        z = 2.2 if a == "Num" else 2.5
        return [("t", 1.4, 5.6, z, a), ("t", 1.4, 9.8, z, b)]
    return [("t", 1.3, 7.4, w, s)]
