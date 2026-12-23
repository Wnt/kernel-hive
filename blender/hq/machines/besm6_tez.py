"""The logic cards (TEZ) of the BESM-6 that are drawn out: cast frame with grooves for the guide pins, end with lamps and sockets, board with its
parts, connector. A card stands at x = 0 (its middle), front of its end at y = 0, foot at z = 0. Sources: besm6.sources.md, "Inside"."""

import math
import random

import bits
from inside import smooth
from machines import besm6_inside_layout as inn
from machines import besm6_layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

HW, TOP = lay.CARD_W / 2, lay.CARD_H


class Kit(bits.Kit):
    """Parts set by (u, v, w): u to the rear, v up, w out of the side with the parts; `other` stands them on the other side."""

    def __init__(self, arts):
        super().__init__(arts["inside"]["uv"], arts["inside"]["rects"])

    def on(self, u, v, w=0.0, turn=0.0, other=False):
        m = Matrix(((0, 0, 1, w), (1, 0, 0, u), (0, 1, 0, v), (0, 0, 0, 1)))
        if other:
            m = Matrix(((0, 0, -1, w), (-1, 0, 0, u), (0, 1, 0, v), (0, 0, 0, 1)))
        self.m = m @ Matrix.Rotation(math.radians(turn), 4, "Z")
        return self

    def bar(self, x0, x1, y0, y1, z0, z1, col, skip="", cols=None):
        """Box between two corners; `skip` leaves out faces nobody sees: f front, b back, l left, r right, t top, d underside."""
        n = self._add(
            [
                (x0, y0, z0),
                (x1, y0, z0),
                (x1, y1, z0),
                (x0, y1, z0),
                (x0, y0, z1),
                (x1, y0, z1),
                (x1, y1, z1),
                (x0, y1, z1),
            ]
        )
        for way, q in (
            ("f", (0, 1, 5, 4)),
            ("r", (1, 2, 6, 5)),
            ("b", (2, 3, 7, 6)),
            ("l", (3, 0, 4, 7)),
            ("t", (4, 5, 6, 7)),
            ("d", (3, 2, 1, 0)),
        ):
            if way not in skip:
                self.poly([n + i for i in q], (cols or {}).get(way, col))

    def fine(self, pts, r, col, n=4, per=3):
        self.wire(smooth(pts, per), r, col, n)


def rod(k, length, r, span, col, n=6, z=None):
    """Resistor or diode with bent leads, along the local x."""
    z = r + 1.0 if z is None else z
    keep, h = k.m, length / 2
    k.m = keep @ Matrix.Translation((0, 0, z))
    k.tube([(r * 0.6, -h), (r, -h + 0.7), (r, h - 0.7), (r * 0.6, h)], col, "x", n)
    k.m = keep
    for s in (-1, 1):
        k.wire([(s * h, 0, z), (s * (span / 2 - 0.3), 0, z * 0.9), (s * span / 2, 0, 0)], 0.3, "pin", 3)


def seen(k, name, r, z, n=12):
    """Round printed face looking up."""
    u0, v0, u1, v1 = k.rects[name][0]
    pts = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
    a = k._add([(r * x, r * y, z) for x, y in pts])
    k.poly(
        list(range(a, a + n)), [(u0 + (u1 - u0) * (0.5 + 0.5 * x), v0 + (v1 - v0) * (0.5 + 0.5 * y)) for x, y in pts]
    )


def can(k, u, v, black):
    """Transistor seated in a hole: flange and leads on this side, its bright top on the other."""
    col = "black" if black else "can"
    k.on(u, v, inn.FACE)
    k.tube([(5.8, 0.1), (5.8, 0.9, "black" if black else "canrim"), (4.7, 1.0), (4.6, 2.0), (3.8, 2.7)], col, "z", 12)
    seen(k, "base_black" if black else "base", 3.9, 2.75)
    for dx, dy, ex, ey in ((-0.8, 2.0, 2.5, 7.2), (0.8, 0, 8.2, 0.7), (-0.8, -2.0, 2.0, -7.4)):
        k.wire([(dx, dy, 2.6), (dx + ex * 0.45, dy + (ey - dy) * 0.4, 4.6), (ex, ey, 0.1)], 0.32, "pin", 3)
    k.on(u, v, inn.BACK, 0, True)
    k.tube([(4.9, 0), (4.9, 3.4), (4.5, 4.0)], "can", "z", 12)
    seen(k, "top", 4.5, 4.05)


