"""Rear of the p5 550Q's chassis, all places read off IBM's drawing of the tower's rear, iphau721 (0.593 mm to the pixel). The mounting
of the ports, the surface of the sheets and the print beside them are ESTIMATE: no photograph of this rear was found. Faces look to +Y.
"""

import geo
import ports as pt
from parts import mark

from machines.p5550q.kit import disc, plug, REAR, rear, rect, ROOF, slab, tinted
from machines.p5550q.live import tag

SERIAL = [rear(437, 250), rear(470, 250)]
SPCN = [rear(437, 318), rear(470, 318)]
HMC = [rear(436.5, 365), rear(463.5, 365)]
USB = [rear(435, 400), rear(450, 400)]
NET = [rear(436.5, 430.5), rear(461.5, 430.5)]
SUPPLY = [(-55.4, 42.4, 389.0, 448.0), (-55.4, 42.4, 322.0, 378.0)]
INLET = [rear(637, 282), rear(637, 400)]
SLOTS = [rear(523.5, py)[1] for py in (720.5, 762.0, 803.5, 848.5, 895.5)]
SLOT_X = (-22.8, 76.2)
CARD = 1  # slot of the graphics card: C2
VGA_X, DVI_X = 48.0, 8.0
RAISED = 0.9
UP, RIGHT = (0, 0, 1), (-1, 0, 0)


def upright(parts, x, z, y):
    """Parts made round the origin of the rear plane, stood on their end at x, z."""
    return [geo.move(p, (x, y, z), (0, 90, 0)) for p in parts]


def d9(m, arts, at, male):
    return upright(pt.dsub(m, arts, 9, 0, 0, 0, "db9", male=male), *at, REAR)


def usb(m, x, z):
    y = REAR
    shell = slab("usb", x - 3.4, x + 3.4, z - 7.2, z + 7.2, y - 8, y + 1.4, m["steel"], 0.4)
    geo.cut(shell, [slab("c", x - 2.6, x + 2.6, z - 6.3, z + 6.3, y - 6, y + 5, None)], m["void"])
    return [shell, slab("tongue", x + 0.4, x + 2.2, z - 5.6, z + 5.6, y - 6, y + 0.6, m["black"])]


def jacks(m, arts, pair, first):
    """Two network jacks with a lamp on each side."""
    out = []
    for i, (x, z) in enumerate(pair):
        out += pt.rj45(m, x, z, REAR + 1.0, 15.0, 13.4)
        for s, n in ((1, "link"), (-1, "net")):
            lens = slab(
                f"lamp_{n}", x + s * 5.4 - 1.3, x + s * 5.4 + 1.3, z + 4.7, z + 6.3, REAR + 0.7, REAR + 1.25, m["print"]
            )
            out += tag(f"lamp_{n}_{first + i}", tinted(lens, arts, "greenoff"))
    return out


def inlet(m, x, z, y):
    """Three-pin mains socket lying on its side, its earth pin towards the grille."""
    o = [(-q, p) for p, q in pt.iec_outline(24.0, 17.0, 5.0)]
    body = geo.prism(
        "inlet", rect(x - 13.6, x + 13.6, z - 14.4, z + 14.4, 1.4), "y", y - 13, y + 2.2, m["black"], 0.4, 1
    )
    geo.cut(body, [plug([(x + a, z + b) for a, b in o], y - 12, y + 9)], m["void"])
    pins = [
        slab("blade", x + a - 2.0, x + a + 2.0, z + b - 1.0, z + b + 1.0, y - 12, y - 0.5, m["steel"])
        for a, b in ((-2.4, 7), (-2.4, -7), (2.4, 0))
    ]
    return [body, *pins]


def round_hole(m, area, hole, y, sheet_rect):
    """The print of `area` (x0, x1, z0, z1) in four pieces that leave `hole` free."""
    a0, a1, b0, b1 = area
    h0, h1, k0, k1 = max(hole[0], a0), min(hole[1], a1), hole[2], hole[3]
    u0, v0, u1, v1 = sheet_rect
    out = []
    for x0, x1, z0, z1 in ((a0, a1, b0, k0), (a0, a1, k1, b1), (a0, h0, k0, k1), (h1, a1, k0, k1)):
        if x1 - x0 < 0.2:
            continue

        def u(x):  # the print runs from +x to -x as seen from behind
            return u0 + (u1 - u0) * (a1 - x) / (a1 - a0)

        def v(z):
            return v0 + (v1 - v0) * (z - b0) / (b1 - b0)

        out.append(
            geo.decal(
                "p_vent",
                x1 - x0,
                z1 - z0,
                ((x0 + x1) / 2, y, (z0 + z1) / 2),
                RIGHT,
                UP,
                m["print"],
                (u(x1), v(z0), u(x0), v(z1)),
            )
        )
    return out


