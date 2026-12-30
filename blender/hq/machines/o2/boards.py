"""The system module of the SGI O2 as solids: black tray, main board, processor board, memory, card tray, latch.

Built lying down in the frame of `o2_layout`: x from the edge with the keyboard sockets, y 0 at the rear plate and
negative towards the front, z up from the outside of the tray.
"""

import math

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines.o2 import layout as lay

Z = lay.TOP
ZC = lay.CPU.at[2]
FLOOR = 47.0  # of the card tray


def materials(a, m):
    m["ink"] = m["print"] = pl.material("ink", "#ffffff", 0.5, tex=f"{a}/o2_inside.png", shine=f"{a}/o2_shine.png")
    m["floor"] = pl.material("floor", "#7d8382", 0.88, grain=a, normal=0.05)  # zinc lying flat deep in the case: no sky to mirror
    m["zinc"] = pl.material("zinc", "#c9cdcb", 0.34, 0.65, grain=a, normal=0.05, speck=f"{a}/galv.png")
    m["steel"] = pl.material(
        "steel", "#a3b6bc", 0.5, 0.35, grain=a, normal=0.12
    )  # the card tray: matt blue-grey plating
    m["bay"] = pl.material("bay", "#1b1d22", 0.55, grain=a, normal=0.5)
    m["alu"] = pl.material("alu", "#9a9b9c", 0.42, 0.7)
    m["clear"] = pl.material("clear", "#cfd2d6", 0.12)
    m["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.34
    m["clear"].blend_method = "BLEND"
    return m


def plate(f, m, other, pts):
    """Bare board with an outline of its own (page millimetres), a picture on each side."""
    x, y, z = f.b.at
    w, t = f.b.size[0], f.b.thick
    ob = geo.prism("bits", [(x + a, y - b) for a, b in pts], "z", z - t, z, m["print"])
    ib.paint(ob, lambda p: f.uv(p.x - x, y - p.y))
    data = ob.data.uv_layers["art"].data
    for q in ob.data.polygons:
        if q.normal.z < -0.5:
            for i in q.loop_indices:
                p = ob.data.vertices[ob.data.loops[i].vertex_index].co
                if other:
                    data[i].uv = other.uv(w - (p.x - x), y - p.y)
                else:
                    r = f.k.rects["cpugreen"][0]
                    data[i].uv = (r[0], r[1])
    return ob


def picture(k, name, o, u, v, off=0.0, part=(0, 0, 1, 1)):
    """Quad with corner `o` and sides `u`, `v` (vectors); it looks along u x v."""
    o, u, v = geo.Vector(o), geo.Vector(u), geo.Vector(v)
    o = o + u.cross(v).normalized() * off
    a, b, c, d = k.rects[name][0]
    r = (a + (c - a) * part[0], b + (d - b) * part[1], a + (c - a) * part[2], b + (d - b) * part[3])
    k.quad([o, o + u, o + u + v, o + v], r)


# --- tray ------------------------------------------------------------------------


def windows():
    """Slots of the tray's floor in two slanting rows: middle x, middle y."""
    return [(118 + 9 * i, -(108 - 3.7 * i)) for i in range(9)] + [(98 - 9 * i, -(108 - 6 * i)) for i in range(10)]


def tray(m, arts):
    b, w, d = m["bay"], lay.WIDE, lay.DEEP
    front = [(0, 0), (0, -d + 4), (4, -d - 3)]
    for a, c in ((74, 78), (122, 126)):
        front += [(a - 2, -d - 3), (a, -d - 1), (a, -d + 7), (c, -d + 7), (c, -d - 1), (c + 2, -d - 3)]
    front += [(w - 8, -d - 3), (w, -d + 4), (w, 0)]
    floor = geo.prism("floor", front, "z", 1.4, 3.6, b)
    geo.cut(floor, [geo.box("s", (3.6, 19, 6), (x, y, -1), None, 0) for x, y in windows()], b)
    out = [floor]

    def box(size, at, r=0.4):
        out.append(geo.box("wall", size, at, b, r, 1))

    box((2.4, d - 4, 46), (w - 1.2, -(d - 4) / 2, 1.4))  # wall beside the memory
    box((2.4, d - 6, 12), (1.2, -(d - 2) / 2, 1.4))  # frame round the card tray
    box((2.4, d - 10, 4), (1.2, -(d - 6) / 2, 76))
    box((3, 5, 78), (1.5, -d + 3, 1.4))
    for i in range(8):
        box((1.4, 1.6, 34), (w - 3, -26 - i * 23, 4))
    for x, y in windows():  # ledges of the slots
        box((1.0, 22, 1.2), (x + 2.6, y, 0.4), 0)
    k = ib.loose(arts)
    for x, y in windows():  # springs that touch the case
        k.box(3.2, 5, 0.5, "spring", x, y + 8, 1.6, floor=True)
        k.at(x, y + 6, 1.7, rx=-14)
        k.box(3.2, 3.6, 0.4, "spring", floor=True)
        k.at()
    picture(k, "warning", (w, -118, 13), (0, 82, 0), (0, 0, 22), 0.08)
    metal_rear(k, m, out)
    return [*out, k.make("bits", m["print"])]


def metal_rear(k, m, out):
    """Bright sheet behind the black rear plate, with the springs along its edges."""
    z = m["zinc"]
    pts = [
        (2, 4),
        (lay.WIDE - 3, 4),
        (lay.WIDE - 3, lay.LOW - 3),
        (lay.STEP - 3, lay.LOW - 3),
        (lay.STEP - 3, lay.TALL - 3),
        (2, lay.TALL - 3),
    ]
    sheet = geo.prism("rear", pts, "y", -4.4, -3.4, z)
    holes = [
        ((27, 108), (54, 75)),
        ((17.2, 31), (14.5, 42.5)),
        ((32, 61.6), (13, 27.5)),
        ((32, 61.6), (33, 46)),
        ((63.8, 78.6), (14, 28)),
        ((80, 109.4), (13.5, 28)),
        ((113.2, 152.2), (13.5, 26.5)),
        ((156.4, 215), (13.5, 26.5)),
        ((79, 146), (30, 43.5)),
    ]
    geo.cut(sheet, [geo.box("s", (b - a, 6, d - c), ((a + b) / 2, -4, c), None, 0) for (a, b), (c, d) in holes], z)
    out.append(sheet)
    out.append(geo.box("fold", (lay.STEP - 8, 11, 0.8), (lay.STEP / 2 - 1, -9.5, lay.TALL - 4), z, 0))
    out.append(geo.box("fold", (92, 9, 0.8), (182, -8.5, lay.LOW - 4), z, 0))
    for i in range(17):
        x = 6 + i * 7.7
        k.box(5.2, 6, 0.6, "spring", x, -4.2, lay.TALL - 2.8, floor=True)
        k.box(5.2, 0.6, 4, "spring", x, -7, lay.TALL - 6.6, floor=True)
    for i in range(12):
        x = lay.STEP + 6 + i * 7.7
        k.box(5.2, 6, 0.6, "spring", x, -4.2, lay.LOW - 2.8, floor=True)
        k.box(5.2, 0.6, 4, "spring", x, -7, lay.LOW - 6.6, floor=True)
    for i in range(5):
        k.box(0.6, 6, 5.2, "spring", lay.STEP - 2.4, -4.2, lay.LOW + 1 + i * 5.8, floor=True)
        k.box(0.6, 6, 5.2, "spring", lay.WIDE - 2.6, -4.2, 6 + i * 7.6, floor=True)


LATCH = (72.0, -9.0)


def latch(m):
    """Lever of the module: an arm along the rear edge and a quarter disc that pushes against the case."""
    x, y = LATCH
    r = 57
    arc = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(-104, 1, 8)]
    disc = geo.prism("lever", [(x - 14, y + 4), (x - 12, y - 14), *arc, (x + r, y + 4)], "z", 0.1, 1.3, m["bay"])
    arm = geo.box("lever", (r + 4, 2.4, 5), (x + r / 2 + 2, y + 5.2, 0.1), m["bay"], 0.4, 1)
    rivet = geo.cylinder("rivet", 3.2, -0.4, 0.2, "z", m["alu"], LATCH, 16)
    return [disc, arm, rivet]


