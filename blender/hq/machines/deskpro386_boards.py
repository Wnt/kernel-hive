"""System board of the Compaq Deskpro 386s/20 with everything soldered to it, its memory module and its ROM.
Places come from deskpro386_layout.py, sources from deskpro386.sources.md, "Inside". Unit frame of deskpro386_unit.py.
"""

import math

import geo

from machines import deskpro386_layout as lay
from machines import gateway_boards

X0, Y0, BZ = -160.8, 36.0, 17.6  # front left corner of the board, upper face
MAIN = ((X0, Y0, BZ), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


class Kit(gateway_boards.Kit):
    """The board kit with this machine's atlas."""

    def __init__(self, arts, frame=((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))):
        super().__init__({"gwin": arts["dpin"]}, frame)

    def flat(self, pts, w, side, name, n=5):
        """Flat cable in the picture `name`."""
        keep, self.rects = self.rects, {**self.rects, "ribbon": self.rects[name]}
        self.ribbon(pts, w, side, n)
        self.rects = keep

    def jlead(self, w, t, h, nx, ny, name, z=0.3):
        """Chip carrier with its legs turned in under the body; 0 legs on a side leaves it bare."""
        self.box(w, t, h, "chip", z=z + 0.4, taper=0.5, top=name)
        base = self.m.copy()
        for deg, ln, off, n in ((0, w, t, nx), (180, w, t, nx), (90, t, w, ny), (-90, t, w, ny)):
            if n:
                self.m = base @ geo.Matrix.Rotation(math.radians(deg), 4, "Z")
                x, y = ln / 2 - 1.0, off / 2 + 0.25
                self.quad([(-x, -y, 0.05), (x, -y, 0.05), (x, -y + 0.2, h * 0.6), (-x, -y + 0.2, h * 0.6)], f"legs{n}")
        self.m = base

    def well(self, w, rim, h, floor, name, col, dark):
        """Square socket, open above: rim and floor share one picture."""
        self.box(w, w, 0.6, col, z=0.2)
        a, b = w / 2, w / 2 - rim
        u0, v0, u1, v1 = self.rects[name][0]

        def uv(pts):
            return [(u0 + (u1 - u0) * (x + a) / w, v0 + (v1 - v0) * (y + a) / w) for x, y, *_ in pts]

        def ring(r, z):
            return [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]

        out, top, deep, foot = ring(a, h), ring(b, h), ring(b, floor), ring(a, 0.4)
        for i in range(4):
            j = (i + 1) % 4
            for q, face in (
                ((out[i], out[j], top[j], top[i]), None),
                ((foot[i], foot[j], out[j], out[i]), col),
                ((top[i], top[j], deep[j], deep[i]), dark),
            ):
                n = self._add(q)
                self.poly([n, n + 1, n + 2, n + 3], face or uv(q))
        n = self._add(deep)
        self.poly([n, n + 1, n + 2, n + 3], uv(deep))

    def loop(self, r, wire, col, n=24):
        """Closed ring of wire round the local z axis."""
        self.wire(
            [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0) for i in range(n + 1)],
            wire,
            col,
            5,
        )


def slots(k):
    for a in lay.ISA_A:
        for (h0, h1), n in ((lay.ISA8, 31), (lay.ISA16, 18)):
            k.at(a, (h0 + h1) / 2, 0, 90).box(h1 - h0, 8.6, 11.2, "isa", z=0.2, top=f"isa{n}")
        k.at(a, 220.8, 0).box(6.4, 3.4, 8.6, "isa", z=0.2)
    a, h0, h1 = lay.SHORT
    k.at(a, (h0 + h1) / 2 + 1, 0, 90).box(h1 - h0 - 2, 8.6, 11.2, "isa", z=0.2, top="isa18")
    k.at(a, h0 - 0.6, 0).box(10.4, 5.0, 13.6, "isa", z=0.2)
    for a in lay.SIMM_A:
        k.at(a, lay.SIMM_H, 0, 90).box(lay.SIMM_L - 8, 7.4, 6.8, "simm", z=0.2, top="simmtop")
        for s in (-1, 1):  # end posts with their spring latches
            k.box(5.0, 7.4, 13.6, "simm", x=s * (lay.SIMM_L / 2 - 2.5), z=0.2, taper=0.3)
            k.box(0.7, 3.4, 9.0, "steel", x=s * (lay.SIMM_L / 2 - 5.6), y=-2.2, z=6.0)
    a, h, ln, w = lay.MEMSLOT
    k.at(a, h, 0, 90).box(ln - 14, w, 10.4, "isa", z=0.2, top="memtop")
    for s in (-1, 1):
        k.box(7.0, w + 1.6, 8.0, "isa", x=s * (ln / 2 - 3.5), z=0.2)
        k.box(4.6, 5.0, 5.0, "isa", x=s * (ln / 2 - 3.5), y=1.2, z=8.2, taper=0.4)


