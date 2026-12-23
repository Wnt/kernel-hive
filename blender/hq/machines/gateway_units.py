"""Sheet metal, power supply, drives and cables inside the Gateway 2000 P5-133 tower, in the tower frame of gateway_case.py.
Measured in photos whose cameras were solved from the board's screws: gateway.sources.md, "Inside".
"""

import math

import geo

from machines import gateway_case as case
from machines import gateway_layout as lay
from machines import gateway_rear as rear
from machines.gateway_boards import MAIN, Kit
from machines.ibm5160_boards import smooth

SOFT = math.radians(30)
FAN = (-18.5, 336.5, 314.6, 92.0)  # middle x and y, lower face, side
SCREWS = (312, 266, 221, 176, 162, 140, 120, 99, 78, 58, 37)  # heights of the hexagon screws along the slot rail


def spot(a, h, up):
    """A place on the main board as a point of the tower."""
    (x, y, z), _ = MAIN
    return x - up, y - a, z + h


def slot_hole(axis, a, b, r, lo, hi, half=0.0, tall=True):
    """Cutter for a round hole, or a slot `half` longer both ways."""
    pts = []
    for i in range(16):
        t = 2 * math.pi * i / 16
        c, s = r * math.cos(t), r * math.sin(t)
        if tall:
            s += math.copysign(half, s) if half else 0
        else:
            c += math.copysign(half, c + 1e-9) if half else 0
        pts.append((a + c, b + s))
    return geo.prism("s", pts, axis, lo, hi, None)


def hexhead(k, x, y, z, col="steel"):
    """Hexagon screw whose head looks to the open side."""
    k.at(x, y, z, 0, -90).tube([(4.4, 0), (4.4, 0.8), (3.7, 0.9), (3.7, 3.2), (3.2, 3.7)], col, "z", 6)
    for a, b in ((0.7, 4.0), (4.0, 0.7)):
        k.box(a, b, 0.05, "shadow", z=3.71)


def chassis(m, arts):
    """What the closed model does not show of the frame: board tray, slot rail, flanges, bay walls."""
    c = m["chassis"]
    tray = geo.box("tray", (1.0, 345, 322), (72.2, 229.5, 10), c, 0)
    geo.cut(
        tray,
        [
            slot_hole("x", y, z, r, 66, 78)
            for y, z, r in ((145, 152, 2.2), (146, 18, 2.2), (160, 15, 1.8), (120, 60, 1.8), (200, 326, 2.2))
        ],
        c,
    )
    out = [tray]
    for y in (57.6, 401.6):  # turned edges to the case's side
        out.append(geo.box("trayedge", (14.6, 1.0, 322), (79.8, y, 10), c, 0))
    out += [
        geo.box("liner", (0.4, 340, 424), (87.2, 230, 9), c, 0),
        geo.box("liner", (14, 340, 0.4), (80, 230, 435.6), c, 0),
    ]
    # bare flanges round the open side and under the cover's top and bottom
    zinc = [((1.0, 19, 428), (-86.4, 404.5, 7)), ((1.0, 15, 428), (-86.4, 36, 7)), ((172, 1.0, 420), (0, 414.0, 0))]
    for size, at in zinc[:2]:
        out.append(geo.box("rim", size, at, c, 0))
    for z in (6.4, 434.6):
        out += [
            geo.box("rim", (158, 13, 1.0), (-7.5, 407.5, z), c, 0),
            geo.box("rim", (158, 15, 1.0), (-7.5, 36, z), c, 0),
        ]
    out.append(geo.box("rim", (46, 1.0, 410), (-64.4, 413.4, 10), c, 0))  # inner face of the rear wall beside the slots
    fp, _ = m["arts"]["perf"]
    out.append(
        geo.decal("d_perf", 214, 24, (rear.X(152.95), 412.8, case.T(310.6)), (0, 0, 1), (-1, 0, 0), m["decal"], fp)
    )
    for name, w, x, d in (("fp_up", 94.5, 0, 224), ("fp_low", 75.6, 3.9, 348.5), ("fp_side", 25.2, 54.3, 348.5)):
        rect, asp = m["arts"][name]
        out.append(
            geo.decal("d_" + name, w, w / asp, (x, case.BZ + 4.1, case.T(d)), (-1, 0, 0), (0, 0, 1), m["decal"], rect)
        )
    # rail that the brackets are screwed to
    out += [geo.box("rail", (1.2, 8, 302), (-40.6, 409.4, 26), c, 0)]
    # drive bays: wall on the far side, shelf below, open towards the visitor's side
    wall = geo.box("baywall", (1.0, 130, 162), (76.4, 95, 271), c, 0)
    geo.cut(wall, [slot_hole("x", y, z, 2.0, 70, 82, 3, False) for y in (52, 88, 124) for z in (296, 332, 362, 408)], c)
    shelf = geo.box("bayshelf", (152, 107, 1.0), (0.4, 83.5, 270), c, 0)  # short of the main board's way out
    geo.cut(shelf, [geo.prism("s", geo.rrect(50, 60, 6, 3, x, 95), "z", 260, 280, None) for x in (-32, 34)], c)
    out += [wall, shelf]
    k = Kit(arts)
    for z in SCREWS:
        if z != 120:  # this one belongs to the graphics card
            hexhead(k, -42.0, 409.4, z)
            k.at(-41.6, 409.4, z - 5).box(0.8, 7.4, 10, "zinc")
    for a, h in lay.HOLES:
        x, y, z = spot(a, h, -1.7)
        k.at(x, y, z, 0, 90).tube([(3.0, 0), (3.0, 6.0), (4.2, 6.1), (4.2, 6.7)], "brassy", "z", 6)
    for y, z in ((86, 153), (83, 28)):
        k.at(71.6, y, z, 0, -90).tube([(3.0, 0), (3.0, 6.0), (1.7, 6.1), (1.7, 6.2)], "brassy", "z", 6)
    return [*out, k.make("bits_chassis", m["inside"])]


