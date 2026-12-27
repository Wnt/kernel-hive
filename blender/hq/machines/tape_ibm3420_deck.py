"""What the front door of an IBM 3420 covers: deck, reels, head, capstan, vacuum columns with the two loops of tape.

Hub centres, bearings and column walls are measured from the square-on photo; the order of the parts along the tape is that of the drawings
in the maintenance manual (volume 2, 08-400 and 08-465). Depths are ESTIMATE.
"""

import math

from machines.tape_ibm3420_kit import round_corner

DECK = -255.0  # face of the deck
T0, T1 = DECK - 27.5, DECK - 14.8  # front and rear edge of the half-inch tape in the columns
HUB = 174.0  # both reels turn on this x
AXIS = 1313.0
REEL = 133.4  # 10 1/2 in
CAPSTAN = (-75, 1118, 23)
LOOPS = ((760, 330), (560, 470), (690, 610))  # foot of the left and right loop, unit by unit
L_IN, L_OUT, R_IN, R_OUT = -91.0, -154.0, 95.0, 156.0  # walls of the columns


def deck(k):
    """White deck plate, side covers, and the casting they stand on."""
    y = DECK
    for x0, x1, z0, z1 in ((-355, 355, 1176, 1486), (-355, -172, 1092, 1176), (172, 355, 1092, 1176)):
        k.slab(x0, x1, y, y + 4, z0, z1, "white")
    k.slab(-172, 172, y + 1, y + 4, 974, 1176, "smoke")
    casting(k)
    return k.out("deck")


def casting(k):
    """Rear of the deck: cast aluminium with ribs, and the lugs it hangs from."""
    y = DECK + 4
    k.slab(-340, 340, y, y + 16, 962, 1478, "cast")
    for z in (966, 1052, 1190, 1470):
        k.slab(-336, 336, y + 16, y + 26, z - 4, z + 4, "cast")
    for x in (-336, -100, 100, 336):
        k.slab(x - 4, x + 4, y + 16, y + 26, 970, 1466, "cast")
    for s in (-1, 1):
        k.slab(*sorted((s * 262, s * 332)), y + 16, y + 64, 1444, 1468, "cast")
        k.rod(s * 300, y + 42, 1468, [(8, -52), (8, 16)], "steel", "z", 8)
        k.rod(s * HUB, y + 16, AXIS, [(104, 0), (104, 5), (98, 9)], "cast", n=20)


def side_covers(k):
    """[left, right] covers beside the columns, with a catch of the column door at the left."""
    out = []
    for q, x0, x1 in ((k, -355, -178), (k.new(), 178, 355)):
        q.slab(x0, x1, DECK - 1, DECK + 4, 112, 1089, "white")
        q.rod(-206 if x0 < 0 else 206, DECK - 1, 1010, [(4, -1.5), (4, 0)], "steel", n=8)
        out.append(q.out("side_cover_left" if x0 < 0 else "side_cover_right"))
    return out


