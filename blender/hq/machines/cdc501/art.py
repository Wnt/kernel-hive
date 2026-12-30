"""Printed matter of the CONTROL DATA 501: the name plate, the words on the buttons, the legends inside, forms, colours of small parts.

Letters are drawn as strokes, traced from the plate in figure 10 of 60182700 and the buttons in figure 3 of 60156100.
"""

import math
import random

import art
from machines.gould5000.inart import stack
from machines.ibm3211.art import forms, MORE
from machines.ibm5160.open_art import COLOURS, pack

INK, PALE = (24, 24, 26), (226, 226, 220)
OWN = {
    "cap": (236, 235, 229), "bezel": (158, 160, 160), "line": (146, 149, 149), "plate": (232, 232, 227), "black": (30, 31, 33), "bay": (20, 20, 22),
    "crackle": (38, 39, 42), "card": (188, 164, 112), "pellet": (60, 104, 124), "pellet2": (168, 74, 48), "chassis": (156, 158, 154), "tape": (222, 214, 190),
}  # fmt: skip


def bow(cx, cy, rx, ry, a0, a1, n=12):
    """Arc in units of the letter's box, angles clockwise from the right, y down."""
    a = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in a]


def lobe(x0, x1, y0, y1):
    r = (y1 - y0) / 2
    return [(x0, y0), (x1 - 0.3, y0), *bow(x1 - 0.3, y0 + r, 0.3, r, -90, 90, 8), (x0, y1)]


OVAL = [*bow(0.5, 0.3, 0.5, 0.3, -180, 0), *bow(0.5, 0.7, 0.5, 0.3, 0, 180), (0, 0.3)]
CEE = [*bow(0.5, 0.3, 0.5, 0.3, -10, -180), *bow(0.5, 0.7, 0.5, 0.3, 180, 10)]
ESS = [
    *bow(0.5, 0.26, 0.48, 0.26, -15, -180, 9),
    *bow(0.5, 0.27, 0.48, 0.2, 180, 110, 5),
    *bow(0.5, 0.73, 0.5, 0.25, -70, 0, 5),
    *bow(0.5, 0.74, 0.5, 0.26, 0, 165, 9),
]
GLYPH = {
    "A": [[(0, 1), (0.5, 0), (1, 1)], [(0.2, 0.66), (0.8, 0.66)]], "C": [CEE], "D": [[(0, 0), (0.45, 0), *bow(0.45, 0.35, 0.55, 0.35, -90, 0, 7), *bow(0.45, 0.65, 0.55, 0.35, 0, 90, 7), (0, 1), (0, 0)]],
    "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.48), (0.85, 0.48)]], "F": [[(1, 0), (0, 0), (0, 1)], [(0, 0.48), (0.85, 0.48)]],
    "G": [[*CEE, (1, 0.55), (0.58, 0.55)]], "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.48), (1, 0.48)]], "I": [[(0.5, 0), (0.5, 1)]],
    "J": [[(1, 0), (1, 0.7), *bow(0.5, 0.7, 0.5, 0.3, 0, 180)]], "L": [[(0, 0), (0, 1), (1, 1)]], "M": [[(0, 1), (0, 0), (0.5, 0.72), (1, 0), (1, 1)]], "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]], "O": [OVAL],
    "P": [[(0, 1), *lobe(0, 1, 0, 0.55)]], "R": [[(0, 1), *lobe(0, 1, 0, 0.52)], [(0.5, 0.52), (1, 1)]], "S": [ESS], "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "U": [[(0, 0), (0, 0.7), *bow(0.5, 0.7, 0.5, 0.3, 180, 0), (1, 0)]], "V": [[(0, 0), (0.5, 1), (1, 0)]], "W": [[(0, 0), (0.27, 1), (0.5, 0.1), (0.73, 1), (1, 0)]],
    "Y": [[(0, 0), (0.5, 0.5), (1, 0)], [(0.5, 0.5), (0.5, 1)]], "B": [lobe(0, 0.95, 0, 0.48), [(0, 0), (0, 1)], lobe(0, 1, 0.48, 1)],
    "5": [[(0.92, 0), (0.12, 0), (0.05, 0.44), *bow(0.48, 0.68, 0.5, 0.32, -125, 160)]], "0": [OVAL], "1": [[(0.2, 0.2), (0.55, 0), (0.55, 1)]], ".": [[(0.1, 0.96), (0.1, 1)]],
}  # fmt: skip
NARROW = {"I": 0.3, ".": 0.4, " ": 0.75, "1": 0.7, "W": 1.3, "M": 1.2}


