"""Boards of the Silicon Graphics 540 as solids: system board, processors, voltage regulators, memory, flat panel card, digital video option.

Frame of `sgi540_layout`: seen from the open side, x from the rear to the front, y up, z towards the viewer.
"""

import geo
from machines.indy import boards as ib
import pipeline as pl

from machines.sgi540 import layout as lay
from machines.o2.boards import picture, pin_sink, plate

Z = lay.Z
on = lay.on


def materials(a):
    m = {}
    m["ink"] = m["print"] = pl.material(
        "ink", "#ffffff", 0.5, tex=f"{a}/sgi540_inside.png", shine=f"{a}/sgi540_shine.png"
    )
    m["galv"] = pl.material("galv", "#c4cac9", 0.36, 0.6, grain=a, normal=0.05, speck=f"{a}/galv.png")
    m["pale"] = pl.material("pale", "#c3c9cb", 0.42, 0.25, grain=a, normal=0.04)
    m["bay"] = pl.material("bay", "#1b1c1f", 0.42, grain=a, normal=0.35)
    m["alu"] = pl.material("alu", "#d2d3d2", 0.34, 0.6)
    return m


def board_xy(px, py):
    """Board photo -> plane."""
    return on(*lay.ph(px, py))


def _cans(k, f):
    r, tall = lay.CAN, 9.6
    for px, py, _ in lay.CANS:
        x, y = lay.ph(px, py)
        k.at(*f.b.place(x, y), f.z)
        k.tube([(r, 1.2), (r, tall - 0.6), (r * 0.94, tall - 0.02)], "silver", n=16)
        k.box(2 * r + 0.5, 2 * r + 0.5, 1.2, "chip")
        k.at()
        q, e = r * 0.95, r * 0.7
        pts = [(q, 0), (e, -e), (0, -q), (-e, -e), (-q, 0), (-e, e), (0, q), (e, e)]
        f.quad([(x + a, y + b, tall) for a, b in pts], [(x + a, y + b) for a, b in pts])


def _header(k, x, y, w, h, tall, col="header"):
    """Open box of a cable socket."""
    for s in (-1, 1):
        k.box(w, 1.2, tall, col, x, y + s * (h / 2 - 0.6), Z)
        k.box(1.2, h, tall, col, x + s * (w / 2 - 0.6), y, Z)
    k.box(w, h, 1.6, col, x, y, Z)
    n = int((w - 5) / 2.54)
    for i in range(n):
        for s in (-1, 1):
            k.box(0.64, 0.64, tall - 3, "gold", x + (i - (n - 1) / 2) * 2.54, y + s * 1.27, Z + 1.6)


def _regulator_socket(k, x, y):
    k.box(74, 7.6, 11, "bone", x, y, Z)
    n = 30
    picture(k, "pins30", (x - n * 1.17, y - 2.6, Z + 11), (n * 2.34, 0, 0), (0, 5.2, 0), 0.03)
    for s in (-1, 1):
        k.box(5.2, 9, 14.5, "bone", x + s * 39, y, Z)
        k.box(3.4, 5, 3, "bone", x + s * 40.4, y - 2, Z + 14.5, taper=0.5)


def _memory_socket(k, x, y):
    w = lay.DIMM[0] + 5
    for s in (-1, 1):
        k.box(w, 2.2, 7.4, "header", x, y + s * 2.1, Z)
    k.box(w, 2, 2.6, "black", x, y, Z)
    k.box(3, 6.4, 13, "header", x + w / 2 + 1, y, Z, taper=0.4)
    k.box(4.6, 5.2, 15, "bone", x - w / 2 - 1.6, y, Z, taper=0.5)
    k.box(5.4, 3.8, 3.4, "bone", x - w / 2 - 4, y, Z + 12, taper=0.4)


