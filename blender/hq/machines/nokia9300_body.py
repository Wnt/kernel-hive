"""Shapes of the Nokia 9300 itself, all in the frame of the closed phone (nokia9300_layout.py)."""

import math

import geo
import pipeline as pl
from machines import nokia9300_layout as lay

try:
    import bmesh
    from mathutils import Vector
except ImportError:
    bmesh = Vector = None

PART = lay.PART


def skin(ob, arts, top="plain", up=1, walls=False):
    """Paint of the skin atlas: faces that look along z (`up` = 1 or -1) see the patch `top` from above, the others
    plain paint at true scale. `walls` unrolls the patch down the sides as well, for the two-tone cover."""
    me = ob.data
    uv = pl.layer(me, "art").data
    u0, v0, u1, v1 = arts[top]
    p0, q0, p1, q1 = arts["plain"]

    def plain(a, b):
        return p0 + (p1 - p0) * min(max(a + 66.5, 0.1), 132.9) / 133, q0 + (q1 - q0) * min(max(b + 52.5, 0.1), 52.9) / 53

    for f in me.polygons:
        n = f.normal
        flat = n.z * up > 0.25 or (walls and n.z > -0.3)
        for li in f.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            if walls and abs(n.z) < 0.995 and f.center.x < -40:  # all silver there: paint at true scale round the corners
                uv[li].uv = plain((c.y - c.x) if f.center.y < -25 else (c.y + c.x + 84), c.z + fold(c.z)[0] - 50)
            elif top != "plain" and flat:
                x, y = c.x, c.y
                q = math.hypot(n.x, n.y)
                if walls and q > 0.02:  # the paint runs out to the rim and is folded back down the wall, so that it does not smear
                    a, b = fold(c.z)
                    if abs(n.x) > 0.3 * q:  # along x only round the ends: the colours part in straight lines there
                        x -= math.copysign(b - a, n.x)
                    else:
                        y -= math.copysign(b - a, n.y)
                x, y = min(max(x, -65.6), 65.6), min(max(y, -51.6), -0.2)
                uv[li].uv = (u0 + (u1 - u0) * (x + 66.5) / 133, v0 + (v1 - v0) * (y + 52.5) / 53)
            elif abs(n.z) > 0.6:
                uv[li].uv = plain(c.x, c.y * 0.93 - 3.2)
            elif abs(n.x) > abs(n.y):
                uv[li].uv = plain(c.y, c.z - 26)
            else:
                uv[li].uv = plain(c.x, c.z - 26)
    return ob


COVER = [(3.0, 15.62, 1.2), (0.12, 15.62, 1.2), (0.0, 15.78, 1.4), (0.0, 17.0, 2.6), (0.18, 18.2, 1.4), (0.7, 19.35, 0.3), (1.55, 20.2, 1.45), (2.7, 20.7, 2.7),
         (4.1, 20.93, 4.1), (5.6, lay.T, 5.6)]  # inset, height, and the inset whose paint it shows  # fmt: skip


def fold(z):
    i, _, p = min(COVER[1:], key=lambda q: abs(q[1] - z))
    return i, p


def dim(ob, mat, test):
    """Faces that pass `test` become `mat`: the dark inside of a seam."""
    ob.data.materials.append(mat)
    for f in ob.data.polygons:
        if test(f):
            f.material_index = len(ob.data.materials) - 1


def ring(i, z, seg=9, n=10):
    pts = geo.rrect_n(lay.L - 2 * i, lay.W - 2 * i, [max(q - i, 0.6 + 0.1 * (6 - i)) for q in (8.6, 6.8, 6.8, 8.6)], seg, n, 0, lay.CY)
    return [Vector((*lay.bow(x, y), z)) for x, y in pts]


def plate(name, pts, z0, z1, mat, r=0.0):
    ob = geo.loft(name, [geo.xy(pts, z0), geo.xy(pts, z1)], mat)
    if r:
        geo.bevel(ob, r, 2, 40)
    return ob


