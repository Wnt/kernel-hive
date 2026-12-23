"""The logic side of an opened DPS 8/70M cabinet: card cage, boards, free-edge connectors, cables and the wire-wrapped backpanel.
Everything goes into a `Kit`: one mesh a material, coloured from the sheet of dps8_racks_inside_art.py."""

import math
import random

import bits
import inside as ins
from machines import dps8_racks_layout as lay
from machines import dps8_racks_slots as sl

C0, C1 = sl.CAGE


class Kit(bits.Kit):
    """bits.Kit in cabinet coordinates."""

    def __init__(self, arts):
        super().__init__(arts["colour"], arts["inside"])

    def bar(self, x0, x1, y0, y1, z0, z1, col):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)

    def card(self, name, x0, x1, z0, z1, y, back=False):
        """Upright picture facing the front, or the rear."""
        a, b = (x1, x0) if back else (x0, x1)
        self.quad([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], name)

    def flat(self, rect, x0, x1, y0, y1, z, down=False):
        """Level picture with its foot towards the front; from below it is mirrored."""
        u0, v0, u1, v1 = self.rects[rect][0] if isinstance(rect, str) else rect
        n = self._add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
        uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.poly([n + 3, n + 2, n + 1, n] if down else [n, n + 1, n + 2, n + 3], uv[::-1] if down else uv)

    def pin(self, x, z, y0, y1, r, col, n=8):
        """Round bar along y."""
        keep = self.m
        self.m = keep @ bits.Matrix.Translation((x, 0, z))
        self.tube([(r, min(y0, y1)), (r, max(y0, y1))], col, "y", n)
        self.m = keep

    def make(self, name, mat, angle=40):
        """Places in sixteenths of a millimetre: they pack into far fewer bytes."""
        self.v = [bits.Vector([round(c * 16) / 16 for c in p]) for p in self.v]
        return super().make(name, mat, angle)

    def lead(self, pts, r, col, n=10, per=5):
        ins.cable(self, pts, r, col, n, per)


def board(k, z, bar=True, art="board", full=False, silver=None):
    """One board lying in its slot, its two tongues to the front. `full`: it slides out, so its underside is there too."""
    y0, y1, t = sl.EDGE, sl.BACK, z + 1.6
    out = [(C0, y0)]
    for a, b in sl.TONGUES.values():
        out += [(a, y0), (a, sl.TIP), (b, sl.TIP), (b, y0)]
        fin = "fin_silver" if (bar if silver is None else silver) else "fin_brown"
        k.flat(fin, a, b, sl.TIP, y0, t)
        k.flat(fin, a, b, sl.TIP, y0, z, True)
    out += [(C1, y0), (C1, y1), (C0, y1)]
    for i, (a, b) in enumerate(zip(out, out[1:] + out[:1], strict=True)):
        if full or i < 9:  # sides and rear edge are out of sight in the cage
            n = k._add([(*a, z), (*b, z), (*b, t), (*a, t)])
            k.poly([n, n + 1, n + 2, n + 3], "lam")
    k.flat(art, C0, C1, y0, y1, t)
    n = k._add([(C0, y0, z), (C1, y0, z), (C1, y1, z), (C0, y1, z)])
    k.poly([n + 3, n + 2, n + 1, n], "under")
    if bar:  # bright stiffener over the whole width of the tongues (inside-02)
        a, b = sl.TONGUES["L"][0] - 5, sl.TONGUES["R"][1] + 1
        k.box(b - a, 5, 5, "rail", (a + b) / 2, y0 + 3.5, t)


def packages(k, z, led):
    """What stands on the front edge of a board that comes out: rows of packages as in inside-02; with `led` the lamp strip of inside-03."""
    t = z + 1.6
    for row in range(3):
        for i in range(16):
            grey = led and (i * 5 + row) % 7 == 3
            k.box(7.2, 13, 3.6, "grey" if grey else "plug", C0 + 30.6 + i * 15.4, sl.EDGE + 18.5 + row * 18, t)
            if led and (i + row) % 3 == 0:
                k.box(3.4, 3.4, 5, "amber", C0 + 38.4 + i * 15.4, sl.EDGE + 13 + row * 18, t, taper=0.8)
    if led:
        a, b = sl.TONGUES["R"]
        k.bar(a + 2, b - 4, sl.EDGE - 2, sl.EDGE + 2, t, t + 9, "white")
        for i in range(7):
            k.pin(a + 11 + i * 14.4, t + 4.5, sl.EDGE - 9, sl.EDGE - 2, 2.3, "lampred", 8)


