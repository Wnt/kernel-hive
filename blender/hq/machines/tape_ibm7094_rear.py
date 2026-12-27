"""Rear of a 729's transport: castings, worm shaft, take-up motor and looms; also the fan, the blower and the glass doors of the columns. After
figures 18, 19 and 54 of the CE manual 223-6988."""

from machines import tape_ibm7094_case as case
from machines.ibm7094_kit import K
from machines.tape_ibm7094_works import HX, HZ, REAR, Y, kit


def casting(arts, mat, cx):
    """Rear of the transport: pale castings, shock mounts, worm shaft and the take-up motor between the reels."""
    k = kit(arts, mat, cx)
    k.slab(-206, 206, Y - 1, Y + 5, 1010, 1378, "cast")
    for a, b, c, d in ((-206, -196, 1010, 1378), (196, 206, 1010, 1378), (-196, 196, 1010, 1020)):
        k.slab(a, b, Y + 5, Y + 26, c, d, "cast", 1)
    for x, z, r in ((-96, 1062, 17), (92, 1058, 12), (30, 1040, 7), (-40, 1096, 7)):
        k.on((cx + x, Y + 5.2, z), (-1, 0, 0)).tube([(r + 3, 0), (r, 0.8)], "steel", "z", 20)
        k.tube([(r, 0.2), (r, 1)], "void", "z", 20)
    k.at(cx)
    for x in (-190, -120, 120, 190):
        for z in (1030, 1362):
            k.on((cx + x, Y + 26.2 if abs(x) == 190 else Y + 5.2, z), (-1, 0, 0)).screw(0, 0, 0, 4.4)
    k.at(cx)
    # bridge over the clutches with its three arches, and the worm shaft in it
    k.slab(-175, 175, Y - 1, Y + 56, 1606, 1616, "cast", 2)
    for a, b in ((-175, -140), (-62, -44), (44, 62), (140, 175)):
        k.slab(a, b, Y + 12, Y + 46, 1573, 1606, "cast", 2)
    k.at(cx, Y + 28, 1578).tube([(5, -172), (5, 172)], "bright", "x", 12)
    for s in (-1, 1):
        for i in range(7):
            k.at(cx + s * HX + (i - 3) * 7, Y + 28, 1578).tube(
                [(7, -3), (12, -0.8), (12, 0.8), (7, 3)], "dark", "x", 14
            )
        k.at(cx + s * 196, Y + 66, 0).tube(
            [(12, 1584), (12, 1590), (28, 1591), (30, 1596), (30, 1618), (26, 1622), (14, 1623), (14, 1650)],
            "alu",
            "z",
            24,
        )
        k.at(cx)
        k.slab(*sorted((s * 175, s * 214)), Y - 1, Y + 80, 1574, 1584, "cast", 2)
    # plug board in the middle, with the leads that come to it
    k.slab(-32, 36, Y + 5, Y + 40, 1180, 1250, "alu", 2)
    for i, x in enumerate((-20, 2, 24)):
        k.slab(x - 8, x + 8, Y + 40, Y + 50, 1196, 1236, ("white", "black", "white")[i], 1.5)
        k.loom(
            [(x, Y + 48, 1200), (x + 2, Y + 50, 1170), (x * 0.6, Y + 46, 1120), (x * 0.3, Y + 34, 1030)],
            ("black", "yellow", "red", "white"),
            1.6,
            3.4,
            per=3,
            ties=(2,),
        )
    return [k.out("casting")]


def take_up(arts, mat, cx):
    """Tape take-up motor: windings showing in both end frames; it turns the worm shaft through a small gear case."""
    k = kit(arts, mat, cx)
    y0, y1 = Y + 144, Y + 226
    for z0, z1 in ((HZ - 64, HZ - 34), (HZ + 34, HZ + 64)):
        k.slab(-48, 48, y0, y1, z0, z1, "alu", 5)
        k.slab(-37, 37, y1, y1 + 1, z0 + 7, z1 - 9, "void", floor=False)
        for i in range(6):
            k.at(cx - 28 + 11 * i, y1 + 0.4, (z0 + z1) / 2 - 1).tube([(4.5, -5), (5.4, 0), (4.5, 5)], "copper", "x", 8)
        k.at(cx)
    k.slab(-45, 45, y0 + 2, y1 - 2, HZ - 34, HZ + 34, "dark", 0)
    k.on((cx, y1 - 1.6, HZ), (-1, 0, 0)).label("lams", 90, 68)
    k.at(cx).slab(-10, 10, y0 + 30, y0 + 56, HZ + 64, 1564, "steel", 2)
    k.slab(-13, 13, Y + 44, y0 + 56, 1564, 1592, "cast", 3)
    for s in (-1, 1):
        k.slab(s * 34 - 8, s * 34 + 8, y0 + 4, y1 - 40, HZ - 84, HZ - 64, "cast", 2)
    return [k.out("take_up")]


