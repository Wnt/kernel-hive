"""Chassis of the Power Macintosh 9500: the plastic drive cage in one piece with the wall that carries the fan guard, the shelf of the power
supply, the ribbed lower front and the posts, on the lined base. Computer's own frame (case.py). Heights and widths were read off two
photos whose cameras were solved against the closed model: sources.md, "Inside"."""

import math
from contextlib import contextmanager

import geo
from machines.pm9500 import case
from machines.pm9500 import layout as lay
from machines.pm9500 import rear
from machines.quadra800 import case as q8
from machines.quadra800 import open_frame as frm
from machines.ibm5160.boards import Kit

XL, XP, XR = (
    frm.XL,
    frm.XP,
    frm.XR,
)  # outside of the left wall, right face of the partition, right edge of the front strip
F, B, T = 18.0, 165.0, 2.5  # front and back of the drive cage, thickness of its walls
TOP, LOW = 369.6, 190.6
SHELVES = (325.2, 259.0, 193.0)
PSU = (-82.0, 45.4, 224.0, 374.6, 207.6, 369.4)  # x0, x1, y0, y1, z0, z1
FAN = (299.0, 288.6)  # axis of the fan in the supply: y, z
POST = lay.at(162.5, 104)
CLIPS = (123.0, 285.0)  # y of the two clips that hold the board's upper edge


@contextmanager
def swapped(module, **new):
    """The Quadra 800's functions with this machine's measures."""
    old = {n: getattr(module, n) for n in new}
    for n, v in new.items():
        setattr(module, n, v)
    try:
        yield
    finally:
        for n, v in old.items():
            setattr(module, n, v)


def left_wall(m):
    k = m["frame"]
    pts = [(F, 14), (F + 17, 14), (F + 17, LOW), (B, LOW), (B, 265), (157, 265), (157, 282), (147, 282), (147, 304), (157, 304), (157, 318), (164, 318), (164, 350), (172, 352), (172, TOP), (F, TOP)]  # fmt: skip
    ob = geo.prism("cage", pts, "x", XL, XL + T, k)
    x = XL + 1
    tools = [frm.slot(y, 341.4, 5.4, 20, x) for y in (30, 63, 97, 132)]
    tools += [frm.slot(32 + 9.7 * i, z, 5.0, 19, x) for i in range(7) for z in (278, 208)]
    tools += [
        geo.box("c", (12, 28, 40), (x, 120, 272.6), None, 0),
        geo.prism("c", [(106, 206), (118, 212), (155, 212), (155, 244), (106, 244)], "x", x - 6, x + 6, None),
    ]
    geo.cut(ob, tools, k)
    geo.bevel(ob, 0.5, 1, 40)
    return [ob, geo.cylinder("cageboss", 8, XL - 0.8, XL + 0.2, "x", k, (146, 337), 24, 0.4)]


