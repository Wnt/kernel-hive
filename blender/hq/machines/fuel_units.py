"""What stands round the boards of the SGI Fuel: blue air duct and fans, drive cages, power supply, wires, steel case.
Frame of `fuel_layout`."""

import math

import geo
import indy_boards as ib
from machines import fuel_layout as lay
from machines.o2_boards import picture

on, rect = lay.on, lay.rect
FACE = 192.0  # sheets that look out of the open side
FAN = (on(0, 217)[1], 116.0)  # middle of the rear fan


def _box(out, mat):
    def box(a, b, c, d, z0, z1, r=0.0):
        """Pixels of figure 3-9, then depth."""
        x, y, w, h = rect(a, b, c, d)
        ob = geo.box("sheet", (w, h, z1 - z0), (x, y + h / 2, z0), mat, r, 1)
        out.append(ob)
        return ob

    return box


def fan(out, k, mat, at, side, deep, blades=7):
    """Box fan that blows along x."""
    x, y, z = at
    body = geo.box("fan", (deep, side, side), (x, y, z - side / 2), mat, 1.6, 2)
    geo.cut(body, [geo.cylinder("s", side / 2 - 2.6, x - deep, x + deep, "x", None, (y, z), 40)], mat)
    out.append(body)
    base = geo.Matrix.Translation((x, y, z)) @ geo.Matrix.Rotation(math.pi / 2, 4, "Y")
    k.at()
    k.m = base
    k.tube([(side * 0.19, -deep / 2 + 1), (side * 0.19, deep / 2 - 1.6), (side * 0.18, deep / 2 - 1)], "fanhub", n=26)
    for i in range(blades):
        k.m = base @ geo.Matrix.Rotation(i * 2 * math.pi / blades, 4, "Z") @ geo.Matrix.Translation((side * 0.32, 0, -deep * 0.32)) @ geo.Matrix.Rotation(0.62, 4, "X")  # fmt: skip
        k.box(side * 0.29, 1.4, deep * 0.72, "fan")
    k.at()


# --- air duct ----------------------------------------------------------------------------

# px, top, foot (pixels), depth at the wall side below and above, depth of the outer face below and above
SECTIONS = [
    (161, 165.5, 271.5, 54, 54, 181, 181), (203, 165.5, 271.5, 54, 54, 181, 181), (204, 166, 270, 54, 54, 178, 180), (222, 164, 267, 52, 60, 176, 178), (246, 160, 262, 49, 66, 170, 175),
    (270, 153, 255, 48, 67, 160, 170), (294, 143, 248, 48, 67, 148, 162), (314, 131, 243, 48, 67, 138, 154), (332, 121, 239, 48, 67, 130, 146),
]  # fmt: skip


def _section(q, e=0.0):
    px, top, foot, a, b, c, d = q
    x = on(px, 0)[0]
    y1, y0 = on(0, top)[1] - e, on(0, foot)[1] + e
    a, b, c, d = a + e, b + e, c - e, d - e
    pts = []
    for y, z, u, v in ((y0, a, 1, 1), (y0, c, 1, -1), (y1, d, -1, -1), (y1, b, -1, 1)):  # four rounded corners
        r = 5.0
        cy, cz = y + u * r, z + v * r
        s = {(1, 1): 180, (1, -1): 90, (-1, -1): 0, (-1, 1): 270}[(u, v)]
        for i in range(4):
            t = math.radians(s + 90 - i * 30)
            pts.append(geo.Vector((x, cy + r * math.cos(t), cz + r * math.sin(t))))
    return pts


def _outer(px, t):
    """Depth of the outer face at `px`, `t` of the way from the foot to the top."""
    for p, q in zip(SECTIONS, SECTIONS[1:], strict=False):
        if p[0] <= px <= q[0]:
            u = (px - p[0]) / (q[0] - p[0])
            c, d = (p[i] + (q[i] - p[i]) * u for i in (5, 6))
            y0, y1 = (on(0, p[i] + (q[i] - p[i]) * u)[1] for i in (2, 1))
            return c + (d - c) * t, y0 + (y1 - y0) * t
    raise ValueError(px)


