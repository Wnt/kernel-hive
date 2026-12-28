"""Printed matter for the inside of the opened Apollo DN3500: faces of its boards with the tops of their chips, labels, drilled sheet. One
sheet and one map of shine. The supply's yellow label carries the words that the photo lets one read; its small print is grey lines. Serial
numbers, bar codes and marks of chip makers are left out."""

import random

from art import Image

from machines import deepblue_inart as shared
from machines import dn3500_board as plan
from machines import symbolics3600_inart as sister
from machines import xl1200_inart as xl
from machines.deepblue_art import FLAT
from machines.ibmz14_pic import Pic, look

SIZE = (3584, 2720)
GREEN, TRACE = ((52, 64, 44), 0.42, 0.0), ((72, 86, 58), 0.4, 0.0)
CARDGREEN = {
    "disk": ((62, 78, 58), 0.4, 0.0),
    "ring": ((40, 104, 66), 0.38, 0.0),
    "color": ((126, 122, 62), 0.4, 0.0),
    "unknown": ((44, 132, 44), 0.36, 0.0),
}
ZINC, ZINC2 = ((188, 196, 190), 0.4, 0.35), ((158, 166, 160), 0.44, 0.35)
INK, GREY, SILVER = ((44, 44, 46), 0.5, 0.0), ((128, 128, 126), 0.5, 0.0), ((206, 206, 204), 0.34, 0.35)
YELLOW, ORANGE, PAPER = ((246, 208, 8), 0.5, 0.0), ((240, 120, 26), 0.5, 0.0), ((226, 226, 222), 0.5, 0.0)
SANS = "BarlowSemi-Medium.ttf"
MORE = xl.MORE | {
    "zinc": ZINC, "zinc2": ZINC2, "psu": SILVER, "seal": ((214, 216, 212), 0.36, 0.3), "resin": ((206, 198, 174), 0.5, 0.0), "battery": ((52, 53, 56), 0.5, 0.0), "delay": ((92, 140, 62), 0.4, 0.0), "pcbmem": ((58, 66, 48), 0.45, 0.0), "white2": ((222, 222, 216), 0.5, 0.0),
    "casting": ((66, 66, 70), 0.5, 0.2), "bezeldark": ((60, 58, 55), 0.6, 0.0), "redplug": ((196, 52, 26), 0.45, 0.0), "gate": ((112, 116, 126), 0.4, 0.1), "redlabel": ((222, 54, 26), 0.5, 0.0), "wpink": ((214, 84, 96), 0.45, 0.0), "wlime": ((132, 190, 44), 0.45, 0.0), "ledoff": ((92, 34, 24), 0.35, 0.0),
}  # fmt: skip


def base(name, w, h, k, ground, parts):
    p = Pic(w, h, k, ground)
    r = random.Random(name)
    big = [q for q in parts if q[0] in ("chip", "wide", "vic", "plcc", "gate", "eprom")]
    keep, shared.TRACE = shared.TRACE, tuple([tuple(min(255, c + 20) for c in ground[0]), 0.4, 0.0])
    for a in big:
        near = sorted((b for b in big if b is not a), key=lambda b: abs(b[1] - a[1]) + abs(b[2] - a[2]))[:6]
        for b in r.sample(near, min(2, len(near))):
            shared.bundle(
                p,
                r,
                *[(q[1] + r.uniform(-0.4, 0.4) * q[3], q[2] + r.uniform(-0.4, 0.4) * q[4]) for q in (a, b)],
                r.randint(3, 6),
                1.27,
            )
    shared.TRACE = keep
    for _ in range(round(w * h / 90)):
        p.disc(r.uniform(3, w - 3), r.uniform(3, h - 3), 0.45, xl.TIN)
    return p


