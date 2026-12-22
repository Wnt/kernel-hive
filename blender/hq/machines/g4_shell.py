"""Outer shell of the graphite Power Mac G4: surfaces, clear handles, silver side panels and the blue ends.

Own frame: middle of the case at x = y = 0, desk z = 0, front -Y, mm. Everything is mirror-symmetric about y = 0 and
z = 216, so one set of curves gives all four sides. MEASURED: 226 x 467 x 432 mm over the handles (Apple). SCALED: the
curves, from the square-on side photo of the 2001 model, which has the same shell; joints of the handles at z 350 and 82.
"""

import math

import geo
import pipeline as pl
import ports

from machines import apple_pro_input as pro

MID = 216.0
FRONT, TOP = 197.0, 188.0  # half depth and half height of the side panels at the handle joints
JZ, JY = 134.0, 152.0  # where the handles meet them: (197, 134) and (152, 188)
SAGF, SAGT = 6.0, 8.5
ROUND, RISE = 2.7, 80.5  # superellipse of the ends seen from the front, SCALED from two square-on frames
_X = [(0, 113.0), (50, 112.3), (100, 108.6), (134, 103.4), (160, 99.0), (176, 96.2), (188, 94.0), (200, 91.0)]


def _curve(tab, a):
    """Catmull-Rom through a table."""
    a = min(max(a, tab[0][0]), tab[-1][0])
    i = min(len(tab) - 2, max(j for j in range(len(tab)) if tab[j][0] <= a))
    (x0, y0), (x1, y1) = tab[i], tab[i + 1]
    m0 = (y1 - tab[i - 1][1]) / (x1 - tab[i - 1][0]) if i else 0.0
    m1 = (tab[i + 2][1] - y0) / (tab[i + 2][0] - x0) if i + 2 < len(tab) else (y1 - y0) / (x1 - x0)
    h = x1 - x0
    t = (a - x0) / h
    return (2 * t**3 - 3 * t**2 + 1) * y0 + (t**3 - 2 * t**2 + t) * h * m0 + (3 * t**2 - 2 * t**3) * y1 + (t**3 - t**2) * h * m1


def side_x(dz, y=0.0):
    """Half width of the case dz above or below its middle; the sides also draw in towards front and rear.
    Past the handle joints they follow the rounded end that the handles carry on, one outline from side to side."""
    a = abs(dz)
    if a <= JZ:
        return _curve(_X, a) - _tuck(y)
    return _lean(a) * (1 - min(1.0, (a - JZ) / RISE) ** ROUND) ** (1 / ROUND) - _tuck(y, a)


def _tuck(y, a=0.0):
    q = min(1.0, abs(y) / FRONT)
    q += (1 - q) * q**1.5 * min(1.0, max(0.0, a - JZ) / 40)  # keeps the rim one even curve past the joints
    return 9.5 * q**2.5


def _lean(a):
    return 103.4 - 0.14 * (a - JZ)


def edge_y(dz):
    """Half depth of the panel's front and rear edges: hollow between the handles."""
    return FRONT - SAGF * (1 - min(1.0, abs(dz) / JZ) ** 4)


def edge_z(y):
    return TOP - SAGT * (1 - min(1.0, abs(y) / JY) ** 6)


def cut_point(t):
    """Hollow curve on which a handle stands on the panel: t = 0 front joint, 1 top joint."""
    b = 4.6 * 4 * t * (1 - t)
    return FRONT + (JY - FRONT) * t - b, JZ + (TOP - JZ) * t - b


CORNER = 73.0  # half width of a blue end at its ridge
_F = [(0, 7.0), (28, 8.0), (48, 10.4), (62, 13.2), (73, 16.0), (90, 18.0)]


def _ridge(x):
    """Edge between a blue end and the blue top: distance from the middle in y and z."""
    f = _curve(_F, abs(x))
    return 174.5 + f, 161.0 + f


