"""Shapes shared by the parts of the RS/6000 S80. A `Sheet` gathers what carries printed matter or a plain colour into one mesh; it is aimed at a
cabinet, seen from the front or the rear: x from its middle to the right, the depth inwards, z from the floor."""

import math

import geo
from bits import Kit

from machines import rs6000s80_layout as lay


class Sheet(Kit):
    def __init__(self, arts):
        super().__init__(arts["s80_flat"], {k: (v[0],) for k, v in arts["s80"].items()})

    def face(self, unit, rear=False):
        x = lay.UNITS[unit]
        return self.at(x, lay.Y0 + lay.DEEP[unit], 0, 180) if rear else self.at(x, lay.Y0, 0)

    def bit(self, name, box):
        """UV rectangle of part of a picture, the box in shares of its size from the lower left corner."""
        u0, v0, u1, v1 = self.rects[name][0]
        a, b, c, d = box
        return (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, u0 + (u1 - u0) * c, v0 + (v1 - v0) * d)

    def front(self, x0, x1, z0, z1, y, rect):
        if isinstance(rect, str) and rect in self.uv:
            n = self._add([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
            return self.poly([n, n + 1, n + 2, n + 3], rect)
        return self.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], rect)

    def block(self, x0, x1, y0, y1, z0, z1, col):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)

    def sides(self, x0, x1, y0, y1, z0, z1, col, back=True):
        """A box without its front, which a picture covers."""
        n = self._add([(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
        for i in range(4):
            j = (i + 1) % 4
            self.poly([n + j, n + i, n + 4 + i, n + 4 + j], col)
        if back:
            self.poly([n + 5, n + 4, n + 7, n + 6], col)

    def slab(self, x0, x1, y0, y1, z0, z1, rect, col, back=True):
        self.front(x0, x1, z0, z1, y0, rect)
        self.sides(x0, x1, y0, y1, z0, z1, col, back)

    def well(self, x0, x1, z0, z1, y0, y1, col, floor=None):
        """The walls of a recess and what lies at its bottom."""
        n = self._add([(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
        for i in range(4):
            j = (i + 1) % 4
            self.poly([n + i, n + j, n + 4 + j, n + 4 + i], col)
        self.front(x0, x1, z0, z1, y1, floor or col)

    def cord(self, pts, r, col="cord", n=6, per=5):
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

    def bolt(self, x, z, y, r=4.0, h=2.5, col="zinc", n=10):
        """Head of a slotted screw on a face that looks forward."""
        old = self.m
        self.m = old @ geo.Matrix.Translation((x, y, z))
        self.tube([(r, 0), (r * 0.94, -h, col)], col, "y", n)
        self.m = old
        self.front(x - r * 0.75, x + r * 0.75, z - r * 0.13, z + r * 0.13, y - h - 0.12, "void")

    def handle(self, x, z0, z1, y, reach=34, r=4.6, col="bright"):
        """Bent bar handle standing on end."""
        self.wire(
            [(x, y, z0), (x, y - reach * 0.8, z0), (x, y - reach, z0 + 6), (x, y - reach, z1 - 6), (x, y - reach * 0.8, z1), (x, y, z1)],
            r, col, 8,
        )  # fmt: skip

    def raised(self, polys, y, out, col):
        """Convex outlines (x, z) standing `out` mm proud of depth y."""
        for p in polys:
            mid = geo.Vector((sum(q[0] for q in p) / len(p), y, sum(q[1] for q in p) / len(p)))
            a = [geo.Vector((x, y - out, z)) for x, z in p]
            b = [geo.Vector((x, y, z)) for x, z in p]
            self.turned(a, geo.Vector((0, -1, 0)), col)
            for i in range(len(p)):
                j = (i + 1) % len(p)
                self.turned([a[i], a[j], b[j], b[i]], (b[i] + b[j]) / 2 - mid, col)

    def turned(self, pts, look, col):
        """Flat polygon that looks along `look`."""
        pts = [geo.Vector(p) for p in pts]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[1])
        back = n.dot(geo.Vector(look)) < 0
        k = self._add(pts[::-1] if back else pts)
        self.poly(list(range(k, k + len(pts))), col if isinstance(col, str) else col[::-1] if back else col)


def plane(x0, x1, z0, z1, d, holes=(), slot=0, way=(0, -1, 0)):
    """An upright wall with rectangular holes (x0, x1, z0, z1), as polygons for `wall`."""
    zs = sorted({z0, z1, *(min(max(h[k], z0), z1) for h in holes for k in (2, 3))})
    out = []
    for a, b in zip(zs, zs[1:]):
        m = (a + b) / 2
        cuts = sorted((max(h[0], x0), min(h[1], x1)) for h in holes if h[2] < m < h[3])
        x = x0
        for p, q in [*cuts, (x1, x1)]:
            if p - x > 0.01:
                out.append(([(x, d, a), (p, d, a), (p, d, b), (x, d, b)], way, slot))
            x = max(x, q)
    return out


def rect(x0, x1, z0, z1, d, slot=0, way=(0, -1, 0)):
    return [([(x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)], way, slot)]


def jambs(x0, x1, z0, z1, d0, d1, slot=0):
    """Walls of a rectangular hole, looking into it."""
    return [([(x0, d0, z0), (x0, d1, z0), (x0, d1, z1), (x0, d0, z1)], (1, 0, 0), slot), ([(x1, d0, z0), (x1, d1, z0), (x1, d1, z1), (x1, d0, z1)], (-1, 0, 0), slot),
            ([(x0, d0, z0), (x1, d0, z0), (x1, d1, z0), (x0, d1, z0)], (0, 0, 1), slot), ([(x0, d0, z1), (x1, d0, z1), (x1, d1, z1), (x0, d1, z1)], (0, 0, -1), slot)]  # fmt: skip


def shell(x0, x1, z0, z1, d0, d1, slot=0, e=4.0, foot=True):
    """Outer skin of a cover: its sides, top and foot with a bevel `e` towards the front, whose plane is d0 (left to `plane`)."""
    out = []
    a, b = d0 + e, d1
    q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    i = [(x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e)]
    ways = [(0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)]
    for k in range(4):
        if k == 0 and not foot:
            continue
        j = (k + 1) % 4
        w = ways[k]
        out.append(([_xd(q[k], a), _xd(q[j], a), _xd(q[j], b), _xd(q[k], b)], w, slot))
        out.append(([_xd(q[k], a), _xd(q[j], a), _xd(i[j], d0), _xd(i[k], d0)], (w[0], -1, w[2]), slot))
    return out


def _xd(p, d):
    return (p[0], d, p[1])


def wall(name, unit, polys, mats, rear=False, tile=None):
    """Flat polygons in one mesh: (points (x, depth, z), direction it looks, material number). `tile` = (u, v) mm of a perforated sheet."""
    bm = geo.bmesh.new()
    uv = bm.loops.layers.uv.new("art") if tile else None
    o = geo.Vector(lay.world(unit, 0, 0, 0, rear))
    for pts, way, *slot in polys:
        f = bm.faces.new([bm.verts.new(lay.world(unit, *p, rear)) for p in pts])
        f.normal_update()
        if tile:
            for lp, p in zip(f.loops, pts):
                lp[uv].uv = (p[0] / tile[0], p[2] / tile[1])
        if f.normal.dot(geo.Vector(lay.world(unit, *way, rear)) - o) < 0:
            f.normal_flip()
        f.material_index = slot[0] if slot else 0
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    return ob


def slab(name, unit, x0, x1, d0, d1, z0, z1, mat, r=0.0, rear=False, seg=2):
    a, b = lay.world(unit, x0, d0, 0, rear), lay.world(unit, x1, d1, 0, rear)
    return geo.box(
        name, (abs(b[0] - a[0]), abs(b[1] - a[1]), z1 - z0), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0), mat, r, seg
    )


def disc(r, n=12):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def letters(name, loops, x0, x1, z0, h, unit, d, mat):
    """Printed letters from their outlines, holes and all, just clear of a front at depth d."""
    bpy = geo.bpy
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "FRONT"
    lo, hi = min(p[0] for q in loops for p in q), max(p[0] for q in loops for p in q)
    for q in loops:
        sp = cu.splines.new("POLY")
        sp.points.add(len(q) - 1)
        for p, (x, z) in zip(sp.points, q):
            p.co = (x0 + (x - lo) / (hi - lo) * (x1 - x0), z0 + z * h, 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    for v in me.vertices:
        v.co = lay.world(unit, v.co.x, d - 0.4, v.co.y)
    for p in me.polygons:
        if p.normal.y > 0:
            p.flip()
    me.materials.clear()
    me.materials.append(mat)
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob
