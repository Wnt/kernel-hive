"""Macintosh 16" Color Display (M1298, 1992) for any Macintosh of its time.

`display(m, arts)` -> (parts, glass): x = 0 the middle, y = 0 the corners of the bezel (its middle bows out to y = -19.4), z = 0 the desk.
`far(m)`: silhouette. `prints(put)`: artwork for the caller's atlas. `CORD`, `INLET`: where the video lead and the mains lead start.
Materials: case, steel, decal, plate, screen, tube and the plain colours of quadra800_art.SWATCH. Sizes and grades: quadra800/sources.md.
"""

import math

import geo
import ports
from apple_art import rainbow
from commodore import plate
from machines.quadra800.marks import icon, Label, NBOLD, SERIF, slots, vivid
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, LIFT = 406.0, 50.0  # width; the chin hangs this high over the desk
SAG, REAR = 19.4, 21.0  # bow of the front and of the rear face
H, STEP = 369.2, 28.6  # height of the front, of the chin's step
SEAM, BAND, ARC = 93.5, 108.0, 206.4  # y of the seam, of the shoulder's start and of its middle
BOXW, BOXY, BZ0, BZ1 = 176.5, 407.7, 48.5, 311.0  # rear box
RASTER, TUBE_R = (320.0, 236.0), 940.0
GZ = 199.6  # middle of the picture over the chin
INLET, CORD = (103.0, 91.6), (-102.5, 91.8)
GROOVES = [295.0 - 10.07 * i for i in range(24)]
TOPX = [(i - 16) * 10.5 for i in range(33)]


def bow(x):
    return -SAG * (1 - (x / 203.0) ** 2)


def rear(x):
    return BOXY + REAR * (1 - (x / 175.0) ** 2)


def on_front(parts, x, z, out=0.0):
    """Turn parts made round the origin, facing -y, onto the bowed front."""
    deg = math.degrees(math.atan(2 * SAG * x / 203.0**2))
    for o in parts:
        geo.move(o, (x, bow(x) - out, z), (0, 0, deg))
    return parts


def on_rear(parts, x, z, out=0.0):
    deg = -math.degrees(math.atan(2 * REAR * x / 175.0**2))
    for o in parts:
        geo.move(o, (x, rear(x) + out, z), (0, 0, deg))
    return parts


