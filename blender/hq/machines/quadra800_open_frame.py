"""Chassis of the Quadra 800: the plastic drive cage in one piece with the wall that carries the fan guard, on the lined base.
Computer's own frame (quadra800_case.py). Heights and widths: quadra800.sources.md, "Inside"."""

import math

import geo
from machines import quadra800_case as case
from machines import quadra800_layout as lay
from machines import quadra800_rear as rear
from machines.ibm5160_boards import Kit
from machines.quadra800_open_units import FAN, PSU

XL, XP, XR = -91.8, 49.0, 88.0  # outside of the left wall, right face of the partition, right edge of the front strip
F, B = 18.0, 166.0  # front and back of the drive cage
TOP = 304.0
SHELVES = (253.4, 193.0, 117.0)
T = 2.5


def slot(y, z, w, h, x):
    return geo.prism("c", geo.rrect(w, h, min(w, h) / 2 - 0.01, 3, y, z), "x", x - 6, x + 6, None)


def left_wall(m):
    k = m["frame"]
    pts = [(F, 14), (F + 9, 14), (F + 9, 108), (150, 108), (158, 116), (158, 124), (164, 124), (164, 196), (158, 196), (158, 222), (B, 222), (B, 250), (172, 250), (172, 262),
           (166, 262), (166, 284), (173, 284), (173, TOP), (F, TOP)]  # fmt: skip
    ob = geo.prism("cage", pts, "x", XL, XL + T, k)
    x = XL + 1
    tools = [slot(y, 278, 6.4, 27, x) for y in (36, 71, 106, 141)]
    tools += [slot(38 + 10.3 * i, z, 6.0, h, x) for i in range(7) for z, h in ((206, 25), (132, 25))]
    tools += [geo.box("c", (12, 28, 48), (x, 126, 197), None, 0), geo.box("c", (12, 44, 43), (x, 128, 124), None, 0)]
    geo.cut(ob, tools, k)
    geo.bevel(ob, 0.5, 1, 40)
    out = [ob]
    for y, z in ((150, 240), (150, 118)):
        out.append(geo.cylinder("cageboss", 8, XL - 0.8, XL + 0.2, "x", k, (y, z), 24, 0.4))
    return out


def partition(m):
    """Wall between the drives and the board, on to the rear past the fan."""
    k = m["frame"]
    pts = [
        (F, 14),
        (F + 12, 14),
        (F + 12, 104),
        (205, 104),
        (205, 119),
        (374, 119),
        (374, 296),
        (222, 296),
        (222, 302),
        (200, 302),
        (200, TOP),
        (F, TOP),
    ]
    ob = geo.prism("partition", pts, "x", XP - T, XP, k)
    x = XP - 1
    tools = [slot(66 + 9.3 * i, z, 5.4, h, x) for i in range(12) for z, h in ((212, 20), (145, 18))]
    tools += [slot(84 + 9.3 * i, 118, 5.6, 22, x) for i in range(4)] + [
        slot(y, 278, 5.6, 22, x) for y in (95, 126, 159)
    ]
    tools += [geo.prism("c", octag(*FAN, 57, 19), "x", XP - 9, XP + 6, None), geo.box("c", (12, 40, 27), (x, 186, 262), None, 0),
              geo.box("c", (12, 30, 6), (x, 236, 126), None, 0), geo.box("c", (12, 30, 6), (x, 344, 126), None, 0)]  # fmt: skip
    geo.cut(ob, tools, k)
    geo.bevel(ob, 0.5, 1, 40)
    out = [ob]
    for y, z, h in ((214.1, lay.at(0, 171)[1], 29.6),):  # post of the board's screw
        out.append(
            geo.loft(
                "post",
                [
                    geo.yz(
                        [(y + r * math.cos(math.pi * i / 6), z + r * math.sin(math.pi * i / 6)) for i in range(12)], xx
                    )
                    for r, xx in ((7, XP - 0.5), (4.6, XP + 6), (4.2, XP + h))
                ],
                k,
            )
        )
        out.append(geo.box("post", (h * 0.7, 1.8, 18), (XP + h * 0.35, y, z - 9), k, 0.3, 1))
    # gussets with a lip at the tip: one half way up, one at the step of the lower edge, which ends before the heat sink
    for y, z, h in ((92, 170, 24), (190, 102.4, 22)):
        plan = [(XP - 1, y - 18), (XP + h, y - 5), (XP + h, y + 4), (XP + 9, y + 6), (XP - 1, y + 14)]
        out.append(geo.prism("gusset", plan, "z", z, z + 2.2, k, 0.3, 1))
        out.append(geo.box("gusset", (2.4, 9, 8), (XP + h - 1.2, y - 0.5, z), k, 0.4, 1))
        out.append(geo.box("gusset", (h * 0.5, 1.8, 8), (XP + h * 0.25, y + 4, z - 6), k, 0.3, 1))
    # clips that hold the board's upper edge
    for y, z, s in ((110, 303, 1), (330, 296, 1)):
        out.append(geo.box("boardclip", (30, 14, 2.2), (XP + 14, y, z - 1), k, 0.4, 1))
        out.append(geo.box("boardclip", (4, 14, 8), (XP + 28, y, z - (1 if s < 0 else 7)), k, 0.5, 1))
    return out + guard(m)


