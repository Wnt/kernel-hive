"""Printed matter for the inside of Deep Blue: the boards of a thin node after IBM's top view (volume 3, figures 1-10 and 1-12), the
switch board after the parts catalogue. The faces of the boards are ESTIMATE: IBM's drawings give outlines and connectors only."""

import random

import art
from art import Image

from machines.deepblue_art import FLAT, ZINC2, dsub
from machines.ibmz14_pic import Pic, look

K = 2.6
GREEN = ((26, 78, 54), 0.42, 0.0)
GREEN2 = ((38, 98, 68), 0.42, 0.0)
CHIP = ((34, 34, 37), 0.5, 0.0)
PIN = ((172, 172, 166), 0.4, 0.3)
CERAMIC = ((118, 112, 104), 0.45, 0.0)
MORE = {"board": GREEN, "edge": ((150, 146, 96), 0.6, 0.0), "chip": CHIP, "fin": ((38, 40, 44), 0.4, 0.3), "alu": ((186, 188, 190), 0.32, 0.6), "ceramic": CERAMIC, "slot": ((112, 66, 40), 0.55, 0.0),
        "plug": ((228, 226, 214), 0.5, 0.0), "gold": ((196, 162, 82), 0.32, 0.5), "foam": ((52, 53, 56), 0.95, 0.0), "copper": ((160, 96, 56), 0.4, 0.3)}  # fmt: skip


def board(w, h, seed, keep=()):
    """A populated board: bundles of traces, rows of small parts; `keep` are boxes (x0, z0, x1, z1) left free for bigger things."""
    p = Pic(w, h, K, GREEN)
    r = random.Random(seed)
    for _ in range(int(w * h / 420)):
        x, z = r.uniform(4, w - 4), r.uniform(4, h - 4)
        a, b = r.uniform(8, 50) * r.choice((-1, 1)), r.uniform(4, 16) * r.choice((-1, 1))
        for i in range(r.randint(2, 7)):
            o = i * 1.5
            q = [
                (x, z + o),
                (x + a, z + o),
                (x + a + b, z + o + abs(b)),
                (x + a + b, z + o + abs(b) + r.uniform(4, 30)),
            ]
            p.line([(min(max(u, 2), w - 2), min(max(v, 2), h - 2)) for u, v in q], GREEN2, 0.45)
    free = lambda x, z, a, b: all(x + a < q[0] or x > q[2] or z + b < q[1] or z > q[3] for q in keep)  # noqa: E731
    for _ in range(int(w * h / 260)):
        x, z = round(r.uniform(5, w - 12) / 4) * 4, round(r.uniform(5, h - 10) / 4) * 4
        if free(x, z, 4, 3):
            p.box(x, z, x + 3.4, z + 1.8, PIN)
            p.box(x + 0.8, z, x + 2.6, z + 1.8, r.choice((CHIP, ((150, 118, 84), 0.5, 0.0))))
    for _ in range(int(w * h / 1500)):
        x, z = round(r.uniform(6, w - 26) / 8) * 8, round(r.uniform(6, h - 16) / 8) * 8
        if free(x, z, 16, 10):
            for i in range(7):
                p.box(x + 1.5 + i * 2, z - 1, x + 2.5 + i * 2, z + 10, PIN)
            p.box(x, z + 0.6, x + 15.4, z + 8.4, CHIP, 0.4)
    for x in (6, w - 6):
        for z in (6, h - 6):
            p.disc(x, z, 3.4, "gold")
            p.disc(x, z, 1.8, "void")
    return p


def fingers(p, x0, x1, n):
    """Edge connector at the foot of a card."""
    p.box(x0, 0, x1, 8, ((60, 84, 50), 0.4, 0.0))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        p.box(x - 0.45, 0.5, x + 0.45, 7.4, "gold")


def fan():
    p = Pic(88, 88, K, ((30, 30, 32), 0.5, 0.0))
    p.disc(44, 44, 40, "void")
    import math

    for i in range(7):
        a = i * math.tau / 7
        q = [
            (44 + r * math.cos(a + t), 44 + r * math.sin(a + t))
            for r, t in ((16, 0), (38.5, 0.25), (38.5, 0.85), (16, 0.7))
        ]
        p.poly(q, ((46, 46, 49), 0.45, 0.0))
    p.disc(44, 44, 17, ((38, 38, 41), 0.45, 0.0))
    for x in (6, 82):
        for z in (6, 82):
            p.disc(x, z, 2.4, "void")
    return p


def adapter():
    p = board(318, 118, 21, ((20, 40, 300, 100),))
    fingers(p, 60, 226, 74)
    return p


def chess():
    """ESTIMATE: eight chess chips to a card is what the literature gives; nothing shows the card."""
    p = board(318, 118, 33, ((20, 16, 230, 112),))
    fingers(p, 60, 226, 74)
    return p


def disk():
    p = Pic(147, 102, K, ((44, 45, 48), 0.45, 0.2))
    p.box(8, 8, 139, 94, ((150, 152, 154), 0.36, 0.4), 6, "dark", 0.7)
    p.disc(60, 51, 36, ((160, 162, 164), 0.34, 0.4), "grey", 0.8)
    p.disc(60, 51, 12, ZINC2)
    p.box(100, 16, 134, 86, "white", 1)
    p.print_lines(103, 20, 131, 82, 12, "grey", 5, 1.2)
    return p


def bulkhead():
    p = Pic(118, 22, K, ZINC2)
    dsub(p, 56, 11, 36)
    return p


def artwork(a):
    pics = {
        "planar": board(270, 488, 3, ((8, 40, 92, 440), (104, 120, 240, 480))), "supervisor": board(268, 166, 8, ((110, 0, 266, 130),)), "daughter": board(148, 120, 11, ((2, 20, 40, 112), (86, 60, 148, 110))),
        "adapter": adapter(), "chess": chess(), "memory": board(300, 104, 14, ((0, 0, 300, 104),)), "switchboard": board(420, 300, 17, ((20, 20, 400, 180),)), "psboard": board(170, 150, 19), "fan": fan(), "disk": disk(), "bulkhead": bulkhead(),
    }  # fmt: skip
    done = {n: p.done() for n, p in pics.items()}
    sheet, shine = art.Atlas(2048, 2656), art.Atlas(2048, 2656)
    out, flat = {}, {}
    for n in sorted(done, key=lambda n: -done[n][0].height):
        out[n] = [sheet.add(done[n][0].convert("RGBA")), done[n][0].size]
        shine.add(done[n][1].convert("RGBA"))
    for n, c in (FLAT | MORE).items():
        col, r, m = look(c)
        x0, y0, x1, y1 = sheet.add(Image.new("RGBA", (20, 20), (*col, 255)))
        shine.add(Image.new("RGBA", (20, 20), (255, round(r * 255), round(m * 255), 255)))
        flat[n] = [(x0 + x1) / 2, (y0 + y1) / 2]
    sheet.im.convert("RGB").save(f"{a}/deepblue_inside.png")
    shine.im.convert("RGB").save(f"{a}/deepblue_inside_shine.png")
    return {"dbi": out, "dbi_flat": flat}
