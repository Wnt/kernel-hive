"""Cards that come out of the p5 550Q: the processor card with its memory, the filler of the second one, the 1.2 V regulator, the
graphics card and the backplane of the disks. Sources and estimates: p5550q.sources.md, "Inside"."""

from machines import ibm5160_boards as ibm
from machines import p5550q_layout as lay
from machines.p5550q_boards import can, frame, heat, round_label, small, violet, world
from machines.p5550q_boards import slab as put
from machines.p5550q_kit import REAR
from machines.p5550q_rear import CARD, DVI_X, VGA_X

UP = (
    (0, -1, 0),
    (1, 0, 0),
    (0, 0, 1),
)  # processor card: a to the front, h from the cover to the system board, parts up
DOWN = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # PCI card: a away from its bracket, h to the left, so its parts look down
BACK = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # regulator card: a to the rear, h away from the system board, heat sink up


def card_cover(k, z, label):
    """Zinc plate across a processor card's outer edge: rolled ends with a tab each, and two blue latches of two pieces."""
    y0, y1 = lay.COVER_Y
    x, z0, z1 = -56.0, z - 4.0, z + 57.0
    put(k, x, x + 1.4, y0, y1, z0, z1 - 1.2, "steel")
    for i in range(3):  # the rolled edge in three lengths: one long sliver does not pack into the shade map
        q = (y1 - y0) / 3
        put(k, x, x + 7.0, y0 + q * i, y0 + q * (i + 1), z1 - 1.2, z1, "steel")
    for a, s in ((y0, 1), (y1, -1)):
        put(k, x, x + 9.0, *sorted((a, a + s * 1.4)), z0 + 2, z1 - 1, "steel")
        for q in (z0 + 20, z1 - 12):
            put(k, x + 9.0, x + 13.0, *sorted((a, a + s * 1.4)), q, q + 7, "steel")
        put(k, x - 1.6, x, *sorted((a, a + s * 62)), z0 + 1, z0 + 15, "ibmblue", 0.2)
        put(k, x - 7.0, x - 1.6, *sorted((a + s * 2, a + s * 46)), z0 + 1, z0 + 13, "ibmblue", 0.7)
        put(k, x - 9.0, x - 1.6, *sorted((a + s * 48, a + s * 53)), z0 + 1, z0 + 18, "ibmblue", 0.5)
        put(k, x - 7.3, x - 7.0, *sorted((a + s * 8, a + s * 40)), z0 + 5, z0 + 6, "bluedark")
        put(k, x - 7.3, x - 7.0, *sorted((a + s * 8, a + s * 40)), z0 + 8, z0 + 9, "bluedark")
        put(k, x + 1.4, x + 6.0, *sorted((a + s * 30, a + s * 36)), z0 + 5, z0 + 12, "ibmblue", 0.4)
    if label:
        my, mz, u = (y0 + y1) / 2 + 8, z0 + 38, x - 0.06
        k.at().quad([(u, my + 62, mz - 18), (u, my - 62, mz - 18), (u, my - 62, mz + 18), (u, my + 62, mz + 18)], "cardlabel")  # fmt: skip
        u = x + 1.46  # the lamp holes go through
        for i in range(10):
            k.at(u, my + 55 - 12 * i, mz - 13.6, ry=90).tube([(1.5, 0), (1.5, 0.05)], "white", "z", 8)


def ram_socket(k, a, h, full):
    """Socket of a DDR2 module with its two ivory levers: upright on a module, tipped out when empty."""
    for s in (-1, 1):
        k.at(a, h + s * 2.5).box(137, 1.9, 7.2, "socket", taper=0.2)
    k.at(a, h).box(137, 3.2, 2.6, "void")
    k.at(a + 6, h).box(2.4, 3.2, 6.6, "socket")
    if not full:
        k.label("contacts", 130, 2.9, z=2.7)
    for s in (-1, 1):
        k.at(a + s * 69.5, h).box(5, 7.2, 12.0, "socket", taper=0.2)
        tip = 0 if full else 22
        k.at(a + s * 70.5, h, 6.0, ry=s * tip).box(4.2, 5.0, 13.0, "ivory", taper=0.5)
        k.at(a + s * 72.4, h, 6.0, ry=s * tip).box(5.6, 6.0, 3.0, "ivory", z=10.6, taper=0.4)


