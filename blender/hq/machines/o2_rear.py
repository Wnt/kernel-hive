"""Rear of the SGI O2: system module, power supply insert, the three bays, lock bar, and the sockets on its side.
Own frame as in o2_case.py. Places in millimetres, read off the rear photo on the plane of the plates (y 115)."""

import math

import geo
import ports
from parts import mark

from machines import o2_case as case

Y = 115.0
PORT_X = 64.2


def upright(obs, x, z):
    """Turn sockets built round 0, 0 the way the module stands: their left end up, their upper side towards the bays."""
    for o in obs:
        geo.move(o, (x, 0, z), (0, -90, 0))
    return obs


def ribbon(m, arts, face, n_w, h, y, lug=5.0):
    """High-density ribbon socket with two spring latches."""
    o, i = ports.dshape(n_w + 1.8, h + 1.8, 1.3), ports.dshape(n_w, h, 0.9)
    out = [ports.turned("hdshell", [(o, y - 1), (o, y + 5), (i, y + 5), (i, y + 0.6)], m["steel"])]
    out.append(ports.plate("hdface", i, 0, 0, y + 3.6, m["sheet"], arts[face][0], (n_w + 0.4, h + 0.2)))
    for s in (-1, 1):
        out.append(geo.box("latch", (1.2, 6, h + 1.2), (s * (n_w / 2 + 2.6), y + 2.4, -(h + 1.2) / 2), m["steel"], 0.4, 1))
        out += ports.screw(m, arts, s * (n_w / 2 + lug), 0, y + 0.6, 2.1, 1.6, "steel", 10)
    return out


def icon(m, arts, name, x, z, h, y=Y, rot=False):
    ax = ((0, 0, -1), (-1, 0, 0)) if rot else ((-1, 0, 0), (0, 0, 1))
    return mark(m, arts, name, h, (x, y + 0.12, z), *ax)


def panel(name, pts, m, y=Y, t=2.5):
    ob = geo.prism(name, pts, "y", y - t, y, m["blk"])
    geo.bevel(ob, 0.5, 1, 40)
    return ob


def hole(x0, x1, z0, z1, d=20, r=0.0):
    return geo.box("c", (x1 - x0, d, z1 - z0), ((x0 + x1) / 2, Y, z0), None, r, 2)


