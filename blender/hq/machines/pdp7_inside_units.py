"""What stands round the module racks in the left bay of the PDP-7: core memory stacks with their selector boards, the plenum door with the power
supplies 728, 728 and 739, the power channel, the fan and the air filter. Sources and estimates: pdp7.sources.md, "Inside"."""

import math

import inside
from machines import pdp7_inside_layout as lay

DY = lay.DOOR_Y


def screw(k, x, y, z, axis="-y", r=3.4):
    s = -1 if axis[0] == "-" else 1
    k.round((x, y, z), axis[-1], sorted([(r, 0.0), (r, s * 1.0), (r * 0.55, s * 2.1)], key=lambda v: v[1]), "chrome", 8)


# --- core memory ----------------------------------------------------------------


def stack(k, x):
    """Housing of one stack of 4096 words: two bolted halves of aluminium, connectors on both ends, free leads at the rear."""
    w, d, h = lay.STACK
    z, y0 = lay.STACK_Z, lay.STACK_Y
    y1 = y0 + d
    k.bar(x - w / 2, x + w / 2, y0, y1, z - h / 2, z - 0.6, "alu")
    k.bar(x - w / 2, x + w / 2, y0, y1, z + 0.6, z + h / 2, "alu")
    k.bar(x - w / 2 + 1, x + w / 2 - 1, y0 + 1, y1 - 1, z - 0.6, z + 0.6, "void", "fblr")
    for s in (-1, 1):  # flanges and bolts of the halves
        for a, b in ((z + 0.4, z + 5.5), (z - 5.5, z - 0.4)):
            k.bar(x - w / 2 + 8, x + w / 2 - 8, y1, y1 + 5, a, b, "alu", "blrtu")
        k.round((x + s * 54, y1 + 2.5, z), "z", [(2.8, -8), (2.8, 8)], "steel", 6)
    # sense and inhibit windings: four upright 22-pin connectors, white, red, white, black wires
    for dx, c in ((-58, "ww"), (-46, "wr"), (46, "ww"), (58, "wk")):
        k.bar(x + dx - 4, x + dx + 4, y1, y1 + 8, z + 10, z + 60, "block", "blrtu")
        for q in range(4):
            t = 52 - q * 11
            pts = [
                (x + dx, y1 + 7, z + t),
                (x + dx, y1 + 13, z + t - 3),
                (x + dx * 0.95 + q - 2, y1 + 14, z + 8),
                (x + dx * 0.8 + q * 2 - 3, y1 + 13 + q % 2 * 2, z - 58),
            ]
            k.wire(inside.smooth(pts, 3), 0.95, c if q % 2 else "ww", 4)
    # ends of the read/write windings: two pairs of flat leads to free sockets of 18 double contacts
    for dz, c, e in ((-22, "wbr", "wy"), (-46, "wgr", "wk")):
        for dx, q in ((-17, c), (17, e)):
            pts = [(y1, dz), (y1 + 14, dz + 3), (y1 + 22, dz - 3), (y1 + 24, dz - 10)]
            for (ya, za), (yb, zb) in zip(pts, pts[1:], strict=False):
                i = k._add(
                    [
                        (x + dx - 14, ya, z + za),
                        (x + dx + 14, ya, z + za),
                        (x + dx + 14, yb, z + zb),
                        (x + dx - 14, yb, z + zb),
                    ]
                )
                k.poly([i, i + 1, i + 2, i + 3], q)
                k.poly([i + 3, i + 2, i + 1, i], q)
        k.bar(x - 33, x + 33, y1 + 20, y1 + 29, z + dz - 18, z + dz - 8, "block", "fblrtu", {"b": "socket"})


