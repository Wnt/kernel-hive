"""17 inch Apple Studio Display (CRT, graphite, 1999-2000), for the Power Mac G4 and any other Mac of its day.

`display(m, arts)` builds round its own origin: middle of the front edge at y = 0, desk z = 0, front -Y, mm.
MEASURED  outer size 419 x 429 x 480 mm (Apple's specification).
SCALED    side profile, stand, basket, label strip and colours from video frames of the graphite M6496; front and tube
          curvature also from photos of the blueberry version, same mouldings.
The tube is a Diamondtron: curved sideways only.
"""

import math

import art
import geo
import pipeline as pl

from machines import g4_apple as ga

try:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    Vector = BVHTree = None

W, Z0, Z1 = 417.0, 119.0, 472.0
CZ = 298.0
OPEN = (346.0, 262.0)
RASTER = (325.0, 243.8)
APEX, RADIUS = 2.6, 1250.0
CZL, CXL = 183.0, (80, -28)  # middle of the label strip and of its two wells
CABLE = (-28.0, 372.0, 183.0)  # the captive video cable leaves here, straight back

SWATCH = {"sd_white": "#afb5bc", "sd_edge": "#b4bac2", "sd_graph": "#4a5664", "sd_mask": "#0e0f11", "sd_leg": "#cbcfd2",
          "sd_pit": "#8f9496", "sd_cord": "#b8b9b0", "sd_ferrite": "#8f9293", "sd_lamp": "#d6e3d2", "sd_black": "#16171a"}  # fmt: skip


# --- art stage ---------------------------------------------------------------


def sheets(put):
    """Opaque prints: a thin band of the ribbed bezel, stretched up and down, and the label strip of the rear."""
    k = 4.5
    im = art.Image.new("RGB", (round(W * k), 24), (161, 168, 177))
    d = art.ImageDraw.Draw(im)
    x = 0.0
    while x < W:
        d.rectangle((x * k, 0, (x + 1.1) * k, 24), fill=(137, 145, 156))
        d.line(((x + 1.1) * k + 1, 0, (x + 1.1) * k + 1, 24), fill=(183, 189, 196), width=2)
        x += 2.93
    put("sd_label", _label())
    put("sd_ribs", im)
    fl = art.Image.new("RGB", (240, 12), (203, 207, 210))  # faint flutes of the stand
    d = art.ImageDraw.Draw(fl)
    for x in range(12, 240, 24):
        d.rectangle((x, 0, x + 5, 12), fill=(190, 195, 200))
    put("sd_flutes", fl)
    ba = art.Image.new("RGB", (1200, 90), (168, 174, 179))  # clear basket under the case: open ribwork, dark behind
    d = art.ImageDraw.Draw(ba)
    for i in range(60):
        for j in range(4):
            d.rounded_rectangle((i * 20 + 4, 6 + j * 21, i * 20 + 15, 21 + j * 21), 3, fill=(96, 104, 112) if (i + j) % 3 else (120, 128, 135))
    put("sd_basket", ba)


def _label(k=7):
    w, h = 262, 62
    im = art.Image.new("RGB", (w * k, h * k), (214, 219, 224))
    d = art.ImageDraw.Draw(im)
    for j in range(-2, 32):  # the wave pattern
        pts = [(x, (j * 2.2 + 0.75 * math.sin(x / k / 2.6 + (j % 2) * math.pi)) * k) for x in range(0, w * k + 8, 6)]
        d.line(pts, fill=(158, 174, 190), width=round(0.75 * k))
    ink = (44, 49, 57)

    def t(s, x, y, size, spec="Nimbus Sans"):
        p = art.text(s, spec, round(size * k), ink, 0)
        im.paste(p, (round(x * k), round(y * k)), p)

    t("Apple Studio Display", 197, 13, 4.4, "Nimbus Roman")
    t("17-inch display (16.0-inch viewable)", 197, 18.8, 2.5)
    t("Apple Computer, Inc.", 197, 26, 2.5)
    t("Cupertino, California 95014", 197, 29.4, 2.5)
    t("Assembled in Korea", 197, 38.4, 2.5)
    t("Family Number: M6496", 197, 41.8, 2.5)
    t("Complies with the Canadian ICES-003 Class B specifications.  This product complies with DHHS Rules, 21 CFR, Subchapter J.", 97, 54.4, 2.1)
    t("CE", 99, 20, 7, "Nimbus Sans:bold")
    d.ellipse((99.5 * k, 33 * k, 106.5 * k, 40 * k), outline=ink, width=round(0.9 * k))  # approval roundel, its lettering not legible
    d.ellipse((101 * k, 34.5 * k, 105 * k, 38.5 * k), outline=ink, width=round(0.5 * k))
    t("~", 20, 7, 5, "Nimbus Sans:bold")
    return im


