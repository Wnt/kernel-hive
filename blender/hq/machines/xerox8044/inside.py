"""The engine of the Xerox 8044 printer: laser scanner, developer, drum, fuser, paper transport, belt drive, fan, power supply, boards.

Which units there are, and roughly where, is from the service manual 600P88767 (figures 2-6, 2-8, 2-11 to 2-14, 2-16 and 2-18). Every size and
nearly every form is an ESTIMATE: the drawings show only their outsides. The paper leaves a cassette to the right, turns over at the
right-hand side, passes under the drum to the left and leaves through the fuser into the output bin.
"""

import math

import geo
from machines.xerox8044 import layout as lay
from machines.ibm5160.boards import chips, Kit, sheet, small
from machines.xerox8044.case import bar, painted, plate, slab

W, T, FP, RP = lay.W, lay.SIDE_T, lay.FP, lay.RP


def roll(k, x, z, r, y0, y1, col, n=20, shaft=0.0, out=8.0):
    """Roller along y with its shaft."""
    k.at(x, 0, z).tube([(r - 0.8, y0), (r, y0 + 0.8), (r, y1 - 0.8), (r - 0.8, y1)], col, "y", n)
    if shaft:
        k.tube([(shaft, y0 - out), (shaft, y1 + out)], "plate", "y", 10)


def frame(m, arts):
    """Rear plate, rails, the guide that turns the paper over at the right side."""
    k = Kit(arts)
    w = W - T - 2
    ob = slab("rearplate", (-w, w), (RP, RP + 2.5), (62, 834), None)
    fx, fz, fr = lay.FAN
    holes = [
        geo.cylinder("c", fr - 14, RP - 9, RP + 9, "y", None, (fx, fz), 32),
        slab("c", (110, 250), (RP - 9, RP + 9), (150, 270), None),
    ]
    geo.cut(ob, holes)
    out = [painted(ob, arts, "innerlight", m["sheet"])]
    for s in (-1, 1):
        for z in (62, 360, 816):
            plate(k, tuple(sorted((s * w, s * (w - 14)))), (FP + 3.5, RP - 0.5), (z, z + 14), "inner")
        for y in (FP + 3.5, RP - 14.5):
            plate(k, tuple(sorted((s * w, s * (w - 14)))), (y, y + 14), (76, 816), "inner")
    # runners of the cassettes
    for (x0, x1, z0, _), *_ in lay.TRAYS:
        for a, b in ((x0 - 8, x0 - 2), (x1 + 2, x1 + 8)):
            plate(k, (a, b), (FP + 3.5, RP - 0.5), (z0 - 4, z0 - 1), "steelgrey")
    arc = [(170 + 52 * math.cos(math.radians(q)), 532 + 46 * math.sin(math.radians(q))) for q in range(-80, 81, 20)]
    for i in range(len(arc) - 1):  # the paper turns over here
        (a, b), (c, d) = arc[i], arc[i + 1]
        n = k.at()._add(
            [
                (a, -160, b),
                (c, -160, d),
                (c, 160, d),
                (a, 160, b),
                (a + 1.4, -160, b),
                (c + 1.4, -160, d),
                (c + 1.4, 160, d),
                (a + 1.4, 160, b),
            ]
        )
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3)):
            k.poly([n + j for j in f], "steelgrey")
    out.append(k.make("bits_frame", m["sheet"]))
    return out


def scanner(m, arts):
    """ROS, the raster output scanner: a closed cast box with laser, polygon mirror housing and its own fans of light downwards."""
    x0, x1, z0, z1 = lay.SCANNER
    k = Kit(arts)
    body = slab("bits_scanbox", (x0, x1), (-205, 205), (z0, z1 - 8), None, 3, 1)
    out = [painted(body, arts, "cast2", m["sheet"])]
    plate(k, (x0 + 4, x1 - 4), (-201, 201), (z1 - 8, z1 - 4), "cast")
    for x in (x0 + 12, x1 - 12):
        for y in (-190, -64, 64, 190):
            k.at(x, y, z1 - 4).screw(4)
    k.at(-160, 120, z1 - 4).tube([(44, 0), (44, 3), (40, 4)], "black", "z", 28)
    for i in range(6):
        k.at(-160, 120, z1).box(70 - 4 * abs(2 * i - 5), 2, 3, "sheetblack", y=(i - 2.5) * 11)
    k.at(40, 0, z1 - 4).box(70, 250, 3.4, "warn", taper=0.4)  # plate over the mirrors
    k.box(60, 236, 0.4, "cast", z=3.4)
    k.at(75, 0, z0 - 1.2).box(12, 300, 1.4, "glass", floor=True)  # exit slit above the drum
    plate(k, (x0 + 20, x0 + 90), (-205.1 - 34, -205), (z0 + 12, z0 + 40), "motor")
    plate(k, (x0 + 100, x0 + 130), (-205.1 - 12, -205), (z0 + 14, z0 + 32), "nylon")
    out.append(k.make("bits_scanner", m["sheet"]))
    return out


