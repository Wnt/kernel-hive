"""Dell Dimension 8100: front panel with its silver parts, the drives and the controls. Same frame as dim8100_case."""

import math

import geo
import ports
from commodore import paint
from parts import mark

try:
    import bmesh
    import bpy
except ImportError:  # the art stage runs outside Blender
    bmesh = bpy = None

from machines import dim8100_case as case
from machines import dim8100_live as live

GAP = 246.0  # joint between the upper frame and the lower panel
BOW = 12.0  # how much the front falls back at the edges
EDGE = 97.0
DRIVE_Y = -22.0
PANEL_A, PANEL_B, PANEL_Z = 96.5, 87.5, 174.0  # half ellipse that ends the lower panel
RECESS_B = 113.0
LOGO = (0.0, 187.0, 19.0)
BUTTONS = ((54.9, 212.0, 7.0, "power", 8.4), (54.9, 188.0, 5.7, "reset", 6.6))
LED_Z = 170.0
RELEASE = (-75.2, 26.6, 8.0)
ROLL = (223.0, 242.4, 7.0)  # the lower panel rolls back over its top 19 mm
TILT = math.degrees(math.atan(12.0 / GAP))


def C(z):
    """Depth of the front on its middle line: leans forward upwards."""
    return -21.5 - 12.0 * z / GAP if z < GAP else -33.5 - 2.5 * (z - GAP) / (case.H - GAP)


def bow(x):
    return BOW * (x / 98) ** 2


def F(x, z):
    return C(z) + bow(x)


def edge(z):
    """Half the width of the silver frame: straight, drawn in with the covers at the very top."""
    return min(EDGE, case.half(z) - 3.25)


def roll(z):
    z0, z1, d = ROLL
    t = min(max((z - z0) / (z1 - z0), 0.0), 1.0) * 0.98
    return d * (1 - math.sqrt(1 - t * t)) / 0.8


def slab(name, outline, t, mat, off=0.0, r=0.0, n=24, seg=2, holes=(), rows=()):
    """Plate with the front's double curve: `outline` (x, z) cut from a bowed sheet `t` thick, its face `off` behind the front."""
    x0, x1 = min(p[0] for p in outline) - 1, max(p[0] for p in outline) + 1
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    plan = [(x, bow(x) + off) for x in xs] + [(x, bow(x) + off + t) for x in reversed(xs)]
    sheet = geo.prism(name, plan, "z", min(p[1] for p in outline) - 2, max(p[1] for p in outline) + 2, mat)
    rest, ob = geo.part(sheet, geo.prism("s", outline, "y", -40, 60, None))
    bpy.data.objects.remove(rest)
    ob.name = name
    for h in holes:
        geo.cut(ob, [geo.prism("s", h, "y", -60, 60, None)], mat)
    if r:
        round_rim(ob, outline, r, seg)
    bm = bmesh.new()  # nobody sees its back
    bm.from_mesh(ob.data)
    back = [f for f in bm.faces if all(abs(v.co.y - bow(v.co.x) - off - t) < 0.02 for v in f.verts)]
    bmesh.ops.delete(bm, geom=back, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    if rows:  # cross-cuts, so that the plate can roll back
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for z in rows:
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, z), plane_no=(0, 0, 1))
        for v in bm.verts:
            v.co.y += roll(v.co.z)
        bm.to_mesh(ob.data)
        bm.free()
        geo.shade(ob, math.radians(35))
    for v in ob.data.vertices:
        v.co.y += C(v.co.z)
    return ob


def round_rim(ob, outline, r, seg):
    """Round the front edge of a slab along its outline, not round its holes."""
    rim = {(round(x, 2), round(z, 2)) for x, z in outline}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()

    def on(v):
        if (round(v.co.x, 2), round(v.co.z, 2)) in rim:
            return True
        return any(abs((b[0] - a[0]) * (v.co.z - a[1]) - (b[1] - a[1]) * (v.co.x - a[0])) < 0.02 * math.dist(a, b) and math.dist(a, (v.co.x, v.co.z)) < math.dist(a, b) + 0.02
                   for a, b in zip(outline, [*outline[1:], outline[0]], strict=True))  # fmt: skip

    edges = [e for e in bm.edges if len(e.link_faces) == 2 and all(on(v) for v in e.verts) and any(f.normal.y < -0.7 for f in e.link_faces) and any(abs(f.normal.y) < 0.5 for f in e.link_faces)]
    bmesh.ops.bevel(bm, geom=edges, offset=r, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob)


