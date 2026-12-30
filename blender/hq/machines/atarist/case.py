"""Case mouldings of the Atari 1040STF. Local frame: x right, y = depth from the front edge
of the case, z = height above the desk (the feet take 3 mm). Sizes: sources.md.

Top moulding (panel_top): rear block with the ribbed grille, control strip, keyboard deck,
joined by the floors of the two grooves. Bottom moulding (the rest): tray with the rear panel.
"""

import math

import geo
from machines.ultra20.ports import grow

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW = 238.0  # half width
SEAM = (24.5, 50.9)  # height of the parting line at y 0 and 116.3
ANG = math.atan2(SEAM[1] - SEAM[0], 116.3)
COS, SIN = math.cos(ANG), math.sin(ANG)
STRIP0, STRIP1 = (119.2, 60.9), (157.0, 68.9)
SANG = math.atan2(STRIP1[1] - STRIP0[1], STRIP1[0] - STRIP0[0])
SCOS, SSIN = math.cos(SANG), math.sin(SANG)
SLANT = 0.9  # function keys: x per mm up the strip


def deck(x, s, n=0.0):
    """Point on the keyboard deck: s mm up the slope, n above it."""
    t = 7.5 + n
    return Vector((x, s * COS - t * SIN, SEAM[0] + s * SIN + t * COS))


def strip(x, s, n=0.0):
    return Vector((x, STRIP0[0] + s * SCOS - n * SSIN, STRIP0[1] + s * SSIN + n * SCOS))


def seam_z(y):
    return SEAM[0] + y * (SEAM[1] - SEAM[0]) / 116.3


def soft(pts, radii, seg=4):
    """Polygon (counter-clockwise) with every corner rounded by its own radius."""
    out, n = [], len(pts)
    for i, r in enumerate(radii):
        p, a, b = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % n])
        u, v = (a - p).normalized(), (b - p).normalized()
        half = math.acos(max(-1, min(1, u.dot(v)))) / 2
        t = r / math.tan(half)
        c = p + (u + v).normalized() * (r / math.sin(half))
        s, e = p + u * t - c, p + v * t - c
        a0 = math.atan2(s.y, s.x)
        da = (math.atan2(e.y, e.x) - a0 + math.pi) % math.tau - math.pi
        out += [(c.x + r * math.cos(a0 + da * k / seg), c.y + r * math.sin(a0 + da * k / seg)) for k in range(seg + 1)]
    return out


def bar(name, prof, hw, mat, r=2.5, seg=3):
    """Profile (y, z) drawn out along x, its two ends rounded over."""
    rows = [(-hw + a, i) for i, a in geo.edge_arc(r, seg)][::-1]
    loops = [geo.yz(grow(prof, -(r - a2)) if r - a2 > 0.001 else prof, x) for x, a2 in ((-hw + r * (1 - math.cos(math.pi / 2 * k / seg)), r * math.sin(math.pi / 2 * k / seg)) for k in range(seg + 1))]
    del rows
    return geo.loft(name, loops + [[Vector((-p.x, p.y, p.z)) for p in lp] for lp in loops[::-1]], mat)


def slab(x0, x1, y0, y1, z0, z1):
    return geo.box("k", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def block(name, x0, x1, y0, y1, z0, z1, mat):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0)


def quads(name, polys, mat):
    """Loose flat polygons [[(x, y, z), ...], ...], wound to look the way they are listed."""
    v, f = [], []
    for p in polys:
        f.append(list(range(len(v), len(v) + len(p))))
        v += [tuple(q) for q in p]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


# --- grille ---------------------------------------------------------------------------

PITCH, DEEP, FIELD = 7.17, 3.0, (184.0, 224.0)  # field: its front edge, half width
ROWS = ((184.0, 206.0), (218.0, 246.0), (256.0, 283.5))
SOLID = {13, 14, 15, 28, 29, 30, 40, 41, 42, 60, 61, 62}
T0 = 5.0  # y - x of groove 0


