"""Dell E770s, 17 inch colour display in black. Local frame: x 0 the middle, y 0 the rim of the screen opening
(front -Y), z 0 the desk, millimetres. Sources and what is an estimate: dim8100.sources.md."""

import math

import geo
import ports
from parts import mark, wide

from machines import dim8100_live as live

try:
    import bmesh
except ImportError:  # the art stage runs outside Blender
    bmesh = None

# --- the picture tube, everything in one place ---------------------------------------------------------------
GLASS = (331.0, 251.0)  # glass that shows between the walls of the opening, and a little behind them
RADIUS = 1270.0  # of the glass, sideways and up-down alike (a spherical shadow-mask tube)
APEX = 1.0  # depth of its middle
PICTURE = (319.0, 239.0)  # lit area; the visible diagonal is 16.0 in
MID = 254.5  # its middle above the desk
# ------------------------------------------------------------------------------------------------------------

HW, SEAM = 202.0, 54.0
UP = 2.5  # arch of the bezel's top edge; the bottom one is 9
SLOPE = (425 - 380) / (317 - 113)  # how the rear wall leans
N = 12


def F(x):
    """Bow of the front."""
    return -6.0 + 15.0 * (x / HW) ** 2


def outline(hw, z0, z1, r, up=0.0, down=0.0):
    """Rounded rectangle whose top and bottom edges are arched."""
    mid, h = (z0 + z1) / 2, (z1 - z0) / 2
    out = []
    for x, z in geo.rrect_n(2 * hw, 2 * h, r, 3, 10, 0, mid):
        k = (1 - (x / hw) ** 2) * (z - mid) / h
        out.append((x, z + (up if z > mid else down) * k))
    return out


def bezel(m):
    def ring(o, y):
        return [geo.Vector((x, y(x, z), z)) for x, z in o]

    def tube(d):
        return lambda x, z: geo.tube_y(x, z, MID, APEX, RADIUS) + d

    face, lip, side = outline(HW, 73, 413, 7, UP, 9), outline(175, 126, 381, 2, 2.5, 3), outline(HW - 2.2, 75.2, 410.8, 5, UP, 9)
    hole = outline(163, 132, 377, 5, 0.6, 0.6)
    loops = [ring(outline(HW - 3, 76, 410, 5, UP, 9), lambda x, z: SEAM), ring(face, lambda x, z: SEAM), ring(face, lambda x, z: F(x) + 2.6), ring(outline(HW - 0.7, 73.7, 412.3, 6.3, UP, 9), lambda x, z: F(x) + 0.8),
             ring(side, lambda x, z: F(x)), ring(lip, lambda x, z: F(x)), ring(outline(174, 127, 380, 2, 2.5, 3), lambda x, z: F(x) + 0.8), ring(hole, tube(-1.2)), ring(hole, tube(5))]  # fmt: skip
    ob = geo.loft("mbezel", loops, m["case"], False, False)
    geo.shade(ob, math.radians(32))
    for x, r in ((-28.2, 5.0), (-8.0, 6.8), (8.0, 6.8), (28.2, 5.0), (116.0, 9.0)):
        geo.cut(ob, [geo.cylinder("s", r, -30, 20, "y", None, (x, 91.7 if abs(x) < 50 else 88.4), 28)], m["black"])
    return [ob, geo.box("fill_ctl", (170, 1, 30), (40, 5, 76), m["black"], 0)]


def controls(m, arts):
    out = []
    for x, r, name in ((-28.2, 4.5, None), (-8.0, 6.2, "minus"), (8.0, 6.2, "plus"), (28.2, 4.5, None), (116.0, 8.4, "mpower")):
        z, y = 91.7 if abs(x) < 50 else 88.4, F(x)
        b = geo.loft("mbutton", [geo.xz(ports.circle(q, 20, x, z), y + d) for q, d in ((r, 5), (r, -0.9), (r - 0.5, -1.4), (r - 1.6, -1.3), (0.5, -0.9))], m["mbutton"], False, True)
        parts = [b] + ([mark(m, arts, name, r * 1.0, (x, y - 1.55, z))] if name else [])
        yaw = math.degrees(math.atan(30 * x / HW**2))
        out += [geo.move(q, (0, 0, 0), (0, 0, yaw), (x, y, z)) for q in parts]
    out += live.tag("lamp_monitor", geo.cylinder("mled", 1.5, F(101.6) - 0.15, F(101.6) + 1, "y", m["black"], (101.6, 88.2), 12))
    for name, h, x, z in (("exit", 2.0, -28.2, 100.2), ("menu", 2.0, 28.2, 100.2), ("i_exit", 4.0, -28.2, 82.6), ("i_bright", 4.4, -8.0, 80.8), ("i_contrast", 4.0, 8.0, 80.8), ("i_menu", 3.4, 28.2, 82.6)):
        out.append(mark(m, arts, name, h, (x, F(x) - 0.12, z), (1, 30 * x / HW**2, 0)))
    out.append(wide(m, arts, "dell_light", 25.0, (0, F(0) - 0.14, 113.3)))
    return out


