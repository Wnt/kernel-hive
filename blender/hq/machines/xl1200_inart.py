"""Printed matter for the inside of the opened XL1200: the faces of its boards with the tops of their chips, after xl1200_board.py, and small
pictures of contacts. One sheet and one map of shine. Marks of chip makers are left out but for the two chips the note is about."""

import random

from art import Image

from machines import deepblue_inart as shared
from machines import symbolics3600_inart as sister
from machines import xl1200_board as plan
from machines import xl1200_dim as dim
from machines.deepblue_art import FLAT
from machines.ibmz14_pic import Pic, look

SIZE = (3520, 2240)
GREEN = ((26, 72, 50), 0.38, 0.0)
TRACE = ((42, 92, 62), 0.36, 0.0)
OLIVE = ((104, 88, 44), 0.42, 0.0)
OLIVE2 = ((124, 106, 56), 0.4, 0.0)
CHIP = ((37, 37, 40), 0.5, 0.0)
PALE = ((122, 122, 124), 0.5, 0.0)
TIN, INK = sister.TIN, sister.INK
WHITE = ((224, 225, 224), 0.5, 0.0)
GOLD = ((206, 158, 66), 0.26, 0.6)
PURPLE = ((58, 44, 70), 0.42, 0.0)
MORE = {
    "yellowcap": ((206, 164, 62), 0.5, 0.0), "busred": ((206, 40, 24), 0.42, 0.0), "sipred": ((158, 28, 36), 0.35, 0.0), "sipdark": ((92, 28, 30), 0.45, 0.0), "siporange": ((196, 128, 40), 0.42, 0.0), "olive": OLIVE, "purple": PURPLE, "lid": GOLD, "dingrey": ((196, 199, 196), 0.5, 0.0),
    "psuboard": ((36, 104, 74), 0.4, 0.0), "capblue": ((44, 108, 178), 0.35, 0.0), "chassis": ((176, 180, 180), 0.38, 0.45), "aluplate": ((190, 184, 160), 0.36, 0.45), "seal": ((160, 163, 164), 0.42, 0.4), "drivebox": ((44, 45, 48), 0.5, 0.1), "nylon": ((212, 208, 190), 0.5, 0.0),
}  # fmt: skip
PACK = {"r": "sipred", "m": "sipdark", "o": "siporange"}