def system_module(m, arts):
    """L-shaped black plate with every port of the board, the option slot and the PCI slot."""
    out = [panel("module_plate", [(84.3, 11), (84.3, 241), (32.2, 241), (32.2, 147.5), (2.9, 147.5), (2.9, 11)], m)]
    pl = out[0]
    field = [(70.8, 24), (70.8, 226.6), (58.4, 226.6), (58.4, 160), (35.9, 160), (35.9, 24)]
    geo.cut(pl, [geo.prism("c", field, "y", Y - 0.8, Y + 5, None)])
    f = Y - 0.8
    cuts = [hole(59.4, 70.0, 167.4, 226), hole(59.2, 69.8, 124.2, 163.2)]
    cuts += [hole(57.2, 70, 91.0, 120.4, r=2.4), hole(57.2, 69.2, 74.6, 89.6), hole(9.4, 28.4, 39.6, 117.7), hole(41.1, 54.1, 90.0, 157.0)]
    cuts += [hole(57.6, 70.2, 42.6, 73.0, r=2.4), hole(39.0, 51.4, 42.6, 73.0, r=2.4), hole(43.2, 69.0, 28.2, 42.0, r=6.3)]
    cuts += [hole(76.6, 85.5, 86, 140)]
    for c in cuts:
        geo.cut(pl, [c], m["blk2"])
    # what lies behind the openings
    out.append(geo.box("bracket", (54, 1, 226), (57.5, Y - 3.6, 13), m["blk2"], 0))
    out.append(geo.box("scsiplate", (10.4, 1, 58.4), (64.7, f - 0.9, 167.5), m["zinc"], 0))
    out.append(geo.prism("parplate", fingers(64.5, 10.2, 124.3, 163.1, 13), "y", f - 1.4, f - 0.4, m["zinc"]))
    out += upright(ribbon(m, arts, "hd68", 46.2, 5.2, f - 0.4, 4.9), 64.7, 196.7)
    out += upright(ribbon(m, arts, "mdr36", 25.4, 5.2, f - 0.4, 5.3), 64.5, 143.7)
    v = ports.dsub(m, arts, 9, 0, 0, f - 1.0, None, True)
    v = [o for o in v if not o.name.startswith(("pin", "dface"))]
    v.append(ports.plate("dface", ports.dshape(17.0, 8.4), 0, 0, f + 3.8, m["sheet"], arts["vga15"][0], (17.3, 8.7)))
    v.append(flange(m, f))
    out += upright(v, PORT_X, 105.6)
    for x, z in ((63.9, 56.2), (45.2, 56.2)):
        out += upright([*ports.dsub(m, arts, 9, 0, 0, f - 1.0, None, True), flange(m, f)], x, z)
    out += upright(ports.rj45(m, 0, 0, f + 0.6, 14.4, 11.6), 63.2, 82.1)
    # keyboard and mouse sockets in their bright bridge
    br = geo.prism("bridge", geo.rrect(25.0, 13.0, 6.2, 6, 56.1, 35.1), "y", f - 2.2, f - 0.6, m["bridge"])
    geo.cut(br, [geo.cylinder("c", 5.3, Y - 8, Y + 5, "y", None, (x, 35.2), 20) for x in (62.8, 49.6)])
    out.append(br)
    for x in (62.8, 49.6):
        out += upright(ports.minidin(m, arts, 0, 0, f - 1.0, r=4.5, ln=0.9), x, 35.2)
    out += ports.screw(m, arts, 56.2, 29.6, f - 0.7, 2.3, 1.4, "steel", 14)
    for x, z in ((47.7, 212.6), (47.7, 165.6), (47.6, 81.4)):
        out.append(geo.cylinder("scrring", 4.6, Y - 2.3, Y + 0.2 if z > 100 else f + 0.2, "y", m["blk2"], (x, z), 14, 0))
        out += ports.screw(m, arts, x, z, (Y if z > 100 else f) - 0.2, 3.4, 1.5, "blk", 12)
    # flat panel adapter in the option slot, as with every 1600SW
    ad = geo.decal("d_adapter", 66.4, 12.4, (47.6, f - 1.0, 123.5), (0, 0, -1), (-1, 0, 0), m["sheet"], arts["adapter"][0])
    out.append(ad)
    out += upright(ribbon(m, arts, "mdr36", 25.4, 5.2, f - 1.2, 5.6), 47.9, 114.8)
    # PCI slot: zinc cover at the bottom of a deep recess, its foot sloping out
    out.append(geo.box("pcicover", (15.4, 1, 72), (17.9, Y - 9, 46.5), m["zinc"], 0))
    out.append(geo.box("pcirib", (3.0, 1.4, 70), (23.2, Y - 8.4, 47.5), m["zinc"], 0.5, 1))
    well = [((9.4, 28.4, 39.6, 117.7), Y - 0.6), ((10.0, 26.0, 50.5, 116.0), Y - 9)]
    out.append(facing(geo.loft("pciwell", [geo.xz(((b, c), (b, d), (a, d), (a, c)), y) for (a, b, c, d), y in well], m["kwell"], False, False)))
    out.append(geo.face("pcifoot", [(27.9, Y - 0.9, 40.2), (25.6, Y - 8.3, 50.0), (10.4, Y - 8.3, 50.0), (9.9, Y - 0.9, 40.2)], (0, 0.8, 0.6), m["zinc"]))
    for i in range(15):
        out.append(geo.box("pcitooth", (1.4, 1.2, 2.2), (10.9, Y - 7.8, 50 + 4.6 * i), m["blk2"], 0))
    out += lever(m, 85.0, 72.4, 141.4, None)
    out.append(geo.box("track", (6.4, 1, 53), (81.0, Y - 2.4, 86.5), m["blk"], 0))
    for i in range(17):  # spring contacts along the edge towards the bays
        out.append(geo.box("spring", (1.2, 1.4, 5.2), (2.4, Y - 1.4, 16 + 7.6 * i), m["cool"], 0))
    for n, z in (("screen", 105.2), ("net", 81.1), ("2", 56.2), ("keys", 35.2), ("par", 143.5), ("scsi", 196)):
        out.append(icon(m, arts, "r_" + n, 74.6, z, 4.6, rot=n not in "2"))
    out += [icon(m, arts, "r_1", 32.6, 56.3, 4.4), icon(m, arts, "r_mouse", 32.7, 34, 5.0)]
    return out


