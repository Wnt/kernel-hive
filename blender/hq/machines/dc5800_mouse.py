"""HP PS/2 2-button optical scroll mouse (EY703AA), in its own frame: x 0 the middle, y -58.5 the front with the cord,
y 58.5 the tail, z 0 the desk. Size MEASURED 62.1 x 117 x 39.5 mm (HP QuickSpecs); shape SCALED from open photographs.
"""

import math

import geo
import ports
from parts import mark

WIDTH = [(-58.5, 9), (-57.5, 14), (-54, 20.5), (-48, 25.2), (-40, 28.4), (-30, 30.4), (-18, 31.05), (-4, 30.6), (10, 29.5), (23.4, 27.4), (35.1, 23.9), (46.8, 17.8), (52.7, 13.1), (56, 9.0), (57.8, 5.6), (58.5, 3.0)]
HEIGHT = [(-58.5, 12.5), (-57.5, 15.2), (-54, 19), (-48, 23), (-40, 27.4), (-28, 32.6), (-14, 37), (0, 39.3), (10, 39.3), (22, 37.2), (34, 32.6), (44, 26.6), (52, 20.0), (56, 15.2), (57.8, 11.4), (58.5, 8.6)]
WAIST = [(-58.5, 8.4), (-45, 12), (-28, 15.2), (-10, 17.6), (0, 17), (10, 14.2), (17, 10.6), (24, 7.2), (40, 3.9), (58.5, 3.0)]  # seam between the cap and the base
CORD = (-1.0, -66.0, 8.6)


