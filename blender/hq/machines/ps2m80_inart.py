"""Printed matter for the inside of the IBM PS/2 Model 80: circuit boards, chips with their leads, sockets seen from
above, labels. One opaque atlas, `ps2m80_inside.png`, serves every inner part. Drawn from ps2m80_inlay.py with the
functions of the Model 77; serial numbers, dates and bar codes of single machines are left out.
"""

import math
import random

import art

from machines import ps2m80_inlay as lay
from machines.ibm5160_open_art import mix, pack, words
from machines.ps2m77_inart import COLOURS as COLOURS77
from machines.ps2m77_inart import chip, danger, edge_socket, key, leads, line, ribbon, weave

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (212, 216, 196)
# board: solder mask, copper under it, pixels a millimetre
LOOK = {"main": ((56, 82, 36), (104, 134, 62), 6), "esdi": ((42, 60, 38), (92, 118, 76), 8), "mem": ((42, 24, 30), (72, 46, 52), 7),
        "x8514": ((46, 30, 33), (78, 56, 58), 7), "x8514m": ((46, 30, 33), (78, 56, 58), 6)}  # fmt: skip
COLOURS = {
    **COLOURS77, "pcbmain": (70, 96, 48), "pcbesdi": (52, 72, 44), "pcbmem": (44, 26, 32), "pcbvideo": (150, 140, 112), "blueknob": (58, 150, 214), "blueknobdark": (38, 108, 168),
    "cream": (206, 200, 184), "clip": (222, 219, 208), "psusteel": (158, 158, 152), "psudark": (98, 98, 94), "cage": (150, 142, 130), "cagedark": (104, 98, 88),
    "goldsteel": (200, 190, 162), "goldlow": (148, 132, 96), "diskblack": (24, 24, 25), "diskmid": (52, 50, 46), "redplug": (150, 44, 36), "wyellow": (228, 184, 44),
    "wblack": (24, 24, 25), "tant": (206, 108, 40), "tantlow": (196, 146, 40), "rustplate": (150, 88, 76), "copper": (186, 108, 58), "ribgrey": (150, 150, 148),
    "foam": (40, 40, 42), "steelgrey": (142, 144, 142), "phenolic": (142, 82, 70), "brassring": (150, 128, 78),
}  # fmt: skip


def board(b, back=False):
    """Both faces of a board: mask, tracks from the leads to plated holes, and the prints."""
    base, copper, k = LOOK[b.name]
    if back:
        base, k = mix(base, (90, 120, 60), 0.2), k * 0.5
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    area = b.w * b.h
    weave(d, rng, b.w, b.h, k, base, copper, b.name == "main", int(area / 55))
    P = lambda x, y: (x * k, (b.h - y) * k)  # noqa: E731

    def via(x, y, r=0.38, ink=(176, 178, 160)):
        x, y = P(x, y)
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=ink)

    spots = []
    for c in b.chips:
        for x, y, (sx, sy) in leads(c):
            o = rng.choice((1.4, 2.5, 3.6))
            x0, y0 = c["a"] + x, c["h"] + y
            x1, y1 = x0 + sx * o, y0 + sy * o
            if 1 < x1 < b.w - 1 and 1 < y1 < b.h - 1:
                if not back:
                    d.line((*P(x0, y0), *P(x1, y1)), fill=mix(base, copper, 0.9), width=2)
                spots.append((x1, y1))
    for x, y in rng.sample(spots, len(spots) // 2):
        near = [q for q in rng.sample(spots, min(40, len(spots))) if 5 < abs(q[0] - x) + abs(q[1] - y) < 60]
        if near:
            u, v = near[0]
            c = min(abs(u - x), abs(v - y))
            sx, sy = (1 if u > x else -1), (1 if v > y else -1)
            pts = [P(*q) for q in ((x, y), (u - sx * c, y), (u, y + sy * c), (u, v))]
            d.line(pts, fill=mix(base, copper, rng.uniform(0.35, 0.95)), width=2)
    for x, y in spots:
        via(x, y)
    for _ in range(int(area / 60)):
        via(rng.uniform(3, b.w - 3), rng.uniform(3, b.h - 3), 0.33)
    for x, y, r in b.holes:
        via(x, y, r + 1.0, (186, 186, 176))
        via(x, y, r, (14, 14, 14))
    if back:
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    if b.name == "esdi":  # the light field of the name, and the label without its number
        d.rectangle((*P(*lay.e(1006, 74)), *P(*lay.e(1176, 116))), fill=(66, 116, 62))
        d.rectangle((*P(*lay.e(1180, 80)), *P(*lay.e(1376, 116))), fill=(196, 198, 194))
    for c in b.chips:
        h = c["d"] / 2 + c["lead"]
        if c["ref"]:
            words(im, k, b.h, c["a"], c["h"] + h + 1.4, c["ref"], 1.7, SILK)
        if b.name == "mem":
            x0, y0, x1, y1 = c["a"] - 3.4, c["h"] - 7.6, c["a"] + 3.4, c["h"] - 13.2
            d.rectangle((*P(x0, y0), *P(x1, y1)), outline=SILK, width=2)
    for x, y, s, size, turn in b.text:
        words(im, k, b.h, x, y, s, size, SILK, turn)
    return im


def pga(n=14, k=9, w=37.4, rings=3):
    """Socket for the 387: holes in three rings."""
    im = Image.new("RGB", (round(w * k),) * 2, (38, 39, 40))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < rings:
                x, y = ((w / 2 + (q - (n - 1) / 2) * 2.54) * k for q in (i, j))
                for r, c in ((0.85, (168, 156, 118)), (0.45, (12, 12, 12))):
                    d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=c)
    return im


