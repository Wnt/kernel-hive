"""Printed boards inside the TRS-80 Model III: CPU, disk controller, RS-232 and the logic board of a drive, from the tables of
trs80m3_layout.py. Case frame, see trs80m3_case.py."""

import math

import bits
from machines import kaypro_board as kb
from machines import kaypro_drive as kd
from machines import trs80m3_case as tc
from machines import trs80m3_layout as lay

THICK = 1.6
LOGIC = kd.LOGIC - 8.0  # the logic board lies lower than in the Kaypro's module, or the case top would not clear it


class Kit(bits.Kit):
    """bits.Kit whose `at` counts in the frame of a board: u, v along it and z off its parts side."""

    def __init__(self, uv, rects, frame):
        super().__init__(uv, rects)
        self.frame = frame
        self.at()

    def at(self, *p, **kw):
        super().at(*p, **kw)
        self.m = self.frame @ self.m
        return self


def frame(at, u, v):
    """Frame from its corner and the directions of u and v."""
    u, v, o = bits.Vector(u), bits.Vector(v), bits.Vector(at)
    m = bits.Matrix.Identity(4)
    for i, c in enumerate((u, v, u.cross(v), o)):
        for j in range(3):
            m[j][i] = c[j]
    return m


CPU = ((-1, 0, 0), (0, 0, 1))
FRAMES = {
    "cpu": lambda: frame(lay.CPU_AT, *CPU),
    "fdc": lambda: frame(lay.FDC_AT, (0, 0, 1), (1, 0, 0)),
    "rs": lambda: frame(lay.SERIAL_AT, (0, 0, -1), (-1, 0, 0)),
}


def plate(m, uv, rects, f, w, h, name, tongues=(), edge="boardedge", back="b_solder"):
    """The bare board: its picture above, joints below; tongues (middle, width, length) stick out of the lower edge."""
    k = Kit(uv, rects, f)
    low = -THICK
    k.quad([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], name)
    k.quad([(w, 0, low), (0, 0, low), (0, h, low), (w, h, low)], back)
    u0, v0, _, _ = rects[name][0]
    dark = [(u0 + 0.0008, v0 + 0.0008)] * 4  # one point of the picture: the sides
    for a, b in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0))):
        n = k._add([(*a, low), (*b, low), (*b, 0), (*a, 0)])
        k.poly([n, n + 1, n + 2, n + 3], dark)
    out = [k.make("bits_plate", m["board"])]
    if tongues:
        k = Kit(uv, rects, f)
        for c, wide, long in tongues:
            k.at(c, -long / 2, low).box(wide, long, THICK, edge, floor=True)
            n = round(wide / 2.54) - 1
            for i in range(n):
                for z in (low - 0.06, 0.02):
                    k.at(c + (i - (n - 1) / 2) * 2.54, -long / 2 + 0.4, z).box(
                        1.6, long - 0.8, 0.04, "solder", floor=True
                    )
        out.append(k.make("bits_tongue", m["bits"]))
    return out


def fill(k, b, key, turn=0, skip=()):
    """Everything on a board that the tables list; the chips named in `skip` leave their sockets behind."""
    for ref, x, y, pins, along, _ in b.chips:
        u, v = b.at(x, y)
        wide = 15.24 if ref in b.wide else 7.62
        rz = (90 if along else 0) + turn
        if ref in skip:
            k.at(u, v, 0, rz=rz).box(wide + 2.2, pins / 2 * 2.54 + 0.6, 3.4, "socket")
            for s in (-1, 1):
                k.box(0.8, pins / 2 * 2.54 - 1.2, 0.06, "bead", s * wide / 2, 0, 3.4)
        else:
            k.at(u, v, 0, rz=rz).dip(pins, wide, key + ref, wide > 8)
    for i, (x, y, up) in enumerate(b.res):
        kd.straight(k.at(*b.at(x, y), rz=90 * up), 6.0, 1.15, 10.4, f"res{i % 4}")
    for i, (x, y) in enumerate(b.blue):
        k.at(*b.at(x, y), rz=(i % 3 - 1) * 8).box(6.4, 2.6, 5.0, "skyblue", z=0.6, taper=0.7)
    for i, (x, y) in enumerate(b.brown):
        k.at(*b.at(x, y), rz=i * 47 % 90 - 45)
        kb.disc(k, 7.0, 25 + i * 31 % 40)
    for x, y, long in b.bars:
        k.at(*b.at(x, y)).box(2.4, long / b.px, 6.0, "blueres", taper=0.2)
    for x, y, up in b.white:
        k.at(*b.at(x, y), rz=90 * up).axial(14.5, 2.5, 19, "capgrey", z=2.9)
    for x, y in b.cans:
        k.at(*b.at(x, y)).can(5.4, 10.0, "cap")


