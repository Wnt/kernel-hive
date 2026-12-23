"""Printed matter for the inside of the HP Compaq dc5800: system board, chip tops, connector faces, labels. One opaque atlas,
`d5_inside.png`, serves every inner part. The board is drawn from dc5800_layout.py. Labels are set anew from the wording that can
be read in the photos; serial numbers, bar codes of single parts and dates are left out. Sources: dc5800.sources.md, "Inside".
"""

import math
import random

import art

from machines import dc5800_layout as lay
from machines.ibm5160_open_art import mix, pack
from machines.dc5800_labels import (
    COLOURS,
    DEEP,
    GREEN,
    Image,
    ImageDraw,
    SILK,
    bars,
    cooler,
    disk_board,
    disk_label,
    hplogo,
    perforated,
    put,
    release,
    slots_,
    strip,
    supply,
    tag,
)


# --- the board -------------------------------------------------------------------------------


def bundles(d, k, back):
    """Tracks: buses between the large chips, then short ones everywhere."""
    rng = random.Random("tracks" + str(back))
    cpu, nb, ich = lay.CPU, lay.BRIDGE, lay.ICH
    base = DEEP if back else GREEN
    light = (44, 122, 84) if not back else (40, 108, 76)

    def run(a, b, n, gap, side):
        """n parallel tracks from a to b: straight, 45 degrees, straight."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        for i in range(n):
            o = (i - n / 2) * gap
            if abs(dx) > abs(dy):
                q = (abs(dx) - c) * side
                pts = [
                    (a[0], a[1] + o),
                    (a[0] + sx * q - o * sx * sy * 0.41, a[1] + o),
                    (a[0] + sx * (q + c) - o * sx * sy * 0.41, b[1] + o),
                    (b[0], b[1] + o),
                ]
            else:
                q = (abs(dy) - c) * side
                pts = [
                    (a[0] + o, a[1]),
                    (a[0] + o, a[1] + sy * q - o * sx * sy * 0.41),
                    (b[0] + o, a[1] + sy * (q + c) - o * sx * sy * 0.41),
                    (b[0] + o, b[1]),
                ]
            d.line(
                [((lay.W - x) * k, y * k) for x, y in pts],
                fill=mix(base, light, rng.uniform(0.55, 1)),
                width=max(1, round(0.16 * k)),
            )

    for a, b, n, side in (
        ((cpu[0] + 20, cpu[1] - 4), (nb[0] - 16, nb[1] - 4), 74, 0.4), ((cpu[0] + 4, cpu[1] + 26), (nb[0] - 14, nb[1] + 10), 34, 0.5), ((nb[0] - 4, nb[1] + 18), (92, lay.DIMMS[0] - 4), 70, 0.35),
        ((nb[0] - 30, nb[1] + 24), (60, lay.DIMMS[0] - 4), 44, 0.3), ((nb[0] + 14, nb[1] - 8), (196, 14), 46, 0.45), ((nb[0] + 16, nb[1] + 2), (ich[0] - 14, ich[1] + 2), 26, 0.5),
        ((ich[0] + 4, ich[1] - 14), (192, 26), 44, 0.5), ((ich[0] - 2, ich[1] + 14), (212, lay.ATX[1] - 6), 22, 0.5), ((62, 214), (52, 160), 24, 0.5), ((190, 196), (212, 160), 18, 0.5),
    ):  # fmt: skip
        run(a, b, n, 0.42, side)
    for _ in range(900 if not back else 1500):
        x, y = rng.uniform(4, lay.W - 4), rng.uniform(4, lay.H - 4)
        run(
            (x, y), (x + rng.uniform(-24, 24), y + rng.uniform(-16, 16)), rng.choice((1, 1, 2, 3, 5)), 0.5, rng.random()
        )
    for _ in range(3400):
        x, y, r = rng.uniform(3, lay.W - 3) * k, rng.uniform(3, lay.H - 3) * k, 0.24 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 150, 128))
        d.point((x, y), fill=(20, 40, 30))


def through():
    """Places of all pins that go through the board: X, Y, radius."""
    out = []
    for x, y, w, kind in lay.SLOTS:
        pitch, rows = {"pci": (1.27, (-2.6, -1.0, 1.0, 2.6))}.get(kind, (1.0, (-2.4, -0.8, 0.8, 2.4)))
        out += [(x - w / 2 + 2 + pitch * i, y + r, 0.42) for i in range(int((w - 4) / pitch)) for r in rows[i % 2 :: 2]]
    for y in lay.DIMMS:
        out += [
            (lay.DIMM_X - 63.5 + i, y + r, 0.42)
            for i in range(128)
            for r in ((-2.2, 1.0) if i % 2 else (-1.0, 2.2))
            if abs(i - 55) > 2
        ]
    out += [(lay.ATX[0] + (i - 5.5) * 4.2, lay.ATX[1] + s * 2.1, 1.2) for i in range(12) for s in (-1, 1)]
    out += [(lay.ATX12[0] + i * 2.1, lay.ATX12[1] + s * 2.1, 1.2) for i in (-1, 1) for s in (-1, 1)]
    out += [(lay.FLOPPY[0] + s * 1.27, lay.FLOPPY[1] + (i - 8) * 2.54, 0.7) for i in range(17) for s in (-1, 1)]
    for n, x, y, a, b, _, h in lay.HEADERS:
        p = lay.at(n, x, y, h)
        out += [
            (p[0] + (i - (a - 1) / 2) * 2.54, p[1] + (j - (b - 1) / 2) * 2.54, 0.7) for i in range(a) for j in range(b)
        ]
    for n, x, y, dia, h, _ in lay.CANS:
        p = lay.at(n, x, y, h)
        out += [(p[0] + s * dia * 0.22, p[1], 0.65) for s in (-1, 1)]
    for n, x, y, _ in lay.SATA:
        p = lay.at(n, x, y, 8)
        out += [(p[0] + (i - 3) * 1.27, p[1], 0.5) for i in range(7)]
    for n, x, y, a, b, turned, _ in lay.RINGS:
        p = lay.at(n, x, y, 8)
        out += [(p[0] + (0 if turned else s * a * 0.36), p[1] + (s * a * 0.36 if turned else 0), 0.9) for s in (-1, 1)]
    for y0, n in (
        (60, 3),
        (72, 3),
        (92, 4),
        (110, 8),
        (118, 8),
        (142, 5),
        (147, 5),
        (152, 5),
        (178, 5),
        (184, 4),
        (198, 5),
    ):
        out += [(248 + 1.6 * (i % 2), y0 + 2 * i - n, 0.6) for i in range(n)]
    return out


def field(d, x, y, n, m, pitch, k, r, ink, hole=None):
    """Grid of round pads round X, Y, with an empty rectangle `hole` in its middle."""
    for i in range(n):
        for j in range(m):
            a, b = (i - (n - 1) / 2) * pitch, (j - (m - 1) / 2) * pitch
            if hole and abs(a) < hole[0] and abs(b) < hole[1]:
                continue
            u, v = (lay.W - x - a) * k, (y + b) * k
            d.ellipse((u - r * k, v - r * k, u + r * k, v + r * k), fill=ink)


def board(back=False, k=5.9):
    """Drawn as it lies in the photo, then turned as it stands in the tower."""
    w, h = round(lay.W * k), round(lay.H * k)
    im = Image.new("RGB", (w, h), DEEP if back else GREEN)
    d, rng = ImageDraw.Draw(im), random.Random("silk" + str(back))
    white = (196, 206, 196)

    def rect(x, y, a, b, **kw):
        d.rectangle(((lay.W - x - a / 2) * k, (y - b / 2) * k, (lay.W - x + a / 2) * k, (y + b / 2) * k), **kw)

    def ring(x, y, r, ink):
        u, v = (lay.W - x) * k, y * k
        d.ellipse((u - r * k, v - r * k, u + r * k, v + r * k), fill=ink)

    bundles(d, k, back)
    if back:
        field(d, *lay.CPU, 33, 30, 1.1, k, 0.32, (150, 166, 150), (7, 7))
        field(d, *lay.BRIDGE, 32, 32, 1.0, k, 0.3, (120, 150, 126))
        field(d, *lay.ICH, 26, 26, 1.0, k, 0.3, (120, 150, 126))
        for _ in range(420):  # decoupling capacitors under the large chips; no photo shows this side
            x, y = rng.uniform(8, lay.W - 8), rng.uniform(8, lay.H - 8)
            a, b = rng.choice(((1.6, 0.8), (0.8, 1.6)))
            rect(x, y, a + 0.9, b + 0.9, fill=(196, 199, 194))
            rect(x, y, a * 0.6, b * 0.9, fill=rng.choice(((150, 122, 92), (34, 34, 36))))
    else:
        for (x, y), a, b in ((lay.CPU, 47, 58), (lay.BRIDGE, 37, 37), (lay.ICH, 33, 33)):
            rect(x, y, a, b, outline=white, width=2)
        field(d, *lay.CPU, 33, 30, 1.09, k, 0.3, (170, 160, 110), (7, 7))
        for x, y, a, b, _, c in lay.small():
            rect(x, y, a + 0.95, b + 0.95, outline=white, width=max(1, round(0.16 * k)))
            rect(x, y, a + 0.35, b + 0.1, fill=(188, 190, 184)) if a > b else rect(
                x, y, a + 0.1, b + 0.35, fill=(188, 190, 184)
            )
            rect(x, y, a * (0.62 if a > b else 1), b * (1 if a > b else 0.62), fill=COLOURS[c])
            if rng.random() < 0.45:
                put(
                    im,
                    (lay.W - x) * k,
                    (y - b / 2 - 1.0) * k,
                    rng.choice("CRRCQLD") + str(rng.randint(10, 999)),
                    0.95 * k,
                    white,
                )
        for n, x, y, a, b, h_, sides, _ in lay.CHIPS:
            p = lay.at(n, x, y, h_)
            rect(
                *p,
                a + (2.6 if sides in ("x", "both") else 0.8),
                b + (2.6 if sides in ("y", "both") else 0.8),
                outline=white,
                width=2,
            )
        for n, x, y, a, b, tab in lay.FETS:
            rect(*lay.at(n, x, y, 2), a + 1.6, b + 1.6, fill=(150, 156, 146), outline=white, width=2)
        for n, x, y, s in lay.COPPER:
            p = lay.at(n, x, y)
            rect(*p, s, s, fill=(214, 206, 190))
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    rect(p[0] + i * s * 0.32, p[1] + j * s * 0.32, s * 0.24, s * 0.24, fill=(196, 122, 74))
        for n, x, y, a, b, _, _ in lay.RINGS:
            rect(*lay.at(n, x, y, 8), a + 1.5, b + 1.5, outline=white, width=2)
        marks = [(lay.at(n, x, y, h_), dia / 2 + 0.7) for n, x, y, dia, h_, _ in lay.CANS] + [
            (lay.at(n, x, y), 4.1) for n, x, y in lay.EMPTY
        ]
        for (x, y), r in marks:
            u, v = (lay.W - x) * k, y * k
            d.ellipse((u - r * k, v - r * k, u + r * k, v + r * k), fill=DEEP, outline=white, width=2)
            d.pieslice((u - r * k, v - r * k, u + r * k, v + r * k), -90, 90, fill=white)
    for x, y, r in through():
        ring(x, y, r + 0.25, (188, 192, 186))
        if not back:
            ring(x, y, r * 0.5, (30, 40, 34))
    # white band along the edges, as on the photo; the tongue at the front and the cut-away top have it too
    edge = [((lay.W - x) * k, y * k) for x, y in lay.OUTLINE]
    if not back:
        d.line([*edge, edge[0]], fill=(206, 212, 206), width=round(3.8 * k))
    for p in lay.SCREWS:
        x, y = lay.at(*p)
        if p == lay.SCREWS[1] and not back:  # white field beside the battery
            rect(x, y, 13, 13.4, fill=(214, 218, 212))
        ring(x, y, 5.0, (28, 108, 74))
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            ring(x + 3.6 * math.cos(a), y + 3.6 * math.sin(a), 0.7, (196, 200, 194))
        ring(x, y, 2.1, (14, 16, 15))
    for p in lay.COOLER:
        x, y = lay.at(*p)
        rect(x, y, 13.6, 13.6, fill=(222, 224, 220)) if not back else ring(x, y, 4.2, (196, 200, 194))
        ring(x, y, 2.6, (184, 128, 82))
        ring(x, y, 2.0, (14, 16, 15))
    if back:
        put(im, w * 0.4, h * 0.2, "Cheetah REV.A", 3.0 * k, SILK)
        return im.transpose(Image.FLIP_LEFT_RIGHT).rotate(180)
    # HP's green field on the tongue and the approval mark beside it
    u, v = lay.raw(3, 1383, 1328)
    d.rectangle([q * k / 6 for q in (u - 51, v - 46, u + 51, v + 56)], fill=(24, 92, 58))
    d.rounded_rectangle([q * k / 6 for q in (u - 32, v - 33, u + 32, v + 14)], 6, fill=(232, 236, 232))
    hplogo(im, u * k / 6, (v - 10) * k / 6, 40 * k / 6, (24, 92, 58), (232, 236, 232))
    u, v = lay.raw(3, 1462, 1214)
    d.ellipse([q * k / 6 for q in (u - 16, v - 16, u + 16, v + 16)], fill=(232, 236, 232))
    put(im, u * k / 6, v * k / 6, "e1", 3.4 * k, GREEN)
    for n, x, y, s, mm, turn in lay.WORDS:
        a, b = lay.raw(n, x, y)
        t = art.text(s, "Nimbus Sans", mm * k * 1.35, SILK, 1)
        q = (a * k / 6, b * k / 6)
        tw, th = (t.height, t.width) if turn else t.size
        d.rectangle((q[0] - tw / 2 - 2, q[1] - th / 2 - 2, q[0] + tw / 2 + 2, q[1] + th / 2 + 2), fill=GREEN)
        put(im, *q, s, mm * k * 1.35, SILK, turn=turn)
    (x, y), a, b = lay.LABEL
    rect(x, y, a, b, fill=(240, 240, 236))
    put(im, (lay.W - x) * k, (y + 2.1) * k, "461536-001   PRODUCT OF CHINA", 2.0 * k, (60, 60, 64))
    bars(d, (lay.W - x - 15) * k, (y - 2.6) * k, 30 * k, 2.8 * k, "board")
    return im.rotate(180)


# --- chips and connectors; pictures are drawn upright as the photo of the board shows them ----------------


def chip(w, h, rows, k=14, body=(48, 49, 52), ink=(176, 178, 180), dot=True):
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    if dot:
        d.ellipse(
            (0.08 * w * k, h * k - 0.18 * w * k, 0.16 * w * k, h * k - 0.1 * w * k), fill=mix(body, (0, 0, 0), 0.4)
        )
    for x, y, s, mm, spec in rows:
        put(im, x * w * k, y * h * k, s, mm * k, ink, spec)
    return im


def ich(k=11):
    im = Image.new("RGB", (31 * k, 31 * k), (18, 58, 44))
    d = ImageDraw.Draw(im)
    d.polygon([(0.4 * k, 0.6 * k), (3.4 * k, 1.0 * k), (4.0 * k, 3.4 * k), (3.0 * k, 4.2 * k)], fill=(222, 178, 92))
    q = Image.new("RGB", (26 * k, 26 * k), (50, 51, 55))
    put(q, 13 * k, 20.6 * k, "intel", 7.4 * k, (168, 170, 174), "Nimbus Sans:bold")
    for i, s in enumerate(("NH82801IB", "INTEL (M) (C) '06")):
        put(q, 13 * k, (12.5 - 2.6 * i) * k, s, 1.9 * k, (140, 142, 146))
    im.paste(q.rotate(-90), (round(2.5 * k), round(2.5 * k)))
    return im


def contacts(k=6):
    """Contact field of the LGA775 socket: gold springs in a black grid, open in the middle."""
    n, m, p = 33, 30, 1.09
    im = Image.new("RGB", (round(38 * k), round(38 * k)), (52, 50, 46))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(m):
            x, y = 19 + (i - 16) * p, 19 + (j - 14.5) * p
            if abs(x - 19) < 7.4 and abs(y - 19) < 7.4:
                continue
            d.rectangle(((x - 0.36) * k, (y - 0.36) * k, (x + 0.36) * k, (y + 0.36) * k), fill=(24, 23, 22))
            d.line(((x - 0.3) * k, (y + 0.2) * k, (x + 0.3) * k, (y - 0.24) * k), fill=(206, 178, 116), width=3)
    d.rectangle((12.2 * k, 12.2 * k, 25.8 * k, 25.8 * k), fill=(20, 52, 40))
    for i in range(4):
        for j in range(5):
            d.rectangle(
                ((13.0 + 3.3 * i) * k, (13 + 2.6 * j) * k, (15.6 + 3.3 * i) * k, (14.4 + 2.6 * j) * k),
                fill=(170, 160, 138),
            )
    return im


def lands(k=6):
    """Underside of the processor: gold pads on green, capacitors in the middle."""
    im = Image.new("RGB", (round(37.5 * k), round(37.5 * k)), (34, 92, 62))
    d = ImageDraw.Draw(im)
    for i in range(33):
        for j in range(33):
            x, y = 18.75 + (i - 16) * 1.09, 18.75 + (j - 16) * 1.09
            if abs(x - 18.75) < 7 and abs(y - 18.75) < 7:
                continue
            d.ellipse(((x - 0.42) * k, (y - 0.42) * k, (x + 0.42) * k, (y + 0.42) * k), fill=(222, 186, 104))
    for i in range(4):
        for j in range(5):
            x, y = 14 + 3.2 * i, 13.6 + 2.6 * j
            d.rectangle((x * k, y * k, (x + 2.2) * k, (y + 1.1) * k), fill=(196, 196, 190))
            d.rectangle(((x + 0.5) * k, y * k, (x + 1.7) * k, (y + 1.1) * k), fill=(140, 112, 84))
    return im


def lid(k=9):
    im = Image.new("RGB", (30 * k, 30 * k), (190, 191, 190))
    for y, s, mm in ((6.0, "INTEL (M) (C) '06", 2.2), (10.0, "INTEL (R) CORE 2 DUO", 1.7), (13.4, "LGA775", 2.0)):
        put(im, 15 * k, y * k, s, mm * k * 1.2, (112, 113, 114))
    return im


def slot(kind, k=8):
    """Upper face of an expansion slot, its long key to the left as on the board's photo."""
    ln, wide = {"x16": (90, 7.4), "pci": (86, 9.0), "x1": (26, 7.4)}[kind]
    body, gap = ((224, 218, 196), (40, 38, 34)) if kind == "pci" else ((28, 28, 30), (6, 6, 7))
    im = Image.new("RGB", (round(ln * k), round(wide * k)), body)
    d = ImageDraw.Draw(im)
    d.rectangle((2.2 * k, (wide / 2 - 1.1) * k, (ln - 2.2) * k, (wide / 2 + 1.1) * k), fill=gap)
    key = {"x16": 75, "pci": 66.5, "x1": 11.5}[kind]
    d.rectangle(((key - 1) * k, (wide / 2 - 1.4) * k, (key + 1) * k, (wide / 2 + 1.4) * k), fill=body)
    p = 1.27 if kind == "pci" else 1.0
    for i in range(int((ln - 5) / p)):
        x = 2.7 + p * i
        if abs(x + 0.3 - key) < 1.4:
            continue
        for s in (-1, 1):
            y = wide / 2 + s * 1.7
            d.rectangle(
                (x * k, (y - 0.7) * k, (x + 0.55) * k, (y + 0.7) * k),
                fill=(176, 150, 92) if kind == "pci" else (92, 80, 58),
            )
    return im