def partition(m):
    """Wall between the drives and the logic board, on to the rear past the fan."""
    k, x = m["frame"], XP - 1
    z0 = PSU[4] - 3.4
    pts = [
        (F, 14),
        (F + 12, 14),
        (F + 12, LOW),
        (205, LOW),
        (205, z0),
        (374, z0),
        (374, TOP - 3),
        (222, TOP - 3),
        (222, TOP),
        (F, TOP),
    ]
    ob = geo.prism("partition", pts, "x", XP - T, XP, k)
    tools = [frm.slot(62 + 9.0 * i, 283, 5.2, 18, x) for i in range(6)]
    tools += [
        geo.box("c", (12, 26, 27), (x, 142, 270), None, 0),
        geo.box("c", (12, 26, 22), (x, 180, 272), None, 0),
        geo.box("c", (12, 78, 30), (x, 74, 206), None, 0),
    ]
    tools += [
        geo.prism("c", frm.octag(*FAN, 57, 19), "x", XP - 9, XP + 6, None),
        geo.box("c", (12, 40, 22), (x, 192, 345), None, 0),
    ]
    tools += [geo.box("c", (12, 30, 5), (x, y, z0 + 10), None, 0) for y in (238, 340)]
    geo.cut(ob, tools, k)
    geo.bevel(ob, 0.5, 1, 40)
    out = [ob]
    (y, z), h = POST, lay.X - 1.8 - XP  # post of the board's screw

    def ring(r, xx):
        return geo.yz([(y + r * math.cos(math.pi * i / 6), z + r * math.sin(math.pi * i / 6)) for i in range(12)], xx)

    out.append(geo.loft("post", [ring(6.4, XP - 0.5), ring(4.6, XP + 6), ring(4.2, XP + h)], k))
    for yy, za in ((92, LOW - 1), (215, z0 - 1)):  # gussets under the wall, short of the cards
        out.append(
            geo.prism(
                "gusset",
                [(XP - 1, yy - 18), (XP + 18, yy - 5), (XP + 18, yy + 4), (XP - 1, yy + 14)],
                "z",
                za,
                za + 2.2,
                k,
                0.3,
                1,
            )
        )
    for yy in CLIPS:  # out under the drives, up past the edge of the board and over it
        out.append(geo.box("boardclip", (16, 9, 2.0), (XP + 6, yy, TOP - 2.0), k, 0.3, 1))
        out.append(geo.box("boardclip", (2.4, 9, 10.4), (XP + 12.8, yy, TOP - 2.0), k, 0.3, 1))
        out.append(geo.box("boardclip", (33, 9, 2.0), (XP + 28, yy, 376.6), k, 0.3, 1))
        out.append(geo.box("boardclip", (3.0, 9, 3.4), (XP + 43.2, yy, 376.2), k, 0.5, 1))
    with swapped(frm, FAN=FAN):
        return out + frm.guard(m)


def shelves(m):
    k, xa, xb = m["frame"], XL + 1, XP - 1
    cx, w = (xa + xb) / 2, xb - xa
    c0 = q8.BX - 1.0
    top = geo.box("cagetop", (w, 168 - F, T), (cx, (168 + F) / 2, TOP - T), k, 0)
    geo.cut(top, [geo.box("c", (104, 100, 9), (cx + 2, 102, TOP - 6), None, 0)], k)
    out = [top, geo.box("cageclip", (44, 12, 1.8), (cx + 2, F + 5, TOP + 0.4), k, 0.5, 1)]
    out += [geo.box("cagerail", (4, 130, 1.8), (x, 90, TOP - 0.2), k, 0.4, 1) for x in (cx - 58, cx + 60)]
    for i, z in enumerate(SHELVES):
        s = geo.box("shelf", (w, B - F - 4, T), (cx, (B + F - 4) / 2, z - T), k, 0)
        cuts = []
        for q in (
            -1,
            1,
        ):  # long springy tongue between two deep V-shaped cuts, a raised guide along the outer edge of each cut
            v = [(c0 + q * a, F + b) for a, b in ((31, -4), (18, -4), (13, 60), (24, 84), (27, 84))]
            cuts.append(geo.prism("c", v if q < 0 else v[::-1], "z", z - 9, z + 6, None))
            g = [(c0 + q * a, F + b) for a, b in ((35, 0), (33, 2), (28, 84), (30, 84))]
            out.append(geo.prism("shelfguide", g if q < 0 else g[::-1], "z", z - 0.4, z + 2.8, k, 0.4, 1))
        geo.cut(s, cuts, k)
        out += [s, geo.box("shelfhook", (14, 3, 3.0), (c0, F + 7, z - 0.4), k, 0.5, 1)]
        out += [
            geo.box("shelfrail", (1.8, B - F - 14, 3.2), (x, (B + F) / 2 - 2, z - 0.3), k, 0.3, 1)
            for x in (cx - 56, cx + 58)
        ]
    for z in (224, 291, 344):  # small bosses along the left wall of the bays
        out += [
            geo.cylinder("baydent", 2.6, XL + T - 0.4, XL + T + 1.6, "x", k, (F + 5, z + d), 10, 0.8)
            for d in (-16, -8, 0, 8, 16)
        ]
    return out + low_front(m, cx, w)


