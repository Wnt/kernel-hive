"""IBM 14V colour display (6324-001), 1993: the monitor of the RS/6000 40P's special-price bundle, beside the rs6000 in the hall.

Every size of the head comes from three photos taken on a cutting mat with a printed inch grid: the cameras were solved from the grid, then
the case from all three pictures at once (mon_14v.sources.md). The tilt/swivel stand is in no photo and is an ESTIMATE.
Head frame: x 0 in the middle, y 0 the front at its middle, z 0 the lower edge of the front. `place` adds the stand and centres the foot.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from geo import Vector

from machines import mon_14v_art as print_art
from machines import paint, place
from machines.dim8100_live import tag
from machines.ibm_live import gather
from machines.pc300pl_monitor import flat_faces

try:
    import bmesh
except ImportError:  # the art stage runs outside Blender
    bmesh = None

ABOUT = {"lamp_monitor": {"on": "#63e04c"}}
# --- picture tube, millimetres
GLASS_W, GLASS_H, GLASS_R = 270.8, 203.3, 9.0  # visible outline in the bezel
TUBE_RADIUS, APEX = 575.0, 1.5  # sphere; its middle lies 1.5 behind the middle of the front
PICTURE = (256.0, 193.0)  # IBM's default picture; the largest is 270 x 202
CZ = 195.3

W, H, BOW = 366.0, 349.0, 1228.0  # front, and the radius of its bow
REAR, RIM = 409.5, 26.7  # rear edge of the housing; rear edge of the front moulding
STAND = 54.0  # height under the head, taken from IBM's total for the 14P with its stand
FOOT_Y = 178.0  # middle of the foot
FLAP = (-66.8, 111.5, 38.2)


def face(x):
    return x * x / (2 * BOW)


def glass(x, z):
    return geo.tube_y(x, z, CZ, APEX, TUBE_RADIUS)


def ring(w, h, r, cz, y, seg=4, n=10):
    return [Vector((x, y(x, z) if callable(y) else y, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def on_face(obs, x, z):
    """Parts made round the origin with their face at y 0, looking to -y, go onto the bowed front."""
    for ob in obs:
        geo.move(ob, (x, face(x), z), (0, 0, math.degrees(math.atan(x / BOW))))
    return obs


def lens(r, deep, x, z, y0):
    """Cutter for a round finger hollow."""
    big = (r * r + deep * deep) / (2 * deep)
    rows = []
    for i in range(6):
        q = max(r * i / 5, 0.05)
        rows.append((q, deep - (big - math.sqrt(big * big - q * q))))
    rows.append((r * 1.02, -4.0))
    loops = [[Vector((x + q * math.cos(a), y0 + d, z + q * math.sin(a))) for a in (2 * math.pi * k / 28 for k in range(28))] for q, d in rows]
    return geo.loft("s", loops, None)


# --- front


def bezel(m, arts):
    k, zm = m["mon"], H / 2

    def f(d):
        return lambda x, z: face(x) + d

    oz = (88.1 + 302.4) / 2
    loops = [ring(GLASS_W, GLASS_H, GLASS_R, CZ, lambda x, z: glass(x, z) + 2), ring(GLASS_W, GLASS_H, GLASS_R, CZ, lambda x, z: glass(x, z) - 0.4),
             ring(GLASS_W + 0.8, GLASS_H + 0.8, GLASS_R + 0.4, CZ, lambda x, z: glass(x, z) - 0.9), ring(280.0, 212.8, 12.2, oz, f(1.3)), ring(280.8, 213.6, 12.6, oz, f(0.35)), ring(281.8, 214.6, 13, oz, f(0))]  # fmt: skip
    for t in (0.33, 0.66):
        loops.append(ring(281.8 + (W - 6 - 281.8) * t, 214.6 + (H - 6 - 214.6) * t, 13 - 5 * t, oz + (zm - oz) * t, f(0)))
    loops += [ring(W - 2 * i, H - 2 * i, 10.5 - i, zm, f(a)) for i, a in geo.edge_arc(3.0, 3)]
    loops += [ring(W, H, 10.5, zm, RIM - 0.6), ring(W - 1.2, H - 1.2, 10, zm, RIM)]
    ob = geo.loft("bezel", loops, k, False, False, True)  # closed behind only while the openings are cut
    flat_faces(ob)
    x0, x1, z1 = FLAP
    geo.cut(ob, [geo.prism("s", [(x0, -1), (x1, -1), (x1, z1 - 1.5), (x1 - 1.5, z1), (x0 + 1.5, z1), (x0, z1 - 1.5)], "y", -6, 9, None)], m["dark"])
    geo.cut(ob, on_face([geo.box("s", (19.4, 12, 19.7), (0, 0, -9.85), None, 0)], 136.6, 29.6), m["dark"])
    geo.cut(ob, on_face([geo.box("s", (6.2, 7, 2.7), (0, 0, -1.35), None, 0)], 119.4, 21.8), m["lens"])
    geo.cut(ob, on_face([geo.prism("s", geo.rrect(28.8, 21.0, 10.4, 12), "y", -4, 1.0, None)], -150.0, 38.8), m["gap"])
    bm = bmesh.new()  # take the closing band out again
    bm.from_mesh(ob.data)
    inner = [q for q in bm.faces if any(abs(v.co.x) < GLASS_W / 2 + 0.3 and abs(v.co.z - CZ) < GLASS_H / 2 + 0.3 for v in q.verts) and any(v.co.y > RIM - 0.05 and max(abs(v.co.x) - W / 2, abs(v.co.z - zm) - H / 2) > -1 for v in q.verts)]
    bmesh.ops.delete(bm, geom=inner, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(24))
    # the rear of the front moulding, seen under the shoulder: a rim, a dark line and a flat wall
    back = geo.loft("bback", [ring(W - 1.2, H - 1.2, 10, zm, RIM, 4, 1), ring(W - 6, H - 6, 8, zm, RIM, 4, 1), ring(W - 6, H - 6, 8, zm, RIM - 1.5, 4, 1)], k, False, False)
    line = geo.loft("bline", [ring(W - 6, H - 6, 8, zm, RIM - 1.4, 4, 1), ring(W - 8.4, H - 8.4, 7, zm, RIM - 1.4, 4, 1)], m["void"], False, False)
    wall = []  # only the two lower corners show, beside the body and under the shoulder
    for sx in (-1, 1):
        x, z0 = W / 2 - 4.2, 4.2
        pts = [(sx * p, RIM - 0.4, q) for p, q in ((148, z0), (x - 7, z0), (x - 3.5, z0 + 0.9), (x - 0.9, z0 + 3.5), (x, z0 + 7), (x, 52), (148, 52))]
        wall.append(geo.face("bwall", pts, (0, 1, 0), k))
    for q in (back, line):
        look(q, (0, 1, 0))
    return [ob, back, line, *wall, *controls(m, arts)]


def look(ob, way):
    """Turn an open skin so that most of its area looks along `way`."""
    w = Vector(way)
    if sum(p.area * p.normal.dot(w) for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def controls(m, arts):
    k = m["mon"]
    x0, x1, z1 = FLAP[0] + 0.9, FLAP[1] - 1.1, FLAP[2] - 1.1
    pts = [(x, face(x)) for x in (x0 + (x1 - x0) * i / 18 for i in range(19))]
    flap = geo.prism("flap", [*pts, (x1, face(x1) + 6), (x0, face(x0) + 6)], "z", 0.6, z1, k, 0.55, 2)
    geo.cut(flap, [lens(6.6, 1.5, -48.9, 28.8, face(-48.9))])
    geo.shade(flap, math.radians(24))
    btn = geo.box("btn", (18.6, 9, 18.9), (0, 4.4, -9.45), m["button"], 0.7, 2)
    geo.cut(btn, [lens(6.0, 1.4, 0, 0.6, -0.1)])
    out = [flap, *on_face([btn], 136.6, 29.6)]
    out += on_face([capsule(m, arts)], -150.0, 38.8)
    out += on_face([decal(m, arts, "standby", 8.4)], 119.8, 35.3)
    # the lens of the lamp fills its window, set back a little from the face (F)
    out += tag("lamp_monitor", *on_face([geo.box("lamp", (5.9, 1.2, 2.4), (0, 1.0, -1.2), m["lens"], 0.25, 1)], 119.4, 21.65))
    out += on_face([decal(m, arts, "model", 14.6)], 93.6, 27.0)
    return out


def capsule(m, arts):
    """The badge plate, smooth all round."""
    w, h = 27.9, 20.1
    ob = geo.face("p_badge", geo.xz(geo.rrect(w, h, 10.0, 12), 0.1), (0, -1, 0), m["plate"])
    u0, v0, u1, v1 = arts["badge"][0]
    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = (u0 + (u1 - u0) * (c.x / w + 0.5), v0 + (v1 - v0) * (c.z / h + 0.5))
    return ob


def decal(m, arts, name, w):
    rect, asp = arts[name]
    return geo.decal("d_" + name, w, w / asp, (0, -0.1, 0), (1, 0, 0), (0, 0, 1), m["decal"], rect)


# --- housing: heights of its slopes at depth y


def top(y):
    return 269.6 - 0.0521 * (y - 143)


def under(y):
    return 4.0 + 0.2518 * (y - 27)


def half(y):
    return 151.0 - (y - 143) * 16 / 266.5


def box_top(y):
    """Top of the raised duct over the tube's neck."""
    return 272.6 + (388 - y) * 0.0449 if y > 241 else 279.2 + (241 - y) * 0.6357