def ellipse(a, b, z, n=28):
    """Lower half, from the right end round to the left one."""
    return [(a * math.cos(-math.pi * i / n), z + b * math.sin(-math.pi * i / n)) for i in range(n + 1)]


def surface(name, grid, mat):
    """Open surface through rows of points, looking to the front."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in row] for row in grid]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(50))
    return ob


def facing(ob):
    """Turn an open skin so that its faces look to the front: the far bake sees noise on a back side."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(50))
    return ob


def dish(x, z, stations, mat, n=40):
    """Ring let into the bowed front round (x, z); stations: (radius, depth behind the front)."""
    return facing(geo.loft("dish", [[geo.Vector((px, F(px, pz) + d, pz)) for px, pz in ports.circle(r, n, x, z)] for r, d in stations], mat, False, False))


def bezel(m):
    """Black moulding: strips at both sides and everything below; the silver parts sit in its openings."""

    def loop(z, d, dz=0.0, back=0.0):
        w = case.half(z) - d
        e, y0 = w - 7.0, C(z) + d
        q = [(e + 7.0 * math.sin(math.pi / 2 * i / 5), y0 + bow(e) + 9.5 * (1 - math.cos(math.pi / 2 * i / 5))) for i in range(6)]
        pts = [(-w, case.SEAM + back)] + [(-x, y) for x, y in reversed(q)]
        pts += [(e * (i / 10 - 1), y0 + bow(e * (i / 10 - 1))) for i in range(1, 20)] + q + [(w, case.SEAM + back)]
        return [geo.Vector((x, y, z + dz)) for x, y in pts]

    ob = geo.loft("bezel", [loop(0, 1.2), *(loop(z, 0) for z in (1.2, GAP, 402, 412, 422, 432, 439)), loop(443, 1.5)], m["case"])
    hollow = geo.loft("s", [loop(z, case.WALL, dz, 5) for z, dz in ((0, 2.5), (GAP, 0), (402, 0), (422, 0), (439, 0.8))], None)
    geo.cut(ob, [hollow], m["case"])
    e = EDGE + 0.4
    up = [(edge(z) + 0.4, z) for z in (436, 439.5, 442.1)] + [(case.half(442.1) + 1, 442.1)]
    hole = [*ellipse(e, RECESS_B, PANEL_Z), *((-px, pz) for px, pz in up), (-up[-1][0], 460), (up[-1][0], 460), *reversed(up)]
    geo.cut(ob, [geo.prism("s", hole, "y", -60, case.SEAM - 1.2, None)], m["case"])
    x, z, r = RELEASE
    geo.cut(ob, [geo.cylinder("s", r + 0.5, -60, -4, "y", None, (x, z), 28)], m["case"])
    geo.cut(ob, [geo.box("s", (25, 60, 0.9), (x - r - 12.4, -30.6, z + 1.0), None, 0)], m["case"])
    out = [ob, geo.prism("bezelfloor", [(94 * i / 8, F(94 * i / 8, 0) + 2.5) for i in range(-8, 9)] + [(94, 14), (-94, 14)], "z", 0.6, 2.1, m["case"]), geo.box("fill_release", (47, 1, 26), (-75.5, F(-76, 26) + 8, 14), m["black"], 0)]
    # black lining that follows the corner behind the slit of the release
    out.append(surface("fill_slit", [loop(q, 2.8)[0:12] for q in (17, 37)], m["black"]))
    grid = []  # crescent that falls away behind the lower panel
    for a, b, d in ((e, RECESS_B, 0.0), (e - 0.15, RECESS_B - 0.9, 0.35), (e - 0.45, RECESS_B - 2.0, 3.2), (e - 0.7, RECESS_B - 3.2, 5.6), (e - 1.3, RECESS_B - 7, 7.6), (e - 2.6, RECESS_B - 14, 9.9), (e - 4.6, RECESS_B - 24, 12.0), (e - 6, RECESS_B - 34, 13.0)):
        grid.append([geo.Vector((px, F(px, pz) + d, pz)) for px, pz in ellipse(a, b, PANEL_Z)])
    out.append(surface("crescent", grid, m["case"]))
    out.append(geo.box("fill_gap", (188, 1, 100), (0, -9, 156), m["black"], 0))
    for i in range(10):  # fins in the dark joint between the silver parts
        px = -85.5 + 19 * i
        out.append(geo.box("fin", (1.2, 8, 7), (px, F(px, GAP) + 15, GAP - 5), m["silver"], 0))  # well back: RG1 shows the joint dark, a flash (TORI) the fins
    for s in (-1, 1):  # dark line between the front and the covers
        out.append(geo.prism("jointline", case.section(s, 0.9) + case.section(s, 2.6)[::-1], "y", case.SEAM - 0.4, case.SEAM + 1.1, m["black"]))
    y = F(x, z)
    yaw = math.degrees(math.atan(2 * BOW * x / 98**2))
    out.append(geo.move(geo.cylinder("release", r, -2.6, 6, "y", m["case"], (0, 0), 20, 0.9), (x, y + 2.4, z), (TILT, 0, yaw)))
    return out


