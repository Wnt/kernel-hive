"""The Indy's circuit boards as solids: main board, graphics, processor and memory modules.

Each face is drawn in the atlas (`indy_board_art`) and its parts are raised under the picture at the
places listed in `indy_layout`. The small helpers at the top also serve `indy_inside`.
"""

import bits
import geo
from machines.indy import board_art as indy_board_art
from machines.indy import layout as lay
import pipeline as pl
import sgi

B = sgi.D / 2


def materials(a):
    m = sgi.materials(a)
    m["print"] = pl.material("print", "#ffffff", 0.5, tex=f"{a}/indy_boards.png", shine=f"{a}/indy_shine.png")
    m["zinc"] = pl.material("zinc", "#c4cacc", 0.36, 0.7, grain=a, normal=0.07, speck=f"{a}/galv.png")
    m["alu"] = pl.material("alu", "#8f9195", 0.5, 0.6)
    return m


# --- mapping onto the atlas --------------------------------------------------


def paint(ob, uv):
    """uv(point) -> atlas position for every corner."""
    lay_ = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    for lp in ob.data.loops:
        lay_.data[lp.index].uv = uv(ob.data.vertices[lp.vertex_index].co)
    return ob


def swatch(ob, rect):
    return paint(ob, lambda p: ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2))


def cheap_box(size, at, mat):
    return geo.box("b", size, at, mat, 0)


def loose(arts):
    """A kit of small things coloured from the atlas."""
    flat = {k: r for k, r in arts.items() if len(r) == 4}
    return bits.Kit(
        {k: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for k, r in flat.items()}, {k: (r,) for k, r in flat.items()}
    )


def screw(k, x, y, z, r=3.4, h=2.2):
    """Pan head with its cross, looking up."""
    k.at(x, y, z)
    k.tube([(r, 0), (r, h * 0.45), (r * 0.62, h)], "silver", n=14)
    for w, d in ((r * 1.0, 0.7), (0.7, r * 1.0)):
        k.box(w, d, 0.05, "chip", z=h)
    k.at()


def nut(k, x, y, z, bolt=True):
    k.at(x, y, z)
    k.tube([(3.1, 0), (3.1, 2.3)], "silver", n=6)
    if bolt:
        k.tube([(1.5, 2.3), (1.5, 3.2)], "chip", n=8)
    k.at()


