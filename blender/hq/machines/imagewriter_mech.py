"""The printing mechanism: frames, platen, paper bail, tractors, carriage with print head and ribbon cassette, motors.

Forms from figures 1-7, 2-2 to 2-4 and 2-9 of the manual and figures 3 to 6 of Apple's illustrated parts (May 1984); sizes and places are ESTIMATES
that fit the platen knob, the window and the paper. Everything is made of `bits.Kit`, one material."""

import math

import bits
from machines import imagewriter_layout as lay


def kit(arts):
    return bits.Kit(arts["iw"]["patch"], arts["iw"]["rects"])


def slab(k, pts, x0, x1, col, side=None):
    """Plate standing across the machine: an outline of (y, z) from x0 to x1. `k.poly` wants convex pieces, so give convex outlines."""
    n = len(pts)
    a, b = k._add([(x0, y, z) for y, z in pts]), k._add([(x1, y, z) for y, z in pts])
    turn = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1], strict=True)) > 0
    f = (lambda q: q) if turn else (lambda q: q[::-1])
    k.poly(f([b + i for i in range(n)]), side or col)
    k.poly(f([a + i for i in reversed(range(n))]), side or col)
    for i in range(n):
        j = (i + 1) % n
        k.poly(f([a + i, a + j, b + j, b + i]), col)


def plan(k, pts, z0, z1, col, top=None):
    """Convex outline seen from above, from z0 to z1."""
    n = len(pts)
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1], strict=True)) < 0:
        pts = pts[::-1]
    a, b = k._add([(x, y, z0) for x, y in pts]), k._add([(x, y, z1) for x, y in pts])
    k.poly([b + i for i in range(n)], top or col)
    k.poly([a + i for i in reversed(range(n))], col)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i], col)


def rod(k, y, z, r, x0, x1, col="steel", n=16):
    k.at(0, y, z).tube([(r * 0.8, x0), (r, x0 + r * 0.25), (r, x1 - r * 0.25), (r * 0.8, x1)], col, "x", n)
    k.at()


def gear(k, x0, x1, y, z, r, teeth, col="nylon", hub=4.0):
    pts = []
    for i in range(teeth):
        for q, s in ((0.0, r - 1.6), (0.3, r), (0.55, r), (0.85, r - 1.6)):
            a = 2 * math.pi * (i + q) / teeth
            pts.append((y + s * math.cos(a), z + s * math.sin(a)))
    slab(k, pts, x0, x1, col)
    k.at(0, y, z).tube([(hub, x0 - 1.5), (hub, x1 + 1.5)], col, "x", 12)
    k.at()


def frames(m, arts):
    """Left and right side plates, the cross beams, guide rod for the rear of the carriage."""
    k = kit(arts)
    for x in lay.FRAMES:
        for pts in ([(26, 14), (150, 14), (150, 62), (134, 66), (134, 84), (120, 84), (96, 70), (26, 70)],
                    [(150, 14), (262, 14), (262, 60), (240, 92), (196, 92), (180, 62), (150, 62)]):  # fmt: skip
            slab(k, pts, x - 0.8, x + 0.8, "zinc")
        for y, z, r in ((40, 34, 3), (92, 30, 5), (206, 30, 5), (240, 40, 3)):
            k.at(0, y, z).tube([(r, x - 1.1), (r, x + 1.1)], "hole", "x", 14)
        k.at()
    a, b = lay.FRAMES
    for y, z, w, h in ((30, 14, 14, 2), (150, 14, 60, 2), (250, 14, 20, 2)):
        k.at((a + b) / 2, y, z).box(b - a, w, h, "zinc", floor=True)
    k.at()
    rod(k, *lay.ROD[:2], lay.ROD[2], a - 2, b + 2)
    return [k.make("bits_frame", m["bits"], 30)]


def shaft(m, arts):
    k = kit(arts)
    rod(k, *lay.SHAFT, lay.FRAMES[0] + 1, lay.FRAMES[1] - 1, "ruby", 24)
    return [k.make("bits_shaft", m["bits"], 40)]


