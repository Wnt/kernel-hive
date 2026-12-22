"""17 inch Apple Studio Display (CRT, graphite, 1999-2000), for the Power Mac G4 and any other Mac of its day.

`display(m, arts)` builds round its own origin: middle of the front edge at y = 0, desk z = 0, front -Y, mm.
MEASURED  outer size 419 x 429 x 480 mm (Apple's specification).
SCALED    front, vents, legs, label strip and tube curvature from photos of the blueberry model M6496, same mouldings.
ESTIMATED the graphite colours, the side profile (photo requests 64 and 65).
The tube is a Diamondtron: curved sideways only.
"""

import math

import art
import geo
import pipeline as pl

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
CABLE = (-36.0, 406.0, 176.0)  # the captive video cable leaves here, straight back

SWATCH = {"sd_white": "#8e949f", "sd_edge": "#969ca8", "sd_graph": "#3a4552", "sd_mask": "#0e0f11", "sd_leg": "#9da2ad",
          "sd_pit": "#8f9496", "sd_cord": "#b8b9b0", "sd_ferrite": "#77797a", "sd_lamp": "#d6e3d2", "sd_black": "#16171a"}  # fmt: skip


# --- art stage ---------------------------------------------------------------


def sheets(put):
    """Opaque prints: a thin band of the ribbed bezel, stretched up and down, and the label strip of the rear."""
    k = 4.5
    im = art.Image.new("RGB", (round(W * k), 24), (131, 137, 149))
    d = art.ImageDraw.Draw(im)
    x = 0.0
    while x < W:
        d.rectangle((x * k, 0, (x + 1.1) * k, 24), fill=(109, 115, 128))
        d.line(((x + 1.1) * k + 1, 0, (x + 1.1) * k + 1, 24), fill=(151, 157, 169), width=2)
        x += 2.93
    put("sd_label", _label())
    put("sd_ribs", im)