def developer(m, arts):
    """Developer module after figures 2-11 to 2-14: long housing, magnetic roll, gears at the rear end, latch, hose, with its toner hopper."""
    k = Kit(arts)
    y0, y1 = -190.0, 190.0
    prof = [
        (136, 598),
        (232, 590),
        (246, 606),
        (246, 690),
        (228, 700),
        (150, 700),
        (150, 662),
        (142, 654),
        (142, 640),
        (136, 610),
    ]
    k.at()
    bar(k, prof, y0, y1, "fusergrey")
    roll(k, 134, 632, 16, y0 + 12, y1 - 12, "steelgrey", 24)
    bar(k, [(160, 700), (240, 700), (252, 758), (150, 758)], -150, 150, "toner")
    plate(k, (146, 256), (-154, 154), (758, 763), "black")
    plate(k, (180, 220), (-30, 30), (763, 766), "strip")
    for y in (y0 - 3, y1):
        bar(
            k,
            [(130, 594), (240, 586), (250, 604), (250, 694), (232, 704), (146, 704), (146, 664), (130, 652)],
            y,
            y + 3,
            "steelgrey",
        )
    for x, z, r in ((134, 632, 15), (168, 640, 21), (204, 628, 17), (222, 662, 19)):  # gears
        k.at(x, 0, z).tube([(r, y1 + 3.4), (r, y1 + 11)], "nylon", "y", 22)
        k.tube([(r * 0.55, y1 + 11), (r * 0.55, y1 + 12.5)], "white", "y", 14)
        k.tube([(3, y1 + 11), (3, y1 + 16)], "plate", "y", 8)
    plate(k, (172, 212), (y0 - 14, y0 - 3), (650, 672), "lever")  # latch
    k.at(192, y0 - 14, 661).tube([(7, -8), (8, -6), (8, 0)], "black", "y", 14)
    k.at().lead([(226, y0 - 2, 610), (232, y0 - 22, 600), (238, y0 - 26, 560), (236, y0 - 18, 530)], 7, "black", 10)
    plate(k, (246, 252), (-60, 60), (630, 650), "strip")  # handle
    return [k.make("bits_developer", m["sheet"])]


def drum(m, arts):
    """Drum module: the photoreceptor drum with its end plates, charge wire and cleaner."""
    x, z, r = lay.DRUM
    k = Kit(arts)
    roll(k, x, z, r, -152, 152, "drum", 44)
    for a, b in ((-160, -153), (153, 160)):
        k.at(x, 0, z).tube([(r - 3, a), (r - 2, a + 0.6), (r - 2, b - 0.6), (r - 3, b)], "black", "y", 40)
    k.tube([(6, -178), (6, 176)], "plate", "y", 14)
    k.tube([(16, -172), (18, -170), (18, -161)], "nylon", "y", 20)
    for y in (-166, 164):
        bar(
            k.at(),
            [(x - 36, z - 6), (x + 8, z - 12), (x + 14, z + 8), (x + 12, z + 45), (x - 30, z + 45)],
            y,
            y + 2.4,
            "steelgrey",
        )
    bar(k.at(), [(x - 22, z + 41.5), (x + 8, z + 41.5), (x + 8, z + 46), (x - 22, z + 46)], -160, 160, "black")
    bar(k.at(), [(x - 42, z + 14), (x - 32, z + 28), (x - 26, z + 40), (x - 40, z + 40)], -160, 160, "fusergrey")
    return [k.make("bits_drum", m["sheet"])]