def duct(m, arts):
    """The blue duct: it draws the air of processor, bridge chips and memory into the rear fan."""
    b = m["duct"]
    shell = geo.loft("duct", [_section(q) for q in SECTIONS], b)
    mouth = SECTIONS[-1]
    inner = [_section((q[0] + (4 if q is mouth else 0), *q[1:]), 2.2) for q in SECTIONS[3:]]
    pocket = geo.box(
        "s", (18, 121.6, 136), (on(161, 0)[0] + 7, FAN[0], 41), None, 0
    )  # the fan stays when the duct lifts
    geo.cut(shell, [geo.loft("s", inner, None), pocket], b)
    out = [shell]
    # tail that reaches the processor under the drive cage
    tail = [(318, 196, 239, 50, 50, 118, 118), (345, 190, 238, 48, 48, 100, 100), (362, 186, 240, 46, 46, 82, 82), (400, 182, 242, 44, 44, 78, 78), (446, 183, 243, 44, 44, 74, 74)]  # fmt: skip
    t = geo.loft("duct", [_section(q) for q in tail], b)
    x, y = on(422, 212)
    geo.cut(t, [geo.box("s", (56, 62, 12), (x, y, 38), None, 0)], b)
    out.append(t)
    # scoop over the memory: open at its upper end
    x, y, w, h = rect(211, 254, 123, 170)
    scoop = geo.prism("duct", geo.rrect(w, h, (0.5, 12, 0.5, 0.5), 5, x, y + h / 2), "z", 70, 172, b)
    geo.cut(scoop, [geo.box("s", (w - 5, h, 90), (x, y + h / 2 + 5, 74), None, 0)], b)
    out.append(scoop)
    k = ib.loose(arts)
    for px in (222, 246, 270, 294, 314):  # ribs down the upper half
        a = [_outer(px, s) for s in (0.62, 0.8, 0.97)]
        x = on(px, 0)[0]
        out.append(geo.prism("rib", [*[(y, z + 1.6) for z, y in a], *[(y, z - 3) for z, y in reversed(a)]], "x", x - 0.7, x + 0.7, b))  # fmt: skip
    lens = []  # the raised oval with its row of ribs
    for i in range(18):
        px = 210 + i * 6.4
        half = 0.13 * math.sqrt(max(0.05, 1 - ((i - 9.5) / 9.6) ** 2))
        (z0, y0), (z1, y1) = _outer(px, 0.34 - half), _outer(px, 0.34 + half)
        x = on(px, 0)[0]
        lens.append((x, y0, y1, z0, z1))
        if 0 < i < 17:
            out.append(geo.prism("rib", [(y0, z0 - 1), (y0, z0 + 2.4), (y1, z1 + 2.4), (y1, z1 - 1)], "x", x - 0.6, x + 0.6, b))  # fmt: skip
    for p, q in zip(lens, lens[1:], strict=False):
        for j in (1, 2):
            a, c = (p[0], p[j], p[j + 2] + 2.4), (q[0], q[j], q[j + 2] + 2.4)
            k.wire([(*a[:2], a[2] - 1), (*c[:2], c[2] - 1)], 1.0, "discblue", 5)
    (z0, y0), (z1, y1) = _outer(204, 0.34), _outer(331, 0.34)
    out.append(geo.box("rib", (on(203, 0)[0] - on(163, 0)[0], 4, 2.6), (on(183, 0)[0], _outer(203, 0.36)[1], 180.6), b, 0.6, 2))  # fmt: skip
    for px in (173, 195):
        out.append(geo.box("rib", (5, 11, 3.4), (on(px, 0)[0], _outer(203, 0.36)[1], 180.6), b, 1.4, 2))
    x, y = on(171, 203)
    picture(k, "duct", (x, y, 181), (22, 0, 0), (0, 34, 0), 0.05)
    k.at(on(178, 0)[0], on(0, 165.5)[1] - 0.2, 150, rx=-90)
    k.tube([(11, 0), (11, 0.5), (8.4, 0.5)], "discblue", n=26)
    k.tube([(8.4, 0.52), (8.3, 0.56)], "black", n=26)
    k.at()
    return [*out, k.make("bits", m["print"])]


