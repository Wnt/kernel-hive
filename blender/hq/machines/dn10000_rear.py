"""Rear of the Apollo DN10000: the plated sheet with vents, card slots and sockets above, the painted hood of the two lower fans below.
Seen from behind, +X is at the left. Read off one photo with a solved camera; it is small, so words and pins are not in it."""

import math

import commodore as cbm
import geo
import ports

from machines import dn10000_dim as dim
from machines.dl380g9_kit import disc, rect, sheet
from machines.dn10000_dim import SHEET, SPLIT, slab

T = 1.2
FAN = (-117.0, 522.0, 61.0, 57.5)  # middle, half width, half height of the octagon
SLOTS = (172.0, 88.0, 477.0, 573.0)  # window of the AT cards
SLOT_X = [160.0 - 20.32 * i for i in range(4)]
VIDEO = [(x, z) for x in (228.0, 200.0) for z in (528.0, 503.0)]
D15, D25 = (216.0, 471.0), [(24.0, z) for z in (588.0, 569.0, 550.0)]
DIN, KNOB = (25.0, 511.0), (60.0, 475.0)
BAIL = (-200.0, 531.0)
HOOD = (174.0, -157.0, 172.0, 440.0)  # hood: left, right, lower edge, top
FOLD = 412.0
HOOD_SIDE = [(SHEET, HOOD[2]), (dim.REAR, HOOD[2]), (dim.REAR, FOLD), (SHEET + 2, HOOD[3]), (SHEET, HOOD[3])]
OPEN = ((153.0, 19.0), (-3.0, -138.0))  # the two openings of its slope
INLET = (-120.0, 72.0)
SCREWS = [(x, z) for x in (-244.0, 244.0) for z in (75.0, 194.0, 315.0, 436.0)]


def vents():
    out = []
    for i, (a, b) in enumerate(((238, 214), (206, 181), (174, 149), (142, 117), (109, 83), (76, 60))):
        out += [rect(b, a, 605.2 - 8.1 * j, 609.0 - 8.1 * j) for j in range((8, 8, 3, 3, 3, 14)[i])]
    return out


def octagon(x, z, a, b, k=0.42):
    p = ((a, -b * k), (a, b * k), (a * k, b), (-a * k, b), (-a, b * k), (-a, -b * k), (-a * k, -b), (a * k, -b))
    return [(x + u, z + v) for u, v in p]


def upper(m):
    """Upper sheet, true holes for the vents, the fan and the card window."""
    x, z, a, b = FAN
    s0, s1, s2, s3 = SLOTS
    holes = [*vents(), octagon(x, z, a, b), rect(s1, s0, s2, s3)]
    holes += [disc(q, 569.0, 2.6, 10) for q in (-38.0, -228.0)]
    out = [
        sheet(
            "rear", rect(-250.5, 250.5, SPLIT - 1, 619.2), holes, SHEET, SHEET - T, m["zinc"], back=bool(m.get("open"))
        )
    ]
    out.append(slab("ledge", -236, 236, SHEET - 2, SHEET + 9, SPLIT + 1.2, SPLIT + 2.6, m["zinc"], 0.3, 1))
    out.append(slab("seam", -27.0, -26.2, SHEET - 0.2, SHEET + 0.15, SPLIT + 3, 594, m["dark"]))
    out.append(slab("cover_strip", 6.0, -18.0, SHEET, SHEET + 5, 609.0, 612.5, m["cover"], 0.4, 1))
    dots = ((-211.0, 602, 3.4), (-222.0, 602, 3.4), (-233, 595, 2))
    out += [geo.cylinder("dot", r, SHEET, SHEET + 0.5, "y", m["black"], (q, w), 12) for q, w, r in dots]
    return out


def fan(m, arts):
    x, z, a, b = FAN
    return [
        geo.decal("mesh", 2 * a + 4, 2 * b + 3, (x, SHEET - 2.0, z), (-1, 0, 0), (0, 0, 1), m["print"], arts["mesh"][0])
    ]


