"""Commodore desk mates shared by the 8-bit machines: 1702 monitor and 1541 drive.
Origins: monitor at its front plane, drive at its middle; both stand on z = 0.

MEASURED   1702: 373 W x 363 H x 409 D mm (specification page of the German user manual).
SECONDARY  1541: 97 H x 200 W x 374 D mm (c64-wiki, Wikipedia).
SCALED     1702 front from Commons "Commodore 1702 (made by JVC) front.jpg", rear from
           "... back.jpg", flanks and top from "Commodore 1702 Video Monitor.jpg".
           1541 from "Commodore-64-1541-Floppy-Drive-01/02.jpg" and
           "Commodore64 fdd1541 back.jpg".
ESTIMATED  1702 depth split between cream shell and dark back, all depths of relief.
"""

import math

import geo
import pipeline as pl
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

MW, MH, MD = 373.0, 363.0, 409.0
RASTER = (282.0, 211.5)


def materials(a):
    g = {"grain": a}
    return {
        "mon": pl.material("mon", "#b3aa9d", 0.55, normal=0.2, **g),
        "rib": pl.material("rib", "#91887a", 0.7),
        "monrib": pl.material("monrib", "#8a8277", 0.7),
        "monline": pl.material("monline", "#6f685d", 0.7),
        "bezel": pl.material("bezel", "#2b2725", 0.5, normal=0.2, **g),
        "back": pl.material("back", "#3d3834", 0.6, **g),
        "fd": pl.material("fd", "#c6bca6", 0.56, normal=0.2, **g),
        "brown": pl.material("brown", "#403633", 0.6, normal=0.12, **g),
        "black": pl.material("black", "#1f1f20", 0.5),
        "dark": pl.material("dark", "#1c1917", 0.7),
        "void": pl.material("void", "#070707", 0.8),
        "socket": pl.material("socket", "#2f2f31", 0.5),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "cable": pl.material("cable", "#1d1d1e", 0.5),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/c64_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.36, tex=f"{a}/c64_decals.png"),
        "flat": pl.material("flat", "#ffffff", 0.75, tex=f"{a}/c64_decals.png"),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#2c3533", 0.12),
        "yellow": pl.material("yellow", "#c9a52c", 0.4),
        "red": pl.material("red", "#8c1d18", 0.3),
        "white": pl.material("white", "#d8d6cf", 0.4),
        "green": pl.material("green", "#1d6b35", 0.2),
    }


def plate(m, arts, name, w, h, at, right=(1, 0, 0), up=(0, 0, 1)):
    return geo.decal("p_" + name, w, h, at, right, up, m["plate"], arts[name][0])


def rounded(m, arts, name, w, h, r, at, right, up):
    """Like plate(), with round corners."""
    u0, v0, u1, v1 = arts[name][0]
    right, up, at = Vector(right).normalized(), Vector(up).normalized(), Vector(at)
    pts = geo.rrect(w, h, r, 5)
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    f = bm.faces.new([bm.verts.new(at + right * x + up * y) for x, y in pts])
    for lp, (x, y) in zip(f.loops, pts, strict=True):
        lp[lay].uv = (u0 + (u1 - u0) * (x / w + 0.5), v0 + (v1 - v0) * (y / h + 0.5))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("p_" + name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["plate"])
    return ob


def swatch(parts, uv, mat):
    """Move every face in a plain colour to `mat`, sampling that colour's patch in the atlas."""
    for ob in parts:
        me = ob.data
        old = [x and x.name for x in me.materials]
        if not any(n in uv for n in old):
            continue
        lay = pl.layer(me, "art").data
        new, index = [], []
        for p in me.polygons:
            n = old[p.material_index]
            x = mat if n in uv else me.materials[p.material_index]
            if n in uv:
                for li in p.loop_indices:
                    lay[li].uv = uv[n]
            if x not in new:
                new.append(x)
            index.append(new.index(x))
        me.materials.clear()
        for x in new:
            me.materials.append(x)
        me.polygons.foreach_set("material_index", index)


