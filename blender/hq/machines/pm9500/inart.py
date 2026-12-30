"""Printed matter for the inside of the Power Macintosh 9500: logic board, cards, modules, chip tops, connector faces. One opaque atlas,
`pm9500_inside.png`, serves every inner part. The board is drawn from layout.py in the frame of its photo (u right, v down).
A print that cannot be read in the pictures is drawn as grey bars; serial numbers are left out."""

import math
import random

import art
from bits import PATCHES
from machines.pm9500 import layout as lay
from machines.quadra800 import inart as q8
from machines.ibm5160.open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
MASK, COPPER, SILK, TIN = (100, 100, 60), (126, 126, 80), (214, 216, 200), (184, 188, 180)
GREEN, LEAF = (26, 104, 62), (66, 150, 92)  # cards and memory modules
COLOURS = {
    **PATCHES, **q8.COLOURS, "body": (45, 45, 52), "tant": (196, 150, 74), "mica": (196, 184, 150), "cream": (220, 212, 178), "pci": (228, 220, 194), "cpusock": (74, 52, 42), "dimm": (26, 26, 29),
    "latch": (232, 230, 220), "molex": (232, 230, 220), "ribbonedge": (150, 150, 158), "flatplug": (52, 52, 58), "alu": (172, 176, 180), "edge": (104, 116, 70), "cardedge": (92, 140, 96), "cardback": (24, 92, 56),
    "wpurple": (120, 74, 160), "wpink": (222, 120, 160), "wgrey": (150, 150, 154), "wyellow": (222, 196, 60), "worange": (222, 116, 44), "fan": (44, 46, 52), "fanbox": (226, 222, 208), "ledred": (176, 44, 48),
    "cdgrey": (148, 158, 164), "cddark": (112, 122, 130), "bluechip": (34, 58, 92), "battery": (228, 226, 230), "plug": (30, 30, 33), "sheath": (176, 178, 180),
}  # fmt: skip


def chip_pins(c):
    yield from q8.chip_pins(c)


def through():
    """(u, v) of every soldered pin that goes through the board."""
    for v in lay.DIMMS:
        for i in range(84):
            u = lay.DIMM[0] + 4.4 + 127.2 * i / 83
            if min(abs(u - q) for q in lay.KEYS) > 2:
                yield from ((u, v - 2.6 + (i % 2) * 1.3), (u, v + 1.3 + (i % 2) * 1.3))
    for v in lay.PCIS:
        for i in range(60):
            u = lay.PCI[0] + 4.5 + 78 * i / 59
            yield from ((u, v - 2.4 + (i % 2) * 1.2), (u, v + 1.2 + (i % 2) * 1.2))
    for i in range(80):
        u = lay.CPU[0] + 4 + 100.5 * i / 79
        yield from ((u, lay.CPU[2] - 3), (u, lay.CPU[2] + 3))
    for u0, n, v in ((lay.SCSI[0] + 4.7, 25, 12), (lay.SCSI2[0] + 4, 25, 16.8), (lay.FLOPPY[0] + 5.3, 10, 13)):
        for i in range(n):
            yield from ((u0 + 2.54 * i, v), (u0 + 2.54 * i, v + 2.54))
    for u0, n in ((lay.POWER22[0] + 3, 11), (lay.POWER10[0] + 2.1, 5)):
        for i in range(n):
            yield from ((u0 + 4.2 * i, 16.5), (u0 + 4.2 * i, 21.5))


