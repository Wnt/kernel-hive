"""Inside the Amiga 3000 round its boards: pan, drive shelf, power supply, disk drives, plugs. Frame as in a3000_unit.py.

SCALED     outlines of shelf, supply and drives from photographs of opened machines, against the 368 mm of the case.
ESTIMATED  heights of the sheet edges, depth of the pressed fields, everything marked ESTIMATE below.
"""

import geo

from machines import a3000_layout as lay
from machines import a3000_rear as rear
from machines import a3000_unit as unit

ZS = 46.6  # upper face of the shelf
WX = -36.6  # wall of the shelf beside the slot board
PSU = (67.2, 172.8, 206.0, 383.9, 47.0, 110.4)  # x, y, z
HDD = (-34.6, 67.0, 214.0, 360.0, 51.0, 92.4)
FD = (unit.u(203.1), unit.u(305.3))  # middles of the two disk drives
FY = (16.6, 163.0)
FZ = (52.6, 82.6)
# opening over the processor side of the board: power leads and ribbon cables pass through it
GAP = [(-34.8, 243), (38, 243), (70, 214), (70, 190), (-34.8, 190)]
HATCH = (-34.8, 36.0, 318.0, 362.0)


FRONT = 31.2  # plate in front of the main board


def plan(name, pts, z, th, mat):
    return geo.prism(name, pts, "z", z, z + th, mat)


def hole(x0, x1, y0, y1, z0=0.0, z1=200.0):
    return geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def pan(m, kit):
    """Low sides, the tall front plate with the card guides, spacers, and the sheet of insulating board. ESTIMATE: right part of the front edge."""
    g, w = m["sheet"], unit.WALL
    p0, p1 = unit.PORTS
    out = [geo.box("side", (1, unit.REAR - 35, 32), (-w + 0.5, (unit.REAR + 35) / 2, 4.0), g, 0)]
    wall = [
        (35, 4.0),
        (unit.REAR, 4.0),
        (unit.REAR, 36),
        (p1 + 1.4, 36),
        (p1 + 1.4, 6.4),
        (p0 - 28, 6.4),
        (p0 - 28, 36),
        (35, 36),
    ]
    out.append(geo.prism("side", wall, "x", w - 1, w, g))
    plate = geo.box("plate", (w + WX - 3, 1, 100), ((-w + WX - 3) / 2, FRONT, 4.0), g, 0)
    geo.cut(plate, [geo.box("c", (12, 9, 26), (-142 + i * 30.6, FRONT, 52), None, 0) for i in (0, 1)], g)
    out.append(plate)
    out.append(geo.box("edge", (w - WX + 2, 1, 2.6), ((w + WX - 2) / 2, FRONT, 4.0), g, 0))
    fish = [(-w + 2, 37), (w - 2, 37), (w - 2, unit.REAR - 1), (-w + 2, unit.REAR - 1)]
    out.append(plan("fish", fish, 4.3, 0.5, m["fish"]))
    fold = [
        (-138, 62),
        (-62, 47),
        (-48, 60),
        (-44, 366),
        (-88, 368),
        (-100, 350),
        (-112, 232),
        (-104, 232),
        (-104, 222),
        (-114, 222),
    ]
    out.append(plan("fish", fold, 4.85, 0.5, m["fish"]))  # second layer folded over
    for x, y in lay.HOLES:
        kit.at(x, y, 4.2).tube([(4.6, 0), (4.6, 0.6), (3.0, 0.7), (3.0, 2.7), (2.4, 2.75)], "solder", "z", 14)
    # small board with the two lamps, on the bracket before the plate; ESTIMATE: its width
    kit.at(-138.0, 19.2, 70.0).box(48, 1.6, 12, "phenol", floor=True)
    for x in (-153.0, -122.8):
        kit.at(x, 21.6, 73.4).box(6, 4.4, 6, "white", floor=True)
    return out