def box_half(y):
    return 70.5 + (388 - y) * (4.5 / 147) if y > 241 else 75.0 + (241 - y) * (4.0 / 98)


def section(x, z0, z1, r1, r0, y):
    """Upright section with its own radii: upper corners r1, lower r0."""
    return [Vector((p, y, q)) for p, q in geo.rrect(2 * x, z1 - z0, (r0, r1, r1, r0), 4, 0, (z0 + z1) / 2)]


def shoulder(m):
    """The deep collar behind the front."""
    k = m["mon"]

    def lp(y, d=0.0, r=9.0):
        s = 180.6 - (y - 29) * 0.049 - d
        return section(s, 45.5 + (y - 29) * 0.0737 + d, 349.9 - (y - 27) * 0.052 - d, r, r, y)

    ob = geo.loft("shoulder", [lp(25.5, 0.5, 8.6), lp(31.4, 0.5, 8.6), lp(31.7), lp(141.2), lp(142.4, 0.5, 8.6), lp(143, 1.8, 8)], k, False, True)
    geo.shade(ob, math.radians(30))
    return [ob]


def body(m):
    k = m["mon"]

    def lp(y, d=0.0, yy=None, dz0=None):
        return section(half(y) - d, under(y) + (d if dz0 is None else dz0), top(y) - d, max(8.0 - d, 2), 2.0, y if yy is None else yy)

    y1 = REAR
    ob = geo.loft("body", [lp(26), lp(143), lp(276), lp(y1 - 1.2), lp(y1 - 0.4, 0.4), lp(y1, 1.3), lp(y1, 3.0, dz0=0.3), lp(y1, 3.4, y1 - 0.5, 0.3), lp(y1, 3.4, y1 - 7, 0.3)], k)
    cbm.paint(ob, m["void"], lambda f: f.center.y > 402 and f.normal.y > 0.9 and f.center.y < y1 - 5)
    # side grilles: a hollow each, 30 bars show between the slots
    for s in (-1, 1):
        geo.cut(ob, [ramp(s)], m["shade"])
    geo.shade(ob, math.radians(30))
    hole = geo.cylinder("s", 1.7, -half(241) - 0.06, -half(241) + 0.3, "x", m["void"], (241, 114), 14)  # small hole in the right side
    foot = geo.box("mount", (104, 106, 30), (0, 173, 0), k, 2, 2)  # the block the bare head rests on
    out = [ob, hole, foot]
    bars = []
    for i in range(31):
        y = 401.6 - 6.4 * i
        for s in (-1, 1):
            a, b = grille_x(y)
            if i in (0, 30):
                continue
            bars.append(((s * (a - 0.2), y, top(y) - 0.05), (s * (b + 0.2), y, top(y) - 0.05), 3.5, 3.4))
    out.append(slats("sidebars", bars, k))
    return out


