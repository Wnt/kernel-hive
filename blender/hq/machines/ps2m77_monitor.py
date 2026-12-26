"""IBM G40 colour display (type 6542). Local frame: x 0 in the middle, y 0 at the foot of the front, z 0 its stand.

The front is built upright and the whole head is then tilted back by TILT. Outside sizes are IBM's; the rest was
measured with four solved cameras (front, rear, both sides), see ps2m77.sources.md.
"""

import math

import geo

from machines.ibm_live import tag
from machines.ps2m77_unit import letters

W, H, D = 352.0, 312.0, 395.0
WIDE = 359.0  # width at the seam: the hood widens backwards
LIFT, TILT = 59.0, 4.0  # lower edge of the front above the stand's underside; tilt in degrees
GLASS, RASTER = (284.0, 215.0), (262.0, 196.5)
RADIUS, APEX, CZ = 1000.0, 7.0, 165.5  # curve of the tube, depth of its middle, height of its middle in the front
LIP = 13.3  # depth of the front moulding
FOOT_Y, FOOT_R = 146.0, 110.0  # turning point of the stand behind the front, radius of its disc
TAIL = 143.5, 139.4  # half widths of the tail, at the hood and at the rear


def loop(w, h, r, y, cz, bx=0.0, bt=0.0, bb=0.0, n=8):
    """Rounded rectangle in the front plane whose sides bulge: bx sideways, bt at the top, bb at the bottom."""
    p = geo.rrect_n(w, h, r, 3, n)
    out = []
    for x, z in p:
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bx * (1 - (2 * z / h) ** 2), x)
        else:
            z += (bt if z > 0 else -bb) * (1 - min(1, abs(2 * x / w)) ** 2)
        out.append(geo.Vector((x, y(x, z + cz) if callable(y) else y, z + cz)))
    return out


def tube(d=0.0):
    return lambda x, z: geo.tube_y(x, z, CZ, APEX, RADIUS) + d


def front(m, arts):
    """Front moulding with the funnel down to the glass, badge, lettering, lamp and power button."""
    k, mid = m["cream"], H / 2

    def lip(g, d):
        return loop(GLASS[0] - 1.6 + 2 * g, GLASS[1] - 1.6 + 2 * g, 6 + g, tube(d), CZ, 1.4, 1.6, 1.0)

    rz = (58.0 + 276.5) / 2
    loops = [lip(1.0, 5), lip(0, 1.0), lip(0, -1.2), lip(0.5, -2.2), loop(325, 217.7, 2.0, 1.2, rz, 0, 2.6), loop(326.4, 219.1, 2.6, 0, rz, 0, 2.6)]
    for i, a in geo.edge_arc(4.5, 4):
        loops.append(loop(W - 2 * i, H - 2 * i, max(6 - i, 1.5), a, mid, 0, 3))
    loops += [loop(W, H, 6, LIP - 0.6, mid, 0, 3), loop(W - 1.2, H - 1.2, 5.6, LIP, mid, 0, 3), loop(W - 6, H - 6, 4, LIP, mid, 0, 3)]
    ob = geo.loft("front", loops, k, False, False)
    geo.shade(ob, math.radians(28))
    glass, rim = geo.crt_face(GLASS[0] + 6, GLASS[1] + 6, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 12, 1.0, 5)
    out = [ob, rim]
    out += badge(m)
    r, u, dm = (1, 0, 0), (0, 0, 1), m["decal"]
    out.append(geo.decal("d_g40", 24, 10, (152.5, -0.06, 23.4), r, u, dm, arts["g40"][0]))
    out.append(geo.decal("d_power", 7.2, 8, (93.4, -0.06, 23.4), r, u, dm, arts["power"][0]))
    out.append(geo.box("dlampseat", (7.2, 0.6, 4.2), (93.4, 0.1, 7.6), m["gap"], 0))
    out += tag("lamp_monitor", geo.box("dlamp", (6.0, 1.2, 3.0), (93.4, -0.1, 8.2), m["lampoff"], 0.3, 1))
    bx, bz, w, h = 113.2, 6.6, 18.8, 20.6
    out.append(geo.box("dgap", (w + 0.8, 0.5, h + 0.8), (bx, 0.15, bz - 0.4), m["gap"], 0))

    def ring(i, y):
        return [geo.Vector((x, y, z)) for x, z in geo.rrect_n(w - 2 * i, h - 2 * i, 1.0, 2, 4, bx, bz + h / 2)]

    def dish(q, y):  # the square's points drawn in to a circle
        pts = geo.rrect_n(w - 2.4, h - 2.4, 1.0, 2, 4)
        return [geo.Vector((bx + q * x / math.hypot(x, z), y, bz + h / 2 + q * z / math.hypot(x, z))) for x, z in pts]

    out.append(geo.loft("dbutton", [ring(0, 2), ring(0, -1.3), ring(0.5, -1.8), dish(7.4, -1.8), dish(6.4, -1.4), dish(3.4, -0.75), dish(0.8, -0.5)], k, False, True))
    return out, glass


