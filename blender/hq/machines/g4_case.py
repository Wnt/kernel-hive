"""Case of the opened Power Mac G4: steel frame, wall with its air holes, hinge, shelf, inside of the door, ribbon of the
optical drive, backs of the outer panels. Places: g4_layout.py; sources: g4.sources.md, "Inside".
"""

import math

import geo

from machines import g4_front as gf
from machines import g4_layout as lay
from machines import g4_rear as rear
from machines import g4_shell as sh
from machines import g4_units as un
from machines.g4_board import UNIT, Kit


def _ring(y0, y1, z0, z1, c):
    """Opening of the case: a rectangle with cut corners, y and z."""
    return [
        (y0 + c, z0),
        (y1 - c, z0),
        (y1, z0 + c),
        (y1, z1 - c),
        (y1 - c, z1),
        (y0 + c, z1),
        (y0, z1 - c),
        (y0, z0 + c),
    ]


def chassis(m, arts):
    """Steel frame round the side opening, the shelf under the drives, hinge, floor, holes for air."""
    s = m["zinc"]
    out = []
    a, b, c = _ring(-184, 184, 41, 390, 34), _ring(-171, 171, 43.5, 377, 34), _ring(-168, 168, 44.5, 374, 33)
    a[2], b[2], c[2] = (168.4, 59.4), (166, 72.5), (163, 72.5)  # the lower rear corner ends behind the slot covers
    frame = [
        geo.yz(a, 74.0),
        geo.yz(a, 79.6),
        geo.yz(b, 79.6),
        geo.yz(c, 78.0),
        geo.yz(c, 60.0),
        geo.yz([(y * 1.004, z) for y, z in c], 59.6),
    ]
    ring = geo.loft("c_frame", frame, s, False, False)
    # no upright at the rear: the ports swing out with the door there, and the edge of the case follows the joint
    bm = geo.bmesh.new()
    bm.from_mesh(ring.data)
    gone = [f for f in bm.faces if (p := f.calc_center_median()).y > 160 and 150 < p.z < 290]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ring.data)
    bm.free()
    geo.cut(ring, [geo.box("s", (30, 9, 22), (76, y, 366), None, 0) for y in (-20, 24)])  # notches for the latch hooks
    out.append(ring)
    # deep notch behind the drive cage: the leads of the power supply drop through it, the ribbon beside the wall
    shelf = geo.prism(
        "c_shelf",
        [(-86, -176), (56, -176), (56, -58), (-74, -58), (-74, 44), (6, 44), (6, 172), (-86, 172)],
        "z",
        lay.SHELF_Z - 1.0,
        lay.SHELF_Z,
        s,
    )
    geo.cut(shelf, [geo.box("s", (24, 54, 18), (-79, un.WALL_Y, lay.SHELF_Z - 9), None, 0)])
    out.append(shelf)
    out.append(geo.box("c_lip", (1.0, 118, 8), (56, -117, lay.SHELF_Z - 8), s, 0))
    out.append(geo.box("c_lip", (1.0, 128, 8), (6, 108, lay.SHELF_Z - 8), s, 0))
    out.append(geo.box("c_post", (22, 1.2, 240), (-75, 173, 98), s, 0))
    for o in out:
        geo.move(o, UNIT)
    k = Kit(arts)
    flange(k)
    # corner stays from the floor to the upright edges; the rear one is narrow, the battery swings past it
    for sy in (-1, 1):
        q = [(sy * 134, 44), (sy * 167, 78), (sy * 167, 90), (sy * 124, 48)]
        k.axes((66, 0, 0), (0, 1, 0), (0, 0, 1)).slab(q if sy > 0 else q[::-1], 7 if sy > 0 else 0, 10, "steelgrey")
    out.append(k.make("bits_chassis", m["inside"]))
    return [*out, wall(s)]


