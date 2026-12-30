"""Circuit boards inside the Apple IIe: main board and three cards, from the places in layout.py.
Case frame of case.py: x from the middle, y back from the front lip, z up from the desk.
"""

from machines.apple2e import layout as lay
from machines.ibm5160 import boards as ibm5160_boards
from machines.apple2e.inart import EDGE

FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))  # main board: a to the right, h to the rear
CARD = ibm5160_boards.CARD  # card: a to the rear, h up, parts to the right


class Kit(ibm5160_boards.Kit):
    def __init__(self, arts, origin=(0, 0, 0), axes=FLAT):
        super().__init__({"xt": arts["a2in"]}, origin, axes)

    def cable(self, pts, w, side, name="ribbon", n=5, t=0.8):
        """Flat cable through points; its width turns from one `side` to the next."""
        path = ibm5160_boards.smooth(pts, n)
        ways = ibm5160_boards.smooth(side, n)
        u0, v0, u1, v1 = self.rects[name][0]
        u, rows = (u0 + u1) / 2, []
        for i, p in enumerate(path):
            run = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            s = (ways[i] - run * ways[i].dot(run)).normalized()
            out = run.cross(s) * (t / 2)
            s = s * (w / 2)
            rows.append(self._add([p - s - out, p + s - out, p + s + out, p - s + out]))
        for a, b in zip(rows, rows[1:], strict=False):
            for i, va, vb in ((0, v0, v1), (1, v1, v1), (2, v1, v0), (3, v0, v0)):
                j = (i + 1) % 4
                self.poly([a + i, a + j, b + j, b + i], [(u, va), (u, vb), (u, vb), (u, va)])

    def strip(self, rows, name="ribbon", t=0.8):
        """Flat cable through given rows (plain edge, red edge, normal): the shape is exactly what the rows say."""
        u0, v0, u1, v1 = self.rects[name][0]
        u, n = (u0 + u1) / 2, []
        V = ibm5160_boards.geo.Vector
        rows = [tuple(V(q) for q in row) for row in rows]
        for a, b, o in rows:
            n.append(self._add([a - o * (t / 2), b - o * (t / 2), b + o * (t / 2), a + o * (t / 2)]))
        for (a, b, o), (a2, b2, _), i, j in zip(rows, rows[1:], n, n[1:], strict=False):
            flip = ((a2 + b2) - (a + b)).cross(b - a).dot(o) < 0
            for q, va, vb in ((0, v0, v1), (1, v1, v1), (2, v1, v0), (3, v0, v0)):
                p = (q + 1) % 4
                f, uv = [i + q, i + p, j + p, j + q], [(u, va), (u, vb), (u, vb), (u, va)]
                self.poly(f[::-1] if flip else f, uv[::-1] if flip else uv)


def sheet(k, b, pts):
    """The board itself, 1.6 mm thick, printed on both sides; its component side is at z = 0."""
    for z, name in ((0.0, b.name), (-1.6, b.name + "_b")):
        k.at()
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (1 - x / b.w if z else x / b.w), v0 + (v1 - v0) * y / b.h) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx[::-1] if z else idx, uv[::-1] if z else uv)
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], EDGE[b.name])


def chips(k, b, part=None):
    """The chips that come out as `part`; None: everything soldered, and the open sockets of the others."""
    for d in b.dips:
        a, h, n, wide, turn, label, kind, socket = d
        mine = b.part.get((a, h))
        k.at(a, h, 0, turn)
        z = 0.0
        if socket:
            z = 3.6
            if part is None:
                k.box(wide + 2.2, n * 1.27 + 0.6, 3.6, "socket")
                if mine:
                    k.label(f"empty{n}", wide + 2.2, n * 1.27 + 0.6, z=3.62)
        if mine == part:
            k.dip(n, wide, f"ic:{label}:{n}:{kind}", False, z)