def bump(x, w=33.0):
    return 0.0 if abs(x) >= w else 0.5 + 0.5 * math.cos(math.pi * x / w)


def lens(hw, z0, z1, up, down, n=24):
    """The floppy slot's outline: a straight slot with a swelling in the middle."""
    xs = [-hw + 2 * hw * i / n for i in range(n + 1)]
    return [(x, z0 - down * bump(x)) for x in xs] + [(x, z1 + up * bump(x)) for x in reversed(xs)]


BAY = (74.4, 258.8, 403.6)
BAY_OUT = (84.6, 255.6, 406.2)
BARS = (356.2, 306.7)
EJECT = (68.6, 423.9)


def frame(m):
    """Upper silver frame with its return over the top, the floppy opening and the bay opening, all with soft edges."""
    z1, s = case.H - 0.8, m["silver"]
    outer = lens(63.2, 416.8, 430.4, 6.6, 7.4)
    w, a, b = BAY_OUT
    n = 12

    def ring(d, y, depth=0.0):
        q = [(-w - d + 2 * (w + d) * i / n, a - d) for i in range(n + 1)] + [(w + d - 2 * (w + d) * i / n, b + d) for i in range(n + 1)]
        return q if y is None else [geo.Vector((x, F(x, z) + depth, z)) for x, z in q]

    def deep(y):
        v, lo, hi = BAY
        q = [(-v + 2 * v * i / n, lo) for i in range(n + 1)] + [(v - 2 * v * i / n, hi) for i in range(n + 1)]
        return [geo.Vector((x, y, z)) for x, z in q]

    side = [(edge(z), z) for z in (GAP, 436, 439.5, z1)]
    holes = [outer, [(-w - 2.2, a - 2.2), (w + 2.2, a - 2.2), (w + 2.2, b + 2.2), (-w - 2.2, b + 2.2)], ports.circle(6.9, 28, *EJECT), ports.circle(1.3, 12, -22.3, 412.2)]
    ob = slab("frame", [*side, *((-x, z) for x, z in reversed(side))], 9.0, s, r=2.4, n=28, holes=holes)
    e = edge(z1)
    lid = [(x, F(x, z1) + 8.96) for x in [-e + 2 * e * i / 24 for i in range(25)]] + [(e, case.SEAM - 1), (-e, case.SEAM - 1)]
    parts = [ob, geo.prism("lid", lid, "z", z1 - 2.6, z1, s)]
    lens_rings = [(outer, 0.0), (lens(62.3, 417.6, 429.6, 6.6, 7.4), 0.45), (lens(61.2, 418.4, 428.8, 6.4, 7.2), 1.6), (lens(56.0, 419.2, 428.2, 4.4, 5.0), 6.5)]
    funnel = [[geo.Vector((x, F(x, z) + d, z)) for x, z in o] for o, d in lens_rings] + [[geo.Vector((x, -17, z)) for x, z in lens(48.5, 420.0, 427.4, 1.4, 1.6)]]
    parts.append(facing(geo.loft("funnel", funnel, s, False, False)))
    parts.append(facing(geo.loft("reveal", [ring(2.2, 0), ring(0.9, 0, 0.4), ring(-0.2, 0, 1.4), ring(-1.0, 0, 3.0), deep(DRIVE_Y - 1), deep(DRIVE_Y + 5)], s, False, False)))
    for z in BARS:
        parts.append(slab("bar", [(-84, z - 0.4), (-78, z - 1.9), (78, z - 1.9), (84, z - 0.4), (84, z + 0.4), (78, z + 1.9), (-78, z + 1.9), (-84, z + 0.4)], 14, s, 1.6))
    y = F(*EJECT)
    parts += live.tag("button_fd0", geo.loft("eject", [geo.xz(ports.circle(r, 28, *EJECT), y + d) for r, d in ((6.0, 5), (6.0, 0.4), (5.5, -0.3), (3.8, -0.8), (1.2, -1.0))], m["button"], False, True))
    parts += live.tag("lamp_fd0", live.lens("fdled", 1.8, -22.3, 412.2, -30, m["black"], 12))
    return parts