def face(kind, x, a):
    """Height of a blue surface over the middle: kind 'end' (a = dz, gives |y|) or 'lid' (a = y, gives |dz|)."""
    ry, rz = _ridge(x)
    if kind == "end":
        edge, start, stop, goal = edge_y(a) - 1.2, 110.0, rz, ry
    else:
        edge, start, stop, goal = edge_z(a) - 1.2, 118.0, ry, rz
    q = max(0.0, (abs(a) - start) / (stop - start))
    b = min(1.0, q) ** 1.9
    return edge * (1 - b) + goal * b


def _half(kind, a):
    if kind == "end":
        w, x = (abs(a) - JZ) / 34.0, side_x(min(abs(a), JZ), edge_y(a)) - 3.4
    else:
        w, x = (abs(a) - JY) / 29.5, side_x(edge_z(min(abs(a), JY)), min(abs(a), JY)) - 3.4
    return x + (CORNER - x) * min(1.0, max(0.0, w)) ** 1.9  # an arch under the handle


def _blue_point(kind, c, r, d=0.0):
    """Point of a blue moulding: c across, r along, both -1..1; gives x, distance along, height over the middle."""
    x = c * _half(kind, r * (170.0 if kind == "end" else 183.0))
    ry, rz = _ridge(x)
    a = r * (rz if kind == "end" else ry)
    x = c * _half(kind, a)
    h = face(kind, x, a)
    if abs(r) == 1:  # rounded ridge
        h, a = h - 1.5, a - math.copysign(1.5, a)
    return x * (1 - d / 110), a * (1 - d / 180), h - d


def cheek(sx, sy, sz, mat):
    """Blue flank in the corner under a handle, between the end and the top moulding."""
    rows = []
    for r in (0.74, 0.8, 0.86, 0.92, 0.975, 1):
        x, a, h = _blue_point("end", 1, r)
        p = geo.Vector((sx * x, sy * h, MID + sz * a))
        x, a, h = _blue_point("lid", 1, r)
        rows.append([p, geo.Vector((sx * x, sy * a, MID + sz * h))])
    bm = geo.bmesh.new()
    v = [[bm.verts.new(q) for q in r] for r in rows]
    for a, b in zip(v, v[1:], strict=False):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    ob = geo._link("cheek", bm, mat)
    if sum(p.normal.x * p.area for p in ob.data.polygons) * sx < 0:
        ob.data.flip_normals()
    return ob


def solid(name, outer, inner, mat):
    """Closed shell from two grids of points of equal size."""
    bm = geo.bmesh.new()
    a, b = ([[bm.verts.new(p) for p in r] for r in g] for g in (outer, inner))
    n, k = len(a) - 1, len(a[0]) - 1
    for g, f in ((a, 1), (b, -1)):
        for i in range(n):
            for j in range(k):
                bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])[::f])
    rim = [(0, j) for j in range(k)] + [(i, k) for i in range(n)] + [(n, j) for j in range(k, 0, -1)] + [(i, 0) for i in range(n, 0, -1)]
    for p, q in zip(rim, rim[1:] + rim[:1], strict=True):
        bm.faces.new((a[p[0]][p[1]], a[q[0]][q[1]], b[q[0]][q[1]], b[p[0]][p[1]]))
    return geo._link(name, bm, mat)


