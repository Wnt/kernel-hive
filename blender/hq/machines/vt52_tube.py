"""Picture tube of the VT52 with its mounting plates, deflection yoke, neck socket and high voltage lead.

Machine frame of vt52_case.py; built upright along the axis of the face and laid over with it by `lean`.
"""

import math

import bits
import geo
from inside import smooth
from machines import vt52_layout as lay
from machines.vt52_case import APEX, CV, CX, LEAN, RADIUS, Y0, Z0, lean

W, H, R = 280.0, 214.0, 34.0
N = (6, 8)


def lp(w, h, r, y, face=False, square=False):
    return [
        geo.Vector((CX + x, geo.tube_y(x, z, 0, APEX, RADIUS) + y if face else y, CV + z))
        for x, z in geo.rrect_n(w, h, 0.02 if square else r, *N)
    ]


def axis(d, x=0.0, v=0.0):
    """Machine point d mm behind the front plane, x and v off the tube's axis."""
    a = math.radians(LEAN)
    z = CV + v
    return CX + x, Y0 + d * math.cos(a) + z * math.sin(a), Z0 + z * math.cos(a) - d * math.sin(a)


def rim(m):
    """Glass outside the closed model's 272 x 200 mm, on the same curve."""
    rings = [(lp(272, 200, 0, 0, True, True), lp(W, H, R, 0, True), m["rimglass"])]
    out = []
    for a, b, mat in rings:
        ob = geo.loft("rim", [b, a], mat, False, False)
        for f in ob.data.polygons:
            if f.normal.y > 0:
                f.flip()
        out.append(ob)
    out.append(
        geo.loft(
            "rim",
            [lp(W, H, R, 0, True), lp(W + 1.5, H + 1.5, R, 4, True), lp(W + 1.5, H + 1.5, R, 98)],
            m["rimglass"],
            False,
            False,
        )
    )
    return out


def crt(m, uv, rects):
    out = rim(m)
    out.append(
        geo.loft(
            "tape",
            [lp(W + 1.6, H + 1.6, R, 97), lp(W + 2.6, H + 2.6, R, 97), lp(W + 2.6, H + 2.6, R, 108), lp(W, H, R, 108)],
            m["tape"],
            False,
            False,
        )
    )
    out.append(
        geo.loft(
            "band",
            [
                lp(W + 1.6, H + 1.6, R, 107.5),
                lp(W + 3.4, H + 3.4, R, 107.5),
                lp(W + 3.4, H + 3.4, R, 119),
                lp(W - 2, H - 2, R, 119),
            ],
            m["zinc"],
            False,
            False,
        )
    )
    bulb = [
        lp(W - 1, H - 1, R, 118),
        lp(272, 208, 40, 130),
        lp(254, 196, 52, 146),
        lp(222, 176, 64, 163),
        lp(180, 150, 66, 178),
        lp(136, 124, 58, 191),
    ]
    out.append(geo.loft("bulb", bulb, m["coat"], False, False))
    cone = [bulb[-1], lp(104, 100, 48, 200), lp(80, 80, 39.9, 209), lp(64, 64, 31.9, 218)]
    out.append(geo.loft("cone", cone, m["cone"], False, True))
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CV).tube([(14.3, 216), (14.3, 318), (12, 322)], "clear", "y", 20)
    k.tube([(8, 296), (8, 316)], "silver", "y", 12)
    for i in range(7):
        a = 2 * math.pi * i / 8 + 0.4
        k.at(CX + 7 * math.cos(a), 0, CV + 7 * math.sin(a)).tube([(0.8, 321), (0.8, 328)], "tin", "y", 6)
    for sx in (-1, 1):  # corner ears of the steel band with their screws
        for sv in (-1, 1):
            x, v = CX + sx * 136.0, CV + sv * 103.0
            k.at(x, 0, v).box(17, 1.8, 17, "zincs", y=107, z=-8.5, floor=True)
            k.tube([(4.4, 102.6), (4.8, 104), (4.8, 106)], "silver", "y", 12)
    k.at(CX + 84, 178, CV - 25, 40, 90).tube(
        [(15, 0), (14, 1.8), (9, 3.6), (8, 7), (4, 9)], "black", "z", 20
    )  # anode cup, on the flank
    ob = [lean(o) for o in [*out, k.make("bits_crt", m["bits"], 50)]]
    return [*ob, *mounts(m, uv, rects), *labels(m, rects)]


