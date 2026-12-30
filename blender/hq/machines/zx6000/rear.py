"""Rear wall of the HP Workstation zx6000. HP put the machine of its 2U rack model on edge, so the wall and its legends are laid out here
as they read on the lying machine, u to the right and v down, straight from the photo of the rack model (Commons, no. 30), and turned as
a whole: u runs down the tower from its top, v from the user's left to the right. Sources: sources.md.
"""

import geo
import ports
from machines.ultra20 import ports as up

from machines.zx6000 import live
from machines.dl380g9.kit import BACK, block, disc, ink, paint, rect, screw, sheet, turned
from machines.zx6000.case import REAR

Y = REAR
P = 5.77  # pitch of the holes along u


def lying(obs):
    """From the lying frame (x = -u, z = -v, facing +y) to the tower."""
    return [geo.move(o, (-42.0, 0, 460.0), (0, -90, 0)) for o in obs]


def spot(u, v):
    """Tower (x, z) of a point of the wall."""
    return v - 42.0, 460.0 - u


def run(u0, u1, v):
    n = round((u1 - u0) / P)
    return [(u0 + i * P, v) for i in range(n + 1)]


def holes():
    """Middles of the round vent holes, 4.9 mm across."""
    out = [(95.5, 11.5), (101.3, 11.5), (252.5, 9.8), (258.0, 9.8)]
    out += run(92.6, 156.0, 16.5) + run(186, 203.4, 15.8) + run(238, 255.4, 15.2)
    out += run(95.5, 153.3, 21.6) + run(189, 200.6, 20.9) + run(235, 258.1, 20.6)
    out += run(92.7, 156.2, 26.6) + run(185.5, 255.0, 25.9)
    out += run(95.6, 159.1, 31.7) + run(182.5, 258.0, 31.0)
    out += run(18.9, 255.6, 36.9)
    out += run(25, 48.1, 47.3) + run(22, 45.1, 52.4) + run(19.2, 42.4, 57.4) + run(22, 45.2, 62.4)
    out += run(87.5, 104.9, 46.7) + run(90.5, 96.4, 52.0) + [(99.0, 57.0)] + run(110.5, 133.7, 44.6)
    out += run(139.2, 162.4, 46.4) + run(168, 214.3, 43.9)
    out += [(147.2, 54.5), (158.0, 54.5), (238.0, 45.6), (233.0, 52.0), (162.5, 66.3)]
    out += run(119.6, 131.2, 71.9) + run(116.4, 133.8, 76.8)
    out += [(285.3, 15.6 + 5.8 * i) for i in range(12)]
    return out


DOTS = [(110.3, 69.0 + 2.45 * i) for i in range(4)] + [
    (85.5, 52.6 + 2.45 * i) for i in range(4)
]  # rows of four lamp holes
MP_LAN, VGA, D25 = (63.0, 80.2, 50.8, 65.0), (106.4, 137.0, 54.0, 60.0), (164.6, 217.6, 53.4, 59.6)
SCSI, GB, LAN = (49.8, 74.3), (94.2, 72.6), (148.2, 72.4)
USB, PAIR = ((192.3, 73.4), (212.7, 73.4)), (233.1, 68.8)
SERIAL = ((261.8, 51.4), (261.8, 70.9))
LOCK = (171.3, 21.7)
AC = ((30.7, 21.6), (67.0, 21.5))
CAGE = (296.0, 409.0, 3.4, 83.0)  # opening of the card cage
SLOTS = ((7.4, 19.6), (27.0, 39.0), (46.6, 58.9), (66.5, 78.7))
CARD = 302.4, 399.4
DVIS = (322.5, 373.6)


def box(r, d=0.0, k=0):
    u0, u1, v0, v1 = r
    return rect(-u1 - d, -u0 + d, -v1 - d, -v0 + d, k)


