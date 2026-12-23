"""Disk drive, power supply, shield and the inner faces of the case of the Amiga 1000, with their plugs; used by a1000_open.py.
Frame as in a1000_case.py, places from a1000_layout.py."""

import math
import random

import bits
import geo
from machines import a1000_case as case
from machines import a1000_layout as lay
from machines.a500_units import upright
from machines.a1000_inside import slab

FLOOR, ROOF, WALL = 38.0, 105.4, 222.9  # inner faces of the case: floor, top, sides
ZB = lay.ZB

# --- shield -------------------------------------------------------------------
ZS, UPPER = 84.6, 103.0  # the sheet lies on the five posts and climbs over the drive


def shield(m, uv, rects):
    t = m["tin"]
    out = [
        (-121.8, 307.4),
        (-121.8, 42),
        (-105, 42),
        (-105, 21.4),
        (70, 21.4),
        (70, 42),
        (95.6, 42),
        (95.6, 167.4),
        (203.4, 167.4),
        (203.4, 307.4),
    ]
    ob = slab("sheet", out, ZS, 0.7, t)
    holes = [
        geo.cylinder("c", 5.6 if (x, y) != lay.POSTS[2] else 5.4, 70, 100, "z", None, (x, y), 16) for x, y in lay.POSTS
    ]
    holes += [geo.box("c", (1.6, 6, 8), (-87.5 + i * 10.8, 22.4, 81), None, 0) for i in range(14)]
    geo.cut(ob, holes, t)
    p = [
        ob,
        upright("wall", (-105, 21.4), (70, 21.4), ZB + 5.0, ZS + 0.3, t),
        upright("fold", (203.4, 307.4), (-121.8, 307.4), ZS - 6, ZS + 0.3, t),
        upright("fold", (203.4, 168), (203.4, 307.4), ZS - 6, ZS + 0.3, t),
    ]
    flange = slab(
        "flange",
        [(-133, 46.6), (-121.4, 46.6), (-121.4, 307.4), (-123.6, 307.4), (-123.6, 284), (-133, 284)],
        lay.PSU[5] + 0.6,
        0.7,
        t,
    )
    geo.cut(flange, [geo.cylinder("c", 3.0, 90, 100, "z", None, (-129.8, 248), 16)], t)
    p += [flange, upright("riser", (-121.2, 46.6), (-121.2, 307.4), ZS, lay.PSU[5] + 1.0, t)]
    p += [
        upright("riser", (95.8, 39.6), (95.8, 138), ZS, UPPER + 0.4, t),
        slab("strip", [(95.2, 39.6), (102.9, 39.6), (102.9, 138), (95.2, 138)], UPPER, 0.7, t),
    ]
    p += [
        upright("riser", (203.4, 167.2), (97.8, 167.2), ZS, UPPER + 0.4, t),
        slab("strip", [(97.8, 157.6), (203.4, 157.6), (203.4, 167.8), (97.8, 167.8)], UPPER, 0.7, t),
    ]
    k = bits.Kit(uv, rects)
    for x, y, z in ((-129.4, 266.9, 95.3), (-129.4, 190.4, 95.3), (-129.4, 89.1, 95.3), (147.7, 162.8, UPPER + 0.7)):
        flat = z > 100  # that head has to clear the upper case
        k.at(x, y, z).tube([(2.9, 0), (2.9, 0.5), (2.0, 1.0 if flat else 1.7)], "brass", "z", 14)
        for w, d in ((3.0, 0.6), (0.6, 3.0)):
            k.box(w, d, 0.05, "black", z=1.0 if flat else 1.7)
    p.append(k.make("bits_shield", m["bits"]))
    return p


# --- disk drive -----------------------------------------------------------------