D_SHAPE = [(54.6, 412), (70, 411.4), (88, 408.6), (107, 403), (125, 392), (144, 377.5), (163, 359), (180, 340), (192, 320), (199, 300), (203, 278), (204, 255), (202, 232), (197, 209), (188, 185), (176, 160), (160, 137), (141, 116), (118, 97), (92, 83), (70, 76), (54.6, 74.5)]


def shell(m):
    """Rear shell: a half round drum that also narrows to the rear, so that its flat ends show a D."""
    stations = [-1 + 2 * i / N for i in range(N + 1)]

    def w(y):
        return HW - 0.6 - 50.0 * (y - 54.6) / 150

    def z(t, q):  # follows the arched top and bottom of the bezel at the joint
        k = (1 - t * t) * max(0.0, 1 - 0) if q > 245 else (1 - t * t)
        return q + (UP if q > 245 else -9.0) * k * min(1, abs(q - 245) / 168) ** 3

    ob = geo.loft("mshell", [[geo.Vector((t * w(y), y, z(t, q))) for y, q in D_SHAPE] for t in stations], m["case"])
    geo.shade(ob, math.radians(25))
    band = [geo.Vector((x, 0, z_)) for x, z_ in outline(HW - 1.4, 74.4, 411.6, 6, UP, 9)]  # dark joint between the two mouldings
    return [ob, geo.loft("joint", [[geo.Vector((v.x, y, v.z)) for v in band] for y in (SEAM - 2, SEAM + 3)], m["black"], False, False)]


# --- the vented box behind ---------------------------------------------------
TOP0, TOP1 = (190.0, 337.0), (425.0, 317.0)  # y, z of its top edge at the sides
LEG, FLOOR = 113.0, 129.5
ARCH = 11.0


def bw(y):
    return 142.0 - (y - 198) * 0.09


def ytop(z):
    """Depth of the rear wall at height z."""
    return 380.0 + (z - LEG) * SLOPE


def ztop(y, t):
    return TOP0[1] + (TOP1[1] - TOP0[1]) * (y - TOP0[0]) / (TOP1[0] - TOP0[0]) + ARCH * (1 - t * t) * min(1, max(0, (y - 150) / 60))


TOPY = 150.0  # where the box starts, inside the drum
S0 = TOP1[0] - TOPY  # length of the top in the flat; the rear wall follows it
COLS = [(i - 19) * 5.5 for i in range(39)]


def skin_only(ob, axis, v):
    """Drop the inner face of a slotted plate, which nobody sees."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(abs(p.co[axis]) - v) < 1e-3 for p in f.verts)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def bend(ob, knots, place):
    """Give a flat plate edges at the planes `knots` ((axis, value), ...), then put every point where `place` says."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for axis, v in knots:
        co, no = [0, 0, 0], [0, 0, 0]
        co[axis], no[axis] = v, 1
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-4, plane_co=co, plane_no=no)
    for v in bm.verts:
        v.co = place(*v.co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(28))
    return ob


def fill_core(m):
    """Dark body under the slots; goes when the inside is modelled."""
    d = 4.0
    loops = []
    for t in (-1, -0.6, -0.2, 0.2, 0.6, 1):
        pts = [(190, 123.5), (ytop(123.5) - d - 1, 123.5), (425 - d - 1, ztop(425, t) - d), (190, ztop(190, t) - d)]
        loops.append([geo.Vector((t * (bw(y) - d), y, z)) for y, z in pts])
    return geo.loft("fill_core", loops, m["void"])


