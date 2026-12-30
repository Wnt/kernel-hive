"""Ultra 45 tower: chassis, front, side cover, access panel, media module and stabilizer.

The case is drawn upright, origin in the middle of its footprint; `ultra45.build` tilts it onto the open stabilizer.
"""

import math

import geo
from machines.ultra20 import desk as ultra
from parts import mark, wide

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

W, D, H = 205.0, 569.2, 445.0
F, B, XO = -D / 2, D / 2, W / 2
BZ = 20.2  # depth of the front bezel
PAD = 1.2  # thickness of the round pads under the case
LIP = 7.6  # height of the folded edge above and below the side cover
MESH = (-87.6, 87.6, 14.4, 365.0)
DOOR = (-87.6, 87.6, 380.1, 430.5)
HOLE_X, HOLE_Z = 4.35, 5.02  # front perforation: column spacing and pitch down a column
CTRL = {"power": -61.2, "ok": -50.0, "fault": -39.0, "usb": (7.6, 29.6), "mic": 47.6, "phones": 60.9, "z": 402.4}
CZ = 394.7  # height of the row of controls
HANDLES = ((F + BZ + 48.2, F + BZ + 127.4), (B - 127.4, B - 48.2))  # front and rear, along the side cover
HZ = (337.6, 400.6)

paint = ultra.paint


def turn(n, a=0.0):
    return [a + 2 * math.pi * i / n for i in range(n)]


def rect(x0, x1, z0, z1, r=0.0, seg=3):
    if not r:
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    return geo.rrect(x1 - x0, z1 - z0, r, seg, (x0 + x1) / 2, (z0 + z1) / 2)


