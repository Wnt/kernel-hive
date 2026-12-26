"""Front of the first ProLiant DL380, measured from Compaq's vector drawing (Setup and Installation Guide, figure 1-2: 482.6 mm
between the edges of the plate), depths from figure 1-5, whose parallel projection was solved from known points.

Frame of the server: x 0 in the middle, y 0 at the face of the front plate, z 0 at its lower edge, millimetres.
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines.dim8100_live import tag

W, H = 482.6, 131.0
THICK = 2.6
BAY = (-206.8, -83.3, 7.4, 120.9)  # of the hot-plug drives
SCREWS = [
    (-212.4, 114.9),
    (-212.4, 12.7),
    (102.2, 121.8),
    (102.2, 5.5),
    (198.7, 122.1),
    (198.7, 5.7),
    (-72.9, 91.0),
    (-78.0, 12.7),
]
LID_KNOBS = [(-71.3, 118.8), (175.9, 118.9), (204.9, 53.2)]
RACK_KNOBS = [(-233.85, 64.0), (232.65, 64.0)]
HANDLES = [(-237.5, -224.7), (223.4, 236.2)]
LAMPS = [("power", 72.7), ("hd", 55.1), ("link", 43.4), ("net", 31.7)]
PX = 171.0  # middle of the oval panel


def outline():
    """Plate with its two rack notches."""
    r = 8.8
    arc = [math.pi * i / 8 for i in range(9)]
    right = [(W / 2, 12.6), *[(232.4 - r * math.sin(a), 21.4 - r * math.cos(a)) for a in arc], (W / 2, 30.2)]
    left = [(-x, z) for x, z in reversed(right)]
    return [(-W / 2, 0), (W / 2, 0), *right, (W / 2, H), (-W / 2, H), *left]


def media_hole():
    """Opening of the middle bay: its edges step out by about a millimetre at three places on each side."""
    a, b, d = -62.4, 87.6, 1.1
    steps = [(9.9, 22.1), (57.9, 70.1), (106.5, 118.7)]
    left = [(a, 2.6)]
    for p, q in steps:
        left += [(a, p), (a - d, p), (a - d, q), (a, q)]
    left.append((a, 121.4))
    return left + [(a + b - x, z) for x, z in reversed(left)]


def slot_hole():
    return [
        (134.4, 19.8),
        (139.8, 19.8),
        (139.8, 47.2),
        (141.4, 47.2),
        (141.4, 83.8),
        (139.8, 83.8),
        (139.8, 111.2),
        (134.4, 111.2),
        (134.4, 83.8),
        (131.4, 83.8),
        (131.4, 47.2),
        (134.4, 47.2),
    ]


def plate(m, arts):
    k = m["opal"]
    holes = [
        kit.rect(*BAY),
        media_hole(),
        slot_hole(),
        kit.rect(121.6, 130.2, 27.9, 46.6, 4.2, 3),
        kit.disc(125.9, 93.2, 3.2, 12),
    ]
    holes += [kit.disc(x, z, 6.85, 20) for x, z in LID_KNOBS] + [kit.disc(x, z, 7.25, 20) for x, z in RACK_KNOBS]
    holes += [kit.disc(x, z, 2.1, 10) for x, z in SCREWS]
    out = [kit.sheet("front", outline(), holes, 0, THICK, k, back=True)]
    out += [kit.block("seat", x - 2.4, x + 2.4, 1.4, THICK, z - 2.4, z + 2.4, m["silver"]) for x, z in SCREWS]
    w = 31.6
    z = 125.9
    out.append(
        geo.decal(
            "logo",
            w,
            w / arts["compaq"][1],
            (-163.8, -0.08, z - 0.3),
            (1, 0, 0),
            (0, 0, 1),
            m["decal"],
            arts["compaq"][0],
        )
    )
    h = 4.4
    out.append(
        geo.decal(
            "name",
            h * arts["proliant"][1],
            h,
            (-146.0 + h * arts["proliant"][1] / 2, -0.08, z),
            (1, 0, 0),
            (0, 0, 1),
            m["decal"],
            arts["proliant"][0],
        )
    )
    return out


def knob(m, x, z, r=5.65, y0=-3.2, y1=-13.2):
    """Knurled thumbscrew on its shank, seen through the wider hole of the plate."""
    n = 32

    def ring(r, y, deep=0.0):
        return geo.xz(
            [
                (
                    x + (r - deep * (i % 2)) * math.cos(2 * math.pi * i / n),
                    z + (r - deep * (i % 2)) * math.sin(2 * math.pi * i / n),
                )
                for i in range(n)
            ],
            y,
        )

    ob = geo.loft(
        "knob",
        [
            ring(3.2, 4.4),
            ring(3.2, y0),
            ring(r - 0.6, y0),
            ring(r, y0 - 0.5, 0.55),
            ring(r, y1 + 1.2, 0.55),
            ring(r - 1.1, y1),
        ],
        m["steel"],
        False,
        True,
    )
    geo.shade(ob, math.radians(24))
    return [ob, geo.cylinder("knobseat", 7.6, 4.2, 5.0, "y", m["silver"], (x, z), 16, 0)]


def handle(m, x0, x1):
    outer = [
        (0.0, 129.0),
        (-6.0, 127.8),
        (-13.5, 124.6),
        (-19.8, 119.8),
        (-24.8, 113.4),
        (-28.1, 106.0),
        (-29.5, 98.6),
        (-28.6, 91.0),
        (-25.6, 84.2),
        (-20.2, 78.6),
        (-12.6, 75.0),
        (0.0, 73.4),
    ]
    inner = [
        (0.0, 89.4),
        (-9.0, 89.6),
        (-15.6, 91.0),
        (-20.2, 94.4),
        (-22.4, 99.0),
        (-21.4, 105.0),
        (-18.0, 111.0),
        (-12.8, 115.6),
        (-6.4, 117.6),
        (0.0, 117.8),
    ]
    ob = geo.prism("handle", outer + inner, "x", x0, x1, m["chrome"], 0.8, 1)
    geo.shade(ob, math.radians(35))
    return ob


def blank(m, z0, ribs):
    """Ribbed cover of a half-height bay; `ribs` are the (low, high) edges of its raised bands."""
    prof = []
    for a, b in ribs:
        prof += [(4.6, a - 0.3), (1.5, a + 0.3), (1.5, b - 0.3), (4.6, b + 0.3)]
    prof[0], prof[-1] = (4.6, ribs[0][0] - 0.3), (1.5, ribs[-1][1])
    prof.insert(0, (4.6, 0.2))
    prof += [(7.5, ribs[-1][1]), (7.5, 0.2)]
    ob = geo.prism("cover", [(y, z0 + z) for y, z in prof], "x", -61.4, 80.4, m["opal"])
    geo.shade(ob, math.radians(20))
    return ob


RIBS_B = [(3.2, 11.6), (15.4, 20.5), (24.3, 29.5), (33.2, 38.4), (42.1, 48.0)]  # above z 51.1
RIBS_A = [(3.6, 12.1), (15.8, 21.0), (24.8, 29.9), (33.7, 38.9), (42.6, 48.4)]  # above z 2.6


def bezel(m):
    """Frame of the slim CD-ROM drive over the two covers; the drive's own front is the front of its tray (proliant380_live)."""
    k = m["opal"]
    out = [kit.sheet("cdframe", kit.rect(-61.4, 80.4, 99.3, 121.1), [kit.rect(-55.4, 71.7, 109.9, 121.0)], 1.5, 6.0, k)]
    out.append(
        kit.sheet("cdstep", kit.rect(-56.6, 72.6, 107.3, 121.05), [kit.rect(-55.4, 71.7, 109.9, 121.0)], 0.9, 1.5, k)
    )
    out.append(kit.block("hole", 57.6, 59.6, 1.44, 1.5, 104.6, 106.6, m["dark"]))
    return out


