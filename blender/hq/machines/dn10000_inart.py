"""Printed matter for the inside of the opened Apollo DN10000: faces of its boards with the tops of their chips, backplanes, labels. One
sheet and one map of shine. Of the labels only the words that a photo lets one read are there; the rest is grey lines. Serial numbers,
bar codes and marks of chip makers are left out."""

import random

from art import Image

from machines import deepblue_inart as shared
from machines import dn3500_inart as near
from machines import dn10000_board as plan
from machines import symbolics3600_inart as sister
from machines import xl1200_inart as xl
from machines.deepblue_art import FLAT
from machines.ibmz14_pic import Pic, look

SIZE = (3300, 3000)
SCALE = 3.1
GREEN, EDGE, XGREEN = ((34, 48, 38), 0.42, 0.0), ((58, 120, 58), 0.42, 0.0), ((34, 124, 74), 0.4, 0.0)
PURPLE, LID, GREY = ((104, 87, 134), 0.42, 0.0), ((224, 184, 84), 0.28, 0.5), ((96, 88, 102), 0.4, 0.1)
INK, PAPER, LINE = near.INK, near.PAPER, near.GREY
ORANGE, BLUE, YELLOW = ((226, 92, 40), 0.5, 0.0), ((66, 150, 206), 0.5, 0.0), ((232, 190, 40), 0.5, 0.0)
FACE = "FiraSansCondensed-Medium.ttf"
MORE = near.MORE | {
    "zinc": ((184, 188, 190), 0.4, 0.4), "zinc2": ((150, 154, 156), 0.44, 0.4), "guidered": ((172, 52, 42), 0.5, 0.0), "conred": ((122, 34, 34), 0.45, 0.0), "conpale": ((214, 206, 184), 0.5, 0.0),
    "bodge": ((52, 104, 206), 0.45, 0.0), "magenta": ((222, 40, 110), 0.45, 0.0), "flat": ((198, 200, 198), 0.55, 0.0), "flatedge": ((196, 70, 62), 0.55, 0.0), "pga": PURPLE, "rose": ((122, 72, 88), 0.42, 0.0), "disk": ((36, 36, 39), 0.45, 0.2), "tag": ORANGE,
    "yellowcap": ((178, 150, 88), 0.5, 0.0), "plastic": ((205, 198, 182), 0.6, 0.0), "drivegrey": ((119, 119, 122), 0.6, 0.0), "pcbedge": EDGE, "fanblk": ((26, 27, 29), 0.5, 0.0),
}  # fmt: skip


def part(p, i, kind, x, z, a, b, t):
    x0, z0, x1, z1 = x - a / 2, z - b / 2, x + a / 2, z + b / 2
    if kind in ("pga", "sink"):
        p.box(x0 - 0.8, z0 - 0.8, x1 + 0.8, z1 + 0.8, INK, 0.4)
        p.box(x0, z0, x1, z1, PURPLE, 0.5)
        if t == "gold":
            q = a * 0.155
            p.box(x - q, z - q, x + q, z + q, LID, 0.4)
            p.print_lines(x0 + 3, z1 - 9, x0 + 12, z1 - 3, 3, ((186, 176, 206), 0.45, 0.0), i, 0.5)
        elif t == "grey":
            q = a * 0.26
            p.box(x - q, z - q, x + q, z + q, GREY, 0.8)
            p.print_lines(x - q + 1.4, z - 2, x + q - 1.4, z + 5, 3, ((186, 180, 190), 0.45, 0.0), i, 0.5)
        elif not t:
            p.print_lines(x1 - 13, z1 - 8, x1 - 3, z1 - 3, 2, ((172, 160, 196), 0.45, 0.0), i, 0.5)
    elif kind == "fp":
        p.box(x0 - 1, z0 - 1, x1 + 1, z1 + 1, INK, 0.4)
        p.box(x0, z0, x1, z1, ((58, 58, 62), 0.45, 0.0) if t == "dark" else ((122, 72, 88), 0.42, 0.0), 0.6)
        q = a * 0.32
        p.box(x - q, z - q, x + q, z + q, ((24, 24, 26), 0.4, 0.0) if t == "dark" else ((106, 62, 76), 0.42, 0.0), 1)
    elif kind == "ram":
        xl.legs(p, x, z, a, b)
        p.box(x0, z0, x1, z1, ((52, 52, 55), 0.5, 0.0), 0.3)
        if a > b:
            p.print_lines(x0 + 3, z - 1.4, x1 - 3, z + 1.4, 2, xl.PALE, i, 0.45)
    elif kind == "dip40":
        xl.legs(p, x, z, a, b)
        p.box(x0, z0, x1, z1, ((108, 76, 58), 0.45, 0.0), 0.5)
        p.box(x - 9, z - 3.6, x + 9, z + 3.6, ((92, 64, 50), 0.45, 0.0), 0.4)
    elif kind == "tant":
        p.box(x0, z0, x1, z1, ((232, 158, 58), 0.5, 0.0), 0.4)
    elif kind == "label":
        p.box(x0, z0, x1, z1, PAPER)
        p.box(x - 0.4, z0 + 4, x + 0.4, z1 - 4, LINE)
    elif kind == "grid":
        p.box(x0, z0, x1, z1, INK)
        p.grid(x0 + 1, z0 + 1, x1 - 1, z1 - 1, 2.0, 2.0, 1.0, 1.0, xl.TIN, 0.4)
    elif kind in ("bar", "redplug", "greyplug", "socket8", "dark", "can", "axial"):
        p.box(x0 - 0.3, z0 - 0.3, x1 + 0.3, z1 + 0.3, INK)
    else:
        near.part(p, i, kind, x, z, a, b, t)


