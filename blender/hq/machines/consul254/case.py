"""Case of the Consul 254: the blue lower case, the hood over the types, the carriage covers, the plugs at the rear."""

import math

import bits
import geo
from machines.consul254 import layout as lay
from machines.consul254.mech import path
from parts import wide


def inset(pts, d):
    """Closed polygon moved inwards by d; works for either direction round."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True))
    s = d if area > 0 else -d
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        u, v = (p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        n, q = (-u[1] / lu, u[0] / lu), (-v[1] / lv, v[0] / lv)
        k = s / max(0.3, 1 + n[0] * q[0] + n[1] * q[1])
        out.append((p[0] + (n[0] + q[0]) * k, p[1] + (n[1] + q[1]) * k))
    return out


def taper(ob, less=0.0):
    for v in ob.data.vertices:
        v.co.x = math.copysign(lay.half(v.co.y) - less, v.co.x) if abs(v.co.x) > 100 else v.co.x
    return ob


def body(m):
    ob = geo.prism("case", lay.SIDE, "x", -170, 170, m["blue"])
    taper(ob)
    geo.bevel(ob, 4, 3, 20)
    pts = [(y, z if z > 20 else 2) for y, z in inset(lay.SIDE, 3)]
    geo.cut(ob, [taper(geo.prism("c", pts, "x", -170, 170, None), 3)], m["inner"])
    w, h = lay.PLATE
    from machines.consul254.keys import onto

    geo.cut(ob, onto([geo.box("c", (w, h, 30), (0, -h / 2 - 4, -15), None, 5, 2)]), m["inner"])  # the keyboard
    geo.cut(ob, [geo.box("c", (330, 88, 40), (0, -19.5, 100), None, 4, 2)], m["inner"])  # the types under the hood
    geo.cut(ob, [geo.box("c", (300, 104, 30), (0, 92, 95), None, 4, 2)], m["inner"])  # under the carriage
    rw, rh = lay.RECESS
    geo.cut(ob, [geo.prism("c", geo.rrect(2 * rw, rh, (0.1, 12, 12, 0.1), 4, 0, 8 + rh / 2), "y", 170, 230, None)], m["inner"])
    base = taper(geo.box("case_base", (340, 420, 2.5), (0, 0, 11), m["metal"], 0), 6)
    feet = [geo.cylinder("case_foot", 11, 0, 11.5, "z", m["black"], (x, y), 14, 1.5) for x in (-140, 140) for y in (-170, 170)]
    # closes the seam under the front of the hood
    seal = geo.box("case_seal", (334, 1, 9), (0, -61.8, 111.2), m["dark"], 0)
    return [ob, base, seal, *feet]


def _block(name, less, m):
    """The hood as a solid, `less` mm inside its outer faces."""
    w0, w1, w2 = (w - less for w in lay.HOOD_W)
    (a, za), (b, zb), (c, zc) = lay.HOOD_FRONT
    r, zr = lay.HOOD_REAR
    if less:
        a, b, c, zc, zr, za, r = a + less, b + less, c + less, zc - less, zr - less, za - 5, r + 8
    zs = zb + (zr - zc) * 0.98
    P = {}
    for s in (-1, 1):
        P[s] = [(s * w0, a, za), (s * w1, b, zb), (s * w2, c, zc), (s * w2, r, zr), (s * w1, r, zs), (s * w0, r, za)]
    mid = P[-1], P[1]
    v = [*mid[0], *mid[1]]
    f = [(0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0), (0, 1, 4, 5), (1, 2, 3, 4), (6, 11, 10, 7), (7, 10, 9, 8)]
    bm = geo.bmesh.new()
    vs = [bm.verts.new(q) for q in v]
    for q in f:
        bm.faces.new([vs[i] for i in q])
    return geo._link(name, bm, m)


def _arc(cx, cy, rx, ry, a0, a1, n=12):
    """Part of an oval, degrees counted from the right, against the clock."""
    t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(cx + rx * math.cos(q), cy + ry * math.sin(q)) for q in t]


# strokes of the name in a field of 4.2 x 7: round, even letters
LETTERS = {
    "C": [_arc(2.2, 3.5, 2.2, 3.5, 48, 312)],
    "O": [_arc(2.1, 3.5, 2.2, 3.5, 0, 360, 16)],
    "N": [[(0, 0), (0, 7)], [(0, 6.6), (4.2, 0.4)], [(4.2, 0), (4.2, 7)]],
    "S": [_arc(2.1, 5.2, 1.8, 1.8, 28, 250, 8) + _arc(2.1, 1.8, 2.0, 1.8, 70, -152, 8)],
    "U": [[(0, 7), *_arc(2.1, 2.4, 2.1, 2.4, 180, 360), (4.2, 7)]],
    "L": [[(0, 7), (0, 0), (3.6, 0)]],
}


def hood(m, arts):
    ob = _block("hood", 0, m["blue"])
    geo.bevel(ob, 3.2, 3, 15)
    geo.cut(ob, [_block("c", 3, None)], m["felt"])
    (n, y1), (w, y0) = lay.NOTCH
    geo.cut(ob, [geo.prism("c", [(-w, y0), (w, y0), (n, y1), (-n, y1)], "z", 150, 220, None)], m["blue"])
    out = [ob]
    (a, za), (b, zb), _ = lay.HOOD_FRONT
    lean = math.degrees(math.atan2(b - a, zb - za))
    for i, c in enumerate("CONSUL"):
        for line in LETTERS[c]:
            p = [((q[0] - 2.1) * 1.55, (q[1] - 3.5) * 1.12) for q in line]
            o = geo.pipe("hood_letter", p, 1.0, 0, m["dark"], 6, 1.4)
            z = 137
            geo.move(o, ((i - 2.5) * 21, a + (z - za) * math.tan(math.radians(lean)) - 0.6, z), (-lean, 0, 0))
            out.append(o)
    return out


def front_levers(m, arts):
    """The two levers with their cards at the ends of the hood's lower edge."""
    out = []
    for s in (-1, 1):
        out.append(wide(m, arts, "lever", 15, (s * 153, -74.7, 107.6), (1, 0, 0), (0, 8, 25)))
        ob = geo.box("lever_front", (17, 15, 7), (s * 153, -84, 112), m["key"], 1.6, 2)
        out.append(ob)
    return out


