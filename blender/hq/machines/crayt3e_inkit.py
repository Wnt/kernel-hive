"""Shapes that the parts inside a Cray T3E share: printed outlines, chips, plugs, flat cables, quick couplings of the coolant hoses."""

import math

import bits
from geo import Matrix, Vector


def bend(pts, per=5):
    """Smooth path through points (Catmull-Rom)."""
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


class Kit(bits.Kit):
    def block(self, x0, x1, y0, y1, z0, z1, col, top=None):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, top, floor=True)

    def wall_picture(self, name, x0, x1, y, z0, z1, front=-1):
        """Printed face in an upright plane that looks along -y (or +y)."""
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        if front > 0:
            pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
        self.quad(pts, name)

    def inset(self, x=0, y=0, z=0, rx=0, ry=0, rz=0):
        """Goes on in a frame inside the present one; returns the present one for `self.m`."""
        old = self.m
        self.m = old @ Matrix.Translation((x, y, z))
        for deg, ax in ((rz, "Z"), (ry, "Y"), (rx, "X")):
            if deg:
                self.m = self.m @ Matrix.Rotation(math.radians(deg), 4, ax)
        return old

    def wall(self, x, y, z, front=-1):
        """Frame of a board on an upright wall: x to the right and y up as the viewer sees it, z towards the viewer at -y (or +y)."""
        old = self.m
        s = 1 if front < 0 else -1
        self.m = old @ Matrix(((s, 0, 0, x), (0, 0, -s, y), (0, 1, 0, z), (0, 0, 0, 1)))
        return old

    def sheet(self, pts, w, h, z, name, up=True):
        """Outline around the origin with the picture `name` that covers w x h, looking up or down."""
        n = self._add([(x, y, z) for x, y in pts])
        idx = [n + i for i in range(len(pts))]
        if name in self.rects:
            u0, v0, u1, v1 = self.rects[name][0]
            uv = [(u0 + (u1 - u0) * (x / w + 0.5), v0 + (v1 - v0) * (y / h + 0.5)) for x, y in pts]
        else:
            uv = [self.uv[name]] * len(pts)
        self.poly(idx if up else idx[::-1], uv if up else uv[::-1])

    def board(self, pts, w, h, t, top, under, edge="pcbedge"):
        """Printed board of any outline (anticlockwise), its face at z = 0."""
        self.sheet(pts, w, h, 0, top)
        self.sheet(pts, w, h, -t, under, False)
        for a, b in zip(pts, [*pts[1:], pts[0]], strict=True):
            n = self._add([(*a, -t), (*b, -t), (*b, 0), (*a, 0)])
            self.poly([n, n + 1, n + 2, n + 3], edge)

    def plate(self, w, d, h, col, x, y, z, top=None):
        """Box without a floor."""
        self.box(w, d, h, col, x, y, z, top)

    def flat(self, pts, col):
        n = self._add(pts)
        self.poly([n, n + 1, n + 2, n + 3], col)

    def legs(self, w, d, sides, n, z, out=2.2, wide=0.7, x=0, y=0):
        """Rows of legs that come out of a chip at height z and slope down to the board."""
        for s in sides:
            m, e = (w if s in "ns" else d), (1 if s in "ne" else -1)
            for i in range(n):
                t = (i - (n - 1) / 2) * (m - 2) / n
                a, b = (d if s in "ns" else w) / 2, wide / 2
                p = [(t - b, a, z), (t + b, a, z), (t + b, a + out, 0.1), (t - b, a + out, 0.1)]
                p = [(u, e * v, q) if s in "ns" else (e * v, u, q) for u, v, q in p]
                i0 = self._add([(x + u, y + v, q) for u, v, q in p])
                turn = (e > 0) == (s in "ns")
                self.poly([i0 + 3, i0 + 2, i0 + 1, i0] if turn else [i0, i0 + 1, i0 + 2, i0 + 3], "pin")

    def screw_head(self, x, y, z, r=3, h=1.6, col="solder", n=8):
        """Button head with a hexagon socket."""
        old = self.inset(x, y, z)
        self.tube([(r, 0), (r, h * 0.5), (r * 0.7, h)], col, "z", n)
        self.tube([(r * 0.42, h), (r * 0.42, h + 0.08)], "black", "z", 6)
        self.m = old

    def plug(self, w, d, h, x, y, z, up=False, latch=True, body="black"):
        """Shrouded header for a flat cable, with latches at its ends; `up` when it stands lengthwise along y."""
        old = self.inset(x, y, z, rz=90 if up else 0)
        if up:
            w, d = d, w
        self.box(w, d, h * 0.55, body, 0, 0, 0)
        self.quad(
            [
                (-w / 2 + 2, -d / 2 + 1.6, h * 0.6),
                (w / 2 - 2, -d / 2 + 1.6, h * 0.6),
                (w / 2 - 2, d / 2 - 1.6, h * 0.6),
                (-w / 2 + 2, d / 2 - 1.6, h * 0.6),
            ],
            "header",
        )
        for s in (-1, 1):
            self.box(w, 1.5, h * 0.5, body, 0, s * (d / 2 - 0.75), h * 0.55)
            if latch:
                self.box(3.4, d * 0.55, h * 1.35, "grey", s * (w / 2 + 1.2), 0, 0, None, 0.4)
        self.m = old

    def ribbon(self, path, side, wide=24, thick=0.9, under="ribbon"):
        """Flat cable along a path; `side` is the direction across it."""
        s = Vector(side).normalized() * (wide / 2)
        rows = []
        for i, p in enumerate(path):
            d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
            up = s.cross(d).normalized() * (thick / 2)
            p = Vector(p)
            rows.append(self._add([p - s + up, p + s + up, p - s - up, p + s - up]))
        u0, v0, u1, v1 = self.rects["ribbon"][0]
        t = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for a, b in zip(rows, rows[1:], strict=False):
            self.poly([a, a + 1, b + 1, b], [t[0], t[1], t[2], t[3]][:4])
            self.poly([a + 3, a + 2, b + 2, b + 3], [t[1], t[0], t[3], t[2]])

    def coupling(self, part="both", n=10):
        """Quick coupling on a hose, along +y from the manifold: the nipple that stays on the manifold, the collar that comes off with the hose."""
        if n < 10:  # one of many
            self.tube([(12, 0), (12, 10, "chrome"), (13.4, 23)], "steel", "y", 6)
            self.tube([(15.5, 22), (16.6, 24), (16.6, 47, "steel"), (13, 49), (11.6, 58)], "chrome", "y", n)
            return
        if part != "collar":
            self.tube([(12, 0), (12, 9)], "steel", "y", 6)
            self.tube([(10.4, 9), (10.4, 12), (13.4, 12.6), (13.4, 25)], "chrome", "y", n)
        if part != "nipple":
            self.tube([(16, 22), (16.8, 23), (16.8, 29, "steel"), (14.9, 30, "steel"), (14.9, 33, "chrome"), (16.8, 34), (16.8, 47), (15.6, 49, "steel"),
                       (13, 50), (13, 55), (11.4, 58)], "chrome", "y", n)  # fmt: skip


