"""Storage tray of the HP Visualize B160L: folded sheet with the disk, the CD-ROM, the empty floppy pan and the cables.

Shapes from P79zeH299dA 00m05s and 00m15s (B180L) and hBn5U5xAd3Y 14m05s (B132L); places in b160l_layout.py.
"""

import math

import bits
import geo
from inside import cable, plated, smooth
from machines import b160l_layout as lay
from machines.b160l_rear import YS

X0, X1, X2 = lay.TX0, lay.TX1, lay.TX2
Y0, Y1 = lay.TY0, lay.TY1
GAP = (20.0, 34.0, 136.0, 150.0)  # where the right-hand wall steps in for the cables
BEND = 170.0  # behind it the floor climbs over the port sheet


def kit(uv, rects):
    return bits.Kit(uv, rects)


def tray(m, uv, rects, rear):
    z, zf, t = m["zinc"], lay.TZ, 1.0
    a, b, c, d = GAP
    floor = geo.prism(
        "floor", [(X0, Y0), (X1, Y0), (X1, a), (X2, b), (X2, c), (X1, d), (X1, BEND), (X0, BEND)], "z", zf - t, zf, z
    )
    cx, cy = (lay.DISK[0] + lay.DISK[1]) / 2, (lay.DISK[2] + lay.DISK[3]) / 2
    holes = [geo.cylinder("c", 28, 20, 40, "z", None, (cx, cy), 32)]
    holes += [
        geo.box("c", (w, h, 20), (x, y, 20), None, 0)
        for x, y, w, h in ((58, 14, 9, 7), (58, 152, 9, 7), (160, 14, 9, 7), (76, 12, 22, 9), (150, 158, 9, 7))
    ]
    geo.cut(floor, holes)
    p = [floor, geo.box("step", (X1 - X0, t, lay.TZ2 - zf + t), ((X0 + X1) / 2, BEND, zf - t), z, 0)]
    p.append(geo.box("step", (X1 - X0, Y1 - BEND, t), ((X0 + X1) / 2, (Y1 + BEND) / 2, lay.TZ2 - t), z, 0))
    side = [(Y0, zf - t), (BEND, zf - t), (BEND, lay.TZ2 - t), (Y1, lay.TZ2 - t), (Y1, lay.TOP), (Y0, lay.TOP)]
    wall = geo.prism("wall", side, "x", X0, X0 + t, z)
    geo.cut(
        wall,
        [
            geo.box("c", (9, w, h), (X0, y, q), None, 0)
            for y, w, h, q in ((-188, 12, 6, 80), (-120, 14, 6, 52), (-60, 8, 8, 60), (40, 12, 8, 70), (140, 14, 6, 52))
        ],
    )
    p.append(wall)

    def path(pts, hi, lo=zf - t):
        for (x, y), (u, v) in zip(pts, pts[1:], strict=False):
            n = geo.Vector((v - y, x - u, 0)).normalized() * t
            p.append(geo.prism("wall", [(x, y), (u, v), (u - n.x, v - n.y), (x - n.x, y - n.y)], "z", lo, hi, z))

    path([(X1, Y0), (X1, a)], lay.TOP)
    path([(X1, a), (X2, b), (X2, c), (X1, d)], 79.0)
    path([(X1, d), (X1, BEND)], lay.TOP)
    path([(X1, BEND), (X1, Y1)], lay.TOP, lay.TZ2 - t)
    # rolled lips along the top, left open in front where the floppy drive's carrier hangs in
    for x, s, y0, y1 in ((X0, 1, -66, -14), (X0, 1, 176, Y1), (X1, -1, -66, a - 4), (X1, -1, d + 2, Y1)):
        p.append(geo.box("lip", (10, y1 - y0, t), (x + s * 5, (y0 + y1) / 2, lay.TOP - t), z, 0))
    for i in range(12):  # spring fingers that touch the drive
        p.append(geo.box("comb", (6.4, 9, 0.5), (57 + i * 12.6, Y0 + 5, zf), m["steel"], 0))
    k = kit(uv, rects)
    fan(k, cx, cy, zf + 0.2, 60, 10.0)
    for x in (47.2, 204.8):  # black rails of the CD-ROM drive
        k.at(x, -112, zf + 0.1).box(4.2 if x < 99 else 5.4, 168, 11, "fanblk")
    for x, y in ((56, -160), (206, -160), (56, 40), (56, 110), (196, 190), (60, 200)):
        k.at(x, y, zf if y < BEND else lay.TZ2).tube([(2.6, 0), (2.4, 0.8), (0.4, 0.9)], "tin", "z", 10)
    k.at(164.2, YS - 1.2, 75).box(42, 6.6, 9, "black", y=-3.4, floor=True)
    return [*plated(p, m), *rear, k.make("bits_tray", m["bits"])]