def octag(cy, cz, r, cut):
    c = r - cut
    return [
        (cy - r, cz - c),
        (cy - c, cz - r),
        (cy + c, cz - r),
        (cy + r, cz - c),
        (cy + r, cz + c),
        (cy + c, cz + r),
        (cy - c, cz + r),
        (cy - r, cz + c),
    ]


def guard(m):
    """Finger guard of the fan: hub, three rings and three arms that wind outwards clockwise, seen from the board."""
    k, (cy, cz) = m["frame"], FAN
    out = [geo.cylinder("fanhub", 15, XP - 1.5, XP + 3.0, "x", k, (cy, cz), 24, 0.8)]

    def rod(pts, r, closed=False):
        rings, n = [], len(pts)
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
            b = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]
            dy, dz = b[0] - a[0], b[1] - a[1]
            q = math.hypot(dy, dz)
            ny, nz = -dz / q, dy / q
            rings.append(
                [
                    geo.Vector((XP + 0.4 + r * math.sin(t), p[0] + ny * r * math.cos(t), p[1] + nz * r * math.cos(t)))
                    for t in (j * math.pi / 3 for j in range(6))
                ]
            )
        return geo.loft("fanguard", rings, k, closed=closed)

    for r in (22, 34, 46):
        out.append(
            rod(
                [(cy + r * math.cos(2 * math.pi * i / 36), cz + r * math.sin(2 * math.pi * i / 36)) for i in range(36)],
                1.5,
                True,
            )
        )
    for a in range(3):
        pts = []
        for i in range(13):
            f = i / 12
            t = math.radians(172 + 120 * a - 128 * f**0.9)
            pts.append((cy + (13 + 49 * f) * math.cos(t), cz + (13 + 49 * f) * math.sin(t)))
        out.append(rod(pts, 2.6))
    return out


def shelves(m):
    k, xa, xb = m["frame"], XL + 1, XP - 1
    cx, w = (xa + xb) / 2, xb - xa
    out = []
    top = geo.box("cagetop", (w, 172 - F, T), (cx, (172 + F) / 2, TOP - T), k, 0)
    geo.cut(top, [geo.box("c", (104, 108, 9), (cx + 2, 104, TOP - 6), None, 0)], k)
    out.append(top)
    for x in (cx - 58, cx + 60):  # rails of the CD-ROM drive
        out.append(geo.box("cagerail", (4, 130, 1.8), (x, 92, TOP - 0.2), k, 0.4, 1))
    out.append(geo.box("cageclip", (46, 14, 2.0), (cx + 2, F + 6, TOP + 0.4), k, 0.5, 1))
    for i, z in enumerate(SHELVES):
        s = geo.box("shelf", (w, B - F - 4, T), (cx, (B + F - 4) / 2, z - T), k, 0)
        # long springy tongue between two deep V-shaped cuts, a raised guide along the outer edge of each cut
        c0, up = case.BX - 1.0, 8.0 if i == 2 else 2.8
        cuts, guides = [], []
        for q in (-1, 1):
            v = [(c0 + q * a, F + b) for a, b in ((33, -4), (20, -4), (24, 82), (26, 84), (28, 82))]
            g = [(c0 + q * a, F + b) for a, b in ((35, 0), (33, 2), (28, 84), (30, 84))]
            cuts.append(geo.prism("c", v if q < 0 else v[::-1], "z", z - 9, z + 6, None))
            guides.append(geo.prism("shelfguide", g if q < 0 else g[::-1], "z", z - 0.4, z + up, k, 0.4, 1))
        geo.cut(s, cuts, k)
        out += [s, *guides, geo.box("shelfhook", (14, 3, 3.4), (c0, F + 8, z - 0.4), k, 0.5, 1)]
        for x in (cx - 56, cx - 46, cx + 48, cx + 58) if i else ():
            out.append(geo.box("shelfrail", (1.8, B - F - 14, 3.2), (x, (B + F) / 2 - 2, z - 0.3), k, 0.3, 1))
    # closed lower front: a sunk plate with upright and level ribs
    out.append(geo.box("lowfront", (w, 2.2, SHELVES[2] - 20), (cx, F + 8, 14), k, 0))
    for x in (cx - 23, cx + 24):
        out.append(geo.box("lowrib", (T, 9, 96), (x, F + 4.4, 14), k, 0.3, 1))
    for z in (28, 88):
        out.append(geo.box("lowrib", (w, 9, T), (cx, F + 4.4, z), k, 0.3, 1))
    for i in range(7):
        out.append(geo.box("lowtab", (2.0, 10, 9), (cx - 50 + 17 * i, F + 4.5, 90), k, 0.3, 1))
    for x in (cx - 56, cx + 48):
        out.append(geo.box("lowlatch", (11, 1.2, 5), (x, F + 6.6, 40), m["black"], 0))
    return out