def fuser(m, arts):
    """Fuser after figure 2-16: a slotted cage round a heat roll and a pressure roll."""
    k = Kit(arts)
    x0, x1, z0, z1 = -50.0, 28.0, 604.0, 694.0
    y0, y1 = FP + 8, 190.0
    roll(k, -11, 672, 17, y0 + 16, y1 - 8, "teflon", 26)
    roll(k, -11, 637, 17.5, y0 + 16, y1 - 8, "rust", 26)
    n = 12
    for i in range(n):
        y = y0 + 14 + (y1 - y0 - 24) * i / (n - 1)
        plate(k, (x0 + 2, x1 - 2), (y - 7, y + 7), (z1 - 2, z1), "fusergrey")
        plate(k, (x1 - 2, x1), (y - 7, y + 7), (z0 + 44, z1 - 2), "fusergrey")
    for z in (z0, z0 + 40, z1 - 6):
        plate(k, (x1 - 2, x1), (y0, y1), (z, z + 6), "fusergrey")
    plate(k, (x0, x1), (y0, y1), (z0, z0 + 2), "fusergrey")
    for a in (x0, x1 - 2):
        plate(k, (a, a + 2), (y0, y1), (z0, z0 + 12), "fusergrey")
    for y in (y0, y1 - 2):
        plate(k, (x0, x1), (y, y + 2), (z0, z1), "steelgrey")
    # front end: slotted face and handle
    for i in range(6):
        plate(k, (x0 + 8 + 11 * i, x0 + 13 + 11 * i), (y0 - 0.6, y0), (650, 686), "black")
    plate(k, (x0 + 10, x1 - 10), (y0 - 7, y0), (616, 634), "green")
    return [k.make("bits_fuser", m["sheet"])]


def transport(m, arts):
    """Paper transport under drum and fuser: belts over rolls, feed rolls of both cassettes, knob to turn it by hand."""
    k = Kit(arts)
    y0, y1 = FP + 10, 200.0
    bar(
        k.at(),
        [(-124, 500), (126, 500), (126, 548), (100, 566), (34, 572), (-56, 588), (-124, 588)],
        y0,
        y0 + 3,
        "steelgrey",
    )
    bar(
        k.at(),
        [(-124, 500), (126, 500), (126, 548), (100, 566), (34, 572), (-56, 588), (-124, 588)],
        y1 - 3,
        y1,
        "steelgrey",
    )
    plate(k, (-122, 124), (y0 + 3, y1 - 3), (500, 503), "steelgrey")
    for x, z, r in ((90, 552, 9), (-48, 574, 9)):
        roll(k, x, z, r, y0 + 6, y1 - 6, "rubber", 16, 3, 5)
    s = math.atan2(574 - 552, -48 - 90)
    nx, nz = math.sin(s) * -9.8, math.cos(s) * 9.8
    if nz < 0:
        nx, nz = -nx, -nz
    for i in range(6):
        y = y0 + 40 + 62 * i
        bar(
            k.at(),
            [(-48 + nx, 574 + nz - 1.2), (90 + nx, 552 + nz - 1.2), (90 + nx, 552 + nz), (-48 + nx, 574 + nz)],
            y,
            y + 22,
            "belt",
        )
    roll(k, 104, 520, 13, -60, 60, "rubber", 20, 4, 130)
    roll(k, 60, 512, 7, y0 + 4, y1 - 4, "plate", 14)
    k.at(108, 0, 528).tube([(13, y0 - 22), (15, y0 - 20), (15, y0 - 5), (13, y0 - 3)], "green", "y", 20)
    k.tube([(4, y0 - 4), (4, y0 + 4)], "plate", "y", 10)
    plate(k, (-96, -40), (y0 - 5, y0), (536, 552), "green")
    for i in range(5):
        plate(k, (-110 + 44 * i, -84 + 44 * i), (y0 - 0.5, y0), (508, 524), "black")
    return [k.make("bits_transport", m["sheet"])]


def drive(m, arts):
    """Main motor and the long toothed belt over its pulleys, on the rear plate: figure 2-6."""
    k = Kit(arts)
    p = lay.PULLEYS
    y0, y1 = RP + 8, RP + 20
    x, z, r = p["motor"]
    k.at(x, 0, z).tube([(38, RP + 3), (42, RP + 5), (42, RP + 6), (6, RP + 6.4), (6, y1 + 3)], "motor", "y", 28)
    for n, (x, z, r) in p.items():
        k.at(x, 0, z).tube(
            [
                (r + 2.4, y0 - 1.6),
                (r + 2.4, y0 - 0.6),
                (r, y0 - 0.5),
                (r, y1 + 0.5),
                (r + 2.4, y1 + 0.6),
                (r + 2.4, y1 + 1.6),
            ],
            "nylon" if r < 30 else "alu",
            "y",
            24,
        )
        if n != "motor":
            k.tube([(5, RP + 3), (5, y1 + 4)], "plate", "y", 10)
    loop = around([p[n] for n in ("motor", "a", "e", "f", "b", "c", "d")])
    rows = [k.at()._add([(q[0] + d * q[2], y, q[1] + d * q[3]) for d in (0.2, 1.8) for y in (y0, y1)]) for q in loop]
    for a, b in zip(rows, [*rows[1:], rows[0]], strict=True):
        for f in (
            (a, a + 1, b + 1, b),
            (a + 3, a + 2, b + 2, b + 3),
            (a + 2, a, b, b + 2),
            (a + 1, a + 3, b + 3, b + 1),
        ):
            k.poly(list(f), "belt")
    bar(k.at(), [(60, 290), (214, 290), (214, 310), (60, 310)], RP + 3, RP + 5, "steelgrey")
    return [k.make("bits_drive", m["sheet"])]


