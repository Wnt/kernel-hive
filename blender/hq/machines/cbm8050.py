"""CBM 8050 dual disk drive as a desk mate: `drive(m, arts)` builds it round its own origin (middle of the footprint, desk level
z = 0, front -y). It is not hollow: its vents are 4 mm deep and black. Sources: cbm8032.sources.md.

m: paint, pan, bezel, print, steel, black, rubber, plate and the swatch colours of cbm8032_art.SWATCH; arts: cbm8050_art.pictures()
placed in the atlas of `plate`. SOCKET and INLET are where the IEEE-488 receptacle and the C14 inlet meet their plugs."""

import geo
from machines import cbm8032_kit as kit

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

Y0, FEET = -179.0, 13.0
T, FB, R, RB = (167.7, 0.0, 159.5), (177.5, -5.8, 35.2), (177.6, 358.7, 143.8), (190.4, 347.6, 31.6)  # right half: front, rear
PR = 349.7
SOCKET, INLET = (96.5, 357.6, 120.6), (-92.4, PR + 3.0, 29.0)


def flip(p):
    return Vector((-p.x, p.y, p.z))


def world(p):
    return (p[0], p[1] + Y0, p[2] + FEET)


def fy(z):
    """Depth of the sloping front at height z."""
    return FB[1] + (z - FB[2]) * (T[1] - FB[1]) / (T[2] - FB[2])


def ry(z):
    return RB[1] + (z - RB[2]) * (R[1] - RB[1]) / (R[2] - RB[2])


def lean(z):
    """Half width at the front."""
    return FB[0] + (z - FB[2]) * (T[0] - FB[0]) / (T[2] - FB[2])


def plane(o, right, up):
    """Matrix of a face: local x = right, y = out of the face, z = up."""
    r, u = Vector(right).normalized(), Vector(up)
    u = (u - r * u.dot(r)).normalized()
    n = u.cross(r)
    o = Vector(o)
    return Matrix(((r.x, n.x, u.x, o.x), (r.y, n.y, u.y, o.y), (r.z, n.z, u.z, o.z), (0, 0, 0, 1)))


def vents(ob, mat, rows, face):
    """Blind slots, cut in one go: rows of (count, first x, pitch, lower, upper edge); face y points out of the case."""
    tools = []
    for n, x0, p, a, b in rows:
        for i in range(n):
            x, z = x0 + i * p, (a + b) / 2
            # the sheet is a little twisted: find it under every slot
            hit, at, *_ = ob.ray_cast(face @ Vector((x, 30, z)), face.to_3x3() @ Vector((0, -1, 0)))
            dy = (face.inverted() @ at).y if hit else 0.0
            c = kit.pit(1.5, b - a, x, z)
            c.data.transform(face @ Matrix.Translation((0, dy, 0)))
            tools.append(c)
    geo.cut(ob, tools, mat)


