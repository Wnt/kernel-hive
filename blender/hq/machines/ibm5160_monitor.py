"""IBM 5153 colour display. Local frame: x 0 in the middle, y 0 at the foot of the front, z 0 its feet.

The front leans back, so everything on it is built upright and then sheared back by LEAN, which keeps
the walls of the opening level as in the photographs. `fx`, `fz` turn positions measured on the front
(from the lower left corner of the opening) into this frame. Sources: ibm5160.sources.md.
"""

import math

import commodore as cbm
import geo
from commodore import plate

from machines import ibm5160_live as live
from machines import ibm5160_rear as rear

W, H, D, FEET = 392.0, 289.0, 407.0, 8.0
LEAN = 0.158
SEAM, BACK = 78.0, 362.0  # joint behind the front at the foot; plane of the rear face
OZ = FEET + 26.7  # lower edge of the front opening
RASTER = (248.0, 176.0)
RADIUS, APEX = 650.0, 11.0  # glass: its radius, depth of its middle behind the front
CX, CZ, OPEN = -21.0, 154.0, (268.0, 185.0)  # middle and corner to corner size of the visible glass
FLOOR = 10.9  # recess round the tube, 4 mm behind the control panel
CORNER = [12, 27, 27, 12]


def fx(x):
    return x - 170.5


def fz(z):
    return OZ + 0.988 * z


def shear(ob):
    for v in ob.data.vertices:
        v.co.y += (v.co.z - FEET) * LEAN
    return ob


def ring(q, y=0.0, inset=0.0):
    """Outline at turn q of the front edge: 0 the face, 1 the side. The top edge is rounder."""
    s, c = 1 - math.sin(q * math.pi / 2), 1 - math.cos(q * math.pi / 2)
    out, zc, k = [], FEET + H / 2, 0
    pts = geo.rrect(W - 2 * inset, H - 2 * inset, CORNER, 8)
    for a0 in (-90, 0, 90, 180):
        for i in range(9):
            a = math.radians(a0 + 11.25 * i)
            nx, nz = math.cos(a), math.sin(a)
            r = 9.0 + 17.0 * max(0.0, nz) ** 2
            px, pz = pts[k]
            out.append(geo.Vector((px - nx * r * s, y + r * c, zc + pz - nz * r * s)))
            k += 1
    return out


def level(lp, y):
    for p in lp:
        p.y = y
    return lp


def bow(w, h, r, y, bx, bz, cx, cz, bt=None):
    """Rounded rectangle whose sides bulge by bx and bz (bt at the top): the edge of the tube surround."""
    p = geo.rrect(w, h, r, 3)
    q, res = [], []
    for i, e in enumerate(p):
        f = p[(i + 1) % len(p)]
        q.append(e)
        if (i + 1) % 4 == 0:
            q += [(e[0] + (f[0] - e[0]) * k / 8, e[1] + (f[1] - e[1]) * k / 8) for k in range(1, 8)]
    for x, z in q:
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bx * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign((bz if bt is None or z < 0 else bt) * (1 - (2 * x / w) ** 2), z)
        res.append((x + cx, z + cz))
    return geo.xz(res, y)


def on_glass(d, inset=0.0):
    """Edge of the visible glass, drawn in by `inset`, lying d behind the curved face."""
    lp = bow(OPEN[0] - 2 * inset, OPEN[1] - 2 * inset, 7, 0, 2.5, 4.5, CX, CZ, 3.5)
    for p in lp:
        p.y = geo.tube_y(p.x - CX, p.z, CZ, APEX, RADIUS) + d
    return lp


