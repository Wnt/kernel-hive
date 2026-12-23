"""System board, processor, memory and the two cards of the Dell Dimension XPS T500, from the places in xpst_layout.py.
Sources: xpst.sources.md, "Inside"."""

from machines import dim8100_boards as dim
from machines import xpst_layout as lay
from machines.dim8100_boards import CARD, MAIN, Kit

AT = (lay.BOARD_X, lay.Y0, lay.Z0)


def own_sockets(k, b):
    """Sockets that the boards of the Dimension 8100 do not have."""
    for i in b.items:
        kind, w, d = i["kind"], i["w"], i["d"]
        k.at(i["a"], i["h"], 0)
        if kind == "isa":
            k.box(w, d, 11.2, "black", top="isa")
        elif kind == "slot1":
            k.box(w, d, 12.5, "black", top="slot1")
        elif kind == "dimm":
            k.box(w, d, 8.6, "socket", top="dimmslot")
            for s in (-1, 1):  # tower of the socket and its cream latch
                k.box(6.6, 7.2, 17, "socket", x=s * (w / 2 + 1.6))
                k.box(6, 4.4, 20, "nylon", x=s * (w / 2 + 4.6), taper=0.6)
                k.box(9, 6.4, 3, "nylon", x=s * (w / 2 + 6.4), z=17.4)
        elif kind == "plug33":
            k.box(w, d, 1.6, "nylon")
            k.box(w, 1, 9, "nylon", y=-(d - 1) / 2)
            k.box(w, 1, 14, "nylon", y=(d - 1) / 2)
            for j in range(7):
                k.box(0.9, d, 9, "nylon", x=(j - 3) * (w - 0.9) / 6)
            for j in range(6):
                k.box(1, 1, 8, "gold", x=(j - 2.5) * (w - 0.9) / 6)
        elif kind == "ports":  # serial port and parallel port on one black moulding
            k.box(w, d, 36, "black")
            for s in (-1, 1):
                k.box(5, d - 3, 37, "steel", x=s * (w / 2 - 2.6), y=1.6)
            for j in range(13):
                k.box(1, 1, 30, "steel", x=(j - 6) * 3.4, y=-d / 2 - 1.6)
                k.box(1, 4, 1, "steel", x=(j - 6) * 3.4, y=-d / 2 - 0.4, z=29)
        elif kind == "audio":  # three jacks with the game port above
            k.box(w, d - 3, 34, "black", y=-1.5)
            k.box(w, 3, 34, "steel", y=d / 2 - 1.5)
        elif kind == "sink":
            k.box(w, d, 3, "black")
            for u in range(8):
                for v in range(8):
                    k.box(2.6, 2.6, 7, "black", x=(u - 3.5) * 5.4, y=(v - 3.5) * 5.4, z=3)
    k.at()


def mainboard(m, arts):
    b = lay.main()
    k = Kit(arts, AT, MAIN)
    k.at()
    dim.sheet(k, b, [(0, 0), (b.w, 0), (b.w, b.h), (0, b.h)])
    dim.stand(k, b)
    own_sockets(k, b)
    for p, d in lay.HOLES:  # screws and stand-offs down to the case
        k.at(*lay.place(p, d), 0).tube([(3.6, 0), (3.6, 1.2), (2.2, 2.0)], "steel", "z", 10)
        k.at(*lay.place(p, d), -9).tube([(2.6, 0), (2.6, 7.4)], "steel", "z", 8)
    k.at()
    return k.make("bits_main", m["inside"])


def card(m, arts, which):
    b, z, y0 = {"card_graphics": (lay.graphics, lay.SLOT_AGP, 0), "card_modem": (lay.modem, lay.SLOT_MODEM, 0)}[which]
    b = b()
    k = Kit(arts, (lay.CARD_X, lay.CARD_Y + y0, z + lay.CARD_DZ), CARD)
    k.at()
    pts = [(0, b.low)]
    for n, (x0, x1) in enumerate(b.edge):
        pts += [(x0, b.low if n == 0 else b.gold), (x0, 0.8), (x0 + 0.8, 0), (x1 - 0.8, 0), (x1, 0.8)]
        pts.append((x1, b.gold if n + 1 < len(b.edge) else b.low))
    pts += [(b.w, b.low), (b.w, b.h), (0, b.h)]
    dim.sheet(k, b, pts)
    dim.stand(k, b)
    own_sockets(k, b)
    if which == "card_graphics":
        k.at(5.5, 69.6, 0).box(17, 31, 9.4, "blue")
    else:  # black line module on the upper side, two bent ears, its label (U1)
        k.bx(6, 86, 44, 92, -7.6, -1.6, "chip")
        k.bx(20, 76, 40, 96, -5.4, -1.6, "chip")
        for x in (12, 80):
            k.at(x, 68, -9.2).tube([(3.4, 0), (3.4, 1.6)], "chip", "z", 10)
        k.at()
        k.quad([(74, 51, -7.7), (18, 51, -7.7), (18, 86, -7.7), (74, 86, -7.7)], "approval")
    k.at(3, b.h - 4, 0).box(7, 7, 1.2, "steel")  # lug of the bracket and its screw
    k.at(4, b.h - 4, 1.2).tube([(2.4, 0), (2.4, 0.9), (1.5, 1.6)], "steel", "z", 10)
    k.at()
    return k.make("bits_" + which, m["inside"])


