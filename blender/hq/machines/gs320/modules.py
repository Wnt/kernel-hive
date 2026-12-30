"""What stands in a system box of the AlphaServer GS320 behind its cover plate: one quad building block (four processors, four memory
modules, directory, clock, power) on a backplane in the middle of the box, a second one behind it that is served from the rear.

Order of the slots from figures 3-5 and 3-6 of the service manual, SCALED; the modules from photos of the same ones in a GS80."""

import geo
import ports

from machines.gs320.inart import EXTRA, H, LABELS, W
from machines.onyx.shape import slab

U = 30.4  # one slot
FACE, BOARD = 22.0, 30.0  # depth behind the cover plate: front of the panel, start of the board
PLANE = 247.0
# kind, slots wide, side of its levers (-1 left)
FRONT = (
    (("blank", 2, 0), ("dir", 2, 1), ("cpu", 2, -1), ("mem", 2, 1), ("cpu", 2, -1), ("mem", 2, 1)),
    (
        ("blank", 3, 0),
        ("clock", 1, -1),
        ("mem", 2, -1),
        ("cpu", 2, 1),
        ("mem", 2, -1),
        ("cpu", 2, 1),
        ("psm", 1, -1),
        ("main", 2, 1),
        ("aux", 2, -1),
    ),
)
REAR = (
    (
        ("aux", 2, 1),
        ("main", 2, -1),
        ("psm", 1, -1),
        ("cpu", 2, -1),
        ("mem", 2, 1),
        ("cpu", 2, -1),
        ("mem", 2, 1),
        ("clock", 1, -1),
        ("port", 2, 1),
    ),
    (("mem", 2, -1), ("cpu", 2, 1), ("mem", 2, -1), ("cpu", 2, 1), ("dir", 2, -1), ("port", 1, -1)),
)
ROW = 125.0  # middle of a row above or below the middle rail


def slots(face):
    """(kind, middle x, middle z, slots wide, side) of every module, in the box's own frame."""
    out = []
    for z, row, x in zip(
        (ROW, -ROW), FRONT if face == "front" else REAR, (-258.4, -258.4 if face == "front" else -106.0), strict=True
    ):
        for kind, u, side in row:
            out.append((kind, x + u * U / 2, z, u, side))
            x += u * U
    return out


