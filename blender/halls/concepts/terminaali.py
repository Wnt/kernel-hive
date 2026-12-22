"""The terminal: a railway hall where time departs from eight platforms.

A glazed barrel vault on lattice arches spans 24 m. The eras are brick pavilions
below the terraces on both sides, the board across the middle lists them as
departures, and the highlights stand on flat wagons at the ends of short tracks.
The hall runs from z = +5.25 (entrance) to z = -55.25 (stairs).
"""

import math

import numpy as np

ERA = ["#c8641f", "#a83232", "#2f6d9c", "#2b7a68", "#5d5a92", "#3d6f9e", "#8c5a2f", "#44494f"]
AMBER, CREAM = "#f2a51f", "#f6ecd2"
WARM = (1.0, 0.85, 0.66)
# Facing, strength, colour. Morning in the hall: nearly along it, so that every arch falls
# across the floor. Afternoon in the waiting room: from the side, in at its windows.
MORNING = ((-0.40, -0.62, 0.68), 20.0, (1.0, 0.84, 0.62))
AFTERNOON = ((-0.70, -0.55, 0.40), 20.0, (1.0, 0.80, 0.56))
# Horizon to zenith.
DUSK = ["#ffe3bd", "#f3dcc2", "#d3d3cd", "#a9c0d2", "#7fa3c4", "#5f88b2", "#4a74a3", "#3f6897"]
GLOW = 0.62  # radiance of the sky at full colour

HALF = 12.0  # wall to centre line
END = 5.25  # the entrance gable; the far one is at END - LENGTH
LENGTH = 60.5
BAY = 6.0
ARCHES = [5.0 - BAY * i for i in range(11)]
EAVES = 9.0
CENTRE, RADIUS = 5.5, 12.5  # the vault is an arc about (0, CENTRE), crown at 18 m
SPRING = math.asin((EAVES - CENTRE) / RADIUS)
TERRACE, SOFFIT = 4.9, 4.5  # the walkable level and its underside
EDGE = 6.9  # front edge of the terrace
FRONT = 7.9  # fronts of the pavilions
HIGHLIGHTS = {"c64": (-1.7, -1.6), "macsys1": (1.7, -1.6), "alto": (-1.7, -8.0), "indyr4400": (1.7, -8.0),
              "sunos414": (-1.7, -21.5), "win95": (1.7, -21.5)}  # where each wagon stands
STAIR = -50.0  # top of the stairs, where the bridge between the terraces begins


# ---------------------------------------------------------------------------
#  Materials and small parts
# ---------------------------------------------------------------------------
def materials(kit):
    kit.material("stone", "#bdb19d", "room/tile-albedo.jpg", 3.0, gloss=0.04)
    kit.material("band", "#6f675b", "room/plaster-albedo.jpg", 2.0, gloss=0.10)
    kit.material("ashlar", "#cfc4b1", "room/plaster-albedo.jpg", 2.2)
    kit.material("brick", "#8d5341", "generated:brick", 0.56)
    kit.material("soldier", "#6b3a2d", "room/plaster-albedo.jpg", 1.0)
    kit.material("steel", "#1f3a32")
    kit.material("steeldark", "#13241f")
    kit.material("iron", "#2a2c2e")
    kit.material("railtop", "#9a9ea2", gloss=0.5)
    kit.material("oak", "#94683f", "room/desk-albedo.jpg", 1.2)
    kit.material("walnut", "#5a3d2a", "room/desk-albedo.jpg", 1.2)
    kit.material("brass", "#b98a3c", gloss=0.25)
    kit.material("plaster", "#e6dfd0", "room/plaster-albedo.jpg", 2.0)
    kit.material("amber", AMBER)
    kit.material("globe", "#ffe2b4", emit=4.0)
    for i, (colour, alpha) in enumerate((("#cfe6e6", 0.04), ("#b9dcd8", 0.13), ("#e2eee8", 0.20))):
        kit.material(f"glass{i}", colour, alpha=alpha, gloss=0.03)
    kit.material("pavement", "#a9a69f", "room/tile-albedo.jpg", 4.0)
    for i, colour in enumerate(("#b9a893", "#a8948a")):
        kit.material(f"city{i}", colour, "room/plaster-albedo.jpg", 5.0)
    kit.material("citypane", "#59666e")
    kit.material("leaf", "#48693c")
    for i, colour in enumerate(("#1b1d1f", "#222527", "#2a2d30")):
        kit.material(f"flap{i}", colour)
    kit.material("slot", "#050606")
    for i, colour in enumerate(ERA):
        kit.material(f"era{i}", colour, "room/plaster-albedo.jpg", 2.0)


def beam(kit, material, a, b, w, h, up=(0, 1, 0)):
    """A square bar from a to b, h thick along up and w across it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, up)
    side /= np.linalg.norm(side)
    rise = np.cross(side, along)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    points = [end + side * s * w / 2 + rise * t * h / 2 for end in (a, b) for s, t in corners]
    kit.mesh(material, points, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def arc(r, z, a=SPRING, b=math.pi - SPRING, n=64, centre=CENTRE):
    return [(-math.cos(t) * r, centre + math.sin(t) * r, z) for t in np.linspace(a, b, n + 1)]


def hoop(kit, material, z, r0, r1, w, **span):
    """A curved bar of rectangular section, r0 to r1, w wide along z."""
    low, high = z - w / 2, z + w / 2
    middle = span.get("centre", CENTRE)
    kit.strip(material, arc(r0, low, **span), arc(r0, high, **span), (0, middle, z))
    kit.strip(material, arc(r1, low, **span), arc(r1, high, **span), (0, middle + 99, z))
    for face, out in ((low, -99), (high, 99)):
        kit.strip(material, arc(r0, face, **span), arc(r1, face, **span), (0, middle + r0, out))


def railing(kit, a, b, pitch=0.15):
    """Oak handrail, iron posts and balusters; a and b are on the floor."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    run = float(np.linalg.norm((b - a)[[0, 2]]))
    up = np.array([0, 1.0, 0])
    beam(kit, "oak", a + up * 1.08, b + up * 1.08, 0.075, 0.05)
    for y, h in ((1.03, 0.03), (0.12, 0.03)):
        beam(kit, "steel", a + up * y, b + up * y, 0.04, h)
    posts = max(1, round(run / 1.5))
    for i in range(posts + 1):
        foot = a + (b - a) * i / posts
        beam(kit, "steel", foot, foot + up * 1.05, 0.05, 0.05, (0, 0, 1))
    count = int(run / pitch)
    for i in range(1, count):
        foot = a + (b - a) * i / count
        beam(kit, "steel", foot + up * 0.12, foot + up * 1.03, 0.014, 0.014, (0, 0, 1))


