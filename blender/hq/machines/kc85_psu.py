"""Power supply of the KC 85/4: steel partition and floor strips, mains transformer, switching regulator, supply lead.

SCALED     from the photos of an opened machine, kc85.sources.md, section "Inside".
ESTIMATED  heights, the folds of the steel, and what lies under the transformer."""

import math

import geo
from machines import kc85_layout as lay
from machines import kc85_parts as boards

Z = lay.Z_MAIN  # the regulator board lies level with the main board
X0, X1 = 92.0, 187.0
TX, TY = 138.5, 190.0  # middle of the transformer
LEAD = (104.0, 47.0, 66.0)  # where the black sleeve of the supply lead begins, just beside the partition
PLUG = lay.main(lay.SUPPLY_X, 338)


def chassis(m, uv, rects):
    """Partition of yellow-passivated steel, two galvanised strips below, side sheet, plastic cover with the fuse."""
    s = m["passivated"]
    out = [
        geo.box("wall", (1.2, 214, 54), (X0 + 0.6, 127.5, 8), s, 0.2, 1),
        geo.box("wall", (5.0, 214, 1.2), (X0 + 2.5, 127.5, 61.6), s, 0.2, 1),
    ]
    g = m["galv"]
    # left: only under the transformer and at the front corner; right: all the way
    for a, b, y0, y1 in (
        (X0 + 0.2, X0 + 12, 153, 234.5),
        (X0 + 0.2, X0 + 11, 20.5, 31),
        (X0 + 0.2, X0 + 11, 143, 153.5),
        (175.5, X1 - 0.6, 20.5, 234.5),
    ):
        out.append(geo.box("strip", (b - a, y1 - y0, 1.2), ((a + b) / 2, (y0 + y1) / 2, 5.2), g, 0.2, 1))
    out.append(geo.box("strip", (1.2, 214, 9), (X1 - 1.2, 127.5, 5.2), g, 0.2, 1))
    k = boards.Kit(uv, rects)
    for x in (X0 + 6, 181.0):  # brackets carrying the regulator board
        for y in (26.0, 147.0):
            k.at(x, y, 6.4).box(8, 8, Z - 1.6 - 6.4, "galv")
    for x, y in ((X0 + 3, 24.5), (X0 + 3, 230.0)):  # its screws, front and rear, under red lacquer
        k.at(x, y, 62.8)
        k.tube([(2.9, 0), (2.9, 0.15)], "lacquer", "z", 10)
        k.tube([(2.5, 0.1), (2.5, 1.4), (2.0, 1.9)], "tin", "z", 12)
        k.box(4, 0.7, 0.08, "black", z=1.9)
    # dark cover over the mains terminals
    y, w = 229.5, 84.0
    k.at((X0 + X1) / 2 + 1, y, 6.4)
    k.box(w, 12, 38, "greyplastic", taper=0.4)
    k.box(27, 12, 13, "greyplastic", x=-27, z=38, taper=0.8)
    k.box(26, 12, 13, "greyplastic", x=26, z=38, taper=0.8)
    k.at((X0 + X1) / 2 + 27, y - 0.6, 57.45).label("fuse", 22, 3.8)
    k.at((X0 + X1) / 2 + 1, y - 1, 44.4)
    k.tube([(8.0, 0), (8.0, 14), (7.2, 15)], "black", "z", 20)
    for a in (45, 135):
        k.at((X0 + X1) / 2 + 1, y - 1, 59.4, a).box(8.6, 1.5, 0.5, "greyplastic")
    # clamp of the mains lead, and the lead on its way to the switch
    k.at()
    k.lead([(165, 236.5, 15), (168, 233.5, 13), (176, 225, 9.6), (181.5, 214, 12), (182.5, 200, 28)], 2.6, "wblack", 8)
    out.append(k.make("bits_chassis", m["bits"]))
    return out


