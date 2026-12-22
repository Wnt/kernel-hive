"""aukio, the square: an inner city at night. Eight glowing houses stand around a
dark polished square, one per era, and their fronts are coarse pixel screens.
A white bridge crosses the square; the machines stand under street lamps.

The room is the inside of one of the houses: the same cells, one colour, calm.
"""

import math

import numpy as np

ERAS = ["1960s–70s", "1980–1983", "1984–1989", "1990–1994", "1995–1999", "2000s", "2010s", "2020s"]
# Dusk running round the square: old eras in ember, new ones in ice. The lit
# pixels are the same ivory everywhere, which keeps the eight colours one family.
HUES = ["#dc8f45", "#d46c45", "#c44e54", "#9c4a78", "#6d58a0", "#486aae", "#3f86a8", "#78b2b6"]
IVORY = "#ffe9cc"
CELL = 0.3  # one pixel of a façade
DEEP = 0.32  # depth of the frame; the dimmer a pixel, the deeper its glass sits in it
SINK = {"pixel": 0.06, "o": 0.13, "mid": 0.21, "low": 0.27, "off": 0.31}
DOOR_ROWS = 8
DECK = 3.6  # walking level of the bridge
HALF, FRONT, BACK, HIGH = 20.0, 14.0, -18.0, 15.0  # the hall

# '#' ivory, 'o' the bright tone of the house, '.' dark, ' ' left to the background.
ART = {
    "glider": ["    ###    ", "    ###    ", "    ###    ", "           ", "        ###", "        ###",
               "        ###", "           ", "### ### ###", "### ### ###", "### ### ###"],
    "cassette": [" ############# ", "###############", "##ooooooooooo##", "##o.......ooo##", "##ooooooooooo##",
                 "###############", "##...........##", "##.###...###.##", "##.#.#...#.#.##", "##.###...###.##",
                 "##...........##", "###############", "###ooooooooo###", "##ooooooooooo##"],
    "arrow": ["#          ", "##         ", "###        ", "####       ", "#####      ", "######     ",
              "#######    ", "########   ", "#########  ", "########## ", "###########", "#######    ",
              "### ####   ", "##   ###   ", "#    ####  ", "      ###  ", "      ###  "],
    "floppy": ["############ ", "###ooooo.o###", "###ooooo.o###", "###ooooo.o###", "###ooooooo###", "#############",
               "#############", "##.........##", "##.ooooooo.##", "##.........##", "##.ooooo...##", "##.........##",
               "#############"],
    "window": ["###############", "#.###########.#", "###############", "#.............#", "#.ooooooo.....#",
               "#.............#", "#.ooooooooooo.#", "#.............#", "#.ooooo.......#", "#.............#",
               "#.............#", "###############"],
    "hourglass": ["#############", " #.........# ", " #.........# ", " #ooooooooo# ", "  #ooooooo#  ", "   #ooooo#   ",
                  "    #ooo#    ", "     #o#     ", "     #o#     ", "    #.o.#    ", "   #..o..#   ",
                  "  #...o...#  ", " #...ooo...# ", " #..ooooo..# ", " #ooooooooo# ", "#############"],
    "cube": ["    ooooooooooo", "   ooooooooooo.", "  ooooooooooo.o", " ooooooooooo.oo", "###########.ooo",
             "###########.ooo", "###..###..#.ooo", "###..###..#.ooo", "###########.ooo", "###########.ooo",
             "##.#####.##.oo ", "###.....###.o  ", "###########.   ", "###########    "],
    "bubble": [" ############ ", "##############", "##############", "##..##..##..##", "##..##..##..##",
               "##############", "##############", " ############ ", "   ###        ", "   ##         ",
               "   #          "],
    "moon": ["    #####    ", "  #########  ", " ####oo##### ", " ###oooo#### ", "####oooo#####", "#####oo######",
             "#########oo##", "#########oo##", "###o#########", " ########### ", " #####oo#### ", "  #########  ",
             "    #####    "],
}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def tone(hexa, share):
    """A darker (share < 1) version of a colour."""
    return "#" + "".join(f"{round(int(hexa[i:i + 2], 16) * share):02x}" for i in (1, 3, 5))


def shared(kit):
    kit.material("night", "#34456b")
    kit.material("rib", "#27334f")
    kit.material("soffit", "#3f5a96", emit=0.1)  # a faintly luminous night sky
    kit.material("beam", "#46536f")
    kit.material("frame", "#a3a5ae")
    kit.material("black", "#14161c")
    kit.material("white", "#e4e2de")
    kit.material("plinth", "#3b4152")
    kit.material("oak", "#8f8076", "room/desk-albedo.jpg", 1.4)
    kit.material("glass", "#cfe0ea", gloss=0.05, alpha=0.05)
    kit.material("lamp", IVORY, emit=9.0)
    kit.material("line", IVORY, emit=2.4)
    kit.material("star", "#dfe8ff", emit=14.0)
    kit.material("pixel", IVORY, emit=1.5)
    kit.material("joint", "#0d0f14")
    for i, shade in enumerate(("#262b36", "#2a303c", "#232832")):
        kit.material(f"slab{i}", shade, gloss=0.24)