def hubs(k):
    """Machine reel hub at the left; file reel hub with its latch, studs and the two cartridge restraints at the right."""
    k.round = True
    y = DECK
    k.rod(-HUB, y, AXIS, [(46, -14), (46, 0)], "black", n=24)
    k.rod(HUB, y, AXIS, [(47, -46), (50, -42), (50, -12), (62, -12), (62, 0)], "black", n=28)
    k.rod(HUB, y, AXIS, [(43, -46.8), (43, -46)], "tile", n=28)
    k.slab(HUB + 48, HUB + 88, y - 7, y, AXIS - 24, AXIS + 24, "black", 1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.rod(HUB + 42 * sx + 6, y, AXIS + 53 * sz, [(5.5, -9), (5.5, 0)], "steel", n=8)
    k.arc(HUB, AXIS, 137, 159, 50, 156, y - 40, y, "black", 16)
    k.arc(HUB, AXIS, 137, 159, -58, -10, y - 40, y, "black", 8)
    for a in (58, 100, 148, -50, -18):
        t = math.radians(a)
        k.rod(HUB + 148 * math.cos(t), y - 40, AXIS + 148 * math.sin(t), [(3, -1), (3, 0)], "steel", n=8)
    return k.out("hubs")


def reel(k, name):
    """Tape reel. The machine reel stays on the unit, the file reel comes from the library."""
    k.round = True
    s = 1 if name == "reel_file" else -1
    x, y = s * HUB, DECK
    front = y - 32
    hole = 51 if s > 0 else 0
    pack = 118 if s > 0 else 96
    if k.fine and hole:  # open in the middle, so that it goes over its hub
        k.ring(name, x, front - 0.4, AXIS, hole, REEL)
        rim = 48
        for prof, col in (
            ([(hole + 0.2, 0), (REEL, 0), (REEL, 2.6), (hole + 0.2, 2.6)], "clear"),
            ([(hole + 0.2, 3), (pack, 3), (pack, 15.5), (hole + 0.2, 15.5)], "tape"),
            ([(hole + 0.2, 16), (REEL, 16), (REEL, 18), (hole + 0.2, 18)], "clear"),
        ):
            k.at(x, front, AXIS).lathe(prof, col, rim)
        k.home()
        return k.out(name)
    k.disc(name, x, front - 0.4, AXIS, REEL)
    if hole:
        k.rod(x, front, AXIS, [(hole, -1.2), (hole + 3, -1.2), (hole + 3, 0)], "black", n=28)
    rim = 48 if k.fine else 32
    k.rod(x, front, AXIS, [(REEL - 1, 0), (REEL, 1), (REEL, 2.6)], "clear", n=rim)
    k.rod(x, front, AXIS, [(pack, 3), (pack, 15.5)], "tape", n=rim)
    k.rod(x, front, AXIS, [(REEL, 16), (REEL, 18)], "clear", n=rim)
    if s < 0:
        k.rod(x, front, AXIS, [(70, -3.6), (72, -0.4)], "tile", n=28)
    return k.out(name)


def head(k):
    """Threading channels, read/write head under its black cover, the two tachometer rollers and the capstan."""
    k.round = True
    y = DECK
    k.slab(-40, 11, y - 58, y, 1178, 1288, "black", 1)
    k.show("nine", 24, 9, -8, y - 58.4, 1272)
    k.rod(58, y, 1226, [(39, -11), (41, -9), (41, 0)], "black", n=28)
    k.arc(-HUB, AXIS, 137, 150, -74, -36, y - 32, y, "black", 6)
    k.slab(-122, -42, y - 34, y, 1146, 1172, "black")
    k.slab(12, 124, y - 34, y, 1150, 1174, "black")
    k.slab(-42, 12, y - 30, y, 1146, 1174, "black")
    k.slab(-38, -20, y - 35, y - 30, 1150, 1172, "copper")
    k.slab(-14, 4, y - 36, y - 30, 1146, 1168, "brass")
    k.slab(20, 40, y - 38, y - 34, 1154, 1168, "brass")
    k.wire([(-6, y - 38, 1152), (4, y - 42, 1160), (8, y - 40, 1176)], 3.4, "yellow", 6)
    k.wire([(28, y - 36, 1142), (52, y - 38, 1146), (74, y - 36, 1144)], 2.4, "yellow", 5)
    for x, z in ((-112, 1158), (-52, 1164), (112, 1162), (52, 1168)):
        k.rod(x, y - 34, z, [(3, -1.2), (3, 0)], "steel", n=8)
    k.slab(-36, 86, y - 30, y, 1128, 1144, "black")
    k.bar(-30, 1122, 92, 1130, 7, y - 28, y, "guide")
    x, z, r = CAPSTAN
    k.rod(x, y, z, [(r + 1, -31), (r + 1, -29)], "guide", n=20)
    k.at(x, y, z)
    k.tube([(r, -29), (r, -5)], "black", "y", 24)
    k.home()
    drum(k, x, y - 29, z, r)
    k.rod(x, y, z, [(r + 1, -5), (r + 1, 0)], "guide", n=20)
    k.slab(x + 4, x + 34, y - 34, y - 3, z - 18, z + 18, "alu", 2)
    k.slab(x + 26, x + 62, y - 38, y - 2, z - 16, z + 16, "black", 1)
    k.show("caution", 30, 25.6, x + 43.5, y - 38.4, z)
    for x, z in ((-150, 1137), (146, 1150), (72, 1122)):
        k.rod(
            x,
            y,
            z,
            [(21, -36), (23, -34), (23, -30), (17, -30), (17, 0)] if x != 72 else [(13, -30), (13, 0)],
            "black",
            n=24,
        )
        if x != 72:
            k.rod(x, y, z, [(18.6, -36.6), (18.6, -36)], "brass", n=24)
            k.rod(x, y, z, [(17.6, -36.9), (17.6, -36.6)], "smoke", n=24)
    return k.out("head")


def drum(k, x, y, z, r):
    """Perforated face of the capstan."""
    u0, v0, u1, v1 = k.rects["capstan"][0]
    n = 24
    q = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n + 1)]
    a = k._add([(x + (r + 0.3) * c, y + d, z + (r + 0.3) * s) for c, s in q for d in (0, 24)])
    for i in range(n):
        s, t = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        j = a + 2 * i
        k.poly([j, j + 2, j + 3, j + 1], [(s, v0), (t, v0), (t, v1), (s, v1)][::1])


