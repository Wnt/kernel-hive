"""NeXT MegaPixel 17-inch Color Display, model N4001. Local frame: middle x 0, front of the bezel y 0,
foot of the stand z 0. The case is two mouldings that meet 80 mm behind the front.

Tube: Toshiba M41KMR26 by the sticker on it in the restoration video, a shadow-mask tube, so its glass
curves both ways. Sizes and sources: next.sources.md.
"""

import math

import geo
import parts as small
import ports

from machines import next_art
from machines import next_bits as bits

W, H = 400.0, 345.0
CB = 46.0  # underside of the case above the foot of the stand
MID = CB + H / 2
SEAM, STEP, BACK = 80.0, 134.0, 420.0
REAR_W, RZ0, RZ1 = 318.0, CB + 24, CB + 279  # rear face
OPEN = (334.0, 256.0, MID + 3.0)  # opening of the bezel: width, height, middle
BOW = 11.0  # the whole front bulges this much between its sides
RADIUS, APEX = 1000.0, 5.0 - BOW  # glass
RASTER = (311.0, 231.0)
FIELD = 278.0  # width of the ribbed field
RIBS, RP = 37, FIELD / 36.5
LAB = RZ0 + 20.0, RZ0 + 102.0  # printed field of the rear face
VID_X, VID_Z, IEC_X, IEC_Z = 5.6, RZ0 + 45, 102.0, RZ0 + 44
AX, FUSE_Z, SW_Z = 101.0, RZ0 + 71, RZ0 + 91.5


def bowed(w, h, r, y, cz=MID, bow=3.0):
    """Rounded rectangle whose lower side hangs down a little in the middle."""
    return [geo.Vector((x, y, z - (bow * (1 - (2 * x / W) ** 2) if z < cz else 0))) for x, z in geo.rrect_n(w, h, r, 4, 8, 0, cz)]


def fy(x):
    """Set of the bulging front at x, against its flat ends."""
    return -BOW * (1 - (2 * x / W) ** 2)


def bulge(loops):
    return [[geo.Vector((p.x, p.y + fy(p.x), p.z)) for p in lp] for lp in loops]


def bezel(m):
    ow, oh, oz = OPEN
    rz = MID + 1.0  # the inner panel sits 22 mm below the top and 24 above the foot
    loops = [bowed(W - 6, H - 6, 13, SEAM), bowed(W, H, 16, SEAM), bowed(W, H, 16, SEAM - 1)]
    loops += [bowed(W - 2 * q, H - 2 * q, 16 - q * 0.5, y, MID) for q, y in reversed(geo.edge_arc(6.0, 4))]
    loops = loops[:3] + [bowed(W, H, 16, 60)] + bulge(sorted(loops[3:], key=lambda lp: -lp[0].y))
    a = [(W - 22, H - 46, 12, 0.0), (W - 23.4, H - 47.4, 11.6, 1.6), (W - 25, H - 49, 11, 1.6), (W - 26.6, H - 50.6, 10.6, -0.6), (W - 28.6, H - 52.6, 10, -1.0)]
    loops += bulge([bowed(w, h, r, y, rz, 2.6) for w, h, r, y in a])
    loops += bulge([bowed(ow + 3, oh + 3, 5, 1.6, oz, 0), bowed(ow, oh, 4, 3.2, oz, 0)])
    w, h = ow - 5, oh - 3  # the mask runs back to the glass and follows its curve
    lip = bowed(w, h, 5, 0, oz - 0.5, 0)
    loops.append([geo.Vector((p.x, geo.tube_y(p.x, p.z, oz, APEX, RADIUS) + 1.0, p.z)) for p in lip])
    ob = geo.loft("bezel", loops, m["case"], False, False)
    return bits.shaded(ob, 26)


def tube(m):
    """[picture, border]: one glass, curved both ways."""
    return geo.crt_face(OPEN[0] + 1, OPEN[1] + 1, RADIUS, APEX, OPEN[2], RASTER, m["screen"], m["tube"], n=10, corner=2.0)


