"""Printed matter for the inside of the Onyx2 rack in one opaque atlas, `onyx2_inside.png`: circuit boards, midplanes, tops of
packages. The boards are drawn from the tables in onyx2_layout.py; their tracks are made up, and no part number is invented."""

import math
import random

import art
from bits import PATCHES

from machines import onyx2_layout as lay
from machines import onyx_plates as plates
from machines.ibm5160_open_art import mix, pack
from machines.onyx_inart import pga, pins, speckle

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

K = 2.6  # pixels a millimetre of a board
GREEN = {"ge": (14, 104, 62), "rm": (14, 104, 62), "dg": (16, 108, 60), "ktown": (12, 112, 62), "node": (62, 104, 84), "io6": (16, 96, 62), "xtown": (14, 104, 62)}
COLOURS = {
    **PATCHES, "alu": (176, 179, 182), "aludark": (132, 135, 139), "sink": (28, 28, 31), "finlight": (150, 154, 158), "copper": (176, 96, 66), "red": (168, 44, 42),
    "pcb": (14, 104, 62), "pcbnode": (62, 104, 84), "slot": (52, 52, 56), "slottop": (74, 74, 78), "tab": (226, 176, 112), "cream": (222, 214, 190), "goldpin": (204, 166, 66),
    "zinc": (182, 188, 192), "zincdark": (120, 126, 130), "fan": (34, 34, 37), "blade": (62, 62, 66), "hub": (196, 196, 190), "drive": (150, 154, 156), "carrier": (24, 24, 27), "void": (8, 8, 9),
    "bus": (176, 178, 178), "orange": (214, 128, 40), "yellow": (232, 190, 52), "simm": (22, 116, 66), "dram": (30, 30, 33),
}  # fmt: skip


def board(name, b):
    """Component side: solder mask, tracks, small parts; panel edge at the left, foot at the bottom."""
    k, rng, base = K, random.Random(name), GREEN[name]
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d = ImageDraw.Draw(im)
    spots = [(p[1], p[2]) for p in b.parts] or [(b.w / 2, b.h / 2)]
    copper = mix(base, (120, 190, 140), 0.5)
    for i in range(1, 6):
        d.line((i * b.w / 6 * k, 0, i * b.w / 6 * k, im.height), fill=mix(base, copper, 0.3), width=1)
    for _ in range(int(b.w * b.h / 260)):
        x, y = rng.choice(spots)
        x, y = x + rng.uniform(-22, 22), y + rng.uniform(-22, 22)
        dx, dy = rng.uniform(-48, 48), rng.uniform(-48, 48)
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        for i in range(rng.choice((2, 4, 6, 8))):
            o = i * 1.2
            pts = [(x, y + o), (x + dx - sx * c, y + o), (x + dx, y + o + sy * c), (x + dx, y + dy)]
            d.line([(u * k, (b.h - v) * k) for u, v in pts], fill=mix(base, copper, rng.uniform(0.35, 0.75)), width=1)
    speckle(im, rng, int(b.w * b.h / 40), ((140, 160, 132), (110, 140, 112)), (0.5, 1.0))
    for _ in range(int(b.w * b.h / 210)):
        x, y = rng.uniform(4, b.w - 4) * k, rng.uniform(4, b.h - 4) * k
        w, h = rng.choice(((5, 3), (3, 5), (8, 4)))
        d.rectangle((x, y, x + w, y + h), fill=(186, 190, 182))
        d.rectangle((x + 1, y + 1, x + w - 1, y + h - 1), fill=rng.choice(((36, 36, 38), (150, 116, 70), (40, 40, 42))))
    for x, y in ((5, 5), (5, b.h - 5), (b.w - 5, 5), (b.w - 5, b.h - 5)):
        d.ellipse((x * k - 5, y * k - 5, x * k + 5, y * k + 5), fill=(196, 180, 120), outline=(40, 60, 40))
    return im


def back(name, b, k=1.4):
    rng, base = random.Random(name + "b"), mix(GREEN[name], (0, 0, 0), 0.12)
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d = ImageDraw.Draw(im)
    for p in b.parts:  # the solder points of every part, as a field
        a, h, w, t = p[1:5]
        for u in range(max(2, round(w / 3))):
            for v in range(max(2, round(t / 3))):
                x, y = (b.w - (a - w / 2 + 3 * u)) * k, (b.h - (h - t / 2 + 3 * v)) * k
                d.point((x, y), fill=(188, 196, 180))
    speckle(im, rng, int(b.w * b.h / 60), ((130, 160, 130), (170, 180, 160)), (0.4, 0.8))
    return im


