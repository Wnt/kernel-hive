"""Sheet metal, disk drive and picture tube of the Macintosh 128K. All of it is square to the front, so it is
built behind the upright front of apple.py and then leaned with it.

SCALED    from stills of the machine without its rear case (from behind, below and the right) against the
          bezel, the row of sockets and the 3.5-inch drive, whose sizes are known.
ESTIMATED sheet thickness, folds and the length of the picture tube, to about 5 mm.
"""

import math

import apple
import geo
from machines.indy.boards import cheap_box, loose, swatch
from machines.lisa.boards import smooth
from machines.lisa.chassis import screws

TRAY = 69.0  # top of the shelf over the logic board
REAR = 257.0
BAY = (-4.0, 104.0, 53.0, 158.0, 145.0)  # disk drive's hood: left, right, front, rear, top
DRIVE = (0.4, 99.6, 36.0, 156.0, 91.0)
NECK = 182.0


def _hole(pts, z):
    turn = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True))
    pts = pts if turn > 0 else pts[::-1]
    return geo.prism("s", pts, "z", z - 6, z + 6, None, 4, 3)


def chassis(m, arts):
    z, k = m["zinc"], loose(arts)
    x0, x1 = -106.6, 117.6  # either side of the logic board
    cx, wide = (x0 + x1) / 2, x1 - x0
    tray = cheap_box((wide, REAR - 53, 1.2), (cx, (53 + REAR) / 2, TRAY - 1.2), z)
    windows = (
        [(8, 136), (8, 86), (60, 86), (96, 116), (96, 136)],
        [(-10, 218), (52, 156), (86, 156), (86, 253), (-10, 253)],
        [(-34, 206), (-34, 128), (6, 128), (6, 176)],
        [(-94, 236), (-94, 160), (-46, 160), (-46, 236)],
        [(-96, 136), (-96, 72), (-46, 72), (-46, 136)],
    )
    geo.cut(tray, [_hole(w, TRAY) for w in windows], z)
    geo.cut(tray, [geo.box("s", (42, 46, 12), (-99, 61, TRAY - 6), None, 0)], z)  # way out for the brightness control
    rear = cheap_box((wide, 1.2, 26), (cx, REAR - 0.6, TRAY - 1.2), z)
    geo.cut(
        rear,
        [geo.cylinder("s", 8.6, REAR - 6, REAR + 6, "y", None, (x, TRAY + 11.6), 24) for x in (-78, -39, 0, 39, 78)],
        z,
    )
    out = [tray, rear, cheap_box((wide, 7, 1.2), (cx, REAR - 4, TRAY + 23.6), z)]
    for x in (x0, x1):  # flanks: up behind the front, down to the logic board
        s = 1 if x > 0 else -1
        y0 = 62 if s > 0 else 82
        side = [apple.upright(y0, 16), apple.upright(206, 14), (206, TRAY), (y0, TRAY)]
        low = geo.prism("low", side, "x", min(x, x - s * 1.2), max(x, x - s * 1.2), z)
        holes = [
            geo.cylinder("s", r, x - 5, x + 5, "x", None, (y, 55.1), 20)
            for r, y in ((7.2, 91.8), (6, 113), (5, 133), (4, 151))
        ]
        for a, b in ((86, 113), (126, 153), (165, 193)):  # slots over the edge of the logic board
            slot = [apple.upright(*q) for q in ((a, 21), (b, 21), (b, 24.5), (a, 24.5))]
            holes.append(geo.prism("s", slot, "x", x - 5, x + 5, None))
        geo.cut(low, holes, z)
        out.append(low)
        if s < 0:
            continue
        out.append(
            geo.prism(
                "rib",
                [(53.6, TRAY), (66, TRAY), (62, TRAY + 26), (53.6, TRAY + 26)],
                "x",
                x - 1.2,
                x,
                z,
            )
        )
    out += [cheap_box((5, 120, 2.4), (x, 150, TRAY), z) for x in (-40, 4)]  # pressed ribs
    # hood over the disk drive: the drive slides in from the rear
    a, b, c, d, t = BAY
    hood = m["shield"]
    top = cheap_box((b - a, d - c, 1.2), ((a + b) / 2, (c + d) / 2, t - 1.2), hood)
    geo.cut(
        top,
        [
            geo.box("s", (14, 5, 6), (a + 22, 110, t - 4), None, 0),
            geo.box("s", (14, 5, 6), (b - 20, 96, t - 4), None, 0),
        ],
        hood,
    )
    out.append(top)
    for x, s in ((a, 1), (b, -1)):
        side = cheap_box((1.2, d - c, t - TRAY), (x + s * 0.6, (c + d) / 2, TRAY), hood)
        geo.cut(
            side,
            [
                geo.box("s", (6, 34, 7), (x, 92, t - 24), None, 0),
                geo.box("s", (6, 60, 16), (x, 104, TRAY + 12), None, 0),
            ],
            hood,
        )
        out += [side, cheap_box((9, d - c, 1.2), (x - s * 4.5, (c + d) / 2, TRAY), hood)]
    screws(
        k,
        [(x, y, 103, w) for x, w in ((a, "-x"), (b, "x")) for y in (72, 138)]
        + [(x, y, TRAY + 1.2, "z") for x in (a - 5, b + 1) for y in (64, 146)],
        3,
    )
    screws(k, [(x, REAR, TRAY + 4, "y") for x in (-96, 106)], 3)
    out.append(k.make("bits", m["print"]))
    return [apple.tilt(o) for o in out]


