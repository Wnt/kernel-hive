"""Picture tube and its electronics in the Power Macintosh G3 All-in-One: tube with yoke, video board in its tin box, analog board with the
flyback transformer, power supply, loudspeakers and the front panel board. Machine's own frame; places: g3aio_layout.py."""

import math
import random

import geo
from machines import g3aio_front as front
from machines import g3aio_layout as lay
from machines.g3aio_case import APEX, CZ, GLASS, RADIUS, skin
from machines.g3aio_inboard import kit, sheet

try:
    from mathutils import Vector
except ImportError:
    Vector = None


def ring(w, h, r, y):
    return geo.xz(geo.rrect(w, h, r, 6, 0, CZ), y)


def tube(m, arts):
    """15-inch tube: bulb with its dark coat, steel frame with four ears, yoke, neck with its rings."""
    w, h = GLASS[0] + 4, GLASS[1] + 4
    edge = [Vector((p.x, geo.tube_y(p.x, p.z, CZ, APEX, RADIUS) + 0.4, p.z)) for p in ring(w, h, 7, 0)]
    cone = [
        edge,
        ring(w + 3, h + 3, 9, 46),
        ring(w + 3, h + 3, 9, 58),
        ring(w - 12, h - 12, 20, 74),
        ring(236, 184, 40, 98),
        ring(184, 146, 50, 126),
        ring(132, 110, 48, 158),
        ring(96, 88, 42, 184),
        ring(82, 80, 39, 204),
    ]
    glass = geo.loft("cone", cone, m["dag"], False, False)
    band = geo.loft(
        "band",
        [
            ring(w + 3.4, h + 3.4, 9, y) if e == 0 else ring(w + 7, h + 7, 11, y)
            for y, e in ((46, 0), (46, 1), (62, 1), (62, 0))
        ],
        m["zinc"],
        False,
        False,
    )
    p = [glass, band]
    # steel frame behind the bezel, broad ears in the corners
    out, inn = ring(316, 252, 14, 0), ring(w + 7, h + 7, 11, 0)
    fr = [[Vector((v.x, y, v.z)) for v in loop] for loop, y in ((inn, 50.0), (out, 50.0), (out, 53.0), (inn, 53.0))]
    p.append(geo.loft("frame", fr, m["zinc"], False, False))
    lip = [
        [Vector((v.x, y, v.z)) for v in loop]
        for loop, y in ((out, 50.0), (out, 60.0), (ring(313, 249, 13, 0), 60.0), (ring(313, 249, 13, 0), 53.0))
    ]
    p.append(geo.loft("frame", lip, m["zinc"], False, False))
    k = kit(arts)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(sx * 146, 53, CZ + sz * 114, 0, 0, -90).tube([(4.6, 0), (4.6, 5), (2.4, 5), (2.4, 11)], "tin", "z", 10)
    # degaussing coil round the band, anode cup on top
    loop = [
        (sx * a, 70, CZ + sz * b)
        for sx, sz, a, b in (
            (-1, 1, 108, 104),
            (1, 1, 108, 104),
            (1, 1, 140, 78),
            (1, -1, 140, 78),
            (1, -1, 108, 104),
            (-1, -1, 108, 104),
            (-1, -1, 140, 78),
            (-1, 1, 140, 78),
            (-1, 1, 108, 104),
        )
    ]
    k.at().lead(loop, 3.6, "blackplastic", 7, 4)
    k.at(0, 112, CZ + 79, 0, 0, -26).tube([(24, -3), (22, 1.6), (14, 5), (6, 8), (5, 13)], "blackplastic", "z", 22)
    y0, y1 = lay.YOKE
    for r0, r1, a, b, c in (
        (52, 53.6, 0, 4, "blackplastic"),
        (51, 51, 4, 14, "coil"),
        (53, 49, 14, 42, "blackplastic"),
        (44, 40, 42, 52, "coil"),
        (45, 43, 52, 58, "blackplastic"),
        (22, 21, 58, 72, "blackplastic"),
    ):
        k.at(0, y0, CZ).tube([(r0, a), (r1, b)], c, "y", 28)
    for i in range(12):
        q = 2 * math.pi * i / 12
        k.at(48.6 * math.cos(q), y0 + 28, CZ + 48.6 * math.sin(q), 0, -math.degrees(q)).box(
            5, 24, 7, "blackplastic", 0, 0, -3
        )
    k.at(0, 0, CZ).tube(
        [(14.6, y1 + 4), (14.6, lay.NECK - 14), (13, lay.NECK - 11), (13, lay.NECK - 8)], "glass", "y", 20
    )
    for y in (276, 284, 292):
        k.at(0, y, CZ).tube([(17.4, 0), (17.4, 5)], "ivory" if y != 284 else "blackplastic", "y", 20)
    k.at(0, lay.NECK - 8, CZ).tube([(12.6, 0), (12.6, 7)], "simmdark", "y", 16)
    p.append(k.make("bits_yoke", m["inside"]))
    return p


