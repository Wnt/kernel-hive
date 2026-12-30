"""The NeXTcube's boards as solids: 040 board, NeXTdimension, backplane, and their memory modules.

A board is built lying on its page (x to the rear, z out of the component side) and then set upright by `upright`.
Places: `nextcube_layout`. Heights by eye from photographs taken at an angle: ESTIMATED.
"""

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines.nextcube import layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

FEET = {"cpu": lay.CPU, "nd": lay.ND}


def materials(a, m):
    m["ink"] = pl.material("ink", "#ffffff", 0.5, tex=f"{a}/nextcube_inside.png", shine=f"{a}/nextcube_shine.png")
    m["zinc"] = pl.material("zinc", "#d6d9da", 0.36, 0.55, grain=a, normal=0.05, speck=f"{a}/galv.png")
    m["bare"] = pl.material("bare", "#85868a", 0.62, 0.3, grain=a, normal=0.35, speck=f"{a}/galv.png")  # magnesium, unpainted
    return {**m, "print": m["ink"]}


def upright(obs):
    """Lying page (a, b, height) -> machine (height, a, b)."""
    turn = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for o in obs:
        o.data.transform(turn)
        o.data.update()
    return obs


class Page(ib.Face):
    """A face of a board that also places kit parts by page millimetres."""

    def at(self, x, y, h=0.0, **kw):
        return self.k.at(*self.b.place(x, y), self.z + h, **kw)

    def box(self, x, y, w, h, tall, col, lift=0.0, **kw):
        self.k.at()
        self.k.box(w, h, tall, col, *self.b.place(x, y), self.z + lift, **kw)

    def grid(self, x, y, s, tall=4.6, lid=0.0):
        self.box(x, y, s - 1, s - 1, 1.4, "header")
        self.block(x, y, s, s, tall, 1.4)
        if lid:
            self.block(x, y, lid, lid, tall + 0.7, tall)

    def fins(self, x, y, w, h, nx, ny, foot):
        """Black pin heat sink."""
        self.box(x, y, w, h, 2.0, "black", foot)
        for i in range(nx):
            for j in range(ny):
                self.box(x + (i - (nx - 1) / 2) * w / nx, y + (j - (ny - 1) / 2) * h / ny, 1.9, 2.4, 10.5, "black", foot + 2, taper=0.25)

    def rail(self, x):
        """Clear anodised stiffener that stands across the board on three feet."""
        a, b = lay.RAIL_Y[0] - 2, lay.RAIL_Y[-1] + 2
        self.box(x, (a + b) / 2, 1.0, b - a, 7.0, "clamp", 1.2, floor=True)
        for y in lay.RAIL_Y:
            self.box(x + 1.4, y, 3.4, 6, 1.2, "clamp")
            self.at(x + 1.8, y, 1.2)
            self.k.tube([(1.5, 0), (1.3, 0.6)], "silver", n=8)
        self.k.at()

    def cans(self, table):
        for x, y, d, h in table:
            self.at(x, y)
            r = d / 2
            self.k.box(d + 0.6, d + 0.6, 0.8, "black")
            self.k.tube([(r * 0.96, 0.8), (r, 1.4), (r, h - 0.5), (r * 0.9, h, "captop")], "black" if d > 6 else "captop", "z", 12)
            self.k.box(r, 0.16, 0.03, "vent", z=h)
            self.k.box(0.16, r, 0.03, "vent", z=h)
        self.k.at()

    def zips(self, table, across, ln, th=2.9, tall=9.6):
        for x, y in table:
            w, h = (ln, th) if across else (th, ln)
            self.box(x, y, w, h, tall, "chip", 1.4, taper=0.2)
            w, h = (ln - 2, 2.4) if across else (2.4, ln - 2)
            self.box(x, y, w, h, 1.5, "silver")

    def modules(self, xs, yc, ln, filled, big):
        """Sockets with upright ends; the modules themselves are parts of their own."""
        col = "cream" if big else "socket"
        half = 4.0 if big else 3.1
        for x in xs:
            for s in (-1, 1):
                self.box(x + s * (half - 0.9), yc, 1.8, ln - 12, 7.4 if big else 5.4, col)
            self.box(x, yc, 2 * half - 3.4, ln - 12, 3.0, "socket" if big else "black")
            for e in (-1, 1):
                self.box(x, yc + e * (ln / 2 - 3), 2 * half, 6, 8 if big else 6, col)
                self.box(x - half + 1.2, yc + e * (ln / 2 - 2.4), 2.2, 4.6, 16 if big else 12, col)
                self.box(x + half - 1.4, yc + e * (ln / 2 - 5.0), 1.2, 1.4, 14 if big else 11, "silver" if big else col)

    def bus(self):
        """Black edge plug with its two bright ears; it reaches over the edge into the backplane."""
        a, b = lay.BUS
        self.box(1.0, (a + b) / 2, 19, b - a - 4, 11, "header", 0.4, floor=True)
        self.box(-9.2, (a + b) / 2, 1.6, b - a - 10, 7, "black", 2.4, floor=True)
        for y in (a, b):
            self.box(4, y, 12, 5, 7, "header")
            self.box(5, y, 5, 4.6, 1, "silver", 7)
        for i in range(30):
            self.box(11.4, a + 5 + i * 2.62, 2.0, 0.7, 5, "silver")

    def chokes(self):
        for x, y, d in lay.CHOKES:
            self.at(x, y)
            r = d / 2
            self.k.tube([(r, 0), (r, 1.4), (r * 0.72, 1.4, "copper"), (r * 0.72, 9), (r, 9), (r, 10.4)], "black", "z", 12)
        self.k.at()

    def dhousing(self, y, ln):
        """Housing of a D connector behind the rear strip."""
        x = lay.SIZE[0] - 5.4
        self.box(x, y, 10.8, ln, 11, "header", 0.6, floor=True)
        for s in (-1, 1):
            self.box(x + 1.4, y + s * (ln / 2 + 4), 8, 8, 4, "header")
            self.at(x - 0.6, y + s * (ln / 2 + 4), 4)
            self.k.tube([(2.2, 0), (2.2, 1.2), (1.2, 1.6)], "silver", n=8)
        self.k.at()