def labels(m, rects):
    """Red and white notice and the maker's label, pasted on the underside of the bulb."""
    k = bits.Kit({}, rects)

    def strip(name, d0, d1, x0, x1, lift):
        def z(d):
            pts = ((118, H / 2 - 0.5), (130, 104), (146, 98), (163, 88), (178, 75))
            for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
                if d <= b:
                    return CV - (p + (q - p) * (d - a) / (b - a)) - lift
            return CV - 75

        mid = (d0 + d1) / 2
        u0, v0, u1, v1 = rects[name][0]
        for a, b, s, t in ((d0, mid, 0.5, 1), (mid, d1, 0, 0.5)):
            q = (u0, v0 + (v1 - v0) * s, u1, v0 + (v1 - v0) * t)
            k.quad([(CX + x0, a, z(a)), (CX + x1, a, z(a)), (CX + x1, b, z(b)), (CX + x0, b, z(b))][::-1], q)

    strip("warning", 121, 140, -86, 14, 0.8)
    strip("tubelabel", 147, 163, -80, -10, 0.8)
    ob = k.make("bits_tubelabels", m["bits"])
    for f in ob.data.polygons:
        if f.normal.z > 0:
            f.flip()
    return [lean(ob)]


PLATE_Z = 100.0


def mounts(m, uv, rects):
    """Two zinc-coated plates that carry the tube from below, a strap between them and rods up to the ears."""
    z = m["zinc"]
    right = [(2, 192), (2, 384), (18, 397), (30, 384), (41, 330), (41, 296), (50, 276), (50, 218), (34, 200), (16, 192)]
    left = [(-229, 185), (-191, 185), (-191, 357), (-229, 357)]
    out = [geo.prism("mount", pts, "z", PLATE_Z - 1.8, PLATE_Z, z) for pts in (right, left)]
    out.append(geo.box("mount", (197, 11, 1.4), (-95, 271, PLATE_Z), z, 0))
    k = bits.Kit(uv, rects)
    for x, y in ((12, 200), (12, 216), (31, 296), (22, 375), (-222, 192), (-222, 206), (-200, 345), (-214, 345)):
        k.at(x, y, PLATE_Z - 1.9, 0, 180).tube([(3.0, 0), (3.0, 0.05)], "black", "z", 12)
    for x, y in ((28, 306), (22, 262), (-210, 292)):
        k.at(x, y, PLATE_Z - 1.8, 0, 180).tube([(5, 0), (5, 3.4), (2.8, 3.6), (2.8, 7)], "silver", "z", 8)
    for sx, x in ((1, 46), (-1, -222)):  # rods from the plates to the upper ears
        ear = axis(109, sx * 140, 103)
        low = axis(109, sx * 143, -100)
        k.at().wire([(x, 262, PLATE_Z), (x + sx * 4, 232, PLATE_Z + 1), low, ear], 2.4, "zincs", 6)
    k.wire(
        smooth([(-205, 186, 98), (-204, 164, 97), (-209, 158, 97), (-214, 164, 97), (-213, 186, 98)], 4),
        1.5,
        "silver",
        6,
    )
    k.wire(
        smooth([(18, 390, 97), (36, 400, 93), (28, 372, 90), (-6, 352, 100), axis(207, 12, -45)], 5), 1.3, "wgreen", 6
    )  # earth lead
    k.at(18, 388, 96.4).box(7, 12, 2.4, "wred", floor=True)
    return [*out, k.make("bits_mounts", m["bits"])]


