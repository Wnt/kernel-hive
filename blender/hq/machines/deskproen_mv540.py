"""Compaq MV540 15-inch CRT monitor. Built round its own origin: x 0 in the middle, y 0 in the plane of
the four corners of the screen opening, z 0 the desk under the stand. Front -Y, millimetres.
Any desk set can import it: `monitor(m, arts)`, `far(mat)`, `EXIT`. Sources: deskproen.sources.md.
"""

import math

import geo
import ports

from machines.deskproen_kit import cling, curve, drop_faces, tree
from machines.dim8100_live import tag

# --- the tube: every number of the curved screen is here and nowhere else ------------------------
# Fitted to the edge of the opening and of the lit raster in listing 920058816525, photos 01 and 07
# (one lens, two camera places, edges found to 0.4 pixel), then scaled so that the lit diagonal is
# the 350.5 mm viewable image of Compaq's MV540 manual.
GLASS_W, GLASS_H = 287.7, 215.9  # visible glass = opening of the front, between its corners
GLASS_R = 1.5  # corner radius of the opening
SAG_X, SAG_Z = 9.55, 7.11  # how far the middle stands in front of the side and of the top edges
RADIUS = GLASS_W**2 / (8 * SAG_X)  # 1083 mm sideways, what geo.crt_face takes
VERT = SAG_Z / SAG_X * (GLASS_W / GLASS_H) ** 2  # 1.32: 819 mm up and down. Curved both ways, not a Trinitron
APEX = -(SAG_X + SAG_Z)  # depth of the middle of the glass
LIT_W, LIT_H = 279.3, 212.0  # the lit raster, drawn on the glass itself; black border 4.2 mm at the sides
LIP = 2.1  # the front covers the glass this much at the top: photos 01, 07 show no black above the picture


W, TOP, REAR = 368.0, 397.0, 391.0
CZ = 236.0  # middle of the glass above the desk
SEAM = 45.0  # joint of front and rear moulding
LOW = 55.0  # lowest point of the front moulding, in the middle of its bowed edge
EXIT = (-8.0, 356.0, 88.0)  # where the video cable leaves the housing, going back and down
INLET = (80.0, 343.0, 100.0)

# side profile of the front moulding: depth of the face at the outer edges, by height
EDGE = curve([(55, 27), (76, 24), (90, 19.5), (99, 17), (126, 12), (168, 8.5), (220, 7), (300, 8), (397, 9)])
CREST = curve([(50, 392), (76, 382), (102, 374), (133, 366), (158, 361), (200, 352), (252, 337), (308, 313), (345, 288), (368, 262), (383, 236), (391, 214)])
KEEL = curve([(76, 90), (140, 92), (200, 100), (250, 113), (300, 128), (345, 142), (368, 154), (383, 172), (391, 198)])
HALF = curve([(76, 172), (130, 177), (200, 180), (250, 178), (300, 168), (340, 149), (365, 125), (383, 92), (391, 52)])


def bow(x, z):
    """Depth of the front's face: the middle stands 29 mm ahead of the outer edges."""
    return EDGE(z) - 29.0 * (1 - min(1.0, abs(x) / (W / 2)) ** 4)


def outline(side, top, bot, n=9):
    """Front view of the housing, drawn in by the given amounts: round shoulders, bowed lower edge."""
    z0, z1 = LOW + bot, TOP - top
    w = W - 2 * side
    r0, r1 = max(4.0, 8 - side * 0.3), max(4.5, 6.5 - side * 0.2)  # bottom, top; photo 05: the top corner is nearly square
    out = []
    for x, z in geo.rrect_n(w, z1 - z0, [r0, r1, r1, r0], 5, n, 0, (z0 + z1) / 2):
        t = max(0.0, 1 - (z - z0) / 120)
        z += (20 - 0.25 * bot) * (abs(x) / (W / 2)) ** 2.6 * t  # corners of the lower edge sit higher
        z -= 3.5 * (abs(x) / (W / 2)) ** 3 * max(0.0, 1 - (z1 - z) / 100)
        out.append((x, z))
    return out


