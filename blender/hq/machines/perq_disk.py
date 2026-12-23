"""The 14-inch disk of the PERQ, Shugart SA4000 series, and the floppy drive's chassis. Sources: perq.sources.md, "Inside".

Logic side: s runs forward from the rear edge, t down from the top edge, h out from the rim. Platter side: a runs back from
the front edge, b up from the lower edge, d out from the pan."""

import math
import random

import geo
import inside

from machines import perq_inside as pin
from machines import perq_layout as lay

OUT, IN = lay.PAN
REAR, TOP = lay.DISK_REAR, lay.DISK_TOP
W, H = lay.DISK_W, lay.DISK_H


def logic(arts):
    return pin.Set(arts["in_uv"], arts["in"], (0, -1, 0), (0, 0, 1), (-1, 0, 0), (OUT, REAR, TOP))


def platter(arts):
    return pin.Set(arts["in_uv"], arts["in"], (0, 1, 0), (0, 0, 1), (1, 0, 0), (IN, REAR - W, TOP - H))


def slab(k, s0, t0, s1, t1, h0, h1, col, top=None, taper=0.0):
    k.at((s0 + s1) / 2, -(t0 + t1) / 2).box(s1 - s0, t1 - t0, h1 - h0, col, z=h0, top=top, taper=taper)


def ring(k, prof, col, n=40):
    """Open turned surface round the frame's origin."""
    rows = [
        k._add([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])
        for r, z in prof
    ]
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)


def stadium(p, q, r, n=12):
    """Outline round two points, counter-clockwise in a frame whose y points up."""
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    out = [
        (q[0] + r * math.cos(a - math.pi / 2 + math.pi * i / n), q[1] + r * math.sin(a - math.pi / 2 + math.pi * i / n))
        for i in range(n + 1)
    ]
    return out + [
        (p[0] + r * math.cos(a + math.pi / 2 + math.pi * i / n), p[1] + r * math.sin(a + math.pi / 2 + math.pi * i / n))
        for i in range(n + 1)
    ]


def skin(k, loops, col, cap=True):
    rows = [k._add(lp) for lp in loops]
    n = len(loops[0])
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)
    if cap:
        k.poly([rows[-1] + i for i in range(n)], col)


def pan(k):
    """Cast pan: plate, rim, ribs, bosses, the two raised boxes over the heads."""
    slab(k, 0, 0, W, H, -34, -20, "cast")
    k.poly([len(k.v) - 5, len(k.v) - 6, len(k.v) - 7, len(k.v) - 8], "cast")  # the side towards the platters
    for s0, t0, s1, t1 in ((0, 0, W, 6), (0, H - 6, W, H), (0, 6, 6, H - 6), (W - 6, 6, W, H - 6)):
        slab(k, s0, t0, s1, t1, -20, 0, "cast")
    for s0, t0, s1, t1 in (
        (82, 6, 86, 112),
        (166, 6, 170, 30),
        (440, 6, 444, 250),
        (6, 139, 60, 143),
        (200, 139, 440, 143),
        (6, 250, 470, 254),
        (538, 190, 542, 416),
    ):
        slab(k, s0, t0, s1, t1, -20, -5, "cast")
    for s, t in ((9, 9), (W - 9, 9), (9, H - 9), (W - 9, H - 9), (226, 9), (424, 9)):
        k.at(s, -t).tube([(8, -20), (8, -1), (7, 0)], "cast", "z", 14)
        k.tube([(3, 0), (3, 1.6)], "aludark", "z", 8)
    for s0, t0, s1, t1, h in lay.CASTING:
        slab(k, s0, t0, s1, t1, -20, h, "cast", taper=4)


