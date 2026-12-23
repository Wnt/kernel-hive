"""M477fdw: scanner unit with its glass, lid with the document feeder, tilted touch panel. Same axes and sources as m477_case.py."""

import math

import geo
from geo import Vector
from machines.m477_case import block, cuts, inset, rr, sign, slab
from ports import rounded

SX, SF, SB = 208.0, -98.0, 211.0  # scanner unit in plan
SEAM = 354.0  # joint between the unit and its lid
Z0, TOP = 364.6, 403.0  # upper face of the lid plate, top of the feeder
FF, FB = -97.0, 212.0  # front and rear of the feeder
FX0, FX1 = -209.0, 133.6
WELL = (-72.0, -53.0, 163.0)  # feeder tray: left end, front, rear


def base(m):
    r = (18, 18, 18, 18)
    prof = [(10, 331), (8.5, 331), (3.4, 334.9), (1.5, 336), (0.7, 336.7), (0.2, 337.8), (0, 339.2), (0, 352.3), (0.2, 353), (0.7, SEAM - 0.7)]
    ob = geo.loft("scanner", [geo.xy(inset(-SX, SX, SF, SB, r, i, 7), z) for i, z in prof], m["white"])
    solid_cut = block(-215, -SX + 1.4, -88.9, -88.0, 325, 360)
    cuts(ob, geo.loft("c", [geo.xy(inset(-SX, SX, SF, SB, r, i, 7), z) for i, z in ((12, 333.5), (4, 343), (3, 360))], None), solid_cut)
    out = [ob]
    # upper frame with the two glasses (ESTIMATE from 366679373871/02)
    top = slab("frame", (-SX + 2.6, SX - 2.6, SF + 2.6, SB - 2.6, SEAM - 3.4, SEAM - 0.9), 15.5, m["white"], 0, 0, 6)
    cuts(top, block(-108, 194, -78, 146, 340, 360), block(-146, -124, -78, 146, 340, 360), block(-196, -170, -70, 60, SEAM - 2.2, 360))
    out.append(top)
    out.append(block(-109, 195, -79, 147, SEAM - 3.6, SEAM - 1.3, m["pane"], 0, "platen"))
    out.append(block(-147, -123, -79, 147, SEAM - 3.6, SEAM - 1.5, m["black"], 0, "strip"))
    # ribs under the unit that keep the paper down, uneven as in the frame edesta-suoraan-valoisa
    for x in (-100, -88, -73, -60, -45, -37, -22, -13, -4, 5, 19, 28, 37, 54, 75):
        out.append(geo.prism("rib", [(SF + 9.6, 331.5), (SF + 9.6, 329.4), (SF + 13, 328.2), (-14, 325.5), (-10, 331.5)], "x", x - 0.8, x + 0.8, m["white"]))
    # hinge sockets at the rear
    for x in (-119.5, 133.6):
        out.append(block(x - 14, x + 14, SB - 1, SB + 1.7, 351.2, 353.0, m["white"], 0.6, "tablip", 3))
        out.append(block(x - 13.6, x + 13.6, SB - 1, SB + 0.25, 346.6, 351.6, m["black"], 0, "tabgap"))
        out.append(block(x - 10, x + 10, SB - 1, SB + 2.4, 346.2, 350.6, m["white"], 0.7, "tab", 3))
    for x in (-18, -75):
        out.append(block(x - 3.4, x + 3.4, SB - 2, SB + 5, 344.5, 353, m["black"], 0.6, "hinge", 1))
    out.append(block(-72, -21, SB - 1, SB + 2.4, 349, 353.2, m["grey"], 0.5, "hinge", 1))
    out.append(block(-56, -33, SB - 1, SB + 3.4, 341.5, 346.3, m["white"], 0.6, "tab", 1))
    out.append(block(-57, -36, SB, SB + 5, 346.5, 353.5, m["black"], 1.0, "hinge", 1))
    return out


def crown(x):
    """The feeder's top falls away towards the left."""
    return TOP - 4.0 * max(0.0, (-165 - x) / 44) ** 2


JOIN = -21.5  # joint across the cover: wings from here to the right
UNDER = (  # underside of the front and of the rear wing: it leaves the lid in a soft S and rises to the free end
    ((-8, 363.6), (-7, 364.4), (-2, 365.1), (4, 367.1), (9.5, 370), (14.7, 372), (20, 373.2), (61, 379.2), (106, 386.2), (134, 390.6)),
    ((9, 363.6), (10, 364.4), (18, 365.1), (26, 367.1), (32.5, 370.4), (37.5, 373.6), (42, 375.3), (61, 379.2), (106, 386.2), (134, 390.6)),
)


