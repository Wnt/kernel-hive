"""Rear of the Onyx2 rack: the two modules with their boards, power distribution, logic unit of the multimodule controller, cable guide.
Board panels from two photos of a real rack (commons photos onyx2-ir3 and onyx2-module) through GX/GZ and CX/CZ, which stretch the
pictures to the 445 mm between the rails; connectors of the I/O panel and of the DG5 from figures 2-7 and 2-4 of SGI's guide.
Set-up shown: one InfiniteReality pipe (GE, one RM/TM, DG5-2) and one node board, as the emulated machine has them."""

import math

import geo
import ports as pt

from machines.ibm_live import tag
from machines.onyx2_shape import handle, label, screws, slab

Y = 872.0  # depth of the panels' faces
DEEP = 560.0  # how far the boards reach in


def GX(px):
    return 223.0 - (px - 135) * 0.543


def GZ(py):
    return 1765.0 - (py - 175) * 0.543


def CX(px):
    return 222.0 - (px - 125) * 0.582


def CZ(py):
    return 740.0 - (py - 205) * 0.582


# name, left and right edge in the photo, kind
SLOTS = [("ge", 135, 166, "ge"), ("rm", 169, 251, "rm"), ("blank_1", 254, 338, "blank"), ("dg", 341, 422, "dg"), ("ktown", 426, 463, "ktown"), ("blank_2", 466, 507, "blank"),
         ("blank_3", 510, 597, "blank"), ("blank_4", 600, 684, "blank"), ("blank_5", 687, 772, "blank"), ("blank_6", 775, 861, "blank"), ("blank_7", 866, 948, "blank")]  # fmt: skip
TOP, LOW = 1766.0, 1361.0


def thumb(m, x, z, y=Y):
    return [geo.cylinder("thumbscrew", 6.2, y, y + 7, "y", m["steel"], (x, z), 14, 0.8), slab("thumbscrew_slot", x - 5, x + 5, y + 6.9, y + 7.1, z - 0.6, z + 0.6, m["black"])]


def panel(m, name, x0, x1, z0, z1, mat="zincr", y=Y):
    a, b = sorted((x0, x1))
    w = b - a
    pts = geo.rrect(w - 1.4, z1 - z0, min(5, w / 3), 3, (a + b) / 2, (z0 + z1) / 2)
    return geo.prism(name, pts, "y", y - 1.6, y, m[mat])


def w13(m, arts, x, z, y=Y):
    """13W3 socket on end, as on the DG5 board."""
    rect = arts["13w3"][0]
    shell = geo.prism("w13", geo.rrect(14, 44, 3, 2, x, z), "y", y, y + 1.2, m["steel"])
    face = geo.decal("d_13w3", 40, 9.4, (x, y + 3.05, z), (0, 0, -1), (-1, 0, 0), m["decal"], rect)
    return [shell, geo.prism("w13", geo.rrect(10, 40.5, 3, 2, x, z), "y", y + 1, y + 3, m["alu"]), face]


def bnc(m, x, z, y=Y, r=5.6):
    return [geo.cylinder("bnc", r + 1.6, y, y + 3, "y", m["steel"], (x, z), 6), geo.cylinder("bnc", r, y + 3, y + 13, "y", m["steel"], (x, z), 16, 0.8), geo.cylinder("bnc", r - 1.6, y + 12.6, y + 13.2, "y", m["black"], (x, z), 12)]


def dot(m, x, z, r, h, mat, y=Y):
    return geo.cylinder("dot", r, y, y + h, "y", m[mat], (x, z), 14)


PORTS = ((393, 482), (749, 838))  # the KTOWN board's two ports: upper and lower end in the photo
XTOWN = (756, 800, 400, 489)  # the Crosstown board in the compute module: left, right, upper and lower end of its port in the photo


