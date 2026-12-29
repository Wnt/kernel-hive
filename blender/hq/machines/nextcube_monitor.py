"""NeXT MegaPixel 21-inch Color Display N4005, made by Hitachi. Local frame: middle x 0, the ends of the bowed
front y 0, desk z 0. A deep front moulding, a narrower box behind it, a flat foot on a round neck.

Outer size by NeXT's data sheet; the front, the seam and the rear by photographs through a fitted
camera. Sizes, sources and guesses: nextcube.sources.md."""

import math

import geo
import parts as small
import ports

from machines import next_bits as bits

W, H, TOP = 480.0, 394.0, 476.0
CB = TOP - H
MID = CB + H / 2
BOW = 16.0  # how far the middle of the front stands before its ends
SEAM, STEP, BACK = 17.0, 168.0, 501.0  # BACK + BOW = 517, the depth on the data sheet
OPEN = (423.0, 318.0, MID + 7.0)
RADIUS, APEX = 1020.0, 9.0 - BOW
RASTER = (379.3, 281.8)  # 1120 x 832 at 75 dots an inch
RW, RZ0, RZ1 = 276.0, 176.0, 373.0  # rear face
VID, VID_Z = -8.0, RZ0 + 33.0
IEC, IEC_Z = 105.0, RZ0 + 24.0
PLATE_X, PLATE_Z = 22.0, RZ0 + 103.0
SIDE_X, SIDE_Z = 116.0, RZ0 + 99.0
POCKET = (3.0, 162.0, RZ0 + 33.0, 44.0, 22.0)  # middle, width, middle height, height, depth


def fy(x):
    return -BOW * (1 - (2 * x / W) ** 2)


def loop(w, h, r, y, cz=MID, bow=True):
    return [geo.Vector((x, y + (fy(x) if bow else 0), z)) for x, z in geo.rrect_n(w, h, r, 5, 12, 0, cz)]


def bezel(m):
    ow, oh, oz = OPEN
    lp = [loop(W - 5, H - 5, 20, SEAM, bow=False), loop(W, H, 22, SEAM, bow=False)]
    lp += [loop(W - 2 * i, H - 2 * i, 22 - 0.7 * i, y) for i, y in reversed(geo.edge_arc(9.0, 4))]
    rz = MID + 2.5  # thin moulded line round the picture
    lp += [loop(w, h, r, y, rz) for w, h, r, y in ((W - 24, H - 34, 14, -0.0), (W - 25, H - 35, 13.6, 0.8), (W - 26, H - 36, 13, 0.8), (W - 27, H - 37, 12.6, 0.0))]
    lp += [loop(ow + 2, oh + 2, 3, 0.6, oz), loop(ow, oh, 2.4, 1.6, oz)]
    lp.append(loop(ow - 7, oh - 7, 2, 9.0, oz))
    mask = loop(ow - 15, oh - 11, 3, 0, oz, False)
    lp.append([geo.Vector((p.x, geo.tube_y(p.x, p.z, oz, APEX, RADIUS) + 1.0, p.z)) for p in mask])
    ob = geo.loft("bezel", lp, m["case"], False, False)
    return bits.shaded(ob, 26)


def tube(m):
    return geo.crt_face(OPEN[0] - 12, OPEN[1] - 8, RADIUS, APEX, OPEN[2], RASTER, m["screen"], m["tube"], n=12, corner=2.0)


def rear_loop(y, w, z0, z1, r):
    return geo.xz(geo.rrect(w, z1 - z0, r, 5, 0, (z0 + z1) / 2), y)


