"""Many small faces as one mesh, coloured from the printed sheet: `Sheet.quad` takes a rect of the sheet or the name of a plain colour."""

import math

import geo

try:
    import bpy
except ImportError:
    bpy = None


class Sheet:
    def __init__(self, flat):
        self.flat, self.vs, self.fs, self.uv = flat, [], [], []

    def quad(self, pts, paint):
        """Corners from the lower left, counter-clockwise as seen; also for polygons in a plain colour."""
        n = len(self.vs)
        self.vs += pts
        self.fs.append(tuple(range(n, n + len(pts))))
        if isinstance(paint, str):
            self.uv += [self.flat[paint]] * len(pts)
        else:
            u0, v0, u1, v1 = paint
            self.uv += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

    def poly(self, pts, uvs):
        n = len(self.vs)
        self.vs += pts
        self.fs.append(tuple(range(n, n + len(pts))))
        self.uv += uvs

    def dome(self, at, axis, rings, paint, n=8):
        """Turned body with shared corners: rings (radius, height) along `axis` = (right, up, out) unit vectors; the last ring may be 0."""
        r, u, o = axis
        base = len(self.vs)
        for rad, h in rings:
            for i in range(n):
                a = 2 * math.pi * i / n
                c, s = rad * math.cos(a), rad * math.sin(a)
                self.vs.append(tuple(at[j] + r[j] * c + u[j] * s + o[j] * h for j in range(3)))
        for k in range(len(rings) - 1):
            col = paint[k] if isinstance(paint, (list, tuple)) else paint
            for i in range(n):
                a, b = base + k * n + i, base + k * n + (i + 1) % n
                if rings[k + 1][0] < 0.01:
                    if i:
                        continue
                    self.fs.append(tuple(base + k * n + j for j in range(n)))
                    self.uv += [self.flat[col]] * n
                else:
                    self.fs.append((a, b, b + n, a + n))
                    self.uv += [self.flat[col]] * 4

    def object(self, name, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.vs, [], self.fs)
        lay = me.uv_layers.new(name="art").data
        for i, q in enumerate(self.uv):
            lay[i].uv = q
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        geo.shade(ob)
        return ob
