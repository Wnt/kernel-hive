"""The two circuit boards inside the Compaq Deskpro 2000 desktop, with processor, heat sink and memory module.
Places come from dp2000_layout.py, sources from dp2000.sources.md, "Inside". Frame of the closed unit (dp2000_unit.py).
"""

import math

import geo

from machines import dp2000_layout as lay
from machines import gateway_boards
from machines.gateway_boards import pins, sheet

# columns: where the frame's own x, y, z point in the machine
MAIN = ((-210.1, 403.0, 22.0), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)))  # a to the front, h to the power supply, parts up
RISER = ((-83.3, 389.7, 26.0), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))  # a to the front, h up, parts to the memory side


class Kit(gateway_boards.Kit):
    """The board kit with this machine's atlas."""

    def __init__(self, arts, frame=((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))):
        super().__init__({"gwin": arts["dpin"]}, frame)

    def picture(self, name, at, right, up, w, h):
        """Label anywhere: its middle, the way its lines run, the way its letters stand."""
        r, u, c = (geo.Vector(q) for q in (right, up, at))
        r, u = r * (w / 2), u * (h / 2)
        keep, self.m = self.m, self.frame
        self.quad([c - r - u, c + r - u, c + r + u, c - r + u], name)
        self.m = keep


def spot(a, h, up=0.0):
    """A place on the system board as a point of the machine."""
    return h - 210.1, 403.0 - a, 22.0 + up


def torx(k, r=4.4, z=0.0, col="screwhead"):
    """Pan head with a six-pointed hole."""
    k.tube([(r, z), (r, z + 0.9), (r * 0.8, z + 2.2), (r * 0.62, z + 2.6)], col, "z", 14)
    for q in (0, 60, 120):
        base = k.m.copy()
        k.m = k.m @ geo.Matrix.Rotation(math.radians(q), 4, "Z")
        k.box(r * 0.8, r * 0.28, 0.05, "shadow", z=z + 2.61)
        k.m = base


def ports(k):
    """Bodies of the rear sockets; their faces come from the closed model."""
    for b, w, deep, top, col in ((200.5, 30.6, 16.0, 12.6, "vgablue"), (68.2, 52.0, 14.0, 12.4, "wblack"), (25.5, 30.4, 14.0, 12.4, "wblack")):  # fmt: skip
        h = lay.H - b
        k.at(-4.4 + deep / 2, h, 0).box(deep, w, top, col, z=0.3)
        k.at(-4.0, h, 0).box(1.2, w + 0.4, top + 0.4, "tin", z=0.2)
        n = int(w / 2.8)
        for i in range(n):
            k.at(-4.4 + deep, h + (i - (n - 1) / 2) * 2.76, 0).box(3.2, 0.7, top * 0.45, "steel", taper=0.1)
        for s in (-1, 1):  # board locks
            k.at(3.0, h + s * (w / 2 + 2.4), 0).box(9, 3.6, 5.2, "steel", z=0.1)
    for b in (120.0, 102.5):
        k.at(3.0, lay.H - b, 0).box(14.4, 14.0, 13.0, "wblack", z=0.3)
        k.at(3.0, lay.H - b, 0).box(9.0, 14.4, 13.3, "steel", z=0.2)
    k.at(2.8, lay.H - 138.0, 0).box(14.6, 14.6, 16.6, "steel", z=0.3)
    k.box(9.0, 8.0, 0.2, "zinc", z=16.95)
    for a, h in lay.COILS:
        k.at(a, h, 0, 90).axial(6.0, 1.9, 9.6, "ferrite", n=10)
    for a, h in lay.FUSES:
        k.at(a, h, 0).box(6.8, 4.6, 0.9, "pin", z=0.1)
        k.box(4.4, 4.6, 1.5, "fuse", z=0.15)
    k.at(25.5, lay.H - 107.0, 0).box(3.4, 7.4, 6.4, "nylon", z=0.1)


