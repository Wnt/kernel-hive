"""A disk drive of the SAM Coupé taken apart: plastic shell, Citizen U0DC-09A mechanism and its controller card.

SCALED     photos of the drive from above, from below and with the mechanism open (retrohax.net; worldofsam.org, "Drive
           issues"), by the 101.6 mm width of a 3.5 inch drive; places in sam_layout.py.
ESTIMATE   heights inside the mechanism and the card; the inside and the underside of the shell.
Everything is drawn for a drive whose front has its left edge at x = `ox`; y = 0 is the front of the computer, z = 0 the desk.
"""

import math

import bits
import geo
from machines import sam_layout as lay
from machines.sam_case import cutbox
from machines.sam_open_board import grow, sheet

S = lay.S
CX, CY, CZ = 8.8, 13.0, 13.0  # corner of the chassis in the drive
SEAM, LOWEST, HIGHEST = 23.0, 11.0, 35.3
X0, X1, Y0, Y1 = 5.0, 121.5, 16.6, 181.2  # shell
CARD_TOP = 25.6


def D(ox, x, y):
    return ox + CX + x * S, CY + y * S


def shell(m, ox, upper):
    """Half of the plastic shell round the mechanism, open to the front and, for the connector, to the rear."""
    cx, cy, w, d = ox + (X0 + X1) / 2, (Y0 + Y1) / 2, X1 - X0, Y1 - Y0
    r = [0.6, 9.0, 9.0, 0.6]  # corners: front right, rear right, rear left, front left

    def lp(i, z):
        return geo.xy(geo.rrect(w - 2 * i, d - 2 * i, [max(0.4, q - i) for q in r], 4, cx, cy), z)

    if upper:
        ob = geo.loft(
            "shell", [lp(0, SEAM + 0.05), lp(0, HIGHEST - 1.2), lp(0.4, HIGHEST - 0.35), lp(1.2, HIGHEST)], m["case"]
        )
        inner = geo.loft("t", [lp(1.8, SEAM - 5), lp(1.8, HIGHEST - 1.8)], None)
    else:
        ob = geo.loft(
            "shell", [lp(1.2, LOWEST), lp(0.4, LOWEST + 0.35), lp(0, LOWEST + 1.2), lp(0, SEAM - 0.05)], m["case"]
        )
        inner = geo.loft("t", [lp(1.8, LOWEST + 1.6), lp(1.8, SEAM + 5)], None)
    geo.cut(ob, [inner], m["case"])
    geo.cut(ob, [cutbox(ox + X0 + 2, ox + X1 - 2, 10, Y0 + 3, LOWEST + 1.6, HIGHEST - 1.8)], m["case"])
    geo.cut(
        ob,
        [
            cutbox(
                D(ox, lay.CARD2[0], 0)[0] - 2,
                D(ox, lay.CARD2[1], 0)[0] + 2,
                Y1 - 4,
                Y1 + 5,
                LOWEST + 1.6,
                HIGHEST - 5.0,
            )
        ],
        m["case"],
    )
    out = [ob]
    if upper:
        geo.cut(ob, [cutbox(ox + 63 + i * 3.7, ox + 64.7 + i * 3.7, 152, 172, 30, 40) for i in range(14)], m["case"])
        out += rings(m, ox)
    else:
        geo.cut(
            ob, [geo.cylinder("t", 2.0, 5, 16, "z", None, D(ox, x, y), 12) for x, y in ((3.5, 92), (98, 92))], m["case"]
        )
        out += [
            geo.cylinder("post", 3.0, LOWEST + 1.6, CARD_TOP - 1.8, "z", m["case"], D(ox, x, y), 12)
            for x, y in ((34, 158), (97, 153))
        ]
    for s in (-1, 1):  # the clips that hold the halves together
        x = ox + (X0 if s < 0 else X1)
        for y in (46, 134) if upper else ():  # smooth bands from the upper half down over the joint
            out.append(geo.box("clip", (1.1, 13.4, 19.0), (x + s * 0.45, y, 15.4), m["case"], 0.45, 3))
    return out


