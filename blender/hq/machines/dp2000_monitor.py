"""Compaq 151FS colour display (model 444). Local frame: x 0 in the middle of the glass, y 0 the front rim's plane,
z 0 the foot. `gu`, `gv` turn positions measured on the front from the glass's lower left corner into this frame.
Sources: dp2000.sources.md.
"""

import math

import commodore as cbm
import geo
import ports
from geo import Vector

try:
    import bmesh
    import bpy
except ImportError:  # the art stage runs outside Blender
    bmesh = bpy = None

# --- the picture tube: every figure of the glass and the picture lives here -------------------
GLASS_W, GLASS_H, GLASS_R = 279.0, 211.0, 3.0  # visible outline in the bezel
TUBE_RADIUS = 820.0  # glass, both ways (a sphere)
LIT_W, LIT_H, LIT_R = 272.0, 204.0, 3.0  # the picture; the rest of the glass stays dark
APEX = -16.0  # middle of the glass: it stands out past the front's upper edge, as the photo from above shows
GLASS_Z = 215.0

W, H = 358.0, 288.0  # rim of the front
CZ = GLASS_Z + 2.7
BOTTOM = CZ - H / 2
SEAM, COLLAR, RIBS, BACK = 27.0, 95.0, 147.0, 369.0  # depths where the mouldings change
TOP0, TOP1, LOW = 345.0, 342.0, 140.0  # top of the ribbed housing front and rear; foot of the ribs
N, DEPTH = 28, 3.2  # ribs, depth of the grooves
RIGHT, UP = (-1, 0, 0), (0, 0, 1)


def gu(u):
    return u - GLASS_W / 2


def gv(v):
    return GLASS_Z - GLASS_H / 2 + v


def front_y(x):
    """The front is bowed sideways."""
    return -13.0 + 11.0 * (x / 175.0) ** 2


def tube(x, z):
    return geo.tube_y(x, z, GLASS_Z, APEX, TUBE_RADIUS)


def ring(w, h, r, y, dz=0.0):
    pts = geo.rrect_n(w, h, r, 4, 10, 0, CZ + dz)
    return [Vector((x, y(x, z) if callable(y) else y, z)) for x, z in pts]


def on_front(obs, x, z):
    """Parts built round the origin, face at y 0, go onto the bowed front."""
    turn = math.degrees(math.atan(22.0 * x / 175.0**2))
    for ob in obs:
        geo.move(ob, (x, front_y(x), z), (0, 0, turn))
    return obs


def bezel(m, arts):
    k, g = m["mon"], GLASS_Z - CZ
    f = lambda d: lambda x, z: front_y(x) + d  # noqa: E731
    loops = [ring(GLASS_W, GLASS_H, GLASS_R, lambda x, z: tube(x, z) + 3, g), ring(GLASS_W, GLASS_H, GLASS_R, lambda x, z: tube(x, z) - 0.3, g),
             ring(GLASS_W + 1.0, GLASS_H + 1.0, GLASS_R + 0.4, lambda x, z: tube(x, z) - 0.7, g), ring(297, 225, 5, f(0.6), g + 0.5), ring(298.4, 226.4, 5.6, f(0.15), g + 0.5),
             ring(300, 228, 6, f(0), g + 0.5), ring(346, 276, 13, f(0)), ring(349.6, 279.6, 14.5, f(0.8)), ring(351, 281, 15, f(2.4)),
             ring(351, 281, 15, 1.8), ring(354.6, 284.6, 16, 1.2), ring(357, 287, 17, 1.9), ring(W, H, 17.5, 3.4), ring(W, H, 17.5, SEAM - 0.6), ring(W - 1, H - 1, 17, SEAM), ring(W - 8, H - 8, 14, SEAM)]  # fmt: skip
    ob = geo.loft("bezel", loops, k, False, False)
    geo.shade(ob, math.radians(24))
    out = [ob]
    # name plate in its groove, model name
    groove = geo.prism("groove", geo.rrect(58, 19, 9.4, 5), "y", -0.12, 0.6, k, 0.1, 1)
    seat = geo.prism("nameseat", geo.rrect(55, 16.4, 8.2, 5), "y", -0.95, 0.6, k, 0.4, 2)
    out += on_front([groove, seat, cbm.rounded(m, arts, "name151", 53.6, 15.1, 7.5, (0, -1.0, 0), (1, 0, 0), UP)], gu(17.5), gv(-17.8))
    rect, asp = arts["m151fs"]
    out += on_front([geo.decal("d_151", 6.0 * asp, 6.0, (0, -0.08, 0), (1, 0, 0), UP, m["decal"], rect)], gu(279), gv(-18))
    return out