class Set:
    """Builds modules out of the materials m and the atlas art of gs320_inart."""

    def __init__(self, m, art):
        self.m, self.art = m, art

    def b(self, x0, x1, y0, y1, z0, z1, col, r=0.0):
        """Block in a plain colour of the atlas."""
        o = slab("i", x0, x1, y0, y1, z0, z1, self.m["inside"], r, 1)
        return self.dye(o, col)

    def dye(self, o, col):
        u, v = self.art["patch"][col]
        me = o.data
        for layer in me.uv_layers.values() if me.uv_layers else [me.uv_layers.new(name="art")]:
            for d in layer.data:
                d.uv = (u, v)
        me.uv_layers[0].name = "art"
        return o

    def pic(self, name, w, h, at, right, up):
        return geo.decal("p", w, h, at, right, up, self.m["inside"], self.art[name])

    def lever(self, x, end):
        """One of the two levers of a module: end = 1 above, -1 below."""
        z0, z1 = sorted((end * 29.0, end * 118.0))
        p = [
            self.b(x - 9.6, x + 9.6, 8, 21, z0, z1, "lever", 1.0),
            self.b(x - 5, x + 5, 5, 8, *sorted((end * 58, end * 72)), "module"),
            self.b(x - 12.6, x + 12.6, 12, 22, *sorted((end * 98, end * 104)), "black"),
        ]
        return [*p, self.pic("arrow", 11, 14, (x, 7.7, end * 46), (end, 0, 0), (0, 0, end))]

    def module(self, kind, cx, cz, u, side, deep=0):
        """deep 0: only its panel; 1: with the board behind; 2: with everything on the board."""
        w = u * U - 1.0
        h = w / 2
        if kind == "blank":
            return [self.b(cx - h, cx + h, FACE - 4, FACE - 2, cz - 119, cz + 119, "filler")]
        p = [self.b(-h, h, FACE, BOARD, -119, 119, "module", 1.0)]
        x = -h + U / 2 - 0.5
        for e in (-1, 1):
            p += self.lever(x, e)
        tab = (-1 if cz > 0 else 1) * (1 if side < 0 else -1)
        p.append(self.b(x - 5.5, x + 5.5, 7, 9, *sorted((tab * 106, tab * 117)), LABELS[kind][2]))
        p.append(
            self.pic(
                "l_" + kind,
                13 if u > 1 else 9,
                46 if u > 1 else 40,
                (h * 0.5 if u > 1 else x, FACE - 0.3, 0),
                (1, 0, 0),
                (0, 0, 1),
            )
        )
        if deep:
            p += self.board(kind, -h + 8, deep)
        if side > 0:  # levers at the right: the same module the other way up
            for o in p:
                geo.move(o, (0, 0, 0), (0, 180, 0))
        for o in p:
            geo.move(o, (cx, 0, cz))
        return p

    def board(self, kind, x, deep):
        """Board with its component side to +x. Along it z runs up; depth runs from the panel to the connectors."""
        if kind not in ("cpu", "mem", "dir", "psm", "clock"):
            return [self.b(x, x + 1.8, BOARD, BOARD + W, -H / 2, H / 2, "pcb")]
        mid = BOARD + W / 2
        p = [
            self.b(x, x + 1.6, BOARD, BOARD + W, -H / 2, H / 2, "dark" if kind in ("dir", "clock") else "pcb"),
            self.pic(kind, W, H, (x + 1.8, mid, 0), (0, 1, 0), (0, 0, 1)),
            self.pic(kind + "_back", W, H, (x - 0.2, mid, 0), (0, -1, 0), (0, 0, 1)),
        ]
        if deep < 2:
            return p
        t, y = x + 1.8, BOARD
        ends = ((-98, -4), (14, 106))
        if kind == "clock":
            p += [
                self.b(t, t + 11, y + W - 18, y + W + 4, -86, 86, "cream"),
                self.b(t, t + 14, y + W - 4, y + W + 8, -92, 92, "black"),
            ]
        else:
            for i, (a, b) in enumerate(ends):
                gold = i == (0 if kind != "psm" else 9)
                p += [
                    self.b(t, t + 11, y + W - 20, y + W + 3, a, b, "steel" if gold else "cream"),
                    self.b(t + 1, t + 10, y + W + 2.8, y + W + 3.4, a + 2, b - 2, "pins" if gold else "ivory"),
                ]
        return p + getattr(self, "on_" + kind, lambda t, y: [])(t, y)

    def fins(self, x0, y0, y1, z0, z1, up, base, n):
        """Heat sink with fins along z, the way the air goes."""
        p = [self.b(x0, x0 + base, y0, y1, z0, z1, "sink")]
        step = (y1 - y0 - 1.4) / (n - 1)
        for i in range(n):
            p.append(self.b(x0 + base, x0 + up, y0 + step * i, y0 + step * i + 1.4, z0, z1, "sink"))
        return p

    def on_cpu(self, t, y):
        p = self.fins(t + 5, y + 72, y + 178, -88, 14, 43, 9, 22) + self.fins(t + 3, y + 8, y + 74, 38, 108, 44, 6, 11)
        for dy in (-12, 12):  # the two nuts that press the processor down
            p.append(
                self.dye(
                    geo.cylinder("nut", 7, t + 20, t + 50, "x", self.m["inside"], (y + 125 + dy, -37), 12), "steel"
                )
            )
        for a, z, r, h in ((92, 84, 5, 16), (84, 106, 4, 10)):
            p.append(self.dye(geo.cylinder("cap", r, t, t + h, "x", self.m["inside"], (y + a, z), 10), "tape"))
        return [
            *p,
            self.b(t, t + 3, y + 112, y + 128, 37, 59, "sinkdark"),
            self.b(t, t + 3, y + 142, y + 158, 37, 59, "sinkdark"),
            self.b(t, t + 9, y + 176, y + 184, 40, 82, "tape"),
        ]

    def disc(self, t, a, z, r=24.0, up=30.0):
        """Round black heat sink, a stack of thin rings."""
        c, x = ports.circle, self.m["inside"]
        o = geo.loft(
            "disc",
            [
                geo.yz([(a + p, z + q) for p, q in c(k, 18)], t + h)
                for k, h in (
                    (r * 0.6, 0),
                    (r * 0.6, 6),
                    (r, 6),
                    (r, 12),
                    (r * 0.9, 12.4),
                    (r * 0.9, 14),
                    (r, 14.4),
                    (r, 20),
                    (r * 0.9, 20.4),
                    (r * 0.9, 22),
                    (r, 22.4),
                    (r, up),
                )
            ],
            x,
        )
        return [self.dye(o, "disc"), self.dye(geo.cylinder("hole", 3, t + up, t + up + 0.3, "x", x, (a, z), 8), "void")]

    def stick(self, t, a, z0=-27.0, col="dimm", tall=38.0):
        """Memory module on edge, 133 mm along z."""
        z1 = z0 + 133
        return [
            self.b(t + 5, t + 5 + tall, a - 0.7, a + 0.7, z0, z1, col),
            self.pic("dimm", 133, tall, (t + 5 + tall / 2, a - 0.95, z0 + 66.5), (0, 0, 1), (1, 0, 0)),
            self.pic("dimm", 133, tall, (t + 5 + tall / 2, a + 0.95, z0 + 66.5), (0, 0, -1), (1, 0, 0)),
        ]

    def seats(self, t, ys):
        return [self.b(t, t + 7, a - 3.2, a + 3.2, -34, 113, "black") for a in ys]

    def spots(self, kind):
        """Depths of the memory modules on a board."""
        return [BOARD + 18 + 14.4 * i for i in range(8 if kind == "mem" else 5)]

    def on_mem(self, t, y, kind="mem"):
        ys = self.spots(kind)
        p = self.seats(t, ys) + [o for a in ys[: -2 if kind == "mem" else None] for o in self.stick(t, a)]
        for z in (-34, 24, 82) if kind == "mem" else (2, 62):
            p += self.disc(t, y + 162, z)
        for i in range(3):  # small upright regulators
            a = y + 136 + 14 * i
            p += [
                self.b(t, t + 24, a, a + 1.4, -114, -76, "pcb"),
                self.b(t + 3, t + 22, a + 1.4, a + 4, -110, -80, "sink"),
            ]
        return p

    def on_dir(self, t, y):
        return self.on_mem(t, y, "dir")

    def on_psm(self, t, y):
        return [
            self.b(t, t + 14, y + 10, y + 26, -112, -76, "black"),
            self.b(t, t + 13, y + 34, y + 54, -112, -74, "black"),
            self.b(t, t + 13, y + 60, y + 84, -112, -74, "black"),
            self.b(t, t + 9, y + 4, y + 14, -40, -32, "red"),
        ]

    def on_clock(self, t, y):
        return [
            self.b(t, t + 6, y + a - 9, y + a + 9, z - 18, z + 18, "sinkdark")
            for a, z in ((156, 71), (138, -41), (168, 17), (174, -41))
        ]

    def rails(self, face):
        """Middle rail with its slot marks, the slotted lips above and below."""
        p = [
            self.b(-262, 262, 3, 16, -3.6, 3.6, "tape"),
            self.b(-262, 262, 6, 9, 245, 247, "tape"),
            self.b(-262, 262, 6, 9, -247, -245, "tape"),
        ]
        for kind, cx, cz, u, side in slots(face):
            if kind != "blank":
                x = cx + side * (u - 1) * U / 2
                p.append(
                    self.b(
                        x - 4, x + 4, 2.6, 3, *sorted((0.4 if cz > 0 else -0.4, 3 if cz > 0 else -3)), LABELS[kind][2]
                    )
                )
        return p

    def cage(self):
        """Inside of the box that is emptied: backplane with connectors and round sinks, black guides, perforated middle floor."""
        y = PLANE
        p = [
            self.b(-262, 262, y, y + 3, -244, 244, "dark"),
            self.pic("plane", 500, 480, (0, y - 0.2, 0), (1, 0, 0), (0, 0, 1)),
        ]
        for kind, cx, cz, u, side in slots("front"):
            if kind == "blank":
                continue
            x = cx + side * (u * U / 2 - 13)
            for a, b in ((-98, -4), (14, 106)):
                p += [
                    self.b(x - 7, x + 7, y - 9, y, cz + a, cz + b, "cream"),
                    self.pic("pinfield", 13, b - a - 2, (x, y - 9.2, cz + (a + b) / 2), (1, 0, 0), (0, 0, 1)),
                ]
            for z in (cz - 116, cz + 116):
                p.append(self.b(x - 3, x + 3, BOARD + 8, y - 12, z - 2.5, z + 2.5, "black"))
        c = ports.circle
        for x, z in ((-106, 180), (-106, 78), (15, 180), (15, 78), (-106, -70), (-106, -172), (15, -70), (15, -172)):
            o = ports.turned(
                "disc", [(c(23, 18), y), (c(23, 18), y - 24), (c(20, 18), y - 25)], self.m["inside"], x, z, False, True
            )
            p.append(self.dye(o, "disc"))
        return p


__all__ = ["EXTRA", "FACE", "Set", "slots"]
