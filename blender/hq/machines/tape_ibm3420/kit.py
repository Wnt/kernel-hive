"""Mesh helpers of the IBM 3803 and 3420: the kit of the 7094 set, standing at the middle of one unit of the row."""

import math

from bits import Vector
from machines.ibm7094.wire import smooth, W

FRONT, BACK = {}, {"right": (-1, 0, 0)}
LEFT, RIGHT = {"right": (0, -1, 0)}, {"right": (0, 1, 0)}


class U(W):
    """x is from the middle of the unit, front -Y, z from the floor. `fine` is for the opened model, the shut one is coarser."""

    def __init__(self, arts, mat, cx, fine=False):
        super().__init__(arts, mat)
        self.cx, self.fine, self.mats = cx, fine, mat
        self.round = False  # True keeps turned parts smooth in the shut model too
        self.home()

    def home(self):
        return self.at(0, 0, 0)

    def at(self, x=0, y=0, z=0, rz=0.0, ry=0.0, rx=0.0):
        return super().at(self.cx + x, y, z, rz, ry, rx)

    def on(self, org, right=(1, 0, 0), up=(0, 0, 1)):
        return super().on((self.cx + org[0], org[1], org[2]), right, up)

    def tube(self, prof, col, axis="z", n=None):
        n = n or 20
        super().tube(prof, col, axis, n if self.fine or self.round else max(6, round(n * 0.55)))

    def cord(self, pts, r=1.5, col="yellow", n=5, per=4):
        self.rope(pts, r, col, *((n, per) if self.fine else (min(n, 4), min(per, 2))))

    def rod(self, x, y, z, prof, col, axis="y", n=None):
        """Turned part about a line through (x, y, z), then back to the middle of the unit."""
        self.at(x, y, z)
        self.tube(prof, col, axis, n)
        return self.home()

    def rope(self, pts, r, col="cable", n=6, per=3, ribs=None):
        """Round cable or hose. Its cross-section is carried along the bow, so that it does not twist; `ribs` names a print of ten ribs."""
        path = smooth(pts, per)
        side, rows = Vector((1, 0.05, 0.02)), []
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = (side - d * side.dot(d)).normalized()
            u = d.cross(side)
            turn = [math.tau * j / n for j in range(n)]
            rows.append([p + (side * math.cos(w) + u * math.sin(w)) * r for w in turn])
        a = self._add(rows[0])
        if r > 4 or self.fine:
            self.poly([a + i for i in reversed(range(n))], col)
        for g in range(len(rows) - 1):
            if g and g % (2 * per) == 0:  # cut in lengths, or a bend lies over itself in the shade map
                a = self._add(rows[g])
            b = self._add(rows[g + 1])
            uv = col
            if ribs:
                u0, v0, u1, v1 = self.rects[ribs][0]
                u, v = (u0 + u1) / 2, v0 + (v1 - v0) * min(1, round((path[g + 1] - path[g]).length / 8) / 10)
                uv = [(u, v0), (u, v0), (u, v), (u, v)]
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], uv)
            a = b
        if r > 4 or self.fine:
            self.poly([a + i for i in range(n)], col)

    def pipe(self, pts, r, col="hose", clamps=True):
        """Corrugated air hose with a clamp at each end."""
        n = 12 if self.fine else 8
        self.rope(pts, r, col, n, 5 if self.fine else 3, "ribs_" + col)
        if clamps:
            for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
                d = (Vector(b) - Vector(a)).normalized() * 12
                self.rope([a, tuple(Vector(a) + d)], r * 1.08, "steel", n, 1)

    def show(self, name, w, h, x, y, z, way=FRONT):
        """A print on a wall: (x, y, z) is its middle, `way` the side it looks to."""
        self.on((x, y, z), **way).label(name, w, h)
        return self.home()

    def disc(self, name, x, y, z, r, n=None):
        """Round print looking to the front."""
        n = n or (48 if self.fine else 36)
        u0, v0, u1, v1 = self.rects[name][0]
        q = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
        a = self._add([(x + r * c, y, z + r * s) for c, s in q])
        self.poly(
            [a + i for i in range(n)], [(u0 + (u1 - u0) * (0.5 + c / 2), v0 + (v1 - v0) * (0.5 + s / 2)) for c, s in q]
        )

    def ring(self, name, x, y, z, r0, r1, n=48):
        """The outer part of a round print."""
        u0, v0, u1, v1 = self.rects[name][0]
        q = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
        a, b = (self._add([(x + r * c, y, z + r * s) for c, s in q]) for r in (r0, r1))

        def uv(i, r):
            c, s = q[i]
            return (u0 + (u1 - u0) * (0.5 + c * r / r1 / 2), v0 + (v1 - v0) * (0.5 + s * r / r1 / 2))

        for i in range(n):
            j = (i + 1) % n
            self.poly([a + i, b + i, b + j, a + j], [uv(i, r0), uv(i, r1), uv(j, r1), uv(j, r0)])

    def lathe(self, prof, col, n):
        """Ring about the y axis from a closed outline (radius, distance)."""
        rings = [
            self._add([(r * math.sin(math.tau * i / n), d, r * math.cos(math.tau * i / n)) for i in range(n)])
            for r, d in prof
        ]
        for a, b in zip(rings, [*rings[1:], rings[0]], strict=True):
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], col)

    def arc(self, x, z, r0, r1, a0, a1, y0, y1, col, n=12):
        """Bent bar in the plane of the front, from angle a0 to a1 in degrees, counter-clockwise from the right."""
        rings = []
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            c, s = math.cos(t), math.sin(t)
            rings.append(self._add([(x + r * c, y, z + r * s) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))]))
        for a, b in zip(rings, rings[1:], strict=False):
            for e in range(4):
                f = (e + 1) % 4
                self.poly([a + e, a + f, b + f, b + e][::-1], col)
        self.poly([rings[0] + e for e in range(4)], col)
        self.poly([rings[-1] + e for e in reversed(range(4))], col)

    def bar(self, x0, z0, x1, z1, w, y0, y1, col):
        """Straight bar in the plane of the front, `w` wide, from point to point."""
        d = Vector((x1 - x0, 0, z1 - z0))
        s = Vector((-d.z, 0, d.x)).normalized() * w / 2
        p = [Vector((x0, 0, z0)) - s, Vector((x1, 0, z1)) - s, Vector((x1, 0, z1)) + s, Vector((x0, 0, z0)) + s]
        a = self._add([(q.x, y, q.z) for y in (y0, y1) for q in p])
        self.poly([a, a + 1, a + 2, a + 3], col)
        self.poly([a + 7, a + 6, a + 5, a + 4], col)
        for i in range(4):
            j = (i + 1) % 4
            self.poly([a + j, a + i, a + 4 + i, a + 4 + j], col)

    def ribbon(self, pts, y0, y1, col="tape"):
        """Tape on edge along the points (x, z), seen from both sides."""
        for g in range(0, len(pts) - 1, 4):  # in lengths, or it lies over itself in the shade map
            q = pts[g : g + 5]
            a, b = (self._add([(x, y, z) for x, z in q for y in (y0, y1)]) for _ in range(2))
            for i in range(len(q) - 1):
                self.poly([a + 2 * i, a + 2 * i + 1, a + 2 * i + 3, a + 2 * i + 2], col)
                self.poly([b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1, b + 2 * i], col)

    def pane(self, name, x0, x1, z0, z1, y0, y1, mat):
        """A sheet of glass as an object of its own."""
        k = U({"flat": self.uv, "rects": self.rects}, mat, self.cx, self.fine)
        k.slab(x0, x1, y0, y1, z0, z1, "clear")
        return k.out(name)

    def new(self):
        """An empty kit at the same unit."""
        return U({"flat": self.uv, "rects": self.rects}, self.mats, self.cx, self.fine)


def round_corner(cx, cz, r, a0, a1, n=6):
    """Points (x, z) on a bow, angles in degrees."""
    return [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]