def link_port(m, x, z0, z1):
    return [slab("link_port", x - 5, x + 5, Y, Y + 4, z0, z1, m["steel"], 1.5, 1), slab("link_port", x - 2.6, x + 2.6, Y + 4, Y + 4.4, z0 + 4, z1 - 4, m["black"])]


def ribbed(name, pts, r, mat, pitch=7.0, n=8):
    """Corrugated conduit through points: a tube whose radius steps up and down."""
    from mathutils import Vector

    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        k = max(2, round((c - b).length * 1.08 / (pitch / 2)))
        path += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3) for t in (s / k for s in range(k))]
    path.append(p[-2])
    side, loops = Vector((1, 0, 0)), []
    for i, q in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = (side - d * side.dot(d)).normalized()
        up, s = side.cross(d), r if i % 2 else r * 0.84
        loops.append([q + side * s * math.cos(2 * math.pi * j / n) + up * s * math.sin(2 * math.pi * j / n) for j in range(n)])
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(35))
    return ob


def crosstown(m):
    """The cable that joins the two modules: black conduit between two flat metal plugs. Plug and conduit from the photos, way from figure 6-41."""
    ax, bx = (GX(426) + GX(463)) / 2, (CX(XTOWN[0]) + CX(XTOWN[1])) / 2
    az, bz = (GZ(PORTS[1][0]) + GZ(PORTS[1][1])) / 2, (CZ(XTOWN[2]) + CZ(XTOWN[3])) / 2
    out = []
    for x, z, dz in ((ax, az, 24.0), (bx, bz, 26.0)):
        pts = [(Y + 4.6, z - dz), (Y + 20, z - dz), (Y + 34, z - dz - 14), (Y + 42, z - dz - 4), (Y + 30, z + dz * 0.4), (Y + 22, z + dz), (Y + 4.6, z + dz)]
        out += [geo.prism("link_plug", pts, "x", x - 7, x + 7, m["alu"], 1.2, 1), *(geo.cylinder("link_screw", 2.4, Y + 4, Y + 27, "y", m["steel"], (x, z + s * (dz - 5)), 10) for s in (-1, 1))]
    a, b = (ax, Y + 38, az - 34), (bx, Y + 38, bz - 34)
    mid = [(ax + 4, Y + 50, az - 70), (90, Y + 56, 1180), (110, Y + 54, 960), (90, Y + 56, 700), (20, Y + 60, 520), (-60, Y + 60, 470), (bx - 6, Y + 54, bz - 80)]
    return [*out, ribbed("link_cable", [a, *mid, b], 11.0, m["cord"])]


def xtown_slot(m, arts):
    """The Crosstown board of the compute module, in the upper row of XIO slots."""
    a, b = CX(XTOWN[0]), CX(XTOWN[1])
    x, lo, hi = (a + b) / 2, CZ(560), CZ(304)
    return [panel(m, "board_xtown", a, b, lo, hi), *screws(m, [(x, hi - 6), (x, lo + 6)], Y, 2.6, 1.2, True, 8), *link_port(m, x, CZ(XTOWN[3]), CZ(XTOWN[2])),
            slab("link_plate", x - 6, x + 6, Y, Y + 3, lo + 14, lo + 24, m["edge"], 1, 1), label(m, arts, "xtown", 13, x, Y + 0.2, hi - 17, True)]


