"""Main board of the Power Mac G4 (Gigabit Ethernet, 820-1153-A) and all that is plugged into it: processor card with its
heat sink, memory, graphics card, modem, battery. Places: g4_layout.py; sources: g4.sources.md, "Inside".
"""

import math

import bits
import geo

from machines import g4_layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

UNIT = (285, 70, 0)


def smooth(pts, n):
    """Catmull-Rom line through points."""
    p = [geo.Vector(q) for q in pts]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, p[-1]]


class Kit(bits.Kit):
    """bits.Kit in the tower's frame: at() takes its x, y, z; on() stands the next parts on the main board, their own
    x along +y, y towards the hinge, z away from the board."""

    def __init__(self, arts, uv=None):
        super().__init__(uv or arts["inside"]["uv"], arts["inside"]["rects"])
        self.base = Matrix.Translation(UNIT)
        self.m = self.base.copy()

    def at(self, x=0, y=0, z=0, rz=0.0, ry=0.0, rx=0.0):
        super().at(x, y, z, rz, ry, rx)
        self.m = self.base @ self.m
        return self

    def axes(self, at, right, up):
        """Frame with its own x and y along `right` and `up`, z towards the reader."""
        r, u = geo.Vector(right), geo.Vector(up)
        n = r.cross(u)
        self.m = self.base @ Matrix([[r[i], u[i], n[i], at[i]] for i in range(3)] + [[0, 0, 0, 1]])
        return self

    def on(self, y, z, h=0.0, turn=0.0):
        self.axes((lay.FACE - h, y, z), (0, 1, 0), (0, 0, -1))
        if turn:
            self.m = self.m @ Matrix.Rotation(math.radians(turn), 4, "Z")
        return self

    def block(self, x0, x1, y0, y1, z0, z1, col, r=0.0):
        """Closed box between tower coordinates."""
        self.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, floor=True, taper=r)
        return self

    def pic(self, name, at, right, up, w, h):
        self.axes(at, right, up).label(name, w, h)
        return self

    def slab(self, pts, z0, z1, side, top=None, low=None):
        """Plate of any outline in the present frame; `top` and `low` are colours or functions point -> uv."""
        n = len(pts)
        if sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(n)) < 0:
            pts = pts[::-1]
        a, b = self._add([(x, y, z0) for x, y in pts]), self._add([(x, y, z1) for x, y in pts])

        def paint(c):
            return [c(q) for q in pts] if callable(c) else c or side

        for i in range(n):
            j = (i + 1) % n
            self.poly([a + i, a + j, b + j, b + i], side)
        self.poly([b + i for i in range(n)], paint(top))
        back = paint(low)
        self.poly([a + i for i in reversed(range(n))], back if isinstance(back, str) else back[::-1])

    def ribbon(self, pts, w, side, n=5, col="ribbon", t=0.8):
        """Flat cable through points, w wide along `side`, painted on both faces."""
        self.at()
        path, half = smooth(pts, n), geo.Vector(side).normalized() * (w / 2)
        u0, v0, u1, v1 = self.rects[col][0] if col in self.rects else (*self.uv[col], *self.uv[col])
        u = (u0 + u1) / 2
        for lift in (0.0, t):
            rows = []
            for i, p in enumerate(path):
                d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                out = d.cross(half).normalized() * lift
                rows.append(self._add([p - half + out, p + half + out]))
            for a, b in zip(rows, rows[1:], strict=False):
                q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q[::-1] if lift else q, uv[::-1] if lift else uv)  # both faces look outwards
        return self

    def lead(self, pts, r, col, n=5, per=4):
        self.at().wire(smooth(pts, per), r, col, n)

    def pan(self, r=3.2, h=2.0):
        """Pan-head screw with a cross, standing up."""
        self.tube([(r, 0), (r, h * 0.55), (r * 0.62, h)], "solder", "z", 12)
        for w, d in ((r * 1.0, 0.6), (0.6, r * 1.0)):
            self.box(w, d, 0.05, "shade", z=h)


# --- the board ----------------------------------------------------------------------------------------


