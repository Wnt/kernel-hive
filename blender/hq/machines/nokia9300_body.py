"""Shapes of the Nokia 9300 itself, all in the frame of the closed phone (nokia9300_layout.py)."""

import math

import geo
import pipeline as pl
from machines import nokia9300_layout as lay

SHADE_X, SHADE_Y = 12.8, -5.4  # where the dark paint of the cover ends on its walls

try:
    import bmesh
    from mathutils import Vector
except ImportError:
    bmesh = Vector = None

PART = lay.PART


def cuts(ob, xs=(), ys=()):
    """Extra edge lines across a mesh, so that a flat face can take a curve."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for i, at in [(0, q) for q in xs] + [(1, q) for q in ys]:
        co, no = Vector((0, 0, 0)), Vector((0, 0, 0))
        co[i], no[i] = at, 1
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co, plane_no=no, dist=1e-4)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


GRID_X = [-60, -52, -44, -36, -28, -20, -12, -4, 4, SHADE_X, 20, 28, 36, 44, 52, 60]
GRID_Y = [-45, -38, -32, -26, -20, -14, SHADE_Y]


def dome(ob):
    """The cover is built flat and then takes the curve of its seam and of its outer face."""
    lo, hi = COVER[1][1], lay.T
    for v in ob.data.vertices:
        x, y, z = v.co
        a, b = lay.seam(x, y) + 0.1, lay.crown(x, y)
        v.co.z = z + b - hi if z > hi - 1.8 and not ob.name.startswith("caps_cover") else a + (b - a) * (z - lo) / (hi - lo) if z < hi else z + b - hi
    ob.data.update()
    return ob


def raise_rim(ob):
    """Upper edge of the inner frame, up to the arched seam."""
    for v in ob.data.vertices:
        if v.co.z > 14.5:
            v.co.z += lay.seam(v.co.x, v.co.y) - 15.7
    ob.data.update()
    return ob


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
            if walls and n.z < 0.55 and f.center.x > SHADE_X and f.center.y < SHADE_Y:  # the dark paint ends in one clean edge on the walls
                a0, b0, a1, b1 = arts["dark"]
                w = c.y if abs(n.x) > abs(n.y) else c.x - 60
                uv[li].uv = a0 + (a1 - a0) * (min(max(w + 54, 0.2), 65.8) / 66), b0 + (b1 - b0) * min(max(c.z - 15.5, 0.2), 5.8) / 6
            elif walls and n.z < 0.55:
                uv[li].uv = plain((c.y - 40) if abs(n.x) > abs(n.y) else c.x, c.z - 26)
            elif walls and abs(n.z) < 0.995 and f.center.x < -40:  # all silver there: paint at true scale round the corners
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


def control(name, *obs):
    """What moves when one presses it: a node of its own in near.glb (see `controls` in nokia9300.py)."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def one_draw(ob, arts):
    """The dark sides of a key take a black patch of the skin, so that the whole key has one material."""
    dark = {i for i, x in enumerate(ob.data.materials) if x.name == "void"}
    if dark:
        u0, v0, u1, v1 = arts["night"]
        uv = ob.data.uv_layers["art"].data
        for f in ob.data.polygons:
            if f.material_index in dark:
                f.material_index = 0
                for li in f.loop_indices:
                    uv[li].uv = ((u0 + u1) / 2, (v0 + v1) / 2)
        for i in sorted(dark, reverse=True):
            ob.data.materials.pop(index=i)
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


def pod_cutters(names, tube):
    out = []
    for n in names:
        out.append(turned("c", lay.PODS[n], 0, PART, None, 20, 0.3, 0.2))
    x0, x1, r = lay.TUBE
    if tube:
        out.append(turned("c", [(x0 - 0.5, r), (x1 + 0.9, r)], 0, PART, None, 16, 0.3, 0.0))
    else:  # square notch at the tube's end
        out.append(geo.box("c", (0.9, 2 * r + 0.4, 2 * r + 0.4), (x1 + 0.45, 0, PART - r - 0.2), None, 0))
    return out