def drive(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.FD
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z1 - z0
    tin = geo.box("drivebox", (w, d, h), (cx, cy, z0), m["zinc"], 0.8, 2)
    geo.cut(tin, [geo.box("c", (w - 1.6, d, h - 1.6), (cx, cy - 0.8, z0 + 0.8), None, 0)], m["zinc"])
    geo.cut(tin, [geo.box("c", (w - 12, d - 16, 6), (cx, cy + 2, z0 - 3), None, 0)], m["zinc"])
    geo.cut(tin, [geo.box("c", (72, 6, 17), (cx - 6, y1, z0 + 8), None, 0)], m["zinc"])
    p = [tin]
    for (x, y), notch, a in zip(lay.TABS, (6, 5), (10, 7.6), strict=True):  # the two feet on the left
        o = slab("foot", [(x0 + 0.4, y - a), (x0 + 0.4, y + 10), (x - 9, y + 10), (x - 9, y - a)], 73.4, 1.0, m["zinc"])
        geo.cut(o, [geo.box("c", (6, 5, 4), (x - 9, y + notch, 72), None, 0)], m["zinc"])
        p.append(o)
    k = bits.Kit(uv, rects)
    for x, y in lay.TABS:
        k.at(x, y, 74.4).tube([(3.2, 0), (3.2, 0.8), (2.2, 1.9)], "brass", "z", 14)
        for a, b in ((3.4, 0.7), (0.7, 3.4)):
            k.box(a, b, 0.05, "black", z=1.9)
    k.at(171, 50, z1 + 0.04, 180).label("drive", 46, 15)
    k.at(cx, y1 - 5.0, z1).tube([(1.7, -0.2), (1.7, 0.04)], "black", "z", 12)
    # looking in from the front: cast frame, the slot of the disk, a black motor block, the lever of the eject button
    k.at(cx, y0 + 5.0, 0)
    k.box(w - 4, 6.0, 9.0, "alu", 0, 3, z0 + 3.0)
    k.box(w - 14, 5.0, 3.4, "alu", 0, 3, z0 + 32.4)
    k.box(w - 4, 1.0, h - 6, "dark", 0, 9.0, z0 + 3)
    for u in (-44, 43):
        k.box(7, 6.0, 29, "alu", u, 3, z0 + 8)
    k.box(15, 5.0, 9.5, "black", -36, 0.4, z0 + 12.2)
    k.box(76, 1.2, 1.2, "plate", 2, 2.6, z0 + 25.0)
    for u in (-24, 0, 22):
        k.at(cx + u, y0 + 4.9, z0 + 7.5).tube([(1.5, -0.4), (1.5, 0.3)], "black", "y", 10)
    k.at(188.5, 0, 0).box(9.0, y0 + 2.0, 3.6, "lever", 0, (y0 + 2.0) / 2 + 6.0, 66.8)
    # rear: black 34-pin connector, white power connector
    k.at(cx - 8, y1 - 2.6, z0 + 11).box(48, 6.5, 8.4, "black")
    for i in range(17):
        for z in (2.6, 5.2):
            k.box(0.6, 3.4, 0.6, "gold", (i - 8) * 2.54, 4.2, z)
    k.at(cx - 38, y1 - 2.6, z0 + 11).box(11.4, 6.5, 6, "nylon")
    # underneath: board with the flat spindle motor. ESTIMATE: no photograph of this side of the drive
    k.at(cx, cy + 2, z0 + 3.4, 0, 0, 180).box(w - 13, d - 17, 1.2, "fdpcb", z=-1.2)
    k.tube([(25, 0), (25, 1.2), (24, 1.7), (6, 1.7), (4.5, 2.2)], "plate", "z", 36)
    for u, v, a, b in ((-33, -46, 14, 9), (26, -48, 11, 11), (31, 38, 10, 7), (-30, 40, 7, 12)):
        k.box(a, b, 1.5, "chip", u, v)
    for i in range(26):
        k.box(
            1.8, 1.0, 0.7, ("tan", "black", "solder")[i % 3], -38 + (i * 37) % 76, (-34, 31, -57)[i % 3] + (i * 7) % 5
        )
    p.append(k.make("bits_drive", m["bits"]))
    return p


# --- power supply ------------------------------------------------------------------


def supply(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    z = m["zinc"]
    body = geo.box("psu", (w - 1.6, d - 1.0, z1 - z0 - 1), (cx, cy, z0), z, 0.8, 2)
    lid = geo.box("psulid", (w, d, 14), (cx, cy, z1 - 14), z, 0.9, 2)
    geo.cut(lid, [geo.box("c", (4, 30, 9), (x1, 66 + i * 104, z1 - 15), None, 0) for i in range(2)], z)
    neck = geo.box(
        "inlet", (128.5, 21.4, z0 - 4.0), (-141.8, 259.4, 4.5), z, 0.6, 1
    )  # reaches down into the case, under the edge of the main board
    k = bits.Kit(uv, rects)
    k.at(cx - 2, 187, z1 + 0.04, 90).label("psu", 75, 62)
    for i in range(18):  # vents towards the main board
        k.at(x1 - 0.8, 40 + i * 8.4, 52 + i * 0.35).box(0.1, 4.4, 22, "dark", 0.03)
        k.at(x0 + 0.8, 70 + i * 8.4, 52).box(0.1, 4.4, 22, "dark", -0.03)
    for x, y in ((x0 + 8, 248), (x1 - 9, 236), (x1 - 24, 30), (x0 + 8, 30)):
        k.at(x, y, z1).tube([(2.7, 0), (2.7, 0.4), (1.8, 1.0)], "brass", "z", 14)
        k.box(3.0, 0.6, 0.05, "black", z=1.0)
        k.box(0.6, 3.0, 0.05, "black", z=1.0)
    gx, gy, gz = lay.GROMMET
    k.at(gx - 0.8, gy, gz).tube([(6.4, 0), (6.4, 2.0), (4.2, 3.4)], "black", "x", 16)
    for i, c in enumerate(LEAD):
        a = math.tau * i / 8
        k.at(gx, gy + 2.3 * math.cos(a), gz + 2.3 * math.sin(a)).wire([(1, 0, 0), (6, 0, 0.4)], 0.85, c, 6)
    return [body, lid, neck, k.make("bits_psu", m["bits"])]


LEAD = ("wire_red", "wire_red", "wire_orange", "black", "black", "wire_grey", "wire_violet")


def fan(m, uv, rects):
    """Square fan with rounded corners between the supply and the grille."""
    x0, x1, y0, y1, z0, z1 = lay.FAN
    cx, cz, w = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0
    p = []
    for y, th in ((y0, 4.0), (y1 - 4.0, 4.0), (y0 + 4.0, y1 - y0 - 8.0)):
        sq = th == 4.0
        o = geo.prism(
            "frame",
            geo.rrect(w, w, 9, 4, cx, cz)
            if sq
            else [
                (cx + 41.6 * math.cos(math.tau * i / 40), cz + 41.6 * math.sin(math.tau * i / 40)) for i in range(40)
            ],
            "y",
            y,
            y + th,
            m["frame"],
        )
        geo.cut(o, [geo.cylinder("c", 39.6, y - 2, y + th + 2, "y", None, (cx, cz), 40)], m["frame"])
        p.append(o)
    k = bits.Kit(uv, rects)
    k.at(cx, 0, cz).tube([(19, y0 + 3), (19, y1 - 5), (18, y1 - 4)], "black", "y", 28)
    for i in range(5):
        k.at(cx, (y0 + y1) / 2, cz, 0, 72 * i + 14)
        n = k._add(
            [
                (-9, -11, 17),
                (9, 9, 17),
                (13, 10, 38.4),
                (-11, -11, 38.4),
                (-9, -9.6, 17),
                (9, 10.4, 17),
                (13, 11.4, 38.4),
                (-11, -9.6, 38.4),
            ]
        )
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)):
            k.poly([n + j for j in f], "dark")
    for i in range(4):  # spokes that carry the motor, on the side of the supply
        k.at(cx, y0 + 1.8, cz, 0, 90 * i + 45).box(3.4, 2.4, 24, "black", 0, 0, 17)
    k.at(cx, y1 - 3.9, cz, 180, 0, 90).label("fan", 25, 25)
    p.append(k.make("bits_fan", m["bits"]))
    return p


