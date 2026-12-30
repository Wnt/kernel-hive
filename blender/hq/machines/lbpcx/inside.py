"""Inside of the Canon LBP-CX, millimetres, machine axes. Places in depth and height from the cross-section (service manual, figure 1-6), places across
from the photos on pages A-23 and A-24 and the plates of the parts catalogue. Chips, wire runs and small brackets are an estimate.
"""

import math

import pipeline as pl
from machines.lbpcx import inart as lbpcx_inart
from machines.gould5000.inside import bar
from machines.ibm5160.boards import chips, Kit, sheet, small

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def metals(a):
    return {"bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/cx_inside.png")}


def slab(k, pts, z0, z1, col):
    """Flat piece with the outline pts (x, y), counter-clockwise from above."""
    n = len(pts)
    a, b = (k._add([(x, y, z) for x, y in pts]) for z in (z0, z1))
    k.poly([a + i for i in reversed(range(n))], col)
    k.poly([b + i for i in range(n)], col)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i], col)


def fence(k, pts, z0, z1, t, col):
    """Walls along a closed outline."""
    for (x0, y0), (x1, y1) in zip(pts, [*pts[1:], pts[0]], strict=True):
        k.at((x0 + x1) / 2, (y0 + y1) / 2, z0, math.degrees(math.atan2(y1 - y0, x1 - x0))).box(
            math.dist((x0, y0), (x1, y1)) + t, t, z1 - z0, col, floor=True
        )
    k.at()


def rod(k, x0, x1, y, z, r, col, n=14):
    k.at(0, y, z).tube([(r, x0), (r, x1)], col, "x", n)
    k.at(x0, y, z).tube([(0, -0.05), (r, -0.05)], col, "x", n)
    k.at(x1, y, z).tube([(r, 0.05), (0, 0.05)], col, "x", n)
    k.at()


def gear(k, x, y, z, r, w, col="gear", teeth=24):
    """Toothed wheel on an axis along x."""
    pts = []
    for i in range(teeth):
        for f, q in ((0.0, r), (0.4, r), (0.55, r - 1.8), (0.95, r - 1.8)):
            t = 2 * math.pi * (i + f) / teeth
            pts.append((y + q * math.cos(t), z + q * math.sin(t)))
    bar(k.at(), pts, x - w / 2, x + w / 2, col)
    rod(k, x - w / 2 - 2.5, x + w / 2 + 2.5, y, z, 4.5, "zinc", 10)


def label(k, name, c, w, right, up):
    r, asp = k.rects[name]
    h = w / asp
    k.at()
    k.quad(
        [
            tuple(c[i] + sx * w / 2 * right[i] + sy * h / 2 * up[i] for i in range(3))
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ],
        r,
    )


def lower(m, arts):
    """Lower main body: dark deck over the cassette's well, side blocks, guide of the paper from below, transformer under the deck on the left."""
    k = Kit(arts)
    for x0, x1, y0, y1 in ((-222, 222, -150, 40), (-222, 222, 100, 160), (-222, -66, 40, 100), (176, 222, 40, 100)):
        k.at((x0 + x1) / 2, (y0 + y1) / 2, 70).box(x1 - x0, y1 - y0, 3, "deck", floor=True)
    k.at(-172, -118, 73).box(94, 100, 41, "deck", taper=1)
    k.at(-160, 40, 73).box(70, 150, 24, "deck", taper=1)
    for i in range(6):
        k.at(-160, -20 + 24 * i, 97).box(58, 3, 6, "dark2")
    k.at(206, 32, 73).box(30, 236, 27, "deck", taper=0.6)
    label(k, "caution", (206, 40, 100.15), 35, (0, 1, 0), (-1, 0, 0))
    for s in (-1, 1):
        k.at(s * 214, 158, 73).box(8, 12, 41, "zinc")
    k.at()
    bar(k, [(108, 73), (112, 73), (140, 92), (162, 100), (162, 103), (138, 95)], -70, 145, "dark2")
    rod(k, -70, 145, 131, 84, 7, "rubber")
    for y in (-60, 60):  # rails of the cassette
        for x in (-97.5, 170.5):
            k.at(x, y, 9).box(2.6, 116, 6, "zinc")
    k.at(-152, 104, 12).box(78, 78, 50, "lam", taper=0.5)
    for s in (-1, 1):
        k.at(-152, 104 + 46 * s, 20).box(46, 13, 34, "copper2", floor=True)
    k.at(-160, -90, 9).box(100, 120, 2, "zinc")
    for y in (-120, -80):
        k.at(-160, y, 11).can(34, 48, "bluecan")
    return [k.make("bits_lower", m["bits"], 30)]