def core(k, u, v, word):
    """Transformer: a brown cup on a pale foot."""
    k.on(u, v, inn.FACE)
    k.tube(
        [(5.9, 0), (6.1, 2.6, "core"), (6.6, 2.7, "core"), (6.6, 6.2, "core"), (6.1, 6.6, "core")], "corefoot", "z", 16
    )
    seen(k, "core" + word, 6.1, 6.65, 16)


def components(k, kind, detail):
    r = random.Random(3)
    for q, u, v, a, col in inn.PARTS[kind]:
        if q == "res":
            k.on(u, v, inn.FACE, a)
            wide = {"grey": 1.15, "black": 1.45, "red": 1.35}.get(col, 1.3)
            high = 2.2 if col in ("orange", "red") and a > 45 and kind == "u" else 0.9
            rod(
                k,
                6.0 if col == "grey" else 6.6,
                wide,
                10.5 + r.uniform(-0.5, 1),
                col,
                6 if detail else 5,
                min(wide + high, 3.6),
            )
        elif q in ("can", "black"):
            can(k, u, v, q == "black")
        elif q == "core":
            core(k, u, v, col)
        elif q == "tube":
            k.on(u, v, inn.FACE + 3.3)
            k.tube([(1.4, -9.5), (3.0, -9.0), (3.0, 9.0), (1.4, 9.5)], "tube", "x", 10)
            for s in (-1, 1):
                k.wire([(s * 9.4, 0, 0), (s * 12, 0, -0.3), (s * 12.6, 0, -3.2)], 0.4, "pin", 3)
        else:  # green capacitors: thin plates, on edge or lying
            k.on(u, v, inn.FACE + 0.8, a)
            if q == "flat":
                k.box(6.4, 1.7, 4.2, "leaf")
            else:
                k.box(6.2, 6.4, 1.8, "leaf", taper=0.3)
            for s in (-1, 1):
                k.wire([(s * 3, 0, 1), (s * 4.6, 0, 1.2), (s * 5.2, 0.4, -0.8)], 0.3, "pin", 3)


def boards(k, kind):
    """Board with its small front board; both faces printed."""
    u0, u1 = inn.BOARD[kind]
    v0, v1 = inn.V0, inn.V1
    a, b = inn.FACE, inn.BACK
    k.on(0, 0)
    k.quad([(u0, v0, a), (u1, v0, a), (u1, v1, a), (u0, v1, a)], "board_" + kind)
    k.quad([(u1, v0, b), (u0, v0, b), (u0, v1, b), (u1, v1, b)], "solder_" + kind)
    for p, q in (((u0, v0), (u0, v1)), ((u0, v1), (u1, v1)), ((u1, v1), (u1, v0)), ((u1, v0), (u0, v0))):
        n = k._add([(*p, b), (*p, a), (*q, a), (*q, b)])
        k.poly([n, n + 1, n + 2, n + 3], "boardedge")