def house_colours(kit, name, hue):
    kit.material(f"{name}-o", hue, emit=0.95)
    kit.material(f"{name}-mid", tone(hue, 0.8), emit=0.75)
    kit.material(f"{name}-low", tone(hue, 0.64), emit=0.46)
    kit.material(f"{name}-off", tone(hue, 0.4), emit=0.1)
    kit.material(f"{name}-side", tone(hue, 0.7), emit=0.5)
    kit.material(f"{name}-wall", hue)


def patches(kit, material, corners):
    """Many loose rectangles, each four points counter-clockwise from the front."""
    if corners:
        points = np.array(corners, float).reshape(-1, 3)
        kit.mesh(material, points, [tuple(range(i, i + 4)) for i in range(0, len(points), 4)])


def pixels(kit, name, cols, rows, art, art_row, holes=(), cell=CELL, fade=(0.75, 0.1)):
    """A lit pixel wall facing +z, centred on x = 0, standing on y = 0. The front
    edge of its frame is at z = 0. art_row: the lowest row of the bitmap; holes:
    (first column, end column, first row, end row) left open."""
    picture = ART[art]
    deep = DEEP * cell / CELL
    post = 0.04 * cell / CELL
    wide, high = max(map(len, picture)), len(picture)
    left = (cols - wide) // 2
    lit = {}
    for r, line in enumerate(picture):
        for c, mark in enumerate(line):
            if mark != " ":
                lit[left + c, art_row + high - 1 - r] = {"#": "pixel", "o": f"{name}-o", ".": f"{name}-off"}[mark]
    halo = {(c + i, r + j) for c, r in lit for i in (-1, 0, 1) for j in (-1, 0, 1)}
    is_open = np.zeros((cols + 2, rows + 2), bool)
    for c0, c1, r0, r1 in holes:
        is_open[c0 + 1:c1 + 1, r0 + 1:r1 + 1] = True
    panes = {}
    for c in range(cols):
        for r in range(rows):
            if is_open[c + 1, r + 1]:
                continue
            share = fade[0] + (fade[1] - fade[0]) * r / rows
            background = "mid" if BAYER[c % 4, r % 4] < share else "low"
            kind = lit.get((c, r)) or f"{name}-{'off' if (c, r) in halo else background}"
            x, y, z = (c - cols / 2) * cell, r * cell, -SINK[kind.split("-")[-1]] * deep / DEEP
            panes.setdefault(kind, []).append([(x, y, z), (x + cell, y, z), (x + cell, y + cell, z), (x, y + cell, z)])
    for kind, corners in panes.items():
        patches(kit, kind, corners)
    # The frame: uprights in front, rails 1 cm behind them, both broken at the holes.
    for c in range(cols + 1):
        solid = ~(is_open[c] & is_open[c + 1])[1:-1]
        for r0, r1 in runs(solid):
            kit.box("frame", (c - cols / 2) * cell, r0 * cell, -deep / 2, post, (r1 - r0) * cell, deep, "s", big=False)
    for r in range(rows + 1):
        solid = ~(is_open[:, r] & is_open[:, r + 1])[1:-1]
        for c0, c1 in runs(solid):
            middle, length = ((c0 + c1) / 2 - cols / 2) * cell, (c1 - c0) * cell
            kit.box("frame", middle, r * cell - post / 2, -deep / 2 - 0.005, length, post, deep - 0.01, "sew",
                    big=False)


def runs(solid):
    """Start and end of every unbroken run of True."""
    edges = np.flatnonzero(np.diff(np.concatenate([[0], solid.astype(int), [0]])))
    return list(zip(edges[::2], edges[1::2]))


def doorway(kit, half, y0, y1):
    """A white portal standing 15 cm proud of the façade, 60 cm deep."""
    for s in (-1, 1):
        kit.box("white", s * (half - 0.04), y0, -0.15, 0.08, y1 - y0, 0.6, "b")
    kit.box("white", 0, y1 - 0.08, -0.15, half * 2 - 0.16, 0.08, 0.6, "ew")


