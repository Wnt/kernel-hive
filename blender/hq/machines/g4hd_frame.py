"""Steel of the opened Power Mac G4 (FW 800): frame, far wall, shelf of the optical carrier, hinge, inside of the door with
the frame of the slots and the holder of the AirPort card. Places: g4hd_layout.py; sources: g4hd.sources.md, "Inside".
"""

import math

import geo

from machines import g4_case as g4c
from machines import g4hd_layout as lay
from machines import g4hd_rear as rear
from machines.g4_units import neg, tray
from machines.g4hd_board import UNIT, X, Y, Z, Kit
from machines.g4hd_units import _circle, disk_ribbon, front_wiring, screw

DOWN = (0, 0, -1)


def thin_edge(ob):
    """Thin the edge of the door's rear moulding from inside along the joint: it swings out over the fixed moulding."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    path = [(UNIT[0] - u, z) for u, z in rear.JOINT[:6]]
    runs = []
    for (x0, z0), (x1, z1) in zip(path, path[1:], strict=False):
        n = geo.Vector((z1 - z0, 0, x0 - x1)).normalized()
        runs.append((geo.Vector((x0, 0, z0)), geo.Vector((x1, 0, z1)), n))
    for a, b, n in runs:
        if (b - a).length > 40:
            n = n if n.dot(geo.Vector((UNIT[0] + 40, 0, 190)) - a) > 0 else -n
            for d in (14.0, 16.0):
                geo.bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=a + n * d, plane_no=n)
    for v in bm.verts:
        p = geo.Vector((v.co.x, 0, v.co.z))
        far = min(
            (p - a - (b - a) * max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared))).length for a, b, _ in runs
        )
        y = rear.surf(UNIT[0] - v.co.x, v.co.z) + UNIT[1]
        if far < 14.1 and 1.5 < y - v.co.y < 12:
            v.co.y = y - 0.6
    bm.to_mesh(ob.data)
    bm.free()


def frame(s):
    """Folded frame round the side opening. No upright at the rear: slots and ports swing out with the door there."""
    a, b, c = (g4c._ring(-h, h, z0, z1, 34) for h, z0, z1 in ((176, 42, 388), (167, 44.5, 376), (164, 45.5, 373)))
    ring = geo.loft("c_frame", [geo.yz(a, 72.0), geo.yz(a, 79.6), geo.yz(b, 79.6), geo.yz(c, 78.0), geo.yz(c, 60.0), geo.yz([(y * 1.004, z) for y, z in c], 59.6)], s, False, False)  # fmt: skip
    bm = geo.bmesh.new()
    bm.from_mesh(ring.data)
    gone = [f for f in bm.faces if f.calc_center_median().y > 120]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ring.data)
    bm.free()
    cuts = [geo.box("s", (30, 9, 22), (76, y, 364), None, 0) for y in (-26, 26)]  # notches for the latch hooks
    cuts += [geo.box("s", (9, 14, 7), (79, y, 378.5), None, 0) for y in (-92, -60, 60, 92)]
    geo.cut(ring, cuts)
    return ring


def chassis(m, arts):
    s = m["zinc"]
    out = [frame(s)]
    shelf = geo.prism("c_shelf", [(-86, -159), (74, -159), (74, -18), (-86, -18)], "z", 161.6, 162.6, s)
    out += [
        shelf,
        geo.box("c_lip", (1.0, 141, 9), (73.5, -88.5, 152.6), s, 0),
        geo.box("c_lip", (150, 1.0, 9), (-8, -18.5, 152.6), s, 0),
    ]
    for y in (-152, -32):  # stays that carry the shelf
        for x in (-80, 54 if y < -100 else 46):
            out.append(geo.box("c_post", (10, 1.2, 113), (x, y, 39.6), s, 0))
            if y > -100:
                continue
            out.append(geo.box("c_post", (1.2, 5, 113), (x + (5 if x > 0 else -5), y - 2.6, 39.6), s, 0))
    for o in out:
        geo.move(o, UNIT)
    k = Kit(arts)
    # fields of holes: far wall between the shelf and the power supply, shelf, lower front, rear behind the disks
    k.pic("speck", (-87.9, 10, 205), Y, Z, 110, 66)
    k.pic("speck", (-89.1, 10, 205), neg(Y), Z, 110, 66)
    for up, z in ((1, 162.65), (-1, 161.55)):
        k.pic("speck", (-6, -96, z), Y, neg(X) if up > 0 else X, 84, 66)
    k.pic("speck", (0, -159.9, 110), neg(X), Z, 118, 62)
    k.pic("speck", (0, -162.1, 110), X, Z, 118, 62)
    k.pic("hex", (-60, 182.6, 166), Z, neg(X), 150, 56)
    # flange behind the sawn joint of the rear moulding: the edge one sees beside the open door
    path = [(82.0, 356.4), *[(-u, z) for u, z in rear.JOINT[1:-1]], (82.0, 80.0)]
    rows = []
    for i, (x, z) in enumerate(path):
        (xa, za), (xb, zb) = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = math.hypot(xb - xa, zb - za)
        nx, nz = (zb - za) / d, -(xb - xa) / d
        if i in (0, len(path) - 1):
            nx, nz = 0.0, 1.0
        if nx * (x - 40) + nz * (z - 220) < 0:  # always away from the middle of the door
            nx, nz = -nx, -nz
        rows.append([(x + nx * e, z + nz * e) for e in (2.6, 11.0)])
    k.at()

    def pt(q, d):
        return tuple(rear.on(-q[0], q[1], -d))

    ids = [k._add([pt(r[1], 5.0), pt(r[0], 5.0), pt(r[0], 20.0)]) for r in rows]
    for a, b in zip(ids, ids[1:], strict=False):
        for j in (0, 1):
            k.poly([a + j, a + j + 1, b + j + 1, b + j], "steelgrey")
            k.poly([b + j, b + j + 1, a + j + 1, a + j], "steelgrey")
    for y in (-120, -60, 0, 60, 120):
        screw(k, (79.7, y, 382), Y, Z, 2.4, 0.9)
    for z in (110, 210, 310):
        screw(k, (79.7, -171, z), Y, Z, 2.4, 0.9)
    # pegs of the rear carrier, stop of the power supply
    for y in (60, 132):
        k.block(-88, -87, y - 5, y + 5, 150, 164, "shade")
    return [*out, k.make("bits_chassis", m["inside"]), *disk_ribbon(m, arts), *front_wiring(m, arts)]


def hinge(m, arts):
    out = g4c.hinge(m, arts)
    for o in out:
        geo.move(o, [a - b for a, b in zip(UNIT, g4c.UNIT, strict=True)])
    return out


def door_inside(m, arts):
    """Galvanised sheet of the door: folded edges, posts for the board, latch hooks, slot frame, filter of the modem."""
    s = m["zinc"]
    k = Kit(arts)
    k.at()
    x = 89.9
    # leaf of the hinge up to the sheet
    ax, az = lay.HINGE
    for lift in (0.0, 0.8):
        rows = [k._add([(p + lift, y, z) for y in (-130, 0, 130)]) for p, z in ((ax + 0.7, az + 1.6), (ax + 2.0, 46.0), (ax + 5.4, 54.0), (x - 0.4, 68.0))]  # fmt: skip
        for r0, r1 in zip(rows, rows[1:], strict=False):
            for i in (0, 1):
                q = [r0 + i, r0 + i + 1, r1 + i + 1, r1 + i]
                k.poly(q if lift else q[::-1], "steelgrey")
    for y in range(-110, 120, 44):
        screw(k, (87.0, y, 60.0), Y, DOWN, 2.4, 1.2)
    # fields of holes in the free corners
    for y, z, w, h in ((-140, 118, 50, 66), (-146, 300, 34, 60)):
        k.pic("speck", (x - 0.15, y, z), Z, Y, h, w)
    # posts under the board
    for px, py in lay.STUDS:
        y, z = lay.at(px, py)
        k.axes((x, y, z), Y, DOWN).tube([(3.4, 0), (3.4, x - lay.FACE - lay.THICK - 0.1)], "plate", "z", 6)
    for y, z in lay.HOLES:
        k.axes((x, y, z), Y, DOWN).tube([(3.0, 0), (3.0, x - lay.FACE - lay.THICK - 0.1)], "plate", "z", 8)
    # edge at the latch: tabs, wire loops, the two hooks that catch in the frame
    for i in range(6):
        k.block(80.6, 90, -138 + 47 * i, -106 + 47 * i, 364.6, 365.6, "steelgrey")
    for y in (-92, 92):
        k.lead([(x, y - 7, 362), (x - 6, y - 7, 362), (x - 8.6, y, 362), (x - 6, y + 7, 362), (x, y + 7, 362)], 1.1, "plate", 6, 3)  # fmt: skip
    for y in (-26, 26):
        k.block(74, 90, y - 3.0, y + 3.0, 360.0, 363, "steelgrey", 0.4)
        k.block(73, 77.4, y - 3.0, y + 3.0, 360.0, 368.0, "steelgrey", 0.4)
    for y in (-11, 11):
        screw(k, (x, y, 352), Y, DOWN, 3.6, 2.2)
    # frame of the slots: end plates, posts between the covers, bent rail for the screws, holes in the covers
    for z in (249.6, 353.2):
        k.block(-15.6, x, 158.0, 170.0, z, z + 1.0, "steelgrey")
    for i in range(4):
        z = 262.4 + 20.32 * (i + 1)
        k.pic("slotholes", (43.6, 163.85, z), X, Z, 86, 15.6)
        k.block(0, x, 162.6, 164.0, z - 10.6, z - 9.8, "steelgrey")
    k.block(84, x, 160.0, 164.0, 250, 354, "steelgrey")
    # sheet over the ports with its hexagon of holes; dark foam strip under it
    k.pic("hex", (8, 182.4, 166), Z, neg(X), 150, 70)
    k.block(59.0, 61.0, 176.0, 183.0, 92.0, 246.0, "steelgrey")
    k.block(-30, 88, 171.0, 183.4, 247.0, 248.4, "steelgrey")
    k.block(-30.4, -29.4, 172.0, 183.4, 92.0, 247.0, "steelgrey")
    for z in range(104, 246, 26):
        k.axes((-30.5, 178, z), Y, DOWN).box(4.4, 4.4, 0.1, "black")
    # filter box behind the modem's jack, its lead along the door
    k.block(40.0, 59.0, 172.6, 182.0, 116.0, 152.0, "plate", 0.3)
    k.pic("tab", (39.9, 177.4, 134), DOWN, Y, 24, 7.8)
    lead = [(50, 178, 152), (54, 174, 170), (56, 172, 194), (68, 169.4, 208), (87, 168.6, 220), (87.6, 158, 246), (87.6, 60, 249.6), (87.6, -60, 249.6), (86, -101, 262), (82, -106, 270)]  # fmt: skip
    k.lead(lead, 1.1, "wblack", 5, 4)
    return [k.make("bits_door", m["inside"]), *airport_holder(m, arts, s)]


def airport_holder(m, arts, s):
    """Upright bracket with four openings that guides long cards, and the tray of an AirPort card. No card was fitted."""
    y, z0, z1 = -158.6, 275.0, 352.0
    pts = [(89, z0), (47, z0), (44, z0 + 4), (44, z1 - 12), (50, z1 - 4), (89, z1)]
    plate = geo.prism("bracket", pts, "y", y, y + 1.0, s)
    cuts = [geo.prism("s", [(58 + a, z0 + 13 + 17 * i + b) for a, b in geo.rrect(20, 11, 5.4, 4)], "y", y - 5, y + 5, None) for i in range(4)]  # fmt: skip
    cuts.append(geo.prism("s", [(78 + a, 312 + b) for a, b in geo.rrect(9, 50, 1, 2)], "y", y - 5, y + 5, None))
    geo.cut(plate, cuts)
    out = [plate, geo.box("bracket", (1.0, 9, z1 - z0 - 20), (44.4, y + 4.6, z0 + 5), s, 0), geo.box("bracket", (1.0, 18, z1 - z0), (89.2, y + 9, z0), s, 0)]  # fmt: skip
    for o in out:
        geo.move(o, UNIT)
    k = Kit(arts)
    tray(k, 74, 83, -155, -147.4, 280, 340, "steelgrey", ("-y",))
    for z in (296, 324):
        k.block(73.7, 74, -154, -149, z - 9, z + 9, "shade")
        k.block(73.4, 73.8, -153, -150, z - 5, z + 5, "steelgrey")
    k.lead([(84, -156, 344), (84, -150, 349), (85, -138, 338), (87, -122, 300), (87.6, -112, 262), (84, -128, 246)], 1.0, "wwhite", 5, 4)  # fmt: skip
    return [*out, k.make("bits_airport", m["inside"])]


def front_back(m, arts):
    """Back of the front panel: a sheet behind its openings with moulded ribs and the four catches."""
    k = Kit(arts)
    k.block(-79, 79, -178.0, -177.0, 158, 276, "steelgrey")
    for s in (-1, 1):
        for z in (168, 250):
            k.block(s * 62 - 5, s * 62 + 5, -177.0, -167.0, z, z + 2.0, "steelgrey")
        k.block(s * 78 - 1, s * 78 + 1, -177.0, -171.0, 100, 340, "steelgrey")
    return [k.make("bits_frontback", m["inside"])]


__all__ = ["_circle"]