def guides(kit):
    """Four slotted plastic guides behind the front plate, one for the front edge of each card. ESTIMATE: their pins."""
    for z in rear.ROWS:
        for dz in (-2.6, 1.0):
            kit.at(-102, 40.8, z + dz).box(96, 11.2, 1.6, "ivory", floor=True)
        kit.at(-102, 33.6, z - 3.2).box(98, 3.6, 7.0, "ivory", floor=True)
        for s in (-1, 1):
            kit.at(-102 + s * 45, 38.6, z - 4.0).box(6, 10.8, 8.6, "ivory", floor=True)


def shelf(m, kit):
    """Bent sheet that carries supply and drives over the main board: openings, side wall, folded edges."""
    g = m["sheet"]
    pts = [(WX, 36.4), (173.4, 36.4), (173.4, 383.2), (WX + 6, 383.2), (WX + 6, 367.6), (WX, 367.6)]
    ob = plan("shelf", pts, ZS - 1, 1.0, g)
    a, b, c, d = HATCH
    cuts = [geo.prism("c", GAP[::-1], "z", 0, 90, None), hole(a, b, c, d), hole(65.4, 152.6, 343, 390)]
    for px, py in (
        (190, 893),
        (190, 995),
        (492, 862),
        (549, 832),
        (549, 893),
        (553, 995),
        (603, 862),
        (549, 733),
    ):  # read off one photograph
        x, y = (1025 - py) / 1.64 + WX, 385 - (px - 62) / 1.64
        if y > 52:
            cuts.append(hole(x - 7.2, x + 7.2, y - 7.2, y + 7.2))
    for x, y in ((150, 122), (150, 60), (-24, 122), (-24, 56)):
        cuts.append(geo.prism("c", geo.rrect(8, 18, 3.9, 4, x, y), "z", 0, 90, None))
    geo.cut(ob, cuts, g)
    out = [ob]
    wall = [(36.4, ZS - 1), (367.6, ZS - 1), (367.6, 106), (352, 106), (352, 99), (80, 99), (80, 106), (36.4, 106)]
    out.append(geo.prism("wall", wall, "x", WX, WX + 0.9, g))
    out.append(geo.box("rim", (0.9, 343, 11), (173.4 + 0.45, 36.4 + 171.5, ZS - 1), g, 0))
    front = geo.box("lip", (173.4 - WX, 0.9, 31), ((173.4 + WX) / 2, 36.85, 15.6), g, 0)
    geo.cut(front, [geo.box("c", (70, 8, 18), (72, 36.8, 12), None, 0)], g)
    out.append(front)
    for y0, y1, x0, x1 in (
        (190, 243, WX + 1, WX + 5),
        (183.5, 189.5, WX + 6, 58),
        (c, d, b + 0.6, b + 5),
    ):  # foam strips at the openings
        kit.at((x0 + x1) / 2, (y0 + y1) / 2, ZS).box(x1 - x0, y1 - y0, 1.8, "foam")
    # brackets the hard disk stands on
    for x in (HDD[0] + 6, HDD[1] - 6):
        kit.at(x, (HDD[2] + HDD[3]) / 2, ZS).box(9, 128, HDD[4] - ZS - 0.15, "gilt")
    # white clip for the upper edge of the slot board
    kit.at(WX - 1.2, 357, 98).box(4.6, 5, 9.6, "white", floor=True)
    for x in (30, 118):
        kit.at(x, 35.9, 38, 0, 0, 90).screw(3.0, 0, 1.8)
    return out


