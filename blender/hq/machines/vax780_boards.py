"""VAX-11/780, opened: circuit boards, card cages, backplanes and the cables behind them, and the mesh builder the other
files use. Frame and sources as in vax780_layout.py."""

import math

import bits
from machines import vax780_layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None


PLATED_UP = "plate_up"  # duller, for faces that look up or down
PLATED = {"zinc": "plate", "zincdark": "plate_dark"}
PLATE = 420.0  # side of the plated pictures, mm


class Kit(bits.Kit):
    """bits.Kit with boxes given by their limits and pictures on upright faces."""

    def poly(self, idx, col):
        """The two zincs are not one colour: each face gets its own piece of the plated sheet, at true scale."""
        if isinstance(col, str) and col in PLATED:
            col = plating([self.v[i] for i in idx], self.rects, PLATED[col])
        super().poly(idx, col)

    def bar(self, x0, x1, y0, y1, z0, z1, col, skip="", front=None):
        """Box by its limits. skip: faces left out, of "x-", "x+", "y-", "y+", "z-", "z+"; front: colour of the y- face."""
        n = self._add([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        faces = {
            "y-": (0, 1, 5, 4),
            "x+": (1, 2, 6, 5),
            "y+": (2, 3, 7, 6),
            "x-": (3, 0, 4, 7),
            "z+": (4, 5, 6, 7),
            "z-": (3, 2, 1, 0),
        }
        out = skip.split()
        for k, idx in faces.items():
            if k not in out:
                self.poly([n + i for i in idx], front if front and k == "y-" else col)

    def sheet(self, name, x0, x1, z0, z1, y, back=False):
        """Picture on an upright face; back: read from behind."""
        p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        self.quad([p[1], p[0], p[3], p[2]] if back else p, name)

    def sheet_x(self, name, y0, y1, z0, z1, x):
        """Picture on an upright face that looks to the right."""
        self.quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], name)

    def outline(self, pts, y0, y1, col):
        """Plate cut along `pts` (x, z), counter-clockwise from the front."""
        n, k = self._add([(x, y0, z) for x, z in pts]), len(pts)
        m = self._add([(x, y1, z) for x, z in pts])
        self.poly([n + i for i in range(k)], col)
        self.poly([m + i for i in reversed(range(k))], col)
        for i in range(k):
            j = (i + 1) % k
            self.poly([n + j, n + i, m + i, m + j], col)

    def spot(self, x, y, z, r=3.5, col="hole", tall=1.0):
        """Round or upright oval hole as a black disc on a face that looks to the front."""
        n = self._add(
            [(x + r * math.cos(math.tau * i / 8), y, z + tall * r * math.sin(math.tau * i / 8)) for i in range(8)]
        )
        self.poly(list(range(n, n + 8)), col)

    def pipe(self, pts, r, col, n=6, per=4):
        self.wire(smooth(pts, per), r, col, n)


def plating(pts, rects, name):
    """Corners of a flat face on the picture `name` of yellow-chromated zinc; long faces shrink to fit."""
    ax = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    i, j = [i for i in range(3) if i != ax.index(min(ax))]
    rect = rects[PLATED_UP if (i, j) == (0, 1) else name][0]
    lo = [min(p[q] for p in pts) for q in range(3)]
    s = min(1, 0.98 * PLATE / max(ax[i], ax[j], 1))
    room = [PLATE * 0.99 - ax[q] * s for q in (i, j)]
    seed = sum(c * w for c, w in zip(lo, (0.7, 1.9, 1.3), strict=True))
    off = [(seed * w) % r if r > 1 else 0 for w, r in zip((1.0, 1.7), room, strict=True)]
    u0, v0, u1, v1 = rect
    at = lambda p, q, o: (o + (p[q] - lo[q]) * s) / PLATE  # noqa: E731
    return [(u0 + (u1 - u0) * at(p, i, off[0]), v0 + (v1 - v0) * at(p, j, off[1])) for p in pts]


