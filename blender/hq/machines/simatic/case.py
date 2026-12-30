"""Sheet metal of the SIMATIC IPC427C. Case frame: x 0..262 from the visitor's left, y 0 (ports) to 133, z 0 (mounting face) up.

Every slot is cut through: a sheet is drawn flat as an outline with holes, given its thickness and a broken edge,
then folded. Slot places come from the vector drawings on pages 108-109 of Siemens' manual.
"""

import math

import geo

try:
    import bmesh
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
except ImportError:
    bmesh = Vector = tessellate_polygon = None

W, D, H = 262.0, 133.0, 45.0
T = 1.5
R = 2.5  # outer radius of the front fold
ZB = H - R
ARC = R * math.pi / 2


# --- tools -----------------------------------------------------------------


def slot(x, y, w, h, r=0.9):
    """Opening from its lower left corner; corners from 0.6 mm up are drawn round."""
    a, b = x + w, y + h
    if r >= 0.6:
        c, q = r * (1 - math.sqrt(0.5)), r
        return [(x + q, y), (a - q, y), (a - c, y + c), (a, y + q), (a, b - q), (a - c, b - c), (a - q, b), (x + q, b), (x + c, b - c), (x, b - q),
                (x, y + q), (x + c, y + c)]  # fmt: skip
    return [(x + r, y), (a - r, y), (a, y + r), (a, b - r), (a - r, b), (x + r, b), (x, b - r), (x, y + r)]


