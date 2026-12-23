"""Small parts of the opened KC 85/4, shared by kc85_boards.py, kc85_upper.py and kc85_psu.py.

ESTIMATED  the heights of the parts above the boards."""

import math

import bits
import geo
import pipeline as pl
from machines import kc85_kbd as kbd
from machines import kc85_layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

ZM, ZU, T = lay.Z_MAIN, lay.Z_UP, lay.THICK
WIRES = {"r": "wred", "b": "wblue", "w": "wwhite", "k": "wblack", "g": "wgreen", "n": "wbrown"}


# --- small parts; origin on the board ------------------------------------------------------------------------------


def resistor(k, spot, x0, y0, x1, y1, kind, up=0, r=1.15, z=0.0, hang=False):
    """Between two holes; `spot` turns board pixels into mm. `hang` puts it under the board."""
    (ax, ay), (bx, by) = spot(x0, y0), spot(x1, y1)
    span = math.hypot(bx - ax, by - ay)
    k.at((ax + bx) / 2, (ay + by) / 2, z, math.degrees(math.atan2(by - ay, bx - ax)) + 180 * hang, 180 * hang)
    body = min(6.6, span - 4)
    h = up + r + 0.4
    k.tube_at(
        h,
        [
            (r * 0.75, -body / 2),
            (r, -body / 2 + 0.8),
            (r * 0.9, -body / 2 + 1.6),
            (r * 0.9, body / 2 - 1.6),
            (r, body / 2 - 0.8),
            (r * 0.75, body / 2),
        ],
        f"res_{kind}",
    )
    for s in (-1, 1):
        k.wire(
            [(s * body * 0.48, 0, h), (s * (span / 2 - 0.5), 0, h), (s * span / 2, 0, up * 0.7 - 0.2)], 0.3, "pin", 3
        )


def reach(gap, h):
    """Degrees that a plate of height h may lean over a gap."""
    return math.degrees(math.asin(max(0, min(0.5, gap / h))))


