"""Shapes shared by the parts of the IBM z14. A `Sheet` collects everything that carries printed matter or a plain colour into one mesh
of one material; it is aimed at a frame and one of its faces, and then takes x from the left as one looks at it, the depth into the
frame and z from the floor."""

import geo
from bits import Kit

from machines.ibmz14 import layout as lay


class Sheet(Kit):
    def __init__(self, arts):
        super().__init__(arts["z14_flat"], {k: (v,) for k, v in arts["z14"].items()})

    def face(self, frame, rear=False):
        x = lay.FRAMES[frame]
        return self.at(x + lay.W, lay.Y1, 0, 180) if rear else self.at(x, lay.Y0, 0)

    def bit(self, name, size, box):
        """UV rectangle of part of a picture: box in its millimetres from the lower left corner."""
        u0, v0, u1, v1 = self.rects[name][0]
        w, h = size
        a, b, c, d = box
        return (u0 + (u1 - u0) * a / w, v0 + (v1 - v0) * b / h, u0 + (u1 - u0) * c / w, v0 + (v1 - v0) * d / h)

    def front(self, x0, x1, z0, z1, y, rect):
        self.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], rect)

    def picture(self, name, size, x, z, y, out=(), hole=None):
        """A whole picture at depth y, parts of it standing `out` mm in front: boxes (x0, z0, x1, z1, out). It may have one hole."""
        w, h = size
        a, b, c, d = hole or (w, 0, w, h)
        for p, q, r, t in ((0, 0, a, h), (c, 0, w, h), (a, 0, c, b), (a, d, c, h)):
            if r > p and t > q:
                self.front(x + p, x + r, z + q, z + t, y, self.bit(name, size, (p, q, r, t)))
        for a, b, c, d, e in out:
            r = self.bit(name, size, (a, b, c, d))
            self.proud(x + a, x + c, z + b, z + d, y - e, y, r)

    def proud(self, x0, x1, z0, z1, y0, y1, r):
        """Box whose front carries the picture `r`; its sides take the colour of the edges."""
        self.front(x0, x1, z0, z1, y0, r)
        u0, v0, u1, v1 = r
        e, f = (u1 - u0) * 0.03, (v1 - v0) * 0.03
        for pts, q in (
            ([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], (u0, v0, u0 + e, v1)), ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (u1 - e, v0, u1, v1)),
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (u0, v1 - f, u1, v1)), ([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], (u0, v0, u1, v0 + f)),
        ):  # fmt: skip
            self.quad(pts, q)

    def block(self, x0, x1, y0, y1, z0, z1, col):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)

    def cord(self, pts, r, col="zx_cord", n=6, per=5):
        """Round cord through the points (Catmull-Rom)."""
        p = [geo.Vector(q) for q in pts]
        p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
        path = []
        for i in range(1, len(p) - 2):
            a, b, c, d = p[i - 1 : i + 3]
            for s in range(per):
                t = s / per
                path.append(
                    0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
                )
        self.wire([*path, p[-2]], r, col, n)

    def rod(self, x, y, z, r, a, b, col, axis="y", n=12):
        """Round bar along an axis from a to b; the coordinate of that axis is ignored."""
        old = self.m
        self.m = old @ geo.Matrix.Translation({"y": (x, 0, z), "x": (0, y, z), "z": (x, y, 0)}[axis])
        self.tube([(r, a), (r, b)], col, axis, n)
        self.m = old

    def handle(self, x, z0, z1, y, reach=32, r=3.4, col="zx_bright"):
        """Bent wire handle standing on end."""
        self.wire(
            [
                (x, y, z0),
                (x, y - reach * 0.85, z0),
                (x, y - reach, z0 + 6),
                (x, y - reach, z1 - 6),
                (x, y - reach * 0.85, z1),
                (x, y, z1),
            ],
            r,
            col,
            6,
        )


def wall(name, frame, polys, mat, rear=False, trim=None):
    """Flat polygons in one mesh: (points (x, depth OUT of the frame, z), direction it looks in the same frame)."""
    bm = geo.bmesh.new()
    for pts, look, *slot in polys:
        f = bm.faces.new([bm.verts.new(world(frame, *p, rear)) for p in pts])
        f.normal_update()
        d = geo.Vector(world(frame, *look, rear)) - geo.Vector(world(frame, 0, 0, 0, rear))
        if f.normal.dot(d) < 0:
            f.normal_flip()
        f.material_index = slot[0] if slot else 0
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    for m in (mat, *(trim or ())):
        me.materials.append(m)
    return ob


def world(frame, x, out, z, rear=False):
    """Frame coordinates with the depth counted outwards, to the machine's own."""
    x0 = lay.FRAMES[frame]
    return (x0 + lay.W - x, lay.Y1 + out, z) if rear else (x0 + x, lay.Y0 - out, z)


def slab(name, frame, x0, x1, d0, d1, z0, z1, mat, r=0.0, rear=False, seg=1):
    """Box; d is the depth into the frame."""
    a, b = world(frame, x0, -d0, 0, rear), world(frame, x1, -d1, 0, rear)
    return geo.box(
        name, (abs(b[0] - a[0]), abs(b[1] - a[1]), z1 - z0), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0), mat, r, seg
    )
