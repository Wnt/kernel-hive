"""Inside of a CM-5 device cabinet, in the cabinet's own frame: card cages at the front left (two data router backplanes with the control
network between them) and at the rear (eight backplanes of processing nodes over two blowers), sheet metal and the plenum.
Places: Field Service Guide, figures 11, 33 to 36; heights of the front cages scaled from a photo. Looks: photos of the front cages.
What is an ESTIMATE is listed in cm5.sources.md."""

from machines import cm5_boards as boards
from machines.cm5_shape import slab

DEEP, TALL = boards.FRONT
FRONT_Y = 52  # front edges of the boards in the front cages
FRONT_Z = {"dr9": 1360, "cn10": 925, "dr8": 490}  # undersides of their boards
WALL = 484  # right wall of the cages; the cables run beyond it
REAR_Y = 763  # rear edges of the node boards
PN_DEEP, PN_TALL = boards.SIZES["pn"]
PN_Z = (1705, 1262, 819, 376)  # undersides of the four rows
COLUMN = ((542, 1088), (1092, 1636))  # BP0 to BP3 beside the power supplies, BP4 to BP7
TOP = 2112
HALF = 11  # the two boards of a module stand this far from its middle
CN_SLOTS = {0: "cn", 1: "cn", 2: "cn", 3: "cn", 4: "cn", 5: "cn", 6: "clk", 11: "dn"}  # as FROSTBURG's cage stands
slot = boards.slot


def front_board(k, n, z, kind, level, **kw):
    old = k.stand(slot(n), FRONT_Y, z)
    k.board(kind, level, **kw)
    k.m = old


def plane(k, x0, x1, y, z0, z1, way):
    """A backplane: bare strips along both ends, plated holes, a stiffener across; its pins show on the other side."""
    k.block(x0, x1, *sorted((y, y - way * 5)), z0, z1, "green")
    a, b = (x1, x0) if way > 0 else (x0, x1)
    f, g = y + way * 0.4, y - way * 5.4
    n = max(1, round((x1 - x0) / 160))
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        k.picture([(p, f, z0 + 9), (q, f, z0 + 9), (q, f, z1 - 9), (p, f, z1 - 9)], "plane")
        p, q = b + (a - b) * i / n, b + (a - b) * (i + 1) / n
        k.picture([(p, g, z0 + 9), (q, g, z0 + 9), (q, g, z1 - 9), (p, g, z1 - 9)], "plane_back")
    for z in (z0, z1 - 9):
        k.block(x0, x1, *sorted((y, y + way * 0.9)), z, z + 9, "bare_clk")
        for i in range(4):
            k.screw_at((x0 + 12 + (x1 - x0 - 24) * i / 3, y + way * 0.9, z + 4.5), "y", way, 3.4)


def guides(k, x0, x1, y0, y1, z, xs, foam=True):
    """Rails under and over a row of boards: a bar at each end, a guide for every slot, black foam below."""
    for a, b in ((y0, y0 + 9), (y1 - 9, y1)):
        k.block(x0, x1, a, b, z, z + 13, "zinc")
    for x in xs:
        for s in (-1, 1):
            k.block(x + s * 3 - 1.2, x + s * 3 + 1.2, y0 + 9, y1 - 9, z + 3, z + 12, "guide")
    if foam:
        k.block(x0, x1, y0 + 9, y1 - 9, z + 1, z + 2.4, "dark")


def front_cage(k, name, gone=()):
    """One of the three cages behind the narrow front panel, with its boards but for those that are pulled out."""
    z = FRONT_Z[name]
    kinds = CN_SLOTS if name == "cn10" else {n: "clk" if n == 8 else "dr" for n in range(17)}
    there = [n for n in kinds if n not in gone]
    for n in there:
        level = 0 if n + 1 in there else 1
        front_board(k, n, z, kinds[n], level)
    y1 = FRONT_Y + DEEP + 14
    plane(k, 76, WALL, y1, z - 6, z + TALL + 6, -1)
    for n in range(17):
        if n not in there:
            for v0, v1 in boards.PLUGS["dr" if name != "cn10" else "cn"]:
                k.receptacle(y1, z + TALL - v1, z + TALL - v0, -1, slot(n))
    k.block(76, WALL, y1 - 12, y1 - 0.5, z + TALL - 201, z + TALL - 179, "bright")
    xs = [slot(n) for n in range(17)]
    guides(k, 76, WALL, FRONT_Y + 14, y1, z - 14, xs)
    guides(k, 76, WALL, FRONT_Y + 14, y1, z + TALL + 2, xs)
    for x in (72, WALL):
        k.block(x, x + 2, 40, y1 + 6, z - 16, z + TALL + 18, "zinc")
    if name != "cn10":
        k.block(boards.RAIL_X0, WALL, 36, 44, z - 16, z - 1, "zinc")
        k.picture([(boards.RAIL_X0, 35.6, z - 16), (WALL, 35.6, z - 16), (WALL, 35.6, z - 1), (boards.RAIL_X0, 35.6, z - 1)], "rail")  # fmt: skip
    k.block(76, WALL, 44, y1, z - 32, z - 17, "foam")