def low_front(m, cx, w):
    """Closed front under the drives: a sunk wall with ribs, a row of tabs, two catches and boxes that stand out at the foot."""
    k = m["frame"]
    out = [geo.box("lowfront", (w, 2.2, LOW - 16), (cx, F + 11, 14), k, 0)]
    out += [geo.box("lowrib", (T, 12, LOW - 16), (x, F + 5.4, 14), k, 0.3, 1) for x in (cx - 22, cx + 24)]
    out += [geo.box("lowrib", (w, 12, T), (cx, F + 5.4, z), k, 0.3, 1) for z in (157, 97)]
    out += [
        geo.box("lowtab", (2.0, 12, 8), (x, F + 5.4, 158), k, 0.3, 1)
        for x in (cx - 52, cx - 38, cx - 12, cx + 1, cx + 14, cx + 36, cx + 50)
    ]
    out += [geo.box("lowtab", (5, 12, 4), (cx - 40 + 16 * i, F + 5.4, 94), k, 0.3, 1) for i in range(6)]
    for x, z in ((cx - 56, 103), (cx + 48, 106)):
        out.append(geo.box("lowlatch", (12, 9, 6), (x, F + 3.6, z), k, 0.5, 1))
    for x, a, z1 in ((cx - 56, 26, 52), (cx + 47, 38, 72)):
        box = geo.box("lowbox", (a, 12, z1 - 14), (x, F + 5.6, 14), k, 0.4, 1)
        out += [
            box,
            geo.box("lowmark", (11, 0.5, 1.4), (x - 1, F - 0.5, z1 - 14), m["black"], 0),
            geo.box("lowmark", (2.6, 0.5, 4), (x - 5, F - 0.5, z1 - 17), m["black"], 0),
        ]
    # guide for the front ends of long cards: an upright with a rib beside every slot
    out.append(geo.box("cardguide", (92, 2.2, 96), (0, 64, LOW - 96), k, 0.3, 1))
    out += [geo.box("cardguide", (92, 34, 2.0), (0, 47, z), k, 0) for z in (LOW - 96, LOW - 3)]
    for i in range(5):
        z = lay.ZT - lay.PCIS[i] + 10.2
        out += [geo.box("cardguide", (30, 9, 2.0), (x, 69, z), k, 0.3, 1) for x in (-28, 26)]
    return out


def strip(m, arts):
    """Slanting wall right of the drives, its shelves, the post with the clip of the lamp, and the lamp's own lead."""
    k = m["frame"]
    wall = geo.prism("strip", [(XR - 2.5, F + 2), (XR, F + 4), (XP + 1, 64), (XP - 0.5, 60.6)], "z", 14, TOP, k)
    geo.cut(
        wall,
        [
            geo.box("c", (24, 30, 40), (78, 28, 27), None, 0),
            geo.box("c", (10, 26, 26), (82, 26, 300), None, 0),
            geo.box("c", (12, 26, 14), (80, 26, 142), None, 0),
        ],
        k,
    )
    out = [wall]
    for z in (338, 282, 236, 172, 100):
        out.append(
            geo.prism("striprib", [(XP - 1, F + 6), (XP + 24, F + 2), (XR - 2, F + 3), (XP, 62)], "z", z, z + 2.2, k)
        )
    out.append(geo.box("strippost", (5, 6, TOP - 78), (XR - 2.5, F + 3, 78), k, 0.5, 1))
    out += [geo.box("stripclip", (8, 8, 4), (XR, F + 6, z), k, 0.5, 1) for z in (120, 150, 292, 316, 356)]
    lx, lz = case.LED
    out.append(geo.box("ledarm", (12, 3, 20), (lx, F + 1.5, lz - 6), k, 0.6, 1))
    q = Kit(arts["in"])
    q.at(lx, F, lz).tube([(0.4, -6), (1.2, -5.6), (1.8, -4.4), (1.8, 0)], "led", "y", 12)
    q.at(lx - 3, F + 6, lz - 3).box(9, 7, 6, "ledred")
    y, z = lay.at((lay.LEDS[0] + lay.LEDS[2]) / 2, (lay.LEDS[1] + lay.LEDS[3]) / 2)
    for i, c in enumerate(("wred", "wpink", "wgrey")):
        s = i - 1
        q.at().lead(
            [
                (lx - 3 + s * 1.8, F + 9, lz),
                (lx - 6 + s * 1.8, 34, lz + 2 + s),
                (68 + s, 44, lz + 5),
                (60, 56 + s, lz + 6),
                (62, y - 3 + s, z + 3),
                (68, y + s * 2.2, z),
            ],
            0.75,
            c,
            5,
            5,
        )
    q.at(68, y, z, 0, 90).box(9, 8, 6, "ledred", floor=True)
    return [*out, q.make("bits_ledlead", m["inside"])]


