"""What stands round the boards of the Power Mac G5: fans, divider, drives, clear air deflector, power supply, shelves.
Frame of `g5_layout`."""

import math

import geo
from machines.indy import boards as ib
from machines.g5 import layout as lay
from machines.shared.apple_pro_input import glaze
from machines.fuel.units import _smooth
from machines.o2.boards import picture

Z = lay.FACE
SHELF = lay.SHELF


def box(out, mat, x0, x1, y0, y1, z0, z1, r=0.0, name="sheet"):
    ob = geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 2 if r > 1 else 1)
    out.append(ob)
    return ob


def slab(name, x0, x1, y0, y1, r, z0, z1, mat, n=4):
    """Sheet with round corners that faces the viewer."""
    return geo.prism(name, geo.rrect(x1 - x0, y1 - y0, r, n, (x0 + x1) / 2, (y0 + y1) / 2), "z", z0, z1, mat)


def rotor(k, x, y, z, r, deep, blades=7, hub="fanblue", lean=0.7):
    """Hub and blades of a fan that blows along x."""
    base = geo.Matrix.Translation((x, y, z)) @ geo.Matrix.Rotation(math.pi / 2, 4, "Y")
    k.m = base
    k.tube([(0, -deep / 2), (r * 0.42, -deep / 2), (r * 0.42, deep / 2 - 1), (r * 0.38, deep / 2), (0, deep / 2)], hub, n=26)  # fmt: skip
    for i in range(blades):
        k.m = base @ geo.Matrix.Rotation(i * 2 * math.pi / blades, 4, "Z") @ geo.Matrix.Translation((r * 0.69, 0, -deep * 0.3)) @ geo.Matrix.Rotation(lean, 4, "X")  # fmt: skip
        k.box(r * 0.58, r * 0.5, 1.4, hub, 0, 0, deep * 0.3)
    k.at()


def frame(mat, x0, x1, y0, y1, z0, z1, rounds, corner=3.0):
    """Square frame with round openings along x: `rounds` holds (y, z, radius)."""
    ob = geo.prism("fan", geo.rrect(y1 - y0, z1 - z0, corner, 3, (y0 + y1) / 2, (z0 + z1) / 2), "x", x0, x1, mat)
    return geo.cut(ob, [geo.cylinder("s", r, x0 - 5, x1 + 5, "x", None, (y, z), 40) for y, z, r in rounds], mat) or ob


# --- fans --------------------------------------------------------------------------------------


def processor_fans(m, arts):
    """Two fans in one frame, pulled out by the handle in front of the processors."""
    k = ib.loose(arts)
    p, g = m["pale"], m["fan"]
    out = []
    spots = ((154, 22), (244, 22))
    out.append(frame(p, -121, -118, 109, 289, -44.6, 86, [(y, z, 43) for y, z in spots]))
    out.append(frame(g, -86, -82.6, 109, 289, -44.6, 86, [(y, z, 43) for y, z in spots]))
    for y, z in spots:  # the round housings between the two flanges
        ring = geo.cylinder("fan", 44.6, -118, -86, "x", None, (y, z), 40)
        out.append(geo.cut(ring, [geo.cylinder("s", 43, -122, -80, "x", None, (y, z), 40)], p) or ring)
        ring.data.materials.clear()
        ring.data.materials.append(p)
        c = geo.Matrix.Translation((-102, y, z)) @ geo.Matrix.Rotation(math.pi / 2, 4, "Y")
        rotor(k, -102, y, z, 42, 26)
        for t in range(3):
            k.m = c @ geo.Matrix.Rotation(t * 2.0944 + 0.5, 4, "Z")
            k.box(42, 3, 3, "fanblue", 21, 0, 14)
    k.at()
    for y in (110, 197.4, 199.4, 286.6):
        box(out, p, -119, -84, y, y + 1.8, -44.6, 86)
    for y in (116, 192, 206, 282):  # rubber pins that hold the fans
        k.wire([(-96, y, 80), (-92, y + 0.6, 87), (-80, y + 1, 88)], 1.1, "black", 6)
    # duct towards the processors: face plate, wall in front of the board, floor and shelf
    out.append(frame(g, -82, -79.4, 109, 289, -44.6, 86, [(y, z, 44) for y, z in spots]))
    out.append(slab("duct", -79.4, -15.4, 130, 289, 6, -44.6, -43, g, 4))
    out.append(slab("duct", -79.4, -45, 109, 111, 0.8, -43, 86, g, 2))
    out.append(geo.prism("duct", [(-79.4, -43), (-16, -43), (-42, 77), (-79.4, 77)], "y", 198.4, 200.4, g))
    out.append(slab("handle", -44, -14.6, 165, 233.6, 6, 79, 86, g, 5))
    arm = [(-84, 194), (-84, 204), (-40, 201), (-40, 196)]
    out.append(geo.prism("handle", arm, "z", 77, 83, g))
    return [*out, k.make("bits", m["print"])]