def upper(m, arts):
    """Upper main body: plate that carries laser and controller, side frames, rails of the cartridge, fan and its duct."""
    k = Kit(arts)
    k.at(50, 24, 210).box(328, 350, 2, "plate", floor=True)
    for x, y, w, d in ((-160, -130, 96, 40), (-160, 190, 96, 16)):
        k.at(x, y, 210).box(w, d, 2, "plate", floor=True)
    k.at(-115, 10, 126).box(2, 300, 84, "plate", floor=True)
    for x in (-213, 213):
        k.at(x, -131, 126).box(2, 38, 84, "plate", floor=True)
        k.at(x, 170, 152).box(2, 56, 58, "plate", floor=True)
        k.at(x, 160, 136).box(3, 22, 18, "zinc", floor=True)
    k.at(50, -152, 172).box(328, 2, 38, "plate", floor=True)
    k.at(50, 197, 166).box(328, 2, 44, "plate", floor=True)
    k.at()
    bar(k, [(-92, 124), (-86, 124), (-86, 138), (-92, 138)], -112, 212, "dark2")
    bar(k, [(102, 140), (110, 140), (110, 158), (102, 158)], -112, 212, "dark2")
    bar(k, [(-148, 158), (-114, 158), (-114, 161), (-145, 161), (-145, 206), (-148, 206)], -104, 206, "dark2")  # duct
    k.at(0, -128, 183).tube([(17, -96), (17, 96)], "dark2", "x", 18)
    for i in range(12):
        t = 2 * math.pi * i / 12
        k.at(0, -128 + 17.5 * math.cos(t), 183 + 17.5 * math.sin(t), 0, 0, math.degrees(t)).box(192, 1.6, 4, "dark")
    rod(k, 98, 134, -128, 183, 15, "motor", 18)
    rod(k, -104, 98, -128, 183, 3, "zinc", 8)
    for y in range(-60, 180, 30):
        k.at(206, y, 212).screw(2.6)
    return [k.make("bits_upper", m["bits"], 30)]


def fixing(m, arts):
    """Fixing unit: lamp inside the upper roller, soft lower roller, grey cover with two rows of slots."""
    k = Kit(arts)
    x0, x1 = -106, 178
    cover = [
        (-172, 94),
        (-151, 94),
        (-151, 97),
        (-168, 97),
        (-168, 126),
        (-158, 142),
        (-104, 142),
        (-96, 132),
        (-96, 122),
        (-92, 122),
        (-92, 134),
        (-102, 145),
        (-160, 145),
        (-172, 128),
    ]
    bar(k, cover, x0, x1, "fixgrey")
    for x in (x0 + 2, x1 - 2):
        k.at()
        bar(
            k,
            [(-149, 76), (-94, 76), (-94, 121), (-103, 141), (-157, 141), (-167, 126), (-167, 98), (-149, 98)],
            x - 1.5,
            x + 1.5,
            "zinc",
        )
    k.at(36, -121, 74).box(284, 54, 2, "zinc", floor=True)
    for y in (-147, -117):
        for i in range(26):
            if not (y == -117 and 8 <= i <= 17):
                k.at(-88 + 10 * i, y, 145.02).box(3, 20, 0.12, "slot")
    label(k, "hot", (36, -117, 145.2), 66, X, Y)
    rod(k, x0 - 6, x1 + 6, -127, 117, 12.5, "teflon", 22)
    rod(k, x0 - 4, x1 + 4, -133, 91.6, 12.5, "silicone", 22)
    gear(k, x0 - 9, -127, 117, 16, 5)
    rod(k, x0 - 14, x0 - 6, -127, 117, 3, "wwhite", 10)
    for x in range(-90, 175, 26):
        rod(k, x, x + 12, -160, 103, 6, "rubber", 12)
    return [k.make("bits_fixing", m["bits"], 30)]