def cpu(k=12, w=36.8):
    """Intel 386 of 1987: purple ceramic with the light mark."""
    im = Image.new("RGB", (round(w * k),) * 2, (98, 86, 98))
    d = ImageDraw.Draw(im)
    d.rectangle((5.4 * k, 5.4 * k, 31.4 * k, 31.4 * k), outline=(84, 72, 84), width=3)
    for y, s, px in ((0.3, "intel", 5.6), (0.5, "80386-16", 4.6), (0.68, "© INTEL 1985", 2.6)):
        t = art.text(s, "Nimbus Sans:bold" if y < 0.6 else "Nimbus Sans", px * k, (206, 204, 206), 1)
        im.paste(t, (round(im.width / 2 - t.width / 2), round(im.height * y - t.height / 2)), t)
    return im


def rating(k=9, w=133, h=44):
    """White rating plate of the supply: wording of the photographed one without week, stamps and marks by hand."""
    im = Image.new("RGB", (w * k, h * k), (226, 226, 222))
    d, ink = ImageDraw.Draw(im), (36, 38, 42)
    for x, y, s in ((3, 3, "IBM P/N 90X9109"), (3, 8, "IBM FRU P/N 72X6669"), (70, 2, "INPUT"), (58, 7, "100-125V~50/60 Hz, 4.5A"), (58, 12, "200-240V~50/60 Hz, 2.5A"),
                    (69, 18, "OUTPUT"), (66, 23, "12V   [DC]  7A"), (66, 28, "5V   [DC]  27.25A"), (65, 33, "-12V   [DC]  0.39A"), (62, 38, "225 WATTS OUTPUT")):  # fmt: skip
        d.text((x * k, y * k), s, font=art.font("Nimbus Sans:bold", 3.5 * k), fill=ink)
    return im


def perforated(w, h, k=6, pitch=5.4, bg=(160, 160, 154)):
    """Sheet with staggered round holes and a plain border."""
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    rows, cols = int((h - 8) / (pitch * 0.87)), int((w - 12) / pitch)
    for j in range(rows):
        for i in range(cols - j % 2):
            x = w / 2 + (i - (cols - 1) / 2 + (j % 2) / 2) * pitch
            y = h / 2 + (j - (rows - 1) / 2) * pitch * 0.87
            spot = ((x - 1.95) * k, (y - 1.95) * k, (x + 1.95) * k, (y + 1.95) * k)
            d.ellipse(spot, fill=(26, 26, 27))
            d.arc(spot, 20, 160, fill=(206, 206, 200), width=2)
    return im


def fan(k=8, w=118):
    """The fan in the floor of the supply: dark well with blades and hub; the wire guard before it is geometry."""
    im = Image.new("RGB", (w * k, w * k), (150, 150, 146))
    d, c = ImageDraw.Draw(im), w * k / 2
    d.ellipse((c - 54 * k, c - 54 * k, c + 54 * k, c + 54 * k), fill=(18, 18, 19))
    for i in range(7):
        t = math.tau * i / 7
        rim = ((20, 0), (52, 0.18), (52, 0.72), (20, 0.62))
        d.polygon([(c + r * k * math.cos(t + f), c + r * k * math.sin(t + f)) for r, f in rim], fill=(44, 44, 46))
    d.ellipse((c - 20 * k, c - 20 * k, c + 20 * k, c + 20 * k), fill=(58, 58, 60))
    return im


def artwork(a):
    boards = {
        "main": lay.main(),
        "esdi": lay.esdi(),
        "mem": lay.mem(),
        "x8514": lay.video(),
        "x8514m": lay.video_memory(),
    }
    pics = {}
    for n, b in boards.items():
        pics[n], pics[n + "_b"] = board(b), board(b, True)
        for c in b.chips:
            pics.setdefault(key(c), chip(c, LOOK[n][0]))
    brown = ((112, 80, 62), (34, 24, 18), (184, 156, 96))
    for x0, x1 in set(lay.SLOTS.values()):
        keys = [(x1 - x0) * 0.78] if x1 < 130 else [49, 78]
        pics[f"mca{x1 - x0}"] = edge_socket(x1 - x0, 8.6, 1.27, keys, *brown, k=8, gap=0.8)
    pics |= {"cpu": cpu(), "pga": pga(), "rating": rating(), "danger": danger(k=7), "perf_a": perforated(438, 58)}
    pics |= {
        "fan": fan(),
        "ribbon": ribbon(34),
        "capacity": line("70 MB", 16, 6, (40, 42, 46), (222, 222, 218), size=4.0),
    }
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 6400
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [(x + 1) / w, 1 - (y + p.height - 1) / h, (x + p.width - 1) / w, 1 - (y + 1) / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/ps2m80_inside.png")
    print("[hq] inside atlas", im.size)
    return {"m8in": {"patch": patch, "rects": rects}}
