"""Commodore 1080, the 13 inch colour monitor sold with the Amiga 1000 (1985).
`monitor(m, arts)` gives (parts, glass) round its own origin: x = 0 the middle, y = 0 the front, z = 0
what it stands on. `far(mat)` is the plain version. Sources: a1000.sources.md. The case is in three steps: a front
ring bowed forward in the middle, a square body, a narrower rear part with a sloping top, and a hump on that.
"""

import math

import geo
from commodore import bowed, phillips, plate
from commodore_live import named
from machines import a1000_rear as rear
from parts import mark

try:
    import bmesh
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D = 360.0, 342.0, 376.0
LOW, EDGE = 7.0, 34.0  # underside of the case; where the front starts to slope back
RING, STEP, BACK, PANEL = 28.0, 178.0, 300.0, 288.0  # joint behind the front, end of the square body, rear face, connector panel
BOW = 12.0  # the middle of the front stands this much before its sides
CZ = 196.5  # middle of the picture
RASTER = (264.0, 198.0)
TUBE = (CZ, 12.0, 570.0)  # centre, middle of the glass, radius of a 13 in tube
RIGHT, UP = (-1, 0, 0), (0, 0, 1)


def X(u):
    """Rear panel: u from its left edge as seen from behind."""
    return 150.0 - u


def Z(v):
    return 91.0 - v


def slab(w, z0, z1, r, y, seg=4):
    return geo.xz(geo.rrect(w, z1 - z0, r, seg, 0, (z0 + z1) / 2), y)


def monitor(m, arts):
    glass, edge = geo.crt_face(286, 217, TUBE[2], TUBE[1], CZ, RASTER, m["screen"], m["tube"])
    return [edge, *front(m, arts), *body(m), *hump(m, arts), *panel(m, arts), *feet(m)], glass


# --- front ------------------------------------------------------------------


def front(m, arts):
    c = m["case"]
    bz = 196.0
    lp = [slab(350.5, bz - 141, bz + 141, 4, y) for y in (6, 0.5)] + [slab(351.5, bz - 141.5, bz + 141.5, 4.4, 0)]
    lp += [slab(W - 2 * q, EDGE + q, H - q, 7 - q * 0.6, y) for q, y in geo.edge_arc(3.2, 3)]
    lp += [slab(W, LOW, H, 7, 21), slab(W, LOW, H, 7, RING - 0.4), slab(W - 1, LOW + 0.5, H - 0.5, 6.5, RING), slab(W - 12, LOW + 6, H - 6, 4, RING)]
    ring = geo.loft("ring", lp, c, False, False)
    geo.cut(ring, [geo.box("s", (29, 6, 7), (-147.5, 0, 32.5), None, 0)], c)  # finger notch over the door
    geo.cut(ring, [bay()], c)
    geo.cut(ring, [geo.box("s", (14.4, 4, 2.4), (153, 0, 46.3), None, 0)], m["dark"])
    lamp = geo.box("lamp", (14, 1.4, 2.0), (153, 0.6, 46.5), m["lamp"], 0)

    b = [(272, 204, 14, 22, 2.0), (274, 205.5, 13, 18, 1.8), (283, 210.5, 9, 2.0, 0.6), (285, 212.5, 9, 0.9, 0.5), (345, 277, 4, 0.8, 0), (348, 280, 4, 1.8, 0), (348, 280, 4, 6, 0)]
    cz = [CZ, CZ, CZ + 1, CZ + 1, bz, bz, bz]
    lip = [(p[0], geo.tube_y(p[0], p[2], *TUBE) + 1.0, p[2]) for p in bowed(*b[0][:4], CZ, 2.0, 8, 4)]  # the mask runs back to the glass
    near = [(p[0], min(p[1] - 1.5, 18.0), p[2]) for p in lip]
    bez = geo.loft("bezel", [[Vector(p) for p in lip], [Vector(p) for p in near], *(bowed(w, h, r, y, z, bow, 8, 4) for (w, h, r, y, bow), z in zip(b[2:], cz[2:], strict=True))], m["bezel"], False, False)
    geo.shade(bez, math.radians(28))
    gap = geo.loft("gap", [slab(351, bz - 141.3, bz + 141.3, 4, 5.5), slab(340, bz - 136, bz + 136, 4, 5.5)], m["joint"], False, False)
    out = [ring, lamp, bez, gap]
    out.append(plate(m, arts, "monbadge", 63, 13, (68.5 - 180, 0.62, H - 274.5)))
    out += [*door(m), *adjusters(m), power(m), mark(m, arts, "mPOWER", 3.2, (145, -0.98, 38.6))]
    for ob in out:
        bend(ob)
    return out