def _uv(rect, y0, y1, z0, z1, mirror=False):
    """uv of a board point given in the frame of on(): x = y, y = -z."""
    u0, v0, u1, v1 = rect

    def at(q):
        s = (q[0] - y0) / (y1 - y0)
        s = 1 - s if mirror else s
        return u0 + (u1 - u0) * s, v0 + (v1 - v0) * (z1 + q[1]) / (z1 - z0)

    return at


def gull(k, w, d, n, reach, h, both=True):
    """Bent leads of a flat package, n a side: along y sides, and along x sides if `both`."""
    for turn in (0, 90) if both else (0,):
        a, b = (w, d) if not turn else (d, w)
        for s in (-1, 1):
            for i in range(n):
                y = -b / 2 + b * (i + 0.5) / n
                q = b / n * 0.28
                p = [
                    (s * a / 2, h * 0.55),
                    (s * (a / 2 + reach * 0.45), h * 0.55),
                    (s * (a / 2 + reach * 0.55), 0.12),
                    (s * (a / 2 + reach), 0.12),
                ]
                rows = []
                for x, z in p:
                    pts = [(x, y - q, z), (x, y + q, z)] if not turn else [(y + q, x, z), (y - q, x, z)]
                    rows.append(k._add(pts))
                for r0, r1 in zip(rows, rows[1:], strict=False):
                    f = [r0, r0 + 1, r1 + 1, r1]
                    k.poly(f[::-1] if s > 0 else f, "pin")


def latch(k, s):
    """Ivory ejector of a memory socket, standing at its end; s is the side."""
    k.box(6.6, 5.4, 12.0, "ivory", x=s * 73.2, z=2)
    k.box(8.8, 5.4, 5.0, "ivory", x=s * 74.6, z=14.0, taper=0.6)
    k.box(3.4, 3.0, 4.0, "ivory", x=s * 69.6, z=11.0)


def chips(k):
    for y, z, a, name in lay.QUADS:
        k.on(y, z).box(a, a, 1.4, "chip", z=0.12, top=name, taper=0.15)
        gull(k, a, a, 16, 1.1, 1.2)
    for y, z, w, d, h, way, name in lay.DUALS:
        k.on(y, z)
        k.box(w, d, h, "chip" if name != "mag" else "bead", z=0.15, top=name or "chip", taper=0.15)
        n = max(4, round((d if way == "y" else w) / 1.27))
        if way == "y":
            gull(k, w, d, n, 1.2, h, False)
        else:
            k.on(y, z, 0, 90)
            gull(k, d, w, n, 1.0, h, False)
    y, z = lay.GIGABIT
    k.on(y, z).box(27, 27, 2.2, "chip", z=0.4)
    k.box(26.4, 31.4, 2.6, "can", z=2.6)
    for i in range(5):
        for j in range(5):
            k.box(3.0, 3.2, 8.6, "can", x=-11.4 + 5.7 * i, y=-13.4 + 6.7 * j, z=5.2, taper=0.25)