def board(back=False, k=7.0):
    w, h = lay.W, lay.H
    base = mix(MASK, (0, 0, 0), 0.1) if back else MASK
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(9500 + back)
    box = lambda u0, v0, u1, v1, c: d.rectangle((u0 * k, v0 * k, u1 * k, v1 * k), fill=c)  # noqa: E731
    leaf = mix(base, (52, 92, 52), 0.6)  # the greener ground where the copper planes end
    for q in (
        (0, 0, 324, 3),
        (0, 0, 13, 350),
        (13, 208, 30, 350),
        (166, 30, 176, 176),
        (100, 60, 128, 130),
        (200, 326, 324, 350),
        (228, 224, 324, 232),
    ):
        box(*q, mix(base, leaf, 0.55))
    pins = list(through())
    marks = pins + [(u, v) for c in lay.CHIPS for u, v, *_ in chip_pins(c)]
    for n, p, *pts in ((26, 0.9, (164, 60), (176, 60)), (30, 0.9, (189, 246), (207, 246)), (30, 0.9, (188, 294), (207, 294)), (34, 0.9, (228, 238), (250, 238)), (34, 0.9, (228, 286), (249, 286)),
                       (22, 1.0, (120, 226), (134, 240), (159, 246)), (20, 1.0, (120, 290), (159, 296)), (24, 0.9, (230, 229), (300, 229), (306, 236), (306, 300))):  # fmt: skip
        q8.track(d, k, n, p, *pts, col=mix(base, COPPER, 0.6))
    for _ in range(760 if not back else 460):
        x0, y0 = rng.choice(marks)
        near = [p for p in rng.sample(marks, 50) if 5 < abs(p[0] - x0) + abs(p[1] - y0) < 70]
        if near:
            x1, y1 = rng.choice(near)
            c = min(abs(x1 - x0), abs(y1 - y0), 6.0)
            sx, sy = math.copysign(1, x1 - x0), math.copysign(1, y1 - y0)
            pts = [(x0, y0), (x1 - sx * c, y0), (x1, y0 + sy * c), (x1, y1)] if rng.random() < 0.6 else [(x0, y0), (x0, y1 - sy * c), (x0 + sx * c, y1), (x1, y1)]  # fmt: skip
            d.line(
                [(x * k, y * k) for x, y in pts],
                fill=mix(base, COPPER, rng.uniform(0.3, 0.8)),
                width=max(1, round(0.3 * k)),
            )
    for _ in range(1100):  # plated holes
        x, y, r = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k, 0.34 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 152, 108))
    r = (0.6 if back else 0.5) * k
    for x, y in pins:
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=TIN if back else (156, 158, 130))
    small = [
        (rng.uniform(u0, u1), rng.uniform(v0, v1))
        for u0, v0, u1, v1, n in lay.DENSE
        for _ in range(n // (2 if back else 1))
    ]
    if back:
        small += [(rng.uniform(c[1], c[3]), rng.uniform(c[2], c[4])) for c in lay.CHIPS if c[6] > 40 for _ in range(7)]
        for x, y, a, b in (
            (128, 30, 9, 13),
            (144, 30, 9, 13),
            (108, 32, 7, 11),
            (96, 32, 7, 11),
            (120, 32, 7, 11),
            (228, 262, 6, 12),
            (228, 292, 6, 12),
        ):  # chips seen through the frame
            for s in (-1, 1):
                box(x + s * (a / 2 + 0.7) - 0.7, y - b / 2, x + s * (a / 2 + 0.7) + 0.7, y + b / 2, TIN)
            box(x - a / 2, y - b / 2, x + a / 2, y + b / 2, COLOURS["body"])
    else:
        prints(im, d, k)
    solid = [(c[1] - 2.4, c[2] - 2.4, c[3] + 2.4, c[4] + 2.4) for c in lay.CHIPS] + [
        (u - 5, v - 5, u + 5, v + 5) for u, v in lay.CANS
    ]
    for x, y in small:
        if not back and any(a < x < c and b < y < e for a, b, c, e in solid):
            continue
        a, b = rng.choice(((1.5, 0.75), (0.75, 1.5), (1.0, 0.55), (0.55, 1.0), (1.7, 1.0)))
        col = rng.choice(((158, 128, 92), (52, 52, 56), (44, 44, 48), (170, 146, 108)))
        box(x - a, y - b, x + a, y + b, (206, 208, 200))
        box(*((x - a * 0.55, y - b, x + a * 0.55, y + b) if a > b else (x - a, y - b * 0.55, x + a, y + b * 0.55)), col)
    for u, v, q in lay.HOLES:
        ring = q + (4.2 if q > 2.4 else 1.4)
        d.ellipse(
            ((u - ring) * k, (v - ring) * k, (u + ring) * k, (v + ring) * k),
            fill=(52, 104, 62) if q > 2.4 else (168, 170, 150),
        )
        d.ellipse(((u - q) * k, (v - q) * k, (u + q) * k, (v + q) * k), fill=(14, 14, 12))
    u, v, a, b = lay.SLOT
    d.rounded_rectangle(
        ((u - a / 2) * k, (v - b / 2) * k, (u + a / 2) * k, (v + b / 2) * k), b / 2 * k, fill=(14, 14, 12)
    )
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def prints(im, d, k):
    """Pads of the chips and the places left empty, outlines, words."""

    def pad(u, v, a, b, col=TIN):
        d.rectangle(((u - a / 2) * k, (v - b / 2) * k, (u + a / 2) * k, (v + b / 2) * k), fill=col)

    ink, thin = mix(MASK, SILK, 0.85), max(1, round(0.18 * k))
    for c in lay.CHIPS:
        for u, v, way, p in chip_pins(c):
            pad(u, v, *((2.0, p * 0.55) if way == "u" else (p * 0.55, 2.0)))
        g = 1.4 if min(c[3] - c[1], c[4] - c[2]) > 15 else 0.6
        d.rectangle(
            ((c[1] - g - 1) * k, (c[2] - g - 1) * k, (c[3] + g + 1) * k, (c[4] + g + 1) * k),
            outline=mix(MASK, SILK, 0.55),
            width=thin,
        )
    for u0, v0, u1, v1, nv, _nu in lay.EMPTY:
        for i in range(nv):
            for v in (v0, v1):
                pad((u0 + u1) / 2 + (i - (nv - 1) / 2) * 1.27, v, 0.6, 2.0)
        d.rectangle((u0 * k, (v0 + 1.6) * k, u1 * k, (v1 - 1.6) * k), outline=ink, width=thin)
    for u, v in lay.CANS:
        d.rectangle(((u - 3.7) * k, (v - 3.7) * k, (u + 3.7) * k, (v + 3.7) * k), outline=ink, width=thin)
        for s in (-1, 1):
            pad(u + s * 3.6, v, 2.0, 1.0)
    for q in (lay.SCSI2, lay.BATTERY, lay.LEDS):
        d.rectangle(((q[0] - 1) * k, (q[1] - 1) * k, (q[2] + 1) * k, (q[3] + 1) * k), outline=ink, width=thin)
    d.rectangle(
        (15 * k, 84 * k, 33 * k, 115 * k), outline=(210, 212, 204), width=round(1.2 * k)
    )  # tinned frame round the Ethernet transformer
    for q in ((177, 343, 234, 348.6), (317, 198, 323, 250)):  # two white labels, their numbers left out
        d.rectangle([q[0] * k, q[1] * k, q[2] * k, q[3] * k], fill=(230, 230, 222))
    for s, u, v, mm, turn in lay.SILK:
        q8.put(im, k, u, v, s, mm, SILK, turn, FONT)


def apple(d, x, y, r, ink, bg):
    """Small sign of the maker, one colour."""
    d.ellipse((x - r, y - r * 0.9, x + r * 0.25, y + r), fill=ink)
    d.ellipse((x - r * 0.25, y - r * 0.9, x + r, y + r), fill=ink)
    d.ellipse((x + r * 0.55, y - r * 0.55, x + r * 1.35, y + r * 0.3), fill=bg)
    d.ellipse((x - r * 0.05, y - r * 1.7, x + r * 0.45, y - r * 0.95), fill=ink)


def top(w, h, words, turn=0, k=13, bg=None, dimples=None, ink=(176, 176, 178)):
    """Upper face of a chip as it lies in the picture. "-" is a line that cannot be read: a grey bar."""
    bg = bg or COLOURS["body"]
    a, b = (h, w) if turn in (90, -90) else (w, h)
    im = Image.new("RGB", (round(a * k), round(b * k)), bg)
    d, rng = ImageDraw.Draw(im), random.Random(len(words) + round(w * 7 + h))
    rows = words.split("|") if words else []
    left = 0.14 * a
    mark = rows.pop(0)[1:] if rows and rows[0].startswith("@") else ""
    n = max(len(rows), 1)
    step = min(b * 0.74 / n, 3.6)
    if mark:
        x, y, r = (left + 0.045 * a) * k, (b / 2 - (n - 1) / 2 * step) * k, 0.055 * a * k
        if mark == "apple":
            apple(d, x, b * 0.24 * k, r, ink, bg)
        elif mark == "ti":  # outline of a state with letters: only its block shape at this size
            d.polygon(
                [
                    (x - r, y - r),
                    (x, y - r),
                    (x, y - r * 0.2),
                    (x + r, y),
                    (x + r * 0.6, y + r * 0.6),
                    (x, y + r * 1.4),
                    (x - r * 0.4, y + r * 0.4),
                    (x - r * 1.4, y),
                ],
                fill=ink,
            )
        elif mark == "crystal":
            for i in range(5):
                d.line(
                    (x - r + i * r * 0.5, y - r, x - r + i * r * 0.5 - r * 0.4, y + r),
                    fill=ink,
                    width=max(1, round(r * 0.22)),
                )
        left += 0.14 * a if mark != "apple" else 0
    for i, s in enumerate(rows):
        y = (b / 2 + (i - (n - 1) / 2) * step + (0.08 * b if mark == "apple" else 0)) * k
        mm = min(step * 0.62, 1.7)
        if s == "-":
            x = left * k
            for _ in range(rng.randint(2, 3)):
                q = rng.uniform(0.1, 0.26) * a * k
                if x + q > 0.88 * a * k:
                    break
                d.rectangle((x, y - mm * k * 0.34, x + q, y + mm * k * 0.34), fill=mix(bg, ink, 0.55))
                x += q + mm * k * 0.5
            continue
        x = left * k
        if s.startswith("(M)"):
            r = mm * k * 0.5
            d.ellipse((x, y - r, x + 2 * r, y + r), outline=ink, width=2)
            d.text((x + r, y), "M", font=art.font(BOLD, r * 1.2), fill=ink, anchor="mm")
            x, s = x + 2.6 * r, s[3:].strip()
        f = art.font(FONT, mm * k * 1.38)
        f = art.font(FONT, mm * k * 1.38 * min(1, (0.92 * a * k - x) / f.getlength(s)))
        d.text((x, y), s, font=f, fill=ink, anchor="lm")
    im = im.rotate(turn, expand=True) if turn else im
    d = ImageDraw.Draw(im)
    if dimples if dimples is not None else min(w, h) > 22:
        for x in (0.12, 0.88):
            for y in (0.12, 0.88):
                r = 0.035 * w * k
                d.ellipse((w * k * x - r, h * k * y - r, w * k * x + r, h * k * y + r), fill=mix(bg, (0, 0, 0), 0.55))
    else:
        d.ellipse((0.7 * k, 0.7 * k, 1.6 * k, 1.6 * k), fill=mix(bg, (0, 0, 0), 0.5))
    return im


def socket(ln, wide, keys, n, col, slit, spring, k=9, gap=1.6):
    """Edge connector from above: the slit with its springs on both sides, whole across at the keys."""
    im = Image.new("RGB", (round(ln * k), round(wide * k)), col)
    d, c = ImageDraw.Draw(im), wide / 2
    d.rectangle((2.6 * k, (c - gap) * k, (ln - 2.6) * k, (c + gap) * k), fill=slit)
    for i in range(n):
        x = (3.4 + (ln - 6.8) * (i + 0.5) / n) * k
        for s in (-1, 1):
            d.rectangle(
                (x - 0.28 * k, (c + s * gap * 0.72 - 0.35) * k, x + 0.28 * k, (c + s * gap * 0.72 + 0.35) * k),
                fill=spring,
            )
            d.rectangle(
                (
                    x - 0.24 * k,
                    (c + s * (wide / 2 - 0.75) - 0.35) * k,
                    x + 0.24 * k,
                    (c + s * (wide / 2 - 0.75) + 0.35) * k,
                ),
                fill=mix(col, (0, 0, 0), 0.35),
            )
    for x in keys:
        d.rectangle(((x - 1.0) * k, (c - gap) * k, (x + 1.0) * k, (c + gap) * k), fill=col)
    return im


def ribbon(n):
    """Light grey flat cable, one red edge."""
    im = Image.new("RGB", (16, n * 8), (172, 172, 182))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 16, i * 8), fill=(138, 138, 150), width=2)
        d.line((0, i * 8 + 4, 16, i * 8 + 4), fill=(194, 194, 202), width=2)
    d.rectangle((0, 0, 16, 7), fill=(172, 60, 62))
    return im


