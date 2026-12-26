"""Rear of the first ProLiant DL380, measured from Compaq's vector drawing (Setup and Installation Guide, figure 1-4), depths from
figure 1-5. Colours of the connectors as the guide's table names them. Faces look to +Y; x is negative towards the supplies.
"""

import geo
import ports as pt

from machines import dl380g9_kit as kit
from machines.dim8100_live import tag
from machines.proliant380_grille import CENTRE, SLOTS

R = 545.0  # rear plane of the chassis
TOP = 120.7  # where its upper edge bends to the rear
BAY = (-213.0, -82.4, 20.3, 118.8)  # of the two supplies
CARDS = (84.6, 212.4, 40.2, 118.9)  # pocket of the four slot covers
SLOT_Z = [43.3, 63.5, 83.8, 104.0]  # lower edges, slot 1 is the lowest
IO = [
    (191.7, 4.0),
    (191.7, 23.8),
    (-19.0, 23.8),
    (-24.0, 25.6),
    (-26.4, 29.6),
    (-26.8, 37.4),
    (-78.9, 37.4),
    (-78.9, 4.0),
]
SHIELD = R - 1.4  # face of the connectors' own sheet
SOCKETS = {
    "scsi": (157.3, 12.6),
    "vga": (105.2, 14.4),
    "net": (78.2, 15.0),
    "par": (1.0, 15.1),
    "com_a": (-45.0, 15.1),
    "com_b": (-45.0, 30.9),
    "kb": (-71.0, 14.8),
    "ms": (-71.0, 28.1),
}


def sheet(m, arts):
    cx, cz = CENTRE
    holes = [[(cx + x, cz + z) for x, z in p] for p in SLOTS]
    holes = [[(x, min(z, TOP - 0.4)) for x, z in p] for p in holes]
    holes += [pt.rounded(IO, 2.0), kit.rect(*BAY), kit.rect(*CARDS)]
    outer = [(-213.0, 0.8), (213.0, 0.8), (213.0, TOP), (-213.0, TOP)]
    out = [kit.sheet("rear", outer, holes, R, R - 1.2, m["galv"])]
    out.append(kit.block("lip", -213, 213, R - 1.2, R + 14, TOP, TOP + 1.2, m["galv"]))
    for x in (-43.6, -61.35):  # covers of the two openings for more SCSI sockets
        out.append(kit.block("scsiplate", x - 3.7, x + 3.7, R - 0.6, R + 0.5, 67.8, 116.7, m["galv"]))
        out += kit.screw(m, arts, x, 63.3, R, 2.2, 1.1, 10, head="cross")
    return out


def fan(m, arts, x, z, y, r, hub, blades=7, inner="black"):
    """Fan seen through its guard: dark tube, blades and hub, face at y looking to +Y."""
    import math

    out = [
        kit.turned("fill_tube", [(r, y), (r, y - 24)], m["dark"], x, z, 20, False, False),
        kit.turned("fill_disc", [(r + 1, y - 22), (0.5, y - 22)], m["dark"], x, z, 20, False, False),
    ]
    for i in range(blades):
        a = 2 * math.pi * i / blades
        pts = [
            (hub * 0.95, a, y - 3),
            (r * 0.94, a + 0.35, y - 3),
            (r * 0.94, a + 0.95, y - 17),
            (hub * 0.95, a + 0.7, y - 17),
        ]
        out.append(
            geo.face(
                "fill_blade", [(x + q * math.cos(t), d, z + q * math.sin(t)) for q, t, d in pts], (0, 1, 0), m[inner]
            )
        )
    out.append(kit.turned("fill_hub", [(hub, y - 20), (hub, y - 3.4), (hub - 1, y - 2.4)], m[inner], x, z, 18))
    return out


def slots(m, arts):
    """Pocket, four blank covers and the latch of each slot."""
    a, b, c, d = CARDS
    out = [kit.sheet("pocket", kit.rect(a, b, c, d), [], R - 5.6, R - 6.6, m["galv"])]
    out += [
        kit.block("wall", a, a + 0.8, R - 6, R - 0.6, c, d, m["galv"]),
        kit.block("wall", b - 0.8, b, R - 6, R - 0.6, c, d, m["galv"]),
    ]
    out += [kit.block("wall", a, b, R - 6, R - 0.6, z, z + 0.8, m["galv"]) for z in (c, d - 0.8)]
    for i, z in enumerate(SLOT_Z):
        x = 89.7
        cover = kit.sheet("cover", kit.rect(x, 189.6, z, z + 12.7, 0.5), [], R - 1.8, R - 5.6, m["galv"])
        out.append(cover)
        out += latch(m, z)
    return out


