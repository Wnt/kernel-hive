"""Mouldings of the SGI O2: blue skin, dark base, lid, CD door, front buttons, side recess. Own frame: x from the middle, y 0 near the
middle of the case (rear plates at y 115), z from the desk, millimetres. Lines lifted from photos onto the fitted surface."""

import math

import geo
import numpy as np
from sgi_art import cube_paths

from machines.o2 import shape as sh
from machines.o2 import under as o2_under

WALL = 2.5
CACHE = {}
NS, NCO, NFR = 25, 6, 12
AV_X = -94.4  # plane of the side sockets
# joint of skin and base: height along the front by x, along each side by y
JOINT_F = [(-90, 40.4), (-79.6, 41.6), (-68.2, 42.9), (-56, 45.2), (-38, 46.6), (-24.7, 49), (-5.4, 51.9), (17.2, 57), (35, 60.2), (50.2, 63), (67.1, 66.8), (84.8, 71.4), (90, 72.5)]
JOINT_L = [(-125, 41.4), (-117, 41.4), (-108.3, 41.3), (-100.8, 43.1), (-93.4, 46.3), (-76.7, 52.2), (-58.1, 56.4), (-39.5, 60.1), (-21, 63.1), (-2.5, 65.6), (6, 66.8), (8.6, 66.5),
           (10.5, 64.9), (13.3, 61.8), (17.9, 58.8), (23.5, 57.4), (29, 57.5), (43.8, 59), (62.2, 60.6), (84.3, 62.2), (88.9, 62.8), (92.6, 64.2), (96.2, 67.3), (99, 70.9),
           (100.6, 73.9), (102, 75.2), (106.3, 75.6), (116, 74.6), (140, 74.4)]  # fmt: skip
JOINT_R = [(-125, 72.5), (-113, 73.4), (-97, 74.8), (-71, 79.3), (-55, 81.8), (-39, 83.9), (-22, 86), (-6, 87.7), (10, 89.2), (26, 90.3), (57, 91.7), (88, 91.4), (113, 90.5), (140, 90.5)]
LID_SIDE = [(-99.5, 64.6), (-92, 65.8), (-60, 69.6), (-24, 71.7), (0, 72.3), (26, 72.6), (57, 73), (80, 72.6), (108, 71.3)]
LID_FRONT = [(0, -108.3), (14, -109.3), (26, -109.9), (36, -109.6), (50, -106.7), (64.6, -99.5)]
DOOR = [(-61.4, 290.6), (-64.2, 282.6), (-66.2, 271.2), (-66.8, 262.6), (-65.8, 257.4), (-63.2, 254.8), (-59.6, 253.6), (-40.3, 252.2), (-20, 251.4), (0.2, 251.2), (24.6, 251.9),
        (47.5, 253.2), (57, 254), (61.4, 255.4), (63.9, 259.4), (64.2, 268), (62.8, 276.6), (60.4, 284.8), (58.6, 290.6)]  # fmt: skip
AV = [(96.1, 85.2), (95.9, 90.8), (94.5, 98), (91.7, 102.4), (87, 104.6), (62.1, 104.8), (28.8, 104.4), (25.1, 102.8), (22, 98.4), (19.8, 92), (19.3, 86), (20.1, 80.3),
      (21.9, 74.7), (24.4, 71.4), (28, 70.3), (43.8, 70.8), (62.3, 71.4), (85.5, 71.4), (89.2, 72.9), (92.9, 76.7), (95.2, 81.4)]  # fmt: skip
# where the hollow round them leaves the skin: its lower half is the lip that hangs over the base, along JOINT_L
HOLLOW = [(100.4, 74.4), (101.4, 82), (101, 92), (98.4, 101), (92, 107.4), (82, 109.6), (58, 109.6), (34, 109.2), (22, 107.6), (13.4, 102), (9, 92), (7.6, 79), (8.4, 67.4),
          (10.5, 65), (13.3, 62), (17.9, 59), (23.5, 57.7), (29, 57.8), (43.8, 59.3), (62.2, 60.9), (84.3, 62.5), (88.9, 63.1), (92.6, 64.5), (96.2, 67.6), (99, 71.2)]  # fmt: skip
SLOTS_F = [[(10.6, 42.7), (21.7, 43.1), (33.2, 44), (46.5, 45.7), (58.3, 48.1), (65.9, 51)], [(6.9, 34.9), (21.6, 35), (39.8, 36.2), (53.2, 38), (65.1, 39.8), (74.5, 41.6)],
           [(6.8, 26.6), (21.5, 26.4), (39.7, 27.2), (53.2, 28.3), (66.8, 29.5), (79.2, 30.9)], [(8.4, 17.8), (21.4, 17.5), (39.7, 17.8), (53.2, 18.4), (66.8, 19.4), (79.9, 21.1)]]  # fmt: skip