def video_box(m, arts):
    """Tin box with the video board, and the block of conductive foam that presses on the rear shield."""
    x0, x1, y0, y1, z0, z1 = lay.TIN
    w, h = x1 - x0, z1 - z0
    ob = geo.box("tin", (w, y1 - y0, h), (0, (y0 + y1) / 2, z0), m["chrome"], 0.6, 1)
    geo.cut(ob, [geo.cylinder("c", 17, y0 - 9, y0 + 9, "y", None, (0, CZ), 24)], m["void"])
    p = [ob]
    for z in (z0 + 104, z0 + 114, z0 + 18):
        p.append(geo.box("rib", (w - 24, 1.4, 2.6), (0, y1 + 0.4, z), m["chrome"], 0.5, 1))
    p.append(geo.box("foam", (62, 42, 72), (4, y1 + 21, z0 + 14), m["foam"], 1.6, 2))
    k = kit(arts)
    for s in (-1, 1):
        k.at(s * 42, y0 + 3, z1).box(24, 6, 5, "ivory")
        k.at(s * (w / 2), y0 + 8, z1 - 12, 0, 90 * s).box(12, 10, 1.4, "module")
        k.at(s * (w / 2), y0 + 8, z0 + 24, 0, 90 * s).box(12, 10, 1.4, "module")
    p.append(k.make("bits_video", m["inside"]))
    return p


def side_frame(m, s, x, y0, y1, z0, z1):
    """Off-white plastic frame that carries an upright board: chamfered rear corner, three clips on top."""
    t = 3.0
    a, b = sorted((s * x, s * (x + t)))
    outline = [(y0, z0), (y1, z0), (y1, z1 - 34), (y1 - 26, z1), (y0, z1)]
    ob = geo.prism("sframe", outline, "x", a, b, m["frame"], 0.4, 1)
    holes = [
        geo.box("c", (30, (y1 - y0) / 2 - 22, z1 - z0 - 44), (s * x, y0 + (y1 - y0) * q, z0 + 22), None, 0)
        for q in (0.27, 0.72)
    ]
    geo.cut(ob, holes, m["frame"])
    p = [ob]
    for q in (0.12, 0.45, 0.78):
        p.append(geo.box("sclip", (7, 14, 12), (s * (x + 0.6), y0 + (y1 - y0) * q, z1 - 4), m["frame"], 0.8, 1))
    p.append(geo.box("srail", (9, y1 - y0, 3), (s * (x - 3), (y0 + y1) / 2, z0 - 2.4), m["frame"], 0.4, 1))
    return p