def supply_face(m, arts, i):
    """Rear end of supply i as it shows from behind."""
    x0, x1, z0, z1 = SUPPLY[i]
    y = REAR + 1.0
    out = [slab("supplyface", x0, x1, z0, z1, REAR - 12, y, m["zinc"], 0.6)]
    ix, iz = INLET[i]
    hole = (ix - 13.0, ix + 13.0, iz - 13.8, iz + 13.8)
    geo.cut(out[0], [slab("c", *hole, REAR - 20, y + 5, None)], m["void"])
    out += round_hole(m, (x0 + 1, x1 - 1, z0 + 1, z1 - 1), hole, y + 0.04, arts["vent_e"][0])
    return out + inlet(m, ix, iz, y)


def supply_lamps(m, arts, i):
    """The two holes that IBM draws under each supply, taken for its two green lamps."""
    z = SUPPLY[i][2] - 6.5
    out = []
    for n, x in (("ac", -10.0), ("dc", -18.0)):
        out += tag(
            f"lamp_supply_{n}_{i}",
            tinted(
                pt.turned(
                    "lens",
                    [(pt.circle(2.0, 12), REAR - 0.4), (pt.circle(1.7, 12), REAR + 0.7)],
                    m["print"],
                    x,
                    z,
                    False,
                    True,
                ),
                arts,
                "greenoff",
            ),
        )
        out.append(
            pt.turned(
                "lensring",
                [(pt.circle(2.7, 12), REAR), (pt.circle(2.7, 12), REAR + 0.4), (pt.circle(2.0, 12), REAR + 0.4)],
                m["dark"],
                x,
                z,
            )
        )
    return out


def bracket(m, arts, i, card):
    """Slot cover, or the bracket of the graphics card with its two monitor sockets."""
    x0, x1 = SLOT_X
    z = SLOTS[i]
    y = REAR + RAISED
    out = [slab("slotcover", x0, x1, z - 6.4, z + 6.4, REAR - 0.8, y, m["steelplate"], 0.4)]
    if card:
        out += pt.dsub(m, arts, 9, VGA_X, z, y, "vga")
        o = rect(DVI_X - 12.6, DVI_X + 12.6, z - 3.9, z + 3.9, 1.0)
        out.append(
            geo.loft(
                "dvishell",
                [
                    geo.xz(rect(DVI_X - 13.6, DVI_X + 13.6, z - 4.9, z + 4.9, 1.4), y),
                    geo.xz(rect(DVI_X - 13.6, DVI_X + 13.6, z - 4.9, z + 4.9, 1.4), y + 5),
                    geo.xz(o, y + 5),
                    geo.xz(o, y + 3.4),
                ],
                m["steel"],
                False,
                False,
            )
        )
        out.append(geo.decal("p_dvi", 25.2, 7.8, (DVI_X, y + 3.6, z), RIGHT, UP, m["print"], arts["dvi"][0]))
        out += [pt.standoff(m, DVI_X + s * 17, z, y) for s in (-1, 1)]
    return out