def house(kit, helper, era, x, z, turn, cols, rows, art, art_row, depth=6.0, band=9, upper=False):
    """One era's house; returns its sign. band: the lowest of the three rows behind the
    era's years. upper: a second door for the bridge."""
    name = f"era{era}"
    house_colours(kit, name, HUES[era])
    door = 6 + cols % 2
    half, w, h = door * CELL / 2, cols * CELL, rows * CELL
    first = (cols - door) // 2
    with kit.at(x, 0, z, turn):
        holes = [(first, first + door, 0, DOOR_ROWS), (0, cols, band, band + 3)]
        floors = [0.0]
        if upper:
            level = round(DECK / CELL)
            holes.append((first, first + door, level, level + DOOR_ROWS))
            floors.append(DECK)
        pixels(kit, name, cols, rows, art, art_row, holes)
        kit.box("black", 0, band * CELL + 0.025, -DEEP / 2 + 0.03, w + 0.04, 3 * CELL - 0.05, DEEP + 0.06)
        for level in floors:
            doorway(kit, half, level, level + DOOR_ROWS * CELL)
            vestibule(kit, helper, era, name, half, level, w / 2 - 0.2, bool(level))
        # Side walls of glowing channel glass between dark uprights, a dark roof edge.
        for s in (-1, 1):
            with kit.at(s * w / 2, 0, -depth / 2 - DEEP, s * math.pi / 2):
                kit.wall(f"{name}-side", -depth / 2, depth / 2, 0, h, -0.06)
                for i in range(int(depth / 0.6) + 1):
                    kit.box("frame", -depth / 2 + i * 0.6, 0, -0.02, 0.05, h, 0.08, "sb", big=False)
                for level in range(1, int(h / 3) + 1):
                    kit.box("frame", 0, level * 3.0, -0.025, depth, 0.08, 0.07, "sew", big=False)
        kit.box("black", 0, h, -depth / 2, w + 0.16, 0.14, depth + 0.16)
        # Hidden behind the roof edge: light on the wall of the hall.
        kit.area(0, h + 0.4, -depth * 0.6, (0, 0.55, -1), w * 0.8, 0.4, 130, (0.36, 0.5, 1.0))
        spot = kit.place([(0, (band + 1.5) * CELL, 0.075)])[0]
        return {"text": ERAS[era], "pos": spot.tolist(), "rotY": turn, "height": 0.5, "color": IVORY,
                "emit": 2.2, "depth": 0.03}


def vestibule(kit, helper, era, name, half, y, wide, empty):
    """What is seen through a door: a lit hall with one machine of the era."""
    z0, z1, top = -0.45, -4.2, y + 2.62
    kit.floor("oak", -wide, wide, z0, z1, y + 0.004)
    kit.ceiling("white", -wide, wide, z0, z1, top)
    kit.ceiling("line", -wide + 0.3, wide - 0.3, z0 - 0.5, z1 + 0.4, top - 0.01)
    kit.wall(f"{name}-wall", -wide, wide, y, top, z1)
    for s in (-1, 1):
        with kit.at(s * wide, 0, (z0 + z1) / 2, -s * math.pi / 2):
            kit.wall("white", (z1 - z0) / 2, (z0 - z1) / 2, y, top)
    # The back of the façade, on either side of the door and above it.
    with kit.at(0, 0, z0, math.pi):
        for a, b in ((-wide, -half), (half, wide)):
            kit.wall("white", a, b, y, top)
        kit.wall("white", -half, half, y + DOOR_ROWS * CELL, top)
    if empty:
        return
    shown = next(k for k in helper.keys(era) if k not in HIGHLIGHTS and helper.by_key[k]["id"] not in helper.towers)
    kit.box("white", 0.1, y, -2.6, 1.2, 0.72, 0.9, "b")
    helper.machine(kit, shown, 0, y + 0.72, -2.6)


# Machine: x, z, side of the lamp post (chosen so that no post crosses a year sign).
HIGHLIGHTS = {"c64": (-1.75, 8.7, -1), "macsys1": (1.8, 8.6, 1), "alto": (-5.0, 5.6, 1), "win95": (5.0, 5.4, 1),
              "sunos414": (-3.0, 1.6, 1), "indyr4400": (2.9, 1.2, -1)}


