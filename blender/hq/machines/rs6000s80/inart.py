"""Printed matter for the inside of the RS/6000 S80: sheet metal, the backplane, the board of the I/O tray and the faces of supplies, cards and disks.
IBM's drawings give outlines, slots and connectors; the small parts and tracks on the boards are ESTIMATE. Labels are left out."""

import random

import art
from art import Image

from machines.rs6000s80 import art as outer
from machines.rs6000s80 import inlay as plan
from machines.ibmz14.pic import look, Pic

SIZE = (4096, 3520)
OUTER = 0.75  # scale of the closed machine's print in the sheet of the open one
GREEN = ((26, 58, 42), 0.38, 0.0)
TRACE = ((46, 86, 62), 0.38, 0.0)
CHIP = ((33, 33, 36), 0.5, 0.0)
CHIP2 = ((57, 57, 61), 0.5, 0.0)
TIN = ((184, 186, 182), 0.34, 0.4)
GOLD = ((204, 168, 84), 0.3, 0.5)
STEEL = ((138, 141, 143), 0.36, 0.45)
STEEL2 = ((122, 125, 128), 0.4, 0.45)
LINE = ((52, 54, 56), 0.5, 0.2)
BLOCK = ((58, 60, 66), 0.45, 0.0)
MORE = {
    "steel": STEEL, "steel2b": STEEL2, "shade": ((92, 95, 97), 0.5, 0.3), "board": GREEN, "chip": CHIP, "tin": TIN, "fin": ((168, 171, 173), 0.32, 0.5),
    "latch": ((27, 27, 29), 0.42, 0.0), "slotw": ((222, 220, 208), 0.5, 0.0), "slotb": ((40, 40, 44), 0.5, 0.0), "guard": ((176, 178, 178), 0.3, 0.5), "fan": ((24, 24, 26), 0.5, 0.0),
    "wwire": ((214, 214, 208), 0.42, 0.0), "bwire": ((26, 26, 28), 0.42, 0.0), "ribbon": ((150, 152, 158), 0.55, 0.0), "cone": ((40, 38, 36), 0.8, 0.0), "edge": ((120, 126, 84), 0.6, 0.0),
}  # fmt: skip


def sheet_metal():
    """Plated steel with the faint streaks of the rolling mill."""
    r, p = random.Random(5), Pic(120, 120, 1.7, STEEL)
    for _ in range(260):
        z, v, x = r.uniform(0, 120), r.randint(-6, 6), r.uniform(-30, 110)
        p.line([(x, z), (x + r.uniform(20, 90), z)], ((138 + v, 141 + v, 143 + v), 0.36, 0.45), 0.35)
    return p


def bundle(p, r, a, b, n, step=1.1):
    """Tracks side by side: along, a corner of 45 degrees, up."""
    (x0, y0), (x1, y1) = a, b
    sx, sy = (1 if x1 >= x0 else -1), (1 if y1 >= y0 else -1)
    cut = min(abs(x1 - x0), abs(y1 - y0), r.uniform(8, 26))
    for i in range(n):
        o = (i - n / 2) * step
        q = [(x0, y0 + o), (x1 - sx * cut - sx * sy * o * 0.4, y0 + o), (x1 - sx * sy * o, y0 + sy * cut + o * 0.4), (x1 - sx * sy * o, y1)]  # fmt: skip
        p.line([(min(max(u, 2), p.w - 2), min(max(v, 2), p.h - 2)) for u, v in q], TRACE, 0.42)
        for u, v in (q[0], q[-1]):
            if 2 < u < p.w - 2 and 2 < v < p.h - 2:
                p.disc(u, v, 0.6, TIN)


def chip(p, x, y, w, h, pitch=1.6):
    for s in "nsew":
        n = max(2, int(((w if s in "ns" else h) - 1.6) / pitch))
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            if s in "ns":
                q = y + h / 2 if s == "n" else y - h / 2 - 1.7
                p.box(x + t - 0.45, q, x + t + 0.45, q + 1.7, TIN)
            else:
                q = x + w / 2 if s == "e" else x - w / 2 - 1.7
                p.box(q, y + t - 0.45, q + 1.7, y + t + 0.45, TIN)
    p.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, CHIP, 0.4, CHIP2, 0.4)
    p.disc(x - w / 2 + 2, y + h / 2 - 2, 0.7, CHIP2)


