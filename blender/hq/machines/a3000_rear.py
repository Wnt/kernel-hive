"""Amiga 3000 rear panel and the port panel of its right side.

`X(v)` turns a distance from the left edge of the rear, as the viewer behind the machine sees it, into this frame.
Every place comes from one photo squared up on the 368 x 121 mm outline (a3000.sources.md).
"""

import math

import commodore as cbm
import geo
import ports
from commodore import plate
from parts import mark

from machines.a3000_unit import BW, PORTS, REAR, STEP, W

LEFT = (-1, 0, 0)
F = REAR + 1.0  # outer face of the panel
SLOTS = (214.5, 330.0, 27.6, 112.4)
ROWS = (94.0, 73.7, 53.4, 33.1)
VGA = (282.2, 15.0)
FAN = (75.4, 69.4)
IEC = (21.6, 77.0)
KBD = (231.0, 20.5)  # y, z of the keyboard socket on the side


def X(v):
    return W / 2 - v


def ring(r, y, x, z, n=24):
    return [geo.Vector((x + r * math.cos(math.tau * i / n), y, z + r * math.sin(math.tau * i / n))) for i in range(n)]


def stadium(w, h, x, z, y0, y1, mat):
    return geo.prism("oval", geo.rrect(w, h, h / 2 - 0.05, 7, x, z), "y", y0, y1, mat)


def panel(m):
    """The sheet with every opening through it."""
    a, b, c, d = X(9), X(359), X(17), X(354)
    pts = [(c, 3.2), (c, 34.5), (a, 34.5), (a, 118.4), (b, 118.4), (b, 34.5), (d, 34.5), (d, 3.2)]
    ob = geo.prism("rearpanel", pts, "y", REAR, F, m["galv"])
    cut = [geo.prism("s", geo.rrect(20.4, 27.4, 2.6, 3, X(IEC[0]), IEC[1]), "y", REAR - 6, F + 6, None)]
    cut.append(geo.cylinder("s", 37.6, REAR - 6, F + 6, "y", None, (X(FAN[0]), FAN[1]), 48))
    v0, v1, z0, z1 = SLOTS
    cut.append(geo.box("s", (v1 - v0, 14, z1 - z0), (X((v0 + v1) / 2), REAR, z0), None, 0))
    cut += [
        geo.cylinder("s", r, REAR - 6, F + 6, "y", None, (X(v), z), n)
        for v, z, r, n in (
            (312.2, 16.4, 5.7, 24),
            (301.6, 12.9, 1.9, 12),
            (331.4, 17.2, 5.3, 20),
            (344.6, 17.2, 5.3, 20),
        )
    ]
    geo.cut(ob, cut, m["galv"])
    holes = []
    for r in range(15):
        for i in range(3):
            holes.append(
                geo.cylinder(
                    "s",
                    1.75,
                    REAR - 6,
                    F + 6,
                    "y",
                    None,
                    (X(339.6 + 4.35 * i + (2.2 if r % 2 else 0)), 106.4 - 4.35 * r),
                    8,
                )
            )
    geo.cut(ob, holes, m["dark"])
    out = [ob]
    # sheet lip under the rim of the cover, folded back from the panel
    out.append(geo.cylinder("trimmer", 1.7, F - 3, F - 2, "y", m["blue"], (X(301.6), 12.9), 10, 0))
    out.append(geo.box("fill_perf", (18, 1, 70), (X(345), REAR - 5, 41), m["void"], 0))
    out.append(geo.box("fill_low", (60, 1, 16), (X(326), REAR - 7, 9), m["void"], 0))
    return out


