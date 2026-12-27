"""Rear of the Power Macintosh G3 All-in-One: mains recess, security latch and labels on the rear panel; the door of the chassis carrier
with every port, the audio and video card and the three slot covers. Seen from behind the viewer's left is +x. Places: g3aio.sources.md."""

import math

import geo
import ports
from commodore import plate
from machines import g3aio_case as case
from machines import g3aio_form as f
from machines import g3aio_milk as milk
from parts import mark

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

Y = f.REAR
SEAT = Y - 10.0  # sheet the ports stand on
LEFT = (-1, 0, 0)
DOOR = (150.3, 94.0, 269.0)
#         x, z on the logic board's edge
PORTS = {
    "scsi": (98.0, 133.0),
    "adb": (52.0, 134.0),
    "ether": (33.0, 133.0),
    "printer": (11.0, 148.4),
    "modem": (11.0, 133.6),
    "video": (-18.0, 133.0),
}
CARD = (-33.0, 226.0, 40.0, 104.0)  # left and upper edge as seen from behind, width, height
COVERS = (-89.6, -109.9, -130.2)
INLET, SWITCH = (milk.SPOON, 326.0), (milk.SPOON, 353.0)
WELL = Y - 17.0  # floor of the mains recess
BOSSES = ((83.0, 249.0), (-83.0, 249.0))
PLUG_OUT = 50.0


def on_card(u, v):
    """A place on the card's plate, millimetres from its left and upper edge."""
    return CARD[0] - u, CARD[1] - v


def spoon(shrink=0.0, foot=268.0, n=24):
    """Outline of the mains recess with the start of the cord's groove."""
    zs = [378.0 - (378.0 - foot) * (0.5 - 0.5 * math.cos(math.pi * i / n)) if i < n else foot for i in range(n + 1)]
    half = [max(0.06, milk.spoon_half(z) * (1 - shrink)) for z in zs]
    zs = [z - (z - 335) * shrink * 0.5 if z > 300 else z for z in zs]
    return [(milk.SPOON + h, z) for h, z in zip(half, zs, strict=True)] + [
        (milk.SPOON - h, z) for h, z in reversed(list(zip(half, zs, strict=True)))
    ]


def half_moon(shrink=0.0, n=14):
    r, h = 31.5 - shrink, 20.0 - shrink * 1.4
    top = [
        (64 + r * math.cos(math.pi * i / n), 275.6 + shrink * 0.7 + h * math.sin(math.pi * i / n) ** 0.9)
        for i in range(n + 1)
    ]
    return top


def panel(m, arts):
    ob = case.back(m)
    ob.name = "rearpanel"
    geo.cut(ob, [geo.box("c", (302.4, 60, 190), (0, Y, 80), None, 0)], m["milk"])
    geo.cut(ob, [geo.prism("c", spoon(foot=262.0), "y", Y - 9, Y + 9, None)], m["milk"])
    geo.cut(ob, [geo.prism("c", half_moon(), "y", Y - 5, Y + 9, None)], m["milk"])
    milk.lay([ob], "rear")
    p = [ob]
    rings = [spoon(k) for k in (0.0, 0.05, 0.16, 0.24)]
    bowl = geo.loft(
        "bowl", [geo.xz(q, y) for q, y in zip(rings, (Y, Y - 1.6, Y - 11, WELL), strict=True)], m["glow"], False, True
    )
    p.append(bowl)
    p.append(
        geo.loft(
            "moon", [geo.xz(half_moon(q), y) for q, y in ((0, Y), (1.0, Y - 1.2), (3.6, Y - 9))], m["glow"], False, True
        )
    )
    for x in (57.6, 66.0, 73.4):  # latch between two posts
        p.append(
            geo.box(
                "latch",
                (2.0 if x != 66.0 else 3.4, 9.4, 21 if x != 66.0 else 15),
                (x - 1.6, Y - 4.8, 275),
                m["glow"],
                0.4,
                1,
            )
        )
    p.append(mark(m, arts, "r_chain", 6.4, (64, Y + 0.1, 303), LEFT))
    x0, x1, z0, z1 = -152.0, 24.0, 278.0, 335.0
    p.append(plate(m, arts, "rating", 113, 52, (-94.5, Y + 0.14, 306.5), LEFT))
    p.append(plate(m, arts, "barcode", 58, 19, (-4.6, Y + 0.14, 322), LEFT))
    ring = [geo.rrect(x1 - x0 - 2 * s, z1 - z0 - 2 * s, 3.0, 3, (x0 + x1) / 2, (z0 + z1) / 2) for s in (0, 0.5, 1.0)]
    p.append(
        geo.loft(
            "labelrim",
            [geo.xz(q, y) for q, y in zip(ring, (Y - 0.1, Y + 0.5, Y - 0.1), strict=True)],
            m["mist"],
            False,
            False,
        )
    )
    return [*p, *mains(m)]


