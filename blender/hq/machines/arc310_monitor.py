"""Acorn 14-inch RGB colour monitor of the AKF11/AKF12 family (made for Acorn; own file, not the Philips model).

Local frame: x 0 in the middle, y 0 the top edge of the front, z 0 the bottom of the foot. The front
leans back by LEAN over its whole height, so it is built upright and sheared. Width and height from the
AKF12 manual (350 x 320 mm), everything else solved from one oblique photograph and scaled to that (its
depth comes to 360 mm, the manual says 387); the rear strip from the manual's drawing. Which of the two types is shown is not known: arc310.sources.md.
"""

import math

import geo
import ports
from commodore import plate
from parts import mark

W, H, LEAN = 350.0, 320.0, 0.089
JOINT, BACK = 54.0, 332.0
CZ, RASTER = 181.0, (268.0, 201.0)
RADIUS, APEX = 580.0, 4.0
CH0, CH1, PROUD = 27.0, 53.0, 5.0  # chin: bottom, top, how far it stands forward
PANEL = (0.0, 74.0, 272.0, 43.0)  # rear connector strip: centre x, centre z, width, height


def shear(ob):
    for v in ob.data.vertices:
        v.co.y += LEAN * (v.co.z - H)
    return ob


def rr(x0, x1, z0, z1, r, y, n=4):
    return geo.xz(geo.rrect(x1 - x0, z1 - z0, r, n, (x0 + x1) / 2, (z0 + z1) / 2), y)


def bow(w, h, r, bx, bz, depth, n=8):
    """Rounded rectangle with bulging sides; `depth` gives y at (x, z)."""
    p, q = geo.rrect(w, h, r, 4), []
    for i, a in enumerate(p):
        b = p[(i + 1) % len(p)]
        q.append(a)
        if (i + 1) % 5 == 0:
            q += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n)]
    out = []
    for x, z in q:
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bx * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bz * (1 - (2 * x / w) ** 2), z)
        out.append(geo.Vector((x, depth(x, z), z + CZ)))
    return out


HINGE = (-3.5 + LEAN * (28.6 - H), 28.6)  # y and z of the flap's hinge, along its foot


def knobs(m, arts, face, x0, x1):
    """The flap of the chin and the well behind it: three knobs at the left, volume and the button for green letters."""
    y0, y1, z0, z1 = -PROUD, 28.0, 30.0, 51.0
    out = [geo.box("mflap", (x1 - x0 - 0.4, 3.0, CH1 - CH0), ((x0 + x1) / 2, y0 + 1.5, CH0), m["mon"], 1.2, 2)]
    a, b = x0 + 1.6, x1 - 1.6
    geo.cut(face, [geo.box("s", (b - a, 60, z1 - z0), ((a + b) / 2, 0, z0), None, 0)])
    r = lambda y: geo.xz([(a + 0.3, z0 + 0.3), (b - 0.3, z0 + 0.3), (b - 0.3, z1 - 0.3), (a + 0.3, z1 - 0.3)], y)  # noqa: E731
    well = geo.loft("mwell", [r(0.0), r(y1)], m["dark"], False, False)
    c = ((a + b) / 2, y1 / 2, (z0 + z1) / 2)
    if sum((p.center - geo.Vector(c)).dot(p.normal) for p in well.data.polygons) > 0:
        well.data.flip_normals()
    out += [well, geo.box("mpanel", (b - a, 1.0, z1 - z0), ((a + b) / 2, y1 + 0.5, z0), m["mon"], 0)]
    ring = ports.circle
    for x, n in ((-45.2, "m_hc"), (-21.2, "m_bright"), (3.3, "m_contrast"), (76.5, "m_volume"), (101.0, "m_green")):
        if n == "m_green":
            out.append(geo.box("mknob", (4.6, 5.0, 8.0), (x, y1 - 2.0, 37.6), m["dark"], 0.5, 1))
        else:
            out.append(geo.loft("mknob", [[geo.Vector((x + p[0], y, 41.6 + p[1])) for p in ring(q, 18)] for q, y in ((5.2, y1), (5.0, y1 - 11), (4.4, y1 - 11.8))], m["dark"], False, True))
        out.append(mark(m, arts, n, 1.7, (x, y1 - 0.06, 33.2), (1, 0, 0), (0, 0, 1)))
    return [shear(o) for o in out]


