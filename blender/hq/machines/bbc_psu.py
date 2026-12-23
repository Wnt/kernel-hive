"""BBC Micro power supply, Astec AA11660, and the leads it feeds the main board with.

A folded sheet of yellow passivated steel: top, front and rear, open below and at both sides. The
circuit board hangs under the top with its parts pointing down, so the inside shows when the unit
is turned over. Places from the straight views of an open unit (bbc.sources.md, "Inside"), scaled
by the holes for the three case screws, 45.1 and 136 mm apart. Its board lies in the machine as
x -200..-115, y 177..341."""

import bits
import geo
from machines import bbc_board as brd
from machines.bbc_leads import spline

X0, X1, Y0, Y1, Z0, Z1 = -200.0, -115.4, 177.0, 341.2, 3.0, 55.0
ZP = 47.0  # under side of the circuit board, where the parts stand


def sheets(m):
    s, mid, w = m["passivated"], (X0 + X1) / 2, X1 - X0
    top = geo.box("sheet", (w, Y1 - Y0, 1.0), (mid, (Y0 + Y1) / 2, Z1 - 1), s, 0.4, 1)
    front = geo.box("sheet", (w, 1.0, Z1 - Z0 - 0.6), (mid, Y0 + 0.5, Z0), s, 0.3, 1)
    for ob, size, at in ((top, (4.8, 13, 6), (Y0 + 6, Z1 - 3)), (front, (4.8, 5, 20), (Y0, Z1 - 16.5))):
        geo.cut(ob, [geo.box("t", size, (X0 + 11.8 + 8.8 * i, *at), None, 0) for i in range(8)], s)
    out = [top, front, geo.box("sheet", (w, 1.0, Z1 - Z0 - 0.6), (mid, Y1 - 0.5, Z0), s, 0.3, 1)]
    for x in (X0 + 0.5, X1 - 0.5):  # lips along the sides
        out.append(geo.box("sheet", (1.0, Y1 - Y0 - 2, 8.5), (x, (Y0 + Y1) / 2, Z1 - 9), s, 0.3, 1))
    out.append(geo.box("sheet", (63, 11, 1.0), (-161.0, Y0 + 5.8, Z0), s, 0.3, 1))
    gusset = [
        (-197, Y1 - 0.4),
        (-197, Y1 - 5),
        (-166.5, 315.2),
        (-163, 312.6),
        (-155.6, 312.6),
        (-152.1, 315.2),
        (-122, Y1 - 5),
        (-122, Y1 - 0.4),
    ]
    out.append(geo.prism("sheet", gusset, "z", Z0, Z0 + 1, s, 0.3, 1))
    for ob in out:
        brd.planar(ob, lambda f: lambda c: ((c.x + c.z + 200) / 146, (c.y + c.z - 178) / 222))
    return out


def hexnut(k, x, y):
    k.at(x, y, Z1, 15).tube(
        [(3.6, 0), (3.6, 0.9), (1.9, 0.9), (1.9, 0.3, "black"), (0.2, 0.3, "black")], "plate", "z", 6
    )


def supply(m, uv, rects, outlet):
    k = bits.Kit(uv, rects)
    k.at((X0 + X1) / 2, (Y0 + Y1) / 2, ZP).box(80, 155, 1.6, "brownpcb", y=-0.6, floor=True)
    k.at((X0 + X1) / 2, (Y0 + Y1) / 2 - 0.6, ZP - 0.02, 0, 180).label("psuboard", 80, 155)
    k.at((X0 + X1) / 2, 187, ZP + 1.63).label("psusolder", 80, 20)
    for x, y in ((-192, 327), (-123.4, 327), (-157.7, 195)):
        hexnut(k, x, y)
    k.at(-157.7, 244, Z1 + 0.05, 180).label("supply", 80, 52)
    k.at(-175, Y0 - 0.05, 25).box(28, 0.1, 10, "white")
    k.at(-160.5, Y0, 15, 0, 0, 90).screw(2.8, 0, 1.6)
    for x, y in ((-159.3, 318.1), (-138.8, 182.6), (-183.9, 182.6)):
        k.at(x, y, Z0 - 0.02, 0, 180).tube([(1.7, 0), (1.7, 0.02)], "black", "z", 12)
    parts(k)
    outlet.append(geo.box("latch", (22.5, 7, 6), (-132.5, Y0 - 1.5, 21), m["black"], 0.6, 1))
    k2 = bits.Kit(uv, rects)
    k2.at(-179, 251, ZP - 39.05, 180, 180).label("danger", 25, 17)
    return [*sheets(m), k.make("bits_psu", m["bits"]), k2.make("bits_danger", m["bits"]), *coated(m, uv), *outlet]


