"""Sheet metal inside the Lisa 2: chassis, card cage and drive cage, in the frame of `lisa_case`.

SCALED    from photos of a bare chassis (rear, top, underside and front) and video stills, against the opening of the
          back panel, the port plate and the front panel, whose sizes are known.
ESTIMATED sheet thickness, folds and everything behind the picture tube, to about 5 mm.
"""

import geo
from indy_boards import cheap_box, loose, swatch
from machines import lisa_boards as bd, lisa_case as case


def mark(m, arts, name, h, at, right, up=(0, 0, 1)):
    rect = arts["mark_" + name]
    asp = 2 * (rect[2] - rect[0]) / (rect[3] - rect[1])  # its sheet is twice as wide as high
    return geo.decal("d_" + name, h * asp, h, at, right, up, m["marks"], rect)


WALL = 262.0  # wall between the front half and the cards
SPLIT = -149.0  # cards | power supply
BAY = 54.0  # picture tube | disk drive
X = 224.0
FLOOR, SHELF = 12.6, 289.0
HUMP = (-128.0, -32.0, 311.0, 178.0)  # box for the neck of the tube: left, right, rear, bottom


def slots(ob, boxes, mat):
    """Rectangular holes given as (x0, x1, y0, y1, z0, z1)."""
    geo.cut(
        ob,
        [geo.box("s", (b - a, d - c, f - e), ((a + b) / 2, (c + d) / 2, e), None, 0) for a, b, c, d, e, f in boxes],
        mat,
    )


def screws(k, spots, r=3.2):
    """Pan heads. spots = (x, y, z, axis): the way the head looks."""
    turn = {"z": (0, 0), "-z": (180, 0), "y": (-90, 0), "-y": (90, 0), "x": (0, 90), "-x": (0, -90)}
    for x, y, z, way in spots:
        rx, ry = turn[way]
        k.at(x, y, z, rx=rx, ry=ry)
        k.tube([(r, 0), (r, r * 0.4), (r * 0.6, r * 0.66)], "silver", n=12)
        for w, d in ((r, 0.6), (0.6, r)):
            k.box(w, d, 0.05, "chip", z=r * 0.66)
    k.at()


def edge_socket(k, x, y, z, ln, n, along="x"):
    """Black edge connector on a wall, its slot looking to the rear."""
    a, b = (ln, 12) if along == "x" else (12, ln)
    k.at(x, y, z, rx=-90)
    k.box(a, b, 9, "socket")
    k.box(*((ln - 8, 3.2) if along == "x" else (3.2, ln - 8)), 0.05, "chip", z=9)
    for i in range(n):
        t = (i - (n - 1) / 2) * (ln - 10) / n
        for s in (-1, 1):
            k.box(
                *((2, 1) if along == "x" else (1, 2)), 0.1, "gold", *((t, s * 1.8) if along == "x" else (s * 1.8, t)), 9
            )
    for s in (-1, 1):
        k.box(
            *((9, 7) if along == "x" else (7, 9)),
            2,
            "socket",
            *((s * (ln / 2 + 3), 0) if along == "x" else (0, s * (ln / 2 + 3))),
        )
    k.at()


