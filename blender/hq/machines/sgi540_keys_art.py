"""Legends of the 540's 104-key USB keyboard: light print on slate keys, the layout of SGI's AT-101 board with the three Windows keys."""

import art
import keyboard as kb
from sgi_art import S, TOPCUT, at101_keys

from machines import fuel_marks as marks
from machines.fuel_art import Sign, polys

KEYTONE = (82, 85, 93)
LEGEND = (226, 229, 233)
FACE = "Helvetica Neue:style=Medium"


def flag(d, x, y, s, ink):
    """Windows key: four waving panes."""
    for i in (0, 1):
        for j in (0, 1):
            a, b = x + (0.08 + 0.46 * i) * s, y + (0.06 + 0.46 * j) * s
            q = 0.05 * s
            d.polygon(
                [
                    (a, b + q),
                    (a + 0.4 * s, b - q * (1 - 2 * i)),
                    (a + 0.4 * s, b + 0.4 * s - q * (1 - 2 * i)),
                    (a, b + 0.4 * s + q),
                ],
                fill=ink,
            )


def menu(d, x, y, s, ink):
    w = max(2, round(s * 0.06))
    d.rectangle((x, y, x + 0.8 * s, y + s), outline=ink, width=w)
    for i in range(1, 4):
        d.line((x + 0.18 * s, y + i * 0.25 * s, x + 0.62 * s, y + i * 0.25 * s), fill=ink, width=w)


def layout():
    u = kb.U
    keys = [k for k in at101_keys() if not (abs(k.y - 4 * u) < 1 and k.x < 14.9 * u)]

    def word(s):
        return [("t", 1.1, 3.6, S, s)]

    win = [("fn", 5.2, 3.6, 5.2, flag)]
    x = 0.0
    for w, items in (
        (1.25, word("Ctrl")),
        (1.25, win),
        (1.25, word("Alt")),
        (6.25, []),
        (1.25, word("Alt")),
        (1.25, win),
        (1.25, [("fn", 5.6, 3.4, 5.4, menu)]),
        (1.25, word("Ctrl")),
    ):
        keys.append(kb.Key(x * u, 4 * u, w * u, u, items, "a" if w > 2 else "m", 4, -0.7 if w > 2 else 0.9))
        x += w
    for k in keys:
        if k.y < 0:
            k.y = -1.64 * u
    return keys


def legends(a):
    ks = layout()
    at = art.Atlas(2048, 1024, bg=(*KEYTONE, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (12, 12), KEYTONE))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = [mid] * len(ks)
    for i in sorted(range(len(ks)), key=lambda i: -ks[i].h):
        k = ks[i]
        if k.items:
            rects[i] = at.add(art.keytop(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items, LEGEND, FACE, 7.6, KEYTONE))
    at.im.convert("RGB").save(f"{a}/sgi540_keys.png")
    return {"keys": {"white": mid, "rects": rects}}


def lockplate():
    """Name and lock signs in the upper right corner of the keyboard."""
    out = {}
    q = 30.0 / 61.52
    out["keyword"] = polys([[(x * q, y * q) for x, y in p] for p in marks.WORD], 30.4, 5.1, 24, LEGEND)
    s = Sign(3.0, 3.6, 24, LEGEND, 0.4)
    s.line((0.8, 1.0), (1.6, 0.4), (1.6, 3.2), pen=0.5)
    out["l_num"] = s.done()
    s = Sign(3.0, 3.6, 24, LEGEND, 0.4)
    s.line((0.4, 3.2), (1.5, 0.4), (2.6, 3.2), pen=0.45)
    s.line((0.9, 2.2), (2.1, 2.2), pen=0.4)
    out["l_caps"] = s.done()
    s = Sign(3.0, 3.6, 24, LEGEND, 0.4)
    s.line((1.5, 0.4), (1.5, 3.0), pen=0.4)
    s.line((0.6, 2.1), (1.5, 3.1), (2.4, 2.1), pen=0.4)
    out["l_scroll"] = s.done()
    return out