def badge(m):
    """Oval plate with the tilted blue letters."""
    n = 40

    def oval(i, y):
        a, b, out = 14.25 - i, 10.5 - i, []
        for q in range(n):
            t = 2 * math.pi * q / n
            out.append(geo.Vector((a * math.copysign(abs(math.cos(t)) ** 0.9, math.cos(t)), y, b * math.copysign(abs(math.sin(t)) ** 0.9, math.sin(t)))))
        return out

    plate = geo.loft("oval", [oval(-0.4, 0.3), oval(-0.4, -0.06), oval(0, -0.06), oval(0, -0.4), oval(0.3, -0.6)], m["dbadge"], False, True)
    w = 21.0
    ob = geo.move(letters(m, w, m["dblue"], 0.15, 0.6), (-w / 2, 0, w * 0.2))
    geo.move(ob, (0, 0, 0), (0, -35, 0))
    return [geo.move(o, (-128.5, 0, 26.0)) for o in (plate, ob)]


def strip(m, arts):
    """Row of nine buttons between two end pieces, in a thin frame along the ends and below, under the front."""
    k, out = m["cream"], []
    top, h, y = -0.8, 14.5, 5.0
    x0, x1 = -151.0, 150.2
    out.append(geo.box("stripback", (299, 76, h + 1.2), (0, y + 41.6, top - h - 0.8), k, 0.6, 1))
    out.append(geo.box("stripgap", (x1 - x0, 0.6, h), ((x0 + x1) / 2, y + 3.4, top - h - 0.2), m["gap"], 0))
    out.append(geo.box("dframe", (x1 - x0 + 3.6, 5, 1.5), ((x0 + x1) / 2, y + 2.4, top - h - 1.8), k, 0.4, 1))
    out += [geo.box("dframe", (1.5, 5, h + 0.3), (x, y + 2.4, top - h - 0.4), k, 0.4, 1) for x in (x0 - 1.05, x1 + 1.05)]
    edges = [x0, *(-133.8 + 29.65 * i for i in range(10)), x1]
    for i, (a, b) in enumerate(zip(edges, edges[1:], strict=False)):
        out.append(geo.box("dkey", (b - a - 0.7, 3.4, h), ((a + b) / 2, y + 1.7, top - h), k, 0.5, 1))
        if 0 < i < 10:
            out.append(geo.decal(f"d_s{i}", 27, 11, ((a + b) / 2, y - 0.06, top - 7.0), (1, 0, 0), (0, 0, 1), m["decal"], arts[f"s{i - 1}"][0]))
    return out


def side(z):
    """Slope of the seam and of the edge behind it: the lower end lies further forward."""
    return 8.2 * (z - 15) / 297


def rear_y(z):
    return 379.3 + (z - 29.6) * 15.4 / 201.2


def top_z(y):
    return 249.6 - (y - 150) * 18.8 / 245


COLS = [1.1 + (i - 21) * 5.95 for i in range(43)]  # the vents: 43 columns above, the 31 beside the inlet below


