"""Printed matter for the inside of the opened Symbolics 3600: faces of the boards after symbolics3600_inlay.py, rear of the backplane with its
pins, perforated covers, small pictures of connectors and labels without words. One sheet and one map of shine, so a part costs one draw."""

import random

from art import Image

from machines import deepblue_inart as shared
from machines import symbolics3600_inlay as plan
from machines import symbolics3600_layout as lay
from machines.deepblue_art import FLAT
from machines.ibmz14_pic import Pic, look
from machines.symbolics3600_art import SWATCH, hexed

SIZE = (4096, 2048)
GREEN = ((30, 88, 66), 0.4, 0.0)
TRACE = ((46, 112, 84), 0.38, 0.0)
TIN = ((188, 189, 184), 0.34, 0.4)
INK = ((206, 212, 200), 0.5, 0.0)
CHROMATE = ((186, 166, 96), 0.36, 0.45)
MORE = {
    "cast": ((158, 161, 161), 0.5, 0.35), "cast2": ((136, 139, 140), 0.55, 0.3), "chromate": CHROMATE, "sheet": ((182, 185, 184), 0.36, 0.5), "sheet2": ((158, 161, 161), 0.42, 0.45), "bluecap": ((62, 116, 186), 0.4, 0.0), "winding": ((206, 178, 72), 0.55, 0.0),
    "core": ((40, 37, 36), 0.6, 0.1), "tan": ((184, 164, 122), 0.5, 0.0), "sred": ((170, 40, 34), 0.45, 0.0), "resistor": ((176, 134, 92), 0.5, 0.0), "board": GREEN, "phenol": ((112, 66, 40), 0.5, 0.0), "smoke": ((58, 54, 50), 0.2, 0.0), "foil": ((198, 200, 200), 0.3, 0.6),
    "rubber": ((24, 24, 25), 0.8, 0.0), "copper": ((178, 106, 60), 0.34, 0.6),
}  # fmt: skip
WIRES = ("wred", "wyellow", "wwhite", "wblue", "wviolet", "wgrey", "wgreen", "cable", "maroon")
MORE |= {n: (hexed(SWATCH[n]), 0.45, 0.0) for n in WIRES} | {
    "worange": ((206, 104, 36), 0.45, 0.0),
    "wbrown": ((92, 58, 38), 0.45, 0.0),
}


