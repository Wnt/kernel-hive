"""Shapes for the insides of the IBM z14: small parts, heat sinks, hoses with their clamps, all on the sheet of ibmz14_inart."""

import math
import random
from contextlib import contextmanager

from bits import Kit
from geo import Matrix, Vector

from machines.ibmz14 import layout as lay
from machines.ibmz14.shape import Sheet

D = lay.RECESS
STAND = Matrix(
    ((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))
)  # a card on edge: u into the depth, v up, parts to the right
BACK = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


class Inner(Sheet):
    def __init__(self, arts):
        Kit.__init__(self, arts["z14_in_flat"], {k: (v,) for k, v in arts["z14_in"].items()})

    @contextmanager
    def inset(self, x=0, y=0, z=0, turn=None):
        """What is drawn inside stands in a frame of its own."""
        old = self.m
        self.m = old @ Matrix.Translation((x, y, z)) @ (turn or Matrix.Identity(4))
        yield self
        self.m = old

    def lie(self, name, x0, x1, d0, d1, z, up=1):
        """Picture lying flat, its lower edge towards the front."""
        p = [(x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z)]
        self.quad(p, self.rects[name][0]) if up > 0 else self.quad(p[::-1], self.rects[name][0])

    def flanks(self, name, x0, x1, d0, d1, z0, z1):
        self.quad([(x0, d1, z0), (x0, d0, z0), (x0, d0, z1), (x0, d1, z1)], self.rects[name][0])
        self.quad([(x1, d0, z0), (x1, d1, z0), (x1, d1, z1), (x1, d0, z1)], self.rects[name][0])

    def spot(self, col):
        u, v = self.uv[col]
        return (u, v, u, v)

    # --- plates and prisms ---------------------------------------------------------------------------------------------------------
    def prism(self, pts, z0, z1, col, top=None, inset=0.0):
        """Outline (anticlockwise) standing on z0; the upper outline may be smaller by `inset` towards its middle."""
        n, cx, cy = len(pts), sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        up = []
        for x, y in pts:
            r = max(math.hypot(x - cx, y - cy), 1e-6)
            up.append((x - (x - cx) / r * inset, y - (y - cy) / r * inset, z1))
        k = self._add([(x, y, z0) for x, y in pts] + up)
        for i in range(n):
            j = (i + 1) % n
            self.poly([k + i, k + j, k + n + j, k + n + i], col)
        self.poly([k + n + i for i in range(n)], top or col)
        self.poly([k + i for i in reversed(range(n))], col)

    def pcb(self, name, w, h, t=1.6, back="in_pcb"):
        """Board in the plane u, v with its picture; its face is at 0."""
        n = self._add([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0), (0, 0, -t), (w, 0, -t), (w, h, -t), (0, h, -t)])
        u0, v0, u1, v1 = self.rects[name][0]
        self.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        self.poly([n + 7, n + 6, n + 5, n + 4], back)
        for i in range(4):
            j = (i + 1) % 4
            self.poly([n + 4 + i, n + 4 + j, n + j, n + i], "in_olive")

    # --- small parts; u, v is the middle ------------------------------------------------------------------------------------------
    def chip(self, u, v, a, b, h=2.0, legs=True, z=0.0):
        if legs:
            self.box(a + 2.4, b + 2.4, 0.5, "in_tin", u, v, z)
        self.box(a, b, h, "in_black", u, v, z + 0.4, "chip", 0.3)

    def smd(self, seed, n, u0, v0, u1, v1, shun=()):
        """Capacitors and resistors in short rows."""
        rnd = random.Random(seed)
        while n > 0:
            u, v, up = rnd.uniform(u0, u1), rnd.uniform(v0, v1), rnd.random() < 0.5
            k, col = rnd.randint(2, 5), rnd.choice(("in_beige", "in_beige", "in_black", "in_tin"))
            if any(a - 6 < u < c + 3 and b - 6 < v < d + 3 for a, b, c, d in shun):
                n -= 0.2
                continue
            for i in range(k):
                x, y = (u, v + i * 2.4) if up else (u + i * 2.4, v)
                if x < u1 and y < v1:
                    self.box(2.4 if up else 1.3, 1.3 if up else 2.4, 1.0, col, x, y, 0)
            n -= k

    def coil(self, u, v, a, h=6.0):
        """Moulded choke of a regulator."""
        self.box(a + 1.6, a * 0.5, 0.8, "in_tin", u, v, 0)
        self.box(a, a, h, "in_core", u, v, 0.3, None, 0.8)

    def can(self, u, v, r, h, col="in_alu"):
        with self.inset(u, v, 0):
            self.tube([(r, 0.2), (r, h - 0.6), (r * 0.86, h)], col, "z", 12)

    def ring(self, u, v, r=6.0, z=0.0):
        """Screw in its washer."""
        with self.inset(u, v, z):
            self.tube([(r, 0), (r, 0.8), (r * 0.62, 0.8), (r * 0.62, 2.6), (r * 0.5, 3.0)], "in_bright", "z", 12)
            self.tube([(r * 0.28, 3.0), (r * 0.28, 3.06)], "in_black", "z", 6)

    def screw_top(self, x, y, z, r=3.2, col="in_bright"):
        with self.inset(x, y, z):
            self.tube([(r, 0), (r, 1.4), (r * 0.8, 2.0)], col, "z", 10)
            self.tube([(r * 0.42, 2.0), (r * 0.42, 2.06)], "in_black", "z", 6)

    def fins(self, u0, u1, v0, v1, z, h, n, along="v", col="in_alu", base=0.18, t=None):
        """Block of fins."""
        self.block(u0, u1, v0, v1, z, z + h * base, col)
        z0, wide = z + h * base, (u1 - u0 if along == "v" else v1 - v0)
        t = t or wide / n * 0.42
        for i in range(n):
            q = (wide - t) * i / (n - 1) + t / 2
            if along == "v":
                self.box(t, v1 - v0, h * (1 - base), col, u0 + q, (v0 + v1) / 2, z0)
            else:
                self.box(u1 - u0, t, h * (1 - base), col, (u0 + u1) / 2, v0 + q, z0)

    def pins(self, u0, u1, v0, v1, z, h, nu, nv, col="in_black", base=2.0):
        self.block(u0, u1, v0, v1, z, z + base, col)
        a, b = (u1 - u0) / nu, (v1 - v0) / nv
        for i in range(nu):
            for j in range(nv):
                self.box(
                    a * 0.5, b * 0.5, h - base, col, u0 + (i + 0.5) * a, v0 + (j + 0.5) * b, z + base, None, a * 0.08
                )

    def sockets(self, u0, u1, v0, v1, z, col, nu, nv, dark="in_black"):
        """Connector body with rows of openings on its face."""
        self.block(u0, u1, v0, v1, 0, z, col)
        a, b = (u1 - u0) / nu, (v1 - v0) / nv
        for i in range(nu):
            for j in range(nv):
                x, y = u0 + (i + 0.5) * a, v0 + (j + 0.5) * b
                n = self._add([(x - a * 0.3, y - b * 0.3, z + 0.05), (x + a * 0.3, y - b * 0.3, z + 0.05), (x + a * 0.3, y + b * 0.3, z + 0.05), (x - a * 0.3, y + b * 0.3, z + 0.05)])  # fmt: skip
                self.poly([n, n + 1, n + 2, n + 3], dark)

    # --- pipes ---------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def smooth(pts, per):
        p = [Vector(q) for q in pts]
        p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
        out = []
        for i in range(1, len(p) - 2):
            a, b, c, d = p[i - 1 : i + 3]
            for s in range(per):
                t = s / per
                out.append(
                    0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
                )
        return [*out, p[-2]]

    def hose(self, pts, r, col="in_hose", n=10, per=4, clamps=(), ring="in_bright"):
        """Hose through the points; `clamps` are shares of its length where a band goes round it."""
        path = self.smooth(pts, per)
        self.wire(path, r, col, n)
        for c in clamps:
            i = max(0, min(len(path) - 2, int(c * (len(path) - 1))))
            a, b = path[i], path[i + 1]
            u = (b - a).normalized()
            m = a.lerp(b, 0.5)
            self.wire([m - u * 3.6, m - u * 3.4, m + u * 3.4, m + u * 3.6], r * 1.14, ring, n)

    def bend(self, x, y0, y1, z, reach, r, col="in_copper", way=-1, n=8):
        """U-bend of a pipe in a plane of constant z, between depths y0 and y1, standing out towards x."""
        m, q = (y0 + y1) / 2, abs(y1 - y0) / 2
        pts = [(x, y0, z)]
        pts += [
            (x + way * (reach - q + q * math.sin(t * math.pi / 6)), m - q * math.cos(t * math.pi / 6), z)
            for t in range(7)
        ]
        self.wire([*pts, (x, y1, z)], r, col, n)


__all__ = ["BACK", "STAND", "Inner", "D"]