def analog_board(m, arts):
    """Brown board on the right seen from the front's left: flyback transformer, sinks, large capacitors with their dabs of glue."""
    x, y0, y1, z0, z1 = lay.ANALOG
    k = kit(
        arts, (x, y0, z0), ((0, 0, 1), (1, 0, 0), (0, 1, 0))
    )  # own x to the rear, own y up, own z towards the middle
    k.at()
    sheet(k, y1 - y0, z1 - z0, "analog", "phenoledge")
    k.at(150, 76).box(62, 58, 44, "blackplastic", z=0.4, taper=1.4)  # flyback
    k.box(40, 34, 12, "blackplastic", 2, -6, 44, taper=2)
    k.at(150, 100, 24).box(46, 22, 26, "blackplastic", 0, 0, -8, taper=2)
    for q in (138, 152, 166):
        k.at(q, 112, 22, 0, 0, -90).tube([(5, 0), (5, 5), (3.4, 5), (3.4, 9)], "blackplastic", "z", 12)
    for i in range(3):  # thick red leads across the transformer
        k.at().lead(
            [
                (124, 98 + i * 4, 30),
                (126, 100 + i * 4, 48 + i),
                (150, 101 + i * 3, 50 + i),
                (178, 99 + i * 3, 46 + i),
                (186, 92 + i * 4, 26),
                (188, 90 + i * 4, 4),
            ],
            1.7,
            "wred",
            6,
            4,
        )
    k.at(166, 70, 44.6).label("l_flyback", 30, 11)
    k.at(112, 86, 20).tube([(12, 0), (12, 34)], "conecap", "z", 16)
    k.at(74, 108, 6).box(66, 1.6, 50, "alu")  # finned sink
    for i in range(11):
        k.box(1.4, 15, 50, "alu", (i - 5) * 6.2, 8.4, 0)
    k.at(150, 26, 2).box(74, 2, 40, "alu")
    for i in range(7):
        k.box(74, 1.2, 4, "alu", 0, 2.4, 3 + i * 6)
    cans = [(222, 88, 11, 32, "blackplastic"), (236, 74, 8, 26, "blackplastic"), (214, 58, 9, 28, "blackplastic"), (240, 52, 12, 34, "capblue"), (236, 20, 10, 30, "blackplastic"), (262, 34, 6, 18, "blackplastic"), (266, 14, 5, 14, "blackplastic"),
            (205, 20, 6, 16, "wblue"), (252, 8, 4, 12, "blackplastic"), (272, 100, 7, 20, "capgreen"), (60, 60, 6, 16, "blackplastic"), (40, 40, 5, 14, "wblue"), (90, 66, 8, 20, "capgreen"), (212, 104, 5, 14, "blackplastic"), (280, 60, 5, 16, "blackplastic"), (286, 40, 4, 12, "wblue")]  # fmt: skip
    for u, v, r, h, c in cans:
        k.at(u, v).can(r * 2, h, c)
    for u, v in ((232, 64), (252, 54), (246, 26), (280, 96)):
        k.at(u, v).tube([(7, 0.1), (6, 4), (2, 6)], "glue", "z", 12)
    for u, v in ((96, 40), (104, 40), (100, 54), (108, 54), (30, 90), (28, 60)):
        k.at(u, v).box(6, 13, 12, "wred", z=0.4, taper=0.8)
    rng = random.Random(5)
    for _ in range(46):
        u, v = rng.uniform(8, y1 - y0 - 10), rng.uniform(8, z1 - z0 - 10)
        if any(abs(u - q[0]) < q[2] + 6 and abs(v - q[1]) < q[2] + 6 for q in cans) or 74 < u < 190 and v > 14:
            continue
        k.at(u, v, 0, rng.choice((0, 90))).axial(
            6, 1.2, 10, rng.choice(("resistor", "resistor", "capgreen", "worange", "body")), n=6
        )
    for i, c in enumerate(("wwhite", "wwhite", "wwhite")):
        k.at(196 + i * 26, 34 - i * 12, 0).box(18, 7, 9, c, z=0.2)
    p = [k.make("bits_analog", m["inside"]), *side_frame(m, -1, 142.6, y0, y1, z0, z1)]
    return p


