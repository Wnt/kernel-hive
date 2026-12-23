"""The printing works of the LA120 as parts: frame, tractors, ribbon, print head, carriage, belt, bar and the two motors.

Housing frame, millimetres. Places come from la120_layout.py: the plan view B-B and section C-C of DEC's print set.
"""

import math

import bits
import geo
from machines import la120_case as case
from machines import la120_layout as lay

PX = lay.PLATE_X


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in_rects"])


def rod(name, r, x0, x1, yz, mat, n=16):
    return geo.cylinder(name, r, x0, x1, "x", mat, yz, n)


def gear(name, r, x0, x1, yz, mat, teeth):
    """Spur gear along x."""
    y, z = yz
    pts = []
    for i in range(teeth):
        for a, q in ((-0.3, r - 2.0), (-0.16, r), (0.16, r), (0.3, r - 2.0)):
            t = 2 * math.pi * (i + a) / teeth
            pts.append((y + q * math.cos(t), z + q * math.sin(t)))
    return geo.prism(name, pts, "x", x0, x1, mat)


def spring(k, x0, x1, y, z, r=7.0, turns=9, wire=1.3):
    """Coil spring along x."""
    n = turns * 8
    k.at(0, 0, 0).wire(
        [
            (x0 + (x1 - x0) * i / n, y + r * math.cos(math.pi * i / 4), z + r * math.sin(math.pi * i / 4))
            for i in range(n + 1)
        ],
        wire,
        "tin",
        5,
    )


def side_plate(m, s):
    """Steel side plate: tall behind the platen, low in front where the ribbon and the carriage pass, with a foot along the base."""
    prof = [(38, 160, 14), (110, 157, 14), (138, 140, 10), (138, 44, 3), (165, 44, 4), (165, 2, 0), (-83, 2, 0), (-83, 18, 4), (-45, 18.5, 3), (-41.8, 22, 0), (-41.8, 36, 0),
            (-33, 45.5, 3), (13, 45.5, 0), (13, 74, 2), (16.6, 90, 4), (17.5, 142, 12)]  # fmt: skip
    a, b = sorted((s * (PX - 1), s * (PX + 1)))
    ob = geo.prism("side_plate", case.round_off(prof, 4), "x", a, b, m["bronze"])
    holes = [(105, 118, 16)] if s > 0 else [(lay.PINION[0], lay.PINION[1], 13)]
    for y, z, r in (*holes, (60, 22, 9), (-10, 12, 5), (66, 128, 3.2), (120, 70, 3.2)):
        geo.cut(ob, [geo.cylinder("s", r, a - 5, b + 5, "x", None, (y, z), 16)], m["bronze"])
    # both tractor shafts slide out through round holes
    geo.cut(ob, [geo.cylinder("s", 8.5, a - 5, b + 5, "x", None, (47, 147), 16)], m["bronze"])
    geo.cut(ob, [geo.cylinder("s", 6.2, a - 5, b + 5, "x", None, (36, 109), 16)], m["bronze"])
    x0, x1 = sorted((s * (PX - 20), s * (PX - 1)))
    foot = geo.box("side_foot", (x1 - x0, 246, 2), ((x0 + x1) / 2, 41, 2), m["bronze"], 0)
    return [ob, foot]


