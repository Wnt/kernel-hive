"""Pictures for the insides of the IBM z14: the processor drawer from above after IBM's photograph, the rest plain. All drawn here."""

import random

from art import Image

from machines.ibmz14_art import pack
from machines.ibmz14_pic import Pic, look

SIZE = (2560, 2048)
FLAT = {
    "in_pcb": ((26, 92, 66), 0.45, 0.0),
    "in_copper": ((190, 120, 84), 0.32, 0.5),
    "in_black": ((24, 24, 26), 0.5, 0.0),
    "in_steel": "steel",
    "in_dark": "dark",
}
CAGE, BOARD, DIMM = (656, 180), (656, 232), (200, 60)
LID, FLANK, FINS, CARD, TOP = (616, 520), (520, 289), (620, 520), (240, 160), (492, 480)


def cage(k):
    """Steel cover over the fanout cards: a row of vents near the front, small rivets behind. The front is at the lower edge."""
    w, h = CAGE
    p = Pic(w, h, k, "steel")
    p.box(506, 0, w, h, "zinc")
    p.box(570, 104, 634, 140, "yellow")
    p.warn(620, 122, 24)
    p.print_lines(574, 108, 604, 136, 4, "ink", 2)
    for i in range(12):
        x = 22 + i * 41
        p.grid(x - 13, 22, x + 13, 56, 4.6, 4.6, 3.6, 3.6)
        for z in (80, 84, 150):
            p.disc(x - 12, z, 1.8, "dark")
    p.line([(0, 66), (506, 66)], "steel2", 0.8)
    return p


