"""Measures and small shapes shared by the files of the Symbolics XL1200 cabinet. Millimetres; origin on the floor under the middle of the
cabinet, front -Y, +X to the right as seen from the front.

The outline is SCALED: two cameras were solved, one for a photo of the front and right side, one for the only photo of the rear, both against
an owner's 64 x 24 x 81 cm. Places on the front and the rear were read off the same photos after squaring them up. xl1200.sources.md has them all.
"""

import math

import geo

HALF, H = 118.0, 640.0
FRONT, BACK = -407.0, 408.0
BEVEL, CROWN = 12.0, 14.0  # chamfers of the front cover: at its sides, at its top
SEAM = FRONT + BEVEL + 2.0  # joint between the front cover and the sheets behind it
FOOT, LIP, DECK = 190.0, 9.0, 45.0  # half width of the plinth, height of its outer edge and of its deck
BAND = 588.0  # joint under the louvres
PITCH = 9.525  # of all louvres, 3/8 inch
# front: the panel to the right of the ridge lies deeper than the rest
RIDGE, POST, SUNK = -5.5, 81.0, 4.0
MID = FRONT + SUNK
OPENING = (RIDGE, 80.4, 432.0, 583.0)
SWITCHES = (14.0, 62.0, 594.0, 620.0)
DRIVE = MID + 11.0  # face of the tape unit
# rear
WELL = (-103.0, 103.0, 134.0, 562.0)
CARDS = BACK - 78.0  # outer face of the card panels
SLOT0, SLOT = 90.0, 20.32
BOARD_Z = 163.0  # lower edge of the boards
PANEL = (BOARD_Z - 14.5, BOARD_Z + 384.5)  # 9U panel, 399 mm


def slot(i):
    """Middle of slot i + 1: slot one is at the left as seen from behind."""
    return SLOT0 - SLOT * i


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def disc(r, n=16, x=0.0, z=0.0):
    return [(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)]


def turned(name, x, z, stations, mat, n=16, cap0=True, cap1=False):
    """Round part along y: (radius, y) from one end to the other."""
    return geo.loft(name, [geo.xz(disc(r, n, x, z), y) for r, y in stations], mat, cap0, cap1)


class Quads:
    """Sheet metal face by face, each face drawn anticlockwise as seen from outside."""

    def __init__(self):
        self.v, self.f = [], []

    def add(self, *pts):
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(n, n + len(pts))))
        return self

    def make(self, name, mat):
        me = geo.bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.materials.append(mat)
        ob = geo.bpy.data.objects.new(name, me)
        geo.bpy.context.collection.objects.link(ob)
        bm = geo.bmesh.new()
        bm.from_mesh(me)
        geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
        bm.to_mesh(me)
        bm.free()
        geo.shade(ob)
        return ob


def grate(name, at, u, v, outline, slots, wide, span, t, mat, back=True):
    """Sheet with a row of upright slots. `at` is the origin of its outer face, `u` and `v` run along and up it, u x v looks out.
    outline = four corners (u, v) anticlockwise with the lower and the upper side along u; slots = middles; span = (v0, v1) of the slots."""
    at, u, v = geo.Vector(at), geo.Vector(u).normalized(), geo.Vector(v).normalized()
    n = u.cross(v)
    q = Quads()

    def p(a, b, deep=0.0):
        return at + u * a + v * b - n * deep

    (a0, b0), (a1, _), (c1, d1), (c0, _d) = outline
    s0, s1 = span

    def side(b, left):
        """End of the sheet at height b."""
        k = (b - b0) / (d1 - b0)
        return a0 + (c0 - a0) * k if left else a1 + (c1 - a1) * k

    for deep, turn in ((0.0, 1), (t, -1)) if back else ((0.0, 1),):

        def quad(*pts):
            r = [p(a, b, deep) for a, b in pts]
            q.add(*r[::turn])

        quad((a0, b0), (a1, b0), (side(s0, 0), s0), (side(s0, 1), s0))
        quad((side(s1, 1), s1), (side(s1, 0), s1), (c1, d1), (c0, d1))
        edges = [None, *[e for m in slots for e in (m - wide / 2, m + wide / 2)], None]
        for i in range(0, len(edges), 2):
            lo, hi = edges[i], edges[i + 1]
            quad((side(s0, 1) if lo is None else lo, s0), (side(s0, 0) if hi is None else hi, s0),
                 (side(s1, 0) if hi is None else hi, s1), (side(s1, 1) if lo is None else lo, s1))  # fmt: skip
    for m in slots:
        a, b = m - wide / 2, m + wide / 2
        ring = [(a, s0), (b, s0), (b, s1), (a, s1)]
        for i in range(4):
            c, d = ring[i], ring[(i + 1) % 4]
            q.add(p(*d), p(*c), p(*c, t), p(*d, t))
    if back:
        ring = [(a0, b0), (a1, b0), (c1, d1), (c0, d1)]
        for i in range(4):
            c, d = ring[i], ring[(i + 1) % 4]
            q.add(p(*c), p(*c, t), p(*d, t), p(*d))
    return q.make(name, mat)


def row(first, last, pitch=PITCH):
    n = round((last - first) / pitch)
    return [first + (last - first) * i / n for i in range(n + 1)]
