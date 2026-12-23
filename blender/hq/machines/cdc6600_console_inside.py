"""Electronics in the housing of the display console, after Figures 6-2 to 6-5 of its manual (dd60A) and Figure 7-2 of the sister model's.
Frame of the console: y = 0 at the front tips of the desk, toward the back, z from the floor. The operator's right is +x."""

import math
import random

import bits
import inside
from machines import cdc6600_console_art as ca
from machines.cdc6600_inside import slab

FLOOR = 778.0  # floor of the housing
HV_Y, HV_Z = (640.0, 1050.0), (780.0, 992.0)  # divider's box
LV_Y, LV_Z = (640.0, 1120.0), (784.0, 959.0)  # plate of the 2000 V supply
SHIELD_R = 150.0


def across(k, x, y, z, prof, col, n=12):
    """Turned part along x at (y, z); prof = (radius, distance)."""
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((x, y, z))
    k.tube(prof, col, "x", n)
    k.m = keep


def rod(k, a, b, r, col, n=10):
    """Straight round part between two points."""
    a, b = bits.Vector(a), bits.Vector(b)
    keep = k.m
    k.m = keep @ bits.Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    k.tube([(r, 0), (r, (b - a).length)], col, "z", n)
    k.m = keep


def divider(k):
    """High-voltage divider 1A3: an open box with an insulating board, two large capacitors and a terminal strip on top."""
    (y0, y1), (z0, z1) = HV_Y, HV_Z
    x0, x1, t = 384.0, 500.0, 13.0
    for y in ((y0, y0 + 3), (y1 - 3, y1)):
        slab(k, (x0, x1), y, (z0, z1), "alu")
    for z in ((z0, z0 + 3), (z1 - 3, z1)):
        slab(k, (x0, x1), (y0 + 3, y1 - 3), z, "alu")
    for y in ((y0, y0 + t), (y1 - t, y1)):  # flange that carried the side cover
        slab(k, (x1 - 1, x1 + 1), y, (z0, z1), "frame")
    for z in ((z0, z0 + t), (z1 - t, z1)):
        slab(k, (x1 - 1, x1 + 1), (y0 + t, y1 - t), z, "frame")
    for y in (y0 + 6, y1 - 6):
        for z in (z0 + 10, z1 - 10):
            across(k, x1 + 1, y, z, [(3.4, 0), (2.4, 1.8)], "tin", 8)
    bx, a, b, c, d = 456.0, y0 + 15, y0 + 15 + ca.BOARD[0], z0 + 14, z0 + 14 + ca.BOARD[1]
    slab(k, (bx - 4, bx), (a, b), (c, d), "olive")
    k.quad([(bx + 0.2, a, c), (bx + 0.2, b, c), (bx + 0.2, b, d), (bx + 0.2, a, d)], "board")
    Y = lambda u: a + u * (b - a)  # noqa: E731
    Z = lambda v: d - v * (d - c)  # noqa: E731

    def block(u0, u1, v0, v1, deep, col):
        slab(k, (bx, bx + deep), (Y(u0), Y(u1)), (Z(v1), Z(v0)), col)

    # the wound resistor at the front leans; the rest stands square
    rod(k, (bx + 20, Y(0.06), Z(0.94)), (bx + 20, Y(0.115), Z(0.42)), 13, "phenolic", 14)
    rod(k, (bx + 20, Y(0.066), Z(0.88)), (bx + 20, Y(0.108), Z(0.49)), 14.2, "iron", 14)
    block(0.21, 0.31, 0.25, 0.66, 26, "iron")
    block(0.37, 0.58, 0.02, 0.18, 26, "iron")
    for u, v0, v1 in ((0.39, 0.36, 0.82), (0.485, 0.38, 0.92)):
        rod(k, (bx + 12, Y(u), Z(v1)), (bx + 12, Y(u), Z(v0)), 4.2, "phenolic", 8)
        for v in (v0, v1):
            across(k, bx, Y(u), Z(v), [(3, 0), (3, 16)], "tin", 8)
    block(0.68, 0.95, 0.36, 0.60, 34, "iron")
    block(0.70, 0.94, 0.60, 0.97, 14, "ribdark")
    rod(k, (bx + 24, Y(0.735), Z(0.70)), (bx + 24, Y(0.875), Z(0.70)), 9, "white", 12)
    for u, v in (
        (0.72, 0.9),
        (0.80, 0.9),
        (0.9, 0.9),
        (0.9, 0.74),
        (0.6, 0.5),
        (0.61, 0.62),
        (0.6, 0.88),
        (0.64, 0.88),
    ):
        across(k, bx, Y(u), Z(v), [(5, 0), (5, 15 if u < 0.7 else 18), (3, 18 if u < 0.7 else 21)], "white", 10)
    for i in range(12):  # a row of small resistors along the foot
        block(0.17 + 0.016 * i, 0.18 + 0.016 * i, 0.93, 0.965, 7, ("rbody", "rbrown", "diode")[i % 3])
    for q, col in (
        ([(0.0, 0.22), (0.08, 0.30), (0.24, 0.23), (0.36, 0.30), (0.39, 0.36)], "hose"), ([(0.6, 0.5), (0.62, 0.7), (0.68, 0.8), (0.72, 0.9)], "hose"),
        ([(0.6, 0.62), (0.6, 0.8), (0.6, 0.88)], "hose"), ([(0.64, 0.1), (0.7, 0.14), (0.8, 0.1), (0.96, 0.16), (0.97, 0.5)], "hose"), ([(0.52, 0.8), (0.55, 0.86), (0.56, 0.97)], "hose"),
        ([(0.24, 0.8), (0.3, 0.84), (0.36, 0.83)], "hose"), ([(0.6, 0.12), (0.61, 0.3), (0.6, 0.5)], "wred"),
    ):  # fmt: skip
        inside.cable(k, [(bx + 14, Y(u), Z(v)) for u, v in q], 1.8, col, 6, 5)
    for i in range(3):  # laced loom along the bottom edge
        inside.cable(
            k,
            [(bx + 18 + 3 * i, Y(u), Z(0.995) + 2 * i) for u in (0.02, 0.35, 0.7, 0.98)],
            1.6,
            ("lead", "hose", "wyellow")[i],
            5,
            3,
        )
    # capacitors on top, strip between them
    for y in (658.0, 924.0):
        slab(k, (390, 492), (y, y + 116), (z1, 1096), "paper")
        for e in (y - 1.6, y + 113.6):
            slab(k, (388, 494), (e, e + 4), (z1, 1098), "alu")
        slab(k, (440, 470), (y + 58 - 74, y + 58 + 74), (z1, z1 + 2), "alu")
        k.quad([(492.3, y + 38, 1032), (492.3, y + 78, 1032), (492.3, y + 78, 1050), (492.3, y + 38, 1050)], "cap")
    slab(k, (474, 494), (792, 906), (z1, z1 + 14), "block")
    for i in range(9):
        across(k, 494, 800 + 12.3 * i, z1 + 8, [(3.6, 0), (3, 2)], "tin", 8)
        k.wire(
            [(484, 800 + 12.3 * i, z1 + 14), (480, 801 + 12.3 * i, z1 + 26), (474, 803 + 12.3 * i, z1 + 5)],
            1.0,
            ("wred", "lead", "hose")[i % 3],
            4,
        )


