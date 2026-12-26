"""Slate keyboard (SGI 062-0046-001, Darfon 6511-BN) and three-button mouse (SGI 063-0009-002, Logitech M-S43) of the Silicon Graphics Fuel.

Plan sizes are scaled from one photo by the 19.05 mm key pitch, the mouse outline from the photo of its underside.
No photo shows either from the side: heights and slope are ESTIMATES (fuel.sources.md).
"""

import math

import geo
import keyboard as kb

from machines import fuel_keys_art as print_art
from machines.fuel_kit import smooth

try:
    from mathutils import Vector
except ImportError:
    Vector = None

F, ANG = -88.5, 4.6  # front edge; slope of the key field
X0 = -221.0  # left edge of the ` key
Y0 = F + 16.5 + 5 * kb.U + 0.8  # rear edge of the number row
ZC = 27.5  # height of the case top at Y0


def lid(y):
    return ZC + (y - Y0) * math.tan(math.radians(ANG))


def rear(x):
    """Bowed rear edge: 177 deep in the middle, 160 at the ends."""
    return 88.5 - 17.0 * (abs(x) / 236.0) ** 2


def outline(inset, nose):
    """Plan of the case; `nose` is how far the front edge has been drawn back."""
    w, a, f = 236.0 - inset, 229.0 - inset, F + nose

    def corner(cx, cy, r, a0, n=4):
        return [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]

    p = [(-223 + 446 * i / 9, f) for i in range(1, 9)]
    p += [*corner(a - 6, f + 6, 6, -90), (233.0 - inset, -20), (w, 40), *corner(w - 9, rear(228) - inset - 8.6, 9, 0)]
    p += [(x, rear(x) - inset) for x in [205 - 410 * i / 14 for i in range(15)]]
    return p + [*corner(9 - w, rear(228) - inset - 8.6, 9, 90), (-w, 40), (-233.0 + inset, -20), *corner(6 - a, f + 6, 6, 180)]


def case(m):
    loops = [geo.xy(outline(3, 3), 1.6), geo.xy(outline(0.4, 0.4), 5), geo.xy(outline(0, 0), 7.5)]
    for i in range(7):
        a = math.pi / 2 * i / 6
        s, c = 1 - math.cos(a), math.sin(a)  # the front edge rolls over a wide radius, the other edges over 3.5 mm

        def height(x, y, c=c):
            if y < F + 25:
                return 8.5 + (lid(y) - 8.5) * c
            return lid(y) - 3.5 * (1 - c)

        loops.append(geo.xy(outline(3.5 * s, 13.0 * s), height))
    ob = geo.loft("kbcase", loops, m["kbd"])
    geo.shade(ob, math.radians(35))
    return ob


def clusters(keys):
    """The wells of the case, each holding a block of keys."""
    out = {}
    for k in keys:
        x, y = k.x - X0, k.y
        if y < 0:
            g = ("f", 0 if x < 30 else 1 if x < 120 else 2 if x < 205 else 3 if x < 290 else 4)
        elif x > print_art.NUM - 5:
            g = ("num",)
        elif x > print_art.NAV - 5:
            g = ("nav",) if y < 40 else ("up",) if y < 70 else ("cursor",)
        elif y > 70:
            g = ("low", 0 if x < 30 else 1 if x < 240 else 2)
        else:
            g = ("main",)
        out.setdefault(g, []).append(k)
    return out