def smooth(pts, per=4):
    from inside import smooth as s

    return s(pts, per)


def upright(k, slot_x):
    """Board frame: X up the cage, -Y to the rear, Z out of the component side, which looks to the right."""
    k.m = Matrix(((0, 0, 1, slot_x), (0, -1, 0, lay.CARD_Y), (1, 0, 0, lay.CARD_Z), (0, 0, 0, 1)))
    return k


# --- boards ---------------------------------------------------------------------------------------------------------


def lever(k, x, up):
    """Grey ejector at one end of a board's front edge: straight, a jog to the side, straight into the cage rail."""
    s = 1 if up else -1
    zs = [lay.MID_Z + s * d for d in (148, 176, 184, 204.8)]
    xs = [x - 3.6, x - 3.6, x, x]
    y0, y1 = lay.CARD_Y - 15, lay.CARD_Y - 3
    n = k._add(
        [(a + b, y, z) for a, z in zip(xs, zs, strict=True) for b, y in ((-1.7, y0), (1.7, y0), (1.7, y1), (-1.7, y1))]
    )
    for i in range(3):
        for j in range(4):
            q = [n + 4 * i + j, n + 4 * i + (j + 1) % 4, n + 4 * i + 4 + (j + 1) % 4, n + 4 * i + 4 + j]
            k.poly(q if up else q[::-1], "lever")
    k.poly([n + 12 + i for i in range(4)] if up else [n + 15 - i for i in range(4)], "lever")


def stiffener(k, x, tabs=(35, -35), col="edgebar"):
    """Metal edge of a board: a light bar in lengths. The foot of each length bends left into a tab, and the tabs of
    neighbouring boards line up into rows across the cage."""
    y0, y1, m = lay.CARD_Y - 8, lay.CARD_Y, lay.MID_Z
    ends = [187, *tabs, -187]
    for i, (hi, lo) in enumerate(zip(ends, ends[1:], strict=False)):
        last = i == len(ends) - 2
        zs, xs = ((hi, lo), (0, 0)) if last else ((hi, lo + 15, lo + 6, lo), (0, 0, -1.6, -2.6))
        n = k._add(
            [
                (x + d + s, y, m + z)
                for z, d in zip(zs, xs, strict=True)
                for s, y in ((-1.8, y1), (-1.8, y0), (1.8, y0), (1.8, y1))
            ]
        )
        for a in range(len(zs) - 1):
            for q in range(3):
                k.poly([n + 4 * a + 4 + q, n + 4 * a + 5 + q, n + 4 * a + 1 + q, n + 4 * a + q], col)
    for t in tabs:
        k.bar(x - 4.5, x + 7.4, y0 - 4, y1 - 1, m + t - 2.2, m + t + 2.2, col, "y+")


def board(k, x, rng, detail=True, col="card"):
    """A board seen by its edge: sheet, metal edge, levers, the ends of the front chips."""
    y, z0, z1 = lay.CARD_Y, lay.CARD_Z, lay.CARD_Z + lay.BOARD[0]
    k.bar(x - 0.8, x + 0.8, y, y + lay.BOARD[1], z0, z1, col, front="cardedge")
    stiffener(k, x)
    lever(k, x, True)
    lever(k, x, False)
    if detail and rng.random() < 0.7:  # rows of chips stand at different depths; on some boards none shows
        z, d = z0 + rng.uniform(16, 34), rng.choice((12, 22, 34))
        while z < z1 - 45:
            a = y + d
            k.bar(x + 0.8, x + 4.6, a, a + 9, z, z + 20, "chipb", "x- y- y+ z-")
            k.quad([(x + 0.8, a, z), (x + 4.6, a, z), (x + 4.6, a, z + 20), (x + 0.8, a, z + 20)], "fronts")
            z += rng.choice((30, 34, 38))


