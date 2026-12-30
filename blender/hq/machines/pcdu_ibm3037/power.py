"""Frame 15 of the IBM 3037, the power distribution unit, as it shows behind its covers: figures INST 80 and INST 342 of part 8271600.

From the cable end to the joint: open cable space with the unit emergency switch, breaker columns, a rack of power supplies, the AC
compartment at the front and the connector tailgate at the rear.
"""

from machines.ibm7094.kit import mark
from machines.pcdu_ibm3037.case import F, FY, WINDOW
from machines.pcdu_ibm3037.kit import Works

AC = (F(880), F(1484), -FY + 14, -60.0, 554.0, 1700.0)  # AC compartment
RACK = (F(352), F(836))
SHELF = [190 + 238 * i for i in range(6)]  # lower edges of the supplies
TAIL = (F(905), F(1484), 110.0, FY - 34, 120.0, 1262.0)  # connector tailgate
COVER_C = (F(888), F(1160), 128.0, 500.0)
SWITCH = (F(7), (WINDOW[0] + WINDOW[1]) / 2, (WINDOW[2] + WINDOW[3]) / 2)  # middle of the switch panel


def front(k, y=0.0):
    """Local x to the right, y up, z out of the front, origin on the floor at the middle of the machine."""
    return k.on((0, y, 0))


def rear(k, y=0.0):
    return k.on((0, y, 0), (-1, 0, 0))


def cable_bay(k):
    c = "zinc"
    for s in (-1, 1):  # wall between the cable space and the supplies, with an opening for the leads
        a, b = sorted((s * 130, s * (FY - 40)))
        k.slab(F(300), F(303), a, b, 84, 1722, c)
    k.slab(F(300), F(303), -130, 130, 84, 1130, c)
    # slanted air vanes, seen from the open end at both sides
    for s in (-1, 1):
        for i in range(7):
            z = 610 + 150 * i
            a, b = sorted((s * 168, s * (FY - 44)))
            q = [(F(214), z), (F(296), z + 62), (F(296), z + 65), (F(212), z + 3)]
            n = k._add([(x, y, zz) for y in (a, b) for x, zz in q])
            for e in range(4):
                f = (e + 1) % 4
                k.poly([n + e, n + f, n + 4 + f, n + 4 + e], "sheet")
            k.poly([n + 3, n + 2, n + 1, n], "sheet")
            k.poly([n + 4, n + 5, n + 6, n + 7], "sheet")
        a, b = sorted((s * 166, s * 168))
        k.slab(F(208), F(300), a, b, 600, 1722, c)
    # rail for the emergency switch box
    x, y, z = SWITCH
    k.slab(F(44), F(62), -FY + 38, FY - 38, z + 88, z + 112, "zinc2")
    for yy in (-FY + 52, FY - 52):
        k.on((F(44), yy, z + 100), (0, -1, 0)).screw(0, 0, 0, 7)
        k.at(0, 0, 0)


def emergency(k):
    """Box that hangs from the rail; its lower edge slants back as in the figure."""
    x, y, z = SWITCH
    a, b = y - 118, y + 118
    prof = [(x, z - 78), (x, z + 88), (x + 118, z + 88), (x + 118, z - 20), (x + 70, z - 78)]
    n = k._add([(p, yy, q) for yy in (a, b) for p, q in prof])
    for e in range(5):
        f = (e + 1) % 5
        k.poly([n + f, n + e, n + 5 + e, n + 5 + f], "zinc")
    k.poly([n + e for e in range(5)], "zinc")
    k.poly([n + 9 - e for e in range(5)], "zinc")
    k.on((x, y, z), (0, -1, 0))
    k.slab(-116, 116, -76, 86, 0, 3, "black", 1)
    k.at(0, 0, 0).on((x, y, z), (0, -1, 0)).label("emergency", 190, 130, 0, 0, 3.2)
    k.on((x, y, z), (0, -1, 0))
    k.slab(-17, 17, -31, 27, 3, 5, "black2")
    k.slab(-12, 12, -26, 22, 5, 5.3, "void", floor=False)
    for u in (-104, 104):
        for v in (-64, 74):
            k.screw(u, v, 3, 4)
    k.at(0, 0, 0)
    k.cord([(x + 116, y + 40, z + 40), (x + 150, y + 60, z + 60), (x + 160, y + 80, 1722)], 6, "cable", 6)


def knob(k):
    x, y, z = SWITCH
    k.on((x, y, z), (0, -1, 0))
    k.slab(-11, 11, 0, 20, 5, 17, "orange", 2.5)
    for i in range(3):
        k.slab(-10, 10, 5 + 4.4 * i, 6.4 + 4.4 * i, 17, 18, "orange")
    k.at(0, 0, 0)