def strip(m, arts):
    """Pocket lid, power button and the long flap with its two thumbwheels, along the foot of the bezel."""
    out = []

    def cover(name, x0, x1, y, h=15.6, mat="case", deep=3.0):
        """Strip that follows the bulge and the droop of the front."""
        n = max(1, round((x1 - x0) / 34))
        loops = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            z = CB + 3.2 - 3.0 * (1 - (2 * x / W) ** 2)
            loops.append(geo.yz([(fy(x) + y, z), (fy(x) + y + deep, z), (fy(x) + y + deep, z + h), (fy(x) + y, z + h)], x))
        return bits.shaded(geo.loft(name, loops, m[mat]), 30)

    out.append(cover("slotline", -138.4, 118.4, -0.3, 16.0, "groove"))
    out += [cover("pocket", -138, -125.2, -0.7), cover("power", -124.8, -107.8, -1.3), cover("flap", -107.4, 91.2, -0.7), cover("endpiece", 91.6, 118, -0.7)]
    for n, x, y in (("power", -116.2, -1.3), ("contrast", -77.5, -0.7), ("bright", -37.5, -0.7)):
        w = 9.5 if n == "power" else 13.0
        out.append(small.wide(m, arts, "c_" + n, w, (x, y + fy(x) - 0.12, CB + 8.6), (1, (fy(x + 1) - fy(x - 1)) / 2, 0)))
    for x in (-89.0, -49.0):  # thumbwheels, seen as half discs under the flap
        n, y = 32, fy(x)
        rim = [((9.6 - 0.35 * (i % 2)) * math.cos(2 * math.pi * i / n) + x, (9.6 - 0.35 * (i % 2)) * math.sin(2 * math.pi * i / n) + CB + 4.6) for i in range(n)]
        out.append(geo.prism("wheel", rim, "y", y + 1.6, y + 6.0, m["wheel"]))
    return out


def rear_shell(m):
    def lp(y, w, z0, z1, r):
        return geo.xz(geo.rrect(w, z1 - z0, r, 5, 0, (z0 + z1) / 2), y)

    z0, z1 = CB, CB + H
    loops = [lp(SEAM + 0.7, W - 6, z0 + 0.5, z1 - 3, 13), lp(SEAM + 0.7, W, z0 - 1.5, z1, 16), lp(SEAM + 1.6, W, z0 - 1.5, z1, 16), lp(STEP - 9, W, z0, z1, 16)]
    loops += [lp(STEP - 3, W - 3, z0 + 1, z1 - 2, 17), lp(STEP + 1, W - 12, z0 + 2, z1 - 7, 18), lp(STEP + 7, W - 22, z0 + 3, z1 - 13, 20)]
    loops += [lp(BACK - 6, REAR_W, RZ0, RZ1, 24), lp(BACK - 2, REAR_W - 3, RZ0 + 1.5, RZ1 - 1.5, 23), lp(BACK, REAR_W - 9, RZ0 + 4.5, RZ1 - 4.5, 20)]
    return geo.loft("rearcase", loops, m["case"])


def top_z(y):
    """Height of the sloping top of the rear case."""
    y0, y1 = STEP + 7, BACK - 6
    return CB + H - 13 + (RZ1 - CB - H + 13) * (y - y0) / (y1 - y0)


def low_z(y):
    y0, y1 = STEP + 7, BACK - 6
    return CB + 3 + (RZ0 - CB - 3) * (y - y0) / (y1 - y0)