def screws(k, holes, b):
    for x, y in holes:
        k.at(*b.at(x, y)).screw(3.0, 0, 1.8)


def cpu(m, uv, rects):
    b = lay.CPU
    f = FRAMES["cpu"]()
    gone = [r for refs in b.kinds.values() for r in refs]
    out = plate(m, uv, rects, f, b.w, b.h, "b_cpu", [(x / b.px, w, 7.4) for x, w in lay.CPU_EDGES])
    k = Kit(uv, rects, f)
    fill(k, b, "c", 0, gone)
    x, y, ln = lay.CPU_FILM
    k.at(*b.at(x, y)).box(ln, 7.0, 8.4, "blueres", z=0.6, taper=1.4, top="film")
    k.at(*b.at(*lay.CPU_CRYSTAL)).box(11.0, 14.0, 4.4, "crystalcase", z=0.4, taper=0.6, top="xtalc")
    for x, ln in lay.CPU_TOP:
        k.at(x / b.px, b.h - 4.0).box(ln, 6.4, 7.4, "black", taper=0.2)
    # left edge: header of the keyboard cable, plug of the supply, both pointing out to the side
    k.at(*b.at(28, 495)).box(9.0, 26.0, 7.0, "black", taper=0.3)
    for i in range(10):
        k.at(*b.at(28, 495), 7.0).box(8.0, 0.8, 0.3, "gold", y=(i - 4.5) * 2.54)
    k.at(*b.at(14, 705)).box(6.0, 14.0, 7.0, "molex", taper=0.3)
    k.at(*b.at(1462, 32)).box(11.0, 9.0, 6.4, "molex", taper=0.4)
    k.at(*b.at(1553, 26)).box(16.0, 7.0, 7.0, "white", taper=0.4)
    screws(k, b.holes, b)
    parts = {}
    for name, refs in b.kinds.items():
        q = parts[name] = Kit(uv, rects, f)
        for ref, x, y, pins, along, _ in b.chips:
            if ref in refs:
                q.at(*b.at(x, y), 3.5, rz=90 * along).dip(pins, 15.24 if ref in b.wide else 7.62, "c" + ref)
    return [*out, k.make("bits_cpu", m["bits"])], {n: [q.make("bits_" + n, m["bits"])] for n, q in parts.items()}


