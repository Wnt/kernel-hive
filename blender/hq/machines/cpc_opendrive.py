"""The 3-inch drive EME-155 of the CPC 6128 as parts, for cpc_open.py. Local frame of cpc_case.drive: x = 0 the middle, y = 0 the
face, z = 0 the lower edge.

SCALED     from above: video stills sisus-* and drives/3-tuuman-asema-irti-*, tied to the 97.6 mm face. From below: photo of the control board
           PT NO 30001 (dataserve-retro.co.uk, "Servicing the Amstrad CPC6128 Disk Drive") and Fig. 6 on p. 37 of the service manual.
ESTIMATED  heights, wall thickness, the shape of the cast base under the loading plate, components on the hidden side of the board.
A 230 mm belt (its length by the seller of spares) round these two pulleys is stretched by 4 per cent, which ties the places together.
"""

import math

import bits
import geo
from machines import cpc_inart as inart
from machines import cpc_ports

HUB, SHAFT = (0.0, 58.0), (-31.0, 132.0)  # axes of flywheel and motor
R_FLY, R_PULLEY = 21.0, 3.2
PCB = (10.0, 150.0)


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)


def smooth(k, pts, r, col, n=6):
    k.wire(cpc_ports.bend(pts, None, None, 9.0), r, col, n)


