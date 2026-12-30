"""Coordinates and small helpers shared by the inside of the Ultra 20.

The motherboard and the drives were scaled from Sun's straight-on photo Ultra20_leftopen_zoom.jpg.
Depths come from two PC Watch photos (2005) of the open machine: their cameras were solved from
the board's screws, the cover's catches and the case corners (1 to 4 px off at 800 px), and what
both show was found by crossing the two rays, which met within 1 mm for most points.
"""

import math

import geo
import pipeline as pl
from machines.ultra20.desk import block, turn, W

CX = 88.0  # component face of the motherboard; it faces the open side, -X
XO = W / 2


def uv1(x, y):
    """Pixel of the upper board crop (100,270, four times enlarged) -> mm on the board."""
    return (x / 4 - 18) / 1.6803, (y / 4 - 18) / 1.6623


def uv2(x, y):
    """The same for the lower crop (100,540)."""
    return (x / 4 - 18) / 1.6803, (y / 4 + 252) / 1.6623


def yz(u, v):
    return 209.6 - u, 315.0 - v


def near(x, y):
    """Pixel of the drive crop (400,120, four times enlarged) -> y, z on the plane of the drive fronts."""
    return (68 - x / 4) / 1.73, 218.8 + (328 - y / 4) / 1.73


class Kit:
    def __init__(self, m, arts):
        self.m, self.arts = m, arts

    def ink(self, ob, colour):
        """Plain colour from the atlas: no draw call of its own."""
        u0, v0, u1, v1 = self.arts["in_c_" + colour][0]
        ob.data.materials.clear()
        ob.data.materials.append(self.m["ins"])
        lay = pl.layer(ob.data, "art")
        for p in ob.data.polygons:
            p.material_index = 0
        for lp in lay.data:
            lp.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
        return ob

    def box(self, x0, x1, y0, y1, z0, z1, colour, r=0.0, seg=1):
        ob = block("b", x0, x1, min(z0, z1), max(z0, z1), min(y0, y1), max(y0, y1), None, r, seg)
        return self.metal(ob, colour)

    def metal(self, ob, colour):
        if colour in self.m:
            ob.data.materials.clear()
            ob.data.materials.append(self.m[colour])
            for p in ob.data.polygons:
                p.material_index = 0
            return ob
        return self.ink(ob, colour)

    def chip(self, u, v, w, h, t, colour, base=0.0, r=0.0):
        """Box on the motherboard: centre, size along and down the board, height."""
        y, z = yz(u, v)
        return self.box(CX - base - t, CX - base, y - w / 2, y + w / 2, z - h / 2, z + h / 2, colour, r)

    def can(self, u, v, r, t0, t1, colour, n=12):
        return self.metal(geo.cylinder("c", r, CX - t1, CX - t0, "x", None, yz(u, v), n), colour)

    def pic(self, name, x, y, z, w, h, right=(0, -1, 0), up=(0, 0, 1)):
        return geo.decal("p", w, h, (x, y, z), right, up, self.m["ins"], self.arts["in_" + name][0])

    def disc(self, name, x, y, z, r):
        """Round label facing the open side."""
        ob = geo.loft(
            "disc", [geo.yz([(y - r * math.cos(t), z + r * math.sin(t)) for t in turn(28)], x)], None, True, False
        )
        if ob.data.polygons[0].normal.x > 0:  # a lone face has no outside: it had turned its back to the visitor
            ob.data.flip_normals()
        ob = self.ink(ob, "white")
        u0, v0, u1, v1 = self.arts["in_" + name][0]
        lay = ob.data.uv_layers["art"].data
        for lp in ob.data.loops:
            c = ob.data.vertices[lp.vertex_index].co
            lay[lp.index].uv = (u0 + (u1 - u0) * ((y - c.y) / r / 2 + 0.5), v0 + (v1 - v0) * ((c.z - z) / r / 2 + 0.5))
        return ob

    def on_board(self, name, u, v, w, h, t):
        y, z = yz(u, v)
        return self.pic(name, CX - t - 0.08, y, z, w, h)

    def wire(self, pts, r, colour, n=5, per=4):
        return self.metal(geo.tube("w", pts, r, None, n, per), colour)

    def screw(self, x, y, z, r=3.2):
        """Pan head facing the open side."""
        rings = [geo.yz([(y + q * math.cos(t), z + q * math.sin(t)) for t in turn(10)], x - d)
                 for q, d in ((r, 0), (r, 1.4), (r * 0.7, 2.1))]  # fmt: skip
        head = geo.loft("s", rings, self.m["steel"], False, True)
        return [head, self.box(x - 2.3, x - 1.9, y - r * 0.5, y + r * 0.5, z - 0.4, z + 0.4, "black"),
                self.box(x - 2.3, x - 1.9, y - 0.4, y + 0.4, z - r * 0.5, z + r * 0.5, "black")]  # fmt: skip

    def strap(self, pts, w, t, side, colour, per=5, flat=None):
        """Flat cable of width w along pts, its width along `side`, or square to the normal `flat`."""
        path = geo.tube("path", pts, 0.01, None, 4, per)  # only for its smooth centre line
        co = [v.co.copy() for v in path.data.vertices]
        geo.bpy.data.objects.remove(path)
        mid = [sum(co[i : i + 4], geo.Vector()) / 4 for i in range(0, len(co), 4)]
        s = geo.Vector(side).normalized()
        loops = []
        for i, q in enumerate(mid):
            d = (mid[min(i + 1, len(mid) - 1)] - mid[max(i - 1, 0)]).normalized()
            if flat:
                n = geo.Vector(flat)
                s = n.cross(d).normalized()
            else:
                n = d.cross(s)
                n = n.normalized() if n.length > 1e-3 else geo.Vector((1, 0, 0))
            loops.append([q + s * a * w / 2 + n * b * t / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        return self.metal(geo.loft("strap", loops, None), colour)