def _rear_sockets(k):
    """Back of the sockets in the rear panel; heights from the straight rear photo."""
    for pz, h, deep, tall, col in ((792, 14, 21, 16, "tin"), (843, 7, 14, 13, "header"), (879, 7, 14, 13, "header"), (925, 13.6, 14, 17, "tin"), (1002, 31, 12, 13, "header"), (1106, 31, 12, 13, "header"),
                                  (1171, 12, 14, 26, "header"), (1249, 25, 12, 28, "header"), (1309, 12, 12, 28, "header"), (1353, 14, 13, 28, "header")):  # fmt: skip
        k.box(deep, h, tall, col, 3.4 + deep / 2, 29.5 + (1960 - pz) / 2.96, Z)
    k.box(
        12, 53, 13, "tin", 9.4, 29.5 + (1960 - 1055) / 2.96, Z + 14
    )  # parallel port, over the serial and display sockets


def _large_chips(k):
    x, y = on(*lay.GOLD)
    k.box(34, 40, 3, "chip", x, y, Z)
    pin_sink(k, x, y, Z + 3, 30, 44, 8, 14, 15, "goldpin", 2.4, 0.42)
    k.box(5, 46, 1.4, "silver", x, y, Z + 12)
    for s in (-1, 1):
        k.box(5, 1.4, 12, "silver", x, y + s * 23.4, Z)
    x, y = on(*lay.COOLER)
    k.box(38, 38, 3, "chip", x, y, Z)
    pin_sink(k, x, y, Z + 3, 40, 40, 7, 7, 7, "finblack", 2.4, 0.5)
    k.at(x, y, Z + 12.4)
    k.tube([(20, 0), (20, 9.6), (18.4, 9.6), (18.4, 3)], "fan", n=28)
    k.tube([(12, 1), (12, 9.2)], "fanhub", n=24)
    for s in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.box(6, 6, 9.6, "fan", s[0] * 16.4, s[1] * 16.4)
    for i in range(7):
        k.at(x, y, Z + 15, rz=i * 360 / 7)
        k.box(6.6, 1.2, 5, "fan", 15, 0, 0)
    k.at()
    picture(k, "cooler", (x - 11.4, y - 11.4, Z + 21.6), (22.8, 0, 0), (0, 22.8, 0), 0.05)
    hx, hy = board_xy(673, 1415)
    k.box(7, 9, 8, "brown", hx, hy, Z)
    for i, c in enumerate(("red", "black")):
        k.wire(
            [
                (x + 14, y + 16, Z + 20),
                (x + 19, y + 10 + i, Z + 22),
                (hx - 3 + i, hy + 22, Z + 16),
                (hx - 1 + i * 2, hy, Z + 8),
            ],
            0.7,
            c,
            5,
        )


