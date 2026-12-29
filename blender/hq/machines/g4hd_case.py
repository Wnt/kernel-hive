"""Case of the Power Mac G4 (FW 800): the shell of g4_shell.py in silver grey with this model's front and rear, its steel lining, and the
plain solids of the far version. Tower's own frame."""

import math

import geo

try:
    from mathutils import Matrix
except ImportError:  # the pictures are drawn outside Blender
    Matrix = None

from machines import g4_shell as sh
from machines import g4hd_front as front
from machines import g4hd_live as live
from machines import g4hd_rear as rear


def handle(m, sy, sz):
    """One clear handle: the arch and the feet of g4_shell.py, but smooth inside, without the six grooves."""
    nth, n = 18, 5
    ths = [math.pi * i / nth for i in range(nth + 1)]

    def normal(t, th):
        d = 1e-3
        a = sh._arch(min(1, t + d), th) - sh._arch(max(0, t - d), th)
        b = sh._arch(t, min(math.pi, th + d)) - sh._arch(t, max(0, th - d))
        v = a.cross(b).normalized()
        return v if v.dot(sh._arch(t, th) - geo.Vector((0, -174, 160))) > 0 else -v

    def thick(t, th):
        g = max(0.0, min(1.0, (0.84 - math.sin(th)) / 0.3))
        return 3.0 + 3.6 * math.sin(math.pi * t) ** 0.5 + 6.5 * g * g * (3 - 2 * g)  # a soft bar on two blocks

    bm = geo.bmesh.new()
    a = [[bm.verts.new(sh._arch(i / n, th)) for th in ths] for i in range(n + 1)]
    b = [[bm.verts.new(sh._arch(i / n, th) - normal(i / n, th) * thick(i / n, th)) for th in ths] for i in range(n + 1)]
    lay = bm.loops.layers.uv.new("art")

    def add(vs, k):
        for lp in bm.faces.new(vs).loops:
            lp[lay].uv = (k, 0.5)

    for i in range(n):
        for j in range(nth):
            foot = not 4 <= j < nth - 4
            add((a[i][j], a[i][j + 1], a[i + 1][j + 1], a[i + 1][j]), 0.26 if foot else 0.18)
            add((b[i][j], b[i + 1][j], b[i + 1][j + 1], b[i][j + 1]), 0.26 if foot else (0.4, 0.14, 0.08, 0.14, 0.4)[i])
    for j in range(nth):
        for i in (0, n):
            add((a[i][j], a[i][j + 1], b[i][j + 1], b[i][j]), 0.44)
    for j in (0, nth):
        for i in range(n):
            add((a[i][j], a[i + 1][j], b[i + 1][j], b[i][j]), 0.44)
    bm.verts.index_update()
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bar = geo._link("handle", bm, m["hclear"])
    geo.shade(bar, math.radians(50))
    parts = [bar, *sh._foot(m, -1, normal), *sh._foot(m, 1, normal)]
    flip = Matrix(((1, 0, 0, 0), (0, -sy, 0, 0), (0, 0, sz, sh.MID), (0, 0, 0, 1)))
    for p in parts:
        p.data.transform(flip)
        if sy * sz > 0:
            p.data.flip_normals()
    return parts


def side(m, arts, s, latch):
    """Side panel of g4_shell.py without the inner sheet that the steel hides, and with a clear pull ring."""
    parts = sh.side_panel(m, arts, s, latch)
    sh.gut(parts[0], lambda p: abs(p.y) < 182 and 48 < p.z < 384 and sh.side_x(p.z - sh.MID, p.y) - abs(p.x) > 1.6)
    if latch:
        rear.tone(next(o for o in parts if o.name.startswith("l_ring")), 0.36)
    return parts