def graphics_slot(m, arts, name, a, b, kind):
    x0, x1 = GX(a), GX(b)
    x = (x0 + x1) / 2
    out = [panel(m, f"board_{name}", x0, x1, LOW, TOP), *thumb(m, x, TOP - 6), *thumb(m, x, LOW + 7)]
    if kind == "ge":
        out += [handle(m, x, Y, GZ(442)), handle(m, x, Y, GZ(832))]
        out += [slab("ge_port", x - 5, x + 5, Y, Y + 1.5, GZ(365), GZ(242), m["alu"]), dot(m, x, GZ(316), 2.6, 1.8, "steel")]
        out += [geo.cylinder("board_led", 1.7, Y, Y + 0.8, "y", m["red"], (x + 3, GZ(q)), 10) for q in (225, 385)]
    elif kind == "rm":
        out += [handle(m, GX(195), Y, GZ(286)), handle(m, GX(230), Y, GZ(835))]
        out += [slab("rm_port", GX(228), GX(245), Y, Y + 2, GZ(385), GZ(280), m["steel"], 1, 1), slab("rm_port", GX(232), GX(241), Y + 2, Y + 4.5, GZ(378), GZ(287), m["brown"], 1, 1)]
    elif kind == "dg":
        out += [p for z in (1722, 1676, 1630, 1584) for p in w13(m, arts, x0 - 13, z)]
        out += [handle(m, GX(404), Y, GZ(632)), dot(m, GX(375), GZ(663), 5.2, 1.5, "black"), dot(m, GX(376), GZ(710), 4.4, 6, "gold"), dot(m, GX(376), GZ(710), 2, 6.3, "black")]
        out += bnc(m, GX(377), GZ(738)) + [slab("dg_d9", x0 - 14, x0 - 23, Y, Y + 5, GZ(795), GZ(765), m["black"], 1.5, 1)]
        out += [p for q in (822, 850, 885) for p in bnc(m, GX(385), GZ(q))]
    elif kind == "ktown":  # two ports, each covered by a plug or a plate; the pull between them
        out += [slab("link_plate", x - 6, x + 6, Y, Y + 1.6, GZ(378), GZ(240), m["alu"], 0.8, 1), handle(m, x + 4, Y, GZ(560), 9)]
        for hi, lo in PORTS:
            out += link_port(m, x, GZ(lo), GZ(hi))
        out += [dot(m, x, GZ(q), 3.6, 1.6, "steel") for q in (318, 702)]
    elif x0 - x1 > 30:
        out += screws(m, [(x0 - 11, GZ(225)), (x1 + 11, GZ(225)), (x0 - 11, GZ(470)), (x1 + 11, GZ(470)), (x0 - 11, GZ(703)), (x1 + 11, GZ(703)), (x0 - 11, GZ(905)), (x1 + 11, GZ(905))], Y, 2.4, 1.2, True, 8)
    if kind != "blank":
        out.append(label(m, arts, kind, {"ge": 8, "rm": 13, "dg": 12, "ktown": 13}[kind], x, Y + 0.2, TOP - 18, True))
    return out


def graphics_module(m, arts):
    """Sheet case, power supply grille under the boards."""
    z = m["zinc"]
    x0, x1 = 224, -226
    out = [slab("gfx_case", x1, x0, 160, Y - 4, 1768, 1770, z), slab("gfx_case", x1, x1 + 1.5, 160, Y - 2, 1206, 1770, z), slab("gfx_case", x0 - 1.5, x0, 160, Y - 2, 1206, 1770, z), slab("gfx_case", x1, x0, 160, Y - 4, 1206, 1208, z)]
    out.append(panel(m, "gfx_power", x0, x1, 1208, 1358))
    out += [slab("gfx_grille", GX(778), GX(303), Y, Y + 1, GZ(1172), GZ(1040), m["meshz"]), slab("gfx_grille", GX(878), GX(784), Y, Y + 0.8, GZ(1200), GZ(1085), m["meshz"])]
    out += [slab("gfx_rating", GX(690), GX(345), Y, Y + 0.3, GZ(1000), GZ(955), m["white"]), label(m, arts, "rating", 150, GX(517), Y + 0.45, GZ(977), True)]
    out += [slab("gfx_switch", GX(222), GX(190), Y, Y + 4, GZ(1062), GZ(1005), m["black"], 1, 1), geo.cylinder("gfx_inlet", 15, Y, Y + 6, "y", m["black"], (GX(224), GZ(1148)), 20, 1)]
    return out + screws(m, [(GX(x), GZ(y)) for x in (150, 300, 500, 700, 900) for y in (1185,)] + [(GX(150), GZ(990)), (GX(930), GZ(1010))], Y, 2.8, 1.3, True, 8)


