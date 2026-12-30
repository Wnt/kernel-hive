"""Lower rear of a 729: vacuum pumps, the connectors at the foot, the signal cable, side plates and the loom on the post. After figures 18 to 20
and 98 of the CE manual 223-6988 and colour photos of a cable and its shoe. x runs from the middle of the unit."""

from machines.ibm7094.wire import W


def pump(arts, mat, cx, upper):
    """One of the two vacuum pumps, which stand one on the other."""
    k = W(arts, mat)
    x, y, r = 246, -118, 86
    k.at(cx + x, y, 0)
    if not upper:
        k.tube([(r - 8, 150), (r, 156), (r, 176), (r - 3, 177), (r - 3, 300), (r, 301), (r, 318)], "motor", "z", 40)
        k.tube([(r - 3, 318), (r - 3, 440), (r - 10, 452), (54, 456), (54, 466)], "motor", "z", 40)
        bands = (182, 306, 430)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.slab(sx * 60 - 9, sx * 60 + 9, sy * 60 - 9, sy * 60 + 9, 128, 152, "rubber", 2)
    else:
        k.tube(
            [
                (54, 467),
                (r - 10, 472),
                (r, 482),
                (r, 506),
                (r - 3, 507),
                (r - 3, 640),
                (r, 641),
                (r, 742),
                (r - 12, 756),
                (48, 762),
            ],
            "motor",
            "z",
            40,
        )
        k.tube(
            [(48, 762), (50, 764), (50, 842), (46, 848), (52, 850), (52, 858), (40, 862), (18, 864)], "motor", "z", 32
        )
        bands = (512, 634, 746)
        for i in range(12):
            k.at(cx + x, y, 0, rz=30 * i).slab(49, 51.5, -3, 3, 772, 830, "void")
        k.at(cx + x, y, 0)
    for z in bands:
        k.tube([(r + 1.6, z), (r + 1.6, z + 9)], "bright", "z", 40)
        k.at(cx + x, y, 0, rz=140).slab(r, r + 16, -7, 7, z, z + 9, "steel", 1)
        k.at(cx + x, y, 0)
    k.at(cx)
    if upper:
        k.slab(x - 26, x + 26, y + 80, y + 108, 560, 616, "dark", 2)
        k.loom(
            [(x, y + 104, 600), (x - 30, y + 118, 660), (x - 66, y + 96, 740), (x - 60, y + 70, 830)],
            ("black", "white", "black"),
            2.4,
            5,
            ties=(1, 2),
        )
        # white elbow at the top and the hose that comes from the foot of the columns
        k.cord([(x - 30, y - 24, 846), (x - 44, y - 40, 890), (x - 76, y - 66, 902)], 27, "white", 18, 6)
        k.hose(
            [
                (x - 72, y - 64, 902),
                (130, y - 96, 880),
                (92, y - 104, 760),
                (84, y - 104, 560),
                (60, y - 104, 380),
                (30, y - 104, 230),
            ],
            23,
            per=9,
        )
    else:
        k.slab(x - 26, x + 26, y + 80, y + 104, 330, 380, "dark", 2)
        k.hose([(x - 70, y + 34, 240), (x - 130, y + 56, 232), (x - 176, y + 40, 200), (x - 196, y, 160)], 23, per=8)
        k.loom(
            [(x, y + 102, 360), (x - 24, y + 122, 420), (x - 40, y + 128, 520)],
            ("black", "white", "black"),
            2.4,
            5,
            ties=(1,),
        )
    return [k.out("pump")]


# --- rear foot ---------------------------------------------------------------------------------------------------------------------------


