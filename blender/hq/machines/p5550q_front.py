"""What stands behind the door of the p5 550Q: the black front cover with its two blue latches, the operator panel, tape drive, slim DVD
drive, blank fillers and the four disks above the filler of the second four. Places SCALED from the front of a running sister in the
same cabinet (9407-515), panel text and disk count after pictures of a 9133-55A; depths ESTIMATE.
"""

import geo
import ports as pt
from parts import mark, wide

from machines.p5550q_kit import COVER, MEDIA, SIDE, X, arc_bar, disc, hexes, holes, plug, rect, slab, tinted, turned
from machines.p5550q_live import tag

F = COVER
TOP = 520.5
STEP = 412.0  # above it the left edge of the cover stands 6.5 mm further out
PANEL = (X(47.0), X(156.0), 470.0, 512.6)
TAPE = (X(53.0), X(97.0), 288.5, 444.5)
DVD = [(X(104.0), 297.0), (X(121.0), 297.0), (X(121.0), 407.0), (X(113.5), 407.0), (X(113.5), 430.5), (X(104.0), 430.5)]
SLIM = [
    (X(121.8), 297.0),
    (X(137.5), 297.0),
    (X(137.5), 407.0),
    (X(131.5), 407.0),
    (X(131.5), 430.5),
    (X(121.8), 430.5),
]
MOUTH = [
    (X(103.4), 295.6),
    (X(138.1), 295.6),
    (X(138.1), 407.6),
    (X(132.1), 407.6),
    (X(132.1), 431.1),
    (X(121.2), 431.1),
    (X(121.2), 407.6),
    (X(114.1), 407.6),
    (X(114.1), 431.1),
    (X(103.4), 431.1),
]
DISKS = (X(39.0), X(154.0), 11.0, 273.0)
PITCH = 32.75
MIDDLE = 142.0  # between the four disks and the filler
TRAY = (X(105.4), X(112.4), 299.0, 425.0)  # the drawer, standing on its edge


def disk_z(i):
    """Middle of carrier i, counted from the top."""
    return DISKS[3] - PITCH * (i + 0.5)


def cover(m, arts):
    s = m["case"]
    pts = [(X(6.5), 8.0), (X(201), 8.0), (X(201), TOP), (X(0), TOP), (X(0), STEP), (X(6.5), STEP)]
    ob = geo.prism("frontcover", pts, "y", F, SIDE - 0.6, s, 1.2, 2)
    inner = [(X(9.5), 11.0), (X(198), 11.0), (X(198), TOP - 3), (X(3), TOP - 3), (X(3), STEP + 3), (X(9.5), STEP + 3)]
    geo.cut(ob, [plug(inner, F + 3, SIDE + 10)], m["dark"])
    for pts in (
        rect(*PANEL, 0.8),
        rect(TAPE[0] - 0.7, TAPE[1] + 0.7, TAPE[2] - 0.7, TAPE[3] + 0.7),
        MOUTH,
        rect(*DISKS, 1.0),
    ):
        geo.cut(ob, [plug(pts, F - 5, F + 6)], s)
    geo.cut(ob, [plug(rect(X(a), X(a + 10.6), 489.5, 511.0), F - 5, F + 2.4) for a in (5.2, 185.6)], m["void"])
    holes(ob, hexes(X(15.5), X(42.0), 293.0, 440.0, 5), F - 5, F + 6, m["dark"])
    holes(ob, hexes(X(165.5), X(191.5), 20.0, 265.0, 5, 2.6), F - 5, F + 6, m["dark"])
    out = [ob]
    for a in (5.6, 186.0):  # cover latches: a blue slide with a lip
        lip = [(F + 2, 511), (F + 2, 490), (F - 1.6, 490.2), (F - 2.6, 493), (F - 0.4, 500.5), (F + 0.6, 502)]
        out.append(geo.prism("latch", lip, "x", X(a), X(a + 9.8), m["blue"]))
        out += [
            slab("latchrib", X(a + 0.6), X(a + 9.2), z, z + 0.7, F - 2.4, F, m["blue"]) for z in (494.5, 496.8, 499.1)
        ]
    for x0, x1 in ((10.5, 17.6), (19.4, 26.6)):  # two half-round columns at the left, interrupted by a cross bar
        for z0, z1 in ((13.0, 146.0), (155.0, 276.0)):
            col = [
                (X((x0 + x1) / 2) + (x1 - x0) / 2 * c, F + 0.5 - 2.6 * d)
                for c, d in ((-1, 0), (-0.8, 0.6), (-0.4, 0.92), (0, 1), (0.4, 0.92), (0.8, 0.6), (1, 0))
            ]
            out.append(geo.prism("column", col, "z", z0, z1, s))
    x0, x1, z0, z1 = X(143.5), X(188.0), 308.0, 421.0  # outline of an unused field
    for a, b, c, d in ((x0, x1, z0, z0 + 0.5), (x0, x1, z1, z1 + 0.5), (x0, x0 + 0.5, z0, z1), (x1, x1 + 0.5, z0, z1)):
        out.append(slab("fieldline", a, b, c, d, F - 0.05, F + 0.5, m["void"]))
    out.append(wide(m, arts, "ibmice", 39.4, (X(170.0), F - 0.08, 455.5)))
    out.append(wide(m, arts, "badge", 38.0, (X(36.0), F - 0.08, 280.5)))
    return out