def paint(ob, mat, test):
    """Give the faces that pass `test` another material."""
    ob.data.materials.append(mat)
    for f in ob.data.polygons:
        if test(f):
            f.material_index = len(ob.data.materials) - 1


def bowed(w, h, r, y, cz, bow=0.0, n=6, seg=4):
    """Rounded rectangle in the front plane whose sides bulge by `bow`, like a tube mask."""
    p = geo.rrect(w, h, r, seg)
    out = []
    for i, a in enumerate(p):
        b = p[(i + 1) % len(p)]
        out.append(a)
        if (i + 1) % (seg + 1) == 0:
            out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n)]
    res = []
    for x, z in out:
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bow * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bow * (1 - (2 * x / w) ** 2), z)
        res.append((x, z + cz))
    return geo.xz(res, y)


def rca(m, x, z, y, d, core, r=6.2):
    """Phono socket facing d (-1 front, +1 rear)."""
    o = [geo.cylinder("rw", r, y - 0.6, y + 0.6, "y", m["black"], (x, z), 24)]
    a, b = sorted((y, y + d * 5))
    o.append(geo.cylinder("rs", 4.2, a, b, "y", m["steel"], (x, z), 20, 0.4))
    a, b = sorted((y, y + d * 5.3))
    o.append(geo.cylinder("ri", 3.1, a, b, "y", m[core], (x, z), 16))
    a, b = sorted((y, y + d * 5.6))
    return [*o, geo.cylinder("rh", 1.4, a, b, "y", m["void"], (x, z), 10)]


# --- 1702 -------------------------------------------------------------------


def monitor1702(m, arts):
    oz = 7.0  # everything measured from the lower edge of the base, which stands on feet
    gz = 207 + oz
    parts = []
    # cream frame, then the deep dark bezel inside it
    fz = 209.5 + oz

    def fl(w, h, r, y, cz=fz):
        return geo.xz(geo.rrect(w, h, r, 5, 0, cz), y)

    frame = [fl(358, 278, 4, 9), fl(358, 278, 4, 1.4), fl(359.4, 279.4, 4.4, 0.4), fl(361, 281, 5, 0)]
    frame += [fl(MW - 2 * i, 293 - 2 * i, 6 - i * 0.5, y) for i, y in geo.edge_arc(2.6, 3)]
    frame += [fl(MW, 293, 6, 41.4), fl(MW - 3, 290, 5, 42.2)]
    parts.append(geo.loft("frame", frame, m["mon"], False, False))
    b = [(271, 205, 13, 47, gz, 5.0), (274, 208, 13, 39, gz, 5.0), (285, 219, 8, 36.5, gz, 1.5),
         (301, 231, 6, 33.5, fz + 1, 0), (303, 233, 6, 31.5, fz + 1, 0), (331, 243, 5, 5.2, fz + 1, 0),
         (334, 245.5, 5, 3.6, fz + 1, 0), (355, 275, 4, 3.4, fz, 0), (357, 277, 4, 5.0, fz, 0), (357, 277, 4, 9, fz, 0)]  # fmt: skip
    bez = geo.loft("bezel", [bowed(w, h, r, y, cz, bow) for w, h, r, y, cz, bow in b], m["bezel"], False, False)
    geo.shade(bez, math.radians(26))
    parts.append(bez)
    glass, edge = geo.crt_glass(292, 226, 17, 58, gz, RASTER, m["screen"], m["tube"])
    parts.append(edge)
    parts += chin(m, arts, oz)
    parts += body(m, oz)
    parts += rear1702(m, arts, oz)
    parts.append(geo.box("base", (342, 200, 8), (0, 126, oz - 4.5), m["mon"], 1.5, 2))
    parts.append(geo.box("skirt", (290, 134, 38), (0, 300, 4), m["back"], 3, 2))
    for sx in (-1, 1):
        for y in (40, 330):
            parts.append(geo.cylinder("foot", 9, 0, 4, "z", m["dark"], (sx * 132, y), 18))
    return parts, glass


