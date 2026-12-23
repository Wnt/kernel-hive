"""Circuit boards inside the IBM PC 300PL: system board, riser card, processor, memory. Places: pc300pl_layout.py.

Local frame of the case, as in pc300pl_case.py: x 0 in the middle, y 0 the front ribs, z 0 the desk. Sources: pc300pl.sources.md, "Inside".
"""

from machines import ibm5160_boards as xt
from machines import pc300pl_layout as lay

BX, BY, BZ = -195.5, 411.0, 9.5  # system board: outer and rear edge, component side
RX, RY, RZ = 38.0, 383.0, 3.2  # riser card: component side, rear end, lower edge
FLAT = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # a to the front, h to the right
CARD = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # u to the front, v up, parts to the left
BACK = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # seen from the drives: u' to the rear, v up, parts to the right


class Kit(xt.Kit):
    def __init__(self, arts, origin=(0, 0, 0), axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        super().__init__({"xt": arts["pcin"]}, origin, axes)

    def plate(self, name, w, d, h, side, x=0, y=0, z=0):
        """Box whose top is a label."""
        self.box(w, d, h, side, x, y, z, top=name)


def main(arts):
    return Kit(arts, (BX, BY, BZ), FLAT)


def leads(k, x, y, la, lh, h, na, nh, out=1.4, pin="pin"):
    """Gull-wing leads round a package; na on each side along a, nh on each side along h."""
    for n, ln, wide, turn in ((na, la, lh, 0), (nh, lh, la, 90)):
        if not n:
            continue
        pitch = ln * 0.94 / n
        w = min(pitch * 0.42, 0.9)
        for s in (0, 180):
            k.at(x, y, 0, turn + s)
            e = -wide / 2
            for i in range(n):
                u = -ln * 0.47 + pitch * (i + 0.5)
                z = h * 0.5
                n0 = k._add([(u - w / 2, e, z), (u + w / 2, e, z), (u + w / 2, e - out * 0.45, z), (u - w / 2, e - out * 0.45, z),
                             (u + w / 2, e - out * 0.55, 0.12), (u - w / 2, e - out * 0.55, 0.12), (u + w / 2, e - out, 0.1), (u - w / 2, e - out, 0.1)])  # fmt: skip
                for f in ((0, 3, 2, 1), (3, 5, 4, 2), (5, 7, 6, 4)):
                    k.poly([n0 + j for j in f], pin)


def chips(k):
    for x, y, la, lh, h, name, na, nh in lay.QFP:
        a, t = lay.mm(x, y)
        if name == "bios":
            k.at(a, t).box(la + 2.4, lh + 2.4, 2.4, "socket")
            k.at(a, t).plate("ic:bios", la, lh, h - 1.6, "chip", z=2.4)
            continue
        k.at(a, t).box(la, lh, h * 0.5, "chip", z=h * 0.12)
        k.at(a, t).box(la, lh, h * 0.42, "chip", z=h * 0.58, top="ic:" + name, taper=0.3)
        leads(k, a, t, la, lh, h, na, nh)
    for x, y, name in lay.BGA:
        a, t = lay.mm(x, y)
        k.at(a, t).box(27, 27, 0.6, "pcb", z=0.5)
        k.at(a, t).box(23, 23, 1.2, "chip", z=1.1, top="ic:" + name, taper=0.5)
    for x, y, la, lh, h, name, side, n in lay.SO:
        a, t = lay.mm(x, y)
        k.at(a, t).box(la, lh, h - 0.25, "black" if name == "pulse" else "chip", z=0.25, top="ic:" + name, taper=0.2)
        leads(k, a, t, la, lh, h, n if side == "h" else 0, n if side == "a" else 0)


def can(k, dia, h, col):
    r = dia / 2
    k.tube([(r * 0.92, 0.3), (r, 0.9), (r * 0.94, 1.7), (r, 2.4), (r, h - 0.5), (r * 0.86, h, "captop")], col, "z", 12)


def small(k):
    lean = {(410, 110): 18, (437, 184): 24, (520, 88): 20, (757, 74): 16, (343, 95): 14, (665, 457): 12, (170, 745): 10}
    for (dia, h, col), places in lay.CAPS.items():
        for p in places:
            a, t = lay.mm(*p)
            k.at(a, t, 0, 90 if p in lean else 0, lean.get(p, 0))
            can(k, dia, h, col)
    for x, y, turn in lay.POLY:  # polyfuse: thin yellow tile on edge
        k.at(*lay.mm(x, y), 1.2, turn).box(9.5, 2.2, 7.6, "yellowcap", taper=0.5)
    for x, y in lay.CRYSTALS:
        a, t = lay.mm(x, y)
        k.at(a, t).box(11.0, 4.6, 0.6, "crystal", z=0.3)
        k.at(a, t).box(10.0, 3.6, 3.0, "crystal", z=0.9, taper=0.5)
    for x, y, col in lay.TINY:
        k.at(*lay.mm(x, y)).box(5.4, 3.4, 2.4, col, taper=0.3)
        k.at(*lay.mm(x, y)).box(6.6, 2.2, 0.5, "solder")
    for x, y, turn in lay.DPAK:
        a, t = lay.mm(x, y)
        k.at(a, t, 0, turn).box(10.0, 8.6, 4.2, "chip", y=-1.0)
        k.at(a, t, 0, turn).box(10.0, 4.0, 1.3, "solder", y=5.0)
        for i in (-1, 0, 1):
            k.at(a, t, 0, turn).box(0.9, 4.0, 0.7, "pin", x=i * 2.54, y=-6.6)
    a, t = lay.mm(*lay.REGULATOR)
    k.at(a, t).box(10.2, 9.2, 4.4, "chip", z=0.6)
    k.at(a, t).box(10.2, 6.0, 1.3, "alu", y=7.0, z=0.4)
    a, t = lay.mm(*lay.COIL)
    k.at(a, t).box(17.5, 19, 9.0, "black", taper=0.6)
    for i in range(5):  # the winding shows at its rear end
        k.at(a - 9.0, t - 6 + 3 * i).box(1.6, 1.8, 7.0, "copper", z=0.8)
    a, t = lay.mm(*lay.JUMPER)
    k.at(a, t).box(2.5, 7.6, 2.5, "black")
    for i in (-1, 0, 1):
        k.at(a, t + i * 2.54).box(0.64, 0.64, 8.4, "gold")
    k.at(a, t + 1.27).box(2.5, 5.0, 6.0, "black", z=2.6)
    a, t = lay.mm(*lay.SWITCH)
    k.at(a, t).box(23, 10, 5.6, "switchblue", top="switch")
    a, t = lay.mm(*lay.WATCH)  # watch crystal lying down
    k.at(a, t - 4, 1.6).tube([(1.4, 0), (1.5, 0.3), (1.5, 8)], "crystal", "y", 10)


def sockets(k):
    a, h, ln = lay.AGP
    k.at(a, h).box(ln, 7.4, 13.0, "slotbrown", z=0.2, top="agp")
    a0, a1 = lay.DIMM_A
    for h in lay.DIMM_H:
        mid = (a0 + a1) / 2 - 7
        k.at(mid, h).box(140, 6.4, 8.6, "slotblack", z=0.2)
        for s in (-1, 1):
            k.at(mid + s * 72, h).box(7.0, 7.4, 16.0, "slotblack", z=0.2, taper=0.4)
            k.at(mid + s * 74, h, 2.0, 0, s * 9).box(4.2, 5.2, 24.0, "latch", taper=0.4)
            k.at(mid + s * 78.6, h, 24.0).box(7.0, 5.8, 2.4, "latch")
    h, a0, a1 = lay.SLOT1
    k.at((a0 + a1) / 2, h).box(a1 - a0 - 8, 11.6, 14.0, "slotblack", z=0.2, top="slot1")
    for a, s in ((a0 - 1, -1), (a1 + 1, 1)):  # upright holders at both ends
        k.at(a, h).box(7.0, 21, 9.0, "slotblack", z=0.2)
        for t in (-1, 1):
            k.at(a, h + t * 10.6).box(8.0, 2.6, 57, "slotblack", z=0.2, taper=0.3)
        k.at(a + s * 4.4, h).box(1.8, 22, 57, "slotblack", z=0.2)
        k.at(a - s * 0.5, h + 15.6).box(11, 9, 6.0, "slotblack", z=0.2)
        k.at(a - s * 0.5, h + 15.6, 6.2).tube([(3.2, 0), (3.2, 1.0), (2.4, 1.8)], "white", "z", 14)
    a, h = lay.mm(*lay.BATTERY)
    k.at(a, h).tube([(12.4, 0.2), (12.4, 2.6), (10.6, 2.7)], "slotblack", "z", 24)
    k.at(a + 12.6, h).box(3.4, 5, 6.4, "slotblack")


def chipset_sink(k):
    a, h = lay.mm(*lay.BX)
    k.at(a, h).box(35, 35, 1.4, "pcb", z=0.4)
    k.at(a, h).box(31, 31, 2.4, "alu", z=1.8)
    for i in range(9):
        for j in range(5):
            k.at(a, h).box(1.7, 4.6, 5.0, "alu", x=-14 + 3.5 * i, y=-12.6 + 6.3 * j, z=4.2, taper=0.2)


PORTS = [  # bodies behind the port panel: x in the case, width, lowest, highest, depth, colour
    (24.1, 12, 0, 12.5, 13, "slotblack"), (9.0, 12, 0, 12.5, 13, "slotblack"), (-5.7, 12, 0, 12.5, 13, "slotblack"), (-22.9, 15.6, 0, 13.6, 18, "zinclite"), (-60.9, 53, 0, 12.5, 11, "slotblack"),
    (-96.4, 14.6, 0, 16.4, 15, "zinclite"), (-123.7, 31, 0, 33, 13, "slotblack"), (-147.5, 14.6, 0, 28, 14, "slotblack"), (-176.2, 31, 0, 12.8, 14, "vgablue"),
]  # fmt: skip


def port_bodies(arts):
    k = Kit(arts)
    for x, w, z0, z1, d, col in PORTS:
        k.at(x, 412.2 - d / 2, BZ).box(w, d, z1 - z0, col, z=z0 + 0.1, taper=0.3)
    for x in (-96.4, -22.9):
        k.at(x, 396, BZ).box(3, 0.6, 9, "zincdark", z=2)
    return k.make("bits_ports", arts["m"]["inside"])


def system_board(arts):
    k = main(arts)
    xt.sheet(k, type("B", (), {"name": "main", "w": lay.W, "h": lay.H}))
    chips(k)
    small(k)
    sockets(k)
    chipset_sink(k)
    return [k.make("bits_main", arts["m"]["inside"]), port_bodies(arts)]


def riser_card(arts):
    k = Kit(arts, (RX, RY, RZ), CARD)
    xt.sheet(k, type("B", (), {"name": "riser", "w": lay.RW, "h": lay.RH}), lay.OUTLINE)
    for v in lay.ISA:
        k.at(sum(lay.ISA_U) / 2, v).box(138.5, 8.6, 15.2, "slotblack", top="isa")
    for v in lay.PCI:
        k.at(sum(lay.PCI_U) / 2, v).box(88, 8.6, 11.2, "pcicream", top="pci")
    v = BZ - 0.8 - RZ  # the edge of the system board goes in here
    for u0, u1, col in lay.NLX:
        c = {"socket": "slotblack", "brown": "slotbrown"}[col]
        for s in (-1, 1):
            k.at((u0 + u1) / 2, v + s * 3.1).box(u1 - u0, 4.2, 12.5, c)
        k.at((u0 + u1) / 2, v).box(u1 - u0, 2.2, 3.0, "black")
        for i in range(int((u1 - u0 - 4) / 2.6)):
            for s in (-1, 1):
                k.at(u0 + 3 + i * 2.6, v + s * 1.15).box(0.7, 0.3, 9.0, "gold", z=3.2)
    for u, v, n, ln in lay.HEADERS.values():
        pin_header(k, u, v, n, ln)
    for i, (u, v) in enumerate(lay.RCAPS):
        k.at(u, v)
        can(k, 6.3 if i < 6 else 5.0, 11, "capblue")
    k.at(204, 28).box(10, 5.6, 6, "white", taper=0.2)
    k.at(24, 11.5).box(12, 6.0, 6, "black", taper=0.2)
    k.at(177, 89.6).box(11, 6.4, 5, "plugbrown")
    k.at(186, 34).box(8, 5.6, 6, "white", taper=0.2)
    b = Kit(arts, (RX + 1.6, RY, RZ), BACK)
    u, v = lay.IDE1
    pin_header(b, -u, v, 20, 51, (-1,))
    u, v = lay.POWER
    b.at(-u, v).box(52, 9.6, 1.8, "white")
    for i in range(10):
        for s in (-1, 1):
            b.at(-u - 18.9 + 4.2 * i, v + s * 2.1).box(1.0, 1.0, 9.0, "pin", z=1.8)
    for s in (-1, 1):
        b.at(-u, v + s * 4.7).box(44, 0.9, 11, "white", z=1.0)
    m = arts["m"]["inside"]
    return [k.make("bits_riser", m), b.make("bits_riserback", m)]


def pin_header(k, u, v, n, ln, ends=(-1, 1)):
    k.at(u, v).box(ln + 7, 8.8, 1.6, "slotblack")
    for s in (-1, 1):
        k.at(u, v + s * 4.0).box(ln + 7, 0.8, 8.8, "slotblack", z=1.0)
    for s in ends:
        k.at(u + s * (ln / 2 + 3.1), v).box(0.8, 8.8, 8.8, "slotblack", z=1.0)
    for i in range(n):
        for s in (-1, 1):
            k.at(u + (i - (n - 1) / 2) * 2.54, v + s * 1.27).box(0.6, 0.6, 6.0, "gold", z=1.6)


def processor(arts):
    """Pentium II in its cartridge with the black finned heat sink on the outer side."""
    h, a0, a1 = lay.SLOT1
    k = main(arts)
    mid = (a0 + a1) / 2
    k.at(mid, h).box(a1 - a0 - 8, 16.0, 58.0, "slotblack", z=15.0, taper=0.5)
    k.at(mid, h, 73.1).label("cpu", a1 - a0 - 12, 15.0)
    k.at(mid, h).box(122, 1.4, 11, "pcb", z=5.0, floor=True)
    for i in range(60):
        for s in (-1, 1):
            k.at(mid - 58 + i * 1.96, h + s * 0.75).box(1.1, 0.1, 7.5, "goldpad", z=5.2)
    for s in (-1, 1):  # latches at the upper corners
        k.at(mid + s * (a1 - a0 - 8) / 2, h).box(4, 9, 12, "slotblack", z=60, taper=0.4)
    k.at(mid, h - 10.6).box(126, 5.0, 50, "finblack", z=18)
    n = 20
    for i in range(n):
        if i in (6, 13):  # clips across the sink
            k.at(mid - 61 + 122 * i / (n - 1), h - 25.5).box(3.4, 25.5, 3.0, "zincdark", z=60)
            continue
        k.at(mid - 61 + 122 * i / (n - 1), h - 26.5).box(2.9, 27.0, 50, "finblack", z=18, taper=0.25, floor=True)
    return [k.make("bits_cpu", arts["m"]["inside"])]


def memory(arts, i):
    a = sum(lay.DIMM_A) / 2 - 7
    k = main(arts)
    h = lay.DIMM_H[i]
    k.at(a, h).box(133.35, 1.3, 34.9, "pcb", z=4.4, floor=True)
    for s in (-1, 1):
        for j in range(8):
            k.at(a - 56 + 16 * j, h + s * 1.3).box(10.2, 1.1, 21.5, "chip", z=13.4)
            for t in (-1, 1):
                for q in range(9):
                    k.at(a - 56 + 16 * j + t * 5.5, h + s * 0.95).box(0.9, 0.3, 0.9, "pin", z=14.4 + 2.2 * q)
        for q in range(42):
            k.at(a - 62 + q * 3.02, h + s * 0.7).box(2.0, 0.1, 5.0, "goldpad", z=4.5)
    return [k.make("bits_ram", arts["m"]["inside"])]


def battery(arts):
    k = main(arts)
    a, h = lay.mm(*lay.BATTERY)
    k.at(a, h).tube([(9.0, 2.8), (10.0, 3.1), (10.0, 5.6), (9.2, 6.0)], "crystal", "z", 28)
    k.at(a, h, 6.05).tube([(6.8, 0), (6.6, 0.1)], "plate", "z", 24)
    return [k.make("bits_cell", arts["m"]["inside"])]