def connectors(arts, mat, cx):
    """Two receptacles for the signal cables above the panel with the power connectors."""
    k = W(arts, mat)
    k.at(cx)
    yp = 318
    for i, x in enumerate((44, -126)):
        k.slab(x - 76, x + 76, yp - 6, yp, 262, 412, "alu", 1)
        for a, b, c, d in ((-76, -62, 270, 412), (62, 76, 270, 412), (-62, 62, 398, 412), (-62, 62, 270, 284)):
            k.slab(x + a, x + b, yp, yp + 14, c, d, "alu", 1.5)
        k.on((cx + x, yp + 1, 341), (-1, 0, 0)).label("shoe", 122, 108)
        for s in (-1, 1):
            k.on((cx + x + s * 69, yp + 14, 277), (-1, 0, 0)).screw(0, 0, 0, 4)
        k.at(cx)
        for j in range(9):  # leads fan out behind
            k.cord(
                [
                    (x - 40 + 10 * j, yp - 8, 340 + 5 * (j % 3)),
                    (x + 10 * (j - 4), yp - 40, 350),
                    (150 + 4 * j, yp - 70, 330 - 6 * j),
                    (240 + 3 * j, yp - 80, 260 + 2 * j),
                    (262 + 3 * j, yp - 70, 180),
                ],
                2.6,
                ("white", "yellow", "white", "cable")[j % 4],
                4,
                3,
            )
    k.slab(-316, 128, yp - 40, yp, 132, 254, "sheet", 1)
    k.on((cx - 94, yp, 193), (-1, 0, 0))
    k.label("power", 443, 122, 0, 0, 0.3)
    for x in (-186, -82):
        k.slab(x - 26, x + 26, -26, -12, 0.3, 12, "bright", 1.5)
        k.slab(x - 17, x + 17, -14, 30, 0.3, 10, "bright", 2)
        k.slab(x - 11, x + 11, -8, 18, 10, 13, "black", 1)
        for i in range(8):
            u, v = x - 6 + 4 * (i % 4), 10 - 9 * (i // 4)
            k.slab(u - 1, u + 1, v - 2, v + 2, 13, 13.4, "brass")
    for z in (19, -19):
        k.on((cx - 94 - 118, yp, 193 + z), (-1, 0, 0)).tube([(18, 0.4), (17, 4)], "black", "z", 28)
        for s in (-1, 1):
            k.slab(s * 6 - 1.2, s * 6 + 1.2, -4, 5, 4, 4.3, "void")
        k.tube([(2.4, 3.9), (2.4, 4.3)], "void", "z", 8)
        k.on((cx - 94, yp, 193), (-1, 0, 0))
    for z in (24, -22):
        k.on((cx - 94 - 178, yp, 193 + z), (-1, 0, 0)).tube([(9, 0.4), (9, 5), (7, 6)], "steel", "z", 18)
        k.tube([(6.4, 6), (5, 10), (2, 11.4)], "lampred", "z", 14)
    k.on((cx - 94, yp, 193), (-1, 0, 0))
    for x in (-212, 0, 150, 212):
        for z in (-52, 52):
            k.screw(x, z, 0.4, 3.4)
    k.at(cx)
    k.slab(-316, 128, yp - 44, yp - 40, 130, 412, "sheet")
    return [k.out("connectors")]


def signal_cable(arts, mat, cx):
    """Grey signal cable with its shoe: a cast hood with a bail that locks it on the receptacle."""
    k = W(arts, mat)
    x, y, z = 44, 334, 341
    k.on((cx + x, y, z), (-1, 0, 0))
    k.slab(-59, 59, -52, 52, 0, 6, "black", 1)
    k.slab(-61, 61, -54, 54, 6, 56, "cast", 5)
    k.slab(-40, 40, -14, 4, 56, 58, "steel", 1)
    for s in (-1, 1):
        k.slab(s * 64 - 2.4, s * 64 + 2.4, -48, 10, 22, 30, "bright", 1)
    k.slab(-66, 66, -56, -48, 22, 30, "bright", 1)
    k.at(cx)
    k.at(cx + x, y + 30, z - 54).tube([(22, 0), (24, -4), (24, -20), (21, -24)], "cast", "z", 24)
    k.at(cx)
    k.cord(
        [(x, y + 30, z - 76), (x + 2, y + 32, z - 120), (x, y + 32, z - 170), (x + 2, y + 32, z - 196)],
        19,
        "cable",
        18,
        5,
    )
    return [k.out("signal_cable")]


def rail(arts, mat, cx):
    """Rail between the two rear covers."""
    k = W(arts, mat)
    k.at(cx).slab(-338, 338, 398, 418, 424, 456, "sheet", 1)
    for x in (-250, -90, 90, 250):
        k.on((cx + x, 418, 440), (-1, 0, 0)).screw(0, 0, 0.2, 5)
    return [k.out("rail")]


def side_plate(arts, mat, cx, s):
    """Middle plate of one side: it holds the side cover, and it comes off with it."""
    k = W(arts, mat)
    a, b = sorted((s * 361.8, s * 362.6))
    k.at(cx).slab(a, b, -364, 398, 990, 1190, "sheet")
    for y in (-300, 0, 300):
        for z in (1005, 1175):
            k.on((cx + s * 361.8, y, z), (0, -s, 0)).screw(0, 0, 0.1, 4)
    return [k.out("side_plate")]


def frame(arts, mat, cx):
    """The loom down the right rear post."""
    k = W(arts, mat)
    k.at(cx)
    k.cord(
        [(326, 374, 1700), (328, 378, 1400), (326, 374, 1100), (328, 378, 800), (326, 374, 500), (326, 372, 200)],
        9,
        "cable",
        9,
    )
    k.loom(
        [(328, 356, 1690), (326, 354, 1300), (328, 356, 900), (326, 354, 500), (326, 354, 240)],
        ("black", "yellow", "white"),
        2.6,
        5.4,
        (0, 1, 0),
        ties=(1, 2, 3),
    )
    return [k.out("frame_more")]