def curved(w, h, r, cz, y, n=12, seg=2):
    """Rounded rectangle in the front, bent to the bow of the bezel; y is added to it."""
    return [Vector((x, bow(x) + y, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def bezel(m):
    cz, h = (STEP + H) / 2, H - STEP
    oz, ow, oh = 199.6, 346.6, 263.0
    lp = [geo.xz(geo.rrect_n(404.8, h, 3, 2, 12, 0, cz), SEAM), curved(406, h, 3.4, cz, 3.2), curved(405, h - 1, 3.0, cz, 0.9), curved(402.4, h - 3.6, 2.4, cz, 0.0),
          curved(ow + 1.4, oh + 1.4, 5.4, oz, 0.0), curved(335.4, 252.4, 2.6, oz, 7.4), curved(334.6, 251.6, 2.4, oz, 8.4), curved(334.6, 251.6, 2.4, oz, 16)]  # fmt: skip
    return geo.loft("bezel", lp, m["case"], True, False)


def strip_plan(x0, x1, f, d0, d1, n=16):
    """Plan of a strip between two offsets of the curve f."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    return [(x, f(x) + d0) for x in xs] + [(x, f(x) + d1) for x in reversed(xs)]


DOMES, DZ, DR, DH = ((-144.2, "d_contrast"), (-87.6, "d_sun")), 7.4, 13.2, 3.4  # swellings for contrast and brightness: x, z, radius below the chin, height
KEYHOLE = (135.2, 169.8, 7.6, 20.8)  # opening of the power bar


def swell(x, z):
    """How far the chin's face stands out: two swellings that run out to nothing."""
    d = 0.0
    for cx, _ in DOMES:
        q = 1 - ((x - cx) ** 2 + (z - DZ) ** 2) / 15.2**2
        if q > 0:
            d += DH * q**1.5
    return d


def chin_outline(top):
    """Outline of the chin from the front, anticlockwise: [(x, z, outward normal)]; the lower edge dips round both swellings."""
    out = []

    def arc(cx, cz, r, a, b, n, sign=1):
        for i in range(n + 1):
            t = math.radians(a + (b - a) * i / n)
            c, s = math.cos(t), math.sin(t)
            out.append((cx + r * c, cz + r * s, (sign * c, sign * s)))

    def line(xs, z, nz):
        out.extend((x, z, (0.0, nz)) for x in xs)

    f = 3.0  # fillet between the straight edge and a swelling
    a = math.sqrt((DR + f) ** 2 - (DZ + f) ** 2)
    t = math.degrees(math.atan2(DZ + f, a))  # from the swelling's middle down to the fillet's middle
    arc(-199, 2, 2, 180, 270, 3)
    line((-185, -170), 0, -1)
    for k, (cx, _) in enumerate(DOMES):
        arc(cx - a, -f, f, 90, 90 - (90 - t) * 0.999, 3, -1)
        arc(cx, DZ, DR, 180 + t + 5, 360 - t - 5, 12)
        arc(cx + a, -f, f, 180 - t, 90, 3, -1)
        if k == 0:
            line((-122, -110), 0, -1)
    line((-62, -40, -20, 0, 20, 40, 60, 80, 100, 120, 135.2, 152.5, 169.8, 186), 0, -1)
    arc(199, 2, 2, 270, 360, 3)
    arc(199, top - 2, 2, 0, 90, 3)
    line((186, 169.8, 152.5, 135.2, *range(120, -201, -20)), top, 1)
    out.pop()
    arc(-199, top - 2, 2, 90, 180, 3)
    return out


def chin_skin(k):
    """The chin in one skin: face with its swellings, rounded edge, sides back to the seam. True normals, so that no line shows."""
    import bpy
    from mathutils.geometry import delaunay_2d_cdt

    rr, rim = 1.8, chin_outline(STEP - 1.6)

    def face(x, z):
        return bow(x) + 5.6 - swell(x, z)

    def normal(x, z, e=0.2):
        return Vector(((face(x + e, z) - face(x - e, z)) / (2 * e), -1.0, (face(x, z + e) - face(x, z - e)) / (2 * e))).normalized()

    inner = [(x - rr * n[0], z - rr * n[1]) for x, z, n in rim]
    x0, x1, z0, z1 = KEYHOLE
    xm = (x0 + x1) / 2
    hole = [(x0, z0), (xm, z0), (x1, z0), (x1, z1), (xm, z1), (x0, z1)]
    pts = inner + hole
    n = len(inner)

    def inside(q, poly):
        c = False
        for (ax, az), (bx, bz) in zip(poly, [*poly[1:], poly[0]], strict=True):
            if (az > q[1]) != (bz > q[1]) and q[0] < (bx - ax) * (q[1] - az) / (bz - az) + ax:
                c = not c
        return c

    for cx, _ in DOMES:
        pts.append((cx, DZ))
        for r, cnt in ((3.2, 8), (6.2, 14), (9.0, 18), (11.6, 22), (13.6, 24), (15.3, 24)):
            for i in range(cnt):
                t = 2 * math.pi * (i + 0.5 * (cnt % 4 == 2)) / cnt
                q = (cx + r * math.cos(t), DZ + r * math.sin(t))
                if inside(q, inner) and min((q[0] - a) ** 2 + (q[1] - b) ** 2 for a, b in inner) > 1.0:
                    pts.append(q)
    edges = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % 6) for i in range(6)]
    v2, _e, tris, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-5)
    vs = [(x, face(x, z), z) for x, z in v2]
    ns = [normal(x, z) for x, z in v2]
    fs = []
    for t in tris:
        c = (sum(v2[i][0] for i in t) / 3, sum(v2[i][1] for i in t) / 3)
        if inside(c, inner) and not inside(c, hole):
            fs.append(tuple(t))
    rows = []
    for deg in (0, 30, 60, 90, None):
        row = []
        for (x, z, o), (ix, iz) in zip(rim, inner, strict=True):
            side = Vector((o[0], 0, o[1]))
            t = math.radians(90 if deg is None else deg)
            y = SEAM if deg is None else face(ix, iz) + rr * (1 - math.cos(t))
            row.append(len(vs))
            vs.append((ix + rr * math.sin(t) * o[0], y, iz + rr * math.sin(t) * o[1]))
            ns.append((normal(ix, iz) * math.cos(t) + side * math.sin(t)).normalized())
        rows.append(row)
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            if b is rows[-1] and any(abs(rim[i][0] - cx) < 9.6 and abs(rim[j][0] - cx) < 9.6 and rim[i][1] < 0 for cx, _ in DOMES):
                near, far = [], []  # an opening for the wheel
                for q in (i, j):
                    for lst, d in ((near, 7.0), (far, 21.0)):
                        lst.append(len(vs))
                        vs.append((rim[q][0], bow(rim[q][0]) + 5.6 + d, rim[q][1]))
                        ns.append(ns[a[q]])
                fs += [(a[i], a[j], near[1], near[0]), (far[0], far[1], b[j], b[i])]
            else:
                fs.append((a[i], a[j], b[j], b[i]))
    me = bpy.data.meshes.new("chin")
    me.from_pydata(vs, [], fs)
    me.materials.append(k)
    for f in me.polygons:  # all faces the way their normals look
        if f.normal.dot(sum((ns[i] for i in f.vertices), Vector())) < 0:
            f.flip()
    me.update()
    ob = bpy.data.objects.new("caps_chin", me)  # "caps": geo.weigh leaves the normals alone
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(80))
    me = ob.data
    me.normals_split_custom_set([ns[lp.vertex_index] for lp in me.loops])
    return ob