def media(m):
    out = [blank(m, 51.1, RIBS_B), blank(m, 2.6, RIBS_A), *bezel(m)]
    out.append(kit.block("strip", 80.6, 88.9, 4.2, 5.4, 2.0, 122, m["galv"]))  # edge of the cage beside the covers
    out.append(kit.block("strip", -64.6, -61.4, 7.6, 8.4, 2.0, 122, m["galv"]))
    out.append(kit.block("strip", -62, 82, 7.4, 8.4, 2.0, 5.4, m["galv"]))
    return out


def diskette(m, arts):
    """Slot of the diskette drive that stands upright behind the plate, its lamp and its eject button."""
    y = THICK
    well = kit.block("well", 129.0, 144.8, y, 38, 17.5, 113.5, m["dark"])
    geo.cut(well, [kit.block("c", 130.9, 141.9, y - 1, 37, 19.0, 112.0, None)], m["dark"])
    jaw = [kit.block("jaw", a, b, y + 1.0, y + 9, 19.2, 111.8, m["matt"]) for a, b in ((131.0, 134.9), (139.2, 141.8))]
    lamp = geo.cylinder("lamp", 3.0, 0.6, 5.0, "y", m["print"], (125.9, 93.2), 12, 0.4)
    pill = [
        geo.xz(geo.rrect(5.6 - 2 * d, 15.8 - 2 * d, 2.8 - d, 4, 125.9, 37.2), q)
        for q, d in ((6, 0), (-2.2, 0), (-3.0, 0.6))
    ]
    cap = geo.loft("eject", pill, m["silver"], True, True)
    back = kit.block("behind", 119.5, 128.95, 7.9, 8.7, 25.5, 49, m["dark"])
    out = [well, *jaw, back, *tag("button_fd0", cap)]
    return out + tag("lamp_fd0", kit.paint(lamp, m, arts, "cdlamp"))