def grille(m):
    """The ribbed sheet: grooves run at 45 degrees and turn down over the rear edge."""
    path = [(184.0, 70.0, 0, 1), (206, 70.05, 0, 1), (218, 70.1, 0, 1), (246, 70.15, 0, 1), (256, 70.17, 0, 1), (283.5, 70.2, 0, 1), (286.6, 70.2, 0, 1)]
    for a in (22, 45, 68, 90):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        path.append((286.6 + 5 * s, 65.2 + 5 * c, s, c))
    path.append((291.9, 56.4, 1, 0))
    # across one pitch: floor, flank towards the user, rounded ridge, steep back; the floor and the
    # foot of the back are open, so that the slots show from the rear and the left only
    prof = [(-0.8, DEEP), (0.5, DEEP - 0.1), (4.2, 0.4), (4.9, 0.0), (5.5, 0.2), (6.0, 1.7)]
    lobe = [(-0.4, DEEP), (0.6, DEEP - 0.3), (2.8, 0.9), (3.7, 0.1), (4.6, 0.15), (5.4, 1.2)]  # rounder on the rear face
    bm = bmesh.new()
    rows = []
    n0, n1 = -9, 73
    for y, z, ny, nz in path:
        t = math.degrees(math.asin(ny)) / 90
        across = [(a + (c - a) * t, b + (d - b) * t) for (a, b), (c, d) in zip(prof, lobe, strict=True)]
        run = min(y, 286.6)
        row = []
        for i in range(n0, n1 + 1):
            for off, d in across:
                x = run - (T0 + i * PITCH + off)
                row.append(bm.verts.new((x, y - ny * d, z - nz * d)))
        rows.append(row)
    k = len(prof)
    for j in range(len(path) - 1):
        y0, y1 = path[j][0], path[j + 1][0]
        for q in range(len(rows[0]) - 1):
            i = n0 + (q + 1) // k
            if q % k in (0, k - 1):
                r = next((r for r, (a, b) in enumerate(ROWS) if a <= y0 and y1 <= b), None)
                hole = r is not None and ((r == 0 and i >= 0) or (r == 1 and i not in SOLID and i != 7) or (r == 2 and i not in SOLID))
                x = path[j][0] - (T0 + i * PITCH)
                if hole and abs(x + (y1 - y0) / 2) < FIELD[1] - (y1 - y0) / 2 + 9:
                    continue
            bm.faces.new((rows[j][q], rows[j + 1][q], rows[j + 1][q + 1], rows[j][q + 1]))
    for s in (-1, 1):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(s * FIELD[1], 0, 0), plane_no=(s, 0, 0), clear_outer=True)
    me = bpy.data.meshes.new("grille")
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("grille", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["case"])
    geo.shade(ob, math.radians(28))
    # its underside, for when the case is open
    x, z = FIELD[1], 66.6
    spans = [(206, 218), (246, 256), (283.5, 288.6)]
    under = quads("grille_in", [[(-x, a, z), (-x, b, z), (x, b, z), (x, a, z)] for a, b in spans], m["case"])
    return [ob, under]


# --- top moulding ----------------------------------------------------------------------


def fkey_x(i, s):
    """Left edge of function key i (0..10) at s mm up the strip."""
    return -219.5 + 29.4 * i + SLANT * s


def rear_block(m):
    prof = soft([(159.5, 18.3), (293.0, 18.0), (291.7, 70.2), (159.3, 69.8)], (6, 6, 5, 5))
    ob = bar("block", prof, HW, m["case"], 2.5)
    geo.cut(ob, [slab(-235.5, 235.5, 161.8, 288.4, 5, 66.6)])
    geo.cut(ob, [slab(-233, 233, 285, 300, 5, 49)])
    geo.cut(ob, [slab(-235.5, 235.5, 150, 170, 5, 60)])
    geo.cut(ob, [slab(-FIELD[1], FIELD[1], FIELD[0], 300, 56.5, 90)])
    port = geo.prism("k", geo.rrect(115, 80, 3.5, 3, 226.5, -6), "x", -250, -233.4, None)
    geo.cut(ob, [port])  # the port bay on the left
    # disk slot with its two finger notches, and the eject button's hole
    geo.cut(ob, [geo.prism("k", soft(notch(0.0), (1.6,) * 12, 2), "x", 230, 250, None), geo.prism("k", eject(1.0), "x", 230, 250, None)])
    roof = block("bay_roof", -235.6, -224, 169.2, 283.8, 34, 36, m["case"])
    return [ob, roof, *grille(m)]


