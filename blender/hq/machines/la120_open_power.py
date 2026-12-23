"""Power side of the LA120's cabinet: supply H7110, fan, mains entry. Housing frame, millimetres.

Only DEC's line drawings show this supply (technical manual, figures 6-24 to 6-30): shapes and places follow them, depths and
colours are estimates.
"""

import math

import bits
import geo
from inside import cable
from machines import la120_layout as lay


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in_rects"])


def supply(m, arts):
    """Tray that stands on end behind the door, its flat back to the rear: capacitors on top, transformer at the foot."""
    k = kit(arts)
    x0, x1, face, z0, z1 = lay.SUPPLY
    mid, h, a = (x0 + x1) / 2, z1 - z0, m["alu"]
    out = [geo.box("tray", (x1 - x0, 1.6, h), (mid, face - 0.8, z0), a, 0)]
    for z in (z0, z1 - 1.6):
        out.append(geo.box("tray", (x1 - x0, 26, 1.6), (mid, face - 14, z), a, 0))
    for x in (x0 + 0.8, x1 - 0.8):
        out.append(geo.box("tray", (1.6, 18, h), (x, face - 10, z0), a, 0))
    out.append(geo.box("mount", (132, 1.8, 30), (mid, face - 34, z1 - 22), a, 0))  # slide mount of the two upper screws
    for s in (-1, 1):
        k.at(mid + s * 52, face - 32.8, z1 - 8, 0, 0, -90).screw(4.4, 0, 2.6)
    y = face - 1.6

    def stands(x, z):
        """Kit frame on the tray's floor: x across, y up the tray, z toward the front."""
        return k.at(x, y, z, 0, 0, 90)

    # three filter capacitors with their screw terminals, and the big oval one of the resonant circuit
    for x, z, r, ht, col in (
        (-150, -86, 21, 92, "canblack"),
        (-150, -134, 21, 92, "canblack"),
        (-150, -182, 21, 92, "canblack"),
    ):
        stands(x, z).tube(
            [(r - 1, 0), (r, 1), (r, ht - 2), (r - 1.4, ht), (r - 2.4, ht), (r - 2.6, ht - 1.4, "phenol")], col, "z", 28
        )
        stands(x, z).tube([(r + 1.6, 6), (r + 1.6, 16)], "tin", "z", 28)
        for s in (-1, 1):
            stands(x + s * 7, z).tube([(4.4, ht - 1.4), (4.4, ht + 1), (2.6, ht + 1.1), (2.6, ht + 5)], "tin", "z", 10)
    n = 28
    stands(-146, -240)
    oval = [
        (
            30 * math.cos(2 * math.pi * i / n) + (12 if math.cos(2 * math.pi * i / n) > 0 else -12) * 0.6,
            27 * math.sin(2 * math.pi * i / n),
        )
        for i in range(n)
    ]
    lo, hi = k._add([(p, q, 0) for p, q in oval]), k._add([(p, q, 80) for p, q in oval])
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], "ralu")
    k.poly([hi + i for i in range(n)], "ralu")
    for s in (-1, 1):
        stands(-146 + s * 13, -240).tube([(6, 80), (6, 87), (3, 88), (3, 92)], "nylon", "z", 10)
    # ferroresonant transformer: laminated core lying down, windings above and below it
    stands(-146, -322)
    k.box(86, 74, 1.0, "tin", z=0)
    k.box(84, 44, 62, "lamination", z=8, top="lams")
    k.box(50, 88, 46, "winding", z=16, taper=3, top="wound")
    k.box(44, 92, 30, "varnish", z=24, taper=2)
    for a_, b_ in ((-36, -16), (36, -16), (-36, 16), (36, 16)):
        k.at(-146, y, -322, 0, 0, 90)
        k.m = k.m @ bits.Matrix.Translation((a_, b_, 70))
        k.tube([(4.6, 0), (4.6, 3.4), (2.4, 3.5), (2.4, 7)], "tin", "z", 6)
    for s in (-1, 1):  # terminals of its small capacitor winding
        stands(-146 + s * 12, -366).tube([(5, 0), (5, 9), (2, 9.2), (2, 14)], "nylon", "z", 10)
    # rectifiers on two strips at the upper corner
    for x in (-124, -106):
        stands(x, -68).box(11, 40, 3, "ralu")
        for q in (-10, 10):
            stands(x, -68 + q).tube([(5.4, 3), (5.4, 7), (4, 7.4), (4, 11), (1.4, 11.4), (1.4, 18)], "crystal", "z", 10)
    for z in (-70, -90):
        stands(-188, z).box(20, 10, 9, "capgrey", taper=0.6)
    # harness: tied along the middle, with a tail for the logic board and one for the mains
    trunk = [
        (-115, y - 19, -82),
        (-116, y - 70, -76),
        (-130, y - 98, -78),
        (-164, y - 98, -92),
        (-166, y - 100, -140),
        (-164, y - 100, -196),
        (-176, y - 96, -230),
        (-190, y - 90, -262),
        (-196, y - 82, -290),
    ]
    for i, col in enumerate(("red", "black", "yellowcap", "bluecap", "orangew", "darkgreen", "wwhite")):
        t = 2 * math.pi * i / 7
        cable(
            k.at(0, 0, 0), [(p[0] + 2.4 * math.cos(t), p[1] + 2.4 * math.sin(t), p[2]) for p in trunk], 1.2, col, 5, 4
        )
    for i, (x, z) in enumerate(
        ((-157, -86), (-143, -86), (-157, -134), (-143, -134), (-157, -182), (-143, -182), (-133, -240), (-159, -240))
    ):
        col = ("red", "black", "yellowcap", "black", "bluecap", "black", "orangew", "orangew")[i]
        ht = 98 if i < 6 else 93
        cable(
            k.at(0, 0, 0),
            [(x, y - ht, z), (x, y - ht - 5, z), (x - 6, y - 103, z - 6), (-164, y - 100, z - 12)],
            1.1,
            col,
            5,
            4,
        )
    for z in (-112, -160, -214):
        k.at(-165, y - 99, z).tube([(4.4, 0), (4.4, 2.4)], "tie", "z", 10)
    k.m = bits.Matrix.Translation((mid, face + 0.1, -150)) @ bits.Matrix(
        ((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))
    )
    k.label("caution", 60, 30)
    return [*out, k.make("bits_supply", m["inside"])]