def chin(m, arts, oz):
    p, h = [], MW / 2 - 2
    up = [(42, 62.6 + oz), (11, 62.6 + oz), (5, 39.5 + oz), (2.4, 38 + oz), (2.4, 37 + oz), (42, 37 + oz)]
    p.append(geo.prism("strip", up, "x", -h, h, m["mon"], 0.7, 2))
    low = [(42, 36.2 + oz), (2.0, 36.2 + oz), (2.0, 13 + oz), (5.5, 9.5 + oz), (42, 9.5 + oz)]
    p.append(geo.prism("door", low, "x", -h, 117.4, m["mon"], 0.7, 2))
    p.append(geo.prism("jacks", low, "x", 118.4, h, m["mon"], 0.7, 2))
    p.append(geo.box("gap", (2 * h - 4, 26, 50), (0, 27, 11 + oz), m["monline"], 0))
    # badge block stands proud of the leaning strip
    x0, x1 = -61.5, 53.5
    p.append(geo.box("bb", (x1 - x0 + 1.4, 16, 18.8), ((x0 + x1) / 2, 11.4, 43.4 + oz), m["mon"], 0.5, 2))
    p.append(plate(m, arts, "b1702", x1 - x0, 17.6, ((x0 + x1) / 2, 3.3, 52.8 + oz)))
    lean = Vector((0, 6, 23.1)).normalized()
    n = Vector((0, -lean.z, lean.y))

    def on(x, z, d=0.0):
        return Vector((x, 5 + (z - 39.5) * 6 / 23.1, z + oz)) + n * d

    tag = geo.box("tag", (60.6, 1.2, 13), (0, 0, -6.5), m["mon"], 0.4, 2)
    geo.move(tag, on(118.8, 53.4, 0.2), (-14.5, 0, 0))
    p.append(tag)
    p.append(mark(m, arts, "m1702", 12.2, on(118.8, 53.4, 0.95), (1, 0, 0), lean))
    btn = geo.box("btn", (15.4, 9, 11.4), (0, 0, -5.7), m["monline"], 0.8, 2)
    p.append(geo.move(btn, on(163.4, 52.6, 0), (-14.5, 0, 0)))
    p.append(mark(m, arts, "dPOWER", 2.7, on(160, 43.2, 0.12), (1, 0, 0), lean))
    for x, c, s in ((131.6, "yellow", "dVIDEO"), (150.4, "white", "dAUDIO")):
        p += rca(m, x, 26.5 + oz, 1.9, -1, c, 6.6)
        p.append(mark(m, arts, s, 2.7, (x, 1.9, 16.4 + oz)))
    return p