def grille_x(y):
    """Inner and outer end of a side slot."""
    t = (399.3 - y) / 188
    return 87.4 + 9.9 * t, 125.4 + 6.6 * t


def ramp(s):
    ya, yb = 401.6 - 1.75, 209.6 + 1.75
    quad = [(s * grille_x(y)[i], y) for y, i in ((ya, 0), (ya, 1), (yb, 1), (yb, 0))]
    return geo.hull("s", [(x, y, top(y) - 3.6) for x, y in quad], [(x, y, top(y) + 4) for x, y in quad], None)


def slats(name, bars, mat, lean=(0, 0, -1), across=(0, 1, 0)):
    """Many plain bars in one mesh, each (end, end, thickness, depth), open below: `lean` is the way down, `across` the thickness."""
    bm = bmesh.new()
    d, t = Vector(lean), Vector(across)
    for a, b, thick, deep in bars:
        a, b = Vector(a), Vector(b)
        rows = [(-0.5, 1.0), (-0.5, 0.12), (-0.36, 0.0), (0.36, 0.0), (0.5, 0.12), (0.5, 1.0)] if thick > 3 else [(-0.5, 1.0), (-0.5, 0.0), (0.5, 0.0), (0.5, 1.0)]
        rings = [[bm.verts.new(p + t * thick * u + d * deep * v) for u, v in rows] for p in (a, b)]
        for i in range(len(rows) - 1):
            q = bm.faces.new((rings[0][i], rings[0][i + 1], rings[1][i + 1], rings[1][i]))
            q.normal_update()
            mid = q.calc_center_median() - ((a + b) / 2 + d * deep * 0.55)
            if q.normal.dot(mid) < 0:
                q.normal_flip()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def duct(m):
    """Raised duct over the neck: a level grille of 22 slots and a sloping one of 13 blades."""
    k = m["mon"]

    def lp(y, d=0.0, e=0.0):
        return section(box_half(y) - d, 240, box_top(y) - d, 1.6, 0.5, y + e)

    ob = geo.loft("duct", [lp(388, 0.8), lp(388, 0.2, -0.7), lp(386), lp(241), lp(142.5)], k)
    q = [(s * (box_half(y) - 4.6), y) for y, s in ((383.9, 1), (383.9, -1), (242.2, -1), (242.2, 1))]
    geo.cut(ob, [geo.hull("s", [(x, y, box_top(y) - 5) for x, y in q], [(x, y, box_top(y) + 5) for x, y in q], None)], m["shade"])
    n = Vector((0, 0.5365, 0.8439))  # out of the slope
    q = [Vector((s * (box_half(y) - 3.0), y, box_top(y))) for y, s in ((239.9, 1), (239.9, -1), (159.0, -1), (159.0, 1))]
    geo.cut(ob, [geo.hull("s", [p - n * 7 for p in q], [p + n * 5 for p in q], None)], m["shade"])
    geo.shade(ob, math.radians(30))
    low = [383.9 - 2.94 - 1.835 - 6.61 * i for i in range(21)]
    bars = [((-(box_half(y) - 4.8), y, box_top(y) - 0.05), (box_half(y) - 4.8, y, box_top(y) - 0.05), 3.67, 4.8) for y in low]
    out = [ob, slats("ductbars", bars, k)]
    blades = []
    for i in range(13):  # broad blades lying at 25 degrees to the slope, a narrow slot between them (R)
        y = 236.5 - 6.29 * i
        x = box_half(y) - 3.1
        blades.append(((-x, y, box_top(y) - 0.2), (x, y, box_top(y) - 0.2), 1.2, 6.0))
    out.append(slats("blades", blades, k, (0, 0.538, -0.843), (0, 0.843, 0.538)))
    return out


