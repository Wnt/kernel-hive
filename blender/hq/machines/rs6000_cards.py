"""IBM 7020-40P, inside: the system board with its memory, the riser, and the two cards in it. Unit frame."""

import bits
import geo
import pipeline as pl
from inside import chip, crystal, header, legs, plate, power, shroud, small, tant

from machines import rs6000_layout as lay
from machines import rs6000_rear as rear

ZB = lay.ZB


def faced(mat, pics, edge, name, x, y0, y1, z0, z1, thick, right, left):
    """Upright board across x; `right` is the picture on its +x face, `left` the one on its -x face."""
    ob = geo.prism("bits_" + name, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x - thick / 2, x + thick / 2, mat)
    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if abs(f.normal.x) < 0.5:
                la[li].uv = edge
                continue
            pic, back = right if f.normal.x > 0 else left
            u0, v0, u1, v1 = pics[pic]
            s = (c.y - y0) / (y1 - y0)
            la[li].uv = (u0 + (u1 - u0) * (1 - s if back else s), v0 + (v1 - v0) * (c.z - z0) / (z1 - z0))
    return ob


def moulded_can(k, x, y, along, ln, tall=4.4):
    """Black moulded oscillator with four short legs."""
    k.at(x, y, ZB, 0 if along else 90)
    k.box(ln, 7.6, tall, "chip", z=0.3, taper=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(1.4, 1.2, 1.0, "tin", x=sx * ln * 0.2, y=sy * 4.2, z=0.05)


def pin_sink(k):
    """Black pin heat sink of the processor: 10 x 12 pins on a plate."""
    x, y = lay.CHIPS["U39"][0][:2]
    k.at(x, y, ZB + 3.9)
    k.box(39.4, 41.0, 3.0, "socket")
    for i in range(12):
        for j in range(10):
            k.box(1.7, 2.3, 13.0, "socket", x=(i - 5.5) * 3.42, y=(j - 4.5) * 4.12, z=3.0)


def regulator_sink(k):
    x, y = lay.at(*lay.SINK)
    x += 2.0
    k.at(x, y, ZB + 0.6).box(2.6, 26, 26, "socket", floor=True)
    for s in (-1, 1):
        k.at(x, y + s * 13.4, ZB + 0.6).box(7, 6, 26, "socket", floor=True)
        for deg, ln in ((-78, 17), (-46, 14), (-12, 11), (24, 12), (62, 14)):
            k.at(x, y + s * 14.5, ZB + 0.6, s * 90 + s * deg).box(ln, 1.7, 26, "socket", x=ln / 2 + 1, floor=True)
    k.at(x + 1.3, y, ZB + 5).box(1.4, 11, 19, "gold", x=0.7)
    k.box(4.4, 11, 9, "transistor", x=3.4, z=-1)
    for q in (-3, 0, 3):
        k.box(0.6, 1.0, 5, "tin", x=3, y=q, z=-4.8)
    k.tube([(2.6, 1.4), (2.6, 3.0)], "solder", "x", 6)
    k.at(x, y, ZB + 20.5).tube([(3.4, -4.2), (3.4, -1.3)], "solder", "x", 6)
    k.tube([(1.5, -9), (1.5, -4.2)], "solder", "x", 8)
    k.tube([(3.2, 2.7), (2.6, 5.0)], "solder", "x", 12)


def coin(k):
    x, y = lay.at(*lay.COIN)
    k.at(x, y, ZB).tube([(12.3, 0.05), (12.3, 5.2), (11.8, 5.6), (10.4, 5.6), (10.4, 2.0)], "socket", "z", 36)
    k.tube([(10.0, 1.9), (10.0, 4.8), (9.4, 5.1)], "cellsteel", "z", 36)
    k.at(x + 9.2, y, ZB + 5.0).box(6.4, 4.2, 0.5, "tin")
    for s in (-1, 1):
        k.at(x - 8.8, y + s * 6.4, ZB + 4.6, s * 35).box(4.6, 4.4, 1.1, "socket")


def socket_strip(k, x, y, w, ln, tall, col, pic):
    """Card-edge socket standing on the board, open at the top."""
    k.at(x, y, ZB, 90).box(ln, w, tall - 0.4, col, z=0.05)
    k.label(pic, ln, w, z=tall)
    for s in (-1, 1):
        k.box(ln, 0.8, 0.8, col, y=s * (w / 2 - 0.4), z=tall - 0.4)


def dimm_sockets(k):
    for i, (x, y) in enumerate(zip(lay.DIMM_X, lay.DIMM_Y, strict=True)):
        k.at(x, y, ZB)
        for s in (-1, 1):
            k.box(2.3, 138, 7.4, "socket", x=s * 2.3, z=0.05)
        k.box(2.3, 138, 2.6, "socket", z=0.05)
        for s in (-1, 1):
            k.box(6.9, 4.4, 13.5, "socket", y=s * 71.0, z=0.05)
            k.box(5.0, 3.0, 9.0, "socket", y=s * 72.0, z=11)
        k.box(4.4, 6.4, 2.2, "yellowbox" if i == 0 else "beige", y=76.2, z=18.4, floor=True)
        k.box(3.2, 2.4, 14, "beige", y=74.4, z=5)


def mainboard(m, uv, rects, br):
    x0, x1, y0, y1 = lay.BOARD
    ob = plate(m, br, "main", "main", x0, x1, y0, y1, ZB)
    k = bits.Kit(uv, rects)
    for ref, q in lay.CHIPS.items():
        k.at(q[0][0], q[0][1], ZB)
        chip(k, ref, q)
    pin_sink(k)
    regulator_sink(k)
    coin(k)
    fx, fy = lay.FLASH
    k.at(fx, fy, ZB).box(18.4, 19.4, 3.4, "socket", z=0.05)
    legs(k, 9, (14, 14), (9.2, 9.7), 2.2, 0.5, 0, 0.5)
    k.at(fx, fy, ZB + 3.4).box(11.6, 14, 2.0, "chip", taper=0.2)
    for sx in (-1, 1):
        for i in range(9):
            k.box(1.8, 0.6, 0.5, "tin", x=sx * 6.7, y=(i - 4) * 1.27)
            if i in range(1, 8):
                k.box(0.6, 1.8, 0.5, "tin", x=(i - 4) * 1.27, y=sx * 7.9)
    k.label("flash", 9.6, 11.4, z=2.05)
    for u, v, along, ln in lay.CANS:
        moulded_can(k, *lay.at(u, v), along, ln)
    for u, v in lay.TANTS:
        k.at(*lay.at(u, v), ZB)
        tant(k, 7.6, 4.6, 3.0)
    for u, v in lay.CAPS:
        k.at(*lay.at(u, v), ZB).can(6.3, 16)
    for i, (u, v, _) in enumerate(lay.CRYSTALS):
        k.at(*lay.at(u, v), ZB)
        crystal(k, True)
        k.label(f"xtal{i}", 9.0, 2.8, z=3.42)
    for u, v, s in lay.REGS:
        x, y = lay.at(u, v)
        k.at(x, y, ZB)
        power(k, 10.4, 19, "u")
        k.at(x, y - 0.6, ZB, -90).label(s, 8.4, 8.6, x=0.9, z=4.36)
        k.at(x, y - 7.2, ZB).tube([(1.9, 1.42), (1.9, 1.46)], "black", "z", 12)
    for u, v in lay.FUSES:
        k.at(*lay.at(u, v), ZB)
        k.box(4.8, 8.6, 1.0, "tin", z=0.05)
        k.box(5.0, 6.6, 3.2, "white", z=0.05, taper=0.2)
    for u, v in lay.CHOKES:
        k.at(*lay.at(u, v), ZB)
        small(k, False, 5.2, 3.2, False, 2.2)
    for i, (u, v) in enumerate(lay.SMALL):
        k.at(*lay.at(u, v), ZB)
        small(k, i % 3 > 0, 3.2, 1.8, i % 4 == 0, 1.0)
    x, y, ln, w = *lay.at(*lay.CARRIER[:2]), *lay.CARRIER[2:]
    k.at(x, y, ZB + 4.8).box(ln, w, 1.4, "teal", floor=True)
    k.box(13.4, 4.4, 3.2, "chip", x=-0.4, y=0.6, z=1.4, taper=0.2)
    for sx in (-1, 1):
        k.box(1.4, 3.8, 1.0, "tin", x=-0.4 + sx * 7.4, y=0.6, z=1.4)
        k.box(1.2, 8, 4.8, "socket", x=sx * 13, z=-4.8)
    # connectors
    socket_strip(k, *lay.RISER, "socketbrown", "risersock")
    socket_strip(k, *lay.CACHE, "conn", "cache")
    dimm_sockets(k)
    for (px, py, w, ln, tall), cols, col in (
        (lay.P_SCSI, 25, "yellowbox"),
        (lay.P_FLOPPY, 17, "yellowbox"),
        (lay.P_PAR, 13, "beige"),
    ):
        k.at(px, py, ZB, -90)
        shroud(k, ln, w, tall, col, 1.1, 0.05)
        for i in range(cols):
            for j in (-1, 1):
                k.box(0.6, 0.6, 5.4, "gold", x=(i - (cols - 1) / 2) * 2.54, y=j * 1.27, z=1.6)
        k.box(4.6, 0.9, tall - 2, col, y=-w / 2 - 0.4, z=0.05)
    px, py, w, ln, tall = lay.P_POWER
    k.at(px, py, ZB, -90)
    k.box(ln, w, 3.4, "socket", z=0.05)
    k.box(ln, 1.6, tall, "socket", y=w / 2 - 0.8, z=0.05)
    for i in range(12):
        k.box(1.5, 0.9, 10.4, "tin", x=(i - 5.5) * 3.96, z=3.4)
        k.box(0.7, 1.6, 6.0, "socket", x=(i - 5) * 3.96, y=-w / 2 + 0.8, z=3.4)
    for (u, v), n in (
        ((1320, 1445), 3),
        ((1541, 1460), 3),
        ((1600, 1460), 4),
    ):  # red pin headers of the lock, reset and lamps
        k.at(*lay.at(u, v), ZB, -90).box(n * 2.2, 5.6, 5.0, "jumper", z=0.05, taper=0.2)
        for i in range(n):
            k.box(0.64, 0.64, 3.0, "gold", x=(i - (n - 1) / 2) * 2.1, z=5.0)
    k.at(*lay.at(1730, 1476), ZB, -90)
    header(k, 8, 2, 5.0)
    k.at(*lay.at(388, 463), ZB, -90)
    header(k, 5, 2, 5.0)
    k.at(*lay.P_FAN, ZB)
    k.box(3.2, 7.6, 3.0, "socket", z=0.05)
    k.at(*lay.AUDIO, ZB, -90)
    k.box(14, 6.0, 8.0, "white", z=0.05)
    for i in range(5):
        k.box(1.5, 2.6, 0.06, "socket", x=(i - 2) * 2.5, z=8.05)
    x, y = lay.at(1310, 415)  # jumper with a black shunt
    k.at(x, y, ZB)
    header(k, 4, 1, 5.0)
    k.box(5.2, 2.6, 6.0, "black", x=-1.2, z=2.4)
    for px, py in lay.PADS:
        k.at(px, py, ZB, (px * 7) % 90)
        k.tube([(4.5, 0.02), (4.5, 0.9), (3.2, 1.1)], "solder", "z", 16)
        k.tube([(3.4, 0.9), (3.4, 3.6), (2.9, 4.2)], "solder", "z", 6)
        k.box(5.8, 0.9, 0.05, "black", z=4.2)
    k.at(*lay.at(785, 1490), ZB + 0.05, -90).label("fru", 31, 7.4)
    k.at(*lay.at(1013, 1478), ZB + 0.05, -90).label("board_bar", 30, 7.4)
    # bodies of the ports behind the rear panel
    for x, z in rear.JACKS:
        k.at(x - (1.6 if x > 0 else 0), 427.4, ZB).box(11.6, 14.4, 12.6, "black", z=0.05)
    for x, _ in (rear.S2, rear.S1):
        k.at(x, 427.6, ZB).box(31.4, 13.0, 12.4, "black", z=0.05)
        for i in range(5):
            k.box(0.8, 5.0, 1.0, "tin", x=(i - 2) * 2.77, y=-8.4, z=4)
        for s in (-1, 1):
            k.tube([(2.6, 12.45), (2.6, 12.6)], "tin", "z", 14)
            k.at(x + s * 12.5, 428, ZB)
            k.tube([(2.9, 12.4), (2.9, 12.8), (1.4, 12.8), (1.4, 12.5)], "tin", "z", 14)
            k.at(x, 427.6, ZB)
    for x, _ in (rear.MOUSE, rear.KEYB):
        k.at(x, 428.4, ZB).box(14.0, 14.0, 13.6, "tin", z=0.05)
        k.box(14.0, 5, 11.4, "black", y=-9.4, z=0.05)
    k.at(rear.SCSI[0], 427.0, ZB).box(50, 12, 10.6, "black", z=0.05)
    k.box(38, 7, 9.0, "zinc", y=-9.5, z=0.05)
    k.at(-99, 436.0, ZB).box(226, 0.7, 15, "tant", z=-3)  # copper-coloured shield strip behind the panel
    return [ob, k.make("bits_main2", m["bits"])]


def memory(m, uv, rects, i):
    """One module standing in its socket. `i` 0 is of an older type with larger chips."""
    ln, h = lay.DIMM
    x, y, z0 = lay.DIMM_X[i], lay.DIMM_Y[i], ZB + 2.9
    pic = "dimmold" if i == 0 else "dimm"
    ob = faced(
        m["bits"],
        {pic: rects[pic][0]},
        uv["olive"],
        f"dimm{i}",
        x,
        y - ln / 2,
        y + ln / 2,
        z0,
        z0 + h,
        1.27,
        (pic, True),
        (pic, True),
    )
    k = bits.Kit(uv, rects)
    top = z0 + h
    for s in (1, -1):

        def put(yy, down, s=s):
            k.at(x + s * 0.64, yy, top - down, 0 if s > 0 else 180, 90)

        if i == 0:
            for d in (8, 27.5, 47.5, 86, 106, 125.5):
                for down in (5.6, 15.4):
                    put(y + ln / 2 - d, down)
                    legs(k, 13, (6, 15.6), (3.8, 8.6), 1.4, 0.35, 0, 0.5, (0, 2))
                    k.box(7.6, 17.2, 3.0, "chip", z=0.2, taper=0.2)
            put(y + ln / 2 - 66.6, 9)
            k.box(12, 7.6, 2.4, "chip", z=0.2, taper=0.2)
            continue
        for n, d in enumerate(lay.DIMM_CHIPS):
            put(y + ln / 2 - d, 12.0)
            if n == 5:
                legs(k, 24, (6, 13.6), (7.7, 3.2), 1.0, 0.7, 0.6, 0.5, (1, 3))
                k.box(15.4, 6.4, 1.9, "chip", z=0.2, taper=0.2, top="buffer")
            else:
                legs(k, 13, (6, 15.6), (8.3, 3.8), 1.4, 0.35, 0, 0.45, (1, 3))
                k.box(16.6, 7.6, 2.9, "chip", z=0.2, taper=0.25, top="dram")
    return [ob, k.make(f"bits_dimmc{i}", m["bits"])]


def bead(k, x, y, z):
    """Dipped tantalum capacitor bent over on its two leads."""
    k.at(x, y, z)
    for s in (-1, 1):
        k.wire([(s * 1.2, -2.4, -0.1), (s * 1.0, -2.4, 2.0), (s * 0.7, -0.8, 2.6)], 0.28)
    k.at(x, y + 1.0, z + 2.5).tube(
        [(0.7, -2.3), (1.6, -1.5), (2.05, 0.1), (1.7, 1.5), (0.8, 2.2)], "paleorange", "y", 10
    )


def dip_socket(k, x, y, z, rz):
    k.at(x, y, z, rz)
    for s in (-1, 1):
        k.box(5.0, 36.0, 4.6, "socket", x=s * 7.6, z=0.05)
        k.box(10.4, 4.0, 4.0, "socket", y=s * 16.0, z=0.05)
        for i in range(14):
            k.box(1.7, 1.0, 0.06, "tin", x=s * 7.6, y=(i - 6.5) * 2.54, z=4.65)


def graphics(m, uv, rects, br):
    z = lay.ZP
    x0, x1, y0, y1 = lay.PCI
    ob = plate(m, br, "pci", "pci", x0, x1, y0, y1, z)
    k = bits.Kit(uv, rects)
    for ref, q in lay.PCI_CHIPS.items():
        k.at(q[0][0], q[0][1], z)
        chip(k, ref, q)
    for x, y, w, h in lay.VRAM:
        k.at(x, y, z)
        legs(k, 32, (1, 25.4), (w / 2, h / 2 - 0.6), 1.1, 0.7, 0.8, 0.5, (1, 3))
        k.box(w, h - 1.2, 2.3, "chip", z=0.2, taper=0.2, top="vram")
    for x, y, w, h, turn in lay.BI:
        k.at(x, y, z, turn)
        legs(k, 8, (1, 10.2), (5.5, 2.7), 0.9, 0.6, 0.6, 0.45, (1, 3))
        k.box(11.0, 5.4, 1.9, "chip", z=0.2, taper=0.15, top="bi")
    for x, y in lay.BEADS:
        bead(k, x, y, z)
    for i, (x, y, along) in enumerate(lay.PCI_SMALL):
        k.at(x, y, z)
        small(k, bool(along), 3.4, 1.8, i % 5 == 0, 0.9)
    k.at(*lay.PCI_XTAL, z)
    crystal(k, True)
    k.at(*lay.PCI_XTAL, z, 180).label("xtal2", 9.0, 2.8, z=3.42)
    dip_socket(k, *lay.PCI_DIP, z, 90)
    k.at(*lay.PCI_REG, z, 180)
    power(k, 10, 22, "u")
    k.at(*lay.PCI_FEATURE, z)
    header(k, 13, 2, 5.4)
    k.at(13.0 - 5.6, 235.0, z + 0.05, 180).label("fcc", 20.4, 5.6)
    k.at(-26.8, 409.0, z)
    k.box(16.6, 17.0, 12.4, "socket", z=0.05)
    k.at(-26.8, 407.4, z + 12.5, 180).label("astron", 15, 11)
    for s in (-1, 1):
        k.at(-26.8 + s * 12.3, 412.4, z).box(6.6, 11.6, 9.2, "socket", z=0.05)
        k.box(4.4, 6.0, 0.5, "tin", y=-4.0, z=9.3)
        k.at(-26.8 + s * 26, 418.5, z).box(9, 12, 1.0, "tin", z=0.05)  # feet of the bracket
        k.tube([(2.4, 1.0), (2.4, 2.2), (1.8, 2.8)], "solder", "z", 12)
    k.at(-71.8, 336.5, z - 1.58).box(8.6, 83, 1.56, "gold", floor=True)  # contact edge
    return [ob, k.make("bits_pci2", m["bits"])]


def ethernet(m, uv, rects, br):
    z = lay.ZI
    x0, x1, y0, y1 = lay.ISA
    ob = plate(m, br, "isa", "isa", x0, x1, y0, y1, z)
    k = bits.Kit(uv, rects)
    for ref, q in lay.ISA_CHIPS.items():
        k.at(q[0][0], q[0][1], z)
        chip(k, ref, q)
    for sx in (-1, 1):  # bumpers of the large chip
        for sy in (-1, 1):
            k.at(-130.5 + sx * 14.6, 324 + sy * 14.6, z, sx * sy * 45).box(4.4, 2.6, 2.8, "chip", z=0.4)
    for i, (x, y, along) in enumerate(lay.ISA_SMALL):
        k.at(x, y, z)
        small(k, bool(along), 2.6, 1.5, i % 4 == 0, 0.7)
    dip_socket(k, *lay.ISA_DIP, z, 0)
    k.at(-161.5, 331.4, z).box(13.6, 5.6, 4.2, "chip", z=0.2, taper=0.4)
    k.at(-136.4, 367.4, z).box(6.6, 6.2, 1.8, "chip", z=0.1)
    k.at(-133.4, 384.0, z).box(12.6, 15.6, 9.0, "chip", z=0.4, taper=0.5)
    k.at(-178.2, 386.0, z).box(13.8, 27.4, 8.0, "chip", z=0.4, taper=0.6)
    for s in (-1, 1):
        for i in range(8):
            k.box(1.2, 0.6, 1.6, "tin", x=s * 7.3, y=(i - 3.5) * 2.54, z=0.05)
    k.at(-161.8, 372.0, z, 90).axial(9.6, 1.4, 14, "wred")
    k.at(-130.6, 400.6, z).axial(9.0, 1.7, 14, "white")
    k.at(-190.4, 347.3, z + 0.06).label("mac", 13.2, 38.4)
    # connector bodies behind the bracket: BNC, AUI, RJ-45
    k.at(-113.2, 411.0, z).box(14.4, 27.0, 12.6, "socket", z=0.05)
    k.at(-144.6, 415.4, z).box(30, 18.4, 12.0, "socket", z=0.05)
    for s in (-1, 1):
        k.at(-144.6 + s * 17.4, 417.0, z).box(4.6, 13, 9.6, "tin", z=0.05)
        k.at(-144.6 + s * 17.4, 411.6, z + 9.6).tube([(2.6, 0.05), (2.6, 0.6), (1.4, 0.8)], "solder", "z", 14)
    k.at(-176.2, 416.0, z).box(16.0, 15.2, 12.4, "socket", z=0.05)
    for i in range(8):
        k.wire(
            [((i - 3.5) * 1.02, -4, 12.55), ((i - 3.5) * 1.02, -7.5, 11.0), ((i - 3.5) * 1.02, -9, 0.3)], 0.22, "gold"
        )
    return [ob, k.make("bits_isa2", m["bits"])]


def riser(m, uv, rects, br):
    y0, y1 = lay.RISER_Y
    x = lay.RISER_X
    ob = faced(m["boards"], br, br["edge"], "riser", x, y0, y1, *lay.RISER_Z, 1.6, ("riserp", False), ("riseri", True))
    k = bits.Kit(uv, rects)
    for z in lay.PCI_Z:  # socket: its mouth looks to +x
        k.at(x + 0.8, 336.5, z - 0.8, 0, 90)
        k.box(3.4, 85, 17.0, "white", x=-2.6)
        k.box(3.4, 85, 17.0, "white", x=2.6)
        k.box(1.8, 85, 6.0, "white")
        for s in (-1, 1):
            k.box(8.6, 1.4, 17.0, "white", y=s * 43)
    for z in lay.ISA_Z:
        k.at(x - 0.8, 337.0, z - 0.8, 180, 90)
        k.box(3.4, 138, 13.0, "socket", x=-2.6)
        k.box(3.4, 138, 13.0, "socket", x=2.6)
        k.box(1.8, 138, 5.0, "socket")
    for y in (275, 281.5, 392.5, 401):  # yellow capacitors at both ends of the upper socket
        k.at(x + 0.8, y, 92, 0, 90)
        tant(k, 6.6, 3.8, 2.4)
    for y in (276, 283, 395, 402):
        k.at(x + 0.8, y, 62, 0, 90)
        tant(k, 6.6, 3.8, 2.4)
    for y in (253, 260):
        k.at(x + 0.8, y, 80, 0, 90)
        small(k, True, 3.4, 1.9, True, 0.9)
    return [ob, k.make("bits_riser2", m["bits"])]
