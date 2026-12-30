"""The logic board of the NeXTstation Color as a solid, with everything that stands on it, and its memory modules.

Frame of the slab: x from its middle, y from its front edge, z from the desk. Places: `next_layout`.
"""

from machines.indy import boards as ib
import pipeline as pl
from machines.next import layout as lay, slab

Z = lay.TOP


def materials(a, m):
    m["ink"] = pl.material("ink", "#ffffff", 0.5, tex=f"{a}/next_inside.png", shine=f"{a}/next_shine.png")
    m["zinc"] = pl.material("zinc", "#c9cdcb", 0.36, 0.6, grain=a, normal=0.06, speck=f"{a}/galv.png")
    m["alu"] = pl.material("alu", "#a5a7a6", 0.46, 0.6)
    m["bare"] = pl.material(
        "bare", "#8b8c90", 0.6, 0.3, grain=a, normal=0.35, speck=f"{a}/galv.png"
    )  # magnesium, unpainted
    m["ink"].name = "ink"
    return {**m, "print": m["ink"]}


def pins(k, x, y, n, rows, pitch=2.54, z=0.0, h=8.0, col="gold", along="x"):
    for i in range(n):
        for j in range(rows):
            u, v = (i - (n - 1) / 2) * pitch, (j - (rows - 1) / 2) * 2.54
            k.box(0.64, 0.64, h, col, x + (u if along == "x" else v), y + (v if along == "x" else u), z)


def shroud(k, x, y, w, d, h, col, z, n, rows, wall=1.4, floor=1.8, along="x", gap=0.0):
    """Open box with pins inside; `gap` is the key way in its front wall."""
    for s in (-1, 1):
        k.box(wall, d, h, col, x + s * (w - wall) / 2, y, z)
    if gap:
        for s in (-1, 1):
            e = (w - gap) / 2
            k.box(e, wall, h, col, x + s * (gap + e) / 2, y - (d - wall) / 2, z)
    else:
        k.box(w, wall, h, col, x, y - (d - wall) / 2, z)
    k.box(w, wall, h, col, x, y + (d - wall) / 2, z)
    k.box(w - 1, d - 1, floor, col, x, y, z)
    pins(k, x, y, n, rows, z=z + floor, h=h - floor - 1.5, along=along)


def simm_sockets(k):
    """Eight cream sockets, 7.62 mm apart, with the upright cheeks and metal springs that hold a module's ends."""
    yc, ln = lay.SIMM_Y
    for x in lay.SIMM_X:
        for s in (-1, 1):
            k.box(2.1, ln - 12, 8.4, "cream", x + s * 2.35, yc, Z)
        k.box(2.8, ln - 12, 3.2, "socket", x, yc, Z)
        for s in (-1, 1):  # contacts: a dotted line on each lip
            for i in range(24):
                k.box(1.0, 1.7, 0.05, "gold", x + s * 1.9, yc + (i - 11.5) * 4.2, Z + 8.4)
        for e in (-1, 1):
            y = yc + e * (ln / 2 - 3)
            for s in (-1, 1):
                k.box(1.9, 6, 17, "cream", x + s * 2.45, y, Z)
            k.box(6.8, 1.7, 19, "cream", x, yc + e * (ln / 2 - 0.85), Z)
            k.box(1.0, 1.0, 5, "silver", x + 2.4, yc + e * (ln / 2 - 5.4), Z + 15.5)


def zips(k):
    """Video and tag memory: narrow chips that stand on one edge, five and five."""
    for x, y in lay.ZIPS:
        k.box(2.9, 36, 9.6, "chip", x, y, Z + 1.6, taper=0.25)
        for s in (-1, 1):
            for i in range(14):
                k.box(0.3, 0.6, 2.4, "silver", x + s * 1.3, y - 16.6 + i * 2.54, Z)


def sink(k):
    px, py, w, d, nx, ny = lay.SINK
    x, y = lay.BOARD.place(px, py)
    z = Z + 5.4
    k.box(w, d, 2.0, "chip", x, y, z)
    for i in range(nx):
        for j in range(ny):
            k.box(
                2.3, 2.3, 9, "chip", x + (i - (nx - 1) / 2) * w / nx, y + (j - (ny - 1) / 2) * d / ny, z + 2, taper=0.2
            )


def rails(k):
    """Two bright stiffeners stand across the board; the rear one passes over the
    converter chip. Their feet are bent over and riveted down."""
    for y, turn in zip(lay.RAILS, (1, 1), strict=True):
        a, b = lay.RAIL
        k.box(b - a, 1.0, 8, "clamp", (a + b) / 2, y, Z + 5.8, floor=True)
        for x in (a + 1, 41, b - 2):
            k.box(8, 1.0, 6, "clamp", x, y, Z)
            k.box(8, 5.4, 1.0, "clamp", x, y + turn * 2.4, Z)
            k.at(x, y + turn * 3, Z + 1)
            k.tube([(1.7, 0), (1.5, 0.7)], "silver", n=10)
            k.at()


