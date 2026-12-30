"""The mouse of the Apollo set: a wedge with three light grey buttons near its low end, where the lead leaves. 67 x 91 x 27 mm: SCALED
from the DN3000 photo with its camera solved on the keyboard; crease, ridge and buttons from the same photo. The underside is an ESTIMATE.

Own frame: x 0 the middle, lead at +Y, the table at z 0."""

import math

import geo

W, L, H = 67.0, 91.0, 27.0
CREASE, NOSE = (-6.5, 23.6), 12.5  # where the top begins to fall faster, height at the lead's end
LOW, SEAM = 1.0, 0.72  # the seam runs parallel to the top, at this share of its height
CORD = (0.0, L / 2 + 13.0, 6.5)


def top_z(y):
    (y0, z0), y1 = CREASE, L / 2
    if y < y0:
        return z0 + (H - z0) * (y0 - y) / (y0 + L / 2)
    return z0 - (z0 - NOSE) * (y - y0) / (y1 - y0)


def slab(name, m, spec, mat, foot=False):
    """Stack of rings: (inset, share of the height, drop below it). The long sides have points at the crease, so that it stays sharp."""

    def ring(q, share, drop):
        w, d, r = W - 2 * q, L - 2 * q, max(5.5 - q, 1.0)
        pts = geo.rrect(w, d, r, 4)
        i = next(i for i in range(len(pts)) if pts[i][0] > 0 and pts[i][1] < 0 < pts[(i + 1) % len(pts)][1])
        pts.insert(i + 1, (w / 2, CREASE[0]))
        i = next(i for i in range(len(pts)) if pts[i][0] < 0 and pts[i][1] > 0 > pts[(i + 1) % len(pts)][1])
        pts.insert(i + 1, (-w / 2, CREASE[0]))
        return [geo.Vector((x, y, LOW if share == 0 else top_z(y) * share - drop)) for x, y in pts]

    return geo.loft(name, [ring(*s) for s in spec], mat, foot, False)


def lid(mat):
    """The top as two flat faces that meet in the crease."""
    q = 2.2
    pts = geo.rrect(W - 2 * q, L - 2 * q, 5.5 - q, 4)
    x, y0 = W / 2 - q, CREASE[0]
    lead = [p for p in pts if p[1] > y0]
    palm = [p for p in pts if p[1] < y0]
    i = next(i for i, p in enumerate(palm) if p[0] > 0 and palm[i - 1][0] < 0)
    a = [(-x, y0), *palm[i:], *palm[:i], (x, y0)]
    b = [(x, y0), *lead, (-x, y0)]
    a = sorted(a, key=lambda p: math.atan2(p[1] + 26, p[0]))
    b = sorted(b, key=lambda p: math.atan2(p[1] - 18, p[0]))
    return [geo.face("mouse_top", [(px, py, top_z(py)) for px, py in part], (0, 0, 1), mat) for part in (a, b)]


def mouse(m):
    shell = m["paint"]
    side = [(1.6, 0, 0), (0.5, 0, 0), (0.0, 0.18, 0), (0.0, SEAM, 0.5)]
    cap = [(0.0, SEAM, 0.0), (0.05, 1, 2.4), (0.35, 1, 1.2), (1.05, 1, 0.35), (2.2, 1, 0.0)]
    out = [slab("mouse", m, side, shell, True), slab("mouse_lid", m, cap, shell), *lid(shell)]
    line = [(0.5, SEAM, 0.7), (0.5, SEAM, -0.2)]
    out.append(slab("mouse_line", m, line, m["slit"]))
    for ob in out[:2]:
        geo.shade(ob, math.radians(38))
    a = math.degrees(math.atan2(NOSE - CREASE[1], L / 2 - CREASE[0]))
    for x in (-20.0, 0.0, 20.0):
        y = 19.4
        gap = geo.box("mouse_gap", (15.6, 16.6, 0.5), (0, 0, -0.42), m["slit"], 0)
        key = geo.hull("mouse_key", [(-7.4, -7.9, -1), (7.4, -7.9, -1), (7.4, 7.9, -1), (-7.4, 7.9, -1)],
                       [(-7.4, -7.9, 1.5), (7.4, -7.9, 1.5), (7.4, 7.9, 0.35), (-7.4, 7.9, 0.35)], m["button"], 0.35, 2)  # fmt: skip
        lip = geo.box("mouse_lip", (14.0, 0.5, 1.2), (0, -7.95, 0.15), m["buttonlip"], 0.15, 1)
        out += [geo.move(q, (x, y, top_z(y)), (a, 0, 0)) for q in (gap, key, lip)]
    ridge = geo.box("mouse_ridge", (W - 6.0, 1.1, 0.9), (0, 0, -0.3), m["buttonlip"], 0.3, 1)
    out.append(geo.move(ridge, (0, 28.9, top_z(28.9)), (a, 0, 0)))
    for y in (-36, 34):
        out.append(geo.box("mouse_pad", (42, 6, 1.0), (0, y, 0), m["rubber"], 0.3, 1))
    st = [
        (3.4, L / 2 - 2),
        (3.4, L / 2 + 2),
        (3.0, L / 2 + 2.4),
        (3.2, L / 2 + 6),
        (2.7, L / 2 + 6.4),
        (2.5, L / 2 + 14),
    ]
    n = 12
    rings = [
        [geo.Vector((r * math.cos(math.tau * i / n), y, CORD[2] + r * math.sin(math.tau * i / n))) for i in range(n)]
        for r, y in st
    ]
    out.append(geo.loft("mouse_relief", rings, m["white"]))
    return out


def far(mat, grey):
    (y0, z0), h = CREASE, L / 2
    prof = [(-h, 1), (h, 1), (h, NOSE), (y0, z0), (-h, H)]
    a = math.degrees(math.atan2(NOSE - z0, h - y0))
    keys = [
        geo.move(geo.box("f", (15, 16, 1), (0, 0, 0), grey, 0), (x, 18.5, top_z(18.5)), (a, 0, 0)) for x in (-20, 0, 20)
    ]
    return [geo.prism("f", prof, "x", -W / 2, W / 2, mat), *keys]