def edge_connector(k, km, side, low, high, art, col="grey"):
    """Block joining the tongues of two boards, with its tubular bail."""
    a, b = sl.TONGUES[side]
    a, b, z0, z1 = a - 2, b + 1, low - 4, high + 8
    k.bar(a, b, 82, 126, z0, z1, "blockgrey" if col == "grey" else "cream")
    if art:
        k.card(art, a, b, z0, z1, 81.7)
    k.bar(a + 4, b - 4, 126, 129.5, z0 + 1, z1 + 2, "blueblock")
    if col == "grey":
        k.flat("fin_brown", a, b, 84, 104, z1 + 0.3)
    z = z0 + 4
    km.wire(
        [
            (a + 5, 84, z),
            (a + 5, 68, z),
            (a + 8, 61, z),
            (a + 15, 58, z),
            (b - 15, 58, z),
            (b - 8, 61, z),
            (b - 5, 68, z),
            (b - 5, 84, z),
        ],
        3.2,
        "bail",
        10,
    )


def boot(k, kc, side, z, name=None):
    """Blue connector on one tongue, its wires fanned out under a clear cover."""
    a, b = sl.TONGUES[side]
    k.bar(a, b, 98, 129, z - 5, z + 7, "blueblock")
    if name:
        k.flat(name, a + 4, a + 56, 108, 118, z + 7.3)
    k.flat("tangle", a + 3, b - 3, 64, 98, z + 1)
    k.flat("tangle", a + 3, b - 3, 64, 98, z + 0.6, True)
    kc.bar(a, b, 60, 98, z - 6, z + 8, "white")


def cable(k, kc, ends):
    """A cable between boards along its real route: the right-hand ones hang in the cable space, the left-hand one down the plenum."""
    n = len(ends)
    for i, (r, s, side, text) in enumerate(ends):
        z = sl.z(r, s) + 1
        boot(k, kc, side, z, "end_" + text)
        a, b = sl.TONGUES[side]
        if all(e[2] == "L" for e in ends):
            trunk, start, out = sl.B[1] - 18, a + 40, a - 6
        else:
            trunk, start, out = sl.W[0] + (30 if n > 2 else 46), b - 45, sl.TONGUES["R"][1] + 14
        if i + 1 < n:
            z2 = sl.z(ends[i + 1][0], ends[i + 1][1]) + 1
            s2, o2 = start, out
            if ends[i + 1][2] != side:  # the last end of the three-way cable is on the left-hand tongue
                s2, o2 = sl.TONGUES["L"][1] - 40, sl.TONGUES["R"][0] + 30
            y = 72.0 if n == 2 else 66.0
            k.lead([(start, 74, z + 1), (start + (out - start) * 0.5, 66, z), (out, y - 2, z - 4), (trunk, y, z - 34), (trunk + 3, y, (z + z2) / 2), (trunk, y, z2 + 34),
                    (o2, 60, z2 + 6), (s2 + (o2 - s2) * 0.4, 58, z2 + 2), (s2, 74, z2 + 1)], 5.6, "plug", 10, 6)  # fmt: skip
        k.box(6, 9, 9, "white", start, 70, z - 3)


def cage(k, km, kc, modules, tagged):
    """Side rails, black shelves between the modules, slot tags. `modules`: how many of the five are fitted."""
    bottom = sl.HIGH - 6 - modules * sl.MODULE
    for x in (C0 - 14, C1 + 1):
        km.bar(x, x + 13, 112, 128, bottom - 4, sl.HIGH, "rail")
        km.bar(x + (0 if x < C0 else 11), x + (2 if x < C0 else 13), 128, sl.BACK, bottom - 4, sl.HIGH, "rail")
        for i in range(modules * 3 + 1):
            k.pin(x + 6.5, sl.HIGH - 22 - i * (sl.MODULE / 3 - 1), 110, 112.2, 4.2, "void", 8)
    for r in range(modules + 1):
        z = sl.HIGH - 6 - r * sl.MODULE
        k.bar(C0, C1, 116, sl.BACK, z - 4.5, z + 4.5, "void")
        for q in (-5.5, 4.5):
            km.bar(C0, C1, 113, 116, z + q, z + q + 1, "rail")
    x = C1 + 19
    km.bar(x, x + 38, 124, 126, bottom - 4, sl.HIGH, "rail")
    if tagged:
        for r in sl.CPU:
            row = sl.boards(r)
            u0, v0, u1, v1 = k.rects[f"tags{r}"][0]
            for i, (s, name) in enumerate(row):
                z = sl.z(r, s) - 5
                k.bar(x + 5, x + 31, 118, 124, z, z + 11, "cream")
                if name:
                    a, b = (u0 + (u1 - u0) * (i + q) / len(row) for q in (0.02, 0.98))
                    k.quad(
                        [(x + 5, 117.7, z), (x + 31, 117.7, z), (x + 31, 117.7, z + 11), (x + 5, 117.7, z + 11)],
                        (a, v0, b, v1),
                    )
    return bottom