def motor(k, front):
    (s, t), _, _ = lay.BELT
    if front:
        k.at(s, -t).tube([(49, -20), (49, -3), (46, 0), (30, 1), (28, 3), (12, 3)], "cast", "z", 40)
        for a in (55, 175, 295):  # its three feet with screws
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.at(s + 49 * c, -t + 49 * q, rz=a).box(26, 13, 6, "cast", z=-3, taper=1)
            k.at(s + 52 * c, -t + 52 * q).tube([(5, 3), (5, 5.4), (3.4, 6.4)], "tin", "z", 12)
        k.at(s, -t).tube([(9, 3), (9, 12), (16, 12), (15, 20), (16, 27), (6, 27), (6, 30.5)], "aludark", "z", 28)
        return
    a, b = W - s, H - t
    k.at(a, b).tube(
        [(49, 0), (49, 46, "aludark"), (49.5, 46, "aludark"), (49.5, 60, "aludark"), (46, 65, "aludark"), (12, 65)],
        "motor",
        "z",
        40,
    )
    for i in range(4):  # slots of the cast cap: dark fields between its arms
        q = [math.radians(90 * i + d) for d in (18, 45, 72)]
        p = [(r * math.cos(x), r * math.sin(x), 65.15) for r, seq in ((15, q), (28, q[::-1])) for x in seq]
        n = k._add(p[:3][::-1] + p[3:][::-1])
        k.poly([n + j for j in range(6)], "black")
    k.tube([(10, 65), (10, 67), (8, 68)], "aludark", "z", 20)
    for a in (100, 280):
        c = math.radians(a)
        m = k.m
        k.m = m @ pin.bits.Matrix.Translation((41 * math.cos(c), 41 * math.sin(c), 65))
        k.tube([(4, 0), (4, 1.4), (2.6, 2.2)], "tin", "z", 10)
        k.m = m


def actuator(k, names):
    """Parts of the driver board: heat sink bar with eight transistors, big transistor, five rows of small parts and chips."""
    s0, t0, _, _ = lay.ACTUATOR
    h = 7.6
    slab(k, 267, 16, 427, 24, h, h + 21, "heatpurple")
    slab(k, 267, 24, 427, 45, h, h + 2, "heatpurple")
    for i in range(8):
        s = 277.5 + i * 18.4
        slab(k, s - 5.4, 27.0, s + 5.4, 33.6, h + 2, h + 3.4, "tin")
        slab(k, s - 7.0, 33.6, s + 7.0, 46.6, h + 2, h + 6.6, "transistor")
        k.at(s, -30.4).tube([(3.4, h + 3.4), (3.4, h + 5), (2.4, h + 5.6)], "tin", "z", 8)
        for q in (-4, 0, 4):
            slab(k, s + q - 0.6, 46.6, s + q + 0.6, 52.6, h + 2, h + 2.8, "tin")
        k.at(s, -56.8, h).axial(6.6, 1.5, 11, "black", n=6)
        k.at(s + 1, -61.2, h).axial(6.6, 1.5, 11, "brownres", n=6)
    k.at(222.5, -58.7).tube([(13, h), (13, h + 1.5), (10, h + 1.5), (10, h + 8), (9, h + 9)], "crystal", "z", 24)
    for j, t in enumerate((71, 90, 108, 126)):
        for i in range(6):
            pin.chip(k.at(268 + i * 28.5 + (j % 2) * 3, -t, h), 14 if (i + j) % 3 else 16, 3, names)
        for i in range(5):
            k.at(282.4 + i * 28.5 + (j % 2) * 3, -t, h, rz=90).axial(6, 1.2, 10, "brownres", n=5)
    slab(k, 422, 70, 444, 88, h, h + 9, "molex")
    slab(k, 422, 98, 446, 110, h, h + 9, "black")
    for s, t in ((206, 17), (433, 17), (206, 130), (433, 130)):
        k.at(s, -t).tube([(4, h), (4, h + 1.8), (2.6, h + 2.6)], "tin", "z", 10)
    slab(k, 212, 26, 234, 42, h, h + 8, "molex")