def fdc(m, uv, rects):
    b = lay.FDC
    f = FRAMES["fdc"]()
    out = plate(m, uv, rects, f, b.w, b.h, "b_fdc")
    k = Kit(uv, rects, f)
    fill(k, b, "f", 180, ["U7"])
    for x, y, ln in lay.FDC_BARS:
        k.at(*b.at(x, y)).box(ln, 2.4, 6.0, "blueres", taper=0.2)
    x, y, ln = lay.FDC_FILM
    k.at(*b.at(x, y)).box(6.6, ln, 8.0, "blueres", z=0.6, taper=1.6)
    k.at(*b.at(*lay.FDC_CRYSTAL)).box(10.0, 12.4, 4.4, "crystalcase", z=0.4, taper=0.6, top="xtalf")
    for i, (x, y) in enumerate(lay.FDC_TRIMS):
        k.at(*b.at(x, y)).tube(
            [(4.6, 0), (4.6, 5.0, "sheetwhite"), (2.6, 5.0, "sheetwhite"), (2.4, 5.8, "sheetwhite")], "chip", "z", 14
        )
        k.box(4.0, 0.7, 0.1, "chip", z=5.8)
        k.at(b.at(x, y)[0], b.at(x, y)[1] - 4.7, 0.6, rx=90).quad(
            [(-4, 0, 0), (4, 0, 0), (4, 3.6, 0), (-4, 3.6, 0)], f"trim{i}"
        )
    v = b.h - lay.FDC_EDGE[0] / b.py  # the drive edge reaches a little below the board
    k.at(-1.3, v, -THICK).box(2.6, lay.FDC_EDGE[1], THICK, "pcbback", floor=True)
    for i in range(17):
        for z in (-THICK - 0.06, 0.02):
            k.at(1.4, v + (i - 8) * 2.54, z).box(7.6, 1.6, 0.04, "solder", floor=True)
    header(k, b.w - 4.0, b.h - lay.FDC_TOP[0] / b.py, lay.FDC_TOP[1])
    k.at(b.w - 4.0, b.h - lay.FDC_POWER / b.py).box(8.0, 10.6, 6.0, "molex", taper=0.4)
    screws(k, b.holes, b)
    q = Kit(uv, rects, f)
    x, y, pins = next(c[1:4] for c in b.chips if c[0] == "U7")
    q.at(*b.at(x, y), 3.5, rz=180).dip(pins, 15.24, "fU7")
    return [*out, k.make("bits_fdc", m["bits"])], [q.make("bits_ic", m["bits"])]


def header(k, u, v, ln):
    """Cream 20-way header at the upper edge; the flat cable goes in along the board."""
    k.at(u, v).box(6.6, ln, 7.6, "white", taper=0.3)
    for i in range(20):
        k.at(u - 4.0, v + (i - 9.5) * 2.54, 0).box(1.8, 0.8, 1.6, "pin")


def serial(m, uv, rects):
    b = lay.SERIAL
    f = FRAMES["rs"]()
    out = plate(m, uv, rects, f, b.w, b.h, "b_rs")
    k = Kit(uv, rects, f)
    fill(k, b, "s")
    header(k, 4.0, b.h - lay.SERIAL_TOP[0] / b.py, lay.SERIAL_TOP[1])
    k.at(3.0, b.h - lay.SERIAL_POWER / b.py).box(8.0, 12.0, 6.0, "molex", taper=0.4)
    v = b.h - lay.SERIAL_DB25 / b.py
    # right-angle socket: black body, its steel shell over the edge
    k.at(b.w - 13.0, v).box(17.0, 39.0, 15.6, "black", taper=0.3)
    k.at(b.w - 13.0, v, 15.65, rz=-90).quad([(-19, -7, 0), (19, -7, 0), (19, 7, 0), (-19, 7, 0)], "amp")
    k.at(b.w - 3.6, v).box(2.0, 53.4, 14.6, "black", z=2.6, floor=True)
    k.at(b.w - 1.4, v).box(2.6, 53.0, 12.4, "galv", z=3.8, floor=True)
    k.at(b.w + 2.6, v).box(6.0, 40.0, 9.4, "galv", z=5.4, floor=True)
    k.at(b.w + 5.65, v, 10.1, ry=90).box(8.0, 38.4, 0.06, "black")
    for r, n, dz in ((0, 13, 1.4), (1, 12, -1.4)):
        for i in range(n):
            k.at(b.w + 5.72, v + (i - (n - 1) / 2) * 2.76, 10.1 + dz, ry=90).box(1.2, 1.2, 0.05, "gold")
    for i in range(13):
        k.at(b.w - 22.6, v + (i - 6) * 2.76).box(3.0, 0.9, 4.0, "solder", taper=0.2)
    for s in (-1, 1):
        k.at(b.w - 10.0, v + s * 23.4).tube([(4.0, 0), (4.0, 4.0), (2.0, 4.0), (2.0, 7.0)], "solder", "z", 6)
    screws(k, b.holes, b)
    return [*out, k.make("bits_serial", m["bits"])]


