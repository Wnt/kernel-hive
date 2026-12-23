"""The LA36's print mechanism as separate parts, from the plan view (Figure 7-30) and the photographs in chapters 7 and 8 of
the maintenance manual. Machine frame as in la36_case.py: x right, y from the front lip to the rear, z up from the floor.

What shows through the print window stays the closed model's own; here is what lies under it."""

import math

import bits
import geo
from machines import la36_art as la
from machines.la36_case import PANEL, SHAFT, lay, slab
from machines.la36_mech import LEFT, LOWER, RIGHT

FLOOR = 687.0  # top of the pan
BELT_Z, BELT_Y, PULLEY = 722.0, (232.0, 242.0), 21.0
DRIVE_X, MOTOR_X = -282.0, 299.0  # ribbon drive shaft and carriage motor, from the plan view
STEP = (413.0, 782.0)  # paper motor
IDLER = (383.0, 802.5)
CX = -6.0  # carriage at rest
RAILS = (250.5, 298.0)
BUMPER = (270.0, 742.0)  # spring on its screw between the two shafts
RAIL_Z = 742.0


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in_rects"])


def gear(k, x0, x1, at, r, n, col, hub=None, tooth=2.0):
    """Spur gear on an axis along x."""
    pts = []
    for i in range(n):
        for f, q in ((0, r - tooth), (0.22, r), (0.5, r), (0.72, r - tooth)):
            a = math.tau * (i + f) / n
            pts.append((at[0] + q * math.cos(a), at[1] + q * math.sin(a)))
    k.at()
    lo, hi = k._add([(x0, y, z) for y, z in pts]), k._add([(x1, y, z) for y, z in pts])
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        k.poly([lo + i, lo + j, hi + j, hi + i], col)
    k.poly([lo + i for i in reversed(range(m))], col)
    k.poly([hi + i for i in range(m)], col)
    if hub:
        k.at(0, *at).tube([(hub, x0 - 2.4), (hub, x1 + 1.0)], "bright", "x", 14)


def pulley(k, x, y0, y1, col="gear"):
    """Toothed belt pulley on an axis along y."""
    n = 22
    k.at(x, 0, BELT_Z)
    lo, hi = [], []
    for i in range(n):
        for f, q in ((0, PULLEY - 1.6), (0.2, PULLEY - 0.2), (0.5, PULLEY - 0.2), (0.7, PULLEY - 1.6)):
            a = math.tau * (i + f) / n
            lo.append((q * math.sin(a), y0, q * math.cos(a)))
            hi.append((q * math.sin(a), y1, q * math.cos(a)))
    a, b, m = k._add(lo), k._add(hi), len(lo)
    for i in range(m):
        j = (i + 1) % m
        k.poly([a + i, a + j, b + j, b + i], col)
    k.poly([a + i for i in reversed(range(m))], col)
    k.poly([b + i for i in range(m)], col)
    k.tube([(9.0, y0 - 6), (9.0, y0)], "bright", "y", 14)
    k.tube([(PULLEY + 2.5, y1), (PULLEY + 2.5, y1 + 1.4)], "bright", "y", 24)


def bolt(k, x, y, z, axis, r=3.6, h=2.4):
    turn = {"z": (0, 0), "x": (90, 0), "-x": (-90, 0), "y": (0, -90), "-y": (0, 90)}[axis]
    k.at(x, y, z, 0, turn[0], turn[1]).screw(r, 0, h)


def side_plate(x, m, left):
    prof = [
        (262, FLOOR),
        (262, 742),
        (300, 748),
        (315, 751),
        (324, 800),
        *[(340 - 16 * math.cos(math.radians(a)), 820 + 16 * math.sin(math.radians(a))) for a in (0, 22, 45, 68, 90)],
        *[(454 + 16 * math.sin(math.radians(a)), 820 + 16 * math.cos(math.radians(a))) for a in (0, 22, 45, 68, 90)],
        (470, FLOOR),
    ]
    ob = geo.prism("sideplate", prof, "x", x - 1.2, x + 1.2, m["zinc"])
    holes = [
        geo.cylinder("s", 9.6, x - 9, x + 9, "x", None, SHAFT, 20),
        geo.cylinder("s", 6.4, x - 9, x + 9, "x", None, LOWER, 16),
    ]
    if left:
        holes.append(geo.cylinder("s", 11.0, x - 9, x + 9, "x", None, STEP, 20))
        holes.append(geo.cylinder("s", 5.0, x - 9, x + 9, "x", None, (430, 712), 12))
    else:
        holes.append(geo.prism("s", geo.rrect(40, 24, 6, 3, 356, 726), "x", x - 9, x + 9, None))
        holes.append(geo.cylinder("s", 5.0, x - 9, x + 9, "x", None, (330, 760), 12))
    geo.cut(ob, holes, m["zinc"])
    inn = 1 if left else -1
    a, b = sorted((x, x + inn * 21))
    return [ob, slab("sidefoot", a, b, 204, 470, FLOOR, FLOOR + 2.4, m["zinc"])]


