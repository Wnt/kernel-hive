"""Fronts of the drawers of the IBM z14, drawn after IBM's line drawings and coloured after the photograph of an open machine."""

from machines.ibmz14 import layout as lay
from machines.ibmz14.pic import Pic

K = 2.6  # pixels a millimetre


def battery():
    w, h = lay.BATTERY
    p = Pic(w, h, K, "steel")
    p.box(30, 3, 112, h - 3, "black", 2)
    p.text("BATTERY ENBLD", 66, 31, 3.4)
    p.text("(CB Must be on)", 66, 24, 2.6)
    p.disc(66, 62, 5, "dark", "grey")
    p.disc(56, 14, 1.8, ((60, 130, 70), 0.3, 0))
    p.box(114, 2, 158, h - 2, "black2")
    p.box(119, 4, 134, h - 4, "white")
    for z in (14, 30, 46, 62, 78):
        p.box(119, z - 5, 134, z + 1, "ink")
    p.box(138, 4, 156, h - 4, "white")
    p.warn(147, h - 18, 14)
    p.text(">200 V", 147, 30, 5.4, "ink", turn=90)
    p.box(162, 3, 268, h - 3, "black", 2)
    p.text("INTEGRAL   BATTERY", 192, h - 9, 3.4)
    p.ibm(231, h - 16, 11)
    p.text("J1", 174, 42, 9)
    p.box(186, 26, 212, 62, "dark", 2, "grey")
    p.box(230, 8, 264, 58, "yellow")
    p.warn(247, 41, 24)
    p.print_lines(233, 11, 261, 25, 3, "ink", 3)
    p.disc(282, 60, 4, "bright", "steel2")
    p.box(292, 50, 322, 76, "steel2", 2, "bright")
    p.box(310, 4, 348, h - 6, "arrow")
    for x in (321, 337):
        p.line([(x, 16), (x, 52)], "white", 3.4)
        p.poly([(x - 6, 50), (x + 6, 50), (x, 66)], "white")
    p.box(349, 4, 412, h - 6, "white")
    p.box(368, 48, 392, 72, "white", 0, "ink", 1)
    p.line([(366, 46), (394, 74)], "ink", 1.6)
    p.line([(394, 46), (366, 74)], "ink", 1.6)
    p.text("Pb", 380, 34, 8, "ink")
    p.print_lines(353, 7, 408, 25, 5, "grey", 5)
    p.disc(432, 58, 4.6, "red")
    p.disc(432, 58, 2.6, "steel")
    p.box(450, 10, 538, h - 12, "white")
    p.bars(456, h - 24, 532, h - 15, 4)
    p.print_lines(454, 14, 534, h - 27, 7, "grey", 6)
    for x in (16, 596):
        for z in (14, h - 14):
            p.screw(x, z, 3)
    return p


def bpr():
    w, h = lay.BPR
    p = Pic(w, h, K, "dark")
    p.box(10, 20, w - 8, h - 2, "black")
    p.box(0, 2, w, 20, "steel")
    p.box(20, 3, 88, 9, "white")
    p.bars(24, 4, 84, 8, 7)
    p.box(208, 22, 236, h - 4, "yellow")
    p.warn(222, 43, 16)
    p.text("IBF PWR", 222, 27, 4, "ink")
    p.box(209, 5, 237, 17, "white", 1, "ink")
    p.grid(210, 6, 236, 16, 5, 5, 3.4, 3.4, "ink")
    p.box(248, 24, 336, h - 6, "steel", 2, "bright")
    p.disc(316, 39, 4, "dark")
    p.box(300, 12, 326, 24, "steel2")
    for x in (355, 437):
        p.box(x - 7, 8, x + 7, 14, "dark", 3, "bright")
        p.disc(x, 11, 2.6, "bright")
    p.box(363, 5, 380, 22, "black2", 1, "grey")
    p.box(390, 6, 414, 18, "black", 2)
    p.text("LOCK", 402, 12, 3)
    p.text("UNLOCK    LOCK", 394, 33, 3.6)
    p.text("LATCH", 352, 33, 3.6)
    for x in (9, w - 12):
        p.screw(x, 11, 6)
    for x in (68, 198):
        p.disc(x, 22, 2.4, "bright")
    return p