def psu_shelf(m):
    k, (_x0, x1, _y0, y1, z0, z1) = m["frame"], PSU
    xl, zs = -86.6, z0 - 0.9 - T
    out = [
        geo.box("psushelf", (x1 - xl + 2, y1 - 206, T), ((x1 + xl) / 2 + 1, (y1 + 206) / 2, zs), k, 0.4, 1),
        geo.box("psulip", (T, 10, 9), (xl + 2, 206.6, z0 - 3), k, 0.4, 1),
        geo.box("psulip", (115, T, 7), (-16, 208, z0 - 3), k, 0.4, 1),
        geo.box("psupost", (8.6, 1.8, z1 + 2 - zs), (xl + 4.3, y1 + 1.4, zs), k, 0),
        geo.box("psuleg", (5, 9, zs - 13), (xl + 3, 368, 14), k, 0.4, 1),  # the leg that carries the shelf at the rear
        geo.box(
            "boardpost", (5, 9, 146), (73.4, 353, 14), k, 0.4, 1
        ),  # upright before the rear end of the card sockets
    ]
    # guides of the processor card: a forked box on the leg at the rear, two lips under the wall in front
    yr, zc = lay.YR, lay.ZT - lay.CPU[2]
    out += [geo.box("cpuguide", (20, 7, 9), (-74, yr - 9.4, z), k, 0.4, 1) for z in (zc + 2.2, zc - 11.2)]
    out += [geo.box("cpuguide", (18, 6, 6.6), (38, 175.8, z), k, 0.4, 1) for z in (zc + 1.6, zc - 8.2)]
    out.append(geo.box("cpuguide", (18, 3, LOW - zc + 10), (38, 172.4, zc - 8.2), k, 0.4, 1))
    for y in (FANLEGS[0] - 5, FANLEGS[1] + 5):  # lips that the latches of the fan's bracket grip
        out.append(geo.box("fanlip", (18, 3, 4), (-60, y, zs - 3.6), k, 0.3, 1))
    return out


FANLEGS = (226.0, 308.0)


def fan_stays(m):
    """Two stays on the base, on which the feet of the case fan turn."""
    k = m["case"]
    out = []
    for y in (241, 293):
        out += [
            geo.box("stay", (9, 4, 7), (-62, y + 6.4, 14.4), k, 0.4, 1),
            geo.cylinder("stay", 2.0, y - 2, y + 6.4, "y", k, (-62, 18.6), 12, 0.3),
        ]
    return out