def part(p, i, kind, x, z, a, b, t):
    x0, z0, x1, z1 = x - a / 2, z - b / 2, x + a / 2, z + b / 2
    if kind in ("wide", "eprom"):
        xl.legs(p, x, z, a, b)
        p.box(x0, z0, x1, z1, xl.CHIP, 0.3)
        if kind == "eprom":
            p.box(x0 + 0.6, z0 + 2, x1 - 0.6, z1 - 2, PAPER, 0.5)
            for q in (-2.4, 1.4):
                p.box(x + q, z - b * 0.3, x + q + 0.9, z + b * (0.28 if q < 0 else 0.1), GREY)
        else:
            u, v = (0.4, b * 0.3) if b > a else (a * 0.3, 0.4)
            p.box(x - u, z - v, x + u, z + v, xl.PALE)
    elif kind == "gate":
        p.box(x0 - 1, z0 - 1, x1 + 1, z1 + 1, "dark", 0.6)
        p.box(x0, z0, x1, z1, ((112, 116, 126), 0.4, 0.1), 1.6)
        p.box(x0 + 9, z0 + 9, x1 - 9, z1 - 9, ((112, 116, 126), 0.4, 0.1), 2.2, INK, 0.7)
    elif kind in ("plug", "hdr", "delay", "power", "switch8", "led", "dac"):
        p.box(x0 - 0.6, z0 - 0.6, x1 + 0.6, z1 + 0.6, xl.INK)
    else:
        xl.draw(p, i, kind, x, z, a, b, t)


def main_board():
    p = base("main", plan.W, plan.H, 4.0, GREEN, plan.MAIN)
    for u, v, a, b in plan.SOCKETS + plan.MEM_SOCKETS:
        p.box(u - a / 2 - 0.8, v - b / 2 - 1, u + a / 2 + 0.8, v + b / 2 + 1, xl.INK)
        p.box(u - a / 2, v - b / 2, u + a / 2, v + b / 2, "dark")
        n = int(b / 2.54) - 1
        for i in range(n):
            for s in (-1, 1):
                p.box(
                    u + s * 2.3 - 0.9,
                    v + (i - (n - 1) / 2) * 2.54 - 0.5,
                    u + s * 2.3 + 0.9,
                    v + (i - (n - 1) / 2) * 2.54 + 0.5,
                    xl.GOLD,
                )
    for u, v, a in (plan.CPU, plan.FPU):
        p.box(u - a / 2 - 1, v - a / 2 - 1, u + a / 2 + 1, v + a / 2 + 1, "dark", 0.6)
        xl.dots(p, u, v, a, a, 3, xl.GOLD, 0.45)
    for i, q in enumerate(plan.MAIN):
        part(p, i, *q)
    for u, v in ((173.7, 168.6), (48, 6), (6, 371), (312, 371), (312, 6), (70, 166)):
        p.box(u - 4.5, v - 4.5, u + 4.5, v + 4.5, ((60, 104, 62), 0.4, 0.0), 0.6)
        p.disc(u, v, 2.2, "void")
    return p


def card(name):
    (w, h), parts = plan.CARDS[name]
    p = base(name, w, h, 3.8, CARDGREEN[name], parts)
    for i, q in enumerate(parts):
        part(p, i, *q)
    return p


def fingers():
    """Foot of a card: the gilt contacts of the two edge connectors."""
    p = Pic(145, 8.4, 4, CARDGREEN["disk"])
    for i in range(18):
        p.box(1.4 + 2.54 * i, 0.5, 3.2 + 2.54 * i, 8, xl.GOLD)
    for i in range(31):
        p.box(62.0 + 2.54 * i, 0.5, 63.8 + 2.54 * i, 8, xl.GOLD)
    return p


def solder_side(parts, w, h, k, ground):
    """Back of a board: the soldered legs of its larger parts."""
    p = Pic(w, h, k, ground)
    for kind, x, z, a, b, _t in parts:
        if kind in ("chip", "wide", "eprom"):
            xl.legs(p, w - x, z, a, b)
        elif kind in ("vic", "gate"):
            xl.dots(p, w - x, z, a, b, 2, xl.TIN, 0.7)
    return p


def memory():
    p = base("memory", *plan.MEM, 4, GREEN, plan.MEMCHIPS)
    for i, q in enumerate(plan.MEMCHIPS):
        part(p, i, *q)
    for i in range(48):
        p.box(26 + 2.54 * i, 0.3, 27.8 + 2.54 * i, 6, xl.GOLD)
    return p


