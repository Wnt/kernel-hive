"""Back of the VIP7801: black panel with slots and raised name, power module, tray with switches and sockets, mains cord.

After the VIP 7814, the sister model whose back has been photographed. Seen from behind, +x is on the left of the picture.
"""

import math

import geo
from machines.vip7801 import art as vip7801_art
from machines.vip7801.case import arc_corner, FOOT, inset
from parts import mark, wide

LEFT = (-1, 0, 0)
FACE = ((440.0, 213.6), (450.5, 66.7))  # the panel's face, (y, z) at the top and the bottom
LEAN = math.degrees(math.atan((FACE[1][0] - FACE[0][0]) / (FACE[0][1] - FACE[1][1])))
TRAY = 436.0  # y of the plate with the sockets
JZ = 29.2
J1, J2, J3 = -21.6, -74.4, -127.3
SWITCH = (118.2, 180.8, 149.5, 194.5)
INLET = (117.6, 179.6, 89.3, 134.0)
CX, CZ = 152.5, 118.0  # middle of the mains inlet


def face_y(z):
    (y0, z0), (y1, z1) = FACE
    return y0 + (y1 - y0) * (z - z0) / (z1 - z0)


def on(x, z, out=0.0):
    return geo.Vector((x, face_y(z) + out, z))


def patch(pts, out):
    """(x, z) points laid on the leaning face."""
    return [on(x, z, out) for x, z in pts]


def rect(x0, x1, z0, z1, r, seg=3, d=0.0):
    return geo.rrect(x1 - x0 - 2 * d, z1 - z0 - 2 * d, max(r - d, 0.2), seg, (x0 + x1) / 2, (z0 + z1) / 2)


def groove(x0, x1, z0, z1, r, w=0.7, deep=0.8):
    a, b = rect(x0, x1, z0, z1, r), rect(x0, x1, z0, z1, r, d=w)
    return geo.loft("s", [patch(a, 1), patch(b, 1), patch(b, -deep), patch(a, -deep)], None, closed=True)


def panel(m):
    """The upper black panel: chamfered top edge, underside returning to the tray, hollow."""
    c = m["rear"]
    out = [
        (425, 219.5),
        (430.8, 219.5),
        (433.8, 218.7),
        FACE[0],
        FACE[1],
        (449.9, 65.2),
        (448.6, 64.8),
        (TRAY - 2, 64.8),
    ]
    inn = [(TRAY - 2, 67.8), (446.5, 67.8), (436.6, 211.5), (430, 215.6), (425, 215.6)]
    prof = out + inn

    def side(x_of):
        return [geo.Vector((x_of(z), y, z)) for y, z in prof]

    ob = geo.loft("panel", [side(lambda z, s=s: s * (202.8 - (z - 66) * 0.048)) for s in (1, -1)], c)
    cuts = [
        geo.prism("s", geo.rrect(2.7, 76, 1.2, 2, 82.4 - i * 9.81, 151.5 + 38), "y", 425, 470, None) for i in range(27)
    ]
    geo.cut(ob, cuts, c)
    for box in (SWITCH, INLET):
        geo.cut(ob, [geo.prism("s", rect(*box, 5, 4), "y", 420, 480, None)], c)
    for g in ((101.8, 188.5, 76, 204.5, 4), (-173.7, 82.6, 81, 142.5, 4), (-166.4, 76.5, 88.2, 137.1, 1.5)):
        geo.cut(ob, [groove(*g)], c)
    for s in (-1, 1):
        geo.cut(ob, [geo.cylinder("s", 4.6, 430, 470, "y", None, (s * 184, 210.0), 18)], c)
    parts = [ob, geo.box("rib", (264, 2.0, 3.2), (-45, 437.2, 182), c, 0)]
    for s in (-1, 1):
        parts.append(geo.cylinder("well", 4.6, 434.0, 434.6, "y", m["void"], (s * 184, 210), 18))
        parts.append(geo.cylinder("screw", 3.4, 434.4, 436.6, "y", m["cord"], (s * 184, 210), 16, 0.6))
    # the quarter-turn screw that holds the power module
    y = face_y(142.7)
    parts.append(geo.cylinder("quarter", 6.6, y - 2, y + 0.8, "y", c, (112.3, 142.7), 24, 0.6))
    parts.append(geo.box("quarterslot", (10.5, 0.3, 1.6), (112.3, y + 0.72, 141.9), m["void"], 0))
    return parts


