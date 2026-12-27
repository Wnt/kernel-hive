"""Cabinet, system chassis and control panel of the ES40 pedestal. Same frame as es40_front.py.

Cabinet: two boxes, one on the other, with a loose top and right-hand panel (owner's guide, figure 5-2).
Chassis: the rack unit, 447 x 352 mm, with its three covers (figures 1-2 and 5-4).
"""

import math

import geo
import ports as pt

from machines import es40_front as front
from machines import es40_live as live
from machines import es40_rear as rear

BACK = 704.0
W = 508.0
SKIRT = 754.0  # lower edge of the top panel
MID = 376.0  # joint between the upper and the lower side panel
CH0, CH1, CF = 402.0, 753.0, -40.0  # chassis: bottom, top, front face
SHOULDER = CH0 + 295.0
CW, CT = 447.0, 406.0
CUT_X = 50.0  # wall between the card cage (left) and the PCI side (right)


def pan(name, mat, axis, a0, a1, b0, b1, depth0, depth1, r=2.0, t=1.0, edge=1.6):
    """Folded sheet: a shallow tray; its face is at depth1, its open side at depth0."""
    s = 1 if depth1 > depth0 else -1
    put = {"z": geo.xy, "x": geo.yz}[axis]
    w, h, ca, cb = a1 - a0, b1 - b0, (a0 + a1) / 2, (b0 + b1) / 2

    def lp(i, d, rad):
        return put(geo.rrect(w - 2 * i, h - 2 * i, max(rad - i, 0.05), 2, ca, cb), d)

    arc = geo.edge_arc(edge, 4)
    loops = [lp(t, depth1 - s * t, r), lp(t, depth0, r), lp(0, depth0, r)] + [lp(i, depth1 - s * d, r) for i, d in reversed(arc)]
    return geo.loft(name, loops, mat)


def top_panel(m):
    return [pan("top", m["blue"], "z", -W / 2, W / 2, 0.6, BACK, SKIRT + 0.6, front.TOP)]


def right_panel(m):
    return [pan("right", m["blue"], "x", 0.6, BACK, MID + 0.5, SKIRT - 0.4, W / 2 - 14, W / 2, 5.0, edge=3.5)]


def screw_brackets(m):
    """Angles at the upper front corners with the captive screws of the top and side panels."""
    out = []
    for s in (-1, 1):
        x = s * 232
        out.append(geo.box("angle", (24, 1.2, 54), (x, -6, 716), m["zinc"], 0.3, 1))
        for z in (758, 734) if s > 0 else (758,):
            out.append(geo.cylinder("captive", 4.4, -15, -6, "y", m["steel"], (x + s * 4, z), 14, 0.6))
    return out


def cabinet(m):
    """Fixed parts: lower box, left side, rear edges. The rear of the lower box is a plain sheet: no source shows it."""
    b = m["blue"]
    out = [pan("left", b, "x", 0.6, BACK, MID + 0.5, SKIRT - 0.4, -W / 2 + 14, -W / 2, 5.0, edge=3.5)]
    for s in (-1, 1):
        out.append(pan("lowside", b, "x", 0.6, BACK, 3.0, MID - 0.5, s * (W / 2 - 14), s * W / 2))
    out.append(geo.box("floor", (W - 4, BACK - 4, 1.2), (0, BACK / 2, 4), m["zinc"], 0))
    out.append(rear.holed("lowrear", -W / 2 + 1.5, W / 2 - 1.5, 4, MID - 1, BACK - 1, [], b))
    # upright strips either side of the chassis and the ledge under it
    frame = geo.box("rearframe", (W - 3, 1.0, SKIRT - MID - 1), (0, BACK - 1.5, MID + 1), b, 0)
    geo.cut(frame, [geo.prism("c", outline(-0.6), "y", BACK - 10, BACK + 10, None)])
    out.append(frame)
    out.append(rear.holed("lowfront", -W / 2 + 1.5, W / 2 - 1.5, 4, MID - 1, 0.8, [(-222, 222, 24, MID - 6)], b, 1.0, None, -1))
    out.append(rear.holed("upfront", -W / 2 + 1.5, W / 2 - 1.5, MID + 1, SKIRT - 1, 0.8, [(-225, 225, CH0 - 1, SKIRT - 1.01)], b, 1.0, None, -1))
    out.append(geo.box("rail", (W - 6, BACK - 6, 28), (0, BACK / 2, MID - 5.5), b, 0))
    out.append(geo.box("fill_shelf", (500, 3, 360), (0, 690, 6), b, 0))
    return out


def outline(i=0.0):
    a, b, z0, z1, z2 = CW / 2 - i, CT / 2 - i, CH0 + i, SHOULDER - i, CH1 - i
    return [(a, z0), (a, z1), (b, z1), (b, z2), (-b, z2), (-b, z1), (-a, z1), (-a, z0)]