def drive(m, arts):
    """Sony OA-D34V, 400 KB: cast frame below, steel mechanism on it, motors at the rear."""
    x0, x1, y0, y1, zb = DRIVE
    k, w = loose(arts), x1 - x0
    cx = (x0 + x1) / 2
    cast = geo.box("cast", (w - 1, y1 - y0 - 6, 18), (cx, (y0 + y1) / 2 - 3, zb), m["alu"], 1.5, 2)
    geo.cut(
        cast,
        [geo.box("s", (18, 14, 12), (x, y, zb + 9), None, 0) for x in (x0 + 8, x1 - 8) for y in (72, 112)],
        m["alu"],
    )
    out = [cast]
    for x, s in ((x0, 1), (x1, -1)):  # side plates of the loading mechanism with their slots
        p = cheap_box((1.2, 104, 26), (x + s * 2, y0 + 56, zb + 19), m["zinc"])
        cuts = [geo.box("s", (5, 16, 3.4), (x + s * 2, y, zb + 25), None, 0) for y in (56, 86, 116)]
        geo.cut(p, cuts, m["zinc"])
        out.append(p)
        for y in (56, 86, 116):
            k.at(x + s * 1.2, y + 4, zb + 26.7, ry=-90 if s > 0 else 90)
            k.tube([(2.4, 0), (2.4, 1.6), (1.4, 2)], "silver", n=12)
    top = cheap_box((w - 6, 66, 1.2), (cx, y0 + 35, zb + 43.6), m["zinc"])
    geo.cut(
        top,
        [
            geo.cylinder("s", 4, zb + 40, zb + 50, "z", None, (x1 - 30, 86), 16),
            geo.box("s", (26, 14, 8), (cx - 12, 96, zb + 40), None, 0),
        ],
        m["zinc"],
    )
    slide = geo.prism(
        "slide",
        [(x0 + 6, 104), (x0 + 6, 94), (cx + 14, 94), (cx + 30, 118), (cx + 18, 126), (cx, 106)][::-1],
        "z",
        zb + 40,
        zb + 41.2,
        m["zinc"],
    )
    geo.cut(slide, [geo.cylinder("s", 4.4, zb + 36, zb + 46, "z", None, (cx + 16, 112), 16)], m["zinc"])
    out += [top, slide]
    k.at()
    k.box(w - 14, 7, 5, "silver", cx, 98, zb + 44.8, taper=0.8)  # carriage bar
    k.box(w - 18, 40, 3, "sigma", cx, 58, zb + 20)
    # slot at the front: two lips
    k.box(w - 4, 2, 3, "silver", cx, y0 + 1.4, zb + 19)
    k.box(w - 4, 2, 3, "silver", cx, y0 + 1.4, zb + 34)
    k.box(34, 22, 1.6, "tape", x0 + 26, y0 + 10, zb + 5.4)
    # spindle motor, its rotor seen from behind; head carriage and stepper
    k.at(cx + 2, 104, zb + 18)
    k.tube(
        [(24, 0), (25, 1), (25, 9), (22, 10), (12, 10, "sigma"), (12, 11), (4, 11, "silver"), (4, 13)], "silver", n=28
    )
    k.at(x1 - 30, 138, zb + 27, rx=0)
    k.tube([(15, -15), (16, -14), (16, 12), (15, 13, "silver"), (5, 13), (5, 15)], "silver", "y", 24)
    k.at(x1 - 12, 142, zb + 30)
    k.tube([(9, -9), (10, -8), (10, 9), (9, 10, "white"), (6, 10), (6, 13)], "silver", "y", 20)
    k.at(cx - 16, 124, zb + 20)
    k.box(24, 26, 13, "sigma", taper=1)
    k.box(9, 20, 4, "silver", 14, 0, 9)
    for s in (-1, 1):
        k.at(cx - 16 + s * 9, 124, zb + 24)
        k.tube([(1.6, -26), (1.6, 26)], "silver", "y", 10)
    # controller board at the rear edge, ribbon header, trimmer cans
    k.at()
    k.box(w - 4, 24, 1.6, "yoke", cx, y1 - 14, zb + 18.6)
    k.box(30, 7, 8, "sigma", cx - 22, y1 - 5, zb + 20.2)
    k.box(16, 6, 5, "sigma", cx + 6, y1 - 12, zb + 20.2)
    k.box(8, 6, 7, "white", x1 - 12, y1 - 6, zb + 20.2)
    for i, c in enumerate(("sigma", "white", "capnavy")):
        k.at(x0 + 8 + 9 * i, y1 - 8, zb + 20.2)
        k.tube([(3.4, 0), (3.4, 9, "silver"), (3, 9.4)], c, n=14)
    screws(
        k,
        [
            (x0 + 5, y1 - 22, zb + 20.2, "z"),
            (x1 - 5, y1 - 22, zb + 20.2, "z"),
            (cx - 10, 60, zb + 44.8, "z"),
            (cx + 26, 66, zb + 44.8, "z"),
        ],
        2.6,
    )
    for i, c in enumerate(("rwire", "bwire", "ywire", "wwire")):
        pts = [
            geo.Vector(p)
            for p in (
                (x1 - 12 - i * 2, y1 - 8, zb + 26),
                (x1 - 20 - i * 2, y1 - 3, zb + 36),
                (x1 - 30, 150, zb + 44 - i),
                (cx + 6, 134, zb + 32),
            )
        ]
        out.append(swatch(geo.tube("wire", smooth(pts), 0.7, m["print"], 5, 1), arts[c]))
    out.append(k.make("bits", m["print"]))
    out.append(
        geo.decal("label", 42, 13, (x1 + 0.05 - 0.4, 88, zb + 9), (0, 1, 0), (0, 0, 1), m["print"], arts["drive_label"])
    )
    return [apple.tilt(o) for o in out]