def boards(m, arts):
    b = pin.Set({"edge": arts["in_boards"]["edge"]}, {}, (0, -1, 0), (0, 0, 1), (-1, 0, 0), (OUT, REAR, TOP))
    for name, rect, h in (
        ("left", lay.LOGIC["left"], 1.0),
        ("mid", lay.LOGIC["mid"], 15.0),
        ("right", lay.LOGIC["right"], 9.0),
        ("act", lay.ACTUATOR, 6.0),
    ):
        s0, t0, s1, t1 = rect
        slab(b, s0, t0, s1, t1, h, h + 1.6, "edge", floor_top(arts["in_boards"][name], b))
    return b.make("bits_logic", m["boards"])


def floor_top(rect, k):
    """`Kit.box` takes the name of a picture for its top: register the rectangle under a name of its own."""
    name = f"r{len(k.rects)}"
    k.rects[name] = (rect,)
    return name


def logic_side(k, names):
    r = random.Random(4)
    for t in range(268, 400, 19):  # parts side of the first logic board, as far as it shows
        for i in range(4):
            if r.random() < 0.9:
                pin.chip(k.at(60 + i * 24.5 + 1, -t, 2.6), r.choice((14, 14, 16)), 3, names)
            k.at(48 + i * 24.5, -t, 2.6, rz=90).axial(6, 1.2, 10, r.choice(("brownres", "tan")), n=5)
    slab(k, 9, 264, 24, 341, -2, 8, "latchgrey")
    slab(k, 9.6, 268, 9.0, 337, 0, 6, "black")
    for s, t in (
        (340, 280),
        (340, 390),
        (510, 390),
        (424, 280),
        (448, 290),
        (478, 290),
        (440, 330),
        (476, 332),
        (436, 378),
        (470, 380),
    ):
        k.at(s, -t).tube([(3.8, 10.6), (3.8, 12.2), (2.6, 13)], "tin", "z", 10)
    for s, t in ((156, 272), (317, 272), (156, 412), (317, 412)):
        k.at(s, -t).tube([(3.2, -20), (3.2, 15)], "natural", "z", 8)
        k.tube([(3.2, 16.6), (3.2, 19)], "natural", "z", 8)
    for s, t in ((324, 266), (515, 400), (324, 400), (206, 16), (433, 130)):
        k.at(s, -t).tube([(3.2, -20), (3.2, 6)], "natural", "z", 6)
    # finned heat sink
    s0, t0, s1, t1 = lay.SINK
    slab(k, s0, t0, s1, t1, -20, 4, "alu")
    for i in range(17):
        s = s0 + 1.4 + i * (s1 - s0 - 2.8) / 16
        slab(k, s - 1.1, t0, s + 1.1, t1, 4, 28, "alu", taper=0.2)
    # damper on its shaft, plain as in the Three Rivers machine
    s, t, q = lay.DAMPER
    k.at(s, -t).tube([(q, 4), (q, 6), (q, 28), (q - 1.5, 30), (q - 2, 30), (16, 30)], "belt", "z", 48)
    k.tube([(30, 30), (30, 30.4), (28, 30.6)], "hub", "z", 40)
    k.tube([(11, 30.6), (11, 31.6), (7, 31.9)], "hubdark", "z", 24)
    slab(k, 482, 276, 502, 292, -20, 12, "black")
    k.at(527, -202).tube([(6.5, -20), (6.5, 8), (5, 10)], "red", "z", 16)
    # box with the locking screw's label
    s0, t0, s1, t1 = lay.LOCKBOX
    slab(k, s0, t0, s1, t1, -20, 4, "black")
    slab(k, s0 + 3, t0 + 13, s1 - 3, t1 - 2, 4, 24, "black", taper=1)
    k.at().quad(
        [(s0 + 8, -t1 + 12, 24.1), (s1 - 5, -t1 + 12, 24.1), (s1 - 5, -t0 - 18, 24.1), (s0 + 8, -t0 - 18, 24.1)], "lock"
    )
    # starting capacitor, its clip, small blue capacitor, plug on its bracket
    s0, t0, s1, t1 = lay.STARTER
    q = (s1 - s0) / 2
    k.at((s0 + s1) / 2, 0, -2).tube([(q - 2, -t1), (q, -t1 + 2), (q, -t0 - 3), (q - 3, -t0)], "black", "y", 28)
    u0, v0, u1, v1 = k.rects["starter"][0]
    n = k._add(
        [
            (q * math.sin(a) * 1.006, y, q * math.cos(a) * 1.006)
            for y in (-t1 + 5, -t0 - 6)
            for a in (-1.0, -0.5, 0.0, 0.5, 1.0)
        ]
    )
    for i in range(4):
        x0, x1 = v1 - (v1 - v0) * i / 4, v1 - (v1 - v0) * (i + 1) / 4
        k.poly([n + i, n + i + 1, n + i + 6, n + i + 5], [(u0, x0), (u0, x1), (u1, x1), (u1, x0)])
    slab(k, 18, 60, 58, 68, -20, 14, "zincplate")
    s0, t0, s1, t1 = lay.XCAP
    slab(k, s0 + 4, t0, s1 + 4, t1, -20, 2, "blue")
    s0, t0, s1, t1 = lay.MOLEX
    slab(k, s0 + 17, t0 - 5, s0 + 19, t1 + 5, -20, 29, "zincplate")
    slab(k, s0 + 19, t0, s1 - 6, t1, 6, 27, "molex")
    # maker's plate, without its number
    a, b, c, d = 192, 168.5, 219, 218
    k.at().quad([(a, -d, 12.2), (c, -d, 12.2), (c, -b, 12.2), (a, -b, 12.2)], "rating")
    # flat cable from the heads down behind the middle board
    pin.strip(k.at(), [(263, -160, 12.4), (263, -240, 12.4), (263, -256, 10), (263, -280, 8)], (1, 0, 0), 29, "ribbon")