# --- plugs ------------------------------------------------------------------------


def plugs(uv, rects, mat):
    k = bits.Kit(uv, rects)
    x, y = lay.mm(*lay.FLOPPY)
    k.at(x, y, ZB + 3.0).box(47, 5.8, 9.0, "black")
    k.box(43.4, 5.0, 1.3, "ribbon", z=9.0)
    k.box(47, 5.8, 2.4, "black", z=10.3)
    a = k.make("bits_ribbonplug", mat)
    k = bits.Kit(uv, rects)
    x, y = lay.mm(*lay.FDPOWER)
    k.at(x, y, ZB + 3.4).box(4.6, 10.8, 8.0, "nylon")
    for i, c in enumerate(FDLEAD):
        k.at(x, y + (i - 1.5) * 2.5, ZB + 11).wire([(0, 0, -1), (0, 0, 3)], 0.6, c, 6)
    b = k.make("bits_fdplug", mat)
    k = bits.Kit(uv, rects)
    x, y = lay.mm(733, 523)
    k.at(x - 0.4, y, ZB + 3.8).box(7.4, 25.2, 11.0, "yellowed", taper=0.3)
    for i, c in enumerate(LEAD):
        k.at(x - 0.4, y + (i - 3) * 3.9, ZB + 14.6).wire([(0, 0, -1), (0, 0, 4)], 0.85, c, 6)
    return {"cable_drive": [a, b], "cable_power": [k.make("bits_powerplug", mat)]}