def front(m, arts):
    """Front moulding with its opening, tube surround and control panel."""
    mat = m["mon"]

    def op(x0, x1, z0, z1, r, y):
        return geo.xz(geo.rrect(x1 - x0, z1 - z0, r, 8, (x0 + x1) / 2, (z0 + z1) / 2), y)

    a, b, c, d = fx(0), fx(341), fz(0), fz(228)
    z0, z1 = fz(17), fz(224.5)
    loops = [op(fx(10), fx(288), z0, z1, 2.5, FLOOR + 1.5), op(fx(10), fx(288), z0, z1, 3, FLOOR),
             op(a + 7, b - 1.5, c + 9.5, d - 1.5, 6, FLOOR), op(a + 0.8, b - 0.3, c + 1.4, d - 0.4, 8.6, 2.2),
             op(a, b, c, d, 9, 0.7), op(a - 0.8, b + 0.8, c - 0.8, d + 0.8, 9.8, 0)]  # fmt: skip
    loops += [ring(q / 5) for q in range(6)]
    loops += [level(ring(1), SEAM), level(ring(1, 0, 5), SEAM)]
    ob = geo.loft("front", loops, mat, False, False)
    geo.shade(ob, math.radians(28))
    # tube surround: from the straight inner frame to the bowed edge of the glass, which it follows in depth
    sur = [
        bow(278, z1 - z0, 2.5, FLOOR + 1, 0, 0, fx(149), (z0 + z1) / 2),
        on_glass(-1.4),
        on_glass(-0.5, 0.4),
        on_glass(2.5, -0.5),
    ]
    s = geo.loft("surround", sur, mat, False, False)
    geo.shade(s, math.radians(26))
    # control panel, proud of the recess floor; it runs into the walls of the opening on three sides (D/11, V 5153-nupit)
    px0, px1, y = fx(298), b + 1.5, 6.9
    pan = geo.box("cpanel", (px1 - px0, 9, fz(230) - fz(1)), ((px0 + px1) / 2, 11.4, fz(1)), mat, 0.8, 2)
    out = [ob, s, pan,
           geo.box("bseat", (21.1, 1.2, 27.6), (fx(317.8), y + 0.35, fz(193.5) - 13.8), m["dark"], 0),
           plate(m, arts, "b5153", 20.5, 27, (fx(317.8), y - 0.42, fz(193.5))),
           geo.cylinder("lampring", 2.9, y - 0.12, y + 1, "y", m["dark"], (fx(322), fz(118.5)), 18, 0.15),
           *live.mark("lamp_monitor", live.dome("lamp", 2.5, fx(322), fz(118.5), y - 1.3, m["green"], 2.3))]  # fmt: skip
    glass, rim = geo.crt_face(284, 204, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 13, corner=3.0)
    for o in (glass, rim):
        geo.move(o, (CX, 0, 0))
    out.append(rim)
    for o in (*out, glass):
        shear(o)
    for name, z in (("kpower", 97), ("kcontrast", 67.5), ("kbright", 38.5)):
        out += knob(m, arts, name, fx(322), fz(z))
    return out, glass


def knob(m, arts, name, x, z):
    """Ribbed black knob, 16 mm across and 13 long, square to the leaning panel."""

    def star(r, y, dent=0.55, n=26):
        rs = [r - dent * (i % 2) for i in range(2 * n)]
        return [geo.Vector((q * math.cos(math.pi * i / n), y, q * math.sin(math.pi * i / n))) for i, q in enumerate(rs)]

    ob = geo.loft(
        "knob", [star(8.2, 1), star(8.0, -11.6), star(7.2, -12.8, 0.1), star(6.7, -12.8, 0)], m["knob"], False, True
    )
    geo.shade(ob, math.radians(24))
    skirt = geo.cylinder("skirt", 9.4, -0.8, 1.0, "y", m["knob"], (0, 0), 24)
    face = cbm.rounded(m, arts, name, 13.2, 13.2, 6.55, (0, -12.86, 0), (1, 0, 0), (0, 0, 1))
    y = 6.9 + (z - FEET) * LEAN
    return [geo.move(o, (x, y, z), (-math.degrees(math.atan(LEAN)), 0, 0)) for o in (ob, skirt, face)]


def body(m):
    """Rear shell from the joint back: rounded rear corners, top falling 6 mm."""
    top = FEET + H

    def lp(i, y, drop, slant=False, r=0.0):
        w, z0, z1 = W - 2 * i, FEET + i * (0.4 if r else 1.0), top - drop - i
        k = [max(c + r - i, 1.5) for c in CORNER]
        pts = geo.rrect(w, z1 - z0, k, 8, 0, (z0 + z1) / 2)
        return [geo.Vector((x, y + ((z - FEET) * LEAN if slant else 0), z)) for x, z in pts]

    loops = [lp(5, SEAM + 1.2, 0, True), lp(0, SEAM + 1.2, 0, True)]
    loops += [lp(i, BACK - a, 6, False, 4) for i, a in reversed(geo.edge_arc(22, 5))]
    ob = geo.loft("shell", loops, m["mon"], False, True)
    geo.shade(ob, math.radians(28))
    frame = geo.rrect(W - 1.4, H - 1.4, [11.3, 26.3, 26.3, 11.3], 8, 0, FEET + H / 2)
    neck = [[geo.Vector((x, y + (z - FEET) * LEAN, z)) for x, z in frame] for y in (SEAM - 3, SEAM + 4)]
    return ob, geo.loft("joint", neck, m["dark"], False, False)