def latch(m, z):
    """Plastic latch that holds a card: a rocking bar with a finger piece beside the cover."""
    k = m["black"]
    out = [kit.block("latch", 190.4, 202.4, R - 5.6, R - 1.0, z - 1.2, z + 13.4, k, 0.5)]
    out.append(kit.block("latchrib", 194.4, 197.9, R - 1.2, R + 2.2, z + 1.2, z + 11.0, k, 0.5))
    out += [kit.block("latchend", 192.6, 200.4, R - 1.2, R + 0.8, z + q, z + q + 2.0, k, 0.4) for q in (-0.6, 10.8)]
    out.append(kit.block("latchtab", 203.6, 211.4, R - 5.6, R - 2.4, z - 1.4, z + 12.6, k, 0.5))
    return out


def high_density(m, arts, x, z, y):
    """68-way socket of the external SCSI port with its flange."""
    f = [(23.2, 1.9), (-23.2, 1.9), (-22.1, -1.9), (22.1, -1.9)]
    s = lambda d: pt.rounded([(a + (d if a > 0 else -d), b + (d if b > 0 else -d)) for a, b in f], 0.8 + d * 0.5, 2)  # noqa: E731
    rim = [
        (33.3, 0),
        (32.0, 3.2),
        (28.0, 3.6),
        (22.8, 4.4),
        (-22.8, 4.4),
        (-28, 3.6),
        (-32, 3.2),
        (-33.3, 0),
        (-32, -3.2),
        (-28, -3.6),
        (-22.8, -4.4),
        (22.8, -4.4),
        (28, -3.6),
        (32, -3.2),
    ]
    out = [pt.turned("flange", [(rim, y - 1), (rim, y + 0.8)], m["steel"], x, z, False, True)]
    out.append(
        pt.turned(
            "hdshell",
            [(s(1.6), y + 0.7), (s(1.2), y + 1.4), (s(1.2), y + 5.4), (s(0.1), y + 5.4), (s(0.1), y + 1)],
            m["steel"],
            x,
            z,
        )
    )
    out.append(pt.plate("hdface", s(0.15), x, z, y + 4.4, m["print"], arts["scsi68"][0], (46.6, 4.2)))
    return out + [pt.standoff(m, x + q * 28.6, z, y + 0.6, 4.0, 2.4) for q in (-1, 1)]


def male9(m, arts, x, z, y):
    """Serial port: nine pins in a teal insert."""
    out = pt.dsub(m, arts, 9, x, z, y, male=True)
    for ob in out:
        if ob.name.startswith("dface"):
            kit.paint(ob, m, arts, "sea")
    return out


def io_panel(m, arts):
    """The sheet of the system board with its connectors, seen through the opening of the rear."""
    y = SHIELD
    s = SOCKETS
    grown = [
        (192.6, 3.2),
        (192.6, 24.8),
        (-18, 24.8),
        (-22, 27),
        (-25.6, 31),
        (-25.6, 38.4),
        (-79.8, 38.4),
        (-79.8, 3.2),
    ]
    nx, nz = s["net"]
    out = [kit.sheet("shield", grown, [kit.rect(nx - 7.7, nx + 7.7, nz - 6.6, nz + 6.6)], y, y - 1, m["galv"])]
    out += high_density(m, arts, *s["scsi"], y)
    out += pt.dsub(m, arts, 9, *s["vga"], y, "vga", size=(16.9, 8.3, 24.99))
    out += pt.dsub(m, arts, 25, *s["par"], y, "par")
    out += male9(m, arts, *s["com_a"], y) + male9(m, arts, *s["com_b"], y)
    for ob in pt.rj45(m, nx, nz, y + 0.8, 15.2, 13.0):
        out.append(ob)
    for q, n in ((1, "active"), (-1, "link")):  # guide, figure 1-11: activity at the left, link at the right
        lens = kit.paint(
            kit.block(
                "lamp", nx + q * 5.0 - 1.4, nx + q * 5.0 + 1.4, y + 0.4, y + 1.05, nz + 4.4, nz + 6.0, m["print"], 0.15
            ),
            m,
            arts,
            "supplyoff",
        )
        out += tag(f"lamp_nic_{n}", lens)
    for n, c in (("kb", "purple"), ("ms", "mint")):
        x, z = s[n]
        out += pt.minidin(m, arts, x, z, y + 0.6)
        ring = pt.turned(
            "mdinsert",
            [(pt.circle(6.3, 20), y - 0.6), (pt.circle(6.3, 20), y + 0.9), (pt.circle(5.6, 20), y + 0.9)],
            m["print"],
            x,
            z,
        )
        out.append(kit.paint(ring, m, arts, c))
    out.append(kit.block("boardtab", -10.5, 4.0, y, R + 7, 4.4, 5.6, m["steel"]))
    out.append(kit.block("boardtab", -10.5, 4.0, R + 6, R + 7, 4.4, 7.4, m["steel"], 0.3))
    return out