def keyboard(m, arts):
    keys = print_art.keys()
    kb.assign(keys, arts["keys"])
    for k in keys:
        k.x += X0
    body = case(m)
    tools = []
    for g, ks in clusters(keys).items():
        t = kb.well(ks, -9.5, 24, 0.9, 1.6)
        if g[0] in ("low", "up"):  # these run into the block above or below
            x0, x1 = min(k.x for k in ks) - 0.9, max(k.x + k.w for k in ks) + 0.9
            y0, y1 = (3.6 * kb.U, 5 * kb.U + 0.9) if g[0] == "low" else (3 * kb.U - 0.9, 4.4 * kb.U)
            t = geo.prism("well", geo.rrect(x1 - x0, y1 - y0, 1.6, 2, (x0 + x1) / 2, -(y0 + y1) / 2), "z", -9.5, 24, None)
        tools.append(kb.tilt_onto(t, ANG, Y0, ZC))
    for t in tools:
        geo.cut(body, [t], m["void"])
    caps = keycaps(keys, m["key"], arts["keys"]["white"])
    geo.move(caps, (0, 0, -2.6))
    kb.tilt_onto(caps, ANG, Y0, ZC)
    out = [body, caps]
    up = (0, math.cos(math.radians(ANG)), math.sin(math.radians(ANG)))

    def on(name, w, x, y):
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, w, w / asp, (x, y, lid(y) + 0.12), (1, 0, 0), up, m["decal"], rect))

    on("kb_sgi", 16.4, X0 + 435.6, Y0 + 37.2)
    turn = [2 * math.pi * j / 20 for j in range(20)]
    for i, n in enumerate(("num", "caps", "scroll")):
        x, y = X0 + print_art.NUM + 19.0 + 19.7 * i, Y0 + 20.4
        on("lamp_" + n, 5.7, x, Y0 + 11.8)
        lens = geo.loft("kblamp", [geo.xy([(x + 3.9 * math.cos(t), y + 1.75 * math.sin(t)) for t in turn], lambda px, py, q=q: lid(py) + q) for q in (-0.3, 0.12)], m["dark"], False, True)
        lens["control"] = "lamp_" + n
        out.append(lens)
    out.append(geo.decal("p_kb_label", 62, 34.5, (0, 5, 1.45), (-1, 0, 0), (0, 1, 0), m["print"], arts["kb_label"][0]))
    for s in (-1, 1):
        for y in (F + 14, 58):
            out.append(geo.box("kbfoot", (22, 9, 1.8), (s * 196, y, 0), m["rubber"], 0.5, 1))
    return out


def keycaps(keys, mat, white, dish=0.45, seg=2):
    """All caps in one object: rounded top corners, straight foot hidden in the well, the hollow of the top shaded by its formula."""
    bm = kb.bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    tw0, th0 = print_art.TOPCUT
    nor = {}
    for k in keys:
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2)
        tw, th, back = k.w - tw0, k.h - th0, 0.9
        dz, tilt = {0: (1.0, 6), 1: (0.9, 6), 2: (0.2, 2), 3: (0.0, -2), 4: (0.3, -6)}.get(k.row, (0, 0))
        zt, slope = 9.6 + dz, math.tan(math.radians(tilt))

        def outline(w, h, r, seg=seg, k=k):
            return geo.ell(w, h, k.notch, r, seg) if k.notch else geo.rrect(w, h, r, seg)

        def ring(pts, z, dy, sag=0.0, tw=tw, cx=cx, cy=cy, slope=slope):
            return [bm.verts.new((cx + x, cy + dy + y, z - sag * (1 - (2 * x / tw) ** 2) + (y * slope if z > 4 else 0))) for x, y in pts]

        top = outline(tw + 0.2, th + 0.2, 1.7)
        n = len(top)
        low = ring(top, zt - 0.9, back)
        for v, (x, y) in zip(low, top, strict=True):
            v.co.x, v.co.y = cx + x * (tw + 1.0) / (tw + 0.2), cy + back + y * (th + 1.0) / (th + 0.2)
        rim = ring(outline(tw - 0.5, th - 0.5, 1.5), zt, back, dish)
        foot = [bm.verts.new((cx + sum(top[j][0] for j in g) / len(g), cy + sum(top[j][1] for j in g) / len(g), 0)) for g in [range(i, i + seg + 1) for i in range(0, n, seg + 1)]]
        for i, v in enumerate(foot):  # out to the foot's corners
            x, y = top[i * (seg + 1) + seg // 2]
            v.co.x += math.copysign((tw0 - 0.9) / 2, x) if not k.notch else 0
            v.co.y += math.copysign((th0 - 0.9) / 2, y) - back * 0 if not k.notch else 0
        faces = []
        for j in range(n):
            q, c, d = (j + 1) % n, j // (seg + 1), ((j + 1) % n) // (seg + 1)
            faces.append((bm.faces.new((foot[c], low[q], low[j]) if c == d else (foot[c], foot[d], low[q], low[j])), False))
            faces.append((bm.faces.new((low[j], low[q], rim[q], rim[j])), True))
        faces.append((bm.faces.new(rim), True))
        for v in rim:
            nor[v] = Vector((-8 * dish * (v.co.x - cx) / tw**2, -slope, 1)).normalized()
        u0, v0, u1, v1 = k.rect
        for f, is_top in faces:
            f.smooth = True
            for lp in f.loops:
                a, b = (min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1), min(max((lp.vert.co.y - cy - back) / th + 0.5, 0), 1))
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) if is_top else white[:2]
    kb.bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.normal_update()
    bm.verts.index_update()
    nor = {v.index: q for v, q in nor.items()}
    me = kb.bpy.data.meshes.new("caps")
    bm.to_mesh(me)
    bm.free()
    ob = kb.bpy.data.objects.new("caps", me)
    kb.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(50))
    out = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        if all(v in nor for v in p.vertices):
            for li in p.loop_indices:
                out[li] = nor[me.loops[li].vertex_index]
    me.normals_split_custom_set(out)
    return ob