def front(m, arts):
    rings = []
    for side, top, bot, k in ((0, 0, 0, 0), (0, 0.8, 0.4, 0.14), (0, 3.0, 1.6, 0.32), (0, 7.0, 4, 0.52), (0.2, 12.5, 7.6, 0.69), (0.8, 18.5, 12, 0.82),
                              (2.0, 24.5, 17.5, 0.92), (4.6, 29.5, 24, 0.98), (9.0, 33.5, 31, 1.0)):  # fmt: skip
        rings.append([geo.Vector((x, SEAM + (bow(x, z) - SEAM) * k, z)) for x, z in outline(side, top, bot)])

    def frame(grow, r, fn):
        p = geo.rrect_n(GLASS_W + 2 * grow, GLASS_H - LIP + 2 * grow, r, 5, 9, 0, CZ - LIP / 2)
        return [geo.Vector((x, fn(x, z), z)) for x, z in p]

    def glass(x, z):
        return geo.tube_y(x, z, CZ, APEX, RADIUS, VERT)

    rings.append(frame(13, 9, bow))
    # the lip slopes down to the glass, so that no wall shows beside the picture
    rings.append(frame(6.5, 5, lambda x, z: bow(x, z) + 0.25 * max(0.0, glass(x, z) - bow(x, z))))
    rings.append(frame(2.2, 3, lambda x, z: bow(x, z) + 0.65 * max(0.0, glass(x, z) - bow(x, z))))
    rings.append(frame(0.3, GLASS_R, lambda x, z: glass(x, z) - 0.7))
    rings.append(frame(0.0, GLASS_R, lambda x, z: glass(x, z) + 1.0))
    ob = geo.loft("mfront", rings, m["mon"], False, False)
    geo.shade(ob, math.radians(40))
    out = [ob]
    t = tree(ob)
    y = (0, 1, 0)

    def put(name, w, x, z, nu=6, nv=3, look=y, up=(0, 0, 1), start=-60):
        return cling(t, m, arts, name, w, (x, start, z), (1, 0, 0), up, look, nu, nv, 0.3)

    out.append(put("logogrey", 36.6, -120.8, 111.4, 10, 6))
    out.append(put("mv540", 24.0, 131.5, 112.6, 8, 5))
    out.append(put("tco", 30.0, 164.5, 335.5, 8, 6))
    out.append(put("osd", 56, 1.0, 87.5, 10, 8))
    out.append(put("pring", 40, 106.0, 90.0, 8, 5))
    # the cover runs over the rolled top edge: seen square-on it faces forward and up
    d = geo.Vector((0, 0.79, -0.61))
    at = geo.Vector((0, 12, 376)) - d * 60
    out.append(cling(t, m, arts, "miccover", 35, at, (1, 0, 0), (0, 0.61, 0.79), d, 8, 14, 0.2, 53))
    out += buttons(m, arts, t)
    for s in (-1, 1):
        out += side_button(m, t, s)
    return out


def side_button(m, t, s):
    """One of the two picture buttons beside the menu button (photo 04): half a pill with a round bite and a dish for the finger."""
    mid, low, bite = 1.0, 82.9, 10.7  # split line, middle height, radius of the hollow round the menu button
    dx, r = 16.6, 7.6
    pts = [(0.45, -r), (7, -r), (11.5, -r), (14.8, -r)]
    pts += [(17.7 + r * math.sin(a), -r * math.cos(a)) for a in (math.pi * i / 10 for i in range(11))]
    pts.append((14.2, r))
    a0 = math.asin((r - 9.0) / bite)
    pts += [(bite * math.cos(a0 + (-math.pi / 2 - a0 + 0.04) * i / 7), 9.0 + bite * math.sin(a0 + (-math.pi / 2 - a0 + 0.04) * i / 7)) for i in range(8)]
    at = lambda u, v: t.ray_cast(geo.Vector((mid + s * u, -60, low + v)), geo.Vector((0, 1, 0)))  # noqa: E731
    _, n, _i, _d = at(dx, 0)
    n = n if n.y < 0 else -n

    def ring(k, off, dish=None):
        """The outline drawn in by k, or a circle of radius `dish` round the finger's place."""
        out = []
        for u, v in pts:
            d = geo.Vector((u - dx, v))
            d = d.normalized() * dish if dish else d * (1 - k / d.length)
            out.append(at(dx + d.x, d.y)[0] + n * off)
        return out

    loops = [ring(0, -0.4), ring(0, 0.75), ring(0.5, 1.2), ring(0, 1.25, 5.4), ring(0, 0.7, 4.5), ring(0, 0.42, 3.0)]
    ob = geo.loft("mside", loops, m["mon"], False, True)
    geo.shade(ob, math.radians(35))
    side = geo.Vector((1, 0, 0))
    up = n.cross(side)
    up = up if up.z > 0 else -up
    c = at(dx, 0)[0] + n * 0.75  # the arrow is a thin bar bent to a triangle, so that a user's atlas needs nothing new
    tri = [c + side * s * u + up * v for u, v in ((-3.2, 2.4), (3.7, 0.0), (-3.2, -2.4), (-3.2, 2.4))]
    return [ob, geo.tube("oarrow", tri, 0.36, m["void"], 3, 1)]


