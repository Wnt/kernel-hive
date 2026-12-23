"""Circuit boards inside the IBM PS/2 Model 77: planar, riser and XGA-2 display adapter, with what is plugged into
them. Places from ps2m77_layout.py, pictures from ps2m77_inart.py. Sources: ps2m77.sources.md, "Inside".
"""

import math

import geo

from machines import ibm5160_boards as xt
from machines import ps2m77_layout as lay
from machines import ps2m77_rear as rear
from machines.ps2m77_inart import key

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

DY = -140.0  # the unit stands this far forward on the desk: everything here is counted in the unit's own frame
WORLD = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
CARD = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # adapter: a to the front, h to the right, parts up
UPRIGHT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # riser: a to the front, h up, slots to the left

BX, BY = -206.7, 168.7  # front left corner of the planar
BZ = rear.Z(rear.PORT_V) - 6.6  # its component side
RX, RY, RZ = -98.9, 353.0, 47.8  # riser: component side, rear edge, lower edge
XX, XY, XZ = -193.0, 365.0, rear.Z(rear.SLOTS[0]) - 1.2  # display adapter: outer edge, rear edge, component side


class Kit(xt.Kit):
    """The 5160's kit on this machine's atlas; places are millimetres of the unit's frame."""

    def __init__(self, arts, origin=(0, 0, 0), axes=WORLD):
        x, y, z = origin
        super().__init__({"xt": arts["ps2in"]}, (x, y + DY, z), axes)

    def flat(self, name, pts, w, side, n=5):
        """Ribbon cable with the picture `name`."""
        keep, self.rects = self.rects, {**self.rects, "ribbon": self.rects[name]}
        self.ribbon(pts, w, side, n)
        self.rects = keep

    def slot(self, y, z, x, ln, w, out=1):
        """Dark slot with round ends in a wall that looks along x, `ln` long in y."""
        r, m = w / 2, ln / 2 - w / 2
        p = [(-m, -r), (m, -r), (m + r, 0), (m, r), (-m, r), (-m - r, 0)]
        n = self._add([(x, y + a, z + b) for a, b in p])
        idx = list(range(n, n + 6))
        self.poly(idx if out > 0 else idx[::-1], "hole")

    def spot(self, r, col, z=0.03, n=12):
        """Flat disc looking up at the present place."""
        i = self._add([(r * math.cos(math.tau * j / n), r * math.sin(math.tau * j / n), z) for j in range(n)])
        self.poly(list(range(i, i + n)), col)


def sheet(k, b, outline=None, edge="pcbmain"):
    pts = outline or [(0, 0), (b.w, 0), (b.w, b.h), (0, b.h)]
    for z, name in ((0.0, b.name), (-1.6, b.name + "_b")):
        k.at()
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        clip = lambda q: min(max(q, 0.0), 1.0)  # noqa: E731
        uv = [
            (u0 + (u1 - u0) * clip(x / b.w if z == 0 else 1 - x / b.w), v0 + (v1 - v0) * clip(y / b.h)) for x, y in pts
        ]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def chip(k, c, rect=None, z=0.0, col=None):
    """Body with a slightly smaller top, and the leads as bent flaps that carry their picture."""
    k.at(c["a"], c["h"], z)
    w, d, g, high = c["w"] / 2, c["d"] / 2, c["lead"], c["high"]
    u0, v0, u1, v1 = k.rects[rect or key(c)][0]
    fw, fd = w + g, d + g

    def uv(x, y):
        return u0 + (u1 - u0) * (x + fw) / (2 * fw), v0 + (v1 - v0) * (y + fd) / (2 * fd)

    col = col or {"tan": "tan", "metal": "alu", "osc": "osc"}.get(c["kind"], "chip")
    t = min(0.35, high * 0.12)
    low, mid = 0.15, high * 0.5
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    n = k._add(
        [(sx * w, sy * d, low) for sx, sy in ring]
        + [(sx * w, sy * d, mid) for sx, sy in ring]
        + [(sx * (w - t), sy * (d - t), high) for sx, sy in ring]
    )
    for r in (0, 4):
        for i in range(4):
            j = (i + 1) % 4
            k.poly([n + r + i, n + r + j, n + r + 4 + j, n + r + 4 + i], col)
    k.poly([n + 8, n + 9, n + 10, n + 11], [uv(sx * (w - t), sy * (d - t)) for sx, sy in ring])
    if col == "chip":
        k.poly([n + 3, n + 2, n + 1, n], col)
    sides = []
    if c["n"][0]:
        sides += [((s, 0), (0, s)) for s in (-1, 1)]
    if c["n"][1]:
        sides += [((0, s), (-s, 0)) for s in (-1, 1)]
    for (ox, oy), (tx, ty) in sides:
        half = d if ox else w
        prof = [(0.0, mid), (g * 0.4, mid * 0.92), (g * 0.62, 0.22), (g, 0.06)]
        rows = []
        for o, zz in prof:
            p = [((w + o) * ox + q * half * tx, (d + o) * oy + q * half * ty) for q in (-1, 1)]
            rows.append((k._add([(*q, zz) for q in p]), [uv(*q) for q in p]))
        for (a, ua), (b, ub) in zip(rows, rows[1:], strict=False):
            k.poly([a, b, b + 1, a + 1], [ua[0], ub[0], ub[1], ua[1]])


