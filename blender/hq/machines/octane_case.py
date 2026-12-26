"""Octane: the teal mouldings (cover, bezel, door) and the dark base, cut from the common surface in octane_shape.
Every function returns its own objects. `fine` = False gives the few faces the far version needs, without thickness.
"""

import math

import geo

from machines import octane_shape as s

try:
    import bmesh
    from mathutils import Vector
except ImportError:
    bmesh = Vector = None

WALL = 2.5
EDGE_R = 3.0


def skin(name, grids, mat, wall=WALL, angle=32, out=None, weld=0.02):
    """Grids of points (rows of equal length) welded to one surface and given a wall inwards.
    `out(centre)` tells which way is outside."""
    bm = bmesh.new()
    for g in grids:
        vs = [[bm.verts.new(p) for p in row] for row in g]
        for a, b in zip(vs, vs[1:], strict=False):
            for i in range(len(a) - 1):
                q = [a[i], a[i + 1], b[i + 1], b[i]]
                if (q[0].co - q[2].co).length < 0.01 or (q[1].co - q[3].co).length < 0.01:
                    continue
                bm.faces.new(q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, dist=0.01, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    big = max(bm.faces, key=lambda f: f.calc_area())
    if big.normal.dot(Vector(out)) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    import bpy

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    if wall:
        m = ob.modifiers.new("s", "SOLIDIFY")
        m.thickness, m.offset, m.use_even_offset, m.use_quality_normals = wall, -1, False, True
        geo.apply_mods(ob)
    geo.shade(ob, math.radians(angle))
    return ob


def outwards(ob):
    """Turn a convex-looking part whose faces look at its own middle."""
    me = ob.data
    mid = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    if sum(p.area * p.normal.dot((p.center - mid).normalized()) for p in me.polygons) < 0:
        me.flip_normals()
    return ob


def lerp(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


# --- top cover -------------------------------------------------------------


def stations(fine):
    if not fine:
        return [-185, -120, -60, 8]
    ys = [s.SLOTS[0][1], s.SLOTS[-1][1] + 36, 5.5, 8]
    for a, b in s.SLOTS[1:]:
        ys += [a - 0.8, a, b]
    for _, c in s.ramps():
        ys += [c - 0.1, c]
    return sorted(ys)


def rear(x):
    """The cover ends 6 mm earlier over the strip."""
    return 2.0 if x < s.NOTCH else 8.0


def column(side, y, w=None, n=5):
    """Side of the case at depth y: base joint up to the eave."""
    a, b = s.eave(y, side, w)
    z0 = s.base_top(y) + 0.7
    return [(side * s.W, y, z) for z in lerp(z0, 352, n)] + [(x, y, z) for x, z in a], [(x, y, z) for x, z in b]


ROOF_X = [-108, s.STEP - 0.5, s.STEP + 0.5, s.NOTCH - 0.3, s.NOTCH + 0.3, -50, -25, 0, 25, 50, 75, 100]


def cover(m, fine=True):
    """One moulding, top and both sides: lifts straight off once the bezel is gone."""
    out = []
    ys = stations(fine)
    xs = ROOF_X if fine else [s.STEP - 0.5, s.STEP + 0.5, -30, 30, 80]
    for sd in (-1, 1):
        n = 5 if fine else 4
        side, lips = [], []
        for y in ys:
            a, b = column(sd, y, None if fine else 0, n)
            end = min(y, 2.0) if sd < 0 else y
            side.append([(p[0], end, p[2]) for p in a])
            lips.append([(p[0], end, p[2]) for p in b])
        gaps = []
        # the run in front of the first rib: the side alone, under slot 1
        first = []
        for i in range(5 if fine else 2):
            q = i / (4 if fine else 1)
            row = []
            for k, p in enumerate(column(sd, -185, 1 if fine else 0, n)[0]):
                y0 = s.side_seam(p[2]) + 0.8
                y = y0 + (-185 - y0) * q
                z = s.base_top(y) + 0.7 if k == 0 else p[2] if k >= n else None
                if z is None:
                    z = s.base_top(y) + 0.7 + (352 - s.base_top(y) - 0.7) * k / n
                row.append((p[0], y, z))
            first.append(row)
        gaps.append(first)
        gaps.append(side)
        gaps.append(lips)
        for i, y in enumerate(ys[:-1]):  # the ribs themselves: the bridge between side and eave
            if not fine or s.ribbed((y + ys[i + 1]) / 2) < 0.97:
                gaps.append([[side[i][-1], lips[i][0]], [side[i + 1][-1], lips[i + 1][0]]])
        out.append(gaps)
    # roof between the two eaves
    top = []
    for y in ys:
        row = [(sd * s.EDGE, y, s.roof(sd * s.EDGE, y)) for sd in (-1, 1)]
        mid = [(x, y, s.roof(x, y)) for x in xs]
        top.append([(p[0], min(p[1], rear(p[0])), p[2]) for p in (row[0], *mid, row[1])])
    front = []
    for i in range(3 if fine else 2):
        q = i / (2 if fine else 1)
        front.append([(x, y, s.roof(x, y)) for x in (-s.EDGE, *xs, s.EDGE) for y in [s.roof_seam(x) + 0.5 + (-185 - s.roof_seam(x) - 0.5) * q]])
    grids = out[0] + out[1] + [top, front]
    ob = skin("cover", grids, m["teal"], WALL if fine else 0, 54, _outward(grids))
    return geo.join([ob, *(wedge(m, sd, b, c) for sd in (-1, 1) for b, c in s.ramps())], "cover") if fine else ob


def wedge(m, sd, b, c):
    """A rib's front face: one slant from deep in the slot out to the ridge; roll and shoulder run into it."""
    lo, up = s.eave(c, sd, 0)
    rim = [(x, c, z) for x, z in lo + up[1:]]
    deep = [(sd * (s.W - 15), b, z) for _, _, z in rim[:-1]] + [(rim[-1][0], b, s.roof(sd * s.EDGE, b) - 2)]
    return skin("cover_rib", [[deep, rim]], m["teal"], 0, 34, (sd * 0.6, -1, 0))


def _outward(grids):
    """Normal of the largest quad, pointing away from the middle of the case."""
    best, way = 0, (0, 0, 1)
    for g in grids:
        for a, b in zip(g, g[1:], strict=False):
            for i in range(len(a) - 1):
                p, q, r, t = (Vector(v) for v in (a[i], a[i + 1], b[i + 1], b[i]))
                n = (r - p).cross(t - q)
                if n.length > best + 1e-3:
                    c = (p + q + r + t) / 4 - Vector((0, -160, 200))
                    best, way = n.length, n if n.dot(c) > 0 else -n
    return way


# --- front pieces ----------------------------------------------------------


def outline(side, z0, x1, n_side, n_top):
    """Rim of the front from (side, z0) up, round the upper corner and in to x1, as (parameter, function of depth -> (x, z)).
    Returns (points up to the corner's middle, points after it); each a function y -> (x, z)."""

    def up(q):
        def f(y):
            _, b = s.eave(y, side, 0)
            cz = b[0][1] - s.R * math.sin(s.ARC[-1])
            return (side * s.W, z0 + (cz - z0) * q)

        return f

    def arc(t):
        def f(y):
            zr = s.roof(side * s.EDGE, y)
            return (side * (s.W - s.R + s.R * math.cos(t)), zr - s.R * math.cos(s.SLOPE) + s.R * math.sin(t))

        return f

    def top(x):
        return lambda y: (x, s.roof(x, y, side < 0))

    a0 = math.pi / 2 - s.SLOPE
    k = 3
    one = [up(q) for q in lerp(0, 1, n_side)] + [arc(a0 / 2 * i / k) for i in range(1, k + 1)]
    two = [arc(a0 / 2 + a0 / 2 * i / k) for i in range(k)] + [top(x) for x in lerp(side * s.EDGE, x1, n_top)]
    return one, two


def fit(f, depth, r):
    """Where rim function f meets the front surface: (x, z, y of the surface there)."""
    y = -315.0
    for _ in range(12):
        x, z = f(y + r)
        y = depth(x, z)
    return x, z, y


def rimmed(fs, depth, back, r=EDGE_R, seg=3, more=2):
    """Rounded edge and the wall behind it along a rim. Returns (inner row for the front patch, grid)."""
    pts = [fit(f, depth, r) for f in fs]
    _inner, rows = [], [[] for _ in range(seg + 1 + more)]
    for i, (x, z, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, tz) or 1
        nx, nz = -tz / ln, tx / ln
        if nx * (0 - x) + nz * (220 - z) < 0:
            nx, nz = -nx, -nz
        for k in range(seg + 1):
            t = math.pi / 2 * k / seg
            d = r * (1 - math.sin(t))
            px, pz = x + nx * d, z + nz * d
            rows[k].append((px, depth(px, pz) + r * (1 - math.cos(t)), pz))
        end = back(i, x, z)
        y0 = rows[seg][-1][1]
        for k in range(1, more + 1):
            yk = y0 + (end - y0) * k / more
            xk, zk = fs[i](yk)
            rows[seg + k].append((xk, yk, zk))
    return rows[0], rows


def patch(left, right, bottom, top, depth):
    """Coons patch in (x, z) laid on the front surface. left/right run upwards, bottom/top to the viewer's right."""
    n, k = len(left) - 1, len(bottom) - 1
    if len(right) != n + 1 or len(top) != k + 1:
        raise ValueError(f"patch: {len(left)} {len(right)} {len(bottom)} {len(top)}")
    out = []
    for j in range(n + 1):
        v = j / n
        row = []
        for i in range(k + 1):
            u = i / k
            q = []
            for c in (0, 1):
                a = (1 - u) * left[j][c] + u * right[j][c] + (1 - v) * bottom[i][c] + v * top[i][c]
                a -= (1 - u) * (1 - v) * bottom[0][c] + u * (1 - v) * bottom[-1][c] + (1 - u) * v * top[0][c] + u * v * top[-1][c]
                q.append(a)
            row.append((q[0], depth(*q), q[1]))
        out.append(row)
    # edges exactly on the rims
    for j in range(n + 1):
        out[j][0] = (left[j][0], depth(*left[j][:2]), left[j][1])
        out[j][-1] = (right[j][0], depth(*right[j][:2]), right[j][1])
    return out


def xz(row):
    return [(p[0], p[2]) for p in row]


def wall_back(row, dy, r=0.9):
    """Short return wall behind a free edge of a front piece."""
    return [row, [(x, y + r, z) for x, y, z in row], [(x, y + dy, z) for x, y, z in row]]


def side_back(i, x, z):
    return s.side_seam(z)


def lower(m, fine=True):
    """Lower right front: from the base to the light bar, round to the side joint."""
    n, k = (8, 10) if fine else (6, 6)
    top = s.BAR - 1.4
    f = [lambda y, z=z: (s.W, z) for z in lerp(s.front_foot(s.W), top, n)]
    inner, rows = rimmed(f, s.main, side_back, seg=3 if fine else 1, more=1)
    right = xz(inner)
    left = [(s.seam(z), z) for z in lerp(s.front_foot(s.seam(35)), top, n)]
    x0, x1, x2, x3 = left[0][0], right[0][0], left[-1][0], right[-1][0]
    bottom = [(x, s.front_foot(x)) for x in lerp(x0, x1, k)]
    up = [(x, top) for x in lerp(x2, x3, k)]
    p = patch(left, right, bottom, up, s.main)
    grids = [p, rows]
    if fine:
        low = [r[0] for r in p[:2]]  # below 66 mm the gap to the strip is closed by the moulding's own flank
        grids.append([low, [(x, y + 8, z) for x, y, z in low]])
        grids.append([p[-1], [(x, y + 16, z) for x, y, z in p[-1]]])
        q = geo.box("cheek", (2.4, 21, 2.9), (s.W - 1.25, -281.5, top - 0.1), m["teal"], 0)
        return geo.join([skin("bezel_lower", grids, m["teal"], WALL, 32, (0, -1, 0)), q], "bezel_lower")
    return skin("bezel_lower", grids, m["teal"], 0, 32, (0, -1, 0))


def door(m, fine=True):
    """The door: right of the seam and above the light bar, with a part of the top and of the side."""
    n, k = (8, 11) if fine else (5, 7)
    z0 = s.BAR + 1.4
    one, two = outline(1, z0, s.STEP + 0.7, n, k - 3)
    cut = len(one)

    def back(i, x, z):
        if i < cut - 3:
            return s.side_seam(z)
        if x > s.EDGE:
            return -247.5
        return s.door_back(x) - 0.6

    inner, rows = rimmed(one[:-1] + two, s.main, back, seg=3 if fine else 1, more=2 if fine else 1)
    a = xz(inner)
    right, top = a[:cut], a[cut - 1 :][::-1]
    zs = lerp(z0, top[0][1], len(right) - 1)
    left = [(s.seam(z) + 0.4, z) for z in zs]
    top[0] = left[-1]
    bottom = [(x, z0) for x in lerp(left[0][0], right[0][0], len(top) - 1)]
    p = patch(left, right, bottom, top, s.main)
    p[-1] = [inner[i] for i in range(len(inner) - 1, cut - 2, -1)]
    left_end = rows[0][-1]
    p[-1][0] = left_end
    grids = [p, rows]
    if fine:
        grids.append(wall_back(p[0], 5))
        flank = [r[-1] for r in rows]  # flange along the roof's step, 5.7 mm high
        grids.append([flank, [(x, y, z - 5.7) for x, y, z in flank]])
    return skin("door", grids, m["teal"], WALL if fine else 0, 32, (0, -1, 0))


def left_strip(m, fine=True):
    """The left part of the front with its own cheek and roof; it dips under the door's edge."""
    n, k = (12, 5) if fine else (9, 2)
    one, two = outline(-1, s.front_foot(s.W), s.STEP - 0.6, n, k - 3 if fine else 1)
    cut = len(one)

    def back(i, x, z):
        if i < cut - 3:
            return s.side_seam(z)
        if x < -s.EDGE - 0.01:
            return -251.0
        return s.roof_seam(x) - 0.5

    inner, rows = rimmed(one[:-1] + two, s.strip, back, seg=3 if fine else 1, more=3 if fine else 1)
    a = xz(inner)
    left, top = a[:cut], a[cut - 1 :]
    zs = lerp(s.front_foot(s.seam(35)), top[-1][1], len(left) - 1)
    under = [s.seam(z) + 30 * s.smooth((z - 40) / 110) if z < s.BAR - 6 else -75.6 for z in zs] if fine else [s.seam(z) + 2 for z in zs]  # it runs on behind the door, up to the recess
    right = [(u if z < 396 else top[-1][0], z) for u, z in zip(under, zs, strict=True)]
    right = [(x if z < 380 else x + (s.STEP - 0.6 - x) * s.smooth((z - 380) / 16), z) for x, z in right]
    right[-1] = top[-1]
    bottom = [(x, s.front_foot(x)) for x in lerp(left[0][0], right[0][0], len(top) - 1)]
    p = patch(left, right, bottom, top, s.strip)
    p[-1] = list(inner[cut - 1 :])
    for j in range(cut):
        p[j][0] = inner[j]
    return skin("bezel_strip", [p, rows], m["teal"], WALL if fine else 0, 32, (0, -1, 0))


def eave_run(m, side, fine=True):
    """The bezel's own rolled roof edge over slot 1, as far as the first rib."""
    ys = [-246, -230, -205, -185.4]
    g = [[(x, y, z) for x, z in s.eave(y, side, 1)[1]] for y in ys]
    return outwards(skin("bezel_eave", [g], m["teal"], 0, 54, (side, 0, 0.3)))


def back_roof(m, fine=True):
    """Roof of the bezel behind the door."""
    xs = [s.STEP - 0.4, s.STEP + 0.4, -72, -50, -25, 0, 25, 50, 68, 87, 98, 108, 115, 120, 123.5, s.EDGE] if fine else [s.STEP, -50, 0, 50, 87, 108, 120, s.EDGE]
    g = []
    n = 4 if fine else 1
    for i in range(n + 1):
        q = i / n
        g.append([(x, y, s.roof(x, y, False)) for x in xs for a in [s.door_back(max(x, s.STEP))] for y in [a + (s.roof_seam(x) - 0.5 - a) * q]])
    ob = skin("bezel_roof", [g], m["teal"], WALL if fine else 0, 32, (0, 0, 1))
    return ob


def step_wall(m, door=False):
    """The little step between the strip's roof and the rest; its front end is the door's own edge."""
    ys = lerp(s.main(s.STEP, 402) + 3.5, -280, 3) if door else lerp(-292, -193, 5)
    low = 1 if door else 7
    g = [[(s.STEP - (0.45 if door else 0.3), y, s.roof(s.STEP, y, True) - low) for y in ys], [(s.STEP - (0.45 if door else 0.3), y, s.roof(s.STEP, y, False) - (0 if door else 0.3)) for y in ys]]
    return skin("door_step" if door else "bezel_step", [g], m["teal"], 0, 32, (-1, 0, 0))


# --- base ------------------------------------------------------------------


def base(m, fine=True):
    """Dark tray under everything, bowed at the front, with the finger scoop at the seam."""
    ns, nf = (10, 26) if fine else (3, 10)
    path = [(1, y) for y in lerp(3.0, -262.4, ns)]
    front = lerp(142.4, -142.4, nf)
    if fine:
        front = sorted({*(x for x in front if not -26 < x < -16), -18.3, -18.5, -18.9, -19.6, -20.8, -22.6, -26, -80, -95}, reverse=True)

    def scoop(x):
        """Depth of the finger scoop below the front's lower edge: a ramp from the left with a round end at the seam."""
        if not fine or not -98 < x < -18.4:
            return 0.0
        q = (x + 98) / 79.6
        return 8.6 * s.smooth(q * 1.12) if q < 0.94 else 8.6 * math.sqrt(max(0.0, 1 - ((q - 0.94) / 0.06) ** 2))

    def ring(z, t):
        """t = 0 at the floor, 1 at the top edge."""
        out = []
        for _, y in path:
            top = s.base_top(y - 7 * t) + (0 if fine else 3 * t)
            out.append((142.5 - 3.0 * t, y - (7.4 * t if y < -200 else 0), z + (top - z) * t))
        for x in front[1:-1]:
            yb = -298 + 35 * (x / 142.4) ** 2
            xt = x * (139.5 / 142.4)
            yt = min(s.main(xt, 36) if xt > -18.6 else s.strip(xt, 36), -269.8) + (0.4 if fine else 2.2)
            top = s.front_foot(xt) - 0.8 - scoop(x) if fine else s.front_foot(xt) + 4  # the far base runs up behind the front: no gap
            out.append((x + (xt - x) * t, yb + (yt - yb) * t, z + (top - z) * t))
        for _, y in reversed(path):
            top = s.base_top(y - 7 * t) + (0 if fine else 3 * t)
            out.append((-142.5 + 3.0 * t, y - (7.4 * t if y < -200 else 0), z + (top - z) * t))
        return out

    ts = (0, 0.03, 0.5, 1) if fine else (0, 1)
    g = [ring(0.8 if t == 0 else 0.0, t) for t in ts]
    if fine:
        g[0] = [(x * 0.994, y + (0.8 if y < -250 else 0), 0.0) for x, y, z in g[0]]
        g[1] = [(x, y, 1.0) for x, y, z in ring(0.0, 0.03)]
        last = g[-1]
        g.append([(x - math.copysign(4.0, x) if abs(x) > 138 else x, y + (5 if y < -262 else 0), z - 0.2) for x, y, z in last])
    body = outwards(skin("base", [g], m["base"], 0, 30, _outward([g])))
    out = [body]
    if fine:
        ring0 = [(x, y) for x, y, z in g[0]]
        # the scoop's own floor: from its rim it rises backwards under the bezel, closed
        rim = [p for p in g[3] if -98 < p[0] * 142.4 / 139.5 < -18.3 and p[1] < -262]
        shelf = [rim]
        for dy, up in ((1.6, -0.9), (4.0, 0.6), (8.0, 4.6), (12.0, 10.5)):
            shelf.append([(x, y + dy, min(z + up, s.front_foot(x) + 1.5) if dy > 8 else min(z + up, s.front_foot(x) - 0.4)) for x, y, z in rim])
        out.append(skin("base_scoop", [shelf], m["base"], 0, 60, (0, -0.5, 1)))
        out.append(geo.prism("base_floor", ring0, "z", 0.0, 2.0, m["base"]))
        for x in (-112, 112):
            for y in (-236, -24):
                out.append(geo.cylinder("base_foot", 9, -0.8, 0.4, "z", m["black"], (x, y), 10))
    return out
