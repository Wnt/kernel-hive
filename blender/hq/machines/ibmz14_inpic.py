"""Pictures for the parts of the opened processor drawer and the two I/O cards of the IBM z14. Drawn here after IBM's photographs
(ibmz14.sources.md, "Inside"); print that cannot be read there is grey rows without words."""

import random

from machines.ibmz14_pic import Pic

BOARD, CAGE, IFB = (656, 232), (505, 191), (151, 178)
DIMM, POL, FAN = (200, 104), (200, 104), (190, 130)
SCM, CAP = (68, 68), (66, 66)
FICON, CRYPTO, STRIP, TOP = (398, 142), (392, 160), (640, 14), (200, 9)
GREEN, DEEP = ((12, 92, 60), 0.68, 0.0), ((14, 70, 48), 0.68, 0.0)
TIN, COPPER = ((186, 184, 172), 0.35, 0.3), ((188, 112, 74), 0.35, 0.4)


def tone(c, d):
    return (tuple(max(0, min(255, q + d)) for q in c[0]), c[1], c[2])


def pcb(w, h, k, ground, seed, bundles=14, vias=160, clear=()):
    """Solder mask with bundles of parallel traces that bend by 45 degrees, vias and pads; nothing goes on the boxes `clear`."""
    p = Pic(w, h, k, ground)
    rnd = random.Random(seed)
    light, dark = tone(ground, 14), tone(ground, -12)
    for _ in range(max(3, bundles // 3)):
        x, z = rnd.uniform(0, w * 0.8), rnd.uniform(0, h * 0.7)
        p.box(x, z, x + rnd.uniform(w * 0.1, w * 0.3), z + rnd.uniform(h * 0.1, h * 0.3), tone(ground, 6), 2)
    for _ in range(bundles):
        x, z, n = rnd.uniform(0, w), rnd.uniform(0, h), rnd.randint(4, 11)
        a, b, c = (rnd.uniform(12, w * 0.2) for _ in range(3))
        sx, sz = rnd.choice((-1, 1)), rnd.choice((-1, 1))
        for i in range(n):
            q = i * 1.3
            p.line([(x, z + q), (x + sx * (a + sx * sz * -q * 0.4), z + q), (x + sx * (a + b * 0.5), z + q + sz * b * 0.5), (x + sx * (a + b * 0.5 + c), z + q + sz * b * 0.5)], light if i % 4 else dark, 0.5)  # fmt: skip
    for _ in range(vias):
        x, z = rnd.uniform(2, w - 2), rnd.uniform(2, h - 2)
        for i in range(rnd.choice((1, 1, 4, 6))):
            p.disc(x + i * 2.2, z, 0.6, TIN)
    for x0, z0, x1, z1 in clear:
        p.box(x0, z0, x1, z1, ground)
    return p


def pads(p, seed, n, x0, z0, x1, z1):
    """Rows of small parts' pads, light on the green."""
    rnd = random.Random(seed)
    for _ in range(n):
        x, z = rnd.uniform(x0, x1 - 8), rnd.uniform(z0, z1 - 4)
        for i in range(rnd.randint(2, 5)):
            p.box(x + i * 2.4, z, x + i * 2.4 + 1.3, z + 2.4, TIN)


def board(k):
    """The drawer's board, x from the left as seen from the front, front at the lower edge: open part, sockets, coils, black shield."""
    w, h = BOARD
    p = pcb(w, h, k, DEEP, 14, 40, 260)
    for x in (96, 189, 285, 380, 473, 566):  # round each processor module
        p.box(x - 41, 104, x + 41, 208, tone(DEEP, -16), 2)
        for i in range(13):
            for z in (106, 205):
                p.box(x - 38 + i * 6, z, x - 36 + i * 6, z + 1.8, TIN)
    for x in (143, 237, 332, 426, 520):  # the green ribs between them, full of vias and small parts
        for j in range(24):
            for i in range(4):
                p.disc(x - 4.5 + i * 3, 108 + j * 4, 0.8, TIN if (i + j) % 3 else COPPER)
    p.box(433, 2, 610, 96, "black")
    p.honey(436, 6, 520, 90, 11, 2.7, "void")
    p.box(548, 58, 604, 66, "white")
    for x in (149, 189):
        p.box(x, 71, x + 37, 78, "white")
        p.print_lines(x + 2, 72, x + 35, 77, 1)
    p.box(80, 40, 114, 96, tone(DEEP, -22), 1)
    p.box(84, 50, 90, 84, "white")
    p.box(44, 24, 62, 90, "black", 1)
    pads(p, 3, 60, 116, 6, 272, 66)
    pads(p, 4, 20, 388, 8, 430, 98)
    return p


def cage(k):
    """Cover over the fanout cards: twelve fields of square holes in two halves, a bead before them, rows of small holes behind."""
    w, h = CAGE
    p = Pic(w, h, k, ((186, 182, 174), 0.4, 0.35))
    for a, b in ((4, 86), (90, w - 3)):
        p.line([(a, 34), (b, 34)], "steel2", 1.4)
        p.line([(a, 35.6), (b, 35.6)], "bright", 0.8)
    for x in [22, 63] + [105 + i * 41.4 for i in range(10)]:
        p.grid(x - 14, 40, x + 14, 78, 5.2, 5.6, 4, 4.4)
        for z, r, c in ((90, 1.6, "green"), (102, 2.6, "dark"), (178, 2.6, "dark"), (188, 1.4, "green")):
            p.disc(x + 14, z, r, c)
        p.box(x + 10, 8, x + 14, 24, "steel2", 2, "bright")
    for x, z in ((84, 60), (84, 120), (84, 176)):
        p.disc(x, z, 2.2, "zinc")
    return p


def ifb(k):
    p = Pic(*IFB, k, ((142, 160, 164), 0.42, 0.35))
    p.box(104, 96, 128, 156, "yellow")
    p.warn(116, 106, 17)
    p.line([(108, 146), (120, 138), (112, 128)], "ink", 2.4)
    p.line([(109, 124), (124, 122)], "ink", 2)
    return p


def dimm(k):
    """Side of a memory module: black heat spreader with ribs, label, gold contacts below. Only the top edge is in a photograph."""
    w, h = DIMM
    p = Pic(w, h, k, DEEP)
    p.box(4, 9, w - 4, h, ((36, 36, 39), 0.45, 0.2), 2)
    for i in range(9):
        p.box(10 + i * 20.4, h - 24, 24 + i * 20.4, h - 6, ((24, 24, 27), 0.5, 0.2), 1.5)
    p.box(62, 28, 140, 60, "white", 1)
    p.bars(68, 32, 134, 42, 8)
    p.print_lines(68, 45, 134, 58, 3, "ink")
    p.box(12, 14, 52, 70, ((44, 44, 48), 0.42, 0.25), 3)
    p.box(148, 14, 188, 70, ((44, 44, 48), 0.42, 0.25), 3)
    for i in range(int((w - 16) / 1.7)):
        if abs(i - 62) > 1:
            p.box(8 + i * 1.7, 0, 9.1 + i * 1.7, 6.5, "gold")
    return p


def dimm_top(k):
    p = Pic(*TOP, k, ((30, 30, 32), 0.65, 0.1))
    p.box(14, 3.4, 186, 5.6, ((66, 66, 70), 0.4, 0.3))
    p.box(20, 1.5, 46, 7.5, "white")
    p.box(150, 2, 162, 7, "white")
    return p


def pol(k):
    w, h = POL
    p = pcb(w, h, k, GREEN, 31, 12, 90)
    p.box(0, 0, w, 8, tone(GREEN, -20))
    for i in range(70):
        p.box(18 + i * 2.35, 0, 19.6 + i * 2.35, 6, "gold")
    p.box(4, 10, w - 4, 20, COPPER)
    p.grid(6, 11, w - 6, 19, 4, 4, 1.2, 1.2, tone(GREEN, -20))
    pads(p, 5, 26, 8, 22, w - 8, 90)
    return p


def pol_label(k):
    p = Pic(48, 10, k, "white")
    p.bars(3, 5, 45, 8.6, 5)
    p.print_lines(3, 1.4, 45, 4.4, 1, "ink")
    return p


def scm(k):
    """Processor module without its cap: olive laminate, small parts either side of the chip, two holes in opposite corners."""
    w, h = SCM
    g = ((66, 74, 32), 0.45, 0.0)
    p = Pic(w, h, k, g)
    p.box(0.4, 0.4, w - 0.4, h - 0.4, g, 0, ((40, 150, 96), 0.4, 0), 0.6)
    p.box(19, 18, 49, 50, "black2", 3)
    for z in (22, 27, 38, 43):
        for x in (13, 53):
            p.box(x, z, x + 2.6, z + 1.6, COPPER)
    for x in (30, 35):
        p.box(x, 54, x + 4, 57, "grey", 1.2, "pale", 0.4)
    p.box(33, 9, 36, 10.4, "pale")
    for x, z in ((4, 4), (64, 64)):
        p.disc(x, z, 2, "white")
        p.disc(x, z, 1.2, "void")
    return p


def cap(k):
    w, h = CAP
    c = ((206, 188, 168), 0.5, 0.15)
    p = Pic(w, h, k, c)
    p.line([(13, 57), (53, 57)], "ink", 0.6)
    p.line([(13, 11), (53, 11)], "ink", 0.6)
    p.line([(8, 30), (8, 36)], "ink", 0.6)
    p.line([(58, 30), (58, 36)], "ink", 0.6)
    p.bars(44, 58.5, 56, 62, 6)
    p.bars(44, 5, 56, 9, 9)
    p.print_lines(13, 4.6, 40, 9.4, 2, "ink", 7, 0.6)
    p.print_lines(26, 59, 36, 61.6, 1, "ink", 3, 0.6)
    return p


def fanout(k):
    p = pcb(*FAN, k, GREEN, 44, 16, 110, ((66, 42, 116, 92),))
    p.box(64, 40, 118, 94, GREEN, 0, "white", 0.4)
    pads(p, 6, 34, 34, 6, 150, 124)
    p.box(120, 8, 156, 15, "white")
    p.bars(122, 10, 154, 14, 12)
    return p


def fsp(k):
    p = pcb(*FAN, k, GREEN, 45, 16, 120)
    p.box(58, 50, 94, 86, GREEN, 0, "white", 0.4)
    pads(p, 7, 40, 40, 6, 158, 124)
    p.box(44, 112, 80, 119, "white")
    p.bars(46, 114, 78, 118, 15)
    return p


def ficon(k):
    """Board of the FICON Express16S+, front at the left: its ground fields, pads and the white frame of the controller."""
    w, h = FICON
    p = pcb(w, h, k, ((14, 112, 73), 0.68, 0.0), 53, 18, 200)
    for x in range(20):
        for z in range(9):
            if (x * 7 + z * 5) % 11 < 4:
                p.disc(118 + x * 4, 10 + z * 14, 2.6, ((24, 130, 88), 0.68, 0))
    p.box(68, 42, 116, 90, ((14, 112, 73), 0.68, 0.0), 0, "white", 0.5)
    for x, z in ((26, 126), (26, 12)):
        p.disc(x, z, 7.4, COPPER)
        p.disc(x, z, 5.6, "bright")
    p.box(112, 2, 140, 8, "white")
    p.bars(114, 3.4, 138, 7, 21)
    pads(p, 8, 46, 54, 6, 176, 136)
    for i in range(11):
        p.box(156, 46 + i * 4, 164, 48 + i * 4, TIN)
    return p


def crypto(k):
    """Carrier board of the Crypto Express: an L along the lower and the rear edge, black sheet behind the rest."""
    w, h = CRYPTO
    g = ((10, 118, 73), 0.68, 0.0)
    p = pcb(w, h, k, g, 71, 14, 190)
    p.box(0, 64, 356, h, ((22, 22, 25), 0.6, 0.1))
    for x, z in ((382, 133), (382, 29), (181, 50), (26, 17)):
        p.disc(x, z, 7, COPPER)
        p.disc(x, z, 5.2, "bright")
    p.box(80, 11, 120, 17, "white")
    p.bars(82, 12.4, 118, 16, 23)
    pads(p, 9, 60, 40, 8, 376, 48)
    for j in range(2):
        for i in range(12):
            p.box(218 + i * 1.8, 24 + j * 8, 219 + i * 1.8, 29 + j * 8, TIN)
    return p


def battery(k):
    """Print on the white pouch cell of the crypto adapter."""
    p = Pic(28, 56, k, "white")
    p.print_lines(5, 10, 23, 40, 8, "ink", 4, 0.6)
    p.disc(14, 46, 3, "white", "ink", 0.6)
    return p


def strip(k):
    """Rail behind the memory: a tag at every slot."""
    w, h = STRIP
    p = Pic(w, h, k, ((178, 186, 190), 0.42, 0.3))
    for i in range(44):
        x = 5 + i * 14.4
        p.box(x, 3, x + (12 if i % 6 in (0, 1) else 5), 11, "white" if i % 6 in (0, 1) else "ink", 0.6)
    return p


def chip(k):
    p = Pic(20, 20, k, ((32, 32, 35), 0.45, 0.0))
    p.print_lines(4, 5, 16, 15, 3, "grey", 5, 0.8)
    p.disc(3, 17, 0.9, "grey")
    return p


def sfp(k):
    p = Pic(46, 16, k, TIN)
    for i in range(5):
        for z in (4.5, 11.5):
            p.disc(10 + i * 7 + (z > 8) * 3, z, 1.1, "dark")
    p.line([(4, 8), (42, 8)], "steel2", 0.4)
    return p


def pictures():
    return {
        "board": board(2.8), "cage": cage(2.2), "ifb": ifb(1.6), "dimm": dimm(3.0), "dimm_top": dimm_top(3.0), "pol": pol(3.0), "pol_label": pol_label(5.0), "scm": scm(5.0),
        "cap": cap(5.0), "fanout": fanout(3.2), "fsp": fsp(3.2), "ficon": ficon(2.8), "crypto": crypto(2.8), "cell": battery(5.0), "strip": strip(2.4), "chip": chip(6.0), "sfp": sfp(5.0),
    }  # fmt: skip