def panel(m, arts):
    """Operator panel: a module of its own behind the opening of the cover."""
    x0, x1, z0, z1 = PANEL
    y = F + 2.0
    p = m["panel"]
    ob = slab("oppanel", x0 + 0.4, x1 - 0.4, z0 + 0.4, z1 - 0.4, y, y + 14, p, 0.5)
    lcd = (X(87.0), X(125.5), 489.6, 503.4)
    jack = [
        (X(134.0), 492.8),
        (X(139.0), 492.8),
        (X(139.0), 489.6),
        (X(148.0), 489.6),
        (X(148.0), 492.8),
        (X(153.0), 492.8),
        (X(153.0), 506.8),
        (X(134.0), 506.8),
    ]
    round_ = [disc(X(q), 479.6, 5.6, 16) for q in (87.5, 105.0, 122.5)] + [disc(X(58.4), 502.0, 8.2, 20)]
    geo.cut(ob, [plug(c, y - 3, y + 2.4) for c in round_] + [plug(rect(*lcd, 0.5), y - 3, y + 1.8)], m["dark"])
    geo.cut(ob, [plug(jack, y - 3, y + 11)], m["void"])
    geo.cut(
        ob,
        [plug(disc(X(72.0 + 3.6 * i), 476.0 + 3.6 * k, 0.75, 6), y - 3, y + 2) for i in range(3) for k in range(3)]
        + [plug(disc(X(73.8), 507.0, 0.8, 6), y - 3, y + 4)],
        m["void"],
    )
    out = [ob, turned("powerkey", X(58.4), 502.0, [(2.8, y - 1.0), (3.5, y - 0.4), (3.7, y + 3)], m["button"], 20)]
    # the ring the key sits in slopes inwards
    out.append(
        turned(
            "keyring", X(58.4), 502.0, [(8.1, y - 0.2), (7.6, y - 0.9), (6.6, y - 0.9), (4.2, y + 1.2)], m["black"], 20
        )
    )
    for q, s, dx in ((87.5, "down", 6.2), (105.0, "enter", 6.6), (122.5, "up", 6.2)):
        out.append(turned("key", X(q), 479.6, [(3.2, y - 1.6), (4.2, y - 1.0), (4.4, y + 3)], m["blue"], 16))
        out.append(mark(m, arts, "s_" + s, 5.4, (X(q + dx), y - 0.06, 485.0)))
    out.append(mark(m, arts, "s_power", 6.4, (X(70.0), y - 0.06, 500.0)))
    out.append(mark(m, arts, "s_serial", 6.6, (X(143.5), y - 0.06, 482.8)))
    out.append(slab("typelabel", X(84.0), X(111.0), 504.6, 511.6, y - 0.25, y, m["black"]))
    out.append(
        geo.decal("p_type", 26.4, 6.6, (X(97.5), y - 0.3, 508.1), (1, 0, 0), (0, 0, 1), m["print"], arts["type"][0])
    )
    face = geo.prism("lcd", rect(X(88.0), X(124.5), 490.6, 502.4), "y", y + 0.8, y + 1.8, m["print"])
    out += tag("lamp_display_power", tinted(face, arts, "lcdoff"))
    for name, q, c in (("lamp_power", 58.0, "greenoff"), ("lamp_attention", 67.6, "amberoff")):
        lens = geo.prism(
            name, rect(X(q - 3.6), X(q + 3.6), 486.4, 493.6, 0.6, 1), "y", y - 0.3, y + 1.5, m["print"], 0.25, 1
        )
        out += tag(name, tinted(lens, arts, c))
    out += [
        slab(
            "jackpin",
            X(143.5 + (i - 3.5) * 1.02) - 0.22,
            X(143.5 + (i - 3.5) * 1.02) + 0.22,
            501.0,
            501.4,
            y + 1.5,
            y + 10,
            m["gold"],
        )
        for i in range(8)
    ]
    # tin and copper lining of the jack
    for q0, q1, z0, z1, c in (
        (134.1, 136.0, 495.0, 506.7, "steel"),
        (151.0, 152.9, 495.0, 506.7, "steel"),
        (136.0, 151.0, 504.0, 506.7, "gold"),
    ):
        out.append(slab("jackcan", X(q0), X(q1), z0, z1, y + 0.8, y + 8, m[c]))
    return out