def _label(k=7):
    w, h = 262, 46
    im = art.Image.new("RGB", (w * k, h * k), (202, 207, 210))
    d = art.ImageDraw.Draw(im)
    for j in range(-2, 24):  # the wave pattern
        pts = [(x, (j * 2.2 + 0.75 * math.sin(x / k / 2.6 + (j % 2) * math.pi)) * k) for x in range(0, w * k + 8, 6)]
        d.line(pts, fill=(140, 151, 160), width=round(0.75 * k))
    ink = (36, 40, 46)

    def t(s, x, y, size, spec="Nimbus Sans:italic"):
        p = art.text(s, spec, round(size * k), ink, 0)
        im.paste(p, (round(x * k), round(y * k)), p)

    t("Apple Studio Display", 207, 9, 4.6, "Nimbus Roman:italic")
    t("17-inch display (16.0-inch viewable)", 207, 14.2, 2.9)
    t("Apple Computer, Inc.", 207, 20.2, 2.7)
    t("Cupertino, California 95014", 207, 23.6, 2.7)
    t("Assembled in Korea", 207, 29.4, 2.7)
    t("This product complies with DHHS Rules, 21 CFR, Subchapter J", 120, 41, 2.5)
    t("CE", 107, 24, 7, "Nimbus Sans:bold")
    t("~", 66, 2.5, 6, "Nimbus Sans:bold")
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
BODY = [(2.0, W, Z0, Z1, 26, 14), (40, W + 1, Z0 + 1, Z1, 30, 16), (90, W, Z0 + 3, Z1 - 1, 40, 22), (150, 410, Z0 + 6, Z1 - 4, 58, 32), (210, 392, Z0 + 10, Z1 - 12, 76, 42),
        (265, 362, Z0 + 14, Z1 - 24, 92, 52), (315, 322, Z0 + 18, Z1 - 41, 104, 60), (340, 300, Z0 + 20, Z1 - 52, 108, 62), (364, 274, Z0 + 23, Z1 - 66, 106, 62),
        (386, 246, Z0 + 28, Z1 - 83, 98, 60), (403, 216, Z0 + 35, Z1 - 100, 88, 56), (416, 182, Z0 + 46, Z1 - 119, 74, 50), (424, 144, Z0 + 61, Z1 - 140, 56, 42), (429, 84, Z0 + 86, Z1 - 168, 34, 28)]  # fmt: skip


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
    lower, saddle = geo.part(rest, _slab(122, 160, 410, 385, 0, 900), m["sd_black"])
    geo.cut(saddle, [_slab(122, 160, 410, 385, -5, 0.9)], m["sd_black"])
    for i, q in enumerate(saddle.data.materials):
        if q.name == "sd_white":
            saddle.data.materials[i] = m["sd_graph"]
    geo.cut(band, [geo.prism("s", geo.rrect(344, 260, 4, 3, 0, CZ), "y", -10, 60, None)], m["sd_black"])
    geo.bpy.data.objects.remove(shell)
    geo.cut(lower, [geo.prism("s", _well(cx, 176.0), "y", 379, 500, None) for cx in (72, -32)], m["sd_pit"])
    for o in (band, lower, saddle):
        geo.shade(o, math.radians(28))
    parts += [band, lower, saddle]
    parts += _front(m, arts)
    glass, edge = geo.crt_face(338, 254, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], n=10, vert=0.0, corner=2.0)
    parts.append(edge)

    def onto(p, way, lift=0.55):
        hit = tree.ray_cast(Vector(p), Vector(way))
        return hit[0] - Vector(way) * lift if hit[0] else Vector(p)

    # nine vent rows on the top, arched, shorter towards the rear
    for i in range(9):
        y, half = 112 + i * 30, 158 - i * 9.4 - 0.35 * i * i

        def at(u, v, y=y, half=half, i=i):
            x = 2 * u * half
            return onto((x, y - 17 * v + (3 + 1.6 * i) * (2 * u) ** 2, 600), (0, 0, -1), 1.3)

        parts.append(geo.wrap_decal("d_vent", at, m["decal"], arts["sd_vent"][0], 18, 2))
    # apples: both sides of the band, and the large one of the rear
    rect = arts["sd_apple"][0]
    for s in (-1, 1):
        parts.append(geo.wrap_decal("d_side", lambda u, v, s=s: onto((s * 400, 53 + s * 46 * u, 318 + 46 * v), (-s, 0, 0)), m["decal"], rect, 3, 4))
    parts.append(geo.wrap_decal("d_rear", lambda u, v: onto((-82 * u, 700, 292 + 82 * v), (0, -1, 0)), m["decal"], rect, 8, 8))
    parts += _rear(m, arts, onto)
    parts += _legs(m, arts)
    return parts, glass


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

    edge = geo.loft("sd_edge", [_bowed(W, Z0, Z1, 26, 14, 2.0), _bowed(W - 1.6, Z0 + 0.8, Z1 - 0.8, 25, 13, 0.2), _bowed(W - 5, Z0 + 2.5, Z1 - 2.5, 23, 11, -0.6),
                                _bowed(W - 12, Z0 + 6, Z1 - 6, 20, 8, 0.0)], m["sd_edge"], False, False)  # fmt: skip
    ribs = geo.loft("sd_ribbed", [_bowed(W - 12, Z0 + 6, Z1 - 6, 20, 8, 0.0), _bowed(ow + 8, z0 - 4, z1 + 4, 5, 5, 0.6, 1, 2, 0)], m["sheet"], False, False)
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
    r, asp = arts["sd_apple"]
    parts.append(geo.decal("d_front", 14 * asp, 14, (0, -0.2, 137), (1, 0, 0), (0, 0, 1), m["decal"], r))
    btn = geo.loft("sd_button", [geo.xz([(141 + q * math.cos(t), 141 + q * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(24))], y)
                                 for q, y in ((8.2, 0.6), (8.2, -1.0), (7.4, -1.8), (6.6, -1.6), (3, -1.2))], m["sd_lamp"], False, True)  # fmt: skip
    parts.append(btn)
    parts.append(geo.decal("d_power", 7.5, 7.5, (141, -1.95, 141), (1, 0, 0), (0, 0, 1), m["decal"], arts["sd_power"][0]))
    r, asp = arts["sd_marks"]
    parts.append(geo.decal("d_marks", 300, 5, (0, -0.62, 125.2), (1, 0, 0), (0, 0, 1), m["decal"], r))
    return parts