def supply(m, kit, plates):
    """135 W supply: folded box, drawn ventilation holes, label, push switch, leads through a black grommet."""
    x0, x1, y0, y1, z0, z1 = PSU
    g = m["sheet"]
    box = geo.box("body", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), g, 0.8, 2)
    fx = rear.X(rear.FAN[0])
    well = [
        geo.cylinder("c", 37.6, y1 - 24, y1 + 5, "y", None, (fx, rear.FAN[1]), 40),
        geo.box("c", (20.4, 18, 27.4), (rear.X(rear.IEC[0]), y1, rear.IEC[1] - 13.7), None, 0),
    ]
    step = geo.box("body", (81, 25.4, 24), (fx, y1 - 12.7, 28.2), g, 0.6, 1)
    geo.cut(box, [geo.cylinder("c", 37.6, y1 - 24, y1 + 5, "y", None, (fx, rear.FAN[1]), 40), well[1]], m["pit"])
    geo.cut(step, [well[0]], m["pit"])
    out = [box, step, *plates]
    zt = z1 + 0.05
    kit.at((x0 + x1) / 2, 0, 0).label("perftop", 100, 86, 0, y0 + 48, zt)
    kit.label("supply", 60, 67.5, -8, y0 + 132, zt)
    kit.label("supplytag", 50, 6.4, -13, y0 + 170, zt)
    for x, w, n in (((x0 + 14), 22, "perffront"), ((x0 + 66), 34, "perffront")):
        kit.at(x, y0 - 0.05, 0)
        kit.quad([(-w / 2, 0, 88), (w / 2, 0, 88), (w / 2, 0, 105), (-w / 2, 0, 105)], n)
    for x, s in ((x0 - 0.05, -1), (x1 + 0.05, 1)):
        q = [
            (x, y0 + 14 if s > 0 else y0 + 150, 88),
            (x, y0 + 150 if s > 0 else y0 + 14, 88),
            (x, y0 + 150 if s > 0 else y0 + 14, 101.6),
            (x, y0 + 14 if s > 0 else y0 + 150, 101.6),
        ]
        kit.at().quad(q, "perfside")
    kit.at(104.4, y0, 99).tube([(9.8, -5.4), (10.6, -5.0), (10.6, -3.4), (8.6, -3.0), (8.6, 0.2)], "black", "y", 18)
    kit.tube([(7.6, -5.6), (7.6, -5.5)], "cap", "y", 14)
    # push switch: neck, spring, square black cap that the long rod of the front button pushes
    x = unit.u(347.8)
    kit.at(x, y0, 107.4 - 4.2).tube([(3.4, 0), (3.4, -8), (2.6, -8.1), (2.6, -13)][::-1], "steel", "y", 12)
    for i in range(4):
        kit.tube([(4.3, -5.4 - i * 2.0), (4.3, -4.6 - i * 2.0)], "crystal", "y", 12)
    kit.at(x, y0 - 28.5, 107.4 - 13).box(17, 17, 17, "black", floor=True, taper=0.8)
    for s in (-1, 1):
        kit.at(x + s * 7.0, y0, 100, 0, 0, 90).screw(2.2, 0, 1.4)
    for x in (x0 + 8, x1 - 8):  # feet in front, screwed to the shelf
        kit.at(x, y0 - 5, ZS + 0.05).box(15, 11, 0.9, "steel")
        kit.at(x, y0 - 6, ZS + 0.9).screw(3.0, 0, 1.6)
    return out


