"""Legends of the AnyKey keyboard: `legend(code)` gives the items of art.keytop for one cap. Sources: gateway.sources.md."""

import math

import art

LET, NUM, SMALL = 4.5, 3.8, 2.4  # height of the capitals, mm, measured against the key pitch
MARKS = "~`_-—+=:;\"'<>,.?/|\\"  # printed heavier than the letters and digits


def heavy(c):
    def fn(d, x, y, s, ink):
        d.text((x, y), c, font=art.font("Helvetica:bold", s * 1.36), fill=ink, anchor="ls")

    return fn


def star(d, x, y, s, ink):
    for a in (90, 30, 150):
        u = (math.cos(math.radians(a)) * s / 2, math.sin(math.radians(a)) * s / 2)
        d.line((x - u[0], y - u[1], x + u[0], y + u[1]), fill=ink, width=round(s * 0.15))


def dash(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=round(s * 0.17))


def plus(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=round(s * 0.13))
    d.line((x + s / 2, y - s / 2, x + s / 2, y + s / 2), fill=ink, width=round(s * 0.13))


def hollow_up(d, x, y, s, ink):
    q = ((0.5, 0), (1, 0.45), (0.74, 0.45), (0.74, 1.15), (0.26, 1.15), (0.26, 0.45), (0, 0.45))
    p = [(x + a * s, y + b * s) for a, b in q]
    d.line([*p, p[0], p[1]], fill=ink, width=round(s * 0.11), joint="curve")


def line_arrow(way):
    def fn(d, x, y, s, ink):
        ux, uy = way
        n = math.hypot(ux, uy)
        ux, uy = ux / n, uy / n
        w = max(1, round(s * 0.1))
        tip = (x + ux * s, y + uy * s)
        d.line((x, y, x + ux * s * 0.7, y + uy * s * 0.7), fill=ink, width=w)
        b = (x + ux * s * 0.55, y + uy * s * 0.55)
        d.polygon([tip, (b[0] - uy * s * 0.2, b[1] + ux * s * 0.2), (b[0] + uy * s * 0.2, b[1] - ux * s * 0.2)], fill=ink)

    return fn


def tab_arrows(d, x, y, s, ink):
    w = round(s * 0.07)
    for yy, x0, x1 in ((y, x + s, x), (y + s * 1.0, x, x + s)):
        line_arrow((x1 - x0, 0))(d, x0, yy, s, ink)
        d.line((x1, yy - s * 0.17, x1, yy + s * 0.17), fill=ink, width=w)


def ret(d, x, y, s, ink):
    line_arrow((-1, 0))(d, x + s, y, s, ink)
    d.line((x + s, y + 1, x + s, y - s * 0.4), fill=ink, width=round(s * 0.1))


def bar(d, x, y, s, ink):
    """The raised homing mark."""
    d.rounded_rectangle((x, y, x + s, y + s * 0.4), radius=s * 0.2, outline=ink, width=max(1, round(s * 0.12)))


def windows(d, x, y, s, ink):
    """The flying window: four panes with the trail of blocks to the left."""
    w = max(1, round(s * 0.05))
    x0 = x + s * 0.42
    d.rectangle((x0, y, x + s, y + s * 0.62), outline=ink, width=w)
    d.line(((x0 + x + s) / 2, y, (x0 + x + s) / 2, y + s * 0.62), fill=ink, width=w)
    d.line((x0, y + s * 0.31, x + s, y + s * 0.31), fill=ink, width=w)
    for j in range(5):
        for i in range(3):
            a, b = x0 - s * (0.12 + 0.13 * i), y + s * (0.03 + 0.125 * j)
            d.rectangle((a, b, a + s * (0.08 - 0.018 * i), b + s * 0.05), fill=ink)


def menu(d, x, y, s, ink):
    w = max(1, round(s * 0.05))
    d.rectangle((x, y, x + s * 0.72, y + s * 0.6), outline=ink, width=w)
    d.rectangle((x, y, x + s * 0.72, y + s * 0.14), fill=ink)
    for i in range(3):
        d.line((x + s * 0.1, y + s * (0.24 + 0.11 * i), x + s * 0.6, y + s * (0.24 + 0.11 * i)), fill=ink, width=w)
    d.polygon([(x + s * 0.55, y + s * 0.3), (x + s * 0.55, y + s * 0.8), (x + s * 0.68, y + s * 0.66), (x + s * 0.88, y + s * 0.66)], fill=ink)