def covers(m, arts):
    out = []
    a, b = lay.COVER
    for s in (-1, 1):
        ob = geo.prism("cover", lay.COVER_SIDE, "x", s * a, s * b, m["blue"], 3.5, 3)
        out.append(ob)
    ob = geo.prism("cover_table", lay.TABLE_SIDE, "x", -a - 1, a + 1, m["blue"], 3, 3)
    out.append(ob)
    out.append(wide(m, arts, "tag", 34, (58, 168.6, 172), (-1, 0, 0), (0, 0, 1)))
    ys, zs = lay.PLATEN[:2]
    for s in (-1, 1):
        k, r = lay.KNOB
        ob = geo.loft("knob", [[geo.Vector((s * x, ys + q * math.cos(t), zs + q * math.sin(t))) for t in [2 * math.pi * i / 48 for i in range(48)] for q in [rr - (0.7 if i48(t) and rr > 18 else 0)]]
                               for x, rr in ((b + 1, 12), (b + 6, 12), (b + 6, r - 1), (b + 8, r), (k - 3, r), (k, r - 2.5), (k, 9), (k - 1.5, 8))], m["key"])  # fmt: skip
        out.append(ob)
    out.append(geo.cylinder("knob_ring", 23, -b - 14, -b - 5.5, "x", m["key"], (ys, zs), 28, 1.5))
    return out


def i48(t):
    return round(t / (2 * math.pi) * 48) % 2


def wire(m):
    """Bent wire behind the carriage that carries the sheet."""
    y = 158
    z = next(q[1] for q in path() if q[0] >= y) - 3.5
    pts = [(-150, y - 4, 194), (-150, y, z - 12), (-147, y, z - 3), (-138, y, z), (0, y, z), (138, y, z), (147, y, z - 3), (150, y, z - 12), (150, y - 4, 194)]
    return [geo.tube("wire_rest", pts, 1.7, m["bright"], 6, 3)]


def rear(m, arts):
    """What stands in the opening at the rear: a brass bracket with the relay contacts and its little board, on a dark back."""
    k = bits.Kit(arts["flat"])
    k.at(0, 0, 0)
    k.box(108, 3, 62, "dull", y=168, z=16)
    k.box(70, 34, 1.6, "gold", y=190, z=66)
    k.box(70, 1.6, 26, "gold", y=205, z=22)
    for i in range(11):
        k.box(3, 10, 5, "gold", x=(i - 5) * 6, y=210, z=19)
    k.box(2, 40, 52, "board", x=-43, y=190, z=18)
    for i in range(12):
        k.at(-44.6, 178 + 8 * (i % 3), 26 + 11 * (i // 3), 0, 90).tube([(1.4, -0.4), (1.4, 0.6)], "brass", "z", 6)
    k.at()
    for i in range(6):
        k.box(3.4, 26, 26, "relay" if i % 2 else "iron", x=(i - 2.5) * 9, y=190, z=36)
    k.tube([(2.6, -36), (2.6, 36)], "brass", "x", 8)
    for x in (-24, 24):
        k.at(x, 196, 68).screw(3.2)
    k.at()
    k.wire([(-42, 176, 60), (-30, 178, 73), (0, 182, 74), (32, 184, 72), (50, 176, 50)], 1.6, "green", 5)
    k.wire([(-40, 172, 40), (-10, 174, 30), (48, 172, 34)], 1.4, "wire", 5)
    k.box(32, 14, 11, "white", x=0, y=176, z=20)
    return [k.make("rear_unit", m["flat"])]


def cables(m, arts):
    """Two black signal leads with 26-pole plugs from the sides of the opening, the grey mains lead between them."""
    out = []
    for s in (-1, 1):
        out.append(geo.box("plug_fixed", (15, 40, 46), (s * 53, 194, 14), m["black"], 2, 2))
        path = [(s * 53, 212, 30), (s * 54, 238, 27), (s * 60, 262, 14), (s * 76, 292, 8), (s * 88, 306, 11)]
        out.append(geo.tube("lead", path, 6.2, m["lead"], 10, 4))
        x, y, z = s * 98, 334, 1
        out.append(geo.box("plug_hood", (78, 30, 24), (x, y, z), m["blue"], 5, 2))
        out.append(geo.box("plug_face", (80, 14, 22), (x, y + 20, z + 1), m["black"], 2, 2))
        out.append(wide(m, arts, "pins", 74, (x, y + 27.1, z + 12), (-1, 0, 0), (0, 0, 1)))
    out.append(geo.tube("lead_mains", [(6, 190, 24), (6, 226, 20), (8, 258, 6), (4, 300, 4), (0, 322, 6), (0, 332, 9)], 3.6, m["grey"], 8, 4))
    out.append(geo.cylinder("plug_mains", 17, 330, 352, "y", m["grey"], (0, 19), 20, 3))
    out.append(geo.box("plug_mains_neck", (30, 14, 16), (0, 354, 11), m["grey"], 5, 2))
    for s in (-1, 1):
        out.append(geo.cylinder("plug_pin", 2, 360, 379, "y", m["steel"], (s * 9.5, 19), 8, 0.6))
    return out