def chassis(m, arts):
    z, k = m["zinc"], loose(arts)
    out = []
    # floor of the rear half with its two grids and the hole under the supply
    floor = cheap_box((2 * X, 196, 1), (0, 278, FLOOR), z)
    grid = [
        (a + i * 9.4, a + i * 9.4 + 6.4, y, y + 24, 0, 40)
        for a in (112, -132)
        for i in range(6)
        for y in (278, 305, 332)
    ]
    slots(floor, [*grid, (-206, -168, 300, 350, 0, 40)], z)
    out.append(floor)
    # wall in front of the cards
    wall = cheap_box((X - SPLIT, 1, SHELF - FLOOR), ((X + SPLIT) / 2, WALL, FLOOR), z)
    x0, x1, yb, zb = HUMP
    y = (WALL - 5, WALL + 5)
    holes = [(120 + i * 9.4, 125 + i * 9.4, *y, 26, 64) for i in range(7)] + [
        (-66 + i * 11.4, -60 + i * 11.4, *y, 40, 88) for i in range(15)
    ]
    holes += [
        (128, 136, *y, 92, 190),
        (30, 46, *y, 112, 124),
        (-42, -26, *y, 112, 124),
        (x0 + 1, x1 - 1, *y, zb + 1, SHELF + 5),
    ]
    slots(wall, holes, z)
    out.append(wall)
    # box that makes room for the neck, open to the front and at the top
    cx = (x0 + x1) / 2
    out += [cheap_box((1, yb - WALL, SHELF - zb), (x, (yb + WALL) / 2, zb), z) for x in (x0, x1)]
    out.append(
        geo.prism(
            "hump",
            [
                (WALL, zb),
                (yb - 14, zb),
                (yb, zb + 14),
                (yb, SHELF),
                (yb - 1, SHELF),
                (yb - 1, zb + 14.4),
                (yb - 14.4, zb + 1),
                (WALL, zb + 1),
            ],
            "x",
            x0,
            x1,
            z,
        )
    )
    out.append(cheap_box((x1 - x0 + 18, 1, 9), (cx, WALL + 1, zb - 9), z))
    out.append(mark(m, arts, "part_no", 4.4, (cx, yb - 1.1, 262), (1, 0, 0)))
    # compartment of the supply
    out.append(cheap_box((1, 197, SHELF - FLOOR), (SPLIT, 278, FLOOR), z))
    out.append(cheap_box((X + SPLIT, 1, SHELF - FLOOR), ((SPLIT - X) / 2, 180, FLOOR), z))
    edge_socket(k, -213.2, 180.6, 169, 92, 22, "z")
    # shelf over both, the slatted sheet behind it
    shelf = cheap_box((X - SPLIT, 80, 1), ((X + SPLIT) / 2, 301.5, SHELF), z)
    slots(shelf, [(x0 + 1, x1 - 1, WALL - 5, yb - 1, SHELF - 5, SHELF + 5)], z)
    out += [shelf, cheap_box((X + SPLIT, 162, 1), ((SPLIT - X) / 2, 261, SHELF), z)]
    slat = geo.prism(
        "slat",
        [(341, SHELF), (342, SHELF), (342, 313.6), (375.6, 286.6), (376.6, 287.6), (342, 315.4), (341, 315.4)],
        "x",
        -X,
        X,
        z,
    )
    geo.cut(slat, [geo.box("s", (3.2, 30, 60), (6.4 * (i - 32.5), 361, 270), None, 0) for i in range(66)], z)
    out.append(slat)
    out.append(mark(m, arts, "danger", 31, (62, 300, SHELF + 1.1), (1, 0, 0), (0, 1, 0)))
    # sides: rear half full height, front half a frame
    prof = [(20, 113), (20, 332), (30, 336), (341, 312), (376, 286), (376, FLOOR), (180, FLOOR), (172, 66), (158, 84)]
    for s in (-1, 1):
        sheet = geo.prism("sheet", prof, "x", *sorted((s * X, s * (X + 1))), z)
        cut = (
            [geo.prism("s", [(40, 130), (40, 306), (238, 296), (238, 88), (160, 100)], "x", s * X - 6, s * X + 6, None)]
            if s > 0
            else []
        )
        ys = (280, 314, 348) if s < 0 else (282, 318, 350)
        cut += [
            geo.box("s", (12, 26, 5), (s * X, y_ - 2, 34 + j * 11 + (12 if j > 9 else 0)), None, 0)
            for y_ in ys
            for j in range(21)
        ]
        if s < 0:
            cut += [geo.box("s", (12, 54, 6), (s * X, 116, 116 + j * 10), None, 0) for j in range(18)]
        geo.cut(sheet, cut, z)
        out.append(sheet)
        out.append(cheap_box((5, 1, 213), (s * (X - 2.5), 22, 113), z))
    # front: rails above and below the openings, post between tube and drive
    out += [cheap_box((2 * X, 30, 1), (0, 36, 331), z), cheap_box((2 * X, 1, 6), (0, 21.4, 326), z)]
    fl = geo.prism(
        "sheet",
        [
            (22, 110.5),
            (152, 87),
            (166, 74),
            (174, 60),
            (180, 13),
            (181, 13),
            (175, 61),
            (167, 75),
            (152.4, 88.2),
            (22, 111.7),
        ],
        "x",
        -X,
        X,
        z,
    )
    out.append(fl)
    out.append(
        geo.prism("sheet", [(26, 112), (26, 330), (WALL, 312), (WALL, 92), (150, 92)], "x", BAY - 0.5, BAY + 0.5, z)
    )
    out.append(cheap_box((4, 1, 214), (BAY + 1, 24, 112), z))
    # stud that keeps the cards apart from the wall, screws, ribbon to the drive and its power lead
    k.at(106, WALL + 1, 232, rx=-90)
    k.tube([(9, 0), (9, 2), (5, 3), (4.6, 34), (3, 34.4, "socket")], "socket", n=16)
    k.at()
    edge_socket(k, 53.5, WALL + 1, 25, 78, 19)
    edge_socket(k, -36, WALL + 1, 25, 58, 13)
    screws(k, [(x, 320, SHELF + 1, "z") for x in (-196, -140, -80, 20, 140, 206)] + [(x, 40, 332, "z") for x in (-206, 0, 60, 206)] + [
        (x, WALL + 1, q, "y") for x, q in ((116, 88), (76, 140), (150, 200), (-20, 200), (-80, 172))])  # fmt: skip
    out.append(k.make("bits", m["print"]))
    return out