def globe(kit, x, y, z, r, watts, top=None, post=None):
    """An opal globe, hung from top or standing on a post from that height."""
    kit.ball("globe", x, y, z, r, 12, 20)
    if top:
        kit.tube("brass", (x, y + r - 0.02, z), (x, y + r + 0.07, z), r * 0.4, 14, r * 0.25)
        kit.tube("iron", (x, y + r, z), (x, top, z), 0.012)
    else:
        kit.tube("brass", (x, y - r - 0.07, z), (x, y - r + 0.02, z), r * 0.3, 14, r * 0.45)
        kit.tube("steel", (x, post, z), (x, y - r - 0.05, z), 0.03, 10)
    if watts:
        kit.area(x, y - r - 0.08, z, (0, -1, 0), 2 * r, 2 * r, watts, WARM)
        kit.area(x, y + r + 0.1, z, (0, 1, 0), 2 * r, 2 * r, watts * 0.35, WARM)


def bench(kit, length, back=False):
    """A slatted seat along x at the origin, sat on from +z (both sides without a back)."""
    for i in range(6):
        kit.box("oak", 0, 0.42, -0.2 + i * 0.08, length, 0.03, 0.06, big=False)
    if back:
        for i in range(5):
            kit.box("oak", 0, 0.52 + i * 0.085, -0.25, length, 0.062, 0.025, big=False)
    for i in range(round(length / 1.4) + 1):
        x = (i / round(length / 1.4) - 0.5) * (length - 0.3)
        for z in (-0.18, 0.18):
            kit.box("iron", x, 0, z, 0.045, 0.42, 0.045, skip="b", big=False)
        kit.box("iron", x, 0.37, 0, 0.045, 0.05, 0.42, big=False)
        if back:
            kit.box("iron", x, 0.42, -0.275, 0.045, 0.52, 0.025, big=False)


# ---------------------------------------------------------------------------
#  Brick arches: used by the pavilions and by the waiting room
# ---------------------------------------------------------------------------
def bow(x0, x1, spring, rise, z, n=28):
    """A segment of a circle over the opening x0..x1."""
    half = (x1 - x0) / 2
    r = (half * half + rise * rise) / (2 * rise)
    full = math.asin(min(1, half / r)) if rise <= half else math.pi / 2
    return [((x0 + x1) / 2 + r * math.sin(t), spring + rise - r + r * math.cos(t), z)
            for t in np.linspace(-full, full, n + 1)]


def arched_bay(kit, material, x0, x1, spring, rise, top, depth, sill=0.0):
    """Wall over (and under) an arched opening, facing +z with its face at z = 0.
    The jambs are left to the piers beside it."""
    front, rear = (bow(x0, x1, spring, rise, z) for z in (0, -depth))
    middle = (x0 + x1) / 2
    for points, out in ((front, 9), (rear, -9)):
        kit.strip(material, points, [(x, top, z) for x, _, z in points], (middle, spring + rise, out))
    inner = bow(x0, x1, spring, rise, 0.03)
    kit.strip("soldier", rear, inner, (middle, 0, -depth / 2))
    # A ring of bricks on edge, standing 3 cm proud of the wall.
    ring = [(x + 0.24 * (x - middle) / (x1 - x0), y + 0.26, z) for x, y, z in inner]
    kit.strip("soldier", inner, ring, (middle, spring, 9))
    kit.strip("soldier", ring, [(x, y, 0) for x, y, _ in ring], (middle, 99, 0))
    if sill:
        kit.box(material, middle, 0, -depth / 2, x1 - x0, sill, depth, skip="tb")
        kit.box("ashlar", middle, sill, -depth / 2 + 0.03, x1 - x0, 0.07, depth + 0.1, big=False)


def sash(kit, x0, x1, base, spring, rise, z, bars, transoms, door=None):
    """Steel frame and glass filling an arched opening. door: x range left open."""
    line = bow(x0, x1, spring, rise, z)

    def head(x):
        return float(np.interp(x, [p[0] for p in line], [p[1] for p in line]))

    lower = [(x, y - 0.07, z) for x, y, _ in line]
    for off, out in ((0.04, 9), (-0.04, -9)):
        kit.strip("steel", [(x, y, z + off) for x, y, _ in lower], [(x, y, z + off) for x, y, _ in line],
                  ((x0 + x1) / 2, spring, z + out))
    kit.strip("steel", [(x, y, z - 0.04) for x, y, _ in lower], [(x, y, z + 0.04) for x, y, _ in lower],
              ((x0 + x1) / 2, 0, z))
    for x in np.linspace(x0, x1, bars + 1):
        edge = min(max(x, x0 + 0.035), x1 - 0.035)
        if door is None or not door[0] + 0.1 < x < door[1] - 0.1:
            beam(kit, "steel", (edge, base, z), (edge, head(edge) - 0.03, z), 0.06, 0.08, (0, 0, 1))
        else:
            beam(kit, "steel", (edge, transoms[-1], z), (edge, head(edge) - 0.03, z), 0.05, 0.08, (0, 0, 1))
    spans = [(x0, x1)] if door is None else [(x0, door[0]), (door[1], x1)]
    for y in (base + 0.03, *transoms):
        for a, b in [(x0, x1)] if y == transoms[-1] else spans:
            beam(kit, "steel", (a, y, z), (b, y, z), 0.08, 0.06)
    for a, b in spans:
        kit.wall("glass0", a, b, base, transoms[-1], z)
    kit.strip("glass0", [(x, transoms[-1], z) for x, _, _ in line], line, (0, 0, 99))


# ---------------------------------------------------------------------------
#  The shed: arches, vault, gables, side walls
# ---------------------------------------------------------------------------
def lattice_arch(kit, z, feet):
    """Two chords 80 cm apart with a zigzag web, carried down the walls as legs.
    feet: the level each leg stands on, left and right."""
    inner, outer = 11.5, 12.33
    for r in (inner, outer):
        hoop(kit, "steel", z, r - 0.05, r + 0.05, 0.5)
    panels = 40
    turns = np.linspace(SPRING, math.pi - SPRING, panels + 1)
    for i in range(panels):
        low, high = (inner, outer) if i % 2 else (outer, inner)
        a, b = turns[i], turns[i + 1]
        beam(kit, "steel", (math.cos(a) * low, CENTRE + math.sin(a) * low, z),
             (math.cos(b) * high, CENTRE + math.sin(b) * high, z), 0.07, 0.10, (0, 0, 1))
    x_in, x_out = (math.sqrt(r * r - (EAVES - CENTRE) ** 2) for r in (inner, outer))
    for side, foot in zip((-1, 1), feet):
        for x in (x_in, x_out - 0.02):
            kit.box("steel", side * x, foot + 0.95, z, 0.1, EAVES - foot - 0.95, 0.5, skip="tb", big=False)
        steps = round((EAVES - foot - 1) / 0.89)
        for i in range(steps):
            y = EAVES - (steps - i) * 0.89
            a, b = (x_in, x_out) if i % 2 else (x_out, x_in)
            beam(kit, "steel", (side * a, y, z), (side * b, y + 0.89, z), 0.07, 0.10, (0, 0, 1))
        with kit.at(side * (x_in + x_out) / 2, foot, z):  # stone foot, cast shoe and its bolts
            kit.box("ashlar", 0, 0, 0, 1.24, 0.62, 0.95, skip="b", big=False)
            kit.box("band", 0, 0, 0, 1.32, 0.14, 1.03, skip="b", big=False)
            kit.box("steeldark", 0, 0.62, 0, 1.12, 0.07, 0.78, skip="b", big=False)
            kit.box("steeldark", 0, 0.69, 0, 0.98, 0.26, 0.5, skip="b", big=False)
            for bx in (-0.48, 0, 0.48):
                for bz in (-0.32, 0.32):
                    kit.tube("iron", (bx, 0.69, bz), (bx, 0.76, bz), 0.035, 6)