def small(k):
    for y, z, dia, h, name in lay.CANS:
        k.on(y, z).box(dia + 0.6, dia + 0.6, 1.2, "socket", z=0.1)
        r = dia / 2
        k.tube(
            [(r * 0.98, 1.2), (r, 1.6), (r * 0.94, 2.4), (r, 3.2), (r, h - 0.4), (r * 0.9, h, "can")], "can", "z", 16
        )
        if name:
            k.label(name, r * 1.24, r * 1.24, z=h + 0.03)
        else:
            k.quad(
                [
                    (-r * 0.8, r * 0.3, h + 0.03),
                    (r * 0.8, r * 0.3, h + 0.03),
                    (r * 0.42, r * 0.76, h + 0.03),
                    (-r * 0.42, r * 0.76, h + 0.03),
                ],
                (*k.uv["wblue"], *k.uv["wblue"]),
            )
    for y, z, w, d in lay.CRYSTALS:
        k.on(y, z)
        pts = [(x, v) for x, v in geo.rrect(w, d, d / 2 - 0.05, 4)]
        k.slab(pts, 0.4, 3.4, "crystal")
    y, z, w, d = lay.OSCILLATOR
    k.on(y, z).box(w, d, 1.8, "brass", z=0.1, taper=0.2)
    for y, z, w, d, h, name in lay.COILS:
        k.on(y, z).box(w, d, h, "bead", z=0.1, top=name or "bead", taper=0.4)
    y, z, dia = lay.ROUND_COIL
    k.on(y, z).tube([(dia / 2, 0.2), (dia / 2, 4.2), (dia / 2 - 0.6, 4.8)], "bead", "z", 14)
    for y, z, turn in lay.POWERPAKS:
        k.on(y, z, 0, -turn).box(8.8, 10.0, 4.2, "transistor", x=1.0, z=0.3, taper=0.3)
        k.box(2.0, 10.0, 1.4, "pin", x=-4.6, z=0.2)
        for i in range(5):
            k.wire(
                [
                    (5.2, -3.4 + 1.7 * i, 2.4),
                    (7.4, -3.4 + 1.7 * i, 2.4),
                    (8.4, -3.4 + 1.7 * i, 0.3),
                    (11.0, -3.4 + 1.7 * i, 0.3),
                ],
                0.42,
            )
    y, z = lay.SMALLPAK
    k.on(y, z).box(6.4, 6.0, 2.2, "transistor", z=0.2, taper=0.2)
    k.box(5.0, 1.8, 0.6, "pin", y=-3.8, z=0.1)
    for y, z, w, d, h, col in lay.BLOCKS:
        k.on(y, z).box(w, d, h, col, z=0.05, taper=0.12)
        if col in ("mlcc", "tant", "fuse", "chip"):
            for s in (-1, 1):
                if w > d:
                    k.box(w * 0.16, d + 0.1, h + 0.05, "solder", x=s * w * 0.46, z=0.04)
                else:
                    k.box(w + 0.1, d * 0.16, h + 0.05, "solder", y=s * d * 0.46, z=0.04)


def sockets(k):
    for z in lay.DIMM_Z:
        k.on(lay.DIMM_Y, z)
        a, w, h = 140.0, 7.6, 10.4
        k.box(a, w, h, "socket", z=0.2, top="dimm")
        for s in (-1, 1):
            k.box(7.0, w, 3.6, "socket", x=s * 73.4, z=0.2)
            latch(k, s)
    for z in lay.PCI_Z:
        k.on(lay.PCI_Y, z).box(128.0, 8.6, 11.0, "pci", z=0.2, top="pci")
    k.on(lay.AGP_Y, lay.AGP_Z).box(73.0, 8.6, 12.4, "agp", z=0.2, top="agp")
    # power inlet: two rows of eleven, their mouths hidden by the plug
    y, z = lay.POWER
    k.on(y, z).box(50.2, 9.8, 12.6, "ivory", z=0.2, top="powerplug")
    k.box(6.0, 2.0, 5.0, "ivory", y=-5.6, z=8)
    # disk header and the header of the front panel's ribbon
    for (y, z), a in ((lay.IDE_DISK, 57.0), (lay.PANEL, 17.0)):
        k.on(y, z).box(a, 9.0, 1.6, "socket", z=0.2)
        for s in (-1, 1):
            k.box(a, 1.0, 7.6, "socket", y=s * 4.0, z=1.8)
            k.box(1.0, 7.0, 7.6, "socket", x=s * (a / 2 - 0.5), z=1.8)
        n = round((a - 6) / 2.54)
        for i in range(n):
            for q in (-1.27, 1.27):
                k.box(0.6, 0.6, 5.6, "gold", x=(i - (n - 1) / 2) * 2.54, y=q, z=1.8)
    # optical header, lying: its mouth looks to the front
    y, z = lay.IDE_OPT
    k.on(y, z).box(8.0, 57.0, 8.6, "socket", z=0.3)
    # AirPort edge connector and speaker header
    y, z = lay.AIRPORT
    k.on(y, z).box(12.0, 33.0, 5.6, "socket", z=0.2, taper=0.4)
    for i in range(26):
        k.box(3.0, 0.5, 0.3, "pin", x=7.4, y=-15.0 + 1.2 * i, z=0.15)
    y, z = lay.SPEAK
    k.on(y, z).box(15.0, 7.0, 7.0, "ivory", z=0.2, taper=0.3)
    # battery holder with its two clips
    y, z = lay.BATTERY
    k.on(y, z).box(30.0, 13.4, 2.6, "socket", z=0.2)
    for s in (-1, 1):
        k.box(3.2, 13.4, 14.4, "socket", x=s * 15.4, z=0.2)
        k.box(0.5, 6.0, 9.0, "pin", x=s * 13.4, z=3)
    # modem connector under its card, processor connector under the processor card
    k.on(lay.MODEM[0] + 13.0, lay.MODEM[1] + 2.0).box(5.6, 26.0, 5.0, "cream", z=0.2)
    y0, y1, z0, z1 = lay.CPU_CARD
    k.on((y0 + y1) / 2 - 4, z1 - 11).box(66.0, 9.0, 6.2, "ivory", z=0.2)
    for y in (y0 + 8, y1 - 8):  # posts of the processor card
        for z in (z0 + 7, z1 - 7):
            k.on(y, z).tube([(2.6, 0.1), (2.6, 6.4)], "plate", "z", 10)