def _well(cx, cz):
    return geo.rrect_n(78, 34, 16.5, 5, 3, cx, cz)


def _rear(m, arts, onto):
    """Label strip with its two oval wells: C14 inlet on the left, captive video cable on the right (seen from behind)."""
    cz, w, h = 176.0, 250.0, 44.0
    pill = geo.rrect_n(w, h, h / 2 - 0.5, 5, 5)
    u0, v0, u1, v1 = arts["sd_label"][0]
    n = 40
    bm = geo.bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    half = [h / 2 * math.sqrt(max(0.0, 1 - max(0.0, (abs(x) - (w / 2 - h / 2)) / (h / 2)) ** 2)) for x in (w * (i / n - 0.5) for i in range(n + 1))]
    grid = []
    for i in range(n + 1):
        x = w * (i / n - 0.5)
        grid.append([(bm.verts.new(onto((-x, 700, cz + z), (0, -1, 0))), x, z) for z in (half[i] * (j / 3 - 1) for j in range(7))])
    for a, b in zip(grid, grid[1:], strict=False):
        for j in range(6):
            q = [a[j], b[j], b[j + 1], a[j + 1]]
            if (q[0][0].co - q[3][0].co).length < 1e-4:
                q.pop(3)
            elif (q[1][0].co - q[2][0].co).length < 1e-4:
                q.pop(2)
            f = bm.faces.new([v[0] for v in q])
            for lp, v in zip(f.loops, q, strict=True):
                lp[lay].uv = (u0 + (u1 - u0) * (v[1] / 262 + 0.5), v0 + (v1 - v0) * (v[2] / 46 + 0.5))
    me = geo.bpy.data.meshes.new("sd_strip")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    strip = geo.bpy.data.objects.new("sd_strip", me)
    geo.bpy.context.collection.objects.link(strip)
    me.materials.append(m["sheet"])
    geo.cut(strip, [geo.prism("s", _well(cx, cz), "y", 300, 500, None) for cx in (72, -32)])
    parts = [strip]
    rim = [onto((x, 700, cz + z), (0, -1, 0)) for x, z in pill]
    parts.append(geo.tube("sd_piping", [*rim, rim[0]], 0.9, m["sd_edge"], 5, 1))
    for cx in (72, -32):
        o = _well(cx, cz)
        lip = [onto((x, 700, z), (0, -1, 0)) for x, z in o]
        out = [Vector((cx + (p.x - cx) * 1.05, p.y - 0.4, cz + (p.z - cz) * 1.08)) for p in lip]
        up = [Vector((p.x, p.y + 1.3, p.z)) for p in lip]
        inn = [Vector((cx + (p.x - cx) * 0.93, p.y + 0.4, cz + (p.z - cz) * 0.88)) for p in lip]
        parts.append(geo.loft("sd_well", [out, up, inn], m["sd_edge"], False, False))
        floor = [Vector((cx + (p.x - cx) * 0.8, 380.0, cz + (p.z - cz) * 0.74)) for p in lip]
        well = geo.loft("sd_wellin", [inn, floor], m["sd_pit"], False, True)
        parts.append(_facing(well, (0, 1, 0)))
    parts.append(geo.box("sd_inlet", (30, 12, 23), (72, 383, cz - 11.5), m["sd_black"], 2, 2))
    parts.append(geo.box("sd_inletin", (24, 12.2, 16.4), (72, 383.1, cz - 8.2), m["sd_mask"], 2, 2))
    for dx, dz in ((-7, 2), (7, 2), (0, -2.2)):
        parts.append(geo.box("sd_blade", (2, 13, 4), (72 + dx, 387, cz + dz - 2), m["steel"], 0))
    return parts


def cord_plug(m):
    """The C13 plug of the mains cord in the left-hand well; the cord leaves at the returned point."""
    x, y, z = 72.0, 402.0, 176.0
    s = [(25, 18, 3, y), (25, 18, 3, y + 20), (22, 16, 6, y + 26), (14, 13, 6, y + 38), (10, 10, 4.9, y + 40), (9, 9, 4.4, y + 60)]
    loops = [geo.xz(geo.rrect(w, h, min(r, w * 0.49, h * 0.49), 3, x, z), d) for w, h, r, d in s]
    ob = geo.loft("sd_c13", loops, m["sd_black"])
    geo.shade(ob, math.radians(38))
    return ob, (x, y + 58, z)