def ribbon(m, arts, foot):
    """Flat cable from the rear of the drive, down through the shelf to its header on the logic board."""
    x0, x1, _, y1, zb = DRIVE
    x = (x0 + x1) / 2 - 22
    fx = foot[1]
    fy, fz = apple.upright(foot[0], foot[2])
    path = [
        (x, y1 - 1, zb + 25),
        (x, y1 + 8, zb + 24),
        (x, y1 + 16, zb + 8),
        (x + 1, y1 + 32, zb - 8),
        ((x + fx) / 2, y1 + 58, zb - 15),
        (fx, y1 + 74, TRAY),
        (fx, fy - 6, fz + 15),
        (fx, fy, fz + 9),
    ]
    pts = smooth([geo.Vector(p) for p in path], 6)
    r, k = arts["ribbon"], loose(arts)
    half = 13
    for side in (0, 1):
        for a, b in zip(pts, pts[1:], strict=False):
            q = [(a.x - half, a.y, a.z), (a.x + half, a.y, a.z), (b.x + half, b.y, b.z), (b.x - half, b.y, b.z)]
            uv = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
            if side:  # a hair apart, so that both sides show
                q, uv = [(u, v + 0.5, w + 0.3) for u, v, w in q[::-1]], uv[::-1]
            c = k._add(q)
            k.poly([c, c + 1, c + 2, c + 3], uv)
    k.at(fx, fy, fz + 2)
    k.box(27, 5.6, 8, "sigma")
    k.at(x, y1 - 1.6, zb + 21)
    k.box(27, 5, 9, "sigma")
    k.at()
    return [apple.tilt(k.make("bits", m["print"]))]