def wing(m, rear, seg=5, stations=None):
    """Arm of the feeder beside its tray, one loft: 16 mm corner in plan, underside rounded into the outer face."""
    u = UNDER[rear]
    y0, y1 = (WELL[2], FB) if rear else (FF, WELL[1])
    if stations is None:
        stations = [JOIN, *(p[0] for p in u[:-1]), 40, 84, *(FX1 - 16 + 16 * math.sin(math.radians(a)) for a in range(0, 55, 9)), *(FX1 - 3 + 3 * math.sin(math.radians(a)) for a in range(0, 91, 15))]
    loops = []
    for x in sorted(stations):
        d, e = max(0.0, x - FX1 + 16), max(0.0, x - FX1 + 3)
        e = 3 - math.sqrt(max(0.0, 9 - e * e))
        out = 16 - math.sqrt(max(0.0, 256 - d * d))
        zb = next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(u, u[1:], strict=False) if a[0] <= x <= b[0]), 363.6) + e
        a, b, zt = y0 + e + (0 if rear else out), y1 - e - (out if rear else 0), TOP - e
        t = min(1.0, max(0.0, (x - u[1][0]) / 30))
        low = 0.3 + 6.7 * t
        f = min(1.0, (zt - zb - 0.6) / (3.0 + low))  # the two outer corners must fit above each other, or the end folds
        radii = (low * f, 3.0 * f, 0.8, 0.3 + 1.7 * t) if rear else (0.3 + 1.7 * t, 0.8, 3.0 * f, low * f)
        loops.append(geo.yz(geo.rrect(b - a, zt - zb, radii, seg, (a + b) / 2, (zt + zb) / 2), x))
    ob = geo.loft("wing", loops, m["white"])
    geo.shade(ob, math.radians(40))
    return ob


def underside(m):
    """Lid from below, left of the white backing: feeder rollers in a white rib plate, white strip in a black field."""
    lo, hi = SEAM - 0.2, SEAM + 0.9
    out = [block(-141, -115.5, -96, 172, lo + 0.3, hi, m["black"], 0, "strip"), block(-163.5, -157.5, -78, 152, lo + 0.3, hi, m["black"], 0, "strip")]
    out += [block(-157, -141.5, -76, 150, lo, hi, m["white"], 0, "mech"), block(-197.5, -164, -82, 154, lo, hi, m["white"], 0, "mech")]
    out.append(block(-75, -14, 156, 178, lo + 0.3, hi, m["black"], 0, "strip"))
    dark = lo - 0.05
    for y0, y1 in ((-59, -34), (-32, -7), (11, 41), (68, 91), (93, 116)):  # pockets with crossed ribs
        out.append(block(-196, -184, y0, y1, dark, hi, m["black"], 0, "mech"))
        for s in (-1, 1):
            a, b = (-196, y0), (-184, y1)
            if s < 0:
                a, b = (-184, y0), (-196, y1)
            out.append(geo.prism("mech", [(a[0] - 0.8, a[1]), (a[0] + 0.8, a[1]), (b[0] + 0.8, b[1]), (b[0] - 0.8, b[1])], "z", dark - 0.15, hi, m["white"]))
    out.append(block(-179.5, -175.5, -5, 65, dark, hi, m["black"], 0, "mech"))
    for y in (-28, 9, 43, 85):  # pinch rollers in their windows
        out.append(block(-183, -171.5, y - 9, y + 9, dark - 0.05, hi, m["black"], 0, "mech"))
        out.append(block(-181, -173.5, y - 6.5, y + 6.5, dark - 0.25, hi, m["foam"], 0, "mech"))
    return out