def buttons(m, arts, t):
    out = []
    for x, z, r, h, sign in ((113.0, 90.4, 6.4, 1.8, "psign"), (1.0, 91.9, 6.2, 1.3, "osign"), (94.0, 90.0, 1.9, 0.5, "led")):
        q, n, _i, _d = t.ray_cast(geo.Vector((x, -60, z)), geo.Vector((0, 1, 0)))
        n = n if n.y < 0 else -n
        s, k = ([(r, -0.4), (r, h * 0.55), (r * 0.9, h * 0.9), (r * 0.55, h)], 22) if sign != "led" else ([(r, -0.4), (r, h * 0.55), (r * 0.8, h)], 12)
        ring = [[geo.Vector((x + a * math.cos(2 * math.pi * i / k), a * math.sin(2 * math.pi * i / k), b)) for i in range(k)] for a, b in s]
        ob = geo.loft("mbtn", [[geo.Vector((p.x, p.y, p.z)) for p in lp] for lp in ring], m["led"] if sign == "led" else m["mon"], False, True)
        side = geo.Vector((1, 0, 0))
        up = n.cross(side)
        if up.z < 0:
            up = -up
        for v in ob.data.vertices:
            c = v.co.copy()
            v.co = q + side * (c.x - x) + up * c.y + n * c.z
        ob.data.update()
        geo.shade(ob, math.radians(40))
        out.append(ob)
        if sign == "led":
            tag("lamp_monitor", ob)
        else:
            (rect, asp), size = arts[sign], 7.1 if sign == "psign" else 10.4
            out.append(geo.decal("d_" + sign, size * asp, size, q + n * (h + 0.08), side, up, m["decal"], rect))
    return out


def section(y, seg=7, n=5):
    """Slice of the rear dome: round shoulders, wider below, rounded keel. Next to the flange it is as wide as the flange, with tighter shoulders."""
    z0, z1, w = KEEL(y), CREST(y), HALF(y)
    h = z1 - z0
    f, g = (min(1.0, max(0.0, (y - 85) / d)) for d in (110, 250))
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    r1, r0 = min(26 + 52 * f, w * 0.62, h * 0.48), min(44, w * 0.6, h * 0.4)
    out = []
    for x, z in geo.rrect_n(2 * w, h, [r0, r1, r1, r0], seg, n, 0, (z0 + z1) / 2):
        x *= 1 - (0.02 + 0.11 * g) * max(0.0, (z - 150) / 220)
        z += 7 * (abs(x) / w) ** 2 * max(0.0, 1 - (z - z0) / 60)
        out.append(geo.Vector((x, y, z)))
    return out


def back(z):
    """Depth of the flange's rear edge at the side: it bulges in the middle (photos 09, 14)."""
    u = min(1.0, max(0.0, (z - 90) / 270))
    return 76 + 13 * math.sin(math.pi * u) if u < 0.5 else 85 + 4 * math.sin(math.pi * u)