def supply(m, arts):
    """Mains inlet standing on end, fan with its wire guard, on the plate of the power supply."""
    x, z = X(IEC[0]), IEC[1]
    out = []

    def up(w, h, c, y):  # chamfers on the viewer's right
        p = [
            (w / 2, h / 2),
            (w / 2, -h / 2),
            (-w / 2 + c, -h / 2),
            (-w / 2, -h / 2 + c),
            (-w / 2, h / 2 - c),
            (-w / 2 + c, h / 2),
        ]
        return geo.xz([(x + q, z + r) for q, r in ports.rounded(p, 1.2, 2)], y)

    def rr(w, h, r, y):  # as many points as `up`
        p = [(w / 2, h / 2), (w / 2, -h / 2), (0, -h / 2), (-w / 2, -h / 2), (-w / 2, h / 2), (0, h / 2)]
        return geo.xz([(x + q, z + s) for q, s in ports.rounded(p, r, 2)], y)

    out.append(
        geo.loft(
            "inlet",
            [
                rr(20.6, 27.6, 2.4, F - 1),
                rr(20.6, 27.6, 2.4, F + 2.0),
                rr(19.6, 26.6, 2, F + 2.6),
                up(17.4, 24.6, 4.4, F + 2.6),
                up(17.2, 24.4, 4.4, F - 13),
            ],
            m["black"],
            False,
            True,
        )
    )
    out.append(geo.box("inletback", (19, 1, 26), (x, F - 13.4, z - 13), m["void"], 0))
    for dx, dz in ((2.0, 7), (2.0, -7), (-2.0, 0)):
        out.append(geo.box("blade", (4, 11, 2), (x + dx, F - 8, z + dz - 1), m["steel"], 0.4, 1))
    for s in (-1, 1):
        out.append(geo.prism("ear", geo.rrect(7.0, 9, 1.6, 2, x, z + s * 17.4), "y", F, F + 1.4, m["zinc"]))
        out += ports.screw(m, arts, x, z + s * 18.4, F + 1.2, 2.9, 1.5)
    out += fan(m, arts)
    cx, cz = X(FAN[0]), FAN[1]  # joint round the plate that carries the fan
    for sx in (-1, 1):
        out.append(geo.box("gap", (0.6, 0.06, 83), (cx + sx * 41, F + 0.02, cz - 41.5), m["dark"], 0))
    for sz in (-1, 1):
        out.append(geo.box("gap", (82, 0.06, 0.5), (cx, F + 0.02, cz + sz * 41.5), m["dark"], 0))
    return out


def fan(m, arts):
    cx, cz = X(FAN[0]), FAN[1]
    out = [
        geo.loft(
            "fanframe",
            [ring(37.7, F - 1.2, cx, cz, 40), ring(37.0, F - 2, cx, cz, 40), ring(36.4, F - 24, cx, cz, 40)],
            m["black"],
            False,
            True,
        )
    ]
    out.append(geo.cylinder("fanhub", 17.2, F - 20, F - 4, "y", m["black"], (cx, cz), 28, 0.8))
    out.append(geo.cylinder("fanlabel", 14.8, F - 4.2, F - 3.9, "y", m["blue"], (cx, cz), 28))
    for i in range(7):
        t0 = math.tau * i / 7
        pts = [[], []]
        for k, y in enumerate((F - 19, F - 6)):
            for r, dt in ((16.5, 0), (35.4, 0.12), (35.4, 0.5), (16.5, 0.62)):
                t = t0 + dt + (0.38 if k else 0)
                pts[k].append((cx + r * math.cos(t), y + (4 if dt > 0.3 else 0), cz + r * math.sin(t)))
        out.append(geo.hull("fanblade", pts[0][:], [(p[0], p[1] + 1.0, p[2]) for p in pts[0]], m["fan"]))
    y = F + 5.2

    def hoop(r, yy, x0=cx, z0=cz, n=28, wire=0.85):
        p = [(x0 + r * math.cos(math.tau * i / n), z0 + r * math.sin(math.tau * i / n)) for i in range(n)]
        loops = []
        for q, c in ((-wire, 0), (0, wire), (wire, 0), (0, -wire)):
            loops.append(geo.xz([(x0 + (a - x0) * (r + q) / r, z0 + (b - z0) * (r + q) / r) for a, b in p], yy + c))
        o = geo.loft("guard", loops, m["steel"], closed=True)
        geo.shade(o, math.radians(100))
        return o

    out += [
        hoop(r, y - 0.9 * (i % 2 == 9), n=n)
        for i, (r, n) in enumerate(((37.2, 34), (29.8, 28), (22.6, 24), (15.0, 18), (7.6, 14)))
    ]
    # two bent wires, each from a corner in past the middle and out to the corner above it
    for sx in (-1, 1):
        arm = [
            (35.8, F + 1.4, 35.8),
            (31.6, F + 2.2, 31.6),
            (27.4, y + 1.3, 27.4),
            (12.5, y + 1.3, 12.8),
            (6.6, y + 1.3, 6.6),
            (4.2, y + 1.3, 0),
        ]
        p = [(cx + sx * q, yy, cz + r) for q, yy, r in arm] + [(cx + sx * q, yy, cz - r) for q, yy, r in arm[-2::-1]]
        out.append(geo.tube("strut", p, 0.85, m["steel"], 5, 2))
        for sz in (-1, 1):
            e = (cx + sx * 35.8, F + 1.4, cz + sz * 35.8)
            out += [geo.cylinder("eye", 4.0, F, F + 1.6, "y", m["steel"], (e[0], e[2]), 12, 0)]
            out += ports.screw(m, arts, e[0], e[2], F + 1.4, 3.7, 1.8)
    return out