def transformer(m, uv, rects):
    """EI 78 core lying flat, the coil standing through its window."""
    k, steel = boards.Kit(uv, rects), []
    k.at(TX, TY, 21)
    k.box(78, 65, 28, "core", floor=True)
    for i in range(1, 9):  # edges of the laminations
        k.box(78.3, 65.3, 0.35, "black", z=i * 3.1)
    for s in (-1, 1):
        x = TX + s * 31.5  # yellowish zinc-plated steel, like the partition
        steel.append(geo.box("clamp", (16.5, 66, 1.4), (x, TY, 49), m["passivated"], 0.3, 1))
        steel.append(geo.box("clamp", (5.4, 42, 1.4), (x, TY, 50.3), m["passivated"], 0.6, 1))
        k.box(16.5, 66, 1.4, "galv", x=s * 31.5, z=-1.4, floor=True)
        for t in (-1, 1):
            k.at(TX + s * 31.5, TY + t * 27.4, 50.4, 25 * s * t)
            k.tube([(3.6, 0), (3.6, 1.7), (3.0, 2.3)], "tin", "z", 14)
            k.box(6.0, 0.9, 0.08, "black", z=2.3)
            k.tube([(2.0, -39.2), (2.0, -30.6)], "tin", "z", 8)
            k.tube([(3.7, -34.8), (3.7, -31.8)], "tin", "z", 6)
            k.at(TX, TY, 21)
    # bobbin flanges and the bulging coil: a loft of rounded sections along y
    for s in (-1, 1):
        k.box(52, 1.6, 50, "bobbin", y=s * 20.6, z=-11, floor=True, taper=0.0)
        for i in range(5):
            k.box(5, 3.0, 4.0, "bobbin", x=-19 + i * 9.5, y=s * 22.4, z=36.2, floor=True)
    n, r, hw, hh = 28, 9.0, 24.6, 24.0
    ring = [
        (
            (hw - r) * (1 if math.cos(a) > 0 else -1) + r * math.cos(a),
            (hh - r) * (1 if math.sin(a) > 0 else -1) + r * math.sin(a),
        )
        for a in (2 * math.pi * (i + 0.5) / n for i in range(n))
    ]
    bulge = lambda x, zz: 1.7 * (1 - (x / hw) ** 2) * (1 if zz > 0 else -1) if abs(zz) > hh - 1.2 else 0  # noqa: E731
    k.at(TX, TY, 35)
    loops = [k._add([(x, y, zz + bulge(x, zz)) for x, zz in ring]) for y in (-19.8, 19.8)]
    u0, v0, u1, v1 = rects["coil"][0]
    for i in range(n):
        j = (i + 1) % n
        c = [(ring[i][0], 0), (ring[j][0], 0), (ring[j][0], 1), (ring[i][0], 1)]
        if ring[i][1] < 0 and ring[j][1] < 0:  # no print underneath
            k.poly([loops[0] + j, loops[0] + i, loops[1] + i, loops[1] + j], "coiltape")
            continue
        uvs = [(u0 + (u1 - u0) * (0.5 + x / hw / 2), v0 + (v1 - v0) * t) for x, t in c]
        k.poly([loops[0] + j, loops[0] + i, loops[1] + i, loops[1] + j], [uvs[1], uvs[0], uvs[3], uvs[2]])
    # leads: two thick brown ones to the regulator, two black ones to the fuse
    k.at()
    for x0, x1, y1 in ((-14, 150, 141.0), (4, 173, 138.0)):
        k.lead(
            [
                (TX + x0, TY - 21, 55),
                (TX + x0 - 1, TY - 27, 55.5),
                (TX + x0 + 1, TY - 34, 50),
                ((TX + x0 + x1) / 2, y1 + 6, 38),
                (x1, y1, 27),
                (x1, y1 - 0.5, Z + 5),
            ],
            1.5,
            "wamber",
            7,
        )
    for x0 in (-6, 0):
        k.lead(
            [
                (TX + x0, TY + 21, 55),
                (TX + x0 + 1, TY + 27, 57.6),
                (TX + x0 + 6, TY + 33, 58.6),
                (TX + 4 + x0 / 2, TY + 36.0, 55),
            ],
            1.5,
            "wblack",
            7,
        )
    return [k.make("bits_transformer", m["bits"]), *steel]