def loose_ends(m, arts):
    """Ribbon and power lead of the disk drive: they stay in the machine when the drive comes out."""
    V = geo.Vector
    pts = [
        V(q)
        for q in (
            (132, 261, 146),
            (132, 250, 178),
            (138, 236, 214),
            (146, 214, 226),
            (150, 196, 206),
            (150, 188, 178),
            (150, 187, 160),
        )
    ]
    path = [pts[0]]
    for i in range(len(pts) - 1):
        a, p, q, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for s in range(1, 6):
            t = s / 5
            path.append(
                0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - d) * t * t + (3 * p - a - 3 * q + d) * t**3)
            )
    u0, v0, u1, v1 = arts["ribbon"]
    loops = []
    for i, c in enumerate(path):
        run = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        wd = V((1, 0, 0))
        n = run.cross(wd).normalized() * 0.45
        loops.append([c + wd * 13 + n, c - wd * 13 + n, c - wd * 13 - n, c + wd * 13 - n])
    strip = geo.loft("ribbon", loops, m["print"])
    lay = strip.data.uv_layers.new(name="art")
    for lp in strip.data.loops:
        side = lp.vertex_index % 4 in (0, 3)
        lay.data[lp.index].uv = (u0 if side else u1, v0 + (v1 - v0) * (0.2 + 0.6 * ((lp.vertex_index // 4) % 2)))
    wires = []
    for i, col in enumerate(("rwire", "wwire", "nwire", "kwire")):
        q = 2.4 * i
        path = [
            V(p)
            for p in (
                (92 + q, 261, 214),
                (90 + q, 240, 236 + q),
                (104 + q, 214, 256),
                (128, 204 + q, 246),
                (136 + q, 198, 206),
                (128 + q, 188, 168),
                (126 + q, 187, 158),
            )
        ]
        wires.append(swatch(geo.tube("wire", bd.smooth(path), 1.1, m["print"], 5, 1), arts[col]))
    return [strip, *wires, geo.box("idc", (30, 6, 9), (150, 187, 152), m["dark"], 0.5, 1)]


def cage(m, arts, ports):
    """Black card guides on their metal tray, with the port plate along the rear edge."""
    c, k = m["cage"], loose(arts)
    out = [
        *ports,
        cheap_box((364, 102, 1), (41, 324, 14.4), m["zinc"]),
        cheap_box((1, 112, 30), (223.4, 319, 14.4), m["zinc"]),
    ]
    left = [(264, 16), (373, 16), (373, 276), (316, 276), (316, 172), (264, 172)]
    right = [(264, 16), (373, 16), (373, 276), (290, 276), (264, 210)]
    for x, prof, s in ((-146.4, left, 1), (143.6, right, -1)):
        wall = geo.prism("wall", prof, "x", x, x + 3.6, c)
        geo.bevel(wall, 0.5, 1)
        out.append(wall)
        inner = x + 3.6 if s > 0 else x
        for y, top in (
            (345.4, 270),
            (324.6, 270),
            (301.6, 166 if s > 0 else 196),
            (275.6, 166 if s > 0 else 196),
        ):  # ribs either side of each card
            for d in (-3.6, 3.6):
                out.append(cheap_box((2.0, 2.2, top - 40), (inner + s * 1.0, y + d, 40), c))
        if s > 0:
            for y in (318, 371):
                out.append(cheap_box((4, 4, 258), (x + 1.6, y, 17), c))
    for y, z, r in ((335.4, 268.4, 3.4), (288.6, 162, 3.4)):  # rods with a rubber ring at the middle
        out.append(geo.cylinder("rod", r, -143, 144, "x", c, (y, z), 14))
        out.append(geo.cylinder("ring", r + 1.8, 0, 5, "x", m["dark"], (y, z), 14, 1.2))
    out.append(cheap_box((286, 5, 8), (0.5, 371, 47), c))
    # guard over the slots with the coloured arrows
    top = geo.box("guard", (76, 110, 6), (184.6, 318, 270), c, 0.6, 1)
    slots(top, [(x, x + 24, y, y + 20, 260, 290) for x in (166, 194) for y in (268, 294, 320, 346)], c)
    out.append(top)
    out.append(geo.decal("legend", 11, 104, (155, 318, 276.1), (-1, 0, 0), (0, -1, 0), m["print"], arts["legend"]))
    screws(k, [(x, y, 276, "z") for x in (152, 218) for y in (266, 370)], 2.4)
    for x in (-120, -30, 60, 150, 205):
        screws(k, [(x, 268, 23.2, "z")], 2.6)
    out.append(k.make("bits", m["print"]))
    return out


def drive(m, arts):
    """3.5-inch drive on its springs in an aluminium cage. Built upright behind the front panel, then leant with it."""
    al, st, dk, k = m["alu"], m["steel"], m["dark"], loose(arts)
    x0, x1, y0, y1 = 58.5, 217.0, 27.0, 236.0
    fl = 33.0
    cx = (case.FX(1094) + case.FX(1298)) / 2
    out = []
    floor = cheap_box((x1 - x0, y1 - y0, 1.2), ((x0 + x1) / 2, (y0 + y1) / 2, fl), al)
    geo.cut(
        floor,
        [
            geo.cylinder("s", 34, 0, 60, "z", None, (174, 196), 28),
            geo.prism("s", [(94, 20), (106, 40), (190, 40), (196, 20)], "z", 20, 50, None),
        ],
        al,
    )
    out.append(floor)
    out.append(geo.prism("plate", [(y0 + 6, fl), (y1, fl), (y1, 176), (y0 + 22, 190)], "x", x0, x0 + 1.2, al))
    right = geo.prism("plate", [(y0 + 6, fl), (y1, fl), (y1, 176), (y0 + 22, 190)], "x", x1 - 1.2, x1, al)
    geo.cut(
        right,
        [
            geo.box("s", (8, 6.4, 26), (x1, y0 + 34 + i * 11, fl + 14 + j * 33), None, 0)
            for i in range(15)
            for j in range(4)
        ],
        al,
    )
    out.append(right)
    shelf = cheap_box((x1 - x0 - 3, 176, 1.2), ((x0 + x1) / 2, y0 + 92, 97), al)
    out += [shelf, *[cheap_box((1.2, 176, 12), (x, y0 + 92, 86), al) for x in (x0 + 2.2, x1 - 2.2)]]
    out.append(mark(m, arts, "part_no2", 5, ((x0 + x1) / 2, y0 + 14, 98.3), (1, 0, 0), (0, 1, 0)))
    # latch at the front edge and its knurled screw
    out.append(cheap_box((86, 1.2, 11), (148, 39, fl), al))
    k.at(148, 38, fl + 5, rx=90)
    k.tube([(4.2, 0), (4.2, 1), (5, 1.4), (5, 11), (3.4, 12)], "silver", n=18)
    k.box(5, 0.8, 0.1, "chip", z=12)
    k.at()
    # the drive: folded steel sides, spring plate with its arched mouth, head carriage cover, board below
    z0, yf = fl + 9, 34.0
    for s in (-1, 1):
        out.append(cheap_box((14, 150, 8), (cx + s * 44, yf + 82, fl + 1.2), dk))
        out.append(cheap_box((1.4, 150, 40), (cx + s * 51, yf + 76, z0), st))
        for y in (12, 60, 120):
            k.at(cx + s * 51.8, yf + y, z0 + 22, ry=s * 90)
            k.tube([(2.6, 0), (2.6, 2.4), (1.8, 3)], "silver", n=10)
        k.at()
    arch = [
        (cx - 50, z0 + 40),
        (cx - 50, z0 + 24),
        (cx - 44, z0 + 24),
        (cx - 40, z0 + 30),
        (cx + 40, z0 + 30),
        (cx + 44, z0 + 24),
        (cx + 50, z0 + 24),
        (cx + 50, z0 + 40),
    ]
    out.append(geo.prism("mouth", arch, "y", yf + 1, yf + 2.4, st, 0.4, 1))
    top = cheap_box((101, 146, 1.4), (cx, yf + 76, z0 + 39), st)
    geo.cut(
        top,
        [
            geo.box("s", (46, 60, 8), (cx + 6, yf + 70, z0 + 36), None, 4, 2),
            geo.cylinder("s", 2, 0, 200, "z", None, (cx - 28, yf + 14), 10),
            geo.cylinder("s", 2, 0, 200, "z", None, (cx + 28, yf + 14), 10),
        ],
        dk,
    )
    out.append(top)
    out.append(
        geo.decal("stamp", 22, 5, (cx - 14, yf + 0.95, z0 + 35), (1, 0, 0), (0, 0, 1), m["marks"], arts["mark_stamp"])
    )
    out.append(cheap_box((94, 120, 10), (cx, yf + 72, z0 + 11), dk))  # disk carrier in shade
    out.append(geo.box("carrier", (92, 26, 2), (cx, yf + 18, z0 + 21), st, 0.4, 1))
    out.append(geo.box("cover", (44, 14, 13), (cx + 2, yf + 7, z0 + 6), al, 1.4, 2))
    out.append(cheap_box((100, 150, 1.6), (cx, yf + 76, z0 + 3), m["print"]))
    swatch(out[-1], arts["green"])
    for x, col, r, h in ((-34, "capblue", 3, 9), (-27, "capblue", 3, 9), (30, "capblue", 3, 9)):
        k.at(cx + x, yf + 7, z0 + 4.6)
        k.tube([(r, 0), (r, h, "silver"), (r * 0.8, h + 0.4)], col, n=12)
    for x in (-20, 36):
        k.at(cx + x, yf + 6, z0 + 4.6)
        k.box(4, 3, 5, "bwire", taper=0.8)
    for s in (-1, 1):
        k.at(cx + s * 43, yf + 8, z0 + 4.6)
        k.box(12, 10, 9, "chip")
        k.box(12, 9, 5, "silver", z=9)
    # spindle motor and head lead on the top, connector at the rear
    k.at(cx + 6, yf + 80, z0 + 33)
    k.tube([(24, 0), (24, 4), (22, 5.4)], "silver", n=28)
    k.tube([(8, 5.4), (8, 6.2), (6, 6.6)], "gold", n=16)
    k.at()
    k.box(34, 8, 9, "socket", cx + 8, yf + 148, z0 + 5)
    out.append(k.make("bits", m["print"]))
    for p in out:
        case.lean(p)
    return out