def chassis(m):
    """Sheet shell with its openings, and the front plate."""
    z = m["zinc"]
    ob = geo.loft("chassis", [geo.xz(outline(1.2), CF + 1), geo.xz(outline(1.2), 698), geo.xz(outline(), 698), geo.xz(outline(), CF + 1)], z, False, False, True)
    geo.cut(ob, [geo.box("c", (CUT_X + 192, 670, 20), ((CUT_X - 192) / 2, 351, CH1 - 10), None, 0)])
    geo.cut(ob, [geo.box("c", (20, 506, SHOULDER - CH0 - 24), (CW / 2, 439, CH0 + 12), None, 0)])
    out = [ob]
    # front plate with the openings for media and disk cages
    f = geo.loft("chfront", [geo.xz(outline(), CF), geo.xz(outline(), CF + 1.2)], m["plate"])
    geo.cut(f, [geo.box("c", (162, 20, 169.2), (108, CF, 574.6), None, 0)])
    geo.cut(f, [geo.box("c", (196, 20, 153.6), (-115, CF, CH0 + 1.8), None, 0)])
    return [*out, f]


def covers(m):
    """The three loose covers, each with its quarter-turn screw and pull-up ring (figure 5-4)."""
    def plate(name, x0, x1, y0, y1, ring):
        out = [geo.box(name, (x1 - x0, y1 - y0, 1.4), ((x0 + x1) / 2, (y0 + y1) / 2, CH1), m["zinc"], 0.4, 1)]
        x, y = ring
        out.append(geo.prism("ringpit", geo.rrect(52, 26, 12.9, 6, x, y), "z", CH1 + 1.3, CH1 + 1.7, m["steel"]))
        out.append(geo.prism("ring", geo.rrect(20, 20, 9.9, 5, x + 12, y), "z", CH1 + 1.5, CH1 + 2.4, m["dark"]))
        out.append(geo.cylinder("allen", 6, CH1 + 1.3, CH1 + 2.6, "z", m["steel"], (x - 44, y), 16, 0.4))
        return out

    fan = plate("fancover", -198, CUT_X + 6, 10, 226, (-90, 60))
    card = plate("cardcover", -198, CUT_X + 6, 227, 692, (-70, 330))
    x = CW / 2
    pci = [geo.box("pcicover", (1.4, 516, SHOULDER - CH0 - 10), (x + 0.7, 436, CH0 + 5), m["zinc"], 0.4, 1),
           geo.cylinder("allen", 6, x + 1.3, x + 2.6, "x", m["steel"], (205, SHOULDER - 40), 16, 0.4),
           geo.prism("ringpit", geo.rrect(52, 26, 12.9, 6, 225, SHOULDER - 80), "x", x + 1.3, x + 1.7, m["steel"])]  # fmt: skip
    return fan, card, pci


# --- operator control panel ---------------------------------------------------

OX, OZ, OW, OY = -40.0, 579.0, 112.0, -74.0  # middle, foot, size, front face


