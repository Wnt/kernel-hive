"""Chassis of the opened IBM PC 300PL 6862: walls, folded rims, vents, ledge. Local frame of the case.

Places along the walls are scaled from machine B, photo 03 (top view) and machine A, photo 12 (left side). Sources: pc300pl.sources.md.
"""

import geo

from machines import pc300pl_boards as brd
from machines import pc300pl_layout as lay
from machines import pc300pl_rear as rear
from machines.pc300pl_boards import Kit
from machines.pc300pl_case import facing

WALL = 45.0  # centre wall between the boards and the drives
LEFT = -208.7  # inner edge of the left rim; the system board lifts past it with 0.7 mm to spare
FRONT = 40.5  # inner edge of the front rim


def stem(o):
    return o.name.split(".")[0]


def rim(name, pts, z, m, cuts=()):
    ob = geo.prism(name, pts, "z", z - 1.0, z, m["zincin"])
    if cuts:
        geo.cut(ob, list(cuts))
    return ob


def strip(name, x0, x1, y0, y1, z, m, cuts=()):
    return rim(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, m, cuts)


def slot(w, h, at, lean=0.0):
    """Cutter for one rounded vent in the front wall."""
    ob = geo.prism("s", geo.rrect(w, h, w * 0.49, 3), "y", 20, 34, None)
    geo.move(ob, (0, 0, 0), (0, lean, 0))
    return geo.move(ob, (at[0], 0, at[1]))


def front_wall(m):
    """Front of the tray, open above both drives, with its three fields of vents and its folded top."""
    x0, x1, z0, z1 = rear.X0, rear.X1, rear.BASE, rear.TOP_L
    pts = [(x0, z0), (x1, z0), (x1, 71), (50, 71), (50, z1), (41, z1), (41, 82), (-73, 82), (-73, z1), (x0, z1)]
    wall = geo.prism("wfront", pts, "y", 26, 27, m["zincin"])
    cuts = [slot(5.0, 16.5, (-174 + 10.2 * i, 22 + 20.5 * j), 8) for i in range(9) for j in range(4)]
    cuts += [slot(5.0, 17, (-56 + 10.6 * i, 26 + 25 * j), 0) for i in range(8) for j in range(2)]
    cuts += [slot(5.0, 11, (86 + 9.6 * i, 17), 0) for i in range(11)]
    cuts += [geo.box("s", (126, 14, 30), (135, 26.5, 36), None, 0)]
    cuts += [geo.cylinder("s", 2.6, 20, 34, "y", None, (-205, z), 12) for z in (40, 54, 68)]
    geo.cut(wall, cuts)
    # the fold stands 3 mm proud up to x -127 and is flush after it
    lip = [(x0, 23), (-132, 23), (-127, 26), (-73, 26), (-73, FRONT), (x0, FRONT)]
    out = [wall, rim("wlip", lip, z1, m)]
    out += [
        geo.box("wclip", (5, 4, 7), (x, 25, z), m["white"], 0.5, 1)
        for x, z in ((-196, 100), (-122, 104), (-68, 8), (45, 8), (-196, 8))
    ]
    out.append(geo.box("wtab", (24, 9, 1.0), (-16.7, 30.5, 80), m["zincin"], 0))
    return out


def centre_wall(m):
    """Lengthwise wall; the riser card leans on it and its plugs come through. Its fold is wide in front, narrow behind."""
    pts = [(27, 2.8), (398, 2.8), (398, 122.4), (264, 122.4), (264, 113), (238, 113), (238, 122.4), (27, 122.4)]
    wall = geo.prism("cwall", pts, "x", WALL, WALL + 1, m["zincin"])
    geo.cut(
        wall,
        [
            geo.box("s", (9, y1 - y0, z1 - z0), (WALL + 0.5, (y0 + y1) / 2, z0), None, 0)
            for y0, y1, z0, z1 in ((212, 266, 76, 100), (138, 214, 16, 46), (60, 118, 20, 60), (300, 352, 20, 60))
        ],
    )
    top = [(41.5, 27), (50, 27), (50, 238), (43.3, 238), (43.3, 164), (41.5, 162)]
    back = [(43, 264), (47, 264), (47, 390), (56, 398), (56, 406), (41.5, 406), (41.5, 392), (43, 376)]
    return [
        wall,
        geo.box("cfoot", (10, 366, 1.0), (WALL + 5, 212, 2.8), m["zincin"], 0),
        rim("cflange", top, 123.4, m),
        rim("cflange", back, 123.4, m),
        strip("ctab", 50, 68, 404, 415, rear.TOP + 1.0, m),  # laps over the rear rim, one screw
    ]


