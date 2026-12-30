"""The enclosure that the Sun Ultra 80 and the Sun Blade 1000 share: covers, sheet-metal chassis, power supply plate, rear vents.

Shared because it agrees part by part, not by assumption. Sun's rear photos of the two, scaled on the power inlet: vent field 931 against
936 px, card slots 381 against 380 px, inlet, handle, screws and SCSI connector in the same places (within 0.6 %). Sun gives the
Ultra 80 445 mm and the Blade 1000 452 mm (its handbook page says 455). Scaled on the 0.8 in pitch of the card slots both
enclosures come to 447-449 mm without feet, and the feet in both manuals' drawings are about 6 mm. So the enclosure
is 445 mm here and stands on 6.5 mm feet: 451.5 in all. Port column, bezels, colours and cards differ and are each machine's own.

Model frame: front -Y, x 0 the middle of the 254 mm width, z 0 the desk. The power supply bay sticks out on the right
(+X) behind the front third; the access panel is the whole left side.

How it comes apart, in order: 1 access panel, tips 12 degrees out at the top about its bottom edge and lifts away to the left;
2 front bezel, 160 mm forward; 3 top cover, 150 mm up; 4 right cover, straight up.
"""

import math

import geo
import pipeline as pl
from machines.ultra20 import ports as up

FOOT = 6.5
TOP = FOOT + 445.0
XL, XM, XR = -127.0, 85.0, 127.0  # left side, right side in front, right side at the power supply
XC = (XL + XM) / 2  # middle of the front body: the bezel sits on it
YF, YB = -258.0, 280.0  # front and rear face of the sheet-metal chassis
YC = 283.0  # rear edge of the covers
YS = 301.0  # rear face of the access panel's lock strip: 602 mm behind the bezel's nose
STEP = (-94.0, -58.0)  # the slope from XM out to XR
PITCH, SLOT0, SLOTS = 13.93, 26.0, 30
RIB = 32  # teeth on the front edge of a side cover
TOOTH = 14.0  # pitch of the teeth on the front edge of the side covers, and of the louvres on the left
BUMP = TOP - 6.2
TOPX = (-100.0, 57.0)  # the seams between access panel, top cover and right cover
DENTS = (-139.0, 170.0)  # middles of the two press points, 92 mm long each
WALL = 3.0
VENT = (112.0, 269.0)  # the louvre field of the access panel, front and rear end
LEFT = [FOOT + 32.4 + TOOTH * i for i in range(28)]  # middles of its 28 louvres
STRIP = 440.0  # height of the lock strip, which ends 5 mm below the top
SPLIT = -55.5  # the floor is two sheets that meet here


def rx(px):
    """Column of Sun's rear photo of the Ultra 80 -> x. Its connector spacings give 2.835 px a mm."""
    return (385 - px) / 2.85


def rz(py):
    return FOOT + (1278 - py) / 2.85