def artwork(a):
    from machines.pm9500 import cardart as cards
    from machines.pm9500 import labels as lab

    pics = {"board": board(), "board_b": board(True, 4.4), "ribbon": ribbon(50), "slots": q8.slots(), "winding": q8.winding(), "cap200": q8.smoothing(), "solderside": q8.solderside(),
            "molex11": q8.molex(11), "molex5": q8.molex(5), "header25": q8.header(25, 2.54, 9.0).rotate(90, expand=True), "header20": q8.header(10, 2.54, 9.0).rotate(90, expand=True),
            "dimmsock": socket(136, 8.0, (lay.KEYS[0] - lay.DIMM[0], lay.KEYS[1] - lay.DIMM[0]), 84, COLOURS["dimm"], (8, 8, 9), (150, 140, 100)),
            "romsock": socket(122, 8.4, (lay.ROMKEYS[0] - lay.ROM[0], lay.ROMKEYS[1] - lay.ROM[0]), 80, COLOURS["latch"], (70, 62, 48), (176, 160, 110)),
            "pci": socket(87, 9.2, (lay.PCIKEY - lay.PCI[0],), 60, COLOURS["pci"], (64, 48, 38), (178, 160, 110)),
            "cpusock": socket(108.5, 9.6, (lay.CPUKEY - lay.CPU[0],), 80, COLOURS["cpusock"], (20, 14, 12), (168, 144, 92))}  # fmt: skip
    seen = {}
    for c in lay.CHIPS:
        key = (round(c[3] - c[1], 1), round(c[4] - c[2], 1), c[8], c[9])
        if key not in seen:
            seen[key] = c[0]
            pics["ic:" + c[0]] = top(c[3] - c[1], c[4] - c[2], c[8], c[9])
        for n in (c[6], c[7]):
            if n:
                pics.setdefault(f"pins{n}", q8.pinrow(n, 0.8))
    pics |= cards.pictures() | lab.labels()
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4000, 6400
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p.convert("RGB"), (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    for c in lay.CHIPS:  # the same print is drawn once
        rects["ic:" + c[0]] = rects["ic:" + seen[(round(c[3] - c[1], 1), round(c[4] - c[2], 1), c[8], c[9])]]
    im = im.resize((round(w * 0.92), round(h * 0.92)), Image.LANCZOS)
    im.save(f"{a}/pm9500_inside.png")
    print("[hq] pm9500_inside", *im.size)
    return {"xt": {"rects": rects, "patch": patch}}