def facing(ob):
    """An open funnel seen from behind: turn its faces to the viewer, or the light bake takes them for hidden."""
    if sum(p.normal.y * p.area for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def fingers(x, w, z0, z1, n):
    """Outline of a shield plate with spring fingers along both sides."""
    p, a = (z1 - z0) / n, []
    for i in range(n):
        z = z0 + p * i
        a += [(x + w / 2 - 1.3, z), (x + w / 2, z + 0.25 * p), (x + w / 2, z + 0.8 * p), (x + w / 2 - 1.3, z + p)]
    return a + [(2 * x - q, z) for q, z in reversed(a)]


def flange(m, f):
    return geo.prism("dflange", geo.rrect(30.0, 11.6, 3.0, 3), "y", f - 2.0, f - 0.9, m["steel"])


def lever(m, x0, x1, z, slot):
    """Black tab that stands out of its track: a flat top and a hooked end."""
    a, b = max(x0, x1), min(x0, x1)
    side = [(Y - 2, z - 1.1), (Y + 9, z - 1.1), (Y + 12, z - 3.4), (Y + 12.6, z - 2.4), (Y + 9.8, z + 1.1), (Y - 2, z + 1.1)]
    out = [geo.prism("lever", side, "x", b, a, m["blk"], 0.5, 1)]
    if slot:
        x2, x3, z0 = slot
        out.append(geo.box("track", (x3 - x2, 0.8, z - z0), ((x2 + x3) / 2, Y - 2.4, z0), m["blk"], 0))
    return out


def bay(m, name, x0, x1, tab, slot, z0=27.6, z1=147.5):
    """Cover of one bay with its lever, the track below it and the bright end of the spring."""
    p = panel(name, [(x1, z0), (x1, z1), (x0, z1), (x0, z0)], m)
    geo.cut(p, [hole(slot[0], slot[1], slot[2], 131)], m["blk2"])
    out = [p, geo.box(name + "_back", (slot[1] - slot[0], 0.8, 131 - slot[2]), ((slot[0] + slot[1]) / 2, Y - 2.9, slot[2]), m["blk2"], 0)]
    out += lever(m, *tab, 121, (slot[0] + 0.4, slot[1] - 0.6, slot[2] + 3))
    out.append(geo.box("springend", (slot[1] - slot[0] + 1.4, 1.0, 2.6), ((slot[0] + slot[1]) / 2, Y - 0.6, slot[2] - 0.6), m["cool"], 0.3, 1))
    return out


def bays(m, arts):
    """(disk sled, second bay's cover, AV module's rear plate), from the module towards the AV side."""
    disk = bay(m, "disk_plate", -31.0, -0.6, (-0.4, -10.6), (-6.4, -1.2, 64))
    disk.append(icon(m, arts, "r_disk", -15.6, 44.6, 6.5))
    second = bay(m, "bay2_plate", -64.2, -31.8, (-31.7, -43.0), (-40.0, -32.2, 30))
    second.append(geo.cylinder("bay2_hole", 2.3, Y - 1, Y + 0.08, "y", m["void"], (-50.7, 115.7), 18))
    av = bay(m, "av_plate", -96.4, -65.0, (-64.6, -76.0), (-71.6, -65.3, 64))
    geo.cut(av[0], [hole(-86.3, -76.1, 82.5, 126.9), geo.cylinder("c", 6.0, Y - 6, Y + 5, "y", None, (-84.4, 60.7), 28)], m["blk2"])
    av.append(geo.box("camplate", (10.6, 1, 44.8), (-81.2, Y - 2.0, 82.3), m["zinc"], 0))
    s = upright(ribbon(m, arts, "cam68", 28.6, 4.2, Y - 3.6, 4.4), -81.2, 104.7)
    av += s
    av += ports.jack(m, -84.4, 60.7, Y - 3.4, 3.1, 1.75, 2.6, "steel")
    av.append(geo.cylinder("jackfloor", 6.4, Y - 4.6, Y - 3.2, "y", m["blk2"], (-84.4, 60.7), 24))
    av += [icon(m, arts, "r_cam", -72.9, 104.3, 5.0), icon(m, arts, "r_phones", -74.0, 60.0, 4.2)]
    return disk, second, av


def lock_bar(m, arts):
    out = [geo.box("lockbar", (97.4, 2, 16), (-48.0, Y - 1.4, 10.6), m["blk"], 0.4, 1)]
    out.append(geo.prism("lockplate", geo.rrect(15.2, 12.6, 6.2, 7, -43.4, 21.0), "y", Y - 1, Y + 1.0, m["lockpl"], 0.5, 2))
    out.append(geo.box("lockslot", (7.0, 0.6, 3.0), (-43.8, Y + 0.85, 19.4), m["void"], 0))
    out.append(mark({"decal": m["sheet"]}, arts, "barcode", 8.7, (-75.2, Y - 0.3, 20.4), (-1, 0, 0), (0, 0, 1)))
    return out


# --- power supply ---

PX0, PX1, PZ0, PZ1 = -80.6, 31.6, 146.2, 242.2
IX, IZ = -64.6, 168.4  # mains inlet
GX, GW, SAG = -11.8, 38.4, 7.6


def insert_y(x, z=PZ1):
    """Plan of the insert: a barrel over the louvres that runs out flat beside them. It leans 1.5 mm out towards its foot."""
    t = (x - GX) / GW
    y = 121.0 + (SAG * (1 - t * t) if abs(t) < 1 else 0.0) + (0.0 if x > GX else -1.2 * max(0, -t - 1) ** 2 * 0.6)
    return y + 1.5 * (PZ1 - z) / (PZ1 - PZ0)


def bowed(name, xs, z0, z1, mat, front=0.0, thick=2.5):
    rows = []
    for z in (z0, z1):
        a = [geo.Vector((x, insert_y(x, z) + front, z)) for x in xs]
        rows.append(a + [geo.Vector((v.x, v.y - thick, z)) for v in reversed(a)])
    ob = geo.loft(name, rows, mat)
    geo.shade(ob, math.radians(35))
    return ob


def xspan(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def supply(m, arts):
    g0, g1 = -50.2, 26.8
    body = bowed("psu_front", [*xspan(PX0, g0, 4), *xspan(g0, g1, 18)[1:], PX1], PZ0, PZ1, m["blue"])
    geo.cut(body, [geo.box("c", (g1 - g0, 40, 80.3), ((g0 + g1) / 2, 122, 149.4), None, 0)])
    geo.cut(body, [geo.box("c", (19.8, 40, 20.8), (-64.0, 122, 159.6), None, 0)])
    out = [body]
    pitch = 80.3 / 11
    for i in range(1, 11):  # louvres, each a flat strip that slopes down to the rear
        z = 149.4 + pitch * i - 0.4
        strip = bowed("louvre", xspan(g0, g1, 8), z, z + 1.7, m["blue"], 1.6, 5.4)
        for v in strip.data.vertices:
            if v.co.y > insert_y(v.co.x, v.co.z) - 1:
                v.co.z -= 1.0
        out.append(strip)
    for x in (9.0, -29.6):
        out.append(geo.box("louvrerib", (1.8, 3.0, 80), (x, insert_y(x) - 5.6, 149.5), m["blue"], 0))
    # latch in the top edge
    for x in (-5.8, -23.0):
        out.append(geo.box("latchgap", (0.9, 1.4, 6.0), (x, insert_y(x) - 0.35, 236.4), m["void"], 0))
    out.append(geo.prism("latchtab", geo.rrect(16.0, 5.6, [2.6, 0.5, 0.5, 2.6], 4, -14.4, 239.4), "y", 124.0, 130.6, m["blue"], 0.8, 2))
    out.append(geo.box("latchrib", (2.2, 1.0, 3.4), (-14.4, 129.6, 233.6), m["blue"], 0.3, 1))
    # the mains inlet stands on its side at the bottom of a blue hollow whose floor and cheeks slope open towards the viewer
    o = [(IX + 8.6, IZ + 11.6), (IX - 8.6, IZ + 11.6), (IX - 8.6, IZ - 11.6), (IX + 8.6, IZ - 11.6)]
    w = [(-51.2, 180.9), (-77.4, 180.9), (-77.4, 152.8), (-51.2, 152.8)]
    yo = insert_y(IX, IZ)
    geo.cut(body, [geo.prism("c", w, "y", yo - 6, yo + 6, None)])
    rim = [geo.Vector((a, insert_y(a, b) + 0.04, b)) for a, b in w]
    out.append(facing(geo.loft("inletscoop", [rim, [geo.Vector((p.x * 0.93 + a * 0.07, p.y - 0.4, p.z * 0.93 + b * 0.07)) for p, (a, b) in zip(rim, o, strict=True)], geo.xz(o, yo - 5)], m["blue"], False, False)))
    out += inlet(m, IX, IZ, yo - 5.0)
    out.append(on_insert(m, arts, "rate", -65.6, 190.6, 14.2))
    return out


def inlet(m, x, z, y):
    """Mains inlet on its side: its two cut corners and the earth blade towards the louvres, live and neutral above each other."""
    rim = ports.rounded([(-8.5, 11.5), (-8.5, -11.5), (3.6, -11.5), (8.5, -6.4), (8.5, 6.4), (3.6, 11.5)], 1.2, 2)
    inn = [(a * 0.86, b * 0.88) for a, b in rim]
    out = [ports.turned("inletrim", [(rim, y - 1), (rim, y + 1.2), (inn, y + 1.2), (inn, y - 3.4)], m["dark"], x, z)]
    out.append(geo.box("inlet", (17.4, 1.5, 23.4), (x, y - 1.0, z - 11.7), m["black"], 0))
    out.append(ports.plate("inletfloor", inn, x, z, y - 0.2, m["void"]))
    for dx, dz in ((-2.6, 7.0), (-2.6, -7.0), (1.8, 0)):
        out.append(geo.box("blade", (4.6, 5.0, 1.9), (x + dx, y + 2.0, z + dz - 0.95), m["steel"], 0.4, 1))
    return out


def on_insert(m, arts, name, x, z, h):
    rect, asp = arts[name]
    return geo.wrap_decal("d_" + name, lambda u, v: (x - u * h * asp, insert_y(x - u * h * asp, z + v * h) + 0.12, z + v * h), m["decal"], rect, 6, 1)


def supply_metal(m):
    """The supply's own sheet metal behind the louvres, with its rows of slots."""
    out = [geo.box("fill_psu", (110, 1, 92), (-24.5, 112.4, 148.4), m["void"], 0)]
    for i in range(11):
        for a, b in ((24.5, 11), (7, -27.4), (-31.6, -46)):
            out.append(geo.box("fill_psuslat", (a - b, 1, 3.0), ((a + b) / 2, 113.4, 150.0 + 7.3 * i), m["zinc"], 0))
    return out


# --- sockets on the side ---


def side_signs(m, arts, on):
    """Signs pressed in the blue round the sockets: the four kinds on the lip below, IN and OUT behind, the jacks in front."""
    out = [on_side(m, arts, "s_" + n, y, z, h, on, w) for n, y, z, h, w in
           (("svid", 85.4, 66.4, 6.6, 1.25), ("cam", 71.8, 66.3, 6.6, 1.25), ("L", 58.2, 65.9, 8.6, 1.15), ("R", 43.9, 65.2, 8.6, 1.15), ("in", 98.6, 93.4, 2.6, 1),
            ("out", 98.4, 80.6, 2.6, 1), ("mic", 12.8, 89.9, 5.4, 0.8), ("phones", 12.8, 77.6, 5.4, 1.2))]
    return out  # fmt: skip


def side_sockets(m, arts):
    """Plate of the AV module seen in the skin's scoop; built facing the rear, then turned to the side."""
    ax = case.AV_X
    plate = geo.prism("av_side", [(y + (y - 57) * 0.02, z + (z - 86) * 0.03) for y, z in case.SIDE], "x", ax - 0.4, ax + 1.6, m["blk"])
    out = []
    for y, tone in ((71.7, "yellow"), (57.6, "white"), (43.6, "red")):
        for z in (93.5, 80.5):
            out += rca(m, y, z, tone)
    for o in out:  # their mouths lie level with the plate, each in its own round hole
        if not o.name.startswith("rcawell"):
            geo.move(o, (0, -6.9, 0))
    geo.cut(plate, [geo.prism("c", geo.rrect(14.4, 30.0, 6.4, 6, 86.4, 89.6), "x", ax - 5, ax + 5, None)])
    first = len(out)
    out.append(geo.loft("svwell", [geo.xz(geo.rrect(14.4, 30.0, 6.4, 6, 86.4, 89.6), q) for q in (0.0, -8.5)], m["blk2"], False, True))
    for z in (93.5, 80.5):
        s = [(ports.circle(4.7, 20), 0), (ports.circle(4.7, 20), 1.2), (ports.circle(3.9, 20), 1.6), (ports.circle(2.0, 20), 1.4), (ports.circle(2.0, 20), -1)]
        out += [ports.turned("minijack", s, m["black"], 29.5, z), ports.plate("jhole", ports.circle(2.0, 14), 29.5, z, -0.6, m["void"])]
        out.append(ports.plate("jring", ports.circle(5.4, 22), 29.5, z, 0.08, m["blk2"]))
    sv = geo.prism("svbridge", geo.rrect(11.8, 27.0, 4.8, 6, 86.0, 89.6), "y", -0.5, 0.7, m["steel"])
    geo.cut(sv, [geo.cylinder("c", 4.35, -5, 5, "y", None, (85.4, z), 20) for z in (95.9, 83.1)])
    out.append(sv)
    for z in (95.9, 83.1):
        out += ports.minidin(m, arts, 85.4, z, 0.8, "svideo", r=4.3, ln=0.0)
    for o in out[first + 1 + 6 :]:  # the S-video pair lies at the bottom of its hollow
        geo.move(o, (0, -4.8, 0))
    for o in out:
        geo.move(o, (ax - 0.4, 0, 0), (0, 0, 90))
    return [plate, *out]


def on_side(m, arts, name, y, z, h, on, w=1.0):
    rect, asp = arts[name]
    asp *= w
    return geo.wrap_decal("d_" + name, lambda u, v: (on.left(y - u * h * asp, z + v * h) - 0.14, y - u * h * asp, z + v * h), m["decal"], rect, 5, 6)


def rca(m, x, z, tone):
    """Phono socket: bright turned shell, coloured ring, its own round hollow in the plate."""
    c = ports.circle
    out = [ports.plate("rcawell", c(6.3, 20), x, z, 0.06, m["void"])]
    s = [(c(4.15, 18), 1.8), (c(4.15, 18), 7.4), (c(3.8, 18), 7.8), (c(3.1, 18), 7.8), (c(3.1, 18), 7.0)]
    out.append(ports.turned("rcashell", s, m["steel"], x, z))
    out.append(ports.turned("rcaring", [(c(3.2, 20), 7.2), (c(1.7, 20), 7.2), (c(1.5, 20), 5.5)], m[tone], x, z))
    out.append(ports.plate("rcahole", c(1.6, 14), x, z, 5.6, m["void"]))
    return out
