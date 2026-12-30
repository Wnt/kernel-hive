"""What stands round the boards of the Power Mac G4 Cube: heat sink, drives, columns, wireless bay, top plate, power button.
Frame of the closed core (`g4cube_case`): x to the right as seen from below, y to the rear, z up from the desk.
"""

import math

import geo
from machines.indy import boards as ib
from machines.g4cube import art as ca, layout as lay
from machines.fuel.units import _smooth
from machines.o2.boards import picture

S = ca.PLATE
FIN = 8.0


def box(out, mat, x0, x1, y0, y1, z0, z1, r=0.0, name="sheet"):
    ob = geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 2 if r > 1 else 1)
    out.append(ob)
    return ob


def side(name, y0, y1, z0, z1, x0, x1, mat, r=2.0, holes=()):
    """Upright sheet across x with round corners; holes are (y0, y1, z0, z1, corner)."""
    ob = geo.prism(name, geo.rrect(y1 - y0, z1 - z0, r, 4, (y0 + y1) / 2, (z0 + z1) / 2), "x", x0, x1, mat)
    for a, b, c, d, e in holes:
        geo.cut(
            ob,
            [geo.prism("s", geo.rrect(b - a, d - c, e, 5, (a + b) / 2, (c + d) / 2), "x", x0 - 5, x1 + 5, None)],
            mat,
        )
    return ob


def bolt(k, x, y, z, way, r=3.4, h=1.4):
    """Flat Torx screw that looks along +x or -x."""
    k.at(x, y, z, ry=90 * way)
    k.tube([(r, 0), (r, h * 0.6), (r * 0.8, h), (r * 0.42, h), (r * 0.42, h - 0.6)], "silver", n=16)
    k.tube([(r * 0.42, h - 0.55), (0, h - 0.55)], "chip", n=6)
    k.at()


# --- heat sink ---------------------------------------------------------------------------


def heat_sink(m, arts):
    """Tall black casting between the two columns: air rises between the fins, without a fan."""
    b = m["black"]
    out = [geo.box("sink", (115, 4.4, 143), (0, 24.6, 75), b, 0.6, 1)]
    for i in range(15):
        x = (i - 7) * FIN
        out.append(geo.box("sink", (1.7, 34, 149), (x, 5.6, 75), b, 0, 1))
    k = ib.loose(arts)
    for x in (-52, 52):  # feet that stand on the rubber of the columns
        for z in (110, 186):
            k.box(9, 9, 12, "black", x + (5 if x > 0 else -5), 20, z, floor=True)
    return [*out, k.make("bits", m["print"])]