def hard_disk(m, kit):
    """Quantum ProDrive, 3.5 inch, half height: cast lid with its labels, circuit board below, plugs in front."""
    x0, x1, y0, y1, z0, z1 = HDD
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    out = [
        geo.box("lid", (w, d, 14), (cx, cy, z1 - 14), m["cast"], 1.4, 3),
        geo.box("body", (w - 1.6, d - 2, z1 - z0 - 23), (cx, cy + 1, z0 + 9), m["cast"], 0.8, 2),
    ]
    kit.at(cx, cy, z0 + 5.4).box(w - 1, d - 1, 1.6, "hddpcb", floor=True)
    for x, y, a, b in (
        (-20, 20, 20, 20),
        (16, 10, 14, 14),
        (-24, -30, 26, 9),
        (18, -34, 12, 16),
        (4, 44, 9, 22),
    ):  # parts under it; ESTIMATE: their places
        kit.at(cx + x, cy + y, z0 + 2.4).box(a, b, 3.0, "chip", floor=True)
    for s in (-1, 1):
        kit.at(cx + s * (w / 2 - 3), cy, z0).box(5.6, d - 6, 9.2, "gilt", floor=True)
    kit.at(cx, y0 + 0.2, z0 + 9).box(w - 4, 1.0, 12, "gilt", floor=True)
    zt = z1 + 0.05
    kit.at(cx, cy, 0).label("quantum", 74, 24, 0, 48, zt)
    kit.at(cx - 10, cy - 26, 0, 14).label("seal", 20, 20, 0, 0, zt)
    kit.at(cx + 38, cy - 14, 0).label("seal", 15, 15, 0, 0, zt)
    for x, y in ((-46, 67), (46, 67), (-47, 0), (47, 0), (-46, -67), (46, -67)):
        kit.at(cx + x, cy + y, z1 - 0.2).screw(2.4, 0, 1.3)
    # sockets on the front edge of its board: 50 pins for the ribbon, 4 for power
    kit.at(cx - 11, y0 - 0.4, z0 + 7).box(70, 6, 8.6, "black", floor=True)
    kit.at(cx + 38.4, y0 - 0.6, z0 + 6.6).box(21, 6, 9.4, "white", floor=True)
    kit.at(cx - 11, y0 - 9.6, z0 + 8.2).box(66, 12, 6.2, "socket", floor=True)  # the ribbon's plug stays in
    kit.box(68, 4.4, 9.0, "socket", 0, 4.0, -1.2)
    return out


def floppies(m, kit):
    """Two 880 KB drives (Chinon FB-354) under their pressed covers. ESTIMATE: the bare front behind the computer's own moulding."""
    out = []
    z0, z1 = FZ
    y0, y1 = FY
    for cx in FD:
        c = geo.box("cover", (101.4, y1 - y0, z1 - z0 - 1.6), (cx, (y0 + y1) / 2, z0 + 1.6), m["chinon"], 0.8, 2)
        slot = [
            geo.box("c", (91.4, 74, 12.4), (cx, y0 + 30, 69.6), None, 0),
            geo.box("c", (84, 26, 11), (cx, y1, z0 + 1), None, 0),
        ]
        geo.cut(c, slot, m["pit"])
        out.append(c)
        for x, y, a, b in (
            (-32, 38, 32, 44),
            (32, 38, 32, 44),
            (-32, -14, 32, 50),
            (32, -14, 32, 50),
        ):  # pressed fields: raised by 0.4 mm
            out.append(
                geo.prism(
                    "press",
                    geo.rrect(a, b, 3, 3, cx + x, (y0 + y1) / 2 + y),
                    "z",
                    z1 - 0.1,
                    z1 + 0.35,
                    m["chinon"],
                    0.3,
                    1,
                )
            )
        for x, w in ((-31, 38), (31, 38)):
            out.append(geo.box("tab", (w, 4.4, 1.0), (cx + x, y0 - 2.1, z1 - 1.0), m["chinon"], 0))
        s = cx - 45.5  # left end of the slot
        kit.at(cx, y0 + 30, 69.7).box(88, 70, 1.2, "transistor")
        kit.at(s + 46, y0 + 16, 70.9).tube([(13.5, 0), (13.5, 1.5), (12.8, 1.8)], "plate", "z", 24)
        kit.tube([(2.4, 1.8), (2.2, 3.8)], "solder", "z", 10)
        for x in (10, 81):
            kit.at(s + x, y0 + 5, 70.9).box(13, 5, 5.0, "black")
        kit.at(s + 79.6, 5.0, 62.6).box(23.4, 9.0, 5.8, "ivory", floor=True, taper=0.3)
        kit.at(s + 79.6, 13.2, 64.0).box(6, 7.6, 2.6, "ivory", floor=True)
        kit.at(s + 9.4, y0 - 0.6, 61.6).box(4.4, 1.4, 1.4, "darkgreen", floor=True)
        kit.at(cx, (y0 + y1) / 2 + 2, z0).box(96, y1 - y0 - 8, 1.6, "darkgreen", floor=True)
        for x, y, a, b in ((-20, 20, 16, 10), (18, 34, 12, 12), (10, -20, 14, 9), (-26, -30, 10, 16)):
            kit.at(cx + x, 90 + y, z0 - 2.0).box(a, b, 2.0, "chip", floor=True)
        for x in (-48.4, 48.4):  # rails it stands on
            kit.at(cx + x, (y0 + y1) / 2, ZS + 0.1).box(4.2, y1 - y0 - 30, z0 - ZS + 2, "steel", floor=True)
        kit.at(cx, y1 + 0.05, 0).quad([(28, 0, 69.0), (-28, 0, 69.0), (-28, 0, 80.4), (28, 0, 80.4)], "chinonlabel")
        kit.at(cx - 28, y1 - 13, 0).label("stamp", 34, 11, 0, 0, z1 + 0.4)
        # plug of the ribbon stays in; socket for the power lead
        kit.at(cx + 20, y1 - 5, z0 + 2.4).box(45, 9.6, 6.4, "black", floor=True)
        kit.at(cx + 20, y1 + 3.6, z0 + 3.0).box(47, 8.4, 5.4, "socket", floor=True)
        kit.at(cx - 36, y1 - 6, z0 + 2.2).box(11.6, 9, 7.4, "white", floor=True)
    return out


