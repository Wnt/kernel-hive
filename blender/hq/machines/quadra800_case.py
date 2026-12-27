"""Case of the Macintosh Quadra 800 without its rear panel: cover sheet, front moulding, bezels, base tray, feet.
Own frame: x = 0 the middle, y = 0 the flat sides of the drive bezels (they bow out to y = -6), z = 0 the desk.
Sizes and grades: quadra800.sources.md."""

import math

import geo
from commodore import plate
from commodore_live import named
from machines.apple_live import lamp
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW, Z0, Z1 = 98.0, 11.0, 360.0  # half width, underside of the case, top
Y0, Y1, YB = 17.0, 372.5, 390.0  # cover from and to, back of the rear panel
BX, BW, BOW = -15.0, 83.0, 6.0  # drive bezels: middle, half width, bow
STRIP = 7.9  # face of the strip beside the bezels
BUMPS, BR, BD, BTOP = (85.6, 305.3), 31.0, 14.0, 139.0  # bulges over the feet: y, half width, depth, top
CD, FD, BL, LOW = (310.2, 360.0), (259.2, 309.3), (207.8, 258.3), (11.0, 206.9)
CDS, FDS = (21.6, 32.8), (18.2, 25.2)  # lower and upper edge of the slots above the bezel's foot
LED, BUT_I, BUT_R = (82.3, 287.0), (82.0, 69.0), (82.0, 45.0)
DISH = (0.5, 309.0, 72.0, 47.0, 2.6)


def wave(x, half=61.0):
    x = abs(x - BX)
    return 0.5 * (1 + math.cos(math.pi * x / half)) if x < half else 0.0


def slab(name, x0, x1, z0, z1, y, thick, mat, r=1.25, n=10, amp=BOW, flat=False):
    """Bowed panel: the same wave on its front and, unless `flat`, on its back."""
    xs = [x0] + [BX - 61 + 122 * i / n for i in range(n + 1)] + [x1]
    pts = [(x, y - amp * wave(x)) for x in xs] + [(x, y + thick - (0 if flat else amp * wave(x))) for x in reversed(xs)]
    ob = geo.prism(name, pts, "z", z0, z1, mat)
    if r:
        geo.bevel(ob, r, 2, 40)
    return ob


def funnel(x0, x1, z0, z1, out, y0=-9.0, y1=6.2):
    """Cutter of a slot whose ends slope inwards by `out`, its upper edge by a little."""
    up = 5.0
    return geo.hull("c", [(x0 - out, y0, z0), (x1 + out, y0, z0), (x1 + out, y0, z1 + up), (x0 - out, y0, z1 + up)],
                    [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], None)  # fmt: skip


def scoop(cx, half, z, deep, n=24):
    """Cutter of the thumb hollow under a slot: deepest at the face, gone where the slot ends."""
    xs = [cx - half + 2 * half * i / n for i in range(n + 1)]

    def lp(t, d):  # t: 0 the bowed face, 1 the back
        def y(x):
            return (1 - t) * -BOW * wave(x) + t * 5.7

        low = [Vector((x, y(x), z - 0.05 - d * 0.5 * (1 + math.cos(math.pi * (x - cx) / half)))) for x in xs]
        return low + [Vector((x, y(x), z + 1.5)) for x in reversed(xs)]

    return geo.loft("c", [lp(-0.3, deep * 1.15), lp(0, deep), lp(1.04, 0)], None)


