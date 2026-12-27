"""Power of the opened Symbolics 3600: the two supplies, the power control box and the blower. Terminals, their order and the colours of the leads are
those of the field maintenance manual (PDF pages 64 to 69), which names the supplies' maker, AC/DC. The box is laid out as its wiring drawing. Sheet and
perforation after a supply of the same maker and year (moca.ncl.ac.uk, Amdahl 5860), the inside of the large supply in the manner of another
maker's 5 volt supply of the 1980s (djerickson.com, Qualidyne): ESTIMATE."""

import math

import geo

from machines import symbolics3600_layout as lay
from machines.symbolics3600_inkit import Work
from machines.symbolics3600_inside import blower as closed_blower

SHELF = 453.0
MULTI = (12.0, 196.0, 84.0, 292.0, SHELF, 800.0)
FIVE = (-196.0, 2.0, 84.0, 292.0, SHELF, 822.0)
BOX = (-60.0, 215.0, 306.0, 380.0, 186.0, 410.0)
SPLIT = 0.45  # height at which the terminals begin
REARWARD = ((-1, 0, 0), (0, 0, 1))


def housing(s, box, whole):
    """Sheet of a supply: a wall at its back, the recessed panel of the terminals, and its perforated cover if `whole`."""
    x0, x1, y0, y1, z0, z1 = box
    zs = z0 + (z1 - z0) * SPLIT
    s.block(x0, x1, y0, y1, z0 + 0.2, z0 + 2.4, "chromate")
    s.block(x0, x1, y0, y0 + 2, z0 + 2.4, z1, "chromate")
    s.block(x0, x1, y1 - 34, y1 - 32, zs, z1 - (2 if whole else 0), "sheet")
    s.block(x0, x1, y1 - 34, y1 - 14 if whole else y1 - 20, zs - 2, zs, "sheet")
    if whole:
        old = s.frame(*REARWARD, (x1, y1, z0 + 2.4))
        s.cover("perf", x1 - x0, zs - z0 - 4.4)
        s.m = old
        old = s.frame((0, 1, 0), (0, 0, 1), (x1, y0 + 2, z0 + 2.4))
        s.cover("perf", y1 - y0 - 2, z1 - z0 - 2.4)
        s.m = old
        old = s.frame((0, -1, 0), (0, 0, 1), (x0, y1, z0 + 2.4))
        s.cover("perf", y1 - y0 - 2, z1 - z0 - 2.4)
        s.m = old
        old = s.frame((1, 0, 0), (0, 1, 0), (x0, y0, z1))
        s.cover("perf", x1 - x0, y1 - y0)
        s.m = old
    return zs