def chips(k):
    for a, h, w, t, nx, ny, name in lay.QFP:
        k.at(a, h, 0).pack(w, t, 0, nx, ny, "q:" + name, 0)
    for a, h, w, n, name in lay.BUMPER:
        k.at(a, h, 0).pack(w - 1, w - 1, 0, n, n, "q:" + name, 0)
        for x in (-1, 1):
            for y in (-1, 1):
                r = w / 2 + 0.3
                k.at(a + x * r, h + y * r, 0, 45).box(3.4, 2.6, 2.6, "chip", z=0.3)
    for a, h, w, n, name in lay.PLCC:
        k.at(a, h, 0).jlead(w, w, 4.0, n, n, "pallabel" if name == "pal" else "q:" + name)
    for a, h in lay.SOJ:
        k.at(a, h, 0).jlead(9.2, 24, 3.4, 0, 13, "q:soj")
    for a, h, ln, wide, n, turn, label, _ in lay.SOIC:
        k.at(a, h, 0, turn).small(ln, wide - 1.4, n, f"s:{label}:{ln}")
    a, h = lay.RESISTORS
    k.at(a, h, 0, 90).small(11, 6.6, 8, "s::9.9")
    k.box(10.6, 5.8, 2.3, "yellow", z=0.2)
    for a, h, w, t, _kind, mhz in lay.OSC:
        k.at(a, h, 0).box(w, t, 4.4, "chip", z=0.5, taper=0.4, top=f"o:{mhz}")
        for x in (-1, 1):
            for y in (-1, 1):
                k.box(1.2, 1.0, 1.4, "pin", x * 2.54, y * (t / 2 + 0.2), 0.05)
    a, h, w, t = lay.CLOCK
    k.at(a, h, 0).box(w, t, 8.6, "chip", z=0.9, taper=0.3, top="q:clock")
    for x, y in lay.grid(0, 0, 12, 2, 2.54, 15.24):
        k.box(0.8, 0.5, 1.2, "pin", x, y, 0)
    k.at(*lay.ROM[:2], 0).well(lay.ROM[2], 3.6, 6.4, 2.0, "romsocket", "brown", "browndark")
    k.at(*lay.FPU[:2], 0).well(lay.FPU[2], 3.6, 6.4, 2.0, "fpusocket", "brown", "browndark")
    for x, y in ((-1, -1), (1, 1)):  # notches for the tool that lifts the chip
        k.box(3.0, 3.0, 0.1, "hole", x * 13, y * 13, 6.42)


def small_parts(k):
    for a, h, turn in lay.TANT:
        k.at(a, h, 0, turn).box(7.2, 4.2, 3.0, "tant", z=0.1, top="tantal", taper=0.15)
        k.box(0.5, 2.6, 1.8, "silver", x=3.6, z=0.05)
        k.box(0.5, 2.6, 1.8, "silver", x=-3.6, z=0.05)
    for a, h, turn in lay.CERAMIC:
        k.at(a, h, 0, turn).box(4.4, 2.0, 1.2, "white", z=0.05)
    for a, h in lay.BEADS:
        k.at(a, h, 0).box(2.8, 3.8, 2.4, "bead", z=0.05, taper=0.2)
        for s in (-1, 1):
            k.box(2.8, 0.7, 1.4, "silver", y=s * 2.1, z=0.05)
    for a, h in lay.DIODES:
        k.at(a, h, 0, 90).axial(4.4, 1.25, 8.4, "orange", n=8)
    for a, h in lay.CHIPS:
        k.at(a, h, 0).box(2.0, 1.2, 0.6, "silver", z=0.03)
        k.box(1.1, 1.24, 0.62, "tant", z=0.03)
    for a, h in lay.SCREWED:
        k.at(a, h, 0).tube(
            [(4.6, 0.02), (4.6, 0.7), (3.7, 0.8), (3.5, 2.4), (2.6, 3.0), (1.5, 3.0, "shadow")], "steel", "z", 14
        )
    for a, h in lay.RINGS:
        k.at(a, h, 0).tube([(2.4, 0.02), (2.4, 0.5), (1.6, 0.52, "hole")], "zincdark", "z", 6)