def _dense(pts, n):
    """n points round the rounded rectangle at even angles, from its own outline."""
    out = []
    ring = [*pts, pts[0]]
    for i in range(n):
        t = 2 * math.pi * i / n
        dx, dz = math.cos(t), math.sin(t)
        best = 0
        for a, b in zip(ring, ring[1:], strict=False):
            ex, ez = b[0] - a[0], b[1] - a[1]
            det = dx * ez - dz * ex
            if abs(det) < 1e-9:
                continue
            u = (a[0] * ez - a[1] * ex) / det
            v = (a[0] * dz - a[1] * dx) / det
            if u > 0 and -1e-6 <= v <= 1 + 1e-6:
                best = max(best, u)
        out.append((dx * best, dz * best))
    return out


def tube(m, arts, edge):
    """Samsung 9-inch tube, its earth braid, yoke, clamp and neck."""
    k, cz, n = loose(arts), apple.OZ, 64
    y0, radius = apple.TUBE

    def ring(w, h, r, y, curved=0.0):
        return [
            geo.Vector((x, y + (geo.tube_y(x, z, 0, y0, radius) - y0) * curved, z))
            for x, z in _dense(geo.rrect(w, h, r, 6), n)
        ]

    table = [(192.6, 159.6, 14, 10.4, 1), (197, 164, 16, 14, 1), (199, 166, 18, 34, 0.4), (197, 164, 22, 44, 0), (182, 152, 36, 56, 0), (156, 132, 44, 70, 0), (122, 108, 46, 84, 0), (92, 84, 40, 95, 0),
             (62, 60, 29, 106, 0), (36, 36, 17.9, 114, 0), (22, 22, 10.9, 121, 0), (20.4, 20.4, 10.1, 128, 0)]  # fmt: skip
    bulb = geo.loft("bulb", [ring(*q) for q in table], m["bulb"], cap0=False)
    out = [
        bulb,
        geo.loft(
            "band",
            [ring(w, h, 19, y) for w, h, y in ((201, 168, 26), (203, 170, 26.4), (203, 170, 39), (199, 166, 39.6))],
            m["shield"],
            cap0=False,
            cap1=False,
        ),
    ]
    for sx in (-1, 1):  # lugs on the band, a nut and washer in each
        for sz in (-1, 1):
            x, z = sx * 101, sz * 84.5
            pts = [
                (x - sx * 24, z + sz * 5),
                (x + sx * 6, z + sz * 5),
                (x + sx * 6, z - sz * 24),
                (x, z - sz * 26),
                (x - sx * 28, z),
            ][:: sx * sz]
            out.append(geo.prism("ear", pts, "y", 24.4, 26, m["zinc"]))
            k.at(x, 26, z, rx=-90)
            k.tube([(7, 0), (7, 1.2), (5, 1.4), (5, 5), (3.6, 5.6)], "silver", n=8)
    # yoke: cream former with four clamp screws, taped copper, blue ring, glass neck
    k.at(0, 98, 0, rx=-90)
    k.tube([(26, -6, "ferrite"), (35, 0, "cream"), (36, 1), (36, 5), (31, 6, "yoke"), (32, 8, "yoke"), (31, 18, "yoke"), (28, 29), (27, 30, "cream"), (28, 31), (28, 34), (17, 35, "blue"), (17, 39), (14, 39.6, "cream"),
            (14, 45), (11.6, 45.6, "silver"), (12.4, 46), (12.4, 50), (10.4, 50.6)], "cream", n=32)  # fmt: skip
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.at(35 * c, 102, 35 * s, rx=-90, rz=0)
        k.box(11, 11, 7, "cream", z=-2, taper=1)
        k.tube([(3, 5), (3, 11), (2, 12)], "sigma", n=10)
        k.box(9, 1.6, 6, "wwire", z=10)
    k.at(8, 118, 32, rx=0)
    k.box(20, 14, 0.6, "yellow", z=-0.4)
    k.at(0, 148, 0, rx=-90)
    k.tube([(10.2, 0), (10.2, NECK - 156), (9, NECK - 153)], "glass", n=20)
    k.tube([(6, 1), (6, 14, "gold"), (4, 15)], "silver", n=12)
    # braid across the funnel on a spring, from lug to lug
    pts = [
        geo.Vector(p)
        for p in (
            (101, 30, 84),
            (90, 56, 74),
            (56, 92, 46),
            (32, 106, 34),
            (-10, 110, 38),
            (-56, 92, 48),
            (-88, 58, 78),
            (-101, 30, 84),
        )
    ]
    out.append(swatch(geo.tube("braid", smooth(pts), 1.1, m["print"], 6, 1), arts["sigma"]))
    out.append(k.make("bits", m["print"]))
    V = geo.Vector
    obj = bulb.evaluated_get(geo.bpy.context.evaluated_depsgraph_get())

    def patch(rect, mat, wd, ht, x, z, turn=0.0):
        """Label laid on the funnel, read from behind: found by a ray towards the front."""
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

        def at(u, v):
            p, q = u * wd, v * ht
            ok, hit, nrm, _ = obj.ray_cast(V((x - (p * c - q * s), 230, z + p * s + q * c)), V((0, -1, 0)))
            return tuple(hit + nrm * 0.6) if ok else (x, 60, z)

        return geo.wrap_decal("label", at, mat, rect, 12, 10)

    out += [
        patch(arts["tube_label"], m["print"], 58, 30, 4, 63, 0),
        patch(arts["mark_danger"], m["marks"], 30, 30, 52, 44),
        patch(arts["high_voltage"], m["print"], 38, 14, 80, 4, 90),
    ]
    for o in out:
        apple.tilt(geo.move(o, (0, 0, cz)))
    return [*out, *edge]