def backpanel(k, km, modules, fine, seed=4):
    """Seen from the rear: the pin field under its bundles of wire, red bus strips with their screws, clamps to the plenum."""
    x0, x1 = C0 + 3, C1 - 3
    y = sl.FACE + 14
    rng = random.Random(seed)
    nx, nz = (14, 10) if fine else (8, 4)
    top = sl.HIGH - 6
    k.bar(C0 - 12, C1 + 12, sl.FACE, y, top - modules * sl.MODULE, top, "void")
    waves = [(rng.uniform(2, 9), rng.uniform(0.004, 0.012), rng.uniform(0, 6), rng.uniform(1.5, 3.2)) for _ in range(5)]
    for r in range(modules):
        z1 = top - r * sl.MODULE
        k.bar(C0, C1, sl.BACK + 1, sl.FACE, z1 - sl.MODULE + 8, z1 - 8, "plug")  # the connectors the boards plug into
        u0, v0, u1, v1 = k.rects[f"wrap{r % 3}"][0]
        ids = {}
        for j in range(nz + 1):
            for i in range(nx + 1):
                s, t = i / nx, j / nz
                z = z1 - t * sl.MODULE
                d = 1 + 25 * max(0.0, math.sin(math.pi * s)) ** 1.5
                d += sum(a * math.sin(w * z + p + s * f * 6.3) for a, w, p, f in waves) * 0.4 * math.sin(math.pi * s)
                ids[i, j] = k._add([(x1 + (x0 - x1) * s, y + max(d, 0.6), z)])  # left from behind is +x
        for j in range(nz):
            for i in range(nx):
                q = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
                k.poly([ids[c] for c in q], [(u0 + (u1 - u0) * a / nx, v1 + (v0 - v1) * b / nz) for a, b in q])
        for s, x in ((-1, C0), (1, C1)):
            k.bar(min(x, x + s * 15), max(x, x + s * 15), y, y + 5, z1 - sl.MODULE + 9, z1 - 9, "bus")
            n = 7 if fine else 4
            for i in range(n):
                z = z1 - 30 - i * (sl.MODULE - 60) / (n - 1)
                k.pin(x + s * 5, z, y + 5, y + 8.5, 3.4, "white", 8 if fine else 6)
                if fine:
                    k.pin(x + s * 11, z - 20, y + 5, y + 7.5, 3.6, "void", 6)
            for z in (z1 - sl.MODULE * 0.25, z1 - sl.MODULE * 0.72):
                km.bar(min(x + s * 8, x + s * 22), max(x + s * 8, x + s * 22), y + 5, y + 8, z - 8, z + 8, "rail")
        km.bar(C0 - 2, C1 + 2, y + 1, y + 7, z1 - 4, z1 + 4, "rail")
        if fine:  # loose ends curling to the pins
            for _ in range(8):
                s = rng.choice((-1, 1))
                x, z, q = (
                    (C0 if s < 0 else C1) - s * rng.uniform(10, 26),
                    z1 - rng.uniform(25, sl.MODULE - 25),
                    rng.uniform(9, 24),
                )
                k.wire(
                    [
                        (x, y + 1, z),
                        (x - s * 7, y + 11, z + q * 0.5),
                        (x - s * 22, y + 19, z + q * 0.3),
                        (x - s * 36, y + 22, z - q),
                    ],
                    0.8,
                    "yellowwire",
                    3,
                )