def hinge(m, arts):
    """Piano hinge: one row of knuckles on the axis, and the leaf that slides in the floor of the case under the ribbon."""
    k = Kit(arts)
    ax, az = lay.HINGE
    for i in range(23):
        k.at(ax, -127 + 11 * i, az).tube([(1.9, 0), (1.9, 10.5)], "steelgrey", "y", 10)
    k.at().block(60, ax - 1.2, -130, 128, 39.1, 39.8, "steelgrey")
    return [k.make("bits_hinge", m["inside"])]


def door_inside(m, arts):
    """Steel sheet of the door, the plastic sheet that insulates the board, posts, slot frame, latch hooks, modem box."""
    k = Kit(arts)
    k.at()

    def lining_x(y, z):  # just inside the skin, which draws in below
        return min(88.6, sh.side_x(z - sh.MID, y) - (4.2 if y < -80 else 5.0))  # lower under the ribbon

    ys = [-130 + 19 * i for i in range(15)]  # leaf of the hinge, up from the knuckles
    x0 = lay.HINGE[0]
    for lift in (0.0, 0.8):
        rows = [k._add([(x0 + 0.7 + lift, y, lay.HINGE[1] + 1.6) for y in ys])]
        rows += [
            k._add([(min(x0 + 2 + (z - 42) * 0.7, lining_x(y, z)) + lift, y, z) for y in ys]) for z in (44, 52, 62, 74)
        ]
        for r0, r1 in zip(rows, rows[1:], strict=False):
            for i in range(len(ys) - 1):
                q = [r0 + i, r0 + i + 1, r1 + i + 1, r1 + i]
                k.poly(q if lift else q[::-1], "steelgrey")
    for i in range(1, 7):  # the first would lie under the ribbon
        y = -118 + 40 * i
        k.axes((min(x0 + 14.7, lining_x(y, 63)), y, 63), (0, 1, 0), (0, 0, -1)).pan(2.4, 1.2)
    for y, z, _r in lay.HOLES[:4] + [(-60.3, 99.4, 0), (94.5, 341, 0), (150, 100, 0)]:  # posts under the board
        k.axes((90.0, y, z), (0, 1, 0), (0, 0, -1)).tube(
            [(3.6, 0), (3.6, 90 - lay.FACE - lay.THICK - 0.1)], "steelgrey", "z", 12
        )
    # turned-up edge with tabs along the front and the top
    for i in range(9):
        k.block(82, 90, -166, -165, 104 + 26 * i, 122 + 26 * i, "steelgrey")
    for i in range(8):
        k.block(82, 90, -112 + 31 * i, -94 + 31 * i, 365.6, 366.6, "steelgrey")
    for sy in (-1, 1):  # screws of the latch and its clear hooks
        k.axes((88.4, 4 + sy * 11, 356.6), (0, 1, 0), (0, 0, -1)).pan(3.4, 2.4)
    # frame of the slots, folded sheet with a screw at every slot
    for z0, z1 in ((94.0, 98.4), (117.4, 119.6), (137.6, 139.8), (157.8, 160.0), (178.4, 184.0)):
        k.block(-26, 90, 163.6, 164.8, z0, z1, "steelgrey")
    k.block(80, 90, 163.6, 164.8, 98.4, 178.4, "steelgrey")
    k.block(
        -28, -24.8, 150, 164.8, 94, 153.5, "steelgrey"
    )  # open at the slot of the graphics card, which carries its screw
    k.block(-28, -24.8, 150, 164.8, 180, 184, "steelgrey")
    for z in rear.SLOTS[1:]:
        k.axes((-28.0, 158.5, z), (0, 1, 0), (0, 0, -1)).pan(3.2, 2.0)
    k.block(80, 90, 164.8, 180.4, 180, 344, "steelgrey")
    # folded edge that caps the port plate, with its row of holes and pressed tabs
    k.block(12.6, 13.8, 173, 185, 184, 340, "steelgrey")
    k.block(12.6, 20, 173, 174, 184, 340, "steelgrey")
    for z in range(196, 336, 25):
        k.axes((12.5, 179, z), (0, 1, 0), (0, 0, -1)).box(4.4, 4.4, 0.1, "black")
        k.box(1.8, 1.8, 0.1, "black", x=2, y=10)
    # box of the modem's telephone jack: stands above the audio jacks, on the port plate
    x0, x1, y0, y1, z0, z1 = lay.MODEM_BOX
    un.tray(k, x0, x1, y0, y1 + 4.4, z0, z1, "steelgrey", ("+y", "+x"))
    k.block(x1 - 1, x1, y0, 170.0, z0, z1, "steelgrey")
    k.pic("modembox", (x0 - 0.1, y0 + 20, (z0 + z1) / 2), (0, 1, 0), (0, 0, -1), 28, 11)
    k.block(x1, 74, y1 + 3.0, y1 + 4.4, z0 + 2, z0 + 4, "steelgrey")
    k.pic("doorlabel", (88.05, -128.0, 262.0), (0, 1, 0), (0, 0, -1), 40, 118)
    k.block(85.0, 88.0, -56, -16, 300, 332, "can", 0.4)  # heat pad block under the board
    lining = k.make("bits_door", m["inside"])
    f = Kit(arts, {"thin": (0.45, 0.5), "thick": (0.75, 0.5)})
    f.rects = {}
    f.axes((90.0, 0, 0), (0, 1, 0), (0, 0, -1))
    pts = [
        (-114, 262),
        (-108, 256),
        (-78, 256),
        (-76, 150),
        (56, 150),
        (60, 158),
        (70, 158),
        (74, 150),
        (158, 150),
        (158, 350),
        (120, 358),
        (-70, 358),
        (-78, 350),
        (-78, 338),
        (-108, 338),
        (-114, 332),
    ]
    f.slab([(y, -z) for y, z in pts], 0.05, 1.7, "thick", "thin", "thin")
    for y0, y1, z0, z1 in (
        (-106, -72, 268, 324),
        (84, 152, 158, 196),
        (84, 152, 300, 340),
        (-70, -20, 156, 190),
    ):  # ribbed fields
        for i in range(int((z1 - z0) / 4.6)):
            f.block(86.8, 88.3, y0, y1, z0 + 4.6 * i, z0 + 4.6 * i + 1.9, "thick")
    for y in (-20, 24):  # hooks that catch in the notches of the case
        f.block(76, 88.5, y - 2.6, y + 2.6, 361, 366, "thick", 0.6)
        f.block(74, 78, y - 2.6, y + 2.6, 361, 371, "thick", 0.6)
    f.block(86.6, 88.1, -28, 32, 350, 366, "thin", 0.6)
    return [lining, f.make("bits_doorsheet", m["frost"])]