class Face:
    """One face of a board. Raises the painted rectangles; every side takes the colour the
    picture has at its foot, and the legs are the painted ones, sloped."""

    def __init__(self, arts, board, name, under=False):
        self.b = board.flip() if under else board
        self.rect, self.k = arts[name], loose(arts)
        self.s = -1 if under else 1
        self.z = board.at[2] - (board.thick if under else 0)

    def uv(self, x, y):
        (w, h), (u0, v0, u1, v1) = self.b.size, self.rect
        a, c = min(max(x / w, 0), 1), min(max(y / h, 0), 1)
        return u0 + a * (u1 - u0), v1 - c * (v1 - v0)

    def quad(self, pts, uvs):
        """Corners in board millimetres (x, y, height), anticlockwise from outside."""
        if self.s < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        q = [(*self.b.place(x, y), self.z + self.s * h) for x, y, h in pts]
        n = self.k._add(q)
        self.k.poly(list(range(n, n + len(q))), [self.uv(*u) for u in uvs])

    def ring(self, a, b, za, zb, ua=None, ub=None):
        """Four quads between two rectangles (x, y, w, h); ua/ub are where they sample."""

        def corners(q):
            x, y, w, h = q
            return [(x - w / 2, y + h / 2), (x + w / 2, y + h / 2), (x + w / 2, y - h / 2), (x - w / 2, y - h / 2)]

        pa, pb, sa, sb = (corners(q) for q in (a, b, ua or a, ub or b))
        for i in range(4):
            j = (i + 1) % 4
            self.quad([(*pa[i], za), (*pa[j], za), (*pb[j], zb), (*pb[i], zb)], [sa[i], sa[j], sb[j], sb[i]])

    def top(self, q, z):
        x, y, w, h = q
        c = [(x - w / 2, y + h / 2), (x + w / 2, y + h / 2), (x + w / 2, y - h / 2), (x - w / 2, y - h / 2)]
        self.quad([(*p, z) for p in c], c)

    def block(self, x, y, w, h, tall, lift=0.0, soft=0.0):
        q, e = (x, y, w, h), min(0.3, w * 0.2, h * 0.2)
        inner = (x, y, w - 2 * e, h - 2 * e)
        t = (x, y, w - 2 * soft, h - 2 * soft)
        self.ring(q, t, lift, tall, inner, inner)
        self.top(t, tall)

    def plate(self, m, other, notch=None):
        """The bare board with both pictures on it."""
        (x, y, z), (w, h), t = self.b.at, self.b.size, self.b.thick
        pts = [(x, y), (x, y - h), (x + w, y - h), (x + w, y)]
        if notch:
            pts += [(x + notch[1], y), (x + notch[1], y - notch[2]), (x + notch[0], y - notch[2]), (x + notch[0], y)]
        ob = paint(geo.prism("bits", pts, "z", z - t, z, m["print"]), lambda p: self.uv(p.x - x, y - p.y))
        data = ob.data.uv_layers["art"].data
        for f in ob.data.polygons:
            if f.normal.z < -0.5:
                for i in f.loop_indices:
                    p = ob.data.vertices[ob.data.loops[i].vertex_index].co
                    data[i].uv = other.uv(p.x - x, h - (y - p.y))
        return ob

    def parts(self, table):
        for x, y, w, h, tall, kind, _, _ in table:
            kind, _, sub = kind.partition(":")
            if kind == "box":
                self.block(x, y, w, h, tall, 0, 0.35 if tall > 3 else 0)
                continue
            out = {"qfp": 1.5, "plcc": 0.7, "so": 1.35, "ssop": 1.1, "tsop": 1.5, "dip": 1.0}[kind]
            sides = sub or ("v" if kind == "dip" else "vh")
            mid = tall * (0.62 if kind in ("plcc", "dip") else 0.5)
            self.block(x, y, w, h, tall, 0.12 if kind != "dip" else 0.6, min(0.3, tall * 0.1))
            for sgn in (-1, 1):  # the row of legs, one sloped strip a side
                if "v" in sides:
                    c = 1.3 if kind == "qfp" else 0
                    a, b, o = x - w / 2 + c, x + w / 2 - c, y + sgn * h / 2
                    foot = o + sgn * out
                    knee = o + sgn * out * (0.55 if kind not in ("plcc", "dip") else 0.95)
                    self.strip((a, o, mid), (b, o, mid), (a, knee, mid * 0.92), (b, knee, mid * 0.92), sgn)
                    self.strip((a, knee, mid * 0.92), (b, knee, mid * 0.92), (a, foot, 0.06), (b, foot, 0.06), sgn)
                if "h" in sides:
                    c = 1.3 if kind == "qfp" else 0
                    a, b, o = y - h / 2 + c, y + h / 2 - c, x + sgn * w / 2
                    foot = o + sgn * out
                    knee = o + sgn * out * (0.55 if kind not in ("plcc", "dip") else 0.95)
                    self.strip((o, a, mid), (o, b, mid), (knee, a, mid * 0.92), (knee, b, mid * 0.92), -sgn)
                    self.strip((knee, a, mid * 0.92), (knee, b, mid * 0.92), (foot, a, 0.06), (foot, b, 0.06), -sgn)

    def strip(self, a, b, c, d, sgn):
        pts = [c, d, b, a] if sgn > 0 else [d, c, a, b]
        self.quad(pts, [p[:2] for p in pts])

    def smalls(self, name, tiny=True):
        if tiny:
            for x, y, w, h, kind in indy_board_art.rows(name, "small", "HHBBB"):
                self.block(x / 10, y / 10, w / 10, h / 10, 0.45 if kind & 1 == 0 else 0.8)
        for x, y, w, h in indy_board_art.POINTS[name]["cap"]:
            self.block(x, y, w, h, min(w, h) * 0.6, 0, 0.2)

    def sockets(self, table, ears=False):
        for x, y, w, h, tall, kind in table:
            if kind == "gio":
                self.block(x, y, w, h, tall, 1.4, 0.4)
                self.block(x, y, w + 2, h * 0.7, 2.2)
                if ears:
                    c = self.b.place(x, y)
                    for s in (-1, 1):
                        self.k.box(9, h * 0.95, 3.4, "chip", c[0] + s * (w / 2 + 4), c[1], self.z)
                for s in (-1, 1):
                    a, b, o = x - w / 2 + 1, x + w / 2 - 1, y + s * h / 2
                    self.strip((a, o, 1.6), (b, o, 1.6), (a, o + s * 1.7, 0.06), (b, o + s * 1.7, 0.06), s)
            else:  # open shroud, pins standing in it
                rim = (x, y, w - 2, h - 2)
                self.ring((x, y, w, h), (x, y, w, h), 0, tall)
                self.ring((x, y, w, h), rim, tall, tall, (x, y, w, h), (x, y, w, h))
                self.ring(rim, rim, tall, 1.6, (x, y, w, h), (x, y, w, h))
                self.top(rim, 1.6)
                n = round(w / 2.9)
                for i in range(n):
                    for v in (-1.27, 1.27):
                        c = self.b.place(x + (i - (n - 1) / 2) * 2.54, y + v)
                        self.k.box(0.64, 0.64, tall - 3, "gold", *c, self.z + 1.6)

    def posts(self, spots, tall):
        for q in spots:
            self.k.at(*self.b.place(*q), self.z)
            self.k.tube([(4, 0), (4, 0.5), (2.6, 0.5), (2.6, tall)], "silver", n=6)
            self.k.tube([(1.5, tall), (1.5, tall + 0.05)], "chip", n=8)
        self.k.at()

    def screws(self, spots, r=3.4):
        for q in spots:
            screw(self.k, *self.b.place(*q), self.z, r)

    def make(self, m):
        return self.k.make("bits", m["print"])


