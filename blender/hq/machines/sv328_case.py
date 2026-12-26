"""Spectravideo SV-328: the two halves of the case and what is fixed to them. Millimetres in the computer's own frame:
x to the right from the middle, y from the front edge to the rear, z from the underside of the base (the feet go lower).
Where each number was measured: sv328.sources.md."""

import math

import geo
from commodore import rounded
from machines import sv328_live as live
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, D, H = 410.0, 219.0, 69.0  # over all, without the feet
KINK, SHOULDER, SLOPE = 144.0, 55.6, 0.1291  # where the keyboard slope ends, height of the ledge behind it, rise of the slope
ANGLE = math.degrees(math.atan(SLOPE))
FOOT = 6.0  # the feet stand out this much below the base
WALL = 2.5
WELL = (-184.0, 183.0, 19.2, 135.0)  # keyboard opening: x, and distance up the slope
WELL_RIM = (-185.7, 186.0, 17.2, 136.6)  # the shallow step round it
FIELD = (49.0, 142.5, 66.0)  # sunk field of the slots and the cartridge door: x, x, height of its floor
LEFT, UP = (-1, 0, 0), (0, 0, 1)


def deck(y):
    return 37.0 + SLOPE * min(y, KINK) if y < KINK else SHOULDER


def seam(y):
    return 25.7 + 13.1 * min(y, KINK) / KINK


def on_slope(x, s, up=0.0):
    """A point of the keyboard slope: s up the slope from the front edge, `up` square to it."""
    a = math.atan(SLOPE)
    return Vector((x, s * math.cos(a) - up * math.sin(a), 37.0 + s * math.sin(a) + up * math.cos(a)))


def plan(hw, y0, y1, rf, rr, seg=6):
    """Outline from above, with a point on each side where the slope ends."""
    p = geo.rrect(2 * hw, y1 - y0, (rf, rr, rr, rf), seg, 0, (y0 + y1) / 2)
    n = seg + 1
    return [*p[:n], (hw, KINK), *p[n : 3 * n], (-hw, KINK), *p[3 * n :]]


