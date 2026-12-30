"""Ultra 45 tower, rear: the pierced panel, the recess with ports and cards, labels and the power supply.

Millimetres in the upright case's frame (see ultra45_case); seen from behind, +X is on the left. Positions were read off
Sun's Ultra45_rear_zoom.jpg at 2.31 px a mm.
"""

import math

import geo
from machines.ultra20 import desk as ultra
from machines.ultra20 import ports
from machines.ultra45 import live
from machines.ultra45.case import B, block, H, layers, paint, pierced, rect, XO

PANEL = B - 3.0  # plane of the pierced panel, inside the folded rim
FLOOR = B - 27.0  # floor of the recess
PLATE = FLOOR - 1.4  # port plate, behind its opening in that floor
CARDS = FLOOR - 0.6
RIVETS = (  # x, z, on the pierced panel (1) or on the folded rim (0)
    (69.8, 437.9, 0), (19.6, 437.9, 0), (-30.6, 437.8, 0), (-80.8, 437.7, 0), (95.5, 425.0, 0), (95.5, 366.0, 0), (95.5, 307.4, 0),
    (95.5, 248.2, 0), (95.7, 189.5, 0), (96.0, 130.7, 0), (96.1, 71.9, 0), (96.1, 51.9, 0), (96.1, 14.2, 0),
    (84.0, 424.8, 1), (65.4, 426.3, 1), (29.6, 426.1, 1), (18.4, 415.1, 1), (18.7, 357.3, 1), (84.0, 366.0, 1), (84.1, 307.4, 1),
    (84.1, 248.2, 1), (18.8, 299.2, 1), (19.0, 241.3, 1), (-9.0, 201.6, 1), (84.2, 189.5, 1), (84.4, 130.5, 1), (84.7, 71.7, 1),
    (75.7, 69.5, 1), (28.7, 69.1, 1), (-18.4, 68.8, 1), (-19.0, 201.4, 1), (-94.0, 169.0, 1), (-94.0, 88.9, 1), (-56.2, 101.3, 1),
    (-56.2, 71.4, 1), (-93.1, 58.6, 1), (-93.1, 38.3, 1), (-94.9, 409.2, 1), (-94.6, 329.2, 1), (-94.3, 249.1, 1),
)  # fmt: skip
IO_BOXES = {
    "out": (65.7, 396.8), "in": (52.5, 396.8), "b": (60.3, 345.5, 48.4, 371.4), "a": (60.3, 306.3, 49.0, 332.5),
    "usb1": (57.5, 282.9, 48.8, 295.5), "usb2": (57.5, 260.0, 48.8, 272.6), "net": (56.9, 217.6, 48.4, 253.1),
}  # fmt: skip