def films(m, uv, rects):
    """The two flat cables: out of the headers of the small boards, over the rail and the edge of the CPU board, into its headers."""
    k = bits.Kit(uv, rects)
    top = lay.CPU_AT[2] + lay.CPU.h
    out = {}
    for name, x, z, w in (("fdc", lay.FDC_AT[0] + lay.FDC.h - lay.FDC_TOP[0] / 9.75, lay.FDC_AT[2] + lay.FDC.w, 50.0),
                          ("rs", lay.SERIAL_AT[0] - lay.SERIAL.h + lay.SERIAL_TOP[0] / 9.85, lay.SERIAL_AT[2], 50.0)):  # fmt: skip
        k = bits.Kit(uv, rects)
        x1 = lay.CPU_AT[0] - lay.CPU_TOP[0 if name == "fdc" else 1][0] / lay.CPU.px
        way = [
            (x, 239.6, z - 3.4),
            (x, 240.0, z + 14),
            (x, 243.6, top - 22),
            (x1, 246.0, top - 6),
            (x1, 250.0, top + 1.6),
            (x1, 257.0, top + 3.0),
            (x1, 264.4, top + 1.6),
            (x1, 266.0, top - 1.8),
        ]
        for (ax, ay, az), (bx, by, bz) in zip(way, way[1:], strict=False):
            for s in (0, 1):
                q = [(ax - w / 2, ay, az), (ax + w / 2, ay, az), (bx + w / 2, by, bz), (bx - w / 2, by, bz)]
                n = k._add([(p[0], p[1] + s * 0.3, p[2]) for p in q][:: 1 - 2 * s])
                k.poly([n, n + 1, n + 2, n + 3], "flat")
        for i in range(7):  # its lines
            a = (i - 3) * 6.6
            for (ax, ay, az), (bx, by, bz) in zip(way[1:], way[2:], strict=False):
                for s, dy in ((1, -0.06), (-1, 0.36)):
                    q = [
                        (ax + a - 0.7, ay + dy, az),
                        (ax + a + 0.7, ay + dy, az),
                        (bx + a + 0.7, by + dy, bz),
                        (bx + a - 0.7, by + dy, bz),
                    ]
                    n = k._add(q[::s])
                    k.poly([n, n + 1, n + 2, n + 3], "capgrey")
        out[name] = k.make("bits_film", m["bits"], 25)
    return list(out.values())


# --- logic board of a drive -----------------------------------------------------------
# frame of kaypro_drive: x across with the middle XM, y from the face of the front, z off the bottom of the drive