def vault(kit, rng):
    far = END - LENGTH
    turns = np.linspace(SPRING, math.pi - SPRING, 21)

    def on(t, r, z):
        return (math.cos(t) * r, CENTRE + math.sin(t) * r, z)

    for t in turns:  # purlins, the ridge heavier than the rest
        ridge = abs(t - math.pi / 2) < 0.01
        r = RADIUS - (0.16 if ridge else 0.08)
        beam(kit, "steel", on(t, r, END), on(t, r, far), 0.4 if ridge else 0.13, 0.26 if ridge else 0.15,
             (math.cos(t), math.sin(t), 0))
    for z in ARCHES:  # boarding over each arch: the sun draws it as a broad band on the floor
        for r, front in ((RADIUS - 0.012, 0), (RADIUS + 0.04, 99)):
            ends = (max(z - 0.62, far), min(z + 0.62, END))
            kit.strip("oak", *(arc(r, end) for end in ends), (0, front, z))
    rows = round(LENGTH / 1.5)
    for j in range(rows):
        z0, z1 = END - j * LENGTH / rows, END - (j + 1) * LENGTH / rows
        hoop(kit, "steel", z0, RADIUS - 0.09, RADIUS + 0.03, 0.05)
        for a, b in zip(turns, turns[1:]):
            kind = rng.choice(3, p=(0.6, 0.28, 0.12))
            kit.quad(f"glass{kind}", on(a, RADIUS, z1), on(a, RADIUS, z0), on(b, RADIUS, z0), on(b, RADIUS, z1))


def gable(kit, z, ry):
    """The glazed end wall, facing +z: a fan of mullions above brick and doors."""
    with kit.at(0, 0, z, ry):
        for a, b in ((-12, -5.8), (-2.6, -1.6), (1.6, 2.6), (5.8, 12)):
            kit.box("brick", (a + b) / 2, 0, -0.25, b - a, 5.1, 0.5, skip="tb")
            kit.box("ashlar", (a + b) / 2, 0, -0.22, b - a + 0.02, 0.55, 0.54, skip="b", big=False)
        for x in (-4.2, 0, 4.2):
            arched_bay(kit, "brick", x - 1.6, x + 1.6, 3.1, 0.8, 5.1, 0.5)
            sash(kit, x - 1.6, x + 1.6, 0, 3.1, 0.8, -0.3, 4, (1.0, 2.5))
            for s in (-1, 1):
                kit.tube("brass", (x + s * 0.09, 0.85, -0.19), (x + s * 0.09, 1.45, -0.19), 0.018, 8)
                for y in (0.92, 1.38):
                    beam(kit, "brass", (x + s * 0.09, y, -0.19), (x, y, -0.265), 0.02, 0.02)
        kit.box("ashlar", 0, 5.1, -0.2, 24, 0.42, 0.75, big=False)
        # The fan. Its hub sits on the stone beam; past the eaves it ends at the walls.
        ribs = [i * math.pi / 18 for i in range(19)]
        reach = [min(12.45, HALF / max(abs(math.cos(t)), 1e-6)) for t in ribs]

        def on(t, r, depth=-0.2):
            return (math.cos(t) * r, 5.52 + math.sin(t) * r * (17.98 - 5.52) / 12.45, depth)

        for t, r in zip(ribs, reach):
            beam(kit, "steel", on(t, 1.5), on(t, r), 0.10, 0.22, (0, 0, 1))
        for r, w in ((1.5, 0.12), (5.0, 0.12), (8.6, 0.16)):
            hoop(kit, "steel", -0.2, r - w / 2, r + w / 2, 0.26, a=0, b=math.pi, centre=5.52)
        hoop(kit, "steel", -0.12, 12.2, 12.55, 0.4)
        for i in range(18):
            rings = [0.01, 1.5, 5.0, 8.6]
            for r0, r1 in zip(rings, rings[1:]):
                kit.quad("glass0", on(ribs[i], r0), on(ribs[i], r1), on(ribs[i + 1], r1), on(ribs[i + 1], r0))
            kit.quad("glass1", on(ribs[i], 8.6), on(ribs[i], reach[i]), on(ribs[i + 1], reach[i + 1]),
                     on(ribs[i + 1], 8.6))
        # Outside: pavement and the houses across the square.
        kit.floor("pavement", -70, 70, -0.5, -46, -0.02)
        for i, (storeys, tone) in enumerate(((3, 0), (4, 1), (3, 1), (4, 0), (3, 0), (4, 1), (3, 0))):
            with kit.at(-42 + i * 14, 0, -38 - i % 2 * 0.8):
                high = 1.2 + storeys * 3.3
                kit.box(f"city{tone}", 0, 0, -5, 14, high, 10, skip="bs")
                kit.box("ashlar", 0, high, -5, 14.3, 0.4, 10.6, skip="b", big=False)
                kit.quad("citypane", (-7, high + 0.4, 0), (7, high + 0.4, 0), (6, high + 3, -2.6), (-6, high + 3, -2.6))
                for floor in range(storeys):
                    for k in range(6):
                        kit.box("citypane", -5.75 + k * 2.3, 1.0 + floor * 3.3, 0.01, 1.15, 2.0, 0.02,
                                skip="s", big=False)


def side_wall(kit, side, low):
    """Brick between the arches with a tall window in each bay; low(i) is where bay i starts."""
    for i, start in enumerate(ARCHES[:-1]):
        with kit.at(side * HALF, 0, start - BAY / 2, -side * math.pi / 2):
            base = low(i)
            for s in (-1, 1):
                a, b = sorted((s * 2.1, s * 3.25))
                kit.wall("brick", a, b, base, EAVES)
                kit.quad("soldier", *((s * 2.1, y, z) for y, z in (
                    ((6.1, 0), (6.1, -0.4), (8.1, -0.4), (8.1, 0)) if s < 0 else
                    ((6.1, -0.4), (6.1, 0), (8.1, 0), (8.1, -0.4)))))
            kit.wall("brick", -2.1, 2.1, base, 6.1)
            kit.box("ashlar", 0, 6.03, -0.14, 4.3, 0.09, 0.5, big=False)
            arched_bay(kit, "brick", -2.1, 2.1, 8.1, 0.45, EAVES, 0.4)
            sash(kit, -2.1, 2.1, 6.12, 8.1, 0.45, -0.28, 5, (7.1, 8.0))
            if base == 0:
                kit.box("ashlar", 0, 0, 0.03, BAY + 0.4, 0.5, 0.06, skip="sb", big=False)
    beam(kit, "steel", (side * 12.1, EAVES, END), (side * 12.1, EAVES, END - LENGTH), 0.7, 0.36)


