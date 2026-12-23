"""What else comes out of the 4000D: cooler and its fan, power supply, drive cage and trays, SSD brackets, cable guide and leads.
`d` is mm from the case's rear plane. Places on the right side are measured on Corsair's straight photo, 2.7 px a mm at the tray.
Sources: c4000d.sources.md, "Inside"."""

import math

import geo
import pipeline as pl

from machines import c4000d_in as shut
from machines import c4000d_layout as lay
from machines import c4000d_rear as rear
from machines.c4000d_case import B, F, S
from machines.c4000d_shop import X, bx, pic

SHEET = 88.5  # right face of the motherboard tray
CPU_Y, CPU_Z = B - 28 - lay.CPU[0], 435 - lay.CPU[1]


# --- processor cooler ---------------------------------------------------------------------------------------


def cooler(s, m):
    """45 fins on four heat pipes. Fins and pipe ends are the closed model's, traced from the photo of the built machine."""
    q = shut.fin_at
    pts = [q(p) for p in shut.FIN]
    x0, x1, n = -73.0, 10.0, 45
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        fin = geo.prism("fins", pts, "x", x, x + (0.8 if not i else 0.4), s.inside)
        out.append(s.dress(fin, "topfin" if not i else "alu", metal=i > 0))
    y, z = q((398, 340))
    out.append(
        geo.decal("tranq", 57.2, 23.9, (x0 - 0.05, y, z), (0, 0, -1), (0, -1, 0), m["decal"], s.arts["tranq"][0])
    )
    k = s.kit()
    order = ((2, 4), (0, 6), (1, 7), (3, 5))  # upper and lower end of each pipe, from the rear forwards
    for i, (a, b) in enumerate(order):
        (ya, za), (yb, zb) = q(shut.PIPES[a]), q(shut.PIPES[b])
        yc = CPU_Y + 10.5 - 7.0 * i
        ends = [(x0 - 2.4, ya, za), (x1 + 6, ya, za), (38, (ya * 2 + yc) / 3, za + 1), (58, (ya + 2 * yc) / 3, za - 5), (67.2, yc, za - 20), (67.4, yc, CPU_Z + 12), (67.4, yc, CPU_Z - 12), (67.2, yc, zb + 20),
                (58, (yb + 2 * yc) / 3, zb + 5), (38, (yb * 2 + yc) / 3, zb - 1), (x1 + 6, yb, zb), (x0 - 2.4, yb, zb)]  # fmt: skip
        k.at().lead(ends, 3.0, "copper", 8, 4)
        for yy, zz in ((ya, za), (yb, zb)):  # rounded tips
            k.at(x0 - 2.3, yy, zz, ry=-90).tube([(3.0, 0), (2.5, 1.0), (1.2, 1.7)], "copper", "z", 8)
    # base: aluminium block with fins of its own, the pipes' flattened sides level with its underside
    k.at()
    bx(k, 60, 69, CPU_Y - 20, CPU_Y + 20, CPU_Z - 19, CPU_Z + 19, "alu")
    for i in range(6):
        bx(k, 47, 60, CPU_Y - 20, CPU_Y + 20, CPU_Z - 17 + 6.4 * i, CPU_Z - 15.4 + 6.4 * i, "alu")
    bx(k, 69, 71.6, CPU_Y - 14, CPU_Y + 14, CPU_Z - 19, CPU_Z + 19, "copper")
    for e in (-1, 1):  # ears, and the mounting bars with their four screws in the board's holes
        bx(k, 67.4, 70.6, *sorted((CPU_Y + e * 14.2, CPU_Y + e * 30)), CPU_Z - 19, CPU_Z + 19, "alu")
        bx(k, 65.8, 67.4, *sorted((CPU_Y + e * 24, CPU_Y + e * 34)), CPU_Z - 41, CPU_Z + 41, "tin")
        for g in (-1, 1):
            k.at(CPU_Y * 0 + 67.2, CPU_Y + e * 29, CPU_Z + g * 13, ry=-90).tube(
                [(2.8, 0), (2.8, 3.4), (1.2, 3.8)], "tin", "z", 10
            )
            bx(
                k,
                65.8,
                67.4,
                *sorted((CPU_Y + e * 28, CPU_Y + e * 41)),
                *sorted((CPU_Z + g * 34, CPU_Z + g * 41)),
                "tin",
            )
            k.at(X - 0.2, CPU_Y + e * 37.5, CPU_Z + g * 37.5, ry=-90).tube(
                [(1.9, 0), (1.9, 12.8), (3.8, 12.8), (3.8, 16), (2, 16.6)], "tin", "z", 10
            )
    out.append(s.done(k, "cooler", True))
    return out


