"""The inside of the Sun Ultra 20, part by part, for the machine that opens.

SCALED    everything seen from the open side: Sun's straight-on photo Ultra20_leftopen_zoom.jpg
          (1.68 px a mm at the motherboard, 1.73 at the drives), checked against the board's
          ATX size of 244 x 305 mm and the rear openings in desk.py.
MEASURED  standard sizes: 3.5-inch drive 147 x 101.6 x 25.4, 5.25-inch drive 146 x 41.3,
          DIMM 133.35 x 30.5, 92 mm fan, Socket 939 package 40 x 40 mm.
ESTIMATED every depth away from the open side, wire routes, undersides, the power supply's inside.
Order of removal: user guide 819-2146, chapter 4.
"""

import math

import geo
import openable as op
import pipeline as pl
from machines.ultra20 import desk as ultra
from machines.ultra20 import in_art as ultra_in_art
from machines.ultra20 import units
from machines.ultra20.desk import B, block, F, FOOT, H, mesh_sheet, px, rx, SLAB, turn
from machines.ultra20.kit import CX, Kit, near, uv1, uv2, XO, yz

# --- chassis -------------------------------------------------------------------


def case(k):
    m, y0 = k.m, F + SLAB + 0.7
    z0, zt = FOOT, H - 25.8
    out = [k.box(-XO + 1.2, XO - 1.2, y0, B - 1, z0, z0 + 1.2, "galv")]
    for s in (-1, 1):  # base tray's walls
        out.append(k.box(s * XO, s * (XO - 1.1), y0, B, z0, z0 + 14.8, "silver", 0.4))
    # folded top cover: a flat channel
    t = 1.2
    prof = [(-XO, zt), (-XO, H - 1.6), (-XO + 1.6, H), (XO - 1.6, H), (XO, H - 1.6), (XO, zt), (XO - t, zt),
            (XO - t, H - 2.2), (XO - 2.2, H - t), (-XO + 2.2, H - t), (-XO + t, H - 2.2), (-XO + t, zt)]  # fmt: skip
    top = geo.loft("top", [geo.xz(prof, y0), geo.xz(prof, B)], m["silver"])
    out.append(top)
    out.append(k.box(XO - 1.1, XO, y0 + 0.4, B, z0 + 15.3, H - 26.2, "silver", 0.4))
    # the motherboard tray, and the raised field in front of it
    out.append(k.box(XO - 3.2, XO - 2, y0 + 3, B - 6, 8, H - 24, "sheet"))
    field = geo.prism("f", geo.rrect(152, 300, 12, 4, -127, 178), "x", XO - 5.4, XO - 3, None)
    out.append(k.ink(field, "sheet"))
    for y, z in ((-176, 134), (-176, 44)):  # lanced tongues
        out += [k.box(XO - 5.7, XO - 5.3, y - 6, y + 6, z - 6, z + 6, "char"),
                k.box(XO - 6.4, XO - 5.6, y - 3.4, y + 6, z - 4.6, z + 4.6, "sheet")]  # fmt: skip
    out += floor(k)
    # frame round the opening: top rail with its gasket, bottom rail, rear and front strips
    fx = -XO + 2.6
    for x0, x1, a, b, c, d in ((0, 1, y0, B - 1.5, 399, H - 24), (0, 14, y0, B - 1.5, H - 24.6, H - 23.6), (0, 1, y0, B - 1.5, z0 + 1, 21),
                               (0, 1, B - 20, B - 1.5, 172, 399), (0, 1, B - 9, B - 1.5, 21, 172), (0, 1, y0, y0 + 20, 21, 399),
                               (0, 9, B - 20.8, B - 20, 172, 399), (0, 9, B - 9.8, B - 9, 21, 172), (0, 9, y0 + 20, y0 + 20.8, 21, 399)):  # fmt: skip
        out.append(k.box(fx + x0, fx + x1, a, b, c, d, "galv"))
    # screw rail of the card brackets, with a tab for every slot
    out.append(k.box(-52, -51, 205, 216, 20, 168, "galv", 0.3))
    out.append(k.box(-52, -36, 216, 217, 20, 168, "galv", 0.3))
    for i in range(7):
        z = 151 - 20.6 * i
        out.append(k.box(-53.2, -52, 204, 216.5, z - 8.6, z + 6, "steel", 0.4))
        out += k.screw(-53.1, 210.3, z - 9.4 + 8, 3.3)
    for a, b in ((30, 180), (-150, -10)):
        out.append(k.box(fx - 0.5, fx, a, b, 400, 404.5, "gasket"))
        out.append(k.box(fx - 0.5, fx, a, b, 7, 11, "gasket"))
    catches = [(-199.4, 366.4 - 24 * i) for i in range(15)] + [(213.7, 366.4 - 23.1 * i) for i in range(9)]
    for y, z in catches:  # pressed square cups with a tongue; the side panel hooks into the front ones
        out.append(k.box(fx - 0.12, fx, y - 3.9, y + 3.9, z - 4, z + 4, "char"))
        out.append(k.box(fx - 0.5, fx - 0.1, y - 3, y + 4, z - 3.1, z + 3.1, "galv", 0.2))
    for i in range(8):
        y = -178 + 53 * i
        out.append(k.box(fx - 0.15, fx, y - 7, y + 7, 13, 18, "char"))
        out.append(k.box(fx - 0.5, fx - 0.1, y - 6, y + 7, 13.7, 17.3, "galv"))
        out.append(k.box(fx - 0.15, fx, y - 7, y + 7, 405.4, 407.6, "char"))
    out += front_sheet(k)
    out += bay(k)
    for u, v in HOLES:
        y, z = yz(u, v)
        out.append(k.metal(geo.cylinder("st", 3, CX + 1.7, XO - 3, "x", None, (y, z), 6), "gold"))
    return out


def floor(k):
    """Pressed field and rings of the bottom, adhesive cable saddles (their bands come off with the leads), the coil of the front lead."""
    out = []
    rim = [
        geo.xy(geo.rrect(178 - 2 * e, 372 - 2 * e, 14, 4, -4, 2), FOOT + 1.2 + d)
        for e, d in ((0, 0.1), (1.6, 1.1), (3.4, 1.1), (5, 0.1))
    ]
    out.append(k.metal(geo.loft("rim", rim, None, False, False), "galv"))
    for x, y in ((-62, 198), (-62, -190), (70, 198), (70, -190)):
        ring = [
            geo.xy([(x + r * math.cos(t), y + r * math.sin(t)) for t in turn(20)], FOOT + 1.2 + d)
            for r, d in ((11, 0.1), (9.6, 0.9), (8, 0.9), (6.6, 0.1))
        ]
        out.append(k.metal(geo.loft("ring", ring, None, False, False), "galv"))
    for y in (54, -17):  # two saddles hold the front panel's leads at the bottom
        z = FOOT + 1.2
        out.append(k.box(56, 84, y - 11, y + 11, z, z + 3.4, "clip", 0.8))
        out.append(k.box(20, 57, y - 2.6, y + 2.6, z + 1.5, z + 2.6, "clip"))
        for i in range(7):
            out.append(k.box(23 + 4 * i, 25 + 4 * i, y - 1.5, y + 1.5, z + 2.5, z + 2.75, "grey"))
    for y, z, up in ((-90, 101, 1), (-60, 62, 0)):  # and two on the wall
        x = XO - 5.4
        a, b = (6, 11) if up else (11, 6)
        out.append(k.box(x - 3.4, x, y - 11, y + 11, z - 9, z + 9, "clip", 0.8))
        out.append(k.box(x - 6, x - 3.2, y - a, y + a, z - b, z + b, "clip", 0.8))
        out.append(
            k.box(
                x - 4.4,
                x - 3.2,
                *((y - 2.6, y + 2.6, z + 8, z + 38) if up else (y - 38, y - 10, z - 2.6, z + 2.6)),
                "clip",
            )
        )
    return out