ARC = (151.0, 268.0, 70.0)  # outline of the cone on the shoulder: half width, height of its middle, height over it


def cones(m, n=9):
    """The part of the tube's cone that shows on either side of the duct."""
    out = []
    a, zc, b = ARC
    for s in (-1, 1):
        bm = bmesh.new()
        rows = []
        for i in range(n + 1):
            ang = math.radians(58.5) * i / n
            z = zc + b * math.sin(ang) if i else 262.0
            x0, x1 = a * math.cos(ang), 76.0
            y1 = 143 + 56.5 * math.sqrt(max(0.0, 1 - ((z - zc) / 62.5) ** 2)) if i else 199.5
            rows.append([bm.verts.new((s * (x0 + (x1 - x0) * t), 142 + (y1 - 142) * t, z)) for t in (0, 0.5, 1)])
        for p, q in zip(rows, rows[1:], strict=False):
            for j in range(2):
                bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
        out.append(look(geo._link("cone", bm, m["mon"]), (s, 1, 1)))
        geo.shade(out[-1], math.radians(50))
    return out


SLOTS = [-125.5 + 6.09 * i for i in range(42)]  # from the left as seen from behind


def rear(m, arts):
    """Panel set in the rim: rating label in its recess, row of upright slots open below."""
    k, y1 = m["mon"], REAR

    def lp(x, z1, r, y):
        return section(x, 100.9, z1, r, 0.6, y)

    ob = geo.loft("rpanel", [lp(128.9, 250.0, 5, y1 - 6.8), lp(128.9, 250.0, 5, y1 - 1.6), lp(128.4, 249.5, 4.6, y1 - 1.1), lp(127.0, 248.1, 4, y1 - 1.1), lp(126.6, 247.7, 4, y1 - 0.3), lp(126.2, 247.3, 4, y1)], k)
    geo.cut(ob, [geo.box("s", (216, 4, 32.5), (0.6, y1 + 1.0, 160.9), None, 0)])
    geo.cut(ob, [geo.box("s", (252.2, 12, 40), (0.65, y1 + 0.9, 90.7), None, 0)], m["shade"])
    geo.shade(ob, math.radians(30))
    out = [ob, cbm.plate(m, arts, "rating", 214.5, 31.4, (0.6, y1 - 0.85, 177.1), (-1, 0, 0), (0, 0, 1))]
    ribs = [-(a + b) / 2 for a, b in zip(SLOTS, SLOTS[1:], strict=False)]
    out.append(slats("ribs", [((x, y1 - 0.1, 101.0), (x, y1 - 0.1, 130.6), 3.6, 4.9) for x in ribs], k, (0, -1, 0), (1, 0, 0)))
    # cross-bars behind the slots, and the two shallow grooves in the middle
    out.append(slats("cross", [((-127, y1 - 3.4, z), (128, y1 - 3.4, z), 2.0, 1.6) for z in (105.5, 110.2, 114.9, 119.6, 124.3)], k, (0, -1, 0), (0, 0, 1)))
    out.append(slats("mid", [((-x, y1 - 1.2, 101.0), (-x, y1 - 1.2, 130.6), 2.9, 3.0) for x in (SLOTS[20], SLOTS[21])], k, (0, -1, 0), (1, 0, 0)))
    out.append(geo.face("ventdark", [(x, y1 - 5.0, z) for x, z in ((-125.3, 101.2), (126.6, 101.2), (126.6, 130.5), (-125.3, 130.5))], (0, 1, 0), m["void"]))
    # cord: comes out of the sloping underside near the rear; its place across is an estimate
    y, z = 385.0, under(385.0)
    n = Vector((0, 0.2442, -0.9697))
    u, v = Vector((1, 0, 0)), Vector((0, 0.9697, 0.2442))

    def turn(name, x, rows, mat):
        c = Vector((x, y, z))
        ob = geo.loft(name, [[c + n * d + (u * math.cos(a) + v * math.sin(a)) * r for a in (2 * math.pi * i / 18 for i in range(18))] for r, d in rows], mat, False, True)
        geo.shade(ob, math.radians(40))
        return ob

    out += [turn("cordwell", -50, [(9.0, 0.02), (8.9, 0.1)], m["void"]), turn("cord", -50, [(6.2, -1), (6.2, 5.0), (4.6, 6.5), (3.6, 6.6), (3.6, 13.0)], m["cord"])]
    return out