def frame(m, arts):
    """What stays on the base: side plates, ribbon deck with its ratchets, rear carriage shaft, ribbon drive, idlers, bumpers."""
    k = kit(arts)
    out = [
        *side_plate(m, -1),
        *side_plate(m, 1),
        rod("carriage_shaft", 6.35, -PX - 3, PX + 3, lay.REAR_SHAFT, m["steel"]),
    ]
    # ribbon deck, open where the feed motor hangs through and at the right
    deck = geo.box("deck", (439, 110, 1.6), (0, 110, lay.DECK - 1.6), m["bronze"], 0)
    for x0, x1, y0, y1 in ((-219, -123, 64, 172), (119, 202, 56.5, 124), (114, 196, 146, 159)):
        geo.cut(deck, [geo.box("s", (x1 - x0, y1 - y0, 20), ((x0 + x1) / 2, (y0 + y1) / 2, 20), None, 0)], m["bronze"])
    out.append(deck)
    out.append(geo.box("deck_lip", (439, 1.6, 20), (0, 55.8, lay.DECK - 20), m["bronze"], 0))
    out.append(geo.box("deck_lip", (330, 1.6, 16), (54, 164.2, lay.DECK - 16), m["bronze"], 0))
    out.append(
        geo.prism(
            "paper_guide", [(33, 58), (34.2, 58), (24.6, lay.FLOOR), (23.4, lay.FLOOR)], "x", -214, 214, m["steel"]
        )
    )
    for x, y in lay.SPOOLS:
        k.at(x, y, lay.DECK).tube([(24, 0), (24, 2.4), (6.0, 2.6), (6.0, 26), (4.6, 28)], "gearblack", "z", 20)
        for s in (-1, 1):
            k.at(x + s * 15, y, lay.DECK).tube([(2.4, 0), (2.4, 7), (1.6, 8)], "gearblack", "z", 8)
        k.at(x, y, lay.DECK - 14).tube(
            [(26 - (i % 2) * 2.2, z) for i, z in enumerate((0, 0.01, 9, 9.01))], "gearblack", "z", 24
        )
        k.at(x, y, lay.DECK - 26).tube([(12, 0), (12, 12)], "tin", "z", 12)
    for x, y in (*lay.POSTS, *lay.CORNERS):  # flanged ribbon rollers
        z = lay.DECK if (x, y) in lay.POSTS else 45.6
        k.at(x, y, z).tube(
            [
                (8.8, 0),
                (8.8, 1.8),
                (6.6, 2.2),
                (6.6, 28.0 - (z - lay.DECK)),
                (8.8, 28.4 - (z - lay.DECK)),
                (8.8, 30 - (z - lay.DECK)),
            ],
            "gearblack",
            "z",
            16,
        )
        k.tube([(3.4, 0), (3.4, 31.4 - (z - lay.DECK)), (2.0, 32 - (z - lay.DECK))], "tin", "z", 8)
        if (x, y) in lay.CORNERS:
            k.at(x, y, 43.6).box(20, 16, 2, "chromate", floor=True)
    # bumpers at both ends of the carriage's way
    for s in (-1, 1):
        x0, x1 = s * 182, s * 219
        spring(k, min(x0, x1), max(x0, x1), -18.7, 30)
        b = rod("bumper", 3.0, min(s * 178, s * 232), max(s * 178, s * 232), (-18.7, 30), m["steel"], 10)
        c = rod("bumper", 8.2, min(s * 178, s * 181), max(s * 178, s * 181), (-18.7, 30), m["steel"], 12)
        out += [b, c]
    # ribbon drive outside the left plate: bracket, shaft, belt pulley, eccentric
    x, z = lay.DRIVE
    out.append(geo.cylinder("ribbon_shaft", 4.0, -68, 130, "y", m["steel"], (x, z), 12))
    out.append(geo.box("bracket", (15, 1.8, 52), (-230, -34, 8), m["bronze"], 0))
    out.append(geo.box("bracket", (44, 1.8, 52), (-258, -32, 8), m["bronze"], 0))
    out.append(geo.box("bracket", (44, 1.8, 44), (-258, 98, 12), m["bronze"], 0))
    out.append(geo.box("bracket", (1.8, 132, 28), (-237.6, 32.5, 6), m["bronze"], 0))
    toothed(k, x, z, 21.0, lay.BELT_Y[0], lay.BELT_Y[1], 30)
    k.at(x, 0, z).tube([(24, lay.BELT_Y[1] + 0.2), (24, lay.BELT_Y[1] + 2.0)], "gearblack", "y", 24)
    k.at(x, 0, z).tube([(9, -36), (9, -30)], "tin", "y", 14)
    k.at(x - 2.5, 0, z).tube([(13, 104), (13, 116)], "gearblack", "y", 20)
    k.at(x, 0, z).tube([(8, 117), (8, 124)], "tin", "y", 14)
    k.at(0, 0, 0).wire([(x - 2, 110, z - 12), (x + 6, 112, 14), (x + 60, 114, 14), (-100, 112, 16)], 1.8, "tin", 6)
    # black flap behind the slot under the knob (ESTIMATE): keeps the daylight out of the works
    out.append(geo.box("flap", (1.6, 40, 112.7), (-291, 40, lay.FLOOR), m["gear"], 0))
    out.append(geo.box("flap", (14, 40, 1.6), (-284, 40, lay.FLOOR), m["gear"], 0))
    # cover switch on its bracket behind the deck
    k.at(-137, 184, 2).box(30, 24, 36, "chromate", z=0)
    k.tube([(7, 36), (7, 44), (5.5, 45)], "gearblack", "z", 12)
    out.append(k.make("bits_frame", m["inside"]))
    return out