def latch(x, m):
    """Cut-out for a cover hook in the rear rim, 26 mm wide, and the bent tongue that stands in it."""
    pts = [(-13, 400), (13, 400), (13, 415.5), (11, 415.5), (11, 413), (-11, 413), (-11, 415.5), (-13, 415.5)]
    cuts = [geo.prism("s", [(x + u, v) for u, v in pts], "z", rear.TOP - 5, rear.TOP + 3, None)]
    tongue = [
        geo.box("ltab", (15, 6.5, 0.8), (x, 408.5, rear.TOP - 3.4), m["zincin"], 0),
        *(geo.box("ltab", (3.2, 12, 0.8), (x + s * 7.5, 410.5, rear.TOP - 3.0), m["zincin"], 0) for s in (-1, 1)),
    ]
    return cuts, tongue


def rims(m, k):
    """Flat folds along the top of the rear, the left and the right wall."""
    z, zl, x0, x1 = rear.TOP, rear.TOP_L, rear.X0, rear.X1
    out = []
    # rear: lower piece behind the ribbed module with its half-round cut-out, main piece with two latches
    bite = geo.cylinder("s", 9.5, zl - 5, zl + 5, "z", None, (-176, 405), 20)
    out.append(rim("rim", [(LEFT, 405.5), (-125, 405.5), (-129, 420), (LEFT, 420)], zl, m, [bite]))
    a, ta = latch(-87, m)
    b, tb = latch(191, m)
    out.append(rim("rim", [(-109, 405.5), (x1, 405.5), (x1, 420), (-118, 420)], z, m, [*a, *b]))
    out += [*ta, *tb]
    # left: broken where the wall is pressed in
    out.append(strip("rim", x0, LEFT, FRONT, 312, zl, m))
    out.append(strip("rim", x0, LEFT, 340, 420, zl, m))
    # right: folded inward between the drive cage and the supply; along the cage flush, as the cover's side ribs pass it
    out.append(strip("rim", 215.2, x1, 247, 281, z, m))
    out.append(strip("rim", x1 - 1, x1 - 0.1, 40, 221, z, m))
    out.append(strip("rim", x1 - 1, x1 - 0.1, 239, 281, z, m))
    k.at(-213.8, 411, zl).tube([(4.4, 0), (4.4, 1.6), (2.4, 1.8), (2.2, 0.6)], "black", "z", 14)
    k.at(-176, 409.5, zl - 5).screw(3.0, h=1.4)
    k.at(63, 409.5, z + 1.0).tube([(2.0, 0), (2.0, 0.15)], "black", "z", 12)
    return out


def left_wall(m, wall):
    """Vent slots at the rear of the closed model's left side, and the pressed-in ramp under the gap of the rim."""
    x = rear.X0
    first = {7: 12, 8: 12, 9: 9, 10: 6, 11: 3}  # rows from here down, beside the ramp
    cuts = [
        geo.box("s", (6, 5.6, 3.0), (x, 405.5 - 8.45 * i, 100.9 - 7.1 * j), None, 0)
        for i in range(13)
        for j in range(first.get(i, 0), 14)
    ]
    cuts.append(geo.prism("s", [(312, 116), (340, 116), (333, 62), (319, 62)], "x", x - 3, x + 3, None))
    geo.cut(wall, cuts)

    def quad(a, b, dx):
        return [
            geo.Vector(a),
            geo.Vector(b),
            geo.Vector(b) + geo.Vector((dx, 0, 0)),
            geo.Vector(a) + geo.Vector((dx, 0, 0)),
        ]

    top = rear.TOP_L
    ramp = geo.loft(
        "ramp",
        [quad((x, 318, 62), (x, 334, 62), 0.8), quad((LEFT - 0.8, 312, top), (LEFT - 0.8, 340, top), 0.8)],
        m["zincin"],
    )
    out = [ramp]
    for y0, y1, s in ((319, 312, 0.7), (333, 340, -0.7)):
        tri = [geo.Vector((x, y0, 62)), geo.Vector((x, y1, top)), geo.Vector((LEFT, y1, top))]
        out.append(geo.loft("ramp", [tri, [p + geo.Vector((0, s, 0)) for p in tri]], m["zincin"]))
    return out