def front(m, arts):
    k, w = m["mon"], W / 2
    # frame: opening, face, rounded edge, then back to the joint while the bottom falls to the foot
    loops = [rr(-166.2, 166.2, 55.0, 307.4, 2.0, 12), rr(-166.2, 166.2, 55.0, 307.4, 2.0, 0.6), rr(-166.9, 166.9, 54.3, 308.1, 2.6, 0)]
    loops += [rr(-w + i, w - i, CH0 + i, H - i, max(6 - i, 1), a) for i, a in geo.edge_arc(5.0, 4)]
    ob = geo.loft("mfront", loops, k, False, False)
    shear(ob)
    bottom = 10.6
    a = [geo.Vector((p.x, p.y + LEAN * (p.z - H), p.z)) for p in rr(-w, w, CH0, H, (2, 6, 6, 2), 5.0)]
    b, c = rr(-w, w, bottom, H, (4, 6, 6, 4), JOINT - 0.8), rr(-w + 0.8, w - 0.8, bottom + 0.8, H - 0.8, (3.2, 5.2, 5.2, 3.2), JOINT)
    side = geo.loft("mside", [a, b, c], k, False, False)
    geo.shade(side, math.radians(26))
    out = [ob, side]
    # chin across the whole width, cut into badge block, flap, power button and end block
    y0 = -PROUD
    edges = (-w, -59.2, 113.0, 141.0, w)
    for i, (p, q) in enumerate(zip(edges, edges[1:], strict=False)):
        g = 0.4
        if i == 1:
            out += knobs(m, arts, ob, p, q)
            continue
        out.append(shear(geo.box("chin", (q - p - (g if 0 < i < 3 else g / 2), 10.6, CH1 - CH0), ((p + q) / 2, y0 + 5.3, CH0), k, 1.6, 2)))  # ends inside the frame's own rounding
    # mauve insert: flat frame, then the funnel to the glass
    n = 8

    def flat(x, z, r, y):
        return bow(x, z, r, 0, 0, lambda *_: y, n)

    zc = (55.8 + 306.6) / 2 - CZ

    def off(lp, dz):
        for p in lp:
            p.z += dz
        return lp

    glass = lambda x, z: geo.tube_y(x, z, 0, APEX, RADIUS) - 0.4  # noqa: E731
    lps = [off(flat(331.0, 250.8, 1.6, 9), zc), off(flat(331.0, 250.8, 1.6, 1.4), zc), off(flat(330.0, 249.8, 1.4, 0.8), zc), flat(284.8, 214.8, 5, 0.8), flat(283.2, 213.2, 5, 1.8),
           bow(272.4, 203.2, 9, 2.6, 3.4, glass, n)]  # fmt: skip
    ins = geo.loft("insert", lps, m["insert"], False, False)
    geo.shade(ins, math.radians(28))
    gap = geo.loft("gapback", [flat(334, 254, 2, 8.6), flat(300, 226, 5, 8.6)], m["dark"], False, False)
    screen, rim = geo.crt_face(288, 220, RADIUS, APEX, CZ, RASTER, m["screen"], m["tubemat"], 12)
    out += [shear(ins), shear(gap), shear(rim)]
    shear(screen)
    y = y0 - 0.06
    r, u = (1, 0, 0), (0, 0, 1)
    out.append(shear(plate(m, arts, "badge", 37, 10.6, (-145.5, y, 37.6), r, u)))
    rect, asp = arts["rgbmon"]
    out.append(shear(geo.decal("d_rgbmon", 64.1, 64.1 / asp, (70.8, y, 35.4), r, u, m["decal"], rect)))
    out.append(shear(geo.box("mled", (5.8, 1.6, 3.2), (124.4, y0 + 0.5, 44.6), m["lamp"], 0.2, 1)))
    out.append(shear(mark(m, arts, "power", 5.2, (124.6, y, 36.0), r, u)))
    return out, screen


