"""kaari, the arc: one white shell without a straight wall, drawn on by a circuit.

Aula: a pleated concrete shell grows out of the mosaic floor. Lens-shaped slots
swirl up it, one above each era's tunnel, and meet in a round eye. On the floor
a bus of red carpet lanes enters, parts round the sunken pit in 45 degree turns
like tracks on a board and gives every era a lane of its own.
Room: a capsule of the same shell with a hollow in its era's colour for each machine.

Angles run clockwise seen from above: 0 is straight ahead (-z), a quarter turn is
the right hand side (+x). "s" is the distance along a shell's profile, from the
floor up to the crown.
"""

import functools
import math

import numpy as np
from collection import beside

COPPER_EDGE = 0.022
ROWS = 40  # points up each side of an opening
FOOT = 0.004  # walls are lit this far above the floor; cook.py draws them down into it
LANE_Y = 0.012  # the carpet lies this much above the mosaic
UNDER = -0.007  # and a branch this much below the lane that covers its start


# -- curves -------------------------------------------------------------------
def spline(points, count=400):
    """A smooth curve (uniform cubic B-spline) that starts and ends at the end points."""
    p = np.asarray(points, float)
    p = np.concatenate([[p[0]] * 2, p, [p[-1]] * 2])
    t = np.linspace(0, len(p) - 3 - 1e-9, count)
    i = t.astype(int)
    f = (t - i)[:, None]
    return ((1 - f) ** 3 * p[i] + (3 * f**3 - 6 * f**2 + 4) * p[i + 1]
            + (-3 * f**3 + 3 * f**2 + 3 * f + 1) * p[i + 2] + f**3 * p[i + 3]) / 6


def lengths(points):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def dense(line, step=0.5):
    """The same line with a point at least every `step` metres: light kept in the
    vertices needs them, and a long straight has none of its own."""
    run = lengths(line)
    at = np.union1d(run, np.linspace(0, run[-1], math.ceil(run[-1] / step) + 1))
    # No two points a hair apart, for the light of such a sliver comes out black.
    at = np.concatenate([[0.0], at[(at > 0.03) & (at < run[-1] - 0.03)], [run[-1]]])
    at = at[np.concatenate([[True], np.diff(at) > 0.025])]
    at[-1] = run[-1]
    return np.column_stack([np.interp(at, run, line[:, i]) for i in range(line.shape[1])])


def route(corners, radius=1.0):
    """A track in plan (x, z) through the corners, each turn rounded."""
    corners = [np.asarray(c, float) for c in corners]
    line = [corners[0]]
    for a, b, c in zip(corners, corners[1:], corners[2:]):
        into, away = unit(b - a), unit(c - b)
        half = math.acos(np.clip(into @ away, -1, 1)) / 2
        cut = min(radius * math.tan(half), np.linalg.norm(b - a) * 0.49, np.linalg.norm(c - b) * 0.49)
        for t in np.linspace(0, 1, 12):  # a quadratic curve is round enough at 45 degrees
            line.append((1 - t) ** 2 * (b - into * cut) + 2 * t * (1 - t) * b + t * t * (b + away * cut))
    return np.array([*line, corners[-1]])


# -- pieces -------------------------------------------------------------------
def turned(kit, material, profile, x=0.0, z=0.0, start=0.0, end=math.tau, sx=1.0, sz=1.0, sides=96):
    """A profile of (radius, height) turned about the vertical axis at x, z. Written
    upwards on the outside of a solid, or inwards along a floor, it faces outwards."""
    (r, y), (last, top) = profile[-2:]
    if last == 0 and y == top and r > 0.2 and end - start == math.tau:
        disc(kit, material, x, y, z, r * sx, r * sz, sides)
        profile = profile[:-1]
        if len(profile) == 1:
            return
    count = max(3, math.ceil(sides * (end - start) / math.tau) + 1)
    a = np.linspace(start, end, count)
    ring = np.column_stack([np.sin(a) * sx, np.zeros(count), -np.cos(a) * sz])
    rows = np.array([ring * max(r, 1e-3) + (x, y, z) for r, y in profile])
    (r0, y0), (r1, y1) = profile[:2]
    middle = count // 2
    out = ring[middle] * (y1 - y0) + np.array([0, r0 - r1, 0])
    radii, heights = zip(*profile)
    kit.grid(material, rows, tuple(rows[0, middle] + out), plan=np.ptp(heights) < 0.03,
             small=max(radii) < 0.5 or lengths(np.array(profile))[-1] < 0.25)


def disc(kit, material, x, y, z, rx, rz, sides):
    """A flat round top. Its rows run straight across: rings that shrink to a point
    would smear the shadows of what stands on it into rays. Its corners meet those
    of a rim with as many sides, a multiple of four."""
    count = sides // 2 + 1
    a = np.linspace(-math.pi / 2, math.pi / 2, count)
    rows = [np.column_stack([x + np.sin(a) * rx, np.full(count, y), z + np.cos(a) * rz * t])
            for t in np.linspace(1, -1, 17)]
    kit.grid(material, rows, "up", plan=True, sharp=2.5)


def pipe(kit, material, line, r, sides=8):
    """A round bar along a line in space."""
    line = np.asarray(line, float)
    along = np.gradient(line, axis=0)
    if np.linalg.norm(line[0] - line[-1]) < 1e-6:  # a ring: its two ends must not run into each other
        along[[0, -1]] = line[1] - line[-2]
    along = unit(along)
    side = np.cross(along, (0.0, 1.0, 0.0))
    if np.linalg.norm(side, axis=1).min() < 0.05:
        side = np.cross(along, (0.36, 0.0, 0.93))
    side = unit(side)
    up = np.cross(side, along)
    angles = np.linspace(0, math.tau, sides + 1)
    rows = [line + (side * math.cos(a) + up * math.sin(a)) * r for a in angles]
    kit.grid(material, rows, None, small=True, crease=180)  # turned this way round, it faces outwards


def track(kit, line, wide, material="carpet", y=0.0, edge="copper"):
    """A carpet lane along a line in plan; wide is its width at the start and the end,
    or at every point. Copper beads close its two long edges."""
    line = np.asarray(line, float)
    if len(wide) == 2:
        wide = np.interp(lengths(line), (0, lengths(line)[-1]), wide)
    # A branch starts and ends in the dark under something: keep that short.
    line, wide = np.hsplit(dense(np.column_stack([line, wide]), 0.12 if y < 0 or material == "copper" else 0.5), [2])
    along = unit(np.gradient(line, axis=0))
    if np.linalg.norm(line[0] - line[-1]) < 1e-6:  # a loop: its two ends must meet
        along[[0, -1]] = unit(line[1] - line[-2])
    side = np.column_stack([-along[:, 1], along[:, 0]])
    half = wide / 2

    def row(offset, height):
        p = line + side * offset
        return np.column_stack([p[:, 0], np.full(len(p), y + height), p[:, 1]])

    kit.grid(material, [row(-half, LANE_Y), row(half, LANE_Y)], "up", plan=True, small=material == "copper")
    if edge:
        for s in (-1, 1):
            kit.grid(edge, [row(s * (half - 0.004), LANE_Y + 0.004), row(s * (half + COPPER_EDGE), LANE_Y + 0.004),
                            row(s * (half + COPPER_EDGE), 0)], "up", small=True)


def pad(kit, x, z, r, y=0.0, hole=0.0):
    """The round land a track ends in: red, with a copper ring."""
    turned(kit, "copper", [(r + 0.07, y), (r + 0.07, y + 0.022), (r - 0.05, y + 0.022)], x, z)
    turned(kit, "carpet", [(r - 0.045, y + 0.018), (hole, y + 0.018)], x, z)


def via(kit, x, z, r=0.13, y=0.0):
    turned(kit, "copper", [(r, y), (r, y + 0.016), (r * 0.45, y + 0.016)], x, z, sides=20)
    turned(kit, "dark", [(r * 0.45, y + 0.012), (0, y + 0.012)], x, z, sides=20)


def mushroom(kit, material, x, z, y, height=0.72):
    """A table that grows from the floor. The underside is thin at its rim, so that
    a cabinet 0.6 m high fits beside the stem."""
    stem = spline([(0.62, 0), (0.42, 0.005), (0.24, 0.05), (0.17, 0.22), (0.16, 0.42),
                   (0.26, height - 0.13), (0.62, height - 0.075), (0.74, height - 0.05)], 26)
    rim = [(0.76, height - 0.035), (0.765, height - 0.02), (0.755, height - 0.006), (0.735, height), (0, height)]
    turned(kit, material, [(r, y + h) for r, h in [*stem, *rim]], x, z, sz=0.72, sides=56)


# In the entrance hall every machine stands on the same white table. For one with a tower as high as that,
# what is on the table comes without its leads (cut_leads.py) and the tower stands on the carpet beside it.
# In the frame of the tower: the middle of the table, where the card stands, where the leads go into the top,
# and where in the floor those of the tower end.
BY_TABLE = {
    "rhapsody": {
        "table": (-1.03, -0.03), "card": (-1.53, 0.1),
        "holes": [(-0.915, -0.463), (-1.078, -0.465), (-1.148, -0.36), (-0.683, -0.358), (-0.544, -0.362), (-0.65, -0.359)],
        "outlet": (-0.352, -0.47),
    },
}


def by_table(kit, helper, stops, key):
    """The table and the tower beside it, together in the middle of their land."""
    station = helper.by_key[key]["id"]
    own = BY_TABLE[station]
    (tx, tz), (cx, cz) = own["table"], own["card"]
    x, z = -((tx - 0.765) + helper.floor[station][1][0]) / 2, -tz
    helper.machine(kit, key, x, 0.0, z)
    helper.cards[key] = ((cx, 1.44, cz), 0.2)
    with kit.at(x, 0, z):
        mushroom(kit, "white", tx, tz, 0)
        for a, b in own["holes"]:
            turned(kit, "dark", [(0.015, 0.72), (0.015, 0.723), (0.01, 0.7255), (0, 0.7255)], a, b, sides=20)
        turned(kit, "copper", [(0.045, 0), (0.045, 0.014), (0.036, 0.024), (0.014, 0.028), (0, 0.028)], *own["outlet"], sides=28)
        stand, look = kit.place([(-x - 0.06, 0, 1.95), (-x - 0.06, 0.62, 0)])  # before the middle of the two
        facing = kit.turn((0, 0, 1))
    stops.append({"key": key, "stand": [stand[0], stand[2]], "yaw": math.atan2(facing[0], facing[2]), "look": look.tolist()})


def arc_lamp(kit, x, z, y, side, watts):
    """A bowed stalk from behind the machine to a shade over its front. It leaves
    1.2 m free around and above the machine, which can open up into its parts."""
    foot, head = (x - side * 0.12, z - 1.24), (x + side * 0.05, z + 0.55)
    line = spline([(foot[0], y, foot[1]), (foot[0], y + 1.4, foot[1]), (foot[0], y + 2.6, foot[1]),
                   ((foot[0] + head[0]) / 2, y + 3.3, (foot[1] + head[1]) / 2),
                   (head[0], y + 3.05, head[1]), (head[0], y + 2.72, head[1])], 40)
    pipe(kit, "copper", line, 0.026)
    turned(kit, "copper", [(0.11, y), (0.11, y + 0.03), (0.02, y + 0.05)], *foot, sides=24)
    with kit.at(head[0], y + 2.6, head[1]):
        turned(kit, "shade", [(0.33, 0), (0.32, 0.05), (0.24, 0.12), (0.12, 0.16), (0.02, 0.17)], sides=32)
        turned(kit, "lamp", [(0.0, 0.012), (0.315, 0.012)], sides=32)
        kit.area(0, -0.02, 0, (0, -1, -0.12), 0.42, 0.42, watts, (1, 0.86, 0.68), 95)


# -- the shell ----------------------------------------------------------------
class Opening:
    """A hole centred on a seam, from s0 to s1. half(s) is half its width in metres."""

    def __init__(self, s0, s1, half):
        self.s0, self.s1, self.half = s0, s1, half

    def levels(self, count):
        """Close together at the ends, where the outline turns."""
        return self.s0 + (self.s1 - self.s0) * (1 - np.cos(np.linspace(0, math.pi, count))) / 2