def highlight(kit, helper, key, x, z, eye, s):
    """A low lit disc with a plinth, under its own street lamp, turned to the entrance.
    s: the side of the lamp post, -1 or 1."""
    tower = helper.by_key[key]["id"] in helper.towers
    with kit.at(x, 0, z, math.atan2(eye[0] - x, eye[2] - z) * 0.8):
        ring = np.linspace(0, math.tau, 49)
        circle = [np.column_stack([np.cos(ring) * r, np.zeros(49), np.sin(ring) * r]) for r in (0.0, 1.15, 1.25)]
        up = np.array([0, 1, 0])
        kit.strip("line", circle[1] + up * 0.02, circle[1] + up * 0.07, (9, 0.05, 0))
        kit.strip("white", circle[2] + up * 0.07, circle[2] + up * 0.15, (9, 0.1, 0))
        kit.strip("plinth", circle[0] + up * 0.15, circle[2] + up * 0.15, "up")
        kit.strip("white", circle[1] + up * 0.07, circle[2] + up * 0.07, "down")
        top = 0.15 + 0.72
        if tower:  # a table: the cabinet stands under its right end
            kit.box("white", 0.13, top - 0.035, 0, 1.34, 0.035, 0.84)
        else:
            kit.box("white", 0.16, top - 0.035, 0, 1.1, 0.035, 0.84)
        middle, wide, deep = (0.0, 0.84, 0.62) if tower else (0.16, 0.94, 0.68)
        kit.box("line", middle, top - 0.05, 0, wide - 0.02, 0.015, deep - 0.02, "tb", big=False)
        kit.box("black", middle, 0.15, 0, wide - 0.06, 0.05, deep - 0.06, "tb", big=False)
        kit.box("plinth", middle, 0.2, 0, wide, 0.62, deep)
        helper.machine(kit, key, 0, top, 0)
        # The lamp: a post behind the plinth, a bent arm, a flat head.
        lamp = 2.1 if z > 7 else 2.7  # low enough to leave the façades free
        path = [(s * 0.9, 0.15, -0.6), (s * 0.9, lamp - 0.3, -0.6), (s * 0.84, lamp - 0.12, -0.5),
                (s * 0.7, lamp - 0.04, -0.32), (s * 0.1, lamp, 0.5)]
        for a, b in zip(path, path[1:]):
            kit.tube("black", a, b, 0.017, 10)
        kit.tube("black", (s * 0.1, lamp - 0.03, 0.5), (s * 0.1, lamp + 0.02, 0.5), 0.15, 24)
        kit.tube("lamp", (s * 0.1, lamp - 0.038, 0.5), (s * 0.1, lamp - 0.031, 0.5), 0.12, 24)
        kit.area(s * 0.1, lamp - 0.06, 0.5, (0, -1, -0.2), 0.22, 0.22, 20 * (lamp - 1) ** 2, (1, 0.86, 0.68))


def bench(kit, x, z, turn, w=2.6):
    with kit.at(x, 0, z, turn):
        kit.box("black", 0, 0, 0, w - 0.3, 0.36, 0.3, "tb")
        kit.box("line", 0, 0.33, 0, w - 0.28, 0.02, 0.32, "tb", big=False)
        kit.box("oak", 0, 0.36, 0, w, 0.07, 0.5)