def power(k):
    """Twelve-way inlet of the supply: three rows of four."""
    x, y, w, d = lay.POWER
    k.box(w, d, 11, "header", x, y, Z)
    k.box(w + 1.2, 1.6, 15, "header", x, y + d / 2, Z)
    for i in range(4):
        for j in range(3):
            u, v = x + (i - 1.5) * 7.2, y + (j - 1) * 5.6
            k.box(4.6, 4.2, 0.05, "black", u, v, Z + 11)
            k.box(1.0, 1.0, 0.8, "silver", u, v, Z + 11.02)


def cell(k):
    """Holder and lithium cell; the sleeve goes round it with its words up."""
    x, y, w, d = lay.CELL
    k.box(w, d, 3, "header", x, y, Z)
    for s in (-1, 1):
        k.box(3.2, d, 17, "header", x + s * (w / 2 - 1.6), y, Z)
        k.box(0.5, 9, 13, "silver", x + s * (w / 2 - 3.5), y, Z + 3)
        k.box(w - 12, 1.8, 8, "header", x, y + s * (d / 2 - 0.9), Z)
    k.at(x, y, Z + 11.4, rx=-52)
    r = 8.4
    k.tube([(r - 1.6, -16.6), (r, -16.0), (r, 16.0), (r - 1.6, 16.6)], "silver", "x", 18)
    k.tube([(r + 0.06, -15.8), (r + 0.06, 15.8)], "paper", "x", 18, "cell")
    k.at()


def capacitors(k):
    for x, y, d, h in lay.CANS:
        k.at(x - lay.SHIFT, y, Z)
        r = d / 2
        k.box(d + 0.8, d + 0.8, 0.8, "black", taper=0.3)
        k.tube([(r * 0.96, 0.8), (r, 1.6), (r, h - 0.5), (r * 0.9, h, "captop")], "black", "z", 14)
        k.box(d * 0.62, 0.16, 0.03, "vent", z=h)
        k.box(0.16, d * 0.62, 0.03, "vent", z=h)
    x, y, d = lay.COIL
    k.at(x - lay.SHIFT, y, Z)
    k.box(d + 1, d - 1, 2.4, "black")
    k.tube(
        [(d / 2, 2.4), (d / 2, 4.2), (d / 2 - 1.8, 4.3), (d / 2 - 1.8, 10.5), (d / 2, 10.6), (d / 2, 13), (2, 13)],
        "black",
        "z",
        16,
    )
    x, y, d = lay.CHOKE
    k.at(x - lay.SHIFT, y, Z)
    k.tube(
        [(d / 2, 0), (d / 2, 1.4), (d * 0.36, 1.4, "copper"), (d * 0.36, 5.6), (d / 2, 5.6), (d / 2, 7)],
        "black",
        "z",
        14,
    )
    for col, spots, r in (("discblue", lay.BLUE, 5.2), ("discteal", lay.TEAL, 2.6)):
        for x, y in spots:
            k.at(x - lay.SHIFT, y, Z + r + 1.2, rx=62, rz=16)
            k.tube([(r * 0.7, -1.5), (r, -0.6), (r, 0.6), (r * 0.7, 1.5)], col, "z", 14)
    k.at()


def rear_bodies(k):
    """What stands behind the rear panel: the housings of the connectors and their legs."""
    y = slab.D - slab.PANEL - 0.6

    def dsub(x, w, n):
        k.box(w, 11, 10.6, "header", x, y - 7.6, Z + 1.2)
        k.box(w + 14, 3.2, 12, "header", x, y - 2.2, Z + 0.4)
        for s in (-1, 1):
            k.box(8, 9, 2.6, "header", x + s * (w / 2 + 3.4), y - 7, Z)
            k.at(x + s * (w / 2 + 3.6), y - 9, Z + 2.6)
            k.tube([(2.2, 0), (2.2, 1.2), (1.2, 1.6)], "silver", n=10)
            k.at()
        for i in range(n):
            u = x + (i - (n - 1) / 2) * 2.74
            k.wire([(u, y - 13, Z + 7.4), (u, y - 15.4, Z + 6.6), (u, y - 16, Z)], 0.36, "silver", 4)

    dsub(slab.DSP, 27, 8)
    dsub(slab.PRN, 19, 5)
    dsub(slab.MON, 41, 8)
    for dx in (-15.2, 11.6, 18.4):  # coaxial inserts of the display socket
        k.at(slab.MON - dx, y - 13, Z + 5.6, rx=90)
        k.tube([(2.5, 0), (2.5, 6), (1.2, 6.2)], "silver", n=10)
        k.at()
    for x in (slab.SERA, slab.SERB):
        k.box(14.4, 14.6, 13.4, "tin", x, y - 8.6, Z)
        k.box(8, 0.3, 6, "header", x, y - 16, Z + 2)
        for i in range(4):
            k.box(0.6, 3.4, 0.5, "silver", x + (i - 1.5) * 2.6, y - 17.6, Z)
    x = slab.SCSI
    k.box(41, 12, 10, "header", x, y - 8.4, Z + 1)
    k.box(59, 3.4, 11.4, "clamp", x, y - 2.4, Z + 0.4)
    for s in (-1, 1):
        k.box(9, 10, 1.2, "clamp", x + s * 25, y - 8.2, Z)
        k.at(x + s * 26, y - 9, Z + 1.2)
        k.tube([(2, 0), (1.7, 1)], "silver", n=10)
        k.at()
    for i in range(25):
        u = x + (i - 12) * 1.27
        k.wire([(u, y - 14.4, Z + 6), (u, y - 16.6, Z + 5), (u, y - 17.4, Z)], 0.26, "silver", 4)
    x = slab.RJ  # open metal cage with its springs, and the socket of the thin Ethernet
    k.box(15.6, 13, 12.6, "clamp", x, y - 8, Z)
    for i in range(8):
        k.box(0.5, 6, 0.4, "gold", x + (i - 3.5) * 1.3, y - 11, Z + 12.6)
    x = slab.BNC
    k.box(14.6, 15, 14.4, "header", x, y - 8.6, Z)
    k.at(x, y - 15, Z + 8, rx=90)
    k.tube([(4.6, 0), (4.6, 2.4), (2.4, 2.6)], "header", n=12)
    k.at()


