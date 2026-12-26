"""Tower of the Presario 5000 series (the listing's is a 5320US). Own frame: x 0 the middle (+ to the right seen from
the front), y 0 the rear sheet, front negative, z 0 the underside of the chassis; millimetres. `presario5000.py` tips it
back until it stands on the chin of the front moulding and the rear edge of the chassis, as in photos 12 and 15.

The tables of the front mouldings are in presario5000_shell.py; the rest comes from the same joint camera fit of nine
photos of listing 407218902937 (presario5000.sources.md).
"""

import math

import geo
import pipeline as pl

from machines import presario5000_art as print_art
from machines import presario5000_live as live
from machines import presario5000_shell as shell
from machines.presario5000_shell import WINDOW, cast, full, rear_y, surface, unit

W2, H, D = 89.0, 368.0, 342.0  # half width and height of the sheet body
SEAM_Z = 331.0
FACE = -378.0  # the fronts of the drives


def one_sided(ob, way):
    """Keep only the faces that look against `way`: a perforated sheet of 1 mm shows neither its back nor its edges."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    n = geo.Vector(way)
    geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(n) > -0.99], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def seam(x):
    """Height of the joint between the fixed window and the lid."""
    return 144.5 + 29.5 * (x / 92) ** 2


def map_print(ob, rect=(0, 0, 1, 1)):
    lay = pl.layer(ob.data, "art").data
    (x0, x1), (z0, z1) = print_art.WX, print_art.WZ
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = ((c.x - x0) / (x1 - x0), (c.z - z0) / (z1 - z0))
    return ob


# --- the blue front ------------------------------------------------------------------------


def glass(m):
    """The blue window (fixed upper part, rolled in round the drives) and the lid below it. Both reach in under the frame."""
    w = [(x + 1.6 * d[0], z + 1.6 * d[1]) for (x, z), d in ((p, unit(*p)) for p in full(WINDOW, 3))]
    xs = [91.0 - 182.0 * i / 28 for i in range(29)]
    gap = 1.0

    def outline(sign):
        """The outline above or below the seam, closed by the seam's own curve."""
        ends = [next(x for x in (s * (96 - 0.05 * i) for i in range(400)) if _inside(w, x, seam(x) + sign * gap)) for s in (1, -1)]
        rim = [p for p in w if (p[1] - seam(p[0])) * sign > gap + 2.0]
        rim.sort(key=lambda p: math.atan2(p[0], (p[1] - 150) * sign))
        on = [(x, seam(x) + sign * gap) for x in [ends[0], *(x for x in xs if ends[1] + 2 < x < ends[0] - 2), ends[1]]]
        return [*rim, *on]

    def three(p, dy=0.0):
        return geo.Vector((p[0], surface(*p) + dy, p[1]))

    up, under, cu, cl = outline(1), outline(-1), (0.0, 271.6), (0.0, 78.0)
    # the lid stops short of the frame, so that it can swing out; the store behind it reaches in under the frame
    low = [cast(under, cl, unit(x, z, cl), 2.0) if z < seam(x) - 2 else (x, z) for x, z in under if z < seam(x) - 2 or abs(x) < 91.2]
    top = seam(91.4) - gap
    k = [i for i, (x, z) in enumerate(low) if z >= seam(x) - 2]  # the seam's own points; its two ends come to where the sides now are
    low = [(math.copysign(91.4, low[i][0]), top) if i in (k[0], k[-1]) else p for i, p in enumerate(low)]
    # the opening for the drives, rolled softly inwards: width, height, corner, depth (None = the drives' own)
    rolls = [(168.0, 167.6, 11.0, 0.0), (161.4, 161.0, 8.0, 0.0), (156.6, 156.2, 5.6, 0.9), (153.6, 153.2, 4.0, 3.0), (152.2, 151.8, 3.2, 6.4), (150.0, 149.6, 2.6, None)]
    corner = geo.rrect(*rolls[1][:3], 4, *cu)
    ways = sorted({round(math.atan2(p[0] - cu[0], p[1] - cu[1]), 4) for p in [*up, *corner]})
    ways = [a for a, b in zip(ways, [*ways[1:], 9], strict=True) if b - a > 0.004]
    dirs = [(math.sin(t), math.cos(t)) for t in ways]
    outer = [cast(up, cu, d) for d in dirs]
    loops = [[three(p) for p in outer]]
    for a, b, r, dy in rolls:
        poly = geo.rrect(a, b, r, 4, *cu)
        ring = [min((cast(poly, cu, d), o), key=lambda p: math.hypot(p[0] - cu[0], p[1] - cu[1])) for d, o in zip(dirs, outer, strict=True)]
        loops.append([geo.Vector((p[0], FACE + 1.4, p[1])) if dy is None else three(p, dy) for p in ring])
    fixed = map_print(geo.loft("window", loops, m["window"], False, False))
    loops = [[three((cl[0] + (p[0] - cl[0]) * k, cl[1] + (p[1] - cl[1]) * k), dy) for p in low] for k, dy in ((0.55, 2.0), (1.0, 2.0), (1.0, 0.0), (0.78, 0), (0.45, 0))]
    lid = map_print(geo.loft("lid", loops, m["window"]))
    lid.data.materials.append(m["void"])
    n = len(low)
    for f in lid.data.polygons:  # its cut edge, dark as the joint: loft makes its faces ring by ring
        if n <= f.index < 2 * n:
            f.material_index = 1
    return fixed, lid, under


