"""VT100 terminal covers: top half, bottom half, black front moulding, picture tube, slots, feet.

Machine frame: x to the viewer's right, y from the front lip (0) to the rear (360), z up from the
desk, millimetres. The front leans back LEAN degrees; what sits on it is built upright (y = 0 the
front face, z = up the slope from the seam) and laid over by `lean`. Sizes: vt100.sources.md.
"""

import math

import geo
import pipeline as pl
from parts import mark

SEAM, TOP, REAR = 116.5, 369.6, 360.0
FRONT, BACK = 39.2, 0.024  # the front top corner lies FRONT mm back; the rear wall leans in BACK mm a mm above the seam
WALL = 2.5
LEAN = math.degrees(math.atan2(FRONT, TOP - SEAM))
SLOPE = 7.6
CX, CV = -56.5, 114.5  # middle of the picture, across and up the front
RASTER = (204.0, 153.0)  # 4:3 like the station's picture; as wide as the real 203 mm character field
RADIUS, APEX = 540.0, 30.0  # curve of the glass, and how deep its middle lies behind the front
DOOR = (90.7, 203.5, 29.2, 301.5)  # opening in the rear wall


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#d8d0ba", 0.58, normal=0.75, **g),
        "black": pl.material("black", "#35302d", 0.5, normal=0.6, **g),
        "panel": pl.material("panel", "#323337", 0.52, normal=0.5, **g),
        "key": pl.material("key", "#ffffff", 0.24, tex=f"{a}/vt100_keys.png"),
        "step": pl.material("step", "#252527", 0.24),
        "dark": pl.material("dark", "#141414", 0.5),
        "void": pl.material("void", "#030303", 1.0),
        "matt": pl.material("matt", "#0d0d0e", 0.92),
        "shade": pl.material("shade", "#3a3427", 0.95),
        "pop": pl.material("pop", "#ece8da", 0.4),
        "rubber": pl.material("rubber", "#1c1c1d", 0.42),
        "steel": pl.material("steel", "#c4c0b4", 0.33, 0.9),
        "gold": pl.material("gold", "#c9a24a", 0.35, 0.9),
        "lampoff": pl.material("lampoff", "#331f22", 0.3),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/vt100_decals.png", blend=True),
        "screen": pl.material("screen", "#29302d", 0.12),
        "tube": pl.material("tube", "#2b322f", 0.14),
    }


def half(z):
    """Half the width at height z: widest at the seam, both covers draw in."""
    return 228.5 - (0.055 * (z - SEAM) if z > SEAM else 0.066 * (SEAM - z))


def round_off(pts, seg=7):
    """[(y, z, r), ...] corners -> points, every corner an arc of radius r."""
    out = []
    n = len(pts)
    for i, (y, z, r) in enumerate(pts):
        if r <= 0:
            out.append((y, z))
            continue
        p = geo.Vector((y, z))
        a = (geo.Vector(pts[i - 1][:2]) - p).normalized()
        b = (geo.Vector(pts[(i + 1) % n][:2]) - p).normalized()
        ang = a.angle(b)
        c = p + (a + b).normalized() * (r / math.sin(ang / 2))
        d = r / math.tan(ang / 2)
        s, e = p + a * d - c, p + b * d - c
        a0, a1 = math.atan2(s.y, s.x), math.atan2(e.y, e.x)
        t = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c.x + r * math.cos(a0 + t * k / seg), c.y + r * math.sin(a0 + t * k / seg)) for k in range(seg + 1)]
    return out