def stadium(r, ears, tall):
    """Opening for a D connector with its two screw ears."""
    u0, u1, v0, v1 = r
    c = -(u0 + u1) / 2
    z = -(v0 + v1) / 2
    w, h, e = (u1 - u0) / 2, tall / 2, (v1 - v0) / 2
    i = w - ears
    a = [
        (-w + 1, -e),
        (-i, -e),
        (-i + 1.6, -h),
        (i - 1.6, -h),
        (i, -e),
        (w - 1, -e),
        (w, -e + 1),
        (w, e - 1),
        (w - 1, e),
        (i, e),
        (i - 1.6, h),
        (-i + 1.6, h),
        (-i, e),
        (-w + 1, e),
        (-w, e - 1),
        (-w, -e + 1),
    ]
    return [(c + p, z + q) for p, q in a]


def wall(m, arts):
    """The black wall with all its openings, and the bright blanks behind three of them."""
    k = m["black"]
    ears = [(stadium(VGA, 7.0, 10.6), "vga"), (stadium(D25, 6.6, 10.8), "d25")]
    cut = [disc(-u, -v, 2.45, 8, 0.39) for u, v in holes()]
    cut += [disc(-u, -v, 0.85, 6) for u, v in DOTS]
    cut += [box(MP_LAN, 0, 0.8), *[e for e, _ in ears], box(CAGE, 0, 5.0), rect(-55.6, -48.0, -55.4, -51.0)]
    cut += [
        box((GB[0] - 8.2, GB[0] + 8.2, GB[1] - 7.0, GB[1] + 7.0)),
        box((LAN[0] - 8.2, LAN[0] + 8.2, LAN[1] - 7.4, LAN[1] + 7.4)),
    ]
    cut += [box((u - 7.9, u + 7.9, v - 4.0, v + 4.0)) for u, v in USB] + [
        box((PAIR[0] - 8.0, PAIR[0] + 8.0, PAIR[1] - 8.5, PAIR[1] + 8.5))
    ]
    out = [sheet("rear", rect(-427, -0.6, -85.4, -0.2), cut, Y, Y - 1.2, k, inner=m["dark"], back=False, walls=False)]
    z = m["galv"]
    y = Y - 1.6

    def field(us, vs, first):
        return [
            disc(-(us + (P / 2 if (i + first) % 2 else 0) + j * P), -(vs + 4.9 * i), 2.35, 8, 0.39)
            for i in range(3)
            for j in range(3)
        ]

    out.append(
        sheet(
            "blank",
            box(MP_LAN, 1.5),
            field(64.6, 52.6, 0)[:3] + field(64.6, 52.6, 0)[3:5] + field(64.6, 52.6, 0)[6:],
            y,
            y - 0.8,
            z,
        )
    )
    out.append(
        sheet(
            "blank",
            box((105, 138.5, 50, 64)),
            [disc(-u, -v, 2.35, 8, 0.39) for u, v in [*run(113, 130.4, 54.6), *run(115.9, 127.5, 59.4)]],
            y,
            y - 0.8,
            z,
        )
    )
    out.append(
        sheet(
            "blank",
            box((163, 219, 49, 64)),
            [disc(-u, -v, 2.35, 8, 0.39) for u, v in [*run(172.6, 207.3, 54.0), *run(175.4, 210.1, 59.0)]]
            + [disc(-u, -56.6, 1.5, 10) for u in (167.2, 214.6)],
            y,
            y - 0.8,
            z,
        )
    )
    out.append(paint(block("blanktab", -52, -48.0, Y - 2.4, Y - 0.6, -56, -51, None), m, arts, "pale"))
    # bright collars round a few holes
    for u, v in ((19.5, 45.4), (150.7, 46.4), (233.0, 52.0), (53.6, 47.3), (285.3, 15.6), (285.3, 79.4)):
        out.append(
            turned("collar", [(3.0, Y), (2.9, Y + 0.25), (2.1, Y + 0.25), (2.1, Y - 0.4)], z, -u, -v, 14, False, False)
        )
        out.append(block("hole", -u - 1.6, -u + 1.6, Y + 0.02, Y + 0.06, -v - 1.6, -v + 1.6, m["dark"])) if (u, v) in (
            (19.5, 45.4),
            (53.6, 47.3),
        ) else None
    return [o for o in out if o]