def body(m, oz):
    """Cream shell behind the frame: rib band and grip on the flanks, vent grid on top."""
    p, z0, z1, y0, y1 = [], 9.5 + oz, 356 + oz, 43.0, 250.0

    def lp(i, y):
        return geo.xz(geo.rrect(MW - 2 * i, z1 - z0 - 2 * i, 5, 4, 0, (z0 + z1) / 2), y)

    ob = geo.loft(
        "shell", [lp(3, y0), lp(0.8, y0), lp(0.2, y0 + 0.7), lp(0.6, y1 - 1), lp(1.6, y1)], m["mon"], False, True
    )
    zc = (z0 + z1) / 2
    neck = [geo.xz(geo.rrect(w, h, 4, 4, 0, zc), y) for w, h, y in
            ((MW - 5, z1 - z0 - 5, y0 - 3), (MW - 5, z1 - z0 - 5, y0 + 3), (MW - 40, z1 - z0 - 60, y0 + 3))]  # fmt: skip
    p.append(geo.loft("neck", neck, m["monline"], False, False))
    for s in (-1, 1):
        x = s * MW / 2
        band = [
            geo.box("g", (3.4, y1 - y0 + 6, 1.5), (x, (y0 + y1) / 2, 253 + oz + i * 6.1), None, 0) for i in range(10)
        ]
        geo.cut(ob, band, m["monrib"])
        pts = [(x + s * 2, 122), (x + s * 2, 222), (x - s * 15, 214), (x - s * 1.0, 122)]
        geo.cut(ob, [geo.prism("grip", pts, "z", 263 + oz, 303 + oz, None)], m["mon"])
        for r in range(6):
            for c in range(4):
                y = 131 + c * 18
                d = 1.0 + (y - 122) / 92 * 14 - 0.05
                q = geo.box("slot", (0.6, 15, 2.6), (x - s * d, y, 266.6 + oz + r * 6.1), m["void"], 0)
                geo.move(q, (0, 0, 0), (0, 0, s * 8.65), (x - s * d, y, 0))
                p.append(q)
    geo.shade(ob, math.radians(28))
    p.append(ob)
    # raised vent grid: a comb section run across the top
    a, b, n = 84.0, 244.0, 24
    prof = [(a, z1 - 1), (a, z1 + 5.6)]
    step = (b - a - 5) / n
    for i in range(n):
        y = a + 2.5 + i * step
        prof += [(y, z1 + 6.2), (y + 0.6, z1 + 3.2), (y + 2.6, z1 + 3.2), (y + 3.2, z1 + 6.2)]
    prof += [(b, z1 + 6.2), (b, z1 - 1)]
    grid = geo.prism("grid", prof, "x", -150, 150, m["mon"])
    paint(grid, m["monline"], lambda f: z1 + 3 < f.center.z < z1 + 5.5 and abs(f.normal.x) < 0.5)
    p.append(grid)
    for s in (-1, 1):
        p.append(geo.box("gridend", (5, b - a, 7.2), (s * 152, (a + b) / 2, z1 - 0.8), m["mon"], 1.0, 2))
    return p


def rear1702(m, arts, oz):
    p = []

    def lp(w, za, zb, r, y):
        return geo.xz(geo.rrect(w, zb - za, r, 5, 0, (za + zb) / 2 + oz), y)

    loops = [lp(364, 15, 351, 8, 249), lp(364, 15, 351, 8, 261), lp(361, 16, 349, 10, 263), lp(359, 17, 342, 12, 280)]
    loops += [lp(352, 21, 322, 14, 330), lp(344, 26, 306, 16, 361)]
    loops += [lp(344 - 2 * i, 26 + i, 306 - i, 16, 372 - y) for i, y in reversed(geo.edge_arc(9, 4))]
    ob = geo.loft("rear", loops, m["back"])
    p.append(ob)
    p.append(geo.box("hump", (318, 16, 8), (0, 257, 348 + oz), m["back"], 2, 2))
    # tub over the tube neck
    tx = -5

    def tb(w, za, zb, y):
        return geo.xz(geo.rrect(w, zb - za, 9, 5, tx, (za + zb) / 2 + oz), y)

    tub = [tb(212, 92, 304, 366), tb(200, 96, 302, 376), tb(188, 101, 287, 394)]
    tub += [tb(186 - 2 * i, 102 + i, 284 - i, MD - y) for i, y in reversed(geo.edge_arc(6, 3))]
    p.append(geo.loft("tub", tub, m["back"]))
    left, y = (-1, 0, 0), 372.3
    p.append(plate(m, arts, "rear1702", 138, 124, (tx, MD + 0.15, 192 + oz), left))
    for i in range(17):  # vents on the sloping top of the tub
        q = geo.box("v", (3.4, 13, 0.8), (0, 0, -0.5), m["void"], 0)
        p.append(geo.move(q, (tx + (i - 8) * 9.6, 385, 294.4 + oz), (-37.9, 0, 0)))
    # signal panel, left as seen from behind
    x, zp = 133.0, 293
    p.append(geo.box("panel", (64, 2.4, 124), (x, y - 0.4, zp - 123 + oz), m["black"], 1.2, 2))
    y += 0.95
    p.append(plate(m, arts, "jacks1702", 62, 122, (x, y, zp - 61 + oz), left))
    for px, dz, c in ((x, 23, "white"), (x + 17, 62, "yellow"), (x - 15, 62, "red")):
        p += rca(m, px, zp - dz + oz, y, 1, c, 5.4)
    p.append(geo.box("sel", (11, 0.8, 6), (x, y, zp - 89 + oz), m["void"], 0))
    p.append(geo.box("selk", (5, 3, 4), (x - 2.4, y + 1, zp - 88 + oz), m["socket"], 0.4, 1))
    # vents: three rows on the sloping top, more low on the face and the skirt
    for r in range(3):
        yy = 289 + r * 15.5
        for i in range(29):
            q = geo.box("v", (3.8, 12.6, 0.8), (125 - i * 9.6, yy, 0), m["void"], 0)
            zt = 342 - (yy - 280) * 20 / 50 if yy < 330 else 322 - (yy - 330) * 16 / 31
            p.append(geo.move(q, (0, 0, zt + oz + 0.1), (-21.8, 0, 0), (0, yy, 0)))
    for z, h, at in ((76, 20, [*range(-22, -15), *range(15, 22)]),
                         (54, 20, [*range(-22, -1), *range(3, 23)]), (30, 17, [*range(-21, -5), *range(7, 21)])):  # fmt: skip
        for i in at:
            p.append(geo.box("v", (4.0, 0.9, h), (i * 7.0, y - 1.0, z + oz), m["void"], 0))
    for g0 in (-120, -72, -14, 36, 84):  # groups in the skirt
        for i in range(5):
            p.append(geo.box("v", (3.6, 0.9, 13), (g0 + i * 7.0, 366.9, 9), m["void"], 0))
    p.append(geo.box("foot2", (44, 5, 30), (0, y - 2.6, 22 + oz), m["back"], 2, 2))
    for px, z in ((x, 300), (x + 12, 146), (0, 36)):
        dy = 2.4 if px == 0 else 0
        p.append(geo.cylinder("scr", 5, y - 1.5, y + 0.6 + dy, "y", m["steel"], (px, z + oz), 18, 0.4))
        p.append(geo.box("slot", (5, 0.4, 0.9), (px, y + 0.5 + dy, z + oz - 0.4), m["void"], 0))
    return p