def inset(pts, d):
    """The outline moved in by d (mitred)."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s = d if area > 0 else -d
    out = []
    for i, p in enumerate(pts):
        p = geo.Vector(p)
        a = (p - geo.Vector(pts[i - 1])).normalized()
        b = (geo.Vector(pts[(i + 1) % len(pts)]) - p).normalized()
        na, nb = geo.Vector((-a.y, a.x)), geo.Vector((-b.y, b.x))
        m = (na + nb).normalized()
        q = p + m * s / max(m.dot(na), 0.3)
        out.append((q.x, q.y))
    return out


def across(name, prof, mat, less=0.0):
    """Side outline swept from flank to flank, following the draft of the sides."""
    loops = [[geo.Vector((s * (half(z) - less), y, z)) for y, z in prof] for s in (-1, 1)]
    return geo.loft(name, loops, mat)


def upper(low):
    f = (TOP - SEAM) / FRONT
    rear = TOP - (REAR - 5 - FRONT) * math.tan(math.radians(SLOPE))
    return round_off([((low - SEAM) / f, low, 0), (FRONT, TOP, 28), (REAR - BACK * (rear - SEAM), rear, 26),
                      (REAR - BACK * (low - SEAM), low, 0)])  # fmt: skip


def lower(high):
    return round_off([(0, high, 0), (0, 97, 13), (49.2, 91, 15), (54.6, 12, 16), (353.4, 12, 18),
                      (REAR, SEAM, 0), (REAR, high, 0)])  # fmt: skip


def slab(z0, z1):
    return geo.box("s", (600, 600, z1 - z0), (0, 180, z0), None, 0)


# --- path of the front moulding: up the front, round the corner, back over the top ------


def _path():
    a, b, r = math.radians(LEAN), math.radians(SLOPE), 28.0
    up, back = geo.Vector((math.sin(a), math.cos(a))), geo.Vector((math.cos(b), -math.sin(b)))
    corner = geo.Vector((FRONT, TOP))
    turn = up.angle(back)
    cut = r * math.tan(turn / 2)
    first = (corner - geo.Vector((0, SEAM))).length - cut

    def at(s):
        """Point on the outside of the cover s mm from the seam, and the outward normal."""
        if s <= first:
            return geo.Vector((0, SEAM)) + up * s, geo.Vector((-up.y, up.x))
        if s >= first + r * turn:
            return corner + back * (cut + s - first - r * turn), geo.Vector((-back.y, back.x))
        t = (s - first) / r
        n = geo.Vector((-math.cos(a + t), math.sin(a + t)))
        c = corner - up * cut - geo.Vector((-up.y, up.x)) * r
        return c + n * r, n

    return at, first, r * turn, cut


def wrap(name, x0, x1, s0, s1, r0, r1, out, inn, mat, grow=0.0):
    """Curved plate lying on the cover from s0 to s1 along the path, corners r0 (low) and r1 (far end)."""
    at, first, bend, _ = _path()
    x0, x1, s0, s1, r0, r1 = x0 - grow, x1 + grow, s0 - grow, s1 + grow, r0 + grow, r1 + grow
    n = 7
    ss = [s0 + r0 * (1 - math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    ss += [first + bend * i / 8 for i in range(9)]
    ss += [s1 - r1 * (1 - math.cos(math.pi / 2 * i / n)) for i in range(n, -1, -1)]
    loops = []
    for s in ss:
        d = 0.0
        for r, e in ((r0, s - s0), (r1, s1 - s)):
            if e < r:
                d = r - math.sqrt(max(r * r - (r - e) ** 2, 0))
        p, nrm = at(s)
        a, b = p + nrm * out, p + nrm * inn
        loops.append([geo.Vector((x0 + d, b.x, b.y)), geo.Vector((x1 - d, b.x, b.y)),
                      geo.Vector((x1 - d, a.x, a.y)), geo.Vector((x0 + d, a.x, a.y))])  # fmt: skip
    return geo.loft(name, loops, mat)


def lean(ob):
    return geo.move(ob, (0, 0, SEAM), (-LEAN, 0, 0))


def bowed(w, h, r, y, k, cx, cz):
    """Rounded opening whose sides bow outward like the face of a tube."""
    out = []
    for x, z in geo.rrect_n(w, h, r, 5, 8):
        bx = x + math.copysign(3.0 * k * (1 - (2 * z / h) ** 2), x) * min(1, abs(2 * x / w)) ** 6
        bz = z + math.copysign(4.0 * k * (1 - (2 * x / w) ** 2), z) * min(1, abs(2 * z / h)) ** 6
        out.append(geo.Vector((cx + bx, y, cz + bz)))
    return out


BEZ = (-199.0, 89.0, 24.8)  # left, right and lower edge of the moulding


def moulding(m):
    """The black front: plate over the corner, funnel down to the tube."""
    _, first, bend, cut = _path()
    far = first + bend + (232.5 - FRONT) / math.cos(math.radians(SLOPE)) - cut
    plate = wrap("front", *BEZ[:2], BEZ[2], far, 28, 22, 0.9, -1.6, m["black"])
    geo.bevel(plate, 1.2, 2, 40)
    hole = geo.prism("s", geo.rrect(267, 178.6, 14, 5, CX, 129.2), "y", -9, 9, None)
    geo.cut(plate, [lean(hole)], m["black"])

    def lp(dw, y, w=267.0, h=178.6, cz=129.2, r=14.0, k=0.0):
        return bowed(w + 2 * dw, h + 2 * dw, r + dw, y, k, CX, cz)

    def back(dw, d, w, h):
        """The same outline laid on the curved glass, d mm behind its surface."""
        return [geo.Vector((p.x, geo.tube_y(p.x - CX, p.z, CV, APEX, RADIUS) + d, p.z)) for p in lp(dw, 0, w, h, CV, 15, 1)]

    funnel = geo.loft("funnel", [lp(1.6, 1.4), lp(1.6, -1.9), lp(0.9, -2.7), lp(-0.4, -2.7), lp(-1.3, -1.8),
                                 lp(-1.8, 0.5), back(0, -2.4, 249, 157), back(0, 0.5, 247, 153),
                                 back(2.2, 1.4, 247, 153), back(3.4, -2.4, 249, 157)],
                      m["black"], closed=True)  # fmt: skip
    return [plate, lean(funnel)], far


def tube(m):
    glass, edge = geo.crt_face(264, 172, RADIUS, APEX, CV, RASTER, m["screen"], m["tube"], 14)
    for g in (glass, edge):
        geo.move(g, (CX, 0, 0))
        lean(g)
    return glass, edge


def slot(cx, cy, w, h, seg=2):
    return geo.rrect(w, h, min(w, h) / 2 - 0.05, seg, cx, cy)


def top_cover(m, arts, holes):
    """Upper half with its slots; `holes` are cutters the rear panel asks for."""
    c = m["case"]
    ob = across("top", upper(80), c)
    geo.bevel(ob, 4, 4, 40)
    geo.cut(ob, [across("s", inset(upper(60), WALL), None, WALL)], c)
    geo.cut(ob, [slab(40, SEAM + 0.75)], c)
    black, far = moulding(m)
    bead = wrap("bead", *BEZ[:2], BEZ[2], far, 28, 22, 1.3, -1.0, c, 3.0)  # pale raised rim round the moulding
    geo.cut(bead, [wrap("s", *BEZ[:2], BEZ[2], far, 28, 22, 4, -9, None, 0.35)], c)
    geo.bevel(bead, 0.7, 2, 50)
    geo.cut(ob, [wrap("s", *BEZ[:2], BEZ[2], far, 28, 22, 4, -9, None, 0.35)], c)
    x0, x1, _, z1 = DOOR
    pts = geo.rrect(x1 - x0, z1 - 60, 8, 4, (x0 + x1) / 2, (z1 + 60) / 2)
    geo.cut(ob, [geo.prism("s", pts, "y", 340, 380, None)], c)
    geo.cut(ob, [geo.prism("s", slot(76.3 - 5.66 * i, 310, 3, 98), "y", 346, 380, None) for i in range(49)], m["shade"])
    geo.cut(ob, [geo.prism("s", slot(151.5, 68.5 + 5.98 * i, 89, 3), "z", 300, 380, None) for i in range(46)], m["shade"])
    for h in holes:
        geo.cut(ob, [h], c)
    parts = [ob, bead, *black]
    # name plate: a black slip with bevelled edges
    bx, bv = 158.7, (170.3 - SEAM) / math.cos(math.radians(LEAN))
    slip = [geo.xz(geo.rrect(76 - 2 * i, 17 - 2 * i, 1.2, 3, bx, bv), y) for i, y in ((0, 0.4), (0, -1.0), (0.9, -1.9))]
    parts.append(lean(geo.loft("badge", slip, m["dark"])))
    parts.append(lean(mark(m, arts, "badge", 17.0, (bx, -1.98, bv))))
    return parts


FEET = ((-203.5, 83), (203.5, 83), (-203.5, 320), (203.5, 320), (76, 325))
PLUNGERS = ((-184, 112), (68, 112), (-160, 200), (44, 199))


def bottom_cover(m, arts, holes):
    """Lower half: tray with the undercut that the keyboard slides beneath, feet and grilles."""
    c = m["case"]
    ob = across("bottom", lower(140), c)
    geo.bevel(ob, 4, 4, 40)
    geo.cut(ob, [across("s", inset(lower(160), WALL), None, WALL)], c)
    geo.cut(ob, [slab(SEAM - 0.75, 170)], c)
    x0, x1, z0, _ = DOOR
    pts = geo.rrect(x1 - x0, 180 - z0, 8, 4, (x0 + x1) / 2, (z0 + 180) / 2)
    geo.cut(ob, [geo.prism("s", pts, "y", 338, 380, None)], c)
    geo.cut(ob, [geo.box("s", (65, 40, 14), (139.5, 362, 17), None, 0)], c)  # finger room below the door
    for h in holes:
        geo.cut(ob, [h], c)
    pocket = [(341, 14), (348.5, 22), (351, 30), (351, 39.5), (341, 39.5)]  # walls of the two finger notches
    wells = [geo.prism("notch", pocket, "x", x - 10, x + 10, c) for x in (51.4, -66)]
    for one, xs in ((ob, (51.4, -66)), (wells[0], (51.4,)), (wells[1], (-66,))):
        geo.cut(one, [geo.box("s", (16.1, 16, 25.3), (x, 352, 9), None, 0) for x in xs], c)
        geo.cut(one, [geo.box("s", (11.7, 16, 8), (x, 352, 29.2), None, 0) for x in xs], c)
    geo.cut(ob, [geo.box("s", (265, 93, 9), (-58.5, 276.5, 8), None, 0)], c)
    geo.cut(ob, [geo.box("s", (112, 241, 9), (148, 211.5, 8), None, 0)], c)
    parts = [ob, *wells, geo.box("doorwell", (69, 2, 13), (139.5, 343, 16), c, 0)]
    parts += [geo.cylinder("popper", 3.3, 28.2, 37.6, "z", m["pop"], (x, 348.8), 16, 0.6) for x in (51.4, -66)]
    down = {"right": (1, 0, 0), "up": (0, -1, 0)}
    parts.append(mark(m, arts, "brass", 97, (-58.5, 276.5, 13.6), *down.values()))
    parts.append(mark(m, arts, "mesh", 116, (148, 211.5, 13.4), (0, 1, 0), (1, 0, 0)))
    for x, y in FEET:
        frame = geo.box("footframe", (26, 26, 5), (x, y, 9.8), c, 0.6, 1)
        parts += [frame, geo.box("foot", (22, 22, 9), (x, y, 0), m["rubber"], 1.4, 2)]
    for x, y in PLUNGERS:
        parts.append(geo.cylinder("plunger", 6.5, 10.4, 13, "z", m["steel"], (x, y), 14, 0.6))
        parts.append(mark(m, arts, "slot", 11, (x, y, 10.3), *down.values()))
    parts += [geo.cylinder("popper", 4.6, 92.1, 99, "z", m["pop"], (x, 17), 14, 0.8) for x in (-178, 67)]
    # tongue that locates the upper cover
    h = half(SEAM) - WALL - 1.6
    ring = geo.prism("tongue", inset([(-h, WALL + 0.8), (h, WALL + 0.8), (h, REAR - WALL - 0.8), (-h, REAR - WALL - 0.8)], 0), "z", SEAM - 8, SEAM + 4.5, c)
    geo.cut(ring, [geo.box("s", (2 * h - 3, REAR - 2 * WALL - 4.6, 40), (0, REAR / 2, SEAM - 15), None, 0)], c)
    geo.cut(ring, [geo.box("s", (x1 - x0, 30, 40), ((x0 + x1) / 2, 356, SEAM - 15), None, 0)], c)
    geo.cut(ring, [geo.cylinder("s", 10.7, 340, 370, "y", None, (-125.3, SEAM), 20),
                   geo.prism("s", geo.rrect(6.8, 11.8, 2.4, 4, -170, SEAM), "y", 340, 370, None)], c)
    return [*parts, ring]
