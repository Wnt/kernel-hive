"""Curves of the Silicon Graphics 540's case, read off SGI's side drawing and two photos (sgi540.sources.md).

Machine frame: x 0 in the middle, y 0 at the most forward point and growing to the rear, z 0 the floor under the feet.
The blue cover is on the viewer's left, -x. `F` reads the straight front photo, `R` the straight rear photo, `S` the side drawing (figure 2-6).
"""

import math

import geo

W, H, D = 243.0, 673.0, 587.0
PROUD = 10.0  # how far the blue blade stands in front of the grey cover
FOOT = 29.5  # underside of the case
STEEL = 555.0  # plane of the steel rear wall
PANEL = 563.0  # plane of the plastic rear panel
MID = 294.0  # height of the most forward point


def F(px, pz):
    return (px - 778) / 3.39, FOOT + (2225 - pz) / 3.39


def R(px, pz):
    return (395 - px) / 2.9, FOOT + (1960 - pz) / 2.96


def S(px, pz):
    return (1465 - px) / 2.2 + PROUD, (1648 - pz) / 2.2


def lerp(table, t):
    """Value of a table of (t, value) rows, rising in t."""
    if t <= table[0][0]:
        return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:], strict=False):
        if t <= b:
            return p + (q - p) * (t - a) / (b - a)
    return table[-1][1]


