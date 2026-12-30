"""Artwork for the inside of the Commodore 128 (Pillow only): both faces of the board, chip faces, small labels.
All of it is drawn from the table in layout.py; no photograph is used."""

import math
import random

import art
import bits
from machines.c128 import font as c128_font
from machines.c128 import layout as lay
from machines.a500.inart import bands, chip, plain, text

K, SK, KEEP = 9.6, 5.0, 0.68  # pixels a millimetre drawn: component side, solder side; share of that which is stored
BASE, POUR, LINE = (17, 66, 46), (30, 104, 68), (44, 122, 82)
WHITE, TIN, HOLE = (224, 230, 220), (200, 204, 198), (20, 22, 20)
COLOURS = {"pack": (52, 112, 176), "tin": (184, 186, 182), "canlid": (206, 202, 190), "orange": (166, 88, 40), "navy": (34, 38, 92), "yellow": (206, 190, 60), "cloth": (222, 208, 176),
           "cream": (222, 216, 196), "disc": (138, 80, 46), "phenol": (150, 86, 54), "wirered": (176, 42, 36), "zinc": (172, 174, 170), "paste": (232, 232, 228), "brown": (100, 62, 40), "violet": (112, 74, 140),
           "green2": (38, 124, 84), "grey": (150, 150, 152), "orangew": (214, 108, 48), "ledgreen": (74, 140, 90), "maroon": (120, 44, 40)}  # fmt: skip


def rows(x, y, n, half=0.0):
    """Points of a pin row along y (or two, `half` to either side)."""
    for i in range(n):
        for s in (-1, 1) if half else (0,):
            yield x + s * half, y + (i - (n - 1) / 2) * 2.54