def write(d, s, cx, y, cap, k, ink, w=0.56, gap=0.24, t=0.16, x0=None):
    """Letters `cap` mm high with their tops at y, centred on cx (or from x0); w, gap and t in cap heights. d draws at k pixels a mm."""
    size = [NARROW.get(c, 1) * w for c in s]
    x = cx - cap * (sum(size) + gap * (len(s) - 1)) / 2 if x0 is None else x0
    r = t * cap * k / 2
    for c, wide in zip(s, size, strict=True):
        for line in GLYPH.get(c, []):
            p = [
                ((x + (r / k / cap + q * (wide - 2 * r / k / cap)) * cap) * k, (y + v * (cap - 2 * r / k)) * k + r)
                for q, v in line
            ]
            d.line(p, fill=ink, width=round(2 * r), joint="curve")
            for a, b in (p[0], p[-1]):
                d.ellipse((a - r, b - r, a + r, b + r), fill=ink)
        x += (wide + gap) * cap


def smaller(im, ss):
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def plate(k=10, ss=3):
    """CONTROL DATA in white on black, PRINTER and 501 on white, a thin black line round all: 235 x 29 mm."""
    q = k * ss
    im = art.Image.new("RGB", (235 * q, 29 * q), OWN["plate"])
    d = art.ImageDraw.Draw(im)
    x0, x1, y0, y1 = 4.5, 230.5, 3.6, 24.6
    d.rectangle((x0 * q, y0 * q, x1 * q, y1 * q), outline=INK, width=round(0.7 * q))
    d.rectangle((x0 * q, y0 * q, 130 * q, y1 * q), fill=INK)
    d.line((180.7 * q, y0 * q, 180.7 * q, y1 * q), fill=INK, width=round(0.6 * q))
    at = dict(zip(range(12), (13.7, 23.8, 33.6, 42.4, 51.1, 60.8, 72.0, 0, 85.1, 93.9, 103.6, 112.5), strict=True))
    for i, c in enumerate("CONTROL DATA"):
        write(d, c, 0, 8.2, 11.8, q, PALE, w=0.6 if c in "ACONRD" else 0.53, t=0.2, x0=at[i])
    write(d, "PRINTER", 155.5, 11.6, 4.8, q, (44, 44, 46), w=0.6, gap=0.3, t=0.17)
    write(d, "501", 205.5, 9.6, 9.0, q, (40, 40, 42), w=0.52, gap=0.36, t=0.14)
    return smaller(im, ss)


def clear(w, h, k, ss, tone):
    im = art.Image.new("RGBA", (round(w * k) * ss, round(h * k) * ss), (*tone, 0))
    return im, art.ImageDraw.Draw(im), k * ss


def legend(text, w, h, k=16, ss=3):
    """Words on a button."""
    im, d, q = clear(w, h, k, ss, INK)
    rows = text.split("|")
    for i, s in enumerate(rows):
        write(
            d, s, w / 2, h * 0.53 - 2.35 + (i - (len(rows) - 1) / 2) * 7.4, 4.7, q, (*INK, 255), w=0.46, gap=0.25, t=0.15
        )
    return smaller(im, ss)


def note(rows, w, h, cap, step, k=8, ss=3, swing=None):
    """White words on a dark panel; `swing` = two words at the ends of an arc with an arrow head at each end, left of a knob."""
    im, d, q = clear(w, h, k, ss, PALE)
    ink = (*PALE, 255)
    for i, s in enumerate(rows):
        write(d, s, w / 2, 1 + i * step, cap, q, ink, w=0.56, gap=0.28, t=0.18)
    if swing:
        r, cx, cy = 46, w / 2, h - 41
        a = [math.radians(180 + v) for v in range(-24, 25, 4)]
        pts = [((cx + r * math.cos(t)) * q, (cy + r * math.sin(t)) * q) for t in a]
        d.line(pts, fill=ink, width=round(0.9 * q))
        for (x, y), s in ((pts[-1], 1), (pts[0], -1)):
            d.polygon(
                [(x + 1.0 * q, y - 3.4 * s * q), (x - 1.9 * q, y + 0.6 * s * q), (x + 2.2 * q, y + 1.0 * s * q)],
                fill=ink,
            )
        write(d, swing[0], cx - r + 7, cy - 27, 3.2, q, ink, t=0.18)
        write(d, swing[1], cx - r + 7, cy + 24, 3.2, q, ink, t=0.18)
    return smaller(im, ss)


