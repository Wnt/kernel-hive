"""Inside of the opened Apollo DN10000: chassis, power supply, disks, floppy drive, VME cage, AT card, flat cables. Places come from the
maker's picture of the machine without its right side and from an owner's photos of both sides (dn10000.sources.md)."""

import geo

from machines import dn10000_board as plan
from machines import dn10000_dim as dim
from machines import dn10000_drive as drive
from machines.dl380g9_kit import rect, sheet
from machines.dn10000_boards import ROW, Kit, vme_card

F, R, FOOT = dim.SEAM + 2.0, dim.SHEET - 1.6, dim.FOOT
POST_R, POST_L = (
    (-221.0, 150.0),
    (-250.0, 165.0),
)  # right side: rear edge of its front panel, front edge of its rear panel; left side
CAGE = (-222.0, 119.0)
SHELF = 453.4
SIDE = 245.8  # outer face of the chassis; between it and the covers lie the hooks
BACK = -104.0  # backplane of the processors
PSU = (-98.0, 244.0, -219.0, 117.0, 184.0, 254.6)
DISKS = {"disk1": (25.0, -201.0), "disk2": (25.0, -22.0), "disk3": (-228.0, -201.0), "disk4": (-228.0, -22.0)}
DISK = (203.0, 146.0, 82.5)
VME = (-236.0, -22.0, -95.0, 165.0, 460.0, 592.0)


def made(m, name, s):
    return [s.make("bits_" + name, m["inside"], 40)]


def hook(s, x, y, z):
    """Pressed loop on a side panel of the chassis; the cover hangs on it."""
    a, b = sorted((x, x + (5.0 if x > 0 else -5.0)))
    s.block(a, b, y - 14, y + 14, z - 12, z + 12, "bright")
    for q in (-1, 1):
        s.block(a, b, y + q * 15.2 - 1, y + q * 15.2 + 1, z - 13, z + 13, "void")


def bulkhead(m):
    """Sheet behind the plastic front. Nobody has photographed it: the slots are an ESTIMATE, the opening is where the drive stands."""
    x0, x1, z0 = dim.FLAP
    holes = [rect(x0 + 1, x1 - 1, z0 + 6, 545)]
    holes += [rect(x, x + 34, z, z + 7) for x in range(-226, 200, 46) for z in range(70, 430, 15)]
    return [sheet("bulkhead", rect(-249, 249, FOOT, 610), holes, F, F + 1.4, m["zinc"], back=True)]