def inlet_fan(m, arts):
    """Fan of the card bay in a moulded box that also holds the loudspeaker."""
    k = ib.loose(arts)
    g = m["fan"]
    out = []
    shell = geo.prism("inlet", geo.rrect(78, 118, 7, 5, 342, 27), "x", -191, -153, g, 1.6, 2)
    geo.cut(shell, [geo.cylinder("s", 33, -196, -150, "x", None, (342, 0), 36), geo.cylinder("s", 14, -196, -176, "x", None, (342, 58), 28)], g)  # fmt: skip
    out.append(shell)
    out.append(frame(m["bay"], -152.6, -128, 303, 381, -40, 38, [(342, -1, 36)]))
    out.append(geo.prism("inlet", geo.rrect(76, 44, 4, 3, 342, 62), "x", -152.6, -146, g))
    rotor(k, -140, 342, -1, 35, 20, 7, "black", 0.6)
    k.m = geo.Matrix.Translation((-176, 342, 58)) @ geo.Matrix.Rotation(-math.pi / 2, 4, "Y")
    k.tube([(14, 0), (12, 2), (5, -4), (0, -2)], "black", n=26)
    k.at()
    # rail that goes into the slot of the divider
    out.append(geo.box("inlet", (24, 5, 60), (-146, 300.6, 10), g, 0.8, 1))
    for i, c in enumerate(("red", "black", "white")):
        k.wire(_smooth([(-140, 320, -36), (-134, 312 + i, -46), (-134 + i * 1.6, 306, -62), (-132 + i * 1.6, 312, -72)], 3), 0.7, c, 5)  # fmt: skip
    return [*out, k.make("bits", m["print"])]