def stand(m, seg=9, light=False):
    """Tilt and swivel stand, all ESTIMATE but its height: round-cornered foot, dished neck, cradle under the mounting block."""
    k = m["mon"]

    def lp(w, d, r, z):
        return geo.xy(geo.rrect(w, d, r, seg, 0, FOOT_Y), z - STAND)

    if light:
        a = geo.loft("f", [lp(*q) for q in ((240, 228, 71, 0), (240, 228, 71, 10.2), (231, 219, 68, 13.2), (172, 166, 66, 20), (142, 138, 60, 27), (138, 134, 59, 29.2))], k, False, True)
        b = geo.loft("f", [lp(*q) for q in ((138, 134, 59, 29.2), (144, 140, 60, 30.4), (142, 136, 52, 42), (134, 126, 38, 54))], k, False, True)
        return [a, b]
    foot = geo.loft("sfoot", [lp(240, 228, 71, 0), lp(240, 228, 71, 9), lp(238, 226, 70, 11.2), lp(231, 219, 68, 13.2), lp(172, 166, 66, 20), lp(150, 146, 62, 23.5), lp(142, 138, 60, 27)], k)
    gap = geo.loft("sgap", [lp(136, 132, 58, 26), lp(136, 132, 58, 31)], m["dark"], False, False)
    cradle = geo.loft("scradle", [lp(143, 139, 60, 29.2), lp(142, 136, 52, 42), lp(138, 130, 40, 52), lp(134, 126, 38, 54)], k)
    for ob in (foot, cradle):
        geo.shade(ob, math.radians(35))
    return [foot, gap, cradle]


