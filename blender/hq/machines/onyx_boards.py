"""Circuit boards of the Onyx rack, stood up from the tables in onyx_layout.py: memory, processors, input and output, and the three
boards of the InfiniteReality graphics. Sources: onyx.sources.md, "Inside". y is the DEPTH from the front of the doors."""

import math

from machines import ibm5160_boards as ibm
from machines import onyx_layout as lay

# columns: where a (from the ejector edge to the connectors), h (up) and the component side point in the rack
REAR = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))
FRONT = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
PLAIN = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


class Kit(ibm.Kit):
    def can(self, a, h, dia, up, col, z=0.0, n=0):
        """Electrolytic capacitor in few triangles: sleeve lapping over the rim, pressed metal top."""
        self.at(a, h, z)
        n, r = n or (14 if dia > 14 else 8), dia / 2
        self.open_tube(
            [(r, 0.0), (r, up - 0.8), (r * 0.8, up)], "canbody" if col == "canwhite" and dia > 10 else col, n
        )
        u0, v0, u1, v1 = self.rects["cantop"][0]
        cs = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        ring = self._add([(r * 0.8 * x, r * 0.8 * y, up) for x, y in cs])
        self.poly(
            [ring + i for i in range(n)],
            [((u0 + u1) / 2 + x * (u1 - u0) / 2, (v0 + v1) / 2 + y * (v1 - v0) / 2) for x, y in cs],
        )

    def open_tube(self, prof, col, n=24, flip=False, axis="z"):
        """Turned skin without caps: prof = (radius, distance[, colour])."""
        rings = []
        for q in prof:
            pts = [(q[0] * math.cos(2 * math.pi * i / n), q[0] * math.sin(2 * math.pi * i / n), q[1]) for i in range(n)]
            rings.append(self._add(pts if axis == "z" else [(x, z, y) for x, y, z in pts]))
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            c = prof[k][2] if len(prof[k]) > 2 else col
            for i in range(n):
                j = (i + 1) % n
                f = [a + i, a + j, b + j, b + i]
                self.poly(f[::-1] if flip else f, c)

    def block(self, x0, x1, y0, y1, z0, z1, col, floor=True):
        """Box between two corners in the kit's own frame."""
        self.at((x0 + x1) / 2, (y0 + y1) / 2, z0)
        self.box(abs(x1 - x0), abs(y1 - y0), z1 - z0, col, floor=floor)

    def picture(self, pts, rect):
        """Printed face through four points: lower left, lower right, upper right, upper left as one looks at it."""
        self.at()
        self.quad(pts, rect)

    def tiled(self, p, u, v, nu, nv, rect):
        """A picture repeated nu x nv times from corner p along the vectors u and v."""
        for i in range(nu):
            for j in range(nv):
                c = [
                    [p[q] + u[q] * a / nu + v[q] * b / nv for q in range(3)]
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                ]
                self.picture(c, rect)

    def band(self, pts, w, name):
        """Flat sleeve lying in the plane of x and z, `w` wide, seen from both sides."""
        rows = []
        for i, (x, y, z) in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            dx, dz = b[0] - a[0], b[2] - a[2]
            q = math.hypot(dx, dz) or 1.0
            nx, nz, lift = -dz / q * w / 2, dx / q * w / 2, 1.6 * math.sin(i * 0.8)
            rows.append(((x - nx, y - lift, z - nz), (x + nx, y + lift, z + nz)))
        for (a, b), (c, d) in zip(rows, rows[1:]):
            self.picture([a, c, d, b], name)
            self.picture([(x, y + 0.8, z) for x, y, z in (b, d, c, a)], name)

    def strip(self, pts, w, side, name, n=4):
        """Flat cable or wrapped sleeve through points, `w` wide along `side`."""
        keep = self.rects["ribbon"]
        self.rects["ribbon"] = self.rects[name]
        self.at()
        self.ribbon(pts, w, side, n)
        self.rects["ribbon"] = keep


def kit(arts, origin=(0, 0, 0), axes=PLAIN):
    return Kit({"xt": {"patch": arts["xt"]["patch"], "rects": dict(arts["xt"]["rects"])}}, origin, axes)


def rear_kit(arts, slot):
    return kit(arts, (lay.slot_x(slot), lay.REAR_EDGE, lay.BOARD_Z), REAR)