def fan_cpu(s, m):
    """120 mm fan of the cooler with its wire clips, and the sleeved lead that dives behind the memory to its socket."""
    x, z = -5.0, 337.0
    out = shut.fan(m, s.arts, x, z, B - 199, B - 174)
    x0 = -73.0
    q = shut.fin_at
    for a, b, c in (((512, 92), (553, 156), (606, 100)), ((498, 596), (545, 514), (612, 552))):
        (y0, z0), (y1, z1), (y2, z2) = q(a), q(b), q(c)
        out.append(
            geo.tube(
                "clip",
                [(x0 - 1.5, y0, z0), (x0 - 3, y1, z1), (x0 - 1.5, y2, z2), (x0 + 14, y2 + 1, z2)],
                0.6,
                m["steel"],
                5,
                3,
            )
        )
    k = s.kit()
    struts(k, s, x, z, B - 174.4, 1)
    out.append(s.done(k, "fan"))
    path = [(-10, 182, 396), (-8, 184, 420), (10, 199, 436), (50, 210, 438), (64, 203, 424), (67, 195, 412)]
    out.append(geo.tube("lead", [(a, B - d, c) for a, d, c in path], 1.9, m["black"], 6, 4))
    k = s.kit()
    bx(k, 66, 76.6, B - 198.4, B - 187.4, 404, 411, "plug")
    out.append(s.done(k, "plug"))
    return out


def struts(k, s, x, z, y, face):
    """Motor plate and its four arms on the far side of a 120 mm fan."""
    k.at(x, y, z, rx=-90 * face)
    k.ring([(21, -2.6), (21, 0), (20.5, 0.06)], "black", 24)
    k.coin(20.6, 0.06, "fanback", 24)
    for i in range(4):
        t = math.radians(45 + 90 * i + 14)
        k.at(x, y, z, rx=-90 * face).poly_bar((20 * math.cos(t), 20 * math.sin(t), -2.4), (58.6 * math.cos(t - 0.2), 58.6 * math.sin(t - 0.2), -2.4), 4.0, 2.2, "black")  # fmt: skip


# --- power supply -------------------------------------------------------------------------------------------

PX0, PX1, PY0, PY1, PZ0, PZ1 = -72.7, 77.3, B - 161.8, B - 1.8, 31.6, 117.0