# ---------------------------------------------------------------------------
#  Terraces, columns, stairs
# ---------------------------------------------------------------------------
def terrace(kit, side):
    start, end = ARCHES[1] - 0.5, END - LENGTH
    middle, length = (start + end) / 2, start - end
    width = HALF - EDGE
    x = side * (EDGE + width / 2)
    kit.floor("stone", x - width / 2, x + width / 2, start, end, TERRACE)
    kit.ceiling("plaster", x - width / 2, x + width / 2, start, end, SOFFIT)
    with kit.at(side * EDGE, 0, middle, -side * math.pi / 2):  # a plate girder with stiffeners
        kit.box("steel", 0, SOFFIT, 0, length, TERRACE - SOFFIT, 0.05, big=False)
        for y in (SOFFIT - 0.03, TERRACE - 0.04):
            kit.box("steel", 0, y, 0.05, length, 0.05, 0.22, big=False)
        for i in range(int(length / 1.5) + 1):
            kit.box("steel", -length / 2 + 0.1 + i * 1.5, SOFFIT, 0.07, 0.03, TERRACE - SOFFIT - 0.04, 0.12, big=False)
    kit.box("steel", x, SOFFIT, start, width, TERRACE - SOFFIT + 0.01, 0.08, big=False)
    railing(kit, (side * (EDGE + 0.06), TERRACE, start - 0.05), (side * (EDGE + 0.06), TERRACE, STAIR))
    railing(kit, (side * (EDGE + 0.06), TERRACE, start - 0.05), (side * HALF, TERRACE, start - 0.05))
    for z in ARCHES[1:]:
        column(kit, side * (EDGE + 0.35), z, side)
        if z > STAIR:
            globe(kit, side * (EDGE + 0.06), TERRACE + 1.75, z, 0.17, 0, post=TERRACE + 1.1)
    for z in ARCHES[1:-1]:  # opal discs below the terrace light the platforms
        with kit.at(side * (EDGE + 0.55), 0, z - BAY / 2):
            kit.tube("brass", (0, SOFFIT - 0.06, 0), (0, SOFFIT, 0), 0.24, 24)
            kit.tube("globe", (0, SOFFIT - 0.08, 0), (0, SOFFIT - 0.055, 0), 0.2, 24)
            kit.area(0, SOFFIT - 0.1, 0, (0, -1, 0), 0.4, 0.4, 32, WARM)


def column(kit, x, z, side):
    """Cast iron: stone foot, moulded base, slim shaft, capital and curved brackets."""
    with kit.at(x, 0, z):
        kit.box("ashlar", 0, 0, 0, 0.56, 0.34, 0.56, skip="b", big=False)
        for y0, y1, r0, r1 in ((0.34, 0.42, 0.24, 0.24), (0.42, 0.56, 0.22, 0.14), (0.56, 0.98, 0.14, 0.14),
                               (0.98, 1.05, 0.17, 0.17), (1.05, 3.72, 0.115, 0.095), (3.72, 3.8, 0.15, 0.15),
                               (3.8, 4.2, 0.1, 0.2), (4.2, 4.3, 0.25, 0.25)):
            kit.tube("steel", (0, y0, 0), (0, y1, 0), r0, 20, r1)
        kit.box("steel", 0, 4.3, 0, 0.5, SOFFIT - 4.3, 0.5, big=False)
        for dx, dz in ((0, 1), (0, -1), (-side, 0)):
            reach = 1.15 if dz else 0.42
            path = [(dx * reach * (1 - math.cos(t)), 3.75 + 0.72 * math.sin(t), dz * reach * (1 - math.cos(t)))
                    for t in np.linspace(0, math.pi / 2, 9)]
            for a, b in zip(path, path[1:]):
                beam(kit, "steel", a, b, 0.05, 0.07, (dz, 0, dx))


def stairs(kit):
    """Thirty steps with a landing, up to the bridge that joins the terraces."""
    rise, half = TERRACE / 30, 3.0
    z = STAIR + 29 * 0.31 + 1.4
    top = [(0.0, z)]
    for i in range(30):
        depth = 0.31 if i != 14 else 1.71
        if i == 29:
            break
        y = (i + 1) * rise
        kit.box("band", 0, 0, z - depth / 2, 2 * half, y - 0.04, depth, skip="sb", big=False)
        kit.box("stone", 0, y - 0.04, z - depth / 2 + 0.015, 2 * half + 0.04, 0.04, depth + 0.03, big=False)
        z -= depth
        top += [(y, z)] if i in (13, 14, 28) else []
    for s in (-1, 1):
        points = [(s * (half - 0.1), y, z) for y, z in top] + [(s * (half - 0.1), TERRACE, STAIR)]
        points[0] = (s * (half - 0.1), rise, points[0][2] - 0.15)
        for a, b in zip(points, points[1:]):
            if a[2] - b[2] > 0.5:
                railing(kit, a, b)
        railing(kit, (s * half, TERRACE, STAIR + 0.05), (s * (EDGE + 0.06), TERRACE, STAIR + 0.05))
    far = END - LENGTH
    kit.floor("stone", -EDGE, EDGE, STAIR + 0.1, far, TERRACE)
    kit.ceiling("plaster", -EDGE, EDGE, STAIR + 0.1, far, SOFFIT)
    kit.box("steel", 0, SOFFIT, STAIR + 0.1, 2 * EDGE, TERRACE - SOFFIT, 0.06, big=False)
    for x in (-4.6, 4.6):
        globe(kit, x, 3.6, STAIR - 2.4, 0.2, 120, top=SOFFIT)


