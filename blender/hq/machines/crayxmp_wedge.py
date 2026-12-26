"""The power wedge under the clear covers. Frame: middle of the wedge at phi = 0, front -Y; `at(t, r, z)` is a point t to the right of the
middle line, r from the axis of the C. The places are read from two photos with solved cameras (see crayxmp.sources.md)."""

import math

import geo
from machines import crayxmp_layout as lay
from machines import place
from machines.crayxmp_tower import faces, plate

T = math.tan(math.radians(lay.STEP))
BOX = 1317.0  # corner radius of the box in the photo the places were read from; fit() brings the finished wedge to lay.RW
SLOPE = math.tan(math.radians(lay.STEP / 2))
TILT = 22.4  # the cold plates stand parallel to the sides of the wedge

# (side, u0, u1, z0, z1, depth): upper and lower supplies on both faces of the cold plates
SUPPLIES = ((-1, -182, -22, 246, 376, 300), (-1, 22, 158, 14, 132, 330), (-1, -118, -22, 60, 150, 300), (1, -158, -22, 206, 352, 330), (1, 22, 180, 244, 374, 300),
            (1, 22, 112, 68, 176, 300))  # fmt: skip


def fit(obs):
    """Scale in plan about the axis of the C, from the read size to the modelled one."""
    k = lay.RW / BOX
    for o in obs:
        o.data.transform(geo.Matrix.Diagonal((k, k, 1, 1)))
    return obs


def at(t, r, z):
    return (t, -r, z)


def slab(name, pts, z0, z1, mat, r=0.0):
    return plate(name, [(t, -q) for t, q in pts], "z", z0, z1, mat, r, 1)


def shell(m):
    a = m["cx_alu"]
    r0, r1 = 712.0, BOX * math.cos(math.radians(lay.STEP))
    w0, w1 = r0 * T, r1 * T
    out = [slab("floor", [(-w0, r0), (0, r0 + 58), (w0, r0), (w1, r1), (0, BOX), (-w1, r1)], 0, 4, a)]
    for s in (-1, 1):
        side = [(s * w0, r0), (s * w1, r1), (s * (w1 - 5), r1), (s * (w0 - 5), r0)]
        out.append(slab("side", side, 4, 432, a))
        out.append(slab("flange", [(s * w0, r0), (s * w1, r1), (s * (w1 - 26), r1), (s * (w0 - 26), r0)], 429, 433, a))
        out.append(slab("post", [(s * (w1 - 5), r1 - 1), (s * (w1 - 32), r1 + 5), (s * (w1 - 32), r1 + 1), (s * (w1 - 5), r1 - 5)], 4, 429, a))
        out.append(slab("black", [(s * (w0 + 0.6), r0), (s * (w1 + 0.6), r1), (s * (w1 + 4.5), r1), (s * (w0 + 4.5), r0)], 0, 440, m["cx_black"]))
        for z in (60, 372):
            out.append(geo.cylinder("screw", 6, -(r1 + 6.5), -(r1 + 3), "y", m["cx_bright"], (s * (w1 - 19), z), 8))
        for r in (800, 1130, 1190):
            out.append(geo.cylinder("screw", 6, 432, 435.5, "z", m["cx_bright"], (s * (r * T - 14), -r), 8))
        # the chassis of the column shows behind the wedge
        for z0, z1, c in ((4, 300, "cx_black"), (300, 445, "cx_grey")):  # in deep shade below, photo Blu1
            out.append(slab("back", [(s * 3, r0 + 57), (s * w0, r0 + 2), (s * w0, r0), (s * 3, r0 + 55)], z0, z1, m[c]))
    out.append(slab("spine", [(-9, r0 + 62), (9, r0 + 62), (9, r0 + 50), (-9, r0 + 50)], 4, 445, m["cx_wire"]))
    out.append(slab("beam", [(-1073 * T + 5, 1073), (1073 * T - 5, 1073), (908 * T - 5, 908), (-908 * T + 5, 908)], 434, 438, a, 0.6))
    for t, r in ((-400, 1055), (-150, 1055), (150, 1055), (400, 1055), (-330, 925), (0, 990), (330, 925)):
        out.append(geo.cylinder("screw", 4.5, 437.8, 439.6, "z", m["cx_bright"], (t, -r), 8))
    return out