def upper_sink(m, arts):
    """Second half of the fins, held by three captive screws above the hard disk."""
    b = m["black"]
    out = [geo.box("sink", (114, 2.6, 12), (0, -14.0, 204), b, 0.4, 1)]
    for i in range(15):
        x = (i - 7) * FIN
        deep = 28.0 if abs(x) > 17 else 12.0  # room for the tongue of the top plate
        out.append(geo.box("sink", (1.7, deep, 19), (x, -13.4 - deep / 2, 205), b, 0, 1))
    k = ib.loose(arts)
    for x in (-44, 4, 44):
        k.at(x, -12.7, 210, rx=-90)
        k.tube([(2.6, -4), (2.6, 0.4), (1.2, 0.4), (1.2, 0)], "silver", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


# --- columns and frame -------------------------------------------------------------------------


def column(m, sx):
    """Steel channel; the leg of the handle runs in it."""
    a, b = (82.0, 72.4) if sx > 0 else (84.6, 73.0)
    t = 1.3
    pts = [
        (a, -9.4),
        (a, 27.6),
        (b, 27.6),
        (b, 27.6 - t),
        (a - t, 27.6 - t),
        (a - t, -9.4 + t),
        (b, -9.4 + t),
        (b, -9.4),
    ]
    if sx < 0:
        pts = [(-x, y) for x, y in pts][::-1]
    ob = geo.prism("column", pts, "z", 71.8, 222.6, m["satin"])
    if sx < 0:
        holes = [geo.cylinder("s", 5.0, -90, -80, "x", None, (9.6, z), 28) for z in (134.5, 182.8)]
        geo.cut(ob, holes, m["satin"])
    return ob


def ears(k, out, m, z, ys, sx, up):
    for y in ys:
        a, b = (S / 2 - 1.2, S / 2 + 0.05) if sx > 0 else (-S / 2 - 0.05, -S / 2 + 1.2)
        out.append(geo.cylinder("ear", 7.4, a, b, "x", m["satin"] if up else m["silver"], (y, z), 28))
        bolt(k, sx * (S / 2 + 0.05), y, z, sx, 3.3, 1.0)


def frame(m, arts):
    """Columns, corner posts, spacers, and what is riveted to them."""
    k = ib.loose(arts)
    out = [column(m, 1), column(m, -1)]
    s = m["satin"]
    ears(k, out, m, 70.0, (9.3,), 1, False)
    ears(k, out, m, 70.0, (9.3,), -1, False)
    e = S / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = e - 1.6 - 7.4
            arc = [
                (sx * (c + 7.4 * math.cos(t)), sy * (c + 7.4 * math.sin(t)))
                for t in [math.pi / 2 * i / 5 for i in range(6)]
            ]
            q = [
                (sx * (e - 1.6), sy * (e - 10)),
                *arc,
                (sx * (e - 10), sy * (e - 1.6)),
                (sx * (e - 10), sy * (e - 3.4)),
                (sx * (e - 3.4), sy * (e - 10)),
            ]
            out.append(geo.prism("post", q, "z", 71.4, 223.2, s))
        for z in (99, 208):  # dome rivets on the edges of the columns
            for y, way in ((27.6, -90), (-9.4, 90)):
                k.at(sx * 78, y, z, rx=way)
                k.tube([(3, 0), (2.6, 1.0), (0, 1.3)], "silver", n=12)
        k.at()
        # hinge block of the handle on the head of each column
        k.box(20, 26, 3, "alloy", sx * 72, 9.2, 219.4 - 3.4, floor=True)
        k.box(9, 20, 6, "black", sx * 67, 9.2, 210, floor=True)
        k.at(sx * 67, -1, 213, rx=-90)
        k.tube([(2, 0), (2, 20)], "silver", n=10)
        k.at()
        k.at(sx * 80.4, 28, 217, rx=-90)  # spacer that carries the logic board
        k.tube([(3, 0), (3, 16.6)], "silver", n=6)
        k.at()
        # cloth over foam that closes the gap to the sleeve
        for a, b in ((-80, -2.6), (21, 80)):
            k.box(0.9, b - a, 4.2, "gasket", sx * (e + 0.3), (a + b) / 2, 64.6, floor=True)
    for x in (-42, 42):
        for y in (-1, 1):
            k.box(76, 0.9, 4.2, "gasket", x, y * (e + 0.3), 64.6, floor=True)
    # floor of the core: black mesh over the holes of the bottom plate
    k.box(168, 168, 0.4, "black", 0, 0, 71.7)
    # bracket under the hard disk
    box(out, s, -66, 66, -36, -10.6, 96, 97.2)
    box(out, s, -60, -57, -34, -12, 71.8, 96)
    box(out, s, 57, 60, -34, -12, 71.8, 96)
    # lithium cell in its holder
    k.box(15, 17, 2.4, "black", -72, -24.8, 71.8)
    k.box(13, 13, 5, "black", -72, -24.8, 89.6, floor=True)
    k.box(3, 15, 18, "black", -62.6, -24.8, 72)
    k.at(-72, -24.8, 73.6)
    k.tube([(7, 0), (7, 16), (7, 16)], "saft", n=22, strip="cell")
    k.at()
    # aerials of the wireless card
    for sx, y0, y1 in ((-1, -66.4, -39.2), (1, -67.2, -40)):
        x, c = sx * 84.6, (y0 + y1) / 2
        k.box(1.4, y1 - y0 + 0.8, 38.6, "cubecard", x - sx * 1.6, c, 73.2, floor=True)
        out.append(
            geo.prism(
                "bits",
                geo.rrect(y1 - y0, 37.6, 2.4, 3, c, 92.6),
                "x",
                *sorted((x - sx * 0.8, x + sx * 0.4)),
                m["print"],
            )
        )
        ink(out[-1], arts, "antenna")
        out.append(
            geo.prism(
                "bits", geo.rrect(14.6, 28, 7, 6, c, 92.6), "x", *sorted((x + sx * 0.4, x + sx * 0.46)), m["print"]
            )
        )
        ink(out[-1], arts, "antennaw")
        k.box(10, 5, 30, "black", x - sx * 7, c, 74, floor=True)
        for z in (77.4, 105.8):
            k.box(0.1, 5.4, 1.6, "modemgreen", x + sx * 0.5, c, z, floor=True)
    # drive cage: a sheet on each side of the slot-loading drive
    left = side(
        "cage",
        -72.4,
        -38.4,
        111,
        222.6,
        -83.6,
        -82.4,
        s,
        1.0,
        (
            (-76, -62, 116, 172, 2.4),
            (-76, -55, 193.6, 217.6, 2.4),
            (-42.6, -36, 112, 144, 2),
            (-42.6, -36, 154, 187, 2),
        ),
    )
    out.append(left)
    box(out, s, -82.4, -77.4, -39.6, -38.4, 113, 222)
    bolt(k, -82.0, -70.6, 201.8, -1, 3, 1.2)
    ribbon(k)
    return [*out, k.make("bits", m["print"])]


def ink(ob, arts, colour):
    return ib.swatch(ob, arts[colour])


def band(k, way, z0, z1, name, part=(0, 0, 1, 1)):
    """Flat cable that stands on edge along `way` (x, y): both faces and the two edges."""
    a, b, c, d = k.rects[name][0]
    way = _smooth([(x, y, 0) for x, y in way], 3)
    n = len(way) - 1
    for i in range(n):
        p, q = way[i], way[i + 1]
        u0, u1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
        side_ = (q - p).cross(geo.Vector((0, 0, 1))).normalized() * 0.5
        for s in (-1, 1):
            r = [(p + side_ * s, z0), (q + side_ * s, z0), (q + side_ * s, z1), (p + side_ * s, z1)]
            uv = [(u0, b), (u1, b), (u1, d), (u0, d)]
            if s < 0:
                r, uv = r[::-1], uv[::-1]
            m = k._add([(v.x, v.y, z) for v, z in r])
            k.poly([m, m + 1, m + 2, m + 3], uv)


def ribbon(k):
    """Cable of the two drives: from the logic board round the right-hand column to the front."""
    band(
        k,
        [
            (60, 38),
            (72, 37.6),
            (81, 34),
            (83.4, 27),
            (83.5, 10),
            (83.4, -6),
            (82, -14),
            (77, -22),
            (73, -40),
            (66, -56),
        ],
        107.4,
        156,
        "ribbon",
    )
    k.box(3, 5, 48, "header", 74, -47, 107.6, floor=True)
    # orange circuit of the wireless card and the four leads of the power plug
    band(k, [(66, 40), (78, 37), (83, 30), (83.4, 20), (83.4, 0), (82, -8), (79, -13)], 158.6, 181.6, "flex")
    k.box(5, 13, 19, "header", 77.6, 34.6, 161, floor=True)
    for i in range(4):
        z = 197.6 + i * 3.4
        way = [
            (80, 44, z),
            (82.6, 36, z - 1),
            (83, 26, 190 - i * 2.6),
            (83.1, 17, 187 - i * 2.4),
            (83.1, -2, 189 - i * 2),
            (83, -9.6, 192 - i * 2),
            (81, -13, 194 - i * 2),
            (77, -14, 196 - i * 2),
        ]
        k.wire(_smooth(way, 3), 1.0, "lead", 6)


# --- wireless bay ----------------------------------------------------------------------------------


def wireless(m, arts):
    """Strap on the right-hand column and the door behind which the wireless card goes."""
    s = m["satin"]
    k = ib.loose(arts)
    x = 85.0
    z = m["zinc"]
    out = [geo.prism("strap", geo.rrect(17.2, 133.6, 8.4, 7, 9.2, 148.2), "x", x - 1.4, x, z, 0.5, 2)]
    out.append(geo.prism("strap", geo.rrect(17, 67, 1, 2, -1.2, 147.9), "x", x - 1.4, x - 0.05, z, 0.3, 1))
    ring = [
        geo.yz(geo.rrect(w, h, w / 2 - 0.01, 6, 8.9, 147.2), x + d)
        for w, h, d in ((8.6, 101, -0.02), (7.6, 100, 0.7), (6.6, 99, 0.7), (5.4, 97.8, 0.02))
    ]
    out.append(geo.loft("rib", ring, z, False, False))
    for z in (90, 206):
        bolt(k, x, 9.2, z, 1, 3.6, 1.1)
    for a, b in ((114, 129), (167.4, 182)):  # hinge
        k.at(x - 0.6, -12, a)
        k.tube([(1.7, 0), (1.7, b - a)], "silver", n=12)
    k.at()
    door = side("door", -74.2, -14.2, 113.4, 201, x - 1.2, x - 0.2, s, 1.4)
    geo.cut(
        door,
        [
            geo.cylinder("s", 12, 70, 95, "x", None, (-44.4, 113.8), 28),
            geo.cylinder("s", 1.8, 70, 95, "x", None, (-60.2, 145.7), 14),
        ],
        s,
    )
    out.append(door)
    for y in (-20.6, -67.2):  # pressed edges and louvres
        out.append(geo.box("door", (0.9, 1.3, 84), (x, y, 115), s, 0.4, 1))
    for y in (-23, -63.6):
        k.box(1.3, 7, 3, "alloy", x + 0.2, y, 122, floor=True)
        k.box(0.1, 7.6, 1.2, "black", x - 0.14, y, 125.2, floor=True)
    k.at(x - 0.2, -26, 145.6, ry=90)
    k.tube([(2, 0), (1.8, 0.7), (0, 0.7)], "silver", n=14)
    k.at()
    # soft three-armed pad and the braided lead to the aerial
    arms = []
    for i in range(3):
        t = math.radians(30 + 120 * i)
        for j in range(7):
            q = t + math.radians(-90 + 30 * j)
            arms.append(
                (-42.4 + 12.8 * math.cos(t) + 5.6 * math.cos(q), 166.6 - 12.8 * math.sin(t) - 5.6 * math.sin(q))
            )
        q = t + math.radians(60)  # the notch between two arms
        arms.append((-42.4 + 7.4 * math.cos(q), 166.6 - 7.4 * math.sin(q)))
    pad = geo.prism("bits", arms[::-1], "x", x - 0.2, x + 0.4, m["print"])
    out.append(ink(pad, arts, "ledwhite"))
    k.wire(
        _smooth(
            [
                (82, -37, 74),
                (84.6, -33.6, 82),
                (86, -30.6, 94),
                (86, -31, 112),
                (86, -34, 132),
                (86, -39, 156),
                (85, -41, 162),
            ],
            4,
        ),
        0.9,
        "coax",
        7,
    )
    # ivory socket of the card, and the bent sheet that guides it in
    k.box(9, 58, 7, "ivory", 79.6, -43.8, 192, floor=True)
    for y in (-16.6, -71.4):
        k.box(9, 3, 13, "ivory", 79.6, y, 187, floor=True)
    for i in range(7):
        k.box(0.2, 3.6, 1.4, "black", 84.2, -26 - i * 6, 197.4, floor=True)
    q = [(76, 216.6), (80, 216.2), (83.6, 211), (84.8, 201.2), (83.8, 201.2), (82.7, 210.4), (79.5, 215.1), (76, 215.4)]
    out.append(geo.prism("guide", q[::-1], "y", -74.2, -13.2, s))
    return [*out, k.make("bits", m["print"])]


# --- drives --------------------------------------------------------------------------------------------


def hard_disk(m, arts):
    k = ib.loose(arts)
    y0, y1, z0 = -34.0, -12.2, 98.6
    out = [geo.box("disk", (146, 21, 101), (0, (y0 + y1) / 2, z0), m["black"], 1.2, 2)]
    out.append(geo.box("disk", (138, 1.6, 92), (2, y0 - 0.6, z0 + 5), m["satin"], 0.5, 1))
    # the label reads with the machine on its head
    picture(k, "disk", (-73, -31.4, 161.7), (0, 9.8, 0), (0, 0, -49), 0.03)
    for x, w, c in ((-20, 56, "header"), (20, 12, "header"), (40, 20, "header")):  # sockets on the far side
        k.box(4, 7, w * 0.9, c, 74.4, -22, 105 + (x + 20) * 1.35, floor=True)
    k.box(120, 0.8, 80, "header", 0, y1 + 0.6, z0 + 10, floor=True)
    return [*out, k.make("bits", m["print"])]


def optical(m, arts):
    """Slot-loading DVD-ROM drive: a disc drops in through the top of the Cube."""
    k = ib.loose(arts)
    d = m["drive"]
    out = [geo.box("optical", (147, 17, 137), (0, -69.4, 80), d, 0.8, 1)]
    out.append(geo.cylinder("optical", 13, -78.4, -77.8, "y", d, (6, 190), 32))
    picture(k, "optical", (-28, -77.9, 84), (92, 0, 0), (0, 0, 40), 0.05)
    k.box(124, 5, 0.5, "black", 0, -74.4, 217)  # mouth
    k.box(124, 1.2, 0.5, "header", 0, -70.6, 217)
    for x in (-66, -30, 30, 66):
        k.box(7, 8, 0.8, "alloy", x, -65, 217)
    for sx in (-1, 1):  # brackets that carry it in the cage
        out.append(geo.box("bracket", (1.4, 16, 21), (sx * 76, -69.4, 194), m["satin"], 0.4, 1))
        bolt(k, sx * 76.7, -70.6, 201.8, sx, 2.8, 1.2)
    k.box(56, 6, 5, "header", 36, -63, 76, floor=True)
    for i, (x, z) in enumerate(((-60, 90), (60, 208), (-60, 208))):
        k.at(x, -77.9, z, rx=90)
        k.tube([(2, 0), (1.7, 0.5), (0, 0.5)], "silver", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


def front_panel(m, arts):
    """Plain sheet over the drive, with one pressed field."""
    e, s = S / 2, m["satin"]
    y = -e - 0.2
    out = [geo.prism("front", geo.rrect(S - 5, 151, 1.6, 3, 0, 147.4), "y", y, y + 0.9, s)]
    out.append(geo.prism("front", geo.rrect(S - 46, 112, 16, 6, 0, 147.4), "y", y - 0.45, y + 0.2, s, 0.4, 1))
    k = ib.loose(arts)
    for x in (-52, 52):  # hooks for the lip of the plates
        k.box(14, 1, 5, "alloy", x, y + 1.6, 70.6 + 2, floor=True)
    return [*out, k.make("bits", m["print"])]


# --- top --------------------------------------------------------------------------------------------------


def top_plate(m, arts):
    """Pressed plate: opening over the heat sink with a tongue at the front, collar of the power button at the rear."""
    s = m["satin"]
    lip = [(0, 223.4), (0, 234.2), (0.5, 235.2), (1.6, 235.8), (1.6, 234.6), (1.3, 223.4)]
    out = [geo.loft("top", [geo.xy(geo.rrect(S - 2 * i, S - 2 * i, 9 - i, 6), z) for i, z in lip], s, False, False)]
    sheet = geo.prism("top", geo.rrect(S - 3, S - 3, 7.6, 6), "z", 234.6, 235.8, s)
    w, d, r, cy = lay.OPENING
    p = geo.rrect(w, d, r, 6, 0, cy)
    n = len(p) // 4
    tx, ty, tr = lay.TONGUE
    bx, by, _, br = lay.BUTTON
    lo, hi = cy - d / 2, cy + d / 2
    a = math.asin((lo - ty) / tr)
    tongue = [
        (tx + tr * math.cos(t), ty + tr * math.sin(t))
        for t in [math.pi - a - (math.pi - 2 * a) * i / 14 for i in range(15)]
    ]
    a = math.asin((by - hi) / br)
    ring = [(bx + br * math.cos(t), by - br * math.sin(t)) for t in [a + (math.pi - 2 * a) * i / 14 for i in range(15)]]
    hole = [*p[: 2 * n], *ring, *p[2 * n :], *tongue]
    cuts = [
        geo.prism("s", hole, "z", 230, 240, None),
        geo.cylinder("s", lay.BUTTON[2], 230, 240, "z", None, (bx, by), 36),
    ]
    cuts += [geo.prism("s", geo.rrect(w, d, d / 2 - 0.01, 6, x, y), "z", 230, 240, None) for w, d, x, y in lay.SLOTS]
    cuts += [
        geo.cylinder("s", r, 230, 240, "z", None, q, 20)
        for r, q in (
            (4.3, (-75.5, 2)),
            (4.3, (75.5, 2)),
            (4.3, (-75.5, 18)),
            (4.3, (75.5, 18)),
            (3, (-66, -49)),
            (3, (66, -49)),
        )
    ]
    for c in cuts:
        geo.cut(sheet, [c], s)
    out.append(sheet)
    # edge of the raised field and collars
    field = [
        geo.xy(geo.rrect(164 - 2 * i, 131 - 2 * i, 20 - i, 6, 0, -2.5), z)
        for i, z in ((0, 235.8), (0.8, 236.3), (1.6, 235.8))
    ]
    out.append(geo.loft("top", field, s, False, False))
    collar = [
        [(bx + q * math.cos(2 * math.pi * i / 36), by + q * math.sin(2 * math.pi * i / 36), z) for i in range(36)]
        for q, z in ((15.4, 235.8), (15.0, 236.4), (13.6, 236.4), (13.4, 234.0))
    ]
    out.append(geo.loft("top", collar, s, False, False))
    k = ib.loose(arts)
    ears(k, out, m, 224.6, (9.3, -51.0), 1, True)
    ears(k, out, m, 224.6, (9.3, -51.0), -1, True)
    for x, y in ((-80, -79), (80, -79), (-78.5, 78), (78.5, 78)):
        ib.screw(k, x, y, 235.8, 3, 0.5)
    for x, y in ((-84, 9), (84, 9), (-76, -49), (76, -49)):
        k.box(1.2 if abs(x) > 80 else 5, 6 if abs(x) > 80 else 1.2, 0.05, "black", x, y, 235.8)
    # board of the power button hangs under it
    k.box(112, 17, 1.6, "chip", 4, 60, 226, floor=True)
    k.box(30, 17, 1.6, "chip", 0, 49.6, 226, floor=True)
    k.box(44, 17, 0.4, "g5green", 4, 60, 227.7)
    k.at(bx, by, 227.6)
    k.tube([(9.6, 0), (9.6, 3.6), (9, 4.4), (0, 4.6)], "white", n=26)
    k.at()
    for x in (-36, 41):
        ib.screw(k, x, 60, 227.6, 3.2, 1.6)
        k.at(x, 60, 229)
        k.tube([(2.4, 0), (2.4, 5.6)], "silver", n=8)
    k.at()
    k.box(12, 6, 5, "ledwhite", 54, 64, 227.6)
    k.box(9, 9, 2.4, "chip", 22, 62, 227.6)
    return [*out, k.make("bits", m["print"])]


def sleeve_inside(m, arts):
    """What sits in the head of the sleeve: black cage of the vent, collar over the power button, two soft pads."""
    k = ib.loose(arts)
    b = m["black"]
    rim = [
        geo.xy(geo.rrect(w, h, h / 2 - 0.01, 10, 0, 1), z)
        for w, h, z in ((128, 69, 242.8), (128, 69, 238.6), (122, 63, 238.6), (122, 63, 242.8))
    ]
    out = [geo.loft("cage", rim, b, False, False)]
    for i in range(11):
        y = 1 + (i - 5) * 5.6
        half = 61 - 31.5 + math.sqrt(max(0, 31.5**2 - (y - 1) ** 2))
        k.box(2 * half, 2.4, 1.4, "header", 0, y, 239.4, floor=True)
    for x in (-36, 36):
        for y in (-39, 41):
            k.at(x, y, 242.8, rx=180)
            k.tube([(6, 0), (6, 4), (3.4, 4), (3.4, 3), (0, 3)], "header", n=18)
    k.at(0, 50, 242.8, rx=180)
    k.tube([(12.6, 0), (12.6, 3.4, "chip"), (5.6, 3.4, "white"), (5.6, 3), (0, 3)], "header", n=26)
    k.at()
    for sx in (-1, 1):
        k.at(sx * 87.2, 10, 84, ry=-90 * sx)
        k.tube([(12, 0), (12, 0.6), (0, 0.6)], "ledwhite", n=26)
    k.at()
    return [*out, k.make("bits", m["print"])]
