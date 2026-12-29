"""Logic board of the Power Mac G4 (FW 800, 820-1496) and all that is plugged into it: processor card, stiffener, heat sink,
memory, graphics card, modem, battery. Places: g4hd_layout.py; sources: g4hd.sources.md, "Inside".
"""

import math

import geo

from machines import g4_board as g4b
from machines import g4hd_layout as lay
from machines.g4_board import gull, smooth

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

UNIT = (276, 70, 0)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
UP = (-1, 0, 0)  # away from the logic board


class Kit(g4b.Kit):
    """The kit of the older tower in the frame of this one. on(): own x along +y, own y towards the hinge, own z off the board."""

    def __init__(self, arts, uv=None):
        super().__init__(arts, uv)
        self.base = Matrix.Translation(UNIT)
        self.m = self.base.copy()

    def on(self, y, z, h=0.0, turn=0.0):
        self.axes((lay.FACE - h, y, z), Y, (0, 0, -1))
        if turn:
            self.m = self.m @ Matrix.Rotation(math.radians(turn), 4, "Z")
        return self

    def px(self, x, y, h=0.0, turn=0.0):
        """on() at a pixel of Apple's photo of the board."""
        return self.on(*lay.at(x, y), h, turn)

    def ring(self, r, thick, bands, n=20, m=6):
        """A ring lying in the present frame, its winding in turns of the colours `bands`."""
        rows = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rows.append(self._add([((r + thick * math.cos(b)) * math.cos(a), (r + thick * math.cos(b)) * math.sin(a), thick * (1 + math.sin(b)))
                                   for b in (2 * math.pi * j / m for j in range(m))]))  # fmt: skip
        for i in range(n):
            a, b = rows[i], rows[(i + 1) % n]
            for j in range(m):
                e = (j + 1) % m
                self.poly([a + j, b + j, b + e, a + e], bands[i % len(bands)])
        return self


def _uv(rect, y0, y1, z0, z1):
    """uv of a point of on() on a picture with the rear edge on top and the hinge at the left."""
    u0, v0, u1, v1 = rect

    def at(q):
        return u0 + (u1 - u0) * (-q[1] - z0) / (z1 - z0), v0 + (v1 - v0) * (q[0] - y0) / (y1 - y0)

    return at


# --- the board ----------------------------------------------------------------------------------------------------


def surface(k):
    """Everything soldered flat on the board, from the lists of the layout."""
    for px, py, w, h, tall, name, legs in lay.CHIPS:
        a, b = lay.size(w, h)
        k.px(px, py)
        col = {"white": "white", "crystal": "crystal", "mag": "bead"}.get(name, "chip")
        top = name if name in k.rects else None
        if name == "crystal":
            k.slab([(x, y) for x, y in geo.rrect(a, b, min(a, b) * 0.3, 3)], 0.2, tall, "crystal")
        else:
            k.box(a, b, tall, col, z=0.15, top=top, taper=0.12)
        if legs == "4":
            gull(k, a, b, 13, 1.0, 1.1)
        elif legs == "y":  # legs along the two sides that run across the photo
            k.px(px, py, 0, 90)
            gull(k, b, a, max(5, round(a / 1.2)), 1.1, 1.0, False)
        elif legs == "z":
            gull(k, a, b, max(5, round(b / 1.2)), 1.1, 1.0, False)
    for px, py, w, h, tall, col in lay.BLOCKS:
        a, b = lay.size(w, h)
        k.px(px, py).box(a, b, tall, col, z=0.05, taper=0.1)
        for s in (-1, 1):
            if a > b:
                k.box(a * 0.14, b + 0.1, tall * 0.8, "solder", x=s * a * 0.47, z=0.04)
            else:
                k.box(a + 0.1, b * 0.14, tall * 0.8, "solder", y=s * b * 0.47, z=0.04)
    for px, py, dia, tall, name in lay.CANS:
        r = dia / 2
        k.px(px, py).box(dia + 0.5, dia + 0.5, 1.1, "socket", z=0.1)
        k.tube([(r, 1.2), (r * 0.94, 2.2), (r, 3.0), (r, tall - 0.4), (r * 0.9, tall, "can")], "can", "z", 14)
        k.px(px, py, 0, 90).label(name or "candot", r * 1.24, r * 1.24, z=tall + 0.03)
    for px, py in lay.POWERPAKS:
        k.px(px, py, 0, 180).box(9.0, 8.6, 4.0, "transistor", x=-1.0, z=0.2, taper=0.3)
        k.box(2.2, 8.0, 1.2, "pin", x=-6.4, z=0.15)
        for i in (-1, 1):
            k.box(4.6, 1.0, 0.5, "pin", x=5.6, y=2.4 * i, z=0.1)
    k.px(*lay.COIL).ring(5.6, 2.4, ("copper", "copper", "crystal"), 21)