def pins(k, n, rows, pitch=2.54, tall=8.6, col="gold"):
    for i in range(n):
        for y in rows:
            k.box(0.64, 0.64, tall, col, x=(i - (n - 1) / 2) * pitch, y=y)


AXIAL = {"resistor": (6.2, 1.2, 10.2, "resistor", 6), "yellow": (5.0, 1.35, 8.0, "yellow", 6), "green": (5.0, 1.25, 8.0, "green", 6), "black": (12.0, 2.5, 17.0, "capblack", 10),
         "power": (15.0, 2.7, 22.0, "powerr", 8), "coil": (7.0, 1.9, 10.5, "coil", 8), "bluecan": (13.0, 3.1, 26.0, "bluecan", 10)}  # fmt: skip


def small(k, b):
    for kind, a, h, turn, kw in b.bits:
        k.at(a, h, 0, turn)
        if kind in AXIAL:
            ln, r, span, col, n = AXIAL[kind]
            k.axial(ln, r, span, col, n=n)
            if kind == "resistor":
                for x, c in ((-1.4, "powerr"), (-0.2, "redbrown"), (1.0, "black")):
                    k.at(a, h, 1.55, turn).tube([(1.24, x), (1.24, x + 0.5)], c, "x", 6)
        elif kind == "disc":
            k.disc(6.4, 25, 2.2)
        elif kind == "orange":
            w, th, tall = kw.get("size", (6.0, 2.6, 5.0))
            for s in (-1, 1):
                k.wire([(s * w * 0.42, 0, -0.2), (s * w * 0.27, 0, 1.4)], 0.3)
            k.box(w, th, tall, "orange", z=1.0, taper=min(0.4, th * 0.2))
        elif kind == "mica":
            k.box(9.0, 4.2, 9.0, "mica", z=0.8, taper=0.6)
        elif kind == "ferrite":
            k.axial(9.0, 3.2, 14.0, "ferrite", n=12)
        elif kind == "transistor":
            k.box(4.6, 3.6, 5.0, "transistor", z=1.8, taper=0.2)
            for x in (-1.3, 0, 1.3):
                k.box(0.45, 0.45, 2.0, "pin", x=x)
        elif kind == "led":
            for s in (-1, 1):
                k.box(0.5, 0.5, 2.4, "pin", x=s * 1.27)
            k.tube([(2.7, 2.0), (2.7, 2.9), (2.4, 3.0), (2.4, 6.6), (1.7, 8.0), (0.7, 8.6)], "led", "z", 10)
        elif kind == "crystal":
            k.box(13.0, 10.6, 4.4, "crystal", z=0.6, taper=0.7)
        elif kind == "sip":
            k.box(25.4, 2.6, 8.4, "sip", z=1.0, taper=0.2)
            pins(k, 10, (0,), tall=1.2, col="pin")
        elif kind == "game":
            k.box(11.0, 24.0, 5.2, "ivory")
            for s in (-1, 1):
                k.at(a, h + s * 7.6, 5.22).tube([(1.3, 0), (1.3, 0.05)], "holes", "z", 10)
                for i in range(8):
                    k.at(a + s * 3.8, h - 8.9 + 2.54 * i, 5.2).box(1.0, 1.1, 0.06, "holes")
        elif kind == "header":
            n = kw["n"]
            k.box(n * 2.54, 2.6, 3.0, kw["col"])
            k.box(n * 2.54, 1.0, 8.4, kw["col"], y=2.6)
            pins(k, n, (0,), tall=10.4)
        elif kind == "keys":  # shrouded header for the keyboard's flat cable
            k.box(41.0, 8.8, 1.6, "chip")
            for s in (-1, 1):
                k.box(41.0, 1.1, 9.0, "chip", y=s * 3.9)
                k.box(1.2, 6.8, 9.0, "chip", x=s * 19.9)
            pins(k, 13, (-1.27, 1.27), tall=7.6)
        elif kind == "plug":  # six pins for the power supply
            k.box(28.0, 10.0, 3.0, "black")
            pins(k, 6, (0,), 3.96, 11.0, "pin")
            for s in (-1, 1):
                k.box(1.4, 9.0, 13.0, "black", x=s * 13.3)
        elif kind == "speaker":
            pins(k, 2, (0,), tall=8.0, col="pin")
            k.box(5.6, 2.8, 2.5, "chip")
        elif kind == "drive":  # right-angle header, open to the parts side
            k.box(27.0, 8.6, 6.0, "chip", z=0.3)
            for y in (-1, 1):
                k.box(27.0, 0.9, 2.6, "chip", y=y * 3.85, z=6.3)
                k.box(0.9, 6.8, 2.6, "chip", x=y * 13.05, z=6.3)
            pins(k, 10, (-1.27, 1.27), tall=8.4)
        elif kind == "plug10":
            k.box(13.0, 5.4, 2.5, "chip")
            pins(k, 5, (-1.27, 1.27), tall=7.6)
        elif kind == "jumper":
            k.box(6.4, 6.4, 2.6, "chip")
            pins(k, 2, (-1.27, 1.27), tall=7.4)
            k.box(5.2, 2.5, 5.0, "black", y=1.27, z=2.7)