def tilted(s, u0, u1, d0, d1, z0, z1, mat, name="ps", r=2.0):
    """Box in the frame of a cold plate: u outward from its middle plane, d back from its front end at r = 1163."""
    w, h = u1 - u0, z1 - z0
    ob = geo.box(name, (w, d1 - d0, h), ((u0 + u1) / 2, (d0 + d1) / 2, z0), mat, r, 1)
    return place([ob], at(s * 278, 1163, 0), s * TILT)[0]


def spot(s, u, d, z):
    a = math.radians(s * TILT)
    return (s * 278 + u * math.cos(a) - d * math.sin(a), -1163 + u * math.sin(a) + d * math.cos(a), z)


def supplies(m, arts, rows=SUPPLIES):
    a, b = m["cx_alu"], m["cx_box"]
    out = []
    for s in (-1, 1):
        out.append(tilted(s, -21, 21, 0, 425, 6, 431, a, "cold", 1.5))
        for d in (40, 130, 230):
            p = spot(s, 0, d, 431)
            out.append(geo.cylinder("hole", 5, 430, 431.6, "z", m["cx_void"], p[:2], 8))
    for s, u0, u1, z0, z1, d in rows:
        out.append(tilted(s, u0, u1, 10, 10 + d, z0, z1, b, "ps", 4))
        # three leads from the screws on top of each to the feed-throughs in the cold plate
        far, near = (u0 + 30, u0 + 100) if u0 < 0 else (u1 - 30, u1 - 100)
        g = 1 if u0 < 0 else -1
        for k in range(3):
            d0 = 60 + 48 * k
            p0, p3 = spot(s, far, d0, z1 + 9), spot(s, g * -22, d0 + 4, z1 + 26)
            mid = [spot(s, far + (near - far) * q, d0 + dd, z1 + zz) for q, dd, zz in ((0.45, 6, 17), (0.95, 1, 21))]
            out.append(geo.tube("lead", [p0, *mid, p3], 4.2, m["cx_wire"], 6, 2))
            out.append(geo.cylinder("stud", 6.5, z1 - 1, z1 + 14, "z", m["cx_bright"], p0[:2], 6))
            q = geo.cylinder("bush", 8.5, 0, 14, "x", m["cx_bright"], (0, 0), 8)
            out.append(place([q], spot(s, g * (-22 if g > 0 else 0) if g > 0 else 22, d0 + 4, z1 + 26), s * TILT)[0])
    # the label side of the lower left supply
    w, h = 130, 118
    c, r = spot(-1, 90, 9.4, 73), spot(-1, 91, 9.4, 73)
    out.append(geo.decal("print", w, h, c, [r[i] - c[i] for i in range(3)], (0, 0, 1), m["print"], arts["supply"]))
    # open aluminium frame on the inner face of the upper right supply, dark inside, with a brass lug on top
    out.append(tilted(1, -207, -164, 16, 322, 214, 352, m["cx_void"], "core", 1))
    out.append(tilted(1, -214, -207, -6, 330, 330, 366, a, "plate", 1))
    for u0, u1, z0, z1 in ((-214, -209, 206, 330), (-165, -159, 206, 366), (-209, -165, 206, 213), (-209, -165, 356, 362)):
        out.append(tilted(1, u0, u1, -6, 24, z0, z1, a, "plate", 0.8))
    for z0, z1 in ((226, 262), (300, 340)):
        out.append(tilted(1, -198, -176, 6, 17, z0, z1, m["cx_grey"], "tb", 1.5))
    out.append(tilted(1, -206, -166, -12, 16, 366, 372, m["cx_brass"], "lug", 1))
    # the loom that comes over this supply and falls down its corner
    for k, c in enumerate(("cx_wire", "cx_white", "cx_red")):
        o = 5.6 * k - 172
        path = [(o - 8, 230, 372), (o - 2, 110, 379), (o, 26, 380), (o, -12, 362), (o + 3, -20, 310), (o + 2, -18, 240), (o - 2, -8, 180)]
        out.append(geo.tube("loom", [spot(1, *q) for q in path], 2.8, m[c], 6, 4))
    return out