# --- power supplies ---------------------------------------------------------------------------------------

FACE = R + 3.0  # rear face of a supply
SUPPLY = (-213.0, -148.8, 22.6, 118.4)
LONG = 236.0


def handle(m, arts, x, text=True):
    """Burgundy moulding of a supply: frame round the inlet, bolt and upright lever. x: the lever's middle."""
    p = []
    y = FACE
    lever = [
        (y + 21, 43.4),
        (y + 17, 46.5),
        (y + 17, 101.0),
        (y + 19, 103.5),
        (y + 56, 103.5),
        (y + 57.5, 102.0),
        (y + 57.5, 45.0),
        (y + 56, 43.4),
        (y + 42, 43.4),
        (y + 40, 17.0),
        (y + 33.5, 13.5),
        (y + 32.6, 7.0),
        (y + 26.5, 3.9),
        (y + 24.0, 8.5),
        (y + 27.6, 13.0),
        (y + 24.0, 18.0),
        (y + 21, 30),
    ]
    p.append(geo.prism("arm", lever, "x", x - 2.4, x + 2.4, m["print"], 0.7, 1))
    p.append(kit.block("arm", x - 6.8, x + 6.8, y + 17.6, y + 57.0, 43.8, 103.1, m["print"], 1.0))
    w0, w1 = x + 6.9, x + 41.8  # frame
    ring = kit.sheet(
        "frame",
        kit.rect(w0 - 5.0, w1, 26.5, 52.7, 1.0),
        [kit.rect(w0 + 2.6, w1 - 2.4, 29.6, 49.8, 0.8)],
        y + 24,
        y,
        m["print"],
        back=False,
    )
    p.append(ring)
    p.append(kit.block("knuckle", x - 6.4, x + 5.0, y, y + 24, 27.0, 43.2, m["print"], 0.8))
    for ob in p:
        kit.paint(ob, m, arts, "burgundy")
    p.append(kit.turned("bolt", [(4.4, y + 23.6), (4.4, y + 25.8), (3.6, y + 26.6)], m["steel"], x - 0.6, 33.5, 12))
    if text:
        p.append(
            geo.decal("d_lever", 56.0, 11.4, (x, y + 57.06, 73.4), (0, 0, -1), (-1, 0, 0), m["print"], arts["lever"][0])
        )
    p.append(kit.block("bracket", x - 5.8, x - 4.6, y - 0.4, y + 18, 94, 103, m["galv"]))
    return p