SLOTS_L = [[(80.5, 51.4), (62.2, 49.1), (43.7, 47.7), (16, 45.8), (-11.7, 43.6), (-30.2, 41.1), (-48.6, 38.4), (-67.2, 34.8), (-79.5, 32)],
           [(85, 36.6), (62.2, 34.9), (43.7, 33.8), (16, 32.2), (-11.7, 30.6), (-30.1, 29.1), (-48.6, 26.6), (-67.1, 23.3), (-76, 21.9)],
           [(87.6, 21.8), (62.2, 20.1), (43.7, 19.4), (16, 18.3), (-11.7, 17.3), (-30.1, 16.2), (-48.5, 14.7), (-72, 12.2)]]  # fmt: skip
# five on the right, where the base stands higher, from a video frame straight from the side
SLOTS_R = [[(-88.9, 55.6), (-79.4, 57.8), (-63.5, 60.9), (-44.5, 63.4), (-22.4, 65.8), (-0.3, 67.8), (18.6, 69.2), (41.9, 70.7), (63.4, 71.6), (83.5, 72)],
           [(-88.7, 43.6), (-78.5, 45.6), (-62.8, 48.5), (-44, 50.9), (-22.3, 53.3), (-0.6, 54.8), (18, 56), (41.1, 57.4), (62.4, 58.3), (84.5, 58.9)],
           [(-87, 31.7), (-77.6, 33.6), (-62.1, 36.6), (-43.6, 39.1), (-22.2, 41), (-0.8, 42.2), (17.5, 43.1), (40.4, 44.3), (61.5, 44.8), (85.6, 45.1)],
           [(-84.4, 20.2), (-76.8, 21.7), (-61.4, 24.6), (-43.2, 26.9), (-22.2, 28.5), (-1.1, 29.5), (17.1, 30.4), (39.7, 31), (60.7, 31.3), (85.8, 31.3)],
           [(-83, 11.1), (-73, 12.1), (-60.9, 13.5), (-42.8, 14.8), (-22, 15.6), (-1.2, 16.3), (16.7, 17), (39.1, 17.6), (60, 17.9), (87.4, 18.3)]]  # fmt: skip
# the crease on the left of the front: edges of the narrow bevel between two fields of the skin, height: (left x, right x)
CREASE = [(238, -41.8, -40.2), (226, -46.6, -42.8), (216, -49.1, -45), (204, -51.9, -46.8), (191.6, -54.1, -48.7), (179, -56, -50.1), (167, -57.4, -51), (154.5, -59, -52.2),
          (142, -60, -53), (129.5, -60.4, -53.4), (117, -60.6, -53.6), (104, -60.6, -53.7), (91.5, -60.4, -53.6), (79, -59.4, -53.3), (69.6, -56.9, -52.9), (60, -53.4, -52.2)]  # fmt: skip


def chaikin(p, times=2, closed=True):
    """Cut the corners of a polygon, so a traced line reads as a curve."""
    for _ in range(times):
        q = [] if closed else [p[0]]
        for a, b in zip(p, [*p[1:], p[0]] if closed else p[1:], strict=closed):
            q += [tuple(0.75 * u + 0.25 * v for u, v in zip(a, b, strict=True)), tuple(0.25 * u + 0.75 * v for u, v in zip(a, b, strict=True))]
        p = q if closed else [*q, p[-1]]
    return p


def lerp(table, v):
    return float(np.interp(v, [a for a, _b in table], [b for _a, b in table]))


def smooth(table, n):
    """Points along a table of (t, v), as a gentle curve through them."""
    if table[0][0] > table[-1][0]:
        return smooth(table[::-1], n)[::-1]
    t = [a for a, _b in table]
    q = np.linspace(t[0], t[-1], n)
    v = np.interp(np.linspace(t[0], t[-1], 160), t, [b for _a, b in table])
    v = np.convolve(np.pad(v, 7, mode="reflect", reflect_type="odd"), np.ones(15) / 15, "valid")
    return [(float(a), float(np.interp(a, np.linspace(t[0], t[-1], 160), v))) for a in q]


LEFT = chaikin(JOINT_L, 2, False)
SIDE = chaikin(AV, 1)


def joint(x, y):
    if y < -112 and abs(x) < 91:
        return lerp(JOINT_F, x)
    return lerp(LEFT if x < 0 else JOINT_R, y)


def front_y(x, z, base=False):
    """Depth of the front face at x, z."""
    half = base_ring(z, side=1 if x >= 0 else -1) if base else sh.section(sh.BODY, [z], 30, 10, 40)[0]
    f = half[half[:, 1] < -60]
    return float(np.interp(abs(x), f[::-1, 0], f[::-1, 1]))


def side_x(y, z):
    s = sh.section(sh.BODY, [z], 60, NCO, NFR)[0][NFR + NCO : NFR + NCO + 60]
    return float(np.interp(y, s[::-1, 1], s[::-1, 0]))