def curve(tab, y):
    y = min(max(y, tab[0][0]), tab[-1][0])
    i = max(j for j, p in enumerate(tab[:-1]) if p[0] <= y)
    (x0, a), (x1, b) = tab[i], tab[i + 1]

    def slope(j):
        lo, hi = max(j - 1, 0), min(j + 1, len(tab) - 1)
        return (tab[hi][1] - tab[lo][1]) / (tab[hi][0] - tab[lo][0])

    h, t = x1 - x0, (y - x0) / (x1 - x0)
    return (2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * h * slope(i) + (-2 * t**3 + 3 * t**2) * b + (t**3 - t**2) * h * slope(i + 1)


def skin(x, y, out=0.0):
    """Point of the upper skin above (x, y)."""
    w, h = curve(WIDTH, y), curve(HEIGHT, y)
    q = min(abs(x) / w, 1.0)
    return geo.Vector((x, y, 2.0 + (h - 2.0) * (1 - q**2.35) ** (1 / 2.35) + out))


def hoop(y, n=20):
    """Cross-section from the left foot over the back to the right foot, tucked in towards the desk."""
    w, h = curve(WIDTH, y), curve(HEIGHT, y)
    e = 2 / 2.35
    pts = [geo.Vector((w * 0.93, y, 1.2))]
    for i in range(n + 1):
        t = math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        pts.append(geo.Vector((w * math.copysign(abs(c) ** e, c), y, max(2.4, 2.0 + (h - 2.0) * s**e))))
    return [*pts, geo.Vector((-w * 0.93, y, 1.2))]


def sheet(name, rows, mat):
    """Smooth open surface through rows of points, looking up or away from the middle."""
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            f.smooth = True
            f.normal_update()
            c = f.calc_center_median()
            if f.normal.z + 0.05 * f.normal.x * c.x < 0:
                f.normal_flip()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def strip(name, line, wide, mat, lift=0.3):
    """Seam: a thin dark band along points (x, y) of the upper skin."""
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / d * wide / 2, (b[0] - a[0]) / d * wide / 2
        left.append(skin(x + nx, y + ny, lift))
        right.append(skin(x - nx, y - ny, lift))
    return [sheet(name, [left, right], mat)]


def mouse(m, arts):
    k, dark = m["black"], m["void"]
    ys = [-58.5, -57.9, -56.6, -54.4, -51.4, -47.5, -42, -34, -25, -15, -5, 5, 14, 23, 31, 38, 44, 49, 52.5, 55, 57, 58, 58.5]
    body = geo.loft("mbody", [hoop(y) for y in ys], k)
    geo.shade(body, math.radians(70))
    out = [body]
    # wheel in its long oval well
    well = [(4.9 * math.cos(math.tau * i / 20), -37.5 + 9.6 * math.sin(math.tau * i / 20)) for i in range(20)]
    lip = [(6.8 * math.cos(math.tau * i / 20), -37.5 + 11.6 * math.sin(math.tau * i / 20)) for i in range(20)]
    out.append(geo.loft("mlip", [[skin(x, y, 0.1) for x, y in lip], [skin(x, y, 0.75) for x, y in well]], k, False, False))
    out.append(geo.face("mwell", [skin(x, y, 0.72) for x, y in well], (0, -0.4, 1), dark))
    zt = skin(0, -37.5).z
    out.append(geo.cylinder("mwheel", 9.6, -3.9, 3.9, "x", m["rubber"], (-37.5, zt - 6.6), 20, 2.0))
    # seams: between the buttons, across the back, round the base
    out += strip("mseam", [(0, y) for y in (-58.2, -56.5, -54, -51.2)], 0.7, dark) + strip("mseam", [(0, y) for y in (-26, -19, -14, -9.5, -5.2)], 0.7, dark)
    out += strip("mseam", [(x, -5.0 - 0.0016 * x * x) for x in (-30, -28.8, -27, -24.5, -21.5, -18, -14, -9.5, -4.8, 0, 4.8, 9.5, 14, 18, 21.5, 24.5, 27, 28.8, 30)], 0.7, dark)
    for s in (-1, 1):
        rows = ([], [])
        for y in (-57, -52, -44, -34, -24, -14, -5, 2, 8, 13, 18, 23, 29, 38, 47, 54, 57.6):
            w, h = curve(WIDTH, y), curve(HEIGHT, y)
            for row, z in zip(rows, (curve(WAIST, y), curve(WAIST, y) + 0.75), strict=True):
                q = max(0.0, 1 - ((z - 2) / (h - 2)) ** 2.35) ** (1 / 2.35)
                row.append(geo.Vector((s * (w * q + 0.4), y, z)))
        lo, hi = rows
        out += [geo.face("mside", [a, b, d, c], (s, 0, 0.2), dark) for a, b, c, d in zip(lo, lo[1:], hi, hi[1:], strict=False)]
        rim = [p + geo.Vector((s * 0.02, 0, -0.3)) for p in lo]  # edge of the base, which catches the light along the seam
        out += [geo.face("mside", [a, b, d, c], (s, 0, 0.2), m["badge"]) for a, b, c, d in zip(rim, rim[1:], lo, lo[1:], strict=False)]
    # print, feet, cord boot
    for name, high, y, side in (("hpwhite", 10.0, 5.5, -2.0), ("optical", 2.9, 52.6, 0.0)):
        a, b = skin(side, y - 1), skin(side, y + 1)
        d = (b - a).normalized()
        rise = geo.Vector((0, -d.z, d.y))
        out.append(mark(m, arts, name, high, skin(side, y) + rise * 0.35, (-1, 0, 0), -d))
    out += [geo.cylinder("mfoot", 6.0, 0.2, 1.4, "z", m["rubber"], p, 12) for p in ((-15, -42), (15, -42))]
    out.append(geo.box("mfoot", (24, 10, 1.2), (0, 44, 0.2), m["rubber"], 0))
    x, y, z = CORD
    out.append(ports.turned("mboot", [(ports.circle(r, 10), d) for r, d in ((1.9, y - 1), (2.4, y + 2), (3.0, -57))], m["cord"], x, z, True, False))
    return out


def far(k):
    return [geo.loft("f", [hoop(y, 8) for y in (-58.4, -52, -38, -14, 10, 30, 46, 58)], k)]
