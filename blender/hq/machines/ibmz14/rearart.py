"""Printed matter at the rear of frame A of the IBM z14, drawn after IBM's line drawing; the colours after the sister machine."""

from machines.ibmz14 import layout as lay
from machines.ibmz14.pic import Pic

LAMPS = (
    (226, 14),
    (237, 14),
    (248, 14),
)  # power, logic power, blower: in one half of the drawer, x from its left, below the top of the supply


def cooling(k):
    """One processor drawer from behind: memory behind a grille above, the two power supplies below, each with two blowers."""
    w, h = lay.CPCR
    p = Pic(w, h, k, "dark")
    for x0 in (4, 267):
        p.box(x0, 92, x0 + 248, h - 4, "bright", 1)
        for j in range(5):
            p.box(x0 + 4, 97 + j * 15.4, x0 + 244, 108 + j * 15.4, "steel")
            p.box(x0 + 4, 108 + j * 15.4, x0 + 244, 111.4 + j * 15.4, "void")
        for i in range(9):
            p.box(x0 + 3 + i * 29.6, 94, x0 + 5 + i * 29.6, h - 6, "ink")
        p.box(x0, 74, x0 + 248, 91, "black2")
        for x in (24, 92, 138, 200):
            p.box(x0 + x, 76, x0 + x + 34, 90, "blue", 2)
        p.box(x0, 4, x0 + 248, 72, "steel", 1, "steel2")
        p.box(x0 + 3, 8, x0 + 54, 68, "black", 1)
        p.text("J01 and J02", x0 + 28, 60, 4.6)
        p.box(x0 + 13, 12, x0 + 43, 46, "ink", 2, "grey")
        p.box(x0 + 15, 38, x0 + 41, 44, "red" if x0 < 100 else "white", 1)
        p.box(x0 + 58, 6, x0 + 188, 70, "black")
        p.honey(x0 + 58, 6, x0 + 188, 70, 4.6, 1.9)
        for x in (90, 156):
            p.disc(x0 + x, 38, 6, "black2")
        p.box(x0 + 192, 6, x0 + 246, 70, "steel", 1)
        for x, z in LAMPS:
            p.box(x0 + x - 30 + 1, 72 - z - 4, x0 + x - 30 + 10, 72 - z + 4, "black", 0.6)
        p.text("DCA  Logic  Blwr", x0 + 211, 47, 3.2, "ink")
        p.text("PWR  PWR  Good", x0 + 211, 42.5, 3.2, "ink")
        p.text("J03", x0 + 200, 20, 4.6, "ink")
        p.box(x0 + 208, 10, x0 + 226, 34, "white", 2)
        p.box(x0 + 212, 14, x0 + 222, 28, "ink", 1)
        p.screw(x0 + 238, 12, 3)
    for z in (30, 90, 150):
        p.screw(259, z, 4)
    return p


def steel(k):
    """The plate beside the drawers: brackets of the cooling line, one socket, two power regulators."""
    w, h = lay.STEEL[:2]
    p = Pic(w, h, k, "steel")
    base = lay.STEEL[3]
    for z in (1292, 1116, 943, 768):
        z -= base
        p.box(8, z - 17, 114, z + 17, "steel2", 2, "bright")
        for x in (18, 34, 88, 104):
            p.box(x - 7, z - 7, x + 7, z + 7, "bright", 1)
        p.disc(62, z, 5.5, "dark", "bright", 1)
        for x in (16, 106):
            p.disc(x, z + 28, 6, "blue")
            p.disc(x, z + 28, 2.4, "blue2")
    z = 1184 - base
    p.box(16, z - 22, 116, z + 22, "steel2", 3, "bright")
    p.box(30, z - 20, 100, z + 22, "black2", 4)
    p.text("J01", 64, z + 34, 6, "ink")
    z0, z1 = 966 - base, 1096 - base
    p.box(12, z0, 114, z1, "dark", 1, "bright", 1.6)
    for x in (18, 66):
        p.box(x, z0 + 5, x + 42, z1 - 5, "steel2", 1)
        p.honey(x + 1, z0 + 10, x + 41, z1 - 10, 4.6, 1.8)
        p.box(x + 5, z1 - 62, x + 22, z1 - 10, "blue", 2)
        p.box(x + 4, z0 + 9, x + 22, z0 + 46, "blue", 2)
        p.box(x + 7, z0 + 26, x + 19, z0 + 40, "white", 1)
        p.disc(x + 32, z1 - 42, 4.4, "gold")
    for x, z in ((140, 60), (140, 240), (140, 420), (140, 596)):
        p.screw(x, z, 4.4)
    p.box(24, 612, 84, 650, "white")
    p.bars(28, 632, 80, 646, 8)
    p.print_lines(28, 616, 80, 630, 3)
    return p


def blower(k):
    """A radiator blower with its motor drive: outlet grille, blue handle, the drive's warning label."""
    w, h = lay.MDA
    p = Pic(w, h, k, "steel")
    p.box(8, 86, 116, h - 14, "black")
    p.grid(10, 88, 114, h - 16, 21, 14, 18, 10, "void", 0.5)
    p.box(126, 96, 134, h - 20, "arrow", 3)
    p.box(142, 62, 170, 92, "gold", 1)
    p.disc(156, 77, 10, "ink")
    for a in ((156, 84.5), (156, 69.5), (148.5, 77), (163.5, 77)):
        p.disc(*a, 3, "gold")
    p.box(176, 6, w - 6, h - 6, "pale", 2, "steel2", 1.4)
    p.box(200, 110, 262, 176, "yellow")
    p.warn(231, 150, 40)
    p.text("> 200 V", 231, 121, 9, "ink")
    p.box(192, 40, 276, 100, "white")
    p.bars(198, 84, 270, 95, 5)
    p.print_lines(197, 44, 271, 80, 6)
    p.text("J01", 200, h - 18, 7, "ink")
    p.text("J02", 260, h - 18, 7, "ink")
    p.box(20, 16, 120, 66, "steel2", 2)
    p.print_lines(28, 24, 112, 58, 4, "grey", 5)
    for x in (12, 168):
        for z in (10, h - 8):
            p.screw(x, z, 3.4)
    return p


def pictures(k):
    return {"cpc_rear": cooling(k), "steel_rear": steel(k * 0.75), "mda": blower(k * 0.75)}
