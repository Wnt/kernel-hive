"""Front doors of the AlphaServer ES40 pedestal.

The whole front is one surface: columns run up it, rows across it, and every scoop, seam and window is
a pair of rows. Each moulding is a range of cells of that surface, with its own thickness and rims.
Shape and places were read off the photo of the closed pedestal after solving its camera (es40.sources.md).
Local frame: x 0 middle, y 0 the joint between doors and cabinet, z 0 the floor.
"""

import math

import geo
import pipeline as pl
import ports as pt

HALF, TOP, FOOT, SPLIT = 254.0, 782.0, 22.0, 377.5
CAP, DOOR = 745.0, 575.0  # joints above and below the small door
GROOVES = (745.0, 719.0, 694.0, 668.5, 643.5, 618.0, 556.0, 530.5, 467.0, 441.5, 416.0, 356.0, 330.5, 254.0, 228.5, 203.0)
STRIPS = ((505.0, 477.5), (302.0, 274.5), (166.0, 138.5))  # gloss black bands
WIN = (-93.0, 8.0)
DOOR_X = -111.0
GAP = 0.5  # half of a joint
DEEP = 9.5  # scoop at its deepest: P1 shows its cut section at the left joint of the small door
WALL = 13.5  # from the surface to the inner face behind the scoops
LOCKS = (553.0, 212.0)


def u(z):
    return (TOP - z) / TOP


def pillar(z):
    return -(50.0 + 8.8 * u(z))


def width(z):
    return 214.0 - 19.0 * u(z)


def belly(x, z):
    """Middle part: bowed at the top, almost flat at the foot."""
    return -(69.3 - 8.8 * u(z)) - max(32.4 - 34.0 * u(z), 0.0) * (1 - (min(abs(x), 214.0) / 214.0) ** 2)


def lens(z):
    return width(z) - 8.0


# columns: (kind, value). "s" is a share of the scoop's half length, "x" a fixed place, the rest is the step and the pillar
SIDE = ["seam", "side", "r1", "r2", "pil", "pin", "in", "e0", "e1", "e2"]
LEFT = [("s", -v) for v in (1.0, 0.985, 0.967, 0.955, 0.88, 0.8, 0.72)] + [("x", v) for v in (-135.0, -127.0, -119.0, DOOR_X - 0.1, DOOR_X + 0.1, -107.0, -93.0, -76.0, -58.0, -38.0, -15.0, 8.0, 30.0, 36.0)]
RIGHT = [("s", v) for v in (0.3, 0.42, 0.54, 0.65, 0.75, 0.84, 0.91, 0.955, 0.967, 0.985, 1.0)]
COLS = [("L", k) for k in SIDE] + LEFT + RIGHT + [("R", k) for k in reversed(SIDE)]
N0 = len(SIDE)
C_DOOR = N0 + LEFT.index(("x", DOOR_X + 0.1))
C_WIN = (N0 + LEFT.index(("x", WIN[0])), N0 + LEFT.index(("x", WIN[1])))
C_BELLY = (N0 - 4, len(COLS) - N0 + 3)  # inner corner to inner corner


def column(j, z, d=0.0, t=0.0):
    """Point of column j at height z, sunk by d, or on the inner face when t is the wall."""
    kind, v = COLS[j]
    if kind in "sx" and len(kind) == 1:
        x = v * lens(z) if kind == "s" else v
        return x, belly(x, z) + d + (WALL if t else 0.0)
    s, w, p = (-1 if kind == "L" else 1), width(z), pillar(z)
    b = belly(w, z)
    h = HALF - 2.0
    x, y = {"seam": (HALF, -0.6), "side": (h, p + 2.4), "r1": (h - 0.5, p + 1.0), "r2": (h - 1.6, p + 0.2), "pil": (h - 3.2, p), "pin": (w + 1.5, p),
            "in": (w + 0.8, p), "e0": (w + 0.1, b + 1.6), "e1": (w - 0.4, b + 0.5), "e2": (w - 1.6, b)}[v]
    if t:
        x, y = {"seam": (HALF - t, -0.6), "side": (h - t, p + t + 2), "r1": (h - t - 0.1, p + t + 1), "r2": (h - t - 0.8, p + t), "pil": (h - t - 2, p + t),
                "pin": (w + 1.5 - t, p + t + 0.1), "in": (w - t, p + t + 0.4), "e0": (w - t - 0.3, max(p + t + 0.6, b + WALL - 2)), "e1": (w - t - 0.8, b + WALL - 1),
                "e2": (w - t - 1.6, b + WALL)}[v]
    return s * x, y


# --- rows ------------------------------------------------------------------