def lid(k=9):
    """Gold lid in a purple ceramic body; the maker's number of the chip as on the photo of the museum's own type."""

    def one(name, a, gold):
        p = Pic(a, a, k, ((84, 62, 96), 0.4, 0.0))
        q = (a - gold) / 2
        p.box(q, q, a - q, a - q, ((226, 184, 62), 0.26, 0.55), 0.6, ((150, 112, 30), 0.3, 0.5), 0.3)
        p.text(name, a / 2, a / 2 + 2.2, 2.4, ((92, 70, 24), 0.4, 0.2), SANS)
        p.print_lines(q + 4, a / 2 - 5, a - q - 4, a / 2 - 0.4, 2, ((120, 92, 34), 0.4, 0.2), 5, 0.6)
        return p

    return {"cpu": one("MC68030", plan.CPU[2], 21.0), "fpu": one("MC68882", plan.FPU[2], 19.0)}


def supply_top():
    """212.6 x 150 mm: stamps, type label and the yellow warning, as they stand for a reader in front of the machine's rear."""
    p = Pic(212.6, 150, 5.2, SILVER)
    w = 212.6

    def at(px, py):
        """Pixels of the photo from above, squared up along the four corners of the lid."""
        t = (py - 556) / 356
        left, right = 119 - 28 * t, 600 + 1 * t
        return (px - left) / (right - left) * w, 150 - t * 150

    def words(s, px, py, size, c=INK, a="lm"):
        p.text(s, *at(px, py), size, c, "FiraSansCondensed-Medium.ttf", a)

    # yellow label
    (a, b), (c, d) = at(418, 868), at(568, 616)
    p.box(a, b, c, d, YELLOW, 1.2)
    for s, t, y in (
        ("CAUTION !", "HAZARDOUS AREA", 660),
        ("ATTENTION !", "ZONE DANGEREUSE", 698),
        ("VORSICHT !", "GEFAHRENZONE", 742),
        ("PRECAUCION !", "AREA PELIGROSA", 795),
    ):
        words(s, 420, y, 3.1)
        words(t, 563, y, 3.1, INK, "rm")
        for q0, q1 in ((420, 420 + len(s) * 4.3), (563 - len(t) * 4.5, 563)):
            u, v = at(q0, y + 5.4)
            p.box(u, v - 0.12, at(q1, y)[0], v + 0.12, INK)
    for y0, y1, n, x1 in (
        (671, 687, 3, 505),
        (708, 732, 4, 510),
        (753, 785, 5, 540),
        (806, 838, 5, 508),
        (846, 866, 2, 555),
    ):
        (u0, v0), (u1, v1) = at(420, y1), at(x1, y0)
        p.print_lines(u0, v0, u1, v1, n, ((112, 100, 40), 0.5, 0.0), y0, 0.55)
    for i, x in enumerate((443, 494, 541)):
        u, v = at(x, 634)
        if i < 2:
            p.poly([(u - 6, v - 5), (u + 6, v - 5), (u, v + 5.6)], INK)
            p.line(
                [
                    (u + (0 if not i else 1.5), v + 2.6),
                    (u - (0 if not i else 1.2), v - 0.6),
                    (u + (0 if not i else 0.8), v - 0.8),
                    (u, v - 3.2),
                ],
                YELLOW,
                1.0,
            )
        else:
            p.disc(u, v, 5.8, INK)
            p.disc(u, v, 5.0, YELLOW)
            p.line([(u - 3.6, v - 3.6), (u + 3.6, v + 3.6)], INK, 0.9)
            p.line([(u - 2.6, v + 2.6), (u + 2.6, v - 2.6)], INK, 1.2)
    # type label: red mark and type; the table of voltages is only partly legible, so it stays lines
    (a, b), (c, d) = at(293, 758), at(396, 690)
    p.box(a, b, c, d, ((214, 214, 212), 0.4, 0.1), 0.3, INK, 0.35)
    words("ASTEC", 296, 702, 3.0, ((196, 60, 52), 0.5, 0.0))
    words("MODEL AA13331", 329, 695, 2.4)
    words("MADE IN U.K.", 329, 702, 2.2)
    words("MAXIMUM OUTPUT POWER", 297, 712, 2.1)
    for y in (706, 716, 748):
        p.line([at(293, y), at(396, y)], INK, 0.3)
    p.line([at(343, 716), at(343, 748)], INK, 0.3)
    for x0, x1, n in ((297, 338, 3), (347, 390, 6)):
        (u0, v0), (u1, v1) = at(x0, 746), at(x1, 718)
        p.print_lines(u0, v0, u1, v1, n, GREY, x0, 0.6)
    # test stamps
    words("HI", 506, 565, 2.6, GREY, "mm")
    words("POT", 506, 572, 2.6, GREY, "mm")
    words("EARTH", 543, 565, 2.6, GREY, "mm")
    words("BOND", 543, 572, 2.6, GREY, "mm")
    p.line([at(487, 577), at(562, 577)], GREY, 0.5)
    p.line([at(524, 560), at(524, 614)], GREY, 0.5)
    for x in (506, 543):
        p.disc(*at(x, 595), 6.0, GREY)
        p.disc(*at(x, 595), 5.5, SILVER)
    p.box(*at(331, 662), *at(352, 641), ((74, 74, 76), 0.5, 0.1))
    return p


