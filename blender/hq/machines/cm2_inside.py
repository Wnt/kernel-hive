"""Insides of the CM-2 in the machine's own frame: card cages and boards of the front left tower, backplanes, cables and power box of the
front right one, fans and filter of a base. Every function fills a bits.Kit and gives back its mesh. Sources: cm2.sources.md, "Inside"."""

import random

import bits
from machines import cm2_inside_art as art
from machines import cm2_layout as lay

FRONT, REAR = -674.0, -272.0  # y of the lamps' edge and the backplane edge of a board
W, D = art.W, art.D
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


def lamps(k, plain=True):
    """Row of lamps on the front edge, above the component side."""
    h = 9.0
    k.box(415, 7, h, "black", 0, 3.5, 1.6)
    if plain:
        a, b = -W / 2, W / 2
        u0, v0, u1, v1 = k.rects["edge"][0]
        n = k._add([(a, -0.2, 1.6), (b, -0.2, 1.6), (b, -0.2, 1.6 + h), (a, -0.2, 1.6 + h)])
        k.poly([n, n + 1, n + 2, n + 3], [(u0, v1), (u0, v0), (u1, v0), (u1, v1)])
        return
    for r in range(lay.ROWS):
        x = (r - 15.5) * lay.STEP
        k.box(11.4, 1.6, h - 1, "socket", x, -0.8, 2.1)
        keep = k.m
        k.m = keep @ bits.Matrix.Translation((x, -0.8, 6.4)) @ bits.Matrix.Rotation(bits.math.radians(90), 4, "X")
        k.tube([(2.5, 0), (2.5, 2.4), (1.5, 4.2)], "lens", "z", 8)
        k.m = keep


def plain_board(k, back="pcbback"):
    k.box(W, D, 1.6, "pcbedge", 0, D / 2, 0, top="board")
    n = k._add([(-W / 2, 0, -0.1), (W / 2, 0, -0.1), (W / 2, D, -0.1), (-W / 2, D, -0.1)])
    k.poly([n + 3, n + 2, n + 1, n], back)


def full_board(arts, x, n, cube):
    """The board that is drawn out, with its parts."""
    k = kit(arts)
    stand(k, n, cube)
    plain_board(k)
    lamps(k, plain=False)
    for kind, px, py, w, h in art.GRID:
        px -= W / 2
        if kind in ("gold", "lid"):
            k.box(w, h, 3.4, "purple" if kind == "gold" else "chip", px, py, 1.7)
            s = 0.62 if kind == "gold" else 0.5
            k.box(w * s, h * s, 0.6, "gold" if kind == "gold" else "vlsi", px, py, 5.1)
        elif kind == "vlsi":
            k.box(w, h, 3.0, "socket", px, py, 1.7)
            k.box(w * 0.82, h * 0.82, 0.8, "vlsi", px, py, 4.7)
        elif kind == "simm":
            k.box(w, 2.0, 7, "simm", px, py, 1.7)
            for i in range(8):
                k.box(9, 2.2, 5, "chip", px + (i - 3.5) * w / 8.2, py - 1.9, 2.4)
        elif kind == "res":
            k.box(w, h, 2.6, "resistor", px, py, 1.7)
        else:
            k.box(w, h, 4.2, "chip", px, py, 1.7)
    for s in (-1, 1):  # stiffening bars with their clamps
        px = s * 216
        k.box(7, D - 18, 8, "black", px, D / 2, 1.7)
        for i in range(4):
            k.box(20, 9, 9.5, "black", px, 45 + i * 104, 1.7)
            k.box(5, 5, 1, "pin", px + s * 6.5, 45 + i * 104, 11.2)
    for i in range(3):  # connectors to the backplane
        k.box(144, 20, 13, "chip", (i - 1) * 147, D + 6, -1)
        k.box(140, 7, 3, "pin", (i - 1) * 147, D - 7.5, 1.7)
    return k.make("bits_board", x)