def lid(m, arts):
    plate = slab("lid", (-SX, SX, SF, SB, SEAM + 0.7, Z0), (18, 18, 18, 18), m["white"], 2.4, 0.6, 7)
    cuts(plate, block(-215, -SX + 1.4, -88.9, -88.0, 350, 370))
    foam = block(-114.5, 189, -82, 150, SEAM - 0.6, SEAM + 0.6, m["foam"], 0, "foam")
    r = (16, 16, 24, 5)
    loops = [geo.xy(inset(FX0, FX1, FF, FB, r, 0, 7), Z0 - 1)]
    for i, a in geo.edge_arc(3.0, 4)[::-1]:
        loops.append(geo.xy(inset(FX0, FX1, FF, FB, r, i, 7), lambda x, y, a=a: crown(x) - a))
    under_l = underside(m)
    ob = geo.loft("feeder", loops, m["white"])
    cuts(ob, block(JOIN, 200, -150, 260, 340, 430))  # the wings are parts of their own
    x0, y0, y1 = WELL
    for q, r, z in ((0, 6.0, 381), (2.2, 8.0, TOP - 0.55)):  # rounded corners, a fine lip round the opening
        cuts(ob, geo.prism("c", rr(x0 - q, 60, y0 - q, y1 + q, (0.3, 0.3, r, r), 7), "z", z, 430, None))
    cuts(ob, block(-200, x0 - 4, FF + 6, FB - 6, 340, 394))  # hollow of the feeder
    # cover joints: across both wings, along the front edge, round the rear corner
    for a, b in ((-105, -53.5), (163.5, 208)):
        cuts(ob, block(-22.5, -21.5, a if a > 0 else -88.4, b, 401.0, 410))
    cuts(ob, block(-215, -21.6, -88.9, -88.0, 397.0, 410), block(-215, -207.4, -88.9, -88.0, 350, 410))
    cuts(ob, block(-215, -208.5, -87, 162, 385.3, 385.8), block(-215, -206.8, 163.9, 215, 384.9, 385.9), block(-215, -206.8, 162.9, 163.9, 350, 385.9))
    cuts(ob, block(-206, -169, 211.2, 215, 385, 386))
    out = [plate, foam, ob, *under_l, *(wing(m, k) for k in (0, 1)), block(JOIN, 14, y0 - 0.5, y1 + 0.5, Z0 - 0.6, 380.9, m["white"], 0, "core")]
    rim = slab("rim", (-SX + 4, SX - 4, SF + 4, SB - 4, SEAM - 0.4, SEAM + 1.2), 14, m["foam"], 0, 0, 7)  # edge that closes the joint
    cuts(rim, slab("c", (-SX + 5.4, SX - 5.4, SF + 5.4, SB - 5.4, SEAM - 3, SEAM + 4), 12.6, None, 0, 0, 7))
    out.append(rim)
    out.append(block(-190, x0 - 1, FF + 8, FB - 12, Z0 - 0.4, Z0 + 0.6, m["black"], 0, "fill_feeder"))
    out += hump(m)
    # exit of the feeder: smoky wall between the wings
    out.append(block(13.6, 14.6, -52.8, 162.8, Z0, 381, m["grey"], 0, "exit"))
    for i in range(12):
        out.append(block(14, 17, -46 + i * 18.4, -44.6 + i * 18.4, Z0, 380, m["grey"], 0.2, "exitrib", 1))
    return out + in_tray(m) + out_stack(m)


def hump(m):
    """Raised strip at the rear of the feeder, over the hinges, with its cooling slots."""
    x0, x1 = -170.2, -8.8
    low = slab("hump", (x0, x1, 200, 225.9, 354.6, 385.2), (0.3, 5, 5, 0.3), m["white"], 0.6, 2.0, 4)
    slots = [block(-108.6 - i * 5.98, -106.2 - i * 5.98, 222.6, 230, 364.6, 381.4) for i in range(6)]
    geo.cut(low, slots, m["black"])
    geo.cut(low, [block(-99.8, -93.4, 222.6, 230, 365.7, 372, r=0.9)], m["black"])
    grooves = [block(-104.7 - i * 5.98, -104.2 - i * 5.98, 225.5, 230, 357, 384) for i in range(7)]
    geo.cut(low, grooves)
    up = geo.prism("humptop", [(200, 386), (225.9, 386), (225.9, 393.6), (213, 399.8), (200, 399.8)], "x", x0, x1, m["white"], 1.6, 3)
    cuts(up, block(-22.5, -21.5, 212.3, 230, 380, 410))
    cuts(low, block(-22.5, -21.5, 225.2, 230, 354, 390))
    return [low, up]