def edge_connectors(k):
    """Right-hand edge: power, drive power, regulator, three pin headers; at the front left the loudspeaker's pins."""
    (a, h), n = lay.POWER, lay.POWER_N
    k.at(a - 0.6, h, 0).box(3.6, 60.6, 11.6, "wblack", z=0.2)
    for i in range(n):
        y = h + (i - (n - 1) / 2) * 3.96
        k.at().wire([(a - 7.0, y, -0.4), (a - 6.6, y, 4.6), (a - 5.0, y, 6.4), (a - 2.2, y, 6.6)], 0.62, "steel", 6)
        k.at(a + 3.6, y, 6.0).box(5.4, 1.1, 1.1, "pin", floor=True)
    for h in lay.DRIVE_POWER:
        k.at(256, h, 0).box(16.0, 7.2, 10.4, "wblack", z=0.2)
        k.at(247.6, h, 0).box(2.0, 5.4, 6.0, "wblack", z=0.2)
        for i in range(4):
            k.at(264.03, h + (i - 1.5) * 1.75, 5.4).box(0.1, 1.2, 5.2, "hole", z=-2.6)
    a, h = lay.REGULATOR
    k.at(a, h, 0).box(9.0, 10.2, 4.4, "chip", z=0.6, taper=0.3)
    k.at(a + 7.6, h, 0).box(6.4, 10.2, 1.3, "silver", z=0.6)
    for i in (-1, 0, 1):
        y = h + 2.54 * i
        k.at().wire([(a - 9.4, y, -0.2), (a - 8.8, y, 2.4), (a - 4.4, y, 2.6)], 0.55, "steel", 5)
    for h, n in lay.HEADERS:
        k.at(254.6, h, 0).box(2.4, n * 2.54, 5.4, "wblack", z=0.2)
        for i in range(n):
            y = h + (i - (n - 1) / 2) * 2.54
            for z in (1.6, 4.1):
                k.at(258.6, y, z).box(5.6, 0.62, 0.62, "gilt", floor=True)
            k.at(252.4, y, 0).box(0.62, 0.62, 4.4, "gilt")
    a, h = lay.FAN_PLUG
    k.at(a, h, 0).box(11.0, 6.0, 3.4, "nylon", z=0.2)
    k.box(11.0, 1.0, 8.4, "nylon", y=2.8, z=0.2)
    a, h = lay.SPEAKER_PLUG
    k.at(a + 10.8, h, 0).box(2.4, 10.4, 5.0, "browndark", z=0.2)
    for i in range(4):
        for z in (1.6, 4.1):
            k.at(a + 6.6, h + (i - 1.5) * 2.54, z).box(6.6, 0.62, 0.62, "gilt", floor=True)


def port_bodies(k):
    """Bodies of the five connectors behind the steel strip; what shows outside comes from the closed model."""
    end = 370.0 - Y0
    for key, w, deep in (("vga", 17.0, 14.0), ("serial", 17.0, 14.0), ("printer", 41.0, 14.0)):
        a = lay.PORT_A[key]
        k.at(a, end - 1.4, 0).box(w + 14.0, 1.2, 12.4, "steel", z=0.2)
        k.at(a, end - 2 - deep / 2, 0).box(w, deep, 11.0, "wblack", z=0.2)
        for s in (-1, 1):
            k.at(a + s * (w / 2 + 3.8), end - 6.4, 0).box(7.2, 9.0, 5.0, "wblack", z=0.2)
            k.at(a + s * 12.5 if w < 30 else a + s * 23.5, end - 1.8, 6.4).tube(
                [(2.4, -4.4), (2.4, 0)], "steel", "y", 6
            )
        n = 5 if w < 30 else 13
        for i in range(n):
            x = a + (i - (n - 1) / 2) * 2.76
            k.at().wire([(x, 318.6, -0.3), (x, 318.8, 5.2), (x, 320.6, 7.0)], 0.4, "steel", 4)
    for key in ("mouse", "keyboard"):
        k.at(lay.PORT_A[key], end - 7.4, 0).box(13.6, 13.4, 12.2, "wblack", z=0.2, taper=0.2)


def board(m, arts):
    k = Kit(arts, MAIN)
    gateway_boards.sheet(k, "main", lay.OUTLINE, lay.BOX)
    k.at((lay.A0 + 0) / 2, 160, 0).label("strip", 6.0, 320, z=0.04)
    slots(k)
    a, h = lay.SWITCH
    k.at(a, h, 0).box(18.0, 9.2, 5.6, "blue", z=0.3, top="switches")
    chips(k)
    small_parts(k)
    edge_connectors(k)
    port_bodies(k)
    return k.make("bits_board", m["inside"])


def rom(m, arts):
    """Start-up program in its socket; the label is the maker's own."""
    k = Kit(arts, MAIN)
    k.at(*lay.ROM[:2], 1.8).jlead(16.8, 16.8, 4.2, 11, 11, "chip")
    k.label("romlabel", 13.4, 13.4, z=4.94)
    return k.make("bits_rom", m["inside"])


def memory(m, arts):
    """The 72-pin module that stands in the row beside the drive cage, seven chips on each side."""
    k = Kit(arts, MAIN)
    k.at(lay.SIMM_A[2], lay.SIMM_H, 3.6, 90, 0, 90)
    base = k.m.copy()
    for s in (1, -1):
        k.m = base @ geo.Matrix.Rotation(math.pi if s < 0 else 0, 4, "Y")
        k.label("simm", 105, 25.4, y=12.7, z=0.65)
        for j in range(7):
            x = (j - 3) * 14.2
            k.box(7.6, 17.1, 2.9, "chip", x, 14.6, 0.7, taper=0.2)
            u0, v0, u1, v1 = k.rects["dram"][0]
            n = k._add([(x + 3.5, 6.4, 3.62), (x + 3.5, 22.8, 3.62), (x - 3.5, 22.8, 3.62), (x - 3.5, 6.4, 3.62)])
            k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            for t in (-1, 1):
                k.box(0.9, 15.6, 1.6, "pin", x + t * 4.1, 14.6, 0.66)
    k.m = base
    k.box(105, 25.4, 1.28, "pcb", 0, 12.7, -0.64)
    return k.make("bits_ram", m["inside"])