def sockets(k):
    for px, py in lay.DIMM:
        k.px(px, py).box(142.0, 7.0, 9.6, "socket", z=0.2, top="dimm")
        for s in (-1, 1):  # ivory ejectors
            k.box(6.4, 6.2, 12.4, "ivory", x=s * 73.0, z=0.4)
            k.box(5.0, 6.2, 4.4, "ivory", x=s * 75.4, z=12.4, taper=0.5)
    for px, py in lay.PCI:
        k.px(px, py).box(128.0, 8.4, 11.0, "socket", z=0.2, top="pci")
    k.px(*lay.AGP).box(74.0, 8.0, 11.6, "agp", z=0.2, top="agp")
    k.box(16, 2.0, 6.0, "agp", x=-44, y=2.0, z=2.0, taper=0.4)  # lock of the slot, open below the photo's slot
    k.box(3.0, 6.0, 7.4, "agp", x=-52, y=0.6, z=2.0, taper=0.4)
    for py in (418, 930):  # six-pin headers before and behind the slot
        k.px(1010, py).box(12.6, 8.0, 7.0, "socket", z=0.2)
        for i in range(3):
            for s in (-1, 1):
                k.box(2.2, 2.2, 0.1, "black", x=(i - 1) * 3.2, y=s * 1.9, z=7.2)
    k.px(*lay.POWER, 0, 90)  # own x now runs across the photo
    k.box(52.4, 10.6, 12.0, "ivory", z=0.2, top="powertop")
    for p in (lay.ATA33, lay.ATA66):
        k.px(*p).box(56.4, 9.2, 9.0, "socket", z=0.2, top="ata")
    k.px(*lay.PANEL).box(18.0, 9.2, 9.0, "socket", z=0.2, top="tenpin")
    k.px(*lay.ATA100).box(56.0, 8.6, 8.8, "socket", z=0.3)  # lying, its mouth to the hinge
    for i in range(20):
        k.box(0.7, 4.4, 0.4, "pin", x=-24.2 + 2.54 * i, y=-6.2, z=0.3)
    for p, col in ((lay.FAN_A, "cream"), (lay.FAN_B, "cream"), (lay.SPEAK, "cream"), ((1290, 1332), "cream")):
        k.px(*p).box(7.4, 5.0, 5.4, col, z=0.2, taper=0.3)
        for i in range(3):
            k.box(0.7, 0.7, 2.6, "pin", x=-2.2 + 2.2 * i, z=5.4)
    # holder of the battery
    k.px(*lay.BATTERY).box(33.0, 13.6, 2.2, "socket", z=0.2)
    for s in (-1, 1):
        k.box(3.4, 13.6, 13.0, "socket", x=s * 15.2, z=0.2)
        k.box(0.5, 5.6, 8.6, "pin", x=s * 13.3, z=3.0)
    k.px(*lay.MODEM_PLUG).box(19.4, 5.0, 4.4, "agp", z=0.2, taper=0.3)
    k.px(*lay.CARD_PLUG, 0, 90).box(45.0, 7.0, 5.0, "bluegrey", z=0.2, taper=0.3)
    k.px(*lay.CPU).box(17.0, 40.6, 6.6, "white", z=0.2, top="white")
    k.px(*lay.CPU, 0, 90).label("socketgrid", 35.6, 13.6, z=6.84)
    for p in lay.STUDS:
        k.px(*p).tube([(3.0, 0.1), (3.0, 7.4), (1.6, 7.4, "black")], "plate", "z", 6)
    for y, z in ((144.0, 78.0), (144.0, 192.0), (30.0, 194.0), (9.0, 76.0)):  # posts of the processor card
        k.on(y, z).tube([(2.6, 0.1), (2.6, lay.FACE - lay.CPU_X - 1.7)], "plate", "z", 8)
    k.px(*lay.BUTTON).box(5.4, 5.4, 2.6, "plate", z=0.2, taper=0.2)
    k.tube([(1.7, 2.8), (1.7, 4.0)], "black", "z", 10)
    k.px(395, 855).box(5.0, 9.4, 4.6, "white", z=0.2, taper=0.4)