def _legs(m, arts):
    """Tripod: two arched legs in front, one long leg at the rear."""

    def limb(name, path, w, t, side):
        loops, norms, sides = [], [], []
        for i, p in enumerate(path):
            a, b = Vector(path[max(0, i - 1)]), Vector(path[min(len(path) - 1, i + 1)])
            d = (b - a).normalized()
            s = Vector(side)
            s = (s - d * s.dot(d)).normalized()
            n = d.cross(s)
            norms.append(n)
            sides.append(s)
            k = i / (len(path) - 1)
            ww, tt = w[0] + (w[1] - w[0]) * k, t[0] + (t[1] - t[0]) * k
            loops.append([Vector(p) + s * x + n * z for x, z in geo.rrect(ww, tt, min(tt * 0.45, 7), 3)])
        ob = geo.loft(name, loops, m["sd_leg"])
        geo.shade(ob, math.radians(40))
        parts.append(ob)
        u0, v0, u1, v1 = arts["sd_ribs"][0]
        up = [n if n.z > 0 else -n for n in norms]

        def flute(u, v):  # long flutes on the outside, printed
            f = (v + 0.5) * (len(path) - 1)
            i = min(len(path) - 2, int(f))
            q = f - i
            a, b = (Vector(path[j]) + sides[j] * u * 0.72 * (w[0] + (w[1] - w[0]) * j / (len(path) - 1)) + up[j] * ((t[0] + (t[1] - t[0]) * j / (len(path) - 1)) / 2 + 0.8) for j in (i, i + 1))
            return a.lerp(b, q)

        parts.append(_facing(geo.wrap_decal("sd_flute", flute, m["sheet"], (u0, v0, u0 + (u1 - u0) * 0.064, v1), 1, len(path) - 1), (0, 0, 1)))

    parts = []
    parts.append(geo.box("sd_hub", (210, 170, 30), (0, 160, 96), m["sd_leg"], 8, 3))
    for s in (-1, 1):
        path = []
        for i in range(10):
            t = i / 9
            path.append((s * (24 + 178 * (0.55 * t + 0.45 * math.sin(math.pi / 2 * t))), 125 - 85 * t, 5 + 99 * (1 - t**2.4)))
        limb("sd_leg", path, (66, 50), (20, 14), (0.3 * s, 1, 0))
        parts.append(geo.cylinder("sd_foot", 11, 0, 3, "z", m["sd_pit"], (s * 198, 42), 14))
    path = [(0, 215 + 175 * (i / 11) ** 1.1, 118 - 113 * (i / 11) ** 2.4) for i in range(12)]
    limb("sd_legr", path, (64, 58), (22, 13), (1, 0, 0))
    parts.append(geo.cylinder("sd_foot", 14, 0, 3, "z", m["sd_pit"], (0, 386), 14))
    return parts


def far(m, k):
    """Housing for the far version."""
    rings = [_bowed(w, a, b, rt, rb, y, 6, 5, 3, 1, 3) for y, w, a, b, rt, rb in BODY[::2]]
    out = [geo.loft("f", [_bowed(OPEN[0], CZ - 131, CZ + 131, 4, 4, 8.0, 0, 0, 0, 1, 3), _bowed(OPEN[0] + 8, CZ - 135, CZ + 135, 4, 4, 0.2, 0, 0, 0, 1, 3), *rings], k, False, True)]
    for s in (-1, 1):
        q = [(60, 100, 116), (140, 66, 92), (185, 50, 52), (202, 42, 0)]
        out.append(geo.loft("f", [[Vector((s * (x + a), y + b, z)) for a, b in ((-8, -20), (8, -20), (8, 20), (-8, 20))] for x, y, z in q], k, False, False))
    q = [(220, 118), (330, 88), (375, 40), (392, 0)]
    out.append(geo.loft("f", [[Vector((a, y + b, z)) for a, b in ((-30, -8), (30, -8), (30, 8), (-30, 8))] for y, z in q], k, False, False))
    return out