def gap(ob, x, y, z):
    """Take the sheet of `ob` away inside a box of tower coordinates."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    lim = [[UNIT[i] + v for v in r] for i, r in enumerate((x, y, z))]
    for i, r in enumerate(lim):
        for v in r:
            geom = [*bm.verts, *bm.edges, *bm.faces]
            on = [v if i == k else 0 for k in range(3)]
            geo.bmesh.ops.bisect_plane(bm, geom=geom, plane_co=on, plane_no=[i == k for k in range(3)])
    gone = [f for f in bm.faces if all(a < c < b for (a, b), c in zip(lim, f.calc_center_median(), strict=True))]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def thin_edge(ob):
    """Thin the edge of the door's rear moulding from inside along the joint: it swings out over the fixed moulding."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    path = [(UNIT[0] - u, z) for u, z in rear.JOINT[:8]]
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


def airport_holder(m, arts):
    """Slotted sheet bracket for an AirPort card, near the hinge; its white aerial lead. No card was fitted."""
    k = Kit(arts)
    y0, y1, z0, z1 = -152.0, -96.0, 104.0, 196.0
    k.block(84.2, 85.0, y0, y0 + 26, z0, z1, "steelgrey")
    k.block(20, 86, y0, y0 + 0.9, z0, z0 + 5, "steelgrey")
    for i in range(6):  # upright comb
        k.block(26, 78, y0, y0 + 0.9, z0 + 15.4 * i, z0 + 15.4 * i + 9.0, "steelgrey")
    k.block(20, 27, y0, y0 + 0.9, z0, z1 - 4, "steelgrey")
    k.block(76, 86, y0, y0 + 0.9, z0, z1 - 4, "steelgrey")
    k.block(20, 21, y0, y0 + 13, z0, z1 - 4, "steelgrey")
    un.tray(k, 77, 84, y0 + 6, y1 + 4, z0 - 34, z0 + 20, "steelgrey", ("+z",))
    k.lead(
        [
            (80, y1 - 16, z0 + 20),
            (66, y1 - 24, z0 + 38),
            (72, y1 - 12, z0 + 60),
            (82, y1 - 4, z0 + 66),
            (83, y1 + 2, z0 + 60),
        ],
        0.9,
        "wwhite",
    )
    return [k.make("bits_airport", m["inside"])]