def matrix(k, x):
    """The four selector matrix boards of one stack, two above and two below it, and the connectors that carry them."""
    u0, v0, u1, v1 = k.rects["matrix"][0]
    y1 = 275.0  # wide edge to the rear
    for q in (-lay.MATRIX_Z[1], -lay.MATRIX_Z[0], lay.MATRIX_Z[0], lay.MATRIX_Z[1]):
        z = lay.STACK_Z + q
        pts = [(x + a, y1 - b) for a, b in lay.MATRIX]
        uv = [(u0 + (u1 - u0) * (a + 92) / 184, v1 - (v1 - v0) * b / 225) for a, b in lay.MATRIX]
        for up in (0, 1):
            i = k._add([(a, b, z + up * 1.6) for a, b in pts])
            ring = list(range(len(pts)))[:: -1 if up else 1]
            k.poly([i + j for j in ring], [uv[j] for j in ring])
        for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1], strict=True):
            i = k._add([(a, b, z), (a, b, z + 1.6), (c, d, z + 1.6), (c, d, z)])
            k.poly([i, i + 1, i + 2, i + 3], "edge")
    for s in (-1, 1):
        for a, b in ((-132, -79), (79, 132)):
            k.bar(x + s * 77 - 4, x + s * 77 + 4, 96, 186, lay.STACK_Z + a, lay.STACK_Z + b, "block")


def memory_frame(k):
    """Covers in front, yellow passivated (Oslo 2004), the notched mounting plate behind them, brackets of the boards."""
    z = lay.STACK_Z
    k.bar(lay.RX0, lay.RX1, 24, 27, z - lay.PANEL + 0.6, z - 0.4, "goldplate")
    k.bar(lay.RX0, lay.RX1, 24, 27, z + 0.4, z + lay.PANEL - 0.6, "goldplate")
    for s in (-1, 1):
        for q in (-1, 1):
            screw(k, (lay.RX0 + lay.RX1) / 2 + s * 212, 24, z + q * 105)
            screw(k, (lay.RX0 + lay.RX1) / 2 + s * 212, 24, z + q * 28)
    k.bar(lay.RX0, lay.RX1, 48, 51, z - 50, z + 50, "alu")
    for x in lay.STACK_X:
        for s in (-1, 1):
            k.bar(x + s * 77 - 6, x + s * 77 + 6, 51, 94, z - 50, z - 44, "alu")
            k.bar(x + s * 77 - 6, x + s * 77 + 6, 51, 94, z + 44, z + 50, "alu")
            k.bar(x + s * 77 - 6, x + s * 77 + 6, 90, 94, z - 132, z + 132, "alu")


# --- plenum door ------------------------------------------------------------------


def door(k):
    """Steel frame with chromate panels screwed on. The outer face is DOOR_Y; what it carries looks into the bay."""
    x0, x1, y0 = lay.DX0, lay.DX1, DY - 14
    k.bar(x0, x1, y0, DY, lay.DZ0, lay.DZ1, "doorblue")
    for name, (a, b) in lay.REAR.items():
        k.bar(x0 + 10, x1 - 26, y0 - 2, y0, a + 1.2, b - 1.2, "chromate", "flrtu")
        n = 4 if b - a > 200 else 2
        for i in range(n):
            z = a + (b - a) * (i + 0.5) / n
            screw(k, x1 - 34, y0 - 2, z)
            screw(k, x0 + 16, y0 - 2, z)
        if name.startswith("blank"):
            k.bar(x0 + 26, x1 - 44, y0 - 2.6, y0 - 2, a + 6, a + 7.5, "chromlow", "ftu")
    for z in (420, 960, 1540):  # hinges
        k.round((x0 - 1.5, DY - 1.5, z), "z", [(4, 0), (4, 70)], "steel", 8)
    k.round((x1 - 12, y0 - 0.4, 900), "y", [(3, 0), (3, 0.3)], "void", 8)


def tabs(k, x, y, z, colour, n=4):
    """Block of tab terminals on the front of a chassis."""
    k.bar(x - 6, x + 6, y - 5, y, z - n * 4.5, z + n * 4.5, colour, "flrtu")
    for i in range(n):
        k.bar(
            x - 3,
            x + 3,
            y - 11,
            y - 5,
            z - (n / 2 - 0.5 - i) * 9 - 0.5,
            z - (n / 2 - 0.5 - i) * 9 + 0.5,
            "tin",
            "flrtu",
        )