def power_sign(mat, x, y, z, n=24):
    """The sign in the power button: a clear inlay, flush with it, that is lit from behind. Ring open at the top, and a bar."""
    r1, r0, bar = 2.77, 1.47, 0.65  # outer and inner radius of the ring, half the width of the bar

    def at(r, i):
        a = math.radians(122 + 296 * i / n)
        return geo.Vector((x + r * math.cos(a), y, z - 0.34 + r * math.sin(a)))

    stem = [[geo.Vector((x + s * bar, y, z + b)) for b in (0.17, 3.36)] for s in (-1, 1)]
    return [surface("psign", grid, mat) for grid in ([[at(r1, i), at(r0, i)] for i in range(n + 1)], stem)]


def lower(m, arts):
    """Lower silver panel with the Dell badge, the two buttons, the lamp and the name plate."""
    a, s = PANEL_A, m["silver"]
    top = [(a, 222), (a - 0.5, 229), (a - 1.5, 235), (a - 2.8, 239), (a - 4.4, 241.4), (a - 7, 242.4)]
    pts = [*ellipse(a, PANEL_B, PANEL_Z, 36), *((-x, z) for x, z in top), (0, 242.4), *reversed(top)]
    x, z, r = LOGO
    lx = BUTTONS[0][0]
    holes = [(r + 4.4, 40, x, z), *((q + 1.3, 28, bx, bz) for bx, bz, q, _, _ in BUTTONS), (2.9, 18, lx, LED_Z)]
    ob = slab("lower", pts, 9.0, s, 0.0, 1.0, 28, 2, [ports.circle(*h) for h in holes], (223.5, 228, 232, 235.5, 238.5, 240.6))
    y = F(x, z)
    out = [ob, *live.tag("lamp_hd", live.lens("hdled", 2.85, lx, LED_Z, F(lx, LED_Z) + 0.9, m["black"])), geo.box("fill_lower", (104, 1, 70), (22, -13, 157), m["black"], 0)]
    out.append(dish(x, z, ((r + 4.4, 0), (r + 3.2, 0.12), (r + 1.8, 0.6), (r + 0.5, 1.5), (r + 0.4, 6)), s))
    dome = [(r, 5), (r, 0.7), (r - 0.5, 0.1), (r - 3, -0.9), (r - 7, -1.8), (r - 12, -2.4), (2, -2.6)]
    rect, asp = arts["dell_chrome"]
    w = 29.0

    def skin(q):
        """Depth of the dome at distance q from its middle."""
        for (r1, d1), (r0, d0) in zip(dome[1:], dome[2:], strict=False):
            if r0 <= q <= r1:
                return d0 + (d1 - d0) * (q - r0) / (r1 - r0)
        return dome[-1][1]

    badge = [geo.loft("dellbadge", [geo.xz(ports.circle(q, 40, x, z), y + d) for q, d in dome], s, False, True),
             geo.wrap_decal("d_dell", lambda u, v: geo.Vector((x + u * w, y + skin(math.hypot(u * w, v * w / asp)) - 0.14, z + v * w / asp)), m["chrome"], rect, 12, 4)]  # fmt: skip
    out += [geo.move(q, (0, 0, 0), (TILT, 0, 0), (x, y, z)) for q in badge]
    for bx, bz, br, art_name, h in BUTTONS:
        by = F(bx, bz)
        out.append(dish(bx, bz, ((br + 1.3, 0), (br + 0.75, 0.45), (br + 0.7, 4)), s, 28))
        b = geo.loft("button", [geo.xz(ports.circle(q, 28, bx, bz), by + d) for q, d in ((br, 5), (br, 0.5), (br - 0.5, 0.0), (br - 2.4, -0.45), (br * 0.35, -0.7))], m["button"], False, True)
        yaw = math.degrees(math.atan(2 * BOW * bx / 98**2))
        sign = live.tag("lamp_power", *power_sign(m["sign"], bx, by - 0.85, bz)) if art_name == "power" else [mark(m, arts, art_name, h, (bx, by - 0.85, bz))]
        out += [geo.move(q, (0, 0, 0), (TILT, 0, yaw), (bx, by, bz)) for q in (b, *sign)]
    for z0, z1 in ((195.0, 203.7), (172.9, 181.0)):  # the groove that joins them
        out.append(mark(m, arts, "groove", z1 - z0, (lx, F(lx, (z0 + z1) / 2) - 0.12, (z0 + z1) / 2), (1, 2 * BOW * lx / 98**2, 0), (0, -12.0 / GAP, 1)))
    out.append(mark(m, arts, "disk", 6.6, (65.4, F(65.4, LED_Z) - 0.2, LED_Z), (1, 2 * BOW * 65.4 / 98**2, 0), (0, -12.0 / GAP, 1)))
    rect, asp = arts["badge"]
    bw, bz = 36.1, 130.0  # name plate: let in flush, the shadow gap round it is in the print
    out.append(geo.wrap_decal("d_badge", lambda u, v: geo.Vector((u * bw, F(u * bw, bz + v * bw / asp) - 0.14, bz + v * bw / asp)), m["decal"], rect, 6, 1))
    return out


