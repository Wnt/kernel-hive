"""Commodore CBM 610: the mouldings. Two shells, hood and dark band, all from one plan outline.
Own frame, mm: x to the right seen from the front, y to the rear, z = 0 the flat underside (the feet reach lower).
The figures come from eleven photographs solved together (cbm610.sources.md, "How the sizes were found")."""

import math

import geo

try:
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = Matrix = Vector = None

FRONT, REAR = -205.0, 178.0  # nose in the middle, rear face of the shells
PANEL = 159.4  # rear face of the connector panel
TOP, BAND = 72.0, 80.0  # upper shell's ledge, lower edge of the hood
FEET = 5.5
WALL = 2.5
GAP = 1.0  # the parting line
SLOPE = 16.13  # keyboard deck, degrees
DECK0 = (-23.7, 67.6)  # y, z of the rear edge of the F key opening
SLOT = 6.25  # pitch of the top slots
HOOD_Z = 97.8


def deck(y):
    return DECK0[1] + math.tan(math.radians(SLOPE)) * (y - DECK0[0])


def on_deck(ob, lift=0.0):
    """Lay an object built flat (y = -distance down the deck, z = height over it) on the deck."""
    a = math.radians(SLOPE)
    ob.data.transform(Matrix.Translation(Vector((0, DECK0[0], DECK0[1]))) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(Vector((0, 0, lift))))
    return ob


def half(y):
    """Half the width at the parting line, without the corners."""
    if y > -20:
        return 227 - 12.5 * ((y + 20) / 198) ** 2.6
    return 227 - 7.5 * ((-20 - y) / 185) ** 1.8


def corner(y, y0, y1, rf=20.0, rr=13.0):
    """How much a round corner takes off the half width at y."""
    for d, r in ((y - y0, rf), (y1 - y, rr)):
        if d < r:
            return r - math.sqrt(max(0.0, r * r - (r - max(d, 0.0)) ** 2))
    return 0.0


def bow(x, w, y):
    """The front edge is an arc: its ends lie 7 mm further back."""
    return 7.0 * (x / max(w, 1)) ** 2 * min(1.0, max(0.0, (-110 - y) / 80))


def seam(y):
    return 11.4 + max(0.0, y + 190) * 17 / 360


def ledge(y):
    """Height of the shell's top: the keyboard deck, rounded over into the ledge round the dark band."""
    yc, h = DECK0[0] + (TOP - DECK0[1]) / math.tan(math.radians(SLOPE)), 9.0
    e = max(0.0, h - abs(y - yc))
    return min(deck(y), TOP) - e * e * math.tan(math.radians(SLOPE)) / (4 * h)


def swell(y):
    """0 beside the hood, where the ledge has a small edge, to 1 along the deck, where the flank rolls over in one wide curve."""
    t = min(1.0, max(0.0, (26 - y) / 84))
    return t * t * (3 - 2 * t)


def stations(y0, y1, coarse=False):
    f = [0, 0.6, 1.8, 3.8, 6.5, 10, 15, 21]
    b = [22, 13, 9, 6, 3.5, 1.6, 0.5, 0]
    mid = [-170, -163, -140, -125, -100, -75, -58, -44, -32, -22, -14, -7.5, -1, 6, 14, 26, 50, 75, 100, 122, 140]
    if coarse:
        f, b = [0, 2, 6.5, 14], [14, 5, 1, 0]
        mid = [-163, -140, -100, -50, -8.5, 26, 75, 122, 140]
    return [y0 + q for q in f] + [y for y in mid if y0 + 22 < y < y1 - 23] + [y1 - q for q in b]