def midplane(slots, w, h, name, k=1.8):
    """Rear face of a midplane: dark mask with a light grid, as SGI drew it."""
    rng = random.Random(name)
    im = Image.new("RGB", (round(w * k), round(h * k)), (10, 88, 48))
    d = ImageDraw.Draw(im)
    for i in range(1, 10):
        d.line((i * w / 10 * k, 0, i * w / 10 * k, im.height), fill=(150, 196, 160), width=1)
        d.line((0, i * h / 10 * k, im.width, i * h / 10 * k), fill=(150, 196, 160), width=1)
    speckle(im, rng, 2600, ((120, 170, 130), (60, 130, 84)), (0.4, 0.9))
    for x, z, hh in slots:
        d.rectangle(((x - 9) * k, (h - z - hh / 2 - 3) * k, (x + 9) * k, (h - z + hh / 2 + 3) * k), outline=(190, 200, 184), width=1)
    return im


def din(k=5, n=30):
    """Mating face of a cream board connector: five rows of contacts."""
    im = Image.new("RGB", (12 * k, n * 2 * k), (222, 214, 190))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(5):
            x, y = (2 + 2 * j) * k, (1 + 2 * i) * k
            d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(150, 124, 70))
    return im


def perforated(w, h, k=5, p=4.6, bg=(186, 190, 192)):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    for r in range(int(h / p / 0.866) + 1):
        for c in range(int(w / p) + 1):
            x, y = (c + 0.5 + 0.5 * (r % 2)) * p * k, (r + 0.5) * p * 0.866 * k
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(24, 25, 27))
    return im


def flat(w, h, rows, k=6, bg=(232, 232, 226)):
    """Label whose print cannot be read in any source: marks instead of words."""
    rng = random.Random(rows)
    im = Image.new("RGB", (w * k, h * k), bg)
    d = ImageDraw.Draw(im)
    for i in range(rows):
        x, y = 3 * k, (i + 0.8) * h * k / (rows + 0.6)
        while x < (w - 6) * k:
            n = rng.uniform(2, 7) * k
            d.rectangle((x, y, min(x + n, (w - 3) * k), y + 1.3 * k), fill=(96, 96, 98))
            x += n + 1.2 * k
    return im


def himm(k=4):
    """Top of the processor module's heat sink: blocks of fins, three rows of them."""
    w, h = 99, 68
    im = Image.new("RGB", (w * k, h * k), (70, 73, 77))
    d = ImageDraw.Draw(im)
    for r in range(3):
        for i in range(33):
            d.rectangle((i * 3 * k, (r * 23) * k, i * 3 * k + 7, (r * 23 + 21) * k), fill=(196, 199, 202))
    return im


SHINE = {"himm": (0.35, 0.6), "perf": (0.4, 0.4), "c:alu": (0.35, 0.6), "c:zinc": (0.35, 0.5), "c:finlight": (0.35, 0.6), "c:goldpin": (0.3, 0.7), "c:bus": (0.35, 0.6)}


def artwork(a):
    pics = {n: board(n, b) for n, b in lay.BOARDS.items()}
    pics |= {"back_" + n: back(n, b) for n, b in lay.BOARDS.items()}
    pics |= {"mid_gfx": midplane(lay.GFX_PLUGS, lay.WIDE, lay.GFX_H, "g"), "mid_cpu": midplane(lay.CPU_PLUGS, lay.WIDE, lay.CPU_H, "c")}
    pics |= {"pga": pga((150, 154, 156)), "sinkp": pins(12, 9, (26, 26, 29), (52, 52, 56)), "din": din(), "perf": perforated(120, 60), "himm": himm(), "label": flat(60, 34, 6), "drivelabel": flat(90, 60, 9)}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 3000
    at, used = pack(pics, w, 5200)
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
    im.save(f"{a}/onyx2_inside.png")
    keep = dict(plates.SHINE)
    plates.SHINE.update(SHINE)
    plates.shine(pics, at, w, h, f"{a}/onyx2_inside_shine.png")
    plates.SHINE.clear()
    plates.SHINE.update(keep)
    print("[hq] onyx2_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}


__all__ = ["art", "artwork"]