def rings(m, ox):
    """The two faint outlines moulded into the lid."""
    out = []
    z = HIGHEST - 0.1

    def ring(pts):
        def off(q):
            n = len(pts)
            res = []
            for i, (x, y) in enumerate(pts):
                (a, b), (c, d) = pts[i - 1], pts[(i + 1) % n]
                ln = math.hypot(c - a, d - b)
                res.append((x + (d - b) / ln * q, y - (c - a) / ln * q))
            return res

        out.append(
            geo.loft(
                "rim",
                [geo.xy(pts, z), geo.xy(off(-0.15), z + 0.28), geo.xy(off(-0.75), z + 0.28), geo.xy(off(-0.9), z)],
                m["case"],
                False,
                False,
            )
        )

    ring(
        [(ox + 63 + 47 * math.cos(t), 84 + 47 * math.sin(t)) for t in (math.pi * i / 22 for i in range(23))]
        + [(ox + 16, 42), (ox + 110, 42)]
    )
    ring(geo.rrect(34, 11, 5.4, 4, ox + 63, 78))
    return out


def card(m, arts, ox, chip=True):
    """Controller card between the mechanism and the main board: (objects, objects of the disk controller chip)."""
    x0, x1, y0, y1 = lay.CARD2
    a, b = D(ox, x0, y0), D(ox, x1, y1)
    z = CARD_TOP
    ob = sheet(
        "ctl",
        [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])],
        z,
        1.6,
        m["boards"],
        arts["boards"],
        "ctl",
        "ctlback",
        (a[0], b[0], a[1], b[1]),
    )
    k, c = (bits.Kit(arts["in_uv"], arts["in"]) for _ in range(2))

    def at(x, y, rz=0.0, up=0.0, kit=k):
        return grow(kit.at(*D(ox, x, y), z + up, rz))

    at(*lay.FDC, -90)
    for s in (-1, 1):
        k.box(2.6, 36, 2.4, "socket", x=s * 7.62)
        k.box(12.6, 2.0, 2.0, "socket", y=s * 17)
    at(*lay.FDC, -90, 1.9, c).dip(28, 15.24, "FDC")
    for ref, x, y, _ in lay.LOGIC2:
        at(x, y, -90).dip(14, 7.62, ref)
    for i, (x, y, up) in enumerate(lay.AXIAL2):
        at(x, y, 90 * up).axial(6.3, 1.2, 10.4, "resistor", f"a{(0, 2, 2, 2)[i]}")
    at(33.6, 143, 90)
    k.m = k.m @ bits.Matrix.Translation((0, 0, 0.4))
    k.disc(8.0, 76, 2.2)
    # below the card: socket for the mechanism, plug for the main board, a lying capacitor
    x, y, n = lay.HEADER2
    at(x, y, 0, -1.6 * S - 8.0).box(n * 2.54 + 1, 5.2, 7.6, "black", floor=True)
    h = 9.0
    at(lay.PLUG2[0], 0, 0, -1.6 * S - h * S - 0.2)
    yy = lay.PLUG2[1]
    k.box(38.0, 7.0, 8.2, "cream", y=yy + 0.2, z=0.4, floor=True)
    k.box(38.0, 4.6, 5.6, "cream", y=yy + 5.0, z=1.6, floor=True)
    for s in (-1, 1):
        k.box(7.0, 5.6, 9.0, "cream", x=s * 22.0, y=yy - 1.0, floor=True)
    for i in range(16):
        u = (i - 7.5) * 2.54
        for q in (3.0, 5.54):
            k.box(1.2, 0.05, 1.2, "black", x=u, y=yy + 7.35, z=q)
        k.wire([(u, yy - 3.2, 2.8), (u, yy - 6.4, 2.8), (u, yy - 6.4, h + 1.0)], 0.32)
        k.wire([(u, yy - 3.2, 6.4), (u, yy - 3.8, 6.4), (u, yy - 3.8, h + 1.0)], 0.32)
    at(79, 137, 0, -1.6 * S - 3.4)
    k.tube([(2.6, -6), (3.1, -5.4), (3.1, 5.6), (2.7, 6, "captop")], "cap", "x", 12)
    return [ob, k.make("bits_card", m["bits"])], [c.make("bits_fdc", m["bits"])] if chip else [
        c.make("bits_fdc", m["bits"])
    ]