def fan(k, x, y, z, side, deep, blades=7, face=None):
    """Axial fan lying flat; `face`: rotation about x that stands it up."""
    k.at(x, y, z, 0, 0, face or 0)
    r, q = side / 2 - 1.6, side / 2
    n = 32
    ring = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    sq = []
    for c, s in ring:
        f = q / max(abs(c), abs(s))
        sq.append((max(-q, min(q, c * f)), max(-q, min(q, s * f))))
    lo, hi = [k._add([(a, b, h) for a, b in ring]) for h in (0, deep)]
    l2, h2 = [k._add([(a, b, h) for a, b in sq]) for h in (0, deep)]
    for i in range(n):
        j = (i + 1) % n
        k.poly([hi + i, h2 + i, h2 + j, hi + j], "fanblk")
        k.poly([lo + j, l2 + j, l2 + i, lo + i], "fanblk")
        k.poly([lo + i, hi + i, hi + j, lo + j], "fanblk")
        k.poly([l2 + i, l2 + j, h2 + j, h2 + i], "fanblk")
    hub = r * 0.435  # c21
    k.tube(
        [
            (hub, deep * 0.12),
            (hub, deep * 0.82),
            (hub * 0.94, deep * 0.88),
            (hub * 0.16, deep * 0.88, "zincdark"),
            (hub * 0.14, deep * 0.884, "zincdark"),
        ],
        "blade",
        "z",
        24,
    )
    for i in range(blades):  # twisted blades, both faces
        a = 2 * math.pi * i / blades
        pts = []
        n1, n2 = 4, 4
        for g in range(n1 + 1):  # wide sickles: the leading edge runs ahead towards the tip
            f = g / n1
            for h in range(n2 + 1):
                e = h / n2
                t = a + 0.3 * f * f + e * (0.66 + 0.04 * f)
                rr = hub * 0.98 + (r * 0.965 - hub * 0.98) * f
                pts.append((rr * math.cos(t), rr * math.sin(t), deep * (0.16 + 0.66 * e**0.8)))
        front, back = k._add(pts), k._add(pts)  # a face of its own each way, so that both shade smoothly
        for g in range(n1):
            for h in range(n2):
                o = g * (n2 + 1) + h
                c = [o, o + 1, o + n2 + 2, o + n2 + 1]
                k.poly([back + e for e in c], "blade")
                k.poly([front + e for e in reversed(c)], "blade")
    for i in range(4):  # struts on the outlet side
        a = math.pi / 4 + i * math.pi / 2 + 0.2
        k.wire(
            [
                (hub * 0.8 * math.cos(a), hub * 0.8 * math.sin(a), 1.0),
                (r * math.cos(a - 0.3), r * math.sin(a - 0.3), 1.0),
            ],
            1.2,
            "fanblk",
            4,
        )
    for a in (-1, 1):
        for b in (-1, 1):
            k.box(4, 4, 0.05, "black", x=a * (q - 4.6), y=b * (q - 4.6), z=deep)