def focus(k):
    """Focus and astigmatism amplifier 1A4 under its perforated cover, between the capacitors."""
    a, b, z0, z1 = 793.0, 903.0, HV_Z[1] + 2, 1094.0
    x0, x1 = 392.0, 470.0
    slab(k, (x0, x1), (a, b), (z0, z1), "alu")
    k.quad([(x1 + 0.4, a, z0), (x1 + 0.4, b, z0), (x1 + 0.4, b, z1), (x1 + 0.4, a, z1)], "holes")
    k.quad([(x0, a, z1 + 0.4), (x1, a, z1 + 0.4), (x1, b, z1 + 0.4), (x0, b, z1 + 0.4)], "holes")


def supply22(k):
    """22 kV supply PS1: a black box with its label and the white high-voltage lead."""
    slab(k, (346, 514), (1078, 1262), (FLOOR + 2, 964), "iron")
    slab(k, (342, 518), (1074, 1266), (960, 966), "iron")
    k.quad([(514.3, 1110, 862), (514.3, 1176, 862), (514.3, 1176, 902), (514.3, 1110, 902)], "ps1")
    for y in (1090, 1250):
        for z in (792, 946):
            across(k, 514, y, z, [(4, 0), (3, 2.4)], "tin", 8)
    for q in range(3):
        inside.cable(
            k,
            [
                (440 + 14 * q, 1092, 964),
                (446 + 12 * q, 1084, 1000),
                (440 + 8 * q, 1104 + 8 * q, 1034),
                (424, 1140 + 6 * q, 1026),
                (410, 1152 + 6 * q, 966),
            ],
            4.2,
            "white",
            8,
            6,
        )