def grille(m, shell):
    """Top grille: long grooves crossed by sunken bars, a closed ribbed strip and two pads in front."""
    y0, y1 = 169.0, 309.0
    mid, ln = (y0 + y1) / 2, y1 - y0
    tilt = math.degrees(math.atan(6 / 215.0))
    zc = FEET + H - 6 * (mid - 124) / 216.0
    n, p = 57, 5.4
    x0, x1 = -n * p / 2, n * p / 2
    pocket = geo.box("s", (x1 - x0, ln, 40), (0, mid, 0), None, 0)
    geo.move(pocket, (0, 0, zc - 11), (-tilt, 0, 0), (0, mid, 0))
    geo.cut(shell, [pocket], m["void"])
    mat = m["mon"]
    bars = [geo.box("rib", (3.0, ln, 6), (x0 + p * i, mid, -6.05), mat, 0) for i in range(1, n)]
    bars += [geo.box("bar", (x1 - x0, 3.9, 3.6), (0, y0 + 24.5 + 7.75 * i, -5.8), mat, 0) for i in range(15)]
    bars.append(geo.box("strip", (x1 - x0, 22.5, 4.2), (0, y0 + 11.2, -6.0), mat, 0))
    for s in (-1, 1):
        px = s * (x1 - 9.9)
        bars.append(geo.box("pad", (18.4, 20, 5), (px, y0 + 10.6, -4.95), m["ivory"], 0))
        bars += [
            geo.box("padrib", (2.2, 20, 0.8), (px + d, y0 + 10.6, 0.0), m["ivory"], 0) for d in (-6.6, -2.2, 2.2, 6.6)
        ]
    ob = geo.join(bars, "grille")
    return [geo.move(ob, (0, 0, zc), (-tilt, 0, 0), (0, mid, 0))]


def rx(u):
    return 194.0 - u


def rz(z):
    return FEET + 10.0 + z


def back(m, arts, shell):
    """Rear hump with its vents and label, and the sunken strip with sockets and trimmers."""
    mat, out = m["mon"], []
    y = BACK - 25.0
    geo.cut(shell, [geo.box("s", (260, 60, 60), (rx(135), y + 30, rz(28) - 60), None, 0)], mat)

    def lp(w, z0, z1, at, r=5.0):
        return geo.xz(geo.rrect(w, z1 - z0, r, 4, rx(196), (z0 + z1) / 2), at)

    zb = rz(28.6)
    hump = geo.loft("hump", [lp(174, zb, rz(173), BACK - 1, 6), lp(172, zb, rz(170.5), BACK + 1.5, 6), lp(148.5, zb, rz(142), D - 3, 5),
                             lp(147.4, zb + 0.6, rz(140.6), D - 0.9, 4.4), lp(145, zb + 2.4, rz(138.6), D, 3)], mat, True, True)  # fmt: skip
    geo.shade(hump, math.radians(24))

    def side():
        return [
            geo.box("s", (27, 28, 2.0), (rx(196) + s * 77.5, BACK + 1, rz(c + (j - 2) * 6.8)), None, 0)
            for s in (-1, 1)
            for c in (131, 76)
            for j in range(5)
        ]

    top = [
        geo.box("s", (2.2, 60, 13.2), (rx(196) + g * 47 + (j - 2) * 6.8, BACK + 29.2, rz(162)), None, 0)
        for g in (-1, 0, 1)
        for j in range(5)
    ]
    geo.cut(hump, top + side(), m["void"])
    geo.cut(shell, side(), m["void"])
    geo.cut(hump, [geo.box("s", (76, 4, 50.4), (rx(196), D + 1.0, rz(82) - 25.2), None, 1.0, 1)], mat)
    r, u = (-1, 0, 0), (0, 0, 1)
    out += [hump, plate(m, arts, "type5153", 74, 48.5, (rx(196), D - 0.9, rz(82)), r, u)]
    out.append(plate(m, arts, "n5153", 28, 28, (rx(31), BACK + 0.1, rz(228)), r, u))
    x, z = rx(28), rz(15.5)
    out += rear.inlet(m, x, z, y + 3, geo.box("inlet", (40, 20, 25), (x, y - 7, z - 12.5), m["socket"], 0.8, 2))
    fr = geo.box("cframe", (36, 4, 19), (rx(83), y + 1, rz(9)), m["hood"], 1.6, 2)
    geo.cut(fr, [geo.box("s", (29, 8, 12), (rx(83), y + 5.6, rz(12.5)), None, 0.8, 1)], mat)
    out.append(fr)
    for u_, name in ((155, "vsize"), (175, "vhold")):
        x, z = rx(u_), rz(17)
        out.append(geo.cylinder("trimhole", 5.2, y - 1, y + 0.15, "y", m["void"], (x, z), 18))
        shaft = geo.cylinder("trimmer", 3.4, y - 1, y + 9, "y", m["ivory"], (x, z), 14, 0.5)
        geo.cut(shaft, [geo.box("s", (1.1, 4, 12), (x, y + 8.6, z - 6), None, 0)], m["void"])
        out.append(geo.move(shaft, (0, 0, 0), (0, 18, 0), (x, 0, z)))
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, 3.6 * asp, 3.6, (x, y + 0.1, rz(7.6)), r, u, m["decal"], rect))
    geo.cut(shell, [geo.box("s", (38, 4.4, 17), (rx(241), y, rz(11)), None, 0)], mat)
    return out


