"""Units inside the Workgroup Server 95: power supply with its handles, fan and board cable, loudspeaker, contacts of the key lock.
Tower's own frame (wgs95_case.py). Sizes and grades: wgs95.sources.md, "Inside"."""

import math

import geo
from machines import wgs95_layout as lay
from machines import wgs95_rear as rear
from machines.ibm5160_boards import Kit
from machines.quadra800_open_units import blades
from machines.wgs95_case import KEY

PSU = (-45.0, 75.0, -93.0, 211.0, 183.0, 352.0)  # x0, x1, y0, y1, z0, z1
FAN = (15.0, 269.0)  # its axis: x, z
SIDE = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # own x to the rear, own y up, own z to the open side
WIRES = ("wblack", "wred", "wblack", "wred", "wwhite", "wblack", "wred", "wblack", "worange", "wblack", "wred", "wblack", "wred", "wblue", "wblack", "worange", "wred", "wblack", "wred", "wblack")  # fmt: skip


def kit(arts):
    return Kit(arts["in"])


def side(arts, x=0.0):
    return Kit(arts["in"], (x, 0, 0), SIDE)


def supply(m, arts):
    """Closed steel box by Delta Electronics; nobody opens it, so only its outside is modelled."""
    x0, x1, y0, y1, z0, z1 = PSU
    s = m["zinc"]
    box = geo.box("psubox", (x1 - x0 - 1.2, y1 - y0, z1 - z0), ((x0 + x1) / 2 - 0.6, (y0 + y1) / 2, z0), s, 0.6, 1)
    # the plate on the open side runs forward over the fan and carries the drives
    plate = [(y1, z0), (y1, z1), (-219, z1), (-219, 326), (-158, 326), (y0, 269), (y0, z0)]
    face = geo.prism("psuplate", plate, "x", x1 - 1.2, x1, s)
    wells = [geo.box("c", (24, 20, 138), (x1, y, 189), None, 0) for y in (-58.5, 173.5)]
    geo.cut(face, [geo.box("c", (24, 20, 138), (x1, y, 189), None, 0) for y in (-58.5, 173.5)], s)
    geo.cut(box, wells, m["board"])
    out = [box, face]
    out.append(geo.box("psuflange", (30, 92, 1.2), (x1 - 15.6, y0 - 46, z1 - 1.2), s, 0))
    # rear end behind the grille, with its brackets and three screws
    a0, a1, c0, c1 = rear.PSU
    tail = geo.box("psutail", (a1 - a0 - 4, 37, c1 - c0 - 3), ((a0 + a1) / 2, y1 + 18.5, c0 + 1.5), s, 0.6, 1)
    out.append(tail)
    out.append(geo.box("psuear", (1.2, 26, 35.4), (x1 - 0.6, y1 + 11, z1 - 36), s, 0))
    out.append(geo.box("psuear", (1.2, 24, 26), (x1 - 0.6, y1 + 10, 199), s, 0))
    k = kit(arts)
    k.at((a0 + a1) / 2, y1 + 37.05, (c0 + c1) / 2, 180, 0, 90).label("psuback", a1 - a0 - 6, c1 - c0 - 6)
    q = side(arts, x1)
    q.at(39, 255, 0.05).label("l_psu", 124, 85)
    q.at(114, 243, 0.1).label("l_rounds", 24, 46)
    q.at(10, 313, 0.05).label("l_bars", 66, 20)
    for y, z in ((y1 + 18, z1 - 8), (y1 + 16, 208), (-211, 339), (-22, 236), (131, 224)):
        q.at(y, z).screw(3.4, 0, 1.6)
    for y in (-158, 60):  # long holes in the upper edge
        q.at(y, 343).box(34, 6, 0.1, "black")
    for y in (-58.5, 173.5):  # cream handles, slightly bowed
        pts = [
            (y - 2, 194, -7),
            (y - 2, 204, -2),
            (y - 3, 230, 1.4),
            (y - 3, 258, 2.6),
            (y - 3, 286, 1.4),
            (y - 2, 312, -2),
            (y - 2, 322, -7),
        ]
        for (a, b, c), (d, e, f) in zip(pts, pts[1:], strict=False):
            q.at()
            n = q._add(
                [
                    (a - 4, b, c),
                    (a + 4, b, c),
                    (d + 4, e, f),
                    (d - 4, e, f),
                    (a - 4, b, c - 2.4),
                    (a + 4, b, c - 2.4),
                    (d + 4, e, f - 2.4),
                    (d - 4, e, f - 2.4),
                ]
            )
            for g in ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (4, 0, 3, 7)):
                q.poly([n + i for i in g], "handle")
        q.at(y, 258, -9.0).box(18, 136, 0.4, "lidgrey")
    for y in SOCKETS:  # sockets for the drives' power cables, in the lower side
        k.at(48, y, z0, 0, 180).box(9, 17, 2.4, "molex")
        for i in range(4):
            k.box(3, 3, 0.1, "black", 0, (i - 1.5) * 4.2, 2.4)
    k.at(44, 183, z0, 0, 180).tube([(12, 0), (12, 2.2), (9, 3)], "simmdark", "z", 16)
    return [*out, k.make("bits_supply", m["inside"]), q.make("bits_supply2", m["inside"])]