def body(m):
    """Rear cover: flat top, a step, then sloping to the rear; louvres low on both flanks."""
    k = m["mon"]
    prof = [(JOINT + 0.6, 10.6), (JOINT + 0.6, H), (156, H), (158.4, H - 2.4), (161.4, 296), (164, 293.4), (BACK, 234), (BACK, 23), (305, 10.6)]
    ob = geo.prism("mshell", prof, "x", -W / 2, W / 2, k, 4.0, 3)
    joint = geo.loft("mjoint", [rr(-W / 2 + 1, W / 2 - 1, 11.6, H - 1, 4, y, 2) for y in (JOINT - 1, JOINT + 6)], m["dark"], False, False)
    y0, y1, z0, z1, n = 211.0, BACK + 4, 87.6, 164.5, 15
    p = (z1 - z0) / (n - 1)
    for s in (-1, 1):
        geo.cut(ob, [geo.box("s", (3.0, y1 - y0, 2.5), (s * W / 2, (y0 + y1) / 2, z0 - 1.25 + p * i), None, 0) for i in range(n)], k)
        slots = []
        ln = BACK - y0
        for i in range(1, 13):
            row = 12 - i  # from the top
            longer = 0.36 + 0.135 * math.sqrt(max(0.0, 1 - ((row - 5.5) / 6.4) ** 2))
            spans = [(0.0, 0.18), (0.24, longer)] if i < 13 else []
            if i >= 2:
                spans.append((0.80, 0.955))
            for a, b in spans:
                slots.append(geo.box("s", (14, ln * (b - a), 2.0), (s * (W / 2 - 5.6), y0 + 0.3 + ln * (a + b) / 2, z0 - 1.0 + p * (i + 0.0)), None, 0))
        geo.cut(ob, slots, m["void"])
    base = [foot(k, -12.0, 53.8, 18, 4), foot(k, 54.6, 272.0, 2, 1), geo.box("mseam", (298, 4, 10), (0, 54.2, 1.0), m["dark"], 0)]
    return ob, [joint, *base]


def under(y):
    """Height of the housing's underside: it falls from the chin to the joint."""
    return max(10.6, CH0 - (CH0 - 10.6) * (y + 21) / (JOINT + 20))


def foot(k, y0, y1, r, seg):
    """Foot, 314 mm wide at the housing and a little narrower on the desk; its front corners are round and lean in."""
    front = y0 < 0

    def lp(g, dy, z):
        a, b = y0 + (dy if front else 0), y1
        q = max(r - g / 2, 1)
        return geo.xy(geo.rrect(314 - 2 * g, b - a, (q, 0.01, 0.01, q) if front else (0.01, q, q, 0.01), seg, 0, (a + b) / 2), z)

    return geo.loft("mbase", [lp(4.6, 11, 0), lp(3.6, 9.5, 1.0), lp(0, 0, lambda x, y: under(y) + 0.8)], k)


def trimmer(m, x, z, y, arts):
    c = ports.circle
    shaft = ports.turned("trim", [(c(4.6, 16), y - 4), (c(4.6, 16), y + 0.8), (c(4.0, 16), y + 1.4)], m["dark"], x, z, False, True)
    return [shaft, geo.box("trimslot", (1.1, 0.3, 6.4), (x, y + 1.35, z - 3.2), m["tin"], 0)]


