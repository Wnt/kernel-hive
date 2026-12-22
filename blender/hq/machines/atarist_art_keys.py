"""Legends of the key caps and function keys of the Atari 1040STF, drawn for atarist_art.artwork."""

import math

import art
from machines.atarist_art import FINK, INK, KEYBG, SS, face, inked, small, textmask

KPPM = 12.0


def star(d, x, y, size, wd, angles):
    """Strokes through one middle: the key pad's asterisk with eight arms, its plus and its minus."""
    for a in angles:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        h, q = size / 2, wd / 2
        d.polygon([(x + c * p - s * r, y + s * p + c * r) for p, r in ((-h, -q), (h, -q), (h, q), (-h, q))], fill=INK)


def keytop(w, h, label):
    k = KPPM * SS
    im = art.Image.new("RGB", (round(w * k), round(h * k)), KEYBG)
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, cap, n="b"):
        px = cap * k * 100 / -face(n, 100).getbbox("H", anchor="ls")[1]
        d.text((x * k, y * k), s, font=face(n, px), fill=INK, anchor="ls")

    if label in ("left", "right", "up", "down"):
        a = {"left": 180, "right": 0, "up": 90, "down": -90}[label]
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        at = lambda u, v: ((4.9 + u * c - v * s) * k, (4.0 - u * s - v * c) * k)  # noqa: E731
        d.line([at(-1.9, 0), at(1.7, 0)], fill=INK, width=round(0.5 * k))
        d.line([at(0.3, 1.5), at(1.9, 0), at(0.3, -1.5)], fill=INK, width=round(0.5 * k), joint="curve")
    elif label == "":
        pass
    elif label in "*+–":
        star(d, 4.5 * k, 4.2 * k, 4.2 * k, 0.55 * k, {"*": (0, 45, 90, 135), "+": (0, 90), "–": (0,)}[label])
    elif len(label) == 1 and label.isalpha():
        t(2.6, 6.6, label, 4.4)
    elif len(label) == 1:
        t(3.2, {".": 4.4}.get(label, 5.6), label, {"(": 3.5, ")": 3.5, "/": 3.7}.get(label, 3.1))
    elif label.startswith("|2|"):
        up, low = label[3], label[4]
        if up == "*":
            star(d, 4.6 * k, 3.7 * k, 3.4 * k, 0.45 * k, (0, 45, 90, 135))
        else:
            t(3.6, 5.0, up, 2.7)
        t(3.6, 11.8, low, 2.7)
    elif label == "@Return":  # on the lower arm of the L
        t(2.4, 22.6, "Return", 2.25)
    else:
        for i, s in enumerate(label.split("\n")):
            t(2.4, 4.4 + i * 3.4, s, 2.25)
    return small(im)


def fkeys(k):
    """F1 to F10: thin cream letters without a ground."""
    return [inked(small(textmask(f"F{i}", 2.1, k)), FINK) for i in range(1, 11)]