def module(k, a, h, z=2.8):
    """DDR2 module in its socket, along a: the memories stand out on both faces."""
    w, t, z0, z1 = 133.35 / 2, 0.64, z, z + 30.0
    k.at()
    k.quad([(a - w, h - t, z0), (a + w, h - t, z0), (a + w, h - t, z1), (a - w, h - t, z1)], "dimm")
    k.quad([(a + w, h + t, z0), (a - w, h + t, z0), (a - w, h + t, z1), (a + w, h + t, z1)], "dimm")
    n = k._add([(a - w, h - t, z1), (a + w, h - t, z1), (a + w, h + t, z1), (a - w, h + t, z1)])
    k.poly([n, n + 1, n + 2, n + 3], "pcbg")
    for x, q in ((a - w, 1), (a + w, -1)):
        n = k._add([(x, h + q * t, z0), (x, h - q * t, z0), (x, h - q * t, z1), (x, h + q * t, z1)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbg")
    for s in (-1, 1):
        for i in range(9):
            x = -w + 9.0 + 12.6 * i + (4 if i > 4 else 0)
            k.at(a - s * x, h + s * (t + 0.55), z0 + 12.0).box(11.2, 1.1, 13.0, "chip")


def copper(k, a0, a1, h0, h1):
    """Half of the copper heat sink over the processor module: thin fins, with two strips laid across them."""
    k.at((a0 + a1) / 2, (h0 + h1) / 2, 3.2).box(a1 - a0, h1 - h0, 4.2, "copperlit", floor=True)
    n = 25
    for i in range(n):
        h = h0 + 0.5 + (h1 - h0 - 1.0) * i / (n - 1)
        k.at((a0 + a1) / 2, h, 7.4).box(a1 - a0, 0.55, 41.0, "copper" if 0 < i < n - 1 else "copperlit")
    for a in (a0 + 20, a1 - 20):
        k.at(a, (h0 + h1) / 2, 48.0).box(5.4, h1 - h0, 1.2, "copperlit", floor=True)


def regulators(k):
    """Between the two groups of memory sockets: a potted converter and an open one on edge, with its strip of aluminium."""
    k.at(54, 56.6, 0.4).box(76, 22, 16.0, "black", taper=0.5)
    k.at(54, 56.6, 16.42).label("vrmlabel", 62, 15)
    for i in range(12):
        k.at(20.5 + 6.1 * i, 45.2, 0).box(2.0, 1.0, 5.0, "tin")
        k.at(20.5 + 6.1 * i, 68.0, 0).box(2.0, 1.0, 5.0, "tin")
    k.at(138, 60, 1.0).box(58, 1.6, 25.0, "pcbg")
    k.at(138, 56.8, 24).box(58, 5.0, 4.6, "alu", floor=True)
    for i in range(3):
        k.at(116 + 22 * i, 56.8, 28.6).tube([(1.7, 0), (1.7, 0.9)], "tin", "z", 8)
    for i in range(6):
        k.at(114 + 9.6 * i, 61.8, 9).box(6.4, 2.2, 6.4, "chip")
        k.at(114 + 9.6 * i, 61.4, 17).box(3.2, 1.4, 2.4, "ceramic")
        k.at(114 + 9.6 * i, 58.0, 9).box(7.4, 2.6, 7.4, "bead")
    for a, h in ((8, 50), (8, 63), (99, 52), (99, 64)):
        violet(k, a, h, r=4.6, up=18)
    for i in range(4):
        k.at(176 + 11.5 * i, 57 - 1.5 * (i % 2)).tube(
            [(4.6, 0.2), (4.8, 1.0), (4.8, 13.4), (4.2, 14)], "socket", "z", 14
        )
        k.at(176 + 11.5 * i, 57 - 1.5 * (i % 2))
        round_label(k, "cantop", 4.1, 14.05)


def grey_plug(k, h1):
    """The large dark plug towards the system board, of six blocks, each ribbed."""
    a0, a1 = lay.PLUG_A
    n = 6
    p = (a1 - a0) / n
    for i in range(n):
        a = a0 + p * (i + 0.5)
        k.at(a, h1 - 13, -2.0).box(p - 0.5, 26, 25.0, "plug", taper=0.4, floor=True)
        for j in range(5):
            k.at(a - p / 2 + p * (j + 0.5) / 5, h1 - 14, 23.0).box(1.6, 21, 1.3, "plug", taper=0.2)
        for r in range(4):  # rows of openings in its face
            k.at(a, h1 + 0.02, 1.4 + 5.2 * r).box(p - 4, 0.06, 2.6, "void")
            for j in range(5):
                k.at(a - p / 2 + p * (j + 0.5) / 5, h1 + 0.1, 1.4 + 5.2 * r).box(1.0, 0.3, 2.6, "plug")


def cpu_card(m, arts):
    """Upper processor card: copper heat sink of two halves over the module, two of aluminium, eight sockets with four modules."""
    b, z = lay.boards()["p5cpu"], lay.BAYS[0]
    k = frame(arts, (74.0 - b.h, lay.CPU_A, z), UP)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    for a0, a1, h0, h1 in lay.COPPER:
        k.at((a0 + a1) / 2, (h0 + h1) / 2).box(a1 - a0 - 14, h1 - h0 - 2, 3.4, "lid")
        copper(k, a0, a1, h0, h1)
    k.at(273, 54, 47.0).box(98, 8.6, 2.6, "steel", floor=True)  # clamp between the halves
    for a in (227, 319):
        k.at(a, 54, 0).tube([(3.4, 0), (3.4, 47)], "tin", "z", 10)
    for a in (238, 273, 308):
        k.at(a, 54, 49.6).tube([(3.6, 0), (3.6, 1.0), (2.8, 1.4), (2.8, 3.4), (2.0, 3.8)], "tin", "z", 12)
    for h0, h1 in ((8, 41), (69, 101)):
        heat(k, 186, 214, h0, h1, 2.4, 40.0, 11)
        k.at(200, (h0 + h1) / 2).box(26, h1 - h0 - 4, 2.4, "lid")
    for i, h in enumerate(lay.RAM_H[0] + lay.RAM_H[1]):
        ram_socket(k, lay.RAM_A, h, i < 4)
        if i < 4:
            module(k, lay.RAM_A, h)
    regulators(k)
    grey_plug(k, b.h + 2.0)
    for a, h, _r in b.holes:
        k.at(a, h).screw(3.2, 0.05, 1.6)
    w = world(arts)
    card_cover(w, z, True)
    return [k.make("bits_cpu", m["inside"]), w.make("bits_cpucover", m["inside"])]


def cpu_filler(m, arts):
    """Sheet box that stands in for the second processor card, so that the air takes the right way (iphau750, 9)."""
    z, (y0, y1) = lay.BAYS[1], lay.COVER_Y
    w = world(arts)
    card_cover(w, z, False)
    put(w, -54.6, 20.0, y0, y1, z + 54.5, z + 55.7, "zinc")
    put(w, -54.6, 20.0, y0 + 10, y1 - 60, z - 3.0, z - 1.8, "zinc")
    put(w, 18.8, 20.0, y0, y1 - 60, z - 3.0, z + 55.7, "zinc")
    r = w.rects["perf"][0]
    for i in range(4):  # rows of holes in its upper sheet
        ya = y0 + 24 + 74 * i
        w.at().quad([(-44, ya + 60, z + 55.76), (-44, ya, z + 55.76), (-4, ya, z + 55.76), (-4, ya + 60, z + 55.76)], r)
    for y in (y0 + 40, y0 + 150, y0 + 240):
        put(w, -54.6, 18.6, y, y + 1.2, z - 3.0, z + 54.5, "zincdark")
    for y in (y0 + 12, y0 + 95, y0 + 180, y1 - 12):
        for x in (-48, 14):
            w.at(x, y, z + 55.7).tube([(2.4, 0), (2.0, 0.8), (1.0, 1.1)], "tin", "z", 8)
    return [w.make("bits_cpufiller", m["inside"])]


def regulator(m, arts):
    """1.2 V card in C12: gold contacts, a heat sink of pins over one face, a row of cans; coils and switches on the other."""
    b = lay.boards()["p5vrm"]
    a_mid, h = lay.boards()["p5sys"].mm(315, lay.REGULATORS[0])
    k = frame(arts, (lay.BOARD_X - 4.5, lay.BOARD_Y - a_mid - b.w / 2, lay.BOARD_Z + h + 0.8), BACK)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    k.at(68, 46).box(122, 37, 2.2, "alu")
    for i in range(27):
        for j in range(10):
            k.at(9.0 + 4.54 * i, 29.6 + 3.65 * j, 2.2).box(2.0 if j else 2.4, 1.1, 6.4, "alu")
    for a, hh in lay.VRM_CANS:
        can(k, a, hh, r=4.2, up=7.6, base=False)
    back = frame(arts, (lay.BOARD_X - 4.5, lay.BOARD_Y - a_mid + b.w / 2, lay.BOARD_Z + h - 0.8), ((0, -1, 0), (-1, 0, 0), (0, 0, -1)))  # fmt: skip
    for i in range(9):
        a = 14 + 14.6 * i
        back.at(a, 40).box(11.4, 11.4, 5.6, "capgrey", taper=0.4)
        for s in (-1, 1):
            back.at(a, 40 + s * 11).box(5.2, 6.2, 1.4, "chip")
            back.at(a + 5, 40 + s * 11).box(2.0, 1.2, 1.0, "ceramic")
    for a in (6, 144):
        back.at(a, 60).screw(2.8, 0.05, 1.4)
    return [k.make("bits_vrm", m["inside"]), back.make("bits_vrmback", m["inside"])]


def graphics(m, arts):
    b, z = lay.boards()["p5gfx"], lay.PCB[CARD]
    k = frame(arts, (lay.BOARD_X - 3.4, REAR - 9.0, z), DOWN)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    k.at(108, 56).box(37, 37, 2.6, "black")
    for i in range(9):
        for j in range(9):
            k.at(108 - 16.4 + 4.1 * i, 56 - 16.4 + 4.1 * j, 2.6).box(2.4, 2.4, 7.4, "black", taper=0.3)
    for a, h in lay.GFX_CANS:
        can(k, a, h, r=2.6, up=5.6, base=False, top="cantop")
    k.at(66, 32).box(4.4, 11, 3.4, "tin", taper=0.5)  # quartz
    k.at(86, 93).box(33, 5, 2.4, "black")
    for i in range(13):
        for s in (-1.27, 1.27):
            k.at(70.8 + 2.54 * i, 93 + s, 2.4).box(0.64, 0.64, 6.6, "gold")
    # backs of the two monitor sockets, with their leads
    v, d = lay.BOARD_X - 3.4 - VGA_X, lay.BOARD_X - 3.4 - DVI_X
    k.at(11, v).box(18, 17, 11.4, "vgablue", taper=0.3)
    for s in (-1, 1):
        k.at(9, v + s * 12).box(15, 6.4, 4.4, "white", taper=0.3)
    k.at(9, d).box(12, 36, 10.6, "white", taper=0.4)
    for i in range(12):
        for r in range(2):
            k.at(16.2 + 1.8 * r, d - 14.3 + 2.6 * i).box(3.6, 0.8, 4.0 + 2.6 * (1 - r), "tin", taper=0.1)
    w = world(arts)
    put(w, -20.0, 74.0, REAR - 9.6, REAR - 1.0, z + 1.7, z + 3.0, "steel")
    return [k.make("bits_gfx", m["inside"]), w.make("bits_gfxports", m["inside"])]


def disk_backplane(m, arts):
    """Board behind the four disks, in its blue carrier: a socket for each, two blue latch bars, its plugs at the edge."""
    b = lay.boards()["p5back"]
    k = frame(arts, (-58.0, -167.0, 143.6), ((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    ibm.sheet(k, b)
    small(k, b)
    for i in range(4):
        h = 15 + 32.75 * i
        for s in (-1, 1):
            k.at(48, h + s * 3.7).box(66, 1.8, 8.6, "ivory", taper=0.2)
            k.at(48 + s * 32, h).box(2.0, 6.0, 8.6, "ivory")
        k.at(48, h).box(64, 6, 2.0, "ivory")
        k.at(48, h, 2.0).box(58, 2.6, 4.8, "ivory")
        for j in range(20):
            for s in (-1, 1):
                k.at(20.6 + 2.88 * j, h + s * 1.5, 2.2).box(1.3, 0.4, 4.4, "gold")
        for s in (-1, 1):
            k.at(48 + s * 35.5, h).box(4.6, 6.4, 5.0, "ivory", taper=0.4)
    for h in (31.4, 96.9):
        k.at(48, h).box(70, 5.4, 4.0, "ibmblue", taper=0.4)
        for s in (-1, 1):
            k.at(48 + s * 30, h, 4.0).box(7, 5.0, 5.0, "ibmblue", taper=0.8)
    # the carrier behind the board, with its rim
    put(k, 1, 111, 1, 127, -4.4, -2.0, "ibmblue")
    for h in (-0.4, 128.0):
        put(k, 0, 112, h - 0.4, h + 0.8, -5.0, 1.4, "ibmblue")
    put(k, -1.0, 0.0, 0, 128, -5.0, 1.4, "ibmblue")
    # plugs towards the system board
    for h0, h1 in ((8, 46), (66, 116)):
        k.at(104, (h0 + h1) / 2).box(13, h1 - h0, 8.4, "ivory", taper=0.3)
        for i in range(int((h1 - h0) / 5) - 1):
            for r in range(3):
                k.at(110.52, h0 + 6 + 5 * i, 1.2 + 2.3 * r).box(0.1, 2.6, 1.3, "contact")
    k.at(104, 56).box(11, 9, 8.0, "tin", taper=0.6)
    k.at(109, 56, 4.4).tube([(2.4, 0), (2.4, 3.0), (0.9, 5.0)], "tin", "x", 10)
    return [k.make("bits_backplane", m["inside"])]