def rear_shell(m):
    z0, z1, s = CB, TOP, SEAM + 0.8
    lp = [rear_loop(64, W - 16, z0 + 8, z1 - 8, 16), rear_loop(s, W - 16, z0 + 8, z1 - 8, 16), rear_loop(s, W - 5, z0 + 2.5, z1 - 2.5, 20), rear_loop(s, W, z0, z1, 22), rear_loop(STEP - 16, W, z0, z1, 22)]
    lp += [rear_loop(STEP - 16 + 16 * math.sin(t), W - 32 * (1 - math.cos(t)), z0 + 16 * (1 - math.cos(t)), z1 - 16 * (1 - math.cos(t)), 22) for t in (0.4, 0.8, 1.2, math.pi / 2)]
    lp += [rear_loop(STEP, 336, 164, 398, 26), rear_loop(STEP + 4, 330, 166, 395, 26)]
    lp += [rear_loop(BACK - 12, RW, RZ0, RZ1, 24)]
    lp += [rear_loop(BACK - 12 + 12 * math.sin(t), RW - 24 * (1 - math.cos(t)), RZ0 + 12 * (1 - math.cos(t)), RZ1 - 12 * (1 - math.cos(t)), 24) for t in (0.5, 1.0, math.pi / 2)]
    ob = geo.loft("rearcase", lp, m["case"])
    # fine air slits along the rear edge of the top
    slits = [geo.box("c", (2.2, 26, 9), (-198 + i * 5.5, STEP - 30, TOP - 6), None, 0) for i in range(73)]
    geo.cut(ob, slits, m["dark"])
    x, w, z, h, d = POCKET
    geo.cut(ob, [geo.hull("c", [(x + a * w / 2, BACK + 3, z + b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + a * (w / 2 - 3), BACK - d, z + b * (h / 2 - 3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None)], m["case"])
    geo.cut(ob, [bits.hole(27, 34, IEC, IEC_Z, BACK - 24, BACK + 3, 1.5)], m["dark"])
    geo.cut(ob, [bits.hole(147, 61, PLATE_X, PLATE_Z, BACK - 1.2, BACK + 3, 0.8, 1), bits.hole(26, 68, SIDE_X, SIDE_Z, BACK - 1.2, BACK + 3, 0.8, 1)], m["case"])
    return bits.shaded(ob, 30)


def rear_things(m, arts):
    y = BACK
    out = [ports.plate("nplate", geo.rrect(145, 59, 0.6, 1), PLATE_X, PLATE_Z, y - 1.1, m["gloss"], None)]
    out[0] = geo.decal("nplate", 145, 59, (PLATE_X, y - 1.05, PLATE_Z), *bits.BACK, m["decal"], arts["nplate"][0])
    out.append(geo.decal("nside", 24, 66, (SIDE_X, y - 1.05, SIDE_Z), *bits.BACK, m["decal"], arts["nside"][0]))
    out.append(geo.box("volts", (6.4, 1.6, 10), (SIDE_X - 1, y - 1.9, SIDE_Z + 15), m["black"], 0.3, 1))
    for z in (SIDE_Z - 27, SIDE_Z + 27.4):
        out += ports.screw(m, arts, SIDE_X, z, y - 1.05, 3.4, 1.8)
    d = y - POCKET[4]
    face = bits.w3_plate(m, arts, VID, VID_Z, d + 1.2, "w3", "steel", (62, 18))
    c = geo.prism("inlet", geo.rrect(26.4, 33.4, 1.5, 1, IEC, IEC_Z), "y", y - 23.6, y - 2, m["dark"], 0.3, 1)
    geo.cut(c, [geo.prism("c", [(IEC + b, IEC_Z - a) for a, b in ports.iec_outline(24.4, 17.0, 4.6, 1.8, False)], "y", y - 19, y + 3, None)], m["black"])
    pins = ports.blades(m, 0, 0, 0, False)
    for o in pins:
        geo.move(o, (IEC, y - 2, IEC_Z), (0, 90, 0))
    return [*out, *face, c, *pins]


def controls(m, arts):
    """Two prints, the wheels they stand for under the edge, and the mains rocker at the right."""
    out = []
    z = CB + 12.5

    def slope(x):
        return (1, (fy(x + 1) - fy(x - 1)) / 2, 0)

    for n, x in (("brightness", 75.0), ("contrast", 99.0)):
        out.append(small.wide(m, arts, "s_" + n, 17.0, (x, fy(x) - 0.12, z), slope(x)))
        n, y0 = 30, fy(x) + 12
        rim = [((9.6 - 0.4 * (i % 2)) * math.cos(2 * math.pi * i / n) + x, (9.6 - 0.4 * (i % 2)) * math.sin(2 * math.pi * i / n) + CB + 6.4) for i in range(n)]
        out.append(geo.prism("wheel", rim, "y", y0, y0 + 5, m["smooth"]))
    out.append(small.wide(m, arts, "s_mains", 3.8, (152, fy(152) - 0.12, z - 0.4), slope(152)))
    x, a = 176.0, math.degrees(math.atan(slope(176)[1]))
    parts = [geo.box("rockframe", (33, 3, 16.4), (0, 1.25, -8.2), m["groove"], 0.5, 1)]
    prof = [(-1.5, -6.9), (-0.5, 0.0), (-0.9, 6.9), (2, 6.9), (2, -6.9)]
    parts.append(geo.prism("rocker", prof, "x", -15.4, 15.4, m["smooth"], 0.4, 1))
    for o in parts:
        out.append(geo.move(o, (x, fy(x), z), (0, 0, a)))
    return out


def stand(m):
    y0, d, w = 58.0, 290.0, 312.0
    lp = [geo.xy(geo.rrect(w - 2 * i, d - 2 * i, 9, 3, 0, y0 + d / 2), z) for i, z in ((2, 0.8), (0, 2), (0, 10), (0.8, 11), (5, 13.4), (6, 13.8))]
    out = [bits.shaded(geo.loft("foot", lp, m["case"]), 30)]
    c, mid = ports.circle, STEP / 2 + 110
    ring = [geo.xy([(x, y + mid) for x, y in c(q, 40)], z) for q, z in ((86, 13), (86, 17), (83, 20), (78, 24), (76, 40), (76, CB - 5), (100, CB + 3))]
    out.append(bits.shaded(geo.loft("neck", ring, m["case"], False, False), 40))
    out.append(geo.box("saddle", (220, 170, 9), (0, mid - 20, CB - 5), m["dark"], 2, 1))
    out += [geo.box("pad", (18, 18, 1.2), (sx * 136, y, 0), m["rubber"], 0) for sx in (-1, 1) for y in (y0 + 20, y0 + d - 20)]
    return out


def monitor(m, arts):
    glass, edge = tube(m)
    out = [bezel(m), edge, rear_shell(m), *rear_things(m, arts), *controls(m, arts), *stand(m)]
    a, b = geo.rrect(W - 4, H - 4, 20, 4, 0, MID), geo.rrect(W - 14, H - 14, 17, 4, 0, MID)
    out.append(geo.loft("seamfill", [geo.xz(p, y) for p, y in ((a, SEAM - 1), (a, SEAM + 2), (b, SEAM + 2), (b, SEAM - 1))], m["groove"], closed=True))
    return out, glass


def far(mat):
    def lp(w, h, r, y, cz=MID, bow=1.0):
        return [geo.Vector((x, y + bow * fy(x), z)) for x, z in geo.rrect_n(w, h, r, 2, 4, 0, cz)]

    ow, oh, oz = OPEN
    g = [geo.Vector((x, geo.tube_y(x, z, oz, APEX, RADIUS) + 1.6, z)) for x, z in geo.rrect_n(ow - 14, oh - 10, 3, 2, 4, 0, oz)]
    body = [g, lp(ow, oh, 3, 1.4, oz), lp(W - 15, H - 15, 17, 0), lp(W, H, 22, 8), lp(W, H, 22, STEP - 12, bow=0), lp(W - 24, H - 24, 22, STEP, bow=0)]
    mz = (164 + 398) / 2
    body += [lp(334, 232, 26, STEP + 2, mz, 0), lp(RW, RZ1 - RZ0, 24, BACK - 8, (RZ0 + RZ1) / 2, 0), lp(RW - 16, RZ1 - RZ0 - 16, 20, BACK, (RZ0 + RZ1) / 2, 0)]
    out = [geo.loft("f", body, mat, False, True)]
    out.append(geo.box("f", (312, 290, 13), (0, 203, 0.8), mat, 0))
    out.append(geo.cylinder("f", 86, 13, CB + 4, "z", mat, (0, STEP / 2 + 110), 14))
    return out