def system_board(m, arts):
    f, u = ib.Face(arts, lay.MAIN, "main"), ib.Face(arts, lay.MAIN, "pcb", True)
    k = f.k
    out = [plate(f, m, u, lay.EDGE)]
    f.smalls("sgi540_main")
    f.parts(lay.PARTS)
    _cans(k, f)
    for x, y in lay.SOCKETS:
        _memory_socket(k, x, y)
    a, b = lay.PCI_X
    for i, y in enumerate(lay.PCI):
        k.box(b - a, 8.4, 11.2, "bone", (a + b) / 2, y, Z)
        picture(k, "pci", (a, y - 4.2, Z + 11.2), (b - a, 0, 0), (0, 8.4, 0), 0.03)
        jx, jy = on(41, lay.TOP - y - 2)  # jumpers beside each slot
        for t in (-1, 1):
            k.box(5, 4.4, 6, "black", jx, jy + t * 2.7, Z)
        k.box(24, 9, 10, "header", 331, y, Z)  # guide for the far end of a long card
        for t in (-1, 1):
            k.box(24, 1.4, 9, "header", 331, y + t * 3.2, Z + 10)
    for x, y in lay.VRM:
        _regulator_socket(k, x, y)
    x0, x1 = lay.CPU_X
    for y in lay.CPU:
        cy = y + 11
        for t in (-1, 1):
            k.box(x1 - x0 + 2, 3.2, 9, "header", (x0 + x1) / 2, cy + t * 3.2, Z)
        k.box(x1 - x0 + 2, 3.4, 5, "black", (x0 + x1) / 2, cy, Z)
    # battery cell standing in its holder
    x, y = on(*lay.CELL)
    k.box(23, 15, 3, "header", x, y, Z)
    k.at(x, y, Z + 3)
    k.tube([(10, 0), (10, 2.6), (9.4, 3.2)], "silver", n=30)
    k.at()
    for s in (-1, 1):
        k.box(5, 8, 5.4, "clamp", x + s * 11, y - s * 3, Z, taper=0.6)
    _large_chips(k)
    _rear_sockets(k)
    _header(k, *lay.IDE, 56, 9, 9)
    _header(k, *lay.FDD, 48, 9, 9)
    for x, y in lay.POWER:
        k.box(52, 10, 9, "bone", x, y, Z)
        for i in range(12):
            for t in (-1, 1):
                k.box(3.0, 3.0, 0.05, "black", x + (i - 5.5) * 4.2, y + t * 2.2, Z + 9)
    x, y = 83, 222
    k.box(60, 7, 8, "header", x, y, Z)  # socket of the digital video option
    k.box(56, 2, 0.05, "tan", x, y, Z + 8)
    x, y = board_xy(232, 1112)  # tall pale socket at the rear edge
    k.box(7, 27, 9, "bone", x, y, Z)
    k.box(2.6, 23, 0.05, "tan", x, y, Z + 9)
    x, y = board_xy(1074, 737)
    _header(k, x, y, 22, 7, 7)
    for px, py, c in (
        (1060, 678, "bwire"),
        (1100, 684, "bwire"),
        (948, 935, "bone"),
        (692, 1417, "relayyellow"),
        (1206, 922, "relayyellow"),
        (1450, 693, "relayyellow"),
        (975, 690, "header"),
    ):
        x, y = board_xy(px, py)
        for i in range(2):
            k.box(3.2, 5, 6, c, x + i * 3.6, y, Z)
    for y in lay.DISKS:  # SCA sockets; hidden behind the disks in every photo: ESTIMATE
        x = 402
        k.box(58, 8, 11, "header", x, y + 13, Z)
        k.box(54, 3, 0.05, "black", x, y + 13, Z + 11)
    # brackets that hold the processors by pairs, two brass screws at each end
    for pair in (0, 2):
        y0, y1 = lay.CPU[pair] - 2, lay.CPU[pair + 1] + 25
        for s, x in ((-1, lay.RAIL_X[0]), (1, lay.RAIL_X[1])):
            out.append(geo.box("rail", (4, y1 - y0, 126), (x - s * 2, (y0 + y1) / 2, Z), m["bay"], 0.6, 1))
            k.box(11, 32, 1.6, "silver", x - s * 6, y0 + 36, Z + 118)
            k.box(8, 5, 126, "shell", x - s * 6, y0 + 36, Z)
    return [*out, f.make(m)]


