"""Commodore 1084S-D, the first case with the curved front (1988): a colour monitor that other
Commodore machines can borrow. `monitor(m, arts)` gives (parts, glass) round its own origin:
x = 0 the middle, y = 0 the foremost point of the bowed front, z = 0 the desk. `far(m)` is the
plain version. Materials: see a500.materials; artwork: a500_art.artwork. Sources: a500.sources.md.
"""

import math

import geo
import pipeline as pl
from commodore import paint, plate, rca
from commodore_live import named
from machines import a500_ports as ports
from parts import mark

try:
    import bmesh
    from mathutils import Vector
except ImportError:
    bmesh = Vector = None

W, BOW = 360.0, 14.0  # the front bows forward by BOW in plan
Z0, Z1 = 7.0, 344.0  # lower and upper edge of the front frame
RASTER = (276.0, 207.0)  # a lit 1084S fills the mask
R, APEX = 540.0, 5.0  # radius of the glass and depth of its middle
FOLD = 28.0  # below this line the front is cut back
REAR = 346.0
GZ = 191.0  # middle of the picture
BAY = (-157.9, 77.1, 7.4, 27.6)  # opening behind the control door
BACK = 33.0  # y of the wall with the knobs
KNOBS = {-131.0: "VOLUME", -55.0: "COLOR", -31.0: "CONTRAST", -7.0: "BRIGHTNESS", 17.0: "H PHASE"}
GREEN = -107.0


def bow(x):
    return BOW * (2 * x / W) ** 2


