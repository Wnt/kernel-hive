"""Shared tools for the inside of the 4000D: materials, frames and solids that wear a drawn picture on some of their faces."""

import math

import geo
import pipeline as pl

from machines.ibm5160 import boards as ibm5160_boards
from machines.c4000d.case import B

X = 80.0  # the motherboard's upper face
MAIN = ((X, B - 28, 435.0), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))  # a to the front, h up, parts towards the glass


class Kit(ibm5160_boards.Kit):
    def part_label(self, rect, w, h):
        """A strip of a picture on a face that looks up."""
        self.quad([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], rect)

    def ring(self, prof, col, n=24):
        """Turned part along z that is open at both ends."""
        rows = [
            self._add([(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n)])
            for r, z in prof
        ]
        for a, b in zip(rows, rows[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], col)

    def coin(self, r, z, name, n=20):
        """Round print: the disc inside a square picture."""
        u0, v0, u1, v1 = self.rects[name][0]
        ring = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
        q = self._add([(r * x, r * y, z) for x, y in ring])
        uv = [(u0 + (u1 - u0) * (x + 1) / 2, v0 + (v1 - v0) * (y + 1) / 2) for x, y in ring]
        self.poly([q + i for i in range(n)], uv)


class Shop:
    """Material and artwork of the inner parts, with the closed model's own beside them."""

    def __init__(self, a, arts, m):
        self.arts, self.m = arts | {"xt": arts["c4in"]}, m
        self.rects, self.patch = arts["c4in"]["rects"], arts["c4in"]["patch"]
        self.inside = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/c4_inside.png")
        self.metal = pl.material("inmetal", "#ffffff", 0.34, 0.75, tex=f"{a}/c4_inside.png")

    def kit(self, *frame):
        return Kit(self.arts, *frame)

    def done(self, k, name, metal=False):
        return k.make("bits_" + name, self.metal if metal else self.inside)

    def dress(self, ob, colour, pics=(), metal=False):
        """One colour all over; `pics` = (picture, way the faces look, lower left corner, right, up), the last two as long as the picture."""
        ob.data.materials.clear()
        ob.data.materials.append(self.metal if metal else self.inside)
        lay = pl.layer(ob.data, "art").data
        flat = self.patch[colour]
        pics = [(self.rects[n][0], *(geo.Vector(q) for q in rest)) for n, *rest in pics]
        for p in ob.data.polygons:
            p.material_index = 0
            hit = next((q for q in pics if p.normal.dot(q[1].normalized()) > 0.9), None)
            for i in p.loop_indices:
                if not hit:
                    lay[i].uv = flat
                    continue
                (u0, v0, u1, v1), _, at, r, u = hit
                c = ob.data.vertices[ob.data.loops[i].vertex_index].co - at
                s, t = (min(max(c.dot(e) / e.length_squared, 0.001), 0.999) for e in (r, u))
                lay[i].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
        return ob

    def slab(self, colour, x0, x1, y0, y1, z0, z1, r=0.0, metal=False, pics=(), seg=1):
        ob = geo.box("solid", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), self.inside, r, seg)
        return self.dress(ob, colour, pics, metal)


def bx(k, x0, x1, y0, y1, z0, z1, col, top=None):
    """Box of a kit between limits, closed below."""
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, top=top, floor=True)


def pic(k, name, at, right, up, w, h):
    c, r, u = geo.Vector(at), geo.Vector(right) * (w / 2), geo.Vector(up) * (h / 2)
    k.at().quad([c - r - u, c + r - u, c + r + u, c - r + u], name)


def on_board(pts):
    """(a, v) of the motherboard -> (y, z) of the case."""
    return [(B - 28 - a, 435.0 - v) for a, v in pts]


def raised(s, colour, pts, h0, h1, pics=(), r=0.0, holes=(), inner=None):
    """Plate standing on the motherboard from h0 to h1; pts in (a, v)."""
    ob = geo.prism("solid", on_board(pts), "x", X - h0, X - h1, s.inside, r, 1)
    if holes:
        geo.cut(ob, [geo.prism("c", on_board(q), "x", X - h0 + 3, X - h1 - 3, None) for q in holes], inner)
    return s.dress(ob, colour, pics)


def front_picture(name):
    """The whole board's picture, for faces that look to the glass side."""
    return (name, (-1, 0, 0), (0, B - 28, 130), (0, -244, 0), (0, 0, 305))


def back_picture(name):
    return (name, (1, 0, 0), (0, B - 272, 130), (0, 244, 0), (0, 0, 305))