def sheet(k, rect, w=lay.W, h=lay.H, a=0.0, c=0.0, z=0.0, t=1.8, back=None):
    """Printed board from (a, c), its component side at z."""
    k.at()
    if not back:  # a deck shows the part of the drawing that lies behind it
        u0, v0, u1, v1 = k.rects["solder_" + rect.split("_")[0]][0]
        x = lambda q: u1 - (u1 - u0) * q / lay.W  # noqa: E731
        y = lambda q: v0 + (v1 - v0) * q / lay.H  # noqa: E731
        back = (x(a + w), y(c), x(a), y(c + h))
    k.quad([(a, c, z), (a + w, c, z), (a + w, c + h, z), (a, c + h, z)], rect)
    k.quad([(a + w, c, z - t), (a, c, z - t), (a, c + h, z - t), (a + w, c + h, z - t)], back)
    n = k._add([(x, y, q) for q in (z - t, z) for x, y in ((a, c), (a + w, c), (a + w, c + h), (a, c + h))])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], "pcbg")


def ejectors(k, col="ivory", both=True):
    """Levers at the corners of the ejector edge, folded flat along it."""
    for h0, h1, foot in ((lay.H - 44, lay.H - 2, lay.H - 4), (2, 26, 0))[: 2 if both else 1]:
        k.block(-11, -4, h0, h1, -4.5, 4.5, col)
        k.block(-6, 14, foot, foot + 4, -3, 3, col)


def plugs(k, z0=-6.0, z1=7.0, col="cream"):
    for h0, h1 in lay.SEGMENTS:
        k.block(lay.W - 3, lay.W + 10.4, h0, h1, z0, z1, col)
        x = lay.W + 10.5
        k.picture([(x, h0, z0), (x, h0, z1), (x, h1, z1), (x, h1, z0)], "din")


def fins(k, a, h, w, d, up, z, n, col, base="sink"):
    """Heat sink whose fins run upwards."""
    k.at(a, h, z).box(w, d, 5, base)
    t = w / n * 0.4
    for i in range(n):
        k.at(a - w / 2 + t / 2 + (w - t) * i / (n - 1), h, z + 5).box(t, d, up - 5, col)


def simm(k, a, h, d, up, sock="chip"):
    """Memory module: a thin green board with a dark slab of chips on each face, in a brown socket."""
    k.at(a, h).box(6.6, d, 8, sock)
    for s in (-1, 1):
        k.at(a, h + s * (d / 2 - 1), 8).box(5.4, 2.4, 8, "white" if s > 0 else "chip")
    b, x = d / 2 - 4, 2.3
    k.block(a - 0.6, a + 0.6, h - b, h + b, 8, up, "pcbg", False)
    k.block(a - x, a + x, h - b + 1, h + b - 1, 10, up - 0.7, "chip", False)
    k.at()
    k.quad(
        [(a + x + 0.05, h + b, 8), (a + x + 0.05, h - b, 8), (a + x + 0.05, h - b, up), (a + x + 0.05, h + b, up)][
            ::-1
        ],
        "simm",
    )
    k.quad(
        [(a - x - 0.05, h - b, 8), (a - x - 0.05, h + b, 8), (a - x - 0.05, h + b, up), (a - x - 0.05, h - b, up)][
            ::-1
        ],
        "simm",
    )


def alu_sink(k, a, h, w, d, up, z):
    """Processor heat sink of the IP25: three rows of thin teeth on one block, four sprung screws."""
    k.at(a, h, z).box(w, d, 8, "aludark")
    n, row = 19, d / 3
    for r in range(3):
        for i in range(n):
            k.at(a - w / 2 + 1 + (w - 2) * i / (n - 1), h - d / 2 + row * (r + 0.5), z + 8).box(
                2.0, row - 3, up - 8, "alu"
            )
    for x in (-0.3, 0.3):
        for y in (-0.36, 0.36):
            k.at(a + x * w, h + y * d, z + up - 9).tube([(5, 0), (5, 9), (3.6, 11)], "plate", "z", 8)