def section(y, w, z0, d, over=0.0):
    """Half contour of the upper shell at y from the parting line up to the middle of its top."""
    h = d - z0
    q = swell(y)
    front = min(1.0, max(0.0, (-130 - y) / 60))  # tighter towards the front corners
    rz = min(3.0 + 13 * q, h * (0.8 + 0.08 * front))
    rx = 3.2 + (25 - 15 * front) * q
    pts = [(w, z0 - over)]
    tilt = lambda z: 10.5 * max(0.0, (z - 20) / 52) ** 1.5  # noqa: E731 - how far the flank leans in
    for i in range(5):
        z = z0 + (h - rz) * i / 4
        pts.append((w - tilt(z) + tilt(z0), z))
    # one bow, tangent to the leaning flank below and to the level top: no edge where it starts
    x1, z1 = pts[-1]
    lean = 10.5 * 1.5 / 52 * math.sqrt(max(0.0, (z1 - 20) / 52))
    for i in range(1, 8):
        t = i / 7
        t = t * (1.25 - 0.25 * t) if t < 1 else 1.0
        k = 2 * t * (1 - t)
        pts.append((x1 - k * lean * rz - t * t * rx, z1 + (k + t * t) * rz))
    return pts


def solid(name, rows, mat):
    """Loft with its end faces cut into triangles: the front one follows the arc, and booleans need flat faces."""
    ob = geo.loft(name, loops(rows), mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def loops(rows, mids=True):
    """Whole contours from half ones. `mids`: points across the middle, so that the front edge can follow its arc."""
    out = []
    for y, half_pts, w in rows:
        lp = half_pts + [(-x, z) for x, z in reversed(half_pts)]
        if mids:
            across = lambda p, s: [(p[0] * q * s, p[1]) for q in (0.5, 0.0, -0.5)]  # noqa: E731
            lp = half_pts + across(half_pts[-1], 1) + lp[len(half_pts) :] + across(half_pts[0], -1)
        out.append([Vector((x, y + bow(x, w, y), z)) for x, z in lp])
    return out


def upper_body(mat, wall=0.0):
    y0, y1 = FRONT + wall, REAR - wall * 8.8  # the wings beside the panel are left solid
    rows = []
    for y in stations(y0, y1, bool(wall)):
        w = half(y) - corner(y, y0, y1) - wall
        nose = y0 + 9
        d = ledge(y) - wall
        z0 = seam(y)
        if y < nose:
            d = z0 + 2.2 + (d - z0 - 2.2) * math.sqrt(max(0.0, 1 - ((nose - y) / 9) ** 2))
        if y > y1 - 3:
            d -= 3 - math.sqrt(max(0.0, 9 - (y - y1 + 3) ** 2))
        rows.append((y, section(y, w, z0, max(d, z0 + 1.2), 7.0 if wall else 0.0), w))
    return solid("shell_top", rows, mat)


def tray_body(mat, wall=0.0):
    """Lower shell: flat floor, a groove along both sides, then the round flank up to the parting line."""
    y0, y1 = FRONT + wall * 4.4, REAR - wall * 8.8
    rows = []
    for y in stations(y0, y1, bool(wall)):
        cut = corner(y, y0, y1)
        w, z1 = half(y) - cut - wall, seam(y) - GAP
        floor = 0.0 if y > -140 else min(4.2, (-140 - y) * 4.2 / 23)
        sk = max(z1 - 15, 4.4)
        rx = 11 - 5 * min(1.0, max(0.0, (-100 - y) / 60))
        end = min(1.0, (y - y0) / 7)
        if y < y0 + 7 and not wall:
            r = math.sqrt(max(0.0, 1 - (1 - end) ** 2))
            floor, sk = [z1 - 4 - (z1 - 4 - q) * r for q in (floor, sk)]
        xb = min(207 - 7 * max(0.0, (y - 20) / 140) ** 1.6, w - rx - 2.4, 200 - max(0.0, y - 150) * 0.38)
        pts = [(w, z1 + (7 if wall else 0)), (w, z1)]
        for i in range(1, 7):
            t = math.pi / 2 * i / 6
            pts.append((w - rx * (1 - math.cos(t) ** 0.75), z1 - (z1 - sk) * math.sin(t)))
        pts += [(xb + 1.4, sk + 0.02), (xb, floor + (sk - floor) * 0.45), (xb - 1.2, floor)]
        if wall:
            pts = [(w, z1 + 9), (w, z1 - 1.0), (w - 5, sk + wall + 1.5), (w - 13, sk + wall), (xb - 3, sk + wall), (xb - 3.6, floor + wall)]
        rows.append((y, pts[::-1], w))
    return solid("shell_tray", rows, mat)


def hood_half(y):
    return 214.0 - 8.0 * max(0.0, (y - 6) / 166) ** 2.0


def plan(side, front, rear, z, n=6):
    """Outline of the hood drawn in by `side`, `front` and `rear`; z may depend on y."""
    y0, y1, r = 1.6 + front, 174.0 - rear, 21.0
    rs = max(6.0, r - (side + front) / 6)
    rb = 14.0

    def at(x, y):
        return Vector((x, y, z(y) if callable(z) else z))

    right = []
    for i in range(6):
        t = math.pi / 2 * i / 5
        y = y0 + rs * (1 - math.cos(t))
        right.append(at(hood_half(y0 + rs) - side - rs * (1 - math.sin(t)), y))
    for i in range(1, n):
        y = y0 + rs + (y1 - y0 - rs - rb) * i / n
        right.append(at(hood_half(y) - side, y))
    for i in range(6):
        t = math.pi / 2 * i / 5
        y = y1 - rb * (1 - math.sin(t))
        right.append(at(hood_half(y1 - rb) - side - rb * (1 - math.cos(t)), y))
    return right + [Vector((-p.x, p.y, p.z)) for p in reversed(right)]


# height, then how far side, front and rear have come in
HOOD = [(80, 0, 0, 0), (82.5, 0.7, 0.9, 0.2), (85.5, 2.2, 2.8, 1.0), (88.5, 4.3, 5.6, 2.3), (91.5, 6.8, 9.8, 4.6), (94, 9.4, 15.5, 8), (96, 12.2, 23, 12.6),
        (97.2, 15.0, 32, 18), (HOOD_Z, 18.0, 44, 25)]  # fmt: skip


def hood_front(q):
    """Point and outward normal on the middle of the hood's front, q mm along the curve from its lower edge."""
    pts = [(1.6 + f, z) for z, _s, f, _r in HOOD]
    for (ya, za), (yb, zb) in zip(pts, pts[1:], strict=False):
        ln = math.hypot(yb - ya, zb - za)
        if q <= ln or (yb, zb) == pts[-1]:
            return Vector((0, ya + (yb - ya) * q / ln, za + (zb - za) * q / ln)), Vector((0, -(zb - za) / ln, (yb - ya) / ln))
        q -= ln


def hood_body(mat, wall=0.0):
    rings = []
    if wall:
        rings.append(plan(wall, wall, wall, 77))
    for z, s, f, r in HOOD:
        rings.append(plan(s + wall, f + wall, r + wall, lambda y, z=z: z - (wall if z > 85 else 0) + 0.012 * (80 - y) * max(0, (z - 90) / 8)))
    return geo.loft("hood", rings, mat)


def slots(mat_cut=None):
    """The 61 places of the ventilation field: 57 open slots and two pairs of blind grooves."""
    x0 = -190.4 + SLOT / 2 - 0.4
    out, blind = [], []
    for i in range(61):
        (blind if i in (0, 1, 37, 38) else out).append(x0 + i * SLOT)
    return out, blind


def hood(m):
    ob = hood_body(m["case"])
    geo.cut(ob, [hood_body(None, WALL)])
    x0, x1, y0, y1 = -191.4, 191.4, 81.0, 142.6
    geo.cut(ob, [geo.prism("t", geo.rrect(x1 - x0, y1 - y0, 2.4, 2, 0, (y0 + y1) / 2), "z", HOOD_Z - 1.1, 104, None)])
    live, blind = slots()
    pad = lambda x, w, z: geo.prism("t", geo.rrect(w, y1 - y0 - 2.4, 1.5, 2, x, (y0 + y1) / 2), "z", z, 104, None)  # noqa: E731
    geo.cut(ob, [pad(x, 3.5, 85) for x in live])
    geo.cut(ob, [pad(x, 3.4, HOOD_Z - 2.3) for x in blind])
    geo.shade(ob, math.radians(24))
    return ob


def band(m):
    """Dark ring between shell and hood. From y = 50 to the rear it is a row of upright fins with open gaps."""
    lo, hi, p, y0 = 71.6, 80.6, 7.15, 49.4
    ring = [plan(-1.6, -3.4, -1.2, lo), plan(1.6, 1.8, 1.6, hi), plan(11, 11, 11, hi), plan(9, 9, 9, lo)]
    ob = geo.loft("band", ring, m["band"], False, False, True)
    geo.cut(ob, [geo.box("t", (460, 200, 30), (0, y0 + 100, 60), None, 0)])
    geo.shade(ob, math.radians(30))
    out = [ob]

    def fin(x, y, dx, dy):
        """One fin: outer edge at (x, y), running 11 mm inwards against the direction (dx, dy)."""
        t, e = Vector((-dy, dx, 0)) * 1.72, Vector((dx, dy, 0))
        c = Vector((x, y, 0))
        up = Vector((0, 0, 1))
        q = [c + e * 1.2 + up * lo, c - e * 1.6 + up * hi, c - e * 11 + up * hi, c - e * 11 + up * lo]
        out.append(geo.loft("fin", [[v - t for v in q], [v + t for v in q]], m["band"]))

    n = 53
    for i in range(n):
        fin((i - (n - 1) / 2) * p, 174, 0, 1)
    for s in (-1, 1):
        for i in range(15):
            y = 54.5 + i * p
            fin(s * hood_half(y), y, s, 0)
        c = (s * (hood_half(160) - 14), 160)
        for deg in (22, 48, 74):
            a = math.radians(deg)
            fin(c[0] + s * math.cos(a) * 14, c[1] + math.sin(a) * 14, s * math.cos(a), math.sin(a))
    # what stands behind the gaps is dark
    wall = [[Vector((x, y, z)) for x, y in ((-190, 60), (-190, 152), (-184, 160), (184, 160), (190, 152), (190, 60))] for z in (66, 88)]
    for a, b in zip(range(5), range(1, 6), strict=True):
        f = [wall[0][a], wall[0][b], wall[1][b], wall[1][a]]
        mid = (f[0] + f[1]) / 2 - Vector((0, 60, 0))
        out.append(geo.face("fill_liner", f, (mid.x if a not in (2,) else 0, max(mid.y, 0) if a in (1, 2, 3) else 0, 0), m["void"]))
    return out


def wells():
    """Openings over the keys as polygons in the deck's own frame (x, y)."""
    from machines import cbm610_keys as k

    return k.wells()


def shells(m):
    top = upper_body(m["case"])
    geo.cut(top, [upper_body(None, WALL)])
    ring = plan(9.5, 9.5, 9.5, 0)
    geo.cut(top, [geo.prism("t", [(p.x, p.y) for p in ring], "z", 52, 90, None)])
    slab = geo.prism("keyplate", geo.rrect(385, 142.4, 8, 5, 0, -63.8), "z", -1.4, 0.7, m["case"], 0.55, 2)
    on_deck(slab)
    for pts in wells():
        for ob in (top, slab):
            geo.cut(ob, [on_deck(geo.prism("t", pts, "z", -30, 20, None))])
    # rear opening round the connector panel
    pts = [(-183, -20), (183, -20), *[(183 - 6 + 6 * math.cos(a), 56.5 + 6 * math.sin(a)) for a in [math.pi / 2 * i / 5 for i in range(6)]],
           *[(-183 + 6 - 6 * math.sin(a), 56.5 + 6 * math.cos(a)) for a in [math.pi / 2 * i / 5 for i in range(6)]]]  # fmt: skip
    geo.cut(top, [geo.prism("t", pts, "y", 150, 200, None)])
    tray = tray_body(m["tray"])
    geo.cut(tray, [tray_body(None, WALL)])
    geo.cut(tray, [geo.box("t", (366, 40, 60), (0, PANEL + 20.2, -20), None, 0)])
    geo.cut(tray, [geo.box("t", (378.4, 16.6, 62), (0, PANEL - 6.5, -21), None, 0)])
    tools = [geo.box("t", (3.8, 87, 12), (s * (12.6 + i * 6.53), -88.6, -4), None, 0) for s in (-1, 1) for i in range(25)]
    geo.cut(tray, tools)
    for ob in (top, tray, slab):
        geo.shade(ob, math.radians(28))
    return top, slab, tray


def seam_strip(m):
    """Dark strip in the parting line, 0.35 mm behind both shells, so that it reads as a line from above too."""
    q = 0.35
    side = []
    for y in stations(FRONT, REAR):
        w = half(y) - corner(y, FRONT, REAR)
        side.append(Vector((w - q, min(max(y, FRONT + q), REAR - q) + bow(1, 1, y), seam(y))))
    a, b = side[0], side[-1]
    left = [Vector((-p.x, p.y, p.z)) for p in reversed(side)]
    front = [Vector((x, FRONT + q + 7 * (x / a.x) ** 2, a.z)) for x in (-a.x / 2, 0, a.x / 2)]
    pts = [Vector((-184, b.y, b.z)), *left, *front, *side, Vector((184, b.y, b.z))]
    out = []
    for p, r in zip(pts, pts[1:], strict=False):
        lo, hi = Vector((0, 0, -GAP - 0.3)), Vector((0, 0, 0.3))
        out.append(geo.face("seamline", [p + lo, r + lo, r + hi, p + hi], Vector((r.y - p.y, p.x - r.x, 0)), m["void"]))
    return out


def underside(m):
    o = seam_strip(m)
    for x, y in ((181, 130), (-181, 130), (184.5, -132), (-184.5, -132)):
        ring = lambda r, z, x=x, y=y: [Vector((x + r * math.cos(math.tau * i / 24), y + r * math.sin(math.tau * i / 24), z)) for i in range(24)]  # noqa: E731
        o.append(geo.loft("foot", [ring(10.6, 0.2), ring(10.6, -4.3), ring(9.4, -FEET)], m["rubber"]))
    for x, y, z in ((195, -172, 3.6), (-195, -172, 3.6), (0, -179, 3.8), (150, 151, -1.0), (-50, 151, -1.0), (-150, 151, -1.0)):
        o += screw(m, (x, y, z), "-z", 3.9 if z > 0 else 2.6)
    return o


def screw(m, at, way, r=3.5):
    """Pan head with a cross; `at` is on the surface, `way` where it looks: -z or +y."""
    v, u = (Vector((0, 0, -1)), Vector((0, 1, 0))) if way == "-z" else (Vector((0, 1, 0)), Vector((0, 0, 1)))
    c, w = Vector(at), v.cross(u)
    ring = lambda q, d: [c + (u * math.cos(math.tau * i / 14) + w * math.sin(math.tau * i / 14)) * q + v * d for i in range(14)]  # noqa: E731
    o = [geo.loft("screw", [ring(r, -0.4), ring(r, 0.5), ring(r * 0.72, 1.2)], m["steel"])]
    for a, b in ((r * 1.1, r * 0.24), (r * 0.24, r * 1.1)):
        k = v * (1.23 + (0.01 if a > b else 0))
        o.append(geo.face("cross", [c + k + u * x * a / 2 + w * y * b / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], v, m["void"]))
    return o


def far(m):
    """Low silhouette of the computer."""
    k = m["case"]
    rows = []
    for y in (-205, -201, -188, -100, -8, 40, 140, 170, 178):
        w = half(y) - corner(y, FRONT, REAR)
        d = min(deck(max(y, -196)), TOP) if y > -204 else 14.5
        rows.append((y, [(w - 14, 0.5 if y > -190 else 6), (w, seam(y)), (w - 4, seam(y) + (d - seam(y)) * 0.7), (w - 13, d)], w))
    out = [geo.loft("f", loops(rows, False), k)]

    def ring(i, z):
        y0, y1 = 1.6 + i[1], 174 - i[2]
        return [Vector((x, y, z)) for x, y in ((-198 + i[0], y0), (198 - i[0], y0), (213 - i[0], y0 + 14), (206 - i[0], y1 - 14), (194 - i[0], y1), (-194 + i[0], y1), (-206 + i[0], y1 - 14), (-213 + i[0], y0 + 14))]

    out.append(geo.loft("f", [ring((2, 0, 2), 72), ring((0, 0, 0), 80), ring((2, 2.4, 0.8), 85.2), ring((8.5, 13.4, 7), 93.2), ring((17, 40, 24), 98)], k, False))
    return out