def blank(k, x):
    """Black plastic module that only steers the air."""
    y, z0, z1 = lay.CARD_Y, lay.CARD_Z, lay.CARD_Z + lay.BOARD[0]
    k.bar(x - 1.2, x + 1.2, y, y + lay.BOARD[1], z0, z1, "blank")
    for d in (-4.2, 1.6):
        k.bar(x + d, x + d + 2.6, y - 10, y - 1, z0 + 14, z1 - 14, "blank", "y+")
    for t in (-190, -35, 35, 190):
        k.bar(x - 6, x + 6, y - 13, y, lay.MID_Z + t - 2, lay.MID_Z + t + 2, "blank", "y+")
    for s in (-1, 1):
        c = lay.MID_Z + s * 199
        k.bar(x - 3, x + 3, y - 9, y - 1, c - 7, c + 7, "blank", "y+")


def face(k, x, name):
    """Component side of a board that slides out."""
    upright(k, x)
    w, h = lay.BOARD
    k.label(name, w, h, w / 2, -h / 2, 0.95)


def plain_board(k, x, rng, white):
    """A board that slides out and that no photo shows: a plain sheet with chips in rows."""
    board(k, x, rng, False)
    face(k, x, "plain")
    for i in range(10):
        for j in range(9):
            if rng.random() < 0.9:
                k.box(19.5, 6.6, 3.6, white, 22 + i * 39.4, -(22 + j * 30), 0.95)


def chip(k, x, y, col, wide=19.5):
    keep = k.m
    k.m = keep @ Matrix.Translation((x / 5, -y / 5, 0.95))
    k.box(wide, 7.0, 3.4, col, z=0.7)
    for s in (-1, 1):  # both rows of legs, one picture each
        a, b, y0, y1 = -wide / 2, wide / 2, s * 4.5, s * 3.6
        p = [(a, y0, 0), (b, y0, 0), (b, y1, 2.6), (a, y1, 2.6)]
        k.quad(p if s < 0 else [p[1], p[0], p[3], p[2]], "legs")
    k.m = keep


def clock(k, x):
    """M8232, every part where the squared photo has it."""
    y = lay.CARD_Y
    k.bar(x - 0.8, x + 0.8, y, y + lay.BOARD[1], lay.CARD_Z, lay.CARD_Z + lay.BOARD[0], "card", front="cardedge")
    stiffener(k, x, (99, 35, -35, -99), "brass")
    lever(k, x, True)
    lever(k, x, False)
    face(k, x, "clock")
    base = k.m

    def go(px, py):
        k.m = base @ Matrix.Translation((px / 5, -py / 5, 0.95))
        return k

    for col, rows, w in (("chipc", lay.CERAMIC, 20.5), ("chipb", lay.PLASTIC, 19.0), ("chipb", lay.SMALL, 9.6)):
        for p in rows:
            chip(k, *p, col, w)
    for p in lay.OSCILLATORS:
        go(*p).box(20.4, 16.5, 6.4, "blackp")
    for px, py in lay.RESISTORS:
        go(px, py)
        k.bar(-1.1, 1.1, -3.3, 3.3, 0.3, 2.5, "resistor", "z- z+")
        k.quad([(1.1, -3.3, 2.5), (1.1, 3.3, 2.5), (-1.1, 3.3, 2.5), (-1.1, -3.3, 2.5)], "rods")
    for col, rows in (("jumper", lay.JUMPERS), ("greencap", lay.GREEN)):
        for p in rows:
            go(*p).box(2.6, 5.2, 2.5, col, z=0.2)
    for p in lay.CANS:
        go(*p).tube([(4.7, 0.8), (4.7, 1.5), (4.1, 1.6), (4.1, 5.2), (3.6, 5.6)], "can", n=10)
    for p in lay.LITTLE:
        go(*p).tube([(2.9, 1.2), (2.4, 1.6), (2.4, 5.2)], "can", n=8)
    for p in lay.RED:
        go(*p).tube([(2.5, 1.0), (2.5, 4.0), (1.4, 5.8)], "redled", n=8)
    for px, py, ln, flat in lay.TUBULAR:
        go(px, py)
        k.m = k.m @ Matrix.Translation((0, 0, 3.05))
        h = ln / 10
        k.tube([(2.4, -h), (3.0, -h + 0.8), (3.0, h - 0.8), (2.4, h)], "tubular", "x" if flat else "y", 10)
    k.m = Matrix.Identity(4)


