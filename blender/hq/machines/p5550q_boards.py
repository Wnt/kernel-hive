"""Boards inside the p5 550Q: system board, processor card with its cover, its filler, graphics card, disk backplane. Places come from
p5550q_layout.py; sources and estimates: p5550q.sources.md, "Inside"."""

from machines import es40_boards as eb
from machines import ibm5160_boards as ibm
from machines import p5550q_layout as lay
from machines.p5550q_kit import REAR
from machines.p5550q_rear import CARD, DVI_X, HMC, NET, SERIAL, SPCN, USB, VGA_X

SIDE = ((0, -1, 0), (0, 0, 1), (-1, 0, 0))  # system board: a to the front, h up, parts to the left
UP = (
    (0, -1, 0),
    (1, 0, 0),
    (0, 0, 1),
)  # processor card: a to the front, h from the cover to the system board, parts up
DOWN = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # PCI card: a away from its bracket, h to the left, so its parts look down


def frame(arts, origin, axes):
    """Kit whose own a, h and height point along `axes` (rows) from `origin`."""
    cols = tuple(zip(*axes, strict=True))
    return eb.kit(arts, origin, cols)


def world(arts):
    return eb.kit(arts)


def slab(k, x0, x1, y0, y1, z0, z1, col, taper=0.0):
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, taper=taper, floor=True)


def heat(k, a0, a1, h0, h1, z0, z1, n, col="alu", foot=None):
    """Extruded heat sink: a foot and upright fins along a."""
    k.at((a0 + a1) / 2, (h0 + h1) / 2, z0).box(a1 - a0, h1 - h0, 3.0, foot or col)
    for i in range(n):
        h = h0 + 0.6 + (h1 - h0 - 1.2) * i / (n - 1)
        k.at((a0 + a1) / 2, h, z0 + 3.0).box(a1 - a0, 0.9, z1 - z0 - 3.0, col)


def system_board(m, arts):
    b = lay.boards()["p5sys"]
    k = frame(arts, (lay.BOARD_X, lay.BOARD_Y, lay.BOARD_Z), SIDE)
    ibm.sheet(k, b, b.outline)
    eb.small(k, b)
    for y in (786, 842, 898, 966, 1029):  # PCI-X slots; the card's board lies level with the slot's middle
        a, _ = b.mm(lay.SLOT[0], y)
        h = lay.PCB[(786, 842, 898, 966, 1029).index(y)] + 0.8 - lay.BOARD_Z
        for s in (-1, 1):  # two walls, so that the contacts of a card stand between them
            k.at(a, h + s * 2.9).box(lay.SLOT[1], 3.2, 11.0, "pci")
        k.at(a, h).box(lay.SLOT[1], 2.6, 3.0, "void")
        for e in (-1, 1):
            k.at(a + e * (lay.SLOT[1] / 2 - 1.2), h).box(2.4, 2.6, 11.0, "pci")
    for x0, y0, x1, y1 in lay.SINKS:
        (a0, h1), (a1, h0) = b.mm(x0, y0), b.mm(x1, y1)
        k.at((a0 + a1) / 2, (h0 + h1) / 2).box(a1 - a0 - 3, h1 - h0 - 3, 2.4, "bgabody")
        heat(k, a0, a1, h0, h1, 2.4, 14.0, 9, "aludark")
    for y in lay.CARD_PLUGS:  # sockets of the processor cards, with a guide at each end
        a, h = b.mm(315, y)
        k.at(a, h - 3).box(134, 15, 9.0, "black", taper=0.3)
        for i in range(24):
            k.at(a - 61 + 5.3 * i, h - 3, 9.0).box(2.2, 9.0, 0.5, "gold")
        for x in (147, 488):
            k.at(b.mm(x, y)[0], h).box(8, 17, 11, "ivory", taper=0.4)
    for y in lay.CARD_BOXES:
        a, h = b.mm(615, y)
        k.at(a, h).box(149, 23, 7.0, "socket", taper=0.4)
        k.at(a, h, 7.02).box(141, 9, 0.05, "void")
    for y in lay.SUPPLY_PLUGS:  # sockets of the two supplies
        a, h = b.mm(592, y)
        k.at(a, h).box(92, 16, 26.0, "black", taper=0.3)
        for i in range(13):
            k.at(a - 36 + 6 * i, h + 2, 26.0).box(2.0, 7, 0.6, "gold")
    for y0, y1 in ((565, 732), (850, 1017)):  # sockets of the disk backplanes near the front edge
        (a, h1), (_, h0) = b.mm(1045, y0), b.mm(1045, y1)
        k.at(a, (h0 + h1) / 2).box(9, h1 - h0, 9, "ivory", taper=0.4)
    for y0, y1 in ((200, 345), (728, 928)):  # edge plugs towards the front
        (a, h1), (_, h0) = b.mm(1120, y0), b.mm(1120, y1)
        k.at(a, (h0 + h1) / 2).box(12, h1 - h0, 7, "black", taper=0.4)
    a, h = b.mm(985, 222)  # battery under its cover
    k.at(a, h).tube(
        [(12.2, 0), (12.2, 3.6), (10.6, 3.8, "tin"), (10.6, 5.6, "tin"), (9.8, 6.0, "tin")], "ivory", "z", 18
    )
    a, h = b.mm(1035, 160)
    k.at(a, h).box(24, 11, 6, "ibmblue", taper=0.4)
    for a, h, _r in b.holes:
        k.at(a, h).screw(3.4, 0.05, 1.8)
    # housings of the ports that show at the rear
    for (x, z), w, hh, deep in [
        *((p, 13, 31, 13) for p in SERIAL + SPCN),
        *((p, 15, 14, 18) for p in HMC + NET),
        *((p, 6, 15, 12) for p in USB),
    ]:
        k.at(REAR - deep - lay.BOARD_Y + 0, 0, 0)
        out = lay.BOARD_X - x
        k.at(deep / 2 - 3.6, z - lay.BOARD_Z, out - w / 2 if out - w / 2 > 0 else 0.1).box(
            deep, hh, w if out > w / 2 else out + w / 2, "steel", floor=True
        )
    return [k.make("bits_board", m["inside"])]