def ports(k, tin):
    """Bodies of the rear sockets; their mouths come from the closed machine."""
    end, x = 176.4, lay.FACE - 0.2
    for z in (197.0, 187.5):  # USB, standing on edge
        tin.block(62.2, x, 161.0, end, z - 3.6, z + 3.6, "can")
        k.block(61.9, 62.2, 166.0, 174.0, z - 1.6, z + 1.6, "shade")
    for z in (177.0, 166.2):  # FireWire 400
        tin.block(63.4, x, 159.0, end, z - 4.2, z + 4.2, "can")
        for s in (-1, 1):
            k.block(63.0, 63.4, 163.0, 172.0, z + s * 2.0 - 0.7, z + s * 2.0 + 0.7, "shade")
    tin.block(62.8, x, 161.0, end, 153.4 - 5.6, 153.4 + 5.6, "can")  # FireWire 800
    k.block(62.5, 62.8, 164.0, 173.0, 152.0, 154.8, "bluegrey")
    tin.block(61.6, x, 157.0, end - 1.0, 136.3 - 8.2, 136.3 + 8.2, "can")  # Ethernet
    for z in (131.6, 141.0):
        k.block(61.2, 61.6, 164.0, 173.0, z - 1.7, z + 1.7, "shade")
    tin.block(64.6, x, 151.0, end, 114.6, 125.6, "can")  # headphones and sound in, one above the other
    tin.block(66.0, x, 157.0, end, 102.0, 111.0, "can")
    k.block(66.0, x, 153.0, 166.0, 90.4, 99.6, "glass", 0.4)


def main_board(m, arts):
    k = Kit(arts)
    k.axes((lay.FACE, 0, 0), Y, (0, 0, -1))
    r = arts["inside"]["rects"]
    x0, y0, x1, y1 = lay.PIC
    (hi, z0), (lo, z1) = lay.at(x0, y0), lay.at(x1, y1)
    size = (lo, hi, z0, z1)
    k.slab(
        [(y, -z) for y, z in lay.OUTLINE],
        -lay.THICK,
        0.0,
        "pcbedge",
        _uv(r["board"][0], *size),
        _uv(r["back"][0], *size),
    )
    surface(k)
    sockets(k)
    tin = Kit(arts)
    ports(k, tin)
    for y, z in (lay.HOLES[0], lay.HOLES[1], lay.HOLES[2]):
        k.on(y, z).pan(3.0, 1.9)
    return [k.make("bits_board", m["inside"]), tin.make("bits_tin", m["alu"])]


# --- on the board ----------------------------------------------------------------------------------------------------