def carve(ob, m, names, tube):
    """Room in one half for the hinge pieces that belong to the other."""
    for c in pod_cutters(names, tube):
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
    cover = cuts(geo.loft("caps_cover", [ring(i, q) for i, q, _ in COVER], m["skin"]), GRID_X, GRID_Y)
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
    mid = lay.outer(lay.MID, 0)[1]
    for name, pts in lay.phone_keys().items():
        cap = key("keycap", pts, z - 1.2, z + 0.42, m["skin"], 0.28, m["void"])
        if name in "2580":  # both sides of the middle keys slope away
            cuts(cap, (), (mid - lay.CREASE, mid + lay.CREASE))
            for v in cap.data.vertices:
                if v.co.z > z:
                    v.co.z -= 0.24 * max(0.0, abs(v.co.y - mid) - lay.CREASE)
            geo.shade(cap, math.radians(9))
        out += control("cover_" + lay.COVER_ID.get(name, name), one_draw(skin(cap, arts, "front"), arts))
    for q in (354.5 - 24.6, 354.5 + 24.6):  # ridges on the 5
        x, y = lay.outer(q, 587)
        out += control("cover_5", skin(geo.box("ridge", (5.6, 0.36, 0.24), (x, y, z + 0.38), m["skin"], 0.11, 2), arts))
    out += navigation(m, arts)
    out += control("cover_power", disc("power", [(2.35, z - 0.95), (2.35, z + 0.05), (2.2, z + 0.2), (1.95, z + 0.24), (1.8, z + 0.1)], px, py, m["chrome"], 32, False))
    out += control("cover_power", mark(m, arts, "power", 3.5, (px, py, z + 0.13), (0, -1, 0), (1, 0, 0)))
    (cx, cy), side = lay.LCD
    out += control("screen_outer", cuts(mark(m, arts, "idle", side - 0.4, (cx, cy, z + 0.02), (0, -1, 0), (1, 0, 0), "lcd"), GRID_X, GRID_Y))
    for ob in out:
        dome(ob)

    # inner frame with the wide screen
    s = PART + 0.06
    frame = geo.loft("frame", [ring(i, q) for i, q in ((2.0, 15.7), (0.22, 15.7), (0.05, 15.5), (0.05, s + 0.2), (0.1, s + 0.06), (0.24, s))], m["skin"])
    gx, gy = lay.GLASS
    hw, hh = lay.HOLE
    raise_rim(cuts(frame, GRID_X, GRID_Y[:-1]))
    geo.cut(frame, [geo.box("c", (hw, hh, 1.6), (gx, gy, s - 1), None, 0)], m["black"])
    for i in range(4):
        geo.cut(frame, [plate("c", lay.inset(lay.command_key(i), -0.22), s - 1, s + 0.8, None)], m["void"])
        out += control(f"key_cba{i + 1}", one_draw(skin(key("command", lay.command_key(i), s + 0.75, s - 0.16, m["skin"], 0.22, m["void"]), arts, up=-1), arts))
    carve(frame, m, ("right_out", "left_out"), True)
    # insert at the connector end, right under the seam of the cover, and the joints at the outer tips of the hinge
    ey0, ey1, ez = -36.5, -20.0, 15.45
    geo.cut(frame, [geo.box("c", (3, ey1 - ey0, 4), (-66.4, (ey0 + ey1) / 2, ez), None, 0)], m["void"])
    insert = [(ey0 + 0.16, ez + 0.16), (ey1 - 0.16, ez + 0.16)]
    insert += [(ey1 - 0.16 + (ey0 - ey1 + 0.32) * i / 6, lay.seam(-66, ey1 + (ey0 - ey1) * i / 6) - 0.14) for i in range(7)]
    out.append(skin(geo.loft("insert", [[Vector((lay.bow(x, y)[0], y, q)) for y, q in insert] for x in (-65.93, -64.6)], m["skin"]), arts))
    for x in (55.9, -55.2):
        geo.cut(frame, [geo.box("c", (0.14, 0.9, 9), (x, -0.4, 11), None, 0)], m["void"])
    skin(frame, arts, up=-1)
    dim(frame, m["void"], lambda f: f.normal.z > 0.3 and f.center.z > 15.9)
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
    for n in ("right_in", "left_in"):  # the inner halves of the hinge grow out of this frame
        out.append(skin(turned("pod", lay.PODS[n], 0, PART, m["skin"]), arts))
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
    ring_at = len(out) - 1
    out.append(disc("navgroove", [(4.65, z + 0.42), (3.6, z + 0.28), (3.35, z - 0.4)], nx, ny, m["satin"], 48, False, True))
    out += control("cover_nav_select", disc("navball", [(3.2, z - 0.35), (3.2, z + 0.5), (3.02, z + 0.95), (2.55, z + 1.35), (1.8, z + 1.62), (0.9, z + 1.75), (0.25, z + 1.78)], nx, ny, m["chrome"], 32, False))
    for i in range(4):
        a = i * math.pi / 2
        w = [(nx + r * math.cos(a + t), ny + r * math.sin(a + t)) for r, t in ((4.45, -0.17), (4.45, 0.0), (4.45, 0.17), (3.85, 0.12), (3.75, 0.0), (3.85, -0.12))]
        out.append(plate("tick", lay.ccw(w), z + 0.33, z + 0.42, m["void"]))
    control("cover_nav", *(o for o in out[ring_at:] if "control" not in o))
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
    for y in (-39.0, -21.9, -11.7):
        geo.cut(body, [geo.box("c", (1.6, 4.4, 4), (45.0, y, -1), None, 0)], m["void"])
    geo.cut(body, [geo.cylinder("c", 4.2, -1, 2.9, "z", None, (40.6, -31.0), 28)], m["skin"])  # finger notch
    out = [body]
    stay(m, arts, out, bx, by)
    carve(body, m, ("right_in", "left_in"), False)
    # connector end, handles and slots
    sockets(m, arts, body, out)
    for i, (w, zz) in enumerate(((5.0, 4.4), (2.6, 3.0))):
        c = geo.box("c", (w, 2.4, 0.95), (0, 0, -0.47), None, 0.4, 2)
        geo.move(c, (54.0 + i * 1.8, -0.6, zz), (0, -20, 0))
        geo.cut(body, [c], m["void"])
    straps(m, body)
    # infrared window along the lower front edge
    arch = lay.rounded([(-16.6, -1), (11.9, -1), (11.5, 9.0), (-15.7, 9.0)], [0, 0, 4.6, 5.6], 8)
    body, ir = geo.part(body, geo.prism("s", arch, "y", -60, -47.6, None))
    out[0] = body
    ir.data.materials.clear()
    ir.data.materials.append(m["gloss"])
    geo.shade(ir)
    geo.move(ir, (0, 0.16, 0.05))  # a shallow step inside the opening
    out.append(ir)
    skin(body, arts, up=-1)
    deck(m, arts, out)
    for n in ("right_out", "left_out"):  # the outer halves and the tube grow out of this half
        out.append(skin(turned("pod", lay.PODS[n], 0, PART, m["skin"]), arts))
    x0, x1, r = lay.TUBE
    out.append(skin(turned("tube", [(x0, r), (x1 - 0.2, r), (x1, r - 0.2)], 0, PART, m["skin"], 24), arts))

    skin(door, arts, up=-1)
    lid_ = [door]
    # badge: its letters read across the phone with the earpiece end up
    lid_.append(plate("groove", geo.rrect(3.95, 17.2, 1.1, 5, 40.8, -23.0), 0.4, -0.012, m["void"]))
    lid_.append(skin(plate("badge", geo.rrect(3.55, 16.8, 0.9, 5, 40.8, -23.0), 0.4, -0.05, m["skin"]), arts, up=-1))
    lid_.append(mark(m, arts, "badge", 2.9, (40.8, -23.0, -0.06), (0, 1, 0), (1, 0, 0)))
    for x, y in ((-54.0, -38), (-54.0, -8), (47.0, -38), (47.0, -8)):  # locking tongues
        lid_.append(geo.box("tongue", (1.2, 3.4, 0.7), (x, y, 1.6), m["inner"], 0.2, 1))
    return out, lid_