def bezels(m, arts):
    k, p = m["case"], []
    x0, x1 = BX - BW, BX + BW
    cd = slab("bezel", x0, x1, *CD, 0, 6.0, k, flat=True)
    z = CD[0]
    geo.cut(cd, [funnel(x0 + 16.6, x0 + 149.4, z + CDS[0], z + CDS[1], 15.0)], k)
    geo.cut(cd, [scoop(x0 + 83, 51, z + CDS[0], 8.6)], k)
    geo.cut(cd, [geo.cylinder("c", 1.0, -9, 9, "y", None, (x1 - 13.97, z + 9.13), 10)], m["void"])
    fd = slab("bezel", x0, x1, *FD, 0, 6.0, k, flat=True)
    z = FD[0]
    geo.cut(fd, [funnel(x0 + 35.4, x0 + 128.6, z + FDS[0], z + FDS[1], 24.0)], k)
    geo.cut(fd, [scoop(x0 + 83, 37, z + FDS[0], 8.2)], k)
    p += [cd, fd, slab("bezel", x0, x1, *BL, 0, 6.0, k), slab("bezel", x0, x1, *LOW, 0, 6.0, k)]
    for z1 in (FD[0], BL[0], CD[0]):  # dark depth of the seams between the bezels
        p.append(geo.wrap_decal("seamdark", lambda u, v, z=z1: (BX + u * 164, (0.6 if z == FD[0] else 2.4) - BOW * wave(BX + u * 164), z - 0.45 + v * 1.7), m["plate"], arts["k_dark"][0], 14, 1))
    # the hole for a paper clip, which frees a stuck diskette, is in the sloping right end of the slot
    p.append(geo.move(geo.cylinder("fdhole", 1.2, -0.08, 0.3, "y", m["void"], (0, 0), 14), (x0 + 135.5, 1.83, z + 21.7), (0, 0, -32.35)))
    # what closes the slots: the dust door of the CD drive, the dark face of the floppy drive
    door = plate(m, arts, "cdface", 140, 12, (x0 + 83, 6.3, CD[0] + (CDS[0] + CDS[1]) / 2), (1, 0, 0), (0, 0, 1))
    leaf = geo.box("cdfaceback", (140, 1.2, 12), (x0 + 83, 6.95, CD[0] + 21.2), m["black"], 0)
    p += [door, leaf, geo.box("fdface", (100, 0.5, 11), (x0 + 82, 6.6, z + FDS[0] - 2), m["black"], 0)]
    return p


def front(m, arts):
    """Moulding that carries the bezels, with the light and the two buttons in its right strip."""
    k, p = m["case"], []
    n = 10
    xs = [-HW] + [BX - 61 + 122 * i / n for i in range(n + 1)] + [HW]

    def y(x):
        return STRIP - BOW * wave(x)

    pts = [(x, y(x)) for x in xs] + [(HW, STRIP + 3)] + [(x, y(x) + 3) for x in reversed(xs[:-1])]
    plate = geo.prism("front", pts, "z", Z0, Z1, k)
    geo.bevel(plate, 1.6, 2, 40)
    x0 = BX - BW
    holes = [((x0 + 8, x0 + 158), (CD[0] + 8, CD[1] - 8)), ((x0 + 22, x0 + 142), (FD[0] + 8, FD[1] - 8))]
    geo.cut(plate, [geo.box("c", (b - a, 30, d - c), ((a + b) / 2, 5, c), None, 0) for (a, b), (c, d) in holes], k)
    geo.cut(plate, [geo.cylinder("c", 1.7, 0, 16, "y", None, LED, 12)], m["gap"])
    geo.cut(plate, [geo.cylinder("c", 3.2, 0, 16, "y", None, q, 16) for q in (BUT_I, BUT_R)], m["gap"])
    p.append(plate)
    rim = [geo.xz(geo.rrect(w, h, r, 2, 0, (Z0 + Z1) / 2), yy) for w, h, r, yy in
           ((196, 349, 2.0, STRIP + 2), (196, 349, 2.0, 15.6), (190, 343, 1.0, 15.6), (190, 343, 1.0, STRIP + 2))]  # fmt: skip
    p.append(geo.loft("frontrim", rim, k, False, False, True))
    p.append(geo.loft("seam", [geo.xz(geo.rrect(195, 348, 2.0, 2, 0, (Z0 + Z1) / 2), yy) for yy in (15.2, 17.6)], m["gap"], False, False))
    p.append(geo.cylinder("led", 1.6, STRIP + 0.7, STRIP + 4, "y", m["ledoff"], LED, 12))
    for (x, z), art in ((BUT_I, "q_ring"), (BUT_R, "q_left")):
        ring = [(5.6, 0.1), (5.0, -0.75), (4.4, -0.75), (3.2, 0.9), (3.2, 2)]
        p.append(geo.loft("ring", [geo.xz([(x + r * math.cos(i * math.pi / 9), z + r * math.sin(i * math.pi / 9)) for i in range(18)], STRIP + d) for r, d in ring], k, False, False))
        p.append(geo.cylinder("button", 2.75, STRIP - 0.2, STRIP + 5, "y", m["button"], (x, z), 14, 0.4))
        p.append(mark(m, arts, art, 2.9, (x, STRIP - 0.26, z)))
    p += badge(m, arts)
    return p