def hood(m):
    """Deep middle part behind the front moulding, its flange, and the hipped cone down to the tail."""
    k = m["cream"]

    def lp(i, y, low, high, r=5.0, w=WIDE):  # low, high: how far the lower edge has risen and the upper one come down
        pts = geo.rrect_n(w - 2 * i, H - 2 * i, r, 3, 4)
        out = []
        for x, z in pts:
            t = (z + H / 2) / H
            z += H / 2 + low * (1 - t) - high * t
            if t > 0.5 and abs(x) < w / 2 - 8:
                z += 3 * (1 - (2 * x / w) ** 2)
            out.append(geo.Vector((x, y(z) if callable(y) else y, z)))
        return out

    def cut(y, d=0.0):
        return lambda z: y + side(z) + d

    out = [geo.loft("djoint", [lp(2.6, LIP - 1, 0, 0, w=W), lp(2.6, LIP + 4, 0, 0, w=W)], m["gap"], False, False)]
    out.append(geo.loft("hood", [lp(2.6, LIP + 1.3, 0, 0, w=W), lp(0.5, LIP + 1.3, 0, 0, w=W), lp(0, LIP + 1.8, 0, 0, w=W), lp(0, cut(128.9), 15, 3.4), lp(0.5, cut(129.4), 15, 3.4), lp(2.6, cut(129.4), 15, 3.4)], k, False, False))
    out.append(geo.loft("djoint", [lp(2.4, cut(127), 15, 3.4), lp(2.4, cut(133), 15, 3.4)], m["gap"], False, False))
    out.append(geo.loft("flange", [lp(2.6, cut(130.6), 15, 3.4), lp(0.6, cut(130.6), 15, 3.4), lp(0, cut(131.2), 15, 3.4), lp(0, cut(143), 15.4, 3.8)], k, False, False))
    for ob in (out[1], out[3]):
        geo.shade(ob, math.radians(30))
    out.append(cone(k))
    bz = H - 3.8
    for s in (-1, 1):  # two slits in the upper slope, their lower ends drawn to a point
        def at(x, y):
            return geo.Vector((s * x, y, bz - (y - 151) * 0.532 + 0.25))
        out.append(geo.face("dslit", [at(108.5, 165), at(112.5, 165), at(111, 178), at(108.5, 178)], geo.Vector((0, 0.5, 0.85)), m["void"]))
    return out


def cone(k, r=3.0):
    """The sides run in to the tail, the top falls back between two hips that nearly meet in the middle."""
    import bmesh

    pts = []
    for s in (-1, 1):
        pts += [(s * WIDE / 2, 151, H - 3.8), (s * WIDE / 2, 143, 15.4), (s * 18, 249, 252), (s * 18, 249, 232), (s * TAIL[0], 160, 18.0)]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.03, verts=bm.verts, edges=bm.edges)
    ob = geo._link("cone", bm, k)
    if r:
        geo.bevel(ob, r, 2, 20)
        geo.shade(ob, math.radians(24))
    return ob


def tail_loop(i, y, r):
    """Section of the tail: at the hood when y is a number, on the sloping rear face when it is a function."""
    out = []
    rear = callable(y)
    half, z0, z1 = (TAIL[1], 29.6, 230.8) if rear else (TAIL[0], 16.6, 249.6)
    for x, z in geo.rrect(2 * (half - i), z1 - z0 - 2 * i, r, 3, 0, (z0 + z1) / 2):
        out.append(geo.Vector((x, y(z) if rear else y, z)))
    return out


