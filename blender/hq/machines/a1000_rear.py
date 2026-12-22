"""Rear panel, side ports and expansion door of the Amiga 1000, and the D plugs of its cables.
`u` runs from the left edge as seen from behind, `d` down from the top. Sources: a1000.sources.md."""

import math

import commodore as cbm
import geo
from machines import a1000_case as case
from machines.a1000_case import LOW, D, W, Z
from parts import mark

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

FACE = D - 2.5  # outer face of the panel
RIGHT, UP = (-1, 0, 0), (0, 0, 1)
PITCH, ROWS = 2.77, 2.84
#        shell width, jackscrew spacing, flange width, contacts in the long row
DSUB = {9: (16.9, 25.0, 30.8, 5), 23: (36.2, 44.3, 50.3, 12), 25: (39.0, 47.0, 53.0, 13)}
PORTS = {"KYBD": 16.3, "PARALLEL PORT": 53, "DISK DRIVE": 110.5, "SERIAL PORT": 167, "RIGHT": 206.5, "LEFT": 226, "RGB": 264, "TV MOD": 308.5, "VIDEO": 335}
DEPTH = 51.5


def X(u):
    return W / 2 - u


def dee(w, h, r=2.2, n=3):
    """D outline, wide side up."""
    lean = h * math.tan(math.radians(10))
    return [(x * (1 - 2 * lean / w * (0.5 - z / h)), z) for x, z in geo.rrect(w, h, r, n)]


def flats(mat, shapes, y):
    """Many small flat figures in the plane y, looking along +y, as one object."""
    v, f = [], []
    for pts in shapes:
        f.append(list(range(len(v), len(v) + len(pts))))
        v.extend((a, y, b) for a, b in pts)
    me = bpy.data.meshes.new("flats")
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    for p in me.polygons:
        if p.normal.y < 0:
            p.flip()
    ob = bpy.data.objects.new("flats", me)
    bpy.context.collection.objects.link(ob)
    return ob


def disc(x, z, r, n=8):
    return [(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)]


def dsub(m, pins, male, nuts=True):
    """Panel D-sub round its own origin, flange face at y = 0, looking along +y.
    Seen from outside the long row is up; for sockets and pins alike it is `pins // 2 + 1` long."""
    w, screws, flange, n = DSUB[pins]
    w -= 0 if male else 0.6
    h = 8.4 if male else 7.9
    p = [geo.box("flange", (flange, 1.0, 12.5), (0, -0.5, -6.25), m["steel"], 0.4, 1)] if nuts else []
    ring = [(w + 0.9, h + 0.9, 0), (w + 0.9, h + 0.9, 5.4), (w + 0.4, h + 0.4, 5.9), (w - 0.4, h - 0.4, 5.9)] + ([(w - 0.4, h - 0.4, 1.0)] if male else [])
    p.append(geo.loft("shell", [geo.xz(dee(a, b), y) for a, b, y in ring], m["steel"], False, False))
    p.append(geo.loft("face", [geo.xz(dee(w - 0.5, h - 0.5), y) for y in (0.4, 1.2 if male else 5.7)], m["socket"], False, True))
    at = [((i - (k - 1) / 2) * PITCH, z) for k, z in ((n, ROWS / 2), (pins - n, -ROWS / 2)) for i in range(k)]
    if male:
        p += [geo.cylinder("pin", 0.5, 1.0, 5.2, "y", m["gold"], q, 5) for q in at]
    else:
        p.append(flats(m["void"], [disc(*q, 0.62) for q in at], 5.76))
    for s in (-1, 1) if nuts else ():
        p.append(geo.cylinder("nut", 2.75, 0, 5.0, "y", m["steel"], (s * screws / 2, 0), 6, 0.3))
        p.append(flats(m["void"], [disc(s * screws / 2, 0, 1.35)], 5.05))
    return p