LUG, TOE = 1.5, 0.6  # how far the end blocks of the foot rails stand out, at the hinge edge and in front


def stay(m, arts, out, bx, by):
    """What the battery cover hides: release catch, label, card plate, contacts; and the foot rails outside it."""
    out.append(skin(key("release", geo.rrect(6.7, 1.9, 0.55, 3, bx, by), 2.4, 0.06, m["skin"], 0.22, m["void"]), arts, up=-1))
    out.append(plate("catch_top", geo.rrect(8.6, 3.4, 0.4, 2, bx, by), 1.75, 2.35, m["void"]))
    out.append(geo.loft("door_gap", [geo.xy(door_outline(q, -1.0), 1.7) for q in (0.18, -0.3)], m["void"], False, False))
    out.append(geo.box("catch", (8.6, 6.2, 1.1), (bx, -41.0, 2.3), m["band"], 0.25, 2))
    out.append(mark(m, arts, "label", 33.0, (24.8, -23.2, 7.18), (0, 1, 0), (1, 0, 0)))
    out.append(mark(m, arts, "simplate", 56.4, (-25.0, -23.2, 3.38), (0, 1, 0), (1, 0, 0)))
    # three tapered springs on a black block at the edge of the card plate
    out.append(geo.box("contactblock", (1.9, 9.6, 3.4), (4.2, -12.9, 3.4), m["black"], 0.2, 1))
    for y in (-15.7, -12.9, -10.1):
        out.append(geo.prism("spring", [(4.8, 3.3), (5.4, 3.3), (7.3, 5.3), (5.2, 5.9), (4.8, 5.6)], "y", y - 0.6, y + 0.6, m["gold"], 0.12, 1))
    for r0, r1, y, mat in ((1.25, 1.0, -35.6, "band"), (0.8, 0.0, -5.6, "gold")):
        out.append(disc("boss", [(r0 + 0.12, 1.74), (r0, 1.6), (r1, 1.6), (max(0.35, r1 - 0.12), 1.74)], 45.3, y, m[mat], 20, False, r1 == 0.0))
    for x, y0, y1 in ((50.2, -40.5, -8.3), (-56.7, -39.5, -8.0)):
        out.append(geo.box("fill_groove", (2.0, y1 - y0 + 1.0, 0.7), (x, (y0 + y1) / 2, -0.02), m["void"], 0.3, 2))
        out.append(geo.box("rail", (1.2, y1 - y0, 1.0), (x, (y0 + y1) / 2, -0.42), m["rubber"], 0.38, 2))
        out.append(skin(geo.hull("endcap", [(x - 1.05, -7.8, -0.45), (x + 1.05, -7.8, -0.45), (x + 1.05, -1.5, -LUG), (x - 1.05, -1.5, -LUG)],
                                 [(x - 1.05, -7.8, 0.9), (x + 1.05, -7.8, 0.9), (x + 1.05, -1.5, 1.6), (x - 1.05, -1.5, 1.6)], m["skin"], 0.35, 2), arts, up=-1))  # fmt: skip
        out.append(skin(geo.box("endcap", (2.0, 3.6, 1.2), (x, y0 - 2.3, -TOE), m["skin"], 0.4, 2), arts, up=-1))