def steelwork(m, arts):
    """Sheet-metal lining of the case: far wall, front bulkhead, top, underside."""
    wall = [(-172, 96), (-122, 64), (122, 64), (172, 96), (172, 336), (122, 366), (-122, 366), (-172, 336)]
    out = [geo.prism("c_wall", wall, "x", -89, -88, m["steel"])]
    bulkhead = geo.box("c_front", (176, 1.0, 296), (0, -161, 60), m["steel"], 0)
    geo.cut(bulkhead, [geo.box("c", (149, 9, 86), (0, -161, 164), None, 0)])  # the drives look through it
    out.append(bulkhead)
    out.append(geo.box("c_top", (160, 280, 1.0), (0, 0, 386), m["steel"], 0))
    ys = [-150, -120, -60, 0, 60, 120, 150]

    def half(y):
        return sh.side_x(sh.MID - 37, y) - 4.5

    out.append(
        geo.prism(
            "c_floor", [(half(y), y) for y in ys] + [(-half(y), y) for y in reversed(ys)], "z", 38.0, 39.0, m["steel"]
        )
    )
    out.append(
        geo.wrap_decal(
            "c_under",
            lambda u, v: geo.Vector((2 * u * half(300 * v), -300 * v, 37.4)),
            m["sheet"],
            arts["under"][0],
            1,
            6,
        )
    )
    for z in (52, 372):
        out.append(geo.box("c_rail", (8, 270, 12), (84, 0, z), m["steel"], 0))
    return out


def door_lining(m):
    q = [(-172, 92), (-122, 66), (122, 66), (150, 80), (150, 352), (122, 366), (-122, 366), (-172, 340)]
    out = [geo.prism("d_wall", q, "x", 90, 91, m["steel"])]
    big, small = ([(y * k, 216 + (z - 216) * k) for y, z in q] for k in (1.0, 0.985))
    out.append(
        geo.loft(
            "d_flange",
            [geo.yz(big, 90.5), geo.yz(big, 81), geo.yz(small, 81), geo.yz(small, 90.5)],
            m["steel"],
            False,
            False,
        )
    )
    return out


def tower(m, arts):
    """(parts that stay, parts of the side door)"""
    g = m["shell"]
    body = [sh.blue("front", "end", -1, g), sh.blue("lid", "lid", 1, g)]
    body += [sh.blue("foot", "lid", -1, g, -1, -0.71), sh.blue("foot", "lid", -1, g, 0.71, 1)]
    front.openings(body[0])
    sh.gut(
        body[0], lambda p: abs(p.x) < 97 and 52 < p.z < 380 and -front.y_at(p.z) + p.y > 1.6
    )  # behind it stands the steel front
    fixed, door = rear.face(m)
    body += fixed
    sh.gut(body[1], lambda p: abs(p.x) < 79 and abs(p.y) < 138 and p.z < sh.MID + sh.face("lid", p.x, p.y) - 1.6)
    stay, hatch = front.front(m, arts)
    body += stay + hatch + live.drive(m) + live.tray(m) + rear.fixed_face(m, arts) + steelwork(m, arts)
    body += side(m, arts, -1, False)
    for sy in (-1, 1):
        for sz in (-1, 1):
            body += handle(m, sy, sz)
            for sx in (-1, 1):
                body += [fn(sx, sy, sz, m["rear"] if sy > 0 else g) for fn in (sh.cheek, sh.curtain)]
    return body, door + side(m, arts, 1, True) + rear.door_parts(m, arts) + door_lining(m)


def far(m):
    """The shell of the far version with its four arches."""
    k, ob = m["shell"], []
    q = [(-197, 82), (-178, 43), (-148, 30), (-90, 37), (90, 37), (148, 30), (178, 43), (197, 82), (191, 130), (191, 302), (197, 350), (178, 389), (148, 402), (90, 395), (-90, 395), (-148, 402), (-178, 389),
         (-197, 350), (-191, 302), (-191, 130)]  # fmt: skip
    loops = []
    for s in (-1, 1):
        lp = [geo.Vector((s * (sh.CORNER + 1 if abs(y) == 178 else sh.side_x(z - sh.MID, y)), y, z)) for y, z in q]
        inner = [
            geo.Vector((s * sh.side_x((z - sh.MID) * 0.6, y * 0.6), y * 0.6, sh.MID + (z - sh.MID) * 0.6)) for y, z in q
        ]
        loops += [inner, lp] if s < 0 else [lp, inner]
    ob.append(geo.loft("f", loops, k))
    for sy in (-1, 1):
        for sz in (-1, 1):
            rows = []
            for i in range(9):
                th = math.pi * i / 8
                a, b = sh._arch(0.0, th), sh._arch(1.0, th)
                n = geo.Vector((-5.0 * math.cos(th), 3.2, -3.2))
                rows.append([geo.Vector((p.x, -sy * p.y, sh.MID + sz * p.z)) for p in (a, b, b + n, a + n)])
            ob.append(geo.loft("f", rows, k, False, False))
    return ob


__all__ = ["door_lining", "far", "steelwork", "tower"]