def small(k, b):
    for kind, a, h, turn, kw in b.bits:
        k.at(a, h, 0, turn)
        if kind == "smd":
            w, d = kw["w"], kw["d"]
            k.box(w * 0.62, d * 0.96, d * 0.55, kw["c"])
            for s in (-1, 1):
                k.box(w * 0.2, d, d * 0.57, "tin", x=s * w * 0.4)
        elif kind == "disc":
            r = kw["r"]
            k.tube([(r * 0.8, 1.2), (r, 1.7), (r, 3.4), (r * 0.8, 4.0)], "ptc", "z", 18)
            for s in (-1, 1):
                k.wire([(s * 1.6, -r * 0.8, 2.4), (s * 2.0, -r - 1.6, 1.8), (s * 2.0, -r - 2.6, -0.4)], 0.6, "ptc", 5)
        elif kind == "diode":
            k.box(5.0, 2.6, 2.3, "chip", taper=0.2)
            k.box(0.7, 2.62, 2.32, "tin", x=1.4)
            for s in (-1, 1):
                k.box(1.0, 1.6, 0.5, "tin", x=s * 2.9)
        elif kind == "sip":
            k.box(31.0, 2.6, 5.6, "sip", z=0.7, taper=0.3)
            for i in range(12):
                k.box(0.5, 0.3, 1.2, "pin", x=(i - 5.5) * 2.54, z=-0.2)
        elif kind == "crystal":
            k.box(11.2, 3.6, 3.6, "crystal", z=0.2, taper=0.8)
            k.box(1.0, 5.0, 3.0, "plate", z=0.2)
        elif kind == "plug":
            k.tube([(2.9, 0.1), (2.7, 0.9), (1.6, 1.3)], "white", "z", 14)
        elif kind == "jumper":
            k.box(7.6, 2.5, 2.5, "socket")
            k.box(5.0, 2.7, 6.0, "wblack", x=1.2, z=2.6)
        elif kind == "elco":
            k.tube([(2.4, 0.2), (2.5, 0.7), (2.5, 6.6), (2.1, 7.2, "elcotop")], kw.get("c", "elco"), "z", 12)
        elif kind == "elcolay":  # bent over on its two leads
            keep = k.m
            k.m = keep @ Matrix.Translation((-5.5, 0, 2.7))
            k.tube([(2.1, 0, "elcotop"), (2.5, 0.4), (2.5, 11.0), (2.0, 11.4)], "elco", "x", 12)
            k.m = keep
            for s in (-1, 1):
                k.wire([(5.6, s * 0.8, 2.7), (8.0, s * 0.8, 2.4), (8.6, s * 0.8, -0.2)], 0.3)
        elif kind == "can":
            k.box(10.4, 11.0, 3.4, "cansilver", z=0.3, taper=0.9)
            k.at(a, h - 5.2, 0.3).tube([(5.1, 0), (5.1, 2.8), (4.4, 3.5)], "cansilver", "z", 16)