def carriers(k):
    """The brown strips of the card marked УР that hold the transistors by their tops."""
    mid, tall = (inn.V0 + inn.V1) / 2, inn.V1 - inn.V0
    for (a, b), cans in ((inn.UR_CARRIER, range(8)), (inn.UR_REAR, inn.UR_FULL)):
        k.on((a + b) / 2, 0)
        k.box(b - a, tall - 2, 1.2, "carrier", 0, mid, 3.6, floor=True)
        for s in (-1, 1):
            k.box(1.0, tall - 2, 3.6, "carrier_lo", s * (b - a - 1) / 2, mid, 0)
        for i, v in enumerate(inn.UR_CANS):
            k.on((a + b) / 2, v, 4.8)
            if i in cans and a < 100:
                k.tube([(5.0, 0), (4.8, 0.9), (4.4, 1.3)], "can", "z", 14)
                seen(k, "top", 4.4, 1.34, 14)
            elif i in cans:
                k.tube([(5.4, 0), (5.4, 1.2), (4.3, 1.2)], "tube", "z", 14)
                seen(k, "base_black", 4.3, 1.25, 14)
            else:
                k.tube([(4.6, -0.02), (4.6, 0.08)], "void", "z", 14)
            for s in (-1, 1):
                k.on((a + b) / 2 + s * 5.4, v - 7.4, 4.8)
                k.tube([(1.0, 0), (1.0, 0.08)], "void", "z", 6)
    k.on(sum(inn.UR_INNER) / 2, 0)
    k.box(inn.UR_INNER[1] - inn.UR_INNER[0], tall - 8, 1.6, "carrier_lo", 0, mid, 0.1)


def frame(k, kind, detail):
    """Front bar, rails with the grooves, connector."""
    k.m = Matrix.Identity(4)
    g = inn.GROOVE / 2
    u0, v0, u1, v1 = k.rects["end_" + kind][0]

    def front(x0, x1, z0, z1):
        n = k._add([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)])
        spots = ((x0, z0), (x1, z0), (x1, z1), (x0, z1))
        k.poly(
            [n, n + 1, n + 2, n + 3],
            [(u0 + (u1 - u0) * (x + HW) / (2 * HW), v0 + (v1 - v0) * z / TOP) for x, z in spots],
        )

    front(-HW, HW, inn.LEDGE, TOP - inn.LEDGE)
    for x0, x1 in ((-HW, -g), (g, HW)):
        front(x0, x1, 0, inn.LEDGE)
        front(x0, x1, TOP - inn.LEDGE, TOP)
        k.bar(x0, x1, 0, inn.RAIL, 0, inn.LEDGE, "frame", "ft", {"d": "frame_lo"})
        k.bar(x0, x1, 0, inn.RAIL, TOP - inn.LEDGE, TOP, "frame", "fd", {"t": "frame_hi"})
    k.bar(-HW, HW, 0, inn.RAIL, inn.LEDGE, inn.RIM, "frame", "f", {"d": "frame_lo", "t": "frame_hi"})
    k.bar(-HW, HW, 0, inn.RAIL, TOP - inn.RIM, TOP - inn.LEDGE, "frame", "f", {"d": "frame_lo"})
    k.bar(-HW, HW, 0, inn.END, inn.RIM, TOP - inn.RIM, "frame", "ftd")
    # connector: a bar with a raised rib, its lugs towards the board and the pins at the rear
    a = inn.RAIL
    k.bar(-HW, HW, a - 1, inn.DEEP - 3.4, 4.2, TOP - 4.2, "brown", "", {"t": "brown_hi", "d": "brown_lo"})
    k.bar(-HW + 1.6, HW - 1.6, inn.DEEP - 3.4, inn.DEEP - 1, 6, TOP - 6, "brown_lo", "f")
    for i, v in enumerate(inn.CONTACTS):
        if inn.RIM + 1 < v < TOP - inn.RIM - 1:
            for x in (-3.4, 2.4):
                k.bar(x, x + 1, a - 8, a - 1, v - 0.8, v + 0.8, "solder", "b")
        if detail:
            for x in (-2, 2):
                k.bar(x - 0.35, x + 0.35, inn.DEEP - 1, inn.DEEP + 0.7, v - 0.35, v + 0.35, "gold", "f")