# --- the boards ----------------------------------------------------------------


def stacked(k, x, yb, z, w, high, low):
    """Upper-row D connector: its housing, and the little upright board that carries it."""
    k.box(w + 15, 9, 13, "chip", x, yb - 4.5, z + high)
    k.box(w + 4, 14, 9.6, "chip", x, yb - 14, z + high + 1.4)
    k.box(w + 15, 8, high, "chip", x, yb - 4, z + low)
    for s in (-1, 1):
        k.at(x + s * (w / 2 + 4.6), yb - 9, z + high + 6.5, rx=90)
        k.tube([(2.7, 0), (2.7, 2.4)], "silver", n=6)
        k.at(x + s * (w / 2 + 4.6), yb - 5, z + high + 13)
        k.tube([(2.4, 0), (2.4, 1)], "silver", n=10)
        k.at()
    y, t = yb - 21, high + 12
    u0, v0, u1, v1 = k.rects["riser"][0]
    u1 = u0 + (u1 - u0) * min(1, w / 40)
    a, b = x - w / 2, x + w / 2
    k.quad([(a, y, z), (b, y, z), (b, y, z + t), (a, y, z + t)], (u0, v0, u1, v1))
    k.quad([(b, y + 1.6, z), (a, y + 1.6, z), (a, y + 1.6, z + t), (b, y + 1.6, z + t)], (u0, v0, u1, v1))
    k.box(w, 1.6, 0.05, "green", x, y + 0.8, z + t)
    n = round(w / 2.9)
    for zz, half in ((t - 2.4, 0), (t - 5, 0.5)):  # solder points stand proud
        for i in range(n - 1):
            k.box(0.9, 0.8, 0.9, "silver", a + (i + 0.8 + half) * w / n, y - 0.4, z + zz)


def simm_sockets(f, arts):
    k = f.k
    u0, v0, u1, v1 = arts["simm_socket"]
    y0, y1 = lay.SIMM_Y
    for px in lay.SIMM_X:
        (x, ya), (_, yb), z = f.b.place(px, y0), f.b.place(px, y1), f.z
        cy, ln = (ya + yb) / 2, ya - yb
        k.box(6.4, ln, 7.6, "cream", x, cy, z)
        a, b = x - 3.2, x + 3.2
        n = k._add([(a, yb, z + 7.62), (b, yb, z + 7.62), (b, ya, z + 7.62), (a, ya, z + 7.62)])
        k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
        for s, e in ((-1, yb), (1, ya)):
            for q in (-1, 1):  # two cheeks and a back hold the module's end
                k.box(1.9, 6, 16, "cream", x + q * 2.25, e + s * 0.6, z)
            k.box(6.4, 1.8, 19, "cream", x, e + s * 4.4, z)
            k.box(3.6, 3, 2.4, "cream", x + 1.2, e + s * 5.6, z + 10)
            k.wire([(x - 2.4, e - s * 1.6, z + 17), (x - 1.2, e + s * 2.4, z + 18.6), (x + 2.6, e + s * 3, z + 19.8), (x + 3.6, e + s * 5.4, z + 16)], 0.55, "silver")  # fmt: skip