def plates(m, arts):
    """Bright sheet metal that shows at the wall: the flange with the earth points, and the end by the card cage."""
    z = m["galv"]
    o = [(-3.6, -34), (-15.4, -34), (-15.4, -69.4), (-14.2, -72.2), (-3.6, -72.2)]
    out = [
        sheet(
            "flange",
            o,
            [
                disc(-9.6, -45.2, 1.9, 12),
                disc(-9.6, -52.9, 1.1, 10),
                disc(-9.6, -61.2, 1.9, 12),
                disc(-7.6, -36.9, 2.4, 10),
                disc(-13.3, -36.9, 2.0, 10),
            ],
            Y + 0.9,
            Y,
            z,
        )
    ]
    out.append(
        sheet(
            "endplate",
            rect(-427, -409.4, -84.6, -3.0),
            [disc(-421.2, -(19.8 + 5.93 * i), 2.45, 10) for i in range(11)],
            Y + 0.9,
            Y,
            z,
        )
    )
    out.append(sheet("sideplate", rect(-409.6, -295.6, -85.2, -83.0), [], Y + 0.9, Y, z))
    for v in (45.2, 61.2):
        out.append(
            turned(
                "earth",
                [(3.0, Y + 0.9), (2.6, Y + 1.3), (1.9, Y + 1.0), (1.9, Y - 1)],
                m["steel"],
                -9.6,
                -v,
                14,
                False,
                False,
            )
        )
    return out


def cage(m, arts):
    """Card cage: bright walls, four slots, HP's two-headed card in the first and its stereo bracket in the second."""
    u0, u1, v0, v1 = CAGE
    z, d = m["galv"], Y - 17.0
    out = [
        block("cw", -u0 - 0.4, -u0 + 0.8, d, Y, -v1, -v0, z),
        block("cw", -u1 - 0.8, -u1 + 0.4, d, Y, -v1, -v0, z),
        block("cw", -u1, -u0, d, Y, -v1 - 0.8, -v1 + 0.4, z),
        block("cw", -u1, -u0, d, Y - 2, -v0 - 0.4, -v0 + 0.8, z),
    ]
    slots = [box((*CARD, a, b)) for a, b in SLOTS]
    out.append(sheet("cageback", box((u0, u1, v0, v1)), slots, d, d - 1.2, m["steel"]))
    for a, b in ((20.4, 26.2), (39.8, 45.8), (59.8, 65.6)):  # pressed ribs between the slots
        c = -(a + b) / 2
        out.append(
            geo.loft(
                "press",
                [
                    geo.xz(geo.rrect(90 - 2 * i, 3.4 - 2 * i, 1.7 - i, 3, -351, c), d + q)
                    for i, q in ((0, 0), (0.7, 0.7))
                ],
                m["steel"],
                False,
                True,
            )
        )
    copper = m["nickel"]
    y = d - 1.4
    for i, (a, b) in enumerate(SLOTS):
        r = rect(-CARD[1] - 1, -CARD[0] + 1, -b - 0.6, -a + 0.6)
        cut = []
        if i == 1:
            cut = [disc(-(311.4 + 7.75 * j), -33.5, 2.0, 8) for j in range(0)]
            zig = [(u, 33.5) for u in (357.4, 349.6, 341.8, 333.9, 326.3, 318.5)] + [
                (u, v) for u in (353.5, 345.8, 338.0, 330.1, 322.6, 314.8, 307.3) for v in (30.7, 36.3)
            ]
            cut = [disc(-u, -v, 2.0, 8) for u, v in zig]
        out.append(sheet("bracket", r, cut, y, y - 1.0, copper))
    v = 13.2
    for u in DVIS:
        out += up.dvi(m, arts, -u, -v, y)
    out.append(ink(m, arts, "dvisign", 8.6, (-348, y + 0.06, -v), BACK))
    out += ports.minidin(m, arts, -374.7, -33.5, y)
    for u in (364.6, 384.8):
        out.append(
            turned(
                "nut",
                [(2.6, y), (2.6, y + 0.7), (1.3, y + 0.7), (1.3, y - 0.5)],
                m["steel"],
                -u,
                -33.5,
                12,
                False,
                False,
            )
        )
        out.append(block("nuth", -u - 1.1, -u + 1.1, y - 0.4, y + 0.1, -34.6, -32.4, m["dark"]))
    # wire guard along the outer edge of the cage
    out.append(
        geo.pipe(
            "guard",
            [(-300, -10), (-299, -70), (-303, -80.6), (-402, -80.6), (-406, -70), (-405, -10)],
            1.5,
            Y - 5,
            m["steel"],
            8,
        )
    )
    out.append(block("latch", -300.6, -296.4, Y - 8, Y + 2, -15, -4, z, 0.8))
    out.append(block("latch", -409, -403.6, Y - 8, Y + 2, -15, -4, z, 0.8))
    return out