def cover(m):
    """Sheet cover from the seam to the rear, vents on the top, both sides and the rear."""
    d = 8.9

    def quad(w1, y1, z1, w0, y0, z0):
        return [Vector((-w0, y0, z0)), Vector((w0, y0, z0)), Vector((w1, y1, z1)), Vector((-w1, y1, z1))]

    k = (T[0] + (R[0] - T[0]) * d / 359, FB[0] + (RB[0] - FB[0]) * d / 353)
    a = quad(k[0], T[1] + d, T[2] - 0.4, k[1], FB[1] + d, FB[2])
    b = quad(R[0], R[1], R[2], RB[0], RB[1], RB[2])
    ob = geo.loft("cover", [a, b], m["paint"])
    geo.bevel(ob, 1.6, 2, 30)
    tool = []
    for q, dy in ((a, -3.0), (b, -1.3)):  # inside of the sheet, up to z 92
        lo, hi = q[0], q[3]
        ends = [lo.lerp(hi, (z - lo.z) / (hi.z - lo.z)) + Vector((1.3, dy, 0)) for z in (12.0, 92.0)]
        tool.append([ends[0], flip(ends[0]), flip(ends[1]), ends[1]])
    tool = geo.loft("c", tool, None)
    geo.cut(ob, [tool], m["dark"])
    geo.cut(ob, [geo.box("c", (353.6, 40, 60), (0, 352, 18), None, 0)], m["paint"])
    up = Vector(R) - Vector(T)
    top = plane((0, *T[1:]), (1, 0, 0), (0, up.y, up.z))
    vents(ob, m["void"], [(70, -154.5, 4.478, a0, b0) for a0, b0 in ((24.2, 37.5), (44.8, 58.3), (65.9, 79.2), (86.6, 99.9))], top)
    back = plane((0, *RB[1:]), (-1, 0, 0), (0, R[1] - RB[1], R[2] - RB[2]))
    vents(ob, m["void"], [(48, -58.0, 4.40, z0 - RB[2], z1 - RB[2]) for z0, z1 in ((96.8, 110.3), (117.5, 131.3))], back)
    for q in (-1, 1):
        # local frame on the side: x to the rear on the left side, to the front on the right one
        p0, p1, p2 = (Vector((q * p[0], p[1], p[2])) for p in (FB, RB, T))
        way = (p1 - p0) if q > 0 else (p0 - p1)
        f = plane(p0, way, p2 - p0)
        rows = []
        for z0, z1 in ((92.3, 105.0), (112.6, 125.4)):
            x0 = 31.4 + 5.8
            rows.append((70, x0 if q > 0 else -(x0 + 69 * 4.51), 4.51, (z0 - FB[2]) * 1.004, (z1 - FB[2]) * 1.004))
        vents(ob, m["void"], rows, f)
    return ob


def frame(m):
    """Front frame: a cream moulding like a wide gate, 8.8 deep, open below."""
    top, h = 92.5, FB[2]
    out = [(-FB[0], h), (-lean(T[2]), T[2]), (lean(T[2]), T[2]), (FB[0], h), (156.8, h), (151.6, top), (-151.6, top), (-156.8, h)]
    pts = kit.round_poly(out, [3, 2.4, 2.4, 3, 0.8, 7, 7, 0.8], 3)
    ob = geo.loft("frame", [[Vector((x, fy(z) + d, z)) for x, z in pts] for d in (0, 8.6)], m["paint"])
    geo.bevel(ob, 0.9, 2, 40)
    return ob


def strip(m, arts):
    z0, z1 = 103.6, 150.6
    pts = kit.round_poly([(-157, z0), (157, z0), (151.2 + 0.4, z1), (-151.6, z1)], [0.4, 0.4, 4.5, 4.5], 4)
    ob = geo.loft("strip", [[Vector((x, fy(z) - d, z)) for x, z in pts] for d in (0.05, 0.5)], m["plate"])
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["badge8050"][0]
    for p in ob.data.polygons:
        front = p.normal.y < -0.9
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = (u0 + (u1 - u0) * (c.x / 314 + 0.5), v0 + (v1 - v0) * (c.z - z0) / 47) if front else (u0 + 0.002, v0 + 0.002)
    return ob


