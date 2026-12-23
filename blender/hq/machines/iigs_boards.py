"""Boards of the Apple IIGS: main board 607-0173-A, memory expansion card.

Places come from iigs_layout.py, prints from iigs_inart.py. ESTIMATES: heights of the small parts, the bodies of the
rear connectors below their steel strip, everything on the solder sides.
"""

import math

import bits
import geo
from machines import iigs_layout as lay

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

Z = lay.BZ
# columns: where a card's own x (along it), y (up) and z (parts side) point in the machine
UPRIGHT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))


class Kit(bits.Kit):
    """bits.Kit in a frame of its own."""

    def __init__(self, arts, origin=(0, 0, 0), axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        super().__init__(arts["inside"]["patch"], arts["inside"]["rects"])
        self.frame = Matrix([[*r, o] for r, o in zip(axes, origin, strict=True)] + [[0, 0, 0, 1]])
        self.m = self.frame.copy()

    def at(self, x=0, y=0, z=0, rz=0.0, ry=0.0, rx=0.0):
        super().at(x, y, z, rz, ry, rx)
        self.m = self.frame @ self.m
        return self

    def on(self, p, z=Z, rz=0.0):
        """Middle of a part given in pixels of the board photo."""
        return self.at(*lay.mm(*p), z, rz)

    def elco(self, dia, h, col="cap", z=0.5):
        """Electrolytic capacitor on end: round aluminium top almost to the edge, the sleeve drawn over its rim."""
        r, n = dia / 2, 28 if dia > 10 else 16
        t = min(0.55, r * 0.14)  # sleeve seen from above
        self.tube(
            [
                (r * 0.93, z), (r, z + 0.5), (r * 0.94, z + dia * 0.12), (r, z + dia * 0.2), (r, h - 0.35), (r - 0.3, h),
                (r - t, h), (r - t - 0.05, h - 0.2, "captop"), (r - t - 0.4, h - 0.12, "captop"),
            ],
            col, "z", n,
        )  # fmt: skip
        if dia > 10:  # faint cross of the safety vent
            m = self.m.copy()
            for a in (0, 60, 120):
                self.m = m @ Matrix.Rotation(math.radians(a), 4, "Z")
                self.label_flat("canline", dia * 0.62, 0.3, 0, 0, h - 0.1)
            self.m = m

    def loose(self, pins, wide, label):
        """A chip as it leaves its socket: legs, but no socket."""
        self.box = lambda *a, **k: None
        self.dip(pins, wide, label, True)
        del self.box

    def socket(self, pins, wide):
        """Open frame socket: two rows of contacts and the bridges between them."""
        ln = pins * 1.27
        for s in (-1, 1):
            self.box(2.9, ln + 0.6, 3.6, "socket", x=s * wide / 2)
            for i in range(pins // 2):
                y = (i - (pins / 2 - 1) / 2) * 2.54
                self.label_flat("tin", 1.1, 0.9, s * wide / 2, y, 3.62)
        for y in (-ln / 2 + 1.2, 0, ln / 2 - 1.2):
            self.box(wide - 2.9, 2.0, 2.6, "socket", y=y)

    def label_flat(self, patch, w, h, x, y, z):
        u, v = self.uv[patch]
        self.quad(
            [
                (x - w / 2, y - h / 2, z),
                (x + w / 2, y - h / 2, z),
                (x + w / 2, y + h / 2, z),
                (x - w / 2, y + h / 2, z),
            ],
            (u, v, u, v),
        )

    def square(self, side, nx, ny, label, z=0.0, legs=True):
        """Plastic leaded chip carrier; its leads bend in under the body."""
        b = side / 2 - 0.3
        c = 1.1  # corner of pin 1 cut off
        out = [(-b, -b), (b, -b), (b, b), (-b + c, b), (-b, b - c)]
        rows = [(z + 0.5, 0.45), (z + 2.2, 0), (z + 4.2, 0.4)]
        n = self._add([(x * (1 - i / b), y * (1 - i / b), h) for h, i in rows for x, y in out])
        for k in (0, 5):
            for i in range(5):
                j = (i + 1) % 5
                self.poly([n + k + i, n + k + j, n + k + 5 + j, n + k + 5 + i], "chip")
        u0, v0, u1, v1 = self.rects[label][0]
        self.poly(
            [n + 10 + i for i in range(5)],
            [(u0 + (u1 - u0) * (x / b + 1) / 2, v0 + (v1 - v0) * (y / b + 1) / 2) for x, y in out],
        )
        self.poly([n + i for i in reversed(range(5))], "chip")
        if legs:
            for count, turn in ((nx, 0), (ny, 1)):
                for i in range(count):
                    q = (i - (count - 1) / 2) * 1.27
                    for s in (-1, 1):
                        x, y, w, d = (
                            (q, s * (side / 2 - 0.05), 0.7, 0.5) if not turn else (s * (side / 2 - 0.05), q, 0.5, 0.7)
                        )
                        self.box(w, d, 2.5, "tin", x, y, z)

    def flat(self, n, w, d, whole, label, h=2.2, both=False, m=0):
        """Surface mounted chip: n leads on the sides at +-x (gull wings), m more on the ends when `both`."""
        self.box(w, d, h - 0.2, "chip", z=0.2, top=label, taper=0.12)
        pitch = 1.27 if not both else 0.65
        for count, turn in ((n, 0), *(((m, 1),) if both else ())):
            for i in range(count):
                q = (i - (count - 1) / 2) * pitch
                for s in (-1, 1):
                    r = pitch * 0.17
                    side = (w if not turn else d) / 2
                    e = side + (whole - w) / 2
                    path = [
                        (side - 0.1, h * 0.55),
                        (side + (e - side) * 0.4, h * 0.55),
                        (side + (e - side) * 0.55, 0.14),
                        (e, 0.14),
                    ]
                    for (a, za), (b, zb) in zip(path, path[1:], strict=False):
                        p = [(s * a, q - r, za), (s * b, q - r, zb), (s * b, q + r, zb), (s * a, q + r, za)]
                        p = p if not turn else [(y, x, z) for x, y, z in p][::-1]
                        k = self._add(p if s > 0 else p[::-1])
                        self.poly([k, k + 1, k + 2, k + 3], "tin")

    def edge_socket(self, length, height, count, wide=lay.SLOT_W):
        """Card socket along y: body with a trench, a spring contact each side of it for every pin."""
        w, d, t, deep = wide / 2, length / 2, 2.7, 7.5
        p = [(-w, -d), (w, -d), (w, d), (-w, d)]
        q = [(-t, -d + 2.4), (t, -d + 2.4), (t, d - 2.4), (-t, d - 2.4)]
        n = self._add(
            [(x, y, 0) for x, y in p]
            + [(x, y, height) for x, y in p]
            + [(x, y, height) for x, y in q]
            + [(x, y, height - deep) for x, y in q]
        )
        for i in range(4):
            j = (i + 1) % 4
            self.poly([n + i, n + j, n + 4 + j, n + 4 + i], "socket")
            self.poly([n + 4 + i, n + 4 + j, n + 8 + j, n + 8 + i], "socket")
            self.poly([n + 12 + i, n + 12 + j, n + 8 + j, n + 8 + i], "black")
        self.poly([n + 12, n + 13, n + 14, n + 15], "black")
        for i in range(count):
            y = (i - (count - 1) / 2) * 2.54
            for s in (-1, 1):
                pts = [(4.2, 0.03), (2.65, 0.04), (0.9, -1.7), (1.7, -5.6)]
                for (a, za), (b, zb), col in zip(pts, pts[1:], ("black", "contact", "brass"), strict=False):
                    f = [
                        (s * a, y - 0.62, height + za),
                        (s * a, y + 0.62, height + za),
                        (s * b, y + 0.62, height + zb),
                        (s * b, y - 0.62, height + zb),
                    ]
                    k = self._add(f if s > 0 else f[::-1])
                    self.poly([k, k + 1, k + 2, k + 3], col)

    def pins(self, count, pitch, col="gold", h=8.0, rows=(0,), z=0.0, r=0.32):
        for i in range(count):
            for x in rows:
                self.box(2 * r, 2 * r, h, col, x=x, y=(i - (count - 1) / 2) * pitch, z=z)

    def standing(self, r, h, col, d=2.0):
        """Ferrite bead or resistor on end: one lead comes back down beside it."""
        self.tube([(r * 0.7, 0.8), (r, 1.2), (r, h - 0.4), (r * 0.7, h)], col, "z", 10)
        self.wire(
            [(0, 0, h - 0.1), (0, 0, h + 0.9), (0, -r - d * 0.5, h + 0.9), (0, -r - d, h - 1), (0, -r - d, -0.2)], 0.3
        )


def printed(name, pts, z0, z1, m, arts, pics, span, edge, holes=()):
    """A board as a slab with real holes: the pictures lie on its two faces. span = (x0, y0, x1, y1) of the picture."""
    ob = geo.prism(name, pts, "z", z0, z1, m["inside"])
    if holes:
        geo.cut(ob, [geo.prism("h", h, "z", z0 - 2, z1 + 2, None) for h in holes])
    patch, rects = arts["inside"]["patch"], arts["inside"]["rects"]
    me = ob.data
    uv = me.uv_layers.new(name="art").data
    x0, y0, x1, y1 = span
    for f in me.polygons:
        pic = pics[0] if f.normal.z > 0.5 else pics[1] if f.normal.z < -0.5 else None
        for li in f.loop_indices:
            if not pic:
                uv[li].uv = patch[edge]
                continue
            a, b, c, d = rects[pic][0]
            v = me.vertices[me.loops[li].vertex_index].co
            s, t = (v.x - x0) / (x1 - x0), (v.y - y0) / (y1 - y0)
            uv[li].uv = (a + (c - a) * (s if f.normal.z > 0 else 1 - s), b + (d - b) * t)
    return ob


def rect(x, y, w, d):
    return [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]


def ic(n, dips=lay.DIPS):
    _, _, c, row, _, rows, kind, _ = dips[n]
    return f"ic:{'/'.join(rows)}:{c}:{row}:{kind}"


LIFT = {
    "ic_cpu": ("UI8",),
    "ic_rom": ("UI10",),
    "ic_doc": ("UL14",),
    "ram": ("UH16", "UH15", "UH14", "UH13", "UM4", "UM3", "UM2", "UM1"),
    "ram_sound": ("UM7", "UM6"),
}
CARRIER = {"ic_mega2": "UJ2", "ic_fpi": "UH5", "ic_vgc": "UH2"}


def chips(m, arts):
    """The chips that are parts of their own: {part: [objects]}."""
    out = {}
    for part, names in LIFT.items():
        k = Kit(arts)
        for n in names:
            px, py, c, row, turn, _, _, sock = lay.DIPS[n]
            k.on((px, py), rz=turn)
            k.loose(c, row, ic(n)) if sock else k.dip(c, row, ic(n))
        out[part] = [k.make("bits_" + part, m["inside"])]
    for part, n in CARRIER.items():
        px, py, side, nx, ny, *_ = lay.PLCCS[n]
        k = Kit(arts).on((px, py))
        k.square(side, nx, ny, "sq:" + n, 2.6 if part == "ic_vgc" else 0.0)
        out[part] = [k.make("bits_" + part, m["inside"])]
    return out


def main_board(m, arts):
    # the front edge is straight but for a small step beside the test contacts
    out = [
        (lay.X0, 32.0),
        (-23.0, 32.0),
        (-23.0, 36.0),
        (-19.0, 36.0),
        (-19.0, 32.0),
        (lay.X1, 32.0),
        (lay.X1, lay.Y1),
        (lay.X0, lay.Y1),
    ]
    holes = [rect(*lay.mm(px, py), w, d) for px, py, d, w in lay.CUTS]
    holes += [geo.rrect(5.0, 5.0, 2.49, 3, *lay.mm(*p)) for p in lay.ROUND]
    slab = printed(
        "bits_board",
        out,
        Z - lay.THICK,
        Z,
        m,
        arts,
        ("board", "board_b"),
        (lay.X0, lay.Y0, lay.X1, lay.Y1),
        "pcbedge",
        holes,
    )
    k = Kit(arts)
    own = {n for v in LIFT.values() for n in v}
    for n, (px, py, c, row, turn, _, kind, sock) in lay.DIPS.items():
        k.on((px, py), rz=turn)
        if sock:
            k.socket(c, row)
        elif n not in own:
            if kind == "orange":  # resistor network: a slab on its pins
                k.box(row - 1.4, c * 1.27, 4.0, "orange", z=0.8, top=ic(n))
                for s in (-1, 1):
                    k.pins(c // 2, 2.54, "pin", 2.4, (s * (row / 2 - 0.35),))
            else:
                k.dip(c, row, ic(n))
    for n, (px, py, side, nx, ny, *_) in lay.PLCCS.items():
        if n not in CARRIER.values():
            k.on((px, py)).square(side, nx, ny, "sq:" + n)
    px, py, side, *_ = lay.PLCCS["UH2"]  # socket of the video chip: four walls round an open floor
    k.on((px, py))
    for sx, sy, w, d in (
        (-1, 0, 2.6, side + 5.4),
        (1, 0, 2.6, side + 5.4),
        (0, -1, side + 0.4, 2.6),
        (0, 1, side + 0.4, 2.6),
    ):
        k.box(w, d, 6.0, "socket", sx * (side / 2 + 1.75), sy * (side / 2 + 1.75))
    k.box(side + 0.4, side + 0.4, 1.6, "socket")
    for i in range(17):  # its contacts, seen from above
        q = (i - 8) * 1.27
        for s in (-1, 1):
            k.label_flat("contact", 0.6, 1.1, q, s * (side / 2 + 1.05), 6.02)
            k.label_flat("contact", 1.1, 0.6, s * (side / 2 + 1.05), q, 6.02)
    px, py, w, d, n, e, *_ = lay.QFP
    k.on((px, py)).flat(n, w, d, w + 4.6, "sq:QFP", 2.4, True, e + 4)
    for px, py, n, w, whole, turn, s in lay.SOICS:
        k.on((px, py), rz=turn).flat(n // 2, w, n * 0.635 + 0.4, whole, "so:" + s)
    for x in lay.SLOT_X:
        k.at(x, lay.SLOT_Y, Z).edge_socket(lay.SLOT_L, lay.SLOT_H, 25)
    k.on(lay.MEM[:2]).edge_socket(lay.MEM[2], lay.SLOT_H, 22)
    passive(k)
    plugs(k)
    rear(k)
    return [slab, k.make("bits_main", m["inside"]), *strip(m, arts)]


def passive(k):
    for px, py, dia, h in lay.CANS:
        k.on((px, py), rz=(px * 7 + py) % 360).elco(dia, h)
    for px, py in lay.BEADS:
        k.on((px, py), rz=(px * 31) % 360).standing(2.5, 11.0, "bead", 1.2)
    for px, py, along, ln, r, col, span in lay.AXIAL:
        k.on((px, py), rz=0 if along else 90)
        k.axial(ln, r, span, "resistor" if col == "resistor" else col, "r1" if col == "resistor" else None, n=8)
    for px, py, ln, h in lay.SIPS:
        k.on((px, py)).box(1.9, ln, h, "orange", z=1.6)
        k.pins(int(ln / 2.54), 2.54, "pin", 2.2)
    k.on(lay.OSC).box(13.0, 20.2, 6.4, "crystal", z=0.6, taper=0.5)
    k.on(lay.CLOCK_XTAL, rz=90).tube([(1.4, 1.5), (1.5, 2.0), (1.5, 8.0), (1.3, 8.3)], "crystal", "z", 10)
    k.on(lay.SCC_XTAL).box(4.4, 11.0, 4.0, "crystal", z=0.6, taper=0.7)
    for i, (px, py) in enumerate(
        (
            (1450, 330),
            (980, 420),
            (1105, 385),
            (1130, 700),
            (950, 200),
            (640, 780),
            (700, 150),
            (1000, 780),
            (1250, 470),
            (1480, 470),
            (750, 700),
            (1180, 860),
        )
    ):
        k.on((px, py), rz=90 * (i % 2)).box(3.2, 1.6, 1.0, "tan", z=0.1)  # chip capacitors
        for s in (-1, 1):
            k.box(0.6, 1.7, 1.05, "tin", x=s * 1.4, z=0.1)
    k.on(lay.FUSE).tube([(2.2, 2.0), (5.6, 3.0), (6.0, 4.4), (5.0, 6.2), (2.4, 7.0)], "fuse", "z", 12)
    k.on(lay.COIL).box(15.4, 15.4, 5.0, "black", z=0.6, taper=0.4)
    k.box(8.4, 9.0, 1.2, "tin", x=-11.6, z=0.6)
    k.tube([(1.7, 1.82), (1.7, 1.84)], "black", "z", 12)
    k.m = k.frame @ Matrix.Translation((*lay.mm(*lay.COIL), Z)) @ Matrix.Translation((-11.6, 0, 0))
    k.tube([(1.7, 1.82), (1.7, 1.86)], "black", "z", 12)
    k.on(lay.LED).box(2.4, 4.6, 2.4, "ledlens", z=0.2)
    x, y = lay.BATTERY  # end caps of the holder with their springs; the cell itself is a part
    k.at(x, y, Z)
    k.box(14.6, 31.0, 1.4, "black", z=0.1)
    for s in (-1, 1):
        k.at(x, y, Z).box(14.6, 1.8, 13.4, "black", y=s * 15.4, z=0.1)
        for i in range(3):
            k.at(x, y, Z + 8.6).tube(
                [(5.2 - i * 0.8, s * (14.4 - i * 0.5) - 0.2), (5.2 - i * 0.8, s * (14.4 - i * 0.5) + 0.2)],
                "spring",
                "y",
                12,
            )


def plugs(k):
    k.on(lay.KBD).box(9.2, 38.0, 1.4, "conngrey")  # shrouded header of the built-in keyboard, unused in the IIGS
    for x, y, w, d in ((-4.2, 0, 0.9, 38), (4.2, 0, 0.9, 38), (0, -18.6, 7.6, 0.9), (0, 18.6, 7.6, 0.9)):
        k.box(w, d, 8.8, "conngrey", x, y)
    k.box(0.3, 4.4, 5.0, "black", x=4.68, z=3.9)
    k.pins(13, 2.54, "gold", 7.2, (-1.27, 1.27))
    for p, n in ((lay.PAD, 11), (lay.J25, 7), (lay.FAN, 2)):
        k.on(p).box(2.6, n * 2.54, 3.0, "connred")
        k.box(0.9, n * 2.54, 8.0, "connred", x=1.75)
        k.pins(n, 2.54, "gold", 7.6)
    k.on(lay.J17).box(5.0, 6.0, 3.2, "nylon")
    k.box(0.9, 6.0, 7.4, "nylon", x=-2.1)
    k.pins(2, 2.5, "pin", 7.0)
    k.on(lay.POWER).box(6.0, 27.6, 3.2, "black")
    k.box(1.0, 27.6, 9.4, "black", x=-2.6)
    k.pins(7, 3.96, "pin", 11.0, r=0.55)
    k.on(lay.POWER14).box(10.0, 15.0, 2.2, "black")
    for x, y, w, d in ((-4.6, 0, 0.9, 15), (4.6, 0, 0.9, 15), (0, -7.1, 8.4, 0.9), (0, 7.1, 8.4, 0.9)):
        k.box(w, d, 11.0, "black", x, y)
    k.pins(3, 4.2, "gold", 8.4, (-2.1, 2.1), r=0.5)
    k.on(lay.GAME).box(9.6, 20.6, 4.6, "nylon")  # game socket, with the two round openings of its cover
    for y in (-6.4, 6.4):
        k.on(lay.GAME)
        k.m = k.m @ Matrix.Translation((0, y, 0))
        k.tube([(1.3, 4.6), (1.3, 4.64)], "black", "z", 12)
    k.on(lay.GAME)
    for i in range(8):
        for s in (-1, 1):
            k.label_flat("black", 0.8, 1.2, s * 3.81, (i - 3.5) * 2.54, 4.63)
    k.on(lay.W1).box(2.5, 5.0, 2.5, "nylon")
    k.pins(2, 2.54, "gold", 8.4)
    k.on(lay.EAR).box(13.0, 13.0, 0.5, "tin", z=0.05)  # earth plate under a slot, with its hole
    k.tube([(1.9, 0.56), (1.9, 0.6)], "black", "z", 12)


def dark(k, x, z, w, h, y):
    """Black face towards the rear: what shows between a port and the edge of its opening."""
    a, b = w / 2, h / 2
    k.quad([(x + a, y, z - b), (x - a, y, z - b), (x - a, y, z + b), (x + a, y, z + b)], k.uv["black"] * 2)


def rear(k):
    """Bodies of the connectors behind their steel strip; their faces are those of the closed model."""
    from machines import iigs_rear as r

    for (x, z), n in ((r.JOY[:2], 9), (r.DISK[:2], 19), (r.RGB[:2], 15)):
        w, screws = r.DSUB[n][:2]
        k.at(x, 0, 0)
        k.box(w + 3.0, 12.0, 11.4, "socket", y=325.0, z=z - 6.0)
        k.quad(
            [
                (w / 2 - 1, 318.95, z - 4.2),
                (-w / 2 + 1, 318.95, z - 4.2),
                (-w / 2 + 1, 318.95, z + 2.8),
                (w / 2 - 1, 318.95, z + 2.8),
            ][::-1],
            "dsub",
        )
        for s in (-1, 1):
            k.box(8.6, 13.0, 1.0, "tin", x=s * screws / 2, y=325.4, z=Z + 0.1)
            k.at(x + s * screws / 2, 321.5, Z).tube(
                [(2.7, 1.1), (2.7, 2.6), (1.4, 2.7, "black"), (1.4, 2.72)], "tin", "z", 12
            )
            k.at(x, 0, 0)
        for i in range((n + 1) // 2):
            q = (i - ((n + 1) // 2 - 1) / 2) * 2.77
            k.wire([(q, 319.2, z + 1.6), (q, 316.6, z + 1.4), (q, 316.0, z - 0.4), (q, 316.0, Z - 0.6)], 0.4, "pin")
    for x, z in (r.MODEM, r.PRINTER, r.ADB):
        k.at(x, 0, 0)
        k.box(14.4, 12.6, z + 7.4 - Z, "tin", y=325.8, z=Z + 0.1)
        k.box(10.6, 0.4, 11.0, "black", y=319.4, z=Z + 1.0)
        dark(k, 0, z + 0.4, 16.6, 16.0, 332.16)
    k.at(r.VIDEO[0], 0, 0).box(10.6, 9.0, 13.4, "nylon", y=327.0, z=Z + 0.1)
    k.at(r.VIDEO[0], 0, r.VIDEO[1]).tube([(4.6, 316.0), (4.6, 322.6)], "tin", "y", 14)
    dark(k, 0, 0, 14.6, 14.4, 331.56)
    k.at(r.JACK[0], 0, 0).box(11.6, 17.4, 12.4, "black", y=325.4, z=Z + 0.1)
    k.box(5.0, 4.4, 0.2, "tin", y=325.0, z=Z + 12.5)


def strip(m, arts):
    """Bent steel strip over the rear connectors, from the keyboard port to the headphone jack: the way of the shield currents."""
    k = m["steel"]
    x0, x1, z = -83.4, 117.4, 33.1
    prof = [
        (333.4, z),
        (326.8, z),
        (326.1, z - 0.5),
        (326.0, z - 2.4),
        (325.4, z - 2.4),
        (325.4, z),
        (326.4, z + 0.7),
        (333.4, z + 0.7),
    ]
    ob = geo.prism("strip", prof, "x", x0, x1, k)
    geo.cut(ob, [geo.prism("n", geo.rrect(9.0, 12.0, 4.4, 4, -9.2, 327.6), "z", z - 6, z + 4, None)])
    geo.cut(ob, [geo.prism("n", geo.rrect(9.6, 1.3, 0.6, 2, 79.3, 329.6), "z", z - 2, z + 4, None)])
    # pressed groove at the left, bright ends over the serial ports
    out = [ob, geo.box("strip", (24, 0.8, 0.25), (-60.0, 329.5, z + 0.68), k, 0.1, 1)]
    for x in (91.4, 108.5):
        out += [geo.box("strip", (11.6, 5.2, 0.35), (x, 322.8, z), k, 0.1, 1)]
    ink = geo.decal("ink_strip", 30, 6, (12.6, 330.0, z + 0.76), (1, 0, 0), (0, 1, 0), m["ink"], arts["ink"]["strip"])
    return [geo.join(out, "strip"), ink]


# --- the clock battery -----------------------------------------------------------------------------


def battery(m, arts):
    x, y = lay.BATTERY
    k = Kit(arts).at(x, y, Z + 8.6)
    k.tube([(2.0, -13.4), (2.0, -12.9), (6.6, -12.7), (7.1, -12.4)], "tin", "y", 24)
    k.tube([(7.1, -12.5), (7.1, 12.0)], "purple", "y", 24, "battery")
    k.tube([(7.1, 12.0), (6.6, 12.4), (2.6, 12.5), (2.6, 13.4)], "tin", "y", 24)
    return [k.make("bits_battery", m["inside"], 50)]


# --- memory card ---------------------------------------------------------------------------------------


def memory_card(m, arts):
    out = [*lay.CARD_OUT[:1], *lay.CARD_FOOT, *lay.CARD_OUT[1:]]
    holes = [geo.rrect(3.4, 3.4, 1.69, 3, *lay.card(*p)) for p in ((113, 372), (110, 748), (1505, 492), (1513, 738))]
    slab = printed(
        "bits_card", out, -0.8, 0.8, m, arts, ("card", "card_b"), (0, -15, lay.CARD_W, lay.CARD_H), "cardedge", holes
    )
    frame = Matrix(
        [[*r, o] for r, o in zip(UPRIGHT, (lay.CARD_X, lay.CARD_Y, lay.CARD_Z), strict=True)] + [[0, 0, 0, 1]]
    )
    slab.data.transform(frame)
    if frame.determinant() < 0:
        slab.data.flip_normals()
    k = Kit(arts, (lay.CARD_X - 0.8, lay.CARD_Y, lay.CARD_Z), UPRIGHT)
    for px, py, n, rows, kind, name in lay.CARD_DIPS:
        k.at(*lay.card(px, py), 0, 180 if kind == "chip" else 0)
        label = f"ic:{'/'.join(rows)}:{n}:7.62:{kind}"
        if kind == "orange":
            k.box(6.2, n * 1.27, 4.0, "orange", z=0.8, top=label)
            for s in (-1, 1):
                k.pins(n // 2, 2.54, "pin", 2.4, (s * 3.5,))
        elif rows[0] == "NEC":
            k.dip(n, 7.62, label, name[:2] == "UB" or int(name[2:]) > 8)
        else:
            k.dip(n, 7.62, label)
    for px, py in lay.CARD_CAPS:
        k.at(*lay.card(px, py), 0).axial(3.6, 1.2, 8.6, "teal" if (px, py) == (150, 402) else "orange", n=8)
    for px, py in lay.CARD_RES:
        k.at(*lay.card(px, py), 0).axial(5.4, 1.1, 10.0, "resistor", "r2", n=8)
    for px, py in lay.CARD_Q:
        k.at(*lay.card(px, py), 0).box(4.6, 7.6, 3.4, "greydark", z=0.8, taper=0.2)
        k.pins(3, 1.2, "pin", 1.0, z=0.2)
    return [slab, k.make("bits_memory", m["inside"])]


# --- board of the power supply ----------------------------------------------------------------------------