def usb(m, arts, u, v, tongue):
    """One USB A socket lying flat."""
    out = [up.shell(m, rect(-u - 6.4, -u + 6.4, -v - 2.7, -v + 2.7), 0.6, Y - 1.4, Y + 1.0, 7)]
    out.append(block("usbk", -u - 6.4, -u + 6.4, Y - 7, Y - 6.4, -v - 2.7, -v + 2.7, m["dark"]))
    out.append(paint(block("usbt", -u - 5.6, -u + 5.6, Y - 6.6, Y - 0.6, -v + 0.4, -v + 2.0, None), m, arts, tongue))
    return out


def sockets(m, arts):
    out = []
    u, v = SCSI
    d = ports.dshape
    shell = [
        (d(48.6, 9.0, 1.6), Y - 0.4),
        (d(48.6, 9.0, 1.6), Y + 0.5),
        (d(46.8, 7.4, 1.4), Y + 0.8),
        (d(46.8, 7.4, 1.4), Y + 5.0),
        (d(45.2, 5.8, 1.1), Y + 5.0),
        (d(45.2, 5.8, 1.1), Y + 0.5),
    ]
    out.append(ports.turned("hdshell", shell, m["steel"], -u, -v))
    out.append(ports.plate("hdface", d(45.2, 5.8, 1.1), -u, -v, Y + 4.0, m["print"], arts["scsi68"][0], (45.4, 6.2)))
    for q in (21.2, 78.0):
        out.append(turned("washer", [(3.4, Y), (3.2, Y + 0.7), (2.2, Y + 0.7)], m["steel"], -q, -v, 16))
        out.append(ports.standoff(m, -q, -v, Y + 0.6, 3.4, 2.4))
    out += ports.rj45(m, -GB[0], -GB[1], Y + 0.6)
    out += ports.rj45(m, -LAN[0], -LAN[1], Y + 0.6, up=True)
    out += live.lens(m, arts, "lamp_link", -110.3, -69.0, Y + 0.1, 0.8, "led", 8, 1)
    for u, v in USB:
        out += usb(m, arts, u, v, "ink")
    u, v = PAIR
    out.append(
        sheet(
            "pair",
            box((u - 8.2, u + 8.2, v - 8.6, v + 8.6)),
            [box((u - 6.4, u + 6.4, v + s * 4.4 - 2.7, v + s * 4.4 + 2.7)) for s in (-1, 1)],
            Y + 1.0,
            Y - 1,
            m["steel"],
        )
    )
    for s in (-1, 1):
        out += usb(m, arts, u, v + s * 4.4, "cream")
    for u, v in SERIAL:
        out += ports.dsub(m, arts, 9, -u, -v, Y, male=True)
        out.append(
            geo.loft(
                "dflange",
                [geo.xz(geo.rrect(31.4, 7.4, 3.6, 5, -u, -v), Y + q) for q in (0, 0.6)],
                m["steel"],
                False,
                True,
            )
        )
    # small buttons: the lit locator is absent on the workstation, TOC and locator keys are blue
    for u, v, r, c in ((169.8, 73.9, 2.0, "keyblue"), (178.8, 73.8, 1.7, "keydark"), (161.5, 74.9, 1.9, "off")):
        out.append(
            turned(
                "keyrim",
                [(r + 1.2, Y), (r + 1.0, Y + 0.4), (r, Y + 0.4), (r, Y - 0.6)],
                m["steel" if c == "keyblue" else "black"],
                -u,
                -v,
                16,
                False,
                False,
            )
        )
        out.append(
            paint(
                turned("smallkey", [(r, Y - 0.6), (r, Y + 0.1), (r * 0.8, Y + 0.4)], None or m["print"], -u, -v, 14),
                m,
                arts,
                c,
            )
        )
    # lock of the cover
    u, v = LOCK
    out.append(
        turned(
            "lockplate",
            [(9.6, Y), (9.5, Y + 1.0), (8.2, Y + 1.5), (6.4, Y + 1.5), (6.2, Y + 2.6), (5.6, Y + 3.0)],
            m["steel"],
            -u,
            -v,
            32,
        )
    )
    out.append(turned("lockcore", [(2.5, Y + 3.0), (2.5, Y + 3.3), (2.1, Y + 3.5)], m["nickel"], -u, -v, 18))
    out.append(block("keyway", -u - 0.7, -u + 0.7, Y + 3.45, Y + 3.56, -v - 3.2, -v + 1.6, m["dark"]))
    # bracket that holds the management card
    o = [(-217.2, -43.2), (-228.8, -43.2), (-227.4, -51.4), (-225.6, -54.6), (-220.6, -54.6), (-218.6, -51.4)]
    out.append(sheet("clip", o, [disc(-220.4, -45.6, 1.7, 10), disc(-225.8, -45.4, 2.2, 10)], Y + 0.8, Y, m["galv"]))
    out += screw(m, arts, -223.2, -51.4, Y + 0.8, 3.4, 1.8)
    return out