# --- 1541 -------------------------------------------------------------------

DW, DD, DH, DP = 200.0, 374.0, 97.0, 38.0


def drive1541(m, arts):
    f, b = -DD / 2, DD / 2
    p = []

    def lp(z, w, y0, y1, r):
        return geo.xy(geo.rrect(w, y1 - y0, r, 6, 0, (y0 + y1) / 2), z)

    # upper shell leans in on all sides and rolls over softly at the top
    up = [lp(DP + 0.25, DW, f, b, 5)]
    R = 7.0
    z1, w1, a1, b1 = DH - R, 191.0, f + 6.0, b - 5.0
    up.append(lp(z1, w1, a1, b1, 6))
    for k in range(1, 7):
        t = math.pi / 2 * k / 6
        i = R * (1 - math.cos(t))
        up.append(lp(z1 + R * math.sin(t), w1 - 2 * i, a1 + i, b1 - i, 6 + i * 0.2))
    shell = geo.loft("shell", up, m["fd"], True, True)
    low = [lp(DP - 0.25, DW, f, b, 5), lp(12, 194, f + 4.5, b - 4, 8), lp(7.5, 191.5, f + 6, b - 5.4, 8)]
    low += [lp(4.4, 186, f + 8.6, b - 8, 8), lp(3.2, 178, f + 13, b - 12, 7)]
    tray = geo.loft("tray", low, m["fd"])
    paint(tray, m["seam"], lambda f: f.normal.z > 0.9 and f.center.z > DP - 1)
    p.append(geo.prism("core", geo.rrect(DW - 1.4, DD - 1.4, 4.4, 5), "z", DP - 2, DP + 2, m["seam"]))
    core = p[0]
    # ribs over the rear quarter
    tools = []
    for i in range(19):
        y, x = 78 + i * 4.75, DW / 2
        pts = [(-x, DH + 3), (-x, DH - 14), (-x + 6.2, DH - 14), (-x + 9.5, DH - 1.6), (x - 9.5, DH - 1.6),
               (x - 6.2, DH - 14), (x, DH - 14), (x, DH + 3)]  # fmt: skip
        tools.append(geo.prism("rib", pts, "y", y - 0.9, y + 0.9, None))
    geo.cut(shell, tools, m["rib"])
    p.append(mark(m, arts, "emblem", 23, (0, 42, DH + 0.05), (1, 0, 0), (0, 1, 0)))
    p += front1541(m, arts, f, (shell, tray, core))
    p += rear1541(m, arts, b, shell, tray, core)
    p += [shell, tray]
    for sx in (-1, 1):
        for y in (-150, 150):
            p.append(geo.cylinder("foot", 7, 0, 5, "z", m["dark"], (sx * 78, y), 18))
    return p