def strip(m, arts):
    """Slanting wall right of the drives, its shelves, and the post with the clips for light and buttons."""
    k = m["frame"]
    out = [geo.prism("strip", [(XR - 2.5, F + 2), (XR, F + 4), (XP + 1, 64), (XP - 0.5, 60.6)], "z", 14, TOP, k)]
    for z in (268, 210, 162, 136, 103):
        out.append(
            geo.prism("striprib", [(XP - 1, F + 6), (XP + 24, F + 2), (XR - 2, F + 3), (XP, 62)], "z", z, z + 2.2, k)
        )
    out.append(geo.box("strippost", (5, 6, TOP - 14), (XR - 2.5, F + 3, 14), k, 0.5, 1))
    for z in (34, 54, 78, 224, 246):
        out.append(geo.box("stripclip", (8, 8, 4), (XR, F + 6, z), k, 0.5, 1))
    lx, lz = case.LED
    out.append(geo.box("ledarm", (12, 3, 34), (lx, F + 1.5, lz - 17), k, 0.6, 1))
    for s in (-1, 1):
        out.append(geo.box("ledarm", (1.6, 6, 8), (lx + s * 3.2, F - 1, lz - 4), k, 0.3, 1))
    q = Kit(arts["in"])
    y, z = lay.at((lay.LEDPINS[0] + lay.LEDPINS[2]) / 2, lay.LEDPINS[3])
    q.at(lx, F, lz).tube([(1.8, 0), (1.8, -4.4), (1.2, -5.6), (0.4, -6)][::-1], "led", "y", 12)
    q.at(lx - 6, F + 9, lz).box(9, 8, 8, "worange")
    for s, c in ((-1, "wred"), (1, "wblack")):
        q.at().lead(
            [
                (lx - 6 + s, F + 13, lz + 4),
                (lx - 4 + s, 42, lz + 8),
                (74, 74 + s, 306),
                (69 + s, y - 6, 311),
                (68 + s * 0.6, y, 303),
            ],
            0.8,
            c,
            5,
            5,
        )
    q.at(68, y, z + 26 - 11).box(5, 13, 8, "worange", floor=True)
    out.append(q.make("bits_ledlead", m["inside"]))
    return out


def psu_shelf(m):
    k, (_x0, x1, _y0, y1, z0, z1) = m["frame"], PSU
    xl = -86.6  # clear of the folded rear edge of the cover, as in the rear view of the sister model's chassis
    zs = z0 - 0.9 - T
    out = [
        geo.box("psushelf", (x1 - xl + 2, y1 - 206, T), ((x1 + xl) / 2 + 1, (y1 + 206) / 2, zs), k, 0.4, 1),
        geo.box("psulip", (T, 10, 12), (xl + 2, 206.6, z0 - 3), k, 0.4, 1),
        geo.box("psulip", (115, T, 9), (-16, 208, z0 - 3), k, 0.4, 1),
        geo.box("psupost", (8.6, 1.8, z1 + 2 - zs), (xl + 4.3, y1 + 1.4, zs), k, 0),  # frame behind the supply's edge
    ]
    # the leg that carries the shelf at the rear
    for x in (xl + 3, XP - 14):
        out.append(geo.box("psuleg", (5, 9, z0 - 16), (x, 368, 14), k, 0.4, 1))
    return out