def bpc():
    """The power controller and two distribution cards under the converters; their sockets as in IBM's drawing."""
    w, h = lay.BPC
    p = Pic(w, h, K, "dark")
    for j, z in enumerate((2, 26, 50)):
        p.box(0, z, w, z + 22, "steel" if j == 2 else "steel2")
        n = 10
        for i in range(n):
            x = 42 + i * 42.5
            if j == 2 and i in (0, 1):
                p.box(x - 14, z + 5, x + 14, z + 17, "bright", 3)
                p.box(x - 10, z + 7, x + 10, z + 15, "ink", 2)
                continue
            if j == 2 and i == 2:
                for dx in (-9, 3):
                    p.box(x + dx, z + 5, x + dx + 9, z + 16, "ink", 0.5, "white", 0.8)
                continue
            p.box(x - 15, z + 5, x + 15, z + 17, "ink", 0.6)
            p.grid(x - 14, z + 6, x + 14, z + 16, 4, 4, 1.6, 1.6, "grey")
        for x in (10, w - 10):
            p.screw(x, z + 11, 5)
        p.box(w - 30, z + 5, w - 22, z + 17, "green" if j == 1 else "white", 0.5)
    return p


def pcie():
    """A PCIe I/O drawer: two blowers above, the cable bar, sixteen cards in four domains, two switch cards, the drawer's own card."""
    w, h = lay.PCIE
    ox = lay.PCIE_X
    p = Pic(w, h, K, "dark")
    p.box(0, 0, w, h, "steel2")
    for x0, x1 in ((3, 302), (312, w - 3)):
        p.box(x0, h - 56, x1, h - 2, "steel", 2)
        p.box(x0 + 60, h - 40, x0 + 130, h - 14, "yellow")
        p.warn(x0 + 74, h - 27, 18)
        p.print_lines(x0 + 88, h - 36, x0 + 127, h - 18, 4, "ink", x0)
        p.box(x0 + 200, h - 38, x0 + 262, h - 14, "white")
        p.bars(x0 + 204, h - 23, x0 + 258, h - 17, 9 + x0)
        p.print_lines(x0 + 204, h - 36, x0 + 258, h - 26, 2)
    p.box(12, h - 82, w - 8, h - 60, "zinc")
    for i in range(21):
        p.disc(32 + i * 28.2, h - 71, 2.6, "dark")
    for x in (155, 462):
        p.screw(x, h - 71, 6)
    p.box(4, 14, w - 4, h - 84, "void")
    p.box(4, 2, w - 4, 16, "black2")
    for i, c in enumerate(lay.CARDS):
        x = c - ox
        if i in lay.FILLED:
            p.box(x, 34, x + 22, 194, "steel", 1, "steel2")
            for z in (112, 86):
                p.box(x + 5, z - 11, x + 17, z + 11, "ink", 1, "bright", 1)
                p.box(x + 7, z - 8, x + 15, z + 2, "black2")
            p.disc(x + 6, 132, 1.5, ((70, 200, 80), 0.3, 0))
            p.disc(x + 16, 132, 1.5, ((70, 200, 80), 0.3, 0))
            p.box(x + 4, 44, x + 18, 64, "white")
            p.print_lines(x + 5, 46, x + 17, 62, 4, "ink", i)
            p.box(x + 4, 146, x + 18, 184, "white")
            p.print_lines(x + 5, 150, x + 17, 180, 5, "ink", 40 + i)
        else:
            p.box(x, 34, x + 22, 194, "black", 1, "black2")
            p.grid(x + 3, 60, x + 19, 170, 5, 5, 3, 3)
        for z in (20, 196):
            p.box(x + 1, z, x + 21, z + 11, "blue", 1.5)
            p.box(x + 7, z + 3, x + 15, z + 8, "blue2", 1)
    for s in lay.SWITCHES:
        x = s - ox
        p.box(x, 20, x + 53, 205, "steel", 2, "steel2")
        p.box(x + 36, 98, x + 46, 134, "ink", 1, "bright", 1)
        p.box(x + 8, 22, x + 45, 76, "blue", 4)
        p.box(x + 14, 48, x + 39, 70, "steel2", 4)
        p.box(x + 6, 186, x + 48, 200, "blue", 2)
        p.disc(x + 26, 170, 1.8, ((70, 200, 80), 0.3, 0))
        p.disc(x + 34, 170, 1.8, ((70, 200, 80), 0.3, 0))
        p.box(x + 8, 92, x + 30, 150, "white")
        p.print_lines(x + 10, 96, x + 28, 146, 8, "grey", s)
    x = lay.FSP - ox
    p.box(x, 20, x + 28, 205, "steel", 2)
    p.box(x + 5, 98, x + 19, 128, "ink", 1, "bright", 1)
    p.box(x + 5, 176, x + 23, 202, "blue", 3)
    p.box(x + 5, 22, x + 23, 56, "blue", 3)
    return p


