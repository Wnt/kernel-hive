"""The left bay of the PDP-7 from within: mounting panels with their wiring side to the front, FLIP CHIP modules to the rear, flat cables,
and one B210 with all its parts. Every part is one bits.Kit mesh on the sheet of pdp7_inside_art.py. Sources: pdp7.sources.md, "Inside"."""

import math
import random

import bits
import inside
from machines import pdp7_inside_art as art
from machines import pdp7_inside_layout as lay

GRID = 16  # positions are rounded to 1/16 mm, which packs better


class Kit(bits.Kit):
    def __init__(self, arts):
        super().__init__(arts["inside"]["uv"], arts["inside"]["rects"])

    def bar(self, x0, x1, y0, y1, z0, z1, col, sides="fblrtu", pics=None):
        """Upright box by its six planes; f is the front (-y), b the rear, l and r -x and +x, t and u top and underside. `pics`: {side: picture}."""
        c = {
            "f": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
            "b": ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
            "l": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),
            "r": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
            "t": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
            "u": ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)),
        }
        for s in sides:
            if pics and s in pics:
                self.quad(c[s], pics[s])
            else:
                n = self._add(c[s])
                self.poly([n, n + 1, n + 2, n + 3], col)

    def round(self, at, axis, prof, col, n=12):
        """Turned part along a world axis, standing at `at`."""
        keep = self.m
        self.at(*at)
        self.tube(prof if prof[0][1] < prof[-1][1] else prof[::-1], col, axis, n)
        self.m = keep

    def strip(self, pts, wide, pic):
        """Flat cable along (x, y, z of its middle) points, standing on edge."""
        for a, b in zip(pts, pts[1:], strict=False):
            for p, q in ((a, b), (b, a)):
                self.quad(
                    [
                        (p[0], p[1], p[2] - wide),
                        (q[0], q[1], q[2] - wide),
                        (q[0], q[1], q[2] + wide),
                        (p[0], p[1], p[2] + wide),
                    ],
                    pic,
                )

    def done(self, name, mat, angle=40):
        self.v = [bits.Vector([round(c * GRID) / GRID for c in v]) for v in self.v]
        return [self.make("bits_" + name, mat, angle)]


def handle(k, x, z, typ, y=lay.BOARD_Y + lay.LONG, colour=None):
    """Moulded handle: a blade in line with the board and a flag across the slot with the type number (video frames of no. 129)."""
    c = colour or art.SERIES[typ[0]]
    top, low = z + lay.SINGLE / 2, z - lay.SINGLE / 2
    k.bar(x - 1.4, x + 1.4, y - 6, y + 20, low, top, c, "blrtu")
    if colour:
        return
    f1, f0 = top - 20.5, top - 47.5
    k.bar(x - 11.0, x + 1.4, y + 18, y + 20.6, f0, f1, c, "fblrtu")
    m = (f0 + f1) / 2 + 2
    k.quad(
        [
            (x + 0.5, y + 20.7, m - 2.2),
            (x - 10.1, y + 20.7, m - 2.2),
            (x - 10.1, y + 20.7, m + 2.2),
            (x + 0.5, y + 20.7, m + 2.2),
        ],
        "t_" + typ,
    )


def module(k, n, z, typ):
    x, y = lay.slot(n), lay.BOARD_Y
    pics = {"l": f"parts_{(n * 7 + round(z)) % 3}", "r": "solder_0"}
    k.bar(x - 0.8, x + 0.8, y, y + lay.LONG, z - 31, z + 31, "edge", "lrtu", pics)
    handle(k, x, z, typ, colour="hwhite" if typ in lay.CABLED else None)


def rows(k, table, skip=()):
    for name, (p, low, types) in table.items():
        for i, t in enumerate(types):
            if t and (name, i + 1) not in skip:
                module(k, i + 1, lay.row_z(p, low), t)


def wide(k, skip=()):
    """The B210 of the link and the accumulator that stay in the rack."""
    for p, n in lay.WIDE:
        if (p, n) in skip:
            continue
        x, y, z = lay.slot(n), lay.BOARD_Y, lay.panel_top(p) - lay.PANEL / 2
        k.bar(
            x - 0.8,
            x + 0.8,
            y,
            y + lay.LONG,
            z - 65.9,
            z + 65.9,
            "edge",
            "lrtu",
            {"l": "b210_parts", "r": "b210_solder"},
        )
        for s in (1, -1):
            handle(k, x, z + s * 34.7, "B210")


