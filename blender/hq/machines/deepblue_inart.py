"""Printed matter for the inside of Deep Blue: the faces of the boards, with every part where deepblue_inlay.py has it, and small pictures for the
tops of chips, connectors, disks and ribbons. Labels are left blank. Sources: deepblue.sources.md, "Inside"."""

import math
import random

from art import Image

from machines import deepblue_inlay as plan
from machines import deepblue_inrart as rear
from machines.deepblue_art import FLAT, ZINC, ZINC2, dsub
from machines.ibmz14_pic import Pic, look

K = 3.0
SIZE = (4096, 3072)
GREEN = ((38, 80, 54), 0.36, 0.0)
TRACE = ((54, 102, 70), 0.36, 0.0)
CHIP = ((36, 36, 39), 0.5, 0.0)
TIN = ((186, 187, 182), 0.34, 0.4)
INK = ((214, 218, 206), 0.5, 0.0)
GOLD = ((204, 168, 84), 0.3, 0.5)
MORE = {
    "board": GREEN, "edge": ((112, 122, 74), 0.6, 0.0), "chip": CHIP, "chip2": ((50, 50, 54), 0.5, 0.0), "fin": ((36, 37, 40), 0.42, 0.3), "alu": ((190, 192, 194), 0.3, 0.6), "ceramic": ((96, 86, 92), 0.45, 0.0),
    "slot": ((108, 62, 38), 0.55, 0.0), "plug": ((232, 228, 214), 0.5, 0.0), "gold": GOLD, "tin": TIN, "foam": ((52, 53, 56), 0.95, 0.0), "copper": ((172, 100, 56), 0.36, 0.4), "smdc": ((170, 140, 104), 0.5, 0.0), "smdr": ((30, 30, 34), 0.5, 0.0),
    "tant": ((214, 156, 54), 0.5, 0.0), "steel2": ((150, 152, 150), 0.34, 0.5), "chromate": ((186, 172, 116), 0.32, 0.5), "guide": ((58, 82, 128), 0.5, 0.0), "red": ((176, 38, 34), 0.45, 0.0), "sleeve": ((44, 46, 54), 0.35, 0.0), "ribbon": ((178, 180, 182), 0.55, 0.0),
    "zinc": rear.DULL, "zinc2": ((140, 143, 144), 0.45, 0.2), "nickel": rear.NICKEL, "cable": ((30, 31, 33), 0.34, 0.0), "hood": ((44, 50, 60), 0.42, 0.0), "hood2": ((26, 26, 28), 0.55, 0.0), "tie": ((230, 231, 226), 0.45, 0.0),
    "band": ((78, 80, 83), 0.9, 0.0), "lilac": ((158, 148, 206), 0.45, 0.0), "paper": rear.PAPER, "trim": ((24, 24, 26), 0.6, 0.0), "pale": ((150, 153, 156), 0.5, 0.0), "rack": ((22, 22, 24), 0.5, 0.0), "latch": ((206, 208, 200), 0.5, 0.0),
}  # fmt: skip


def bundle(p, r, a, b, n, step=1.05):
    """n traces side by side from a to b: along, a corner of 45 degrees, up."""
    (x0, y0), (x1, y1) = a, b
    sx, sy = (1 if x1 >= x0 else -1), (1 if y1 >= y0 else -1)
    cut = min(abs(x1 - x0), abs(y1 - y0), r.uniform(6, 22))
    first = r.random() < 0.5
    for i in range(n):
        o = (i - n / 2) * step
        if first:
            q = [(x0, y0 + o), (x1 - sx * cut - sx * sy * o * 0.4, y0 + o), (x1 + o * -sx * sy, y0 + sy * cut + o * 0.4), (x1 - sx * sy * o, y1)]  # fmt: skip
        else:
            q = [(x0 + o, y0), (x0 + o, y1 - sy * cut - sx * sy * o * 0.4), (x0 + sx * cut + o * 0.4, y1 - sx * sy * o), (x1, y1 - sx * sy * o)]  # fmt: skip
        p.line([(min(max(u, 2), p.w - 2), min(max(v, 2), p.h - 2)) for u, v in q], TRACE, 0.42)
        for u, v in (q[0], q[-1]):
            if 2 < u < p.w - 2 and 2 < v < p.h - 2:
                p.disc(u, v, 0.55, TIN)