def harness(k):
    """Leads from the driver board over the motor to the rear edge and down to the plug."""
    k.at()
    for i, c in enumerate(("worange", "worange", "purple", "worange", "wyellow", "blue")):
        q = i * 2.7
        p = [
            (224 + i, -36, 15),
            (204, -24 + q * 0.7, 24),
            (160, -11 + q * 0.5, 26),
            (110, -8 + q * 0.3, 25),
            (72, -16 + q * 0.2, 24),
        ]
        p += [
            (64 - q * 0.3, -40, 22 - q * 0.6),
            (63 - q * 0.3, -90, 20 - q * 0.6),
            (56, -122, 18 - q * 0.2),
            (40, -127 - q, 16),
        ]
        inside.cable(k, p, 1.35, c, 5, 4)
    for s, t, turn in ((150, 11, 0), (62.5, 62, 90)):
        k.at(s, -t - 2, 18, rz=turn).box(2.6, 17, 13, "wtie", z=-2)
    k.at()
    for i, c in enumerate(("wgreen", "wbrown", "blue")):
        inside.cable(
            k,
            [
                (40, -138 - i, 14),
                (52, -140 - i * 2, 12),
                (70, -128 - i * 3, 0),
                (84 + i * 3, -112, -6),
                (92 + i * 3, -98, -8),
            ],
            1.2,
            c,
            5,
            4,
        )