def front1541(m, arts, f, hull):
    p = []
    lean = Vector((0, 6.0, DH - 9 - DP)).normalized()
    n = Vector((0, -lean.z, lean.y))

    def on(x, z, d):
        return Vector((x, f + (z - DP) * 6.0 / (DH - 9 - DP), z)) + n * d

    p.append(rounded(m, arts, "b1541", 182, 18.5, 1.6, on(0, 70.5, 0.35), (1, 0, 0), lean))
    rim = geo.box("rim", (181, 1.0, 17.5), (0, 0, -8.75), m["brown"], 0.4, 1)
    p.append(geo.move(rim, on(0, 70.5, -0.25), (-math.degrees(math.atan2(6.0, DH - 9 - DP)), 0, 0)))
    # drive mechanism: 149 x 42 mm front, standing 4 mm proud
    z0, w, h = 13.5, 149.0, 43.0
    for ob in hull:
        geo.cut(ob, [geo.box("t", (w + 1.4, 40, h + 1.4), (0, f, z0 - 0.7), None, 0)], m["void"])
    y0 = f - 3.0
    face = geo.box("face", (w, 16, h), (0, y0 + 8, z0), m["brown"], 0.9, 2)
    slot, x = z0 + 26.6, -w / 2

    def carve(a, b, pts, mat="brown"):
        geo.cut(face, [geo.prism("c", pts, "x", x + a, x + b, None)], m[mat])

    def sunk(d, za, zb):
        return [(y0 - 1, za), (y0 - 1, zb), (y0 + d, zb), (y0 + d, za)]

    # flared mouth at both ends of the slot, then the sunk panel round the latch
    mouth = [
        (y0 - 1, slot + 4.6),
        (y0 + 2.4, slot + 4.6),
        (y0 + 2.4, slot - 0.6),
        (y0 - 0.02, slot - 4.6),
        (y0 - 1, slot - 4.6),
    ]
    carve(6, 25, mouth)
    carve(109.9, 143, mouth)
    carve(25.3, 68.2, sunk(1.3, z0 + 4.6, z0 + 39.7))
    carve(25.6, 33.5, sunk(2.6, z0 + 4.8, slot + 1))
    # finger scoop: a deep pocket above the slot that runs out to the front below it
    carve(
        68.5,
        109.6,
        [(y0 - 1, z0 + 40), (y0 + 13, z0 + 40), (y0 + 13, slot - 2), (y0 - 0.02, z0 + 4.6), (y0 - 1, z0 + 4.6)],
    )
    carve(
        6.5,
        142.5,
        [(y0 - 2, slot - 1.3), (y0 - 2, slot + 1.3), (y0 + 14.5, slot + 1.3), (y0 + 14.5, slot - 1.3)],
        "void",
    )
    geo.shade(face, math.radians(28))
    p.append(face)
    p.append(geo.box("busy", (6.6, 1.2, 1.9), (x + 29.5, y0 + 2.4, z0 + 5.2), m["red"], 0.2, 1))
    # latch: round hub with a paddle to the right
    hub = (x + 38.5, z0 + 35.0)
    p.append(geo.cylinder("hub", 6.3, y0 - 14, y0 + 4, "y", m["brown"], hub, 32, 0.8))
    pad = [(y0 + 3, hub[1] - 4.2), (y0 + 3, hub[1] + 3.6), (y0 - 13, hub[1] - 0.6), (y0 - 13, hub[1] - 4.2)]
    p.append(geo.prism("paddle", pad, "x", hub[0] + 3, x + 71, m["brown"], 0.6, 2))
    c = (-88.0, 28.0)
    yl = f + 0.7
    p.append(geo.cylinder("ledr", 4.2, yl, yl + 5, "y", m["black"], c, 22, 0.0))
    p.append(geo.cylinder("led", 2.6, yl - 0.9, yl + 5, "y", m["green"], c, 16, 0.6))
    return p