def normals_of(ob):
    """Remember the smooth normals of `ob`; the returned function gives them back after grooves have been cut in it."""
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc

    me = ob.data
    vs, nor = [v.co.copy() for v in me.vertices], [v.normal.copy() for v in me.vertices]
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    tree = BVHTree.FromPolygons(vs, tri)

    def put(new):
        me = new.data
        out = [Vector(c.vector) for c in me.corner_normals]
        for p in me.polygons:
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                at, _, i, far = tree.find_nearest(co)
                if far > 0.02:
                    continue
                w = poly_3d_calc([vs[v] for v in tri[i]], at)
                q = sum((nor[v] * k for v, k in zip(tri[i], w, strict=True)), Vector()).normalized()
                if q.dot(p.normal) > 0.75:
                    out[li] = q
        me.normals_split_custom_set(out)

    return put


# --- mouse --------------------------------------------------------------------------------------------------------

UNDER = [(355, 330), (500, 278), (650, 244), (780, 232), (900, 230), (1050, 245), (1190, 285), (1215, 420), (1225, 600), (1228, 900), (1232, 1100), (1250, 1250),
         (1280, 1400), (1290, 1500), (1275, 1600), (1240, 1720), (1190, 1840), (1110, 1960), (1010, 2060), (900, 2120), (820, 2132), (720, 2110), (620, 2050), (530, 1960),
         (460, 1840), (400, 1690), (365, 1560), (358, 1480), (366, 1300), (366, 1100), (355, 900), (345, 700), (340, 500)]  # fmt: skip
LABEL = [(455, 1300), (490, 1255), (530, 1275), (640, 1385), (740, 1425), (760, 1530), (815, 1560), (870, 1530), (885, 1420), (985, 1380), (1090, 1250), (1130, 1238),
         (1165, 1300), (1172, 1450), (1130, 1620), (1040, 1770), (920, 1870), (820, 1895), (700, 1850), (570, 1720), (480, 1560), (448, 1420)]  # fmt: skip
SKATES = [[(435, 385), (600, 315), (800, 290), (1000, 300), (1100, 325), (1000, 370), (800, 400), (550, 405)],
          [(515, 1750), (620, 1880), (720, 1940), (830, 1960), (950, 1930), (1060, 1850), (1140, 1760), (1140, 1830), (1050, 1970), (930, 2060), (820, 2090), (700, 2060),
           (590, 1960), (520, 1830)]]  # fmt: skip
JOINTS = [[(78, 452), (118, 462), (185, 485), (300, 545), (458, 600), (580, 615), (700, 605), (780, 560), (838, 492), (884, 440)],
          [(290, 105), (330, 200), (385, 330), (430, 470), (458, 600)], [(512, 110), (560, 200), (620, 320), (665, 460), (697, 605)]]  # fmt: skip
PX = 16.1  # pixels a millimetre in the photo of the underside
MOUSE_H = 37.0


def under(x, y):
    """Point of the underside photo, seen from above."""
    return (-(x - 815) / PX, (1185 - y) / PX)