def skin():
    """Rear housing as one surface, ring by ring. The flange's top sweeps down in a saddle and meets the dome in a wide, shallow
    S; its flat side cheeks end in an edge and step in to the dome. Every ring has the point order of outline()."""
    out0, cheek = outline(0.2, 0.4, 1), []
    for s, k in ((0, 0.5), (0.02, 0), (0.25, 0), (0.5, 0), (0.75, 0), (0.94, 0), (1.0, 1.6)):
        lp = []
        for x, z in out0:
            w = min(1.0, abs(x) / (W / 2)) ** 2.5
            up, dn = max(0.0, (z - 290) / 104), max(0.0, (150 - z) / 95)
            q = z - up * (17 * s**1.5 * (1 - w) + 41 * s * s * w) + 8 * s * s * dn
            lp.append(geo.Vector((x * (1 - k / (W / 2)), SEAM + 0.7 + (back(q) - SEAM - 0.7) * s, q - k * (0.6 if up > 0.9 else 0))))
        cheek.append(lp)
    near = section(95, 5, 9)
    land, on = [], []
    for p in near:
        f = min(1.0, max(0.0, (p.z - 336) / 36))
        land.append(back(p.z) + 1 + f * 27 * (1 - min(1.0, abs(p.x) / 177) ** 2.5))
        on.append(f)

    def slice_at(ys, drop):
        """Points of the dome at their own depths; its shoulders are lowered to the end of the cheek, or a black pocket opens there."""
        out = [section(y, 5, 9)[i] for i, y in enumerate(ys)]
        return [geo.Vector((p.x, p.y, p.z - drop * f * min(1.0, abs(p.x) / 172) ** 4)) for p, f in zip(out, on, strict=True)]

    goal, ahead = slice_at(land, 15), slice_at([y + 8 for y in land], 14)
    blend = [[], []]
    for i, (p, q) in enumerate(zip(cheek[-1], goal, strict=True)):
        long = (q - p).length
        soft = long * on[i] * (1 - min(1.0, abs(p.x) / 172) ** 4)  # straight at the cheeks, where a curve would fold over itself
        a = (cheek[-2][i] - cheek[-4][i]).normalized() * soft
        b = (ahead[i] - q).normalized() * soft
        for lp, t in zip(blend, (0.33, 0.67), strict=True):
            lp.append(p * (2 * t**3 - 3 * t * t + 1) + a * (t**3 - 2 * t * t + t) + q * (3 * t * t - 2 * t**3) + b * (t**3 - t * t))
    mid = slice_at([(y + 138) / 2 for y in land], 6)
    return [*cheek, *blend, goal, mid, *(section(y, 5, 9) for y in (138, 168, 200, 235, 270, 300, 325, 345, 358, 368, 376, 383, 388, 391))]


def shell(m, arts):
    """Rear housing: flange and dome in one, two drop-shaped side fields, vent and badge."""
    dome = geo.loft("mdome", skin(), m["mon"], False, True)
    geo.shade(dome, math.radians(42))
    out = [dome, geo.loft("mjoint", [[geo.Vector((x, SEAM + d, z)) for x, z in outline(0.9, 1.0, 1.4)] for d in (-0.6, 1.2)], m["groove"], False, False)]
    t = tree(dome)
    for s in (-1, 1):
        out += field(m, t, s)
        for z in (285, 187):
            out.append(geo.box("slit", (0.5, 1.4, 11), (s * (W / 2 - 0.1), SEAM + 0.3, z - 5.5), m["void"], 0))
    under_field(dome)
    ft = tree(*[o for o in out if o.name.startswith("mfield")])
    for s in (-1, 1):
        out.append(cling(ft, m, arts, "bigq", 96, (s * 260, 182, 207), (0, s, 0), (0, 0, 1), (-s, 0, 0), 9, 9, 0.3))
    # vent in the upper rear, laid on from behind and above
    k = geo.Vector((0, -0.62, -0.78)).normalized()
    up = geo.Vector((0, -0.78, 0.62)).normalized()
    c = geo.Vector((0, 225, 338)) - k * 90 - up * 11
    out.append(cling(t, m, arts, "grille", 184, c, (-1, 0, 0), up, k, 14, 32, 0.85, 262))
    out += ribs(m, t, c, up, k)
    if "screwpit" in arts:  # hollow with a screw in it, two of them in the flange's top
        for s in (-1, 1):
            out.append(cling(t, m, arts, "screwpit", 11, (s * 141, 66, 440), (-1, 0, 0), (0, -1, 0), (0, 0, -1), 3, 10, 0.35))
    # oval badge field
    n = 40
    oval = [geo.Vector((58 * math.cos(2 * math.pi * i / n), 0, 24.5 * math.sin(2 * math.pi * i / n))) for i in range(n)]
    loops = []
    for g, d in ((1.012, -3.0), (1.0, 0.35), (0.97, 1.0), (0.75, 1.5), (0.5, 1.7), (0.2, 1.8)):
        lp = []
        for p in oval:
            q = t.ray_cast(geo.Vector((p.x * g, 500, 216 + p.z * g)), geo.Vector((0, -1, 0)))[0]
            lp.append(geo.Vector((p.x * g, q.y + d, 216 + p.z * g)))
        loops.append(lp)
    badge = geo.loft("mbadge", loops, m["mon"], False, True)
    out.append(badge)
    seam = geo.loft("mbadgeline", [[p * 1.0 + geo.Vector((p.x * 0.018, 0.3 - e, (p.z - 216) * 0.03)) for p in loops[1]] for e in (0, 2)], m["groove"], False, False)
    out.append(seam)
    out.append(cling(tree(badge), m, arts, "logoemb", 76, (0, 480, 213), (-1, 0, 0), (0, 0, 1), (0, -1, 0), 14, 5, 0.35))
    return out