NODES = [(130, 224), (228, 320), (324, 414), (418, 508)]


def node_slot(m, arts, i):
    """i = 3 is the node board, the others are fillers."""
    a, b = NODES[i]
    x0, x1 = CX(a), CX(b)
    x, z0, z1 = (x0 + x1) / 2, CZ(905), CZ(212)
    out = [panel(m, f"node_{i + 1}", x0, x1, z0, z1), *thumb(m, x, z1 - 8), *thumb(m, x, z0 + 8)]
    if i < 3:
        return out + screws(m, [(x0 - 9, CZ(275)), (x1 + 9, CZ(275)), (x0 - 9, CZ(475)), (x1 + 9, CZ(710))], Y, 2.6, 1.2, True, 8)
    out += [handle(m, CX(440), Y, CZ(348)), handle(m, CX(430), Y, CZ(830))]
    for r in range(8):  # two columns of eight lamps
        for c in range(2):
            led = geo.cylinder("node_led", 1.5, Y, Y + 0.7, "y", m["amber"], (CX(426 + 10 * c), CZ(492 + 9.4 * r)), 8)
            out += tag("lamp_node", led) if r > 5 else [led]
    out += [dot(m, CX(438), CZ(603), 3.2, 1.2, "steel"), dot(m, CX(430), CZ(764), 3.2, 1.2, "steel"), label(m, arts, "node", 16, x, Y + 0.2, z1 - 22, True)]
    return out + screws(m, [(CX(424), CZ(587)), (CX(466), CZ(587)), (CX(428), CZ(704))], Y, 2.6, 1.2, True, 8)


IO = (CX(512), CX(658), 565.0, 740.0 - 62.0)  # I/O panel: x, z


def io_panel(m, arts):
    """IO6G, places from figure 2-7: 228 x 490 units there."""
    x0, x1, z0, z1 = IO

    def X(u):
        return x0 + (x1 - x0) * u / 228

    def Z(v):
        return z1 - (z1 - z0) * v / 490

    out = [slab("io_panel", x1, x0, Y - 1.5, Y, z0, z1, m["plate"]), label(m, arts, "io6g", x0 - x1, (x0 + x1) / 2, Y + 0.12, (z0 + z1) / 2, True, h=z1 - z0)]
    for u, v in ((34, 65), (34, 127), (84, 35), (84, 97)):
        out += bnc(m, X(u), Z(v), Y, 4.6)
    for v in (152, 192):
        out.append(slab("io_optical", X(92) - 4.6, X(92) + 4.6, Y, Y + 4, Z(v) - 4.6, Z(v) + 4.6, m["black"], 0.8, 1))
    out += [slab("io_parallel", X(141) - 4, X(141) + 4, Y, Y + 4, Z(178), Z(78), m["steel"], 1.5, 1), slab("io_parallel", X(141) - 2, X(141) + 2, Y + 4, Y + 4.4, Z(170), Z(86), m["black"])]
    out += [slab("io_scsi", X(193) - 4.6, X(193) + 4.6, Y, Y + 4.5, Z(186), Z(38), m["steel"], 2, 1), slab("io_scsi", X(193) - 2.4, X(193) + 2.4, Y + 4.5, Y + 4.9, Z(178), Z(46), m["black"], 0.8, 1)]
    for u in (35, 86, 137, 188):
        out += [slab("io_serial", X(u) - 4.8, X(u) + 4.8, Y, Y + 4.6, Z(292), Z(240), m["steel"], 2, 1), slab("io_serial", X(u) - 3, X(u) + 3, Y + 4.6, Y + 5, Z(286), Z(246), m["black"], 1, 1)]
        out += [dot(m, X(u), Z(v), 2.4, 4, "steel") for v in (229, 304)]
    for u in (42, 85, 145, 188):
        out += [dot(m, X(u), Z(341), 5.4, 2, "steel"), dot(m, X(u), Z(341), 4.4, 2.3, "black")]
    for u, v, c in ((46, 385, "white"), (89, 385, "red"), (46, 427, "white"), (89, 427, "red")):
        out += [dot(m, X(u), Z(v), 4.8, 3, c), dot(m, X(u), Z(v), 3.2, 8, "gold"), dot(m, X(u), Z(v), 1.6, 8.3, "black")]
    for u, v in ((146, 384), (185, 384), (44, 468), (85, 468), (38, 178)):
        out += [dot(m, X(u), Z(v), 3.4, 1.6, "steel"), dot(m, X(u), Z(v), 1.9, 1.9, "black")]
    out += [slab("io_ethernet", X(186) - 8, X(186) + 8, Y, Y + 3, Z(468), Z(418), m["steel"], 0.8, 1), slab("io_ethernet", X(188) - 5, X(188) + 6, Y + 3, Y + 3.3, Z(462), Z(424), m["black"])]
    out += tag("lamp_net", geo.cylinder("io_led", 1.7, Y, Y + 1.4, "y", m["edge"], (X(198), Z(405)), 10))
    out += [geo.cylinder("io_led", 1.7, Y, Y + 1.4, "y", m["edge"], (X(u), Z(405)), 10) for u in (152, 167, 183)]
    return out


