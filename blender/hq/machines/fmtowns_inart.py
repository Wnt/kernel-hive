"""Printed matter for the inside of the FM TOWNS: seven circuit boards with their solder sides, chip tops, connector faces and labels.
One opaque atlas, `fmt_inside.png`, serves every inner part. Each board is drawn from fmtowns_layout.py in the frame in which one
looks at its parts (u right, v down). Tracks are invented, places are not. Labels are set anew, without serial numbers.
"""

import math
import random

from machines import fmtowns_layout as lay
from machines.fmtowns_inparts import (
    BOLD,
    COLOURS,
    COPPER,
    MASK,
    MASK2,
    PAPER,
    SILK,
    TIN,
    combs,
    cpu,
    din96,
    dot,
    grid_label,
    pga,
    pinfield,
    pinrow,
    plaque,
    put,
    rect,
    ribbon,
    simm,
    small_parts,
    solder,
    tape,
    top,
    winding,
)
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

# --- pins of all chips, shared by print, solder side and tracks ----------------------------------


def so_size(n):
    return (n / 2 * 1.27 + 0.6, 5.3)


def smd(x, y, w, h, nu, nv):
    """(x, y, dx, dy) of the pads of a flat chip: nu pins above and below, nv at the sides."""
    for n, ln, half, flat in ((nu, w, h / 2, True), (nv, h, w / 2, False)):
        p = min(1.27, (ln - 1.2) / max(n - 1, 1)) if n else 0
        for i in range(n):
            a = (i - (n - 1) / 2) * p
            for s in (-1, 1):
                yield (x + a, y + s * (half + 1.3), 0, s) if flat else (x + s * (half + 1.3), y + a, s, 0)


