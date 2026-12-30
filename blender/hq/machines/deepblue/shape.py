"""Shapes shared by the parts of Deep Blue. A `Sheet` gathers what carries printed matter or a plain colour into one mesh; it is aimed
at a frame, seen from the front or from behind, and takes x from the middle to the right, the depth inwards and z from the floor."""

import geo
from bits import Kit

from machines.deepblue import layout as lay


class Sheet(Kit):
    def __init__(self, arts):
        super().__init__(arts["db_flat"], {k: (v,) for k, v in ((k, v[0]) for k, v in arts["db"].items())})

    def face(self, frame, rear=False):
        x = lay.FRAMES[frame]
        return self.at(x, lay.Y1, 0, 180) if rear else self.at(x, lay.Y0, 0)

    def bit(self, name, box):
        """UV rectangle of part of a picture, box in shares of its size from the lower left corner."""
        u0, v0, u1, v1 = self.rects[name][0]
        a, b, c, d = box
        return (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, u0 + (u1 - u0) * c, v0 + (v1 - v0) * d)

    def front(self, x0, x1, z0, z1, y, rect):
        self.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], rect)

    def block(self, x0, x1, y0, y1, z0, z1, col):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)

    def sides(self, x0, x1, y0, y1, z0, z1, col):
        """A box without its front, which a picture covers."""
        n = self._add([(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
        for i in range(4):
            j = (i + 1) % 4
            self.poly([n + j, n + i, n + 4 + i, n + 4 + j], col)
        self.poly([n + 5, n + 4, n + 7, n + 6], col)

    def slab(self, x0, x1, y0, y1, z0, z1, rect, col):
        self.front(x0, x1, z0, z1, y0, rect)
        self.sides(x0, x1, y0, y1, z0, z1, col)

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

    def handle(self, x, z0, z1, y, reach=34, r=4.6, col="bright"):
        """Bent bar handle standing on end."""
        self.wire(
            [
                (x, y, z0),
                (x, y - reach * 0.8, z0),
                (x, y - reach, z0 + 6),
                (x, y - reach, z1 - 6),
                (x, y - reach * 0.8, z1),
                (x, y, z1),
            ],
            r,
            col,
            8,
        )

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
        """Flat polygon that looks along `look`; col as in Kit.poly."""
        n = (pts[1] - pts[0]).cross(pts[2] - pts[1])
        back = n.dot(look) < 0
        k = self._add(pts[::-1] if back else pts)
        self.poly(list(range(k, k + len(pts))), col if isinstance(col, str) else col[::-1] if back else col)

    def plate(self, x, z, w, h, y, out, name, col, n=36):
        """Oval plate with a picture."""
        import math

        u0, v0, u1, v1 = self.rects[name][0]
        c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.turned([geo.Vector((x + a * w / 2, y - out, z + b * h / 2)) for a, b in c], geo.Vector((0, -1, 0)),
                    [(u0 + (u1 - u0) * (a + 1) / 2, v0 + (v1 - v0) * (b + 1) / 2) for a, b in c])  # fmt: skip
        for i in range(n):
            (a, b), (p, q) = c[i], c[(i + 1) % n]
            e = [(a, b, y), (p, q, y), (p, q, y - out), (a, b, y - out)]
            self.turned(
                [geo.Vector((x + s * w / 2, d, z + t * h / 2)) for s, t, d in e], geo.Vector((a + p, 0, b + q)), col
            )


def wall(name, frame, polys, mats, rear=False, tile=None):
    """Flat polygons in one mesh: (points (x, depth, z), direction it looks, material number). `tile` = (u, v) mm of a perforated sheet:
    its picture runs along the plan of the wall and up it."""
    bm = geo.bmesh.new()
    lay_uv = bm.loops.layers.uv.new("art") if tile else None
    for pts, way, *slot in polys:
        f = bm.faces.new([bm.verts.new(lay.world(frame, *p, rear)) for p in pts])
        f.normal_update()
        d = geo.Vector(lay.world(frame, *way, rear)) - geo.Vector(lay.world(frame, 0, 0, 0, rear))
        if tile:
            a = min(pts, key=lambda p: p[0])
            for lp, p in zip(f.loops, pts):
                run = ((p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2) ** 0.5
                lp[lay_uv].uv = (run / tile[0], p[2] / tile[1])
        if f.normal.dot(d) < 0:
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


def strip(plan, z0, z1, slot=0, out=1):
    """Upright walls along a plan [(x, depth)], looking to the side of `out`."""
    polys = []
    for (a, b), (c, d) in zip(plan, plan[1:]):
        polys.append(([(a, b, z0), (c, d, z0), (c, d, z1), (a, b, z1)], (out * (d - b), -out * (c - a), 0), slot))
    return polys


def slab(name, frame, x0, x1, d0, d1, z0, z1, mat, r=0.0, rear=False, seg=2):
    """Box; d is the depth into the frame."""
    a, b = lay.world(frame, x0, d0, 0, rear), lay.world(frame, x1, d1, 0, rear)
    return geo.box(
        name, (abs(b[0] - a[0]), abs(b[1] - a[1]), z1 - z0), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0), mat, r, seg
    )


def letters(name, loops, x0, x1, z0, h, frame, d, out, mat):
    """Raised letters from their outlines, holes and all."""
    bpy = geo.bpy
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", out / 2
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
        v.co = lay.world(frame, v.co.x, d - out / 2 - v.co.z, v.co.y)
    me.materials.clear()
    me.materials.append(mat)
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, 0.5)
    return ob
