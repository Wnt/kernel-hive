"""Printed matter for the inside of the MPS-803: its one circuit board, chip tops, the label of the transformer, plain colours.
One opaque sheet, `mps_inside.png`. The places come from mps803_layout.board()."""

import math
import random

import art
from machines.mps803 import layout as lay
from machines.dialogue80.inart import dip_top, winding
from machines.ibm5160.open_art import COLOURS, mix, pack, tracks

MASK, COPPER, SILK = (26, 34, 30), (58, 146, 84), (206, 210, 200)
MORE = {
    "lam": (134, 128, 116), "bobbin": (212, 158, 84), "cream": (226, 216, 190), "motor": (190, 164, 98), "gearwhite": (222, 214, 192), "sheet": (186, 190, 186),
    "wgy": (120, 178, 60), "sleeve": (120, 112, 100), "capwrap": (40, 41, 48), "fuseglass": (168, 176, 172), "hood": (27, 27, 29), "capstripe": (206, 206, 200),
}  # fmt: skip


def board(b, back):
    k = 7.0
    base = mix(MASK, (0, 0, 0), 0.2) if back else MASK
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng, pins = art.ImageDraw.Draw(im), random.Random("mps803" + str(back)), list(b.pins())
    for _ in range(170):  # joints of the small parts
        pins.append((rng.uniform(6, b.w - 6), rng.uniform(66, b.h - 6)))
    tracks(d, rng, pins, b.w, b.h, k, base, COPPER, 260)
    for x, y in pins:
        q, r = (x * k, (b.h - y) * k), 0.8 * k
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=(196, 198, 190))
    if back:
        return im.transpose(art.Image.FLIP_LEFT_RIGHT)
    f = art.font("Helvetica", 2.6 * k)
    for x, y, s in ((8, 77, "B48W 005-2"), (70, 8, "24V"), (62, 13, "5V")):
        d.text((x * k, (b.h - y) * k), s, font=f, fill=SILK)
    for x in (26, 40, 55):  # three empty places for chips
        d.rectangle((x * k, (b.h - 126) * k, (x + 9) * k, (b.h - 88) * k), outline=SILK, width=2)
    return im


def label(w=39.0, h=66.0, k=14):
    im = art.Image.new("RGB", (round(h * k), round(w * k)), MORE["lam"])
    d = art.ImageDraw.Draw(im)
    for i in range(0, im.width, 7):
        d.line((i, 0, i, im.height), fill=mix(MORE["lam"], (90, 86, 78), 0.35))
    ink, f, g = (46, 44, 42), art.font("Helvetica", 6.0 * k), art.font("Helvetica", 4.0 * k)
    d.text((14 * k, 3 * k), "U32149001", font=f, fill=ink)
    for i, (s, t) in enumerate((("240V ORN", "RED 19V"), ("220V BRN", "BLU 9.5V"), ("0V WHT", ""))):
        d.text((6 * k, (13 + 8 * i) * k), s, font=g, fill=ink)
        d.text((38 * k, (13 + 8 * i) * k), t, font=g, fill=ink)
    return im.rotate(90, expand=True)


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
    im.save(f"{a}/mps_inside.png")
    print("[hq] mps_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
