"""Right side of the M477fdw: the two fans, the three motors with their driver board, the fuser's own power supply."""

import math

import geo
from machines.ibm5160_boards import Kit
from machines.m477_open_boards import driver, ob, path, ring
from machines.m477_open_units import bar


def fan(m, arts, y, z, size=80.0, x=151.0, deep=25.0):
    """Axial fan that looks to the right-hand cover."""
    h = size / 2
    case = geo.prism("fan", geo.rrect(size, size, 4, 3, y, z), "x", x, x + deep, m["black"])
    geo.cut(case, [geo.cylinder("c", h - 1.8, x - 1, x + deep + 1, "x", None, (y, z), 48)])
    geo.cut(
        case,
        [
            geo.cylinder("c", 2.2, x - 1, x + deep + 1, "x", None, (y + a * (h - 4.4), z + b * (h - 4.4)), 10)
            for a in (-1, 1)
            for b in (-1, 1)
        ],
    )
    k = Kit(arts["in"])
    k.at(0, y, z).tube([(16, x + 3), (16, x + deep - 4), (14.5, x + deep - 2.5)], "softblack", "x", 28)
    for i in range(7):
        rows = []
        for r in (15.5, 24, 31, h - 3.2):
            a = math.tau * i / 7 + (r - 15) * 0.012
            w = 0.42 + 0.003 * (r - 15)
            for side in (0, 0.9):
                rows.append(
                    k._add(
                        [
                            (x + 4 + side, r * math.cos(a - w), r * math.sin(a - w)),
                            (x + deep - 5 + side, r * math.cos(a + w), r * math.sin(a + w)),
                        ]
                    )
                )
        for j in range(0, 6, 2):
            a, b, c, d = rows[j], rows[j + 2], rows[j + 1], rows[j + 3]
            k.poly([a, a + 1, b + 1, b], "darkgrey")
            k.poly([c, d, d + 1, c + 1], "darkgrey")
            k.poly([a, b, d, c], "darkgrey")
            k.poly([a + 1, c + 1, d + 1, b + 1], "darkgrey")
        a, c = rows[6], rows[7]
        k.poly([a, a + 1, c + 1, c], "darkgrey")
    for i in range(4):  # struts on the inner side
        k.at(x + 1.2, y, z, 0, 0, 45 + 90 * i).box(2.4, 4, h - 16, "black", 0, 0, 15)
    k.at()
    for i, c in enumerate(("wred", "wwhite", "wblack")):
        k.wire(
            path(
                [
                    (x + 3, y + 26 + i * 1.6, z + h - 9),
                    (x + 2, y + 32 + i * 1.6, z + h - 1),
                    (x - 3, y + 38 + i, z + h - 5),
                    (x - 5, y + 42 + i, z + h - 14),
                ],
                3,
            ),
            0.7,
            c,
            5,
        )
    return [case, ob(k, m, "fan")]


MOTORS = ((-50.0, 200.0, 28.5, 147.0), (23.0, 200.0, 28.5, 147.0), (95.0, 234.0, 28.0, 150.0))