def slots(m, arts):
    """The bay of the four Zorro slots: a tray sunk 15 mm with a perforated lip, four openings with a blank behind each."""
    v0, v1, z0, z1 = SLOTS
    y = REAR - 15
    out = []

    def at(v):
        return X(v)

    floor = geo.box("slotfloor", (v1 - v0 + 2, 1, z1 - z0 + 2), (at((v0 + v1) / 2), y - 0.5, z0 - 1), m["galv"], 0)
    geo.cut(floor, [geo.box("s", (100, 8, 12.4), (at(271), y, z - 6.2), None, 0) for z in ROWS], m["galv"])
    out.append(floor)
    for x in (at(v0) + 0.5, at(v1) - 0.5):
        out.append(geo.box("slotwall", (1, 16, z1 - z0 + 2), (x, y + 7.5, z0 - 1), m["galv"], 0))
    for z in (z0 - 0.5, z1 - 0.5):
        out.append(geo.box("slotwall", (v1 - v0, 16, 1), (at((v0 + v1) / 2), y + 7.5, z), m["galv"], 0))
    for i, z in enumerate(ROWS):
        out.append(geo.box("blank", (103, 0.9, 15), (at(271), y - 1.6, z - 7.5), m["raw"], 0))
        if i == 0:  # the ribbed blank of the photographed unit
            for dz in (-3.6, 4.2):
                out.append(geo.box("rib", (76, 1.2, 1.7), (at(268), y - 1.0, z + dz - 0.85), m["raw"], 0.5, 1))
            out.append(geo.cylinder("hole", 1.7, y - 1.14, y - 1.1, "y", m["dark"], (at(226.5), z + 1.5), 12, 0))
        elif i < 3:  # half a hole shows at the end of the opening
            out.append(geo.cylinder("hole", 2.0, y - 1.14, y - 1.1, "y", m["dark"], (at(221.4), z), 14, 0))
        if i:  # tips of the screws that hold the blanks, at the bar above each
            out.append(geo.cylinder("tip", 1.5, at(329.5), at(324.6), "x", m["steel"], (y + 4.5, z + 10.0), 8, 0))
    out.append(mark(m, arts, "floor", 13, (at(271.5), REAR - 7.0, z0 + 0.56), LEFT, (0, -1, 0)))
    out.append(geo.box("fill_slots", (104, 1, 82), (at(271), y - 4, z0), m["void"], 0))
    return out


def connectors(m, arts):
    out = []
    y = F

    def oval(v, z, w):
        out.append(stadium(w, 14.6, X(v), z, F - 0.4, F + 0.35, m["zinc"]))

    for v, z, n, male in (
        (51.6, 14.4, 25, True),
        (112.7, 14.5, 23, False),
        (179.6, 14.6, 25, False),
        (178.4, 39.3, 25, False),
        (238.4, 14.8, 23, True),
    ):
        size = ports.DSUB[25] if n == 25 else (36.2, 8.3, 44.3)
        oval(v, z, size[2] + 9.4)
        out += ports.dsub(m, arts, n, X(v), z, y + 0.3, f"db{n}", male, True, 1, size)
    v, z = VGA
    oval(v, z, 34.4)
    out += ports.dsub(m, arts, 15, X(v), z, y + 0.3, "hd15", False, True, 1, ports.DSUB[9])
    # scan-doubler switch: a bat lever on its threaded neck
    x = X(312.2)
    out += [
        geo.cylinder("neck", 3.0, F - 6, F - 0.4, "y", m["steel"], (x, 15.2), 16, 0.4),
        geo.cylinder("nut", 4.4, F - 6, F - 3.4, "y", m["steel"], (x, 15.2), 6),
    ]
    bat = geo.loft(
        "bat",
        [ring(1.1, 0, 0, 0, 12), ring(1.45, 8, 0, 0, 12), ring(1.2, 9.2, 0, 0, 12), ring(0.5, 9.8, 0, 0, 12)],
        m["steel"],
    )
    out.append(geo.move(bat, (x, F - 2.6, 15.2), (-14, 0, 0)))
    for v, c in ((331.4, "red"), (344.6, "white")):
        out += rca(m, X(v), 17.2, c)
    return out