def regulator(m, uv, rects):
    """Switching regulator with the B260D, on red-brown laminate."""
    cut = [
        (0, 180),
        (0, 640),
        (200, 890),
        (1430, 890),
        (1430, 0),
        (1345, 0),
        (1345, 135),
        (495, 135),
        (495, 0),
        (190, 0),
    ]
    r1, r2 = rects["supply"][0], rects["supply_low"][0]
    back = lambda x, y: ((y - 8.5) * 10 / lay.PW, (x - 95.5) * 10 / lay.PH)  # noqa: E731

    def top(x, y):
        u, v = back(x, y)
        return r1[0] + (r1[2] - r1[0]) * u, r1[3] - (r1[3] - r1[1]) * v

    def low(x, y):  # that picture is mirrored and stands on end
        u, v = back(x, y)
        return r2[0] + (r2[2] - r2[0]) * (1 - v), r2[1] + (r2[3] - r2[1]) * u

    ob = boards.board("bits_regulator", [lay.supply(*p) for p in cut], Z - 1.6, Z, m["bits"], top, low, uv["phenedge"])
    k = boards.Kit(uv, rects)
    at = lambda u, v, rz=0, z=0: k.at(*lay.supply(u, v), Z + z, rz)  # noqa: E731
    for u, v, d, h in lay.SUPPLY_CANS:
        at(u, v)
        k.can(d, h)
    for u, v, d, h in lay.SUPPLY_FILM:
        at(u, v)
        k.tube([(d / 2 - 0.5, 0.6), (d / 2, 1.2), (d / 2, h - 1), (d / 2 - 1.6, h, "cream")], "filmyellow", "z", 16)
        k.wire([(0, 0, h), (0, 0, h + 1.6), (d / 2 + 1, 0, h - 2), (d / 2 + 1, 0, -0.2)], 0.4, "pin", 4)
    for u, v, turn in lay.SUPPLY_DIODES:
        at(u, v, 90 + turn)
        k.tube_at(4.4, [(1.9, -4.2), (2.7, -3.8), (2.7, 3.8), (1.9, 4.2)], "diode")
        for s in (-1, 1):
            k.wire([(s * 4, 0, 4.4), (s * 6.4, 0, 4.4), (s * 7, 0, -0.2)], 0.55, "pin", 4)
    # big round diode standing up
    at(341, 146)
    k.tube([(4.1, 0.4), (4.1, 7), (3.4, 7.4, "black")], "tin", "z", 18)
    k.wire([(0, 0, 7.4), (0, 0, 9.5), (0, -5.5, 8), (0, -6.4, -0.2)], 0.5, "pin", 4)
    # storage choke under its blue cap
    at(283, 652)
    k.box(36.8, 41.6, 22, "choke", z=0.5, taper=0.7)
    k.quad([(17.9, -20.3, 22.55), (17.9, 20.3, 22.55), (-17.9, 20.3, 22.55), (-17.9, -20.3, 22.55)], "choke")
    k.tube([(3.3, 22.4), (3.3, 23.0), (2.6, 23.0), (2.4, 22.7, "black")], "cream", "z", 18)
    # mains switch with its key; the cap is pulled off
    at(261, 355)
    k.box(18, 32.8, 13.4, "cream", z=0.5, taper=0.5)
    for i in range(2):
        for s in (-1, 1):
            k.box(3.4, 1.6, 1.6, "pin", s * 4.6, 6 - i * 13, 13.8)
    x, y = lay.supply(0, 355)
    k.at(133.0, 9.6, 16.4).box(6.6, 9.4, 6.0, "cream", floor=True)
    for u in (30, 470):  # metal ears of its frame
        for v in (232, 478):
            at(u, v)
            k.box(6, 7, 1.0, "tin", z=2.4, floor=True)
            k.tube([(1.9, 3.4), (1.5, 4.4)], "solder", "z", 9)
    # ferrite rods with orange wire
    for u, v, ln, turn in ((279, 95, 29, 119), (775, 718, 17, 90), (936, 718, 17, 90)):
        at(u, v, turn)
        k.tube_at(3.4, [(2.2, -ln / 2), (2.2, ln / 2)], "diode")
        a = ln / 2 - 2.6
        k.at(*lay.supply(u, v), Z, turn)
        keep = k.m
        k.m = keep @ boards.Matrix.Translation((0, 0, 3.4))
        nn = round(a * 2 / 1.1)
        prof = [q for i in range(nn) for q in ((2.55, -a + i * 1.1), (3.0, -a + i * 1.1 + 0.55))]
        k.tube([*prof, (2.55, a)], "copper", "x", 9)
        k.m = keep
    # controller, trimmers, small parts
    at(800, 546, 90)
    k.dip(16, 7.62, "B260D|X116")
    for u, v in ((746, 329), (971, 564)):
        at(u, v)
        k.tube([(4.2, 0.8), (4.2, 3.6), (3.6, 4.2, "tin")], "black", "z", 16)
        k.box(1.2, 5.2, 0.1, "black", z=4.2)
        for s in (-1, 1):
            k.box(2.6, 2.0, 0.5, "tin", x=s * 2.6, y=-5.0, z=0.5, floor=True)
    pads = lambda u, v: lay.supply(u, v)  # noqa: E731
    for a in ((460, 228, 685, 254, "o"), (775, 485, 870, 487, "g"), (1040, 230, 1275, 230, "n"), (640, 536, 690, 486, "n"), (762, 230, 830, 262, "y"), (700, 670, 762, 668, "y"), (780, 460, 850, 466, "n"),
              (800, 330, 850, 320, "o"), (1000, 640, 1050, 650, "n"), (670, 765, 716, 768, "n"), (1010, 440, 1050, 470, "n")):  # fmt: skip
        if math.dist(a[:2], a[2:4]) > 90:
            boards.resistor(k, pads, *a, z=Z)
        else:
            at((a[0] + a[2]) / 2, (a[1] + a[3]) / 2)
            k.tube([(1.0, 0.8), (1.3, 1.6), (1.15, 2.4), (1.15, 5.6), (1.3, 6.4), (0.9, 7.2)], "bodyb", "z", 7)
            k.wire([(0, 0, 7.2), (0, 1.0, 8.0), (0, 3.0, 6.5), (0, 3.2, -0.2)], 0.3, "pin", 3)
    for u, v, c in (
        (840, 431, "redcap"),
        (946, 443, "redcap"),
        (885, 449, "bluecap"),
        (1170, 279, "bluecap"),
        (1133, 438, "bluecap"),
        (1363, 100, "bluecap"),
        (681, 568, "orange"),
    ):
        at(u, v, 90)
        k.drop(c, 4.8)
    for u, v in ((904, 364), (955, 412), (838, 638), (1030, 455)):
        at(u, v)
        k.to92()
    # two flat power parts: diode SY710 under its screw, and the switching transistor
    at(546, 553)
    k.box(14.4, 10.2, 4.2, "black", z=0.8, taper=0.2)
    k.box(5.0, 10.2, 1.4, "tin", x=9.4, z=0.8)
    k.at(*lay.supply(546, 604), Z + 2.2).tube([(2.6, 0), (2.6, 1.6), (2.2, 2.1)], "tin", "z", 12)
    k.box(4.2, 0.7, 0.08, "black", z=2.1)
    for u in (525, 572):
        k.at().wire(
            [
                (*lay.supply(u, 480), Z + 2.6),
                (*lay.supply(u, 380 if u < 550 else 440), Z + 2.4),
                (*lay.supply(u, 372 if u < 550 else 432), Z),
            ],
            0.6,
            "pin",
            4,
        )
    at(946, 740)
    k.box(3.6, 8, 11, "black", z=3.5, floor=True)
    for i in (-1, 0, 1):
        k.wire([(0, i * 2.5, 3.6), (-1, i * 2.5, 0)], 0.45, "pin", 4)
    # fuse in its clips
    at(1355, 435)
    keep = k.m
    k.m = keep @ boards.Matrix.Translation((0, 0, 4.4))
    k.tube(
        [(2.6, -11, "tin"), (2.6, -5.6), (2.45, -5.5, "glassfuse"), (2.45, 5.5), (2.6, 5.6, "tin"), (2.6, 11)],
        "tin",
        "x",
        12,
    )
    k.m = keep
    for s in (-1, 1):
        k.box(4.6, 6.4, 3.2, "tin", x=s * 8.2, z=0.2)
    # screw lugs and bushes
    for u, v in ((543, 781), (978, 781), (50, 232), (50, 478)):
        at(u, v)
        k.box(8, 8, 0.8, "tin", z=0.2)
        k.tube([(1.7, 1.0), (1.5, 2.2)], "solder", "z", 9)
    for u, v in ((246, 50), (1378, 45), (256, 850), (1382, 838)):
        at(u, v)
        k.tube([(2.6, 0), (2.6, 1.0), (1.7, 1.0), (1.6, -0.4)], "brass", "z", 14)
    # sheet at the side, with a transistor screwed to it
    x = lay.supply(0, 853)[0]
    k.at(x, lay.supply(760, 0)[1], Z).box(1.4, 84, 40, "alu")
    k.at(x - 3.0, lay.supply(760, 0)[1], Z + 8).box(4.4, 10.4, 15, "black", floor=True)
    k.at(x - 5.2, lay.supply(760, 0)[1], Z + 19).tube([(3.4, -3.0), (3.4, 0)], "tin", "x", 6)
    # lamp POWER: the lens is the closed model's
    x, z = 109.6, 19.85
    for s in (-1, 1):
        k.at().wire(
            [(x + s * 0.9, 1.9, z), (x + s * 1.0, 12, z + 1.5), (x + s * 1.4, 23, Z + 4.5), (x + s * 1.4, 24, Z - 0.2)],
            0.3,
            "pin",
            4,
        )
    k.at()  # the two mains wires from the clamp to the switch
    for dx in (0, 2.6):
        k.lead(
            [
                (182.6 - dx, 202, 27.4 + dx),
                (182.4 - dx, 176, 42),
                (180 - dx, 150, 50 + dx),
                (172 - dx, 120, 54),
                (161 - dx, 92, 53 + dx),
                (150 - dx, 68, 50),
                (139 + dx * 2, 50, 42),
                (134 + dx * 2, 41, 27.2),
            ],
            1.35,
            "wblack",
            6,
        )
    # the wires of the supply lead, as far as the point where it crosses the partition
    x, y, z = LEAD
    for c, (u, v), dy in (
        ("wred", (430, 170), -1.6),
        ("wwhite", (628, 480), 1.6),
        ("wgreen", (940, 470), 0.4),
        ("wbrown", (960, 300), -0.4),
    ):
        a, b = lay.supply(u, v)
        k.at().lead(
            [
                (x - 1, y + dy, z),
                (x + 6, y + dy * 1.4 + 1, z - 3),
                (x + 14 + (b - y) * 0.12, y + (b - y) * 0.35, z - 14),
                (a, b, Z + 15),
                (a, b, Z),
            ],
            1.15 if c != "wgreen" else 0.9,
            c,
            6,
        )
    for u, v in ((530, 590), (900, 640), (640, 380), (740, 600), (1070, 540)):  # more solder on the underside
        k.at(*lay.supply(u, v), Z - 1.6, 0, 180).tube([(1.6, 0), (1.2, 1.2), (0.4, 1.8)], "solder", "z", 8)
    out = [ob, k.make("bits_regparts", m["bits"]), *sink(m, uv, rects)]
    return out