def bay_plate(m, arts):
    """Pressed plate that holds the drives from the open side."""
    c = m["chassis"]
    pts = [
        (37, -75.5),
        (55, -75.5),
        (58, -80),
        (115, -80),
        (118, -75.5),
        (160, -75.5),
        (160, -76.5),
        (118.6, -76.5),
        (115.6, -81),
        (57.4, -81),
        (54.4, -76.5),
        (37, -76.5),
    ]
    ob = geo.prism("bayplate", [(x, y) for y, x in pts], "z", 272, 433, c)
    geo.cut(
        ob,
        [
            geo.prism("s", geo.rrect(30, 12, 0.6, 1, 95, 390), "x", -90, -60, None),
            geo.prism("s", geo.rrect(52, 29, 6, 4, 97, 325.5), "x", -90, -60, None),
        ],
        c,
    )
    cuts = [
        slot_hole("x", y, z, 2.1, -90, -60, 2.6, False) for y in (46, 141, 152) for z in (283, 303, 346, 374, 403, 423)
    ]
    geo.cut(ob, cuts, c)
    k = Kit(arts)
    for y, z, col in (
        (44, 414, "steel"),
        (48, 394, "steel"),
        (46, 357, "brassy"),
        (131, 357, "brassy"),
        (46, 325, "crystal"),
        (131, 325, "crystal"),
        (46, 294, "steel"),
        (131, 294, "steel"),
    ):
        hexhead(k, -76.6, y, z, col)
    return [ob, k.make("bits_bays", m["inside"])]


def cage(m):
    """Empty bay for a hard disk: one sheet bent to a U."""
    c = m["chassis"]
    top = geo.box("cage", (1.0, 157, 104), (-56, 108.5, 163), c, 0)
    geo.cut(top, [slot_hole("x", y, z, 5.0, -62, -50) for y, z in ((162, 246), (59, 185))], c)
    out = [top]
    for z in (163.0, 266.0):
        side = geo.box("cage", (82, 157, 1.0), (-14.6, 108.5, z), c, 0)
        holes = [
            slot_hole("z", x, y, 2.0, z - 4, z + 6, 2.2 if i % 2 else 0, False)
            for i, (x, y) in enumerate(
                (
                    (-42, 178),
                    (-42, 118),
                    (-42, 76),
                    (-42, 60),
                    (-18, 178),
                    (-18, 118),
                    (-18, 76),
                    (-18, 60),
                    (6, 178),
                    (6, 76),
                )
            )
        ]
        geo.cut(side, holes, c)
        out.append(side)
    out.append(geo.box("cage", (82, 1.0, 13), (-14.6, 31.5, 151), c, 0))  # lip screwed to the front
    out.append(geo.box("cage", (82, 1.0, 13), (-14.6, 31.5, 267), c, 0))
    return out


