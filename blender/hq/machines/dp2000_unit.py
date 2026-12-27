"""Compaq Deskpro 2000, desktop case: front moulding, sheet cover, pan, front fittings.

Local frame: x 0 in the middle, y 0 at the foremost point (the nose of the skirt), z 0 the desk. `u` runs from the
left edge of the front, `v` up from the lower edge of the case, as measured in the photos: x = u - W/2, z = FEET + v.
Sources: dp2000.sources.md.
"""

import math

import commodore as cbm
import geo

from machines import dp2000_live as live

W, H, D, FEET = 449.8, 127.0, 424.7, 4.0
CASE = H - FEET  # height of the case without its feet
SEAM = 30.7  # joint between the front moulding and the sheet cover
T = 2.5
# height of the lip over the skirt along the front, u -> v
WAVE = [(-30, 60.2), (0, 60), (30, 59.7), (50, 58.7), (70, 57.3), (100, 54.5), (130, 51), (150, 47.5), (180, 43), (200, 39.5), (225, 33), (250, 27.5),
        (270, 23.5), (300, 20), (340, 18.7), (370, 19.5), (400, 22.5), (430, 27.5), (450, 30.5), (480, 36)]  # fmt: skip


def X(u):
    return u - W / 2


def Z(v):
    return FEET + v


def step(u):
    """The wave line, smooth between its measured points."""
    for i in range(1, len(WAVE) - 2):
        (a, _), (b, _) = WAVE[i], WAVE[i + 1]
        if a <= u <= b:
            p = [q[1] for q in WAVE[i - 1 : i + 3]]
            t = (u - a) / (b - a)
            return 0.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t**3)
    return WAVE[-2][1]


def arch(u):
    """The lower edge rises a little right of the middle."""
    return 2.2 * math.exp(-(((u - 345) / 85) ** 2))


def face(v):
    """Depth of the bulging upper face at height v."""
    return 9.6 + (5.1 * ((v - 72) / 51) ** 2 if v > 72 else 0.4 * ((72 - v) / 42) ** 2)


def skirt(u, v):
    """Depth of the hollow skirt: set back under the lip, running forward to the nose."""
    s = step(u)
    q = min(1.0, max(0.0, (s - v) / (s - 8.0)))
    return 16.4 * (1 - q) ** 1.25


def lean(v):
    """Backward lean of the upper face at v, degrees."""
    return math.degrees(math.atan(face(v + 0.5) - face(v - 0.5)))


def on_face(obs, u, v):
    """Parts built round the origin with their face at y 0 go to the point (u, v) of the upper face."""
    for ob in obs:
        geo.move(ob, (X(u), face(v), Z(v)), (-lean(v), 0, 0))
    return obs


def profile(u, i=0.0):
    """Outline of the front moulding at u in (y, z); `i` draws it in, for the rounded ends."""
    s, b = step(u), arch(u) + i
    t = CASE - i
    p = [(SEAM, t), (17.8 + i, t), (15.6 + i, t - 0.8), (14.6 + i, t - 2.6)]
    p += [(face(v) + i, v) for k in range(1, 8) for v in [t - 2.6 + (s + 1.6 - t + 2.6) * k / 7]]
    p += [(face(s) + 0.5 + i, s + 0.4), (face(s) + 1.8 + i, s), (16.6 + i * 0.6, s - 0.3)]
    p += [(skirt(u, v) + i, v) for k in range(1, 8) for v in [s - 0.9 + (8.6 - s + 0.9) * k / 7]]
    p += [(0.5 + i, 6.4 + b * 0.5), (1.8 + i, 3.0 + b), (3.4 + i, 0.8 + b), (5.4 + i, b), (SEAM, b)]
    return [geo.Vector((X(u), y, Z(v))) for y, v in p]


def hollow(u):
    """The room behind the moulding, open to the rear."""
    s, b = step(u), arch(u)
    p = [(SEAM + 6, CASE - T), (17.6, CASE - T)]
    p += [(face(v) + T, v) for k in range(5) for v in [CASE - 6 + (s + 4 - CASE + 6) * k / 4]]
    p += [(16.6 + T, s + 1.2)]
    p += [(skirt(u, v) + T + 0.4, v) for k in range(5) for v in [s - 3 + (9.5 - s + 3) * k / 4]]
    p += [(6.5, b + T), (SEAM + 6, b + T)]
    return [geo.Vector((X(u), y, Z(v))) for y, v in p]