def fan(m, arts):
    """Mains fan 119 mm square on the wall beside the supply, blowing across the heat sinks."""
    k = kit(arts)
    x, y, z = lay.FAN
    out = [geo.prism("fan", geo.rrect(119, 119, 9, 3, y, z), "x", x - 19, x + 19, m["alu"])]
    geo.cut(out[0], [geo.cylinder("s", 55, x - 30, x + 30, "x", None, (y, z), 32)], m["alu"])
    k.at(x, y, z)
    k.tube([(20, -15), (27, -13), (27, 12), (24, 15), (18, 15.4)], "black", "x", 24)
    for i in range(5):  # blades: twisted strips
        t = 2 * math.pi * i / 5
        pts = []
        for r, w, lean in ((26, 0.34, 9), (52, 0.4, 6)):
            for s in (-1, 1):
                pts.append((s * lean, r * math.cos(t + s * w), r * math.sin(t + s * w)))
        n = k._add(pts)
        k.poly([n, n + 1, n + 3, n + 2], "black")
        k.poly([n + 2, n + 3, n + 1, n], "black")
    for a in (45, 165, 285):
        t = math.radians(a)
        k.at(x + 15, y, z).wire(
            [(0, 20 * math.cos(t), 20 * math.sin(t)), (0, 58 * math.cos(t), 58 * math.sin(t))], 2.6, "ralu", 4
        )
    for r in (22, 34, 46, 57):  # finger guard toward the board
        k.at(x + 21, y, z).wire(
            [(0, r * math.cos(math.pi * i / 12), r * math.sin(math.pi * i / 12)) for i in range(25)], 1.1, "tin", 4
        )
    for a in range(4):
        t = math.radians(45 + 90 * a)
        k.at(x + 21, y, z).wire(
            [(0, 22 * math.cos(t), 22 * math.sin(t)), (0, 74 * math.cos(t), 74 * math.sin(t))], 1.1, "tin", 4
        )
        k.at(x + 19, y + 74 * math.cos(t), z + 74 * math.sin(t), 0, 90).screw(4, 0, 3)
    cable(
        k.at(0, 0, 0),
        [(x + 6, y - 44, z - 60), (x + 6, y - 46, z - 74), (x + 2, y - 30, z - 92), (x + 4, y - 26, z - 112)],
        1.8,
        "black",
        6,
        5,
    )
    k.at(x + 4, y - 26, z - 136).box(9, 22, 26, "nylon", taper=0.4)
    k.m = bits.Matrix.Translation((x + 15.6, y, z)) @ bits.Matrix(
        ((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))
    )
    k.label("fanlabel", 32, 32)
    return [*out, k.make("bits_fan", m["inside"])]


def entry(m, arts):
    """Inside of the mains entry beside the left leg: switch, inlet, fuse holder and the line filter on its bracket."""
    k = kit(arts)
    y = 32.2
    out = [geo.box("entry", (2, 62, 84), (-262, y + 31, -330), m["alu"], 0)]
    k.at(-271, y, -288).box(9, 30, 32, "black", y=15, z=-16)
    k.at(-270, y, -342).box(16, 26, 28, "black", y=13, z=-14)
    k.at(-209, y, -349).tube([(9, 0), (9, 3), (7, 3.2), (7, 40), (4, 41)], "black", "y", 16)
    k.at(-236, y + 38, -330).box(44, 42, 56, "crystal", taper=1.0)
    for i, z in enumerate((-318, -290)):
        k.at(-236, y + 60, z).box(6, 8, 2, "tin")
        cable(
            k.at(0, 0, 0),
            [(-236, y + 64, z), (-230, y + 78, z + 4), (-250, y + 70, -270), (-270, y + 34, -284)],
            1.5,
            ("black", "wwhite")[i],
            6,
            5,
        )
    cable(
        k.at(0, 0, 0),
        [(-209, y + 40, -349), (-214, y + 58, -352), (-240, y + 60, -362), (-268, y + 28, -346)],
        1.5,
        "black",
        6,
        5,
    )
    cable(
        k.at(0, 0, 0),
        [(-262, y + 26, -340), (-240, y + 46, -368), (-200, y + 40, -378), (-150, y + 20, -379)],
        1.5,
        "darkgreen",
        6,
        5,
    )
    k.at(-168, y + 30, -382).box(26, 14, 12, "nylon", taper=0.4)
    return [*out, k.make("bits_entry", m["inside"])]


__all__ = ["entry", "fan", "supply"]