def drive(m, arts):
    """Three brushless motors, the gear cases behind them and the board that switches them."""
    k = Kit(arts["in"])
    bar(k, [(-88, 160), (58, 160), (62, 176), (62, 232), (40, 240), (-84, 236), (-88, 226)], 140.6, 145.0, "softblack")
    bar(k, [(-88, 154), (60, 154), (60, 164), (-88, 164)], 140.6, 165, "black")  # cable shelf over the driver board
    for i, y in enumerate((-80, -62, -14, 34, 52)):
        k.at(160, y, 164).box(10, 3, 6 + 2 * (i % 2), "black")
    out = []
    for i, (y, z, r, x) in enumerate(MOTORS):
        s = r + 3.2
        plate = geo.prism(
            "motorplate",
            [(y - s, z - s), (y + s, z - s), (y + s, z + s - 9), (y + s - 9, z + s), (y - s, z + s)],
            "x",
            x - 1.6,
            x,
            m["steel"],
            0,
        )
        geo.cut(
            plate,
            [
                geo.cylinder("c", 2.0, x - 3, x + 2, "x", None, (y + a * (s - 4), z + b * (s - 4)), 10)
                for a, b in ((-1, -1), (1, -1), (-1, 1))
            ],
        )
        out.append(plate)
        k.at(0, y, z)
        bar(k, ring(0, 0, r + 1.6, 28), x, x + 1.4, "darkgreen")
        k.box(1.4, 24, 12, "darkgreen", x + 0.7, r - 6, -r - 2)
        k.box(6, 14, 6, "ivory", x + 4, r - 6, -r + 0.5)
        k.at(0, y, z).tube(
            [
                (r - 0.5, x + 1.4),
                (r, x + 2.2),
                (r, x + 17),
                (r - 1.2, x + 19.2),
                (r - 3.4, x + 20.2),
                (13, x + 20.2),
                (11.6, x + 18.6),
                (6.4, x + 18.6),
                (6, x + 21),
                (3, x + 21.4),
                (2.6, x + 23),
                (2.2, x + 23.4),
            ],
            "bright",
            "x",
            44,
        )
        for q in range(3):
            a = math.tau * q / 3 + 0.5 + i * 0.4
            k.at(0, y + 17.5 * math.cos(a), z + 17.5 * math.sin(a)).tube(
                [(1.5, x + 19), (1.5, x + 20.3)], "black", "x", 10
            )
        for a, b in ((-1, -1), (1, -1), (-1, 1)):
            k.at(x, y + a * (s - 4), z + b * (s - 4), 0, 90).screw(3.0)
        for w, c in enumerate(("wgrey", "wblack", "wgrey", "wgrey")):
            o = r - 10 + w * 2.2
            k.at().wire(
                path(
                    [
                        (x + 7, y + o, z - r + 3),
                        (x + 13, y + o, z - r - 2),
                        (x + 11, y + o - 2, z - r - 10),
                        (x + 6, y + o - 6, z - r - 15),
                    ],
                    3,
                ),
                0.65,
                c,
                4,
            )
    y, z, r, x = MOTORS[1]
    bar(k.at(), [(y - 33, 164), (y + 34, 164), (y + 34, 186), (y - 33, 186)], x + 21, x + 25, "black")
    bar(k, [(y + 30, 164), (y + 34, 164), (y + 34, 186), (y + 30, 186)], x, x + 22, "black")
    k.at()
    n = k._add(
        [(x + 20.3, y - 20, z + 11), (x + 20.3, y - 4, z + 17), (x + 20.3, y - 7, z + 24.6), (x + 20.3, y - 19, z + 18)]
    )
    u0, v0, u1, v1 = k.rects["motor"][0]
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    bar(k, [(62, 200), (128, 200), (128, 262), (70, 266), (62, 250)], 141.0, 148.2, "black")
    bar(k, [(56, 176), (66, 176), (66, 236), (56, 232)], 141, 144.6, "softblack")
    return [*out, ob(k, m, "drive"), *driver(m, arts)]


def fuser_supply(m, arts):
    """Power supply of the heater: a board out of sight inside a folded sheet cover and a black moulding."""
    cover = geo.prism(
        "fpcover", [(140, 120), (206, 120), (206, 236), (192, 250), (140, 250)], "x", 200, 201.2, m["steel"]
    )
    geo.cut(
        cover,
        [
            geo.box("c", (6, w, h), (200.6, y, z), None, 0)
            for y, z, w, h in (
                (150, 130, 5, 14),
                (199, 134, 4, 10),
                (196, 214, 5, 5),
                (147, 222, 4, 4),
                (172, 128, 9, 3),
            )
        ],
    )
    rear = geo.box("fpcover", (58, 1.2, 116), (172.6, 205.6, 120), m["steel"], 0.3, 1)
    geo.cut(
        rear,
        [
            geo.box("c", (w, 6, h), (x, 205.6, z), None, 0)
            for x, z, w, h in (
                (160, 128, 8, 14),
                (186, 140, 8, 5),
                (188, 206, 9, 16),
                (188, 180, 9, 20),
                (158, 196, 7, 7),
            )
        ],
    )
    front = geo.box("fpcover", (58, 1.2, 128), (172.6, 139.6, 120), m["steel"], 0.3, 1)
    k = Kit(arts["in"])
    bar(k, [(141, 121), (204.5, 121), (204.5, 235), (191, 249), (141, 249)], 145, 199, "softblack")
    bar(
        k,
        [(138, 250), (194, 250), (204, 240), (207, 240), (207, 246), (196, 257), (170, 262), (138, 262)],
        143,
        202,
        "black",
    )
    k.at(176, 160, 258).box(26, 16, 12, "white", taper=0.3)
    for i, c in enumerate(("wwhite", "wwhite", "wblack")):
        k.at().wire(
            path(
                [(168 + i * 7, 160, 270), (168 + i * 7, 164, 276), (170 + i * 7, 176, 274), (180 + i * 5, 190, 262)], 4
            ),
            1.2,
            c,
            6,
        )
    for y, z in ((148, 176), (160, 206), (176, 150)):
        k.at(201.2, y, z, 0, 90).screw(2.6)
    return [cover, rear, front, ob(k, m, "fusersupply")]