def sink(m, uv, rects):
    """Finned heat sink on edge in the cut-out of the board, with a TO-3 transistor among the fins."""
    y0, y1 = lay.supply(502, 0)[1], lay.supply(1338, 0)[1]
    x0, x1 = 94.6, 114.0
    ym = (y0 + y1) / 2
    prof = [(x1, y0), (x1, y1)]
    fins = [y1 - 0.6, y1 - 11, y1 - 20.5, y0 + 21.5, y0 + 11, y0 + 0.6]
    for y in fins:
        prof += [(x1 - 5, y + 1.3), (x0, y + 0.6), (x0, y - 0.6), (x1 - 5, y - 1.3)]
    ob = geo.prism("bits_sink", prof[::-1], "z", Z - 9.0, Z + 32, m["alu"])
    k = boards.Kit(uv, rects)
    k.at(x1 - 5, ym, Z + 11, 0, -90)
    k.box(26, 39, 1.8, "tin", floor=False, taper=0.5)
    k.tube([(10.0, 1.8), (10.0, 6.6), (9.0, 7.8)], "tin", "z", 24)
    for s in (-1, 1):
        k.at(x1 - 6.8, ym + s * 15, Z + 11, 0, -90).tube([(2.6, 0), (2.6, 1.6), (2.1, 2.2)], "tin", "z", 10)
        k.at(x1, ym + s * 5.6, Z + 11).tube([(0.6, 0), (0.6, 4.5)], "pin", "x", 6)
        k.wire([(3.6, 0, 0), (5.6, s * 1.5, -5), (6, s * 2, -11)], 0.55, "pin", 4)
        k.at(x1 + 2, ym + s * 27, Z).box(5.4, 7, 1.0, "tin")
    return [ob, k.make("bits_sinkparts", m["bits"])]