def ribs(m, t, c, up, k):
    """The long bars of the vent, raised between the rows of cells."""
    out = []
    for i in range(30):
        x = (i - 14.5) * 6.15
        u = min(1.0, abs(x) / 87)
        a, b = (118 - 16 * (1 - u * u)) * 1.09, (-102 - 16 * (1 - u * u)) * 1.09
        lo, hi = [], []
        for j in range(10):
            o = c + geo.Vector((x, 0, 0)) + up * (a + (b - a) * j / 9)
            q = t.ray_cast(o, k)[0]
            if q is None:
                continue
            lo.append(q)
            hi.append(q - k * 0.9)
        bar = [[a + geo.Vector((e, 0, 0)) for a, e in ((p, -1.35), (q, -1.05), (q, 1.05), (p, 1.35))] for p, q in zip(lo, hi, strict=True)]
        out.append(drop_faces(geo.loft("rib", bar, m["mon"]), lambda _c, n: n.dot(k) > 0.8))
    return out


FIELD_TOP = curve([(70, 308), (84, 306), (128, 301), (176, 291), (228, 274), (276, 257), (302, 244), (315, 233), (321, 223), (323, 216)])
FIELD_LOW = curve([(70, 103), (84, 105), (140, 112), (191, 124), (242, 145), (279, 168), (302, 184), (315, 195), (321, 205), (323, 212)])


NF = 15  # points along each long side of the field


def field_edge():
    """Outline (y, z) of the side field. It starts below the flange's cheek."""
    ys = [math.sin(math.pi / 2 * i / NF) ** 0.9 for i in range(NF + 1)]
    a, b = back(105) + 3.5, back(306) + 2.0
    edge = [(a + (322.8 - a) * u, FIELD_LOW(a + (322.8 - a) * u)) for u in ys] + [(b + (322.8 - b) * u, FIELD_TOP(b + (322.8 - b) * u)) for u in reversed(ys)]
    return edge + [(back(z) + d, z) for z, d in ((245, 2.5), (185, 2.5), (145, 3.5), (130, 4.5), (119, 4.5))]  # along the cheek, where the rim has run out


def inset(edge, d):
    """The outline moved in by d."""
    out = []
    for i, (y, z) in enumerate(edge):
        (ya, za), (yb, zb) = edge[i - 1], edge[(i + 1) % len(edge)]
        k = math.hypot(yb - ya, zb - za)
        out.append((y - (zb - za) / k * d, z + (yb - ya) / k * d))
    return out


def under_field(dome):
    """The dome below the side fields: faces the field hides are left out, the corners of those it half hides are sunk,
    so that none of them comes through."""
    line = inset(field_edge(), 0.6)

    def hidden(p):
        hit = False
        for (ya, za), (yb, zb) in zip(line, [*line[1:], line[0]], strict=True):
            if (za > p.z) != (zb > p.z) and p.y < ya + (p.z - za) / (zb - za) * (yb - ya):
                hit = not hit
        return hit and abs(p.x) > 60

    low = [hidden(v.co) for v in dome.data.vertices]
    bm = geo.bmesh.new()
    bm.from_mesh(dome.data)
    bm.verts.ensure_lookup_table()
    gone = [f for f in bm.faces if all(low[v.index] for v in f.verts)]
    for v, q in zip(bm.verts, low, strict=True):
        if q:
            v.co.x -= math.copysign(1.4, v.co.x)
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(dome.data)
    bm.free()