def put(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


# --- rear panel -------------------------------------------------------------
GRILLE = [345.3 + 4.52 * i for i in range(22)]
KEYJACK = (PORTS["KYBD"], 49.0)


def panel(m, arts):
    c = m["case"]
    out = [(X(5), Z(4.8)), (X(446), Z(4.8)), (X(446), Z(70.5)), (X(443.6), Z(72)), (X(441.4), Z(72)), (X(441.4), 2), (X(349.8), 2), (X(349.8), Z(68.2)), (X(5), Z(68.2))]
    ob = geo.prism("rearpanel", out, "y", FACE - 2.5, FACE, c)
    cuts = [geo.box("s", (DSUB[n][2] + 0.6, 20, 11.6), (X(PORTS[s]), FACE, Z(DEPTH) - 5.8), None, 0) for s, n in (("PARALLEL PORT", 25), ("DISK DRIVE", 23), ("SERIAL PORT", 25), ("RGB", 23))]
    cuts += [geo.cylinder("s", r, FACE - 9, FACE + 5, "y", None, (X(PORTS[s]), Z(q)), 24) for s, r, q in (("RIGHT", 5.4, 50), ("LEFT", 5.4, 50), ("VIDEO", 5.4, 50), ("TV MOD", 8.2, 47.5))]
    ku, kd = KEYJACK
    cuts.append(geo.box("s", (12, 20, 16), (X(ku), FACE, Z(kd) - 8), None, 0))
    geo.cut(ob, cuts, c)
    slits = []
    for i, u in enumerate(GRILLE):
        low = Z(65) if i < 2 or i > 19 else 4.8
        slits.append(geo.box("s", (2.4, 20, Z(7) - low), (X(u), FACE, low), None, 0))
    geo.cut(ob, slits, c)
    p = [ob]
    for d in (17.5, 35, 52, 69.5, 88):
        p.append(geo.box("bar", (99 if d < 60 else 82, 2.2, 3.4), (X(392.5), FACE - 2.6, Z(d) - 1.7), c, 0))
    fan(m, p)
    for s, n, male in (("PARALLEL PORT", 25, True), ("DISK DRIVE", 23, False), ("SERIAL PORT", 25, False), ("RGB", 23, True)):
        p += put(dsub(m, n, male), (X(PORTS[s]), FACE - 1.6, Z(DEPTH)))
        p += [geo.box("dback", (DSUB[n][2] + 0.8, 1.6, 12.0), (X(PORTS[s]), FACE - 3.4, Z(DEPTH) - 6), m["steel"], 0),
              geo.box("dbody", (DSUB[n][0] + 1.5, 7, 10.6), (X(PORTS[s]), FACE - 7.6, Z(DEPTH) - 5.3), m["black"], 0.4, 1)]
    for s, core in (("RIGHT", "red"), ("LEFT", "white"), ("VIDEO", "yellow")):
        p += phono(m, X(PORTS[s]), FACE - 1.8, Z(50), core)
        p.append(geo.box("phonobody", (13, 8, 14), (X(PORTS[s]), FACE - 7.4, Z(50) - 7), m["black"], 0.4, 1))
    p += cbm.din(m, (X(PORTS["TV MOD"]), FACE - 1.4, Z(47.5)), "y", 8)
    p.append(geo.box("dinbody", (19, 7, 19), (X(PORTS["TV MOD"]), FACE - 9.6, Z(47.5) - 9.5), m["black"], 0.4, 1))
    p += keyjack(m, X(ku), Z(kd))
    for s, u in PORTS.items():
        w = arts[s][1] * 3.7
        p.append(geo.decal("d_" + s, w, 3.7, (X(u), FACE + 0.06, Z(63.4)), RIGHT, UP, m["decal"], arts[s][0]))
        p.append(mark(m, arts, "i" + s, 12, (X(u - (1.5 if s == "PARALLEL PORT" else 0)), FACE + 0.06, Z(28.4)), RIGHT, UP))
    return p


def fan(m, p):
    """The fan behind the grille: only the pale label on its hub catches light."""
    x, z = X(388), Z(53)
    p.append(geo.box("fill_dark", (104, 0.6, 66), (X(392), FACE - 9, Z(71)), m["void"], 0))
    p.append(geo.box("fill_dark", (88, 0.6, 36), (X(395.6), FACE - 9, 3), m["void"], 0))
    p.append(geo.cylinder("fill_hub", 24, FACE - 8.8, FACE - 6.6, "y", m["black"], (x, z), 28, 0.6))
    p.append(geo.cylinder("fill_label", 17.5, FACE - 6.8, FACE - 6.2, "y", m["fanlabel"], (x, z), 28))
    for i in range(5):
        b = geo.box("fill_blade", (15, 1.2, 24), (x, FACE - 8.4, z + 16), m["socket"], 0)
        p.append(geo.move(b, (0, 0, 0), (0, i * 72 + 20, 0), (x, 0, z)))


def phono(m, x, y, z, core):
    p = [geo.cylinder("seat", 6.2, y - 1.6, y - 1.0, "y", m["steel"], (x, z), 18)]
    p.append(geo.cylinder("sleeve", 4.15, y - 1, y + 8.0, "y", m["steel"], (x, z), 20, 0.4))
    p.append(geo.cylinder("core", 3.1, y + 7, y + 8.15, "y", m[core], (x, z), 16))
    return [*p, flats(m["void"], [disc(x, z, 1.4, 10)], y + 8.2)]


def keyjack(m, x, z):
    """Four-contact modular jack, its latch down."""
    y = FACE - 1.0
    body = geo.box("jack", (12, 12, 16), (x, y - 6, z - 8), m["black"], 0)
    hole = [(-3.9, -2.6), (-3.9, 5.2), (3.9, 5.2), (3.9, -2.6), (3.0, -2.6), (3.0, -4.4), (1.7, -4.4), (1.7, -6.0), (-1.7, -6.0), (-1.7, -4.4), (-3.0, -4.4), (-3.0, -2.6)]
    geo.cut(body, [geo.prism("s", [(x + a, z + b) for a, b in hole], "y", y - 9, y + 3, None)], m["void"])
    return [body] + [geo.box("contact", (0.5, 6, 0.6), (x + (i - 1.5) * 1.3, y - 5, z + 3.6), m["gold"], 0) for i in range(4)]


# --- right-hand side --------------------------------------------------------


def side(m, arts):
    """Joystick ports 1 and 2 and the edge connector behind the expansion door."""
    p = []
    for i, y in enumerate(case.JOY):
        z = Z(52.5)
        x = W / 2 - 1.2
        rim = geo.loft("rim", [geo.yz(case.dee_y(w, h, y, z), x + q) for w, h, q in ((18.4, 10.4, -2.5), (18.0, 10.0, -0.9), (16.2, 8.2, -0.9), (16.0, 8.0, -7))], m["black"], False, True)
        p.append(rim)
        for k, dz in ((5, ROWS / 2), (4, -ROWS / 2)):
            p += [geo.cylinder("pin", 0.5, x - 7, x - 1.6, "x", m["gold"], (y + (j - (k - 1) / 2) * PITCH, z + dz), 6) for j in range(k)]
        zz = Z(41.4)
        p.append(geo.decal("d_n", 5, 6, (W / 2 - 0.28, y, zz), (0, 1, 0), (0.07, 0, 1), m["decal"], arts["12"[i]][0]))
    y, z = (129.6 + 264) / 2, Z(60)
    p.append(geo.box("edgeboard", (12, 118, 1.6), (W / 2 - 13, y, z - 0.8), m["green"], 0))
    n = 43
    v = []
    for i in range(n):
        a = y - 54.6 + i * 2.6
        v.append([(W / 2 - 14, a), (W / 2 - 7.4, a), (W / 2 - 7.4, a + 1.5), (W / 2 - 14, a + 1.5)])
    for zz, flip in ((z + 0.86, False), (z - 0.86, True)):
        me = bpy.data.meshes.new("fingers")
        me.from_pydata([(a, b, zz) for q in v for a, b in q], [], [tuple(range(i * 4, i * 4 + 4))[:: -1 if flip else 1] for i in range(n)])
        me.materials.append(m["gold"])
        ob = bpy.data.objects.new("fingers", me)
        bpy.context.collection.objects.link(ob)
        p.append(ob)
    p.append(geo.box("fill_exp", (1, 140, 24), (W / 2 - 20, y, z - 12), m["void"], 0))
    return p


def door(m):
    """Flush cover of the expansion opening, with a finger notch below."""
    y0, y1, z0, z1 = 129.9, 263.7, Z(68.8), Z(51.2)

    def lp(q, dx):
        pts = [(y0 + q, z0 + q), (189, z0 + q), (190, z0 + 1.4 + q), (202, z0 + 1.4 + q), (203, z0 + q), (y1 - q, z0 + q), (y1 - q, z1 - q), (y0 + q, z1 - q)]
        return [Vector((W / 2 + dx - 2.5 * (case.SEAM - z) / (case.SEAM - LOW), y, z)) for y, z in pts]

    return [geo.loft("door", [lp(0, -2.6), lp(0, -0.25), lp(0.25, 0)], m["case"]), geo.box("grip", (1.2, 16, 6), (W / 2 - 4.2, 196, z0 - 1.6), m["case"], 0)]


# --- plugs ------------------------------------------------------------------


def hood(m, pins, mat, length, tall=16.0):
    """Cable plug seated on a D-sub whose flange face is y = 0: (parts, y of the cord's end)."""
    w, _s, flange, _n = DSUB[pins]
    wide = flange + 2
    p = [geo.loft("skirt", [geo.xz(dee(w + 1.7, 10.1), y) for y in (2.4, 8.4)], m["steel"])]

    def lp(a, b, y):
        return geo.xz(geo.rrect(a, b, 2.2, 3), y)

    e = 8.0 + length
    p.append(geo.loft("hood", [lp(wide - 1, tall - 1, 7.6), lp(wide, tall, 8.2), lp(wide, tall, e - 12), lp(wide * 0.72, tall - 1, e - 3), lp(wide * 0.66, tall - 3, e)], mat))
    for s in (-1, 1):
        p.append(geo.cylinder("thumb", 2.6, e - 13, e - 1, "y", m["steel"], (s * (wide / 2 - 3.2), 0), 10))
    p += relief(mat, e - 0.5, 18, 6.0, 4.4)
    return p, e + 17


def relief(mat, at, length, r0, r1, rings=5):
    p = [geo.cylinder("relc", r1 * 0.84, at, at + length, "y", mat, (0, 0), 8)]
    for i in range(rings):
        r = r0 + (r1 - r0) * i / max(1, rings - 1)
        y = at + i * length / rings
        p.append(geo.cylinder("rel", r, y, y + length / rings * 0.6, "y", mat, (0, 0), 9))
    return p


def phono_plug(m, band):
    """Moulded phono plug on a socket whose mouth is y = 0; the cord leaves at 30."""
    return [geo.cylinder("cup", 5.0, -5, 3, "y", m["steel"], (0, 0), 16), geo.cylinder("grip", 5.8, 3, 19, "y", m["black"], (0, 0), 12, 0.8),
            geo.cylinder("band", 5.95, 5, 8, "y", m[band], (0, 0), 12), geo.cylinder("tail", 2.9, 18.5, 30, "y", m["black"], (0, 0), 10)]


def mains_plug(m, mat, upright=False):
    """Moulded C13 connector in an inlet whose flange face is y = 0; the cord leaves at 47."""
    def lp(w, h, y, r=3):
        return geo.xz(geo.rrect(w, h, r, 3), y)

    p = [geo.prism("nose", case.iec(23.4, 15.6, 4.2, 0, 0), "y", -8, 3, mat),
         geo.loft("c13", [lp(26.5, 18.6, 2.4), lp(27.6, 19.6, 3.2), lp(27.6, 19.6, 16), lp(22, 17, 21), lp(20, 16, 34), lp(15, 13, 38)], mat), *relief(mat, 37.5, 15, 5.8, 4.4)]
    if upright:
        for o in p:
            geo.move(o, (0, 0, 0), (0, 90, 0))
    return p


def mouse_plug(m, mat):
    """Block on joystick port 1, wall face at x = 0, port at the origin: it hangs down and forwards."""
    pts = [(-13.5, 8.5), (13.5, 8.5), (13.5, -33), (4, -33), (-13.5, -20)]  # y, z seen from the right
    body = geo.prism("mouseplug", pts, "x", 0.4, 17, mat, 1.6, 2)
    dot = geo.cylinder("dot", 0.8, 16.6, 17.06, "x", m["void"], (0.5, -11), 8)
    skirt = geo.box("skirt", (6, 16.4, 8.4), (-2, 0, -4.2), mat, 0)
    r = relief(mat, 0, 17, 6.4, 4.4, 4)
    for o in r:
        geo.move(o, (0, 0, 0), (0, 0, 0))
        o.data.transform(geo.Matrix.Translation((8.7, -4.5, -26.8)) @ geo.Matrix.Rotation(math.radians(180 + 53), 4, "X"))
    return [body, dot, skirt, *r]


MOUSE_END = (8.7, -4.5 - 17 * math.cos(math.radians(53)), -26.8 - 17 * math.sin(math.radians(53)))


def modular_plug(m, mat):
    """Clear plug of the keyboard cord in its jack, face y = 0; the flat cord leaves at 9."""
    return [geo.box("mod", (7.4, 9, 7.0), (0, 1.5, -1.6), m["white"], 0.5, 1), geo.box("latch", (3.2, 7, 1.2), (0, 1.5, -3.6), m["white"], 0.2, 1),
            geo.box("boot", (6, 5, 4.6), (0, 7.4, -0.6), mat, 0.8, 1)]


