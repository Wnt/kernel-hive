"""Legends of the UK Dell QuietKey and its lock-lamp panel. Items are those of art.keytop: millimetres
from the top left corner of the cap's face, text on its base line."""

import keyboard as kb

from machines.xpst_art import INK, Sheet

SPEC = "Nimbus Sans"
BIG, MID, SMALL, TINY = 3.35, 2.6, 1.95, 1.72


def shift(d, x, y, s, ink):
    q = ((0.5, 0), (1, 0.52), (0.72, 0.52), (0.72, 0.95), (0.28, 0.95), (0.28, 0.52), (0, 0.52))
    p = [(x + a * s, y + b * s) for a, b in q]
    d.line([*p, p[0], p[1]], fill=ink, width=round(s * 0.09), joint="curve")


def arrow(d, x0, x1, y, s, ink, bar=False):
    f = 1 if x1 > x0 else -1
    d.line((x0, y, x1, y), fill=ink, width=round(s * 0.085))
    d.polygon([(x1, y), (x1 - f * s * 0.42, y - s * 0.19), (x1 - f * s * 0.42, y + s * 0.19)], fill=ink)
    if bar:
        d.line((x1, y - s * 0.26, x1, y + s * 0.26), fill=ink, width=round(s * 0.1))


def tab(d, x, y, s, ink):
    arrow(d, x + s * 0.95, x, y, s, ink, True)
    arrow(d, x, x + s * 0.95, y + s * 0.95, s, ink, True)


def back(d, x, y, s, ink):
    arrow(d, x + s, x, y, s * 0.42, ink)


def enter(d, x, y, s, ink):
    arrow(d, x + s, x, y, s * 0.55, ink)
    d.line((x + s, y, x + s, y - s * 0.72), fill=ink, width=round(s * 0.05))


def winkey(d, x, y, s, ink):
    for i in range(2):
        for j in range(2):
            a, b = x + s * (0.38 + 0.33 * i), y + s * (0.42 * j + 0.05 * (1 - i))
            d.polygon([(a, b + s * 0.03), (a + s * 0.28, b), (a + s * 0.28, b + s * 0.36), (a, b + s * 0.39)], outline=ink, width=round(s * 0.05))
    for i in range(3):
        for j in range(4):
            a, b = x + s * (0.02 + 0.12 * i), y + s * (0.06 + 0.22 * j)
            d.rectangle((a, b, a + s * 0.06, b + s * 0.08), fill=ink)


def menu(d, x, y, s, ink):
    w = round(s * 0.07)
    d.rectangle((x, y, x + s * 0.78, y + s), outline=ink, width=w)
    d.rectangle((x, y, x + s * 0.78, y + s * 0.24), fill=ink)
    for i in (0.42, 0.6, 0.78):
        d.line((x + s * 0.14, y + s * i, x + s * 0.62, y + s * i), fill=ink, width=w)
    d.polygon([(x + s * 0.55, y + s * 0.5), (x + s * 1.02, y + s * 0.98), (x + s * 0.78, y + s * 0.98), (x + s * 0.66, y + s * 1.2)], fill=ink)


def under(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=max(1, round(s * 0.03)))


PICT = {"SHIFT": (shift, 2.4, 1.9, 3.2), "TAB": (tab, 1.9, 2.6, 3.2), "BKSP": (back, 1.9, 3.2, 6.6), "ENTER": (enter, 4.0, 13.6, 4.2),
        "WIN": (winkey, 5.0, 1.0, 3.6), "MENU": (menu, 5.2, 1.0, 2.8)}  # fmt: skip


def legend(s):
    """Items for one cap, from a short code: a letter, "up|low", "word/word", or "num:7|Home"."""
    if s in PICT:
        fn, x, y, z = PICT[s]
        return [("fn", x, y, z, fn)]
    if s.startswith("num:"):
        n, t = s[4:].split("|")
        it = [("t", 1.7, 3.7, 3.0, n)]
        if t in ("l", "r", "u", "d"):
            it.append(("a", 2.0, 5.6, 2.9, t))
        elif t:
            it.append(("t", 1.5, 8.3, SMALL, t))
        return it
    if s in ("l", "r", "u", "d"):
        return [("a", 2.2, 3.2, 3.4, s)]
    if s in "/*-+" and s:
        return [("t", 3.4 if s != "+" else 4.4, 5.2 if s != "+" else 12.6, 3.2, s)]
    if s == "Entr":
        return [("t", 2.6, 15.0, SMALL + 0.1, "Enter")]
    if len(s) == 1:
        return [("t", 3.0, 4.6, BIG, s)]
    if s == "$|4€":
        return [("t", 3.2, 3.7, MID, "$"), ("t", 3.2, 8.3, MID, "4"), ("t", 6.4, 8.3, MID, "€")]
    if s == "Print":
        return [("t", 1.2, 2.9, TINY, "Print"), ("t", 1.2, 5.1, TINY, "Screen"), ("t", 1.2, 8.1, TINY, "SysRq"), ("fn", 1.2, 5.9, 6.4, under)]
    if s == "Pause":
        return [("t", 1.4, 3.8, SMALL, "Pause"), ("t", 1.4, 6.9, SMALL, "Break"), ("fn", 1.4, 4.5, 6.4, under)]
    if "|" in s and len(s) == 3:
        up, low = s.split("|")
        return [("t", 3.4, 3.7, MID, up), ("t", 3.4, 8.3, MID, low)]
    if "/" in s:
        a, b = s.split("/")
        return [("t", 1.4, 3.8, SMALL, a), ("t", 1.4, 6.4, SMALL, b)]
    if s[0] == "F" or s == "Esc":
        return [("t", 2.2, 4.2, SMALL + 0.15, s)]
    if s in ("Ctrl", "Alt", "Alt Gr"):
        return [("t", 4.4, 2.6, SMALL + 0.1, s)]
    return [("t", 1.4, 4.2, SMALL + 0.05, s)]


def legends(a):
    from machines import xpst_keys

    return kb.legends(xpst_keys.layout(), f"{a}/xpst_keys.png", (62, 64, 70), SPEC, xpst_keys.TOP, 10.0, (2048, 1536))


def led_panel():
    """Lock-lamp field, 77 x 23 mm."""
    s = Sheet(77, 23, 16, (214, 211, 203))
    for i, t in enumerate(("Num", "Caps", "Scroll")):
        x = 6.6 + 25.4 * i
        s.rect(x + 0.6, 5.0, x + 4.0, 6.2, (188, 206, 96) if i == 0 else (112, 110, 104))
        s.text(x - 1.6, 11.8, 2.9, t, "Nimbus Sans:bold", INK, wide=1.12)
        s.text(x - 1.6, 15.8, 2.9, "Lock", "Nimbus Sans:bold", INK, wide=1.12)
    return s.done()