class Holes:
    """A field of pointy-topped hexagonal holes in staggered rows: outline of the field, and its perforated sheets.
    `rows` maps a row to its first and last column; columns run to the viewer's right (-X). A `tight` field cuts its sheets
    row by row, so that they stay clear of what lies in the field's notches."""

    tight = False

    def __init__(self, rows, x0, z0, pitch, row):
        self.at, self.step = (x0, z0), (pitch, row)
        self.count = sum(b - a + 1 for a, b in rows.values())
        seen, b = {}, [1e9, -1e9, 1e9, -1e9]

        def key(p):
            return (round(p[0], 2), round(p[1], 2))

        for r, (c0, c1) in rows.items():
            for c in range(c0, c1 + 1):
                x, z = x0 - (c - 0.5 * (r % 2)) * pitch, z0 - r * row
                pts = [(x, z + row * 2 / 3), (x - pitch / 2, z + row / 3), (x - pitch / 2, z - row / 3), (x, z - row * 2 / 3),
                       (x + pitch / 2, z - row / 3), (x + pitch / 2, z + row / 3)]  # fmt: skip
                b = [
                    min(b[0], x - pitch / 2),
                    max(b[1], x + pitch / 2),
                    min(b[2], z - row * 2 / 3),
                    max(b[3], z + row * 2 / 3),
                ]
                for i, p in enumerate(pts):
                    q = pts[(i + 1) % 6]
                    k = frozenset((key(p), key(q)))
                    seen[k] = None if k in seen else (p, q)
        self.box, self.rows, self.pitch, self.row = b, rows, pitch, row
        step = {key(v[0]): v[1] for v in seen.values() if v}
        p = first = min(step)
        self.outline = []
        while not self.outline or p != first:
            self.outline.append(step[p])
            p = key(step[p])
        if len(self.outline) != len(step):
            raise ValueError("the field is not in one piece")

    def sheets(self, m, y, front="meshr"):
        """Four sheets, 1 mm of steel in all; the front one lies just behind the panel's face."""
        x0, x1, z0, z1 = self.box
        spans, prev, far = [], None, {}
        for r, (c0, c1) in self.rows.items():  # one sheet for each run of rows starting at the same column
            if prev is None or abs(c0 - prev) > 1 or (self.tight and (c0, c1) != self.rows[r - 1]):
                spans.append([r, r, c0])
            spans[-1][1], prev = r, c0
            spans[-1][2] = min(spans[-1][2], c0)
            end = x0 if not self.tight else self.at[0] - (c1 + 0.5 - 0.5 * (r % 2)) * self.pitch
            far[len(spans) - 1] = min(far.get(len(spans) - 1, end), end)
        areas = []
        for i, (r0, r1, c0) in enumerate(spans):  # they must not reach over what lies beside a narrower part
            top = z1 + 0.4 if r0 == 0 else self.at[1] - (r0 - 0.7) * self.row
            low = z0 - 0.4 if r1 == max(self.rows) else self.at[1] - (r1 + 0.7) * self.row
            areas.append(rect(far[i] - 0.4, min(x1, self.at[0] - (c0 - 1) * self.pitch) + 0.4, low, top))
        out = []
        for pts in areas:
            out += [layers("rearb", pts, [(y - 0.95, 1), (y - 0.65, 1), (y - 0.35, 1)], m["meshb"], self.at, self.step, True),
                    layers("rearf", pts, [(y - 0.06, 1)], m[front], self.at, self.step, True)]  # fmt: skip
        return out


def fields():
    def x(px):
        return 102.5 - (px - 37) / 2.307

    def z(py):
        return 445 - (py - 35) / 2.3157

    rows = {r: (0, 13) for r in range(45)}
    rows.update({r: (0, 11) for r in range(32, 42)})  # room for the padlock staple
    rows.update({r: (11, 13) for r in range(45, 66)})
    main = Holes(rows, x(265.1), z(80.6), 5.70, 4.82)
    # the staggered rows of this strip lean the other way
    side = Holes({r: (r % 2, 1 + r % 2) for r in range(40)}, x(174.9), z(126), 5.62, 4.78)
    low = {r: (0, 20) for r in range(9)}
    low[9], low[10] = (-7, 20), (-8, 20)
    psu = Holes(low, x(33 + 537 / 3.306), z(902 + 108 / 3.306), 5.70, 4.86)
    return main, side, psu


def ell(d, dz, lift=0.0, r=5.0):
    """Outline of the stepped recess, shrunk by d at the sides and dz above and below."""
    x0, x1, z0, z1 = -32.1, 79.5, 74.3, 419.8
    pts = geo.ell(x1 - x0 - 2 * d, z1 - z0 - 2 * dz, (57.3, 224.4, "tl"), r, 4)
    pts = [(x + (x0 + x1) / 2, z + (z0 + z1) / 2 + lift) for x, z in pts]
    return [(x - (0.9 * d if x < -18 else 0), z) for x, z in pts]  # beside the slots the wall stands almost straight