def harness(arts, mat, cx):
    """The big laced looms on the transport."""
    k = kit(arts, mat, cx)
    e = REAR + 80
    k.cord(
        [
            (-268, e - 30, 1560),
            (-272, e + 10, 1480),
            (-276, e + 30, 1380),
            (-294, e + 30, 1240),
            (-292, e - 10, 1120),
            (-280, e - 60, 1010),
        ],
        8,
        "cable",
        9,
    )
    k.cord([(252, e - 40, 1600), (262, e - 20, 1460), (268, e - 10, 1300), (276, e - 6, 1200)], 7, "cable", 9)
    k.loom(
        [(238, e - 60, 1540), (258, e - 30, 1440), (252, e - 30, 1300), (262, e - 30, 1196)],
        ("black", "black", "yellow", "red"),
        2.2,
        5,
        (0, 1, 0),
        ties=(1, 2),
    )
    k.loom(
        [(64, e - 22, 1400), (74, e - 10, 1350), (60, e + 6, 1290), (70, e - 10, 1240)],
        ("black", "black"),
        2.6,
        6,
        ties=(1,),
    )
    return [k.out("harness")]


def fan(arts, mat, cx):
    """Circulating fan that hangs under the top cover, in its wire guard, and the pressurizing blower beside it."""
    k = kit(arts, mat, cx)
    k.at(cx + 104, -58, 0)
    k.tube(
        [
            (118, 1738),
            (120, 1734),
            (112, 1728),
            (106, 1690),
            (108, 1668),
            (114, 1664),
            (114, 1661),
            (103, 1661),
            (101, 1690),
            (106, 1726),
        ],
        "alu",
        "z",
        40,
    )
    k.at(cx + 104, -58, 1676).blades(30, 98, 0, 4, 13, "alu", 0, 0.62)
    k.at(cx + 104, -58, 0).tube(
        [(24, 1694), (44, 1690), (46, 1680), (46, 1600), (40, 1588), (16, 1586), (16, 1578)], "motor", "z", 24
    )
    for i in range(24):
        k.at(cx + 104, -58, 0, rz=15 * i).slab(45, 50, -1.2, 1.2, 1602, 1678, "black")
    k.at(cx + 104, -58, 0)
    for r, z in ((106, 1652), (98, 1634), (88, 1617), (76, 1603)):
        k.ring(r, z)
    for i in range(3):
        k.at(cx + 104, -58, 0, rz=120 * i + 30).wire(
            [(108, 0, 1662), (106, 0, 1652), (98, 0, 1634), (88, 0, 1617), (76, 0, 1603), (44, 0, 1596)],
            1.8,
            "bright",
            5,
        )
    k.at(cx - 172, -58, 0)
    k.tube([(80, 1738), (86, 1730), (88, 1700), (88, 1676), (80, 1658), (66, 1650), (46, 1648)], "motor", "z", 36)
    k.tube([(89.5, 1692), (89.5, 1697)], "steel", "z", 36)
    k.tube([(46, 1648), (48, 1644), (48, 1584), (42, 1574), (18, 1572)], "motor", "z", 28)
    k.at(cx)
    k.slab(-150, -140, -14, -9, 1590, 1640, "steel", 1)
    k.loom(
        [(56, -22, 1600), (20, 10, 1650), (-40, 14, 1690), (-70, 0, 1722)],
        ("black", "white", "black"),
        2,
        4.6,
        ties=(1, 2),
    )
    k.loom(
        [(-130, -20, 1600), (-104, 8, 1650), (-80, 10, 1700), (-70, 0, 1722)], ("black", "yellow"), 2, 4.6, ties=(2,)
    )
    return [k.out("fan")]


def column_doors(arts, mat, glass, cx):
    """Glass door of each vacuum column, in a thin metal edge, hinged on the outer side: {side: objects}."""
    out = {}
    y = case.DECK - 46.4
    for s in (-1, 1):
        a, b = sorted((s * 119, s * 201))
        g = K({"flat": {"g": (0.5, 0.5)}, "rects": {}}, glass)
        g.at(cx).slab(a + 4, b - 4, y - 3, y - 0.4, 184, 1254, "g")
        k = kit(arts, mat, cx)
        for p in ((a, a + 5, 180, 1258), (b - 5, b, 180, 1258), (a + 5, b - 5, 180, 185), (a + 5, b - 5, 1253, 1258)):
            k.slab(p[0], p[1], y - 4, y, p[2], p[3], "bright", 0.6)
        for z in (260, 700, 1140):
            k.at(cx + s * 201, y - 4, z).tube([(3, -16), (3, 16)], "steel", "z", 10)
        k.at(cx)
        out[s] = [k.out("column_frame"), g.out("column_glass")]
    return out