def around(wheels, n=7):
    """Outline of a belt round wheels (x, z, r) that stand in counter-clockwise order: points with their outward direction."""
    out = []
    for i, (x, z, r) in enumerate(wheels):
        a, b = wheels[i - 1], wheels[(i + 1) % len(wheels)]

        def tangent(p, q):
            t, d = math.atan2(q[1] - p[1], q[0] - p[0]), math.dist(p[:2], q[:2])
            return t - math.pi / 2 + math.asin((q[2] - p[2]) / d) * -1

        t0, t1 = tangent(a, (x, z, r)), tangent((x, z, r), b)
        while t1 < t0 - 1e-6:
            t1 += 2 * math.pi
        if t1 - t0 > math.pi * 1.5:  # an inward corner: the belt only touches
            t1 = t0
        for j in range(n):
            q = t0 + (t1 - t0) * j / (n - 1)
            out.append((x + r * math.cos(q), z + r * math.sin(q), math.cos(q), math.sin(q)))
    return out


def fan(m, arts):
    """The big round blower at the upper right as seen from the rear, figure 2-6."""
    x, z, r = lay.FAN
    k = Kit(arts)
    y0, y1 = RP + 3, RP + 31
    n = 36
    ring = [
        [(x + q * math.cos(2 * math.pi * i / n), y, z + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for q, y in ((r, y0), (r, y1), (r - 9, y1), (r - 9, y0))
    ]
    idx = [k.at()._add(p) for p in ring]
    for a, b in zip(idx, [*idx[1:], idx[0]], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "sheetblack")
    k.at(x, 0, z).tube([(32, y0 + 2), (34, y0 + 4), (34, y1 - 5), (30, y1 - 3)], "black", "y", 26)
    for i in range(7):
        k.at(x, (y0 + y1) / 2, z, 0, -360 / 7 * i, 0)
        a, b, t = 33, r - 12, 0.9
        v = [(a, -7, -8), (b, -9, -17), (b, 9, 17), (a, 7, 8)]
        q = k._add([(p, s - t, u) for p, s, u in v] + [(p, s + t, u) for p, s, u in v])
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2)):
            k.poly([q + c for c in f], "sheetblack")
    for s in (0, 60, 120):
        k.at(x, y1 - 1.5, z, 0, s, 0).box(2 * r - 14, 2.4, 6, "steelgrey", floor=True, z=-3)
    return [k.make("bits_fan", m["sheet"])]