def processor(m, arts):
    """Two PowerPC 7455 with their third-level cache, supply of the core voltage at the hinge side."""
    y0, y1, z0, z1 = lay.CPU_CARD
    sz, sy = lay.STEP
    k = Kit(arts)
    h = lay.FACE - lay.CPU_X
    r = arts["inside"]["rects"]["cpucard"][0]
    k.on(0, 0, h)
    pts = [(y1, -z0), (y1, -z1), (sy, -z1), (sy, -sz - 5), (y0, -sz), (y0, -z0)]
    k.slab(pts, -1.6, 0.0, "pcbedge", _uv(r, y0, y1, z0, z1), "cpug")
    for z in (140.0, 174.0):
        k.on(100, z, h, 90).box(26, 26, 2.2, "ceramic", z=0.1, top="cpu")
        k.box(10.4, 11.4, 0.9, "die", z=2.3)
    for z in (132.0, 157.0, 182.0):
        k.on(68, z, h, 90).box(20, 14, 1.2, "chip", z=0.1, top="l3")
        k.on(68, z, h)
        gull(k, 14, 20, 15, 1.0, 1.1, False)
    for y in (112, 126, 140):  # switching transistors in two columns
        for z in (80, 97):
            k.on(y, z, h).box(6.6, 9.6, 2.3, "transistor", z=0.1, taper=0.2)
            for i in (-1, 0, 1):
                k.box(2.0, 0.9, 0.4, "pin", x=-4.0, y=2.3 * i, z=0.05)
    for z in (79.0, 107.0):  # chokes
        k.on(12.4, z, h).ring(5.0, 2.7, ("copper", "copper", "copper", "darkgreen"), 24)
    for i in range(6):
        k.on(34 + 7.4 * i, 114.0, h).box(5.8, 3.6, 2.6, "tant", z=0.05, taper=0.2)
    for y, z in ((90, 80), (90, 96), (74, 84), (52, 92), (40, 80)):
        k.on(y, z, h).box(7, 7, 1.2, "chip", z=0.1, taper=0.1)
    for y, z in ((144.0, 78.0), (144.0, 192.0), (30.0, 194.0)):
        k.on(y, z, h).pan(2.8, 1.8)
    k.on(*lay.at(*lay.CPU), h - 1.6).box(16.0, 39.0, 2.0, "white", z=-2.0, floor=True)  # its plug on the solder side
    return [k.make("bits_cpu", m["inside"])]


def stiffener(m, arts):
    """Black strip with a step, along the front edge of the processor card."""
    k = Kit(arts)
    sz, sy = lay.STEP
    y0, z0, z1 = lay.CPU_CARD[0], lay.CPU_CARD[2], lay.CPU_CARD[3]
    k.on(0, 0, 6.0)
    pts = [(y0 - 0.6, -z0), (y0 - 0.6, -sz - 1), (sy - 0.6, -sz - 6), (sy - 0.6, -z1), (sy - 9, -z1), (sy - 9, -sz - 10), (y0 - 9, -sz - 5), (y0 - 9, -z0)]  # fmt: skip
    k.slab(pts, 0.0, 6.4, "chip")
    a, b = y0 - 4.8, sy - 4.8
    for p, q, y in ((z0 + 2, sz - 4, a), (sz + 14, z1 - 14, b)):  # rib along the top
        k.on(y, (p + q) / 2, 12.4).box(3.4, q - p, 3.0, "socket", taper=0.4)
    for z, y in ((z0 + 8, a), (sz - 12, a), (z1 - 6, b)):
        k.on(y, z, 12.4).box(8.0, 7.0, 2.0, "chip", taper=0.3)
        k.tube([(2.4, 2.0), (2.4, 3.0), (1.6, 3.6)], "solder", "z", 10)
    return [k.make("bits_stiffener", m["inside"])]