def bundle(k):
    """Cables that come up through the floor opening of the open end."""
    for i in range(8):
        y = -104 + 30 * i
        r = 13 if i % 3 else 17
        x = F(120 + 26 * (i % 2))
        k.cord(
            [
                (x, y, 2),
                (x, y, 300),
                (x + 6, y * 0.95, 900),
                (x + 30, y * 0.8, 1180),
                (F(306), y * 0.7, 1300 + 40 * (i % 4)),
            ],
            r,
            "cable" if i % 4 else "cablegrey",
            8,
            3,
        )
    for z in (330, 760):
        k.slab(F(108), F(170), -132, 134, z, z + 14, "zinc")
        k.slab(F(136), F(144), -132, 134, z + 14, z + 20, "zinc")


def breakers(k, s):
    """Breaker column at the front (s = -1) or the rear (s = 1): upper field of six, lower field of eight or six."""
    y = s * (FY - 46)
    (front if s < 0 else rear)(k, y)
    m = 1 if s < 0 else -1

    def u(d):
        return m * F(d)

    def sl(d0, d1, z0, z1, a, b, col, c=0.0, floor=True):
        k.slab(*sorted((u(d0), u(d1))), z0, z1, a, b, col, c, floor)

    sl(238, 344, 84, 1722, -2, 0, "zinc")
    sl(238, 330, 1130, 1488, 0, 24, "zinc2", 1.5)
    keep = k.m
    for i in range(6):
        k.put(keep)
        k.on((u(292) * (1 if s < 0 else -1), y - (24 if s < 0 else -24), 0), (1 if s < 0 else -1, 0, 0))
        k.breaker(0, 1172 + 55 * i, 44, 40)
    n, z0 = (8, 470) if s < 0 else (6, 560)
    for i in range(n):
        k.on((F(302), y, 0), (1 if s < 0 else -1, 0, 0))
        k.breaker(0, z0 + 40 * i, 34, 30)
    k.put(keep)
    for z in (1144, 1474):
        for d in (246, 322):
            k.screw(u(d), z, 24, 5)
    # frame of the clear guard over the leads beside the column
    for d in (52, 224):
        sl(d, d + 7, 330, 1130, 6, 12, "zinc2")
    for z in (330, 1123):
        sl(59, 224, z, z + 7, 6, 12, "zinc2")
    k.at(0, 0, 0)
    for i, c in enumerate(("wireblue", "yellow", "red", "white", "wireblue", "yellow")):
        x = F(78 + 24 * i)
        k.cord(
            [(x, y, 400 + 20 * i), (x, y, 800), (x + 10, y, 1040 + 14 * i), (F(240), y - s * 10, 1160 + 50 * i)],
            3.2,
            c,
            5,
            3,
        )
    k.strip(F(142), y, 372, 6, 26, 40)


def rack(k):
    """Uprights with their notched rail and the shelves of the supplies."""
    a, b = RACK
    for y in (-FY + 6, FY - 30):
        k.slab(a, a + 16, y, y + 24, 84, 1722, "zinc2")
        k.slab(F(752), F(768), y, y + 24, 84, 1722, "zinc2")
        for i in range(27):
            z = 150 + 58 * i
            k.slab(F(744), F(752), y, y + 24, z, z + 26, "zinc2")
    for z in SHELF:
        for y0, y1 in ((-FY + 30, -14), (14, FY - 30)):
            k.slab(a + 16, a + 30, y0, y1, z - 6, z - 3, "zinc2")
            k.slab(F(738), F(752), y0, y1, z - 6, z - 3, "zinc2")
    k.slab(a, F(768), -2, 2, 84, 1722, "zinc")
    k.slab(F(790), F(836), -FY + 40, -10, 90, 1722, "zinc")  # air duct beside the supplies
    k.slab(a, F(836), -FY + 40, FY - 40, 1722, 1724, "zinc")


def supply(k, i, out=False):
    """Chassis front of one supply at the front of the rack."""
    x0, x1, z0 = RACK[0] + 20, F(742), SHELF[i]
    h, y = 226, -FY + 46
    if not out:
        k.slab(x0, x1, y + 2, -14, z0, z0 + h, "zinc")
    front(k, y + 2)
    k.slab(x0, x1, z0, z0 + h, 0, 2, "zinc", 0.8)
    for u in (x0 + 9, x1 - 9):
        for v in (z0 + 14, z0 + h - 14):
            k.screw(u, v, 2, 5)
    for u in (x0 + 34, x1 - 34):
        k.pull(u, z0 + h / 2, 96, 32)
    keep = k.m
    for j in range(2):
        k.put(keep)
        front(k, y - 0.4).label("grid", 128, 128, (x0 + x1) / 2 - 66 + 132 * j, z0 + 92)
    front(k, y)
    for j in range(4):
        u = (x0 + x1) / 2 - 90 + 60 * j
        k.bar(u, z0 + 196, 0, 6, 0, 5, "black2", "z", 10)
        k.bar(u, z0 + 196, 0, 2.4, 5, 6, "brass", "z", 6)
    k.at(0, 0, 0)