def panel(m, arts, main=None, rivets=RIVETS, cuts=(rect(-57.8, -54.7, 82.8, 89.7),), extras=None):
    """`main`, `rivets` and `cuts` are the Ultra 45's own unless a sister model gives others; `extras` draws what goes with them."""
    own, side, _ = fields()
    main = main or own
    p = []
    # folded rim of the wrap: top strip and the one on the viewer's left, mitred where they meet
    c = 10.9
    for pts in ([(XO - 1, H - 1), (XO - c, H - c), (-XO + 11.2, H - c), (-XO + 2.6, H - 2.2), (-XO + 2.6, H - 1)],
                [(XO - 1, H - 1.6), (XO - 1, 2.4), (XO - c, 2.4), (XO - c, H - c - 0.6)]):  # fmt: skip
        p.append(geo.prism("rim", pts, "y", B - 1.0, B - 0.05, m["silver"]))
    p.append(block("tab", -XO + 1, -86.4, B - 2.4, B - 0.05, 2.2, 7.0, m["silver"], 0.3))
    corner = [(-XO + 5.4, H - 8), (-XO + 5.4, H - 5.8), (-XO + 2.0, H - 2.4), (-XO + 0.5, H - 3.4), (-XO + 0.5, H - 8)]
    p.append(geo.prism("tab", corner, "y", B - 1.0, B - 0.05, m["silver"]))
    p.append(block("strip", -99.6, -86, PANEL - 1.0, PANEL, 434.0, 443.0, m["galv"]))
    outer = [(-99.6, 7.2), (-86.3, 7.2), (-86.3, 65.6), (91.8, 65.6), (91.8, 434.6), (-99.6, 434.6)]
    p.append(pierced("panel", outer, [ell(0, 0), main.outline, *cuts], "y", PANEL, 1, m["galv"]))
    p += main.sheets(m, PANEL)
    walls = [geo.xz(ell(0, 0), PANEL), geo.xz(ell(0.5, 0.5), PANEL - 0.25), geo.xz(ell(1.0, 1.1), PANEL - 1.2),
             geo.xz(ell(4.2, 5.0, -2.0, 3.6), FLOOR + 0.8), geo.xz(ell(4.8, 5.6, -2.0, 3.2), FLOOR)]  # fmt: skip
    p.append(geo.loft("recess", walls, m["galv"], False, False))
    ports_at, cards_at = rect(29.9, 74.6, 213.0, 412.0, 3.0, 3), rect(-31.0, 65.6, 80.2, 192.4)
    p.append(pierced("floor", ell(4.8, 5.6, -2.0, 3.2), [ports_at, cards_at], "y", FLOOR, 1, m["galv"]))
    p.append(pierced("ioplate", rect(28.6, 75.8, 211.6, 413.4, 3, 2), [side.outline], "y", PLATE, 1, m["galv"]))
    p += side.sheets(m, PLATE, "meshi")
    for x, z, inner in rivets:
        p += rivet(m, arts, x, z, PANEL if inner else B)
    return p + (extras or fittings)(m) + labels(m, arts)


def fittings(m):
    """Dark behind the lock slot, and the staple for a padlock, drawn out."""
    x, z0, z1 = -69.1, 235.0, 262.0
    return [block("fill_lock", -59, -53, PANEL - 6, PANEL - 3, 81, 91, m["dark"]),
            geo.tube("staple", [(x, PANEL - 1, z0), (x, B + 5.5, z0), (x, B + 7.8, z0 + 2.4), (x, B + 7.8, z1 - 2.4), (x, B + 5.5, z1),
                                (x, PANEL - 1, z1)], 2.1, m["steel"], 8, 3)]  # fmt: skip


def rivet(m, arts, x, z, y):
    """Blind rivet, with the ring its head has pressed into the paint."""
    dome = [geo.xz(ring(x, z, r), y + d) for r, d in ((2.45, 0.05), (0.88, 0.9))]
    out = [
        geo.loft("rv", dome, m["steel"], False, False),
        geo.loft("rh", [geo.xz(ring(x, z, 0.88), y + 0.9)], m["dark"], True, False),
    ]
    out.append(geo.decal("ring", 8.6, 8.6, (x, y + 0.12, z), (-1, 0, 0), (0, 0, 1), m["decal"], arts["ring"][0]))
    return out