def base_ring(z, zs=None, inset=0.0, side=1, **kw):
    """Half outline of the base at height z: it leaves the skin at the joint, swells out and turns in under itself at the desk."""
    kw = kw or {"ns": 30, "nc": 10, "nf": 40}
    b = sh.section(sh.BODY, [z], **kw)[0]
    if zs is None:
        zs = np.array([joint(side * x, y) for x, y in b])
    zs = np.broadcast_to(np.asarray(zs, float), (len(b),))
    q = np.maximum(zs - z, 0) / (zs - sh.DESK)
    out = 0.7 + sh.spread(sh.FLARE, **kw) * q * (1 + sh.spread(sh.SWELL, **kw) * (1 - q))
    f = min(max((sh.TURN[0] - z) / (sh.TURN[0] - sh.DESK), 0.0), 1.0)
    out = out - (1 - math.sqrt(1 - f * f)) * np.interp(b[:, 1], [-110, -40], sh.TURN[1:])
    out = out - 2.4 * np.interp(b[:, 1], [102, 110], [0, 1]) * np.clip(1 - 9 * q, 0, 1)  # at the rear corners it starts a step further in
    return b + sh.normals(b) * (out - inset)[:, None]


def whole(right, left):
    """One closed ring from the right half and the mirrored left half (both (n, 3), rear middle to front middle)."""
    mir = left[::-1] * [-1, 1, 1]
    return [tuple(p) for p in np.concatenate([right, mir[1:-1]])]


def skin_rings(inset=0.0, coarse=False, z_up=0.0, rows=(8, 9), kw=None):
    kw = kw or {"ns": 11, "nc": 3, "nf": 5} if coarse else {"ns": NS, "nc": NCO, "nf": NFR}
    c = sh.section(sh.BODY, [65.0], **kw)[0]
    out = []
    for s in (1, -1):
        z0 = np.array([joint(s * x, y) for x, y in c]) + z_up
        out.append(sh.body_rings(sh.BODY, sh.TOP, z0, nz=5 if coarse else rows[0], nr=4 if coarse else rows[1], inset=inset, **kw))
    return [whole(a, b) for a, b in zip(*out, strict=True)]


def shrink(ring, k, drop=0.0):
    cy = 0.0
    return [(x * k, cy + (y - cy) * k, sh.crown(sh.TOP, x * k, cy + (y - cy) * k) - drop) for x, y, _z in ring]


def lid_outline(grow=0.0, n=9):
    side, front = smooth(LID_SIDE, n), smooth(LID_FRONT, 9)
    r = [(x, y) for x, y in front[:-1]] + [(x, y) for y, x in side]
    r = [(x + (grow if i > 7 else 0), y - (grow if i < 9 else 0) + (grow if i == len(r) - 1 else 0)) for i, (x, y) in enumerate(r)]
    r.append((0, r[-1][1] + 0.6))
    return r + [(-x, y) for x, y in r[-2:0:-1]]


def oval(cx, cz, a, b, deg=0.0, n=28):
    t = math.radians(deg)
    out = []
    for i in range(n):
        u = 2 * math.pi * i / n
        x, z = a * math.cos(u), b * math.sin(u)
        out.append((cx + x * math.cos(t) - z * math.sin(t), cz + x * math.sin(t) + z * math.cos(t)))
    return out


POWER, VOL = (-31.8, 47.9, 5.5, 4.0, 0), (35.4, 61.0, 13.0, 5.1, 13.8)
LAMP, RESET = (-50.4, 46.0, 4.7, 1.8), (-60.7, 45.2, 3.7, 1.3)  # with the half width of the wave in the skin's edge, and of the lamp or hole


def wave(x, z, r):
    """The rise in the skin's lower edge over the lamp and the reset hole."""
    e = 0.9 * r
    up = [(x + r * 1.25 * u, z - 0.6 + e * math.cos(math.pi * u / 2) ** 1.6) for u in np.linspace(1, -1, 15)]
    return [(x + r * 1.25, z - 6), *up, (x - r * 1.25, z - 6)]


def button_cuts(grow=0.7):
    p = [oval(*POWER[:2], POWER[2] + grow, POWER[3] + grow), oval(*VOL[:2], VOL[2] + grow, VOL[3] + grow, VOL[4])]
    return [geo.prism("c", q, "y", -170, -118, None) for q in p]