# ---------------------------------------------------------------------------
#  The pavilions
# ---------------------------------------------------------------------------
def pavilion(kit, helper, side, index, zc, staged=True):
    """One era behind two brick arches: a doorway nearest the entrance, then a window."""
    signs = []
    with kit.at(side * FRONT, 0, zc, -side * math.pi / 2):
        near = side  # local x of the end towards the entrance
        for x in (-4.75, 0, 4.75):
            kit.box("brick", x, 0, -0.225, 0.5, SOFFIT, 0.45, skip="tb")
            kit.box("ashlar", x, 0, -0.2, 0.54, 0.5, 0.49, skip="b", big=False)
        for s in (-1, 1):
            a, b = sorted((s * 0.25, s * 4.5))
            door = s == near
            arched_bay(kit, "brick", a, b, 3.15, 0.7, SOFFIT, 0.45, sill=0 if door else 0.5)
            sash(kit, a, b, 0 if door else 0.57, 3.15, 0.7, -0.3, 4, (2.45,),
                 door=(s * 2.375 - 1.0625, s * 2.375 + 1.0625) if door else None)
        for s in (-1, 1):  # the ends of the pavilion, brick outside and plaster inside
            with kit.at(s * 5.0, 0, -4.8, s * math.pi / 2):
                kit.wall("brick", -4.35, 4.35, 0, SOFFIT)
                kit.box("ashlar", 0, 0, 0.01, 8.7, 0.5, 0.02, skip="sb", big=False)
            with kit.at(s * 4.8, 0, -4.8, -s * math.pi / 2):
                kit.wall(f"era{index}", -4.35, 4.35, 0, SOFFIT)
                kit.box("walnut", 0, 0, 0.02, 8.7, 1.1, 0.04, skip="sb", big=False)
        kit.floor("stone", -4.8, 4.8, -0.45, -9.1, 0.004)
        kit.ceiling("plaster", -4.8, 4.8, -0.45, -9.1, SOFFIT - 0.01)
        with kit.at(0, 0, -9.1):
            kit.wall(f"era{index}", -4.8, 4.8, 0, SOFFIT)
            kit.box("walnut", 0, 0, 0.02, 9.6, 1.1, 0.04, skip="sb", big=False)
            kit.box("brass", 0, 1.1, 0.025, 9.6, 0.04, 0.05, skip="s", big=False)
        signs.append({"text": str(index + 1), "pos": kit.place([(-near * 2.4, 2.75, -9.08)])[0],
                      "rotY": -side * math.pi / 2, "height": 1.9, "color": CREAM})
        for x in (-2.4, 2.4):
            globe(kit, x, 3.0, -2.6, 0.2, 150, top=SOFFIT)
            globe(kit, x, 3.0, -6.6, 0.2, 190, top=SOFFIT)
        if staged:  # a few of the era's own machines in the shop window
            others = [key for key in helper.keys(index) if key not in HIGHLIGHTS]
            for x, key in zip((-3.7, -2.3, -0.9), others[2:]):
                x = x if near > 0 else x + 4.6
                kit.box("oak", x, 0.68, -1.75, 1.3, 0.04, 0.85, big=False)
                kit.box("walnut", x - 0.6, 0, -1.75, 0.04, 0.68, 0.75, skip="b", big=False)
                helper.machine(kit, key, x, 0.72, -1.75)
    return signs


def flag(kit, side, index, label, z):
    """An enamel sign hung out over the platform: a numbered disc and the years."""
    x, y = side * (EDGE - 1.3), 3.75
    kit.box("steeldark", x, y - 0.3, z, 2.3, 0.6, 0.14, big=False)
    for dz in (-0.075, 0.075):
        kit.box("brass", x, y - 0.27, z + dz, 2.24, 0.02, 0.012, big=False)
        kit.box("brass", x, y + 0.25, z + dz, 2.24, 0.02, 0.012, big=False)
    for dx in (-0.8, 0.8):
        kit.tube("steel", (x + dx, y + 0.3, z), (x + dx, SOFFIT + 0.2, z), 0.018)
    beam(kit, "steel", (side * EDGE, SOFFIT + 0.2, z), (x - side * 0.95, SOFFIT + 0.2, z), 0.06, 0.1)
    signs = []
    for turn, out in ((0, 1), (math.pi, -1)):
        disc = x - out * 0.84
        kit.tube("amber", (disc, y, z + out * 0.06), (disc, y, z + out * 0.09), 0.21, 28)
        signs.append({"text": str(index + 1), "pos": kit.place([(disc, y, z + out * 0.094)])[0], "rotY": turn,
                      "height": 0.26, "color": "#16211d", "depth": 0.006})
        signs.append({"text": label, "pos": kit.place([(x + out * 0.27, y, z + out * 0.076)])[0], "rotY": turn,
                      "height": 0.27, "color": CREAM, "emit": 1.0, "depth": 0.01})
    return signs


# ---------------------------------------------------------------------------
#  The split-flap board
# ---------------------------------------------------------------------------
def flap_rows(kit, rows, w, h, rng):
    """Cells of two flaps each, facing +z, the first row on top, centred on x = 0 with
    its top at y = 0. A row is a list of (character, colour). Returns the signs."""
    signs = []
    turn = math.atan2(*kit.turn((0, 0, 1))[[0, 2]])
    for r, row in enumerate(rows):
        for c, (char, colour) in enumerate(row):
            x, y = (c - (len(row) - 1) / 2) * w, -(r + 0.5) * h
            wide, leaf = w * 0.9, h * 0.455
            material = f"flap{rng.integers(0, 3)}"
            kit.box(material, x, y - leaf - 0.008, 0.02, wide, leaf, 0.02, skip="s", big=False)
            if char == " " and rng.random() < 0.10:  # caught in mid turn
                fold = rng.uniform(0.5, 1.1)
                tip = (y + 0.008 + leaf * math.cos(fold), 0.03 + leaf * math.sin(fold))
                kit.mesh("flap2", [(x - wide / 2, y + 0.008, 0.03), (x + wide / 2, y + 0.008, 0.03),
                                   (x + wide / 2, *tip), (x - wide / 2, *tip)], [(0, 1, 2, 3)])
            else:
                kit.box(material, x, y + 0.008, 0.02, wide, leaf, 0.02, skip="s", big=False)
            for s in (-1, 1):  # the axle of the flaps
                kit.box("iron", x + s * wide * 0.49, y - 0.03, 0.036, w * 0.05, 0.06, 0.012, big=False)
            if char != " ":
                kit.box("slot", x, y - 0.009, 0.0405, wide * 0.94, 0.018, 0.007, big=False)
                signs.append({"text": char, "pos": kit.place([(x, y, 0.034)])[0], "rotY": turn,
                              "height": h * 0.62, "color": colour, "emit": 0.95, "depth": 0.007})
    return signs


def departures(kit, labels, z):
    """Platforms 1 to 4 on the left and 5 to 8 on the right, as they lie in the hall;
    the back of the board shows them the other way round."""
    w, h, columns = 0.545, 0.93, 23
    top, wide, high = 12.1, columns * w + 0.5, 5 * h + 0.5
    signs = []
    rng = np.random.default_rng(5)
    kit.box("steeldark", 0, top - high, z, wide, high, 0.7, big=False)
    for y in (top - 0.02, top - high - 0.1):
        kit.box("steel", 0, y, z, wide + 0.16, 0.12, 0.9, big=False)
    for s in (-1, 1):
        kit.box("steel", s * wide / 2, top - high, z, 0.14, high, 0.86, big=False)
    for turn, left, right in ((0, 0, 4), (math.pi, 4, 0)):
        with kit.at(0, 0, z, turn):
            with kit.at(0, top - 0.25, 0.352):
                kit.wall("slot", -wide / 2 + 0.07, wide / 2 - 0.07, 0.24 - high, 0.24, 0.0)
                rows = [[(ch, AMBER) for ch in "KERNEL HIVE".center(columns)]]
                for i in range(4):
                    row = []
                    for n in (left + i, right + i):
                        row += [(str(n + 1), AMBER), (" ", CREAM)] + [(ch, CREAM) for ch in labels[n].ljust(9)]
                        row += [(" ", CREAM)] if n == left + i else []
                    rows.append(row)
                signs += flap_rows(kit, rows, w, h, rng)
            # A trough of lamps held out in front of the top edge.
            kit.box("steeldark", 0, top + 0.12, 1.25, wide - 0.6, 0.12, 0.2, big=False)
            kit.box("globe", 0, top + 0.11, 1.25, wide - 0.7, 0.012, 0.14, big=False)
            for x in np.linspace(-wide / 2 + 0.6, wide / 2 - 0.6, 6):
                beam(kit, "steel", (x, top + 0.1, 0.4), (x, top + 0.18, 1.2), 0.04, 0.05)
            kit.area(0, top + 0.09, 1.25, (0, -1, -0.42), wide - 0.8, 0.16, 260, (1, 0.9, 0.75))
    for x in (-5.6, -2.2, 2.2, 5.6):  # hangers up to the inner chord of the arch
        high_end = CENTRE + math.sqrt(11.47 ** 2 - x * x)
        kit.tube("steel", (x, top, z), (x, high_end, z), 0.045, 12)
        kit.tube("steeldark", (x, top + 0.1, z), (x, top + 0.4, z), 0.09, 12, 0.05)
        kit.box("steeldark", x, high_end - 0.14, z, 0.34, 0.2, 0.46, big=False)
    return signs