def platen(m, arts):
    """Rubber roller, its shaft to the knob, the gear on the right, the lower paper guide and three feed rollers."""
    y, z, r, x0, x1 = lay.PLATEN
    k = kit(arts)
    k.at(0, y, z).tube([(r - 1.2, x0), (r, x0 + 1), (r, x1 - 1), (r - 1.2, x1)], "rubber", "x", 40)
    k.tube([(5, lay.FRAMES[0] - 3), (5, x0 + 1)], "steel", "x", 14)
    k.tube([(5, x1 - 1), (5, lay.W - 3)], "steel", "x", 14)
    k.at()
    gear(k, 352, 358, y, z, 19.5, 46)
    return [k.make("bits_platen", m["bits"], 40)]


def feed(m, arts):
    """Under the platen: curved guide and the rollers that the release lever presses against the paper."""
    y, z, r, x0, x1 = lay.PLATEN
    k = kit(arts)
    q = r + 2.6
    arc = [(y - q * math.cos(math.radians(t)), z - q * math.sin(math.radians(t))) for t in range(35, 156, 12)]
    out = [(y - (q + 1) * math.cos(math.radians(t)), z - (q + 1) * math.sin(math.radians(t))) for t in range(35, 156, 12)]
    for (a, b), (c, d) in zip(zip(arc, out, strict=True), zip(arc[1:], out[1:], strict=True), strict=False):
        slab(k, [a, c, d, b], x0 + 4, x1 - 4, "zinc")
    rod(k, y + 4, z - r - 13, 3, lay.FRAMES[0] + 1, lay.FRAMES[1] - 1)
    for x in (112, 200, 288):
        k.at(x, y + 4, z - r - 13).tube([(5.2, -13), (5.2, 13)], "nylon", "x", 14)
        k.box(34, 14, 1.6, "zinc", z=-8, floor=True)
    k.at()
    return [k.make("bits_feed", m["bits"], 40)]


def bail(m, arts):
    """Roller shaft that holds the paper to the platen: three rollers, two red rings that mark an 8 inch line, an arm at each end."""
    y, z = lay.BAIL
    k = kit(arts)
    x0, x1 = lay.PLATEN[3] - 12, lay.PLATEN[4] - 3
    k.at(0, y, z).tube([(1.7, x0), (1.7, x1)], "ruby", "x", 12)
    for x in (112, lay.PAPER_X, 300):
        k.tube([(3.3, x - 6), (3.9, x - 5), (3.9, x + 5), (3.3, x + 6)], "tyre", "x", 18)
    for s in (-1, 1):
        x = lay.PAPER_X + s * 101.6
        k.tube([(2.0, x - 1), (2.0, x + 1)], "ring", "x", 12)
    k.at()
    for x in (x0 + 1.5, x1 - 1.5):
        slab(k, [(y - 3, z - 3), (y + 3, z - 3), (y + 3, z + 3), (y - 3, z + 3)], x - 1, x + 1, "zinc")
        slab(k, [(y - 3, z - 3), (y - 6, z - 26), (y + 1, z - 28), (y + 3, z - 3)], x - 1, x + 1, "zinc")
    return [k.make("bits_bail", m["bits"], 40)]


def tractors(m, arts):
    """Two black pin sprockets on a round and a square shaft; the paper lies on their pins under hinged clamps."""
    (ya, za), (yb, zb) = lay.TRACTOR
    k = kit(arts)
    a, b = lay.FRAMES
    rod(k, ya, za, 4, a + 1, b - 1)
    k.at((a + b) / 2 + 5, yb, zb - 3.5).box(b - a + 6, 7, 7, "steel", floor=True)
    k.at()
    top = 93.2
    body = [(ya - 12, za - 4), (ya - 8, za - 12), (yb + 6, zb - 10), (yb + 12, zb - 2), (yb + 12, top - 7), (yb + 7, top - 1), (ya - 6, top - 1), (ya - 12, top - 7)]
    for s in (-1, 1):
        x = lay.PAPER_X + s * lay.HOLES / 2
        slab(k, body, x - 9, x + 9, "cass")
        slab(k, [(p, q) for p, q in body[:4]] + [(yb + 10, za), (ya - 10, za)], x + s * 9, x + s * 21, "tyre")
        for y in (ya - 2, ya + 10.7, ya + 23.4):  # pins through the holes, half an inch apart
            k.at(x, y, top - 1.2).tube([(1.9, 0), (1.9, 1.6), (1.1, 3.0)], "nylon", "z", 10)
        k.at(x + s * 16, yb + 13, zb + 6).box(6, 9, 3, "nylon", floor=True)  # release lever, forward: locked
        k.at()
    gear(k, 350, 355, yb, zb, 17, 40, "nylon")
    return [k.make("bits_tractors", m["bits"], 35)]


