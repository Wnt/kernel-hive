"""Spectravideo SVI-738: shells, handle, drive front, keys. Millimetres in the machine's own frame: x = 0 the middle, y = 0 the front edge
and 300 the rear, z = 0 the flat underside of the rear part. svi738.py tilts the whole on its handle. Every size was read off
six photos through one camera fit: svi738.sources.md."""

import math

import geo
import keyboard as kb
from machines import svi738_art as prints
from machines import svi738_live as live
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

HW, D, WALL, GAP = 186.2, 300.0, 2.5, 0.25
SLOPE = 0.088  # of the key deck
YF, YR, HWL, LEDGE = 145.0, 258.8, 187.5, 60.0  # the raised middle part, 1.3 mm wider than the rest
REAR_TOP, PANEL = 56.6, 276.0
FOLD, FLAT = 45.0, 2.6  # the underside rises from y = 45 to the front
SKIRT = 210.0
WELL = [(-162.4, 35.3), (-115.2, 35.3), (-115.2, 15.9), (102.0, 15.9), (102.0, 35.3), (166.0, 35.3), (166.0, 118.3), (125.0, 118.3), (125.0, 136.5), (-162.4, 136.5)]
ANG = math.degrees(math.atan(SLOPE))
ON = (0, math.cos(math.radians(ANG)), math.sin(math.radians(ANG)))
UP, FLATUP = (0, 0, 1), (0, 1, 0)


def deck(y):
    return 44.2 + SLOPE * y


def seam(y):
    return 35.6 + 0.0141 * y


def under(y):
    return FLAT + max(0.0, FOLD - y) * 0.5


def lid_shell(name, y0, y1, hw, top, r, corners, mat, low=None, bulge=0.7):
    """Open-bottomed shell from the parting line up, walls WALL thick; `corners`: plan radii front and rear."""
    low = low or (lambda y: seam(y) + GAP)
    cy, ln = (y0 + y1) / 2, y1 - y0

    def lp(i, z):
        rr = [max(q - i, 0.3) for q in (corners[0], corners[1], corners[1], corners[0])]
        return geo.xy(geo.rrect(2 * (hw - i), ln - 2 * i, rr, 6 if corners[0] > 4 else 3, 0, cy), z)

    loops = [lp(WALL + bulge, lambda x, y: top(y) - WALL), lp(WALL, lambda x, y: low(y)), lp(0, lambda x, y: low(y))]
    for i, a in reversed(geo.edge_arc(r, 4)):
        loops.append(lp(i + bulge, lambda x, y, a=a: top(y) - a))
    return geo.loft(name, loops, mat)


def slab(name, poly, z0, z1, mat=None):
    """Prism that follows the deck's slope: z0, z1 from the deck."""
    return geo.loft(name, [geo.xy(poly, lambda x, y: deck(y) + z0), geo.xy(poly, lambda x, y: deck(y) + z1)], mat)


def inset(poly, d):
    out, n = [], len(poly)
    for i, p in enumerate(poly):
        a, b = Vector(poly[i - 1]), Vector(poly[(i + 1) % n])
        p = Vector(p)
        e, f = (p - a).normalized(), (b - p).normalized()
        na, nb = Vector((-e.y, e.x)), Vector((-f.y, f.x))
        out.append(tuple(p + (na + nb) * d))
    return out


def rim(mat):
    """Rounded bead round the key well."""
    steps = ((-0.5, -0.3), (-0.2, 0.45), (0.4, 0.85), (1.2, 0.85), (1.8, 0.4), (2.0, -0.4), (2.0, -9.0), (1.4, -9.0))
    return geo.loft("rim", [geo.xy(inset(WELL, d), lambda x, y, z=z: deck(y) + z) for d, z in steps], mat, closed=True)