def materials(a):
    m = {
        "mon": pl.material("mon", "#cac5bc", 0.58, normal=0.4, grain=a),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/v14_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.52, tex=f"{a}/v14_plates.png"),
        "screen": pl.material("screen", "#171a1a", 0.2),
        "tube": pl.material("tube", "#171a1a", 0.2),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def art(a):
    return print_art.artwork(a)


def far(k):
    """Silhouette with few triangles."""
    zm = H / 2

    def lp(w, h, cz, y, r):
        return ring(w, h, r, cz, y, 2, 4)

    oz = 195.25
    front = [lp(GLASS_W, GLASS_H, CZ, lambda x, z: glass(x, z) - 0.4, 7), lp(281.8, 214.6, oz, lambda x, z: face(x), 11), lp(W - 3, H - 3, zm, lambda x, z: face(x), 9),
             lp(W, H, zm, lambda x, z: face(x) + 2.4, 10), lp(W, H, zm, RIM, 10), lp(W - 84, H - 70, zm + 14, RIM - 0.4, 7)]  # fmt: skip
    out = [geo.loft("f", front, k, False, False)]

    def sec(x, z0, z1, r, y):
        return [Vector((p, y, q)) for p, q in geo.rrect(2 * x, z1 - z0, (0.5, r, r, 0.5), 2, 0, (z0 + z1) / 2)]

    out.append(geo.loft("f", [sec(180.6, 45.5, 349.9, 7, 26.7), sec(175, 54, 343.9, 7, 143)], k, False, True))
    out.append(geo.loft("f", [sec(half(y), under(y), top(y), 6, y) for y in (26, REAR)], k, False, True))
    out.append(geo.loft("f", [sec(box_half(y), 250, box_top(y), 1, y) for y in (388, 241, 142)], k, True, False))
    for ob in cones({"mon": k}, 5):
        ob.name = "f"
        out.append(ob)
    out.append(geo.box("f", (104, 106, 30), (0, 173, 0), k, 0))
    return out + stand({"mon": k}, 3, True)


def build(a, arts):
    m = materials(a)
    glass_, edge = geo.crt_face(GLASS_W + 10, GLASS_H + 10, TUBE_RADIUS, APEX, CZ, PICTURE, m["screen"], m["tube"], corner=3.0)
    parts = [*bezel(m, arts), *shoulder(m), *body(m), *duct(m), *cones(m), *rear(m, arts), edge]
    base = stand(m)
    cbm.swatch([*parts, *base], arts["swatch"], m["plate"])
    to = (0, -FOOT_Y, STAND)
    place([*parts, *base, glass_], to)
    groups = {"monitor": parts, "stand": base}
    return {
        "groups": groups, "controls": gather(groups, ABOUT, {}), "glass": glass_, "ground": paint(m["mon"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048), "stand": (1024, 1024)},
        "far": lambda: place(far(m["mon"]), to),
    }  # fmt: skip
