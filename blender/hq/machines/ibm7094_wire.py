"""Small works for the insides of the IBM 7094 set: leads that curve, terminal blocks, relays, belts, fans, plug-in cards."""

import math

from bits import Vector
from machines.ibm7094_kit import K


def smooth(pts, per=4):
    """Curve through the points."""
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


class W(K):
    """The kit on the sheet that only the opened models use."""

    def __init__(self, arts, mat):
        super().__init__(arts, mat)

    def tube(self, prof, col, axis="z", n=16):
        """Turned part; the profile may run either way."""
        vol = sum((a * a + a * b + b * b) * (e - d) for (a, d), (b, e) in zip(prof, prof[1:], strict=False))
        super().tube(prof if vol >= 0 else prof[::-1], col, axis, n)

    def cord(self, pts, r=1.5, col="yellow", n=5, per=4):
        self.wire([tuple(p) for p in smooth(pts, per)], r, col, n)

    def hose(self, pts, r, col="rubber", n=12, per=6, deep=0.86):
        """Ribbed hose."""
        path = smooth(pts, per)
        rings = []
        for i, p in enumerate(path):
            d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            s = d.cross(Vector((0.31, 0.52, 0.79))).normalized()
            u = d.cross(s).normalized()
            q = r * (1 if i % 2 else deep)
            rings.append(
                self._add([p + (s * math.cos(math.tau * k / n) + u * math.sin(math.tau * k / n)) * q for k in range(n)])
            )
        for a, b in zip(rings, rings[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], col)
        self.poly([rings[0] + i for i in reversed(range(n))], "void")
        self.poly([rings[-1] + i for i in range(n)], "void")

    def loom(self, pts, cols, r=1.5, gap=3.2, across=(1, 0, 0), per=4, ties=()):
        """Leads side by side through the same points, laced at the points named in `ties`."""
        w = Vector(across).normalized() * gap
        for i, c in enumerate(cols):
            o = w * (i - (len(cols) - 1) / 2)
            self.cord([Vector(p) + o for p in pts], r, c, 4, per)
        h = len(cols) * gap / 2 + 1
        for i in ties:
            p = Vector(pts[i])
            q = [abs(c) * h / gap + 2.4 for c in w]
            self.slab(p.x - q[0], p.x + q[0], p.y - q[1], p.y + q[1], p.z - q[2], p.z + q[2], "white")

    def screw(self, x, y, z=0.0, r=3.0, col="bright", n=8):
        """Slotted screw head, looking out of the face."""
        a = self._add(
            [
                (x + q * math.cos(math.tau * i / n), y + q * math.sin(math.tau * i / n), h)
                for q, h in ((r, z), (r * 0.8, z + r * 0.6))
                for i in range(n)
            ]
        )
        for i in range(n):
            j = (i + 1) % n
            self.poly([a + i, a + j, a + n + j, a + n + i], col)
        self.poly([a + n + i for i in range(n)], col)
        self.slab(
            x - r * 0.75, x + r * 0.75, y - r * 0.14, y + r * 0.14, z + r * 0.6, z + r * 0.63, "black", floor=False
        )

    def at_screw(self, x, y, z, r):
        """Six-sided terminal nut."""
        a = self._add(
            [
                (x + r * math.cos(math.tau * i / 6), y + r * math.sin(math.tau * i / 6), h)
                for h in (z, z + r)
                for i in range(6)
            ]
        )
        for i in range(6):
            self.poly([a + i, a + (i + 1) % 6, a + 6 + (i + 1) % 6, a + 6 + i], "brass")
        self.poly([a + 6 + i for i in range(6)], "bright")

    def strip(self, x, y, z, n, pitch=14.0, wide=34.0, lugs=("red", "red"), leads=None):
        """Barrier terminal block along x, n ways, from its middle. Returns the places of the screws, (left, right) rows."""
        ln = n * pitch
        self.slab(x - ln / 2 - 5, x + ln / 2 + 5, y - wide / 2, y + wide / 2, z, z + 7, "phenol")
        rows = ([], [])
        for i in range(n + 1):
            u = x - ln / 2 + pitch * i
            self.slab(u - 0.9, u + 0.9, y - wide / 2, y + wide / 2, z + 7, z + 15, "phenol")
        for i in range(n):
            u = x - ln / 2 + pitch * (i + 0.5)
            for s, row, lug in ((-1, rows[0], lugs[0]), (1, rows[1], lugs[1])):
                v = y + s * wide * 0.22
                self.at_screw(u, v, z + 7, pitch * 0.27)
                row.append((u, y + s * (wide / 2 + 9), z + 10))
                if lug:
                    self.slab(
                        u - 2.2,
                        u + 2.2,
                        *sorted((y + s * (wide * 0.42), y + s * (wide / 2 + 10))),
                        z + 8,
                        z + 12,
                        lug,
                    )
        return rows

    def relay(self, x, y, z, w=36.0, d=50.0, h=66.0):
        """Open relay standing on z: coil in tape, armature, and a stack of contact springs on top."""
        self.slab(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + 3, "steel")
        self.slab(x - w * 0.32, x + w * 0.32, y - d * 0.4, y + d * 0.2, z + 6, z + h * 0.5, "coil", 3)
        self.slab(x - w * 0.42, x + w * 0.42, y + d * 0.24, y + d * 0.32, z + 3, z + h * 0.62, "steel")
        self.slab(x - w * 0.42, x + w * 0.42, y - d * 0.42, y + d * 0.32, z + h * 0.54, z + h * 0.6, "steel")
        for i in range(4):
            u = x + (i - 1.5) * w * 0.24
            self.slab(u - w * 0.08, u + w * 0.08, y - d * 0.05, y + d * 0.4, z + h * 0.62, z + h, "phenol")
            for q in (0.7, 0.82, 0.94):
                self.slab(u - w * 0.05, u + w * 0.05, y - d * 0.46, y + d * 0.48, z + h * q, z + h * q + 0.9, "brass")

    def belt(self, y, w, a, b, col="belt", th=5.0, n=9):
        """Belt round two pulleys (x, z, r) that turn about y; y is the front edge of the belt."""
        (xa, za, ra), (xb, zb, rb) = a, b
        ang = math.atan2(zb - za, xb - xa)
        lean = math.acos(max(-1, min(1, (ra - rb) / math.hypot(xb - xa, zb - za))))
        pts = []
        for (x, z, r), t0, t1 in (
            ((xa, za, ra), ang + lean, ang + math.tau - lean),
            ((xb, zb, rb), ang - lean, ang + lean),
        ):
            for i in range(n + 1):
                t = t0 + (t1 - t0) * i / n
                pts.append((x, z, r, t))
        k = self._add([(x + (r + o) * math.cos(t), q, z + (r + o) * math.sin(t)) for x, z, r, t in pts for o, q in ((0, y), (th, y), (th, y + w), (0, y + w))])  # fmt: skip
        m = len(pts)
        for i in range(m):
            j = (i + 1) % m
            for e in range(4):
                f = (e + 1) % 4
                self.poly([k + 4 * i + e, k + 4 * i + f, k + 4 * j + f, k + 4 * j + e][::-1], col)

    def blades(self, r0, r1, z, n, tilt, col, turn=0.0, wide=0.7):
        """Fan blades about the local z axis, seen from both sides."""
        for i in range(n):
            t = math.tau * (i + turn) / n
            q = [
                (r0 * math.cos(t), r0 * math.sin(t), z - tilt * 0.6),
                (r1 * math.cos(t - 0.1), r1 * math.sin(t - 0.1), z - tilt),
                (r1 * math.cos(t + wide), r1 * math.sin(t + wide), z + tilt),
                (r0 * math.cos(t + wide), r0 * math.sin(t + wide), z + tilt * 0.6),
            ]
            for p in (q, q[::-1]):
                a = self._add(p)
                self.poly([a, a + 1, a + 2, a + 3], col)

    def ring(self, r, z, th=1.3, col="bright", n=24):
        """Wire hoop about the local z axis."""
        self.wire(
            [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n + 1)], th, col, 4
        )

    def sms(self, x, y, z, face, rnd, parts=5, d=114.0, h=64.0):
        """SMS card on edge: it stands in the plane across x, `d` deep out of the face, parts towards -x."""
        t = 0.8
        u0, v0, u1, v1 = self.rects[face][0]
        n = self._add([(x - t, y, z), (x - t, y, z + d), (x - t, y + h, z + d), (x - t, y + h, z)])
        self.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        u0, v0, u1, v1 = self.rects["card_back"][0]
        n = self._add([(x + t, y, z + d), (x + t, y, z), (x + t, y + h, z), (x + t, y + h, z + d)])
        self.poly([n, n + 1, n + 2, n + 3], [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])
        self.slab(x - t, x + t, y, y + h, z + d - 0.4, z + d, "cardedge")
        self.slab(x - t, x + t, y + h - 0.4, y + h, z, z + d - 0.4, "cardedge")
        for i in range(parts):
            v = y + h * (0.16 + 0.68 * ((i * 0.38) % 1))
            w = z + d * (0.25 + 0.66 * (i + 0.5) / parts)
            if i % 3 == 2:
                self.m, keep = self.m, self.m
                self.m = keep @ _turn(x - t, v, w)
                self.tube([(4.4, 0), (4.4, 1), (3.8, 1.4), (3.8, 6), (3, 6.6)], "steel", "z", 8)
                self.m = keep
            else:
                self.slab(
                    x - t - 3.6, x - t, v - 1.6, v + 1.6, w - 5, w + 5, rnd.choice(("res", "res", "resdark", "white"))
                )


def _turn(x, y, z):
    from bits import Matrix

    return Matrix(((0, 0, -1, x), (0, 1, 0, y), (1, 0, 0, z), (0, 0, 0, 1)))