def unit(m, arts, x, name):
    """One drive face, built round x = 0 at its left edge: slot across, latch window with its flap, lamp, number."""
    f = -1.0
    a = geo.box("face", (140, 9, 60.5), (70, f + 4.5, 33.1), m["bezel"], 0.9, 2)
    b = geo.box("face", (139, 8, 19.4), (70, f + 5.0, 13.6), m["bezel"], 0.9, 2)

    def tool(w, h, cx, cz, d0, d1, grow):
        return geo.loft("c", [geo.xz(geo.rrect(w + 2 * g, h + 2 * g, 0.5, 1, cx, cz), y) for g, y in ((grow, f - 0.5), (grow, f), (0, d0), (0, d1))], None)

    geo.cut(a, [tool(134.4, 7.0, 69.0, 71.0, f + 3.0, f + 3.8, 1.5)])
    geo.cut(a, [geo.box("c", (131, 20, 3.4), (69, f + 5, 69.3), None, 0)], m["void"])
    geo.cut(a, [tool(46.6, 50.0, 69.4, 63.0, f + 2.0, f + 12, 1.2)], m["dark"])
    o = [a, b]
    # the window: roof slope above, the pressed flap below, black between them
    w0, w1 = 46.2, 92.6
    o.append(geo.prism("roof", [(f + 2.6, 88.4), (f + 12, 88.4), (f + 12, 72.5), (f + 8.8, 72.5)], "x", w0, w1, m["black"]))
    o.append(geo.box("fill_gap", (47, 0.5, 40), (69.4, f + 13, 50), m["void"], 0))
    o.append(geo.prism("flap", [(f + 2.4, 39.4), (f + 2.4, 41.2), (f + 3.6, 43.2), (f + 4.2, 57.0), (f + 2.4, 58.6), (f + 3.2, 60.2), (f + 12, 66.6), (f + 12, 39.4)],
                       "x", w0 + 1.6, w1 - 1.4, m["black"], 0.4, 1))  # fmt: skip
    lx, lz = 108.8, 84.6
    o.append(front_lathe("lamprim", [(3.6, f + 0.4), (3.6, f - 0.5), (2.9, f - 0.8), (2.6, f - 0.5)], lx, lz, m["black"], 16))
    o.append(front_lathe("lamp", [(2.6, f + 0.2), (2.5, f - 1.2), (1.6, f - 2.0), (0.6, f - 2.3)], lx, lz, m["led"], 14))
    o.append(geo.decal("p_" + name, 21.5, 6.84, (105.6 if name == "drive1" else 103.6, f - 0.06, 60.0), (1, 0, 0), (0, 0, 1), m["plate"], arts[name][0]))
    for ob in o:
        geo.move(ob, (x, 0, 0))
    return o


def front_lathe(name, rings, x, z, mat, n):
    return kit.lathe(name, rings, x, z, mat, n)


def inside(ob, mat, ring):
    """Give the walls of a lofted barrel from the given ring inwards another material."""
    n = (len(ob.data.polygons) - 2) // (len(ob.data.vertices) // ob.data.polygons[-1].loop_total - 1)
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        if p.index >= n * ring and p.normal.y > -0.9:
            p.material_index = 1


def socket(m):
    """24-way IEEE-488 receptacle: six-sided flange, D-shaped shroud, tongue with 12 + 12 contacts, two threaded posts."""
    cx, _, cz = SOCKET
    y = ry(cz)
    pts = [(-21.5, -9.6), (21.0, -9.6), (28.2, -1.5), (28.2, 1.5), (21.5, 9.6), (-21.5, 9.6), (-28.2, 1.5), (-28.2, -1.5)]
    pts = [(cx + a, cz + b) for a, b in kit.round_poly(pts, [1, 1, 4, 4, 1, 1, 4, 4], 3)]
    fl = geo.prism("flange", pts, "y", y - 0.5, y + 2.6, m["black"], 0.4, 1)

    def dee(g, d):
        q = [(-15.2 - g, 7.2 + g), (-17.9 - g, -7.2 - g), (17.9 + g, -7.2 - g), (15.2 + g, 7.2 + g)]
        return [Vector((cx + a, d, cz + b)) for a, b in kit.round_poly(q[::-1], 4.6, 3)]

    o = [fl, geo.loft("shroud", [dee(0, y + 2), dee(0, y + 9.6), dee(-0.5, y + 10.4), dee(-1.6, y + 10.4), dee(-2.0, y + 9.8), dee(-2.0, y + 3.0)], m["black"])]
    inside(o[1], m["dark"], 3)
    o.append(geo.box("tongue", (27.6, 6.4, 3.6), (cx, y + 6, cz - 1.8), m["black"], 0.3, 1))
    for i in range(12):
        for s in (-1, 1):
            o.append(geo.box("contact", (1.2, 6.0, 0.5), (cx + (i - 5.5) * 2.159, y + 6.4, cz + s * 2.0 - 0.25), m["gold"], 0))
    for s in (-1, 1):
        x = cx + s * 23.5
        o.append(kit.lathe("post", [(4.4, y + 2), (4.4, y + 7.6), (4.0, y + 8.2), (2.5, y + 8.2), (2.4, y + 3.0)], x, cz, m["black"], 14))
        inside(o[-1], m["dark"], 3)
    return o