def gut(ob, inside):
    """Drop the faces whose corners all pass the test: the hidden inner sheet behind the steelwork."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(inside(v.co) for v in f.verts)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def curtain(sx, sy, sz, mat):
    """Blue wall behind the rim along the cut for a handle: closes the view into the case past the clear foot."""
    rows = []
    for i in range(7):
        y, z = cut_point(i / 6)
        x = side_x(z, y)
        rows.append([geo.Vector((sx * (x - d), sy * (y - 1.2 - 3 * (1 - i / 6)), MID + sz * (z - 1.2 - 3 * i / 6))) for d in (0.8, 17)])
    bm = geo.bmesh.new()
    v = [[bm.verts.new(q) for q in r] for r in rows]
    for a, b in zip(v, v[1:], strict=False):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    ob = geo._link("curtain", bm, mat)
    if sum((p.normal.y * sy + p.normal.z * sz) * p.area for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


ENDROWS = [-1, -0.975, -0.92, -0.86, -0.8, -0.71, -0.58, -0.32, 0, 0.32, 0.58, 0.71, 0.8, 0.86, 0.92, 0.975, 1]


def blue(name, kind, sign, mat, lo=-1.0, hi=1.0, wall=2.5):
    """One blue moulding: the front or rear ('end') or the top or bottom ('lid'), rows from lo to hi of its length."""
    rows = [r for r in ENDROWS if lo <= r <= hi]
    cols = [-1, -0.86, -0.7, -0.52, -0.26, 0, 0.26, 0.52, 0.7, 0.86, 1]
    grids = ([], [])
    for r in rows:
        lines = ([], [])
        for c in cols:
            for g, d in zip(lines, (0.0, wall), strict=True):
                xx, aa, hh = _blue_point(kind, c, r, d)
                g.append((xx, sign * hh, MID + aa) if kind == "end" else (xx, aa, MID + sign * hh))
        for g, row in zip(grids, lines, strict=True):
            g.append(row)
    ob = solid(name, *grids, mat)
    geo.shade(ob, math.radians(32))
    return ob


# --- silver side panels ----------------------------------------------------------


def _half_y(dz):
    dz = abs(dz)
    if dz <= JZ:
        return edge_y(dz)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if cut_point(t)[1] < dz else (lo, t)
    return cut_point(lo)[0]


# rows even along the straight edge, one on the joint itself, then even along the hollow cut
ROWS = [0, 0.2, 0.4, 0.56, 0.66, *(cut_point(t)[1] / TOP for t in (0, 0.1, 0.22, 0.36, 0.5, 0.64, 0.78, 0.9, 1))]
COLS = [0, 0.3, 0.55, 0.74, 0.88, 1.0]
VS = sorted({-v for v in ROWS} | set(ROWS))
CS = sorted({-c for c in COLS} | set(COLS))


def _panel_point(s, v, c, shrink=0.0, sink=0.0):
    y = c * (_half_y(v * TOP) - shrink)
    z = v * (edge_z(y) - shrink)
    return geo.Vector((s * (side_x(z, y) - sink), y, MID + z))


def border(s, shrink=0.0, sink=0.0):
    """Outline of a side panel as a loop."""
    out = [_panel_point(s, -1, c, shrink, sink) for c in CS[:-1]]
    out += [_panel_point(s, v, 1, shrink, sink) for v in VS[:-1]]
    out += [_panel_point(s, 1, c, shrink, sink) for c in CS[:0:-1]]
    return out + [_panel_point(s, v, -1, shrink, sink) for v in VS[:0:-1]]


def on_side(s, y, z, d=0.0):
    """Point on the outside of a side panel, raised by d."""
    return geo.Vector((s * (side_x(z - MID, y) + d), y, z))


def side_panel(m, arts, s, latch):
    """Painted panel in its clear rim, four sunk screws, the blue apple, and on the door the latch window."""
    g = [[[_panel_point(s, v, c, 3.4 + e, e) for c in CS] for v in VS] for e in (0.0, 2.2)]
    skin = solid("side_skin", *g, m["silver"])
    geo.shade(skin, math.radians(30))
    prof = [(0.0, 3.0), (0.0, 0.0), (0.7, -0.5), (3.0, -0.4), (3.8, 0.6)]
    rim = geo.loft("side_rim", [border(s, a, b) for a, b in prof], m["rim"], False, False)
    geo.shade(rim, math.radians(38))
    parts = [skin, rim]
    holes = []
    for sy in (-1, 1):
        for sz in (-1, 1):
            y, z = sy * 143, MID + sz * 131
            holes.append(geo.cylinder("s", 9.0, *sorted((s * 80, s * 130)), "x", None, (y, z), 16))
            parts += _sunk_screw(m, s, y, z)
    geo.cut(skin, holes)
    n = 104 / 0.98

    def at(u, v):
        return on_side(s, s * n * 1.1 * u, 216 + n * 1.1 * v, 0.4)

    parts.append(geo.wrap_decal("d_apple", at, m["decal"], arts["apple_side"][0], 4, 8))
    if latch:
        parts += _latch(m, skin, s)
    gut(skin, lambda p: -166 < p.y < 146 and 100 < p.z < 336 and side_x(p.z - MID, p.y) - abs(p.x) > 1.6)  # a steel wall hides it
    return parts


def _sunk_screw(m, s, y, z):
    x = side_x(z - MID, y)

    def lp(r, d, n=12):
        return [(s * (x + d), y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

    cup = geo.loft("s_cup", [lp(9.6, -0.5), lp(8.8, 0.15), lp(8.0, -0.3), lp(7.6, -3.4)], m["boss"], False, True)
    head = geo.loft("s_head", [lp(5.2, -3.4), lp(5.2, -1.4), lp(4.7, -0.9)], m["steel"], False, True)
    hexa = geo.face("s_hex", lp(1.8, -0.84, 6), (s, 0, 0), m["black"])
    return [cup, head, hexa]


def _window(z, w=28.7, z0=301.0, z1=389.0, r=6.0):
    """Half width at height z of the latch window: round at the foot, small corners at the top."""
    if z < z0 + w:
        return math.sqrt(max(0.0, w * w - (z0 + w - z) ** 2))
    if z > z1 - r:
        return w - r + math.sqrt(max(0.0, r * r - (z - z1 + r) ** 2))
    return w


def _latch(m, skin, s):
    zs = [301, 301.7, 303.6, 307, 312, 320, 330, 340, 350, 360, 372, 383, 386, 388, 389]
    loop = [(_window(z), z) for z in zs[1:]]
    pts = [(0, 301.0), *loop, *[(-y, z) for y, z in reversed(loop)]]
    geo.cut(skin, [geo.prism("s", pts, "x", *sorted((s * 70, s * 130)), None)])

    def lp(k, d):
        return [on_side(s, y * k, 345 + (z - 345) * (1 - (1 - k) * 0.65), d) for y, z in pts]

    lip = geo.loft("l_lip", [lp(1.02, -0.5), lp(1.02, 0.5), lp(0.95, 0.5), lp(0.9, -1.0), lp(0.88, -4)], m["rim"], False, False)
    geo.shade(lip, math.radians(36))
    out = [lip]
    g = [[[on_side(s, t * (_window(z) + 0.2), z, d) for t in (-1, -0.6, 0, 0.6, 1)] for z in zs[1:-1]] for d in (-2.2, -4.2)]
    out.append(solid("l_plate", *g, m["latch"]))

    def disc(r, d, z=330.0, n=30):
        x = side_x(z - MID) + d
        return [(s * x, r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

    out.append(geo.loft("l_seat", [disc(25, -2.4), disc(24.4, 0.4), disc(21.8, 0.4)], m["rim"], False, False))
    out.append(geo.loft("l_ring", [disc(21.4, -2), disc(21.4, 1.0), disc(20, 2.2), disc(17, 2.4), disc(14.4, 1.2), disc(12.8, -0.6)], m["ring"], False, False))
    out.append(geo.loft("l_dish", [disc(14.2, -0.8), disc(12.5, -0.2), disc(8, 0.7), disc(3, 1.0)], m["silver"], False, True))
    for sy in (-1, 1):  # slots beside the pull bar, bar, pill
        out.append(geo.box("l_slot", (1, 3.4, 17), (s * (side_x(152) - 1.7), sy * 22.7, 359), m["black"], 0.3, 1))
    out.append(geo.cylinder("l_bar", 2.6, -26, 26, "y", m["rim"], (s * (side_x(164) - 1.8), 380), 12, 0.5))
    a = [on_side(s, y, 364 + z, -1.0) for y, z in geo.rrect(28, 7, 3.4, 4)]
    b = [p + geo.Vector((-s * 2, 0, 0)) for p in a]
    c = [on_side(s, y, 364 + z, -1.0) for y, z in geo.rrect(25, 4.4, 2.1, 4)]
    out.append(geo.loft("l_pill", [b, a, c, [p + geo.Vector((-s, 0, 0)) for p in c]], m["rim"], False, False))
    return out


# --- clear handles ------------------------------------------------------------


def _arch(t, th):
    """Outside of a handle in the quarter y < 0, dz > 0: t across the bar, th 0..pi from joint to joint. Every line of
    it runs on the same rounded end as the side panels, so the outline from the front has no step."""
    y, z = cut_point(t)
    b = 2.4 * 4 * t * (1 - t)
    y1, z1 = 232.0 - 32 * t + b, 183.0 + 31.5 * t + b
    rise, k = z1 - JZ, 2 / ROUND
    s0 = max(0.0, (z - JZ) / rise)
    a0 = math.asin(s0 ** (1 / k))
    a = a0 + (math.pi - 2 * a0) * th / math.pi
    s = max(0.0, math.sin(a)) ** k
    zz, yy = JZ + rise * s, y + (y1 - y) * (s - s0) / (1 - s0)
    fit = side_x(z, y) / ((_lean(z) - _tuck(y, z)) * math.cos(a0) ** k)
    x = math.copysign(abs(math.cos(a)) ** k, math.cos(a)) * (_lean(zz) - _tuck(yy, zz)) * fit
    return geo.Vector((x, -yy, zz))


def handle(m, sy, sz):
    """One clear handle: smooth outside, six grooves inside, and in each foot a pocket with its screw."""
    nth = 18
    ths = [math.pi * i / nth for i in range(nth + 1)]

    def normal(t, th):
        d = 1e-3
        a = _arch(min(1, t + d), th) - _arch(max(0, t - d), th)
        b = _arch(t, min(math.pi, th + d)) - _arch(t, max(0, th - d))
        v = a.cross(b).normalized()
        mid = geo.Vector((0, -174, 160))
        return v if v.dot(_arch(t, th) - mid) > 0 else -v

    def ribs(t, th):
        s = math.sin(th)
        f = max(0.0, min(1.0, (s - 0.8) / 0.06))
        g = max(0.0, min(1.0, (0.84 - s) / 0.3))
        return 4.2 + 1.7 * f * math.cos(2 * math.pi * 6 * t) + 8.5 * g * g * (3 - 2 * g)  # the feet are thick blocks

    fine, coarse, wide = 18, 6, 3  # steps across: under the grooves, in the feet, outside
    lo, hi = 5, nth - 5
    bm = geo.bmesh.new()
    new = bm.verts.new
    a = [[new(_arch(i / wide, th)) for th in ths] for i in range(wide + 1)]
    b = []
    for j, th in enumerate(ths):
        k = fine if lo <= j <= hi else coarse
        b.append([new(_arch(i / k, th) - normal(i / k, th) * ribs(i / k, th)) for i in range(k + 1)])
    dens = []

    def add(vs, k):
        bm.faces.new(vs)
        dens.append(k)

    for i in range(wide):
        for j in range(nth):
            add((a[i][j], a[i][j + 1], a[i + 1][j + 1], a[i + 1][j]), 0.2 if lo <= j < hi else 0.27)
    for j in range(nth):
        p, q = b[j], b[j + 1]
        n = min(len(p), len(q)) - 1
        kp, kq = (len(p) - 1) // n, (len(q) - 1) // n
        for i in range(n):
            groove = lo + 1 <= j < hi - 1  # the six grooves read as long capsules
            add([*p[i * kp : (i + 1) * kp + 1], *reversed(q[i * kq : (i + 1) * kq + 1])], (0.42 if i % 3 == 0 else 0.08) if groove else 0.24)
        for r, t in ((a[0], 0), (a[-1], -1)):
            add((r[j], r[j + 1], q[t], p[t]), 0.74)
    for j in (0, nth):
        for i in range(wide):
            add([a[i][j], a[i + 1][j], *reversed(b[j][2 * i : 2 * i + 3])], 0.62)
    bm.faces.index_update()
    lay = bm.loops.layers.uv.new("art")
    for f, k in zip(bm.faces, dens, strict=True):
        for lp in f.loops:
            lp[lay].uv = (k, 0.5)
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bar = geo._link("handle", bm, m["hclear"])
    geo.shade(bar, math.radians(50))
    parts = [bar, *_foot(m, -1, normal), *_foot(m, 1, normal)]
    from mathutils import Matrix

    flip = Matrix(((1, 0, 0, 0), (0, -sy, 0, 0), (0, 0, sz, MID), (0, 0, 0, 1)))
    for p in parts:
        p.data.transform(flip)
        if sy * sz > 0:
            p.data.flip_normals()
    return parts


def _foot(m, s, normal):
    """What shows in the clear corner: boss with its screw, and the cup moulded into it on the grip's side."""

    def pt(t, th, d):
        p = _arch(t, th) - normal(t, th) * d
        return geo.Vector((s * p.x, p.y, p.z))

    c = _arch(0.5, 0.2)

    def lp(r, d, n=14):
        return [(s * (c.x - d), c.y + r * math.cos(2 * math.pi * i / n), c.z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

    out = [geo.loft("f_boss", [lp(8.0, 13), lp(7.0, 4.4), lp(5.9, 4.0), lp(5.7, 5.6)], m["boss"], False, False)]
    out.append(geo.loft("f_screw", [lp(5.4, 6.6), lp(5.4, 4.7), lp(4.8, 4.3)], m["silver"], False, True))
    out.append(geo.face("f_hex", lp(1.9, 4.24, 6), (s, 0, 0), m["black"]))

    def on(rad, a, d):  # polar round the boss: about 70 mm to the unit both ways
        return pt(0.5 + rad * math.sin(a), 0.22 + rad * math.cos(a), d)

    def crescent(q, d, half=0.74):
        """Kidney bent round the boss, its outline drawn in by q."""
        w = 0.12 - q
        loop = [on(0.42 + w, half * (i / 3 - 1), d) for i in range(7)]
        caps = []
        for e in (1, -1):
            for g in (-0.8, 0.0, 0.8) if e < 0 else (0.8, 0.0, -0.8):
                caps.append(on(0.42 + w * math.sin(g), e * (half + w * math.cos(g) / 0.42), d))
        return [*loop, *caps[:3], *[on(0.42 - w, half * (1 - i / 2), d) for i in range(5)], *caps[3:]]

    scoop = geo.loft("f_scoop", [crescent(-0.012, 0.0), crescent(0.004, 0.5), crescent(0.03, 6.5), crescent(0.055, 8.0)], m["hclear"], False, True)
    geo.shade(scoop, math.radians(50))
    lay = pl.layer(scoop.data, "art").data
    for p in scoop.data.polygons:
        k = (0.8, 0.52, 0.66)[p.index // 18] if p.index < 54 else 0.3
        for li in p.loop_indices:
            lay[li].uv = (k, 0.5)
    out.append(scoop)
    # the step where the block ends and the grip begins
    step = geo.wrap_decal("f_step", lambda u, v: on(0.655 + 0.028 * v, 1.36 * u, 0.4 + 1.2 * v), m["hclear"], (0.6, 0.5, 0.6, 0.5), 9, 1)
    out.append(step)
    return out