# --- main board ------------------------------------------------------------------


RIM = {"grey": 4, "plum": 1, "gold": 9.9}  # how far the chip shows round its sink


def outline():
    w, h = lay.BOARD.size
    pts = [(0, 0), (0, h)]
    for a, b in lay.NOTCH:
        a, b = a - lay.LEFT, b - lay.LEFT
        pts += [(a, h), (a, h - 6), (b, h - 6), (b, h)]
    return [*pts, (w, h), (w, 0)]


def pin_sink(k, x, y, z, w, h, nx, ny, tall, col, foot=2.0, size=0.55):
    """Heat sink of square pins."""
    k.box(w, h, foot, col, x, y, z)
    px, py = w / nx, h / ny
    for i in range(nx):
        for j in range(ny):
            k.box(px * size, py * size, tall, col, x + (i - (nx - 1) / 2) * px, y + (j - (ny - 1) / 2) * py, z + foot)


def rear_sockets(k):
    """Housings behind the sockets of the rear plate, and their feet on the board."""
    y = -4.4
    k.box(13.4, 14, 33, "tin", 24.2, y - 7, Z)  # keyboard and mouse
    k.box(28, 15, 37, "tin", 45.6, y - 7.5, Z)  # two serial ports, one above the other
    for s in (-1, 1):
        k.box(4, 14, 25, "clamp", 45.6 + s * 12.4, y - 7.6, Z, taper=0.2)
    k.box(16, 13.6, 18.6, "brass", 71.1, y - 6.8, Z)  # Ethernet
    for i in range(8):
        k.box(0.8, 5, 0.3, "gold", 71.1 + (i - 3.5) * 1.5, y - 9, Z + 18.6)
    k.box(24, 8, 17, "header", 94.6, y - 4, Z)  # display
    k.box(27, 10, 16, "header", 132.7, y - 5, Z)  # printer
    k.box(48, 10, 16, "header", 185.7, y - 5, Z)  # SCSI
    for x, n in ((94.6, 8), (132.7, 18), (185.7, 34)):
        w = {8: 1.9, 18: 1.35, 34: 1.27}[n]
        d = 8 if n == 8 else 10
        for i in range(n):
            u = x + (i - (n - 1) / 2) * w
            k.wire([(u, y - d, Z + 8), (u, y - d - 1.8, Z + 6.6), (u, y - d - 2.2, Z)], 0.28, "silver")
    for x in (82, 107, 115, 150, 157.6, 214):
        k.box(6.6, 11, 8, "clamp", x, y - 5.5, Z, taper=0.4)
        k.at(x, y - 7, Z + 8)
        k.tube([(2, 0), (1.6, 0.9)], "silver", n=10)
        k.at()