def guide(m, arts):
    """Moulded holder for the front ends of long cards, with the loudspeaker in it."""
    k = Kit(arts)
    x0, x1 = -42.0, 68.0
    mid = (x0 + x1) / 2
    k.at(x0 + 1, 49, 4).box(2, 31, 136, "beige", floor=True)
    for z, h in ((4, 2), (60, 2), (120, 2), (138, 2)):
        k.at(mid, 49, z).box(x1 - x0, 31, h, "beige", floor=True)
    k.at(x1 - 1, 49, 4).box(2, 31, 136, "beige", floor=True)
    k.at(mid, 63.5, 122).box(x1 - x0, 1.8, 16, "beige", floor=True)
    # wall with the round window, as a ring of flat pieces
    n, cx, cz, r = 24, 14.0, 34.0, 19.0
    ring = [
        (cx + r * math.cos(2 * math.pi * (i + 0.5) / n), cz + r * math.sin(2 * math.pi * (i + 0.5) / n))
        for i in range(n)
    ]
    out = []
    for x, z in ring:
        dx, dz = x - cx, z - cz
        q = min(((x1 if dx > 0 else x0) - cx) / dx, ((60 if dz > 0 else 4) - cz) / dz)
        out.append((cx + dx * q, cz + dz * q))
    k.at()
    lo, hi = (k._add([(x, y, z) for x, z in q]) for q, y in ((ring, 63.5), (out, 63.5)))
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], "beige")
        k.poly([hi + i, hi + j, lo + j, lo + i], "beigedark")
    for z in (12, 30, 50, 66, 84, 102, 118, 134):  # teeth in pairs
        for x in (x0 + 5, x0 + 28, mid, x1 - 28, x1 - 5):
            if z in (30, 50, 84, 102) and x not in (x0 + 5, x1 - 5):
                continue
            for s in (-1, 1):
                k.at(x + s * 2.4, 68, z).box(1.6, 9, 7, "beige", floor=True)
    for z in (52, 104):  # clip tongues in the narrow side
        k.at(x0 - 0.4, 52, z).box(1.0, 12, 13, "shadow", floor=True)
        k.box(3.2, 5, 6, "beige", x=-0.8, y=8, z=16)
    k.at(cx, 33.2, cz, 0, 0, -90).tube(
        [(25.5, 0), (25.5, 1.4), (23, 2), (13.5, 10.5), (12.6, 10.6, "cone"), (12.6, 19), (11.8, 19.8, "cone")],
        "shadow",
        "z",
        24,
    )
    return [k.make("bits_guide", m["inside"])]


def supply(m, arts):
    """Body of the supply; its rear plate comes from the closed model."""
    c = m["psu"]
    out = [geo.box("psubody", (149, 135.2, 85.4), (-5, 345.6, 340.2), c, 0.8, 1)]
    k = Kit(arts)
    z = 425.75
    k.at().quad([(46, 374, z), (-54, 374, z), (-54, 286, z), (46, 286, z)], "powertronic")
    for x in (-52, 40):  # tabs that hold the lid
        k.at(x, 279.8, 425.7).box(19, 5, 0.9, "zinc", taper=0.3)
        k.at(x, 277.6, 415).box(19, 0.9, 11.6, "zinc")
    x = -79.7
    for name, y, zz, w, h in (("qc", 304, 383, 38, 16.5), ("autotest", 330, 366, 30, 9.4), ("hipot", 296, 364, 13, 7)):
        k.at().quad(
            [
                (x, y - w / 2, zz + h / 2),
                (x, y + w / 2, zz + h / 2),
                (x, y + w / 2, zz - h / 2),
                (x, y - w / 2, zz - h / 2),
            ],
            name,
        )
    k.at(42, 277.9, 366, 0, 0, 90).tube([(13, 0), (13, 1.6), (10.5, 2.2, "hole"), (10.4, 2.2)], "wblack", "z", 20)
    return [*out, k.make("bits_psu", m["inside"])]