def wall(s):
    """Far wall down to the floor: round field of holes behind the fan with a plain middle, three staggered rows low at the
    rear, all right through the sheet."""
    pts = [(-172, 96), (-136, 62), (136, 62), (172, 96), (172, 336), (122, 366), (-122, 366), (-172, 336)]
    main = geo.prism("c_wall", pts, "x", -89, -88, s)
    fy, fz = lay.FAN
    dots = []
    for j in range(-9, 10):
        for i in range(-9, 10):
            y, z = 8.4 * (i + 0.5 * (j % 2)), 7.3 * j
            if 25.5 < math.hypot(y, z) < 61:
                dots.append((fy + y, fz + z, 3.05))
    for j in range(3):
        dots += [(45 + 12.4 * i - (6.2 if j == 1 else 0), 67.5 + 6.2 * j, 2.9) for i in range(8)]
    n = 8
    ring = [(math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    geo.cut(main, [geo.prism("s", [(y + r * a, z + r * b) for a, b in ring], "x", -95, -82, None) for y, z, r in dots])
    rows = []
    for z, half, x in ((62, 136, lambda y: 88.5), (38.6, 118, lambda y: sh.side_x(37 - sh.MID, y) - 4.6)):
        ys = [half * i / 6 for i in range(-6, 7)]
        rows.append([geo.Vector((-x(y) - 0.5, y, z)) for y in ys] + [geo.Vector((-x(y) + 0.5, y, z)) for y in ys[::-1]])
    ob = geo.join([main, geo.loft("c_wall", rows, s)], "c_wall")
    geo.move(ob, UNIT)
    return ob


def flange(k):
    """Folded edge of the case behind the sawn joint of the rear moulding, dark towards the joint."""
    path = [(84.0, 354.1), *[(-u, z) for u, z in rear.JOINT[1:-1]], (84.0, 82.9)]
    rows = []
    for i, (x, z) in enumerate(path):
        (x0, z0), (x1, z1) = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = math.hypot(x1 - x0, z1 - z0)
        nx, nz = (z1 - z0) / d, -(x1 - x0) / d
        if i in (0, len(path) - 1):
            nx, nz = 0.0, math.copysign(1.0, nz)
        # a little way behind the door, less above it, where the well of the ports swings by; further behind the fixed part
        rows.append([(x + nx * e, z + nz * e) for e in (-0.6 if z > 350 else -2.6, 8.0 if z > 200 else 14.0)])
    k.at()
    for depth, col in ((-4.2, "black"), (-5.0, "steelgrey")):
        ids = [k._add([rear.on(-x, z, depth) for x, z in r]) for r in rows]
        for a, b in zip(ids, ids[1:], strict=False):
            q = [a, a + 1, b + 1, b]
            p = [geo.Vector(k.v[i]) for i in q]
            out = (p[1] - p[0]).cross(p[2] - p[0]).y > 0
            k.poly(q if out == (col == "black") else q[::-1], col)
    # its return into the case: the edge one sees beside the open door
    ids = [k._add([rear.on(-r[1][0], r[1][1], d) for d in (-5.0, -17.0)]) for r in rows]
    for a, b in zip(ids, ids[1:], strict=False):
        k.poly([a, a + 1, b + 1, b], "steelgrey")
        k.poly([b, b + 1, a + 1, a], "steelgrey")


# --- ribbon of the optical drive ----------------------------------------------------------------------------

STRIPE = 50.0  # width of the ribbon


def drive_ribbon(m, arts):
    """Down the far wall, under the first carrier with two folds of 45 degrees, to the hinge."""
    k = Kit(arts)
    y, w, h = un.WALL_Y, STRIPE / 2, un.RIB_Y
    foot = sh.side_x(39.5 - sh.MID, y) - 7.0
    k.ribbon(
        [(-80.6, y, 238), (-83.4, y, 230), (-86.6, y, 205), (-86.6, y, 130), (-86.6, y, 66), (-foot - 0.6, y, 43), (-foot + 4, y, 39.4), (-foot + 14, y, 39.4)],
        STRIPE,
        (0, 1, 0),
        4,
        t=0.5,
    )  # fmt: skip
    u0, v0, u1, v1 = k.rects["ribbon"][0]

    def print_on(f):
        return lambda q: ((u0 + u1) / 2, v0 + (v1 - v0) * min(1.0, max(0.0, f(q) / STRIPE)))

    x0, x1 = -70.0, -20.0
    a, b, c, d = y - w, y + w, h - w, h + w
    strips = [
        ([(-foot + 13, a), (x1, a), (x0, b), (-foot + 13, b)], lambda q: q[1] - a),
        ([(x0, b), (x1, a), (x1, c), (x0, d)], lambda q: x1 - q[0]),
        ([(x0, d), (x1, c), (79.6, c), (79.6, d)], lambda q: q[1] - c),
    ]
    k.at()
    for i, (pts, f) in enumerate(strips):
        z = 39.3 + 0.45 * i
        k.slab(pts, z, z + 0.4, "ribbon", print_on(f), print_on(f))
    # tab with the maker's name, stuck to the ribbon below the shelf
    k.pic("tab", (-86.0, y, 192), (0, 1, 0), (0, 0, 1), 34, 22)
    return [k.make("bits_ribbon", m["inside"])]


# --- backs of the outer panels ---------------------------------------------------------------------------------


def front_back(mat):
    """Back of the front panel: the doors and the lower part in the same blue plastic, moulded catches along the edges."""
    xs, zs = [-86 + 172 * i / 8 for i in range(9)], [112, 140, 180, 220, 232.6, 233.4, 272.2, 273.2, 300, 317]
    back = []
    for z0, z1 in zip(zs, zs[1:], strict=False):
        deep = -1.4 if z1 - z0 > 2 else -0.7  # grooves between the parts
        back.append([[gf.on(x, z, deep) for x in xs] for z in (z0, z1)])
    out = [geo.loft("f_backs", [r[0] + [p + geo.Vector((0, -0.6, 0)) for p in r[0][::-1]], r[1] + [p + geo.Vector((0, -0.6, 0)) for p in r[1][::-1]]], mat)
           for r in back]  # fmt: skip
    for s in (-1, 1):
        for z in (124, 166, 208, 250, 292, 334):
            p = gf.on(s * 73, z, -2.0)
            out.append(geo.box("f_tab", (2.0, 9, 12), (p.x, p.y + 4.0, z - 6), mat, 0.5, 1))
            out.append(geo.box("f_tab", (3.6, 2.6, 8), (p.x + s * 1.2, p.y + 7.6, z - 4), mat, 0.5, 1))
        for x in (52, 70):
            p = gf.on(s * x, 119, -2.0)
            out.append(geo.box("f_tab", (9, 11, 2.0), (p.x, p.y + 5.0, 116), mat, 0.5, 1))
    return out