def spot(px, py):
    """Place on the board from the straight picture of an opened unit, 9.2 pixels to 1 mm."""
    return X0 + (py - 62) / 9.2, Y1 - (px - 75) / 9.2


def parts(k):
    """Everything on the board, seen from below: local z points down in the machine."""

    def at(x, y, z=0.0, rz=0.0):
        return k.at(x, y, ZP - z, rz, 180)

    def can(px, py, dia, h, col="cap"):
        x, y = spot(px, py)
        r = dia / 2
        at(x, y).tube(
            [(r * 0.92, 0.3), (r, 0.9), (r * 0.94, 1.8), (r, 2.6), (r, h - 0.7), (r * 0.9, h, "captop")], col, "z", 18
        )
        for t in (20, 140, 260):
            at(x, y, h + 0.02, t).box(r * 0.8, 0.35, 0.03, "capgrey", x=r * 0.4)

    # aluminium heat sink of the 5 V side, across the unit, and the one of the switching transistor
    at(-161, 222).box(72, 1.6, 41, "plate")
    at(-198, 211).box(1.4, 22, 41, "plate")
    at(-179, 291).box(38, 1.6, 34, "plate")
    at(-179, 289.8).box(35, 0.8, 32, "greenpcb")
    at(-198, 297).box(1.4, 12, 34, "plate")
    k.at(-177, 291.8, ZP - 18).tube([(12.6, 0), (12.6, 1.6), (9.8, 1.6), (9.8, 7.0), (8.6, 8.2)], "crystal", "y", 22)
    for s in (-1, 1):
        k.at(-177 + s * 14, 292, ZP - 18, 0).tube([(2.4, 0), (2.4, 1.6), (1.4, 1.6), (1.4, 3.4)], "plate", "y", 6)
    for x in (-184.5, -164.5):
        k.at(x, 219.9, ZP - 24).box(10, 4.4, 15, "transistor")
        k.at(x, 222.8, ZP - 30).tube([(2.6, 0), (2.6, 2.0), (1.3, 2.0), (1.3, 6.0)], "plate", "y", 6)
    for i in range(5):  # sleeved ends of the heavy winding
        k.at(-190 + i * 4.8, 0, 0).wire([(0, 234, ZP - 6), (0, 229.5, ZP - 5), (0, 227, ZP)], 1.4, "sleeve", 6)
    # flat-can filter choke beside the transformer, with its window
    at(-150, 249).box(12, 23, 21, "chip", z=1, taper=1.6)
    k.at(-150, 249, ZP - 22.05, 90, 180).label("window", 13, 4.6)
    for px, py, dia, h, col in (
        (660, 675, 20, 35, "cap"), (845, 662, 20, 35, "cap"), (1480, 145, 16, 32, "cap"), (1312, 205, 14.5, 29, "cap"), (1265, 310, 10.5, 22, "greencan"),
        (1438, 365, 14.5, 30, "cap"), (1412, 505, 15.5, 30, "cap"), (1410, 690, 8.5, 18, "greencan"), (632, 412, 8.5, 14, "cap"),
    ):  # fmt: skip
        can(px, py, dia, h, col)
    for px, py, col in ((1412, 262, "yellow"), (1350, 305, "red")):
        x, y = spot(px, py)
        at(x, y).tube([(3.4, 0.4), (3.6, 1.0), (3.6, 11), (3.2, 11.6)], "cap", "z", 12)
        at(x, y).tube([(1.3, 11.6), (1.3, 11.65)], col, "z", 10)
    for px, py, tilt in ((512, 520, 8), (548, 660, -10)):  # chokes: copper winding inside a black shell
        x, y = spot(px, py)
        k.at(x, y, ZP, 0, 180 + tilt).tube(
            [(6.6, 0.4), (7.0, 1.0), (7.0, 13.2), (6.4, 14.0), (5.0, 14.0), (4.9, 13.0)], "chip", "z", 18
        )
        k.label("winding", 7.4, 6.4, z=13.05)
    x, y = spot(1272, 500)
    at(x, y).tube([(2.4, 0.6), (3.4, 2.4), (3.4, 5.6), (2.2, 7.6)], "greencan", "z", 12)
    # box capacitors at the mains end, two brown discs above them
    at(-172, 301.5).box(18, 5, 12, "yellow", z=0.5, taper=0.3)
    at(-176, 314).box(14, 11, 15, "amber", z=0.5, taper=0.5)
    at(-164, 313).box(8, 11, 12, "amber", z=0.5, taper=0.5)
    at(-173, 311).box(9, 12, 0.4, "core", z=15.6)
    for x in (-193, -188):
        k.at(x, 311, ZP - 9, 90).tube([(4.8, -1.6), (8.4, -0.8), (8.4, 0.8), (4.8, 1.6)], "disc", "y", 16)
    k.at(-181, 279, ZP - 7, 80).tube([(3.6, -1.6), (5.8, -0.8), (5.8, 0.8), (3.6, 1.6)], "disc", "y", 14)
    for px in (365, 468):
        x, y = spot(px, 655)
        at(x, y).box(14, 7.4, 9, "crystal", z=0.6, taper=1.4)
    for px, col in ((1080, "film"), (1187, "film"), (1280, "amber")):
        x, y = spot(px, 662)
        at(x, y).tube([(1.4, 0.6), (2.1, 2.0), (2.1, 9.0), (1.2, 10.4)], col, "z", 10)
        at(x - 1.8, y).tube([(1.4, 0.6), (2.1, 2.0), (2.1, 9.0), (1.2, 10.4)], col, "z", 10)
    # rows of resistors: px, py, bands; the green ones are power resistors
    small = [(577, 505), (596, 505), (643, 508), (670, 508), (697, 508), (720, 508), (825, 508), (1075, 535), (1093, 535), (1115, 535), (1180, 520), (1219, 520),
             (1318, 515), (1297, 540), (1031, 655), (1207, 640), (1226, 640), (1245, 640), (1310, 640), (1330, 640), (1350, 640), (1370, 380)]  # fmt: skip
    for i, (px, py) in enumerate(small):
        k.at(*spot(px, py), ZP, 0, 180).axial(6.6, 1.15, 9.6, strip=f"res{i % 4}" if i % 5 != 4 else "rese", z=3.0, n=8)
    for px, py, turn in ((620, 510, 0), (745, 520, 0), (683, 345, 15), (1207, 180, 0)):
        k.at(*spot(px, py), ZP, turn, 180).axial(9.8, 1.75, 13.0, "greenres", z=3.4, n=10)
    for px, py in ((1225, 395), (1290, 590), (785, 495), (1105, 462)):
        at(*spot(px, py)).box(3.6, 4.4, 5.6, "transistor", z=2.0, taper=0.3)
    at(-139, 188).box(4.6, 10, 14, "transistor", z=2.0)
    for x, y in ((-181, 320), (-133.4, 321), (-163.8, 206)):
        at(x, y).screw(2.4, 0, 1.4)
    leads(k)