def columns(k):
    """Two vacuum columns: steel back, cast walls, the two bearings the tape turns on, air slots at the feet."""
    k.round = True
    y = DECK
    k.slab(-172, 172, y - 2, y + 3, 112, 974, "column")
    k.slab(-84, 88, y - 27, y - 2, 126, 978, "column")
    for x, z1 in ((L_OUT - 4, 1111), (L_IN + 3.5, 980), (R_IN - 3.5, 984), (R_OUT + 4, 1124)):
        k.slab(x - 3.5, x + 3.5, y - 28, y, 120, z1, "guide")
    k.bar(-79, 1002, 82, 1011, 9, y - 28, y, "guide")
    k.bar(-72, 1008, 56, 1099, 12, y - 28, y, "guide")
    for x, z in ((-79, 994), (82, 1000)):
        k.rod(x, y, z, [(16, -31), (17, -30), (17, 0)], "guide", n=20)
        k.rod(x, y, z, [(15, -31.6), (15, -31)], "black", n=20)
    for a, b in ((L_OUT, L_IN), (R_IN, R_OUT)):
        k.slab(a + 2, b - 2, y - 26, y - 2, 112, 124, "black")
        for i in range(9):
            u = a + 6 + (b - a - 12) * i / 8
            k.slab(u - 1.2, u + 1.2, y - 27.5, y - 26, 113, 123, "steel")
        m = (a + b) / 2
        for z in (300, 420, 800, 900):
            k.rod(m, y - 2, z, [(2.4, -0.6), (2.4, 0)], "guide", n=6)
    for z in (520, 260):  # catches of the column door
        k.slab(-177, -172, y - 26, y - 1, z, z + 34, "steel")
    return k.out("columns")


def tape(k, n):
    """[over the head, loops in the columns]. The loops hang at different heights, because each reel follows by itself."""
    left, right = LOOPS[n]
    t0, t1, cut = T0 + 2, T1 + 2, 1112
    x, z, q = CAPSTAN
    k.ribbon([(HUB - 100, AXIS - 84), (128, 1164), *round_corner(146, 1150, 17.5, 140, 0, 5), (R_OUT - 1, cut)], t0, t1)
    pts = [(35.8, 1095.2), (56, 1110), *round_corner(72, 1122, 13.6, 200, 90, 5)[2:], (10, 1144), (-50, 1143.5)]
    k.ribbon([*pts, *round_corner(x, z, q + 0.8, 90, 180, 6), (L_IN - 1, cut)], t0, t1)
    k.ribbon([(L_OUT + 1, cut), *round_corner(-150, 1137, 17.6, 180, 90, 4), (-HUB + 40, AXIS - 122)], t0, t1)
    over = k.out("tape")
    k = k.new()
    r = (R_OUT - R_IN) / 2 - 1
    pts = [(R_OUT - 1, cut), *round_corner((R_IN + R_OUT) / 2, right + r, r, 0, -180, 10)]
    pts += [*round_corner(82, 1000, 17.6, 0, 90, 5), (-60, 1012), *round_corner(-79, 994, 17.6, 60, 90, 2)]
    k.ribbon([*pts, (35.8, 1095.2)], t0, t1)
    r = (L_IN - L_OUT) / 2 - 1
    k.ribbon([(L_IN - 1, cut), *round_corner((L_IN + L_OUT) / 2, left + r, r, 0, -180, 10), (L_OUT + 1, cut)], t0, t1)
    return [over, k.out("tape_loops")]


def column_door(k, glass):
    """Glass door that closes both columns airtight, hinged at the right, with its black foam-lined head."""
    y0, y1 = DECK - 52, DECK - 40
    for x0, x1 in ((-172, -159), (159, 172)):
        k.slab(x0, x1, y0, y1 + 6, 108, 1120, "guide")
    k.slab(-159, 159, y0, y1 + 6, 108, 120, "guide")
    prof = [(-172, 1092), (172, 1092), (172, 1142), (120, 1172), (-60, 1172), (-172, 1156)]
    a = k._add([(x, y, z) for y in (y0 - 6, y1) for x, z in prof])
    m = len(prof)
    k.poly([a + i for i in range(m)], "black")
    k.poly([a + m + i for i in reversed(range(m))], "black")
    for i in range(m):
        j = (i + 1) % m
        k.poly([a + j, a + i, a + m + i, a + m + j], "black")
    k.slab(-110, 90, y1, y1 + 3, 1104, 1134, "foam")
    for z in (240, 560):
        k.slab(-178, -166, y0 - 3, y1, z, z + 30, "steel")
    pane = k.pane("column_glass", -159, 159, 120, 1094, y0 + 4, y0 + 10, glass)
    return [k.out("column_door"), pane]


COLUMN_HINGE = (172, DECK - 44, 600)