def tape(m, arts):
    x0, x1, z0, z1 = TAPE
    y = F + 1.0
    s = m["black"]
    ob = slab("tape", x0, x1, z0, z1, y, y + 20, s, 0.8)
    geo.cut(ob, [plug(rect(X(57.0), X(88.5), 294.0, 405.0, 1.5), y - 3, y + 3.0)], s)
    geo.cut(ob, [plug(rect(X(64.0), X(78.0), 306.0, 396.0, 1.0), y - 3, y + 7)], m["void"])
    geo.cut(ob, [plug(disc(X(63.5), 423.5, 7.6, 18), y - 3, y + 1.6)], m["dark"])
    out = [ob, turned("tapekey", X(63.5), 423.5, [(4.4, y - 1.4), (5.4, y - 0.8), (5.6, y + 2)], m["blue"], 18)]
    out.append(slab("tapedoor", X(64.4), X(77.6), 306.5, 395.5, y + 4.0, y + 5.5, m["dark"], 0.3))
    for z, s_ in ((432.6, "warn"), (423.4, "clean"), (414.0, "busy")):
        out.append(mark(m, arts, "s_" + s_, 5.4, (X(78.0), y - 0.06, z), (0, 0, 1), (-1, 0, 0)))
    out.append(mark(m, arts, "s_tape", 9.0, (X(90.0), y - 0.06, 397.5), (0, 0, 1), (-1, 0, 0)))
    out.append(mark(m, arts, "dat", 3.4, (X(91.0), y - 0.06, 302.0), (0, 0, 1), (-1, 0, 0)))
    for name, z, c in (("lamp_tape_fault", 432.6, "amberoff"), ("lamp_tape", 414.0, "greenoff")):
        out += tag(
            name,
            tinted(turned(name, X(83.8), z, [(1.2, y - 0.7), (1.9, y - 0.3), (1.9, y + 0.6)], m["print"], 12), arts, c),
        )
    return out


def dvd(m, arts):
    """The slim drive on its edge, its disc side to the left: (what slides out, what stays)."""
    y = F + 1.4
    s = m["gloss2"]
    moving = [geo.prism("dvd", DVD, "y", y, y + 5, s, 0.4, 1)]
    moving.append(slab("eject", X(112.0), X(117.0), 388.5, 399.5, y - 0.9, y + 1, m["blue"], 0.5))
    moving += tag(
        "lamp_dvd",
        tinted(
            turned("lamp_dvd", X(110.6), 382.5, [(0.9, y - 0.25), (1.2, y + 0.3)], m["print"], 10), arts, "greenoff"
        ),
    )
    moving.append(geo.face("pinhole", geo.xz(disc(X(114.8), 382.5, 0.7, 8), y - 0.03), (0, -1, 0), m["void"]))
    moving.append(mark(m, arts, "dvdlogo", 5.6, (X(112.2), y - 0.05, 305.0), (0, 0, 1), (-1, 0, 0)))
    x0, x1, z0, z1 = TRAY
    mid, cy, ln = (z0 + z1) / 2, y + 68.0, 132.0
    deck = slab("fill_tray", x0, x1, z0, z1, y + 4.8, y + ln, m["black"])

    def round_(r, depth):
        ring = [(cy + a, mid + b) for a, b in disc(0, 0, r, 36)]
        return geo.prism("c", ring, "x", x0 - 3, x0 + depth, None)

    geo.cut(deck, [round_(60.4, 1.8)], m["black"])
    geo.cut(
        deck,
        [
            geo.prism(
                "c",
                [(cy - 12, mid - 11), (cy + 58, mid - 13), (cy + 58, mid + 13), (cy - 12, mid + 11)],
                "x",
                x0 - 1,
                x0 + 4.2,
                None,
            )
        ],
        m["void"],
    )
    moving.append(deck)
    ring = [(cy + a, mid + b) for a, b in disc(0, 0, 7.2, 18)]
    moving.append(geo.prism("fill_hub", ring, "x", x0 - 0.6, x0 + 4.3, m["zinc"], 0.4, 1))
    well = slab("fill_well", X(103.6), X(114.0), 296.0, 430.4, y + 5.2, y + ln + 6, m["void"])
    geo.cut(well, [slab("c", X(104.4), X(113.4), 297.6, 428.6, y, y + ln + 4, None)], m["void"])
    return moving, [well]