def rear1541(m, arts, b, shell, tray, core):
    """Rear face at +y; seen from behind +x is on the left."""
    p, left, y = [], (-1, 0, 0), b + 0.2
    lean = math.degrees(math.atan2(5.0, DH - 9 - DP))

    def tag(name, w, h, x, z):
        yy = b - max(0, z - DP) * 5.0 / (DH - 9 - DP) + 0.35 if z > DP else b - (DP - z) * 4 / 26 + 0.5
        up = (0, -math.sin(math.radians(lean)), 1) if z > DP else (0, 0.15, 1)
        p.append(plate(m, arts, name, w, h, (x, yy, z), left, up))

    tag("rear1541", 45, 38, 17, 69)
    tag("fuse1541", 34, 18, -68, 52)
    tag("made1541", 34, 13.5, -68, 28)
    for s, z in (("1-on", 50), ("0-off", 24.5)):
        p.append(mark(m, arts, s, 3.4, (60, b - 1.35, z), left))
    for ob in (shell, tray, core):
        geo.cut(ob, [geo.box("t", (17, 14, 34), (60, b, 21), None, 0)], m["void"])
        geo.cut(ob, [geo.box("t", (28, 26, 21), (20, b, 21), None, 1.5, 2)], m["void"])
    pad = geo.loft(
        "inlet",
        [geo.xz(geo.rrect(42 - q, 34 - q, 3, 3, 20, 32), b + e) for e, q in ((-4, 0), (1.0, 0), (1.8, 1.4))],
        m["fd"],
    )
    geo.cut(pad, [geo.box("t", (28, 26, 21), (20, b, 21), None, 1.5, 2)], m["void"])
    p.append(pad)
    p.append(geo.box("sw", (15.6, 8, 32), (60, b - 5.5, 22), m["black"], 0.5, 1))
    rock = geo.box("rock", (10.4, 6, 18), (60, b - 0.6, 28), m["black"], 0.8, 2)
    p.append(geo.move(rock, (0, 0, 0), (9, 0, 0), (60, b, 37)))
    p.append(geo.box("iec", (26, 4, 19), (20, b - 10, 22), m["socket"], 1.5, 2))
    for dx, z in ((-7, 28), (7, 28), (0, 33)):
        p.append(geo.box("pin", (2, 9, 5), (20 + dx, b - 5, z), m["steel"], 0.3, 1))
    p.append(geo.cylinder("fuse", 8.8, b - 4, b + 3, "y", m["black"], (-21, 37), 28, 0.8))
    p.append(geo.cylinder("fuse2", 6.2, b - 4, b + 9, "y", m["black"], (-21, 37), 24, 1.0))
    p.append(geo.box("fs", (8, 0.5, 1.4), (-21, b + 9, 36.3), m["void"], 0))
    for x in (-24.0, -45.0):
        for ob in (shell,):
            geo.cut(ob, [geo.cylinder("t", 8.6, b - 12, b + 4, "y", None, (x, 69), 28)], m["void"])
        p.append(geo.cylinder("din", 8.0, b - 12, b - 4.4, "y", m["black"], (x, 69), 26, 0.4))
        p.append(geo.cylinder("dinf", 5.6, b - 12, b - 4.1, "y", m["socket"], (x, 69), 22))
        for i in range(6):
            t = math.radians(-30 + 48 * i)
            at = (x + 3.6 * math.cos(t), 69 + 3.6 * math.sin(t))
            p.append(geo.cylinder("ph", 0.7, b - 6, b - 3.9, "y", m["void"], at, 8))
    del y
    return p


