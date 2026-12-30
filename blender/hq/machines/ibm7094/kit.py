"""Mesh helpers shared by the console, the frames and the tape units of the IBM 7094 set."""

import math

import bits
import commodore as cbm
import geo
import pipeline as pl

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

LIT = "#ffb75a"  # incandescent bulb behind a clear or cream lens


def print_material(a, name):
    return pl.material(f"{name}_print", "#ffffff", 0.5, tex=f"{a}/{name}_print.png", shine=f"{a}/{name}_shine.png")


def flats(flat):
    """A stand-in material for every plain colour: swatch() turns them into patches of the print sheet."""
    return {n: pl.material(n, c, r) for n, (c, r, _) in flat.items()}


def swatch(obs, arts, m):
    cbm.swatch(obs, arts["flat"], m["print"])
    return obs


class K(bits.Kit):
    """bits.Kit on the machine's own print sheet, with frames that stand on a sloping face."""

    def __init__(self, arts, mat):
        super().__init__(arts["flat"], arts["rects"])
        self.mat = mat

    def on(self, org, right=(1, 0, 0), up=(0, 0, 1)):
        """Local x along `right`, y along `up`, z out of the face, from the point `org`."""
        r, u = Vector(right).normalized(), Vector(up).normalized()
        n = r.cross(u)
        self.m = Matrix(((r.x, u.x, n.x, org[0]), (r.y, u.y, n.y, org[1]), (r.z, u.z, n.z, org[2]), (0, 0, 0, 1)))
        return self

    def grow(self, f):
        self.m = self.m @ Matrix.Diagonal((f, f, 1, 1))
        return self

    def put(self, m):
        self.m = m
        return self

    def slab(self, x0, x1, y0, y1, z0, z1, col, c=0.0, floor=True):
        """Block between two corners; `c` chamfers the upper edges."""
        self.box(x1 - x0, y1 - y0, z1 - z0 - c, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=floor)
        if c:
            self.f.pop(-2 if floor else -1)
            self.t.pop(-2 if floor else -1)
            self.box(x1 - x0, y1 - y0, c, col, (x0 + x1) / 2, (y0 + y1) / 2, z1 - c, taper=c)

    def ex(self, prof, x0, x1, col):
        """Profile (y, z) extruded along x, counter-clockwise as seen from +x."""
        n = len(prof)
        a = self._add([(x0, *p) for p in prof])
        b = self._add([(x1, *p) for p in prof])
        for i in range(n):
            j = (i + 1) % n
            self.poly([a + i, b + i, b + j, a + j][::-1], col)
        self.poly([a + i for i in reversed(range(n))], col)
        self.poly([b + i for i in range(n)], col)

    def lens(self, x, y, r=4.2, h=3.2, col="lens", n=8, z=0.0):
        self.tube([(r, z), (r, z + h * 0.6), (r * 0.62, z + h)], col, "z", n)

    def out(self, name, angle=40):
        return self.make(name, self.mat, angle)


def one(arts, mat, name, draw, at=None, angle=40):
    """An object of its own, drawn by draw(kit) from the frame matrix `at`."""
    k = K(arts, mat)
    if at is not None:
        k.put(at)
    draw(k)
    return k.out(name, angle)


def mark(ob, name):
    ob["control"] = name
    return ob


def middle(obs):
    co = [v.co for o in obs for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def gather(groups, about):
    """The kit's "controls" from the marked objects of {group: objects}: about(name) tells the rest."""
    found = {}
    for g, obs in groups.items():
        for o in obs:
            if n := o.pop("control", None):
                found.setdefault(n, (g, []))[1].append(o)
    out = {}
    for n, (g, obs) in found.items():
        d = dict(about(n))
        out[n] = {"of": g, "parts": obs, "at": d.pop("at", None) or middle(obs), **d}
    return out


def dull(prefix):
    """The metal of a printed sheet would bake black in the far version: its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith(prefix):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0


def bag(k, name):
    return [k.out(name)]


def box(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def cos(d):
    return math.cos(math.radians(d))


def sin(d):
    return math.sin(math.radians(d))