def straps(m, body):
    """Four openings for a strap at the connector end, two round each corner with a post between: flat on the post's side,
    round on the other, with a silver floor."""
    front, back = CORNERS
    for (cx, cy, r, s), end, side, zs in ((front, (14, 41), (58, -57.3), (5.5, 9.5)), (back, (42, 60), (74, -52.2), (5.0, 8.5))):
        # end face: along x
        y0, y1 = (cy + s * r * math.sin(math.radians(t)) for t in end)  # y1 is next to the post
        z0, z1 = 5.4, 10.9
        q = abs(y1 - y0) * 0.85
        pts = lay.rounded([(y1, z0), (y1, z1), (y0, z1), (y0, z0)], [0.3, 0.3, q, q], 6)
        floor = cx - r * math.cos(math.radians(sum(end) / 2)) + 1.7
        geo.cut(body, [geo.prism("c", pts, "x", -70, floor, None)], m["skin"])
        # long side: along y
        x0, x1 = cx - r * math.cos(math.radians(side[0])), side[1]
        z0, z1 = zs
        pts = lay.rounded([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], [0.3, 0.3, 1.8, 1.8], 6)
        wall = cy + s * r
        geo.cut(body, [geo.prism("c", pts, "y", wall + s * 3, wall - s * 1.9, None)], m["skin"])