YOKE_PLUG, YOKE_MATE = (-9.0, 497.0, 139.0), (-9.0, 514.2, 139.0)
SUPPLY_PLUG, SUPPLY_MATE = (1.0, 546.0, 122.0), (-17.2, 546.0, 122.0)


def yoke(m, uv, rects):
    """Deflection coils on their ferrite, between two white plastic rings, with the centring magnets behind."""
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CV)
    k.tube([(33, 214), (47, 214.2), (47, 218), (33, 218.2)], "white", "y", 28)
    k.tube([(43, 219), (44, 221), (42, 234), (36, 246), (33, 250)], "copperwire", "y", 28, "winding")
    k.tube([(20, 251), (37, 251.2), (37, 254.6), (20, 254.8)], "white", "y", 28)
    k.tube([(17, 255), (17, 262), (19.6, 262.2), (19.6, 270), (15, 270.2)], "white", "y", 20)
    for y, r in ((273, 21), (277, 21.6)):
        k.tube([(15, y), (r, y), (r, y + 1.8), (15, y + 1.8)], "black", "y", 22)
    k.at(CX + 21, 275, CV - 3).box(9, 6, 9, "white")
    for a in (35, 145, 215, 325):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.at(CX + 44 * c, 216, CV + 44 * s, 0, 0, -90).tube([(3.4, -3), (3.4, 5)], "silver", "z", 8)
    k.at(CX, 0, CV)
    lead = bits.Kit(uv, rects)
    x, y, z = YOKE_PLUG
    for i, c in enumerate(("bluewire", "wwire", "wred", "wblack")):  # leads end in a six-way plug
        o = (i - 1.5) * 2.4
        path = [axis(253, 24 + i, -20 + i), axis(262, 36 + i, -22 + i), (x + o - 6, y - 40, z + 4), (x + o, y - 8, z)]
        lead.at().wire(smooth(path, 5), 1.0, c, 5)
    lead.at(x, y, z).box(16, 17, 12, "nylonold", z=-6, taper=0.6, floor=True)
    return [lean(k.make("bits_yoke", m["bits"], 50)), lead.make("bits_yokelead", m["bits"])]


def mate(m, uv, rects, name, at, w):
    """The half of a plug that hangs on the monitor board: of the yoke's or of the transformer's."""
    k = bits.Kit(uv, rects)
    k.at(*at).box(w, 17, 12, "nylonold", z=-6, taper=0.6, floor=True)
    return [k.make("bits_mate_" + name, m["bits"])]


def neck_socket(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CV).tube([(6, 321.5), (17, 322), (17.6, 323), (17.6, 327), (16.4, 328)], "bakelite", "y", 22)
    k.tube([(6, 328), (6, 334), (4.6, 335)], "white", "y", 14)
    for i in range(7):
        a = 2 * math.pi * i / 8 + 0.4
        k.at(CX + 12 * math.cos(a), 0, CV + 12 * math.sin(a)).tube(
            [(1.8, 328), (1.8, 329.6), (0.8, 330)], "brass", "y", 6
        )
    return [lean(k.make("bits_neck", m["bits"]))]


def anode_plug(m, uv, rects):
    """Black insulator on the end of the high voltage lead; it goes through the monitor board into the white shell."""
    x, y = lay.HV
    k = bits.Kit(uv, rects)
    k.at(lay.HALF - x, lay.MON_Y - 36, lay.MON_TOP - y).tube(
        [(5.4, -24), (8.6, -22), (8.6, 0), (9.6, 0.3), (9.6, 4)], "black", "y", 16
    )
    return [k.make("bits_anodeplug", m["bits"])]


__all__ = ["anode_plug", "axis", "crt", "mate", "neck_socket", "yoke"]