# ---------------------------------------------------------------------------
#  The highlights
# ---------------------------------------------------------------------------
def wagon(kit, helper, key, x, z):
    """A flat wagon run up to a buffer stop; machine on a table, lamp on a swan neck."""
    deck, gauge = 0.32, 0.55
    with kit.at(x, 0, z):
        kit.floor("band", -0.95, 0.95, 1.95, -2.3, 0.005)  # dark setts between inlaid rails
        for s in (-1, 1):
            kit.box("iron", s * gauge, 0.005, -0.15, 0.2, 0.006, 4.2, skip="b", big=False)
            kit.box("railtop", s * gauge, 0.011, -0.15, 0.065, 0.03, 4.2, skip="b", big=False)
            for wz in (-0.55, 0.45):
                kit.tube("iron", (s * gauge - 0.035, 0.17, wz), (s * gauge + 0.035, 0.17, wz), 0.13, 24)
                kit.tube("iron", (s * gauge - s * 0.055, 0.17, wz), (s * gauge - s * 0.03, 0.17, wz), 0.155, 24)
            kit.box("steel", s * 0.76, 0.15, -0.05, 0.05, 0.13, 1.66, big=False)
        for wz in (-0.55, 0.45):
            kit.tube("iron", (-0.72, 0.17, wz), (0.72, 0.17, wz), 0.03, 10)
        for wz in (-0.86, 0.76):
            kit.box("steel", 0, 0.15, wz, 1.57, 0.13, 0.05, big=False)
        for i in range(11):
            kit.box("walnut", 0, 0.28, -0.05 + (i - 5) * 0.155, 1.72, 0.04, 0.147, big=False)
        # The table: closed on the left, open on the right where some have a cabinet.
        top = deck + 0.72
        kit.box("steeldark", 0, top - 0.045, -0.05, 1.5, 0.045, 0.9, big=False)
        kit.box("brass", 0, top - 0.06, -0.05, 1.46, 0.015, 0.86, big=False)
        kit.box("walnut", -0.7, deck, -0.05, 0.05, 0.66, 0.8, skip="b", big=False)
        for lz in (-0.42, 0.32):
            kit.box("steel", 0.715, deck, lz, 0.035, 0.66, 0.035, skip="b", big=False)
        helper.machine(kit, key, 0, top, -0.05)
        # Buffer stop.
        for s in (-1, 1):
            beam(kit, "steel", (s * gauge, 0, 1.15), (s * gauge, 0.5, 1.15), 0.09, 0.09, (0, 0, 1))
            beam(kit, "steel", (s * gauge, 0.03, 1.7), (s * gauge, 0.42, 1.19), 0.07, 0.07, (1, 0, 0))
            kit.tube("steel", (s * gauge, 0.4, 1.09), (s * gauge, 0.4, 0.93), 0.05, 14)
            kit.tube("railtop", (s * gauge, 0.4, 0.93), (s * gauge, 0.4, 0.9), 0.12, 24)
        kit.box("steel", 0, 0.29, 1.15, 1.5, 0.2, 0.12, big=False)
        kit.box("amber", 0, 0.365, 1.212, 1.5, 0.05, 0.006, skip="s", big=False)
        # Lamp: post at the back corner, neck over the machine, enamel shade.
        post = np.array([-0.8, 0, -0.8])
        kit.tube("steel", post + (0, deck, 0), post + (0, deck + 0.2, 0), 0.05, 14, 0.03)
        kit.tube("steel", post + (0, deck + 0.2, 0), post + (0, 2.55, 0), 0.022, 12)
        neck = [post + (0.4 * (1 - math.cos(t)), 2.55 + 0.42 * math.sin(t), 0.8 * (1 - math.cos(t)))
                for t in np.linspace(0, math.pi, 17)]
        for a, b in zip(neck, neck[1:]):
            kit.tube("steel", a, b, 0.022, 12)
        tip = neck[-1]
        kit.tube("steeldark", tip - (0, 0.16, 0), tip, 0.23, 28, 0.05)
        kit.tube("globe", tip - (0, 0.17, 0), tip - (0, 0.155, 0), 0.19, 28)
        kit.area(*(tip - (0, 0.19, 0)), (0, -1, -0.12), 0.34, 0.34, 75, (1, 0.87, 0.7))


def dusk(kit, sun):
    """A graded sky on a dome with a small hole for the sun to shine through. Returns the
    radiance of the world behind it, which matches the dome around the hole."""
    toward = -np.array(sun[0]) / np.linalg.norm(sun[0])
    rows, columns, low, high = 36, 80, -4, 90

    def shade(row):
        t = min(max(row / (rows - 1), 0), 1) * (len(DUSK) - 1)
        k = min(int(t), len(DUSK) - 2)
        a, b = ([int(DUSK[j][c:c + 2], 16) for c in (1, 3, 5)] for j in (k, k + 1))
        return np.array(a) + (np.array(b) - a) * (t - k)

    def on(row, column):
        up, turn = math.radians(low + row / rows * (high - low)), column * math.tau / columns
        return np.array([math.cos(up) * math.sin(turn), math.sin(up), -math.cos(up) * math.cos(turn)])

    for i in range(rows):
        kit.material(f"sky{i}", "#%02x%02x%02x" % tuple(shade(i).round().astype(int)), emit=GLOW)
        for j in range(columns):
            corners = [on(i, j), on(i, j + 1), on(i + 1, j + 1), on(i + 1, j)]
            if max(c @ toward for c in corners) < math.cos(math.radians(6.5)):
                kit.mesh(f"sky{i}", [c * 440 + (0, 0, -25) for c in corners], [(0, 1, 2, 3)], uv="flat")
    behind = shade((math.degrees(math.asin(toward[1])) - low) / (high - low) * rows - 0.5) / 255
    return tuple(((behind + 0.055) / 1.055) ** 2.4 * GLOW)