def processor(m, arts, i):
    """Pentium III Xeon: black cartridge on its edge, a finned sink on its upper face, the black bar to pull it by."""
    k = ib.loose(arts)
    y, (x0, x1) = lay.CPU[i], lay.CPU_X
    cx, w = (x0 + x1) / 2, x1 - x0
    z0, z1 = Z + 6, Z + 127
    b = m["bay"]
    out = [geo.box("cartridge", (w, 14, z1 - z0 - 10), (cx, y + 11, z0 + 10), b, 1.2, 2)]
    out.append(geo.box("cartridge", (w - 8, 3, z1 - z0 - 18), (cx, y + 19, z0 + 14), b, 0.6, 1))
    k.box(w - 22, 1.6, 12, "pcb", cx, y + 11, z0)
    for j in range(46):
        for t in (-1, 1):
            k.box(1.5, 0.1, 6, "gold", x0 + 14 + j * (w - 28) / 45, y + 11 + t * 0.85, z0 + 1)
    # the bar: lip above, two ledges, wider in the middle
    bar = [
        (x0 - 1, z1 - 2),
        (x1 + 1, z1 - 2),
        (x1 + 1, z1 + 8),
        (cx + 31, z1 + 8),
        (cx + 26, z1 + 12),
        (cx - 26, z1 + 12),
        (cx - 31, z1 + 8),
        (x0 - 1, z1 + 8),
    ]
    for a, h, e in ((y, 5, 0), (y + 7, 4, 1.5), (y + 13.4, 5.6, 3)):
        pts = [(px, pz - (e if pz > z1 else 0)) for px, pz in bar]
        ob = geo.prism("bar", pts, "y", a, a + h, b, 0.8, 1)
        out.append(ob)
    k.box(w - 4, 17, 6, "shell", cx, y + 9.4, z1 - 1)
    # sink: a plate and 17 fins
    s0, s1 = z0 + 16, z1 - 2
    k.box(136, 3.4, s1 - s0, "bright", cx, y + 22, s0, floor=True)
    for j in range(17):
        k.box(5.8, 19, s1 - s0, "bright", cx + (j - 8) * 8.1, y + 33, s0, floor=True)
    for s in (-1, 1):
        k.at(cx + s * 47, y + 23.6, s1 - 6, rx=-90)
        k.tube([(4, 0), (4, 1.6), (2.4, 2.4)], "silver", n=14)
        k.at()
        # the two screws and the tie of the retention end
        x = cx + s * (w / 2 + 4)
        k.box(9, 9, 2, "shell", x, y + 11, z1 - 1)
        k.at(x, y + 11, z1 + 1)
        k.tube([(3.4, 0), (3.4, 1.4), (2.2, 2.4)], "brass", n=14)
        k.box(3.8, 0.7, 0.05, "chip", z=2.4)
        k.box(0.7, 3.8, 0.05, "chip", z=2.4)
        k.at()
    return [*out, k.make("bits", m["print"])]