def vents(m, arts, shell):
    """Two pockets in the rear case, their perforated steel floor, the cross bars and the 37 ribs before it."""
    y0, dp = STEP + 26, 8.0
    zl = LAB[1]
    slab = (RIBS - 1) * RP / 2 + 3.4
    up = [(y0, top_z(y0) + 20), (BACK + 20, RZ1 + 40), (BACK + 20, zl), (BACK - dp, zl), (BACK - dp, top_z(BACK) - dp), (y0, top_z(y0) - dp)]
    lo_y = 300.0
    low = [(BACK + 20, LAB[0]), (BACK - dp, LAB[0]), (BACK - dp, low_z(BACK) + dp), (lo_y, low_z(lo_y) + dp), (lo_y, CB - 40), (BACK + 20, CB - 40)]
    geo.cut(shell, [geo.prism("c", up, "x", -slab, slab, None)], m["dark"])
    geo.cut(shell, [geo.prism("c", low, "x", -slab, slab, None)], m["dark"])
    bits.shaded(shell, 30)
    out = []
    # steel floor: tiles on the sloping top and on the upright rear
    s, nx = 2 * slab / 5, 5
    a, b = geo.Vector((slab, y0, top_z(y0) - dp + 0.5)), geo.Vector((slab, BACK - dp + 0.5, top_z(BACK) - dp + 0.5))
    out += bits.tiles("sheet", m, arts, a, (-s, 0, 0), (b - a) / 5, nx, 5)
    c = geo.Vector((slab, BACK - dp + 0.5, zl))
    solid = {(1, 1), (2, 1), (2, 2), (3, 2), (4, 2), (1, 2), (3, 1)}
    out += bits.tiles("sheet", m, arts, b, (-s, 0, 0), (c - b) / 3, nx, 3, solid)
    d, e = geo.Vector((slab, BACK - dp + 0.5, LAB[0])), geo.Vector((slab, BACK - dp + 0.5, low_z(BACK) + dp))
    out.append(geo.face("sheet", [d, geo.Vector((-slab, d.y, d.z)), geo.Vector((-slab, e.y, e.z)), e], (0, 1, 0), m["zinc"]))
    # cross bars behind the ribs
    for i in range(7):
        y = y0 + 22 + i * 33
        out.append(geo.box("bar", (2 * slab, 2.6, 4), (0, y, top_z(y) - 6.6), m["case"], 0))
    for i in range(4):
        out.append(geo.box("bar", (2 * slab, 4, 2.6), (0, BACK - 4.8, zl + 28 + i * 30), m["case"], 0))
    # ribs over the top and down the rear, and the short row round the lower edge
    t = 3.7
    outer = [(y0 - 1, top_z(y0) + 0.2), (BACK - 6, RZ1 + 0.2), (BACK - 1.6, RZ1 - 1.4), (BACK, RZ1 - 5.8), (BACK, zl - 0.5)]
    inner = [(BACK - 4.6, zl - 0.5), (BACK - 4.6, RZ1 - 5), (y0 - 1, top_z(y0) - 4.6)]
    foot = [(BACK, LAB[0] + 0.5), (BACK, RZ0 + 5), (BACK - 1.6, RZ0 + 1.2), (BACK - 6, RZ0 - 0.4), (lo_y, low_z(lo_y) - 0.4), (lo_y, low_z(lo_y) + 4), (BACK - 4.6, RZ0 + 5), (BACK - 4.6, LAB[0] + 0.5)]
    for i in range(RIBS):
        x = (i - (RIBS - 1) / 2) * RP
        if abs(x + 6) < 31:  # the seven ribs above the blank plate end at its frame
            q = [(yy, max(zz, PLATE_Z1 - 0.5)) for yy, zz in outer + inner]
        else:
            q = outer + inner
        out.append(geo.prism("rib", q, "x", x - t / 2, x + t / 2, m["case"]))
        out.append(geo.prism("rib", foot, "x", x - t / 2, x + t / 2, m["case"]))
    # closed middle: solid ground behind the seven ribs, then the framed blank plate
    x0, x1 = -6 - 3.4 * RP, -6 + 3.4 * RP
    ground = [(y0, top_z(y0) - 2.2), (BACK - 7, RZ1 - 2.4), (BACK - 2.4, RZ1 - 7), (BACK - 2.4, PLATE_Z1), (BACK - dp, PLATE_Z1), (BACK - dp, RZ1 - 10), (y0, top_z(y0) - dp)]
    out.append(geo.prism("ground", ground, "x", x0, x1, m["case"]))
    pl = geo.box("blank", (62, dp, PLATE_Z1 - zl + 1), (-6, BACK - dp / 2 + 0.3, zl - 0.6), m["case"], 0.6, 1)
    geo.cut(pl, [geo.box("c", (54, 10, PLATE_Z1 - zl - 8), (-6, BACK + 3.4, zl + 3.6), None, 1.0, 1)], m["case"])
    out.append(geo.cylinder("hole", 4.2, BACK - dp, BACK - 1.4, "y", m["black"], (33, zl + 9), 16))
    for i in range(7):  # short notches under the blank plate
        out.append(geo.box("notch", (3.6, 1, 2.6), (-6 + (i - 3) * RP, BACK - 0.15, zl - 0.2), m["black"], 0))
    return [*out, pl]


PLATE_Z1 = LAB[1] + 71.0


def rear_ports(m, arts, shell):
    """Sockets and controls of the printed field; each stands in its own opening in the case."""
    y = BACK
    geo.cut(shell, [bits.hole(61, 20, VID_X, VID_Z, y - 6, y + 4, 2), bits.hole(32, 25.4, IEC_X, IEC_Z, y - 24, y + 4, 4),
                    geo.cylinder("c", 9.4, y - 5, y + 4, "y", None, (AX, FUSE_Z), 24), bits.hole(10.6, 7.6, AX - 0.6, SW_Z, y - 3.4, y + 4, 0.6)], m["dark"])  # fmt: skip
    out = bits.w3_plate(m, arts, VID_X, VID_Z, y - 3.4, "w3teal", "zinc", (60.4, 19.4))
    fl = geo.prism("inlet", geo.rrect(30.6, 23.4, 3, 2, IEC_X, IEC_Z), "y", y - 22, y - 1.0, m["dark"], 0.4, 1)
    geo.cut(fl, [geo.prism("c", ports.at(ports.iec_outline(24.4, 17.0, 4.6, 1.8, False), IEC_X, IEC_Z), "y", y - 18, y + 3, None)], m["black"])
    out += [fl, *ports.blades(m, IEC_X, IEC_Z, y - 1.0, False)]
    c = ports.circle
    out.append(ports.turned("fuse", [(c(8.2, 24), y - 5), (c(8.2, 24), y - 0.6), (c(7.6, 24), y), (c(6.4, 24), y), (c(6.2, 24), y - 1.6)], m["dark"], AX, FUSE_Z, False, True))
    out.append(geo.box("fuseslot", (8.4, 1.2, 1.6), (AX, y - 1.4, FUSE_Z - 0.8), m["black"], 0))
    out.append(geo.box("volts", (9.6, 3, 6.6), (AX - 0.6, y - 2.0, SW_Z - 3.3), m["red"], 0.4, 1))
    out.append(geo.box("voltslide", (3.6, 2, 5.6), (AX + 2.3, y - 0.9, SW_Z - 2.8), m["black"], 0.3, 1))
    top = LAB[1]
    for n, (a, b, c1, d) in next_art.CUTS.items():
        out.append(bits.rear_print(m, arts, n, c1 - a, 140 - (a + c1) / 2, top - (b + d) / 2, y))
    out.append(bits.rear_print(m, arts, "i_cubemon", 7.4, VID_X - 0.6, RZ0 + 27.4, y))
    rect = arts["sticker"][0]
    out.append(geo.decal("sticker", 79, 17, (140 - 136.5, y + 0.1, top - 13.2), *bits.BACK, m["print"], rect))
    return out