def memory_sockets(k):
    y0, y1 = lay.SLOT_Y
    yc, ln = -(y0 + y1) / 2, y1 - y0
    for x in lay.SLOTS:
        for s in (-1, 1):
            k.box(2.2, ln - 8, 8.6, "header", x + s * 1.9, yc, Z)
        k.box(1.7, ln - 8, 3, "black", x, yc, Z)
        for s in (-1, 1):
            for i in range(28):
                k.box(0.9, 3.2, 0.05, "contact", x + s * 1.5, yc + (i - 13.5) * 5.9, Z + 8.6)
        for y, col, s in ((-y0, "cream", 1), (-y1, "header", -1)):  # holders of the module's ends
            for q in (-1, 1):
                k.box(1.7, 6, 22, col, x + q * 2.3, y - s * 1, Z, taper=0.2)
            k.box(6.4, 2.6, 25, col, x, y + s * 3.2, Z, taper=0.3)
            k.box(3.6, 5, 3, col, x, y + s * 5, Z + 21)


def board(m, arts, sockets=()):
    f, u = ib.Face(arts, lay.BOARD, "board"), ib.Face(arts, lay.BOARD, "board_under", True)
    k = f.k
    out = [plate(f, m, u, outline())]
    f.parts(lay.PARTS)
    f.smalls("o2")
    for x, y, w, h, tall, deg in lay.SLANT:
        k.at(*f.b.place(x, y), Z, rz=deg)
        for s in (-1, 1):
            k.box(w - 0.8, 1.2, 0.5, "silver", 0, s * (h / 2 + 0.6))
        k.at()
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        q = [
            (x + a * c + b * s_, y - a * s_ + b * c)
            for a, b in ((-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2))
        ]
        f.quad([(*p, tall) for p in q], q)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            f.quad([(*a, 0.1), (*b, 0.1), (*b, tall), (*a, tall)], [q[0]] * 4)
    x, y, w, h, tall = lay.PCI  # long cream socket of the card tray; its keys stand 71 and 89 mm from the rear end
    x, y = f.b.place(x, y)
    for s in (-1, 1):
        k.box(3.6, h, tall, "cream", x + s * 3.2, y, Z)
    k.box(2.8, h, 6, "contact", x, y, Z)
    for d in (h / 2 - 0.8, h / 2 - 72, h / 2 - 90, 0.8 - h / 2):
        k.box(2.8, 1.8, tall, "cream", x, y + d, Z)
    for s in (-1, 1):
        for i in range(56):
            k.box(1.5, 0.9, 0.05, "tan", x + s * 3.2, y + (i - 27.5) * 2.54, Z + tall)
    x, y, w, h, tall = lay.MEZZ
    x, y = f.b.place(x, y)
    k.box(w, h, tall - 4, "cream", x, y, Z)
    k.box(w - 4, 2.4, tall, "cream", x, y + 1.6, Z)
    for s in (-1, 1):
        k.box(2, h + 3, tall, "cream", x + s * (w / 2 + 0.6), y - 1, Z)
    for x, y, w, h, nx, ny, tall, tone in lay.SINKS:
        f.block(x, y, w, h, 2.8, 0.4)
        pin_sink(
            k,
            *f.b.place(x, y),
            Z + 2.8,
            w - RIM[tone],
            h - RIM[tone],
            nx,
            ny,
            tall,
            "plum" if tone == "plum" else "finblack",
            1.6,
        )
    for x, y, w, h in lay.CPU_SOCKETS:
        x, y = f.b.place(x, y)
        k.box(w - 4, h - 1.4, 3, "cream", x, y, Z)
        k.box(w - 6, 1.2, 0.1, "tan", x, y, Z + 3)
        for s in (-1, 1):
            k.box(3.4, h, 5, "cream", x + s * (w / 2 - 1), y, Z)
    memory_sockets(k)
    rear_sockets(k)
    for q in lay.SCREWS:
        ib.screw(k, *f.b.place(*q), Z, 3.2)
    return [*out, f.make(m), u.make(m), *sockets]