def cable_space(k, km, name):
    """Zone W: the panel with its named openings, the maintenance connectors, the cable duct and the perforated box over the floor opening."""
    x0, x1 = sl.W[0] + 24, sl.W[1] - 64
    y = 200
    top = sl.up(1530 if name == "p_maint" else 1470)
    step = (top - sl.up(440)) / len(sl.OPENINGS)
    a, b = x0 + 16, x1 - 10
    for i, s in enumerate(sl.OPENINGS):
        z1 = top - i * step
        km.bar(x0, x1, y, y + 2, z1 - 34, z1, "rail")
        km.bar(x0, a, y, y + 2, z1 - step, z1 - 34, "rail")
        km.bar(b, x1, y, y + 2, z1 - step, z1 - 34, "rail")
        k.card("o_" + s, a + 4, a + 28, z1 - 25, z1 - 15, y - 0.4)
    km.bar(x0, x1, y, y + 2, top - 6 * step - 14, top - 6 * step, "rail")
    k.bar(sl.W[1] - 58, sl.W[1], 84, 150, sl.up(440), sl.HIGH, "cream")
    w, h = 84, 95 if name == "p_maint" else 164
    px = sl.W[0] + 40  # connector plate at the top of the zone
    z1 = sl.up(1714)
    km.bar(px - 4, px + w + 4, 100, 102, z1 - h - 4, z1 + 4, "rail")
    k.card(name, px, px + w, z1 - h, z1, 99.6)
    c = px + w / 2
    if name == "p_maint":
        k.pin(c, z1 - 26, 92, 100, 8, "plug", 14)
        for q in (54.5, 82.5):
            k.bar(c - 19, c + 19, 95, 100, z1 - q - 4.5, z1 - q + 4.5, "plug")
            k.bar(c - 15, c + 15, 94.4, 95, z1 - q - 2, z1 - q + 2, "gold")
        km.bar(
            c - 26, c + 26, 100, 102, z1 - h - 78, z1 - h - 6, "rail"
        )  # SCOPE GATE has a plate of its own (component locator)
        km.pin(c, z1 - h - 40, 88, 100, 6.5, "steel", 14)
        k.pin(c, z1 - h - 40, 87.5, 88.5, 3, "void", 8)
    else:
        km.pin(c, z1 - 128, 88, 100, 6.5, "steel", 14)
        k.pin(c, z1 - 33, 92, 100, 8, "plug", 14)
        for q in (22, 62):
            k.bar(px + q - 4.5, px + q + 4.5, 95, 100, z1 - 98, z1 - 55, "plug")
    box = (sl.W[0] + 34, sl.W[1] - 6, sl.LOW - 40, sl.up(424))
    k.bar(box[0], box[1], 110, lay.D - 118, box[2], box[3], "plug")
    k.card("mesh", box[0], box[1], sl.LOW, box[3], 109.6)
    k.card("mesh", box[0], box[1], sl.LOW, box[3], lay.D - 117.6, True)


def iom_leads(k, seed=11):
    """The cables of the IOM as open-01 shows them: hoods on the right-hand tongues, some twenty cables of uneven length and sag that
    cross on their way into the cable space. Each one's course is an ESTIMATE, their number and place follow the photo."""
    rng = random.Random(seed)
    a, b = sl.TONGUES["R"]
    ends = (sl.W[1] - 74, sl.W[1] - 40)
    for r, row in sl.IOM.items():
        for s, kind in row:
            z = sl.z(r, s)
            if kind == "k":  # two hoods beside a lamp block
                k.bar(a, a + 20, 90, 112, z - 4, z + 7, "grey")
                k.pin(a + 14, z + 9, 86, 90, 2, "lampred", 8)
                xs = (a + 26, a + 62)
            elif kind == "x":
                xs = (a + 8, a + 42, a + 76)
            else:
                continue
            for i, x in enumerate(xs):
                y = rng.uniform(64, 78)
                hood = "blockgrey" if (i + len(s) + r + ord(s)) % 3 else "plug"
                k.at(x + 15, 100, z + 1, rz=rng.uniform(-9, 9), rx=rng.uniform(-7, 4))
                k.box(30, 38, 14, hood, 0, 0, -6, taper=1.5, floor=True)
                k.box(18, 0.6, 7, "grey" if hood == "plug" else "white", 0, -18.8, -2)
                k.at()
                low = z - rng.uniform(20, 70) - (rng.uniform(30, 110) if r == 2 else 0)
                out = low + rng.uniform(-70, 60)
                mid = (b + sl.W[0]) / 2 + rng.uniform(-8, 26)
                pts = [
                    (x + 15, 82, z + 1),
                    (x + 24 + 10 * i, y - 4, z - 6),
                    (mid, y - rng.uniform(0, 4), low),
                    (ends[0] - rng.uniform(10, 50), y + 18, out - 12),
                    (ends[0], 118, out),
                    (ends[1], 172, out + 14),
                ]
                k.lead(pts, rng.choice((4.2, 5.2, 6)), "plug" if (i + r) % 4 else "grey", 9, 3)
    # the light twisted harness that crosses A0, and three loops that hang below A2
    z = sl.z(0, "H")
    for q in (-1, 1):
        k.lead(
            [
                (a - 50, 70, z + 4 * q),
                (a - 10, 66 + 4 * q, z - 10),
                (a + 40, 66 - 4 * q, z - 24),
                (b, 66 + 4 * q, z - 20),
                (sl.W[0] + 30, 72 - 4 * q, z + 8),
                (ends[0], 110, z + 30 + 6 * q),
                (ends[1], 170, z + 34),
            ],
            5,
            "white",
            9,
            3,
        )
    z = sl.z(2, "T")
    for i, drop in enumerate((46, 78, 120)):
        x = a - 30 + 26 * i
        k.lead(
            [
                (ends[0], 120, z + 40 - 34 * i),
                (b + 8, 70, z - drop * 0.7),
                (x + 60, 66 + 5 * i, z - drop),
                (x + 12, 68, z - drop * 0.8),
                (x - 4, 84, z - 12),
                (x - 4, 118, z + 2),
            ],
            5.4,
            "plug",
            9,
            3,
        )