def toothed(k, x, z, r, y0, y1, n, col="ralu"):
    """Toothed belt wheel along y."""
    pts = []
    for i in range(n):
        for a, q in ((-0.3, r - 1.6), (-0.18, r), (0.18, r), (0.3, r - 1.6)):
            t = 2 * math.pi * (i + a) / n
            pts.append((x + q * math.cos(t), z + q * math.sin(t)))
    k.at(0, 0, 0)
    a, b = k._add([(u, y0, w) for u, w in pts]), k._add([(u, y1, w) for u, w in pts])
    c = len(pts)
    for i in range(c):
        j = (i + 1) % c
        k.poly([a + i, a + j, b + j, b + i], col)
    k.poly([a + i for i in reversed(range(c))], col)
    k.poly([b + i for i in range(c)], col)


def belt(m, arts):
    """Toothed belt round the drive wheel of the ribbon and the pulley of the motor."""
    k = kit(arts)
    (x0, z0), (x1, z1), r0, r1 = lay.DRIVE, lay.SERVO[:2], 21.7, 14.7
    y0, y1 = lay.BELT_Y[0] + 1, lay.BELT_Y[1] - 1
    lean = math.degrees(math.asin((r0 - r1) / (x1 - x0)))
    path = []
    for x, z, r, a0, a1, n in ((x0, z0, r0, 270 + lean, 90 - lean, 14), (x1, z1, r1, 90 - lean, lean - 90, 12)):
        turn = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        path += [(x + r * math.cos(t), z + r * math.sin(t)) for t in turn]
    n = len(path)
    inner, outer = [], []
    for i, (x, z) in enumerate(path):
        c, r = ((x0, z0), r0) if i < 15 else ((x1, z1), r1)
        d = ((x - c[0]) / r, (z - c[1]) / r)
        inner.append((x, z))
        outer.append((x + d[0] * 1.4, z + d[1] * 1.4))
    rows = [k._add([(x, y, z) for x, z in q]) for q in (inner, outer) for y in (y0, y1)]
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = rows
        for p in (
            [c + i, c + j, d + j, d + i],
            [a + i, b + i, b + j, a + j],
            [a + i, a + j, c + j, c + i],
            [b + j, b + i, d + i, d + j],
        ):
            k.poly(p, "beltblack")
    ln = x1 - x0
    for i in range(1, 104):  # teeth on the straight runs
        x = x0 + ln * i / 104
        t = i / 104
        r = r0 + (r1 - r0) * t
        k.at(x, (y0 + y1) / 2, z0 + r - 1.1).box(2.4, y1 - y0, 1.2, "beltblack", floor=True)
        k.at(x, (y0 + y1) / 2, z0 - r).box(2.4, y1 - y0, 1.2, "beltblack")
    return [k.make("bits_belt", m["inside"])]