def body_neck(m):
    """Dark joint behind the front rim."""
    return geo.loft("joint", [ring(W - 3.4, H - 3.4, 16, y) for y in (SEAM - 3, SEAM + 4)], m["dark"], False, False)


def section(y, w, top, low, ws, bot, r):
    """Outline of the housing: upright sides down to `low`, then leaning in to the narrower foot."""
    pts = [(ws / 2 - 2, bot), (ws / 2, bot + 1.5), (w / 2, low)]
    for sx, a0 in ((1, 0), (-1, 90)):
        pts += [(sx * (w / 2 - r) + r * math.cos(a), top - r + r * math.sin(a)) for a in (math.radians(a0 + 90 * i / 4) for i in range(5))]
    pts += [(-w / 2, low), (-ws / 2, bot + 1.5), (-ws / 2 + 2, bot)]
    return [Vector((x, y, z)) for x, z in pts]


def housing(y):
    """Width and top of the ribbed part at depth y."""
    q = (y - RIBS) / (BACK - RIBS)
    return 308.0 - 8.0 * q, TOP0 + (TOP1 - TOP0) * q


def contour(y, inset):
    """Over the housing from its right foot to its left one."""
    w, top = housing(y)
    w, top, r = w / 2 - inset, top - inset, 9.0 - inset * 0.5
    side = [(w - (DEPTH - inset) * 0.8, LOW + 0.2), (w, LOW + 2.4)]
    arc = [(w - r + r * math.cos(a), top - r + r * math.sin(a)) for a in (math.radians(90 * i / 3) for i in range(4))]
    half = side + arc
    return [Vector((x, y, z)) for x, z in half + [(-x, z) for x, z in reversed(half)]]


def sheet(name, grids, mat):
    """Open strips from equal rows of points, all facing out of the housing."""
    bm = bmesh.new()
    for rows in grids:
        vs = [[bm.verts.new(p) for p in r] for r in rows]
        for a, b in zip(vs, vs[1:], strict=False):
            for i in range(len(a) - 1):
                if a[i] and b[i]:
                    bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.normal_update()
    mid = Vector((0, 0, 240))
    vote = sum((1 if f.normal.dot(f.calc_center_median() - mid) > 0 else -1) * f.calc_area() for f in bm.faces if abs(f.normal.y) < 0.5)
    if vote < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(35))
    return ob


def ribs(m):
    """28 ribs; the floor of every groove is open in 42 places on top and 3 at the foot of each side."""
    pitch, gap = (BACK - RIBS) / N, 2.7
    grids, floors = [], []
    for i in range(N):
        a, b = RIBS + pitch * i + gap / 2, RIBS + pitch * (i + 1) - gap / 2
        if i == 0:
            a = RIBS
        grids.append([contour(a, DEPTH), contour(a, 0.45), contour(a + 0.45, 0), contour(b - 0.45, 0), contour(b, 0.45), contour(b, DEPTH)])
        if i == N - 1:
            continue
        y0, y1 = b, b + gap
        w, top = housing(b)
        x, t, r = w / 2 - DEPTH, top - DEPTH, 7.0
        cuts = []
        for g in range(7):
            for j in range(6):
                c = (g - 3) * 42.3 + (j - 2.5) * 6.4
                cuts.append((c - 1.9, c + 1.9))
        flat = [-x + r] + [e for c in cuts for e in c] + [x - r]
        runs = [((flat[j], t), (flat[j + 1], t)) for j in range(0, len(flat), 2)]
        for s in (-1, 1):
            arc = [(s * (x - r + r * math.cos(q)), t - r + r * math.sin(q)) for q in (math.radians(22.5 * j) for j in range(5))]
            runs += list(zip(arc, arc[1:], strict=False))
            z = LOW
            for h in (8, 15.4, 22.8):
                runs.append(((s * x, z), (s * x, LOW + h)))
                z = LOW + h + 4.0
            runs.append(((s * x, z), (s * x, t - r)))
        for p, q in runs:
            floors.append((p, q, y0 - 0.05, y1 + 0.05))
    out = [sheet("ribs", grids, m["mon"])]
    bm = bmesh.new()
    for (x0, z0), (x1, z1), y0, y1 in floors:
        f = bm.faces.new([bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0))])
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - Vector((0, f.calc_center_median().y, 240))) < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("ribfloor")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("ribfloor", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["mon"])
    return [*out, ob, geo.box("fill_vents", (278, BACK - RIBS - 2, 184), (0, (RIBS + BACK) / 2, LOW + 3), m["void"], 0)]