def pipe(m, pts, rad, mat="cx_copper", n=12):
    """Copper tube along corners given as (t, r, z), each bend rounded."""
    from mathutils import Vector

    n = n if rad > 10 else 8
    p = [Vector(at(*q)) for q in pts]
    path = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:], strict=False):
        if (b - a).angle(c - b) < 0.06:
            path.append(b)
            continue
        r = min(26.0 if (b - a).angle(c - b) > 1 else 70.0, (b - a).length * 0.48, (c - b).length * 0.48)
        u, v = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        path += [u * (1 - q) ** 2 + b * 2 * q * (1 - q) + v * q * q for q in (0, 0.25, 0.5, 0.75, 1)]
    path.append(p[-1])
    loops, side = [], None
    for i, q in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector((0.31, 0.17, 0.94))).normalized()
        side = (side - d * side.dot(d)).normalized()
        up = side.cross(d)
        loops.append([q + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * rad for k in range(n)])
    ob = geo.loft("pipe", loops, m[mat])
    geo.shade(ob, math.radians(60))
    return ob


def braid(m, pts, rad):
    """Hose in a woven metal sleeve: a tube whose rings swell in turn, as the weave catches the light."""
    ob = geo.tube("strap", [at(*q) for q in pts], rad, m["cx_braid"], 9, 5)
    n = len(ob.data.vertices) // 9
    for i in range(n):
        ring = ob.data.vertices[9 * i : 9 * i + 9]
        mid = sum((v.co for v in ring), ring[0].co * 0) / 9
        for j, v in enumerate(ring):
            v.co = mid + (v.co - mid) * (1 + (0.08 if (i + j) % 2 else -0.08))
    return ob


def nut(m, t, r, z, rad, h, mat="cx_grey", axis="z"):
    if axis == "z":
        return geo.cylinder("nut", rad, z, z + h, "z", m[mat], (t, -r), 6, 0.8)
    return geo.cylinder("nut", rad, t, t + h, "x", m[mat], (-r, z), 6, 0.8)