def dimm(light, k=7):
    body, mark = ((226, 220, 200), (150, 128, 84)) if light else ((32, 32, 34), (96, 84, 60))
    im = Image.new("RGB", (round(140 * k), round(6.4 * k)), body)
    d = ImageDraw.Draw(im)
    d.rectangle((2 * k, 2.5 * k, 138 * k, 3.9 * k), fill=(18, 18, 19))
    d.rectangle((74.5 * k, 2.3 * k, 76.1 * k, 4.1 * k), fill=body)
    for i in range(120):
        x = 5.5 + 1.08 * i
        for y in (1.0, 4.4):
            d.rectangle((x * k, y * k, (x + 0.5) * k, (y + 1.0) * k), fill=mark)
    return im


def cells(nx, ny, pitch, body, k=9, edge=0.6):
    """Mouth of a power connector: square holes with a pin in each."""
    im = Image.new("RGB", (round((nx * pitch + 2 * edge) * k), round((ny * pitch + 2 * edge) * k)), body)
    d = ImageDraw.Draw(im)
    for i in range(nx):
        for j in range(ny):
            x, y = edge + pitch * (i + 0.5), edge + pitch * (j + 0.5)
            r = pitch * 0.36
            d.rounded_rectangle(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 5, fill=(96, 88, 66))
            d.rectangle(((x - 0.55) * k, (y - 0.55) * k, (x + 0.55) * k, (y + 0.55) * k), fill=(216, 210, 180))
    return im