def dip(u):
    """Lower edge of the diskette recess: level, with the finger dip in its middle."""
    q = max(0.0, 1 - ((u - 201.5) / 25.0) ** 2)
    return q * q * (3 - 2 * q)


def lens(k, y):
    """Outline of the diskette recess; k 0 on the face, 1 at the slot."""
    n, up, low = 40, [], []
    a, b = 149.7 + 5.5 * k, 254.2 - 5.0 * k
    end = 11.0 - 8.1 * k  # how far in the round ends reach
    for i in range(n + 1):
        t = math.cos(math.pi * i / n)
        u = (a + b) / 2 - (b - a) / 2 * t
        q = max(0.0, 1 - min(u - a, b - u) / end)
        e = max(0.0, 1 - q * q) ** 0.5
        c = 1 - ((u - 202) / 52.0) ** 2
        top = 103.2 + e * ((1 - k) * (4.4 + 2.3 * max(0, c)) + k * 2.9)
        bot = 103.2 - e * ((1 - k) * (5.7 + 7.0 * dip(u)) + k * (2.9 + 2.8 * dip(u) ** 3))
        up.append((X(u), Z(top)))
        low.append((X(u), Z(bot)))
    return [geo.Vector((x, y + (face(z - FEET) if y < 7 else 0), z)) for x, z in low + up[-2:0:-1]]


def bezel(m, arts):
    """Front moulding with everything cut through it."""
    k = m["bezel"]
    us = [(q, i) for i, q in geo.edge_arc(2.6, 3)] + [(12 + (W - 24) * j / 27, 0.0) for j in range(28)]
    us += [(W - q, i) for i, q in reversed(geo.edge_arc(2.6, 3))]
    ob = geo.loft("bezel", [profile(u, i) for u, i in us], k)
    room = geo.loft("s", [hollow(T + (W - 2 * T) * j / 14) for j in range(15)], None)
    # solid collars stay round the openings, as the moulding's walls run inwards there
    for u0, u1, v0, v1, y in ((147, 257, 76, 112, 21.5), (264, 420, 29.6, 118, 27), (149, 178, 60, 74, 16), (419.4, 449, 80, 113, 22)):
        geo.cut(room, [geo.box("s", (u1 - u0, y, v1 - v0), (X((u0 + u1) / 2), y / 2, Z(v0)), None, 0)])
    geo.cut(ob, [room], k)
    out = [ob]
    # name badge: groove, then the plate
    geo.cut(ob, on_face([geo.prism("s", geo.rrect(77.0, 20.0, 10.0, 9), "y", -5, 1.3, None)], 53.7, 99.2), k)
    seat = geo.prism("badgeseat", geo.rrect(75.4, 18.4, 9.2, 6), "y", -0.55, 1.4, k, 0.5, 2)
    plate = cbm.rounded(m, arts, "badge", 74, 17, 8.45, (0, -0.6, 0), (1, 0, 0), (0, 0, 1))
    line = geo.face("badgeline", [(x, 1.2, z) for x, z in geo.rrect(76.9, 19.9, 9.9, 6)], (0, -1, 0), m["groove"])
    out += on_face([seat, plate, line], 53.7, 99.2)
    # diskette recess and slot
    geo.cut(ob, [geo.loft("s", [lens(0, -4), lens(0, 0), lens(0.08, 0.9), lens(0.42, 3.4), lens(0.84, 5.4), lens(1, 6.6), lens(1, 26.0)], None)], k)
    geo.cut(ob, [geo.prism("s", geo.rrect(17.4, 7.1, 3.5, 6, X(231), Z(92.4)), "y", 0, 30, None)], k)

    def shield(w, h):  # finger scoop under the eject button: a shield that ends in a rounded point
        low = [(w / 2 * math.sin(t), -h * math.cos(t)) for t in (math.pi * (i / 16 - 0.5) for i in range(17))]
        return [(X(231) + (math.copysign(w / 2 * abs(2 * a / w) ** 1.24, a) if a else 0.0), Z(92.0) + b) for a, b in low]

    scoop = geo.loft("s", [geo.xz(shield(w, h), y) for w, h, y in ((19.2, 11.6, 5), (18.6, 11.0, 10.2), (17.0, 9.4, 11.8), (14.4, 6.6, 13.2))], None)
    geo.cut(ob, [scoop], k)
    # lamps with the little chute under each
    for u, v, chute in ((173.7, 91.2, 0), (152.4, 67.9, 1), (174.4, 67.9, 1)):
        geo.cut(ob, [geo.cylinder("s", 2.65, 0, 20, "y", None, (X(u), Z(v)), 20)], k)
        if chute:
            c = geo.loft("s", [geo.xz(geo.rrect(5.6, 8.6, 2.75, 5, X(u), Z(v - 1.4)), 6), geo.xz(geo.rrect(5.4, 8.2, 2.65, 5, X(u), Z(v - 1.4)), face(v) - 0.02),
                               geo.xz(geo.rrect(5.0, 5.0, 2.45, 5, X(u), Z(v)), face(v) + 1.9)], None)  # fmt: skip
            geo.cut(ob, [c], k)
    # drive opening: sloping lip, then straight through
    a, b, c, d = X(267), X(417), Z(32.5), Z(115)

    def frame(g, y, r):
        return [geo.Vector((x, y + (face(z - FEET) if y < 3 else 0), z)) for x, z in geo.rrect(b - a - 2 * g, d - c - 2 * g, r, 3, (a + b) / 2, (c + d) / 2)]

    geo.cut(ob, [geo.loft("s", [frame(-0.8, -6, 1.6), frame(-0.8, -0.3, 1.6), frame(0, 0.35, 1.0), frame(2.2, 15.6, 0.6), frame(2.2, 40, 0.6)], None)], k)
    # power button: shallow dish round an oval hole
    dish = geo.loft("s", [geo.xz([(w * x, h * z) for x, z in _oval(36)], y) for w, h, y in ((10.4, 12.4, -3), (10.0, 12.0, -0.1), (8.3, 10.3, 1.6), (8.3, 10.3, 20))], None)
    geo.cut(ob, on_face([dish], 434.5, 96.5), k)
    # intake of the front fan, in the underside behind the skirt
    geo.cut(ob, [geo.box("s", (190, 13.5, 12), (X(108), 20.5, 0), None, 1.0, 1)], k)
    return out