def supply2(k):
    """2000 V supply 1A1: a bright upright plate with its wiring toward the operator's left and its heavy parts behind."""
    (y0, y1), (z0, z1) = LV_Y, LV_Z
    x = -500.0
    slab(k, (x, x + 3), (y0, y1), (z0, z1), "alu")
    k.quad([(x - 0.3, y1, z0), (x - 0.3, y0, z0), (x - 0.3, y0, z1), (x - 0.3, y1, z1)], "plate2")
    slab(k, (x - 14, x), (y0 - 10, y0 + 2), (z0, z1), "frame")
    slab(k, (x, x + 18), (y0 + 2, y1), (z1 - 2, z1), "alu")
    Y = lambda u: y1 - u * (y1 - y0)  # noqa: E731
    Z = lambda v: z1 - v * (z1 - z0)  # noqa: E731

    def out(u, v, r, deep, col, n=12, tip=None):
        across(k, x, Y(u), Z(v), [(r, -deep), (r, 0)], col, n)
        if tip:
            across(k, x - deep, Y(u), Z(v), [(tip[0], -tip[1]), (tip[0], 0)], tip[2], n)

    def block(u0, u1, v0, v1, deep, col):
        slab(k, (x - deep, x), (Y(u1), Y(u0)), (Z(v1), Z(v0)), col)

    for i in range(4):  # terminals of four oil capacitors, bridged by the bleeder resistors
        u = 0.06 + 0.07 * i
        for v in (0.42, 0.76):
            out(u, v, 9, 8, "phenolic", 14, (5, 6, "tin"))
    for u in (0.07, 0.245):
        rod(k, (x - 16, Y(u - 0.035), Z(0.59)), (x - 16, Y(u + 0.06), Z(0.59)), 6, "rbody", 10)
    for u0, u1, v0, v1, nu, nv in (
        (0.375, 0.465, 0.38, 0.86, 3, 4),
        (0.525, 0.61, 0.36, 0.54, 3, 2),
        (0.525, 0.61, 0.68, 0.86, 3, 2),
    ):
        block(u0, u1, v0, v1, 5, "block")
        for i in range(nu):
            for j in range(nv):
                out(u0 + (u1 - u0) * (i + 0.5) / nu, v0 + (v1 - v0) * (j + 0.5) / nv, 2.8, 9, "tin", 6)
    block(0.655, 0.80, 0.40, 0.92, 6, "iron")
    for v in (0.5, 0.62, 0.74):
        out(0.78, v, 4.4, 13, "white", 10)
        out(0.675, v, 3.2, 10, "tin", 8)
    block(0.868, 0.918, 0.12, 0.88, 12, "block")
    for i in range(10):
        for u in (0.88, 0.906):
            out(u, 0.17 + 0.073 * i, 2.8, 14, "tin", 6)
    for u in (0.355, 0.465):
        out(u, 0.13, 13, 4, "phenolic", 16)
    for u in (0.70, 0.745):
        out(u, 0.13, 5, 6, "block", 10)
    for u in (0.03, 0.34, 0.64, 0.97):
        for v in (0.05, 0.95):
            out(u, v, 3.2, 2, "tin", 8)
    # looms: laced along the top, down to the blocks and to the terminal strip
    rnd = random.Random(5)
    top = [(0.02, 0.22), (0.2, 0.2), (0.45, 0.27), (0.62, 0.27), (0.8, 0.27), (0.845, 0.36)]
    for i in range(6):
        inside.cable(
            k,
            [(x - 9 - rnd.uniform(0, 6), Y(u), Z(v + 0.012 * (i - 3))) for u, v in top],
            1.3,
            ("lead", "wred", "hose", "wyellow", "lead", "lead")[i],
            5,
            4,
        )
    for i in range(10):
        v = 0.17 + 0.073 * i
        inside.cable(
            k,
            [(x - 14, Y(0.873), Z(v)), (x - 18, Y(0.85), Z(v + 0.01)), (x - 12, Y(0.84), Z(max(0.3, v - 0.12)))],
            1.1,
            ("lead", "wred", "hose")[i % 3],
            5,
            4,
        )
    for u0, v0, u1, v1 in (
        (0.10, 0.4, 0.4, 0.44),
        (0.27, 0.76, 0.42, 0.8),
        (0.455, 0.7, 0.54, 0.74),
        (0.455, 0.45, 0.54, 0.41),
        (0.6, 0.45, 0.675, 0.5),
        (0.6, 0.8, 0.675, 0.74),
        (0.06, 0.76, 0.03, 0.4),
    ):
        inside.cable(
            k,
            [(x - 12, Y(u0), Z(v0)), (x - 20, Y((u0 + u1) / 2), Z((v0 + v1) / 2 + 0.05)), (x - 12, Y(u1), Z(v1))],
            1.4,
            "lead",
            5,
            5,
        )
    # behind: capacitors, transformers and chokes
    for i in range(4):
        slab(k, (x + 3, x + 88), (Y(0.09 + 0.07 * i), Y(0.03 + 0.07 * i)), (Z(0.9), Z(0.3)), "grey")
    for u0, u1, v0, v1, deep in (
        (0.37, 0.475, 0.3, 0.92, 92),
        (0.52, 0.615, 0.3, 0.6, 70),
        (0.52, 0.615, 0.64, 0.92, 70),
        (0.65, 0.81, 0.3, 0.94, 96),
    ):
        slab(k, (x + 3, x + deep), (Y(u1), Y(u0)), (Z(v1), Z(v0)), "iron")


