"""Printed matter of the MPF-II, its FSK-MPF keyboard and PS-00A supply. Everything is drawn here with Pillow; the
two Multitech marks are outlines traced by eye from straight photos (mpf2.sources.md). Millimetres, y up.
"""

import math

import art
from machines.mpf2_marks import K, board, hexagon, mpf_ii, wordmark

BRONZE = (74, 56, 40)
WHITE = (226, 226, 222)
LEGEND = (196, 198, 200)
PRINT = (204, 206, 210)
BLACK = (24, 24, 26)
NAVY = (62, 64, 86)
MAROON = (96, 30, 38)
BAR = (112, 43, 37)
PINK = (222, 190, 180)
TAN = (222, 184, 116)
RUST = (190, 98, 70)
SILVER = (196, 193, 184)
KB, KL = 9.0, 11.0  # pixels a millimetre of the red bars and of two big labels; K for the rest

# plain small parts sample a flat patch of the atlas each: fewer draws
SWATCH = {"void": "#060607", "black": "#17171a", "lead": "#141416", "rubber": "#1b1b1c", "key": "#e9e4d0", "reset": "#9a5a2c", "tan": "#b59a70", "board": "#3b3c45",
          "maroon": "#3e2422", "nickel": "#b9b9b6", "gold": "#b99b52", "slate": "#50505f", "white": "#d8d6cc", "screw": "#a5a39c", "ledoff": "#4a1013",
          "lampoff": "#4a1216", "baffle": "#8f8d86", "strip": "#b3b1a5", "sheet": "#8a8883", "dark": "#4f4b45", "tin": "#a9a9a4", "red": "#b02a24"}  # fmt: skip

U = 19.05
R1, R2, R3, R4, R5 = 95.6, 76.4, 57.3, 38.1, 18.9
CW, CD = 8.0, 5.7  # a key of the computer


def small_keys():
    """Keys of the computer: (name, x of the middle, y from the front, width, print above it)."""
    signs = dict(zip("1234567890", "!\"#$%&'()*", strict=True)) | dict(zip("IOPGKL:,.?", ("-", "=", "+", "BELL", "^", "@", ";", "<", ">", "/"), strict=True))
    out = []
    for row, x0, step, y in (("1234567890", -70.9, 14.14, 72.3), ("QWERTYUIOP", -66.8, 14.13, 61.4), ("ASDFGHJKL:", -64.7, 14.16, 50.5), ("ZXCVBNM,.?", -60.6, 14.15, 39.6)):
        out += [(c, x0 + step * i, y, CW, signs.get(c, "")) for i, c in enumerate(row)]
    out.append(("RESET", 70.5, 72.4, CW, "RESET"))
    for n, a, b in (("SHIFT", -75.1, -54.9), ("CONTROL", -49.1, -28.9), ("SPACE", -23.0, -3.2), ("left", 2.6, 10.6), ("right", 14.5, 22.5), ("down", 28.1, 36.1),
                    ("up", 40.3, 48.3), ("RETURN", 53.7, 74.3)):  # fmt: skip
        out.append((n, (a + b) / 2, 28.4, b - a, ""))
    return out