def supply(s, m):
    """RM850: rear face as in the closed model, name bands on both long sides, modular sockets, 140 mm fan looking down."""
    body = geo.box("solid", (150, 160, PZ1 - PZ0), (2.3, (PY0 + PY1) / 2, PZ0), s.inside, 1.6, 1)
    geo.cut(body, [geo.cylinder("c", 67, PZ0 - 5, PZ0 + 22, "z", None, (2.3, (PY0 + PY1) / 2), 40)])
    geo.cut(body, [geo.box("c", (40, 26, 34), (rear.R(66, 0)[0], PY1, 77 - 17), None, 0)])
    h = PZ1 - PZ0
    faces = [("psuface", (0, -1, 0), (PX0, 0, PZ0), (150, 0, 0), (0, 0, h))]
    out = [s.dress(body, "psu", faces)]
    k = s.kit()
    mid = (PY0 + PY1) / 2
    pic(k, "psulabel", (PX1 + 0.06, mid, 75), (0, 1, 0), (0, 0, 1), 158, 41)
    pic(k, "psulabel", (PX0 - 0.06, mid, 75), (0, 1, 0), (0, 0, -1), 158, 41)
    pic(k, "psutype", (2.3, mid, PZ1 + 0.06), (0, -1, 0), (1, 0, 0), 104, 58)
    for row, sockets in enumerate(lay.SOCKETS):
        z = PZ1 - (21 if not row else 38) * h / 86
        for u, n in sockets:
            n = {2: 3, 3: 4, 4: 5, 8: 9}[n]
            w = n * 4.2 + 1.4
            x = PX0 + u + (6 if n > 4 else 5)
            bx(k, x - w / 2, x + w / 2, PY0 - 2.4, PY0 + 1, z - 4.9, z + 4.9, "plug")
            pic(k, "p6" if n == 3 else "p8" if n == 4 else "atx", (x, PY0 - 2.44, z), (1, 0, 0), (0, 0, 1), w, 9.8)
            bx(k, x - 2, x + 2, PY0 - 2.4, PY0 + 1, *((z + 4.9, z + 7.4) if not row else (z - 7.4, z - 4.9)), "plug")
    # fan: seven blades, hub, straight wire bars
    k.at(2.3, mid, PZ0 + 19, rx=180)
    k.ring([(21, 0), (21, 13), (19.3, 14.05)], "blade", 24)
    k.coin(19.4, 14.05, "psuhub", 24)
    for i in range(7):
        t = math.tau * i / 7
        rows = [
            [
                (r * math.cos(t + 0.10 * j + w), r * math.sin(t + 0.10 * j + w), g)
                for w, g in ((-0.36, 2.5), (0, 6.5), (0.36, 12))
            ]
            for j, r in enumerate((20.5, 36, 51, 65.5))
        ]
        n = [k._add(r) for r in rows]
        for a, b in zip(n, n[1:], strict=False):
            for c in (0, 1):
                k.poly([a + c, b + c, b + c + 1, a + c + 1], "blade")
                k.poly([a + c + 1, b + c + 1, b + c, a + c], "blade")
    for i in range(14):
        o = -58.5 + 9 * i
        half = math.sqrt(68**2 - o * o)
        k.at().wire([(2.3 + o, mid - half, PZ0 - 0.3), (2.3 + o, mid + half, PZ0 - 0.3)], 0.8, "psu", 5)
    for x in (-1, 1):
        for y in (-1, 1):
            for e, r in ((57, 3.4), (70, 2.2)):
                k.at(2.3 + x * e, mid + y * (62 if r > 3 else 72), PZ0, rx=180).tube(
                    [(r, 0), (r * 0.8, 0.8)], "screw", "z", 10
                )
    out.append(s.done(k, "supply"))
    made = rear.supply(m, s.arts)
    for ob in made:
        base = ob.name.split(".")[0]
        if base in ("scr", "x", "psub"):
            geo.bpy.data.objects.remove(ob)
        else:
            out.append(ob)
    return out


# --- drives -----------------------------------------------------------------------------------------------

CD0, CD1, CX0, CX1, CZ0, CZ1 = 227.0, 337.0, -52.0, 100.0, 31.0, 115.0


def box_xy(name, x0, x1, d0, d1, z0, z1, mat, r=0.0):
    return geo.box(name, (x1 - x0, d1 - d0, z1 - z0), ((x0 + x1) / 2, B - (d0 + d1) / 2, z0), mat, r, 1)