def slots(k):
    a, h, ln, w = lay.RISER
    k.at(a, h, 0).box(ln, w, 15.2, "slotbrown", z=0.2, top="risertop")
    a, h, ln, w = lay.CACHE
    k.at(a, h, 0).box(ln, w, 15.2, "slotbrown", z=0.2, top="cachetop")
    for i, (a, h) in enumerate(lay.DIMMS):
        k.at(a, h, 0).box(lay.DIMM_L - 5.5, 7.8, 11.4, "dimm", z=0.2, top="dimmtop")
        for s in (-1, 1):
            x = s * (lay.DIMM_L / 2 - 1.8)
            for y in (-3.2, 3.2):
                k.box(7.0, 1.6, 19.0, "dimm", x=x, y=y, z=0.2)
            tip = 0.0 if i == 0 else 4.4  # the levers of empty sockets lean outwards
            lo = k._add(
                [(x - 2.6, y, z) for z, y in ((2, -2), (2, 2))] + [(x + 2.6, y, z) for z, y in ((2, 2), (2, -2))]
            )
            q = x + s * tip
            hi = k._add([(q - 2.6, -2, 23), (q - 2.6, 2, 23), (q + 2.6, 2, 23), (q + 2.6, -2, 23)])
            for u in range(4):
                v = (u + 1) % 4
                k.poly([lo + v, lo + u, hi + u, hi + v], "latch")
            k.poly([hi + 3, hi + 2, hi + 1, hi], "latch")
            k.box(6.4, 6.0, 3.0, "latch", x=q + s * 1.6, z=21.6, floor=True)


def socket(k):
    a, h, w, t = lay.SOCKET
    k.at(a, h, 0).box(w, t, 4.6, "zif", z=0.3)
    k.at(*lay.CPU, 0).box(52, 52, 2.4, "zif", z=4.9, top="socket7")
    k.at(a - 2, h - t / 2 - 1.6, 0).box(w - 4, 1.7, 1.7, "steel", z=4.0, floor=True)  # lever
    k.at(a + w / 2 - 3, h - t / 2 - 1.6, 0).box(5, 3.0, 3.6, "zif", z=3.2, floor=True)
    for s in (-1, 1):  # lugs for the heat sink's clip
        k.at(lay.CPU[0] + s * 27.4, lay.CPU[1], 0).box(3.4, 9, 6.6, "zif", z=0.3)


def headers(k):
    for a, h, _ in lay.IDE:
        k.at(a, h, 0).box(57, 8.8, 9.0, "wblack", z=0.2, top="idetop")
    k.at(*lay.FLOPPY, 0).box(49.5, 8.6, 9.0, "wblack", z=0.2, top="fdtop")
    k.at(*lay.VIDEO_A, 0).box(50, 7.4, 9.6, "wblack", z=0.2, top="video_a")
    k.at(*lay.VIDEO_B, 0).box(47, 5.2, 8.8, "wblack", z=0.2, top="video_b")
    a, h, ln, w = lay.POWER
    k.at(a, h, 0).box(ln, w, 9.6, "nylon", z=0.2, top="powertop")
    k.at(a, h + 1.6, 0).box(6, w + 3.2, 7.0, "nylon", z=0.2)
    k.at(*lay.VESA, 0).box(33, 5.1, 2.5, "wblack", z=0.1)
    pins(k, lay.grid(*lay.VESA, 13, 2, 2.54, 2.54), 8.6, 0.1)
    k.at(*lay.LAMPS, 0).box(2.6, 15.2, 2.5, "wblack", z=0.1)
    pins(k, lay.grid(*lay.LAMPS, 1, 6, 1, 2.54), 8.6, 0.1)
    a, h = lay.EROW
    k.at(a, h, 0).box(25.4, 2.6, 2.5, "wblack", z=0.1)
    pins(k, lay.grid(a, h, 10, 1, 2.54, 1), 8.6, 0.1)
    for x in (-10.1, -0.1):
        k.at(a + x, h, 0).box(4.9, 2.4, 6.2, "wblack", z=2.7)
    k.at(*lay.DIP, 0).box(7.2, 10.4, 4.6, "dipbrown", z=0.4)
    k.at(*lay.DIP, 0, -90).label("dipsw", 10.4, 7.2, z=5.03)