def labels(m, arts):
    """The approvals label reads downwards; the slot label is stored on its side."""
    y, down, left = PANEL + 0.14, (0, 0, -1), (-1, 0, 0)
    p = [geo.decal(name, 180.4, 16.4, (-82.8, y, 427.8 - 90.2 - 180.4 * i), down, left, m["print"], arts[name][0])
         for i, name in enumerate(("strip1", "strip2"))]  # fmt: skip
    p.append(
        geo.decal("slots", 17.2 * arts["slots"][1], 17.2, (-42.8, y, 133.6), down, left, m["print"], arts["slots"][0])
    )
    return p


# --- ports ------------------------------------------------------------------------


def io(m, arts, box):
    p, y = [], PLATE
    for x, c in ((65.3, "out"), (52.6, "in")):
        p += ultra.jack(m, arts, (x, 387.9), y, 1, c, 3.7)[:2]
        p.append(geo.face("hole", [(q, y + 0.35, z) for q, z in ring(x, 387.9, 1.8)], (0, 1, 0), m["dark"]))
    for z in (358.8, 319.8):
        p += serial(m, arts, 65.4, z, y)
    for z in (289.2, 266.3):
        for x in (68.2, 60.4):
            pts = rect(x - 2.75, x + 2.75, z - 6.35, z + 6.35, 0.3, 1)
            p += lined(m, arts, "usbk", pts, y)
    p += network(m, arts, 65.2, 235.5, y)
    x, z, w, h = box  # stored lying down: the picture's left is the plate's lower end
    p.append(geo.decal("io", h, w, (x + w / 2, y + 0.13, z + h / 2), (0, 0, -1), (-1, 0, 0), m["decal"], arts["io"][0]))
    return p


def lined(m, arts, name, pts, y):
    """A flush socket: its picture, with a thin raised steel lip round it."""
    out = ports.grow(pts, 0.35)
    lip = geo.loft(
        "lip",
        [geo.xz(out, y - 0.1), geo.xz(out, y + 0.5), geo.xz(pts, y + 0.5), geo.xz(pts, y)],
        m["steel"],
        False,
        False,
    )
    return [lip, ports.plate(m, arts, name, pts, y + 0.12)]


def ring(x, z, r, n=14):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rounded(pts, r, n=2):
    """Polygon (counter-clockwise) with every corner rounded."""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        u, v = ((q[0] - p[0], q[1] - p[1]) for q in (a, b))
        lu, lv = math.hypot(*u), math.hypot(*v)
        for k in range(n + 1):
            t = k / n
            s, c = r * (1 - t) ** 2 / lu, r * t**2 / lv
            out.append((p[0] + u[0] * s + v[0] * c, p[1] + u[1] * s + v[1] * c))
    return out


def serial(m, arts, x, z, y):
    """Nine-pin male D connector standing on its end, the row of five on the viewer's right (-X)."""
    p = [geo.prism("flange", geo.rrect(7.2, 31.2, 3.4, 4, x + 0.3, z), "y", y - 0.5, y + 1.0, m["steel"])]

    def d(q):
        a, b = 8.5 + q * 0.8, 7.4 + q * 0.8  # half heights of the long side and the short one
        return rounded(
            [(x - 4.1 - q, z - a), (x + 4.1 + q, z - b), (x + 4.1 + q, z + b), (x - 4.1 - q, z + a)], 2.2 + q, 4
        )

    loops = [geo.xz(d(1.1), y + 0.9), geo.xz(d(1.0), y + 1.5), geo.xz(d(0.5), y + 1.9), geo.xz(d(0.5), y + 6.3), geo.xz(d(0.25), y + 6.6),
             geo.xz(d(0), y + 6.4), geo.xz(d(0), y + 2.4)]  # fmt: skip
    p.append(geo.loft("shell", loops, m["steel"], False, False))
    p.append(ports.plate(m, arts, "db9", d(0), y + 2.5, box=(x - 4.2, x + 4.2, z - 8.5, z + 8.5)))
    for s in (-1, 1):
        p += ports.phillips(m, arts, x + 0.3, z + s * 12.4, y + 1.0, 2.5, 1.7)
    return p