def card_cover(k, z, label):
    """Zinc plate across a processor card's outer edge with its two blue latches."""
    y0, y1 = lay.COVER_Y
    x, z0, z1 = -56.0, z - 4.0, z + 57.0
    slab(k, x, x + 1.4, y0, y1, z0, z1, "steel")
    slab(k, x, x + 9.0, y0, y0 + 1.4, z0 + 2, z1 - 2, "steel")
    slab(k, x, x + 9.0, y1 - 1.4, y1, z0 + 2, z1 - 2, "steel")
    for a, s in ((y0, 1), (y1, -1)):
        lo, hi = sorted((a, a + s * 46))
        slab(k, x - 7.0, x, lo, hi, z0 + 1, z0 + 14, "ibmblue", 0.6)
        lo, hi = sorted((a + s * 48, a + s * 54))
        slab(k, x - 9.0, x, lo, hi, z0 + 1, z0 + 17, "ibmblue", 0.4)
        slab(k, x - 7.4, x - 7.0, *sorted((a + s * 10, a + s * 30)), z0 + 5, z0 + 10, "void")
    if label:
        my, mz, u = (y0 + y1) / 2 + 8, z0 + 38, x - 0.06
        k.at().quad(
            [(u, my + 62, mz - 18), (u, my - 62, mz - 18), (u, my - 62, mz + 18), (u, my + 62, mz + 18)], "cardlabel"
        )