def heat_sink(m, arts):
    """Close thin fins of dark metal between two end plates, on a bright base; red warning on the plate beside the memory."""
    k = Kit(arts)
    (y0, y1), (z0, z1), (foot, top, tip) = lay.SINK_Y, lay.SINK_Z, lay.SINK_X
    k.block(top, foot, y0, y1, z0, z1, "plated", 0.0)
    n = 38
    for i in range(n):  # fins run from front to rear, spaced from the hinge towards the memory
        z = z0 + 0.6 + (z1 - z0 - 1.2) * i / (n - 1)
        end = i in (0, n - 1)
        t = 1.1 if end else 0.5
        col = "finlight" if end else "fin"
        k.block(tip, top, y0, y1 - 27.0, z - t / 2, z + t / 2, col)
        k.block(tip, top - 27.0, y1 - 27.0, y1, z - t / 2, z + t / 2, col)  # stepped back over the ports
        if not end:  # bent edges catch the light
            k.block(tip - 0.12, tip, y0, y1, z - 0.5, z + 0.5, "finlight")
    k.axes((10.0, (y0 + y1) / 2 - 8, z1 + 0.05), Y, UP).label("hot", 26, 24)
    for y, z in ((y0 - 4.0, 93.0), (y0 - 4.0, z1 - 14)):  # screwed lugs
        k.block(foot - 1.8, foot, y - 3.6, y0 + 0.2, z - 5, z + 5, "plated")
        k.axes((foot - 1.8, y, z), Y, (0, 0, -1)).pan(3.2, 2.2)
    k.block(foot - 7.0, foot - 5.4, y1 - 4, y1 + 5.4, 120.0, 150.0, "steelgrey")  # clamp at the rear
    for z in (127.0, 143.0):
        k.axes((foot - 7.0, y1 + 1.0, z), Y, (0, 0, -1)).pan(2.8, 2.0)
    return [k.make("bits_sink", m["inside"])]


def memory(m, arts):
    """Two 256 MB modules, in the second and the fourth socket."""
    k = Kit(arts)
    w, h = 133.35 / 2, 31.75
    pts = [(-w, 0), (w, 0), (w, 16), (w - 2, 17), (w - 2, 19), (w, 20), (w, h), (-w, h), (-w, 20), (-w + 2, 19), (-w + 2, 17), (-w, 16)]  # fmt: skip
    for p in (lay.DIMM[1], lay.DIMM[3]):
        y, z = lay.at(*p)
        for turn in (1, -1):
            k.axes((lay.FACE - 4.6, y, z), (0, turn, 0), UP)
            if turn > 0:
                k.slab(pts, -0.6, 0.6, "ramg")
            keep = k.m.copy()
            for i in range(92):
                x = -w + 3.2 + 1.27 * i + (6.0 if i > 51 else 0)
                if x < w - 3:
                    f = [(x - 0.42, 0.3, 0.63), (x + 0.42, 0.3, 0.63), (x + 0.42, 3.0, 0.63), (x - 0.42, 3.0, 0.63)]
                    k.quad(f, (*k.uv["gold"], *k.uv["gold"]))
            if turn < 0:
                k.label("rlabel", 40, 9, x=0, y=20, z=0.66)
                continue
            for i in range(8):
                k.m = keep @ Matrix.Translation((-55.0 + 14.4 * i + (8 if i > 3 else 0), 17.6, 0.62))
                k.box(10.2, 18.4, 1.0, "chip", z=0.1, taper=0.12)
                k.m = k.m @ Matrix.Rotation(math.pi / 2, 4, "Z")
                k.label("sdram", 18.4, 10.2, z=1.12)
            for i in range(10):
                k.m = keep @ Matrix.Translation((-50 + 11.0 * i, 5.0, 0.62))
                k.box(1.8, 1.0, 0.7, "mlcc")
    return [k.make("bits_ram", m["inside"])]


def modem(m, arts):
    """56K modem: green card, its rear half under a black sheet with a white label."""
    y0, y1, z0, z1 = lay.MODEM
    yc, zc, h = (y0 + y1) / 2, (z0 + z1) / 2, 9.0
    k = Kit(arts)
    k.on(yc, zc, h).box(y1 - y0, z1 - z0, 1.4, "modemg", floor=True)
    k.on(yc, z0 + 14, h + 1.4).box(y1 - y0 - 2, 29.0, 5.4, "chip", taper=0.4)
    k.axes((lay.FACE - h - 6.86, yc, z0 + 21.0), Y, (0, 0, -1)).label("modem", 40, 7.6)
    k.on(yc - 9, z1 - 17, h + 1.4).box(18, 13, 1.6, "chip", z=0.1, top="agerewhite", taper=0.2)
    for i in range(24):
        w = 1.8 if i % 3 else 3.4
        k.on(y0 + 5 + (i * 11.3) % 48, z1 - 4 - (i * 7.7) % 24, h + 1.4).box(w, w * 0.6, 1.0, ("mlcc", "chip", "tant")[i % 3])  # fmt: skip
    k.on(y0 + 10, z1 - 12, h + 1.4).tube([(3.2, 0), (3.2, 2.4)], "white", "z", 14)
    for y, z in ((y1 - 6, z0 + 8), (y0 + 8, z0 + 26)):
        k.on(y, z, h + 6.8).pan(3.0, 1.8)
    k.on(lay.at(*lay.CARD_PLUG)[0], zc - 3, 5.4).box(6.4, 42.0, 3.6, "bluegrey", floor=True)
    return [k.make("bits_modem", m["inside"])]