def badge(m, arts):
    y = -BOW - 0.08
    x = BX + 0.3
    pc = [mark(m, arts, "apple", 12.2, (x, y, Z0 + 58.0))]
    for n, w, base, drop in (("word1", 25.4, 40.0, 5 / 30), ("word2", 23.1, 34.4, 42 / 32.3)):
        h = w / arts[n][1]
        pc.append(mark(m, arts, n, h, (x, y, Z0 + base - drop + h / 2)))
    return pc


# --- cover ---------------------------------------------------------------------------------------


def bulge(y, z):
    d = 0.0
    for c in BUMPS:
        r = math.hypot(y - c, max(0.0, z - (BTOP - BR))) / BR
        if r < 1:
            d = max(d, BD * (0.5 * (1 + math.cos(math.pi * r))) ** 0.72)
    return d


def louvres():
    """(y edges of the 27 columns, z edges of the 9 rows)."""
    at = (33, 45.5, 57.3, 67.8, 79.2, 92, 105, 118, 130.5, 143, 155.5, 168, 180.5, 193, 205.5, 218, 230.5, 243, 255.5, 268, 280.4, 292.6, 306, 319, 330.6, 341.8, 353.6)
    cols = sorted((YB - (a + 9.6) * 0.985, YB - a * 0.985) for a in at)
    return cols, [(33.2 + 6.06 * i - 0.8, 33.2 + 6.06 * i + 0.8) for i in range(9)]


def side(m, s):
    """One flank of the cover, 1 mm sheet, with its bulges and 243 louvres cut through."""
    cols, rows = louvres()
    ys = {Y0, Y1} | {v for c in cols for v in c}
    for c in BUMPS:
        ys |= {c + BR * t for t in (-1, -0.86, 0.86, 1)}
        ys |= {c + BR * t for t in (-0.72, -0.58, -0.44, -0.3, -0.15, 0, 0.15, 0.3, 0.44, 0.58, 0.72) if min(abs(c + BR * t - v) for v in ys) > 1.2}
    ys = sorted(ys)
    ys = [v for i, v in enumerate(ys) if i == 0 or v - ys[i - 1] > 0.3]
    zs = sorted({20.4, Z1 - 4.0} | {v for r in rows for v in r} | {90, 100, 107, 112, 117, 122, 126.5, 130.5, 134, 137, 139.2})
    bm = bmesh.new()
    vs = [[bm.verts.new((s * (HW + bulge(y, z)), y, z)) for y in ys] for z in zs]
    slot = {(round(a, 3), round(b, 3)) for a, b in cols}
    row = {round(a, 3) for a, _b in rows}
    for i in range(len(zs) - 1):
        for j in range(len(ys) - 1):
            mid = (ys[j] + ys[j + 1]) / 2
            if round(zs[i], 3) in row and any(a < mid < b for a, b in slot):
                continue
            q = (vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j])
            c = min(BUMPS, key=lambda c: abs(c - mid))
            if zs[i] < BTOP - BR - 1 or abs(mid - c) > BR:
                tris = (q,)
            elif mid < c:  # in the domes the diagonals run along the rim
                tris = ((q[0], q[1], q[2]), (q[0], q[2], q[3]))
            else:
                tris = ((q[0], q[1], q[3]), (q[1], q[2], q[3]))
            for t in tris:
                bm.faces.new(t if s > 0 else t[::-1])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")

    def normal(p):
        if bulge(p.y, p.z) < 0.05:  # the long triangles of the flat part start here
            return Vector((s, 0, 0))
        dy, dz = slope(bulge, p.y, p.z, 3.0)
        return Vector((s, -dy, -dz))

    return sheet(bm, "coverside", m["cover"], normal)


def sheet(bm, name, mat, normal):
    """Pressed sheet metal as one skin, seen from both sides. `normal(co)` is the true normal: louvres and holes cut the mesh too
    coarsely to average them. geo.weigh would average them all the same, except on names that begin with "caps"."""
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.4), verts=list(bm.verts), edges=list(bm.edges))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps_" + name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(80))
    nor = [normal(v.co).normalized() for v in me.vertices]
    me.normals_split_custom_set([nor[lp.vertex_index] for lp in me.loops])
    return ob


def slope(f, a, b, e=0.4):
    """Partial derivatives of f(a, b)."""
    return (f(a + e, b) - f(a - e, b)) / (2 * e), (f(a, b + e) - f(a, b - e)) / (2 * e)


def dip(x, y):
    """Depth of the shallow oval dish in the top."""
    cx, cy, a, b, deep = DISH
    q = max(0.0, 1 - math.hypot((x - cx) / a, (y - cy) / b))
    return deep * q * (2 - q) + 0.8 * min(1.0, q / 0.03)  # a shallow bowl inside a small step