def _oval(n):
    return [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]


def _knob(name, r, y, depth, mat, x, z, n=16):
    """Round part with a domed edge, looking forward."""
    rings = [[(x + q * r * a, z + q * r * b) for a, b in _oval(n)] for q in (1, 0.98, 0.6)]
    return geo.loft(name, [geo.xz(p, y + d) for p, d in zip(rings, (depth, 0.45, 0), strict=True)], mat, False, True)


def mark(m, arts, name, h, at):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, at, (1, 0, 0), (0, 0, 1), m["decal"], rect)


def fittings(m, arts):
    """What sits in the moulding: button, lamps and their marks, stickers, the two blank bezels."""
    k, out = m["bezel"], []
    rings = [geo.xz([(w * x, h * z) for x, z in _oval(32)], y) for w, h, y in ((7.4, 9.4, 5), (7.4, 9.4, 0.0), (7.0, 9.0, -0.7), (5.6, 7.4, -1.15), (2.6, 3.6, -1.35))]
    btn = geo.loft("power", rings, m["button"], False, True)
    out += on_face([btn, mark(m, arts, "power", 6, (0, -1.42, 0))], 434.5, 96.5)
    out += live.tag("button_fd0", geo.box("eject", (15.2, 6, 5.0), (X(231), 14.0, Z(92.4) - 2.5), k, 2.2, 3))
    for name, u, v, c in (("fd0", 173.7, 91.2, "off"), ("power", 152.4, 67.9, "offgreen"), ("hd", 174.4, 67.9, "off")):
        out += live.tag("lamp_" + name, _knob("led", 2.45, face(v) + 0.6, 7, m[c], X(u), Z(v), 12))
    out += on_face([mark(m, arts, "lampmark", 7, (0, -0.05, 0))], 143.2, 67.4)
    out += on_face([mark(m, arts, "diskmark", 6, (0, -0.05, 0))], 166.9, 67.6)
    # sticker, laid on the hollow of the skirt
    rect = arts["intel"][0]

    def at(a, b):
        u, v = 14.6 + 18.5 * a, 16.4 + 23.5 * b
        return geo.Vector((X(u), skirt(u, v) - 0.18, Z(v)))

    out.append(geo.wrap_decal("intel", at, m["plate"], rect, 2, 8))
    a, b = X(269.3), X(414.7)
    for z0, z1, lip in ((75.6, 113.0, 1), (34.6, 72.4, 0)):
        prof = [(15.4, Z(z0)), (15.4, Z(z1)), (30, Z(z1)), (30, Z(z1) - 2), (17.1, Z(z1) - 2), (17.1, Z(z0) + 2), (30, Z(z0) + 2), (30, Z(z0))]
        ob = geo.prism("blank", prof, "x", a, b, k, 0.4, 2)
        out.append(ob)
        if lip:
            out.append(geo.box("blanklip", (b - a, 1.6, 1.4), ((a + b) / 2, 15.8, Z(z0) - 0.5), k, 0.4, 2))
    return out