def cards_box(k):
    """Rails of the analog preamplifier 1A7, open to the operator's left."""
    for z in ((FLOOR + 4, FLOOR + 12), (870, 878)):
        for x in ((-506, -498), (-408, -400)):
            slab(k, x, (508, 624), z, "frame")
        for y in ((508, 511), (621, 624)):
            slab(k, (-498, -408), y, z, "frame")
    for y in ((508, 511), (621, 624)):
        slab(k, (-408, -400), y, (FLOOR + 12, 870), "frame")
    slab(k, (-404, -400), (511, 621), (FLOOR + 12, 870), "phenolic")
    for y in (545, 590):  # two cans on top
        slab(k, (-470, -440), (y - 12, y + 12), (878, 892), "white")


def card(k, i):
    y = 517.5 + 9.9 * i
    a, b, c, d = -502.0, -404.6, 791.0, 869.0
    slab(k, (a, b), (y - 0.8, y + 0.8), (c, d), "olivecut")
    k.quad([(b, y + 1.0, c), (a, y + 1.0, c), (a, y + 1.0, d), (b, y + 1.0, d)], "card")
    k.quad([(a, y - 1.0, c), (b, y - 1.0, c), (b, y - 1.0, d), (a, y - 1.0, d)], "card")
    slab(k, (a - 1, a + 5), (y - 2.4, y + 2.4), (d - 14, d - 4), "white" if i % 3 == 0 else "frame")
    slab(k, (a + 8, a + 30), (y - 3.6, y - 1), (812, 820), "rbody")
    slab(k, (a + 8, a + 20), (y - 3.6, y - 1), (838, 846), "can")


def deflection(k):
    """Deflection amplifier 1A2: an upright box between the necks, wiring boards on standoffs toward both ends."""
    x, y0, y1, z0, z1 = 46.0, 966.0, 1068.0, FLOOR + 4, 1022.0
    slab(k, (-x, x), (y0, y1), (z0, z1), "alu")
    for s in (-1, 1):
        for a, b in ((z0 + 14, z0 + 74), (z1 - 70, z1 - 8)):
            slab(k, tuple(sorted((s * x, s * (x + 1.6)))), (y0 + 6, y1 - 6), (a, b), "frame")
            for y in (y0 + 13, y1 - 13):
                for z in (a + 7, b - 7):
                    across(k, s * (x + 1.6), y, z, [(3, 0), (2.2, 1.6)] if s > 0 else [(2.2, -1.6), (3, 0)], "tin", 8)
    # front end: two boards with tall resistors on standoffs, a covered terminal strip between them
    for a in (z0 + 8, z1 - 96):
        slab(k, (-38, 38), (y0 - 16, y0 - 14), (a, a + 88), "phenolic")
        for u in (-30, 30):
            for v in (8, 80):
                slab(k, (u - 2.5, u + 2.5), (y0 - 19, y0), (a + v - 2.5, a + v + 2.5), "tin")
        for i, v in enumerate((20, 32, 44, 56)):
            rod(k, (-24, y0 - 23, a + v), (24, y0 - 23, a + v), 4.4, "white" if i % 2 else "rbody", 10)
        inside.cable(
            k,
            [(-28, y0 - 20, a + 70), (-6, y0 - 30, a + 76), (18, y0 - 26, a + 66), (28, y0 - 20, a + 30)],
            1.5,
            "wred",
            5,
            5,
        )
    mid = (z0 + z1) / 2
    slab(k, (-34, 34), (y0 - 12, y0), (mid - 16, mid + 16), "block")
    slab(k, (-26, 26), (y0 - 14, y0 - 12), (mid - 12, mid + 12), "white")
    # rear end: four ceramic power tubes with square radiators at the outer ends, a block of capacitors in the middle
    for u in (-22, 22):
        for end, s in ((z0 + 6, 1), (z1 - 6, -1)):
            y = y1 + 22
            slab(k, (u - 17, u + 17), (y1 + 4, y1 + 40), tuple(sorted((end, end + s * 32))), "alu")
            slab(k, (u - 13, u + 13), (y1 + 39.9, y1 + 40.2), tuple(sorted((end + s * 4, end + s * 28))), "iron")
            for r, p, q, col in ((11, 32, 46, "white"), (13, 46, 50, "tin"), (9, 50, 64, "white"), (6, 64, 76, "tin")):
                rod(k, (u, y, end + s * p), (u, y, end + s * q), r, col, 14)
            inside.cable(
                k,
                [(u, y, end + s * 76), (u * 0.8, y + 4, end + s * 88), (u * 0.5, y1 + 1, end + s * 92)],
                1.4,
                "wred",
                5,
                5,
            )
    slab(k, (-30, 30), (y1, y1 + 24), (mid - 13, mid + 13), "grey")
    for u in (-15, 15):
        rod(k, (u, y1 + 24, mid), (u, y1 + 29, mid), 7, "tin", 6)