def stand(m):
    """Foot with an arched top, plain front and rear edges and crescent sides; round neck that turns."""
    n, w, d, y0 = 16, 256.0, 236.0, 4.0
    out = []
    prof = [(y0 + 3, 0.6), (y0, 3.6)]
    for i in range(n + 1):
        u = i / n
        prof.append((y0 + d * u, 13.0 + 18.5 * math.sin(math.pi * u) ** 0.9))
    prof += [(y0 + d, 3.6), (y0 + d - 3, 0.6)]
    foot = geo.prism("foot", prof, "x", -w / 2, w / 2, m["case"])
    geo.bevel(foot, 1.6, 2, 40)
    # round the four corners in plan
    r = 14.0
    for sx in (-1, 1):
        for sy, yy in ((-1, y0), (1, y0 + d)):
            cx, cy = sx * (w / 2 - r), yy - sy * r
            arc = [(cx + sx * r * math.cos(t), cy + sy * r * math.sin(t)) for t in [math.pi / 2 * i / 5 for i in range(6)]]
            out_c = [*arc, (cx + sx * (r + 5), cy + sy * (r + 5))]
            geo.cut(foot, [geo.prism("c", out_c, "z", -2, 60, None)], m["case"])
    out.append(bits.shaded(foot, 30))
    c = ports.circle
    mid = y0 + d / 2
    ring = [geo.xy([(x, y + mid) for x, y in c(q, 28)], z) for q, z in ((74, 26), (74, 36), (70, 38), (60, 41), (60, 50))]
    out.append(geo.loft("neck", ring, m["smooth"], False, False))
    out.append(geo.box("saddle", (190, 176, 12), (0, mid, CB - 6), m["dark"], 3, 1))
    return out


def monitor(m, arts):
    glass, edge = tube(m)
    shell = rear_shell(m)
    out = [bezel(m), edge, *strip(m, arts)]
    out += vents(m, arts, shell) + rear_ports(m, arts, shell)
    out += [shell, geo.prism("fill_seam", geo.rrect(W - 3, H - 4, 15, 3, 0, MID), "y", SEAM - 1, SEAM + 2, m["groove"]), *stand(m)]
    return out, glass


def far(mat):
    def lp(y, w, z0, z1, r):
        return geo.xz(geo.rrect_n(w, z1 - z0, r, 1, 2, 0, (z0 + z1) / 2), y)

    z0, z1 = CB - 1.5, CB + H
    ow, oh, oz = OPEN
    g = lambda w, h: [geo.Vector((x, geo.tube_y(x, z, oz, APEX, RADIUS) + 1.4, z)) for x, z in geo.rrect_n(w, h, 5, 1, 2, 0, oz)]  # noqa: E731
    body = [g(ow - 14, oh - 9), *bulge([lp(3.5, ow, oz - oh / 2, oz + oh / 2, 4), lp(0.5, W - 10, z0 + 5, z1 - 5, 13), lp(5, W, z0, z1, 16)]), lp(STEP - 6, W, z0 + 1, z1, 16),
            lp(STEP + 7, W - 22, z0 + 4, z1 - 13, 20), lp(BACK - 5, REAR_W, RZ0, RZ1, 24), lp(BACK - 0.5, REAR_W - 8, RZ0 + 4, RZ1 - 4, 20)]  # fmt: skip
    prof = [(4, 1), (4, 14)] + [(4 + 236 * u, 13 + 18 * math.sin(math.pi * u)) for u in (0.2, 0.5, 0.8)] + [(240, 13), (240, 1)]
    return [geo.loft("f", body, mat, False, True), geo.prism("f", prof, "x", -128, 128, mat), geo.cylinder("f", 74, 30, CB + 6, "z", mat, (0, 129), 14)]