def bracket(k, x):
    """Bright sheet strip behind the black one: it holds the sockets and takes two screws in the shell. Upright frame."""
    y = 295.2
    k.box(20, 1.2, 284, "steel", x, y, 13, floor=True)
    k.box(20, 0.3, 284, "black", x, y + 0.75, 13, floor=True)
    k.box(1.2, 9, 262, "steel", x + 9.6, y - 5, 24, floor=True)


def board(m, arts, which, ports):
    """`ports`: the connectors which the closed machine already shows in this board's place."""
    page = FEET[which]
    f, u = Page(arts, page, which), ib.Face(arts, page, which + "_under", True)
    flat = [f.plate(m, u)]
    f.parts(lay.CPU_PARTS if which == "cpu" else lay.ND_PARTS)
    f.smalls("ncube" if which == "cpu" else "ndim")
    f.bus()
    (cpu_parts if which == "cpu" else nd_parts)(f)
    flat += [f.k.make("bits", m["print"]), *([u.k.make("bits", m["print"])] if u.k.v else [])]
    k = ib.loose(arts)
    bracket(k, -92.6 if which == "cpu" else 96.4)
    return [*upright(flat), k.make("bits", m["print"]), *ports]


def cpu_parts(f):
    for x, y, s in lay.GRIDS:
        f.grid(x, y, s, 4.6, 24)
    f.grid(*lay.DSP, 4.6, 24)
    f.grid(*lay.PROC)
    f.grid(*lay.BUS_CHIP, 5.0, 16)
    x, y, w, h, *_ = lay.SINKS[1]
    f.block(x, y, w + 2, h + 2, 4.0, 0.6)
    for q in lay.SINKS:
        f.fins(*q)
    f.rail(lay.RAIL)
    f.cans(lay.CANS)
    f.zips(lay.ZIPS, True, 33)
    f.modules(lay.SIMM30, *lay.SIMM30_Y, lay.FITTED, False)
    x, y, n = lay.ROM
    ln = n / 2 * 2.54
    f.block(x, y, 18, ln + 1.6, 4.2)
    f.block(x, y, 13.6, ln + 0.6, 8.0, 4.4, 0.4)
    x, y, w, h = lay.CELL  # battery in its holder
    f.box(x, y, w, h, 3, "header")
    for s in (-1, 1):
        f.box(x, y + s * (h / 2 - 1.4), w, 2.8, 15, "header")
        f.box(x, y + s * (h / 2 - 3.4), 8, 0.5, 12, "silver", 3)
    f.at(x, y, 11.4, rz=90, rx=-90)
    r = 8.2
    f.k.tube([(r - 1.6, -17.6), (r, -17.0), (r, 17.0), (r - 1.6, 17.6)], "silver", "x", 18)
    f.k.tube([(r + 0.06, -16.6), (r + 0.06, 16.6)], "paper", "x", 18, "cell")
    f.k.at()
    x, y, w, h = lay.SLOT  # cream socket for colour memory, not used by the cube
    f.block(x, y, w, h - 8, 9, 0, 0.3)
    for s in (-1, 1):
        f.box(x, y + s * (h / 2 - 2.5), 7.2, 5, 15, "cream")
    for x, y, n in lay.HEADERS:
        ln = n * 2.54 + 6
        for s in (-1, 1):
            f.box(x + s * 3.8, y, 1.2, ln, 9.2, "header")
            f.box(x, y + s * (ln / 2 - 0.6), 8.8, 1.2, 9.2, "header")
        f.box(x, y, 7, ln - 2, 1.8, "header")
        for i in range(n):
            for s in (-1, 1):
                f.box(x + s * 1.27, y + (i - (n - 1) / 2) * 2.54, 0.64, 0.64, 6, "gold", 1.8)
    x, y, w, h, t = lay.COIL
    f.box(x, y, w, h, t, "black")
    f.box(x, y, w - 6, h + 1.6, t - 3, "black", 1.5)
    top = lay.TOP - 305.0
    for py, ln in ((195, 27), (863, 19), (1260, 33)):
        f.dhousing(top + py / 5, ln)
    for py in (335, 415):
        f.box(lay.SIZE[0] - 5, top + py / 5, 14, 13.4, 12.4, "steel")
    f.box(lay.SIZE[0] - 3, top + 602 / 5, 12, 36, 9, "header", 1)
    for i in range(25):
        f.box(lay.SIZE[0] - 11, top + 602 / 5 + (i - 12) * 1.27, 5, 0.6, 3, "silver")
    f.box(lay.SIZE[0] - 6, top + 995 / 5, 14, 15, 12, "header")
    f.box(lay.SIZE[0] - 4, top + 1086 / 5, 12, 14, 13, "header")