def module(front, k=7):
    """One side of a memory module, 133.35 x 30 mm, contacts below."""
    w, h = 133.35, 30.0
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["ramgreen"])
    d = ImageDraw.Draw(im)
    rng = random.Random(8)
    for _ in range(260):
        x, y = rng.uniform(2, w - 2), rng.uniform(3, h - 6)
        d.line((x * k, y * k, (x + rng.uniform(-9, 9)) * k, y * k), fill=(56, 66, 82), width=1)
    for i in range(120):
        x = 2.6 + 1.0 * i + (5 if i > 63 else 0)
        d.rectangle((x * k, (h - 3.8) * k, (x + 0.72) * k, h * k), fill=(212, 172, 88))
    for i in range(8):
        x = 7 + 15.4 * i + (4 if i > 3 else 0)
        for q in range(3):
            d.rectangle(((x + 1 + 3.4 * q) * k, 21.4 * k, (x + 2.6 + 3.4 * q) * k, 22.2 * k), fill=(170, 160, 140))
        if not front:
            d.rectangle((x * k, 5 * k, (x + 8) * k, 16.4 * k), fill=(36, 44, 56), outline=(60, 72, 88))
    if front:
        d.rectangle((70 * k, 4 * k, 116 * k, 17 * k), fill=(238, 238, 234))
        put(im, 93 * k, 7 * k, "1GB PC2-6400", 3.0 * k, (40, 40, 44))
        put(im, 93 * k, 11 * k, "DDR2-800 CL6", 2.4 * k, (40, 40, 44))
        bars(d, 73 * k, 13.2 * k, 40 * k, 2.8 * k, "ram")
    return im