def compute_module(m, arts):
    z = m["zinc"]
    x0, x1, top, low = 224, -226, 746, 256
    out = [slab("cpu_case", x1, x0, 180, Y - 4, top - 2, top, z), slab("cpu_case", x1, x1 + 1.5, 180, Y - 2, low, top, z), slab("cpu_case", x0 - 1.5, x0, 180, Y - 2, low, top, z), slab("cpu_case", x1, x0, 180, Y - 4, low, low + 2, z)]
    out += [slab("cpu_plate", CX(890), CX(512), Y - 1.6, Y, CZ(300), CZ(212), m["zincr"]), slab("cpu_plate", CX(890), CX(850), Y - 1.6, Y, CZ(905), CZ(300), m["zincr"])]
    out += [slab("cpu_power", x1 + 2, x0 - 2, Y - 1.6, Y + 0, low, CZ(910), m["zincr"]), slab("cpu_power", CX(640), CX(150), Y, Y + 26, low + 6, CZ(960), m["zincr"], 1.5, 1)]
    out += [geo.cylinder("cpu_breaker", 11, Y, Y + 5, "y", m["black"], (CX(690), CZ(985)), 20, 1), slab("cpu_breaker", CX(690) - 3, CX(690) + 3, Y + 5, Y + 13, CZ(985) - 4, CZ(985) + 13, m["black"], 1.5, 1)]
    out.append(slab("cpu_inlet", CX(208), CX(178), Y, Y + 30, CZ(1018), CZ(992), m["black"], 3, 2))
    # fillers of the unused XIO slots: a short row over a long one, right of the I/O panel; one under it
    for i, (a, b) in enumerate(((662, 706), (709, 753), (756, 800), (803, 847))):
        for lo, hi, w in ((CZ(560), CZ(304), "up"), (CZ(905), CZ(568), "low")):
            if (a, w) == (XTOWN[0], "up"):
                continue
            out += [panel(m, f"xio_{w}_{i}", CX(a), CX(b), lo, hi), *screws(m, [((CX(a) + CX(b)) / 2, hi - 6), ((CX(a) + CX(b)) / 2, lo + 6)], Y, 2.6, 1.2, True, 8)]
    for i, (a, b) in enumerate(((512, 583), (587, 658))):
        out += [panel(m, f"xio_low_{4 + i}", CX(a), CX(b), CZ(905), IO[2] - 2), *screws(m, [((CX(a) + CX(b)) / 2, CZ(890))], Y, 2.6, 1.2, True, 8)]
    return out