def legs(p, u, v, w, h, sides, pitch=1.27, out=1.7):
    """Rows of soldered leads round a chip."""
    for s in sides:
        long = w if s in "ns" else h
        n = max(2, int((long - 1.6) / pitch))
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            if s in "ns":
                q = v + h / 2 if s == "n" else v - h / 2 - out
                p.box(u + t - 0.36, q, u + t + 0.36, q + out, TIN)
            else:
                q = u + w / 2 if s == "e" else u - w / 2 - out
                p.box(q, v + t - 0.36, q + out, v + t + 0.36, TIN)


def frame(p, u, v, w, h, more):
    q = (u - w / 2 - more, v - h / 2 - more, u + w / 2 + more, v + h / 2 + more)
    p.line([(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3]), (q[0], q[1])], INK, 0.32)


def board(name):
    """The bare face of a board: traces between its chips, soldered leads, white print, the small parts' pads."""
    w, h, parts, seed = plan.BOARDS[name]
    k = 2.35 if name == "switchboard" else K
    p = Pic(w, h, k, GREEN)
    r = random.Random(seed)
    big = [q for q in parts if q[0] not in ("tant", "can", "osc")]
    for i, a in enumerate(big):
        near = sorted((b for b in big if b is not a), key=lambda b: abs(b[1] - a[1]) + abs(b[2] - a[2]))[:9]
        for b in r.sample(near, min(3, len(near))):
            n = r.randint(5, 14)
            bundle(p, r, (a[1] + r.uniform(-0.4, 0.4) * a[3], a[2] + r.uniform(-0.4, 0.4) * a[4]), (b[1] + r.uniform(-0.4, 0.4) * b[3], b[2] + r.uniform(-0.4, 0.4) * b[4]), n)  # fmt: skip
    for _ in range(int(w * h / 420)):
        u, v = r.uniform(4, w - 4), r.uniform(4, h - 4)
        for i in range(r.randint(1, 5)):
            p.disc(min(u + i * 2.54, w - 2), v, 0.55, TIN)
    for u, v, up, col in plan.small(name):
        a, b = (0.75, 1.75) if up else (1.75, 0.75)
        p.box(u - a, v - b, u + a, v + b, TIN)
    for kind, u, v, a, b, tag, *_ in parts:
        if kind == "so":
            legs(p, u, v, a, b, "ns" if a > b else "ew")
        elif kind in ("qfp", "sinkchip"):
            legs(p, u, v, a, b, "nesw", 0.8, 1.5)
            frame(p, u, v, a, b, 2.2)
        elif kind == "dipsock":
            legs(p, u, v, a, b, "ew", 2.54, 1.2)
        elif kind == "can":
            p.disc(u, v, a / 2 + 1.1, INK)
            p.disc(u, v, a / 2 + 0.7, GREEN)
        else:
            frame(p, u, v, a, b, 1.2)
        if tag:
            x, z = (u, v + b / 2 + 3.4) if v + b / 2 + 6 < h else (u, v - b / 2 - 3.4)
            p.text(tag, x, z, 2.6, INK)
    if name in plan.TONGUE or name in ("adapter", "chess"):
        fingers(p, *plan.TONGUE.get(name, plan.TONGUE["card"]))
    else:
        for u, v in ((5, 5), (w - 5, 5), (5, h - 5), (w - 5, h - 5)):
            p.disc(u, v, 3.4, TIN)
    return p