def top_plate(m, arts, ox):
    """Steel cover of the mechanism, folded down on its sides."""
    x0, y0 = D(ox, 0, 0)
    x1, y1 = D(ox, lay.DRIVE_W, 121)
    z = CZ + 18.4 * S
    out = [geo.box("cover", (x1 - x0, y1 - y0, 0.8), ((x0 + x1) / 2, (y0 + y1) / 2, z), m["tinplate"], 0.25, 1)]
    geo.cut(out[0], [geo.cylinder("t", 1.7, z - 2, z + 3, "z", None, D(ox, 13, 104), 14)], m["tinplate"])
    for s, x in ((1, x0), (-1, x1)):
        out.append(
            geo.box("lip", (0.8, y1 - y0 - 1, 8.0), (x + s * 0.4, (y0 + y1) / 2, z - 7.8), m["tinplate"], 0.2, 1)
        )
    for a, b, w in ((26, 107, 11), (41, 105, 10), (45, 105, 11)):  # louvres pressed into the sheet
        q = D(ox, a, b)
        out.append(geo.box("rib", (2.2, w, 0.5), (*q, z + 0.6), m["tinplate"], 0.22, 1))
    for x in (6, 79):
        q = D(ox, x + 8, 124.5)
        out.append(geo.box("tab", (17, 9, 0.8), (*q, z - 1.2), m["tinplate"], 0.25, 1))
    k = bits.Kit(arts["in_uv"], arts["in"])
    grow(k.at(*D(ox, 21, 13.5), z + 0.86, 180)).label("citizen", 20.0, 9.2)
    for x, y in ((4, 126), (98, 126)):
        k.at(*D(ox, x, y), z - 0.4).screw(2.6, 0, 1.4)
    return [*out, k.make("bits_cover", m["bits"])]


def chassis(m, ox):
    """The pressed steel floor of the mechanism with its cut-outs, and the side walls."""
    x0, y0 = D(ox, 0, 0)
    x1, y1 = D(ox, lay.DRIVE_W, lay.DRIVE_D)
    z = CZ
    c = 9 * S
    ob = geo.prism(
        "chassis",
        [
            (x0, y0),
            (x1, y0),
            (x1, y1 - 14),
            (x1 - 5, y1 - 0.7 * c),
            D(ox, 83, 124),
            D(ox, 69, 114.5),
            D(ox, 60, 114.5),
            D(ox, 57, 116.5),
            D(ox, 28, 118.5),
            D(ox, 27, 129),
            (x0, y1),
        ],
        "z",
        z,
        z + 1.0,
        m["plate2"],
    )

    def through(pts):
        return geo.prism("t", [D(ox, *q) for q in pts], "z", z - 3, z + 4, None)

    tools = [through(q) for q in lay.FLOOR_HOLES]
    tools += [geo.cylinder("t", r * S, z - 3, z + 4, "z", None, D(ox, x, y), 14) for x, y, r in lay.FLOOR_ROUND]
    tools.append(geo.cylinder("t", 6.2, z - 3, z + 4, "z", None, D(ox, *lay.SPINDLE), 20))
    geo.cut(ob, tools, m["plate2"])
    for pts, half in lay.FLOOR_SLITS:  # one at a time: they may touch each other
        geo.cut(ob, [through(strip(pts, half))], m["plate2"])
    for pts in lay.FLOOR_WIDE:
        geo.cut(ob, [through(pts)], m["plate2"])
    out = [ob]
    for s, x in ((1, x0), (-1, x1)):
        wall = geo.box("wall", (1.0, y1 - y0 - 4, 9.6), (x + s * 1.4, (y0 + y1) / 2 - 2, z + 0.5), m["steel"], 0, 1)
        geo.cut(
            wall, [cutbox(x - 5, x + 5, y0 + a, y0 + b, z + 3.0, z + 7.0) for a, b in ((24, 48), (62, 88))], m["steel"]
        )
        out.append(wall)
    return out