def sheet(m, arts):
    """The chassis' rear wall with its grilles."""
    x0, x1, z0, z1 = -97.0, 96.0, 24.0, ROOF - 5
    s = m["zinc"]
    ob = slab("rearsheet", x0, x1, z0, z1, REAR - 1.4, REAR, s)
    geo.cut(
        ob,
        [slab("c", a - 0.5, b + 0.5, c - 0.5, d + 0.5, REAR - 5, REAR + 5, None) for a, b, c, d in SUPPLY],
        m["void"],
    )
    geo.cut(
        ob,
        [slab("c", SLOT_X[0] + 0.8, SLOT_X[1] - 0.8, z - 5.8, z + 5.8, REAR - 5, REAR + 5, None) for z in SLOTS],
        m["void"],
    )
    for x, z in HMC + NET:
        geo.cut(ob, [slab("c", x - 7.4, x + 7.4, z - 6.6, z + 6.6, REAR - 5, REAR + 5, None)], m["void"])
    for x, z in [*USB, rear(437, 684)]:
        geo.cut(ob, [slab("c", x - 3.2, x + 3.2, z - 6.0, z + 6.0, REAR - 5, REAR + 5, None)], m["void"])
    y = REAR + 0.05
    out = [ob, geo.decal("p_vent", 122, 125, (-2.6, y, 240.5), RIGHT, UP, m["print"], arts["vent"][0])]
    out.append(slab("ventplate", -58.6, -23.6, 96.7, 175.0, REAR, REAR + RAISED, s, 0.3))
    out.append(geo.decal("p_vent", 34.6, 77.5, (-41.1, y + RAISED, 135.8), RIGHT, UP, m["print"], arts["vent_c"][0]))
    u0, v0, u1, v1 = arts["vent_c"][0]
    for a, b in ((68.4, 93.0), (39.3, 65.0)):
        out.append(slab("ventplate", -58.6, -23.6, a, b, REAR, REAR + RAISED, s, 0.3))
        out.append(
            geo.decal(
                "p_vent",
                24.0,
                b - a - 3,
                (-36.0, y + RAISED, (a + b) / 2),
                RIGHT,
                UP,
                m["print"],
                (u0, v0, u0 + (u1 - u0) * 0.68, v0 + (v1 - v0) * 0.29),
            )
        )
        out += pt.screw(m, arts, -53.0, (a + b) / 2, REAR + RAISED, 3.0, 1.6, n=12)
    out += [
        geo.face("rowhole", geo.xz(disc(x0_, 33.2, 2.3, 10), y), (0, 1, 0), m["void"])
        for x0_ in [44.0 - 8.2 * i for i in range(13)]
    ]
    out += [slab("rearbase", -94, 98, 5.5, 23.5, REAR - 2, REAR + 6.0, s, 0.8)]
    for x in (80.0, 60.0, -74.0, -86.0):
        out += pt.screw(m, arts, x, 15.0, REAR + 6.0, 2.8, 1.5, n=12)
    for px, py in ((580, 186), (640, 186), (424, 186)):
        out += pt.screw(m, arts, *rear(px, py), REAR, 2.6, 1.5, n=12)
    return out


def marks(m, arts):
    """Signs beside the slots and the ports, a lamp at each slot, three small lamps and the rack indicator."""
    y = REAR + 0.08
    out = []
    for i, z in enumerate(SLOTS):
        sz = z + 11.4 if i < 4 else z + 11.0
        out.append(mark(m, arts, "d_slot", 6.4, (46.6, y, sz), RIGHT, UP))
        lens = slab("lens", 36.0, 38.6, sz - 1.2, sz + 1.2, REAR - 0.3, REAR + 0.5, m["print"])
        out += tag(f"lamp_slot_{i}", tinted(lens, arts, "greenoff"))
    for px in (428, 436, 444):
        x, z = rear(px, 456)
        out.append(
            tinted(
                pt.turned(
                    "lens",
                    [(pt.circle(1.6, 10), REAR - 0.4), (pt.circle(1.4, 10), REAR + 0.5)],
                    m["print"],
                    x,
                    z,
                    False,
                    True,
                ),
                arts,
                "clear",
            )
        )
    x, z = rear(437, 684)
    jack = slab("rackjack", x - 6.4, x + 6.4, z - 6.4, z + 6.4, REAR - 6, REAR + 1.4, m["black"], 0.5)
    geo.cut(jack, [slab("c", x - 4.6, x + 4.6, z - 4.2, z + 4.2, REAR - 4, REAR + 5, None)], m["void"])
    out.append(jack)
    for name, (x, z), h in (("d_serial", SERIAL[1], 6.0), ("d_usb", USB[1], 6.0), ("d_net", NET[1], 5.0)):
        dx = {"d_serial": -11.0, "d_usb": -10.0, "d_net": -13.6}[name]
        out.append(mark(m, arts, name, h, (x + dx, y, z), RIGHT, UP))
    return out


def ports(m, arts):
    out = []
    for at in SERIAL:
        out += d9(m, arts, at, True)
    for at in SPCN:
        out += d9(m, arts, at, False)
    for x, z in USB:
        out += usb(m, x, z)
    return out + jacks(m, arts, HMC, 0) + jacks(m, arts, NET, 2)


def everything(m, arts):
    """(chassis wall, ports on the system board, supplies, slot covers, the graphics card's bracket)."""
    wall = sheet(m, arts) + marks(m, arts) + supply_lamps(m, arts, 0) + supply_lamps(m, arts, 1)
    blanks = [p for i in range(5) if i != CARD for p in bracket(m, arts, i, False)]
    return wall, ports(m, arts), supply_face(m, arts, 0) + supply_face(m, arts, 1), blanks, bracket(m, arts, CARD, True)
