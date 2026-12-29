"""What stands between the boards of the NeXTcube: cage, optical drive, hard disk, supply, their ribbons, the fan, and the
insides of shell and rear cover. Machine frame, places in `nextcube_layout`; what no photograph shows is plain."""

import math

import geo
import indy_boards as ib
from machines import nextcube_case as case, nextcube_layout as lay
from machines.lisa_boards import smooth

V = geo.Vector


def picture(k, rect, corners):
    """Picture on the four corners: lower left, lower right, upper right, upper left as one reads it."""
    k.quad(corners, rect)


def bare(ob, m, test):
    """Faces that pass `test` lose their paint: the casting is plain magnesium inside."""
    me = ob.data
    me.materials.append(m["bare"])
    k = len(me.materials) - 1
    for f in me.polygons:
        if test(f):
            f.material_index = k


def shell(m, arts, old):
    """The closed machine's shell with its inside: ribs of the casting, slotted black guides, screw bosses."""
    mid = V((0, 150, case.MID))
    for o in old:
        if o.name.split(".")[0] == "shell":
            bare(o, m, lambda f: f.normal.dot(mid - f.center) > 0 and 4.6 < f.center.y < 303 and max(abs(f.center.x), abs(f.center.z - case.MID)) < 148.3)
    out, b = [*old], m["bare"]
    for s in (-1, 1):  # ribs on the side walls
        for z in (70, 152, 236):
            out.append(geo.box("cast", (1.6, 270, 2.4), (s * 140.9, 160, z), b, 0))
        for y in (60, 150, 240):
            out.append(geo.box("cast", (1.6, 2.4, 274), (s * 140.9, y, 17), b, 0))
    k = ib.loose(arts)
    for px, py in case.SCREWS:  # bosses of the four cover screws
        x, z = case.rx(px), case.rz(py)
        up = z > 150
        k.box(12, 14, 10, "cast", x, 290.5, z - 5 + (2 if up else -2), floor=True)
    for x, face in zip(lay.PLACES, (None, lay.CPU_FACE, lay.ND_FACE, None), strict=True):
        w = 21 if face is None else 25
        c = x + (0 if face is None else 3)
        for z, th, up in ((15.5, 2.6, 1), (292.4, 1.0, -1)):
            k.box(w, 252, th, "guide", c, 146, z, floor=True)
            for i in range(24):  # air slots
                k.box(w * 0.62, 3.6, 0.1, "black", c, 34 + i * 9.6, z + (th + 0.02 if up > 0 else -0.12), floor=True)
            if face is not None:  # the groove that holds the edge of the board
                for d in (-3.4, 1.5):
                    k.box(1.6, 252, 4.6 if up > 0 else 2.2, "guide", face + d, 146, 18.0 if up > 0 else 290.3, floor=True)
    k.box(120, 60, 0.6, "cast", 0, 60, 15.5)  # grille in the floor, under the supply
    for i in range(20):
        for y in (45, 75):
            k.box(2.6, 22, 0.1, "black", -52 + i * 5.5, y, 16.1)
    return [*out, k.make("bits", m["print"])]


def cover(m, arts, old):
    """Rear cover: bare inside, ribs beside the four openings, rim round the fan."""
    for o in old:
        if o.name.split(".")[0] == "cover":
            bare(o, m, lambda f: f.normal.y < -0.5 and f.center.y < 299)
    out, b, y = [*old], m["bare"], case.S - 0.6 - case.COVER
    for a, c in case.SLOTS:
        for px in (a - 4, c + 4):
            out.append(geo.box("cast", (1.6, 3.6, 262), (case.rx(px), y - 1.8, 24), b, 0))
    x, z, side, _ = lay.FAN
    out.append(geo.box("cast", (side + 14, 3, 2), (x, y - 1.5, z - side / 2 - 6), b, 0))
    k = ib.loose(arts)
    for a, c in (case.SLOTS[0], case.SLOTS[3]):  # the blank strips are bright sheet on this side
        k.box(23, 0.5, 268.4, "steel", case.rx((a + c) / 2), case.STRIP - 1.6, case.rz(748) - 134.2, floor=True)
    for z in (22, 280):
        for x in (case.rx(107), case.rx(1397)):
            k.box(14, 0.8, 8, "steel", x, y - 0.6, z, floor=True)
    return [*out, k.make("bits", m["print"])]


