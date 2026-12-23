"""KC 85 keyboard and the leads of the set. The keyboard is built flat: x = 0 the middle, y = 0 its front edge and 151
the rear, z = 0 the lower edge of the upper slab; `settle` then stands it on its four rubber feet, which lie on a tub
that grows deeper toward the rear. Sizes and their sources: kc85.sources.md."""

import math

import geo
from commodore import rounded
from machines import kc85_art as prints
from machines import kc85_case as case
from machines import tv_fidelity14 as tv

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, D, TOP, SEAM = 296.0, 151.0, 16.0, 7.0
TUB = ((-135.7, 135.7), (6.0, 141.0))  # tub: x and y limits
FRONT, REAR = 1.5, 11.5  # its depth at both ends
PAD = 1.5
SLOPE = math.degrees(math.atan2(REAR - FRONT, TUB[1][1] - TUB[1][0]))
CORD = (-113.6, TUB[1][1], -5.0)


def settle(parts):
    c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    y, z = TUB[1][0], -FRONT - PAD
    dz = -(y * s + z * c)
    for o in parts:
        geo.move(o, (0, 0, dz), (SLOPE, 0, 0))
    return parts


def settled(p):
    c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    dz = -(TUB[1][0] * s + (-FRONT - PAD) * c)
    return (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c + dz)


def slab(i, z, r=5.5, grow=0.0):
    return geo.xy(geo.rrect(W - 2 * i + grow, D - 2 * i + grow, max(r - i * 0.4, 1), 5, 0, D / 2), z)


def stud(name, r, a, b, axis, mat, at, n, c):
    """Round head from its face a to b, chamfered at a and open at b, where it goes into something."""
    f = {"z": geo.xy, "y": geo.xz}[axis]
    rg = lambda q, d: f([(at[0] + q * math.cos(2 * math.pi * i / n), at[1] + q * math.sin(2 * math.pi * i / n)) for i in range(n)], d)  # noqa: E731
    return geo.loft(name, [rg(r - abs(c), a), rg(r, a + c), rg(r, b)], mat, True, False)


def shell(m):
    e = 5.0
    up = [slab(1.4, SEAM + 0.1), slab(0.2, SEAM + 0.1), slab(0, SEAM + 0.5)]
    up += [slab(i, TOP - a) for i, a in reversed(geo.edge_arc(e, 5))]
    top = geo.loft("top", up, m["kb"])
    x0, y0, x1, y1 = prints.FOILBOX
    geo.cut(top, [geo.prism("t", geo.rrect(x1 - x0 + 0.5, y1 - y0 + 0.5, 4.2, 4, (x0 + x1) / 2, (y0 + y1) / 2), "z", TOP - 0.5, TOP + 3, None)], m["kb"])
    low = [slab(i, a) for i, a in geo.edge_arc(4.5, 4)]
    low += [slab(0, SEAM - 0.7), slab(0.3, SEAM - 0.3), slab(1.4, SEAM - 0.3)]
    bottom = geo.loft("bottom", low, m["kb"])
    seam = geo.loft("seam", [slab(1.2, SEAM - 0.6), slab(1.2, SEAM + 0.5)], m["void"], False, False)
    (a, b), (c, d) = TUB

    def tub(i, k):
        f = lambda x, y: -FRONT - (REAR - FRONT) * (y - c) / (d - c) + k  # noqa: E731
        return geo.xy(geo.rrect(b - a - 2 * i, d - c - 2 * i, 4, 4, 0, (c + d) / 2), f)

    under = geo.loft("tub", [tub(1.0, 0), tub(0.3, 0.3), tub(0, 0.9), geo.xy(geo.rrect(b - a, d - c, 4, 4, 0, (c + d) / 2), 1.0)], m["kb"], True, False)
    p = [top, bottom, seam, under]
    zt = lambda y: -FRONT - (REAR - FRONT) * (y - c) / (d - c)  # noqa: E731
    for x, y in ((-129.6, 14.0), (131.5, 14.6), (-129.0, 133.0), (129.0, 133.0)):
        p.append(geo.move(geo.cylinder("pad", 3.7, -PAD, 0.4, "z", m["rubber"], n=14, r=0), (x, y, zt(y)), (-SLOPE, 0, 0)))
    for x in (-134.0, 0.6, 134.0):  # slotted screws in the ledge behind the tub
        p.append(stud("screw", 2.8, -1.0, 0.3, "z", m["screw"], (x, 145.5), 12, 0.3))
        p.append(geo.box("slot", (4.6, 0.7, 0.2), (x, 145.5, -1.06), m["void"], 0))
    return p