# --- cages ----------------------------------------------------------------------------------------------------------


def cage(k, name):
    x1, n, _ = lay.CAGES[name]
    p, y, z = lay.PITCH, lay.CARD_Y, lay.CARD_Z
    a, b = x1 - (n - 1) * p - p / 2, x1 + p / 2
    top = z + lay.BOARD[0]
    for z0, z1 in ((z - 26, z - 6), (top + 6, top + 26)):  # drilled rails the levers hook into
        k.bar(a, b, y - 20, y - 17, z0, z1, "zinc")
        k.bar(a, b, y - 17, y + 4, z0 if z0 < z else z1 - 2, (z0 if z0 < z else z1 - 2) + 2, "zinc")
        for i in range(n):
            x = x1 - i * p
            k.spot(x, y - 20.2, (z0 + z1) / 2, 2.6, tall=1.9)
    for i in range(n):  # guides, white and purple in turn
        x, col = x1 - i * p, "guidew" if i % 2 == 0 else "guidep"
        k.bar(x - 3, x + 3, y + 2, y + 292, z - 7, z - 2, col, "y+ z-")
        k.bar(x - 3, x + 3, y + 2, y + 292, top + 2, top + 7, col, "y+ z+")
    for x0 in (a, b - 1.5):  # side rails, front and rear, top and bottom
        for z0 in (z - 8, top + 4):
            k.bar(x0, x0 + 1.5, y, lay.BACK_Y, z0, z0 + 6, "zincdark")
    k.bar(a, b, y - 34, y - 33, z - 38, z - 28, "blackp", "y+")
    k.sheet("strip_" + name, a, b, z - 38, z - 28, y - 34.2)
    for x in (a - 5, b + 5):  # bent wire bales
        k.pipe(
            [
                (x, y - 6, z - 16),
                (x, y - 26, z + 14),
                (x, y - 26, z + 60),
                (x, y - 26, top - 60),
                (x, y - 26, top - 14),
                (x, y - 6, top + 16),
            ],
            2.6,
            "brass",
            6,
        )
    # backplane: contact blocks in front, the wire side under a clear sheet behind
    d = lay.BACK_Y
    k.bar(a, b, d + 14, d + 18, z - 16, top + 6, "pcbdark")
    for i in range(6):
        z0 = z + 2 + 66.4 * i
        k.bar(a + 3, b - 3, d, d + 14, z0, z0 + 60, "blackp", "y+")
    k.sheet("back_" + name, a, b, z - 6, top + 2, d + 18.3, True)
    for x in (a + (b - a) * q for q in (0.2, 0.8)):
        for z0 in (z + 85, z + 335):
            k.tube_at(x, d + 18, z0, [(4.5, 0), (4.5, 10), (3, 11.5)], "steel", "y", 8)
    return a, b


def uvbox(k, col):
    u, v = k.uv[col]
    return (u, v, u, v)


def tube_at(self, x, y, z, prof, col, axis="z", n=12):
    keep = self.m
    self.m = keep @ Matrix.Translation((x, y, z))
    self.tube(prof, col, axis, n)
    self.m = keep


Kit.tube_at = tube_at