def ribbon(m, arts):
    """Two spools of inked ribbon and the way of the ribbon round the rollers to the print head."""
    k = kit(arts)
    z0, z1 = 47.5, 61.0
    for x, y in lay.SPOOLS:
        k.at(x, y, 0).tube(
            [
                (37.5, z0 - 2.4),
                (37.5, z0 - 0.8),
                (35, z0 - 0.7),
                (35, z1),
                (37.5, z1 + 0.2),
                (37.5, z1 + 1.8, "spool"),
                (6.6, z1 + 1.9, "spool"),
                (6.6, z0 - 2.4),
            ],
            "inkribbon",
            "z",
            36,
        )
        for s in (-1, 1):  # slots for the two pins of the drive plate
            k.at(x + s * 15, y, z1 + 1.9).tube([(2.9, -0.05), (2.9, 0.06)], "black", "z", 12)
        for a in (30, 150, 270):
            t = math.radians(a)
            k.at(x + 27 * math.cos(t), y + 27 * math.sin(t), z1 + 1.88, a).box(9, 3.6, 0.08, "black")
    q = 9.6

    def arc(c, a0, a1, r=q, n=5):
        return [
            (
                c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
            )
            for i in range(n + 1)
        ]

    fl, fr, rl, rr = lay.CORNERS
    pl, pr = lay.POSTS
    hx = lay.HEAD_X
    path = [(-84, 116), *arc(pl, 20, 90), *arc(rl, 90, 180), *arc(fl, 180, 275), *arc((hx - 31, -4.5), 120, 88, 8.6, 2), (hx, 2.7), *arc((hx + 31, -4.5), 92, 60, 8.6, 2),
            *arc(fr, 265, 360), *arc(rr, 0, 90), *arc(pr, 90, 160), (82, 116)]  # fmt: skip
    rows = []
    for side in (-0.12, 0.12):
        pts = []
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            d = math.dist(a, b) or 1
            nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
            pts.append((p[0] + nx * side, p[1] + ny * side))
        rows.append([k.at(0, 0, 0)._add([(x, y, z) for x, y in pts]) for z in (z0, z1)])
    (a0, a1), (b0, b1) = rows
    for i in range(len(path) - 1):
        k.poly([a0 + i + 1, a0 + i, a1 + i, a1 + i + 1], "inkribbon")
        k.poly([b0 + i, b0 + i + 1, b1 + i + 1, b1 + i], "inkribbon")
        k.poly([a1 + i, b1 + i, b1 + i + 1, a1 + i + 1], "inkribbon")
    return [k.make("bits_ribbon", m["inside"])]


def head(m, arts):
    """Print head: nose at the paper, wedge with its label, heat shield, seven magnets in a fan and the clamp of the cable."""
    k = kit(arts)
    x = lay.HEAD_X
    out = [geo.box("head", (26, 20, 26), (x, -8, 52), m["panel"], 2, 2)]
    out.append(
        geo.hull(
            "head",
            [(x - 29, -66, 68.4), (x + 29, -66, 68.4), (x + 14, -10, 68.4), (x - 14, -10, 68.4)],
            [(x - 27, -65, 80), (x + 27, -65, 80), (x + 11, -8, 80), (x - 11, -8, 80)],
            m["panel"],
            1.6,
            2,
        )
    )
    out.append(geo.box("head_fins", (18, 6, 5), (x, -7, 79), m["steel"], 0.6, 1))
    k.at(x, -34, 80.15).label("headlabel", 22, 26)
    for dx, y in ((-21, -50), (21, -50), (-12.5, -20), (12.5, -20)):
        k.at(x + dx, y, 79.6).tube([(3.6, 0), (3.6, 2.6), (2.2, 3.0)], "tin", "z", 6)
    # snap-on heat shield of black plastic, wider and higher toward the operator
    low = [(x - 33, -78, 62), (x + 33, -78, 62), (x + 22, -54, 70), (x - 22, -54, 70)]
    high = [(x - 31, -76, 84.4), (x + 31, -76, 84.4), (x + 16, -54, 80.6), (x - 16, -54, 80.6)]
    out.append(geo.hull("head_shield", low, high, m["gear"], 2.0, 2))
    # seven magnets in thick barrels, four above and three below, spread like a fan; one for each needle
    for z, spread in ((75.4, (-30, -10, 10, 30)), (60.6, (-20, 0, 20))):
        for deg in spread:
            a = math.radians(deg)
            k.at(x + 43 * math.sin(a), -46 - 25 * math.cos(a), z, deg + 180)
            k.tube(
                [(6.4, 0), (6.4, 21), (7.4, 21.6), (7.4, 28.4), (6.6, 29.4), (2.6, 29.4), (2.4, 28.6)],
                "canblack",
                "y",
                16,
            )
            k.tube([(6.55, 17.6), (6.55, 19.0)], "clipdark", "y", 16)
    # plate below the barrels on which the flat cable is clamped
    k.at(x, 0, 0).box(38, 3, 20, "gearblack", y=-61.5, z=49.5, floor=True)
    k.box(34, 22, 2.4, "gearblack", y=-73, z=49.5, floor=True)
    k.box(31, 5, 2.0, "clipdark", y=-79, z=47.5, floor=True)
    out.append(k.make("bits_head", m["inside"]))
    return out


