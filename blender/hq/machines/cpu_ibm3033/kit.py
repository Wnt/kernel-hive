"""Mesh helpers of the IBM 3033 Processor on top of those of the IBM 7094 set."""

import math

from machines.ibm7094.kit import K as Base
from machines.ibm7094.kit import box, mark, one, print_material, swatch  # noqa: F401


class K(Base):
    """x to the right, y to the rear, z up; `rects` holds the printed pictures."""

    def rect(self, name, part=(0, 0, 1, 1)):
        u0, v0, u1, v1 = self.rects[name][0]
        a, b, c, d = part
        return (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, u0 + (u1 - u0) * c, v0 + (v1 - v0) * d)

    def front(self, name, x0, x1, z0, z1, y, part=(0, 0, 1, 1)):
        """Printed face that looks to the front."""
        self.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], self.rect(name, part))

    def rear(self, name, x0, x1, z0, z1, y, part=(0, 0, 1, 1)):
        self.quad([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], self.rect(name, part))

    def right(self, name, y0, y1, z0, z1, x, part=(0, 0, 1, 1)):
        """Printed face that looks to the right, +x."""
        self.quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], self.rect(name, part))

    def left(self, name, y0, y1, z0, z1, x, part=(0, 0, 1, 1)):
        self.quad([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], self.rect(name, part))

    def top(self, name, x0, x1, y0, y1, z, part=(0, 0, 1, 1)):
        self.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], self.rect(name, part))

    def tiled(self, way, name, a0, a1, b0, b1, c, size):
        """The picture `name` of size = (w, h) mm repeated over a field, cut off at its edges."""
        w, h = size
        nu, nv = max(1, math.ceil((a1 - a0) / w - 0.02)), max(1, math.ceil((b1 - b0) / h - 0.02))
        for i in range(nu):
            for j in range(nv):
                p, q = a0 + i * w, b0 + j * h
                e, f = min(a1, p + w), min(b1, q + h)
                getattr(self, way)(name, p, e, q, f, c, (0, 0, (e - p) / w, (f - q) / h))

    def block(self, x0, x1, y0, y1, z0, z1, side, front=None, part=(0, 0, 1, 1), rear=False):
        """Block whose front is a picture; the rear face is left out unless it can be seen."""
        n = self._add(
            [
                (x0, y0, z0),
                (x1, y0, z0),
                (x1, y1, z0),
                (x0, y1, z0),
                (x0, y0, z1),
                (x1, y0, z1),
                (x1, y1, z1),
                (x0, y1, z1),
            ]
        )
        for f in ((1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0), *(((2, 3, 7, 6),) if rear else ())):
            self.poly([n + i for i in f], side)
        if front in self.rects:
            self.front(front, x0, x1, z0, z1, y0, part)
        else:
            self.poly([n, n + 1, n + 5, n + 4], front or side)

    def ring(self, r0, r1, z0, z1, col, n=16):
        """Flat ring round the local z axis, open in the middle."""
        a = [2 * math.pi * i / n for i in range(n)]
        s = [
            self._add([(r * math.cos(q), r * math.sin(q), z) for q in a])
            for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))
        ]
        for p, q in ((0, 1), (1, 2), (2, 3), (3, 0)):
            for i in range(n):
                j = (i + 1) % n
                self.poly([s[p] + j, s[p] + i, s[q] + i, s[q] + j][::-1], col)

    def bend(self, pts, r, col, n=8, per=4):
        """Hose or cable through points, smooth."""
        self.wire(smooth(pts, per), r, col, n)

    def ribbon(self, pts, across, t, col, per=4, bands=1):
        """Flat cable through points: `across` is its width as a vector, t its thickness."""
        from mathutils import Vector

        p = [Vector(q) for q in smooth(pts, per)]
        w = Vector(across) / 2
        rings = []
        for i, q in enumerate(p):
            d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
            s = d.cross(w).normalized() * t / 2
            rings.append(self._add([q - w - s, q + w - s, q + w + s, q - w + s]))
        for a, b in zip(rings, rings[1:], strict=False):
            for i in range(4):
                j = (i + 1) % 4
                self.poly([a + i, a + j, b + j, b + i], col)
        self.poly([rings[0] + i for i in (3, 2, 1, 0)], col)
        self.poly([rings[-1] + i for i in (0, 1, 2, 3)], col)


def smooth(pts, per):
    """Catmull-Rom through the points."""
    if len(pts) < 3 or per < 2:
        return list(pts)
    q = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(
                tuple(
                    0.5
                    * (
                        2 * b[k]
                        + (c[k] - a[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3
                    )
                    for k in range(3)
                )
            )
    return [*out, tuple(pts[-1])]


def cos(d):
    return math.cos(math.radians(d))


def sin(d):
    return math.sin(math.radians(d))