def cages(k):
    ends = {n: cage(k, n) for n in lay.CAGES}
    y, z, top = lay.CARD_Y, lay.CARD_Z, lay.CARD_Z + lay.BOARD[0]
    # shelf under the cages, head rail over them, uprights between them
    k.bar(76, 1105, y - 30, y - 4, z - 28, z - 26, "zinc")
    k.bar(48, 1133, y - 30, y - 28, z - 50, z - 26, "zinc")
    k.bar(48, 1133, y - 22, y + 6, top + 27, top + 46, "zinc")
    k.bar(48, 1133, lay.BACK_Y + 20, lay.BACK_Y + 34, z - 62, z - 18, "zinc")
    k.bar(48, 1133, lay.BACK_Y + 20, lay.BACK_Y + 34, top + 12, top + 46, "zinc")
    a, b = ends["ka"][1], ends["dw"][0]
    k.bar((a + b) / 2 - 6, (a + b) / 2 + 6, y + 6, lay.BACK_Y + 14, z - 20, top + 26, "zincdark")
    a, b = ends["dw"][1], ends["ms"][0]
    k.bar((a + b) / 2 - 6, (a + b) / 2 + 6, y + 6, lay.BACK_Y + 14, z - 20, top + 26, "zincdark")
    b = ends["ms"][1]
    k.bar(b + 14, b + 46, y - 22, lay.BACK_Y + 14, z - 24, top + 27, "zinc")
    # the places of the two Massbus adapters: zinc panel, black plate, and the far-end terminator behind the airflow panel
    k.bar(920, 1016, y - 18, y - 16, z - 24, top + 26, "zincdark")
    for zz in (z + 10, z + 200, z + 390):
        for x in (926, 1010):
            k.tube_at(x, y - 21, zz, [(3.4, 0), (3.4, 3)], "steel", "y", 6)
    k.bar(1020, 1112, lay.BACK_Y, lay.BACK_Y + 3, z - 20, top + 20, "zinc")
    k.bar(1046, 1096, lay.BACK_Y - 20, lay.BACK_Y - 17, z + 10, top - 10, "pcbdark")
    for i in range(12):
        k.bar(1052, 1090, lay.BACK_Y - 25, lay.BACK_Y - 20, z + 24 + 30 * i, z + 32 + 30 * i, "chipb", "y+")
    for m, n in (("ka", "dw"), ("dw", "ms")):  # the joints of the backplanes let no light through
        k.bar(ends[m][1], ends[n][0], lay.BACK_Y + 14, lay.BACK_Y + 16, z - 20, top + 26, "blackp")
    for x0, x1 in ((76, ends["ka"][0]), (ends["ms"][1], ends["ms"][1] + 16)):  # and at both ends
        k.bar(x0, x1, lay.BACK_Y + 14, lay.BACK_Y + 16, z - 20, top + 46, "zincdark")
    for x0, x1 in ((872, 942), (946, 1016)):
        k.bar(x0, x1, lay.BACK_Y, lay.BACK_Y + 3, z - 20, top + 20, "zincdark")
    k.sheet("warning", ends["ms"][0] - 2, ends["ms"][0] + 196, top + 30, top + 43, y - 22.3)
    k.bar(560, 1133, lay.BACK_Y + 34, lay.BACK_Y + 36, z - 84, z - 18, "zinc")
    # plate over the cages, and the sheets that close the sides of the cage and supply bays between the posts
    k.bar(76, 1105, 308, lay.BACK_Y + 20, top + 47, top + 48.5, "zincdark")
    for x in (26, 1153.5):
        for y0, y1 in ((118, 440), (530, 636)):
            k.bar(x, x + 1.5, y0, y1, 640, 1441, "zincdark")
    # rear, seen with the doors open: label, white power plugs, supply strips
    d = lay.BACK_Y + 18
    a, b = ends["ka"]
    k.sheet("danger", a + 80, a + 310, top - 145, top - 117, d + 0.9, True)
    k.sheet("danger", ends["ms"][0] + 16, ends["ms"][0] + 246, top - 145, top - 117, d + 0.9, True)
    for i in range(6):
        x = a + 30 + 24 * i
        k.bar(x, x + 9, d, d + 14, z - 14, z + 14, "nylon", "y-")
    a, b = ends["dw"]
    for i in range(3):
        x = (a + b) / 2 - 30 + 24 * i
        k.bar(x, x + 9, d, d + 14, z - 14, z + 14, "nylon", "y-")