def psu(m, arts):
    """Low voltage supply at the bottom: figure 2-8 gives its place."""
    x0, x1, z0, z1 = lay.PSU
    y0, y1 = FP + 6, 120.0
    k = Kit(arts)
    plate(k, (x0, x1), (y0, y1), (z0, z0 + 2.5), "steelgrey")
    plate(k, (x0, x0 + 2), (y0, y1), (z0, z0 + 60), "steelgrey")
    plate(k, (x1 - 2, x1), (y0, y1), (z0, z0 + 60), "steelgrey")
    plate(k, (x0, x1), (y0, y0 + 2), (z0, z1), "innerlight")
    xm = (x0 + x1) / 2
    for i in range(5):
        plate(k, (xm - 70 + 30 * i, xm - 52 + 30 * i), (y0 - 0.5, y0), (z0 + 96, z0 + 134), "black")
    plate(k, (xm - 34, xm + 34), (y0 - 8, y0), (z0 + 40, z0 + 56), "black")
    k.at(xm - 40, y0 + 78, z0 + 2.5).box(88, 104, 92, "lam", taper=0.5)
    for s in (-1, 1):
        k.at(xm - 40, y0 + 78 + s * 60, z0 + 14).box(
            56, 17, 66, "copper2" if "copper2" in k.uv else "phenolic", floor=True
        )
        e = 8.9 * s
        k.quad([(-27, e, 4), (27, e, 4), (27, e, 62), (-27, e, 62)][:: 1 if s < 0 else -1], "copper")
    for i in range(6):
        k.at(xm - 62 + 56 * (i % 2), y0 + 196 + 56 * (i // 2), z0 + 2.5).can(48, 104, "capblue")
        for s in (-1, 1):
            k.at(xm - 62 + 56 * (i % 2) + 9 * s, y0 + 196 + 56 * (i // 2), z0 + 106.5).tube(
                [(3, 0), (3, 4)], "brass", "z", 8
            )
    k.at(xm + 62, 20, z0 + 2.5).box(46, 170, 100, "cast2")
    k.quad([(-22, 84, 100.2), (-22, -84, 100.2), (22, -84, 100.2), (22, 84, 100.2)], "fins")
    k.at(xm + 58, y0 + 74, z0 + 2.5).box(40, 90, 26, "phenolic")
    for i in range(7):
        k.at(xm + 58, y0 + 38 + 12 * i, z0 + 28.5).screw(3, 0, 2)
    return [k.make("bits_psu", m["sheet"])]


def boards(m, arts):
    """Card cage at the lower right: number and layout of the boards are an estimate, so the chips carry no names."""
    b = lay.board()
    out = []
    cage = Kit(arts)
    for z in (88, 350):
        plate(cage, (74, 250), (-222, 4), (z, z + 3), "steelgrey")
        for x in (92, 130, 168, 206):
            plate(cage, (x - 3, x + 1.6), (-220, 2), ((z + 3, z + 6) if z < 100 else (z - 3, z)), "nylon")
    for y in (-222, 2):
        for x in (74, 247):
            plate(cage, (x, x + 3), (y, y + 2), (91, 350), "steelgrey")
    out.append(cage.make("bits_cage", m["sheet"]))
    axes = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # a to the rear, h up, parts to the right
    for x in (92, 130, 168, 206):
        k = Kit(arts, (x, -206, 99), axes)
        sheet(k, b)
        chips(k, b)
        small(k, b)
        k.at(95, 234, 1).box(120, 8, 9, "nylon")
        out.append(k.make("bits_board", m["sheet"]))
    return out


def closed_engine(m, arts):
    """What shows through the front plate when only the door is open: the front ends of fuser, drum and transport."""
    x, z, r = lay.DRUM
    k = Kit(arts)
    y0 = FP + 8
    plate(k, (-50, 28), (y0, y0 + 24), (604, 694), "steelgrey")
    for i in range(6):
        plate(k, (-42 + 11 * i, -37 + 11 * i), (y0 - 0.6, y0), (650, 686), "black")
    plate(k, (-40, 18), (y0 - 7, y0), (616, 634), "green")
    k.at(x, 0, z).tube([(r - 3, y0 + 14), (r - 2, y0 + 15), (r - 2, y0 + 25)], "black", "y", 28)
    k.tube([(16, y0 + 4), (18, y0 + 6), (18, y0 + 14)], "nylon", "y", 18)
    y0 = FP + 10
    bar(
        k.at(),
        [(-124, 500), (126, 500), (126, 548), (100, 566), (34, 572), (-56, 588), (-124, 588)],
        y0,
        y0 + 20,
        "steelgrey",
    )
    k.at(108, 0, 528).tube([(13, y0 - 22), (15, y0 - 20), (15, y0 - 5), (13, y0 - 3)], "green", "y", 20)
    plate(k, (-96, -40), (y0 - 5, y0), (536, 552), "green")
    for i in range(5):
        plate(k, (-110 + 44 * i, -84 + 44 * i), (y0 - 0.5, y0), (508, 524), "black")
    x0, x1, z0, z1 = lay.PSU
    y0, xm = FP + 6, (x0 + x1) / 2
    plate(k, (x0, x1), (y0, y0 + 4), (z0, z1), "innerlight")
    for i in range(5):
        plate(k, (xm - 70 + 30 * i, xm - 52 + 30 * i), (y0 - 0.5, y0), (z0 + 96, z0 + 134), "black")
    plate(k, (xm - 34, xm + 34), (y0 - 8, y0), (z0 + 40, z0 + 56), "black")
    return [k.make("fill_front", m["sheet"], 40)]