def fingers(p, a, b, notch):
    """Gold contacts at the foot, in two parts."""
    p.box(a, 0, b, plan.EDGE, ((44, 92, 52), 0.4, 0.0))
    gap = a + (b - a) * notch
    x = a + 1.2
    while x < b - 1:
        if abs(x - gap) > 2.4:
            p.box(x - 0.42, 0.5, x + 0.42, plan.EDGE - 1, GOLD)
        x += 1.27


def back(w, h, tongue, seed, name):
    """Solder side: the vias and pads of the parts, mirrored."""
    p = Pic(w, h, 1.6, GREEN)  # hardly seen: the cards show their faces
    r = random.Random(seed)
    parts = plan.BOARDS[name][2]
    for q in parts:
        for b in r.sample(parts, 2):
            bundle(p, r, (w - q[1], q[2]), (w - b[1], b[2]), r.randint(4, 10))
    for kind, u, v, a, b, *_ in parts:
        if kind in ("pga", "cells", "hdr"):
            for i in range(int(a / 2.54)):
                for j in range(int(b / 2.54)):
                    if kind != "pga" or min(i, j, int(a / 2.54) - 1 - i, int(b / 2.54) - 1 - j) < 3:
                        p.disc(w - (u - a / 2 + 1.27 + i * 2.54), v - b / 2 + 1.27 + j * 2.54, 0.75, TIN)
    for _ in range(int(w * h / 130)):
        p.disc(r.uniform(3, w - 3), r.uniform(12, h - 3), 0.5, TIN)
    a, b, n = tongue
    fingers(p, w - b, w - a, 1 - n)
    return p


def simm():
    p = Pic(108, 22, K, GREEN)
    for i in range(9):
        legs(p, 11 + i * 10.7, 13.4, 8.4, 12, "ew", 1.27, 0.9)
    for i in range(72):
        x = 5 + i * 1.37 + (3 if i > 35 else 0)
        p.box(x - 0.45, 0.2, x + 0.45, 3.4, TIN)
    return p


def chip_top(w, h, seed, ground=CHIP, ink=((92, 92, 94), 0.5, 0.0)):
    """Top of a chip: the dot at pin 1 and faint rows where the print is; no words."""
    p = Pic(w, h, 5, ground)
    p.disc(w * 0.13, h * 0.86, min(w, h) * 0.045 + 0.3, ((20, 20, 22), 0.6, 0.0))
    p.print_lines(w * 0.24, h * 0.3, w * 0.8, h * 0.72, 3, ink, seed, min(h * 0.045, 0.6))
    return p


def chess_top():
    """Lid side of the chess chip's carrier. ESTIMATE."""
    p = Pic(39, 39, 6, ((104, 94, 100), 0.42, 0.0))
    p.box(8, 8, 31, 31, GOLD, 0.6)
    p.box(9.4, 9.4, 29.6, 29.6, ((196, 188, 164), 0.26, 0.6), 0.6)
    p.print_lines(12, 14, 27, 24, 3, ((96, 90, 78), 0.5, 0.0), 4, 0.8)
    p.poly([(2, 37), (5, 37), (2, 34)], GOLD)
    return p


def pins(nx, nz, ground, pin=GOLD, pitch=2.54):
    p = Pic(nx * pitch, nz * pitch, 5, ground)
    for i in range(nx):
        for j in range(nz):
            x, z = (i + 0.5) * pitch, (j + 0.5) * pitch
            p.box(x - 0.36, z - 0.36, x + 0.36, z + 0.36, pin)
    return p


def cells(nx, nz, ground):
    """Mating face of a power connector."""
    p = Pic(nx * 6, nz * 6, 5, ground)
    for i in range(nx):
        for j in range(nz):
            x, z = i * 6 + 3, j * 6 + 3
            p.box(x - 2.1, z - 2.1, x + 2.1, z + 2.1, "void", 0.5)
            p.disc(x, z, 0.8, TIN)
    return p