FLAP = (X(202), 18.6, Z(104.7))  # hinge line of the diskette flap


def innards(m):
    """Stand-ins right behind the front: the diskette flap and the dark of the openings."""
    # its middle hangs lower, down to the ledge and a little into the finger dip; a thin gap stays under the ends
    low = [(157.2, 101.3), (173.6, 101.3), (173.6, 100.5), (185.5, 100.5), (190.5, 99.5), (213.0, 99.5), (218.0, 100.5), (230.0, 100.5), (230.0, 101.3), (246.8, 101.3)]
    pts = [(X(u), Z(v)) for u, v in [*low, (246.8, 105.8), (157.2, 105.8)]]
    door = live.tag("flap_fd0", geo.prism("fill_door", pts, "y", 18.0, 19.2, m["flap"], 0.25, 1))
    return [*door, *live.slot(m, X(154.6), X(249.8), Z(97.4), Z(106.4), 21.4, 90.0),
            geo.box("fill_gap", (146, 1.0, 5), (X(342), 19.0, Z(71.5)), m["void"], 0),
            geo.box("fill_dark", (100, 1.0, 6), (X(202), 22.4, Z(90)), m["void"], 0),
            geo.prism("fill_eject", geo.rrect(17.6, 7.3, 3.6, 6, X(231), Z(92.4)), "y", 13.6, 14.6, m["void"]),
            geo.box("fill_drives", (149, 1.0, 82), (X(342), 31.6, Z(33)), m["void"], 0),
            geo.box("fill_button", (20, 1.0, 26), (X(434.5), 24, Z(84)), m["void"], 0)]  # fmt: skip


def cover(m, arts):
    """Sheet cover: top and sides in one wrap, a flange turned in at the rear with mitred corners."""
    k, r = m["cover"], 2.4
    y0, y1 = SEAM + 0.8, D - 1.0

    def lp(i, y, foot=0.0):
        t, x = Z(CASE) - 0.3 - i, W / 2 - 0.2 - i
        rr = max(r - i, 0.4)
        arc = [(x - rr + rr * math.cos(a), t - rr + rr * math.sin(a)) for a in (math.pi / 2 * j / 4 for j in range(5))]
        pts = [(x, Z(0) + foot), *arc, *((-p, q) for p, q in reversed(arc)), (-x, Z(0) + foot)]
        return pts, y

    outer = [lp(0, y0), lp(0, y1 - 0.4), lp(0.35, y1 + 0.55), lp(1.2, y1 + 1.0), lp(11.2, y1 + 1.0, 0)]
    inner = [lp(11.2, y1), lp(1.0, y1), lp(1.0, y0)]
    ob = geo.loft("cover", [_open(p, y) for p, y in outer + inner], k, False, False, True)
    _cap_feet(ob)
    out = [ob]
    # raised tab in the middle of the top flange, and the joints of its corners
    tx, tz = -X(221), Z(CASE) - 11.4
    out.append(geo.prism("tab", [(tx - 10.5, tz), (tx + 10.5, tz), (tx + 5.8, tz + 7.6), (tx - 5.8, tz + 7.6)], "y", y1 + 0.6, y1 + 1.8, k, 0.5, 2))
    for s in (-1, 1):  # open joint, widest at the corner
        a, b = (s * (W / 2 - 2.0), Z(CASE) - 2.3), (s * (W / 2 - 11.8), Z(CASE) - 12.1)
        pts = [(a[0] + 0.75, a[1] - s * 0.75), (a[0] - 0.75, a[1] + s * 0.75), (b[0] - 0.3, b[1] + s * 0.3), (b[0] + 0.3, b[1] - s * 0.3)]
        out.append(geo.face("mitre", [(x, y1 + 1.08, z) for x, z in pts], (0, 1, 0), m["void"]))
    rect = arts["side"][0]
    out.append(geo.decal("d_side", 65, 7, (W / 2 - 0.15, SEAM + 37.5, Z(12.4)), (0, 1, 0), (0, 0, 1), m["decal"], rect))
    return out