def pads(p, u, v, a, b):
    """Two rows of soldered legs of a chip that lies along its longer side."""
    long, wide = max(a, b), min(a, b)
    n = max(3, round(long / 2.54))
    for i in range(n):
        t = (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            q = s * (wide / 2 + 0.75)
            x, y = (u + t, v + q) if a > b else (u + q, v + t)
            p.disc(x, y, 0.75, TIN)


def board(name):
    w, h, parts, seed, k = plan.BOARDS[name]
    p = Pic(w, h, k, GREEN)
    r = random.Random(seed)
    big = [q for q in parts if q[0] in ("dip", "cdip", "hdr", "sip", "mate")]
    keep, shared.TRACE = shared.TRACE, TRACE
    for a in big:
        near = sorted((b for b in big if b is not a), key=lambda b: abs(b[1] - a[1]) + abs(b[2] - a[2]))[:7]
        for b in r.sample(near, min(2, len(near))):
            ends = [(q[1] + r.uniform(-0.4, 0.4) * q[3], q[2] + r.uniform(-0.4, 0.4) * q[4]) for q in (a, b)]
            shared.bundle(p, r, *ends, r.randint(2, 7), 1.27)
    shared.TRACE = keep
    for _ in range(int(w * h / 420)):
        p.disc(r.uniform(4, w - 4), r.uniform(4, h - 4), 0.6, TIN)
    for kind, u, v, a, b, *_more in parts:
        if kind in ("dip", "cdip"):
            pads(p, u, v, a, b)
            shared.frame(p, u, v, a, b, 1.7)
        elif kind == "sip":
            n = max(3, round(max(a, b) / 2.54))
            for i in range(n):
                t = (i - (n - 1) / 2) * 2.54
                p.disc(u + (t if a > b else a * 0.7), v + (b * 0.7 if a > b else t), 0.7, TIN)
        elif kind == "post":
            p.disc(u, v, 4.2, TIN)
        elif kind == "can":
            p.disc(u, v, a / 2 + 1.1, INK)
            p.disc(u, v, a / 2 + 0.6, GREEN)
        else:
            shared.frame(p, u, v, a, b, 0.9)
    return p


def solder(w, h, seed):
    """Under side of a board: rows of solder points and the wider tracks."""
    p = Pic(w, h, 1.6, GREEN)
    r = random.Random(seed)
    for _ in range(int(w * h / 1500)):
        shared.bundle(
            p, r, (r.uniform(4, w - 4), r.uniform(4, h - 4)), (r.uniform(4, w - 4), r.uniform(4, h - 4)), 2, 1.6
        )
    v = 8.0
    while v < h - 6:
        u = 7.0
        while u < w - 6:
            if r.random() < 0.82:
                p.disc(u, v, 0.8, TIN)
            u += 2.54
        v += 6.8
    return p


def slots():
    """All places of the backplane, by x from the front."""
    return sorted({*lay.CARDS.values(), *(-124.0 + 17.0 * i for i in range(8))})


BACK = (lay.CAGE[0] + 1, lay.CAGE[1] - 1, 905.0, 1395.0)


def backplane():
    """Rear of the backplane: three rows of pins a connector, broad supply tracks between the two halves."""
    x0, x1, z0, z1 = BACK
    p = Pic(x1 - x0, z1 - z0, 2.4, ((28, 74, 56), 0.42, 0.0))
    r = random.Random(9)
    for z in range(int(z0) + 40, int(z1) - 8, 3):  # the bus runs level from place to place
        if abs(z - 1158) > 14:
            a = r.uniform(8, 60)
            p.line([(a, z - z0), (x1 - x0 - r.uniform(8, 50), z - z0)], ((40, 94, 72), 0.4, 0.0), 0.8)
    p.box(10, 1149 - z0, x1 - x0 - 10, 1168 - z0, ((46, 100, 76), 0.4, 0.0))
    for x in slots():
        for a, b in lay.DINS:
            z = a + 4
            while z < b - 3:
                for q in (-2.54, 0, 2.54):
                    p.disc(x1 - x + q, z - z0, 0.8, ((196, 178, 120), 0.32, 0.5))
                z += 2.54
            for z in (a - 1.5, b + 1.5):
                p.disc(x1 - x, z - z0, 1.9, TIN)
    return p


def comb():
    """Three rows of pins seen from their tips."""
    p = Pic(8, 88, 6, ((30, 34, 32), 0.6, 0.0))
    for i in range(34):
        for q in (1.46, 4, 6.54):
            p.box(q - 0.4, 1.7 + 2.54 * i, q + 0.4, 2.5 + 2.54 * i, ((214, 190, 116), 0.28, 0.6))
    return p


def perforated():
    p = Pic(180, 200, 2.2, CHROMATE)
    p.honey(12, 14, 168, 186, 5.6, 2.0, ((12, 12, 12), 0.9, 0.0))
    for u, v in ((6, 6), (174, 6), (6, 194), (174, 194)):
        p.screw(u, v, 2.6)
    return p


def label(w, h, seed):
    """Type plate whose words are not known: rules and empty fields."""
    p = Pic(w, h, 6, ((206, 207, 203), 0.4, 0.2))
    p.box(1, 1, w - 1, h - 1, ((206, 207, 203), 0.4, 0.2), 1.0, ((60, 62, 64), 0.5, 0.0), 0.5)
    for i in range(1, 4):
        p.line([(3, h * i / 4), (w - 3, h * i / 4)], ((60, 62, 64), 0.5, 0.0), 0.35)
    p.line([(w * 0.45, 2), (w * 0.45, h - 2)], ((60, 62, 64), 0.5, 0.0), 0.35)
    return p


def operator():
    """Sockets for the drive's four lamps; their words are Fujitsu's own (manual, page 303)."""
    p = Pic(52, 44, 8, ((112, 116, 118), 0.5, 0.0))
    for i, s in enumerate(("Fault", "Start", "Power on", "Ready")):
        u, v = 14 + 24 * (i % 2), 33 - 20 * (i // 2)
        p.box(u - 7, v - 4, u + 7, v + 7, ((140, 144, 146), 0.5, 0.0), 1.2, ((40, 42, 44), 0.5, 0.0), 0.5)
        p.disc(u - 4, v + 4, 1.6, ((70, 40, 36), 0.3, 0.0))
        p.text(s, u, v - 6.4, 2.6, ((230, 230, 226), 0.5, 0.0))
    return p


def cartridge():
    """Quarter-inch cartridge from above: two reels, the belt round three rollers (manual, page 229)."""
    p = Pic(152, 102, 5, ((62, 58, 54), 0.2, 0.0))
    p.box(2, 2, 150, 100, ((74, 69, 64), 0.18, 0.0), 3.0, ((30, 29, 28), 0.3, 0.0), 0.8)
    for u, v, r in ((46, 50, 24), (100, 50, 36)):
        p.disc(u, v, r, ((52, 38, 30), 0.3, 0.0))
        for q in range(int(r) - 2, 13, -3):
            p.disc(u, v, q, ((58, 43, 34), 0.3, 0.0), ((44, 32, 26), 0.3, 0.0), 0.25)
        p.disc(u, v, 12, ((196, 194, 186), 0.4, 0.0))
        p.disc(u, v, 3, ((40, 40, 42), 0.4, 0.0))
    for u, v in ((14, 14), (138, 14), (76, 88)):
        p.disc(u, v, 8, ((188, 186, 178), 0.4, 0.0), ((50, 50, 50), 0.4, 0.0), 0.6)
    p.line([(14, 6), (138, 6), (145, 16), (82, 94), (70, 94), (7, 16), (14, 6)], ((28, 26, 26), 0.5, 0.0), 0.9)
    return p


def tall(p):
    a, b = p
    return a.transpose(Image.ROTATE_90), b.transpose(Image.ROTATE_90)


def chip_top(w, h, seed):
    p = Pic(w, h, 10, ((38, 38, 41), 0.5, 0.0))
    p.box(0, h / 2 - 1, 1.2, h / 2 + 1, ((20, 20, 22), 0.6, 0.0))
    p.print_lines(3, h * 0.24, w - 3, h * 0.76, 2, ((128, 128, 128), 0.5, 0.0), seed, 0.8)
    return p


def artwork(a):
    pics = {n: board(n).done() for n in plan.BOARDS}
    chip = chip_top(19.4, 6.4, 3).done()
    white = Pic(12, 6, 6, ((214, 211, 198), 0.5, 0.0))
    for i in range(4):
        white.box(1 + 2.6 * i, 1.5, 3 + 2.6 * i, 4.5, ((30, 30, 32), 0.6, 0.0), 0.4)
    pics |= {
        "back": backplane().done(), "comb": comb().done(), "perf": perforated().done(), "tag": label(60, 34, 1).done(), "lamps": operator().done(), "reel": cartridge().done(), "solder": solder(205, 212, 4).done(),
        "t_dip": chip, "t_dipv": tall(chip), "p_dark": shared.pins(20, 2, "dark").done(), "p_white": shared.pins(12, 2, ((196, 192, 178), 0.5, 0.0)).done(), "ribbon": shared.ribbon().done(), "c_white": white.done(), "c_dark": white.done(),
    }  # fmt: skip
    swatch = {}
    for n, c in (FLAT | shared.MORE | MORE).items():
        col, r, m = look(c)
        swatch[n] = Image.new("RGB", (16, 16), col), Image.new("RGB", (16, 16), (255, round(r * 255), round(m * 255)))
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
    sheet.resize((2624, 1312), Image.LANCZOS).save(f"{a}/sy_inside.png")
    shine.resize((SIZE[0] // 4, SIZE[1] // 4), Image.BOX).save(f"{a}/sy_inside_shine.png")
    return {"syi": out, "syi_flat": flat}