def chin(m, arts):
    k, p = m["case"], [chin_skin(m["case"])]
    xs = [-201 + 402 * i / 20 for i in range(21)]
    x0, x1, z0, z1 = KEYHOLE
    ring = [(x, z0) for x in (x0, (x0 + x1) / 2, x1)] + [(x, z1) for x in (x1, (x0 + x1) / 2, x0)]
    p.append(geo.loft("powerwell", [[Vector((x, bow(x) + d, z)) for x, z in ring] for d in (5.6, 11)], m["gap"], False, True))
    step = [(x, bow(x) + 9) for x in xs] + [(200, SEAM), (-200, SEAM)]
    p.append(geo.prism("chinstep", step, "z", STEP - 2.4, STEP + 0.4, m["gap"]))
    bar = geo.prism("powerbar", strip_plan(x0 + 0.7, x1 - 0.7, bow, 4.2, 10.5, 4), "z", z0 + 0.7, z1 - 0.7, k)
    geo.bevel(bar, 0.9, 2, 40)
    p.append(bar)
    p += on_front([mark(m, arts, "d_power", 5.6, (0, -4.25 + 8.4, 0))], 152.5, 14.2, 0)
    for x, ic in DOMES:  # the wheel shows from below, behind the swelling
        q = [geo.cylinder("wheel", 11.6, 8, 20, "y", m["wheel"], (0, -1.2), 16), geo.box("wheelpit", (21, 15, 0.4), (0, 14, -7.6), m["gap"], 0), mark(m, arts, ic, 5.2, (0, -DH - 0.06, 0))]
        p += on_front(q, x, DZ, -5.6)
    p += on_front([mark(m, arts, "d_apple", 10.4, (0, -0.1, 0)), ], -166.4, 48.8)  # fmt: skip
    p += on_front([geo.box("lamp", (10, 0.5, 1.9), (0, -0.05, -0.95), m["ledoff"], 0)], 166.8, 47.4)
    return p


def groove_strip(name, mat, rect, at, along, up, length, height):
    ob = geo.decal(name, length, height, at, along, up, mat, rect)
    return ob


