"""65 W mains adapter of the ThinkPad X200 with its two leads; it lies on the desk behind the machine's left side.

The adapter's own size is an estimate (108 x 46 x 29 mm, in the proportions of the photo where it is held up).
"""

import math

import geo

L, W, H = 108.0, 46.0, 29.0
CORD, MAINS = 1.9, 3.1


def brick(m, arts):
    """Adapter on its flat side, label up, length along X; the machine's lead leaves at +X."""
    out = []
    ob = geo.loft("brick", [geo.xy(geo.rrect(L - a, W - a, 4.0, 4), z) for a, z in ((2.4, 0.0), (0.6, 1.0), (0, 2.4), (0, H / 2 - 0.4), (0.7, H / 2 - 0.3), (0.7, H / 2 + 0.3), (0, H / 2 + 0.4),
                                                                              (0, H - 2.6), (0.6, H - 1.0), (2.4, H))], m["black"])  # fmt: skip
    geo.cut(ob, [geo.prism("c", geo.rrect(20.4, 14.8, 4.0, 3, 0, H / 2), "x", -L / 2 - 2, -L / 2 + 3.0, None)], m["dark"])
    geo.shade(ob, math.radians(24))
    out.append(ob)
    out.append(geo.box("sheet", (90, 41, 0.3), (0, 0, H - 0.12), m["label"], 0.12, 1))
    out.append(geo.decal("p_charger", 88, 40, (0, 0, H + 0.24), (1, 0, 0), (0, 1, 0), m["plate"], arts["charger"][0]))
    # collar of the fixed lead, socket of the mains lead
    out.append(geo.loft("collar", [geo.yz(geo.rrect(w, h, 3, 3, 0, H / 2), L / 2 + x) for w, h, x in ((12, 10, -1), (12, 10, 2.0), (8, 7.4, 3.4), (5.6, 5.6, 4.6), (5.0, 5.0, 14.0))], m["cordc"]))
    return out


def ring(p, d, r, n=14):
    d = geo.Vector(d).normalized()
    s = d.cross(geo.Vector((0, 0, 1)))
    s = s.normalized() if s.length > 1e-4 else geo.Vector((1, 0, 0))
    u = s.cross(d)
    p = geo.Vector(p)
    return [p + s * r * math.cos(2 * math.pi * i / n) + u * r * math.sin(2 * math.pi * i / n) for i in range(n)]


def round_body(name, a, b, stations, mat, n=16):
    """Turned part between two points; stations are (place 0..1, radius)."""
    a, b = geo.Vector(a), geo.Vector(b)
    ob = geo.loft(name, [ring(a + (b - a) * t, b - a, r, n) for t, r in stations], mat)
    geo.shade(ob, math.radians(35))
    return ob


def plug(m, at, axis):
    """The machine's round plug, seated: grey moulding with rings and a notched relief. Returns parts and cord start."""
    a = geo.Vector(axis).normalized()
    p = geo.Vector(at)
    st = [(0.0, 5.0), (0.0, 6.4), (0.03, 6.75), (0.62, 6.75), (0.64, 6.2), (0.68, 6.2), (0.70, 6.75), (0.78, 6.75), (0.80, 6.2), (0.84, 6.2), (0.86, 6.7), (0.97, 6.4), (1.0, 5.4)]
    out = [round_body("jackplug", p + a * 0.2, p + a * 17.6, st, m["plug"], 20)]
    out.append(round_body("barrel", p - a * 9, p + a * 1, [(0, 3.6), (1, 3.6)], m["metal"], 14))
    q = p + a * 17.4
    ribs = []
    for i in range(5):
        r = 4.1 - i * 0.32
        ribs += [(i / 5, r), (i / 5 + 0.13, r), (i / 5 + 0.14, r - 0.9), (i / 5 + 0.195, r - 0.9)]
    out.append(round_body("relief", q, q + a * 17, ribs, m["plug"], 14))
    return out, q + a * 17


