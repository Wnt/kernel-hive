"""Microsoft IntelliMouse Optical in black. Local frame: x 0 the middle, y -63 the front (cord end), y 63 the lit tail, z 0 the desk.
The caller turns the whole mouse half round, so that the cord points away from the visitor; CORD is the place after that turn."""

import math

import geo
from parts import mark

from machines import dim8100_front as front

L = 63.0
WIDTH = [(-63, 20), (-61, 25.5), (-57, 29.5), (-50, 32), (-40, 32.3), (-28, 31.0), (-14, 30.2), (0, 30.9), (14, 32.6), (26, 34), (38, 33), (48, 28.8), (56, 21.5), (61, 12), (63, 5)]
HEIGHT = [(-63, 9), (-61, 13), (-57, 17), (-50, 22), (-42, 27), (-30, 33), (-16, 37.2), (-4, 39), (8, 39.2), (20, 37.2), (32, 32.4), (43, 25.4), (51, 18.8), (57, 13.0), (61, 8.0), (63, 4.6)]


def curve(tab, y):
    """Smooth value of a table at y (Catmull-Rom on uneven knots)."""
    y = min(max(y, tab[0][0]), tab[-1][0])
    i = max(j for j, p in enumerate(tab[:-1]) if p[0] <= y)
    (x0, a), (x1, b) = tab[i], tab[i + 1]

    def slope(j):
        lo, hi = max(j - 1, 0), min(j + 1, len(tab) - 1)
        return (tab[hi][1] - tab[lo][1]) / (tab[hi][0] - tab[lo][0])

    h, t = x1 - x0, (y - x0) / (x1 - x0)
    return (2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * h * slope(i) + (-2 * t**3 + 3 * t**2) * b + (t**3 - t**2) * h * slope(i + 1)


def P(y, a, out=0.0):
    """Point of the skin at length y; a runs from -1 (left foot) over 0 (ridge) to 1."""
    w, h = curve(WIDTH, y) + out, curve(HEIGHT, y) + out
    th = a * math.pi / 2
    e = 2 / 2.5
    x = w * math.copysign(abs(math.sin(th)) ** e, a)
    return geo.Vector((x, y - (out if y < -50 else -out if y > 50 else 0) * 0.7, 1.6 + (h - 1.6) * abs(math.cos(th)) ** e))


def patch(name, mat, y0, y1, left, right, ny=16, nx=6, out=0.35):
    """Inlay that follows the skin between the lines a=left(y) and a=right(y)."""
    grid = []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        a, b = left(y), right(y)
        grid.append([P(y, a + (b - a) * i / nx, out) for i in range(nx + 1)])
    ob = front.surface(name, grid, mat)
    c = sum((p.normal.z for p in ob.data.polygons), 0) + sum(p.normal.x * p.center.x for p in ob.data.polygons) * 0.03
    if c < 0:
        ob.data.flip_normals()
    return ob


def lens(y, y0, y1, w, p=0.5):
    t = min(max((y - y0) / (y1 - y0), 0), 1)
    return w * (4 * t * (1 - t)) ** p


def mouse(m, arts):
    k, silver = m["mousecase"], m["silver"]
    ys = [-63, -62, -60, -57, -53, -48, *range(-42, 44, 6), 45, 49, 52, 55, 57, 59, 60.5, 61.7, 62.5, 63]
    aa = [-1 + 2 * i / 24 for i in range(25)]
    body = geo.loft("mbody", [[*(P(y, a) for a in aa)] for y in ys[1:]], k)
    geo.shade(body, math.radians(60))
    out = [body]
    base = [P(y, 1) for y in ys]
    pts = [(v.x - 1.0, v.y * 0.985) for v in base] + [(-v.x + 1.0, v.y * 0.985) for v in reversed(base)]
    out.append(geo.prism("mbase", pts, "z", 0.6, 1.7, m["lens"]))
    for s in (-1, 1):

        def edge(f, s=s):
            return (lambda y: s * f(y))

        # silver skirt round the front, silver side button and grip behind it
        rim = [(-63, 0.12), (-61.6, 0.42), (-60, 0.56), (-56, 0.66), (-48, 0.70), (-38, 0.62)]
        out.append(patch("skirt", silver, -62.9, -38, edge(lambda y: curve(rim, y)), edge(lambda y: 1.0), 12, 4, 0.6))
        up, low = [(-37, 0.68), (-20, 0.60), (0, 0.56), (6, 0.58), (8.5, 0.63)], [(-37, 0.88), (-24, 0.79), (-10, 0.76), (2, 0.75), (6.5, 0.71), (8.5, 0.65)]
        out.append(patch("sidebutton", silver, -36.8, 8.5, edge(lambda y: curve(up, y)), edge(lambda y: curve(low, y)), 18, 4, 0.6))
        out.append(patch("split", m["black"], -14.6, -13.8, edge(lambda y: 0.06), edge(lambda y: 0.6), 1, 8, 0.25))

    def lip(src, q, y, bend):
        """Section of the silver nose, drawn in to the share q."""
        ring = [P(src, a, 0.62) for a in aa]
        return [geo.Vector((v.x * (1 - (1 - q) * 0.5), y + bend * (v.x / 21) ** 2, 1.2 + (v.z - 1.2) * q)) for v in ring]

    nose = geo.loft("nose", [lip(-60.6, 1.0, -61.0, 0), lip(-62.0, 1.0, -62.4, 0), lip(-62.6, 0.95, -63.7, 0.6), lip(-62.6, 0.75, -64.6, 1.5), lip(-62.6, 0.3, -65.0, 1.8)], silver, False, True)
    geo.shade(nose, math.radians(60))
    out.append(nose)
    # silver island with the wheel
    isl = [(-63, 0.17), (-60, 0.09), (-56, 0.058), (-50, 0.076), (-42, 0.108), (-34, 0.118), (-26, 0.113), (-18, 0.09), (-12, 0.068), (-9.6, 0.05), (-8.3, 0.028), (-7.5, 0.0)]
    out.append(patch("islandline", m["black"], -62.5, -6.6, lambda y: -curve(isl, y - 0.7) - 0.01, lambda y: curve(isl, y - 0.7) + 0.01, 28, 4, 0.25))
    out.append(patch("island", silver, -62.8, -7.6, lambda y: -curve(isl, y), lambda y: curve(isl, y), 28, 4, 0.55))
    wy = -35.0
    zt = P(wy, 0).z
    n = 28
    wheel = []
    for x, r in ((-4.2, 10.5), (-3.4, 12.2), (-1.2, 12.8), (1.2, 12.8), (3.4, 12.2), (4.2, 10.5)):
        wheel.append([geo.Vector((x, wy + (r - 0.35 * (i % 2)) * math.cos(2 * math.pi * i / n), zt - 8.4 + (r - 0.35 * (i % 2)) * math.sin(2 * math.pi * i / n))) for i in range(n)])
    out.append(geo.loft("mwheel", wheel, m["wheel"]))
    out.append(patch("wheelwell", m["black"], wy - 13.5, wy + 12.5, lambda y: -lens(y, wy - 13.6, wy + 12.6, 0.066), lambda y: lens(y, wy - 13.6, wy + 12.6, 0.066), 16, 2, 0.75))
    out.append(patch("tail", m["lens"], 55.5, 62.9, lambda y: -0.62 * ((y - 55) / 8) ** 0.5, lambda y: 0.62 * ((y - 55) / 8) ** 0.5, 8, 8, 0.4))
    c = P(50.5, 0)
    d = (P(52, 0) - P(49, 0)).normalized()
    nrm = geo.Vector((0, -d.z, d.y))
    out.append(mark(m, arts, "microsoft", 3.4, c + nrm * 0.5, (-1, 0, 0), -d))
    boot = [geo.xz(geo.rrect(w, h, min(w, h) * 0.45, 3, 0, z), y) for w, h, z, y in ((9, 6.5, 7.6, -60), (7.5, 6, 7.4, -65), (5.4, 5.4, 7, -70), (4, 4, 6.8, -75))]
    out.append(geo.loft("mboot", boot, m["mousegrey"], False, True))
    return out


CORD = (0.0, 74.0, 6.8)


def far(k):
    ys = [-63, -52, -30, 5, 35, 55, 63]
    return [geo.loft("f", [[P(y, a) for a in (-1, -0.6, -0.25, 0.25, 0.6, 1)] for y in ys], k)]