def leads(k):
    low = ZP - 26
    wires = [
        (
            "leadblue",
            0.95,
            [(-176, 338, 19), (-180, 327, 16), (-172, 318, 13), (-160, 313, 13), (-150, 318, 12), (-140, 327, 14)],
        ),
        ("leadblue", 0.95, [(-140, 327, 14), (-143, 316, low), (-150, 306, low + 2), (-153, 303, low + 3)]),
        ("brown", 0.95, [(-175, 338, 22), (-178, 325, 19), (-168, 316, 17), (-158, 314, 20)]),
        ("brown", 0.95, [(-140, 327, 16), (-142, 316, low + 3), (-144, 306, low + 3)]),
        (
            "leadred",
            1.0,
            [(-138, 322, low), (-128, 313, low + 2), (-128, 302, low + 6), (-138, 298, low + 10), (-144, 303, low + 4)],
        ),
        ("earth", 1.3, [(-189, 336, 28), (-195, 327, 30), (-196.4, 305, 32), (-195.8, 285, 33), (-194.5, 270, 36)]),
        ("earth", 1.0, [(-177, 339, 20), (-186, 336, 20), (-192, 332, 26)]),
        ("leadred", 0.9, [(-134, 200, 40), (-128, 188, 32), (-122, 184, 30), (-116, 181, 32)]),
        ("leadred", 0.9, [(-131, 204, 40), (-126, 190, 30), (-121, 185, 28), (-116, 182, 30)]),
        ("leadblack", 0.9, [(-137, 198, 40), (-129, 186, 28), (-122, 182, 28), (-116, 180, 30)]),
        ("leadblack", 0.9, [(-129, 206, 40), (-124, 190, 30), (-120, 184, 32), (-116, 180, 34)]),
        ("yellow", 0.9, [(-133, 196, 40), (-130, 183, 28), (-134, 180, 26)]),
        ("leadblue", 0.9, [(-136, 196, 40), (-133, 184, 28), (-138, 181, 25)]),
    ]
    for col, r, pts in wires:
        line = spline(pts)
        k.at().wire(line, r, col, 6)
        if col == "earth":  # its yellow stripe winds slowly round it
            k.wire(
                [p + geo.Vector((r * 0.5 * (1 if i % 8 < 4 else -1), 0, -r * 0.62)) for i, p in enumerate(line)],
                0.5,
                "stripe",
                4,
            )
    k.at(-191, 334.5, 26).box(6, 5, 3.4, "pin")
    k.at(-180, 326.5, 16.5, 0, 0, 0).tube([(2.9, -1.5), (2.9, 1.5)], "tie", "y", 10)
    k.at(-140, 326.5, 14.5).tube([(2.9, -1.2), (2.9, 1.2)], "tie", "y", 10)
    k.at(-119, 182.5, 31).tube([(2.7, -0.9), (2.7, 0.9)], "tie", "x", 10)


def coated(m, uv):
    """The transformer in dark glossy tape, and the see-through violet covers of the push-on tags."""
    k = bits.Kit(uv)
    k.at(-179, 251, ZP, 0, 180).box(38.5, 39, 25, "core", z=4, taper=0.4)
    k.box(38.8, 23, 31, "tape", z=3, taper=0.8)
    k.box(27, 27, 37, "tape", z=2, taper=1.6)
    for s in (-1, 1):
        k.box(20, 2.0, 1.2, "copperlit", y=s * 12.4, z=36.4)
        k.box(9, 23.4, 0.3, "copperlit", x=s * 14.5, z=33.9)
    glossy = k.make("bits_wound", m["lacquer"])
    k = bits.Kit(uv)
    low = ZP - 26
    for x, y, z in ((-153, 309, low + 3), (-144, 308, low + 3)):
        k.at(x, y, z, 0, 0, 6).tube(
            [(2.0, -8), (3.0, -6.6), (3.0, -1.5), (4.0, 0), (4.0, 8), (3.4, 9)], "pink", "y", 10
        )
    cover = k.make("bits_tagcover", m["violet"])
    return [glossy, cover]