def foil(m, arts):
    x0, y0, x1, y1 = prints.FOILBOX
    f = rounded({"plate": m["foil"]}, {"foil": ((0, 0, 1, 1), 1)}, "foil", x1 - x0, y1 - y0, 4, ((x0 + x1) / 2, (y0 + y1) / 2, TOP - 0.3), (1, 0, 0), (0, 1, 0))
    b = rounded(m, arts, "badge", 33.8, 14.6, 3.6, (121.6, 121.7, TOP + 0.06), (1, 0, 0), (0, 1, 0))
    y = 64.0
    z = -FRONT - (REAR - FRONT) * (y - TUB[1][0]) / (TUB[1][1] - TUB[1][0]) - 0.06
    up = (0, math.cos(math.radians(SLOPE)), -math.sin(math.radians(SLOPE)))
    lab = rounded(m, arts, "label", 77, 38.5, 4, (0, y, z), (-1, 0, 0), up)
    return [f, b, lab]


def bar(name, w, h, x, y, rows, mat, n=4):
    return geo.loft(name, [geo.xy(geo.rrect(w - 2 * i, h - 2 * i, h / 2 - i - 0.02, n, x, y), z) for i, z in rows], mat, False, True)


def caps(m, arts):
    """All 63 caps in one object with their collars; the space bar is of the same plastic."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    blank = arts["blank"]
    n = 4 * 5
    for name, cx, cy, on in prints.keys():
        u0, v0, u1, v1 = arts["keys"][name]
        w, h = prints.KEYW, prints.KEYH
        base = TOP - 0.3 if on else TOP
        rows = [(-0.9, base + 0.15), (-0.15, base + 0.6)] if on else [(-0.5, base), (-0.15, base + 0.35)]
        rows += [(0.0, TOP + 3.0), (0.3, TOP + 3.55), (0.9, TOP + 3.8)]
        rings = [[bm.verts.new((x, y, z)) for x, y in geo.rrect(w - 2 * i, h - 2 * i, h / 2 - i - 0.02, 4, cx, cy)] for i, z in rows]
        faces = [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for a, b in zip(rings, rings[1:], strict=False) for j in range(n)]
        top = faces[-2 * n :]
        top.append(bm.faces.new(rings[-1]))
        faces.append(top[-1])
        on_top = set(top)
        for f in faces:
            f.smooth = True
            for lp in f.loops:
                c = lp.vert.co
                a, b = (c.x - cx) / w + 0.5, (c.y - cy) / h + 0.5
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) if f in on_top else blank
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(50))
    space = bar("space", 125.6, 9.8, -23.0, 17.2, [(-0.8, TOP - 0.1), (-0.5, TOP + 0.4), (0, TOP + 0.45), (0.1, TOP + 2.6), (0.5, TOP + 3.1), (1.2, TOP + 3.3)], m["kb"], 6)
    return [ob, space]


def keyboard(m, arts):
    p = [*shell(m), *foil(m, arts), *caps(m, arts)]
    x, y, z = CORD
    p.append(stud("grommet", 4.2, y + 2.0, y - 0.6, "y", m["black"], (x, z), 16, -0.5))
    return settle(p)


def far(m):
    f = [geo.loft("f", [geo.xy(geo.rrect(W - 2 * i, D - 2 * i, 4, 1, 0, D / 2), z) for i, z in ((3, 0), (0, 4), (0, TOP - 4), (3, TOP))], m["kb"])]
    (a, b), (y0, y1) = TUB
    f.append(geo.hull("f", [(a, y0, -FRONT), (b, y0, -FRONT), (b, y1, -REAR), (a, y1, -REAR)], [(a, y0, 0.5), (b, y0, 0.5), (b, y1, 0.5), (a, y1, 0.5)], m["kb"]))
    # the key caps are only painted on: the bake reaches 14 mm out and catches them
    f.append(geo.loft("f", [geo.xy([(-23 + u * (62.5 - i), 17.2 + v * (4.8 - i)) for u, v in ((1, -1), (1, 1), (-1, 1), (-1, -1))], z) for i, z in ((0, TOP), (0.7, TOP + 3.3))], m["kb"], False))
    return settle(f)


# --- leads ---------------------------------------------------------------------------


def snake(name, path, radii, mat, n=8, angle=45):
    """Lofted round body along points, a radius at each: strain reliefs that bend."""
    p = [Vector(q) for q in path]
    loops, side = [], None
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        side = side or d.cross(Vector((0, 0, 1))).normalized()
        side = (side - d * side.dot(d)).normalized()
        up = side.cross(d)
        loops.append([q + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * radii[i] for k in range(n)])
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(angle))
    return ob


def smooth(pts, per):
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return [*out, p[-2]]


def circle(r, y, x, z, n=16):
    return geo.xz([(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def din_plug(m, at):
    """Moulded DIN plug in the KEYBOARD socket, y0 the panel; returns the parts and where the lead leaves it."""
    x, y, z = at
    c = lambda r, d: circle(r, y - d, x, z, 16)  # noqa: E731
    p = [geo.loft("shell", [c(6.2, -3), c(6.2, -1)], m["nickel"], False, False)]
    rows = [(7.4, -1.6), (7.4, 9.0), (8.3, 10.0)]
    for i in range(6):  # grooved grip
        d = 10.6 + 2.3 * i
        rows += [(8.5, d), (8.5, d + 1.6), (8.0, d + 1.8), (8.0, d + 2.2)]
    rows += [(8.3, 25.2), (6.6, 28.5), (6.4, 33.0), (4.9, 34.0)]
    p.append(geo.loft("grip", [c(*q) for q in rows], m["black"]))
    # tapered sleeve of the bending relief, 25 mm, with ten shallow ribs; it hardly bends
    a, b, e = (Vector(q) for q in ((x, y - 33.5, z), (x, y - 46, z), (x - 4, y - 58, z - 5)))
    ribs = [((i + d) / 10, g) for i in range(10) for d, g in ((0, 0.5), (0.15, 0), (0.7, 0))] + [(0.985, 0.5), (1, 0.9)]
    path = [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t for t, _ in ribs]
    p.append(snake("caps_relief", path, [4.9 - 1.4 * t - g for t, g in ribs], m["black"], 12, 38))
    return p, path[-1], path[-8]


def balun(m):
    """White block with the coaxial plug, round the tip of the set's socket: the plug looks to -y, the block runs to +x."""
    p = [geo.loft("coax", [circle(r, y, 0, 0) for r, y in ((4.0, -6), (4.45, -6.2), (4.45, 8.4), (4.0, 8.4))], m["nickel"], False, False)]
    p.append(geo.box("plate", (45, 0.8, 24), (14.5, 8.8, -12), m["tin"], 0.2, 1))
    body = geo.box("block", (50, 17, 27.5), (15, 17.6, -13.75), m["white"], 1.2, 2)
    geo.cut(body, [geo.box("t", (46, 3, 24.6), (15, 9.0, -12.3), None, 0)], m["white"])
    p.append(body)
    p += [geo.box("rib", (1.5, 16, 28.7), (-8 + 3.0 * i, 18.6, -14.35), m["white"], 0) for i in range(8)]
    for x, z in ((17, 4.4), (29, -4.4)):
        p.append(stud("screw", 3.0, 7.7, 8.6, "y", m["screw"], (x, z), 14, 0.3))
        p.append(geo.box("slot", (5.2, 0.2, 0.7), (x, 7.68, z - 0.35), m["void"], 0))
    p.append(geo.cylinder("collar", 4.2, 39.6, 42.0, "x", m["black"], (17.6, 0), 14))
    return p