def skin(m):
    """The blue shell, hollow, with its openings. Returns (skin, door)."""
    a, b = skin_rings(), skin_rings(WALL, rows=(3, 3))
    loops = a + [shrink(a[-1], 0.6), shrink(a[-1], 0.1)] + [shrink(b[-1], 0.1, WALL), shrink(b[-1], 0.6, WALL)] + b[::-1]
    ob = geo.loft("skin", loops, m["blue"], closed=True)
    geo.cut(ob, [geo.prism("c", lid_outline(0.5), "z", 262, 340, None)])
    geo.cut(ob, [geo.box("c", (187.4, 60, 126.4), (-4.6, 130, 20), None, 0)])  # below the power supply: right across
    geo.cut(ob, [geo.box("c", (170.0, 60, 105), (4.0, 130, 137.6), None, 0)])
    rim = [(y, z + 0.4 if z > 76 else z - 4) for y, z in hollow_rings(1)[0]]
    geo.cut(ob, [geo.prism("c", rim, "x", -140, -86, None)])
    geo.cut(ob, button_cuts() + [geo.prism("c", wave(*q[:3]), "y", -170, -118, None) for q in (LAMP, RESET)])

    def door(k):  # its joint, drawn out by k
        return [(x + math.copysign(k, x), z - k * max(0.0, min(1.0, (275 - z) / 18))) for x, z in [*chaikin(DOOR, 1, False), (58.6, 330), (-61.4, 330)]]

    ob, lid = geo.part(ob, geo.prism("c", door(0.0), "y", -170, -97, None))
    geo.cut(ob, [geo.prism("c", door(0.8), "y", -170, -97, None)])
    ej = oval(44.9, 260.8, 5.6, 3.9)
    geo.cut(lid, [geo.prism("c", ej, "y", -160, -110, None), geo.cylinder("c", 0.7, -160, -110, "y", None, (58.2, 260.7), 10)], m["void"])
    # finger dip under the lid's edge: behind the door's straight upper edge the blue sinks away in a crescent
    geo.cut(lid, [geo.prism("c", [(-30, -110.0), (30, -110.0), (30, -96), (-30, -96)], "z", 262, 340, None)])
    dip = [[geo.Vector((x, y, roof(x, y) - d)) for x in np.linspace(-29.8, 29.8, 9)] for y, d in ((-109.75, 0.6), (-107.5, 1.0), (-106.4, 1.2))]
    dip = geo.loft("fingerdip", [a + [geo.Vector((p.x, p.y, p.z - 0.6)) for p in reversed(a)] for a in dip], m["blue"])
    b = [lid, dip, dome("eject", 44.9, 260.8, 5.0, 3.35, 0, 0.5, m["blue"], False)]
    follow(lid)
    # the joint is a shallow groove in the body's own colour: its floor goes out with the door
    rim = []
    for k in (0.74, -0.5):
        at = [whole_skin()(geo.Vector((x, front_y(x, z), z))) for x, z in door(k)[1:-2]]
        rim.append([p - v * 0.7 for p, v, _d in at])
    b.insert(0, geo.loft("doorgroove", [[*a, *b[::-1]] for a, b in [rim]] + [[geo.Vector((p.x, p.y + 0.6, p.z)) for p in [*rim[0], *rim[1][::-1]]]], m["blue"], True, False))
    for o, name in zip(b, ("tray_cd", "tray_cd", "tray_cd", "button_cd"), strict=True):
        o["control"] = name  # see live.py
    return crease(ob), b


def whole_skin():
    """The uncut outer surface, finely divided: a function that gives the nearest point's place, normal and distance."""
    if "whole" in CACHE:
        return CACHE["whole"]
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc

    r = skin_rings(rows=(14, 16), kw={"ns": 60, "nc": 14, "nf": 24})
    r = [[tuple(p) for p in q] for q in r]
    r += [shrink(r[-1], k) for k in (0.9, 0.8, 0.65, 0.5, 0.35, 0.2, 0.05)]
    n = len(r[0])
    pts = [geo.Vector(p) for q in r for p in q]
    quads = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(r) - 1) for j in range(n)]
    nor = [geo.Vector() for _ in pts]
    for q in quads:
        f = (pts[q[2]] - pts[q[0]]).cross(pts[q[3]] - pts[q[1]])
        if f.dot((pts[q[0]] + pts[q[2]]) / 2 - geo.Vector((0, 0, 150))) < 0:
            f = -f
        for i in q:
            nor[i] = nor[i] + f
    tris = [t for a, b, c, d in quads for t in ((a, b, c), (a, c, d))]
    nor = [v.normalized() for v in nor]
    tree = BVHTree.FromPolygons(pts, tris)

    def near(p):
        at, _n, i, d = tree.find_nearest(p)
        w = poly_3d_calc([pts[v] for v in tris[i]], at)
        return at, sum((nor[t] * k for t, k in zip(tris[i], w, strict=True)), geo.Vector()).normalized(), d

    CACHE["whole"] = near
    return near


