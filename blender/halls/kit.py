"""Geometry kit for the baked halls: everything is written in the viewer's own
frame (metres, y up, -z forward) and only turned to Blender's when it is baked.

Large flat pieces ("big") get a rectangle each in the lightmap. Small furniture
("small") carries its light in its vertices. Nothing is lit at run time.
"""

import math

import numpy as np


class Kit:
    def __init__(self):
        # (material, points, uv, width, height, rows): rows of n points each, the
        # lowest row first; two rows of two are a plain rectangle.
        self.big = []
        self.small = []  # (material, points, faces, uv0, flat: one loose face)
        self.lights = []  # area lights: centre, facing, width, height, watts, colour
        self.spreads = {}  # of those area lights that shine in a cone: which one, its angle in degrees
        self.points = []  # point lights: centre, radius, watts, colour
        self.glow = []  # emitters seen by the bake only: 4 points, colour, strength
        self.materials = {}
        self.stack = [np.eye(4)]

    # -- frames ---------------------------------------------------------------
    def at(self, x=0.0, y=0.0, z=0.0, ry=0.0):
        c, s = math.cos(ry), math.sin(ry)
        frame = np.array([[c, 0, s, x], [0, 1, 0, y], [-s, 0, c, z], [0, 0, 0, 1]], float)
        kit = self

        class Frame:
            def __enter__(self):
                kit.stack.append(kit.stack[-1] @ frame)

            def __exit__(self, *_):
                kit.stack.pop()

        return Frame()

    def place(self, points):
        m = self.stack[-1]
        return np.asarray(points, float) @ m[:3, :3].T + m[:3, 3]

    def turn(self, vector):
        return self.stack[-1][:3, :3] @ np.asarray(vector, float)

    def material(self, name, color="#ffffff", tex=None, metres=1.0, emit=0.0, bake=1.0, gloss=0.0, alpha=1.0, fine=1.0):
        """gloss (0..1, a mirror on top) and alpha are drawn by sketch.py only.
        fine: how many times finer the light on it is kept than on the rest."""
        self.materials[name] = {"color": color, "tex": tex, "metres": metres,
                                "emit": emit, "bakeEmit": bake, "fine": fine}
        if gloss or alpha < 1:
            self.materials[name] |= {"gloss": gloss, "alpha": alpha}
        return name

    # -- big pieces -----------------------------------------------------------
    def quad(self, material, a, b, c, d, fit=False, uv0=(0.0, 0.0)):
        """Corners counter-clockwise seen from the front, starting lower left."""
        p = self.place([a, b, c, d])
        w = (np.linalg.norm(p[1] - p[0]) + np.linalg.norm(p[2] - p[3])) / 2
        h = (np.linalg.norm(p[3] - p[0]) + np.linalg.norm(p[2] - p[1])) / 2
        if w < 1e-4 or h < 1e-4:
            return
        if fit:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            m = self.materials[material]["metres"]
            u, v = uv0
            uv = [(u / m, v / m), ((u + w) / m, v / m), ((u + w) / m, (v + h) / m), (u / m, (v + h) / m)]
        self.big.append((material, p[[0, 1, 3, 2]], np.array(uv, float)[[0, 1, 3, 2]], w, h, 2))

    def strip(self, material, low, high, front):
        """A curved band between two rows of points, one smooth piece of lightmap.
        front: a point its lit side faces, or a direction ("up" / "down")."""
        a, b = self.place(low), self.place(high)
        middle = len(a) // 2
        normal = np.cross(a[middle] - a[middle - 1], b[middle] - a[middle])
        want = {"up": np.array([0, 1, 0]), "down": np.array([0, -1, 0])}.get(
            front if isinstance(front, str) else None)
        if want is None:
            want = self.place([front])[0] - a[middle]
        if normal @ want < 0:
            a, b = a[::-1], b[::-1]
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((a + b) / 2, axis=0), axis=1))])
        h = float(np.linalg.norm(b - a, axis=1).mean())
        m = self.materials[material]["metres"]
        uv = np.concatenate([np.column_stack([run, np.zeros(len(run))]),
                             np.column_stack([run, np.full(len(run), h)])]) / m
        self.big.append((material, np.concatenate([a, b]), uv, float(run[-1]), h, 2))

    def grid(self, material, rows, front, small=False, plan=False, crease=35.0, sharp=1.0):
        """A smooth surface through rows of points, each row as long as the others.
        front is as in strip, for the first band; None: the rows already run the right way. It is cut where it bends by more
        than `crease` degrees between bands. small: its light is kept in the vertices.
        plan: the texture lies as if seen from above, else it follows the surface.
        sharp: how many times finer its light is than that of the rest."""
        local = np.asarray(rows, float)
        m, n = local.shape[:2]
        p = self.place(local.reshape(-1, 3)).reshape(m, n, 3)
        # All the way round: both ends at the very same place, or rounding opens a slit between them.
        p[:, -1] = np.where(np.abs(p[:, -1] - p[:, 0]).max() < 1e-6, p[:, 0], p[:, -1])
        across = np.cross(p[:-1, 1:] - p[:-1, :-1], p[1:, :-1] - p[:-1, :-1])
        # A band that starts in a point has no area there: take the other diagonal in.
        across += np.cross(p[1:, 1:] - p[1:, :-1], p[1:, 1:] - p[:-1, 1:])
        middle = min(n // 2, n - 2)
        want = {"up": np.array([0, 1, 0]), "down": np.array([0, -1, 0])}.get(
            front if isinstance(front, str) else None)
        if want is None and front is not None:
            want = self.place([front])[0] - p[0, middle]
        if front is not None and across[0, middle] @ want < 0:
            p, local, across = p[:, ::-1], local[:, ::-1], across[:, ::-1]
        size = np.linalg.norm(across, axis=2, keepdims=True)
        normal = across / np.maximum(size, 1e-12)
        bend = np.degrees(np.arccos(np.clip((normal[1:] * normal[:-1]).sum(axis=2), -1, 1)))
        solid = (size[1:, :, 0] > 1e-9) & (size[:-1, :, 0] > 1e-9)
        cuts = [i + 1 for i in range(m - 2) if solid[i].any() and np.median(bend[i][solid[i]]) > crease]
        metres = self.materials[material]["metres"]
        for a, b in zip([0, *cuts], [*cuts, m - 1]):
            part = p[a:b + 1]
            count = b + 1 - a
            along = np.linalg.norm(np.diff(part, axis=1), axis=2).mean(axis=0)
            up = np.linalg.norm(np.diff(part, axis=0), axis=2).mean(axis=1)
            u, v = np.concatenate([[0], np.cumsum(along)]), np.concatenate([[0], np.cumsum(up)])
            if u[-1] < 1e-4 or v[-1] < 1e-4:
                continue
            if plan:
                flat = local[a:b + 1].reshape(-1, 3)
                uv = np.column_stack([flat[:, 0], -flat[:, 2]]) / metres
            else:
                uv = np.column_stack([np.tile(u, count), np.repeat(v, n)]) / metres
            if small:
                faces = [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i)
                         for k in range(count - 1) for i in range(n - 1)]
                self.small.append((material, part.reshape(-1, 3), faces, uv, False))
            else:
                self.big.append((material, part.reshape(-1, 3), uv, float(u[-1]) * sharp, float(v[-1]) * sharp, count))

    def wall(self, material, x0, x1, y0, y1, z=0.0, fit=False):
        """Facing +z."""
        self.quad(material, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), fit, (x0, y0))

    def floor(self, material, x0, x1, z0, z1, y=0.0):
        """Facing up; z0 is the near (larger) edge."""
        self.quad(material, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), uv0=(x0, -z0))

    def ceiling(self, material, x0, x1, z0, z1, y):
        self.quad(material, (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), uv0=(x0, z1))

    def box(self, material, x, y, z, w, h, d, skip="", big=True):
        """Standing on y. skip: any of 'tbnsew' (top bottom near south=far east west)."""
        x0, x1, y0, y1, z0, z1 = x - w / 2, x + w / 2, y, y + h, z + d / 2, z - d / 2
        sides = {
            "n": ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)),
            "s": ((x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1)),
            "e": ((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)),
            "w": ((x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1)),
            "t": ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
            "b": ((x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)),
        }
        for side, corners in sides.items():
            if side in skip:
                continue
            if big:
                self.quad(material, *corners)
            else:
                self.mesh(material, corners, [(0, 1, 2, 3)], uv="flat")

    # -- small pieces ---------------------------------------------------------
    def mesh(self, material, points, faces, uv=None):
        p = self.place(points)
        m = self.materials[material]["metres"]
        if uv == "flat":
            local = np.asarray(points, float)
            spread = np.ptp(local, axis=0)
            axes = [i for i in range(3) if i != int(np.argmin(spread))]
            t = local[:, axes] / m
        elif uv is None:  # the front view
            t = np.asarray(points, float)[:, [0, 1]] / m
        else:
            t = np.asarray(uv, float)
        self.small.append((material, p, faces, t, uv == "flat"))

    def slab(self, material, w, h, d, r=0.03, bevel=0.008, y=0.0, x=0.0, z=0.0, tilt=0.0):
        """Rounded rectangle lying flat, soft top edge. tilt turns it about x."""
        ring = []
        for cx, cz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for step in range(4):
                a = math.radians(start + step * 30)
                ring.append((cx * (w / 2 - r), cz * (d / 2 - r), math.cos(a), math.sin(a)))
        levels = [(0, r), (h - bevel, r), (h - bevel * 0.3, r - bevel * 0.7), (h, r - bevel * 2)]
        points = [(px + c * q, py, pz + s * q) for py, q in levels for px, pz, c, s in ring]
        n = len(ring)
        faces = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n)
                 for k in range(len(levels) - 1) for i in range(n)]
        points = np.array(points)
        top = tuple(reversed(range((len(levels) - 1) * n, len(levels) * n)))
        faces.append(top)
        faces.append(tuple(range(n)))
        if tilt:
            c, s = math.cos(tilt), math.sin(tilt)
            points = points @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T
        self.mesh(material, points + np.array([x, y, z]), faces)

    def tube(self, material, a, b, r=0.012, sides=7, r2=None):
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = b - a
        axis /= np.linalg.norm(axis)
        side = np.cross(axis, (0, 1, 0) if abs(axis[1]) < 0.9 else (1, 0, 0))
        side /= np.linalg.norm(side)
        up = np.cross(axis, side)
        r2 = r if r2 is None else r2
        points = [end + (side * math.cos(t) + up * math.sin(t)) * q
                  for end, q in ((a, r), (b, r2))
                  for t in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
        faces = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
        faces += [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))]
        self.mesh(material, points, faces)

    def ball(self, material, x, y, z, r, rows=7, cols=12, squash=1.0):
        points = [(x, y - r * squash, z)]
        for i in range(1, rows):
            t = math.pi * i / rows - math.pi / 2
            points += [(x + r * math.cos(t) * math.cos(a), y + r * math.sin(t) * squash,
                        z + r * math.cos(t) * math.sin(a))
                       for a in np.linspace(0, 2 * math.pi, cols, endpoint=False)]
        points.append((x, y + r * squash, z))
        last = len(points) - 1
        faces = [(0, 1 + i, 1 + (i + 1) % cols) for i in range(cols)]
        for k in range(rows - 2):
            faces += [(1 + k * cols + i, 1 + (k + 1) * cols + i,
                       1 + (k + 1) * cols + (i + 1) % cols, 1 + k * cols + (i + 1) % cols)
                      for i in range(cols)]
        top = 1 + (rows - 2) * cols
        faces += [(last, top + (i + 1) % cols, top + i) for i in range(cols)]
        self.mesh(material, points, faces)

    # -- light ----------------------------------------------------------------
    def area(self, x, y, z, facing, w, h, watts, color=(1, 0.95, 0.87), spread=180):
        if spread < 180:
            self.spreads[len(self.lights)] = spread
        self.lights.append((self.place([(x, y, z)])[0], self.turn(facing), w, h, watts, color))

    def point(self, x, y, z, r, watts, color=(1, 0.8, 0.55)):
        self.points.append((self.place([(x, y, z)])[0], r, watts, color))

    # -- furniture ------------------------------------------------------------
    def chair(self, shell, metal, kind=0):
        """Sitting at the origin, looking towards -z."""
        if kind == 0:  # tubular school chair
            self.slab(shell, 0.4, 0.035, 0.39, r=0.07, y=0.43)
            self.slab(shell, 0.4, 0.03, 0.2, r=0.07, y=0.7, z=0.235, tilt=math.radians(80))
            for s in (-1, 1):
                self.tube(metal, (s * 0.18, 0, -0.2), (s * 0.17, 0.43, -0.14))
                self.tube(metal, (s * 0.18, 0, 0.24), (s * 0.18, 0.44, 0.16))
                self.tube(metal, (s * 0.18, 0.44, 0.16), (s * 0.18, 0.83, 0.27))
                self.tube(metal, (s * 0.17, 0.42, -0.14), (s * 0.18, 0.43, 0.17))
        else:  # office chair on a star base
            self.slab(shell, 0.43, 0.06, 0.42, r=0.11, bevel=0.02, y=0.43)
            self.slab(shell, 0.37, 0.045, 0.28, r=0.09, bevel=0.015, y=0.74, z=0.27, tilt=math.radians(82))
            self.tube(metal, (0, 0.1, 0), (0, 0.42, 0), 0.028)
            self.tube(metal, (0, 0.44, 0.2), (0, 0.66, 0.29), 0.018)
            for i in range(5):
                a = i * math.tau / 5 + 0.3
                x, z = math.cos(a) * 0.27, math.sin(a) * 0.27
                self.tube(metal, (0, 0.1, 0), (x, 0.065, z), 0.02, r2=0.013)
                self.ball(metal, x, 0.028, z, 0.028, 4, 6)

    def desk(self, top, metal, w=1.4, d=0.78, h=0.72, legs=True):
        self.box(top, 0, h - 0.035, 0, w, 0.035, d)
        if legs:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    self.box(metal, sx * (w / 2 - 0.05), 0, sz * (d / 2 - 0.05), 0.035, h - 0.035,
                             0.035, skip="tb", big=False)
                self.box(metal, sx * (w / 2 - 0.05), h - 0.085, 0, 0.03, 0.05, d - 0.13, skip="t", big=False)

    def plant(self, pot, leaf, height=1.3, seed=1):
        rng = np.random.default_rng(seed)
        self.tube(pot, (0, 0, 0), (0, 0.3, 0), 0.14, 14, 0.18)
        for i in range(16):
            a = rng.uniform(0, math.tau)
            reach = rng.uniform(0.12, 0.48)
            tip = height * rng.uniform(0.55, 1.0)
            spine = [(0.0, 0.28), (reach * 0.35, tip * 0.75), (reach * 0.8, tip), (reach * 1.35, tip * 0.86)]
            widths = (0.012, 0.045, 0.075, 0.0)
            points = []
            for (r, y), half in zip(spine, widths):
                for s in (-1, 1):
                    points.append((math.cos(a) * r - math.sin(a) * half * s, y,
                                   math.sin(a) * r + math.cos(a) * half * s))
            faces = [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(3)]
            self.mesh(leaf, points, faces)