def sch():
    """The hub that the cables of the drawers meet in: black, with the table of its sockets in white."""
    w, h = lay.SCH
    p = Pic(w, h, K, "black")
    for x0 in (0, 312):
        p.box(x0 + 2, 1, x0 + 302, h - 1, "black", 1, "black2")
        for x in (x0 + 14, x0 + 290):
            p.disc(x, 16, 6, "blue")
            p.disc(x, 16, 2.6, "blue2")
        p.box(x0 + 40, 8, x0 + 49, h - 8, "red" if x0 else "white", 1)
        p.text("J01", x0 + 60, 21, 5)
        p.text("DRAWER", x0 + 92, h - 10, 4.4)
        for i, s in enumerate(("A27A", "A23A", "A19A", "A15A")):
            z = h - 13 - i * 8.2
            p.box(x0 + 108, z, x0 + 132, z + 7.4, "black", 0, "white", 0.6)
            p.text(s, x0 + 120, z + 3.7, 4.2)
        for a, n, first in ((158, 12, 1), (246, 4, 13)):
            p.text("LG", x0 + a - 6, h - 11, 4)
            for i in range(n):
                x = x0 + a + i * 6.6
                p.box(x, h - 24, x + 6.2, h - 6, "black", 0, "white", 0.5)
                p.text(f"{first + i:02d}", x + 3.1, h - 11, 3)
        p.box(x0 + 268 + 12, 8, x0 + 278 + 6, h - 8, "red", 1)
    return p


def se():
    """Two flat Support Element servers, black with a honeycomb front; ellipses and grey field as in IBM's drawing."""
    w, h = lay.SE
    p = Pic(w, h, K, "black")
    for z in (1, 45):
        p.box(0, z, w, z + 41, "black", 1, "black2")
        p.honey(48, z + 6, 430, z + 35, 5, 1.9)
        p.box(52, z + 27, 92, z + 36, "black")
        p.text("IBM", 66, z + 31.5, 5.4, "pale")
        p.box(436, z + 4, 514, z + 37, "black2", 1)
        p.line([(438, z + 34), (512, z + 34)], "red", 1.3)
        for x in (446, 456, 466):
            p.disc(x, z + 24, 2.2, "dark", "grey", 0.5)
        for x in (478, 492):
            p.box(x, z + 8, x + 11, z + 13, "ink", 0, "grey", 0.6)
        p.disc(504, z + 24, 3.6, "dark", "grey", 0.7)
        p.box(536, z, w, z + 41, "steel", 1)
        p.disc(560, z + 20, 4.4, "dark")
        p.disc(584, z + 10, 3, "dark")
        p.disc(584, z + 32, 3, "dark")
        for x in (12, 26):
            p.disc(x, z + 20, 4, "grey")
    return p