def shell(m, arts):
    """Collar, funnel, foot of the housing and its flat back."""
    k = m["mon"]

    def col(w, h, r, y):
        return ring(w, h, r, y)

    loops = [col(W - 8, H - 8, 14, SEAM + 0.9), col(W - 1.6, H - 1.6, 17, SEAM + 0.9), col(W - 0.6, H - 0.6, 17, SEAM + 1.7), col(W - 6, H - 3, 16, COLLAR - 6)]
    loops += [col(W - 6 - 2 * i, H - 3 - 2 * i, 16 - i * 0.6, COLLAR - 6 + 6 - a) for i, a in reversed(geo.edge_arc(6, 4))][1:]
    loops += [col(300, 240, 8, COLLAR)]
    c = geo.loft("collar", loops, k, False, False)
    geo.shade(c, math.radians(28))
    b0, bot = BOTTOM + 6, BOTTOM + 8
    # the crease between the funnel and the smooth lower body runs from the ribs' lower front corner
    # down and forward to the collar's lower rear corner
    fore, aft = section(COLLAR - 0.5, 334, CZ + H / 2 - 8, b0 + 10, 326, bot, 12), section(RIBS + 1.2, 304.5, TOP0 - 1.6, LOW, 326, bot, 8)
    funnel = sheet("funnel", [[fore[1:-1], [aft[2], *aft[2:-2], aft[-3]]]], k)
    geo.shade(funnel, math.radians(28))

    def foot(y, b, wt, wb):
        return [Vector((x, y, z)) for x, z in ((wb / 2 - 2, b), (wb / 2, b + 1.5), (wt / 2, LOW + 0.6), (-wt / 2, LOW + 0.6), (-wb / 2, b + 1.5), (-wb / 2 + 2, b))]

    rise = LOW - 33
    tip = [Vector((x, COLLAR - 0.5, z)) for x, z in ((161, b0), (163, b0 + 1), (163, bot + 1.6), (-163, bot + 1.6), (-163, b0 + 1), (-161, b0))]
    skirt = geo.loft("skirt", [tip, foot(RIBS + 1.0, bot, 304.5, 326), foot(258, bot, 300.4, 322), foot(BACK - 1.0, rise - 1, 296.5, 307), foot(BACK + 1.6, rise, 295, 305)], k, False, True)
    geo.shade(skirt, math.radians(28))
    w = 300.0

    def back(i, y):
        z0, z1 = LOW + 1.2 + i, TOP1 - i
        return geo.xz(geo.rrect(w - 2 * i, z1 - z0, [3, 9, 9, 3], 4, 0, (z0 + z1) / 2), y)

    slab = geo.loft("back", [back(DEPTH, BACK - 2), back(0.6, BACK - 1.9), back(0, BACK - 1.3), back(0, BACK + 1), back(0.9, BACK + 2.6), back(3, BACK + 3.4)], k, False, True)
    geo.shade(slab, math.radians(28))
    out = [c, funnel, skirt, slab]
    # rear label in its shallow pocket, sunk sockets
    y = BACK + 3.4
    lx, lz = -45.5, LOW + 97
    geo.cut(slab, [geo.box("s", (113.6, 2, 65), (lx, y + 0.1, lz - 32.5), None, 0.6, 1)], k)
    out.append(cbm.plate(m, arts, "label151", 110, 62, (lx, y - 0.84, lz), RIGHT, UP))
    y, z = BACK + 1.6, LOW - 12.2
    x = INLET[0]
    geo.cut(skirt, [geo.prism("s", geo.rrect(33, 24, 4.6, 4, x, z), "y", y - 18, y + 9, None)], k)
    geo.cut(skirt, [geo.prism("s", geo.rrect(41, 22, 2.6, 3, EXIT[0], z), "y", y - 5, y + 9, None)], k)
    shape = ports.at(ports.iec_outline(24.4, 16.8, 5.0, down=False), x, z)
    body = geo.prism("iecbody", geo.rrect(32.4, 23.4, 4.4, 4, x, z), "y", y - 17, y - 3.4, m["black"], 0.4, 1)
    geo.cut(body, [geo.prism("s", shape, "y", y - 15.5, y + 9, None)], m["black"])
    out.append(body)
    out += [geo.box("pin", (2.0, 9, 4.0), (x + dx, y - 11, z + dz - 2.0), m["steel"], 0.4, 1) for dx, dz in ((-7, -2.0), (7, -2.0), (0, 2.4))]
    out.append(geo.prism("cableplate", geo.rrect(40.4, 21.4, 2.4, 3, EXIT[0], z), "y", y - 5, y - 3.2, m["black"], 0.4, 1))
    rect, asp = arts["caution"]
    out.append(geo.decal("d_caution", 7.4 * asp, 7.4, (x - 2, y + 0.08, z - 16.6), RIGHT, UP, m["decal"], rect))
    return out