def onward(b, a, t=8.0):
    """The point t mm past the end `a` of a sleeve that comes from `b`: the lead leaves it straight."""
    d = Vector(a) - Vector(b)
    return tuple(Vector(a) + d.normalized() * t)


def cables(m, at_pc, at_tv, at_kb):
    # names in caps_: build.py leaves their smooth normals alone
    ax, ay, az = at_pc
    # keyboard: out of the tub's rear, across the gap, into the KEYBOARD socket
    p, end, before = din_plug(m, (ax + case.KEYB[0], ay + case.PF, az + case.KEYB[1]))
    x, y, z = settled(CORD)
    x, y = x + at_kb[0], y + at_kb[1]
    p.append(snake("caps_sleeve", smooth([(x, y, z), (x, y + 8, z - 0.8), (x + 3, y + 17, max(z - 3.5, 3.2))], 4), [2.9] * 9, m["black"]))
    p.append(geo.tube("caps_kbcord", [(x + 3, y + 17, max(z - 3.5, 3.2)), (x + 6.5, y + 24, 2.7), (x + 16, y + 36, 2.5), (x + 60, y + 53, 2.4), (x + 124, y + 47, 2.4), (end.x - 42, end.y - 26, 2.6), (end.x - 14, end.y - 23, 11), onward(before, end, 9), tuple(end), onward(end, before, 0)], 2.3, m["tape"], 8, 5))
    # aerial lead: black sleeve, thin grey lead round the back of the set, black sleeve, white block
    x, y, z = ax + case.AERIAL[0], ay + case.PR, az + case.AERIAL[1]
    s1 = [(x, y - 2, z), (x, y + 9, z - 1.5), (x - 3, y + 27, z - 14), (x - 7, y + 37, z - 32)]
    p.append(geo.tube("caps_sleeve", s1, 2.1, m["black"], 8, 4))
    (tx, ty, tz), _ = tv.AERIAL
    tx, ty, tz = tx + at_tv[0], ty + at_tv[1], tz + at_tv[2]
    for o in balun(m):
        geo.move(o, (tx, ty, tz))
        p.append(o)
    s2 = [(tx + 39, ty + 17.6, tz), (tx + 52, ty + 20, tz - 2), (tx + 66, ty + 38, tz - 9), (tx + 70, ty + 62, tz - 19)]
    p.append(geo.tube("caps_sleeve", s2, 2.3, m["black"], 8, 4))
    e, f = s1[-1], s2[-1]
    p.append(geo.tube("caps_aerial", [e, onward(s1[-2], e), (e[0] - 14, e[1] + 26, 4), (e[0] - 60, e[1] + 48, 1.6), (e[0] - 170, e[1] + 66, 1.6), (e[0] - 300, 292, 1.6), (f[0] + 40, 286, 1.6), (f[0] + 8, 262, 9), onward(s2[-2], f), f], 1.45, m["tape"], 7, 4))
    # mains leads over the rear edge of the desk
    x, y, z = ax + case.MAINS[0], ay + case.PR, az + case.MAINS[1]
    s = [(x, y - 2, z), (x, y + 10, z - 0.5), (x + 3, y + 30, z - 9), (x + 6, y + 50, 4.2)]
    p.append(geo.tube("caps_sleeve", s, 3.9, m["black"], 10, 4))
    p.append(geo.tube("caps_mains", [s[-1], (x + 6.6, y + 57, 3.6), (x + 6, y + 72, 3.4), (x + 2, y + 100, 3.4), (x + 1, 330, 3.4)], 3.2, m["black"], 8, 4))
    q = tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 330 - at_tv[1], 3.4)])
    for o in q:
        geo.move(o, at_tv)
    return p + q