def board(m, arts, ports):
    """`ports`: the connectors the closed machine already shows in its rear panel."""
    f, u = ib.Face(arts, lay.BOARD, "board"), ib.Face(arts, lay.BOARD, "board_under", True)
    k = f.k
    out = [f.plate(m, u)]
    f.parts(lay.PARTS)
    f.smalls("next")
    x, y, n = lay.ROM
    f.block(x, y, 18, n * 1.27 + 1.6, 4.2)
    f.block(x, y, 13.6, n * 1.27 + 0.6, 8.2, 4.4, 0.4)
    for x, y, s in (lay.CPU, lay.GATE, lay.RAMDAC):
        k.box(s, s, 1.6, "header", *f.b.place(x, y), Z)
        f.block(x, y, s, s, 5.4 if s < 48 else 5.0, 1.6)
    x, y, _ = lay.GATE
    f.block(x, y, 24.6, 24.6, 5.7, 5)
    x, y, w, h = lay.SLOT
    f.block(*lay.on(x, y), w, h, 11, 0, 0.3)
    for s in (-1, 1):
        k.box(7.2, 5, 17, "cream", x - lay.SHIFT, y + s * (h / 2 - 2.5), Z)
    for x, y, w, h in lay.WHITE:
        f.block(*lay.on(x, y), w, h, 5.2, 0, 0.2)
    x, y, w, h, t = lay.DCDC
    f.block(*lay.on(x, y), w, h, t, 0.8)
    x, y, w, h = lay.CRYSTAL
    f.block(*lay.on(x, y), w, h, 5.6, 0.4, 0.6)
    simm_sockets(k)
    zips(k)
    sink(k)
    rails(k)
    power(k)
    cell(k)
    capacitors(k)
    rear_bodies(k)
    x, y, w, h = lay.SCSI
    shroud(k, *f.b.place(x, y), w, h, 9.4, "header", Z, 25, 2, gap=5)
    x, y, w, h = lay.FLOPPY
    shroud(k, *f.b.place(x, y), w, h, 9.4, "header", Z, 17, 2, gap=5)
    x, y, w, h = lay.DISK_POWER
    shroud(k, x - lay.SHIFT, y, w, h, 10, "header", Z, 4, 1, 1.5, 2, "y")
    x, y = lay.FAN_PLUG
    k.box(6.4, 3, 6, "white", x - lay.SHIFT, y, Z)
    x, y = lay.PAD[:2]
    ib.screw(k, x - lay.SHIFT, y, Z, 3.6)
    return [*out, f.make(m), u.make(m), *ports]


def module(m, arts, i):
    """Memory module i, 0 beside the supply: chips on the side of the disk."""
    k = ib.loose(arts)
    x, (yc, _) = lay.SIMM_X[i], lay.SIMM_Y
    z, half = Z + 3.4, 107.95 / 2
    u0, v0, u1, v1 = arts["module"]

    def sheet(d, t0, t1, h0, h1):
        """Patch of the picture facing the disk; words run from the front to the rear."""
        q = ((t0, h0), (t1, h0), (t1, h1), (t0, h1))
        n = k._add([(x + d, yc - half + t, z + h) for t, h in q])
        k.poly([n, n + 1, n + 2, n + 3], [(u0 + t / 107.95 * (u1 - u0), v0 + h / 25.4 * (v1 - v0)) for t, h in q])

    k.box(1.27, 107.95, 25.4, "modgreen", x, yc, z, floor=True)
    sheet(0.66, 0, 107.95, 0, 25.4)
    for c in range(8):
        t = 9.6 + c * 12.66
        k.box(3.2, 10.2, 17.2, "chip", x + 2.24, yc - half + t, z + 6.2, floor=True)
        sheet(3.86, t - 5.1, t + 5.1, 6.2, 23.4)
    return [k.make("bits", m["print"])]
