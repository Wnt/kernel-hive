"""Small parts that the CBM 8032 and its CBM 8050 drive share: screws, hinge, inlet, fuse holder, rocker, stud, labels.
All of them face the rear (+y); x is to the right seen from the front. `m` needs steel, black, paint, pan and the swatch
colours of cbm8032_art.SWATCH."""

import math

import commodore
import geo

try:
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = Matrix = Vector = None


def ring(n, a0=0.0):
    return [a0 + 2 * math.pi * i / n for i in range(n)]


def round_poly(pts, r, seg=4):
    """2D polygon with rounded corners; r is one radius or one for each corner."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    out = []
    for i, p in enumerate(pts):
        p, a, b = Vector(p), Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)])
        u, v = (a - p).normalized(), (b - p).normalized()
        half = u.angle(v) / 2
        rad = max(rs[i], 0.01)
        d = min(rad / math.tan(half), 0.49 * min((a - p).length, (b - p).length))
        rad = d * math.tan(half)
        c = p + (u + v).normalized() * (rad / math.sin(half))
        s, e = p + u * d - c, p + v * d - c
        sweep = s.angle_signed(e)
        for k in range(seg + 1):
            q = s.copy()
            q.rotate(Matrix.Rotation(-sweep * k / seg, 2))
            out.append(tuple(c + q))
    return out


def inset_poly(pts, d):
    """Every side of a polygon moved inwards by d (or by d[i] for side i to i+1)."""
    n = len(pts)
    ds = d if isinstance(d, (list, tuple)) else [d] * n
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sg = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        t = (b - a).normalized()
        lines.append((a + Vector((-t.y, t.x)) * sg * ds[i], t))
    out = []
    for i in range(n):
        (p, t), (q, s) = lines[i - 1], lines[i]
        k = ((q.x - p.x) * s.y - (q.y - p.y) * s.x) / (t.x * s.y - t.y * s.x)
        out.append(tuple(p + t * k))
    return out


def lathe(name, rings, x, z, mat, n=24, cap0=True):
    """Rings of (radius, y) round an axis pointing to the rear."""
    return geo.loft(name, [[Vector((x + r * math.cos(a), y, z + r * math.sin(a))) for a in ring(n)] for r, y in rings], mat, cap0)  # fmt: skip


def slot(w, h, cx, cz, seg=1):
    """Outline of a vent slot with round ends."""
    return geo.rrect(w, h, w * 0.49, seg, cx, cz)


def pit(w, h, cx, cz, deep=4.0):
    """Cutter for a blind vent slot in the plane y = 0: narrows to a point `deep` behind the face, so it costs only four faces."""
    k = (deep + 1.0) / deep

    def lp(s, y):
        return [Vector((cx + a * w / 2 * s, y, cz + b * h / 2 * s)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    ob = geo.loft("s", [lp(k, 1.0), lp(1e-4, -deep)], None)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def screw(m, x, y, z, r=4.0, turn=20, mat=None, n=12):
    """Cross-head pan screw with a real recess."""
    ob = lathe("screw", [(r, y - 0.2), (r, y + 0.7), (r * 0.84, y + 1.6), (r * 0.5, y + 2.1)], x, z, mat or m["steel"], n)
    w, ln = 0.42, r * 0.54
    pts = [(ln, -w), (ln, w), (w, w), (w, ln), (-w, ln), (-w, w), (-ln, w), (-ln, -w), (-w, -w), (-w, -ln), (w, -ln), (w, -w)]
    t = math.radians(turn)
    pts = [(x + a * math.cos(t) - b * math.sin(t), z + a * math.sin(t) + b * math.cos(t)) for a, b in pts]
    geo.cut(ob, [geo.prism("c", pts, "y", y + 0.8, y + 4, None)], m["void"])
    return ob


def rivet(m, x, y, z):
    """Hollow rivet beside a mains inlet."""
    ob = lathe("rivet", [(3.0, y - 0.2), (3.0, y + 0.5), (2.2, y + 1.0), (1.3, y + 0.8), (1.2, y - 0.1)], x, z, m["steel"], 12)
    ob.data.materials.append(m["void"])
    ob.data.polygons[-1].material_index = 1
    return ob


def hinge(m, n, y, z, r=3.0, p=12.7):
    """Piano hinge: knuckles in turn on the pan and on the cover, both leaves inside."""
    pan, cov = [], []
    for i in range(n):
        x = (i - n / 2) * p
        (cov if i % 2 else pan).append(geo.cylinder("knuckle", r, x + 0.2, x + p - 0.2, "x", m["pan"], (y, z), 10))
    return pan, cov


def stud(m, x, y, z):
    """Ground screw: toothed washer, nut and the end of the thread."""
    teeth = [(5.6 if i % 2 else 4.7, a) for i, a in enumerate(ring(24))]
    o = [geo.prism("washer", [(x + r * math.cos(a), z + r * math.sin(a)) for r, a in teeth], "y", y - 0.1, y + 0.9, m["steel"])]
    o.append(geo.prism("nut", [(x + 4.6 * math.cos(a), z + 4.6 * math.sin(a)) for a in ring(6, 0.3)], "y", y + 0.9, y + 4.0, m["steel"], 0.4, 1))
    o.append(lathe("thread", [(2.0, y + 3), (2.0, y + 8.0), (1.6, y + 8.5)], x, z, m["steel"], 12))
    return o


def inlet_hole(x, z):
    return geo.box("c", (28.6, 30, 21), (x, 0, z - 10.5), None, 0)


def inlet(m, x, y, z, mat, blades="steel"):
    """IEC 60320 C14: rim, deep well with two cut corners below, three blades."""

    def lp(w, h, c, d):
        a, b = w / 2, h / 2
        pts = [(-a, b), (a, b), (a, c - b), (a - c, -b), (c - a, -b), (-a, c - b)]
        r = [1.6, 1.6, 1.0, 1.0, 1.0, 1.0]
        return [Vector((x - p, y + d, z + q)) for p, q in round_poly(pts, r, 2)]

    body = [lp(29.6, 22.6, 5.2, -0.4), lp(29.6, 22.6, 5.2, 2.2), lp(28.8, 21.8, 5.0, 3.0), lp(25.0, 18.0, 4.6, 3.0),
            lp(24.0, 16.8, 4.4, 2.2), lp(23.8, 16.6, 4.4, -14)]  # fmt: skip
    o = [geo.loft("inlet", body, mat, False, True)]
    for dx, dz in ((7.0, -2.0), (-7.0, -2.0), (0.0, 2.6)):  # earth is the middle one, set higher
        w, h = 2.0, 4.0 if dx else 4.4
        lp3 = [geo.xz(geo.rrect(a, b, 0.2, 1, x + dx, z - dz), d) for a, b, d in ((w, h, y - 14), (w, h, y - 0.1), (w * 0.75, h * 0.86, y + 0.5))]  # fmt: skip
        o.append(geo.loft("blade", lp3, m[blades], False))
    return o


def fuse(m, x, y, z, turn=40):
    """Panel fuse holder: black barrel with nut, ivory slotted cap."""
    o = [geo.prism("fusenut", [(x + 9.0 * math.cos(a), z + 9.0 * math.sin(a)) for a in ring(6)], "y", y, y + 2.6, m["black"], 0.4, 1)]
    o.append(lathe("fusebody", [(7.2, y + 2), (7.2, y + 15.5), (6.9, y + 16.6), (6.2, y + 17), (5.6, y + 17), (5.6, y + 16)], x, z, m["black"], 18))  # fmt: skip
    cap = lathe("fusecap", [(5.5, y + 15.5), (5.5, y + 18.6), (5.0, y + 19.4)], x, z, m["ivory"], 18)
    t = math.radians(turn)
    a, b = Vector((math.cos(t), math.sin(t))) * 4.0, Vector((-math.sin(t), math.cos(t))) * 0.65
    pts = [(x + p.x, z + p.y) for p in (a - b, a + b, -a + b, -a - b)]
    geo.cut(cap, [geo.prism("c", pts, "y", y + 18.2, y + 22, None)], m["dark"])
    return [*o, cap]


def rocker(m, x, y, z, w=13.6, h=28.0):
    """Upright mains rocker in its bezel, upper half pressed in."""
    lp = [geo.xz(geo.rrect(a, b, r, 2, x, z), d) for a, b, r, d in
          ((w + 1.6, h + 1.6, 1.0, y - 0.2), (w + 1.6, h + 1.6, 1.0, y + 1.1), (w + 0.8, h + 0.8, 0.8, y + 1.8),
           (w - 2.2, h - 5.0, 0.4, y + 1.8), (w - 2.2, h - 5.0, 0.4, y - 6))]  # fmt: skip
    o = [geo.loft("swbezel", lp, m["black"], True, True)]
    s = h / 2 - 2.8
    pts = [(y - 5, z + s), (y - 0.6, z + s), (y + 1.4, z + 0.8), (y + 1.4, z - 0.8), (y + 4.6, z - s + 1.2), (y + 4.0, z - s), (y - 5, z - s)]  # fmt: skip
    o.append(geo.prism("rocker", pts, "x", x - w / 2 + 1.4, x + w / 2 - 1.4, m["black"], 0.35, 1))
    return o


def label(m, arts, name, w, h, r, at, turn=0.0):
    """Sticker on a rear wall, read from behind; `turn` degrees anticlockwise as seen there."""
    t = math.radians(turn)
    return commodore.rounded(m, arts, name, w, h, r, at, (-math.cos(t), 0, math.sin(t)), (math.sin(t), 0, math.cos(t)))


def foot(m, x, y, z0, r=13.6, h=13.0, mat="rubber"):
    prof = [(r + 0.2, 0.2), (r, -h * 0.7), (r - 1.2, -h * 0.94), (r - 2.6, -h), (5.2, -h), (4.6, -h * 0.7)]
    return geo.loft("foot", [[Vector((x + q * math.cos(a), y + q * math.sin(a), z0 + d)) for a in ring(12)] for q, d in prof], m[mat])  # fmt: skip


# --- cords ------------------------------------------------------------------


def c13(m, x, y, z):
    """Moulded C13 connector pushed into an inlet whose rim ends at y; returns parts and the start of the cord."""

    def lp(w, h, d, c):
        a, b = w / 2, h / 2
        pts = [(-a, b), (a, b), (a, c - b), (a - c, -b), (c - a, -b), (-a, c - b)]
        return [Vector((x - p, y + d, z + q)) for p, q in round_poly(pts, 1.4, 1)]

    o = [geo.loft("c13", [lp(22.8, 15.6, -11, 4.0), lp(22.8, 15.6, 1.0, 4.0), lp(27.4, 20.4, 1.4, 4.6), lp(27.8, 20.8, 14, 4.6),
                          lp(25, 18.6, 21, 4.2), lp(14, 12.6, 26, 3.0), lp(12.4, 11.4, 27, 2.6)], m["black"])]  # fmt: skip
    for i in range(4):
        o.append(lathe("relief", [(5.4 - i * 0.35, y + 26.6 + i * 4), (5.4 - i * 0.35, y + 29.2 + i * 4)], x, z, m["black"], 10))
    o.append(lathe("relief", [(4.0, y + 26), (3.8, y + 44)], x, z, m["black"], 10))
    return o, (x, y + 42, z)


def nema(m, at, turn):
    """NEMA 5-15 plug lying on the desk: cord comes in along +x, blades point to -x; `at` = middle of the body's foot."""
    o = [geo.loft("nema", [[Vector((d, y, z + 13)) for y, z in geo.rrect(w, h, r, 2)] for d, w, h, r in
                           ((-14, 25, 24, 4), (-12.6, 27, 26, 5), (4, 26, 24, 6), (14, 14, 13, 5), (16, 11, 11, 5))], m["black"])]  # fmt: skip
    for i in range(3):
        o.append(geo.cylinder("relief", 5.0 - i * 0.3, 16.5 + i * 4, 19.2 + i * 4, "x", m["black"], (0, 13), 12))
    o.append(geo.cylinder("relief", 3.9, 14, 32, "x", m["black"], (0, 13), 12))
    for s in (-1, 1):
        o.append(geo.box("pin", (17, 1.5, 6.4), (-22, s * 6.35, 14.2), m["steel"], 0.3, 1))
    o.append(geo.cylinder("pin", 2.4, -34, -13.5, "x", m["steel"], (0, 6.8), 12, 0.8))
    for ob in o:
        geo.move(ob, at, (0, 0, turn))
    return o