def disk_lid():
    p = Pic(147, 102, 3.4, ((156, 158, 160), 0.34, 0.5))
    p.box(3, 3, 144, 99, ((170, 172, 174), 0.32, 0.5), 5, "steel2", 0.7)
    p.disc(56, 51, 38, ((178, 180, 182), 0.3, 0.5), "steel2", 0.7)
    p.disc(56, 51, 9, ZINC2, "dark", 0.5)
    p.box(98, 16, 134, 86, "white", 0.8, "grey", 0.3)
    p.line([(98, 68), (134, 68)], "grey", 0.3)
    p.line([(98, 34), (134, 34)], "grey", 0.3)
    for x, z in ((7, 7), (7, 95), (74, 96), (74, 6), (140, 7), (140, 95)):
        p.screw(x, z, 2.2)
    return p


def disk_board():
    p = Pic(147, 102, 3.4, ((40, 41, 44), 0.45, 0.2))
    p.box(6, 6, 141, 96, GREEN, 2)
    r = random.Random(5)
    spots = [
        (34, 34, 26, 26),
        (34, 70, 18, 18),
        (74, 62, 28, 20),
        (76, 28, 16, 10),
        (108, 72, 14, 14),
        (108, 36, 10, 20),
    ]
    for a in spots:
        for b in r.sample(spots, 3):
            bundle(p, r, a[:2], b[:2], 8)
    for u, v, w, h in spots:
        legs(p, u, v, w, h, "nesw", 0.9, 1.4)
        p.box(u - w / 2, v - h / 2, u + w / 2, v + h / 2, CHIP, 0.4)
    for _ in range(60):
        u, v = r.uniform(12, 134), r.uniform(10, 92)
        if all(abs(u - a) > c / 2 + 4 or abs(v - b) > d / 2 + 4 for a, b, c, d in spots):
            p.box(u - 1.6, v - 0.8, u + 1.6, v + 0.8, TIN)
            p.box(u - 0.9, v - 0.8, u + 0.9, v + 0.8, r.choice((CHIP, ((170, 140, 104), 0.5, 0.0))))
    return p


def ribbon():
    """Grey flat cable, first wire marked."""
    p = Pic(64, 20, 5, ((190, 191, 192), 0.55, 0.0))
    for i in range(50):
        p.box(i * 1.27 + 0.5, 0, i * 1.27 + 0.95, 20, ((138, 140, 143), 0.6, 0.0))
    p.box(0, 0, 1.4, 20, ((172, 46, 42), 0.5, 0.0))
    return p


def riser():
    """Ethernet riser card at the right rear."""
    p = Pic(76, 86, K, GREEN)
    r = random.Random(12)
    spots = [(24, 28, 22, 22), (54, 30, 12, 20), (26, 60, 16, 9), (54, 60, 22, 14)]
    for a in spots:
        for b in spots:
            if a is not b:
                bundle(p, r, a[:2], b[:2], 7)
    for u, v, w, h in spots:
        legs(p, u, v, w, h, "nesw", 1.1, 1.4)
        frame(p, u, v, w, h, 2)
    return p


def bulkhead():
    """Inner side of the rear wall: the backs of the connectors."""
    p = Pic(118, 30, K, ZINC2)
    dsub(p, 36, 15, 26)
    dsub(p, 88, 15, 24)
    return p


def side():
    """Side of a power module: louvres, rivets, a blank label."""
    p = Pic(536, 250, 1.5, ZINC)
    for i in range(3):
        for j in range(9):
            x, z = 36 + i * 62, 64 + j * 15
            p.box(x, z, x + 48, z + 5, "dark", 2.5)
            p.box(x, z + 4, x + 48, z + 6.4, "bright", 1)
    for x in (12, 180, 356, 524):
        for z in (12, 238):
            p.screw(x, z, 3)
    p.box(300, 90, 420, 170, "white", 1, "grey", 0.8)
    p.line([(300, 140), (420, 140)], "grey", 0.8)
    p.line([(360, 90), (360, 140)], "grey", 0.8)
    return p