# scoop: (share of its height, share of its depth). The second pair lies above the edge: a real undercut
SCOOP = ((0.0, 0.0), (-0.055, 0.45), (0.03, 1.0), (0.53, 1.0), (0.69, 0.88), (0.85, 0.5), (1.0, 0.0))
PAD = ((0.0, 0.0), (0.3, 1.0), (4.0, 1.0), (9.0, 1.0), (13.0, 0.95), (14.5, 0.45), (18.5, 0.0))


def lift(x, g):
    """Beside the small door the edges of the third and fourth scoop turn up a little."""
    return 5.0 * ((x + 135.0) / 24.0) ** 2 if g in (3, 4) and -135.0 < x < DOOR_X else 0.0


def pad(x, g):
    """1 where a scoop is squared off round the window."""
    if 2 <= g <= 5 and -119.0 < x < DOOR_X:  # the fixed part runs over into the shape of the door
        return (x + 119.0) / 8.0
    if g == 5:
        a, b = DOOR_X, 30.0
    elif g in (2, 3, 4):
        if DOOR_X < x <= -92.0:
            return 1.0
        a, b = 7.0, 30.0
    else:
        return 0.0
    return 1.0 if a <= x <= b else 0.0


def groove_row(g, i):
    top, (t, amp), (pz, pa) = GROOVES[g], SCOOP[i], PAD[i]

    def at(j):
        kind, v = COLS[j]
        z0 = top - (GAP + 0.2 if g == 0 else 0.0)
        if kind in "LR":
            return z0 - 7.0 + 0.2 * (1 - max(t, 0.0)), 0.0
        xe = lens(top)
        x = v * xe if kind == "s" else v
        q = min(1.0, abs(x) / xe)
        h = 7.0 + 13.5 * (1 - q * q)
        d = DEEP * (0.5 + 0.5 * h / 20.5) * amp * (0.0 if q > 0.999 else 1.0)
        zt, zb = z0 + lift(x, g), z0 - h + lift(x, g + 1)
        zt -= (zt - zb) * 0.97 * max(0.0, (q - 0.967) / 0.033)  # the end slants down to a point on the lower edge
        z = zt + (zb - zt) * t
        k = pad(x, g)
        return z + (z0 - pz - z) * k, d + (5.0 * pa - d) * k

    return at


def flat(z):
    return lambda j: (z, 0.0)


def rows():
    """[(name, function)] from the top down."""
    r = [("top", flat(TOP - 1.0)), ("t2", flat(764.0)), ("cap", flat(CAP + GAP))]
    marks = [("door0", DOOR + GAP), ("door1", DOOR - GAP), ("split0", SPLIT + GAP), ("split1", SPLIT - GAP), ("low", 80.0), ("foot", FOOT)]
    for n, (a, b) in enumerate(STRIPS):
        marks += [(f"a{n}", a), (f"b{n}", b)]
    marks.append(("rim", CAP - GAP))
    items = [(CAP + 0.005 if name == "rim" else z, name, flat(z)) for name, z in marks]
    for g, z in enumerate(GROOVES):
        items += [(z - 0.01 * i, f"g{g}.{i}", groove_row(g, i)) for i in range(len(SCOOP))]
    return r + [(n, f) for _z, n, f in sorted(items, key=lambda q: -q[0])]


ROWS = rows()
ROW = {n: i for i, (n, _f) in enumerate(ROWS)}
NC = len(COLS)


JOINTS = {"cap": CAP, "rim": CAP, "door0": DOOR, "door1": DOOR}


def point(i, j, t=0.0):
    z, d = ROWS[i][1](j)
    if ROWS[i][0] in JOINTS and COLS[j][0] in "LR" and COLS[j][1] in ("seam", "side"):
        z = JOINTS[ROWS[i][0]]  # these two joints do not run round the outer side of the pillar
    x, y = column(j, z, 0.0 if t else d, t)
    return geo.Vector((x, y, z))


def in_strip(i):
    return any(ROW[f"a{n}"] <= i < ROW[f"b{n}"] for n in range(3))