def leads(m, plugged, brick_out, brick_in, end):
    """Cord from the machine to the adapter with its ferrite, and the mains lead to a Schuko plug on the desk."""
    out = []
    x, y, z = plugged
    bx, by, bz = brick_out
    c = CORD
    path = [(x + 1, y, z), (x - 12, y - 1, z - 2.5), (x - 26, y - 7, 5.5), (x - 34, y - 13, 7.6), (x - 60, y - 29, 7.6), (x - 78, y - 36, c), (x - 104, y - 34, c), (x - 122, y - 10, c), (x - 116, y + 26, c), (x - 84, y + 62, c), (x - 40, y + 92, c), (x - 10, y + 124, c), (x - 8, y + 154, c),
            (x - 28, y + 170, 4), (bx + 16, by, bz - 3), (bx - 1, by, bz)]  # fmt: skip
    out.append(geo.tube("cord", path, c, m["cordc"], 8, 5))
    a, b = geo.Vector(path[3]), geo.Vector(path[4])
    d = (b - a).normalized()
    mid = (a + b) / 2
    st = [(0, 3.4), (0.02, 6.2), (0.06, 7.2), (0.2, 7.2), (0.22, 6.7), (0.26, 6.7), (0.28, 7.2), (0.44, 7.2), (0.46, 6.7), (0.5, 6.7), (0.52, 7.2), (0.7, 7.2), (0.72, 6.7), (0.76, 6.7), (0.78, 7.2), (0.94, 7.2), (0.98, 6.2), (1, 3.4)]
    out.append(round_body("ferrite", mid - d * 14.6, mid + d * 14.6, st, m["cordc"], 18))
    # three-pole appliance plug at the adapter
    x, y, z = brick_in
    s = [(17.0, 11.6, 3.6, 2.5), (17.0, 11.6, 3.6, 0.0), (18.6, 13.6, 4, -0.4), (18.6, 13.6, 4, -13), (15, 11, 4, -20), (9, 8, 3.6, -26), (7.4, 7.4, 3.4, -40)]
    ob = geo.loft("c5plug", [geo.yz(geo.rrect(w, h, r, 3, y, z), x + q) for w, h, r, q in s], m["cordc"])
    geo.shade(ob, math.radians(35))
    out.append(ob)
    c = MAINS
    ex, ey, turn = end
    e = geo.Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0))
    zc = 18.0
    path = [(x - 39, y, z), (x - 56, y - 1, z - 2.6), (x - 76, y - 7, z - 8), (x - 95, y - 24, c), (x - 105, y - 58, c), (ex - e.x * 96, ey - e.y * 96, c), (ex - e.x * 66, ey - e.y * 66, zc - 6), (ex - e.x * 44, ey - e.y * 44, zc)]
    out.append(geo.tube("mains", path, c, m["cordc"], 8, 5))
    # Schuko plug lying on its rim: ribbed relief, flared grip, drum with a notch for the earth spring on both flats
    p = geo.Vector((ex, ey, zc))
    st = [(0, 4.2)]
    for i in range(5):
        st += [(0.02 + i * 0.11, 5.6 + i * 0.3), (0.075 + i * 0.11, 5.6 + i * 0.3), (0.08 + i * 0.11, 4.5), (0.125 + i * 0.11, 4.5)]
    st += [(0.6, 8.0), (0.7, 9.0), (0.97, 17.0), (1.0, 17.6)]
    out.append(round_body("schuko", p - e * 46, p, st, m["cordc"], 24))
    drum = geo.loft("schuko", [ring(p + e * q, e, r, 28) for q, r in ((-0.6, 17.4), (0.6, 18.0), (17.4, 18.0), (18.2, 17.4))], m["cordc"])
    cuts = [geo.move(geo.box("c", (30, 6.4, 4.0), (6.0, 0, 15.6 if f > 0 else -19.6), None, 0), p, (0, 0, turn)) for f in (-1, 1)]
    geo.cut(drum, cuts)
    geo.shade(drum, math.radians(35))
    out.append(drum)
    side = geo.Vector((-e.y, e.x, 0))
    for f in (-1, 1):  # earth springs above and below, contact pins to the sides
        s = geo.box("earth", (15.0, 4.2, 0.6), (9.6, 0, 15.6 if f > 0 else -16.2), m["metal"], 0.2, 1)
        geo.move(s, p, (0, 0, turn))
        out.append(s)
        q = p + side * f * 9.5
        out.append(round_body("pin", q + e * 17, q + e * 37.2, [(0, 2.4), (0.94, 2.4), (1, 1.7)], m["metal"], 12))
    return out, path


def far_lead(m, plugged, brick_out, brick_in, end):
    x, y, z = plugged
    bx, by, bz = brick_out
    a = geo.tube("cord", [(x + 30, y, z), (x - 26, y - 7, 5.5), (x - 78, y - 36, 2), (x - 122, y - 10, 2), (x - 84, y + 62, 2), (x - 10, y + 124, 2), (x - 28, y + 170, 4), (bx - 15, by, bz)], 2.0, m["black"], 4, 2)
    x, y, z = brick_in
    ex, ey, turn = end
    e = (math.cos(math.radians(turn)), math.sin(math.radians(turn)))
    b = geo.tube("mains", [(x, y, z), (x - 72, y - 4, 3), (x - 97, y - 26, 3), (ex - e[0] * 96, ey - e[1] * 96, 3), (ex - e[0] * 44, ey - e[1] * 44, 18)], 3.1, m["black"], 4, 2)
    q = round_body("schuko", (ex - e[0] * 46, ey - e[1] * 46, 18), (ex + e[0] * 18, ey + e[1] * 18, 18), [(0, 5), (0.4, 8), (0.7, 18), (1, 18)], m["black"], 8)
    return [a, b, q]
