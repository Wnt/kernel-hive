"""Compaq M-S34, the wheel-less two-button mouse, and its mini-DIN plug.

Frame: front (cord end) at +y, middle of its length at 0, z 0 the desk, mm. Sources: dp2000.sources.md.
Real mouldings: lower shell with a lip, palm cover, left and right button; the joints between them are open gaps over a dark floor.
"""

import bisect
import math

import geo
import ports
from geo import Vector

ML, MW, MH = 114.0, 61.2, 34.5  # SCALED from the plug's 9.5 mm shell, see the source table
HALF = ML / 2
JOINT, SPLIT = 24.4, -1.0  # the straight joint behind the buttons; the split between them, left of the cord
PART = 15.9  # top of the lower shell's lip
LIP = 0.55  # how far in its top edge ends; over it a dark slit of 0.6 mm
RIM = 0.5
GAP = 0.32  # half a joint
MEXIT = (0.0, HALF, 12.9)
BALL_Y = -2.8

# half width of the outline at y, heel to front
SIDE = [(-57, 0), (-56.5, 4.4), (-55.2, 8.4), (-53.2, 12.2), (-50.5, 15.7), (-47, 19), (-42.7, 21.9), (-38.2, 23.9), (-33.7, 25.35), (-29.4, 26.5), (-24.9, 27.4), (-20.5, 28.1), (-16.2, 28.7), (-11.7, 29.25),
        (-7.2, 29.7), (-2.9, 30.1), (1.6, 30.4), (6, 30.6), (10.5, 30.6), (14.8, 30.5), (19.2, 30.3), (23.7, 30), (28, 29.6), (32.5, 29.1), (36.9, 28.5), (41.3, 27.9), (45.7, 27.2), (50.2, 26.5)]  # fmt: skip


def front(x):
    return HALF - 2.85 * (x / 25.5) ** 2


def half_width(y):
    """Between the measured points the square of the width runs straight: a round heel."""
    i = min(max(bisect.bisect_right(SIDE, (y, 99)), 1), len(SIDE) - 1)
    (a, p), (b, q) = SIDE[i - 1], SIDE[i]
    return math.sqrt(max(0.0, p * p + (q * q - p * p) * (y - a) / (b - a)))


def corner(t):
    """Small front corner on the right, from the front edge (0) to the side (1)."""
    a, b, c = (22.3, front(22.3)), (25.9, front(25.9)), (26.5, 50.2)
    return tuple((1 - t) ** 2 * a[j] + 2 * t * (1 - t) * b[j] + t * t * c[j] for j in (0, 1))


def right_edge(y0=-HALF):
    """Outline on the right from y0 up to the middle of the corner."""
    ys = [y0 + (50.2 - y0) * i / 60 for i in range(60)]
    return [(half_width(y), y) for y in ys] + [corner(1 - i / 12) for i in range(7)]


def front_edge(x0=0.0):
    """Outline of the front from x0 to the middle of the right corner."""
    return [(x0 + (22.3 - x0) * i / 16, front(x0 + (22.3 - x0) * i / 16)) for i in range(16)] + [corner(i / 12) for i in range(7)]


def along(line, qs):
    """Points at fractions `qs` of a polyline's length."""
    run = [0.0]
    for a, b in zip(line, line[1:], strict=False):
        run.append(run[-1] + math.dist(a, b))
    out = []
    for q in qs:
        s = q * run[-1]
        i = min(max(bisect.bisect_right(run, s) - 1, 0), len(line) - 2)
        t = (s - run[i]) / (run[i + 1] - run[i])
        out.append(tuple(line[i][j] + (line[i + 1][j] - line[i][j]) * t for j in (0, 1)))
    return out


