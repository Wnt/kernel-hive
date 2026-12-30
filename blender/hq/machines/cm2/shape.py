"""Case of the CM-2: covers, frame, tops, the band of fins between the cubes, the channels between the towers, the bases.
Towers are given by their signs (sx, sy); lengths are measured from the planes between them, so one function makes all four."""

import geo
from machines.cm2 import layout as lay

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None


def quads(name, faces, mat):
    """Separate flat faces as one mesh. Each is (corners, the way it looks[, print rectangle for bottom left, bottom right, top right, top left])."""
    vs, fs, uvs = [], [], []
    for pts, way, *rect in faces:
        p = [Vector(q) for q in pts]
        uv = [(0.0, 0.0)] * len(p)
        if rect:
            u0, v0, u1, v1 = rect[0]
            uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        if (p[1] - p[0]).cross(p[2] - p[0]).dot(Vector(way)) < 0:
            p, uv = p[::-1], uv[::-1]
        fs.append(tuple(range(len(vs), len(vs) + len(p))))
        vs += p
        uvs += uv
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    layer = me.uv_layers.new(name="art").data
    for i, uv in enumerate(uvs):
        layer[i].uv = uv
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def slab(name, t, x, y, z, mat, r=0.0, seg=2):
    """Box of tower `t` = (sx, sy) between the distances x = (from, to) and y from the middle planes, and the heights z."""
    (sx, sy), (x0, x1), (y0, y1), (z0, z1) = t, x, y, z
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), (sx * (x0 + x1) / 2, sy * (y0 + y1) / 2, z0), mat, r, seg)


def door(m, t, cube):
    return slab("door", t, lay.DOOR, (lay.FACE - lay.THICK, lay.FACE), lay.CUBES[cube], m["door"], 1.6, 3)


def cover(m, t, cube):
    return slab("cover", t, (lay.SIDE - lay.THICK, lay.SIDE), lay.COVER, lay.CUBES[cube], m["cover"], 1.6, 3)


def frame(m, t, cube, hollow=False, back=True):
    """Steel frame of a cube with its two walls to the channels; the black filling goes when the machine is opened. Without `back`
    the side to the other half of the machine is open, and the cables can pass between the cubes there."""
    z0, z1 = lay.CUBES[cube]
    z1 -= 5 if cube == 0 else 14
    X, Y = (lay.WALL_X, lay.FRAME_X), (lay.WALL_Y, lay.FRAME_Y)
    deck = Y if back else (260, Y[1])
    b = m["cm2_black"]
    out = [
        slab("wall", t, (X[0], X[0] + 2), Y, (z0, z1), b),
        slab("floor", t, X, deck, (z0, z0 + 3), b),
        slab("post", t, (X[1] - 34, X[1]), (Y[1] - 34, Y[1]), (z0, z1), b),
        slab("post", t, (X[0], X[0] + 34), (Y[1] - 34, Y[1]), (z0, z1), b),
        slab("post", t, (X[1] - 34, X[1]), (Y[0], Y[0] + 34), (z0, z1), b),
    ]
    if back:
        out.append(slab("wall", t, (X[0] + 2, X[1]), (Y[0], Y[0] + 2), (z0, z1), b))
    if not hollow:
        out.append(slab("fill_core", t, (X[0] + 3, X[1] - 1), (Y[0] + 3, Y[1] - 1), (z0 + 4, z1 - 2), m["cm2_void"]))
    if cube == 0:
        out.append(slab("shelf", t, X, deck, (z1, z1 + 3), b))
    out.append(lock(m, t, cube))
    return out


def lock(m, t, cube):
    """Round key lock of a door, in the wall to the channel."""
    sx, sy = t
    z = lay.LOCK_Z[cube]
    y = sy * lay.LOCK_Y
    a, b = sorted((sx * lay.WALL_X, sx * (lay.WALL_X - 2.4)))
    ring = geo.cylinder("lock", 8.5, a, b, "x", m["cm2_steel"], (y, z), 16, 0.8)
    a, b = sorted((sx * (lay.WALL_X - 1), sx * (lay.WALL_X - 2.8)))
    slot = geo.box("lock_slot", (b - a, 1.6, 6), ((a + b) / 2, y, z - 3), m["cm2_void"], 0)
    return geo.join([ring, slot], "lock")


