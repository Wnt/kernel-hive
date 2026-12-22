"""Legends of the key caps and function keys of the Atari 1040STF, drawn for atarist_art.artwork."""

import math

import art
from machines.atarist_art import INK, SS, KEYBG, FBG, FINK, Plate, face, small

KPPM = 12.0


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
    elif len(label) == 1 and label.isalpha():
        t(2.6, 6.6, label, 4.4)
    elif len(label) == 1:
        t(3.2, {"*": 8.2, ".": 4.4}.get(label, 5.6), label, {"*": 7.4, "(": 3.5, ")": 3.5, "/": 3.7}.get(label, 3.1))
    elif label.startswith("|2|"):
        up, low = label[3], label[4]
        t(3.6, 5.0, up, 2.7)
        t(3.6, 11.8, low, 2.7)
    elif label == "@Return":  # on the lower arm of the L
        t(2.4, 22.6, "Return", 2.25)
    else:
        for i, s in enumerate(label.split("\n")):
            t(2.4, 4.4 + i * 3.4, s, 2.25)
    return small(im)


def fkeys(k):
    """F1 to F10 on their grey, one strip: 29.4 x 6 mm each."""
    out = []
    for i in range(1, 11):
        p = Plate(8, 4, k, FBG, FINK)
        p.text(0.8, 3.2, f"F{i}", 2.1, "b")
        out.append(p.done())
    return out