def panels(k, table_rows, stack=False):
    """Mounting panels from the front: frame, end plate with its four switches, connector blocks with their wiring."""
    for p in table_rows:
        z1 = lay.panel_top(p)
        z0 = z1 - lay.PANEL
        for a, b in ((z1 - 5, z1 - 0.4), (z0 + 0.4, z0 + 5)):
            k.bar(lay.RX0, lay.RX1, 30, lay.WIRE_Y + 4, a, b, "block", "fbtu")
        k.bar(
            lay.MX,
            lay.RX1,
            lay.WIRE_Y,
            lay.BLOCK_Y,
            z0 + 5,
            z1 - 5,
            "block",
            "fblr",
            {"f": "wires_m" if p < 4 else "wires_a" if p % 2 else "wires_b", "b": "sockets"},
        )
        k.bar(lay.RX0, lay.MX - 2, 25, 28, z0 + 0.4, z1 - 0.4, "endplate", "fblrtu")
        k.bar(lay.MX - 5, lay.MX - 2, 28, lay.BLOCK_Y, z0 + 0.4, z1 - 0.4, "endplate", "lr")
        for i in range(4):  # normal or marginal voltage, two for each row; all down, as in service
            x, z = lay.RX0 + 23, z1 - 24 - 28.5 * i
            k.round((x, 25, z), "y", [(4.6, 0), (4.6, -1.6), (2.6, -2.0)][::-1], "chrome", 8)
            k.wire([(x, 24, z), (x, 21.4, z - 6)], 1.6, "chrome", 5)
        for i, c in enumerate(("wo", "wr", "wk", "wb", "wg")):  # colour-coded power connector behind the end plate
            k.bar(lay.RX0 + 10, lay.RX0 + 24, 28, 40, z0 + 24 + i * 18, z0 + 38 + i * 18, c, "blrtu")


def buses(k):
    """Bare bus bars of the processor, as DEC's drawing lists them; the memory gets the three supply buses only."""
    rows_ = [(p, low, lay.BUS[n]) for n, (p, low, _) in lay.PROCESSOR.items()]
    rows_ += [(p, low, (("ABC", 1, 32),)) for p, low, _ in lay.MEMORY.values()]
    for p, low, sets in rows_:
        z = lay.row_z(p, low)
        for names, a, b in sets:
            for c in names:
                i = lay.PINS.index(c)
                (xa, dz), (xb, _) = lay.pin(a, i), lay.pin(b, i)
                k.bar(xa - 1, xb + 1, 34.6, 35.4, z + dz - 0.4, z + dz + 0.4, "tin", "ftu")


def loose(k, count=85):
    """Wires that stand off the mat, and laced bundles between the rows."""
    r = random.Random(7)
    yellow = ("wy", "wy", "wy", "wy", "wy", "wy", "wy", "ww", "wgr", "wo")
    for p in (0, *range(3, 10)):
        cols = yellow if p > 3 else ("tin", "tin", "tin", "wgr", "wk")
        for _ in range(count):
            low, n, i = r.randrange(2), r.randint(1, 32), r.randrange(18)
            m = min(32, max(1, n + round(r.gauss(0, 2))))
            low2, j = (low, r.randrange(18)) if r.random() < 0.4 else (1 - low, r.randrange(18))
            (xa, za), (xb, zb) = lay.pin(n, i), lay.pin(m, j)
            if abs(xa - xb) + abs(za - zb) < 12:
                continue
            a, b = (xa, 38, lay.row_z(p, low) + za), (xb, 38, lay.row_z(p, low2) + zb)
            y = r.uniform(28, 33)
            k.wire(
                [
                    a,
                    (a[0] + (b[0] - a[0]) * 0.2, y, a[2] + (b[2] - a[2]) * 0.3),
                    (a[0] + (b[0] - a[0]) * 0.8, y, a[2] + (b[2] - a[2]) * 0.7),
                    b,
                ],
                0.55,
                r.choice(cols),
                3,
            )
        # flat bundles along the panel, in the middle and over the joint with the next one
        for z, wires in ((lay.panel_top(p) - lay.PANEL / 2, 3), (lay.panel_top(p) - lay.PANEL + (0 if p < 9 and p > 3 else 7), 4)):
            for q in range(wires):
                a, b = r.randint(1, 5), r.randint(24, 32)
                h = z + (q - 1.5) * 2.3
                k.wire(
                    [(lay.slot(a), 37, h), (lay.slot(a) + 6, 29.5, h), (lay.slot(b) - 6, 29.5, h), (lay.slot(b), 37, h)],
                    1.1,
                    "wy" if p > 3 else "tin",
                    4,
                )