def nd_parts(f):
    f.grid(*lay.GATE, 4.6, 25)
    f.grid(*lay.I860)
    f.grid(33, 243, 40, 5.0, 16)
    x, y, s = lay.RAMDAC
    f.box(x, y, s + 3, s + 3, 3.4, "header")
    f.block(x, y, s, s, 7.4, 3.4)
    f.rail(lay.ND_RAIL)
    f.cans(lay.ND_CANS)
    f.chokes()
    f.zips(lay.VRAM, False, 36, 2.9, 10.4)
    f.modules(lay.ND_SIMM, *lay.ND_SIMM_Y, 8, True)
    top = lay.TOP - 305.0
    f.dhousing(top + 176 / 5, 19)
    f.dhousing(top + 1235 / 5, 41)
    for py in (300, 443):
        f.box(lay.SIZE[0] - 5, top + py / 5, 14, 13.4, 12.4, "steel")
    for py in (370, 525, 600):
        f.box(lay.SIZE[0] - 4, top + py / 5, 10, 10.6, 11, "header")


def modules(m, arts, which):
    """The memory of a board as one part. The 040 board has eight of its sixteen sockets filled: 32 MB."""
    page = FEET[which]
    f = Page(arts, page, which)
    big = which == "nd"
    xs, yc = (lay.ND_SIMM, lay.ND_SIMM_Y[0]) if big else (lay.SIMM30[: lay.FITTED], lay.SIMM30_Y[0])
    ln, tall, lift, name = (107.95, 25.4, 3.2, "simm72") if big else (89.0, 20.0, 2.0, "simm30")
    u0, v0, u1, v1 = arts[name]
    n0, pitch, cw, ch = (8, 12.66, 10.2, 17.2) if big else (8, 10.6, 7.8, 13.0)
    first = 9.6 if big else 7.4
    for x in xs:
        f.box(x, yc, 1.27, ln, tall, "modblack" if big else "modgreen", lift, floor=True)

        def sheet(d, y0, y1, h0, h1, x=x):
            """Patch of the picture that faces the rear; words run downwards."""
            q = ((y1, h0), (y0, h0), (y0, h1), (y1, h1))
            n = f.k._add([(*f.b.place(x + d, yc - ln / 2 + y), f.z + lift + h) for y, h in q])
            f.k.poly([n + 3, n + 2, n + 1, n], [(u0 + y / ln * (u1 - u0), v0 + h / tall * (v1 - v0)) for y, h in q][::-1])

        sheet(0.68, 0, ln, 0, tall)
        for c in range(n0):
            y, h0 = first + c * pitch, tall - 8.0 - ch / 2 if not big else 6.2
            s = -1 if big else 1  # the chips of the big modules sit on the face away from the rear
            f.box(x + s * 2.0, yc - ln / 2 + y, 2.8, cw, ch, "chip", lift + h0, floor=True)
            if not big:
                sheet(3.45, y - cw / 2, y + cw / 2, h0, h0 + ch)
    return upright([f.k.make("bits", m["print"])])