def flat(k, pts, z0, z1, col, th=1.4):
    """Flat cable standing on edge: a band through (x, y) between z0 and z1."""
    p = smooth([(x, y, 0) for x, y in pts], 5)
    n = k._add([(q[0], q[1], z) for q in p for z in (z0, z1)])
    for i in range(len(p) - 1):
        a, b = n + 2 * i, n + 2 * i + 2
        k.poly([a, b, b + 1, a + 1], col)
        k.poly([a + 1, b + 1, b, a], col)


def band(k, pts, w, col):
    """Flat cable `w` wide that lies in the plane of the cabinet's rear, so it is seen flat from there."""
    p = smooth(pts, 5)
    q = []
    for i, c in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, len(p) - 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        n = math.hypot(dx, dz) or 1
        q += [(c[0] + t * dz / n * w / 2, c[1], c[2] - t * dx / n * w / 2) for t in (-1, 1)]
    n = k._add(q)
    for i in range(len(p) - 1):
        a = n + 2 * i
        k.poly([a, a + 2, a + 3, a + 1], col)
        k.poly([a + 1, a + 3, a + 2, a], col)


def bus_cables(k):
    """SBI: six flat cables over every joint of the cages; six long ones from the memory to the far-end terminator."""
    z, y = lay.CARD_Z, lay.BACK_Y + 18
    ka, dw, ms = (lay.CAGES[n] for n in ("ka", "dw", "ms"))
    joints = ((ka[0] - 6, dw[0] - 5 * lay.PITCH + 6), (dw[0] - 6, ms[0] - 19 * lay.PITCH + 6), (ms[0] - 8, 1070))
    for a, b in joints:
        for i in range(6):
            z0 = z + 14 + 66.4 * i
            for x in (a, b):
                k.bar(x - 6, x + 6, y, y + 16, z0 - 3, z0 + 43, "blackp", "y-")
            m, out = (a + b) / 2, min(34, 16 + (b - a) * 0.3)
            flat(
                k,
                [(a, y + 14), (a + 3, y + 14 + out * 0.8), (m, y + 14 + out), (b - 3, y + 14 + out * 0.8), (b, y + 14)],
                z0,
                z0 + 40,
                "ribbon" if b - a > 150 else "coax",
            )


def unibus_cables(k):
    """Three flat cables from the Unibus paddle card, up over the cages and down the left side."""
    x, z, y = lay.slot("dw", 5) + 2, lay.CARD_Z, lay.BACK_Y + 18
    k.bar(x - 1, x + 1, y, y + 42, z + 40, z + 260, "pcbdark")
    top = z + lay.BOARD[0]
    for i, h in enumerate((z + 70, z + 135, z + 200)):
        k.bar(x + 1, x + 9, y + 14, y + 40, h, h + 50, "blackp", "x-")
        o = 5.0 * i
        pts = [(x + 5, y + 44 + o, h + 20), (x + 5, y + 46 + o, h + 70), (x + 4, y + 46 + o, top - 60), (x - 22, y + 46 + o, top - 28), (x - 80, y + 46 + o, top - 24),
               (150, y + 46 + o, top - 24), (92, y + 44 + o, top - 32), (70, y + 42 + o, top - 74), (68, y + 38 + o, top - 160), (68, y + 34 + o, 700), (68, y + 34 + o, 172)]  # fmt: skip
        band(k, pts, 44, "ribbon")
        j = 328 + 32 * i
        flat(
            k,
            [(68, y + 34 + o), (66 + 2 * i, 600), (62 - 5 * i, j + 90), (56 - 5 * i, j + 30), (39, j)],
            150,
            194,
            "ribbon",
        )