INLET = (51.5, BACK + 1.6, LOW - 12.2)
EXIT = (-38.0, BACK - 1.6, LOW - 12.2)  # where the captive video cable leaves


def controls(m, arts):
    """Bar under the front: raised marks, ten buttons over the open flap, lamp, power button."""
    k, out = m["mon"], []
    z1, z0, y = BOTTOM + 1.0, BOTTOM - 15.6, -3.0

    def seg(name, u0, u1, r=1.0):
        return geo.box(name, (u1 - u0, 62, z1 - z0), (gu((u0 + u1) / 2), y + 31, z0), k, r, 2)

    left, right = seg("barleft", 21, 94), seg("barright", 206.6, 258)
    a, b = gu(94), gu(206.6)
    mid = geo.box("barmid", (b - a, 50, z1 - z0), ((a + b) / 2, y + 8 + 25, z0), k, 0)
    floor = geo.box("barfloor", (b - a, 10, 2), ((a + b) / 2, y + 5.4, z0), k, 0.4, 1)
    px0, px1 = gu(226.4), gu(246)
    geo.cut(right, [geo.box("s", (px1 - px0, 30, 18), ((px0 + px1) / 2, y + 10, z0 - 3), None, 0.8, 1)], k)
    pwr = geo.box("pwr", (px1 - px0 - 1.4, 24, 14.4), ((px0 + px1) / 2, y + 12.5, z0 + 0.2), k, 0.9, 2)
    out += [left, right, mid, floor, pwr, geo.box("fill_pwr", (px1 - px0, 1, 15), ((px0 + px1) / 2, y + 16, z0), m["void"], 0)]
    for name, u in (("contrast", 46), ("bright", 74)):
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, 6.6 * asp, 6.6, (gu(u), y - 0.07, gv(-43)), (1, 0, 0), UP, m["decal"], rect))
    rect, asp = arts["power"]
    out.append(geo.decal("d_pwr", 5 * asp, 5, (gu(236.4), y + 0.42, gv(-44.2)), (1, 0, 0), UP, m["decal"], rect))
    out.append(geo.box("lampwell", (7.6, 0.5, 3.8), (gu(218), y - 0.02, gv(-42) - 1.9), k, 1.2, 1))
    out.append(geo.box("lamp151", (6.6, 1.6, 2.9), (gu(218), y - 0.2, gv(-42) - 1.45), m["lamp"], 1.2, 2))
    for i in range(10):
        x, z = gu(111.8 + 9.44 * i), gv(-41.4)
        c = [(math.cos(2 * math.pi * j / 16), math.sin(2 * math.pi * j / 16)) for j in range(16)]
        out.append(geo.face("bwell", [(x + 4.15 * p, y + 7.85, z + 4.15 * q) for p, q in c], (0, -1, 0), m["void"]))
        rings = [geo.xz([(x + r * p, z + r * q) for p, q in c], y + d) for r, d in ((3.7, 7.9), (3.7, 5.4), (3.35, 4.5), (2.5, 3.7), (1.2, 3.25))]
        out.append(geo.loft("bcap", rings, m["mbtn"], False, True))
    out.append(geo.box("wheel", (11, 5, 2.6), (gu(101), y + 5.6, z1 - 3.6), m["void"], 0.4, 1))
    # the flap hangs open from the bar's lower edge, leaning forward
    fl = [geo.box("flap151", (110.6, 1.8, 18), (0, 0.9, -18), k, 0.5, 2), geo.box("flaplip", (112, 3.0, 2.2), (0, 0.4, -19.2), k, 0.7, 2),
          cbm.plate(m, arts, "flap", 108, 13.5, (0, -0.08, -9.4), (1, 0, 0), UP)]  # fmt: skip
    fl += [geo.box("flapear", (3, 6, 6), (s * 54.4, 2.6, -4.6), k, 0.9, 2) for s in (-1, 1)]
    for o in fl:
        geo.move(o, (gu(150.4), y + 1.0, z0 + 2.6), (-34, 0, 0))
    return out + fl