def supply(m, arts, own):
    """Power supply: pierced sheet cage on a brown board, bright end plate; switch and inlet come from the closed model."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    ln = y1 - y0
    # cage: inner wall towards the tube pierced, the top open in part so that the parts show
    k = kit(arts)
    k.at(x0, (y0 + y1) / 2, (z0 + z1) / 2, -90, 0, 90).label("louvre", ln, z1 - z0)
    k.at(x0 + 0.5, (y0 + y1) / 2, z0).box(0.9, ln, z1 - z0, "tin")
    k.at((x0 + x1) / 2, y1, (z0 + z1) / 2 - 16, 180, 0, 90)
    n = k._add([(-(x1 - x0) / 2, -46, 0), ((x1 - x0) / 2, -46, 0), ((x1 - x0) / 2, 46, 0), (-(x1 - x0) / 2, 46, 0)])
    u0, v0, u1, v1 = k.rects["l_psu"][0]
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    k.at((x0 + x1) / 2, y1 - 0.9, z0).box(x1 - x0, 1.0, 92, "tin")
    k.at((x0 + x1) / 2, y1 - 22, z0 + 92).box(x1 - x0, 44, 1.0, "tin", floor=True)
    k.at((x0 + x1) / 2 - 8, y0 + 62, z1 - 1).box(x1 - x0 - 16, 118, 1.0, "tin", floor=True)
    k.at((x0 + x1) / 2, y0 + 0.5, z0).box(x1 - x0, 1.0, z1 - z0 - 6, "tin")
    for y, z, w, d, h, c in (
        (y1 - 24, z0 + 94, 34, 24, 14, "xcap"),
        (y1 - 48, z0 + 92, 30, 12, 18, "xyellow"),
        (y1 - 62, z0 + 78, 28, 14, 18, "xcap"),
        (y1 - 80, z0 + 60, 40, 5, 46, "alu"),
    ):
        k.at(x1 - 24, y, z).box(w, d, h, c, taper=0.6)
    for y, z in ((y1 - 8, z0 + 112), (y1 - 30, z0 + 116)):
        k.at(x1 - 14, y, z, 0, 0, 90).tube([(6, -2), (7.4, 0), (6, 2)], "discblue", "z", 14)
    p = [k.make("bits_psu", m["inside"]), *own, *side_frame(m, 1, 145.0, y0 - 14, y1 - 3, z0, z1 + 4)]
    k = kit(arts, (x1, y1 - 3, z0), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))
    k.at()
    sheet(k, ln - 3, z1 - z0, "analog", "phenoledge")
    p.append(k.make("bits_psuboard", m["inside"]))
    return p


def speaker(m, arts, s):
    """Loudspeaker in its closed black box; the oval driver looks forward behind the grille."""
    x0, x1, y0, y1, z0, z1 = lay.SPEAKER
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w, h = x1 - x0, z1 - z0
    loops = [
        geo.xz(geo.rrect(w - 2 * i, h - 2 * i, r, 4, s * cx, cz), y)
        for i, r, y in ((2, 7, y0), (0, 8, y0 + 2), (0, 8, y0 + 46), (4, 9, y1 - 4), (7, 9, y1))
    ]
    p = [geo.loft("spbox", loops, m["blackplastic"], False, True)]

    def oval(a, b, y):
        return geo.xz(
            [(s * cx + a * math.cos(2 * math.pi * i / 32), cz + b * math.sin(2 * math.pi * i / 32)) for i in range(32)],
            y,
        )

    face = [loops[0], geo.xz(geo.rrect(w - 7, h - 7, 6, 4, s * cx, cz), y0 - 0.2)]
    p.append(geo.loft("spface", face, m["blackplastic"], False, True))
    p.append(
        geo.loft(
            "sprim",
            [oval(20.4, 41, y0 - 0.2), oval(20.4, 41, y0 - 2.4), oval(18.6, 39, y0 - 2.6), oval(17.6, 37.6, y0 - 1.4)],
            m["zinc"],
            False,
            False,
        )
    )
    p.append(
        geo.loft(
            "cone",
            [
                oval(17.8, 37.8, y0 - 1.4),
                oval(16.6, 36, y0 - 2.6),
                oval(15, 33, y0 - 1.6),
                oval(7, 9, y0 - 0.5),
                oval(6.4, 8, y0 - 1.4),
                oval(3, 3.6, y0 - 2.4),
            ],
            m["cone"],
            False,
            True,
        )
    )
    k = kit(arts)
    for z in (z0 + 8, z1 - 8):
        k.at(s * (x0 + 6), y0 - 0.2, z, 0, 0, 90).screw(2.6, 0, 1.4)
    k.at().lead(
        [(s * (x0 + 4), y1, cz + 20), (s * (x0 - 2), y1 + 8, cz + 26), (s * (x0 + 6), y1 + 18, cz + 30)],
        1.6,
        "wgrey",
        6,
        4,
    )
    p.append(k.make("bits_speaker", m["inside"]))
    return p


def front_board(m, arts, own):
    """Front panel board: two headphone sockets, rocker with its two switches, power lamp; on a steel strip."""
    z = front.ROW
    p = [geo.box("fpsheet", (228, 1.0, 26), (0, 31.4, z - 13), m["zinc"], 0)]
    k = kit(arts)
    k.at(0, 29.4, z - 11).box(222, 1.6, 22, "module")
    for x in front.JACKS:
        k.at(x, 21.4, z - 6).box(12, 14.4, 12, "simmdark")
    for s in (-1, 1):
        k.at(front.ROCKER, 24, z + s * 6.6 - 3).box(6, 9, 6, "simmdark")
    k.at(front.ROCKER, 13, z - 7).box(5, 14, 14, "conecap")
    k.at(front.LED[0], 0, z).tube([(1.8, front.face(*front.LED) + 2.4), (1.8, 28.6)], "glass", "y", 10)
    for x in (-60, -40, 46, 70):
        k.at(x, 28.2, z - 4).box(7, 1.6, 4, "resist")
    k.at(-20, 26, z - 6).box(22, 5, 7, "wwhite")
    p += own
    p.append(k.make("bits_front", m["inside"]))
    return p


def microphone(m, arts):
    """Small brown board of the microphone, up behind the bezel."""
    k = kit(arts)
    k.at(0, 14, 474).box(46, 1.4, 13, "phenol")
    k.at(0, 10, 477).box(9, 7, 7, "simmdark")
    for x, c in ((-16, "wred"), (-10, "wred"), (12, "blackplastic"), (18, "capgreen")):
        k.at(x, 12, 478).box(4, 3, 4, c)
    return [k.make("bits_mic", m["inside"])]


__all__ = ["analog_board", "front_board", "microphone", "skin", "speaker", "supply", "tube", "video_box"]