def big_keys():
    """Keys of the FSK-MPF keyboard: (name, x, y from the front, width, word on the red bar)."""
    out = []
    words = "STOP CONT SAVE LOAD RUN LIST PRTON/OFF HC DEL NEW".split() + ["", ""]
    out += [(c, -109.2 + U * i, R1, 13.3, w) for i, (c, w) in enumerate(zip([*"1234567890", "logo", "RESET"], words, strict=True))]
    words = "INVERSE RESTORE REM READ TO STEP RETURN INPUT ON PRINT HTAB HLIN".split()
    out += [(c, -99.9 + U * i, R2, 13.3, w) for i, (c, w) in enumerate(zip([*"QWERTYUIOP", "left", "right"], words, strict=True))]
    out.append(("CTRL", -114.6, R3, 13.3, ""))
    out += [(c, -95.2 + U * i, R3, 13.3, w) for i, (c, w) in enumerate(zip("ASDFGHJKL:", "AT DIM DATA FOR GOTO HOME HPLOT HCOLOR HGR PEEK".split(), strict=True))]
    out.append(("RETURN", 100.8, R3, 23.4, "NORMAL"))
    out.append(("SHIFT", -109.8, R4, 23.4, ""))
    out += [(c, -85.5 + U * i, R4, 13.3, w) for i, (c, w) in enumerate(zip("ZXCVBNM,.?", "DEF FN IF THEN GOSUB NEXT PLOT COLOR GR POKE".split(), strict=True))]
    out.append(("SHIFT", 111.0, R4, 23.4, ""))
    out += [("FIRE", -109.8, R5, 23.4, ""), ("left", -85.5, R5, 13.3, "HTAB"), ("right", -66.5, R5, 13.3, "HLIN"), ("SPACE", 0.4, R5, 107.8, "TEXT"),
            ("down", 67.4, R5, 13.3, "VTAB"), ("up", 86.4, R5, 13.3, "VLIN"), ("FIRE", 111.0, R5, 23.4, "")]  # fmt: skip
    return out


# --- keys -------------------------------------------------------------------------------------


def arrow(b, way, n, w, c, head=1.5, spread=0.8, tail=0.0):
    """Arrow of length n round the middle of the board; `tail` adds the hook of the return key."""
    cx, cy = b.w / 2, b.h / 2
    turn = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}[way]
    at = lambda u, v: (cx + turn[0] * u - turn[1] * v, cy + turn[1] * u + turn[0] * v)  # noqa: E731
    b.line([at(-n / 2, 0), at(n / 2 - head * 0.8, 0)], w, c)
    b.poly([at(n / 2, 0), at(n / 2 - head, spread), at(n / 2 - head, -spread)], c)
    if tail:
        b.line([(cx + n / 2 - w / 2, cy - w / 2), (cx + n / 2 - w / 2, cy + tail)], w, c)


def small_top(name, w):
    b = board(w - 0.7, CD - 0.9)
    cx, cy = b.w / 2, b.h / 2
    if name in ("left", "right", "up", "down"):
        arrow(b, name, 5.8 if name in ("left", "right") else 3.5, 0.3, BLACK)
    elif name == "RETURN":
        arrow(b, "left", 11.0, 0.32, BLACK, 2.2, 0.75, 2.0)
    elif name == "SPACE":
        b.rect(cx - 8.0, cy - 1.45, cx + 8.0, cy + 1.45, BLACK, 0.3)
    elif name in ("SHIFT", "CONTROL"):
        b.text(name, cx, cy - 1.45, 2.95, BLACK, "cond", width=10.1 if name == "SHIFT" else 13.4, gap=0.12)
    elif name in ".:":
        for v in (0,) if name == "." else (-0.85, 0.85):
            b.disc(cx, cy + v, 0.42, 0.42, BLACK)
    elif name == ",":
        b.text(",", cx, cy + 0.1, 4.2, BLACK, "bold")
    else:
        b.text(name, cx, cy - 1.6, 3.2, BLACK, "reg")
    return b.out()


def sign_pic(s):
    if len(s) > 1:
        b = board(10.4, 2.6)
        b.text(s, b.w / 2, 0.25, 2.05, LEGEND, "reg", width=7.7 if s == "BELL" else 9.7, gap=0.1)
        return b.out()
    b = board(3.4, 3.4)
    c = 1.7
    if s in "-+=":
        for v in (-0.5, 0.5) if s == "=" else (0,):
            b.line([(c - 1.05, c + v), (c + 1.05, c + v)], 0.22, LEGEND)
        if s == "+":
            b.line([(c, c - 1.05), (c, c + 1.05)], 0.22, LEGEND)
    elif s in "<>^/":
        p = {"<": [(2.6, 2.6), (0.8, c), (2.6, 0.8)], ">": [(0.8, 2.6), (2.6, c), (0.8, 0.8)], "^": [(0.8, 0.8), (c, 2.6), (2.6, 0.8)], "/": [(0.9, 0.6), (2.5, 2.8)]}[s]
        b.line(p, 0.22, LEGEND)
    else:
        b.text(s, c, {"'": 0.5, '"': 0.5, "*": -0.1, ";": 0.9}.get(s, 0.75), 2.2, LEGEND, "serif" if s in "$&*" else "reg")
    return b.out()