def rear(m, arts):
    y = PR
    o = []
    for x in (151.7, 75.2, 0, -75.2, -151.7):
        o.append(kit.screw(m, x, ry(82.8), 82.8, 4.2, 20 + x))
    for pair in kit.hinge(m, 26, 351.0, 73.6):
        o += pair
    o += kit.stud(m, 83.7, y, 50.5)
    o += [kit.screw(m, -61.4, y, 28.5, 4.0, 15, m["black"]), kit.screw(m, -72.4, y, 28.8, 3.8, 40), kit.screw(m, -111.6, y, 28.8, 3.8, 5),
          kit.screw(m, -167.4, y, 27, 4.0, 60, m["black"])]  # fmt: skip
    o += kit.inlet(m, INLET[0], y, INLET[2], m["black"], "steel")
    o += kit.fuse(m, -128.4, y, 24.0, -5)
    o += kit.rocker(m, -150.2, y, 30.4)
    s = y + 0.12
    for n, w, h, r, x, z, t in (("shock", 74, 12, 2.2, 131.6, 7.8, 0), ("csa_drive", 49.5, 30, 2.6, 61.8, 16.6, 0.4), ("fuse_drive", 50, 30, 2.6, -13.2, 56.4, 0.6),
                                ("plate_drive", 60, 36, 2.4, -13.8, 21.2, 0.6), ("off", 14.4, 8.4, 1.4, -152.4, 50.4, 0)):  # fmt: skip
        o.append(kit.label(m, arts, n, w, h, r, (x, s, z), t))
    return o


def pan(m):
    a, b = (164.0, 1.1), (173.9, PR)

    def lp(z, g=0.0):
        return [Vector((-a[0] + g, a[1] + g, z)), Vector((a[0] - g, a[1] + g, z)), Vector((b[0] - g, b[1] - g, z)), Vector((-b[0] + g, b[1] - g, z))]

    ob = geo.loft("pan", [lp(0, 1.4), lp(0.4, 0.4), lp(1.4), lp(74.6)], m["pan"])
    geo.cut(ob, [geo.box("c", (28.6, 40, 21), (INLET[0], PR, INLET[2] - 10.5), None, 0)], m["black"])
    geo.cut(ob, [geo.box("c", (11.6, 14, 23), (-150.2, PR, 30.4 - 11.5), None, 0)], m["void"])
    fascia = geo.box("fascia", (324, 7, 97), (0, 5.4, 0.6), m["pan"], 0.6, 1)
    for x in (-76.0, 83.7):  # the two drives stand in openings
        geo.cut(fascia, [geo.box("c", (138, 20, 79), (x, 5, 14.2), None, 0)], m["dark"])
        geo.cut(ob, [geo.box("c", (137, 40, 90), (x, 0, 14.6), None, 0)], m["void"])
    return [ob, fascia]


def bottom(m, arts):
    o = [kit.foot(m, x, y, 0.0, 13.6, FEET) for x in (-134, 134) for y in (45, 300)]
    o.append(geo.decal("p", 200, 66, (0, 262, -0.1), (1, 0, 0), (0, -1, 0), m["plate"], arts["perf3"][0]))
    return o