def open_box(k, x0, x1, y0, y1, z0, z1, wall=2.0):
    """Chassis open to the front (-y)."""
    k.bar(x0, x1, y0, y1, z0, z1, "chromate", "lrtu")
    k.bar(x0 + wall, x1 - wall, y1 - 3, y1 - 2, z0 + wall, z1 - wall, "chromlow", "f")
    i = k._add(
        [(x0 + wall, y0, z0 + wall), (x1 - wall, y0, z0 + wall), (x1 - wall, y0, z1 - wall), (x0 + wall, y0, z1 - wall)]
    )
    j = k._add(
        [
            (x0 + wall, y1 - 3, z0 + wall),
            (x1 - wall, y1 - 3, z0 + wall),
            (x1 - wall, y1 - 3, z1 - wall),
            (x0 + wall, y1 - 3, z1 - wall),
        ]
    )
    o = k._add([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
    for a in range(4):
        b = (a + 1) % 4
        k.poly([i + b, i + a, j + a, j + b], "chromlow")
        k.poly([o + a, o + b, i + b, i + a], "chromate")


def can(k, x, z, y0, y1, r=37.0):
    """Large electrolytic on its side, its two screw terminals to the front."""
    k.round((x, 0, z), "y", [(r, y0 + 3), (r, y1)], "cable", 20)
    k.round((x, 0, z), "y", [(r - 3, y0), (r, y0 + 3)], "bake", 20)
    for s in (-1, 1):
        k.round((x + s * 14, 0, z), "y", [(3.0, y0 - 8), (5.2, y0 - 5), (5.2, y0)], "tin", 8)


def link(k, a, b, y, colour, r=1.5, sag=12):
    m = ((a[0] + b[0]) / 2, y - 16, (a[1] + b[1]) / 2 - sag)
    k.wire(
        inside.smooth([(a[0], y - 7, a[1]), (a[0], y - 13, a[1]), m, (b[0], y - 13, b[1]), (b[0], y - 7, b[1])], 3),
        r,
        colour,
        5,
    )


def supply_728(k, z0, z1):
    """Type 728: transformer in its own box by the hinge, six 35 000 microfarad capacitors in the other; red, yellow and blue tabs."""
    y1 = DY - 16.4
    a, b = z0 + 12, z1 - 12
    x0 = lay.DX0 + 14
    k.bar(x0, x0 + 96, y1 - 122, y1, a, b, "chromate", "flrtu")
    k.bar(x0 + 100, x0 + 114, y1 - 60, y1, a + 8, b - 8, "trafo", "ftu")
    for i, c in enumerate(("wb", "wy", "wr")):
        tabs(k, x0 + 22 + i * 26, y1 - 122, (a + b) / 2 + 18, c)
    k.bar(x0 + 12, x0 + 84, y1 - 124.5, y1 - 122, a + 16, a + 30, "bake", "flrtu")  # terminal strip of the mains
    for i in range(5):
        screw(k, x0 + 20 + i * 14, y1 - 124.5, a + 23, r=2.6)
    x0, x1, y0 = x0 + 116, x0 + 116 + 246, y1 - 134
    open_box(k, x0, x1, y0, y1, a, b)
    at = [[(x0 + 42 + 81 * i, z) for i in range(3)] for z in ((a + b) / 2 + 40, (a + b) / 2 - 40)]
    for row in at:
        for x, z in row:
            can(k, x, z, y0 + 16, y1 - 6)
    y = y0 + 16
    for row, c in zip(at, ("teal", "teal"), strict=True):  # the capacitors of one voltage are joined
        for (p, z), (q, _) in zip(row, row[1:], strict=False):
            link(k, (p + 14, z), (q - 14, z), y, c)
    for i, c in enumerate(("wr", "wgr", "teal")):
        link(k, (at[0][i][0] - 14, at[0][i][1]), (at[1][i][0] + 14, at[1][i][1]), y, c, sag=4)


def supply_739(k, z0, z1):
    """Type 739, the memory supply: its parts are those of schematic RS-C-739; their arrangement is an estimate after the 728."""
    y1 = DY - 16.4
    a, b = z0 + 14, z1 - 14
    x0 = lay.DX0 + 14
    k.bar(x0, x0 + 96, y1 - 130, y1, a, b, "chromate", "flrtu")
    k.bar(x0 + 10, x0 + 34, y1 - 134, y1 - 130, a + 60, b - 60, "bake", "flrtu")  # Jones strip
    for i in range(14):
        screw(k, x0 + 22, y1 - 134, a + 68 + i * (b - a - 136) / 13, r=2.6)
    for i, c in enumerate(("wr", "wb", "wk")):
        tabs(k, x0 + 66, y1 - 130, b - 50 - i * 48, c)
    x0, x1, y0 = x0 + 116, x0 + 116 + 246, y1 - 134
    open_box(k, x0, x1, y0, y1, a + 112, b)
    y = y0 + 16
    at = [[(x0 + 42 + 81 * i, z) for i in range(3)] for z in ((a + 112 + b) / 2 + 42, (a + 112 + b) / 2 - 42)]
    for row in at:
        for x, z in row:
            can(k, x, z, y, y1 - 6)
        for (p, z), (q, _) in zip(row, row[1:], strict=False):
            link(k, (p + 14, z), (q - 14, z), y, "wo" if row is at[0] else "wr")
    # below: controls G800 for inhibit and read/write current, detector W505, two power transistors on the panel
    for i, t in enumerate(("hgreen", "hgreen", "hwhite")):
        x = x0 + 22 + i * 30
        k.bar(x - 0.8, x + 0.8, y1 - 110, y1 - 8, a + 8, a + 100, "edge", "flrtu", {"l": "parts_0", "r": "solder_0"})
        k.bar(x - 1.6, x + 9, y1 - 122, y1 - 108, a + 40, a + 68, t, "flrtu")
        k.bar(x - 5, x + 5, y1 - 14, y1, a + 4, a + 104, "block", "flrtu")
    k.bar(x0 + 110, x1 - 6, y1 - 34, y1, a + 8, a + 100, "steel", "flrtu")
    for i in range(2):
        k.round(
            (x0 + 148 + i * 56, y1 - 34, a + 54), "y", [(9, -9), (11, -7), (11, -1.5), (19, -1.5), (19, 0)], "tin", 14
        )


def relays(k, z0, z1):
    """The relay panel of the 739: an octal relay in its clear cover, resistors, terminals."""
    y, z = DY - 16.4, (z0 + z1) / 2
    x = lay.DX0 + 70
    k.round((x, y, z), "y", [(19, -8), (19, 0)], "bake", 16)
    k.bar(x - 17, x + 17, y - 62, y - 8, z - 17, z + 17, "wgr", "flrtu")
    for i in range(2):
        k.round((x + 60, y - 12, z - 18 + i * 36), "x", [(6, 0), (6, 52)], "bake", 10)
        for q in (2, 50):
            k.bar(x + 58 + q, x + 62 + q, y - 12, y, z - 21 + i * 36, z - 15 + i * 36, "tin", "flrtu")
    k.bar(x + 150, x + 290, y - 10, y, z - 9, z + 9, "bake", "flrtu")
    for i in range(10):
        screw(k, x + 157 + i * 14, y - 10, z, r=3)


# --- floor of the bay ----------------------------------------------------------------


def channel(k):
    """Power channel across the bay: DC terminals to the front, AC outputs to the rear (drawings PW-D-7A-0-3 and -4)."""
    y0, y1, z0, z1 = lay.CHANNEL
    k.bar(lay.X0 + 2, lay.X1 - 2, y0, y1, z0, z1, "chromate")
    z = (z0 + z1) / 2
    for i, c in enumerate(("wo", "wr", "wk", "wb", "wg")):
        tabs(k, lay.RX0 + 60 + i * 54, y0, z, c, 5)
    for i, c in enumerate(("ww", "wr", "wk", "ww", "wr")):
        x = lay.X1 - 90 - i * 54
        k.bar(x - 6, x + 6, y1, y1 + 5, z - 22, z + 22, c, "blrtu")
        for q in range(5):
            k.bar(x - 3, x + 3, y1 + 5, y1 + 11, z - 18.5 + q * 9, z - 17.5 + q * 9, "tin", "blrtu")


def floor(k):
    """Rails of the fan and the filter, the grille under the racks, and the dark screen towards the closed middle bay."""
    for s in (-1, 1):
        x = lay.X0 + lay.BAY_MID + s * 232
        k.bar(x - 8, x + 8, 64, 640, 70, 88, "chromlow", "flrtb")
    z1 = lay.panel_top(10)
    z0 = z1 - lay.PANEL + 4
    k.bar(lay.RX0, lay.RX1, 25, 28, z0, z1 - 1, "alu")
    k.quad(
        [
            (lay.RX0 + 10, 24.8, z0 + 13),
            (lay.RX1 - 10, 24.8, z0 + 13),
            (lay.RX1 - 10, 24.8, z1 - 14),
            (lay.RX0 + 10, 24.8, z1 - 14),
        ],
        "grille",
    )
    k.bar(lay.X1 - 1.4, lay.X1 - 0.4, 63, DY - 2, 70, 1709, "deep")
    k.round((lay.X1 - 3, 238, 250), "x", [(20, 0), (20, 1.4)], "void", 16)
    # rear of the indicator panel: the strip of its lamps' drivers
    k.bar(lay.RX0 + 4, lay.RX1 - 4, 12.5, 23, lay.TOP + 30, lay.TOP + 98, "deep", "blrtu")


def fan(k):
    """Ten-inch fan in its square housing; two ears with knurled captive screws."""
    x, y, d = lay.FAN
    h = d / 2
    z0, z1 = 89.0, 146.0
    n = 32
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    r = h - 8

    def edge(c, s):  # the ring's direction taken out to the square
        q = h / max(abs(c), abs(s))
        return c * q, s * q

    for z, up in ((z1, True), (z0, False)):
        for i in range(n):
            (a, b), (c, e) = ring[i], ring[(i + 1) % n]
            (p, q), (s, t) = edge(a, b), edge(c, e)
            v = k._add([(x + a * r, y + b * r, z), (x + p, y + q, z), (x + s, y + t, z), (x + c * r, y + e * r, z)])
            k.poly([v, v + 1, v + 2, v + 3] if up else [v + 3, v + 2, v + 1, v], "chromate")
    for i in range(n):
        (a, b), (c, e) = ring[i], ring[(i + 1) % n]
        v = k._add(
            [
                (x + a * r, y + b * r, z0),
                (x + a * r, y + b * r, z1),
                (x + c * r, y + e * r, z1),
                (x + c * r, y + e * r, z0),
            ]
        )
        k.poly([v, v + 1, v + 2, v + 3], "chromlow")
    k.bar(x - h, x + h, y - h, y + h, z0, z1, "chromate", "fblr")
    k.round((x, y, 0), "z", [(38, z0 + 4), (42, z0 + 8), (42, z1 - 8), (32, z1 - 2)], "cable", 20)
    for i in range(5):  # blades
        t = 2 * math.pi * i / 5
        pts = []
        for q, rr in ((-0.26, 40), (0.26, 40), (0.36, r - 5), (-0.36, r - 5)):
            pts.append((x + rr * math.cos(t + q), y + rr * math.sin(t + q), z0 + 22 + (16 if q > 0 else 0)))
        v = k._add(pts)
        k.poly([v, v + 1, v + 2, v + 3], "wgr")
        v = k._add([(a, b, c - 1.2) for a, b, c in pts])
        k.poly([v + 3, v + 2, v + 1, v], "wgr")
    for rr in (52, 78, 104):  # guard
        k.wire([(x + rr * a, y + rr * b, z1 + 1.5) for a, b in [*ring[::2], ring[0]]], 1.2, "steel", 4)
    for i in range(3):
        t = math.pi * i / 3 + 0.3
        k.wire(
            [
                (x - r * math.cos(t), y - r * math.sin(t), z1 + 0.4),
                (x + r * math.cos(t), y + r * math.sin(t), z1 + 0.4),
            ],
            1.2,
            "steel",
            4,
        )
    for s in (-1, 1):
        a, b = sorted((x + s * h, x + s * (h + 24)))
        k.bar(a, b, y - 14, y + 14, z0, z0 + 3, "chromate")
        k.round((x + s * (h + 12), y, z0 + 3), "z", [(7, 0), (7, 10), (5.5, 11)], "tin", 14)


def air_filter(k):
    """Washable filter in its frame."""
    w, y0, y1 = lay.FILTER
    x = lay.X0 + lay.BAY_MID
    k.bar(x - w, x + w, y0, y1, 89, 103, "alu", "fblrtu")
    k.quad(
        [
            (x - w + 12, y0 + 12, 103.3),
            (x + w - 12, y0 + 12, 103.3),
            (x + w - 12, y1 - 12, 103.3),
            (x - w + 12, y1 - 12, 103.3),
        ],
        "grille",
    )