def curve(table, step=10.0):
    """The same table along a smooth line through its rows."""
    p = [table[0], *table, table[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        n = max(1, round(math.dist(b, c) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t**3) for j in (0, 1)))  # fmt: skip
    return [*out, table[-1]]


def bend(z):
    """How far the front falls back at height z: radius 720 mm above its most forward point, 950 mm below."""
    r = 720.0 if z > MID else 950.0
    return r - math.sqrt(r * r - (z - MID) ** 2)


def blade(x, z):
    """y of the blue blade."""
    return bend(z) + x * x / 1300


def front(x, z):
    """y of the grey front."""
    return blade(x, z) + PROUD


REAR = curve(
    [(29.5, 587), (90, 586), (140, 583), (204, 577.5), (431, 577), (500, 574), (568, 570), (640, 564), (680, 560)]
)
SEAM = [(29, 75), (430, 75), (520, 88), (610, 112), (660, 127), (690, 130)]
LIFT = curve([(127, 0), (221, 5.5), (312, 11), (430, 13), (562, 10)])  # how much higher the roof is than at the seam


def rear(z):
    return lerp(REAR, z)


def seam(x, z):  # rear edge of the front cover
    return lerp(SEAM, z)


def rise(y, z):
    return lerp(LIFT, y) * max(0.0, min(1.0, (z - 540) / 100))


# outer side of the grey case from the crown down to the floor, at the front seam and at the rear, point by point alike
AT_SEAM = [(-62, 655), (-50, 657), (-28, 659.4), (-5, 660), (21, 658.6), (51, 652), (77, 641), (98, 625), (108, 609), (113, 594), (115.5, 568), (118, 503),
           (120.6, 420), (121, 317), (120, 214), (118, 125), (115.5, 72), (113, FOOT)]  # fmt: skip
AT_REAR = [(-68, 656), (-55, 658.6), (-28, 662), (0, 662.4), (32, 660), (64, 653), (88, 641.5), (101, 626), (106.5, 611), (109, 594), (111, 568), (115, 510),
           (118.5, 430), (120.7, 317), (121, 214), (120.7, 125), (120, 72), (119.6, FOOT)]  # fmt: skip
SPLIT = 10  # the roof ends and the side begins at this point


# ridge of the blue cover, the edge between its blade and its side: (z, x)
RIDGE = curve(
    [(FOOT, -112), (96, -115.6), (184, -119), (302, -121), (391, -118), (503, -110), (597, -100.6), (652, -94)], 30
)
BACK = curve(
    [(FOOT, -99), (100, -103), (185, -109), (320, -113.5), (438, -116.5), (523, -115), (624, -111), (662, -109)], 30
)
JOINT = curve(
    [
        (20, -4),
        (60, -14),
        (125, -23.5),
        (190, -34.8),
        (258, -43.7),
        (347, -52.5),
        (420, -57),
        (503, -57),
        (560, -55),
        (627, -52.5),
        (668, -50),
    ],
    30,
)


def joint(z):  # right-hand edge of the blade
    return lerp(JOINT, z)


def blue_top(x, y):
    """Height of the blue cover's sloping top."""
    t = max(0.0, min(1.0, (y - 95) / 465))
    a, za, b, zb = -94 - 16 * t, 652 - 2 * t, -50 - 15 * t, 665 - 2 * t
    return za + (zb - za) * (x - a) / (b - a) + lerp(LIFT, y)


def blue_low(x):
    """Lower edge of the blade, which falls towards its point."""
    return FOOT - 5.5 * max(0.0, min(1.0, (x + 112) / 108))


def blue_side(y, z):
    """x of the blue side: it swells behind the ridge, and a crease in its lower half steps in towards the rear."""
    a, b = lerp(RIDGE, z), lerp(BACK, z)
    y0, y1 = blade(a, z), rear(z)
    t = max(0.0, min(1.0, (y - y0) / (y1 - y0)))
    x = a + (b - a) * t - 4.0 * math.sin(math.pi * t) * max(0.0, min(1.0, (z - 60) / 200))
    low = max(0.0, 1 - (z - FOOT) / 330)
    if low:
        line = 385 - 45 * (1 - low)
        k = max(0.0, min(1.0, (y - line + 5) / 10))
        plain = a + (b - a) * min(1.0, t * 0.25)
        x += (plain - x) * low * (1 - k)
    return x


def outward(ob):
    """Turn all faces outwards: a boolean cut of a shell that is inside out adds the cutter instead."""
    import bmesh  # only inside Blender: the art is drawn without it

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def inward(line, d):
    """A polyline in a plane moved by d to its right-hand side."""
    out = []
    n = len(line)
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(n - 1, i + 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        s = math.hypot(tx, tz) or 1
        out.append((p[0] + tz / s * d, p[1] - tx / s * d))
    return out


def shear(obs):
    """Bend flat parts of the plastic rear along the curve of the case."""
    for ob in obs:
        for v in ob.data.vertices:
            v.co.y += (rear(v.co.z) - 577) * 0.55
        ob.data.update()
    return obs


def section_point(i, f):
    """Point i of the grey case's outer side, f = 0 at the front seam, 1 at the rear."""
    a, b = AT_SEAM[i], AT_REAR[i]
    e = f * f * (3 - 2 * f)
    return a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e


def moulding(name, poly, y, back, mat, r, wall, step):
    """Hollow cover like fuel_kit.skin, for an edge radius larger than its wall: the inside is rounded along with it."""
    import bmesh
    from machines.fuel_kit import fill, inset

    loops = []
    for i in range(5):
        a = math.pi / 2 * i / 4
        loops.append([(x, y(x, z) + r * (1 - math.cos(a)), z) for x, z in inset(poly, r * (1 - math.sin(a)))])
    loops.append([(x, max(back(x, z), y(x, z) + r + 1), z) for x, z in poly])
    q = inset(poly, wall)
    loops.append([(x, max(back(a, b), y(a, b) + r + 1), z) for (x, z), (a, b) in zip(q, poly, strict=True)])
    loops.append([(x, y(x, z) + r + 0.4, z) for x, z in q])
    s = r - wall
    loops.append([(x, y(x, z) + wall + s * 0.3, z) for x, z in inset(poly, wall + s * 0.3)])
    loops.append([(x, y(x, z) + wall, z) for x, z in inset(poly, r + 1)])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(poly)
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    fill(bm, vs[0], inset(poly, r), y, step)
    fill(bm, vs[-1], inset(poly, r + 1), lambda x, z: y(x, z) + wall, 45.0)
    return outward(geo._link(name, bm, mat))