def in_tray(m):
    """Feeder input: level floor with two slots, then the ramp, two paper guides."""
    x0, y0, y1 = WELL
    a, b = y0 + 0.3, y1 - 0.3
    floor = block(x0 + 0.2, 20.6, a, b, 380.6, 382.2, m["dark"], 0, "well")
    cuts(floor, block(-24.4, -17.6, -48, 157, 370, 390))
    ramp = geo.prism("ramp", [(21.4, 381.6), (21.4, 386.2), (131.6, 402.2), (133.4, 401.4), (133.4, 390), (131, 389.2), (30, 378.4)], "y", a, b, m["dark"], 0.7, 2)
    out = [floor, ramp]
    out.append(block(-26, -15, -49, 158, 377.5, 379, m["strip"], 0, "rack"))
    out.append(block(x0 + 0.3, x0 + 1.2, a, b, 381, 396, m["dark"], 0, "wall"))
    for s, y, h in ((1, 103.0, 31.0), (-1, 5.0, 31.0)):  # rear guide, front guide
        g = [(-56, 382.6), (4, 382.6), (4, 382.6 + h - 4), (1.5, 382.6 + h), (-53.5, 382.6 + h), (-56, 382.6 + h - 4)]
        out.append(geo.prism("sideguide", rounded(g, 1.6, 2), "y", y - 1.6, y + 1.6, m["dark"], 0.7, 2))
        out.append(slab("sidefoot", (-56, 14, min(y, y - s * 27), max(y, y - s * 27), 382.3, 384.4), 5, m["dark"], 0.6, 0, 4, 2))
    # ribs under the ramp's end
    for i in range(14):
        out.append(block(126, 131.6, -44 + i * 15.4, -42.9 + i * 15.4, 386.8, 390.4, m["dark"], 0, "rampend"))
    return out


def out_stack(m):
    """Output tray on the lid: a flat dark sheet with a wedge on it that dips in the middle."""
    y0, y1 = -74.6, 169.2
    sheet = geo.prism("sheet", rounded([(15, Z0 - 0.8), (209.6, Z0 - 0.8), (209.6, 356.6), (211.4, 356.6), (211.4, Z0 + 0.4), (210.4, Z0 + 1.2), (15, Z0 + 1.2)], 0.4, 1), "y", y0, y1, m["dark"])
    cuts(sheet, block(209.0, 214, y0 - 1, y0 + 2.4, 350, 358.6), block(209.0, 214, y1 - 2.4, y1 + 1, 350, 358.6))
    ends = [(5 * (1 - math.cos(a)), 5 * (1 - math.sin(a))) for a in (math.pi / 2 * i / 6 for i in range(7))]
    rows = [(-56 + q, pull) for q, pull in ends] + [(y, 0.0) for y in range(-38, 140, 12)] + [(149.8 - q, pull) for q, pull in ends[::-1]]
    secs = []
    for y, pull in rows:
        t = (y - 46) / 100
        h = 377.8 + 6.2 * t * t
        secs.append([Vector(q) for q in ((18, y, Z0), (206.8 - pull, y, Z0), (205.2 - pull, y, h - 3), (204.5 - pull, y, h - 1.3), (203.4 - pull, y, h - 0.35),
                                         (202 - pull, y, h), (110, y, 367 + (h - 367) * 0.52 - pull * 0.1), (18, y, Z0 + 1.6))])  # fmt: skip
    wedge = geo.loft("wedge", secs, m["dark"])
    for y in (-1.4, 92.4):
        cuts(wedge, block(171.8, 214, y - 0.4, y + 0.4, 350, 400))
        cuts(sheet, block(203, 214, y - 0.4, y + 0.4, 350, 367))
    cuts(wedge, geo.prism("c", [(171.4, 376), (172.2, 376), (172.2, 400), (171.4, 400)], "y", -1, 92, None))
    return [sheet, wedge]


# --- touch panel -----------------------------------------------------------

PC = (-144.9, -143.8, 371.0)  # middle of the glass
TILT = -56.3
PW, PH = 128.6, 99.0
LCD = (95.04, 53.86)
LCD_Z = 2.4  # its middle over the middle of the glass


def tilted(ob):
    return geo.move(ob, PC, (TILT, 0, 0))