def shield(m):
    """Sheet metal inside the rear panel, behind the slots, with its springs and the bars between them."""
    s, k = m["lining"], m["case"]
    x0, x1, z1 = 98 - 131, 98 - 26, case.Z1
    lo, hi = z1 - rear.SLOTS[-1] - 13, z1 - rear.SLOTS[0] + 13
    sheet = geo.box("shieldsheet", (x1 - x0, 0.7, hi - lo), ((x0 + x1) / 2, 383.2, lo), s, 0)
    xm = 98 - 76.0
    geo.cut(sheet, [geo.box("c", (94, 8, 12.6), (xm, 383, z1 - h - 6.3), None, 0) for h in rear.SLOTS], s)
    out = [sheet, geo.box("shieldsheet", (90, 0.7, 34), (-6, 377.6, hi + 2), s, 0)]
    for h in rear.SLOTS:
        z = z1 - h
        out.append(geo.box("coverbar", (100, 5, 2.0), (xm, 374.6, z - 10.8), k, 0.4, 1))
        out.append(geo.box("latch", (9, 13, 3.0), (x0 - 1, 371, z - 2), k, 0.6, 1))
    out += [geo.box("panelrib", (184, 4, 2), (0, 376, z), k, 0.4, 1) for z in (20, 415)]
    x, z = rear.at(*rear.PORTS["video"])
    out.append(geo.box("blankback", (17, 0.8, 46), (x, 374.8, z - 23), k, 0))  # inner side of the closed video opening
    # dark room behind the two lock slots of the block
    x = 98 - 167.5
    return [
        *out,
        geo.box("dark", (12, 0.6, 46), (x, 380, z1 - 404), m["void"], 0),
        geo.box("lockbox", (14, 1.2, 48), (x, 378.9, z1 - 405), k, 0),
    ]


def dark_cover(m):
    """Dark sheets close behind the louvres and the holes of the cover, where the closed machine shows none of its inside."""
    v, y0, n = m["void"], q8.Y0, 8
    out = [geo.box("dark", (122, 92, 0.6), (q8.DISH[0], 298, case.Z1 - 4.6), v, 0)]
    for q in (-1, 1):
        out.append(geo.box("dark", (0.6, 338, 60), (q * (case.HW - 1.6), y0 + 178, 27.5), v, 0))
        for c in case.BUMPS:
            ys = [c + case.ROUND * t / n for t in range(-n, n + 1)]
            pts = [
                (q * (case.HW - 2), ys[0]),
                *((q * (case.HW + case.dome(y, 40) - 0.9), y) for y in ys),
                (q * (case.HW - 2), ys[-1]),
            ]
            out.append(geo.prism("dark", pts if q > 0 else pts[::-1], "z", 27.5, 87.5, v))
    return out


def brace(m):
    """Chassis support brace between the cage and the power supply, a flat box open to the outside."""
    k = m["case"]
    y0, y1, z0, z1 = 166.4, 223.0, 321.0, 352.0
    ob = geo.box("brace", (16, y1 - y0, z1 - z0), (XL + 8.4, (y0 + y1) / 2, z0), k, 0)
    geo.cut(ob, [geo.box("c", (14.4, y1 - y0 - 5, z1 - z0 - 5), (XL + 6, (y0 + y1) / 2, z0 + 2.5), None, 0)], k)
    geo.bevel(ob, 0.5, 1, 40)
    return [ob, geo.box("brace", (12, 6, 12), (XL + 8, y0 + 8, z0 + 9), k, 0.5, 1)]


def chassis(m, arts):
    return [*left_wall(m), *partition(m), *shelves(m), *strip(m, arts), *psu_shelf(m)]


def base(m):
    return [*frm.lining(m), *fan_stays(m)]