def rear_fan(m, arts):
    out, k = [], ib.loose(arts)
    x = on(152, 0)[0]
    y, z = FAN
    fan(out, k, m["bay"], (x + 13, y, z), 119, 25)
    iv = m["ivory"]
    for s in (-1, 1):  # holder with its two spring tabs
        out.append(geo.box("holder", (12, 3, 122), (x + 4, y + s * 61.4, z - 61), iv, 0.6, 1))
        out.append(geo.box("holder", (5, 14, 18), (x + 0, y + s * 40, z + 60.4), iv, 0.8, 2))
    out.append(geo.box("holder", (12, 122, 3), (x + 4, y, z + 60), iv, 0.6, 1))
    for i, c in enumerate(("red", "black", "blue")):
        k.wire([(x + 18, y - 58, z - 40 + i * 1.6), (x + 24, y - 64, 60 + i * 1.6), (x + 40, y - 74, 24), (x + 52 + i * 2.4, y - 78, 18)], 0.75, c, 6)  # fmt: skip
    return [*out, k.make("bits", m["print"])]


def shroud(m, arts):
    """Blue housing at the front for the fans of the cards and of the graphics module."""
    b = m["duct"]
    top = [on(*q) for q in ((412, 349), (412, 290), (434, 279), (486, 274), (486, 349))]
    low = [on(*q) for q in ((412, 392), (412, 350), (486, 344), (486, 392))]
    upper, lower = geo.prism("shroud", top, "z", 22, 150, b), geo.prism("shroud", low, "z", 16, 189, b)
    xa, xb = on(405, 0)[0], on(478, 0)[0]
    cy = on(0, 313)[1]
    geo.cut(upper, [geo.box("s", (xb - xa, 62, 104), ((xa + xb) / 2, cy, 34), None, 0), geo.cylinder("s", 40, xb - 1, xb + 30, "x", None, (cy, 86), 36)], b)  # fmt: skip
    ly = on(0, 371)[1]
    geo.cut(lower, [geo.box("s", (xb - xa, 42, 160), ((xa + xb) / 2, ly, 22), None, 0), *[geo.cylinder("s", 27, xb - 1, xb + 30, "x", None, (ly, z), 32) for z in (62, 138)]], b)  # fmt: skip
    out = [upper, lower]
    k = ib.loose(arts)
    fan(out, k, m["bay"], (xb - 14, cy, 86), 78, 25)
    for z in (62, 138):
        fan(out, k, m["bay"], (xb - 14, ly, z), 48, 20)
    for i in range(9):  # guides for the ends of long cards
        out.append(geo.box("guide", (8, 1.6, 70), (on(409.4, 0)[0], on(0, 284 + i * 7.4)[1], 40), b, 0, 1))
    for y, ln in ((358, 14), (364, 14), (375, 14), (381, 14)):
        k.box(ln, 1.4, 0.05, "black", on(467, 0)[0], on(0, y)[1], 189.02)
    for y in (298, 304):
        k.box(14, 1.4, 0.05, "black", on(467, 0)[0], on(0, y)[1], 150.02)
    x, y = on(414, 389)
    picture(k, "shroud", (x, y, 189), (22, 0, 0), (0, 34, 0), 0.05)
    for i, c in enumerate(("red", "black", "blue", "red", "black", "blue")):
        x0, y0 = on(415 + i * 0.6, 287)
        x1, y1 = on(373 + i, 296)
        k.wire([(x0 + 8, y0 - 4, 120 + i), (x0 - 3, y0 + 6, 124 + i), (x0 - 16, y0 + 2, 90), (x1 + 8, y1 + 6, 40), (x1, y1, 19)], 0.75, c, 6)  # fmt: skip
    return [*out, k.make("bits", m["print"])]


# --- drives ----------------------------------------------------------------------------------


def _bean(px, py, w, h, z, deg=0.0):
    ob = geo.prism("s", geo.rrect(w, h, 3, 3), "z", z - 6, z + 8, None)
    return geo.move(ob, (*on(px, py), 0), (0, 0, deg))


def _sheet(m, a, b, c, d, holes, z=FACE):
    x, y, w, h = rect(a, b, c, d)
    ob = geo.prism("sheet", geo.rrect(w, h, 4, 3, x, y + h / 2), "z", z, z + 1.2, m["frame"])
    geo.cut(ob, holes, m["frame"])
    return ob


