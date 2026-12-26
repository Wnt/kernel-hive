"""IBM 7020-40P, sheet metal and connectors: base pan, front frame, rear panel with its supply, slots and
ports. Same frame as rs6000_front. Places are read off the rear photo (virtuallyfun ppc7.jpg, 4608 px),
squared up with its solved camera; connector sizes are those of the standards."""

import math

import geo
import ports

from machines import rs6000_front as fr

Y = 438.0  # outer face of the rear panel, 9 mm inside the rim of the cover
YP = Y - 1.3  # outer face of the supply's own panel
YS = 427.0  # outer face of the recessed slot frames
FAN = (159.0, 50.4)
WIN = (-196.5, 22.6, 24.8, 116.8)  # the slot window: x0, x1, z0, z1
JACKS = ((6.8, 17.5), (-8.7, 17.5), (-24.2, 17.4), (-39.5, 16.2))
SCSI, S2, S1 = (-75.6, 14.8), (-122.6, 15.8), (-160.5, 15.8)
MOUSE, KEYB = (-187.2, 16.6), (-204.7, 16.4)
DB25 = (43.6, 52.8)
IEC = (88.4, 31.5)
LOCK = (47.3, 91.8)
PCI = (96.3, 75.2)  # middles of the slot openings
ISA = (104.0, 83.1, 62.5)