def shell(m, arts):
    """Rear half: band behind the seam, rounded shoulders, grooved box."""
    k, p = m["case"], []
    cz = H / 2
    p.append(geo.loft("band", [geo.xz(geo.rrect(w, h, 3, 3, 0, cz), y) for w, h, y in ((402, H - 2, SEAM - 1), (402, H - 2, SEAM + 0.7), (404.8, H, SEAM + 1.0), (404.4, H, BAND))], k, True, True))
    p.append(geo.loft("seam", [geo.xz(geo.rrect(401.4, H - 2.6, 2, 2, 0, cz), y) for y in (SEAM - 1.2, SEAM + 1.2)], m["gap"], False, False))
    sg = ARC - BAND
    big = (202.0**2 + sg * sg) / (2 * sg)
    arc = [(202 - 404 * i / 40, ARC - big + math.sqrt(big * big - (202 - 404 * i / 40) ** 2)) for i in range(41)]
    sh = geo.prism("shoulder", arc, "z", 0.0, H, k)
    y1 = 260.0
    geo.cut(sh, [geo.prism("c", [(BAND, H), (y1, H - 0.328 * (y1 - BAND)), (y1, H + 60), (BAND, H + 60)], "x", -260, 260, None)], k)
    geo.cut(sh, [geo.prism("c", [(BAND, 0), (y1, 0.655 * (y1 - BAND)), (y1, -60), (BAND, -60)], "x", -260, 260, None)], k)
    for s in (-1, 1):
        for z in (288.0, 87.0):
            hole = [(BAND + 1.4, z - 7.2), (BAND + 15, z - 7.2), *((BAND + 15 + 7.2 * math.cos(math.radians(t)), z + 7.2 * math.sin(math.radians(t))) for t in range(-75, 76, 25)), (BAND + 15, z + 7.2), (BAND + 1.4, z + 7.2)]
            a, b = sorted((s * 178, s * 215))
            geo.cut(sh, [geo.prism("c", hole, "x", a, b, None)], k)
            p.append(geo.cylinder("screw", 5.2, BAND + 1.2, BAND + 3.6, "y", m["white"], (s * 188.4, z), 12))
    p.append(sh)
    p += box(m, arts)
    return p


def box(m, arts):
    k, p = m["case"], []
    xs = [-BOXW + 2 * BOXW * i / 20 for i in range(21)]
    plan = [(-BOXW - 1.5, 125), (BOXW + 1.5, 125)] + [(x, rear(x)) for x in reversed(xs)]
    ob = geo.prism("box", plan, "z", BZ0, BZ1, k)
    geo.bevel(ob, 3.0, 2, 40)
    d, g = 2.2, 2.3
    tools = []
    for z in GROOVES:
        for s in (-1, 1):
            a, b = sorted((s * (BOXW - d), s * (BOXW + 9)))
            tools.append(geo.box("c", (b - a, 262, g), ((a + b) / 2, 272.5, z - g / 2), None, 0))
    geo.cut(ob, tools, k)
    geo.cut(ob, [geo.prism("c", strip_plan(-164.5, 164.5, rear, -d, 9, 10), "z", z - g / 2, z + g / 2, None) for z in (296.8 - 10.25 * i for i in range(9))], k)
    sg = ARC - BAND
    big = (202.0**2 + sg * sg) / (2 * sg)
    tops = []
    for x in TOPX:
        y0, y1 = ARC - big + math.sqrt(big * big - x * x) + 9, rear(x) - 3.4
        tops.append((x, y0, y1))
    geo.cut(ob, [geo.box("c", (g, b - a, 9), (x, (a + b) / 2, BZ1 - d), None, 0) for x, a, b in tops], k)
    pl_ = m["plate"]
    for i, z in enumerate(GROOVES):
        if i < 9 or i > 14:
            for s in (-1, 1):
                p.append(geo.decal("slits", 261, g, (s * (BOXW - d + 0.06), 272.5, z), (0, s, 0), (0, 0, 1), pl_, arts["d_slits"][0]))
    for z in (296.8 - 10.25 * i for i in range(9)):
        p.append(geo.wrap_decal("slits", lambda u, v, z=z: (-u * 328.4, rear(-u * 328.4) - d + 0.06, z + v * g), pl_, arts["d_slits"][0], 10, 1))
    for x, a, b in tops:
        u0, v0, u1, v1 = arts["d_slits"][0]
        f = (b - a) / 261
        p.append(geo.decal("slits", b - a - 0.4, g, (x, (a + b) / 2, BZ1 - d + 0.06), (0, 1, 0), (-1, 0, 0), pl_, (u0, v0, u0 + (u1 - u0) * f, v1)))
    back(m, arts, ob)
    return [ob, *p, *back_parts(m, arts)]