def mains(m):
    """Inlet and rocker switch of the power supply: they belong to it and look out through the recess."""
    x, z = INLET
    y = WELL + 1.0
    p = [geo.box("inletplate", (25.0, 1.2, 60), (x, WELL + 0.4, 308), m["steel"], 0)]
    body = geo.box("inlet", (29.4, 9, 21.4), (0, y + 2.5, -10.7), m["iec"], 0.6, 1)
    geo.cut(body, [geo.prism("c", ports.iec_outline(24.6, 16.8, 5.0), "y", y + 1.5, y + 20, None)], m["iecfloor"])
    q = [body, *ports.blades(m, 0, 0, y + 13.0)]
    for o in q:
        geo.move(o, (x, 0, z), (0, -90, 0))
    p += q
    sx, sz = SWITCH
    fr = geo.box("switch", (22, 7, 18.6), (sx, y + 2.6, sz - 9.3), m["iec"], 0.6, 1)
    geo.cut(fr, [geo.box("c", (18, 9, 13.4), (sx, y + 7, sz - 6.7), None, 0)], m["gap"])
    rock = geo.prism(
        "switchkey",
        [
            (sx + 8.7, y + 1),
            (sx + 8.7, y + 5.4),
            (sx, y + 5.0),
            (sx - 5.6, y + 6.6),
            (sx - 8.7, y + 7.2),
            (sx - 8.7, y + 1),
        ],
        "z",
        sz - 6.4,
        sz + 6.4,
        m["iecfloor"],
        0.3,
        1,
    )
    p += [fr, rock]
    p.append(geo.box("switchmark", (0.7, 0.1, 4.6), (sx + 5.4, y + 5.3, sz - 2.3), m["gap"], 0))
    ring = [geo.xz([(px * k, pz * 1.2 * k) for px, pz in ports.circle(2.0, 14)], 0) for k in (1.0, 0.68)]
    p.append(geo.move(geo.loft("switchmark", ring, m["gap"], False, False), (sx - 3.9, y + 6.24, sz), (0, 0, -15.8)))
    return p


def rounded_cut():
    return ports.rounded(milk.CUT, 5.0, 3)