def cables(k):
    """Flat cables from the connector modules to the trunk at the nearer side (their colour: video frames of no. 129), and the trunks."""
    left, right = lay.RX0 + 20, lay.RX1 - 1
    ends = {left: [], right: []}
    for table in (lay.MEMORY, lay.PROCESSOR):
        for p, low, types in table.values():
            z = lay.row_z(p, low)
            for i, t in enumerate(types):
                if t not in lay.CABLED:
                    continue
                n, x = i + 1, lay.slot(i + 1)
                to = left if n <= 16 else right
                s = 1 if to > x else -1
                lane = 207 + ((n if n <= 16 else 33 - n) % 12) * 2.2
                y = lay.BOARD_Y + lay.LONG + 19
                drop = 3 + (n * 5) % 11  # each cable sags its own way
                near = to - s * 9
                pts = [(x, y, z), (x + s, lane - 3, z - 1), (x + s * 7, lane, z - drop * 0.5)]
                if abs(near - x) > 60:
                    pts.append(((x + near) / 2, lane + 2, z - drop))
                k.strip([*pts, (near, lane, z - drop), (to - s * 2, 234, z - drop - 6)], 20, "ribbon")
                k.bar(x - 1.9, x + 1.9, y - 9, y + 2.5, z - 22, z + 22, "hwhite", "blrtu")
                ends[to].append(z)
    for x, zs in ends.items():
        z1, z0 = max(zs) + 24, 256
        path = [(x + 2.5 * math.sin(i * 1.7), 238 + 2 * math.sin(i * 2.3), z1 + (z0 - z1) * i / 8) for i in range(9)]
        if x == left:  # below the racks the left trunk crosses to the middle bay
            path += [
                (left + 12, 238, 250),
                (left + 60, 240, 244),
                (left + 250, 240, 240),
                (right - 30, 239, 246),
                (lay.X1 - 2, 238, 250),
            ]
        else:
            path[-1] = (x, 238, z0 + 14)
        path = inside.smooth(path, 2)
        k.wire(path, 11, "sleeve", 8)
        for i in range(2, len(path) - 2, 3):
            (xa, ya, za), (xb, yb, zb) = path[i], path[i + 1]
            f = 5 / math.dist(path[i], path[i + 1])
            k.wire([path[i], (xa + (xb - xa) * f, ya + (yb - ya) * f, za + (zb - za) * f)], 11.7, "lace", 8)
    # power leads down the end plates
    for i, c in enumerate(("wo", "wr", "wk", "wb", "wg")):
        x = lay.RX0 + 7 + i * 3.4
        k.wire(
            [
                (x, 46, lay.TOP - 20),
                (x, 46, 262),
                (x + 20, 290, 262),
                (lay.RX0 + 60 + i * 54, 316, 238),
                (lay.RX0 + 60 + i * 54, 320, 228),
            ],
            1.5,
            c,
            5,
        )


# --- the B210 with its parts ---------------------------------------------------