def front(w, h, r, y, cz, seg=4, n=8):
    """Rounded rectangle in the bowed front surface, y behind it."""
    return [Vector((x, y + bow(x), z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def lip(w, h, r, d, seg=4, n=12):
    """Rounded rectangle lying on the glass, d behind it."""
    return [Vector((x, geo.tube_y(x, z, GZ, APEX, R) + d, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, GZ)]


def lean(z):
    return 15.5 * max(0, (FOLD - z) / (FOLD - Z0))


def split(ob, cuts, hole=None, fold=False, reach=20):
    """Cut lines into a front: `cuts` are (axis, place); the faces inside `hole` (x0, x1, z0, z1) go away."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for ax, q in cuts:
        co, no = Vector((0, 0, 0)), Vector((0, 0, 0))
        co[ax], no[ax] = q, 1
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co, plane_no=no, dist=1e-4)
    if hole:
        x0, x1, z0, z1 = hole
        gone = [f for f in bm.faces for c in [f.calc_center_median()] if x0 < c.x < x1 and z0 < c.z < z1 and c.y < reach]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
    if fold:
        for v in bm.verts:
            if v.co.z < FOLD and v.co.y < 38:
                v.co.y = min(38.0, v.co.y + lean(v.co.z))
    bm.to_mesh(ob.data)
    bm.free()


def pocket(name, x0, x1, z0, z1, face, floor, mat, n=4):
    """Walls and floor of a recess; face(x, z) is the front there, floor(x) its bottom."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    out = [(x, z0) for x in xs] + [(x, z1) for x in reversed(xs)]
    a = [Vector((x, face(x, z), z)) for x, z in out]
    b = [Vector((x, floor(x), z)) for x, z in out]
    ob = geo.loft(name, [a, b], mat, False, True)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    mid = Vector(((x0 + x1) / 2, 0, (z0 + z1) / 2))
    for f in bm.faces:  # all faces look into the recess
        c = f.calc_center_median()
        a = max(range(3), key=lambda k: abs(f.normal[k]))
        to = Vector((0, -1, 0)) if a == 1 else Vector([(mid - c)[k] * (k == a) for k in range(3)])
        if f.normal.dot(to) < 0:
            f.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(20))
    return ob


def slab(w, z0, z1, r, y, seg=4):
    return geo.xz(geo.rrect(w, z1 - z0, r, seg, 0, (z0 + z1) / 2), y)


def shell(name, stations, mat, r, cap0=True):
    """Tapered moulding through (y, width, z0, z1) with a rounded rear edge."""
    loops = [slab(w, a, b, 7, y) for y, w, a, b in stations]
    y, w, a, b = stations[-1]
    loops[-1:] = [slab(w - 2 * i, a + i, b - i, 7 - i * 0.6, y - v) for i, v in reversed(geo.edge_arc(r, 3))]
    return geo.loft(name, loops, mat, cap0, True)


def monitor(m, arts):
    glass, edge = geo.crt_face(286, 217, R, APEX, GZ, RASTER, m["screen"], m["tube"], 14, corner=8)  # the mask covers its coarse corners
    p = [edge, *face(m, arts), *sides(m), *back(m, arts), *panel(m, arts), *feet(m)]
    return p, glass


# --- front ------------------------------------------------------------------


def face(m, arts):
    p = []
    cz, h = (Z0 + Z1) / 2, Z1 - Z0
    bz, bh = 193.0, 288.0  # grey bezel plate
    ring = [front(348.6, bh + 0.8, 3.4, 9, bz), front(348.6, bh + 0.8, 3.4, 0.6, bz)]
    ring.append(front(349.6, bh + 1.8, 4, 0, bz))
    ring += [front(W - 2 * i, h - 2 * i, 7 - i * 0.6, v, cz) for i, v in geo.edge_arc(3, 3)]
    ring += [[Vector((q.x, 39.5, q.z)) for q in front(W, h, 7, 0, cz)], [Vector((q.x, 39.9, q.z)) for q in front(W - 1.4, h - 1.4, 6.6, 0, cz)]]
    frame = geo.loft("frame", ring, m["mcase"], False, False)
    # finger recess over the left end of the control door, and the fold from corner to corner
    x0, x1, top = -157.5, 76.5, 27.2
    notch = (x0, x0 + 31, top + 0.45, 34.6)
    split(frame, [(2, FOLD), (2, notch[2]), (2, notch[3]), (0, notch[0]), (0, notch[1])], notch, True)
    split(frame, [(0, BAY[0]), (0, BAY[1]), (2, BAY[2]), (2, BAY[3])], BAY, reach=30)
    geo.shade(frame, math.radians(26))
    p.append(frame)
    p.append(pocket("notch", *notch, lambda x, z: bow(x) + lean(z), lambda x: bow(x) + 4.6, m["mcase"]))
    ow, oh = 293.0, 221.0
    oz, n = 191.5, 12
    b = [front(347.6, bh, 3, 9, bz, 7, n), front(347.6, bh, 3, 1.4, bz, 7, n), front(346.6, bh - 1, 2.6, 0.9, bz, 7, n),
         front(ow + 2.4, oh + 2.4, 9.4, 0.9, oz, 7, n), front(ow, oh, 8.5, 1.9, oz, 7, n), lip(279, 210, 12, -2.2, 7), lip(276.6, 207.6, 11, 0.4, 7)]  # fmt: skip
    bez = geo.loft("bezel", b, m["bezel"], False, False)
    # the badge lies at the bottom of a shallow recess
    x, z, w, bw = -107.5, 61.8, 66.0, 13.0
    r = (x - w / 2 - 0.4, x + w / 2 + 0.4, z - bw / 2 - 0.4, z + bw / 2 + 0.4)
    split(bez, [(0, r[0]), (0, r[1]), (2, r[2]), (2, r[3])], r)
    geo.shade(bez, math.radians(24))
    p.append(bez)
    k = (bow(r[1]) - bow(r[0])) / (r[1] - r[0])

    def floor(q):
        return bow(r[0]) + k * (q - r[0]) + 0.9 + 1.0

    p.append(pocket("seat", *r, lambda q, _z: bow(q) + 0.9, floor, m["bezel"], 8))
    p.append(geo.move(plate(m, arts, "bmon", w, bw, (0, 0, 0)), (x, floor(x) - 0.07, z), (0, 0, math.degrees(math.atan(k)))))

    def strip(name, xa, xb, za, zb, mat, d, n=8):
        """Thin strip following bow and slope, d proud of the frame."""
        lo = [[Vector((xa + (xb - xa) * i / n, bow(xa + (xb - xa) * i / n) + lean(q) - e, q)) for q, e in
               ((za, -1), (za, d), (min(zb, FOLD) if za < FOLD < zb else (za + zb) / 2, d), (zb, d), (zb, -1))] for i in range(n + 1)]  # fmt: skip
        ob = geo.loft(name, lo, mat)
        geo.shade(ob, math.radians(20))
        return ob

    p += adjusters(m, arts)
    p.append(strip("door", x0, x1, 7.6, top, m["mcase"], 0.4, 12))
    p.append(strip("lamp", 148.6, 163, 39.6, 41.2, m["dim"], 0.2, 2))
    p.append(strip("bgap", 133.4, 163.2, 20.8, 34.4, m["void"], 0.14, 3))
    p.append(strip("button", 133.9, 162.7, 21.3, 33.9, m["mcase"], 0.6, 3))
    x = 148.3
    a = math.degrees(math.atan2(bow(162) - bow(134), 28))
    p.append(geo.move(mark(m, arts, "BTN", 3.2, (0, 0, 0)), (x, bow(x) - 0.72, 31.4), (0, 0, a)))
    return p


def adjusters(m, arts):
    """What the door hides: a bay with four turning knobs for the picture, one for the sound and the switch for a green picture."""

    def face(x, z):
        return bow(x) + lean(z)

    ring = [[Vector((x, face(x, z) + d, z)) for x, z in bay_rim()] for d in (0, 1.4)]
    p = [geo.loft("rim", ring, m["mgroove"], False, False)]
    p.append(pocket("bay", *BAY, lambda x, z: face(x, z) + 1.4, lambda _x: BACK, m["mcase"], 12))
    for x, text in KNOBS.items():
        p.append(geo.cylinder("collar", 6.4, BACK - 0.5, BACK + 1, "y", m["mgroove"], (x, 14.4), 24))
        body = [(5.2 * math.cos(math.pi * i / 18) * (1 - 0.06 * (i % 2)), 5.2 * math.sin(math.pi * i / 18) * (1 - 0.06 * (i % 2))) for i in range(36)]
        p.append(geo.prism("turn", [(x + a, 14.4 + b) for a, b in body], "y", BACK - 6.5, BACK, m["button"], 0.4, 1))
        p.append(mark(m, arts, "a" + text, 1.7, (x, BACK - 0.07, 23.4)))
    x = GREEN
    p.append(geo.box("slot", (5, 0.6, 9.6), (x, BACK - 0.1, 9.6), m["void"], 0))
    p.append(geo.box("slide", (4.2, 4, 4.4), (x, BACK - 1.8, 14.2), m["black"], 0.4, 1))
    p.append(mark(m, arts, "aGREEN", 1.7, (x, BACK - 0.07, 23.4)))
    return p


def bay_rim(n=12):
    x0, x1, z0, z1 = BAY
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    return [(x, z0) for x in xs] + [(x, z1) for x in reversed(xs)]


def controls(parts, at):
    """The lamp and the door of a placed monitor whose group is called "monitor"."""
    y, z = lean(7.6), 7.6
    return {
        "lamp_monitor": {"of": "monitor", "parts": named(parts, "lamp"), "at": (at[0] + 155.8, at[1] + bow(155.8), at[2] + 40.4), "on": "#ff3a24"},
        "door_monitor": {"of": "monitor", "parts": named(parts, "door"), "at": (at[0], at[1] + y, at[2] + z),
                         "name": "Door over the picture controls", "open": {"axis": (1, 0, 0), "deg": 56, "time": 0.5}},
    }  # fmt: skip


# --- body --------------------------------------------------------------------

Y1, Y2, Y3 = 40.6, 188.0, 294.0
MAIN = [(Y1, 357, 7.5, 343), (Y2, 344, 19, 313)]
MID = [(Y2 - 3, 335, 19.5, 303), (Y3, 262, 26, 231)]
HUMP = [(Y3 - 4, 191, 80, 228), (REAR, 154, 90, 214)]


def at(st, y, k):
    (ya, *a), (yb, *b) = st
    t = (y - ya) / (yb - ya)
    return a[k] + (b[k] - a[k]) * t


def rows(ob, mat, st, xs, y0, y1, holes, parts, m, wide=2.6):
    """Grooves running back along a falling roof, black openings in their floors."""
    a = math.atan2(at(st, y1, 2) - at(st, y0, 2), y1 - y0)
    ln = (y1 - y0) / math.cos(a)
    tools = []
    for x in xs:
        t = geo.box("g", (wide, ln, 6), (0, 0, -1.8), None, 0)
        tools.append(geo.move(t, (x, (y0 + y1) / 2, at(st, (y0 + y1) / 2, 2)), (math.degrees(a), 0, 0)))
    geo.cut(ob, tools, mat)
    n = Vector((0, -math.sin(a), math.cos(a)))
    for x in xs:
        for y in holes:
            c = Vector((x, y, at(st, y, 2))) - n * 1.74
            parts.append(geo.decal("vent", wide - 0.1, 5.4, c, (1, 0, 0), (0, math.cos(a), math.sin(a)), m["void"], (0, 0, 0, 0)))


def hole(m, s, z, a, b):
    """One opening of the grille on flank s, from a to b behind the middle of the round field, which cuts its outer end."""
    pts = []
    for q in (z - 1.4, z + 1.4):
        end = math.sqrt(max(0, 34.4**2 - (q - 74.65) ** 2))
        lo, hi = max(a, -end), min(b, end)
        if lo > hi:  # the circle passes inside this edge: a triangle
            lo = hi = b if a < 0 else a
        pts.append([lo, hi])
    (c, d), (e, f) = pts
    if d - c < 0.1 and f - e < 0.1:
        return None
    ring = [(c, z - 1.4), (d, z - 1.4)] + ([(f, z + 1.4)] if f - e < 0.1 else [(f, z + 1.4), (e, z + 1.4)])
    if d - c < 0.1:
        ring = [(c, z - 1.4), (f, z + 1.4), (e, z + 1.4)]
    at3 = [(s * (at(MAIN, 138.5 + y, 0) / 2 - 2.14), 138.5 + y, h) for y, h in ring]
    return geo.face("grille", at3, (s, 0, 0), m["void"])


def sides(m):
    p = []
    ob = shell("main", MAIN, m["mcase"], 3.0)
    gap = [slab(354, 9, 341, 6, y) for y in (36, Y1 + 3)]
    p.append(geo.loft("seam", gap, m["void"], False, False))
    zs = [44.4 + i * 6.05 for i in range(11)]
    for s in (-1, 1):
        lean = math.degrees(math.atan2(6.5, Y2 - Y1))
        tools = []
        for z in zs:
            t = geo.box("g", (4.4, 135, 3.1), (0, 0, -1.55), None, 0)
            tools.append(geo.move(t, (s * at(MAIN, 111.5, 0) / 2, 111.5, z), (0, 0, s * lean)))
        geo.cut(ob, tools, m["mcase"])
        for z in zs:  # round loudspeaker field
            p += [hole(m, s, z, a, b) for a, b in ((-34.4, -27.8), (-24.7, -14.65), (-11.55, -1.55), (1.55, 11.55), (14.65, 24.7), (27.8, 34.4))]
    p = [o for o in p if o]
    geo.shade(ob, math.radians(26))
    p.append(ob)
    for r, d, mat in ((4.6, 0.7, "black"), (3.0, 0.9, "steel"), (1.7, 1.0, "void")):  # headphone socket
        p.append(geo.cylinder("phones", r, -W / 2 - d, -W / 2 + 6, "x", m[mat], (Y1, 34), 18))
    return p


def back(m, arts):
    p = []
    mid = shell("mid", MID, m["mcase"], 3.0)
    for s in (-1, 1):  # carrying notches
        t = [Vector(q) for q in ((s * 109, Y2 - 6, 310), (s * 128, Y2 - 6, 310), (s * 128, 231, 310), (s * 109, 231, 310))]
        u = [Vector(q) for q in ((s * 109, Y2 - 6, 281), (s * 128, Y2 - 6, 281), (s * 128, 231, at(MID, 231, 2) - 1), (s * 109, 231, at(MID, 231, 2) - 1))]
        geo.cut(mid, [geo.loft("n", [t, u], None)], m["mcase"])
    geo.cut(mid, [recess()], m["mcase"])
    xs = [c + (i - 3.5) * 6.2 for c in (-90.5, -30.2, 30.2, 90.5) for i in range(8)]
    rows(mid, m["mcase"], MID, xs, 231, 291, [236 + i * 9.6 for i in range(6)], p, m)
    geo.shade(mid, math.radians(26))
    p.append(mid)
    hump = shell("hump", HUMP, m["mcase"], 3.0)
    xs = [c + (i - 4.5) * 5.9 for c in (-35, 35) for i in range(10)]
    rows(hump, m["mcase"], HUMP, xs, 299, 352, [303 + i * 7.6 for i in range(5)], p, m, 2.8)
    # the slots fold over the upper edge and run a short way down the rear face
    geo.cut(hump, [geo.box("s", (2.8, 8, 12), (x, REAR + 1.6, 207.8), None, 0) for x in xs], m["mcase"])
    # and in the same way from the rear face round the lower edge, along the underside
    y0, y1 = REAR - 38, REAR - 2.4
    za, zb, zc = (at(HUMP, y, 1) for y in (y0, y1, REAR + 4))
    prof = [(y0, za - 6), (y0, za + 2.4), (y1, zb + 2.4), (y1, 97.5), (REAR + 4, 97.5), (REAR + 4, zc - 6)]
    geo.cut(hump, [geo.prism("s", prof, "x", x - 1.5, x + 1.5, None) for x in xs], m["mcase"])
    d = Vector((0, y1 - y0, zb - za)).normalized()
    for x in xs:
        p.append(geo.decal("low", 2.8, 30, (x, y0 + 17.5, at(HUMP, y0 + 17.5, 1) + 2.34), (1, 0, 0), -d, m["void"], (0, 0, 0, 0)))
    geo.cut(hump, [geo.prism("t", geo.rrect(134, 36, 4, 3, 0, 182), "y", REAR - 1.2, REAR + 4, None)], m["mcase"])
    geo.shade(hump, math.radians(26))
    p.append(hump)
    left = (-1, 0, 0)
    p.append(mark(m, arts, "notice", 33, (0, REAR - 1.14, 182), left))
    p.append(plate(m, arts, "type", 73, 57, (0, REAR + 0.08, 132.5), left))
    ring = [geo.xz(geo.rrect(73 + d, 57 + d, 0.6, 1, 0, 132.5), REAR + y) for d, y in ((0.1, 0), (0.1, 0.35), (1.1, 0.35), (1.7, 0))]
    p.append(geo.loft("lip", ring, m["mcase"], False, False))
    return p


# --- connector panel -----------------------------------------------------------

PY = Y3 - 9.0  # the panel stands back under the rear edge
IEC, JACKS, RGB = (88.0, 45.0), ((54.0, 49.6, "red"), (41.0, 49.6, "white"), (54.0, 37.4, "yellow"), (41.0, 37.4, "green")), (1.0, 23.5)


def arch(o):
    """Outline of the panel's recess, o outside it: open below, rounded above."""
    r, pts = 8.0 + o, []
    for sx, a0 in ((1, 0), (-1, 90)):
        pts += [(sx * 111 + r * math.cos(math.radians(a0 + 22.5 * i)), 56 + r * math.sin(math.radians(a0 + 22.5 * i))) for i in range(5)]
    return [(119 + o, 25.0), *pts, (-119 - o, 25.0)]


def recess():
    return geo.prism("r", [(-119, 12), (119, 12), *arch(0)[1:-1]], "y", PY - 20, PY + 40, None)


def panel(m, arts):
    p = []
    wall = geo.box("panel", (238, 3, 58), (0, PY - 1.5, 9), m["mcase"], 0)
    for w, h, cx, cz, r in ((25, 33, *IEC, 3), (25.5, 25.2, 47.5, 43.5, 4), (34, 14.6, *RGB, 2.2), (13.6, 7.2, 37, 23, 0.4)):
        geo.cut(wall, [geo.prism("h", geo.rrect(w, h, r, 3, cx, cz), "y", PY - 8, PY + 5, None)], m["mcase"])
    geo.cut(wall, [geo.cylinder("h", 2.6, PY - 8, PY + 5, "y", None, (-38, 23), 14)], m["void"])
    line = [geo.xz(geo.rrect(56 + d, 23.5 + d, 1.2, 2, -85.5, 23.5), PY + y) for d, y in ((0.8, 1), (0.8, -0.5), (-0.4, -0.5), (-0.4, 1))]
    geo.cut(wall, [geo.loft("l", line, None, closed=True)], m["mgroove"])
    p.append(wall)
    p.append(geo.prism("border", arch(1.5) + arch(0)[::-1], "y", Y3 - 1, Y3 + 0.9, m["mcase"]))
    p.append(geo.box("behind", (232, 1, 50), (0, PY - 9, 12), m["void"], 0))
    p.append(geo.decal("trimmer", 5.6, 5.6, (-38, PY - 1.8, 23), (-1, 0, 0), (0, 0, 1), m["void"], (0, 0, 0, 0)))
    p.append(geo.box("jackplate", (27, 1, 27), (47.5, PY - 2.4, 30), m["mgroove"], 0))
    p += iec_inlet(m)
    for x, z, c in JACKS:
        used = c in ("red", "white")  # the sound plugs are in
        p += ports.move(ports.phono_base(m, c) if used else rca(m, 0, 0, 0, 1, c, 5.2), (x, PY - 1.9, z))
    p += ports.move([geo.box("back", (35, 1, 15.6), (0, -1.2, -7.8), m["steel"], 0), *ports.socket(m, 9, True)], (RGB[0], PY - 1.6, RGB[1]))
    p.append(geo.box("swback", (15, 1, 9), (37, PY - 2.2, 18.5), m["black"], 0))
    p.append(geo.box("knob", (5.2, 5, 5.6), (34.4, PY - 0.3, 20.2), m["black"], 0.5, 1))
    for x in (26, -18):
        p.append(geo.cylinder("well", 3.9, PY - 0.2, PY + 0.25, "y", m["mgroove"], (x, 53), 16))
        p.append(geo.cylinder("screw", 3.0, PY, PY + 1.3, "y", m["steel"], (x, 53), 14))
        for w, h in ((3.6, 0.8), (0.8, 3.6)):
            p.append(geo.box("cross", (w, 0.1, h), (x, PY + 1.3, 53 - h / 2), m["void"], 0))
    left, y = (-1, 0, 0), PY + 0.07

    def put(s, x, z, h=3.5):
        p.append(mark(m, arts, "m" + s, h, (x, y, z), left))

    put("RIGHT", 67.5, 49.6)
    put("LEFT", 28.5, 46.2)
    put("VIDEO", 67.5, 37.4)
    put("CHROMA", 26, 37.4)
    put("RGB MODE", 37, 30.0, 3.2)
    put("DIGITAL", 44, 15.6, 3.0)
    put("ANALOG", 30.4, 15.6, 3.0)
    put("RGB INPUT", 1, 34.4)
    put("V-HEIGHT", -38, 30.4)
    return p


def iec_inlet(m):
    x, z = IEC
    y = PY
    ring = [geo.xz(geo.rrect(a, b, r, 3, x, z), yy) for a, b, r, yy in ((24.6, 32.6, 3, y - 2), (24.6, 32.6, 3, y + 0.8), (17.6, 25.4, 2.4, y + 0.8), (17.6, 25.4, 2.4, y - 14))]
    p = [geo.loft("iec", ring, m["black"], False, False), geo.box("iecb", (18, 1, 26), (x, y - 14.5, z - 13), m["void"], 0)]
    for dx, dz in ((0, 7), (3.6, 0), (0, -7)):
        p.append(geo.box("blade", (4.2, 11, 2.0), (x + dx - 1.8, y - 8.5, z + dz - 1), m["steel"], 0))
    return p


def feet(m):
    p = []
    prof = [(44, 9), (44, 15), (268, 26.5), (283, 26), (277, 5.6), (60, 5.6)]
    p.append(geo.prism("base", prof, "x", -119, 119, m["mcase"], 1.0, 1))
    for s in (-1, 1):
        p.append(geo.cylinder("foot", 10.5, 0, 9, "z", m["mcase"], (s * 138, 50), 16, 1.2))
        p.append(geo.box("tilt", (14, 15, 9.5), (s * 118, 204, 0), m["mcase"], 1.0, 1))
        p.append(geo.box("tiltgap", (8, 18, 6), (s * 115.6, 204, 5.7), m["mgroove"], 0))
    return p


# --- plain version ----------------------------------------------------------------


def far(m):
    k = m["mcase"]

    def ring(w, h, y, cz):
        return [Vector((x, y + bow(x), z)) for x, z in geo.rrect_n(w, h, 2, 1, 8, 0, cz)]

    cz, h = (Z0 + Z1) / 2, Z1 - Z0
    f = [lip(276, 207, 6, -1.0, 1, 8), ring(295, 223, 1.5, 191.5), ring(W, h, 0, cz)]
    f.append([Vector((q.x, 40, q.z)) for q in ring(W, h, 0, cz)])
    o = geo.loft("f", f, k, False, False)
    out = [o]
    for st in (MAIN, MID, HUMP):
        out.append(geo.loft("f", [slab(w, a, b, 5, y, 1) for y, w, a, b in st], k))
    out.append(geo.prism("f", [(44, 5), (44, 15), (283, 26), (277, 5)], "x", -119, 119, k))
    return out


__all__ = ["IEC", "JACKS", "PY", "RASTER", "RGB", "far", "monitor", "paint", "pl"]