def paint_inside(obs, mat, z=78.0):
    """The sheet cover is painted outside only: faces that look inwards show grey steel."""
    for o in obs:
        if o.name.split(".")[0] not in ("cover", "skirt", "fold"):
            continue
        if o.name.split(".")[0] == "fold":  # turned in by its own thickness only, so that it clears the ports beside it
            for v in o.data.vertices:
                v.co.x = max(v.co.x, unit.BW / 2 - 1.2)
        o.data.materials.append(mat)
        for f in o.data.polygons:
            c, n = f.center, f.normal
            if c.y > unit.SEAM + 1 and n.x * -c.x + n.z * (z - c.z) > 20 and abs(n.y) < 0.5:
                f.material_index = len(o.data.materials) - 1


def rear_inside(obs, mat):
    """The rear panel keeps its own colour outside; its inner side, the slot cage and the lamp bracket are plain steel."""
    for o in obs:
        n = o.name.split(".")[0]
        if n == "lampfoot":
            for v in o.data.vertices:
                v.co.y = min(v.co.y, FRONT)
        if n in ("rearpanel", "slotfloor", "slotwall", "lampplate", "lampfoot", "pan"):
            o.data.materials.append(mat)
            for f in o.data.polygons:
                if (
                    n.startswith("lamp")
                    or n == "pan"
                    and f.normal.z > 0.5
                    or f.normal.y < -0.5
                    or n == "slotwall"
                    and abs(f.normal.y) < 0.5
                    and inward(f)
                ):
                    f.material_index = len(o.data.materials) - 1


def inward(f):
    """Side of the slot cage that looks away from its middle, into the case."""
    c = (rear.X((rear.SLOTS[0] + rear.SLOTS[1]) / 2), (rear.SLOTS[2] + rear.SLOTS[3]) / 2)
    return (f.center.x - c[0]) * f.normal.x + (f.center.z - c[1]) * f.normal.z > 0


def plug_power(kit):
    x, y = lay.POWER
    kit.at(x, y, lay.ZB + 8.0).box(17.8, 23.6, 14.0, "white", taper=0.4, floor=True)
    kit.box(4.0, 25.4, 9.0, "white", 0, 0, 3.0)


def plug_drives(kit):
    x, y = (HDD[0] + HDD[1]) / 2 + 38.4, HDD[2]
    kit.at(x, y - 9.4, HDD[4] + 7.6).box(18.6, 11.0, 7.4, "white", floor=True)

    for cx in FD:
        kit.at(cx - 36, FY[1] + 3.6, FZ[0] + 3.2).box(12.6, 9.0, 5.6, "white", floor=True)


def plug_ribbon(kit, at):
    x, y, n = at
    kit.at(x, y, lay.ZB + 7.4).box(n * 2.54 + 3, 5.6, 8.0, "socket", floor=True)
    kit.box(n * 2.54 + 4, 6.4, 3.0, "socket", 0, 0, 8.4)