def cards(m):
    """Window of the four AT slots: a plated frame, one card's bracket with a long connector, three blank plates."""
    a, b, z0, z1 = SLOTS
    y = SHEET - 13.0
    out = [
        slab("cage", a, a + 1, y, SHEET - T, z0, z1, m["steel2"]),
        slab("cage", b - 1, b, y, SHEET - T, z0, z1, m["steel2"]),
        slab("cage", b, a, y, SHEET + 6, z0 - 1, z0, m["zinc"]),
        slab("cage", b, a, y, SHEET - T, z1, z1 + 1, m["steel2"]),
        slab("cage_back", b, a, y - 2, y - 1, z0, z1, m["void"]),
        slab("cage_lip", b - 5, a + 5, SHEET - 0.2, SHEET + 3, z1 + 1, z1 + 3, m["zinc"], 0.4, 1),
    ]
    for i, x in enumerate(SLOT_X):
        out.append(slab("bracket", x - 9.2, x + 9.2, y, y + 1, z0 + 1, z1 - 2, m["zinc"]))
        out.append(slab("bracket_foot", x - 9.2, x + 9.2, y, y + 11, z0 + 0.6, z0 + 1.8, m["zinc"]))
        out.append(geo.cylinder("slot_screw", 3.4, z0 + 1.8, z0 + 4.2, "z", m["steel"], (x, y + 6), 8))
        if not i:
            out.append(slab("card_plug", x - 6, x + 6, y + 1, y + 7, 497, 564, m["black"], 0.8, 2))
            out.append(slab("card_mouth", x - 2.6, x + 2.6, y + 6.9, y + 7.2, 502, 559, m["void"]))
    return out


def bnc(m, arts, x, z, y):
    c = ports.circle
    st = [(7.4, y), (7.4, y + 2.4), (5.0, y + 2.5), (4.9, y + 11.2), (4.0, y + 11.6), (4.0, y + 6.0)]
    out = [ports.turned("bnc", [(c(r, 16), q) for r, q in st], m["brass"], x, z)]
    for s in (-1, 1):
        ends = sorted((x + s * 4.6, x + s * 5.9))
        out.append(geo.cylinder("bnc_pin", 0.9, *ends, "x", m["steel"], (y + 7.6, z), 6))
    out.append(ports.plate("bnc_face", c(4.1, 16), x, z, y + 6.4, m["print"], arts["bnc"][0], (8.8, 8.8)))
    return out


def sockets(m, arts):
    out = []
    for x, z in VIDEO:
        out += bnc(m, arts, x, z, SHEET)
    out += ports.dsub(m, arts, 15, *D15, SHEET, "d15")
    for x, z in D25:
        out += ports.dsub(m, arts, 25, x, z, SHEET, "d25")
    x, z = DIN
    c = ports.circle
    st = [(12.0, SHEET), (12.0, SHEET + 1.0), (9.6, SHEET + 1.4), (6.8, SHEET + 1.4), (6.8, SHEET + 0.3)]
    out.append(ports.turned("din", [(c(r, 20), q) for r, q in st], m["black"], x, z))
    out.append(ports.plate("din_face", c(6.8, 20), x, z, SHEET + 0.5, m["print"], arts["din8"][0], (13.4, 13.4)))
    x, z = KNOB
    st = [(6.4, SHEET), (6.0, SHEET + 5), (4.8, SHEET + 6.4)]
    out.append(ports.turned("knob", [(c(r, 16), q) for r, q in st], m["black"], x, z, False, True))
    # upright ribbon socket with a wire bail at each end
    x, z = BAIL
    out.append(slab("bail_plate", x - 11, x + 11, SHEET - 0.4, SHEET + 0.8, z - 46, z + 46, m["steel2"], 0.4, 1))
    out.append(slab("bail_body", x - 5.4, x + 5.4, SHEET, SHEET + 7, z - 32, z + 32, m["black"], 1.0, 2))
    face = arts["ribbon"][0]
    out.append(geo.decal("bail_face", 60, 8.6, (x, SHEET + 7.1, z), (0, 0, 1), (1, 0, 0), m["print"], face))
    for s in (-1, 1):
        hoop = ((-4.5, 1, 38), (-4.5, 9, 34), (0, 10, 33), (4.5, 9, 34), (4.5, 1, 38))
        p = [(x + u, SHEET + v, z + s * w) for u, v, w in hoop]
        out.append(geo.tube("bail", p, 0.8, m["steel"], 6, 3))
    out.append(slab("blank_plate", -248, -232, SHEET, SHEET + 0.9, 497, 577, m["zinc"], 0.3, 1))
    return out


def labels(m, arts):
    spots = [
        ("l_top1", -57, 603.5, 70), ("l_top2", -170, 603, 118), ("l_under", 130, 464, 70), ("l_ports", -7.5, 569.5, 9), ("l_orange", 26.5, 474.5, 38), ("l_white", 216, 160, 18),
        ("l_video", 243.5, 515, 13), ("l_video", 184, 515, 13), ("l_slots", 135, 580.5, 78),
    ]  # fmt: skip
    out = []
    for name, x, z, w in spots:
        q, aspect = arts[name]
        at = (x, SHEET + 0.2, z)
        out.append(geo.decal("label", w, w / aspect, at, (-1, 0, 0), (0, 0, 1), m["print"], q))
    return out


