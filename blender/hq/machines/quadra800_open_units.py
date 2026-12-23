"""Units inside the Quadra 800: power supply with its fan, its cables, and the loudspeaker.
Computer's own frame (quadra800_case.py). Sizes and grades: quadra800.sources.md, "Inside"."""

import math

import geo
from machines import quadra800_layout as lay
from machines.ibm5160_boards import Kit

PSU = (-82.0, 45.4, 224.0, 374.6, 122.6, 294.0)  # x0, x1, y0, y1, z0, z1
FAN = (299.0, 208.0)  # its axis: y, z


def kit(arts):
    return Kit(arts["in"])


def octagon(cy, cz, r, cut):
    """Square opening with its corners taken off."""
    c = r - cut
    return [
        (cy - r, cz - c),
        (cy - c, cz - r),
        (cy + c, cz - r),
        (cy + r, cz - c),
        (cy + r, cz + c),
        (cy + c, cz + r),
        (cy - c, cz + r),
        (cy - r, cz + c),
    ]


# --- power supply ---------------------------------------------------------------------------


def supply(m, arts, connectors):
    """Open box of the supply: five sheet walls, circuit board on the left wall, what stands on it."""
    x0, x1, y0, y1, z0, z1 = PSU
    s = m["supply"]
    out = [*connectors, geo.box("psuwall", (1.0, y1 - y0, z1 - z0), (x0 + 0.5, (y0 + y1) / 2, z0), s, 0)]
    for z in (z0, z1 - 1.0):
        out.append(geo.box("psuwall", (x1 - x0 - 1.2, y1 - y0, 1.0), ((x0 + x1) / 2 - 0.6, (y0 + y1) / 2, z), s, 0))
    for y in (y0 + 0.5, y1 - 0.5):
        out.append(geo.box("psuwall", (x1 - x0 - 1.2, 1.0, z1 - z0), ((x0 + x1) / 2 - 0.6, y, z0), s, 0))
    k = kit(arts)
    # rear: the sheet with its lying slots, outside and inside
    u0, v0, u1, v1 = k.rects["slots"][0]
    for y, p, q, uv in (
        (y1 + 0.06, x1 - 0.1, x0 + 0.1, (u0, v0, u1, v1)),
        (y1 - 1.1, x0 + 1.1, x1 - 1.1, (u1, v0, u0, v1)),
    ):
        k.at().quad([(p, y, z0), (q, y, z0), (q, y, z1), (p, y, z1)], uv)
    k.at(x0 + 11, y1 + 0.12, z0 + 42, 180, 0, 90).label("l_socket", 12, 26)
    # label on the left wall, read from below
    k.at(x0 - 0.06, 304, 212, 0, -90).label("l_supply", 118, 58)
    k.label("l_code", 64, 19.4, -26.6, -39.2)
    for y, z in ((y1 - 8, 232), (y0 + 12, z1 - 9), (y0 + 12, z0 + 9)):
        k.at(x0, y, z, 0, -90).screw(3.0, 0, 1.6)
    for y in (y0 + 24, y1 - 26):  # raised lips along the upper and lower edges
        for z in (z0 - 0.8, z1):
            k.at(-20, y, z).box(60, 9, 0.8, "lidgrey", floor=True)
    inside(k)
    # white socket of the logic board's power cable, on top beside the partition
    k.at(35, 246, z1).box(11.6, 48.6, 9.0, "molex", z=0)
    k.at(35, 246, z1 + 9.03, 90).label("molex11", 48.6, 11.4)
    out.append(k.make("bits_supply", m["inside"]))
    return out