CORNERS = ((-58.4, -41.4, 6.8, -1), (-57.3, -9.0, 8.6, 1))  # middle and radius of the corners at the connector end; side


def face_x(y):
    """Place of the connector end's surface at y, where it is upright."""
    return lay.bow(-66, y)[0]


def sockets(m, arts, body, out):
    y0, y1, z0, z1 = -40.0, -16.5, 6.5, 11.6
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    jy, jz = JACK
    # the skin steps down along a curved crease below the connector
    def crease(y):
        t = (y + 14.7) / -28.3
        return 2.3 + 3.9 * t * t * (1.7 - 0.7 * t)

    ys = [-14.7 - 28.3 * i / 12 for i in range(13)]
    outline = [(y, crease(y)) for y in ys] + [(y, 0.4) for y in ys[::-1]]
    geo.cut(body, [geo.loft("c", [[Vector((-70, y, q)) for y, q in outline], [Vector((face_x(y) + 0.24 * min(1, (i % 13 if i < 13 else 25 - i) / 3), y, q)) for i, (y, q) in enumerate(outline)]], None)], m["skin"])
    geo.cut(body, [geo.box("c", (12, y1 - y0, z1 - z0), (-68.2, cy, z0), None, 0)], m["void"])
    # joints of the plain plate over the charger socket, and round hole
    for size, at in (((1.0, 0.16, 9.6), (-65.8, -8.75, 2.5)), ((1.0, 7.7, 0.16), (-65.8, -12.7, 8.66)), ((1.0, 0.16, 6.2), (-65.8, -14.86, 2.5))):
        geo.cut(body, [geo.box("c", size, at, None, 0)], m["void"])
    geo.cut(body, [geo.cylinder("c", 0.7, -68, -62.5, "x", None, (-34.2, 1.75), 18)], m["void"])
    # thin bright frame, black plastic, thirteen contacts and one apart
    x = -65.35
    for name, d0, d1, e, mat in (("frame", 0, 2.6, 0, "satin"), ("lining", 0.35, 2.6, 0.45, "black")):
        shell = [[Vector((xx, *p)) for p in geo.rrect(y1 - y0 - 0.5 - i, z1 - z0 - 0.7 - i, 0.95 - i / 2, 4, cy, cz)] for xx, i in ((x + d1, e), (x + d0, e), (x + d0, e + 0.5), (x + d1, e + 0.5))]
        out.append(geo.loft(name, shell, m[mat], False, False, closed=True))
    out.append(geo.box("plastic", (1.2, y1 - y0 - 0.9, z1 - z0 - 1.0), (x + 1.9, cy, z0 + 0.5), m["black"], 0))
    low, high = z0 + 1.35, z0 + 3.25
    row = [-22.8 - 1.0833 * i for i in range(13)]
    for y in (*row, -18.4):
        out.append(geo.box("contact", (0.5, 0.56, high - low), (x + 1.2, y, low), m["gold"], 0.08, 1))
        if y == -18.4:
            for d in (-0.75, 0.75):
                out.append(geo.box("rib", (0.95, 0.28, 3.9), (x + 0.95, y + d, z0 + 0.7), m["black"], 0))
    for i in range(14):
        out.append(geo.box("rib", (0.95, 0.3, 3.9), (x + 0.95, -22.8 + 0.5417 - 1.0833 * i, z0 + 0.7), m["black"], 0))
    for y in (-20.8, -37.7):  # latch pockets with a small metal stub
        out.append(geo.box("pocket", (0.1, 1.9, 2.3), (x + 1.25, y, z0 + 1.9), m["void"], 0))
        out.append(geo.box("stub", (0.9, 1.0, 1.1), (x + 0.75, y, z0 + 3.0), m["sheet"], 0.1, 1))
    # round charger socket in its own block
    geo.cut(body, [geo.box("c", (8, 6.0, 6.3), (-65.9, jy, jz - 3.12), None, 0)], m["void"])
    block = geo.box("jack", (4.4, 5.76, 6.06), (-63.52, jy, jz - 3.0), m["skin"], 0.12, 2)
    geo.cut(block, [geo.cylinder("c", 1.95, -70, -61.7, "x", None, (jy, jz), 28)], m["void"])
    out.append(skin(block, arts))
    out.append(geo.cylinder("pin", 0.3, -63.4, -61.4, "x", m["pin"], (jy, jz), 10))