def stickers(m, arts):
    out = []
    for name, x, z, w in (("intel", 45.0, 25.6, 20.0), ("win", 69.2, 28.0, 19.6)):
        rect, asp = arts[name]
        out.append(geo.wrap_decal("st_" + name, lambda u, v, x=x, z=z, w=w, h=w / asp: geo.Vector((x + u * w, F(x + u * w, z + v * h) - 0.14, z + v * h)), m["decal"], rect, 4, 1))
    return out


def optical(m, arts, z0, logo_x, name):
    """CD drive in black, 148 x 44 mm; z0 is the bottom of its face, `name` says which one: cd or cd2."""
    y, k, z = DRIVE_Y, m["drive"], z0 + 3.4
    body = geo.box("cdface", (147.6, 14, 44.9), (0, y + 8, z0 - 0.3), k, 0.5, 1)
    holes = [case.rect(-46.7, -29.3, z + 2.6, z + 8.8, 0.4, 1),
             ports.circle(1.9, 14, -57, z + 5.4), ports.circle(0.7, 8, 26.6, z + 12.0)]  # fmt: skip
    geo.cut(body, [geo.prism("s", h, "y", y - 5, y + 3.6, None) for h in holes], m["black"])
    # the tray's opening goes right through; the eject button needs room to be pressed
    geo.cut(body, [geo.prism("s", case.rect(-67.2, 67.2, z + 15.7, z + 37.4, 0.6, 1), "y", y - 5, y + 30, None)], m["black"])
    geo.cut(body, [geo.prism("s", case.rect(47.4, 64.4, z + 1.8, z + 9.0, 0.6, 1), "y", y - 5, y + 8, None)], m["black"])
    door = geo.box("tray", (133.4, 6, 20.8), (0, y + 2.4, z + 16.1), k, 0.7, 2)
    paint(door, m["doorback"], lambda f: f.normal.y > 0.9)
    paint(door, m["dooredge"], lambda f: abs(f.normal.y) < 0.1)
    moving, still = live.tray(m, y + 5.4, z + 15.7)
    logo = mark(m, arts, "cd", 8.6, (logo_x, y - 0.68, z + 26.2))
    out = [body, *still, *live.tag("tray_" + name, door, logo, *moving)]
    eject = geo.box("cdeject", (15.6, 5, 5.8), (55.9, y + 2.0, z + 2.5), k, 0.7, 2)
    out += live.tag("button_" + name, eject, geo.box("cdeject", (9.4, 0.8, 0.9), (55.9, y - 0.5, z + 5.8), m["button"], 0.3, 1))
    out.append(geo.cylinder("wheel", 7.4, z + 3.6, z + 7.8, "z", m["black"], (-38, y + 6.6), 18))
    out += live.tag("lamp_" + name, geo.box("led", (2.2, 1, 2.2), (-24.6, y + 1.3, z + 4.4), m["ledoff"], 0))
    out.append(geo.box("cdline", (134.4, 0.3, 0.5), (0, y + 0.9, z + 0.2), m["black"], 0))
    return out


def blank(m, z0):
    """Silver cover of the empty lowest bay."""
    return [geo.box("blank", (147.8, 2.5, 45.0), (0, DRIVE_Y + 0.6, z0 + 0.4), m["silver"], 0.5, 1)]


def floppy(m):
    """3.5 inch drive behind the upper opening: only its black mouth shows."""
    y = -17
    face = geo.box("fdface", (101.5, 12, 25.4), (0, y + 6.6, 410.6), m["black"], 0.5, 1)
    geo.cut(face, [geo.box("s", (91, 9, 3.6), (0, y + 1, 421.8), None, 0.3, 1)], m["void"])
    return [face]


def front(m, arts):
    return bezel(m) + frame(m) + lower(m, arts) + stickers(m, arts)


def drives(m, arts):
    return optical(m, arts, 358.3, 52.0, "cd") + optical(m, arts, 308.8, 0.5, "cd2") + blank(m, 258.9) + floppy(m)