def choke(k, r, t, gap=70, turn=0.0, n=44):
    """Ring core closely wound with copper wire, lying round z; a pale block of glue sits in its gap and its middle."""
    u0, v0, u1, v1 = k.rects["winding"][0]
    rings, m = [], 8
    for i in range(n + 1):
        a = math.radians(turn + gap / 2 + (360 - gap) * i / n)
        q = t * (1.0 if i % 2 else 0.9)
        ring = [
            ((r + q * math.cos(b)) * math.cos(a), (r + q * math.cos(b)) * math.sin(a), t + q * math.sin(b))
            for b in (2 * math.pi * j / m for j in range(m))
        ]
        rings.append(k._add(ring))
    for i, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
        x0 = u0 + (u1 - u0) * (i % 8) / 8
        x1 = x0 + (u1 - u0) / 8
        for j in range(m):
            e = (j + 1) % m
            k.poly([a + j, b + j, b + e, a + e], [(x0, v0), (x1, v0), (x1, v1), (x0, v1)])
    k.poly([rings[0] + j for j in range(m)], "copper")
    k.poly([rings[-1] + j for j in reversed(range(m))], "copper")
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    k.tube([(r - t * 0.8, 0.4), (r - t * 0.8, t * 1.3)], "fluid", "z", 12)
    k.box(t * 1.5, t * 1.5, t * 1.8, "fluid", r * c, r * s, 0.2, taper=1.2)


def standing(k):
    """Board along the wall farthest from the mains sockets: the two smoothing capacitors lie on it."""
    x0, _x1, y0, y1, z0, _z1 = PSU
    z = z0 + 5.0
    k.at(-41, (y0 + y1) / 2, z).box(76, y1 - y0 - 6, 1.6, "phenolic", z=-1.6, floor=True)
    for y in (350, 312):
        k.at(-52, y, z, 180).can(33, 47, "umber", strip="cap200")
        k.box(8, 9, 2.4, "fluid", 13, 9, 0, taper=1)
    k.at(-22, 345, z).tube([(4, 0), (6, 1), (6, 12), (3, 12, "umber")], "resistor", "z", 12)
    k.at(-14, 330, z, 90).axial(14, 3.4, 22, "capgrey")
    for y in (292, 250):  # bare metal coolers of the transistors
        k.at(-46, y, z).box(58, 1.6, 34, "alu")
        k.box(16, 5, 18, "body", -8, -3.6, 6)
        k.box(12, 5, 16, "body", 14, -3.6, 5)
    k.at(-52, 272, z).box(24, 20, 24, "tant")  # small transformer in yellow tape
    k.box(9, 21, 26, "simmdark")
    k.box(30, 8, 20, "simmdark")
    k.at(-26, 266, z).can(13, 28, "umber")
    k.at(-14, 262, z, 90).axial(9, 2.2, 15, "umber")
    k.at(-12, 286, z).axial(11, 2.6, 17, "resistor")
    for x, y, c in (
        (-20, 300, "tant"),
        (-70, 262, "tantblack"),
        (-71, 280, "blue"),
        (-30, 240, "tant"),
        (-70, 238, "tantblack"),
    ):
        k.at(x, y, z).box(8, 3.4, 9, c, z=0.6)
    for y in (240, 234):
        k.at(-50, y, z).axial(9, 1.8, 14, "umber")