def hexscrew(m, x, z, y, r=4.0, turn=30.0, washer=5.6):
    """Slotted hexagon screw with a loose washer."""
    c = ports.circle
    out = [
        ports.turned(
            "washer", [(c(washer, 18), y), (c(washer, 18), y + 0.7), (c(r - 0.4, 18), y + 0.8)], m["steel"], x, z
        )
    ]
    q = [(r * math.cos(math.radians(turn + 60 * i)), r * math.sin(math.radians(turn + 60 * i))) for i in range(6)]
    k = [(a * 0.86, b * 0.86) for a, b in q]
    head = ports.turned("hex", [(q, y + 0.6), (q, y + 3.2), (k, y + 3.9)], m["steel"], x, z, False, True)
    a = math.radians(turn - 32)
    u = (math.cos(a), math.sin(a))
    L, t = r * 0.8, 0.5  # noqa: N806
    slot = [
        (x + s * L * u[0] - v * t * u[1], z + s * L * u[1] + v * t * u[0])
        for s, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    return [*out, head, geo.face("slot", [(p, y + 3.94, q) for p, q in slot], (0, 1, 0), m["dark"])]


def post(m, x, z, y, ln):
    """Jack post, longer than the shared one, with a dark threaded hole."""
    return [
        ports.standoff(m, x, z, y, ln, 2.65),
        ports.plate("posthole", ports.circle(1.4, 6), x, z, y + ln - 0.7, m["dark"]),
    ]


def arc_slot(r, w, a0, a1, y0, y1):
    """Cutter: a curved slot with round ends, `w` wide; angles in degrees, seen from the rear."""
    h, e = w / 2, math.degrees(w / 2 / r)
    a0, a1 = a0 + e, a1 - e
    n = 9
    pts = [
        (
            (r + h) * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            (r + h) * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]

    def cap(a, way):
        cx, cz, t = r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), math.radians(a)
        return [
            (cx + h * math.cos(t + way * math.radians(q)), cz + h * math.sin(t + way * math.radians(q)))
            for q in (45, 90, 135)
        ]

    pts += cap(a1, 1)
    pts += [
        (
            (r - h) * math.cos(math.radians(a1 + (a0 - a1) * i / n)),
            (r - h) * math.sin(math.radians(a1 + (a0 - a1) * i / n)),
        )
        for i in range(n + 1)
    ]
    pts += [cap(a0, -1)[i] for i in (2, 1, 0)]
    return geo.prism("arc", [(FAN[0] - x, FAN[1] + z) for x, z in pts], "y", y0, y1, None)


def supply_shape(o=0.0):
    """Outline of the opening for the supply: a round for the fan run into a box with two cut corners."""
    r = 41.8 - o
    top, low, x1 = 88.2 - o, 17.4 + o, 61.5 + o
    t0, t1 = math.asin((top - FAN[1]) / r), math.asin((low - FAN[1]) / r)
    arc = [t0 + (2 * math.pi - (t0 - t1)) * i / 40 for i in range(41)]  # from the top joint round the far side
    pts = [(FAN[0] - r * math.cos(q), FAN[1] + r * math.sin(q)) for q in arc]
    return [*pts, (x1 + 8.0, low), (x1, low + 8.0), (x1, top - 9.0), (x1 + 8.0, top)]


def supply(m, arts):
    p = geo.prism("psu", supply_shape(-1.5), "y", YP - 1.2, YP, m["grey"])
    cuts = []
    for r, w, off in ((38.1, 6.5, 0), (28.9, 6.0, 4), (20.1, 5.2, 14)):
        for a in (62, 152, 242, 332):
            cuts.append(arc_slot(r, w, a + off, a + off + 82, YP - 3, YP + 1))
    geo.cut(p, cuts)
    ix, iz = IEC
    geo.cut(
        p,
        [
            fr.block(ix - 14, ix + 14, YP - 3, YP + 1, iz - 11, iz + 9.5),
            fr.block(82.1, 95.4, YP - 3, YP + 1, 46.4, 52.7),
        ],
    )
    out = [p]
    # voltage selector: red slide in its window
    out.append(fr.block(82.5, 95.1, YP - 3.6, YP - 1.4, 46.6, 52.5, m["red"], 0.2, 1, "vsel"))
    out.append(fr.block(82.5, 88.0, YP - 1.6, YP - 0.3, 46.8, 52.3, m["red"], 0.3, 1, "vsel"))
    rect, asp = arts["n115"]
    out.append(geo.decal("n115", 4.4 * asp, 4.4, (90.3, YP - 1.3, 49.5), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    c = ports.circle
    for x in (71.2, 106.0):
        out.append(
            ports.turned(
                "rivet",
                [(c(3.2, 16), YP), (c(2.6, 16), YP + 0.9), (c(1.5, 16), YP + 1.0), (c(1.3, 16), YP - 1.0)],
                m["steel"],
                x,
                49.3,
            )
        )
        out.append(ports.plate("rh", c(1.4, 10), x, 49.3, YP - 0.6, m["dark"]))
    rect, asp = arts["i_earth"]
    out.append(geo.decal("earth", 8 * asp, 8, (112.6, YP + 0.06, 74.8), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    out.append(ports.plate("dimple", c(2.4, 16), 111.4, 81.4, YP + 0.05, m["nickel"]))
    rect, asp = arts["caution"]
    out.append(geo.decal("caution", 36.6, 36.6 / asp, (84.2, YP + 0.12, 71.0), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    # mains inlet: flange with two ears, raised frame, well with its cut corners up, three blades
    y = YP
    ear = [
        (-16.0, 11.2),
        (-13.0, 11.6),
        (13.0, 11.6),
        (16.0, 11.2),
        (24.2, 5.6),
        (25.6, 0),
        (24.2, -5.6),
        (15.0, -13.6),
        (-15.0, -13.6),
        (-24.2, -5.6),
        (-25.6, 0),
        (-24.2, 5.6),
    ]
    ear = ports.rounded(ear, 3.0, 2)
    fl = geo.prism("flange", ports.at(ear, ix, iz), "y", y, y + 2.6, m["plug"], 0.5, 1)
    well = ports.iec_outline(24.6, 16.6, 5.0, 1.2, False)
    rim = ports.iec_outline(29.0, 21.0, 5.8, 2.0, False)
    geo.cut(
        fl,
        [geo.prism("c", ports.at(ports.iec_outline(27, 19, 5.5, 1.2, False), ix, iz - 1.0), "y", y - 1, y + 4, None)],
    )
    out.append(fl)
    shroud = geo.prism("iecrim", ports.at(rim, ix, iz - 1.0), "y", y - 11.5, y + 5.2, m["plug"], 0.6, 1)
    geo.cut(shroud, [geo.prism("c", ports.at(well, ix, iz - 1.0), "y", y - 10.5, y + 6, None)], m["pit"])
    out.append(shroud)
    out.append(ports.plate("iecfloor", well, ix, iz - 1.0, y - 10.0, m["pit"]))
    out += ports.blades(m, ix, iz - 1.0, y + 3.0, False)
    for s in (-1, 1):
        out.append(
            ports.turned(
                "iecscrew",
                [(c(3.0, 14), y + 2.6), (c(2.8, 14), y + 3.1), (c(1.2, 14), y + 3.3)],
                m["steel"],
                ix + s * 20,
                iz,
                False,
                True,
            )
        )
        for a in (20, 110):
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            q = [
                (ix + s * 20 + k * 1.7 * u[0] - v * 0.3 * u[1], y + 3.36, iz + k * 1.7 * u[1] + v * 0.3 * u[0])
                for k, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            out.append(geo.face("cross", q, (0, 1, 0), m["dark"]))
    return out


def fan(m):
    """What shows through the grille: hub, seven blades, black behind. Not part of the empty case."""
    x, z = FAN
    out = [geo.cylinder("fill_hub", 17, YP - 14, YP - 5, "y", m["fan"], (x, z), 24, 1.0)]
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.3

        def at(r, t, y):
            return (x + r * math.cos(a + t), y, z + r * math.sin(a + t))  # noqa: B023

        lo = [at(16, 0, YP - 7), at(39, -0.12, YP - 7), at(39, 0.62, YP - 14), at(16, 0.62, YP - 14)]
        out.append(geo.hull("fill_blade", lo, [(p, q - 1.2, r) for p, q, r in lo], m["fan"]))
    tub = fr.block(113, 203, YP - 20, YP - 1.4, 7, 94, m["void"], 0, 1, "fill_supply")
    geo.cut(tub, [geo.cylinder("c", 42, YP - 17, YP + 2, "y", None, (x, z), 32)], m["void"])
    out += [tub, fr.block(62, 112.9, YP - 13, YP - 12, 14, 92, m["void"], 0, 1, "fill_supply")]
    return out


def bracket(m, x0, x1, z, mat, y=YS):
    """Card bracket or blank cover seen through a slot opening."""
    return fr.block(x0, x1, y - 2.2, y - 1.1, z - 8.6, z + 8.6, m[mat], 0, 1, "bracket")


def slots(m, arts):
    """Two stamped frames set 11 mm into the window: PCI on the viewer's left, ISA on the right."""
    x0, x1, z0, z1 = WIN
    g = m["galv"]
    a = fr.block(-87.5, x1, YS - 1.0, YS, 33.4, z1, g, 0, 1, "pciframe")
    geo.cut(a, [geo.prism("c", geo.rrect(102.6, 12.0, 1.2, 2, -29.0, z), "y", YS - 3, YS + 2, None) for z in PCI])
    b = fr.block(x0, -87.4, YS - 1.0, YS, 33.4, z1, g, 0, 1, "isaframe")
    for z in ISA:
        cz = [(-91.9, z - 6.2), (-91.9, z + 6.2), (x0 + 1.4, z + 6.2), (x0 + 1.4, z - 2.4), (x0 + 5.6, z - 6.2)]
        geo.cut(b, [geo.prism("c", ports.rounded(cz, 1.2, 2), "y", YS - 3, YS + 2, None)])
    out = [a, b]
    # return walls of the window, the folded sill under the frames, the divider between them
    out.append(fr.block(x0 - 1, x0, YS - 1, Y - 0.6, z0, z1, g, 0, 1, "reveal"))
    out.append(fr.block(x1, x1 + 1, YS - 1, Y - 0.6, z0, z1, g, 0, 1, "reveal"))
    # one trough with a rolled front edge under both frames; the PCI frame ends in a folded strip above it
    trough = [(YS - 1, 34), (YS, 34), (YS, 33.0), (YS + 6.2, 27.4), (YS + 7.4, 27.4), (YS + 8.4, 28.1), (YS + 10.0, 28.0), (Y, 27.0), (Y + 0.1, 24.9),
              (Y - 0.7, z0 - 1), (YS - 1, z0 - 1)]  # fmt: skip
    out.append(geo.prism("trough", trough, "x", x0, x1, g))
    strip = [
        (YS - 1, 41.6),
        (YS, 41.6),
        (YS + 0.3, 40.2),
        (YS + 3.2, 34.4),
        (YS + 2.9, 33.6),
        (YS + 2.2, 34.0),
        (YS - 0.4, 39.4),
        (YS - 1, 40.0),
    ]
    out.append(geo.prism("strip", strip, "x", -87.2, x1, g))
    out.append(fr.block(-85.9, -85.0, YS - 9, YS + 1.6, 52.6, z1, g, 0, 1, "divider"))
    out.append(fr.block(x0, x1, YS - 8, YS + 0.2, z1 - 0.4, z1 + 1.0, g, 0, 1, "toprail"))
    # bracket tongues folded over the divider side of the PCI frame
    for z in (106.0, 83.6, 64.8):
        t = [
            (-73.2, z - 5.6),
            (-73.2, z + 4.4),
            (-74.2, z + 5.4),
            (-78.2, z + 5.4),
            (-83.8, z + 10.6),
            (-83.8, z - 11.6),
            (-78.2, z - 5.6),
        ]
        out.append(geo.prism("tongue", t, "y", YS, YS + 0.9, g))
    # clamp screws whose ends stick out of the side walls
    for x, z, s in ((x1, 86.4, -1), (x1, 66.0, -1), (x0, 93.4, 1), (x0, 73.0, 1)):
        out.append(geo.cylinder("clamp", 2.4, x, x + s * 2.2, "x", m["steel"], (YS + 5.2, z), 12))
        out.append(
            geo.cylinder(
                "clamp",
                1.5,
                x + s * 2.0,
                x + s * 6.8,
                "x",
                m["dark" if z in (66.0, 73.0) else "steel"],
                (YS + 5.2, z),
                10,
                0.3,
            )
        )
    # cards: graphics in the upper PCI slot, Ethernet in the top ISA slot, blanks in the others
    out += [bracket(m, -80.8, 22.0, z, k) for z, k in zip(PCI, ("steelplate", "galv"))]
    out += [bracket(m, -197, -91, z, k) for z, k in zip(ISA, ("steelplate", "galv", "galv"))]
    geo.cut(out[-3], [fr.block(-183.0, -169.4, YS - 5, YS + 2, ISA[0] - 5.4, ISA[0] + 5.4)])  # room for the RJ45 well
    vx, vz = -26.8, PCI[0] - 1.6
    y = YS - 1.1
    out += ports.dsub(m, arts, 15, vx, vz, y, "hd15", size=(16.3, 7.9, 24.99), posts=False)
    out += post(m, vx - 12.5, vz, y, 7.0) + post(m, vx + 12.5, vz, y, 7.0)
    # Ethernet: BNC, AUI with its slide lock plate and two slotted screws, RJ45
    z, c = ISA[0], ports.circle
    bx = -113.2
    out.append(
        ports.turned(
            "bncbase",
            [(c(7.4, 20), y), (c(7.4, 20), y + 4.6), (c(6.6, 20), y + 5.4), (c(5.0, 20), y + 5.4)],
            m["dark"],
            bx,
            z + 0.6,
        )
    )
    st = [(4.8, 5.2), (4.8, 15.4), (6.1, 15.6), (6.1, 17.6), (4.8, 17.9), (4.8, 22.6), (4.3, 23), (3.9, 23), (3.9, 16)]
    out.append(ports.turned("bnc", [(c(r, 20), y + d) for r, d in st], m["steel"], bx, z + 0.6))
    out.append(ports.plate("bncin", c(3.9, 16), bx, z + 0.6, y + 16.5, m["white"]))
    out.append(geo.cylinder("bncpin", 0.8, y + 16, y + 21, "y", m["gold"], (bx, z + 0.6), 8))
    for s in (-1, 1):
        out.append(geo.cylinder("lug", 1.0, bx + s * 4.6, bx + s * 6.6, "x", m["steel"], (y + 19.8, z + 0.6), 8))
    ax = -144.6
    out.append(fr.block(ax - 21, ax + 21, y, y + 0.9, z - 5.7, z + 5.7, m["steel"], 0.3, 1, "auiplate"))
    out += ports.dsub(m, arts, 15, ax, z - 0.2, y + 0.9, "da15", posts=False)
    for s in (-1, 1):
        x = ax + s * 16.66
        out.append(
            ports.turned(
                "auiscrew",
                [(c(2.5, 14), y + 0.9), (c(2.5, 14), y + 2.5), (c(2.1, 14), y + 3.0)],
                m["steel"],
                x,
                z - 0.2,
                False,
                True,
            )
        )
        out.append(
            geo.face(
                "slot",
                [(x + p, y + 3.05, z - 0.2 + q) for p, q in ((-1.9, -1.4), (-1.4, -1.9), (1.9, 1.4), (1.4, 1.9))],
                (0, 1, 0),
                m["dark"],
            )
        )
    out += ports.rj45({**m, "black": m["pit"]}, -176.2, z, y + 1.6, 15.0, 11.6, "plug")
    return out


def scsi(m, arts):
    """High-density 50-way socket with its two spring latches."""
    x, z = SCSI
    f = ports.dshape(32.2, 5.8, 0.8)
    o, q = ports.dshape(34.0, 7.6, 1.2), ports.dshape(35.6, 8.6, 1.4)
    out = [
        ports.turned(
            "hdshell",
            [(q, Y - 0.4), (q, Y + 0.5), (o, Y + 0.7), (o, Y + 5.2), (f, Y + 5.2), (f, Y + 0.5)],
            m["steelplate"],
            x,
            z,
        )
    ]
    out.append(ports.plate("hdface", f, x, z, Y + 4.4, m["print"], arts["hd50"][0], (32.4, 6.2)))
    for s in (-1, 1):
        a = x + s * 19.6
        out.append(fr.block(a - 1.5, a + 1.5, Y, Y + 6.4, z - 4.6, z + 4.6, m["steel"], 0.5, 1, "latch"))
        for k in (-3.6, 3.6):
            out.append(
                fr.block(
                    min(a, a + s * 5.2),
                    max(a, a + s * 5.2),
                    Y - 0.2,
                    Y + 1.0,
                    z + k - 1.0,
                    z + k + 1.0,
                    m["steel"],
                    0.3,
                    1,
                    "latch",
                )
            )
        out.append(geo.cylinder("latch", 1.3, Y - 0.5, Y + 1.5, "y", m["dark"], (a + s * 3.2, z), 10, 0.3))
    return out


def ports_row(m, arts):
    out = []
    c = ports.circle
    for i, (x, z) in enumerate(JACKS):
        ln = 3.6 if i < 3 else 4.6
        st = [(3.1, -1.0), (3.1, ln - 0.5), (2.7, ln), (2.2, ln), (1.85, ln - 0.5), (1.85, -5)]
        out.append(ports.turned("jack", [(c(r, 18), Y + d) for r, d in st], m["steel"], x, z))
        out.append(ports.plate("jackend", c(1.9, 12), x, z, Y + 0.6, m["black"]))
        out.append(ports.turned("foam", [(c(5.0, 18), Y - 1.3), (c(3.0, 18), Y - 1.2)], m["foam"], x, z))
    out += scsi(m, arts)
    for x, z in (S2, S1):
        out.append(ports.plate("foam", geo.rrect(22, 14, 3, 2), x, z, Y - 1.3, m["foam"]))
        out += ports.dsub(m, arts, 9, x, z, Y - 0.4, male=True, posts=False)
        out += post(m, x - 12.5, z, Y, 7.6) + post(m, x + 12.5, z, Y, 7.6)
    for x, z in (MOUSE, KEYB):
        out.append(ports.plate("foam", geo.rrect(17, 16, 7.4, 4), x, z, Y - 1.3, m["foam"]))
        st = [(5.6, -1.2), (5.6, 0.1), (5.5, 0.2), (5.3, 0.2), (5.3, -2.0)]
        out.append(ports.turned("mdring", [(c(r, 24), Y + d) for r, d in st], m["steel"], x, z))
        out.append(ports.plate("mdface", c(5.35, 24), x, z, Y - 0.5, m["print"], arts["md6"][0], (10.8, 10.8)))
    # plain backs of the connectors, seen when the case is open (ESTIMATE)
    p = m["plug"]
    out += [fr.block(x - 5.6, x + 5.6, Y - 13, Y - 1.35, z - 5.6, z + 5.6, p, 0.4, 1, "back") for x, z in JACKS]
    out += [fr.block(x - 11.6, x + 11.6, Y - 11, Y - 1.35, z - 7.4, z + 7.4, p, 0.4, 1, "back") for x, z in (S2, S1)]
    out += [fr.block(x - 8.6, x + 8.6, Y - 13, Y - 2.2, z - 8.2, z + 8.2, p, 0.4, 1, "back") for x, z in (MOUSE, KEYB)]
    out.append(fr.block(SCSI[0] - 26, SCSI[0] + 26, Y - 12, Y - 1.35, SCSI[1] - 5.5, SCSI[1] + 5.5, p, 0.4, 1, "back"))
    out.append(fr.block(DB25[0] - 6.8, DB25[0] + 6.8, Y - 11, Y - 2.4, DB25[1] - 23, DB25[1] + 23, p, 0.4, 1, "back"))
    # printer port, standing on end: the row of 13 on the viewer's right
    x, z = DB25
    for ob in [
        *ports.dsub(m, arts, 25, 0, 0, 0, "db25", posts=False),
        *post(m, -23.52, 0, 0, 7.6),
        *post(m, 23.52, 0, 0, 7.6),
        ports.plate("foam", geo.rrect(45, 13, 3.5, 2), 0, 0, -0.9, m["nickel"]),
    ]:
        out.append(geo.move(ob, (x, Y - 0.4, z), (0, -90, 0)))
    return out


def panel(m, arts):
    g = m["galv"]
    p = fr.block(-224.6, 224.6, Y - 1.0, Y, 4.3, 119.4, g, 0, 1, "rear")
    x0, x1, z0, z1 = WIN
    geo.cut(p, [fr.block(x0, x1, Y - 5, Y + 5, z0, 130)])
    geo.cut(p, [geo.prism("c", supply_shape(), "y", Y - 5, Y + 5, None)])
    small = [geo.prism("c", geo.rrect(9.4, 9.4, 4.65, 5, x, z), "y", Y - 5, Y + 5, None) for x, z in JACKS]
    small += [geo.prism("c", geo.rrect(22, 14, 3, 3, x, z), "y", Y - 5, Y + 5, None) for x, z in (S2, S1)]
    small += [geo.prism("c", geo.rrect(17, 16, 7.4, 5, x, z), "y", Y - 5, Y + 5, None) for x, z in (MOUSE, KEYB)]
    small.append(geo.prism("c", geo.rrect(13, 45, 3.5, 3, *DB25), "y", Y - 5, Y + 5, None))
    small.append(fr.block(30.2, 49.4, Y - 5, Y + 5, 15.0, 19.2))
    small += [fr.block(x - 0.9, x + 0.9, Y - 5, Y + 5, 112.0, 130) for x in (35.2, -209.9)]
    small.append(geo.cylinder("c", 1.6, Y - 5, Y + 5, "y", None, (57.5, 118.2), 10))
    geo.cut(p, small)
    out = [p]
    for x, z, t in ((221.0, 113.4, 20), (47.2, 112.3, 75), (-220.8, 113.2, 50)):
        if abs(x) > 200:
            x = math.copysign(218.4, x)
        out += hexscrew(m, x, z, Y, 3.6, t, 4.4)
    for x, z, t in (
        (208.0, 87.6, 15),
        (64.6, 88.4, 50),
        (207.2, 21.9, 80),
        (88.3, 12.0, 80),
        (29.2, 73.2, 35),
        (-204.2, 72.8, 30),
    ):
        out += hexscrew(m, x, z, Y, 3.1, t, 4.1)
    for x in (35.2, -209.9):  # spring tongues at the two slits
        out.append(fr.block(x - 0.5, x + 2.2, Y, Y + 1.6, 100.2, 113.0, m["steel"], 0.5, 1, "tongue"))
    # cover lock
    x, z, c = *LOCK, ports.circle
    st = [(7.8, 0), (7.6, 1.0), (6.2, 2.4), (5.9, 2.6), (5.7, 2.2), (5.6, 2.9), (4.8, 3.2)]
    out.append(ports.turned("lock", [(c(r, 28), Y + d) for r, d in st], m["steel"], x, z, False, True))
    out.append(ports.plate("keyhole", geo.rrect(7.0, 2.6, 0.5, 1), x, z, Y + 3.26, m["dark"]))
    out.append(ports.plate("keyhole", geo.rrect(3.0, 1.5, 0.3, 1), x, z - 0.3, Y + 3.3, m["steel"]))
    w, h = 151.0, 26.6
    out.append(
        ports.plate("label", geo.rrect(w, h, 0.6, 1), 138.6, 105.0, Y + 0.12, m["print"], arts["label"][0], (w, h))
    )
    names = [("i_mic", JACKS[0][0]), ("i_lineout", JACKS[1][0]), ("i_linein", JACKS[2][0]), ("i_phones", JACKS[3][0])]
    for n, x, z, hh in [*((n, x, 7.7, 5.4) for n, x in names), ("t_scsi", -75.8, 6.9, 3.4), ("t_s2", -122.4, 6.0, 3.0), ("t_s1", -161.0, 6.0, 3.0),
                        ("t_m", -187.0, 5.9, 2.9), ("t_k", -204.6, 6.0, 2.9), ("i_lock", 36.4, 90.6, 5.0)]:  # fmt: skip
        rect, asp = arts[n]
        out.append(geo.decal("d_" + n, hh * asp, hh, (x, Y + 0.06, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    out.append(fr.block(26, 54, Y - 3, Y - 2, 6, 22, m["void"], 0, 1, "fill_slit"))
    out += [fr.block(x - 5, x + 5, Y - 6, Y - 5, 105, 121, m["void"], 0, 1, "fill_slit") for x in (35.2, 57.5, -209.9)]
    out.append(fr.block(-60, 24, YS - 6, YS - 5, 8, 26, m["void"], 0, 1, "fill_ports"))
    return out


def chassis(m):
    """Painted base pan with its rear flange, low side walls, front frame, top rails and the long beam."""
    g, b = m["galv"], m["paint"]
    base = fr.block(-226.0, 226.0, 51.0, 447.0, 2.9, 4.3, b, 0.4, 1, "base")
    out = [base, fr.block(-222.6, 222.6, 53.0, Y - 1.0, 4.2, 4.6, g, 0, 1, "floor")]  # bare zinc inside, paint outside
    # the folded edge of the rear flange, its ends cut at 45 degrees like the photo's
    out.append(
        geo.prism("hem", [(-226.2, 443.8), (226.2, 443.8), (227.0, 447.4), (-227.0, 447.4)], "z", 0.0, 4.4, b, 0.6, 2)
    )
    out.append(fr.block(-225, 225, 51.0, 53.0, 0.0, 3.4, b, 0.3, 1, "hem"))
    side = [(51.5, 4.3), (Y - 1, 4.3), (Y - 1, 118), (416, 118), (404, 30), (120, 30), (84, 60), (66, 118), (51.5, 118)]
    for x in (-223.6, 222.6):
        out.append(geo.prism("side", side, "x", x, x + 1.0, g))
    f = fr.block(-223.6, 223.6, 51.0, 52.0, 4.3, 119.0, g, 0, 1, "frame")
    x0, x1, z0, z1 = fr.FLOPPY
    c0, c1, d0, d1 = fr.CDROM
    geo.cut(f, [fr.block(x0 + 1, x1 - 1, 49, 54, z0 + 1, z1 - 1), fr.block(c0 + 1, c1 - 1, 49, 54, d0 + 1, d1 - 1)])
    vent = []
    for j in range(7):  # staggered round vents behind the left grille
        for i in range(10):
            vent.append(
                geo.prism(
                    "c",
                    [(p + -211 + 10.6 * i + 5.3 * (j % 2), q + 14 + 6.6 * j) for p, q in ports.circle(2.5, 8)],
                    "y",
                    49,
                    54,
                    None,
                )
            )
    geo.cut(f, vent)
    out.append(f)
    out.append(fr.block(-223.6, 223.6, 51.0, 66.0, 118.6, 119.6, g, 0, 1, "rail"))
    out.append(fr.block(-223.6, 223.6, YS - 12, YS - 7.5, 118.6, 119.6, g, 0, 1, "rail"))
    beam = [(-100, 112), (-100, 119), (-75, 119), (-75, 112), (-76, 112), (-76, 118), (-99, 118), (-99, 112)]
    out.append(geo.prism("beam", beam, "y", 52.0, YS - 8, g))
    out.append(fr.block(-134.5, -120.5, 3.6, 51.5, 101.0, 108.4, m["dark"], 0.3, 1, "lampholder"))  # ESTIMATE
    sheet = fr.block(-222, 222, 31.5, 32.5, 8, 120, m["void"], 0, 1, "fill_front")
    geo.cut(
        sheet, [fr.block(-78, 21, 30, 34, 98.5, 109.3), fr.block(44, 188.6, 30, 34, 83.7, 109.0)]
    )  # the drives reach through it
    out.append(sheet)
    out.append(fr.block(-222, -97, 14, 15, 6.4, 120, m["void"], 0, 1, "fill_grille"))
    return out
