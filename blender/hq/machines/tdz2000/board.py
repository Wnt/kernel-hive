"""Main board of the TDZ 2000 and what plugs straight into it: two Pentium II cartridges with gold-coloured heat sinks, and memory.
Places from layout.py; the board's own frame has a towards the front, h up, and parts towards the open left side."""

from machines.gateway import boards as gateway_boards
from machines.tdz2000 import layout as lay
from machines.tdz2000 import rear
from machines.dc5800.units import bx, pic
from machines.dl380g9.kit import rect

BOARD = lay.FRAME
UPWARD = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # a towards the rear, h out of the board, upper side up


def Kit(arts, at=(0, 0, 0), rows=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    return gateway_boards.Kit({"gwin": arts["xt"]}, (at, rows))


def top(k, name, a, h, z, w, t):
    k.at(a, h, 0).label(name, w, t, z=z)


def packs(k):
    for a, h, w, t, z, name, legs in lay.CHIPS:
        k.at(a, h, 0).box(w, t, z, "chip", z=0.3, top=f"{name}{round(w)}{round(t)}", taper=0.3)
        if legs:
            for q, e in ((-1, w), (1, w)):
                for x in (-1, 0, 1):  # a few feet in relief over the printed ones
                    k.at(a + x * e / 3, h + q * (t / 2 + 0.7), 0).box(0.5, 1.4, 1.1, "tin", z=0.05)
    for a, h in lay.SMALL:
        k.at(a, h, 0).box(10, 4.0, 1.5, "chip", z=0.1, top="soic")
    for a, h in lay.TANTS:
        k.at(a, h, 0).box(6.0, 3.6, 2.6, "tant", z=0.05, taper=0.2)
    for i, (a, h) in enumerate(lay.CANS):
        k.at(a, h, 0).can(9.0, 14.0 if i % 3 else 18.0, "sblack")
    for a, h in lay.SWITCHES:
        k.at(a, h, 0).box(7.2, 6.4, 3.4, "white", z=0.1)
        for i in range(4):
            k.at(a + (i - 1.5) * 1.6, h, 3.5).box(0.8, 2.0, 0.5, "slot")
    a, h = lay.BATTERY
    k.at(a, h, 0).tube([(11.6, 0.1), (11.6, 2.4), (10.2, 2.4)], "sblack", "z", 24)
    k.tube([(10.0, 2.4), (10.0, 5.2), (9.4, 5.4)], "tin", "z", 24)
    for a, h in lay.SCREWS:
        k.at(a, h, 0).screw(3.2, 0.1, 2.0)


def boxed(k, a, h, w, t, col):
    """Pin header in its frame."""
    n = 0.9
    for q in (-1, 1):
        k.at(a, h + q * (t / 2 - n / 2), 0).box(w, n, 8.6, col, z=0.1)
        k.at(a + q * (w / 2 - n / 2), h, 0).box(n, t - 2 * n, 8.6, col, z=0.1)
    k.at(a, h, 0).box(w - 2, t - 2, 1.4, col, z=0.1)
    long, m = max(w, t), round(max(w, t) / 2.54) - 2
    for i in range(m):
        for q in (-1.27, 1.27):
            e = (i - (m - 1) / 2) * 2.54
            k.at(*((a + e, h + q) if long == w else (a + q, h + e)), 1.5).box(0.62, 0.62, 5.2, "gilt")


def sockets(k):
    a0, a1 = lay.PCI_A
    for h in lay.PCI_H:
        bx(k, a0, a1, h - 4.3, h + 4.3, 0.1, 11.2, "ivory")
        top(k, "pci", (a0 + a1) / 2, h, 11.24, a1 - a0, 8.4)
    a0, a1 = lay.AGP_A
    bx(k, a0, a1, lay.AGP_H - 4, lay.AGP_H + 4, 0.1, 11.2, "agp")
    top(k, "agp", (a0 + a1) / 2, lay.AGP_H, 11.24, a1 - a0, 8.0)
    a0, a1 = lay.ISA_A
    bx(k, a0, a1, lay.ISA_H - 4.6, lay.ISA_H + 4.6, 0.1, 11.2, "slot")
    top(k, "isa", (a0 + a1) / 2, lay.ISA_H, 11.24, a1 - a0, 9.2)
    a0, a1 = lay.DIMM_A
    for h in lay.DIMM_H:
        bx(k, a0, a1, h - 3.3, h + 3.3, 0.1, 9.4, "slot")
        top(k, "dimmslot", (a0 + a1) / 2, h, 9.44, a1 - a0, 6.4)
        for x, s in ((a0, -1), (a1, 1)):
            bx(k, min(x, x + s * 5), max(x, x + s * 5), h - 3.2, h + 3.2, 0.1, 17.0, "white")
    a0, a1 = lay.CPU_A
    for h in lay.CPU_H:
        bx(k, a0, a1, h - 5, h + 5, 0.1, 12.6, "slot")
        top(k, "slot1", (a0 + a1) / 2, h, 12.64, a1 - a0, 9.8)
        for x, s in ((a0, -1), (a1, 1)):  # posts that guide the cartridge
            bx(k, min(x + s, x + s * 9), max(x + s, x + s * 9), h - 11, h + 7, 0.1, 5.0, "slot")
            for q in (-1, 1):
                y = h - 2 + q * 8.0
                bx(k, min(x + s * 3, x + s * 7), max(x + s * 3, x + s * 7), y - 1.1, y + 1.1, 5.0, 56.0, "slot")
            bx(k, min(x + s * 6.2, x + s * 7.4), max(x + s * 6.2, x + s * 7.4), h - 9, h + 5, 5.0, 56.0, "slot")
    for q in lay.HEADERS:
        boxed(k, *q)
    for a, h, w, t in lay.POWER:
        k.at(a, h, 0).box(w, t, 11.0, "nylon", z=0.1)
        for i in range(round(t / 4.3)):
            for q in (-2.3, 2.3):
                k.at(a + q, h + (i - (round(t / 4.3) - 1) / 2) * 4.2, 11.1).box(2.9, 2.9, 0.06, "ivoryd")
    for a, h in lay.FAN_PINS:
        k.at(a, h, 0).box(5.0, 10.4, 7.6, "nylon", z=0.1)


def backs(k):
    """Bodies of the sockets behind the white port plate; their faces belong to the rear of the closed model."""
    deep = lay.BY - rear.IO_Y
    for a, h, w, t, z, col in (
        (6.0, 360.0, 14, 13.6, 13.6, "sblack"), (6.0, 326.0, 12, 32, 13.0, "sblack"), (6.0, 287.7, 14, 16, 14.0, "tin"), (6.0, 271.0, 14, 13, 14, "tin"), (6.0, 243.7, 13, 36, 13.0, "sblack"),
    ):  # fmt: skip
        k.at(a + deep, h, 0).box(w, t, z, col, z=0.1)
    for h, t in ((360.0, 13.6), (325.6, 54), (278.4, 31), (241.3, 40)):
        k.at(5.0 + deep, h, 0).box(10, t, 11.0, "sblack", z=20.0, floor=True)
        k.at(8.0 + deep, h, 0).box(2.0, t - 3, 20.0, "ivory", z=0.1)


def mainboard(m, arts):
    k = Kit(arts, *BOARD)
    a0, h0, a1, h1 = lay.SIZE
    gateway_boards.sheet(k, "board", rect(a0, a1, h0, h1), lay.SIZE, "pcbe")
    packs(k)
    sockets(k)
    backs(k)
    return [k.make("bits_board", m["inside"])]


def processor(m, arts, i):
    """Slot 1 cartridge lying flat, its heat sink of gold-coloured fins on the upper side."""
    y = lay.BY - sum(lay.CPU_A) / 2
    k = Kit(arts, (lay.BX - 5.4, y, lay.CPU_H[i]), UPWARD)
    bx(k, -62, 62, 0, 56, -0.8, 0.8, "pcbg")
    for q in range(48):
        for z in (0.82, -0.88):
            k.at(-59.9 + 2.55 * q, 4.0, z).box(1.8, 7.5, 0.06, "gilt")
    bx(k, -66, 66, 9.0, 62, -12.0, -0.9, "sblack")
    bx(k, -58, 58, 14, 58, -12.6, -12.0, "slot")
    pic(k, "cpu", (0, 62.06, -6.4), (-1, 0, 0), (0, 0, 1), 130, 10.4)
    bx(k, -66, 66, 9.0, 61, 1.0, 3.4, "goldfind")
    blocks = ((-64, 6), (-26, 11), (37, 6))  # three fields of fins with gaps between
    for a0, n in blocks:
        bx(k, a0 - 1.0, a0 + 5.3 * n - 2.8, 9.6, 60.6, 3.4, 5.4, "goldfin")
        for j in range(n):
            for r in range(5):
                k.at(a0 + 0.9 + 5.3 * j, 14.6 + 10.2 * r, 5.4).box(1.7, 7.6, 25.0, "goldfin", taper=0.1)
    return [k.make("bits_cpu", m["inside"])]


def memory(m, arts, i):
    """One memory module, flat, its chips on both sides."""
    y = lay.BY - sum(lay.DIMM_A) / 2
    k = Kit(arts, (lay.BX - 2.6, y, lay.DIMM_H[lay.FITTED[i]]), UPWARD)
    w, h = 133.35 / 2, 34.0
    for a, name, s in ((0.6, "dimm", 1), (-0.6, "dimm_b", -1)):
        k.at().quad([(-w * s, 0, a), (w * s, 0, a), (w * s, h, a), (-w * s, h, a)], name)
        for q in range(8):
            k.at((q - 3.5) * 15.4, 19, 0.6 if s > 0 else -1.75).box(10.2, 21, 1.15, "chip", floor=True)
    for p in (-w, w):
        k.at(p, h / 2, -0.6).box(0.05, h, 1.2, "pcbe")
    k.at(0, h, -0.6).box(2 * w, 0.05, 1.2, "pcbe")
    return [k.make("bits_ram", m["inside"])]