def multi(m, arts):
    """Supply of four outputs: two studs for channel 1, a strip of six screws for channels 2 to 4, mains strip under them."""
    s = Work(arts)
    x0, x1, y0, y1, z0, z1 = MULTI
    zs, y = housing(s, MULTI, True), y1 - 32
    for k in (0.44, 0.73):
        s.stud_out(x1 - k * (x1 - x0), y, z1 - 34, 6.5, 26)
        s.eye(x1 - k * (x1 - x0), y + 10.5, z1 - 34, 9)
    old = s.frame(*REARWARD, (x1, y, 0))
    s.p_term(103, z1 - 86, 84, 18, 6)
    s.p_term(94, zs + 26, 48, 18, 3)
    s.p_can(24, z1 - 120, 6, 5)
    for i in range(4):  # trimmers of the four channels
        s.box(8, 8, 5, "wblue", 20, z1 - 60 - 14 * i, 0)
        s.rod(20, z1 - 60 - 14 * i, 0, 2, 5, 6, "gold", "z", 8)
    old2 = s.inset(146, zs + 60, 0.2)
    s.label("tag", 54, 30)
    s.m = old2
    s.m = old
    # strip: minus 2, minus 12 and plus 12 volts go along the edge to the backplane, the other three screws share the ground of channel 1
    X = lambda i: x1 - 103 + (2.5 - i) * 13.8  # noqa: E731
    for i, c in ((1, "wblue"), (3, "wyellow"), (4, "wgrey")):
        z = z1 - 88
        end = [(X(i), y + 10, z), (X(i), y + 20, z - 16)]
        s.cord([*end, (X(i) + 6, y + 22, z - 30), (x1 - 14 - (i + 1) // 2 * 5, y + 20, z - 37)], 2.0, c, 5, 3)
    for i in (0, 2, 5):
        s.cord([(X(i), y + 10, z1 - 86), (X(i), y + 16, z1 - 76), (X(i), y + 19, z1 - 70)], 2.0, "cable", 5, 3)
    pos, neg = x1 - 0.44 * (x1 - x0), x1 - 0.73 * (x1 - x0)
    common = [
        (X(0) + 8, y + 18, z1 - 62),
        (X(0) + 4, y + 19, z1 - 70),
        (X(3), y + 19, z1 - 70),
        (X(5) - 8, y + 19, z1 - 70),
    ]
    s.cord([(pos + 4, y + 13, z1 - 52), *common], 2.6, "cable", 6, 3)
    # violet: minus 5.2 volts from the negative stud of channel 1
    up = [(neg, y + 13, z1 - 52), (neg + 12, y + 27, z1 - 62), (x1 - 40, y + 30, z1 - 60), (x1 - 16, y + 36, z1 - 50)]
    s.cord([*up, (x1 - 14, y + 40, z1 - 20), (x1 - 14, y + 40, z1 + 24)], 2.4, "wviolet", 6, 4)
    for i, c in enumerate(("cable", "wwhite", "wgreen")):
        s.cord(
            [
                (x1 - 94 + (1 - i) * 15, y + 10, zs + 24),
                (x1 - 94 + (1 - i) * 15, y + 22, zs + 14),
                (x1 - 80 - i * 4, y + 30, zs + 6),
                (x1 - 50, y + 26, zs + 5 + i * 3),
            ],
            1.9,
            c,
            5,
            3,
        )
    for x in (x0 + 7, x1 - 7):
        for z in (z0 + 12, zs - 10):
            s.hex(x, y1, z, 3.6, 2, "y")
    for i, c in enumerate(
        ("wviolet", "wblue", "wyellow", "wgrey")
    ):  # on to the backplane: up past the shelf and forward over it
        x = x1 - 14 - i * 5
        foot = [(x, y + 40, z1 + 20)] if c == "wviolet" else [(x, y + 20, z1 - 125), (x, y + 38, z1 - 90)]
        over = [(x, y + 40, z1 + 24), (x, y + 6, z1 + 57), (x, y - 80, z1 + 58), (x, 110, z1 + 59), (x, 96, z1 + 60)]
        s.cord([*foot, *over], 2.0, c, 5, 3)
        s.box(3.8, 13, 1.4, "bright", x, 90, z1 + 59.4)
    s.handle_bar(x0 + 40, x1 - 40, y0 + 26, z1)
    return [s.make("supply_multi", m["inside"], 40)]


def five(m, arts):
    """The large supply without its cover: base board, capacitors, transformer, coolers and the copper that leads to the two studs."""
    s = Work(arts)
    x0, x1, y0, y1, z0, z1 = FIVE
    zs, y = housing(s, FIVE, False), y1 - 32
    for a, b in ((x0, x0 + 14), (x1 - 14, x1)):  # posts that carry the terminal panel
        s.block(a, b, y1 - 34, y1 - 32, z0 + 2.4, zs, "sheet")
    s.block(x0, x1, y0, y0 + 16, z1 - 2, z1, "chromate")
    s.put_board("supply", (1, 0, 0), (0, 1, 0), (x0 + 9, y0 + 4, z0 + 14))
    b = z0 + 14
    # large capacitors of the output under the terminals, strapped together
    for i in range(4):
        x = x0 + 34 + 43 * i
        s.rod(x, y - 26, 0, 19.5, b, b + 104, "bluecap", "z", 22)
        s.rod(x, y - 26, 0, 17, b + 104, b + 105, "dark", "z", 22)
        for d in (-7, 7):
            s.hex(x + d, y - 26, b + 105, 4, 6)
    s.block(x0 + 20, x1 - 20, y - 36, y - 30, b + 111, b + 114, "copper")
    s.block(x0 + 20, x1 - 20, y - 22, y - 16, b + 111, b + 114, "copper")
    # mains side at the back: two reservoir capacitors, filter coil
    for i in range(2):
        s.rod(x0 + 34 + 56 * i, y0 + 36, 0, 25, b, b + 92, "sleeve", "z", 24)
        s.rod(x0 + 34 + 56 * i, y0 + 36, 0, 22.5, b + 92, b + 93, "steel2", "z", 24)
    # transformer: iron with its yellow taped winding
    x, v = x1 - 52, y0 + 48
    s.block(x - 34, x + 34, v - 20, v + 20, b + 6, b + 86, "core")
    s.block(x - 20, x + 20, v - 34, v + 34, b + 18, b + 74, "winding")
    for d in (-34, 34):
        s.block(x + d - 2, x + d + 2, v - 22, v + 22, b, b + 96, "sheet")
    # coolers above on their bracket: switching transistors and rectifiers
    z = b + 128
    s.block(x0 + 6, x1 - 6, y0 + 2, y0 + 96, z - 3, z, "sheet")
    for a, c, n in ((x0 + 10, x0 + 92, 11), (x1 - 92, x1 - 10, 11)):
        s.sink(a, c, y0 + 8, y0 + 92, z, 104, n, "y", "alu")
        for i in range(3):
            s.rod(a + 16 + 26 * i, 0, z + 9, 9, y0 + 92, y0 + 99, "bright", "y", 14)
            s.cord(
                [
                    (a + 16 + 26 * i, y0 + 99, z + 9),
                    (a + 16 + 26 * i, y0 + 112, z + 12),
                    (a + 26 + 20 * i, y0 + 116, z - 24),
                    (a + 24 + 18 * i, y0 + 104, b + 80),
                ],
                1.5,
                ("wred", "cable", "wwhite")[i],
                5,
                4,
            )
    old = s.inset(x0 + 99, y0 + 128, z + 22)
    s.m = s.m @ geo.Matrix.Rotation(math.pi / 2, 4, "X")
    s.torus(24, 11, 0, 18, 8)
    s.m = old
    # copper to the studs; the drawing sets the negative one higher
    for k, zz, col in ((0.56, z1 - 34, "copper"), (0.33, z1 - 88, "copper")):
        x = x1 - k * (x1 - x0)
        s.block(x - 12, x + 12, y0 + 96, y - 3, zz - 6, zz - 2, col)
        s.block(x - 12, x + 12, y - 40, y - 36, b + 114, zz - 6, col)
        s.stud_out(x, y, zz, 8, 28)
        s.eye(x, y + 13, zz, 12)
        s.eye(x, y + 16, zz, 12)
        for i in (0, 1):  # two leads to a stud, over the other supply so that the cover comes off
            col, q = ("cable", "wwhite")[k < 0.5], 18 + 11 * i + (24 if k < 0.5 else 0)
            s.cord(
                [
                    (x - 6 + 12 * i, y + 15, zz - 34),
                    (x - 5 + 12 * i, y + 20, zz - 62),
                    (x + 14 + 11 * i, y + 40, zz - 66),
                    (x + 30 + 11 * i, y + 41, zz - 30),
                    (-20 + q / 3, y + 41, z1 + 6),
                    (q - 6, y + 28, z1 + 34),
                    (q, y - 24, z1 + 36),
                    (q, 130, z1 + 36),
                    (q, 112, z1 + 36),
                ],
                4.2,
                col,
                7,
                3,
            )
            s.box(9.6, 26, 2, "bright", q, 101, z1 + 35)
    old = s.frame(*REARWARD, (x1, y, 0))
    s.p_term(100, zs + 26, 48, 18, 3)
    old2 = s.inset(40, z1 - 40, 0.2)
    s.label("tag", 54, 30)
    s.m = old2
    s.m = old
    for i, c in enumerate(("cable", "wwhite", "wgreen")):
        s.cord(
            [
                (x1 - 100 + (1 - i) * 15, y + 10, zs + 24),
                (x1 - 100 + (1 - i) * 15, y + 22, zs + 14),
                (x1 - 86 - i * 4, y + 28, zs + 5),
                (x1 - 56, y + 26, zs + 4 + i * 3),
            ],
            1.9,
            c,
            5,
            3,
        )
    return [s.make("supply_five", m["inside"], 40)]


def lid(m, arts):
    """Perforated cover of the large supply: top and both sides."""
    s = Work(arts)
    x0, x1, y0, y1, z0, z1 = FIVE
    x0, x1, z1 = x0 - 1.4, x1 + 1.4, z1 + 1.4
    for right, up, at, w, h in (
        ((0, 1, 0), (0, 0, 1), (x1, y0, z0 + 3), y1 - y0, z1 - z0 - 3),
        ((0, -1, 0), (0, 0, 1), (x0, y1, z0 + 3), y1 - y0, z1 - z0 - 3),
        ((1, 0, 0), (0, 1, 0), (x0, y0, z1), x1 - x0, y1 - y0),
    ):
        old = s.frame(right, up, at)
        s.cover("perf", w, h)
        s.m = old
    return [s.make("cover_five", m["inside"], 40)]


def control(m, arts):
    """Power control box with its lid off, seen from the rear as in the wiring drawing: solid state relay, breaker, speed controller, starter supply."""
    s = Work(arts)
    x0, x1, y0, y1, z0, z1 = BOX
    w, h, d = x1 - x0, z1 - z0, y1 - y0
    old = s.frame(*REARWARD, (x1, y0, z0))
    s.box(w, h, 1.4, "sheet", w / 2, h / 2, 0, floor=True)
    for a, b, c, e in ((0, 1.4, 0, h), (w - 1.4, w, 0, h), (1.4, w - 1.4, 0, 1.4), (1.4, w - 1.4, h - 1.4, h)):
        s.block(a, b, c, e, 1.4, d, "sheet")
    for a, b, c, e in ((1.4, 12, 1.4, h - 1.4), (w - 12, w - 1.4, 1.4, h - 1.4)):
        s.block(a, b, c, e, d - 1.4, d, "sheet")
    for u in (6.5, w - 6.5):
        for v in (12, h - 12):
            s.rod(u, v, 0, 2.2, d, d + 0.15, "dark", "z", 8)
    top = h - 1.4
    # plugs in the top: six-way to the NanoFEP, three-way to the blower, four mains sockets
    for u, a in ((24, 24), (82, 18)):
        s.block(u - a / 2, u + a / 2, top - 22, top + 6, 24, 40, "white")
        for i in range(a // 6):
            s.block(u - a / 2 + 2 + 6 * i, u - a / 2 + 5.4 + 6 * i, top + 6, top + 6.2, 28, 36, "dark")
    for u in (132, 171, 210, 249):
        s.block(u - 17, u + 17, top - 26, top + 3, 18, 44, "black2")
        s.block(u - 15, u + 15, top + 3, top + 4.6, 20, 42, "chip2")
        for q in (-6.4, 6.4):
            s.block(u + q - 1, u + q + 1, top + 4.6, top + 4.8, 32, 39, "void")
        s.block(u - 2.2, u + 2.2, top + 4.6, top + 4.8, 23, 27.4, "void")
        for q in (-9, 0, 9):
            s.block(u + q - 2.4, u + q + 2.4, top - 34, top - 26, 29, 30, "gold")
    # solid state relay with its four screws on a cooling plate
    u, v = 30, 140
    s.box(50, 70, 4, "alu", u, v, 1.4)
    s.box(44, 58, 22, "black2", u, v, 5.4, None, 1.4)
    s.box(26, 20, 0.3, "white", u, v, 27.4)
    for q in (-13, 13):
        for r in (-22, 22):
            s.box(11, 9, 2, "sheet", u + q, v + r, 27.4)
            s.screws((u + q, v + r, 29.4), r=3.4)
    # breaker of the starter supply
    s.box(38, 16, 26, "black", 236, 100, 1.4, None, 0.8)
    s.box(8, 7, 8, "white", 236, 100, 27.4)
    for q in (-23, 23):
        s.box(8, 7, 3, "gold", 236 + q, 100, 14)
    # speed controller of the blower: plate, choke, triac, potentiometer
    u, v = 112, 45
    s.box(86, 60, 1.6, "phenol", u, v, 8, floor=True)
    for q in (-39, 39):
        for r in (-26, 26):
            s.rod(u + q, v + r, 0, 2.4, 1.4, 8, "bright", "z", 6)
            s.screws((u + q, v + r, 9.6), r=2.4)
    old2 = s.inset(u + 20, v - 4, 10)
    s.torus(13, 6.4, 6.4, 14, 6, ("copper", "copper", "copper", "winding"))
    s.m = old2
    s.sink(u - 34, u - 4, v - 24, v + 4, 9.6, 26, 6, "y", "fin")
    s.rod(u - 18, v + 14, 0, 7, 9.6, 20, "wblue", "z", 14)
    s.rod(u - 18, v + 14, 0, 2.6, 20, 26, "white", "z", 8)
    s.box(16, 9, 14, "sred", u + 8, v + 20, 9.6)
    for i in range(6):
        s.box(6, 6, 5, "tin", u - 36 + 8 * i + (18 if i > 2 else 0), v + 26, 9.6)
    # starter supply of 5 volts: open frame, transformer, capacitors, transistor on the frame
    u, v = 217, 45
    s.box(80, 62, 2, "alu", u, v, 6, floor=True)
    s.block(u - 40, u - 38, v - 31, v + 31, 8, 40, "alu")
    s.box(74, 58, 1.4, "board", u + 2, v, 14)
    s.block(u + 2, u + 34, v - 24, v + 12, 15.4, 52, "core")
    s.block(u + 8, u + 28, v - 29, v + 17, 20, 47, "winding")
    for i in range(2):
        s.p_can(u - 24, v - 14 + 24 * i, 18, 44)
    for q in (22, 26):
        s.box(5, 7, 5, "tin", u - 26 + (q - 22) * 4, v + 25, 15.4)
    s.box(5, 7, 5, "tin", u + 36, v - 6, 15.4)
    s.box(5, 7, 5, "tin", u + 36, v + 24, 15.4)
    # filtered mains comes in at the foot on the left
    s.block(16, 48, 1.4, 22, 26, 52, "black2")
    s.block(19, 45, -8, 1.4, 28, 50, "black")

    def lead(c, *p, r=1.9):
        s.cord([(a, b, q) for a, b, q in p], r, c, 5, 3)

    lead("cable", (24, 20, 40), (18, 60, 44), (14, 92, 40), (17, 116, 31), r=2.4)
    lead("cable", (18, 116, 32), (30, 98, 46), (120, 94, 40), (200, 96, 30), (213, 100, 18), r=2.4)
    lead("cable", (259, 100, 18), (266, 86, 26), (264, 60, 28), (254, 40, 22), r=2.4)
    lead("wwhite", (36, 20, 40), (46, 60, 42), (60, 86, 34), (180, 88, 34), (246, 84, 30), (258, 72, 22))
    lead("cable", (43, 118, 32), (56, 132, 44), (90, 176, 46), (126, 186, 36), (240, 186, 32), r=2.4)
    lead("wwhite", (36, 24, 40), (56, 90, 50), (80, 166, 50), (130, 176, 40), (249, 180, 32))
    lead("wgreen", (32, 20, 40), (60, 100, 54), (100, 170, 44), (170, 180, 36), (258, 182, 32))
    for i, (c, a, b) in enumerate(
        (
            ("worange", (15, 194, 32), (17, 163, 31)),
            ("wbrown", (20, 194, 32), (43, 163, 31)),
            ("wgreen", (26, 194, 32), (60, 158, 6)),
        )
    ):
        lead(c, a, ((a[0] + b[0]) / 2 + 3, 180, 44 + 2 * i), b, r=1.4)
    lead("wred", (31, 194, 32), (60, 178, 48), (74, 128, 48), (150, 104, 42), (190, 84, 24), r=1.5)
    lead("cable", (34, 194, 32), (64, 174, 46), (70, 122, 46), (150, 98, 40), (207, 84, 24), r=1.5)
    for i, c in enumerate(("wgreen", "wblue", "wbrown")):
        lead(c, (77 + 5 * i, 196, 32), (82 + 4 * i, 160, 40), (80 + 6 * i, 110, 34), (76 + 8 * i, 73, 17), r=1.6)
    s.box(6, 14, 8, "white", 88, 142, 34)
    s.screws((60, 158, 1.4), r=4)
    s.m = old
    return [s.make("control_box", m["inside"], 40)]


def blower(m, arts):
    """The closed model's blower with its two drums opened: round inlets, bent blades, the motor between."""
    out = []
    for o in closed_blower(m):
        if o.name.startswith("scroll"):
            geo.bpy.data.objects.remove(o)
        else:
            out.append(o)
    s = Work(arts)
    yc, zc, r = lay.Y0 + 134.0, 606.0, 116.0
    turn = [math.radians(a) for a in range(80, -181, -10)]
    band = [(yc - r * math.cos(t), zc + r * math.sin(t)) for t in turn]
    band += [(yc + r, lay.FAN[3] - 2)]
    lead = (yc - r * 0.2, lay.FAN[3] - 2)
    n, bore = 24, 76.0
    for x0, x1 in ((-149.0, -49.0), (53.0, 153.0)):
        wall = [lead, *band]
        for p, q in zip(wall, wall[1:]):  # the wrapped sheet, seen from both sides
            s.sheet([(x0, *p), (x1, *p), (x1, *q), (x0, *q)], "black2", 1.6)
        for x in (x0, x1):  # cheeks with the round inlet and its rolled lip
            ring = [(yc + bore * math.cos(math.tau * i / n), zc + bore * math.sin(math.tau * i / n)) for i in range(n)]
            far = []
            for i in range(n):
                co, si = math.cos(math.tau * i / n), math.sin(math.tau * i / n)
                t = r
                if si > 0:  # up to the outlet the cheek is square
                    t = min((lay.FAN[3] - 2 - zc) / si, r / abs(co) if co > 0.01 else 1e9) if co > -0.2 else r + 2
                far.append((yc + t * co, zc + t * si))
            for i in range(n):
                j = (i + 1) % n
                s.sheet([(x, *ring[i]), (x, *ring[j]), (x, *far[j]), (x, *far[i])], "black", 1.6)
            old = s.inset(x, yc, zc)
            s.lip(bore, 5 if x == x1 else -5)
            s.m = old
        w = 36
        for i in range(w):  # blades bent forward
            t = math.tau * i / w
            q = [
                (x, yc + g * math.cos(e), zc + g * math.sin(e))
                for x, g, e in ((x0 + 5, 72, t), (x1 - 5, 72, t), (x1 - 5, 88, t + 0.13), (x0 + 5, 88, t + 0.13))
            ]
            s.sheet(q, "sheet2")
        mid = (x0 + x1) / 2
        s.rod(0, yc, zc, 73, mid - 1, mid + 1, "sheet2", "x", 30)
        s.rod(0, yc, zc, 16, mid - 14, mid + 14, "bright", "x", 14)
        s.rod(0, yc, zc, 7, x0 - 6, x1 + 6, "bright", "x", 10)
    return [*out, s.make("blower_wheels", m["inside"], 40)]