def clear_covers(m):
    return [slab("sheet", 74, 500, 27, 30, z - 14, z + TALL + 14, m["acryl"], 0) for z in FRONT_Z.values()]


def channel(k):
    """The cables beside the front cages: a bundle in spiral wrap, as on the photo, and the leads of the network that go under the floor."""
    k.wrapped(504, 62, 112, 1990, 9)
    cols = ("cable", "cable", "wire_k", "cable")
    k.loom(
        [(512, 150, 1980), (512, 146, 1500), (510, 152, 1000), (512, 146, 500), (508, 150, 104)],
        cols,
        4,
        9,
        (0, 1, 0),
        3,
        (1, 2, 3),
        6,
    )
    for z in FRONT_Z.values():  # flat cables from behind each backplane
        for d in (90, 290):
            k.ribbon([(470, 250, z + d), (494, 256, z + d - 4), (516, 240, z + d - 50), (522, 214, z + d - 130)], (0, 0, 34), 4)  # fmt: skip
    for z in (300, 740, 1180, 1620, 1930):
        k.block(495, 534, 56, 60, z, z + 14, "bright")
        k.screw_at((527, 56, z + 7), "y", -1, 4)


def pn_slots(col):
    """x of the eight modules of two boards each, and of the clock and control network boards between them (fig 34)."""
    x0, x1 = COLUMN[col]
    mid, w = (x0 + x1) / 2, 56
    left = [mid - 44 - w * (n + 0.5) for n in range(4)]
    return [*left[::-1], *(2 * mid - x for x in left)], [mid - 13, mid + 13]


def rear_board(k, x, z, kind, level, **kw):
    old = k.stand(x, REAR_Y, z, False)
    k.board(kind, level, **kw)
    k.m = old


def module_levers(k, x, z):
    """The levers sit between the two boards of a module (fig 34)."""
    old = k.stand(x - HALF, REAR_Y, z, False)
    for y, s in ((PN_TALL, 1), (0, -1)):
        k.lever(y, s, -2 * HALF + 0.2, -1.8)
    k.m = old


def node_cage(k, col, row, gone=None, bare=False):
    """One backplane with its boards; `gone` is the module and `bare` tells that the control network board is out too."""
    x0, x1 = COLUMN[col]
    z = PN_Z[row]
    modules, small = pn_slots(col)
    for n, x in enumerate(modules):
        if n != gone:
            for d in (HALF, -HALF):
                rear_board(k, x + d, z, "pn", 1 if gone is not None and n == gone + 1 and d < 0 else 0, levers=0)
            module_levers(k, x, z)
    for i, x in enumerate(small):
        if not (bare and i == 1):
            rear_board(k, x, z, "cnh", 0)
    k.block((x0 + x1) / 2 - 27, (x0 + x1) / 2 + 27, REAR_Y - 24, REAR_Y - 21, z + 232, z + PN_TALL - 2, "zinc")
    y = REAR_Y - PN_DEEP - 14
    plane(k, x0 + 4, x1 - 4, y, z - 14, z + PN_TALL + 14, 1)
    if gone is not None:
        for d in (-HALF, HALF):
            for v0, v1 in boards.PLUGS["pn"]:
                k.receptacle(y, z + PN_TALL - v1, z + PN_TALL - v0, 1, modules[gone] + d)
    if bare:
        ((v0, v1),) = boards.PLUGS["cnh"]
        k.receptacle(y, z + 215 - v1, z + 215 - v0, 1, small[1])
    xs = [x + d for x in modules for d in (-HALF, HALF)] + small
    guides(k, x0 + 4, x1 - 4, y, REAR_Y - 16, z - 15, xs, False)
    guides(k, x0 + 4, x1 - 4, y, REAR_Y - 16, z + PN_TALL + 3, xs, False)