def ribbon(kit, path, width, thick=0.3, closed=False):
    """A white deck along points (x, y, z), with a line of light along its lower edge and a
    balustrade: glass, or white and closed on the ramp."""
    path = np.array(path, float)
    along = np.gradient(path[:, [0, 2]], axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    side = np.column_stack([-along[:, 1], np.zeros(len(path)), along[:, 0]]) * width / 2
    up, out = np.array([0, 1.0, 0]), 2 / width
    left, right = path - side, path + side
    middle = len(path) // 2
    kit.strip("white", left, right, "up")
    kit.strip("white", left - up * thick, right - up * thick, "down")
    for edge, sign in ((left, -1), (right, 1)):
        away = side * sign * out
        outside, inside = edge[middle] + away[middle], edge[middle] - away[middle]
        if closed:
            kit.strip("white", edge - up * thick, edge + up * 0.95, outside)
            kit.strip("white", edge - away * 0.06, edge - away * 0.06 + up * 0.95, inside)
            kit.strip("white", edge - away * 0.06 + up * 0.95, edge + up * 0.95, "up")
        else:
            kit.strip("line", edge - up * thick, edge - up * (thick - 0.05), outside)
            kit.strip("white", edge - up * (thick - 0.05), edge, outside)
            kit.strip("glass", edge - away * 0.03 + up * 0.005, edge - away * 0.03 + up * 1.02, outside)
        rail = edge - away * 0.03 + up * (1.05 if not closed else 1.0)
        for a, b in zip(rail, rail[1:]):
            kit.tube("frame", a, b, 0.022, 8)


def bridge(kit, end, turn):
    """From the ramp on the right in one bow to the upper door of a house."""
    normal = np.array([math.sin(turn), math.cos(turn)])
    knots = [np.array([15.2, 0.95]), np.array([5.0, 2.2]), end + normal * 8.5, end + normal * 0.14]
    t = np.linspace(0, 1, 49)[:, None]
    plan = ((1 - t) ** 3 * knots[0] + 3 * (1 - t) ** 2 * t * knots[1] + 3 * (1 - t) * t ** 2 * knots[2]
            + t ** 3 * knots[3])
    ribbon(kit, np.column_stack([plan[:, 0], np.full(49, DECK), plan[:, 1]]), 1.7)
    for i in (9, 23):
        kit.tube("white", (plan[i, 0], 0, plan[i, 1]), (plan[i, 0], DECK - 0.3, plan[i, 1]), 0.12, 24)
    # Three runs of ramp with landings between them.
    lanes, near, far = (15.9, 17.4, 18.9), 12.4, 1.6
    for i, lane in enumerate(lanes):
        ends = [(lane, DECK * (1 - i / 3), far if i % 2 == 0 else near),
                (lane, DECK * (1 - (i + 1) / 3) + 0.004, near if i % 2 == 0 else far)]
        ribbon(kit, np.linspace(*ends, 12), 1.36, 0.22, closed=True)
    for x, w, z, y in ((15.9, 1.4, 0.95, DECK), (16.65, 2.9, near + 0.65, DECK * 2 / 3),
                       (18.15, 2.9, 0.95, DECK / 3)):
        kit.box("white", x, y - 0.22, z, w, 0.22, 1.3)
        kit.tube("white", (x, 0, z), (x, y - 0.22, z), 0.12, 24)
        away = 1 if z > 5 else -1
        kit.box("white", x, y, z + away * 0.62, w, 0.95, 0.06, "b")
        kit.tube("frame", (x - w / 2, y + 1.0, z + away * 0.62), (x + w / 2, y + 1.0, z + away * 0.62), 0.022, 8)


def shell(kit):
    """Floor of large slabs, ribbed night-blue walls lit from below, dark ceiling with stars."""
    rng = np.random.default_rng(3)
    kit.floor("joint", -HALF, HALF, FRONT, BACK, -0.012)
    size = 2.0
    for i in range(int(2 * HALF / size)):
        for j in range(16):
            x, z = -HALF + i * size, FRONT - j * size
            kit.floor(f"slab{rng.integers(3)}", x + 0.006, x + size - 0.006, z - 0.006, max(BACK, z - size + 0.006))
    long = FRONT - BACK
    walls = [(0, BACK, 0, HALF), (-HALF, (FRONT + BACK) / 2, math.pi / 2, long / 2),
             (HALF, (FRONT + BACK) / 2, -math.pi / 2, long / 2)]
    for x, z, turn, half in walls:
        with kit.at(x, 0, z, turn):
            kit.wall("night", -half, half, 0, HIGH)
            ribs(kit, -half, half, 0, HIGH)
            kit.box("black", 0, 0, 0.35, 2 * half, 0.25, 0.06, "b")
            for i in range(4):
                kit.area((i - 1.5) * half / 2, 0.15, 0.2, (0, 1, -0.15), half / 2.2, 0.15, 260, (0.3, 0.46, 1.0))
    kit.ceiling("soffit", -HALF, HALF, FRONT, BACK, HIGH)
    for i in range(8):
        kit.box("beam", 0, HIGH - 0.7, FRONT - 1.9 - i * 3.9, 2 * HALF, 0.7, 0.28, "tew")
    for i in range(7):
        kit.box("beam", (i - 3) * 5.7, HIGH - 0.4, (FRONT + BACK) / 2, 0.2, 0.4, long, "tns")
    for i in range(14):
        for j in range(11):
            x, z = (i - 6.5) * 2.85, FRONT - 1.45 - j * 2.8
            kit.tube("black", (x, HIGH, z), (x, HIGH - 1.1, z), 0.008, 4)
            kit.ball("star", x, HIGH - 1.13, z, 0.04, 5, 8)
            kit.area(x, HIGH - 1.18, z, (0, -1, 0), 0.08, 0.08, 6, (0.62, 0.74, 1.0))
    # Spotlights on the second beam, on the bridge and the fronts of the plinths.
    for x in (-9, -3, 3, 9):
        aim = np.array([x * 0.7, 3.0, -1.0]) - (x, HIGH - 1.1, 10.1)
        aim /= np.linalg.norm(aim)
        spot = np.array([x, HIGH - 1.1, 10.1])
        kit.tube("black", (x, HIGH - 0.7, 10.1), spot - aim * 0.1, 0.02, 6)
        kit.tube("black", spot - aim * 0.35, spot, 0.13, 16)
        kit.tube("lamp", spot + aim * 0.002, spot + aim * 0.008, 0.11, 16)
        kit.area(*(spot + aim * 0.03), aim, 0.2, 0.2, 420, (0.93, 0.95, 1.0))


def ribs(kit, x0, x1, y0, y1, pitch=0.95):
    count = max(1, round((x1 - x0) / pitch))
    for i in range(count + 1):
        kit.box("rib", x0 + (x1 - x0) * i / count, y0, 0.07, 0.09, y1 - y0, 0.14, "sb", big=False)


def entrance_wall(kit):
    """Behind the visitor: glazed doors to the dusk outside and a pixel moon above."""
    wide, top = 5.0, 4.4
    kit.material("dusk", "#31466e", emit=0.5)
    kit.material("paving", "#3a3f4a")
    kit.material("window", "#f0b36a", emit=0.9)
    house_colours(kit, "moon", "#b9b6c4")
    with kit.at(0, 0, FRONT, math.pi):
        for a, b in ((-HALF, -wide), (wide, HALF)):
            kit.wall("night", a, b, 0, HIGH)
            ribs(kit, a, b, 0, HIGH)
        kit.wall("night", -wide, wide, top, HIGH)
        ribs(kit, -wide, wide, top + 0.3, HIGH)
        kit.box("plinth", 0, top, 0.15, 2 * wide + 0.5, 0.3, 1.1)
        for s in (-1, 1):
            kit.box("plinth", s * (wide + 0.12), 0, 0.15, 0.25, top, 1.1, "tb")
        for i in range(9):  # mullions; the middle four bays are doors
            kit.box("black", (i - 4) * wide / 4, 0, 0, 0.07, top, 0.12, "tb")
        kit.box("black", 0, 2.4, 0.003, 2 * wide, 0.08, 0.12, "ew")
        kit.wall("glass", -wide, wide, 0, top, -0.01)
        for i in range(-2, 2):
            x = (i + 0.5) * wide / 4 + (0.42 if i % 2 == 0 else -0.42)
            kit.tube("white", (x, 0.8, 0.09), (x, 1.7, 0.09), 0.018, 10)
        for x in (-2.5, 2.5):
            kit.box("lamp", x, top - 0.012, 0.3, 3.6, 0.01, 0.12, "t", big=False)
            kit.area(x, top - 0.03, 0.3, (0, -1, 0.3), 3.6, 0.15, 70, (1, 0.86, 0.68))
        kit.floor("paving", -16, 16, 0, -14, -0.006)
        arc = np.linspace(0, math.pi, 41)
        horizon = np.column_stack([np.cos(arc) * 15.9, np.full(41, -0.01), 0.1 - np.sin(arc) * 14])
        kit.strip("dusk", horizon, horizon + (0, 14, 0), (0, 5, 0))
        skyline(kit)
        with kit.at(0, 6.3, 0.32):
            pixels(kit, "moon", 13, 13, "moon", 0, cell=0.42, fade=(0, 0),
                   holes=[(c, c + 1, r, r + 1) for r in range(13) for c in range(13) if ART["moon"][12 - r][c] == " "])


def skyline(kit):
    """Dark blocks across the street, a few windows still lit."""
    rng = np.random.default_rng(11)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        w, floors = rng.uniform(2.6, 4.0), rng.integers(3, 8)
        with kit.at(math.cos(a) * 13.4, 0, -math.sin(a) * 11.5, a - math.pi / 2):
            kit.box("rib", 0, 0, -0.75, w, floors * 1.1 + 0.4, 1.5, "b")
            columns = int(w / 0.7)
            for c in range(columns):
                for f in range(floors):
                    if rng.random() < 0.3:
                        x, y = (c + 0.5 - columns / 2) * 0.7, 0.5 + f * 1.1
                        kit.wall("window", x - 0.2, x + 0.2, y, y + 0.6, 0.01)


def reception(kit):
    """A long white counter to the left of the doors."""
    with kit.at(-14.6, 0, 8.6, math.pi / 2):
        kit.box("black", 0, 0, 0, 5.6, 0.1, 0.6, "tb")
        kit.box("line", 0, 0.05, 0, 5.62, 0.04, 0.62, "tb", big=False)
        kit.box("white", 0, 0.1, 0, 5.9, 0.92, 0.85)
        kit.box("oak", 0, 1.02, 0, 6.0, 0.05, 0.95)
        for x in (-1.8, 0, 1.8):
            kit.tube("black", (x, 4.2, 0), (x, 2.3, 0), 0.008, 6)
            kit.tube("black", (x, 2.05, 0), (x, 2.32, 0), 0.16, 20, 0.05)
            kit.tube("lamp", (x, 2.04, 0), (x, 2.046, 0), 0.13, 20)
            kit.area(x, 2.02, 0, (0, -1, 0), 0.25, 0.25, 30, (1, 0.86, 0.68))
        kit.box("black", 0, 4.2, 0, 5.0, 0.06, 0.1)
        for x in (-2.3, 2.3):
            kit.tube("black", (x, HIGH, 0), (x, 4.2, 0), 0.01, 6)


def aula(kit, helper):
    shared(kit)
    shell(kit)
    entrance_wall(kit)
    reception(kit)
    eye = (0.0, 1.6, 12.4)
    lean = 0.63
    signs = [
        house(kit, helper, 0, -14.0, -2.4, 0.83, 15, 25, "glider", 13),
        house(kit, helper, 1, -12.4, -8.6, lean, 17, 39, "cassette", 25, band=21, upper=True),
        house(kit, helper, 2, -8.2, -13.2, 0, 13, 37, "arrow", 19),
        house(kit, helper, 3, -3.0, -11.6, 0, 15, 42, "floppy", 27),
        house(kit, helper, 4, 2.8, -13.4, 0, 17, 34, "window", 20),
        house(kit, helper, 5, 8.2, -11.6, 0, 15, 41, "hourglass", 23),
        house(kit, helper, 6, 12.6, -8.0, -lean, 17, 34, "cube", 18),
        house(kit, helper, 7, 14.0, -2.4, -0.83, 16, 28, "bubble", 15),
    ]
    bridge(kit, np.array([-12.4, -8.6]), lean)
    for key, (x, z, side) in HIGHLIGHTS.items():
        highlight(kit, helper, key, x, z, eye, side)
    for s in (-1, 1):
        bench(kit, s * 9.2, 4.0, s * -0.9)
        bench(kit, s * 9.6, 9.0, s * -1.2)
    # The name stands on the roof of a house, on a scaffold.
    y = 34 * CELL + 0.14
    for x in np.linspace(0.5, 5.1, 7):
        kit.tube("black", (x, y, -13.8), (x, y + 1.35, -13.8), 0.025, 8)
        kit.tube("black", (x, y, -14.5), (x, y + 1.1, -13.8), 0.02, 8)
    for level in (0.4, 1.0):
        kit.tube("black", (0.3, y + level, -13.8), (5.1, y + level, -13.8), 0.02, 8)
    signs.append({"text": "Kernel Hive", "pos": (2.8, y + 0.75, -13.74), "height": 0.62, "color": IVORY,
                  "emit": 3.2, "depth": 0.06})
    return {
        "views": {
            "entrance": (eye, (0, 5.0, -11), 64),
            "diagonal": ((-12.6, 1.6, 12.6), (4.5, 3.9, -5.0), 62),
            "highlight": ((-0.9, 1.5, 10.5), (-2.5, 1.32, 6.0), 46),
            "bridge": ((15.7, 4.55, 7.6), (-3.5, 3.0, -3.5), 62),
            "door": ((-5.2, 1.6, -7.4), (-8.0, 2.5, -13.2), 62),
        },
        "signs": signs, "sky": (0.02, 0.03, 0.06), "exposure": 0.3, "screens": 1.3,
    }


ROOM_W, ROOM_D, ROOM_H = 11.7, 12.6, 3.5
PITCH = 1.42  # one machine on a table


def table(kit, helper, keys):
    """A thin white top for a row of machines facing +z, on dark blades set back from
    the edge, so that it seems to float on the light under it. The place under the
    right end of each machine stays free for its cabinet."""
    w = len(keys) * PITCH
    kit.box("white", 0, 0.685, 0, w, 0.035, 0.86)
    kit.box("coral-side", 0, 0.655, -0.34, w - 0.3, 0.03, 0.05, "t", big=False)
    for i in range(len(keys) + 1):
        x = min(max(-w / 2 + i * PITCH, -w / 2 + 0.16), w / 2 - 0.05)
        kit.box("plinth", x, 0, -0.08, 0.05, 0.685, 0.6, "tb")
    for i, key in enumerate(keys):
        helper.machine(kit, key, -w / 2 + (i + 0.5) * PITCH - 0.12, 0.72, 0)


def stool(kit, x, z):
    kit.tube("black", (x, 0, z), (x, 0.02, z), 0.17, 24)
    kit.tube("black", (x, 0.02, z), (x, 0.42, z), 0.022, 10)
    kit.tube("coral-wall", (x, 0.42, z), (x, 0.47, z), 0.18, 28)


def light_wall(kit, length):
    """Soft light in one colour: tall panes between slim posts over a dark skirting."""
    count = round(length / 0.9)
    pitch = length / count
    kit.box("black", 0, 0, 0.03, length, 0.12, 0.06, "sb")
    kit.box("black", 0, ROOM_H - 0.1, 0.03, length, 0.1, 0.06, "st")
    for i in range(count):
        x = -length / 2 + (i + 0.5) * pitch
        for y0, y1, shade in ((0.12, 1.0, 0), (1.04, 2.18, 1), (2.22, ROOM_H - 0.1, 2)):
            kit.wall(f"soft{shade}", x - pitch / 2, x + pitch / 2, y0, y1, -0.05)
    for i in range(count + 1):
        kit.box("frame", -length / 2 + i * pitch, 0.12, 0.0, 0.045, ROOM_H - 0.22, 0.1, "stb", big=False)
    for y in (1.02, 2.2):
        kit.box("frame", 0, y, -0.01, length, 0.04, 0.08, "sew", big=False)


def light_ceiling(kit):
    """The pixel wall laid flat: deep square cells of even, soft light."""
    nx, nz = 13, 14
    cx, cz, deep = ROOM_W / nx, ROOM_D / nz, 0.22
    panes = []
    for i in range(nx):
        for j in range(nz):
            x, z = -ROOM_W / 2 + i * cx, -j * cz
            panes.append([(x, ROOM_H + deep, z - cz), (x + cx, ROOM_H + deep, z - cz), (x + cx, ROOM_H + deep, z),
                          (x, ROOM_H + deep, z)])
    patches(kit, "sky-lit", panes)
    for i in range(nx + 1):
        kit.box("white", -ROOM_W / 2 + i * cx, ROOM_H, -ROOM_D / 2, 0.05, deep, ROOM_D, "tns")
    for j in range(nz + 1):
        kit.box("white", 0, ROOM_H + 0.005, -j * cz, ROOM_W, deep - 0.005, 0.05, "tew")


def room(kit, helper):
    shared(kit)
    house_colours(kit, "coral", HUES[2])
    for i, (shade, light) in enumerate((("#c25a55", 0.45), ("#d47468", 0.75), ("#e69a86", 1.0))):
        kit.material(f"soft{i}", shade, emit=light)  # the wall grows paler towards the ceiling
    kit.material("sky-lit", "#fff1e0", emit=1.35)
    half = ROOM_W / 2
    # Dark floor in slabs, like the square outside.
    kit.floor("joint", -half, half, 0, -ROOM_D, -0.012)
    n = 6
    for i in range(n):
        for j in range(n):
            x, z = -half + i * ROOM_W / n, -j * ROOM_D / n
            kit.floor(f"slab{(i * 2 + j) % 3}", x + 0.004, x + ROOM_W / n - 0.004, z - 0.004,
                      z - ROOM_D / n + 0.004)
    light_ceiling(kit)
    for s in (-1, 1):
        with kit.at(s * half, 0, -ROOM_D / 2, -s * math.pi / 2):
            light_wall(kit, ROOM_D)
    # The far wall is a pixel screen with the bitmap of this house.
    with kit.at(0, 0, -ROOM_D):
        kit.box("black", 0, 0, 0.01, ROOM_W, 0.35, 0.06, "sb")
        cell = 0.15
        cols = int(ROOM_W / cell)
        with kit.at(0, 0.35, 0):
            pixels(kit, "coral", cols, 21, "arrow", 2, cell=cell, fade=(0.8, 0.2))
    # Towards the square: the back of the façade, a wide glazed door in the middle.
    door, high = 1.5, 2.4
    with kit.at(0, 0, 0, math.pi):
        for a, b in ((-half, -door), (door, half)):
            kit.wall("white", a, b, 0, ROOM_H + 0.22)
            kit.box("black", (a + b) / 2, 0, 0.02, b - a, 0.12, 0.04, "sb")
        kit.wall("white", -door, door, high, ROOM_H + 0.22)
        doorway(kit, door, 0, high)
        kit.wall("glass", -door + 0.08, -0.5, 0, high - 0.08, -0.2)
        kit.wall("glass", 0.5, door - 0.08, 0, high - 0.08, -0.2)
        for x in (-0.5, 0.5):
            kit.box("black", x, 0, -0.2, 0.05, high - 0.08, 0.05, "tb")
    # The square at night outside, with two of the houses across it.
    kit.floor("slab1", -14, 14, 24, 0.0, -0.006)
    with kit.at(0, 0, 24, math.pi):
        kit.wall("night", -14, 14, -0.01, 15)
    for s in (-1, 1):
        with kit.at(s * 14, 0, 12, -s * math.pi / 2):
            kit.wall("night", -12, 12, -0.01, 15)
    kit.ceiling("soffit", -14, 14, 24, 0, 15)
    signs = [house(kit, helper, 5, 3.2, 15.5, math.pi + 0.1, 15, 30, "hourglass", 13),
             house(kit, helper, 6, -3.0, 15.0, math.pi - 0.1, 17, 28, "cube", 13)]
    # Five machines along each side wall, eleven on three tables in the middle.
    keys = helper.keys(2)
    side = 5
    for s, group in ((-1, keys[:side]), (1, keys[side:2 * side])):
        with kit.at(s * (half - 0.62), 0, -6.6, -s * math.pi / 2):
            table(kit, helper, group)
    rest = keys[2 * side:]
    for z, x, group in ((-3.9, -0.1, rest[:3]), (-6.9, 0.1, rest[3:7]), (-9.9, 0.0, rest[7:])):
        with kit.at(x, 0, z):
            table(kit, helper, group)
        for i in range(0, len(group), 2):
            stool(kit, x + (i + 0.5 - len(group) / 2) * PITCH - 0.1, z + 0.75)
    signs.append({"text": ERAS[2], "pos": (0, 2.86, -0.03), "rotY": math.pi, "height": 0.36,
                  "color": HUES[2], "emit": 1.2, "depth": 0.03})
    signs.append({"text": ERAS[2], "pos": (-3.6, 2.3, -ROOM_D + 0.03), "height": 0.62, "color": IVORY,
                  "emit": 2.2, "depth": 0.04})
    return {
        "views": {
            "entrance": ((0.0, 1.6, -0.7), (0, 1.25, -8), 62),
            "corner": ((-4.2, 1.7, -0.7), (1.6, 0.85, -7.5), 62),
        },
        "signs": signs, "sky": (0.02, 0.03, 0.06), "exposure": 0.35, "screens": 1.1,
    }