def transfer(m, arts):
    """Transfer corona in its trough, guides, belts to the fixing unit, registration rollers."""
    k = Kit(arts)
    x0, x1 = -88, 164
    k.at()
    bar(k, [(-84, 75), (84, 75), (84, 77.5), (-84, 77.5)], x0, x1, "zinc")
    bar(k, [(-82, 77.5), (-12, 77.5), (-6, 90), (-12, 91), (-78, 86), (-82, 84)], x0 + 4, x1 - 4, "deck")
    for x in range(-70, 150, 24):
        bar(k, [(-80, 85.4), (-12, 90.6), (-12, 92.6), (-80, 87.4)], x, x + 2, "dark2")
    bar(k, [(7, 78), (25, 78), (25, 103), (23, 103), (23, 82), (9, 82), (9, 103), (7, 103)], x0 + 2, x1 - 2, "alu")
    rod(k, x0 + 2, x1 - 2, 16, 96, 0.35, "brass", 5)
    for x in (x0 + 5, x1 - 5):
        k.at(x, 16, 82).box(8, 13.6, 20, "green")
    k.at()
    bar(k, [(29, 78), (32, 78), (32, 96), (60, 103), (60, 105), (29, 98)], x0 + 2, x1 - 2, "deck")
    rod(k, x0 + 6, x1 - 6, 68, 104, 5.6, "rubber")
    rod(k, x0 + 6, x1 - 6, 68, 115.4, 5.6, "zinc")
    for x in (x0 + 2, x1 - 2):
        bar(k.at(), [(58, 77), (80, 77), (80, 119), (62, 119), (61, 106), (58, 104)], x - 1.2, x + 1.2, "zinc")
    gear(k, x0 - 4, 68, 104, 10, 5, teeth=18)
    return [k.make("bits_transfer", m["bits"], 30)]


def pickup(m, arts):
    """Pickup roller with its flat side, on a shaft with a clutch, hung from a bracket."""
    k = Kit(arts)
    prof = [(14 * math.cos(t), 14 * math.sin(t)) for t in [math.radians(a) for a in range(-215, 36, 14)]]
    for x in (-10, 54):
        bar(k.at(), [(70 + y, 56 + z) for y, z in prof], x, x + 30, "rubber")
    rod(k, -56, 166, 70, 56, 4, "zinc", 12)
    rod(k, -54, -34, 70, 56, 13, "gear", 20)
    rod(k, -34, -28, 70, 56, 10, "copper2", 16)
    k.at(55, 70, 70.4).box(226, 52, 2, "zinc", floor=True)
    for x in (-24, 162):
        k.at(x, 70, 44).box(2, 22, 27, "zinc", floor=True)
    return [k.make("bits_pickup", m["bits"], 30)]


def controller(m, arts):
    b = lbpcx_inart.boards()[0]
    q = Kit(arts, (-132, -168, 222), (X, Y, Z))
    sheet(q, b)
    chips(q, b)
    small(q, b)
    for i in range(4):
        q.at(26 + 40 * i, 8, 0).box(30, 7, 9, "wwhite")
    for x, y in ((6, 6), (234, 6), (6, 142), (234, 142)):
        q.at(x, y, -9.4).tube([(3, 0), (3, 7.8)], "brass", "z", 8)
        q.at(x, y, 0).screw(3)
    return [q.make("bits_dc", m["bits"])]


LASER = [(-81, -6), (164, -6), (164, 40), (132, 100), (96, 196), (-26, 196), (-60, 100), (-81, 40)]