def ring(cx, cy, r, a0, a1, n):
    return [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


def chassis(m):
    """Cast walls and base, the sheet over the disc."""
    a = m["alu"]
    left = [
        (10, 3),
        (150, 3),
        (150, 30),
        (139, 30),
        (133, 19),
        (101, 17),
        (99, 29),
        (88, 29),
        (86, 15),
        (37, 13),
        (33, 29),
        (14, 29),
        (10, 13),
    ]
    right = [(10, 3), (152, 3), (152, 31), (112, 31), (108, 24), (102, 14), (37, 13), (33, 29), (14, 29), (10, 13)]
    out = [geo.prism("wall", left, "x", -48.2, -46.6, a, 0.3, 1), geo.prism("wall", right, "x", 46.6, 48.2, a, 0.3, 1)]
    plan = [*ring(*HUB, 27, 180, 360, 14), (30, 70), (46.8, 76), (46.8, 150), (-46.8, 150), (-46.8, 76), (-30, 70)]
    base = geo.prism("castbase", plan, "z", 9.8, 12.2, a, 0.3, 1)
    geo.cut(base, [geo.prism("t", [(-14, 74), (14, 74), (14, 106), (-14, 106)], "z", 5, 20, None)])
    out.append(base)
    inner = [*ring(*HUB, 25.2, 180, 360, 14), (28.2, 71), (28.2, 73), (-28.2, 73), (-28.2, 71)]
    edge = [*ring(*HUB, 27, 180, 360, 14), (30, 70), (30, 73), (-30, 73), (-30, 70)]
    out.append(
        geo.loft(
            "castrim",
            [geo.xy(p, z) for p, z in ((edge, 9.9), (edge, 4.4), (inner, 4.4), (inner, 9.9))],
            a,
            False,
            False,
        )
    )
    # ribs that carry the board
    out += [slab("castrib", x - 0.8, x + 0.8, 76, 148, 4.4, 9.9, a) for x in (-12, 33)]
    out += [
        slab("castrib", -46.6, 46.6, 148.4, 150, 3.4, 9.9, a),
        slab("castfoot", -46.6, -30, 11, 30, 9.8, 12.2, a),
        slab("castfoot", 30, 46.6, 11, 30, 9.8, 12.2, a),
    ]
    s = m["sheet"]
    top = [
        (-42, 18),
        (42, 18),
        (42, 105),
        (10.5, 105),
        (10.5, 92),
        (17, 72),
        (17, 64.5),
        (-19, 64.5),
        (-19, 77),
        (-11, 94),
        (-11, 105),
        (-42, 105),
    ]
    plate = geo.prism("loadplate", top, "z", 28, 29, s, 0.2, 1)
    holes = [geo.prism("t", geo.rrect(36, 17, 2.5, 2, -0.5, 42.5), "z", 25, 32, None), geo.cylinder("t", 2.6, 25, 32, "z", None, (-28, 84), 16),
             geo.cylinder("t", 2.6, 25, 32, "z", None, (28, 36), 16), geo.box("t", (5, 13, 8), (-32, 41, 25), None, 0), geo.box("t", (8, 8, 8), (23, 96, 25), None, 0),
             geo.prism("t", geo.rrect(6, 3, 0.5, 1, 27, 70), "z", 25, 32, None)]  # fmt: skip
    geo.cut(plate, holes)
    out += [plate, slab("loadside", -42, -41, 19, 105, 14, 28.4, s), slab("loadside", 41, 42, 19, 105, 14, 28.4, s)]
    out.append(geo.prism("loadlip", [(18.2, 28.9), (18.2, 27.9), (11.4, 22.4), (10.8, 23.2)], "x", -40, 40, s))
    # strap over the hub, spring strap that carries the index sensor
    bow = [
        (-21, 28.8),
        (-18, 28.8),
        (-15, 31.2),
        (15, 31.2),
        (18, 28.8),
        (21, 28.8),
        (21, 29.5),
        (18.3, 29.5),
        (15.3, 32),
        (-15.3, 32),
        (-18.3, 29.5),
        (-21, 29.5),
    ]
    out.append(geo.prism("strap", bow, "y", 52.6, 63.4, s, 0.15, 1))
    low = [(-18.6, 28.8), (-11, 27.2), (-11, 26.4), (-18.6, 28)]
    out.append(geo.prism("strap", low, "y", 38, 48, s))
    out += [slab("strap", -11.2, 14, 38, 48, 26.4, 27.2, s), slab("strap", 14, 18, 40, 46, 26.4, 28.6, s)]
    out.append(
        geo.prism(
            "spring",
            [(72, 29.2), (94, 29.2), (98, 27.6), (98, 28.2), (94.4, 29.9), (83, 31.4), (72, 29.8)],
            "x",
            19.5,
            26.5,
            m["tin"],
        )
    )
    return out


def works(m, uv, rects):
    """Head, lever, stepper motor with its lead screw, sensors, wires."""
    k = bits.Kit(uv, rects)
    k.at(0, 0).box(22, 34, 5, "black", x=0, y=89, z=13, floor=True, taper=0.3)  # carriage
    k.box(12, 13, 2, "steelgrey", x=-2, y=94, z=18, taper=0.4)
    k.box(7.5, 8.5, 6.6, "cream", x=-2, y=94, z=20, taper=0.3)
    k.box(7.6, 0.9, 0.05, "black", x=-2, y=94, z=26.6)
    for x in (-9.5, 9.5):
        k.at(x, 90, 14.5).tube([(1.4, -17), (1.4, 17)], "silver", "y", 8)
    k.at(6, 78, 18).screw(2.2, 0, 1.4)
    k.at(*HUB, 15).tube([(12.5, 0), (12.5, 9), (11.6, 10), (6, 10), (6, 8.8), (2.2, 8.8), (2.2, 11)], "black", "z", 24)
    k.at(*HUB, 26).tube([(1.1, 0), (1.1, 6)], "black", "z", 8)
    k.at(*HUB, 32).tube([(2.4, 0), (2.4, 0.7), (1.1, 0.9)], "brass", "z", 14)
    # lever that presses the head pad: hinged at the rear, a cross bar, a tapering tongue
    k.at()
    n = k._add(
        [
            (x, y, z)
            for z in (31.2, 34.0)
            for x, y in (
                (-7, 121),
                (-7, 106),
                (-17, 104),
                (-17, 100),
                (-6, 101),
                (-4.4, 88),
                (-2.4, 85.4),
                (2.4, 85.4),
                (4.4, 88),
                (6, 101),
                (17, 100),
                (17, 104),
                (7, 106),
                (7, 121),
            )
        ]
    )
    k.poly([n + 14 + i for i in range(14)], "chip")
    k.poly([n + i for i in reversed(range(14))], "chip")
    for i in range(14):
        k.poly([n + i, n + (i + 1) % 14, n + 14 + (i + 1) % 14, n + 14 + i], "black")
    k.at(0, 89, 34).tube([(1.8, 0.02), (1.8, 0.06)], "pin", "z", 12)
    k.at(0, 108, 34).box(8.5, 4, 0.05, "black")
    for s in (-1, 1):
        k.at(s * 9.5, 116, 12).box(3.4, 14, 20, "black", taper=0.3)
    k.at(0, 115, 32.6).tube([(1.2, -12.5), (1.2, 12.5)], "silver", "x", 8)
    for i in range(6):
        k.at(-4 + i * 1.1, 115, 32.6).tube([(2.0, 0), (2.1, 0.4), (2.0, 0.8)], "steelgrey", "x", 8)
    # stepper motor on its bracket
    x, z = 13.0, 18.0
    k.at(x + 1, 135, 4.6).box(38, 1.6, 26, "steelgrey", floor=True)
    k.at(x + 1, 129, 4.6).box(38, 12, 1.4, "steelgrey")
    can = bits.Kit(uv, rects)
    can.at(x, 0, z).tube(
        [(12.6, 135.8), (12.6, 139.0), (12.1, 139.4), (12.1, 140), (12.6, 140.4), (12.6, 149.4), (12, 150)],
        "can",
        "y",
        28,
        "mottle",
    )
    k.at(x, 0, z).tube([(4, 150), (4, 150.7), (2, 150.8, "brass"), (2, 151.2, "brass")], "steelgrey", "y", 16)
    k.tube([(1.9, 104), (1.9, 135)], "steelgrey", "y", 10)
    for i in range(9):
        k.tube(
            [(1.9, 113 + i * 2.2), (2.7, 113.5 + i * 2.2), (2.7, 114.1 + i * 2.2), (1.9, 114.6 + i * 2.2)],
            "brass" if i % 3 == 0 else "silver",
            "y",
            10,
        )
    k.tube([(5.4, 106.5), (5.4, 111), (4.6, 111.8)], "can", "y", 16)
    for s in (-1, 1):
        k.at(x + s * 15.5, 134.2, z - 9, 0, 0, 90).screw(2.0, 0, 1.3)
    k.at(35, 118, 13.5).box(19, 17, 1.4, "amber", floor=True)  # track 00 sensor
    k.at(32, 121, 14.9).box(8, 6, 6, "black", taper=0.3)
    k.at(40, 113, 14.9).screw(2.2, 0, 1.6)
    # index sensor on its strap
    k.at(3, 43.4, 27.2).box(22, 8.6, 1.2, "green", floor=True)
    k.at(9, 43.6, 28.4).tube([(3.6, 0), (3.6, 0.5)], "brass", "z", 18)
    k.at(9, 43.6, 28.9).screw(2.0, 0, 1.4)
    k.at(-2, 43.4, 28.4).box(3, 3.6, 0.1, "cream")
    for q in ((-6, 45.4), (-6, 41.6), (5, 39.6), (8.6, 39.6)):
        k.at(*q, 28.4).tube([(1.3, 0), (0.8, 0.9)], "solder", "z", 8)
    k.at(-32, 46, 28.6).box(3, 11, 0.9, "silver", y=-1)
    for i, c in enumerate(("red", "brown")):
        smooth(
            k.at(),
            [
                (5 + i * 3.6, 39.4, 29),
                (3 + i, 36, 30.4),
                (-10, 33 - i * 1.6, 30.4),
                (-22, 37 - i * 1.6, 30.4),
                (-32, 40 - i * 1.6, 28.2),
                (-40, 34 - i, 29.8),
                (-44, 27 - i, 27),
                (-44.6, 22 - i, 14),
            ],
            0.62,
            c,
        )
    cols = ("orange", "yellow", "red", "white")
    for i, c in enumerate(cols):
        smooth(
            k,
            [
                (24, 143 + i, 24),
                (32 + i * 0.6, 142 + i, 26),
                (41 + i * 0.7, 136, 27),
                (43.4 - i, 126, 27),
                (40 - i, 121 + i * 0.6, 22),
                (34 - i, 119, 20),
            ],
            0.6,
            c,
            5,
        )
        smooth(
            k,
            [
                (33 - i, 123 + i * 0.5, 21),
                (24, 125 + (-1) ** i, 27 + (i % 2)),
                (15, 127 - (-1) ** i, 29),
                (5, 126 + (-1) ** i, 30),
                (-8, 124, 28),
                (-10, 120, 20),
            ],
            0.5,
            c,
            5,
        )
    # return spring at the left side, bracket screws
    for i in range(16):
        k.at(-44.2, 62 + i * 1.5, 10.5).tube([(1.8, 0), (2.2, 0.4), (1.8, 0.8)], "steelgrey", "y", 8)
    return [k.make("bits_drive", m["bits"]), can.make("bits_stepper", m["metal"])]


def motor(m, uv, rects):
    k = bits.Kit(uv, rects)
    can = bits.Kit(uv, rects)
    can.at(*SHAFT, 0).tube(
        [(14.4, 12.3), (15.4, 13), (15.4, 29.6), (14.8, 30.8), (13.6, 31.4)], "can", "z", 32, "mottle"
    )
    u0, v0, u1, v1 = rects["motor"][0]
    rim = [(math.cos(math.tau * i / 32), math.sin(math.tau * i / 32)) for i in range(32)]
    n = can._add([(13.5 * c, 13.5 * s, 31.43) for c, s in rim])
    can.poly(
        [n + i for i in range(32)], [(u0 + (u1 - u0) * (0.5 + c / 2), v0 + (v1 - v0) * (0.5 + s / 2)) for c, s in rim]
    )
    k.at(*SHAFT, 0).tube([(1.0, 3.6), (1.0, 12.3)], "silver", "z", 8)
    k.tube(
        [(2.4, 4.0), (3.9, 4.2), (3.9, 4.9), (R_PULLEY, 5.2), (R_PULLEY, 8.4), (3.9, 8.7), (3.9, 9.3), (2.4, 9.5)],
        "brass",
        "z",
        16,
    )
    k.at(SHAFT[0] + 11, SHAFT[1] - 14.6, 29.5, -35).box(9, 6.5, 1.3, "green", floor=True)
    for s in (-1, 1):
        k.at(SHAFT[0] + 11 + s * 2.2, SHAFT[1] - 14.6 - s * 1.5, 30.8).tube([(1.9, 0), (1.2, 1.1)], "solder", "z", 8)
    for i, c in enumerate(("red", "brown")):
        smooth(
            k.at(),
            [
                (-20 + i * 3, 117, 31),
                (-27 + i, 113 - i, 30),
                (-36, 113 - i * 1.5, 26),
                (-41, 111 - i * 1.5, 18),
                (-42, 110 - i, 13),
            ],
            0.6,
            c,
        )
    return [k.make("bits_motor", m["bits"]), can.make("bits_motorcan", m["metal"])]


def flywheel(m, uv):
    k = bits.Kit(uv)
    k.at(*HUB, 0).tube(
        [
            (3, 0.4),
            (3, 0.0),
            (9, 0.2),
            (10, 1.2),
            (10.2, 3.4),
            (13, 4.0),
            (22, 4.0),
            (22, 4.9),
            (R_FLY, 5.2),
            (R_FLY, 8.4),
            (22, 8.7),
            (22, 9.3),
            (20, 9.5),
        ],
        "phenolic",
        "z",
        40,
    )
    k.tube([(2.2, -0.3), (2.2, 0.2)], "brass", "z", 14)
    k.tube([(1.6, 9.5), (1.6, 14)], "silver", "z", 10)
    k.at(HUB[0] + 14, HUB[1] - 7, 3.95).tube([(1.5, 0), (1.5, 0.04)], "black", "z", 10)
    return [k.make("bits_flywheel", m["bits"])]


def belt(m, uv):
    """Flat belt 3 x 0.6 mm round both pulleys, on their outer tangents."""
    dx, dy = SHAFT[0] - HUB[0], SHAFT[1] - HUB[1]
    way, d = math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)
    lean = math.degrees(math.acos((R_FLY - R_PULLEY) / d))

    def loop(g):
        return ring(*SHAFT, R_PULLEY + g, way - lean, way + lean, 10) + ring(
            *HUB, R_FLY + g, way + lean, way + 360 - lean, 36
        )

    k = bits.Kit(uv)
    lines = [[(x, y, z) for x, y in loop(g)] for g, z in ((0.05, 5.3), (0.65, 5.3), (0.65, 8.3), (0.05, 8.3))]
    at = [k._add(p) for p in lines]
    n = len(lines[0])
    for a, b in zip(at, at[1:] + at[:1], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "rubber")
    return [k.make("bits_belt", m["bits"], 60)]