def carriage(m, arts):
    """Black moulding that runs on two steel shafts; the belt lies in the grooves of its front edge. The front shaft comes with it."""
    k = kit(arts)
    x, (y, z) = lay.HEAD_X, lay.FRONT_SHAFT
    out = [rod("carriage_shaft", 6.35, -226, 226, lay.FRONT_SHAFT, m["steel"])]
    k.at(x, 0, 0).box(66, 44, 4.5, "gearblack", y=-19, z=47.1, floor=True)
    for s in (-1, 1):
        ring(k, x + s * 26, y, z, 12.4, 6.9, 22)
        ring(k, x + s * 38.5, y, z, 9.4, 6.9, 5, "brass")
        k.at(x + s * 26, 0, 0).box(13, 12, 5.0, "gearblack", z=47.1, y=-3, floor=True)
        k.at(x + s * 31, -4.5, 51).tube(
            [(8.0, 0), (8.0, 1.4), (6.2, 1.8), (6.2, 10.6), (8.0, 11), (8.0, 12.6), (2.4, 12.7), (2.4, 14)],
            "gearblack",
            "z",
            16,
        )
        k.at(x + s * 31, -4.5, 47.1).box(15, 13, 3.9, "gearblack", floor=True)
        for dx, dy in ((21, -30), (12, -20)):
            k.at(x + s * dx, dy, 51.5).tube([(4.6, 0), (4.6, 15.5), (2.0, 15.6), (2.0, 14)], "gearblack", "z", 12)
    k.at(x, -47.5, 57.6).box(74, 15, 3.4, "gearblack", floor=True)
    for i in range(14):  # grooves for the teeth of the belt
        k.at(x + (i - 6.5) * 5.08, -47.5, 61).box(2.4, 13, 1.8, "gearblack")
    # adjusting lever with its number scale
    k.at(x + 46, -35.5, 50).box(3, 7, 24, "tin", taper=0.4)
    k.at(x + 46, -35.5, 73).box(8, 9, 3, "gearblack", taper=0.5)
    k.at(x + 42, -30, 44).box(1.8, 26, 16, "gearblack", floor=True)
    out.append(k.make("bits_carriage", m["inside"]))
    return out