def sequencer(arts, x, cube):
    """The green board in the slot marked UC0; only its edge shows in the pictures, its parts are an estimate."""
    k = kit(arts)
    stand(k, UC, cube)
    k.box(W, D, 1.6, "greenedge", 0, D / 2, 0, floor=True)
    rnd = random.Random(3)
    for r in range(13):
        for c in range(12):
            if rnd.random() < 0.9:
                k.box(rnd.choice((20, 26, 30)), 7, 4, "chip", (c - 5.5) * 35, 34 + r * 26, 1.7)
    for i in range(3):
        k.box(144, 20, 13, "chip", (i - 1) * 147, D + 6, -1)
    k.box(400, 5, 8, "steel", 0, 2.5, 1.7)
    return k.make("bits_uc", x)


def cage(arts, x, cube, away=(), side=-1):
    """Card cage with its rails, the backplane behind it and all the boards but those in `away`."""
    k = kit(arts)
    z = MID + (0 if cube else LIFT)
    cx = (slot_x(0, side) + slot_x(19, side)) / 2
    k.at(0, 0, z)
    for s in (-1, 1):
        k.box(14, 22, 500, "alu", cx + s * 214, FRONT - 4, -250)  # upright strips
        k.box(3, 420, 500, "black", cx + s * 222, (FRONT + REAR) / 2 + 6, -250, floor=True)
        for y in (FRONT - 4, -480, -290):
            k.box(414, 13, 4, "alu", cx, y, s * 242 - 2, floor=True)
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
    for n in SLOTS:
        if n not in away:
            stand(k, n, cube, side)
            plain_board(k)
            lamps(k)
    return k.make(f"bits_cage_{cube}", x)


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


def rear(arts, x, cube):
    """Backplane of a cube of the front right tower, seen from the middle of the machine, before the closed cage."""
    k = kit(arts)
    z = MID + (0 if cube else LIFT)
    cx = (slot_x(0, 1) + slot_x(19, 1)) / 2
    k.at(0, 0, z)
    k.box(452, 420, 500, "dark", cx, (FRONT + REAR) / 2 + 2, -250, floor=True)
    k.box(440, 5, 484, "pcbback", cx, REAR + 22, -242, floor=True)
    back_face(k, cx, REAR + 24.8, 0, 440, 484, "backplane")
    for s in (-1, 1):
        k.box(470, 10, 8, "alu", cx, REAR + 24, s * 246 - 4, floor=True)
    return k.make(f"bits_backplane_{cube}", x)


def uprights(arts, x):
    """Perforated uprights with tan strips at the open side."""
    k = kit(arts)
    k.at(0, 0, 0)
    for px in (lay.WALL_X + 20, lay.FRAME_X - 20):
        for z0, z1 in ((146, 795), (915, 1555)):
            k.box(34, 5, z1 - z0, "black", px, -lay.WALL_Y - 4, z0, floor=True)
            k.box(9, 1.6, z1 - z0 - 40, "tan", px + 7, -lay.WALL_Y - 0.9, z0 + 20, floor=True)
            for i in range(round((z1 - z0) / 32) - 1):
                k.box(6, 0.4, 6, "dark", px - 8, -lay.WALL_Y - 1.4, z0 + 20 + 32 * i, floor=True)
    return k.make("bits_uprights", x)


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