def supply_plug(m, uv, rects):
    """White plug that sits on the main board, and its four wires up to the black sleeve, which is a loose cable of the kit."""
    k = boards.Kit(uv, rects)
    px, py = PLUG
    z = Z + 2.6
    k.at(px, py, z)
    k.box(5.2, 28.4, 9.4, "white", floor=True, taper=0.3)
    for s in (-1, 1):
        k.box(7.0, 4.6, 7.4, "white", y=s * 11.6, z=1.2, floor=True, taper=0.3)
    k.at()
    for c, yy, dx, dy in (
        ("wwhite", -2.4, -1, -1),
        ("wbrown", -7.4, 1, -1),
        ("wgreen", 2.6, 1, 1),
        ("wred", 7.6, -1, 1),
    ):
        k.lead(
            [
                (px, py + yy, z + 9),
                (px + dx * 0.4, py + yy, z + 14),
                (px + dx, py + yy * 0.45, z + 21),
                (px + dx, py + dy, SLEEVE),
            ],
            1.0,
            c,
            6,
        )
    k.at(px, py, 0).tube([(2.7, SLEEVE - 3), (3.2, SLEEVE - 2.6), (3.2, SLEEVE)], "wblack", "z", 10)
    # the sleeve turns over the guide rail; its long straight part is `supply_cable`
    r, top = 10.0, LEAD[2]
    turn = [(px + r - r * math.cos(t), py, top - r + r * math.sin(t)) for t in (math.pi / 2 * i / 6 for i in range(7))]
    k.at()
    k.lead([(px, py, SLEEVE - 0.5), *turn, (px + r + 4, py, top)], 3.2, "wblack", 10)
    return [k.make("bits_supplyplug", m["bits"])]


SLEEVE = Z + 2.6 + 28  # height at which the four wires of the plug go into the black sleeve


def supply_cable(op):
    """The black sleeve between the regulator board and the plug."""
    x, y, z = LEAD
    return {
        "wires": ["#1a1a1c"],
        "r": 3.2,
        "a": op.end("psu_board", (x, y, z), (-0.6, 0.8, 0), (0, 0, 0)),
        "b": op.end("supply_plug", (PLUG[0] + 13.5, PLUG[1], z), (1, 0, 0), (0, 0, 0)),
        "reach": [30, 40],
    }