def ocp(m, arts):
    """Moulded box 112 mm square: name plate, funnel down to the display, three buttons and two lamps."""
    k, y = m["ocp"], OY
    x1, z0, z1 = OX + OW / 2, OZ, OZ + OW

    def bow(x):  # the front is slightly bowed
        return y - 1.6 * (1 - ((x - OX) / (OW / 2)) ** 2)

    def lp(i, d, on):
        return [geo.Vector((x, (bow(x) if on else y) + d, z)) for x, z in geo.rrect_n(OW - 2 * i, OW - 2 * i, 1.6, 2, 6, OX, OZ + OW / 2)]

    shell = geo.loft("ocp", [lp(0, 33.5, False), lp(0, 1.4, True), lp(0.5, 0.4, True), lp(1.6, 0, True)], k)
    # funnel: arched lower edge outside, the display window inside
    fx, ft, fb = 49.0, z1 - 19.5, z1 - 63.7
    lx, lt, lb, lo = 33.0, z1 - 45.0, z1 - 58.7, -2.0
    n = 12

    def rim(g=0.0):
        low = [(-fx + 2 * fx * i / n, fb - 6.7 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
        top = [(fx, ft + g), (-fx, ft + g)]
        return [(OX + x, z) for x, z in low + top]

    def win():
        low = [(-lx + 2 * lx * i / n, lb) for i in range(n + 1)]
        return [(OX + lo + x, z) for x, z in low + [(lx, lt), (-lx, lt)]]

    cutter = geo.loft("c", [geo.xz(rim(), y - 6), geo.xz(rim(), y + 15)], None)
    geo.cut(shell, [cutter], k)
    lip = [geo.Vector((x, bow(x) + 0.02, z)) for x, z in rim()]
    fun = geo.loft("funnel", [lip, geo.xz(win(), y + 3.4), geo.xz(win(), y + 5.0)], k, False, False)
    geo.shade(fun, math.radians(20))
    out = [shell, fun]
    # name plate field, a shallow frame above and below
    zn = z1 - 11.2
    def ridge(pts, w, mat=k):
        """Raised line with sloping flanks, so that it catches the light; pts are (x, z), w its half width at the foot."""
        loops = []
        for n, (x, z) in enumerate(pts):
            a, b = pts[max(n - 1, 0)], pts[min(n + 1, len(pts) - 1)]
            q = math.hypot(b[0] - a[0], b[1] - a[1])
            u, v = -(b[1] - a[1]) / q, (b[0] - a[0]) / q
            loops.append([geo.Vector((OX + x + u * h, bow(OX + x) - d, z + v * h)) for h, d in ((-w, -0.2), (-w * 0.85, 0.7), (-w * 0.6, 0.8), (w, -0.2))])
        return geo.loft("rule", loops, mat)

    for z in (z1 - 4.6, z1 - 17.6):
        out.append(ridge([(-49.6, z), (-25, z), (0, z), (25, z), (49.6, z)], 1.1))
    for q in (-49, 49):
        out.append(ridge([(q, z1 - 17.6), (q, z1 - 4.6)], 1.1))
    out.append(ridge([(x - OX, z - 0.5) for x, z in rim()[: n + 1]], 0.62, m["ocplip"]))  # bright lip under the display
    rect, asp = arts["name"]
    w = 89.0
    out.append(geo.wrap_decal("d_name", lambda a, b: geo.Vector((OX + a * w, bow(OX + a * w) - 0.1, zn + b * w / asp)), m["decal"], rect, 6, 1))
    # controls
    zb = z1 - 76.5
    for x, sign in ((-41.0, "power"), (0.0, "halt"), (36.0, "reset")):
        cx, yy = OX + x, bow(OX + x)
        eye = [(-1 + i / 6, 1 - (1 - i / 6) ** 2) for i in range(12)]  # pointed oval, as in the photo
        eye += [(-a, -b) for a, b in eye]
        dish = [geo.xz([(cx - 7.8 * r * a, zb + 3.4 * r * b) for a, b in eye], yy + d) for r, d in ((1.0, -0.06), (0.86, 0.1), (0.4, 0.3))]
        out.append(geo.loft("dish", dish, m["ocpdark"], False, True))
        low = [(cx - OX + 6.6 * a / 5, zb - 3.4 * (1 - (abs(a) * 6.6 / 5 / 7.8)) ** 0.8 * (1 + 0.2 * abs(a) / 5)) for a in range(-5, 6)]
        out.append(ridge(low, 0.36, m["ocplip"]))
        out.append(geo.loft("button", [geo.xz(pt.circle(r, 16, cx, zb), yy + d) for r, d in ((3.1, 0.3), (3.1, -1.4), (2.7, -2.1), (1.6, -2.5))], k, False, True))
        out.append(geo.decal("d_" + sign, 7.6, 7.6, (cx, yy - 0.16, zb - 10.4), (1, 0, 0), (0, 0, 1), m["decal"], arts["s_" + sign][0]))
    for x, what in ((-29.0, "lamp_power"), (14.7, "lamp_halt")):
        cx = OX + x
        out += live.tag(what, geo.cylinder("ocplamp", 1.5, bow(cx) - 0.7, bow(cx) + 1, "y", m["lampoff"], (cx, zb - 0.6), 12, 0.3))
    out.append(geo.box("foot", (96, 1.0, 0.7), (OX, bow(OX) + 0.6, z1 - 99.5), k, 0.2, 1))
    # vent ribs on the right-hand side
    for i in range(11):
        out.append(geo.box("vent", (0.8, 24, 2.2), (x1, y + 18, z0 + 14 + 7.2 * i), m["dark"], 0))
    # and slots in its top: four in the middle, one at each end, short notches between them
    for q, w, d in ((-49, 5, 22), (-17, 5, 22), (-5.7, 5, 22), (5.7, 5, 22), (17, 5, 22), (49, 5, 22), (-41, 1.6, 9), (-28, 1.6, 9), (28, 1.6, 9), (41, 1.6, 9)):
        out.append(geo.box("vent", (w, d, 0.6), (OX + q, y + 32.5 - d / 2, z1 - 0.45), m["dark"], 0))
    lcd = geo.decal("ocp_display", 2 * lx, lt - lb, (OX + lo, y + 4.6, (lt + lb) / 2), (1, 0, 0), (0, 0, 1), m["lcd"], (0, 0, 1, 1))
    live.tag("lamp_display_power", lcd)
    return out, lcd