def follow(ob):
    """Give what is left of the outer surface the normals of the whole, uncut one: the cuts leave long thin faces that catch the light."""
    near = whole_skin()
    me = ob.data
    out = [geo.Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        new = {}
        for li in p.loop_indices:
            _at, v, d = near(me.vertices[me.loops[li].vertex_index].co)
            if d > 1.2 or v.dot(p.normal) < 0.6:
                break
            new[li] = v
        if len(new) == len(p.loop_indices):
            for li, v in new.items():
                out[li] = v
    me.shade_smooth()  # a flat face would keep its own normal
    me.normals_split_custom_set(out)
    if geo.ROUND not in ob.vertex_groups:  # build.py weighs the normals of all but the cords: spare these too
        ob.vertex_groups.new(name=geo.ROUND).add(range(len(me.vertices)), 1.0, "REPLACE")


def dome(name, cx, cz, a, b, deg, high, mat, base=True, n=28):
    """Oval button that follows the front, crowned by `high`."""
    loops = []
    for k, d in ((1.0, 5.0), (1.0, 0.5), (0.94, 0.0), (0.8, -0.45 * high), (0.55, -0.8 * high), (0.2, -high)):
        loops.append([geo.Vector((x, front_y(x, z, base) + d, z)) for x, z in oval(cx, cz, a * k, b * k, deg, n)])
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(50))
    return ob


def hollow_rings(n, k=38):
    """The rim of the hollow on the skin and its mouth on the socket plate, as two rings of k points that face each other."""
    out = []
    for ring in (chaikin(HOLLOW, 1), chaikin(AV, 1)):
        a = [(math.atan2((z - 84) * 2.6, y - 57), y, z) for y, z in ring]
        a.sort()
        t = [q[0] for q in a]
        a = [(t[-1] - 2 * math.pi, *a[-1][1:]), *a, (t[0] + 2 * math.pi, *a[0][1:])]
        u = np.linspace(-math.pi, math.pi, k, endpoint=False)
        out.append(list(zip(np.interp(u, [q[0] for q in a], [q[1] for q in a]), np.interp(u, [q[0] for q in a], [q[2] for q in a]), strict=True)))
    return out


def scoop(m):
    """The hollow: skin that sinks softly in to the socket plate above and beside it, and rolls over a thick round lip below."""
    outer, inner = hollow_rings(2)
    loops = []
    for f in (-0.06, 0.0, 0.14, 0.32, 0.5, 0.68, 0.86, 1.0):
        ring = []
        for (y0, z0), (y1, z1) in zip(outer, inner, strict=True):
            low = min(max((77 - z0) / 9, 0), 1)  # 1 along the lip, 0 round the rest
            low = low * low * (3 - 2 * low)
            g = max(f, 0)
            e = g if f > 0 else 4 * f * (1 - low)  # behind the skin's edge, but for the lip, which hangs free
            y, z = y0 + (y1 - y0) * e, z0 + (z1 - z0) * e
            x = -side_x(y, max(z, 42))
            soft = x + (AV_X - 0.2 - x) * g**2.1  # leaves the skin flush
            lip = x + 0.9 - 3.1 * math.sin(math.pi * min(g / 0.72, 1) * 0.5) if g < 0.72 else x - 2.2 + (AV_X + 2.0 - x) * (1 - math.sqrt(max(0.0, 1 - ((g - 0.72) / 0.28) ** 2)))
            back = 2.6 * low + 0.15 * (1 - low) if f < 0 else 0
            ring.append(geo.Vector((soft + (lip - soft) * low + back, y, z)))
        loops.append(ring)
    loops.append([geo.Vector((AV_X + 1.5, y, z)) for y, z in inner])
    ob = geo.loft("scoop", loops, m["blue"], False, False)
    geo.shade(ob, math.radians(60))
    return ob


def crease_at(z):
    """The crease at height z: the band's left and right edge and how far the right one stands out."""
    zs, a, b = zip(*sorted(CREASE), strict=True)
    n = len(zs)
    high = [0.5 * max(0.0, math.sin(math.pi * i / (n - 1))) ** 0.6 for i in range(n)]  # ESTIMATE: no photo shows its depth
    return tuple(float(np.interp(z, zs, q)) for q in (a, b, high))


def crease(ob):
    """Mould the long soft crease into the skin: a narrow bevel whose right edge stands out a little and runs out at both ends."""
    import bmesh

    line = [(a, z) for z, a, _b in CREASE] + [(b, z) for z, _a, b in reversed(CREASE)]
    ob, band = geo.part(ob, geo.prism("c", line, "y", -170, -120, None))
    out = []
    for o in (ob, band):  # the cut goes through the wall: only its line on the outside is wanted
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()

        def inside(p, slack):
            a, b, _h = crease_at(p.z)
            return CREASE[-1][0] - 0.1 < p.z < CREASE[0][0] + 0.1 and a - slack < p.x < b + slack and p.y < -100

        walls = [f for f in bm.faces if abs(f.normal.y) < 0.6 and inside(f.calc_center_median(), 0.3)]
        if o is band:
            walls += [f for f in bm.faces if f.normal.y > 0.6]
        bmesh.ops.delete(bm, geom=walls, context="FACES")
        for v in bm.verts:
            a, b, h = crease_at(v.co.z)
            if inside(v.co, 0.05) and v.co.y < front_y(v.co.x, v.co.z) + 0.6 and abs(v.co.x - b) < 0.1:
                v.co.y -= h
        bm.to_mesh(o.data)
        bm.free()
        follow(o)
        out.append(o)
    me = out[1].data
    nor = []
    for li in range(len(me.loops)):
        p = me.vertices[me.loops[li].vertex_index].co
        a, b, h = crease_at(p.z)
        nor.append((geo.Vector(me.corner_normals[li].vector) + geo.Vector((-h / (b - a), 0, 0))).normalized())
    me.normals_split_custom_set(nor)
    return out