def discretes(k):
    a, h, w, t = lay.FLASH
    k.at(a, h, 0).box(w + 1.8, t + 1.8, 1.4, "pin", z=0.2, taper=0.6)
    k.box(w, t, 2.7, "chip", z=0.5, taper=0.2)
    k.box(w - 3.4, t - 4.4, 0.06, "label", z=3.21)
    for a, h, r, tall in lay.CANS:
        k.at(a, h, 0).can(2 * r, tall, "purple", z=0.3)
        k.tube([(r * 0.82, tall + 0.32), (r * 0.8, tall + 0.36)], "cantop", "z", 14)
    a, h = lay.REGULATOR
    k.at(a, h, 0).box(10.4, 4.6, 15.2, "chip", y=2.6, z=2.4)
    k.box(13.4, 1.6, 22.0, "sink", y=-0.6, z=0.8)
    for i in range(5):
        k.box(1.3, 6.0, 22.0, "sink", x=(i - 2) * 3.0, y=-4.2, z=0.8)
    for x in (-2.54, 0, 2.54):
        k.box(0.8, 0.7, 2.8, "pin", x=x, y=3.4, z=0.0)
    k.at(*lay.BUZZER, 0).tube(
        [(6.0, 0.4), (6.0, 8.6), (5.6, 9.0, "chip"), (1.3, 9.05, "hole"), (1.2, 9.05)], "wblack", "z", 20
    )
    a, h = lay.CRYSTAL[0]
    k.at(a, h, 0).box(10.2, 3.9, 3.4, "crystal", z=0.4, taper=0.4, top="crystal")
    k.at(*lay.CRYSTAL[1], 0).box(8.0, 3.8, 2.6, "crystal", z=0.3, taper=0.4)
    for a, h in lay.TANTS:
        k.at(a, h, 0).box(7.2, 4.2, 3.0, "tant", z=0.2, taper=0.3)
    a, h = lay.BATTERY
    k.at(a, h, 0).tube([(10.4, 1.6), (10.7, 2.0), (10.7, 6.2), (9.6, 6.8)], "steel", "z", 28)
    k.box(5.4, 14.0, 0.4, "zinc", y=-4.0, z=6.9)
    for y in (-11.4, 11.4):
        k.box(4.4, 3.0, 6.4, "steel", y=y, z=0.1)


def board(m, arts):
    k = Kit(arts, MAIN)
    sheet(k, "main", [(0, 0), (lay.W, 0), (lay.W, lay.H), (0, lay.H)], (0, 0, lay.W, lay.H))
    for a, h, w, t, nx, ny, name, turn, _ in lay.QFP:
        k.at(a, h, 0).pack(w, t, 0, nx, ny, "q:" + name, turn)
    for a, h, ln, wide, n, _p, turn, label, _ in lay.SOIC:
        k.at(a, h, 0, turn).small(ln, wide, n, f"s:{label}:{ln}")
    a, h, w = lay.BGA
    k.at(a, h, 0, 180).box(w, w, 1.2, "substrate", z=0.6)
    k.box(23.4, 23.4, 1.1, "chip", z=1.8, taper=0.5, top="chip")
    k.label("north", w, w, z=2.93)
    ports(k)
    slots(k)
    socket(k)
    headers(k)
    discretes(k)
    return k.make("bits_board", m["inside"])


def screws(m, arts):
    k = Kit(arts, MAIN)
    for a, h in lay.SCREWS:
        torx(k.at(a, h, 0.1))
        k.tube([(1.7, -7.0), (1.7, 0.1)], "steel", "z", 8)
    return k.make("bits_boardscrews", m["inside"])


