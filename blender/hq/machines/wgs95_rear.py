"""Rear face of the Apple Workgroup Server 95 with every port, in the tower's own frame (wgs95_case.py), seen from +y.
The port column stands upright along the logic board: connectors are built upright round x = z = 0 and turned a quarter, so that
their upper side looks away from the board, to the viewer's left (+x). Positions: wgs95.sources.md."""

import math

import geo
import ports
from commodore import plate
from machines.wgs95_case import YR
from parts import mark

DEEP = 221.0  # the sunk panel of the ports and slots
RECESS = [(-96.0, 17.6), (47.0, 17.6), (47.0, 217.0), (-47.0, 217.0), (-47.0, 340.0), (-96.0, 340.0)]
CX = -77.2
PORTS = {
    "video": 294.0,
    "ether": 255.8,
    "scsi": 210.9,
    "modem": 172.7,
    "printer": 154.5,
    "adb": 129.7,
    "left": 108.3,
    "right": 87.0,
    "mic": 65.3,
    "speaker": 47.2,
}
INLET, OUTLET = (21.8, 200.0), (-17.9, 202.6)
SLOTS = (133.2, 110.6, 88.6, 66.6, 44.8)  # the PDS card looks out of the topmost
SX0, SX1 = -59.0, 18.0
TOP = (-96.0, 69.4, 346.4, 464.0)  # upper grille
PSU = (-35.4, 62.0, 227.6, 337.0)
BOW = 4.0


def turn(parts, z, x=CX, deg=90):
    for o in parts:
        geo.move(o, (x, 0, z), (0, deg, 0))
    return parts