def small(p, r, n, keep=()):
    """Resistors and capacitors in short rows, clear of the boxes `keep`."""
    for _ in range(n):
        x, y, k = r.uniform(6, p.w - 20), r.uniform(6, p.h - 10), r.randint(1, 5)
        if any(a - 4 < x + 8 and x < c + 4 and b - 4 < y + 3 and y < d + 4 for a, b, c, d in keep):
            continue
        body = r.choice((CHIP, ((170, 140, 104), 0.5, 0.0)))
        for i in range(k):
            u = x + i * 2.6
            if u + 1.6 < p.w - 3:
                p.box(u, y, u + 1.5, y + 2.8, TIN)
                p.box(u, y + 0.7, u + 1.5, y + 2.1, body)


def ground(w, h, k, seed, tracks):
    r, p = random.Random(seed), Pic(w, h, k, GREEN)
    for _ in range(tracks):
        a, b = (r.uniform(8, w - 8), r.uniform(8, h - 8)), (r.uniform(8, w - 8), r.uniform(8, h - 8))
        bundle(p, r, a, b, r.randint(4, 12))
    return r, p


def around(c):
    x, y, w, h = c
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def planar():
    """Board of the I/O tray, without its slots and plugs."""
    r, p = ground(*plan.PLANAR, 3.0, 11, 90)
    chips = [(75, 92, 32, 32), (160, 84, 32, 32), (300, 96, 32, 32), (384, 60, 27, 27), (232, 150, 36, 36), (230, 92, 24, 18), (120, 40, 20, 14), (270, 44, 20, 14), (345, 130, 14, 20)]  # fmt: skip
    keep = [(x - 6, y0 - 4, x + 6, y1 + 4) for x, y0, y1 in plan.slot_places()] + [around(c) for c in chips]
    small(p, r, 330, keep)
    for c in chips:
        chip(p, *c)
    for x, y in ((8, 8), (8, p.h - 8), (p.w - 8, 8), (p.w - 8, p.h - 8), (p.w / 2, 12), (p.w / 2, p.h - 90)):
        p.disc(x, y, 4, TIN)
        p.disc(x, y, 1.8, "void")
    return p


def adapter(seed, big):
    """Component side of a PCI card."""
    w, h = plan.PCI
    r, p = ground(w, h, 3.0, seed, 16)
    at = [
        (w * 0.42, h * 0.52, 28, 28),
        (w * 0.7, h * 0.62, 18, 12),
        (w * 0.7, h * 0.36, 18, 12),
        (w * 0.17, h * 0.62, 12, 18),
    ]
    if big:
        at += [(w * 0.88, h * 0.62, 12, 20), (w * 0.88, h * 0.32, 12, 20)]
    small(p, r, 60, [around(c) for c in at])
    for c in at:
        chip(p, *c)
    for i in range(62):  # contacts, at the end that faces the slot
        x = 25 + i * 1.32
        if not 58 < x < 61:
            p.box(x, 0, x + 0.8, 6.4, GOLD)
    return p


def backplane(rear):
    """System backplane with a column of connectors behind every slot."""
    z0, z1 = plan.SHELF_LOW, plan.CARD_Z[1] + 11
    _, p = ground(plan.CAGE_W, z1 - z0, 1.6, 23 + rear, 60)
    lo, hi = plan.CARD_Z[0] - z0, plan.CARD_Z[1] - z0
    for _, a, b, _kind in plan.REAR if rear else plan.FRONT:
        x = (a + b + plan.CAGE_W) / 2
        for q in range(3):
            y0 = lo + 24 + q * (hi - lo - 24) / 3
            y1 = y0 + (hi - lo) / 3 - 24
            p.box(x - 7, y0, x + 7, y1, BLOCK, 0.8, "void", 0.5)
            p.grid(x - 5.4, y0 + 2, x + 5.4, y1 - 2, 2.6, 2.6, 1.1, 1.1, "bright")
    for a, b in () if rear else plan.REGULATORS:
        x = (a + b + plan.CAGE_W) / 2
        p.box(x - 7, 60, x + 7, 175, BLOCK, 0.8, "void", 0.5)
        p.grid(x - 5, 63, x + 5, 172, 4.4, 5.2, 2.2, 3.4, TIN)
    return p