def lower(m):
    holes = [octagon(q, 389, 60, 47) for q in (87.5, -69.0)]
    out = [
        sheet(
            "rear",
            rect(-250.5, 250.5, dim.FOOT + 1, SPLIT - 1.6),
            holes,
            SHEET,
            SHEET - T,
            m["zinc"],
            back=bool(m.get("open")),
        )
    ]
    out.append(slab("ledge", -148, 176, SHEET, SHEET + 8, 443.6, 445.0, m["zinc"], 0.3, 1))
    out += [slab("side_rib", s * 196, s * 199, SHEET, SHEET + 2.4, 62, 442, m["zinc"], 0.4, 1) for s in (-1, 1)]
    out.append(slab("patch", -192, -171, SHEET, SHEET + 1.2, 60, 175, m["zinc"], 0.3, 1))
    out += [geo.cylinder("screw", 3.6, SHEET, SHEET + 2.0, "y", m["steel"], q, 10, 0.5) for q in SCREWS]
    return out


def lower_fans(m, arts):
    up, left, c = (0, 0, 1), (-1, 0, 0), arts["mesh"][0]
    return [geo.decal("mesh", 124, 98, (q, SHEET - 2.0, 389), left, up, m["print"], c) for q in (87.5, -69.0)]


def louvre(m, a, b, z):
    """One pressed louvre, open below."""
    k, y = m["cover"], dim.REAR
    loops = []
    for q, f in ((b, 0.0), (b + 7, 1.0), (a - 7, 1.0), (a, 0.0)):
        p = ((0, 4), (2.6 * f + 0.05, 2), (5.0 * f + 0.06, -7 * f), (4.4 * f + 0.03, -7.6 * f), (0, -7.6 * f))
        loops.append([geo.Vector((q, y + u, z + v)) for u, v in p])
    ob = geo.loft("louvre", loops, k)
    geo.shade(ob, math.radians(50))
    cbm.paint(ob, m["dark"], lambda f: f.normal.z < -0.8)
    return ob


def hood(m):
    """Painted hood that turns the air of the two lower fans down and out through its louvres."""
    x0, x1, z0, z1 = HOOD
    k, y = m["cover"], dim.REAR
    out = [slab("hood", x1, x0, y - 1.6, y, z0, FOLD, k, 0.6, 1)]
    out += [
        geo.prism("hood_side", HOOD_SIDE, "x", x0 - 1.5, x0, k),
        geo.prism("hood_side", HOOD_SIDE, "x", x1, x1 + 1.5, k),
    ]
    out.append(slab("hood_foot", x1 + 1.5, x0 - 1.5, SHEET, y - 1, z0, z0 + 1.4, k))
    ln = math.hypot(z1 - FOLD, y - SHEET - 2)
    top = [(x1, 0), (x0, 0), (x0, ln)]
    for a, b in OPEN:
        top += [(a, ln), (a, 44), (a - 26, 13), (b + 26, 13), (b, 44), (b, ln)]
    slope = sheet("hood_top", [*top, (x1, ln)], [disc(31, 9, 2.4, 8)], 0.0, -1.4, k)
    geo.move(slope, (0, y, FOLD), (math.degrees(math.atan2(y - SHEET - 2, z1 - FOLD)), 0, 0))
    out.append(slope)
    out += [louvre(m, a, b, 388.0 - 18.4 * i) for a, b in ((160.0, 22.0), (-4.0, -141.0)) for i in range(11)]
    out.append(geo.cylinder("hood_nut", 5.6, y - 0.5, y + 4.0, "y", m["black"], (10.0, 295.0), 16, 0.8))
    return out


def inlet(m):
    """Mains socket below the hood: the photo has two dark marks here, what they are is an estimate."""
    x, z = INLET
    o, i = ports.iec_outline(28.5, 21, 5.2, down=False), ports.iec_outline(24.2, 16.8, 4.6, down=False)
    y = SHEET
    st = [(o, y - 1), (o, y + 1.6), (i, y + 1.6), (i, y + 0.4)]
    out = [ports.turned("inlet", st, m["black"], x, z, False, True)]
    out += [geo.box("inlet_ear", (9, 1.6, 13), (x + s * 18, y + 0.7, z - 6.5), m["black"], 0.4, 1) for s in (-1, 1)]
    out.append(slab("inlet_floor", x - 13, x + 13, y + 0.1, y + 0.4, z - 9.5, z + 9.5, m["void"]))
    return out + ports.blades(m, x, z, y, down=False)