def grating(m, t):
    """Top of a tower: a frame with square cells."""
    (sx, sy), h = t, lay.H - 1
    x0, x1, y0, y1 = lay.WALL_X, lay.FRAME_X, lay.WALL_Y, lay.FRAME_Y
    wide, deep = 20.0, 13.0
    mat = m["cm2_rim"]
    out = [
        slab("rim", t, (x0, x1), (y1 - wide, y1), (h - deep, h), mat, 1.2),
        slab("rim", t, (x0, x1), (y0, y0 + wide), (h - deep, h), mat, 1.2),
        slab("rim", t, (x0, x0 + wide), (y0 + wide, y1 - wide), (h - deep, h), mat, 1.2),
        slab("rim", t, (x1 - wide, x1), (y0 + wide, y1 - wide), (h - deep, h), mat, 1.2),
    ]
    x0, x1, y0, y1 = x0 + wide, x1 - wide, y0 + wide, y1 - wide
    top, low, f = h - 0.6, h - deep, []
    nx, ny = round((x1 - x0) / 14.2), round((y1 - y0) / 14.2)
    for n, a, b, c0, c1, turn in ((nx, x0, x1, y0, y1, 0), (ny, y0, y1, x0, x1, 1)):

        def at(p, q, z, turn=turn):
            return (sx * q, sy * p, z) if turn else (sx * p, sy * q, z)

        for i in range(1, n):
            p, e = a + (b - a) * i / n, 0.6
            f.append(([at(p - e, c0, top), at(p + e, c0, top), at(p + e, c1, top), at(p - e, c1, top)], (0, 0, 1)))
            for s in (-1, 1):
                f.append(
                    (
                        [
                            at(p + s * e, c0, low),
                            at(p + s * e, c1, low),
                            at(p + s * e, c1, top),
                            at(p + s * e, c0, top),
                        ],
                        at(s, 0, 0),
                    )
                )
    out.append(quads("cells", f, m["cm2_cell"]))
    out.append(
        quads(
            "under",
            [
                (
                    [
                        (sx * x0, sy * y0, low),
                        (sx * x1, sy * y0, low),
                        (sx * x1, sy * y1, low),
                        (sx * x0, sy * y1, low),
                    ],
                    (0, 0, 1),
                )
            ],
            m["cm2_void"],
        )
    )
    return out


def veil(m):
    """Plain sheets just over the cells of the four gratings, for the bake of the far version."""
    f = []
    for sx, sy in lay.TOWERS:
        x0, x1, y0, y1 = lay.WALL_X + 20, lay.FRAME_X - 20, lay.WALL_Y + 20, lay.FRAME_Y - 20
        f.append(([(sx * x, sy * y, lay.H - 0.8) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], (0, 0, 1)))
    return quads("veil", f, m["cm2_plate"])


def blade(at, a, b, z0, z1, deep, way):
    """(front edge, two sides) of a thin upright fin that stands at a below and at b above; at(along, depth, z) gives the point."""
    e, d = 0.75, deep
    front = ([at(a - e, 0, z0), at(a + e, 0, z0), at(b + e, 0, z1), at(b - e, 0, z1)], way)
    along = Vector(at(1, 0, 0)) - Vector(at(0, 0, 0))
    sides = [
        ([at(a + s * e, 0, z0), at(a + s * e, d, z0), at(b + s * e, d, z1), at(b + s * e, 0, z1)], along * s)
        for s in (-1, 1)
    ]
    return front, sides