def notch(d):
    """Outline (y, z) of the opening round the disk slot, shrunk by d."""
    a, b, c, e = 167 + d, 265 - d, 195.5 + d, 235.5 - d
    z0, z1, z2, z3 = 32.3 + d, 42.3 + d, 52.4 - d, 57.0 - d
    return [(a, z1), (c, z1), (c, z0), (e, z0), (e, z1), (b, z1), (b, z2), (e, z2), (e, z3), (c, z3), (c, z2), (a, z2)]


def eject(d):
    p = [(240.6, 33.6), (254.0, 33.6), (258.2, 39.4), (245.0, 39.4)]
    return grow(p, d) if d else p


def control_strip(m):
    shape = [(118.2, 39.4), (157.2, 17.3), (157.0, 68.9), STRIP0]
    ob = bar("strip", soft(shape, (8, 8, 5, 4)), HW, m["case"], 2.5)
    inner = [(118.2, -20), (154.6, -20), (154.6, 65.8), (121.9, 58.9), (120.8, 40.9)]
    geo.cut(ob, [geo.prism("k", inner, "x", -235.5, 235.5, None)])
    geo.cut(ob, [slab(-233.4, 233.4, 150, 162, 0, 60)])  # the grooves' floor joins it to the block above this
    rows = []
    for s in (-9.0, -0.4, 19.7):
        x0, x1 = fkey_x(0, max(s, -0.4)), fkey_x(10, max(s, -0.4))
        rows.append([strip(x0, s, -7), strip(x1, s, -7), strip(x1, s, 8), strip(x0, s, 8)])
    geo.cut(ob, [geo.loft("k", rows, None)])
    lamp = [strip(x, s, n) for x, s, n in ((191.6, 10.8, 0), (201.0, 10.8, 0), (202.6, 12.6, 0), (193.2, 12.6, 0))]
    up = strip(0, 0, 1) - strip(0, 0, 0)
    geo.cut(ob, [geo.loft("k", [[p - up * 5 for p in lamp], [p + up * 3 for p in lamp]], None)])
    lens = geo.loft("drivelens", [[p - up * 5 for p in lamp], [p - up * 0.4 for p in lamp]], m["lens"])
    badge = [strip(x, s, 0) for x, s in ((121, 20.3), (213, 20.3), (223, 30.3), (131, 30.3))]
    geo.cut(ob, [geo.loft("k", [[p - up * 0.7 for p in badge], [p + up * 3 for p in badge]], None)])
    return [ob, lens]


MAIN = [(-223.6, 112), (-223.6, 34), (-200, 34), (-200, 14.2), (33.2, 14.2), (33.2, 34), (42, 34), (42, 53), (75, 53), (75, 112)]


def key_deck(m):
    a, b = deck(0, 0.6, 0), deck(0, 119.0, 0)
    c, d = deck(0, 119.2, -7.5), deck(0, 0, -7.5)
    prof = soft([(d.y, d.z), (c.y, c.z), (b.y, b.z), (a.y - 0.9, a.z)], (2.5, 2.5, 2.5, 4.8))
    ob = bar("deck", prof, HW, m["case"], 2.4)
    lo = [deck(0, 3.0, -30), deck(0, 122, -30), deck(0, 122, -2.5), deck(0, 3.0, -2.5)]
    geo.cut(ob, [geo.prism("k", [(p.y, p.z) for p in lo], "x", -HW + 2.5, HW - 2.5, None)])

    def well(pts):
        return geo.loft("k", [[deck(x, s, -20) for x, s in pts], [deck(x, s, 8) for x, s in pts]], None)

    r = lambda x0, x1, s0, s1: geo.rrect(x1 - x0, s1 - s0, 0.8, 1, (x0 + x1) / 2, (s0 + s1) / 2)  # noqa: E731
    lamp = [(-226.4, 12.6), (-216.4, 12.6), (-214.6, 14.6), (-224.6, 14.6)]
    geo.cut(ob, [well(MAIN), well(r(80.6, 139.4, 53, 112)), well(r(144.6, 222.8, 14.2, 112)), well(lamp)])
    lens = geo.loft("powerlens", [[deck(x, s, -5) for x, s in lamp], [deck(x, s, -0.4) for x, s in lamp]], m["lens"])
    return [ob, lens]