def mainboard(m, arts, rear):
    f, u = Face(arts, lay.MAIN, "main"), Face(arts, lay.MAIN, "main_under", True)
    z, k = lay.MAIN.at[2], f.k
    out = [f.plate(m, u)]
    f.parts(lay.MAIN_PARTS)
    f.smalls("main")
    f.sockets(lay.MAIN_SOCKETS)
    f.posts(lay.MAIN_POSTS, 23.4)
    f.screws(lay.MAIN_SCREWS)
    u.parts(lay.MAIN_UNDER)
    u.smalls("mainb", False)
    simm_sockets(f, arts)
    # 20-way power inlet and the disks' 4-way outlet: open white shrouds
    x, y = f.b.place(*lay.MAIN_POWER)
    p = geo.box("pwr", (46, 11.4, 11), (x, y, z), m["print"], 0.5, 1)
    wells = [
        geo.box("s", (3.4, 3.8, 9), (x + (i - 4.5) * 4.2, y + s * 2.6, z + 3), None, 0)
        for i in range(10)
        for s in (-1, 1)
    ]
    geo.cut(p, wells, m["print"])
    out.append(swatch(p, arts["white"]))
    x, y = f.b.place(*lay.MAIN_DISK_POWER)
    p = geo.box("pwr4", (23, 10.4, 11), (x, y, z), m["print"], 0.6, 1)
    geo.cut(p, [geo.box("s", (20.4, 7.4, 9), (x, y, z + 3), None, 0)], m["print"])
    out.append(swatch(p, arts["white"]))
    for i in range(4):
        k.at(x + (i - 1.5) * 5.08, y, z + 3)
        k.tube([(1, 0), (1, 6), (0.4, 7)], "silver", n=8)
    k.at()
    # amplifier's cooling tab
    x, y = f.b.place(*lay.MAIN_AMP)
    tab = geo.prism("tab", geo.rrect(21, 8.4, (0.1, 3, 3, 0.1), 3, x, y), "z", z + 2.2, z + 3.6, m["steel"])
    geo.cut(tab, [geo.cylinder("s", 1.7, z, z + 6, "z", None, (x + s * 7, y + 0.8), 10) for s in (-1, 0, 1)], m["steel"])  # fmt: skip
    out.append(tab)
    # cooling tabs of the three regulators, standing chokes of the relays' caps
    yb = B - 6
    stacked(k, -54, yb, z, 38, 21, 0)
    stacked(k, 65.5, yb, z, 26, 21, 0)
    for x in (-6, -20.3):  # network sockets, two high
        k.box(13.6, 17, 28, "silver", x, yb - 8.5, z)
        k.box(13.6, 7, 13, "silver", x, yb - 20.5, z)
        k.box(4, 0.3, 4, "chip", x, yb - 24.1, z + 9)
        k.box(4.6, 0.3, 2.2, "chip", x, yb - 17.1, z + 23)
    for x in (31.8, 11):
        k.box(16.2, 20, 17, "silver", x, yb - 10, z)
        k.box(10, 0.4, 7, "chip", x, yb - 20.2, z)
    for px in (197, 265, 331, 400, 467):  # sound jacks in one shield
        x = -(px - 1127) * 0.1845
        k.box(11.9, 14.4, 11.4, "silver", x, yb - 7.2, z)
        k.box(0.25, 14.4, 0.04, "chip", x + 6, yb - 7.2, z + 11.4)
    k.box(10.4, 11, 11, "ywire", 107, yb - 5.5, z)
    k.box(14, 14, 13, "silver", 92.2, yb - 7, z)
    return [*out, f.make(m), u.make(m), *rear]