def drive_cage(m, arts):
    """Lower cage: folds out with the disks after two screws."""
    f = m["frame"]
    holes = [_bean(*q, 24, 11, FACE, t) for q, t in (((394, 206), -8), ((443, 212), -8), ((393, 233), -8), ((430, 238), -8), ((417, 219), -14))]  # fmt: skip
    out = [_sheet(m, 357, 467, 183, 254, holes)]
    box = _box(out, f)
    for q in (183, 253):
        box(359, 466, q, q + 1.2, 92, FACE)
    box(465.6, 466.4, 184, 254, 92, FACE)
    x, y, w, h = rect(369, 401, 252, 296)
    out.append(geo.prism("arm", geo.rrect(w, h, 5, 3, x, y + h / 2), "z", FACE + 7.4, FACE + 8.6, f))
    out.append(geo.box("arm", (w, 1.4, 7), (x, y + h - 1, FACE + 1), f, 0, 1))
    for px in (378, 460):
        x, y, w, h = rect(px - 4, px + 4, 193, 244)
        out.append(geo.prism("rib", geo.rrect(w, h, 4, 4, x, y + h / 2), "z", FACE + 1, FACE + 2, f))
    k = ib.loose(arts)
    for q in ((378, 200), (378, 226), (460, 212), (460, 240)):
        ib.screw(k, *on(*q), FACE + 2, 2.8, 1.2)
    ib.screw(k, *on(385, 289), FACE + 8.6, 3.2, 1.6)
    for i in range(4):
        ib.screw(k, *on(442 + i * 8, 188), FACE + 1.2, 2.4, 1.4)
    # its own fan at the front end
    fan(out, k, m["bay"], (on(477, 0)[0], on(0, 219)[1], 146), 80, 25)
    for s in (-1, 1):
        x0, y0 = on(466, 219 + s * 30)
        k.wire([(x0, y0, 184), (x0 + 6, y0 + s * 4, 188), (x0 + 23, y0 + s * 3, 188), (x0 + 25, y0, 180)], 0.9, "silver", 6)  # fmt: skip
    return [*out, k.make("bits", m["print"])]