def upper(m, arts):
    """Top housing: key deck, raised middle part and grooved rear part, one moulding on the machine."""
    k = m["case"]
    front = lid_shell("deck", 0, YF + 6, HW, deck, 4.5, (14, 0.6), k)
    geo.cut(front, [slab("t", inset(WELL, 1.6), -9, 9)], k)
    geo.cut(front, [geo.box("t", (360, 14, 11), (0, YF + 4, 39.5), None, 0)], k)
    for x in (142.0, 160.3):  # lamps
        geo.cut(front, [slab("t", geo.rrect(5.6, 2.3, 0.2, 1, x, 120.6), -5, 5)], m["void"])
    mid = lid_shell("middle", YF, YR, HWL, lambda y: LEDGE, 1.8, (1.2, 1.2), k, bulge=0.3)
    geo.cut(mid, [geo.box("t", (360, 130, 14), (0, 202, 39.8), None, 0)], k)
    ribs = [YF + 18.1 + 4.92 * i for i in range(18)]
    geo.cut(mid, [geo.box("t", (90, 2.9, 5), (-HWL + 69 - 45, y, LEDGE - 1.7), None, 0) for y in ribs], k)
    geo.cut(mid, [geo.box("t", (5, 2.9, 14), (-HWL - 0.6, y, 49.0), None, 0) for y in ribs], k)  # they run on down the flank
    geo.cut(mid, [geo.box("t", (w, 1.9, 9), (x, y, LEDGE - 5), None, 0) for y in ribs for x, w in ((-167.5, 31.0), (-131.5, 27.0))], k)
    # door of the cartridge slot, sunk in its frame
    cx, cy, w, d = -45.4, 171.6, 116.5, 23.4
    pit = [geo.xy(geo.rrect(w - 2 * i, d - 2 * i, 0.6, 1, cx, cy), z) for i, z in ((0, LEDGE + 1), (0, LEDGE - 0.02), (1.6, LEDGE - 1.6), (1.6, LEDGE - 6))]
    geo.cut(mid, [geo.loft("t", pit, None)], k)
    door = geo.box("door", (w - 3.8, d - 3.8, 1.6), (cx, cy, LEDGE - 3.4), k, 0.4, 2)
    # finger notch over the drive and its opening
    geo.cut(mid, [geo.hull("t", [(179.4, 174.8, 56.8), (195, 174.8, 56.8), (195, 229.7, 56.8), (179.4, 229.7, 56.8)],
                           [(178.2, 174.8, 61), (195, 174.8, 61), (195, 229.7, 61), (178.2, 229.7, 61)], None)], k)  # fmt: skip
    geo.cut(mid, [geo.box("t", (20, 54.9, 40), (194.8, 202.25, 30), None, 0)], k)
    geo.cut(mid, [geo.box("t", (30, 97.4, 30), (190, 201.8, 20.3), None, 0)], k)
    geo.cut(mid, [geo.box("t", (30, 54.9, 40), (190, 202.25, 16.8), None, 0)], k)
    back = lid_shell("back", YR - 2.5, D, HW, lambda y: REAR_TOP, 4.5, (0.6, 5), k, bulge=1.6)
    geo.cut(back, [geo.box("t", (360, 14, 12), (0, YR, 39.8), None, 0)], k)
    ys = [269.0 + 4.75 * i for i in range(5)]
    geo.cut(back, [geo.box("t", (400, 2.7, 6), (0, y, REAR_TOP - 1.5), None, 0) for y in ys], k)
    geo.cut(back, [geo.box("t", (30, 2.7, 20), (s * (HW - 2.1 + 15), y, 46.8), None, 0) for y in ys for s in (-1, 1)], k)
    pitch = 34.7
    geo.cut(back, [geo.box("t", (29.2, 1.7, 12), ((i - 4.5) * pitch, y, REAR_TOP - 8), None, 0) for i in range(10) for y in ys], k)
    ramp = geo.prism("ramp", [(YR - 0.6, 55), (264.6, 55), (264.6, REAR_TOP + 0.02), (262.2, REAR_TOP + 0.5), (YR - 0.6, 58.9)], "x", -181.9, 181.9, k)
    p = [front, mid, back, door, ramp, *live.tub(m)]
    p.append(geo.box("fill_vents", (356, 32, 0.6), (0, 278, 46), m["void"], 0))
    p.append(geo.box("fill_vents", (66, 92, 0.6), (-150.4, 205, 50), m["void"], 0))
    p.append(rim(k))
    for n, x, y, up in (("io", 139.3, 129.9, ON), ("disk", 156.2, 129.9, ON)):
        p.append(slab("tablet", geo.rrect(13.4, 13.2, 0.5, 2, x, y), -0.4, 0.4, k))
        p.append(geo.decal("d_" + n, *size(arts, n), (x, y, deck(y) + 0.45), (1, 0, 0), up, m["decal"], arts[n][0]))
    for n, x in (("lamppower", 142.0), ("lampdisk", 160.3)):
        p.append(slab(n, geo.rrect(5.3, 2.0, 0.2, 1, x, 120.6), -2.0, -0.25, m["led"]))
    p.append(geo.decal("d_xpress", *size(arts, "xpress"), (147.8, 293.8, REAR_TOP + 0.05), (1, 0, 0), FLATUP, m["decal"], arts["xpress"][0]))
    p.append(geo.decal("p_msx", *size(arts, "msx"), (155, 20.0, deck(20.0) + 0.06), (1, 0, 0), ON, m["plate"], arts["msx"][0]))
    p += badge(m, arts)
    return p


