"""Cabinet of the Honeywell VIP7201 display unit: front frame, rear hood, black fascia, picture tube, controls.

Machine frame: x to the viewer's right, y from the front lip (0) to the rear (375), z up from the lower edge
of the cabinet (the feet add FOOT below it), millimetres. The body is a stack of level outlines, `level(z)`.
Fascia frame: origin at the foot of the black panel, s up the slope, y = 0 the black face; `lean` lays it on.
Sizes come from five photos and one picture in the manual solved together: see dps8.sources.md.
"""

import math

import geo
import pipeline as pl
from machines import dps8_art
from parts import mark, wide

FOOT = 9.0
LEAN = 11.46  # degrees from upright
FY, FZ = -4.0, 78.0  # foot of the black panel
FOLD = 226.5  # where it turns back over the top, up the slope
SLAB = 87.0  # its rear edge on top
CROWN = 6.0  # the top is that much higher in the middle
WALL = 2.5
BACK = 9.0  # depth of the hollow behind the rear surface, so that the sunk panel keeps its wall

# --- the picture tube, all in the fascia frame -------------------------------------------------
MOUTH = (-155.0, 105.0, 15.8, 209.0, 13.0)  # left, right, bottom, top, corner radius
GLASS = (250.0, 178.0, 8.0)  # what shows of the glass: width, height, corner radius
TUBE = (-25.5, 109.0)  # its middle
RADIUS, APEX = 500.0, 11.0  # curve of a 12 in tube; how far the middle lies behind the black face
RASTER = (200.0, 150.0)  # the 24 lines of 80, 4:3


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#d9d4c6", 0.62, normal=0.85, **g),
        "black": pl.material("black", "#1a1a1c", 0.62, normal=0.7, **g),
        "panel": pl.material("panel", "#19191a", 0.5, normal=0.12, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/dps8_keys.png"),
        "dark": pl.material("dark", "#111112", 0.55),
        "void": pl.material("void", "#030303", 1.0),
        "cord": pl.material("cord", "#8d8a82", 0.5),
        "coil": pl.material("coil", "#1b1b1c", 0.45),
        "steel": pl.material("steel", "#c6c2b6", 0.35, 0.9),
        "gold": pl.material("gold", "#c4a868", 0.36, 0.9),
        "clear": pl.material("clear", "#8f8d86", 0.25),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/dps8_decals.png", blend=True),
        "screen": pl.material("screen", "#343c36", 0.12),
        "tube": pl.material("tube", "#343c36", 0.12),
    }


# --- small geometry ------------------------------------------------------------------------------


def lerp(table, z):
    if z <= table[0][0]:
        return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:], strict=False):
        if z <= b:
            return p + (q - p) * (z - a) / (b - a)
    return table[-1][1]


def ease(table, z):
    """Like `lerp`, but without kinks: cubic pieces with averaged slopes."""
    n = len(table)
    if z <= table[0][0] or z >= table[-1][0]:
        return lerp(table, z)
    i = next(k for k in range(n - 1) if z <= table[k + 1][0])

    def slope(k):
        if k in (0, n - 1):
            return 0.0 if k == 0 else (table[k][1] - table[k - 1][1]) / (table[k][0] - table[k - 1][0])
        p, q = ((table[j + 1][1] - table[j][1]) / (table[j + 1][0] - table[j][0]) for j in (k - 1, k))
        return 0.0 if p * q <= 0 else 2 * p * q / (p + q)

    (a, p), (b, q) = table[i], table[i + 1]
    h, t = b - a, (z - a) / (b - a)
    return ((2 * t**3 - 3 * t * t + 1) * p + (t**3 - 2 * t * t + t) * h * slope(i) + (3 * t * t - 2 * t**3) * q + (t**3 - t * t) * h * slope(i + 1))