def neck_socket(m, arts):
    """Pink plug on the pins of the tube with its wires to the analog board."""
    k = loose(arts)
    k.at(0, NECK - 3, apple.OZ, rx=-90)
    k.tube([(13, 0), (14, 1), (14, 6), (12, 8), (7, 8.4), (6, 13)], "pink", n=24)
    for i in range(7):
        a = 2 * math.pi * i / 8
        k.box(2.4, 2.4, 0.2, "sigma", 10 * math.cos(a), 10 * math.sin(a), 7.6)
    k.at()
    out = [k.make("bits", m["print"])]
    for i, c in enumerate(("bwire", "gwire", "rwire", "wwire", "kwire")):
        a = 2 * math.pi * i / 8
        x, z = 10 * math.cos(a), apple.OZ + 10 * math.sin(a)
        pts = [
            geo.Vector(p)
            for p in (
                (x, NECK + 3, z),
                (x - 8, NECK + 14, z - 6),
                (-34, NECK + 14 - i, 216 + i * 2),
                (-72, 188, 218 + i * 3),
                (-98, 183, 224 + i * 4),
            )
        ]
        out.append(swatch(geo.tube("wire", smooth(pts), 0.9, m["print"], 5, 1), arts[c]))
    return [apple.tilt(o) for o in out]


def anode_lead(m, arts):
    """Red lead from the flyback transformer to the rubber cup on the funnel."""
    k = loose(arts)
    k.at(66, 79, apple.OZ - 14, rz=-40, rx=-90)
    k.tube([(17, -1), (17, 1), (13, 4), (7, 8), (6, 13), (3, 14)], "sleeve", n=26)
    k.at()
    path = [
        (-64, 150, 299),
        (-58, 149, 288),
        (-44, 148, 276),
        (-14, 146, 268),
        (22, 142, 264),
        (54, 133, 259),
        (84, 122, 252),
        (93, 107, 237),
        (86, 98, 226),
        (75, 90, 224),
    ]
    lead = geo.tube("lead", smooth([geo.Vector(p) for p in path]), 2.3, m["print"], 8, 1)
    return [apple.tilt(o) for o in (k.make("bits", m["print"]), swatch(lead, arts["capred"]))]