def band(m, t, rect, back=True):
    """Fins between the lower and the upper cube on both outer faces of a tower, leaning to and fro, before a perforated sheet. Without `back`
    the middle is open to the cubes for the cables."""
    sx, sy = t
    z0, z1 = lay.CUBES[0][1] - 2, lay.CUBES[1][0] + 1
    f, edge, sheet = [], [], []
    for start, end, at, way in (
        (lay.WALL_X, lay.FIN_X, lambda p, d, z: (sx * p, sy * (lay.FIN_Y - d), z), (0, sy, 0)),
        (lay.WALL_Y, lay.FIN_Y, lambda p, d, z: (sx * (lay.FIN_X - d), sy * p, z), (sx, 0, 0)),
    ):
        n = 22
        step = (end - start) / n
        for i in range(n):
            c = start + step * (i + 0.5)
            for s in (-1, 1):
                front, sides = blade(at, c + 2 * s, c + 10.5 * s, z0, z1, lay.FIN_DEEP, way)
                edge.append(front)
                f += sides
        d, k = lay.FIN_DEEP + 1, 6
        for i in range(k):
            a, b = (start + (end - d - start) * j / k for j in (i, i + 1))
            sheet.append(([at(a, d, z0), at(b, d, z0), at(b, d, z1), at(a, d, z1)], way, rect))
    y0 = lay.WALL_Y if back else 260
    lid = [
        (x, y) for x, y in ((lay.WALL_X, y0), (lay.FRAME_X, y0), (lay.FRAME_X, lay.FRAME_Y), (lay.WALL_X, lay.FRAME_Y))
    ]
    under = quads("fins_lid", [([(sx * x, sy * y, z1) for x, y in lid], (0, 0, -1))], m["cm2_black"])
    return [
        quads("fins", f, m["cm2_fin"]),
        quads("edges", edge, m["cm2_edge"]),
        quads("sheet", sheet, m["print"]),
        under,
    ]


def channel_fins(m, sy, gaps=()):
    """Upright fins in the channel, front (sy = -1) or rear. `gaps`: (outermost fin that is cut, z from, z to) of the plates in them."""
    low, joint, top = lay.SPINE
    y = lay.FIN_Y
    f, edge = [], []
    for k in range(-4, 5):
        x = k * lay.PITCH
        cuts = sorted((a, b) for n, a, b in gaps if abs(k) <= n)
        ends = [low, joint - 4]
        runs = [(ends[0], ends[1], True)]
        z = joint
        for a, b in cuts:
            runs.append((z, a, False))
            z = b
        runs.append((z, top, False))
        for z0, z1, bent in runs:
            e, d = 0.75, lay.FIN_DEEP
            lift = 12 if bent else 0  # the fins of the lower half end in a slant that rises to the back
            foot = 12 if z0 == joint else 0
            edge.append(
                (
                    [(x - e, sy * y, z0), (x + e, sy * y, z0), (x + e, sy * y, z1 - lift), (x - e, sy * y, z1 - lift)],
                    (0, sy, 0),
                )
            )
            edge.append(
                (
                    [
                        (x - e, sy * y, z1 - lift),
                        (x + e, sy * y, z1 - lift),
                        (x + e, sy * (y - d), z1),
                        (x - e, sy * (y - d), z1),
                    ],
                    (0, sy, 1),
                )
            )
            for s in (-1, 1):
                p = x + s * e
                f.append(
                    (
                        [(p, sy * y, z0), (p, sy * (y - d), z0 + foot), (p, sy * (y - d), z1), (p, sy * y, z1 - lift)],
                        (s, 0, 0),
                    )
                )
    w, d = lay.CHANNEL, y - lay.FIN_DEEP
    back = geo.box("channel_back", (2 * w - 1, 3, top - low + 97), (0, sy * (d - 1.5), low - 22), m["cm2_void"], 0)
    ties = [
        geo.box("tie", (2 * w, 3, 2.4), (0, sy * (y - 5), z), m["cm2_fin"], 0)
        for z in (330, 520, 710, joint + 190, joint + 420)
    ]
    foot = geo.box("channel_foot", (2 * w, 60, 22), (0, sy * (y - 20), low - 22), m["cm2_black"], 0)
    return [quads("fins", f, m["cm2_fin"]), quads("edges", edge, m["cm2_edge"]), back, foot, *ties]


