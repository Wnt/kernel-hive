"""Sheet metal of the PET 2001: base pan, hinged cover, monitor cabinet with its bezel and rear panel.
Working frame of the measurements: x right, y BACK from the lip, z up from the pan bottom (sources file);
`at` turns that into the desk frame. Panels: see pet2001.py."""

import math

import geo

try:
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = Matrix = Vector = None

Y0, FEET = -238.0, 13.0
T = 1.2  # sheet
FOLD = 46.5  # height of the pan's low side walls; above it the rear end leans inwards
LB, LT, K, TOP, R = (0.0, 41.0), (2.0, 57.5), (189.3, 101.6), (205.2, 166.0), (475.5, 156.0)
MF, MR = 223.5, 464.0  # monitor front and rear


def desk(obs):
    """Everything is modelled in the measuring frame and set on the desk once."""
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        geo.move(o, (0, Y0, FEET))
    return obs


def round_poly(pts, r, seg=4):
    """2D polygon with its corners rounded; r is one radius or one for each corner."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    out = []
    for i, p in enumerate(pts):
        p, a, b = Vector(p), Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)])
        u, v = (a - p).normalized(), (b - p).normalized()
        half = u.angle(v) / 2
        rad = max(rs[i], 0.01)
        d = min(rad / math.tan(half), 0.49 * min((a - p).length, (b - p).length))
        rad = d * math.tan(half)
        c = p + (u + v).normalized() * (rad / math.sin(half))
        s, e = p + u * d - c, p + v * d - c
        sweep = s.angle_signed(e)
        for k in range(seg + 1):
            q = s.copy()
            q.rotate(Matrix.Rotation(-sweep * k / seg, 2))
            out.append(tuple(c + q))
    return out


def inset_poly(pts, d):
    """Move every side of a convex or concave polygon inwards by d (or by d[i], side i to i+1)."""
    n = len(pts)
    ds = d if isinstance(d, (list, tuple)) else [d] * n
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sg = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        t = (b - a).normalized()
        lines.append((a + Vector((-t.y, t.x)) * sg * ds[i], t))
    out = []
    for i in range(n):
        (p, t), (q, s) = lines[i - 1], lines[i]
        k = ((q.x - p.x) * s.y - (q.y - p.y) * s.x) / (t.x * s.y - t.y * s.x)
        out.append(tuple(p + t * k))
    return out


def lean(z, less=0.0):
    return 218.5 - 0.17 * (z - 41) - less


def wedge(name, prof, less, mat, r=0.0):
    """Side profile (y, z) skinned between the two leaning side planes."""
    loops = [[Vector((s * lean(z, less), y, z)) for y, z in prof] for s in (-1, 1)]
    ob = geo.loft(name, loops, mat)
    if r:
        geo.bevel(ob, r, 3, 40)
    return ob


def deck(ob):
    """From the flat deck plane (x, -distance down the slope, height) on to the slope."""
    a = math.atan2(K[1] - LT[1], K[0] - LT[0])
    ob.data.transform(Matrix.Translation((0, K[0], K[1])) @ Matrix.Rotation(a, 4, "X"))
    return ob


def badge_plane(x, v, h=0.0):
    """Point on the badge panel: v up from its lower edge."""
    d = Vector((TOP[0] - K[0], TOP[1] - K[1])).normalized()
    return Vector((x, K[0] + d.x * v - d.y * h, K[1] + d.y * v + d.x * h))


def strip(m, arts):
    """The black badge strip, a trapezoid cut out of its rectangular artwork."""
    pts = round_poly([(-188, 8.6), (188, 8.6), (179.8, 55.6), (-179.8, 55.6)], [0.3, 0.3, 5, 5], 5)
    n = badge_plane(0, 0, 1) - badge_plane(0, 0)
    ob = geo.loft("strip", [[badge_plane(x, v, h) for x, v in pts] for h in (0.05, 0.45)], m["print"])
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["badge"][0]
    up = badge_plane(0, 1) - badge_plane(0, 0)
    o = badge_plane(0, 0)
    for p in ob.data.polygons:
        top = p.normal.dot(n) > 0.9
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u, v = c.x / 376 + 0.5, ((c - o).dot(up) - 8.6) / 47
            lay[li].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v) if top else (u0 + 0.002, v0 + 0.002)
    return ob


def cover(m, holes):
    """Hollow sheet cover. `holes`: (x0, x1, v0, v1) on the deck."""
    prof = [LB, LT, K, TOP, R, (476.5, 57.2), (469.0, 49.7)]
    out = round_poly(prof[::-1], [0.4, 0.4, 1.0, 5.0, 4.0, 4.0, 0.4], 4)
    ob = wedge("cover", out, 0, m["paint"], 2.4)
    i = inset_poly(prof, T)
    top = Vector(i[4]) - Vector(i[3])
    fr = Vector(i[0]) - Vector(i[1])
    inner = [tuple(Vector(i[1]) + fr * 3), i[1], i[2], i[3], tuple(Vector(i[3]) + top * 1.2), (530.0, -20.0)]
    geo.cut(ob, [wedge("inner", inner, T, None)])
    for x0, x1, v0, v1 in holes:
        c = geo.box("hole", (x1 - x0, v1 - v0, 40), ((x0 + x1) / 2, -(v0 + v1) / 2, -20), None, 0)
        geo.cut(ob, [deck(c)])
    geo.cut(ob, [geo.box("hole", (195, 105, 60), (0, 300, 130), None, 0)])
    return ob


def cover_trim(m):
    """Zinc return flanges at the rear, rivets, the leaf of the hinge, and the two screw tabs."""
    z, o = m["zinc"], []
    y = 474.6
    o.append(geo.prism("flange", [(-lean(154, 3), 154.4), (lean(154, 3), 154.4), (lean(138, 3), 138), (-lean(138, 3), 138)], "y", y - T, y, z))  # fmt: skip
    for s in (-1, 1):
        pts = [(s * lean(154.4, 2.4), 154.4), (s * lean(62, 2.4), 62), (s * lean(66, 18), 66), (s * lean(140, 18), 140)]
        o.append(geo.prism("flange", pts[:: -s], "y", y - T - 0.2, y + 0.2, z))
        # tabs that meet the lugs of the pan
        o.append(geo.box("tab", (13, 53, T), (s * 208.5, 123, 47.9), m["paint"], 0))
        o.append(geo.box("tab", (T, 53, 12), (s * 214.6, 123, 47.9), m["paint"], 0))
    for x in (-164, -82, -1, 81, 163):
        o.append(rivet(m, x, y, 146))
    return o


def rivet(m, x, y, z):
    """Pop rivet seen from behind: domed ring with the open mandrel hole."""
    rings = [(3.9, 0.0), (3.9, 0.35), (3.0, 1.1), (1.5, 1.3), (1.2, 0.2)]
    loops = [[Vector((x + r * math.cos(a), y + h, z + r * math.sin(a))) for a in _ring(14)] for r, h in rings]
    ob = geo.loft("rivet", loops, m["steel"])
    ob.data.materials.append(m["void"])
    ob.data.polygons[-1].material_index = 1
    return ob


def _ring(n):
    return [2 * math.pi * i / n for i in range(n)]


def screw(m, x, y, z, r=4.1, turn=20):
    """Cross-head pan screw facing the rear, with a real recess."""
    rings = [(r, 0.0), (r, 0.8), (r * 0.86, 1.7), (r * 0.55, 2.2)]
    loops = [[Vector((x + q * math.cos(a), y + h, z + q * math.sin(a))) for a in _ring(16)] for q, h in rings]
    ob = geo.loft("screw", loops, m["steel"])
    w, ln = 0.42, r * 0.52
    pts = [(ln, -w), (ln, w), (w, w), (w, ln), (-w, ln), (-w, w), (-ln, w), (-ln, -w), (-w, -w), (-w, -ln), (w, -ln), (w, -w)]
    t = math.radians(turn)
    pts = [(x + a * math.cos(t) - b * math.sin(t), z + a * math.sin(t) + b * math.cos(t)) for a, b in pts]
    geo.cut(ob, [geo.prism("c", pts, "y", y + 1.0, y + 4, None)], m["void"])
    return ob


def hinge(m):
    """Piano hinge: 27 knuckles in turn on the pan and on the cover."""
    pan, cov = [], []
    for i in range(27):
        x = -172.8 + 12.8 * i
        c = geo.cylinder("knuckle", 2.7, x + 0.15, x + 12.65, "x", m["pan"], (474.0, 136.0), 10)
        (cov if i % 2 else pan).append(c)
    cov.append(geo.box("leaf", (345, 0.8, 16), (0, 472.0, 133), m["pan"], 0))
    return pan, cov


def pan(m):
    """Base pan, folded from one sheet; open at the top."""
    W = 197.4
    prof = [(28.5, 0), (470.2, 0), (470.2, 134), (463, 134), (405, 46.5), (6.6, 46.5)]
    ob = geo.prism("pan", prof, "x", -W, W, m["pan"])
    geo.bevel(ob, 1.6, 3, 35)
    fl = Vector((6.6 - 28.5, 46.5)).normalized()
    a = Vector((28.5, 0)) + Vector((T * 1.02, T)) + fl * 0.6
    i = [tuple(a), (470.2 - T, T), (470.2 - T, 200), (463 - 40, 200), tuple(a + fl * 180)]
    geo.cut(ob, [geo.prism("in", i, "x", -W + T, W - T, None)])
    for s in (-1, 1):  # the rear panel is a little narrower at its upper corners
        geo.cut(ob, [geo.prism("c", [(s * 193.5, 140), (s * 200, 140), (s * 200, 124), (s * 195.9, 129)][:: s], "y", 468.8, 480, None)])
    # above the low side walls the sheet leans inwards like the cover, so that the cover's flanges pass outside it
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=0.001, plane_co=(0, 0, FOLD), plane_no=(0, 0, 1))
    for v in bm.verts:
        if v.co.z > FOLD and abs(v.co.x) > 190:
            v.co.x -= math.copysign(0.17 * (v.co.z - FOLD), v.co.x)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def lug(m, s):
    ob = geo.box("lug", (14, 53, T), (s * 203.6, 123, 45.3), m["pan"], 0)
    for y in (108, 138):
        c = geo.prism("c", geo.rrect(5.2, 8.5, 2.55, 3, s * 204.5, y), "z", 40, 50, None)
        geo.cut(ob, [c])
    return ob


def feet(m):
    o = []
    for x in (-146, 146):
        for y in (104, 420):
            rings = [(13.8, 0.2), (13.6, -9), (12.4, -12.2), (11.0, -13), (5.2, -13), (4.6, -9)]
            loops = [[Vector((x + r * math.cos(a), y + r * math.sin(a), h)) for a in _ring(24)] for r, h in rings]
            o.append(geo.loft("foot", loops, m["rubber"]))
            o.append(geo.cylinder("rv", 2.6, -10.5, -8.5, "z", m["steel"], (x, y), 10))
    return o


# --- monitor ----------------------------------------------------------------


def trap(t, d=0.0, r=4.0, seg=3, y=None):
    """Cross-section of the monitor cabinet, t = 0 front, 1 rear, inset by d."""

    def mix(a, b):
        return a + (b - a) * t

    pts = [(-mix(154.5, 148.2), mix(183.5, 176.9)), (mix(154.5, 148.2), mix(183.5, 176.9)),
           (mix(115.8, 115.0), mix(374.4, 339.8)), (-mix(115.8, 115.0), mix(374.4, 339.8))]  # fmt: skip
    pts = round_poly(inset_poly(pts, d) if d else pts, max(r - d, 0.8), seg)
    return pts if y is None else geo.xz(pts, y)


def cabinet(m):
    """The folded sheet box: rounded front rim 4.5 wide, open at the rear."""
    L = MR - MF
    lp = []
    for ins, adv in geo.edge_arc(2.2, 3):
        lp.append(trap(adv / L, ins, 4, 3, MF + adv))
    lp = lp[::-1]  # from the side round to the front
    lp = [trap(1, 0, 4, 3, MR), *lp]
    lp += [trap(0, 3.6, 4, 3, MF), trap(0, 4.5, 4, 3, MF + 0.7), trap(0, 4.5, 4, 3, MF + 7),
           trap(8 / L, T, 4, 3, MF + 8.2), trap(1, T, 4, 3, MR)]  # fmt: skip
    ob = geo.loft("cabinet", lp, m["paint"], closed=True)
    geo.cut(ob, [geo.box("c", (172, 14, 6), (0, MR - 6, 173), None, 0)])
    foot = geo.hull("pedestal", [(-115, 236, 163), (115, 236, 163), (115, 365, 158.5), (-115, 365, 158.5)],
                    [(-115, 236, 184.4), (115, 236, 184.4), (115, 365, 180.7), (-115, 365, 180.7)], m["paint"], 1.2, 2)  # fmt: skip
    geo.cut(foot, [geo.box("c", (227, 126, 60), (0, 300.5, 140), None, 0)])
    return [ob, foot]


OPEN_W, OPEN_H, OPEN_Z = 180.0, 131.0, 280.0
GLASS = {"radius": 500.0, "apex": MF + 10.7, "cz": OPEN_Z - 1}  # fitted to the lit picture in A/01 and A/02


def bezel(m):
    """Grained plastic mask with the stepped, bowed lip round the tube."""
    y = MF + 1.8

    def ring(g, dy):
        k = max(g, -12)
        w, h, seg, n = OPEN_W + 2 * g, OPEN_H + 2 * g, 8, 6
        p, out = geo.rrect(w, h, 11 + k * (0.9 if k > 0 else 0.35), seg), []
        for i, a in enumerate(p):
            b = p[(i + 1) % len(p)]
            m = n if (i + 1) % (seg + 1) == 0 else 1
            out += [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(m)]
        # both ways at every point, so that the bulge runs through the corners without a kink
        bow = lambda u, v, a, b: u * (1 + 11.2 / a * (1 - (2 * v / b) ** 2))  # noqa: E731
        return geo.xz([(bow(x, z, w, h), bow(z, x, h, w) + OPEN_Z) for x, z in out], y + dy)

    a = geo.loft("mask", [trap(0, 4.7, 4, 3, y), trap(0, 4.7, 4, 3, y + 2.5)], m["bezel"])
    geo.cut(a, [geo.loft("c", [ring(9.5, -4), ring(9.5, 8)], None)])
    prof = [(9.9, 2.4), (9.9, 0.1), (8.4, -0.5), (6.6, -1.7), (4.8, -2.2), (3.0, -1.8), (1.6, -0.4), (0.9, 1.6),
            (0.5, 4.6), (-0.9, 5.1), (-1.2, 7.6), (-2.5, 8.1)]  # fmt: skip
    loops = [ring(g, d) for g, d in prof]
    # the plain wall runs back until it is just through the curved glass, all the way round
    loops.append([Vector((p[0], geo.tube_y(p[0], p[2], GLASS["cz"], GLASS["apex"], GLASS["radius"]) + 1.5, p[2])) for p in ring(-3.0, 0)])
    lip = geo.loft("lip", loops, m["bezel"], False, False)
    return [a, lip]


def far_mask(mat):
    """Low mask of the far version: open in the middle, so that the curved glass is seen in it."""
    from commodore import bowed

    turn = lambda p: math.atan2(p[2] - OPEN_Z, p[0])  # noqa: E731
    y = MF + 2
    hole = sorted((Vector(p) for p in bowed(OPEN_W - 5, OPEN_H - 5, 6, y, OPEN_Z, 5.6, 2, 1)), key=turn)
    edge = [Vector(p) for p in trap(0, 4.6, 3, 1, y)]
    edge = sorted([*edge, *((a + b) / 2 for a, b in zip(edge, edge[1:] + edge[:1], strict=True) if (a - b).length > 20)], key=turn)
    deep = [Vector((p.x, geo.tube_y(p.x, p.z, GLASS["cz"], GLASS["apex"], GLASS["radius"]) + 1.5, p.z)) for p in hole]
    return geo.loft("f", [edge, hole, deep], mat, False, False)


def rear_panel(m, arts):
    """Inset rear sheet: 28 + 4 + 4 slots, three screws, label, brightness shaft."""
    from machines import pet2001_rear as rear

    t, y = 0.97, 458.0
    ob = geo.prism("monback", trap(t, 2.0, 4, 2), "y", y - 1.0, y, m["paint"])
    b = 176.9
    cut = [geo.prism("s", geo.rrect(3.0, 48, 1.49, 2, 96.0 - i * 7.04, b + 107), "y", y - 9, y + 9, None) for i in range(28)]
    for x0 in (115.3, -70.2):
        cut += [geo.prism("s", geo.rrect(3.0, 48, 1.49, 2, x0 - i * 14.2, b + 39), "y", y - 9, y + 9, None) for i in range(4)]
    geo.cut(ob, cut)
    geo.cut(ob, [geo.cylinder("s", 3.8, y - 9, y + 9, "y", None, (53.2, b + 35.3), 20)])
    out = [ob, geo.box("monlip", (171, 1.0, 3.4), (0, y - 0.5, 176.2), m["paint"], 0)]
    for x, z, q in ((0.6, 150.2, 12), (127.2, 36.0, 40), (-127.2, 36.3, 25)):
        out.append(screw(m, x, y, b + z, 4.3, q))
    out.append(rear.label(m, arts, "hv", 56, 24, 2.0, (42, y + 0.15, b + 55.3), 0.5))
    k = [(3.0 if i % 2 else 2.6, a) for i, a in enumerate(_ring(36))]
    pts = [(53.2 + r * math.cos(a), b + 35.3 + r * math.sin(a)) for r, a in k]
    out.append(geo.prism("fill_shaft", pts, "y", y - 24, y - 1.5, m["ivory"]))
    back = geo.prism("fill_monback", trap(t, 5.0, 4, 2), "y", y - 17, y - 16, m["void"])
    return [*out, back]
