"""Shapes for the inside of the opened Symbolics 3600, one mesh and one material a part. Boards take their parts from symbolics3600_inlay.py."""

import math

from geo import Matrix, Vector

from machines import symbolics3600_inlay as plan
from machines.deepblue_inkit import Inner
from machines.deepblue_shape import Sheet


class Work(Inner):
    legs = False

    def __init__(self, arts):
        super(Sheet, self).__init__(arts["syi_flat"], {k: (v[0],) for k, v in arts["syi"].items()})

    def frame(self, right, up, at):
        """Goes on in a frame of its own: `right` and `up` are its x and y, z looks out of the board. Returns what `self.m` was."""
        old = self.m
        r, u = Vector(right), Vector(up)
        n = r.cross(u)
        self.m = old @ Matrix.Translation(at) @ Matrix((r, u, n)).transposed().to_4x4()
        return old

    def put_board(self, name, right, up, at, under="solder", skip=()):
        """A board with its parts; `at` is its lower left corner. `skip`: kinds left as print, where another board covers them."""
        w, h, parts, *_ = plan.BOARDS[name]
        self.legs = name == "iface"
        old = self.frame(right, up, at)
        self.bare(name, w, h, under=under)
        for kind, u, v, a, b, *more in parts:
            if kind in skip:
                continue
            getattr(self, "p_" + kind)(u, v, a, b, *more)
        self.m = old

    # --- parts of a board of 1983 -----------------------------------------------------------------------------------------------------
    def p_dip(self, u, v, a, b, col="chip"):
        """Chip; its legs stand out only on the boards with `legs`, elsewhere the soldered row is print."""
        flat, top = a > b, None
        if col.startswith("chip"):
            top = "t_dip" if flat else "t_dipv"
        if self.legs:
            self.box(a - (0.8 if flat else -1.6), b + (1.6 if flat else -0.8), 1.5, "tin", u, v, 0.1)
        self.box(a, b, 3.8, col, u, v, 0.2, top, 0.3)

    def p_cdip(self, u, v, a, b):
        self.box(a + 1, b + 1, 3.2, "dark", u, v, 0)
        self.box(a, b, 2.6, "tan", u, v, 3.4)
        self.box(12, b * 0.8, 0.5, "gold", u, v, 6.0)
        self.box(9, 6, 0.1, "white", u + a * 0.32, v, 6.0)

    def p_sip(self, u, v, a, b):
        self.box(a, b, 6.0, "tan", u, v, 0.4, None, 0.3)

    def p_res(self, u, v, a, b):
        r = min(a, b) * 0.42
        if a > b:
            self.rod(0, v, r + 0.3, r, u - a * 0.34, u + a * 0.34, "resistor", "x", 6)
            self.box(a, 0.6, 0.5, "tin", u, v, r)
        else:
            self.rod(u, 0, r + 0.3, r, v - b * 0.34, v + b * 0.34, "resistor", "y", 6)
            self.box(0.6, b, 0.5, "tin", u, v, r)

    def p_mate(self, u, v, a, b):
        """Four-way power socket: white nylon, one round and one square hole after another."""
        self.box(a, b, 11, "white", u, v, 0)
        for i in range(4):
            x = u + (i - 1.5) * a / 4.2
            self.rod(x, v, 0, b * 0.32, 11, 11.1, "dark", "z", 8)
            self.rod(x, v, 0, b * 0.14, 11.1, 11.3, "bright", "z", 6)

    def p_term(self, u, v, a, b, count=0):
        """Barrier strip: black base, ribs between the screws."""
        long = max(a, b)
        n = count or max(2, round(long / 9.5))
        self.box(a, b, 6, "black2", u, v, 0)
        for i in range(n + 1):
            t = (i / n - 0.5) * (long - 1.4)
            x, y = (u + t, v) if a > b else (u, v + t)
            self.box(1.4 if a > b else a, b if a > b else 1.4, 6, "black2", x, y, 6)
        for i in range(n):
            t = ((i + 0.5) / n - 0.5) * (long - 1.4)
            x, y = (u + t, v) if a > b else (u, v + t)
            self.box(6.4 if a > b else a * 0.8, b * 0.8 if a > b else 6.4, 0.8, "tin", x, y, 6)
            self.screws((x, y, 6.8), r=2.4)

    def p_post(self, u, v, a, b):
        self.screws((u, v, 0), r=2.8)

    def p_choke(self, u, v, a, b):
        """Coil on an iron ring, lying."""
        old = self.inset(u, v, 0.5)
        self.torus(a * 0.33, a * 0.17, a * 0.17)
        self.m = old

    def torus(self, r, q, z, n=14, k=6, cols=("winding", "winding", "copper")):
        rings = []
        for i in range(n):
            t = math.tau * i / n
            rings.append(
                self._add(
                    [
                        (
                            (r + q * math.cos(math.tau * j / k)) * math.cos(t),
                            (r + q * math.cos(math.tau * j / k)) * math.sin(t),
                            z + q * math.sin(math.tau * j / k),
                        )
                        for j in range(k)
                    ]
                )
            )
        for i in range(n):
            a, b = rings[i], rings[(i + 1) % n]
            for j in range(k):
                self.poly([a + j, b + j, b + (j + 1) % k, a + (j + 1) % k], cols[i % len(cols)])

    def p_trans(self, u, v, a, b):
        """Power transistor standing on its legs."""
        self.box(a, 1.2, 17, "bright", u, v + 1.8, 4)
        self.box(a, 3.6, 10, "chip", u, v, 4)

    def p_fuse(self, u, v, a, b):
        self.box(a, b, 3, "dark", u, v, 0)
        self.rod(0, v, 6.4, 3.0, u - a * 0.4, u + a * 0.4, "white", "x", 8)
        for s in (-1, 1):
            self.rod(0, v, 6.4, 3.3, u + s * a * 0.34 - 3, u + s * a * 0.34 + 3, "bright", "x", 8)

    # --- sheet and castings ----------------------------------------------------------------------------------------------------------
    def plate(self, pts, z0, z1, col, under=True):
        """Upright-sided plate over the outline `pts`, anticlockwise from above."""
        n, k = len(pts), self._add([(x, y, z) for z in (z0, z1) for x, y in pts])
        for i in range(n):
            j = (i + 1) % n
            self.poly([k + i, k + j, k + n + j, k + n + i], col)
        self.poly([k + n + i for i in range(n)], col)
        if under:
            self.poly([k + i for i in reversed(range(n))], col)

    def sheet(self, pts, col, t=0.8):
        """Thin sheet over four points, a face to either side a little apart, so that the shades do not fight."""
        q = [Vector(p) for p in pts]
        d = (q[1] - q[0]).cross(q[2] - q[0]).normalized() * (t / 2)
        for f in ([p + d for p in q], [p - d for p in reversed(q)]):
            k = self._add(f)
            self.poly([k, k + 1, k + 2, k + 3], col)

    def hex(self, x, y, z, r, h, axis="z", col="bright"):
        """Bolt head; along x and y a negative h looks the other way."""
        a = {"z": z, "x": x, "y": y}[axis]
        self.rod(x, y, z, r, *sorted((a, a + h)), col, axis, 6)

    def stud_out(self, x, y, z, r, length, col="bright"):
        """Threaded output stud towards the rear with its nuts and washer."""
        self.rod(x, 0, z, r * 2.1, y, y + 2, "copper", "y", 14)
        self.rod(x, 0, z, r, y, y + length, col, "y", 10)
        self.rod(x, 0, z, r * 1.75, y + 2, y + 2 + r * 1.3, col, "y", 6)

    def eye(self, x, y, z, r, col="bright"):
        """Lug of a lead round a stud."""
        self.rod(x, 0, z, r, y, y + 1.6, col, "y", 10)
        self.box(r * 0.9, 1.6, r * 2.2, col, x, y + 0.8, z - r * 2.6)

    def cover(self, name, w, h):
        """Printed sheet, its picture looking out and plain metal within."""
        self.quad([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], name)
        n = self._add([(0, h, -1), (w, h, -1), (w, 0, -1), (0, 0, -1)])
        self.poly([n, n + 1, n + 2, n + 3], "chromate")

    def handle_bar(self, x0, x1, y, z):
        self.cord(
            [(x0, y, z), (x0, y, z + 18), (x0 + 10, y, z + 26), (x1 - 10, y, z + 26), (x1, y, z + 18), (x1, y, z)],
            4,
            "bright",
            8,
            3,
        )

    def lip(self, r, out):
        n = 24
        rings = [
            self._add([(x, q * math.cos(math.tau * i / n), q * math.sin(math.tau * i / n)) for i in range(n)])
            for q, x in ((r + 5, 0), (r + 4, out), (r, out), (r - 3, 0))
        ]
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                q = [a + i, a + j, b + j, b + i]
                self.poly(q if out > 0 else q[::-1], "black2")

    def p_dip_at(self, u, v, z):
        old = self.inset(u, v, z)
        self.p_dip(0, 0, 19.4, 6.8)
        self.m = old


__all__ = ["Work"]