def foot_cables(k, kc):
    """What hangs over the lower modules of the CPU (inside-01, open-02): the white cables from the foot of A2 to the floor, a second white
    bundle at the right-hand post, and the black bundles of ETDPX and of the slot below. Their far ends are not in any photo."""
    rng = random.Random(6)
    lt, rt = sl.TONGUES["L"], sl.TONGUES["R"]
    boot(k, kc, "R", sl.z(2, "L") + 1)
    boot(k, kc, "L", sl.z(3, "A") + 1)
    boot(k, kc, "R", sl.z(3, "A") + 1)
    z = sl.z(2, "L")
    floor = sl.LOW + 25  # they lie on the plate at the foot, not in it
    k.lead(
        [
            (rt[0] + 56, 74, z + 1),
            (rt[0] + 74, 62, z - 12),
            (rt[1], 62, z - 44),
            (sl.W[0] + 40, 74, z - 66),
            (sl.W[0] + 72, 92, z - 120),
            (sl.W[0] + 74, 110, z - 210),
            (sl.W[0] + 84, 260, z - 260),
        ],
        8,
        "plug",
        10,
        5,
    )
    z = sl.z(3, "A")
    k.lead(
        [
            (lt[0] + 62, 74, z + 1),
            (lt[0] + 78, 58, z - 22),
            (rt[0] + 10, 57, z - 92),
            (rt[0] + 70, 57, z - 142),
            (rt[1], 60, z - 168),
            (sl.W[0] + 46, 80, z - 176),
            (sl.W[0] + 80, 240, z - 182),
        ],
        8,
        "plug",
        10,
        5,
    )
    k.lead(
        [
            (rt[0] + 50, 74, z + 1),
            (rt[0] + 66, 60, z - 30),
            (rt[1] - 20, 60, z - 96),
            (sl.W[0] + 20, 76, z - 134),
            (sl.W[0] + 80, 230, z - 150),
        ],
        5.6,
        "plug",
        10,
        5,
    )
    foot = sl.z(4, "F")
    for i in range(10):
        x = lt[0] + 12 + i * 9.4 + rng.uniform(-2, 2)
        k.box(5.4, 26, 6, "plug", x, 72, z - 4, floor=True)
        side = (
            C0 + 4 + 2.6 * ((i * 7) % 10) + rng.uniform(-2, 2)
        )  # they gather left of the tongues, then spread over the floor
        y = 86 + 5 * (i % 3) + rng.uniform(-2, 2)
        e = C0 + 10 + 21 * ((i * 3) % 10) + rng.uniform(-22, 22)
        pts = [
            (x, 62, z - 1),
            (x - 4, 58, z - 30),
            ((x + side) / 2 - 6, 66, z - 74),
            (side, y, z - 150),
            (side + rng.uniform(-3, 3), y, (z + foot) / 2 - 20),
            (side + 4, y + 2, foot - 20),
            (e, 84 + 3 * i, sl.LOW + 80 + 5 * i),
            (e + 20, 120 + 9 * i, floor + 2 * (i % 3)),
            (e + 46, 230 + 8 * i, floor),
        ]
        k.lead(pts, 3.8, "ribbon", 10, 3)
    top = sl.z(2, "Q")
    for i in range(6):
        x = C1 + 24 + 7 * (i % 3)
        k.lead(
            [
                (sl.W[0] + 70 + 4 * i, 250, top - 6 + 5 * (i % 4)),
                (sl.W[0] + 40, 86, top - 20 + 6 * i),
                (x + 6, 84 + 7 * (i // 3), top - 80),
                (x + rng.uniform(-6, 8), 88 + 6 * (i // 3), z - 120),
                (x + rng.uniform(-10, 14), 86, foot),
                (x + 10 * (i % 3) - 26, 96, sl.LOW + 40),
                (x - 40 + 16 * (i % 3), 92 + 3 * i, floor),
            ],
            3.8,
            "ribbon",
            10,
            3,
        )