def back(m, arts, shell):
    """Connector strip as drawn in the AKF12 manual; its height on the rear is an estimate. Vents above it
    are likely but no photograph shows them: left out."""
    cx, cz, w, h = PANEL
    y = BACK - 4.0
    geo.cut(shell, [geo.prism("s", geo.rrect(w, h, 4, 3, cx, cz), "y", y, BACK + 9, None)], m["mon"])
    left, scale = cx + w / 2, w / 866.0  # drawing: 866 x 136 units, seen from the rear

    def at(u, v):
        return left - (u - 50) * scale, cz + h / 2 - (v - 1178) * scale

    out = []
    x, z = at(101, 1255)
    out.append(geo.box("mblank", (26.5, 1.2, 32), (x, y + 0.3, z - 16), m["mon"], 0.4, 1))
    c = ports.circle
    x, z = at(248, 1262)
    out += [ports.turned("mphono", [(c(6.6, 20), y - 0.4), (c(6.6, 20), y + 0.8), (c(4.15, 20), y + 0.8), (c(4.15, 20), y + 8), (c(3.4, 20), y + 8), (c(3.4, 20), y + 1)], m["steel"], x, z, False, True),
            ports.turned("mphin", [(c(3.3, 16), y + 7.2), (c(1.6, 16), y + 7.2), (c(1.6, 16), y + 2)], m["white"], x, z, False, True)]  # fmt: skip
    x, z = at(320, 1262)
    out += [ports.turned("mdin", [(c(8.8, 24), y - 0.4), (c(8.8, 24), y + 1.6), (c(7.6, 24), y + 1.6), (c(7.6, 24), y - 0.2)], m["steel"], x, z, False, False),
            ports.plate("mdinf", c(7.6, 24), x, z, y + 0.25, m["plate"], arts["din"][0], (15.2, 15.2))]  # fmt: skip
    x, z = SCART
    o = [(-23, -6.4), (23, -6.4), (23, 6.4), (-20, 6.4), (-23, 3.0)]
    ow = [(a * 1.09, b * 1.2) for a, b in o]
    out += [ports.turned("scartrim", [(ow, y - 0.4), (ow, y + 2.4), (o, y + 2.4), (o, y - 0.2)], m["steel"], x, z, False, False),
            ports.plate("scartf", o, x, z, y + 0.2, m["plate"], arts["scart"][0], (46, 12.8))]  # fmt: skip
    for u in (705, 762, 873):
        out += trimmer(m, *at(u, 1256), y, arts)
    for n, u, v, cap in (("m_audio", 251, 1297, 2.3), ("m_ttl", 320, 1301, 2.3), ("m_euro", 520, 1220, 2.6), ("m_vh", 706, 1286, 2.2), ("m_vc", 768, 1286, 2.2), ("m_hw", 871, 1286, 2.2)):
        x, z = at(u, v)
        out.append(mark(m, arts, n, cap, (x, y + 0.08, z), (-1, 0, 0), (0, 0, 1)))
    return out


_s = PANEL[2] / 866.0
SCART = (PANEL[0] + PANEL[2] / 2 - (518 - 50) * _s, PANEL[1] + PANEL[3] / 2 - (1264 - 1178) * _s)
MAINS = (PANEL[0] + PANEL[2] / 2 - 51 * _s, 38.0)  # where the captive mains lead leaves: ESTIMATE


def monitor(m, arts):
    parts, glass = front(m, arts)
    shell, rest = body(m)
    parts += [shell, *rest, *back(m, arts, shell)]
    return parts, glass


def far(mat):
    w = W / 2

    def lean(lp):
        return [geo.Vector((p.x, p.y + LEAN * (p.z - H), p.z)) for p in lp]

    a, b = lean(rr(-w + 2, w - 2, CH0 + 1, H - 2, 4, 0, 1)), lean(rr(-w, w, CH0, H, 4, 4, 1))
    back_ = [rr(-w, w, 10.6, H, 4, y, 1) for y in (JOINT, 158)]
    low = [rr(-w, w, 10.6, 296, 4, 161.5, 1), rr(-w, w, 23, 234, 4, BACK, 1)]
    ob = geo.loft("f", [a, b, *back_, *low], mat)

    def hole(x, z, y, s=0.0):
        return [geo.Vector((sx * (x + (s if abs(sx) < 1 else 0)), y if not callable(y) else y(sx * x, sz * z), CZ + sz * z)) for sx, sz in
                ((1, -1), (1, -0.4), (1, 0.4), (1, 1), (0.4, 1), (-0.4, 1), (-1, 1), (-1, 0.4), (-1, -0.4), (-1, -1), (-0.4, -1), (0.4, -1))]  # fmt: skip

    depth = lambda x, z: geo.tube_y(x, z, 0, APEX, RADIUS) + 5  # noqa: E731
    tool = geo.loft("s", [hole(143, 107.5, -9), hole(142, 107, 0.5), hole(136.6, 102.4, depth)], None)
    geo.cut(ob, [shear(tool)], mat)
    chin = shear(geo.box("f", (W, 8, CH1 - CH0), (0, -1, CH0), mat, 0))
    return [ob, chin, foot(mat, -12.0, 272.0, 18, 1)]
