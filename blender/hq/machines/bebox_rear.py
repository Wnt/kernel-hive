"""Chassis and rear of the BeBox. Same origin as bebox_front. `U` turns millimetres from the left edge, seen from
behind, into x; heights are from the desk."""

import math

import geo
import ports

from machines import bebox_art as art_be
from machines import bebox_front as front

D = front.D
YR = D - 16.6  # the recessed plate
YL, YM = YR + 3.0, YR + 6.0  # the two steps of the plastic port bezel
STRIP, NARROW, BOX, SHELF, SLOT0, SLOTS = 38.0, 19.3, 117.4, 192.2, 180.6, 8
VGA_U, VGA_SLOT = 48.8, 1  # the display card's socket: second slot from above, as in VP
IN = 7.6  # the recessed field was measured on its own; its zero lies this far in from the edge


def U(u):
    return 99.5 - u


def V(u):
    return U(u + IN)


def rect(u0, u1, z0, z1, r=0.5, n=2):
    return geo.rrect(u1 - u0, z1 - z0, r, n, U((u0 + u1) / 2), (z0 + z1) / 2)


def slab(name, u0, u1, z0, z1, y0, y1, mat, r=0.4, seg=1):
    return geo.box(name, (u1 - u0, y1 - y0, z1 - z0), (U((u0 + u1) / 2), (y0 + y1) / 2, z0), mat, r, seg)


def disc(name, x, z, r, y, mat, n=20):
    return geo.face(name, [(x + p, y, z + q) for p, q in ports.circle(r, n)], (0, 1, 0), mat)