def lid(m):
    out = [*rear_block(m), *control_strip(m), *key_deck(m)]
    out.append(block("web", -235.4, 235.4, 114.5, 121.5, 50.5, 52.5, m["case"]))
    out.append(block("web", -235.4, 235.4, 154, 164, 62.5, 64.5, m["case"]))
    out += [block("web", *((233.4, 235.4) if s > 0 else (-235.4, -233.4)), 154, 164, 20, 63, m["case"]) for s in (-1, 1)]
    return out


# --- tray ---------------------------------------------------------------------------------

REAR = 291.5
PORTWALL = -225.0
FLOOR = ((3.0, 218.5, 36.5), (9.5, 226.5, 25.5), (15.0, 232.4, 9.0), (18.5, 233.0, 2.4))  # z, half width, front edge
SLOTS = ((-192, 64, 244.5, 217), (-194, 64, 154.5, 126), (-98, 21, 56.5, 27.5), (38, 24, 56.5, 27.5))  # first a, count, y range
# mouse and joystick bay: corners of its rim and of its roof, with their radii; the front edge is open
BAY_RIM = (((213.8, 105), 2), ((144.6, 105), 2), ((144.6, 57.3), 2), ((157, 57.3), 7.5), ((157, 28.7), 0), ((201.6, 28.7), 0), ((201.6, 57.3), 9.5), ((213.8, 57.3), 2))
BAY_TOP = (((209.3, 103.6), 2), ((149, 103.6), 2), ((149, 61), 2), ((160.7, 61), 8.5), ((160.7, 28.7), 0), ((197.9, 28.7), 0), ((197.9, 61), 9.2), ((209.3, 61), 2))
BAY_ROOF, SOCKETS = 28.0, (192.5, 160.5)  # height of the sheet metal, middles of the two sockets


def floor_loops(d):
    out = []
    for z, hw, y0 in (*FLOOR, (70, 233.0, 2.4)):
        a, b = y0 + d, REAR - d
        out.append(geo.xy(geo.rrect(2 * (hw - d), b - a, 2.0, 2, 0, (a + b) / 2), z))
    return out


def tray(m, wall=2.5):
    ob = geo.loft("tray", floor_loops(0), m["base"])
    inner = floor_loops(wall)
    for lp, dz in zip(inner, (wall, 2.0, 1.4, 0.5, 9), strict=True):
        for p in lp:
            p.z += dz
    geo.cut(ob, [geo.loft("k", inner, None)])
    geo.cut(ob, [geo.prism("k", [(-30, seam_z(-30) - 0.9), (117.6, seam_z(117.6) - 0.9), (117.6, 48.8), (320, 48.8), (320, 120), (-30, 120)], "x", -300, 300, None)])
    # lip under the seam, round the front and the sides
    pts = geo.rrect(2 * 237.4, 160, 2.5, 3, 0, 80 - 0.3)
    low = geo.rrect(2 * 233.5, 157, 2.5, 3, 0, 80.6)
    lip = geo.loft("lip", [geo.xy(low, lambda x, y: seam_z(y) - 6.2), geo.xy(pts, lambda x, y: seam_z(y) - 5.0), geo.xy(pts, lambda x, y: seam_z(y) - 0.7)], m["base"])
    geo.cut(lip, [slab(-300, 300, 117.7, 200, 0, 100)])
    geo.cut(lip, [slab(-231, 231, 4.4, 150, -10, 100)])
    line = geo.rrect(2 * 235.6, 160, 2.0, 2, 0, 81.5)
    seam = geo.loft("seam", [geo.xy(line, lambda x, y: seam_z(y) - 1.5), geo.xy(line, lambda x, y: seam_z(y) + 1.0)], m["seam"])
    geo.cut(seam, [slab(-300, 300, 117.7, 200, 0, 100)])
    geo.cut(seam, [slab(-233.5, 233.5, 3.6, 150, -10, 100)])
    holes(ob)
    return [ob, lip, seam]