def hall(kit, helper, absent=None):
    """The whole hall without its board and highlights. absent: the platform whose
    place the waiting room takes; its side has no pavilions then, and the others no machines."""
    far = END - LENGTH
    labels = [room["label"] for room in helper.rooms]
    kit.floor("stone", -HALF, HALF, END, far)
    for z in ARCHES[:-1]:  # dark bands under the arches, amber lines along the platforms
        kit.floor("band", -EDGE, EDGE, z + 0.25, z - 0.25, 0.004)
    for side in (-1, 1):
        kit.floor("amber", side * 5.9 - 0.05, side * 5.9 + 0.05, ARCHES[1], STAIR, 0.007)
    vault(kit, np.random.default_rng(7))
    signs = []
    for side in (-1, 1):
        side_wall(kit, side, lambda i: 0 if i == 0 else TERRACE)
        terrace(kit, side)
        for i in range(4):
            index = i + (4 if side > 0 else 0)
            zc = ARCHES[2] - 12 * i
            if absent is None or side > 0:
                signs += pavilion(kit, helper, side, index, zc, staged=absent is None)
            signs += flag(kit, side, index, labels[index], zc + 2.4)
    taken = ARCHES[2] - 12 * absent if absent is not None else 99
    for i, z in enumerate(ARCHES):
        gap = i % 2 == 1  # between two pavilions the legs reach the ground
        ground = 0 if gap or i == 0 or i == 10 else TERRACE
        lattice_arch(kit, z, (TERRACE if abs(z - taken) < 7 else ground, ground))
        for side in (-1, 1) if gap else ():
            if side > 0 or abs(z - taken) > 7:
                with kit.at(side * HALF, 0, z, -side * math.pi / 2):
                    kit.wall("brick", -1.05, 1.05, 0, SOFFIT)
                    kit.tube("brass", (0, SOFFIT - 0.06, 2.4), (0, SOFFIT, 2.4), 0.24, 24)
                    kit.tube("globe", (0, SOFFIT - 0.08, 2.4), (0, SOFFIT - 0.055, 2.4), 0.2, 24)
                    kit.area(0, SOFFIT - 0.1, 2.4, (0, -1, 0), 0.4, 0.4, 60, WARM)
    gable(kit, far, 0)
    gable(kit, END, math.pi)
    signs.append({"text": "Kernel Hive", "pos": kit.place([(0, 5.31, END - 0.17)])[0], "rotY": math.pi, "height": 0.26,
                  "color": "#1f3a32"})
    stairs(kit)
    for z in (-15.5, -28, -35):
        for side in (-1, 1):
            with kit.at(side * 4.3, 0, z, -side * math.pi / 2):
                bench(kit, 2.8, back=True)
    return signs


def aula(kit, helper):
    materials(kit)
    signs = hall(kit, helper)
    signs += departures(kit, [room["label"] for room in helper.rooms], ARCHES[4])
    for key, (x, z) in HIGHLIGHTS.items():
        wagon(kit, helper, key, x, z)
    for side in (-1, 1):  # the arrival bay: benches and palms along the walls
        with kit.at(side * 11.3, 0, 2, -side * math.pi / 2):
            bench(kit, 2.8, back=True)
        for z in (-0.1, 4.0):
            with kit.at(side * 9.9, 0, z):
                kit.box("steel", 0, 0, 0, 0.7, 0.55, 0.7, skip="b", big=False)
                kit.box("brass", 0, 0.46, 0, 0.72, 0.03, 0.72, big=False)
            for i, (dx, dz) in enumerate(((-0.16, 0.12), (0.17, 0.08), (0, -0.17))):
                with kit.at(side * 9.9 + dx, 0.27, z + dz, i * 2.1):
                    kit.plant("iron", "leaf", 1.5 + 0.35 * i, 3 + side + i)
    return {
        "views": {"entrance": ((0, 1.6, 3.5), (0, 5.2, -14), 62),
                  "diagonal": ((7.5, 6.7, -35.6), (-3.4, 4.6, -14), 66),
                  "highlight": ((-0.5, 1.6, 1.7), (-2.7, 1.45, -3.9), 54)},
        "signs": signs, "sky": dusk(kit, MORNING), "sun": MORNING, "exposure": -0.3, "screens": 1.4,
    }


# ---------------------------------------------------------------------------
#  The waiting room
# ---------------------------------------------------------------------------
ROOM_W, ROOM_D, ROOM_H = 11.0, 14.0, 4.4


def panelling(kit, x0, x1, h):
    """Oak panels in walnut frames on a wall facing +z."""
    kit.wall("oak", x0, x1, 0, h, 0.012)
    fields = max(1, round((x1 - x0) / 0.95))
    middle, width = (x0 + x1) / 2, x1 - x0
    for y, high, deep in ((0, 0.18, 0.05), (h - 0.12, 0.12, 0.04), (h * 0.62, 0.07, 0.035)):
        kit.box("walnut", middle, y, deep / 2, width, high, deep, skip="s", big=False)
    kit.box("walnut", middle, h, 0.045, width, 0.04, 0.09, skip="s", big=False)
    for i in range(fields + 1):
        x = min(max(x0 + width * i / fields, x0 + 0.05), x1 - 0.05)
        kit.box("walnut", x, 0.18, 0.0165, 0.1, h - 0.3, 0.033, skip="stb", big=False)


def sconce(kit, y):
    """A globe on a brass arm, on a wall facing +z at the origin."""
    kit.tube("brass", (0, y - 0.25, 0), (0, y - 0.25, 0.03), 0.07, 16)
    kit.tube("brass", (0, y - 0.25, 0.02), (0, y - 0.25, 0.24), 0.014)
    globe(kit, 0, y, 0.24, 0.12, 0, post=y - 0.25)
    kit.area(0, y - 0.3, 0.3, (0, -1, 0.1), 0.24, 0.24, 28, WARM)


def desks(kit, helper, keys, pitch, back=0.3):
    """A waiting-room bench grown into a desk: one long top, facing +z, a slatted back."""
    length = len(keys) * pitch
    kit.box("oak", 0, 0.675, 0, length, 0.045, 0.88)
    kit.box("brass", 0, 0.685, 0.443, length, 0.025, 0.006, skip="s", big=False)
    for i, key in enumerate(keys):
        x = (i + 0.5) * pitch - length / 2
        helper.machine(kit, key, x, 0.72, 0.02)
        # The cabinets need x + 0.4 to 0.76 free, so each frame stands left of a machine.
        kit.box("walnut", x - pitch / 2 + 0.03, 0, -0.02, 0.05, 0.675, 0.78, skip="tb", big=False)
    kit.box("walnut", length / 2 - 0.03, 0, -0.02, 0.05, 0.675, 0.78, skip="tb", big=False)
    slats = round(back / 0.085)
    for i in range(slats):
        kit.box("walnut", 0, 0.725 + i * 0.085, -0.425, length, 0.08, 0.025, big=False)
    kit.box("oak", 0, 0.725 + slats * 0.085, -0.425, length, 0.035, 0.06, big=False)


def lit_door(kit, x):
    """A double door with opal panes, on a wall facing +z."""
    with kit.at(x, 0, 0):
        kit.box("walnut", 0, 0, 0.05, 1.9, 2.55, 0.1, skip="sb", big=False)
        for s in (-1, 1):
            kit.box("steel", s * 0.41, 0.02, 0.105, 0.8, 2.36, 0.05, skip="s", big=False)
            for y, h in ((0.95, 0.62), (1.64, 0.62)):
                kit.box("opal", s * 0.41, y, 0.132, 0.56, h, 0.008, skip="s", big=False)
            kit.tube("brass", (s * 0.07, 0.85, 0.17), (s * 0.07, 1.4, 0.17), 0.014, 8)