def clamps(m, arts):
    """The hinged clamps over the pins, left and right: two strips each, a slit for the pins between them, joined at both ends."""
    ya, yb, z, out = lay.TRACTOR[0][0], lay.TRACTOR[1][0], 94.5, []
    strip = [(ya - 8, z), (yb + 8, z), (yb + 6, z + 1.7), (ya - 6, z + 1.7)]
    for s in (-1, 1):
        x, k = lay.PAPER_X + s * lay.HOLES / 2, kit(arts)
        for p, q in ((3.4, 13), (-9, -3.4)):
            slab(k, strip, *sorted((x + s * p, x + s * q)), "cassedge")
        for y in (ya - 7, yb + 4):
            slab(k, [(y, z), (y + 3, z), (y + 3, z + 1.7), (y, z + 1.7)], x - 3.4, x + 3.4, "cassedge")
        out.append(k.make("bits_clamp_left" if s < 0 else "bits_clamp_right", m["bits"], 35))
    return out


def carriage(m, arts):
    """The holder that slides on the big shaft: a pale plate with two large holes, gears for the ribbon, clips at the sides."""
    k = kit(arts)
    x, (y, z, r) = lay.HEAD_X, lay.SHAFT
    top = 71.5
    outline = [(x - 62, 84), (x - 34, 34), (x + 34, 34), (x + 58, 62), (x + 58, 106), (x - 62, 106)]
    plan(k, outline, top - 2.2, top, "holderlow", "holder")
    for dx, dy, q in ((-5, 58, 8.5), (16, 58, 8.5), (32, 68, 3.0), (4, 42, 2.0), (-30, 70, 2.2)):
        k.at(x + dx, dy, top).tube([(q, -0.2), (q, 0.08)], "hole", "z", 22)
    for dx, dy, q, h in ((-40, 88, 7, 3), (40, 88, 7, 3)):
        k.at(x + dx, dy, top).tube([(q, 0), (q, h), (2.4, h + 0.4), (2.4, h + 4)], "nylon", "z", 18)
    for dx in (-61, 56):
        k.at(x + dx, 95, top).box(4, 12, 6, "cass")
    for dx in (-34, 34):  # bearings on the shaft
        k.at(x + dx, y, z).tube([(r + 0.1, -11), (r + 4, -11), (r + 4, 11), (r + 0.1, 11)], "holderlow", "x", 18)
        k.at(x + dx, y, z + 8).box(20, 14, top - 2.2 - z - 8, "holderlow")
    k.at(x, 47, z + 4.4).box(24, 13, top - 2.2 - z - 4.4, "holderlow")
    k.at(x, 47, z - 9).box(24, 6, 4.4, "holderlow", floor=True)
    for s in (-1, 1):
        k.at(x + s * 12, 47, z - 9).box(2, 13, top - z + 7, "holderlow", floor=True)
    k.at()
    return [k.make("bits_carriage", m["bits"], 35)]


def head(m, arts):
    """Nine-wire print head: ribbed black heat sink, nose with the wire guide at the print line, flat cable."""
    k = kit(arts)
    x, y1, z = lay.HEAD_X, lay.LINE[0], lay.LINE[1]
    k.at(x, 100, 73.4)
    n = 11
    k.box(33, 25, 16.0, "fin", floor=True)
    for i in range(n):
        k.box(1.5, 27, 19.4, "fintop", x=(i - (n - 1) / 2) * 3.3)
    k.at()
    nose = [(x - 9, 113), (x + 9, 113), (x + 3.4, y1 - 4.4), (x - 3.4, y1 - 4.4)]
    plan(k, nose, z - 5, z + 6, "fin")
    k.at(x, y1 - 3.6, z - 5.5).box(5.4, 3.0, 11, "steel", floor=True)
    k.at(x, y1 - 1.95, z - 1.5).box(1.4, 0.3, 3.2, "ruby")
    for s in (-1, 1):
        k.at(x + s * 13, 116, 76).tube([(2.6, 0), (2.6, 7), (1.8, 7.4)], "steel", "z", 12)
    k.at()
    # flat cable: down behind the heat sink and away to the left under the plate
    for i in range(9):
        q = -10 + 2.5 * i
        k.wire([(x + q, 88, 77), (x + q, 84.6, 76), (x + q, 84, 72.8)], 0.9, "flat", 4)
    return [k.make("bits_head", m["bits"], 30)]