def artwork(a):
    P = "Nimbus Sans"
    pics = {
        "board": board(), "board_b": board(True, 3.0), "ich": ich(), "contacts": contacts(), "lands": lands(), "ihs": lid(),
        "ic:lan": chip(10, 10, [(0.5, 0.4, "intel", 2.4, P)]), "ic:clock": chip(18.2, 8.2, []).rotate(90, expand=True),
        "ic:smsc": chip(20, 14, [(0.5, 0.4, "SMSC", 4.4, "Nimbus Sans:bold")], 10), "battery": tag(18, 18, [(9, 5, "+", 6), (9, 10, "CR2032", 2.6), (9, 13.4, "3V", 2.4)], 8, None, (196, 197, 196)),
        **{"slot:" + n: slot(n) for n in ("x16", "pci", "x1")}, "dimm:1": dimm(True), "dimm:0": dimm(False), "atx": cells(12, 2, 4.2, COLOURS["cream"]), "atx12": cells(2, 2, 4.2, COLOURS["cream"]),
        "ram_a": module(True), "ram_b": module(False), "supply": supply(), "strip": strip(), "cooler": cooler(), "rev": tag(46, 8, [(23, 4, "REV.: A", 4.4)], 8), "coolertag": tag(13, 40, [], 8), "disk": disk_label(), "diskboard": disk_board(),
        "floor": tag(40, 16, [(20, 4, "450664-013", 3.0)], 8, "floor"), "sheet": perforated(120, 70), "slots": slots_(), "release": release(), "cagetag": tag(36, 5, [(18, 2.5, "LFF HDD", 2.6)], 8),
        "odd": tag(70, 48, [(35, 7, "DVD WRITER", 5), (35, 14, "+5V 1.5A   +12V 1.5A", 3), (35, 20, "CLASS 1 LASER PRODUCT", 3)], 5, "odd"),
    }  # fmt: skip
    pics |= {f"n{i}": tag(9, 11, [(4.5, 5.5, str(i), 11)], 5, None, (182, 185, 187)) for i in range(1, 6)}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 2600, 4600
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
    im.save(f"{a}/d5_inside.png")
    print("[hq] d5_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