def lamps_and_jacks(k, kind):
    """Glass body of each lamp behind the end; milky sockets that stand out a little."""
    for i, v in enumerate(inn.LAMPS):
        if kind == "ur" and i == 1:
            continue
        k.m = Matrix.Translation((0, 0, v))
        k.tube(
            [
                (3.0, inn.END, "glass"),
                (3.0, 16, "glass"),
                (2.7, 16.5, "glass_lo"),
                (2.7, 23.5, "glass_lo"),
                (1.3, 24, "glass"),
                (1.3, 27.4, "glass"),
                (0.7, 28),
            ],
            "glass",
            "y",
            10,
        )
    for i, v in enumerate(inn.JACKS):
        n = 20
        pts = []
        for j in range(n):
            t = math.tau * (j + 0.5) / n
            pts.append((5.4 * math.cos(t), math.copysign(4.6, math.sin(t)) + 5.4 * math.sin(t)))
        k.m = Matrix.Translation((0, 0, v))
        a = k._add([(x, 0, z) for x, z in pts])
        b = k._add([(x * 0.93, -1.0, z * 0.96) for x, z in pts])
        for j in range(n):
            q = (j + 1) % n
            k.poly([a + j, a + q, b + q, b + j], "jack")
        u0, v0, u1, v1 = k.rects[f"jack{4 - i}"][0]
        k.poly(
            [b + j for j in range(n)],
            [(u0 + (u1 - u0) * (x * 0.93 + 5.5) / 11, v0 + (v1 - v0) * (z * 0.96 + 10) / 20) for x, z in pts],
        )
        k.bar(-3.4, 3.4, inn.END, inn.END + 3, -7, 7, "glass_lo", "f")


def pink_wires(k, kind, detail):
    """Thin pale leads from the sockets and lamps of the end over the board to the connector, and bare ones from its lugs to the board."""
    r = random.Random(12)
    k.on(0, 0)
    high, land = (5.7, 85) if kind == "ur" else (4.6, 76)  # over the carriers of the card marked УР
    ends = [v for v in inn.CONTACTS if inn.RIM + 2 < v < TOP - inn.RIM - 2]
    for i, v in enumerate(inn.JACKS):
        for j, dz in enumerate((3.6, 0, -3.6)):
            a = v + dz
            lane = v - 15.5 if j else v + 15.5
            lane = min(max(lane, inn.V0 + 3), inn.V1 - 3) + r.uniform(-1.5, 1.5)
            pts = [
                (inn.END + 2.6, a, 1.0),
                (inn.END + 11, a - 1.5, 3.2),
                (24 + 3 * j, (a + lane) / 2, 3.6),
                (38, lane, high),
                (66 + 4 * j, lane - r.uniform(-4, 4), high - 1.2 if kind == "u" else high),
            ]
            if (i + j) % 2 == 0:
                goal = min(ends, key=lambda e: abs(e - lane - r.uniform(-14, 14)))
                pts += [
                    (110, lane + r.uniform(-6, 6), high - 0.8),
                    (146, (lane + goal) / 2, high),
                    (162, goal, 4.6),
                    (inn.RAIL - 6, goal, 3.6),
                ]
            else:
                pts += [(land + 3 * j, lane + r.uniform(-3, 3), 0.2)]
            k.fine(pts, 0.5, "pink", 3, 3)
    u1 = inn.BOARD[kind][1]
    for v in ends:
        for w, x in ((inn.FACE, 2.9), (inn.BACK, -2.9)) if detail else ((inn.FACE, 2.9),):
            e = v + r.uniform(-2.5, 2.5)
            k.wire([(inn.RAIL - 5, v, x), ((u1 + inn.RAIL - 6) / 2, (v + e) / 2, x), (u1 - 3, e, w)], 0.42, "pin", 3)


def card(name, arts, mat, kind, detail, at):
    """One card; `detail` for the one shown by itself. The others leave out what only shows from behind."""
    k = Kit(arts)
    frame(k, kind, detail)
    boards(k, kind)
    components(k, kind, detail)
    if kind == "ur":
        carriers(k)
    lamps_and_jacks(k, kind)
    pink_wires(k, kind, detail)
    ob = k.make("bits_" + name, mat)
    for v in ob.data.vertices:
        v.co.x, v.co.y, v.co.z = (a + b for a, b in zip(v.co, at, strict=True))
    return ob
