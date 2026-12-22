"""kenno (the cell): a hexagonal hall under a deep honeycomb, round a giant core memory.

Everything is built from one shape, the hexagon with a flat top. Walls are
numbered by their direction seen from the middle: 0 is the far wall, 60 degrees
the next one to the right, 180 the entrance.
"""

import math

import numpy as np

ROOT3 = math.sqrt(3)
ERAS = ["1960s–70s", "1980–1983", "1984–1989", "1990–1994", "1995–1999", "2000s", "2010s", "2020s"]
TINTS = ["#9a5b34", "#8f4a3c", "#c08a34", "#56766a", "#566f84", "#6d6078", "#6f7750", "#8d5f64"]


def shared(kit):
    kit.material("concrete", "#c9c0b3", "room/plaster-albedo.jpg", 3.2)
    kit.material("cell", "#cdc4b6", "room/plaster-albedo.jpg", 2.4)
    kit.material("joint", "#7d7061")
    kit.material("copper", "#b5683c", gloss=0.22)
    kit.material("bronze", "#4a3428", gloss=0.12)
    kit.material("honey", "#e0a02c")
    kit.material("oak", "#b98448", "room/desk-albedo.jpg", 1.3)
    kit.material("glass", "#dfeaec", gloss=0.06, alpha=0.1)
    kit.material("leaf", "#66753f", "room/carpet-albedo.jpg", 1.5)
    kit.material("block", "#54453a", "room/plaster-albedo.jpg", 1.6, gloss=0.05)
    kit.material("lamp", "#ffdfae", emit=6.0)


# -- hexagons -----------------------------------------------------------------
def corners(r):
    """Six corners (x, z) of a hexagon with its flat sides towards -z and +z."""
    return [(r * math.cos(i * math.pi / 3), r * math.sin(i * math.pi / 3)) for i in range(6)]


def hexagon(kit, material, r, y, x=0.0, z=0.0):
    """A level hexagon facing up, as its near and far halves."""
    h = r * ROOT3 / 2
    kit.quad(material, (x - r / 2, y, z + h), (x + r / 2, y, z + h), (x + r, y, z), (x - r, y, z), uv0=(x, -z))
    kit.quad(material, (x - r, y, z), (x + r, y, z), (x + r / 2, y, z - h), (x - r / 2, y, z - h), uv0=(x, -z))


def band(kit, material, r0, y0, r1, y1):
    """The six sides between two hexagons: a riser (r0 == r1), a tread or a slope."""
    low, high = corners(r0), corners(r1)
    for i in range(6):
        (ax, az), (bx, bz) = low[(i + 1) % 6], low[i]
        (cx, cz), (dx, dz) = high[i], high[(i + 1) % 6]
        kit.quad(material, (ax, y0, az), (bx, y0, bz), (cx, y1, cz), (dx, y1, dz))