def warning():
    """Label on the drive cover: the battery warning in six languages as it reads; the Japanese last line is too small to read and stays a line."""
    p = Pic(92, 50, 8, PAPER)
    p.box(0, 37.5, 92, 50, ORANGE)
    p.text("WARNING", 56, 43.6, 7.4, ((70, 40, 16), 0.5, 0.0), "Barlow-Medium.ttf")
    p.poly([(14, 39.6), (25, 39.6), (19.5, 48.6)], ((70, 40, 16), 0.5, 0.0))
    p.poly([(15.6, 40.4), (23.4, 40.4), (19.5, 47)], ORANGE)
    p.line([(19.5, 45), (19.5, 42.6)], ((70, 40, 16), 0.5, 0.0), 0.8)
    rows = (
        "BATTERY TO BE SERVICED BY TRAINED",
        "PERSONNEL ONLY",
        "BATTERIE NUR VON AUSGEBILDETEM FACHPERSONAL",
        "WARTEN LASSEN",
        "LA PILE NE PEUT ETRE REPAREE QUE PAR DU",
        "PERSONNEL SPECIALISE",
        "ONDERHOUD VAN DE BATTERIJ DIENT ALLEEN DOOR",
        "BEKWAAM PERSONEEL UITGEVOERD TE WORDEN",
        "EL SERVICIO DE MANTENIMIENTO DEL ACUMULADOR DEBERA",
        "SER EFECTUADO UNICAMENTE POR PERSONAL EXPERTO",
        "BATTERIBYTE SKALL ENDAST UTFORAS AV",
        "UTBILDAD PERSONAL",
    )
    for i, s in enumerate(rows):
        p.text(s, 6, 34.6 - 2.75 * i, 1.9, INK, "FiraSansCondensed-Medium.ttf", "lm")
    p.print_lines(6, 0.8, 50, 2.6, 1, GREY, 3, 0.8)
    return p


def chassis_front():
    """Sheet behind the plastic front, 340 mm wide from x = -262: round air holes in two fields, placed as figure 6-1 of the Technical Reference draws them."""
    p = Pic(340, 157, 2.2, ZINC)
    p.honey(194, 20, 291, 89, 6.2, 2.2)
    p.honey(98, 5, 180, 29, 6.2, 2.2)
    return p


def drive_label():
    p = Pic(110, 40, 5, ((198, 200, 198), 0.36, 0.2))
    p.print_lines(8, 6, 100, 34, 5, GREY, 8, 1.4)
    return p


def artwork(a):
    pics = {"main": main_board(), "mem": memory(), "psutop": supply_top(), "warning": warning(), "solderside": solder_side(plan.MAIN, plan.W, plan.H, 1.6, GREEN), "cardback": solder_side(plan.COLOR, *plan.TALL, 1.6, CARDGREEN["ring"]), "chfront": chassis_front(), "fingers": fingers(), "drivelabel": drive_label(), "sheet": Pic(12, 12, 4, ZINC), "p_dark": shared.pins(20, 2, "dark"), "p_white": shared.pins(12, 2, ((196, 192, 178), 0.5, 0.0))} | {n: card(n) for n in plan.CARDS} | lid()  # fmt: skip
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
    sheet.save(f"{a}/dn_inside.png")
    shine.resize((SIZE[0] // 4, SIZE[1] // 4), Image.BOX).save(f"{a}/dn_inside_shine.png")
    return {"dni": out, "dni_flat": flat}