def rear_panels(k):
    """Three plain covers at the rear of the rack."""
    y = FY - 6
    rear(k, y)
    for z0, z1 in ((88, 560), (564, 1110), (1114, 1718)):
        k.slab(-F(764), -F(350), z0, z1, 0, 2, "zinc", 1)
        for u in (-F(752), -F(362)):
            for v in (z0 + 16, z1 - 16):
                k.screw(u, v, 2, 5.5)
        k.slab(-F(600), -F(516), (z0 + z1) / 2 - 24, (z0 + z1) / 2 + 24, 2, 2.8, "white")
    k.at(0, 0, 0)


def ac_box(k):
    """Sheet metal of the AC compartment and of the cable compartment below it, open at the front."""
    x0, x1, y0, y1, z0, z1 = AC
    c = "zinc"
    k.slab(x0, x0 + 2, y0, y1, 90, z1, c)
    k.slab(x1 - 2, x1, y0, y1, 90, z1, c)
    k.slab(x0 + 2, x1 - 2, y1 - 2, y1, 90, z1, c)
    k.slab(x0 + 2, x1 - 2, y0, y1 - 2, z1 - 2, z1, c)
    k.slab(x0 + 2, F(1240), y0, y1 - 2, z0 - 2, z0, c)
    k.slab(F(1240), x1 - 2, y0, y0 + 120, z0 - 2, z0, c)
    front(k, y0 + 2)
    # face round the openings
    k.slab(x0, F(1306), 1652, z1, 0, 2, c)
    k.slab(x0, x1, 590, 640, 0, 2, c)
    k.slab(x0, F(906), 540, 590, 0, 2, c)
    k.slab(F(1420), x1, 540, 590, 0, 2, c)
    k.slab(F(906), F(1420), 540, 558, 0, 2, c)
    k.slab(F(906), F(1010), 558, 568, 0, 2, c)
    k.slab(x0, x1, 500, 540, 0, 2, c)
    k.slab(F(1160), F(1176), 128, 500, 0, 2, c)
    k.slab(F(1448), x1, 128, 500, 0, 2, c)
    k.slab(x0, x1, 90, 128, 0, 2, c)
    k.at(0, 0, 0)
    # fan guard on the roof, under the perforated field of the top cover
    k.at(F(1150), -215, z1)
    k.tube([(92, 0), (96, 1), (96, 14), (90, 16), (88, 4)], "black2", "z", 28)
    k.tube([(26, 0), (26, 12), (22, 15)], "black2", "z", 14)
    k.blades(26, 84, 7, 5, 5, "black2")
    for r in (40, 58, 76, 90):
        k.ring(r, 17, 1.2)
    for i in range(4):
        k.wire([(92 * c, 92 * s, 17) for c, s in ((0, 0), ((1, 0), (0, 1), (-1, 0), (0, -1))[i])], 1.6, "bright", 5)
    k.at(0, 0, 0)


def ac_breakers(k):
    """Five breaker openings at the right of the AC cover."""
    front(k, AC[2] + 2)
    c = "zinc"
    k.slab(F(1306), F(1346), 640, 1700, 0, 2, c)
    k.slab(F(1430), AC[1], 640, 1700, 0, 2, c)
    z = 640
    for i in range(6):
        t = 700 + 190 * i if i < 5 else 1700
        k.slab(F(1346), F(1430), z, t, 0, 2, c)
        z = t + 92
        if i < 5:
            keep = k.m
            for j in range(2):
                k.put(keep)
                front(k, AC[2] + 9)
                k.breaker(F(1368) + 40 * j, t + 46, 36, 84)
            k.put(keep)
    k.at(0, 0, 0)


def ac_cover(k):
    """Door of the compartment; the four fasteners are at its right edge."""
    front(k, AC[2])
    x0, x1 = AC[0] + 1, F(1305)
    k.slab(x0, x1, 641, 1651, 2, 4, "zinc2", 1)
    for a, b in ((x0 + 3, x0 + 5), (x1 - 5, x1 - 3)):
        k.slab(a, b, 645, 1647, -14, 2, "zinc2")
    for z in (652, 652 + 330, 652 + 660, 1640):
        k.bar(x1 - 12, z, 0, 9, 4, 8, "steel", "z", 12)
        k.slab(x1 - 18, x1 - 6, z - 1.2, z + 1.2, 8, 9.5, "bright")
    k.slab(x0 - 2, x0 + 5, 660, 1632, 4, 6.5, "steel")
    k.at(0, 0, 0)