PLATE = 180.2  # back of the port plate: the tin cans of the sockets reach it


def shell(k, x0, x1, y0, deep, z0, z1, col):
    """Tin can of a socket: closed up to `deep`, where the mouth of the closed machine begins, then four walls to the plate."""
    k.block(x0, x1, y0, deep, z0, z1, col, 0.0)
    for w in ((x0, x0 + 0.4, z0, z1), (x1 - 0.4, x1, z0, z1), (x0, x1, z0, z0 + 0.4), (x0, x1, z1 - 0.4, z1)):
        k.block(*w[:2], deep, PLATE, *w[2:], col)


def rear_shells(k, tin):
    """Bodies of the rear sockets on the board; their mouths come from the closed machine. `tin` takes the bright ones."""
    x = lay.FACE - 0.2
    for z in (331.7, 314.1):  # FireWire: duller, the back folded in with tabs
        shell(k, 62.4, x, 161.5, 175.8, z - 5.9, z + 5.9, "steelgrey")
        k.block(61.9, 62.4, 164.0, 172.0, z - 4.2, z + 4.2, "pin")
        for s in (-1, 1):
            k.block(64.0, 74.0, 160.7, 161.5, z + s * 3.2 - 1.5, z + s * 3.2 + 1.5, "pin")
            k.block(66.0, 72.0, 166.0, 172.0, z + s * 6.1 - 0.4, z + s * 6.1 + 0.4, "pin")
    shell(tin, 61.0, x, 158.5, 170.4, 279.0, 295.6, "can")  # Ethernet
    for z in (283.2, 291.4):
        k.block(60.6, 61.1, 170.0, 178.6, z - 1.6, z + 1.6, "shade")
        tin.block(60.2, 60.6, 171.0, 180.0, z - 1.1, z + 1.1, "can")
    shell(tin, 57.8, x, 160.5, 175.0, 241.6, 258.4, "can")  # two USB sockets, one above the other
    for z in (245.6, 254.4):  # spring fingers in their slots
        k.block(57.5, 57.9, 168.0, 178.4, z - 1.7, z + 1.7, "shade")
        tin.block(57.0, 57.5, 169.4, 179.4, z - 1.1, z + 1.1, "can")
    for q in (62.6, 71.2):
        k.block(q - 1.6, q + 1.6, 168.0, 178.4, 241.3, 241.7, "shade")
        tin.block(q - 1.0, q + 1.0, 169.4, 179.4, 240.9, 241.3, "can")
    k.block(62.0, x, 160.0, PLATE, 211.5, 239.5, "chip", 0.3)  # two audio jacks in one shield
    tin.block(61.2, 62.0, 161.0, PLATE, 212.0, 239.0, "can")