def legs(p, x, z, w, h):
    """Soldered legs in two rows along the longer side, 2.54 mm apart."""
    long, wide = max(w, h), min(w, h)
    n = max(4, round((long - 0.6) / 2.54))
    out = 0.7 if wide < 9 else 0.5
    for i in range(n):
        t = (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            q = s * (wide / 2 + out)
            u, v, a, b = (x + t, z + q, 0.55, 0.75) if w > h else (x + q, z + t, 0.75, 0.55)
            p.box(u - a, v - b, u + a, v + b, TIN)


def dots(p, x, z, a, b, rows, c, r=0.5):
    """Square rings of contacts, 2.54 mm apart."""
    n, m = round((a - 3) / 2.54), round((b - 3) / 2.54)
    for i in range(n + 1):
        for j in range(m + 1):
            if min(i, j, n - i, m - j) < rows:
                p.disc(x + (i - n / 2) * 2.54, z + (j - m / 2) * 2.54, r, c)


def draw(p, seed, kind, x, z, a, b, t):
    """One part as print: its legs, its frame and its top."""
    x0, z0, x1, z1 = x - a / 2, z - b / 2, x + a / 2, z + b / 2
    if kind in ("chip", "wchip"):
        legs(p, x, z, a, b)
        p.box(x0, z0, x1, z1, CHIP, 0.3)
        flat = a > b
        if flat:
            p.disc(x0 + 0.3, z, 0.8, ((18, 18, 20), 0.6, 0.0))
        else:
            p.disc(x, z1 - 0.3, 0.8, ((18, 18, 20), 0.6, 0.0))
        if kind == "wchip":
            u, v = (a * 0.31, 2.3) if flat else (2.3, b * 0.31)
            p.box(x - u, z - v, x + u, z + v, WHITE, 0.9)
            if t:
                p.text(t, x, z, 2.5, ((60, 60, 66), 0.5, 0.0), turn=0 if flat else -90)
        elif flat:
            p.print_lines(x0 + a * 0.3, z - 1.9, x0 + a * 0.74, z + 1.9, 2, PALE, seed, 0.75)
        else:
            for k in (-1.1, 1.1):
                p.box(x + k - 0.35, z - b * 0.24, x + k + 0.35, z + b * (0.2 if k > 0 else 0.28), PALE)
    elif kind == "spare":
        legs(p, x, z, a, b)
        shared.frame(p, x, z, a, b, 0.0)
        p.text("SPARE", x + (a * 0.2 if a > b else 0), z - (0 if a > b else b * 0.2), 2.0, INK, turn=0 if a > b else 90)
    elif kind == "vic":
        p.box(x0, z0, x1, z1, ((30, 30, 33), 0.5, 0.0), 0.8)
        dots(p, x, z, a, b, 2, TIN)
        p.box(x - 14.2, z - 13.6, x + 14.2, z + 13.6, TIN, 1.2)
        p.box(x - 13.6, z - 13.0, x + 13.6, z + 13.0, PURPLE, 1.0)
        p.box(x - 11, z - 10.6, x + 11, z + 10.6, ((70, 54, 80), 0.36, 0.0), 1.6)
    elif kind == "plcc":
        p.box(x0, z0, x1, z1, ((30, 30, 32), 0.55, 0.0), 0.6)
        p.box(x0 + 3, z0 + 3, x1 - 3, z1 - 3, CHIP, 0.4)
        p.print_lines(x0 + 7, z - 4, x1 - 6, z + 5, 3, PALE, seed, 0.9)
    elif kind == "osc":
        p.box(x0, z0, x1, z1, ((198, 196, 188), 0.26, 0.6), 1.6, ((120, 118, 112), 0.4, 0.4), 0.4)
        if t:
            p.text(t, x, z + 2.2, 1.7, ((50, 50, 52), 0.5, 0.0))
            p.disc(x0 + 2.4, z0 + 2.4, 0.6, "dark")
    elif kind == "grid":
        p.box(x0, z0, x1, z1, ((24, 24, 26), 0.55, 0.0), 0.6, INK, 0.3)
        dots(p, x, z, a, b, 3, GOLD, 0.45)
    elif kind in ("socket", "jumper", "strip"):
        p.box(x0, z0, x1, z1, ((22, 22, 24), 0.55, 0.0), 0.4)
        p.grid(
            x0 + 0.4,
            z0 + 0.6,
            x1 - 0.4,
            z1 - 0.6,
            2.54 if a > b else a - 4.4,
            max(2.54, b - 4.4) if a > b else 2.54,
            0.9,
            0.9,
            TIN,
            0.4,
        )
    elif kind != "bus":
        shared.frame(p, x, z, a, b, 0.7)


def pins(p, x, z, high, way=1):
    """Bent legs of an edge connector: four rows of solder points, the leads between them and the housing."""
    n = int(high / 2.54)
    for i in range(n):
        v = z + (i - (n - 1) / 2) * 2.54
        p.box(min(x, x + way * 11), v - 0.42, max(x, x + way * 11), v + 0.42, ((168, 168, 164), 0.32, 0.5))
        for k in range(4):
            p.disc(x + way * (2.4 + 2.54 * k), v, 0.7, TIN)


def board(name, k):
    p = Pic(plan.W, plan.H, k, GREEN)
    r = random.Random(len(name))
    parts = plan.BOARDS[name]
    big = [q for q in parts if q[0] in ("chip", "wchip", "vic", "plcc", "grid")]
    keep, shared.TRACE = shared.TRACE, TRACE
    for a in big:
        near = sorted((b for b in big if b is not a), key=lambda b: abs(b[1] - a[1]) + abs(b[2] - a[2]))[:8]
        for b in r.sample(near, 2):
            shared.bundle(
                p,
                r,
                *[(q[1] + r.uniform(-0.4, 0.4) * q[3], q[2] + r.uniform(-0.4, 0.4) * q[4]) for q in (a, b)],
                r.randint(3, 8),
                1.27,
            )
    shared.TRACE = keep
    for _ in range(1500):
        p.disc(r.uniform(22, 382), r.uniform(4, plan.H - 4), 0.45, TIN)
    for _x, z in plan.DIN:
        pins(p, 400, z, 82, -1)
    pins(p, 0, plan.IMBUS, 101.6)
    for i, q in enumerate(parts):
        draw(p, i, *q)
    for x, z in ((7, 356), (7, 10)):
        p.disc(x, z, 2.6, TIN)
    if name == "main":
        for i, s in enumerate(("AA", "BB", "CC", "DD", "EE", "FF", "GG", "HH", "JJ")):
            p.text(s, (35, 65, 99, 140, 185, 223, 257, 286, 320)[i], 363.6, 2.2, INK)
        for s, z in (("J1", 268), ("J2", 132), ("J3", 4)):
            p.text(s, 392, z, 2.2, INK)
    return p


def memory():
    w, h = plan.MEM
    p = Pic(w, h, 5, OLIVE)
    r = random.Random(4)
    for i in range(46):
        v = 3 + i * 2.0
        p.line([(13, v), (r.uniform(24, 60), v), (r.uniform(70, 148), v + r.uniform(-3, 3))], OLIVE2, 0.5)
    for x, z, a, b in plan.ZIPS:
        for i in range(10):
            for s in (-1, 1):
                p.disc(x + s * 1.9, z + (i - 4.5) * 2.54 + s * 0.6, 0.55, TIN)
        del a, b
    for x, z, a, b in plan.MEM_ROWS:
        p.box(x - a / 2, z - b / 2, x + a / 2, z + b / 2, ((24, 24, 25), 0.55, 0.0), 0.4)
        n = int(max(a, b) / 2.54)
        for i in range(n):
            t = (i - (n - 1) / 2) * 2.54
            for s in (-2.3, 2.3):
                u, v, e, f = (x + t, z + s, 0.4, 1.1) if a > b else (x + s, z + t, 1.1, 0.4)
                p.box(u - e, v - f, u + e, v + f, TIN)
    p.text("COMPONENT SIDE", 52, 79.4, 2.0, INK)
    for i, z in enumerate((79.8, 49.4)):
        p.text(("RP1", "RP5")[i], 27, z, 1.8, INK)
    for u, v in ((147, 91.6), (18, 3.4)):
        p.disc(u, v, 1.6, "void")
    return p


def ivory():
    p = Pic(41.4, 40.6, 12, ((30, 26, 24), 0.5, 0.0))
    dots(p, 20.7, 20.3, 41.4, 40.6, 3, ((198, 186, 150), 0.3, 0.5), 0.55)
    p.poly(
        [
            (12.6, 10.4),
            (28.8, 10.4),
            (30.9, 12.4),
            (30.9, 28.2),
            (28.8, 30.3),
            (12.6, 30.3),
            (10.5, 28.2),
            (10.5, 12.4),
        ],
        ((226, 178, 78), 0.24, 0.6),
    )
    p.box(12.0, 11.6, 29.4, 29.1, GOLD, 0.8, ((150, 106, 34), 0.3, 0.6), 0.25)
    p.box(3.0, 11.2, 9.0, 29.8, WHITE, 0.6)
    p.text("110730 USA", 7.2, 20.5, 2.3, ((40, 40, 44), 0.5, 0.0), turn=-90)
    p.text("1XC9-0401 9051", 4.6, 20.5, 1.9, ((40, 40, 44), 0.5, 0.0), turn=-90)
    return p


def weitek():
    p = Pic(42.0, 41.6, 12, PURPLE)
    p.poly([(4.4, 37.7), (9.9, 37.7), (9.9, 32.2)], GOLD)
    p.poly([(9.9, 32.2), (22.4, 32.2), (22.4, 20.0)], GOLD)
    p.text("WEITEK", 6.9, 14.6, 5.4, GOLD, turn=90)
    for i, s in enumerate(("3164", "050-GCD", "H1E")):
        p.text(s, 24.0 + 2.9 * i, 7.5 + (0, 2.3, 0)[i], 2.3, ((200, 198, 206), 0.5, 0.0), turn=90)
    p.text("WEITEK '87", 33.2, 15.4, 2.5, ((200, 198, 206), 0.5, 0.0), turn=90)
    return p


def backplane():
    """Its rear, where the cards go in: three connectors a place."""
    w, h = 142.0, dim.PANEL[1] - dim.PANEL[0] - 4
    p = Pic(w, h, 3, GREEN)
    r = random.Random(3)
    for i in range(70):
        z = r.uniform(4, h - 4)
        p.line([(r.uniform(3, 30), z), (r.uniform(100, w - 3), z)], TRACE, 0.6)
    for i in range(7):
        for _x, z in plan.DIN:
            for k in range(32):
                for q in (-2.54, 0, 2.54):
                    p.disc(
                        w - (dim.slot(i) + 42.5) + q, z + dim.BOARD_Z - dim.PANEL[0] - 2 + (k - 15.5) * 2.54, 0.7, TIN
                    )
    return p


def solder():
    p = Pic(plan.W, plan.H, 1.6, GREEN)
    for kind, x, z, a, b, _t in plan.BOARDS["main"]:
        if kind in ("chip", "wchip", "spare"):
            legs(p, plan.W - x, z, a, b)
        elif kind in ("grid", "vic", "sink"):
            dots(p, plan.W - x, z, a, b, 3 if kind == "grid" else 2, TIN, 0.7)
    return p


def din():
    """Socket of three rows, seen from its open side."""
    p = Pic(8, 86, 5, ((190, 193, 188), 0.5, 0.0))
    for i in range(32):
        for q in (1.46, 4, 6.54):
            p.box(q - 0.5, 3.1 + 2.54 * i, q + 0.5, 4.1 + 2.54 * i, ((40, 40, 38), 0.5, 0.0))
    return p


def ports_rear():
    """Rear edge of a drive: a wide and a narrow edge contact, the power socket's pins."""
    p = Pic(140, 40, 3, ((30, 78, 56), 0.4, 0.0))
    for x0, n in ((8, 17), (62, 10)):
        for i in range(n):
            p.box(x0 + i * 2.54, 2, x0 + 1.5 + i * 2.54, 12, GOLD)
    for i in range(14):
        p.box(10 + i * 9, 20, 16 + i * 9, 25 + (i % 3) * 3, CHIP)
    return p


def artwork(a):
    pics = {"main": board("main", 4.6).done(), "io": board("io", 3.0).done(), "mem": memory().done(), "ivory": ivory().done(), "weitek": weitek().done(), "back": backplane().done(), "solder": solder().done(), "din": din().done(),
            "edge_drive": ports_rear().done(), "perf": sister.perforated().done(), "tag": sister.label(60, 34, 1).done(), "p_dark": shared.pins(20, 2, "dark").done(), "p_white": shared.pins(12, 2, ((196, 192, 178), 0.5, 0.0)).done(), "ribbon": shared.ribbon().done()}  # fmt: skip
    swatch = {}
    for n, c in (FLAT | shared.MORE | sister.MORE | {"board": GREEN} | MORE).items():
        col, r, m = look(c)
        swatch[n] = Image.new("RGB", (12, 12), col), Image.new("RGB", (12, 12), (255, round(r * 255), round(m * 255)))
    sheet, shine = Image.new("RGB", SIZE), Image.new("RGB", SIZE, (255, 128, 0))
    out, flat = {}, {}
    todo = {(0, n): v for n, v in pics.items()} | {(1, n): v for n, v in swatch.items()}
    for (plain, n), (x, y, w, h) in shared.pack({q: v[0].size for q, v in todo.items()}, *SIZE).items():
        sheet.paste(todo[plain, n][0], (x, y))
        shine.paste(todo[plain, n][1], (x, y))
        if plain:
            flat[n] = [(x + w / 2) / SIZE[0], 1 - (y + h / 2) / SIZE[1]]
        else:
            out[n] = [(x / SIZE[0], 1 - (y + h) / SIZE[1], (x + w) / SIZE[0], 1 - y / SIZE[1]), (w, h)]
    sheet.save(f"{a}/xl_inside.png")
    shine.resize((SIZE[0] // 4, SIZE[1] // 4), Image.BOX).save(f"{a}/xl_inside_shine.png")
    return {"xli": out, "xli_flat": flat}