def rca(m, x, z, core):
    turn = [
        (4.9, F - 4),
        (4.9, F + 0.8),
        (4.3, F + 1.0),
        (4.15, F + 7.6),
        (3.9, F + 8.0),
        (3.2, F + 8.0),
        (3.2, F + 7.2),
    ]
    s = geo.loft("rca", [ring(r, y, x, z, 20) for r, y in turn], m["steel"], False, False)
    c = geo.loft(
        "rcacore",
        [ring(r, y, x, z, 20) for r, y in ((3.2, F + 7.2), (1.7, F + 7.2), (1.6, F + 1))],
        m[core],
        False,
        False,
    )
    return [s, c, geo.cylinder("rcahole", 1.6, F, F + 1.2, "y", m["void"], (x, z), 12)]


def prints(m, arts):
    y = F + 0.06

    def word(n, v, z, h=2.0):
        return mark(m, arts, n, h, (X(v), y, z), LEFT)

    out = [word("serial", 53, 25.4), word("floppy", 112.7, 25.6), word("scsi", 179.4, 49.0), word("parallel", 180.2, 25.4),
           word("k15", 226, 25.3), word("video", 252.6, 25.3), word("k31", 278.0, 25.3), word("disable", 312, 26.2),
           word("enable", 313, 6.4), word("audio", 337.6, 26.0), word("right", 330.6, 6.4), word("left", 345.6, 6.4)]  # fmt: skip
    for v in (240.0, 264.8):
        out.append(geo.box("dash", (2.2, 0.05, 0.42), (X(v), y, 25.1), m["dark"], 0))
    out.append(plate(m, arts, "rating", 49, 38, (X(183.8), y, 72.0), LEFT))
    out.append(cbm.rounded(m, arts, "ntsc", 44.6, 10.6, 2.2, (X(134.8), y, 103.4), LEFT, (0, 0, 1)))
    out.append(cbm.rounded(m, arts, "code", 41.4, 13.2, 2.4, (X(182.8), y, 100.4), LEFT, (0, 0, 1)))
    return out


def screws(m, arts):
    """The five large screws that hold the supply, the drive tray and the slot cage."""
    out = []
    for v, z in ((19.4, 105.6), (159.4, 111.0), (207.4, 110.0), (333.4, 109.0), (333.6, 71.6)):
        out.append(geo.cylinder("washer", 4.9, F, F + 0.8, "y", m["steel"], (X(v), z), 16))
        out += ports.screw(m, arts, X(v), z, F + 0.6, 3.9, 3.0)
    return out


def side(m, arts):
    """Keyboard and mouse ports in the right flank, built facing +y and turned to +x."""
    p0, p1 = PORTS
    y = 0.0

    def a(yy):  # place along the flank, for a panel that looks to +y
        return -yy

    pl = geo.box("portpanel", (p1 - p0 - 0.6, 1, STEP - 7), (a((p0 + p1) / 2), y - 0.5, 6.6), m["cover"], 0)
    geo.cut(pl, [geo.cylinder("s", 9.2, -4, 4, "y", None, (a(KBD[0]), KBD[1]), 28)], m["cover"])
    out = [pl, geo.box("rail", (p1 - p0, 1.6, 3.0), (a((p0 + p1) / 2), y + 0.2, 3.4), m["zinc"], 0)]
    x, z = a(KBD[0]), KBD[1]
    out.append(
        geo.loft(
            "dinrim",
            [
                ring(9.1, y - 3, x, z, 28),
                ring(9.1, y - 0.2, x, z, 28),
                ring(8.4, y, x, z, 28),
                ring(7.4, y, x, z, 28),
                ring(7.4, y - 0.3, x, z, 28),
            ],
            m["zinc"],
            False,
            False,
        )
    )
    out.append(ports.plate("dinface", ports.circle(7.4, 28), x, z, y - 0.3, m["print"], arts["din5"][0], (15, 15)))
    for v in (257.0, 286.4):
        out += ports.dsub(m, arts, 9, a(v), 17.0, y, None, True)
    for p in out:
        geo.move(p, (0, 0, 0), (0, 0, -90))
        geo.move(p, (BW / 2 - 6.0, 0, 0))
    return out
