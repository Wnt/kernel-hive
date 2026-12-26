"""Printed matter for the inside of the Gould 5000: plain circuit boards, chip tops, windings, the edge of the paper stack.
One opaque sheet, `g5_inside.png`. No picture shows the inside, so nothing here carries a word or a number.
"""

import math
import random

import art
from machines import gould5000_layout as lay
from machines.dialogue80_inart import dip_top, fins, winding
from machines.ibm5160_open_art import COLOURS, mix, pack, tracks

MORE = {
    "paper": (238, 236, 226), "tyre": (34, 34, 36), "alu": (176, 178, 178), "cast2": (138, 141, 142), "motor": (62, 66, 70), "pumpgreen": (74, 96, 88),
    "amber": (112, 66, 34), "capblack": (26, 26, 28), "tray": (158, 160, 157), "lam": (62, 64, 68), "copper2": (176, 96, 50), "hose": (196, 190, 170),
    "bluecan": (52, 84, 136), "phenolic": (120, 74, 44), "groove": (30, 31, 33), "liner": (206, 200, 184), "rubber": (48, 48, 51),
}  # fmt: skip
MASK, COPPER = (34, 96, 58), (96, 156, 104)


def board(b, back):
    k = 4.0
    base = mix(MASK, (0, 0, 0), 0.15) if back else MASK
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng, pins = art.ImageDraw.Draw(im), random.Random(b.name + str(back)), list(b.pins())
    tracks(d, rng, pins, b.w, b.h, k, base, COPPER, 380)
    for x, y in pins:
        q, r = (x * k, (b.h - y) * k), 0.85 * k
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=(196, 198, 190))
    for i in range(50):  # contacts along the rear edge, where the board plugs in
        y = (18 + 4.3 * i) * k
        d.rectangle((0, y, 8 * k, y + 2.6 * k), fill=(204, 168, 88))
    return im.transpose(art.Image.FLIP_LEFT_RIGHT) if back else im


def stack(w, h, k=5, seed=3):
    """Edge of a pile of fan-fold paper."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (228, 225, 213))
    d, rng = art.ImageDraw.Draw(im), random.Random(seed)
    for y in range(0, im.height, 3):
        d.line((0, y, im.width, y), fill=mix((228, 225, 213), (150, 146, 134), rng.uniform(0.05, 0.6)), width=1)
    return im


def styli(k=8):
    """Two staggered rows of writing points, 100 to the inch over 11 inches: 1100 marks, every one drawn."""
    im = art.Image.new("RGB", (2200, 4 * k), (46, 42, 38))
    d = art.ImageDraw.Draw(im)
    for i in range(1100):
        y = (1.35 if i % 2 else 2.35) * k
        d.rectangle((2 * i, y - 1, 2 * i, y + 1), fill=(222, 190, 118))
    return im


def open_art(a):
    pics = {"copper": winding((176, 96, 50)), "fins": fins(), "styli": styli(), "edge": stack(140, 100), "ic::14:chip": dip_top("", 14, 7.62, "chip"),
            "ic::16:chip": dip_top("", 16, 7.62, "chip"), "ic::24:chip": dip_top("", 24, 15.24, "chip")}  # fmt: skip
    for b in lay.boards():
        pics |= {b.name: board(b, False), b.name + "_b": board(b, True)}
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE).items()}
    w = 2400
    at, used = pack(pics, w, 5000)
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
    im.save(f"{a}/g5_inside.png")
    print("[hq] g5_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