def solid(name, loops, mat):
    """Stack of `plan` outlines whose lid and floor break at the end of the slope."""
    ob = geo.loft(name, loops, mat, False, False)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    rims = [e for e in bm.edges if e.is_boundary]
    n = len(loops[0])
    for ends in ([e for e in rims if max(v.index for v in e.verts) < n], [e for e in rims if min(v.index for v in e.verts) >= n]):
        kink = sorted({v for e in ends for v in e.verts if abs(v.co.y - KINK) < 1e-3}, key=lambda v: v.co.x)
        lid = bmesh.ops.edgeloop_fill(bm, edges=ends)["faces"]
        bmesh.utils.face_split(lid[0], kink[0], kink[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob)
    return ob


def soften(ob, r, seg, pick, angle=35):
    """Round the edges sharper than `angle` whose middle passes `pick`."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    lim = math.radians(angle)
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim and pick((e.verts[0].co + e.verts[1].co) / 2)]
    bmesh.ops.bevel(bm, geom=edges, offset=r, offset_type="OFFSET", segments=seg, profile=0.5, affect="EDGES", clamp_overlap=False, miter_outer="ARC", miter_inner="SHARP")
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob)
    return ob


def united(a, b):
    m = a.modifiers.new("u", "BOOLEAN")
    m.object, m.operation, m.solver = b, "UNION", "EXACT"
    geo.apply_mods(a)
    bpy.data.objects.remove(b)
    return a


def upper_mass(mat, t=0.0):
    """Solid of the upper half without its edge radii; `t` shrinks it by a wall."""
    low = -20 if t else 0.0
    a = [(205.0 - t, 0.0 + t, 0.4 + low), (203.6 - t, 1.0 + t, None)]
    rings = []
    for hw, y0, dz in a:
        z = (lambda x, y: seam(y) + dz) if dz is not None else (lambda x, y: deck(y) - t)  # noqa: B023
        rings.append(geo.xy(plan(hw, y0, 232, 9.5 - t * 0.6, 0.02), z))
    body = solid("upper", rings, mat)

    def box(z, x, y):
        return [(-x, y, z), (x, y, z), (x, 232, z), (-x, 232, z)]

    f = (68.7 - 55.4) / 7.5
    foot = [(46.0, 197.6), (H, 194.8)]
    hump = geo.hull("hump", box(foot[0][0], foot[0][1] - t, 144 - (55.4 - 46) / f + t), box(H - t, foot[1][1] - t, 144 + (H - 55.4) / f + t * 0.45), mat)
    united(body, hump)
    q = 219.0 - t
    back = geo.prism("t", [(q, 39.7), (q, -40), (260, -40), (260, 120), (q - 5.0, 39.7 + 53)], "x", -260, 260, None)
    geo.cut(body, [back])
    return body


def ramp_box(x0, x1, y0, y1, z0, z1, lean):
    """Cutter with sloping ends: wider by `lean` at the top."""
    a, b = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0 - lean, y0), (x1 + lean, y0), (x1 + lean, y1), (x0 - lean, y1)]
    return geo.loft("t", [geo.xy(a, z0), geo.xy(b, z1)], None)


def slope_cut(rings):
    """Cutter square to the keyboard slope: (outline, grown by, height above the slope)."""
    loops = []
    for (x0, x1, s0, s1), g, up in rings:
        q = geo.rrect(x1 - x0 + 2 * g, s1 - s0 + 2 * g, 1.2 + g, 3, (x0 + x1) / 2, (s0 + s1) / 2)
        loops.append([on_slope(x, s, up) for x, s in q])
    return geo.loft("t", loops, None)


def upper(m, arts):
    k = m["case"]
    ob = upper_mass(k)
    soften(ob, 2.3, 3, lambda c: c.z > seam(c.y) + 0.8)
    # the sunk field: open to the front and to the rear, its ends sloping
    x0, x1, z = FIELD
    geo.cut(ob, [ramp_box(x0 + 2.6, x1 - 2.6, 120, 240, z, z + 10, 2.6 * 10 / 3)])
    soften(ob, 0.7, 2, lambda c: x0 - 3 < c.x < x1 + 3 and c.z > z - 0.3 and 146 < c.y < 215.5, 25)
    # cartridge door: a pocket with sloping rear and sides, upright in front; behind it six blind grooves
    f, g = [(63.5, 156.4), (130.4, 156.4), (130.4, 177.2), (63.5, 177.2)], [(56.0, 156.4), (136.6, 156.4), (136.6, 181.7), (56.0, 181.7)]
    geo.cut(ob, [geo.loft("t", [geo.xy(f, 61.5), geo.xy(g, z), geo.xy(g, z + 3)], None)])
    geo.cut(ob, [geo.box("t", (80.5, 2.9, 14), (96.25, 187.6 + i * 5.0, 62.2), None, 0) for i in range(6)])
    soften(ob, 0.3, 1, lambda c: 55 < c.x < 137.5 and 156 < c.y < 215 and abs(c.z - z) < 0.05)
    # keyboard opening: a rounded rim, a narrow step, then straight down
    geo.cut(ob, [slope_cut([(WELL_RIM, 0.7, 4), (WELL_RIM, 0.7, 0.02), (WELL_RIM, 0.35, -0.12), (WELL_RIM, 0.1, -0.35), (WELL_RIM, 0, -1.7), (WELL, 0, -1.75), (WELL, 0, -9)])])
    hollow = upper_mass(None, WALL)
    geo.cut(hollow, [geo.box("t", (x1 - x0 + 5, 90, 30), ((x0 + x1) / 2, 180, 59.0), None, 0)])
    geo.cut(ob, [hollow])
    geo.cut(ob, [live.hole()], m["case"])  # under the cartridge door
    parts = [ob, geo.box("fill_dark", (386, 58, 0.6), (0, 181, 52.0), m["void"], 0), geo.box("fill_dark", (386, 18, 0.5), (0, 144, 50.6), m["void"], 0)]
    geo.cut(parts[1], [live.hole(0.6)], m["void"])
    parts += [live.door(m), *live.shaft(m)]
    parts += marks(m, arts)
    return parts


def marks(m, arts):
    r, u = (1, 0, 0), (0, 1, 0)
    p = [rounded(m, arts, "sticker", 120.1, 50.0, 0.4, (-11.2, 177.5, H + 0.12), r, u)]
    badge = geo.loft("badgeedge", [geo.xy(geo.rrect(90 - i, 16 - i, 1.2, 3, -130.2, 166.9), z) for i, z in ((0, H - 0.5), (0, H + 0.75), (0.5, H + 1.0))], m["black"])
    return [*p, badge, rounded(m, arts, "badge", 89.4, 15.4, 1.0, (-130.2, 166.9, H + 1.04), r, u)]


def slot(x, y, w, z0, z1, h=30.0, tall=None):
    return geo.box("t", (w, h, z1 - z0), (x, y, z0), None, 0)


VENTS = ((18, 137.6, 51.3, 175.4, 205.0), (20, 138.0, 36.0, 130.0, 160.0), (16, -49.0, -129.0, 100.0, 129.6), (16, -49.5, -128.6, 145.0, 175.0))


def arch(x0, x1, z0, z1, n=6):
    """Upright slot with a round top."""
    r, c = abs(x1 - x0) / 2, (x0 + x1) / 2
    return [(c - r, z0), (c + r, z0), *[(c + r * math.cos(math.pi * i / n), z1 - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]]


def lower(m, arts):
    k = m["case"]
    ring = lambda hw, y0, y1, rf, z: geo.xy(plan(hw, y0, y1, rf, 3.2), z)  # noqa: E731
    at = lambda d: lambda x, y: seam(y) + d  # noqa: E731
    out = [ring(189.6, 22.6, 209.8, 4, 0), ring(191.2, 20.6, 211.2, 5, 0.75), ring(191.9, 18.9, 211.9, 5.6, 2.4), ring(193.4, 5.6, 214.0, 7, at(-4.4)),
           ring(203.2, 1.9, 217.4, 8, at(-4.3)), ring(204.2, 0.9, 218.3, 9, at(-3.3)), ring(204.2, 0.9, 218.3, 9, at(-0.7)), ring(200.9, 4.2, 215.0, 6, at(-0.7)),
           ring(200.9, 4.2, 215.0, 6, at(-1.9)), ring(191.0, 8.2, 211.6, 5, at(-1.9)), ring(189.4, 21.0, 209.4, 4, WALL)]  # fmt: skip
    ob = geo.loft("lower", out, k)
    # openings of the floor
    for n, x0, x1, y0, y1 in VENTS:
        geo.cut(ob, [slot(x0 + (x1 - x0) * i / (n - 1), (y0 + y1) / 2, 2.3, -5, 6, y1 - y0) for i in range(n)])
    geo.cut(ob, [geo.prism("t", arch(157 - i * 5.0 - 1.35, 157 - i * 5.0 + 1.35, -4, 22), "y", 208.4, 240, None) for i in range(18)])
    # the three openings of the rear and the sunk field of the right side
    q = geo.rrect(95.5, 21.3, (0.3, 1.6, 1.6, 0.3), 3, -14.25, 8.65)
    geo.cut(ob, [geo.prism("t", q, "y", 206.4, 240, None)])
    geo.cut(ob, [geo.prism("t", geo.rrect(48.4, 21.4, (0.3, 1.6, 1.6, 0.3), 3, -112.8, 8.7), "y", 206.4, 240, None)])
    geo.cut(ob, [geo.prism("t", arch(-168.9, -149.1, -4, 28.1, 16), "y", 206.4, 240, None)])
    inner, outer = field(FIELD_IN), field(FIELD_OUT)
    far_out = [(y + (y - b) * 0.4, z + (z - c) * 0.4) for (y, z), (b, c) in zip(outer, inner, strict=True)]
    geo.cut(ob, [geo.loft("t", [geo.yz(inner, 180), geo.yz(inner, PLATE + 0.02), geo.yz(outer, 193.2), geo.yz(far_out, 193.9)], None)])
    geo.cut(ob, [geo.box("t", (6.2, 11.4, 6), (-173, 158.2, -3), None, 0)])  # opening over the channel switch
    parts = [ob, side_plate(m)]
    # sills under the two openings of the rear, one mould with the base
    for x0, x1, y0, y1, d in ((-72, 29, 180, 197.5, 4.2), (-65.6, 29, 195, 211.7, 4.2), (28, 40, 195, 211.7, 4.2), (-138, -84, 195, 211.7, 3.6)):
        s = geo.box("sill", (x1 - x0, y1 - y0, d + 0.4), ((x0 + x1) / 2, (y0 + y1) / 2, -d), k, 1.3, 2)
        parts.append(s)
    parts += [geo.box("nub", (2.4, 4, 4.6), (x, 211.6, -4.2), k, 1.0, 2) for x in (38.4, -64.4)]
    parts += feet(m)
    parts += under(m, arts)
    # the lip that centres the upper half: the floor of the groove between the halves, in the colour of the case
    band = [geo.xy(plan(202.4, 2.6, 216.6, 7.4, 2), at(d)) for d in (-1.2, 1.4)]
    parts.append(geo.loft("lip", band, m["groove"], False, False))
    return parts


PLATE = 191.2  # face of the sunk field of the right side
FIELD_IN = [(72.6, 5.0), (195.9, 5.0), (195.1, 27.6), (KINK, 27.6), (72.6, 20.4)]
FIELD_OUT = [(69.4, 2.6), (199.0, 2.6), (200.8, 34.9), (KINK, 34.9), (66.4, 27.9)]


def field(p):
    """Outline (y, z) with soft lower corners."""
    r = corners(p, 2.0, 3)
    return [*r[0:8], *p[2:]]


# the openings in it: y, z of the corners; measured on the plane x = PLATE from two photos
J1 = [(75.8, 19.9), (96.1, 19.9), (94.4, 9.1), (77.3, 9.1)]
J2 = [(110.0, 19.7), (130.1, 19.7), (128.8, 8.6), (111.5, 8.6)]
SWITCH, POWER = (138.5, 160.8, 10.9, 17.8), (169.5, 195.0, 8.2, 23.6)


def side_plate(m):
    ob = geo.prism("sideplate", [(71, 3.6), (197.2, 3.6), (197.2, 28.6), (KINK, 28.6), (71, 21.2)], "x", PLATE - 2, PLATE, m["case"])
    for q in (J1, J2):
        geo.cut(ob, [rounded_prism(q, 1.8, 180, 200)])
    for y0, y1, z0, z1 in (SWITCH, POWER):
        geo.cut(ob, [geo.prism("t", geo.rrect(y1 - y0, z1 - z0, 0.8, 2, (y0 + y1) / 2, (z0 + z1) / 2), "x", 180, 200, None)])
    return ob


def corners(q, r, n=4):
    """Polygon with its corners rounded by about r."""
    out = []
    for i, b in enumerate(q):
        a, c = Vector(q[i - 1]), Vector(q[(i + 1) % len(q)])
        b = Vector(b)
        p, s = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [tuple(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + s * t * t) for t in [j / n for j in range(n + 1)]]
    return out


def rounded_prism(q, r, a, b, mat=None):
    return geo.prism("t", corners(q, r), "x", a, b, mat)


def feet(m):
    p = []
    for x in (-157.5, 157.5):
        for y in (47.5, 192.0):  # the rear cones stop short of the arch of the DIN socket
            ring = lambda r, z: geo.xy([(x + r * math.cos(math.tau * i / 28), min(y + r * math.sin(math.tau * i / 28), 206.3)) for i in range(28)], z)  # noqa: B023, E731
            p.append(geo.loft("cone", [ring(16.8, 0.3), ring(16.6, -0.3), ring(12.4, -2.0), ring(10.5, -4.1), ring(10.1, -4.5), ring(8.9, -4.5), ring(8.9, -3.2)], m["case"], True, True))
            p.append(geo.loft("foot", [ring(8.7, -3.3), ring(8.7, -FOOT + 0.5), ring(8.2, -FOOT)], m["rubber"], False, True))
    return p


def under(m, arts):
    """Labels, screw holes and the plate of the channel switch, read with the rear of the machine up."""
    r, u, z = LEFT, (0, 1, 0), -0.07
    p = [rounded(m, arts, n, w, h, c, (x, y, z), r, u) for n, w, h, c, x, y in (
        ("model", 51.0, 39.6, 1.0, 0.5, 110.2), ("serial", 44.0, 6.2, 0.2, 2.0, 86.6), ("fcc", 102.0, 39.6, 0.4, 0.0, 55.2))]  # fmt: skip
    p.append(mark(m, arts, "pal", 20.0, (-50, 87, z), r, u))
    p.append(mark(m, arts, "qc", 13.0, (163, 84, z), (0.96, -0.28, 0), (-0.28, -0.96, 0)))
    p.append(rounded(m, arts, "inout", 57.0, 15.6, 0.2, (105.0, 60.6, z), r, u))
    for x, y in ((184.3, 204.0), (-184.3, 204.0), (-74.6, 204.2)):  # deep holes of the rear screws
        p.append(geo.cylinder("fill_hole", 4.0, z, z + 0.3, "z", m["void"], (x, y), 20))
        p.append(geo.cylinder("screw", 2.6, z - 0.04, z + 0.2, "z", m["screw"], (x, y), 12))
    a = math.atan2(24 - 2.4, 18.9 - 5.6)  # the sloping front
    for x in (-184.0, 1.0, 184.0):
        s = geo.cylinder("screw", 3.0, -0.3, 1.0, "z", m["screw"], (0, 0), 16, 0.5)
        c = [geo.box("t", v, (0, 0, 1.03), m["void"], 0) for v in ((3.4, 0.7, 0.02), (0.7, 3.4, 0.02))]
        for o in (s, *c):
            geo.move(o, (x, 12.0, 13.75), (180 - math.degrees(a), 0, 0))
            p.append(o)
    # raised frame round the channel switch
    x0, x1, y0, y1 = -188.0, -167.0, 144.0, 171.0
    q = [geo.xy(geo.rrect(x1 - x0 - 2 * i, y1 - y0 - 2 * i, 1.0, 2, (x0 + x1) / 2, (y0 + y1) / 2), z) for i, z in ((0, 0.2), (0, -1.0), (0.4, -1.4))]
    plate = geo.loft("switchplate", q, m["case"])
    geo.cut(plate, [geo.box("t", (6.2, 11.4, 9), (-173, 158.2, -6), None, 0)])
    p += [plate, geo.box("channel", (3.4, 4.6, 3.2), (-173, 160.6, 0.6), m["black"], 0.4, 1), geo.box("fill_channel", (9, 14, 0.4), (-173, 158.2, 3.6), m["void"], 0)]
    return p


def far(m):
    k = m["case"]
    a = geo.loft("f", [geo.xy(plan(205, 0, 219, 9, 1, 1), lambda x, y: seam(y) - 3.5), geo.xy(plan(205, 0, 219, 9, 1, 1), lambda x, y: deck(y) - 2), geo.xy(plan(202, 3, 216, 8, 1, 1), lambda x, y: deck(y))], k, False)
    b = geo.loft("f", [geo.xy(geo.rrect(384, 191, 4, 1, 0, 116.5), 0), geo.xy(geo.rrect(387, 208, 5, 1, 0, 110), lambda x, y: seam(y) - 3.5)], k, True, False)
    q = lambda x, y, z: [(-x, y, z), (x, y, z), (x, 217, z), (-x, 217, z)]  # noqa: E731
    c = geo.hull("f", q(197, 144, 55), q(194.8, 151.5, H), k)
    return [a, b, c]