def brackets(k):
    """Shock mounts on their zinc angles; frame coordinates."""
    for s in lay.MOUNTS:
        y = REAR - s
        for lo in (True, False):
            z = 82.0 if lo else 444.4
            k.at(IN + 0.8, y, z - 14 if not lo else z).box(1.6, 26, 16, "zincplate", floor=True)
            k.at(IN + 24, y, z).box(48, 26, 1.8, "zincplate", floor=True)
            k.at(IN + 33, y).tube([(9, 66.5), (9, 81.8)] if lo else [(9, 446.4), (9, 461.8)], "mounts", "z", 20)
            k.tube([(4.4, 84), (4.4, 87)] if lo else [(4.4, 441), (4.4, 444.3)], "tin", "z", 6)
            k.at(IN + 1.6, y, z + (8 if lo else -7), ry=90).screw(3.4)


def cover_line(r=0.0, n=20):
    """Outline of the smoked cover, `r` larger or smaller all round: round the platters, straight down in front and cut at the lower corner over the arm, a
    corner at the head box in the rear."""
    a0, b0 = lay.HUB
    q = lay.COVER_R + r
    pts = [
        (a0 + q * math.cos(math.radians(a)), b0 + q * math.sin(math.radians(a)))
        for a in (28 + (180 - 28) * i / n for i in range(n + 1))
    ]
    pts += [(20 - r, 150), (20 - r, 104 - r / 2), (72 - r / 2, 40 - r), (100, 38 - r), (150, 38 - r)]
    pts += [(a0 + q * math.cos(math.radians(a)), b0 + q * math.sin(math.radians(a))) for a in (270, 280, 290, 300)]
    x, y0, y1 = 510 + r, 168 - r, 296 + r
    pts += [
        (x - 14, y0 - 6),
        (x - 4, y0 + 2),
        (x, y0 + 14),
        (x, y1 - 14),
        (x - 4, y1 - 4),
        (x - 14, y1),
        (396, y1),
        (a0 + q * math.cos(math.radians(28)) + 12, y1 + 3),
    ]
    return pts


def smoked(m, arts):
    """The transparent cover, open at the pan, with its caution label and a clear print on the hub."""
    loops = [[(a, b, d) for a, b in cover_line(r)] for r, d in ((0, 9), (0, 58), (-2, 64), (-7, 68))]
    k = pin.Set({"smoke": (0.5, 0.5)}, {}, (0, 1, 0), (0, 0, 1), (1, 0, 0), (IN, REAR - W, TOP - H))
    skin(k, loops, "smoke")
    ring(k.at(*lay.HUB), [(83, 68), (85, 70), (88, 70), (90, 68)], "smoke", 48)
    b = platter(arts)
    b.at(470, 232, 68.15, rz=-90).label("cover", 76, 34)
    for a in (135, 180, 225, 340):  # clips at the edge
        c = math.radians(a)
        b.at(lay.HUB[0] + 187 * math.cos(c), lay.HUB[1] + 187 * math.sin(c), rz=a).box(9, 10, 34, "zincplate", z=10)
    return [k.make("bits_smoke", m["smoke"]), b.make("bits_coverlabel", m["bits"])]


def platter_side(k):
    """What lies under the smoked cover: gasket, platter, clamp, spindle, arm."""
    k.at()
    skin(k, [[(a, b, d) for a, b in cover_line(r)] for r, d in ((7, 0), (7, 7), (5, 9))], "castdark")
    a, b = lay.HUB
    k.at(a, b).tube([(177.8, 30), (177.8, 32)], "platter", "z", 72)
    k.tube([(60, 9), (60, 30)], "aludark", "z", 32)
    ring(k, [(79, 32), (79, 36), (76, 38), (62, 38), (58, 41), (52, 41), (48, 38), (34, 38), (33, 44)], "hub", 56)
    k.tube([(33, 44), (31, 52), (26, 54), (24, 60), (9, 61), (8, 64)], "hubdark", "z", 32)
    for r0, z, turn, col in ((70, 38, 10, "black"), (55, 41, 40, "hub")):
        for i in range(6):
            c = math.radians(60 * i + turn)
            k.at(a + r0 * math.cos(c), b + r0 * math.sin(c)).tube(
                [(4.6, z), (4.6, z + 1.2), (2.6, z + 2.4)], col, "z", 10
            )
    # arm over the lower front of the platter
    k.at(58, 196).box(44, 15, 3, "aludark", z=38)
    k.at(96, 199).box(34, 8, 2, "alu", z=39)
    k.at(56, 140).box(13, 98, 3, "aludark", z=38, taper=0.4)
    k.at(66, 90).box(34, 28, 26, "aludark", z=9)
    for u, v in ((42, 197), (76, 197), (56, 178), (56, 108)):
        k.at(u, v).tube([(2.6, 41), (2.6, 42.4)], "tin", "z", 8)
    k.at().wire([(57, 170, 42.5), (60, 150, 45), (54, 126, 44), (57, 98, 42)], 0.8, "black", 4)
    k.at(440, 232).box(110, 96, 34, "castdark", z=9, taper=3)