def plug(m):
    """Stacking IEEE-488 plug on SOCKET: hood, the receptacle on its back, two thumbscrews, cable out of the lower side.
    Returns the parts and the point where the cable starts (measuring frame)."""
    cx, _, cz = SOCKET
    y = ry(cz) + 9.0

    def lp(w, h, r, d):
        return geo.xz(geo.rrect(w, h, r, 2, cx, cz), d)

    o = [geo.loft("ieeehood", [lp(33, 11.6, 4, y - 5), lp(33, 11.6, 4, y + 1.6), lp(60, 18, 2.4, y + 1.8), lp(61.6, 19.6, 3, y + 2.8), lp(61.6, 19.6, 3, y + 20), lp(60, 18, 2.6, y + 21)], m["black"])]  # fmt: skip
    q = kit.round_poly([(cx - 15.2, cz + 7.2), (cx - 17.9, cz - 7.2), (cx + 17.9, cz - 7.2), (cx + 15.2, cz + 7.2)][::-1], 4.6, 3)
    in_ = kit.round_poly(kit.inset_poly([(cx - 15.2, cz + 7.2), (cx - 17.9, cz - 7.2), (cx + 17.9, cz - 7.2), (cx + 15.2, cz + 7.2)][::-1], 1.8), 3, 3)
    o.append(geo.loft("shroud", [geo.xz(q, y + 20.5), geo.xz(q, y + 28), geo.xz(in_, y + 28), geo.xz(in_, y + 22)], m["steel"]))
    o[-1].data.materials.append(m["void"])
    o[-1].data.polygons[-1].material_index = 1
    o.append(geo.box("tongue", (27.6, 5.4, 3.6), (cx, y + 24.8, cz - 1.8), m["black"], 0.3, 1))
    for i in range(12):
        for s in (-1, 1):
            o.append(geo.box("contact", (1.2, 5, 0.5), (cx + (i - 5.5) * 2.159, y + 25.1, cz + s * 2.0 - 0.25), m["gold"], 0))
    for s in (-1, 1):
        x = cx + s * 23.5
        o.append(kit.lathe("thumb", [(2.6, y - 1), (2.6, y + 20), (4.6, y + 20.6), (4.8, y + 21.4), (4.8, y + 31), (4.2, y + 31.6), (2.4, y + 31.6), (2.2, y + 29.4)], x, cz, m["steel"], 14))  # fmt: skip
        o[-1].data.materials.append(m["void"])
        o[-1].data.polygons[-1].material_index = 1
    c = [[Vector((cx + r * p[0], y + 11.4 + r * p[1], z)) for p in ((_c(i), _s(i)) for i in range(14))] for r, z in
         ((8.4, cz - 8), (8.2, cz - 14), (7.0, cz - 16), (6.6, cz - 32), (5.4, cz - 33))]  # fmt: skip
    o.append(geo.loft("ieeeneck", c, m["black"]))
    return o, (cx, y + 11.4, cz - 30)


def _c(i, n=14):
    import math

    return math.cos(2 * math.pi * i / n)


def _s(i, n=14):
    import math

    return math.sin(2 * math.pi * i / n)


def drive(m, arts):
    o = [cover(m), frame(m), strip(m, arts), *pan(m), *socket(m), *rear(m, arts), *bottom(m, arts)]
    o += unit(m, arts, -146.0, "drive1") + unit(m, arts, 13.7, "drive0")
    o.append(front_lathe("powerlamp", [(2.7, 2.2), (2.6, 0.6), (1.7, -0.3), (0.6, -0.6)], 2.9, 80.8, m["power"], 14))
    return place(o)


def place(obs, dx=0.0):
    for ob in obs:
        geo.move(ob, (dx, Y0, FEET))
    return obs


def far(mat):
    """Low silhouette in the same frame."""
    def quad(w1, y1, z1, w0, y0, z0):
        return [Vector((-w0, y0, z0)), Vector((w0, y0, z0)), Vector((w1, y1, z1)), Vector((-w1, y1, z1))]

    o = [geo.loft("f", [quad(*T, *FB), quad(*R, *RB)], mat), geo.loft("f", [quad(164, 1.1, 36, 164, 1.1, 0), quad(173.9, PR, 36, 173.9, PR, 0)], mat)]
    o += [geo.cylinder("f", 13, -13, 1, "z", mat, (x, y), 6) for x in (-134, 134) for y in (45, 300)]
    return place(o)
