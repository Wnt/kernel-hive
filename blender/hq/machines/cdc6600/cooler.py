"""The refrigeration unit behind the narrow door: a grey frame on the rails, the compressor on springs with its finned cylinders, the
condenser head with its copper pipes, the pressure control and the starter box. Measured in the front picture, depths are estimates."""

import math

import geo


def at(px, py):
    """Point of the crop of the museum photo (1462 x 2520) as s, z: its frame is 1.0 wide from s 547 to 78."""
    return 552 - 0.352 * px, 1098 - 0.3665 * (py - 40)


def parts(f, m, arts):
    out = []

    def go(points, d, rad, mat, n=8, per=5):
        """Pipe through (px, py[, d]) points."""
        path = [(*at(p[0], p[1]), p[2] if len(p) > 2 else d) for p in points]
        out.append(geo.tube("pipe", [(f.k * s, e, z) for s, z, e in path], rad, m[mat], n, per))

    def disc(px, py, rad, d0, d1, mat, n=20, r=0.0):
        s, z = at(px, py)
        out.append(geo.cylinder("disc", rad, d0, d1, "y", m[mat], (f.k * s, z), n, r))

    def nut(px, py, rad, length, d, mat="cd_brass", up=False):
        s, z = at(px, py)
        if up:
            out.append(geo.cylinder("nut", rad, z - length / 2, z + length / 2, "z", m[mat], (f.k * s, d), 6))
        else:
            out.append(geo.cylinder("nut", rad, f.k * s - length / 2, f.k * s + length / 2, "x", m[mat], (d, z), 6))

    # the unit's own frame, a little back from the wing's
    grey = m["grey"]
    d = (88.0, 122.0)
    a, b, z0, z1 = 106.0, 545.0, 214.0, 1026.0
    t = 34.0
    out += [f.box("unit", s, d, z, grey, 1.2, 1) for s, z in (((a, a + t), (z0, z1)), ((b - t, b), (z0, z1)), ((a + t, b - t), (z1 - t, z1)), ((a + t, b - t), (z0, z0 + 42)))]
    out.append(f.box("shelf", (a, b), (140, 420), (730, 746), m["cd_iron"]))  # carries the condenser
    out.append(f.box("bar", (a, b), (380, 400), (1040, 1066), m["cd_iron"]))
    # latch on the cross rail
    s, z = at(1255, 110)
    out.append(f.box("latch", (s - 13, s + 13), (22, 27), (z - 32, z + 50), m["cd_steel"], 0.6, 1))
    out.append(geo.cylinder("latch", 8, 14, 24, "y", m["cd_steel"], (f.k * s, z - 20), 10, 1))
    out.append(f.box("latch", (s + 10, s + 46), (30, 40), (z - 30, z - 14), m["cd_steel"], 2, 1))
    # condenser head: a black flange with six bolts before a long vessel
    disc(775, 790, 82, 165, 190, "cd_iron", 32, 3)
    disc(740, 760, 104, 190, 430, "cd_iron", 28, 6)
    for i in range(6):
        g = math.radians(60 * i + 12)
        disc(775 + 190 * math.cos(g), 790 - 186 * math.sin(g), 8, 156, 166, "cd_dark", 6)
    # copper loop on it
    copper = "cd_copper"
    go([(810, 652), (680, 652), (600, 652), (545, 664), (516, 695), (508, 750), (508, 830), (509, 960), (511, 1100)], 150, 10.5, copper, 10, 2)
    go([(515, 970), (640, 970), (810, 970)], 150, 9.5, copper, 10, 2)
    for y in (655, 975):
        nut(715, y, 16, 26, 150)
        nut(790, y, 13, 26, 150)
    for y, r in ((1130, 13.5), (1172, 14.5), (1212, 12.5)):
        nut(517, y, r, 13, 150, "cd_brass", True)
    disc(785, 795, 13, 138, 168, "cd_brass", 6, 1)
    go([(790, 800, 140), (840, 850, 134), (930, 950, 140)], 140, 9, "cd_steel", 8, 3)
    go([(735, 540, 220), (735, 460, 220), (735, 345, 220)], 220, 9, copper, 8, 2)
    go([(735, 440, 220), (560, 450, 225), (450, 460, 230)], 220, 6, copper, 6, 3)
    nut(735, 470, 13, 30, 220, "cd_brass", True)
    # pressure control
    s0, zb = at(440, 560)
    s1, zt = at(128, 388)
    s1 = min(s1, b - t - 1)
    out.append(f.box("control", (s0, s1), (128, 176), (zb, zt), m["cd_iron"], 2.5, 2))
    s, z = at(268, 472)
    out.append(geo.decal("print", 96, 40, (f.k * (s0 + s1) / 2 - 3, 127.6, z), (1, 0, 0), (0, 0, 1), m["print"], arts["control"]))
    for x in (172, 285):
        s, z = at(x, 575)
        out.append(geo.cylinder("cap", 13, z - 8, z + 8, "z", m["cd_steel"], (f.k * min(s, 495), 150), 12, 2))
    go([(290, 590, 150), (330, 680, 134), (420, 780, 130), (440, 900, 132), (400, 1060, 150), (370, 1130, 170)], 140, 1.6, "cd_steel", 4, 4)
    # pipes at the left
    go([(130, 865, 170), (260, 850, 160), (330, 830, 158), (300, 780, 200)], 160, 6, copper, 8, 4)
    go([(130, 970, 175), (250, 990, 150), (350, 975, 148), (340, 930, 160), (290, 890, 210)], 160, 10, copper, 10, 5)
    disc(290, 905, 27, 205, 215, "cd_steel", 16)
    # hoses
    hose = "cd_hose"
    go([(520, 1225, 150), (522, 1380, 146), (528, 1560, 138), (560, 1670, 136), (625, 1645, 170)], 150, 12, hose, 10, 6)
    nut(612, 1640, 16, 20, 165)
    go([(395, 1790, 150), (370, 1890, 140), (270, 1990, 140), (130, 2000, 160)], 150, 12, hose, 10, 5)
    for y, r in ((1690, 13), (1735, 14), (1780, 12)):
        nut(398, y, r, 14, 152, "cd_brass", True)
    go([(435, 1440, 175), (425, 1560, 165), (405, 1680, 152)], 165, 7, copper, 8, 3)
    go([(130, 1190, 140), (470, 1215, 128), (760, 1280, 128), (1010, 1390, 132), (1110, 1500, 150), (1140, 1650, 165)], 130, 6.5, hose, 8, 5)
    go([(420, 900, 160), (560, 1100, 140), (770, 1265, 136), (980, 1355, 138), (1190, 1560, 160)], 130, 5, hose, 7, 5)
    go([(130, 1370, 190), (380, 1390, 180), (820, 1430, 176), (930, 1450, 176), (962, 1550, 190)], 180, 9, copper, 8, 5)
    go([(945, 540, 330), (960, 900, 330), (990, 1300, 330), (1010, 1560, 300)], 330, 6, copper, 6, 3)
    # compressor: body, finned cylinder with its copper coil, head, foot on a spring
    s, z = at(330, 1680)
    out.append(geo.cylinder("crank", 118, f.k * s - 60, f.k * s + 60, "x", m["cd_iron"], (340, z), 24, 10))
    s, z = at(620, 1660)
    for i in range(6):
        c = f.k * (s + 40 - 17 * i)
        out.append(geo.cylinder("fin", 82, c - 2, c + 2, "x", m["cd_iron"], (265, z), 20))
        if i < 4:
            q = [(c + 8, 265 + 87 * math.cos(g), z + 87 * math.sin(g)) for g in (math.radians(v) for v in range(70, 300, 28))]
            out.append(geo.tube("coil", q, 6, m[copper], 6, 2))
    out.append(geo.cylinder("barrel", 66, f.k * s - 80, f.k * s + 80, "x", m["cd_iron"], (265, z), 20))
    s, z = at(810, 1720)
    out.append(f.box("head", (s - 28, s + 28), (196, 330), (z - 62, z + 62), m["cd_iron"], 8, 2))
    for q in (-44, 0, 44):
        out.append(geo.cylinder("bolt", 6, 188, 198, "y", m["cd_steel"], (f.k * (s - 16), z + q), 6))
    s, z = at(740, 1960)
    out.append(f.box("foot", (s - 26, s + 34), (150, 260), (z - 6, z + 26), m["cd_iron"], 3, 1))
    out.append(geo.cylinder("bolt", 9, z - 22, z + 14, "z", m["cd_steel"], (f.k * s, 172), 6, 1))
    out.append(geo.cylinder("washer", 21, z - 20, z - 14, "z", m["cd_dark"], (f.k * s, 172), 16, 1))
    coil = [(f.k * s + 13 * math.cos(g), 172 + 13 * math.sin(g), z - 22 - 40 * i / 24) for i, g in enumerate(math.radians(60 * v) for v in range(25))]
    out.append(geo.tube("spring", coil, 2.4, m["cd_steel"], 5, 1))
    # the beam under the spring runs aslant, from the front at the hinge side to the rear at the other
    q = [(f.k * p, e) for p, e in ((s + 128, 126), (s + 72, 126), (s - 70, 262), (s - 14, 262))]
    q = q if f.k > 0 else q[::-1]
    out.append(geo.prism("beam", q[::-1], "z", z - 78, z - 62, m["cd_tan"], 1, 1))
    out.append(f.box("beam", (a + 4, b - 4), (300, 360), (z0, z0 + 44), m["cd_iron"]))
    # white marks on the two leads to the starter box
    for x, y, e in ((560, 1228, 128), (900, 1335, 130), (1060, 1440, 141)):
        p, h = at(x, y)
        out.append(geo.box("mark", (5, 15, 15), (f.k * p, e, h - 7.5), m["cd_ivory"], 2, 1))
    # starter box
    s0, zb = at(1185, 2090)
    s1, zt = at(925, 1640)
    s0 = a + t - 2
    out.append(f.box("starter", (s0, s1), (150, 300), (zb, zt), m["cd_box"], 7, 3))
    for x in (1045, 1140):
        s, z = at(x, 1630)
        out.append(geo.cylinder("gland", 11, z - 6, z + 8, "z", m["cd_steel"], (f.k * max(s, a + t + 10), 170), 8, 1))
    return out


def back(f, m):
    """Dark walls of the two compartments behind the open face."""
    v = m["cd_void"]
    out = [f.box("back", (40, 1690), (452, 455), (76, 2002), v), f.box("side", (598, 604), (66, 452), (76, 2002), v)]
    out += [f.box("side", (36, 40), (66, 452), (76, 2002), v), f.box("side", (1686, 1689.5), (66, 452), (76, 2002), v)]
    out += [f.box("floor", (40, 1686), (66, 452), (76, 96), v), f.box("ceiling", (40, 1686), (66, 452), (1996, 2002), v)]
    out.append(f.box("side", (66, 566), (66, 452), (1122, 1128), v))
    return out