def cage(m):
    """Folded steel box, open to the right, slots in its walls, and the foot with its two knurled screws."""
    k = m["black"]
    out = []
    roof = box_xy("cage", CX0, CX1, CD0, CD1, CZ1 - 1, CZ1, k)
    geo.cut(roof, [box_xy("c", CX0 + 22, CX1 - 22, d, d + 7, CZ1 - 4, CZ1 + 3, None) for d in (CD0 + 14, CD1 - 21)])
    low = box_xy("cage", CX0, CX1, CD0, CD1, CZ0, CZ0 + 1, k)
    geo.cut(low, [box_xy("c", x, x + 40, CD0 + 26, CD1 - 26, CZ0 - 3, CZ0 + 4, None) for x in (-32, 34)])
    out += [roof, low, box_xy("cage", CX0, CX0 + 1, CD0, CD1, CZ0, CZ1, k)]
    for d in (CD0, CD1 - 1):
        wall = box_xy("cage", CX0, CX1, d, d + 1, CZ0, CZ1, k)
        holes = [box_xy("c", 12, 52, d - 3, d + 4, z, z + 9, None) for z in (68,)]
        holes += [
            box_xy("c", x, x + 60, d - 3, d + 4, z, z + 5, None)
            for x, z in ((-36, 103), (30, 103), (-36, 38), (30, 38))
        ]
        holes += [box_xy("c", x - 1.6, x + 1.6, d - 3, d + 4, z, z + 3.2, None) for x in (22, 42) for z in (56, 86)]
        geo.cut(wall, holes)
        out.append(wall)
    out.append(box_xy("cage", -40, 90, CD0 - 15, CD0 + 1, CZ0, CZ0 + 1.2, k, 0.2))
    for x in (-24, 74):
        ring = [
            (
                x + (4.6 if i % 2 else 4.1) * math.cos(math.tau * i / 28),
                B - CD0 + 7.5 + (4.6 if i % 2 else 4.1) * math.sin(math.tau * i / 28),
            )
            for i in range(28)
        ]
        out.append(geo.loft("knob", [geo.xy(ring, CZ0 + 3), geo.xy(ring, CZ0 + 11)], k))
        out.append(geo.cylinder("knob", 2.6, CZ0 + 1, CZ0 + 3.2, "z", k, (x, B - CD0 + 7.5), 10))
    return out


def tray(m, n):
    """3.5-inch tray of springy black plastic: a grid with six windows, side rails that end in finger grips."""
    k = m["black"]
    z = 41.0 + 38.0 * n
    d0, d1 = CD0 + 3.4, CD1 - 3.4
    grid = box_xy("tray", -46, 98, d0 + 2, d1 - 2, z, z + 2.2, k)
    holes = []
    for i in range(3):
        for d in (d0 + 11, (d0 + d1) / 2 + 5):
            holes.append(geo.prism("c", geo.rrect(36, 36.6, 3, 2, -18 + 46 * i, B - d - 18.3), "z", z - 3, z + 5, None))
    geo.cut(grid, holes)
    out = [grid]
    for e, d in ((-1, d0), (1, d1)):
        out.append(box_xy("tray", -48, 100, *sorted((d, d - e * 2.2)), z - 1, z + 20, k, 0.4))
        out.append(box_xy("tray", 99, 104, *sorted((d + e * 2.8, d - e * 3.4)), z - 2, z + 25, k, 0.8))
        out.append(box_xy("tray", 60, 92, *sorted((d + e * 0.0, d + e * 1.1)), z + 6, z + 13, k, 0.3))
        for x in (-30, 14, 76):
            out.append(geo.cylinder("tray", 4.2, z + 2, z + 3.4, "z", k, (x, B - d + e * 8), 10))
    return out