def lattice(name, x0, x1, ys, zs, flare, mat):
    """Plate between x0 and x1 with a window in every second field of the grid ys x zs; the windows widen towards x1."""
    import bmesh
    import bpy

    bm = bmesh.new()
    ny, nz = len(ys), len(zs)

    def line(v, i, wide):
        return v[i] if not wide or i in (0, len(v) - 1) else v[i] + (-flare if i % 2 else flare)

    grid = [
        [[bm.verts.new((x, line(ys, i, w), line(zs, j, w))) for j in range(nz)] for i in range(ny)]
        for x, w in ((x0, False), (x1, True))
    ]
    a, b = grid
    solid = {(i, j) for i in range(ny - 1) for j in range(nz - 1) if not (i % 2 and j % 2)}
    for i, j in solid:
        bm.faces.new((a[i][j], a[i][j + 1], a[i + 1][j + 1], a[i + 1][j]))
        bm.faces.new((b[i][j], b[i + 1][j], b[i + 1][j + 1], b[i][j + 1]))
        for (di, dj), p, q in (
            ((-1, 0), (i, j), (i, j + 1)),
            ((1, 0), (i + 1, j + 1), (i + 1, j)),
            ((0, -1), (i + 1, j), (i, j)),
            ((0, 1), (i, j + 1), (i + 1, j + 1)),
        ):
            if (i + di, j + dj) not in solid:
                bm.faces.new((a[p[0]][p[1]], b[p[0]][p[1]], b[q[0]][q[1]], a[q[0]][q[1]]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def guard(m):
    """Carrier of the logic board: a plastic frame outside it with windows in three rows, a narrow column of them at the rear."""
    k, (x0, x1) = m["frame"], (82.6, 91.4)
    ob = lattice(
        "guard",
        x0,
        x1,
        (52, 71.5, 202.5, 222, 301, 319.5, 339.5, 357),
        (45, 75, 131, 154, 243.5, 267, 358.5, 377.4),
        3.0,
        k,
    )
    tools = [geo.box("c", (20, 19, 12), (87, y + 3, 371), None, 0) for y in CLIPS]  # room for the clips
    tools += [geo.box("c", (20, 7, h), (87, 52, z), None, 0) for z, h in ((288, 26), (100, 40))]
    geo.cut(ob, tools, k)
    geo.bevel(ob, 0.5, 1, 40)
    out = [ob]
    y, z = POST
    out.append(geo.cylinder("guardboss", 7.4, x1 - 1.0, x1 + 0.8, "x", k, (y, z), 24, 0.6))
    out.append(geo.box("guardrib", (2.0, 1.8, 330), (x1 + 0.8, 302.4, 46), k, 0.4, 1))
    for z, h in ((302, 20), (106, 28)):  # finger tabs at the front edge, each with its hole
        tab = geo.box("guardtab", (6, 9, h), (87, 49, z - 4), k, 0)
        geo.cut(tab, [geo.box("c", (20, 5, h - 8), (87, 49.6, z), None, 0)], k)
        out.append(tab)
    out += [geo.box("guardhook", (9.6, 7, 4), (83, y, z), k, 0.5, 1) for y, z in ((56, 349), (56, 62), (342, 62))]
    return out


def guard_screw(m):
    y, z = POST
    return [
        geo.cylinder("gscrew", 3.6, 91.8, 94.0, "x", m["steel"], (y, z), 18, 0.5),
        geo.cylinder("gscrew", 1.7, 66, 92, "x", m["steel"], (y, z), 10),
    ]


def actuator(m):
    """Power actuator: a small plastic frame in the lower front corner; its round pin meets the button of the front."""
    k, (bx, bz) = m["frame"], case.BUTTON
    pin = [
        geo.cylinder("actuator", r, a, b, "y", k, (bx, bz), 20, 0.4) for r, a, b in ((2.4, 21, 40), (4.6, 18.8, 21.4))
    ]
    return [
        *pin,
        geo.box("actuator", (3.0, 26, 26), (74.4, 48, 32), k, 0.5, 1),
        geo.box("actuator", (14, 2.4, 22), (79.4, 36.6, 33), k, 0.4, 1),
        geo.box("actuator", (3.0, 24, 7), (72.6, 72, 42.4), k, 0.5, 1),  # arm to the switch on the board
        geo.box("actuator", (9, 5, 3), (77, 40, 58), k, 0.4, 1),
        geo.box("actuator", (9, 5, 3), (77, 40, 29), k, 0.4, 1),
    ]