HOLES = [uv1(305, 105), uv1(1188, 103), uv1(1668, 100), uv2(160, 912), uv2(1195, 905), uv2(1677, 905), uv2(1675, 75),
         (17, 162)]  # fmt: skip


def front_sheet(k):
    """Steel front of the chassis behind the bezel, with the two bays and the air holes."""
    m, y = k.m, F + SLAB + 0.9
    sheet = block("sheet", -XO + 2.6, XO - 2.6, 8, H - 5, y, y + 1, m["galv"], 0, 1)

    def hole(x0, x1, z0, z1, r=2):
        return geo.prism("h", geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), "y", y - 5, y + 5, None)

    air = [(-60, 78, 200, 290)]
    geo.cut(sheet, [hole(-74, 74, 370.5, 412.5, 1), hole(-70, 74, 341, 364, 1), *(hole(*a) for a in air)])
    out = [sheet]
    for x0, x1, z0, z1 in air:
        pts = [(x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x1 + 1, z1 + 1), (x0 - 1, z1 + 1)]
        out.append(mesh_sheet("air", pts, y + 0.5, m["mesh"], 5.6))
    out.append(k.pic("perf", 0, y + 1.1, 109, 144, 129, (1, 0, 0)))
    out.append(k.pic("perf", 0, y - 0.1, 109, 144, 129, (-1, 0, 0)))
    return out


def bay(k):
    """Bracket of the DVD drive and the front I/O board, with the wire lever that locks the drive."""
    x, yf = -76.0, F + 20
    (ya, z1), (yb, _), (_, za), (_, zb) = near(690, 95), near(1115, 0), near(0, 295), near(0, 488)
    z1 = 411.0
    pts = [(ya, za), (yb + 3, za), (yb, za - 3), (yb, zb), (yf, zb), (yf, z1), (ya, z1)]
    out = [k.metal(geo.prism("bay", pts, "x", x - 0.6, x + 0.6, None), "galv"),
           k.metal(geo.prism("bay", pts, "x", -x - 0.6, -x + 0.6, None), "galv"),
           k.box(x, -x, yf, yb, zb - 0.6, zb + 0.6, "galv"), k.box(x, -x, yf, ya, 367.6, 368.8, "galv")]  # fmt: skip
    # foot flange screwed to the tray
    out.append(k.box(75, XO - 3, yf, -100, zb - 1.2, zb, "galv"))

    def slot(u, v, w, h, r, d=0.65, colour="char"):  # rounded hole, or a pressed field when it is lighter
        y, z = near(u, v)
        return k.metal(geo.loft("slot", [geo.yz(geo.rrect(w, h, r, 5, y, z), x - d)], None, True, False), colour)

    w = [near(888, 230), near(888, 145), near(905, 138), near(1125, 138), near(1135, 160)]
    v = [near(1200, 160), near(1212, 138), near(1430, 138), near(1445, 150), near(1445, 230)]
    for path in (w, v):
        out.append(k.wire([(x - 2.4, a, b) for a, b in path], 1.1, "steel", 6, 3))
    for a in (888, 1445):
        y, z = near(a, 190)
        out.append(slot(a + (-22 if a == 888 else 22), 175, 13, 10, 4.9))
        out.append(slot(a, 232, 3, 5, 1.4))
        out.append(k.box(x - 3.6, x - 0.6, y - 0.8, y + 0.8, z - 3.4, z + 5, "steel", 0.3))
    for a in (965, 1370):
        y, z = near(a, 150)
        out.append(slot(a, 168, 8, 12, 1.4))
        out.append(k.box(x - 4, x - 0.6, y - 2.8, y + 2.8, z - 3, z + 3.4, "steel", 0.4))
    y, z = near(1180, 372)
    out.append(k.metal(geo.cylinder("stud", 2.8, x - 1.4, x - 0.5, "x", None, (y, z), 14), "steel"))
    (p1, q0), (p0, q1) = near(1560, 330), near(1330, 312)
    out.append(k.box(x - 0.9, x - 0.5, p1, p0, q0, q1, "steel", 0.15))
    (y0, z0), (y1, z2) = near(1120, 208), near(1222, 152)
    out.append(k.box(x - 5, x - 1, y1, y0, z0, z2, "lime", 1.2, 2))
    y, z = near(1275, 366)
    out.append(k.metal(geo.cylinder("knob", 5.6, x - 5.5, x - 0.5, "x", None, (y, z), 20, 0.6), "lime"))
    out += k.screw(x - 5.4, y, z, 3)
    for a, b in ((1420, 1560),):
        (p0, q0), (p1, q1) = near(a, 440), near(b, 403)
        out.append(slot((a + b) / 2 - 8, 421, abs(p0 - p1) + 5, abs(q1 - q0) + 2.6, 5, 0.65))
        out.append(slot((a + b) / 2 - 8, 421, abs(p0 - p1) + 3.4, abs(q1 - q0) + 1, 4.3, 0.75, "steel"))
        out.append(k.box(x - 0.9, x - 0.5, p1 - 3, p0 - 7, q0 + 1.4, q1 - 1.4, "galv", 0.2))
    return out


# --- units -----------------------------------------------------------------------