SOCKETS = (138.0, 112.0, 85.0, 58.0)


def board_cable(m, arts):
    """Twenty wires from the supply to the logic board, tied twice."""
    k = kit(arts)
    u0, v0, u1, v1 = lay.POWER
    y0, z0 = lay.at((u0 + u1) / 2, (v0 + v1) / 2)
    b = Kit(arts["in"], (lay.X, y0, z0), SIDE)
    b.at(0, 0, 12.9).box(u1 - u0 - 1, v1 - v0 - 1, 15, "molex", floor=True)
    b.box(8, 3, 6, "molex", 0, -(v1 - v0) / 2 - 1, 0)
    for i in range(20):
        a, s = i // 2, i % 2
        r, t = (6.0 if i % 3 else 2.6), 2 * math.pi * i / 20
        c, d = r * math.cos(t), r * math.sin(t)
        y, z = y0 + (a - 4.5) * 4.2, z0 + (s - 0.5) * 4.2
        k.lead([(44 + c, 183 + d, 184), (44 + c, 183 + d, 177), (36 + c, 176 + d, 165 + d * 0.6), (12 + c * 0.6, 152 + d * 0.7, 160 + d * 0.6), (-18, y0 + 30 + (a - 4.5) * 2, 160 + c * 0.7), (-40, y + 6, z - 2), (lay.X + 34, y, z), (lay.X + 27, y, z)], 1.25, WIRES[i], 5, 3)  # fmt: skip
    k.at(24, 164, 162, 20, 90).tube([(7.6, -1.6), (8.0, 0), (7.6, 1.6)], "clip", "z", 10)
    return [k.make("bits_harness", m["inside"]), b.make("bits_harness2", m["inside"])]


def fan(m, arts):
    """120 mm fan in front of the supply, a bright wire guard on its front."""
    cx, cz = FAN
    a, b, n = PSU[2] - 0.6, PSU[2] - 39.6, 32
    ring, waist = geo.rrect(119, 119, 7, 7, cx, cz), geo.rrect(117, 117, 40, 7, cx, cz)
    core = [
        (
            cx + 56.5 * math.cos(math.radians(-90 + 360 * (i + 0.5) / n)),
            cz + 56.5 * math.sin(math.radians(-90 + 360 * (i + 0.5) / n)),
        )
        for i in range(n)
    ]
    p = [geo.loft("fanframe", [geo.xz(ring, b), geo.xz(ring, b + 5), geo.xz(waist, b + 6), geo.xz(waist, a - 6), geo.xz(ring, a - 5), geo.xz(ring, a), geo.xz(core, a), geo.xz(core, b), geo.xz(ring, b)], m["fan"], False, False)]  # fmt: skip
    q = blades(m, 0, 0, 0)
    geo.move(q, (cx, b + 20, cz), (0, 0, -90))
    p.append(q)
    k = kit(arts)
    k.at(cx, b + 6, cz).tube([(23, 0), (24.6, 1), (24.6, 29), (22, 30)], "fan", "y", 24)
    k.at(cx, a - 1.6, cz).tube([(22, -5), (23, -1), (23, 0)], "fan", "y", 24)
    for i in range(4):
        t = math.radians(45 + 90 * i)
        k.at().wire(
            [
                (cx + 22 * math.cos(t), a - 3, cz + 22 * math.sin(t)),
                (cx + 57 * math.cos(t), a - 3, cz + 57 * math.sin(t)),
            ],
            2.4,
            "fan",
            6,
        )
    y = b - 1.2
    for r in (14, 24, 34, 44, 54):  # guard: rings on four spokes
        k.at().wire(
            [(cx + r * math.cos(math.radians(t)), y, cz + r * math.sin(math.radians(t))) for t in range(0, 361, 15)],
            0.8,
            "alu",
            5,
        )
    for i in range(4):
        t = math.radians(45 + 90 * i)
        k.at().wire(
            [
                (cx + 14 * math.cos(t), y - 1, cz + 14 * math.sin(t)),
                (cx + 72 * math.cos(t), y - 1, cz + 72 * math.sin(t)),
            ],
            0.9,
            "alu",
            5,
        )
        k.at(cx + 72 * math.cos(t), y - 0.4, cz + 72 * math.sin(t), 0, 0, 90).screw(3.2, 0, 1.6)
    p.append(k.make("bits_fan", m["inside"]))
    return p