def name(m):
    """Honeywell in raised letters, 234 mm wide."""
    k = 233.6 / vip7801_art.WORD_W
    parts = []
    for letter in vip7801_art.WORD:
        ob = None
        for i, pts in enumerate(letter):

            def lp(d, h, pts=pts):
                return patch(
                    [(71.6 - x * k, 100.9 + y * k * vip7801_art.TALL) for x, y in (inset(pts, d) if d else pts)], h
                )

            if i == 0:
                ob = geo.loft("letter", [lp(-0.8, -0.4), lp(-0.5, 0.4), lp(0, 1.8)], m["rear"])
                geo.shade(ob, math.radians(38))
            else:
                geo.cut(ob, [geo.loft("s", [lp(0, -3), lp(0, 6)], None)], m["rear"])
        parts.append(ob)
    return parts


def funnel(m, box, inner, deep):
    """Walls rolled over from an opening in the face down to a plate `deep` behind it."""
    a, b = rect(*box, 5, 4), rect(*inner, 2, 4)

    def way(t):
        return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b, strict=True)]

    roll = [patch(way(t), -0.5 - (deep - 0.5) * d) for t, d in ((0.22, 0.03), (0.44, 0.12), (0.64, 0.29), (0.82, 0.56), (0.94, 0.84))]
    return geo.loft("funnel", [patch(rect(*box, 5, 4, -0.2), -0.6), patch(a, -0.5), *roll, patch(b, -deep), patch(rect(*inner, 2, 4, -1.5), -deep - 1), patch(rect(*box, 5, 4, -1.5), -4)],
                    m["rear"], closed=True)  # fmt: skip


def power(m, arts):
    """Rocker switch and mains inlet behind their two sunk openings."""
    sw, il = (122.2, 173.4, 157.0, 191.6), (121.8, 172.8, 97.4, 130.8)
    parts = [funnel(m, SWITCH, sw, 9), funnel(m, INLET, il, 9)]
    yb = face_y(174) - 9.5
    parts.append(geo.box("swplate", (54, 1.5, 38), (147.8, yb - 0.7, 155.5), m["cord"], 0))
    # rocker, pressed in at the top (on)
    prof = [
        (yb - 1, 190.4),
        (yb + 3.4, 190.4),
        (yb + 2.6, 184.5),
        (yb + 2.7, 179.5),
        (yb + 3.8, 175.0),
        (yb + 6.2, 170.8),
        (yb + 8.4, 167.6),
        (yb + 9.2, 165.0),
        (yb + 8.6, 163.2),
        (yb + 7.0, 162.6),
        (yb - 1, 162.6),
    ]
    parts.append(geo.prism("rocker", prof, "x", 137.6, 171.0, m["red"], 0.7, 2))
    yy = yb + 0.12
    parts += [
        mark(m, arts, "on", 5.8, (130.2, yy, 187.2), LEFT),
        mark(m, arts, "power", 3.3, (129.6, yy, 170.4), LEFT),
        mark(m, arts, "off", 5.4, (129.8, yy, 163.4), LEFT),
    ]
    parts.append(geo.cylinder("lamphole", 2.2, yb, yb + 0.1, "y", m["void"], (129.0, 177.2), 14))
    parts.append(geo.cylinder("lampsupply", 1.6, yb + 0.05, yb + 0.25, "y", m["greenoff"], (129.0, 177.2), 12))
    # inlet, turned a quarter so that its long side stands upright
    yb = face_y(114) - 9.5
    plate = geo.box("inplate", (54, 1.5, 38), (147.3, yb - 0.7, 95.5), m["cord"], 0)
    hole = [
        (CX - 9.9, CZ - 11.9 + 5),
        (CX - 5, CZ - 11.9),
        (CX + 9.9, CZ - 11.9),
        (CX + 9.9, CZ + 11.9),
        (CX - 5, CZ + 11.9),
        (CX - 9.9, CZ + 6.9),
    ]
    geo.cut(plate, [geo.prism("s", hole, "y", yb - 6, yb + 6, None)], m["cord"])
    parts.append(plate)
    parts.append(
        geo.loft(
            "incup",
            [
                geo.xz(q, y)
                for q, y in ((hole, yb), (hole, yb - 14), (inset(hole, -1.5), yb - 14), (inset(hole, -1.5), yb))
            ],
            m["void"],
            closed=True,
        )
    )
    parts.append(geo.box("inback", (22, 1, 26), (CX, yb - 14, CZ - 13), m["void"], 0))
    for x, z in ((CX - 4.5, CZ), (CX + 4, CZ - 7), (CX + 4, CZ + 7)):
        parts.append(geo.box("pin", (4.0, 9, 2.0), (x, yb - 9.5, z - 1), m["steel"], 0.4, 1))
    parts.append(mark(m, arts, "volt", 3.3, (132.0, yb + 0.12, 103.6), LEFT))
    bail = [(171.0, 127.5), (170.0, 100.4), (124.6, 100.4), (123.6, 127.5)]
    parts.append(geo.tube("bail", [(x, yb + 2.0, z) for x, z in (bail[0], (170.6, 112), (169.4, 101.6), (165, 99.4), (147, 99.4), (129.6, 99.4), (125.2, 101.6), (124, 112), bail[3])],
                          0.9, m["steel"], 6, 3))  # fmt: skip
    return parts