def _inside(poly, x, z):
    hit = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1], strict=True):
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
            hit = not hit
    return hit


def controls(m, arts):
    """Power button in its keyhole-shaped frame, drive lamp symbol, lid catch, badge, the 5000 tab."""
    out = []
    z0, z1, r0, r1 = 164.0, 183.4, 14.0, 6.6

    def key(d):
        """Outline: big circle below, small one above, joined by hollow flanks."""
        p = []
        for t in range(-215, 36, 10):
            p.append(((r0 + d) * math.cos(math.radians(t)), z0 + (r0 + d) * math.sin(math.radians(t))))
        p.append((7.3 + d * 0.8, z0 + 15.0))
        for t in range(12, 169, 13):
            p.append(((r1 + d) * math.cos(math.radians(t)), z1 + (r1 + d) * math.sin(math.radians(t))))
        p.append((-7.3 - d * 0.8, z0 + 15.0))
        return p

    def at(pts, dy):
        return [geo.Vector((x, surface(0, z) + dy, z)) for x, z in pts]

    out.append(geo.loft("keyhole", [at(key(0.9), 0.05), at(key(0.7), -0.7), at(key(0), -1.9), at(key(-1.0), -2.5), at(key(-3.2), -2.6)], m["cream"], False, True))
    out.append(geo.loft("keygap", [at(key(1.9), 0.3), at(key(1.8), -0.12), at(key(0.8), -0.1)], m["dark"], False, False))
    y = surface(0, z0)

    def c(r, dy, z=z0):
        return [geo.Vector((r * math.cos(2 * math.pi * i / 28), y + dy, z + r * math.sin(2 * math.pi * i / 28))) for i in range(28)]

    out.append(geo.loft("pbgap", [c(9.7, -2.64), c(9.0, -2.65)], m["dark"], False, False))
    out.append(geo.loft("pbutton", [c(9.0, -2.4), c(9.0, -3.3), c(8.5, -3.9), c(7.6, -4.2), c(4, -4.0)], m["cream"], False, True))
    rect, _asp = arts["power"]
    out.append(geo.decal("d_power", 7.0, 7.0, (0, y - 4.32, z0), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    q = surface(0, 182.6) - y
    out.append(geo.loft("lampring", [c(3.0, -2.62 + q, 182.6), c(2.0, -2.72 + q, 182.6)], m["dark"], False, False))
    out.append(geo.cylinder("lamp", 2.0, y + q - 3.0, y + q - 2, "y", m["led"], (0, 182.6), 10))
    live.tag("lamp_power", out[-1])
    rect, asp = arts["hdd"]
    yy = surface(-23.4, 163.5)
    # the disk lamp shines through the window from behind: unlit it cannot be told from the window
    back = geo.xz(geo.rrect(6.4 * asp - 1.6, 4.6, 1.0, 2, -23.4, 163.5), yy - 0.45)
    out += live.tag("lamp_hd", map_print(geo.face("hdlamp", back, (0, -1, 0), m["window"])))
    out.append(geo.decal("d_hdd", 6.4 * asp, 6.4, (-23.4, yy - 0.6, 163.5), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    # the lid's catch: a little press stud and the notch above it
    y = surface(0, 134.5)
    n = len(out)
    out.append(geo.cylinder("catch_gap", 5.3, y - 0.15, y + 1, "y", m["dark"], (0, 134.5), 22))
    out.append(geo.cylinder("catch", 4.8, y - 1.3, y + 1, "y", m["smoke"], (0, 134.5), 18))
    out.append(geo.box("catch_slot", (1.0, 1.0, 4.4), (0, y - 0.1, 139.6), m["dark"], 0))
    live.tag("lid_store", *out[n:])
    return out


def badge(m, arts):
    """Round badge: chromed ring 56 mm, navy disc."""
    z0 = print_art.BADGE_Z
    y = surface(0, z0)
    k = (surface(0, z0 + 25) - surface(0, z0 - 25)) / 50

    def c(r, dy):
        t = [2 * math.pi * i / 40 for i in range(40)]
        return [geo.Vector((r * math.cos(a), y + dy + k * r * math.sin(a), z0 + r * math.sin(a))) for a in t]

    prof = [(28.0, 1.0), (27.8, -1.7), (26.8, -2.4), (26.1, -2.1), (25.8, -1.4)]
    out = [geo.loft("badge_ring", [c(r, d) for r, d in prof], m["silver"], False, False)]
    ob = geo.face("badge_disc", c(25.8, -1.4), (0, -1, 0), m["plate"])
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = arts["badge"][0]
    for lp in ob.data.loops:
        p = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (p.x / 51.6 + 0.5), v0 + (v1 - v0) * ((p.z - z0) / 51.6 + 0.5))
    return [*out, ob]


def front(m, arts):
    fixed, lid, under = glass(m)
    live.tag("lid_store", lid)
    out = [*shell.ring(m), *shell.hood(m, arts), shell.rear_moulding(m), fixed, lid, *controls(m, arts), *live.tag("lid_store", *badge(m, arts)), *shell.tab(m, arts)]
    # the black gap of the lid joint and the shelf under the lid
    pts = [(x, seam(x)) for x in [94 - 188 * i / 24 for i in range(25)]]
    back = [[geo.Vector((x, surface(x, z) + 2.6, z - 2.5)), geo.Vector((x, surface(x, z) + 2.6, z + 2.5)), geo.Vector((x, surface(x, z) + 6, z + 2.5)), geo.Vector((x, surface(x, z) + 6, z - 2.5))]
            for x, z in pts]  # fmt: skip
    out.append(geo.loft("joint_back", back, m["void"]))
    for s in (-1, 1):
        out.append(geo.box("lid_hinge", (7, 3, 2.6), (s * 40, surface(40, 10) + 3.4, 6.4), m["smoke"], 0))
    out += live.store(m, under, surface)
    out += live.tag("lid_store", *live.spindle(m, surface(0, 78) + 2.0))
    return out


# --- the sheet body ------------------------------------------------------------------------


def body(m, arts):
    """Folded painted sheet: right side, top and its left-hand skirt; bottom, front wall and rear frame."""
    y0, y1 = -330.0, 0.0
    out = []
    r = 4.0

    def arc(cx, cz, a, b, q):
        return [(cx + q * math.cos(math.radians(t)), cz + q * math.sin(math.radians(t))) for t in (a, a + (b - a) / 3, a + 2 * (b - a) / 3, b)]

    outer = [(W2, 0.0), *arc(W2 - r, H - r, 0, 90, r), *arc(-W2 + r, H - r, 90, 180, r), (-W2, SEAM_Z)]
    inner = [(-W2 + 1, SEAM_Z), *arc(-W2 + r, H - r, 180, 90, r - 1), *arc(W2 - r, H - r, 90, 0, r - 1), (W2 - 1, 0.0)]
    cover = geo.prism("cover", outer + inner, "y", y0 - 36, y1, m["paint"])
    # both sides run forward to the moulding and are cut to its curve; the top ends under the hood
    line = [(rear_y(z) - 1.5, z) for z in (0, 1.5, 4, 8, 14, 22, 32, 50, 65, 100, 135, 170, 205, 240, 275, 310, 335, 343, 349, 354, 358, 362, 366)]
    geo.cut(cover, [geo.prism("s", [(rear_y(0) - 1.5, -2), *line, (y0, 370), (-400, 370), (-400, -2)], "x", -120, 120, None)], m["paint"])
    left = [(rear_y(z) + 2.6, z) for z in (330, 337, 343, 349, 354, 358, 362, 366, 369)]
    geo.cut(cover, [geo.prism("s", [*left, (-400, 369), (-400, 330)], "x", -120, -W2 + 3.0, None)], m["paint"])
    out.append(cover)
    out.append(geo.box("bottom", (2 * W2 - 2.2, 328, 1.0), (0, -165, 0.05), m["steel"], 0))
    for s in (-1, 1):  # rubber feet in their stamped sockets
        out.append(geo.box("foot_seat", (34, 34, 1.6), (s * 56, -42, -0.7), m["galv"], 0))
        out.append(geo.box("foot", (22, 22, 1.4), (s * 56, -42, -1.5), m["black"], 0))
    wall = geo.box("front_wall", (2 * W2 - 2.4, 1.0, H - 3), (0, -329, 1.2), m["steel"], 0)
    geo.cut(wall, [geo.box("s", (149, 20, 152), (0, -329, 196), None, 0)], m["steel"])
    out.append(wall)
    # left flank: a dark channel behind the moulding with one raised strip in it
    zs = [0.3, 2, 5, 10, 18, 30, *(366.0 * i / 14 for i in range(2, 15))]
    out.append(geo.prism("channel", [(rear_y(z) - 3, z) for z in zs] + [(rear_y(z) + (22 if z < 332 else 5), z) for z in zs[::-1]], "x", -W2 + 1.6, -W2 + 2.4, m["shade"]))
    zs = [0.3, 2, 5, 10, 18, 30, *((SEAM_Z - 1.2) * i / 14 for i in range(2, 15))]
    out.append(geo.prism("strip", [(rear_y(z) + 3.0, z) for z in zs] + [(rear_y(z) + 16.4, z) for z in zs[::-1]], "x", -W2, -W2 + 1.8, m["paint"]))
    out.append(print_q(m, arts))
    return out


def print_q(m, arts):
    """The big grey-blue Q, printed on the right side and cut off by its rear edge."""
    (y0, y1), (z0, z1) = print_art.QY, print_art.QZ
    return geo.decal("d_sideq", y1 - y0, z1 - z0, (W2 + 0.1, (y0 + y1) / 2, (z0 + z1) / 2), (0, 1, 0), (0, 0, 1), m["decal"], arts["sideq"][0])


def panel(m):
    """Left side panel, 1 mm sheet with a folded edge and 39 ventilation slots."""
    pts = [(-1.0, 0.6), (-1.0, SEAM_Z - 0.8)]
    pts += [(rear_y(z) + 18.2, z) for z in (SEAM_Z - 0.8, *(331.0 * i / 12 for i in range(11, 1, -1)), 30, 18, 10, 5, 2, 0.6)]
    ob = geo.prism("panel", pts, "x", -W2, -W2 + 1.0, m["paint"])
    slots = []
    for i in range(39):
        y = -43.5 - i * (240.5 / 38)
        slots.append(geo.prism("s", geo.rrect(3.1, 28.0, 1.5, 1, y, 65.0), "x", -W2 - 2, -W2 + 3, None))
    geo.cut(ob, slots, m["dark"])
    out = [one_sided(ob, (1, 0, 0))]
    out.append(geo.box("panel_fold", (9.0, 1.0, SEAM_Z - 6), (-W2 + 5.0, -2.0, 3), m["paint"], 0))
    return out


def far(mat):
    """The sheet body, and the front with its hood and chin."""
    edge = [(shell.rear_y(z) - 14, z) for z in (0, 21, 75, 165, 262, 325, 345.5, 358.4)]  # reaches into the hollow of the moulding
    return [geo.prism("f", [(0, 0), *edge, (-352, H), (0, H)], "x", -W2, W2, mat), *shell.far(mat)]