def psu(k):
    """AcBel 400 W supply, 300-1794: 150 x 140 x 85 mm."""
    x0, x1, y0, y1, z0, z1, t = -54, 94, 84, B - 5.2, 325.6, 409.6, 1.0

    def ring(e, y):
        return geo.xz([(x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e)], y)

    can = geo.loft("can", [ring(t, y1), ring(0, y1), ring(0, y0), ring(t, y0)], None, False, False)
    out = [k.metal(can, "galv"), k.box(x0 + t, x1 - t, y0, y0 + 1, z0 + t, z1 - t, "galv")]
    f = x0 - 0.1
    out.append(k.pic("psu", f, 122.5, 367.5, 64, 70))
    out.append(k.pic("bar", f, 160.3, 362.5, 6.4, 57))
    out.append(k.pic("warn", f, 172, 351, 15.8, 32.6))
    out.append(k.pic("psufru", f, 188.6, 350.5, 15.4, 34.5))
    cx, cz = 42, 367  # intake fan in the front end
    out += fan_face(k, (cx, y0, cz), 36)
    out.append(k.box(-16, 10, y0 - 1.5, y0, 338, 362, "black", 0.8))
    for x, z in ((x0 + 6, z0 + 6), (x0 + 6, z1 - 6), (x1 - 6, z0 + 6)):
        out += [k.metal(geo.cylinder("s", 2.6, y0 - 1.4, y0, "y", None, (x, z), 8), "steel")]
    return out


def fan_face(k, at, r):
    """Round grille in a sheet facing the front: dark hole with rings."""
    cx, y, cz = at
    out = [k.metal(geo.cylinder("hole", r, y - 0.15, y + 0.2, "y", None, (cx, cz), 28), "black")]
    for q in (r - 1, r * 0.72, r * 0.44, r * 0.2):
        pts = [(cx + q * math.cos(t), y - 0.8, cz + q * math.sin(t)) for t in [*turn(24), 0.0]]
        out.append(k.wire(pts, 0.7, "steel", 4, 1))
    for a in (45, 135):
        c, s = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
        out.append(k.wire([(cx - c, y - 0.6, cz - s), (cx + c, y - 0.6, cz + s)], 0.7, "steel", 4, 1))
    return out


def dimm(k, n):
    """184-pin memory module n, pulled straight out of its slot."""
    z = 315 - (388 / 4 - 18) / 1.6623 + (n - 1) * 9.93
    cy, x1 = yz(uv1(1140, 0)[0], 0)[0], CX - 3.5
    x0, half, cx = x1 - 30.5, 133.35 / 2, x1 - 30.5 / 2
    out = [k.box(x0, x1, cy - half, cy + half, z - 0.55, z + 0.55, "green")]
    out.append(k.pic("dimm", cx, cy, z + 0.6, 133.35, 30.5, (0, -1, 0), (-1, 0, 0)))
    out.append(k.pic("dimm", cx, cy, z - 0.6, 133.35, 30.5, (0, 1, 0), (-1, 0, 0)))
    for s in (-1, 1):
        for i in range(9):
            y = cy - 57 + i * 14.2
            a, b = sorted((z + s * 0.6, z + s * 1.7))
            out.append(k.box(cx - 5.5, cx + 5.5, y - 5.6, y + 5.6, a, b, "char"))
    return out


def dvd(k):
    x, y0, y1, z0, z1 = 73, F + 18.8, near(445, 0)[0], 371, 411.6
    out = [
        k.box(-x, x, y0 + 5, y1, z0, z1, "steel", 0.7, 2),
        k.box(-x, x, y0 + 1, y0 + 5, z0 + 0.4, z1 - 0.4, "char", 1, 2),
    ]
    out.append(k.box(-64, 63, F + 10.5, y0 + 1.2, 385.2, 402.2, "black", 0.5))  # carries the front of the tray
    out.append(k.box(40, 54, y0 - 0.2, y0 + 1.2, z0 + 7, z0 + 13, "grey", 0.5))
    out.append(k.box(-60, -56, y0, y0 + 1.2, z0 + 8, z0 + 11, "black", 0.3))  # its lamp, unlit
    out.append(k.box(-x + 8, x - 8, y0 + 20, y1 - 30, z1, z1 + 0.5, "steel"))
    out.append(k.box(20, 60, y1, y1 + 1.6, z0 + 5, z0 + 14, "black"))
    out.append(k.pic("ide", 40, y1 + 1.7, z0 + 9.5, 38, 6, (-1, 0, 0), (0, 0, 1)))
    out.append(k.box(-14, 8, y1, y1 + 1.6, z0 + 5, z0 + 14, "ivory"))
    out.append(k.box(-46, -34, y1, y1 + 1.6, z0 + 5, z0 + 11, "black"))
    return out


def io_board(k):
    """Front I/O board 370-7957 in its bracket; the sockets come from the front panel."""
    y0, y1, z = F + 20.5, F + 92, 344.6
    out = [
        k.box(-66, 70, y0, y1, z - 0.8, z + 0.8, "green"),
        k.pic("io", 2, (y0 + y1) / 2, z + 0.9, 136, 71, (1, 0, 0), (0, 1, 0)),
    ]
    out.append(k.box(-69, 73, y0, y1 - 8, z - 5, z - 4, "silver"))
    for x in (-69, 72):
        out.append(k.box(x, x + 1, y0, y1 - 8, z - 5, z + 14, "silver"))
    zc = px(0, 273)[1]
    for a, b, c in ((214, 254, "black"), (262, 302, "black"), (320, 357, "steel"), (374, 410, "steel"),
                    (424, 448, "white"), (456, 480, "white"), (160, 177, "black")):  # fmt: skip
        x0, x1 = px(a, 0)[0], px(b, 0)[0]
        out.append(k.box(x0, x1, F + 9, F + 34, z + 0.8, zc + 5.5, c, 0.4))
    for x, w, c in ((-40, 26, "ivory"), (-6, 26, "yellow"), (32, 40, "black")):
        out.append(k.box(x - w / 2, x + w / 2, y1 - 14, y1 - 5, z + 0.8, z + 9, c, 0.4))
    for x, y in ((-20, y0 + 38), (12, y0 + 36), (44, y0 + 40), (58, y0 + 30)):
        out.append(k.metal(geo.cylinder("cap", 3, z + 0.8, z + 8, "z", None, (x, y), 12), "steel"))
    return out


# --- motherboard ---------------------------------------------------------------------

BIG, MID, SMALL = 4.4, 3.4, 2.6
CAPS1 = ((380, 235, MID, "cyan"), (355, 287, MID, None), (575, 563, MID, "cyan"), (575, 622, MID, "cyan"),
         (585, 783, MID, "cyan"), (585, 845, MID, "cyan"), (460, 893, MID, "cyan"), (427, 172, SMALL, None),
         (365, 540, SMALL, None), (810, 592, MID, "purple"), (825, 647, MID, "purple"), (825, 702, MID, "purple"),
         (825, 758, MID, "purple"), (825, 813, MID, "purple"), (825, 870, MID, "purple"), (825, 925, MID, "purple"),
         (830, 978, SMALL, None), (972, 103, MID, "purple"), (1322, 103, MID, "purple"), (1535, 103, MID, "purple"),
         (797, 455, BIG, None), (870, 473, BIG, None), (1548, 442, BIG, None), (1528, 1108, SMALL, None),
         (280, 1020, BIG, None), (450, 1085, MID, None))  # fmt: skip