def fan(m, arts):
    """120 mm fan with its finger guard towards the drives; it draws the air through the whole machine."""
    x, z, side, t = lay.FAN
    y1 = case.S - 0.6 - case.COVER - 0.4
    y0 = y1 - t
    frame = geo.prism("frame", geo.rrect(side, side, 5, 3, x, z), "y", y0, y1, m["print"])
    geo.cut(frame, [geo.cylinder("s", 56.5, y0 - 1, y1 + 1, "y", None, (x, z), 48)], m["print"])
    ib.swatch(frame, arts["fan"])
    k = ib.loose(arts)
    k.at(x, y0, z)
    k.tube([(26, 5), (26, t - 4), (24, t - 2.5)], "fanhub", "y", 28)
    k.tube([(22, 0.6), (22, 4.8)], "black", "y", 28)
    k.tube([(19, 0.45), (19, 0.6)], "alloy", "y", 24)
    for r in (27, 32, 37, 42, 47, 52):  # rings of the guard
        ring = [(r * math.cos(math.pi * i / 16), 1.2, r * math.sin(math.pi * i / 16)) for i in range(33)]
        k.wire(ring, 0.7, "black", 4)
    for i in range(8):
        c, s = math.cos(math.pi * i / 4 + 0.39), math.sin(math.pi * i / 4 + 0.39)
        k.wire([(20 * c, 2, 20 * s), (57 * c, 2, 57 * s)], 1.0, "black", 4)
    for i in range(7):
        a0, rows = 2 * math.pi * i / 7, []
        for r, lean, sweep in ((25, 0.38, 0.0), (36, 0.35, -0.08), (47, 0.32, -0.16), (55, 0.30, -0.24)):
            rows.append([(r * math.cos(a0 + sweep + u * lean), 12 + u * 6.4, r * math.sin(a0 + sweep + u * lean)) for u in (-1, 0, 1)])
        for off, flip in ((0.6, True), (-0.6, False)):
            n = k._add([(p[0], p[1] + off, p[2]) for row in rows for p in row])
            for j in range(3):
                for u in range(2):
                    q = [n + 3 * j + u, n + 3 * j + 3 + u, n + 3 * j + 4 + u, n + 3 * j + 1 + u]
                    k.poly(q[::-1] if flip else q, "fan")
    h = side / 2 - 7
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(x + sx * h, y0, z + sz * h, rx=90)
            k.tube([(3.4, 0), (3.4, 0.6), (2.2, 1.6)], "silver", n=12)
    k.at()
    k.box(9, 12, 7, "black", x + 40, y0 + 13, z - side / 2 - 7, floor=True)  # its two-way inlet
    return [frame, k.make("bits", m["print"])]