def scale(k=6):
    """Penetration scale: a pale plate with the slot of its lever and a row of marks."""
    im = art.Image.new("RGB", (42 * k, 176 * k), OWN["plate"])
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((9 * k, 8 * k, 19 * k, 158 * k), 5 * k, fill=(16, 16, 18))
    for i in range(16):
        y = (62 + 6 * i) * k
        d.line((25 * k, y, (32 if i % 5 else 36) * k, y), fill=INK, width=k // 2)
    return im


def drum(k=6):
    """64 rows of raised type in 136 columns: every column has one character all round, mirrored."""
    rows = "0123456789ABCDEFGHIJKLMNOPRSTUVWY"
    im = art.Image.new("RGB", (136 * k, 64 * k), (92, 94, 96))
    d = art.ImageDraw.Draw(im)
    f = art.font("Helvetica:bold", k * 1.05)
    for r in range(64):
        for c in range(136):
            d.text(
                ((c + 0.5) * k, (r + 0.5) * k),
                rows[(r + (c % 2) * 3) % len(rows)],
                font=f,
                fill=(166, 168, 168),
                anchor="mm",
            )
    return im.transpose(art.Image.FLIP_LEFT_RIGHT)


def format_tape(k=5):
    """Loop of punched mylar: eight levels and the smaller feed holes, about 13 in long."""
    im = art.Image.new("RGB", (26 * k, 330 * k), OWN["tape"])
    d, rng = art.ImageDraw.Draw(im), random.Random(5)
    for i in range(66):
        y = (2.5 + 5 * i) * k
        for c in range(9):
            r = 0.6 if c == 3 else 1.0
            if c == 3 or (c > 3 and i % (c - 2) == 0) or rng.random() < 0.06:
                x = (2.6 + 2.6 * c) * k
                d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=(30, 30, 32))
    return im


def artwork(a, lay):
    out = {}
    dec = art.Atlas(2048, 2048)
    pics = {f"key{i}": legend(t, *lay.CAP) for i, (t, _) in enumerate(lay.KEYS)}
    pics |= {f"aux{i}": note([t], 22, 5, 2.8, 5, 12) for i, (t, _, _) in enumerate(lay.AUX)}
    pics["phasing"] = note(["CHARACTER", "PHASING"], 60, 12, 3.6, 5.6)
    pics["tension"] = note(["PAPER TENSION"], 118, 88, 3.6, 5.6, k=5, swing=("INCREASE", "DECREASE"))
    pics["position"] = note(["FORM", "POSITIONING"], 118, 94, 3.6, 5.6, k=5, swing=("RAISE", "LOWER"))
    pics["rewind"] = note(["RIBBON", "REWIND"], 40, 12, 3.6, 5.6)
    pics["side"] = note(["LEFT  RIGHT"], 60, 6, 3.4, 5)
    for n, im in pics.items():
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/cdc501_decals.png")
    tall = max(lay.length(lay.WEB), lay.length(lay.SUPPLY)) + 2
    pics = {
        "plate": plate(),
        "scale": scale(),
        "type": drum(),
        "tape": format_tape(),
        "edge": stack(140, 70),
        "forms": forms(lay.PX1 - lay.PX0, tall),
    }
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE | OWN).items()}
    w = 2560
    at, used = pack(pics, w, 4000)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/cdc501_sheet.png")
    art.Image.new("RGB", (16, 16), (255, 255, 255)).save(f"{a}/cdc501_paper.png")
    art.Image.new("RGBA", (16, 16), (13, 15, 18, 224)).save(f"{a}/cdc501_glass.png")
    return out | {"xt": {"rects": rects, "patch": patch}, "tall": tall}