def strip(k, pts, across, rect, thick=1.6):
    """Flat cable along `pts`, both sides printed; `across` is half its width as a vector."""
    a, p = bits.Vector(across), smooth(pts)
    u0, v0, u1, v1 = k.rects[rect][0]
    du, dv = (u1 - u0) * 0.06, (v1 - v0) * 0.06
    u0, v0, u1, v1 = u0 + du, v0 + dv, u1 - du, v1 - dv
    off = bits.Vector((0, thick, 0))
    for i, (q, r) in enumerate(zip(p, p[1:], strict=False)):
        for s in (1, -1):
            n = k._add([q - a + off * (s > 0), q + a + off * (s > 0), r + a + off * (s > 0), r - a + off * (s > 0)])
            uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)] if i % 2 else [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
            idx = [n, n + 1, n + 2, n + 3]
            k.poly(idx if s < 0 else idx[::-1], uv if s < 0 else uv[::-1])


def round_cables(arts, x):
    """Grey round cables from the upper backplane to the lower one."""
    k = kit(arts)
    k.at(0, 0, 0)
    rnd = random.Random(12)
    y = REAR + 27
    for i in range(13):
        a = 535 - 11.5 * i
        t = rnd.uniform(-8, 8)
        b = 520 - 9 * i + t
        k.wire(
            smooth(
                [
                    (a, y, 1395),
                    (a - 2, y + 55, 1330),
                    (b, y + 88 + 1.5 * t, 1080),
                    (b + 4, y + 96 + t, 850),
                    (a - 10, y + 60, 690),
                    (a - 6, y, 600),
                ]
            ),
            4.6,
            "grey",
            6,
        )
        k.box(9, 16, 34, "yellow" if i % 3 else "white", a, y + 8, 1390)
        k.box(9, 14, 30, "white", a - 6, y + 7, 575)
    return k.make("bits_round", x, 70)


def ribbons(arts, x):
    """Grey flat cables, folded between the two cubes."""
    k = kit(arts)
    k.at(0, 0, 0)
    y = REAR + 27
    for i in range(9):
        a = 350 - 22 * i
        k.box(10, 14, 60, "white", a, y + 7, 1370)
        k.box(10, 14, 60, "white", a, y + 7, 560)
        zig = 14 if i % 2 else -14
        strip(k, [(a, y + 12, 1400), (a - 4, y + 34, 1290), (a + 6, y + 44, 1080), (a - 10, y + 52 + zig, 960), (a + 8, y + 50 - zig, 890), (a - 8, y + 52 + zig, 820), (a + 2, y + 38, 720), (a, y + 12, 590)], (6, 9, 0), "ribbon")  # fmt: skip
    return k.make("bits_ribbons", x, 50)


def straps(arts, x):
    """Brown braided straps that bring the current from the power box."""
    k = kit(arts)
    k.at(0, 0, 0)
    y = REAR + 30
    for pts in (
        [(556, y, 1470), (552, y + 60, 1300), (560, y + 100, 900), (520, y + 118, 420), (450, y + 122, 262)],
        [
            (372, y, 1470),
            (380, y + 70, 1360),
            (392, y + 112, 1050),
            (384, y + 122, 700),
            (398, y + 124, 400),
            (400, y + 122, 262),
        ],
        [(300, y, 640), (326, y + 96, 560), (350, y + 120, 380), (350, y + 122, 262)],
    ):
        strip(k, pts, (13, 0, 0), "braid", 3.5)
    return k.make("bits_straps", x, 50)


def power_box(arts, x):
    """Box with the breakers in the foot of the tower, open side."""
    k = kit(arts)
    k.at(0, 0, 0)
    k.box(350, 100, 84, "zinc", 380, -112, 146, floor=True)
    back_face(k, 380, -61.6, 188, 350, 84, "breakers")
    for px in (350, 400, 450):
        k.box(30, 8, 34, "steel", px, -112, 230)
    return k.make("bits_power_box", x)


def supplies(arts, x):
    """Four power supplies in the rear of the base, plain boxes as in the maker's section."""
    k = kit(arts)
    k.at(0, 0, 0)
    for i in range(2):
        for j in range(2):
            px, pz = 155 + 285 * i, 18 + 60 * j
            k.box(276, 140, 56, "steel", px, -76, pz, floor=True)
            for n in range(16):
                k.box(3, 0.5, 34, "dark", px - 100 + 9 * n, -5.8, pz + 11, floor=True)
    return k.make("bits_supplies", x)


def fans(arts, x):
    """Three fans that blow up through the boards."""
    k = kit(arts)
    k.at(0, 0, 0)
    for i in range(3):
        px = -(110 + 188 * i)
        k.box(176, 176, 38, "fan", px, -535, 86, top="fan", floor=True)
        k.box(176, 176, 38, "fan", px, -345, 86, top="fan", floor=True)
    return k.make("bits_fans", x)


def air_filter(arts, x):
    k = kit(arts)
    k.at(0, 0, 0)
    k.box(570, 400, 5, "foam", -297, -432, 52, floor=True)
    for s in (-1, 1):
        k.box(570, 8, 14, "steel", -297, -432 + s * 200, 48, floor=True)
        k.box(8, 400, 14, "steel", -297 + s * 283, -432, 48, floor=True)
    return k.make("bits_filter", x)