def mouse(m, arts):
    ring = [under(*p) for p in UNDER]
    whole = smooth([ring[-1], *ring, ring[0], ring[1]], 4.4)
    first = min(range(len(whole) // 3), key=lambda i: math.dist(whole[i], ring[0]))
    last = min(range(len(whole) // 2, len(whole)), key=lambda i: math.dist(whole[i], ring[0]))
    ring = [p for i, p in enumerate(whole[first:last]) if i == 0 or math.dist(p, whole[first + i - 1]) > 0.8]

    def scaled(k):
        return [(x * k, y * k) for x, y in ring]

    def crown(x, y):
        return MOUSE_H - 0.0028 * (y + 9) ** 2 - 0.0075 * (x + 2) ** 2 - 0.05 * x

    out = [geo.loft("mousebase", [geo.xy(scaled(0.93), 0.9), geo.xy(scaled(0.985), 3), geo.xy(scaled(1), 6), geo.xy(scaled(0.995), 9.2)], m["kbd"])]
    out.append(geo.loft("mousegap", [geo.xy(scaled(0.965), z) for z in (8, 11)], m["void"]))
    n = 9
    dome = [geo.xy(scaled(0.985), 9.8)]
    for i in range(1, n):
        a = math.pi / 2 * i / (n - 0.35)
        c, s = math.cos(a) ** 0.58, math.sin(a) ** 0.7
        dome.append(geo.xy(scaled(0.985 * c), lambda x, y, s=s: 9.8 + (crown(x, y) - 9.8) * s))
    c0 = 0.985 * math.cos(math.pi / 2 * (n - 1) / (n - 0.35)) ** 0.58
    dome += [geo.xy(scaled(c0 * q), lambda x, y: crown(x, y)) for q in (0.66, 0.33)]
    body = geo.loft("mousebody", dome, m["kbd"])

    def height(x, y):
        hit, at, _, _ = body.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1)))
        return at.z if hit else 9.0

    def photo(x, y):
        """The joints were read from the photo from above (11.5 px/mm), which sees the mouse a little from its left."""
        t = (y - 118) / 1364
        x0, x1 = 78 + 40 * min(1, t * 4), 715 + 165 * min(1, t * 1.9)
        yy = 57.5 - t * 118
        row = [p[0] for p in ring if abs(p[1] - yy) < 7]
        return (min(row) + (max(row) - min(row)) * (0.02 + 0.96 * (x - x0) / (x1 - x0)), yy)

    tools = []
    for q in [smooth([photo(*p) for p in j], 4.0) for j in JOINTS]:
        loops = []
        for i, (x, y) in enumerate(q):
            a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
            d = math.dist(a, b)
            nx, ny = -(b[1] - a[1]) / d * 0.36, (b[0] - a[0]) / d * 0.36
            z = height(x, y) - 1.3
            loops.append([(x - nx, y - ny, z), (x + nx, y + ny, z), (x + nx, y + ny, 60), (x - nx, y - ny, 60)])
        tools.append(loops)
    round_ = normals_of(body)
    for loops in tools:
        geo.cut(body, [geo.loft("c", loops, None)], m["void"])
    body.data.validate()  # the cuts leave one face twice
    geo.shade(body, math.radians(40))
    round_(body)
    out.append(body)
    x, y = under(768, 232)
    nose = [(15, 9, -5), (14, 8.4, 0), (9, 6.6, 2.2), (5.6, 5.6, 2.8)]
    out.append(geo.loft("mousenose", [geo.xz(geo.rrect(w, h, min(w, h) * 0.45, 4, x, 8.0), y + d) for w, h, d in nose], m["kbd"]))
    # underside: ball ring, ball, label, skates
    c = under(800, 1078)
    out.append(geo.cylinder("ballring", 17.3, 0.75, 2, "z", m["kbd"], c, 30))
    out.append(geo.cylinder("ballhole", 7.2, 0.6, 2, "z", m["void"], c, 20))
    out.append(geo.cylinder("ball", 6.4, 0.4, 2, "z", m["grey"], c, 20, 0.4))
    lab = geo.face("p_mouse_label", [(a, b, 0.8) for a, b in [under(*p) for p in smooth([*LABEL, LABEL[0]], 40.0)[:-1]]], (0, 0, -1), m["print"])
    u0, v0, u1, v1 = arts["mouse_label"][0]
    lay = kb.pl.layer(lab.data, "art").data
    for lp in lab.data.loops:
        p = lab.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 - p.x / 46), v0 + (v1 - v0) * (p.y - under(0, 1895)[1]) / 41)
    out.append(lab)
    out += [geo.prism("skate", [under(*p) for p in q], "z", 0, 1.2, m["grey"]) for q in SKATES]
    return out


def tail():
    """Where the mouse's lead leaves it, in the mouse's own frame."""
    x, y = under(768, 232)
    return (x, y + 2.6, 8.0)