def jack_arches(kit):
    """Shallow plaster vaults between steel beams two metres apart."""
    half = ROOM_W / 2
    for i in range(round(ROOM_D / 2) + 1):
        z = -2.0 * i
        for y, w, h in ((3.86, 0.22, 0.03), (3.89, 0.05, 0.3), (4.06, 0.22, 0.03)):
            kit.box("steel", 0, y, z, ROOM_W, h, w, big=False)
        for s in (-1, 1):  # stone corbels under the ends
            kit.box("ashlar", s * (half - 0.14), 3.6, z, 0.28, 0.26, 0.34, big=False)
        if i:
            rows = [(z + 1 + math.cos(t) * 1.0, 4.08 + math.sin(t) * 0.26) for t in np.linspace(0, math.pi, 25)]
            kit.strip("plaster", [(-half, y, q) for q, y in rows], [(half, y, q) for q, y in rows], "down")


def room(kit, helper):
    materials(kit)
    kit.material("wall", "#5f8fb3", "room/plaster-albedo.jpg", 2.0)
    kit.material("lightwell", "#cfe0e6", emit=0.55)
    kit.material("opal", "#ffe9c8", emit=1.4)
    half, index = ROOM_W / 2, 2
    # Platform 3 lies on the left of the hall, so the hall is on the right of the room.
    zc = ARCHES[2] - 12 * index
    with kit.at(FRONT + 0.45 + half, 0, -ROOM_D / 2 - zc):
        signs = hall(kit, helper, absent=index)
    kit.floor("stone", -half, half, 0, -ROOM_D, 0.012)
    for s in (-1, 1):
        kit.floor("band", s * 2.75 - 0.12, s * 2.75 + 0.12, 0, -ROOM_D, 0.016)
    jack_arches(kit)
    keys = list(helper.keys(index))
    # Both long walls have the same three arches: windows to the hall, and opal ones to a light well.
    for side in (-1, 1):
        with kit.at(side * half, 0, -ROOM_D / 2, -side * math.pi / 2):
            for a, b in ((-7, -6.2), (-2.6, -1.8), (1.8, 2.6), (6.2, 7)):
                kit.box("wall", (a + b) / 2, 0, -0.225, b - a, ROOM_H, 0.45, skip="tb")
            for x in (-4.4, 0, 4.4):
                arched_bay(kit, "wall", x - 1.8, x + 1.8, 2.3, 1.05, ROOM_H, 0.45, sill=1.25)
                if side > 0:
                    sash(kit, x - 1.8, x + 1.8, 1.32, 2.3, 1.05, -0.3, 6, (2.3,))
                else:
                    sash(kit, x - 1.8, x + 1.8, 1.32, 2.3, 1.05, -0.2, 6, (2.3,))
                    kit.wall("lightwell", x - 1.8, x + 1.8, 1.25, 3.5, -0.3)
            panelling(kit, -7, 7, 1.22)
            for x in (-2.2, 2.2):
                with kit.at(x, 0, 0):
                    sconce(kit, 2.35)
            with kit.at(0, 0, 0.5):
                desks(kit, helper, keys[:6] if side < 0 else keys[6:12], 1.9, back=0.26)
    for row in range(3):
        with kit.at(0, 0, -4.0 - 3.3 * row):
            desks(kit, helper, keys[12 + 3 * row:15 + 3 * row], 1.55)
            with kit.at(0, 0, -0.72, math.pi):
                bench(kit, 4.5)
    # The far wall: the era on a board of its own, a door on either side.
    with kit.at(0, 0, -ROOM_D):
        kit.wall("wall", -half, half, 0, ROOM_H)
        panelling(kit, -2.4, 2.4, 1.6)
        for s in (-1, 1):
            a, b = sorted((s * 4.4, s * half))
            panelling(kit, a, b, 1.6)
            lit_door(kit, s * 3.4)
        kit.box("steeldark", 0, 2.1, 0.1, 5.0, 1.2, 0.2, skip="s", big=False)
        kit.box("steel", 0, 3.3, 0.12, 5.1, 0.05, 0.26, big=False)
        kit.box("steel", 0, 2.05, 0.12, 5.1, 0.05, 0.26, big=False)
        with kit.at(0, 3.15, 0.203):
            kit.wall("slot", -2.45, 2.45, -1.0, 0.1)
            signs += flap_rows(kit, [[(ch, CREAM) for ch in helper.rooms[index]["label"]]], 0.52, 0.9,
                               np.random.default_rng(2))
        kit.box("brass", 0, 3.45, 0.75, 4.6, 0.06, 0.1, big=False)
        for x in (-1.9, 0, 1.9):
            kit.tube("brass", (x, 3.48, 0), (x, 3.48, 0.75), 0.012)
        kit.area(0, 3.44, 0.75, (0, -1, -0.6), 4.5, 0.08, 45, WARM)
    # The wall behind the visitor: an arched door to the passage between two platforms.
    with kit.at(0, 0, 0, math.pi):
        for s in (-1, 1):
            a, b = sorted((s * 1.7, s * half))
            kit.wall("wall", a, b, 0, ROOM_H)
            panelling(kit, a, b, 1.6)
            with kit.at(s * 3.6, 0, 0.36):
                bench(kit, 2.6, back=True)
            with kit.at(s * 3.6, 0, 0):
                sconce(kit, 2.5)
            kit.quad("wall", *((s * 1.7, y, z) for y, z in (
                ((0, 0), (0, -0.4), (2.6, -0.4), (2.6, 0)) if s < 0 else ((0, -0.4), (0, 0), (2.6, 0), (2.6, -0.4)))))
        arched_bay(kit, "wall", -1.7, 1.7, 2.6, 0.9, ROOM_H, 0.4)
        sash(kit, -1.7, 1.7, 0, 2.6, 0.9, -0.25, 4, (1.0, 2.3))
        kit.wall("brick", -3, 3, 0, ROOM_H, -2.4)
        with kit.at(3, 0, -1.4, -math.pi / 2):
            kit.wall("brick", -1.0, 1.0, 0, ROOM_H)
        kit.floor("stone", -3, 3, 0, -2.4, 0.012)
        kit.ceiling("plaster", -3, 3, -0.4, -2.4, ROOM_H)
        globe(kit, 0, 2.9, -1.4, 0.18, 70, top=ROOM_H)
    for z in (-4, -8, -12):
        for x in (-3.3, 0, 3.3) if z > -12 else (-3.3, 3.3):  # none in front of the board
            globe(kit, x, 2.95, z, 0.18, 85, top=3.86)
    return {
        "views": {"entrance": ((0, 1.6, -0.7), (0.2, 1.55, -9), 62),
                  "window": ((-4.3, 1.7, -1.3), (3.2, 1.45, -7.2), 60)},
        "signs": signs, "sky": dusk(kit, AFTERNOON), "sun": AFTERNOON, "exposure": -0.2, "screens": 1.3,
    }