# --- tray ------------------------------------------------------------------------------------------------


def dee(x, y, z, w, h, r=2.0):
    """D outline, the long side up."""
    t = h / 2 * math.tan(math.radians(10))
    q = [(-w / 2 - t, h / 2), (-w / 2 + t, -h / 2), (w / 2 - t, -h / 2), (w / 2 + t, h / 2)]
    out = []
    for i, p in enumerate(q):
        out += arc_corner(q[i - 1], p, q[(i + 1) % 4], r, 3)
    return [geo.Vector((x + a, y, z + b)) for a, b in out]


def dsub(m, arts, x, w, screws, face):
    """D socket: black shell between two bright ears with jackscrews. w = width of the shell."""
    y, c = TRAY, m["cord"]
    parts = []
    for s in (-1, 1):
        ear = geo.box(
            "ear",
            (screws / 2 - w / 2 + 5.6, 1.6, 11.6),
            (x + s * (screws / 4 + w / 4 + 1.6), y + 0.7, JZ - 5.8),
            m["steel"],
            0.6,
            1,
        )
        parts += [ear, geo.cylinder("post", 2.9, y + 1.2, y + 6.2, "y", m["steel"], (x + s * screws / 2, JZ), 6, 0.3)]
        parts.append(geo.cylinder("posthole", 1.5, y + 6.1, y + 6.3, "y", m["void"], (x + s * screws / 2, JZ), 10))
    parts.append(geo.loft("dshell", [dee(x, y - 0.2, JZ, w + 2, 11.2), dee(x, y + 0.9, JZ, w + 2, 11.2), dee(x, y + 1.3, JZ, w, 9.4), dee(x, y + 5.8, JZ, w - 0.3, 9.1),
                                     dee(x, y + 6.0, JZ, w - 0.7, 8.7), dee(x, y + 6.0, JZ, w - 1.4, 8.0), dee(x, y + 3, JZ, w - 1.4, 8.0)], c))  # fmt: skip
    if face:
        n, count = face
        parts.append(wide(m, arts, n, ((count + 1) // 2) * 2.77 + 2.6, (x, y + 3.1, JZ), LEFT))
    return parts


def tray(m, arts):
    """The low plate below the overhanging panel: fine frame, slide switch, lamp hole, three DIP blocks, three sockets."""
    c = m["rear"]
    y = TRAY
    out = [geo.prism("trayplate", [(-205.5, -2.5), (205.5, -2.5), (205.5, 68.5), (-205.5, 68.5)], "y", y - 2.5, y, c)]
    for s in (-1, 1):  # cheeks with their latches, and the sill
        out.append(geo.box("cheek", (16.8, 6.5, 66), (s * 197.1, y + 2.6, -2.0), c, 0.8, 1))
        out.append(geo.box("latch", (9.0, 5.0, 3.0), (s * 184.6, y + 2.0, 20.0), c, 0.6, 1))
    out.append(geo.box("sill", (378, 6.0, 6.0), (0, y + 2.4, -2.5), c, 0.8, 1))
    out.append(geo.box("sillnotch", (12, 0.3, 2.2), (0.8, y + 5.35, 0.4), m["void"], 0))
    a, b = (geo.rrect(348 - 2 * d, 40 - 2 * d, 2, 2, 0.7, 34) for d in (0, 0.8))
    out.append(
        geo.loft(
            "frameline",
            [geo.xz(a, y - 0.1), geo.xz(a, y + 0.7), geo.xz(b, y + 0.7), geo.xz(b, y - 0.1)],
            c,
            closed=True,
        )
    )
    f = y + 0.12

    def put(n, h, x, z):
        out.append(mark(m, arts, n, h, (x, f, z), LEFT))

    put("s1", 3.0, 142.5, 43.0)
    put("test", 3.0, 143.6, 24.7)
    put("l1", 3.0, 119.8, 37.0)
    for n, x in (("s2", 95.6), ("s3", 68.0), ("s4", 39.8)):
        out.append(geo.box("dip", (26.8, 1.8, 7.8), (x, y + 0.6, 30.6 - 3.9), m["cord"], 0.2, 1))
        out.append(wide(m, arts, "dip", 26.4, (x, y + 1.62, 30.6), LEFT))
        put(n, 3.0, x - 6, 39.6)
    out.append(geo.box("slidehole", (14.0, 0.2, 4.0), (142.4, y + 0.06, 31.2), m["void"], 0))
    out.append(geo.box("slide", (6.0, 2.4, 3.4), (138.8, y + 0.8, 31.5), m["cord"], 0.3, 1))
    out.append(geo.cylinder("lamphole", 2.0, y, y + 0.1, "y", m["void"], (119.6, 28.2), 14))
    out.append(geo.cylinder("lamptest", 1.4, y + 0.05, y + 0.25, "y", m["redoff"], (119.6, 28.2), 12))
    out += dsub(m, arts, J1, 39.8, 47.04, ("pins25", 25))
    out += dsub(m, arts, J2, 26.0, 33.32, ("pins15", 15))
    out += dsub(m, arts, J3, 39.8, 47.04, ("holes25", 25))
    for n, w, x in (("j1", "kbd", J1), ("j2", "prt", J2), ("j3", "dat", J3)):
        put(n, 3.2, x, 42.0)
        put(w, 3.0, x, 19.4)
    return out


# --- cords -------------------------------------------------------------------------------------------------


def mains(m):
    """Mains cord: moulded connector in the inlet, the cord down to the desk, its three-pin plug lying behind."""
    k = m["cord"]
    y = face_y(114) - 9.5
    pin = [
        (CX - 9.3, CZ - 6.5),
        (CX - 4.8, CZ - 11.2),
        (CX + 9.3, CZ - 11.2),
        (CX + 9.3, CZ + 11.2),
        (CX - 4.8, CZ + 11.2),
        (CX - 9.3, CZ + 6.5),
    ]
    out = [
        geo.loft(
            "c13",
            [
                geo.xz(inset(pin, d), yy)
                for d, yy in ((0.5, y - 12), (0, y - 11), (0, y + 21), (0.9, y + 22), (4.0, y + 34), (5.0, y + 36))
            ],
            k,
        )
    ]
    out.append(geo.cylinder("relief", 5.2, y + 34, y + 50, "y", k, (CX, CZ), 16, 0.8))
    f = -FOOT + 3.6
    ex, ey, z = CX - 95, 560.0, -FOOT + 11.0
    path = [(CX, y + 46, CZ), (CX, y + 58, CZ - 2), (CX, y + 82, CZ - 24), (CX, y + 92, 40), (CX - 2, y + 96, 2), (CX - 8, y + 103, f + 2), (CX - 26, y + 113, f),
            (ex + 48, ey - 2, f + 2), (ex + 34, ey, z), (ex + 20, ey, z)]  # fmt: skip
    out.append(geo.tube("mains", path, 3.5, k, 12, 8))

    def ring(w, h, x, c):
        q = [
            (-w / 2 + c, -h / 2),
            (w / 2 - c, -h / 2),
            (w / 2, -h / 2 + c),
            (w / 2, h / 2 - c),
            (w / 2 - c, h / 2),
            (-w / 2 + c, h / 2),
            (-w / 2, h / 2 - c),
            (-w / 2, -h / 2 + c),
        ]
        return [geo.Vector((x, ey + a, z + b)) for a, b in q]

    out.append(geo.cylinder("collar", 6.4, ex + 18, ex + 27, "x", k, (ey, z), 20, 1.0))
    out.append(
        geo.loft(
            "plug",
            [
                ring(17, 14, ex + 20, 2.0),
                ring(25.4, 21.4, ex + 15, 3.0),
                ring(26, 22, ex + 13, 3.2),
                ring(26, 22, ex - 22, 3.2),
                ring(25, 21, ex - 23, 3.0),
            ],
            k,
        )
    )
    f0 = ex - 23
    for s in (-1, 1):
        out.append(geo.box("blade", (18, 1.5, 6.4), (f0 - 8, ey + s * 6.35, z + 0.6), m["steel"], 0.3, 1))
    out.append(geo.cylinder("ground", 2.4, f0 - 20, f0 + 1, "x", m["steel"], (ey, z - 5.6), 14, 1.2))
    return out


def keyplug(m):
    """The keyboard's 25-way plug on J1; the cord leaves it at the returned point."""
    k = m["cord"]
    y = TRAY + 1.6
    out = [
        geo.loft(
            "kplug",
            [
                dee(J1, yy, JZ, w, h, r)
                for w, h, r, yy in (
                    (53, 13.5, 2, y),
                    (54.5, 14.5, 2.5, y + 1),
                    (54.5, 14.5, 2.5, y + 13),
                    (50, 13.5, 3, y + 22),
                    (26, 12, 3, y + 34),
                    (24, 10.5, 3, y + 35),
                )
            ],
            k,
        )
    ]
    for s in (-1, 1):
        out.append(geo.cylinder("thumb", 3.2, y + 14, y + 24, "y", m["steel"], (J1 + s * 23.52, JZ), 12, 0.5))
    out.append(geo.cylinder("relief", 4.6, y + 33, y + 46, "y", k, (J1, JZ), 14, 0.7))
    return out, (J1, y + 42, JZ)