def cage(m, arts):
    """Bright sheet cage over the supply: two walls, a roof and the shelves of the drives."""
    x0, x1, y0, y1, z0, z1 = lay.CAGE
    out, t, back = [], lay.SHEET, 246.0
    for x in (x0 + t / 2, x1 - t / 2):
        out.append(geo.box("wall", (t, back - y0, z1 - z0 - 4), (x, (y0 + back) / 2, z0 + 4), m["zinc"], 0))
        s = 1 if x > 0 else -1
        for y in (70, 150, 200):  # pressed ribs
            out.append(geo.box("rib", (0.8, 5, 170), (x + s * 0.9, y, 116), m["zinc"], 0.3, 1))
    out.append(geo.box("roof", (x1 - x0, y1 - y0, t), (0, (y0 + y1) / 2, z1 - t), m["zinc"], 0))
    out.append(geo.box("lip", (x1 - x0, t, 3), (0, y1 - t / 2, z1 - 3), m["zinc"], 0))
    for z in (lay.OPTICAL[4] - 3.4, lay.DISK[4] - 3.4):
        for s in (-1, 1):  # rails the drives lie on
            out.append(geo.box("shelf", (9, back - y0 - 6, t), (s * 68, (y0 + back) / 2, z), m["zinc"], 0))
    k = ib.loose(arts)
    for s in (-1, 1):
        for z in (lay.OPTICAL[4] + 22, lay.DISK[4] + 22):
            for y in (92, 172):
                k.at(s * 74, y, z, ry=90 * s)
                k.tube([(3.4, 0), (3.4, 0.6), (2.2, 1.4)], "silver", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


def optical(m, arts, mouth):
    """5.25-inch magneto-optical drive, full height. `mouth`: slot and dust flap the closed machine shows."""
    x0, x1, y0, y1, z0, z1 = lay.OPTICAL
    w, d, cy = x1 - x0, y1 - y0, (y0 + y1) / 2
    box = geo.box("optical", (w, d, z1 - z0), (0, cy, z0), m["zinc"], 0.8, 1)
    hw, t, b = case.OPT
    geo.cut(box, [geo.box("s", (2 * hw + 3, 80, t - b + 0.4), (0, y0 + 2, b - 1.0), None, 0)], m["zinc"])
    k = ib.loose(arts)
    for s, z in ((-1, z0 + 0.2), (1, t + 2.4)):  # black front, above and below the slot
        k.box(w, 1.6, (b - 2.2 - z0) if s < 0 else (z1 - t - 2.8), "black", 0, y0 - 0.9, z, floor=True)
    # rear end as the photograph shows it: a board behind a sheet with openings, four pale strips, bar code
    y = y1 + 0.1
    k.box(w - 6, 0.6, 12, "black", 0, y, z1 - 14, floor=True)
    k.box(30, 3, 9, "green", 48, y + 1, z1 - 13, floor=True)
    for i in range(3):
        k.box(3, 1, 13, "cream", 44 - i * 6, y, z0 + 34, floor=True)
    k.box(18, 0.8, 11, "green", 18, y, z0 + 35, floor=True)
    for i in range(6):
        k.box(1.6, 0.4, 16, "black", -30 - i * 5, y, z0 + 44, floor=True)
    k.box(27, 0.3, 9, "paper", -42, y, z0 + 8, floor=True)
    for i in range(9):
        k.box(1.0 + (i * 7 % 3) * 0.5, 0.2, 5, "black", -52 + i * 2.5, y + 0.2, z0 + 10, floor=True)
    k.box(58, 7, 9, "header", 10, y1 + 3, z0 + 4, floor=True)  # socket and plug of the ribbon
    k.box(24, 8, 8, "white", 54, y1 + 3.4, z0 + 4, floor=True)
    for x in (-60, 62):
        k.at(x, y1, z0 + 20, rx=-90)
        k.tube([(3, 0), (3, 0.6), (1.8, 1.4)], "silver", n=12)
    k.at()
    return [box, *mouth, k.make("bits", m["print"])]


def disk(m, arts):
    """Seagate ST41200N: 5.25 inches, full height, black casting; its electronics close the rear end."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    w, cy = x1 - x0, (y0 + y1) / 2
    d = y1 - y0
    out = []
    for name, za, zb, cw, cd, r in (("hda", z0 + 16, z1 - 7, w - 14, d - 8, 9), ("hdalid", z1 - 7, z1, w - 6, d - 4, 12)):
        out.append(ib.swatch(geo.prism(name, geo.rrect(cw, cd, r, 3, 0, cy), "z", za, zb, m["print"], 0.8, 1), arts["hddblack"]))
    k = ib.loose(arts)
    k.box(w, d - 8, 15, "hddblack", 0, cy, z0 + 1, floor=True)  # frame with the electronics underneath
    for s in (-1, 1):
        k.box(2, d - 30, 34, "hddblack", s * (w / 2 - 1), cy, z0 + 1, floor=True)
    # front plate with its deep V
    q = [(-w / 2, 0), (w / 2, 0), (w / 2, 56), (w / 2 - 14, 60), (18, 26), (-18, 26), (-w / 2 + 14, 60), (-w / 2, 56)]
    out.append(ib.swatch(geo.prism("vplate", [(x, z0 + z) for x, z in q], "y", y0 - 1, y0 + 1, m["print"]), arts["hddblack"]))
    z = z1 + 0.08
    picture(k, "disk", [(-52, y0 + 12, z), (44, y0 + 12, z), (44, y0 + 67, z), (-52, y0 + 67, z)])
    r = k.rects["seal"][0]
    for x, y in ((-28, cy + 8), (20, cy + 4), (-44, cy + 34), (40, cy + 40), (-4, cy + 46)):
        ring = [(math.cos(math.radians(22.5 * i)) / 2, math.sin(math.radians(22.5 * i)) / 2) for i in range(16)]
        n = k._add([(x + 17 * c, y + 17 * s, z) for c, s in ring])
        k.poly(list(range(n, n + 16)), [(r[0] + (0.5 + c) * (r[2] - r[0]), r[1] + (0.5 + s) * (r[3] - r[1])) for c, s in ring])
    for x in (-60, 0, 60):
        for y in (y0 + 7, y1 - 9):
            ib.screw(k, x, y, z1 - 0.2, 3.2, 1.4)
    y = y1 + 0.4
    k.box(140, 1.6, 48, "green", 0, y, z0 + 26, floor=True)
    picture(k, "controller", [(70, y + 0.86, z0 + 26), (-70, y + 0.86, z0 + 26), (-70, y + 0.86, z0 + 74), (70, y + 0.86, z0 + 74)])
    k.box(70, 8, 8, "header", 10, y1 + 2, z0 + 4, floor=True)
    k.box(24, 8, 8, "white", -44, y1 + 2, z0 + 5, floor=True)
    return [*out, k.make("bits", m["print"])]


def twist(k, name, path, a0, a1, width):
    """Flat cable whose wires lie along `a0` at its start and along `a1` at its end."""
    pts = smooth([V(p) for p in path], 6)
    (u0, v0, u1, v1), n = k.rects[name][0], len(pts) - 1
    sides = [(V(a0).lerp(V(a1), min(max(i / n * 1.5 - 0.25, 0), 1))).normalized() * width / 2 for i in range(n + 1)]
    for i in range(n):
        p, q, a, b = pts[i], pts[i + 1], sides[i], sides[i + 1]
        lift = (q - p).cross(a).normalized() * 0.4
        for s in (1, -1):
            c = [p - a + lift * s, p + a + lift * s, q + b + lift * s, q - b + lift * s]
            uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            if s > 0:
                c, uv = c[::-1], uv[::-1]
            j = k._add(c)
            k.poly([j, j + 1, j + 2, j + 3], uv)


def ribbon(m, arts, which):
    """SCSI ribbon of the disk (grey) or the ribbon of the optical drive (black), each up to its header on the 040 board."""
    k = ib.loose(arts)
    px, py, n = lay.HEADERS[2 if which == "disk" else 0]
    y, z, ln = lay.FRONT + px, lay.TOP - py, n * 2.54 + 4
    top = lay.CPU_FACE + 2.4
    k.box(11.6, 5.6, ln, "header", top + 5.8, y, z - ln / 2, floor=True)
    end = (top + 11.4, y, z)
    if which == "disk":
        path = [(10, lay.DISK[3] + 6, lay.DISK[4] + 7), (8, 258, 208), (-8, 266, 188), (-46, 266, 168), end]
        twist(k, "ribbon_grey", path, (1, 0, 0), (0, 0, 1), 62)
    else:
        path = [(10, lay.OPTICAL[3] + 7, lay.OPTICAL[4] + 8), (4, 230, 134), (-34, 242, 152), (-62, 249, 204), (-67, 254, 240), end]
        twist(k, "ribbon_black", path, (1, 0, 0), (0, 0, 1), 50)
    return [k.make("bits", m["print"])]


def supply(m, arts, inlet):
    """Sony's supply in bright sheet: holes over its rear end, plate, inlet, and the coiled lead of the fan."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    w, d = x1 - x0, y1 - y0
    box = geo.box("supply", (w, d, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["zinc"], 0.8, 1)
    ix, iz = case.rx(753.5), case.rz(1298.5)
    geo.cut(box, [geo.box("s", (35, 30, 26), (ix, y1, iz - 13), None, 0)], m["zinc"])
    k = ib.loose(arts)
    z = z1 + 0.06
    picture(k, "perforated", [(x1, y1 - 1, z), (x0, y1 - 1, z), (x0, y1 - 79, z), (x1, y1 - 79, z)])
    y = y1 + 0.06
    picture(k, "supply", [(44, y, z1 - 44), (-40, y, z1 - 44), (-40, y, z1 - 6), (44, y, z1 - 6)])
    k.box(w - 10, 1.2, 7, "steel", 0, y1 + 0.2, z0 - 3, floor=True)
    for x in (-58, -34, 40, 60):
        k.at(x, y1 + 0.8, z0 + 1, rx=-90)
        k.tube([(2.8, 0), (2.8, 0.5), (1.8, 1.2)], "silver", n=12)
    k.at()
    for i in range(8):  # air holes in the front end
        for j in range(4):
            k.box(9, 0.2, 9, "black", -56 + i * 16, y0 - 0.06, z0 + 32 + j * 13, floor=True)
    k.box(76, y0 - lay.BACK_Y - 6, 9, "white", 0, (y0 + lay.BACK_Y + 6) / 2, lay.BACK[2] + 4, floor=True)  # plug into the backplane
    return [box, k.make("bits", m["print"]), *inlet]


def fan_lead(m, arts):
    """The fan's coiled lead lies on the supply, its plug at the fan."""
    z1, k = lay.PSU[5], ib.loose(arts)
    r, a, b = 5.0, V((58, 279, z1 + 7.8)), V((-30, 279, z1 + 7.8))
    turns = 11
    pts = [(66, 284, z1 + 1), (64, 281, z1 + 4)]
    for i in range(turns * 8 + 1):
        p, q = a.lerp(b, i / (turns * 8)), math.pi * i / 4
        pts.append((p.x, p.y + r * math.cos(q), p.z + r * math.sin(q)))
    pts += [(-38, 279, z1 + 6), (-46, 277, z1 + 9), (-50, 277, z1 + 18)]
    lead = geo.tube("lead", pts, 1.7, m["print"], 5, 2)
    ib.swatch(lead, arts["black"])
    k.box(9, 8, 14, "black", -50, 277, z1 + 17, floor=True)
    return [lead, k.make("bits", m["print"])]