def sheet(name, mat, own, cap=False, shade=None):
    """One moulding: every cell (row i, column j) for which own(i, j) is true."""
    bm = geo.bmesh.new()
    out, inn = {}, {}

    def vo(i, j):
        if (i, j) not in out:
            out[i, j] = bm.verts.new(point(i, j))
        return out[i, j]

    def vi(i, j):
        if (i, j) not in inn:
            inn[i, j] = bm.verts.new(point(i, j, 2.6))
        return inn[i, j]

    cells = {(i, j) for i in range(len(ROWS) - 1) for j in range(NC - 1) if own(i, j)}
    for i, j in cells:  # outside, seen from the front
        f = bm.faces.new((vo(i + 1, j), vo(i + 1, j + 1), vo(i, j + 1), vo(i, j)))
        if shade and ROWS[i][0].endswith((".1", ".2")) and COLS[j][0] in "sx" and COLS[j + 1][0] in "sx" and not pad(point(i, j).x, int(ROWS[i][0][1:-2])):
            f.material_index = 1  # what lies under the sharp edge is in shadow in every light
    # inside: runs of rows between those where the outline changes
    keys = sorted({i for i, _j in cells} | {i + 1 for i, _j in cells})
    sets = {i: frozenset(j for q, j in cells if q == i) for i in keys}
    start = keys[0]
    for i in keys[1:]:
        if sets.get(i, frozenset()) != sets[start] or i == keys[-1]:
            for j in sets[start]:
                bm.faces.new((vi(start, j), vi(start, j + 1), vi(i, j + 1), vi(i, j)))
            start = i
    for i, j in cells:  # rims
        for (di, dj), (a, b) in (((-1, 0), ((i, j), (i, j + 1))), ((1, 0), ((i + 1, j + 1), (i + 1, j))),
                                 ((0, -1), ((i + 1, j), (i, j))), ((0, 1), ((i, j + 1), (i + 1, j + 1)))):  # fmt: skip
            if (i + di, j + dj) in cells or (cap and i + di < 0):
                continue
            bm.faces.new((vo(*a), vo(*b), vi(*b), vi(*a)))
    if cap:  # the lid of the top moulding, with a small radius at its front edge
        rim = [vo(0, j) for j in range(NC)]
        ring = []
        for j in range(NC):
            x, y = column(j, TOP)
            c = geo.Vector((x * (1 - 1 / 250), y + (0.9 if j not in (0, NC - 1) else 0), TOP))
            ring.append(bm.verts.new(c))
        for j in range(NC - 1):
            bm.faces.new((rim[j], rim[j + 1], ring[j + 1], ring[j]))
        bm.faces.new(ring)
        low = [vi(0, j) for j in range(NC)]
        bm.faces.new(low[::-1])
        bm.faces.new((rim[0], ring[0], ring[-1], rim[-1], low[-1], low[0]))
    bm.normal_update()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    if shade:
        me.materials.append(shade)
    geo.shade(ob, math.radians(48))
    return ob


def strip(m, n):
    """Glossy band, 1.2 mm below the surface; it runs round the step of the middle part."""
    a, b = STRIPS[n]
    js = range(C_BELLY[0], C_BELLY[1] + 1)
    loops = []
    for z in (a + 2, b - 2):
        lp = []
        for j in js:
            x, y = column(j, z)
            edge = COLS[j][0] in "LR"
            lp.append(geo.Vector((x - (math.copysign(1.0, x) if edge else 0), y + 1.2, z)))
        loops.append(lp)
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    for k in range(len(loops[0]) - 1):
        bm.faces.new((vs[1][k], vs[1][k + 1], vs[0][k + 1], vs[0][k]))
    me = geo.bpy.data.meshes.new("strip")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("strip", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["gloss"])
    geo.shade(ob, math.radians(30))
    return ob


def lip(m, z, low=6.0, high=6.0):
    """Flange behind a joint, so that nothing inside shows through it; from `low` below the joint to `high` above it."""
    bm = geo.bmesh.new()
    vs = []
    for h in (z - low, z + high):
        vs.append([bm.verts.new((x, y + 0.5, h)) for x, y in (column(j, z, 0, 2.6) for j in range(1, NC - 1))])
    for a, b, c, d in zip(vs[0], vs[0][1:], vs[1][1:], vs[1]):
        bm.faces.new((a, b, c, d))
    me = geo.bpy.data.meshes.new("lip")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("lip", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["blue"])
    return ob


def on_belly(xc, zc, w, h, off=0.12):
    return lambda a, b: geo.Vector((xc + a * w, belly(xc + a * w, zc + b * h) - off, zc + b * h))


def lock(m, z):
    """Tubular key lock in the right pillar: plated rim, dark round keyway, centre pin."""
    x, y = 234.5, pillar(z)
    s = [(7.6, 0.4), (7.6, -1.0), (6.9, -2.4), (4.7, -2.8), (4.4, -2.6)]
    body = geo.loft("lock", [geo.xz(pt.circle(r, 24, x, z), y + d) for r, d in s], m["chrome"], False, False)
    way = geo.loft("keyway", [geo.xz(pt.circle(r, 24, x, z), y + d) for r, d in ((4.4, -2.6), (4.4, -0.2), (1.0, -0.2))], m["dark"], False, True)
    pin = geo.loft("pin", [geo.xz(pt.circle(r, 16, x, z), y + d) for r, d in ((2.4, -0.2), (2.4, -2.1), (2.0, -2.5))], m["chrome"], False, True)
    return [body, way, pin, geo.box("notch", (1.3, 1.0, 1.5), (x, y - 2.4, z + 4.1), m["dark"], 0)]