def ssd(s, m, n):
    """Steel frame for a 2.5-inch drive; its lugs sit in the tray, a knurled screw holds the tab. n = 0 is the rear one."""
    k = m["black"]
    d0 = 49.0 + 79.0 * n
    d1, z0, z1 = d0 + 76, 154.4, 256.2
    out_ = [
        (d0 + 3, z0),
        (d1 - 3, z0),
        (d1, z0 + 3),
        (d1, z1 - 4),
        (d1 - 4, z1),
        (d0 + 48, z1),
        (d0 + 45, z1 + 6),
        (d0 + 31, z1 + 6),
        (d0 + 28, z1),
        (d0 + 4, z1),
        (d0, z1 - 4),
        (d0, z0 + 3),
    ]
    x0 = SHEET + 0.5
    ob = geo.prism("ssd", [(B - d, z) for d, z in out_][::-1], "x", x0, x0 + 1.2, k)
    c = (d0 + d1) / 2
    ring = geo.rrect(48, 61.5, 4, 3, B - c, 203)
    geo.cut(ob, [geo.prism("c", ring, "x", x0 - 3, x0 + 5, None)])
    out = [ob]
    lip = [
        geo.yz(geo.rrect(48 + e, 61.5 + e, 4 + e / 2, 3, B - c, 203), x0 + h)
        for e, h in ((3, 1.2), (2, 2.4), (0, 2.4), (0, 0.4))
    ]
    out.append(geo.loft("ssd", lip, k, False, False))
    q = s.kit()
    for d in (d0 + 8, d1 - 8):
        for z in (z0 + 11, z1 - 16):  # dimples for the drive's screws
            q.at(x0 + 1.2, B - d, z, ry=90).tube([(5.4, 0), (4.4, 1.1), (2.4, 1.1), (2.0, 0.1, "ink")], "cage", "z", 14)
    y, z = B - (d0 + 38), z1 + 1.5
    pts = [
        (
            y + (4.4 if i % 2 else 4.0) * math.cos(math.tau * i / 28),
            z + (4.4 if i % 2 else 4.0) * math.sin(math.tau * i / 28),
        )
        for i in range(28)
    ]
    out.append(geo.loft("knob", [geo.yz(pts, x0 + 3.4), geo.yz(pts, x0 + 11)], k))
    q.at(x0 + 1.2, y, z, ry=90).tube([(4.7, 0), (4.7, 2.2)], "lime", "z", 18)
    q.at(x0 + 11, y, z, ry=90).tube([(2.4, 0), (2.4, 0.1)], "ink", "z", 8)
    out.append(s.done(q, "ssd"))
    return out


# --- cables -----------------------------------------------------------------------------------------------


def guide(s, m):
    """Plastic channel behind the tray with three straps, and the front panel's leads that run in it. Both stay in the case."""
    k = m["black"]
    out = [
        geo.prism(
            "guide",
            [
                (B - d, z)
                for d, z in (
                    (262, 127.8),
                    (290, 127.8),
                    (290, 398),
                    (283, 412),
                    (268, 425),
                    (258, 427),
                    (258, 396),
                    (262, 390),
                )
            ],
            "x",
            SHEET,
            SHEET + 2,
            k,
        )
    ]
    q = s.kit()
    for d in (263.0, 289.0):  # side walls, broken where the straps sit
        for z0, z1 in ((129, 156), (170, 206), (212, 226), (243, 300), (306, 342), (360, 386)):
            bx(q, SHEET, SHEET + 15, B - d - 1, B - d + 1, z0, z1, "ink")
    arc = [
        (289 - 26 * math.cos(math.radians(t)) - 5, 392 + 34 * math.sin(math.radians(t))) for t in (0, 25, 50, 75, 95)
    ]
    for (a, b), (c, e) in zip(arc, arc[1:], strict=False):
        n = q.at()._add([(SHEET, B - a, b), (SHEET, B - c, e), (SHEET + 15, B - c, e), (SHEET + 15, B - a, b)])
        q.poly([n, n + 1, n + 2, n + 3], "ink")
        q.poly([n + 3, n + 2, n + 1, n], "ink")
    for z in (413, 311.6, 199.5):
        bx(q, SHEET, SHEET + 2, B - 263, B - 249, z - 7, z + 7, "ink")
        q.at(SHEET + 2, B - 255.6, z, ry=90).tube([(3.8, 0), (3.8, 1.2), (2.2, 2.0)], "screw", "z", 12)
    for z in (350.4, 234.7, 163.0):
        d0, d1 = 246.5, 305.0
        bx(q, SHEET + 16, SHEET + 18.4, B - d1 + 11, B - d0, z - 9, z + 9, "strap")
        pic(q, "strap", (SHEET + 18.44, B - 277, z), (0, 1, 0), (0, 0, 1), 21, 18)
        for d in (261.4, 290.6):
            bx(q, SHEET, SHEET + 18, B - d - 0.7, B - d + 0.7, z - 9, z + 9, "strap")
    out.append(s.done(q, "guide"))
    # leads: out of the roof's socket block, over the bend, down the channel and away under the tray
    for i, (r, x, o, far) in enumerate(
        ((3.0, 96, 0, 204), (3.0, 100, 6, 198), (2.1, 95, 11, 210), (1.4, 102, 12, 192), (1.4, 99, 14, 196))
    ):
        d = 268 + o
        pts = [(60 + 5 * i, B - 392 + 3 * i, 452), (84, B - 372, 446 - i), (x - 2, B - 330 + 2 * i, 428 - 2 * i), (x, B - 290 - i, 404 - 4 * i), (x, B - d - 2, 372), (x, B - d, 300), (x, B - d, 200), (x, B - d + 2, 160),
               (x + 1, B - d + 20, 146), (x + 1, B - 226, 133 - i), (x, B - far - 8, 108 - 3 * i), (x - 8, B - far, 84 - 6 * i), (x - 26 - 4 * i, B - far, 60 - 3 * i)]  # fmt: skip
        out.append(geo.tube("lead", pts, r, k, 6, 4))
    q = s.kit()
    for i, (far, w, h) in enumerate(((204, 26, 12), (198, 10, 9), (210, 8, 12), (192, 6, 3), (196, 6, 3))):
        x, z = (96, 100, 95, 102, 99)[i] - 26 - 4 * i, 60 - 3 * i
        bx(q, x - w, x + 1, B - far - 3, B - far + 3, z - h / 2, z + h / 2, "plug")
    out.append(s.done(q, "plugs"))
    return out