def shelf():
    """Card guides: a sheet with air holes between the plastic guides."""
    w, d = plan.CAGE_W, plan.CARD_D
    p = Pic(w, d, 1.6, STEEL2)
    for _, a, b, _k in plan.FRONT:
        x = (a + b + w) / 2
        for i in range(6):
            for s in (-13, 5):
                p.box(x + s, 12 + i * 55, x + s + 8, 54 + i * 55, "void", 3)
        p.box(x - 3, 4, x + 3, d - 4, CHIP)
        p.box(x - 1, 4, x + 1, d - 4, "void")
    return p


def bulk():
    """Front of a bulk power supply: rows of slots between two screws."""
    w, h = plan.BULK_W, plan.BULK_Z[1] - plan.BULK_Z[0]
    p = Pic(w, h, 2.6, STEEL2)
    for i in range(4):
        for j in range(17):
            x, z = 11 + i * 14.6 + (3 if j % 2 else 0), 26 + j * 10.6
            p.box(x, z, x + 9.5, z + 5.2, "void", 2.4)
    for z in (11, h - 11):
        p.screw(w / 2, z, 4)
    return p


def supply():
    """Inner end of a drawer supply: its long connector and the holes the fans blow through."""
    w, h = plan.PSU
    p = Pic(w, h, 2.6, STEEL)
    p.box(14, h - 26, w - 14, h - 8, CHIP, 1.2, LINE, 0.6)
    p.grid(18, h - 23, w - 18, h - 11, 4, 4.4, 1.8, 2.2, GOLD)
    p.honey(20, 12, w - 20, h - 34, 11, 3.8)
    return p


def disk_top():
    """Lid of a disk drive; its label stays blank."""
    w, d = 101.6, 146.0
    p = Pic(w, d, 3.0, TIN)
    p.box(4, 6, w - 4, d - 6, ((198, 200, 199), 0.3, 0.5), 7, LINE, 0.5)
    p.disc(w / 2, d * 0.62, 24, ((190, 192, 192), 0.3, 0.5), LINE, 0.4)
    p.box(18, 20, w - 18, 58, ((226, 226, 220), 0.5, 0.0), 1)
    for x in (9, w - 9):
        for y in (12, d / 2, d - 12):
            p.screw(x, y, 2)
    return p


def artwork(a):
    sheet, shine = art.Atlas(*SIZE), art.Atlas(*SIZE)
    pics = {
        "sheet": sheet_metal(), "planar": planar(), "pci1": adapter(3, True), "pci2": adapter(8, False), "plane_front": backplane(False), "plane_rear": backplane(True), "shelf": shelf(), "bulk": bulk(), "supply": supply(), "disk_top": disk_top(),
    }  # fmt: skip
    done = {n: p.done() for n, p in pics.items()}
    out, flat = {}, {}
    for n, to in (
        ("print", sheet),
        ("shine", shine),
    ):  # the printed matter of the closed machine goes in first, smaller
        im = Image.open(f"{a}/s80_{n}.png")
        im = im.resize((round(im.width * OUTER), round(im.height * OUTER)), Image.LANCZOS)
        place = to.add(im.convert("RGBA"))
    for n in sorted(done, key=lambda n: -done[n][0].height):
        out[n] = [sheet.add(done[n][0].convert("RGBA")), done[n][0].size]
        shine.add(done[n][1].convert("RGBA"))
    for n, c in {**outer.FLAT, **MORE}.items():
        col, r, m = look(c)
        x0, y0, x1, y1 = sheet.add(Image.new("RGBA", (16, 16), (*col, 255)))
        shine.add(Image.new("RGBA", (16, 16), (255, round(r * 255), round(m * 255), 255)))
        flat[n] = [(x0 + x1) / 2, (y0 + y1) / 2]
    sheet.im.convert("RGB").save(f"{a}/s80_inside.png")
    shine.im.convert("RGB").save(f"{a}/s80_inside_shine.png")
    return {"s80i": out, "s80i_flat": flat, "s80i_outer": place}