def power(m, arts):
    out = []
    for i, (u, v) in enumerate(AC):
        out.append(block("acplate", -u - 16.2, -u + 16.2, Y, Y + 0.5, -v - 12.6, -v + 12.6, m["black"], 0.2))
        out += up.inlet(m, -u, -v, Y + 0.4)
    # yellow cap in the inlet of the second supply, which the workstation does not have
    u, v = AC[0]
    q = up.chamfer(-u, -v + 0.3, 23.4, 15.8, 1.4, 4.8)
    out.append(paint(geo.prism("plug2", q, "y", Y - 2, Y + 4.6, m["print"], 0.5, 1), m, arts, "yellow"))
    out.append(paint(block("pull", -u - 8.6, -u + 8.6, Y + 4, Y + 9, -v + 1.8, -v + 3.6, None, 0.3), m, arts, "yellow"))
    out += screw(m, arts, -11.6, -21.5, Y, 3.4, 1.8) + screw(m, arts, -86.0, -26.4, Y, 3.4, 1.8)
    return out


def rear(m, arts, by):
    y = Y + 0.07
    legend = [ink(m, arts, n, 84.0, (-u, y, -42.0), BACK) for n, u in (("rear1", 70.0), ("rear2", 210.0))]
    by["rear"] += lying([*wall(m, arts), *plates(m, arts), *legend])
    by["ports"] += lying(sockets(m, arts))
    by["cards"] += lying(cage(m, arts))
    by["ac"] += lying(power(m, arts))
    by["rear"].append(block("fill_back", -41, 42, Y - 22, Y - 20.6, 168, 459, m["dark"]))