JACK = (-11.8, 5.6)


def deck(m, arts, out):
    s = PART - 0.2
    top = geo.loft("deck", [ring(i, q) for i, q in ((1.52, 9.5), (1.52, s - 0.22), (1.6, s - 0.06), (1.78, s))], m["skin"])
    geo.cut(top, [plate("c", lay.board_well(), s - 1.35, s + 1, None)], m["void"])
    sx, sy = lay.STICK
    for x, y in lay.SLOTS:
        geo.cut(top, [plate("c", geo.rrect(7.0, 1.35, 0.6, 3, x, y), s - 0.9, s + 1, None)], m["void"])
    # shallow dish round the joystick
    dish = geo.loft("c", [geo.xy(geo.rrect(15.8 - i, 12.4 - i, 2.0, 3, sx - 0.2, sy - 0.1), q) for i, q in ((7.0, s - 0.75), (0, s + 0.02), (0, s + 1))], None)
    geo.cut(top, [dish])
    geo.cut(top, [plate("c", geo.rrect(8.9, 8.9, 2.4, 4, sx, sy), s - 1.5, s + 1, None)], m["ring"])
    geo.cut(top, [geo.box("c", (13.4, 3.6, 3), (4.8, -50.6, s - 1.2), None, 0)], m["void"])
    geo.cut(top, [geo.box("c", (3.4, 23.4, 2.5), (-64.2, -28.25, 9.0), None, 0)], m["black"])  # room for the connector
    carve(top, m, ("right_in", "left_in"), False)
    out.append(skin(top, arts, "deck"))
    out.append(skin(geo.box("latch", (13.0, 1.25, 1.1), (4.8, -49.42, s - 1.0), m["skin"], 0.2, 2), arts))
    out.append(geo.box("strip", (5.0, 1.0, 0.2), (-4.6, -49.3, s - 0.15), m["band"], 0))
    # at the connector end the deck reaches the edge between two notches
    lug = [lay.bow(-65.96, y) for y in (-37.8, -34, -29, -24, -19, -14, -9.7)]
    out.append(skin(plate("lug", lay.ccw([*lug, (-63.9, -9.7), (-63.9, -37.8)]), PART - 0.3, PART - 0.012, m["skin"]), arts))
    for ent in lay.board():
        out += control(lay.key_id(ent[0]), one_draw(skin(key("keytop", lay.board_key(ent), s - 1.3, s + 0.13, m["skin"], 0.22, m["void"]), arts, "deck"), arts))
        if ent[0] in "FJ" and len(ent[0]) == 1:
            out += control(lay.key_id(ent[0]), skin(geo.box("ridge", (6.4, 0.26, 0.2), ((ent[1] + ent[2]) / 2, -ent[3] - 1.0, s + 0.02), m["skin"], 0.09, 1), arts))
    prof = [(3.2, s - 1.45), (3.15, s - 0.7), (2.9, s - 0.2), (2.6, s - 0.06), (2.35, s - 0.18), (2.1, s - 0.06), (1.8, s - 0.18), (1.5, s - 0.06), (1.15, s - 0.2), (0.85, s - 0.1), (0.3, s - 0.06)]
    out += control("key_joy", disc("stick", prof, sx, sy, m["satin"], 36, False))