def spring(k, x0, x1, y, z, r, turns=7):
    pts = []
    for i in range(turns * 9 + 1):
        a = math.tau * i / 9
        pts.append((x0 + (x1 - x0) * i / (turns * 9), y + r * math.cos(a), z + r * math.sin(a)))
    k.at().wire(pts, 0.9, "bright", 4)


def frame(m, arts):
    """Side plates with what is bolted to them: idler gear, ribbon drive, loudspeaker."""
    obs = [*side_plate(LEFT, m, True), *side_plate(RIGHT, m, False)]
    k = kit(arts)
    for x, s in ((LEFT, 1), (RIGHT, -1)):
        for y in (214, 456):
            bolt(k, x + s * 11, y, FLOOR + 2.4, "z", 4.2)
        o = "-x" if x < 0 else "x"
        for y, z in ((322, 752), (344, 752)):  # ends of the print bar
            bolt(k, x - s * 1.2, y, z, o, 5.0, 3.6)
        k.at(x - s * 1.2, SHAFT[0], SHAFT[1])
    k.at().box(3.0, 26, 40, "steelgrey", x=-247.5, y=400, z=728)
    # ribbon drive: pulley, shaft along the left side, eccentric with its rod at the rear
    pulley(k, DRIVE_X, BELT_Y[0] - 2, BELT_Y[1] + 2)
    k.at(DRIVE_X, 0, BELT_Z).tube([(4.8, 246), (4.8, 444)], "bright", "y", 12)
    for y in (260, 430):
        k.at().box(52, 3.0, 50, "steelgrey", x=-269, y=y, z=FLOOR)
        k.box(52, 20, 2.4, "steelgrey", x=-269, y=y + (11 if y < 300 else -11), z=FLOOR)
        k.at(DRIVE_X, y, BELT_Z).tube([(10, -4), (10, 6)], "bright", "y", 16)
    k.at(DRIVE_X + 2.5, 0, BELT_Z).tube([(14, 402), (14, 414)], "black2", "y", 20)
    k.at().box(5, 6, 30, "bright", x=DRIVE_X + 14, y=408, z=734)
    # loudspeaker of the bell, inside the right plate
    k.at(0, 414, 744).tube([(34, 232), (36, 234), (36, 238), (30, 246), (14, 248.6)], "steelgrey", "x", 28)
    k.tube([(9, 231), (31, 231.8), (31, 232.1)], "speaker", "x", 28)
    for x in (LEFT + 9, RIGHT - 9):  # guide rollers of the ribbon at the rear corners
        k.at(x, 450, 0).tube([(3, FLOOR), (3, 756), (7, 756), (7, 776), (3, 776.4), (3, 779)], "black2", "z", 12)
    for x, s in ((LEFT, 1), (RIGHT, -1)):  # what stays when the bare shafts lift out: stiffener, bumper, front rollers
        o = "-x" if s > 0 else "x"
        k.at(x - s * 2.8, 274, 730).tube([(27, -1.4), (27, 1.4)], "steelgrey", "x", 28)
        for y in RAILS:
            bolt(k, x - s * 4.2, y, RAIL_Z, o, 4.4, 4.0)
        a, b = sorted((x + s * 1.4, x + s * 41))
        k.at(0, *BUMPER).tube([(2.2, a), (2.2, b + 1)], "bright", "x", 8)
        spring(k, a, b, *BUMPER, 6.0)
        k.at(x + s * 41.6, *BUMPER).tube([(7, -0.8), (7, 0.8)], "bright", "x", 16)
        a, b = sorted((x + s * 1.2, x + s * 12))
        k.at((a + b) / 2, 304, 0).box(b - a, 7, 2, "steelgrey", z=754.6)
        k.at(x + s * 9, 304, 0).tube(
            [(3, 756.6), (3, 758), (7, 758), (7, 774), (3, 774.4), (3, 777)], "black2", "z", 12
        )
    return [*obs, k.make("bits_frame", m["bits"])]


