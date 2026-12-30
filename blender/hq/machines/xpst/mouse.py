"""Microsoft wheel mouse of the set: the asymmetric, kidney-shaped body Microsoft sold as the IntelliMouse.

The plan is read off a straightened photo (thousandths of the picture, then scaled to the maker's
115 x 66 mm); the side profile is an estimate held to the maker's 40 mm height. Local frame: middle of
the body at 0, 0, the buttons towards +Y (away from the user), z 0 the desk.
"""

import math

import geo

try:
    from mathutils.bvhtree import BVHTree
except ImportError:  # the art stage runs outside Blender
    BVHTree = None

L, W, H = 115.0, 66.0, 40.0
OUT = [(150, 62), (200, 32), (290, 10), (424, 0), (520, 14), (600, 36), (632, 62), (648, 130), (662, 220), (669, 330), (668, 440), (655, 580),
       (630, 700), (585, 820), (520, 915), (430, 985), (330, 1024), (240, 1022), (160, 985), (90, 910), (46, 800), (32, 700),
       (42, 610), (68, 520), (100, 430), (121, 340), (129, 240), (133, 130)]  # fmt: skip
SX, SY = W / (669 - 32), L / 1026


def pt(px, py):
    return ((px - 350) * SX, (513 - py) * SY)


def outline(n=60):
    """Closed Catmull-Rom through the read points: n/2 even steps up the right side from the tail's lowest point (0)
    to the nose (n/2), and as many back down the left, so that point k and point n - k face each other."""
    p = [geo.Vector((*pt(*q), 0)) for q in reversed(OUT)]
    fine, m = [], len(p)
    for i in range(m):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]
        for k in range(6):
            t = k / 6
            fine.append(
                0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    tail = min(range(len(fine)), key=lambda i: fine[i].y)
    fine = fine[tail:] + fine[: tail + 1]
    nose = max(range(len(fine)), key=lambda i: fine[i].y)
    out = []
    for side in (fine[: nose + 1], fine[nose:]):
        total = [0.0]
        for a, b in zip(side, side[1:], strict=False):
            total.append(total[-1] + (b - a).length)
        j = 0
        for i in range(n // 2):
            s = total[-1] * i / (n // 2)
            while total[j + 1] < s:
                j += 1
            out.append(side[j].lerp(side[j + 1], (s - total[j]) / max(1e-6, total[j + 1] - total[j])))
    return out


CREST = [(-0.02, 17), (0.12, 29), (0.28, 37.5), (0.42, H), (0.58, 38.4), (0.75, 32.5), (0.9, 28.5), (1.02, 25.5)]


def crest(y):
    """Height of the back along the body: low nose, hump behind the middle, round tail; one curve without corners."""
    t = min(max((y + L / 2) / L, CREST[0][0]), CREST[-1][0])  # 0 tail, 1 nose
    k = next(i for i in range(len(CREST) - 1) if t <= CREST[i + 1][0])

    def slope(i):
        (a, u), (b, v) = CREST[max(i - 1, 0)], CREST[min(i + 1, len(CREST) - 1)]
        return 0.0 if CREST[i][1] == H else (v - u) / (b - a)

    (a, u), (b, v) = CREST[k], CREST[k + 1]
    d, q = b - a, (t - a) / (b - a)
    return (
        u * (1 + 2 * q) * (1 - q) ** 2
        + slope(k) * d * q * (1 - q) ** 2
        + v * q * q * (3 - 2 * q)
        - slope(k + 1) * d * q * q * (1 - q)
    )


# (how far in towards the spine, share of the height there)
PROF = [(0.05, 0.0), (0.02, 0.05), (0.0, 0.16), (0.0, 0.36), (0.02, 0.54), (0.05, 0.7), (0.11, 0.83), (0.22, 0.91),
        (0.4, 0.955), (0.6, 0.982), (0.8, 0.9955), (1.0, 1.0)]  # fmt: skip


def body(m):
    """The shell. Both flanks end on the same row of points along the spine, so that the back is one closed skin."""
    edge = outline()
    n = len(edge)
    core = geo.Vector((*pt(385, 500), 0))
    # The spine runs from above the tail's own lowest point to below the nose's foremost one, evenly divided: were it straight
    # ahead of the body instead, the first rows would cross at both ends and fold the skin.
    lo, hi = (geo.Vector((edge[k].x, core.y + (edge[k].y - core.y) * 0.72, 0)) for k in (0, n // 2))
    spine = [lo.lerp(hi, 2 * k / n) for k in range(n // 2 + 1)]
    bm = geo.bmesh.new()
    rows, joint = [], []
    for i, f in PROF:
        row = []
        for j, p in enumerate(edge):
            k = min(j, n - j)
            if i == 1.0 and j > k:
                row.append(row[k])  # the vertex of the other flank
                continue
            q = p.lerp(spine[k], i)
            row.append(bm.verts.new((q.x, q.y, 0.8 + (crest(q.y) - 0.8) * f)))
        rows.append(row)
    for a, b in zip(rows, rows[1:], strict=False):
        for j in range(n):
            g = (j + 1) % n
            bm.faces.new((a[j], a[g], b[g], b[j]))
    bm.faces.new(rows[0])
    for j in range(n):  # where the upper shell meets the lower one, 13 mm up at the nose and 9 at the tail
        z = 11 + 4 * edge[j].y / L
        a, b = next((a[j].co, b[j].co) for a, b in zip(rows, rows[1:], strict=False) if b[j].co.z >= z)
        q = a.lerp(b, (z - a.z) / (b.z - a.z))
        joint.append((q, geo.Vector((edge[j].x - core.x, edge[j].y - core.y, 0)).normalized()))
    ob = geo._link("mbody", bm, m["mwhite"])
    geo.shade(ob, math.radians(70))
    return ob, joint


def groove(path, mat, w=0.42):
    """A joint in the shell: a low dark ridge whose rims stand in the surface, so that it cannot break up.
    `path` holds points on the surface with their normals."""
    bm = geo.bmesh.new()
    rows = []
    for i, (p, n) in enumerate(path):
        d = path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]
        s = d.cross(n).normalized() * w
        rows.append([bm.verts.new(q) for q in (p - s - n * 0.2, p + n * 0.2, p + s - n * 0.2)])
    faces = []
    for a, b in zip(rows, rows[1:], strict=False):
        for k in (0, 1):
            faces.append(bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])))
    bm.normal_update()
    if faces[0].normal.dot(path[0][1]) + faces[1].normal.dot(path[0][1]) < 0:
        geo.bmesh.ops.reverse_faces(bm, faces=faces)
    me = geo.bpy.data.meshes.new("mseam")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("mseam", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(80))
    ob.vertex_groups.new(name="near_only").add(range(len(me.vertices)), 1.0, "REPLACE")
    return ob


# the seam behind the buttons with its dip under the wheel, from flank to flank
SEAM = [(160, 247), (200, 236), (240, 228), (280, 220), (320, 215), (360, 211), (392, 210), (403, 213), (413, 221), (424, 231), (436, 236), (448, 232),
        (457, 224), (467, 217), (484, 213), (512, 215), (540, 218), (570, 224), (600, 231), (626, 239)]  # fmt: skip
WHEEL = (431, 122)  # its middle; the opening runs from 7 to 20 mm behind the nose, by the strips before and behind it


def mouse(m, arts):
    ob, joint = body(m)
    trees = []

    def look(o):
        trees.append(BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]))

    def hit(c, d):
        """Where the surface is met on the way in to `c` against the direction `d`."""
        got = [t.ray_cast(c + d * 90, -d) for t in trees]
        p, n, _, _ = min((g for g in got if g[0]), key=lambda g: g[3])
        return p, n if n.dot(d) > 0 else -n

    def follow(path):
        """More points where the chord between two would leave the surface by 0.05 mm."""
        for _ in range(3):
            fine = [path[0]]
            for (p, n), (q, k) in zip(path, path[1:], strict=False):
                mid = (p + q) / 2
                got = hit(mid - (n + k).normalized() * 3, (n + k).normalized())
                if (got[0] - mid).length > 0.05 and (q - p).length > 0.5:
                    fine.append(got)
                fine.append((q, k))
            path = fine
        return path

    up = geo.Vector((0, 0, 1))

    def top(px, py):
        return hit(geo.Vector((*pt(px, py), 0)), up)

    look(ob)
    (wx, wy), (nx, ny) = pt(*WHEEL), pt(424, 0)
    # the seam: down over the back as read, then along the flank to the joint of the two shells
    path = [top(*p) for p in SEAM]
    ends = []
    for (p, _), px, py in ((path[0], 131, 252), (path[-1], 667, 252)):
        side, y1 = (-1 if px < 400 else 1), pt(px, py)[1]
        c = geo.Vector((0, 0, 11 + 4 * y1 / L))
        a0 = math.atan2(p.z - c.z, side * p.x)
        way = []
        for i in range(1, 8):
            a = a0 * (1 - i / 7)
            c.y = p.y + (y1 - p.y) * min(1, i / 4)
            way.append(hit(c, geo.Vector((side * math.cos(a), 0, math.sin(a)))))
        ends.append(way)
    path = [*reversed(ends[0]), *path, *ends[1]]
    out = [ob, groove(follow(path), m["groove"]), groove([*joint, joint[0]], m["groove"], 0.34)]
    # shallow oval dish round the wheel, reaching back to the dip of the seam
    n, dish = 28, []
    turn = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    oval = [(wx + 7.2 * a, ny - 14.7 + 11.0 * b) for a, b in turn]

    def soft(v):
        return math.copysign(abs(v) ** 0.7, v)

    open_ = [(wx + 4.9 * soft(a), wy + 6.5 * soft(b)) for a, b in turn]
    for share, drop in ((-0.05, -0.03), (0.35, 0.45), (0.8, 0.8), (1, 1.0)):
        row = []
        for (a, b), (c, d) in zip(oval, open_, strict=True):
            x, y = a + (c - a) * share, b + (d - b) * share
            row.append(hit(geo.Vector((x, y, 0)), up)[0] - up * drop)
        dish.append(row)
    front, rear = (hit(geo.Vector((wx, wy + s * 6.5, 0)), up)[0] for s in (1, -1))
    geo.cut(ob, [geo.prism("c", oval, "z", 14, 60, None)], None, False)
    d = geo.loft("mdish", dish, m["mwhite"], False, False)
    if sum(p.normal.z for p in d.data.polygons) < 0:
        d.data.flip_normals()
    well = geo.loft("mwell", [dish[-1], [p - up * 7 for p in dish[-1]]], m["void"], False, True)
    well.data.flip_normals()
    out += [d, well]
    trees.clear()
    look(ob)
    look(d)
    # split between the buttons: up over the nose to the wheel, and from the wheel to the seam
    c = geo.Vector((nx, ny - 12, 13.0))
    a1 = math.atan2(front.z - 1 - c.z, wy + 6.5 - c.y)
    way = [hit(c, geo.Vector((0, math.cos(a1 * i / 9), math.sin(a1 * i / 9)))) for i in range(10)]
    out.append(groove(follow(way), m["void"]))
    y0, y1 = wy - 6.5, pt(0, 236)[1]
    out.append(groove([hit(geo.Vector((wx, y0 + (y1 - y0) * i / 5, 0)), up) for i in range(6)], m["void"]))
    # the wheel is crowned: what stands out of the opening is an oval with round ends
    ln = (front - rear).normalized()
    c = (front + rear) / 2 - geo.Vector((0, -ln.z, ln.y)) * 7.6
    a0 = math.atan2(ln.z, ln.y)
    rim = []
    for x, r in (
        (-4.25, 6.2),
        (-3.9, 7.6),
        (-3.0, 8.6),
        (-1.6, 9.1),
        (0, 9.25),
        (1.6, 9.1),
        (3.0, 8.6),
        (3.9, 7.6),
        (4.25, 6.2),
    ):
        arc = [a0 + math.radians(32 + 116 * i / 10) for i in range(11)]
        rim.append([geo.Vector((wx + x, c.y + r * math.cos(a), c.z + r * math.sin(a))) for a in arc])
    bm = geo.bmesh.new()
    rows = [[bm.verts.new(p) for p in r] for r in rim]
    for a, b in zip(rows, rows[1:], strict=False):
        for k in range(10):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    wheel = geo._link("wheel", bm, m["wheel"])
    if sum(p.normal.z for p in wheel.data.polygons) < 0:
        wheel.data.flip_normals()
    geo.shade(wheel, math.radians(60))
    out.append(wheel)
    # the print sits on the curved back, under the left button
    a, b = geo.Vector((177, 278, 0)), geo.Vector((375, 249, 0))
    high = (b - a).length * SX / arts["microsoft"][1] / SY

    def at(u, v):
        p = a.lerp(b, u + 0.5)
        q, nn = top(p.x, p.y - high * v)
        return q + nn * 0.18

    out.append(geo.wrap_decal("d_ms", at, m["decal"], arts["microsoft"][0], 26, 3))
    out.append(geo.cylinder("mboot", 3.4, ny - 4, ny + 5, "y", m["cable"], (nx, 12.5), 12))
    out.append(geo.prism("mbase", [(p.x * 0.92, p.y * 0.94) for p in outline(24)], "z", 0.0, 1.4, m["mwhite"]))
    return out


def cord_end():
    x, y = pt(424, 0)
    return (x, y + 4, 12.5)


def far(mat):
    e = outline(12)
    lo = [geo.Vector((p.x, p.y, 0)) for p in e]
    mid = [geo.Vector((p.x, p.y, crest(p.y) * 0.4)) for p in e]
    up = [geo.Vector((p.x * 0.72, p.y * 0.8, crest(p.y * 0.8) * 0.88)) for p in e]
    tip = [geo.Vector((p.x * 0.3, p.y * 0.45, crest(p.y * 0.45) * 0.985)) for p in e]
    return [geo.loft("f", [lo, mid, up, tip], mat, True, True)]


__all__ = ["cord_end", "far", "mouse"]