# --- processor: places in (a, h) from the middle of its slot, z out from the board --------------


def cpu(m, arts):
    """SECC2 cartridge: black back towards the rear, folded cooling fins towards the front in three groups (U5, k7)."""
    a, h = lay.place(*lay.SLOT1)
    k = Kit(arts, AT, MAIN).at(a, h, 0)
    z0, z1 = 13.0, 74.0
    k.bx(-62.5, 62.5, 0.5, 8.6, z0, z1, "chip", yp="cpu_side", zp="cpu_edge")
    k.bx(-62, 62, -1.2, 0.4, 6.0, z1 - 2, "pcbg", yn=None)
    n = k.rects["cpu_board"][0]
    for y, f in ((0.45, 1), (-1.25, -1)):  # contacts
        q = [(-62, y, 6), (62, y, 6), (62, y, 13), (-62, y, 13)]
        k.quad(q if f < 0 else [q[1], q[0], q[3], q[2]], n)
    k.bx(-62.5, 62.5, -5.2, -1.4, 15, z1 + 1.4, "finwhite")
    back, deep = -5.2, 23.0
    for lo, hi in ((29.5, 41.5), (-18.5, 17.0), (-43.0, -31.0)):
        j, x = 0, lo
        while x < hi + 0.1:  # one folded strip: pairs of walls joined at the outer end
            k.bx(x, x + 0.9, back - deep, back, 17, z1 - 3, "fin")
            if j % 2 == 0:
                k.bx(x + 0.9, x + 2.3, back - deep, back - deep + 0.9, 17, z1 - 3, "fin")
            else:
                k.bx(x + 0.9, x + 2.3, back - 0.9, back, 17, z1 - 3, "fin")
            x, j = x + 2.3, j + 1
    for c in (23.3, -24.7):  # black clips in the two gaps
        k.bx(c - 5.2, c + 5.2, back - 5, back, 16, z1 - 2, "black")
        k.bx(c - 2.4, c + 2.4, back - 17, back - 5, 38, 46, "black")
        k.bx(c - 4.6, c + 4.6, back - 18.5, back - 17, 30, 54, "black")
    k.at()
    return k.make("bits_cpu", m["inside"])


def guide(m, arts):
    """Off-white bracket: an upright with a groove at either end, each on a foot with two brass captive nuts."""
    a, h = lay.place(*lay.SLOT1)
    k = Kit(arts, AT, MAIN).at(a, h, 0)
    for s in (-1, 1):
        x = lambda u, v: tuple(sorted((s * u, s * v)))  # noqa: B023, E731
        k.bx(*x(69.6, 73), -8, 11, 0.4, 72, "nylon")
        for y0, y1 in ((-8, -5.6), (9, 11)):
            k.bx(*x(64.4, 69.6), y0, y1, 0.4, 70, "nylon")
        k.bx(*x(70, 74.4), -3, 6, 66, 79, "nylon")  # latch with its lip
        k.bx(*x(66.6, 74.4), -3, 6, 76, 79, "nylon")
        k.bx(*x(56, 73), -30, -8, 0.4, 8, "nylon")
        for y in (-13.4, -24.4):
            k.at(a + s * 63, h + y, 8).tube([(4.8, 0), (4.8, 1.4), (4.0, 2.0)], "brass", "z", 12)
            k.box(6.4, 1.1, 0.1, "chip", z=2.0)
            k.box(1.1, 6.4, 0.1, "chip", z=2.0)
            k.at(a, h, 0)
    k.at()
    return k.make("bits_guide", m["inside"])


def dimm(m, arts, which, name):
    a, h = lay.place(226, lay.DIMMS[which])
    k = Kit(arts, AT, MAIN).at(a, h, 0)
    k.bx(-66.7, 66.7, -0.65, 0.65, 3.4, 35.2, "pcbg", yn="dimm", yp="dimm_b")
    for i in range(8):
        x = -66.7 + 14.4 + 15 * i + (4 if i > 3 else 0)
        for s in (-1, 1):
            u = x if s < 0 else -x
            y = sorted((s * 0.65, s * 1.85))
            k.bx(u - 5.1, u + 5.1, *y, 11.4, 31.6, "chip")
    k.at()
    return k.make("bits_" + name, m["inside"])


def cell(k):
    """Coin cell of the clock, in its holder on the system board."""
    a, h = lay.place(*lay.BATTERY)
    k.at(lay.BOARD_X, lay.Y0 + h, lay.Z0 + a, 0, -90)
    k.tube([(9.6, 1.0), (10, 1.4), (10, 4.4), (9.2, 4.8)], "steel", "z", 24)
    k.at()