def main_board(m, arts, part=None):
    b = lay.main_board()
    k = Kit(arts, (lay.BX, lay.BY, lay.BZ))
    chips(k, b, part)
    if part is None:
        sheet(k, b, [(0, 0), (b.w - 5, 0), (b.w, 5), (b.w, b.h), (0, b.h)])
        small(k, b)
        for n in range(1, 8):
            k.at(lay.slot_a(n), lay.SLOT_H, 0).box(9.0, lay.SLOT_LEN, lay.SLOT_TALL, "socket", z=0.2)
            k.label("slot", 9.0, lay.SLOT_LEN, z=lay.SLOT_TALL + 0.22)
        k.at(*lay.AUX, 0).box(9.0, 84.0, lay.SLOT_TALL, "socket", z=0.2)
        k.label("aux", 9.0, 84.0, z=lay.SLOT_TALL + 0.22)
        for x, y in lay.HOLES[4:]:  # tips of the nylon stand-offs
            k.at(x, y, 0).tube([(2.4, 0), (2.4, 0.6), (1.9, 1.0), (0.7, 4.0)], "nylon", "z", 8)
        tops = lambda x, y, w, d, h, c: k.at(x - lay.BX, y - lay.BY, 0).box(w, d, h, c)  # noqa: E731
        tops(94.8, 429.5, 24, 16, 11, "chip")  # joystick socket's body, its pins bent down behind it
        for i in range(5):
            k.at(94.8 - lay.BX + (i - 2) * 2.77, 421.8 - lay.BY, 0).wire(
                [(0, 0, -0.2), (0, 0, 5), (0, 2, 6)], 0.4, "gold"
            )
        for x in (126.3, 116.0):
            tops(x, 430.0, 9.4, 11.6, 11.6, "chip")
        tops(140, 435.0, 6.4, 7.4, 2.0, "plate")
        k.at(140 - lay.BX, 430.0 - lay.BY, 0).wire([(0, 0, -0.2), (0, 0, 5), (0, 9, 6.3)], 0.9, "pin")
    return k.make("bits_board" if part is None else "bits_" + part, m["inside"])


def card(m, arts, name):
    b = lay.boards()[name]
    x, y = lay.CARD_AT[name]
    k = Kit(arts, (x + 0.8, y, lay.TIP), CARD)
    sheet(k, b, lay.outline(b))
    chips(k, b)
    small(k, b)
    return k.make("bits_" + name, m["inside"])


def at_card(name, a, h, z=0.0):
    """A place on a card in the case frame."""
    x, y = lay.CARD_AT[name]
    return x + 0.8 + z, y + a, lay.TIP + h