FDLEAD = ("wire_red", "black", "black", "wire_orange")

# --- the case from inside -------------------------------------------------------------


def base_inside(m):
    """Five tall posts for the case screws, two for the drive, studs under the main board, small gussets along the wall."""
    c, p = m["case"], []
    for (x, y), (sx, sy) in zip(lay.POSTS, lay.SCREWS, strict=True):
        o = geo.loft(
            "post",
            [
                [
                    geo.Vector((x + r * math.cos(math.tau * i / 20), y + r * math.sin(math.tau * i / 20), z))
                    for i in range(20)
                ]
                for r, z in ((4.7, FLOOR - 0.2), (4.2, 83.4), (3.8, 84.0))
            ],
            c,
        )
        geo.cut(o, [geo.cylinder("h", 2.75, 30, 47.7, "z", None, (sx, sy), 18)], m["void"])  # the head sits up in here
        geo.cut(o, [geo.cylinder("h", 1.9, 40, 90, "z", None, (sx, sy), 12)], m["void"])
        p.append(o)
    for x, y in lay.TABS:
        p.append(
            geo.loft(
                "post",
                [
                    [
                        geo.Vector((x + r * math.cos(math.tau * i / 16), y + r * math.sin(math.tau * i / 16), z))
                        for i in range(16)
                    ]
                    for r, z in ((3.6, FLOOR - 0.2), (3.4, 50), (2.9, 73.2))
                ],
                c,
            )
        )
    for px, py, _ in lay.PADS:
        x, y = lay.mm(px, py)
        p.append(geo.cylinder("stud", 3.4, FLOOR - 0.2, ZB - lay.TH - 0.1, "z", c, (x, y), 14))
        p += [geo.box("rib", (11, 1.2, 5), (x, y, FLOOR - 0.2), c, 0)] if x > -110 else []
    for s, ys in ((1, (110, 285, 303)), (-1, (70, 110, 150, 190, 230, 262))):
        for y in ys:
            p.append(
                geo.prism(
                    "gusset",
                    [(s * 221.0, FLOOR), (s * (WALL - 0.4), 68), (s * 220.6, 68), (s * 217.0, FLOOR)],
                    "y",
                    y - 0.7,
                    y + 0.7,
                    c,
                )
            )
    return p


def ribs():
    """Webs under the top: from post to post and out to the walls."""
    a, b, mid, d, e = lay.POSTS
    return [
        (mid, (mid[0], 322)),
        (mid, a),
        (mid, (WALL, mid[1] - 0.4)),
        (mid, d),
        (mid, b),
        (mid, e),
        (a, (a[0], 322)),
        (a, (-WALL, a[1])),
        (a, b),
        (d, b),
        (b, (-WALL, b[1] - 6)),
        (e, (e[0], 322)),
        (e, (WALL, e[1])),
    ]