def board(k):
    """The drawer's board where it lies open, between the fanouts and the memory; x from the left as seen from the front."""
    w, h = BOARD
    p = Pic(w, h, k, ((24, 88, 62), 0.42, 0.0))
    rnd = random.Random(14)
    for i in range(240):
        x, z, n = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(10, 60)
        way = rnd.choice(((1, 0), (0, 1), (0.7, 0.7)))
        p.line([(x, z), (x + n * way[0], z + n * way[1])], ((34, 106, 76), 0.42, 0.0), 0.7)
    for i in range(9):  # copper coloured coils left of the control module
        p.box(
            84 + 14 * (i % 3) + 8 * (i // 3),
            20 + 24 * (i // 3) + 3 * (i % 3),
            95 + 14 * (i % 3) + 8 * (i // 3),
            25 + 24 * (i // 3) + 3 * (i % 3),
            ((178, 104, 70), 0.35, 0.4),
            1,
        )
    for i in range(160):
        x, z = rnd.uniform(0, w), rnd.uniform(0, h)
        p.box(x, z, x + rnd.choice((2, 3)), z + 1.4, ((150, 142, 126), 0.45, 0.2))
    p.box(500, 10, 640, 90, "black")
    p.honey(505, 14, 636, 86, 9, 2.6, "void")
    p.box(140, 30, 146, 90, "white")
    p.box(60, 22, 72, 74, "black2")
    return p


def dimm(k):
    p = Pic(*DIMM, k, ((30, 30, 32), 0.42, 0.1))
    p.box(8, 6, 192, 52, ((42, 42, 45), 0.4, 0.2), 2)
    p.box(40, 18, 128, 42, "white")
    p.bars(46, 30, 122, 40, 6)
    p.print_lines(46, 20, 122, 28, 2)
    return p


def lid(k):
    p = Pic(*LID, k, "steel")
    rnd = random.Random(3)
    for x in (10, 208, 408, 606):
        for z in (12, 180, 340, 508):
            p.screw(x, z, 2.6, "steel2")
    for i in range(14):
        x = rnd.uniform(40, 560)
        p.disc(x, rnd.uniform(30, 480), 1.5, "steel2")
    return p


def flank(k):
    p = Pic(*FLANK, k, "steel")
    p.box(20, 236, 300, 262, "steel2", 12)
    p.box(24, 240, 296, 258, "steel", 9)
    for x, z in ((60, 60), (200, 150), (330, 60), (420, 230), (470, 120), (480, 30)):
        p.disc(x, z, 7, "steel2", "bright", 1)
    return p


def fins(k):
    """The heat exchanger: fine upright fins between the bends of its pipes."""
    w, h = FINS
    p = Pic(w, h, k, "dark")
    for i in range(int((w - 60) / 3)):
        p.box(30 + i * 3, 10, 31.4 + i * 3, h - 10, "steel2")
    for j in range(12):
        z = 30 + j * 40
        p.box(28, z, w - 28, z + 5, ((150, 96, 66), 0.4, 0.4))
    p.box(0, 0, 30, h, "steel")
    p.box(w - 30, 0, w, h, "steel")
    p.box(0, 0, w, 12, "steel")
    p.box(0, h - 12, w, h, "steel")
    return p


def card(k):
    """Side of an I/O card. No photograph shows one: a plain board with one heat sink, ESTIMATE."""
    w, h = CARD
    p = Pic(w, h, k, ((26, 90, 64), 0.45, 0.0))
    p.box(90, 60, 160, 124, "black", 2)
    for i in range(12):
        p.box(93 + i * 5.6, 62, 95.4 + i * 5.6, 122, "steel2")
    for x, z in ((40, 30), (40, 70), (40, 110), (186, 40), (186, 86)):
        p.box(x - 12, z - 10, x + 12, z + 10, "black", 1)
    rnd = random.Random(8)
    for i in range(60):
        x, z = rnd.uniform(4, w - 8), rnd.uniform(4, h - 8)
        p.box(x, z, x + 3, z + 1.6, "steel2")
    p.box(w - 8, 20, w, 130, "gold")
    return p


def top(k):
    w, h = TOP
    p = Pic(w, h, k, ((54, 54, 57), 0.5, 0.1))
    p.honey(30, 300, w - 30, 440, 9, 3)
    for x in (12, w - 12):
        for z in (14, h / 2, h - 14):
            p.screw(x, z, 3)
    p.box(160, 60, 330, 170, "white")
    p.bars(170, 140, 320, 160, 9)
    p.print_lines(170, 68, 320, 132, 7)
    return p


def artwork(a):
    made = {
        "cage": cage(2.4),
        "board": board(2.4),
        "dimm": dimm(2.4),
        "lid": lid(1.1),
        "flank": flank(1.1),
        "fins": fins(1.7),
        "card": card(2.0),
        "top": top(1.1),
    }
    done = sorted(((n, *p.done()) for n, p in made.items()), key=lambda t: -t[1].height)
    w, hh = SIZE
    used, spots = pack([t[1].size for t in done], w)
    if used > hh - 32:
        raise ValueError(f"inside atlas full: {used}")
    hh = -(-(used + 40) // 128) * 128
    sheet, shine, out, flat = Image.new("RGB", (w, hh), (30, 30, 32)), Image.new("RGB", (w, hh), (255, 140, 0)), {}, {}
    for (n, im, sh), (x, y) in zip(done, spots):
        sheet.paste(im, (x, y))
        shine.paste(sh, (x, y))
        out[n] = (x / w, 1 - (y + im.height) / hh, (x + im.width) / w, 1 - y / hh)
    for i, (n, c) in enumerate(FLAT.items()):
        c, r, m = look(c)
        x, y = 4 + 28 * i, hh - 28
        sheet.paste(c, (x, y, x + 24, y + 24))
        shine.paste((255, round(r * 255), round(m * 255)), (x, y, x + 24, y + 24))
        flat[n] = ((x + 12) / w, 1 - (y + 12) / hh)
    print("[hq] ibmz14 inside atlas", w, hh)
    sheet.save(f"{a}/ibmz14_inside.png")
    shine.save(f"{a}/ibmz14_inside_shine.png")
    return {"z14_in": out, "z14_in_flat": flat}