def main_board(m, arts):
    k = Kit(arts)
    k.axes((lay.FACE, 0, 0), (0, 1, 0), (0, 0, -1))
    from machines import g4_inart as ia  # sizes of the pictures only

    r = arts["inside"]["rects"]
    size = (ia.Y0, ia.Y1, ia.Z0, ia.Z1)
    pts = [(y, -z) for y, z in lay.OUTLINE]
    k.slab(pts, -lay.THICK, 0.0, "pcbedge", _uv(r["board"][0], *size), _uv(r["back"][0], *size, True))
    chips(k)
    small(k)
    sockets(k)
    tin = Kit(arts)
    rear_shells(k, tin)
    for y, z in ((94.5, 341.0), (169.0, 343.0), (-60.3, 99.4), (-44.5, 131.0)):
        k.on(y, z).pan(3.0, 1.9)
    return [k.make("bits_board", m["inside"]), tin.make("bits_tin", m["alu"])]


# --- on the board ----------------------------------------------------------------------------------------


def processor(m, arts):
    y0, y1, z0, z1 = lay.CPU_CARD
    k = Kit(arts)
    h = lay.FACE - lay.CPU_X
    k.on((y0 + y1) / 2, (z0 + z1) / 2, h).box(y1 - y0, z1 - z0, 1.6, "cpug", z=-1.6, floor=True)
    k.box(y1 - y0 - 3, 0.9, 0.04, "gold", y=-(z1 - z0) / 2 + 1.4, z=0.01)
    mz = 226.0
    k.on(-15, mz, h).box(25, 25, 2.6, "ceramic", z=0.1, top="cpu")
    k.box(8.6, 10.4, 0.9, "die", z=2.7)
    for y in (16.5, -46):
        k.on(y, mz + 8, h).box(14, 20, 1.2, "chip", z=0.1, top="sram")
        gull(k, 14, 20, 12, 1.0, 1.2, False)
    for i in range(26):
        k.on(y0 + 5 + 3.3 * i, z1 - 6.4 - (i % 3) * 0.6, h).box(1.7, 1.0, 0.8, "mlcc" if i % 3 else "chip")
    for i in range(7):
        k.on(4 + 4.4 * i, z1 - 3.6, h).box(2.4, 1.7, 1.2, "solder")
    for i in range(14):
        k.on(-29 + (i % 2) * 28, mz - 12 + 1.8 * i, h).box(1.6, 0.9, 0.7, "mlcc")
    k.on(-34, 192, h).box(9, 9, 1.4, "chip")
    k.on(-10, 192, h).box(11, 9, 5.0, "bead", taper=0.4)
    for y in (6, 16):
        k.on(y, 192, h).tube([(3.6, 0), (3.6, 5.6), (3.2, 6.0, "can")], "can", "z", 12)
    for y in (y0 + 8, y1 - 8):
        for z in (z0 + 7, z1 - 7):
            k.on(y, z, h).tube([(2.6, 0), (2.6, lay.CPU_X - lay.SINK_BASE[0] - 0.1)], "nylon", "z", 10)
    # its plug on the solder side
    k.on((y0 + y1) / 2 - 4, z1 - 11, h - 1.6).box(64.0, 6.0, 2.0, "ivory", z=-2.0, floor=True)
    return k.make("bits_cpu", m["inside"])


def heat_sink(m, arts):
    """Extruded aluminium: three groups of three columns, six tall rows, half a row, low ridges; two steel clips."""
    k = Kit(arts)
    (y0, y1), (z0, z1), (x1, x0) = lay.SINK_Y, lay.SINK_Z, lay.SINK_BASE
    k.block(x0, x1, y0, y1, z0, z1, "can")
    for a, b in lay.SINK_GROUPS:
        w = (b - a - 2 * 1.9) / 3
        for z, tip in lay.SINK_ROWS:
            for i in range(3):
                y = a + w / 2 + i * (w + 1.9)
                k.axes((x0, y, z), (0, 1, 0), (0, 0, -1)).box(w, 2.3, x0 - tip, "can", taper=0.25)
        for z in lay.SINK_RIDGES:
            k.axes((x0, (a + b) / 2, z), (0, 1, 0), (0, 0, -1)).box(b - a, 2.0, 1.7, "can", taper=0.3)
    sink = k.make("bits_sink", m["alu"])
    c = Kit(arts)
    for i in (0, 1):
        y = (lay.SINK_GROUPS[i][1] + lay.SINK_GROUPS[i + 1][0]) / 2
        c.block(x0 - 1.3, x0 - 0.1, y - 2.2, y + 2.2, z0 - 1.0, z1 + 1.4, "pin")
        c.block(x0 - 1.3, 74.2, y - 2.2, y + 2.2, z1 + 0.6, z1 + 1.8, "pin")
        c.block(x0 - 1.3, 74.2, y - 2.2, y + 2.2, z0 - 1.6, z0 - 0.4, "pin")
        c.block(72.6, 74.2, y - 2.2, y + 2.2, z1 - 1.2, z1 + 1.8, "pin")
    return [sink, c.make("bits_clips", m["steel"])]