def slim_filler(m):
    y = F + 1.0
    return [geo.prism("slimfiller", SLIM, "y", y, y + 9, m["bay"], 0.6, 1)]


def carrier(m, arts, i, inside=False):
    """One disk in its carrier: label, black lever with its blue catch, ribbed grille and two light pipes."""
    zc, y = disk_z(i), MEDIA
    x0, x1 = DISKS[0] + 1.2, DISKS[1] - 1.2
    out = [slab("carrier", x0, x1, zc - 14.6, zc + 14.6, y, y + 8, m["black"], 0.5)]
    if not inside:
        out[0] = slab("carrier", x0, x1, zc - 14.6, zc + 14.6, y, y + 8, m["black"])
    out.append(slab("clip", x0 + 1.5, x0 + 32, zc + 11.4, zc + 14.2, y - 0.8, y + 1, m["steel"], 0.3))
    out.append(slab("knuckle", x0 + 5.5, X(66.5), zc - 12.4, zc + 10.8, y - 9.0, y + 1, m["black"], 1.2, 2))
    out.append(
        geo.decal(
            "p_disk", 18.6, 22.4, (X(56.2), y - 9.06, zc - 0.8), (1, 0, 0), (0, 0, 1), m["print"], arts["disk"][0]
        )
    )
    out.append(arc_bar("lever", X(66.0), X(116.0), zc - 12.0, zc + 6.4, y - 5.6, 11.0, 3.0, m["bay"], 12))
    catch = [
        (X(112.4), zc + 12.0),
        (X(119.2), zc + 12.0),
        (X(120.4), zc + 3.5),
        (X(122.0), zc + 2.0),
        (X(122.0), zc - 12.0),
        (X(119.0), zc - 12.0),
        (X(118.0), zc + 0.5),
        (X(113.6), zc + 5.0),
    ]
    out.append(geo.prism("catch", catch, "y", y - 6.6, y - 1.0, m["blue"], 0.3, 1))
    for k in range(7):
        z = zc - 12.4 + 4.0 * k
        out.append(arc_bar("rib", X(122.6), X(152.0), z, z + 1.5, y - 2.0, 4.6, 5.0, m["ribs"], 5))
    for name, x, c in ((f"lamp_hd_{i}", 57.4, "greenoff"), (f"lamp_locate_{i}", 61.6, "amberoff")):
        lens = geo.prism(
            name, rect(X(x - 1.1), X(x + 1.1), zc - 15.4, zc - 12.9, 0.8, 2), "y", y - 9.6, y - 2.0, m["print"]
        )
        out += tag(name, tinted(lens, arts, c))
    return out


def big_filler(m):
    """Filler in the place of the second four disks, with its blue release button and bowed ribs."""
    x0, x1, z0, z1 = DISKS[0] + 1, DISKS[1] - 1, DISKS[2] + 1, MIDDLE - 1
    y = MEDIA
    s = m["black"]
    ob = slab("bigfiller", x0, x1, z0, z1, y - 1, y + 12, s, 0.6)
    geo.cut(ob, [plug(rect(X(64.0), x1 - 3, z0 + 3, z1 - 3), y - 5, y + 9)], m["void"])
    mid = (z0 + z1) / 2
    out = [ob, slab("fillbase", x0 + 0.5, X(63.0), z0 + 1, z1 - 1, y - 6.0, y, s, 1.4, 2)]
    out.append(slab("fillkey", X(45.5), X(57.0), mid - 6, mid + 6, y - 7.4, y - 5, m["blue"], 0.8, 2))
    n = 23
    for k in range(n):
        z = z0 + 4.4 + (z1 - z0 - 10.6) * k / (n - 1)
        out.append(arc_bar("fillrib", X(62.6), x1 - 2, z, z + 1.9, y - 2.4, 5.6, 6.0, s, 7))
    return out


def dark_back(m):
    """What closes the openings of the shut machine: dark planes behind the grilles."""
    ob = slab("fill_dark", X(4), X(197), 12, 516, SIDE - 4.0, SIDE - 3.0, m["void"])
    geo.cut(
        ob, [slab("c", X(103.6), X(114.0), 296.0, 430.4, SIDE - 9, SIDE + 9, None)], m["void"]
    )  # the well of the DVD drawer
    return [ob]


def grille_plugs(m):
    """The brown-red ends of the fan latches behind the foot of the right grille."""
    return [slab("grilleplug", X(172), X(186), z, z + 13, F + 5, F + 8, m["terra"], 0.5) for z in (23.0, 42.0)]


__all__ = [
    "big_filler",
    "carrier",
    "cover",
    "dark_back",
    "disk_z",
    "dvd",
    "grille_plugs",
    "panel",
    "pt",
    "slim_filler",
    "tape",
]