def carrier_door(m, arts):
    """Translucent door of the chassis carrier with its recesses."""
    hw, z0, z1 = DOOR
    cz = (z0 + z1) / 2
    slab = geo.loft(
        "cdoor",
        [
            geo.xz(geo.rrect(2 * hw - 2 * s, z1 - z0 - 2 * s, 1.6, 3, 0, cz), y)
            for s, y in ((1.6, Y - 2.2), (0, Y - 2.2), (0, Y - 0.6), (0.6, Y))
        ],
        m["milk"],
        True,
        True,
    )
    geo.cut(slab, [geo.prism("c", rounded_cut(), "y", Y - 9, Y + 9, None)], m["milk"])
    gx = milk.SPOON
    geo.cut(slab, [geo.box("c", (8.6, 30, 130), (gx, Y, 158), None, 0)], m["milk"])
    for x, z in BOSSES:
        geo.cut(slab, [geo.cylinder("c", 6.8, Y - 9, Y + 9, "y", None, (x, z), 18)], m["milk"])
    milk.lay([slab], "door")
    p = [slab]
    flange = [geo.xz(geo.rrect(2 * hw - 0.6, z1 - z0 - 0.6, 1.4, 3, 0, cz), y) for y in (Y - 2, Y - 13)]
    p.append(geo.loft("cflange", flange, m["mist"], False, False))
    p.append(geo.loft("cwall", [geo.xz(rounded_cut(), y) for y in (Y - 0.4, SEAT)], m["mist"], False, False))
    u = [(gx + 4.3, Y - 0.6), (gx + 4.3, Y - 9), (gx - 4.3, Y - 9), (gx - 4.3, Y - 0.6)]
    p.append(
        geo.prism(
            "groove",
            [(gx + 5, Y - 0.8), (gx + 5, Y - 10), (gx - 5, Y - 10), (gx - 5, Y - 0.8), *reversed(u)],
            "z",
            150,
            268.6,
            m["glow"],
        )
    )
    for x, z in BOSSES:
        p.append(
            ports.turned(
                "cboss",
                [
                    (ports.circle(r, 18), y)
                    for r, y in ((8.6, Y - 0.05), (8.2, Y + 0.9), (7.0, Y + 0.9), (6.4, Y - 7), (0.8, Y - 7.1))
                ],
                m["mist"],
                x,
                z,
            )
        )
        p += ports.screw({**m, "steel": m["steel"]}, arts, x, z, Y - 7, 4.0, 2.6)
    return p


def sheet(m):
    """Rear sheet of the chassis carrier, with openings for the slots and the card."""
    ob = geo.box("csheet", (300, 1.0, 171), (0, SEAT - 0.5, 97), m["plain"], 0)
    holes = [geo.box("c", (17.4, 9, 91), (x, SEAT, 131.5), None, 0) for x in COVERS]
    cx, cz = CARD[0] - CARD[2] / 2, CARD[1] - CARD[3] / 2
    holes.append(geo.box("c", (CARD[2] - 2, 9, CARD[3] - 4), (cx, SEAT, cz - CARD[3] / 2 + 2), None, 0))
    geo.cut(ob, holes, m["plain"])
    return ob


def rca(m, x, z, colour):
    y = SEAT + 1.0
    c = ports.circle
    return [ports.turned("rca", [(c(4.7, 14), y), (c(4.7, 14), y + 1.2), (c(4.1, 14), y + 1.3), (c(4.1, 14), y + 7.4), (c(3.7, 14), y + 7.7), (c(3.3, 14), y + 7.7), (c(3.3, 14), y + 6.8)], m["steel"], x, z),
            ports.turned("rcain", [(c(3.3, 14), y + 6.8), (c(1.7, 14), y + 6.6)], m[colour], x, z),
            ports.turned("rcahole", [(c(1.7, 14), y + 6.6), (c(1.6, 14), y + 1)], m["void"], x, z, False, True)]  # fmt: skip