def memory(m, arts):
    """64 MB module in the socket beside the processor: eight chips, notches, gold contacts."""
    k = Kit(arts)
    y, z = lay.DIMM_Y, lay.DIMM_Z[0]
    k.axes(
        (lay.FACE - 5.4, y, z), (0, 1, 0), (-1, 0, 0)
    )  # its own y stands up from the board, z looks away from the hinge
    if (k.m.to_3x3() @ geo.Vector((0, 0, 1))).z < 0:
        k.axes((lay.FACE - 5.4, y, z), (0, -1, 0), (-1, 0, 0))
    w, h = 133.35 / 2, 33.2
    pts = [
        (-w, 0),
        (w, 0),
        (w, 16),
        (w - 2, 17),
        (w - 2, 19),
        (w, 20),
        (w, h),
        (-w, h),
        (-w, 20),
        (-w + 2, 19),
        (-w + 2, 17),
        (-w, 16),
    ]
    k.slab(pts, -0.6, 0.6, "ramg")
    for s in (-1, 1):
        for i in range(84):
            x = -w + 3.4 + 1.27 * i + (6.35 if i > 9 else 0) + (6.35 if i > 49 else 0) + (0 if i < 83 else 0)
            if x > w - 3:
                break
            q = 0.63 * s
            f = [(x - 0.42, 0.3, q), (x + 0.42, 0.3, q), (x + 0.42, 3.2, q), (x - 0.42, 3.2, q)]
            k.quad(f if s > 0 else f[::-1], (*k.uv["gold"], *k.uv["gold"]))
    keep = k.m.copy()
    for i in range(8):
        x = -54.5 + 14.6 * i + (7 if i > 3 else 0)
        k.m = keep @ Matrix.Translation((x, 18.4, 0.62))
        k.box(10.2, 22.2, 1.1, "chip", z=0.1, taper=0.15)
        k.m = k.m @ Matrix.Rotation(math.pi / 2, 4, "Z")
        k.label("sdram", 22.2, 10.2, z=1.22)
        for j in range(20):
            for s in (-1, 1):
                k.box(0.4, 1.0, 0.2, "pin", x=-10.4 + 1.1 * j, y=s * 5.5, z=0.02)
    for i in range(10):
        k.m = keep @ Matrix.Translation((-50 + 11.4 * i, 5.0, 0.62))
        k.box(1.8, 1.0, 0.7, "mlcc")
    return k.make("bits_ram", m["inside"])


def modem(m, arts):
    y, z = lay.MODEM
    k = Kit(arts)
    k.on(y, z, 5.6).box(34.0, 31.0, 1.4, "modemg", floor=True)
    k.on(y + 0.5, z + 5.5, 7.0).box(24.0, 17.0, 1.5, "chip", z=0.1, top="chip")
    gull(k, 24, 17, 17, 1.2, 1.4)
    k.label("agere", 22.0, 11.0, z=1.64)
    for i in range(16):
        k.on(y - 13 + (i * 7.3) % 27, z - 13.5 + (i % 3) * 3.0, 7.0).box(1.8, 1.1, 0.9, "mlcc" if i % 2 else "solder")
    k.on(y + 13.0, z + 2.0, 5.0).box(5.0, 22.0, 0.6, "cream", floor=True)
    return k.make("bits_modem", m["inside"])