class Kit(bits.Kit):
    def tube_at(self, z, prof, strip):
        keep = self.m
        self.m = keep @ Matrix.Translation((0, 0, z))
        self.tube(prof, "bodyb", "x", 7, strip)
        self.m = keep

    def lead(self, pts, r, col, n=6, per=3):
        """Insulated wire that bends in curves through the points."""
        self.wire(kbd.smooth(pts, per), r, col, n)

    def flag(self, i, w=5.6, h=6.4, room=(9, 9)):
        """Red varnished ceramic plate on two legs along y, leaning; `i` varies it. `room`: mm free to its left and right."""
        keep = self.m
        lean, turn = ((12, -8), (-14, 10), (30, 4), (-24, -12), (8, 18))[i % 5]
        if min(room) < 2.2:
            turn = max(-6, min(6, turn))
        foot = 0.8 + w / 2 * math.sin(math.radians(abs(turn)))
        lean = max(-reach(room[0] - foot, h), min(reach(room[1] - foot, h), lean))
        for s in (-1, 1):
            self.wire([(0, s * 2.5, -0.2), (0, s * 2.2, 2.2)], 0.28, "pin", 3)
        self.m = (
            keep
            @ Matrix.Translation((0, 0, 1.8))
            @ Matrix.Rotation(math.radians(turn), 4, "Z")
            @ Matrix.Rotation(math.radians(lean), 4, "Y")
        )
        self.box(1.2, w, h, "redcap", floor=True, taper=0.25)
        self.m = keep

    def drop(self, col="bluecap", d=5.2, th=2.4):
        """Dipped capacitor standing on two legs along y."""
        for s in (-1, 1):
            self.wire([(0, s * 2.6, -0.2), (0, s * 1.6, 1.8)], 0.28, "pin", 3)
        keep = self.m
        self.m = keep @ Matrix.Translation((0, 0, 1.4 + d / 2))
        r = d / 2
        self.tube([(r * 0.6, -th / 2), (r * 0.95, -th / 4), (r * 0.95, th / 4), (r * 0.6, th / 2)], col, "x", 9)
        self.m = keep

    def to92(self):
        for i in (-1, 0, 1):
            self.wire([(0, i * 1.8, -0.2), (0, i * 1.0, 2.2)], 0.25, "pin", 3)
        self.box(3.4, 4.4, 4.6, "transistor", z=2.0, floor=True, taper=0.3)

    def lying(self, d, ln, strip, end="tin", legs=5.0):
        """Capacitor lying along y with a wire at both ends."""
        r = d / 2
        keep = self.m
        self.m = (
            keep
            @ Matrix.Translation((0, 0, r + 0.3))
            @ Matrix.Rotation(math.radians(-90), 4, "Z")
            @ Matrix.Rotation(math.radians(90), 4, "X")
        )
        h = ln / 2
        self.tube(
            [
                (r * 0.9, -h),
                (r, -h + 0.6),
                (r, -h + 3),
                (r * 0.94, -h + 3.6),
                (r, -h + 4.2),
                (r, h - 0.6),
                (r * 0.9, h, end),
            ],
            "canblue",
            "x",
            20,
            strip,
        )
        self.m = keep
        for s in (-1, 1):
            self.wire(
                [(0, s * h, r + 0.3), (0, s * (h + legs - 1), r + 0.3), (0, s * (h + legs), -0.2)], 0.45, "pin", 5
            )

    def ring_choke(self, seed, colours):
        """Grey ferrite ring lying flat, wound with a bundle of coloured wires."""
        r0, r1, h, n = 4.4, 7.6, 5.6, 20
        for a, b, zz in ((r0, r1, h), (r1, r0, 0.8)):
            for i in range(n):
                p = [
                    (q * math.cos(2 * math.pi * j / n), q * math.sin(2 * math.pi * j / n), zz)
                    for q, j in ((a, i), (b, i), (b, i + 1), (a, i + 1))
                ]
                self.poly([self._add(p) + j for j in range(4)], "ring")
        for q, flip in ((r1, 1), (r0, -1)):
            for i in range(n):
                p = [
                    (q * math.cos(2 * math.pi * j / n), q * math.sin(2 * math.pi * j / n), z)
                    for j, z in ((i, 0.8), (i + 1, 0.8), (i + 1, h), (i, h))
                ][::flip]
                self.poly([self._add(p) + j for j in range(4)], "ring")
        m = 26
        for i in range(m):
            t = math.radians(-60) + 2 * math.pi * 0.86 * i / m
            skew = 0.16 + 0.1 * ((i * seed) % 3 - 1)
            pts = []
            for rr, z, d in (
                (r1 + 0.9, 0.9, 0),
                (r1 + 1.1, h * 0.6, 0.35),
                (r1 - 0.2, h + 1.0, 0.55),
                (r0 + 0.2, h + 1.1, 0.85),
                (r0 - 1.0, h * 0.5, 1.0),
            ):
                a = t + skew * d
                pts.append((rr * math.cos(a), rr * math.sin(a), z + 0.25 * ((i * 5) % 3)))
            self.wire(pts, 0.62, WIRES[colours[(i * seed + i // 7) % len(colours)]], 4)
        for i in range(5):
            for s in (-1, 1):
                x = (i - 2) * 4.8
                a = math.atan2(s * 9, x)
                self.wire(
                    [(8 * math.cos(a), 8 * math.sin(a), 2.4), (x, s * 11, 2.6), (x, s * 12.4, -0.2)],
                    0.55,
                    WIRES[colours[(i + s) % len(colours)]],
                    4,
                )

    def network(self, ln, along):
        """Row of resistors in one yellow strip."""
        self.box(*((1.8, ln) if along else (ln, 1.8)), 5.2, "yellow", z=0.6, taper=0.4)

    def film(self, w, d, h, label, turned):
        self.box(w, d, h, "filmgrey", z=0.8, taper=0.2)
        a, b, z = w / 2 - 0.3, d / 2 - 0.3, 0.83 + h
        c = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
        self.quad(c[1:] + c[:1] if turned else c, label)


def header(k, x, y, z, up=1):
    """Two rows of 13 pins for a ribbon connector, on a white base."""
    k.at(x, y, z, 0, 0 if up > 0 else 180)
    k.box(39, 8.4, 2.6, "white")
    for i in range(13):
        for s in (-1, 1):
            k.box(0.6, 0.6, 6.0, "pin", (i - 6) * 2.5 - s * 0.6, s * 1.25, 2.4)


def board(name, pts, z0, z1, mat, top, low, edge):
    """Plate with its own picture: `top` and `low` turn (x, y) in mm into uv."""
    ob = geo.prism(name, pts, "z", z0, z1, mat)
    uv = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        way = top if f.normal.z > 0.5 else low if f.normal.z < -0.5 else None
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv[li].uv = way(c.x, c.y) if way else edge
    return ob