def tail(m, arts):
    """Box of the electronics: vents that run over the rear edge on to the top, inlet pocket, rating plate."""
    k, dp, near = m["cream"], 5.0, 3.4  # depth of the slots in the top, and behind
    ob = geo.loft("tail", [tail_loop(0, 150, 6), tail_loop(0, lambda z: rear_y(z) - 3.5, 6), tail_loop(1.0, lambda z: rear_y(z) - 1.0, 5.4), tail_loop(3.4, rear_y, 4)], k)
    w = 1.45

    def slot(c, z0, z1, up):  # one end rounded, the other runs out past the edge
        arc = [(c + w * math.cos(math.pi * q / 3), w * math.sin(math.pi * q / 3)) for q in range(4)]
        if up:
            p = [(c + w, z1), (c - w, z1), *((x, z0 + w - z) for x, z in reversed(arc))]
        else:
            p = [(c - w, z0), (c + w, z0), *((x, z1 - w + z) for x, z in arc)]
        return geo.loft("s", [[geo.Vector((x, rear_y(z) - d, z)) for x, z in p] for d in (near, -4)], None)

    geo.cut(ob, [slot(c, 143.5, 262, True) for c in COLS] + [slot(c, 20, 75.8, False) for c in COLS if c < 57], k)
    tops = []
    for c in COLS:
        y0 = 170 + (TAIL[0] - abs(c)) * 0.6 - 8
        tops.append(geo.prism("s", [(y0, top_z(y0) - dp), (402, top_z(402) - dp), (402, 262), (y0, 262)], "x", c - w, c + w, None))
    geo.cut(ob, tops, k)
    pocket = [(129, 0), (129, 16), (76, 16), (60.3, 0)]
    geo.cut(ob, [geo.loft("s", [[geo.Vector((x, rear_y(z) + 4 - (q and q + 4), z)) for x, q in pocket] for z in (33.8, 76.8)], None)], k)
    geo.cut(ob, [geo.box("s", (28.6, 16, 22.6), (INLET[0], rear_y(64.4) - 18, 53.1), None, 0)], m["void"])
    geo.cut(ob, [geo.loft("s", [[geo.Vector((x, rear_y(z) - d, z)) for x, z in geo.rrect(219, 34.5, 0.8, 1, 1.9, 111.7)] for d in (0.7, -4)], None)], k)
    geo.shade(ob, math.radians(26))
    r, out = (-1, 0, 0), [ob]
    up = geo.Vector((0, 15.4, 201.2)).normalized()

    def grid(x0, x1, z0, z1):
        z = (z0 + z1) / 2
        u0, v0, u1, v1 = arts["g40grid"][0]
        part = (u0, v0, u1, v0 + (v1 - v0) * min(1.0, (z1 - z0) / up.z / 77))  # the bars keep their size in the low vents
        out.append(geo.decal("p_grid", x1 - x0, (z1 - z0) / up.z, ((x0 + x1) / 2, rear_y(z) - near + 0.3, z), r, up, m["plate"], part))

    grid(-125.6, 128, 146.5, 224)
    grid(-78.8, 58, 37, 73)
    grid(-125.6, -78.8, 49, 73)
    out.append(geo.decal("p_g40plate", 217.5, 33, (1.9, rear_y(111.7) - 0.6, 111.7), r, up, m["plate"], arts["g40plate"][0]))
    a = [2 * math.pi * i / 10 for i in range(10)]  # a screw's hole in the left side only
    out.append(geo.face("dhole", [geo.Vector((-141.85, 297.8 + 2.2 * math.cos(q), 71.2 + 2.2 * math.sin(q))) for q in a], geo.Vector((-1, 0, 0)), m["void"]))
    return out + inlet(m)


INLET = (102.0, 64.4)


def inlet(m):
    """IEC 60320 C14, its face at the back of the pocket, close under the pocket's upper edge."""
    x, z = INLET
    y = rear_y(z) - 16
    body = geo.box("dinlet", (29.4, 11, 23.4), (x, y - 4.2, z - 11.7), m["dark"], 0.5, 1)
    well = [(-12, -7.7), (12, -7.7), (12, 3.6), (7.6, 7.8), (-7.6, 7.8), (-12, 3.6)]
    geo.cut(body, [geo.prism("s", [(x + a, z + b) for a, b in well], "y", y - 8.5, y + 9, None)], m["void"])
    pins = [geo.box("dpin", (2, 6.5, 4), (x + a, y - 5.2, z + b - 2), m["steel"], 0.3, 1) for a, b in ((-7, -1.6), (7, -1.6), (0, 2.2))]
    return [body, *pins]