def part(k, kind, a, h, w, d, up, z):
    if kind == "fins":
        fins(k, a, h, w, d, up, z, max(6, round(w / 5.6)), "sink")
    elif kind == "alu":
        alu_sink(k, a, h, w, d, up, z)
    elif kind in ("simm", "simm1"):
        simm(k, a, h, d, up, "simmsocket" if kind == "simm1" else "chip")
    elif kind == "bar":
        k.at(a, h, z).box(w, d, up, "alu")
    elif kind == "steel":  # flat stay over the board, on two posts
        k.at(a, h, z).box(w, d, up, "steeldark", floor=True)
        for s in (-0.47, 0.47):
            k.at(a + s * w, h, 0).box(5, 5, z, "steeldark")
    elif kind == "comb":  # black heat sink whose teeth point away from the can beside it
        k.at(a, h, z).box(w, d, 3, "sink")
        n = 9
        for i in range(n):
            q = -d / 2 + d * (i + 0.5) / n if d > w else -w / 2 + w * (i + 0.5) / n
            x, y, u, v = (0, q, w, d / n * 0.5) if d > w else (q, 0, w / n * 0.5, d)
            k.at(a + x, h + y, z + 3).box(u, v, up - 3, "sink")
    elif kind == "to3":  # oval flange, round can
        n = 16
        pts = [(w * 0.5 * math.cos(2 * math.pi * i / n), d * 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        k.at(a, h, z)
        lo, hi = k._add([(x, y, 0) for x, y in pts]), k._add([(x, y, 1.8) for x, y in pts])
        k.poly([hi + i for i in range(n)], "plate")
        for i in range(n):
            j = (i + 1) % n
            k.poly([lo + i, lo + j, hi + j, hi + i], "plate")
        k.at(a, h, z + 1.8).tube(
            [(min(w, d) * 0.4, 0), (min(w, d) * 0.4, up - 3), (min(w, d) * 0.33, up - 1.8)], "zinclight", "z", 14
        )
    elif kind == "plug":  # high-density cable socket at the front edge, white label on its back
        k.at(a, h, z).box(w * 0.7, d, up, "chip")
        k.at(a - w * 0.38, h, z + 3).box(w * 0.5, d * 0.8, up - 5, "black", floor=True)
        k.at(a, h, z + up + 0.1)
        q = d * 0.27
        k.quad([(w * 0.2, -q, 0), (w * 0.2, q, 0), (-w * 0.2, q, 0), (-w * 0.2, -q, 0)], "plugtag")
    elif kind in ("adapt", "adaptred"):
        k.at(a, h, z).box(w, d, up, "green" if kind == "adapt" else "maroon", floor=True)
        for s in (-0.42, 0.42):
            k.at(a + w * 0.3, h + s * d, z + up).tube([(2.4, 0), (2.4, 1.4)], "plate", "z", 6)
        for i in range(6):
            k.at(a + w * 0.18, h + (i - 2.5) * d * 0.13, z + up).box(5, d * 0.07, 1.6, "chip" if i % 2 else "tant")
    elif kind == "dip":
        k.at(a, h, z).box(w, d, up * 0.6, "socket")
        k.at(a, h, z + up * 0.6).box(w - 3, d - 2, up * 0.4, "dip")
        k.label("dip", w * 0.5, d * 0.6, z=up * 0.4 + 0.05)
    elif kind in ("red", "copper", "white", "violet", "maroon"):
        k.at(a, h, z).box(w, d, up, kind)
    else:  # packages and pin-fin heat sinks: a box with its picture on top
        side = {
            "sinkp": "sinkpurple",
            "sinkb": "sinkblue",
            "sinkd": "sink",
            "pga": "ceramic",
            "pgab": "ceramic",
            "pgag": "ceramic",
            "lidded": "green",
        }[kind]
        k.at(a, h, z).box(w, d, up, side, top=kind)


def fill(k, b):
    for q in b.parts:
        part(k, *q)
    for a, h, dia, up, col, z in b.cans:
        k.can(a, h, dia, up, col, z)


def frame(k, b):
    """Stiffening frame of a graphics board, with one upright between its two halves."""
    x = b.mm(b.bar, 300)[0]
    w, h, t, up = lay.W - 5, lay.H, 11.0, 10.4
    for a0, a1, h0, h1 in (
        (8, w, h - t, h),
        (8, w, 0, t),
        (8, 8 + t, t, h - t),
        (w - t, w, t, h - t),
        (x - 5, x + 5, t, h - t),
    ):
        k.block(a0, a1, h0, h1, 0, up, "frame", False)
    for a, c in ((13, 6), (13, h - 6), (x, 6), (x, h - 6), (w - 6, 6), (w - 6, h - 6)):
        k.at(a, c, up).screw(2.6, 0, 1.2)


def graphics(m, arts, name, slot):
    b = lay.boards()[name]
    k = rear_kit(arts, slot)
    sheet(k, name)
    fill(k, b)
    frame(k, b)
    plugs(k)
    if name == "dg4":  # sockets of the cables to the I/O panel; the front plane is absent, as photographed
        k.at(-3, 88, 1).box(12, 66, 9, "cream", floor=True)
    if name == "rm6":
        k.at(-3, 88, 1).box(12, 66, 9, "cream", floor=True)
    if name != "ge12":  # two metal-framed connectors end to end in the upper half
        for h in (225.5, 276.5):
            k.block(-9, 5, h - 24.5, h + 24.5, 0.6, 11.4, "plate")
            k.at()
            k.quad(
                [(-9.1, h - 24.5, 11.4), (-9.1, h - 24.5, 0.6), (-9.1, h + 24.5, 0.6), (-9.1, h + 24.5, 11.4)], "pincon"
            )
    ejectors(k)
    return [k.make(f"bits_{name}", m["inside"])]


def memory(m, arts, slot=1):
    b = lay.boards()["mc3"]
    k = rear_kit(arts, slot)
    sheet(k, "mc3")
    fill(k, b)
    k.block(lay.W - 12, lay.W - 8, 2, lay.H - 2, 0, 11, "steeldark", False)
    k.block(-3, -0.4, 209, 301, 0.5, 27, "steeldark")  # steel stay along the ejector edge, wide above, narrow below
    k.block(-3, -0.4, 6, 209, 14, 27, "steeldark")
    plugs(k)
    ejectors(k, "chip")
    return [k.make("bits_mc3", m["inside"])]


def processors(m, arts, slot=5):
    b = lay.boards()["ip25"]
    k = rear_kit(arts, slot)
    sheet(k, "ip25")
    fill(k, b)
    k.block(lay.W - 11, lay.W - 3, 2, lay.H - 2, 0, 11, "alu", False)
    plugs(k)
    ejectors(k, "chip")
    return [k.make("bits_ip25", m["inside"])]


def in_out(m, arts, slot=11):
    b = lay.boards()["io4"]
    k = rear_kit(arts, slot)
    sheet(k, "io4")
    for i, (a, h, w, d) in enumerate(b.decks):
        sheet(k, f"io4_{i}", w, d, a - w / 2, h - d / 2, 18.0)
        for x in (-0.46, 0.46):
            for y in (-0.45, 0.45):
                k.at(a + x * w, h + y * d, 0).tube([(2.6, 0), (2.6, 16)], "brass", "z", 6)
    fill(k, b)
    k.block(lay.W - 9, lay.W - 3, 2, lay.H - 2, 0, 12, "brass", False)
    plugs(k)
    k.block(lay.W - 3, lay.W + 10, *lay.SEGMENTS[0], 14, 26, "cream")
    k.block(lay.W - 3, lay.W + 10, *lay.SEGMENTS[1], 14, 26, "cream")
    ejectors(k, "plate", False)
    return [k.make("bits_io4", m["inside"])]


def others(m, arts):
    """What stays in cage 2 and shows only its edge in the photo: the second I/O board in slot 9 and the video board in slot 13."""
    out = []
    for slot, name in ((9, "io4"), (13, "solder_dg4")):
        k = rear_kit(arts, slot)
        sheet(k, name, back="solder_dg4")
        plugs(k)
        ejectors(k)
        if slot == 13:  # metal-framed connector high on the board, where the ribbons start
            k.block(-3, 6, 246, 316, 0.6, 9, "plate")
            k.block(-3.2, 4, 256, 306, 2.6, 7, "void")
        for h in (52, 118) if slot == 13 else (52, 118, 250, 316):
            k.at(4, h, 0).box(9, 50, 12, "chip")
        if slot == 9:
            for q in lay.boards()["io4"].parts:
                if q[0] in ("pgag", "pgab", "comb", "to3") and q[6] == 0:
                    part(k, *q)
        out.append(k.make(f"bits_other{slot}", m["inside"]))
    return out