def supply(m, arts):
    """The fitted 275 W supply as seen from the rear, with its box; in place in bay 1."""
    x0, x1, z0, z1 = SUPPLY
    y = FACE
    g = m["zinc"]
    fx, fz, r = -181.0, 82.4, 27.6
    top = kit.disc(fx, fz, r, 28)
    top = [(x, max(min(z, fz + 27.0), fz - 27.0)) for x, z in top]
    inlet = kit.rect(-196.4, -167.9, 30.6, 48.6, 0.6)
    out = [
        kit.sheet(
            "psface",
            kit.rect(x0, x1, z0, z1),
            [top, inlet, kit.disc(-158.9, 44.4, 2.9, 12), kit.disc(-158.9, 35.1, 3.1, 12)],
            y,
            y - 1,
            g,
        )
    ]
    out.append(kit.sheet("fill_psbox", kit.rect(x0, x1, z0, z1), [], y - LONG, y - 1, g))
    out.append(kit.block("fill_pshole", -164, -153, y - 5, y - 4, 31, 39, m["dark"]))
    # inlet
    box = kit.block("fill_inlet", -198, -166, y - 20, y - 1.0, 29.4, 49.8, m["matt"])
    geo.cut(
        box,
        [geo.prism("c", pt.at(pt.iec_outline(24.4, 16.6, 5.2, 1.2, False), -182.1, 39.7), "y", y - 17, y + 2, None)],
        m["matt"],
    )
    out += [box, *pt.blades(m, -182.1, 39.7, y - 0.4, False)]
    # lamp
    lens = kit.turned("lamp", [(2.9, y - 0.8), (2.4, y + 1.2), (1.2, y + 1.9)], m["print"], -158.9, 44.4, 14)
    out += tag("lamp_supply", kit.paint(lens, m, arts, "supplyoff"))
    out.append(
        kit.turned(
            "lampring",
            [(3.9, y), (3.7, y + 0.8), (2.9, y + 0.8), (2.9, y - 0.4)],
            m["matt"],
            -158.9,
            44.4,
            16,
            False,
            False,
        )
    )
    # fan and its wire guard
    out += fan(m, arts, fx, fz, y - 1.5, r, 13, inner="black")
    out.append(
        kit.paint(
            kit.turned("hublabel", [(11.4, y - 3.85), (0.4, y - 3.85)], m["print"], fx, fz, 18, False, False),
            m,
            arts,
            "teal",
        )
    )
    import math

    for q in (4.6, 9.2, 13.4, 18.0, 22.3, 26.7):
        ring = [(fx + q * math.cos(2 * math.pi * i / 20), fz + q * math.sin(2 * math.pi * i / 20)) for i in range(20)]
        out.append(wire(m, ring, y + 2.4))
    for sx in (-1, 1):
        for sz in (-1, 1):
            ex, ez = fx + sx * 25.0, fz + sz * 25.0
            path = [
                (ex, y + 1.4, ez),
                (fx + sx * 19.5, y + 3.2, fz + sz * 18.5),
                (fx + sx * 7.5, y + 3.4, fz + sz * 5.4),
                (fx, y + 3.4, fz + sz * 2.4),
            ]
            out.append(geo.tube("guard", path, 0.75, m["steel"], 5, 3))
            out += kit.screw(m, arts, ex, ez, y + 0.2, 3.3, 2.2, 12, head="cross")
    return out + handle(m, arts, -206.6)


def wire(m, ring, y, r=0.7):
    """Closed ring of guard wire, four-sided."""
    n = len(ring)
    cx, cz = sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n
    loops = []
    for x, z in ring:
        d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
        ux, uz = (x - cx) / d, (z - cz) / d
        loops.append([geo.Vector((x + ux * a, y + b, z + uz * a)) for a, b in ((r, 0), (0, r), (-r, 0), (0, -r))])
    ob = geo.loft("guard", loops, m["steel"], False, False, True)
    geo.shade(ob, 1.6)
    return ob


def blank(m, arts):
    """Cover of the empty bay 2, with a moulding like that of the supply (figure 1-4)."""
    x0, x1, z0, z1 = -148.0, -82.8, 22.6, 118.4
    y = FACE - 1.0
    out = [kit.block("blank", x0, x1, y - 14, y, z0, z1, m["zinc"], 0.6)]
    out.append(
        kit.paint(
            kit.block("blankgrip", -132.8, -100.6, y - 0.5, y + 14, 28.6, 50.8, m["print"], 0.8), m, arts, "burgundy"
        )
    )
    return out + handle(m, arts, -141.9, False)


def bay_floor(m):
    """Sill below the two supplies, with the slots that the levers hook into."""
    y = R
    out = [kit.block("sill", -213, -82.4, y - 30, y + 13, 19.0, 20.3, m["galv"])]
    out.append(kit.block("sill", -205.8, -137, y, y + 13, 3.8, 4.8, m["galv"]))
    for x in (-206.8, -141.9):
        out += [kit.block("sillend", x + q - 0.6, x + q + 0.6, y, y + 22, 3.8, 19.0, m["galv"]) for q in (-3.6, 3.6)]
    out.append(kit.block("fill_post", -148.7, -148.1, y - 200, y - 1.3, 20.3, 119, m["galv"]))
    return out


def rear(m, arts):
    out = sheet(m, arts) + slots(m, arts) + io_panel(m, arts) + bay_floor(m)
    cx, cz = CENTRE
    out += fan(m, arts, cx, cz, R - 3, 45.5, 19)
    return out + supply(m, arts) + blank(m, arts)