def inside(k):
    """Three boards and what stands on them, after the photo of the open supply; exact places are an estimate."""
    x0, _x1, y0, y1, z0, z1 = PSU
    x = x0 + 5.6

    def up(y, z, a=0):
        return k.at(x, y, z, 0, 90, a)  # own z points right, own x down

    up((y0 + y1) / 2, (z0 + z1) / 2 + 3).box(z1 - z0 - 14, y1 - y0 - 8, 1.6, "phenolic", z=-1.6, floor=True)
    standing(k)
    # small board at the front end, its solder side outwards
    k.at(-46, y0 + 9, 246, 0, 0, 90).box(62, 86, 1.6, "darkgreen", z=-1.6, floor=True)
    k.label("solderside", 62, 86, z=0.04)
    k.at(-46, y0 + 7.3, 246, 180, 0, 90).label("solderside", 62, 86, z=-3.4)
    up(356, 186).box(17, 20, 26, "wwhite", z=0.4, taper=0.6)  # white block
    k.box(9, 12, 3, "fluid", z=26, taper=1)
    k.at(x + 21, 334, 204, 0, 0, 78)  # the first choke stands on its edge
    choke(k, 13.5, 7.0, 60, 40)
    up(338, 246).box(17, 31, 26, "body", z=0.4, taper=0.5)  # interference capacitor
    up(338, 246).label("l_x2", 15, 28, z=26.46)
    up(274, 258)
    choke(k, 14.5, 7.4, 34, 120)
    # mains choke: thick blue and brown wire on a black core
    up(356, 270).tube([(13, 6), (13, 16)], "simmdark", "z", 18)
    for i in range(12):
        a = 2 * math.pi * i / 12
        c, s = math.cos(a), math.sin(a)
        loop = [(6.5, 5), (14.5, 4), (16, 11), (14.5, 18), (6.5, 17), (5.5, 11), (6.5, 5)]
        k.lead([(c * r, s * r, h) for r, h in loop], 2.1, "wblue" if (i // 2) % 2 else "wbrown", 5, 2)
    up(326, 276).box(26, 1.6, 26, "phenolic", z=0.4)  # filter board on edge with a coil in yellow tape
    up(319, 276).box(18, 9, 16, "tant", z=4)
    for z, w, y in ((222, 74, 290), (186, 66, 284)):  # black coolers on both sides of the transformer
        up(y, z).box(2.2, w, 42, "sink", z=0.4)
    k.at(x + 42.6, 314, 201).box(2, 16, 20, "alu")  # bright angle between the coolers and the frame
    up(284, 204).box(30, 44, 30, "umber", z=2)  # transformer with its printed top
    k.box(22, 50, 20, "simmdark", z=6)
    k.label("l_trafo", 15, 42, -5, 0, 32.06)
    k.box(6, 26, 5, "copper", 15, 0, 26, taper=1)
    up(246, 228).box(40, 2.4, 44, "sink", z=0.4)  # extruded cooler with its star of fins
    for i in range(6):
        for s in (-1, 1):
            k.box(1.5, 8, 44, "sink", -17 + 6.8 * i, s * 4.6, 0.4)
    up(300, 280).lead([(0, 0, 0), (2, 0, 18), (26, 12, 38), (58, 26, 34), (76, 34, 22)], 1.9, "batgreen", 6, 5)
    k.lead([(-0.8, 1, 0), (1.2, 1, 19), (25, 13, 39.4), (57, 27, 35.4)], 0.9, "yellow", 4, 5)  # earth wire
    for i, (y, z, dia, h) in enumerate(
        (
            (316, 246, 10, 26),
            (304, 238, 9, 16),
            (240, 276, 13, 24),
            (252, 284, 12, 22),
            (296, 284, 10, 18),
            (246, 262, 13, 24),
            (232, 262, 10, 18),
            (306, 268, 9, 17),
            (236, 196, 10, 20),
            (248, 180, 10, 20),
            (262, 150, 10, 16),
        )
    ):
        up(y, z).can(dia, h, "umber" if i % 4 else "cap")
    up(328, 288).box(8, 30, 12, "blue", z=0.4)  # blue trimmer row
    up(304, 254).tube([(6, 0.4), (6, 10), (3, 10, "copper"), (3, 14, "umber")], "copper", "z", 12)
    for y, z, c in (
        (312, 262, "tant"),
        (268, 236, "orange"),
        (314, 230, "blue"),
        (260, 172, "tant"),
        (256, 214, "orange"),
        (290, 270, "blue"),
        (242, 246, "orange"),
    ):
        up(y, z).box(3.4, 9, 11, c, z=0.6)
    for y, z in ((262, 288), (322, 254), (254, 168), (268, 160), (290, 156), (310, 160)):
        up(y, z).axial(9, 1.8, 14)


def supply_cover(m, arts):
    """Right wall of the supply with the 120 mm fan, as it comes away."""
    x0, x1, y0, y1, z0, z1 = PSU
    s, k = m["supply"], kit(arts)
    cy, cz = FAN
    wall = geo.box("psulid", (1.0, y1 - y0 + 0.4, z1 - z0 + 0.4), (x1 - 0.5, (y0 + y1) / 2, z0 - 0.2), s, 0)
    geo.cut(wall, [geo.prism("c", octagon(cy, cz, 57.5, 20), "x", x1 - 6, x1 + 6, None)], s)
    out = [wall]
    # housing: square outside, round inside
    a, b, n = x1 - 1.2, x1 - 39, 32
    ring = geo.rrect(119, 119, 7, 7, cy, cz)
    core = [
        (
            cy + 56.5 * math.cos(math.radians(-90 + 360 * (i + 0.5) / n + 0)),
            cz + 56.5 * math.sin(math.radians(-90 + 360 * (i + 0.5) / n)),
        )
        for i in range(n)
    ]
    out.append(
        geo.loft(
            "fanframe",
            [
                geo.yz(ring, a),
                geo.yz(ring, a - 5),
                geo.yz(geo.rrect(117, 117, 40, 7, cy, cz), a - 6),
                geo.yz(geo.rrect(117, 117, 40, 7, cy, cz), b + 6),
                geo.yz(ring, b + 5),
                geo.yz(ring, b),
                geo.yz(core, b),
                geo.yz(core, a),
            ],
            m["fan"],
            closed=False,
            cap0=False,
            cap1=False,
        )
    )
    lips = geo.loft("fanframe", [geo.yz(core, a), geo.yz(ring, a)], m["fan"], False, False)
    out.append(lips)
    k.at(a - 5, cy, cz, 0, 90).tube(
        [(24, -29), (25, -28), (25, -2), (22, 1.0), (13, 1.2), (12, 0.2), (4, 0.2, "gilt"), (3.6, 1.2, "gilt")],
        "fan",
        "z",
        28,
    )
    for i in range(12):
        t = 2 * math.pi * i / 12
        k.box(2.2, 2.2, 0.2, "black", 18 * math.cos(t), 18 * math.sin(t), 1.0)
    out.append(blades(m, a - 20, cy, cz))
    k.at(b + 1.6, cy, cz, 0, -90).tube([(23, -3), (23, 1.2), (22, 1.4)], "fan", "z", 24)
    k.label("l_fan", 38, 38, z=1.6)
    for i in range(4):  # struts behind the blades
        t = math.radians(45 + 90 * i)
        k.at().poly_bar(
            (b + 1, cy + 22 * math.cos(t), cz + 22 * math.sin(t)),
            (b + 1, cy + 58 * math.cos(t), cz + 58 * math.sin(t)),
            4.5,
            3,
            "fan",
        )
    for sy in (-1, 1):
        for sz in (-1, 1):
            k.at(x1, cy + sy * 52.5, cz + sz * 52.5, 0, 90).screw(3.4, 0, 1.4)
    for y, z in ((y0 + 10, z1 - 10), (y1 - 10, z1 - 10), (y0 + 10, z0 + 10)):
        k.at(x1, y, z, 0, 90).box(16, 5, 1.2, "lidgrey")
        k.box(12, 2.6, 0.1, "black", z=1.2)
    out.append(k.make("bits_fan", m["inside"]))
    return out


def blades(m, x, cy, cz):
    """Seven broad blades, curved back and pitched."""
    import bpy

    vs, fs = [], []
    for b in range(7):
        t0, base = 2 * math.pi * b / 7, len(vs)
        for i in range(7):
            r = 24.5 + 30 * i / 6
            for j in range(7):
                u = j / 6
                t = t0 + (u - 0.5) * (0.78 + 0.08 * i / 6) + 0.32 * (i / 6) ** 1.4
                vs.append(
                    (x + (u - 0.5) * 24 + 2.6 * math.sin(math.pi * u), cy + r * math.cos(t), cz + r * math.sin(t))
                )
        for i in range(6):
            for j in range(6):
                q = base + 7 * i + j
                fs.append((q, q + 1, q + 8, q + 7))
    n, k = len(vs), list(fs)
    vs += [(p[0] - 1.0, p[1], p[2]) for p in vs]
    fs += [tuple(n + i for i in reversed(f)) for f in k]
    me = bpy.data.meshes.new("caps_blades")
    me.from_pydata(vs, [], fs)
    me.materials.append(m["fan"])
    ob = bpy.data.objects.new("caps_blades", me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(50))
    return ob


def harness(m, arts):
    """Leads of the supply: out at its front, through two ferrites, to three drive plugs and one small orange one."""
    _x0, _x1, y0, _y1, _z0, _z1 = PSU
    k = kit(arts)
    cols = ("wred", "wblack", "wblack", "wblue")
    k.at(-34, y0, 278, 0, 0, 90).tube([(8, 0), (8, 2.4), (5, 3)], "simmdark", "z", 14)
    for z in (252, 214):
        k.at(-34, 204, z).tube([(4, -8), (7.4, -7), (7.4, 7), (4, 8)], "simmdark", "z", 14)
    for i, c in enumerate(cols):
        a = math.pi / 2 * i
        dx, dy = 2.0 * math.cos(a), 2.0 * math.sin(a)
        k.at().lead(
            [
                (-34 + dx, y0 - 1, 278 + dy),
                (-34 + dx, 212 + dy, 277),
                (-34 + dx, 204 + dy, 264),
                (-34 + dx, 204 + dy, 228),
                (-34 + dx, 204 + dy, 202),
            ],
            1.15,
            c,
            6,
            4,
        )
    for (x, z, turn), way in (((-64, 246, 1), -1), ((-64, 178, 1), -1), ((-8, 160, 0), 1)):
        y = 203
        k.at(x, y, z).box(22, 8.6, 9, "pcup", z=-9, floor=True)
        k.box(17, 6.4, 9, "pcup", z=-18, floor=True)
        for i in range(4):
            k.box(3.2, 3.2, 0.1, "black", -7.6 + 5.08 * i, 0, -18.12, floor=True)
        for i, c in enumerate(cols):
            dx, dy = -7.6 + 5.08 * i, 0.0
            start = (-34 + 1.6 * (i - 1.5), 204, 204 if turn == 0 or z < 200 else 240)
            k.at().lead(
                [
                    start,
                    (start[0] + way * 8, 200 + i, (start[2] + z) / 2 - 4),
                    (x + dx * 0.6, y - 2 + dy, z + 18),
                    (x + dx, y, z + 5),
                    (x + dx, y, z - 1),
                ],
                1.15,
                c,
                6,
                4,
            )
    k.at(-14, 198, 236).box(13, 6, 8, "worange", floor=True)
    k.box(13, 6.2, 5, "wwhite", z=8)
    return [k.make("bits_harness", m["inside"])]


def board_power(m, arts):
    """Separate cable from the supply to the two white sockets of the logic board."""
    k, top = kit(arts), PSU[5] + 9.2
    k.at(35, 246, top).box(13.2, 50, 11, "molex", floor=True)
    ends = []
    for (u0, v0, u1, v1), n in ((lay.POWER10, 5), (lay.POWER4, 2)):
        y, z = lay.at((u0 + u1) / 2, (v0 + v1) / 2)
        k.at(lay.X - 13.0, y, z, 0, -90).box(9.6, 4.2 * n, 13, "molex")
        for i in range(n):
            for s in (-2.1, 2.1):
                ends.append((lay.X - 26, y + (i - (n - 1) / 2) * 4.2, z + s))
    cols = (
        "wred",
        "wred",
        "wblack",
        "wblack",
        "wred",
        "wblack",
        "wred",
        "wblack",
        "wblack",
        "wwhite",
        "wblue",
        "worange",
        "wblack",
        "wblack",
    )
    for i, (x, y, z) in enumerate(ends):
        a = (32 if i % 2 else 38, 226 + 40 * (i // 2) / 6, top + 11)
        k.at().lead(
            [
                (a[0], a[1], a[2] - 1),
                (a[0], a[1], a[2] + 4),
                (45 + i % 2 * 2, (a[1] + y) / 2, a[2] + 3 + i % 3 * 2),
                (x - 5, y, a[2] + (1 if y > 230 else -12)),  # the four-way end stays under the CD-ROM drive
                (x - 7, y, z + 12),
                (x - 4, y, z + 2),
                (x + 1, y, z),
            ],
            1.2,
            cols[i],
            5,
            4,
        )
    return [k.make("bits_boardpower", m["inside"])]


# --- loudspeaker ----------------------------------------------------------------------------

SPK, STOP = (-6.0, 318.0), 345.0


def speaker_housing(m, arts):
    k = m["case"]
    z0, z1 = 298.0, STOP
    plan = [(-86, 372), (-86, 302), (-55, 238), (8, 238), (24, 254), (24, 278), (44, 278), (44, 372)]
    ob = geo.prism("spkhousing", plan, "z", z0, z1, k)
    cx, cy = SPK
    geo.cut(ob, [geo.box("c", (80, 80, 14), (cx, cy, z1 - 5), None, 0)], k)
    geo.cut(ob, [geo.cylinder("c", 34, z0 + 4, z1 - 3, "z", None, (cx, cy), 32)], m["black"])
    geo.cut(ob, [geo.box("c", (17, 22, 16), (-62, 288, z1 - 14), None, 0)], k)  # finger well of the latch
    inner = [
        (-83.6, 369.6),
        (-83.6, 302.7),
        (-53.8, 240.4),
        (7, 240.4),
        (21.6, 255),
        (21.6, 280.4),
        (41.6, 280.4),
        (41.6, 369.6),
    ]
    geo.cut(ob, [geo.prism("c", inner, "z", z0 - 5, z0 + 2.0, None)], k)
    geo.bevel(ob, 0.6, 1, 40)
    out = [ob, geo.box("spklatch", (13, 3, 10), (-62, 284, z1 - 13), k, 0.6, 1)]
    out += [
        geo.box("spklip", (134, 3, 2.4), (-18, 370, z0 + 20), k, 0.4, 1),
        *(geo.box("spkhook", (8, 6, 4), (x, 374.6, z0 + 30), k, 0.4, 1) for x in (-80, 34)),
    ]
    q = kit(arts)  # its lead, rolled up behind the housing, with the small plug for the board
    for s, c in ((-1, "wred"), (1, "wblack")):
        q.at().lead(
            [
                (38, 296 + s, z1 - 8),
                (54, 299 + s, z1 - 12),
                (74 + s, 288, 316),
                (76 + s, 240, 309),
                (73 + s, 192, 312),
                (67, 170 + s * 1.2, 300),
            ],
            0.8,
            c,
            5,
            5,
        )
    q.at(67, 170, 291).box(5, 7, 9, "simmdark", floor=True)
    out.append(q.make("bits_spklead", m["inside"]))
    return out


def speaker(m, arts):
    cx, cy = SPK
    top = STOP - 4.4
    plate = geo.prism("spkplate", geo.rrect(77, 77, 3, 3, cx, cy), "z", top - 0.9, top, m["gilt"])
    holes = [
        geo.cylinder("c", 2.4, top - 4, top + 4, "z", None, (cx + sx * 32.5, cy + sy * 32.5), 14)
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    geo.cut(plate, [*holes, geo.cylinder("c", 33, top - 4, top + 4, "z", None, (cx, cy), 40)], m["gilt"])
    k = kit(arts)
    k.at(cx, cy, top).tube(
        [
            (10, -13, "crystal"),
            (36.4, 0.1),
            (36, 1.4),
            (34, 1.8),
            (31, 0.6),
            (28, 1.2),
            (25, 0),
            (11, -10.5),
            (10.8, -9.4, "conecap"),
            (9.6, -6.6, "conecap"),
            (7.2, -4.2, "conecap"),
            (4, -2.8, "conecap"),
            (1.4, -2.3, "conecap"),
        ],
        "cone",
        "z",
        40,
    )
    k.at(cx, cy, top).tube([(16, -25), (16, -12.8)], "crystal", "z", 32)
    return [plate, k.make("bits_speaker", m["inside"])]