def _suit(b, x, y, n):
    if n == "E":
        b.poly([(x, y + 1.5), (x + 1.3, y), (x, y - 1.5), (x - 1.3, y)], RUST)
    elif n == "T":
        b.disc(x, y, 1.15, 1.35, RUST)
    elif n in "QW":
        k = 1 if n == "Q" else -1
        for u in (-0.6, 0.6):
            b.disc(x + u, y - 0.35 * k, 0.68, 0.68, RUST)
        b.poly([(x - 1.22, y - 0.1 * k), (x, y + 1.55 * k), (x + 1.22, y - 0.1 * k)], RUST)
        if k > 0:
            b.poly([(x - 0.5, y - 1.5), (x + 0.5, y - 1.5), (x, y - 0.2)], RUST)
    else:
        for u, v in ((-0.68, -0.25), (0.68, -0.25), (0, 0.75)):
            b.disc(x + u, y + v, 0.66, 0.66, RUST)
        b.poly([(x - 0.5, y - 1.5), (x + 0.5, y - 1.5), (x, y)], RUST)


BW, BH, BL = 3.1, 3.7, 0.24  # graphics boxes on the keys


def _left_box(b, x, y, n):
    """Rust-red box: card suits, corners and line pieces of the graphics set."""
    b.rect(x - BW / 2, y - BH / 2, x + BW / 2, y + BH / 2, RUST, BL)
    w, h = BW / 2, BH / 2
    ln = lambda *p: b.line([(x + u * w, y + v * h) for u, v in p], BL, RUST)  # noqa: E731
    if n in "QWERT":
        _suit(b, x, y, n)
    elif n == "U":
        ln((-1, -1), (1, 1))
        ln((-1, 1), (1, -1))
    elif n == "J":
        b.disc(x, y, 0.95, 1.2, RUST, BL)
    elif n in "ASZX":
        u, v, arc = {"A": (1, -1, (180, 270)), "S": (-1, -1, (270, 360)), "Z": (1, 1, (90, 180)), "X": (-1, 1, (0, 90))}[n]
        b.disc(x + u * w, y + v * h, 1.75, 1.95, RUST, BL, arc)
    else:
        for p in {"Y": (((-1, 0), (1, 0)), ((0, 0.45), (0, 1)), ((0, -1), (0, -0.45))), "D": (((0, -1), (0, 0), (1, 0)),), "F": (((-1, 0), (0, 0), (0, -1)),),
                  "G": (((-1, 0), (1, 0)), ((0, 0), (0, 1))), "H": (((-1, 0), (1, 0)), ((0, 0), (0, -1))), "C": (((0, 1), (0, 0), (1, 0)),), "V": (((-1, 0), (0, 0), (0, 1)),),
                  "B": (((0, -1), (0, 1)), ((-1, 0), (0, 0))), "N": (((0, -1), (0, 1)), ((0, 0), (1, 0))), "M": (((0, -1), (0, 1)), ((-1, 0), (1, 0)))}[n]:  # fmt: skip
            ln(*p)