def network(m, arts, x, z, y, lamps=live.NETWORK):
    """Shielded double RJ45 housing."""
    a, b = rect(x - 7.7, x + 7.7, z - 16.8, z + 16.8), rect(x - 6.8, x + 6.8, z - 15.3, z + 15.3)
    loops = [geo.xz(a, y - 0.5), geo.xz(a, y + 1.5), geo.xz(b, y + 1.5), geo.xz(b, y + 0.7)]
    p = [geo.loft("rj", loops, m["steel"], False, False), ports.plate(m, arts, "rj2", b, y + 0.75)]
    for what, colour, dz in lamps:
        lens = block("live_lamp_" + what, x - 5.95, x - 3.25, y + 0.6, y + 0.95, z + dz - 1.35, z + dz + 1.35, None)
        p.append(paint(lens, m, arts, colour))
    return p


def covers(m, used):
    """Six slots: blank covers with two pressed ribs on all but the one `used`, and round bars between them."""
    p, y = [], CARDS

    def rib(x0, x1, z0, z1):
        loops = [
            geo.xz(rect(x0, x1, z0, z1, 1.65, 2), y - 0.2),
            geo.xz(rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6, 1.0, 2), y + 1.0),
        ]
        return geo.loft("rib", loops, m["galv"], False, True)

    for i in range(6):
        if i == used:
            continue
        top = 191.6 - 20.04 * i
        p.append(block("blank", -31.4, 65.9, y - 1.0, y, top - 16.2, top + 0.6, m["galv"]))
        p += [rib(-29.2, 63.3, z - 3.4, z) for z in (top - 1.3, top - 9.0)]
        p.append(block("notch", -30.8, -28.4, y + 0.2, y + 1.6, top - 18.8, top - 16.4, m["steel"], 0.3))
    for i in range(6):
        z = 194.6 - 20.04 * i
        p.append(geo.cylinder("bar", 1.8, -31.2, 65.2, "x", m["galv"], (y + 0.6, z), 12))
        p.append(block("finger", 73.4, 74.4, FLOOR - 0.6, FLOOR + 1.6, z - 17.6, z - 4.4, m["dark"]))
    p.append(block("fill_cards", -36, 71, y - 6, y - 5, 76, 200, m["dark"]))
    return p


def cards(m, arts):
    """The slots and the graphics card's bracket in the last of them."""
    p, y, z = covers(m, 5), CARDS, 85.0
    p.append(block("bracket", -31.6, 65.6, y - 1.0, y + 0.1, z - 7.2, z + 7.0, m["dark"]))
    p += hd15(m, arts, 48.1, z, y + 0.1)
    p += ports.dvi(m, arts, 10.4, z, y + 0.1)
    return p


def hd15(m, arts, x, z, y):
    """HD-15 socket lying down, wide side up, with its two jack nuts."""

    def d(q):
        a, b, h = 8.1 + q, 7.0 + q, 3.9 + q
        return rounded([(x - b, z - h), (x + b, z - h), (x + a, z + h), (x - a, z + h)], 2.0 + q, 4)

    loops = [geo.xz(d(1.3), y - 0.2), geo.xz(d(1.2), y + 0.5), geo.xz(d(0.5), y + 0.9), geo.xz(d(0.5), y + 5.5), geo.xz(d(0.2), y + 5.8),
             geo.xz(d(0), y + 5.6), geo.xz(d(0), y + 4.8)]  # fmt: skip
    out = [geo.loft("shell", loops, m["steel"], False, False),
           ports.plate(m, arts, "vga", d(0), y + 4.9, box=(x - 7.8, x + 7.8, z - 3.7, z + 3.7))]  # fmt: skip
    for s in (-1, 1):
        out += ports.standoff(m, x + s * 12.5, z, y)
    return out


# --- power supply ---------------------------------------------------------------------