def _unit(a, b):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def inset(pts, d):
    """The outline moved in by d (mitred). Plain numbers: the art stage has no Blender."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s = d if area > 0 else -d
    out = []
    for i, p in enumerate(pts):
        a, b = _unit(pts[i - 1], p), _unit(p, pts[(i + 1) % len(pts)])
        mx, my = -a[1] - b[1], a[0] + b[0]
        n = math.hypot(mx, my) or 1.0
        mx, my = mx / n, my / n
        k = s / max(mx * -a[1] + my * a[0], 0.3)
        out.append((p[0] + mx * k, p[1] + my * k))
    return out


def arc_corner(p, c, q, r, n):
    """Points of an arc of radius r between the lines p-c and c-q."""
    a, b = _unit(c, p), _unit(c, q)
    ang = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
    d, m = r / math.tan(ang / 2), r / math.sin(ang / 2)
    h = math.hypot(a[0] + b[0], a[1] + b[1])
    mx, my = c[0] + (a[0] + b[0]) / h * m, c[1] + (a[1] + b[1]) / h * m
    t0 = math.atan2(c[1] + a[1] * d - my, c[0] + a[0] * d - mx)
    t = (math.atan2(c[1] + b[1] * d - my, c[0] + b[0] * d - mx) - t0 + math.pi) % (2 * math.pi) - math.pi
    return [(mx + r * math.cos(t0 + t * i / n), my + r * math.sin(t0 + t * i / n)) for i in range(n + 1)]


def lean(ob):
    return geo.move(ob, (0, FY, FZ), (-LEAN, 0, 0))


def side(name, pts, x0, x1, mat):
    """Side outline (y, z) swept from x0 to x1."""
    return geo.prism(name, pts, "x", x0, x1, mat)


# --- the body --------------------------------------------------------------------------------------

# sunk panel of the hood, (y, z): flat under the slots, round, slope, round, rear face
P0, P1, P2, P3 = (115.0, 297.5), (210.5, 279.7), (353.8, 171.3), (368.4, 93.0)
FLOOR = [P0, *arc_corner(P0, P1, P2, 48, 6), *arc_corner(P1, P2, P3, 34, 8), P3]
PROUD = 5.0  # how far the rims stand above it


def arch(x, y):
    """The sunk panel is a little higher in the middle at the front, like the edge of the hood; flat from the bend on."""
    t = min(max((212 - y) / 85, 0), 1)
    return 5.0 * max(1 - (x / 158) ** 2, 0) * t * t * (3 - 2 * t) if y < 212 else 0.0


def _rear():
    out = [(z, y) for y, z in ((357.0, 0), (361.5, 55), (369.5, 56), (373.5, 60), (374.4, 66), (374.4, 90))]
    pts = inset([*FLOOR, (0, 0)], -PROUD)[1:-2]
    out += [(z, y) for y, z in reversed(pts) if z > 96]
    return [*out, (305.0, 121.0), (312.0, 119.0)]


HALF = [(0, 213.5), (68, 210.8), (110, 210), (134, 209.5), (161, 207.7), (190, 205.0), (217, 202.2), (247, 198), (270, 194), (285, 191), (295, 187),
        (301, 181), (305, 171.5), (308, 120), (310, 67), (311, 18)]  # fmt: skip
TAPER = [(0, 0.0635), (60, 0.055), (90, 0.0595), (117, 0.068), (145, 0.080), (175, 0.094), (228, 0.114), (290, 0.118), (311, 0.05)]
LIP = 69.0  # the front lip starts here; its flat underside closes against the foot at 64.2
FRONT = [(0, 30), (64.2, 10.4), (65.2, -3.8), (66.2, -6.0), (LIP, -6.9), (78, -5.4), (290, 37.6), (299, 41.5), (304, 47), (311, 50)]


def level(z, d=0.0, front=None, rear=None):
    """Outline of the body at height z, moved in by d; more in front and at the rear if told."""
    w = ease(HALF, z) if 68 < z < 300 else lerp(HALF, z)
    y0, y1 = lerp(FRONT, z), lerp(REAR, z)
    # the flank is one smooth face from the desk to the top: its line ignores the steps under the lip and the hood
    y00, y11 = lerp(FRONT, max(z, LIP)) + 22, lerp(REAR, max(z, 66.0)) - 17
    slope = ease(TAPER, z) * (y11 - y00 + 39) / max(y11 - y00, 60)

    def flank(y):
        return w - slope * (y - y00)

    k = min(1.0, w / 60)
    y0 += d if front is None else front
    y1 -= d if rear is None else rear
    ff = [(40, 0), (24, 0.7), (12, 3.2), (6, 6.0), (2.2, 10), (0.5, 15), (0, 22)]
    r = 17 * k
    s = 0.35 if z < 65 else min(max(0.65 + (z - LIP) / 200, 0.65), 1.0)  # tight corners at the foot and the lip, softer further up
    ff = [(q * s, p * s) for q, p in ff]
    w, w1 = flank(y0 + ff[-1][1] * k), flank(y1 - r)
    half = [(max(w - d - q * k, 0.5), y0 + p * k) for q, p in ff]
    half += [(max(w1 - d - r + r * math.cos(math.radians(a)), 0.5), y1 - r + r * math.sin(math.radians(a))) for a in range(0, 91, 18)]
    return [geo.Vector((x, y, z)) for x, y in half] + [geo.Vector((-x, y, z)) for x, y in reversed(half)]


def heights():
    zs = {z for t in (HALF, FRONT, REAR) for z, _ in t if 0 < z <= 311} | set(range(100, 290, 12))
    out = []
    for z in sorted(zs):
        if not out or z - out[-1] > (0.9 if z > 290 or z < 79 else 3):
            out.append(z)
    return out


REAR = []


def body(name, mat):
    if not REAR:
        REAR.extend(_rear())
    return geo.loft(name, [level(z) for z in [0.0, *heights()]], mat)


def hollow():
    """The room inside, open downwards."""
    inside = {63: 13.4, 66.8: 12.8, 69: -2.5}  # y of the front wall's inner face behind the lip
    zs = [0.0, 40, 56, 57.6, 63, 66.8, 69, 96, 120, 145, 160, 172, 183, 200, 222, 245, 262, 276, 286, 293, 296]
    loops = []
    for z in zs:
        top = z + (9.0 if z > 150 else 0)  # the roof lies as deep as the rear wall
        rear = lerp(REAR, z) - 347.4 if z <= 56 else 12.0 if z < 60 else 5.0 if z > 150 else BACK
        lp = level(top, WALL + (0.8 if z > 270 else 0), inside[z] - lerp(FRONT, z) if z in inside else 3.2, rear)
        loops.append([geo.Vector((v.x, v.y, -8.0 if z == 0 else z)) for v in lp])
    return geo.loft("s", loops, None)


def shell(mat, holes):
    """(front frame, rear hood): one hollow body sawn along the seam."""
    ob = body("frame", mat)
    geo.cut(ob, [hollow()], mat)
    far = [(520.0, 93.0), (520.0, 420.0), (115.0, 420.0)]
    base = [*FLOOR, *far]
    loops = []
    n, r, deep = len(FLOOR), 7.0, 6.5  # corner radius on the floor; the walls slope at 45 degrees all round
    cx, lean_y = 158.0 - r, (P2[0] - P3[0]) / (P2[1] - P3[1])
    right = [0, 37, 73, 110, 135, *(cx + r * math.sin(math.radians(a)) for a in (0, 18, 36, 54, 72, 90)), 159.2, 160.8, 162.6, 164.5]
    for x in [-q for q in right[:0:-1]] + right:
        e = max(abs(x) - 158.0, 0.0)  # height above the floor at this station
        pts = [(y, z + arch(x, y)) for y, z in base]
        pts = inset(pts, e) if e else pts
        wall = []
        for h in (e + (deep - e) * j / 5 for j in range(6)):
            z = P3[1] + r - math.sqrt(max((r + h) ** 2 - max(abs(x) - cx, 0.0) ** 2, 0.0))
            wall.append((P3[0] + (z - P3[1]) * lean_y + h, z - 0.01 * len(wall)))
        loops.append([geo.Vector((x, y, z)) for y, z in [*pts[: n - 1], *wall, (520.0, wall[-1][1]), *pts[n + 1 :]]])
    geo.cut(ob, [geo.loft("s", loops, None)], mat)
    for h in holes:
        geo.cut(ob, [h], mat)
    t = math.tan(math.radians(LEAN))
    s0 = 54.0 - 68 * t  # the seam runs parallel to the fascia

    def behind(gap):
        return side("s", [(s0 + gap - 60 * t, -60), (900, -60), (900, 400), (s0 + gap + 400 * t, 400)], -400, 400, None)

    def ahead(gap):
        return side("s", [(s0 - gap - 60 * t, -60), (-600, -60), (-600, 400), (s0 - gap + 400 * t, 400)], -400, 400, None)

    hood = ob.copy()
    hood.data = ob.data.copy()
    hood.name = "hood"
    geo.bpy.context.collection.objects.link(hood)
    geo.cut(ob, [behind(-0.3)], mat)
    geo.cut(hood, [ahead(-0.3)], mat)
    return ob, hood


# --- black fascia ----------------------------------------------------------------------------------


def half_width(s, r=20.0):
    w = 172.0 - 5.7 * min(s, FOLD) / FOLD
    return w - (r - math.sqrt(max(r * r - (r - s) ** 2, 0.0))) if s < r else w


def on_fascia(x, s, up):
    """Point `up` mm outside the black panel's border level, x across, s along it from the bottom."""
    a, b, r = math.radians(LEAN), math.radians(5.6), 7.0
    u, n = (math.sin(a), math.cos(a)), (-math.cos(a), math.sin(a))
    v, m = (math.cos(b), math.sin(b)), (-math.sin(b), math.cos(b))
    turn = math.pi / 2 - a - b
    cut = r * math.tan(turn / 2)
    first = FOLD - cut
    if s <= first:
        y, z = FY + u[0] * s + n[0] * up, FZ + u[1] * s + n[1] * up
    elif s >= first + r * turn:
        q = s - first - r * turn + cut
        y, z = FY + u[0] * FOLD + v[0] * q + m[0] * up, FZ + u[1] * FOLD + v[1] * q + m[1] * up
    else:
        t = (s - first) / r
        c = (FY + u[0] * first - n[0] * r, FZ + u[1] * first - n[1] * r)
        g = (n[0] * math.cos(t) + u[0] * math.sin(t), n[1] * math.cos(t) + u[1] * math.sin(t))
        y, z = c[0] + g[0] * (r + up), c[1] + g[1] * (r + up)
    lift = min(max((s - 206) / 16, 0), 1)
    return geo.Vector((x, y, z + CROWN * (1 - (x / 167) ** 2) * lift * lift * (3 - 2 * lift)))