def grille():
    p = Pic(96, 96, K, ZINC)
    for j in range(5):
        r0, r1 = 10 + j * 7, 14.6 + j * 7
        for i in range(4):
            t0, t1 = i * math.pi / 2 + 0.12, (i + 1) * math.pi / 2 - 0.12
            arc = [t0 + (t1 - t0) * q / 14 for q in range(15)]
            p.poly([(48 + r1 * math.cos(t), 48 + r1 * math.sin(t)) for t in arc] + [(48 + r0 * math.cos(t), 48 + r0 * math.sin(t)) for t in reversed(arc)], "void")  # fmt: skip
    return p


def pack(sizes, w, h, gap=4):
    """Places {name: (x, y, w, h)} on one sheet: each picture in the tightest free corner, the rest cut in two."""
    free, out = [(gap, gap, w - gap, h - gap)], {}
    for n in sorted(sizes, key=lambda n: (-sizes[n][1], -sizes[n][0])):
        a, b = sizes[n][0] + gap, sizes[n][1] + gap
        fits = [f for f in free if f[2] >= a and f[3] >= b]
        if not fits:
            raise ValueError(f"no room for {n}")
        x, y, c, d = f = min(fits, key=lambda f: min(f[2] - a, f[3] - b))
        free.remove(f)
        if (c - a) * d > c * (d - b):  # keep the bigger rest whole
            free += [(x + a, y, c - a, d), (x, y + b, a, d - b)]
        else:
            free += [(x + a, y, c - a, b), (x, y + b, c, d - b)]
        out[n] = (x, y, *sizes[n])
    return out


def artwork(a):
    pics = {n: board(n) for n in plan.BOARDS} | {
        "cardback": back(*plan.CARD[:2], plan.TONGUE["card"], 41, "chess"), "memback": back(*plan.MEMCARD[:2], plan.TONGUE["memory"], 42, "memory"), "simm": simm(), "t_qfp": chip_top(24, 24, 3), "t_so": chip_top(18, 9, 5),
        "t_plcc": chip_top(16, 16, 7), "t_tcm": chip_top(28, 28, 8, ((182, 183, 184), 0.3, 0.5), ((120, 120, 122), 0.5, 0.0)), "t_chess": chess_top(), "p_dark": pins(20, 2, "dark"), "p_white": pins(12, 2, ((196, 192, 178), 0.5, 0.0)),
        "c_white": cells(3, 8, ((232, 228, 214), 0.5, 0.0)), "c_dark": cells(3, 8, ((24, 24, 26), 0.5, 0.0)), "disk": disk_lid(), "diskback": disk_board(), "ribbon": ribbon(), "riser": riser(), "bulkhead": bulkhead(), "side": side(), "grille": grille(),
    } | rear.pictures()  # fmt: skip
    rear.without_rears(a)
    done = {n: p.done() for n, p in pics.items()}
    swatch = {}
    for n, c in (FLAT | MORE).items():
        col, r, m = look(c)
        swatch[n] = Image.new("RGB", (20, 20), col), Image.new("RGB", (20, 20), (255, round(r * 255), round(m * 255)))
    sheet, shine = Image.new("RGB", SIZE), Image.new("RGB", SIZE)
    out, flat = {}, {}
    todo = {(0, n): v for n, v in done.items()} | {(1, n): v for n, v in swatch.items()}
    for (plain, n), (x, y, w, h) in pack({k: v[0].size for k, v in todo.items()}, *SIZE).items():
        im, sh = todo[plain, n]
        sheet.paste(im, (x, y))
        shine.paste(sh, (x, y))
        if plain:
            flat[n] = [(x + w / 2) / SIZE[0], 1 - (y + h / 2) / SIZE[1]]
        else:
            out[n] = [(x / SIZE[0], 1 - (y + h) / SIZE[1], (x + w) / SIZE[0], 1 - y / SIZE[1]), (w, h)]
    sheet.save(f"{a}/deepblue_inside.png")
    shine.resize((SIZE[0] // 2, SIZE[1] // 2), Image.BOX).save(f"{a}/deepblue_inside_shine.png")
    return {"dbi": out, "dbi_flat": flat}