def roof(x, y):
    """Height of the finished top at x, y: the crown, lower where the edge has begun to round."""
    t, kw = sh.TOP, {"ns": 60, "nc": 12, "nf": 60}
    c = sh.section(sh.BODY, [250.0], **kw)[0]
    rad = sh.edge_radius(t, sh.normals(c))
    top = sh.crown(t, c[:, 0], c[:, 1]) - rad
    best = sh.crown(t, x, y)
    fs, ys = np.linspace(0, np.pi / 2, 16), []
    for f in fs:
        w = sh.section(sh.BODY, top, ins=[t[k] * (1 - np.cos(f)) for k in ("rs", "rr", "rf")], **kw)[np.arange(len(c)), np.arange(len(c))]
        g = w[-72:][::-1]
        ys.append((float(np.interp(abs(x), g[:, 0], g[:, 1])), float(np.interp(abs(x), g[:, 0], rad[-72:][::-1]))))
    if y < ys[-1][0]:
        f = float(np.interp(y, [a for a, _b in ys], fs))
        q = float(np.interp(y, [a for a, _b in ys], [b for _a, b in ys]))
        best = sh.crown(t, x, y) - q + q * math.sin(f)
    return best


def lid(m):
    """Dark top plate with a pale bead along both sides."""
    o = lid_outline(-0.2)
    rows = []
    for k, d in ((1.0, 2.6), (1.0, 0.7), (0.992, 0.1), (0.94, 0.0), (0.85, 0.0), (0.6, 0.0), (0.3, 0.0), (0.0004, 0.0)):
        rows.append([geo.Vector((x * k, y * k, roof(x * k, y * k) - d + 0.2)) for x, y in o])
    under = [[geo.Vector((v.x, v.y, v.z - WALL)) for v in r] for r in (rows[7], rows[5], rows[3])]
    ob = geo.loft("lid", rows + under, m["lid"], closed=True)
    out = [ob]
    for s in (-1, 1):
        pts = [(s * (x + 0.35), y, roof(x, y) + 0.05) for y, x in smooth(LID_SIDE, 12)]
        out.append(geo.tube("bead", pts, 0.75, m["bead"], 5, 2))
    return out


def base(m, arts):
    """Dark plinth: walls, floor and the tray behind the modules."""
    kw = {"ns": NS, "nc": NCO, "nf": NFR}
    c = sh.section(sh.BODY, [65.0], **kw)[0]
    half = {}
    for s in (1, -1):
        zs = np.array([joint(s * x, y) - (0.7 if y < 90 else -0.4) for x, y in c])  # closed at the rear corners, where one would see through
        rows = []
        for inset in (0.0, WALL):
            levels = [None, 0.02, 0.08, 0.17, 0.3, 0.5, 0.72, 0.88, 1.0] if not inset else [None, 1.0]
            for u in levels:
                z = np.full(len(c), 3.0) if u is None else 3.4 + (zs - 3.4) * u
                k = inset + (2.0 if u is None else 0.0)
                ring = np.array([base_point(i, zz, zs, k, kw) for i, zz in enumerate(z)])
                rows.append(np.column_stack([ring, z]))
        half[s] = rows
    r = [whole(a, b) for a, b in zip(half[1], half[-1], strict=True)]
    ob = geo.loft("base", r[:9] + r[9:][::-1], m["base"], closed=True)
    geo.cut(ob, [geo.box("c", (187.0, 60, 140), (-4.7, 129, 9.5), None, 0)])
    geo.cut(ob, button_cuts())
    for q in (LAMP, RESET):
        geo.cut(ob, [geo.prism("c", dish_outline(*q[:3], 0.97), "y", -170, -118, None)])
    cuts = [geo.prism("c", sliver(q, 3.6), "y", -165, -110, None) for q in SLOTS_F]
    cuts += [geo.prism("c", sliver(q, 3.3), "x", -130, -80, None) for q in SLOTS_L]
    cuts += [geo.prism("c", sliver(q, 3.4), "x", 80, 130, None) for q in SLOTS_R]
    geo.cut(ob, cuts)
    edge = whole(*[np.column_stack([base_ring(3.4, 60.0, 2.2, **kw), np.zeros(len(c))])] * 2)[::2]
    under, holes = o2_under.build(m, arts, [geo.Vector(p) for p in edge])
    floor = geo.loft("floorplate", [[geo.Vector((x, y, z)) for x, y, _ in edge] for z in (o2_under.FLOOR, 6.0)], m["base"])
    geo.cut(floor, holes, m["void"])
    return [ob, floor, *under]


