"""The lamps of the ThinkPad X200 (docs/lab/HQ-LIVE-PARTS.md): the ten symbols over the hinge, three of which show again in the window
of the lid, the ThinkLight and the two lamps of the network socket. Nothing opens: the lid stands open, since the picture is in it.
Sources: x200.sources.md, "Lamps".

A symbol is a lamp of its own shape, so x200_marks.py draws it twice: into the picture of the unlit row, and here as flat strokes.
"""

import math

try:
    import geo
except ImportError:  # the art stage needs only the places
    geo = None

from machines import x200_marks as mk
from machines.h500_live import controls, tag

GREEN = "#18ff0a"
SIZE, MIDDLE, WINDOW = 2.75, 136, (12.7, 3.7)


def numeric(s, x, y, q, c):
    mk.padlock(s, x, y, 2.6, c, "1")


def capital(s, x, y, q, c):
    mk.padlock(s, x, y, 2.6, c, "A")


# lamp, millimetres from the left edge of the picture, symbol; the radio, the battery and the mains are on as long as the machine is
BAR = (
    ("wireless_power", 113, mk.antenna),
    ("bluetooth", 118.2, mk.bluetooth),
    ("wwan", 123.4, mk.mast),
    ("num", 130.6, numeric),
    ("caps", 135.4, capital),
    ("hd", 140.2, mk.disk),
    ("power", 145.2, mk.power),
    ("battery_power", 149.8, mk.battery),
    ("mains", 154.6, mk.mains),
    ("sleep", 159.4, mk.moon),
)
LID = (("battery_power", 9.6, mk.battery), ("mains", 15.4, mk.mains), ("sleep", 21.0, mk.moon))
LAMPS = {f"lamp_{n}": GREEN for n, _, _ in BAR} | {
    "lamp_think": "#f4f7ff",
    "lamp_lan_link": "#35e04a",
    "lamp_lan_active": "#ffb41e",
}


class Strokes:
    """Takes the drawing calls of a Sheet and keeps them as polygons, y downwards as there."""

    def __init__(self):
        self.shapes = []

    def poly(self, pts, ink=None):
        self.shapes.append(list(pts))

    def line(self, pts, t, ink=None, closed=False):
        """A band `t` wide along `pts`, mitred at the bends."""
        n = len(pts)
        closed = closed or (n > 2 and math.dist(pts[0], pts[-1]) < 1e-6)
        if closed and math.dist(pts[0], pts[-1]) < 1e-6:
            pts, n = pts[:-1], n - 1

        def across(i, j):
            (ax, ay), (bx, by) = pts[i % n], pts[j % n]
            d = math.dist((ax, ay), (bx, by))
            return (ay - by) / d, (bx - ax) / d

        sides = []
        for i, (x, y) in enumerate(pts):
            a = across(i - 1, i) if closed or i else across(0, 1)
            b = across(i, i + 1) if closed or i < n - 1 else a
            u, v = a[0] + b[0], a[1] + b[1]
            k = t / max(1 + a[0] * b[0] + a[1] * b[1], 0.35) / 2
            sides.append(((x + u * k, y + v * k), (x - u * k, y - v * k)))
        for i in range(n if closed else n - 1):
            (a, b), (c, d) = sides[i], sides[(i + 1) % n]
            self.poly([a, c, d, b])

    def rect(self, x0, y0, x1, y1, ink=None, t=0.0, line=None, r=0.0):
        if not t:
            return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        x0, y0, x1, y1, r = x0 + t / 2, y0 + t / 2, x1 - t / 2, y1 - t / 2, max(r - t / 2, 0)
        if r < 0.15:
            return self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], t, closed=True)
        at = ((x1 - r, y1 - r), (x0 + r, y1 - r), (x0 + r, y0 + r), (x1 - r, y0 + r))
        turn = [math.radians(45 * i) for i in range(3)]
        pts = [
            (x + r * math.cos(a + q * math.pi / 2), y + r * math.sin(a + q * math.pi / 2))
            for q, (x, y) in enumerate(at)
            for a in turn
        ]
        return self.line(pts, t, closed=True)

    def oval(self, x, y, rx, ry=None, ink=None, t=0.0, line=None):
        rx, ry, n = rx - t / 2, (ry or rx) - t / 2, 14
        a = [2 * math.pi * i / n for i in range(n)]
        self.line([(x + rx * math.cos(q), y + ry * math.sin(q)) for q in a], t, closed=True)

    def arc(self, x, y, r, a, b, t, ink=None):
        n = max(3, round((b - a) / 30))
        q = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
        self.line([(x + (r - t / 2) * math.cos(p), y + (r - t / 2) * math.sin(p)) for p in q], t)

    def text(self, x, y, size, s, spec=None, ink=None, anchor="ms"):
        """The two characters of the padlocks, standing on y."""
        h, t = 0.72 * size, 0.2 * size
        if s == "1":
            self.line([(x + 0.04 * size, y), (x + 0.04 * size, y - h)], t)
            self.line([(x - 0.2 * size, y - 0.72 * h), (x + 0.04 * size, y - 0.88 * h)], 0.7 * t)
        else:
            w = 0.29 * size
            self.line([(x - w, y), (x, y - 0.9 * h), (x + w, y)], 0.8 * t)
            self.line([(x - 0.6 * w, y - 0.26 * h), (x + 0.6 * w, y - 0.26 * h)], 0.6 * t)


def symbols(place, mat, normal, lid=False):
    """One flat object per symbol; place(x, y) turns millimetres of the drawing into a point."""
    out = []
    for name, x, draw in LID if lid else BAR:
        s = Strokes()
        draw(s, x, WINDOW[1] if lid else 0, 3.0 if lid else SIZE, None)
        bm = geo.bmesh.new()
        for pts in s.shapes:
            f = bm.faces.new([bm.verts.new(place(*p)) for p in pts])
            f.normal_update()
            if f.normal.dot(geo.Vector(normal)) < 0:
                f.normal_flip()
        geo.bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = geo.bpy.data.meshes.new("symbol")
        bm.to_mesh(me)
        bm.free()
        ob = geo.bpy.data.objects.new("lidsymbol" if lid else "symbol", me)
        geo.bpy.context.collection.objects.link(ob)
        me.materials.append(mat)
        out += tag(f"lamp_{name}", ob)
    return out


__all__ = ["BAR", "LAMPS", "LID", "MIDDLE", "SIZE", "WINDOW", "controls", "symbols", "tag"]