def _right_box(b, x, y, n):
    """Tan box: block graphics."""
    w, h = BW / 2, BH / 2
    x0, x1, y0, y1 = x - w, x + w, y - h, y + h
    b.rect(x0, y0, x1, y1, TAN, BL)
    if n in "1234567":
        b.rect(x0, y0, x1, y0 + BH * (0.1, 0.24, 0.4, 0.52, 0.66, 0.82, 0.93)["1234567".index(n)], TAN)
    elif n in "QWERTYU":
        b.rect(x0, y0, x0 + BW * (0.22, 0.36, 0.52, 0.64, 0.78, 0.9, 1.0)["QWERTYU".index(n)], y1, TAN)
    elif n in "ASZX":
        b.poly({"A": ((x0, y0), (x1, y0), (x1, y1)), "S": ((x0, y0), (x1, y0), (x0, y1)), "Z": ((x1, y0), (x1, y1), (x0, y1)), "X": ((x0, y0), (x0, y1), (x1, y1))}[n], TAN)
    elif n in "JM":
        b.line([(x0, y0), (x1, y1)] if n == "J" else [(x0, y1), (x1, y0)], BL, TAN)
    lines = {"F": (0, (0,)), "G": (0, (-0.34, 0.34)), "H": (0.34, (-0.34, 0.34)), "C": (0, ()), "V": (0.4, ()), "B": (0, (-0.34, 0.34)), "N": (-0.3, (-0.34, 0.34))}.get(n)
    if lines:
        v, hs = lines
        if n not in "FG":
            b.line([(x + v * w, y0), (x + v * w, y1)], BL, TAN)
        for q in hs:
            b.line([(x0 if n != "H" else x + v * w, y + q * h), (x1, y + q * h)] if n != "N" else [(x + v * w, y + q * h), (x1, y + q * h)], BL, TAN)


def big_top(name, w):
    """On its own ground, the colour "maroon": see-through print would turn white in the far version."""
    b = board(w - 2.2, 9.8, (62, 36, 34))
    cx, cy = b.w / 2, b.h / 2
    if name in ("left", "right", "up", "down"):
        arrow(b, name, 7.0, 0.95, WHITE, 2.4, 1.55)
    elif name == "logo":
        hexagon(b, cx, cy, 6.4, WHITE, b.void)
    elif len(name) > 1:
        b.text(name, cx, cy - 1.35, 2.7, WHITE, "bold", width={"SPACE": 11.8, "SHIFT": 10.4, "FIRE": 7.9, "RETURN": 14.4, "RESET": 10.8, "CTRL": 9.4}[name])
    else:
        upper = dict(zip("1234567890IOPKL:,.?", "!\"#$%&'()*-=+^@;<>/", strict=True)).get(name)
        plain = upper and not name.isdigit()
        x = cx + (0.7 if plain or name in "890" else -0.2)
        if name in ".:":
            for v in (0,) if name == "." else (0, 2.2):
                b.disc(x, cy - 3.6 + v, 0.5, 0.5, WHITE)
        elif name == ",":
            b.text(",", x, cy - 3.1, 4.4, WHITE, "bold")
        else:
            b.text(name, x, cy - 4.15, 3.15, WHITE, "bold")
        if upper:
            u, v = cx - 3.4, cy + 2.3
            if upper in "-=+":
                for q in (-0.45, 0.45) if upper == "=" else (0,):
                    b.line([(u - 1.0, v + q), (u + 1.0, v + q)], 0.34, WHITE)
                if upper == "+":
                    b.line([(u, v - 1.0), (u, v + 1.0)], 0.34, WHITE)
            elif upper in "<>^/":
                p = {"<": [(0.9, 0.9), (-0.9, 0), (0.9, -0.9)], ">": [(-0.9, 0.9), (0.9, 0), (-0.9, -0.9)], "^": [(-0.85, -0.9), (0, 0.9), (0.85, -0.9)], "/": [(-0.7, -1.3), (0.7, 1.3)]}[upper]
                b.line([(u + p_, v + q) for p_, q in p], 0.34, WHITE)
            else:
                b.text(upper, u, v - {"'": 1.4, '"': 1.4, "*": 2.6, ";": 0.6}.get(upper, 1.2), 2.6, WHITE, "serif" if upper in "$%&#!" else "reg")
        if name in "QWERTYUASDFGHJZXCVBNM":
            _left_box(b, cx - 3.2, cy + 2.3, name)
        if name in "1234567QWERTYUASDFGHJZXCVBNM":
            _right_box(b, cx + 3.2, cy + 2.3, name)
    return b.out()