def fan(m, arts):
    """92 mm fan below the supply: it blows down over the processor, through a wire guard."""
    k = Kit(arts)
    x, y, z, w = FAN
    k.at(x, y, z).fan(w, 25.0, 43.5, 19.5, 7, -1)
    k.at(x, y, z + 1.1, 0, 180).coin(16, 0, "fanhub", 24)
    k.at(x, y, 0)
    for r in (9, 17.5, 26, 34.5, 43):
        pts = [(r * math.cos(2 * math.pi * i / 28), r * math.sin(2 * math.pi * i / 28), z - 5.6) for i in range(29)]
        k.wire(pts, 0.95, "crystal", 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.wire(
                [
                    (sx * 6, sy * 6, z - 6.8),
                    (sx * 32, sy * 32, z - 6.6),
                    (sx * 38, sy * 38, z - 3),
                    (sx * 41.2, sy * 41.2, z - 1.4),
                ],
                1.1,
                "crystal",
                5,
            )
            k.box(9, 9, 1.4, "crystal", sx * 41.2, sy * 41.2, z - 2.0, floor=True)
    return [k.make("bits_fan", m["inside"])]


# --- drives ---------------------------------------------------------------------------------


def cd_body(m, arts):
    """Case of the CD-ROM drive behind its front."""
    out = [geo.box("cdbody", (146, 179.5, 41.4), (-0.4, 111.8, 342.2), m["psu"], 0.8, 1)]
    k = Kit(arts)
    k.at(-0.4, 202.4, 342.6).box(145, 1.8, 40.6, "wblack")
    k.at(14, 203.6, 351).box(56, 2.2, 9.5, "shadow")
    for x in (-60, 58):
        k.at(x, 203.6, 350).box(22 if x < 0 else 8, 2.2, 10 if x < 0 else 6, "nylon" if x < 0 else "wblack")
    for i in range(4):
        k.at(-67.6 + 5.08 * i, 204.6, 355).box(2.1, 1.0, 2.1, "pin", floor=True)
    for x, y, w, d in ((-40, 176, 26, 9), (46, 170, 14, 10), (0, 90, 40, 30)):  # pressed fields in the lid
        k.at(x, y, 383.6).box(w, d, 0.35, "zinc", taper=0.5)
    k.at(0, 130, 342.1).box(120, 110, 0.4, "zinc", z=-0.4, floor=True)
    for x in (-52, 50):
        for y in (80, 180):
            k.at(x, y, 341.6).box(6, 6, 0.6, "shadow", z=-0.4, floor=True)
    return [*out, k.make("bits_cd", m["inside"])]


def floppy_body(m, arts):
    """Frame and board of the diskette drive behind its front; layout of the board is an ESTIMATE."""
    c = m["psu"]
    fr = geo.box("fbody", (98.4, 126, 23.4), (0.2, 83, 317.1), c, 0.5, 1)
    geo.cut(fr, [geo.box("s", (92, 126, 20), (0.2, 87, 320.4), None, 0)], c)
    k = Kit(arts)
    k.at(0.2, 100, 320.4).box(91.6, 82, 1.6, "board", floor=True)
    k.at(0.2, 84, 322).tube([(27, 0), (27, 3.4), (9, 3.8, "steel"), (9, 5.2)], "wgreen", "z", 28)
    k.at(0.2, 128, 322).box(24, 26, 9, "chip", taper=1)
    k.at(-34, 124, 322).box(15, 22, 11, "shadow")
    for x, y, w in ((34, 112, 12), (30, 84, 8), (-36, 92, 10)):
        k.at(x, y, 322).box(w, w, 2.4, "chip", taper=0.2)
    k.at(20, 141.6, 322).box(46, 7, 8, "wblack")
    k.at(-32, 141.6, 322).box(11.5, 6, 6.5, "nylon")
    return [fr, k.make("bits_floppy", m["inside"])]


# --- cables ---------------------------------------------------------------------------------


def plug40(k, at, axis, n=40, up=(0, 0, 1)):
    """Ribbon plug; its long side along `axis` ("x" or "z"), its back towards `up`."""
    ln = n * 1.27 + 8
    x, y, z = at
    if axis == "z":
        k.at(x, y, z, 0, -90, 0).box(ln, 6.2, 13.5, "wblack", floor=True)
        k.quad(
            [(-ln / 2, -3.1, 13.55), (ln / 2, -3.1, 13.55), (ln / 2, 3.1, 13.55), (-ln / 2, 3.1, 13.55)], f"crimp{n}"
        )
    else:
        k.at(x, y, z, 0, 0, -90).box(ln, 6.2, 13.5, "wblack", floor=True)


def ribbons(m, arts):
    """Three ribbon cables: hard disk (its far plug hangs free, as no disk is fitted), CD-ROM and diskette."""
    hd, cd, fd = Kit(arts), Kit(arts), Kit(arts)
    z, x = (0, 0, 1), (1, 0, 0)
    a, h = lay.IDE[0][:2]
    p = spot(a, h, 9.6)
    plug40(hd, p, "z")
    hd.at().twist(
        [
            (p[0] - 12, p[1], p[2]),
            (p[0] - 27, p[1] + 6, p[2]),
            (8, p[1] + 26, p[2] - 4),
            (-20, p[1] + 34, p[2] + 2),
            (-46, p[1] + 24, p[2] + 8),
            (-52, p[1] + 6, p[2] + 8),
        ],
        [z, z, (0, 0.1, 1), (0, 0.15, 1), (0, 0, 1), z],
        50.8,
        "ribbon40",
    )
    plug40(hd, (-45, p[1] + 2, p[2] + 8), "z")
    a, h = lay.IDE[1][:2]
    p = spot(a, h, 9.6)
    plug40(cd, p, "z")
    cd.at().twist(
        [
            (p[0] - 12, p[1], p[2]),
            (p[0] - 22, p[1] + 3, p[2] + 2),
            (18, 212, 256),
            (6, 226, 292),
            (12, 232, 326),
            (14, 228, 350),
            (14, 219, 356),
        ],
        [z, z, (-0.25, 0, 1), (-0.9, 0, 0.7), (-1, 0, 0.15), (-1, 0, 0), (-1, 0, 0)],
        50.8,
        "ribbon40",
    )
    plug40(cd, (14, 205.4, 356), "x")
    p = spot(*lay.FLOPPY, 9.6)
    plug40(fd, p, "z", 34)
    fd.at().twist(
        [
            (p[0] - 12, p[1], p[2]),
            (p[0] - 24, p[1] - 1, p[2] + 4),
            (24, 190, 264),
            (14, 182, 296),
            (18, 176, 320),
            (20, 166, 327),
            (20, 160, 327),
        ],
        [z, z, (-0.3, 0, 1), (-0.9, 0, 0.6), (-1, 0, 0.1), (-1, 0, 0), (-1, 0, 0)],
        43.2,
        "ribbon34",
    )
    plug40(fd, (20, 146.6, 327), "x", 34)
    return [[k.make("bits_" + n, m["inside"])] for k, n in ((hd, "ide"), (cd, "cdcable"), (fd, "fdcable"))], x


ATX = (
    "worange",
    "worange",
    "wblack",
    "wred",
    "wblack",
    "wred",
    "wblack",
    "wgrey",
    "wviolet",
    "wyellow",
    "worange",
    "wblue",
    "wblack",
    "wgreen",
    "wblack",
    "wblack",
    "wblack",
    "wwhite",
    "wred",
    "wred",
)
OUT = (42, 276.5, 366)  # where the leads leave the supply


def main_lead(m, arts):
    """Twenty wires with the plug for the main board."""
    k = Kit(arts)
    p = spot(*lay.POWER, 0)
    k.at(*spot(*lay.POWER, 9.8), 0, -90, 0).box(11.0, 43.5, 15, "nylon", floor=True)
    for i, c in enumerate(ATX):
        col, row = i % 10, i // 10
        y, z = p[1] + (col - 4.5) * 4.2, p[2] + (row - 0.5) * 5.2
        t = 2 * math.pi * i / 20
        r = 3.2 if i % 2 else 7.0
        dx, dz = r * math.cos(t), r * math.sin(t)
        k.at().lead(
            [
                (OUT[0] + dx, OUT[1], OUT[2] + dz),
                (OUT[0] - 5 + dx, 262, OUT[2] - 2 + dz),
                (24 + dx, 247 + dz * 0.6, 356 + dz),
                (4 + dx * 0.7, 246 + dz, 338 + dx * 0.5),
                (12, y - 5 + dz * 0.4, z + 7),
                (24, y, z + 1),
                (39.4, y, z),
            ],
            0.95,
            c,
            5,
            5,
        )
    k.at(10, 247, 345).box(18, 19, 3.2, "nylon", floor=True)
    return [k.make("bits_atx", m["inside"])]


def drive_leads(m, arts):
    """Leads to the drives; the plug for the hard disk hangs free."""
    k = Kit(arts)
    four = ("wyellow", "wblack", "wblack", "wred")

    def run(way, end, step, r=0.95):
        for i, c in enumerate(four):
            o = i - 1.5
            k.at().lead(
                [
                    (OUT[0] - 8 + o * 2, OUT[1], OUT[2] + 14 - o),
                    *((x + o * 1.7, y + o * 0.8, z + o * 1.2) for x, y, z in way),
                    (end[0] + o * step, end[1], end[2]),
                ],
                r,
                c,
                5,
                6,
            )

    run([(22, 262, 392), (-20, 246, 398), (-58, 236, 386), (-62, 226, 366)], (-60, 218.5, 356), 5.08)  # CD-ROM
    k.at(-60, 218.5, 356, 0, 0, 90).box(21, 8, 13, "nylon", floor=True)
    run([(14, 260, 374), (-34, 240, 352), (-40, 206, 335), (-34, 180, 328)], (-32, 160, 326), 2.5, 0.8)  # diskette
    k.at(-32, 160, 326, 0, 0, 90).box(11, 6, 14, "nylon", floor=True)
    run([(8, 254, 360), (-30, 244, 330), (-44, 240, 314)], (-46, 240, 298), 5.08)  # free
    molex(k, -46, 240, 278)
    k.at(-14, 247, 366).box(12, 12, 3, "nylon", floor=True)
    return [k.make("bits_leads", m["inside"])]


def molex(k, x, y, z):
    """Loose four-way plug, its open end down."""
    k.at(x, y, z).box(20.6, 6.6, 14, "nylon", floor=True)
    k.box(21.6, 8.2, 7.5, "nylon", z=13.5, floor=True)
    for i in range(4):
        k.box(3.4, 3.4, 0.1, "shadow", (i - 1.5) * 5.08, 0, -0.1, floor=True)


def front_leads(m, arts):
    """Twisted pairs from the switches, lamps and loudspeaker to the row of pins at the board's front edge."""
    k = Kit(arts)
    a, h, _ = lay.FRONT
    starts = ((44, 34, 262), (36, 34, 262), (52, 34, 256), (50, 66, 46))
    for i, (pair, s) in enumerate(
        zip((("wred", "wblack"), ("wgreen", "wblack"), ("wblue", "wwhite"), ("wred", "wblack")), starts, strict=True)
    ):
        p = spot(a - 1.4, h + (-22, -4, 10, 26)[i], 8.8)
        if i < 3:
            way = [
                s,
                (48 + 3 * i, 38 + i, 236),
                (51 + 3 * i, 44 + 2 * i, 170),
                (54 + 2 * i, 60 + 3 * i, 116),
                (57 + i, 100, 104 + 5 * i),
                (56, 142 - 2 * i, 128 + 5 * i),
                (47 - 2 * i, p[1] - 14, p[2] - 16),
                (45, p[1], p[2]),
            ]
        else:
            way = [s, (58, 78, 60), (60, 104, 88), (58, 140, 116), (48, p[1] - 12, p[2] - 30), (45, p[1], p[2])]
        path = smooth(way, 14)
        for w, c in enumerate(pair):
            pts = []
            for j, q in enumerate(path):
                t = j * 0.95 + math.pi * w
                d = (path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)]).normalized()
                u = d.cross(geo.Vector((1, 0.2, 0.1))).normalized()
                pts.append(q + (u * math.cos(t) + d.cross(u) * math.sin(t)) * 0.95)
            k.at().wire(pts, 0.75, c, 4)
        k.at(p[0], p[1], p[2], 0, -90, 0).box(9.6 if i else 12, 2.7, 13.5, "wblack", floor=True)
    return [k.make("bits_front", m["inside"])]