def disk(m, arts):
    names = arts["in_tops"]["14/3/S00"]
    k = logic(arts)
    pan(k)
    motor(k, True)
    actuator(k, names)
    logic_side(k, names)
    harness(k)
    # spindle pulley and the flat belt round both
    p, q, _ = lay.BELT
    k.at(q[0], -q[1]).tube([(22, -20), (22, 12), (27, 12), (26.4, 20), (27, 27), (8, 27), (8, 29)], "aludark", "z", 32)
    a = math.atan2(-(q[1] - p[1]), q[0] - p[0])
    belt = [
        (q[0] + 27.4 * math.cos(a + x), -q[1] + 27.4 * math.sin(a + x))
        for x in (math.radians(-90 + 15 * i) for i in range(13))
    ]
    belt += [
        (p[0] + 16.4 * math.cos(a + x), -p[1] + 16.4 * math.sin(a + x))
        for x in (math.radians(90 + 15 * i) for i in range(13))
    ]
    skin(k.at(), [[(x, y, h) for x, y in belt] for h in (15, 24)], "black", False)
    skin(k, [[(x, y, h) for x, y in belt[::-1]] for h in (15, 24)], "black", False)
    b = platter(arts)
    motor(b, False)
    platter_side(b)
    f = pin.Set(arts["in_uv"], arts["in"])
    brackets(f)
    return [
        k.make("bits_disk", m["bits"]),
        b.make("bits_platters", m["bits"]),
        f.make("bits_mounts", m["bits"]),
        boards(m, arts),
    ]


def belt_guard(m, arts):
    """Black pressed cover over the belt, with its long slot and the yellow ring at the motor."""
    k = logic(arts)
    p, q, r = lay.BELT
    p, q = (p[0], -p[1]), (q[0], -q[1])
    u, v = ((x, -y) for x, y in lay.SLOTTED)
    k.at()
    n = 14
    loops = [
        (stadium(p, q, r, n), 13),
        (stadium(p, q, r, n), 27.4),
        (stadium(p, q, r - 0.9, n), 29.4),
        (stadium(p, q, r - 2.8, n), 30.2),
    ]
    loops += [
        (stadium(u, v, 12.4, n), 30.2),
        (stadium(u, v, 11.0, n), 29.4),
        (stadium(u, v, 9.6, n), 26.8),
        (stadium(u, v, 8.2, n), 26.2),
    ]
    skin(k, [[(x, y, h) for x, y in lp] for lp, h in loops], "belt")
    inner = [[(x, y, h) for x, y in stadium(p, q, r - 1.6, n)[::-1]] for h in (28.6, 13)]
    skin(k, inner[::-1], "black")
    k.at(*p, 30.3)
    inside.turned_top(k, 21.5, 0, "ring", 36)
    k.tube([(10.5, 0.1), (10.5, 1.0), (8.5, 1.4), (4, 1.4), (4, 3.4)], "aludark", "z", 24)
    k.at(q[0] - 3, q[1] + 8, 30.25).tube([(6.4, 0), (6.4, 0.1)], "castdark", "z", 16)
    k.at(q[0] - 14, q[1] - 13, 30.25).tube([(4.4, 0), (4.4, 0.1)], "hub", "z", 14)
    for f, h in ((0.03, 26.3), (0.2, 26.3), (0.5, 26.3), (0.95, 26.3)):
        k.at(u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f, h).tube(
            [(4.4, 0), (4.4, 1.8), (3, 2.8)], "tin", "z", 12
        )
    return [k.make("bits_guard", m["bits"])]