def back(m, arts, ob):
    """The stepped recess for labels and leads."""
    k = m["case"]
    geo.cut(ob, [geo.prism("c", strip_plan(-163.4, 163.4, rear, -1.6, 9, 14), "z", 57, 132.4, None)], k)
    geo.cut(ob, [geo.prism("c", strip_plan(-79, 79, rear, -1.6, 9, 8), "z", 120, 156.4, None)], k)
    geo.cut(ob, [geo.prism("c", strip_plan(80.4, 134.2, rear, -5.0, 9, 4), "z", 63, 128, None), geo.prism("c", strip_plan(-133.2, -76.6, rear, -5.0, 9, 4), "z", 62.4, 128, None)], k)
    tools = on_rear([geo.box("c", (29.4, 30, 38.4), (0, -9, -19.2), None, 0)], *INLET) + on_rear([geo.box("c", (7.2, 30, 23), (0, -6, -11.5), None, 0)], 148.7, 94.6)
    geo.cut(ob, tools, m["black"])


def back_parts(m, arts):
    p = []
    p.append(geo.wrap_decal("p_label", lambda u, v: (-u * 150.8, rear(-u * 150.8) - 1.5, 107.3 + v * 92), m["plate"], arts["d_rating"][0], 10, 1))
    p.append(geo.wrap_decal("p_sticker", lambda u, v: (-147 - u * 21, rear(-147 - u * 21) - 1.5, 94.6 + v * 70), m["plate"], arts["d_sticker"][0], 2, 1))
    # mains inlet: C14 upright, earth to the viewer's right
    q = [ports.turned("inlet", [(geo.rrect(38.2, 29.2, 1.4, 2), -6.4), (geo.rrect(38.2, 29.2, 1.4, 2), -2.4), (geo.rrect(36.8, 27.8, 1.2, 2), -1.6), (geo.rrect(31, 23.6, 1.0, 2), -1.6), (geo.rrect(29.6, 22.4, 1.0, 2), -6.5)], m["black"])]
    out = ports.iec_outline(27.4, 19.6, 5.0)
    body = geo.box("inletb", (36, 14, 27), (0, -13.6, -13.5), m["black"], 0)
    geo.cut(body, [geo.prism("c", out, "y", -19.4, 3, None)], m["black"])
    q += [body, ports.plate("iecfloor", out, 0, 0, -19.2, m["void"]), *ports.blades(m, 0, 0, -6.6)]
    for o in q:
        geo.move(o, (0, 0, 0), (0, 90, 0))
    p += on_rear(q, *INLET)
    left = (-1, 0, 0)
    for x in (116.4, -115.0):
        p += on_rear([geo.cylinder("screw", 5.4, -5.2, -2.6, "y", m["white"], (0, 0), 14), geo.box("cross", (5.4, 0.12, 1.1), (0, -2.58, -0.55), m["gap"], 0), geo.box("cross", (1.1, 0.12, 5.4), (0, -2.58, -2.7), m["gap"], 0)], x, 123.6)
    p += on_rear([mark(m, arts, "d_wave", 8.0, (0, -4.94, 0), left)], 100.5, 124.4)
    p += on_rear([mark(m, arts, "d_video", 7.6, (0, -4.94, 0), left)], -99.6, 122.6)
    p += on_rear([mark(m, arts, "d_chain", 8.4, (0, -1.54, 0), left)], 149.6, 121.0)
    # split cover with the fixed video lead
    for x, w in ((-88.4, 23.4), (-116.4, 29.8)):
        p += on_rear([geo.box("lid", (w, 3.4, 52.6), (0, -4.6, -26.3), m["case"], 0.7, 1)], x, 90.4)
    p += on_rear([geo.cylinder("grommet", 6.4, -3.4, -2.4, "y", m["gap"], (0, 0), 20)], *CORD)
    return p