def panel(m, arts):
    def lp(i, y, r=9.0, low=0.0):  # `low`: the back is bevelled away along its lower edge
        return geo.xz(geo.rrect(PW - 2 * i, PH - 2 * i - low, max(r - i, 1), 8, 0, low / 2), y)

    glass = geo.loft("face", [lp(0.9, 0), lp(0.35, 0.25), lp(0, 0.8), lp(0, 2.6), lp(0.8, 2.6)], m["gloss"])
    back = geo.loft("panelback", [lp(0.8, 2.5), lp(0.2, 3.0), lp(0.2, 5.0, 9, 0.8), lp(0.3, 8, 9, 3.4), lp(0.7, 10.4, 9, 6), lp(1.8, 13, 9, 9), lp(3.6, 14.8, 9, 11.5), lp(6.4, 16, 9, 14), lp(11, 16.6, 9, 17)], m["white"])
    # bright hairline round the active field: 109 x 70 mm
    hair = []  # the video frames show only the upright two plainly
    for w, h, x, z, c in ((109.4, 0.35, 0, 35.9, "hair"), (109.4, 0.35, 0, -34.2, "hair"), (0.35, 70.1, -54.6, 0.85, "grey"), (0.35, 70.1, 54.6, 0.85, "grey")):
        hair.append(block(x - w / 2, x + w / 2, -0.12, 0.5, z - h / 2, z + h / 2, m[c], 0, "hair"))
    screen, edge = geo.crt_face(LCD[0] + 0.8, LCD[1] + 0.8, None, -0.1, LCD_Z, LCD, m["screen"], m["gloss"], 1, corner=0)
    keys = [sign(m, arts, k, 5.4, (x, -0.1, -29.6)) for k, x in (("back", -32.6), ("home", 0.2), ("help", 32.0))]
    neck = geo.prism("neck", [(9, -24), (24, -20), (24, 0), (9, 4)], "x", -38, 38, m["white"], 1.5, 2)
    parts = [glass, back, *hair, edge, neck, *keys]
    for ob in [*parts, screen]:
        tilted(ob)
    return parts, screen


# Bracket of the panel, side outlines in (y, z). ARM_L is its left end (137843638343/02). ARM_R is the cheek on the right: crease and
# lower edge triangulated from 137843638343/05 and 960062392232/03, 10 and 12 points, then laid in the plane x = -77 through /05.
ARM_L = (((-83, 350.2), (-104, 350.2), (-125, 350.2), (-141, 349.4), (-153, 347.2), (-161.5, 343.6), (-166.5, 338.6)),
         ((-166.5, 338.6), (-162.5, 333.8), (-151, 331.0), (-133, 329.6), (-108, 329.2), (-83, 329.2)))  # fmt: skip
ARM_R = (((-83, 348.5), (-97.3, 348.5), (-111.6, 348.1), (-121.7, 348.1), (-131.7, 348.2), (-140.3, 348.3), (-148.2, 347.3), (-153.5, 345.5), (-157.4, 342.7), (-159.7, 340.2), (-161.3, 337.9)),
         ((-161.3, 337.9), (-160.7, 334.9), (-161.1, 331.4), (-156.5, 330.5), (-151.3, 330), (-144.7, 329.8), (-136.8, 329.7), (-129.5, 329.7), (-125.5, 331.2), (-121.4, 333.3), (-117.4, 334.9), (-112.7, 335.7), (-106.6, 335.9), (-97.6, 336.4), (-83, 336.4)))  # fmt: skip