def power_plug(m, arts):
    """Mating half of the disk's supply plug."""
    k = logic(arts)
    s0, t0, _, t1 = lay.MOLEX
    slab(k, s0, t0, s0 + 14, t1, 6, 27, "molex")
    k.poly([len(k.v) - 5, len(k.v) - 6, len(k.v) - 7, len(k.v) - 8], "molex")
    return [k.make("bits_power", m["bits"])]


def floppy_body(m, arts):
    """Galvanised chassis behind the closed model's bezel; motor cap, cross plate and leads as far as pictures show them."""
    g = m["galv"]
    x0, x1 = -106.0, 110.0
    side = [
        (48, 543),
        (366, 543),
        (366, 596),
        (128, 596),
        (122, 604),
        (104, 604),
        (96, 612),
        (96, 634),
        (84, 642),
        (84, 659),
        (48, 659),
    ]
    out = [geo.prism("fside", side, "x", x1 - 1.6, x1, g), geo.prism("fside", side, "x", x0, x0 + 1.6, g)]
    out += [
        geo.box("fbase", (x1 - x0, 316, 12), (2, 208, 543.4), g, 0),
        geo.box("fcross", (178, 1.8, 74), (-6, 150, 584), g, 0),
    ]
    out += [
        geo.box("fcast", (150, 190, 22), (-20, 262, 555), g, 0),
        geo.box("frear", (x1 - x0, 1.6, 50), (2, 365, 545), g, 0),
    ]
    pin.tiled(out)
    k = pin.Set(arts["in_uv"], arts["in"])
    n = 48  # motor cap with its lobes
    top = [[(66 + (r + (1.6 * math.cos(12 * 2 * math.pi * i / n) if lobe else 0)) * math.cos(2 * math.pi * i / n), 300 + (r + (1.6 * math.cos(12 * 2 * math.pi * i / n) if lobe else 0)) * math.sin(2 * math.pi * i / n), z) for i in range(n)]
           for r, z, lobe in ((38, 556, 0), (38, 634, 0), (43, 634, 1), (43, 645, 1), (40, 648, 1), (16, 648, 0), (15, 646, 0))]  # fmt: skip
    skin(k.at(), top, "aludark")
    k.at(-30, 262, 577).tube([(52, 0), (52, 6), (50, 7), (14, 7), (13, 12), (6, 12)], "alu", "z", 48)
    for x, y in ((-96, 70), (-96, 240), (98, 240), (98, 340)):
        k.at(x, y, 555.4).screw(3)
    for y, z in ((60, 648), (60, 628), (60, 560), (74, 604), (330, 580), (330, 556)):
        for s, x in ((1, x1), (-1, x0)):
            k.at(x, y, z, ry=90 * s).screw(2.8)
    k.at(-26, 150, 662).box(20, 9, 9, "molex", z=-4, floor=True)
    k.at()
    for i, c in enumerate(("worange", "worange", "wgrey", "wyellow")):
        q = i * 3.0
        inside.cable(
            k,
            [
                (-32 + q * 1.4, 155, 662),
                (-26 + q, 176, 661),
                (6 + q, 214, 656),
                (30 + q, 250, 640),
                (36 + q * 0.6, 262, 610),
                (30 + q * 0.6, 262, 580),
            ],
            1.3,
            c,
            5,
            4,
        )
    return [*out, k.make("bits_floppy", m["bits"])]