def battery(m, arts):
    k = Kit(arts)
    k.px(*lay.BATTERY, 9.8)
    prof = [(6.9, -12.4), (7.2, -12.0), (7.2, 11.6), (4.2, 12.0, "pin"), (3.0, 12.1, "pin"), (3.0, 12.8, "pin")]
    k.tube(prof, "batt", "x", 20, "battery")
    return [k.make("bits_battery", m["inside"])]


def graphics(m, arts):
    """ATI Radeon 9000 Pro in the AGP slot: the chip under its black heat sink looks to the hinge. That side is ESTIMATED."""
    y0, y1, x0, x1 = lay.CARD
    z = 262.4
    k = Kit(arts)
    k.axes((0, 0, z), Y, UP)
    a0, a1 = 3.0, 73.6  # contact edge
    low = -76.0
    pts = [(y0, -x1), (a0, -x1), (a0, low + 1), (a0 + 1, low), (a1 - 1, low), (a1, low + 1), (a1, -x1), (y1 - 14, -x1), (y1 - 14, -x1 - 4), (y1, -x1 - 4), (y1, -x0), (y0, -x0)]  # fmt: skip
    r = arts["inside"]["rects"]

    def face(rect):
        u0, v0, u1, v1 = rect
        return lambda q: (u0 + (u1 - u0) * (q[0] - y0) / (y1 - y0), max(v0 + 0.001, v0 + (v1 - v0) * (q[1] + x1) / (x1 - x0)))  # fmt: skip

    k.slab(pts, -0.8, 0.8, "pcbedge", face(r["cardback"][0]), face(r["cardfront"][0]))
    for i in range(66):
        y = a0 + 2.6 + i
        for s in (-1, 1):
            f = [(y - 0.34, low + 0.8, 0.84 * s), (y + 0.34, low + 0.8, 0.84 * s), (y + 0.34, low + 8, 0.84 * s), (y - 0.34, low + 8, 0.84 * s)]  # fmt: skip
            k.quad(f if s > 0 else f[::-1], (*k.uv["gold"], *k.uv["gold"]))
    k.axes((0, 0, z - 0.8), (0, -1, 0), UP)
    keep = k.m.copy()

    def put(y, x):
        k.m = keep @ Matrix.Translation((-y, -x, 0))
        return k

    put(84, 26).box(31, 31, 2.0, "chip", z=0.1)
    put(84, 26).box(40, 40, 1.6, "chip", z=2.1)
    for i in range(9):
        put(84 - 18.6 + 4.65 * i, 26).box(1.0, 40, 8.0, "chip", z=3.7)
    for y, x in ((38, 4), (38, 40), (118, -8), (84, -10)):
        put(y, x).box(20, 14, 1.2, "chip", z=0.1)
        gull(k, 20, 14, 12, 1.0, 1.1, False)
    for y, x, d in ((14, -10, 8), (24, -10, 8), (132, -12, 8), (142, -12, 8), (12, 50, 6.3), (128, 48, 6.3)):
        put(y, x).tube([(d / 2, 0.2), (d / 2, 5.6), (d * 0.45, 6.0, "can")], "can", "z", 12)
    put(150, 45).box(15, 35, 10.0, "cream", z=0.1, taper=0.4)  # bodies of the ADC and the DVI socket
    put(150, 1).box(15, 38, 10.0, "white", z=0.1, taper=0.4)
    return [k.make("bits_card", m["inside"])]


__all__ = ["UNIT", "Kit", "smooth"]