def keyhole():
    """Recess round the power button and the first lamp, from the drawing."""
    half = [
        (0, 95.9),
        (6.0, 95.2),
        (10.2, 93.6),
        (12.5, 91.2),
        (13.4, 87.6),
        (12.4, 84.6),
        (9.3, 82.3),
        (8.3, 80.6),
        (8.1, 78.4),
        (8.1, 73.0),
        (7.2, 69.6),
        (5.0, 66.8),
        (2.4, 65.4),
        (0, 65.1),
    ]
    return [(PX + x, z) for x, z in half] + [(PX - x, z) for x, z in reversed(half[1:-1])]


def panel(m, arts):
    """Raised plate, bowed from side to side, with the power button and four lamps in two recesses."""
    k = m["opal"]
    n = 12
    half = 17.15
    loops = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        x, arch = PX + half * t, 1 - t * t
        y = -0.4 - 4.4 * arch
        z0, z1 = 24.2 - 5.4 * arch, 94.0 + 5.5 * arch
        loops.append(
            [
                geo.Vector(p)
                for p in (
                    (x, 1.0, z0 - 1.6 * arch),
                    (x, 1.0, z1 + 1.6 * arch),
                    (x, y + 0.5, z1 + 0.5 * arch),
                    (x, y, z1 - 0.6),
                    (x, y, z0 + 0.6),
                    (x, y + 0.5, z0 - 0.5 * arch),
                )
            ]
        )
    body = geo.loft("panel", loops, k)
    geo.shade(body, math.radians(28))
    lower = geo.rrect(16, 38, 7.9, 5, PX, 43.4)
    geo.cut(body, [geo.prism("c", keyhole(), "y", -8, -0.6, None), geo.prism("c", lower, "y", -8, -0.6, None)], k)
    out = [body]
    pill = [
        geo.xz(geo.rrect(19.0 - 2 * d, 9.7 - 2 * d, 4.8 - d, 5, PX, 88.75), y)
        for y, d in ((-0.7, 0), (-3.0, 0), (-3.7, 0.7))
    ]
    out.append(kit.paint(geo.loft("power", pill, m["print"], False, True), m, arts, "button"))
    dish = [(kit.disc(PX, 88.75, r, 16), y) for r, y in ((3.85, -3.75), (3.5, -3.95), (3.1, -3.75))]
    out.append(kit.paint(geo.loft("power", [geo.xz(p, y) for p, y in dish], m["print"], False, True), m, arts, "rim"))
    for name, z in LAMPS:
        cone = [(kit.disc(PX, z, r, 16), y) for r, y in ((5.6, -0.65), (4.8, -1.5), (4.3, -1.5), (3.3, -0.75))]
        out.append(geo.loft("cone", [geo.xz(p, y) for p, y in cone], k, False, False))
        lens = [(kit.disc(PX, z, r, 14), y) for r, y in ((3.3, -0.75), (2.6, -1.35), (1.2, -1.6))]
        out += tag(
            f"lamp_{name}",
            kit.paint(geo.loft("lamp", [geo.xz(p, y) for p, y in lens], m["print"], False, True), m, arts, "lampoff"),
        )
    return out


def front(m, arts):
    """(what stays when the server opens without tools, thumbscrews of the lid)"""
    out = plate(m, arts) + media(m) + diskette(m, arts) + panel(m, arts)
    out += [handle(m, *h) for h in HANDLES]
    knobs = [o for x, z in LID_KNOBS for o in knob(m, x, z)]
    knobs += [o for x, z in RACK_KNOBS for o in knob(m, x, z, 6.1, -2.4, -16.0)]
    return out + knobs