def cassette(m, arts):
    """Ribbon cassette: a flat black case with two arms round the head; the ribbon runs bare between their tips, before the paper."""
    k = kit(arts)
    x, y1 = lay.HEAD_X, lay.LINE[0]
    z0, z1 = 75.0, 89.0
    plan(k, [(x - 60, 72), (x - 46, 46), (x + 46, 46), (x + 56, 62), (x + 56, 84), (x - 60, 84)], z0, z1, "cass", "cassedge")
    for s, w in ((-1, 60), (1, 56)):
        arm = [(x + s * 20, 84), (x + s * w, 84), (x + s * w, 100), (x + s * 34, 131), (x + s * 24, 133), (x + s * 20, 120)]
        plan(k, arm, z0, z1, "cass", "cassedge")
        plan(k, [(x + s * 24, 128), (x + s * 34, 128), (x + s * 21, y1 - 1.3), (x + s * 18, y1 - 1.6)], z0 + 1, z1 - 1.4, "cass", "cassedge")
    plan(k, [(x - 50, 66), (x - 38, 52), (x + 38, 52), (x + 46, 62), (x + 46, 78), (x - 50, 78)], z1, z1 + 0.7, "cassedge")
    k.at(x + 33, 67, z1 + 0.7).tube([(7, 0), (7, 3.2), (6.2, 3.8)], "tyre", "z", 24)  # knob that takes up slack
    k.box(11, 1.8, 1.4, "cassedge", z=3.8)
    k.at(x, y1 - 1.15, lay.LINE[1] - 6.5).box(38, 0.24, 13, "ribbon")
    k.at()
    return [k.make("bits_cassette", m["bits"], 35)]


def drive(m, arts):
    """Carrier motor with its pulley at the left, the wire loop to the idler on the right, clamped to the carriage."""
    k = kit(arts)
    x, y = lay.MOTOR
    k.at(x, y, 0).tube([(24, 14), (25, 15), (25, 48), (24, 49)], "motor", "z", 32)
    k.tube([(25.3, 26), (25.3, 30)], "lam", "z", 32)
    k.at(x, y, 49).box(56, 56, 2, "zinc", floor=True)
    k.at(x, y, 51).tube([(4, 0), (4, 2), (11, 2.2), (11, 4), (9.6, 4.4), (9.6, 8.6), (11, 9), (11, 10.8), (5, 11), (5, 13)], "steel", "z", 28)
    for dx in (-22, 22):
        for dy in (-22, 22):
            k.at(x + dx, y + dy, 51).screw(3, 0, 2)
    ix = lay.FRAMES[1] - 16
    k.at(ix, y, 44).box(22, 26, 2, "zinc", floor=True)
    k.at(ix, y, 46).tube([(4, 0), (4, 7), (11, 7.2), (11, 9), (9.6, 9.4), (9.6, 13.6), (11, 14), (11, 15.8), (4, 16)], "nylon", "z", 28)
    k.at()
    for s in (-1, 1):
        k.wire([(x, y + s * 9.9, 57.5), (ix, y + s * 9.9, 57.5)], 0.5, "bronze", 6)
    return [k.make("bits_drive", m["bits"], 40)]


def paper_motor(m, arts):
    """Stepping motor for the paper on the right side plate, with the idler gears to the platen and the tractors."""
    k = kit(arts)
    x = lay.FRAMES[1] + 0.8
    k.at(0, 196, 42).tube([(26, x + 9), (27, x + 10), (27, x + 30), (24, x + 31)], "motor", "x", 32)
    k.at(x + 8, 196, 14).box(2, 58, 56, "zinc", floor=True)
    k.at()
    for dy in (-25, 25):
        for z in (18, 66):
            k.at(x + 4, 196 + dy, z).tube([(2.4, -4), (2.4, 4)], "steel", "x", 8)
    k.at()
    gear(k, 347.5, 351, 196, 42, 5, 12, "bronze", 2)
    return [k.make("bits_paper_motor", m["bits"], 40)]


def mechanism(m, arts):
    return [o for f in (frames, shaft, platen, feed, bail, tractors, clamps, carriage, head, cassette, drive, paper_motor) for o in f(m, arts)]