def b210(k, n):
    x, y, z = lay.slot(n), lay.BOARD_Y, lay.panel_top(7) - lay.PANEL / 2
    top = z + 65.9

    def px(a, b):
        """Pixel of the photograph -> (y, z)."""
        return y + (b - lay.BY) * lay.BS, top - (a - lay.BX) * lay.BS

    # outline with the slot between the two groups of contacts and the steps beside them
    (a0, a1), (b0, b1) = lay.FINGERS
    e = y + lay.LONG
    pts = [(e, top), (px(0, 245)[0], top)]
    pts += [
        px(a0, 245),
        px(a0, 40),
        px(a1 + 14, 40),
        px(a1 + 14, 275),
        px(a1 + 40, 275),
        px(a1 + 40, 242),
        px(b0, 242),
        px(b0, 40),
        px(b1, 40),
        px(b1, 268),
    ]
    low = z - 65.9
    pts += [(pts[-1][0], low), (e, low)]
    for side, pic in ((-1, "b210_parts"), (1, "b210_solder")):
        u0, v0, u1, v1 = k.rects[pic][0]
        idx = k._add([(x + side * 0.8, a, b) for a, b in pts])
        uv = []
        for a, b in pts:
            t = (a - y) / lay.LONG
            uv.append((u0 + (u1 - u0) * (1 - t if side < 0 else t), v0 + (v1 - v0) * (b - low) / lay.DOUBLE))
        ring = list(range(len(pts)))
        ring = ring if side > 0 else ring[::-1]  # the outline runs anticlockwise seen from +x
        k.poly([idx + i for i in ring], [uv[i] for i in ring])
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1], strict=True):
        i = k._add([(x - 0.8, a, b), (x - 0.8, c, d), (x + 0.8, c, d), (x + 0.8, a, b)])
        k.poly([i, i + 1, i + 2, i + 3], "edge")
    for s in (1, -1):
        handle(k, x, z + s * 34.7, "B210")
        for q in (-25.3, 25.3):  # eyelets that hold the handle
            for w in (-1, 1):
                k.round(
                    (x + w * 1.4, e - 2.5, z + s * 34.7 + q),
                    "x",
                    sorted([(2.4, 0.0), (2.2, w * 0.7)], key=lambda v: v[1]),
                    "tin",
                    10,
                )
    base = bits.Matrix(((0, 0, -1, x - 0.8), (0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))
    for kind, spots in lay.B210.items():
        for a, b in spots:
            q, w = px(a, b)
            k.m = base @ bits.Matrix.Translation((-w, -q, 0))
            if kind.endswith("_v"):
                k.m = k.m @ bits.Matrix.Rotation(math.pi / 2, 4, "Z")
            PARTS[kind.split("_")[0]](k, kind)
    k.m = bits.Matrix.Identity(4)


def lying(k, half, r, col, bands=(), n=8, span=5.4):
    """Part lying on the board along x with straight leads; `bands`: (place, colour)."""
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((0, 0, r + 0.3))
    prof, at = [(r * 0.7, -half)], -half + 0.4
    for q, c in bands:
        prof += [(r, at), (r, q - 0.35, c)]
        at = q + 0.35
    prof += [(r, at), (r, half - 0.4), (r * 0.7, half)]
    k.tube(prof, col, "x", n)
    for s in (-1, 1):
        k.wire([(s * half, 0, 0), (s * span, 0, 0), (s * (span + 0.2), 0, -r - 0.2)], 0.28, "tin", 3)
    k.m = keep


def mica(k, _):
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((0, 0, 3.1)) @ bits.Matrix.Diagonal((1, 0.55, 1, 1))
    k.tube([(1.3, -4.6), (2.6, -4.1), (2.9, -2.8), (2.5, 0), (2.9, 2.8), (2.6, 4.1), (1.3, 4.6)], "mica", "x", 8)
    k.m = keep


def disc(k, kind):
    r = 6.9 if kind.endswith("big") else 3.7
    if r > 5:
        k.tube([(r * 0.8, 0.6), (r, 1.6), (r, 2.6), (r * 0.8, 3.8), (r * 0.4, 4.2)], "discred", "z", 20)
        return
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((0, 0, 3.4)) @ bits.Matrix.Rotation(math.radians(-35), 4, "X")
    k.tube([(r * 0.6, -1.1), (r, -0.4), (r, 0.4), (r * 0.6, 1.1)], "discorange", "y", 12)
    k.m = keep


def transistor(k, kind):
    if kind.endswith("can"):
        k.tube([(2.9, 0.8), (2.9, 1.3), (2.4, 1.3), (2.4, 4.9), (2.0, 5.3)], "tin", "z", 14)
        return
    k.tube([(2.4, 1.2), (2.4, 5.0), (1.9, 5.5)], "qblack", "z", 12)
    if kind.endswith("yellow"):  # dab of yellow paint on the top
        i = k._add([(1.8 * math.cos(t), 1.8 * math.sin(t), 5.56) for t in (2 * math.pi * j / 10 for j in range(10))])
        k.poly([i + j for j in range(10)], "qyellow")


PARTS = {
    "mica": mica, "disc": disc, "q": transistor,
    "res": lambda k, _: lying(k, 3.3, 1.15, "resbrown", ((-1.6, "discred"), (0, "band"), (1.8, "band"))),
    "blk": lambda k, _: lying(k, 3.3, 1.15, "resblack", ((-1.4, "teal"), (0.4, "teal"))),
    "dio": lambda k, _: lying(k, 2.0, 0.8, "diode", ((-0.6, "wb"), (0.7, "band")), 6),
    "link": lambda k, _: lying(k, 4.8, 0.45, "link", (), 5, 5.0),
}  # fmt: skip