def frame(m, arts):
    s = Kit(arts)
    z = "zinc"
    s.block(-250, 250, F, R, FOOT, FOOT + 1.4, z)
    for side, (y0, y1) in ((1, POST_R), (-1, POST_L)):
        a, b = sorted((side * 244.4, side * SIDE))
        c, d = sorted((side * 244.6, side * 206.0))
        s.block(a, b, F, y0, FOOT, SHELF, z)
        s.block(a, b, y1, R, FOOT, SHELF, z)
        s.block(c, d, y0 - 1.2, y0, FOOT, SHELF, z)
        s.block(c, d, y1, y1 + 1.2, FOOT, SHELF, z)
        s.block(a, b, y0, y1, FOOT, FOOT + 5, "zinc2")
        for p, q in ((F, y0), (y1, R)):  # pressed foot, wider below
            e = side * (SIDE + 0.2)
            four = [
                (e, p + 2, FOOT + 1),
                (e, q - 2, FOOT + 1),
                (e + side * 1.6, q - 18, FOOT + 34),
                (e + side * 1.6, p + 18, FOOT + 34),
            ]
            s.sheet(four if side > 0 else four[::-1], "seal", 0.6)
        s.block(*sorted((side * 233.0, side * 234.4)), F, F + 34, SHELF, 588, z)
        s.block(*sorted((side * 200.0, side * 234.0)), F + 33, F + 34.4, SHELF, 588, z)
        s.block(a, b, R - 52, R, SHELF, 600, z)
        s.block(c, d, F, F + 1.2, SHELF, 600, z)
        for y in (F + 52, R - 80):
            for h in (410.0, 122.0):
                hook(s, side * SIDE, y, h)
    s.block(-245, 245, CAGE[0], R, SHELF - 1.4, SHELF, z)
    # rail with the long hinge of both lids
    s.block(-17, 17, F, R, 604, 605.4, z)
    s.block(-17, -15.6, F, R, 588, 604, z)
    s.block(15.6, 17, F, R, 588, 604, z)
    s.rod(0, 0, 612, 3.0, F + 6, R - 6, "bright", "y", 10)
    s.screws(*[(q, y, 605.4) for q in (-11, 11) for y in (-270, -120, 40, 190)], r=2.6)
    # cage of the processors: two walls, grooves for nine boards, the floor above the power supply
    for y, o in ((CAGE[0], 1), (CAGE[1], -1)):
        a, b = sorted((y, y - 1.4 * o))
        s.block(BACK, 243, a, b, 180, SHELF, z)
        for h in ROW:
            c, d = sorted((y, y + 3.4 * o))
            for q in (-8.2, -3.8):
                s.block(BACK + 14, 234, c, d, h + q - 0.7, h + q + 0.7, "black2")
    s.block(BACK, 240, *CAGE, 255.2, 256.4, "zinc2")
    s.block(BACK, 240, *CAGE, 180, 181.2, z)
    # backplane: green board, sockets to the right, soldered rows, bracket and regulator to the left
    y0, y1, h0 = -95.0, 145.0, 200.0
    s.block(BACK - 3, BACK - 1.6, F + 30, R - 40, 180, 200, z)
    s.block(BACK - 3, BACK - 1.6, F + 30, y0, 200, SHELF - 1.4, z)
    s.block(BACK - 3, BACK - 1.6, y1, R - 40, 200, SHELF - 1.4, z)
    s.block(BACK, BACK + 1.2, CAGE[0], CAGE[1], 253, SHELF - 1.4, "green")
    old = s.frame((0, -1, 0), (0, 0, 1), (BACK - 4.0, y1, h0))
    s.bare("xbus", 240, 250, under="pcbedge")
    s.box(76, 214, 2, z, 108, 118, 14)
    for q in (71, 145):
        s.box(1.2, 214, 14, z, q, 118, 0)
    s.sink(76, 140, 176, 206, 16, 16, 9, "x", "steel2")
    for q in (24, 214):
        for u, w in ((38, 64), (188, 84)):
            s.box(w, 12, 8, "fin", u, q + 9, 0.2)
            s.box(w, 3.2, 1.4, "blue", u, q + 16.4 if q < 99 else q + 1.6, 8.2, floor=True)
            s.box(5, 12, 9, "white2", u - w / 2 - 3, q + 9, 0.2)
    s.box(26, 18, 14, "conred", 172, 9, 0.2)
    s.box(20, 18, 14, "conred", 206, 9, 0.2)
    s.m = old
    for h in ROW:
        for u in (52, 165, 278):
            s.block(BACK + 1.2, BACK + 8, -218 + u - 42, -218 + u + 42, h - 5, h + 5, "dark")
    # brass studs with the thick supply leads, loom up to the VME cage
    for h, y in ((226, -232), (206, -238)):
        s.rod(0, y, h, 7, BACK - 16, BACK - 3, "copper", "x", 10)
        s.rod(0, y, h, 4, BACK - 26, BACK - 16, "gold", "x", 8)
    for i, (h, y) in enumerate(((226, -232), (206, -238))):
        lead = [
            (BACK - 18, y + 4, h),
            (BACK - 34, y + 40, h + 4 - 22 * i),
            (BACK - 34, y + 84, h - 14 * i),
            (BACK - 22, -122 + 14 * i, h + 60),
            (BACK - 14, -108 + 10 * i, h + 150),
        ]
        s.cord(lead[:3], 5.4, "magenta", 8, 4)
        s.cord(lead[2:], 5.4, "black2", 8, 4)
    for i, c in enumerate(("white", "wyellow", "wblue", "white", "wviolet", "wbrown", "white", "wgrey")):
        a, b = (i % 3) * 3.0, (i // 3) * 3.0
        s.cord(
            [
                (BACK - 18, -30 - 3 * i, 209),
                (BACK - 38 - a, -60, 206 + b),
                (BACK - 38 - a, -112 + b, 262),
                (BACK - 34 - a, -122 + b, 360),
                (BACK - 36 - a, -118 + b, 440),
                (BACK - 40 - a, -106 + b, 520),
                (BACK + 60, -104 + b, 560 + a),
            ],
            1.5,
            c,
            5,
            4,
        )
    s.cord(
        [
            (-150, 137, FOOT + 60),
            (-160, 129, FOOT + 18),
            (-170, 100, FOOT + 13),
            (-160, -80, FOOT + 13),
            (-150, -190, FOOT + 13),
        ],
        1.8,
        "wgreen",
        6,
        5,
    )
    # caution label on the rear left post, table on the rear right one
    s.quad([(-246.2, R - 8, 462), (-246.2, R - 50, 462), (-246.2, R - 50, 524), (-246.2, R - 8, 524)], "caution")
    s.quad([(246.2, 170, 300), (246.2, 262, 300), (246.2, 262, 338), (246.2, 170, 338)], "words")
    # floor of the disk bay
    s.block(BACK, 244, -218, 118, FOOT + 9, FOOT + 10.4, z)
    s.block(-244, BACK - 4, -218, 118, FOOT + 9, FOOT + 10.4, z)
    return made(m, "frame", s) + bulkhead(m)


def supply(m, arts):
    """Flat box the width of the cage; its edge with label, seal and square holes is what one sees from the right."""
    s = Kit(arts)
    x0, x1, y0, y1, z0, z1 = PSU
    s.block(x0, x1, y0, y1, z0, z1, "zinc")
    s.quad([(x1 + 0.2, y0, z0), (x1 + 0.2, y1, z0), (x1 + 0.2, y1, z1), (x1 + 0.2, y0, z1)], "psuface")
    s.block(x1, x1 + 4, y0 + 2, y1 - 2, z0 - 3, z0 - 1.6, "zinc2")
    for i in range(12):
        s.block(x0 + 40 + 24 * i, x0 + 52 + 24 * i, y0 + 40, y1 - 40, z1, z1 + 0.2, "void")
    s.rod(0, y1 - 8, z1 - 16, 4.6, x1, x1 + 7, "bright", "x", 12)
    s.rod(0, y0 + 8, z1 - 16, 4.6, x1, x1 + 7, "bright", "x", 12)
    return made(m, "supply", s)


def disk(m, arts, name):
    """Full-height 5.25-inch drive. Right pair as in the maker's picture, the left pair alike."""
    s = Kit(arts)
    (w, d, h), (x, y) = DISK, DISKS[name]
    z = FOOT + 11.0
    out = 1 if x > 0 else -1
    s.block(x, x + w, y, y + d, z + 24, z + h, "disk")
    s.block(x + 6, x + w - 6, y + 3, y + d - 3, z + 10, z + 24, "chip2")
    s.block(x + 2, x + w - 2, y + 2, y + d - 2, z + 6, z + 7.6, "board")
    for q in (30, 80, 130, 172):
        s.block(x + q, x + q + 14, y - 0.4, y + d + 0.4, z + 30, z + 66, "void")
    s.rod(x + w * 0.55, y + d / 2, 0, 46, z + h, z + h + 1.2, "steel2", "z", 26)
    e = x + w if out > 0 else x
    a, b = (y + 24, y + 124) if out > 0 else (y + 124, y + 24)
    s.quad(
        [
            (e + 0.3 * out, a, z + 58),
            (e + 0.3 * out, b, z + 58),
            (e + 0.3 * out, b, z + 80),
            (e + 0.3 * out, a, z + 80),
        ],
        "disklabel",
    )
    for u, v, c in ((14, 58, "dark"), (66, 104, "dark"), (112, 138, "white2")):
        s.block(*sorted((e, e + 5 * out)), y + u, y + v, z + 5, z + 15, c)
    s.block(*sorted((e, e + 7 * out)), y + 118, y + 136, z + 28, z + 46, "tag")
    return made(m, name, s)


def cable(s, pts, wide, axis=(0, 1, 0)):
    """Flat cable through the points, `wide` across along `axis`."""
    u0, v0, u1, v1 = s.rects["ribbon"][0]
    v0 = v1 - (v1 - v0) * min(1.0, wide / 60)
    ax, path, run = geo.Vector(axis), [geo.Vector(p) for p in pts], 0.0
    for p, q in zip(path, path[1:], strict=False):
        ln = (q - p).length
        a, b = u0 + (u1 - u0) * (run % 60) / 160, 0.0
        b = a + (u1 - u0) * min(ln, 60) / 160
        four = [p - ax * wide / 2, q - ax * wide / 2, q + ax * wide / 2, p + ax * wide / 2]
        d = (four[1] - four[0]).cross(four[3] - four[0]).normalized() * 0.5
        uv = [(a, v0), (b, v0), (b, v1), (a, v1)]
        n = s._add([c + d for c in four] + [c - d for c in four])
        s.poly([n, n + 1, n + 2, n + 3], uv)
        s.poly([n + 7, n + 6, n + 5, n + 4], uv[::-1])
        run += ln


def disk_cables(m, arts, right):
    """Grey flat cables over the faces of two drives, their plugs, the drives' power leads."""
    s = Kit(arts)
    k = 1 if right else -1
    e, z = (229.0 if right else -229.0), FOOT + 11.0
    for y, w in ((-187.0 + 22, 44), (-116.0, 36), (-8.0 + 22, 44), (63.0, 36)):
        s.block(*sorted((e + 5.4 * k, e + 13 * k)), y - w / 2, y + w / 2, z + 3, z + 17, "flat")
        top = 118 if w == 44 else 98
        cable(
            s,
            [
                (e + 10 * k, y, z + 17),
                (e + 9 * k, y, z + 50),
                (e + 3 * k, y + 3, z + top * 0.72),
                (e - 16 * k, y + 5, z + top * 0.86),
                (e - 60 * k, y + 5, z + 100),
            ],
            w - 4,
        )
    cable(
        s,
        [(e + 8 * k, -120, z + 62), (e + 9 * k, -70, z + 74), (e + 8 * k, 0, z + 76), (e + 6 * k, 40, z + 70)],
        40,
        (0, 0, 1),
    )
    for y in (-75.0, 104.0):
        s.block(*sorted((e + 5.2 * k, e + 14 * k)), y - 11, y + 11, z + 4, z + 14, "white2")
        for i, c in enumerate(("wyellow", "cable", "cable", "wred")):
            s.cord(
                [
                    (e + 14 * k, y + 5 * i - 7.5, z + 9),
                    (e + 17 * k, y + 5 * i - 2, z + 2),
                    (e + 14 * k, y - 30 + 2 * i, z - 3.5),
                    (e + 4 * k, y - 70 + 2 * i, z - 3.5),
                    (e - 20 * k, y - 78, z - 3),
                ],
                1.1,
                c,
                5,
                4,
            )
    return made(m, "cables_" + ("r" if right else "l"), s)


def ribbon(m, arts):
    """White fan-folded cable over the cage, its beige strap and three wide connectors with rows of pins."""
    s = Kit(arts)
    for y in (-150.0, -60.0, 28.0):
        s.block(196, 214, y - 41, y + 41, SHELF + 0.4, SHELF + 22, "conpale")
        s.block(199, 211, y - 39, y + 39, SHELF + 22, SHELF + 34, "conred")
        for i in range(30):
            s.block(200.4, 209.6, y - 37 + 2.54 * i - 0.4, y - 37 + 2.54 * i + 0.4, SHELF + 34, SHELF + 38, "tin")
    top = [
        (205, SHELF + 40),
        (222, SHELF + 58),
        (214, SHELF + 92),
        (150, SHELF + 104),
        (90, SHELF + 84),
        (60, SHELF + 50),
        (40, SHELF + 26),
    ]
    cable(s, [(x, -100, z) for x, z in top], 170)
    cable(s, [(x - 6, 24, z - 5) for x, z in top], 80)
    s.block(214, 230, -36, -24, SHELF + 34, SHELF + 98, "conpale")
    s.block(110, 230, -36, -24, SHELF + 106, SHELF + 109, "conpale")
    return made(m, "ribbon", s)


def floppy_body(m, arts):
    """Drive and its bracket behind the bezel."""
    s = Kit(arts)
    x0, x1, y = drive.X0, drive.X1, dim.SEAM + 1
    s.block(x0 + 1, x1 - 1, y, y + 200, 505, 540, "zinc")
    s.block(x0 - 2, x0 - 0.6, y + 1, y + 190, 463, 543.4, "zinc")
    s.block(x1 + 0.6, x1 + 2, y - 4, y + 190, 463, 546, "zinc")
    s.block(x0 - 2, x1 + 2, y - 4, y + 190, 462, 463.4, "zinc")
    s.block(x0 - 2, x1 + 2, y + 20, y + 190, 543.4, 544.6, "zinc")
    s.quad(
        [(x0 + 16, y + 168, 544.9), (x0 + 16, y + 52, 544.9), (x0 + 64, y + 52, 544.9), (x0 + 64, y + 168, 544.9)],
        "words",
    )
    s.block(x0 + 12, x0 + 62, y + 200, y + 206, 508, 518, "dark")
    return made(m, "floppy", s)


def vme(m, arts):
    """Cage of six slots, open to the left, in it a network card and two disk controllers; behind it a galvanised box."""
    s = Kit(arts)
    x0, x1, y0, y1, z0, z1 = VME
    s.block(x0 + 6, x1, y0, y0 + 1.4, z0, z1, "zinc")
    s.block(x0 + 6, x1, y1 - 1.4, y1, z0, z1, "zinc")
    s.block(x0 + 2, x1, y0, y1 + 130, z1, z1 + 1.4, "zinc")
    s.block(x0 + 2, x1, y0, y1 + 130, z0 - 1.4, z0, "zinc")
    s.block(x0 + 2, x0 + 3.4, y1, y1 + 130, z0, z1, "zinc")
    s.block(x0 + 2, x1, y1 + 128.6, y1 + 130, z0, z1, "zinc")
    old = s.frame((0, -1, 0), (0, 0, 1), (x1 - 3, y1 - 10, z0 + 6))
    s.bare("vback", 240, 120, under="xbus")
    for i in range(6):
        for u in (54, 186):
            s.p_slot(u, 10 + 20 * i, 95, 8, "conpale", 9.0)
    s.m = old
    for i in range(6):
        h = z0 + 16 + 20 * i
        for y, o in ((y0 + 1.4, 1), (y1 - 1.4, -1)):
            a, b = sorted((y, y + 7 * o))
            s.block(x0 + 6, x1 - 14, a, b, h - 4.4, h - 1.8, "guidered")
            s.block(x0 + 6, x1 - 14, a, b, h, h + 2.4, "guidered")
        for y, o in ((y0, -1), (y1, 1)):
            a, b = sorted((y, y + 13 * o))
            s.block(x0, x0 + 1.4, a, b, h - 8, h + 8, "bright")
            s.block(x0 - 0.3, x0, a + 3, b - 3, h - 5, h + 5, "void")
    for i in range(3):
        vme_card(s, i, z0 + 14.4 + 20 * (5 - i))
    s.quad(
        [
            (x0 + 60, y1 + 4, z1 + 1.7),
            (x0 + 60, y1 - 92, z1 + 1.7),
            (x0 + 100, y1 - 92, z1 + 1.7),
            (x0 + 100, y1 + 4, z1 + 1.7),
        ],
        "words",
    )
    return made(m, "vme", s)


def at_card(m, arts):
    """Card in the AT slots, and the green board with their sockets."""
    s = Kit(arts)
    s.frame((0, -1, 0), (0, 0, 1), (153.0, dim.SHEET - 13.4, 472.0))
    s.bare("at", plan.AW, plan.AH, under="solderside")
    s.parts("at", plan.AW, plan.AH, plan.AT)
    return made(m, "at", s)


def at_bus(m, arts):
    s = Kit(arts)
    s.block(76, 182, -30, 296, SHELF + 2, SHELF + 3.6, "board")
    for x in (160.0, 139.7, 119.4, 99.0):
        for y0, y1 in ((150, 236), (92, 145)):
            s.block(x - 11.5, x - 2.5, y0, y1, SHELF + 3.6, SHELF + 15, "black2")
    return made(m, "atbus", s)


def lid_label(m, arts, side):
    s = Kit(arts)
    z = dim.H - 2.3
    p, q = (-40.0, 100.0) if side > 0 else (100.0, -40.0)  # reads upright on the lid that stands
    s.quad([(side * 90.0, p, z), (side * 90.0, q, z), (side * 120.0, q, z), (side * 120.0, p, z)], "lidlabel")
    s.block(*sorted((side * 246, side * 251.6)), dim.SEAM + 30, dim.BACK - 30, 604, 606, "dark")
    return made(m, "lidin", s)