def cpu(m, arts):
    """Processor board in its clear plastic frame."""
    f = ib.Face(arts, lay.CPU, "cpu")
    k, (w, h), (cx, cy) = f.k, lay.CPU.size, lay.CPU_CUT
    out = [plate(f, m, None, [(0, 0), (0, h), (w, h), (w, cy), (cx, cy), (cx, 0)])]
    f.parts(lay.CPU_PARTS)
    x, y, w0, h0 = lay.CHIP
    f.block(x, y, w0, h0, 4.4, 0.3, 0.3)
    x, y, w1, h1, nx, ny, tall = lay.CPU_SINK
    pin_sink(k, *f.b.place(x, y), ZC + 4.4, w1, h1, nx, ny, tall, "finblack", 1.8, 0.62)
    x, y, w1, h1, n, tall = lay.CACHE
    f.block(x, y, w1, h1, 2.4, 0.3)
    x, y = f.b.place(x, y)
    k.box(w1 - 1, h1 - 1, 1.6, "finblack", x, y, ZC + 2.4)
    for i in range(n):
        k.box(w1 - 1, 1.1, tall, "finblack", x, y + (i - (n - 1) / 2) * (h1 - 2.2) / (n - 1), ZC + 4)
    x, y, w1, h1 = lay.CPU_CRYSTAL
    f.block(x, y, w1, h1, 3.4, 0.2, 0.5)
    for q in lay.CPU_SCREWS:
        ib.screw(k, *f.b.place(*q), ZC, 3.2)
    x0, y1, _ = lay.CPU.at
    c = m["clear"]

    def bar(size, at, r=0.6):
        out.append(geo.box("frame", size, at, c, r, 1))

    z = ZC - 5
    bar((w + 16, 3, 8.4), (x0 + w / 2 + 1, y1 - h - 2.2, z))  # front
    bar((3, 60, 8.4), (x0 - 2.4, y1 - h + 28, z))
    bar((3, h - cy, 8.4), (x0 + w + 2.4, y1 - (h + cy) / 2, z))
    bar((8, 3, 8.4), (x0 + w + 6, y1 - cy - 8, z))
    bar((16, 17, 12), (x0 - 9, y1 - h + 6, z), 1.4)  # block at the corner, over the end of the card socket
    out.append(geo.hull("frame", [(x0 - 1, y1 + 17, z), (x0 + 1.4, y1 + 13.4, z), (x0 + cx + 2, y1 + 1.4, z), (x0 + cx + 2, y1 + 3.6, z)],
                        [(x0 - 1, y1 + 17, z + 7), (x0 + 1.4, y1 + 13.4, z + 7), (x0 + cx + 2, y1 + 1.4, z + 7), (x0 + cx + 2, y1 + 3.6, z + 7)], c))  # fmt: skip
    bar((3, 28, 7), (x0 - 2.4, y1 + 1, z))
    for px, py in ((x0 - 0.6, y1 + 15.6), (x0 + w + 8, y1 - h + 6)):
        out.append(geo.cylinder("frame", 5, z, z + 13, "z", c, (px, py), 18))
    return [*out, f.make(m)]