def holes(ob):
    up = lambda pts, z1=12.0: geo.prism("k", pts, "z", -4, z1, None)  # noqa: E731
    cuts = []
    for a0, n, y1, y0 in SLOTS:
        for i in range(n):
            a = a0 + 5.6 * i
            p = [(-a, y1), (-a - 1.9, y1), (-a - 1.9 - (y1 - y0), y0), (-a - (y1 - y0), y0)]
            cuts.append(up(p))
    geo.cut(ob, cuts)
    sq = [(-157, 283), (-49.5, 273), (56, 254.5), (188, 261), (-228, 28), (-45.5, 17.5), (228, 28)]
    ro = [(-127.5, 271), (27.5, 259), (-199, 178), (-128, 178)]
    geo.cut(ob, [*(up(geo.rrect(6, 6, 1, 2, -a, y), 17) for a, y in sq), *(up(geo.rrect(5.6, 5.6, 2.7, 3, -a, y)) for a, y in ro)])
    geo.cut(ob, [geo.prism("k", geo.rrect(203, 53.5, 3, 3, 0, 184.4), "z", -2, 4.0, None)])
    geo.cut(ob, [up([(x, y) for x, y, _ in bay_outline()], 40)])
    geo.cut(ob, [slab(-260, PORTWALL, 171.7, 281.3, -5, 80)])
    geo.cut(ob, [slab(-230, -207, 172.4, 231, -5, 27), slab(229, 236, 165.8, 270.5, 27.2, 60)])  # right: the drive's front stands in it
    # rear panel windows, x as seen from the front
    y = lambda pts: geo.prism("k", pts, "y", 280, 300, None)  # noqa: E731
    win = [y(geo.rrect(x1 - x0, z1 - z0, 0.8, 1, (x0 + x1) / 2, (z0 + z1) / 2)) for x0, x1, z0, z1 in WINDOWS]
    win += [geo.cylinder("k", r, 280, 300, "y", None, (x, z), 28) for x, z, r in ((31, 23.8, 10.6), (-53, 20.8, 8.9))]
    win.append(y(geo.rrect(31.6, 22.6, 3.4, 3, -158, 33)))
    geo.cut(ob, win)


WINDOWS = ((169, 223.5, 12.4, 25.2), (100.5, 154.7, 12.1, 24.9), (48.8, 96.2, 13.2, 25.9), (-108.4, -79.4, 28.6, 37.2), (-197.2, -190, 12.9, 19.8))


def bay_arcs(corners):
    """The bay's outline as its corners, seven points each, from the right front round to the left front."""
    pts = soft([p for p, _ in corners], [max(r, 0.01) for _, r in corners], 6)
    return [pts[7 * i : 7 * i + 7] for i in (6, 7, 0, 1, 2, 3)]


def bay_low(y):
    """Height of the case's underside at the bay's front."""
    return 3.0 if y > 36.5 else 3 + (36.5 - y) * 0.59


def bay_outline():
    r, f = BAY_RIM[5][0], BAY_RIM[4][0]
    ends = [[(x, y, bay_low(y)) for y in ys] for x, ys in ((r[0], (r[1], 36.5, 43)), (f[0], (43, 36.5, f[1])))]
    return [*ends[0], *((x, y, 3.0) for arc in bay_arcs(BAY_RIM) for x, y in arc), *ends[1]]