def fitted(k, parts, w, h, full=True):
    """The larger parts of a control board of w x h, as listed in crayt3e_inlay.py; the frame's origin is the middle of the board."""
    for kind, u, v, a, b in parts:
        x, y, a, b = (u - 0.5) * w, (v - 0.5) * h, a * w, b * h
        if kind in ("plug", "tall"):
            if full:
                k.plug(a, b, 9, x, y, 0, kind == "tall")
            else:
                k.box(a, b, 8, "black", x, y, 0, "headerup" if kind == "tall" else "header")
        elif kind in ("strip", "tallstrip"):
            up = kind == "tallstrip"
            k.box(a, b, 10, "conn_y", x, y, 0, "stripup" if up else "strip")
        elif kind == "chip":
            k.box(a, b, 3.4, "cream", x, y, 0)
            k.box(a * 0.66, b * 0.66, 1.2, "chip", x, y, 3.4, None, 0.4)
        elif kind == "dip":
            k.box(a, b, 6, "red", x, y, 0)
            for n in range(6):
                k.box(
                    a * 0.09, b * 0.4, 1.4, "white", x + a * (n - 2.5) * 0.15, y + (b * 0.12 if n % 3 else -b * 0.12), 6
                )
        else:
            up = kind == "dsub"
            k.box(a, b, 7, "silver", x, y, 0, "dsubup" if up else "dsub")