def adapter(m, arts):
    """Card for the 1600SW: it stands on the long cream socket and looks out through the option slot."""
    f, u = ib.Face(arts, lay.ADAPTER, "adapter"), ib.Face(arts, lay.ADAPTER, "adapter_under", True)
    k = f.k
    (x, y, z), (w, _h) = lay.ADAPTER.at, lay.ADAPTER.size
    f.parts(lay.ADAPTER_PARTS)
    cx = x + w / 2 - 5
    k.box(31, 9, 12, "header", cx, y - 5, z)
    for i in range(18):
        for j in range(2):
            q = cx + (i - 8.5) * 1.3
            k.wire(
                [(q, y - 9.4, z + 9 - j * 3), (q, y - 11.4 - j, z + 7 - j * 3), (q, y - 12.4 - j * 1.4, z)],
                0.24,
                "silver",
            )
    for s in (-1, 1):
        k.box(6, 10, 11, "clamp", cx + s * 19, y - 5.4, z, taper=0.3)
    mx, my = lay.BOARD.place(*lay.MEZZ[:2])
    k.box(41, 5.6, z - 1.6 - (Z + 13), "cream", mx, my, Z + 13)
    return [f.plate(m, u), f.make(m), u.make(m)]


def memory(m, arts, i):
    """Memory module i, counted from the processor's side; chips on both faces."""
    k = ib.loose(arts)
    x, (w, h) = lay.SLOTS[i], lay.DIMM
    z, y0 = Z + 3, -(sum(lay.SLOT_Y) / 2) - w / 2
    name = "dimm_teal" if i < 2 else "dimm"
    k.box(1.3, w, h, "dimmgreen", x, y0 + w / 2, z, floor=True)
    picture(k, name, (x + 0.65, y0, z), (0, w, 0), (0, 0, h), 0.02)
    picture(k, name, (x - 0.65, y0 + w, z), (0, -w, 0), (0, 0, h), 0.02)
    for c in range(9):
        t, zc = 13 + c * 17.7, z + h - 13.6
        a, b = t - 5.2, t + 5.2
        part = (a / w, (h - 23.9) / h, b / w, (h - 3.3) / h)
        for s in (-1, 1):
            y = y0 + t if s > 0 else y0 + w - t
            k.box(1.3, 10.4, 20.6, "chip", x + s * 1.3, y, zc - 10.3, floor=True)
            picture(k, name, (x + s * 1.95, y - s * 5.2, zc - 10.3), (0, s * 10.4, 0), (0, 0, 20.6), 0.02, part)
    return [k.make("bits", m["print"])]