def hard_disk(m, arts):
    """3.5 inch SCSI disk, connectors towards the rear."""
    x0, x1 = on(346, 0)[0], on(346, 0)[0] + 146
    y = on(0, 246)[1]
    cx = (x0 + x1) / 2
    out = [geo.box("disk", (146, 20, 101.6), (cx, y + 10, 90), m["bay"], 1, 2)]
    out.append(geo.box("disk", (140, 5, 98), (cx + 2, y + 22, 92), m["alu"], 1.6, 2))
    k = ib.loose(arts)
    picture(k, "disk", (x0 + 22, y + 24.6, 186), (90, 0, 0), (0, 0, -70), 0.05)
    k.box(142, 0.8, 98, "pcb", cx, y - 0.6, 92, floor=True)
    k.box(5, 9, 52, "header", x0 - 1.6, y + 6, 134, floor=True)
    k.box(5, 9, 21, "header", x0 - 1.6, y + 6, 94, floor=True)
    for i in range(4):
        k.at(x0 - 3, y + 6, 97 + i * 5.1, ry=-90)
        k.tube([(1, 0), (1, 1.4)], "gold", n=8)
    k.at()
    for x in (x0 + 8, x1 - 8):
        for z in (98, 184):
            k.at(x, y + 24.6, z, rx=-90)
            k.tube([(2.6, 0), (2.6, 0.8), (1, 0.8), (1, 0.3)], "silver", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


def bays(m, arts):
    """Cages of the 5.25 inch bays and of the third disk: riveted to the case."""
    f = m["frame"]
    slots = [
        geo.box("s", (13, 7, 8), (*on(x, y), FACE - 3), None, 0) for x in (408, 447, 484) for y in (46, 76, 93, 126)
    ]
    out = [_sheet(m, 393, 488, 21, 129, slots)]
    slots = [geo.box("s", (10, 6, 8), (*on(x, y), FACE - 3), None, 0) for x, y in ((421, 141), (478, 141), (439, 156), (421, 163), (478, 163))]  # fmt: skip
    out.append(_sheet(m, 408, 488, 131, 180, slots))
    box = _box(out, f)
    box(393, 488, 128, 129, 42, FACE)
    box(393, 488, 21, 22, 42, FACE)
    box(393, 488, 21, 129, 42, 43)
    box(408, 488, 131, 132, 90, FACE)
    box(408, 488, 179, 180, 90, FACE)
    box(408, 488, 132, 179, 90, 91)
    for q in (57, 93):
        box(394, 487, q, q + 1, 170, FACE)
    k = ib.loose(arts)
    for q in (40, 74, 109):
        x, y = on(431, q)
        out.append(geo.box("boss", (17, 7, 2), (x, y, FACE + 1), f, 0.9, 2))
    # the spring wire that holds the rails
    a = [on(*q) for q in ((412, 24), (446, 24), (452, 72), (441, 134), (438, 134))]
    b = [on(*q) for q in ((412, 24), (409, 60), (420, 134), (423, 134))]
    for w in (a, b):
        k.wire([(x, y, FACE + 4.4) for x, y in w], 1.0, "silver", 6)
    for px in (421, 440):
        x, y = on(px, 134)
        k.box(9, 3.6, 5, "silver", x, y, FACE + 1.2)
    return [*out, k.make("bits", m["print"])]


def rail(out, k, m, px, py, letter=True):
    """Blue rail, clipped to the side of a drive."""
    x0, y = on(px, py)
    x1 = on(486, 0)[0]
    pl = m["duct"]
    out.append(geo.box("rail", (x1 - x0, 10, 2.4), ((x0 + x1) / 2, y, FACE + 1.6), pl, 0.6, 1))
    out.append(geo.box("rail", (14, 14, 3.4), (x0 + 5, y, FACE + 1.6), pl, 1, 2))
    k.box(x1 - x0 - 44, 1.6, 0.05, "alloy", (x0 + x1) / 2 + 10, y + 1, FACE + 4.02)


def optical(m, arts):
    out, k = [], ib.loose(arts)
    x0, x1 = on(356, 0)[0], on(503, 0)[0]
    y0, y1 = on(0, 55.5)[1], on(0, 23)[1]
    cx, w = (x0 + x1) / 2, x1 - x0
    out.append(geo.box("cd", (w, y1 - y0, 146), (cx, (y0 + y1) / 2, 45), m["pale"], 0.6, 1))
    k.box(3, y1 - y0 - 6, 130, "header", x0 - 1, (y0 + y1) / 2, 52, floor=True)
    for z, ln in ((92, 60), (150, 21)):
        k.box(5, 9, ln, "black", x0 - 3, y0 + 12, z - ln / 2, floor=True)
    for x in (x0 + 30, x0 + 110):
        for y in (y0 + 10, y0 + 22):
            k.box(4, 4, 0.05, "black", x, y, 191.02)
    return [*out, k.make("bits", m["print"])]


def rails(m, arts):
    out, k = [], ib.loose(arts)
    rail(out, k, m, 374, 51)
    return [*out, k.make("bits", m["print"])]


def bar(m, arts):
    """Bar across the open side, with two spare green rails clipped behind it."""
    f = m["frame"]
    out = []
    box = _box(out, f)
    main = box(150, 503, 284, 297, FACE + 5.2, FACE + 6.6)
    holes = [geo.cylinder("s", 3.6, FACE - 4, FACE + 12, "z", None, on(px, 290.5), 16) for px in (240, 419)]
    geo.cut(main, holes, f)
    box(162, 486, 283.4, 284.4, FACE - 12, FACE + 6.6)
    box(162, 486, 296.6, 297.6, FACE - 12, FACE + 6.6)
    k = ib.loose(arts)
    for y, a, b in ((281, 242, 352), (299.6, 274, 384)):
        x0, x1 = on(a, 0)[0], on(b, 0)[0]
        k.box(x1 - x0, 1.8, 10, "clipgreen", (x0 + x1) / 2, on(0, y)[1], FACE - 12, floor=True)
        k.box(14, 3.4, 13, "clipgreen", x0 + 4, on(0, y)[1], FACE - 13, floor=True)
        k.box(x1 - x0 - 50, 0.8, 3, "silver", (x0 + x1) / 2 + 8, on(0, y)[1] + 1.2, FACE - 8, floor=True)
    x, y = on(494, 290.5)
    out.append(geo.prism("rib", geo.rrect(18, 9, 4, 4, x, y), "z", FACE + 6.4, FACE + 7.4, f))
    ib.screw(k, x + 3, y, FACE + 7.4, 3, 1.4)
    out.append(geo.box("clip", (24, 9, 2), (*on(172, 290.5), FACE + 6.6), f, 0.8, 2))
    return [*out, k.make("bits", m["print"])]


# --- power -------------------------------------------------------------------------------------


def supply(m, arts):
    out = []
    box = _box(out, m["pale"])
    box(161, 300, 26, 88, 40, 189, 0.6)
    k = ib.loose(arts)
    x, y = on(184, 86)
    picture(k, "supply", (x, y, 189), (78 * 0.9, 0, 0), (0, 60 * 0.9, 0), 0.05)
    x0, y0 = on(161, 88)
    x1, y1 = on(300, 26)
    for x, y in ((x0 + 5, y0 + 5), (x1 - 5, y0 + 5), (x1 - 5, y1 - 5), (x0 + 5, y1 - 5)):
        ib.screw(k, x, y, 189, 2.6, 0.8)
    for z in (62, 96, 130):
        picture(k, "perf", (x1, y0 + 12, z + 30), (0, 0, -30), (0, 28, 0), 0.05)
        picture(k, "perf", (x0 + 40 + z / 2, y0, z), (30, 0, 0), (0, 0, 28), 0.05)
    # its bundle: over the edge, to the board's 24-way socket and to the drives
    sx, sy = x1, y0 + 46
    tx, ty = on(lay.POWER[0], lay.POWER[1])
    cols = ("red", "black", "wviolet", "red", "white", "black", "orange", "red", "blue", "black", "green", "red", "wviolet", "black", "red", "black", "orange", "red", "black", "wviolet", "red", "black")  # fmt: skip
    for i, c in enumerate(cols):
        a = i * 2.4
        s, t = math.cos(a) * (2 + i * 0.36), math.sin(a) * (2 + i * 0.36)
        py = ty + (i // 2 - 5) * 4.2
        px = tx + (2.4 if i % 2 else -2.4)
        way = [(sx, sy + s, 168 + t), (sx + 14, sy + s, 168 + t), (sx + 44 + s, sy - 10, 160 + t), (sx + 76 + s * 1.5, sy - 48 + t, 136 + t), (sx + 90 + s * 1.5, sy - 90 + t * 1.6, 108 + s * 2), (px + s * 0.6, py + t * 0.4, 66), (px, py, 34), (px, py, 27)]  # fmt: skip
        k.wire(_smooth(way), 1.3, c, 6)
    k.box(12, 54, 9, "header", tx, ty, 18.7)
    k.at(sx + 1, sy, 168, ry=90)
    k.tube([(11, 0), (11, 1.6), (9.6, 1.6), (9.6, 0.4)], "black", n=20)
    k.at()
    x, y = on(352, 46)
    _molex(k, [(sx, sy + 7, 160), (sx + 16, sy + 8, 164), (x - 26, y + 2, 176), (x - 14, y, 158)], (x - 8, y - 4, 150), 1)  # fmt: skip
    return [*out, k.make("bits", m["print"])]


LEAD = (on(300, 0)[0], on(0, 88)[1] + 38, 172)  # where the disk's lead leaves the supply


def disk_lead(m, arts):
    """The lead that hangs down to the disk."""
    k = ib.loose(arts)
    x, y = on(341, 243)
    sx, sy, z = LEAD
    _molex(k, [(sx, sy, z), (sx + 20, sy - 8, 178), (sx + 34, sy - 52, 184), (x - 34, y + 90, 184), (x - 40, y + 30, 170), (x - 16, y + 4, 112)], (x - 8, y + 4, 104.6), 1)  # fmt: skip
    return [k.make("bits", m["print"])]


def _smooth(way, n=4):
    p = [geo.Vector(q) for q in way]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))  # fmt: skip
    return [*out, p[-2]]