def plumbing(m):
    out = []
    # freon: the long tube between the two cold plates, and the one that feeds them
    out.append(pipe(m, [(-291, 1200, 74), (-291, 1238, 74), (-291, 1240, 234), (-150, 1246, 226), (0, 1248, 208), (180, 1244, 222), (291, 1234, 246), (292, 1206, 372), (292, 1170, 376)], 7.6))
    out.append(pipe(m, [(0, 1222, 340), (1, 1234, 190), (120, 1246, 178), (287, 1238, 172), (287, 1236, 80), (287, 1180, 78)], 7.6))
    out.append(pipe(m, [(181, 1268, 98), (181, 1246, 176)], 7.6))
    out.append(pipe(m, [(-58, 1262, 60), (-58, 1262, 112), (-66, 1244, 200), (-170, 1160, 286), (-190, 1122, 328), (-187, 1100, 342)], 11))
    out.append(pipe(m, [(-289, 1170, 372), (-289, 1200, 370), (-240, 1190, 356), (-222, 1150, 344)], 7.6))
    for t, r, z in ((-291, 1238, 66), (287, 1236, 72)):
        out.append(nut(m, t, r, z, 13, 22))
        out.append(geo.box("elbow", (22, 44, 22), at(t, r - 20, z - 16), m["cx_grey"], 4, 1))
    for t, z in ((-289, 372), (292, 376)):
        out.append(geo.box("elbow", (24, 34, 24), at(t, 1178, z - 12), m["cx_grey"], 5, 1))
        out.append(nut(m, t, 1206, z - 34 if t > 0 else z - 12, 13, 20))
    # strainer with its foam-wrapped line
    from mathutils import Vector

    a, b = Vector(at(-244, 1180, 330)), Vector(at(-160, 1000, 346))
    d = b - a
    for rad, q0, q1, mat in ((13, -0.07, 0.02, "cx_copper"), (22, 0.0, 0.75, "cx_copper"), (22.4, 0.12, 0.2, "cx_white"), (14, 0.75, 0.9, "cx_copper")):
        c = geo.cylinder("strainer", rad, 0, d.length * (q1 - q0), "z", m[mat], (0, 0), 14, 2)
        c.data.transform(geo.Matrix.Translation(a + d * q0) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
        out.append(c)
    out.append(pipe(m, [(-190, 1122, 326), (-181, 1060, 368), (-170, 960, 392)], 17, "cx_foam"))
    # expansion valve: brass body over a copper head, black body, thin capillary in loops
    for rad, z0, z1, mat, n in ((9, 392, 402, "cx_brass", 6), (13, 356, 392, "cx_brass", 6), (11, 326, 356, "cx_brass", 8)):
        out.append(geo.cylinder("valve", rad, z0, z1, "z", m[mat], (0, -1220), n, 1))
    for rad, z0, z1, mat in ((30, 252, 260, "cx_copper"), (17, 260, 280, "cx_copper"), (49, 130, 238, "cx_foam"), (38, 236, 252, "cx_foam")):
        out.append(geo.cylinder("valve", rad, z0, z1, "z", m[mat], (-6, -1158), 20, 7 if mat == "cx_foam" else 2.5))
    turns = [math.radians(30 * i) for i in range(13)]
    out.append(geo.tube("ring", [at(-6 + 50.5 * math.sin(q), 1158 + 50.5 * math.cos(q), 222) for q in turns], 1.8, m["cx_copper"], 5, 1))
    loop = [(-150, 1080, 372), (-105, 1130, 366)]
    for i in range(17):
        w = math.radians(48 * i)
        loop.append((-74 + 25 * math.cos(w), 1160 + 0.8 * i, 330 + 25 * math.sin(w)))
    loop += [(-60, 1168, 290), (-20, 1172, 278)]
    out.append(geo.tube("capillary", [at(*q) for q in loop], 1.6, m["cx_copper"], 5, 2))
    # two braided hoses behind: one falls in front of the frame of the right hand supply, one runs level behind the capillary
    out.append(braid(m, [(-120, 1000, 372), (-72, 1080, 376), (-30, 1142, 360), (8, 1185, 316), (36, 1216, 262), (52, 1236, 205), (60, 1244, 140)], 12))
    out.append(braid(m, [(-196, 1000, 316), (-130, 1030, 318), (-70, 1046, 318), (-22, 1040, 314)], 15))
    return out


def manifold(m):
    """Bent bracket at the front edge with the freon lines and the plugs of the control wires."""
    a = m["cx_alu"]
    f = lambda t: BOX - 12 - abs(t) * SLOPE  # noqa: E731
    top = [(-108, f(-108)), (0, f(0)), (220, f(220)), (194, 1212), (-76, 1212)]
    out = [slab("shelf", top, 98, 102, a, 0.8)]
    for t, back in ((-108, -76), (220, 194)):
        g = 1 if t < 0 else -1
        out.append(slab("leg", [(t, f(t)), (t + g * 4, f(t) - 0.5), (back + g * 4, 1212), (back, 1212)], 4, 99, a))
    for t, r, rad in ((-20, 1262, 11), (28, 1262, 11), (4, 1290, 11), (-22, 1230, 9), (28, 1230, 9), (128, 1236, 10)):
        out.append(geo.cylinder("hole", rad, 101.4, 102.4, "z", m["cx_void"], (t, -r), 14))
    for t, r in ((58, 1276), (104, 1270)):
        out.append(geo.box("jack", (28, 28, 3), at(t, r, 102), m["cx_bright"], 1, 1))
        out.append(geo.cylinder("plug", 8, 104, 122, "z", m["cx_wire"], (t, -r), 10, 1))
        for k, (dt, h) in enumerate(((46, 156), (62, 146))):
            out.append(geo.tube("w", [at(t + 3 * k, r, 120), at(t + 8, r - 6, 142), at(t + dt, r - 22, h), at(t + dt + 40, r - 60, 168)], 2.2, m["cx_red"], 5, 3))
    for t, r in ((-58, 1262), (181, 1268)):
        out.append(nut(m, t, r, 101, 20, 9, "cx_brass"))
        out.append(geo.cylinder("nut", 15, 109, 124, "z", m["cx_brass"], (t, -r), 14, 1))
    return out


def terminals(m):
    out = []
    for s in (-1, 1):
        r = 1206
        t = s * 386
        out.append(slab("bracket", [(s * 418, r - 10), (s * 338, r - 10), (s * 338, r - 14), (s * 418, r - 14)], 6, 228, m["cx_alu"], 0.8))
        out.append(slab("web", [(s * 338, r - 10), (s * 334, r - 10), (s * 322, r - 70), (s * 326, r - 70)], 6, 222, m["cx_alu"]))
        out.append(geo.box("strip", (30, 14, 212), at(t, r - 3, 8), m["cx_wire"], 1, 1))
        for k in range(12):
            z = 14 + 17.2 * k
            out.append(geo.box("barrier", (32, 9, 3.2), at(t, r + 8, z), m["cx_wire"], 0))
            for d in (-8, 8):
                out.append(geo.box("screw", (7, 3, 7), at(t + d, r + 5.5, z + 6.5), m["cx_grey"], 0))
        hue = ("cx_red", "cx_white", "cx_wire")
        for k in range(12):
            z = 24 + 17.2 * k
            q = (k * 37) % 11
            c = hue[(k + (s > 0)) % 3]
            base = 80 + 60 * (k // 4)
            out.append(geo.tube("w", [at(t + s * 12, r + 3, z), at(t + s * 32, r + 7, z + 3), at(s * (432 + q * 0.6), r - 8 - q, (z + base) / 2 + 8), at(s * 440, r - 26, base + 70)], 2.4, m[c], 5, 3))
        # the loom that climbs the side to the upper supply
        for k, c in enumerate(("cx_red", "cx_white", "cx_wire")):
            o = 5 * k
            out.append(geo.tube("loom", [at(s * (440 - o), r - 26, 150), at(s * (446 - o), r - 24 + o, 250), at(s * (448 - o), r - 34, 340), at(s * (430 - o), r - 60, 392), at(s * 396, r - 96, 392 - o)], 2.8, m[c], 6, 4))
        # and the one that crosses low to the next supply
        for k, c in enumerate(("cx_red", "cx_white", "cx_wire")):
            out.append(geo.tube("loom", [at(s * 342, r - 20, 186 - 6 * k), at(s * 270, r + 14, 168 - 5 * k), at(s * 200, r - 4, 146 - 5 * k), at(s * 120, r - 40, 150 - 4 * k)], 2.6, m[c], 6, 4))
    return out


def rims(m):
    """Bright cut edges of the clear sheets."""
    c = math.radians(lay.STEP)
    r1 = BOX + 5
    w, r = r1 * math.sin(c), r1 * math.cos(c)
    e = m["cx_edge"]
    out = [slab("rim", [(-w, r), (0, r1), (w, r), (w, r - 4), (0, r1 - 4), (-w, r - 4)], z0, z1, e) for z0, z1 in ((0, 2), (441.5, 444))]
    for s in (-1, 1):
        out.append(slab("rim", [(s * w, r), (s * (w - 2.5), r + 0.6), (s * (w - 2.5), r - 4), (s * w, r - 5)], 0, 444, e))
    return out


def clear(mat):
    """Clear covers: two front sheets and the top. Open faces, drawn once; frame of the wedge."""
    r1 = BOX + 5
    c = math.radians(lay.STEP)
    w, r = (r1 * math.sin(c), r1 * math.cos(c))
    p = [(-w, -r), (0, -r1), (w, -r)]
    q = [(-w, -r, 0), (0, -r1, 0), (w, -r, 0)]
    z = 444
    out = [faces("pane", [q, [(x, y, z) for x, y in p]], mat)]
    b = 744.0
    out.append(faces("pane", [[(x, y, z) for x, y in p], [(-b * math.sin(c), -b * math.cos(c), z), (0, -b, z), (b * math.sin(c), -b * math.cos(c), z)]], mat))
    return out