def ring(r, z, y=FOOT_Y, n=44):
    return [geo.Vector((r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]


def stand(m):
    """Round grey foot: a rim with a joint in it, and the darker bowl on which the head turns."""
    k = m["foot"]
    prof = [(FOOT_R - 1.5, 0), (FOOT_R, 1.2), (FOOT_R, 11.5), (FOOT_R - 1.5, 13), (FOOT_R - 7, 13.6), (FOOT_R - 8, 12.6)]
    base = geo.loft("dfoot", [ring(r, z) for r, z in prof], k, True, False)
    bowl = geo.loft("dbowl", [ring(r, z, n=32) for r, z in ((FOOT_R - 7.6, 12.8), (96, 15), (84, 20), (80, 24), (82, 34), (88, 46), (93, 60), (93, 72))], m["bowl"], False, True)
    for ob in (base, bowl):
        geo.shade(ob, math.radians(30))
    a = math.radians(-128)
    x, y = (FOOT_R + 0.05) * math.cos(a), FOOT_Y + (FOOT_R + 0.05) * math.sin(a)
    t = geo.Vector((-math.sin(a), math.cos(a), 0)) * 0.3
    line = geo.face("dseam", [geo.Vector((x, y, z)) + t * q for q, z in ((-1, 1.3), (1, 1.3), (1, 11.4), (-1, 11.4))], geo.Vector((math.cos(a), math.sin(a), 0)), m["gap"])
    return [base, bowl, line]


def lean(ob):
    return geo.move(ob, (0, 0, LIFT), (-TILT, 0, 0))


EXIT = (-95.8, 373.0, 29.4)  # the lead comes out of the lower edge, downwards


def exit_point(d=0.0):
    t = math.radians(TILT)
    y, z = EXIT[1], EXIT[2] - d
    return (EXIT[0], y * math.cos(t) + z * math.sin(t), LIFT - y * math.sin(t) + z * math.cos(t))


def monitor(m, arts):
    parts, glass = front(m, arts)
    parts += strip(m, arts) + hood(m) + tail(m, arts)
    x, y, z = EXIT
    parts.append(geo.box("dgland", (11, 8, 3), (x, y, z - 1.6), m["cable"], 0.8, 1))
    for ob in (*parts, glass):
        lean(ob)
    return parts + stand(m), glass


def seam_far(mat):
    """Far bake only: the joint behind the hood on both sides, wide enough for its texture."""
    out = []
    for s in (-1, 1):
        x = s * (WIDE / 2 + 0.2)
        p = [geo.Vector((x, y + side(z), z)) for y, z in ((128.3, 17), (131.3, 17), (131.3, H - 6), (128.3, H - 6))]
        out.append(lean(geo.face("seam", p, geo.Vector((s, 0, 0)), mat)))
    return out


def far(mat):
    def lp(w, z0, z1, r, y):
        return geo.xz(geo.rrect(w, z1 - z0, r, 1, 0, (z0 + z1) / 2), y)

    shell = geo.loft("f", [lp(W - 5, 2.5, H - 1, 3, 0), lp(W, 0, H + 1.5, 5, 3), lp(W, 0, H + 1.5, 5, LIP), lp(WIDE, 15, H - 2.8, 5, 147)], mat)
    cz = (58.0 + 276.5) / 2
    hole = [geo.xz(geo.rrect(w, h, 4, 1, 0, z), y) for w, h, z, y in ((327, 220, cz, -6), (326, 220, cz, 0), (GLASS[0] + 1, GLASS[1] + 2, CZ, 27), (GLASS[0] + 1, GLASS[1] + 2, CZ, 34))]
    geo.cut(shell, [geo.loft("s", hole, None)], mat)
    z0 = [geo.Vector((x, y, z)) for x, z, y in ((-143.5, 16.6, 150), (143.5, 16.6, 150), (143.5, 249.6, 150), (-143.5, 249.6, 150))]
    z1 = [geo.Vector((x, rear_y(z), z)) for x, z in ((-139.4, 29.6), (139.4, 29.6), (139.4, 230.8), (-139.4, 230.8))]
    out = [lean(o) for o in (shell, cone(mat, 0), geo.loft("f", [z0, z1], mat), geo.box("f", (301, 26, 17), (0, 18, -17.6), mat, 0))]
    n = 24
    return out + [geo.loft("f", [ring(r, z, n=n) for r, z in ((FOOT_R, 0), (FOOT_R, 13), (82, 22), (92, 66))], mat)]