def card(m, arts):
    """Plate of the audio and video card: composite sockets, S-video, the blank of the modem, sound out and microphone."""
    x0, z0, w, h = CARD
    cx, cz = x0 - w / 2, z0 - h / 2
    p = [
        geo.box("cardplate", (w, 1.0, h), (cx, SEAT + 0.5, cz - h / 2), m["white"], 0),
        plate(m, arts, "cardface", w, h, (cx, SEAT + 1.06, cz), LEFT),
    ]
    for v, c in ((8.6, "red"), (23.6, "white"), (38.3, "yellow")):
        for u in (8.6, 23.6):
            p += rca(m, *on_card(u, v), c)
    m2 = {**m, "print": m["plate"]}
    for u in (14.0, 29.2):
        x, z = on_card(u, 54.4)
        p += ports.minidin(m2, arts, x, z, SEAT + 2.1, "din4d", 4.75, 0.7)
    for u in (15.4, 28.6):
        x, z = on_card(u, 98.8)
        p += ports.jack({**m, "black": m["void"]}, x, z, SEAT + 2.6, 4.0, 1.9, 1.2, "smoke")
    for u, v in ((16.1, 16.2), (16.1, 31.0)):
        x, z = on_card(u, v)
        p += ports.screw(m, arts, x, z, SEAT + 1.0, 2.6, 1.4)
    return p


def board_ports(m, arts):
    m2 = {**m, "print": m["plate"], "dark": m["black"]}
    y = SEAT - 0.4
    p = [*ports.dsub(m2, arts, 25, *PORTS["scsi"], y, "db25"), *ports.dsub(m2, arts, 15, *PORTS["video"], y, "db15")]
    p += ports.minidin(m2, arts, *PORTS["adb"], SEAT + 1.2, "din4")
    for n in ("printer", "modem"):
        p += ports.minidin(m2, arts, *PORTS[n], SEAT + 1.2, "din8")
    p += ports.rj45({**m, "steel": m["black"], "black": m["void"]}, *PORTS["ether"], SEAT + 3.2, 14.6, 14.0)
    x, z = PORTS["ether"]
    p.append(
        geo.loft(
            "rjcan",
            [
                geo.xz(geo.rrect(w, h, 0.6, 1, x, z), yy)
                for w, h, yy in ((16.8, 16.0, SEAT), (16.8, 16.0, SEAT + 3.4), (15.0, 14.2, SEAT + 3.4))
            ],
            m["steel"],
            False,
            False,
        )
    )
    for n, icon, dz in (
        ("scsi", "r_scsi", 11),
        ("adb", "r_adb", 10.4),
        ("ether", "r_ether", 12.4),
        ("video", "r_video", 11),
    ):
        x, z = PORTS[n]
        p.append(mark(m, arts, icon, 5.2, (x, SEAT + 0.08, z + dz), LEFT))
    for n in ("printer", "modem"):
        x, z = PORTS[n]
        p.append(mark(m, arts, "r_" + n, 5.0, (x + 9.4, SEAT + 0.08, z), LEFT))
    return p


def covers(m):
    p = []
    for x in COVERS:
        p.append(geo.box("cover", (18.6, 0.9, 93), (x, SEAT + 0.45, 130.4), m["white"], 0.2, 1))
        loops = [
            geo.xz(geo.rrect(w, h, r, 4, x, 177), y)
            for w, h, r, y in ((11.4, 80, 5, SEAT + 0.9), (10.4, 79, 4.6, SEAT + 1.7), (8.6, 77, 4, SEAT + 1.9))
        ]
        p.append(geo.loft("cover", loops, m["white"], False, True))
        p.append(geo.box("covertab", (18.6, 8, 0.9), (x, SEAT - 3.4, 223), m["steel"], 0))
        p.append(
            ports.turned(
                "tabscrew",
                [
                    (ports.circle(2.6, 8), SEAT + 1),
                    (ports.circle(2.6, 8), SEAT + 4),
                    (ports.circle(1.6, 8), SEAT + 4.4),
                ],
                m["gold"],
                x + 7.6,
                221.4,
                False,
                True,
            )
        )
    return p


def carrier(m, arts):
    """All that stays with the chassis carrier when it is pulled out."""
    return [*carrier_door(m, arts), sheet(m), *board_ports(m, arts), *card(m, arts), *covers(m)]


def tub_screws(m, arts):
    out = []
    for x in (112.0, -112.0):
        out += ports.screw(m, arts, x, 76.0, 436.2, 3.4, 2.2)
    return out