def ring(k, x, z, rows, n=40):
    """Turned shell along the depth of the panel's frame at (x, z): rows of (radius, depth, colour of the band after it)."""
    rings = [
        k._add([(x + r * math.cos(2 * math.pi * i / n), d, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
        for r, d, _ in rows
    ]
    for a, b, q in zip(rings, rings[1:], rows, strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + j, a + i, b + i, b + j], q[2])


def shield(k, x, z):
    """Magnetic shield of a tube with the bright strap at its mouth and the clamp on its neck."""
    r, s = SHIELD_R, "shield"
    out = [
        (r, 68.0),
        (r, 92.0),
        (r + 1.4, 92.1),
        (r + 1.4, 112.0),
        (r, 112.1),
        (r, 215.0),
        (r - 4, 226.0),
        (52.0, 428.0),
        (46.0, 436.0),
        (46.0, 470.0),
        (50.0, 470.1),
        (50.0, 488.0),
        (46.0, 488.1),
        (46.0, 560.0),
    ]
    wall = [(44.4, 560.0), (44.4, 436.0), (r - 5.6, 226.0), (r - 1.6, 214.0), (r - 1.6, 68.0), (r, 68.0)]
    ring(k, x, z, [(*p, "alu" if i in (2, 10) else s) for i, p in enumerate(out)] + [(*p, s) for p in wall])
    slab(k, (x - 5, x + 5), (474, 484), (z + 49, z + 62), "tin")


def tube(k, x, z):
    """Picture tube behind its face: 12 inches across, black coat inside the cone, slim neck, base with its socket and leads."""
    ring(
        k,
        x,
        z,
        [
            (131, 63.6, "glass"),
            (136.5, 72, "glass"),
            (137, 84, "glass"),
            (137, 128, "dag"),
            (128, 182, "dag"),
            (40, 392, "dag"),
            (22, 418, "glass"),
            (19, 432, "glass"),
            (19, 596, "glass"),
            (19.2, 597, "phenolic"),
            (25, 597.1, "phenolic"),
            (25, 634, "phenolic"),
            (0.5, 634.1, "phenolic"),
        ],
    )
    for i in range(4):  # contacts of the deflection plates
        a = math.pi / 4 + i * math.pi / 2
        rod(
            k,
            (x + 18 * math.cos(a), 570, z + 18 * math.sin(a)),
            (x + 27 * math.cos(a), 570, z + 27 * math.sin(a)),
            2,
            "tin",
            8,
        )
    for i in range(6):
        a = i * math.pi / 3
        p = (x + 12 * math.cos(a), z + 12 * math.sin(a))
        inside.cable(
            k,
            [
                (p[0], 630, p[1]),
                (p[0], 650, p[1]),
                (x + 9 * math.cos(a), 672, z - 9 + 5 * math.sin(a)),
                (x + 7 * math.cos(a), 688, z - 30 + 4 * math.sin(a)),
            ],
            1.6,
            ("wred", "lead", "hose", "wyellow", "copper", "white")[i],
            5,
            5,
        )