def bar_pic(word, w):
    """Red bar over a key with the thin red line that runs round it and the black edge of its hole."""
    b = board(w + 1.7, 17.9, k=KB)
    c = b.w / 2
    b.rect(0.06, 0.06, b.w - 0.06, b.h - 0.3, (112, 46, 40), 0.17, 0.9)
    b.rect(0.06, b.h - 4.5, b.w - 0.06, b.h - 0.1, BAR, r=0.6)
    b.rect(0.06, b.h - 4.5, b.w - 0.06, b.h - 2.6, BAR)
    if word:
        cap = 1.75 if "/" in word else 2.05
        b.text(word, c + (0.6 if w < 20 else 0), b.h - 3.35, cap, PINK, "reg", width=min(12.4 if "/" not in word else 13.2, len(word) * 1.88) if len(word) > 2 else None, gap=0.04)
    b.rect(c - w / 2 - 0.35, 0.45, c + w / 2 + 0.35, 13.1, (14, 11, 11), r=1.0)
    return b.out()


# --- plates and labels ---------------------------------------------------------------------------


def brushed(b, seed):
    import numpy as np

    rng = np.random.default_rng(seed)
    w, h = b.im.size
    n = rng.normal(0, 1, w // 6 + 1).repeat(6)[:w] * 5 + rng.normal(0, 1, w // 40 + 1).repeat(40)[:w] * 3
    a = np.asarray(b.im).astype("float32")
    a[..., :3] += n[None, :, None]
    b.im = art.Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
    b.d = art.ImageDraw.Draw(b.im)


def rating_plate():
    """Aluminium plate under the computer. The number itself is left out."""
    b = board(46, 28.4, SILVER)
    brushed(b, 4)
    c = BRONZE
    # the doctor's cap with the mark
    b.poly([(5.3, 25.5), (9.0, 27.0), (12.8, 25.5), (9.0, 24.2)], c)
    b.line([(5.4, 25.4), (4.9, 23.2)], 0.12, c)
    b.poly([(4.7, 23.2), (5.05, 23.2), (4.9, 19.8), (4.4, 19.8)], c)
    hexagon(b, 9.0, 25.0 - 0.7, 3.4, c, SILVER)
    b.text("Micro-Professor", 27.0, 24.85, 1.75, c, "slab", width=24.6, ref="M")
    b.text("HOME COMPUTER", 27.2, 22.0, 1.3, c, "reg", width=17.4, gap=0.12)
    for s, x, y, w, at in (("MODEL NO. MPF-", 1.6, 17.6, 15.4, "l"), ("MEMORY SIZE: 64K", 44.2, 17.6, 18.8, "r"), ("TV SYSTEM: PAL-G,H", 1.6, 15.5, 20.0, "l"), ("CHANNEL NO:    36", 44.2, 15.5, 18.8, "r"),
                           ("USE ONLY THE POWER SUPPLY APPROVED", 1.5, 13.3, 42.6, "l"), ("BY MULTITECH", 1.5, 11.1, 14.2, "l"), ("SERIAL NO.", 1.4, 7.8, 10.6, "l"), ("MADE IN TAIWAN", 44.6, 0.7, 14.2, "r")):  # fmt: skip
        b.text(s, x, y, 1.35, c, "reg", width=w, at=at, gap=0.08)
    for u in (17.6, 18.35):
        b.line([(u, 17.6), (u, 18.95)], 0.16, c)
    for v in (17.62, 18.93):
        b.line([(17.2, v), (18.75, v)], 0.13, c)
    hexagon(b, 3.6, 3.7, 5.8, c, SILVER)
    wordmark(b, "MULTITECH INDUSTRIAL CORPORATION", 7.2, 2.9, 1.75, c, 37.2)
    return b.out()


def caution():
    b = board(45.2, 26, (196, 74, 40))
    rows = (("CAUTION:   THERE IS NO", 21.6), ("SERVICE PARTS INSIDE. IN THE", 18.6), ("EVENT OF DIFFICULTY, NOTIFY THE", 15.6), ("MPF-II MICROPROFESSOR DISTRI-", 12.6), ("BUTOR OR DEALER FOR PROMPT", 9.6),
            ("SERVICE TO BE DONE BY QUALIFI-", 6.6), ("ED SERVICE PEOPLE.", 3.6))  # fmt: skip
    for i, (s, y) in enumerate(rows):
        b.text(s, 3.4, y, 1.75, (238, 214, 196), "bold", width=23.4 if i == 6 else 38.6, at="l", gap=0.08)
    return b.out()


def fsk_plate():
    """Aluminium plate under the FSK-MPF keyboard; its drawing of the computer's left side is a source of this model."""
    b = board(46, 50, SILVER, KL)
    brushed(b, 9)
    c = BRONZE
    b.rect(0.9, 0.9, 45.1, 49.1, c, 0.16)
    for y, w in ((44.9, 0.14), (32.6, 0.3), (29.2, 0.14), (14.0, 0.14), (7.4, 0.14)):
        b.line([(0.9, y), (45.1, y)], w, c)
    b.line([(22.4, 32.6), (22.4, 7.4)], 0.14, c)
    b.text("MODEL NO. FSK-MPF", 23, 45.9, 1.9, c, width=25.5, gap=0.05)
    b.rect(8, 39.2, 37.5, 43.6, c, 0.12)
    b.line([(8, 41.2), (37.5, 41.2)], 0.1, c)
    b.rect(9.6, 39.6, 19.3, 42.0, c, 0.35)
    b.line([(10.4, 40.8), (18.6, 40.8)], 0.14, c)
    for i in range(20):
        b.line([(10.7 + i * 0.4, 40.5), (10.7 + i * 0.4, 41.1)], 0.08, c)
    for x in (22.6, 27.8):
        b.rect(x, 40.2, x + 3.8, 41.0, c)
    b.poly([(28.4, 38.4), (29.7, 39.6), (31.0, 38.4), (30.3, 38.4), (30.3, 37.4), (29.1, 37.4), (29.1, 38.4)], c)
    b.line([(27.6, 37.0), (31.8, 37.0), (31.8, 35.9), (31.2, 35.3), (31.0, 33.4), (28.4, 33.4), (28.2, 35.3), (27.6, 35.9), (27.6, 37.0)], 0.13, c)
    b.text("on FSK-MPF", 11.6, 30.1, 1.6, c, width=14.2, gap=0.04)
    b.text("on MPF-", 32.4, 30.1, 1.6, c, width=8.8, gap=0.04)
    for u in (38.1, 38.9):
        b.line([(u, 30.1), (u, 31.7)], 0.15, c)
    for v in (30.12, 31.68):
        b.line([(37.6, v), (39.4, v)], 0.12, c)
    for s, y, w in (("RETURN", 26.0, 10.4), ("SPACE", 22.6, 8.2), ("CTRL", 19.2, 6.8), ("FIRE", 15.4, 5.8)):
        b.text(s, 8.2, y, 1.75, c, width=w, at="l", gap=0.05)
    for y, h in ((25.6, 2.7), (22.1, 2.7), (18.5, 2.9)):
        b.rect(26.6, y, 41.6, y + h, c, 0.13)
    b.line([(29.6, 26.7), (40.4, 26.7), (40.4, 27.7)], 0.13, c)
    b.poly([(27.8, 26.7), (29.7, 27.1), (29.7, 26.3)], c)
    b.rect(27.8, 22.7, 40.4, 24.2, c, 0.11)
    b.text("CONTROL", 34.1, 18.95, 2.0, c, width=13.4)
    b.rect(31.4, 14.7, 36.8, 17.4, c, 0.13)
    b.disc(34.1, 16.05, 0.32, 0.32, c)
    hexagon(b, 3.9, 10.7, 4.6, c, SILVER)
    b.text("(FOR DECORATION ONLY)", 14.4, 11.4, 1.05, c, width=15.6)
    b.text("----NO FUNCTION----", 14.4, 9.0, 1.05, c, width=14.6)
    b.line([(26.6, 10.6), (41.0, 10.6)], 0.12, c)
    b.text("SERIAL NO. F", 2.4, 3.3, 1.9, c, width=20.4, at="l", gap=0.05)
    return b.out()


def front_mark():
    b = board(16.2, 17.4)
    hexagon(b, 8.1, 10.9, 12.8, WHITE)
    wordmark(b, "MULTITECH", 0.4, 0.5, 2.7, WHITE, 15.4)
    return b.out()


def tri_hex():
    """Red, green and blue hexagons with silver rims."""
    b = board(20.8, 19.4)
    r, g = 5.35, 0.45
    dx, dy = r * math.cos(math.pi / 6) + g / 2, 1.5 * r + g * 0.87
    for x, y, c in ((10.4, 19.1 - r, (150, 34, 40)), (10.4 - dx, 19.1 - r - dy, (58, 142, 76)), (10.4 + dx, 19.1 - r - dy, (40, 74, 150))):
        for q, col in ((r, (206, 206, 200)), (r - 0.75, c)):
            b.poly([(x + q * math.sin(math.pi / 3 * i), y + q * math.cos(math.pi / 3 * i)) for i in range(6)], col)
    return b.out()


def psu_front():
    b = board(20, 25.2)
    hexagon(b, 10.0, 15.6, 14.6, WHITE)
    wordmark(b, "MULTITECH", 0.4, 1.4, 3.4, WHITE, 19.2)
    return b.out()


def psu_rear():
    b = board(66, 42, k=KL)
    c = (214, 212, 206)
    t = lambda s, x, y, cap, w, at="l", f="bold": b.text(s, x, y, cap, c, f, width=w, at=at, gap=0.06)  # noqa: E731
    t("Multitech", 8, 36.4, 3.3, 22, f="slant")
    t("AC Adaptor", 32, 36.4, 2.1, 16.4)
    t("Model Number : PS-00A", 7.4, 31.8, 1.9, 34)
    t("Input Rating : 43W  ~220V 50Hz", 7.4, 27.2, 1.9, 48)
    for i, q in enumerate("SDFN"):
        x = 25.5 + i * 6.3
        b.disc(x, 22.4, 2.35, 2.35, c, 0.3)
        b.text(q, x, 21.2, 2.3, c, "bold")
    b.rect(48.6, 20.1, 53.2, 24.7, c, 0.3)
    b.rect(49.7, 21.2, 52.1, 23.6, c, 0.3)
    t("Output Rating : +5V", 2.6, 16.6, 1.9, 29.6)
    t("-5V    100mA", 27.0, 13.0, 1.9, 21)
    t("+12V  250mA", 26.4, 9.4, 1.9, 21.8)
    t("3A", 42.4, 16.6, 1.9, 3.4)
    t("Serial Number :", 2.6, 6.4, 1.9, 20)
    t("MADE IN TAIWAN", 20.0, 1.0, 1.9, 24)
    return b.out()


def power_face():
    """Nine-way inlet, dark pins: five over four."""
    b = board(14.4, 7.2, (9, 9, 11))
    for n, y in ((5, 5.0), (4, 2.2)):
        for i in range(n):
            x = b.w / 2 + (i - (n - 1) / 2) * 2.8
            b.disc(x, y, 0.62, 0.62, (74, 73, 72))
            b.disc(x - 0.1, y + 0.15, 0.25, 0.25, (120, 118, 114))
    return b.out()


def cells():
    """Half of the cartridge socket's mating face: 25 cells with a contact in each. The card slot is below the picture."""
    b = board(66.0, 3.3, (70, 70, 86))
    for i in range(25):
        x = 33 + (i - 12) * 2.54
        b.rect(x - 0.85, 0, x + 0.85, 2.7, (7, 7, 9))
        b.rect(x - 0.36, 0, x + 0.36, 1.9, (128, 108, 66))
        b.rect(x - 0.36, 0.25, x + 0.36, 0.8, (214, 190, 130))
    return b.out()


def emboss(h):
    """The mark moulded into black plugs: outline only, slightly lighter than the plastic."""
    b = board(h * 0.95, h)
    x, y, s, c = b.w / 2, b.h / 2, h / 2 - 0.2, (62, 62, 66)
    p = [(x + s * 0.857 * u, y + s * v) for u, v in ((0, 1), (1, 0.49), (1, -0.49), (0, -1), (-1, -0.49), (-1, 0.49), (0, 1))]
    b.line(p, 0.3, c)
    s *= 0.74
    b.line([(x - s * 0.55, y - s * 0.5), (x - s * 0.55, y - s * 0.1), (x - s * 0.7, y - s * 0.1), (x - s * 0.66, y + s * 0.4), (x - s * 0.35, y + s * 0.72), (x + s * 0.3, y + s * 0.74), (x + s * 0.66, y + s * 0.35),
            (x + s * 0.68, y - s * 0.5), (x - s * 0.55, y - s * 0.5)], 0.22, c)  # fmt: skip
    b.text("P", x + s * 0.2, y - s * 0.35, s * 0.72, c, "serifb")
    b.text("µ", x - s * 0.27, y - s * 0.24, s * 0.5, c, "ital")
    return b.out()


def artwork(a, tv, tv_swatch):
    pics = {n: (p, h) for n, (p, h) in tv.items()}

    def put(name, pic, k=K):
        pics[name] = (pic, pic.height / k)

    for i, (n, _, _, w, up) in enumerate(small_keys()):
        if n != "RESET":
            put(f"s{i}", small_top(n, w))
        if up:
            put(f"p{i}", sign_pic(up))
    for i, (n, _, _, w, word) in enumerate(big_keys()):
        put(f"b{i}", big_top(n, w))
        put(f"r{i}", bar_pic(word, w), KB)
    b = board(51.6, 5.2)
    b.text("Micro-Professor", 0.2, 0.4, 4.35, NAVY, "slab", width=51.2, at="l", ref="M")
    put("name", b.out())
    b = board(15.6, 2.5)
    mpf_ii(b, 0.15, 0.1, 15.3, 2.3, NAVY)
    put("mpf", b.out())
    b = board(29, 5.4)
    wordmark(b, "MULTITECH", 0.2, 0.2, 4.9, MAROON, 28.6)
    put("multitech", b.out())
    b = board(38.2, 3.4)
    b.text("MPF-", 0.1, 0.2, 2.75, BLACK, "reg", width=10.4, at="l")
    for u in (12.35, 13.5):
        b.rect(u - 0.33, 0.2, u + 0.33, 2.95, BLACK)
    for v in (0.2, 2.65):
        b.rect(11.3, v, 14.5, v + 0.3, BLACK)
    b.text("KEYBOARD", 38.0, 0.2, 2.75, BLACK, "reg", width=21.0, at="r")
    put("kbname", b.out())
    for s, w in (("POWER", 9.8), ("TV", 3.5), ("EAR", 5.5), ("MIC", 5.0), ("MONITOR", 13.4)):
        b = board(w + 0.6, 2.6)
        b.text(s, b.w / 2, 0.2, 2.2, PRINT, "reg", width=w, gap=0.06)
        put(s, b.out())
    for s, w in (("CARTRIDGE", 12.7), ("PRINTER", 10.0), ("R.C.B.", 5.4)):
        b = board(w + 0.6, 2.2)
        b.text(s, b.w / 2, 0.2, 1.8, BLACK, "reg", width=w, gap=0.06)
        put(s, b.out())
    b = board(1.9, 1.9)
    b.poly([(0.05, 0.95), (1.8, 1.85), (1.8, 0.05)], BLACK)
    put("tri", b.out())
    b = board(13, 3.2)
    b.text("PS-00A", 0.2, 0.3, 2.5, WHITE, "reg", width=12.4, at="l", gap=0.06)
    put("ps", b.out())
    for n, f in (("rating", rating_plate), ("caution", caution), ("fsk", fsk_plate), ("front", front_mark), ("hexes", tri_hex), ("psu_front", psu_front), ("psu_rear", psu_rear),
                 ("power", power_face), ("cells", cells)):  # fmt: skip
        put(n, f(), KL if n in ("psu_rear", "fsk") else K)
    put("emboss", emboss(11.0))
    put("embossdc", emboss(7.5))
    at = art.Atlas(4096, 2560, pad=6)
    out = {"swatch": {}}
    for n, c in {**SWATCH, **tv_swatch}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/mpf2_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    return out
