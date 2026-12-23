"""65 W mains adapter of the ThinkPad X200 with its two leads; it lies on the desk behind the machine's left side.

Lenovo 42T5283 (92P1154). Its proportions, label, lead relief and mains plug follow a photo from straight above; the
scale (108 x 46 x 29 mm) is an estimate, as no source gives the size.
"""

import math

import geo

L, W, H = 108.0, 46.0, 29.0
CORD, MAINS = 1.9, 3.1
PIP = [2 * math.pi * i / 10 for i in range(10)]
CHARGER = 38.5, 89.5  # the label, as drawn in x200_art


def brick(m, arts):
    """Adapter on its flat side, label up, length along X, head of the label at +X. The machine's lead leaves the +X end sideways."""
    out = []
    ob = geo.loft("brick", [geo.xy(geo.rrect(L - a, W - a, 2.6, 3), z) for a, z in ((2.4, 0.0), (0.6, 1.0), (0, 2.4), (0, H / 2 - 0.4), (0.7, H / 2 - 0.3), (0.7, H / 2 + 0.3), (0, H / 2 + 0.4),
                                                                              (0, H - 2.6), (0.6, H - 1.0), (2.4, H))], m["black"])  # fmt: skip
    x, y, e = -L / 2, -W / 2, 4.6  # the corner next to the bar strip is cut off
    geo.cut(ob, [geo.prism("c", [(x - 2, y - 2), (x + e + 2, y - 2), (x - 2, y + e + 2)], "z", -1, H + 1, None)])
    geo.cut(
        ob, [geo.prism("c", geo.rrect(20.4, 14.8, 4.0, 3, 0, H / 2), "x", -L / 2 - 2, -L / 2 + 3.0, None)], m["dark"]
    )
    geo.shade(ob, math.radians(24))
    out.append(ob)
    lh, lw = CHARGER
    out.append(geo.box("sheet", (lw + 0.4, lh + 0.4, 0.3), (0, 0, H - 0.12), m["label"], 0.12, 1))
    out.append(geo.decal("p_charger", lw, lh, (0, 0, H + 0.24), (1, 0, 0), (0, 1, 0), m["plate"], arts["charger"][0]))
    for x in (-1, 1):  # a round pip in each corner of the lid
        for y in (-1, 1):
            q = [
                geo.xy([(x * 49.6 + r * math.cos(t), y * 17.8 + r * math.sin(t)) for t in PIP], H + z)
                for r, z in ((1.9, -0.2), (1.8, 0.25), (1.1, 0.5))
            ]
            out.append(geo.loft("pip", q, m["black"], False, True))
    # fixed lead: a slanting root, then a slotted sleeve along the end, a little clear of it
    x = L / 2
    root = [(x - 0.4, 17.4), (x - 0.4, 4.6), (x + 0.9, 3.0), (x + 0.9, 0.0), (x + 6.6, 0.0), (x + 7.0, 11.0)]
    ob = geo.prism("collar", root, "z", H / 2 - 5.0, H / 2 + 5.0, m["cordc"])
    geo.shade(ob, math.radians(30))
    out.append(ob)
    st = [(3.0, 5.4, 9.0), (-6.6, 5.6, 8.0)]
    for i in range(5):
        y, w, h = -7.0 - i * 3.2, 5.7 - i * 0.1, 7.8 - i * 0.35
        st += [(y, w - 1.3, h - 1.3), (y - 1.1, w - 1.3, h - 1.3), (y - 1.2, w, h), (y - 3.1, w, h)]
    st.append((-24.4, 4.6, 5.0))
    ob = geo.loft(
        "collar", [geo.xz(geo.rrect(w, h, min(w, h) * 0.3, 3, L / 2 + 3.75, H / 2), y) for y, w, h in st], m["cordc"]
    )
    geo.shade(ob, math.radians(30))
    out.append(ob)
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
    st = [
        (0.0, 5.0),
        (0.0, 6.4),
        (0.03, 6.75),
        (0.62, 6.75),
        (0.64, 6.2),
        (0.68, 6.2),
        (0.70, 6.75),
        (0.78, 6.75),
        (0.80, 6.2),
        (0.84, 6.2),
        (0.86, 6.7),
        (0.97, 6.4),
        (1.0, 5.4),
    ]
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
    path = [(x + 1, y, z), (x - 12, y - 1, z - 2.5), (x - 26, y - 7, 5.5), (x - 34, y - 13, 7.6), (x - 60, y - 29, 7.6), (x - 78, y - 36, c), (x - 104, y - 34, c), (x - 122, y - 10, c), (x - 116, y + 26, c), (x - 98, y + 58, c), (bx - 1, by - 62, c),
            (bx, by - 36, 6.0), (bx, by - 12, bz - 1.6), (bx, by + 6, bz)]  # fmt: skip
    out.append(geo.tube("cord", path, c, m["cordc"], 8, 5))
    a, b = geo.Vector(path[3]), geo.Vector(path[4])
    d = (b - a).normalized()
    mid = (a + b) / 2
    st = [
        (0, 3.4),
        (0.02, 6.2),
        (0.06, 7.2),
        (0.2, 7.2),
        (0.22, 6.7),
        (0.26, 6.7),
        (0.28, 7.2),
        (0.44, 7.2),
        (0.46, 6.7),
        (0.5, 6.7),
        (0.52, 7.2),
        (0.7, 7.2),
        (0.72, 6.7),
        (0.76, 6.7),
        (0.78, 7.2),
        (0.94, 7.2),
        (0.98, 6.2),
        (1, 3.4),
    ]
    out.append(round_body("ferrite", mid - d * 14.6, mid + d * 14.6, st, m["cordc"], 18))
    # three-pole appliance plug at the adapter
    x, y, z = brick_in
    s = [
        (17.0, 11.6, 3.6, 2.5),
        (17.0, 11.6, 3.6, -5.0),
        (23.0, 15.4, 2.0, -5.0),
        (23.5, 16.0, 2.0, -5.6),
        (23.2, 16.0, 2.2, -17),
        (21.6, 15.4, 3.0, -21),
        (16.4, 13.0, 4, -28),
        (14.0, 12.0, 4, -35),
    ]
    for i in range(5):  # slotted relief
        q = -35.2 - i * 4.2
        s += [(10.8, 9.2, 3, q), (10.8, 9.2, 3, q - 1.5), (13.6, 11.6, 3.6, q - 1.6), (13.6, 11.6, 3.6, q - 4.1)]
    s += [(13.2, 11.2, 3.6, -59), (8, 8, 3.4, -60)]
    ob = geo.loft("c5plug", [geo.yz(geo.rrect(w, h, r, 3, y, z), x + q) for w, h, r, q in s], m["cordc"])
    geo.shade(ob, math.radians(35))
    out.append(ob)
    c = MAINS
    ex, ey, turn = end
    e = geo.Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0))
    zc = 18.0
    path = [
        (x - 50, y, z),
        (x - 62, y - 0.8, z - 1.0),
        (x - 77, y - 7, z - 7.6),
        (x - 95, y - 24, c),
        (x - 105, y - 58, c),
        (ex - e.x * 96, ey - e.y * 96, c),
        (ex - e.x * 66, ey - e.y * 66, zc - 6),
        (ex - e.x * 44, ey - e.y * 44, zc),
    ]
    out.append(geo.tube("mains", path, c, m["cordc"], 8, 5))
    # Schuko plug lying on its rim: ribbed relief, flared grip, drum with a notch for the earth spring on both flats
    p = geo.Vector((ex, ey, zc))
    st = [(0, 4.2)]
    for i in range(5):
        st += [
            (0.02 + i * 0.11, 5.6 + i * 0.3),
            (0.075 + i * 0.11, 5.6 + i * 0.3),
            (0.08 + i * 0.11, 4.5),
            (0.125 + i * 0.11, 4.5),
        ]
    st += [(0.6, 8.0), (0.7, 9.0), (0.97, 17.0), (1.0, 17.6)]
    out.append(round_body("schuko", p - e * 46, p, st, m["cordc"], 24))
    drum = geo.loft(
        "schuko",
        [ring(p + e * q, e, r, 44) for q, r in ((-0.6, 17.4), (0.6, 18.0), (17.4, 18.0), (18.2, 17.4))],
        m["cordc"],
    )
    cuts = [
        geo.move(geo.box("c", (30, 6.4, 4.0), (6.0, 0, 15.6 if f > 0 else -19.6), None, 0), p, (0, 0, turn))
        for f in (-1, 1)
    ]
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
    k = m["black"]
    path = [
        (x + 17, y, z),
        (x - 12, y - 1, z - 2.5),
        (x - 34, y - 13, 7.6),
        (x - 60, y - 29, 7.6),
        (x - 104, y - 34, 2),
        (x - 122, y - 10, 2),
        (x - 98, y + 58, 2),
        (bx, by - 40, 5),
        (bx, by + 20, bz),
    ]
    out = [geo.tube("cord", path, 2.0, k, 5, 3)]
    out.append(
        round_body("jackplug", (x + 34, y, z), (x - 2, y, z), [(0, 6.6), (0.48, 6.6), (0.52, 4.2), (1, 2.6)], k, 8)
    )
    out.append(
        round_body(
            "ferrite",
            (x - 34.5, y - 13.4, 7.6),
            (x - 59.5, y - 28.6, 7.6),
            [(0, 5), (0.08, 7.2), (0.92, 7.2), (1, 5)],
            k,
            8,
        )
    )
    x, y, z = brick_in
    ex, ey, turn = end
    e = (math.cos(math.radians(turn)), math.sin(math.radians(turn)))

    def on(q, side=0.0):
        return (ex + e[0] * q - e[1] * side, ey + e[1] * q + e[0] * side, 18)

    out.append(round_body("c5plug", (x, y, z), (x - 56, y, z), [(0, 10), (0.28, 10), (0.55, 6.2), (1, 6)], k, 6))
    out.append(
        geo.tube(
            "mains", [(x - 50, y, z), (x - 77, y - 7, 7), (x - 97, y - 26, 3), (*on(-96)[:2], 3), on(-44)], 3.1, k, 5, 3
        )
    )
    out.append(round_body("schuko", on(-46), on(18), [(0, 5), (0.42, 7.5), (0.54, 9), (0.71, 18), (1, 18)], k, 12))
    out += [round_body("pin", on(16, s), on(37.2, s), [(0, 2.4), (1, 2.2)], m["metal"], 6) for s in (-9.5, 9.5)]
    return out