def cover_inside(m):
    c, p = m["case"], []
    for (x0, y0), (x1, y1) in ribs():
        n = math.hypot(x1 - x0, y1 - y0)
        q = [x0 + (x1 - x0) * 3 / n, y0 + (y1 - y0) * 3 / n]
        over = 98.6 if min(x0, x1) < -125 or x0 == x1 == lay.POSTS[0][0] else 96.4
        p.append(upright("web", q, (x1, y1), over, ROOF + 0.1, c, 1.5))
    for (px, py), (sx, sy) in zip(lay.POSTS, lay.SCREWS, strict=True):
        x, y = max(px, -117.5), py  # the shield folds up close by on the left
        p.append(geo.cylinder("boss", 3.4, 91, ROOF + 0.1, "z", c, (x, y), 16))
        o = geo.cylinder("cap", 3.5, 84.2, 92.4, "z", m["greycap"], (x, y), 18, 0.5)  # metal sleeves the screws bite in
        geo.cut(o, [geo.cylinder("h", 1.6, 80, 90, "z", None, (sx, sy), 12)], m["void"])
        p.append(o)
    for s, n in ((-1, 8), (1, 7)):
        for i in range(n):
            y = 62 + i * 35.5
            p.append(
                geo.prism(
                    "gusset",
                    [(s * (WALL + 0.3), 73.5), (s * (WALL - 0.4), ROOF), (s * (WALL - 7.6), ROOF)],
                    "y",
                    y - 0.7,
                    y + 0.7,
                    c,
                )
            )
    for x, w in ((-162, 100), (-50, 100), (52, 88), (152, 100)):  # long shallow pads behind the front edge
        p.append(geo.box("ledge", (w, 9, 0.9), (x, 25, ROOF - 0.8), c, 0.3, 1))
    p.append(relief(m, SIGNS))
    return p


def flat_strokes(name, lines, z, wide, mat, place):
    """Thin raised strokes as one object: `lines` are chains of points in a plane, `place` puts (u, v) into space."""
    v, f = [], []
    for ln in lines:
        for i, (a, b) in enumerate(ln):
            (p, q), (r, s) = ln[max(0, i - 1)], ln[min(len(ln) - 1, i + 1)]
            n = math.hypot(r - p, s - q) or 1.0
            ox, oy = -(s - q) / n * wide / 2, (r - p) / n * wide / 2
            v += [place(a + ox, b + oy, z), place(a - ox, b - oy, z)]
            if i:
                k = len(v) - 4
                f.append((k, k + 2, k + 3, k + 1))
    me = geo.bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    return ob


GLYPH = {"3": "0,1 .6,1 .3,.6 .6,.4 .6,.15 .4,0 0,0", "2": "0,.8 .2,1 .5,1 .6,.75 0,0 .6,0", "7": "0,1 .6,1 .2,0", "0": "0,.2 0,.8 .2,1 .4,1 .6,.8 .6,.2 .4,0 .2,0 0,.2", "1": "0,.8 .2,1 .2,0", "-": "0,.5 .5,.5",
         "R": "0,0 0,1 .4,1 .6,.8 .6,.65 .4,.5 0,.5 .6,0", "E": "0.6,0 0,0 0,1 .6,1|0,.5 .5,.5", "V": "0,1 .3,0 .6,1", "A": "0,0 .3,1 .6,0|.1,.35 .5,.35", " ": ""}  # fmt: skip


def words(s, x, y, h, flip=1):
    """Moulded part numbers in plain strokes, from the left; flip -1 for a face read from below."""
    out = []
    for i, c in enumerate(s):
        for chain in filter(None, GLYPH[c].split("|")):
            out.append(
                [
                    (x + flip * (i * 0.86 + float(a)) * h, y + float(b) * h)
                    for a, b in (q.split(",") for q in chain.split())
                ]
            )
    return out


# where the moulded signatures stand under the top: x, y, length, slope in degrees. They are only suggested: none can be read as a name.
SIGNS = [(196, 262, 34, 50), (148, 292, 48, 20), (138, 272, 32, 28), (104, 268, 38, 14), (72, 262, 74, 28), (60, 240, 54, 14), (194, 222, 34, 80), (166, 206, 36, -58), (138, 206, 30, -52), (186, 190, 30, 60), (92, 188, 38, -36), (118, 172, 34, 8),
         (-8, 294, 54, 14), (-82, 296, 48, 12), (-26, 278, 88, 10), (-76, 268, 40, 0), (-68, 250, 88, 2), (-66, 236, 78, -2), (-10, 212, 46, 36), (-24, 190, 40, 24), (-84, 212, 60, 22), (-164, 296, 74, -4), (-132, 270, 34, -84), (-176, 258, 34, 46), (-160, 228, 58, -4), (-168, 210, 50, -8),
         (-172, 178, 42, 30), (-176, 128, 50, 26), (-186, 98, 52, 56), (-172, 58, 48, -168), (-88, 184, 52, 6), (-88, 158, 48, 8), (-78, 134, 50, 26), (-90, 104, 44, 74), (-112, 82, 34, -30), (-40, 158, 32, -36), (-128, 116, 50, 88),
         (182, 136, 48, -8), (182, 116, 42, 14), (182, 82, 36, 30), (142, 56, 70, 8), (96, 126, 70, 22), (88, 114, 48, 18), (130, 88, 30, -62), (76, 82, 36, 58), (20, 112, 38, 50), (50, 84, 34, 54), (-10, 92, 42, 10), (-14, 74, 40, 8), (54, 62, 26, 46), (-62, 58, 58, 4)]  # fmt: skip