def cover(m, uv, rects):
    """Lid of the storage tray with the instruction label (hBn5U5xAd3Y 12m55s)."""
    x0, x1, y0, y1, z = X0 - 0.8, X1 + 1.2, -200.0, Y1 + 0.6, lay.TOP + 0.6
    ob = geo.prism("cover", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", z, z + 1.0, m["zinc"])
    geo.cut(
        ob,
        [
            geo.box("c", (w, h, 9), (x, y, z - 4), None, 0)
            for x, y, w, h in ((64, -178, 9, 15), (186, -178, 9, 15), (190, 196, 9, 12))
        ],
    )
    p = [ob]
    for x in (x0 + 0.2, x1 - 0.2):
        p.append(geo.box("cover", (0.8, y1 - y0 - 40, 5), (x, (y0 + y1) / 2, z - 4.6), m["zinc"], 0))
    k = kit(uv, rects)
    k.at(116, 12, z + 1.04, 90).label("howto", 356, 78)
    for x, y in ((56, -120), (190, -120), (60, -30), (188, -26), (62, 74), (186, 80), (62, 170), (188, 172)):
        k.at(x, y, z + 1.0).tube([(2.6, 0), (2.2, 0.35), (0.4, 0.4)], "zinc", "z", 12)
    return [*plated(p, m), k.make("bits_cover", m["bits"])]


def carrier(m, uv, rects):
    """Pan for a floppy drive, empty here; its wings rest on the tray's edges (c85)."""
    x0, x1 = 73.6, 176.6
    y0, y1, z0, z1 = -203.0, -75.0, 73.6, 87.8
    z = m["zinc"]
    pan = geo.box("pan", (x1 - x0, y1 - y0, 0.8), ((x0 + x1) / 2, (y0 + y1) / 2, z0), z, 0)
    geo.cut(
        pan, [geo.cylinder("c", 12.2, 60, 90, "z", None, (x, y), 28) for x in (107, 142) for y in (-178, -151, -124)]
    )
    p = [pan, geo.box("side", (x1 - x0, 0.8, 9), ((x0 + x1) / 2, y1 - 0.4, z0), z, 0)]
    for x, w0, w1 in ((x0, X0 + 1.6, x0 + 0.8), (x1, x1 - 0.8, X1 - 1.6)):
        s = 1 if x == x1 else -1
        p.append(geo.box("side", (0.8, y1 - y0, z1 - z0), (x - s * 0.4, (y0 + y1) / 2, z0), z, 0))
        wing = geo.box("wing", (w1 - w0, y1 - y0, 0.8), ((w0 + w1) / 2, (y0 + y1) / 2, z1 - 0.8), z, 0)
        c = (w0 + w1) / 2
        geo.cut(
            wing,
            [geo.cylinder("c", 2.6, 70, 99, "z", None, (c, y), 12) for y in (-190, -88)]
            + [geo.box("c", (4, 13, 30), (c, -164, 70), None, 0)],
        )
        p.append(wing)
    k = kit(uv, rects)
    k.at((X0 + x0) / 2, -112, z1).box(10, 26, 0.06, "paper")
    return [*plated(p, m), k.make("bits_carrier", m["bits"])]


def cdrom(m, uv, rects, front):
    x0, x1, y0, y1, z0, z1 = lay.CD
    k = kit(uv, rects)
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 1.6, y1 - y0, z1 - z0
    k.at(cx, cy, z0 + 0.4)
    k.box(w, d, h - 1.8, "cdtop", floor=True)
    k.box(w, d, 1.0, "cdtop", z=h - 1.8, taper=0.8)
    zt = z0 + h - 0.36
    k.at(124.5, -162, zt).label("cdlabel", 78, 52)  # seen through the holes of the pan
    k.at(124.5, -122, zt).box(74, 25, 0.04, "laser")
    k.at(112, -58, zt).label("cdstrip", 82, 14)
    for u in (-66, 66):
        for v in (-80, 82):
            k.at(cx + u, cy + v, zt).tube([(2.2, 0), (1.9, 0.6), (0.4, 0.6)], "tin", "z", 10)
    k.at(cx, y1, z0)
    k.box(62, 1.2, 10, "black", x=-6, y=0.2, z=12, floor=True)  # SCSI, power, sound and settings
    k.box(24, 1.2, 9, "white", x=50, y=0.2, z=12, floor=True)
    k.box(11, 1.2, 5, "black", x=-52, y=0.2, z=14, floor=True)
    for s in (-1, 1):
        for v in (-50, 30):
            k.at(cx + s * w / 2, cy + v, z0 + 12).tube([(1.7, -0.05), (1.7, 0.05)], "black", "x", 10)
    return [*front, k.make("bits_cd", m["bits"])]


def disk(m, uv, rects):
    """Half-height 3.5-inch drive on its black plastic slide."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    k = kit(uv, rects)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k.at(cx, cy, z0)
    k.box(w - 3, d - 4, 3, "darkgreen", floor=True)
    k.box(w, d, z1 - z0 - 5, "disk", z=3, floor=True)
    k.box(w, d, 2.0, "disk", z=z1 - z0 - 2, taper=0.9)
    zt = z1 + 0.02
    k.at(cx, cy, zt).box(w - 14, d - 16, 0.6, "disk", taper=0.4)
    k.at(cx - 4, cy + 4, zt + 0.63, 90).label("disk", 90 * 66 / 90, 90)
    for u in (-46, 46):
        for v in (-68, 0, 68):
            k.at(cx + u, cy + v, zt).tube([(2.0, -0.4), (1.8, 0.4), (0.4, 0.4)], "tin", "z", 10)
    k.at(cx, y1, z0)
    k.box(66, 1.0, 8, "black", x=8, y=0.2, z=3, floor=True)
    k.box(22, 1.0, 8, "white", x=-38, y=0.2, z=3, floor=True)
    # slide: two rails, a cross bar at the front with its finger grip
    zb = lay.TZ + 0.5
    for s in (-1, 1):
        k.at(cx + s * (w / 2 - 6), cy, zb).box(11, d - 1, z0 - zb - 0.1, "fanblk", floor=True)
        k.at(cx + s * (w / 2 + 1.2), cy, zb).box(2.0, d - 30, 22, "fanblk", floor=True)
        for v in (-40, 38):
            k.at(cx + s * (w / 2 + 2.2), cy + v, z0 + 6).tube(
                [(2.6, -0.2), (2.6, 0.8), (1.0, 1.0)] if s > 0 else [(1.0, -1.0), (2.6, -0.8), (2.6, 0.2)],
                "tin",
                "x",
                10,
            )
    k.at(cx, y0 - 1.6, zb).box(w, 2.6, 15, "fanblk", floor=True)
    k.at(cx, y0 - 4.6, zb + 10).box(30, 4, 2.4, "fanblk", floor=True)
    return [k.make("bits_disk", m["bits"])]


# --- cables -------------------------------------------------------------------


def strip(k, path, rect, per=5):
    """Flat cable: path = (middle, half width vector); round wires, both faces."""
    mid = smooth([q[0] for q in path], per)
    half = smooth([q[1] for q in path], per)
    u0, v0, u1, v1 = k.rects[rect][0]
    v = (v0 + v1) / 2
    k.at()
    rows = [(k._add([p - h, p + h]), i) for i, (p, h) in enumerate(zip(mid, half, strict=True))]
    for (a, i), (b, j) in zip(rows, rows[1:], strict=False):
        uv = [(u0, v), (u1, v), (u1, v), (u0, v)]
        k.poly([a, a + 1, b + 1, b], uv)
        k.poly([b, b + 1, a + 1, a], [uv[3], uv[2], uv[1], uv[0]])


def scsi_cable(m, uv, rects):
    """Round-wire ribbon, tied into bundles between its four plugs (hBn5U5xAd3Y 14m05s)."""
    k = kit(uv, rects)
    hx, hy, _, _ = lay.HEADER
    dx = (lay.DISK[0] + lay.DISK[1]) / 2 + 8
    dy, cy = lay.DISK[3], lay.CD[3]
    g = "ribbon"
    # external socket, back shell
    k.at(164.2, YS - 8.4, 74.6).box(44, 6.4, 10, "white", y=-3.2, floor=True)
    strip(
        k,
        [
            ((164, YS - 14.6, 80), (21, 0, 0)),
            ((160, 197, 78), (22, 0, 1)),
            ((136, 180, 70), (28, 6, 2)),
            ((dx + 2, 171, 66), (32, 0, 0)),
            ((dx, 163, 60), (32, 0, 0)),
        ],
        "grey",
    )
    k.at(dx, dy + 6.4, 46.4).box(70, 9.6, 12, "black", floor=True)
    strip(k, [((dx + 20, 162.5, 60), (14, 0, 2)), ((158, 162.5, 61), (4, 2, 3)), ((166, 157, 60), (3, 2, 4))], "grey")
    side = 170.8
    for q, r in (
        ([(157, 161, 60), (165, 156, 60), (side, 143, 62), (side, 120, 66)], 4.6),
        ([(side, 54, 66), (side, 34, 60), (side - 1, 6, 54), (165, -7, 51), (155, -10, 50)], 5.0),
    ):
        k.at()
        cable(k, q, r, g, 8, 6)
    for q in ((side, 138, 62.6), (side, 42, 63)):  # cable ties
        k.at(*q).tube([(5.8, -1.4), (5.8, 1.4)], "natural", "y", 12)
        k.box(4, 3, 3, "natural", x=-3, z=5)
    # loop over the wall to the main board
    zp = lay.ZB + 9.6
    for s in (-1, 1):
        strip(
            k,
            [
                ((side, hy + s * 24, 66), (0, 8, 0)),
                ((side - 1, hy + s * 22, 74), (0, 9, 0)),
                ((side - 1, hy + s * 16, 80), (0, 15.4, 0)),
            ],
            "grey",
        )
    strip(
        k,
        [
            ((side - 1, hy, 78), (0, 31, 0)),
            ((side + 1, hy, 83.4), (0, 31, 0)),
            ((hx - 4, hy, 84), (0, 31, 0)),
            ((hx, hy, 79), (0, 31, 0)),
            ((hx, hy, 60), (0, 31, 0)),
            ((hx, hy, zp + 9), (0, 31, 0)),
        ],
        "grey",
    )
    k.at(hx, hy, zp).box(6.4, 66, 11, "black", floor=True)
    # CD-ROM
    cx = (lay.CD[0] + lay.CD[1]) / 2 - 6
    strip(
        k,
        [
            ((156, -10, 50), (4, 3, 0)),
            ((144, -11, 52), (14, 3, 0)),
            ((cx + 6, -12, 56), (30, 2, 0)),
            ((cx, -14, 58), (32, 0, 0)),
        ],
        "grey",
    )
    k.at(cx, cy + 6.6, 41).box(68, 10, 15, "white", floor=True)
    return [k.make("bits_scsi", m["bits"])]


def power_cable(m, uv, rects):
    """Leads from the main board to the drives, in a black sleeve on the way to the disk."""
    k = kit(uv, rects)
    x, y, _, _ = lay.DRIVE_POWER
    zp = lay.ZB + 7.0
    k.at(x, y, zp).box(6.4, 16, 9, "black", floor=True)
    cd = (lay.CD[0] + lay.CD[1]) / 2 + 50
    cols = ("wyellow", "wblack", "wblack", "wred")
    for i, c in enumerate(cols):
        q = i - 1.5
        for s, end in (
            (-1, [(181 - i * 0.6, 8, 71), (cd + q * 4 + 2, -3, 63), (cd + q * 5, -10, 54), (cd + q * 5, -14, 47.6)]),
            (1, [(182, 16, 60 + i), (182, 5, 45 + i), (177, -4, 37 + i * 0.6)]),
        ):
            k.at()
            cable(
                k,
                [
                    (x + s * 1.6, y + q * 4, zp + 9),
                    (x + s * 1.6, y + q * 3.4, 50),
                    (x - 1, y - 2 + q * 2, 76),
                    (x - 8, y - 4 + q * 2, 85),
                    (181, 34 + q * 2, 84),
                    (174, 24 + q, 76),
                    *end,
                ],
                0.75,
                c,
                5,
                5,
            )
    k.at()
    cable(
        k,
        [
            (179, -2, 38.6),
            (170, -7, 36),
            (152, -8.5, 35.8),
            (108, -9, 36),
            (62, -8, 35.6),
            (51, 1, 35.6),
            (50.4, 40, 35.6),
            (50.4, 140, 36),
            (51, 155, 41),
            (57, 163, 46.6),
        ],
        2.2,
        "black",
        8,
        5,
    )
    dx = (lay.DISK[0] + lay.DISK[1]) / 2 - 38
    for i, c in enumerate(cols):
        k.at()
        cable(
            k,
            [
                (57, 163, 46 + i * 0.5),
                (dx - 14 + i * 5, 166, 50),
                (dx + (i - 1.5) * 5, 165, 52),
                (dx + (i - 1.5) * 5, lay.DISK[3] + 8, 51),
            ],
            0.75,
            c,
            5,
            4,
        )
    k.at(dx, lay.DISK[3] + 5, 47).box(21, 8, 7.6, "white", floor=True)
    k.at(cd, lay.CD[3] + 6, 43.6).box(21, 10, 7.6, "white", floor=True)
    # sound from the CD-ROM drive
    x, y, _, _ = lay.CD_SOUND
    k.at(x, y, lay.ZB + 6.4).box(3.4, 9, 7, "wred", floor=True)
    k.at()
    cable(
        k,
        [
            (x, y, lay.ZB + 13),
            (x, y - 4, 60),
            (x - 4, y - 12, 80),
            (x - 10, y - 20, 86.4),
            (178, 40, 85.6),
            (172.6, 24, 73),
            (164, 4, 64),
            (120, -4, 62),
            (76, -6, 58),
            (74, -9, 52),
            (74, -13.6, 48),
        ],
        0.9,
        "round",
        6,
        5,
    )
    k.at(lay.CD[0] + 22.4, lay.CD[3] + 5, 45.4).box(10, 8, 5, "black", floor=True)
    return [k.make("bits_power", m["bits"])]