def base_point(i, z, zs, inset, kw):
    key = (round(float(z), 2), inset, round(float(zs[i]), 2))
    if key not in CACHE:
        CACHE[key] = base_ring(float(z), float(zs[i]), inset, **kw)
    return CACHE[key][i]


def sliver(line, h):
    """Long slot that runs to a point at both ends, round a line of (along, z)."""
    p = smooth(line, 10)
    n = len(p) - 1
    up = [(a, z + 0.12 + h / 2 * math.sin(math.pi * (0.02 + 0.96 * i / n)) ** 0.7) for i, (a, z) in enumerate(p)]
    dn = [(a, z - 0.12 - h / 2 * math.sin(math.pi * (0.02 + 0.96 * i / n)) ** 0.7) for i, (a, z) in enumerate(p)]
    return up + dn[::-1]


def slot_backs(m):
    """Black skin 5 mm behind the slots and the joint, so the hollow case does not show through."""
    kw = {"ns": 15, "nc": 4, "nf": 7}
    c = sh.section(sh.BODY, [65.0], **kw)[0]
    rows = []
    for z in (8.0, 24.0, 46.0, 100.0):
        r = np.column_stack([base_ring(z, 50.0, 7.0, **kw) if z < 40 else c - sh.normals(c) * 6.5, np.full(len(c), z)])
        r = r[r[:, 1] < 104]
        left = r[::-1] * [-1, 1, 1]
        left[:, 2] = np.where(left[:, 1] > 10, np.minimum(left[:, 2], 58), left[:, 2])  # clear of the side sockets
        rows.append([geo.Vector(p) for p in np.concatenate([r, left[1:]])])
    n = min(map(len, rows))
    ob = geo.loft("fill_slots", [r[:n] for r in rows], m["void"], False, False)
    return [ob]


def buttons(m, arts):
    out = [dome("power", *POWER[:4], 0, 1.5, m["blue"])]
    v = dome("volume", *VOL, 1.5, m["blue"], n=26)
    geo.cut(v, [geo.box("c", (0.8, 14, 24), (35.4, -143, 54), None, 0)], m["void"])
    out.append(v)
    out += dimple(m, "lamp", LAMP, "lens") + dimple(m, "reset", RESET, "void")
    for n, x, z, h in (("power", POWER[0], POWER[1], 3.9), ("down", 28.6, 58.9, 4.2), ("up", 42.2, 62.6, 4.2)):
        out.append(on_front(m, arts, n, x, z, h, Skin(out[:2]), 0.1, 3, 3))
    return out


def dish_outline(x, z, r, k=1.0):
    """Edge of a dimple: the wave above, a flat curve below."""
    w = [((a - x) * 0.93 + x, b - 0.35) for a, b in wave(x, z, r)[1:-1]]
    w += [(x - r * 1.12, z - 2.6), (x - r * 0.62, z - 3.7), (x, z - 4.0), (x + r * 0.62, z - 3.7), (x + r * 1.12, z - 2.6)]
    return [(x + (a - x) * k, z - 1 + (b - z + 1) * k) for a, b in w]


def dimple(m, name, at, mat):
    """Tongue of the base that fills the wave in the skin's edge, with a soft dish round the lamp or the hole in it."""
    x, z, r, hole = at
    w = dish_outline(x, z, r)
    loops = []
    for k, d in ((1.0, 2.6), (1.0, 0.0), (0.84, 0.0), (0.62, 0.15), (0.44, 0.65)):
        ring = []
        for i, (a, b) in enumerate(w):
            t = math.atan2(b - z, a - x)
            u = 1 - (1 - k) / 0.56 * 1.0
            c, e = x + hole * math.cos(t), z + hole * math.sin(t)
            p, q = c + (a - c) * max(u, 0), e + (b - e) * max(u, 0)
            ring.append(geo.Vector((p, front_y(p, q, True) + d, q)))
        loops.append(ring)
    ob = geo.loft(name + "_dish", loops, m["base"], False, False)
    geo.shade(ob, math.radians(60))
    y = front_y(x, z, True)
    pin = geo.cylinder(name, hole * 1.04, y + (0.35 if mat == "lens" else 0.8), y + 4, "y", m[mat], (x, z), 14, 0.5 if mat == "lens" else 0)
    if name == "lamp":
        pin["control"] = "lamp_power"
    return [ob, pin]


