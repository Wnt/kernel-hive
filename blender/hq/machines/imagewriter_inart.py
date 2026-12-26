"""Printed matter for the inside of the ImageWriter: the two boards, chip tops, switches. The layout of the tracks is an ESTIMATE."""

import math
import random

import art
from machines import imagewriter_inside as inside
from machines.dialogue80_inart import dip_top
from machines.ibm5160_open_art import COLOURS, mix, pack, switches, tracks

MASK, COPPER, SILK = (26, 92, 62), (78, 148, 104), (220, 224, 212)


def board(b, back, say=()):
    k = 5.0
    base = mix(MASK, (0, 0, 0), 0.15) if back else MASK
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = art.ImageDraw.Draw(im), random.Random(b.name + str(back))
    pins = list(b.pins()) or [(rng.uniform(3, b.w - 3), rng.uniform(3, b.h - 3)) for _ in range(60)]
    tracks(d, rng, pins, b.w, b.h, k, base, COPPER, int(b.w * b.h / 110))
    r = 0.85 * k
    for x, y in pins:
        d.ellipse((x * k - r, (b.h - y) * k - r, x * k + r, (b.h - y) * k + r), fill=(196, 198, 190))
    if back:
        return im.transpose(art.Image.FLIP_LEFT_RIGHT)
    for x, y, s, mm in say:
        d.text((x * k, (b.h - y) * k), s, font=art.font("Nimbus Sans", mm * k * 1.37), fill=SILK, anchor="mm")
    return im


def open_art(a):
    b, p = inside.logic(), inside.panel_board()
    pics = {b.name: board(b, False, ((176, 28, "SW2", 2.2), (176, 58, "SW1", 2.2))), b.name + "_b": board(b, True), p.name: board(p, False), p.name + "_b": board(p, True), "switches": switches()}
    for d in b.dips:
        if d[6] != "switch":
            pics[f"ic:{d[5]}:{d[2]}:{d[6]}"] = dip_top(d[5], d[2], d[3], d[6])
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | {"alu": (176, 178, 178)}).items()}
    w = 2048
    at, used = pack(pics, w, 5000)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        q = pics[n]
        im.paste(q, (x, y))
        r = [x / w, 1 - (y + q.height) / h, (x + q.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, q.width / q.height]
    im.save(f"{a}/iw_inside.png")
    print("[hq] iw_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