WAYS = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1), "ul": (-1, -1), "ur": (1, -1), "dl": (-1, 1), "dr": (1, 1)}


def legend(s):
    """Items for one keycap (top 12.8 x 14.6 mm on a square key), from a short code. Places are read off the photos as
    fractions of the cap's top."""
    if s == "TAB":
        return [("t", 2.3, 8.3, 2.2, "Tab"), ("fn", 7.6, 4.4, 6.2, tab_arrows)]
    if s == "SHIFT":
        return [("fn", 1.8, 4.2, 3.3, hollow_up), ("t", 5.8, 7.6, 2.5, "Shift")]
    if s == "ENTER":
        return [("t", 3.8, 8.4, 2.6, "Enter"), ("fn", 14.0, 7.6, 5.0, ret)]
    if s == "BACK":
        return [("fn", 1.8, 7.4, 5.0, line_arrow((-1, 0))), ("t", 8.0, 8.4, 2.4, "Backspace")]
    if s == "WIN":
        return [("fn", 2.4, 3.6, 6.4, windows)]
    if s == "MENU":
        return [("fn", 3.8, 3.2, 7.2, menu)]
    if s == "PLUS":
        return [("fn", 2.5, 16.5, 3.6, plus)]
    if s == "PADENTER":
        return [("t", 3.4, 17.2, 2.65, "Enter")]
    if s in ("Ctrl", "Alt"):
        return [("t", 1.8, 7.0, 2.6, s)]
    if s == "Caps Lock":
        return [("t", 1.6, 8.6, 2.5, s)]
    if s.startswith("go:"):
        u, z = WAYS[s[3:]], 5.2
        n = math.hypot(*u)
        return [("fn", 5.2 - u[0] / n * z / 2, 6.2 - u[1] / n * z / 2, z, line_arrow(u))]
    if s.startswith("num:"):
        n, t = s[4:].split("|")
        it = [("t", 1.5, 6.4, NUM, n)] if n != "." else [("fn", 1.9, 4.6, NUM, heavy("."))]
        if t in WAYS:
            u = WAYS[t]
            it.append(("fn", 3.4 - u[0] * 1.7, 10.4 - u[1] * 1.7, 3.4, line_arrow(u)))
        elif t == "bar":
            it.append(("fn", 5.0, 11.2, 3.2, bar))
        elif t:
            it.append(("t", 0.6 if n != "." else 1.6, 12.2, 2.65, t))
        return it
    if len(s) == 1:
        if s in "/*-":
            return [{"/": ("fn", 2.2, 9.6, 3.4, heavy("/")), "*": ("fn", 3.4, 8.0, 2.9, star), "-": ("fn", 2.8, 8.0, 2.6, dash)}[s]]
        it = [("t", 1.2, 6.4, LET, s)]
        return [*it, ("fn", 5.2, 11.2, 3.2, bar)] if s in "FJ" else it
    if "\n" in s:
        a = s.split("\n")
        if len(a[0]) == 1:
            return [("fn", 1.9, y, NUM, heavy(c)) if c in MARKS else ("t", 1.8, y, z, c) for c, y, z in ((a[0], 5.6, 3.4), (a[1], 11.4, NUM))]
        if len(a) == 3:  # the function row: last line lower and smaller
            return [("t", 0.9, y, z, t) for t, y, z in zip(a, (4.8, 7.8, 11.4), (2.05, 2.05, 1.8), strict=True) if t]
        z = 2.5 if a[0] == "Num" else 2.3 if a[0] == "Page" else 2.1
        return [("t", 1.0, y, z, t) for t, y in zip(a, (6.3, 10.2), strict=True)]
    return [("t", 1.8 if s[0] == "F" else 1.4, 8.4, SMALL if s[0] == "F" else 2.15, s)]