def plan(n, bend=22.0):
    """Closed outline, counter-clockwise, points closer together where it bends."""
    ys = [-HALF + 107.2 * (1 - math.cos(math.pi * i / 80)) / 2 for i in range(81)]
    half = [(half_width(y), y) for y in ys] + [corner(1 - i / 10) for i in range(1, 11)] + [(22.3 * (1 - i / 20), front(22.3 * (1 - i / 20))) for i in range(1, 21)]
    full = half + [(-x, y) for x, y in reversed(half[1:-1])]
    run, m = [0.0], len(full)
    for i in range(m):
        a, b, c = full[i - 1], full[i], full[(i + 1) % m]
        turn = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        run.append(run[-1] + math.dist(b, c) + bend * abs((turn + math.pi) % (2 * math.pi) - math.pi))
    out = []
    for k in range(n):
        s = run[-1] * k / n
        i = bisect.bisect_right(run, s) - 1
        t, a, b = (s - run[i]) / (run[i + 1] - run[i]), full[i], full[(i + 1) % m]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def inset(pts, d):
    """The outline moved in by d; less at the tight front corners, so that it never folds."""
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % len(pts)]
        ln = math.hypot(bx - ax, by - ay)
        q = d * (0.72 if y > 48 and abs(x) > 21 else 1.0)
        out.append((x - (by - ay) / ln * q, y + (bx - ax) / ln * q))
    return out


KX, KY = 1 - RIM / (MW / 2), 1 - RIM / HALF  # the top mouldings stand just inside the lip
_rim = [(x * KX, y * KY) for x, y in plan(160)]


