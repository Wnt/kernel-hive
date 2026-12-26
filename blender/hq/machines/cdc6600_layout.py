"""Sizes and frames of the CDC 6600 (see cdc6600.sources.md for where each comes from). Millimetres, origin on the floor in the middle
of the footprint, front -Y.

The main frame is a cross of four wings round a square core, turned 45 degrees so that two wings open toward the console like a V.
Every wing has two long faces. A face has its own frame: s runs from the wing's outer end inward, d into the cabinet, z up. On face A
the outer end is at the viewer's left, on face B at the right, so B is the mirror image of A."""

import math

import geo
from machines import place

H = 2025.0  # 79 3/4 in
SPAN = 4191.0  # 165 in, end to end
WING = 813.0  # 32 in, also the side of the core
BAY = (SPAN - WING) / 2  # 66 1/2 in
CROSS_Y = 516.0  # the axis of the cross, behind the middle of the footprint
CONSOLE_Y = CROSS_Y - 2801.0  # front tips of the console desk
WINGS = (225, 315, 45, 135)  # directions; the first two flank the console
OPEN = (1, "B")  # the face whose two doors are off, as in the Computer History Museum
LIVE = (2, "B")  # the face whose wide door opens in the hall: clear of the console, toward the front right
PLATE = (0, "A")  # the face with the name plate

PLINTH = (75.0, 50.0)  # height, how far it stands back
END = 28.0  # thickness of the end panel
FRAME = 26.0  # depth of the frame's face behind the edge of the end panel
DOOR_D = (4.0, 25.4)  # front and back of a door
DOOR_Z = (77.0, 1960.0)
NARROW, WIDE = (80.0, 594.0), (628.0, 1672.0)
STRIP = 251.0  # the lower bar of the name plate is printed in two pieces that meet here
TRIM_Z = 2003.0  # the aluminium edge of the roof starts here

# colour, roughness, metalness: small parts that share the printed sheet
FLAT = {
    "cd_alu": ("#a8a8a4", 0.36, 0.5), "cd_sign": ("#c9c4b6", 0.55, 0.1), "cd_black": ("#17171a", 0.55, 0.0), "cd_void": ("#08080a", 0.95, 0.0), "cd_frame": ("#bdbcb6", 0.45, 0.2),
    "cd_navy": ("#171826", 0.5, 0.0), "cd_plinth": ("#1b1a1a", 0.75, 0.0), "cd_dial": ("#1c1d20", 0.4, 0.1), "cd_copper": ("#8d6748", 0.4, 0.6),
    "cd_brass": ("#a08a5c", 0.36, 0.6), "cd_hose": ("#232427", 0.6, 0.0), "cd_box": ("#8f9a9f", 0.45, 0.0), "cd_steel": ("#8e8f90", 0.4, 0.75),
    "cd_white": ("#e6e4dc", 0.45, 0.0), "cd_lamp": ("#5a0d14", 0.2, 0.0), "cd_red": ("#d0532c", 0.5, 0.0), "cd_amber": ("#8a7c38", 0.25, 0.0),
    "cd_plate": ("#6e2b1d", 0.5, 0.0), "cd_ivory": ("#cfc9a8", 0.3, 0.0), "cd_dark": ("#3a393b", 0.6, 0.0), "cd_bezel": ("#14151a", 0.42, 0.0),
    "cd_well": ("#0b0c10", 0.22, 0.0), "cd_key": ("#696b6e", 0.42, 0.0), "cd_iron": ("#1d1c1c", 0.5, 0.2), "cd_ledge": ("#2a2e36", 0.5, 0.0), "cd_tan": ("#6d675e", 0.55, 0.2), "cd_roof": ("#9b9890", 0.6, 0.0),
}  # fmt: skip