# --- loudspeaker and key lock -----------------------------------------------------------------

SPK = (18.0, 108.0)


def speaker(m, arts):
    x, z = SPK
    k = kit(arts)
    k.at(x, -245, z).tube([(1.5, 5, "conecap"), (8, 3.6, "conecap"), (12, 6.4), (34, 2.0), (42, 0.6), (47, 2.4), (52, 0.4, "tantblack"), (56, 0.4, "tantblack"), (56, 2.2, "tantblack"), (50, 3.4, "tantblack"), (26, 27, "tantblack"), (25, 30, "tantblack"), (12, 30.4, "gilt"), (12, 52, "gilt"), (10.6, 53, "gilt")], "cone", "y", 32)  # fmt: skip
    for i in range(4):  # screws at the corners of the basket
        t = math.radians(45 + 90 * i)
        k.at(x + 53 * math.cos(t), -242.6, z + 53 * math.sin(t), 0, 0, -90).screw(2.6, 0, 1.4)
    k.at(x - 46, -230, z - 14).box(3, 10, 16, "phenolic")
    return [k.make("bits_speaker", m["inside"])]


def twisted(k, pts, turns, r=1.1, col="wblack"):
    """A pair of wires twisted round each other along a smooth path."""
    from machines.ibm5160_boards import smooth

    path = smooth(pts, 7)
    n = len(path)
    for s in (0, math.pi):
        out = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            a = d.cross(geo.Vector((0.3, 0.2, 0.93))).normalized()
            b = d.cross(a)
            t = s + 2 * math.pi * turns * i / n
            out.append(p + (a * math.cos(t) + b * math.sin(t)) * r)
        k.wire(out, 0.85, col, 5)


def speaker_lead(m, arts):
    k = kit(arts)
    y, z = lay.at((lay.SPEAKER[0] + lay.SPEAKER[2]) / 2, (lay.SPEAKER[1] + lay.SPEAKER[3]) / 2)
    x = lay.X + 6.4
    k.at(x, y, z, 0, 90).box(5.4, 5.6, 9, "simmdark", floor=True)
    k.at(SPK[0] - 46, -219.4, SPK[1] - 14 + 8).box(5, 5, 7, "simmdark", floor=True)
    twisted(
        k.at(),
        [
            (x + 9, y, z),
            (x + 16, y - 4, z - 2),
            (-46, y - 34, 24),
            (-22, -166, 18),
            (-10, -206, 26),
            (-11, -216, 60),
            (SPK[0] - 46, -219, SPK[1] - 6),
        ],
        13,
    )
    return [k.make("bits_spklead", m["inside"])]


def key_contacts(m, arts):
    """Contact block behind the lock, with the lead to the logic board."""
    x, z = KEY
    k = kit(arts)
    k.at(x, -230.6, z).tube([(8.4, 0), (8.8, 1), (8.8, 12), (7, 13), (7, 21), (6, 22)], "simmdark", "y", 16)
    for s in (-1, 1):
        k.at(x + s * 3, -208.4, z).box(0.8, 5, 4, "pin", z=-2)
    y, zz = lay.at((lay.KEYSWITCH[0] + lay.KEYSWITCH[2]) / 2, (lay.KEYSWITCH[1] + lay.KEYSWITCH[3]) / 2)
    xx = lay.X + 11.6
    k.at(xx, y, zz, 0, 90).box(7, 8, 9, "nylonwhite", floor=True)
    twisted(
        k.at(),
        [
            (x, -204, z),
            (x + 3, -194, z - 4),
            (x + 8, -186, z - 26),
            (x + 14, -168, zz + 24),
            (xx + 14, y - 16, zz + 6),
            (xx + 15, y, zz),
            (xx + 9, y, zz),
        ],
        9,
    )
    return [k.make("bits_keylead", m["inside"])]


def rods(m):
    """What carries a press on the two buttons in front to the switches on the board."""
    from machines.wgs95_case import BUTTONS

    return [geo.cylinder("rod", 3.0, -226, -189.4, "y", m["case"], q, 14, 0.4) for q in BUTTONS]