def bend(ob):
    """Bow a flat-built part of the front: its sides move back, its joint with the body stays."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for i in range(-5, 6):
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(i * 30.0, 0, 0), plane_no=(1, 0, 0), dist=0.01)
    for v in bm.verts:
        v.co.y += BOW * (v.co.x / (W / 2)) ** 2 * max(0.0, min(1.0, 1 - v.co.y / RING))
    bm.to_mesh(ob.data)
    bm.free()


def slope(x, z, out=0.0):
    """Point on the sloping lower front, `out` mm in front of it."""
    k = 17.8 / (EDGE - LOW)  # from the end of the rounded edge down to the underside
    n = math.hypot(1, k)
    return Vector((x, 3.2 + (EDGE - z) * k - out / n, z - out * k / n))


DOOR = (-162.0, 70.0, 9.0, 32.3)  # x and z of the flap over the picture controls
HINGE = (20.4, 9.6)  # y, z
DIALS = [-107.7 + 21.13 * i for i in range(7)]  # H position, V hold, colour, tint, brightness, contrast, volume


def bay(more=0.0):
    a, b, z0, z1 = DOOR
    return geo.box("s", (b - a + 1.4 + more, 48.6, z1 - z0 + 1.2), ((a + b) / 2, 4.3, z0 - 0.5), None, 0)


def door(m):
    """Flap over the picture controls, shut; two arms and a catch stand on its inner side."""
    def quad(x0, x1, z0, z1, q):
        return [slope(x0, z0, q), slope(x1, z0, q), slope(x1, z1, q), slope(x0, z1, q)]

    a, b, z0, z1 = DOOR
    c = m["case"]
    p = [geo.loft("doorgap", [quad(a - 0.72, b + 0.72, z0 - 0.45, z1 + 0.65, -0.3), quad(a + 0.4, b - 0.4, z0 + 0.4, z1 - 0.4, -2.0)], m["joint"], False, False)]
    p.append(geo.loft("door", [quad(a + 0.3, b - 0.3, z0 + 0.3, z1 - 0.3, -1.6), quad(a, b, z0, z1, -1.3), quad(a, b, z0, z1, 0.35), quad(a + 0.4, b - 0.4, z0 + 0.4, z1 - 0.4, 0.6)], c))
    for x in (a + 5, b - 5):
        s = [slope(0, 11.5, -1.4), slope(0, 11.5, -6), slope(0, 19, -6), slope(0, 25, -1.4)]
        p.append(geo.prism("doorarm", [(q.y, q.z) for q in s], "x", x - 0.8, x + 0.8, c))
    s = [slope(0, 28, -1.4), slope(0, 28, -4.6), slope(0, 31.2, -4.6), slope(0, 31.2, -1.4)]
    p.append(geo.prism("doorarm", [(q.y, q.z) for q in s], "x", -147.6, -143.6, c))
    return p


def adjusters(m):
    """What the door hides: seven toothed dials half sunk behind a panel, and the switch between the RGB and the video input."""
    c, y, top = m["case"], 15.0, 32.7
    a, b = DOOR[0] - 0.4, 58.7
    p = [geo.box("panel", (b - a, 9.0, top - 20.4), ((a + b) / 2, y + 4.5, 20.4), c, 0.4, 1)]
    p.append(geo.box("raised", (25.6, 0.5, top - 21.0), (45.8, y - 0.1, 21.0), c, 0))
    cz, r = 37.4, 9.4
    for x in DIALS:
        def arc(q, teeth=0.0, x=x):
            h = math.acos((cz - top) / q)
            n = 44
            return [(x + (q - teeth * (i % 2)) * math.sin(h * (2 * i / n - 1)), cz - (q - teeth * (i % 2)) * math.cos(h * (2 * i / n - 1))) for i in range(n + 1)]
        p.append(geo.prism("dialhole", arc(r + 0.9), "y", y - 0.06, y + 1, m["dark"]))
        p.append(geo.prism("dial", arc(r, 0.45), "y", y - 1.6, y + 0.5, c))
    p += [geo.box("vmhole", (11.8, 0.3, 6.2), (46.4, y - 0.42, 24.2), m["dark"], 0), geo.box("vmswitch", (3.6, 2.2, 4.2), (49.6, y - 1.2, 25.2), m["white"], 0.3, 1)]
    return p


def controls(parts, at):
    """The lamp and the door of a placed monitor whose group is called "monitor"."""
    x = 153.0
    return {
        "lamp_monitor": {"of": "monitor", "parts": named(parts, "lamp"), "at": (at[0] + x, at[1] + BOW * (2 * x / W) ** 2, at[2] + 47.5), "on": "#ff3b30"},
        "door_monitor": {"of": "monitor", "parts": named(parts, "door", "doorarm"), "at": (at[0], at[1] + HINGE[0], at[2] + HINGE[1]),
                         "name": "Door over the picture controls", "open": {"axis": (1, 0, 0), "deg": 56, "time": 0.5}},
    }  # fmt: skip


def power(m):
    """Power button, bent over the edge between the front and its slope."""
    p, q = slope(0, 27.2, 0.9), slope(0, 27.2, -4)
    ob = geo.prism("power", [(-0.9, 42), (-0.9, EDGE + 2.8), (0.1, EDGE + 0.6), (p.y, p.z), (q.y, q.z), (5, EDGE), (5, 42)], "x", 130.3, 159.7, m["case"], 0.6, 1)
    p, q = slope(0, 26.6, 0.15), slope(0, 26.6, -3)
    rim = geo.prism("powergap", [(-0.12, 42.6), (-0.12, EDGE + 3.2), (0.8, EDGE + 0.8), (3.0, EDGE - 0.1), (p.y, p.z), (q.y, q.z), (4, EDGE), (4, 42.6)], "x", 129.6, 160.4, m["joint"])
    return geo.join([ob, rim], "power")


# --- body -------------------------------------------------------------------
BW = 356.0
RIBS = [29.5 + 6.1 * i for i in range(11)]


def top(y):
    """Height of the sloping top of the rear part."""
    return 336.0 - 57.0 * (y - STEP) / (BACK - STEP)


def crest(y):
    """Height of the top of the hump."""
    return 278.0 - 24.0 * (y - BACK) / (D - BACK)


def body(m):
    c = m["case"]
    st = [slab(BW - 6, LOW + 5, H - 6, 6, RING + 1), slab(BW, LOW + 1, H - 1.6, 7, RING + 1), slab(BW, LOW + 1, H - 2.0, 7, STEP - 2.0)]
    st += [slab(BW - 1.2, LOW + 1.6, H - 2.6, 7, STEP - 0.6), slab(BW - 3, LOW + 2.5, H - 3.5, 6, STEP)]
    ob = geo.loft("body", st, c, False, True)
    geo.cut(ob, [geo.box("s", (3, STEP - RING - 10, 1.1), (s * BW / 2, (STEP + RING) / 2, z), None, 0) for s in (-1, 1) for z in RIBS], m["line"])
    holes = []
    for z in RIBS:  # the loudspeaker is behind the left side
        half = math.sqrt(max(0, 37.5**2 - (z + 0.5 - 60.5) ** 2))
        for j in range(-3, 4):
            a, b = max(j * 14 - 5.2, -half), min(j * 14 + 5.2, half)
            if b - a > 1.5:
                holes.append(geo.box("s", (7, b - a, 3.0), (-BW / 2, 130 + (a + b) / 2, z - 1.0), None, 0))
    geo.cut(ob, holes, m["void"])
    x = -BW / 2
    jack = [geo.cylinder("jackring", 4.6, x - 0.7, x + 3, "x", m["case"], (RING + 0.6, 27), 18, 0.5), geo.cylinder("jackhole", 2.2, x - 0.8, x + 2, "x", m["void"], (RING + 0.6, 27), 12)]
    dust = geo.loft("dust", [slab(BW - 3, LOW + 3, H - 4, 5, RING + y) for y in (-1, 2)], m["joint"], False, False)
    geo.cut(dust, [bay(1.0)], None, False)  # it would lie on the floor behind the control door
    return [ob, *jack, dust]


def slats(m, y0, y1, half, z, n):
    """Cross bars 1.6 mm under the surface of a row of slots: they cut each slot in short cells."""
    out = []
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        bar = geo.box("slat", (2 * half, 3.0, 2.4), (0, y, z(y) - 4.0), m["case"], 0)
        out.append(geo.move(bar, (0, 0, 0), (math.degrees(math.atan(z(y + 1) - z(y))), 0, 0), (0, y, z(y))))
    return out


def hump(m, arts):
    """The rear part with the sloping top and the hump round the neck of the tube."""
    c = m["case"]

    def part(w, z0, z1, y, r=8):
        return slab(w, z0, z1, r, y)

    ob = geo.loft("aft", [part(348, 11, 336, STEP - 1), part(314, 18, 280, BACK - 3), part(312.4, 18.8, 278.8, BACK - 0.9), part(308, 21, 276.5, BACK, 7)], c)

    def mouth(w, z1, y):  # recess of the connector panel: round upper corners, a soft lip
        return geo.xz(geo.rrect(w, z1 + 23, (1, 11, 11, 1), 5, 0, (z1 - 23) / 2), y)

    geo.cut(ob, [geo.loft("s", [mouth(296, 97, 266), mouth(296, 97, BACK - 4), mouth(296.8, 97.4, BACK - 2.2), mouth(298.6, 98.3, BACK - 0.8), mouth(301.4, 99.7, BACK + 0.2), mouth(302, 100, BACK + 3)], None)], c)
    f = top(210)
    geo.cut(ob, [geo.prism("s", [(STEP + 3, f), (210, f), (210, f + 40), (STEP + 3, f + 40)], "x", s * 129 - 10, s * 129 + 10, None) for s in (-1, 1)], c)
    a, b = 223.0, 291.0
    cuts = []
    for g in (-107, -36, 36, 107):
        for i in range(10):
            x = g + (i - 4.5) * 5.7
            cuts.append(geo.prism("s", [(a, top(a) - 10), (b, top(b) - 10), (b, top(b) + 6), (a, top(a) + 6)], "x", x - 1.2, x + 1.2, None))
    geo.cut(ob, cuts, m["void"])
    out = [ob, *slats(m, a, b, 137, top, 9)]

    ob = geo.loft("hump", [part(226, 106, 279, BACK - 2), part(199, 118, crest(D - 3), D - 3), part(197.4, 118.8, crest(D) - 0.2, D - 0.9), part(193, 121, crest(D) - 2.5, D, 7)], c)
    xs = [s * (11.5 + i * 8.2) for s in (-1, 1) for i in range(10)]
    e = D - 9.0
    up = [(308, crest(308) - 10), (e, crest(e) - 10), (e, 241), (D + 5, 241), (D + 5, 275), (308, 292)]
    down = [(318, 104), (318, 118), (e, 126), (e, 133), (D + 5, 133), (D + 5, 104)]
    for p in (up, down):
        geo.cut(ob, [geo.prism("s", p, "x", x - 1.45, x + 1.45, None) for x in xs], m["void"])
    out += [ob, *slats(m, 308, e, 87, crest, 7)]
    out.append(mark(m, arts, "warn", 36, (0, D + 0.06, 215), RIGHT, UP))
    out.append(plate(m, arts, "hazard", 88, 60, (0, D + 0.1, 166), RIGHT, UP))
    return out


# --- rear panel -------------------------------------------------------------


def panel(m, arts):
    c, y = m["case"], PANEL
    box = geo.loft("rear", [slab(303, 9, 101, 1, y) for y in (262, PANEL)], c)
    geo.cut(box, [geo.prism("s", geo.rrect(17.5, 53, 8.6, 6, X(68), Z(34.5)), "y", y - 5, y + 5, None)], m["dark"])
    geo.cut(box, [geo.box("s", (43, 10, 22), (X(149.5), y, Z(60)), None, 0)], m["dark"])
    geo.cut(box, [geo.box("s", (17.6, 14, 9), (X(104), y, Z(52)), None, 0), geo.prism("s", geo.rrect(7, 9.6, 3.4, 5, X(200), Z(55)), "y", y - 14, y + 2, None)], m["void"])
    geo.cut(box, [geo.box("s", (26, 40, 35), (X(29.5), y, Z(30) - 17.5), None, 0)], m["void"])
    out = [box, geo.box("tuner", (4, 3, 6), (X(200) + 1, y - 10, Z(58)), m["white"], 0.5, 1)]
    out += rear.phono(m, X(68), y - 3.4, Z(16), "white") + rear.phono(m, X(68), y - 3.4, Z(34.2), "yellow") + rear.phono(m, X(68), y - 3.4, Z(52.6), "red")
    out.append(geo.box("rgbplate", (43.4, 1.2, 22.4), (X(149.5), y - 3.4, Z(60) - 0.2), m["black"], 0))
    out += rear.put(rear.dsub(m, 9, True, False), (X(149.5), y - 3.6, Z(49)))
    for s in (-1, 1):
        out += [geo.cylinder("nut", 2.75, y - 3, y + 1.4, "y", m["steel"], (X(149.5) + s * 12.5, Z(49)), 6, 0.3), rear.flats(m["void"], [rear.disc(X(149.5) + s * 12.5, Z(49), 1.35)], y + 1.45)]
    line = [geo.xz(geo.rrect(292 - 2 * q, 77 - 2 * q, 5 - q, 3, 0, 53), y + d) for q, d in ((0, -0.2), (0.25, 0.5), (1.0, 0.5), (1.25, -0.2))]
    out.append(geo.loft("frame", line, c, False, False))  # raised line round the panel
    out += [geo.box("tab", (7, 6, 6.6), (X(109.4), y - 3.4, Z(50.8)), m["black"], 0.4, 1), geo.box("cup", (17, 1, 8.4), (X(104), y - 5, Z(51.7)), m["socket"], 0)]
    # mains inlet standing on end
    f = geo.box("flange", (38, 5, 29), (0, 1.0, -14.5), m["black"], 2.4, 2)
    f.data.transform(geo.Matrix.Translation((0, 0, 0)))
    group = rear.case.inlet(m, f, 0, 3.5, 0)
    for o in group:
        geo.move(o, (0, 0, 0), (0, 90, 0))
    out += rear.put(group, (X(29.5), y - 1, Z(30)))
    for u, v in ((11, 9), (147, 9)):
        out += phillips(m, X(u), Z(v), y + 0.8, 3.6)
    rect = arts["mode"][0]
    out.append(geo.decal("d_mode", 36, 24, (X(104.5), y + 0.06, Z(28.5)), RIGHT, UP, m["decal"], rect))
    for n, u, v in (("AUDIO", 51, 15), ("VIDEO", 51.5, 34), ("CHROMA", 50, 52.5), ("RGB INPUT", 149.5, 34), ("V-HEIGHT", 201.5, 35)):
        k = 0.72 if n in ("AUDIO", "VIDEO", "CHROMA") else 0.92
        out.append(mark(m, arts, "m" + n, 5.0 * k, (X(u), y + 0.06, Z(v)), RIGHT, UP))
    out.append(plate(m, arts, "monlab", 70, 34, (X(259), y + 0.1, Z(55)), RIGHT, UP))
    return out


def feet(m):
    """The tray below the case, on four feet."""
    out = [geo.loft("tray", [slab(w, 2.4, 20, 1, y) for w, y in ((318, 46), (318, STEP), (304, PANEL - 1.5))], m["case"])]
    for s in (-1, 1):
        for y in (62, 280):
            out.append(geo.box("foot", (24, 16, 3), (s * 132, y, 0), m["rubber"], 0.6, 1))
    return out


def far(mat):
    def bent(w, z0, z1, y, back):
        p = [(-w / 2, z0), (0, z0), (w / 2, z0), (w / 2, z1), (0, z1), (-w / 2, z1)]
        return [Vector((x, y + (back if x else 0), z)) for x, z in p]

    ring = geo.loft("f", [bent(269, CZ - 101, CZ + 101, 22.2, 15.4), bent(286, CZ - 106, CZ + 106, 1, 8), bent(W - 3, EDGE, H - 1, 0, BOW), bent(W, EDGE - 3, H, 3, BOW), bent(W, LOW, H, 21, 4), bent(W, LOW, H, RING, 0), bent(BW, LOW + 1, H - 2, RING + 1, 0), bent(BW, LOW + 1, H - 2, STEP, 0)], mat, False, True)
    return [ring, geo.loft("f", [slab(348, 11, 336, 6, STEP - 1, 1), slab(312, 12, 279, 6, BACK, 1)], mat),
            geo.loft("f", [slab(226, 106, 278, 6, BACK - 2, 1), slab(196, 119, 253, 6, D, 1)], mat), geo.box("f", (304, 240, 14), (0, 170, 0.4), mat, 0)]