def battery(m, arts):
    """3.6 V half-AA lithium cell lying in its holder."""
    k = Kit(arts)
    k.on(*lay.BATTERY, 10.0)
    k.tube(
        [(6.9, -12.4), (7.2, -12.0), (7.2, 11.6), (4.2, 12.0, "pin"), (3.0, 12.1, "pin"), (3.0, 12.9, "pin")],
        "batt",
        "x",
        20,
        "battery",
    )
    return k.make("bits_battery", m["inside"])


def graphics(m, arts):
    """ATI Rage 128 Pro: solder side to the memory, parts to the hinge. The parts' side is ESTIMATED."""
    y0, y1, x0, x1 = lay.CARD
    z = lay.AGP_Z
    k = Kit(arts)
    k.axes((0, 0, z), (0, 1, 0), (-1, 0, 0))
    if (k.m.to_3x3() @ geo.Vector((0, 0, 1))).z < 0:
        raise ValueError("card is mirrored")
    r = arts["inside"]["rects"]
    pts = [
        (y0, -x1),
        (43.6, -x1),
        (43.6, -72.5),
        (45.0, -73.4),
        (114.0, -73.4),
        (115.4, -72.5),
        (115.4, -x1),
        (y1 - 12, -x1),
        (y1 - 12, -x1 - 4.5),
        (y1, -x1 - 4.5),
        (y1, -x0),
        (y0, -x0),
    ]

    def face(rect, mirror):
        u0, v0, u1, v1 = rect

        def at(q):
            s = (q[0] - y0) / (y1 - y0)
            return u0 + (u1 - u0) * (1 - s if mirror else s), max(v0 + 0.002, v0 + (v1 - v0) * (q[1] + x1) / (x1 - x0))

        return at

    k.slab(pts, -0.8, 0.8, "pcbedge", face(r["cardback"][0], False), face(r["cardfront"][0], True))
    for i in range(66):  # contacts of the AGP edge
        y = 46.4 + i * 1.0
        for s in (-1, 1):
            f = [
                (y - 0.34, -72.6, 0.84 * s),
                (y + 0.34, -72.6, 0.84 * s),
                (y + 0.34, -65.0, 0.84 * s),
                (y - 0.34, -65.0, 0.84 * s),
            ]
            k.quad(f if s > 0 else f[::-1], (*k.uv["gold"], *k.uv["gold"]))
    # the side with the parts looks to the hinge: own x along -y
    k.axes((0, 0, z - 0.8), (0, -1, 0), (-1, 0, 0))
    keep = k.m.copy()

    def put(y, x):
        k.m = keep @ Matrix.Translation((-y, -x, 0))
        return k

    put(78, 24).box(27, 27, 2.4, "chip", z=0.1, top="rage")
    for y, x in ((40, 2), (40, 28), (62, -10), (92, -10)):
        put(y, x).box(20, 14, 1.2, "chip", z=0.1, top="chip")
        gull(k, 20, 14, 14, 1.0, 1.2, False)
    for y, x, d in ((112, 8, 6.3), (112, 20, 6.3), (120, 34, 8.0), (28, 48, 6.3), (134, 50, 6.3)):
        put(y, x).tube([(d / 2, 0.2), (d / 2, 5.4), (d * 0.45, 5.8, "can")], "can", "z", 14)
    put(108, 44).box(9, 10, 4, "transistor", taper=0.3)
    put(125, 12).box(10, 4.4, 3.2, "crystal", taper=0.3)
    put(155, 42).box(17, 34, 11.0, "cream", z=0.1, taper=0.4)  # bodies of the two sockets
    put(157, 2).box(14, 31, 11.5, "pin", z=0.1, taper=0.4)
    for y, x in ((156.8, -17.0), (156.8, 60.5)):
        k.axes((x, y, z + 0.8), (0, 1, 0), (-1, 0, 0)).pan(3.0, 1.9)
        k.axes((x, y, z - 0.8), (0, -1, 0), (-1, 0, 0)).box(8, 9, 1.0, "pin")
    k.block(-28.0, -26.9, 151, 166, 156.5, 178.5, "steelgrey")  # bent end of the bracket with its screw
    k.axes((-28.0, 158.5, 169.0), (0, 1, 0), (0, 0, -1)).pan(3.2, 2.0)
    return k.make("bits_card", m["inside"])