def hump(m, arts):
    """Top and rear are one plate, slotted in the flat and then bent; the two sides are plates of their own."""
    k = m["case"]
    rear = ztop(425, 0) - LEG  # length of the rear wall on the middle line

    def fold(x, s, d):
        """x across, s along the top and then down the rear wall, d depth under the skin."""
        t = max(-1.0, min(1.0, x / 122))
        y = TOPY + min(s, S0)
        edge = abs(x) > 141
        zt = ztop(425, t)
        if s <= S0 + 0.01:
            px, y, z = x, y - (d if s > S0 - 0.01 else 0), ztop(y, t) - d
            if s > S0 - 0.01:
                y, z = y - 0.7, z - 0.7
        else:
            z = zt - (s - S0) * (zt - LEG) / rear
            px, y = x, ytop(z) - d
        return geo.Vector((math.copysign(bw(y), x) if edge else px, y, z))

    def down(z):  # length in the flat of a height on the rear wall
        return S0 + ztop(425, 0) - z

    end = S0 + rear
    ob = geo.prism("mhump", [(-142, 0), (142, 0), (142, end), (-142, end)], "z", 0, 2.5, k)
    legs = geo.box("s", (216, 60, 20), (0, end - (FLOOR - LEG) + 30, -8), None, 0)
    geo.cut(ob, [legs], k)
    for closed in (False, True):
        cutters = []
        for i, x in enumerate(COLS):
            if closed == (10 <= i < 29):
                for a, b in ((236 - TOPY, down(228)), (down(204), down(150))):
                    cutters.append(geo.box("s", (2.4, b - a, 1.3 + 5 if closed else 12), (x, (a + b) / 2, -5), None, 0))
        geo.cut(ob, cutters, k)
    skin_only(ob, 2, 2.5)
    knots = [(1, S0 - 2), (1, S0), (1, S0 + 2), (1, 60)] + [(0, s * x) for s in (-1, 1) for x in (35.75, 68.75, 90.75, 107.25, 122)]
    out = [bend(ob, knots, fold)]
    for s in (-1, 1):
        o = [(TOPY, LEG), (ytop(LEG), LEG), (424.4, ztop(425, 1) - 0.6), (TOPY, ztop(TOPY, 1))]
        side = geo.prism("mside", o, "x", 0, 2.5, k)
        cutters = []
        for i in range(28):
            y, q = 240 + 5.85 * i, i / 27
            for (za, zb), (zc, zd) in (((304, 291), (218.5, 213)), ((203.5, 199), (125.7, 126))):
                if y < ytop(zc) - 8:
                    cutters.append(geo.box("s", (12, 2.5, za + (zb - za) * q - zc - (zd - zc) * q), (0, y, zc + (zd - zc) * q), None, 0))
        geo.cut(side, cutters, k)
        skin_only(side, 0, 2.5)
        out.append(bend(side, [], lambda d, y, z, s=s: geo.Vector((s * (bw(y) - d), y, z))))
    out.append(geo.box("mfloor", (216, 220, 2), (0, 262, 121), k, 0))
    # ribs that cross the slots, set back in the wall
    for z in (164, 177.5, 191, 240, 253, 266, 279, 292, 305):
        for s in (-1, 1):
            y = ytop(z)
            out.append(geo.prism("rib", [(y - 2.7, z - 0.9), (y - 0.9, z - 0.9), (y - 0.7, z + 0.9), (y - 2.5, z + 0.9)], "x", s * 53, s * 107, k))
    for y in range(246, 422, 13):
        pts = [(x, ztop(y, x / bw(y))) for x in [-107 + 214 * i / 5 for i in range(6)]]
        out.append(geo.prism("rib", [(x, z - 0.9) for x, z in pts] + [(x, z - 2.7) for x, z in reversed(pts)], "y", y - 0.9, y + 0.9, k))
    for z in (139, 152, 165, 178, 191, 229, 242, 255, 268, 281):
        for s in (-1, 1):
            q = min(400, ytop(z) - 5)
            a, b = bw(238), bw(q)
            p = [(s * (a - 0.9), 238), (s * (b - 0.9), q), (s * (b - 2.7), q), (s * (a - 2.7), 238)]
            out.append(geo.prism("rib", p, "z", z - 0.9, z + 0.9, k))
    out.append(fill_core(m))
    z = 216.4
    n = (0, 1, -SLOPE)
    c = geo.Vector((0, ytop(z), z)) + geo.Vector(n).normalized() * 0.15
    out.append(wide(m, arts, "dell_grey", 46.0, c, (-1, 0, 0), (0, SLOPE, 1)))
    disc = geo.cylinder("plugdisc", 3.6, 0, 0.8, "y", k, (0, 0), 20)
    out.append(geo.move(disc, (0, ytop(238) - 0.2, 238), (-math.degrees(math.atan(SLOPE)), 0, 0)))
    return out


def strip_ribs(parts):
    """Only the outer half of the ribs behind the slots can be seen: drop their ends and backs."""
    mid = geo.Vector((0, 262, 200))
    for ob in parts:
        if ob.name.split(".")[0] != "rib":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        big = sorted(bm.faces, key=lambda f: f.calc_area())
        gone = big[:2] + [max(big[2:], key=lambda f: f.normal.dot((mid - f.calc_center_median()).normalized()))]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
    return parts