def small_door(m, arts):
    a, b = ROW["rim"], ROW["door0"]
    hole = (ROW["g2.0"], ROW["g5.0"])

    def own(i, j):
        if not (a <= i < b and C_DOOR <= j < C_BELLY[1]):
            return False
        return not (hole[0] <= i < hole[1] and C_WIN[0] <= j < C_WIN[1])

    out = [sheet("smalldoor", m["blue"], own, shade=m["shade"])]
    # the pane is a block, level with the bands above and below it; the pads beside it lie deeper, so its dark edge shows
    x0, x1, top, low = WIN[0] - 0.3, WIN[1] + 0.3, GROOVES[2] - 0.1, GROOVES[5] + 0.1
    cx, cz, w, h = (x0 + x1) / 2, (top + low) / 2, x1 - x0, top - low

    def at(p, q, d=1.0):
        return geo.Vector((cx + p * w, belly(cx + p * w, cz + q * h) + d, cz + q * h))

    out.append(geo.wrap_decal("window", at, m["smoke"], arts["smoke"][0], 12, 1))
    n = 12
    for p in (-0.5, 0.5):  # the sides of the block
        ends = [[at(p, -0.5 + i / n, d) for i in range(n + 1)] + [at(p + 0.004, 0.5 - i / n, d) for i in range(n + 1)] for d in (1.0, 6.0)]
        out.append(geo.loft("paneedge", ends, m["edge"], False, False))
    zc = 593.6
    out.append(geo.wrap_decal("d_powered", on_belly(-46.5, zc, 39, 7, 0.2), m["decal"], arts["alphapowered"][0], 6, 1))
    return out


def upper_door(m, arts):
    top = sheet("doorcap", m["blue"], lambda i, j: i < ROW["cap"], True)
    a, b, c = ROW["rim"], ROW["door0"], ROW["door1"]
    left = sheet("doorleft", m["blue"], lambda i, j: a <= i < b and j < C_DOOR - 1, shade=m["shade"])
    # the small door ends at the inner corner of the step; the pillar behind it stays
    post = sheet("doorpost", m["blue"], lambda i, j: a <= i < b and j >= C_BELLY[1] + 1)
    low = sheet("doorlow", m["blue"], lambda i, j: c <= i < ROW["split0"] and not (in_strip(i) and C_BELLY[0] <= j < C_BELLY[1]), shade=m["shade"])
    mark = geo.wrap_decal("d_compaq", on_belly(0.5, 765.2 - 0.9, 64.0, 64.0 * 230 / 1172), m["decal"], arts["compaq"][0], 10, 1)
    return [top, left, post, low, lip(m, CAP), lip(m, DOOR), lip(m, SPLIT, 0.0), strip(m, 0), mark, *lock(m, LOCKS[0])]


def lower_door(m):
    a, b = ROW["split1"], ROW["foot"]
    low = sheet("doorfoot", m["blue"], lambda i, j: a <= i < b and not (in_strip(i) and C_BELLY[0] <= j < C_BELLY[1]), shade=m["shade"])
    return [low, lip(m, SPLIT, 6.0, 0.0), strip(m, 1), strip(m, 2), *lock(m, LOCKS[1])]


def far(mat):
    """The same outline with few columns."""
    out = []
    zs = (TOP, 640.0, 500.0, 330.0, 170.0, FOOT)
    loops = []
    for z in zs:
        w, p = width(z), pillar(z)
        half = [(HALF, 0.0), (HALF - 2, p), (w + 0.8, p), (w, belly(w, z)), *((w * k, belly(w * k, z)) for k in (0.75, 0.5, 0.25))]
        pts = [(-x, y) for x, y in half] + [(0, belly(0, z))] + half[::-1]
        loops.append(geo.xy(pts, z))
    out.append(geo.loft("f", loops[::-1], mat))
    return out


def uv(ob, rect, box):
    """Map the print `rect` over box = (x0, x1, z0, z1) of a flat front face."""
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * (c.x - box[0]) / (box[1] - box[0]), rect[1] + (rect[3] - rect[1]) * (c.z - box[2]) / (box[3] - box[2]))
    return ob