def spread(pts, n):
    """n + 1 points evenly along a smooth curve through pts."""
    p = [Vector((a, b, 0)) for a, b in pts]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    fine = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        t0, t1 = 0.0, (b - a).length ** 0.5
        t2 = t1 + (c - b).length ** 0.5
        t3 = t2 + (d - c).length ** 0.5
        for i in range(24):
            t = t1 + (t2 - t1) * i / 24
            a1, a2, a3 = a.lerp(b, (t - t0) / (t1 - t0)), b.lerp(c, (t - t1) / (t2 - t1)), c.lerp(d, (t - t2) / (t3 - t2))
            fine.append(a1.lerp(a2, (t - t0) / (t2 - t0)).lerp(a2.lerp(a3, (t - t1) / (t3 - t1)), (t - t1) / (t2 - t1)))
    fine.append(p[-2])
    run = [0.0]
    for a, b in zip(fine, fine[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n + 1):
        w = run[-1] * i / n
        while j < len(fine) - 2 and run[j + 1] < w:
            j += 1
        q = fine[j].lerp(fine[j + 1], min(1.0, (w - run[j]) / (run[j + 1] - run[j])))
        out.append((q.x, q.y))
    return out


def cheek(ob, n, rows):
    """Closes the last ring with even quads from its upper to its lower edge, slightly convex."""
    import bmesh  # only inside Blender: the art stage imports this file too

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    ring = bm.verts[-(2 * n + 1) :]
    lines = []
    for i in range(n):
        a, b = ring[i], ring[2 * n - i]
        high = min(1.0, (a.co - b.co).length / 14)
        inner = [bm.verts.new(a.co.lerp(b.co, k / rows) + Vector((1.1 * high * math.sin(math.pi * k / rows), 0, 0))) for k in range(1, rows)]
        lines.append([a, *inner, b])
    for p, q in zip(lines, lines[1:], strict=False):
        for k in range(rows):
            bm.faces.new((p[k], q[k], q[k + 1], p[k + 1]))
    for k in range(rows):
        bm.faces.new((lines[-1][k], ring[n], lines[-1][k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def arm(m, n=36, far=False):
    """Bracket that carries the panel, one moulding from the left end to the cheek on the right. Along the cheek its crease
    sweeps up in an S from the gap at the panel's corner and the lower edge bellies out, then rises to the scanner."""
    left, right = ([spread(q, n) for q in side] for side in (ARM_L, ARM_R))
    x0, x1 = -209.0, -77.6

    def ease(a, b, v):
        t = min(1.0, max(0.0, (v - a) / (b - a)))
        return t * t * (3 - 2 * t)

    def ring(x, e=0.0, sink=0.0, close=0.0):
        """Outline at x; e draws it in all round, sink rolls the top down, close draws both edges towards each other."""
        w = ease(-156, -106, x)
        dip = -3.8 * ease(-176, -140, x) * (1 - ease(-128, -90, x))  # belly behind the column, 137843638343/01; no deeper, or it would show in /05
        up = [(a + (c - a) * w, b + (d - b) * w - sink) for (a, b), (c, d) in zip(left[0], right[0], strict=True)]
        lo = [(a + (c - a) * w, b + (d - b) * w + dip * ease(-156, -132, a) * (1 - ease(-124, -104, a))) for (a, b), (c, d) in zip(left[1], right[1], strict=True)]
        mid = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(up, lo[::-1], strict=True)]
        pts = [*up, *lo[1:]]
        t = min(1.0, max(0.0, (x - x1 + 6) / 6))  # front corner beside the gap, rounded in plan
        pts = [(y - 4 * w * math.sqrt(1 - t * t) * (1 - ease(-161, -146, y)), z) for y, z in pts]
        for i, (y, z) in enumerate(pts):
            c = mid[i if i <= n else 2 * n - i]
            k = close + min(0.9, e / max(1.0, math.dist((y, z), c)))
            pts[i] = (y + (c[0] - y) * k, z + (c[1] - z) * k)
        return geo.yz(pts, x)

    if far:
        loops = [ring(x) for x in (x0, -146, -118, -98, x1)] + [ring(x1 + 0.9, 0.5)]
    else:
        loops = [ring(x0 + a, i) for i, a in geo.edge_arc(1.4, 4)]
        loops += [ring(x) for x in (-190, *range(-178, -84, 4))]
        loops += [ring(x1 - 6 * (1 - t), 0, 1.0 * t * t) for t in (0, 0.26, 0.5, 0.71, 0.87, 0.97)]  # the top rolls off before the crease
        loops += [ring(x1 + a, 0.05 + i, 1.0, c) for a, i, c in ((0.15, 0, 0), (0.4, 0.2, 0))]
    ob = geo.loft("arm", loops, m["white"], True, False)
    cheek(ob, n, 1 if far else 6)
    geo.shade(ob, math.radians(32))
    if far:
        return [ob]
    # gap under the panel's lower edge: a hairline along the nose, wider at both ends
    def slit(xs, deep):
        nose = [ring(x)[n] for x in xs]
        return geo.loft("armgap", [[Vector((q.x, q.y + a, q.z + b)) for a, b in ((-0.15, -deep), (-0.15, 0.05), (3, 0.05), (3, -deep))] for q in nose], m["black"])

    corner = [x1 - 6 * (1 - t) for t in (0, 0.26, 0.5, 0.71, 0.87, 0.97)]
    out = [ob, slit([-199, *range(-186, -88, 4), *corner, x1 + 0.2], 0.7), slit([-199, -188], 2.3), slit([-91, -87, *corner[:4]], 2.3)]
    return [*out, block(-76.9, -76.3, SF - 0.2, SF + 0.4, 337.5, 347.8, m["grey"], 0, "hair")]
