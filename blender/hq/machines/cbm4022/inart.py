"""Printed matter for the inside of the Commodore 4022: its circuit board, chip tops, the label of the transformer, plain colours.
One opaque sheet, `cbm4022_inside.png`. Chips and their numbers are from the circuit drawing; tracks are invented."""

import math
import random

import art
from machines.cbm4022 import layout as lay
from machines.dialogue80.inart import dip_top, winding
from machines.ibm5160.open_art import COLOURS, mix, pack, tracks

MASK, COPPER, SILK = (30, 82, 52), (92, 146, 104), (222, 226, 214)
MORE = {
    "lam": (122, 118, 108), "bobbin": (206, 196, 164), "cream": (226, 216, 190), "steelgrey": (152, 156, 156), "capwrap": (42, 62, 116), "hood": (27, 27, 29),
    "capstripe": (206, 206, 200), "sink": (52, 53, 56), "flex": (188, 126, 62), "fuseglass": (168, 176, 172),
}  # fmt: skip


def board(b, back):
    k = 6.0
    base = mix(MASK, (0, 0, 0), 0.18) if back else MASK
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng, pins = art.ImageDraw.Draw(im), random.Random("cbm4022" + str(back)), list(b.pins())
    for _ in range(150):  # joints of the small parts
        pins.append((rng.uniform(6, b.w - 6), rng.uniform(5, b.h - 5)))
    tracks(d, rng, pins, b.w, b.h, k, base, COPPER, 420)
    for x, y in pins:
        q, r = (x * k, (b.h - y) * k), 0.8 * k
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=(196, 198, 190))
    if back:
        return im.transpose(art.Image.FLIP_LEFT_RIGHT)
    f = art.font("Helvetica", 2.8 * k)
    for x, y, s in ((60, 91, "commodore"), (100, 91, "PRINTER 4022"), (4, 34, "P1"), (52, 84, "P2")):
        d.text((x * k, (b.h - y) * k), s, font=f, fill=SILK)
    return im


def label(w=44.0, h=24.0, k=14):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (222, 218, 202))
    d, f = art.ImageDraw.Draw(im), art.font("Helvetica", 3.4 * k)
    for i, s in enumerate(("TRANSFORMER", "PRI 240V 50Hz", "SEC 24V 5V")):
        d.text((w / 2 * k, (5 + 7 * i) * k), s, font=f, fill=(46, 44, 42), anchor="mm")
    return im


def open_art(a):
    b = lay.board()
    pics = {b.name: board(b, False), b.name + "_b": board(b, True), "copper": winding((176, 96, 50)), "trafo": label()}
    for _, _, n, wide, _, text, kind, _ in b.dips:
        pics[f"ic:{text}:{n}:{kind}"] = dip_top(text, n, wide, kind)
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE).items()}
    w = 2048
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
    im.save(f"{a}/cbm4022_inside.png")
    print("[hq] cbm4022_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