def processor(m, arts):
    """Pentium MMX; no photo shows its upper face, so that is an ESTIMATE."""
    k = Kit(arts, MAIN)
    k.at(*lay.CPU, 7.4, 90).box(49.4, 49.4, 2.0, "substrate", floor=True, top="cpu")
    for a, h in lay.grid(*lay.CPU, 19, 19, 2.54, 2.54):
        if max(abs(a - lay.CPU[0]), abs(h - lay.CPU[1])) > 13:
            k.at(a, h, 5.0).box(0.5, 0.5, 2.5, "gilt")
    return k.make("bits_cpu", m["inside"])


def cooler(m, arts):
    """Black heat sink of crossed fins with its wire clip."""
    k = Kit(arts, MAIN)
    a, h, w, t = lay.SINK
    k.at(a, h, 9.6).box(w, t, 4.0, "sink", floor=True)
    nx, ny = 12, 14
    dx, dy = w / nx, t / ny
    for i in range(nx):
        for j in range(ny):
            k.box(1.7, dy - 2.4, 17.0, "sink", x=(i - (nx - 1) / 2) * dx, y=(j - (ny - 1) / 2) * dy, z=4.0, taper=0.25)
    x = lay.CPU[0]
    y = lay.CPU[1]
    k.at().lead([(x - 34.6, y, 5.6), (x - 34.4, y, 13.0), (x - 26, y - 0.6, 15.0), (x, y - 0.6, 14.4), (x + 26, y - 0.6, 15.0), (x + 34.4, y, 13.0), (x + 34.6, y, 5.6)], 0.8, "steel", 6, 4)  # fmt: skip
    return k.make("bits_cooler", m["inside"])


def memory(m, arts):
    """The one module, in the socket nearest the processor."""
    k = Kit(arts, MAIN)
    a, h = lay.DIMMS[0]
    k.at(a, h, 5.2, 180, 0, 90)
    base = k.m.copy()
    for s in (1, -1):
        k.m = base @ geo.Matrix.Rotation(math.pi if s < 0 else 0, 4, "Y")
        k.label("module", 133.4, 25.4, y=12.7, z=0.65)
        for j in range(8):
            x = -66.7 + 10.4 + 15.2 * j + (6.2 if j > 3 else 0)
            k.box(10.6, 17.6, 1.1, "chip", x, 13.6, 0.7, taper=0.15)
            q = "sdramlabel" if j in (1, 6) and s > 0 else "sdram"
            k.quad([(x + 5.2, 4.9, 1.83), (x + 5.2, 22.3, 1.83), (x - 5.2, 22.3, 1.83), (x - 5.2, 4.9, 1.83)], q)
    k.m = base
    k.box(133.4, 25.4, 1.28, "edge", 0, 12.7, -0.64)
    return k.make("bits_ram", m["inside"])


def riser(m, arts):
    """Backplane board 007090-001: three ISA and one PCI socket towards the memory, two PCI on the other side."""
    k = Kit(arts, RISER)
    sheet(k, "riser", lay.R_OUT, (0, 0, lay.RW, lay.RH), "redge")
    a, h = lay.R_PCI
    k.at(a, h, 0).box(85, 8.6, 11.6, "pci", z=0.2, top="pci")
    for a, h in lay.R_ISA:
        k.at(a, h, 0).box(137, 9.0, 15.0, "wblack", z=0.2, top="isa")
    for a, h in lay.R_PCI_BACK:
        k.at(a, h, -1.6, 0, 180).box(85, 8.6, 11.6, "pci", z=0.2, top="pci")
    for a, h in lay.R_CANS:
        k.at(a, h, 0).can(6.3, 11.4, "purple", z=0.3)
        k.tube([(2.6, 11.42), (2.5, 11.46)], "cantop", "z", 12)
    for a, h in lay.R_CAPS:
        k.at(a, h, 0).box(4.6, 2.4, 3.6, "capyellow", z=0.5, taper=0.4)
    for a, h, turn in lay.R_RES:
        k.at(a, h, 0, turn).axial(3.6, 0.9, 7.6, "resred", n=6)
    return k.make("bits_riser", m["inside"])