CAPS2 = ((225, 125, SMALL, None), (415, 272, MID, None), (610, 272, MID, None), (405, 410, MID, None),
         (462, 410, MID, None), (595, 410, MID, None), (767, 410, MID, None), (885, 410, MID, None),
         (165, 415, MID, None), (108, 385, SMALL, None), (113, 430, SMALL, None), (588, 548, MID, None),
         (885, 545, MID, None), (405, 680, MID, "cyan"), (405, 820, MID, "cyan"), (585, 943, SMALL, None),
         (1300, 573, MID, None), (1445, 570, MID, None), (1448, 887, MID, None))  # fmt: skip


def cap(k, u, v, r, tag):
    h = {BIG: 13, MID: 9, SMALL: 7}[r]
    out = [k.can(u, v, r, 0, h, "steel", 14), k.can(u, v, r * 1.02, 0, h * 0.12, "black", 10)]
    if tag:
        y, z = yz(u, v)
        half = [
            (y + r * 0.97 * math.cos(t), z + r * 0.97 * math.sin(t))
            for t in [math.radians(-50 + 20 * i) for i in range(9)]
        ]
        out.append(k.ink(geo.loft("tag", [geo.yz(half, CX - h - 0.08)], None, True, False), tag))
    return out


def coil(k, u, v, flat):
    """Ring choke standing on edge: copper turns over a yellow core."""
    y, z = yz(u, v)
    ellipse = [(8.2 * math.cos(a), 8.2 * math.sin(a)) for a in [*turn(20), 0.0]]

    def at(c, s, d):
        return (CX - 11.5 + s, y + c, z + d) if flat else (CX - 11.5 + s, y + d, z + c)

    out = [k.wire([at(c, s, 0) for c, s in ellipse], 2.7, "coil", 6, 1)]
    for i in range(15):
        a = 2 * math.pi * i / 15
        turn_ = [
            at((8.2 + 3.5 * math.cos(b)) * math.cos(a), (8.2 + 3.5 * math.cos(b)) * math.sin(a), 3.4 * math.sin(b))
            for b in [*turn(7), 0.0]
        ]
        out.append(k.wire(turn_, 0.72, "copper", 3, 1))
    return out


def mainboard(k):
    out = [k.box(CX + 0.05, CX + 1.65, 209.6 - 244, 209.6, 10, 315, "edge")]
    out.append(k.pic("board", CX, 209.6 - 122, 162.5, 244, 305))
    for x, y, r, tag in CAPS1:
        out += cap(k, *uv1(x, y), r, tag)
    for x, y, r, tag in CAPS2:
        out += cap(k, *uv2(x, y), r, tag)
    out += coil(k, *uv1(718, 547), True)
    for x, y in ((753, 660), (760, 793), (765, 922), (520, 590)):
        out += coil(k, *uv1(x, y), False)
    # memory sockets with their latches: two black, two blue
    for y, c in ((190, "black"), (255, "black"), (322, "blue"), (388, "blue")):
        u, v = uv1(1140, y)
        for s in (-1, 1):  # the slot itself stays open for the module
            out.append(k.chip(u, v + s * 2.1, 139, 2.6, 8, c))
            out.append(k.chip(u + s * 71.5, v, 6.5, 6.4, 13, "white", 0, 0.6))
        out.append(k.chip(u, v, 139, 2, 3, c))
    # Socket 939 in its black retention frame, both scaled from close-ups
    u, v = 209.6 - 36.5, 315 - 208.6
    y, z = yz(u, v)
    out.append(k.chip(u, v - 5.4, 49, 56, 4.4, "ivory", 0, 0.5))
    out.append(k.pic("sock", CX - 4.45, y, z + 5.4, 48.6, 55.5))
    lever = [
        (CX - 4.5, y - 25.6, z + 32),
        (CX - 5.5, y - 25.8, z + 29),
        (CX - 5.5, y - 25.8, z - 26),
        (CX - 7, y - 25.8, z - 30),
    ]
    out.append(k.wire(lever, 1.0, "steel", 6, 2))
    for s in (-1, 1):
        out.append(k.chip(u + s * 39.5, v, 13, 76, 10, "black", 0, 0.8))
        out.append(k.pic("lotes", CX - 10.06, y - s * 39.5, z, 62, 11, (0, 0, s), (0, s, 0)))
        out.append(k.chip(u, v + s * 36.6, 70, 3.6, 9, "black", 0, 0.6))
        for dv in (-24, 0, 24):
            out.append(k.chip(u + s * 49, v + dv, 7, 12, 7, "black", 0, 0.6))
        out += k.screw(CX - 7, y - s * 50, z, 3.4)
    # expansion slots
    for y in (207, 341, 478, 613):
        u, v = uv2(623.5, y)
        out += [k.chip(u, v, 84.8, 7.4, 11, "ivory", 0, 0.3), k.on_board("pci", u, v, 84, 7, 11)]
    u, v = 40 + 44.5, 162.4
    for s in (-1, 1):
        out.append(k.chip(u, v + s * 2.4, 89, 2.7, 11, "black", 0, 0.2))
    out.append(k.chip(u, v, 89, 2.2, 3.4, "black"))
    out.append(k.chip(u + 47, v, 5, 6, 9, "black", 0, 0.5))
    for y in (752, 889):
        u, v = uv2(462, y)
        for s in (-1, 1):
            out.append(k.chip(u, v + s * 2.4, 25, 2.7, 11, "black", 0, 0.2))
        out.append(k.chip(u, v, 25, 2.2, 7, "black"))
    # power inlets, disk and floppy headers
    u, v = uv1(517, 100)
    out += [k.chip(u, v, 51, 9.6, 12, "ivory", 0, 0.5), k.on_board("atx", u, v, 50, 8.4, 12)]
    u, v = uv1(515, 445)
    out += [k.chip(u, v, 18, 9.6, 12, "ivory", 0, 0.5), k.on_board("eps", u, v, 17, 8.4, 12)]

    def header(x, y, w, h, colour, name, upright):
        u, v = uv2(x, y)
        a, b = (h, w) if upright else (w, h)
        out.append(k.chip(u, v, a, b, 9, colour, 0, 0.3))
        yy, zz = yz(u, v)
        r, up = ((0, 0, -1), (0, -1, 0)) if upright else ((0, -1, 0), (0, 0, 1))
        out.append(k.pic(name, CX - 9.08, yy, zz, w - 4, h - 3.6, r, up))

    header(1597, 310, 58, 9, "white", "ide", True)
    header(1672, 310, 58, 9, "blue", "ide", True)
    header(1675, 728, 40, 9, "black", "fdd", True)
    header(1470, 963, 50, 9, "black", "fdd", False)
    header(1255, 640, 20, 8, "ivory", "eps", False)
    header(1222, 578, 12, 6, "yellow", "eps", False)
    header(870, 940, 11, 9, "red", "eps", False)
    header(960, 940, 11, 9, "white", "eps", False)
    header(1060, 940, 18, 8, "black", "fdd", False)
    for y in (535, 622, 820, 935, 1045):
        u, v = uv1(1660, y)
        out += [k.chip(u, v, 10, 5.6, 6, "white", 0, 0.3), k.on_board("fanhdr", u, v, 9, 2.6, 6)]
    for y, c in ((447, "sata"), (505, "sgreen")):
        u, v = uv2(1490, y)
        out.append(k.chip(u, v, 7, 13, 9, c, 0, 0.6))
    # chips that keep their names
    for name, x, y, w, h, t in (("ati", 222, 622, 23, 23, 1.8), ("via", 663, 778, 14, 20, 1.6), ("smsc", 1325, 818, 20, 14, 1.8),
                                ("ram", 192, 812, 22, 10, 1.4), ("seg", 940, 755, 13, 13, 7)):  # fmt: skip
        u, v = uv2(x, y)
        out += [
            k.chip(u, v, w, h, t, "black" if name != "seg" else "grey"),
            k.on_board(name, u, v, w - 0.2, h - 0.2, t),
        ]
    u, v = uv2(1548, 887)
    out += [k.can(u, v, 5.6, 0, 6, "black", 18), k.can(u, v, 1.2, 6, 6.1, "white", 8)]
    u, v = uv2(1137, 743)
    out.append(k.chip(u, v, 18, 18, 3, "tan", 0, 0.5))
    u, v = uv2(1483, 767)
    out.append(k.can(u, v, 11.4, 0, 3, "black", 24))
    out.append(k.chip(u, v - 11, 4, 3, 7, "steel"))
    u, v = uv2(1310, 318)
    y, z = yz(u, v)
    die = k.box(CX - 2, CX, y - 19, y + 19, z - 19, z + 19, "char")
    out.append(geo.move(die, rot=(45, 0, 0), about=(0, y, z)))
    for u, v in HOLES:
        out += k.screw(CX - 0.1, *yz(u, v), 3.6)
    out += port_bodies(k)
    return out