EXIT = (rx(90), BACK - 24.0, rz(17))  # where the video cable leaves


def monitor(m, arts):
    parts, glass = front(m, arts)
    shell, joint = body(m)
    parts += [shell, joint, *grille(m, shell), *back(m, arts, shell)]
    for x in (-142, 142):
        for y in (62, 300):
            parts.append(geo.cylinder("foot", 12.5, 0, FEET + 1.5, "z", m["rubber"], (x, y), 24))
    return parts, glass


def far(mat):
    """Silhouette solids for the far version."""

    def lp(w, z0, z1, y, slant=0.0):
        return [geo.Vector((x, y + (z - FEET) * slant, z)) for x, z in geo.rrect(w, z1 - z0, 12, 2, 0, (z0 + z1) / 2)]

    top = FEET + H
    shell = geo.loft("f", [lp(374, FEET + 9, top - 26, 0, LEAN), lp(386, FEET + 3, top - 9, 4, LEAN), lp(W, FEET, top, 16, LEAN), lp(W, FEET, top, SEAM, LEAN),
                           lp(W, FEET, top - 6, BACK - 22), lp(W - 40, FEET + 8, top - 26, BACK)], mat)  # fmt: skip

    def op(x0, x1, z0, z1, y):
        return geo.xz(geo.rrect(x1 - x0, z1 - z0, 7, 2, (x0 + x1) / 2, (z0 + z1) / 2), y)

    # the recess as on the near model, but the control panel lies level with the face and the recess
    # slopes up to it: a wall beside the knobs would look straight into them and bake black
    a, c, d = fx(0), fz(0), fz(228)
    recess = [op(a, fx(298), c, d, -8), op(a, fx(298), c, d, 0), op(a + 6, fx(289), c + 9, d - 1.5, FLOOR)]
    geo.cut(shell, [shear(geo.loft("s", recess, None))], mat)
    z0, z1 = fz(17), fz(224.5)
    tube = [bow(278, z1 - z0, 2.5, FLOOR - 2, 0, 0, fx(149), (z0 + z1) / 2), on_glass(-0.5, -0.4), on_glass(3, -0.4)]
    geo.cut(shell, [shear(geo.loft("s", [lp[::2] for lp in tube], None))], mat)
    geo.cut(shell, [geo.box("s", (260, 60, 60), (rx(135), BACK + 5, rz(28) - 60), None, 0)], mat)
    hump = [
        geo.xz(geo.rrect(a, b, 5, 1, rx(196), c), y)
        for a, b, c, y in ((174, 144, rz(101), BACK - 2), (146, 110, rz(84), D))
    ]
    return [shell, geo.loft("f", hump, mat)]


def tube_backing(mat, wall):
    """Far bake only: rays that start behind the bulge of the glass land on the plate instead of
    missing, and those going out to the walls on the sleeve instead of the back of the glass."""
    sleeve = [on_glass(1, 11), level(on_glass(0, 11), 36.4)]
    return [
        shear(geo.box("backing", (300, 0.6, 226), (CX, 36.7, CZ - 113), mat, 0)),
        shear(geo.loft("sleeve", sleeve, wall, False, False)),
    ]


def seam_cover(mat):
    """Far bake only: a flat 3.6 mm line over the joint, which is too narrow for the far texture."""
    pts = geo.rrect(W + 0.5, H + 0.5, CORNER, 8, 0, FEET + H / 2)
    lps = [[geo.Vector((x, y + (z - FEET) * LEAN, z)) for x, z in pts] for y in (SEAM - 1.3, SEAM + 2.3)]
    return geo.loft("cover", lps, mat, False, False)