# --- card tray -------------------------------------------------------------------


def card_tray(m, arts):
    s = m["steel"]
    k = ib.loose(arts)
    out = []

    def box(size, at, r=0.0):
        out.append(geo.box("sheet", size, at, s, r, 1))

    x0, x1, y0, y1, top = 4.0, 129.0, -199.0, -13.0, 80.0
    yc = (y0 + y1) / 2
    out.append(
        geo.prism("sheet", [(x0, y0), (x1 + 2, y0), (x1 + 2, y1 - 6), (x1 - 3, y1), (x0, y1)], "z", FLOOR, FLOOR + 1, s)
    )
    box((1, y1 - y0, 4), (x1 + 1.6, yc - 3, FLOOR - 4))
    box((1, y1 - y0, top - 26), (x0, yc, 26))  # wall behind the riser
    box((9, y1 - y0, 1), (x0 + 4, yc, top - 1))
    wall = geo.prism(
        "sheet", [(x0, 40), (x1 - 6, 40), (x1 + 2, 44), (x1 + 2, top + 1), (x0, top + 1)], "y", y0 - 1, y0, s
    )
    geo.cut(
        wall,
        [
            geo.box("s", (26, 6, 9), (112, y0, 62), None, 2.4),
            geo.cylinder("s", 2.4, y0 - 4, y0 + 4, "y", None, (54, 68), 14),
        ],
        s,
    )
    out.append(wall)
    box((x1 - x0 - 4, 8, 1), ((x0 + x1) / 2 - 2, y0 + 3.4, top))
    box((6, 1, 26), (x1 + 0.6, y0 + 1, 46))
    out.append(geo.prism("sheet", [(30, 26), (58, 46), (58, 62), (30, 62)], "y", y0 - 2.4, y0 - 1.4, s))
    box(
        (x1 - x0 - 12, 1, 26), ((x0 + x1) / 2, y1 - 2, FLOOR)
    )  # rear wall with the slanting guide of the card's bracket
    out.append(
        geo.hull(
            "sheet",
            [(18, y1 - 3, 76), (18, y1 - 25, 72), (124, y1 - 11, 72), (124, y1 - 3, 76)],
            [(18, y1 - 3, 77), (18, y1 - 25, 73), (124, y1 - 11, 73), (124, y1 - 3, 77)],
            s,
        )
    )
    # riser: stands in the long socket of the main board and passes through the floor
    x, (ry, ln) = 9.6, (-114.5, 140.0)
    k.box(1.6, ln, 60, "pcb", x, ry, 14, floor=True)
    picture(k, "riser", (x + 0.8, ry - ln / 2, 34), (0, ln, 0), (0, 0, 40), 0.03)
    picture(k, "riser", (x - 0.8, ry + ln / 2, 34), (0, -ln, 0), (0, 0, 40), 0.03)
    zc, a = 60.0, x + 0.8
    for s_ in (-1, 1):
        k.box(12, 129, 3.6, "cream", a + 6, ry, zc + s_ * 3 - 1.8, floor=True)
        for i in range(56):
            k.box(0.06, 0.9, 1.5, "tan", a + 12, ry + (i - 27.5) * 2.28, zc + s_ * 3 - 0.75)
    k.box(7, 129, 2.6, "contact", a + 3.5, ry, zc - 1.3)
    for d in (-63.6, -18.4, -1.6, 63.6):
        k.box(12, 1.8, 2.6, "cream", a + 6, ry + d, zc - 1.3)
    picture(k, "riser_label", (a + 2.4, ry + 10, zc + 4.8), (0, -76, 0), (7, 0, 0), 0.05)
    picture(k, "riser_code", (a + 2, ry + 58, zc + 4.8), (0, -36, 0), (8, 0, 0), 0.05)
    picture(k, "tray_words", (44, y0, 70), (-30, 0, 0), (0, 0, 3.2), 0.05)
    for px, py in ((x0 + 0.6, ry + 66), (x0 + 0.6, ry - 66)):
        k.at(px, py, 62, ry=90)
        k.tube([(3, 0), (3, 1.2), (1.8, 2)], "silver", n=12)
        k.at()
    return [*out, k.make("bits", m["print"])]