def shelf(m):
    """Bare middle of the rack behind the disk door: the blanking sheet the photo shows over the compute module."""
    return [slab("blank_sheet", -224, 224, 860, 862, 750, 1204, m["zinc"])]


def logic_unit(m, arts):
    """Multimodule controller's box on the side wall, its six sockets towards the middle of the rack."""
    x = 296
    out = [slab("mmsc_unit", x, 352, 664, 884, 1230, 1690, m["steelpaint"], 2, 1)]
    for i, (y, z) in enumerate(((770, 1444), (800, 1456), (830, 1468), (770, 1412), (800, 1424), (830, 1436))):
        out += [geo.cylinder("mmsc_socket", 9, x - 4, x, "x", m["black"], (y, z), 16), geo.cylinder("mmsc_socket", 5.5, x - 4.4, x - 4, "x", m["steel"], (y, z), 12)]
    return [*out, slab("mmsc_inlet", x - 2, x, 780, 816, 1330, 1356, m["black"], 1, 1)]


def pdu(m, arts):
    out = [slab("pdu", 282, 350, 806, 880, 830, 1190, m["zincr"], 2, 1), slab("pdu_strap", 300, 330, 850, 856, 1188, 1226, m["steelpaint"]), slab("pdu_strap", 300, 330, 850, 856, 800, 832, m["steelpaint"])]
    for i in range(6):
        z = 1140 - 32 * i
        out += [slab("pdu_socket", 294, 326, 879, 881.5, z - 12, z + 12, m["black"], 1, 1), *(slab("pdu_socket", 310 + d - 1, 310 + d + 1, 881.4, 881.7, z - 4 - q, z + 4 - q, m["edge"]) for d, q in ((-7, 2), (7, 2), (0, -4)))]
    out += [slab("pdu_switch", 292, 328, 880, 884, 872, 934, m["black"], 2, 1), slab("pdu_switch", 305, 315, 884, 896, 900, 918, m["edge"], 2, 1)]
    return [*out, geo.cylinder("pdu_gland", 11, 880, 902, "y", m["black"], (310, 848), 16, 1)]


def cable_guide(m):
    """Black comb on the floor of the rack that the heavy XIO cables lie in."""
    out = [slab("cable_guide", -150, 190, 800 + d, 806 + d, 32, 92, m["black"], 1, 1) for d in (0, 74)]
    for i in range(8):
        x = -150 + i * 47.6
        out.append(slab("cable_guide", x, x + 7, 780, 906, 32, 128, m["black"], 2, 1))
    return out


def cords(m):
    """Mains cords inside the rack and the controller's thin cable, as in figure 2-2. They end on the floor plate behind the guide."""
    k = m["cord"]
    return [
        geo.tube("cord", [(GX(224), Y + 4, GZ(1148)), (GX(224), 930, GZ(1148) - 6), (238, 942, 1130), (262, 925, 900), (262, 915, 500), (232, 912, 150), (225, 915, 50), (225, 930, 33)], 6.5, k, 10, 8),
        geo.tube("cord", [(310, 900, 848), (310, 925, 835), (300, 930, 700), (286, 922, 300), (268, 915, 70), (262, 928, 33)], 6.0, k, 10, 8),
        geo.tube("cord", [(310, 881, 1108), (310, 912, 1108), (292, 918, 1060), (258, 905, 900), (250, 905, 420), (CX(193), 930, CZ(1005)), (CX(193), Y + 28, CZ(1005))], 3.6, k, 8, 8),
        geo.tube("cord", [(310, 881, 1140), (310, 908, 1142), (284, 905, 1210), (278, 850, 1310), (285, 800, 1343), (295, 798, 1343)], 3.6, k, 8, 8),
    ]