def graphics(m, arts, rear):
    f, u = Face(arts, lay.GFX, "gfx"), Face(arts, lay.GFX, "gfx_under", True)
    z, k = lay.GFX.at[2], f.k
    out = [f.plate(m, u, lay.GFX_NOTCH)]
    f.parts(lay.GFX_PARTS)
    f.smalls("gfx")
    f.sockets(lay.GFX_SOCKETS, True)
    f.posts(lay.GFX_POSTS, 14)
    f.screws(lay.GFX_SCREWS)
    for q in lay.GFX_NUTS:
        nut(k, *f.b.place(*q), z + 3.4)
    u.parts(lay.GFX_UNDER)
    u.smalls("gfxb", False)
    u.sockets(lay.GFX_UNDER_SOCKETS)
    for q in lay.GFX_SCREWS_UNDER:  # bolts of the connectors, seen from below
        k.at(*u.b.place(*q), u.z, rx=180)
        k.tube([(2.9, 0), (2.9, 1.1), (1.8, 1.7)], "silver", n=12)
    k.at()
    cx, cy, w, _ = lay.GFX_SINK
    x, y = f.b.place(cx, cy)
    sink = loose(arts)
    sink.box(w, w, 2.6, "chip", x, y, z + 3.4)
    n = 12
    for i in range(n):
        for j in range(n):
            sink.box(
                2.3, 1.5, 11, "chip", x + (i - (n - 1) / 2) * w / n, y + (j - (n - 1) / 2) * w / n, z + 6, taper=0.12
            )
    out.append(sink.make("bits", m["black"]))
    # 13W3 connector: black housing, three coaxial feet, ten pins; keyboard-style socket
    yb = B - 6
    x = 138
    k.box(62, 9, 13.6, "chip", x, yb - 4.5, z - 1)
    k.box(48, 7, 11, "chip", x, yb - 12, z)
    for s in (-1, 1):
        k.at(x + s * 27, yb - 9, z + 6, rx=90)
        k.tube([(2.8, 0), (2.8, 2.4)], "silver", n=6)
        k.at()
    for dx in (-15.6, -8.6, 14.6):
        k.box(3.6, 5, 4.6, "silver", x + dx, yb - 17, z, taper=0.5)
    for i in range(10):
        k.wire([(x - 4 + (i % 5) * 3.1, yb - 15, z + 5 + 3 * (i // 5)), (x - 4 + (i % 5) * 3.1, yb - 17 - 2 * (i // 5), z + 5 + 3 * (i // 5)), (x - 4 + (i % 5) * 3.1, yb - 17.4 - 2 * (i // 5), z)], 0.4, "silver")  # fmt: skip
    k.box(14, 12, 13, "silver", 174, yb - 6, z)
    k.box(13, 5, 10, "chip", 174, yb - 14.5, z)
    return [*out, f.make(m), u.make(m), *rear]


def cpu(m, arts):
    f, u = Face(arts, lay.CPU, "cpu"), Face(arts, lay.CPU, "cpu_under", True)
    z, k = lay.CPU.at[2], f.k
    out = [f.plate(m, u)]
    f.parts(lay.CPU_PARTS)
    f.smalls("cpu")
    f.screws(lay.CPU_RINGS, 3.6)
    u.parts(lay.CPU_UNDER)
    u.sockets(lay.CPU_UNDER_SOCKETS)
    # cast heat sink: a plate with cut corners, three blocks of tapered pins, a spring clip
    x0, x1, cols = lay.CPU_SINK_X
    a, b = lay.CPU_SINK[0][0], lay.CPU_SINK[-1][1]
    pts = [(x0, a), (x1, a), (x1, b - 7), (x1 - 8, b), (x0 + 8, b), (x0, b - 7)]
    pts = [f.b.place(*q) for q in pts]
    plate = geo.prism("base", pts, "z", z + 4, z + 8, m["alu"], 0.5, 1)
    gaps = [((lay.CPU_SINK[i][1] + lay.CPU_SINK[i + 1][0]) / 2) for i in (0, 1)]
    cx = (x0 + x1) / 2
    out.append(plate)
    x, y = f.b.place(cx, (a + b) / 2)
    k.box(46, 46, 4, "chip", x, y, z)
    fins = loose(arts)
    pitch = (x1 - x0) / cols
    for n, (ya, yb, rows) in enumerate(lay.CPU_SINK):
        for j in range(rows):
            py = ya + (yb - ya) * (j + 0.5) / rows
            for i in range(cols):
                px = x0 + pitch * (i + 0.5)
                if n == 1 and abs(px - cx) < 7:
                    continue
                if n == 2 and j == rows - 1 and i in (0, cols - 1):
                    continue
                fins.at(*f.b.place(px, py), z + 8)
                fins.tube([(2.3, 0), (1.95, 5), (1.7, 16.4), (1.45, 16.8, "silver")], "fin", n=8)
            # the casting leaves a web between the pins of a row
            wx, wy = f.b.place(cx, py)
            for s in (-1, 1) if n == 1 else (0,):
                w = (x1 - x0) - pitch if s == 0 else (x1 - x0 - pitch) / 2 - 9
                fins.at()
                fins.box(w, 1.7, 3.2, "fin", wx + s * ((x1 - x0 - pitch) / 4 + 4.5), wy, z + 8)
    fins.at()
    out.append(fins.make("bits", m["print"]))
    clip = loose(arts)
    for py in gaps:
        clip.box(58, 6, 0.9, "silver", *f.b.place(cx, py), z + 8.2)
    mid = f.b.place(cx, sum(gaps) / 2)
    clip.box(8.6, gaps[1] - gaps[0], 0.9, "silver", *mid, z + 12)
    for py, s in zip(gaps, (1, -1), strict=True):
        c = f.b.place(cx, py)
        clip.box(8.6, 1.2, 4, "silver", c[0], c[1] - s * 1.6, z + 8.6)
    out.append(clip.make("bits", m["steel"]))
    # black stand along the front edge, down to the chassis floor
    x, y = f.b.place(lay.CPU.size[0] / 2, lay.CPU.size[1])
    out.append(geo.box("rail", (92, 6, 5), (x, y - 0.6, z - 3.2), m["black"], 0.7, 1))
    out.append(geo.box("rail", (92, 5, 3), (x, y - 0.6, 5), m["black"], 0.6, 1))
    for q in (-1, 1):
        out.append(geo.box("leg", (4, 5, z - 8), (x + q * 43.6, y - 0.6, 5.5), m["black"], 0.6, 1))
    return [*out, f.make(m), u.make(m)]


def simm(m, arts, i):
    """Module i, 1 nearest the power supply."""
    y0, y1 = lay.SIMM_Y
    x, y = lay.MAIN.place(lay.SIMM_X[i - 1], (y0 + y1) / 2)
    z = lay.MAIN.at[2] + 5
    k = loose(arts)
    a0, b0, a1, b1 = arts["simm"]

    def uv(t, h):
        return a0 + (0.5 + t / 108) * (a1 - a0), b0 + h / 25.4 * (b1 - b0)

    def sheet(s, xx, t0, t1, h0, h1, u=None):
        """Upright patch facing side s; `u` is the part of the picture it shows."""
        q = [(t0, h0), (t1, h0), (t1, h1), (t0, h1)]
        w = u or q
        if s < 0:
            q, w = q[::-1], w[::-1]
        n = k._add([(x + s * xx, y + t, z + h) for t, h in q])
        k.poly(list(range(n, n + 4)), [uv(*c) for c in w])

    k.box(1.27, 108, 25.4, "green", x, y, z)
    for s in (-1, 1):
        sheet(s, 0.66, -54, 54, 0, 25.4)
        for c in range(8):
            t0 = -54 + (40 + c * 126) / 10
            t1, h0, h1 = t0 + 11.8, 7.4, 20.4
            sheet(s, 3.9, t0, t1, h0, h1)
            for ta in (t0, t1):  # ends of the chip
                q = [(0.7, h0), (3.9, h0), (3.9, h1), (0.7, h1)]
                if (ta == t0) != (s > 0):
                    q = q[::-1]
                n = k._add([(x + s * d, y + ta, z + h) for d, h in q])
                k.poly(list(range(n, n + 4)), "chip")
            for h, g in ((h0, 5.4), (h1, 22.4)):  # chip's edge, then its bent legs
                up = h == h1
                q = [(t0, 3.9, h), (t1, 3.9, h), (t1, 2.3, h), (t0, 2.3, h)]
                r = [(t0 + 0.6, 2.4, h), (t1 - 0.6, 2.4, h), (t1 - 0.6, 0.72, g), (t0 + 0.6, 0.72, g)]
                for pts, tone in ((q, "chip"), (r, None)):
                    if up != (s > 0):
                        pts = pts[::-1]
                    n = k._add([(x + s * d, y + t, z + v) for t, d, v in pts])
                    look = tone or [uv(t, (h + (1.0 if up else -1.0)) if d > 1 else g) for t, d, v in pts]
                    k.poly(list(range(n, n + 4)), look)
    return [k.make("bits", m["print"])]


# --- metalwork -------------------------------------------------------------------
