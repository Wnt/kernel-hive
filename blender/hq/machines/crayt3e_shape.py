"""Covers of a T3E cabinet in the cabinet's own frame (crayt3e_layout.py). `m` holds the materials."""

import geo
from machines import crayt3e_layout as lay
from machines.crayt3e_layout import X, Y

SIDES = {
    "front": lambda u, z, d: (u, -d, z),
    "rear": lambda u, z, d: (u, d, z),
    "right": lambda u, z, d: (d, u, z),
    "left": lambda u, z, d: (-d, u, z),
    "top": lambda u, v, d: (u, v, d),
}


def relief(name, side, us, zs, cell, base, back, r=1.5, seg=1):
    """A slab whose outer face lies at a depth of its own in every cell of the grid us x zs.

    `cell(u, z)` gives (depth, material) in the middle of a cell, or None where there is nothing; depths grow outwards, `base` is the
    plane of the inner face in the material `back`."""
    import bmesh

    at = SIDES[side]
    us, zs = sorted(set(us)), sorted(set(zs))
    grid = [[cell((a + b) / 2, (c + d) / 2) for c, d in zip(zs, zs[1:])] for a, b in zip(us, us[1:])]
    depths = sorted({c[0] for col in grid for c in col if c} | {base})
    mats, seen = [], {}
    bm = bmesh.new()

    def vert(p):
        q = tuple(round(v, 3) for v in at(*p))
        if q not in seen:
            seen[q] = bm.verts.new(q)
        return seen[q]

    def quad(pts, mat):
        if mat not in mats:
            mats.append(mat)
        f = bm.faces.new([vert(p) for p in pts])
        f.material_index = mats.index(mat)

    def wall(p, q, a, b, mat):
        """Upright faces between the depths a and b over the edge p-q."""
        a, b = sorted((a, b))
        run = [d for d in depths if a <= d <= b]
        for d, e in zip(run, run[1:]):
            quad([(*p, d), (*q, d), (*q, e), (*p, e)], mat)

    def look(i, j):
        return grid[i][j] if 0 <= i < len(grid) and 0 <= j < len(grid[0]) else None

    for i in range(len(grid)):
        for j in range(len(grid[0])):
            c = grid[i][j]
            if not c:
                continue
            a, b, lo, hi = us[i], us[i + 1], zs[j], zs[j + 1]
            quad([(a, lo, c[0]), (b, lo, c[0]), (b, hi, c[0]), (a, hi, c[0])], c[1])
            if back:
                quad([(a, lo, base), (b, lo, base), (b, hi, base), (a, hi, base)], back)
            for o, p, q in ((look(i - 1, j), (a, lo), (a, hi)), (look(i + 1, j), (b, lo), (b, hi)),
                            (look(i, j - 1), (a, lo), (b, lo)), (look(i, j + 1), (a, hi), (b, hi))):  # fmt: skip
                low = o[0] if o else base
                if c[0] > low:
                    wall(p, q, low, c[0], c[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if not back:  # an open skin: recalc cannot tell its sides, the largest outer face can
        out = [at(0, 0, 1)[k] - at(0, 0, 0)[k] for k in range(3)]
        big = max(bm.faces, key=lambda f: f.calc_area())
        if sum(p * q for p, q in zip(big.normal, out)) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
    if not r:  # far version: as few faces as the shape allows
        bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
        bmesh.ops.triangulate(bm, faces=bm.faces)
    ob = _object(name, bm, mats)
    if r:
        geo.bevel(ob, r, seg)
    return ob


def _object(name, bm, mats):
    import bpy

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for x in mats:
        me.materials.append(x)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob)
    return ob


def front_cell(m):
    """Depths of the door at the control end, drawing numbers; the strips are pads of their own in a shallow recess."""

    def cell(u, z):
        x = u / 0.9941
        n = sum(z < lv for lv in lay.LEVELS)
        if x > 1022 - 19 * n:
            return None
        if n == 0 or x < 278:
            return -Y(3), m["paint"]
        if x < 493 or z > 1284:
            return -Y(17), m["paint"]
        if z > lay.PLATE[2]:
            return -Y(lay.PLATE[4]), m["paint"]
        return -Y(60 if n == 3 and x > 728 else 41), m["paint"]

    return cell


def strips(m, fine):
    """The red pads: four strips that turn the corner, each a little deeper than the one outside it."""
    y1 = Y(17) + 1

    def pad(x0, x1, z0, z1, k):
        if fine:  # the joints look about 3 mm wide in photos
            x0, x1, z0, z1 = (
                x0 - 0.9,
                x1 + 0.9,
                z0 - (0.9 if z0 > lay.KICK + 9 else 0),
                z1 + (0.9 if z1 > lay.KICK else 0),
            )
        y = Y(lay.STRIP_Y[k])
        size = (X(x1) - X(x0), y1 - y, z1 - z0)
        return geo.box("strip", size, ((X(x0) + X(x1)) / 2, (y + y1) / 2, z0), m["red"], 1.2 if fine else 0, 1)

    if not fine:
        return [pad(278, 493, lay.FOOT, 1496, 0), pad(493, 1003, 1284, 1496, 0)]
    out = []
    for i, (x0, x1) in enumerate(lay.STRIP_X):
        out += [pad(x0, x1, lay.FOOT, lay.KICK - 1.6, i), pad(x0, x1, lay.KICK + 1.6, 1279, i)]
        out += [pad(x0, x1, z0, z1, min(i, j)) for j, (z0, z1) in enumerate(lay.STRIP_Z)]
    return out + [pad(498, 1003, z0, z1, j) for j, (z0, z1) in enumerate(lay.STRIP_Z)]


def kick(m, runs, side):
    """Dark hairline of the seam near the floor: a face for every (x0, x1, y) of the door."""
    n = -1 if side == "front" else 1
    a, b = lay.KICK - 1.6, lay.KICK + 1.6
    return [
        geo.face(
            "kick", [(X(p), y + 0.35 * n, z) for p, z in ((x0, a), (x1, a), (x1, b), (x0, b))], (0, n, 0), m["gap"]
        )
        for x0, x1, y in runs
    ]


def front_door(m, fine=True):
    """Door of the control end with its red strips."""
    xs = [X(v) for v in (57, 278, 493, 728, 965, 984, 1003, 1022)]
    zs = [lay.FOOT, *lay.LEVELS, 1284, lay.H]
    back = m["metal"] if fine else None
    out = [
        relief(
            "front_door",
            "front",
            xs,
            zs,
            front_cell(m),
            -lay.FRONT_BACK if fine else -lay.SEAMS[0],
            back,
            1.4 if fine else 0,
        ),
        *strips(m, fine),
    ]
    return out + (kick(m, ((58, 277, 0), (494, 727, Y(41)), (729, 964, Y(60))), "front") if fine else [])


def rear_door(m, fine=True):
    """Door of the module end: every lower level stands further out."""

    def cell(u, z):
        x = u / 0.9941
        n = sum(z < lv for lv in lay.LOW)
        if x < 57 - 19 * n:
            return None
        k = next((k for k, end in ((3, 256), (2, 512), (1, 768)) if n >= k and x < end), 0)
        return Y(2052 + 19 * k), m["paint"]

    xs = [X(v) for v in (0, 19, 38, 57, 256, 512, 768, 1022)]
    zs = [lay.FOOT, *lay.LOW, lay.H]
    out = [relief("rear_door", "rear", xs, zs, cell, lay.REAR_BACK, m["metal"] if fine else None, 1.4 if fine else 0)]
    runs = ((1, 255, Y(2109)), (257, 511, Y(2090)), (513, 767, Y(2071)), (769, 1021, Y(2052)))
    return out + (kick(m, runs, "rear") if fine else [])


def side(m, which, k, fine=True):
    """Cover k (from the control end) of a side; cover 0 is the hinged side door. The far version has one for the whole side."""
    y0, y1 = (lay.SEAMS[k] + lay.GAP, lay.SEAMS[k + 1] - lay.GAP) if fine else (lay.SEAMS[0], lay.SEAMS[-1])
    if which == "right":
        steps, zs, sign, base = (570, 1066, 1564), lay.LEVELS, 1, lay.INNER[1] + 3
    else:
        steps, zs, sign, base = (526, 1055, 1581), lay.LOW, -1, -(lay.INNER[0] - 3)
    f = lay.right if which == "right" else lay.left

    def cell(u, z):
        return sign * X(f(u / 0.9938 + 3, z)), m["paint"]

    ys = [y0, y1, *(Y(v) for v in steps if y0 + 4 < Y(v) < y1 - 4)]
    return relief(
        f"side_{which}_{k}",
        which,
        ys,
        [lay.FOOT, *zs, lay.H],
        cell,
        base,
        m["metal"] if fine else None,
        2.0 if fine else 0,
    )


def roof(m, fine=True):
    """Plate between the side covers with its two sunk grilles."""
    x0, x1 = lay.INNER[0] + 5, lay.INNER[1] - 1
    y0, y1 = lay.FRONT_BACK + 7, lay.REAR_BACK - 7
    (a, b), (c, d) = lay.SLOTS
    p, q = lay.SLOT_Y

    def cell(u, v):
        hole = p < v < q and (a < u < b or c < u < d)
        return (lay.ROOF - 22, m["grille"]) if hole else (lay.ROOF - 2, m["paint"])

    out = [
        relief(
            "roof",
            "top",
            [x0, a, b, c, d, x1],
            [y0, p, q, y1],
            cell,
            lay.ROOF - 40,
            m["void"] if fine else None,
            1.2 if fine else 0,
        )
    ]
    if fine:
        for s0, s1 in lay.SLOTS:
            pegs = [
                (x, y0 + (y1 - y0) * k / 5)
                for y0, y1 in ((p + 25, q - 25),)
                for k in range(6)
                for x in (s0 - 14, s1 + 14)
            ]
            pegs += [((s0 + s1) / 2, p - 14), ((s0 + s1) / 2, q + 14)]
            out += [geo.cylinder("peg", 4.5, lay.ROOF - 3, lay.ROOF + 5, "z", m["gap"], pt, 6) for pt in pegs]
        z = lay.ROOF - 20
        for s0, s1 in lay.SLOTS:  # ribs of the grille
            out += [
                geo.box("rib", (s1 - s0 - 2, 3, 6), ((s0 + s1) / 2, p + (q - p) * k / 14, z - 2), m["gap"], 0)
                for k in range(1, 14)
            ]
    return out


def core(m):
    """Dark body behind the covers with the openings at both ends, and the rim of the frame round each."""
    x0, x1 = lay.INNER
    f, r = lay.FRONT_BACK + 3, lay.REAR_BACK - 3
    b, e = lay.BOX_Y + 6, lay.MOD_Y - 26
    out = [geo.box("core", (x1 - x0, e - b, lay.ROOF - 60), ((x0 + x1) / 2, (b + e) / 2, 18), m["void"], 0)]
    for y0, y1 in ((f, b), (e, r)):
        c, w = (y0 + y1) / 2, y1 - y0
        out += [
            geo.box("rim", (26, w, lay.ROOF - 46), (x0 + 13, c, 18), m["metal"], 1.5, 1),
            geo.box("rim", (26, w, lay.ROOF - 46), (x1 - 13, c, 18), m["metal"], 1.5, 1),
            geo.box("rim", (x1 - x0 - 52, w, 24), ((x0 + x1) / 2, c, 18), m["metal"], 1.5, 1),
            geo.box("rim", (x1 - x0 - 52, w, 24), ((x0 + x1) / 2, c, lay.ROOF - 52), m["metal"], 1.5, 1),
        ]
    out.append(geo.box("foot", (X(880), r - f - 120, 20), ((x0 + x1) / 2, (f + r) / 2, 0), m["void"], 0))
    return out


def link(m, fine=True):
    """Covered way for the cables between the cabinets, in the frame of the whole set."""
    x0, x1, (y0, y1) = lay.LINK
    out, z1 = [], lay.ROOF - 5
    levels = [lay.FOOT, *lay.LEVELS, z1]
    for k, (a, b) in enumerate(zip(levels, levels[1:])):
        more = 0 if k == 3 else 21  # both right sides step back below the top level: reach in
        g = 1.5 if fine else 0
        size = (x1 - x0 + 2 * more, y1 - y0 - 3 * (3 - k), b - a - 2 * g)
        out.append(geo.box("link", size, (0, (y0 + y1) / 2, a + g), m["paint"], 1.5 if fine else 0, 1))
    if fine:
        out.append(geo.box("link_core", (x1 - x0 + 8, y1 - y0 - 24, z1 - 30), (0, (y0 + y1) / 2, 12), m["gap"], 0))
    return out
