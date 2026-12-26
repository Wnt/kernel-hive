"""Circuit boards inside the IBM 5160: system board and four adapters, from the places in ibm5160_layout.py.
Sources: ibm5160.sources.md, "Inside".
"""


import bits
import geo

from machines import ibm5160_layout as lay
from machines import ibm5160_rear as rear

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

BX, BY, BZ = -216.5, 396.0, 15.6  # system board: left and rear edge, component side
FINGER = 374.5  # y of the rearmost contact in a slot
TIP = 20.0  # z of the lower edge of a card's contacts
SLOTS = {"async": 0, "fdc": 2, "xebec": 3, "cga": 6}

# columns: where the frame's own x, y, z point in the machine
FLAT = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # system board: a runs to the front, h to the right
CARD = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # adapter: a to the rear, h up, parts to the right
TOP = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # diskette drive: a to the rear, h to the left


class Kit(bits.Kit):
    """bits.Kit in a frame of its own: at() counts from the lower left corner of a board."""

    def __init__(self, arts, origin=(0, 0, 0), axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        super().__init__(arts["xt"]["patch"], arts["xt"]["rects"])
        self.frame = Matrix([[*r, o] for r, o in zip(axes, origin, strict=True)] + [[0, 0, 0, 1]])
        self.m = self.frame.copy()

    def at(self, x=0, y=0, z=0, rz=0.0, ry=0.0, rx=0.0):
        super().at(x, y, z, rz, ry, rx)
        self.m = self.frame @ self.m
        return self

    def ribbon(self, pts, w, side, n=5):
        """Flat cable through points, w wide along `side`, painted on both faces, which look away from each other."""
        path = smooth(pts, n)
        half = geo.Vector(side).normalized() * (w / 2)
        u0, v0, u1, v1 = self.rects["ribbon"][0]
        u = (u0 + u1) / 2
        for lift in (0.0, 0.7):
            rows = []
            for i, p in enumerate(path):
                d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                out = d.cross(half).normalized() * lift
                rows.append(self._add([p - half + out, p + half + out]))
            for a, b in zip(rows, rows[1:], strict=False):
                q = [a, a + 1, b + 1, b]
                uv = [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q[::-1] if lift else q, uv[::-1] if lift else uv)

    def lead(self, pts, r, col, n=5, per=5):
        self.wire(smooth(pts, per), r, col, n)

    def poly_bar(self, a, b, w, t, col):
        """Flat bar from a to b (middle of its lower side), w wide and t high."""
        a, b = geo.Vector(a), geo.Vector(b)
        s = (b - a).cross(geo.Vector((0, 0, 1))).normalized() * (w / 2)
        up = geo.Vector((0, 0, t))
        n = self._add([a - s, a + s, b + s, b - s, a - s + up, a + s + up, b + s + up, b - s + up])
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            self.poly([n + i for i in f], col)


def smooth(pts, n):
    p = [geo.Vector(q) for q in pts]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for j in range(n):
            t = j / n
            out.append(
                b * 1.0
                + (c - a) * (0.5 * t)
                + (a * 2 - b * 5 + c * 4 - d) * (0.5 * t * t)
                + (b * 3 - a - c * 3 + d) * (0.5 * t**3)
            )
    return [*out, p[-1]]


# --- boards ---------------------------------------------------------------------------------


def sheet(k, b, outline=None):
    """The board itself, 1.6 mm thick, printed on both sides; upper face at z = 0."""
    pts = outline or [(0, 0), (b.w, 0), (b.w, b.h), (0, b.h)]
    edge = {"tandon": "pcby", "main": "pcbd"}.get(b.name, "pcbg")
    for z, name in ((0.0, b.name), (-1.6, b.name + "_b")):
        k.at()
        n = k._add([(x, y, z) for x, y in pts])
        idx = list(range(n, n + len(pts)))
        if name in k.rects:
            u0, v0, u1, v1 = k.rects[name][0]
            uv = [((u0 + (u1 - u0) * (x / b.w if z == 0 else 1 - x / b.w)), v0 + (v1 - v0) * y / b.h) for x, y in pts]
        else:
            uv = edge
        if z == 0:
            k.poly(idx, uv)
        else:
            k.poly(idx[::-1], uv[::-1] if isinstance(uv, list) else uv)
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def card_outline(b, length):
    """Contacts, the notch behind them and the skirt that hangs beside the slot."""
    a1, n, low = b.edge
    a0 = a1 - n * 2.54
    pts = [(0, low)]
    if a0 > 4:
        pts += [(a0 - 2.5, low), (a0 - 2.5, 9.5), (a0, 9.5)]
    pts += [(a0, 0.6), (a0 + 0.6, 0), (a1 - 0.6, 0), (a1, 0.6), (a1, 9.5), (length, 9.5), (length, b.h), (0, b.h)]
    return pts


def chips(k, b, keep=lambda d: True):
    for d in b.dips:
        a, h, n, wide, turn, label, kind, socket = d
        if not keep(d):
            continue
        k.at(a, h, 0, turn)
        if kind == "empty":
            w, ln = wide + 2.2, n * 1.27 + 0.4
            k.box(w, ln, 4.2, "socket")
            k.label(f"empty{n}", w, ln, z=4.22)
        elif kind == "switch":
            k.box(9.4, 22, 6.6, "blue2", z=0.4)
            k.label("switches", 9.4, 22, z=7.02)
        else:
            k.dip(n, wide, f"ic:{label}:{n}:{kind}", socket)


def small(k, b):
    for kind, a, h, turn, kw in b.bits:
        k.at(a, h, 0, turn)
        if kind in ("tant", "tantblue", "tantbig"):
            big = kind == "tantbig"
            r, th = (4.6, 2.2) if big else (2.7, 1.4)
            for s in (-1, 1):
                k.wire([(s * 2.5, 0, -0.2), (s * 1.3, 0, 2.4)], 0.3)
            z = r + (1.6 if big else 1.2)
            keep = k.m
            k.m = keep @ Matrix.Translation((0, 0, z))
            k.tube([(r * 0.55, -th), (r, -th * 0.4), (r, th * 0.4), (r * 0.55, th)], kind, "y", 8)
            k.m = keep
        elif kind == "resistor":
            k.axial(6.4, 1.2, 12.7, kw.get("col", "resistor"), n=6)
        elif kind == "brownr":
            k.axial(14, 2.9, 20, "worange", n=8)
        elif kind == "redcap":
            k.axial(10, 2.6, 15, "redcap", n=8)
        elif kind == "yellowcap":
            k.box(13, 5, 9, "yellowcap", z=0.4)
        elif kind == "disc":
            k.disc(4.2, 0, 1.8)
        elif kind == "crystal":
            k.box(12.6, 5.0, 11.0, "crystal", z=0.4, taper=0.5)
        elif kind == "osc":
            k.box(13.2, 20.8, 6.6, "crystal", z=0.6, taper=0.6)
        elif kind == "trimmer":
            k.tube([(4.6, 0.3), (4.6, 3.2), (3.6, 3.3, "darkgreen"), (3.6, 4.0)], "wgreen", "z", 12)
        elif kind == "pot":
            k.box(9.6, 7.0, 9.6, "blue2", z=0.3)
            k.at(a, h + 0.5, 9.9).tube([(1.4, 0), (1.4, 0.8)], "wred", "z", 8)
        elif kind == "to220":
            k.box(10, 15, 1.2, "plate", z=1)
            k.box(10, 9, 3.4, "transistor", y=-3, z=2.2)
        elif kind == "can":
            k.axial(12, kw["r"], 18, "capgrey", n=12)
        elif kind == "transistor":
            k.box(4.6, 3.6, 4.8, "transistor", z=1.6, taper=0.2)
        elif kind == "jumper":
            k.box(2.5, 5.4, 6, "blue2", z=2.4)
        elif kind == "header":
            n = kw["n"]
            if n == 4:
                k.box(10.2, 2.5, 2.5, "socket")
                for i in range(4):
                    k.box(0.64, 0.64, 7.5, "gold", x=-3.8 + 2.54 * i)
                continue
            k.box(n * 1.27, 5.0, 2.5, "socket")
            for i in range(n // 2):
                for y in (-1.27, 1.27):
                    k.box(0.64, 0.64, 8.4, "gold", x=(i - (n // 2 - 1) / 2) * 2.54, y=y)


def isa(k):
    for i in range(8):
        k.at(lay.ISA_A, lay.ISA_H - lay.ISA_PITCH * i, 0)
        k.box(85, 8.6, 11.2, "socket", z=0.2)
        k.label("isa", 85, 8.6, z=11.42)
        k.box(2.0, 7.0, 0.8, "socket", x=-41.4, z=11.2)


def system_board(m, arts, name, keep, base=False):
    b = lay.system_board()
    k = Kit(arts, (BX, BY, BZ), FLAT)
    if base:
        sheet(k, b)
        small(k, b)
        isa(k)
        a, h = lay.POWER
        k.at(a, h + 0.5, 0)
        k.box(47.6, 6.2, 8.6, "nylon", z=0.2)
        for i in range(12):
            k.box(1.1, 1.1, 11.6, "pin", x=(i - 5.5) * 3.96, y=-0.6, z=1)
        k.box(47.6, 1.2, 13.4, "nylon", y=2.6)
        a, h = 9.0, rear.X(274) - BX  # keyboard socket: a block behind the ring in the rear panel
        k.at(a, h, 0).box(19.0, 18.4, 21.6, "socket")
        for x, y in ((14, 8), (14, 120), (155, 8), (155, 100), (291, 8), (291, 100)):  # nylon stand-offs
            k.at(x, y, 0).tube([(2.6, -12.0), (2.6, -1.7), (1.4, -1.6), (1.4, 2.2), (0.5, 3.0)], "wblack", "z", 8)
    chips(k, b, keep)
    return k.make(name, m["inside"])


def adapter(m, arts, key, length=None):
    """An adapter in its slot, with its bracket and whatever it shows at the rear."""
    b = {"cga": lay.cga, "xebec": lay.xebec, "fdc": lay.diskette_adapter, "async": lay.async_card}[key]()
    i = SLOTS[key]
    x = rear.slot_x(i) - 6.2
    a1 = b.edge[0]
    k = Kit(arts, (x, FINGER + 1.27 - a1, TIP), CARD)
    end = rear.BACK - 6.5 - (FINGER + 1.27 - a1)
    long = min(length or b.w, end)
    sheet(k, b, card_outline(b, long))
    chips(k, b)
    small(k, b)
    if key == "fdc":  # contacts of the cable at the front end
        k.at(-4.6, 62, -1.6).box(9.4, 45, 1.6, "gold", floor=True)
    z = {"async": 57.9, "fdc": 66.2, "cga": 45.5}.get(key)
    if z:  # body of the connector between board and bracket, its pins bent down to the board
        n, ln = {"async": (25, 46), "fdc": (37, 62), "cga": (9, 24)}[key]
        h = rear.Z(z) - TIP
        k.at(end + 0.6, h, 0.6).box(8.0, ln, 11.0, "conngrey")
        for j in range(n // 2):
            q = h + (j - (n // 2 - 1) / 2) * 2.77
            k.at().wire(
                [(end - 3.2, q, 6.8), (end - 9, q, 6.6), (end - 10.6, q, 5.4), (end - 10.8, q, -0.4)], 0.42, "gold"
            )
        for s in (-1, 1):
            k.at(end - 1, h + s * (ln / 2 + 4), 0).box(14, 7, 5.6, "plate")
    if key == "cga":
        k.at(end - 2, rear.Z(86) - TIP, 0.4).box(13, 9, 9, "socket")
    k.at(end + 1, 101, 0).box(14, 7, 1.2, "plate")
    out = [k.make("bits_" + key, m["inside"]), rear.bracket(m, i), *blank_top(m, i)]
    return out + rear.connectors(m, arts).get(i, [])


def blank_top(m, i):
    """Upper end of a bracket, bent over the ledge of the rear panel, and its screw."""
    x, z = rear.slot_x(i), rear.Z(118)
    return [geo.box("tab", (18.4, 9.6, 0.9), (x, rear.BACK + 2.6, z - 0.9), m["bracket"], 0),
            geo.cylinder("tabscrew", 3.1, z, z + 3.2, "z", m["steel"], (x + 2.6, rear.BACK + 3.0), 6, 0.4)]  # fmt: skip