def arch(r, top=None):
    """Round towards the board, square away from it."""
    top = top or r - 0.6
    return [(r, top - 1.4), (r - 1.4, top), (-r + 1.4, top), (-r, top - 1.4)] + [
        (r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(180, 361, 20)
    ]


def grow(pts, d):
    """The L of the recess with every wall moved out by d."""
    sx = {-96.0: -96.0 - d, 47.0: 47.0 + d, -47.0: -47.0 + d}
    sz = {17.6: 17.6 - d, 217.0: 217.0 + d, 340.0: 340.0 + d}
    return [(sx[x], sz[z]) for x, z in pts]


def openings(housing, m):
    """Cut the rear wall of the housing."""
    k = m["case"]
    geo.cut(housing, [geo.prism("c", grow(RECESS, 1.0), "y", YR - 20, YR + 9, None)], k)
    x0, x1, z0, z1 = TOP
    geo.cut(housing, [geo.box("c", (x1 - x0, 30, z1 - z0), ((x0 + x1) / 2, YR, z0), None, 0)], k)
    x0, x1, z0, z1 = PSU
    geo.cut(housing, [geo.box("c", (x1 - x0, 30, z1 - z0), ((x0 + x1) / 2, YR, z0), None, 0)], k)
    geo.cut(housing, [geo.box("c", (10.6, 20, 3.3), (60.3, YR, 41.0 + 7.8 * i - 1.6), None, 0) for i in range(21)], k)
    geo.cut(housing, [geo.box("c", (5.8, 20, 19), (57.9, YR, 14.6), None, 0)], k)


def recess(m):
    k = m["case"]
    ob = geo.prism("recess", grow(RECESS, 1.2), "y", DEEP - 2.6, YR - 0.02, k)
    geo.cut(ob, [geo.prism("c", RECESS, "y", DEEP, YR + 9, None)], k)
    holes = {
        "video": geo.rrect(41.4, 14.0, 2.6, 2),
        "scsi": geo.rrect(55.2, 14.0, 2.6, 2),
        "ether": geo.rrect(29.0, 13.6, 1.2, 2),
        "mic": arch(6.2),
        "speaker": arch(6.2),
        "left": arch(7.6),
        "right": arch(7.6),
    }
    tools = []
    for n, z in PORTS.items():
        tools += turn([geo.prism("c", holes.get(n, arch(7.0)), "y", DEEP - 9, DEEP + 5, None)], z)
    geo.cut(ob, tools, k)
    geo.cut(
        ob,
        [
            geo.prism("c", geo.rrect(w, h, 1.4, 2, *q), "y", DEEP - 9, DEEP + 5, None)
            for q, w, h in ((INLET, 26.6, 19.6), (OUTLET, 32.0, 24.6))
        ],
        k,
    )
    geo.cut(ob, [geo.box("c", (SX1 - SX0, 14, 16.4), ((SX0 + SX1) / 2, DEEP, z - 8.2), None, 0) for z in SLOTS], k)
    return ob


def bars(m):
    """Upper grille: 13 rows of 11 openings round the rating label; the lowest row is closed."""
    k, p = m["case"], []
    x0, x1, z0, z1 = TOP
    cw, rh = (x1 - x0) / 11, (z1 - z0 + 3.6) / 13
    for i in range(1, 13):
        p.append(geo.box("bar", (x1 - x0, 2.9, 3.8), ((x0 + x1) / 2, YR - 1.45, z0 - 3.8 + rh * i), k, 0))
    for i in range(1, 11):
        p.append(geo.box("rib", (2.3, 2.5, z1 - z0), (x0 + cw * i, YR - 1.65, z0), k, 0))
    p.append(geo.box("labelback", (43.6, 3.0, 70.6), (-15.4, YR - 1.4, z0 - 0.2), k, 0.3, 1))
    p.append(geo.box("closed", (x1 - x0 + 2, 1.0, rh), ((x0 + x1) / 2, YR - 3.4, z0 - 1), k, 0))
    p.append(geo.box("fill_top", (x1 - x0 + 4, 0.6, z1 - z0 + 2), ((x0 + x1) / 2, YR - 9, z0 - 1), m["void"], 0))
    return p


def psu_grille(m, arts):
    """Bowed bars in front of the power supply."""
    k, p = m["case"], []
    x0, x1, z0, z1 = PSU
    cx, hw, n = (x0 + x1) / 2, (x1 - x0) / 2, 8
    xs = [x0 - 3 + (x1 - x0 + 6) * i / n for i in range(n + 1)]

    def y(x):
        return YR - 0.6 + (BOW + 0.6) * (1 - ((x - cx) / (hw + 3)) ** 2)

    pitch = (z1 - z0 + 2.6) / 15
    for i in range(16):
        z = z0 - 2.6 + pitch * i
        pts = [(x, y(x)) for x in xs] + [(x, y(x) - 3.4) for x in reversed(xs)]
        ob = geo.prism("psubar", pts, "z", z, z + 2.6, k)
        p.append(ob)
    for i in range(1, 10):
        x = x0 + (x1 - x0) * i / 10
        p.append(geo.box("psurib", (2.0, 2.4, z1 - z0), (x, y(x) - 2.0, z0), k, 0))
    p.append(plate(m, arts, "psuback", x1 - x0 + 6, z1 - z0 + 4, (cx, YR - 8, (z0 + z1) / 2), (-1, 0, 0)))
    p[-1].name = "fill_psu"
    return p


def slots(m, arts):
    """Blank covers of the five NuBus openings; the PDS card's SCSI socket sits in the topmost."""
    k, p = m["case"], []
    # the raised block beside the openings, with the label field
    p.append(geo.box("slotblock", (26.6, 21, 139), (33.4, DEEP + 9.5, 19.4), k, 1.4, 2))
    p.append(geo.box("slotstep", (9.4, 10, 26), (15.6, DEEP + 4, 146), k, 1.0, 2))
    for i, z in enumerate(SLOTS):
        w = SX1 - SX0
        c = (SX0 + SX1) / 2
        if i == 0:
            p.append(geo.box("bracket", (w + 0.6, 1.0, 17.4), (c, DEEP - 1.6, z - 8.7), m["steel"], 0))
            q = ports.dsub({**m, "dark": m["black"], "print": m["plate"]}, arts, 25, 0, 0, DEEP - 1.2, "db25")
            for o in q:
                geo.move(o, (c - 2, 0, z))
            p += q
            continue
        p.append(geo.box("slotcover", (w - 9.6, 2.6, 17.0), (c - 5, DEEP + 0.7, z - 8.5), k, 0.9, 2))
        p.append(geo.box("slotpull", (9.4, 7.4, 17.6), (SX1 - 4.4, DEEP + 2.6, z - 8.8), k, 2.0, 2))
    p.append(geo.box("fill_slots", (84, 0.6, 118), (-20, DEEP - 9, 30), m["void"], 0))
    return p


def coupler(m, at, w, h, outlet):
    """Mains connector in its opening, earth up as in the photo."""
    x, z = at
    y = DEEP - 1.4
    f = ports.iec_outline(w - 2.6, h - 2.6, 5.4, down=False)
    p = [geo.prism("iecbody", geo.rrect(w + 0.6, h + 0.6, 1.4, 2), "y", y - 9, y + 1.0, m["iec"])]
    if outlet:
        geo.cut(p[0], [geo.prism("c", f, "y", y - 4, y + 5, None)], m["iec"])
        n = ports.iec_outline(w - 7.4, h - 7.0, 4.4, down=False)
        p.append(ports.turned("iecnose", [(n, y - 4.4), (n, y + 0.4)], m["iec"], 0, 0, False, True))
        for dx, dz in ((-7, -2.0), (7, -2.0), (0, 2.6)):
            p.append(geo.box("iecslot", (2.2, 0.3, 4.6), (dx, y + 0.36, dz - 2.3), m["void"], 0))
    else:
        geo.cut(p[0], [geo.prism("c", f, "y", y - 8.4, y + 5, None)], m["iec"])
        for dx, dz in ((-7, -2.0), (7, -2.0), (0, 2.6)):
            p.append(geo.box("blade", (2.0, 7.4, 4.0), (dx, y - 4.6, dz - 2.0), m["steel"], 0.4, 1))
    for o in p:
        geo.move(o, (x, 0, z))
    return p


def rca(m, colour):
    y = DEEP - 2.4
    ring = [
        (ports.circle(4.1, 18), y - 3),
        (ports.circle(4.1, 18), y + 7.2),
        (ports.circle(3.3, 18), y + 7.2),
        (ports.circle(3.3, 18), y + 3),
    ]
    return [geo.box("rcaplate", (15.4, 1.0, 14.4), (0, y - 1.2, -8.0), m["chrome"], 0), ports.turned("rcashell", ring, m["chrome"]),
            ports.turned("rcaring", [(ports.circle(3.3, 18), y + 6.2), (ports.circle(1.5, 18), y + 6.2), (ports.circle(1.5, 18), y + 1)], m[colour]),
            ports.plate("rcahole", ports.circle(1.55, 12), 0, 0, y + 1.4, m["void"])]  # fmt: skip


def sockets(m, arts):
    p = []
    m = {**m, "print": m["plate"], "dark": m["black"]}
    chrome = {**m, "steel": m["chrome"]}
    seat = DEEP - 3.4
    frame = geo.prism("portframe", geo.rrect(18.6, 134.4, 1.4, 2, -77.0, 249.0), "y", DEEP - 0.4, DEEP + 0.5, m["case"])
    geo.cut(
        frame, [geo.prism("c", geo.rrect(17.4, 133.2, 1.0, 2, -77.0, 249.0), "y", DEEP - 3, DEEP + 3, None)], m["case"]
    )
    p.append(frame)
    p += turn(ports.dsub(m, arts, 15, 0, 0, seat, "db15"), PORTS["video"])
    p += turn(ports.dsub(m, arts, 25, 0, 0, seat, "db25"), PORTS["scsi"])
    for n, w in (("video", 45), ("scsi", 59)):
        p += turn([geo.box("shield", (w, 0.6, 16), (0, seat - 0.3, -8), m["chrome"], 0)], PORTS[n])
    for n, a in (("modem", "din8"), ("printer", "din8"), ("adb", "din4")):
        p += turn(ports.minidin(chrome, arts, 0, 0, seat + 1.6, a), PORTS[n])
        p += turn([geo.box("shield", (16, 0.6, 16), (0, seat - 0.9, -8), m["chrome"], 0)], PORTS[n])
    p += turn(rca(m, "white"), PORTS["left"])
    p += turn(rca(m, "red"), PORTS["right"])
    for n in ("mic", "speaker"):
        p += turn(ports.jack(chrome, 0, 0, seat, 4.3, 1.9, 3.0, "steel"), PORTS[n])
        p += turn(
            [
                geo.box("shield", (14, 0.6, 14), (0, seat - 0.9, -7), m["black"], 0),
                geo.box("jackbody", (9.4, 2, 9.4), (0, seat - 0.4, -4.7), m["chrome"], 0),
            ],
            PORTS[n],
        )
    y = seat + 0.6
    q = [
        geo.box("shield", (31, 0.8, 16), (0, y - 2.0, -8), m["chrome"], 0),
        geo.box("ebody", (20, 3.4, 9.4), (0, y - 0.4, -4.7), m["black"], 0.4, 1),
    ]
    q.append(
        ports.turned(
            "eshell",
            [
                (ports.dshape(18.2, 6.6, 1.2), y),
                (ports.dshape(18.2, 6.6, 1.2), y + 3.4),
                (ports.dshape(17.2, 5.6, 1.0), y + 3.4),
                (ports.dshape(17.2, 5.6, 1.0), y),
            ],
            m["chrome"],
        )
    )
    q.append(
        ports.plate("eface", ports.dshape(17.2, 5.6, 1.0), 0, 0, y + 2.4, m["plate"], arts["aaui"][0], (17.4, 5.8))
    )
    for s in (-1, 1):
        for dz in (-3.0, 1.0):
            q.append(geo.box("elatch", (1.5, 5, 2.0), (s * 10.9, y + 0.4, dz), m["chrome"], 0.2, 1))
        q.append(geo.cylinder("epost", 1.5, y - 2, y + 1.4, "y", m["black"], (s * 12.6, 0), 10))
    return p + turn(q, PORTS["ether"])


def marks(m, arts):
    left, p = (-1, 0, 0), []
    y = DEEP + 0.06
    for n, x, s in (
        ("video", -58.4, 8.6),
        ("ether", -58.4, 7.4),
        ("scsi", -58.4, 8.2),
        ("modem", -63.2, 7.0),
        ("printer", -63.2, 7.0),
        ("adb", -63.6, 6.6),
        ("left", -63.6, 6.0),
        ("right", -63.6, 6.0),
        ("mic", -64.0, 6.0),
        ("speaker", -64.0, 6.4),
    ):
        p.append(mark(m, arts, "q_" + ("linein" if n in ("left", "right") else n), s, (x, y, PORTS[n]), left))
    p.append(mark(m, arts, "q_wave", 7.4, (INLET[0], y, 181.4), left))
    p.append(mark(m, arts, "w_mains", 5.0, (OUTLET[0], y, 181.8), left))
    p.append(mark(m, arts, "q_chain", 6.6, (64.6, YR + 0.06, 27.0), left))
    p.append(plate(m, arts, "rating", 42.4, 69.0, (-15.4, YR + 0.16, 381.4), left))
    p.append(plate(m, arts, "serial", 17.6, 46.0, (33.4, DEEP + 20.06, 79.4), left))
    p.append(
        ports.turned(
            "screw",
            [(ports.circle(3.9, 14), YR - 0.4), (ports.circle(3.9, 14), YR + 0.5), (ports.circle(2.6, 14), YR + 1.2)],
            m["steel"],
            66.4,
            211.4,
            False,
            True,
        )
    )
    p += [
        geo.box("screwx", (3.4, 0.1, 0.8), (66.4, YR + 1.24, 211.0), m["gap"], 0),
        geo.box("screwx", (0.8, 0.1, 3.4), (66.4, YR + 1.24, 209.7), m["gap"], 0),
    ]
    p.append(geo.box("locktab", (4.0, 1.4, 17), (57.4, YR - 6, 15.4), m["steel"], 0))
    p.append(geo.box("fill_vent", (18, 0.6, 190), (60, YR - 8, 10), m["void"], 0))
    return p


def panel(m, arts):
    return [
        recess(m),
        *bars(m),
        *psu_grille(m, arts),
        *slots(m, arts),
        *coupler(m, INLET, 26.6, 19.6, False),
        *coupler(m, OUTLET, 32.0, 24.6, True),
        *sockets(m, arts),
        *marks(m, arts),
    ]