def ring(k, x, y, z, r, q, w, col="gearblack", n=20):
    """Bush: a short pipe along x."""
    k.at(x, y, z)
    a = [
        k._add([(d, t * math.cos(2 * math.pi * i / n), t * math.sin(2 * math.pi * i / n)) for i in range(n)])
        for d, t in ((-w / 2, r), (w / 2, r), (w / 2, q), (-w / 2, q))
    ]
    for u, v in zip(a, [*a[1:], a[0]], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([u + i, u + j, v + j, v + i], col)


def shafts(m, arts):
    """Line-feed knob with its gear, the square drive shaft, the round support shaft and the idler gear that meets the motor."""
    (y, z), (iy, iz) = lay.KNOB_AXIS, lay.IDLER
    x0, x1 = lay.GEAR_X
    g = m["gear"]
    out = [rod("knob_shaft", 6, -291, -238, (y, z), g), gear("feed_gear", 22, x0, x1, (y, z), g, 32), gear("idler_gear", 30, x0, x1, (iy, iz), g, 44),
           rod("gear_hub", 11, -252, x0, (y, z), g), rod("gear_hub", 12, -250, x0, (iy, iz), g), rod("gear_stub", 4, -254, -223, (iy, iz), m["steel"], 10)]  # fmt: skip
    # black guard under the knob's shaft (ESTIMATE): with the flap on the base it closes the view through the cover's slot
    out.append(geo.box("shaft_guard", (1.4, 32, 31), (-289.4, y, 103), g, 0))
    k = kit(arts)
    k.at(0, y + 8, z + 7).tube([(8, -240), (8, -229), (6.5, -228.9), (6.5, -223.5)], "nylon", "x", 16)
    out.append(k.make("bits_shafts", m["inside"]))
    return out


def feed_motor(m, arts):
    """Stepping motor inside the left side plate, its pinion reaching out through the plate."""
    k = kit(arts)
    y, z = lay.PINION
    k.at(0, y, z)
    k.tube(
        [(30, -218.5), (35, -217.8), (35, -183.5), (33, -181), (12, -180.8), (12, -178), (4, -177.8), (4, -172)],
        "canblack",
        "x",
        32,
    )
    k.tube([(35.4, -202), (35.4, -200)], "clipdark", "x", 32)
    k.tube([(11, -220), (11, -218)], "alu", "x", 20)
    k.tube([(4, -243), (4, -220)], "tin", "x", 10)
    for a in range(4):
        t = math.radians(45 + 90 * a)
        k.at(-219, y + 40 * math.cos(t), z + 40 * math.sin(t)).box(2.2, 12, 12, "canblack", z=-6, floor=True)
    k.at(-196, y + 20, z - 36).wire([(0, 0, 4), (4, 4, -4), (14, 6, -8), (28, 2, -8)], 2.6, "black", 7)
    k.at(-176, y + 24, z - 44).tube([(3.4, 0), (3.4, 2.6)], "tie", "x", 8)
    out = [
        gear("pinion", 9.0, lay.GEAR_X[0], lay.GEAR_X[1], (y, z), m["gear"], 13),
        k.make("bits_feed_motor", m["inside"]),
    ]
    return out


def servo(m, arts):
    """Carriage motor on the right side plate: a grey can with its label, the pulley in front and the encoder behind."""
    k = kit(arts)
    x, z, r = lay.SERVO
    k.at(x, 0, z).tube([(r - 2, -21.5), (r, -20), (r, 69), (r - 2, 70)], "motorgrey", "y", 40)
    k.tube(
        [(r - 6, 70), (r - 6, 73), (r + 2.4, 73.2), (r + 3.4, 74.2), (r + 3.4, 104), (r + 2.2, 105.4)], "black", "y", 36
    )
    for y0, y1, rect, a0, a1 in ((6, 40, "motorlabel", 30, 155), (-18, 5, "hand", 62, 110)):
        n = 10
        u0, v0, u1, v1 = k.rects[rect][0]
        ids = []
        for i in range(n + 1):
            t = math.radians(a1 + (a0 - a1) * i / n)
            ids.append(
                k._add(
                    [
                        ((r + 0.15) * math.cos(t), y0, (r + 0.15) * math.sin(t)),
                        ((r + 0.15) * math.cos(t), y1, (r + 0.15) * math.sin(t)),
                    ]
                )
            )
        for i in range(n):
            a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            k.poly([ids[i], ids[i + 1], ids[i + 1] + 1, ids[i] + 1], [(a, v0), (b, v0), (b, v1), (a, v1)])
    toothed(k, x, z, 14.0, lay.BELT_Y[0], lay.BELT_Y[1], 20, "gearblack")
    k.at(x, 0, z).tube(
        [
            (5, -41),
            (5, -36),
            (14, -35.8),
            (14, -34),
            (8, -33.8),
            (8, -27.4),
            (14, -27.2),
            (14, -25.4),
            (6, -25.2),
            (6, -24),
        ],
        "tin",
        "y",
        16,
    )
    for a in (40, 160, 280):
        t = math.radians(a)
        k.at(x + 21 * math.cos(t), -24.6, z + 21 * math.sin(t)).tube([(2.4, -2.2), (3.2, 0)], "tin", "y", 6)
    k.at(x, 40, z - r).wire([(0, 60, 2), (-6, 72, -6), (-6, 96, -14), (-10, 112, -30)], 3.0, "wgrey", 7)
    plate = geo.box("motor_plate", (76, 2.4, 66), (262, -23.2, 13), m["alu"], 0.6, 1)
    return [plate, k.make("bits_servo", m["inside"])]


__all__ = ["belt", "carriage", "feed_motor", "frame", "head", "ribbon", "servo", "shafts"]