def cap(m, sy):
    """Slotted cap that closes the channel at the top, two rows of ten slots, and the bar over it."""
    z0, z1 = lay.CAP
    w = lay.CHANNEL
    y = sy * (lay.FACE - 28)
    plate = geo.box("cap", (2 * w, 60, z1 - z0), (0, y - sy * 30, z0), m["cm2_black"], 0)
    holes = []
    for row in range(2):
        for i in range(10):
            x, z = -49 + 98 / 9.6 * i, z1 - 9 - row * 32
            holes.append(
                (
                    [
                        (x, y + sy * 0.4, z - 26),
                        (x + 7.4, y + sy * 0.4, z - 26),
                        (x + 7.4, y + sy * 0.4, z),
                        (x, y + sy * 0.4, z),
                    ],
                    (0, sy, 0),
                )
            )
    bar = geo.box("bar", (2 * w - 1, 84, 12), (0, sy * (lay.FACE - 50), lay.H - 13), m["cm2_black"], 1.0, 2)
    return [plate, bar, quads("slots", holes, m["cm2_void"])]


def flank(m, sx):
    """Channel between the towers seen from the side: a plain recessed sheet with its own cap; the band of fins runs across it."""
    x, w = lay.SIDE - 52, lay.WALL_Y
    b = m["cm2_black"]
    z0, z1 = lay.CUBES[0][1] - 2, lay.CUBES[1][0] + 1
    out = [geo.box("flank_cap", (48, 2 * w - 1, 40), (sx * (lay.SIDE - 34), 0, lay.H - 48), b, 1.0, 2)]
    for a, c in ((138, z0), (z1, lay.H - 8)):
        out.append(geo.box("flank", (30, 2 * w, c - a), (sx * (x - 15), 0, a), b, 0))
    f, edge = [], []
    for i in range(-3, 4):
        front, sides = blade(
            lambda p, d, z: (sx * (lay.FIN_X - d), p, z), i * lay.PITCH, i * lay.PITCH, z0, z1, lay.FIN_DEEP, (sx, 0, 0)
        )
        edge.append(front)
        f += sides
    back = geo.box(
        "flank_back", (3, 2 * w - 1, z1 - z0), (sx * (lay.FIN_X - lay.FIN_DEEP - 2.5), 0, z0), m["cm2_void"], 0
    )
    return [*out, quads("flank_fins", f, m["cm2_fin"]), quads("edges", edge, m["cm2_edge"]), back]


def cross(m):
    """Dark floor and roof of the channels."""
    z = lay.H - 60
    a, b, c, d = lay.WALL_X, lay.WALL_Y, lay.FACE - 90, lay.SIDE - 60
    f = []
    for x, y in ((a, c), (d, b)):
        f.append(
            ([(-x, -y, z - (x == d)), (x, -y, z - (x == d)), (x, y, z - (x == d)), (-x, y, z - (x == d))], (0, 0, 1))
        )
    core = [
        geo.box("base_core", size, (0, 0, 14), m["cm2_void"], 0)
        for size in ((10, 2 * lay.BASE[2] - 40, 120), (2 * lay.BASE[1] - 40, 10, 120))
    ]
    return [quads("cross", f, m["cm2_void"]), *core]


def base(m, t, rect):
    """Base of a tower: fans and supplies behind perforated sheets."""
    sx, sy = t
    x0, x1, y1, z0, z1 = lay.BASE
    out = [slab("base", t, (x0, x1), (2, y1), (z0, z1 + 8), m["cm2_black"], 1.2)]
    e, f, n = 14, [], 6
    for i in range(n):
        a, b = (x0 + e + (x1 - x0 - 2 * e) * j / n for j in (i, i + 1))
        y = sy * (y1 + 0.5)
        f.append(
            ([(sx * a, y, z0 + e), (sx * b, y, z0 + e), (sx * b, y, z1 - 8), (sx * a, y, z1 - 8)], (0, sy, 0), rect)
        )
        a, b = (2 + e + (y1 - 2 - 2 * e) * j / n for j in (i, i + 1))
        x = sx * (x1 + 0.5)
        f.append(
            ([(x, sy * a, z0 + e), (x, sy * b, z0 + e), (x, sy * b, z1 - 8), (x, sy * a, z1 - 8)], (sx, 0, 0), rect)
        )
    out.append(quads("base_sheet", f, m["print"]))
    for x in (60, 530):
        for y in (60, 580):
            out.append(geo.cylinder("caster", 11, 0, z0 + 1, "z", m["cm2_void"], (sx * x, sy * y), 8))
    return out