def board(m, uv, rects):
    """Control board: its face looks down, so the picture (seen from below, rear edge up) lies mirrored in x."""
    y0, y1, w = *PCB, inart.DW
    ob = geo.prism("bits_driveboard", geo.rrect(w, y1 - y0, 1, 2, 0, (y0 + y1) / 2), "z", 0.8, 2.4, m["bits"])
    geo.cut(ob, [geo.cylinder("t", 11.6, -3, 6, "z", None, HUB, 28)])
    lay = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    u0, v0, u1, v1 = rects["driveboard"][0]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if f.normal.z < -0.5:
                lay.data[li].uv = (u0 + (u1 - u0) * (0.5 - c.x / w), v0 + (v1 - v0) * (c.y - y0) / (y1 - y0))
            else:
                lay.data[li].uv = uv["darkgreen" if abs(f.normal.z) > 0.5 else "pcbedge"]
    k = bits.Kit(uv, rects)
    k.at(8, 87, 0.8, 0, 180).box(17, 17, 2.6, "chip", taper=0.5)
    for x, y, a, b, h in (
        (6, 135, 34, 8, 5),
        (-20.5, 142.5, 9, 5, 4),
        (-34, 142.5, 11, 5, 4),
        (-12, 90, 3, 23, 3),
        (-20.6, 90, 3, 23, 3),
        (42, 40, 4, 14, 4),
        (-33, 68, 12, 5, 4),
    ):
        k.at(x, y, 2.4).box(a, b, h, "socket" if a > 30 else "cream", taper=0.2)
    for x, y, d, h in ((36, 60, 5, 6), (38, 118, 5, 6), (-38, 28, 6, 6), (24, 24, 5, 6)):
        k.at(x, y, 2.4).can(d, h, "blue")
    for i in range(13):  # the 26 pins to the ribbon look out at the rear
        for z in (4.4, 6.9):
            k.at(6 + (i - 6) * 2.54, 139, z).box(0.64, 17.5, 0.64, "pin", y=8.7, z=-0.32, floor=True)
    k.at(38, 144, 2.4).box(14, 11, 7.6, "chip", taper=0.3)  # power
    for q in ((41, 134), (-25, 63)):
        k.at(*q, 0.8, 0, 180).tube([(3.6, 0), (3.6, 0.4)], "brass", "z", 16)
        k.at(*q, 0.4, 0, 180).screw(2.4, 0, 1.5)
    return [ob, k.make("bits_driveparts", m["bits"])]