def key(name, pts, z0, z1, mat, edge=0.3, dark=None):
    """Keycap with a rounded shoulder; `z1` over `z0`, either way up."""
    s = 1 if z1 > z0 else -1
    loops = [geo.xy(pts, z0), geo.xy(pts, z1 - s * edge), geo.xy(lay.inset(pts, edge * 0.35), z1 - s * edge * 0.3), geo.xy(lay.inset(pts, edge), z1)]
    ob = geo.loft(name, loops, mat, cap0=False)
    if dark:  # the cap is painted on top only; its sides are the dark mat
        ob.data.materials.append(dark)
        for f in ob.data.polygons[: len(pts)]:
            f.material_index = 1
    return ob


def turned(name, prof, y, z, mat, n=28, grow=0.0, ends=0.0):
    """Turned part along x through (y, z): prof is (x, radius)."""
    pr = [(x, r + grow) for x, r in prof]
    if ends:
        pr[0], pr[-1] = (pr[0][0] - ends, pr[0][1]), (pr[-1][0] + ends, pr[-1][1])
    loops = [[Vector((x, y + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n))) for k in range(n)] for x, r in pr]
    return geo.loft(name, loops, mat)


def disc(name, prof, x, y, mat, n=40, cap0=True, cap1=True):
    """Turned part standing on the face: prof is (radius, z)."""
    loops = [[Vector((x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in prof]
    return geo.loft(name, loops, mat, cap0, cap1)


def pod_cutters():
    out = []
    for a, b in (("right_in", "right_out"), ("left_out", "left_in")):
        out.append(turned("c", [*lay.PODS[a], *lay.PODS[b]], 0, PART, None, 20, 0.22, 0.25))
    x0, x1, r = lay.TUBE
    out.append(turned("c", [(x0 - 0.5, r), (x1, r)], 0, PART, None, 16, 0.2, 0.2))
    out.append(geo.box("c", (30, 2.6, 2.4), (9.2, 0, PART - 1.2), None, 0))
    return out


def carve(ob, m):
    for c in pod_cutters():
        geo.cut(ob, [c], m["void"])


def mark(m, arts, name, h, at, right, up, mat="bits"):
    rect, asp = arts[name]
    return geo.decal("p_" + name, h * asp, h, at, right, up, m[mat], rect)


def print_logo(ob, arts, at, h):
    """The name in the paint of the frame's own face: a decal on top would shade the face round it in the AO bake."""
    (u0, v0, u1, v1), asp = arts["logo"]
    hw, hh = h * asp / 2, h / 2
    bm = bmesh.new()
    bm.from_mesh(ob.data)

    def face_on(f):
        return f.normal.z < -0.99 and abs(f.calc_center_median().z - low) < 0.05

    low = min(v.co.z for v in bm.verts)
    for i, d in ((0, -hw), (0, hw), (1, -hh), (1, hh)):
        co, no = Vector((*at, 0)), Vector((0, 0, 0))
        co[i] += d
        no[i] = 1
        faces = [f for f in bm.faces if face_on(f)]
        geom = {e for f in faces for e in (*f.verts, *f.edges, f)}
        bmesh.ops.bisect_plane(bm, geom=list(geom), plane_co=co, plane_no=no, dist=1e-5)
    uv = bm.loops.layers.uv["art"]
    for f in bm.faces:
        if face_on(f) and all(abs(v.co.x - at[0]) < hw + 1e-3 and abs(v.co.y - at[1]) < hh + 1e-3 for v in f.verts):
            for lp in f.loops:  # seen from below: right is +x, up is -y
                lp[uv].uv = (u0 + (u1 - u0) * ((lp.vert.co.x - at[0]) / hw + 1) / 2, v0 + (v1 - v0) * (1 - (lp.vert.co.y - at[1]) / hh) / 2)
    bm.to_mesh(ob.data)
    bm.free()


# --- lid ------------------------------------------------------------------------------------------


def lid(m, arts, case):
    out = []
    z = lay.T
    # cover (named caps_: build.py must leave its normals alone, area weights would dent the corners): walls, then the rolled edge up to the flat face
    cover = geo.loft("caps_cover", [ring(i, q) for i, q, _ in COVER], m["skin"])
    wells = [plate("c", w, z - 1.25, z + 1, None) for w in lay.phone_wells()]
    wells.append(plate("c", lay.ccw([lay.outer(*p) for p in lay.NAVPLATE]), z - 1.6, z + 1, None))
    for c in wells:
        geo.cut(cover, [c], m["void"])
    px, py = lay.POWER
    geo.cut(cover, [geo.cylinder("c", 2.55, z - 1, z + 1, "z", None, (px, py), 28)], m["void"])
    ex, ey = lay.EAR
    geo.cut(cover, [plate("c", geo.rrect(1.75, 10.3, 0.35, 2, ex, ey), z - 0.28, z + 1, None)])
    for q in lay.EARHOLES:
        geo.cut(cover, [geo.cylinder("c", 0.52, z - 2, z + 1, "z", None, lay.outer(q, 88), 12)], m["void"])
    skin(cover, arts, "front", walls=True)
    dim(cover, m["void"], lambda f: f.center.z < 15.75 and f.normal.z < -0.3)
    out.append(cover)
    for name, pts in lay.phone_keys().items():
        out.append(skin(key("keycap", pts, z - 1.2, z + 0.42, m["skin"], 0.32, m["void"]), arts, "front"))
    for q in (322.5, 386.5):  # ridges on the 5
        x, y = lay.outer(q, 587)
        out.append(skin(geo.box("ridge", (5.6, 0.36, 0.24), (x, y, z + 0.38), m["skin"], 0.11, 2), arts))
    out += navigation(m, arts)
    out.append(disc("power", [(2.35, z - 0.95), (2.35, z + 0.05), (2.2, z + 0.2), (1.95, z + 0.24), (1.8, z + 0.1)], px, py, m["chrome"], 32, False))
    out.append(mark(m, arts, "power", 3.5, (px, py, z + 0.13), (0, -1, 0), (1, 0, 0)))
    (cx, cy), side = lay.LCD
    out.append(mark(m, arts, "idle", side - 0.4, (cx, cy, z + 0.02), (0, -1, 0), (1, 0, 0), "lcd"))

    # inner frame with the wide screen
    s = PART + 0.06
    frame = geo.loft("frame", [ring(i, q) for i, q in ((2.0, 15.7), (0.22, 15.7), (0.05, 15.5), (0.05, s + 0.2), (0.1, s + 0.06), (0.24, s))], m["skin"])
    gx, gy = lay.GLASS
    hw, hh = lay.HOLE
    geo.cut(frame, [geo.box("c", (hw, hh, 1.6), (gx, gy, s - 1), None, 0)], m["black"])
    for i in range(4):
        geo.cut(frame, [plate("c", lay.inset(lay.command_key(i), -0.22), s - 1, s + 0.8, None)], m["void"])
        out.append(skin(key("command", lay.command_key(i), s + 0.75, s - 0.16, m["skin"], 0.22, m["void"]), arts, up=-1))
    carve(frame, m)
    skin(frame, arts, up=-1)
    dim(frame, m["void"], lambda f: f.center.z > 15.4 and f.normal.z > 0.3)
    out.append(frame)
    # dark behind the hairline between the halves when shut
    out.append(geo.loft("caps_seam", [ring(0.06, q) for q in (s + 0.05, PART - 0.018)], m["void"], False, False))
    out += ledge(m, arts, s)
    print_logo(frame, arts, (2.0, -5.35), 4.0)
    # the glass is made upright and laid face down
    glass, edge = geo.crt_glass(hw + 0.6, hh + 0.6, 0, 0, 0, lay.ACTIVE, m["screen"], m["edge"])
    for ob in (glass, edge):
        geo.move(ob, (gx, gy, s + 0.55), (90, 0, 0))
    out.append(edge)
    if case:  # the shared exporter leaves the glass where it is, so the opened file carries it as part of the lid
        out.append(glass)
        glass = None
    # tab at the connector end
    out.append(skin(geo.box("tab", (0.8, 15.6, 1.9), (-65.55, -28.6, PART + 0.35), m["skin"], 0.2, 2), arts))
    for n in ("right_out", "left_out"):
        out.append(skin(turned("pod", lay.PODS[n], 0, PART, m["skin"]), arts))
    # brackets that carry the outer halves of the hinge
    out.append(skin(geo.box("bracket", (12.5, 2.6, 2.4), (43.8, -2.3, PART + 1.5), m["skin"], 0.5, 2), arts))
    out.append(skin(geo.box("bracket", (8.5, 2.6, 2.2), (-46.6, -2.3, PART + 1.3), m["skin"], 0.5, 2), arts))
    return out, glass


def ledge(m, arts, s):
    """Fine step along the front edge of the screen frame, and the two short ones in its corners at the hinge."""
    main = []
    for i in range(41):
        x = -60.5 + 121 * i / 40
        main.append((x, lay.bow(x, -51.4)[1] + 4.0 + 1.9 * max(0.0, (abs(x) - 52) / 8.5) ** 2 * (1 if x > 0 else -0.2)))
    right = lay.smooth([(65.0, -8.6), (62.6, -7.6), (60.0, -6.8), (56.6, -6.3)], 4)
    left = lay.smooth([(-52.0, -6.2), (-56.5, -6.6), (-60.0, -7.6), (-63.6, -9.4)], 4)
    out = []
    for path in (main, right[::-1], left[::-1]):
        bm = bmesh.new()
        rows = []
        for i, (x, y) in enumerate(path):
            k = min(1.0, 0.15 + 4 * min(i, len(path) - 1 - i) / len(path))  # runs out at both ends
            rows.append([bm.verts.new((x, y + d * (0.4 + 0.6 * k), s + h * k - 0.002)) for d, h in ((0.34, 0), (0.12, -0.14), (-0.12, -0.15), (-0.5, 0))])
        for a, b in zip(rows, rows[1:], strict=False):
            for k in range(3):
                bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        ob = geo._link("ledge", bm, m["skin"])
        if sum(p.normal.z for p in ob.data.polygons) > 0:
            ob.data.flip_normals()
        out.append(skin(ob, arts, up=-1))
    return out


def navigation(m, arts):
    z = lay.T
    nx, ny = lay.NAV
    pts = lay.ccw(lay.inset(lay.ccw([lay.outer(*p) for p in lay.NAVPLATE]), 0.12))
    # facetted chrome plate that falls from its corners towards the ring
    fine = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        fine += [(p[0] + (q[0] - p[0]) * k / 4, p[1] + (q[1] - p[1]) * k / 4) for k in range(4)]

    def circle(r, zz):
        out = []
        for x, y in fine:
            a = math.atan2(y - ny, x - nx)
            out.append(Vector((nx + r * math.cos(a), ny + r * math.sin(a), zz)))
        return out

    dish = geo.loft("navplate", [geo.xy(fine, z - 1.5), geo.xy(fine, z + 0.12), geo.xy(lay.inset(fine, 0.18), z + 0.26), circle(8.05, z - 0.45), circle(7.75, z - 0.5), circle(7.7, z - 1.3)], m["satin"], False, True)
    out = [dish, disc("gap", [(7.72, z - 1.0), (6.9, z - 0.95)], nx, ny, m["void"], 40)]
    out.append(disc("navring", [(7.35, z - 1.2), (7.35, z + 0.35), (7.1, z + 0.6), (6.7, z + 0.68), (4.9, z + 0.55), (4.65, z + 0.42)], nx, ny, m["skin"], 48, False, False))
    skin(out[-1], arts)
    out.append(disc("navgroove", [(4.65, z + 0.42), (3.6, z + 0.28), (3.35, z - 0.4)], nx, ny, m["satin"], 48, False, True))
    out.append(disc("navball", [(3.2, z - 0.35), (3.2, z + 0.5), (3.02, z + 0.95), (2.55, z + 1.35), (1.8, z + 1.62), (0.9, z + 1.75), (0.25, z + 1.78)], nx, ny, m["chrome"], 32, False))
    for i in range(4):
        a = i * math.pi / 2
        w = [(nx + r * math.cos(a + t), ny + r * math.sin(a + t)) for r, t in ((4.45, -0.17), (4.45, 0.0), (4.45, 0.17), (3.85, 0.12), (3.75, 0.0), (3.85, -0.12))]
        out.append(plate("tick", lay.ccw(w), z + 0.33, z + 0.42, m["void"]))
    return out


# --- base -----------------------------------------------------------------------------------------


def door_outline(grow=0.0, y1=1.0):
    x0, x1, front = lay.DOOR
    top = [lay.bow(x, front + 0.0) for x in [x0 + (x1 - x0) * i / 12 for i in range(13)]]
    top = [(x, y) for (_, y), x in zip(top, [x0 + (x1 - x0) * i / 12 for i in range(13)], strict=True)]
    pts = [*top, (x1, y1), (x0, y1)]
    return lay.rounded(lay.ccw(lay.inset(lay.ccw(pts), -grow)), [1.2, *[0.0] * 11, 1.2, 0.01, 0.01], 3)


def base(m, arts):
    """Returns (parts that stay, battery cover parts)."""
    tray = geo.loft("tray", [ring(i, q) for i, q in (
        (4.6, 0.0), (3.0, 0.22), (1.75, 0.85), (0.8, 1.9), (0.22, 3.3), (0.0, 4.8), (0.0, 11.97), (0.02, 11.98), (1.25, 11.98), (1.4, 11.84), (1.4, 9.4))], m["skin"])  # fmt: skip
    # battery cover: sawn out of the same shell, so its curved hinge edge continues the case
    body, door = geo.part(tray, plate("s", door_outline(), -1, 1.6, None), m["inner"])
    geo.cut(body, [plate("c", door_outline(0.19), -1, 1.72, None)], m["inner"])
    x0, x1, front = lay.DOOR

    def sawn(c):  # the wall left by the saw, and nothing of the outer skin
        return c.z > 0.02 and (x0 - 0.25 < c.x < x0 + 1 or x1 - 1 < c.x < x1 + 0.25 or c.y < -40) and abs(c.x) < 56 and front - 0.6 < c.y < -0.6

    dim(body, m["void"], lambda f: f.center.z < 1.72 and sawn(f.center))
    bx, by = -1.8, -39.6
    # the release sits in a shallow dish
    geo.cut(door, [geo.loft("c", [geo.xy(geo.rrect(12.6 - i, 5.6 - i, 1.2, 3, bx, by), q) for i, q in ((0, -1), (0, -0.01), (2.6, 0.24))], None)])
    geo.cut(door, [plate("c", geo.rrect(7.3, 2.5, 0.75, 3, bx, by), -1, 3, None)], m["void"])
    # battery well, card bay and the bar with the catches
    w0, w1 = lay.WELL
    geo.cut(body, [plate("c", geo.rrect(w1 - w0, 41.2, 0.8, 2, (w0 + w1) / 2, -23.2), -1, 7.2, None)], m["inner"])
    geo.cut(body, [plate("c", geo.rrect(57.2, 41.0, 0.8, 2, -25.0, -23.2), -1, 3.4, None)], m["inner"])
    for y in (-37.5, -20.5, -10.5):
        geo.cut(body, [geo.box("c", (1.6, 4.0, 4), (45.0, y, -1), None, 0)], m["void"])
    out = [body]
    stay(m, arts, out, bx, by)
    carve(body, m)
    # connector end, handles and slots
    sockets(m, arts, body, out)
    for i, (w, zz) in enumerate(((5.0, 5.0), (2.6, 3.3))):
        c = geo.box("c", (w, 2.4, 0.95), (0, 0, -0.47), None, 0.4, 2)
        geo.move(c, (52.6 + i * 1.6, -0.6, zz), (0, 14, 0))
        geo.cut(body, [c], m["void"])
    c = geo.prism("c", [(-60.0, 4.4), (-54.6, 4.9), (-53.2, 5.7), (-54.6, 6.6), (-60.0, 7.0)], "y", -60, -46.6, None)
    geo.cut(body, [c], m["void"])
    # infrared window along the lower front edge
    arch = [(-16.4, -1), (11.9, -1), (11.9, 0.6), (8.6, 3.5), (6.9, 4.1), (-11.4, 4.1), (-13.1, 3.5), (-16.4, 0.6)]
    body, ir = geo.part(body, geo.prism("s", arch, "y", -60, -47.6, None))
    out[0] = body
    ir.data.materials.clear()
    ir.data.materials.append(m["gloss"])
    geo.shade(ir)
    out.append(ir)
    skin(body, arts, up=-1)
    deck(m, arts, out)
    for n in ("right_in", "left_in"):
        out.append(skin(turned("pod", lay.PODS[n], 0, PART, m["skin"]), arts))
    x0, x1, r = lay.TUBE
    out.append(skin(turned("tube", [(x0, r), (x1 - 0.2, r), (x1, r - 0.2)], 0, PART, m["skin"], 24), arts))
    for y, zz in ((0.25, PART - 0.5), (-0.35, PART + 0.5)):
        out.append(skin(turned("rod", [(x1 + 0.1, 0.55), (23.6, 0.55)], y, zz, m["skin"], 10), arts))
    out.append(skin(geo.box("bracket", (11.0, 2.6, 2.4), (32.6, -2.3, PART - 3.9), m["skin"], 0.5, 2), arts))
    out.append(skin(geo.box("bracket", (10.5, 2.6, 2.2), (-36.0, -2.3, PART - 3.5), m["skin"], 0.5, 2), arts))

    skin(door, arts, up=-1)
    lid_ = [door]
    # badge: its letters read across the phone with the earpiece end up
    lid_.append(plate("groove", geo.rrect(3.95, 17.2, 1.1, 5, 40.8, -23.0), 0.4, -0.012, m["void"]))
    lid_.append(skin(plate("badge", geo.rrect(3.55, 16.8, 0.9, 5, 40.8, -23.0), 0.4, -0.05, m["skin"]), arts, up=-1))
    lid_.append(mark(m, arts, "badge", 2.9, (40.8, -23.0, -0.06), (0, 1, 0), (1, 0, 0)))
    for x, y in ((-54.0, -38), (-54.0, -8), (47.0, -38), (47.0, -8)):  # locking tongues
        lid_.append(geo.box("tongue", (1.2, 3.4, 0.7), (x, y, 1.6), m["inner"], 0.2, 1))
    return out, lid_


def stay(m, arts, out, bx, by):
    """What the battery cover hides: release catch, label, card plate, contacts; and the foot rails outside it."""
    out.append(skin(key("release", geo.rrect(6.7, 1.9, 0.55, 3, bx, by), 2.4, 0.06, m["skin"], 0.22, m["void"]), arts, up=-1))
    out.append(plate("catch_top", geo.rrect(8.6, 3.4, 0.4, 2, bx, by), 1.75, 2.35, m["void"]))
    out.append(geo.loft("door_gap", [geo.xy(door_outline(q, -1.0), 1.7) for q in (0.18, -0.3)], m["void"], False, False))
    out.append(geo.box("catch", (8.6, 6.2, 1.1), (bx, -41.0, 2.3), m["band"], 0.25, 2))
    out.append(mark(m, arts, "label", 33.0, (24.8, -23.2, 7.18), (0, 1, 0), (1, 0, 0)))
    out.append(mark(m, arts, "simplate", 56.4, (-25.0, -23.2, 3.38), (0, 1, 0), (1, 0, 0)))
    for y in (-15.6, -12.9, -10.2):
        out.append(geo.box("contact", (2.4, 1.2, 0.35), (4.9, y, 5.2), m["gold"], 0.12, 1))
    for x, y0, y1 in ((50.2, -40.5, -8.3), (-56.7, -39.5, -8.0)):
        out.append(geo.box("fill_groove", (2.0, y1 - y0 + 1.0, 0.7), (x, (y0 + y1) / 2, -0.02), m["void"], 0.3, 2))
        out.append(geo.box("rail", (1.05, y1 - y0, 0.8), (x, (y0 + y1) / 2, -0.16), m["rubber"], 0.35, 2))
        out.append(skin(geo.box("endcap", (2.1, 6.2, 1.0), (x, -4.7, -0.28), m["skin"], 0.35, 2), arts, up=-1))
        out.append(skin(geo.box("endcap", (2.0, 3.6, 0.9), (x, y0 - 2.3, -0.28), m["skin"], 0.4, 2), arts, up=-1))


def sockets(m, arts, body, out):
    x = -65.2
    y0, y1, z0, z1 = -40.1, -16.8, 4.5, 9.0
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    geo.cut(body, [geo.box("c", (12, y1 - y0, z1 - z0), (-66.4, cy, z0), None, 0.5, 2)], m["void"])
    # steel collar and the tongue with its contacts
    shell = [[Vector((xx, *p)) for p in geo.rrect(y1 - y0 - i, z1 - z0 - i, 0.45, 2, cy, cz)] for xx, i in ((x + 3.6, 0.1), (x + 0.6, 0.1), (x + 0.6, 0.6), (x + 3.6, 0.6))]
    out.append(geo.loft("collar", shell, m["collar"], False, False, closed=True))
    out.append(mark(m, arts, "popport", 3.9, (x + 3.3, cy, cz), (0, -1, 0), (0, 0, 1)))
    out.append(geo.box("tongue", (2.2, 16.0, 1.1), (x + 2.2, cy, cz - 0.6), m["black"], 0.15, 1))
    for i in range(14):
        out.append(geo.box("contact", (1.7, 0.45, 0.1), (x + 2.3, cy - 7.1 + i * 1.09, cz + 0.46), m["gold"], 0))
    # round charger socket in its own block
    jy, jz = JACK
    geo.cut(body, [geo.box("c", (8, 6.3, 6.9), (-65.1, jy, jz - 3.45), None, 0)], m["void"])
    block = geo.box("jack", (4.4, 6.0, 6.6), (-63.35, jy, jz - 3.3), m["skin"], 0.25, 2)
    geo.cut(block, [geo.cylinder("c", 1.78, -70, -61.6, "x", None, (jy, jz), 24)], m["void"])
    out.append(skin(block, arts))
    out.append(geo.cylinder("pin", 0.5, -65.0, -61.4, "x", m["pin"], (jy, jz), 12))


JACK = (-12.9, 5.4)


def deck(m, arts, out):
    s = PART - 0.2
    top = geo.loft("deck", [ring(i, q) for i, q in ((1.52, 9.5), (1.52, s - 0.22), (1.6, s - 0.06), (1.78, s))], m["skin"], False)
    geo.cut(top, [plate("c", lay.board_well(), s - 1.35, s + 1, None)], m["void"])
    sx, sy = lay.STICK
    for x, y in lay.SLOTS:
        geo.cut(top, [plate("c", geo.rrect(7.0, 1.35, 0.6, 3, x, y), s - 0.9, s + 1, None)], m["void"])
    # shallow dish round the joystick
    dish = geo.loft("c", [geo.xy(geo.rrect(15.8 - i, 12.4 - i, 2.0, 3, sx - 0.2, sy - 0.1), q) for i, q in ((7.0, s - 0.75), (0, s + 0.02), (0, s + 1))], None)
    geo.cut(top, [dish])
    geo.cut(top, [plate("c", geo.rrect(8.9, 8.9, 2.4, 4, sx, sy), s - 1.5, s + 1, None)], m["ring"])
    geo.cut(top, [geo.box("c", (13.0, 3.6, 3), (6.3, -50.6, s - 1.2), None, 0)], m["void"])
    carve(top, m)
    out.append(skin(top, arts, "deck"))
    out.append(skin(geo.box("latch", (12.5, 1.25, 1.1), (6.3, -49.42, s - 1.0), m["skin"], 0.2, 2), arts))
    # at the connector end the deck reaches the edge between two notches
    lug = [lay.bow(-64.7, y) for y in (-38.5, -34, -29, -24, -19, -14, -10.5)]
    out.append(skin(plate("lug", lay.ccw([*lug, (-63.9, -10.5), (-63.9, -38.5)]), 9.5, PART - 0.024, m["skin"]), arts))
    for ent in lay.board():
        out.append(skin(key("keytop", lay.board_key(ent), s - 1.3, s + 0.13, m["skin"], 0.22, m["void"]), arts, "deck"))
        if ent[0] in "FJ" and len(ent[0]) == 1:
            out.append(skin(geo.box("ridge", (6.4, 0.26, 0.2), ((ent[1] + ent[2]) / 2, -ent[3] - 1.0, s + 0.02), m["skin"], 0.09, 1), arts))
    prof = [(3.2, s - 1.45), (3.15, s - 0.7), (2.9, s - 0.2), (2.6, s - 0.06), (2.35, s - 0.18), (2.1, s - 0.06), (1.8, s - 0.18), (1.5, s - 0.06), (1.15, s - 0.2), (0.85, s - 0.1), (0.3, s - 0.06)]
    out.append(disc("stick", prof, sx, sy, m["stick"], 36, False))