def board(name, w=plan.W, h=plan.H, k=SCALE, parts=None):
    parts = parts or plan.BOARDS[name]
    p = near.base(name, w, h, k, GREEN, parts)
    p.box(0, 0, w, 1.2, EDGE)
    for x in (0, w - 3.2):
        p.box(x, 0, x + 3.2, h, EDGE)
    if name == "mem":  # the marks of the places are the maker's
        p.text("1", 316, 246, 7, "white", FACE, turn=180)
        p.text("3", 12, 254, 7, "white", FACE)
        p.text("2", 12, 94, 7, "white", FACE)
    for i, q in enumerate(parts):
        part(p, i, *q)
    return p


def xbus():
    """240 x 250 mm, left face of the backplane of the processors, seen from the left: rows of soldered contacts to both sides of a clear middle."""
    p = Pic(240, 250, 2.6, XGREEN)
    for i in range(9):
        z = 26 + 22.25 * i
        for x0, x1 in ((12, 92), (150, 228)):
            p.box(x0 - 2, z - 4.6, x1 + 2, z + 4.6, ((26, 100, 60), 0.4, 0.0))
            p.grid(x0, z - 4, x1, z + 4, 2.54, 2.0, 1.4, 1.2, ((176, 168, 140), 0.3, 0.3), 0.4)
    for x, z in ((6, 6), (234, 6), (6, 244), (234, 244), (6, 125), (234, 125)):
        p.screw(x, z, 3)
    return p


def vback():
    p = Pic(240, 120, 2.4, ((22, 96, 62), 0.4, 0.0))
    for x in (6, 120, 234):
        p.screw(x, 8, 2.4)
    return p


def caution():
    """Label of the rear left post: the three headings can be read, of the text only that it is there."""
    p = Pic(80, 118, 5, PAPER)
    for i, s in enumerate(("CAUTION !", "ACHTUNG !", "ATTENTION !")):
        z = 112 - 39 * i
        p.text(s, 40, z - 4, 8.6, INK, FACE)
        p.print_lines(5, z - 31, 75, z - 12, 5, LINE, i + 3, 1.0)
        p.box(2, z - 34.6, 78, z - 34, INK)
    return p


def lidlabel():
    """Inside of a lid: orange head with the same three words."""
    p = Pic(140, 30, 4.5, PAPER)
    p.box(0, 21, 140, 30, ORANGE)
    for i, s in enumerate(("CAUTION", "ACHTUNG", "ATTENTION")):
        p.text(s, 23 + 47 * i, 25.4, 6, INK, FACE)
        p.print_lines(4 + 47 * i, 2, 44 + 47 * i, 19, 5, LINE, i + 11, 0.9)
    return p