def backplane(m, arts):
    """Bare board across the front of the shell: four places, one plug for the supply."""
    x0, x1, z0, z1 = lay.BACK
    y = lay.BACK_Y
    u0, v0, u1, v1 = arts["backplane"]
    ob = geo.box("bits", (x1 - x0, 1.6, z1 - z0), ((x0 + x1) / 2, y, z0), m["print"], 0)
    ib.paint(ob, lambda p: (u0 + (p.x - x0) / (x1 - x0) * (u1 - u0), v0 + (p.z - z0) / (z1 - z0) * (v1 - v0)))
    k = ib.loose(arts)
    top = lay.TOP - lay.BUS[0]
    bottom = lay.TOP - lay.BUS[1]
    for x in lay.PLACES:
        for s in (-1, 1):  # socket: two cheeks and a floor, open to the rear
            k.box(1.6, 5.2, top - bottom - 8, "header", x + 6 + s * 4.9, y + 3.4, bottom + 4, floor=True)
        k.box(9, 1.6, top - bottom - 8, "header", x + 6, y + 1.6, bottom + 4, floor=True)
    k.box(76, 4, 9, "white", 0, y + 2.8, z0 + 4, floor=True)
    for x in (-60, 60):
        for z in (z1 - 5.5,):
            k.at(x, y + 0.8, z, rx=-90)
            k.tube([(3.4, 0), (3.4, 1), (2.1, 2)], "silver", n=12)
    k.at()
    return [ob, k.make("bits", m["print"])]