# --- cables -----------------------------------------------------------------


def din_plug(m, x, y, z):
    return [
        geo.cylinder("plug", 7.4, y, y + 24, "y", m["cable"], (x, z), 20, 1.2),
        geo.cylinder("relief", 4.6, y + 22, y + 34, "y", m["cable"], (x, z), 14, 1.0),
    ]


def cables(m, c, mon, d):
    """Serial bus, video lead (three phono plugs) and the two mains leads' first stretch."""
    p = []
    rear = c[1] + 98.6
    ser, av = c[0] - 27.5, c[0] + 2
    p += din_plug(m, ser, rear, 19) + din_plug(m, av, rear, 19)
    dy, dx = d[1] + DD / 2 - 5, d[0] - 24
    p += din_plug(m, dx, dy, 69)
    p.append(geo.tube("serial", [(ser, rear + 33, 19), (ser + 2, rear + 40, 12), (ser + 60, rear + 47, 3.4), (ser + 170, rear + 40, 3.4),
                                 (c[0] + 212, c[1] + 142, 3.4), (c[0] + 214, 60, 3.4), (c[0] + 214, 250, 3.4), (c[0] + 236, 330, 8),
                                 (dx, dy + 64, 44), (dx, dy + 33, 69)], 3.0, m["cable"], 7, 9))  # fmt: skip
    my, mx = mon[1] + 373.5, mon[0] + 133
    mid = Vector((c[0] + 205, mon[1] + 440, 40))
    p.append(geo.tube("av", [(av, rear + 33, 19), (av + 4, rear + 41, 11), (av + 70, rear + 45, 3), (c[0] + 190, c[1] + 134, 3),
                             (c[0] + 203, 30, 3), (c[0] + 203, 260, 3), (c[0] + 206, mon[1] + 420, 5), tuple(mid)], 2.6, m["cable"], 7, 9))  # fmt: skip
    for px, z in ((0, 270), (17, 231), (-15, 231)):
        at = Vector((mx + px, my, z + 7))
        p.append(geo.cylinder("ph", 4.6, my + 3, my + 24, "y", m["cable"], (at.x, at.z), 16, 0.8))
        p.append(geo.tube("lead", [tuple(mid), (mid.x - 6, mid.y + 8, 100), (at.x + 12, my + 62, at.z - 24), (at.x, my + 40, at.z),
                                   (at.x, my + 22, at.z)], 1.7, m["cable"], 6))  # fmt: skip
    return p


def far_monitor(m):
    k, oz = m["mon"], 7.0
    b = [(284, 218, 57, 214), (300, 231, 33, 217), (333, 245, 4, 217), (373, 293, 0, 216.5), (373, 293, 60, 216.5)]
    out = [geo.loft("f", [bowed(w, h, 4, y, cz, 0, 1, 1) for w, h, y, cz in b], k, False, False)]
    out.append(geo.box("f", (373, 190, 347), (0, 155, 9.5 + oz), k, 0))
    out.append(geo.prism("f", [(3, 16), (3, 45), (10, 70), (60, 70), (60, 16)], "x", -184, 184, k))
    out.append(geo.box("f", (304, 160, 6), (0, 164, 356 + oz), k, 0))
    r = [(362, 15, 350, 250), (358, 17, 342, 280), (344, 26, 306, 372)]
    out.append(geo.loft("f", [geo.xz(geo.rrect(w, b - a, 8, 1, 0, (a + b) / 2 + oz), y) for w, a, b, y in r], k))
    out.append(geo.box("f", (196, 41, 187), (0, 388, 90 + oz), k, 0))
    return out


def far_drive(m):
    lp = [(3, 186), (38, 200), (88, 191), (97, 176)]
    return [geo.loft("f", [geo.xy(geo.rrect(w, w + 174, 7, 1), z) for z, w in lp], m["fd"]),
            geo.box("f", (149, 8, 43), (0, -186, 13.5), m["fd"], 0)]  # fmt: skip