def main_smd():
    for _r, px, py, n, up, _s in lay.SO:
        w, h = so_size(n)
        yield from smd(lay.u(px), lay.v(py), h if up else w, w if up else h, 0 if up else n // 2, n // 2 if up else 0)
    for _r, px, py, w, h, nu, nv, _s, _t in lay.QFP:
        yield from smd(lay.u(px), lay.v(py), w, h, nu, nv)


def main_holes():
    """(x, y) of every pin that goes through the main board."""
    for _r, px, py, _s in lay.ROMS:
        for i in range(20):
            for s in (-7.62, 7.62):
                yield lay.u(px) + (i - 9.5) * 2.54, lay.v(py) + s
    for i in range(20):
        for s in (-7.62, 7.62):
            yield lay.u(lay.MCU[1]) + s, lay.v(lay.MCU[2]) + (i - 9.5) * 2.54
    for _r, px, py, n, _s in lay.DIP:
        for i in range(n // 2):
            for s in (-3.81, 3.81):
                yield lay.u(px) + (i - (n / 2 - 1) / 2) * 2.54, lay.v(py) + s
    for px, py in lay.ZIPS:
        for i in range(20):
            yield lay.u(px) + (i - 9.5) * 1.27, lay.v(py) + (1.27 if i % 2 else -1.27)
    for i in range(14):
        for j in range(14):
            if min(i, j, 13 - i, 13 - j) < 3:
                yield lay.u(lay.CPU[0]) + (i - 6.5) * 2.54, lay.v(lay.CPU[1]) + (j - 6.5) * 2.54
    for px, _n in lay.SIMMS:
        for i in range(72):
            yield (
                lay.u(px) + (2.0 if i % 2 else -2.0),
                (lay.v(lay.SIMM_V[0]) + lay.v(lay.SIMM_V[1])) / 2 + (i - 35.5) * 1.27,
            )
    for _r, px, py, up, ln in lay.RM:
        n = round(ln / 2.54)
        for i in range(n):
            a = (i - (n - 1) / 2) * 2.54
            yield (lay.u(px), lay.v(py) + a) if up else (lay.u(px) + a, lay.v(py))
    px, py, n, rows = lay.CN12
    for i in range(n):
        for j in range(rows):
            yield lay.u(px) + (i - (n - 1) / 2) * 2.54, lay.v(py) + (j - (rows - 1) / 2) * 1.9
    for _r, px, py, n in lay.PADROWS:
        for i in range(n):
            for s in (-1.27, 1.27):
                yield lay.u(px) + s, lay.v(py) + (i - (n - 1) / 2) * 2.3
    for px, y0, y1, n, _r in lay.EDGE:
        for i in range(n):
            for j in (0, 1):
                yield lay.u(px) + 2.6 + 2.54 * j, lay.v(y0) + 3 + (lay.v(y1) - lay.v(y0) - 6) * i / (n - 1)
    for (px, py, ln, _w), n in ((lay.CN5, 24), (lay.CN7, 20)):
        for i in range(n):
            for s in (-1.27, 1.27):
                yield lay.u(px) + (i - (n - 1) / 2) * (ln - 6) / n, lay.v(py) + s
    for z, ln, _h, _n in lay.SOCKETS:
        y = lay.Z + lay.H - z
        for i in range(12):
            for s in (0, 2.54):
                yield 12.0 + s, y + (i - 5.5) * (ln - 12) / 12


def wiring(d, k, w, h, pads, seed, tone, n=70, wide=0.24):
    """Invented tracks: a stub and a via for each pad and bundles that run in steps between the chips."""
    rng = random.Random(seed)
    px = max(1, round(wide * k))
    for x, y, dx, dy in pads:
        ln = rng.choice((0.9, 1.4, 2.0, 2.6))
        a = (x + dx * ln, y + dy * ln)
        d.line((x * k, y * k, a[0] * k, a[1] * k), fill=tone, width=px)
        dot(d, k, *a, 0.38, mix(tone, (0, 0, 0), 0.5))
    for _ in range(n):
        lanes, pitch = rng.randint(3, 11), rng.choice((0.64, 0.64, 0.9))
        x, y = rng.uniform(4, w - 12), rng.uniform(4, h - 12)
        flat = rng.random() < 0.5
        run = [rng.uniform(12, 60), rng.uniform(4, 30), rng.uniform(10, 50)]
        s = rng.choice((-1, 1))
        for i in range(lanes):
            o = i * pitch
            if flat:
                p = [
                    (x, y + o),
                    (x + run[0] - s * o, y + o),
                    (x + run[0] + 0.5 * run[1] - s * o, y + o + s * 0.5 * run[1]),
                    (x + run[0] + 0.5 * run[1] - s * o, y + o + s * (0.5 * run[1] + run[2])),
                ]
            else:
                p = [
                    (x + o, y),
                    (x + o, y + run[0] - s * o),
                    (x + o + s * 0.5 * run[1], y + run[0] + 0.5 * run[1] - s * o),
                    (x + o + s * (0.5 * run[1] + run[2]), y + run[0] + 0.5 * run[1] - s * o),
                ]
            d.line([(a * k, b * k) for a, b in p], fill=tone, width=px)
            for q in (p[0], p[-1]):
                dot(d, k, *q, 0.36, mix(tone, (0, 0, 0), 0.45))
    for _ in range(n * 7):
        dot(d, k, rng.uniform(3, w - 3), rng.uniform(3, h - 3), 0.3, mix(tone, (0, 0, 0), 0.5))


def back_side(k, w, h, holes, seed, screws=(), names=()):
    """Solder side in the manner of the one seen in photos of a 20F: small bright pins, clouds of vias, small flat parts."""
    base = (46, 88, 70)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    wiring(d, k, w, h, [], seed + 72, mix(base, (30, 66, 52), 0.45), 90, 0.4)
    for _ in range(420):  # vias in short straight rows
        x, y, up = rng.uniform(8, w - 12), rng.uniform(8, h - 12), rng.random() < 0.5
        for i in range(rng.randint(1, 5)):
            dot(d, k, x + (0 if up else 1.27 * i), y + (1.27 * i if up else 0), 0.3, (150, 176, 160))
    pins = [(w - x, y) for x, y in holes]
    small_parts(d, k, rng, [(rng.choice(pins)[0] + 3, rng.choice(pins)[1], rng.randint(1, 4)) for _ in range(70)])
    solder(d, k, pins, w, seed, False, 0.68)
    for x, y in screws:
        for r, c in ((3.6, base), (3.0, (206, 210, 196)), (1.3, (22, 30, 26))):
            dot(d, k, w - x, y, r, c)
    for s, x, y in names:
        put(im, k, w - x, y, s, 2.0)
    return im


# --- main board -------------------------------------------------------------------------------------


def main_board(k=9.0):
    w, h = lay.W, lay.H
    im = Image.new("RGB", (round(w * k), round(h * k)), MASK)
    d = ImageDraw.Draw(im)
    pads, holes = list(main_smd()), list(main_holes())
    wiring(d, k, w, h, pads, 1989, mix(MASK, COPPER, 0.62), 90)
    for x, y in holes:
        dot(d, k, x, y, 0.8, TIN)
        dot(d, k, x, y, 0.36, (70, 72, 66))
    for x, y, dx, dy in pads:
        rect(d, k, x, y, 0.5 if dy else 1.7, 1.7 if dy else 0.5, TIN)
    line = max(1, round(0.2 * k))
    box = lambda x, y, a, b: rect(d, k, x, y, a, b, None, SILK, line)  # noqa: E731
    for r, px, py, n, _up, _s in lay.SO:
        x, y = lay.u(px), lay.v(py)
        put(im, k, x - so_size(n)[0] / 2 - 1.2, y - 4.9, r, 1.35)
        dot(d, k, x - so_size(n)[0] / 2 - 0.9, y + 1.4, 0.3, SILK)
    for r, px, py, a, b, _nu, _nv, _s, _t in lay.QFP:
        x, y = lay.u(px), lay.v(py)
        put(im, k, x - a / 2 - 2, y + b / 2 + 3.4, r, 1.5)
        for i in range(-5, 6, 2):
            for s in (-1, 1):
                rect(d, k, x + i * a / 11, y + s * (b / 2 + 3.6), 0.2, 1.5, SILK)
                rect(d, k, x + s * (a / 2 + 3.6), y + i * b / 11, 1.5, 0.2, SILK)
    for r, px, py, _s in lay.ROMS:
        box(lay.u(px), lay.v(py), 54, 17.6)
        put(im, k, lay.u(px) - 28.8, lay.v(py) - 7, r, 1.8)
    x, y = lay.u(lay.CPU[0]), lay.v(lay.CPU[1])
    box(x, y, 41, 41)
    for px, n in lay.SIMMS:
        x = lay.u(px)
        box(x, (lay.v(lay.SIMM_V[0]) + lay.v(lay.SIMM_V[1])) / 2, 8.4, 118)
        rect(d, k, x, lay.v(2235), 4.6, 6, (222, 222, 214))
        put(im, k, x, lay.v(2237), str(n), 3.2, (30, 30, 34), 90, BOLD)
    for r, px, py, up, ln in lay.RM:
        x, y = lay.u(px), lay.v(py)
        box(x, y, 2.6 if up else ln + 1, ln + 1 if up else 2.6)
        put(im, k, *((x, y - ln / 2 - 3.4) if up else (x + ln / 2 - 3, y + 2.6)), r, 1.4, SILK, 90 if up else 0)
    for px, y0, y1, _n, _r in lay.EDGE:
        a, b = lay.v(y0), lay.v(y1)
        d.line(
            [(217 * k, a * k), (lay.u(px) * k, a * k), (lay.u(px) * k, b * k), (217 * k, b * k)], fill=SILK, width=line
        )
    for px, py, ln, wide in (lay.CN5, lay.CN7):
        box(lay.u(px), lay.v(py), ln + 2, wide + 3)
    for _r, px, py, n in lay.PADROWS:
        box(lay.u(px), lay.v(py), 6.4, n * 2.3 + 2)
    for x0, y0, x1, y1 in lay.OUTLINE:  # dashed field of the sound module that this model leaves out
        p = [(lay.u(a), lay.v(b)) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]
        for a, b in zip(p, p[1:], strict=False):
            n = round(math.dist(a, b) / 2)
            for i in range(n):
                q = [(a[j] + (b[j] - a[j]) * t) * k for t in (i / n, (i + 0.62) / n) for j in (0, 1)]
                d.line(q, fill=SILK, width=line)
    for px, py, n in lay.EMPTY:
        for i in range(n):
            for s in (-3.6, 3.6):
                rect(d, k, lay.u(px) + (i - (n - 1) / 2) * 1.27, lay.v(py) + s, 0.6, 1.4, TIN)
    for s, px, py in lay.MARKS:
        put(im, k, lay.u(px), lay.v(py), s, 1.7)
    for s, py in lay.TAGS:
        put(im, k, lay.u(1520), lay.v(py) - 3.4, s, 1.5)
    x, y = lay.u(1585), lay.v(1605)
    rect(d, k, x, y, 4.6, 4.6, (222, 222, 214))
    put(im, k, x, y, "B", 2.6, (30, 30, 34), 90, BOLD)
    return im


def main_back(k=4.6):
    return back_side(
        k,
        lay.W,
        lay.H,
        main_holes(),
        5,
        [(lay.u(x), lay.v(y)) for x, y in lay.SCREWS],
        [(n, lay.u(x) + 6, lay.v(y)) for n, x, y in lay.MARKS if n[:2] == "CN"],
    )


# --- second board ---------------------------------------------------------------------------------------


def second_smd():
    for x, y, n, up in lay.SO2:
        w, h = so_size(n)
        yield from smd(x, y, h if up else w, w if up else h, 0 if up else n // 2, n // 2 if up else 0)
    for x, y, w, h, n in lay.QFP2:
        yield from smd(x, y, w, h, n if w <= h else n, n)


def second_holes():
    for x, y in lay.DIP2:
        for i in range(10):
            for s in (-3.81, 3.81):
                yield x + (i - 4.5) * 2.54, y + s
    for x, y in lay.ZIP2:
        for i in range(20):
            yield x + (i - 9.5) * 1.27, y + (1.27 if i % 2 else -1.27)
    for x, y, up in lay.RM2:
        for i in range(9):
            yield (x, y + (i - 4) * 2.54) if up else (x + (i - 4) * 2.54, y)
    for x, y, dia, _h in lay.CANS2:
        for s in (-1, 1):
            yield x + s * dia * 0.24, y
    u, v0, v1 = lay.RISER_AT
    for i in range(32):
        for j in range(3):
            yield u + 9 + 2.54 * j, (v0 + v1) / 2 + (i - 15.5) * 2.54


def second_board(k=8.0):
    w, h = lay.W2, lay.H2
    im = Image.new("RGB", (round(w * k), round(h * k)), MASK)
    d = ImageDraw.Draw(im)
    pads = list(second_smd())
    wiring(d, k, w, h, pads, 402, mix(MASK, COPPER, 0.62), 90)
    for x, y in second_holes():
        dot(d, k, x, y, 0.8, TIN)
    for x, y, dx, dy in pads:
        rect(d, k, x, y, 0.5 if dy else 1.7, 1.7 if dy else 0.5, TIN)
    line = max(1, round(0.2 * k))
    for x, y, a, b, _n in lay.QFP2:
        for i in range(-5, 6, 2):
            for s in (-1, 1):
                rect(d, k, x + i * a / 11, y + s * (b / 2 + 3.6), 0.2, 1.5, SILK)
                rect(d, k, x + s * (a / 2 + 3.6), y + i * b / 11, 1.5, 0.2, SILK)
    for x, y, dia, _h in lay.CANS2:
        d.ellipse(
            ((x - dia / 2 - 0.5) * k, (y - dia / 2 - 0.5) * k, (x + dia / 2 + 0.5) * k, (y + dia / 2 + 0.5) * k),
            outline=SILK,
            width=line,
        )
    return im


def second_back(k=4.0):
    return back_side(k, lay.W2, lay.H2, second_holes(), 6)


# --- power supply board -----------------------------------------------------------------------------------


def supply_holes():
    for px, py, dia, _h, _c in lay.PCAN:
        for s in (-1, 1):
            yield lay.pu(px, py) + s * dia * 0.2, lay.pv(py)
    for px, py, n in lay.PDIP:
        for i in range(n // 2):
            for s in (-3.81, 3.81):
                yield lay.pu(px, py) + s, lay.pv(py) + (i - (n / 2 - 1) / 2) * 2.54
    for px, py, up, ln, _r, _c in lay.PRES:
        for s in (-1, 1):
            a = s * (ln / 2 + 1.6)
            yield (lay.pu(px, py), lay.pv(py) + a) if up else (lay.pu(px, py) + a, lay.pv(py))
    for px, py, up, ln in lay.PLINK:
        for s in (-1, 1):
            yield (lay.pu(px, py), lay.pv(py) + s * ln / 2) if up else (lay.pu(px, py) + s * ln / 2, lay.pv(py))
    for _w, px, py, a, b, _h, _s in lay.PBLOCK:
        for i in (-1, 0, 1):
            for s in (-1, 1):
                yield lay.pu(px, py) + s * a * 0.36, lay.pv(py) + i * b * 0.32
    for i in range(18):
        yield 171, 32 + i * 3.4


def supply_board(k=8.0):
    ink = (52, 158, 118)
    w, h = lay.PW, lay.PH
    im = Image.new("RGB", (round(w * k), round(h * k)), PAPER)
    d = ImageDraw.Draw(im)
    for x, y in supply_holes():
        dot(d, k, x, y, 0.62, (66, 54, 36))
    lines = lambda x, y, rows, mm: [put(im, k, x, y + i * mm * 1.5, s, mm, ink) for i, s in enumerate(rows)]  # noqa: E731
    lines(44, 22, ("CAUTION:", "HEAT SINK PRESENT RISK OF", "ELECTRIC SHOCK.", "TEST BEFORE TOUCHING."), 1.7)
    lines(
        56,
        104,
        (
            "CAUTION:",
            "FOR CONTINUED PROTECTION",
            "AGAINST RISK OF FIRE.",
            "REPLACE ONLY WITH SAME",
            "TYPE AND RATINGS OF FUSE.",
        ),
        1.7,
    )
    put(im, k, 117, 58, "TDK", 5.2, ink, 90, BOLD)
    put(im, k, 124, 58, "NIS-98A", 2.2, ink, 90)
    for pts in ([(66, 44), (56, 50), (56, 58)], [(66, 96), (82, 102), (82, 118)]):  # dashed border round the mains side
        for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
            for i in range(20):
                q = [v for t in (i / 20, (i + 0.6) / 20) for v in ((x0 + (x1 - x0) * t) * k, (y0 + (y1 - y0) * t) * k)]
                d.line(q, fill=ink, width=max(1, round(0.3 * k)))
    for px, py, n in lay.PDIP:
        rect(d, k, lay.pu(px, py), lay.pv(py), 9.4, n * 1.27 + 1, None, ink, 1)
    for i, (px, py, _u, _l, _r, _c) in enumerate(lay.PRES):
        x, y = lay.pu(px, py) + 1, lay.pv(py) + 2.6
        if not (28 < x < 64 and 14 < y < 36 or 36 < x < 76 and y > 98):  # not across the warnings
            put(im, k, x, y, f"R{51 + i}", 1.3, ink)
    for x, y in ((11, 4), (68, 4), (165, 4), (10, 114), (75, 114), (150, 114)):
        dot(d, k, x, y, 1.7, (74, 58, 38))
    for x, y in ((21, 69), (90, 20), (128, 116)):
        d.ellipse(((x - 2.4) * k, (y - 2.4) * k, (x + 2.4) * k, (y + 2.4) * k), outline=(226, 160, 130), width=2)
    return im


def supply_back(k=5.0):
    w, h = lay.PW, lay.PH
    base = (58, 122, 66)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(12)
    for _ in range(46):  # single-sided board: wide copper areas
        x, y = rng.uniform(5, w - 40), rng.uniform(5, h - 24)
        a, b = rng.uniform(6, 38), rng.uniform(3, 18)
        d.rounded_rectangle(
            (x * k, y * k, (x + a) * k, (y + b) * k),
            1.2 * k,
            fill=mix(base, (118, 160, 84), 0.6),
            outline=mix(base, (0, 0, 0), 0.25),
            width=2,
        )
    solder(d, k, supply_holes(), w, 8, True, 1.4)
    return im


# --- midplane and riser -------------------------------------------------------------------------------------


def middle_board(back=False, k=5.0):
    """Rear face (or with `back` the front face) of the board that joins drives, supply and both main boards."""
    w, h = lay.MW, lay.MH
    im = Image.new("RGB", (round(w * k), round(h * k)), MASK2)
    d = ImageDraw.Draw(im)
    dark = mix(MASK2, (0, 0, 0), 0.3)
    fx = lambda x: w - x if back else x  # noqa: E731
    for x0, y0, x1, y1 in ((4, 4, 60, 34), (70, 150, 118, 200), (4, 214, 56, 262)):  # poured ground
        a, b = sorted((fx(x0), fx(x1)))
        d.rectangle((a * k, y0 * k, b * k, y1 * k), fill=dark)
    for i in range(24):
        a, b = sorted((fx(4 + i * 2.2), fx(4.9 + i * 2.2)))
        d.rectangle((a * k, 216 * k, b * k, 260 * k), fill=MASK2)
    wiring(d, k, w, h, [], 31 + back, mix(MASK2, (92, 178, 120), 0.5), 40, 0.4)
    holes = [(97 + 2.54 * j, 22 + i * 2.54) for i in range(16) for j in range(3)]
    holes += [(100 + 2.54 * j, 72 + i * 1.9) for i in range(30) for j in range(2)] + [
        (100 + 2.54 * j, 146 + i * 1.9) for i in range(46) for j in range(2)
    ]
    holes += [(14 + 2.54 * j, 176 + i * 3.4) for i in range(18) for j in range(2)] + [
        (20 + i * 2.54, 16 + 2.54 * j) for i in range(17) for j in range(2)
    ]
    solder(d, k, holes, w, 9, back, 0.8)
    for x, y in ((5, 5), (117, 5), (5, 265), (117, 265), (60, 136)):
        dot(d, k, fx(x), y, 2.6, TIN)
        dot(d, k, fx(x), y, 1.6, (30, 40, 34))
    for s, x, y in (("CN1", 90, 20), ("CN2", 90, 74), ("CN3", 90, 148), ("CN4", 8, 170), ("CN5", 40, 11)):
        put(im, k, fx(x), y, s, 2.2)
    return im


def riser_board(back=False, k=6.0):
    w, h = lay.RW, lay.RH
    im = Image.new("RGB", (round(w * k), round(h * k)), MASK2)
    d = ImageDraw.Draw(im)
    fx = lambda x: w - x if back else x  # noqa: E731
    tone = mix(MASK2, (8, 84, 52), 0.55)
    for i in range(30):
        y = 24 + i * 2.6
        d.line(
            [(fx(38) * k, y * k), (fx(48) * k, y * k), (fx(50) * k, (y + 1.2) * k), (fx(74) * k, (y + 1.2) * k)],
            fill=tone,
            width=3,
        )
    for x, dark in ((35, 0), (59, 0)):
        for i in range(32):
            for j in (-1, 0, 1):
                q = (fx(x + j * 2.54), h / 2 + (i - 15.5) * 2.54)
                dot(d, k, *q, 0.95, (200, 204, 196) if back else TIN)
    for x, y in ((4, 5), (30, 5), (74, 5), (4, 115), (74, 115)):
        dot(d, k, fx(x), y, 1.7, (222, 226, 218))
    for s, x, y in (("CN1", 74, 40), ("CN2", 45, 52), ("CN3", 67, 60)):
        put(im, k, fx(x), y, s, 2.4, SILK, 90)
    return im


def drive_board(k=6.0, w=113, h=116):
    """Board on the back of the CD unit, places read off a small frame of a 20F: dense green, rows of small parts."""
    base = (38, 88, 46)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d = ImageDraw.Draw(im)
    wiring(d, k, w, h, [], 55, (74, 124, 70), 34, 0.4)
    rng = random.Random(4)
    small_parts(d, k, rng, [(rng.uniform(8, w - 8), rng.uniform(8, h - 8), 5) for _ in range(120)])
    for x, y, n in ((83, 62, 9), (90, 62, 9), (57, 78, 8), (64, 78, 8), (44, 84, 8), (51, 82, 8)):
        for i in range(n):
            rect(d, k, x, y + i * 2.1, 4.2, 0.8, (176, 180, 164))
    rect(d, k, 108, 60, 3.0, 17, (206, 210, 196))
    return im


def card_board(k=8.0, w=46, h=68):
    """Solder side of the small card of the CD unit: two fields of pins and the tracks between them."""
    base = (24, 88, 48)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d = ImageDraw.Draw(im)
    rng = random.Random(12)
    tone = (64, 146, 84)
    d.line([(3 * k, 66 * k), (3 * k, 9 * k), (6 * k, 5.5 * k), (32 * k, 5.5 * k)], fill=tone, width=round(1.1 * k))
    for i in range(26):  # a track from each pin of the rear field, up or down in steps to the front field
        y, up = 14 + i * 2.0, rng.choice((-3.0, -1.5, 0.0, 1.5))
        x = rng.uniform(17, 24)
        d.line(
            [(12 * k, y * k), (x * k, y * k), ((x + 3) * k, (y + up) * k), (34 * k, (y + up) * k)],
            fill=tone,
            width=round(0.6 * k),
        )
    for x, y, p, q in ((17, 8, 9, 5), (22, 17, 6, 4)):
        d.rounded_rectangle((x * k, y * k, (x + p) * k, (y + q) * k), 1.4 * k, fill=tone)
    holes = [(7.5 + 1.45 * j, 14 + i * 2.0 + (j % 2)) for i in range(26) for j in range(4)]
    holes += [(34.5 + 2.0 * j + 0.9 * (j > 1), 5 + i * 2.0 + (j % 2)) for i in range(31) for j in range(4)]
    solder(d, k, holes, w, 14, False, 0.62)
    for _ in range(26):
        dot(d, k, rng.uniform(16, 32), rng.uniform(8, 65), 0.42, (190, 206, 190))
    dot(d, k, 7.6, 9.4, 1.7, (206, 208, 200))
    return im


def amber_board(k=7.0, w=124, h=32, back=False):
    base = (196, 126, 52)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d = ImageDraw.Draw(im)
    rng = random.Random(21 + back)
    for _ in range(26):
        x, y = rng.uniform(3, w - 30), rng.uniform(3, h - 5)
        q = rng.uniform(8, 28)
        d.line(
            [
                (x * k, y * k),
                ((x + q) * k, y * k),
                ((x + q + 3) * k, min(y + 3, h - 1) * k),
                ((x + q + 6) * k, min(y + 3, h - 1) * k),
            ],
            fill=mix(base, (120, 62, 20), 0.5),
            width=round(0.9 * k),
        )
    solder(d, k, [(rng.uniform(4, w - 4), rng.uniform(3, h - 3)) for _ in range(90)], w, 3, False, 0.9 if back else 0.4)
    if not back:
        put(im, k, 96, 27.6, "D19B-0054-0101", 2.0, (240, 226, 196))
    return im


def artwork(a):
    pics = {
        "main": main_board(), "main_b": main_back(), "second": second_board(), "second_b": second_back(), "supply": supply_board(), "supply_b": supply_back(), "middle": middle_board(), "middle_b": middle_board(True), "riser": riser_board(),
        "riser_b": riser_board(True), "drivepcb": drive_board(), "drivepcb_b": Image.new("RGB", (24, 24), (38, 88, 46)), "cdcard": card_board(), "cdcard_b": Image.new("RGB", (24, 24), (24, 88, 48)), "amber": amber_board(), "amber_b": amber_board(back=True), "cpu": cpu(), "cpu_b": pga(w=37, under=True), "pga": pga(), "simmtop": simm(), "din96": din96(), "ribbon": ribbon(),
        "header24": pinfield(24, 2), "field": pinfield(17, 4, wide=8.6, bg=mix(MASK, (0, 0, 0), 0.5), pin=(156, 146, 116), size=0.4), "combs": combs(), "winding": winding(), "l_supply": grid_label(), "idc17": pinfield(17, 2, wide=6.0),
        "l_osc": plaque(20, 11, [(10, 3.2, "EXO-3", 1.7), (10, 5.8, "32.0000MHz", 2.1), (10, 8.4, "JAPAN", 1.5)], 9, COLOURS["osc"], (70, 64, 58), False), "l_osc2": plaque(20, 11, [], 6, COLOURS["osc"], (70, 64, 58), False),
        "l_cd": plaque(58, 12, [(16, 4, "CD-ROM DRIVE UNIT", 2.2), (15, 8.2, "FUJITSU LIMITED", 1.8), (45, 6, "MADE IN JAPAN", 1.9)]), "l_fdd": plaque(44, 20, [(13, 5, "FUJITSU", 2.8), (22, 10, "MICRO FLOPPYDISK DRIVE", 2.0), (15, 15, "MADE IN JAPAN", 1.8)]),
        "l_fan": plaque(30, 30, [(15, 9, "DC BRUSHLESS", 2.2), (15, 14, "DC12V", 3.0), (15, 20, "JAPAN", 2.4)], 7, frame=False), "l_battery": plaque(56, 14, [(17, 7, "Ni-Cd BATTERY", 3.0), (42, 7, "3.6V", 3.2)], 7, COLOURS["battery"], (196, 196, 198), False),
        "l_speaker": plaque(24, 24, [(12, 9, "8 ohm", 3.4), (12, 15, "0.5W", 3.0)], 6, (176, 176, 170), (50, 52, 56), False),
    }  # fmt: skip
    seen, alias = {}, {}

    def chip(name, w, h, words, **kw):
        key = (round(w, 1), round(h, 1), words, kw.get("turn", 0), kw.get("ink"))
        if key not in seen:
            seen[key] = "ic:" + name
            pics["ic:" + name] = top(w, h, words, **kw)
        alias["ic:" + name] = seen[key]

    for i, (_r, _x, _y, n, _up, s) in enumerate(lay.SO):
        chip(f"so{i}", *so_size(n), s)
        pics.setdefault(f"pins{n // 2}", pinrow(n // 2))
    for i, (_r, _x, _y, w, h, nu, nv, s, turn) in enumerate(lay.QFP):
        chip(f"q{i}", w, h, s, turn=turn, big=True, ink=(196, 170, 118) if i == 2 else (172, 170, 168))
        for n in (nu, nv):
            pics.setdefault(f"pins{n}", pinrow(n))
    for w, h, n in {(q[2], q[3], q[4]) for q in lay.QFP2}:
        chip(f"r{w}{h}", w, h, "", big=True)
        pics.setdefault(f"pins{n}", pinrow(n))
    for n in (14, 20):
        chip(f"plain{n}", *so_size(n), "")
    for r, _x, _y, s in lay.ROMS:
        chip(r, 52, 13.94, s, size=2.0)
    chip("mcu", 13.94, 52, lay.MCU[3], turn=0, size=1.6)
    mcu = pics["ic:mcu"] = Image.new("RGB", (round(13.94 * 13), 52 * 13), COLOURS["body"])
    for rows, y in ((lay.MCU[4], 9.0), (lay.MCU[3], 43.0)):  # two groups of words, both upright along the chip
        for i, s in enumerate(rows.split("|")):
            put(mcu, 13, 3.6 + 2.5 * i, y, s, 1.7, (172, 170, 168), 90)
    for i, (_r, _x, _y, n, s) in enumerate(lay.DIP):
        chip(f"dip{i}", n * 1.27 + 1, 6.32, s, body="bodygrey")
    chip("dip20", 26.4, 6.32, "")
    for i, (w, _x, _y, p, q, h, s) in enumerate(lay.PBLOCK):
        if s:
            pics[f"t{i}"] = tape(s, *((p * 0.42, q) if w == "tr" else (p, q * 0.5)))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 6400
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    for n, q in alias.items():
        rects[n] = rects[q]
    im.save(f"{a}/fmt_inside.png")
    print("[hq] fmt_inside", w, "x", h)
    return {"xt": {"rects": rects, "patch": patch}}
