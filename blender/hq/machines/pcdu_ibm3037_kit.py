"""Works of the IBM 3037 in one mesh and one material a part: pipes, valves, couplings, contactors, transformers, breakers, screws."""

import math

from bits import Matrix, Vector
from machines.ibm7094_wire import W


class Works(W):
    """The kit of the 7094's insides with what a power and coolant unit needs. Boxes are given by their corners."""

    cx = 0

    def frame(self, x0, x1, y0, y1, z0, z1, t, col, sides="x"):
        """Open rectangle of bars t thick in the plane across the axis `sides`."""
        if sides == "x":  # plane y-z
            self.slab(x0, x1, y0, y1, z0, z0 + t, col)
            self.slab(x0, x1, y0, y1, z1 - t, z1, col)
            self.slab(x0, x1, y0, y0 + t, z0 + t, z1 - t, col)
            self.slab(x0, x1, y1 - t, y1, z0 + t, z1 - t, col)
        elif sides == "y":  # plane x-z
            self.slab(x0, x1, y0, y1, z0, z0 + t, col)
            self.slab(x0, x1, y0, y1, z1 - t, z1, col)
            self.slab(x0, x0 + t, y0, y1, z0 + t, z1 - t, col)
            self.slab(x1 - t, x1, y0, y1, z0 + t, z1 - t, col)
        else:  # plan
            self.slab(x0, x1, y0, y0 + t, z0, z1, col)
            self.slab(x0, x1, y1 - t, y1, z0, z1, col)
            self.slab(x0, x0 + t, y0 + t, y1 - t, z0, z1, col)
            self.slab(x1 - t, x1, y0 + t, y1 - t, z0, z1, col)

    def bar(self, x, y, z, r, a, b, col, axis="z", n=16, cap=0.0):
        """Round bar from a to b along `axis`; the coordinate of that axis is ignored. `cap` rounds its ends."""
        keep = self.m
        self.m = keep @ Matrix.Translation({"x": (0, y, z), "y": (x, 0, z), "z": (x, y, 0)}[axis])
        a, b = sorted((a, b))
        if cap:
            self.tube([(r - cap, a), (r, a + cap), (r, b - cap), (r - cap, b)], col, axis, n)
        else:
            self.tube([(r, a), (r, b)], col, axis, n)
        self.m = keep

    def turned(self, x, y, z, prof, col, axis="z", n=20):
        """Turned part whose profile (radius, distance[, colour]) starts at the point and runs along `axis`."""
        keep = self.m
        self.m = keep @ Matrix.Translation((x, y, z))
        self.tube(prof, col, axis, n)
        self.m = keep

    def run(self, pts, r, col="pipe", n=12, bend=1.6):
        """Pipe through the points with round bends and a collar at either side of each bend."""
        p = [Vector(q) for q in pts]
        path = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:], strict=False):
            u, v = (a - b).normalized(), (c - b).normalized()
            q = min(r * bend * 1.5, (a - b).length * 0.48, (c - b).length * 0.48)
            s, e = b + u * q, b + v * q
            for i in range(5):
                t = i / 4
                path.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
        path.append(p[-1])
        self.pipe(path, r, col, n)

    def pipe(self, path, r, col, n):
        """Round pipe whose ring is carried along the path, so that it does not twist."""
        rings, side = [], None
        for i, q in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            if side is None:
                side = d.cross(Vector((0.31, 0.52, 0.79)))
            side = (side - d * side.dot(d)).normalized()
            up = d.cross(side)
            rings.append(
                self._add(
                    [q + (side * math.cos(math.tau * k / n) + up * math.sin(math.tau * k / n)) * r for k in range(n)]
                )
            )
        for a, b in zip(rings, rings[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], col)
        self.poly([rings[0] + i for i in reversed(range(n))], col)
        self.poly([rings[-1] + i for i in range(n)], col)

    def collar(self, x, y, z, r, axis="z", col="brass", w=16, n=8):
        """Hexagon or octagon of a pipe union."""
        a = {"x": x, "y": y, "z": z}[axis]
        self.bar(x, y, z, r, a - w / 2, a + w / 2, col, axis, n)

    def wheel(self, x, y, z, r, axis, out, col="wheel"):
        """Hand wheel of a valve on its spindle; `out` is the length, negative to look the other way."""
        a = {"x": x, "y": y, "z": z}[axis]
        s = 1 if out > 0 else -1
        self.bar(x, y, z, 5, a, a + out, "steel", axis, 8)
        self.bar(x, y, z, 10, a + out - 5 * s, a + out + 5 * s, col, axis, 10)
        c = {"x": (a + out, y, z), "y": (x, a + out, z), "z": (x, y, a + out)}[axis]
        e, f = {"x": ((0, 1, 0), (0, 0, 1)), "y": ((1, 0, 0), (0, 0, 1)), "z": ((1, 0, 0), (0, 1, 0))}[axis]
        c, e, f = Vector(c), Vector(e), Vector(f)
        pts = [c + (e * math.cos(math.tau * i / 16) + f * math.sin(math.tau * i / 16)) * r for i in range(17)]
        self.wire(pts, 4.2, col, 6)
        for i in range(4):
            t = math.tau * i / 4 + 0.4
            self.wire([c, c + (e * math.cos(t) + f * math.sin(t)) * r], 2.8, col, 5)

    def gate_valve(self, x, y, z, r, axis="y", out=-70):
        """Gate valve in an upright pipe of radius r, its spindle along `axis`."""
        self.bar(x, y, z, r * 1.45, z - r * 1.5, z + r * 1.5, "brass", "z", 14, r * 0.25)
        for s in (-1, 1):
            self.collar(x, y, z + s * r * 1.75, r * 1.45, "z", "brass", r * 0.7)
        a = {"x": x, "y": y}[axis]
        s = 1 if out > 0 else -1
        self.bar(x, y, z, r * 0.95, a, a + s * r * 2.0, "brass", axis, 12)
        self.collar(
            *((x + s * r * 2.1, y, z) if axis == "x" else (x, y + s * r * 2.1, z)), r * 1.1, axis, "brass", r * 0.6
        )
        self.wheel(x, y, z, 30, axis, out)

    def check_valve(self, x, y, z, r, axis="x", out=1):
        """Check valve with its small drain socket at the side."""
        self.bar(x, y, z, r * 1.4, z - r * 1.4, z + r * 1.4, "brass", "z", 14, r * 0.3)
        for s in (-1, 1):
            self.collar(x, y, z + s * r * 1.6, r * 1.45, "z", "brass", r * 0.6)
        a = {"x": x, "y": y}[axis]
        self.bar(x, y, z, r * 0.6, a, a + out * r * 2.1, "brass", axis, 10)
        self.collar(
            *((a + out * r * 2.2, y, z) if axis == "x" else (x, a + out * r * 2.2, z)),
            r * 0.72,
            axis,
            "bright",
            r * 0.7,
        )

    def coupling(self, x, y, z, axis, out, male=False, r=19):
        """Half of a quick-connect coupling: a socket with its sleeve, or a plug with its nose. Returns where it ends."""
        a, s = {"x": x, "y": y, "z": z}[axis], (1 if out > 0 else -1)
        body = "bright"
        self.bar(x, y, z, r * 0.7, a, a + 12 * s, "brass", axis, 8)
        if male:
            self.bar(x, y, z, r * 0.92, a + 12 * s, a + 26 * s, body, axis, 6)
            self.bar(x, y, z, r * 0.62, a + 26 * s, a + 48 * s, body, axis, 14, 2)
            return a + 48 * s
        self.bar(x, y, z, r * 0.95, a + 12 * s, a + 24 * s, body, axis, 14)
        self.bar(x, y, z, r * 1.1, a + 24 * s, a + 50 * s, body, axis, 18, 2)
        self.bar(x, y, z, r * 0.7, a + 50 * s, a + 50.4 * s, "void", axis, 14)
        return a + 50 * s

    def contactor(self, x, y, z, w=88, h=112, d=92, aux=True, col="phenol"):
        """Three-pole contactor on a wall that looks to -y; (x, z) is its middle, y the wall."""
        x0, x1, z0, z1 = x - w / 2, x + w / 2, z - h / 2, z + h / 2
        self.slab(x0 - 6, x1 + 6, y - 5, y, z0 - 6, z1 + 6, "zinc")
        self.slab(x0, x1, y - d * 0.55, y - 5, z0, z1, "black2", 1.5)
        self.slab(x0 + 5, x1 - 5, y - d, y - d * 0.55, z0 + h * 0.22, z1 - h * 0.22, col, 3)
        for i in range(4):
            u = x0 + w * i / 3
            self.slab(u - 1.6, u + 1.6, y - d * 0.8, y - d * 0.55, z0, z1, col)
        for i in range(3):
            u = x0 + w * (i + 0.5) / 3
            for s in (-1, 1):
                v = z + s * h * 0.39
                self.slab(u - w * 0.11, u + w * 0.11, y - d * 0.62, y - d * 0.55, v - h * 0.07, v + h * 0.07, "brass")
                keep = self.m
                self.on(keep @ Vector((u, y - d * 0.62, v)))
                self.screw(0, 0, 0, w * 0.06)
                self.m = keep
        if aux:
            self.slab(x0, x0 + w * 0.34, y - d - 14, y - d, z1 - h * 0.46, z1 - h * 0.22, "black2", 1)

    def transformer(self, x, y, z, w, d, h, terminals=8):
        """Laminated core in brackets with its winding before it; it stands on z and looks to -y."""
        a, b = x - w / 2, x + w / 2
        self.slab(a, b, y - d / 2, y + d / 2, z, z + h * 0.18, "core")
        self.slab(a, b, y - d / 2, y + d / 2, z + h * 0.72, z + h * 0.9, "core")
        for s in (-1, 0, 1):
            q = w * (0.09 if s else 0.0)
            u = x + s * (w / 2 - w * 0.09)
            if s:
                self.slab(u - q, u + q, y - d / 2, y + d / 2, z + h * 0.18, z + h * 0.72, "core")
        for s in (-1, 1):
            self.slab(
                x + s * w * 0.21 - w * 0.17,
                x + s * w * 0.21 + w * 0.17,
                y - d * 0.72,
                y + d * 0.72,
                z + h * 0.2,
                z + h * 0.7,
                "winding",
                5,
            )
            self.slab(
                x + s * w * 0.21 - w * 0.172,
                x + s * w * 0.21 + w * 0.172,
                y - d * 0.725,
                y + d * 0.725,
                z + h * 0.4,
                z + h * 0.5,
                "tape",
                0,
            )
        for zz in (z + h * 0.02, z + h * 0.74):
            for s in (-1, 1):
                self.slab(a - 4, b + 4, *sorted((y + s * d / 2, y + s * (d / 2 + 4))), zz, zz + h * 0.14, "zinc")
                for u in (a + 6, b - 6):
                    self.bar(u, y, zz + h * 0.07, 5, y + s * (d / 2 + 4), y + s * (d / 2 + 9), "bright", "y", 6)
        if terminals:
            keep = self.m
            self.on(keep @ Vector((x, y - d * 0.2, z + h * 0.9)), (1, 0, 0), (0, 1, 0))
            self.strip(0, 0, 0, terminals, (w - 16) / terminals, min(34, d * 0.7), (None, None))
            self.m = keep

    def can(self, x, y, z, r, h, col="can", n=18):
        """Large electrolytic capacitor with two screw terminals on top."""
        self.turned(
            x,
            y,
            z,
            [(r * 0.96, 0), (r, 3), (r, h - 3), (r * 0.95, h), (r * 0.88, h - 1), (r * 0.88, h - 1.1)],
            col,
            "z",
            n,
        )
        self.bar(x, y, 0, r * 0.88, z + h - 2, z + h - 0.6, "black2", "z", n)
        for s in (-1, 1):
            self.bar(x + s * r * 0.36, y, 0, r * 0.17, z + h - 1, z + h + 7, "bright", "z", 6)

    def breaker(self, u, v, w=30, h=62, on=True):
        """Circuit breaker in the current frame: black case, lever up when it is on."""
        self.slab(u - w / 2, u + w / 2, v - h / 2, v + h / 2, 0, 5, "black2", 1)
        self.slab(u - w * 0.2, u + w * 0.2, v - h * 0.3, v + h * 0.3, 5, 6, "black")
        s = 1 if on else -1
        self.slab(u - w * 0.15, u + w * 0.15, *sorted((v + s * h * 0.05, v + s * h * 0.25)), 5, 17, "white", 1.5)

    def bolts(self, *at, r=4.5, col="bright"):
        """Hexagon heads in the current frame, (u, v[, w])."""
        for p in at:
            u, v, z = (*p, 0)[:3]
            self.bar(u, v, 0, r, z, z + r * 0.8, col, "z", 6)

    def pull(self, u, v, h=90, out=30, col="bright", along="y"):
        """Bent handle in the current frame."""
        d = (0, 1) if along == "y" else (1, 0)
        self.wire(
            [
                (u + d[0] * s * h / 2, v + d[1] * s * h / 2, q)
                for s, q in ((-1, 0), (-1, out * 0.8), (-0.9, out), (0.9, out), (1, out * 0.8), (1, 0))
            ],
            4,
            col,
            8,
        )

    def disc(self, name, r, u, v, z, n=32):
        """Round printed face: the circle inside the picture `name`."""
        u0, v0, u1, v1 = self.rects[name][0]
        a = [math.tau * i / n for i in range(n)]
        k = self._add([(u + r * math.cos(t), v + r * math.sin(t), z) for t in a])
        cu, cv, du, dv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
        self.poly([k + i for i in range(n)], [(cu + du * math.cos(t), cv + dv * math.sin(t)) for t in a])
