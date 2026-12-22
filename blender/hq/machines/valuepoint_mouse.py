"""IBM PS/2 two-button mouse 33G5430. Local frame: middle of the mouse at 0, 0; the cord and the buttons at
+Y, the hand at -Y; z 0 the desk. Material keys: ivory, mbase, dark, decal, steel, void. Used by valuepoint.py;
other IBM sets may import it. Sources: valuepoint.sources.md.
"""

import math

import geo

L, W, HT = 109.0, 66.7, 34.9  # length, width, height
SPLIT = 17.0  # height of the joint between the grey base and the ivory top
SEAM = 0.24  # the button joint, as a share of the length from the cord end
N = 44
CORD = (0.0, L / 2, 9.5)


def ring(i, z, lean=None):
    """Outline inset by i: straight sides, elliptic ends. `lean` gives the height at (x, y)."""
    out = []
    a, e = W / 2 - i, 31.0 - i  # half width, length of the elliptic ends
    for q in range(N):
        t = 2 * math.pi * q / N
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** 0.86, c)
        y = math.copysign(L / 2 - 31.0, s) + e * math.copysign(abs(s) ** 0.96, s) if abs(s) > 1e-9 else 0.0
        out.append(geo.Vector((x, y, lean(x, y, z) if lean else z)))
    return out


def crown(x, y, z):
    """The back is a little higher than the buttons."""
    k = max(0.0, (z - SPLIT) / (HT - SPLIT))
    e = max(0.0, abs(y) - (L / 2 - 31.0)) / 31.0  # level between the ends, so that the middle stays one plane
    return z - k * (2.6 * e**2 + (2.2 * e if y > 0 else 0.0) + 1.6 * (x / (W / 2)) ** 2)


def mouse(m, arts):
    base = geo.loft("mbase", [ring(5.4, 0.9), ring(3.4, 1.5), ring(0.9, 6), ring(0.2, SPLIT - 0.7), ring(1.6, SPLIT - 0.7), ring(1.6, SPLIT + 2)], m["mbase"])
    rim = [ring(1.4, SPLIT - 0.4), ring(0.4, SPLIT - 0.4), ring(0, SPLIT)]
    for q in range(1, 6):
        t = math.pi / 2 * q / 5
        rim.append(ring(9.5 * (1 - math.cos(t)), SPLIT + 5 + (HT - SPLIT - 5) * math.sin(t), crown))
    rim += [ring(i, HT, crown) for i in (16, 27)]
    top = geo.loft("mtop", rim, m["ivory"])
    ys = L / 2 - SEAM * L
    geo.cut(top, [geo.box("s", (W + 10, 0.5, 40), (0, ys, SPLIT + 3.4), None, 0)], m["joint"])
    geo.cut(top, [geo.box("s", (0.5, L, 40), (0, ys + L / 2 + 0.2, SPLIT + 3.4), None, 0)], m["joint"])
    fill = geo.loft("mfill", [ring(*r)[::2] for r in ((3.0, SPLIT), (3.4, SPLIT + 6), (9, HT - 2.6, crown))], m["joint"])
    for ob in (base, top):
        geo.shade(ob, math.radians(40))
    y = -L * 0.30
    z = crown(0, y, HT)
    slope = (crown(0, y + 1, HT) - crown(0, y - 1, HT)) / 2
    # read from the hand's end, with the cord pointing away
    out = [base, fill, top, geo.decal("d_mlogo", 19, 8, (0, y, z + 0.16), (1, 0, 0), (0, 1, slope), m["decal"], arts["vp_mlogo"][0])]
    out += bottom(m, arts)
    boot = [geo.xz([(r * math.cos(2 * math.pi * i / 12), CORD[2] + r * math.sin(2 * math.pi * i / 12)) for i in range(12)], L / 2 + d) for r, d in ((3.6, -3), (3.4, 1.4), (2.6, 2.2))]
    out.append(geo.loft("mboot", boot, m["mbase"]))
    return out


def bottom(m, arts):
    """Ball ring with its opening and grips, screw and label."""
    z, y, out = 0.9, 8.6, []

    def disc(name, r, h, mat, at, n=28):
        return geo.cylinder(name, r, z - h, z + 0.3, "z", mat, at, n)

    out.append(disc("mringgap", 18.6, 0.06, m["void"], (0, y), 28))
    out.append(disc("mring", 18.0, 0.14, m["mbase"], (0, y), 28))
    out.append(disc("mhole", 7.2, 0.2, m["void"], (0, y), 20))
    out.append(geo.cylinder("mball", 5.8, 0.35, 0.8, "z", m["dark"], (0, y), 12))
    for s in (-1, 1):
        for name, d, h, mat in (("mlug", 0.0, 0.2, "void"), ("mlugface", 0.35, 0.26, "mbase")):  # finger grips, hollow towards the ball
            pts = [(-16.3, -7.0 + d), (-6.6 - d, -7.0 + d), *((-11.2 - d + 4.6 * (q / 3) ** 2, 7.0 * q / 3) for q in (-2, -1, 0, 1, 2)), (-6.6 - d, 7.0 - d), (-16.3, 7.0 - d), (-17.8, 0)]
            pts = [(-s * a, y + b) for a, b in pts]
            out.append(geo.prism(name, pts if s < 0 else pts[::-1], "z", z - h, z + 0.1, m[mat]))
    out += [disc("mscrewhole", 3.3, 0.06, m["void"], (0, 32.6), 16), disc("mscrew", 2.7, 0.16, m["steel"], (0, 32.6), 14)]
    out.append(geo.decal("d_mcross", 3.4, 3.4, (0, 32.6, z - 0.2), (-1, 0, 0), (0, 1, 0), m["decal"], arts["cross"][0]))
    out.append(geo.decal("d_mlabel", 50, 36, (0, -27.5, z - 0.05), (-1, 0, 0), (0, 1, 0), m["decal"], arts["vp_mlabel"][0]))
    return out


def far(mat):
    def r(i, z):
        return [p for q, p in enumerate(ring(i, z, crown if z > SPLIT else None)) if q % 4 == 0]

    return [geo.loft("f", [r(3, 0.8), r(0, SPLIT + 6), r(10, HT)], mat)]