def port_bodies(k):
    """What stands on the board behind the sockets of the rear panel."""
    y0, y1 = 206, B - 9.6
    z = [rx(0, 60 + 1385 / 3)[1], rx(0, 560 + 63 / 3)[1], rx(0, 560 + 205 / 3)[1], rx(0, 560 + 365 / 3)[1]]
    x = rx(70 + 196 / 3, 0)[0]
    out = [k.box(x - 6, CX, y0, y1, z[0] - 16, z[0] + 16, "blue", 0.4)]
    out.append(k.box(50, CX, y0, y1, z[1] - 7.5, z[1] + 7.5, "black", 0.4))
    out.append(k.box(50, CX, y0 - 6, y1, z[2] - 8.2, z[2] + 8.2, "steel", 0.4))
    out.append(k.box(66, CX, y0 - 6, y1, z[3] - 8.2, z[3] + 8.2, "steel", 0.4))
    return out


def chipset_sink(k):
    y, z = yz(*uv2(1310, 318))
    out = [k.box(CX - 5, CX - 2.1, y - 20, y + 20, z - 20, z + 20, "char", 0.4)]
    for i in range(12):
        q = y - 19.4 + i * 3.45
        for j in range(4):
            a = z - 20 + j * 10.2
            out.append(k.box(CX - 17, CX - 5, q, q + 1.3, a, a + 9.2, "char"))
    return [geo.move(ob, rot=(45, 0, 0), about=(0, y, z)) for ob in out]


def bios(k):
    y, z = yz(*uv2(1137, 743))
    return [k.box(CX - 5, CX - 2.6, y - 7, y + 7, z - 7, z + 7, "char", 0.4), k.pic("bios", CX - 5.1, y, z, 10.5, 10.5)]


def battery(k):
    u, v = uv2(1483, 767)
    y, z = yz(u, v)
    return [k.can(u, v, 10, 2.2, 5.4, "steel", 28), k.disc("battery", CX - 5.5, y, z, 9.4)]


# --- wiring ---------------------------------------------------------------------------