def carriage(m, arts):
    """The two bare shafts and the carriage that slides on them."""
    k = kit(arts)
    obs = [geo.cylinder("frontrail", 6.3, LEFT + 1.3, RIGHT - 1.3, "x", m["steel"], (RAILS[0], RAIL_Z), 16)]
    # under the carriage's plate: black casting with four bushings, clamp for the belt
    k.at(CX, 276, 0).box(62, 54, 20, "carriage", z=712, taper=-2.0)
    for y in RAILS:
        for s in (-1, 1):
            k.at(CX + s * 30, y, RAIL_Z).tube([(7.6, -9), (7.6, 9)], "bright" if y < 260 else "carriage", "x", 16)
    k.at(CX, 247, 0).box(34, 5, 10, "bright", z=736)
    for s in (-1, 1):
        bolt(k, CX + s * 12, 244.6, 741, "-y", 2.6, 1.6)
    return [*obs, k.make("bits_carriage", m["bits"])]


def belt(m, arts):
    """Toothed belt round the pulleys of the carriage motor and the ribbon drive."""
    k = kit(arts)
    r0, r1 = PULLEY, PULLEY + 1.8
    path = []
    for x, a0 in ((MOTOR_X, -90), (DRIVE_X, 90)):
        path += [(x, math.radians(a0 + 180 * i / 14)) for i in range(15)]
    n = 30
    full = []
    for i, (x, a) in enumerate(path):
        full.append((x, a))
        if i == 14:
            full += [(MOTOR_X + (DRIVE_X - MOTOR_X) * j / n, a) for j in range(1, n)]
        if i == 29:
            full += [(DRIVE_X + (MOTOR_X - DRIVE_X) * j / n, math.radians(270)) for j in range(1, n)]
    y0, y1 = BELT_Y
    rows = [
        k._add([(x + r * math.cos(a), y, BELT_Z + r * math.sin(a)) for x, a in full])
        for r, y in ((r1, y0), (r1, y1), (r0, y1), (r0, y0))
    ]
    m0 = len(full)
    u0, v0, u1, v1 = k.rects["teeth"][0]
    for q in range(4):
        a, b = rows[q], rows[(q + 1) % 4]
        for i in range(m0):
            j = (i + 1) % m0
            uv = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)] if q == 2 else "black2"
            k.poly([a + i, b + i, b + j, a + j], uv)
    ob = k.make("bits_belt", m["bits"])
    return [ob]


def motor(m, arts):
    """Direct-current motor of the carriage with the encoder behind it."""
    k = kit(arts)
    x, z = MOTOR_X, BELT_Z
    pulley(k, x, BELT_Y[0] - 2, BELT_Y[1] + 2)
    k.at(x, 0, z).tube([(6, 244), (6, 262), (13, 262), (13, 265)], "bright", "y", 16)
    k.at(x, 0, 0).box(62, 6, 60, "motor", y=268, z=z - 30, taper=0.4)
    k.at(x, 0, z).tube([(28, 271), (29.5, 273), (29.5, 366), (28, 368)], "motor", "y", 32)
    k.at(x, 0, 0).box(62, 6, 60, "motor", y=360, z=z - 30, taper=0.4)
    k.at(x, 0, 0).box(66, 44, 60, "black2", y=391, z=z - 30, taper=1.2)
    k.box(40, 3, 28, "steelgrey", y=414, z=z - 14)
    for y, w, h in ((300, 22, 14), (330, 26, 16)):  # paper labels: their print cannot be read
        k.at(x, y, z + 29.7).box(h, w, 0.25, "paper")
    for y, q in ((267, 708), (267, 738), (356, 722)):  # hexagonal stand-offs to the side plate
        k.at(0, y, q).tube([(4, RIGHT + 4.4), (4, x - 26)], "bright", "x", 6)
    return [k.make("bits_motor", m["bits"])]