def regulators(m, arts):
    """Seven cards on edge, three rows of cans and a ring core on the lower face of each."""
    k = ib.loose(arts)
    w, h = lay.VRMB.size
    for n, (x, y) in enumerate(lay.VRM):
        z0 = Z + 4
        k.box(w - 4, 1.6, h, "modgreen", x, y, z0, floor=True)
        picture(k, "regulator", (x + w / 2 - 2, y + 0.8, z0 + 0), (-(w - 4), 0, 0), (0, 0, h), 0.03)
        cols = ("capdeep", "capnight") if n % 2 else ("capnight", "capdeep")
        for row, zz in enumerate((z0 + 24, z0 + 36, z0 + 48)):
            if row == 0 and n not in (3,):
                continue
            for i, px in enumerate((-31, -21, -11, 9.6, 19.6, 29.6)):
                k.at(x + px, y - 0.8, zz, rx=90)
                k.tube([(4.3, 0), (4.3, 13.6), (3.9, 14)], cols[i // 3], n=12)
                k.tube([(3.2, 14), (3.2, 14.05)], "psugrey", n=10)
        k.at(x - 0.8, y - 7, z0 + 42, rx=0)
        k.tube([(4.2, -6), (6, -5), (6, 5), (4.2, 6), (3, 5)], "cream", "y", 14)
        for i in range(8):
            a = i * 45
            k.at(x - 0.8, y - 7, z0 + 42, ry=a)
            k.box(1.5, 13.4, 2.6, "copper", 0, 0, 4.4)
        k.at()
    return [k.make("bits", m["print"])]


def memory(m, arts):
    """24 modules in four groups of six."""
    k = ib.loose(arts)
    w, h = lay.DIMM
    for x, y in lay.SOCKETS:
        z0 = Z + 2.8
        k.box(w, 1.2, h, "dimmgreen", x, y, z0, floor=True)
        for s in (-1, 1):
            o, u = ((x - w / 2, y - 0.6, z0), (w, 0, 0)) if s < 0 else ((x + w / 2, y + 0.6, z0), (-w, 0, 0))
            picture(k, "dimm", o, u, (0, 0, h), 0.02)
            for c in (-19.5, 0, 19.5):
                k.box(9.4, 0.9, 14.6, "chip", x + c, y + s * 1.05, z0 + h - 18.4, floor=True)
    return [k.make("bits", m["print"])]


def video_card(m, arts):
    """SD1100: two boards one above the other, a pale post at their front corner."""
    k = ib.loose(arts)
    w, d = lay.VIDEOB.size
    x0, z0 = 3.6, Z + 20
    for n, y in enumerate(lay.VIDEO):
        k.box(w, 1.6, d, "olive", x0 + w / 2, y - 4, z0, floor=True)
        top = y - 3.2
        picture(k, "video", (x0, top, z0 + d), (w, 0, 0), (0, 0, -d), 0.03)
        for a, b, p, q in (
            (30, 30, 28, 28),
            (70, 36, 20, 14),
            (60, 80, 28, 28),
            (26, 76, 12, 9),
            (26, 96, 12, 9),
            (30, 122, 13, 9),
            (60, 122, 12, 10),
            (80, 118, 9, 9),
        ):
            zz = z0 + b
            k.box(p, 2.4, q, "chip", x0 + a, top + 1.2, zz - q / 2, floor=True)
            picture(
                k,
                "video",
                (x0 + a - p / 2, top + 2.4, zz + q / 2),
                (p, 0, 0),
                (0, 0, -q),
                0.03,
                ((a - p / 2) / w, 1 - (b + q / 2) / d, (a + p / 2) / w, 1 - (b - q / 2) / d),
            )
        for i in range(5):
            k.box(
                6.4, 3, 3.8, "amber" if n else "relayyellow", x0 + 78 - i * 2.6, top + 1.5, z0 + 126 + i * 4, floor=True
            )
        for i in range(4):  # rear of the sockets
            z = z0 + 48 + i * 22
            k.box(12, 11, 13, "tin", x0 + 6, top + 5.5, z, floor=True)
    y0, y1 = lay.VIDEO[1] - 3.2, lay.VIDEO[0] - 4.8
    for x, z in ((x0 + 84, z0 + d - 8), (x0 + 84, z0 + 14), (x0 + 16, z0 + 14)):
        k.box(6, y1 - y0, 6, "bone", x, (y0 + y1) / 2, z, floor=True)
    k.box(50, 7, 14, "header", 79, lay.VIDEO[1] - 0.4, Z + 9, floor=True)
    k.box(20, y1 - y0, 40, "tan", x0 + 60, (y0 + y1) / 2, z0 + 24, floor=True)
    return [k.make("bits", m["print"])]


def panel_card(m, arts):
    """Card of the flat panel: an L of 45 x 85 mm (figure 2-6), its chips ESTIMATED."""
    k = ib.loose(arts)
    z = Z + 18
    pts = [(5, 441), (50, 441), (50, 356), (27, 356), (27, 388), (5, 388)]
    ob = geo.prism("card", pts, "z", z, z + 1.6, m["print"])
    r = arts["pcb"]
    ib.paint(ob, lambda p: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2))
    k.box(10, 33, 9.4, "header", 9.4, 413, z + 1.6)
    k.box(20, 20, 2.4, "chip", 32, 420, z + 1.6)
    k.box(9, 12, 2, "chip", 40, 392, z + 1.6)
    k.box(9, 12, 2, "chip", 40, 374, z + 1.6)
    k.box(6, 14, 6, "bone", 32, 366, z + 1.6)
    for x, y in ((24, 435), (44, 435), (44, 406), (34, 402), (24, 398)):
        k.box(3.4, 2.2, 1.6, "tan", x, y, z + 1.6)
    for x, y in ((45, 361), (45, 437)):
        ib.screw(k, x, y, z + 1.6, 2.6, 1.6)
    return [ob, k.make("bits", m["print"])]