def logic(m, uv, rects):
    b = lay.LOGIC
    f = frame((kd.XM - b.h / 2 + b.h, kd.FRONT + 46.0, kd.FLOORS[0] + LOGIC + THICK), (0, 1, 0), (-1, 0, 0))
    out = plate(m, uv, rects, f, b.w, b.h, "b_logic")
    k = Kit(uv, rects, f)
    fill(k, b, "l")
    for x, y, ln, r, up in lay.LOGIC_CANS:
        k.at(*b.at(x, y), rz=90 * up).axial(ln, r, ln + 4.5, "navyblue", z=r + 0.3)
    for x, y, ln, up in lay.LOGIC_FILMS:
        k.at(*b.at(x, y), rz=90 * up).box(ln, 5.8, 6.0, "sheetwhite", z=0.4, taper=0.2, top="j100")
    for x, y in lay.LOGIC_TO92:
        k.at(*b.at(x, y)).tube([(2.4, 1.6), (2.4, 6.4)], "transistor", "z", 8)
    u, v = b.at(*lay.LOGIC_SINK)  # winged heat sink with the TIP transistor
    k.at(u, v).box(18.0, 19.0, 1.6, "chip", z=0.6)
    for s in (-1, 1):
        for j in (-1, 0, 1):
            k.at(u + s * 16.0, v + j * 6.2 - 0.6).box(15.0, 4.6, 1.2, "chip", z=7.0, floor=True)
        k.at(u + s * 9.0, v).box(1.2, 18.4, 7.4, "chip", z=0.8)
    k.at(u, v - 1.0).box(10.0, 9.0, 4.4, "transistor", z=2.2)
    k.at(u, v + 6.0).box(10.0, 5.6, 1.2, "galv", z=2.2)
    k.at(u, v + 5.6).screw(2.6, 3.4, 1.8)
    for i in (-1, 0, 1):
        k.at(u + i * 2.54, v - 7.0).box(0.9, 5.0, 0.6, "pin", z=2.8, floor=True)
    k.at(*b.at(*lay.LOGIC_TRIM)).box(10.4, 11.6, 6.0, "blueres", taper=0.2)
    k.at(*b.at(*lay.LOGIC_TRIM), 6.0).tube([(2.6, 0), (2.6, 0.5)], "white", "z", 12)
    k.at(*b.at(*lay.LOGIC_BLUE)).box(20.4, 5.4, 7.0, "blueres", taper=0.2)
    k.at(b.w - 12.4, b.at(0, 390)[1]).box(3.6, 78.0, 4.0, "molex")  # the plugs of motors, sensors and lamp
    for i in range(24):
        k.at(b.w - 6.6, b.at(0, 390)[1] + (i - 11.5) * 3.2, 3.0).box(9.0, 0.7, 0.7, "pin", floor=True)
    for i, y in enumerate((190, 330, 470, 610, 735)):
        v = b.at(0, y)[1]
        k.at(b.w - 5.0, v).box(10.0, 11.4, 4.8, "molex", z=1.2, taper=0.3, floor=True)
        for j in range(3):
            a = v + (j - 1) * 3.0
            k.at()
            k.wire(
                [(b.w - 1, a, 3.4), (b.w + 5, a, 2.6), (b.w + 8.0, a - 1, -7), (b.w + 5.4, a - 2 - i, -20)],
                0.6,
                ("wwhite", "wred", "belt", "wgreen", "wblue")[(i + 2 * j) % 5],
                4,
            )
    k.at(*b.at(82, 1185)).box(4.0, 15.4, 4.0, "molex")
    for i in range(5):
        k.at(b.at(82, 0)[0] - 5.0, b.at(0, 1185)[1] + (i - 2) * 2.9, 3.0).box(8.0, 0.7, 0.7, "pin", floor=True)
    k.at(*b.at(1412, 1125)).box(4.6, 17.0, 6.4, "chip", taper=0.2)
    screws(k, b.holes, b)
    return [*out, k.make("bits_logic", m["bits"])]


def rear_edge(i):
    """Middle of the edge connector on the back of drive i, in the case frame."""
    b = lay.LOGIC
    p = bits.Vector((kd.XM + b.h / 2 - 32.0, kd.FRONT + 46.0 + b.w, kd.FLOORS[0] + LOGIC + THICK / 2))
    return seat_matrix(i) @ p


def seat_matrix(i):
    """From kaypro_drive's own frame into drive bay i, tilted with the face."""
    from machines import trs80m3_live as live

    back = bits.Matrix.Translation((live.X - kd.XM, live.DEEP - kd.FRONT, live.MIDDLES[i] - kd.FLOORS[0] - 39.65))
    return bits.Matrix.Translation(tc.FACE0) @ bits.Matrix.Rotation(math.radians(-tc.LEAN), 4, "X") @ back


def seat(obs, i):
    m = seat_matrix(i)
    for o in obs:
        o.data.transform(m)
        o.data.update()
    return obs