def pierced(name, outer, holes, axis, a, side, mat, t=1.0):
    """Sheet metal with holes of any outline: front and back faces, outer rim and hole walls. `side` is the way the
    front looks along the axis."""
    bm = bmesh.new()
    k = "xy".index(axis)

    def skin(at, way):
        rows, edges = [], []
        for ring in [outer, *holes]:
            vs = [bm.verts.new((at, *p) if k == 0 else (p[0], at, p[1])) for p in ring]
            rows.append(vs)
            edges += [bm.edges.new((vs[i - 1], vs[i])) for i in range(len(vs))]
        done = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
        for f in [g for g in done["geom"] if isinstance(g, bmesh.types.BMFace)]:
            f.normal_update()
            if f.normal[k] * way < 0:
                f.normal_flip()
        return rows

    def area(ring):
        return sum(ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1] for i in range(len(ring)))

    top, low = skin(a, side), skin(a - side * t, -side)
    for j, ring in enumerate([outer, *holes]):
        # outward for a counter-clockwise outline seen along -Y or +X; the other way inside a hole
        flip = (area(ring) > 0) ^ (j > 0) ^ (side > 0) ^ (k == 0)
        for i in range(len(ring)):
            q = (top[j][i - 1], top[j][i], low[j][i], low[j][i - 1])
            bm.faces.new(q if flip else q[::-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob)
    return ob


def layers(name, pts, depths, mat, at, step, turned=False):
    """Perforated sheets one behind the other in one mesh, the deepest first: see-through faces are drawn in this order."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for y, way in depths:
        f = bm.faces.new([bm.verts.new((x, y, z)) for x, z in pts])
        f.normal_update()
        if f.normal.y * way < 0:
            f.normal_flip()
        for lp in f.loops:
            u, v = (lp.vert.co.x - at[0]) / step[0], (lp.vert.co.z - at[1]) / step[1]
            lp[lay].uv = (v / 2, u) if turned else (u / 2, v)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def block(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    return geo.box(name, (abs(x1 - x0), y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


# --- chassis -------------------------------------------------------------------


def wrap():
    """Cross-section of the folded cover: top, right side and base in one, with a lip along the open left side."""
    out, r, z0 = [(-XO, H - LIP)], 3.6, PAD
    for cx, cz, a in ((-XO + r, H - r, 180), (XO - r, H - r, 90), (XO - r, z0 + r, 0), (-XO + r, z0 + r, -90)):
        out += [
            (cx + r * math.cos(math.radians(a - 22.5 * i)), cz + r * math.sin(math.radians(a - 22.5 * i)))
            for i in range(5)
        ]
    out.append((-XO, LIP))
    inner = []
    for x, z in out:
        inner.append((x - math.copysign(1.0, x), z if z in (LIP, H - LIP) else z - math.copysign(1.0, z - H / 2)))
    return out + inner[::-1]


def chassis(m, arts):
    p = []
    y0 = F + BZ + 0.8
    p.append(geo.prism("wrap", wrap(), "y", y0, B, m["silver"]))
    # posts and rails of the opening on the left, seen when the side cover is off
    p.append(block("post", -99.8, -92, y0, y0 + 6.5, PAD + 1, H - 8.4, m["galv"]))
    p.append(block("post", -99.8, -92, B - 11, B - 4.4, PAD + 1, H - 8.4, m["galv"]))
    p.append(block("rail", -99.8, -84, y0 + 6.5, B - 11, H - 9.6, H - 8.4, m["galv"]))
    y1, y2 = y0 + 6.5, B - 11
    lever = B - 352
    slot = geo.rrect(122, 9, 4.4, 4, B - 323, 37)
    p.append(pierced("rail", rect(y1, y2, PAD + 1, 62), [slot], "x", -92, -1, m["galv"]))
    p.append(block("tray", -91, XO - 1.2, F + 78, B - 30, 62, 63, m["galv"]))
    p.append(paint(block("lever", -96.5, -88, lever - 5, lever + 5, 17, 57, None, 2.2, 2), m, arts, "pale"))
    p.append(paint(geo.cylinder("captive", 5.2, -98.6, -90, "x", None, (B - 188, 50), 20, 0.7), m, arts, "zip"))
    for sx in (-1, 1):
        for y in (F + 34, B - 34):
            p.append(geo.cylinder("pad", 9, 0, PAD + 0.2, "z", m["dark"], (sx * 78, y), 14))
    p.append(wide(m, arts, "side", 238.0, (XO + 0.13, 1.5, 247.0), (0, 1, 0)))
    return p


# --- front ---------------------------------------------------------------------


def bezel(m, arts):
    p = []
    slab = geo.prism("bezel", geo.rrect(W, H - PAD, 3.2, 4, 0, (H + PAD) / 2), "y", F, F + BZ, m["silver"])
    geo.bevel(slab, 1.0, 3, 50)
    inner = geo.prism("h", geo.rrect(W - 5, H - PAD - 5, 1.6, 2, 0, (H + PAD) / 2), "y", F + 11.8, F + 40, None)
    geo.cut(slab, [inner])
    for x0, x1, z0, z1, r in ((*MESH, 1.4), (*DOOR, 2.6)):
        geo.cut(slab, [geo.prism("h", rect(x0, x1, z0, z1, r, 4), "y", F - 5, F + 30, None)])
    p.append(slab)
    x0, x1, z0, z1 = MESH
    pts = rect(x0 - 1, x1 + 1, z0 - 1, z1 + 1)
    at, step = (0.6, 189.0), (HOLE_X, HOLE_Z)
    y = F + 10.2
    p.append(layers("meshb", pts, [(y + 1.3 - 0.26 * i, -1) for i in range(5)], m["meshb"], at, step))
    p.append(layers("meshf", pts, [(y, -1)], m["meshf"], at, step))
    # badge and plate stand on the mesh
    a, b = (-22.9, 22.2), (328.6, 350.9)
    p.append(paint(block("badge", *a, F + 4.4, F + 10.6, *b, None, 0.8, 2), m, arts, "slate"))
    p.append(print_on(m, arts, "badge", a, b, F + 4.28, 0.75))
    a, b = (-22.0, 22.0), (28.2, 33.7)
    p.append(block("plate", *a, F + 5.2, F + 10.6, *b, m["steel"], 0.5, 2))
    p.append(print_on(m, arts, "name", a, b, F + 5.08, 0.4))
    # what shows dimly through the holes: drive carriers below, the media bay's floor above them
    p.append(block("fill_back", x0 - 4, x1 + 4, F + 74, F + 76, z0 - 4, z1 + 4, m["dark"]))
    for z in (75, 111, 145, 180):  # all is dark in there: in the photo only faint lines tell the carriers apart
        p.append(paint(block("fill_drive", -56, 44, F + 71, F + 74.5, z - 0.6, z + 0.6, None), m, arts, "dimmer"))
    p.append(paint(block("fill_cage", 52, 58, F + 68, F + 74.5, 40, 330, None), m, arts, "dimmer"))
    p.append(paint(block("fill_cage", -76, -70, F + 68, F + 74.5, 40, 330, None), m, arts, "dimmer"))
    p.append(paint(block("fill_shelf", -76, 58, F + 66, F + 74.5, 232, 236, None), m, arts, "dimmer"))
    for s in (-1, 1):
        p.append(block("fill_side", s * (x1 + 2), s * (x1 + 1), F + 12, F + 75, z0 - 3, z1 + 3, m["dark"]))
    for z in (z0 - 2, z1 + 1):
        p.append(block("fill_side", x0 - 2, x1 + 2, F + 12, F + 75, z, z + 1, m["dark"]))
    return p


def print_on(m, arts, name, a, b, y, inset):
    return geo.decal(name, a[1] - a[0] - 2 * inset, b[1] - b[0] - 2 * inset, ((a[0] + a[1]) / 2, y, (b[0] + b[1]) / 2),
                     (1, 0, 0), (0, 0, 1), m["print"], arts[name][0])  # fmt: skip


def circle(x, z, r, n=20):
    return [(x + r * math.cos(t), z + r * math.sin(t)) for t in turn(n)]


def firewire(x, d):
    """Mouth of a six-pin FireWire socket, shrunk by d: its right-hand end is cut to a blunt point."""
    a, b, h = x - 6.1 + d, x + 6.1 - d, 3.65 - d
    return [(a, CZ - h), (b - 1.9, CZ - h), (b, CZ - h + 1.9), (b, CZ + h - 1.9), (b - 1.9, CZ + h), (a, CZ + h)]


def media(m, arts, legends, ctrl=CTRL):
    """The module that slides out with the drive: its panel carries every front control. `ctrl` gives their places; without
    legends the panel is bare, and "fw" stands for the two FireWire sockets of the Ultra 40."""
    p = []
    x0, x1, z0, z1 = DOOR
    y, g = F + 0.3, 0.55
    slot, eject = (-63.7, 63.5, 416.3, 422.1), (-12.8, 12.5, 411.0, 414.2)
    face = geo.prism("door", rect(x0 + g, x1 - g, z0 + g, z1 - g, 2.2, 3), "y", y, y + 2.5, m["silver"])
    geo.bevel(face, 0.5, 2, 50)
    holes = [geo.prism("h", rect(*slot, 2.88, 5), "y", y - 5, y + 9, None),
             geo.prism("h", rect(eject[0] - 0.15, eject[1] + 0.15, eject[2] - 0.15, eject[3] + 0.15, 1.7, 4), "y", y - 5, y + 9, None)]  # fmt: skip
    for x in ctrl["usb"]:
        holes.append(geo.prism("h", rect(x - 7.05, x + 7.05, CZ - 2.95, CZ + 2.95, 0.3, 1), "y", y - 5, y + 9, None))
    for k, r in (("power", 3.8), ("ok", 2.2), ("fault", 2.2), ("mic", 3.45), ("phones", 3.45)):
        if k in ctrl:
            holes.append(geo.cylinder("h", r, y - 5, y + 9, "y", None, (ctrl[k], CZ), 24))
    holes += [geo.prism("h", firewire(x, 0), "y", y - 5, y + 9, None) for x in ctrl.get("fw", ())]
    geo.cut(face, holes)
    p.append(face)

    def ring(d, q):
        return geo.xz(rect(slot[0] + d, slot[1] - d, slot[2] + d, slot[3] - d, 2.88 - d, 5), y + q)

    p.append(geo.loft("lip", [ring(0, 1.2), ring(0, 0.2), ring(0.35, -0.15), ring(0.7, 0.0), ring(0.95, 1.2), ring(0.95, 5)],
                      m["silver"], False, False))  # fmt: skip
    p.append(geo.loft("slit", [ring(0.95, 4.4)], m["dark"], True, False))
    ej = geo.prism("live_button_cd", rect(*eject, 1.55, 4), "y", y - 1.0, y + 4, m["silver"])
    geo.bevel(ej, 0.5, 2, 50)
    p.append(ej)
    p.append(
        geo.loft(
            "live_button_power",
            [geo.xz(circle(ctrl["power"], CZ, r, 28), y + q) for r, q in ((3.62, 1.5), (3.62, -0.6), (3.15, -1.1))],
            m["silver"],
            False,
            True,
        )
    )
    for k, name, c in (("ok", "live_lamp_power", "green"), ("fault", "fault", "amber")):
        if k in ctrl:
            p.append(paint(geo.cylinder(name, 2.1, y + 0.15, y + 4, "y", None, (ctrl[k], CZ), 18, 0.35), m, arts, c))
    for x in ctrl.get("fw", ()):
        out, inn = firewire(x, 0), firewire(x, 0.75)
        rows = [geo.xz(out, y + 0.6), geo.xz(inn, y + 0.6), geo.xz(inn, y + 9)]
        p.append(geo.loft("fw", rows, m["dark"], False, True))
        p.append(
            paint(block("tongue", x - 4.4, x + 3.0, y + 2.4, y + 9, CZ - 1.0, CZ + 1.0, None, 0.2), m, arts, "tongue")
        )
        for i in range(3):
            q = x - 0.7 + (i - 1) * 2.2
            p.append(
                paint(block("pin", q - 0.5, q + 0.5, y + 3.0, y + 8, CZ - 1.15, CZ - 1.0, None), m, arts, "contact")
            )
    for x in ctrl["usb"]:
        out, inn = (
            rect(x - 7.05, x + 7.05, CZ - 2.95, CZ + 2.95, 0.3, 1),
            rect(x - 6.3, x + 6.3, CZ - 2.3, CZ + 2.3, 0.3, 1),
        )
        p.append(
            geo.loft("usb", [geo.xz(out, y + 0.6), geo.xz(inn, y + 0.6), geo.xz(inn, y + 9)], m["dark"], False, True)
        )
        p.append(
            paint(block("tongue", x - 5.6, x + 5.6, y + 2.0, y + 9, CZ - 0.1, CZ + 1.8, None, 0.2), m, arts, "tongue")
        )
        for i in range(4):
            q = x + (i - 1.5) * 2.4
            p.append(
                paint(block("pin", q - 0.5, q + 0.5, y + 2.6, y + 8, CZ - 0.45, CZ - 0.1, None), m, arts, "contact")
            )
    for k, c in (("mic", "pink"), ("phones", "lime")):
        p += ultra.jack(m, arts, (ctrl[k], CZ), y, -1, c, 3.3)
        p.append(geo.loft("hole", [geo.xz(circle(ctrl[k], CZ, 1.8, 14), y + 1.6)], m["dark"], True, False))
    if legends:
        x, z, w, h = legends
        p.append(mark(m, arts, "front", h, (x + w / 2, y - 0.12, z + h / 2)))
    # the drawer behind it
    p.append(block("floor", x0 + 6, x1 - 6, y + 2.5, F + 58, z0 + 2.6, z0 + 3.6, m["galv"]))
    p.append(block("fill_drive", -66, 66, y + 6, F + 58, 408, 424, m["dark"]))
    return p


# --- left side --------------------------------------------------------------------


def side_plane(pts, x):
    return [geo.Vector((x, y, z)) for y, z in pts]


def handle(m, arts, y0, y1):
    """Grip in the side cover: a pale frame round a hollow, crossed by the latch one presses down and a rib."""
    z0, z1 = HZ
    x, deep = -XO + 0.9, -XO + 13.0
    g = 0.7

    def ring(d, at, r):
        return side_plane(rect(y0 + d, y1 - d, z0 + d, z1 - d, r, 2), at)

    frame = [ring(g, x + 3, 1.6), ring(g, x + 0.3, 1.6), ring(g + 0.3, x, 1.4), ring(6.7, x, 1.2), ring(7.1, x + 0.4, 1.0),
             ring(7.6, deep, 1.0)]  # fmt: skip
    p = [geo.loft("grip", frame, None, False, True)]
    ya, yb = y0 + 7.0, y1 - 7.0
    p.append(block("latch", x + 0.5, deep - 0.4, ya, yb, 367.9, 376.2, None, 0.8, 2))
    p.append(block("rib", x + 0.5, deep - 0.4, ya, yb, 360.6, 363.2, None, 0.5, 1))
    for o in p:
        paint(o, m, arts, "pale")
    gap = [(ya, 363.3), (yb, 363.3), (yb, 367.8), (ya, 367.8)]
    p.append(paint(geo.face("gap", [(x + 5.0, *q) for q in gap], (-1, 0, 0), None), m, arts, "grey"))
    for y in (y0 + 13, y1 - 13):
        p.append(paint(geo.cylinder("screw", 3.0, deep - 0.8, deep + 1, "x", None, (y, z0 + 4), 10), m, arts, "screw"))
    return p


def cover(m, arts):
    y0, y1, z0, z1 = F + BZ + 1.2, B - 0.4, LIP + 0.6, H - LIP - 0.6
    holes = [rect(a, b, *HZ, 2.6, 4) for a, b in HANDLES]
    p = [pierced("cover", rect(y0, y1, z0, z1), holes, "x", -XO, -1, m["silver"])]
    edge, fold = rect(y0, y1, z0, z1), rect(y0 + 1, y1 - 1, z0 + 1, z1 - 1)
    p.append(geo.loft("fold", [side_plane(edge, -XO + 1.0), side_plane(edge, -XO + 3.2), side_plane(fold, -XO + 3.2),
                               side_plane(fold, -XO + 0.9)], m["silver"], False, False))  # fmt: skip
    for a, b in HANDLES:
        rim = [side_plane(rect(a + d, b - d, HZ[0] + d, HZ[1] - d, 2.6 - d / 2, 4), -XO + q)
               for d, q in ((-0.9, -0.02), (-0.2, 0.25), (0.25, 1.0), (0.3, 2.4))]  # fmt: skip
        p.append(geo.loft("rim", rim, m["silver"], False, False))
        p += handle(m, arts, a, b)
    p.append(wide(m, arts, "side", 238.0, (-XO - 0.13, B - 257.0, 243.4), (0, -1, 0)))
    p.append(
        geo.decal("service", 520, 307, (-XO + 1.15, 10, 172), (0, 1, 0), (0, 0, 1), m["print"], arts["service"][0])
    )
    return p


def access(m, arts):
    """Second panel under the side cover: clear plastic, with a grey plate and three slides at its rear end."""
    y0, y1, z0, z1 = F + BZ + 8.4, B - 12, 63.6, H - 11
    x, ya = -86.6, B - 128
    slides = ((B - 105, B - 48, 292, 370), (B - 105, B - 48, 100, 178), (B - 78, B - 24, 212, 260))
    p = [
        paint(
            pierced("plate", rect(ya, y1, z0, z1, 1.5, 2), [rect(*q, 2, 2) for q in slides], "x", x, -1, None, 2.0),
            m,
            arts,
            "pale",
        )
    ]
    for a, b, c, d in slides:
        well = [
            side_plane(rect(a, b, c, d, 2, 2), x + 0.5),
            side_plane(rect(a + 1.5, b - 1.5, c + 1.5, d - 1.5, 1.4, 2), x + 3.6),
        ]
        p.append(paint(geo.loft("well", well, None, False, True), m, arts, "grey"))
        mid = (a + b) / 2
        p.append(
            paint(block("slide", x - 1.5, x + 3.4, mid - 6, mid + 12, c + 4, d - 4, None, 1.2, 1), m, arts, "pale")
        )
    for at, n in ((x, -1), (x + 2.5, 1)):
        p.append(
            geo.decal(
                "clear",
                ya - y0,
                z1 - z0,
                (at, (y0 + ya) / 2, (z0 + z1) / 2),
                (0, n, 0),
                (0, 0, 1),
                m["decal"],
                arts["clear"][0],
            )
        )
    for a, b, c, d in ((y0, ya, z0, z0 + 3), (y0, ya, z1 - 3, z1), (y0, y0 + 3, z0 + 3, z1 - 3)):  # moulded edge
        p.append(paint(block("edge", x - 0.6, x + 3, a, b, c, d, None, 0.6, 1), m, arts, "grey"))
    return p


# --- stabilizer ---------------------------------------------------------------------


def stabilizer(m, arts, lean):
    """The turned-out foot, flat on the desk under the raised front; `lean` gives the height of the case's underside at y."""
    y0, y1, half = F + 62, F + 150, 137.39
    ym = (y0 + y1) / 2

    def under(d):
        return lambda x, y: lean(y) - 0.15 - d

    out = []
    for s in (-1, 1):

        def frame(w, d, r, xm, s=s):
            return geo.rrect(w, d, r, 3, s * (half - xm), ym)

        outer, small = frame(56, 88, 3.0, 28), frame(54, 86, 2.4, 28)
        inner, soft = frame(29, 57, 1.2, 29), frame(31, 59, 1.8, 29)
        loops = [geo.xy(inner, 0.3), geo.xy(outer, 0.3), geo.xy(outer, under(1.0)), geo.xy(small, under(0)), geo.xy(soft, under(0)),
                 geo.xy(inner, under(1.0))]  # fmt: skip
        out.append(geo.loft("loop", loops, None, False, False, True))
    mid = [(-83, y0 + 1), (83, y0 + 1), (83, y1 - 1), (-83, y1 - 1)]
    out.append(geo.loft("bar", [geo.xy(mid, 3), geo.xy(mid, under(0.3))], None))
    for o in out:
        paint(o, m, arts, "foot")
    disc = circle(0, y0 + 70, 70, 36)
    out.append(paint(geo.loft("disc", [geo.xy(disc, 0.6), geo.xy(disc, under(0.4))], None), m, arts, "disc"))
    for t in turn(4, math.pi / 4):
        out.append(
            paint(
                geo.cylinder("boss", 5, 0, 1.2, "z", None, (50 * math.cos(t), y0 + 70 + 50 * math.sin(t)), 10),
                m,
                arts,
                "disc",
            )
        )
    out.append(paint(geo.cylinder("pivot", 4, 0.1, 1.2, "z", None, (0, y0 + 70), 10), m, arts, "screw"))
    return out


# --- silhouettes for the far version ---------------------------------------------------


def far(m, recess):
    """The box, with the port recess cut in: it is deeper than the bake reaches from a flat face."""
    box = geo.prism("f", geo.rrect(W, H - PAD, 3.2, 2, 0, (H + PAD) / 2), "y", F, B, m["silver"])
    geo.cut(box, [geo.prism("h", recess, "y", B - 20, B + 5, None)])
    return [box]


def far_foot(m, lean):
    y0, y1, p = F + 62, F + 150, []
    for x0, x1, a, b in (
        (-137.4, -123, y0, y1),
        (123, 137.4, y0, y1),
        (-123, 123, y0, y0 + 15),
        (-123, 123, y1 - 15, y1),
    ):
        pts = [(x0, a), (x1, a), (x1, b), (x0, b)]
        p.append(geo.loft("f", [geo.xy(pts, 0.3), geo.xy(pts, lambda x, y: lean(y) - 0.2)], m["silver"]))
    return p