def _molex(k, way, end, s):
    """Four wires to a white drive plug whose mouth looks towards the front."""
    x, y, z = end
    k.box(14, 9, 21, "white", x, y, z - 10.5, floor=True)
    for i, c in enumerate(("red", "black", "black", "ywire")):
        o = (i - 1.5) * 5.1
        w = [(q[0] + o * 0.3, q[1] + (i % 2) * 2.6, q[2] + o * 0.5) for q in way]
        k.wire(_smooth([*w, (x - s * 7, y, z + o)]), 1.1, c, 6)


def scsi_cable(m, arts):
    """Grey ribbon from the system board to the disk: across the disk at one end, along the board at the other."""
    k = ib.loose(arts)
    dx, dy = on(343, 241)
    bx, by = on(339, 262)
    mid = [(dx - 4, dy, 159), (dx - 14, dy - 4, 159), (dx - 40, dy - 34, 150), (dx - 52, dy - 66, 122), (dx - 40, dy - 74, 82), (bx - 16, by - 34, 46), (bx, by - 6, 32), (bx, by, 26)]  # fmt: skip
    wide = [(0, 0, 25), (0, 0, 25), (6, -5, 23), (17, -7, 16), (22, -4, 9), (24, 0, 3), (22, 0, 0), (21, 0, 0)]
    a, b = _smooth(mid, 5), _smooth(wide, 5)
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    n = len(a) - 1
    for i in range(n):
        s, t = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        pts = [a[i] - b[i], a[i] + b[i], a[i + 1] + b[i + 1], a[i + 1] - b[i + 1]]
        uv = [(u0, s), (u1, s), (u1, t), (u0, t)]
        away = (pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized() * 0.35
        for flip in (0, 1):
            q = k._add([r - away if flip else r + away for r in pts])
            idx = [q, q + 1, q + 2, q + 3]
            k.poly(idx[::-1] if flip else idx, uv[::-1] if flip else uv)
    k.box(8, 9, 54, "header", dx - 3.6, dy, 132, floor=True)
    k.box(46, 8, 12, "header", bx, by, 14.8)
    return [k.make("bits", m["print"])]


# --- case ---------------------------------------------------------------------------------------


def chassis(m, arts):
    f = m["frame"]
    out = []
    box = _box(out, f)
    box(148, 504, 10, 408, 0, 1.4)  # wall behind the boards
    box(148, 504, 10, 11.2, 0, 195)
    box(148, 504, 406.8, 408, 0, 195)
    front = box(488, 489.2, 11, 407, 1, 195)
    cuts = [geo.box("s", (8, 42, 149), (on(488, 0)[0], on(0, y)[1], 43.5), None, 0) for y in (39, 75, 111)]
    cuts.append(geo.box("s", (8, 52, 102), (on(488, 0)[0], on(0, 156)[1], 90), None, 0))
    cuts += [geo.cylinder("s", r, on(480, 0)[0], on(496, 0)[0], "x", None, (on(0, y)[1], z), 24) for y, z, r in ((219, 146, 36), (313, 86, 38), (371, 62, 25), (371, 138, 25))]  # fmt: skip
    geo.cut(front, cuts, f)
    # frame round the open side
    box(148, 504, 10, 23, 195, 196.4)
    box(148, 504, 393, 408, 195, 196.4)
    box(148, 160, 23, 393, 195, 196.4)
    box(488, 504, 23, 393, 195, 196.4)
    box(148, 504, 23, 24, 184, 195)
    box(159, 160, 24, 393, 184, 195)
    k = ib.loose(arts)
    for i, px in enumerate((189, 226, 264, 302, 340, 379, 417, 456)):  # spring clips that the side panel snaps into
        x, y = on(px, 400)
        k.box(15, 12, 0.6, "black", x, y, 196.4)
        k.box(7, 10, 2.6, "silver", x, y + 1, 196.8)
        x, y = on(px - 20 + (i % 3) * 3, 13)
        k.box(15, 5, 1.6, "header", x, y, 196.4)
        k.box(12, 3, 2.2, "silver", x, y, 196.4)
    for py in (45, 87, 125, 163, 274, 306, 342, 381):
        x, y = on(498, py)
        k.box(10, 9, 0.6, "black", x, y, 196.4)
        k.box(8, 7, 2.8, "silver", x, y, 196.6)
    for px in (150, 200, 250, 300):  # posts under the boards
        for py in (102.6, 181, 250, 307):
            k.at(*on(px + 12, py), 1.4)
            k.tube([(3, 0), (3, 6)], "alloy", n=6)
    k.at()
    return [*out, k.make("bits", m["print"])]