def frame(m, uv):
    """Galvanised angle between the drive and two posts of the case."""
    z = 9.4
    flat = slab("angle", -61.5, -48.6, 22, 134, z, z + 1.4, m["zinc"], 0.2)
    geo.cut(flat, [geo.prism("t", geo.rrect(5, 7, 2.4, 3, -56, y), "z", 5, 15, None) for y in (28, 128)])
    up = slab("angle", -50.0, -48.6, 22, 134, z, z + 11, m["zinc"], 0.2)
    k = bits.Kit(uv)
    for y in (46, 78):
        k.at(-50, y, z + 6, 0, -90).screw(2.8, 0, 2.2)
    return [flat, up, k.make("bits_angle", m["bits"])]


FIXED = [(-56.0, 28.0, 10.8), (-56.0, 128.0, 10.8)]  # screws of the angle, front and rear


def frame_screws(m, uv):
    k = bits.Kit(uv)
    for i, (x, y, z) in enumerate(FIXED):
        k.at(x, y, z + (0.45 if i == 0 else 0)).screw(3.4, 0, 2.0)  # the front one holds the earth wire as well
        k.tube([(0.3, -11), (1.6, -9), (1.6, 0)], "silver", "z", 8)
    return [k.make("bits_anglescrews", m["bits"])]