def rear_fans(m, arts):
    k = ib.loose(arts)
    g = m["fan"]
    out = []
    spots = ((143.3, -0.3), (240.4, -0.3))
    out.append(frame(g, 191, 194, 104, 290, -48, 86, [(y, z, 43) for y, z in spots], 5))
    for y, z in spots:
        out.append(frame(g, 194.2, 217.6, y - 42.6 if y < 200 else y - 46, y + 46, z - 46, z + 46, [(y, z, 42)], 5))
        rotor(k, 206, y, z, 42, 20)
        for t in range(3):
            k.m = geo.Matrix.Translation((196, y, z)) @ geo.Matrix.Rotation(math.pi / 2, 4, "Y") @ geo.Matrix.Rotation(t * 2.0944 + 0.8, 4, "Z")  # fmt: skip
            k.box(42, 3, 2, "fanblue", 21, 0, 0)
    k.at()
    for y0, y1 in (
        (106, 148),
        (152, 190),
        (194, 240),
        (244, 288),
    ):  # blocks between the plate and the rear, with two joints
        out.append(geo.box("fan", (22, y1 - y0, 34), (206, (y0 + y1) / 2, 48), g, 1.6, 2))
    for y in (124, 191, 262):
        k.at(190.9, y, 62, ry=-90)
        k.tube([(2.2, 0), (2.2, 0.05)], "chip", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


# --- divider ----------------------------------------------------------------------------------------


def divider(m, arts):
    """Sheet between the processors and the cards, with the guide for long cards."""
    k = ib.loose(arts)
    s = m["zinc"]
    z1 = 85.0
    pts = [(-201, 78), (-186, z1), (-152, z1), (-146, 80), (-84, 80), (-82, 44), (-78, 38), (-64, 38), (-60, 44), (-58, z1), (180, z1), (186, 60), (186, Z + 1.4), (-201, Z + 1.4)]  # fmt: skip
    plate = geo.prism("divider", pts, "y", SHELF, SHELF + 1.2, s)
    holes = [geo.box("s", (30, 8, 5), (-146, SHELF, 10), None, 0), geo.box("s", (30, 8, 6), (-146, SHELF, 26), None, 0), geo.box("s", (26, 8, 9), (-88, SHELF, -60), None, 0)]  # fmt: skip
    geo.cut(plate, holes, s)
    out = [plate]
    for x, w in ((34, 34), (112, 44)):  # pressed fields, open towards the board
        out.append(geo.box("rib", (2.4, 0.9, 118), (x - w / 2, SHELF + 1.6, -58), s, 0.4, 1))
        out.append(geo.box("rib", (2.4, 0.9, 118), (x + w / 2, SHELF + 1.6, -58), s, 0.4, 1))
        out.append(geo.box("rib", (w, 0.9, 2.4), (x, SHELF + 1.6, 59), s, 0.4, 1))
    front = geo.box("divider", (1.2, 26, 150), (-200.6, SHELF + 13, -70), s, 0, 1)
    out.append(front)
    box(out, s, -58, 180, SHELF - 4, SHELF, z1 - 1.2, z1)
    # loops for the fingers
    for z in (-6, -46):
        way = [(-166, SHELF + 1, z), (-162, SHELF + 8, z), (-134, SHELF + 8, z), (-130, SHELF + 1, z)]
        k.wire(_smooth(way, 3), 1.8, "alloy", 6)
    # card guide, open towards the rear
    g = m["pale"]
    out.append(geo.box("guide", (11, 82, 30), (-119.6, 342, Z + 14), g, 0.8, 1))
    for i in range(4):
        y = 307 + i * 20.0
        for d in (-3.6, 3.6):
            tooth = [
                (-114.4, y + d - 1.4),
                (-114.4, y + d + 1.4),
                (-100, y + d + 1.4 + d * 0.3),
                (-98, y + d + d * 0.3),
            ]
            out.append(geo.prism("guide", tooth, "z", Z + 14, Z + 42, g))
        picture(k, "digits", (-123, y - 4, Z + 44), (8, 0, 0), (0, 8, 0), 0.03, (0, i / 4, 1, (i + 1) / 4))
    for x in (-20, 60, 140):
        k.at(x, SHELF + 1.2, -66, rx=-90)
        k.tube([(3.2, 0), (3, 1.6), (0, 1.8)], "silver", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


# --- drives -------------------------------------------------------------------------------------------


def optical(m, arts):
    k = ib.loose(arts)
    out = []
    x0, x1, y0, y1 = -208.0, -9.0, 400.6, 443.0
    box(out, m["alu"], x0 + 8, x1, y0, y1, -72, 72, 0.6, "optical")
    box(out, m["bay"], x0, x0 + 8.4, y0 + 1, y1 - 2, -73, 73, 0.6, "optical")
    side = box(out, m["side"], x0 + 18, x1 + 0.4, y0 - 0.2, y1 + 0.2, 71, 72.4, 0.2, "optical")
    del side
    picture(k, "laser", (-72, 406, 72.4), (57, 0, 0), (0, 30.5, 0), 0.05)
    for i in range(9):  # teeth of the grounding spring at the door
        k.box(6, 0.8, 1.2, "black", x0 + 4, y0 + 5 + i * 4, 73)
    k.box(3, 30, 120, "header", x1 + 1, 421, -60, floor=True)
    for x in (-160, -76):  # slides that hold it to the shelf
        out.append(geo.box("optical", (48, 4, 9), (x, 398.2, 66), m["zinc"], 0.8, 1))
        out.append(geo.box("optical", (20, 7, 9), (x + 14, 399, 74), m["zinc"], 0.8, 1))
    # ribbon and power lead to the board
    w = [(3, 420, 0), (14, 414, 0), (18, 404, 0), (17, 396, -2)]
    for i in range(10):
        k.wire(_smooth([(x, y, z - 22 + i * 4.8) for x, y, z in w], 3), 1.5, "sleeve", 5)  # fmt: skip
    return [*out, k.make("bits", m["print"])]


DISK = ((399.0, "B"), (425.2, "A"))  # foot of the two disks
PIVOT = 206.0  # screw of the levers


def hard_disk(m, arts, i):
    """3.5 inch Serial ATA disk that lies across the machine, its sockets towards the open side."""
    k = ib.loose(arts)
    y, x0, x1, z0, z1 = DISK[i][0], 95.0, 196.6, -64.0, 83.0
    out = []
    box(out, m["alu"], x0, x1, y + 1.2, y + 19, z0, z1, 1.0, "disk")
    box(out, m["bay"], x0 + 1.4, x1 - 1.4, y + 19, y + 24.4, z0 + 3, z1 - 3, 1.6, "disk")
    k.box(98, 0.8, 143, "g5green", (x0 + x1) / 2, y + 0.8, z0 + 2, floor=True)
    picture(k, "disk", (x0 + 8, y + 24.4, 70), (84, 0, 0), (0, 0, -66), 0.05)
    k.box(86, 9, 1.6, "header", (x0 + x1) / 2, y + 6.4, z1, floor=True)
    for x, w, c in ((x0 + 25, 24, "header"), (x0 + 52, 13, "header"), (x0 + 73, 8, "railblue")):  # power, data, jumpers
        k.box(w, 6.4, 4, c, x, y + 5.6, z1 + 0.6, floor=True)
    for x in (x0 + 0.6, x1 - 0.6):  # guide pins
        for z in (20, 62):
            k.at(x, y + 9, z, ry=90 if x > x0 else -90)
            k.tube([(3, 0), (3, 1.8), (0, 1.8)], "black", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


def lever(m, arts, i):
    """It keeps the disk from sliding out."""
    k = ib.loose(arts)
    y = DISK[i][0] + 21
    ob = geo.prism("lever", geo.rrect(28, 11, 5.4, 6, 196, y), "z", 84.4, 88, m["pale"], 0.6, 1)
    k.at(PIVOT, y, 88)
    k.tube([(4, 0), (3.6, 1.4), (1.6, 1.4), (1.6, 0.4)], "silver", n=16)
    k.at()
    return [ob, k.make("bits", m["print"])]


def disk_cables(m, arts):
    """Flat plugs of data and power with their leads, which run down behind the shelf."""
    k = ib.loose(arts)
    for y, _ in DISK:
        a, b = y + 5.6, 91.4
        k.box(26, 12, 7, "header", 120, a, b - 3, floor=True)
        k.box(15, 9, 7, "header", 147, a, b - 3, floor=True)
        for i in range(4):
            k.wire(_smooth([(112 + i * 5, a - 4, b + 1), (110 + i * 4, a - 12, b - 2), (96 + i * 3, 397, 78 - i), (91, 396.4 + i, 40)], 3), 1.2, "sleeve", 5)  # fmt: skip
        k.wire(_smooth([(147, a - 3, b + 1), (145, a - 10, b - 1), (136, 398, 80), (92, 398, 30)], 3), 2.4, "sleeve", 6)
    return [k.make("bits", m["print"])]


# --- clear deflector ------------------------------------------------------------------------------------------


def deflector(m, arts):
    """Clear sheet in the lower opening: it shuts the air paths, so the fans race when it is missing."""
    c = m["clear"]
    out = []
    edge = slab("deflector", -209, 209, 105, 378.6, 19, 87.4, 89.4, c, 6)
    low, top = (-198, -126, 112, 286, 12), (-116, 150, 304, 366, 12)
    geo.cut(edge, [slab("s", *q[:4], q[4], 80, 95, None, 5) for q in (low, top)])
    out.append(edge)
    for (x0, x1, y0, y1, r), deep, e in ((low, 34, 5), (top, 52, 12)):
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        a = geo.rrect(w, h, r, 5, cx, cy)
        b = geo.rrect(w - 2 * e, h - 8, r - 3, 5, cx, cy)
        q = [[geo.Vector((x, y, z)) for x, y in p] for p, z in ((a, 89.4), (a, 87), (b, deep))]
        out.append(geo.loft("deflector", q, c, False, True))
    out.append(slab("deflector", -26, 38, 366, 384, 4, 84, 90.6, c, 4))  # grip
    out.append(slab("deflector", -19, 31, 370, 380, 3, 90.6, 91.8, c, 4))
    for x in (-157, -2, 150):  # tabs at the foot
        out.append(slab("deflector", x - 11, x + 11, 100.4, 106, 1.8, 88, 92, c, 2))
    return [glaze(o) for o in out]


# --- power ----------------------------------------------------------------------------------------------------


def supply(m, arts):
    """The supply is the floor of the machine: it lies flat under the whole board."""
    k = ib.loose(arts)
    s = m["zinc"]
    x0, x1, y0, y1 = -178.0, 204.0, 42.0, 100.0
    out = []
    body = box(out, s, x0, x1, y0, y1, -92, 80, 0.8, "supply")
    geo.cut(body, [geo.cylinder("s", 27, x0 - 5, x0 + 22, "x", None, (71, z), 32) for z in (-54, 34)], m["bay"])
    for z in (-54, 34):  # two fans that draw the air in at the front
        out.append(frame(m["bay"], x0 - 2, x0 + 20, 43, 99, z - 28, z + 28, [(71, z, 26.6)]))
        rotor(k, x0 + 9, 71, z, 26, 16, 7, "black", 0.6)
        for a in (-1, 1):
            for b in (-1, 1):
                k.at(x0 - 2, 71 + a * 24, z + b * 24, ry=-90)
                k.tube([(3, 0), (2.4, 1.6), (0, 1.6)], "silver", n=12)
    k.at()
    # what shows from above: label, dimples and the loop that tilts it out
    picture(k, "supply", (60, y1, 40), (66, 0, 0), (0, 0, -46), 0.05)
    for x, z in ((-140, 60), (-40, -10), (150, 50), (190, -70), (20, 66)):
        k.at(x, y1, z, rx=-90)
        k.tube([(3, 0), (2.6, 0.7), (0, 0.7)], "silver", n=12)
    k.at()
    k.wire(_smooth([(-92, y1 + 1, 40), (-88, y1 + 7, 42), (-60, y1 + 7, 42), (-56, y1 + 1, 40)], 3), 2.0, "alloy", 6)
    k.box(3, 26, 34, "header", x1 + 1, 77, -17, floor=True)
    return [*out, k.make("bits", m["print"])]


def harness(k):
    """Bundles that come up at the foot of the board; they stay on it when the supply goes."""
    cols = ("ywire", "ywire", "orange", "orange", "red", "ywire", "orange", "red", "ywire", "orange")
    for i, c in enumerate(cols):
        x = 160 + i * 3.4
        way = [
            (150, 104 + i * 0.6, -70 + i * 0.6),
            (156 + i * 1.4, 106 - i * 0.3, -58 + i),
            (x + 6, 112, -56 + (i % 2) * 3),
            (x, 119, Z + 9 + (i % 2) * 3),
        ]
        k.wire(_smooth(way, 3), 1.5, c, 5)
    k.wire(_smooth([(96, 109, -64), (110, 110, -62), (134, 110, -62), (152, 109, -66)], 3), 8, "sleeve", 10)
    k.wire(_smooth([(-44, 118, -66), (-30, 122, -62), (-20, 114, -58), (-14, 108, -62)], 3), 7, "sleeve", 10)
    k.box(5, 15, 15, "pale", -46, 118, -73)
    k.wire(_smooth([(-199, 118, 66), (-198, 112, 50), (-192, 110, 0), (-182, 109, -40), (-172, 110, -58), (-170, 116, -70)], 4), 5.2, "sleeve", 9)  # fmt: skip


# --- what stays in the case -----------------------------------------------------------------------------------------


def shelves(m, arts):
    """Media shelf with the two bays, wall behind the board, holder of the front sockets."""
    k = ib.loose(arts)
    out = []
    s, g = m["alu"], m["pale"]
    shelf = geo.prism("shelf", [(-222, -94), (222, -94), (222, 84), (-222, 84)], "y", 387.0, 388.4, s)
    geo.cut(shelf, [geo.box("s", (56, 10, 62), (18, 388, -34), None, 0), geo.box("s", (30, 10, 24), (76, 388, 22), None, 0)], s)  # fmt: skip
    out.append(shelf)
    box(out, s, -222, 222, 104, 384, -97, -95.6, 0, "wall")
    # upright between the bays, with holes, and the fan housing of the disk bay
    up = geo.prism("bay", [(388.4, -94), (388.4, 74), (449, 74), (449, -94)], "x", 39, 40.4, s)
    geo.cut(up, [geo.cylinder("s", 27, 30, 50, "x", None, (419, 20), 30)], s)
    out.append(up)
    for i in range(5):
        k.box(1.8, 5, 4, "black", 38.6, 396 + i * 12, 68)
    box(out, m["fan"], 46, 80, 389, 449, 58, 74, 2, "bay")
    out.append(frame(m["bay"], 41, 56, 390, 448, -9, 49, [(419, 20, 27)]))
    rotor(k, 48, 419, 20, 26, 12, 7, "black", 0.6)
    # rails of the disks: three lobes towards the opening
    for z in (18, 74):
        for i in range(3):
            out.append(geo.cylinder("rail", 5.4, z, z + 3, "z", g, (87.6, 399 + i * 18), 20))
        out.append(geo.box("rail", (4, 56, 3), (86.4, 417, z), g, 0, 1))
    box(out, g, 82, 84, 389, 447, -60, 77, 0, "rail")
    box(out, m["bay"], 200, 202, 389, 447, -60, 60, 0, "rail")
    # screened holder of the front sockets with its cable
    out.append(geo.box("holder", (14, 96, 24), (-211, 172, 62), m["zinc"], 1.2, 2))
    picture(k, "perf", (-203.9, 128, 85), (0, 0, -22), (0, 88, 0), 0.05)
    k.box(3, 26, 20, "g5green", -204, 112, 62, floor=True)
    for y in (300, 340, 360):
        k.at(-212, y, -88)
        k.tube([(4.4, 0), (4.4, 3), (0, 3.4)], "silver", n=14)
    k.at()
    return [*out, k.make("bits", m["print"])]
