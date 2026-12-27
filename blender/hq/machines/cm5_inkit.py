"""Shapes for the inside of the CM-5: boards with the parts that cm5_boards.py lists, connectors, fans, cables.
A board has a frame of its own: x from its front edge to the backplane, y up from its lower edge, z out of the side with the parts."""

import math

import bits
from geo import Matrix, Vector
from machines import cm5_boards as boards

FRONT = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # board of a front cage: parts to the right
REAR = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # board of a node cage, put in from the rear
T = 1.6
LEVER = (
    (-15, 1),
    (2, 3),
    (9, -10),
    (4, -22),
    (-3, -34),
    (-6, -60),
    (-11, -60),
    (-17, -20),
)  # outline at an upper corner


class Kit(bits.Kit):
    def __init__(self, arts):
        super().__init__(arts["patch"], arts["xt"])

    # --- plain shapes ---------------------------------------------------------------------------------------------------------------
    def block(self, x0, x1, y0, y1, z0, z1, col):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)

    def part(self, name, box=(0, 0, 1, 1)):
        u0, v0, u1, v1 = self.rects[name][0]
        a, b, c, d = box
        return (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, u0 + (u1 - u0) * c, v0 + (v1 - v0) * d)

    def picture(self, corners, name, box=(0, 0, 1, 1)):
        self.quad(corners, self.part(name, box))

    def inset(self, *m):
        old = self.m
        for q in m:
            self.m = self.m @ q
        return old

    def rod(self, p, r, a, b, col, axis="z", n=10):
        """Round bar along an axis from a to b through the point p."""
        i = "xyz".index(axis)
        old = self.inset(Matrix.Translation([0 if k == i else c for k, c in enumerate(p)]))
        self.tube([(r, a), (r, b)], col, axis, n)
        self.m = old

    def screw_at(self, p, axis, way, r=3.0, col="bright"):
        """Screw head that looks along an axis, `way` +1 or -1."""
        i = "xyz".index(axis)
        a = p[i]
        self.rod(p, r, *sorted((a, a + way * 1.8)), col, axis, 8)
        q = [list(p) for _ in range(4)]
        j, k = [t for t in range(3) if t != i]
        for c, (s, t) in zip(q, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
            c[i], c[j], c[k] = a + way * 1.9, p[j] + s * r * 0.75, p[k] + t * 0.35
        if (way > 0) == (i == 1):
            q.reverse()
        n = self._add(q)
        self.poly([n, n + 1, n + 2, n + 3], "dark")

    @staticmethod
    def smooth(pts, per):
        p = [Vector(q) for q in pts]
        p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
        out = []
        for i in range(1, len(p) - 2):
            a, b, c, d = p[i - 1 : i + 3]
            for s in range(per):
                t = s / per
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))  # fmt: skip
        return [*out, p[-2]]

    def cord(self, pts, r, col, n=6, per=4):
        self.wire(self.smooth(pts, per), r, col, n)

    def loom(self, pts, cols, r=1.6, gap=3.4, across=(1, 0, 0), per=4, ties=(), n=5):
        """Leads side by side through the same points, held by ties at some of them."""
        w = Vector(across).normalized() * gap
        for i, c in enumerate(cols):
            o = w * (i - (len(cols) - 1) / 2)
            self.cord([Vector(p) + o for p in pts], r, c, n, per)
        for i in ties:
            p, k = Vector(pts[i]), len(cols) * gap / 2 + 1.2
            e = [k if abs(c) > 0.1 else r + 1.4 for c in w]
            e[2] = max(e[2], 2) if abs(w.z) > 0.1 else 2
            self.block(p.x - e[0], p.x + e[0], p.y - e[1], p.y + e[1], p.z - e[2], p.z + e[2], "white")

    def ribbon(self, pts, wide, per=5):
        w, path = Vector(wide), self.smooth(pts, per)
        rect = self.part("ribbon", (0, 0.1, 1, 0.9))
        for a, b in zip(path, path[1:]):
            t = (b - a).cross(w).normalized() * 0.4
            q = [a, a + w, b + w, b]
            self.quad([p - t for p in q], rect)
            self.quad([p + t for p in q[::-1]], rect)

    def wrapped(self, x, y, z0, z1, r, turn=26):
        """Bundle in spiral wrap: a ridge at every turn."""
        n, prof = round((z1 - z0) / turn), []
        for i in range(n):
            z = z0 + i * turn
            prof += [(r, z), (r, z + turn * 0.62), (r * 0.72, z + turn * 0.7, "cable"), (r * 0.72, z + turn * 0.94)]
        old = self.inset(Matrix.Translation((x, y, 0)))
        self.tube(prof, "wrap", "z", 6)
        self.m = old

    # --- chips; each stands on z = 0 of the board -----------------------------------------------------------------------------------
    def walls(self, x, y, a, b, z0, z1, name, long, flare=0.0):
        """Four sides with a picture of leads; `long` is the length in mm that the picture covers."""
        c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for i in range(4):
            (p, q), (s, t) = c[i], c[(i + 1) % 4]
            e = min(1, (a if i % 2 == 0 else b) / long)
            lo, hi = (a / 2 + flare, b / 2 + flare), (a / 2, b / 2)
            self.picture([(x + p * lo[0], y + q * lo[1], z0), (x + s * lo[0], y + t * lo[1], z0), (x + s * hi[0], y + t * hi[1], z1), (x + p * hi[0], y + q * hi[1], z1)], name, (0.5 - e / 2, 0, 0.5 + e / 2, 1))  # fmt: skip

    def top(self, x, y, a, b, z, name, turned=False):
        q = [(x - a / 2, y - b / 2, z), (x + a / 2, y - b / 2, z), (x + a / 2, y + b / 2, z), (x - a / 2, y + b / 2, z)]
        self.quad(q[1:] + q[:1] if turned else q, self.part(name))

    def gull(self, x, y, long, wide, high, how, name="legs", cover=15.24, out=1.5, z=0.0):
        """Two rows of leads that slope from the body down to the board."""
        e = min(1, long / cover)
        box = (0.5 - e / 2, 0, 0.5 + e / 2, 1)
        for s in (-1, 1):
            w0, w1, h = s * wide / 2, s * (wide / 2 + out), s * long / 2
            q = [(-h, w1, z + 0.12), (h, w1, z + 0.12), (h, w0, z + high * 0.62), (-h, w0, z + high * 0.62)]
            if s > 0:
                q = [(-p, r, t) for p, r, t in q]
            q = [(x + p, y + r, t) if how == "h" else (x - r, y + p, t) for p, r, t in q]
            self.picture(q, name, box)

    def p_so(self, x, y, long, how, wide=7.5, name="t_so"):
        a, b = (long, wide) if how == "h" else (wide, long)
        self.box(a, b, 2.2, "chip", x, y, 0.2, taper=0.25)
        self.top(x, y, a - 0.5, b - 0.5, 2.42, name, how == "v")
        self.gull(x, y, long, wide, 2.4, how)

    def p_sn(self, x, y, long, how):
        self.p_so(x, y, long, how, 3.9, "t_sn")

    def p_plcc(self, x, y, a):
        self.box(a, a, 3.4, "chip2", x, y, 0.6, taper=0.3)
        self.top(x, y, a - 0.6, a - 0.6, 4.02, "t_plcc")
        self.walls(x, y, a + 0.3, a + 0.3, 0.1, 2.6, "legs", 15.24, 0.3)

    def p_plccs(self, x, y, label, a=17.6, name=None, h=6.0):
        self.walls(x, y, a, a, 0, h, "sockside", 16.5 if a < 20 else 33)
        self.top(x, y, a, a, h, name or ("t_label" if label else "t_socket"))
        if label:
            self.box(7.4, 8, 0.5, "paper", x, y, h)
            self.top(x, y, 7.4, 8, h + 0.55, "sticker")

    def p_big(self, x, y):
        self.p_plccs(x, y, False, 32, "t_big", 7)

    def p_cache(self, x, y):
        self.p_plccs(x, y, False, 21, "t_big", 6)
        self.box(15, 15, 1.6, "chip", x, y, 6, "t_cache", 0.2)

    def carrier(self, x, y, size, side, long, name, ground, lid, z=0.0, seat=True, h=4.0):
        """Ceramic pin grid carrier; `seat` its socket."""
        if seat:
            self.walls(x, y, size + 2, size + 2, 0, 7, side, long)
            self.box(size + 2, size + 2, 0.4, "blue" if side == "bluepins" else "black", x, y, 7)
        self.box(size, size, h, ground, x, y, z + 8, name)
        self.box(*lid, 0.9, "gold", x, y, z + 8 + h, None, 0.3)
        if not seat:  # its pins, once it hangs free
            self.walls(x, y, size - 4, size - 4, z + 4.4, z + 8, "blackpins", 45.7)

    def p_router(self, x, y, seat=True, chip=True, z=0.0):
        if chip:
            self.carrier(x, y, 57, "bluepins", 55.9, "t_router", "black", (20.4, 24.4), z, seat)
        else:
            self.seat(x, y, 59, "bluepins", 55.9, "blue")

    def seat(self, x, y, a, side, long, col):
        """Empty socket: a frame round an open middle."""
        self.walls(x, y, a, a, 0, 7, side, long)
        w = a * 0.27
        for s in (-1, 1):
            self.box(a, w, 0.4, col, x, y + s * (a - w) / 2, 6.8)
            self.box(w, a - 2 * w, 0.4, col, x + s * (a - w) / 2, y, 6.8)
        self.top(x, y, a - 1, a - 1, 7.25, "empty")

    CARRIER = {"vector": (48, "t_vector", (23, 23)), "ni": (42, "t_ni", (19, 19))}

    def p_vector(self, x, y, kind="vector", **kw):
        size, name, lid = self.CARRIER[kind]
        self.carrier(x, y, size, "blackpins", 45.7, name, "ceramic", lid, **kw)

    def p_ni(self, x, y, **kw):
        self.p_vector(x, y, "ni", **kw)

    def p_sparc(self, x, y, size, n, **kw):
        self.carrier(x, y, size, "blackpins", 45.7, "t_sparc", "ceramic", (17 - n, 17 - n), **kw)

    def p_chip(self, x, y, a, b):
        self.box(a, b, 4, "chip", x, y, 0, taper=0.3)

    def p_tant(self, x, y, col, how="h"):
        a, b = (7.3, 4.3) if how == "h" else (4.3, 7.3)
        self.box(a, b, 2.9, col, x, y, 0.15, taper=0.25)
        if how == "h":
            self.box(1.1, b - 0.4, 0.06, "dark", x - 2.4, y, 3.05)
        else:
            self.box(a - 0.4, 1.1, 0.06, "dark", x, y + 2.4, 3.05)

    def p_cc(self, x, y):
        self.box(6, 5.4, 2.2, "cap", x, y, 0.1)
        for s in (-1, 1):
            self.box(1, 5.5, 2.35, "tin", x + s * 3, y, 0.05)

    def p_can(self, x, y, a=20.6, b=13):
        self.box(a, b, 0.9, "steel", x, y, 0.3)
        self.box(a - 1.4, b - 1.4, 5.4, "bright", x, y, 1.2, None, 0.7)
        self.top(x, y, a - 3, b - 3, 6.65, "t_can", a < b)

    def p_canv(self, x, y):
        self.p_can(x, y, 13, 20.6)

    def p_pico(self, x, y):
        self.box(20, 20, 12.5, "pico", x, y, 0.4, "t_pico", 0.3)

    def p_relay(self, x, y):
        self.box(24, 11, 10, "black", x, y, 0.5, None, 0.3)

    def p_white(self, x, y):
        self.box(10, 17, 13, "chip", x, y, 0.4)
        self.box(10.2, 17.2, 0.5, "paper", x, y, 13.4)

    def p_clip(self, x, y):
        self.box(9, 6, 1.4, "bright", x, y, 0.2)
        self.box(3, 10, 5, "alu", x, y, 1.6, None, 0.6)

    def p_reg(self, x, y):
        """Regulator lying on the board, its tab with the screw to the front."""
        self.box(16, 10.4, 1.4, "bright", x - 4, y, 0.2)
        self.box(10, 10.2, 4.4, "chip2", x + 1, y, 0.6, None, 0.3)
        self.rod((x - 8.6, y, 0), 3, 1.6, 3.4, "bright", "z", 8)
        for s in (-2.5, 0, 2.5):
            self.box(8, 1, 0.8, "tin", x + 9.6, y + s, 1.6)

    def p_dipsw(self, x, y):
        self.box(8.6, 17.6, 4, "chip", x, y, 0.4)
        for i in range(7):
            self.box(12.4, 1.2, 0.5, "white", x, y + (i - 3) * 2.4, 4.3)

    def p_round(self, x, y):
        self.rod((x, y, 0), 4, 0.6, 5.4, "bright", "z", 12)

    def p_hole(self, x, y):
        self.rod((x, y, 0), 2.6, 0, 1.2, "gold", "z", 8)

    def p_led(self, x, y):
        self.box(6.4, 5, 6.2, "black", x + 0.6, y, 0)
        old = self.inset(Matrix.Translation((0, y, 3.6)))
        self.tube([(1.5, x - 5.2), (1.5, x - 2.6)], "lens", "x", 8)
        self.m = old

    def p_leds4(self, x, y):
        self.box(9, 17, 8, "black", x + 2, y, 0)
        for i in range(4):
            old = self.inset(Matrix.Translation((0, y + (i - 1.5) * 4.2, 4.6)))
            self.tube([(0.9, x - 6.4), (1.6, x - 5.6), (1.6, x - 2.4)], "amber", "x", 8)
            self.m = old

    def p_toggle(self, x, y):
        self.box(13, 12.6, 9, "steel", x + 6, y, 0.6)
        old = self.inset(Matrix.Translation((0, y, 5.4)))
        self.tube([(3.2, x - 9), (3.2, x - 0.5)], "bright", "x", 10)
        self.tube([(1.5, x - 20), (1.1, x - 9)], "bright", "x", 8)
        self.m = old

    def p_dip(self, x, y):
        self.box(6.8, 31, 3.6, "chip", x, y, 0.8, taper=0.25)
        self.top(x, y, 6.2, 30.4, 4.42, "t_dip_v")
        self.gull(x, y, 30.5, 6.8, 4.2, "v", cover=30.5, out=0.8)

    # --- memory -------------------------------------------------------------------------------------------------------------------
    def p_simms(self, x, y, full=True):
        """One socket with its module on edge."""
        for s in (-1, 1):
            self.box(1.6, 112, 4.4, "black", x + s * 1.7, y, 0)
        self.box(1.8, 112, 1.6, "gold", x, y, 0)
        for s in (-1, 1):
            self.box(5, 1.2, 9, "bright", x, y + s * 56.4, 0)
            self.box(1.2, 5, 1.2, "bright", x + 1.6, y + s * 54, 8)
        if full:
            self.simm(x, y, 2.4)

    def simm(self, x, y, z, relief=True):
        """Module of nine memory chips, five on the side that looks to the backplane."""
        w, h = boards.SIMM
        upper = y > boards.SIZES["pn"][1] - sum(boards.SIMM_V) / 2
        old = self.inset(Matrix.Translation((x, y, z)), FRONT)  # fmt: skip
        a = w / 2
        self.picture([(-a, 0, 0.65), (a, 0, 0.65), (a, h, 0.65), (-a, h, 0.65)], "simm")
        self.picture([(a, 0, -0.65), (-a, 0, -0.65), (-a, h, -0.65), (a, h, -0.65)], "simmback")
        n = self._add([(-a, 0, -0.65), (a, 0, -0.65), (a, h, -0.65), (-a, h, -0.65), (-a, 0, 0.65), (a, 0, 0.65), (a, h, 0.65), (-a, h, 0.65)])  # fmt: skip
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
            self.poly([n + i, n + j, n + 4 + j, n + 4 + i], "bare_pn")
        for back in (False, True):
            keep = self.inset(Matrix.Rotation(math.pi, 4, "Y")) if back else self.m
            for t in boards.memory_at(back, upper):
                self.box(17, 7.4, 3.1, "chip", t - a, 9.6, 0.85, "t_soj", 0.15)
                if relief:
                    self.gull(t - a, 9.6, 16.5, 7.4, 4.2, "h", "sojlegs", 16.51, 0.45, 0.6)
            self.m = keep
        self.m = old

    # --- boards -------------------------------------------------------------------------------------------------------------------
    def stand(self, x, y, z, front=True):
        """Goes on in the frame of a board in a slot at x, front edge at y, lower edge at z; returns what `self.m` was."""
        return self.inset(Matrix.Translation((x, y, z)), FRONT if front else REAR)

    def board(self, kind, level=2, levers=2, skip=()):
        """level 0: face and connectors; 1: also the big parts; 2: all. `skip` are kinds that are parts of their own."""
        w, h = boards.SIZES[kind]
        self.picture([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], kind)
        n = self._add([(0, 0, -T), (w, 0, -T), (w, h, -T), (0, h, -T), (0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)])
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
            self.poly([n + i, n + j, n + 4 + j, n + 4 + i], "bare_" + kind)
        if w > 200:  # seen from the end of the machine
            self.picture([(w, 0, -T), (0, 0, -T), (0, h, -T), (w, h, -T)], "solder", (0, 0, 1, h / 392))
        else:
            self.poly([n + 3, n + 2, n + 1, n], "mask_" + kind)
        for v0, v1 in boards.PLUGS[kind]:
            self.plug(w, h - v1, h - v0, level > 0)
        if levers:
            self.lever(h, 1)
            self.lever(0, -1)
        items = boards.ITEMS[kind]
        if level == 0:
            items = [q for q in items if q[0] in ("led", "white", "leds4", "toggle") and q[1] < 40]
        for name, u, v, *more in items:
            if name in skip:
                if name == "simms":
                    self.p_simms(u, h - v, False)
                elif name == "router":
                    self.p_router(u, h - v, chip=False)
                else:
                    self.seat(u, h - v, boards.foot((name, u, v, *more))[0] * 2, "blackpins", 45.7, "black")
                continue
            if level < 2 and name in ("sn", "cc", "round", "hole"):
                continue
            getattr(self, "p_" + name)(u, h - v, *more)
        if level == 2:
            cols = {"r": "res", "c": "cap", "o": "orange", "b": "blue"}
            for u, v, up, c in boards.small(kind):
                a, b = (1.7, 1.9) if up else (1.9, 1.7)
                self.box(a, b, 0.9, cols[c], u, h - v, 0)

    def plug(self, w, y0, y1, pins=True):
        """Connector half of a board: brown housing past the edge, its pins bent down to the board."""
        x0 = w - 16
        self.block(x0, w + 3, y0, y1, 1.2, 13, "brown")
        if pins:
            for a, b in ((y0 - 1, y0 + 7), (y1 - 7, y1 + 1)):
                self.block(x0 - 3, w + 3.4, a, b, 0, 13.8, "brown")
            e = min(1, (y1 - y0 - 14) / 157.5)
            self.picture([(x0 - 7, y1 - 7, 0.2), (x0 - 7, y0 + 7, 0.2), (x0 + 0.5, y0 + 7, 11.6), (x0 + 0.5, y1 - 7, 11.6)], "plugpins", (0.5 - e / 2, 0, 0.5 + e / 2, 1))  # fmt: skip

    def lever(self, y, s, z0=-6.0, z1=4.4):
        """Black lever at an upper (s = 1) or lower corner."""
        pts = [(u, y + s * v) for u, v in LEVER]
        if s > 0:
            pts.reverse()
        n = len(pts)
        a = self._add([(u, v, z0) for u, v in pts] + [(u, v, z1) for u, v in pts])
        self.poly([a + i for i in reversed(range(n))], "black")
        self.poly([a + n + i for i in range(n)], "black")
        for i in range(n):
            j = (i + 1) % n
            self.poly([a + i, a + j, a + n + j, a + n + i], "black")

    def receptacle(self, y, z0, z1, way, x):
        """Connector half on a backplane at depth y, `way` the direction towards the board."""
        a, b = sorted((y, y + way * 11))
        self.block(x - 5.4, x + 5.4, a, b, z0, z1, "brown")
        f = y + way * 11.3
        q = [(x - 4.2, f, z0 + 9), (x + 4.2, f, z0 + 9), (x + 4.2, f, z1 - 9), (x - 4.2, f, z1 - 9)]
        if way > 0:
            q = [(2 * x - p, r, t) for p, r, t in q]
        self.picture(q, "pinfield", (0, 0, 1, min(1, (z1 - z0 - 18) / 157.5)))
        for z in (z0 + 4.5, z1 - 4.5):
            self.rod((x, 0, z), 2, *sorted((f - way * 0.2, f + way * 0.15)), "void", "y", 8)

    # --- fans ---------------------------------------------------------------------------------------------------------------------
    def ring(self, c, y, r0, r1, col, n=24, way=1):
        """Flat ring in the plane y = const that looks along +y (way 1) or -y."""
        p = [(c[0] + r * math.cos(i * math.tau / n), y, c[1] + r * math.sin(i * math.tau / n)) for r in (r0, r1) for i in range(n)]  # fmt: skip
        k = self._add(p)
        for i in range(n):
            j = (i + 1) % n
            q = [k + i, k + j, k + n + j, k + n + i]
            self.poly(q if way > 0 else q[::-1], col)

    def fan(self, x, y, z, a, d=25.4):
        """Fan of a mm square round (x, z), its face at depth y looking to +y: frame, blades, hub, wire guard."""
        c, r, n = (x, z), a * 0.465, 20

        def circle(q, yy):
            return [(x + q * math.cos(i * math.tau / n), yy, z + q * math.sin(i * math.tau / n)) for i in range(n)]

        rim = []
        for i in range(n):
            co, si = math.cos(i * math.tau / n), math.sin(i * math.tau / n)
            f = a / 2 / max(abs(co), abs(si))
            rim.append((x + f * co, y, z + f * si))
        k = self._add(rim + circle(r, y) + circle(r, y - d) + [(p, y - d, q) for p, _, q in rim])
        for b in range(4):
            for i in range(n):
                j = (i + 1) % n
                g, m = k + b * n, k + ((b + 1) % 4) * n
                self.poly([g + j, g + i, m + i, m + j], "black")
        self.rod((x, 0, z), a * 0.19, y - d + 1, y - 4, "dark", "y", 14)
        self.rod((x, 0, z), a * 0.12, y - 4, y - 3.6, "grey", "y", 12)
        for i in range(7):
            t0 = i * math.tau / 7
            p = [(a * 0.18, t0, y - 6), (r * 0.96, t0 + 0.2, y - 6), (r * 0.96, t0 + 0.85, y - d + 5), (a * 0.18, t0 + 0.7, y - d + 5)]  # fmt: skip
            q = [(x + g * math.cos(t), yy, z + g * math.sin(t)) for g, t, yy in p]
            for s in (q, q[::-1]):
                m = self._add(s)
                self.poly([m, m + 1, m + 2, m + 3], "dark" if s is q else "grey")
        for g in (0.16, 0.29, 0.42):
            self.ring(c, y + 2.4, a * g, a * g + 1.8, "bright", 20)
        for i in range(4):
            t = math.pi / 4 + i * math.pi / 2
            u, v = math.cos(t), math.sin(t)
            q = [(x + u * a * g + v * s, y + 2.2, z + v * a * g - u * s) for g, s in ((0.1, -0.9), (0.6, -0.9), (0.6, 0.9), (0.1, 0.9))]  # fmt: skip
            m = self._add(q)
            self.poly([m, m + 1, m + 2, m + 3], "bright")
            self.screw_at((x + u * a * 0.61, y + 0.4, z + v * a * 0.61), "y", 1, 3)