def box(name, x0, x1, y0, y1, z0, z1, mat, r=0.5, seg=2):
    return geo.box(name, (abs(x1 - x0), y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def slot_z(i):
    return SLOT0 + PITCH * i


# --- covers -----------------------------------------------------------------


def ribs(m, x, side):
    """The front edge of a side cover: a zigzag, 3.5 mm deep, extruded across the front. `side` is the outward sign."""
    plan = [(0, -238.0, 0), (0, -258.8, 1), (3.2, -262.0, 1), (29.6, -262.0, 1), (29.6, -238.2, 0)]
    teeth = [(TOP, 2.2)]
    for i in range(RIB - 1):
        teeth += [(TOP - 6.3 - TOOTH * i, 0.0), (TOP - 13.3 - TOOTH * i, 3.5)]
    teeth += [(TOP - 6.3 - TOOTH * (RIB - 1), 0.0), (FOOT, 2.3)]
    loops = [[geo.Vector((x - side * dx, y + deep * w, z)) for dx, y, w in plan] for z, deep in teeth[::-1]]
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(plan) - 1):
            f = (a[i], a[i + 1], b[i + 1], b[i])
            bm.faces.new(f if side < 0 else f[::-1])
    for lp, s in ((vs[0], -1), (vs[-1], 1)):
        f = bm.faces.new(lp)
        f.normal_update()
        if f.normal.z * s < 0:
            f.normal_flip()
    me = geo.bpy.data.meshes.new("ribs")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("ribs", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["cover"])
    geo.shade(ob, math.radians(25))
    return ob


def seam_x(y, shift=0.0):
    """The access panel's edge on the top: straight, with a wave round each press point."""
    x = TOPX[0]
    for c in DENTS:
        t = (y - c) / 46
        if abs(t) < 1:
            x += 11.0 * math.cos(math.pi * t / 2) ** 2
    return x + shift


def seam_line(shift, y0=-238.0, y1=YC):
    ys = [y0]
    for c in DENTS:
        ys += [c + 46 * (k / 7 - 1) for k in range(15)]
    return [(seam_x(y, shift), y) for y in [*ys, y1]]


def dent(ob, m, c):
    """Lens-shaped press point, sunk into the access panel's top between the seam's wave and a flat arc 2 mm beyond the seam's line."""
    ts = [q / 6 for q in range(-6, 7)]
    pts = [(seam_x(c + 34 * t) - 1.6, c + 34 * t) for t in ts]
    pts += [(TOPX[0] + 1.6 - 3.8 * math.cos(math.pi * t / 2), c + 34 * t) for t in ts[-2:0:-1]]
    mid = (seam_x(c) - 6.0, c)
    small = [(mid[0] + (x - mid[0]) * 0.6, mid[1] + (y - mid[1]) * 0.8) for x, y in pts]
    geo.cut(ob, [geo.loft("c", [geo.xy(small, TOP - 1.9), geo.xy(pts, TOP + 0.4), geo.xy(pts, TOP + 4)], None)])


def access_panel(m, arts, logo=None):
    """Left side, 28 louvres at the rear, a top edge with two press points, and the strip with the lock behind it."""
    out = [ribs(m, XL, -1)]
    side = box("side", XL, XL + WALL, -238.3, YC, FOOT, TOP - 3.5, m["cover"], 0)
    a, b = VENT
    geo.cut(side, [box("c", XL - 4, XL + 8, a, b, z - 2.75, z + 2.75, None, 0) for z in LEFT])
    out.append(side)
    for z in LEFT:  # a pale slat stands behind each slot: dark shows only above it and past its rear end
        up_, lo = (XL + 1.9, z + 1.75), (XL + 3.0, z - 3.2)
        out.append(geo.face("blade", [(up_[0], a, up_[1]), (up_[0], b - 4.6, up_[1]), (lo[0], b - 4.6, lo[1]), (lo[0], a, lo[1])], (-1, 0, 0), m["cover"]))
    for j in (0, 1):
        q = [(XL + 3.5 * (1 - math.cos(math.pi / 2 * i / 3)), TOP - 3.5 + 3.5 * math.sin(math.pi / 2 * i / 3)) for i in range(4)]
        if j == 0:
            arc = [*q, (XL + 3.5, TOP - 3.5)]
            out.append(geo.prism("edge", arc, "y", -238.0, YC, m["cover"]))
    top = geo.prism("ptop", [(XL + 3.4, -238.0), *seam_line(-0.5), (XL + 3.4, YC)], "z", TOP - WALL, TOP, m["cover"])
    for c in DENTS:
        dent(top, m, c)
    out.append(top)
    strip = geo.prism("strip", geo.rrect(27.2, STRIP, 1.0, 1, XL + 13.6, FOOT + STRIP / 2), "y", YC - 2, YS, m["cover"])
    geo.bevel(strip, 1.4, 2, 60)
    x, z = rx(710), rz(78)
    geo.cut(strip, [box("c", x - 7.6, x + 7.6, YS - 0.8, YS + 3, z - 8.3, z + 8.3, None, 0)])
    out.append(strip)
    out.append(box("lock", x - 6.7, x + 6.7, YS - 3, YS + 0.1, z - 7.4, z + 7.4, m["cover"], 0.6, 1))
    out.append(geo.prism("fill_key", geo.rrect(2.6, 6.4, 1.2, 3, x, z), "y", YS - 1, YS + 0.16, m["dark"]))
    out.append(geo.loft("keyring", [geo.xz(geo.rrect(w, h, w / 2.05, 3, x, z), y) for w, h, y in ((4.6, 8.4, YS), (4.4, 8.2, YS + 0.7), (3.0, 6.8, YS + 0.7), (2.8, 6.6, YS - 0.5))],
                        m["steel"], False, False))  # fmt: skip
    if logo:
        rect, asp = arts[logo]
        w = 101.6
        out.append(geo.decal("d_side", w, w / asp, (XL - 0.12, -139.5, TOP - 69.7), (0, -1, 0), (0, 0, 1), m["decal"], rect))
    return out


def right_path(d=0.0):
    """Outer line of the right cover in plan, front to rear, `d` mm inwards."""
    a, b = STEP
    t = math.atan2(XR - XM, b - a)
    k = d * math.tan(t / 2)
    pts = [(XM - d, -238.3), (XM - d, a - 9 + k)]
    for i in range(1, 4):  # the foot of the slope is a soft hollow
        q = i / 3
        x0, x1, x2 = (XM, a - 9), (XM + 1.5, a + 2), (XM + 13, a + 11)
        p = [(1 - q) ** 2 * u + 2 * q * (1 - q) * v + q * q * w for u, v, w in zip(x0, x1, x2, strict=True)]
        pts.append((p[0] - d * math.cos(t * q), p[1] + d * math.sin(t * q)))
    for i in range(4):
        q = math.radians(t * 0 + i * 30) if False else t * (1 - i / 3)
        cx, cy = XR - 5, b + 1
        pts.append((cx + (5 - d) * math.cos(q), cy - (5 - d) * math.sin(q)))
    return [*pts, (XR - d, YC)]


def right_cover(m):
    out = [ribs(m, XM, 1)]
    wall = geo.prism("rwall", [*right_path(), *right_path(WALL)[::-1]], "z", FOOT, BUMP - 0.01, m["cover"])
    # louvres run along the front part, round the hollow, and thin out up the slope
    cuts = []
    line = [(XM, -231.0), (XM, STEP[0] - 9), (XM + 1.5, STEP[0] + 1), (XM + 9, STEP[0] + 8), (XM + 33, STEP[0] + 28)]
    size = [4.8, 4.8, 4.8, 4.4, 0.5]
    norm = [(1, 0), (1, 0), (0.9, -0.44), (0.65, -0.76), (0.65, -0.76)]
    for i in range(SLOTS):
        z = slot_z(i) + 2.4
        ring = [(x + 5 * a, y + 5 * b, s) for (x, y), (a, b), s in zip(line, norm, size, strict=True)]
        ring += [(x - 6 * a, y - 6 * b, s) for (x, y), (a, b), s in list(zip(line, norm, size, strict=True))[::-1]]
        cuts.append(geo.loft("c", [[geo.Vector((x, y, z - s)) for x, y, s in ring], [geo.Vector((x, y, z)) for x, y, s in ring]], None))
    geo.cut(wall, cuts)
    geo.cut(wall, [box("c", XR - 0.8, XR + 3, y - 4, y + 4, z - 1.2, z + 1.2, None, 0) for y in (STEP[1] + 13, YC - 11) for z in (FOOT + 11, BUMP - 11)])  # four small notches
    out.append(wall)
    toe = [q for q in right_path(0.6) if STEP[0] - 10 < q[1] < 0]
    out.append(geo.prism("rtoe", [(XM - 3, toe[0][1]), *toe, (XR - 0.6, SPLIT - 1), (XM - 3, SPLIT - 1)], "z", FOOT + 0.2, FOOT + 2.2, m["cover"]))  # closes the step from below
    for i in range(SLOTS):  # the pale blade that leans in behind each slot of the flat part
        z = slot_z(i) + 2.4
        out.append(geo.face("rblade", [(XM - 0.4, -231.0, z + 0.1), (XM - 0.4, STEP[0] - 9, z + 0.1), (XM - 5.4, STEP[0] - 9, z - 5.2), (XM - 5.4, -231.0, z - 5.2)], (1, 0, 0), m["cover"]))
    path = right_path(0.2)
    roof = [p for p in path if p[1] > STEP[0] - 1]
    out.append(geo.prism("rroof", [(XM - 3, STEP[0]), *roof, (XM - 3, YC)], "z", BUMP - 3, BUMP, m["cover"]))
    a = [(XM - 3 + 3 * math.sin(math.pi / 2 * i / 3), TOP - 3 + 3 * math.cos(math.pi / 2 * i / 3)) for i in range(4)]
    prof = [(TOPX[1] + 0.4, TOP - WALL), (TOPX[1] + 0.4, TOP), *a, (XM, BUMP - 0.02), (XM - WALL, BUMP - 0.02), (XM - WALL, TOP - WALL)]
    out.append(geo.prism("rtop", prof, "y", -238.0, YC, m["cover"]))
    lip = [(XR, YC), (XR - 6.2, YC), (XR - 6.2, YC - 1.6), (XR, YC - 1.6)]
    out.append(geo.prism("rlip", lip, "z", FOOT, BUMP - 0.1, m["cover"]))
    out.append(box("rlipt", rx(222), XR - 0.2, YC - 1.6, YC, rz(42), BUMP - 0.5, m["cover"], 0))
    out.append(box("rlipt", rx(222), XM - 0.6, YC - 1.6, YC, rz(42), TOP - 0.6, m["cover"], 0))
    return out


def top_cover(m):
    a, b = XL + 30.2, XM - 30.2
    pts = [(a, -256.0), (a, -238.0), *seam_line(0.5), (TOPX[1] - 0.4, YC), (TOPX[1] - 0.4, -238.0), (b, -238.0), (b, -256.0)]
    top = geo.prism("tcover", pts, "z", TOP - WALL, TOP, m["cover"])
    lip = box("tlip", TOPX[0] + 6, TOPX[1] - 0.4, YC - 1.6, YC, rz(42), TOP - WALL + 0.2, m["cover"], 0)
    nose = box("tnose", a, b, -256.0, -254.4, TOP - 12, TOP - WALL + 0.2, m["cover"], 0)
    return [top, lip, nose]


# --- sheet metal ------------------------------------------------------------


def vent(m, arts, name, px, py, w, h):
    """A perforated field: two see-through sheets 1.2 mm apart, so that the holes have a depth. px, py: its middle in the photo."""
    x, z = rx(px), rz(py)
    rect = arts[name][0]
    return [geo.decal(n, w, h, (x, y, z), (-1, 0, 0), (0, 0, 1), m[k], rect) for n, y, k in (("vent", 0.0, "vent"), ("ventb", -1.2, "ventb"))]


FIELDS = {  # name: rows of holes, pitch, row step, hole, middle in the photo; rows count holes from the top
    "psu1": ([8, 9, 10, 11, 10, 11, 10, 11, 10, 11, 10, 11, 10, 11, 10], 6.44, 5.45, 4.4, (191, 232)),
    "psu2": ([10, 11] * 11 + [10], 6.44, 5.45, 4.4, (191, 587)),
    "psu3": ([10, 11] * 7 + [10], 6.44, 5.45, 4.4, (190.5, 945)),
    "fan1": ([7, 6] * 5 + [7], 9.03, 7.68, 6.8, (570.5, 210)),
    "fan1b": ([-7, 6] + [7, 6] * 4 + [-7], 9.03, 7.68, 6.8, (570.5, 210)),  # Blade 1000: -7 is a row of 7 whose first hole is missing
    "fan2": ([8, 9] * 8, 9.03, 7.70, 6.8, (545.3, 615.7)),
}


def field_size(name):
    rows, p, q, d, _ = FIELDS[name]
    return (max(rows) - 1) * p + d + 2, (len(rows) - 1) * q + d + 2


PLATE = (38, 343, 42, 1265)  # the power supply's plate in the photo
TABS = (97, 437, 789)  # its three ears towards the ports
PSU_SCREWS = ((50, 146), (50, 694), (46, 1190), (333, 1248))
PSU_HOLES = ((120, 86), (262, 86), (86, 125), (299, 125), (333, 146), (86, 378), (299, 378), (333, 694), (86, 796), (299, 796), (83, 1181), (298, 1181), (117, 1221), (262, 1221))


def hole(name, x, z, r, y0=YB - 8, y1=YB + 8, n=14):
    return geo.cylinder(name, r, y0, y1, "y", None, (x, z), n)


def power_supply(m, arts):
    """The supply's own rear plate with its three vents, handle, inlet and pressed rating."""
    y = YB + 1.2
    x1, x0, z1, z0 = rx(PLATE[0]), rx(PLATE[1]), rz(PLATE[2]), rz(PLATE[3])
    plate = geo.prism("psu", geo.rrect(x1 - x0, z1 - z0, 5, 3, (x0 + x1) / 2, (z0 + z1) / 2), "y", YB + 0.05, y, m["zinc"])
    cuts = []
    out = []
    for n in ("psu1", "psu2", "psu3"):
        w, h = field_size(n)
        cx, cy = FIELDS[n][4]
        cuts.append(box("c", rx(cx) - w / 2 + 0.6, rx(cx) + w / 2 - 0.6, YB - 5, YB + 9, rz(cy) - h / 2 + 0.6, rz(cy) + h / 2 - 0.6, None, 0))
        out += [geo.move(o, (0, y + 0.03, 0)) for o in vent(m, arts, n, cx, cy, w, h)]
    ix, iz = rx(243), rz(1139.5)
    cuts.append(box("c", ix - 11.6, ix + 11.6, YB - 5, YB + 9, iz - 15, iz + 15, None, 0))
    cuts += [hole("c", rx(a), rz(b), 2.0, n=8) for a, b in PSU_HOLES]
    geo.cut(plate, cuts)
    out.append(plate)
    for b in TABS:
        cx, cz = rx(339.5), rz(b)
        ear = geo.prism("ear", [(cx + 5.4 * math.cos(math.pi * 2 * i / 16), cz + 5.4 * math.sin(math.pi * 2 * i / 16)) for i in range(16)], "y", YB + 0.05, y + 0.02, m["zinc"])
        out += [ear, *up.phillips(m, arts, cx, cz, y, 3.6, 1.7)]
    for a, b in PSU_SCREWS:
        out += up.phillips(m, arts, rx(a), rz(b), y, 3.6, 1.7)
    out += [geo.move(o, (ix, y, iz), (0, -90, 0)) for o in up.inlet(m, 0, 0, 0)]
    # handle: a bent steel rod that goes straight into the plate
    hx, zt, zb = rx(193), rz(376), rz(804)
    r, reach = 3.7, 40.0
    pts = [(hx, y - 2, zt - 5), (hx, y + reach - 14, zt - 5)]
    pts += [(hx, y + reach - 14 + 14 * math.sin(a), zt - 5 - 14 + 14 * math.cos(a)) for a in (math.radians(q) for q in (22, 45, 68, 90))]
    pts += [(p[0], p[1], zt + zb - p[2]) for p in pts[::-1]]
    out.append(geo.tube("handle", pts, r, m["steel"], 10, 1))
    return out


CARD = (382.5, 672.5, 857.3, 57.67)  # left and right end, middle of the first slot, step, px of the photo


def card_z(i):
    return rz(CARD[2] + CARD[3] * i)


def rear_sheet(m, arts, holes, fields=("fan1", "fan2")):
    """The chassis's rear wall: two vents, seven card slots with pressed ribs between; `holes` are the machine's own port cutters."""
    x0, x1 = -118.0, 124.0
    sheet = box("rear", x0, x1, YB - 1.2, YB, FOOT + 4, TOP - 5, m["zinc"], 0)
    cuts, out = list(holes), []
    big = box("c", rx(PLATE[1]) + 8, x1 - 9, YB - 5, YB + 5, rz(PLATE[3]) + 14, rz(PLATE[2]) - 12, None, 0)
    for n in fields:
        w, h = field_size(n)
        cx, cy = FIELDS[n][4]
        cuts.append(box("c", rx(cx) - w / 2 + 0.6, rx(cx) + w / 2 - 0.6, YB - 5, YB + 5, rz(cy) - h / 2 + 0.6, rz(cy) + h / 2 - 0.6, None, 0))
        out += [geo.move(o, (0, YB + 0.03, 0)) for o in vent(m, arts, n, cx, cy, w, h)]
    a, b = rx(CARD[1]), rx(CARD[0])
    for i in range(7):
        cuts.append(geo.prism("c", geo.rrect(b - a + 6, 12.2, 1.0, 2, (a + b) / 2 - 3, card_z(i)), "y", YB - 5, YB + 5, None))
    cuts += [hole("c", rx(532), rz(69), 2.2, n=12), hole("c", rx(455), rz(806), 2.2, n=12)]
    geo.cut(sheet, [big])
    geo.cut(sheet, cuts)
    out.append(sheet)
    for i in range(8):
        z = card_z(i) + CARD[3] / 2 / 2.85
        for p, q in ((398, 493), (531, 624)):
            out.append(box("rib", rx(q), rx(p), YB - 0.4, YB + 1.0, z - 1.0, z + 1.0, m["zinc"], 0.8, 1))
        for p, q in ((374, 396), (500, 521)):
            out.append(box("ribs", rx(q), rx(p), YB - 0.4, YB + 0.5, z - 1.5, z - 0.6, m["zinc"], 0.4, 1))
        out.append(geo.face("fill_sq", [(rx(u), YB + 0.05, z + dz) for u, dz in ((630, -1.6), (644, -1.6), (644, 1.6), (630, 1.6))], (0, 1, 0), m["dark"]))
    for px, py, h in ((465, 93, 9), (410.5, 262, 9), (465, 416, 9), (422, 499, 9), (422, 647, 9), (422, 793, 9)):  # short lanced tongues
        out.append(box("lance", rx(px) - 1.0, rx(px) + 1.0, YB - 0.3, YB + 0.9, rz(py) - h / 2.4, rz(py) + h / 2.4, m["zinc"], 0.6, 1))
    out.append(geo.prism("fill_obl", geo.rrect(6.4, 3.0, 1.4, 3, rx(574), rz(353)), "y", YB - 1, YB + 0.05, m["dark"]))
    # the bent tongue under the lower vent
    out.append(geo.prism("fill_tongue", geo.rrect(7.4, 7.0, 1.2, 2, rx(597), rz(807)), "y", YB - 1, YB + 0.05, m["dark"]))
    out.append(box("tongue", rx(597) - 2.6, rx(597) + 2.0, YB - 0.4, YB + 1.4, rz(807) - 3.6, rz(807) + 1.2, m["zinc"], 0.4, 1))
    # flange at the access panel's side, with its spring contacts
    out.append(box("flange", rx(674), rx(668), YB - 14, YB + 1.6, FOOT + 5, TOP - 11, m["zinc"], 0.4, 1))
    for py in (75, 122, 288, 340, 538, 757):
        out.append(geo.face("fill_nick", [(rx(u), YB + 0.05, rz(v)) for u, v in ((662, py - 13), (668, py - 13), (668, py + 13), (662, py + 13))], (0, 1, 0), m["dark"]))
    return out


def dish(name, rings, mat):
    """Skin over rings that looks down: a hollow pressed into the floor."""
    ob = geo.loft(name, rings, mat, False, True)
    if sum(p.normal.z * p.area for p in ob.data.polygons) > 0:
        ob.data.flip_normals()
    return ob


def underside(m, z):
    """The floor, seen in a video frame of a real one: two zinc-plated sheets, two round hollows, a pressed field with four screws."""
    rear = geo.prism("bottom", [(-122, SPLIT + 0.8), (122, SPLIT + 0.8), (122, YB - 1.4), (-122, YB - 1.4)], "z", z, z + 1.2, m["zinc"])
    front = geo.prism("bottom", [(-122, YF), (XM - 5, YF), (XM - 5, SPLIT - 0.8), (-122, SPLIT - 0.8)], "z", z, z + 1.2, m["zinc"])
    out = [rear, front]
    spots = [(66.5, y) for y in (213, 71.5)]
    geo.cut(rear, [geo.cylinder("c", 17.4, z - 4, z + 5, "z", None, p, 20) for p in spots])
    for cx, cy in spots:
        out.append(dish("dimple", [geo.xy([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in up.ring(20)], z + d) for r, d in ((17.5, 0), (16.4, 0.4), (12.6, 2.1), (7.6, 3.4), (2.5, 3.9))], m["zinc"]))
    field = (135.5, 117.0, -19.8, -174.0)  # width, depth, middle
    geo.cut(front, [geo.prism("c", geo.rrect(*field[:2], 6, 3, *field[2:]), "z", z - 4, z + 5, None)])
    out.append(dish("pan", [geo.xy(geo.rrect(field[0] - 2 * i, field[1] - 2 * i, 6, 3, *field[2:]), z + d) for i, d in ((0, 0), (1.5, 0.3), (6.5, 1.9), (8, 2.1))], m["zinc"]))
    for x, y, k in ((-76, -141, "steel"), (30, -218, "steel"), (-76, -219, "dark"), (30, -141, "dark")):
        out.append(geo.cylinder("screw", 3.8, z - 0.1, z + 2.4, "z", m[k], (x, y), 9))
    pins = [(x, 270) for x in (-92, -41, 10)] + [(x, -46) for x in (-100, -48, 3, 54, 104)] + [(x, -241) for x in (-101, -48, 5, 57)] + [(11.5, 64), (11.5, -22)]
    out += [geo.face("fill_pin", [(x + 1.5 * math.cos(t), y + 1.5 * math.sin(t), z - 0.05) for t in up.ring(5)], (0, 0, -1), m["dark"]) for x, y in pins]
    return out


FEET = ((-104, 262), (112.5, 257), (112, -27), (-103, -228), (72.5, -223))


def chassis(m):
    """Bottom, top and front of the sheet-metal frame, and the five feet (both service manuals, "Chassis Foot")."""
    z0, z1 = FOOT + 3.4, TOP - 5
    out = [*underside(m, z0), box("roof", -118, XM - 5, YF, YB - 1.4, z1 - 1.2, z1, m["zinc"], 0)]
    front = box("cfront", -108, XM - 19, YF + 1.5, YF + 2.7, z0 + 1.2, z1, m["zinc"], 0)
    geo.cut(front, [box("c", -98, 60, YF - 5, YF + 5, 262, 432, None, 0)])
    out.append(front)
    for x, y in FEET:
        ring = [geo.xy([(x + q * math.cos(t), y + q * math.sin(t)) for t in up.ring(14)], z) for q, z in ((8.6, 0), (10, 1.2), (10, z0 + 0.2))]
        out.append(geo.loft("foot", ring, m["dark"], True, False))
    return out


def stuffing(m):
    """Black stand-in for the insides: 6 mm behind the louvres and the rear sheet."""
    d = 7.5
    a, b = STEP
    pts = [(XL + d + 2, YF + 6), (XM - d, YF + 6), (XM - d, a + 2), (XR - d, b + 8), (XR - d, YB - 5.6), (XL + d + 2, YB - 5.6)]
    return [geo.prism("fill_core", pts, "z", FOOT + 8, TOP - 8, m["dark"])]


BAY = ((-96, -250, 14), (54, 262, 438))


def panels(name, p, at=(0, 0, 0)):
    """`p`: access, bezel, top, right -> the kit's panels, for a machine that stands at `at`."""

    def pv(x, y, z):
        return (x + at[0], y + at[1], z + at[2])

    return {
        "panel_access": {"of": name, "parts": p["access"], "pivot": pv(XL, 0, FOOT), "axis": (0, 1, 0), "deg": -12, "move": (-190, 0, 60), "order": 1},
        "panel_bezel": {"of": name, "parts": p["bezel"], "pivot": pv(XC, YF, 220), "move": (0, -160, 0), "order": 2},
        "panel_top": {"of": name, "parts": p["top"], "pivot": pv(0, 0, TOP), "move": (0, 0, 150), "order": 3},
        "panel_right": {"of": name, "parts": p["right"], "pivot": pv(XR, 0, 220), "move": (0, 0, 480), "order": 4},
    }


def materials(a, cover):
    g = {"grain": a}
    m = {
        "cover": pl.material("cover", cover, 0.56, normal=0.2, **g),
        "zinc": pl.material("zinc", "#d6dad9", 0.42, 0.25, normal=0.12, **g),
        "steel": pl.material("steel", "#c3c5c4", 0.34, 0.8),
        "dark": pl.material("dark", "#141416", 0.6),
        "vent": pl.material("vent", "#ecefec", 0.42, 0.25, tex=f"{a}/vents.png", blend=True),
        "decal": pl.material("decal", "#ffffff", 0.75, tex=f"{a}/decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/print.png"),
    }
    m["black"], m["ventb"] = m["dark"], m["vent"]
    m["vent"]["far"] = pl.srgb("#6a6e6f")[:3]
    return m


def far(m):
    """Silhouette for the far version."""
    plan = [(XL, -250), (XL + 10, -262), (XM - 10, -262), (XM, -250), (XM, STEP[0]), (XR, STEP[1]), (XR, YC), (XL, YC)]
    out = [geo.prism("f", plan, "z", FOOT, BUMP, m["cover"]), box("f", XL, XM, -255, YC, BUMP - 0.1, TOP, m["cover"], 0)]
    out.append(box("f", XL, XL + 27.2, YC - 0.1, YS, FOOT, FOOT + STRIP, m["cover"], 0))
    x = rx(193)
    out.append(box("f", x - 3.5, x + 3.5, YC + 30, YC + 37, rz(800), rz(380), m["steel"], 0))
    return out
