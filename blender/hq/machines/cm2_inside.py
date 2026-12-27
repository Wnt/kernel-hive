"""Insides of the CM-2 in the machine's own frame: card cages with their boards, slides of the doors, air filter. The boards themselves are
in cm2_board.py, the backplanes, cables, supplies and fans in cm2_rear.py. Sources: cm2.sources.md, "Inside"."""

import bits
from machines import cm2_board as boards
from machines import cm2_board_layout as board_lay
from machines import cm2_layout as lay

FRONT, REAR = -674.0, -272.0  # y of the lamps' edge and the backplane edge of a board
W, D = board_lay.W, board_lay.D
LIFT = lay.CUBES[0][0] - lay.CUBES[1][0]  # from the upper cube to the lower one
MID = (lay.lamp_z(1, 0) + lay.lamp_z(1, lay.ROWS - 1)) / 2  # middle of the boards in an upper cube
SLOTS = [n for n in range(20) if n not in (8, 9, 10, 11)]  # processor boards; 0 is the outermost slot of a left tower
UC = 10


def kit(arts):
    return bits.Kit(arts["inside"]["flat"], {n: [r] for n, r in arts["inside"]["xt"].items()})


def slot_x(n, side=-1):
    """Slot n, counted from the left, of the left (side -1) or right front tower."""
    x = lay.FIRST_X + lay.SLOT * 19
    return -x + lay.SLOT * n if side < 0 else lay.FIRST_X + lay.SLOT * n


def stand(k, n, cube, side=-1):
    """Put the kit in the frame of a board in its slot: x down along the lamps, y to the rear, z out of its component side."""
    return k.at(slot_x(n, side) - 1.6, FRONT, MID + (0 if cube else LIFT), ry=90)


def cage(arts, x, cube, side=-1):
    """Card cage: frame, rails with the names of the slots, side strips with their screws, the backplane behind."""
    k = kit(arts)
    z = MID + (0 if cube else LIFT)
    cx = (slot_x(0, side) + slot_x(19, side)) / 2
    k.at(0, 0, z)
    for s in (-1, 1):
        k.box(14, 22, 500, "alu", cx + s * 214, FRONT - 4, -250)  # upright strips
        k.box(3, 420, 500, "black", cx + s * 222, (FRONT + REAR) / 2 + 6, -250, floor=True)
        for i in range(5):
            k.at(cx + s * 214, FRONT - 15, z - 208 + 104 * i, rx=90)
            k.tube([(4.4, 0), (4.4, 1.4), (3.2, 2.2)], "screw", "z", 10)
            k.box(6.4, 0.9, 0.1, "dark", 0, 0, 2.2)
        k.at(0, 0, z)
        for y in (FRONT - 4, -480, -290):
            k.box(414, 13, 4, "alu", cx, y, s * 242 - 2, floor=True)
        for n in range(20):  # guides the boards slide in
            for d in (-2.6, 2.6):
                k.box(1.4, 380, 5, "alu", slot_x(n, side) - 0.8 + d, -474, s * 238 - 2.5, floor=True)
        yf = FRONT - 11.2
        q = [
            (cx - 207, yf, s * 242 - 6.5),
            (cx + 207, yf, s * 242 - 6.5),
            (cx + 207, yf, s * 242 + 6.5),
            (cx - 207, yf, s * 242 + 6.5),
        ]
        k.box(414, 3, 13, "alu", cx, yf + 1.7, s * 242 - 6.5, floor=True)
        k.quad(q, "rail")
    k.box(440, 4, 486, "pcbback", cx, REAR + 22, -243, floor=True)
    for n in (8, 9, 10, 11):  # empty sockets for the four boards between the two blocks
        for i in range(3):
            k.box(9, 8, 142, "socket", slot_x(n, side) + 3, REAR + 17, (i - 1) * 147 - 71, floor=True)
            k.box(3, 0.4, 134, "dark", slot_x(n, side) + 3, REAR + 12.8, (i - 1) * 147 - 67, floor=True)
    return k.make(f"bits_cage_{cube}", x)


def lens(k, base, x, n):
    """Pointed lamp of a board in the cage."""
    k.m = base
    ring = [(x + 2.6 * bits.math.cos(6.2832 * i / n), 8.7, 6.3 + 2.6 * bits.math.sin(6.2832 * i / n)) for i in range(n)]
    v = k._add([*ring, (x, 4.4, 6.3)])
    for i in range(n):
        k.poly([v + i, v + (i + 1) % n, v + n], "lens")


def rack(arts, x, cube, away=(), side=-1):
    """The processor boards that stay in their cage, with their lamps; the one next to the gap shows its large parts."""
    k = boards.kit(arts)
    for n in SLOTS:
        if n in away:
            continue
        base = stand(k, n, cube, side).m.copy()
        boards.bare(k, "board", "olive", "olive_dark")
        k.box(415, 15, 2.6, "bar", 0, 10.5, boards.HEAD, floor=True)
        k.box(408, 6.5, 8.2, "socket", 0, 12, 1.7)
        if n % 5 == 2:
            k.box(62, 9, 0.2, "paper", -168, 9.5, boards.HEAD + 2.6)
        for s in (-1, 1):
            k.m = base @ bits.Matrix.Translation((s * (W / 2 - 17), 3, 5.8))
            k.tube([(3.4, 0), (3.4, 12)], "screw", "y", 8)
        for r in range(lay.ROWS):
            lens(k, base, (r - 15.5) * lay.STEP, 6 if cube else 4)
        if n == 7:
            boards.rough(k, base)
    return k.make(f"bits_rack_{cube}", x)


def slide(arts, x, cube, moving):
    """Telescopic slide under the cage: the fixed rail, or the inner one that carries the door."""
    k = kit(arts)
    z = lay.CUBES[cube][0] + 14
    k.at(-(lay.DOOR[0] + lay.DOOR[1]) / 2, 0, z)
    if moving:
        k.box(560, 1.3, 22, "steel", -30, -704.2, 14, floor=True)  # in the narrow room before the frame
        for s in (-1, 1):
            k.box(14, 1.6, 60, "black", s * 240 - 30, -704.2, 0, floor=True)
    else:
        k.box(590, 8, 46, "alu", 0, -683, 2, floor=True)
        for i in (-250, -90, 90, 250):
            k.box(8, 1, 8, "black", i, -687.3, 32, floor=True)
        k.box(600, 30, 50, "black", 0, -670, lay.CUBES[1][1] - lay.CUBES[1][0] - 90, floor=True)
    return k.make("bits_slide", x)


def back_face(k, x, y, z, w, h, rect):
    """Picture that looks to the rear (+y)."""
    k.quad(
        [(x + w / 2, y, z - h / 2), (x - w / 2, y, z - h / 2), (x - w / 2, y, z + h / 2), (x + w / 2, y, z + h / 2)],
        rect,
    )


def smooth(pts, per=4):
    """Points of a soft curve through `pts`."""
    p = [bits.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, p[-2]]


def air_filter(arts, x):
    k = kit(arts)
    k.at(0, 0, 0)
    k.box(570, 400, 5, "foam", -297, -432, 52, floor=True)
    for s in (-1, 1):
        k.box(570, 8, 14, "steel", -297, -432 + s * 200, 48, floor=True)
        k.box(8, 400, 14, "steel", -297 + s * 283, -432, 48, floor=True)
    return k.make("bits_filter", x)