def ring(x, y, r, n=12):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def grow(pts, by):
    """Offset a closed 2D polygon outwards."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s = by if area > 0 else -by
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        n = []
        for q, r in ((a, p), (p, b)):
            d = math.dist(q, r)
            n.append(((r[1] - q[1]) / d, -(r[0] - q[0]) / d))
        k = s / max(0.35, 1 + n[0][0] * n[1][0] + n[0][1] * n[1][1])
        out.append((p[0] + (n[0][0] + n[1][0]) * k, p[1] + (n[0][1] + n[1][1]) * k))
    return out


def sheet(name, outline, holes, t, mat, place, folds=(), rim=0.2):
    """Plate of thickness t: `place(u, s, d)` puts the flat point (u, s), d below its outer face, in the case.
    The outer edges are broken by `rim` (0 = left sharp); `folds` are the s where the flat pattern needs an edge to bend at."""
    bm = bmesh.new()
    skins, walls = ([], []), []
    for pts, k in [(outline, -rim), *((h, rim) for h in holes)]:
        rows = [(grow(pts, k), 0), (pts, abs(rim)), (pts, t)] if rim else [(pts, 0), (pts, t)]
        vs = [[bm.verts.new((u, s, d)) for u, s in p] for p, d in rows]
        skins[0].append(vs[0])
        skins[1].append(vs[-1])
        walls.append(vs)
    for loops in skins:
        flat = [v for lp in loops for v in lp]
        for tri in tessellate_polygon([[Vector((v.co.x, v.co.y, 0)) for v in lp] for lp in loops]):
            if len(set(tri)) == 3:
                bm.faces.new([flat[i] for i in tri])
    for vs in walls:
        n = len(vs[0])
        for a, b in zip(vs, vs[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((a[i], a[j], b[j], b[i]))
    for s in folds:
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-4, plane_co=(0, s, 0), plane_no=(0, 1, 0))
    for v in bm.verts:
        v.co = Vector(place(*v.co))
    return geo._link(name, bm, mat)


def bent(r, zb):
    """Depth and height of a point `s` up a sheet that folds back over its top, `d` below the outer face."""

    def at(s, d):
        if s <= zb:
            return d, s
        a = (s - zb) / r
        if a < math.pi / 2:
            return r - (r - d) * math.cos(a), zb + (r - d) * math.sin(a)
        return r + s - zb - r * math.pi / 2, zb + r - d

    return at


def turned(name, stations, mat, frame, cap0=False, cap1=True):
    """Loops of 2D points at depths `d` out of the wall: frame(a, b, d) gives the point."""
    return geo.loft(name, [[Vector(frame(a, b, d)) for a, b in p] for p, d in stations], mat, cap0, cap1)


def on_front(x, z, y=0.0):
    return lambda a, b, d: (x + a, y - d, z + b)


def on_rear(x, z, y=D):
    return lambda a, b, d: (x - a, y + d, z + b)


def on_top(x, y, z):
    return lambda a, b, d: (x + a, y + b, z + d)


def on_side(side, y, z):
    return lambda a, b, d: ((W + d) if side > 0 else -d, y + a, z + b)


def below(x, y, z=0.0):
    return lambda a, b, d: (x + a, y - b, z - d)


def printed(name, pts, w, h, centre, right, up, mat, rect):
    """Flat print w x h with any outline: `pts` from its middle."""
    c, r, u = Vector(centre), Vector(right), Vector(up)
    ob = geo.face(name, [c + r * a + u * b for a, b in pts], r.cross(u), mat)
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = rect
    for lp in ob.data.loops:
        q = ob.data.vertices[lp.vertex_index].co - c
        lay[lp.index].uv = (u0 + (u1 - u0) * (q.dot(r) / w + 0.5), v0 + (v1 - v0) * (q.dot(u) / h + 0.5))
    return ob


def torx(m, frame, r=2.4, h=0.8, mat="screw", washer=0.0, n=24):
    """Low head with a six-lobed recess."""
    star = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n)) for i in range(n) for q in [r * (0.42 + 0.09 * math.cos(12 * math.pi * i / n))]]
    c = [(ring(0, 0, r, n), -0.05), (ring(0, 0, r, n), h * 0.5), (ring(0, 0, r * 0.8, n), h), (star, h)]
    out = [turned("torx", [*c, (star, h * 0.35)], m[mat], frame, False, False), geo.face("torx_in", [frame(x, y, h * 0.36) for x, y in star], Vector(frame(0, 0, 1)) - Vector(frame(0, 0, 0)), m["star"])]
    if washer:
        out.append(turned("washer", [(ring(0, 0, washer, 16), 0), (ring(0, 0, washer, 16), 0.45), (ring(0, 0, washer - 0.4, 16), 0.6)], m[mat], frame))
    return out


def outward(parts):
    """Turn closed parts right side out by their signed volume. Blender's own guess fails on thin folded
    sheets, and the shade bake then sees their insides."""
    for ob in parts:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(ob.data)
            print(f"[hq] turned {ob.name} right side out", flush=True)
        bm.free()
    return parts


# --- flat patterns ---------------------------------------------------------

LOW = [(82.8, 0), (83.5, 11.5), (103, 11.5), (105.2, 13.4), (156.6, 13.4), (158.8, 11.8), (179.1, 11.8), (180, 0)]
LUGS = (21.0, 92.0, 165.0, 242.0)
SCREWS = [(x, y) for y in (22.5, 128.4) for x in (8.0, 131.0, 254.0)]
# threaded holes of the top frame that stay hidden under the cover, and the two plain ones below the cover's own holes
SPARE = [(163.7, 22.2), (102.9, 21.8), (193.9, 125.2), (71.6, 126.8), (6.4, 55.5), (255.6, 55.5)]
PLAIN = [(59.6, 127.3), (202.4, 127.3)]
LEDS = [(x, y) for x in (142.5, 164.1) for y in (7.2, 12.2)]


def front_slots():
    out = []
    end = ZB + ARC + 6 - R  # the uppermost row wraps over the edge as far as y = 6
    for i in range(42):
        x = 6.3 + 6 * i
        a = round(x, 1)
        if a <= 114.3 or 168.3 <= a <= 252.3:
            out.append(slot(x, 38.27, 4, end - 38.27))
        if a <= 72.3 or a in (210.3, 252.3):
            out.append(slot(x, 29.27, 4, 7))
        if a in (6.3, 12.3, 30.3, 36.3, 66.3, 72.3, 210.3, 252.3):
            out.append(slot(x, 17.28, 4, 10))
        if 78.3 <= a <= 204.3:
            out.append(slot(x, 17.29, 4, 7))
        if a == 6.3:
            out.append(slot(x, 8.29, 4, 7))
        if a in (12.3, 30.3, 36.3, 66.3):
            out.append(slot(x, 5.29, 4, 10))
        if a in (42.3, 48.3, 54.3, 60.3):
            out.append(slot(x, 5.29, 4, 5))
        if a <= 132.3 or a >= 168.3:
            out.append(slot(x, ZB + ARC + 8 - R, 4, 6))
    out += [slot(x, ZB + ARC + 8 - R, 4, 6) for x in (148.3, 154.3)]  # off the grid, between the lamps
    return out


def front(m, openings):
    """Port side and top frame, one folded sheet with the window that the cover closes."""

    def s(y):
        return ZB + ARC + y - R

    out = [(1.75, 0), *LOW, (260.25, 0), (260.25, 40.4), (258.95, 41.6), (258.95, s(131.3))]
    for x in reversed(LUGS):
        out += [(x + 7.3, s(131.3)), (x + 7.3, s(125.8)), (x - 7.3, s(125.8)), (x - 7.3, s(131.3))]
    out += [(3.05, s(131.3)), (3.05, 41.6), (1.75, 40.4)]
    holes = front_slots() + openings
    holes += [ring(x, s(y), 1.75, 20) for x, y in LEDS] + [ring(x, s(y), 1.6, 12) for x, y in SCREWS + SPARE]
    holes += [ring(x, s(y), 1.6, 12) for x, y in PLAIN]
    # the window: narrower at the rear, where the frame carries the lugs
    holes.append([(11, s(26)), (250.5, s(26)), (252, s(27.5)), (252, s(119)), (182, s(119)), (180, s(122.5)), (82, s(122.5)), (80, s(119)), (11, s(119))])
    at = bent(R, ZB)

    def place(u, q, d):
        y, z = at(q, d)
        return u, y, z

    p = [sheet("front", out, holes, T, m["zinc"], place, [ZB + ARC * i / 3 for i in range(4)])]
    for x, y in SCREWS + SPARE:  # threaded bosses
        p.append(turned("boss", [(ring(0, 0, 2.4), 0), (ring(0, 0, 2.4), 3), (ring(0, 0, 1.6), 3), (ring(0, 0, 1.6), 0)], m["steel"], below(x, y, H - T), False, False))
    for x, z in ((5, 3.5), (79.3, 3.5), (182.8, 3.5), (257, 3.5)):
        p += torx(m, on_front(x, z))
    p.append(turned("rivet", [(ring(0, 0, 1.8), 0), (ring(0, 0, 1.6), 0.25)], m["alu"], on_front(162, 14.4)))
    return p


def sides(m):
    p = []
    at = bent(3.0, H - 3)
    top = H - 3 + 1.5 * math.pi
    for side in (-1, 1):
        x0 = 0 if side < 0 else W
        holes = [slot(D - 7.5 - 6 * i - 4, 29.35, 4, 10) for i in range(20)]

        def place(u, q, d, x0=x0, side=side):
            x, z = at(q, d)
            return x0 - side * x, u, z

        folds = [H - 3 + 1.5 * math.pi * i / 4 for i in range(4)]
        p.append(sheet("side", [(0, 0), (D, 0), (D, top), (0, top)], holes, T, m["zinc"], place, folds, 0))
        for y in (D - 18.5, D - 114.5):
            p += torx(m, on_side(side, y, 3.6), n=18)
    return p


def rear(m):
    """The panel that comes off after the CF cover: plate, lugs, plug and its four screws."""
    holes = []
    for i in range(42):
        v = 5.6 + 6 * i
        if i >= 10:
            holes += [slot(v, 31, 4, 10), slot(v, 19, 4, 10)]
        if i < 12 or i >= 30:
            low = 10 if i in (0, 41) else 7
            holes.append(slot(v, low, 4, 17 - low))
        if i in (0, 1, 2, 7, 8, 9):
            holes.append(slot(v, 38.2, 4, 3))
        if i < 10:
            holes.append(slot(v, 19.3, 4, 3))
    holes.append(slot(6.2, 24.4, 58.4, 11, 0.8))
    low = [(W - x, z) for x, z in reversed(LOW)]
    out = [(1.75, 0), *low, (260.25, 0), (260.25, 43), (258.3, H), (3.7, H), (1.75, 43)]
    p = [sheet("rear", out, holes, T, m["zinc"], lambda u, s, d: (W - u, D - d, s), (), 0)]
    for x in LUGS:
        p.append(geo.prism("lug", [(126.1, H - T), (126.1, H), (131.6, H), (131.6, H - T)], "x", x - 7, x + 7, m["zinc"], 0.3, 1))
    for v in (5, 79.3, 182.7, 257):
        p += torx(m, on_rear(W - v, 3.5), n=18)
    x, z = CF
    plug = [(ring(0, 0, 2.75, 16), -3), (ring(0, 0, 2.75, 16), 1.6), (ring(0, 0, 2.3, 16), 2.4), (ring(0, 0, 1.2, 16), 2.7)]
    p.append(turned("plug", plug, m["black"], on_rear(x, z)))
    p.append(turned("button", [(ring(0, 0, 1.3), 0), (ring(0, 0, 1.3), 0.5), (ring(0, 0, 0.9), 0.75)], m["alu"], on_rear(W - 24, 39.5)))
    return p


CF = (W - 35.5, 39.0)


def cf_cover(m):
    """Slotted plate over the CompactFlash slot; it turns half a revolution about the black plug."""
    out = [(3.6, 25), (5.4, 23.1), (65.4, 23.1), (67.4, 25), (67.4, 34.6), (65.4, 36.5), (41, 36.5), (39.6, 38), (39.6, 41.2), (31.4, 41.2),
           (31.4, 38), (30, 36.5), (5.4, 36.5), (3.6, 34.6)]  # fmt: skip
    holes = [slot(5.6 + 6 * i, 25, 4, 10) for i in range(10)] + [ring(35.5, 39, 1.9, 12)]
    return [sheet("cf_cover", out, holes, 0.8, m["zinc"], lambda u, s, d: (W - u, D + 0.85 - d, s), (), 0)]


def cover(m, rect_uv):
    """Painted cover, 1.5 mm, with its artwork straight down on it."""
    x0, y0, w, d = rect_uv
    r = 2.4
    pts = geo.rrect(w, d, r, 4, x0 + w / 2, y0 + d / 2)
    holes = [ring(59.6, 127.3, 1.5), ring(202.4, 127.3, 1.5)] + [ring(x, y, 2.85, 24) for x, y in SCREWS]
    ob = sheet("cover", pts, holes, 1.45, m["cover"], lambda u, s, q: (u, s, 46.5 - q), (), 0.35)
    lay = ob.data.uv_layers.new(name="art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = ((c.x - x0) / w, (c.y - y0) / d)
    ob.data.materials.append(m["zinc"])
    for f in ob.data.polygons:  # bare underneath
        if f.normal.z < -0.7:
            f.material_index = 1
    return [ob]


def cover_screws(m):
    return [q for x, y in SCREWS for q in torx(m, on_top(x, y, H), h=1.35)]  # sunk: the heads end level with the paint


def heatsink(m):
    """One extrusion: floor plates left and right, the web and thirteen fins."""
    p = [(1.7, 0.3), (2.0, 0), (82.4, 0), (82.6, 0.3), (82.8, 15)]
    for i in range(13):
        c = 87.5 + 7.32 * i
        p += [(c - 2.5, 15), (c - 2.05, 11.5), (c - 1.2, 0.7), (c - 0.6, 0), (c + 0.6, 0), (c + 1.2, 0.7), (c + 2.05, 11.5), (c + 2.5, 15)]
    p += [(180.0, 15), (180.2, 0.3), (180.4, 0), (260.0, 0), (260.3, 0.3), (260.3, 3), (183.2, 3), (182.4, 18), (80.4, 18), (79.6, 3), (1.7, 3)]
    out = [geo.prism("heatsink", p, "y", T + 0.1, D - T - 0.1, m["alu"])]
    out[0].data.materials.append(m["dim"])
    for f in out[0].data.polygons:  # its inner side, only seen as the dark behind the slots
        if f.normal.z > 0.7:
            f.material_index = 1
    for x, y in ((252.3, 118.5), (190.4, 118), (73.1, 120), (13.3, 118.5), (252, 41.5), (191, 41.5), (76.2, 10), (17, 9)):
        out += torx(m, below(x, y), 2.4, 0.5, n=18)
    for x, y in ((257.6, 121), (257.6, 14), (4.2, 117), (7.6, 10)):  # threaded holes near the corners
        out.append(geo.face("bore", [below(x, y)(a, b, 0.03) for a, b in ring(0, 0, 1.5, 16)], (0, 0, -1), m["void"]))
    return out


def clamps(m):
    """Two DIN rail clamps; the unit stands on them. Profile from drawing 15-3, y counted from the rear face there."""
    hook = [(38.41, 0), (38.41, -6.9), (38.8, -7.35), (41.15, -7.88), (42.94, -6.75), (44.2, -5.6), (44.2, -3.57), (83.42, -3.57), (83.42, -4.9),
            (85.42, -8.36), (87.92, -8.36), (88.42, -7.9), (88.42, -7.1), (87.6, -6.8), (88.42, -6.5), (88.42, -5.3), (87.5, -5.0), (87.5, -3.5),
            (88.42, -3.2), (88.42, -1.7), (87.8, -1.55), (88.42, -1.4), (88.42, 0)]  # fmt: skip
    blade = [(41.8, -4.97), (42.94, -6.75), (50.26, -8.41), (50.97, -7.5), (44.6, -4.97), (54.5, -4.97), (54.5, -3.9), (41.8, -3.9)]
    p = []
    for x0 in (18.5, 193.5):
        p.append(geo.prism("clamp", [(D - y, z) for y, z in hook], "x", x0, x0 + 50, m["alu"], 0.15, 1))
        p.append(geo.prism("clamp_blade", [(D - y, z) for y, z in blade], "x", x0, x0 + 50, m["alu"], 0.12, 1))
        p.append(turned("dimple", [(ring(0, 0, 1.0, 16), -0.3), (ring(0, 0, 0.8, 16), 0.3), (ring(0, 0, 0.4, 16), 0.42)], m["alu"], below(x0 + 25, D - 46.6, -7.6)))
        for q in (13.5, 36.5):  # the tongue shows as two dark arcs under the lip
            arc = [(x0 + q + (5.5 - w) * math.cos(a), D - 54.4 - (3.2 - w) * math.sin(a), -3.64) for w, r in ((0, 1), (0.55, -1)) for a in (math.pi * i / 10 for i in range(11)[::r])]
            p.append(geo.face("clamp_gap", arc, (0, 0, -1), m["void"]))
        for x, y in ((x0 + 14.8, 59.4), (x0 + 39.8, 69.4)):
            p += torx(m, below(x, D - y, -3.57), 3.0, 1.6, n=18)
    return p


def stickers(m, arts):
    """Rating plate on the right (upright when the unit hangs the other way up) and the hot-surface triangles."""
    p = [printed("rating", geo.rrect(112, 21.5, 2.0, 4), 112, 21.5, (W + 0.06, 65.5, 16.8), (0, -1, 0), (0, 0, -1), m["print"], arts["rating"][0])]
    p.append(geo.decal("d_hot", 9, 8, (-0.06, D - 64, 13), (0, -1, 0), (0, 0, 1), m["decal"], arts["hot"][0]))
    for v in (83, 184):
        p.append(geo.decal("d_hot", 8.4, 7.5, (W - v, D + 0.06, 13.8), (1, 0, 0), (0, 0, -1), m["decal"], arts["hot"][0]))
    p.append(geo.decal("d_earth", 9.6, 9.6, (75.3, -0.05, 12.6), (1, 0, 0), (0, 0, 1), m["decal"], arts["earth"][0]))
    return p