def shafts(m, arts):
    """What slides out with the paper-advance knob: its gear, the clips and the idler gear that drives it."""
    k = kit(arts)
    gear(k, -263, -256, SHAFT, 14.6, 20, "gear", 8.5)
    gear(k, -262.5, -256.5, IDLER, 31.5, 48, "whitegear", 5.0)
    k.at(0, *IDLER).tube([(5, -257), (5, -245)], "bright", "x", 12)
    for x in (LEFT - 4, RIGHT + 4):
        k.at(x, *LOWER).tube([(7.5, -0.6), (7.5, 0.6)], "bright", "x", 14)
    return [k.make("bits_shafts", m["bits"])]


def paper_motor(m, arts):
    k = kit(arts)
    k.at(0, *STEP).tube([(9.8, -243.0), (9.8, -238.4)], "bright", "x", 16)
    k.tube([(3.2, -264), (3.2, -243)], "bright", "x", 10)
    gear(k, -262.5, -256.5, STEP, 8.6, 12, "whitegear", None, 1.8)
    k.at(0, *STEP).tube([(30, -196), (30, -194.6), (8, -194.4), (8, -192)], "steelgrey", "x", 28)
    k.at(-212, STEP[0], STEP[1] + 33.9).box(26, 14, 0.4, "paper")
    return [k.make("bits_stepper", m["bits"])]


def deck(m, arts):
    """Under the spools: drivers and ratchet wheels."""
    k = kit(arts)
    for x in (-49, 53):
        k.at(x, 411, 0).tube([(20, 799.2), (20, 800.6)], "black2", "z", 24)
        k.tube([(3.4, 800.6), (3.4, 816)], "black2", "z", 12)
        k.tube([(24, 790), (24, 793), (9, 793), (9, 796.8)], "black2", "z", 30)
    k.at(2, 430, 0).box(30, 14, 3, "bright", z=799.2, taper=1)
    return [k.make("bits_deck", m["bits"])]


def head(m, arts):
    """The wire guide at the nose and the four screws; coils, leads and board are the closed model's own."""
    k = kit(arts)
    k.at(CX, 0, 0).box(15, 9, 14, "headbody", y=307, z=752, taper=1)
    for s in (-1, 1):
        for y, x in ((286, 11), (258, 18)):
            bolt(k, CX + s * x, y, 764, "z", 2.8, 2.0)
    return [k.make("bits_head", m["bits"])]


def keyboard(m, arts):
    """Under the bezel: rim, contacts of the keys, the board that joins them."""
    w, h = PANEL
    k = kit(arts)
    k.at(0, h / 2, 0)
    for s in (-1, 1):  # the rear edge stands further in: the housing is lifted straight up past the sloping panel
        k.box(2 * w - 8, 2.0, 14, "black2", y=-h / 2 + 4 if s < 0 else h / 2 - 12, z=-24)
        k.box(2.0, h - 18, 14, "black2", x=s * (w - 5), y=-4, z=-24)
    for q in la.keys():
        x, y = q.x + q.w / 2, la.ROW1 - q.y - q.h / 2 - h / 2
        if abs(y) < h / 2 - 8 and abs(x) < w - 12:
            k.box(13, 13, 8, "beige", x=x, y=y, z=-17.6)
    k.box(2 * w - 60, h - 26, 1.6, "boardgreen", x=20, y=-4, z=-21, floor=True)
    for i in range(14):
        k.at(-150 + i * 27, h / 2 + (18 if i % 2 else -14), -21.2, 0, 180).dip(14 if i % 3 else 16, 7.62)
    ob = k.make("bits_keyboard", m["bits"])
    return [lay(ob)]


def control(m, arts):
    """Board under the left end of the key panel: mode keys, lamps and the power switch hang on it."""
    k = kit(arts)
    k.at(-202, 52, -33).box(88, 86, 1.6, "boardgreen", floor=True)
    for i in range(8):
        k.at(la.CTRL_X + (i % 4) * la.CTRL_P, la.CTRL_V[i // 4], -31.4).box(13, 13, 5, "beige", taper=0.6)
    for i, x in enumerate(la.LAMPS):
        k.at(x, 22, -31.4).tube([(2.6, 0), (2.6, 5), (1.4, 6)], "red" if i == 4 else "smdr", "z", 10)
        k.at(x, 12, -31.4).axial(6.4, 1.2, 10, "resist", n=6)
    k.at(-208, 87, -31.4).box(32, 12, 5.4, "black2", taper=0.4)
    k.at(-166, 76, -31.4).box(9, 30, 6, "berg", taper=0.4)
    return [lay(k.make("bits_control", m["bits"]))]