def flat(name, pts, z, th, mat, ox, holes=(), r=0.0):
    ob = geo.prism(name, [D(ox, *q) for q in pts], "z", z, z + th, mat, r, 1)
    if holes:
        tools = []
        for kind, x, y, a, b in holes:
            if kind == "o":
                pts2 = [
                    D(ox, x + a * math.cos(math.tau * i / 24), y + b * math.sin(math.tau * i / 24)) for i in range(24)
                ]
            else:
                pts2 = geo.rrect(2 * a * S, 2 * b * S, min(1.4, 0.8 * a), 2, *D(ox, x, y))
            tools.append(geo.prism("t", pts2, "z", z - 3, z + 5, None))
        geo.cut(ob, tools, mat)
    return ob


def strip(pts, half):
    """Outline of a bar of width 2*half along points."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        u, v = -(b[1] - a[1]) / ln * half, (b[0] - a[0]) / ln * half
        left.append((x + u, y + v))
        right.append((x - u, y - v))
    return right + left[::-1]


def ribbon(k, pts, half, col, across=(1, 0, 0)):
    """Flat flexible lead through points, seen from both sides."""
    a = bits.Vector(across) * half
    n = k._add(
        [
            q
            for p in pts
            for q in (
                bits.Vector(p) - a,
                bits.Vector(p) + a,
                bits.Vector(p) + a - bits.Vector((0, 0, 0.12)),
                bits.Vector(p) - a - bits.Vector((0, 0, 0.12)),
            )
        ]
    )
    for i in range(len(pts) - 1):
        b = n + 4 * i
        k.poly([b, b + 1, b + 5, b + 4], col)
        k.poly([b + 2, b + 3, b + 7, b + 6], col)


def mechanism(m, arts, ox):
    out = chassis(m, ox)
    steel = m["steel"]
    top = CZ + 13.6 * S
    w, d = lay.DRIVE_W * S, lay.DRIVE_D * S
    edge = [
        (2.5, 1.5),
        (99, 1.5),
        (99, 128),
        (78.5, 128),
        (78.5, 122.2),
        (65.2, 122.2),
        (65.2, 118),
        (38, 118),
        (38, 127),
        (2.5, 127),
    ]
    out.append(sheet("smd", [D(ox, *q) for q in edge], CZ + 5.6, 1.2, m["boards"], arts["boards"], "smd", "smd", (ox + CX, ox + CX + w, CY, CY + d)))  # fmt: skip
    plate = [(3, 3), (98.4, 3), (98.4, 91), (95, 90), (88, 85.5), (82, 86), (78.5, 91), (63.6, 91), (63.6, 57), (60, 52.4), (38, 52.4), (35, 55.4), (35, 60), (3, 60)]  # fmt: skip
    ob = flat("slider", plate, top, 0.9, m["plate2"], ox, lay.PLATE_HOLES)
    for q in lay.PLATE_SLOTS:
        geo.cut(ob, [geo.prism("t", [D(ox, *p) for p in q], "z", top - 3, top + 5, None)], m["plate2"])
    out.append(ob)
    lever = [(83, 71.5), (74.6, 47), (61, 41), (40, 47)]
    out.append(flat("lever", strip(lever, 3.0), top + 1.5, 0.8, m["lever"], ox))
    out.append(flat("lever", strip([(84, 71), (80.6, 80), (73.4, 89)], 0.9), top + 1.2, 2.0, m["lever"], ox))
    # bracket of the motor: its arm runs along the rear edge, behind the stepper, to a screw in the corner
    gantry = [(-0.4, 126.6), (1.0, 124.6), (13, 124.5), (20.5, 119.4), (55, 119), (61, 117.4), (66, 113), (70.4, 107), (71, 101), (73, 97), (85, 96), (87, 94), (101.4, 94),
              (101.4, 128), (82, 128.4), (76, 126.4), (69.5, 122.4), (24.5, 122.4), (20.5, 124.8), (15.5, 129), (1.6, 130.4), (-0.2, 129)]  # fmt: skip
    out.append(flat("gantry", gantry, top + 1.2, 1.0, m["lever"], ox, [("o", *lay.MOTOR, 7.9, 7.9)], 0.3))
    out.append(flat("bracket", [(0.4, 60), (7.6, 60), (7.6, 94), (3, 96), (0.4, 94)], top + 0.6, 1.2, steel, ox, r=0.3))
    k = bits.Kit(arts["in_uv"], arts["in"])

    def at(x, y, z=0.0, rz=0.0):
        return grow(k.at(*D(ox, x, y), CZ, rz) if not z else k.at(*D(ox, x, y), CZ + z * S, rz))

    # flywheel, belt and idler
    at(*lay.SPINDLE)
    r = lay.FLYWHEEL
    k.tube(
        [
            (r - 0.6, 7.4),
            (r, 7.8),
            (r, 11.4),
            (r - 0.8, 11.8, "wheel"),
            (r - 5, 11.8, "wheel"),
            (r - 5.5, 11.4, "wheel"),
            (4.2, 11.4, "brass"),
            (4.0, 12.2, "brass"),
            (2.6, 12.4, "steel"),
            (1.2, 12.9),
        ],
        "wheel",
        "z",
        40,
    )
    k.tube([(r + 0.55, 8.4), (r + 0.55, 10.8)], "belt", "z", 40)
    k.tube([(5.4, -0.6), (7.0, -0.6), (7.4, 0.2)], "steel", "z", 24)
    k.tube([(5.4, -0.7), (5.4, 7.4)], "copper", "z", 20)
    k.tube([(2.8, -0.95), (3.3, -0.8), (3.3, 0)], "steeldark", "z", 16)
    mx, my = lay.MOTOR
    ix, iy = lay.IDLER
    for p, q in (
        ((50.8 + 16.6, 43 - 6.8), (mx + 2.4, my)),
        ((mx - 2.4, my), (ix + 3.7, iy)),
        ((ix, iy - 3.7), (50.8 + 3, 43 + 17.5)),
    ):
        ln, an = math.dist(p, q), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, an).box(ln, 0.7, 2.4, "belt", z=8.4)
    at(ix, iy).tube([(3.6, 5.6), (3.6, 11.4), (3.2, 11.8), (1.4, 11.8, "steeldark"), (1.4, 12.2)], "steel", "z", 16)
    k.at(*D(ox, *lay.PIVOT), top + 2.3).tube(
        [(4.3, 0), (4.3, 0.5), (2.6, 0.5, "steeldark"), (2.6, 1.2, "steeldark"), (1.2, 1.3, "steel")], "steel", "z", 18
    )
    # motors
    at(mx, my).tube(
        [
            (10.0, 4.6),
            (10.4, 5.2),
            (10.4, 13.4),
            (8.4, 14.2),
            (7.5, 14.2, "copper"),
            (7.3, 15.8, "copper"),
            (3.0, 15.6, "black"),
            (2.6, 16.4, "steel"),
            (1.0, 16.6),
        ],
        "steeldark",
        "z",
        28,
    )
    for x, y, r in ((88.5, 123.6, 2.0), (84.0, 100.2, 2.0), (98.8, 125.4, 1.8), (2.6, 127.4, 1.8)):
        k.at(*D(ox, x, y), top + 2.2).screw(r, 0, 0.9)
    at(*lay.STEPPER).tube(
        [
            (8.4, 3.0),
            (9.0, 3.6),
            (9.0, 15.4),
            (8.4, 16.2),
            (4.8, 16.2, "brass"),
            (4.6, 16.7, "brass"),
            (1.3, 16.7, "black"),
            (1.1, 16.4),
        ],
        "steel",
        "z",
        28,
    )
    at(*lay.STEPPER).box(25, 15, 0.9, "steel", z=6.2, floor=True)
    for x, y in ((8.4, 101.4), (29.6, 116)):
        at(x, y, 7.1).screw(1.9, 0, 1.3)
    # head carriage with its shield, spring and rails
    carriage = [
        (8, 60),
        (22, 60),
        (37, 65),
        (38, 70.5),
        (43.4, 70.5),
        (43.4, 91),
        (37, 93.5),
        (36, 96),
        (11, 96.6),
        (8, 94),
    ]
    body = [(D(ox, *q)[0], D(ox, *q)[1]) for q in carriage]
    k.at()
    n = k._add([(x, y, z) for z in (CZ + 8.6 * S, CZ + 14.6 * S) for x, y in body])
    g = len(body)
    for i in range(g):
        j = (i + 1) % g
        k.poly([n + i, n + j, n + g + j, n + g + i], "black")
    k.poly([n + g + i for i in range(g)], "black")
    k.poly([n + i for i in reversed(range(g))], "black")
    for x, y, u, v in ((29.4, 78, 5.4, 6.4), (12.6, 78, 14, 24)):
        at(x, y).box(u, v, 0.06, "steel", z=14.6)
    for y in (73.7, 78, 82.4, 87):
        at(38.4, y).box(7.4, 1.8, 0.06, "socket", z=14.6)
    for x, y in ((23.4, 70), (27.8, 70), (23.4, 86), (27.8, 86), (24.4, 78)):
        at(x, y).tube([(1.8, 14.6), (1.8, 15.0), (1.0, 15.0, "black"), (1.0, 14.8, "black")], "steel", "z", 12)
    hx, hy = lay.HEAD
    at(hx, hy).box(18.6, 20.6, 6.6, "steel", z=9.6, taper=0.5, floor=True)
    at(hx + 1.4, hy + 12.6).box(6.6, 6.4, 3.2, "black", z=11.0, taper=0.2)
    at(24.4, 78)
    k.wire([(0, 0, 15.4), (-5, 0.6, 15.8), (-10, 3.4, 16.2), (-16, 3.2, 17.4)], 0.4, "steel")
    springs = [
        ((7.6, 71), (7.6, 84), 1.9),
        ((75.5, 43), (83.4, 18.5), 1.4),
        ((3.0, 35), (3.0, 4), 1.4),
        ((98.6, 40), (98.6, 11), 1.2),
    ]
    for (xa, ya), (xb, yb), r in springs:
        ln, an = math.dist((xa, ya), (xb, yb)), math.degrees(math.atan2(yb - ya, xb - xa))
        at((xa + xb) / 2, (ya + yb) / 2, 0, an)
        turns = max(6, int(ln / 1.5))
        prof = []
        for i in range(turns):
            u = -ln * 0.4 + ln * 0.8 * i / turns
            prof += [(r * 0.74, u), (r, u + ln * 0.4 / turns)]
        k.m = k.m @ bits.Matrix.Translation((0, 0, 16.4))
        k.tube([*prof, (r * 0.74, ln * 0.4)], "steel", "x", 6)
        k.wire([(-ln / 2, 0, 0), (ln / 2, 0, 0)], 0.35, "steel")
    at(26, 97, 9.6).tube([(1.6, -10), (1.6, 14)], "steel", "y", 10)  # rail of the carriage
    # flexible leads
    z = CZ
    k.at()

    def line(pts):
        return [(*D(ox, x, y), z + h * S) for x, y, h in pts]

    # two leads come out under the head's shield, loop back over themselves at the rear and stand in the two upright sockets
    ribbon(
        k,
        line(
            [
                (52, 92, 12.4),
                (52, 104, 12.6),
                (52, 112, 12.2),
                (52, 115.6, 10.8),
                (52, 116.4, 9.2),
                (52, 114.4, 7.4),
                (52, 108.4, 6.4),
                (52, 105, 6.3),
            ]
        ),
        2.6,
        "flex",
    )
    ribbon(k, line([(58.4, 92, 9.8), (58.0, 97, 9.0), (57.6, 104, 6.4)]), 2.2, "flex")
    k.at()
    for y, x0 in ((106.0, 49.6), (101.4, 55.6)):  # the stiff ends, bent up and over into the sockets
        ribbon(
            k,
            line([(x0, y, 6.4), (57.6, y, 6.7), (58.6, y, 9.6), (59.8, y, 13.0), (62.0, y, 13.6), (64.0, y, 12.2)]),
            2.3,
            "flex",
            (0, 1, 0),
        )
    for x, y, a, b in lay.SOCKETS2:
        rear = y > 115
        at(x, y, 5.5).box(2 * a, 2 * b, 6.4, "socketorange", z=0.1, taper=0.15)
        for i in range(5):
            k.box(0.9, 2 * b - 1.3, 0.06, "black", x=(i - 2) * 1.8, z=6.5)
            k.box(0.5, 0.06, 4.0, "pin", x=(i - 2) * 1.8, y=-b if not rear else b, z=1.4)
    k.at()
    ribbon(
        k,
        line([(17, 119.6, 8.0), (12.6, 121.4, 10.4), (9.6, 121.6, 13.0), (7.6, 121.2, 13.2), (7.2, 121.2, 11.8)]),
        1.8,
        "flex",
        (0, 1, 0),
    )
    # what stands on the small board
    for x, y in lay.CANS2:
        at(x, y, 5.5).can(5.0, 5.8, "captop")
    at(32.5, 99.5, 5.5).tube([(2.1, 0), (2.1, 1.2), (1.0, 1.3, "steeldark")], "silver", "z", 12)
    at(31, 108.6, 5.5).box(8.0, 4.6, 5.6, "black", taper=0.4)
    at(84.6, 125.4, 5.5).box(8.8, 4.0, 1.7, "chip", z=0.15, taper=0.2)
    for i in range(8):
        for q in (-1, 1):
            k.box(0.45, 1.3, 0.5, "pin", x=(i - 3.5) * 1.1, y=q * 2.5)
    for x, y, u, v in ((57, 6.4, 11, 4.4), (42, 6.4, 11, 4.4)):
        at(x, y, 5.5).box(u, v, 1.8, "chip", z=0.1, taper=0.2)
        for i in range(7):
            k.box(0.45, 1.2, 0.5, "pin", x=(i - 3) * 1.27, y=-v / 2 - 0.3)
    for x, y in ((84, 69), (84, 78), (76, 104), (41, 113.5), (76, 121)):
        at(x, y, 5.5).box(4, 4, 2.8, "smdr", taper=0.2)
    at(15, 4.4, 5.5).box(4.0, 3.4, 3.2, "ledamber", taper=0.5)
    at(9.4, 12, 5.5).box(4.4, 8, 5.4, "black", taper=0.3)
    at(92, 30, 5.5).box(4.6, 5, 5.0, "black", taper=0.3)
    at(93 * 1.0 - 12.4, 1.6, 0).box(12.0, 8.0, 3.4, "ejectblue", z=6.4, taper=0.3)
    x, y, n = lay.HEADER2
    at(x, y - 9).box(n * 2.54 + 4, 5.4, 6.4, "black", z=6.6, taper=0.1)
    for i in range(n):
        for h in (8.2, 10.7):
            k.box(0.64, 6.0, 0.64, "gold", x=(i - 6) * 2.54, y=5.4, z=h - 1.0, floor=True)
    # underside: bar code label, rivets, screw bushes
    grow(k.at(*D(ox, 50.8, 21), CZ - 0.06, 180, 180)).label("barcode", 47.0, 8.0)
    for x, y in lay.RIVETS:
        k.at(*D(ox, x, y), CZ, 0, 180).tube(
            [(3.4, 0.0), (3.2, 0.3), (1.5, 0.3, "zincbolt"), (1.4, 0.7, "zincbolt")], "steel", "z", 14
        )
    for x, y in ((3.8, 30), (97.8, 30), (3.8, 92), (97.8, 92)):
        k.at(*D(ox, x, y), CZ, 0, 180).tube(
            [(3.6, 0.0), (3.4, 0.9), (1.6, 0.9, "black"), (1.6, 0.5, "black")], "steel", "z", 14
        )
    return [*out, k.make("bits_mech", m["bits"])]


def filler(m, ox):
    """In the drive that stays closed: the mechanism as a plain steel box behind the disk door."""
    x0, y0 = D(ox, 0, 0)
    x1, y1 = D(ox, lay.DRIVE_W, 121)
    return [geo.box("mechbox", (x1 - x0, y1 - y0, 19.0), ((x0 + x1) / 2, (y0 + y1) / 2, CZ), m["steel"], 0.4, 1)]