def stand(m):
    """Flat-topped plate with a high edge; the swivel is a thin ring lying close on it."""
    k = m["mon"]

    def lp(w, d, r, z, dy=0.0):
        return geo.xy(geo.rrect(w, d, r, 5, 0, 122 + dy), z)

    foot = geo.loft("foot", [lp(208, 234, 13, 0.6), lp(213, 239, 15, 1.4), lp(214, 240, 15, 3), lp(207.6, 233.6, 14, 18.2), lp(206, 232, 13, 20.2),
                             lp(202.4, 228.4, 12, 21.2)], k, True, True)  # fmt: skip
    geo.shade(foot, math.radians(24))

    def disc(r, z):
        return [Vector((r * math.cos(2 * math.pi * i / 30), 108 + r * math.sin(2 * math.pi * i / 30), z)) for i in range(30)]

    dish = geo.loft("dish", [disc(70, 21), disc(70, 26.6), disc(68.8, 27.8), disc(62, 27.8), disc(60.5, 26.4), disc(58.5, 34), disc(54, 46), disc(47, 57), disc(40, 68)], k, False, False)
    geo.shade(dish, math.radians(30))
    seat = geo.prism("tiltseat", geo.rrect(200, 172, 10, 3, 0, 131), "z", 70, 86, k, 2, 2)
    return [foot, dish, seat]


def picture_tube(m):
    """[lit picture, dark border] on the one curved glass."""
    return geo.crt_face(GLASS_W + 4, GLASS_H + 4, TUBE_RADIUS, APEX, GLASS_Z, (LIT_W, LIT_H), m["screen"], m["tube"], 10, 1.0, LIT_R)


def monitor(m, arts):
    glass, rim = picture_tube(m)
    parts = [rim, *bezel(m, arts), body_neck(m), *shell(m, arts), *ribs(m), *controls(m, arts), *stand(m)]
    return parts, glass


def far(mat):
    """Silhouette solids for the far version."""

    def rr(w, h, r, y, dz=0.0):
        pts = geo.rrect_n(w, h, r, 1, 3, 0, CZ + dz)
        return [Vector((x, y(x, z) if callable(y) else y, z)) for x, z in pts]

    g = GLASS_Z - CZ
    front = lambda x, z: front_y(x)  # noqa: E731
    loops = [rr(GLASS_W - 3, GLASS_H - 3, 3, lambda x, z: tube(x, z) + 6, g), rr(GLASS_W - 0.5, GLASS_H - 0.5, 3, lambda x, z: tube(x, z) - 1, g), rr(300, 228, 5, front, g), rr(349, 279, 14, front),
             rr(W, H, 17, 2.5), rr(W - 4, H - 3, 16, COLLAR), rr(332, 268, 10, COLLAR + 0.5, 3)]  # fmt: skip
    a = geo.loft("f", loops, mat, True, False)
    b = geo.loft("f", [section(COLLAR, 334, CZ + H / 2 - 8, BOTTOM + 16, 326, BOTTOM + 6, 12)[:: 1], section(RIBS, 308, TOP0, LOW, 326, BOTTOM + 8, 8),
                       section(BACK + 3, 300, TOP1, LOW, 305, LOW - 33, 8)], mat, False, True)  # fmt: skip
    bar = geo.box("f", (237, 50, 16), (0, 22, BOTTOM - 15.6), mat, 0)
    foot = [geo.xy(geo.rrect(w, d, 14, 1, 0, 122), z) for w, d, z in ((214, 240, 0.6), (206, 232, 21.2))]
    neck = geo.loft("f", [[Vector((q * math.cos(math.pi * i / 4), 108 + q * math.sin(math.pi * i / 4), z)) for i in range(8)] for q, z in ((62, 20), (45, 72))], mat)
    return [a, b, bar, geo.loft("f", foot, mat), neck]


def seam_cover(mat):
    """Far bake only: closes the joint behind the front rim."""
    return geo.loft("cover", [ring(W + 0.3, H + 0.3, 17.5, y) for y in (SEAM - 1.6, SEAM + 2.6)], mat, False, False)