def plenum(k):
    """The front of the node backplanes: bars that share out the current, and the cables that bring it from the supplies. No picture
    shows this side: ESTIMATE."""
    y = REAR_Y - PN_DEEP - 22
    for col, (x0, x1) in enumerate(COLUMN):
        for r, z in enumerate(PN_Z):
            for h, c in ((66, "copper"), (326, "alu")):
                k.block(x0 + 24, x1 - 24, y - 14, y - 8, z + h, z + h + 26, c)
                for i in range(6):
                    k.screw_at((x0 + 50 + i * (x1 - x0 - 100) / 5, y - 14, z + h + 13), "y", -1, 5)
            k.block(x0 + 6, x1 - 6, y - 10, y, z + PN_TALL + 15, z + PN_TALL + 35, "zinc")
            # four heavy cables a backplane, out of the power bay
            end = x0 + 40 + (30 if col else 0)
            for i, (c, h) in enumerate((("wire_r", 79), ("wire_k", 339), ("wire_r", 79), ("wire_b", 339))):
                e = end + 24 * (i // 2) * 1.0 + 12 * (i % 2)
                zz = z + 190 + 13 * i - (16 if col else -16)
                if col:
                    pts = [(548, y - 60 - 8 * i, zz), (700, y - 64 - 8 * i, zz - 8), (960, y - 60 - 8 * i, zz), (e - 40, y - 46 - 6 * i, zz + (h - 190) * 0.2), (e, y - 26, z + h - (30 if h > 190 else -30)), (e, y - 17, z + h)]  # fmt: skip
                else:
                    pts = [(548, y - 40 - 6 * i, zz), (e - 14, y - 38 - 4 * i, zz + (h - 190) * 0.25), (e, y - 24, z + h - (30 if h > 190 else -30)), (e, y - 17, z + h)]  # fmt: skip
                k.cord(pts, 5, c, 5, 3)
                k.block(e - 6, e + 6, y - 17, y - 14, z + h - 12, z + h + 12, "tin")
    for z in PN_Z:
        k.block(541, 545, y - 110, y - 20, z + 160, z + 260, "black")


def post(k, x0, x1, y0, y1, z0, z1, face):
    """Upright of folded steel; `face` is where its row of square holes shows: (y, way)."""
    k.block(x0, x1, y0, y1, z0, z1, "zinc")
    y, s = face
    m = (x0 + x1) / 2
    n = int((z1 - z0) / 105)
    for i in range(n):
        z = z0 + 45 + i * 105
        h = 34 if i % 4 == 2 else 13
        q = [(m - 8, y, z), (m + 8, y, z), (m + 8, y, z + h), (m - 8, y, z + h)]
        a = k._add(q if s < 0 else q[::-1])
        k.poly([a, a + 1, a + 2, a + 3], "void")
        if i % 3 == 1:
            k.screw_at((m, y, z + 55), "y", s, 5)


def frame(k):
    """Uprights, walls between the thirds, floor and shelves."""
    z0, z1 = 62, TOP
    post(k, 18, 70, 32, 52, z0, z1, (31.5, -1))
    post(k, 536, 562, 32, 62, z0, z1, (31.5, -1))
    post(k, 1650, 1682, 32, 62, z0, z1, (31.5, -1))
    post(k, 536, 542, 742, 772, z0, z1, (772.5, 1))
    post(k, 1638, 1660, 742, 772, z0, z1, (772.5, 1))
    k.block(18, 20, 52, 294, z0, z1, "zinc")
    k.block(538, 541, 62, 742, z0, z1, "zinc")
    k.block(1638, 1641, 62, 742, z0, z1, "zinc")
    k.block(1088.6, 1091.4, 470, 764, z0, z1, "zinc")
    k.block(20, 1680, 32, 290, z0, 100, "dark")
    k.block(44, 1680, 290, 512, z0, 100, "dark")
    k.block(541, 1640, 512, 770, z0, 106, "dark")
    k.block(27, 538, 344, 347, z0, z1, "zinc")
    # plain plates over the upper cage and under the lower one
    k.block(72, 536, 40, 43, 1782, TOP, "zinc")
    k.block(72, 494, 40, 43, 104, 456, "zinc")
    for x in (84, 482):
        for z in (1796, 2030, 124, 440):
            k.screw_at((x, 40, z), "y", -1, 5)
    for col in COLUMN:
        k.block(col[0], col[1], 740, 768, 344, 358, "zinc")