def relief(m, signs):
    """Suggested handwriting, the outline of a dog's paw and the part number of the moulding, seen from below."""
    rnd, lines = random.Random(86), []
    for x, y, ln, deg in signs:
        a, tall, u, pts = math.radians(deg), rnd.uniform(6.5, 9.5), -ln / 2, []
        while (
            u < ln / 2
        ):  # one letter after another: a tall first one, then loops, arches and now and then a long stroke
            first = not pts or rnd.random() < 0.13
            w = rnd.uniform(3.4, 5.0) if first else rnd.uniform(1.8, 3.4)
            h = tall if first else rnd.choice((0.34, 0.38, 0.42, 0.42, 0.85)) * tall
            low = -0.45 * tall if rnd.random() < 0.12 else 0.0
            shape = rnd.choice(
                (
                    ((0, 0), (0.7, 0.55), (0.55, 1), (0.25, 0.8), (0.3, 0.1)),
                    ((0.05, 0.9), (0.2, 1), (0.3, 0), (0.55, 0.9), (0.75, 0.8)),
                    ((0.8, 0.9), (0.4, 1), (0.1, 0.45), (0.45, 0), (0.85, 0.2)),
                )
            )
            pts += [(u + (q + 0.25 * r) * w, low * (1 - r) * (i == 3) + r * h) for i, (q, r) in enumerate(shape)]
            u += w
        chain = []
        for i in range(len(pts) - 1):  # rounded into one stroke
            p = [pts[max(0, min(len(pts) - 1, i + j))] for j in (-1, 0, 1, 2)]
            for t in (0.0, 0.5):
                c = [
                    0.5
                    * (
                        2 * p[1][k]
                        + (p[2][k] - p[0][k]) * t
                        + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t
                        + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t**3
                    )
                    for k in (0, 1)
                ]
                chain.append(c)
        if rnd.random() < 0.25:  # some end in a stroke back under the name
            chain += [(ln * 0.5, -0.12 * tall), (0, -0.3 * tall), (-ln * 0.45, -0.22 * tall)]
        lines.append(
            [(x - (u * math.cos(a) - v * math.sin(a)), y + u * math.sin(a) + v * math.cos(a)) for u, v in chain]
        )
    for u, v, r, s in (
        (0, 0, 6.4, 0.8),
        (-6.4, 6.4, 2.6, 1.4),
        (-2.2, 9.4, 2.6, 1.5),
        (2.6, 9.2, 2.6, 1.5),
        (6.6, 5.8, 2.6, 1.4),
    ):
        lines.append(
            [
                (-99 - u - r * math.cos(math.tau * i / 12), 292 + v + r * s * math.sin(math.tau * i / 12))
                for i in range(13)
            ]
        )
    lines += words("327002-01  REV A", 100, 233, 4.6, -1)
    ob = flat_strokes("sign", lines, ROOF - 0.16, 0.75, m["relief"], lambda a, b, z: (a, b, z))
    for f in ob.data.polygons:
        if f.normal.z > 0:
            f.flip()
    return ob


def rear_inside(m):
    """Moulded part number and two ribs on the inner face of the rear panel."""
    y = case.D - 5.0
    ob = flat_strokes(
        "sign", words("327003-01  REV A", -8, 91, 5.0), y - 0.16, 0.75, m["relief"], lambda a, b, q: (a, q, b)
    )
    for f in ob.data.polygons:
        if f.normal.y > 0:
            f.flip()
    return [ob]


def bezel_inside(m):
    """Four eyes along the upper edge, which the pads of the upper case press down."""
    p = []
    for x in (-215, -112, 91, 215):
        o = geo.box("eye", (9.4, 12, 1.5), (x, 21.6, 102.8), m["case"], 0.3, 1)
        geo.cut(o, [geo.cylinder("c", 2.0, 100, 108, "z", None, (x, 23.6), 14)], m["case"])
        p.append(o)
    return p