class Skin:
    """Finds the finished surface by rays, so a print lies on the mesh itself."""

    def __init__(self, obs):
        from mathutils.bvhtree import BVHTree

        v, f = [], []
        for ob in obs:
            n = len(v)
            v += [p.co.copy() for p in ob.data.vertices]
            f += [[n + i for i in p.vertices] for p in ob.data.polygons]
        self.tree = BVHTree.FromPolygons(v, f)

    def front(self, x, z):
        return self.tree.ray_cast(geo.Vector((x, -400, z)), geo.Vector((0, 1, 0)))[0].y

    def left(self, y, z):
        at = self.tree.ray_cast(geo.Vector((-400, y, z)), geo.Vector((1, 0, 0)))[0]
        return at.x if at else -side_x(y, z)


def on_front(m, arts, name, x, z, h, on, lift=0.12, nu=14, nv=4):
    rect, asp = arts[name]
    w = h * asp

    def at(u, v):
        px, pz = x + u * w, z + v * h
        return (px, on.front(px, pz) - lift, pz)

    return geo.wrap_decal("d_" + name, at, m["decal"], rect, nu, nv)


def badge(m, arts, plinth):
    """Oval 34.3 x 15.4 mm over the foot of the front."""
    on, (rect, _asp) = Skin(plinth[:1]), arts["badge"]

    def at(u, v):
        x, z = -50.9 + u * 35.3, 24.9 + v * 17.3
        return (x, on.front(x, z) - 0.12, z)

    return geo.wrap_decal("d_badge", at, m["decal"], rect, 16, 10)


def bent_tube(p, r, bend, n=8):
    """Rings of a round tube along a flat path (x, z): each corner is a bend of its own radius, each end is rounded off."""
    p = [np.array(q, float) for q in p]
    u = [(b - a) / np.linalg.norm(b - a) for a, b in zip(p, p[1:], strict=False)]
    at = [(p[0] - u[0] * r * 0.5, u[0], 0.5), (p[0], u[0], 1.0)]
    for i in range(1, len(p) - 1):
        a, b = u[i - 1], u[i]
        turn = math.atan2(a[0] * b[1] - a[1] * b[0], float(a @ b))
        back = min(bend * math.tan(abs(turn) / 2), 2.0)
        rad, k = back / math.tan(abs(turn) / 2), max(1, round(abs(turn) / 0.7))
        side = np.array([-a[1], a[0]]) * math.copysign(1, turn)
        mid = p[i] - a * back + side * rad
        for j in range(k + 1):
            f = abs(turn) * j / k
            at.append((mid - side * rad * math.cos(f) + a * rad * math.sin(f), a * math.cos(f) + side * math.sin(f), 1.0))
    at += [(p[-1], u[-1], 1.0), (p[-1] + u[-1] * r * 0.5, u[-1], 0.5)]
    out = []
    for c, d, k in at:
        t = [math.tau * (i + 0.5) / n for i in range(n)]
        out.append([(c[0] - d[1] * r * k * math.cos(q), r * k * math.sin(q), c[1] + d[0] * r * k * math.cos(q)) for q in t])
    return out


def marks(m, arts, shell):
    out = [on_front(m, arts, "word", -1.8, 212.5, 190 / 25, Skin(shell[:1]))]
    import bmesh

    paths = cube_paths(1.0)
    hi = max(z for p in paths for _x, z in p)
    r = 0.95
    k = (8.35 - r) / hi
    for p in paths:  # round tubes with round corners and ends; the bars towards the middle lie lower
        rings = []
        for ring in bent_tube([(x * k - 1.9, z * k + 228.4) for x, z in p], r, 0.2):
            d = min(math.hypot(sum(q[0] for q in ring) / 8 + 1.9, sum(q[2] for q in ring) / 8 - 228.4) / 8.35 / 0.8, 1)
            rings.append([geo.Vector((x, y + front_y(x, z) - 0.55 + 0.6 * (1 - d), z)) for x, y, z in ring])
        ob = geo.loft("cube", rings, m["chrome"])
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.y > front_y(v.co.x, v.co.z) + 0.1 for v in f.verts)], context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
        geo.shade(ob, math.radians(80))
        out.append(ob)
    return out


def far(m):
    r = skin_rings(coarse=True, z_up=-2.5)  # reaches down behind the base's edge
    skin_ = geo.loft("f", r + [shrink(r[-1], 0.55), shrink(r[-1], 0.05)], m["blue"], False, True)
    kw = {"ns": 11, "nc": 3, "nf": 5}
    c = sh.section(sh.BODY, [65.0], **kw)[0]
    rows = []
    for u in (0.0, 0.35, 0.7, 1.0):
        h = []
        for s in (1, -1):
            zs = np.array([joint(s * x, y) for x, y in c])
            z = 0.5 + (zs - 0.5) * u
            h.append(np.column_stack([[base_ring(float(a), float(b), 0.0, **kw)[i] for i, (a, b) in enumerate(zip(z, zs, strict=True))], z]))
        rows.append(whole(*h))
    b = geo.loft("f", rows, m["base"], True, False)
    return [skin_, b]