ROUND = (FOLD - 7 * math.tan((math.pi / 2 - math.radians(LEAN + 5.6)) / 2), 7 * (math.pi / 2 - math.radians(LEAN + 5.6)))
LAST = ROUND[0] + ROUND[1] + (SLAB - 41.2) / math.cos(math.radians(5.6)) - (FOLD - ROUND[0])
RIM, SUNK = 5.0, 2.2


def fascia(m):
    """The black moulding: a bevelled border all round, the face sunk inside it, the mouth of the tube."""
    r = 20.0
    ss = [r * (1 - math.cos(math.pi / 2 * i / 6)) for i in range(7)] + [60, 120, 180, 206, 210, 214, 218]
    ss += [ROUND[0] + ROUND[1] * i / 5 for i in range(6)] + [LAST - 26, LAST - RIM, LAST]
    ss = sorted({round(s, 3) for s in [*ss, RIM]})
    bm = geo.bmesh.new()
    rows = []
    for depth in (0.0, -2.6):
        for s in ss if depth == 0 else ss[::-1]:
            w = half_width(max(s, 0.0))
            k = min(1.0, max(0.0, s) / RIM, (LAST - s) / RIM)
            xs = [-w, *(-(w - RIM) + 2 * (w - RIM) * i / 14 for i in range(15)), w]
            rows.append([bm.verts.new(on_fascia(x, s, depth - (0 if abs(x) == w else SUNK * k))) for x in xs])
    n = len(rows)
    for j in range(n):
        a, b = rows[j], rows[(j + 1) % n]
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    for i in (0, -1):  # the two ends
        for j in range(n // 2 - 1):
            q = (rows[j][i], rows[j + 1][i], rows[n - 2 - j][i], rows[n - 1 - j][i])
            bm.faces.new(q)
    plate = geo._link("fascia", bm, m["black"])
    x0, x1, z0, z1, rr = MOUTH
    hole = geo.prism("s", geo.rrect(x1 - x0, z1 - z0, rr, 6, (x0 + x1) / 2, (z0 + z1) / 2), "y", -12, 12, None)
    geo.cut(plate, [lean(hole)], m["black"])
    groove = [on_fascia(x, s, q) for s, q in ((2, 3), (2, -SUNK - 0.9)) for x in (115.0, 116.0)]
    up = [on_fascia(x, FOLD - 6, q) for q in (3, -SUNK - 0.9) for x in (115.0, 116.0)]
    order = (0, 1, 3, 2)
    geo.cut(plate, [geo.loft("s", [[groove[i] for i in order], [up[i] for i in order]], None)], m["black"])
    return plate


def fascia_cutters(gap=0.5):
    """What has to go from the front frame to seat the fascia: the leaning face, then the top."""
    pts = [(half_width(s) + gap, s - gap) for s in (0.0, 0.7, 2.7, 5.9, 10, 15, 20, FOLD + 14)]
    face = lean(geo.prism("s", pts + [(-x, s) for x, s in reversed(pts)], "y", -30, 9, None))
    w = half_width(FOLD) + gap
    roof = geo.box("s", (2 * w, SLAB + gap - 34, 60), (0, (SLAB + gap + 34) / 2, 289), None, 0)
    return [face, roof]


def bowed(w, h, r, k, n=6, seg=5):
    """(x, z) of a rounded opening whose sides bow outward by k mm, like the edge of a tube."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        bx = x + math.copysign(k * (1 - (2 * z / h) ** 2), x) * min(1, abs(2 * x / w)) ** 6
        bz = z + math.copysign(k * (1 - (2 * x / w) ** 2), z) * min(1, abs(2 * z / h)) ** 6
        out.append((bx, bz))
    return out


def bezel(m):
    """Funnel from the mouth down to the glass; its lip follows the curve of the tube."""
    x0, x1, z0, z1, rr = MOUTH
    w, h, r = GLASS
    cx, cz = TUBE
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    y = SUNK

    def mouth(d, yy):
        return [geo.Vector((mx + a, yy, mz + b)) for a, b in bowed(x1 - x0 - 2 * d, z1 - z0 - 2 * d, max(rr - d, 1), 0)]

    def lip(d, dy, bow=1.8):
        return [geo.Vector((cx + a, geo.tube_y(a, b, 0, APEX + SUNK, RADIUS) + dy, cz + b)) for a, b in bowed(w + 2 * d, h + 2 * d, r + d, bow)]

    loops = [mouth(-1.6, y + 1.4), mouth(-1.6, y - 0.6), mouth(-1.0, y - 1.2), mouth(0.0, y - 1.2), mouth(1.1, y - 0.6),
             mouth(1.7, y + 0.8), lip(1.6, -5.0), lip(0.4, -2.2), lip(0, 0.4), lip(2.5, 1.2), lip(3.8, -4.0)]  # fmt: skip
    ob = geo.loft("bezel", loops, m["black"], closed=True)
    return lean(ob)


def tube(m):
    w, h, _ = GLASS
    parts = geo.crt_face(w + 5, h + 5, RADIUS, APEX + SUNK, TUBE[1], RASTER, m["screen"], m["tube"])
    for g in parts:
        geo.move(g, (TUBE[0], 0, 0))
        lean(g)
    return parts


# --- badge and controls ----------------------------------------------------------------------------

BADGE = (139.7, 196.6, 46.6, 13.0)  # middle x, middle s, width, height
SWITCH, KNOB = (140.8, 74.0), (142.2, 38.0)


def controls(m, arts):
    y = SUNK
    p = m["panel"]
    parts = [geo.box("overlay", (45.6, 1.0, 183.4), (139.3, y - 0.1, 5.4), p, 0.4, 1)]
    bx, bz, bw, bh = BADGE
    slip = [geo.xz(geo.rrect(bw - 2 * i, bh - 2 * i, 0.8, 2, bx, bz), yy) for i, yy in ((0, y + 0.4), (0, y - 0.7), (0.5, y - 1.2))]
    parts.append(geo.loft("badge", slip, p))
    k = 43.6 / dps8_art.WORD_W * 100 * dps8_art.TALL  # capitals 6.5 mm high
    parts.append(mark(m, arts, "badge", k * 1.33, (bx, y - 1.27, bz - 0.4)))
    f = y - 0.6  # face of the overlay
    sx, sz = SWITCH
    # push button in a square well; on = pushed in
    ring = geo.loft("wellrim", [geo.xz(geo.rrect(13.8 + 2 * d, 12.4 + 2 * d, 0.8, 2, sx, sz), yy) for d, yy in
                                ((0, f + 3), (0, f - 0.35), (0.7, f - 0.35), (0.9, f + 0.3))], p, False, False)  # fmt: skip
    parts += [ring, geo.box("wellfloor", (13.8, 0.3, 12.4), (sx, f - 0.12, sz - 6.2), m["void"], 0)]
    parts.append(geo.box("button", (12.4, 6.0, 10.8), (sx, f - 2.2, sz - 5.4), p, 0.9, 2))
    parts.append(mark(m, arts, "signs", 4.0, (sx - 0.2, f - 0.07, 87.3)))
    parts.append(mark(m, arts, "sun", 5.2, (SWITCH[0], f - 0.07, 52.3)))
    kx, kz = KNOB
    c = [(math.cos(math.tau * i / 32), math.sin(math.tau * i / 32)) for i in range(32)]
    rings = ((6.9, f + 0.4), (6.7, f - 1.2), (5.9, f - 9.4), (5.4, f - 10.2), (4.6, f - 10.2), (4.3, f - 9.9))
    parts.append(geo.loft("knob", [[geo.Vector((kx + r * a, yy, kz + r * b)) for a, b in c] for r, yy in rings], p))
    return [lean(q) for q in parts]


__all__ = ["wide"]