def word(m, arts, s, u, z, y, cap=2.2):
    rect_, asp = arts[s]
    h = cap + 1.6
    return geo.decal("d_word", h * asp, h, (U(u), y + 0.15, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect_)


def chassis(m, arts):
    """Bare sheet: tray with its upturned lips, front sheet, top, the closed +X side; the other side is open."""
    g, b = m["sheet"], m["blue"]
    out = [geo.box("tray", (199, D - 49, 1.2), (0, (D + 45) / 2, 9.0), g, 0)]
    for s in (-1, 1):
        out.append(geo.box("lip", (1.0, D - 82, 13), (s * 100.2, (D + 82) / 2, 8.4), b, 0.4, 1))
        out.append(geo.box("lipfoot", (2.0, D - 82, 1.0), (s * 99.4, (D + 82) / 2, 8.2), b, 0))
    fr = geo.prism("frontsheet", geo.rrect(195, 374, 1.5, 2, 0, 198), "y", 46.0, 47.0, g)
    geo.cut(fr, [geo.prism("c", geo.rrect(149.5, 134, 1, 2, 0, 260.5), "y", 40, 60, None)])
    out += [fr, geo.box("topsheet", (195, YR - 48, 1.0), (0, (YR + 46) / 2, 384.6), g, 0)]
    side = geo.box("sidesheet", (1.0, YR - 48, 374), (97.2, (YR + 46) / 2, 10), g, 0)
    out.append(side)
    out += board(m, arts)
    for s in (-1, 1):
        for y in (92, D - 26):
            out.append(geo.loft("rubberfoot", [[geo.Vector((s * 80 + r * math.cos(t), y + r * math.sin(t), z)) for t in (2 * math.pi * i / 28 for i in range(28))]
                                               for r, z in ((8.2, 0), (9.2, 0.6), (10, 9.0))], m["rubber"], True, False))  # fmt: skip
    return out


def board(m, arts):
    """Green board behind the ribs: 16 LEDs on the viewer's left, 17 on the right, four chips, header, buttons, screws."""
    out = [geo.box("ledboard", (150, 1.6, 179), (0, 44.4, 14), m["board"], 0.3, 1)]
    y = 43.6
    for s, n in ((-1, 16), (1, 17)):
        for i in range(n):
            z = 162.25 - 8.3 * i
            out += [
                geo.box("led", (3.6, 1.6, 3.4), (s * 69, y - 0.8, z - 1.7), m["white"], 0),
                geo.box("ledpart", (1.6, 0.8, 1.0), (s * 69, y - 0.4, z + 2.6), m["black"], 0),
            ]
    for x in (-24, -7.5, 11, 25.5):
        out.append(geo.box("chip", (7.6, 1.8, 7.6), (x, y - 0.9, 163), m["black"], 0.2, 1))
        out.append(geo.box("chipleads", (9.4, 0.5, 9.4), (x, y - 0.3, 162.1), m["white"], 0))
    out += [
        geo.box("header", (1.3, 0.6, 3.6), (-12 + 2.1 * i, y - 0.3, z), m["gold"], 0)
        for i in range(13)
        for z in (180, 185)
    ]
    for x in (45, 63):
        out += [
            geo.box("button", (6, 2.4, 6), (x, y - 1.2, 182), m["white"], 0.3, 1),
            geo.cylinder("buttoncap", 1.6, y - 4, y - 2, "y", m["black"], (x, 185), 14),
        ]
    for x, z in ((-40, 169), (40, 170), (-40, 33), (40, 36)):
        out.append(
            geo.loft(
                "boardscrew",
                [geo.xz(ports.circle(q, 18, x, z), y - h) for q, h in ((3.5, 0), (3.3, 1.2), (1.8, 2.0))],
                m["steel"],
                False,
                True,
            )
        )
    rect_, asp = arts["boardmark"]
    out.append(geo.decal("d_boardmark", 42, 42 / asp, (0, 43.55, 42), (1, 0, 0), (0, 0, 1), m["decal"], rect_))
    return out


def outline_psu(d=0.0):
    """Cut-out for the power supply, seen from behind: chamfered box running into the fan's circle; d widens it."""
    cx, cz, r = 130.7, 345.0, 39.6 + d
    top, low, lf = 378.0 + d, 309.8 - d, 39.4 - d
    a0, a1 = math.asin((top - cz) / r), math.asin((low - cz) / r)
    pts = [
        (cx + r * math.cos(t), cz + r * math.sin(t))
        for t in (math.pi - a0 - (2 * math.pi - a0 + a1) * i / 48 for i in range(49))
    ]
    # now the lower left: from the circle back along the bottom, up the left side
    pts += [
        (50.4, low),
        (lf, 320.6),
        *[
            (lf + 8.5 - 8.5 * math.cos(math.radians(9 * i)), top - 8.5 + 8.5 * math.sin(math.radians(9 * i)))
            for i in range(11)
        ],
    ]
    return [(V(u), z) for u, z in pts]


def panel(m, arts):
    """The blue rear: flush strip on the left, recessed plate, flush box at the lower right."""
    b = m["hammer"]
    top, y0 = 386.6, YR - 1
    w = m["inwall"]
    plate = geo.prism("rearplate", rect(3, 197.5, 9.6, top, 0.2, 1), "y", y0, YR, b)
    holes = [
        geo.prism("c", outline_psu(), "y", y0 - 3, YR + 3, None),
        geo.prism("c", rect(46, 192, 196, 296, 1), "y", y0 - 3, YR + 3, None),
    ]
    for i in range(SLOTS):
        z1 = SLOT0 - 20.32 * i
        holes.append(geo.prism("c", rect(23.6, 116.6, z1 - 12.6, z1, 0.4), "y", y0 - 3, YR + 3, None))
    geo.cut(plate, holes)
    out = [plate]
    # flush strip: a folded sheet, wide above, narrow beside the slots
    st = [(1.1, 9.6), (NARROW, 9.6), (NARROW, 203.4), (STRIP, 203.4), (STRIP, top), (1.1, top)]
    s = geo.prism("strip", [(U(u), z) for u, z in st], "y", D - 1.2, D, b, 0.35, 1)
    geo.cut(s, [geo.prism("c", rect(11.6, 35.2, 355.2, 381.8, 0.4), "y", D - 9, D + 3, None), geo.prism("c", rect(16.8, 25.4, 296, 342, 0.4), "y", D - 9, D + 3, None),
                geo.prism("c", ports.circle(9.4, 24, U(25.4), 218.0), "y", D - 9, D + 3, None)])  # fmt: skip
    out += [s, slab("wall", STRIP - 1.1, STRIP, 203.6, top, YR - 0.5, D - 0.6, w, 0), slab("wall", NARROW - 1.1, NARROW, 9.6, 204, YR - 0.5, D - 0.6, w, 0),
            slab("wall", NARROW, STRIP, 203.4, 204.5, YR - 0.5, D - 0.6, w, 0)]  # fmt: skip
    # flush box at the lower right with its shelf
    out += [slab("box", BOX, 197.9, 9.6, SHELF, D - 1.2, D, b, 0.35, 1), slab("wall", BOX, BOX + 1.1, 9.6, SHELF - 0.4, YR - 0.5, D - 0.5, w, 0),
            slab("shelf", BOX, 198.0, SHELF - 1.1, SHELF, YR - 0.5, D - 0.5, w, 0.2, 1), slab("sill", NARROW, BOX, 9.6, 24.2, D - 1.2, D, b, 0.3, 1),
            slab("sillshelf", NARROW, BOX, 23.1, 24.2, YR - 0.5, D - 0.5, w, 0)]  # fmt: skip
    out.append(slab("wall", 197.4, 198.4, 9.6, top, YR - 0.5, D - 0.4, w, 0))
    out.append(slab("wall", 2.0, 198, top - 0.6, top + 0.3, YR - 0.5, D - 0.4, w, 0))
    out.append(slab("wall", 1.15, 2.1, 9.6, top, YR - 0.5, D - 0.6, w, 0))
    lab = geo.rrect(74, 37.5, 2.4, 4)
    out.append(geo.prism("labelplate", ports.at(lab, U(155.6), 40.4), "y", D, D + 0.3, m["steel"]))
    out.append(ports.plate("label", lab, U(155.6), 40.4, D + 0.36, m["print"], arts["label"][0], (74, 37.5)))
    out += slots(m, arts)
    out.append(slab("fill_back", 5, 193, 13, 301, YR - 9, YR - 8, m["void"], 0))
    return out


def slots(m, arts):
    """Blank slot covers: flat steel with a raised rib that stops short of both ends. The bracket of the display card is plain."""
    out = []
    for i in range(SLOTS):
        z = SLOT0 - 6.3 - 20.32 * i
        if i == VGA_SLOT:
            card = [slab("bracket", 20.6, 117.2, z - 9.2, z + 9.2, YR - 2.0, YR - 0.9, m["bracket"], 0)]
            card += ports.dsub(m, arts, 15, U(VGA_U), z, YR - 0.9, "vga", size=(16.3, 7.8, 24.99))
            for o in card:
                o.name = "card_" + o.name
            out += card
            continue
        out.append(slab("blank", 20.6, 117.2, z - 9.2, z + 9.2, YR - 2.0, YR - 0.9, m["bracket"], 0))
        p = [
            (rect(27.2 + d, 107.6 - d, z - 5.2 + d, z + 5.2 - d, 2.0 - d * 0.6, 4), y)
            for d, y in ((0, YR - 1.0), (0.15, YR + 1.0), (0.5, YR + 1.8), (1.2, YR + 2.2))
        ]
        out.append(geo.loft("blankrib", [geo.xz(q, y) for q, y in p], m["bracket"], False, True))
        out.append(
            geo.decal(
                "d_taiwan", 34.3, 4.7, (U(65.6), YR + 2.35, z), (-1, 0, 0), (0, 0, 1), m["decal"], arts["taiwan"][0]
            )
        )
    return out


def arc_slot(cx, cz, r0, r1, q, gap=3.3, n=20, e=8):
    """Quarter of a ring slot with full round ends, `gap` off the middle of the spokes."""
    w, rc = (r1 - r0) / 2, (r0 + r1) / 2
    a = q * math.pi / 2 + math.asin((gap + w) / rc)
    b = (q + 1) * math.pi / 2 - math.asin((gap + w) / rc)
    p = [(r1 * math.cos(a + (b - a) * i / n), r1 * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
    p += [
        (rc * math.cos(b) + w * math.cos(b + math.pi * i / e), rc * math.sin(b) + w * math.sin(b + math.pi * i / e))
        for i in range(1, e)
    ]
    p += [(r0 * math.cos(b - (b - a) * i / n), r0 * math.sin(b - (b - a) * i / n)) for i in range(n + 1)]
    p += [
        (
            rc * math.cos(a) + w * math.cos(a + math.pi + math.pi * i / e),
            rc * math.sin(a) + w * math.sin(a + math.pi + math.pi * i / e),
        )
        for i in range(1, e)
    ]
    return [(cx + x, cz + z) for x, z in p]


def supply(m, arts):
    """Bare steel plate of the power supply: outlet, selector, inlet, fan grille. Lies behind the blue plate."""
    y = YR - 1.1
    pl_ = geo.prism("psuplate", outline_psu(3.0), "y", y - 1.0, y, m["zinc"])
    cx, cz = V(130.7), 345.0
    cuts = [
        geo.prism("c", arc_slot(cx, cz, r0, r1, q), "y", y - 5, y + 5, None)
        for r0, r1 in ((30.2, 36.9), (20.5, 27.6), (9.9, 16.8))
        for q in range(4)
    ]
    cuts += [
        geo.prism("c", ports.circle(2.1, 20, cx + sx * 4.6, cz + sz * 4.3), "y", y - 5, y + 5, None)
        for sx in (-1, 1)
        for sz in (-1, 1)
    ]
    cuts += [geo.prism("c", geo.rrect(28, 21, 2, 2, V(65.4), z), "y", y - 5, y + 5, None) for z in (361.9, 325.6)]
    cuts += [
        geo.prism("c", geo.rrect(9.4, 4.2, 2.0, 4, V(u), 341.9), "y", y - 5, y + 5, None) for u in (48.0, 81.4)
    ]  # long holes of the two screws
    cuts.append(geo.prism("c", geo.rrect(14.6, 8.4, 0.4, 2, V(64.6), 341.9), "y", y - 5, y + 5, None))
    geo.cut(pl_, cuts)
    out = [pl_, *power_box(m, y)]
    out += outlet(m, arts, V(65.6), 361.9, y) + inlet(m, arts, V(65.1), 325.6, y)
    out += [
        geo.box("selgap", (5.4, 0.3, h), (V(64.8), y + 0.1, z), m["void"], 0) for z, h in ((345.9, 3.0), (335.2, 3.0))
    ]  # dark cut-out between the three
    out.append(geo.box("sel", (13.8, 1.2, 7.4), (V(64.6), y + 0.4, 341.9 - 3.7), m["red"], 0.2, 1))
    out.append(
        geo.decal("selface", 13.4, 7.0, (V(64.6), y + 1.02, 341.9), (-1, 0, 0), (0, 0, 1), m["print"], arts["v230"][0])
    )
    out.append(geo.box("selknob", (2.4, 1.6, 6.6), (V(62.6 - 2.4), y + 1.4, 341.9 - 3.3), m["red"], 0.3, 1))
    for u in (48.6, 82.1):
        out += ports.screw(m, arts, V(u), 341.9, y, 3.3, 1.8, "steel", 24)
    for u, z in ((64.7, 381.6), (41.8, 308.0), (178.5, 371.4), (178.5, 308.3)):
        out += ports.screw(m, arts, V(u), z, YR, 3.3, 2.0, "steel", 24)
    return out


def power_box(m, y):
    """Closed sheet box behind the plate, hollow only where the fan sits: light frame with four pairs of struts, brown blades."""
    cx, cz = V(130.7), 345.0
    case = geo.box("psubox", (159, y - 1.2 - 302, 81.5), (U(116.5), (y - 1.2 + 302) / 2, 302.4), m["sheet"], 0)
    geo.cut(case, [geo.box("c", (150, 40, 79), (U(116.5), y + 2, 303.6), None, 0)], m["void"])
    out = [case]
    ring = lambda q0, q1, a, b, n: [  # noqa: E731
        (ports.circle(q1, n), y - b),
        (ports.circle(q1, n), y - a),
        (ports.circle(q0, n), y - a),
        (ports.circle(q0, n), y - b),
    ]
    out.append(ports.turned("fanring", ring(12.6, 17.0, 4.5, 7.5, 40), m["fanframe"], cx, cz))
    out.append(ports.turned("fanrim", ring(36.2, 40.5, 4.0, 12.0, 56), m["fanframe"], cx, cz))
    out += [
        ports.turned("motor", ring(9.6, 11.4, 5.4, 7.0, 32), m["steel"], cx, cz),
        disc("motorface", cx, cz, 12.6, y - 7.0, m["black"], 32),
    ]
    for a in (112, 19, -75, 201):
        for o in (-1.5, 1.5):
            bar = geo.box("strut", (21.5, 2.0, 1.5), (26.7, 0, -0.75 + o), m["fanframe"], 0)
            out.append(geo.move(bar, (cx, y - 6.4, cz), (0, a - 180, 0)))
    for i in range(7):
        t = 2 * math.pi * i / 7 + 0.2
        q = [
            (cx + r_ * math.cos(t + a), cz + r_ * math.sin(t + a))
            for r_, a in ((15, 0), (25, 0.12), (36, 0.3), (36, 0.98), (25, 0.86), (15, 0.76))
        ]
        out.append(
            geo.face("blade", [(x, y - (9.5 if k < 3 else 14), z) for k, (x, z) in enumerate(q)], (0, 1, 0), m["blade"])
        )
    return out


def flange(m, x, z, y, h, well):
    """Black coupler body: lozenge flange to the two screws, raised rim round the well."""
    lo = [
        (23.4, 2.6),
        (15.0, h / 2),
        (-15.0, h / 2),
        (-23.4, 2.6),
        (-23.4, -2.6),
        (-15.0, -h / 2),
        (15.0, -h / 2),
        (23.4, -2.6),
    ]
    lo = ports.at(ports.rounded(lo, 2.2, 2), x, z)
    body = geo.prism("iecflange", lo, "y", y, y + 2.6, m["iec"], 0.4, 1)
    geo.cut(body, [geo.prism("c", ports.at(well, x, z), "y", y - 3, y + 5, None)])
    return body


def outlet(m, arts, x, z, y):
    """C13 outlet: recess with an insulating block that has three slots, earth above."""
    well = ports.iec_outline(30.0, 23.2, 6.0, 1.4, False)
    out = [
        flange(m, x, z, y, 28.6, well),
        ports.turned("iecwell", [(well, y + 2.55), (well, y - 6)], m["iec"], x, z, False, False),
        ports.plate("iecfloor", well, x, z, y - 5.9, m["dark"]),
    ]
    core = geo.prism(
        "ieccore", ports.at(ports.iec_outline(21.6, 14.6, 4.4, 1.0, False), x, z), "y", y - 6, y + 1.8, m["iec"], 0.3, 1
    )
    geo.cut(
        core,
        [
            geo.box("c", (2.4, 9, 5.4), (x + dx, y + 1, z + dz - 2.7), None, 0)
            for dx, dz in ((-6.8, -1.9), (6.8, -1.9), (0, 2.2))
        ],
        m["void"],
    )
    out.append(core)
    for s in (-1, 1):
        out += ports.screw(m, arts, x + s * 19.6, z, y + 2.6, 3.1, 1.0, "darkscrew", 24)
    return out


def inlet(m, arts, x, z, y):
    """C14 inlet: raised body with a deep well, three blades, earth above."""
    well = ports.iec_outline(24.4, 16.8, 4.6, 1.2, False)
    body = ports.iec_outline(29.4, 21.8, 3.0, 1.4, False)
    out = [flange(m, x, z, y, 22.8, body)]
    out.append(
        ports.turned(
            "iecwell",
            [
                (body, y),
                (body, y + 4.4),
                (ports.iec_outline(28.4, 20.8, 3.0, 1.2, False), y + 5.0),
                (ports.iec_outline(25.0, 17.4, 4.6, 1.2, False), y + 5.0),
                (well, y + 4.6),
                (well, y - 6.0),
            ],
            m["iec"],
            x,
            z,
        )
    )
    out.append(ports.plate("iecfloor", well, x, z, y - 5.9, m["dark"]))
    for dx, dz in ((-7, -2.0), (7, -2.0), (0, 2.0)):
        out.append(geo.box("pin", (2.0, 8.6, 4.0), (x + dx, y - 1.7, z + dz - 2.0), m["steel"], 0.4, 1))
    for s in (-1, 1):
        out += ports.screw(m, arts, x + s * 19.6, z, y + 2.6, 3.1, 1.0, "darkscrew", 24)
    return out


def strip_parts(m, arts):
    """Mains switch, SCSI, parallel and keyboard sockets of the flush strip."""
    x, z = U(23.4), 368.6
    rim = [
        (geo.rrect(w, h, r, 2), D + d)
        for w, h, r, d in (
            (25.4, 29.0, 0.8, 0),
            (25.4, 29.0, 0.8, 1.2),
            (23.4, 27.0, 0.6, 2.4),
            (19.4, 19.4, 0.4, 2.4),
            (19.4, 19.4, 0.4, -4),
        )
    ]
    out = [ports.turned("swframe", rim, m["switch"], x, z, False, True)]
    z -= 0.4
    prof = [
        (D - 3, z - 9.4),
        (D + 2.7, z - 9.4),
        (D + 2.2, z - 1.4),
        (D + 5.6, z + 6.4),
        (D + 4.4, z + 9.4),
        (D - 3, z + 9.4),
    ]
    out.append(geo.prism("rocker", prof, "x", x - 9.4, x + 9.4, m["switch"], 0.35, 1))
    # SCSI-2, 50 pins, standing: thin steel shell between two latch blocks
    x, z = U(21.1), 318.6
    sh = lambda w, h: geo.rrect(w, h, 0.8, 2)  # noqa: E731
    out.append(
        ports.turned(
            "scsi",
            [(sh(7.6, 36.6), D - 2), (sh(7.6, 36.6), D + 4.6), (sh(6.4, 35.4), D + 4.6), (sh(6.4, 35.4), D + 3.0)],
            m["steel"],
            x,
            z,
        )
    )
    out.append(geo.decal("scsiface", 35.4, 6.4, (x, D + 3.2, z), (0, 0, -1), (-1, 0, 0), m["print"], arts["scsi"][0]))
    for s in (-1, 1):
        out.append(geo.box("latch", (7.8, 5.6, 3.4), (x, D + 2.0, z + s * 20.0 - 1.7), m["steel"], 0.4, 1))
        out.append(geo.box("latchear", (3.6, 1.2, 3.0), (x, D + 0.4, z + s * 22.8 - 1.5), m["steel"], 0.3, 1))
        out.append(disc("scsihole", x, z + s * 25.0, 1.5, D + 0.05, m["black"], 12))
    # parallel: built lying down, then stood up with its longer row on the viewer's right
    db = dsub(m, arts, 25, 0, 0, 0, ports.DSUB[25], "steel")
    ear = [
        (27.4, 3.5),
        (21.2, 3.5),
        (21.2, 6.1),
        (-21.2, 6.1),
        (-21.2, 3.5),
        (-27.4, 3.5),
        (-27.4, -3.5),
        (-21.2, -3.5),
        (-21.2, -6.1),
        (21.2, -6.1),
        (21.2, -3.5),
        (27.4, -3.5),
    ]
    fl = geo.prism("dbflange", fillet(ear, [3.4, 0.6, 1.6, 1.6, 0.6, 3.4] * 2), "y", -0.3, 0.7, m["steel"], 0.2, 1)
    out += [geo.move(p, (U(22.8), D, 260.0), (0, -90, 0)) for p in (*db, fl)]
    # keyboard
    x, z = U(25.4), 218.0
    ring = [
        (ports.circle(r, 48), D + d)
        for r, d in ((9.4, -0.5), (9.4, 1.6), (9.0, 2.2), (7.4, 2.2), (7.0, 1.6), (7.0, -2.5))
    ]
    out += [
        ports.turned("kbdring", ring, m["steel"], x, z),
        ports.plate("kbdface", ports.circle(7.0, 48), x, z, D - 1.2, m["print"], arts["kbd"][0], (14, 14)),
    ]
    return out


def posts(m, x, z, y, pitch, mat):
    """Two hexagonal threaded posts of a D-sub: hexagon, turned nose, round bore."""
    hexa = []
    for i in range(24):  # hexagon walked in 24 steps, so that it can run into the round nose
        t = math.radians(15 * i)
        f = 2.45 / math.cos((t % (math.pi / 3)) - math.pi / 6)
        hexa.append((f * math.cos(t), f * math.sin(t)))
    c = ports.circle
    st = [
        (hexa, y - 0.5),
        (hexa, y + 4.3),
        (c(2.4, 24), y + 4.9),
        (c(2.1, 24), y + 5.1),
        (c(1.55, 24), y + 4.7),
        (c(1.35, 24), y + 2.4),
    ]
    return [ports.turned("jack", st, m[mat], x + s * pitch / 2, z) for s in (-1, 1)]


def fillet(pts, radii, seg=6):
    """Polygon with its own true radius at every corner."""
    out = []
    for i, p in enumerate(pts):
        a, b, r = pts[i - 1], pts[(i + 1) % len(pts)], radii[i]
        u = [(q[0] - p[0], q[1] - p[1]) for q in (a, b)]
        u = [(x / math.hypot(x, z), z / math.hypot(x, z)) for x, z in u]
        half = math.acos(max(-1, min(1, u[0][0] * u[1][0] + u[0][1] * u[1][1]))) / 2
        mid = (u[0][0] + u[1][0], u[0][1] + u[1][1])
        ln = math.hypot(*mid)
        c = (p[0] + mid[0] / ln * r / math.sin(half), p[1] + mid[1] / ln * r / math.sin(half))
        t = r / math.tan(half)
        a0, a1 = (math.atan2(p[1] + v[1] * t - c[1], p[0] + v[0] * t - c[0]) for v in u)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [
            (c[0] + r * math.cos(a0 + da * k / seg), c[1] + r * math.sin(a0 + da * k / seg)) for k in range(seg + 1)
        ]
    return out


def dloop(w, h, r):
    k = h * math.tan(math.radians(10))
    return fillet([(w / 2, h / 2), (-w / 2, h / 2), (-w / 2 + k, -h / 2), (w / 2 - k, -h / 2)], [r] * 4)


def dsub(m, arts, pins, x, z, y, size, mat):
    """D-sub as on this machine: thin rolled lip, wide corner radii, hexagonal posts."""
    w, h, pitch = size
    a = 0.55
    st = [(dloop(w + 2.6, h + 2.6, 3.3), y + 0.2), (dloop(w + 2 * a, h + 2 * a, 2.6), y + 1.3), (dloop(w + 2 * a, h + 2 * a, 2.6), y + 5.3), (dloop(w + a, h + a, 2.4), y + 5.6),
          (dloop(w, h, 2.1), y + 5.3), (dloop(w, h, 2.1), y + 0.3)]  # fmt: skip
    p = [ports.turned("dshell", st, m["steel"], x, z)]
    face = dloop(w + 0.1, h + 0.1, 2.1)
    if pins == 9:
        p.append(ports.plate("dface", face, x, z, y + 0.6, m["dark"]))
        for px, pz, _r in ports.rows(9):
            c = ports.circle
            p.append(
                ports.turned(
                    "pin",
                    [(c(0.5, 10), y + 0.5), (c(0.5, 10), y + 4.4), (c(0.38, 10), y + 4.8), (c(0.15, 10), y + 5.0)],
                    m["gold"],
                    x + px,
                    z + pz,
                    False,
                    True,
                )
            )
    else:
        p.append(ports.plate("dface", face, x, z, y + 4.9, m["print"], arts[f"d{pins}"][0], (w + 0.4, h + 0.4)))
    return p + posts(m, x, z, y, pitch, mat)


def bezel(m, arts):
    """Plastic port bezel in two steps, with every port of the recessed field."""
    p = m["bezel"]
    left = geo.prism("bezel", rect(40.0, 124.2, 193.2, 300.4, 0.5, 1), "y", YR + 0.1, YL, p, 0.35, 1)
    right = geo.prism("bezel", rect(123.4, 197.2, 191.0, 300.4, 0.5, 1), "y", YR + 0.1, YM, p, 0.45, 1)
    geo.cut(right, [geo.prism("c", rect(153.8, 207, 256.0, 286.4, 0.3, 1), "y", YL + 0.6, YM + 5, None)])
    midi = [(131.0, z) for z in (286.5, 262.0, 237.4, 212.8)]
    rca = [(u, z) for z in (279.8, 266.0) for u in (157.4, 180.2)]
    jack = [(156.9, 294.3), (180.1, 294.3)]
    geo.cut(right, [geo.prism("c", ports.circle(8.9, 48, V(u), z), "y", YR - 5, YM + 5, None) for u, z in midi]
            + [geo.prism("c", ports.circle(5.5, 32, V(u), z), "y", YR - 5, YM + 5, None) for u, z in rca]
            + [geo.prism("c", ports.circle(3.1, 28, V(u), z), "y", YR - 5, YM + 5, None) for u, z in jack])  # fmt: skip
    minis = [(41.1 + 15.15 * i, 245.7) for i in range(3)] + [(41.1, 225.7)]
    dsubs = [
        (15, 56.6, 285.8),
        (15, 56.6, 265.5),
        *[(9, 97.4, z) for z in (285.8, 265.5, 245.2, 224.9)],
        (37, 78.3, 204.9),
    ]
    sizes = ports.DSUB | {37: (55.4, 8.3, 63.5)}
    cuts = [geo.prism("c", ports.circle(6.2, 40, V(u), z), "y", YR - 5, YL + 5, None) for u, z in minis]
    for n, u, z in dsubs:  # stepped opening: wide round the shell, narrow round the jack posts
        w = sizes[n][0] / 2 + 2.6
        s = sizes[n][2] / 2 + 4.0
        q = [
            (w, 6.4),
            (-w, 6.4),
            (-w, 4.0),
            (-s, 4.0),
            (-s, -4.0),
            (-w, -4.0),
            (-w + 1, -6.4),
            (w - 1, -6.4),
            (w, -4.0),
            (s, -4.0),
            (s, 4.0),
            (w, 4.0),
        ]
        q = fillet(q, [1.6, 1.6, 0.5, 3.98, 3.98, 0.5, 1.2, 1.2, 0.5, 3.98, 3.98, 0.5])
        cuts.append(geo.prism("c", ports.at(q, V(u), z), "y", YR - 5, YL + 5, None))
    pads = [geo.prism("c", geo.rrect(14.4, 14.4, 1.2, 2, V(u), z), "y", YL - 0.6, YL + 2, None) for u, z in minis]
    geo.cut(left, pads)
    geo.cut(left, cuts)
    out = [left, right, slab("fill_ports", 41, 196, 194, 298.5, YR - 2.5, YR - 1.5, m["void"], 0)]
    for n, u, z in dsubs:
        out += dsub(m, arts, n, V(u), z, YR, sizes[n], "copper")
        out.append(
            geo.prism(
                "dflange", geo.rrect(sizes[n][2] + 9.4, 13.6, 2.4, 2, V(u), z), "y", YR - 0.6, YR + 0.3, m["steel"]
            )
        )
    for i, (u, z) in enumerate(minis):
        ring = [
            (ports.circle(r, 40), YR + d)
            for r, d in ((5.7, -1), (5.7, 2.4), (5.4, 2.8), (4.9, 2.8), (4.75, 2.4), (4.75, -0.5))
        ]
        out += [ports.turned("mdring", ring, m["dark"], V(u), z),
                ports.plate("mdface", ports.circle(4.75, 40), V(u), z, YR + 1.0, m["print"], arts["mouse" if i == 3 else "minidin"][0], (9.6, 9.6))]  # fmt: skip
    for u, z in midi:
        ring = [
            (ports.circle(r, 48), YR + d)
            for r, d in ((7.6, -1), (7.6, 5.1), (7.4, 5.4), (7.15, 5.4), (7.0, 5.1), (7.0, 1))
        ]
        out += [
            ports.turned("midiring", ring, m["steel"], V(u), z),
            ports.plate("midiface", ports.circle(7.0, 48), V(u), z, YR + 3.4, m["print"], arts["din"][0], (14, 14)),
        ]
    for i, (u, z) in enumerate(rca):
        c = m["rcacream"] if i < 2 else m["red"]
        x = V(u)
        barrel = [(ports.circle(q, 32), YR + h) for q, h in ((4.2, 0), (4.2, 6.1), (4.0, 6.5), (3.75, 6.5), (3.6, 6.2))]
        ins = [(ports.circle(q, 32), YR + h) for q, h in ((3.6, 6.2), (2.9, 6.3), (2.0, 5.9), (1.75, 5.4), (1.75, 3))]
        out += [
            ports.turned("rca", barrel, m["steel"], x, z),
            ports.turned("rcains", ins, c, x, z),
            ports.plate("rcahole", ports.circle(1.75, 32), x, z, YR + 3.2, m["black"]),
        ]
    for u, z in jack:
        s = [
            (ports.circle(r, 28), YR + d)
            for r, d in ((2.95, 0), (2.95, 6.6), (2.6, 7.0), (1.95, 7.0), (1.8, 6.6), (1.8, 2))
        ]
        out += [
            ports.turned("ajack", s, m["steel"], V(u), z),
            ports.plate("ahole", ports.circle(1.8, 28), V(u), z, YR + 3, m["black"]),
        ]
    ya = YL + 0.6
    for s, u, z, y in (("JOYSTICK 1", 56.6, 277.8, YL), ("JOYSTICK 2", 56.6, 257.7, YL), ("SERIAL 1", 97.7, 277.8, YL), ("SERIAL 2", 97.7, 257.6, YL), ("SERIAL 3", 97.6, 237.3, YL),
                       ("SERIAL 4", 97.5, 217.1, YL), ("IR 1", 41.2, 235.7, YL), ("IR 2", 56.3, 235.7, YL), ("IR 3", 71.4, 235.7, YL), ("MOUSE", 42.6, 215.6, YL), ("GEEKPORT", 77.8, 197.2, YL),
                       ("MIDI IN 1", 132, 275.4, YM), ("MIDI OUT 1", 132, 250.6, YM), ("MIDI IN 2", 132, 226.0, YM), ("MIDI OUT 2", 132, 201.4, YM), ("PHONES", 157, 288.6, YM),
                       ("MIC", 180.5, 288.6, YM), ("LEFT", 169, 279.8, ya), ("RIGHT", 169, 266.0, ya), ("OUT", 156, 259.0, ya), ("IN", 179.5, 259.0, ya)):  # fmt: skip
        out.append(word(m, arts, s, u + IN, z, y))
    out.append(word(m, arts, "AUDIO", 170 + IN, 251.6, YM, 2.9))
    out.append(
        geo.decal(
            "d_bemark",
            *art_be.BEMARK,
            (V(168.0), YM + 0.15, 222.4),
            (-1, 0, 0),
            (0, 0, 1),
            m["decal"],
            arts["bemark"][0],
        )
    )
    return out


def cover_screws(m, arts):
    """Two brass slotted screws at the edges of the rear."""
    out = []
    for u, z in ((5.5, 185.0), (194.4, 185.0)):
        x = U(u)
        dome = ((3.4, 0), (3.4, 0.5), (3.2, 1.1), (2.75, 1.7), (2.1, 2.2), (1.2, 2.55), (0.4, 2.65))
        s = ports.turned("coverscrew", [(ports.circle(q, 32), D + h) for q, h in dome], m["brassy"], x, z, False, True)
        geo.cut(s, [geo.box("c", (9, 2.2, 0.9), (x, D + 2.6, z - 0.45), None, 0)], m["dark"])
        out.append(s)
    return out