def ledge(m):
    """Raised step along the foot of the left wall, beside and under the edge of the board, with three bent-up tabs."""
    z, x = 6.4, rear.X0 + 1
    out = []
    for y0, y1, w in ((259, 400, 17), (151, 257, 14.5), (112, 149, 14.5)):
        ob = geo.box("ledge", (w, y1 - y0, z - 2.8), (x + w / 2, (y0 + y1) / 2, 2.8), m["zincin"], 0)
        if w == 17:
            geo.cut(ob, [geo.box("s", (11, 23, 4), (x + 14.6, 276, z - 0.7), None, 0)])
        out.append(ob)
    for y in (250, 143, 81):
        out.append(geo.box("ltab", (5, 10, 1.0), (x + 3.4, y, z + 1.6), m["zincin"], 0))
        out.append(geo.box("ltab", (1.0, 10, 5.0), (x + 6.0, y, 2.8), m["zincin"], 0))
    return out


def inside_grey(m, obs):
    """Give every zinc face that cannot be seen from behind the case or from below the darker inside zinc.

    The closed model's rear is lighter than the photographed sheet; it has to stay as it is, so only hidden faces change."""
    from mathutils.bvhtree import BVHTree

    verts, polys = [], []
    for o in obs:
        n = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        polys += [[n + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    ways = [geo.Vector((a, 1.0, b)).normalized() for a in (-0.9, -0.35, 0.0, 0.35, 0.9) for b in (-0.5, 0.0, 0.5)]
    for o in obs:
        mats = o.data.materials
        idx = [i for i, q in enumerate(mats) if q.name.split(".")[0] == "zinc"]
        if not idx:
            continue
        mats.append(m["zincin"])
        for p in o.data.polygons:
            if p.material_index not in idx:
                continue
            nrm, name = p.normal, stem(o)
            if name == "tbottom" or nrm.z < -0.9 and p.center.z < 3:
                seen = nrm.z < -0.5
            elif name == "tside":
                seen = nrm.y > 0.5
            elif nrm.y > 0.5:
                seen = p.center.y > 380
            else:
                at = o.matrix_world @ p.center + nrm * 0.05
                free = [w for w in ways if w.dot(nrm) > 0.05 and tree.ray_cast(at, w, 400)[0] is None]
                seen = len(free) > 1 and nrm.y > -0.3
            if not seen:
                p.material_index = len(mats) - 1


def boxes(m):
    """Grey outsides for the two recesses of the rear (slots, riser window), whose own sheet is lit from behind the case."""
    out = []
    for x0, x1, z0, z1, y in (
        (32.0, -63.0, 32.6, 115.0, rear.SLOTS - 1.4),
        (-153.8, -197.0, rear.Z(52.2), rear.Z(99.5), rear.FACE - 17.4),
    ):
        w = rear.window(x0 + 0.5, x1 - 0.5, z0 - 0.5, z1 + 0.5, 1.5)
        shell = geo.loft("recess", [geo.xz(w, rear.FACE - 1.1), geo.xz(w, y)], m["zincin"], False, True)
        out.append(facing(shell, ((x0 + x1) / 2, (y + rear.FACE) / 2, (z0 + z1) / 2), False))
    return out


def chassis(m, arts, obs):
    out = [*front_wall(m), *centre_wall(m)]
    side = [o for o in obs if stem(o) == "tside"]
    left = min(side, key=lambda o: o.data.vertices[0].co.x)
    out += left_wall(m, left) + ledge(m) + boxes(m)
    # openings in the rear sheet behind which parts now move
    for o in obs:
        if stem(o) in ("splate", "rsheet"):
            geo.cut(o, [geo.box("s", (16, 12, 8.4), (88, rear.FACE, rear.Z(44.6) - 4.2), None, 0)])
    inside_grey(m, obs)
    for x in (-142, 153):  # pressed rings over the feet
        for y in (77, 385):
            out.append(geo.cylinder("fcup", 18.8, 2.7, 4.4, "z", m["zincin"], (x, y), 24, 0.8))
    k = Kit(arts)
    out += rims(m, k)
    for x, y, _r in lay.HOLES[:3]:  # posts under the system board
        a, h = lay.mm(x, y)
        k.at(brd.BX + h, brd.BY - a, 2.8).tube([(4.0, 0), (3.2, 5.0)], "zinclite", "z", 12)
    for x in (-188, -100, -8, 26):
        for y in (84, 236, 380):
            k.at(x, y, 2.8).box(9, 5, 5.0, "housing", taper=0.4)
    k.at(-213.8, 97, 2.8).box(9, 22, 14, "housing", taper=0.6)  # beside the board's way out of the riser
    return [*obs, *out, k.make("bits_chassis", m["inside"])]