def _open(pts, y):
    return geo.xz(pts, y)


def _cap_feet(ob):
    """The wrap is a loft of open sections: drop the faces that join its two feet across the machine."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bad = [f for f in bm.faces if max(v.co.x for v in f.verts) - min(v.co.x for v in f.verts) > 300 and max(v.co.z for v in f.verts) < FEET + 1]
    bmesh.ops.delete(bm, geom=bad, context="FACES")
    edges = [e for e in bm.edges if e.is_boundary]
    for s in (-1, 1):
        side = [e for e in edges if e.verts[0].co.x * s > 0]
        bmesh.ops.contextual_create(bm, geom=side)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob)


def pan(m, arts):
    """Galvanised bottom with its low walls, rubber feet, labels, slots and dimpled screws."""
    g, x, y0, y1 = m["galv"], W / 2 - 1.6, SEAM + 2.0, D - 2.6
    out = [geo.box("pan", (2 * x, y1 - y0, 1.0), (0, (y0 + y1) / 2, Z(0.2)), g, 0),
           geo.box("panfront", (2 * x, 1.0, 12), (0, y0 + 0.5, Z(0.2)), g, 0)]  # fmt: skip
    out += [geo.box("panwall", (1.0, y1 - y0, 22), (s * (x - 0.5), (y0 + y1) / 2, Z(0.2)), g, 0) for s in (-1, 1)]
    for fx in (-203, 203):
        for fy in (50, 404):
            rings = [geo.xy([(fx + r * a, fy + r * b) for a, b in _oval(18)], z) for r, z in ((9.6, 0), (11, 1.2), (11, FEET + 0.4))]
            out.append(geo.loft("foot", rings, m["rubber"], True, False))
    z = Z(0.2) - 0.06
    # seen from below with the front at the left, the label reads upright: its top points to +x
    out.append(geo.decal("p_under", 185, 46, (32, 156, z), (-1, 0, 0), (0, 1, 0), m["plate"], arts["underside"][0]))
    out.append(cbm.plate(m, arts, "partlabel", 47, 20, (-150, 224, z), (0, -1, 0), (-1, 0, 0)))
    for sx, sy in ((186, 66), (186, 200), (12, 76), (12, 200)):
        out.append(geo.box("panslot", (1.6, 19, 0.3), (sx, sy, z - 0.2), m["void"], 0))
    for sx, sy in ((-54, 230), (-56, 340), (-204, 180), (-206, 226), (-206, 330)):
        out.append(geo.cylinder("dimple", 8, z - 0.12, z, "z", m["steel2"], (sx, sy), 18))
        out.append(geo.cylinder("dimple", 5.4, z - 0.18, z, "z", m["dark"], (sx, sy), 14))
        out.append(geo.cylinder("panscrew", 3.6, z - 1.4, z, "z", m["steel"], (sx, sy), 12))
    for sx, sy in ((192, 300), (14, 294)):
        out.append(geo.box("hatch", (12, 17, 0.3), (sx, sy, z - 0.2), m["void"], 0))
        out.append(geo.box("hatchtab", (9, 14, 0.5), (sx + 1, sy, z - 0.45), g, 0))
    return out


def seam_cover(mat):
    """Far bake only: closes the joint behind the front moulding, too narrow for the far texture."""
    lps = [geo.xz(geo.rrect(W + 0.2, CASE + 0.2, 2.4, 2, 0, FEET + CASE / 2), y) for y in (SEAM - 1.2, SEAM + 1.6)]
    return geo.loft("cover", lps, mat, False, False)