def top_holes():
    out = []
    for i in range(-10, 11):
        x = i * 5.1
        for k in range(8):
            v = 257.0 + 5.35 * (k + 0.5 * (i % 2))
            if v < 290.5:
                out.append((DISH[0] + x, Y0 + 1.7 + v + 0.0054 * x * x))
    return out


def top(m):
    """Top of the cover with both rounded edges, the shallow dish and its holes."""
    from mathutils.geometry import delaunay_2d_cdt

    r, (cx, cy, a, b, _d) = 4.0, DISH
    x1, holes = HW - r, top_holes()
    pts, edges = [Vector(q) for q in ((-x1, Y0), (x1, Y0), (x1, Y1), (-x1, Y1))], [(0, 1), (1, 2), (2, 3), (3, 0)]

    def ring(loop):
        n = len(pts)
        pts.extend(Vector(q) for q in loop)
        edges.extend((n + i, n + (i + 1) % len(loop)) for i in range(len(loop)))

    for f, n in ((1.0, 36), (0.97, 36), (0.76, 22), (0.52, 14), (0.26, 8)):
        loop = [(cx + a * f * math.cos(2 * math.pi * i / n), cy + b * f * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for q in loop:
            if all(math.hypot(q[0] - h[0], q[1] - h[1]) > 1.9 for h in holes):
                pts.append(Vector(q))
    for x, y in holes:
        ring([(x + 1.4 * math.cos(math.pi * i / 3), y + 1.4 * math.sin(math.pi * i / 3)) for i in range(6)])
    vs, _e, fs, *_ = delaunay_2d_cdt(pts, edges, [], 1, 1e-4)
    bm = bmesh.new()
    made = [bm.verts.new((v.x, v.y, Z1 - dip(v.x, v.y))) for v in vs]
    for f in fs:
        c = sum((vs[i] for i in f), Vector((0, 0))) / len(f)
        if all(math.hypot(c.x - h[0], c.y - h[1]) > 1.25 for h in holes):
            bm.faces.new([made[i] for i in f])
    for s in (-1, 1):  # rounded edges down to the flanks
        arc = [(s * (HW - r * (1 - math.sin(t))), Z1 - r * (1 - math.cos(t))) for t in (i * math.pi / 8 for i in range(5))]
        rows = [[bm.verts.new((x, y, z)) for x, z in arc] for y in (Y0, Y1)]
        for i in range(4):
            q = (rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i])
            bm.faces.new(q if s > 0 else q[::-1])

    def normal(p):
        if abs(p.x) > x1 - 0.01:
            return Vector((p.x - math.copysign(x1, p.x), 0, p.z - (Z1 - r)))
        dx, dy = slope(dip, p.x, p.y)
        return Vector((dx, dy, 1))

    return sheet(bm, "covertop", m["cover"], normal)


def cover(m, arts):
    """Everything that comes away with the cover."""
    t, p = m["sheet"], [side(m, -1), side(m, 1), top(m), *bezels(m, arts), *front(m, arts)]
    liner = geo.box("liner", (192, 0.8, 338), (0, 16.0, 20.4), t, 0)
    x0 = BX - BW
    tools = [geo.box("c", (b - a, 8, d - c), ((a + b) / 2, 16, c), None, 0) for (a, b), (c, d) in
             (((x0 + 7, x0 + 159), (CD[0] - 3, CD[1] - 7)), ((x0 + 26, x0 + 139), (FD[0] - 6, FD[1] - 18)))]  # fmt: skip
    tools += [geo.cylinder("c", 4, 10, 20, "y", None, q, 10) for q in (LED, BUT_I, BUT_R)]
    geo.cut(liner, tools, t)
    p.append(liner)
    # what stands close behind the louvres and the holes: the frame and the board in the real machine, dark stand-ins here
    for q in (-1, 1):
        p.append(geo.box("fill_louvre", (0.6, 338, 60), (q * (HW - 1.6), 195, 27.5), m["void"], 0))
        for c in BUMPS:
            ys = [c + BR * t for t in (-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9)]
            pts = [(q * (HW - 2), ys[0]), *((q * (HW + bulge(y, 40) - 1.4), y) for y in ys), (q * (HW - 2), ys[-1])]
            p.append(geo.prism("fill_bulge", pts, "z", 21.0, 88.0, m["void"]))
    p.append(geo.box("fill_holes", (122, 92, 0.6), (DISH[0], 298, Z1 - 4.6), m["void"], 0))
    for s in (-1, 1):  # folded rear flange with its two screw holes
        f = geo.box("flange", (9.4, 0.8, 336), (s * 92.2, Y1 - 1.2, 21), t, 0)
        geo.cut(f, [geo.cylinder("c", 3, 360, 380, "y", None, (s * 93.6, z), 8) for z in (32, 341)], t)
        p.append(f)
    p.append(geo.box("flange", (172, 0.8, 10), (0, Y1 - 1.2, 348.8), t, 0))
    return p


# --- base ----------------------------------------------------------------------------------------


def base(m, arts):
    """Plastic tray: floor, lip that follows the bulges, four round feet."""
    k = m["case"]
    ys = {16.4, Y1}
    for c in BUMPS:
        ys |= {c + BR * t for t in (-1, -0.85, -0.68, -0.46, -0.2, 0, 0.2, 0.46, 0.68, 0.85, 1)}
    ys = sorted(ys)

    def lp(z, inset, end=0.0):
        r = [(HW + bulge(y, 40) - inset, min(max(y, 16.4 + end), Y1 - end)) for y in ys]
        return geo.xy(r + [(-x, y) for x, y in reversed(r)], z)

    lip = geo.loft("tray", [lp(Z0, 0.9), lp(17.4, 0.1), lp(17.7, 0.7), lp(18.2, 0.7), lp(18.5, 0.1), lp(20.0, 0.1), lp(20.3, 0.5),
                            lp(20.3, 3.0, 2.6), lp(Z0 + 3, 3.4, 2.6)], k)  # fmt: skip
    p = [lip]
    for c in BUMPS:
        for s in (-1, 1):
            p.append(geo.cylinder("foot", 35.0, 0.0, Z0 + 0.6, "z", k, (s * (HW + BD - 36.5), c), 24))
            # the open wheel under each foot, its hub and eight spokes, is drawn
            p.append(mark(m, arts, "footface", 68, (s * (HW + BD - 36.5), c, -0.04), (-1, 0, 0), (0, 1, 0)))
    for x in (51, 12, -27, -61):
        lo, hi = (18, 370) if abs(x) < 40 else (124, 266)
        p.append(geo.box("floorrib", (2.0, hi - lo, 1.2), (x, (lo + hi) / 2, Z0 - 1.0), k, 0))
    p.append(mark(m, arts, "floorvent", 20, (-9, 316, Z0 - 0.05), (-1, 0, 0), (0, 1, 0)))
    return p + insides(m)


def insides(m):
    """Stand-ins behind the slots of the bezels."""
    return [*caddy_mouth(m), geo.box("fill_fd", (125, 1, 40), (BX, 19, FD[0] + 5), m["void"], 0)]


def caddy_mouth(m):
    """What the dust door of the CD drive hides: a dark throat for the caddy, spring fingers in its floor and a guide on each side.
    The open version has the whole drive here (quadra800_open_drives.py)."""
    z0, z1, y0, y1 = CD[0] + 20.8, CD[0] + 34.6, 6.1, 66.0
    ring = [(BX - 70.6, z0), (BX + 70.6, z0), (BX + 70.6, z1), (BX - 70.6, z1)]
    throat = geo.loft("fill_throat", [geo.xz(ring, y) for y in (y0, y1)], m["drive"], False, True)
    p = [throat, geo.box("fill_carriage", (128, 1.5, 7.4), (BX, 48, z0 + 5.4), m["gap"], 0)]
    for x, w in ((-52, 20), (-35, 4), (-19, 13), (8, 30), (30, 9)):
        p.append(geo.box("fill_finger", (w, 9, 1.5), (BX + x, 28, z0), m["steel"], 0))
    for s in (-1, 1):
        p.append(geo.box("fill_guide", (3.2, 40, 1.4), (BX + s * 68.8, 44, z0 + 4.2), m["steel"], 0))
    return p


def controls(cover, at):
    """The light and the dust door of the placed computer."""
    x, y, z = at
    return {
        "lamp_power": lamp("system", named(cover, "led"), "#6be03a"),
        "door_cd": {"of": "system", "parts": named(cover, "p_cdface", "cdfaceback"), "at": (x + BX, y + 7.0, z + CD[0] + 33.2), "name": "Dust door of the CD-ROM drive",
                    "open": {"axis": (1, 0, 0), "deg": 86, "time": 0.4}},
    }  # fmt: skip
