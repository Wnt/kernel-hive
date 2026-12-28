"""Artwork for the inside of the Apollo 15-inch colour monitor: five circuit boards, bare chip tops and plain colours in one opaque atlas,
`dnmon_inside.png`. The boards are an ESTIMATE, so they carry part numbers of their own row only (R12, C4) and no maker's words."""

import math
import random

from machines import mon_dn3500_layout as lay
from machines import mon_xl1200_inart as sister
from machines.ibm5160_open_art import pack, tracks

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = sister.SILK
PAINT = sister.PAINT | {
    "pcbd": (150, 122, 74),
    "coil": (30, 30, 32),
    "tapewhite": (208, 204, 192),
    "ferrite": (44, 43, 44),
    "potting": (66, 40, 34),
    "bakelite": (58, 34, 26),
}
# board: mask, tracks, pixels a millimetre, how dense the tracks run. Brown single-sided paper for power, green for the signals
LOOK = {
    "dn_defl": ((158, 120, 66), (138, 100, 52), 5.0, 240), "dn_supp": ((158, 120, 66), (138, 100, 52), 5.0, 260), "dn_video": ((34, 88, 60), (60, 122, 82), 6.0, 130),
    "dn_neck": ((34, 88, 60), (60, 122, 82), 6.0, 130), "dn_ctrl": ((158, 120, 66), (138, 100, 52), 6.0, 150),
}  # fmt: skip
SIGN = {
    "res": "R",
    "bigres": "R",
    "teal": "R",
    "bluer": "R",
    "diode": "D",
    "disc": "C",
    "can": "C",
    "orangecap": "C",
    "pot": "VR",
}


def board(b):
    base, copper, k, dense = LOOK[b.name]
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name)
    pins = [*b.pins(), *((q[1], q[2]) for q in b.bits)]
    tracks(d, rng, pins, b.w, b.h, k, base, copper, int(b.w * b.h / dense))
    ink = SILK if base[1] > base[0] else (240, 232, 214)
    n = {}
    for kind, x, y, turn, kw in b.bits:
        s = SIGN.get(kind, "L")
        n[s] = n.get(s, 0) + 1
        if kind == "can":
            q = kw["d"] / 2 + 0.7
            d.ellipse([(x - q) * k, (b.h - y - q) * k, (x + q) * k, (b.h - y + q) * k], outline=ink)
            off = q + 1.2
        else:
            u, v = lay.SMALL.get(kind, (kw.get("w", 12) / 2 + 0.6, kw.get("d", 12) / 2 + 0.6))
            u, v = (v, u) if turn == 90 else (u, v)
            d.rectangle([(x - u) * k, (b.h - y - v) * k, (x + u) * k, (b.h - y + v) * k], outline=ink)
            off = v + 1.0
        sister.words(im, k, b.h, x, y + off, f"{s}{n[s]}", 1.3, ink)
    for i, (a, h, legs, wide, turn, *_) in enumerate(b.dips):
        u, v = wide / 2 + 1.2, legs * 1.27 + 0.8
        u, v = (v, u) if turn else (u, v)
        d.rectangle([(a - u) * k, (b.h - h - v) * k, (a + u) * k, (b.h - h + v) * k], outline=ink)
        sister.words(im, k, b.h, a, h + v + 1.2, f"IC{i + 1}", 1.5, ink)
    for x, y in b.pins():
        q = (x * k, (b.h - y) * k)
        d.ellipse((q[0] - 0.85 * k, q[1] - 0.85 * k, q[0] + 0.85 * k, q[1] + 0.85 * k), fill=(176, 176, 166))
    return im


def open_art(a):
    boards = lay.boards()
    pics = {n: board(b) for n, b in boards.items()}
    pics |= {n: p for n, p in sister.stickers().items() if n in ("volt", "x2", "tapemark")}
    for s, n, wide, kind in {(d[5], d[2], d[3], d[6]) for b in boards.values() for d in b.dips}:
        pics[f"ic:{s}:{n}:{kind}"] = sister.chip(s, n, wide, kind)
    pics["tapemark"] = Image.new("RGB", (40, 40), (222, 196, 40))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in PAINT.items()}
    w, h = 2600, 3600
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
    im.save(f"{a}/dnmon_inside.png")
    return {"xt": {"rects": rects, "patch": patch}}