def scanner(m, arts):
    """Laser scanner unit: laser with its lens, six-faced mirror on its motor, two lenses, long mirror that throws the beam down to the drum."""
    k = Kit(arts)
    k.at()
    slab(k, LASER, 213.4, 216, "alu")
    fence(k, LASER, 216, 248, 2.4, "alu")
    k.at(35, 158, 216).tube([(27, 0), (27, 9), (12, 9.2), (12, 13)], "motor", "z", 24)
    k.at()
    slab(
        k,
        [(35 + 19 * math.cos(math.radians(60 * i)), 158 + 19 * math.sin(math.radians(60 * i))) for i in range(6)],
        229,
        237,
        "mirror",
    )
    k.at(35, 158, 237).tube([(6, 0), (6, 3), (0, 3.2)], "zinc", "z", 12)
    k.at(38, 108, 216).box(66, 11, 24, "glass", taper=0.8)
    k.at(40, 84, 216).box(100, 14, 24, "glass", taper=0.8)
    for x in (2, 74):
        k.at(x, 108, 216).box(5, 18, 26, "zinc")
    for x in (-13, 93):
        k.at(x, 84, 216).box(5, 20, 26, "zinc")
    k.at(41, 14, 218, 0, 0, 45).box(226, 3, 26, "mirror")
    for x in (-74, 157):
        k.at(x, 14, 216).box(3, 26, 26, "zinc")
    k.at(134, 91, 231, 26).tube([(0, -26), (11, -26), (11, 8), (16, 8), (16, 24), (0, 24.1)], "brass", "x", 18)
    k.at(158, 102, 231, 26).box(2, 30, 26, "pcbg", z=-13)
    return [k.make("bits_laser", m["bits"], 30)]


def scanner_cover(m, arts):
    k = Kit(arts)
    k.at()
    slab(k, LASER, 249.4, 251, "plate")
    for x, y in ((-72, 4), (155, 4), (155, 38), (88, 186), (-20, 186), (-72, 38)):
        k.at(x, y, 251).screw(3)
    label(k, "laser", (42, 90, 251.15), 60, X, Y)
    return [k.make("bits_laser_cover", m["bits"], 30)]


def supply(m, arts):
    """Low voltage supply, left at the rear, above the main motor."""
    b = lbpcx_inart.boards()[1]
    q = Kit(arts, (-212, 58, 224), (X, Y, Z))
    sheet(q, b)
    chips(q, b)
    small(q, b)
    for y in (30, 96):
        q.at(10, y, 0).box(14, 56, 44, "alu")
        for i in range(6):
            q.at(19, y - 25 + 10 * i, 4).box(6, 1.6, 38, "alu")
    for x, y, d, h in ((42, 40, 25, 40), (42, 72, 25, 40), (70, 60, 18, 30), (70, 84, 18, 30), (46, 112, 22, 34)):
        q.at(x, y, 0).can(d, h, "bluecan")
    q.at(92, 112, 0).box(34, 30, 28, "lam", taper=0.5)
    q.at(92, 112, 4).box(24, 38, 20, "copper2")
    for i in range(3):
        q.at(24 + 40 * i, 134, 0).box(30, 7, 9, "wwhite")
    return [q.make("bits_psu", m["bits"])]


def motor(m, arts):
    """Main motor and the wheels that drive rollers, drum and pickup from it, with the high voltage unit in front of it: one frame on the left."""
    k = Kit(arts)
    k.at(-165, 85, 165).tube([(0, -37), (34, -37), (36, -34), (36, -8), (34, -5), (0, -5)], "motor", "x", 28)
    k.at(-165, 85, 165).tube([(0, -4.9), (24, -4.9), (24, 0)], "zinc", "x", 20)
    k.at(-163, 40, 128).box(2, 176, 78, "zinc", floor=True)
    for y, z, r, n in ((85, 165, 9, 12), (58, 160, 20, 28), (20, 163, 21, 28), (-14, 150, 17, 24), (112, 152, 17, 24)):
        gear(k, -150 if n != 28 or y < 40 else -156, y, z, r, 5 if n != 12 else 14, "gear", n)
    k.at(-190, -18, 132).box(48, 62, 60, "fixgrey", taper=1)
    for i in range(3):
        k.at(-176 - 13 * i, -50, 176).tube([(4, 0), (4, 6)], "wred", "y", 10)
    return [k.make("bits_motor", m["bits"], 30)]