def ram(k, a, h, z):
    """One DDR2 module standing in its socket, along a."""
    k.at(a, h, z).box(140, 7.0, 7.0, "socket", taper=0.2)
    for s in (-1, 1):
        k.at(a + s * 69.5, h, z).box(4.5, 6.6, 19, "ivory", taper=0.6)
    w, t, z0, z1 = 133.35 / 2, 0.65, z + 3.4, z + 33.4
    k.at()
    k.quad([(a - w, h - t, z0), (a + w, h - t, z0), (a + w, h - t, z1), (a - w, h - t, z1)], "dimm")
    k.quad([(a + w, h + t, z0), (a - w, h + t, z0), (a - w, h + t, z1), (a + w, h + t, z1)], "dimm")
    n = k._add([(a - w, h - t, z1), (a + w, h - t, z1), (a + w, h + t, z1), (a - w, h + t, z1)])
    k.poly([n, n + 1, n + 2, n + 3], "pcbg")
    for x, q in ((a - w, 1), (a + w, -1)):
        n = k._add([(x, h + q * t, z0), (x, h - q * t, z0), (x, h - q * t, z1), (x, h + q * t, z1)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbg")


def cpu_card(m, arts):
    """Upper card: board, two copper heat sinks over the quad-core module and its cache, a third of aluminium, eight DIMMs, regulators."""
    b, z = lay.boards()["p5cpu"], lay.BAYS[0]
    k = frame(arts, (74.0 - b.h, lay.COVER_Y[1] - 3.0, z), UP)
    ibm.sheet(k, b, b.outline)
    eb.small(k, b)
    for h0, h1 in ((12, 60), (66, 114)):
        k.at(272, (h0 + h1) / 2).box(52, h1 - h0, 5.0, "bgabody")
        heat(k, 234, 310, h0, h1, 5.0, 50.0, 26, "copper", "copperlit")
        for a in (252, 292):  # spring bars over the fins
            k.at(a, (h0 + h1) / 2, 50.0).box(8, h1 - h0 + 6, 1.6, "copperlit", floor=True)
            k.at(a, (h0 + h1) / 2, 51.6).tube([(3.4, 0), (3.4, 2.0), (2.6, 2.6)], "tin", "z", 10)
    k.at(208, 64).box(26, 84, 4, "bgabody")
    heat(k, 195, 221, 24, 104, 4.0, 42.0, 16, "alu")
    for i in range(8):
        ram(k, 116, 41.2 + 10.4 * i, 0.0)
    for i in range(2):  # the two regulator cards, C11 and C12 of the label
        h = 14.5 + 13 * i
        k.at(116, h).box(118, 7, 7, "black", taper=0.2)
        k.at(116, h, 7).box(112, 1.6, 28, "pcbg")
        for a in (76, 100, 124, 148):
            k.at(a, h - 2.8, 10).box(15, 4.0, 15, "chip")
    # plugs along the inner edge: they reach the two sockets on the system board
    a = lay.COVER_Y[1] - 3.0 - (lay.BOARD_Y - 158.8)
    k.at(a, b.h - 2.6, 0.0).box(130, 9.0, 55.0, "black", taper=0.2, floor=True)
    a = lay.COVER_Y[1] - 3.0 - (lay.BOARD_Y - 286.9)
    k.at(a, b.h + 1.2, 5.0).box(138, 5.0, 8.0, "socket", floor=True)
    w = world(arts)
    card_cover(w, z, True)
    return [k.make("bits_cpu", m["inside"]), w.make("bits_cpucover", m["inside"])]


def cpu_filler(m, arts):
    """Sheet box that stands in for the second processor card, so that the air takes the right way (iphau750, 9)."""
    z, (y0, y1) = lay.BAYS[1], lay.COVER_Y
    w = world(arts)
    card_cover(w, z, False)
    slab(w, -54.6, 20.0, y0, y1, z + 54.5, z + 56.0, "zinc")
    slab(w, -54.6, 20.0, y0 + 10, y1 - 60, z - 3.0, z - 1.6, "zinc")
    slab(w, 18.6, 20.0, y0, y1 - 60, z - 3.0, z + 56.0, "zinc")
    for y in (y0 + 40, y0 + 150, y0 + 240):
        slab(w, -54.6, 18.6, y, y + 1.2, z - 3.0, z + 54.5, "zincdark")
    return [w.make("bits_cpufiller", m["inside"])]


def graphics(m, arts):
    b, z = lay.boards()["p5gfx"], lay.PCB[CARD]
    k = frame(arts, (lay.BOARD_X - 3.4, REAR - 9.0, z), DOWN)
    ibm.sheet(k, b, b.outline)
    eb.small(k, b)
    heat(k, 60, 88, 34, 62, 3.0, 11.0, 8, "black")
    w = world(arts)
    for x, half in ((VGA_X, 15.4), (DVI_X, 18.5)):
        slab(w, x - half, x + half, REAR - 16, REAR - 1.0, z - 11.6, z - 0.1, "steel" if x == VGA_X else "white")
    slab(w, -20.0, 74.0, REAR - 9.6, REAR - 1.0, z + 1.7, z + 3.0, "steel")
    return [k.make("bits_gfx", m["inside"]), w.make("bits_gfxports", m["inside"])]


def disk_backplane(m, arts):
    """Board behind the four disks, with a socket for each; its face looks to the front."""
    b = lay.boards()["p5back"]
    k = frame(arts, (-58.0, -167.0, 143.6), ((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    ibm.sheet(k, b)
    eb.small(k, b)
    for i in range(4):
        k.at(54, 15 + 32.75 * i).box(66, 7.4, 6.4, "black", taper=0.4)
        k.at(54, 15 + 32.75 * i, 6.42).box(58, 3.0, 0.05, "void")
    k.at(100, 64, -9.0).box(9, 60, 7.4, "ivory", floor=True)  # cable plug on the far side
    return [k.make("bits_backplane", m["inside"])]