def pads():
    """Every pin that goes through the board: (x, y)."""
    out = []
    for _, _, x, y, n, wide, _, _, _ in lay.CHIPS:
        out += rows(x, y, n // 2, 7.62 if wide else 3.81)
    for x, y, ln, up in lay.PACKS:
        n = round(ln / 2.54)
        out += rows(x, y, n) if up else [(x + (i - (n - 1) / 2) * 2.54, y) for i in range(n)]
    out += rows(*lay.CN5, 13, 1.27)
    out += rows(*lay.CN13, 3)
    out += [(lay.CN12[0] + i * 4.1, lay.CN12[1]) for i in range(6)]
    out += [(115.4 + (i - 10.5) * 2.54, 121.4 + q * 3) for i in range(22) for q in (0, 1)]
    out += [(-102.4 + (i - 2) * 2.77, 137.4 + q * 2.8) for i in range(5) for q in (0, 1)]
    out += [(x + a, y) for x in (6.3, -13.9) for a, y in ((-6, 139), (0, 136.6), (6, 139), (-3, 143), (3, 143))]
    out += [(178.6 + 3 * q, y + (i - 2) * 2.77) for y in (13.1, 45.3) for i in range(5) for q in (0, 1)]
    return out


def leads():
    """The pins of the small parts."""
    out = []
    for x, y, up, _ in lay.AXIAL:
        out += [(x, y + s * 5.4) if up else (x + s * 5.4, y) for s in (-1, 1)]
    for x, y, a, _ in lay.DISCS:
        out += [(x + (0 if a else s * 2.5), y + (s * 2.5 if a else 0)) for s in (-1, 1)]
    out += [(x + s * 2.5, y) for x, y, *_ in lay.CANS for s in (-1, 1)]
    return out


def bodies():
    return [(x, y, 8.62 if w else 4.81, n * 0.635 + 1) for _, _, x, y, n, w, *_ in lay.CHIPS]


def frame(k):
    def P(x, y):
        return (x - lay.BX[0]) * k, (lay.BY[1] - y) * k

    return (round((lay.BX[1] - lay.BX[0]) * k), round((lay.BY[1] - lay.BY[0]) * k)), P


def bundles(d, P, k, rnd, line, step, w):
    """Traces side by side in groups; every group turns aside at 45 degrees once or twice, some traces stop short."""
    for x0, y0, x1, y1, way in lay.TRACES:
        a0, a1, b0, b1 = (x0, x1, y0, y1) if way == "x" else (y0, y1, x0, x1)
        n, i = int((b1 - b0) / step), 0
        while i < n:
            size = rnd.randrange(4, 13)
            jogs = sorted(rnd.uniform(a0 + 4, a1 - 4) for _ in range(rnd.randrange(0, 4)))
            offs = [rnd.choice((-1, 1)) * step * rnd.randrange(2, 6) for _ in jogs]
            for j in range(i, min(n, i + size)):
                c = b0 + (j + 0.5) * step
                lo = a0 + rnd.choice((0, 0, 0, 0.12, 0.4)) * (a1 - a0)
                hi = a1 - rnd.choice((0, 0, 0, 0.12, 0.35)) * (a1 - a0)
                pts = [(lo, c)]
                for q, o in zip(jogs, offs, strict=True):
                    e = min(max(c + o, b0 + 0.3), b1 - 0.3)
                    q -= math.copysign((j - i) * step * 0.41, o)
                    if pts[-1][0] < q < hi - abs(e - c):
                        pts += [(q, c), (q + abs(e - c), e)]
                        c = e
                pts.append((hi, c))
                pts = [P(*(p if way == "x" else p[::-1])) for p in pts]
                d.line(pts, fill=line, width=max(1, round(w * k)), joint="curve")
            i += size + 1


def fans(d, P, k, rnd):
    """Short traces that leave the pin rows of the chips."""
    for _, _, x, y, n, wide, *_ in lay.CHIPS:
        for px, py in rows(x, y, n // 2, 7.62 if wide else 3.81):
            s, ln, jog = (1 if px > x else -1), rnd.uniform(1.4, 4.4), rnd.choice((-1.27, 0, 1.27))
            p = [(px, py), (px + s * ln, py), (px + s * (ln + 1.3), py + jog), (px + s * (ln + 2.6), py + jog)]
            d.line([P(*c) for c in p], fill=LINE, width=round(0.45 * k), joint="curve")
            if rnd.random() < 0.5:  # and some that run through under the chip
                d.line([P(px, py), P(px - s * 3, py), P(px - s * 4.2, py + jog)], fill=LINE, width=round(0.42 * k))


def emblem(d, P, k):
    """The outlined C= on the middle of the board, the lower of its two flags filled."""
    cx, cy, a, b = -46.4, 13.9, 12.2, 7.2
    w = round(0.35 * k)
    for r in (a, b):
        d.arc((*P(cx - r, cy + r), *P(cx + r, cy - r)), 90, 270, fill=WHITE, width=w)
    q = 4.4
    for r0, r1 in ((b, a), (-a, -b)):
        d.line([P(cx, cy + r0), P(cx, cy + r1)], fill=WHITE, width=w)
    for s in (1, -1):
        d.line(
            [P(cx, cy + s * a), P(cx + q, cy + s * a), P(cx + q, cy + s * b), P(cx, cy + s * b)], fill=WHITE, width=w
        )
    d.line(
        [
            P(cx + 0.8, cy + 0.7),
            P(cx + 0.8, cy + 6.4),
            P(cx + 11, cy + 6.4),
            P(cx + 6, cy + 0.7),
            P(cx + 0.8, cy + 0.7),
        ],
        fill=WHITE,
        width=w,
    )
    d.polygon([P(cx + 0.8, cy - 0.7), P(cx + 6, cy - 0.7), P(cx + 11, cy - 6.4), P(cx + 0.8, cy - 6.4)], fill=WHITE)


def silk(im, d, P, k):
    """White print: outlines and references as on the board; numbers of the small parts run on from 1 (ESTIMATE)."""

    def ring(x, y, a, b, r=0.0):
        box = (*P(x - a, y + b), *P(x + a, y - b))
        d.rounded_rectangle(box, r * k, outline=WHITE, width=3)

    for _, ref, x, y, n, wide, *_ in lay.CHIPS:
        ring(x, y, 8.9 if wide else 5.1, n * 0.635 + 1.2)
        text(im, P(x, y - n * 0.635 - 2.5), ref, 1.5 * k, WHITE)
    for i, (x, y, turn, size) in enumerate(lay.DISCS):
        a, b = (1.5, 3.7) if turn else (3.7, 1.5)
        ring(x, y, a, b, 1.5)
        if x > 170:
            text(im, P(x - 6.0 if x < 183 else x + 6, y), f"EMI{i % 90 + 1}", 1.15 * k, WHITE)
        elif not turn:
            text(im, P(x + 0.4, y + 2.6), f"C{i + 1}", 1.2 * k, WHITE)
        else:
            text(im, P(x + 2.5, y), f"C{i + 1}", 1.2 * k, WHITE, 90)
    for i, (x, y, up, kind) in enumerate(lay.AXIAL):
        if kind == "b":
            ring(x, y, 1.6, 5.6, 1.5)
            text(im, P(x, y + 8.4), f"FB{i % 20 + 1}", 1.2 * k, WHITE, 90)
            continue
        ring(x, y, *((1.4, 3.8) if up else (3.8, 1.4)))
        s = f"{'CR' if kind in 'dk' else 'R'}{i + 1}"
        text(im, P(x + (0 if up else 6.8), y + (6.6 if up else 0)), s, 1.15 * k, WHITE, 90 * up)
    for x, y, ln, up in lay.PACKS:
        ring(x, y, *((1.7, ln / 2 + 0.8) if up else (ln / 2 + 0.8, 1.7)))
    for x, y, dia, _ in lay.CANS:
        ring(x, y, dia / 2 + 0.6, dia / 2 + 0.6, dia / 2)
    ring(lay.AXCAP[0], lay.AXCAP[1], 16.5, 7.6)
    ring(*lay.CN5, 3.6, 26)
    ring(lay.CN12[0] + 10.2, lay.CN12[1], 12.4, 2)
    ring(lay.COIL[0], lay.COIL[1], 7, 8.4)
    for s, x, y, h, turn in lay.SILK:
        text(im, P(x, y), s, h * k, WHITE, turn)
    emblem(d, P, k)
    for word, x in (("COMMODORE", -32.4), ("C128", 32.6)):
        c128_font.text(d, *P(x, 10.4), word, 6.6 * k, WHITE, 0.055, 0.2)


def component_side(path):
    rnd, k = random.Random(128), K
    size, P = frame(k)
    im = art.Image.new("RGB", size, POUR)
    d = art.ImageDraw.Draw(im)

    def rect(x0, y0, x1, y1, **kw):
        d.rectangle((*P(x0, y1), *P(x1, y0)), **kw)

    for x0, y0, x1, y1, _ in lay.TRACES:
        rect(x0, y0, x1, y1, fill=BASE)
    for x, y, a, b in bodies():
        rect(x - a - 1.8, y - b - 0.8, x + a + 1.8, y + b + 0.8, fill=BASE)
    bundles(d, P, k, rnd, LINE, 0.95, 0.46)
    fans(d, P, k, rnd)
    for x0, y0, x1, y1 in (
        (-190, 1.2, -122, 3),
        (-190, -50.8, -62, -48.6),
        (4, 100, 6, 121),
        (-60.4, 34, -58.8, 109),
        (20, -58.8, 164, -56.6),
        (92, 60, 94, 110),
    ):
        rect(x0, y0, x1, y1, fill=POUR)  # broad supply lines

    def dot(x, y, r=0.72, ring=BASE, col=TIN):
        d.ellipse((*P(x - r - 0.3, y + r + 0.3), *P(x + r + 0.3, y - r - 0.3)), fill=ring)
        d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=col)

    clear = bodies()
    for _ in range(900):  # tinned vias
        x0, y0, x1, y1, _ = rnd.choice(lay.TRACES)
        x, y = rnd.uniform(x0 + 1, x1 - 1), rnd.uniform(y0 + 1, y1 - 1)
        if not any(abs(x - a) < c + 1.2 and abs(y - b) < e + 1.2 for a, b, c, e in clear):
            dot(x, y, rnd.choice((0.42, 0.5, 0.55)))
    for x, y in [*pads(), *leads()]:
        dot(x, y)
    silk(im, d, P, k)
    for x0, n, y in ((-161.0, 12, 152.8), (44.8, 6, 152.8)):  # bare edge behind the gilt contacts
        rect(x0 - n * 1.98 - 1.6, y - 5, x0 + n * 1.98 + 1.6, 160, fill=(46, 112, 74))
    for x, y in lay.SCREWS[1:3]:
        rect(x - 5, y - 4, x + 5, y + 4, fill=TIN)
    im.resize((round(im.width * KEEP), round(im.height * KEEP)), art.Image.LANCZOS).save(path)


def solder_side(path):
    """Seen from below; drawn in the frame of the component side, so the model mirrors it. ESTIMATE: only slits of it
    show through the vents of the case in the photographs. The pins are where the parts above need them."""
    rnd, k = random.Random(129), SK
    size, P = frame(k)
    im = art.Image.new("RGB", size, (30, 106, 68))
    d = art.ImageDraw.Draw(im)
    for x0, y0, x1, y1, _ in lay.TRACES:
        d.rectangle((*P(x0, y1), *P(x1, y0)), fill=(18, 70, 48))
    bundles(d, P, k, rnd, (40, 116, 76), 1.5, 0.7)
    for x, y in [*pads(), *leads()]:
        r = 0.85
        d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=(138, 146, 140))
        d.ellipse((*P(x - 0.5, y + 0.65), *P(x + 0.4, y - 0.25)), fill=(214, 218, 214))
    im.resize((round(im.width * KEEP), round(im.height * KEEP)), art.Image.LANCZOS).save(path)