class Face:
    """Makes parts in the frame of one long face and puts them in their place."""

    def __init__(self, wing, side):
        self.wing, self.side = wing, side
        self.k = 1 if side == "A" else -1
        t = math.radians(WINGS[wing])
        self.dir = (math.cos(t), math.sin(t))
        self.rz = WINGS[wing] + (180 if side == "A" else 0)
        a = math.radians(self.rz)
        into = (-math.sin(a), math.cos(a))
        u = SPAN / 2
        self.at = (self.dir[0] * u - into[0] * WING / 2, self.dir[1] * u - into[1] * WING / 2 + CROSS_Y, 0)

    def box(self, name, s, d, z, mat, r=0.0, seg=1):
        size = (abs(s[1] - s[0]), d[1] - d[0], z[1] - z[0])
        return geo.box(name, size, (self.k * (s[0] + s[1]) / 2, (d[0] + d[1]) / 2, z[0]), mat, r, seg)

    def pts(self, path):
        """(s, d, z) points as local ones."""
        return [(self.k * s, d, z) for s, d, z in path]

    def set(self, parts):
        return place(parts, self.at, self.rz)

    def world(self, s, d, z):
        a = math.radians(self.rz)
        x, y = self.k * s, d
        return (self.at[0] + x * math.cos(a) - y * math.sin(a), self.at[1] + x * math.sin(a) + y * math.cos(a), z)


def ribbon(name, path, width, y0, y1, mat, closed=False):
    """Letter stroke: a bar of square section along a path (x, z) in the front plane, from depth y0 (front) to y1."""
    n = len(path)
    loops = []
    for i, (x, z) in enumerate(path):
        a = path[i - 1] if i or closed else None
        b = path[(i + 1) % n] if i + 1 < n or closed else None
        da = _unit((x - a[0], z - a[1])) if a else None
        db = _unit((b[0] - x, b[1] - z)) if b else None
        da, db = da or db, db or da
        na = (-da[1], da[0])
        m = _unit((na[0] - db[1], na[1] + db[0]))
        k = width / 2 / max(0.5, m[0] * na[0] + m[1] * na[1])
        p, q = (x + m[0] * k, z + m[1] * k), (x - m[0] * k, z - m[1] * k)
        loops.append([geo.Vector((p[0], y0, p[1])), geo.Vector((p[0], y1, p[1])), geo.Vector((q[0], y1, q[1])), geo.Vector((q[0], y0, q[1]))])
    return geo.loft(name, loops, mat, closed=closed)


def _unit(v):
    n = math.hypot(*v) or 1.0
    return (v[0] / n, v[1] / n)


def arc(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def letters():
    """CONTROL DATA and 6600 as strokes traced from a straight photo of the door: (path, closed), y down, in its picture units
    (4.177 a millimetre; the plate spans 35..2107 by 27..424)."""
    out = [(arc(232, 184, 67, 86, -68, -292, 14), False)]
    for cx in (360, 1016):
        out.append((arc(cx, 184, 57, 86, 0, 360, 16)[:-1], True))
    out += [([(497, 90), (497, 282)], False), ([(578, 90), (578, 282)], False), ([(501, 98), (574, 274)], False)]
    for x in (694, 1775):
        out += [([(x - 50, 104), (x + 50, 104)], False), ([(x, 104), (x, 283)], False)]
    out += [([(810, 90), (810, 282)], False), ([(810, 103), *arc(846, 149, 38, 46, -90, 90, 9), (810, 195)], False), ([(846, 195), (892, 280)], False)]
    out += [([(1163, 90), (1163, 268), (1231, 268)], False)]
    out += [([(1418, 102), *arc(1430, 185, 70, 83, -90, 90, 11), (1418, 268), (1418, 102)], False), ([(1418, 90), (1418, 281)], False)]
    for x in (1626, 1923):
        out += [([(x - 57, 285), (x - 4, 94)], False), ([(x + 57, 285), (x + 4, 94)], False), ([(x - 42, 227), (x + 42, 227)], False)]
    for x in (1371, 1568):
        out += [(arc(x, 654, 54, 75, 0, 360, 16)[:-1], True), ([(x + 48, 514), *arc(x + 14, 604, 67, 112, -72, -180, 9), (x - 54, 654)], False)]
    for x in (1763, 1957):
        out.append((arc(x, 613, 52, 117, 0, 360, 18)[:-1], True))
    return out