class Shell:
    """A profile (radius, height) led round the plan. The seams are lines from floor
    to crown; the surface swells inwards between them and may only open along them."""

    def __init__(self, profile, seams, plan, twist, swell, turn=2.5, step=0.6):
        """Neighbouring rows of points turn at most `turn` degrees and lie `step` metres apart."""
        self.turn, self.step = turn, step
        curve = spline(profile)
        self.s = lengths(curve)
        self.r, self.y = curve.T
        along = unit(np.gradient(curve, self.s, axis=0))
        self.inward = np.column_stack([-along[:, 1], along[:, 0]])
        self.lean = np.unwrap(np.arctan2(along[:, 1], along[:, 0]))
        self.length = self.s[-1]
        self.seams, self.plan, self.twist, self.swell = seams, plan, twist, swell
        self.openings = [[] for _ in seams]

    def height(self, s):
        return np.interp(s, self.s, self.y)

    def reach(self, y):
        """The s where the profile first reaches height y."""
        return float(np.interp(y, np.maximum.accumulate(self.y) + self.s * 1e-9, self.s))

    def seam(self, k, s):
        """Angle of a seam at s; the last one is followed by the first."""
        n = len(self.seams)
        return self.seams[k % n] + math.tau * (k // n) + self.twist(s / self.length)

    def point(self, k, angle, s, off=0.0):
        """On the surface between seams k and k + 1; off moves it into the room."""
        angle, s = np.broadcast_arrays(np.asarray(angle, float), np.asarray(s, float))
        a, b = self.seam(k, s), self.seam(k + 1, s)
        share = np.clip((angle - a) / (b - a), 0, 1)
        lift = self.swell(s / self.length) * np.sin(math.pi * share) ** 2 + off
        r = np.interp(s, self.s, self.r)
        r = r + lift * np.interp(s, self.s, self.inward[:, 0])
        y = self.height(s) + lift * np.interp(s, self.s, self.inward[:, 1])
        return self.plan(angle, r, np.maximum(y, FOOT))

    def doorway(self, k):
        """Half the opening at floor level, as an angle; far away if there is none."""
        doors = [hole for hole in self.openings[k % len(self.seams)] if hole.s0 == 0]
        return doors[0].half(np.array(0.0)) / self.r[0] if doors else -math.tau

    def gap(self, k, s):
        """Half the opening on seam k at s, as an angle."""
        wide = np.zeros(np.shape(s))
        for hole in self.openings[k % len(self.seams)]:
            inside = (s >= hole.s0) & (s <= hole.s1)
            wide = np.where(inside, hole.half(np.clip(s, hole.s0, hole.s1)), wide)
        return wide / np.interp(s, self.s, self.r)

    @functools.cached_property
    def rows(self):
        """Where the surface has its points, as distances up it: closer together where
        it bends. The rims of the holes use the same ones, or slits would open there."""
        cost = np.abs(np.gradient(self.lean, self.s)) / math.radians(self.turn) + 1 / self.step
        cost = np.concatenate([[0], np.cumsum((cost[1:] + cost[:-1]) / 2 * np.diff(self.s))])
        rows = np.interp(np.linspace(0, cost[-1], math.ceil(cost[-1]) + 1), cost, self.s)
        # The holes come first, and where a hole turns sharply its rows go before those
        # of the others: rows a hair apart make slivers the light cannot be baked on.
        own = {}
        for hole in (hole for holes in self.openings for hole in holes):
            levels = hole.levels(ROWS)
            levels[1:-1] = levels[1:-1].round(5)  # the ends stay exact, or a slit goes on past them
            apart = np.minimum(np.diff(levels, prepend=-9), np.diff(levels, append=1e9))
            apart[[0, -1]] = 0
            for level, room in zip(levels, apart):
                own[level] = min(room, own.get(level, 9))
        kept = []
        for level, room in [*sorted(own.items(), key=lambda pair: (pair[1], pair[0])), *((row, 0.12) for row in rows)]:
            if all(abs(level - other) > 0.6 * room for other in kept):
                kept.append(level)
        return np.sort(np.array(kept))

    def rim_rows(self, hole):
        """Those of the rows between a hole's ends that its rim has points on."""
        s = self.rows[(self.rows > hole.s0 - 2e-5) & (self.rows < hole.s1 + 2e-5)].clip(hole.s0, hole.s1)
        # Rows that end another hole can lie a hair from the next one, which the rim leaves out.
        own = hole.levels(ROWS)
        room = np.interp(s, own, np.gradient(own))
        keep = [0]
        for i in range(1, len(s) - 1):
            if np.abs(own - s[i]).min() < 2e-5 or s[i] - s[keep[-1]] > 0.5 * room[i]:
                keep.append(i)
        return s[[*keep, len(s) - 1]]

    def beside_hole(self, k, side, s, point):
        """The shell's point at s beside the hole on seam k. Where the rim has no point
        of its own it runs straight on, and so must the shell, or a slit opens."""
        for hole in self.openings[k % len(self.seams)]:
            if not hole.s0 < s < hole.s1:
                continue
            rim = self.rim_rows(hole)
            i = int(np.searchsorted(rim, s))
            if min(abs(rim[i] - s), abs(rim[i - 1] - s)) < 1e-9:
                return point
            ends = rim[i - 1:i + 1]
            gap = hole.half(ends) / np.interp(ends, self.s, self.r)
            low, high = self.point(k if side > 0 else k - 1, self.seam(k, ends) + side * gap, ends)
            return low + (high - low) * (s - ends[0]) / (ends[1] - ends[0])
        return point

    def draw(self, kit, material, columns=25, bays=4):
        """Bands round the shell, cut after so many bays: the longest piece sets how
        fine the light of all the others can be."""
        rows = self.rows
        n = len(self.seams)

        def open_at(s0, s1):  # a hole that ends between two rows still shows on one of them
            return tuple(max(self.gap(k, np.array(s0)), self.gap(k, np.array(s1))) > 1e-5 for k in range(n))

        # Bands with the same holes and the same material make one piece, up to 5 m high.
        pieces = []
        for s0, s1 in zip(rows, rows[1:]):
            kind = open_at(s0, s1)
            if pieces and pieces[-1][0] == kind and s1 - pieces[-1][1][0] < 5:
                pieces[-1][1].append(s1)
            else:
                pieces.append((kind, [s0, s1]))
        share = np.linspace(0, 1, columns)
        for open_, levels in pieces:
            first = open_.index(True) if any(open_) else 0
            start = first
            for k in range(first, first + n):
                if not (open_[(k + 1) % n] or k == first + n - 1 or k + 1 - start == bays):
                    continue
                grid = []
                for s in levels:
                    row = []
                    for bay in range(start, k + 1):
                        a = self.seam(bay, s) + self.gap(bay, np.array(s))
                        b = self.seam(bay + 1, s) - self.gap(bay + 1, np.array(s))
                        row.append(self.point(bay, a + (b - a) * share, s)[1 if row else 0:])
                    row = np.concatenate(row)
                    row[0] = self.beside_hole(start, 1, s, row[0])
                    row[-1] = self.beside_hole(k + 1, -1, s, row[-1])
                    grid.append(row)
                grid = np.array(grid)
                middle = grid.shape[1] // 2
                # The lowest rows may lie on one another at the foot, so the way up is the whole piece.
                across = np.cross(grid[0, middle] - grid[0, middle - 1], grid[-1, middle] - grid[0, middle])
                inwards = np.array([0, 3.0, 0]) - grid[0, middle]  # any point well inside will do
                kit.grid(material, grid, tuple(grid[0, middle] + unit(across if across @ inwards > 0 else -across)),
                         crease=180)
                start = k + 1

    def outline(self, k, hole):
        """Both edges of a hole as one line, up the left side and down the right,
        with the outward direction of the shell at each point."""
        s = self.rim_rows(hole)
        gap = hole.half(s) / np.interp(s, self.s, self.r)
        left = self.point(k - 1, self.seam(k, s) - gap, s)
        right = self.point(k, self.seam(k, s) + gap, s)
        out = self.point(k, self.seam(k, s), s, -1.0) - self.point(k, self.seam(k, s), s)
        return (np.concatenate([left, right[-2::-1]]), np.concatenate([out, out[-2::-1]]),
                np.concatenate([hole.half(s), hole.half(s)[-2::-1]]))


def reveal(kit, material, edge, out, round_, depth):
    """The thick rounded rim of a hole: rolls off the shell, then runs outwards.
    Returns its far end. round_ is the radius of the roll at each point."""
    along = unit(np.gradient(edge, axis=0))
    into = unit(np.cross(out, along))
    middle = len(edge) // 4
    if into[middle] @ (edge[-1 - middle] - edge[middle]) < 0:
        into = -into
    round_ = np.broadcast_to(round_, len(edge))[:, None]
    rows = [edge + into * round_ * math.sin(a) + out * round_ * (1 - math.cos(a))
            for a in np.linspace(0, math.pi / 2, 9)]
    rows.append(edge + into * round_ + out * np.broadcast_to(depth, len(edge))[:, None])
    across = unit(np.cross(edge[middle] - edge[middle - 1], rows[1][middle] - edge[middle]))
    # The way it faces is told by its side: at the middle, the tip of a slot, it has no area.
    faces = rows if across @ (into[middle] - out[middle]) > 0 else [row[::-1] for row in rows]
    kit.grid(material, faces, None, crease=180)
    return rows[-1]


def tube_between(kit, material, a, b):
    """The wall of a tunnel between two outlines, seen from inside."""
    m = len(a) // 2
    kit.strip(material, a, b, tuple(a[m] - (0, 1, 0)))


# -- the aula -----------------------------------------------------------------
ERAS = ["1959–1979", "1980–1983", "1984–1989", "1990–1994", "1995–1999", "2000s", "2010s", "2020s"]
ERA_COLORS = ["#c8641f", "#a83232", "#1f6f94", "#2b7a68", "#5d5a92", "#3d6f9e", "#a8782f", "#4b5560"]
STEP = math.radians(22.4)  # from one tunnel to the next
ERA_ANGLES = [(i - 3.5) * STEP for i in range(8)]
PIT = (0.0, -0.6)  # its centre, x and z
PIT_R = 4.6
DOOR_HALF, DOOR_HIGH, DOOR_ROUND = 1.0, 2.2, 2.6  # its corners stay inside the arch of the tunnels
WALL = 0.15  # half of the wall between a tunnel and its room
TUNNEL_END = 25.5  # from the middle of the aula
FLOOR_R = 20.4  # the round mosaic, about the pit
EYE = 1.6  # a visitor's eyes


def materials(kit):
    kit.material("shell", "#e9e7e1")  # plain: a texture would start anew on each narrow band
    kit.material("cove", "#e6e2d9")
    kit.material("mosaic", "#e6e0d4", "room/tile-albedo.jpg", 0.26)
    kit.material("plaza", "#a9a59d", "room/tile-albedo.jpg", 3.0, fine=0.2)
    kit.material("carpet", "#94131a", "room/carpet-albedo.jpg", 1.2)
    kit.material("seat", "#a3161c", "room/carpet-albedo.jpg", 0.7)
    kit.material("copper", "#b8703c", gloss=0.3)
    kit.material("dark", "#2a2320", fine=0.3)
    kit.material("putty", "#77766c", fine=0.05)
    kit.material("leaf", "#5f7a45", fine=0.3)
    kit.material("bark", "#5a4636")
    kit.material("shade", "#ece7dd")
    kit.material("white", "#ece7dd", gloss=0.04)
    kit.material("lamp", "#ffe3bd", emit=9.0)
    kit.material("glass", "#dfeaf0", gloss=0.06, alpha=0.06, fine=0.05)


def radial(angle):
    return np.array([math.sin(angle), 0.0, -math.cos(angle)])


def aula_shell():
    profile = [(18.1, 0.0), (18.1, 0.5), (18.1, 1.4), (18.15, 4.6), (18.0, 8.2),
               (16.6, 12.0), (13.0, 14.9), (8.0, 16.3), (4.5, 16.7), (2.3, 16.75)]

    def plan(angle, r, y):
        """A little wider than long; the crown leans away from the entrance."""
        back = 2.0 * np.clip(y / 16.7, 0, 1) ** 2
        return np.stack([np.sin(angle) * r * 1.02, y, -np.cos(angle) * r * 0.98 - back], axis=-1)

    seams = ERA_ANGLES + [math.radians(a) for a in (101, 124, 147, 180, 213, 236, 259)]
    shell = Shell(profile, seams, plan,
                  twist=lambda t: 0.62 * np.clip((t - 0.25) / 0.75, 0, 1) ** 1.6,
                  swell=lambda t: 2.4 * np.sin(math.pi * np.clip(t, 0, 1)) ** 1.4)

    def arch(wide, high):
        top = shell.reach(high)
        return Opening(0.0, top, lambda s: wide * np.sqrt(np.clip(1 - (shell.height(s) / high) ** 2.8, 0, 1)))

    def lens(low, high, wide):
        return Opening(low, high, lambda s: wide * np.sin(math.pi * np.clip((s - low) / (high - low), 0, 1)) ** 1.15)

    door, entrance, alcove = arch(1.75, 3.7), arch(4.6, 5.6), arch(1.9, 2.7)
    slot, over = lens(shell.reach(7.0), shell.length - 1.3, 1.15), lens(shell.reach(8.0), shell.length - 1.3, 1.15)
    shell.openings = [[door, slot] for _ in ERAS] + [[alcove, slot]] * 3 + [[entrance, over]] + [[alcove, slot]] * 3
    return shell


def skylight(kit, shell, k, hole, roll=0.22, deep=1.0, bar=0.025, glazing="glass", apart=1.05):
    edge, out, half = shell.outline(k, hole)
    # As deep as it is wide, or its narrow ends would be black clefts.
    depth = np.clip(half * 1.6, 0.03, deep)
    far = reveal(kit, "shell", edge, out, np.minimum(np.minimum(roll, half * 0.6), depth * 0.6), depth)
    n = len(edge) // 2
    pane = far - out * (depth * 0.25)[:, None]
    left, right = pane[:n + 1], pane[n:][::-1]
    kit.strip(glazing, left, right, (0, 0, 0))
    # The pane sits deep in the slot in a copper frame, held by bars `apart` metres apart.
    # Clear of the wall: points of it inside would be black and darken their neighbours.
    line, sides = pane, 8 if bar > 0.02 else 5
    across = np.concatenate([right, left[-2::-1]]) - line
    wide = np.linalg.norm(across, axis=1, keepdims=True)
    pipe(kit, "copper", dense(line + across / np.maximum(wide, 1e-6) * np.minimum(wide * 0.45, bar * 1.15), 0.4), bar, sides)
    run = lengths((left + right) / 2)
    for at in np.arange(0.95 * apart, run[-1] - 0.75 * apart, apart):
        a, b = (np.array([np.interp(at, run, side[:, i]) for i in range(3)]) for side in (left, right))
        pipe(kit, "copper", dense(np.array([a, b]), 0.2), bar * 0.8, sides)


def doorway(kit, end, out, colour, glow):
    """Closes a tunnel's end with a wall that has an open doorway in it. The room and
    the aula meet in the middle of the wall. `glow` stands in for the light of the
    other side while this side is baked: nobody sees it."""
    side = unit(end[-1] - end[0])
    foot = (end[0] + end[-1]) / 2
    x, y = (end - foot) @ side, end[:, 1]
    grow = (np.abs(x / DOOR_HALF) ** DOOR_ROUND + np.abs(y / DOOR_HIGH) ** DOOR_ROUND) ** (-1 / DOOR_ROUND)
    hole = foot + side * (x * grow)[:, None] + np.column_stack([0 * y, y * grow, 0 * y])
    m = len(end) // 2
    kit.strip(colour, end, hole, tuple(end[m] - out))
    kit.strip("white", hole, hole + out * WALL, tuple(foot + (0, 1, 0)))
    pipe(kit, "copper", hole - out * 0.01, 0.035)
    a, b = foot - side * DOOR_HALF + out * WALL * 1.1, foot + side * DOOR_HALF + out * WALL * 1.1
    up = np.array([0, DOOR_HIGH, 0])
    kit.glow.append((kit.place([a, b, b + up, a + up]), *glow))


def entrance_stop(z):
    """The first stop of every hall: the whole of it, seen from just inside."""
    return {"key": "entrance", "stand": [0.0, z], "yaw": 0.0, "look": [0.0, EYE, 0.0]}


TALL = ("win2000", "hpuxvue", "sunos414", "indyr4400", "solaris")  # one looks up a little more at these


# Metres to the right: a machine whose parts need room when it comes apart, or whose
# screen and keyboard all stand on one side of it. One looks from the middle all the same.
ASIDE = {"fmtowns": -0.12, "beos": -0.24, "xserve": -0.1, "xserve2008": -0.1, "win2000": -0.1, "proliant380": -0.1}
# How far forward the card stands of one so wide and deep that it would hide half of it.
CARD_FRONT = {"copland": 0.3, "xserve": 0.26, "xserve2008": 0.26, "win2000": 0.26, "proliant380": 0.2}

# Machines whose leads end in a plug that lies on the table: no hole for those.
PLUGS = {"armeval"}


# Metres on the left of a machine for its paper guide, where the rest of the table is full.
PAPERS = {"atarist": 0.2}


def taken(helper, key):
    """The width of a machine with what stands beside it on its table."""
    station = helper.by_key[key]["id"]
    if partner(helper, key):
        return SHARED
    return helper.boxes[station][1][0] - helper.boxes[station][0][0] + PAPERS.get(station, 0.0) if station in ON_TABLE and station in helper.boxes else 0.0


# Two machines at one table, with a card at either end: station -> (the other, metres to the right
# of the middle for both, and the lead between them, from the one's plug to behind the other).
SHARES = {"palmos": ("palmpc", 0.345, -0.175,
                     [(0.047, 0.068), (0.03, 0.088), (-0.005, 0.107), (-0.05, 0.108), (-0.085, 0.085), (-0.1, 0.04),
                      (-0.105, -0.04), (-0.11, -0.13), (-0.135, -0.23), (-0.2, -0.31), (-0.29, -0.35), (-0.4, -0.355)])}
SHARED = 1.45


def partner(helper, key):
    """The key of the machine that stands at the same table, if both are here."""
    other = SHARES.get(helper.by_key[key]["id"], (None,))[0]
    return next((k for k in helper.keys(helper.by_key[key]["room"]) if helper.by_key[k]["id"] == other), None)


def shared(kit, helper, stops, key, x, z):
    """Two machines at one table 0.72 m high, and the two places to look at them from."""
    _, right, left, lead = SHARES[helper.by_key[key]["id"]]
    other = partner(helper, key)
    for one, at, card, turn, away, high in ((key, right, 0.25, 0.0, 1.2, 0.06), (other, left, -0.42, 0.7, 1.2, 0.16)):
        helper.cards[one] = ((card, 0.72, 0.0), turn)
        helper.machine(kit, one, x + at, 0.72, z, 0.0)
        with kit.at(x + at, 0, z):
            stand, look = kit.place([(0, 0, away), (0, 0.72 + high, 0)])
            facing = kit.turn((0, 0, 1))
        stops.append({"key": one, "stand": [stand[0], stand[2]], "yaw": math.atan2(facing[0], facing[2]),
                      "look": look.tolist()})
    points = np.array(lead)
    t = np.linspace(0, len(points) - 1, 8 * (len(points) - 1) + 1)
    line = np.column_stack([np.interp(t, range(len(points)), points[:, i]) for i in (0, 1)])
    for _ in range(12):  # no corners
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    height = 0.7228 + 0.004 * np.clip(1 - np.arange(len(line)) / 8, 0, 1)
    with kit.at(x + right, 0, z):
        pipe(kit, "putty", np.column_stack([line[:, 0], height, line[:, 1]]), 0.0024)
        plug = unit(line[4] - line[0])
        with kit.at(*np.insert(line[0], 1, 0.0), math.atan2(plug[0], plug[1])):
            kit.box("putty", 0, 0.7275, 0.012, 0.031, 0.013, 0.03, big=False)


def exhibit(kit, helper, stops, key, x, z, turn=0.0, away=1.25, wall=None):
    """A machine on a top 0.72 m high, and the place to look at it from. wall: the z of one behind it."""
    station = helper.by_key[key]["id"]
    if partner(helper, key):
        shared(kit, helper, stops, key, x, z)
        return
    ends = helper.ends.get(station, [])
    aside = ASIDE.get(station, 0.0)
    middle, eye = -aside, -aside
    if taken(helper, key) > 0.8:  # both in the middle, but for the card on their right
        (x0, _, _), (x1, _, _) = helper.boxes[station]
        x0 -= PAPERS.get(station, 0.0)
        aside = -(x0 + x1) / 2 - 0.09
        middle, eye = 0.0, -aside / 2  # the machine itself is looked at, so that a narrow screen has it in sight
        helper.cards[key] = ((x1 + 0.12, 0.72, 0.16), 0.0)
    elif station in CARD_FRONT:
        helper.cards[key] = ((helper.boxes[station][1][0] + 0.16, 0.72, CARD_FRONT[station]), 0.2)
    x += aside
    if wall is not None and ends:  # its leads must come down before the wall behind, if there is room in front
        z += max(0.0, min(wall + 0.07 - z - min(b for _, b in ends), 0.42 - z - helper.boxes[station][1][2]))
    helper.machine(kit, key, x, 0.72, z, turn)
    with kit.at(x, 0, z, turn):
        for a, b in ends:
            if station not in PLUGS and (wall is None or z + b > wall + 0.03):
                turned(kit, "dark", [(0.031, 0.72), (0.031, 0.727), (0.024, 0.733), (0.012, 0.736), (0, 0.736)], a, b,
                       sides=28)
        stand, look = kit.place([(eye, 0, away + STEP_BACK.get(station, 0.0)), (middle, 0.72 + (0.2 if key in TALL else 0.12), 0)])
        facing = kit.turn((0, 0, 1))
    stops.append({"key": key, "stand": [stand[0], stand[2]], "yaw": math.atan2(facing[0], facing[2]),
                  "look": look.tolist()})


def tunnel(kit, shell, k, hole, signs):
    """A lane's way out of the aula: a white tube that ends in its era's colour."""
    edge, _, _ = shell.outline(k, hole)
    angle = shell.seams[k]
    out = radial(angle)
    far = reveal(kit, "shell", edge, np.tile(out, (len(edge), 1)), 0.38, 0.6)

    # The hall is not quite round, so the mouth lies a little beside the line from its
    # middle on which the room stands: the tube slants over to it.
    aside = np.array([math.cos(angle), 0.0, math.sin(angle)])
    slant = aside * ((far[0] + far[-1]) @ aside / 2)

    def section(distance):
        return far + out * (distance - far @ out)[:, None] - slant

    colour = kit.material(f"era{k}", ERA_COLORS[k])
    for material, a, b in (("shell", None, 20.4), ("copper", 20.4, 20.48), (colour, 20.48, TUNNEL_END)):
        tube_between(kit, material, far if a is None else section(a), section(b))
    doorway(kit, section(TUNNEL_END), out, colour, ((1.0, 0.93, 0.84), 1.1))
    # The mosaic runs on to the middle of the wall from the very points where the round floor ends.
    around = np.linspace(0, math.tau, 129)
    rim = np.column_stack([np.sin(around) * FLOOR_R + PIT[0], 0 * around, PIT[1] - np.cos(around) * FLOOR_R])
    near = rim[(np.abs(rim @ aside) < 2.6) & (rim @ out > 0)]
    near = near[np.argsort(near @ aside)]
    kit.strip("mosaic", near, near + out * (TUNNEL_END + WALL - near @ out)[:, None], "up")
    # A round ceiling lamp lights the coloured end.
    lamp = out * 23.0
    turned(kit, "lamp", [(0.0, 3.12), (0.42, 3.12)], lamp[0], lamp[2], sides=28)
    turned(kit, "white", [(0.42, 3.1), (0.47, 3.1), (0.47, 3.6)], lamp[0], lamp[2], sides=28)
    kit.area(lamp[0], 3.08, lamp[2], (0, -1, 0), 0.7, 0.7, 170, (1, 0.88, 0.72))
    # The year stands on a lens-shaped ledge over the mouth.
    wall = shell.point(k, shell.seam(k, shell.reach(4.5)), shell.reach(4.5))
    ledge(kit, wall, angle, 4.35, 2.7, 1.25)
    signs.append({"text": ERAS[k], "pos": tuple(wall - out * 0.95 + (0, 0.26, 0)), "rotY": -angle,
                  "height": 0.78, "color": "#8c1016", "depth": 0.1})


def ledge(kit, wall, angle, y, half, deep, watts=None, back=1.2, thick=1.0):
    """A blade out of the shell, rounded in plan. It reaches `back` behind the wall's
    middle, so that both its ends run into the wall however that bends away."""
    t = np.linspace(-math.pi / 2, math.pi / 2, 81)
    x = half * np.sign(t) * np.abs(np.sin(t)) ** 0.8
    z = (deep + back) * np.cos(t).clip(0) ** 0.8 - back
    with kit.at(wall[0], y, wall[2], -angle):
        def row(shrink, h):
            return np.column_stack([x * (1 - shrink / half), np.full(len(t), h * thick), z - shrink])

        nose = [(0.04, 0.0), (0.02, -0.004), (0.006, -0.017), (0.0, -0.038), (0.002, -0.062), (0.012, -0.086),
                (0.035, -0.11), (0.08, -0.13), (0.3, -0.17)]
        top, foot = row(*nose[0]), row(*nose[-1])
        kit.strip("shell", top, top * (1, 1, 0) - (0, 0, back), "up")
        kit.grid("shell", [row(*n) for n in nose], (0, -0.2, 9), crease=180)
        kit.strip("shell", foot, foot * (1, 1, 0) - (0, 0.35 * thick, back), "down")
        # A hidden line of light behind the letters washes the wall.
        kit.area(0, 0.06, deep * 0.35, (0, 1, -0.55), half * 1.5, 0.08, watts or half * 45, (1, 0.86, 0.7))


def alcove(kit, shell, k, hole):
    """A seat for a tired visitor, hollowed out of the wall."""
    edge, _, _ = shell.outline(k, hole)
    angle = shell.seams[k]
    out = radial(angle)
    far = reveal(kit, "shell", edge, np.tile(out, (len(edge), 1)), 0.38, 0.5)
    end = far + out * (19.3 - far @ out)[:, None]
    tube_between(kit, "shell", far, end)
    n = len(end) // 2
    kit.strip("shell", end[:n + 1], end[n:][::-1], tuple(end[n // 2] - out))
    with kit.at(*(out * 18.85), -angle):
        kit.box("cove", 0, 0, 0, 2.98, 0.36, 0.86, skip="b")
        for s in (-1, 1):
            kit.slab("seat", 1.44, 0.12, 0.84, r=0.08, bevel=0.03, x=s * 0.735, y=0.362, z=0.03)
        kit.box("lamp", 0, 0.02, 0.436, 2.6, 0.02, 0.008, skip="n", big=False)
        turned(kit, "lamp", [(0, 2.245), (0.15, 2.245)], 0, -0.02, sides=32)
        turned(kit, "copper", [(0.15, 2.24), (0.175, 2.24), (0.18, 2.4)], 0, -0.02, sides=32)
        kit.area(0, 2.22, -0.02, (0, -1, 0), 0.26, 0.26, 35, (1, 0.84, 0.64))


def entrance(kit, shell, k, hole):
    """Behind the visitor: a wide low arch, glazed, with two pairs of doors."""
    edge, _, _ = shell.outline(k, hole)
    out = radial(shell.seams[k])
    far = reveal(kit, "shell", edge, np.tile(out, (len(edge), 1)), 0.45, 0.8)
    end = far + out * (19.6 - far @ out)[:, None]
    tube_between(kit, "shell", far, end)
    outside = end + out * 1.4
    tube_between(kit, "shell", end, outside)
    pipe(kit, "copper", end, 0.05)
    n = len(end) // 2
    kit.strip("glass", end[:n + 1], end[n:][::-1], (0, 1, 0))
    left = end[:n + 1]
    for x in (-3.2, -2.1, -1.05, 0.0, 1.05, 2.1, 3.2):
        order = np.argsort(np.abs(left[:, 0]))
        top = float(np.interp(abs(x), np.abs(left[:, 0])[order], left[:, 1][order]))
        kit.box("copper", x, 0, 19.6, 0.06, top, 0.1, skip="tb", big=False)
    kit.box("copper", 0, 2.4, 19.6, 7.9, 0.08, 0.12, big=False)
    for x in (-1.2, -0.9, 0.9, 1.2):
        kit.tube("copper", (x, 0.85, 19.45), (x, 1.55, 19.45), 0.02)


def forecourt(kit):
    """What the entrance looks out on: paving, a low white wall and trees in tubs.
    Only on that side, the rooms stand on the others."""
    a, b = math.radians(136), math.radians(224)
    turned(kit, "plaza", [(46, -0.004), (32, -0.004), (20.3, -0.004)], 0, 0, a, b, sides=128)
    turned(kit, "white", [(46.6, 0), (46.6, 0.9), (46, 0.9), (46, 0)][::-1], 0, 0, a, b, sides=128)
    turned(kit, "leaf", [(46.7, 0), (46.7, 1.9), (48, 2.2)][::-1], 0, 0, a, b, sides=128)
    for degrees, r, size in ((153, 33, 1.5), (163, 40, 1.8), (171, 35, 1.4), (189, 38, 1.7), (198, 32, 1.4), (207, 40, 1.6)):
        x, _, z = radial(math.radians(degrees)) * r
        turned(kit, "white", [(0.7, 0), (0.85, 0.55), (0.78, 0.55), (0.76, 0.48)], x, z, sides=28)
        turned(kit, "dark", [(0.77, 0.48), (0, 0.5)], x, z, sides=28)
        kit.tube("bark", (x, 0.48, z), (x + 0.1, 2.6, z), 0.09, 9, 0.06)
        for dx, dy, dz, share in ((0, 3.3, 0, 1), (0.7, 2.9, 0.3, 0.7), (-0.6, 3.0, -0.3, 0.75), (0.1, 4.0, 0.2, 0.7)):
            kit.ball("leaf", x + dx * size / 1.5, dy + size / 3, z + dz, size * share * 0.72, 9, 16, 0.9)


def climb(kit, shell, k):
    """Copper tracks that leave the floor, run up a pier and end in lands, jogging
    sideways like tracks round a component."""
    for lane, top in zip((-1, 0, 1), (6.2, 8.8, 7.5)):
        s = np.arange(0.02, shell.reach(top), 0.05)
        # A 45 degree jog of 0.6 m, its corners rounded; the lanes turn one after another and so stay parallel.
        soft = np.linspace(-0.3, 0.3, 13)
        jog = np.clip((s[:, None] + soft - shell.reach(2.4) + lane * 0.1) / 0.6, 0, 1).mean(axis=1)
        shift = (lane * 0.24 + jog * 0.6) / np.interp(s, shell.s, shell.r)
        middle = (shell.seam(k, s) + shell.seam(k + 1, s)) / 2 + shift

        def row(sideways, off):
            return shell.point(k, middle + sideways / 17, s, off)

        # Its edges run into the wall, or it would seem to hover before it.
        lead = [row(-0.037, -0.03), row(-0.035, 0.012), row(0.035, 0.012), row(0.037, -0.03)]
        m = len(s) // 2
        kit.grid("copper", lead, tuple(2 * lead[0][m] - lead[2][m]), small=True, crease=180)
        # The land: a copper ring that follows the surface.
        a = np.linspace(0, math.tau, 33)
        ring = [shell.point(k, middle[-1] + np.sin(a) * r / 17, s[-1] + np.cos(a) * r, off)
                for r, off in ((0.07, -0.03), (0.075, 0.018), (0.175, 0.018), (0.18, -0.03))]
        middle_of_first = ring[0][16]
        outward = middle_of_first - shell.point(k, middle[-1], s[-1] + 0.0, -0.03)
        kit.grid("copper", ring, tuple(middle_of_first - outward * 9), small=True, crease=180)
        foot = row(0, 0)[0][[0, 2]]
        inwards = -unit(foot)
        stop = foot + inwards * (1.3 + 0.35 * lane)
        track(kit, [foot + inwards * 0.02, stop - inwards * 0.09], (0.07, 0.07), "copper", edge=None)
        via(kit, *stop, 0.16)
        if lane == 0:  # a light sunk in the floor grazes the pier
            at = foot + inwards * 0.62
            turned(kit, "copper", [(0.2, 0), (0.2, 0.014), (0.15, 0.014)], *at, sides=28)
            turned(kit, "lamp", [(0.15, 0.012), (0, 0.012)], *at, sides=28)
            kit.area(at[0], 0.03, at[1], unit(np.array([-inwards[0] * 0.22, 1, -inwards[1] * 0.22])), 0.24, 0.24, 150, (1, 0.8, 0.54), 100)


def eye(kit, shell, r, y, glazing="glass", columns=17):
    """The round land in the crown where all the slots point."""
    angles = np.linspace(0, math.tau, 65)
    edge = shell.plan(angles, r, np.full(65, y))
    centre = edge[:-1].mean(axis=0)
    ring = edge - centre
    rows = [(1.0, 0.0), (0.985, 0.01), (0.965, 0.04), (0.95, 0.1), (0.945, 0.18), (0.945, 1.0)]
    # The very points of the shell's last row, drawn with as many columns: between others the sky would glint.
    ends = [shell.seam(k, shell.length) for k in range(len(shell.seams) + 1)]
    crown = np.concatenate([shell.point(k, np.linspace(a, b, columns), shell.length)[1 if k else 0:]
                            for k, (a, b) in enumerate(zip(ends, ends[1:]))]) - centre
    kit.grid("shell", [centre + crown * f + (0, h, 0) for f, h in rows], tuple(centre + (0, -3, 0)), crease=180)
    pane = centre + (0, 0.7, 0)
    kit.strip(glazing, pane + crown * 1e-3, pane + crown * 0.945, "down")
    for f in (0.94, 0.42):
        pipe(kit, "copper", pane + ring * f - (0, 0.05, 0), 0.02 * r)
    for a in range(0, 64, 8):
        spoke = np.array([pane + ring[a] * f - (0, 0.05, 0) for f in np.linspace(0.46, 0.9, 9)])
        pipe(kit, "copper", spoke, 0.013 * r)


def pit(kit):
    """Two steps' worth of red seats round a table, entered by stairs from the river."""
    x, z = PIT
    gap = 0.29  # half the angle the stairs take, about +z
    a, b = math.pi + gap, 3 * math.pi - gap
    r = PIT_R
    rim = [(r + 0.42, 0.0), (r + 0.3, 0.02), (r + 0.24, 0.1), (r + 0.22, 0.2), (r + 0.18, 0.27), (r + 0.1, 0.3),
           (r - 0.02, 0.3), (r - 0.1, 0.27), (r - 0.13, 0.2)]
    turned(kit, "mosaic", rim, x, z, a, b, sides=96)
    turned(kit, "dark", [(r - 0.13, 0.2), (r - 0.13, -0.5), (r - 0.95, -0.52)], x, z, a, b, sides=96)
    turned(kit, "mosaic", [(r - 0.93, -0.5), (r - 0.95, -0.55), (r - 0.9, -0.62), (r - 0.86, -0.75), (r - 0.9, -0.87),
                           (r - 1.0, -0.9)], x, z, a, b, sides=96)
    # Tucked under the rim at the back. Each cushion rounds off towards the next one and
    # meets it in a shallow groove: an open gap would hold no light at all.
    back = [(r - 0.12, 0.16), (r - 0.18, 0.21), (r - 0.25, 0.2), (r - 0.29, 0.14), (r - 0.36, -0.3), (r - 0.36, -0.36)]
    seat = [(r - 0.36, -0.36), (r - 0.9, -0.33), (r - 0.97, -0.36), (r - 1.0, -0.42), (r - 0.98, -0.5),
            (r - 0.9, -0.53)]
    count = 14
    share = np.concatenate([[0, 0.004, 0.012, 0.025, 0.045], np.linspace(0.08, 0.92, 9), [0.955, 0.975, 0.988, 0.996, 1]])
    sink = 0.022 * (1 - np.sqrt(np.clip(1 - (1 - np.minimum(share, 1 - share).clip(0, 0.045) / 0.045) ** 2, 0, 1)))
    for i in range(count):
        angles = a + (b - a) * (i + share) / count
        for line, inwards in ((back, (0.8, -0.3)), (seat, (0.35, -0.9))):
            rows = [np.column_stack([x + np.sin(angles) * (rr + sink * inwards[0]), yy + sink * inwards[1],
                                     z - np.cos(angles) * (rr + sink * inwards[0])]) for rr, yy in line]
            kit.grid("seat", rows, tuple(rows[0][len(share) // 2] + (0, 3, 0)), crease=180)
    turned(kit, "mosaic", [(r + 0.4, -0.9), (3.0, -0.9)], x, z, sides=96)
    turned(kit, "copper", [(3.0, -0.9), (3.0, -0.885), (2.9, -0.885)], x, z, sides=96)
    turned(kit, "carpet", [(2.92, -0.888), (0, -0.888)], x, z, sides=96)
    turned(kit, "mosaic", [(0.55, -0.888), (0.3, -0.86), (0.18, -0.75), (0.2, -0.6), (0.5, -0.52), (0.78, -0.49),
                           (0.8, -0.47), (0.78, -0.45), (0, -0.45)], x, z)
    turned(kit, "copper", [(0.36, -0.45), (0.36, -0.444), (0.24, -0.444)], x, z)
    # Stairs: six risers down between two cheeks.
    wide = 2.0
    top = z + r + 0.42
    for i in range(1, 6):
        zz = top - 0.62 - (i - 1) * 0.3
        kit.box("carpet", 0, -0.9, zz, wide, 0.9 - i * 0.15, 0.3, skip="bn")
        kit.box("copper", 0, -i * 0.15 - 0.03, zz - 0.15, wide, 0.034, 0.03, skip="n", big=False)
    kit.box("carpet", 0, -0.9, top - 0.24, wide, 0.9 + LANE_Y, 0.48, skip="b")
    for s in (-1, 1):
        kit.box("mosaic", s * (wide / 2 + 0.22), -0.9, top - 1.05, 0.44, 1.2, 2.1, skip="b")
        kit.box("copper", s * (wide / 2 + 0.22), 0.3, top - 1.05, 0.06, 0.02, 2.1, skip="b", big=False)
        with kit.at(s * (wide / 2 + 0.22), 0, 0):
            pipe(kit, "copper", [(0, 0.3, top - 0.2), (0, 0.9, top - 0.2), (0, 0.93, top - 0.3),
                                 (0, 0.4, top - 1.9), (0, 0.3, top - 1.9)], 0.02)


def aula(kit, helper):
    materials(kit)
    signs = []
    shell = aula_shell()
    shell.draw(kit, "shell")
    for k, holes in enumerate(shell.openings):
        for hole in holes:
            if hole.s0 > 0:
                skylight(kit, shell, k, hole)
            elif k < 8:
                tunnel(kit, shell, k, hole, signs)
            elif k != 11:
                alcove(kit, shell, k, hole)
            else:
                entrance(kit, shell, k, hole)
        if k not in (3, 10, 11):  # the name hangs on one pier, two flank the entrance
            climb(kit, shell, k)
    eye(kit, shell, 2.3, 16.75, columns=25)

    # The floor, in rings round the pit; the outer ones carry the tunnels.
    rings = [PIT_R + 0.4, 6.5, 8.5, 10.5, 13, 16, FLOOR_R]
    turned(kit, "mosaic", [(r, 0.0) for r in reversed(rings)], *PIT, sides=128)
    # Dark covers over the floor behind the wall, or its daylight shows as a pale line inside.
    for k in range(len(shell.seams)):
        a = np.linspace(shell.seam(k, 0) + shell.doorway(k), shell.seam(k + 1, 0) - shell.doorway(k + 1), 25)
        top = shell.point(k, a, shell.reach(0.3), -0.02)
        kit.strip("dark", top, top * (1.12, 0, 1.12) - (0, 0.01, 0), "up")
    forecourt(kit)
    pit(kit)

    # The river: a lane for each era and one in the middle for the pit.
    track(kit, [(0, 20.8), (0, 12), (0, PIT[1] + PIT_R + 0.4)], (0.42, 0.42))
    for side in (-1, 1):
        lanes = [
            [(0.58, 20.8), (0.58, 6.65), (5.9, 1.3), (5.9, -11.9), (3.2, -14.6)],
            [(1.16, 20.8), (1.16, 7.3), (7.1, 1.3), (7.1, -10.8), (8.5, -12.2)],
            [(1.74, 20.8), (1.74, 7.95), (12.4, -2.8), (12.4, -8.1)],
            [(2.32, 20.8), (2.32, 8.6), (13.0, -2.2), (14.7, -2.2)],
        ]
        for i, corners in enumerate(lanes):
            line = route([(side * x, z) for x, z in corners], 1.6)
            run = lengths(line)
            track(kit, line, np.interp(run, (0, 11, 17, run[-1] - 3, run[-1]), (0.42, 0.42, 0.72, 0.72, 1.0)))
            k = 4 + i if side > 0 else 3 - i
            out = radial(shell.seams[k])
            x, z = corners[-1]
            pad(kit, side * x, z, 1.25)
            # It ends a little beside the line on which its room stands, and must meet that room's own lane:
            # it eases over to the line before the tube that leads there.
            ahead = out[[0, 2]]
            start, beside = (side * x, z) @ ahead, (side * x, z) - ((side * x, z) @ ahead) * ahead
            d = np.concatenate([np.linspace(start + 1.2, 20.4, 40), [TUNNEL_END - 2.5, TUNNEL_END + WALL]])
            ease = 1 - np.clip((d - start - 1.2) / (20.4 - start - 1.2), 0, 1)
            ease = ease * ease * (3 - 2 * ease)
            track(kit, d[:, None] * ahead + ease[:, None] * beside, (1.3, 1.3))

    # Six highlights, each on a land of its own at the end of a short track, in the
    # order one meets them walking round: in on the left and back out on that side.
    # The first three are those a visitor without a login may use.
    places = {"win311": (-3.95, 10.0), "os2warp": (3.95, 10.0), "rhapsody": (9.2, 7.4), "macsys1": (2.9, -8.4),
              "indyr4400": (-2.9, -8.4), "c64basic": (-9.2, 7.4)}  # clear of the board of the first room, seen from the entrance
    starts = {10.0: 2.4, 7.4: 4.2, -8.4: 5.7}  # under the lane they leave
    stops, obstacles = [entrance_stop(15.0)], [[*PIT, PIT_R + 0.8]]
    for key, (x, z) in places.items():
        side = math.copysign(1, x)
        track(kit, [(side * starts[z], z), (x, z)], (0.42, 0.42), y=UNDER)
        turned(kit, "copper", [(1.42, 0), (1.42, 0.09), (1.39, 0.11), (1.33, 0.11)], x, z)
        turned(kit, "carpet", [(1.335, 0.107), (0, 0.107)], x, z)
        turn = math.atan2(0 - x, 15.0 - z) * 0.8
        with kit.at(x, 0.11, z, turn):
            if helper.by_key[key]["id"] in BY_TABLE:
                by_table(kit, helper, stops, key)
            else:
                mushroom(kit, "white", 0, 0, 0)
                exhibit(kit, helper, stops, key, 0, 0)
            arc_lamp(kit, 0, 0, 0, side, 165)
        obstacles.append([x, z, 0.95])

    # The name, on the pier between the two middle tunnels.
    s = shell.reach(5.6)
    wall = shell.point(3, 0.0, s)
    ledge(kit, wall, 0.0, 5.75, 3.7, 1.2, back=2.8)
    signs.append({"text": "Kernel Hive", "pos": (0, 5.76 + 0.52, wall[2] + 0.75), "rotY": 0, "height": 1.0,
                  "color": "#8c1016", "depth": 0.16})
    return {
        "views": {"entrance": ((0, 1.6, 15.0), (0, 4.6, -4), 66),
                  "diagonal": ((-10.6, 1.7, 11.0), (4, 4.3, -5), 66),
                  "highlight": ((1.2, 1.55, 12.7), (4.4, 1.35, 8.0), 52)},
        "signs": signs,
        "sky": (0.24, 0.42, 0.85),
        "sun": ((0.42, -1, -0.62), 32.0, (1, 0.88, 0.68)),
        "bounces": 2, "exposure": -0.6, "screens": 3.0, "background": "#dfe8ef",
        "place": {"pos": [0, 0, 0], "rotY": 0},
        "walk": {"outline": aula_outline(shell), "obstacles": obstacles, "stops": stops,
                 "doors": [(radial(a) * (TUNNEL_END + WALL))[[0, 2]].tolist() for a in shell.seams[:8]]},
    }


def aula_outline(shell):
    """How far the middle of a visitor may go, clockwise from the entrance: 0.6 m
    from the wall, and down every tunnel through the doorway, where the room's own takes over."""
    line = []
    edges = [*shell.seams[:8], math.radians(180)]
    for i, seam in enumerate(edges):
        before = edges[i - 1] - (math.tau if i == 0 else 0)
        for a in np.linspace(before + 0.09, seam - 0.09, 14):
            line.append(shell.plan(a, 16.4, 0.0)[[0, 2]])
        if i < 8:
            out, side = radial(seam)[[0, 2]], np.array([math.cos(seam), math.sin(seam)])
            line += [out * r + side * w for r, w in
                     ((17.4, -1.0), (TUNNEL_END - 0.6, -1.0), (TUNNEL_END - 0.2, -0.6), (TUNNEL_END + WALL + 0.4, -0.6),
                      (TUNNEL_END + WALL + 0.4, 0.6), (TUNNEL_END - 0.2, 0.6), (TUNNEL_END - 0.6, 1.0), (17.4, 1.0))]
    return np.round(line, 3).tolist()


# -- the room -----------------------------------------------------------------
ROOM_R = 6.0  # the wall's radius in the profile; the plan stretches it
LOBBY = 2.7  # from the wall to the end of the way in
GROUNDS = ["#5b4a3d", "#5d4a45", "#1c6489", "#2a6456", "#4d4a76", "#33587c", "#6a5a41", "#3f474f"]


ROW_GAP = 0.36  # between two of a row, for the card of the first
PITCH, TIGHT = 2.65, 2.28  # metres of wall to a niche, and in a room with many


class Bay:
    """How wide, high and deep the hollow for one machine is. Those that stand on the
    floor get as much as they need and no table; their fronts come out of the wall.
    behind: metres kept free at the back of one whose rear opens. A bench holds no machine.
    row: the boxes of several that stand side by side, each with the stand of its card on its right.
    ground: what the floor of one with a machine on the floor is of.
    table: metres that a machine and what stands with it on its table take.
    way: no hollow but the way to a room of its own."""

    def __init__(self, box=None, many=False, behind=0.0, bench=False, row=(), table=0.0, way=False, ground="ground"):
        if row:
            wide = sum(high[0] - low[0] for low, high in row) + ROW_GAP * (len(row) - 1)
            box = ((-wide / 2, 0.0, min(low[2] for low, _ in row)), (wide / 2, *np.max([high for _, high in row], axis=0)[1:]))
        self.box, self.behind, self.bench, self.row, self.way, self.ground = box, behind, bench, row, way, ground
        self.half, self.high, self.deep, self.square = 0.92, 2.12, 0.62, 3.2
        self.pitch = TIGHT if many else PITCH
        if bench:
            self.half, self.pitch = 1.5, 3.9
        if way:
            self.half, self.high, self.pitch = WAY_HALF, WAY_HIGH, 2 * WAY_HALF + 0.6
        if table > 1.4:  # more than the usual hollow holds with a card
            self.half = table / 2 + 0.36
            self.square, self.pitch = 5, max(self.pitch, 2 * self.half + 0.45)
        if box:
            (x0, _, z0), (x1, _, z1) = box
            self.wide = x1 - x0
            self.half = max(0.92, self.wide / 2 + 0.55)
            self.high, self.square = 2.2, 8 if self.half > 1 else 3.2
            self.deep = max(0.62, z1 - z0 - 0.4 + behind)
            self.pitch = max(self.pitch, 2 * self.half + 0.6)


class Plan:
    """A rounded capsule, between an ellipse and a rectangle, as long as its niches need, or of a given size."""

    def __init__(self, bays, size=None, power=2.6):
        self.power = power  # the higher, the squarer
        if size:
            self.x, self.z = size
            return
        # The seat in the middle and the way round it need the room that seven niches make.
        around = max(sum(bay.pitch for bay in bays), 7 * PITCH) + 2 * PITCH if len(bays) <= 9 else (
            sum(bay.pitch for bay in bays) + 2 * TIGHT)
        self.x, self.z = 5.1 * around / 41, 7.3 * around / 41  # half the width and the length

    def __call__(self, angle, r, y):
        x, z = np.sin(angle), -np.cos(angle)
        scale = (np.abs(x / self.x) ** self.power + np.abs(z / self.z) ** self.power) ** (-1 / self.power) * r / ROOM_R
        return np.stack([x * scale, y * np.ones_like(scale), z * scale], axis=-1)

    def inside(self, angle, metres):
        """A line round the room this far from its wall."""
        line = self(angle, ROOM_R, 0.0)
        along = unit(np.gradient(line, axis=0))
        if np.linalg.norm(line[0] - line[-1]) < 1e-6:  # all round: the two ends must meet again
            along[[0, -1]] = unit(line[1] - line[-2])
        return line + np.column_stack([-along[:, 2], 0 * angle, along[:, 0]]) * metres


def share_out(keys, towers, most=5):
    """Which machines stand in niches and which on the island in the middle, both in
    order of age. Those with a cabinet need the open floor of a niche."""
    count = max(0, min(most, len(keys) - 10)) if len(keys) > 12 else 0
    free = [key for key in keys if key not in towers]
    count = min(count, len(free))
    middle = [free[round((i + 0.5) * len(free) / count - 0.5)] for i in range(count)]
    return [key for key in keys if key not in middle], middle


def room_shell(plan, bays):
    """Seams along the wall in the middle of each niche; the entrance takes two shares."""
    niches = len(bays)
    fine = np.linspace(-math.pi, math.pi, 4001)
    run = lengths(plan(fine, ROOM_R, 0.0))
    share = np.array([bay.pitch for bay in bays])
    way_in = TIGHT if niches > 9 else PITCH
    share, way_in = share * run[-1] / (share.sum() + 2 * way_in), way_in * run[-1] / (share.sum() + 2 * way_in)
    for k in (k for k, bay in enumerate(bays) if bay.way):  # straight before the door, under the year
        side = (run[-1] - share[k]) / 2 - way_in
        share[:k] *= side / share[:k].sum()
        share[k + 1:] *= side / share[k + 1:].sum()
    seams = np.interp([*(way_in + np.cumsum(share) - share / 2), run[-1]], run, fine)
    profile = [(6.0, 0.0), (6.0, 0.5), (6.0, 1.9), (5.9, 2.75), (5.3, 3.4),
               (4.2, 3.72), (3.0, 3.85), (2.0, 3.88)]
    shell = Shell(profile, list(seams), plan, twist=lambda t: 0.3 * np.clip((t - 0.45) / 0.55, 0, 1) ** 1.5,
                  swell=lambda t: 0.3 * np.sin(math.pi * np.clip(t, 0, 1)) ** 1.5, turn=3, step=0.4)

    def arch(k, wide, high, square=3.2):
        # Metres along the wall per radian differ round a capsule.
        rate = np.interp(seams[k], fine, np.gradient(run, fine)) / ROOM_R
        return Opening(0.0, shell.reach(high),
                       lambda s: wide / rate * np.sqrt(np.clip(1 - (shell.height(s) / high) ** square, 0, 1)))

    low, high = shell.reach(3.05), shell.length - 0.35
    slot = Opening(low, high, lambda s: 0.3 * np.sin(math.pi * np.clip((s - low) / (high - low), 0, 1)))
    shell.openings = [[arch(k, bay.half, bay.high, bay.square)] + [slot] for k, bay in enumerate(bays)] + [[arch(niches, 1.5, 2.6)]]
    return shell


def wall_frame(shell, k):
    """Foot of the wall on seam k, the way into the room, and the turn that makes +z that way."""
    a = shell.seam(k, shell.reach(1.0))
    p, q = shell.plan(np.array([a - 0.01, a + 0.01]), ROOM_R, 0.0)
    foot = (p + q) / 2
    into = unit(np.cross((0, 1, 0), q - p))
    into = into if into @ foot < 0 else -into
    return foot, into, math.atan2(into[0], into[2])


def spread(box, more):
    """A box this much wider on both sides."""
    (x0, *low), (x1, *high) = box
    return (x0 - more, *low), (x1 + more, *high)


def floor_box(helper, key):
    """What a machine takes up in a row by the wall: as it is turned, or the desk it gets there."""
    station = helper.by_key[key]["id"]
    if station in helper.floor:
        return spread(beside(helper.floor[station], {"rotY": TURNED.get(station, 0.0), "pos": (0, 0, 0)}).tolist(), SPREADS.get(station, 0.0))
    (x0, _, z0), (x1, y1, z1) = helper.boxes[station]
    middle, half = (x0 + x1) / 2, max(DESK / 2, (x1 - x0) / 2 + 0.08)
    return (middle - half, 0.0, z0 - 0.03), (middle + half, 0.72 + y1, z1 + 0.06)


def desk(kit, box):
    """A white top on two copper frames, for a machine without a desk in a row of those on the floor."""
    (x0, _, z0), (x1, _, z1) = box
    kit.box("white", (x0 + x1) / 2, 0.68, (z0 + z1) / 2, x1 - x0, 0.04, z1 - z0, big=False)
    for x in (x0 + 0.05, x1 - 0.05):
        legs = [(x, 0.0, z0 + 0.06), (x, 0.665, z0 + 0.06), (x, 0.665, z1 - 0.06), (x, 0.0, z1 - 0.06)]
        for a, b in zip(legs, legs[1:]):
            pipe(kit, "copper", np.linspace(a, b, 2), 0.014)


def standing_row(kit, helper, stops, bay, keys):
    """Those of a row, with their backs in one line. The last one's card stands at the end."""
    edge = -bay.wide / 2 - 0.15
    for key, box in zip(keys, bay.row):
        wide = box[1][0] - box[0][0]
        one = Bay(box)
        one.deep = bay.deep
        with kit.at(edge + wide / 2 + 0.15, 0, 0):  # standing() puts one 0.15 m to the left
            standing(kit, helper, stops, one, key, 0.02)
        edge += wide + ROW_GAP


def standing(kit, helper, stops, bay, key, aside=0.12):
    """A machine on the floor of its bay, a stand with its card beside it."""
    (x0, _, z0), (x1, y1, z1) = bay.box
    station = helper.by_key[key]["id"]
    hand = -1 if station in CARD_LEFT else 1
    x, z = -(x0 + x1) / 2 - hand * 0.15, 0.08 - bay.deep - z0 + bay.behind
    side, front = hand * (bay.wide / 2 + aside), min(z + z1, 0.4) - 0.05
    # In the machine's own coordinates: those of one on the floor begin 0.72 m under it.
    turn, y = (TURNED.get(station, 0.0), 1.64) if station in helper.floor else (0.0, 0.92)
    c, s = math.cos(turn), math.sin(turn)
    helper.cards[key] = ((c * (side - x) - s * (front - z), y, s * (side - x) + c * (front - z)), -turn)
    if station in helper.floor:
        helper.machine(kit, key, x, 0.0, z, TURNED.get(station, 0.0))
        for a, b, r in OUTLETS.get(station, ()):
            turned(kit, "copper", [(r, 0), (r, 0.014), (r - 0.009, 0.02), (r - 0.03, 0.022), (0, 0.022)], x + a, z + b, sides=28)
    else:
        with kit.at(x, 0, z):
            desk(kit, bay.box)
        helper.machine(kit, key, x, 0.72, z)
    turned(kit, "copper", [(0.13, 0), (0.13, 0.012), (0.012, 0.016), (0.012, 0.9)], side, front, sides=32)
    turned(kit, "white", [(0.0, 0.9), (0.15, 0.9), (0.16, 0.91), (0.15, 0.92), (0, 0.92)], side, front, sides=32)
    # Far enough back to see a wide one from end to end.
    # And a tall one from top to bottom; room() sees to it that this is not in the middle's way.
    away = max(z + z1, 0.0) + max(1.45 * y1, 1.25 if bay.wide < 1.4 else 1.9 if bay.wide < 2.4 else 2.5) + STEP_BACK.get(station, 0.0)
    aside = STEP_ASIDE.get(station, 0.0)
    stand, look = kit.place([(x / 2 + aside, 0, away), (x / 2, min(0.72 * y1, 1.15), z + z1 - 0.3)])
    facing = kit.turn((aside, 0, away - (z + z1 - 0.3)))
    stops.append({"key": key, "stand": [stand[0], stand[2]], "yaw": math.atan2(facing[0], facing[2]),
                  "look": look.tolist(), "card": kit.place([(side, 0, front)])[0][[0, 2]].tolist()})


def niche(kit, helper, stops, shell, k, key, bay):
    """A blue hollow with a white top across it; a cabinet can stand below."""
    foot, into, turn = wall_frame(shell, k)
    edge, _, _ = shell.outline(k, shell.openings[k][0])
    far = reveal(kit, "era", edge, np.tile(-into, (len(edge), 1)), 0.09, 0.25)
    end = far - into * (bay.deep + (far - foot) @ into)[:, None]
    tube_between(kit, "era", far, end)
    n = len(end) // 2
    kit.strip("era", end[:n + 1], end[n:][::-1], tuple(end[n // 2] + into))
    if bay.bench:
        across = (far - foot) @ (math.cos(turn), 0, -math.sin(turn))
        with kit.at(foot[0], 0, foot[2], turn):
            settle(kit, (across.max() + across.min()) / 2, (across.max() - across.min()) / 2)
        return
    if bay.box:
        with kit.at(foot[0], 0, foot[2], turn):
            # The room's floor ends 0.95 m behind the wall, which bends away from a wide bay.
            # This one reaches out from under the machine, whose shadow would show where the two meet.
            side, (_, (_, _, z1)), z0 = bay.half + 0.5, bay.box, bay.box[0][2]
            start = max(bay.half**2 / 9 - 0.6, min(0.08 - bay.deep - z0 + z1 + bay.behind + 0.3, 0.9))
            kit.strip(bay.ground, [(-bay.half, 0.003, start), (bay.half, 0.003, start)],
                      [(-side, 0.003, -bay.deep - 0.02), (side, 0.003, -bay.deep - 0.02)], "up")
            if bay.row:
                standing_row(kit, helper, stops, bay, key)
            else:
                standing(kit, helper, stops, bay, key)
            # Under the flat part of the arch, which comes down towards its sides.
            across = [0.0] if bay.half < 1 else np.linspace(-0.55, 0.55, 2 if bay.half < 2 else 4) * bay.half
            rows = (-0.24, -0.95) if bay.deep > 2 else (-0.24,)
            if bay.behind > 0.5 and bay.box[1][1] > 1.95:  # one as tall as the lamps would hide them: they light the wall behind it
                rows = (bay.behind / 2 - bay.deep,)
            for x, z in [(x, z) for x in across for z in rows]:
                turned(kit, "lamp", [(0, 1.975), (0.13, 1.975)], x, z, sides=32)
                turned(kit, "copper", [(0.13, 1.97), (0.15, 1.97), (0.155, 2.15)], x, z, sides=32)
                kit.area(x, 1.955, z, (0, -1, 0.08), 0.24, 0.24, 52 if bay.half < 1 else 85, (1, 0.86, 0.66), 110)
            picture_lamp(kit, bay.half, 48)
        return
    with kit.at(foot[0], 0, foot[2], turn):
        # From wall to wall of the hollow behind its rounded edge, which is not quite symmetric.
        across = (far - foot) @ (math.cos(turn), 0, -math.sin(turn))
        sides = [np.interp(0.72, half[:, 1], x) for half, x in ((far[:n + 1], across[:n + 1]), (far[:n - 1:-1], across[:n - 1:-1]))]
        middle, wide = sum(sides) / 2, abs(sides[0] - sides[1]) / 2
        t = np.linspace(-math.pi / 2, math.pi / 2, 61)
        x = middle + wide * np.sign(t) * np.abs(np.sin(t)) ** 0.62
        front = np.column_stack([x, np.zeros(61), 0.56 * np.cos(t).clip(0) ** 0.62 - 0.1])
        back = np.column_stack([x, np.zeros(61), np.full(61, -0.62)])
        nose = [(0.03, 0.7194), (0.0195, 0.7201), (0.005, 0.712), (0, 0.695), (0.01, 0.675), (0.05, 0.665)]

        def row(shrink, h):
            return front + (0, h, -shrink)

        kit.strip("white", row(0.02, 0.72), back + (0, 0.72, 0), "up")
        kit.grid("white", [row(*n) for n in nose], (0, 9, 0.6), crease=180, small=True)
        kit.strip("white", row(*nose[-1]), back + (0, 0.665, 0), "down")
        # A thin upstand hides the line where the top meets the hollow, which no lightmap draws straight.
        path = np.array([(middle + wide, -0.09), (middle + wide, -0.62), (middle - wide, -0.62), (middle - wide, -0.09)])
        inside = np.array([(-1, 0), (-1, 1), (1, 1), (1, 0)])

        def lip(off, h):
            at = path + inside * off
            return np.column_stack([at[:, 0], np.full(4, h), at[:, 1]])

        for a in range(3):
            rows = [lip(*n)[a:a + 2] for n in ((0.012, 0.7204), (0.01, 0.733), (0.004, 0.737), (-0.01, 0.737))]
            share = np.linspace(0, 1, 11 if a != 1 else 29)[:, None]
            kit.grid("white", [p + (q - p) * share for p, q in rows], (middle, 0.9, -0.1), small=True)
        exhibit(kit, helper, stops, key, middle, -0.08, away=1.2, wall=-0.62)
        # The lamp hides behind the brow of the niche.
        turned(kit, "lamp", [(0, 1.985), (0.13, 1.985)], middle, -0.24, sides=32)
        turned(kit, "copper", [(0.13, 1.98), (0.15, 1.98), (0.155, 2.1)], middle, -0.24, sides=32)
        kit.area(middle, 1.965, -0.24, (0, -1, 0.08), 0.24, 0.24, 52, (1, 0.86, 0.66), 110)
        with kit.at(middle, 0, 0):
            picture_lamp(kit)


def settle(kit, middle, wide):
    """A red seat from wall to wall of a hollow, to look at the machines on the floor from."""
    t = np.linspace(-math.pi / 2, math.pi / 2, 61)
    x = middle + (wide + 0.03) * np.sign(t) * np.abs(np.sin(t)) ** 0.62
    front = np.column_stack([x, np.zeros(61), 0.42 * np.cos(t).clip(0) ** 0.62 - 0.1])
    back = np.column_stack([x, np.zeros(61), np.full(61, -0.62)])

    def row(shrink, h):
        return front + (0, h, -shrink)

    nose = [(0.06, 0.45), (0.03, 0.443), (0.008, 0.42), (0, 0.38), (0.01, 0.2), (0.04, 0.12)]
    kit.strip("seat", row(*nose[0]), back + (0, 0.45, 0), "up")
    kit.grid("seat", [row(*n) for n in nose], (middle, 9, 0.6), crease=180, small=True)
    kit.strip("dark", row(0.12, 0.13), row(0.12, 0.0), (middle, 0.06, 2.0))
    for at in (middle - wide * 0.45, middle + wide * 0.45):
        turned(kit, "lamp", [(0, 1.875), (0.1, 1.875)], at, -0.3, sides=32)
        turned(kit, "copper", [(0.1, 1.87), (0.12, 1.87), (0.125, 2.1)], at, -0.3, sides=32)
        kit.area(at, 1.855, -0.3, (0, -1, 0.08), 0.18, 0.18, 16, (1, 0.86, 0.68))


def cover(box):
    """Circles (x, z, radius) that together hide a machine's footprint, about its middle."""
    wide, deep = box[1][0] - box[0][0], box[1][2] - box[0][2]
    if min(wide, deep) > 2.5:  # few large circles would keep visitors far from its corners
        half = [((box[0][0], 0, 0), (box[1][0], 0, deep / 2))] if wide > deep else [((0, 0, box[0][2]), (wide / 2, 0, box[1][2]))]
        return [(x + (0 if wide > deep else side * wide / 4), z + (side * deep / 4 if wide > deep else 0), r)
                for side in (-1, 1) for x, z, r in cover(half[0])]
    count = max(1, round(max(wide, deep) / min(wide, deep) * 1.4))
    step = max(wide, deep) / count
    at = [(i - (count - 1) / 2) * step for i in range(count)]
    r = math.hypot(step, min(wide, deep)) / 2
    return [(a, 0.0, r) if wide > deep else (0.0, a, r) for a in at]


def light_ring(kit, half, high, count, watts, lean=0.0):
    """A ring of light hung from the vault. lean turns its lamps towards the middle."""
    turned(kit, "copper", [(half - 0.07, high), (half - 0.07, high + 0.06), (half + 0.07, high + 0.06), (half + 0.07, high)])
    turned(kit, "lamp", [(half - 0.07, high + 0.01), (half + 0.07, high + 0.01)])
    for i in range(3):
        a = math.tau * i / 3
        up = 0.7 * min(half, 1.6)  # inside the round land in the crown
        pipe(kit, "copper", np.array([(half * math.sin(a), high + 0.06, half * math.cos(a)), (up * math.sin(a), 3.95, up * math.cos(a))]), 0.006)
    for i in range(count):
        a = math.tau * i / count
        kit.area(half * math.sin(a), high - 0.01, half * math.cos(a), unit(np.array([-lean * math.sin(a), -1, -lean * math.cos(a)])),
                 0.14, 0.14, watts, (1, 0.9, 0.78), 100)


# How far a machine is turned from the front of its model. Cray's site planning manual (HR-0065, fig. 4-1)
# calls the round side the rear: the front is the opening of the C with the name plate, seen a
# little from the side as on Cray's own brochure, so that the coloured doors show too.
TURNED = {"crayxmp": math.radians(180 + 25), "cm5": math.radians(20 - 90),  # its lamps are on the ends of its cabinets
          "xerox8044": math.radians(40), "xeroxdover": math.radians(35)}  # the left side, where the paper comes out, to the visitor


def centrepiece(kit, helper, stops, key, rug=True, stand_at=None):
    """A machine that is walked round, on a rug under a ring of light. Returns the circles it takes.
    stand_at: where it is looked at from, if not from before its middle."""
    station = helper.by_key[key]["id"]
    (x0, _, z0), (x1, y1, z1) = helper.floor[station]
    turn = TURNED.get(station, 0.0)
    c, s = math.cos(turn), math.sin(turn)
    x, z = -(c * (x0 + x1) + s * (z0 + z1)) / 2, -(c * (z0 + z1) - s * (x0 + x1)) / 2
    r = math.hypot(x1 - x0, z1 - z0) / 2
    if rug:
        turned(kit, "copper", [(r + 0.44, 0), (r + 0.44, 0.02), (r + 0.34, 0.02)])
        turned(kit, "carpet", [(r + 0.35, 0.017), (0, 0.017)])
    side, front = min(r * 0.8, (x1 - x0) / 2 + 0.1), (z1 - z0) / 2 + 0.25
    if station in OPENS_WIDE:  # its card stands clear of the door
        side, front = (x1 - x0) / 2 + 0.3, (z1 - z0) / 2 + 0.1
    if station in CARD_AT:
        side, front = CARD_AT[station]
    helper.cards[key] = ((c * (side - x) - s * (front - z), 0.92 + 0.72 - 0.017, s * (side - x) + c * (front - z)), -turn)
    helper.machine(kit, key, x, 0.017, z, turn)
    turned(kit, "copper", [(0.13, 0.017), (0.13, 0.03), (0.012, 0.034), (0.012, 0.9)], side, front, sides=32)
    turned(kit, "white", [(0.0, 0.9), (0.15, 0.9), (0.16, 0.91), (0.15, 0.92), (0, 0.92)], side, front, sides=32)
    high, half = max(y1 + 0.75, 2.75), max(0.8, r * 0.62)
    if station not in SHARES_RUG:
        light_ring(kit, half, high, 10, 48)
    # From where all of a wide one fits in the picture, and the card beside one to look into.
    away = AWAY.get(station, 2.6) if turn else min(2.65, max(1.9, 0.6 * (x1 - x0)))
    at = stand_at or (0.25, front + away)
    stand, look = kit.place([(at[0], 0, at[1]), (0, 0.55 * y1, 0)])
    facing = stand - look if stand_at else kit.turn((0, 0, 1))
    stops.append({"key": key, "stand": [stand[0], stand[2]], "yaw": math.atan2(facing[0], facing[2]),
                  "look": look.tolist(), "card": kit.place([(side, 0, front)])[0][[0, 2]].tolist()})
    look_to_card(stops[-1])
    return [(*kit.place([(c * x + s * z, 0, c * z - s * x)])[0][[0, 2]].tolist(), r + 0.35)
            for x, z, r in cover(((x0, 0, z0), (x1, 0, z1)))]


def cornice(kit, shell):
    """A lip round the wall over the niches; a line of light behind it washes the vault."""
    s = shell.reach(2.36)

    def ring(off, height):
        rows = []
        for k in range(len(shell.seams)):
            a = np.linspace(shell.seam(k, s), shell.seam(k + 1, s), 17)
            rows.append(shell.point(k, a, s, off)[:-1])
        rows = np.concatenate(rows)
        return np.concatenate([rows, rows[:1]]) + (0, height, 0)

    nose = [(-0.08, -0.17), (0.01, -0.13), (0.1, -0.04), (0.135, 0.02), (0.14, 0.07), (0.13, 0.1), (0.115, 0.1), (0.11, 0.03),
            (-0.08, 0.03)]  # it reaches down over the wall's seam above the arches
    rows = [ring(*n) for n in nose]
    m = len(rows[0]) // 2
    for name, part, small in (("shell", rows[:8], False), ("lamp", rows[7:], True)):
        face = np.cross(part[0][m] - part[0][m - 1], part[1][m] - part[0][m])
        kit.grid(name, part, tuple(part[0][m] + face * 50), crease=180, small=small)
    # The back of the lamps would light the wall inside the lip.
    kit.grid("dark", [ring(-0.08, 0.026), ring(0.11, 0.026)], "down", small=True)
    # Over the way in there is no wall behind the lip: close its back, or that dark shows on the way through.
    low, high = ring(*nose[0]), ring(*nose[-1])
    door = shell.point(len(shell.seams) - 1, shell.seam(len(shell.seams) - 1, s), s)
    over = np.linalg.norm((low - door)[:, [0, 2]], axis=1) < 1.7
    kit.strip("shell", low[over], high[over], tuple(door * (3, 1, 3)))
    # Many short lamps: long ones would show over the lip where the wall bends, and leave cones on the vault.
    line = ring(0.07, 0.055)
    run = lengths(line)
    count = round(run[-1] / 0.34)
    spots = np.column_stack([np.interp((np.arange(count) + 0.5) * run[-1] / count, run, line[:, i]) for i in range(3)])
    for (x, y, z), along in zip(spots, np.roll(spots, -1, axis=0) - np.roll(spots, 1, axis=0)):
        towards = unit(np.cross((0, 1, 0), along))
        towards = towards if towards @ (x, 0, z) < 0 else -towards
        with kit.at(x, y, z, math.atan2(towards[0], towards[2])):
            kit.area(0, 0, 0, (0, 1, 0.6), 0.3, 0.04, 2.0 * run[-1] / count, (1, 0.9, 0.78))


def lid(shell):
    """The rim of a room, high on its wall. cook.py closes everything outside the rims it is given with
    black, or the sky there would show as a line of light along the feet of the walls and the hollows."""
    s = shell.reach(2.95)
    return np.concatenate([shell.point(k, np.linspace(shell.seam(k, s), shell.seam(k + 1, s), 17), s, -0.03)[:-1]
                           for k in range(len(shell.seams))])


def picture_lamp(kit, half=0.0, watts=34):
    """A lamp on a thin arm out of the cornice: it lights the machine's face, which
    the one inside the niche passes by."""
    for x in [0.0] if half < 1 else np.linspace(-0.5, 0.5, 2 if half < 2 else 3) * half:
        pipe(kit, "copper", spline([(x, 2.4, 0.05), (x, 2.5, 0.35), (x, 2.52, 0.62), (x, 2.45, 0.78)], 20), 0.009)
        turned(kit, "copper", [(0.075, 2.39), (0.08, 2.4), (0.06, 2.45), (0.012, 2.47)], x, 0.79, sides=28)
        turned(kit, "lamp", [(0, 2.395), (0.075, 2.395)], x, 0.79, sides=28)
        kit.area(x, 2.38, 0.79, unit(np.array([0, -1.35, -0.95])), 0.13, 0.13, watts, (1, 0.9, 0.78), 100)


def island(kit, helper, stops, keys):
    """One wide mushroom with the machines looking out all round. Returns its radius."""
    r = {3: 1.5, 4: 1.66}.get(len(keys), 1.86)
    turned(kit, "copper", [(r + 0.44, 0), (r + 0.44, 0.02), (r + 0.34, 0.02)])
    turned(kit, "carpet", [(r + 0.35, 0.017), (0, 0.017)])
    stem = spline([(r * 0.67, 0.017), (r * 0.51, 0.02), (r * 0.36, 0.08), (r * 0.3, 0.3), (r * 0.33, 0.48),
                   (r * 0.6, 0.6), (r - 0.05, 0.655)], 24)
    rim = [(r - 0.01, 0.672), (r, 0.695), (r - 0.01, 0.713), (r - 0.03, 0.72), (0, 0.72)]
    turned(kit, "white", [*stem, *rim])
    for i, key in enumerate(keys):  # the first one faces the door, the rest follow clockwise
        a = -math.tau * i / len(keys)
        exhibit(kit, helper, stops, key, math.sin(a) * (r - 0.59), math.cos(a) * (r - 0.59), a)
    turned(kit, "copper", [(r * 0.27, 0.72), (r * 0.27, 0.728), (r * 0.22, 0.728)])
    # Outside the table's edge, for the machines' faces look that way.
    light_ring(kit, r + 0.15, 2.8, 14, 21, 0.45)
    return r


def seat(kit):
    """A small room has a round red seat in the middle instead."""
    turned(kit, "copper", [(1.0, 0), (1.0, 0.016), (0.93, 0.016)])
    turned(kit, "dark", [(0.72, 0.0), (0.72, 0.1)])
    turned(kit, "seat", [(0.8, 0.1), (0.86, 0.14), (0.88, 0.3), (0.86, 0.4), (0.78, 0.44), (0.5, 0.45), (0.42, 0.45)])
    turned(kit, "white", [(0.42, 0.44), (0.36, 0.7), (0.3, 0.74), (0, 0.74)])
    light_ring(kit, 0.8, 2.75, 8, 34)
    return 0.9


# A room for the giants: its size, how far off it lies, and where they stand, oldest first.
# The rows leave a way down the middle, past the one on it, and all along the wall.
GIANTS = (8.2, 15.0)
GIANTS_LOBBY = 4.7
GIANTS_AT = [(-2.95, 9.4, 0.16), (3.0, 9.4, -0.16), (0.0, 3.6, 0.0), (0.0, -2.95, 0.0), (3.8, -9.4, -0.12), (-2.7, -9.45, 0.12)]


# How far from the front of one that is walked round it is looked at, when it is longer than that is wide.
AWAY = {"cm5": 2.55}


class OwnRoom:
    """A room behind that of an era, straight before its door. size: half its width and length.
    walls: what stands in its hollows, from the left of the way in round to the right; None is a bench.
    middle: what is walked round: id, where from the middle of the room, and where from it one stands.
    lane: how far from the middle the red lane ends."""

    def __init__(self, size, walls, middle, lane, power=2.6, ground="ground", rugs=True):
        self.size, self.walls, self.middle, self.lane = size, walls, middle, lane
        self.power, self.ground, self.rugs = power, ground, rugs

    def ids(self):
        return {one for row in self.walls if row for one in row} | {one for one, *_ in self.middle}


# By the machine that the room is for.
OWN_ROOM = {
    "cm5": OwnRoom((5.2, 5.6), [None] * 5, [("cm5", 0.0, 0.0, None)], 3.0),
    # The whole installation, on a raised floor: the terminal and the printer first, then its tapes and disks along the walls.
    "mvs38": OwnRoom((6.1, 5.9), [("mvs38", "ibm3211"), ("tape_ibm3420",), None, ("pcdu_ibm3037",), ("ctl_ibm3830", "dasd_ibm3350")],
                     [("cpu_ibm3033", 0.0, -1.7, (-3.3, 4.5)), ("desk_ibm3036", 0.0, 2.0, None)], 5.7,
                     power=3.6, ground="raised", rugs=False),
}
WAY_HALF, WAY_HIGH, WAY_LONG = 1.35, 2.2, 3.0  # the way there
# How much further off the room of an era lies, so that its hollows are clear of its neighbours' (rooms_apart.py).
FURTHER = {2: 3.0, 3: 3.5, 4: 6.0, 5: 4.5}
# These are seen from further off: a low tower beside its table would be cut off at the bottom.
STEP_BACK = {"p5550q": 0.45, "ps2m80": 0.45, "aix432": 0.7,  # its two cabinets and their table
             "tru64": 0.75, "win2000": 0.35}
# Their parts are laid out on the right, where the card would stand among them.
CARD_LEFT = {"domainos", "rhapsody"}
# And where one stands to the side of the middle: the tray of this printer has a high plate in front.
STEP_ASIDE = {"xeroxdover": -1.0}
# These come further out of their hollow, whose arch would cut or hide the top corners of a wide, tall one.
FORWARD = {"deepblue": 0.35, "tru64": -0.3}  # and this one stands further in: its doors open far into the room
# This one stands straight before the door: first of its year, with as many on the island (5 at most) as brings it there.
FACES_DOOR = {"deepblue"}
ISLANDS = {4: 4}
# Where the card of a long one stands, seen from the way in: its right front corner is out of sight there.
CARD_AT = {"cm5": (-1.4, 3.05), "cpu_ibm3033": (-2.0, 1.75), "ibm7094": (1.2, 2.2)}  # the last clear of the printer beside it
# Walked round, with a door that opens where its card would stand.
OPENS_WIDE = {"cdc501"}
# What stands on the open floor at the side of one that is walked round: where, from it, and how turned.
AT_SIDE = {"cdc6600": [("cdc501", 4.45, 0.7, -0.3)],  # its rug beside the other's, and a way past the wall
           "ibm7094": [("reader_ibm711", -2.2, 1.55, math.radians(12)), ("printer_ibm716", 2.6, 1.55, math.radians(-12))]}
SHARES_RUG = {"reader_ibm711", "printer_ibm716"}  # and its light: these belong to the console between them
# What belongs to one that is walked round but stands by the wall next to it, in one wide
# hollow: the operators of a CRAY sat at terminals of their own. Each is a machine of its own.
BESIDE = {"crayxmp": ("crayconsole", "craystation", "gould5000"),
          "besm6": ("acpu128", "consul254")}
SPREADS = {"gould5000": 0.25, "acpu128": 0.15, "ibm3211": 0.12, "xerox8044": 0.3, "cm2": 0.3, "ibmz14": 0.25,
           "crayt3e": 0.5, "symbolics3600": 0.4, "deepblue": 0.45, "xeroxdover": 0.3}  # metres kept free on both sides, where its panels go when it comes apart
# And what belongs to one that stands by the wall itself: both get one hollow, in its place.
WITH_IT = {"star": ("xerox8044",), "alto": ("xeroxdover",)}
DESK = 1.0
# Those with a printer or a synthesizer on their table: never on the island, where there is no room for it.
ON_TABLE = {"c64", "cbm8032", "macsys1", "atarist", "perq", "palmos"}
# Two that are to be compared stand side by side along the wall, the second after the first: never on the island.
NEIGHBOURS = {"xserve": "xserve2008", "macos753": "copland"}
# Where the mains leads of a machine beside a table reach the floor: (x, z, radius) in its own coordinates.
OUTLETS = {"rhapsody": [(-1.231, -0.51, 0.045), (-0.352, -0.474, 0.045), (-0.594, -0.49, 0.1)]}
BESIDE_AT = {"crayxmp": 3, "besm6": 5}  # the hollow, counted from the way in, that it has behind it or at its side


def evenly(line, count=161):
    """The same line with so many points."""
    run = lengths(line)
    at = np.linspace(0, run[-1], count)
    return np.column_stack([np.interp(at, run, line[:, i]) for i in range(line.shape[1])])


def own_room(kit, helper, stops, shell, k, key, plan, outline):
    """A room behind the wall for one machine and what belongs to it, and the way to it through the opening on seam k.
    Returns its rim for the lid, the outline to walk in of both rooms, and the circles the machines take."""
    foot, into, turn = wall_frame(shell, k)
    edge, _, _ = shell.outline(k, shell.openings[k][0])
    here = reveal(kit, "shell", edge, np.tile(-into, (len(edge), 1)), 0.2, 0.45)
    own, keys = OWN_ROOM[helper.by_key[key]["id"]], {helper.by_key[k]["id"]: k for k in helper.by_key}
    rows = [tuple(keys[one] for one in row if one in keys) if row else () for row in own.walls]
    bays = [Bay(row=[floor_box(helper, k) for k in row], ground=own.ground) if len(row) > 1
            else Bay(helper.floor[helper.by_key[row[0]]["id"]], ground=own.ground) if row else Bay(bench=True) for row in rows]
    round_ = Plan(bays, own.size, own.power)
    walls = room_shell(round_, bays)
    middle = -WAY_LONG - round_.z  # from the wall, along the way
    c, s = math.cos(turn), math.sin(turn)
    back = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])  # from the room to the frame of the way
    first = len(stops)
    with kit.at(foot[0], 0, foot[2], turn):
        with kit.at(0, 0, middle):
            walls.draw(kit, "shell", columns=17)
            for i, bay in enumerate(bays):
                niche(kit, helper, stops, walls, i, rows[i] if bay.row else rows[i][0] if rows[i] else None, bay)
            for i, holes in enumerate(walls.openings):
                for hole in holes[1:]:
                    skylight(kit, walls, i, hole, 0.09, 0.5, 0.012, "sky", 0.65)
            obstacles, along = [], stops[first:]
            for one, x, z, stand_at in own.middle:
                if one in keys:
                    with kit.at(x, 0, z):
                        obstacles += centrepiece(kit, helper, stops, keys[one], own.rugs, stand_at)
            stand_clear(along, obstacles)
            eye(kit, walls, 2.0, 3.88, "sky")
            kit.area(0, 4.45, 0, (0, -1, 0), 2.4, 3.0, 60, (0.82, 0.92, 1))
            cornice(kit, walls)
            edge, _, _ = walls.outline(len(bays), walls.openings[len(bays)][0])
            there = reveal(kit, "shell", edge, np.tile((0.0, 0.0, 1.0), (len(edge), 1)), 0.25, 0.5)
            turns = np.linspace(0, math.tau, 257)
            floor_rows = [round_(turns, r, 0.0) for r in (0.01, 2.0, 4.0, 5.6)] + [round_.inside(turns, -0.95)]
            kit.grid(own.ground, floor_rows, "up", plan=True)
            rim = kit.place(lid(walls))
            line = np.array(room_outline(round_, 0.0))[:-8]  # without its own way in
        a, b = evenly((here - foot) @ back.T), evenly(there + (0, 0, middle))
        if (a[0, 0] > 0) != (b[0, 0] > 0):
            b = b[::-1]
        kit.strip("shell", a, b, (0, 1.0, (a[80, 2] + b[80, 2]) / 2))
        # The floor of the way, between those of the two rooms.
        across = np.linspace(-1.9, 1.9, 21)
        ends = []
        for floor, near in ((plan.inside(turns, -0.95), None), (floor_rows[-1] + (0, 0, middle), True)):
            floor = floor if near else (floor - foot) @ back.T
            floor = floor[(np.abs(floor[:, 0]) < 2.3) & (np.abs(floor[:, 2]) < WAY_LONG + 0.2)]
            floor = floor[np.argsort(floor[:, 0])]
            ends.append(np.column_stack([across, 0 * across, np.interp(across, floor[:, 0], floor[:, 2])]))
        kit.grid("ground", ends, "up", plan=True)
        kit.area(0, 2.02, -WAY_LONG / 2, (0, -1, 0), 0.5, 0.5, 30, (1, 0.88, 0.72))
        turned(kit, "lamp", [(0, 2.04), (0.28, 2.04)], 0, -WAY_LONG / 2, sides=28)
        turned(kit, "white", [(0.28, 2.02), (0.33, 2.02), (0.33, 2.4)], 0, -WAY_LONG / 2, sides=28)
    # Out through the opening, round the other room and back in.
    there = np.column_stack([line[:, 0], 0 * line[:, 0], line[:, 1] + middle]) @ back + foot
    outline = np.array(outline)
    from_way = (np.column_stack([outline[:, 0], 0 * outline[:, 0], outline[:, 1]]) - foot) @ back.T
    gone = np.flatnonzero((np.abs(from_way[:, 0]) < 0.95) & (from_way[:, 2] < 2.5) & (from_way[:, 2] > 0))
    sides = [np.array([x, 0, 0.8]) @ back + foot for x in (-0.95, 0.95)]
    whole = [*outline[:gone[0]], sides[0][[0, 2]], *there[:, [0, 2]], sides[1][[0, 2]], *outline[gone[-1] + 1:]]
    return rim, np.round(whole, 3).tolist(), obstacles


def room(kit, helper, era=2):
    materials(kit)
    kit.material("era", ERA_COLORS[era])
    # Clear to the light, but place.ts paints the sky itself on it: through glass one would see the back of the hall.
    kit.material("sky", "#dfeaf0", alpha=0.06, fine=0.05)
    kit.material("ground", GROUNDS[era], "room/carpet-albedo.jpg", 1.4)
    kit.material("raised", "#c9cbc6", "room/tile-albedo.jpg", 2.4)  # the lifted floor of a machine room, plates of 60 cm
    keys = helper.keys(era)
    keys = sorted(keys, key=lambda key: (helper.by_key[key]["year"], helper.by_key[key]["id"] not in FACES_DOOR))
    here = {helper.by_key[key]["id"]: key for key in keys}
    for first, second in NEIGHBOURS.items():
        if first in here and second in here:
            keys.remove(here[second])
            keys.insert(keys.index(here[first]) + 1, here[second])
    own = next((key for key in keys if helper.by_key[key]["id"] in OWN_ROOM), None)
    if own:
        there = OWN_ROOM[helper.by_key[own]["id"]]
        keys = [key for key in keys if helper.by_key[key]["id"] not in there.ids()]
    free = [key for key in keys if helper.by_key[key]["id"] in helper.open]
    rows = {k for key in free for k in BESIDE.get(helper.by_key[key]["id"], ()) if k in keys}
    sides = {key: [(other, *where) for name, *where in AT_SIDE.get(helper.by_key[key]["id"], ())
                   for other in keys if helper.by_key[other]["id"] == name] for key in free}
    apart = {*free, *(other for row in sides.values() for other, *_ in row)}
    apart |= {partner(helper, key) for key in keys} - {None}
    keys = [key for key in keys if key not in apart | rows]
    pairs = {key: (key, *also) for key in keys
             if (also := tuple(k for k in WITH_IT.get(helper.by_key[key]["id"], ()) if k in keys))}
    keys = [key for key in keys if not any(key in pair[1:] for pair in pairs.values())]
    walls = {key for key in keys if key in pairs or helper.by_key[key]["id"] in {*helper.towers, *helper.floor, *NEIGHBOURS, *NEIGHBOURS.values()}}
    most = ISLANDS.get(era, 5)
    around, middle = share_out(keys, walls, most)
    if any(helper.by_key[key]["id"] in ON_TABLE for key in middle):
        around, middle = share_out(keys, walls | {key for key in keys if helper.by_key[key]["id"] in ON_TABLE}, most)
    around = [pairs.get(key, key) for key in around]
    giants = len(free) > 1
    if giants:  # more wall than its machines need: a bench between each two
        if len(free) > len(GIANTS_AT):
            raise ValueError(f"no place for {free[len(GIANTS_AT):]}")
        around = [one for key in around for one in (key, None)][:-1]
    for key in free:
        if (row := tuple(k for k in BESIDE.get(helper.by_key[key]["id"], ()) if k in rows)):
            at = BESIDE_AT[helper.by_key[key]["id"]]
            around[at:at + giants] = [row]  # among giants instead of a bench
    if own:
        around.insert(len(around) // 2, own)
    niches, lobby = len(around), (GIANTS_LOBBY if giants else LOBBY) + FURTHER.get(era, 0.0)
    bays = [Bay(way=True) if own and key == own
            else Bay(row=[floor_box(helper, one) for one in key]) if isinstance(key, tuple)
            else Bay(helper.floor.get(helper.by_key[key]["id"]), niches > 9 and not giants, helper.behind.get(key, 0.0),
                     table=taken(helper, key))
            if key else Bay(bench=True) for key in around]
    for key, bay in zip(around, bays):
        if isinstance(key, str):
            bay.deep -= FORWARD.get(helper.by_key[key]["id"], 0.0)
    plan = Plan(bays, GIANTS if giants else None)
    shell = room_shell(plan, bays)
    shell.draw(kit, "shell", columns=17)
    stops = [entrance_stop(plan.z - 1.0)]
    for k, key in enumerate(around):
        if not bays[k].way:
            niche(kit, helper, stops, shell, k, key, bays[k])
    along = stops[1:]
    for k, holes in enumerate(shell.openings):
        for hole in holes[1:]:
            skylight(kit, shell, k, hole, 0.09, 0.5, 0.012, "sky", 0.65)
    # One to walk round stands before the door, and what else is in the middle moves back.
    back = -plan.z * 0.3 if free else 0.0
    obstacles = []
    if not giants:
        with kit.at(0, 0, back):
            obstacles.append([0, back, (island(kit, helper, stops, middle) if middle else seat(kit)) + 0.35])
    for key, (x, z, turn) in zip(free, GIANTS_AT if giants else [(0, plan.z * 0.36, 0)]):
        with kit.at(x, 0, z, turn):
            obstacles += centrepiece(kit, helper, stops, key)
        for other, dx, dz, turned_by in sides[key]:
            with kit.at(x + dx, 0, z + dz, turned_by):
                obstacles += centrepiece(kit, helper, stops, other, helper.by_key[other]["id"] not in SHARES_RUG)
    rims, outline = [lid(shell)], room_outline(plan, threshold := plan.z + lobby)
    if own:
        rim, outline, taken_there = own_room(kit, helper, stops, shell, around.index(own), own, plan, outline)
        rims.append(rim)
        obstacles += taken_there
    stand_clear(along, obstacles)
    eye(kit, shell, 2.0, 3.88, "sky")
    pane = plan.x / 5.1
    kit.area(0, 4.45, 0, (0, -1, 0), 2.4 * pane, 3.4 * pane, 85 * pane**2, (0.82, 0.92, 1))  # daylight under the pane
    cornice(kit, shell)

    # The way back to the aula, behind the visitor.
    edge, _, _ = shell.outline(niches, shell.openings[niches][0])
    out = np.array([0.0, 0.0, 1.0])
    far = reveal(kit, "shell", edge, np.tile(out, (len(edge), 1)), 0.25, 0.5)
    end = far + out * (threshold - WALL - far[:, 2])[:, None]
    tube_between(kit, "shell", far, end)
    doorway(kit, end, out, "shell", ((1.0, 0.95, 0.88), 0.9))
    for lamp in [threshold - 1.3 - 3.2 * i for i in range(1 + round(FURTHER.get(era, 0.0) / 3.2))]:
        kit.area(0, 2.3, lamp, (0, -1, 0), 0.6, 0.6, 45, (1, 0.88, 0.72))
        turned(kit, "lamp", [(0, 2.32), (0.36, 2.32)], 0, lamp, sides=28)
        turned(kit, "white", [(0.36, 2.3), (0.41, 2.3), (0.41, 2.6)], 0, lamp, sides=28)

    # The floor runs on into the niches, and as a tongue to the doorway.
    turns = np.linspace(0, math.tau, 257)
    rows = [plan(turns, r, 0.0) for r in (0.01, 2.0, 4.0, 5.6)] + [plan.inside(turns, -0.95)]
    kit.grid("ground", rows, "up", plan=True)
    rim = rows[-1]
    near = rim[(np.abs(rim[:, 0]) < 1.9) & (rim[:, 2] > 0)]
    near = near[np.argsort(near[:, 0])]
    kit.grid("ground", [near, near * (1, 1, 0) + (0, 0, threshold)], "up", plan=True)

    # The aula's lane comes in, runs a loop and sends a branch to every niche.
    # A line at one distance from the wall would fold over itself in the corners of a small room.
    loop = plan(turns, ROOM_R, 0.0)[:, [0, 2]] * (1 - 1.68 / plan.x, 1 - 1.68 / plan.z)
    if giants:  # no loop: the lane leads in between them, and their own rugs fill the floor
        track(kit, [(0, threshold), (0, GIANTS_AT[2][1] + 3.4)], (1.3, 1.3))
    else:
        track(kit, loop, (0.5, 0.5))
        track(kit, [(0, threshold), (0, loop[128][1] + 0.27)], (1.3, 1.3))
    for k in range(niches):
        foot, into, _ = wall_frame(shell, k)
        more = max(0.0, FORWARD.get(helper.by_key[around[k]]["id"], 0.0)) if isinstance(around[k], str) else 0.0
        stop = (foot + into * (1.0 + more))[[0, 2]]
        if bays[k].way:
            track(kit, [loop[np.argmin(np.linalg.norm(loop - stop, axis=1))], (foot - into * (WAY_LONG + there.size[1] - there.lane))[[0, 2]]], (1.3, 1.3), y=UNDER, edge=None)
            continue
        if giants:
            if around[k]:
                pad(kit, *stop, 0.36)
            continue
        near = loop[np.argmin(np.linalg.norm(loop - stop, axis=1))]
        track(kit, [near, stop], (0.3, 0.3), y=UNDER, edge=None)
        pad(kit, *stop, 0.36)
    # The year stands on a ledge over the cornice, like the ones in the aula, so far
    # out that the letters clear the vault leaning in above it.
    height = 0.5 if niches > 9 else 0.4
    half = height * 0.33 * len(ERAS[era])
    bay = int(np.searchsorted(shell.seams, 0.0)) - 1
    vault = np.concatenate([shell.point(k, np.linspace(shell.seam(k, s), shell.seam(k + 1, s), 30), s)
                            for k in (bay - 1, bay, bay + 1)
                            for s in np.linspace(shell.reach(2.4), shell.length, 60)])
    # Where the vault swells it also comes down, so its height is asked and not how far up it is.
    front = max(z for x, y, z in vault if abs(x) < half + 0.1 and z < 0 and 2.5 < y < 2.72 + height) + 0.07
    wall = plan(0.0, ROOM_R, 0.0)
    ledge(kit, wall, 0.0, 2.56, half + 0.45, front + 0.12 - wall[2], 18, thick=0.45)
    k = ERA_ANGLES[era]
    views = {"entrance": ((0, EYE, plan.z - 1.0), (0, 1.35, 0), 66),
             "along": ((-plan.x * 0.57, EYE, plan.z * 0.49), (0.6, 1.2, -plan.z * 0.58), 62)}
    if own:
        far = -plan.z - WAY_LONG
        views |= {"way": ((0.9, EYE, -plan.z * 0.55), (0, 1.3, -plan.z), 66), "own": ((0, EYE, far + 0.2), (0, 1.2, far - 5), 66),
                  "back": ((-3.6, EYE, far - 8.4), (1.2, 1.2, far), 72)}
    return {
        "views": views,
        "signs": [{"text": ERAS[era], "pos": (0, 2.58 + height / 2, front), "rotY": 0, "height": height,
                   "color": "#8c1016", "depth": 0.06}],
        "sky": (1.6, 1.85, 2.15),
        "bounces": 6, "exposure": -0.85, "lid": rims, "screens": 2.1, "background": "#dfe8ef",
        "place": {"pos": (radial(k) * (TUNNEL_END + WALL + threshold)).tolist(), "rotY": -k},
        "walk": {"outline": outline, "obstacles": obstacles, "stops": stops,
                 "door": [0, threshold]},
    }


def look_to_card(stop):
    """Whoever stands close to a wide one looks a little towards its card, which would be out of the picture."""
    if card := stop.pop("card", None):
        look, stand = np.array(stop["look"])[[0, 2]], np.array(stop["stand"])
        ahead, beside = look - stand, np.array(card) - stand
        off = (math.atan2(*beside) - math.atan2(*ahead) + math.pi) % math.tau - math.pi
        turn = math.copysign(max(abs(off) - math.radians(27), 0.0), off)
        c, s = math.cos(turn), math.sin(turn)
        x, z = stand + (c * ahead[0] + s * ahead[1], c * ahead[1] - s * ahead[0])
        stop["look"] = [float(x), stop["look"][1], float(z)]


def stand_clear(stops, obstacles, gap=0.3):
    """Moves those who would stand in what is in the middle closer to what they look at."""
    for stop in stops:
        look, stand = np.array(stop["look"])[[0, 2]], np.array(stop["stand"])
        while any(math.hypot(*(stand - (x, z))) < r + gap for x, z, r in obstacles) and math.hypot(*(stand - look)) > 1.4:
            stand = stand + 0.05 * (look - stand) / math.hypot(*(look - stand))
        stop["stand"] = stand.tolist()
        look_to_card(stop)


def room_outline(plan, threshold):
    """As aula_outline, clockwise from the way in; the tops reach 0.46 m into the room."""
    turns = np.linspace(-math.pi, math.pi, 97)
    line = plan.inside(turns, 0.85)[:, [0, 2]]
    line = line[(np.abs(line[:, 0]) > 0.95) | (line[:, 1] < 0)]
    way = [(0.95, plan.z), (0.95, threshold - 0.6), (0.6, threshold - 0.2), (0.6, threshold + 0.4)]
    return np.round([*line, *way, *[(-x, z) for x, z in reversed(way)]], 3).tolist()