def field(m, t, s):
    """Drop-shaped flat of the side with the rounded rim that runs round it (photos 09, 14). It starts below the flange's cheek."""
    n, edge = NF, field_edge()

    def on(y, z, off):
        q, nrm, _i, _d = t.ray_cast(geo.Vector((s * 260, y, z)), geo.Vector((-s, 0, 0)))
        return q + (nrm if nrm.x * s > 0 else -nrm) * off

    loops = [[on(y, z, off if i < 2 * n + 2 else min(off, 1.0)) for i, (y, z) in enumerate(inset(edge, d))] for d, off in ((-0.6, -1.6), (0.1, 0.6), (1.1, 1.3), (3.3, 1.3), (4.2, 0.6), (5.0, 0.5))]
    core = inset(edge, 5.0)
    loops += [[on(185 + (y - 185) * k, 206 + (z - 206) * k, off) for y, z in core] for k, off in ((0.95, 1.1), (0.87, 1.2), (0.74, 1.0), (0.5, 0.8), (0.1, 0.7))]
    ob = geo.loft("mfield", loops, m["mon"], False, True)
    geo.shade(ob, math.radians(60))
    return [ob]


def foot(m, arts):
    """Low box under the dome with inlet, jacks, cable and label, and the swivel foot."""
    def lp(z, x0, y0, y1, r=6):
        return geo.xy(geo.rrect(2 * x0, y1 - y0, r, 3, 0, (y0 + y1) / 2), z)

    box = geo.loft("mbox", [lp(66, 123, 78, 352), lp(67.5, 124.5, 76, 353.5), lp(110, 129, 74, 347), lp(172, 134, 74, 335)], m["mon"])
    out = [box]
    # sunk back between the two legs
    cutter = geo.hull("c", [(-99, 345.5, 60), (99, 345.5, 60), (99, 380, 60), (-99, 380, 60)], [(-106, 335.5, 136), (106, 335.5, 136), (106, 380, 136), (-106, 380, 136)], None)
    geo.cut(box, [cutter])
    for s in (-1, 1):
        out.append(geo.hull("mleg", [(s * 101, 342, 59.5), (s * 122, 342, 59.5), (s * 122, 353, 59.5), (s * 101, 353, 59.5)],
                            [(s * 101, 338, 70), (s * 124, 338, 70), (s * 124, 353, 70), (s * 101, 353, 70)], m["mon"], 2.0, 2))  # fmt: skip
    t = tree(box)

    def deep(x, z):
        return t.ray_cast(geo.Vector((x, 420, z)), geo.Vector((0, -1, 0)))[0].y

    ix, _iy, iz = INLET
    y = deep(ix, iz)
    well = geo.rrect(31, 23, 6, 4, ix, iz)
    geo.cut(box, [geo.prism("c", well, "y", y - 14, y + 10, None)], m["black"])
    face = ports.at(ports.iec_outline(24.0, 16.2, 5.0, down=False), ix, iz)
    out.append(geo.prism("minlet", geo.rrect(29, 21, 5, 3, ix, iz), "y", y - 14, y - 9, m["black"]))
    out.append(geo.loft("minwell", [geo.xz(face, y - 8.9), geo.xz(face, y - 8.95)], m["void"], False, True))
    out += ports.blades(m, ix, iz, y - 4, down=False)
    for x, r, core in ((44, 5.2, "salmon"), (23, 5.9, "black")):
        z = 98.0
        y = deep(x, z)
        geo.cut(box, [geo.cylinder("c", r, y - 12, y + 6, "y", None, (x, z), 24)], m["mon"])
        out.append(geo.cylinder("mjackbed", r + 1, y - 9, y - 8, "y", m["void"], (x, z), 16))
        s = [(ports.circle(3.7, 16), y - 8), (ports.circle(3.7, 16), y - 5.6), (ports.circle(1.8, 16), y - 5.6), (ports.circle(1.8, 16), y - 8)]
        out.append(ports.turned("mjack", s, m[core], x, z))
    t = tree(box)
    look = (0, -1, 0)
    out.append(cling(t, m, arts, "jacksigns", 31, (33.5, 420, 86.5), (-1, 0, 0), (0, 0, 1), look, 1, 1, 0.15))
    out.append(cling(t, m, arts, "caution", 90, (49, 420, 123.5), (-1, 0, 0), (0, 0, 1), look, 1, 1, 0.15))
    out.append(cling(t, m, arts, "monlabel", 60, (-65, 420, 95.5), (-1, 0, 0), (0, 0, 1), look, 1, 1, 0.15, mat="plate"))
    y = deep(-8, 90)
    out.append(geo.hull("mplate", [(-26, y - 1, 64), (10, y - 1, 64), (10, y + 4.4, 64), (-26, y + 4.4, 64)], [(-26, y - 6, 110), (10, y - 6, 110), (10, y - 2.6, 110), (-26, y - 2.6, 110)], m["mon"], 0.7, 1))
    for s in (-1, 1):
        out.append(cling(t, m, arts, "sideholes", 132, (s * 200, 267, 110), (0, 1, 0), (0, 0, 1), (-s, 0, 0), 2, 2, 0.15, 84))  # its middle row of points lies on the fold of the box
    prof = [(101, 0), (104.6, 1.4), (105, 4), (102.5, 7.5), (92, 13), (74, 21), (58, 32), (52, 44), (52, 66)]
    n = 36
    rings = [[geo.Vector((r * math.sin(2 * math.pi * i / n), 125 + r * math.cos(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof]
    st = geo.loft("mfoot", rings, m["mon"], True, False)
    geo.shade(st, math.radians(45))
    out.append(st)
    return out


def relief(m):
    """Moulded strain relief of the fixed video cable, with its double row of cut-outs."""
    x, y, z = EXIT
    out = []
    a, b = geo.Vector((x, y - 9, z + 14)), geo.Vector((x, y + 9, z - 22))
    d = (b - a).normalized()
    u = geo.Vector((1, 0, 0))
    v = d.cross(u)
    loops = []
    for i in range(17):
        f = i / 16
        r = 7.6 - 2.2 * f - (0.9 if i % 2 and 1 < i < 15 else 0)
        c = a + (b - a) * f
        loops.append([c + u * r * math.cos(2 * math.pi * k / 12) + v * r * math.sin(2 * math.pi * k / 12) for k in range(12)])
    out.append(geo.loft("mrelief", loops, m["vcable"]))
    return out, tuple(b - d * 2), tuple(d)


def monitor(m, arts):
    """(parts, glass, end of the cable's relief, its direction)"""
    glass, edge = geo.crt_face(GLASS_W + 1.2, GLASS_H + 1.2, RADIUS, APEX, CZ, (LIT_W, LIT_H), m["screen"], m["tube"], vert=VERT, corner=2.0)
    r, end, way = relief(m)
    return [edge, *front(m, arts), *shell(m, arts), *foot(m, arts), *r], glass, end, way


def far(k, fine=False):
    """Low solids that the near version is baked onto. Front, flange and dome follow the near rings, and the box under the dome
    tapers like the near one, so that the bake finds its surface everywhere. About 430 triangles in a desk set, 1040 when `fine`."""
    if fine:
        pick = body = range(0, 56, 2)
        rings, sides = (0, 4, 6, 8, 9, 11, 13, 15, 17, 18, 20, 22, 24), 16
    else:  # the corners of each side, and four more points where the edge is bowed, at the top and the bottom
        pick = [i * 14 + j for i in range(4) for j in ((0, 5) if i % 2 == 0 else (0, 5, 7, 9, 11, 13))]
        body = [i * 14 + j for i in range(4) for j in ((0, 2, 5) if i % 2 == 0 else (0, 3, 5, 9))]  # the dome's shoulders are too round for one chord
        rings, sides = (0, 6, 9, 13, 16, 18, 21, 24), 12
    near = skin()
    rear = geo.loft("f", [[near[i][j] for j in body] for i in rings], k, False, True)
    face = []
    for side, top, low, q in ((0.2, 0.4, 1, None), (0, 7, 4, 0.52), (2, 24.5, 17.5, 0.92), (9, 33.5, 31, 1)):
        ring = outline(side, top, low)
        face.append([geo.Vector((x, SEAM + (0.7 if q is None else (bow(x, z) - SEAM) * q), z)) for x, z in (ring[j] for j in pick)])
    ring = geo.rrect_n(GLASS_W, GLASS_H - LIP, 9, 5, 9, 0, CZ - LIP / 2)
    face.append([geo.Vector((x, geo.tube_y(x, z, CZ, APEX, RADIUS, VERT) + 0.6, z)) for x, z in (ring[j] for j in pick)])
    bezel = geo.loft("f", face, k, False, False)
    box = geo.loft("f", [geo.xy([(-w, a), (w, a), (w, b), (-w, b)], z) for w, a, b, z in ((124, 76, 353, 66), (129, 74, 347, 110), (134, 74, 335, 172))], k)
    circle = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    stand = geo.loft("f", [[geo.Vector((r * c, 125 + r * s, z)) for c, s in circle] for r, z in ((105, 2), (92, 13), (58, 32), (52, 66))], k, False, False)
    for ob in (rear, bezel, stand):
        geo.shade(ob, math.radians(45))
    return [rear, bezel, box, stand]