def lining(m):
    """Sheet that lines the base, with the row of springs along its edges and the pegs of the tray through it."""
    s, k = m["lining"], m["case"]
    x0, x1, y0, y1 = -94.0, 94.0, 21.0, 366.0
    out = [geo.box("lining", (x1 - x0, y1 - y0, 0.8), (0, (y0 + y1) / 2, 14.0), s, 0)]
    vs, fs = [], []

    def flap(x, y, dx, dy, w):
        n = len(vs)
        px, py = (0, w / 2) if dx else (w / 2, 0)
        for t, z in ((0, 14.9), (0.35, 16.6), (0.8, 18.6), (1.0, 18.0)):
            vs.extend([(x + dx * t - px, y + dy * t - py, z), (x + dx * t + px, y + dy * t + py, z)])
        for i in range(3):
            q = (n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2)
            fs.append(q if dx < 0 else q[::-1])  # the shown side upwards on both edges
        k = len(vs)  # the under side a little lower, so that the two sides do not shade each other
        vs.extend([(p[0], p[1], p[2] - 0.4) for p in vs[n:k]])
        fs.extend([tuple(k - n + i for i in reversed(f)) for f in fs[-3:]])

    for i in range(27):
        y = 34 + 12.4 * i
        flap(x0 + 2, y, 9, 0, 9.6)
        flap(x1 - 2, y, -9, 0, 9.6)
    import bpy

    me = bpy.data.meshes.new("caps_flaps")
    me.from_pydata(vs, [], fs)
    me.materials.append(s)
    ob = bpy.data.objects.new("caps_flaps", me)
    bpy.context.collection.objects.link(ob)
    out.append(ob)
    for x in (-62, 58):
        for y in (70, 150, 236, 318):
            out.append(geo.cylinder("peg", 3.0, 14, 24, "z", k, (x, y), 14, 1.4))
    for y in (60, 140, 216, 300):  # hooks that hold the lower edge of the board
        out += [
            geo.box("hook", (3, 11, 15), (74.5, y, 14), k, 0.5, 1),
            geo.box("hook", (3, 11, 12), (87.5, y, 14), k, 0.5, 1),
        ]
    return out


def shield(m):
    """Zinc sheet with springs inside the rear panel, behind the slots and beside the ports."""
    s, k = m["lining"], m["case"]
    x0, x1 = rear.RX(134), rear.RX(44)
    sheet = geo.box("shieldsheet", (x1 - x0 + 4, 0.7, 84), ((x0 + x1) / 2, 377.2, 21), s, 0)
    geo.cut(sheet, [geo.box("c", (80, 8, 17), (rear.RX(88), 377, case.Z0 + z - 8.5), None, 0) for z in rear.SLOTS], s)
    out = [sheet]
    for z in rear.SLOTS:
        for i in range(8):
            out.append(geo.box("spring", (6.4, 5.4, 0.5), (rear.RX(88) - 34 + 9.7 * i, 374.6, case.Z0 + z + 9.0), s, 0))
        out.append(geo.box("coverbar", (84, 6, 2.2), (rear.RX(88), 373.6, case.Z0 + z - 11.6), k, 0.4, 1))
    for z in (26, 306, 338):
        out.append(geo.box("panelrib", (186, 5, 2), (0, 375.6, z), k, 0.4, 1))
    for x in (-88, -48, 52):
        out.append(geo.box("panelrib", (2, 5, 40), (x, 375.6, 300), k, 0.4, 1))
    return out


def dark_cover(m):
    """Dark sheets close behind the louvres and the holes of the cover, where the closed machine shows none of its inside."""
    v, y0 = m["void"], case.Y0
    out = [geo.box("dark", (122, 92, 0.6), (case.DISH[0], 298, case.Z1 - 4.6), v, 0)]
    for q in (-1, 1):
        out.append(geo.box("dark", (0.6, 338, 60), (q * (case.HW - 1.6), y0 + 178, 27.5), v, 0))
        for c in case.BUMPS:
            ys = [c + case.BR * t for t in (-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9)]
            pts = [(q * (case.HW + case.bulge(y, 40) - 1.4), y) for y in ys]
            pts = [(q * (case.HW - 2), ys[0]), *pts, (q * (case.HW - 2), ys[-1])]
            out.append(geo.prism("dark", pts if q > 0 else pts[::-1], "z", 27.5, 87.5, v))
    return out


def dark_rear(m):
    """The same behind the two lock slots of the rear cover, in a small plastic box."""
    x = rear.RX(169.4)
    return [
        geo.box("dark", (12, 0.6, 46), (x, 380, case.Z0 + 15), m["void"], 0),
        geo.box("lockbox", (14, 1.2, 48), (x, 378.9, case.Z0 + 14), m["case"], 0),
    ]


def brace(m):
    """Chassis support brace between cage and power supply."""
    k = m["case"]
    y0, y1, z0, z1 = 173.6, 223.0, 250.0, 291.0
    ob = geo.box("brace", (16, y1 - y0, z1 - z0), (XL + 8.4, (y0 + y1) / 2, z0), k, 0)
    geo.cut(ob, [geo.box("c", (14.4, y1 - y0 - 5, z1 - z0 - 5), (XL + 6, (y0 + y1) / 2, z0 + 2.5), None, 0)], k)
    geo.bevel(ob, 0.5, 1, 40)
    return [ob, geo.box("brace", (14, 7, 17), (XL + 8, y0 + 4, z0 + 12), k, 0.5, 1)]


def chassis(m, arts):
    return [*left_wall(m), *partition(m), *shelves(m), *strip(m, arts), *psu_shelf(m)]