def inside(path):
    at = art.Atlas(2048, 1536, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in (bits.PATCHES | COLOURS).items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    done = set()
    for _, _, _, _, pins, wide, _, _, lines in sorted(lay.CHIPS, key=lambda c: -c[4]):
        if lines and lines not in done:
            done.add(lines)
            face = (92, 66, 50) if lines[0] == "EL7406" else bits.PATCHES["chip"]  # these came in brown cases
            put(
                "chip" + "|".join(lines),
                chip(13.2 if wide else 5.6, pins * 1.27 + 0.3, lines, face, (188, 188, 184), 1.8 if wide else 1.35),
            )
    tan = (190, 150, 104)
    br, bk, rd, og, ye, vi = (92, 54, 30), (28, 26, 26), (160, 40, 32), (212, 112, 36), (214, 180, 50), (104, 60, 124)
    for i, c in enumerate(((br, bk, rd), (ye, vi, og), (rd, rd, br), (og, og, bk))):
        put(f"res{i}", bands((*c, (186, 150, 70)), tan))
    put("pink", bands((br, rd, br, bk), (216, 160, 140)))
    put("inductor", bands((br, bk, bk), (170, 48, 40)))
    put("glass", bands(((196, 160, 120), bk, (196, 160, 120)), (164, 70, 50)))
    put("diode", bands((bk, bk, bk, (190, 190, 186)), (34, 32, 32)))
    ink = (196, 202, 226)
    put(
        "axcap",
        plain(
            26,
            36,
            COLOURS["navy"],
            (
                ("SE  25V", 13, 7, 3, ink),
                ("1000\u00b5F", 13, 14, 3.4, ink),
                ("SE  25V", 13, 25, 3, ink),
                ("(M)", 5, 32, 2.4, ink),
            ),
            7,
        ),
    )
    put("sleeve", plain(12, 16, COLOURS["navy"], (("16V 47", 6, 4, 1.5, ink), ("16V 47", 6, 12, 1.5, ink)), 9))
    dim = (120, 124, 122)
    put(
        "modulator",
        plain(
            30, 7, (182, 185, 182), (("commodore", 15, 2, 2.0, dim), ("MADE IN TAIWAN R.O.C.", 15, 5.2, 1.4, dim)), 9
        ),
    )
    put("canmark", plain(20, 5, COLOURS["canlid"], (("310407C-", 10, 2.5, 2.4, (168, 164, 152)),), 8))
    put(
        "kblabel",
        plain(
            24,
            12,
            (226, 222, 208),
            (("310401-01", 12, 4, 2.6, (70, 66, 60)), ("C128 KEYBOARD", 12, 8.8, 1.7, (70, 66, 60))),
            8,
        ),
    )
    put("osc", plain(12, 19, (196, 197, 194), (("16.000 MHz", 6, 9.5, 1.4, (90, 90, 90)),), 9))
    at.im.convert("RGB").save(path)
    return {"in_uv": uv, "in": rects}


def artwork(a):
    component_side(f"{a}/c128_board.png")
    solder_side(f"{a}/c128_solder.png")
    return inside(f"{a}/c128_inside.png")