def prints(put):
    k = 12
    n = 7 * k
    im = art.Image.new("RGBA", (n, n), (70, 84, 80, 0))
    _power(art.ImageDraw.Draw(im), n)
    put("sd_power", im)
    import apple_art

    im = art.Image.new("RGBA", (420, 420), (57, 68, 80, 0))
    im.putalpha(apple_art.apple_mask(420))
    put("sd_apple", im)
    put("sd_vent", _vent())
    put("sd_marks", _marks())


def _power(d, n):
    c, r, ink = n / 2, n * 0.24, (70, 84, 80, 255)
    d.arc((c - r, c - r, c + r, c + r), -50, 230, fill=ink, width=round(n * 0.06))
    d.line((c, c - n * 0.33, c, c - n * 0.04), fill=ink, width=round(n * 0.06))


def _vent(k=5):
    """One vent row: a shallow pill with three lines of holes."""
    w, h = 300, 19
    im = art.Image.new("RGBA", (w * k, h * k), (92, 106, 118, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((k // 2, k // 2, w * k - k, h * k - k), h * k / 2, fill=(50, 60, 70, 255), outline=(108, 122, 134, 255), width=round(0.7 * k))
    for i in range(48):
        for j in (0, 1, 2):
            x, y = (8 + i * 6.0 + j % 2 * 3.0) * k, (4.5 + j * 5.0) * k
            r = 1.6 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(8, 9, 11, 255))
    return im


def _marks(k=6):
    """Faint tick marks of the touch controls along the lower edge."""
    im = art.Image.new("RGBA", (300 * k, 5 * k), (120, 128, 134, 0))
    d = art.ImageDraw.Draw(im)
    for x in (70, 86, 102, 118, 182, 198, 214, 230):
        d.rounded_rectangle(((x - 2.0) * k, 1.6 * k, (x + 2.0) * k, 2.6 * k), 0.5 * k, fill=(120, 128, 134, 210))
    return im


# --- Blender stage -------------------------------------------------------------


def _bowed(w, z0, z1, rt, rb, y, top=7.0, bot=6.0, side=3.0, n=6, seg=6):
    """Front outline: top and bottom edges bow outwards, sides a little."""
    p = geo.rrect_n(w, z1 - z0, (rb, rt, rt, rb), seg, n, 0, (z0 + z1) / 2)
    mid, h = (z0 + z1) / 2, (z1 - z0) / 2
    out = []
    for x, z in p:
        q, v = 1 - (2 * x / w) ** 2, (z - mid) / h
        dz = (top if v > 0 else -bot) * q * min(1.0, abs(v) ** 3)
        dx = math.copysign(side * (1 - v * v), x) * min(1.0, abs(2 * x / w) ** 3)
        out.append(Vector((x + dx, y(x + dx, z + dz) if callable(y) else y, z + dz)))
    return out


# outline of the housing by depth: y, width, bottom, top, radius top, radius bottom
BODY = [(2.0, W, Z0, Z1, 26, 6), (40, W + 1, Z0 + 1, Z1, 30, 9), (90, W, Z0 + 3, Z1 - 1, 40, 17), (150, 410, Z0 + 5, Z1 - 4, 58, 30), (210, 393, Z0 + 7, Z1 - 11, 76, 44),
        (265, 368, Z0 + 11, Z1 - 22, 92, 56), (315, 335, Z0 + 21, Z1 - 37, 104, 62), (340, 316, Z0 + 32, Z1 - 47, 106, 63), (364, 296, Z0 + 47, Z1 - 58, 104, 62),
        (386, 272, Z0 + 68, Z1 - 71, 92, 60), (403, 244, Z0 + 96, Z1 - 84, 76, 54), (416, 208, Z0 + 129, Z1 - 97, 58, 45), (424, 168, Z0 + 161, Z1 - 107, 39, 34), (429, 104, Z0 + 196, Z1 - 121, 18, 17)]  # fmt: skip


def _slab(y0, z0, y1, z1, t0, t1):
    """Cutter filling the far side of the line (y0, z0)-(y1, z1), from t0 to t1 mm beyond it."""
    dy, dz = y1 - y0, z1 - z0
    ln = math.hypot(dy, dz)
    dy, dz = dy / ln, dz / ln
    q = [(-900, t0), (900, t0), (900, t1), (-900, t1)]
    return geo.prism("s", [(y0 + dy * a - dz * b, z0 + dz * a + dy * b) for a, b in q], "x", -400, 400, None)


def display(m, arts):
    parts = []
    rings = [_bowed(w, a, b, rt, rb, y, 7 * (1 - (y / 440) ** 2), 6 * (1 - y / 440), 3) for y, w, a, b, rt, rb in BODY]
    shell = geo.loft("sd_shell", rings, m["sd_white"], False, True)
    tree = BVHTree.FromPolygons([v.co.copy() for v in shell.data.vertices], [tuple(p.vertices) for p in shell.data.polygons])
    # mouldings: front band, saddle, white rear and underside; 0.9 mm joints
    front = (72, 600, 135, 0)  # 85 mm deep at the top, 122 at the foot
    capped = geo.loft("sd_tmp", rings, m["sd_white"])
    band, rest = geo.part(capped, _slab(*front, 0, 900), m["sd_black"])
    geo.cut(rest, [_slab(*front, -5, 0.9)], m["sd_black"])
    lower, saddle = geo.part(rest, _slab(122, 160, 421, 367, 0, 900), m["sd_black"])
    geo.cut(saddle, [_slab(122, 160, 421, 367, -5, 0.9)], m["sd_black"])
    for i, q in enumerate(saddle.data.materials):
        if q.name == "sd_white":
            saddle.data.materials[i] = m["sd_graph"]
    geo.cut(band, [geo.prism("s", geo.rrect(344, 260, 4, 3, 0, CZ), "y", -10, 60, None)], m["sd_black"])
    geo.cut(lower, [geo.prism("s", _well(cx, CZL), "y", 343, 500, None) for cx in CXL], m["sd_pit"])
    for o, n in ((band, "band"), (lower, "lower"), (saddle, "saddle")):
        geo.shade(o, math.radians(28))
        _silk(o, shell, tree)
        o.name = "caps_sd_" + n  # geo.weigh leaves parts of this name alone, and with them the normals just set
    geo.bpy.data.objects.remove(shell)
    parts += [band, lower, saddle]
    parts += _front(m, arts)
    glass, edge = geo.crt_face(338, 254, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], n=10, vert=0.0, corner=2.0)
    parts.append(edge)

    def onto(p, way, lift=0.55):
        hit = tree.ray_cast(Vector(p), Vector(way))
        if not hit[0]:
            raise ValueError(f"{p} misses the housing")
        n = hit[1] if hit[1].dot(Vector(way)) < 0 else -hit[1]
        return hit[0] + n * lift  # square to the surface, so that nothing dips under it on the steep ends

    # nine vent rows on the top, arched, shorter towards the rear
    for i in range(9):
        y, half = 112 + i * 30, 158 - i * 9.4 - 0.35 * i * i

        def at(u, v, y=y, half=half, i=i):
            x = 2 * u * half
            return onto((x, y - 17 * v + (3 + 1.6 * i) * (2 * u) ** 2, 600), (0, 0, -1), 1.3)

        parts.append(geo.wrap_decal("d_vent", at, m["decal"], arts["sd_vent"][0], 18, 1))
    # apples: both sides of the band, and the large one of the rear
    rect = arts["sd_apple"][0]
    for s in (-1, 1):
        parts.append(ga.mark("d_side", lambda u, v, s=s: onto((s * 400, 53 + s * 46 * u, 337 + 46 * v), (-s, 0, 0)), m["decal"], rect, n=4))
    parts.append(ga.mark("d_rear", lambda u, v: onto((-80 * u, 700, 306 + 76 * v), (0, -1, 0)), m["decal"], rect))
    parts += _rear(m, arts, onto)
    parts += _legs(m, arts)
    return parts, glass


def _silk(ob, shell, tree):
    """Give the cut mouldings the even shading of the uncut housing: cutting leaves long triangles that shade in clouds."""
    from mathutils.interpolate import poly_3d_calc

    src, me = shell.data, ob.data
    vn = [Vector((0, 0, 0)) for _ in src.vertices]
    for p in src.polygons:
        for i in p.vertices:
            vn[i] += p.normal * p.area
    vn = [n.normalized() for n in vn]
    nor = []
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            hit, _n, i, dist = tree.find_nearest(co)
            q = src.polygons[i]
            w = poly_3d_calc([src.vertices[v].co for v in q.vertices], hit)
            n = sum((vn[v] * k for v, k in zip(q.vertices, w, strict=True)), Vector((0, 0, 0))).normalized()
            nor.append(n if dist < 0.1 and n.dot(p.normal) > 0.75 else p.normal.copy())
    me.normals_split_custom_set(nor)


def _facing(ob, way):
    """Turn an open sheet so that its faces look along `way`; one that looks inwards bakes black."""
    way = Vector(way)
    if sum(p.normal.dot(way) * p.area for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def _front(m, arts):
    """Ribbed bezel behind a clear edge, the black mask back to the glass, badge, lamp button."""
    ow, oh = OPEN
    z0, z1 = CZ - oh / 2, CZ + oh / 2

    def tube(x, z):
        return geo.tube_y(x, z, CZ, APEX, RADIUS, 0.0) + 1.0

    edge = geo.loft("sd_edge", [_bowed(W, Z0, Z1, 26, 6, 2.0), _bowed(W - 1.6, Z0 + 0.8, Z1 - 0.8, 25, 5.4, 0.2), _bowed(W - 5, Z0 + 2.5, Z1 - 2.5, 23, 4.2, -0.6),
                                _bowed(W - 12, Z0 + 6, Z1 - 6, 20, 3, 0.0)], m["sd_edge"], False, False)  # fmt: skip
    ribs = geo.loft("sd_ribbed", [_bowed(W - 12, Z0 + 6, Z1 - 6, 20, 3, 0.0), _bowed(ow + 8, z0 - 4, z1 + 4, 5, 5, 0.6, 1, 2, 0)], m["sheet"], False, False)
    u0, v0, u1, v1 = arts["sd_ribs"][0]
    lay = pl.layer(ribs.data, "art").data
    for lp in ribs.data.loops:
        c = ribs.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (c.x / W + 0.5), (v0 + v1) / 2)
    _facing(ribs, (0, -1, 0))
    lip = geo.loft("sd_lip", [_bowed(ow + 8, z0 - 4, z1 + 4, 5, 5, 0.6, 1, 2, 0), _bowed(ow + 6, z0 - 3, z1 + 3, 4, 4, -0.6, 1, 2, 0), _bowed(ow + 2, z0 - 1, z1 + 1, 4, 4, 0.4, 1, 2, 0)], m["sd_edge"], False, False)  # fmt: skip
    _facing(lip, (0, -1, 0))
    mask = geo.loft("sd_maskring", [_bowed(ow + 2, z0 - 1, z1 + 1, 4, 4, 0.4, 1, 2, 0), _bowed(334, CZ - 125, CZ + 125, 4, 4, tube, 0, 0, 0)], m["sd_mask"], False, False)
    parts = [edge, ribs, lip, mask]
    r = arts["sd_apple"][0]
    parts.append(ga.mark("d_front", lambda u, v: (14 * u, -0.2, 137 + 14 * v), m["decal"], r, grow=0.03, n=1, per=1))
    btn = geo.loft("sd_button", [geo.xz([(141 + q * math.cos(t), 141 + q * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(24))], y)
                                 for q, y in ((8.2, 0.6), (8.2, -1.0), (7.4, -1.8), (6.6, -1.6), (3, -1.2))], m["sd_lamp"], False, True)  # fmt: skip
    parts.append(btn)
    parts.append(geo.decal("d_power", 7.5, 7.5, (141, -1.95, 141), (1, 0, 0), (0, 0, 1), m["decal"], arts["sd_power"][0]))
    r, asp = arts["sd_marks"]
    parts.append(geo.decal("d_marks", 300, 5, (0, -0.62, 125.2), (1, 0, 0), (0, 0, 1), m["decal"], r))
    return parts


def _well(cx, cz):
    return geo.rrect_n(66, 33, 16, 5, 3, cx, cz)


def _rear(m, arts, onto):
    """Label strip with its two oval wells: C14 inlet on the left, captive video cable on the right (seen from behind)."""
    cz, w, h = CZL, 250.0, 48.0  # it leans with the housing: 62 mm along the surface
    pill = geo.rrect_n(w, h, h / 2 - 0.5, 5, 5)
    u0, v0, u1, v1 = arts["sd_label"][0]
    n = 34
    bm = geo.bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    half = [h / 2 * math.sqrt(max(0.0, 1 - max(0.0, (abs(x) - (w / 2 - h / 2)) / (h / 2)) ** 2)) for x in (w * (i / n - 0.5) for i in range(n + 1))]
    grid = []
    for i in range(n + 1):
        x = w * (i / n - 0.5)
        grid.append([(bm.verts.new(onto((-x, 700, cz + z), (0, -1, 0), 1.0)), x, z) for z in (half[i] * (j / 3 - 1) for j in range(7))])
    for a, b in zip(grid, grid[1:], strict=False):
        for j in range(6):
            q = [a[j], b[j], b[j + 1], a[j + 1]]
            if (q[0][0].co - q[3][0].co).length < 1e-4:
                q.pop(3)
            elif (q[1][0].co - q[2][0].co).length < 1e-4:
                q.pop(2)
            f = bm.faces.new([v[0] for v in q])
            for lp, v in zip(f.loops, q, strict=True):
                lp[lay].uv = (u0 + (u1 - u0) * (v[1] / 262 + 0.5), v0 + (v1 - v0) * (v[2] / 50 + 0.5))
    me = geo.bpy.data.meshes.new("sd_strip")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    strip = geo.bpy.data.objects.new("sd_strip", me)
    geo.bpy.context.collection.objects.link(strip)
    me.materials.append(m["sheet"])
    geo.cut(strip, [geo.prism("s", _well(cx, cz), "y", 300, 500, None) for cx in CXL])
    parts = [strip]
    rim = [[onto((x * k, 700, cz + z * q), (0, -1, 0), d) for x, z in pill] for k, q, d in ((1.02, 1.09, 0.0), (1.014, 1.07, 1.4), (0.994, 0.98, 1.4), (0.99, 0.965, 0.9))]
    parts.append(_facing(geo.loft("sd_piping", rim, m["sd_edge"], False, False), (0, 1, 0)))
    for cx in CXL:
        o = _well(cx, cz)
        lip = [onto((x, 700, z), (0, -1, 0), 1.0) for x, z in o]
        out = [Vector((cx + (p.x - cx) * 1.05, p.y - 0.4, cz + (p.z - cz) * 1.08)) for p in lip]
        up = [Vector((p.x, p.y + 1.3, p.z)) for p in lip]
        inn = [Vector((cx + (p.x - cx) * 0.93, p.y + 0.4, cz + (p.z - cz) * 0.88)) for p in lip]
        parts.append(geo.loft("sd_well", [out, up, inn], m["sd_edge"], False, False))
        floor = [Vector((cx + (p.x - cx) * 0.86, 345.0, cz + (p.z - cz) * 0.74)) for p in lip]
        well = geo.loft("sd_wellin", [inn, floor], m["sd_pit"], False, True)
        parts.append(_facing(well, (0, 1, 0)))
    parts.append(geo.box("sd_inlet", (30, 14, 21), (CXL[0], 352, cz - 10.5), m["sd_black"], 2, 2))
    parts.append(geo.box("sd_inletin", (24, 14.2, 15.4), (CXL[0], 352.1, cz - 7.7), m["sd_mask"], 2, 2))
    for dx, dz in ((-7, 2), (7, 2), (0, -2.2)):
        parts.append(geo.box("sd_blade", (1.6, 13, 4), (CXL[0] + dx, 355, cz + dz - 2), m["steel"], 0))
    parts.append(geo.cylinder("sd_relief", 5.6, 345, 372, "y", m["sd_cord"], (CABLE[0], CABLE[2]), 12, 1.0))
    return parts


def cord_plug(m):
    """The C13 plug of the mains cord in the left-hand well; the cord leaves at the returned point."""
    x, y, z = CXL[0], 360.0, CZL
    s = [(25, 18, 3, y), (25, 18, 3, y + 20), (22, 16, 6, y + 26), (14, 13, 6, y + 38), (10, 10, 4.9, y + 40), (9, 9, 4.4, y + 60)]
    loops = [geo.xz(geo.rrect(w, h, min(r, w * 0.49, h * 0.49), 3, x, z), d) for w, h, r, d in s]
    ob = geo.loft("sd_c13", loops, m["sd_black"])
    geo.shade(ob, math.radians(38))
    return ob, (x, y + 58, z)


def _girth(t):
    """Width and thickness of a leg, t = 0 at the waist and 1 on the desk."""
    if t > 0.96:  # rounded end
        return (52, 20) if t < 1 else (43, 12)
    return 56 + 66 * (1 - t) ** 2.2, 28 - 6 * t


def _drop(t):
    return 5 + 86 * (1 - t**2.7)


def _front_leg(t):
    return 202 * (0.5 * t + 0.5 * math.sin(math.pi / 2 * t)), 152 - 108 * abs(t) ** 1.4, _drop(abs(t))


def _across(t):
    return 0.58 * max(-1, min(1, 1.8 * t)), 0.81, 0


def _rear_leg(t):
    return 0, 160 + 228 * (0.6 * t + 0.4 * math.sin(math.pi / 2 * t)), _drop(t)


def _legs(m, arts):
    """Tripod: three thick arched legs that grow out of one round waist, and the clear basket of the case above it."""
    parts = []
    cy, n = 178.0, 22

    def turned(name, prof, mat):
        loops = [[(r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)] for r, z in prof]
        ob = geo.loft(name, loops, mat)
        geo.shade(ob, math.radians(50))
        parts.append(ob)

    turned("sd_waist", [(70, 89), (77, 91), (80, 95), (79, 100), (76, 104), (75, 106)], m["sd_leg"])

    def basket(u, v):
        t = v + 0.5
        a = 2 * math.pi * u
        r, z = 77 + 50 * t, 103 + 25 * t**0.8 + 14 * t * max(0.0, math.sin(a)) ** 2  # the case rises to the rear
        return Vector((r * math.cos(a), cy + r * math.sin(a), z))

    parts.append(_facing(geo.wrap_decal("sd_basket", basket, m["sheet"], arts["sd_basket"][0], 24, 3), (0, 0, -1)))

    def limb(name, path, size, side):
        loops = []
        for i, p in enumerate(path):
            a, b = Vector(path[max(0, i - 1)]), Vector(path[min(len(path) - 1, i + 1)])
            d = (b - a).normalized()
            s = Vector(side[i])
            s = (s - d * s.dot(d)).normalized()
            q = d.cross(s)
            q = q if q.z > 0 else -q
            w, t = size[i]
            sect = geo.rrect(w, t, t * 0.47, 3)
            loops.append([Vector(p) + s * x + q * z for x, z in sect])
            for v in loops[-1]:
                v.z = max(v.z, 0.4)  # flat foot; whatever dips into the desk bakes black
        ob = geo.loft(name, loops, m["sheet"])
        geo.shade(ob, math.radians(50))
        parts.append(ob)
        # faint flutes on the outside, printed; the rest takes the plain colour at the edge of the same picture
        u0, v0, u1, v1 = arts["sd_flutes"][0]
        n = len(sect)
        top = max(z for _x, z in sect)
        on_top = {k for k, (_x, z) in enumerate(sect) if z > top - 1e-4}
        lo, hi = min(sect[k][0] for k in on_top), max(sect[k][0] for k in on_top)
        lay = pl.layer(ob.data, "art").data
        for f in ob.data.polygons:
            ks = [v % n for v in f.vertices]
            flat = len(ks) == 4 and all(k in on_top for k in ks)
            for li, k in zip(f.loop_indices, ks, strict=True):
                u = 0.02 + 0.96 * (sect[k][0] - lo) / (hi - lo) if flat else 0.02
                lay[li].uv = (u0 + (u1 - u0) * u, (v0 + v1) / 2)

    ts = [0, 0.16, 0.32, 0.48, 0.63, 0.76, 0.87, 0.95, 0.985, 1.0]

    # the two front legs are one arch from foot to foot, broad in the middle
    both = [-t for t in ts[:0:-1]] + ts
    limb("sd_leg", [_front_leg(t) for t in both], [_girth(abs(t)) for t in both], [_across(t) for t in both])
    limb("sd_legr", [_rear_leg(t) for t in ts], [_girth(t) for t in ts], [(1, 0, 0)] * len(ts))
    return parts


def far(m, k):
    """Housing for the far version."""
    rings = [_bowed(w, a, b, rt, rb, y, 6, 5, 3, 1, 3) for y, w, a, b, rt, rb in BODY[::2]]
    out = [geo.loft("f", [_bowed(OPEN[0], CZ - 131, CZ + 131, 4, 4, 8.0, 0, 0, 0, 1, 3), _bowed(OPEN[0] + 8, CZ - 135, CZ + 135, 4, 4, 0.2, 0, 0, 0, 1, 3), *rings], k, False, True)]
    for path, side, ts in ((_front_leg, _across, (-1, -0.8, -0.55, -0.25, 0.25, 0.55, 0.8, 1)), (_rear_leg, lambda t: (1, 0, 0), (0.1, 0.4, 0.65, 0.85, 1))):
        loops = []
        for t in ts:
            a, b = Vector(path(max(t - 0.05, ts[0]))), Vector(path(min(t + 0.05, 1)))
            d = (b - a).normalized()
            s = Vector(side(t))
            s = (s - d * s.dot(d)).normalized()
            q = d.cross(s)
            q = q if q.z > 0 else -q
            w, h = _girth(min(abs(t), 0.95))
            w, h = w / 2 + 0.5, h / 2 + 0.8  # just outside the near version, whose picture it takes
            loops.append([Vector(path(t)) + s * x + q * z for x, z in ((-w, -h), (w, -h), (w, h), (-w, h))])
        out.append(geo.loft("f", loops, k, False, False))
    return out