def from_rim(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(_rim, _rim[1:] + _rim[:1], strict=True):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


def soft(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def hollow(x, y):
    """Long shallow finger hollow of the left button: a round rear end, running out at the front edge."""
    v = y - 29.0
    u = math.hypot((x + 10.3) / 7.9, max(0.0, (8.5 - v) / 8.5))
    if v <= 0 or u >= 1:
        return 0.0
    return 2.7 * (1 - u * u) ** 1.25 * soft((HALF - 1 - y) / 15) * soft(from_rim(x, y) / 9)


def top(x, y):
    """Height of the top surface: a long low back, round flanks 9 mm wide down to the groove."""
    q = min(1.0, from_rim(x, y) / 9)
    u = y / 0.95 + 2
    h = MH - (13 * (u / 74) ** 2 if u > 0 else 11 * (u / 46) ** 2) - 2.3 * (x / 30) ** 2
    lo = PART + 0.6
    return lo + (h - lo) * (1 - (1 - q) ** 3) ** 0.5 - hollow(x, y)


def sheet(name, grid, mat, walls):
    """Smooth skin over a grid of (x, y), with a wall 1.9 mm down along the listed borders."""
    rows, cols = len(grid), len(grid[0])
    vs = [Vector((x, y, top(x, y))) for r in grid for x, y in r]
    fs = [(r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c) for r in range(rows - 1) for c in range(cols - 1)]
    border = {"near": [c for c in range(cols)], "far": [(rows - 1) * cols + c for c in range(cols)], "left": [r * cols for r in range(rows)], "right": [r * cols + cols - 1 for r in range(rows)]}
    for w in walls:
        ids = border[w]
        base = len(vs)
        vs += [vs[i] - Vector((0, 0, 1.9)) for i in ids]
        fs += [(ids[i], ids[i + 1], base + i + 1, base + i) for i in range(len(ids) - 1)]
    return mesh(name, vs, fs, mat)


def mesh(name, vs, fs, mat, up=True):
    import bpy

    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    if (me.polygons[len(fs) // 4].normal.z > 0) != up:
        me.flip_normals()
    geo.shade(ob, math.radians(50))
    return ob


def button(m, side):
    """side 1 is the right button, -1 the left one. Four border curves, blended across."""
    x0 = SPLIT + side * GAP
    y0 = JOINT + GAP
    s = side
    # fractions from the split outwards, and from the joint to the front
    qa = (0, 0.24, 0.46, 0.66, 0.81, 0.9, 0.955, 0.987, 1) if s > 0 else (0, 0.14, 0.23, 0.32, 0.41, 0.5, 0.6, 0.71, 0.82, 0.9, 0.955, 0.987, 1)
    qb = (0, 0.17, 0.33, 0.49, 0.64, 0.77, 0.87, 0.94, 0.982, 1) if s > 0 else (0, 0.12, 0.2, 0.28, 0.37, 0.48, 0.6, 0.72, 0.83, 0.92, 0.978, 1)
    out = along(right_edge(y0 / KY), qb)
    out = [(s * x * KX, y * KY) for x, y in out]
    head = [(x * KX, y * KY) for x, y in along(front_edge(s * x0 / KX), qa)]
    head = [(s * x, y) for x, y in head]
    yf = head[0][1]
    grid = []
    for j, b in enumerate(qb):
        row = []
        for i, a in enumerate(qa):
            left, right = (x0, y0 + (yf - y0) * b), out[j]
            low, high = (x0 + (out[0][0] - x0) * a, y0), head[i]
            c00, c10, c01, c11 = (x0, y0), out[0], head[0], out[-1]
            row.append(tuple((1 - a) * left[k] + a * right[k] + (1 - b) * low[k] + b * high[k] - ((1 - a) * (1 - b) * c00[k] + a * (1 - b) * c10[k] + (1 - a) * b * c01[k] + a * b * c11[k]) for k in (0, 1)))
        grid.append(row)
    return sheet("mbtn", grid, m["mcase"], ("near", "left"))


def palm(m):
    y0 = JOINT - GAP
    qs = (0.25, 0.5, 0.7, 0.84, 0.925, 0.97, 0.99, 1)
    qa = [-q for q in reversed(qs)] + [0, *qs]
    grid = []
    n = 19
    for j in range(n):
        y = (y0 / KY + (HALF + y0 / KY) * -math.sin(math.pi / 2 * min(j / (n - 1), 0.996)))
        grid.append([(q * half_width(y) * KX, y * KY) for q in qa])
    return sheet("mpalm", grid, m["mcase"], ("near",))


def liners(m):
    """Dark floor of the two joints, 1.3 mm down."""
    def strip(pts, across):
        vs, fs = [], []
        for x, y in pts:
            z = top(x, y) - 1.3
            vs += [Vector((x - across[0], y - across[1], z)), Vector((x + across[0], y + across[1], z))]
        fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
        return mesh("mgap", vs, fs, m["dark"])

    w = half_width(JOINT) * KX - 0.05
    a = strip([(w * q, JOINT) for q in (-1, -0.97, -0.92, -0.84, -0.7, -0.5, -0.25, 0, 0.25, 0.5, 0.7, 0.84, 0.92, 0.97, 1)], (0, 0.8))
    ye = front(0) * KY - 0.05
    b = strip([(SPLIT, JOINT + (ye - JOINT) * q) for q in (0, 0.17, 0.33, 0.49, 0.64, 0.77, 0.87, 0.94, 0.982, 1)], (0.8, 0))
    return [a, b]


def lower(m):
    p = plan(50, 60.0)
    prof = [(4.5, 0.75), (3.5, 1.5), (2.1, 2.8), (1.0, 3.6), (0.25, 5.0), (0.0, 7.0), (0.2, PART), (LIP, PART)]
    ob = geo.loft("mlow", [[Vector((x, y, z)) for x, y in inset(p, d)] for d, z in prof], m["mcase"], True, False)
    geo.shade(ob, math.radians(34))
    floor = geo.loft("mgroove", [[Vector((x, y, z)) for x, y in inset(p, d)] for d, z in ((LIP, PART), (1.5, PART), (1.7, PART + 0.95))], m["dark"], False, False)
    # the cord comes through a small block let into the front wall
    x, y, z = MEXIT
    seams = [geo.box("mseam", (0.28, 0.3, 5.6), (x + s * 2.9, y - 0.12, PART - 5.7), m["seam"], 0) for s in (-1, 1)]
    return [ob, floor, *seams]


def shaped(name, m, rect, size, pts, at):
    """Flat print of any outline on the underside; pts in the print's own millimetres from its middle, seen from below with the cord end up."""
    ob = geo.face(name, [(at[0] - x, at[1] + y, at[2]) for x, y in pts], (0, 0, -1), m["plate"])
    lay = (ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")).data
    u0, v0, u1, v1 = rect
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = (at[0] - c.x) / size[0] + 0.5, (c.y - at[1]) / size[1] + 0.5
        lay[lp.index].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
    return ob


LABEL = (42.4, 27.4)  # its lower edge cut out round the ball ring, 21.6 mm from the ball's middle
LABEL_Y = 24.1
LINES = (46.0, 104.0)  # sheet with the moulded lines of the underside


def label_outline(grow=0.0, seg=10):
    w, h = LABEL[0] / 2 + grow, LABEL[1] / 2 + grow
    r, cy = 21.6 - grow, BALL_Y - LABEL_Y
    a = math.acos(min(1.0, (-h - cy) / r))
    arc = [(r * math.sin(a - 2 * a * i / seg), cy + r * math.cos(a - 2 * a * i / seg)) for i in range(seg + 1)]
    pts = [(x, y) for x, y in geo.rrect(2 * w, 2 * h, 1.6 + grow, 3)]
    low = [p for p in pts if p[1] < 0]
    right = sorted([p for p in low if p[0] > 0], key=lambda p: p[1])
    left = sorted([p for p in low if p[0] < 0], key=lambda p: -p[1])
    up = sorted([p for p in pts if p[1] > 0], key=lambda p: math.atan2(p[1], p[0]))
    return right + up + left + arc[::-1]


def pad_u(r0, r1, seg=12):
    """U-shaped glide pad round its own centre, round ends."""
    mid, h = (r0 + r1) / 2, (r1 - r0) / 2
    a0 = math.radians(9)
    out = [(r1 * math.cos(a), -r1 * math.sin(a)) for a in (a0 + (math.pi - 2 * a0) * i / seg for i in range(seg + 1))]
    c = (-mid * math.cos(a0), -mid * math.sin(a0))
    out += [(c[0] - h * math.cos(math.pi * i / 5), c[1] + h * math.sin(math.pi * i / 5)) for i in range(1, 5)]
    out += [(-r0 * math.cos(a), -r0 * math.sin(a)) for a in (a0 + (math.pi - 2 * a0) * i / seg for i in range(seg + 1))]
    c = (mid * math.cos(a0), -mid * math.sin(a0))
    out += [(c[0] - h * math.cos(math.pi * i / 5), c[1] + h * math.sin(math.pi * i / 5)) for i in range(1, 5)]
    return out


SCREWS = (12.7, -29.4)
PAD_F = (44.4, 34.6, 5.0)  # y, length, width
PAD_R = (-34.9, 10.2, 14.9)  # y of its centre, inner and outer radius


def underside(m, arts):
    out = [geo.decal("mlines", LINES[1], LINES[0], (0, 0, 0.66), (0, -1, 0), (-1, 0, 0),  # drawn lying on its side
                     m["decal"], arts["mouselines"][0])]
    out.append(shaped("mlabel", m, arts["mouselabel"][0], LABEL, label_outline(), (0, LABEL_Y, 0.6)))
    out.append(geo.cylinder("mhole", 7.1, 0.55, 0.7, "z", m["void"], (0, BALL_Y), 24))
    rings = [[Vector((r * math.cos(2 * math.pi * i / 20), BALL_Y + r * math.sin(2 * math.pi * i / 20), z)) for i in range(20)] for r, z in ((2.2, 0.06), (4.6, 0.25), (6.5, 0.56))]
    ball = geo.loft("mball", rings, m["ball"], True, False)
    geo.shade(ball, math.radians(60))
    out.append(ball)
    y, ln, w = PAD_F
    out.append(geo.prism("mpad", geo.rrect(ln, w, w * 0.495, 4, 0, y), "z", 0.05, 0.75, m["pad"]))
    y, r0, r1 = PAD_R
    out.append(geo.prism("mpad", [(a, y + b) for a, b in pad_u(r0, r1)], "z", 0.05, 0.75, m["pad"]))
    for s in (-1, 1):
        at = (s * SCREWS[0], SCREWS[1])
        out.append(geo.cylinder("mwell", 3.1, 0.6, 0.7, "z", m["void"], at, 16))
        out.append(geo.cylinder("mscrew", 2.65, 0.45, 0.65, "z", m["steel2"], at, 16))
        out.append(geo.decal("mcross", 3.0, 3.0, (*at, 0.4), (-1, 0.25 * s, 0), (0.25 * s, 1, 0), m["decal"], arts["cross"][0]))
    return out


def mouse(m, arts):
    rect, aspect = arts["compaqmouse"]
    w = 18.8

    def at(a, b):
        x, y = 14.8 + w * a, 18.9 + w / aspect * b
        return Vector((x, y, top(x, y) + 0.12))

    logo = geo.wrap_decal("compaqm", at, m["decal"], rect, 12, 2)
    return [*lower(m), button(m, 1), button(m, -1), palm(m), *liners(m), logo, *underside(m, arts)]


def far_covers(m):
    """For the far bake only: the slit under the top mouldings, thinner than a pixel there, is closed. The wider lines
    laid on the two joints come out only as faint traces in the bake."""
    p = plan(50, 60.0)
    ring = geo.loft("mclose", [[Vector((x, y, z)) for x, y in inset(p, d)] for d, z in ((0.1, 14.6), (0.12, PART + 0.4), (0.5, PART + 1.2))], m["mcase"], False, False)
    w = half_width(JOINT) * KX - 0.4
    lines = [[(w * q / 12, JOINT) for q in range(-12, 13)], [(SPLIT, JOINT + (front(0) * KY - 0.4 - JOINT) * q / 12) for q in range(13)]]
    out = [ring]
    for pts, (dx, dy) in zip(lines, ((0, 0.7), (0.7, 0)), strict=True):
        vs = []
        for x, y in pts:
            z = max(top(x - dx, y - dy), top(x + dx, y + dy), top(x, y)) + 0.05
            vs += [Vector((x - dx, y - dy, z)), Vector((x + dx, y + dy, z))]
        out.append(mesh("mline", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], m["seam"]))
    return out


def mouse_far(mat):
    p = plan(16, 30)
    loops = [[Vector((x * s, y * s, z)) for x, y in p] for z, s in ((1.0, 0.92), (15.8, 1.0))]
    loops += [[Vector((x * s, y * s, top(x * s, y * s))) for x, y in p] for s in (0.9, 0.55)]
    return [geo.loft("f", loops, mat)]


PLUG = 42.0  # from the port to where the cord leaves


def plug(m, x, z, y):
    """The mouse's own plug, three steps: round collar, thick body with flat sides, round relief."""
    c, b, r = 12.0, 14.8, 10.7
    st = [(c - 0.8, c - 0.8, 6, y), (c, c, 6, y + 0.4), (c, c, 6, y + 10), (b - 0.8, b - 0.8, 4, y + 10.1), (b, b, 4.2, y + 10.7), (b, b, 4.2, y + 30.4), (b - 0.9, b - 0.9, 4, y + 31),
          (r, r, 5.3, y + 31.1), (r, r, 5.3, y + PLUG - 0.5), (r - 1, r - 1, 4.8, y + PLUG)]  # fmt: skip
    tip = ports.turned("mdtip", [(ports.circle(4.75, 14), y - 1.0), (ports.circle(4.75, 14), y + 0.4)], m["steel"], x, z)
    body = geo.loft("mousepl", [geo.xz(geo.rrect(w, h, min(q, w * 0.499), 4, x, z), d) for w, h, q, d in st], m["green"], True, True)
    geo.shade(body, math.radians(38))
    return [body, tip]