def cable_atx(s, m):
    """24-pin lead: ten colours at the plug, then a sleeve that goes through the slot behind the cable cover. With it the front fan's lead."""
    out = []
    k = s.kit()
    bx(k, 57.4, 67.0, B - 266.6, B - 256.4, 294.6, 347.6, "plug")
    pic(k, "atx", (67.04, B - 261.5, 321), (0, 0, 1), (0, 1, 0), 51.8, 9.8)
    for i, col in enumerate(
        ("orange", "yellow", "red", "violet", "orange", "yellow", "blue", "sleeve", "orange", "red")
    ):
        z, b = 344 - i * 5.1, 5.8 - 2.9 * (i // 2)
        if i % 2:
            pts = [
                (60, 258.5, z),
                (55, 260, z),
                (52.5, 265, 0.5 * z + 0.5 * (303 + b)),
                (54.8, 272, 303 + b),
                (58.8, 280, 300 + b),
            ]
        else:
            pts = [
                (60, 265.5, z),
                (57, 266.6, z),
                (56.2, 268.8, 0.5 * z + 0.5 * (303 + b)),
                (58.8, 273, 303 + b),
                (62.6, 281, 300 + b),
            ]
        k.at().lead([(x, B - d, zz) for x, d, zz in pts], 1.25, col, 6, 4)
    # behind the tray it hangs straight down; its plug for the supply hangs free
    path = [
        (60.2, 276.5, 301),
        (65, 289, 293),
        (73, 303, 282),
        (88, 313, 270),
        (99, 317, 254),
        (102, 318, 232),
        (102, 318, 176),
    ]
    out.append(geo.tube("sleeve", [(x, B - d, z) for x, d, z in path], 7.0, m["black"], 11, 4))
    bx(k, 96.4, 107.4, B - 338.6, B - 300.6, 160, 177, "plug")
    pic(k, "atx", (101.9, B - 319.6, 159.96), (0, 1, 0), (1, 0, 0), 37, 9.8)
    path = [
        (64, 268, 391),
        (60, 279, 380),
        (63, 290, 345),
        (72, 303, 318),
        (94, 317, 306),
        (100, 327, 296),
        (100, 329, 262),
    ]
    out.append(geo.tube("lead", [(x, B - d, z) for x, d, z in path], 1.6, m["black"], 6, 4))
    bx(k, 60, 70.4, B - 271, B - 264, 386, 396.6, "plug")
    out.append(s.done(k, "atx"))
    return out


def cable_cpu(s, m):
    """8-pin lead of the processor, a flat band: over the board's upper edge, through the tray and down behind it."""
    k = s.kit()
    bx(k, 53.6, 67.0, B - 103.4, B - 85.4, 423.4, 431.8, "plug")
    pic(k, "p8", (67.04, B - 94.4, 427.6), (0, 1, 0), (0, 0, 1), 18.0, 8.4)
    y, z = (0, 1, 0), (0, 0.3, 1)
    path = [(55, 95, 427.6, y), (48.6, 97, 427.6, y), (45.6, 102, 428, y), (50, 109, 429.6, y), (62, 114, 432.6, y), (73, 116, 435.8, y), (82, 117, 436.4, y), (91, 118.5, 434, y), (98, 125, 430, (0, 0.7, 0.7)), (101.4, 140, 426.6, z),
            (101.4, 200, 426, z), (101.4, 226, 422, z), (101.4, 238, 411, (0, 0.8, 0.6)), (101.4, 240, 380, y), (101.4, 240, 196, y)]  # fmt: skip
    out = [
        geo.tube("lead", [(x, B - d + o * v[1], h + o * v[2]) for x, d, h, v in path], 1.4, m["black"], 6, 4)
        for o in (-2.8, 0, 2.8)
    ]
    bx(k, 96.4, 106.4, B - 249, B - 231, 182, 198, "plug")
    pic(k, "p8", (101.4, B - 240, 181.96), (0, 1, 0), (1, 0, 0), 18.2, 9.8)
    out.append(s.done(k, "plug"))
    return out


# --- what the case keeps ----------------------------------------------------------------------------------


def shield(s, m):
    """Steel shield with real openings in the closed model's picture."""
    x, z = rear.R(*rear.IO)
    y = B - rear.POCKET - 0.9
    ob = geo.box("shield", (44.4, 0.6, 158.4), (x, y - 0.3, z - 79.2), m["dec2"], 0)
    cuts = []
    n = {
        "usb2": (5.9, 13.4),
        "usb3": (5.9, 13.4),
        "btn": (6.6, 6.6),
        "hdmi": (6, 15.4),
        "dp": (6.2, 17.4),
        "opt": (10, 10),
        "rj": (15, 13.6),
    }
    for kind, h, c, _ in rear.RING:
        px, pz = rear.R(rear.BOARD + h, rear.IO[1] - 79.4 + c)
        if kind == "jack":
            cuts.append(geo.cylinder("c", 4.7, y - 4, y + 3, "y", None, (px, pz), 14))
        else:
            w, t = n[kind]
            cuts.append(geo.box("c", (w, 6, t), (px, y, pz - t / 2), None, 0))
    for c in cuts:  # neighbours touch: one at a time
        geo.cut(ob, [c])
    ob.data.materials.append(m["steel"])
    u0, v0, u1, v1 = s.arts["shield"][0]
    layer = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        p.material_index = 0 if p.normal.y > 0.9 else 1
        for i in p.loop_indices:
            co = ob.data.vertices[ob.data.loops[i].vertex_index].co
            layer[i].uv = (u0 + (u1 - u0) * (x + 22.2 - co.x) / 44.4, v0 + (v1 - v0) * (co.z - z + 79.2) / 158.4)
    return [ob]


def filter_frame(m):
    """Plastic frame round the front dust filter and its two cross bars. No photo shows the filter by itself: plain."""
    k, y = m["black"], F + 15.6
    out = [geo.box("frame", (7, 3, 432), (x, y, 27), k, 0.6, 1) for x in (-90.5, 90.5)]
    return out + [
        geo.box("frame", (174.4, 2.6, 7 if z in (27, 452) else 3), (0, y, z), k, 0.4, 1) for z in (27, 171, 315, 452)
    ]


def far_wall(m):
    """Inner side of the slot recess: the closed model has only its face towards the rear."""
    return [geo.box("rail", (0.8, rear.POCKET - 0.4, 306), (84.8, B - 0.3 - rear.POCKET / 2, 136), m["black"], 0)]


def lip(m):
    """Lower edge of the right side: 6 mm high between its corner plates, as in the straight photo, so that the supply can slide out."""
    k = m["black"]
    x0, x1 = 109.9, 112.9
    out = [geo.box("rail", (3, B - S - 2, 6), (111.4, (S + B) / 2, 30), k, 0.4, 1)]
    out += [geo.box("rail", (x1 - x0, 20, 20), (111.4, y, 30), k, 0.4, 1) for y in (S + 11, B - 11)]
    return out
