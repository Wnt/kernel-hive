"""Picture tube of the VT-340 with its yoke and neck socket. ESTIMATE behind the glass: the usual shape of a 12 inch tube of its day.
Built upright in the frame of the sloping panel (y = depth behind it, z = up the slope), then laid back by `lean`."""

import math

import bits
import geo
from inside import smooth
from machines.vt340_case import APEX, CQ, CX, MASK, RADIUS, lean

W, H, R = 266.0, 209.0, 18.0
EARS = 140.0, 108.0  # corner ears of the steel band, off the axis
EAR_D = 105.0


def lp(w, h, r, y, face=False):
    return [geo.Vector((CX + x, (geo.tube_y(x, z, 0, APEX, RADIUS) if face else 0) + y, CQ + z)) for x, z in geo.rrect_n(w, h, r, 6, 8)]


def crt(m, uv, rects):
    g = m["rimglass"]
    out = [geo.loft("rim", [lp(MASK[0] + 12, MASK[1] + 12, 0.02, 0.2, True), lp(W - 3, H - 3, R, 0.6, True), lp(W, H, R, 4, True), lp(W, H, R, 88)], g, False, False),
           geo.loft("band", [lp(W + 0.6, H + 0.6, R, 86), lp(W + 3.4, H + 3.4, R, 86), lp(W + 3.4, H + 3.4, R, 106), lp(W - 2, H - 2, R, 106)], m["zinc"], False, False)]  # fmt: skip
    bulb = [lp(W - 1, H - 1, R, 105), lp(256, 202, 38, 120), lp(238, 190, 50, 138), lp(206, 168, 60, 158), lp(166, 142, 62, 176), lp(128, 116, 54, 190)]
    out.append(geo.loft("bulb", bulb, m["coat"], False, False))
    out.append(geo.loft("cone", [bulb[-1], lp(100, 96, 46, 199), lp(78, 78, 38.9, 208), lp(62, 62, 30.9, 217)], m["cone"], False, True))
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CQ).tube([(14.3, 215), (14.3, 306), (12, 310)], "clear", "y", 20)
    k.tube([(8, 284), (8, 304)], "silver", "y", 12)
    for i in range(7):
        a = 2 * math.pi * i / 8 + 0.4
        k.at(CX + 7 * math.cos(a), 0, CQ + 7 * math.sin(a)).tube([(0.8, 309), (0.8, 316)], "tin", "y", 6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(CX + sx * (EARS[0] - 6), 0, CQ + sz * (EARS[1] - 6)).box(10, 1.8, 18, "zincs", y=EAR_D, z=-9, floor=True)
            k.tube([(4.4, EAR_D - 5), (4.8, EAR_D - 3.6), (4.8, EAR_D - 1)], "silver", "y", 12)
    k.at(CX + 80, 172, CQ + 30, 40, 90).tube([(15, 0), (14, 1.8), (9, 3.6), (8, 7), (4, 9)], "black", "z", 20)  # high voltage cup
    p = (CX + 88, 178, CQ + 30)
    k.at().wire(smooth([p, (p[0] + 14, 196, p[2] + 8), (p[0] - 4, 226, p[2] + 30), (p[0] - 50, 244, p[2] + 40)], 6), 2.1, "wred", 7)
    return [lean(o) for o in [*out, k.make("bits_crt", m["bits"], 50)]]


def yoke(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CQ)
    k.tube([(33, 213), (47, 213.2), (47, 217), (33, 217.2)], "nylonold", "y", 28)
    k.tube([(43, 218), (44, 220), (42, 233), (36, 245), (33, 249)], "coppers", "y", 28, "winding")
    k.tube([(20, 250), (37, 250.2), (37, 253.6), (20, 253.8)], "nylonold", "y", 28)
    k.tube([(17, 254), (17, 261), (19.6, 261.2), (19.6, 268), (15, 268.2)], "nylonold", "y", 20)
    for y, r in ((270, 21), (274, 21.6)):
        k.tube([(15, y), (r, y), (r, y + 1.8), (15, y + 1.8)], "zincs", "y", 22)
    for i, c in enumerate(("bluecap", "wwire", "wred", "wblack")):
        k.at().wire(smooth([(CX - 30 - i, 252, CQ - 18), (CX - 42 - i * 2.4, 262, CQ - 30), (CX - 52 - i * 2.4, 280, CQ - 34)], 5), 1.0, c, 5)
    k.at(CX - 56, 288, CQ - 34).box(16, 16, 9, "nylonold", z=-4.5, taper=0.5, floor=True)
    return [lean(k.make("bits_yoke", m["bits"], 50))]


def neck_socket(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CQ).tube([(6, 309.5), (17, 310), (17.6, 311), (17.6, 315), (16.4, 316)], "bakelite", "y", 22)
    k.tube([(6, 316), (6, 322), (4.6, 323)], "nylonold", "y", 14)
    for i, c in enumerate(("wbrown", "wred", "wyellow", "wgreen", "wblue")):
        a = 2 * math.pi * i / 6 + 0.4
        x, z = CX + 11 * math.cos(a), CQ + 11 * math.sin(a)
        k.at().wire(smooth([(x, 314, z), (x, 322, z), (CX - 14 + i * 2.4, 334, CQ - 22), (CX - 20 + i * 2.4, 336, CQ - 40)], 5), 0.9, c, 5)
    return [lean(k.make("bits_neck", m["bits"]))]