def screws(k, places, z=0.0):
    for x, y, *_ in places:
        k.at(x, y, z).screw(3.4, 0.0, 2.2)


# --- planar ---------------------------------------------------------------------------------


def simm_socket(k, x):
    """72-contact socket, upright module: body, two posts with their sheet clips."""
    a, h = lay.mm(x, sum(lay.SIMM_Y) / 2)
    ln = lay.PY * (lay.SIMM_Y[1] - lay.SIMM_Y[0])
    k.at(a, h, 0)
    k.box(7.6, ln - 14, 7.4, "socket")
    k.at(a, h, 0, 90).label("simmsock", ln - 14, 7.6, z=7.42)
    for s in (-1, 1):
        y = s * (ln / 2 - 4)
        k.at(a, h, 0)
        k.box(12.6, 8.4, 6.0, "socket", y=y)
        for t in (-1, 1):
            k.box(3.6, 6.4, 9.0, "socket", x=t * 3.6, y=y + s * 0.6, z=6.0, taper=0.6)
        k.box(1.0, 4.4, 9.6, "crystal", x=-1.4, y=y - s * 0.8, z=6.0)
        k.box(4.2, 1.0, 3.0, "crystal", x=0.4, y=y - s * 3.4, z=12.4)


def header(k, a, h, n, long, wide, high, turn=0, key_side=-1):
    """Shrouded cream header with two rows of gold pins."""
    k.at(a, h, 0, turn)
    k.box(long, wide, 2.6, "header")
    for s in (-1, 1):
        if s == key_side:
            for t in (-1, 1):
                k.box(long / 2 - 2.4, 1.1, high, "header", x=t * (long / 4 + 1.2), y=s * (wide / 2 - 0.55))
        else:
            k.box(long, 1.1, high, "header", y=s * (wide / 2 - 0.55))
        k.box(1.5, wide - 0.2, high, "header", x=s * (long / 2 - 0.75))
    k.box(long - 3, wide - 2.2, 0.05, "headin", z=2.6)
    for i in range(n // 2):
        for s in (-1.27, 1.27):
            k.box(0.64, 0.64, high - 3.4, "gold", x=(i - (n // 2 - 1) / 2) * 2.54, y=s, z=2.6)


def port_bodies(k, b):
    """What stands on the board behind the connectors of the rear panel."""
    top = b.h + 4.2  # just inside the plate
    for x0, x1 in ((89, 197), (225, 332)):  # shielded round sockets
        a, w = lay.mm((x0 + x1) / 2, 0)[0], (x1 - x0) * lay.PX
        k.at(a, top - 6.8, 0).box(w, 13.6, 13.4, "crystal", z=0.3, taper=0.2)
        k.box(2.2, 9.0, 0.05, "hole", y=-1.0, z=13.71)
        k.box(6.4, 2.4, 0.05, "hole", y=-4.2, z=13.71)
        k.box(w - 1.6, 0.1, 9.0, "chip", y=-6.85, z=0.6)
    for x0, x1, n in ((365, 772, 25), (815, 1048, 9), (1088, 1325, 9)):
        a, w = lay.mm((x0 + x1) / 2, 0)[0], (x1 - x0) * lay.PX
        k.at(a, top - 1.6, 0).box(w, 3.0, 12.6, "socket", z=0.3)
        inner = w - (22 if n == 25 else 11)
        k.box(inner, 12.4, 11.4, "socket", y=-6.4, z=0.3)
        for s in (-1, 1):
            k.at(a + s * (w / 2 - 3.2), top - 7.4, 0).box(6.0, 10.6, 3.2, "socket", z=0.2)
            k.at(a + s * (w / 2 - 3.2), top - 8.6, 3.4).screw(2.6, 0, 1.6)
        k.at(a, top, 0)
        for i in range(n):
            q = (i - (n - 1) / 2) * 1.385
            y = -12.6 - (0 if i % 2 else 1.2)
            k.box(0.7, 0.5, 4.4, "pin", x=q, y=y, z=-0.1)
    a, w = lay.mm((1628 + 2145) / 2, 0)[0], (2145 - 1628) * lay.PX
    k.at(a, top - 3.4, 0).box(w, 6.6, 12.6, "socket", z=0.3)
    k.box(w - 14, 11.0, 7.0, "socket", y=-8.4, z=0.3)
    k.box(w - 22, 1.4, 0.05, "tin", y=-10.4, z=7.32)
    for s in (-1, 1):
        k.box(8.6, 13.0, 8.0, "socket", x=s * (w / 2 - 4.3), y=-9.0, z=0.3)


def planar(arts):
    b = lay.planar()
    k = Kit(arts, (BX, BY, BZ))
    sheet(k, b)
    for c in b.chips:
        chip(k, c)
    small(k, b)
    port_bodies(k, b)
    for x in lay.SIMMS.values():
        simm_socket(k, x)
    x, y0, y1 = lay.MCA
    ln = (y1 - y0) * lay.PY
    a, h = lay.mm(x, (y0 + y1) / 2)
    k.at(a, h, 0).box(8.8, ln, 23.6, "mca")
    k.at(a, h, 0, -90).label("mca13", ln, 8.8, z=23.62)
    header(k, *lay.mm(*lay.SCSI), 50, 71.6, 11.2, 9.0)
    header(k, *lay.mm(*lay.FLOPPY), 40, 63.2, 9.2, 9.0, 0, 1)
    header(k, *lay.mm(*lay.POWER["J19"]), 12, 24.4, 8.8, 9.0, 90, 1)
    a, h = lay.mm(*lay.POWER["P2"])
    k.at(a, h, 0).box(17.2, 6.4, 2.4, "nylon")
    k.box(17.2, 1.0, 8.6, "nylon", y=2.7)
    for i in range(7):
        k.box(0.64, 0.64, 8.0, "pin", x=(i - 3) * 2.2, z=2.0)
    a, h = lay.mm(*lay.POWER["P1"])
    k.at(a, h, 0).box(13.6, 33.4, 3.0, "socket")
    for x in (-6.2, 6.2):
        k.box(1.2, 33.4, 12.0, "socket", x=x, z=2.0)
    for i in range(5):
        k.box(12.4, 1.2, 12.0, "socket", y=(i - 2) * 8.0, z=2.0)
    for i in range(4):
        k.box(7.0, 0.9, 9.0, "pin", y=(i - 1.5) * 8.0, z=3.0)
    a, h = lay.mm(*lay.CPU)
    k.at(a, h, 0).box(44.6, 44.6, 4.2, "socket", z=0.2)
    k.label("pga", 44.6, 44.6, z=4.42)
    a, h = lay.mm(*lay.BIOS)
    k.at(a, h, 0).box(17.4, 20.4, 1.2, "socket", z=0.2)
    for s in (-1, 1):
        k.box(2.6, 20.4, 5.4, "socket", x=s * 7.4, z=0.4)
        k.box(17.4, 2.6, 5.4, "socket", y=s * 8.9, z=0.4)
    screws(k, b.holes[:6])
    # plastic feet under the board
    for a, h, *_ in b.holes[:6]:
        k.at(a, h, -1.6).tube([(3.4, -14.6), (3.0, -0.1)], "zincdark", "z", 8)
    return k


def cpu(arts):
    k = Kit(arts, (BX, BY, BZ))
    a, h = lay.mm(*lay.CPU)
    k.at(a, h, 0).box(44.2, 44.2, 3.0, "ceramic", z=5.0, top="cpu", floor=True)
    for i in range(17):
        for j in range(17):
            if min(i, j, 16 - i, 16 - j) < 3:
                k.box(0.7, 0.7, 3.2, "gold", x=(i - 8) * 2.54, y=(j - 8) * 2.54, z=1.9)
    return k


def heatsink(arts):
    """Gold-coloured heat sink: four fields of pins, the black clip across them."""
    k = Kit(arts, (BX, BY, BZ + 8.05))
    k.at(*lay.mm(*lay.CPU), 0).box(45, 45, 2.6, "goldfoot", floor=True)
    for i in range(10):
        for j in range(10):
            x, y = (3.4 + 4.0 * (i % 5)) * (1 if i > 4 else -1), (3.4 + 4.0 * (j % 5)) * (1 if j > 4 else -1)
            k.box(2.5, 1.9, 9.6, "goldfin", x=x, y=y, z=2.6, taper=0.2)
    k.box(2.6, 47.6, 1.4, "wblack", z=5.0)
    k.box(47.6, 2.6, 1.4, "wblack", z=5.0)
    for s in (-1, 1):
        k.box(5.0, 1.3, 8.6, "wblack", y=s * 23.4, z=-3.0)
    return k


def memory(arts, sock):
    """72-pin module standing in its socket, eight chips on one face."""
    a, h = lay.mm(lay.SIMMS[sock], sum(lay.SIMM_Y) / 2)
    k = Kit(arts, (BX + a, BY + h, BZ + 3.2), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))  # its face to the left
    w, hh = 108.0, 25.4
    k.quad([(-w / 2, 0, 0.6), (w / 2, 0, 0.6), (w / 2, hh, 0.6), (-w / 2, hh, 0.6)], "simm")
    k.quad([(w / 2, 0, -0.6), (-w / 2, 0, -0.6), (-w / 2, hh, -0.6), (w / 2, hh, -0.6)], "simm_b")
    for x0, y0, x1, y1 in ((-54, 0, 54, 0), (54, 0, 54, hh), (54, hh, -54, hh), (-54, hh, -54, 0)):
        n = k._add([(x0, y0, -0.6), (x1, y1, -0.6), (x1, y1, 0.6), (x0, y0, 0.6)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbram")
    c = next(q for q in lay.planar().chips if q["ref"] == "U69") | {
        "w": 7.6,
        "d": 17.0,
        "high": 3.4,
        "lead": 0.5,
        "n": (0, 0),
    }
    for i in range(8):
        x = (i - 3.5) * 12.0
        k.at(x, 14.2, 0.6).box(8.0, 17.2, 3.2, "chip", z=0.2, taper=0.2)
        for s in (-1, 1):
            for j in range(c["n"][0] or 10):
                k.box(0.5, 0.6, 1.8, "pin", x=s * 4.2, y=(j - 4.5) * 1.6, z=0)
    return k


def bios(arts):
    k = Kit(arts, (BX, BY, BZ))
    a, h = lay.mm(*lay.BIOS)
    c = dict(a=a, h=h, w=11.4, d=13.9, n=(9, 7), lead=0.7, high=3.3, kind="label")
    chip(k, c, "bios", 1.9)
    return k


# --- riser and display adapter ----------------------------------------------------------------


def riser(m, arts):
    b = lay.riser()
    k = Kit(arts, (RX, RY, RZ), UPRIGHT)
    pts, low = [(0, 0)], lay.rmm(0, 965)[1]
    for x0, x1 in lay.FINGERS:
        u, v = lay.rmm(x0, 0)[0], lay.rmm(x1, 0)[0]
        pts += [(u, 0), (u, low), (v, low), (v, 0)]
    sheet(k, b, [*pts, (b.w, 0), (b.w, b.h), (0, b.h)], "pcbriser")
    k.at()
    for x0, x1 in lay.FINGERS:
        u, v = lay.rmm(x0, 0)[0], lay.rmm(x1, 0)[0]
        for i in range(int((v - u) / 1.27)):
            for z in (0.02, -1.66):
                k.box(0.8, 6.6, 0.04, "gold", x=u + 0.9 + 1.27 * i, y=low / 2 - 0.2, z=z, floor=True)
    for c in b.chips:
        chip(k, c)
    small(k, b)
    for y0, y1, x0, x1 in lay.RISER_SLOTS:
        (u, h0), (v, h1) = lay.rmm(x0, y1), lay.rmm(x1, y0)
        k.at((u + v) / 2, (h0 + h1) / 2, 0).box(v - u, h1 - h0, 14.0, "mca")
        k.label(f"mca{round(v - u)}", v - u, h1 - h0, z=14.02)
    a, h = lay.rmm(320, 415)  # holder of the battery
    k.at(a, h, 0).tube([(11.6, 0.1), (11.6, 2.6)], "socket", "z", 24)
    k.box(5, 27, 3.0, "socket", z=0.1)
    ob = plate(m)
    k.at(143, 52, PLATE - 1.2, rx=180).box(6.4, 92, 1.6, "zinc", taper=1.2)  # rib pressed into the strap
    for a, h, _ in b.holes:  # rivets between plate and board
        k.at(a, h, PLATE).tube([(2.6, 0), (2.6, -1.6 - PLATE)], "zinc", "z", 10)
        k.at(a, h, 0).tube([(2.7, 0), (2.4, 1.0)], "tin", "z", 10)
    k.at(161.0, 48, 0.0).box(5.4, 37, 0.12, "white")
    return [ob, k.make("bits_riser", m["inside"])]


PLATE = -4.4  # face of the riser's steel plate, behind the board


def plate(m):
    """Flat steel frame that carries the riser: window behind the board, strap with a rib, round-ended opening,
    and the arm that lies against the drive cage."""
    p = lambda a, h: (RY - a, RZ + h)  # noqa: E731
    x1 = RX - PLATE + 1.2
    out = [
        p(*q)
        for q in (
            (-21, 88),
            (-5, 88),
            (-2, 92),
            (-2, 111),
            (231, 111),
            (231, 7),
            (199, 7),
            (199, 0),
            (164, 0),
            (164, 3),
            (-2, 3),
            (-2, 6),
            (-21, 6),
        )
    ]
    ob = geo.prism("riserplate", out, "x", x1 - 1.2, x1, m["steelgrey"])

    def hole(a0, a1, h0, h1, r):
        return geo.prism(
            "s", geo.rrect(a1 - a0, h1 - h0, r, 5, RY - (a0 + a1) / 2, RZ + (h0 + h1) / 2), "x", x1 - 6, x1 + 6, None
        )

    holes = [hole(1, 135, 6, 98.6, 5), hole(54, 110.6, 101.6, 107.6, 1), hole(151, 191.8, 2, 103.4, (2, 2, 26, 26))]
    for x, y, w, h, r in (
        (1910, 320, 9.5, 17, 1),
        (1910, 650, 9.5, 17, 1),
        (1910, 152, 7.4, 5, 2.4),
        (1910, 782, 7.4, 5, 2.4),
    ):
        a, z = lay.rmm(x, y)
        holes.append(hole(a - w / 2, a + w / 2, z - h / 2, z + h / 2, r))
    geo.cut(ob, holes, m["steelgrey"])
    y0, y1 = p(231, 0)[0], p(-2, 0)[0]
    lips = [
        geo.box("riserlip", (6.0, y1 - y0, 1.2), (x1 + 2.4, (y0 + y1) / 2, RZ + 110), m["steelgrey"], 0),
        geo.box("riserlip", (8, 1.2, 82), (x1 + 3.4, p(-20.4, 0)[0], RZ + 6), m["steelgrey"], 0),
    ]
    return geo.move(geo.join([ob, *lips], "riserplate"), (0, DY, 0))


def battery(arts):
    k = Kit(arts, (RX, RY, RZ), UPRIGHT)
    a, h = lay.rmm(320, 415)
    k.at(a, h, 2.7).tube([(9.6, 0), (10.0, 0.4), (10.0, 2.8), (9.4, 3.2, "coin")], "coin", "z", 28)
    k.box(4.4, 0.7, 0.05, "zincdark", y=3.4, z=3.21)
    k.box(0.7, 4.4, 0.05, "zincdark", y=3.4, z=3.22)
    return k


def adapter(arts):
    """XGA-2 with its blue extension, which reaches to the card guide at the front."""
    b = lay.xga()
    k = Kit(arts, (XX, XY, XZ), CARD)
    e0, e1, tip = lay.XGA_EDGE
    pts = [
        (0, 0),
        (b.w, 0),
        (b.w, b.h),
        (e1 + 2, b.h),
        (e1 + 2, b.h - 4),
        (e1, b.h - 4),
        (e1, tip),
        (e0, tip),
        (e0, b.h - 4),
        (e0 - 2, b.h - 4),
        (e0 - 2, b.h),
        (0, b.h),
    ]
    sheet(k, b, pts, "pcbxga")
    k.at()
    for i in range(int((e1 - e0 - 2) / 1.27)):
        if min(abs(e0 + 1.6 + 1.27 * i - q) for q in (45.0, 107.3)) < 1.3:
            continue
        for z in (0.02, -1.66):
            k.box(0.85, 7.0, 0.04, "gold", x=e0 + 1.6 + 1.27 * i, y=tip - 4.0, z=z, floor=True)
    for c in b.chips:
        chip(k, c)
    small(k, b)
    for i in range(6):  # cream heat sink of pins
        for j in range(5):
            if not i and not j:
                k.at(52, 36, 3.6).box(26.5, 26.5, 1.2, "sinkcream")
            k.box(2.1, 2.1, 6.4, "sinkcream", x=(i - 2.5) * 4.8, y=(j - 2) * 5.6, z=1.2, taper=0.5)
    for i, h in enumerate(lay.ZIPS):  # memory standing on edge, every second one a step forward
        x = 175 + (1.8 if i % 2 else -1.8)
        k.at(x, h, 0).box(36.0, 2.9, 9.4, "chip", z=0.8)
        k.box(34.0, 0.4, 1.0, "pin", z=-0.1)
    k.at(179.5, 18.5, 0).box(20.0, 20.0, 4.0, "mca", z=0.2)
    c = dict(a=179.5, h=18.5, w=13.9, d=13.9, n=(9, 9), lead=0.7, high=3.3, kind="label")
    chip(k, c, "xgarom", 1.6, "chip")
    k.at(34, 5, 0.0).box(24, 6.4, 0.15, "white")
    h = 193.0 + rear.X(rear.VIDEO_U)  # housing of the connector, its screws
    k.at(8.6, h, 0).box(18.0, 30.0, 11.6, "socket", z=0.3)
    k.box(9.0, 3.4, 0.05, "hole", z=11.92)
    for s in (-1, 1):
        k.at(4.0, h + s * 18, 0.1).box(7.6, 6.0, 5.0, "plate")
        k.at(4.0, h + s * 18, 5.1).screw(2.4, 0, 1.4)
    k.at(-4.0, h, 0.4).box(9.0, 18.0, 9.0, "tin", z=-3.0)
    for q in (6, 74):  # tabs that hold the bracket
        k.at(-3.0, q, 0.0).box(12.0, 7.0, 1.0, "plate")
    a0, a1 = b.w - 6, 309.0  # blue extension with ribs and handle
    k.at((a0 + a1) / 2, 38, -2.6).box(a1 - a0, 80, 2.4, "extblue", floor=True)
    for q in (0.4, 76.6):
        k.at((b.w + a1) / 2 + 1, q, -0.2).box(a1 - b.w - 2, 2.2, 3.4, "extblue")
    k.at(b.w + 3.2, 38, -0.2).box(2.2, 76, 3.0, "extblue")
    k.at(262, 4.6, -0.2).box(64, 7.0, 7.4, "extblue", taper=0.8)
    k.at(262, 4.6, 7.24).box(52, 2.4, 0.03, "extdark")
    k.at(256, 40, -0.16).label("xga2", 20, 6)
    return k