def prism(kit, material, low, high, y0, y1, top=None):
    """Upright block between two outlines [(x, z), ...] of equal length."""
    n = len(low)
    points = [(x, y0, z) for x, z in low] + [(x, y1, z) for x, z in high]
    kit.mesh(material, points, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    kit.mesh(top or material, [(x, y1, z) for x, z in high], [tuple(reversed(range(n)))], uv="flat")


def grid(r, reach):
    """Centres of honeycomb cells of radius r within a square of +-reach."""
    columns, rows = int(reach / (1.5 * r)) + 1, int(reach / (ROOT3 * r)) + 1
    return [(1.5 * r * i, ROOT3 * r * (j + (i % 2) / 2))
            for i in range(-columns, columns + 1) for j in range(-rows, rows + 1)]


def honeycomb(kit, r, cells, to, mouth, back, lip=0.08, throat=0.2, lining=None):
    """Deep cells. to(u, v, depth) places a point; mouth(u, v) is the depth at which
    the cell there opens towards the hall and back the depth where it ends. The
    walls are thicker at the back, so the light grazes them."""
    for u, v in cells:
        material = lining(u, v) if lining else "cell"
        front = mouth(u, v)
        outer, inner, deep = corners(r), corners(r - lip), corners(r - throat)
        for i in range(6):
            k = (i + 1) % 6
            at = lambda ring, j, depth: to(u + ring[j][0], v + ring[j][1], depth)  # noqa: E731, B023
            kit.quad(material, at(inner, i, front), at(inner, k, front), at(deep, k, back), at(deep, i, back))
            kit.quad("cell", at(inner, k, front), at(inner, i, front), at(outer, i, front), at(outer, k, front))
            # Where the neighbour is shorter, the outside of this cell shows.
            a = math.pi / 3 * (i + 0.5)
            beside = mouth(u + math.cos(a) * ROOT3 * r, v + math.sin(a) * ROOT3 * r)
            if beside > front + 0.01:
                kit.quad("cell", at(outer, k, front), at(outer, i, front), at(outer, i, beside), at(outer, k, beside))


# -- walls --------------------------------------------------------------------
def facing(kit, apothem, degrees):
    """Local frame of a wall: x along it, +z into the hall."""
    a = math.radians(degrees)
    return kit.at(math.sin(a) * apothem, 0, -math.cos(a) * apothem, -a)


def on_wall(apothem, degrees, x, y, out):
    """A point in the same frame, for signs. Returns (position, rotY)."""
    a = math.radians(degrees)
    r = apothem - out
    return (math.sin(a) * r + math.cos(a) * x, y, -math.cos(a) * r + math.sin(a) * x), -a


def outline(hole):
    """(centre, foot, half width at the foot, half width at the waist, height)."""
    x, y, foot, waist, h = hole
    return [(x - foot, y), (x + foot, y), (x + waist, y + h / 2), (x + foot, y + h), (x - foot, y + h),
            (x - waist, y + h / 2)]


def pierced(kit, material, half, holes):
    """A strip of wall as high as its hexagonal holes, which stand side by side."""
    _, y, _, _, h = holes[0]
    for low, high, near, far in ((y, y + h / 2, 2, 3), (y + h / 2, y + h, 3, 2)):
        left = (-half, -half)
        for hole in holes:
            x, reach = hole[0], {2: hole[2], 3: hole[3]}
            kit.quad(material, (left[0], low, 0), (x - reach[near], low, 0), (x - reach[far], high, 0),
                     (left[1], high, 0))
            left = (x + reach[near], x + reach[far])
        kit.quad(material, (left[0], low, 0), (half, low, 0), (half, high, 0), (left[1], high, 0))


def reveal(kit, material, hole, depth, trim="copper", floor=None):
    """The thickness of the wall inside a hole, with a slim metal edge round it."""
    points = outline(hole)
    x, y, h = hole[0], hole[1] + hole[4] / 2, hole[4]
    grown = [(x + (px - x) * (1 + 0.16 / h * 2), y + (py - y) * (1 + 0.16 / h * 2)) for px, py in points]
    for i in range(6):
        (ax, ay), (bx, by) = points[i], points[(i + 1) % 6]
        (cx, cy), (dx, dy) = grown[(i + 1) % 6], grown[i]
        if i or not floor:
            kit.quad(material, (ax, ay, -depth), (bx, by, -depth), (bx, by, 0.04), (ax, ay, 0.04))
            kit.mesh(trim, [(ax, ay, 0.04), (bx, by, 0.04), (cx, cy, 0.04), (dx, dy, 0.04),
                            (cx, cy, 0), (dx, dy, 0)], [(0, 3, 2, 1), (2, 3, 5, 4)])
    if floor:
        kit.floor(floor, points[0][0] - 0.05, points[1][0] + 0.05, 0.0, -depth, hole[1] + 0.012)


def rail(kit, points, height=1.05):
    """Slender railing along a line of points at floor level."""
    for a, b in zip(points[:-1], points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        up = np.array([0, 1, 0])
        for level in (0.2, 0.4, 0.6, 0.8):
            kit.tube("copper", a + up * level, b + up * level, 0.008, 5)
        kit.tube("oak", a + up * height, b + up * height, 0.032, 10)
        count = max(1, round(np.linalg.norm((b - a)[[0, 2]]) / 1.3))
        for i in range(count + 1):
            foot = a + (b - a) * i / count
            kit.tube("copper", foot, foot + up * height, 0.016, 6)


# -- machines -----------------------------------------------------------------
def station(kit, helper, key, x, y, z, ry, hand=-1):
    """A block for one machine on a platform at height y, with its own lamp.
    hand: the side the lamp stands on, -1 for the left of the machine."""
    tower = helper.by_key[key]["id"] in helper.towers

    def shape(s):
        right = [(0.55 * s, 0.46 * s), (0.8 * s, 0), (0.55 * s, -0.46 * s)]
        if tower:  # cut short, the cabinet stands there
            right = [(0.37, 0.46 * s), (0.37, -0.46 * s)]
        return right + [(-0.55 * s, -0.46 * s), (-0.8 * s, 0), (-0.55 * s, 0.46 * s)]

    with kit.at(x, y, z, ry):
        prism(kit, "joint", shape(0.8), shape(0.8), 0, 0.05)
        prism(kit, "block", shape(0.86), shape(0.97), 0.05, 0.66)
        prism(kit, "copper", shape(0.95), shape(0.95), 0.66, 0.675)
        prism(kit, "oak", shape(1.0), shape(1.0), 0.675, 0.72)
        # The lamp: a bent copper tube that carries a small hexagonal shade.
        path = [(0.72 * hand, 0, -0.62), (0.72 * hand, 1.75, -0.62)]
        path += [(0.72 * hand * math.cos(t), 1.75 + 0.6 * math.sin(t), -0.62 + 1.17 * (1 - math.cos(t)))
                 for t in np.linspace(0.15, math.pi / 2, 9)]
        for a, b in zip(path[:-1], path[1:]):
            kit.tube("copper", a, b, 0.016, 8)
        kit.tube("copper", (0.72 * hand, 0, -0.62), (0.72 * hand, 0.02, -0.62), 0.11, 16)
        with kit.at(0, 2.27, 0.55):
            prism(kit, "bronze", corners(0.25), corners(0.08), 0, 0.09)
            kit.mesh("lamp", [(px, -0.003, pz) for px, pz in corners(0.22)], [tuple(range(6))], uv="flat")
            kit.area(0, -0.02, 0, (0, -1, -0.25), 0.3, 0.3, 55, (1, 0.85, 0.66))
    helper.machine(kit, key, x, y + 0.72, z, ry)


# -- the core memory ----------------------------------------------------------
# Lit rings write HIVE, three by five bits a letter.
LETTERS = ["101 111 101 111", "101 010 101 100", "111 010 101 110", "101 010 101 100", "101 111 010 111"]


def core_memory(kit, centre, anchor):
    """A leaning plane of ferrite rings on copper wires. As in the real thing the rings stand
    on edge at 45 degrees to the wires, turned alternately, with a row wire, a
    column wire and a thin diagonal sense wire through every one."""
    pitch, waist, half = 0.68, 6.25, 3.25
    turn, tilt, roll = math.radians(9), math.radians(4), math.radians(-7)
    across = np.array([math.cos(turn), 0, -math.sin(turn)])
    up = np.array([math.sin(turn) * math.sin(tilt), math.cos(tilt), math.cos(turn) * math.sin(tilt)])
    u_axis = across * math.cos(roll) + up * math.sin(roll)
    v_axis = up * math.cos(roll) - across * math.sin(roll)
    normal = np.cross(u_axis, v_axis)  # forward and down, towards the entrance

    def to(u, v, n=0.0):
        return np.asarray(centre) + u * u_axis + v * v_axis + n * normal

    def width(v):
        return waist - abs(v) / ROOT3

    def height(u):
        return min(half, (waist - abs(u)) * ROOT3)

    # Frame: a flat bronze beam all the way round, with a copper face inside.
    def loop(grow, n):
        w, h = waist + grow * 2 / ROOT3, half + grow
        return [to(u, v, n) for u, v in ((w, 0), (w - h / ROOT3, h), (h / ROOT3 - w, h), (-w, 0),
                                         (h / ROOT3 - w, -h), (w - h / ROOT3, -h))]

    rings = [loop(0, -0.2), loop(0.2, -0.2), loop(0.2, 0.2), loop(0, 0.2)]
    for k, material in enumerate(("bronze", "bronze", "copper", "copper")):
        kit.mesh(material, rings[k] + rings[(k + 1) % 4],
                 [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)])

    def wire(a, b, r):
        kit.tube("wire", a, b, r, 6)
        for end, other in ((a, b), (b, a)):  # terminals on the frame
            kit.tube("honey", end, end + (other - end) / np.linalg.norm(other - end) * 0.13, 0.05, 8)

    for j in range(-4, 5):
        wire(to(-width(j * pitch), j * pitch, 0.03), to(width(j * pitch), j * pitch, 0.03), 0.027)
    for i in range(-8, 9):
        wire(to(i * pitch, -height(i * pitch), -0.03), to(i * pitch, height(i * pitch), -0.03), 0.027)

    cores = [(i, j) for j in range(-4, 5) for i in range(-8, 9) if abs(i * pitch) < width(j * pitch) - 0.4]
    # The sense wires join the rings that are turned the same way.
    for i, j in cores:
        slope = 1 if (i + j) % 2 == 0 else -1
        if (i + 1, j + slope) in cores:
            kit.tube("wire", to(i * pitch, j * pitch, slope * 0.012),
                     to((i + 1) * pitch, (j + slope) * pitch, slope * 0.012), 0.009, 5)

    # Cross-section of a ring: radius and distance along its axis.
    profile = [(0.17, -0.06), (0.19, -0.085), (0.275, -0.085), (0.295, -0.06),
               (0.295, 0.06), (0.275, 0.085), (0.19, 0.085), (0.17, 0.06)]
    turns = np.linspace(0, math.tau, 36, endpoint=False)
    for i, j in cores:
        s = 1 if (i + j) % 2 == 0 else -1
        axis, side = (u_axis + s * v_axis) / math.sqrt(2), (u_axis - s * v_axis) / math.sqrt(2)
        middle = to(i * pitch, j * pitch)
        points = [middle + (side * math.cos(t) + normal * math.sin(t)) * r + axis * w
                  for t in turns for r, w in profile]
        n = len(profile)
        letter, bit = divmod(i + 7, 4)
        lit = abs(j) <= 2 and abs(i) <= 7 and bit < 3 and LETTERS[2 - j].split()[letter][bit] == "1"
        for k in range(n):
            faces = [(a * n + k, a * n + (k + 1) % n, (a + 1) % len(turns) * n + (k + 1) % n,
                      (a + 1) % len(turns) * n + k) for a in range(len(turns))]
            hot = k in (0, 6, 7)
            kit.mesh(("ember" if hot else "amber") if lit else "ferrite", points, faces)

    # Steel cables from the corners of the frame and from the middle of its top.
    for foot in loop(0.1, 0) + [to(0, half + 0.1), to(0, -half - 0.1, -0.1)]:
        head = anchor(foot)
        kit.tube("cable", foot, head, 0.022, 7)
        pull = (head - foot) / np.linalg.norm(head - foot)
        kit.tube("copper", foot, foot + pull * 0.5, 0.055, 10)
        kit.tube("copper", head - pull * 0.12, head, 0.13, 12)


# -- the aula -----------------------------------------------------------------
HALL, SIDE = 12.0, 24 / ROOT3  # middle to wall, length of a wall
ROOF, GALLERY, DEEP = 20.0, 5.9, 2.4
CELL = 1.72
SUN = (-0.42, -1, -0.45)
SHAFTS = ((-2, 1), (-1, -1), (3, 0))  # column and row of a ceiling cell
HIGHLIGHTS = ("c64", "macsys1", "alto", "win95", "sunos414", "indyr4400")


def vault(x, z):
    """Lower edge of the ceiling cell at x, z: highest over the middle, in steps."""
    return 17.6 - 0.42 * round(math.hypot(x, z) / (CELL * ROOT3))


def portals(degrees):
    """Centres along a wall and the eras they lead to, on either floor."""
    return {300: [(0.0, 0)], 0: [(-3.35, 1), (3.35, 2)], 60: [(0.0, 3)]}[degrees]


def era_wall(kit, helper, degrees, signs):
    with facing(kit, HALL, degrees):
        for storey, y in enumerate((0.0, GALLERY)):
            holes = [(x, y, 1.3, 2.25, 4.4) for x, _ in portals(degrees)]
            pierced(kit, "concrete", SIDE / 2, holes)
            for hole, (x, era) in zip(holes, portals(degrees)):
                era += storey * 4
                reveal(kit, "cell", hole, 1.3, floor="stone0")
                era_beyond(kit, helper, x, y, era)
                pos, turn = on_wall(HALL, degrees, x, y + 4.92, 0.03)
                signs.append({"text": ERAS[era], "pos": pos, "rotY": turn, "height": 0.56, "color": "#5a3424",
                              "depth": 0.06})
        kit.wall("concrete", -SIDE / 2, SIDE / 2, 4.4, GALLERY)
        for y0, y1 in ((10.3, 13.0), (13.0, ROOF)):
            kit.wall("concrete", -SIDE / 2, SIDE / 2, y0, y1)
        joints(kit, (4.4, 10.3, 13.0, 15.7), (10.3, ROOF))


def joints(kit, levels, span):
    """Shadow gaps between the casts of concrete, and the skirting."""
    for y in levels:
        kit.box("joint", 0, y - 0.015, 0.002, SIDE, 0.03, 0.006, skip="sew", big=False)
    for i in range(-2, 3):
        kit.box("joint", i * SIDE / 5, span[0], 0.002, 0.03, span[1] - span[0], 0.006, skip="stb", big=False)


def passage(kit, tint, hole, start, ribs, watts):
    """A ribbed tunnel behind a portal, lit from the shelter of each rib. Returns its far end."""
    points = outline(hole)
    x, y, _, waist, h = hole
    end = start - 1.4 * (ribs + 1)
    kit.floor("stone0", x - waist - 0.1, x + waist + 0.1, start, end, y + 0.006)
    inner = [(x + (px - x) * 0.9, max(y, y + h / 2 + (py - y - h / 2) * 0.9)) for px, py in points]
    for i in range(1, 6):
        (ax, ay), (bx, by) = points[i], points[(i + 1) % 6]
        (cx, cy), (dx, dy) = inner[(i + 1) % 6], inner[i]
        kit.quad(tint, (ax, ay, end), (bx, by, end), (bx, by, start), (ax, ay, start))
        for k in range(ribs):
            near = start - 1.2 - 1.4 * k
            far = near - 0.22
            kit.quad("cell", (dx, dy, near), (cx, cy, near), (bx, by, near), (ax, ay, near))
            kit.quad("cell", (cx, cy, far), (dx, dy, far), (ax, ay, far), (bx, by, far))
            kit.quad("cell", (dx, dy, far), (cx, cy, far), (cx, cy, near), (dx, dy, near))
    wide = hole[2] * 1.5
    for k in range(ribs):
        z = start - 1.47 - 1.4 * k
        kit.box("lamp", x, y + h - 0.16, z, wide, 0.05, 0.05, skip="t", big=False)
        kit.area(x, y + h - 0.2, z - 0.03, (0, -1, -0.5), wide, 0.08, watts, (1, 0.86, 0.68))
    return end


def era_beyond(kit, helper, x, y, era):
    """What one sees through a portal: the colour of the era and one of its machines."""
    tint = f"era{era}"
    kit.material(tint, TINTS[era], "room/plaster-albedo.jpg", 2.0)
    end = passage(kit, tint, (x, y, 1.3, 2.25, 4.4), -1.3, 3, 90)
    kit.wall(tint, x - 2.4, x + 2.4, y, y + 4.5, end)
    key = next(k for k in helper.keys(era)
               if helper.by_key[k]["id"] not in helper.towers and k not in HIGHLIGHTS)
    with kit.at(x, y, end + 1.0):
        prism(kit, "block", corners(0.62), corners(0.68), 0.006, 0.68)
        prism(kit, "oak", corners(0.75), corners(0.75), 0.68, 0.72)
        helper.machine(kit, key, 0, 0.72, 0)


def screen_wall(kit, hole, extra=()):
    """The upper part of a wall with a large honeycomb window."""
    x, y, _, waist, h = hole
    pierced(kit, "concrete", SIDE / 2, [hole])
    kit.wall("concrete", -SIDE / 2, SIDE / 2, y + h, ROOF)
    reveal(kit, "cell", hole, 0.5)
    cells = [(u, v) for u, v in grid(1.0, 6) if abs(u) < waist + 0.6 and abs(v) < h / 2 + 0.6]
    honeycomb(kit, 1.0, cells, lambda u, v, depth: (x + u, y + h / 2 + v, -depth), lambda u, v: 0.3, 1.2,
              lip=0.06, throat=0.1)
    kit.wall("glass", x - waist - 0.5, x + waist + 0.5, y - 0.5, y + h + 0.5, -1.15)
    joints(kit, (y, y + h, *extra), (y + h, ROOF))


def entrance_wall(kit, signs):
    door = (0.0, 0.0, 2.6, 3.9, 5.2)
    with facing(kit, HALL, 180):
        pierced(kit, "concrete", SIDE / 2, [door])
        reveal(kit, "cell", door, 1.4, floor="stone0")
        kit.wall("concrete", -SIDE / 2, SIDE / 2, 5.2, 7.4)
        screen_wall(kit, (0.0, 7.4, 2.6, 4.9, 7.4), (5.2,))
        # Glazing in the middle of the thickness, two double doors in it.
        kit.wall("glass", -3.9, 3.9, 0.02, 5.2, -0.8)
        for x in (-2.4, -1.2, 0.0, 1.2, 2.4):
            top = 5.2 if abs(x) < 2.6 else 2.6
            kit.box("bronze", x, 0.02, -0.8, 0.07, top - 0.02, 0.12, skip="tb", big=False)
        for y in (0.02, 2.55):
            kit.box("bronze", 0, y, -0.8, 5.1 if y < 1 else 7.7, 0.1, 0.12, big=False)
        signs.append({"text": "Kernel Hive", "pos": (0, 6.3, HALL - 0.03), "rotY": math.pi, "height": 0.8,
                      "color": "#5a3424", "depth": 0.06})
        for x in (-1.32, -1.08, 1.08, 1.32):
            kit.tube("copper", (x, 0.85, -0.7), (x, 1.45, -0.7), 0.018, 8)
        # A forecourt, so that the doors lead somewhere.
        kit.floor("paving", -40, 40, -1.4, -26, -0.02)
        kit.box("cell", 0, -0.02, -26, 80, 1.5, 0.5, skip="b")
        kit.box("leaf", 0, -0.02, -27.6, 80, 3.4, 2.4, skip="b")
        rng = np.random.default_rng(7)
        for x in (-19.5, -12.5, -6.5, 6.0, 13.0, 20.0):
            z, top = -19 + rng.uniform(-3, 2), rng.uniform(3.6, 4.6)
            with kit.at(x, 0, z):
                prism(kit, "cell", corners(1.1), corners(1.1), -0.02, 0.5)
                kit.tube("oak", (0, 0.4, 0), (0, top, 0), 0.13, 10, 0.07)
                for _ in range(9):
                    kit.ball("leaf", rng.uniform(-1, 1), top + rng.uniform(-0.4, 1.3), rng.uniform(-1, 1),
                             rng.uniform(0.6, 1.0), 9, 14)


def stair(kit, degrees, side):
    """From the entrance end of a near wall up to the gallery. side: +1 when the
    gallery is at the local right end."""
    steps, going, rest, wide = 35, 0.27, 1.1, 1.9
    rise = GALLERY / steps
    head = SIDE / 2 - DEEP / ROOT3 - 0.1
    with facing(kit, HALL, degrees):
        # The landing at the top, cut to meet the gallery in the corner.
        flat = [(head, 0.0), (SIDE / 2, 0.0), (SIDE / 2 - DEEP / ROOT3, DEEP), (head, DEEP)]
        flat = [(side * x, z) for x, z in flat]
        for y, material in ((GALLERY, "stone1"), (GALLERY - 0.36, "cell")):
            kit.quad(material, *[(x, y, z) for x, z in (flat if side < 0 else flat[::-1])])
        kit.quad("cell", *[(side * x, y, DEEP) for x, y in ((head, GALLERY - 0.36), (flat[2][0] * side, GALLERY - 0.36),
                                                            (flat[2][0] * side, GALLERY), (head, GALLERY))])
        kit.quad("cell", *[(side * head, h, z) for h, z in ((GALLERY - rise - 0.42, 0), (GALLERY - rise - 0.42, DEEP),
                                                            (GALLERY, DEEP), (GALLERY, 0))])
        x, y, nosing = head, GALLERY, []
        for i in range(steps - 1):
            y -= rise
            run = rest if i == steps // 2 else going
            a, b = sorted((side * x, side * (x - run)))
            kit.floor("stone1", a, b, wide, 0, y)
            low = max(0.0, y - 0.42)
            for h0, h1 in ((y, y + rise), (low, low + rise)) if i else ():  # riser, and its like on the underside
                kit.quad("cell", *[(side * x, h, z) for h, z in ((h0, 0), (h0, wide), (h1, wide), (h1, 0))])
            kit.box("cell", (a + b) / 2, low, wide / 2, b - a, y - low, wide, skip="tew")
            if i % 2 == 0 or run == rest:
                nosing.append((side * (x - run / 2), y, wide - 0.06))
            x -= run
        kit.quad("cell", *[(side * x, h, z) for h, z in ((0, 0), (0, wide), (y, wide), (y, 0))])
        rail(kit, [(side * head, GALLERY, wide - 0.06), nosing[0]])
        turn = next(i for i, p in enumerate(nosing) if p[1] < GALLERY / 2 + rise)
        rail(kit, [nosing[0], nosing[turn - 1], nosing[turn], nosing[-1]])


def gallery(kit):
    for degrees in (300, 0, 60):
        with facing(kit, HALL, degrees):
            a, b = SIDE / 2, SIDE / 2 - DEEP / ROOT3
            kit.quad("stone1", (-b, GALLERY, DEEP), (b, GALLERY, DEEP), (a, GALLERY, 0), (-a, GALLERY, 0))
            kit.quad("cell", (-a, GALLERY - 0.36, 0), (a, GALLERY - 0.36, 0), (b, GALLERY - 0.36, DEEP),
                     (-b, GALLERY - 0.36, DEEP))
            kit.wall("cell", -b, b, GALLERY - 0.36, GALLERY, DEEP)
            kit.box("copper", 0, GALLERY - 0.36, DEEP + 0.01, 2 * b, 0.05, 0.02, skip="sew", big=False)
            rail(kit, [(-b + 0.05, GALLERY, DEEP - 0.09), (b - 0.05, GALLERY, DEEP - 0.09)])
            # Tapered brackets carry it, clear of the portals.
            spots = (-6.2, 0.0, 6.2) if degrees == 0 else (-5.4, -3.2, 3.2, 5.4)
            for x in spots:
                points = [(x + s * 0.11, y, z) for s in (-1, 1) for y, z in
                          ((GALLERY - 0.36, 0), (GALLERY - 0.36, DEEP - 0.35), (GALLERY - 0.5, DEEP - 0.35),
                           (GALLERY - 1.7, 0))]
                kit.mesh("cell", points, [(0, 1, 2, 3), (7, 6, 5, 4), (2, 6, 7, 3), (1, 5, 6, 2)])
            # A line of light under the edge washes the wall and the years on it.
            kit.box("bronze", 0, GALLERY - 0.43, 1.75, 11.4, 0.07, 0.12, skip="t", big=False)
            kit.box("lamp", 0, GALLERY - 0.436, 1.75, 11.3, 0.006, 0.07, skip="t", big=False)
            kit.area(0, GALLERY - 0.45, 1.75, (0, -1, -0.8), 11.3, 0.07, 150, (1, 0.83, 0.62))


def floor_tiles(kit):
    hexagon(kit, "joint", SIDE + 0.1, -0.012)
    rng = np.random.default_rng(4)
    r = 0.96
    for x, z in grid(r, 14):
        out = max(abs(z), abs(x) * ROOT3 / 2 + abs(z) / 2)
        if out < HALL + 0.8:
            hexagon(kit, f"stone{rng.choice(3, p=(0.5, 0.32, 0.18))}", r - 0.012, 0.0, x, z)


def aula(kit, helper):
    shared(kit)
    for i, color in enumerate(("#c9b89f", "#bba88d", "#a9957a")):
        kit.material(f"stone{i}", color, "room/plaster-albedo.jpg", 2.0, gloss=0.1)
    kit.material("paving", "#b9ad9b", "room/tile-albedo.jpg", 2.4)
    kit.material("step", "#d8ccb8", "room/plaster-albedo.jpg", 1.6)
    kit.material("pool", "#14100e", gloss=0.45)
    kit.material("ferrite", "#2a2423", gloss=0.07)
    kit.material("amber", "#ff9200", emit=1.1)
    kit.material("ember", "#ffa21c", emit=2.6)
    kit.material("wire", "#d0743c", gloss=0.25)
    kit.material("cable", "#5b554f")
    kit.material("shaft", "#fff0d8", emit=0.6, alpha=0.04)
    signs = []

    floor_tiles(kit)
    for degrees in (300, 0, 60):
        era_wall(kit, helper, degrees, signs)
    gallery(kit)
    entrance_wall(kit, signs)
    for degrees, side in ((120, -1), (240, 1)):
        with facing(kit, HALL, degrees):
            kit.wall("concrete", -SIDE / 2, SIDE / 2, 0, 9.0)
            screen_wall(kit, (0.0, 9.0, 1.8, 3.4, 5.4), (4.4,))
        stair(kit, degrees, side)
    # Six columns in the corners carry the roof.
    for x, z in corners(SIDE):
        with kit.at(x, 0, z):
            band(kit, "cell", 0.5, 0, 0.5, ROOF)
            band(kit, "joint", 0.53, 0, 0.53, 0.12)

    cells = [(x, z) for x, z in grid(CELL, 16)
             if max(abs(z), abs(x) * ROOT3 / 2 + abs(z) / 2) < HALL + CELL * 0.95]
    honeycomb(kit, CELL, cells, lambda x, z, y: (x, ROOF - y, z), lambda x, z: ROOF - vault(x, z), 0.0,
              lip=0.09, throat=0.34)

    def anchor(foot):
        """The nearest joint between three ceiling cells, a little above its edge."""
        joints_ = [(x + px, z + pz, vault(x, z)) for x, z in cells for px, pz in corners(CELL)]
        x, z, _ = min(joints_, key=lambda p: math.hypot(p[0] - foot[0], p[1] - foot[2]))
        low = min(y for px, pz, y in joints_ if math.hypot(px - x, pz - z) < 0.01)
        return np.array([x, low, z])

    core_memory(kit, (0, 11.3, -2.4), anchor)

    # Dusty air: daylight seen as slanted shafts below a few of the cells.
    # One inside the other and shorter, so that they have softer edges and ends.
    slant = np.array(SUN) / -SUN[1]
    for i, j in SHAFTS:
        x, z = 1.5 * CELL * i, ROOT3 * CELL * (j + (i % 2) / 2)
        for k in range(2):
            top, foot = vault(x, z), 5.5 + 3.0 * k
            ring = [(x + px, z + pz) for px, pz in corners(CELL - 0.35 - 0.45 * k)]
            low = [(px + slant[0] * (top - foot), foot, pz + slant[2] * (top - foot)) for px, pz in ring]
            kit.mesh("shaft", low + [(px, top, pz) for px, pz in ring],
                     [(n, 6 + n, 6 + (n + 1) % 6, (n + 1) % 6) for n in range(6)])

    # The stepped plinth with a still, dark pool in the middle.
    for r, y in ((7.8, 0.0), (7.4, 0.15)):
        band(kit, "step", r, y, r, y + 0.15)
        band(kit, "copper", r + 0.004, y + 0.03, r + 0.004, y + 0.045)
    band(kit, "step", 7.8, 0.15, 7.4, 0.15)
    band(kit, "step", 7.4, 0.3, 3.3, 0.3)
    band(kit, "step", 3.3, 0.3, 3.3, 0.68)
    band(kit, "step", 3.3, 0.68, 2.85, 0.68)
    band(kit, "step", 2.85, 0.6, 2.85, 0.68)
    hexagon(kit, "pool", 2.85, 0.6)
    for x, z in corners(3.07):  # lamps in the rim light the core memory from below
        kit.tube("bronze", (x, 0.68, z), (x, 0.74, z), 0.13, 16)
        kit.tube("lamp", (x, 0.741, z), (x, 0.744, z), 0.1, 16)
        kit.area(x, 0.78, z, (-x * 0.1, 1, -0.2 - z * 0.05), 0.2, 0.2, 110, (1, 0.8, 0.56))

    signs.append({"text": "Kernel Hive", "pos": (0, 0.49, 3.3 * ROOT3 / 2 + 0.012), "height": 0.2, "color": "#8a4c2b"})

    edge = 7.4 * ROOT3 / 2 - 0.85
    for key, degrees, x in (("c64", 180, 1.35), ("macsys1", 180, -1.35), ("alto", 240, 0), ("win95", 120, 0),
                            ("sunos414", 300, 0), ("indyr4400", 60, 0)):
        a = math.radians(degrees)
        station(kit, helper, key, math.sin(a) * edge - math.cos(a) * x, 0.3, -math.cos(a) * edge - math.sin(a) * x,
                math.pi - a, 1 if x > 0 else -1)
    return {
        "views": {"entrance": ((0, 1.6, 11.3), (0, 5.8, -2), 66),
                  "diagonal": ((9.2, 7.5, 4.6), (-3.5, 7.0, -4.5), 70),
                  "highlight": ((-3.6, 1.6, 8.6), (-0.6, 1.9, 2.5), 52)},
        "signs": signs, "sky": (0.36, 0.5, 0.72), "sun": (SUN, 11.0, (1, 0.9, 0.74)),
        "exposure": 0.25, "screens": 1.3,
    }


# -- the room -----------------------------------------------------------------
ROOM, ROOM_SIDE, ROOM_HIGH = 6.2, 12.4 / ROOT3, 3.35


def relief(kit, material, r, cells, seed):
    """Hexagonal blocks of unequal thickness on a wall; cells are their centres."""
    rng = np.random.default_rng(seed)
    for x, y in cells:
        out = rng.choice((0.03, 0.06, 0.1))
        rings = [[(x + px, y + py, z) for px, py in corners(q)]
                 for q, z in ((r - 0.008, 0.0), (r - 0.008, out - 0.012), (r - 0.02, out))]
        points = sum(rings, [])
        faces = [(k * 6 + i, k * 6 + (i + 1) % 6, k * 6 + 6 + (i + 1) % 6, k * 6 + 6 + i)
                 for k in range(2) for i in range(6)]
        kit.mesh(material, points, [*faces, tuple(range(12, 18))])


def island(kit, helper, keys, x, z):
    """Six machines back to back round a hexagonal table, under a hexagonal lamp."""
    # Turned by 30 degrees, so that neighbouring islands show each other flat sides.
    with kit.at(x, 0, z, math.pi / 6):
        prism(kit, "joint", corners(1.0), corners(1.0), 0, 0.08)
        prism(kit, "block", corners(1.05), corners(1.3), 0.08, 0.66)
        prism(kit, "copper", corners(1.78), corners(1.78), 0.66, 0.675)
        prism(kit, "oak", corners(1.85), corners(1.85), 0.675, 0.72)
        prism(kit, "honey", corners(0.5), corners(0.5), 0.72, 0.98)
        # The lamp: a ring on three copper rods, bright on its underside.
        band(kit, "bronze", 1.55, 2.2, 1.55, 2.34)
        band(kit, "honey", 1.25, 2.2, 1.25, 2.34)
        band(kit, "bronze", 1.55, 2.34, 1.25, 2.34)
        band(kit, "bronze", 1.55, 2.2, 1.49, 2.2)
        band(kit, "bronze", 1.31, 2.2, 1.25, 2.2)
        band(kit, "lamp", 1.49, 2.206, 1.31, 2.206)
        for px, pz in corners(1.4)[::2]:
            kit.tube("copper", (px, 2.3, pz), (px, ROOM_HIGH + 0.1, pz), 0.012, 7)
        kit.area(0, 2.4, 0, (0, 1, 0), 1.8, 1.8, 40, (1, 0.9, 0.76))  # and some light up into the cells
        for i, key in enumerate(keys):
            with kit.at(0, 0, 0, i * math.pi / 3):
                helper.machine(kit, key, 0, 0.72, 1.11)
                kit.area(0, 2.18, 1.22, (0, -1, 0.1), 1.2, 0.1, 9, (1, 0.86, 0.68))
                if i % 2 == 0:
                    with kit.at(-0.1, 0, 1.95, 0.2 - 0.15 * i):
                        kit.chair("honey", "steel", 0)


def tower_desk(kit, helper, key, x):
    """Against a wall: a table that ends where the cabinet stands on the floor."""
    with kit.at(x, 0, 0.55):
        kit.box("oak", -0.21, 0.68, 0, 1.18, 0.04, 0.9)
        kit.box("copper", -0.21, 0.665, 0, 1.12, 0.015, 0.84, skip="tb", big=False)
        for side in (-0.74, 0.33):
            kit.box("block", side, 0, 0, 0.06, 0.68, 0.8, skip="b")
        kit.box("bronze", 0, 2.32, 0.1, 1.1, 0.06, 0.14, big=False)
        kit.box("lamp", 0, 2.314, 0.1, 1.04, 0.006, 0.09, skip="t", big=False)
        for s in (-0.45, 0.45):
            kit.tube("copper", (s, 2.35, 0.1), (s, 2.35, -0.55), 0.014, 8)
        kit.area(0, 2.3, 0.1, (0, -1, 0), 1.0, 0.09, 14, (1, 0.86, 0.68))
        helper.machine(kit, key, 0, 0.72, 0)


def room(kit, helper):
    shared(kit)
    kit.material("stone0", "#bfae95", "room/plaster-albedo.jpg", 2.0, gloss=0.05)
    for i, color in enumerate(("#8d7c69", "#837260", "#786856")):
        kit.material(f"carpet{i}", color, "room/carpet-albedo.jpg", 1.4)
    kit.material("steel", "#8f8a83")
    kit.material("plaque", "#33261d")
    keys = helper.keys(2)
    towers = [k for k in keys if helper.by_key[k]["id"] in helper.towers]
    tables = [k for k in keys if k not in towers]
    signs = []

    hexagon(kit, "joint", ROOM_SIDE + 0.1, -0.008)
    rng = np.random.default_rng(2)
    for x, z in grid(0.6, 8):
        if max(abs(z), abs(x) * ROOT3 / 2 + abs(z) / 2) < ROOM + 0.5:
            hexagon(kit, f"carpet{rng.integers(3)}", 0.594, 0.0, x, z)

    # The ceiling: shallow cells, some with a lamp in them.
    r, top = 0.74, ROOM_HIGH + 0.55
    cells = [(x, z) for x, z in grid(r, 8) if max(abs(z), abs(x) * ROOT3 / 2 + abs(z) / 2) < ROOM + 0.7]
    honeycomb(kit, r, cells, lambda x, z, y: (x, top - y, z), lambda x, z: top - ROOM_HIGH, 0.0,
              lip=0.035, throat=0.1)
    kit.ceiling("cell", -8, 8, 7, -7, top)
    for x, z in cells:
        # One cell in seven, in slanting axes, so that no two lamps are neighbours.
        column = round(x / (1.5 * r))
        row = round(z / (ROOT3 * r) - column / 2)
        if (column + 3 * row) % 7 == 0 and max(abs(z), abs(x) * ROOT3 / 2 + abs(z) / 2) < ROOM - 0.7:
            panel = [(x + px, top - 0.03, z + pz) for px, pz in corners(r - 0.2)]
            kit.mesh("lamp", panel, [tuple(range(6))], uv="flat")
            kit.area(x, top - 0.05, z, (0, -1, 0), 0.8, 0.8, 26, (1, 0.9, 0.76))

    for degrees in range(0, 360, 60):
        with facing(kit, ROOM, degrees):
            half = ROOM_SIDE / 2
            if degrees == 180:
                door = (0.0, 0.0, 1.05, 1.65, 2.8)
                pierced(kit, "concrete", half, [door])
                kit.wall("concrete", -half, half, 2.8, top)
                reveal(kit, "cell", door, 0.6, floor="stone0")
                end = passage(kit, "honey", door, -0.6, 3, 40)
                kit.wall("concrete", -3, 3, 0, 4, end - 2.5)
                kit.ceiling("concrete", -3, 3, end, end - 2.5, 4)
                for x in (-3, 3):
                    kit.quad("concrete", (x, 0, end), (x, 0, end - 2.5), (x, 4, end - 2.5), (x, 4, end))
                    kit.wall("concrete", *sorted((x, x * 0.35)), 0, 4, end - 0.01)
                kit.wall("concrete", -3, 3, 2.79, 4, end - 0.012)
                kit.floor("stone0", -3, 3, end, end - 2.5)
                kit.area(0, 3.6, end - 0.8, (0, -0.6, -1), 3, 0.5, 45)
            elif degrees in (120, 240):
                pane = (0.0, 0.95, 0.75, 1.35, 1.9)
                kit.wall("concrete", -half, half, 0, 0.95)
                pierced(kit, "concrete", half, [pane])
                kit.wall("concrete", -half, half, 2.85, top)
                reveal(kit, "cell", pane, 0.25)
                panes = [(u, v) for u, v in grid(0.42, 2.2) if abs(u) < 1.6 and abs(v) < 1.3]
                honeycomb(kit, 0.42, panes, lambda u, v, d: (u, 1.9 + v, -d), lambda u, v: 0.12, 0.55,
                          lip=0.025, throat=0.05)
                kit.wall("glass", -1.8, 1.8, 0.7, 3.1, -0.5)
            else:
                kit.wall("concrete" if degrees else "honey", -half, half, 0, top)
            if degrees == 0:
                blocks = [(x, y + 1.7) for x, y in grid(0.42, 4) if abs(x) < 3.2 and -1.3 < y < 1.4]
                relief(kit, "honey", 0.42, blocks, 5)
                sign = [(-1.5, 1.68), (1.5, 1.68), (1.67, 1.98), (1.5, 2.28), (-1.5, 2.28), (-1.67, 1.98)]
                kit.mesh("plaque", [(x, y, z) for z in (0.0, 0.14) for x, y in sign],
                         [tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)])
                signs.append({"text": ERAS[2], "pos": (0, 1.98, -ROOM + 0.155), "height": 0.36, "color": "#f3c56c",
                              "emit": 0.8})
            if degrees in (60, 300):
                blocks = [(x, y + 1.75) for x, y in grid(0.36, 4) if abs(x) < 2.8 and abs(y) < 0.7]
                relief(kit, "concrete", 0.36, blocks, degrees)
            if degrees != 180:
                kit.box("bronze", 0, 0, 0.012, ROOM_SIDE - 0.02, 0.1, 0.024, skip="sbew", big=False)
    with facing(kit, ROOM, 60):
        tower_desk(kit, helper, towers[0], -1.35)
        tower_desk(kit, helper, towers[1], 1.35)
    with facing(kit, ROOM, 300):
        tower_desk(kit, helper, towers[2], 0)
    for n, degrees in enumerate((240, 0, 120)):
        a = math.radians(degrees)
        island(kit, helper, tables[n * 6:n * 6 + 6], math.sin(a) * 2.55, -math.cos(a) * 2.55)
    return {
        "views": {"entrance": ((0, 1.6, 5.9), (0, 1.35, -2), 62),
                  "corner": ((-5.3, 1.6, -2.2), (1.5, 1.2, 1.2), 62)},
        "signs": signs, "sky": (1.2, 1.5, 1.9), "exposure": 0.35, "screens": 1.2,
    }