def supply(m, arts):
    """Rear of the supply, a unit that slides out backwards."""
    _, _, field = fields()
    x0, x1, z0, z1 = -85.6, 90.0, 2.6, 64.3
    y = PANEL - 0.6
    socket = rect(59.35 - 15.6, 59.35 + 15.6, 41.2 - 12.3, 41.2 + 12.3)
    p = [pierced("supply", rect(x0, x1, z0, z1), [field.outline, socket], "y", y, 1, m["galv"]), *field.sheets(m, y)]
    for z in (z0, z1 - 1.0):
        p.append(block("fold", x0 + 1.5, x1 - 1.5, y - 1, y + 1.2, z, z + 1.0, m["steel"], 0.35))
    for o in ports.inlet(m, 0, 0, 0):  # earth pin up; the snap-in frame is a little larger than the bare inlet's
        o.data.transform(geo.Matrix.Diagonal((1.055, 1.0, 1.085, 1.0)))
        p.append(geo.move(o, (59.35, y, 41.2), (0, 180, 0)))
    p.append(geo.decal("volts", 38.1, 9.4, (60.0, y + 0.14, 20.6), (-1, 0, 0), (0, 0, 1), m["print"], arts["volts"][0]))
    # shell of the unit, and dim shapes of the parts one sees through its holes
    ring = rect(x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5)
    p.append(geo.loft("fill_shell", [geo.xz(ring, y - 1), geo.xz(ring, y - 60)], m["dark"], False, True))
    for a, b, lo, hi, c in ((-72, -56, 22, 46, "coil"), (4, 22, 22, 46, "coil"), (-50, -26, 12, 36, "coilblue"), (30, 42, 14, 36, "coilblue"),
                            (-18, -8, 22, 32, "coilblue")):  # fmt: skip
        p.append(paint(block("fill_part", a, b, y - 34, y - 14, lo, hi, None, 2), m, arts, c))
    return p


def dim(m, arts):
    """Dark liner and the few shapes that show through the big field; they stand in for the inside."""
    p = [block("fill_liner", -98, 26, PANEL - 40, PANEL - 38, 66, 434, m["dark"]),
         paint(block("fill_edge", -64.6, -57.5, PANEL - 14, PANEL - 12, 236, 404, None), m, arts, "grey"),
         paint(block("fill_fin", 3, 6, PANEL - 20, PANEL - 18, 230, 380, None), m, arts, "grey"),
         block("fill_io", 26, 90, PLATE - 14, PLATE - 12, 200, 430, m["dark"]),
         block("fill_seam", -87, 92, PANEL - 8, PANEL - 1.2, 63.2, 66.2, m["dark"]),
         block("fill_side", -83.5, -82.5, PANEL - 40, PANEL - 2, 8, 436, m["dark"]),
         block("fill_top", -98, 90, PANEL - 40, PANEL - 2, 432, 433, m["dark"])]  # fmt: skip
    for i in range(6):
        p.append(
            paint(block("fill_fins", 6, 18, PANEL - 22, PANEL - 20, 330 - 24 * i, 344 - 24 * i, None), m, arts, "dim")
        )
    return p


def plug(m, cord=4.0):
    """HD-15 cable plug, mating face at the origin, body towards +Y. Shape of the grip is ESTIMATED."""
    prof = [(31.0, 13.4, 2.2, 5.2), (32.4, 15.0, 2.6, 6.4), (32.4, 15.0, 2.6, 19), (27.0, 14.2, 4.0, 27), (15.0, 12.0, 5.0, 35), (11.6, 11.0, 5.2, 39),
            (cord * 2.6, cord * 2.6, 5.0, 42), (cord * 2.2, cord * 2.2, 4.2, 54)]  # fmt: skip
    out = [geo.loft("vplug", [geo.xz(geo.rrect(w, h, r, 3), y) for w, h, r, y in prof], m["cable"])]
    out.append(
        geo.prism("vshell", rounded([(-7.4, -4.3), (7.4, -4.3), (8.5, 4.3), (-8.5, 4.3)], 2.2), "y", 0.4, 6, m["steel"])
    )
    for s in (-1, 1):
        out.append(geo.cylinder("thumb", 3.1, 17, 31, "y", m["cable"], (s * 12.5, 0), 12))
    return out