def skin(name, rows, mat, skip=()):
    """Open sheet through equally long rows of points, smooth, looking into the bay."""
    n = len(rows[0])
    me = bpy.data.meshes.new(name)
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n - 1) if (j, i) not in skip]
    me.from_pydata([tuple(p) for r in rows for p in r], [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        if p.normal.dot(Vector((179, 74, p.center.z)) - p.center) < 0:
            p.flip()
    me.update()
    geo.shade(ob, math.radians(40))
    return ob


def recess(m):
    """Mouse and joystick bay under the right front corner: sloping walls, sheet-metal roof, a ramp
    in front, and two openings in the rear wall for the sockets (ports.side_ports)."""
    zm = 14.5
    rim = bay_outline()
    top = [p for arc in bay_arcs(BAY_TOP) for p in arc]
    xr, xl = BAY_TOP[5][0][0], BAY_TOP[4][0][0]
    top = [(xr, 43), *top, (xl, 43)]
    low = rim[2:-2]
    k = (zm - 3) / (BAY_ROOF - 3)
    mid = [(a[0] + (b[0] - a[0]) * k, 103.6 if a[1] > 104.9 else a[1] + (b[1] - a[1]) * k, zm) for a, b in zip(low, top, strict=True)]
    roof = [(x, y, BAY_ROOF) for x, y in top]
    rear = next(i for i in range(len(low) - 1) if low[i][0] - low[i + 1][0] > 50)
    walls = skin("recess", [low, mid, roof], m["base"], {(1, rear)})
    # what is left of the rear wall between the openings
    a, b, c, d = mid[rear], mid[rear + 1], roof[rear + 1], roof[rear]
    (r0, r1), (l0, l1) = ((x + 11.3, x - 11.3) for x in SOCKETS)
    y = 103.6
    panels = [[a, (r0, y, zm), (r0, y, BAY_ROOF), d], [(r1, y, zm), (l0, y, zm), (l0, y, BAY_ROOF), (r1, y, BAY_ROOF)], [(l1, y, zm), b, c, (l1, y, BAY_ROOF)]]
    out = [walls, quads("recess", panels, m["base"])]
    # the ramp and its two cheeks
    ramp = lambda y: 7.9 + (y - 28.7) * (18.5 - 7.9) / 14.3  # noqa: E731
    edge = []
    for row, x1 in ((rim[:3], xr), (rim[-3:], xl)):
        up = [(p[0] + (x1 - p[0]) * (ramp(p[1]) - p[2]) / 25, p[1], ramp(p[1])) for p in row]
        out.append(skin("recess", [row, up], m["base"]))
        edge.append(up)
    r, f = edge[0], edge[1][::-1]
    out.append(quads("recess", [[r[0], r[1], r[2], f[2], f[1], f[0]]], m["base"]))
    out.append(quads("recess", [[r[2], f[2], (xl, 43, BAY_ROOF), (xr, 43, BAY_ROOF)]], m["base"]))
    out.append(quads("galv", [roof], m["galv"]))
    for ob, want in ((out[1], (0, -1, 0)), (out[-3], (0, 0, -1)), (out[-2], (0, 1, 0)), (out[-1], (0, 0, -1))):
        for p in ob.data.polygons:
            if p.normal.dot(Vector(want)) < 0:
                p.flip()
    return out


def far_lines(m):
    """Bake helpers of the far version: a broad seam under the deck, and a sheet in the case colour
    just under the grooves, whose slots do not show from the front."""
    x = HW + 0.12
    run = [(-x, 117), (-x, -0.12), (x, -0.12), (x, 117)]
    seam = [[(*a, seam_z(a[1]) - 0.8), (*b, seam_z(b[1]) - 0.8), (*b, seam_z(b[1]) + 0.8), (*a, seam_z(a[1]) + 0.8)] for a, b in zip(run, run[1:], strict=False)]
    sheet = [[(-FIELD[1], a, 67.4), (FIELD[1], a, 67.4), (FIELD[1], b, 67.4), (-FIELD[1], b, 67.4)] for a, b in ((FIELD[0], 287.0),)]
    return [quads("line", seam, m["seam"]), quads("line", sheet, m["case"])]


def port_wall(m):
    """The sunk wall of the MIDI and cartridge bay on the left, with its two side returns."""
    x0, x1 = PORTWALL - 0.05, PORTWALL + 2.5
    wall = block("port_wall", x0, x1, 171, 282, 3, 40, m["base"])
    geo.cut(wall, [slab(x0 - 5, x1 + 5, 172.4, 231, -2, 27.3)])
    geo.cut(wall, [slab(x0 - 5, x1 + 5, 165, 174, -2, 9.2)])
    geo.cut(wall, [geo.cylinder("k", 8.9, x0 - 5, x1 + 5, "x", None, (y, 26.5), 28) for y in (244.4, 268.2)])
    edge = [(-232.8, 18.0), (-232.2, 15.2), (-226.3, 9.8), (-224, 8.3), (-224, 48.7), (-232.7, 48.7)]
    high = [(-232.8, 18.0), (-232.2, 15.4), (-226.3, 11.6), (-224, 11.0), *edge[4:]]
    sides = [geo.prism("return", p, "y", a, b, m["base"]) for p, a, b in ((high, 169.2, 171.8), (edge, 281.2, 283.8))]
    # below the MIDI pair the floor runs level out to the wall
    geo.cut(wall, [slab(x0 - 5, x1 + 5, 229, 290, -2, 9.4)])
    foot = geo.prism("port_foot", [(x0, 3.0), (-218.6, 3.0), (-218.6, 9.4), (x0, 9.4)], "y", 231, 282, m["base"])
    return [wall, foot, *sides]