def turned_z(name, rings, mat, cx, cy, n=32):
    """Round body on the desk: (radius, z) rings."""
    return geo.loft(name, [[Vector((cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in rings], mat)


def stand(m, arts):
    """Round foot with the swivel dish, the front segment and the rear socket box; z = 0 the desk."""
    k, p, cy = m["case"], [], 121.0
    p.append(turned_z("foot", [(131.4, 0), (133, 1.5), (133, 12.4), (132.4, 12.7), (132.4, 13.4), (133, 13.7), (132.4, 24), (130, 26), (121, 26.4), (119, 24)], k, 0, cy))
    p.append(turned_z("dish", [(117, 22), (117.6, 28), (112, 34), (98, 42), (84, 50), (72, 60), (66, 104)], k, 0, cy))
    p.append(geo.box("cradle", (244, 196, 12), (0, 262, LIFT + BZ0 - 9), k, 2.0, 2))
    r0, r1 = 128.0, 138.6
    a0 = math.asin(82.5 / r1)
    ang = [-a0 + 2 * a0 * i / 16 for i in range(17)]
    plan = [(r1 * math.sin(a), cy - r1 * math.cos(a)) for a in ang] + [(r0 * math.sin(a), cy - r0 * math.cos(a)) for a in reversed(ang)]
    seg = geo.prism("segment", plan, "z", 0.6, 25.4, k)
    geo.bevel(seg, 1.2, 1, 40)
    p.append(seg)
    for x, n in ((-73, "d_mic"), (73, "d_phones")):
        a = math.asin(x / (r1 + 0.1))
        p.append(mark(m, arts, n, 7.6, (x, cy - (r1 + 0.1) * math.cos(a), 13.6), (math.cos(a), math.sin(a), 0)))
    y0, y1 = 222.0, 315.0
    b = geo.box("rearbox", (204, y1 - y0, 27), (0, (y0 + y1) / 2, 0), k, 2.0, 2)
    geo.cut(b, [geo.box("c", (4.0, 84, 9), (x, 264, 24.6), None, 0) for x in range(-88, 89, 11)], k)
    rim = geo.xy(geo.rrect(204.5, y1 - y0 + 0.5, 2, 2, 0, (y0 + y1) / 2), 13)
    geo.cut(b, [geo.cylinder("c", 5.4, y1 - 2.4, y1 + 9, "y", None, (0, 13.4), 14)], m["black"])
    geo.cut(b, [geo.cylinder("c", 5.4, *sorted((s * 99.6, s * 110)), "x", None, (264, 13.4), 14) for s in (-1, 1)], m["black"])
    p += [b, geo.loft("boxline", [rim, [v + Vector((0, 0, 0.6)) for v in rim]], m["gap"], False, False)]
    for x in (-79, 79):
        p += ports.turned("jackring", [(ports.circle(4.4, 16), y1 - 0.2), (ports.circle(4.4, 16), y1 + 0.12), (ports.circle(2.0, 16), y1 + 0.12), (ports.circle(1.8, 16), y1 - 2)], m["black"], x, 13.4), ports.plate("jackhole", ports.circle(1.9, 12), x, 13.4, y1 + 0.02, m["void"])  # fmt: skip
    p.append(plate(m, arts, "d_din", 9.6, 9.6, (0, y1 - 2.3, 13.4), (-1, 0, 0), (0, 0, 1)))
    for s in (-1, 1):
        p.append(plate(m, arts, "d_din", 9.6, 9.6, (s * 99.7, 264, 13.4), (0, s, 0), (0, 0, 1)))
    return p + underside(m, cy)


def underside(m, cy):
    """Rubber pads, openings, clips and the pale label under the foot, flat."""
    p = []

    def flat(x, y, w, h, tone):
        p.append(geo.decal("under", w, h, (x, cy + y, -0.06), (-1, 0, 0), (0, 1, 0), m[tone], (0, 0, 1, 1)))

    flat(0, -51, 120, 42, "white")
    flat(0, 0, 25, 12, "pad2")
    for s in (-1, 1):
        flat(s * 79, -77, 14, 29, "pad2")
        flat(s * 77, 63, 25, 12, "pad2")
        for x, y, w, h in ((25, -122, 10, 9), (55, -90, 10, 9), (48, -11, 9, 8), (49, 60, 9, 8), (98, -66, 11, 13), (102, 37, 11, 13)):
            flat(s * x, y, w, h, "black")
    return p


def display(m, arts):
    body = [bezel(m), *chin(m, arts), *shell(m, arts)]
    # the picture is drawn on the glass itself: a cylinder, straight up and down
    glass, edge = geo.crt_face(336.4, 253.4, TUBE_R, 0.0, GZ, RASTER, m["screen"], m["tube"], 14, 0, 3)
    for o in (glass, edge):
        geo.move(o, (0, bow(0) + 9.4, 0))
    # behind the glass's rim, so that no light passes between glass and bezel
    dark = geo.loft("rim", [curved(338, 255, 3, GZ, 12.5), curved(334.8, 251.8, 3, GZ, 12.5)], m["void"], False, False)
    body += [edge, dark]
    for o in [*body, glass]:
        geo.move(o, (0, 0, LIFT))
    return [*body, *stand(m, arts)], glass


def cord_exit():
    """(point, direction) of the video lead at the split cover."""
    x, z = CORD
    return (x, rear(x) - 2.5, z + LIFT)


def far(m):
    k = m["case"]
    # open in the middle, or the front would hide the curved picture behind it
    f = [curved(335, 252, 2.4, GZ, 12, 4, 1), curved(335, 252, 2.4, GZ, 0, 4, 1), curved(406, H, 3, H / 2, 0, 4, 1), geo.xz(geo.rrect_n(404, H, 3, 1, 4, 0, H / 2), BAND)]
    ob = geo.loft("f", f, k, False, True)
    sg = ARC - BAND
    big = (202.0**2 + sg * sg) / (2 * sg)
    arc = [(202 - 404 * i / 12, ARC - big + math.sqrt(big * big - (202 - 404 * i / 12) ** 2)) for i in range(13)]
    sh = geo.loft("f", [[Vector((x, y, 0.655 * (y - BAND))) for x, y in arc], [Vector((x, y, H - 0.328 * (y - BAND))) for x, y in arc]], k)
    xs = [-BOXW + 2 * BOXW * i / 8 for i in range(9)]
    bx = geo.prism("f", [(-BOXW, 125), (BOXW, 125)] + [(x, rear(x)) for x in reversed(xs)], "z", BZ0, BZ1, k)
    out = [geo.move(o, (0, 0, LIFT)) for o in (ob, sh, bx)]
    return [*out, turned_z("f", [(133, 0), (133, 26), (66, 60), (66, 100)], k, 0, 121, 10), geo.box("f", (204, 93, 27), (0, 268, 0), k, 0)]


def rating():
    """150.8 x 92 mm, the number of the model but no serial."""
    a = Label(150.8, 92, 7, (217, 217, 219), (52, 54, 70))
    a.apple(4.6, 2.6, 7.6)
    a.text(16, 11.4, "Macintosh 16\" Color Display", 5.4, 75.5, SERIF)
    a.text(16.4, 20.4, "Apple Computer, Inc.", 2.5, 31, SERIF)
    a.lines(16.4, 24.6, 4.9, 2.1, (("Cupertino, California", 26), ("Family Number: M1298", 30)))
    a.box(16.4, 32.6, 47, 37.6)
    a.text(17.6, 36.3, "FCC ID: BCGM1298", 2.3, 25.6, NBOLD)
    a.text(50.4, 36.6, "Made in Japan", 2.3, 19.4, NBOLD)
    a.lines(16.4, 41.6, 2.85, 1.7, (("This device complies with Part 15 of the FCC Rules.", 50), ("Operation is subject to the following two conditions: (1)", 55), ("this device may not cause harmful interference, and (2) this", 58),
                                   ("device must accept any interference received, including", 54), ("interference that may cause undesired operation.", 47)))  # fmt: skip
    a.lines(16.4, 56.6, 2.7, 1.7, (("This product complies with DHHS Rules, 21 CFR,", 48), ("Subchapter J, applicable at date of manufacture.", 47)))
    a.lines(16.4, 63.8, 2.7, 1.7, (("This product complies with the requirements of EN 60950", 57), ("for a Class 1 device.", 21)))
    a.lines(17, 71.2, 3.0, 2.0, (("100\u2013240V~", 13), ("50/60 Hz", 10.6), ("1.6\u20130.8A", 10.6), ("90W", 5.4)))
    a.lines(17, 86.2, 2.1, 1.25, (("\u00a9 1991 Apple Computer, Inc. Apple, the Apple logo, and Macintosh are", 53), ("trademarks of Apple Computer, Inc., registered in the U.S.A. and other countries.", 59)))
    a.rule(77.4, 20, 77.4, 90)
    a.box(106, 23.4, 120.6, 27.0, fill=a.ink)
    a.text(108, 26.3, "CAUTION", 2.0, 10.6, "Nimbus Sans", a.bg)
    a.text(106.2, 31.2, "WARNING", 2.0, 14, "Nimbus Sans")
    for x in (99, 128):
        a.triangle(x, 29, 5.4)
    k = a.k
    a.d.line([(99 * k, 27.5 * k), (99 * k, 29.5 * k)], fill=a.bg, width=round(0.55 * k))
    a.d.ellipse([v * k for v in (98.7, 29.95, 99.3, 30.55)], fill=a.bg)
    a.d.line([(q * k, r * k) for q, r in ((128.3, 27.3), (127.4, 29.1), (128.5, 28.9), (127.8, 30.6))], fill=a.bg, width=round(0.4 * k))
    a.lines(80, 36.6, 2.8, 1.7, (("Warning: To prevent electrical shock, do not remove cover. No", 63), ("user-serviceable parts inside. Refer servicing to qualified service", 65), ("personnel.", 10.6)))
    a.lines(80, 46, 2.8, 1.7, (("Mise en Garde: Afin d'\u00e9viter tout risque d'\u00e9lectrocution, ne pas", 65), ("retirer le couvercle. Aucune pi\u00e8ce r\u00e9parable \u00e0 l'int\u00e9rieur.", 58), ("Pour r\u00e9paration, appeler un r\u00e9parateur qualifi\u00e9.", 48)))
    a.lines(80, 56, 2.8, 1.7, (("Om apparaten kopplas till ett utbrett ledningsn\u00e4t, skall den", 57), ("anslutas till jordat n\u00e4tuttag.", 27), ("Laite on liitett\u00e4v\u00e4 suojakosketinpistorasiaan.", 44)))
    a.lines(80, 66.4, 2.8, 1.7, (("Die in diesem Ger\u00e4t entstehenden R\u00f6ntgenstrahlen werden durch", 63), ("die eigensichere Kathodenstrahlr\u00f6hre ausreichend abgeschirmt.", 61)))
    a.triangle(87.4, 82, 9, False)
    a.text(80, 89.6, "T\u00dcV Rheinland", 1.7, 13.4, "Nimbus Sans:bold")
    return a.done()


def sticker():
    """The upright label, 70 x 21 mm: month of manufacture and bars that hold no number (no Code 39 letter has only two wide ones)."""
    import random

    ground = (207, 204, 194)
    a = Label(70, 21, 8, (214, 215, 222), (24, 24, 28))
    a.text(13.4, 4.4, "MANUFACTURED NOVEMBER 1992", 2.0, 45, "Nimbus Sans")
    dice, x = random.Random(5), 14.7
    for _letter in range(13):
        wide = dice.sample(range(9), 2)
        for i in range(9):
            w = 0.62 if i in wide else 0.27
            if i % 2 == 0:
                a.d.rectangle([v * a.k for v in (x, 5.6, x + w, 15.4)], fill=a.ink)
            x += w
        x += 0.27
    im = a.done()
    from PIL import Image, ImageDraw

    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255)
    out = Image.new("RGBA", im.size, (*ground, 255))
    out.paste(im, (0, 0), mask)
    return out.rotate(-90, expand=True)


def prints(put):
    put("d_apple", vivid(rainbow(260)))
    for n, s, w in (("contrast", 5, 0.45), ("sun", 5, 0.42), ("power", 4.6, 0.4), ("mic", 6.4, 0.42), ("phones", 6.4, 0.42), ("wave", 6.8, 0.5), ("video", 6.4, 0.45), ("chain", 7, 0.45)):
        put("d_" + n, icon(n, s, w))
    put("d_rating", rating())
    put("d_sticker", sticker())
    put("d_slits", slots(261, 2.3, 6, 6.05, 0.95, ribs=(150, 146, 134)))
    from machines.quadra800.marks import din_face

    put("d_din", din_face(4, (34, 34, 36)))


__all__ = ["cord_exit", "display", "far", "prints"]