def cpc():
    """A processor drawer, front: two service cards, ten slots for PCIe fanouts, four wide cards, sockets of the cables between drawers."""
    w, h = lay.CPC
    o = lay.CPC_X
    p = Pic(w, h, K, "steel2")
    p.box(0, 0, w, h, "dark")
    p.box(0, 0, 506, 36, "steel2")
    for j, x in enumerate((49 - o, 91 - o)):
        p.box(x, 37, x + 37, 170, "steel", 1, "steel2")
        p.grid(x + 1, 126, x + 36, 168, 6.6, 6.4, 5, 4.8)
        p.grid(x + 1, 38, x + 36, 80, 6.6, 6.4, 5, 4.8)
        for z in (95, 110):
            p.box(x + 11, z, x + 25, z + 13, "ink", 1, "bright", 1)
        p.box(x + 28, 40, x + 35, 166, "blue", 2)
    for i, f in enumerate(lay.FANOUT):
        x = f - o
        p.box(x, 37, x + 36, 170, "steel2", 1)
        p.grid(x + 1, 38, x + 29, 169, 5, 5, 3.9, 3.9)
        p.box(x + 29, 40, x + 36, 167, "blue", 2)
        p.box(x + 4, 144, x + 34, 158, "blue", 3)
        if i < 8:
            p.box(x + 10, 101, x + 27, 136, "bright", 1)
            p.box(x + 13, 105, x + 18, 132, "ink")
            p.box(x + 21, 105, x + 24, 132, "ink")
            p.box(x + 9, 137, x + 28, 143, "green" if i in (2, 3, 6) else "black2", 1)
    p.box(506, 0, w, h, "zinc")
    for x in (607 - o, 641 - o):
        p.box(x - 10, 153, x + 10, 170, "dark", 1)
        p.disc(x, 161, 8.4, "black2", "grey", 1.4)
    for f in lay.WIDE:
        x = f - o
        p.box(x, 10, x + 35, 138, "steel", 1, "steel2")
        p.grid(x + 10, 120, x + 32, 136, 4, 4, 2.6, 2.6)
        p.grid(x + 25, 12, x + 34, 108, 3.6, 3.6, 2.4, 2.4)
        for z in (92, 74, 34, 16):
            p.box(x + 15, z, x + 23, z + 17, "ink", 1, "bright", 0.8)
        p.box(x + 2, 14, x + 9, 134, "blue", 2)
    for i, s in enumerate(lay.SMP):
        x = s - o
        p.box(x, 5, x + 79, 33, "black", 1, "grey")
        p.text(f"SMP-J0{i + 1}", x + 39, 28, 4)
        for d in (16, 40, 64):
            p.box(x + d - 9, 8, x + d + 9, 22, "ink", 1, "bright", 0.8)
    for x in (40, 126, 210, 296, 380, 466):
        p.screw(x, 33, 3)
    p.box(20, 8, 118, 26, "white")
    p.bars(24, 17, 114, 24, 3)
    p.print_lines(24, 9, 114, 15, 1)
    return p


def pump(n):
    """Front of a radiator pump: perforated steel, two openings for the couplings and the column of signal sockets."""
    w, h = lay.RPU
    p = Pic(w, h, 2.0, "steel")
    p.box(0, 0, 32, h, "steel2")
    p.grid(36, 380, w - 4, h - 8, 17, 15, 13.5, 11, "void", 1.5)
    p.honey(36, 210, w - 4, 372, 5, 1.6)
    p.grid(36, 128, w - 4, 204, 17, 15, 13.5, 11, "void", 1.5)
    p.box(36, 8, w - 4, 122, "steel")
    p.disc(70, 60, 30, "void")
    p.disc(104, 470, 34, "void")
    for z in (350, 306, 284, 238):
        p.box(8, z, 26, z + 14, "white", 1)
        p.box(11, z + 3, 23, z + 11, "ink", 1)
    p.box(8, 372, 26, 382, "green", 1)
    p.text(f"RPU {n}", 118, 114, 7, "ink")
    p.box(76, 84, 100, 108, "yellow")
    p.warn(88, 96, 18)
    for x in (42, w - 10):
        p.screw(x, 14, 4, "blue")
    return p


def empty_pump():
    w, h = lay.BLANK[1], lay.RPU[1]
    p = Pic(w, h, 1.6, "steel")
    p.grid(6, 120, w - 34, h - 8, 17, 15, 13.5, 11, "void", 1.5)
    p.box(w - 30, 0, w, h, "steel2")
    p.screw(16, 14, 4, "blue")
    p.screw(w - 40, 14, 4, "blue")
    return p