def bundle(k, colours, path, r=0.95, gap=2.1, per=4, n=5):
    """Wires side by side along one path, packed round like a laced loom."""
    out, rows = [], math.ceil(math.sqrt(len(colours)))
    for i, c in enumerate(colours):
        a, b = (i % rows - (rows - 1) / 2) * gap, (i // rows - (rows - 1) / 2) * gap
        turn_ = 0.35 * i
        out.append(
            k.wire(
                [
                    (x + a, y + b * 0.8 + 0.5 * math.sin(turn_ + j), z + b * 0.6 - a * 0.4)
                    for j, (x, y, z) in enumerate(path)
                ],
                r,
                c,
                n,
                per,
            )
        )
    return out


def tie(k, x, y, z, r, axis="y", colour="clip"):
    pts = []
    for t in [*turn(12), 0.0]:
        c, d = r * math.cos(t), r * math.sin(t)
        pts.append((x + c, y, z + d) if axis == "y" else (x + c, y + d, z))
    return k.wire(pts, 1.1, colour, 5, 1)


def cable_power(k):
    """Loom of the supply, routed as in the two straight-on photos."""
    out = []
    ya, za = yz(*uv1(517, 100))
    cols = ("orange", "orange", "red", "orange", "black", "red", "orange", "red", "teal", "black", "yellow", "orange")
    for i, c in enumerate(cols):
        t = (i - 5.5) / 5.5
        y = ya + 22.5 - i * 4.1
        for r in (0, 1):
            col = c if r == 0 else cols[(i * 5 + 3) % 12]
            z, q, w = za + 2.1 - 4.2 * r, 5.4 * t, 4 * r - 2
            out.append(k.wire([(-6 + q, 84, 348 + w), (-8 + q, 66, 343 + w), (6 + w, 62 + q, 330 - q), (24 + w, 78 + q * 0.8, 318 - 0.6 * q),
                               (42 + w, 102 + q, 306 - 0.7 * q), (57, (y + 116) / 2, z + 1), (66, y, z), (77, y, z)], 0.95, col, 5, 4))  # fmt: skip
    out.append(k.box(64, 75.8, ya - 25.4, ya + 25.4, za - 4.6, za + 4.6, "ivory", 0.8))
    out += [tie(k, 7, 64, 330, 10.4, "z"), tie(k, 42, 103, 306, 9.4)]
    yb, zb = yz(*uv1(515, 445))
    for i in range(8):
        a, r = i % 4, i // 4
        y, z = yb + 6.3 - a * 4.2, zb + 2.1 - 4.2 * r
        out.append(k.wire([(4 + i, 84, 342), (0 + i, 64, 330), (24, 78 + i, 306), (46, 112 + a, 286 + 2 * r), (62, y, z + 7),
                           (77, y, z)], 0.95, "yellow" if r == 0 else "black", 5, 4))  # fmt: skip
    out.append(k.box(64, 75.8, yb - 8.8, yb + 8.8, zb - 4.6, zb + 4.6, "ivory", 0.8))
    for i, c in enumerate(DISK_WIRES):  # to the DVD drive
        o = i * 2.2
        out.append(k.wire([(-16, 84, 362 - o), (-20, 66, 354 - o), (-22, 68, 370 - o), (-18, 56 - o, 384 - o), (-14, 24, 384.5 - o), (-10 + i * 4.8, -8, 380.5),
                           (-10 + i * 4.8, -22, 380.5)], 0.95, c, 5, 4))  # fmt: skip
    out.append(k.box(-14, 8, -23.4, -12, 376.4, 384.6, "white", 0.8))
    path = [
        (-22, 84, 344),
        (-20, 62, 350),
        (-4, 46, 352),
        (12, 30, 350),
        (38, 4, 352),
    ]  # the loom's common run
    out += bundle(k, ("black", "yellow", "black", "red", "black", "orange", "black", "yellow", "black"), path, 0.95)
    out += [tie(k, -20, 63, 350, 8.4, "y", "black"), tie(k, 10, 30, 352, 7.4, "y", "clip")]
    return out


DISK_WIRES = ("yellow", "black", "black", "red")
DISK_PLUG = (70, -86, 177.6)


def disk_plug(k):
    """Plug of the disk backplane and the spare plug that hangs from it unused. The wires up to the loom are drawn live."""
    out = [k.box(64, 75.9, -97, -75, 177.6, 186.4, "ivory", 0.8)]
    for i, c in enumerate(DISK_WIRES):
        y = -79.6 - i * 4.3
        out.append(k.wire([(72.5, y, 178), (74, y + 1, 160), (77, -76 - i, 120), (72, -67 - i, 90), (62 + 1.3 * i, -70, 82 + 1.1 * i)], 0.95, c, 4, 3))  # fmt: skip
    plug = k.box(58, 70, -84, -68, 70, 80, "black", 0.8)
    out.append(geo.move(plug, rot=(-40, 0, 0), about=(64, -70, 80)))
    return out


def disk_leads():
    """Live wires from the end of the loom, down behind the other cables between the board and the drive cage, to the disk plug."""
    tint = {"yellow": "#d8b23a", "black": "#1c1c1e", "red": "#b3202a"}
    return {
        "wires": [tint[c] for c in DISK_WIRES], "r": 0.95, "reach": [100, 97],
        "a": op.end("cable_power", (36, 6, 352), (0.62, -0.78, -0.06), (1.6, 1.3, 0)),
        "b": op.end("cable_power_2", DISK_PLUG, (0.33, 0.71, -0.62), (0, -4.3, 0)),
    }  # fmt: skip


def cable_sata(k):
    out = []
    for i, (ys, y) in enumerate(((447, -118.8), (505, -139))):
        y0, z0 = yz(*uv2(1490, ys))
        x = 66 - 4 * i
        out.append(k.box(64, 74, y0 - 4, y0 + 4, z0 - 6, z0 + 6, "red", 0.8))
        out.append(k.box(68, 75.9, y - 7, y + 7, 178.5, 186, "red", 0.8))
        pts = [(66, y0, z0), (58 - 3 * i, y0 - 6, z0), (x - 10, -40, z0 - 1), (x - 8, -84 - 10 * i, z0), (x - 4, -112 - 14 * i, z0 + 12),
               (x + 2, y, 136), (x + 2, y, 164), (69, y, 182)]  # fmt: skip
        out.append(k.strap(pts, 8, 2.2, (0, 0, 1), "red", 5, (1, 0, 0)))
    return out


def cable_ide(k):
    """The ribbon folded lengthwise between the DVD drive and the primary header, with its green tab. It lies outside all other leads."""
    y0, z0 = yz(*uv2(1672, 310))
    out = [k.strap([(40, -22, 380), (34, -8, 374), (14, 6, 366), (6, 12, 353), (10, 0, 342), (28, -26, 340), (56, -41, 332), (61, -43.5, 308),
                    (61, -43.5, 220), (61, -43.5, 160), (64, -42, z0 + 15), (74, y0, z0)], 18, 3.0, (0.25, 1, 0), "ribbon", 5)]  # fmt: skip
    out.append(k.box(20, 60, -23, -14, 376, 385.5, "black", 0.5))
    out.append(k.box(71, 78.9, y0 - 4.4, y0 + 4.4, z0 - 28, z0 + 28, "black", 0.5))
    tab = [
        (69.5, y0 + 3, z0 + 25),
        (60, y0 + 1, z0 + 22),
        (55, y0 - 2, z0 + 2),
        (62, y0 + 1, z0 - 20),
        (69.5, y0 + 3, z0 - 25),
    ]
    out.append(k.strap(tab, 30, 0.9, (0, 1, 0), "tab", 4))
    for z, dy in ((322, 0), (190, 0)):  # hinged black cable clips on the wall
        out.append(k.box(60, 61.6, -62, -34, z - 7, z + 7, "char", 0.6))  # open towards the wall, so it lifts off the leads
        for q in (-62, -36.4):
            out.append(k.box(61, 90, q, q + 1.2, z - 7, z + 7, "char"))
        for q in (-56, -48, -40):
            out.append(k.box(59.6, 60.1, q - 2.4, q + 2.4, z - 5.6, z + 5.6, "black", 0.0))
    return out


def cable_front(k):
    """Leads of the front I/O board: two blue FireWire cables, black USB, thin switch wires; and by themselves grey audio with its thin wires."""
    y0, y1 = yz(*uv2(1000, 0))[0], F + 92
    out, small = [], []
    for i in (0, 1):
        o = 8 * i
        out.append(k.wire([(26 + o, y1 - 2, 349), (24 + o, y1 + 24, 354), (36, -70, 354 - o), (64, -44, 340 - o), (75, -41 - 0.9 * o, 300),
                           (79, -41 - 0.9 * o, 160), (79, -42 - 0.9 * o, 70), (77, -44 - 0.6 * o, 34 - 0.4 * o), (74, -24, 15 - 0.2 * o), (72 - o, 40, 15),
                           (72 - o, 74, 17), (76 - o, y0 + 18 - 1.6 * o, 23)], 3.4, "sky", 8, 4))  # fmt: skip
        out.append(k.box(68, 78.9, y0 + 12 - 11 * i, y0 + 22 - 11 * i, 19, 27, ("red", "white")[i], 0.5))
    yu, zu = yz(*uv2(1222, 578))
    for o in (0, 4.6):
        out.append(k.wire([(-6, y1 - 2, 349), (0, -118, 346), (30, -80, 344), (62, -52, 333), (67, -47, 308), (67, -46, 240), (71, -47, 160), (71.5, -49, 118), (67, -44, 78),
                           (62 - o * 0.4, -12, 60 - o), (62, yu - 16, zu - 6 - o), (75, yu - 2 + o * 0.7, zu)], 2.1, "black", 7, 4))  # fmt: skip
    ya, za = yz(*uv1(400, 455))
    small.append(k.wire([(-40, y1 - 2, 349), (-34, -112, 342), (-16, -60, 322), (-12, 10, 316), (-9, 56, 312), (8, 86, 304), (20, 118, 299), (46, 156, 292),
                       (62, 164, 276), (76, ya, za)], 1.9, "grey", 6, 4))  # fmt: skip
    yh, zh = yz(*uv1(1660, 535))
    for i, c in enumerate(("yellow", "red", "blue", "black")):
        o = 1.3 * i
        small.append(k.wire([(68, -29, 300), (72, -28 - o, 290), (76, -25 - o, 270), (74, -30 - o, 250), (75, yh - 3.6 + 2.4 * i, zh + 5), (81, yh - 3.6 + 2.4 * i, zh)],
                          0.6, c, 4, 4))  # fmt: skip
    for i, c in enumerate(("yellow", "white", "blue", "teal", "black")):  # twisted wires above the memory
        w = [
            (
                60 + 0.8 * j + 1.5 * math.sin(1.4 * j + i * 1.26),
                60 - 11.5 * j,
                308 + 1.8 * math.cos(1.4 * j + i * 1.26) - 1.4 * j,
            )
            for j in range(2, 10)
        ]
        small.append(k.wire([(58, 46, 309), *w[:-1], (68, -31, 297)], 0.6, c, 4, 3))
    ye = yz(*uv2(1060, 940))[0]
    for i, c in enumerate(
        ("white", "red", "yellow", "teal", "blue", "orange")
    ):  # switch and light wires with the blue pair
        o = 1.1 * i
        out.append(k.wire([(80 - o, -50, 150), (80 - o, -52, 70), (76 - o, -44, 30), (68 - o, -20, 23), (64 - o * 0.6, 40, 21), (66, ye - 6 + o, 17 + 0.4 * o),
                           (72, ye - 6 + 2.4 * i, 24)], 0.6, c, 4, 4))  # fmt: skip
    out.append(k.box(70, 78.9, ye - 9, ye + 9, 20, 27, "black", 0.5))
    for y in (54, -17):  # bands of the two saddles on the floor: they open and come off with the leads
        z = FOOT + 1.2
        band = [(56, y, z + 5), (55, y, z + 12), (62, y, z + 17), (76, y, z + 17), (82, y, z + 12), (82, y, z + 5)]
        out.append(k.strap(band, 6, 1.0, (0, 1, 0), "clip", 3))
    # the plugs at the I/O board's back edge
    out.append(k.box(18, 44, y1 - 8, y1 + 6, 345, 353, "black", 0.6))
    out.append(k.box(68, 78.9, yu - 6, yu + 6, zu - 3, zu + 3, "gold2", 0.5))
    small.append(k.box(68, 78.9, ya - 6, ya + 6, za - 3, za + 3, "black", 0.5))
    return out, small


# --- the kit ---------------------------------------------------------------------------


def shift(step, *v):
    return (op.move, step, v)


def hinge(step, at, axis, deg):
    return (op.hinge, step, at, axis, deg)


def during(a, b, motion):
    """The motion runs between the shares a and b of its step."""
    return (*motion, {"span": (a, b)})


def route(step, a, b, *stops):
    """One move after another through these places (mm from where the part rests), each with time by its length."""
    legs = [[q - p for p, q in zip(u, v, strict=True)] for u, v in zip(((0, 0, 0), *stops), stops)]
    share = [math.hypot(*leg) ** 0.6 for leg in legs]
    ends = [a + (b - a) * sum(share[:i]) / sum(share) for i in range(len(legs) + 1)]
    return [during(p, q, shift(step, *leg)) for p, q, leg in zip(ends, ends[1:], legs)]


def spread(moves):
    """Motions of one step follow each other in equal shares of it, unless during() sets the time."""
    out = []
    for i, (fn, step, *rest) in enumerate(moves):
        if isinstance(rest[-1], dict):
            out.append(fn(step, *rest[:-1], **rest[-1]))
            continue
        same = [j for j, q in enumerate(moves) if q[1] == step]
        n = same.index(i)
        out.append(fn(step, *rest, span=(n / len(same), (n + 1) / len(same))))
    return out


STEPS = (
    "Open the side panel",
    "Remove the front bezel",
    "Unplug the cables",
    "Drives and front I/O",
    "Power supply",
    "Graphics card and fan",
    "Heatsink and memory",
    "Drive cage",
    "Motherboard",
    "Chips",
)


def ultra20_open_art(a):
    return ultra_in_art.artwork(a, uv1, uv2)


def ultra20_open(a, arts):
    m = materials(a)
    k = Kit(m, arts)
    by = ultra.Parts()
    ultra.front(m, arts, by)
    ultra.rear(m, arts, by)
    ultra.feet(m, by["case"])
    for ob in by.pop("fake"):
        geo.bpy.data.objects.remove(ob)
    lid = -XO
    x0, x1, z0, z1 = ultra.MESH  # fine dark screen behind the bezel's mesh, ESTIMATED from its dark look
    pts = [(x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x1 + 1, z1 + 1), (x0 - 1, z1 + 1)]
    by["bezel"] += [mesh_sheet("screen", pts, F + y, m["meshd"], 1.9, at=(y, y / 2)) for y in (9, 11.5)]
    parts = []
    inky = Kit({c: v for c, v in m.items() if c != "black"}, arts)  # black from the atlas: one draw call less

    def add(pid, objs, name, moves=(), note="", parent=None, ao=(512, 512), mates=()):
        parts.append(op.Part(pid, name, objs, spread(moves), parent, ao, mates, note=note))

    add(
        "base",
        [*by["case"], *case(k)],
        "Chassis",
        note="Zinc-coated steel. The motherboard is fixed to the right-hand wall.",
        ao=(1024, 1024),
    )
    add("panel_side", [*units.side_panel(k), *by["thumbs"]], "Side panel",
        [shift(1, 0, 18, 0), hinge(1, (lid, 0, 19.3), (0, 1, 0), -90), shift(1, -70, -18, -16)],
        "Two green thumbscrews at the back; then the panel slides back and tilts away.")  # fmt: skip
    add(
        "panel_bezel",
        by["bezel"],
        "Front bezel",
        [shift(2, 0, -310, 0)],
        "Unclips from four tabs once the side panel is off.",
    )
    add(
        "cable_sata",
        cable_sata(inky),
        "SATA cables",
        route(3, 0, 0.14, (-10, 0, 0), (-24, 0, -9), (-190, 0, -9), (-190, -70, 390)),
        "From the motherboard to the SATA backplane.",
        ao=None,
    )
    add(
        "cable_ide",
        cable_ide(inky),
        "IDE ribbon cable",
        # off the header, below the lead of the DVD drive, back past the edge of the drive cage
        route(3, 0.33, 0.6, (-9, 0, 0), (-10, 2, -10), (-18, 5, -16), (-33, 8, -18), (-50, 15, -18), (-205, 15, -18), (-250, -25, 330)),
        "Connects the DVD drive to the motherboard.",
        ao=None,
    )
    front, small = cable_front(inky)
    add(
        "cable_audio",
        small,
        "Audio and switch cables",
        # outermost: over the edge of the heatsink, then forwards past the loom of the supply
        route(3, 0.12, 0.38, (-3, 0, 0), (-9, 3, 9), (-21, 3, 9), (-27, 15, 9), (-36, 21, 9), (-42, 15, 12), (-63, -12, 12), (-87, -12, 12), (-135, -6, 12), (-200, -3, 12), (-330, -260, 250)),
        "Thin leads of the front panel.",
        ao=None,
    )
    add(
        "cable_front",
        front,
        "Front panel cables",
        # back past the edge of the drive cage, out, and up over the lip of the open side
        route(3, 0.55, 0.85, (-5, 0, 0), (-7, 6, 3), (-22, 6, 3), (-34, 12, 3), (-62, 20, 3), (-90, 23, 3), (-125, 23, 3), (-150, 20, 22), (-205, 18, 24), (-200, -260, 154)),
        "USB, FireWire and the power button to the motherboard.",
        ao=None,
    )
    for n in (1, 2):
        add(f"hdd_{n}", units.hdd(inky, n), f"Hard disk {n}", [shift(4, -310 - 40 * (n - 1), 0, 0),
             during(0, 0.1, shift(9, 0, -12, 0)), during(0.9, 1, shift(9, 0, 12, 0))],
            "250 GB SATA disk in Sun's bracket. It pulls out of the side.")  # fmt: skip
    add(
        "cdrom",
        [*by["drive"], *dvd(k)],
        "DVD drive",
        [shift(4, 0, -235, 0)],
        "Slides out through the front once the green latch is lifted.",
    )
    add("io_board", [*by["io"], *io_board(k)], "Front I/O board", [during(0, 0.1, shift(4, 0, 0, 2.5)), during(0.1, 1, shift(4, 0, -195, 0))],
        "USB, FireWire, audio and the power button.")  # fmt: skip
    add("psu", [*by["psu"], *psu(k)], "Power supply",
        # forward and down under the lip of the open side, out, then clear of the case
        route(5, 0, 1, (0, -4, 0), (-18, -21, 0), (-36, -30, -9), (-42, -30, -15), (-66, -30, -15), (-86, -48, -16), (-145, -51, -20), (-235, -51, -24), (-230, 136, 206)),
        "AcBel 400 W, Sun part number 300-1794.")  # fmt: skip
    add(
        "cable_power",
        cable_power(inky),
        "Power cables",
        [during(0.86, 0.9, shift(3, -12, 0, 0))],
        "Leave the box together with the power supply.",
        parent="psu",
        ao=None,
    )
    add(
        "cable_power_2",
        disk_plug(inky),
        "Disk power plug",
        route(3, 0.86, 1, (-9, 0, -8), (-182, 0, -8), (-184, 112, 130)),
        "Feeds the disk backplane.",
        parent="psu",
        ao=None,
    )
    add("card_quadro", [*by["card"], *units.graphics(k)], "Graphics card", [shift(6, 0, -11, 0), shift(6, -60, -21, 0), shift(6, -380, 68, -40), hinge(6, (27, 110, 150), (0, 1, 0), 70)],
        "nVidia Quadro FX 1400, PCI Express x16.")  # fmt: skip
    add(
        "fan",
        units.fan(k),
        "System fan",
        [during(0, 0.3, shift(6, 0, -18, 0)), during(0.3, 0.85, shift(6, -220, 0, 0)), during(0.85, 1, shift(6, 0, 5, 0))],
        "92 mm Delta fan that blows out of the back.",
    )
    add("heatsink", units.heatsink(k), "CPU heatsink and fan", [shift(7, -350, 0, 0)],
        "Heat pipes, aluminium fins and an AVC fan.")  # fmt: skip
    for n in (1, 2):
        add(
            f"ram_{n}",
            dimm(k, n),
            f"Memory {n}",
            [shift(7, -270, 0, 16 * (n - 1))],
            "512 MB DDR400 ECC.",
        )
    add(
        "drive_cage",
        units.cage(k),
        "Drive cage",
        [
            during(0, 0.15, shift(8, 0, 18, 0)),
            during(0.15, 0.5, shift(8, -60, 0, 0)),
            during(0.5, 1, shift(8, -90, -18, 0)),
            # out of the motherboard's way in step 9, and back
            during(0, 0.1, shift(9, 0, -12, 0)),
            during(0.9, 1, shift(9, 0, 12, 0)),
        ],
        "Holds the two hard disks above the lower grille.",
    )
    add(
        "backplane",
        units.backplane(inky),
        "SATA backplane",
        [shift(8, -60, 0, 0), during(0, 0.1, shift(9, 0, -12, 0)), during(0.9, 1, shift(9, 0, 12, 0))],
        "The disks plug straight into its connectors.",
    )
    add("mainboard", [*by["ports"], *mainboard(k)], "Motherboard", [during(0.1, 0.14, shift(9, -4, 0, 0)), during(0.14, 0.22, shift(9, 0, 0, 14)), during(0.22, 0.4, shift(9, 0, -19, 0)),
         during(0.4, 0.9, shift(9, -196, 0, 0)), during(0.9, 1, shift(9, 0, 3, -14))],
        "Tyan Tomcat K8E (S2865) with the nVidia nForce4 Ultra chipset.", ao=(1024, 1024))  # fmt: skip
    add("ic_opteron", units.cpu(k), "AMD Opteron processor", [shift(10, -70, 0, 0)],
        "Socket 939, one 64-bit core.", "mainboard")  # fmt: skip
    add(
        "heatsink_chipset",
        chipset_sink(k),
        "Chipset heatsink",
        [shift(10, -40, 0, 0)],
        "Sits on the nForce4 Ultra, turned 45 degrees.",
        parent="mainboard",
    )
    add(
        "ic_bios",
        bios(k),
        "BIOS chip",
        [shift(10, -40, 0, 0)],
        "In a socket, so it can be replaced.",
        parent="mainboard",
    )
    add(
        "battery",
        battery(k),
        "CR2032 battery",
        [shift(10, -40, 0, 0)],
        "Keeps the clock and settings when the machine is off.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "at": (292, 40, 0),
            "replaces": ["system"], "cables": [disk_leads()]}  # fmt: skip


def materials(a):
    m = ultra.materials(a)
    m["black"] = m["door"] = m["dark"]  # each material of a part is a draw call
    m["meshd"] = pl.material("meshd", "#3a3a3c", 0.6, tex=f"{a}/u20_mesh.png", blend=True)
    m["ins"] = pl.material("ins", "#ffffff", 0.48, tex=f"{a}/u20_in.png")
    return m