def psuface():
    """Edge of the power supply, 336 x 72 mm: its label, a round yellow seal, stamps, all placed as the photo shows them."""
    p = Pic(336, 72, 4.2, MORE["zinc"])
    p.box(54, 22, 104, 66, PAPER)
    p.text("POWER COMPONENTS", 79, 61, 3.9, BLUE, FACE)
    p.print_lines(57, 25, 101, 56, 8, LINE, 5, 0.8)
    p.disc(148, 54, 12.5, YELLOW)
    p.disc(148, 54, 9.4, ((52, 120, 190), 0.5, 0.0))
    p.disc(148, 54, 8.4, YELLOW)
    p.box(142, 51, 154, 58, ((52, 120, 190), 0.5, 0.0), 1)
    for x in (113, 128):
        p.print_lines(x - 5, 48, x + 5, 60, 4, INK, x, 1.0)
    p.box(14, 50, 34, 56, LINE)
    for x0, x1, z0, z1 in (
        (8, 42, 18, 25),
        (48, 56, 22, 29),
        (76, 108, 22, 26),
        (117, 128, 21, 29),
        (168, 180, 21, 29),
        (182, 194, 23, 26),
        (222, 233, 22, 30),
        (238, 278, 19, 25),
        (255, 275, 40, 62),
    ):
        p.box(x0, z0, x1, z1, "void")
    return p


def disklabel():
    p = Pic(100, 22, 6, PAPER)
    p.text("Maxtor", 24, 13, 9, INK, "FiraSansCondensed-Medium.ttf")
    p.box(4, 4, 44, 6.4, ((196, 60, 52), 0.5, 0.0))
    p.print_lines(52, 3, 96, 19, 5, LINE, 7, 0.9)
    return p


def ribbon():
    """Flat cable, its ribs across: 100 x 60 mm."""
    p = Pic(100, 60, 5, MORE["flat"])
    for i in range(47):
        p.box(0, 1.27 * i, 100, 1.27 * i + 0.3, ((160, 163, 162), 0.55, 0.0))
    p.box(0, 0, 100, 1.3, MORE["flatedge"])
    return p


def grate(w=128.0, h=96.0):
    p = Pic(w, h, 3.4, "void")
    p.honey(1, 1, w - 1, h - 1, 6.6, 2.9, ((30, 31, 33), 0.5, 0.1))
    return p


def words():
    """White paper on the VME cage: a table, too small to read."""
    p = Pic(96, 40, 3.4, PAPER)
    for i in range(4):
        p.print_lines(4 + 23 * i, 4, 22 + 23 * i, 36, 7, LINE, i, 0.9)
    return p


def plate():
    p = Pic(120, 90, 3, MORE["zinc"])
    r = random.Random(9)
    for _ in range(420):
        x, z, q = r.uniform(4, 116), r.uniform(4, 86), r.uniform(1.4, 4)
        c = 184 + r.randint(-3, 3)
        p.poly(
            [(x + q * r.uniform(0.5, 1.2), z), (x, z + q * r.uniform(0.5, 1.2)), (x - q, z), (x, z - q)],
            ((c, c + 4, c + 6), 0.38, 0.4),
        )
    return p


def artwork(a):
    pics = {n: board(n) for n in ("cpu", "gfx", "mem", "io")}
    pics |= {
        "daughter": board("daughter", plan.DW, plan.DH), "vme": board("vme", plan.VW, plan.VH, 2.4, plan.VME), "at": board("at", plan.AW, plan.AH, 2.4, plan.AT), "solderside": near.solder_side(plan.BOARDS["cpu"], plan.W, plan.H, 1.5, GREEN), "xbus": xbus(), "vback": vback(),
        "caution": caution(), "lidlabel": lidlabel(), "psuface": psuface(), "disklabel": disklabel(), "ribbon": ribbon(), "grate": grate(), "words": words(), "sheet": plate(),
    }  # fmt: skip
    pics = {n: p.done() for n, p in pics.items()}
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
    sheet.save(f"{a}/dnx_inside.png")
    shine.resize((SIZE[0] // 4, SIZE[1] // 4), Image.BOX).save(f"{a}/dnx_inside_shine.png")
    return {"dni": out, "dni_flat": flat}