def cover_c(k):
    """Cover over the cable entry, 12 screws."""
    x0, x1, z0, z1 = COVER_C
    front(k, AC[2])
    k.slab(x0 - 6, x1 + 6, z0 - 6, z1 + 6, 2, 4.5, "zinc2", 1)
    w, h = x1 - x0 - 24, z1 - z0 - 24
    for u, v in (
        (0, 0),
        (0.33, 0),
        (0.67, 0),
        (1, 0),
        (1, 0.33),
        (1, 0.67),
        (1, 1),
        (0.67, 1),
        (0.33, 1),
        (0, 1),
        (0, 0.67),
        (0, 0.33),
    ):
        k.bolts((x0 + 12 + w * u, z0 + 12 + h * v, 4.5), r=6.5)
    k.at(0, 0, 0)


def cover_d(k):
    """Plain cover beside it, over the bus bars of the 415 Hz input."""
    front(k, AC[2])
    k.slab(F(1170), F(1454), 122, 506, 2, 4.5, "zinc2", 1)
    for u in (F(1182), F(1442)):
        for v in (134, 494):
            k.screw(u, v, 4.5, 6)
    k.at(0, 0, 0)


def tail_box(k):
    """Box of the connector tailgate, open to the rear, with the box above it and the connector blocks at its side."""
    x0, x1, y0, y1, z0, z1 = TAIL
    c = "zinc"
    k.slab(x0, x0 + 2, y0, y1, z0, z1, c)
    k.slab(x1 - 2, x1, y0, y1, z0, z1, c)
    k.slab(x0 + 2, x1 - 2, y0, y0 + 2, z0, z1, c)
    k.slab(x0 + 2, x1 - 2, y0 + 2, y0 + 45, z0, z0 + 2, c)
    k.slab(x0 + 2, x1 - 2, y0 + 142, y1, z0, z0 + 2, c)
    k.slab(x0 + 2, x1 - 2, y0 + 2, y1, z1 - 2, z1, c)
    k.slab(F(985), F(1345), 90, FY - 40, 1330, 1690, "zinc2", 2)
    rear(k, FY - 40)
    for u in (-F(1332), -F(998)):
        for v in (1344, 1676):
            k.screw(u, v, 0, 6)
    k.slab(-F(1470), -F(1390), 1310, 1700, 0, 3, c)  # hinged bracket beside the box
    k.at(0, 0, 0)
    for z in (690, 800, 1130):
        k.on((x0, 230, z), (0, -1, 0))
        k.slab(-34, 34, -44, 44, 0, 34, "black2", 3)
        k.slab(-26, 26, -30, 30, 34, 40, "casting", 2)
        k.bar(-10, 14, 0, 9, 40, 44, "brass", "z", 10)
        k.bar(12, -12, 0, 9, 40, 44, "brass", "z", 10)
    k.at(0, 0, 0)


def cover_b(k):
    """Shielding cover of the tailgate with its 28 screws."""
    x0, x1, _, y1, z0, z1 = TAIL
    rear(k, y1)
    k.slab(-x1 - 4, -x0 + 4, z0 - 4, z1 + 4, 0, 2.5, "zinc2", 1)
    w, h = x1 - x0 - 24, z1 - z0 - 24
    for i in range(10):
        for u in (0, 1):
            k.bolts((-x1 + 12 + w * u, z0 + 12 + h * i / 9, 2.5), r=6.5)
    for i in range(1, 5):
        for v in (0, 1):
            k.bolts((-x1 + 12 + w * i / 5, z0 + 12 + h * v, 2.5), r=6.5)
    k.at(0, 0, 0)


def near(arts, mat):
    """{part: objects} of frame 15 for the shut machine."""
    out = {}

    def put(name, *draws):
        k = Works(arts, mat)
        for d in draws:
            d(k)
        out.setdefault(name, []).append(k.out(name))

    put("bay", cable_bay, bundle)
    put("emergency", emergency)
    put("breakers_front", lambda k: breakers(k, -1))
    put("breakers_rear", lambda k: breakers(k, 1))
    put("rack", rack)
    put("rear_panels", rear_panels)
    for i in range(len(SHELF)):
        put(f"supply_{i}", lambda k, i=i: supply(k, i))
    put("ac_box", ac_box)
    put("ac_breakers", ac_breakers)
    put("ac_cover", ac_cover)
    put("cover_c", cover_c)
    put("cover_d", cover_d)
    put("tail_box", tail_box)
    put("cover_b", cover_b)
    k = Works(arts, mat)
    knob(k)
    out["emergency"].append(mark(k.out("knob"), "lever_emergency"))
    return out