STUB = (101.0, 100.0, 270.0, 60.0)  # half width, y from and to, bottom


def stub(m, arts):
    """Lower box under the vented one: vents at the sides, type label and the signal cable at the rear."""
    hw, y0, y1, z0 = STUB
    k = m["case"]
    ob = geo.box("mstub", (2 * hw, y1 - y0, 72), (0, (y0 + y1) / 2, z0), k, 1.5, 2)
    geo.cut(ob, [geo.box("s", (2 * hw - 5, y1 - y0 - 5, 80), (0, (y0 + y1) / 2, z0 + 2.5), None, 0)], k)
    geo.cut(ob, [geo.box("s", (240, 2.6, 42), (0, 262 - 5.85 * i, 67), None, 0) for i in range(22)], k)
    skin_only(ob, 0, hw - 2.5)
    out = [ob, geo.box("fill_stub", (2 * hw - 12, y1 - y0 - 12, 62), (0, (y0 + y1) / 2, z0 + 4), m["void"], 0)]
    for z in (80, 94):
        out += [geo.box("rib", (1.6, y1 - y0 - 8, 1.8), (s * (hw - 1.8), (y0 + y1) / 2, z), k, 0) for s in (-1, 1)]
    rect, asp = arts["mlabel"]
    out.append(geo.decal("mlabel", 96, 96 / asp, (-32, y1 + 0.15, 87.5), (-1, 0, 0), (0, 0, 1), m["plate"], rect))
    x, z = CABLE[0], CABLE[2]
    out.append(ports.turned("gland", [(ports.circle(7, 16), y1 - 1), (ports.circle(7, 16), y1 + 3), (ports.circle(5.2, 16), y1 + 4), (ports.circle(4.6, 16), y1 + 14), (ports.circle(3.4, 16), y1 + 14.2)], m["cable"], x, z, False, True))
    return out


CABLE = (38.0, 284.0, 88.0)  # where the signal cable leaves


def base(m):
    """Round swivel foot with its bowl."""
    k, cy = m["case"], 105.0
    prof = [(123, 0), (124, 7.5), (122.5, 9.5), (112, 13), (92, 18), (74, 22.5), (62, 25.5), (60, 27)]
    bowl = [(50, 26), (58, 31), (70, 42), (78, 55), (80, 68)]
    out = []
    for name, p, caps in (("mfoot", prof, (True, True)), ("mbowl", bowl, (False, False))):
        ob = geo.loft(name, [[geo.Vector((x, cy + y, z)) for x, y in ports.circle(r, 40)] for r, z in p], k, *caps)
        geo.shade(ob, math.radians(35))
        out.append(ob)
    return out


def monitor(m, arts):
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, MID, PICTURE, m["screen"], m["tube"], 14, 1.0, 6.0)
    return bezel(m) + controls(m, arts) + shell(m) + strip_ribs(hump(m, arts) + stub(m, arts)) + base(m) + [edge], screen


def far(k):
    """Few faces in the same outline."""
    front = geo.loft("f", [geo.xz(geo.rrect(2 * HW, 340, 7, 1, 0, 243), SEAM), geo.xz(geo.rrect(2 * HW, 340, 7, 1, 0, 243), 5), geo.xz(geo.rrect(2 * HW - 4, 336, 6, 1, 0, 243), 1)], k)
    geo.cut(front, [geo.hull("s", [(-175, -8, 126), (175, -8, 126), (175, -8, 381), (-175, -8, 381)], [(-163, 17, 132), (163, 17, 132), (163, 17, 377), (-163, 17, 377)], None)], k)
    drum = geo.loft("f", [[geo.Vector((s * (HW - 0.6 - 50.0 * (y - 54.6) / 150), y, z)) for y, z in D_SHAPE[::2] + [D_SHAPE[-1]]] for s in (-1, 1)], k)
    rear = geo.hull("f", [(-bw(150), 150, LEG), (bw(150), 150, LEG), (bw(380), 380, LEG), (-bw(380), 380, LEG)], [(-bw(150), 150, 344), (bw(150), 150, 344), (bw(425), 425, 322), (-bw(425), 425, 322)], k)
    low = geo.box("f", (202, 170, 60), (0, 185, 60), k, 0)
    foot = geo.cylinder("f", 124, 0, 11, "z", k, (0, 105), 20)
    return [front, drum, rear, low, foot, geo.cylinder("f", 72, 11, 62, "z", k, (0, 105), 12)]