def size(arts, n):
    return arts[n][1] * arts["h"][n], arts["h"][n]


def badge(m, arts):
    """Flat metal plate with rounded corners; the print is mapped on its top face."""
    x, y, w, h = 144.0, 171.6, 35.6, 20.0
    pts = geo.rrect(w, h, 1.0, 3, x, y)
    rim = geo.loft("badge", [geo.xy(pts, LEDGE - 0.2), geo.xy(pts, LEDGE + 0.55)], m["black"], False, False)
    top = geo.face("badgeface", [(a, b, LEDGE + 0.55) for a, b in pts], UP, m["plate"])
    lay = top.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["badge"][0]
    for lp in top.data.loops:
        c = top.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * ((c.x - x) / w + 0.5), v0 + (v1 - v0) * ((c.y - y) / h + 0.5))
    return [rim, top]


# --- bottom housing -----------------------------------------------------------------------------------


def folded(name, loops, mat):
    """Loft whose end faces fold along the line y = FOLD (two extra points a side)."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    c = (n - 2) // 4
    for ring in (vs[0], vs[-1]):  # corner front right, fold, rear right, rear left, fold, front left
        bm.faces.new([*ring[: c + 1], *ring[3 * c + 1 :]])
        bm.faces.new(ring[c : 3 * c + 2])
    return geo._link(name, bm, mat)


def tray(m):
    """The body below the parting line back to the connector panel."""

    def lp(i, z, y1=PANEL):
        p = geo.rrect(2 * (HW - i), y1 - 2 * min(i, WALL), [max(14 - i, 6), 0.4, 0.4, max(14 - i, 6)], 5, 0, y1 / 2)
        c = 6
        p = [*p[:c], (HW - i, FOLD), *p[c : 3 * c], (-(HW - i), FOLD), *p[3 * c :]]
        return geo.xy(p, z)

    top = lambda x, y: seam(y) - GAP  # noqa: E731
    f = lambda d: lambda x, y: under(y) + d  # noqa: E731
    loops = [lp(5.5, f(WALL)), lp(WALL, top), lp(0, top), lp(1.2, f(6.5)), lp(1.9, f(2.2)), lp(3.0, f(0.6)), lp(4.6, f(0))]
    return folded("tray", loops, m["case"])


def lower(m, arts):
    from machines import svi738_ports as ports

    k = m["case"]
    body = tray(m)
    # side ports sit in a shallow field that opens downwards
    cy, cz = ports.DIN
    arc = [(cy + 10.3 * math.cos(math.radians(a)), cz + 10.3 * math.sin(math.radians(a))) for a in range(158, -1, -12)]
    field = [(53.8, 25.2), (119.6, 25.6), (121.6, 25.7), *arc, (143.0, 8.0), (57.0, 8.0)]
    geo.cut(body, [geo.prism("t", field, "x", HW - 1.9, HW + 5, None)], k)
    ports.side_holes(m, body)
    ports.rear_holes(m, body)
    vents(body, k)
    lip = [geo.xy(geo.rrect(2 * (HW - i), 274.8 - 2 * i, 13.6, 5, 0, 137.4), lambda x, y, z=z: seam(y) + z) for i, z in ((0.5, -2), (0.5, 2), (2.0, 2), (2.0, -2))]
    tongue = geo.join([geo.loft("tongue", lip, k, closed=True), *(geo.prism("t", [(YF + 0.6, seam(YF) - 1.5), (YR - 0.6, seam(YR) - 1.5), (YR - 0.6, seam(YR) + 1.5), (YF + 0.6, seam(YF) + 1.5)], "x", *sorted((s * 185.0, s * (HWL - 0.5))), k) for s in (-1, 1))], "tongue")
    geo.cut(tongue, [geo.box("t", (30, 99, 30), (190, 201.8, 25), None, 0)], k)
    p = [body, tongue]
    # overhang behind the panel, hollow from above
    plan = lambda i: geo.rrect(2 * (HW - i), D - PANEL + 1 - i, (0.3, 5, 5, 0.3), 4, 0, (PANEL - 1 + D - i) / 2)  # noqa: E731
    over = geo.loft("over", [geo.xy(plan(i), z) for i, z in ((1.6, 28.4), (0.8, 28.8), (0.5, 29.8))] + [geo.xy(plan(0), lambda x, y: seam(y) - GAP)], k)
    geo.cut(over, [geo.box("t", (2 * HW - 8, 18.5, 30), (0, 288.2, 31), None, 0)], k)
    p.append(over)
    deckplate = geo.box("bottom", (2 * 181.4, PANEL - SKIRT, FLAT + 0.1), (0, (PANEL + SKIRT) / 2, 0), k, 0.6, 1)
    p += [deckplate, geo.box("lip", (2 * 173.0, 8, FLAT + 0.1), (0, PANEL + 1.5, 0), k, 0.6, 2)]
    skin = [(SKIRT, 0), (D - 4.4, 0), (D - 2.6, 29.6), (295, 29.6), (295, seam(295) - GAP), (YR - 0.4, seam(YR) - GAP), (YR - 0.4, 18.5), (SKIRT, 18.5)]
    plate = [(145.6, 18.4), (258.4, 18.4), (YR, seam(YR) - GAP), (YF, seam(YF) - GAP)]
    for s in (-1, 1):
        a = geo.prism("skirt", skin, "x", *sorted((s * 181.5, s * (HW + 0.05))), k, 0.6, 2)
        b = geo.prism("cover", plate, "x", *sorted((s * 183.6, s * HWL)), k, 0.8, 2)
        if s > 0:
            for ob in (body, b):
                geo.cut(ob, [geo.box("t", (30, 97.4, 30), (190, 201.8, 38.7), None, 0)], k)
                geo.cut(ob, [geo.box("t", (30, 75.6, 30), (190, 212.4, 26.2), None, 0)], k)
        p += [a, b]
    slots = lambda: [geo.box("t", (8.4, 28.6, 26), (s * 177.8, 265.6, -8), None, 0) for s in (-1, 1)]  # noqa: E731
    for ob in (body, deckplate):
        geo.cut(ob, slots(), k)
    p += handle(m, arts)
    p += drive(m)
    p += ports.side(m, arts) + ports.rear(m, arts)
    geo.cut(body, [geo.box("t", (153.0, 25.0, 3.0), (0, PLATE_Y, 0), None, 0)], k)  # 0.4 deep
    p += underside(m, arts)
    p.append(live.core(m))
    return p


NAME_Y, PLATE_Y = 125.0, 149.0  # raised name and sunk plate underneath


def vents(body, k):
    """Slots in the underside and in the lower left wall, right through the shell."""
    geo.cut(body, [geo.prism("t", [(y - 1, under(y) - 4), (y + 1, under(y) - 4), (y + 1, under(y) + 5), (y - 1, under(y) + 5)], "x", x - 9.25, x + 9.25, None)
                   for y in (17.7, 24.7, 31.7, 38.7) for x in ((i - 6.5) * 23.8 for i in range(14))], k)  # fmt: skip
    geo.cut(body, [geo.box("t", (22.7, 2.0, 8), (x, 63.0 + 6.2 * i, 0), None, 0) for i in range(9) for x in (-155.0, -127.6)], k)
    geo.cut(body, [geo.box("t", (18, 2.4, 20), (-183.0, 63.0 + 6.2 * i, -1.6), None, 0) for i in range(21)], k)


def underside(m, arts):
    import ports

    k, p, down = m["case"], [], (0, -1, 0)
    p.append(geo.decal("d_underxpress", *size(arts, "underxpress"), (0, NAME_Y, FLAT - 0.06), (1, 0, 0), down, m["under"], arts["underxpress"][0]))
    p.append(geo.decal("d_underplate", *size(arts, "underplate"), (0, PLATE_Y, FLAT + 0.3), (1, 0, 0), down, m["under"], arts["underplate"][0]))
    for x in (-168.0, 0.0, 168.0):  # screws in round sunk holes; the front ones follow the slope
        for y, f in ((11.0, under), (285.0, lambda _: 28.4)):
            ring = lambda r, d, x=x, y=y, f=f: geo.xy(ports.circle(r, 12, x, y), lambda _, b: f(b) + d)  # noqa: E731
            p.append(geo.loft("sunk", [ring(4.2, 1), ring(4.2, -0.12), ring(3.7, -0.12)], m["void"]))
            p.append(geo.loft("screw", [ring(2.6, 0.6), ring(2.6, 0.0), ring(2.2, -0.06)], m["screw"]))
    p += [geo.box("pad", (18, 6, 1.4), (s * x, y, -0.7), k, 0.3, 1) for s in (-1, 1) for x, y in ((154.0, 272.0), (140.0, 222.0))]
    p.append(geo.prism("fill_front", [(12, under(12) + 7), (50, 9), (50, 9.6), (12, under(12) + 7.6)], "x", -174, 174, m["void"]))
    p.append(geo.box("fill_side", (0.6, 140, 22), (-172, 126, 7), m["void"], 0))
    p.append(geo.box("fill_side", (11.4, 140, 0.6), (-177.6, 126, 20.5), m["void"], 0))
    return p


def handle(m, arts):
    """Carrying handle pulled out as the rear stand: two arms with a slot and a thumb rack, and a bar in two halves."""
    k = m["case"]
    low = lambda y: FLAT - (y - FOLD) * math.tan(math.radians(TILT))  # noqa: E731
    arm = [(252.6, 16.5), (252.2, low(252.2) + 1.2), (253.4, low(253.4)), (279.6, low(279.6)), (281.0, low(281) + 1.2), (281.6, -27.2), (280.4, -26.0), (274.4, -24.0), (275.9, 16.5)]
    out = []
    for s in (-1, 1):
        a = geo.prism("arm", arm, "x", *sorted((s * 174.0, s * 181.6)), k, 0.7, 2)
        slot = [(268.2 + 3.5 * math.cos(t), -9.6 + 3.5 * math.sin(t)) for t in (math.pi * (1 + i / 8) for i in range(9))]
        geo.cut(a, [geo.prism("t", [*slot, (271.7, 8), (264.7, 8)], "x", *sorted((s * 176.4, s * 190)), None)], k)
        teeth = [(252.3, 1.0)]
        for i in range(9):
            z = 0.6 - 2.1 * i
            teeth += [(250.9, z - 0.7), (252.3, z - 1.4)]
        out += [a, geo.prism("rack", [(254.0, 1.0), *teeth, (254.0, -18.5)], "x", *sorted((s * 175.4, s * 181.2)), k)]
    for z0, z1 in ((-33.9, None), (None, -34.5)):  # upper and lower half
        if z1 is None:
            sec = [(255.0, z0 + 2), (255.0, -27.5), (256.5, -26.2), (276.0, -26.2), (279.0, -26.9), (281.0, -29.5), (281.0, z0), (257, z0)]
        else:
            sec = [(255.0, z1 + 1.5), (257, z1), (281.0, z1), (281.0, low(281) + 1.6), (279.4, low(279.4) + 0.4), (256.6, low(256.6) + 0.4), (255.0, low(255) + 1.6)]
        out.append(geo.prism("bar", sec, "x", -174.2, 174.2, k, 0.5, 1))
    out.append(geo.box("barseam", (348, 22, 1.4), (0, 269, -35), m["void"], 0))
    top = out[-3]
    lean = math.radians(TILT)
    back, face = (0, math.cos(lean), -math.sin(lean)), low(268.0) + 0.4  # what faces the rear when the handle is pushed in, now on the desk
    out.append(geo.decal("d_barxpress", *size(arts, "barxpress"), (0, 268.0, face - 0.05), (-1, 0, 0), back, m["under"], arts["barxpress"][0]))
    for s in (-1, 1):
        x = s * 157.0
        pad = [(261.5, low(261.5) - 0.05), (274.5, low(274.5) - 0.05), (274.5, low(274.5) + 1), (261.5, low(261.5) + 1)]
        out.append(geo.prism("rubber", pad, "x", x - 14, x + 14, m["rubber"]))
        ys = [268.0 + 3.7 * (i - 1.5) for i in range(4)]
        out += [geo.prism("groove", [(y - 0.6, low(y - 0.6) + 0.33), (y + 0.6, low(y + 0.6) + 0.33), (y, low(y) + 0.9)], "x", *sorted((s * 57.0, s * 138.0)), m["soft"]) for y in ys]
    for x in (-62.0, 65.0):
        geo.cut(top, [geo.cylinder("t", 3.6, -30, -20, "z", None, (x, 268.8), 16)], k)
        out.append(geo.cylinder("screw", 3.0, -31, -28.0, "z", m["screw"], (x, 268.8), 12, 0.3))
        out += [geo.box("cross", (a, b, 0.2), (x, 268.8, -28.1), m["void"], 0) for a, b in ((3.6, 0.8), (0.8, 3.6))]
    return out


TILT = 10.3  # machine on its handle: the line under y = 45 and the foot touch the desk


def drive(m):
    """Front of the built-in 3.5 inch drive in the right flank."""
    x = 182.0
    body = geo.box("drivefront", (6, 101, 31.5), (x - 3, 201.8, 25.8), m["drive"], 0.3, 1)
    geo.cut(body, [geo.box("t", (20, 91.5, 4.9), (x, 201.0, 44.0), None, 0)], m["void"])  # the slot
    geo.cut(body, [geo.box("t", (5, 47, 14), (x + 1.2, 202.0, 45.6), None, 0)], m["void"])  # finger notch over it
    geo.cut(body, [geo.box("t", (20, 50.0, 7.3), (x, 201.7, 42.3), None, 0)], m["void"])  # way for the taller middle of the flap
    p = [body, *live.room(m)]
    p.append(geo.box("slotroof", (4, 47, 1.2), (x - 3.0, 202.0, 55.2), m["drive2"], 0))
    p.append(geo.box("flap", (1.3, 91.0, 4.5), (x - 1.3, 201.0, 44.2), m["cream"], 0.3, 1))
    p.append(geo.box("flap", (2.0, 49.6, 6.4), (x - 0.5, 201.7, 43.0), m["cream"], 0.3, 1))  # its middle is taller and stands proud
    p.append(geo.box("below", (1.1, 49.6, 13.7), (x - 0.2, 201.7, 28.6), m["drive2"], 0.3, 1))
    p.append(geo.box("corner", (1.4, 23.2, 16.0), (x + 0.1, 238.6, 28.4), m["drive"], 0.4, 1))
    btn = geo.box("eject", (3.4, 15.4, 6.3), (x + 1.4, 240.1, 29.6), m["drive2"], 0.6, 2)
    for o in (body, p[-1]):
        geo.cut(o, [geo.box("t", (9, 15.9, 6.8), (x, 240.1, 29.35), None, 0)], m["void"])  # its hole
    return [*p, btn]


# --- keys --------------------------------------------------------------------------------------------------

BASE = -6.0  # foot of the caps below the deck
HEIGHT = 11.4
CREST = 60.0  # where the lines of the key plane are measured from


def lay(ob):
    """From the flat drawing (y = distance up the slope) onto the key plane."""
    ob.data.transform(Matrix.Translation(Vector((0, 0, deck(0) + BASE))) @ Matrix.Rotation(math.radians(ANG), 4, "X"))
    return ob


def up(y):
    return y / math.cos(math.radians(ANG)) - BASE * math.sin(math.radians(ANG))


def keycaps(m, arts):
    out = []
    sculpt = {0: (0.9, 3), 1: (0.5, 2), 2: (0.1, 1), 3: (0.0, 0), 4: (0.1, -1), 5: (0.2, -2)}
    U = prints.U
    for tone in "lg":
        ks = []
        for (_, r, x, w, t, _), rect in zip(prints.keys(), arts["keys"], strict=True):
            if t == tone:
                q = kb.Key(prints.X0 + x * U, -(up(prints.ROWS[r]) + U / 2), w * U, U, row=r, dish=0.8)
                q.rect = rect
                ks.append(q)
        if tone == "g":  # CAPS LOCK: its raised part is less deep than a row
            q = kb.Key(prints.X0, -(up(prints.ROWS[3]) + 4.3), U, 11.6 + prints.TOP[1], row=3, dish=0.8)
            q.rect = arts["caps"]
            ks.append(q)
        out.append(kb.caps("caps_" + tone, ks, {"a": m["key"]}, arts["plain_g"], prints.TOP, HEIGHT, 0.7, sculpt, 1.9, True, 2, False))
    # low steps beside ESC and SHIFT, behind and before CAPS LOCK, and the lamp in the latter
    steps = [(prints.X0 + 0.4, 6.0, 1, 0, 0.4), (prints.X0 + 14.0 * U - 0.6, 14.4, 4, 0, 4.6), (prints.X0 + 0.5, U - 1.2, 3, 3.4, 5.6), (prints.X0 + 0.5, U - 1.2, 4, -2.6, 4.4)]
    for x, w, r, dy, h in steps:
        dp = {3: 11.6, 4: 18.0 if dy == 0 else 13.0}.get(r, 18.0)
        y = up(prints.ROWS[r]) + dy
        b = geo.box("caps_step", (w, dp, h), (x + w / 2, y, 0), m["step"], 0.6, 2)
        for d in kb.pl.layer(b.data, "art").data:
            d.uv = arts["plain_g"][:2]
        out.append(b)
        if r == 4 and dy:
            out.append(geo.box("caplamp", (5.6, 2.0, 0.4), (x + w / 2, y + 2.6, h - 0.25), m["led"], 0))
    out.append(space(m, arts["plain_l"], arts["plain_g"]))
    return [lay(o) for o in out]


def space(m, plain, skirt):
    """Eight units wide: flat crown toward the rear and a long front slope."""
    U = prints.U
    cx, cy, w = prints.X0 + 8.5 * U, up(prints.ROWS[5]), 8 * U - 0.9
    prof = [(-9.1, 0), (-4.4, HEIGHT - 1.4), (-3.7, HEIGHT - 0.5), (-2.6, HEIGHT - 0.1), (1.5, HEIGHT - 0.4), (5.6, HEIGHT), (6.8, HEIGHT - 0.4), (7.4, HEIGHT - 1.3), (9.1, 0)]
    rows = []
    for s, seq in ((-1, ((0, 0.9), (0.4, 0.3), (1.3, 0))), (1, ((1.3, 0), (0.4, 0.3), (0, 0.9)))):
        for q, i in seq:
            rows.append([Vector((cx + s * (w / 2 - q - z * 0.33), cy + y * (1 - i / 9), z - i * (z > 1))) for y, z in prof])
    ob = geo.loft("caps_space", rows, m["key"])
    bm = bmesh.new()  # its underside would share the top's place in the planar AO map
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    uv = kb.pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            uv[li].uv = (plain if f.normal.z > 0.75 else skirt)[:2]
    geo.shade(ob, math.radians(40))
    return ob


def cursor(m, arts):
    """The four large cursor keys, in the colour of the case, with raised outlines."""
    k, p = m["case"], []
    for x0, y0, x1, y1 in ((123.6, 95.9, 163.0, 116.0), (123.6, 57.1, 142.8, 95.1), (143.9, 57.1, 163.0, 95.1), (123.6, 37.6, 163.0, 56.3)):
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        lp = lambda i, z, w=w, h=h, cx=cx, cy=cy: geo.xy(geo.rrect(w - 2 * i, h - 2 * i, 0.8, 2, cx, cy), lambda x, y: deck(y) + z)  # noqa: E731
        p.append(geo.loft("pad", [lp(0, -7), lp(0.3, 3.4), lp(0.55, 4.0), lp(1.2, 4.3)], k, False))
    for n, x, y in (("up", 144.2, 110.6), ("down", 144.4, 41.8), ("lt", 128.9, 76.3), ("rt", 159.4, 76.3)):
        p.append(geo.decal("d_" + n, *size(arts, n), (x, y, deck(y) + 4.36), (1, 0, 0), ON, m["decal"], arts[n][0]))
    return p


def bed(m):
    """Dark plate of the keyboard under the keys."""
    return [slab("keybed", inset(WELL, 0.4), -10.5, -9.0, m["bed"])]


__all__ = ["TILT", "bed", "cursor", "deck", "keycaps", "lower", "mark", "seam", "size", "upper"]
