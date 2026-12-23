"""Printed matter for the inside of the Compaq Deskpro 386s/20: the system board, chip tops, connector tops. One opaque atlas,
`dp_inside.png`, serves every small inner part. The board is drawn from the places in deskpro386_layout.py: the broad bundles of
tracks, the fields of copper dots, the white lines and the words follow the two photos; the fine tracks and the small parts
between the chips are drawn in the manner of the real ones. Barcodes and numbers of single machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import deskpro386_inlabels as labels
from machines import deskpro386_layout as lay
from machines import deskpro386_mark as mark
from machines.gateway_labels import HEAVY, SANS, Draft
from machines.ibm5160_open_art import mix, pack

Image, ImageDraw = art.Image, art.ImageDraw
BASE, DIM, COPPER, DOT, TIN, SILK = (
    (52, 50, 51),
    (104, 92, 86),
    (176, 126, 98),
    (198, 138, 104),
    (196, 197, 192),
    (216, 216, 210),
)
COLOURS = {
    **PATCHES, "chip": (42, 41, 42), "edge": (92, 96, 62), "isa": (30, 29, 30), "simm": (222, 212, 178), "brown": (92, 72, 58), "browndark": (56, 44, 36), "blue": (34, 88, 190), "bluedark": (16, 44, 110),
    "white": (232, 232, 226), "nylon": (226, 220, 190), "tant": (44, 44, 46), "silver": (188, 192, 194), "cream": (224, 210, 164), "yellow": (218, 150, 40), "bead": (74, 72, 72), "orange": (206, 92, 56),
    "zinc": (160, 165, 167), "zincdark": (122, 127, 129), "dull": (112, 114, 112), "steel": (200, 203, 203), "gilt": (206, 170, 90), "wblack": (28, 28, 30), "wwhite": (222, 218, 204), "wviolet": (122, 76, 160),
    "wred": (188, 40, 36), "wcream": (214, 206, 178), "fan": (30, 30, 32), "blade": (40, 40, 43), "hole": (8, 8, 9), "pcb": (24, 92, 62), "cardblue": (30, 104, 196), "magnet": (170, 170, 166), "speaker": (150, 116, 90),
    "fdsteel": (176, 172, 160), "fdblack": (34, 34, 36), "shadow": (72, 75, 77), "guide": (24, 24, 26), "maroon": (74, 40, 36), "warm": (206, 200, 184),
}  # fmt: skip


def back_board(k=2.4):
    """Solder side: joints in their true places, tracks invented (no photo)."""
    p = Draft(*lay.BOX, k, BASE)
    rng = random.Random(112685)
    pins = lay.through()
    for _ in range(300):
        x, y, n, s = rng.uniform(4, 262), rng.uniform(6, 312), rng.choice((1, 2, 3, 5, 8)), rng.choice((-1, 1))
        ln, c = rng.uniform(10, 80), rng.uniform(3, 14) * rng.choice((-1, 1))
        ln = ln if c > 0 else -ln
        for i in range(n):
            o, q = i * 1.27, [(0, 0), (c, s * c), (c + ln, s * c)]
            pts = [p.xy(x + u, y + v + o) if abs(ln) > 40 else p.xy(x + v + o, y + u) for u, v in q]
            p.d.line(pts, fill=mix(BASE, COPPER, 0.55), width=1)
    for x, y in pins:
        p.dot(x, y, 0.8, TIN)
    for a, h in lay.SCREWED + lay.RINGS:
        p.dot(a, h, 4.6, TIN)
        p.dot(a, h, 2.0, (10, 10, 10))
    return p.im.transpose(Image.FLIP_LEFT_RIGHT)


def leads(p, rng, places, out, colour=DIM):
    """From each leg a short track to a plated hole: `places` = (a, h, way a, way h)."""
    for a, h, da, dh in places:
        ln = rng.choice(out)
        if not ln:
            continue
        side = rng.choice((-1, 0, 0, 1)) * min(ln, 1.27)
        b, c = a + da * ln + dh * side, h + dh * ln + da * side
        tint = mix(BASE, colour, rng.uniform(0.6, 1))
        p.d.line(
            [p.xy(a, h), p.xy(b - da * abs(side), c - dh * abs(side)) if side else p.xy(a, h), p.xy(b, c)],
            fill=tint,
            width=2,
        )
        p.dot(b, c, 0.4, TIN)


def round_legs(a, h, w, t, nx, ny, reach):
    px, py = (w - 1.6) / (nx - 1), (t - 1.6) / (ny - 1)
    for s in (-1, 1):
        for i in range(nx):
            yield a + (i - (nx - 1) / 2) * px, h + s * (t / 2 + reach), 0, s, px
        for i in range(ny):
            yield a + s * (w / 2 + reach), h + (i - (ny - 1) / 2) * py, s, 0, py


def curve(p, pts, n, step, fill, width):
    """Parallel tracks along a bent line."""
    for i in range(n):
        o = (i - (n - 1) / 2) * step
        out = []
        for j, (x, y) in enumerate(pts):
            (x0, y0), (x1, y1) = pts[max(j - 1, 0)], pts[min(j + 1, len(pts) - 1)]
            d1, d2 = (x - x0, y - y0), (x1 - x, y1 - y)
            l1, l2 = math.hypot(*d1) or 1, math.hypot(*d2) or 1
            nx = -(d1[1] / l1 + d2[1] / l2)
            ny = d1[0] / l1 + d2[0] / l2
            u = max(nx * nx + ny * ny, 0.4)
            f = 2 / u if d1 != (0, 0) and d2 != (0, 0) else 1 / math.sqrt(u)
            out.append(p.xy(x + nx * o * f, y + ny * o * f))
        p.d.line(out, fill=fill, width=width, joint="curve")


def main_board(k=7.0):
    p = Draft(*lay.BOX, k, BASE)
    rng = random.Random(112684)
    pads = []
    for a, h, _ln, wide, n, turn, *_ in [*lay.SOIC, *((*q[:6], "", "") for q in lay.SOIC_EMPTY)]:
        for x, y in lay.legs(a, h, n, wide + 1.4, turn):
            da, dh = ((1 if x > a else -1), 0) if turn else (0, (1 if y > h else -1))
            pads.append((x, y, da, dh, 1.27))
    for a, h, w, t, nx, ny, _ in lay.QFP:
        pads += round_legs(a, h, w, t, nx, ny, 1.4)
    for a, h, w, n, _ in lay.BUMPER:
        pads += round_legs(a, h, w - 1, w - 1, n, n, 1.9)
    for a, h, w, n, _ in lay.PLCC:
        pads += round_legs(a, h, w, w, n, n, 0.9)
    # fine tracks that wander between the chips
    spots = [q[:2] for q in pads]
    for _ in range(330):
        (x, y), n = rng.choice(spots), rng.choice((1, 1, 2, 2, 3, 4))
        c, ln, sx, sy = rng.uniform(1.5, 7), rng.uniform(5, 26), rng.choice((-1, 1)), rng.choice((-1, 1))
        pts = (
            [(x, y), (x + sx * c, y + sy * c), (x + sx * (c + ln), y + sy * c)]
            if rng.random() < 0.5
            else [(x, y), (x + sx * c, y + sy * c), (x + sx * c, y + sy * (c + ln))]
        )
        curve(p, pts, n, 0.8, mix(BASE, DIM if rng.random() < 0.75 else COPPER, rng.uniform(0.5, 0.95)), 2)
    for pts, n, step, bright in lay.RUNS:
        curve(p, pts, n, step, COPPER if bright else mix(BASE, COPPER, 0.6), 3 if bright else 2)
    for a0, h0, a1, h1 in lay.DOTS:
        nx, ny = max(1, round((a1 - a0) / 2)), max(1, round((h1 - h0) / 2))
        for x, y in lay.grid((a0 + a1) / 2, (h0 + h1) / 2, nx, ny, 2.0, 2.0):
            p.rect(x, y, 1.45, 1.45, DOT)
    taken = (
        [(a, h, wide + 6, ln + 3) for a, h, ln, wide, *_ in lay.SOIC]
        + [(a, h, w + 8, t + 8) for a, h, w, t, *_ in lay.QFP]
        + [(a, h, s + 8, s + 8) for a, h, s, *_ in lay.PLCC + lay.BUMPER]
    )
    taken += (
        [(a, 234, 12, 145) for a in lay.ISA_A]
        + [(a, 72, 8, 122) for a in (*lay.SIMM_A, lay.MEMSLOT[0] + 3)]
        + [(36, 312, 22, 14), (18, 28, 38, 38), (18, 78, 28, 28), (80, 90, 14, 90)]
    )
    for _ in range(520):  # rows of plated holes in the open areas
        a, h, n, up = rng.uniform(6, 262), rng.uniform(6, 312), rng.choice((1, 1, 2, 3, 4, 6)), rng.random() < 0.5
        for i in range(n):
            x, y = (a, h + 1.6 * i) if up else (a + 1.6 * i, h)
            if not any(abs(x - u) < w / 2 and abs(y - v) < t / 2 for u, v, w, t in taken):
                p.dot(x, y, 0.4, TIN)
    leads(p, rng, [q[:4] for q in pads], (0, 1.6, 2.4, 3.2, 3.2, 4.2))
    for a, h, w, t, *_ in [
        *lay.QFP,
        *((a, h, s, s) for a, h, s, *_ in lay.PLCC + lay.BUMPER),
    ]:  # a band of plated holes round the big chips
        for x, y, da, dh, _ in round_legs(a, h, w, t, 11, 11, 5.2):
            if rng.random() < 0.7:
                p.dot(x + da * rng.uniform(-0.7, 0.7), y + dh * rng.uniform(-0.7, 0.7), 0.4, TIN)
    for a, h, ln, wide, *_ in lay.SOIC:
        for x, y in lay.legs(a, h, max(3, int(ln / 2.6)), wide + rng.uniform(7, 9), 90, 2.6):
            p.dot(x, y, 0.4, TIN)
    for a, h, w, t, *_ in lay.QFP:
        p.rect(a, h, w + 0.6, t + 0.6, mix(BASE, (0, 0, 0), 0.4))
    for x, y, da, _dh, pitch in pads:
        p.rect(x, y, *((1.7, pitch * 0.5) if da else (pitch * 0.5, 1.7)), TIN)
    for x, y in lay.through():
        p.dot(x, y, 0.62, TIN)
    for a, h in lay.PINHOLES:
        p.dot(a, h, 1.5, TIN)
        p.dot(a, h, 0.7, (10, 10, 10))
    for a, h in lay.SCREWED + lay.RINGS:
        p.dot(a, h, 5.0, TIN)
        p.dot(a, h, 2.2, (12, 12, 12))
    white(p)
    return p.im


def white(p):
    k = p.k
    for pts in lay.FRAMES:
        p.d.line([p.xy(*q) for q in pts], fill=SILK, width=3)
    for a, h, s, mm, turn in lay.SILK:
        p.words(a, h, s, mm, SILK, turn)
    for a, h, ln, _wide, *_, ref in lay.SOIC:
        p.words(a, h - ln / 2 - 1.7, ref, 1.5, SILK)
    for a, h, w, t in (
        (84.2, 88, 5.4, 24),
        (80.0, 92, 5.0, 26),
        (76.4, 86, 4.0, 14),
        (84, 48, 7.6, 40),
        (76.6, 40, 2.6, 30),
    ):  # stickers of the maker, blank
        p.rect(a, h, w, t, (220, 221, 214))
    for (a, h), s in (((145, 154.6), "tri"), ((104, 150), "hex"), ((117, 147.6), "round")):
        n = {"tri": 3, "hex": 6, "round": 24}[s]
        r = 5.4 if s == "tri" else 4.0
        pts = [p.xy(a + r * math.cos(2 * math.pi * i / n), h + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
        p.d.line(pts, fill=SILK, width=4)
    p.d.line([p.xy(*q) for q in (*lay.TEXAS, lay.TEXAS[0])], fill=SILK, width=3)
    # the maker's name, upright beside the memory socket
    n = round(4.0 * k)
    size = (round(n * 4.7), n + 6)
    logo = mark.mask(size, mark.COMPAQ, 2, 2, n).rotate(90, expand=True)
    x, y = p.xy(46, 47)
    p.im.paste(Image.new("RGB", logo.size, SILK), (round(x - logo.width / 2), round(y - logo.height / 2)), logo)


# --- chips ----------------------------------------------------------------------------------

LIGHT, FAINT = (200, 200, 196), (142, 138, 132)
TI = "TI"
PRINT = {  # key: width, height, turn, lines (a, h from the lower left corner of the upright print, words, mm, colour)
    "vga": (28, 28, 0, [(11.5, 15.8, "(M)  USA", 1.7, LIGHT), (4.8, 13, "SC38KG015HK01", 1.7, LIGHT), (7.8, 10.6, "121187-002", 1.7, LIGHT), (4.2, 8.2, "© MOTOROLA 1990", 1.7, LIGHT)]),
    "gate": (28, 28, 90, [(4, 14.4, "JAPAN", 1.3, FAINT), (4, 12.4, "114687-002", 1.3, FAINT), (4, 10.4, "© COMPAQ 1989", 1.3, FAINT)]),
    "b81": (14, 20, 90, [(3.8, 6.9, TI, 1.9, LIGHT), (6.2, 8.2, "114686-001", 1.4, LIGHT), (5.0, 5.4, "© COMPAQ 1989", 1.35, LIGHT)]),
    "b28": (14, 20, 90, [(3.8, 6.9, TI, 1.9, LIGHT), (6.2, 8.2, "114916-002", 1.4, LIGHT), (5.0, 5.4, "© COMPAQ 1989", 1.35, LIGHT)]),
    "b29": (14, 20, 90, [(5, 9.0, "JAPAN", 1.5, FAINT), (5, 6.6, "114945-005", 1.4, FAINT), (5, 2.6, "© COMPAQ 1989", 1.3, FAINT)]),
    "cf95": (28, 28, 90, [(4, 10.8, TI, 2.4, LIGHT), (7.4, 13.6, "114685-001", 1.7, LIGHT), (6.6, 10.6, "© COMPAQ 1989", 1.7, LIGHT), (7.4, 7.6, "CF95860PC", 1.7, LIGHT)]),
    "lsi": (14, 20, 90, [(4.2, 7.8, "LSI LOGIC", 2.05, LIGHT), (4.2, 5.6, "© COMPAQ", 1.1, FAINT)]),
    "appian": (18, 18, 180, [(4, 4.6, "APPIAN", 1.7, LIGHT), (2.4, 10.4, "ADI/ZHA", 1.3, FAINT)]),
    "cpu": (18, 18, 180, [(3.2, 2.7, "intel", 4.0, (228, 228, 222)), (3.0, 13.8, "i386 SX", 2.1, (226, 226, 220))]),
    "dac": (16.6, 16.6, 90, [(3.4, 9.4, "Bt", 5.0, LIGHT), (3.4, 6.9, "Bt478", 1.2, FAINT)]),
    "plcc": (16.6, 16.6, 0, []),
    "fdc": (24.2, 24.2, -90, [(4, 18.2, "N", 2.4, FAINT), (4, 14.6, "FC477AV+1", 2.1, FAINT), (4, 9.6, "© (M) NSC 1991", 1.7, FAINT)]),
    "soj": (9.2, 24, 90, [(6, 5.2, "TC514256", 1.2, FAINT)]),
    "clock": (34.6, 18.4, 180, [(3, 5.2, "DALLAS", 3.2, (214, 214, 208)), (3, 1.8, "DS1287", 1.8, (196, 196, 190))]),
}  # fmt: skip


def chip(key, k=11):
    w, t, turn, rows = PRINT[key]
    body = (54, 53, 54) if key in ("vga", "plcc") else (43, 42, 43)
    u, v = (t, w) if turn % 180 else (w, t)
    p = Draft(0, 0, u, v, k, body)
    for a, h in ((2.6, 2.6), (u - 2.6, 2.6), (2.6, v - 2.6), (u - 2.6, v - 2.6))[: 4 if key in ("gate", "cf95") else 1]:
        p.dot(a, h, 1.5 if key == "gate" else 0.9, (84, 84, 84) if key == "gate" else (28, 28, 29))
    if key == "clock":
        p.rect(u / 2, v - 4.4, u, 0.5, (22, 22, 23))
    for a, h, s, mm, ink in rows:
        if s == TI:
            p.d.polygon([p.xy(a + x, h + y) for x, y in ((-1, 0.9), (-0.2, 0.9), (0, 1.6), (0.5, 1.6), (0.5, 0.7), (1.1, 0.4), (0.7, -0.5), (0.2, -0.6), (0, -1.5), (-0.4, -0.7), (-1, -0.2))], fill=ink)  # fmt: skip
            continue
        spec = HEAVY if mm > 2.3 or key in ("lsi", "clock") else SANS
        p.d.text(p.xy(a, h), s, font=art.font(spec, mm * k * 1.37), fill=ink, anchor="ls")
    return p.im.rotate(turn, expand=True) if turn else p.im


def small_chip(label, ln, wide, k=9):
    w = wide - 2.0
    p = Draft(0, 0, ln, w, k, (44, 43, 44))
    p.rect(0.45, w / 2, 0.5, w, (28, 28, 29))
    if label:
        p.words(ln * 0.52, w / 2, label, min(1.5, w * 0.34, ln * 1.05 / len(label)), FAINT)
    return p.im


def legs(n, k=4):
    im = Image.new("RGB", (n * 2 * k, 14), (30, 28, 29))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle(((2 * i + 0.5) * k, 0, (2 * i + 1.5) * k, 14), fill=(188, 190, 186))
    return im


def osc(kind, mhz, w, t, k=9):
    p = Draft(0, 0, w, t, k, (38, 37, 38))
    p.words(w / 2, t * 0.68, kind, 1.25, FAINT, 180)
    p.words(w / 2, t * 0.36, mhz, 1.25, FAINT, 180)
    p.dot(w - 1.4, t - 1.4, 0.45, FAINT)
    return p.im


def tantalum(k=10):
    p = Draft(0, 0, 7.2, 4.2, k, (46, 46, 48))
    p.rect(6.2, 2.1, 2.0, 4.2, (186, 190, 192))
    p.words(2.7, 2.9, "106", 1.2, (176, 176, 172))
    p.words(2.7, 1.3, "25V", 1.2, (176, 176, 172))
    return p.im


# --- connectors -----------------------------------------------------------------------------


def isa(n, k=7):
    """Slot from above: black body with windows along both sides, two rows of springs."""
    w = n * 2.54 + 3.4
    p = Draft(0, 0, w, 8.6, k, (34, 33, 34))
    p.rect(w / 2, 4.3, w - 2.6, 3.0, (8, 8, 9))
    for i in range(n):
        a = w / 2 + (i - (n - 1) / 2) * 2.54
        for h, s in ((3.3, -1), (5.3, 1)):
            p.d.polygon(
                [
                    p.xy(a - 0.75, h - 0.55),
                    p.xy(a + 0.35, h - 0.55),
                    p.xy(a + 0.75, h + 0.55),
                    p.xy(a - 0.35, h + 0.55),
                ],
                fill=(206, 200, 184),
            )
            p.rect(a, 4.3 + s * 3.5, 1.1, 1.3, (6, 6, 7))
    return p.im


def simm_top(k=8):
    p = Draft(0, 0, 100, 7.6, k, (222, 212, 178))
    p.rect(50, 4.6, 99, 1.5, (112, 100, 76))
    for i in range(72):
        a = 50 + (i - 35.5) * 1.3
        p.rect(a, 2.6, 0.6, 2.2, (150, 136, 102))
        p.rect(a, 5.9, 0.6, 1.2, (238, 230, 200))
    return p.im


def memslot(k=6):
    p = Draft(0, 0, 100, 9.4, k, (32, 31, 32))
    p.rect(50, 5.4, 98, 1.8, (6, 6, 7))
    for i in range(72):
        for h in (4.0, 6.8):
            p.rect(50 + (i - 35.5) * 1.35, h, 0.6, 0.9, (120, 116, 108))
    return p.im


def plcc_socket(n, w, k=9, full=False):
    """Brown chip socket from above; the empty one shows its floor."""
    p = Draft(0, 0, w, w, k, (98, 76, 62))
    deep = 3.4
    p.rect(w / 2, w / 2, w - 2 * deep, w - 2 * deep, (58, 44, 36))
    for x, y, da, _dh, pitch in round_legs(w / 2, w / 2, w - 2 * deep, w - 2 * deep, n, n, 0.4):
        p.rect(
            x, y, *((1.9, pitch * 0.42) if da else (pitch * 0.42, 1.9)), (30, 22, 18) if not full else (150, 140, 120)
        )
    if not full:
        p.rect(w / 2, w / 2, w - 11, w - 11, (84, 64, 52))
        p.dot(w / 2, w / 2, (w - 16) / 2, (92, 72, 58))
    return p.im


def rom_label(k=11):
    p = Draft(0, 0, 13.4, 13.4, k, (228, 214, 166))
    for h, s in ((9.4, "126523-005"), (6.6, "©"), (4.2, "Compaq '91")):
        p.words(6.7, h, s, 1.6, (70, 62, 48))
    return p.im.rotate(-90, expand=True)


def pal_label(k=12):
    p = Draft(0, 0, 7.4, 7.4, k, (226, 212, 160))
    p.words(3.7, 4.8, "©", 1.3, (90, 78, 56), 90)
    p.words(5.2, 3.7, "Compaq", 1.2, (90, 78, 56), 90)
    return p.im


def switches(k=11):
    """Blue block with six white levers; ON is towards the front."""
    p = Draft(0, 0, 18, 9.2, k, (36, 92, 196))
    for i in range(6):
        a = 9 + (i - 2.5) * 2.54
        p.rect(a, 5.2, 1.5, 5.0, (226, 232, 240))
        p.words(a, 1.4, str(i + 1), 1.2, (210, 220, 236), 180)
    p.words(14.6, 8.5, "OFF", 0.9, (210, 220, 236), 180)
    return p.im


def simm_board(k=8):
    p = Draft(0, 0, 108, 25.4, k, (24, 92, 62))
    rng = random.Random(118665)
    for _ in range(90):
        x, y, ln = rng.uniform(5, 90), rng.uniform(5, 24), rng.uniform(4, 16)
        p.d.line([p.xy(x, y), p.xy(x + ln, y)], fill=(52, 124, 84), width=2)
    for i in range(72):
        p.rect(54 + (i - 35.5) * 1.3, 1.9, 0.95, 3.8, (190, 190, 180))
    p.words(88, 5.4, "COMPAQ 118665-002", 1.5, (214, 216, 208))
    return p.im


def dram(k=9):
    p = Draft(0, 0, 17.1, 7.6, k, (38, 38, 40))
    p.words(8.5, 5.0, "SEC", 1.5, FAINT)
    p.words(8.5, 2.6, "KM41C4000", 1.4, FAINT)
    return p.im


def ribbon(n, body, dark, light, stripe):
    im = Image.new("RGB", (16, n * 9), body)
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 9, 16, i * 9), fill=dark, width=2)
        d.line((0, i * 9 + 5, 16, i * 9 + 5), fill=light, width=2)
    d.rectangle((0, 0, 16, 7), fill=stripe)
    return im


def power_plug(n, k=8):
    """Cream plug from above: a window over each contact."""
    p = Draft(0, 0, 16, n * 3.96 + 2, k, (226, 218, 186))
    for i in range(n):
        h = (n * 3.96 + 2) / 2 + (i - (n - 1) / 2) * 3.96
        p.rect(4.0, h, 5.0, 1.4, (108, 98, 74))
        p.rect(4.4, h - 0.2, 4.4, 0.6, (196, 190, 168))
    return p.im


def artwork(a):
    rng = random.Random(2535)
    grey, blue = (
        ((186, 184, 178), (128, 126, 122), (206, 204, 198), (170, 44, 56)),
        ((118, 146, 204), (84, 108, 168), (148, 174, 224), (176, 60, 74)),
    )
    pics = {
        "main": main_board(), "main_b": back_board(), "syslabel": labels.system_label(), "yellow": labels.yellow_label(rng), "psulabel": labels.supply_label(rng), "strip": labels.rev_strip().rotate(-90, expand=True),
        "round": labels.holes("round", 24, 300), "slots": labels.holes("slots", 23, 300), "cone": labels.cone(), "isa31": isa(31), "isa18": isa(18), "simmtop": simm_top(), "memtop": memslot(), "simm": simm_board(), "dram": dram(),
        "romsocket": plcc_socket(13, lay.ROM[2], full=True), "fpusocket": plcc_socket(17, lay.FPU[2]), "romlabel": rom_label(), "pallabel": pal_label(), "switches": switches(), "tantal": tantalum(), "powertop": power_plug(15),
        "ribbon40": ribbon(40, *grey), "ribbon28": ribbon(28, *grey), "ribbon34": ribbon(34, *blue), "ribbon": ribbon(34, (226, 226, 220), (170, 170, 166), (238, 238, 234), (206, 206, 200)),
    }  # fmt: skip
    pics |= {"q:" + key: chip(key) for key in PRINT}
    pics |= {f"s:{s}:{ln}": small_chip(s, ln, wide) for ln, wide, s in {(q[2], q[3], q[6]) for q in lay.SOIC}}
    pics |= {f"o:{mhz}": osc(kind, mhz, w, t) for _a, _h, w, t, kind, mhz in lay.OSC}
    pics |= {f"legs{n}": legs(n) for n in (5, 7, 8, 10, 11, 13, 17, 20, 25, 30, 40, 41)}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3480, 4400
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (40, 40, 42))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/dp_inside.png")
    print("[hq] dp_inside used", used, "of", w)
    return {"dpin": {"rects": rects, "patch": patch}}
