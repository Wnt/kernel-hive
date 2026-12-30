"""What lies under the two top covers of the Xerox Dover, as in the museum's photo from above: logic power supply, card cage with four modules,
slanted Relay Module, laser scanner ("slot head"), shelf with the two switches, control console, covers of drum and toner.

Places are from the photo (some 2 mm a picture point), heights from the front photo's camera; depths below the deck are an ESTIMATE.
"""

import math

import geo
from machines.xeroxdover import layout as lay
from machines.ibm5160.boards import chips, Kit, sheet, small
from machines.xerox8044.case import plate

Y = lay.Y


def screws(k, places, z, r=3.4):
    for x, y in places:
        k.at(x, y, z).tube([(r, 0), (r, 1.2), (r * 0.6, 2.0)], "alu", "z", 10)
        k.box(r * 1.3, 0.9, 0.1, "seam", z=2.0)


def turned(k, first):
    """Turn the faces of `k` from number `first` on the other way round."""
    for rows in (k.f, k.t):
        rows[first:] = [list(q)[::-1] for q in rows[first:]]


def psu(m, arts):
    """Logic power supply PS4 by LH Research: blue case, slots, label, round fan grille."""
    x0, x1, d0, d1, z0, z1 = lay.LH
    k = Kit(arts)
    xs = x0 + 34  # its left side slopes in
    prof = [(x0, z0), (x1, z0), (x1, z1), (xs, z1), (x0 + 6, z1 - 62)]
    a, b = (k.at()._add([(x, Y(d), z) for x, z in prof]) for d in (d0, d1))
    for i in range(5):
        j = (i + 1) % 5
        if i != 2:
            k.poly([a + i, a + j, b + j, b + i], ("lhlow", "lhblue", "", "lhblue", "lhlow")[i])
    k.poly([a + i for i in range(5)], "lhblue")
    k.poly([b + i for i in reversed(range(5))], "lhlow")
    k.at().quad([(xs, Y(d0), z1), (x1, Y(d0), z1), (x1, Y(d1), z1), (xs, Y(d1), z1)], "lh")
    for x in (xs, x1):
        plate(k, (x - 1.2, x + 1.2), (Y(d0 + 170), Y(d1)), (z1 - 0.6, z1 + 1.0), "alu")
    xm, ym, r = (xs + x1) / 2, Y(d0 + 96), 52
    k.at(xm, ym, z1).tube([(r + 3, 0), (r + 3, 1.6), (r, 2.2)], "deckblack", "z", 28)
    u0, v0, u1, v1 = k.rects["fan"][0]
    n = k._add([(r * math.cos(2 * math.pi * i / 28), r * math.sin(2 * math.pi * i / 28), 2.4) for i in range(28)])
    k.poly(
        [n + i for i in range(28)],
        [
            (
                u0 + (u1 - u0) * (0.5 + 0.5 * math.cos(2 * math.pi * i / 28)),
                v0 + (v1 - v0) * (0.5 + 0.5 * math.sin(2 * math.pi * i / 28)),
            )
            for i in range(28)
        ],
    )
    screws(k, [(x, Y(d)) for x in (xs + 8, x1 - 8) for d in (d0 + 10, d0 + 150, d1 - 12)], z1, 2.6)
    # terminals at the rear end
    for i in range(6):
        k.at(xs + 8 + 15 * i, Y(d1) + 4, z1 - 22).tube(
            [(4, 0), (4, 10), (2.4, 12)], ("wred", "wblack", "wred", "wyellow", "wblack", "wred")[i], "z", 8
        )
        k.at().lead(
            [
                (xs + 8 + 15 * i, Y(d1) + 6, z1 - 14),
                (xs + 4 + 12 * i, Y(d1) + 14, z1 - 8),
                (x0 + 60 + 16 * i, Y(d1) + 20, z1 - 40 - 6 * i),
                (x0 + 40 + 10 * i, Y(d1) + 22, z1 - 110),
            ],
            1.5,
            ("wred", "wblack", "worange", "wyellow", "wpurple", "wblue")[i],
            5,
            3,
        )
    return [k.make("bits_psu", m["sheet"])]


def shelf_left(m, arts):
    """Yellow plate under the power supply, the polished rod beside it, a small switch at the front."""
    x0, x1, d0, d1, z0, _ = lay.LH
    k = Kit(arts)
    plate(k, (x0 - 44, x1 + 16), (Y(52), Y(d1 + 90)), (z0 - 3, z0 - 0.4), "chromate")
    plate(k, (x1 + 16, x1 + 18), (Y(52), Y(d1 + 90)), (z0 - 40, z0 + 26), "chromlow")
    k.at(x1 + 34, 0, z0 + 34).tube([(4, Y(62)), (8, Y(90)), (8, Y(380)), (4, Y(430))], "steel", "y", 14)
    plate(k, (x0 - 40, x0 + 30), (Y(48), Y(74)), (z0 + 60, z0 + 62), "chromate")
    k.at(x0 - 16, Y(60), z0 + 62).box(26, 12, 9, "black")
    k.tube([(3, 9), (3, 12)], "white", "z", 10)
    for x in (x0 - 40, x0 + 27):
        plate(k, (x, x + 3), (Y(48), Y(74)), (z0, z0 + 60), "chromlow")
    return [k.make("bits_shelf_left", m["sheet"])]


def cage(m, arts):
    """The card cage: yellow sheet metal, mother board at its bottom."""
    x0, x1, d0, d1, z0, z1 = lay.CAGE
    k = Kit(arts)
    ya, yb = Y(d0), Y(d1)
    for x in (x0, x1 - 1.6):
        plate(k, (x, x + 1.6), (ya, yb), (z0, z1 - 4), "chromate")
    plate(k, (x0, x1), (ya, ya + 1.6), (z0, z1 - 10), "chromate")
    plate(k, (x0, x1), (yb - 1.6, yb), (z0, z1 + 22), "chromlow")
    plate(k, (x0, x1), (ya, yb), (z0, z0 + 2), "chromlow")
    plate(k, (x0 + 6, x1 - 6), (ya + 6, yb - 6), (z0 + 6, z0 + 8), "darkgreen")
    for d in lay.CARD_D:
        plate(k, ((x0 + x1) / 2 - 150, (x0 + x1) / 2 + 150), (Y(d) - 6, Y(d) + 5), (z0 + 8, z0 + 16), "socket")
        for x in (x0 + 1.6, x1 - 4.6):
            plate(k, (x, x + 3), (Y(d) - 3.6, Y(d) + 2.6), (z0 + 18, z1 - 14), "nylon")
    plate(k, (x1, x1 + 62), (Y(d0 + 6), Y(d0 + 8)), (z1 - 64, z1 - 4), "chromate")
    for z in (z1 - 50, z1 - 20):
        k.at(x1 + 48, Y(d0 + 6), z).tube([(5, -3), (5, 0)], "alu", "y", 6)
    return [k.make("bits_cage", m["sheet"])]


CARDS = ("engine", "motor", "video", "command")  # from the front to the rear; which slot holds which is an ESTIMATE


def module(m, arts, i):
    """One of the four plug-in modules: board with chips, white stiffener with its two rivets along the upper edge."""
    b = lay.card()
    x0, x1, _, _, z0, _ = lay.CAGE
    k = Kit(arts, ((x0 + x1) / 2 - b.w / 2, Y(lay.CARD_D[i]), z0 + 12), ((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    sheet(k, b)
    chips(k, b)
    small(k, b)
    k.at(b.w / 2, b.h - 7, 0.2).box(290, 11, 4, "white")
    for a in (36, b.w / 2, b.w - 36):
        k.at(a, b.h - 7, 4.2).tube([(2.4, 0), (1.6, 1.2)], "alu", "z", 8)
    if i == 1:  # motor driver: transistors on a heat sink, fuse
        for j in range(5):
            k.at(60 + 52 * j, 150, 0.2).box(16, 8, 14, "plate")
    return [k.make("bits_card", m["sheet"])]


def relay(m, arts):
    """The Relay Module: a board that stands on a slant in front of the cage and shows its solder side."""
    x0, x1, d0, d1 = lay.RELAY
    za, zb = 905.0, 1024.0
    ln = math.hypot(d1 - d0, zb - za)
    c, s = (d1 - d0) / ln, (zb - za) / ln
    k = Kit(
        arts, (x0, Y(d0), za), ((1, 0, 0), (0, c, -s), (0, s, c))
    )  # x along the board, y up it, z towards the visitor
    w = x1 - x0
    k.at(w / 2, ln / 2, 0)
    k.box(w, ln, 1.6, "pcbedge", top="relay", floor=True)
    for x, y in ((40, 14), (w - 24, 14), (40, ln - 14), (w - 24, ln - 14), (120, ln / 2), (220, ln / 2)):
        k.at(x, y, 1.6).tube([(3, 0), (2.4, 1.6)], "alu", "z", 8)
    for i in range(9):  # relays on the far side
        k.at(30 + 34 * i, ln * 0.6, -13).box(24, 14, 13, "greyblue", floor=True)
    k.at(w - 18, ln - 6, -8).box(10, 22, 12, "nylon", floor=True)
    # small terminal board in front, its wires
    k.at(w * 0.62, -16, 10).box(150, 26, 1.6, "teal", floor=True)
    for i in range(5):
        k.at(w * 0.62 - 30 + 11 * i, -18, 11.6).box(8, 5, 5, "redcap")
    k.at(w * 0.62 + 52, -18, 11.6).box(34, 7, 7, "nylon")
    return [k.make("bits_relay", m["sheet"])]


def tilted(arts):
    x0, _, d0, _ = lay.SLOT
    a = math.radians(10)
    c, s = math.cos(a), math.sin(a)
    return Kit(arts, (x0, Y(d0), lay.SLOT_Z - 48), ((c, 0, -s), (0, 1, 0), (s, 0, c)))


def spot(px, py):
    """u, v on the base plate of the scanner for a point of the photo from above."""
    x, y = lay.top(px, py)
    return (x - lay.SLOT[0]) / math.cos(math.radians(10)), y - Y(lay.SLOT[2])


def scanner_base(m, arts):
    """Black base plate, 10 degrees out of level as in drawing 216607, with the fixed mirrors and their brackets."""
    k = tilted(arts)
    x0, x1, d0, d1 = lay.SLOT
    w, h = (x1 - x0) / math.cos(math.radians(10)), d1 - d0
    ob = geo.prism("bits_slotbase", geo.rrect(w, h, 22, 3, w / 2, h / 2), "z", -9, 0, m["deck"], 2.0, 2)
    ob.data.transform(k.frame)
    # left mirror in its bracket
    u, v0 = spot(147, 246)
    _, v1 = spot(147, 168)
    k.at(u - 14, (v0 + v1) / 2).box(22, v1 - v0, 44, "boxblack", taper=1)
    k.at(u + 1, (v0 + v1) / 2, 6).box(4, v1 - v0 - 30, 34, "mirror")
    for v in (v0 + 6, v1 - 6):
        k.at(u - 2, v).box(26, 16, 50, "deckblack", taper=1)
    # long mirror housing at the right: from here the beam goes down to the drum
    u, v0 = spot(349, 289)
    _, v1 = spot(349, 116)
    k.at(u, (v0 + v1) / 2).box(40, v1 - v0, 58, "polyblack", taper=4)
    k.at(u - 19.6, (v0 + v1) / 2, 8).box(1.2, v1 - v0 - 50, 36, "mirror")
    for v in (v0 - 2, v1 + 6):
        k.at(u - 6, v).box(34, 26, 40, "deckblack", taper=2)
    # small prisms on their feet
    for px, py, tz, col in (
        (165, 250, 25, "boxblack"),
        (145, 273, -12, "boxblack"),
        (223, 273, 0, "boxblack"),
        (331, 271, 30, "boxblack"),
        (307, 256, 0, "deckblack"),
        (304, 151, 0, "deckblack"),
    ):
        k.at(*spot(px, py), 0, tz).box(24, 20, 26, col, taper=1)
    k.at(*spot(236, 271), 14, 0, 90).tube([(8, -16), (8, 12), (6, 14)], "steeldark", "z", 14)
    # the opening in the plate, seen at the lower right, is a plain dark field
    u0, v0 = spot(272, 250)
    u1, v1 = spot(334, 160)
    k.at((u0 + u1) / 2, (v0 + v1) / 2, 0.2).box(u1 - u0, v1 - v0, 0.3, "dark")
    return [ob, k.make("bits_scanner_base", m["sheet"])]


def laser(m, arts):
    """Laser tube in two clamps."""
    k = tilted(arts)
    u0, v = spot(140, 141)
    u1, _ = spot(322, 141)
    z = 34
    k.at(0, v, z).tube(
        [
            (6, u0 - 6),
            (6, u0),
            (21, u0),
            (22, u0 + 3),
            (22, u1 - 12),
            (20, u1 - 11),
            (20, u1 - 5),
            (22, u1 - 4),
            (22, u1),
            (6, u1),
            (6, u1 + 4),
        ],
        "deckblack",
        "x",
        24,
    )
    k.tube([(22.4, u1 - 9), (22.4, u1 - 6)], "alu", "x", 24)
    for px in (158, 283):
        u, _ = spot(px, 141)
        k.at(u, v).box(9, 60, 60, "boxblack", taper=1)
        k.at(u, v + 24, 60).tube([(3, 0), (3, 3)], "steel", "z", 6)
    for a, b, col in (
        (144, 153, "white"),
        (204, 226, "nylon"),
        (288, 304, "white"),
    ):  # labels: their words cannot be read
        ua, ub = spot(a, 141)[0], spot(b, 141)[0]
        r = 22.4
        n = k.at(0, v, z)._add(
            [
                (q, r * math.sin(math.radians(t)), r * math.cos(math.radians(t)))
                for t in (-30, -10, 10, 30)
                for q in (ua, ub)
            ]
        )
        for i in range(3):
            j = n + 2 * i
            k.poly([j, j + 1, j + 3, j + 2], col)
    pts = [spot(p, q) for p, q in ((158, 163), (190, 153), (225, 153), (255, 168))]
    k.at().lead([(a, b, 6 + 10 * (i % 2)) for i, (a, b) in enumerate(pts)], 1.6, "wwhite", 5, 4)
    return [k.make("bits_laser", m["sheet"])]


def optics(m, arts):
    """The spinning polygon under its round cover, its long lens bar, two detector boxes and the modulator."""
    k = tilted(arts)
    k.at(*spot(259, 200)).tube([(45, 0), (45, 30), (42, 34), (0.5, 35)], "polyblack", "z", 36)
    u, v0 = spot(264, 262)
    _, v1 = spot(264, 149)
    k.at(u, (v0 + v1) / 2, 40).box(22, v1 - v0, 5, "deckblack", floor=True)
    k.at(u, (v0 + v1) / 2, 45).box(13, v1 - v0 - 10, 7, "mirror", taper=1)
    for v in (v0 + 6, v1 - 6):
        k.at(u, v).box(20, 12, 40, "deckblack")
    for v in (v0 + 26, (v0 + v1) / 2, v1 - 32):
        k.at(u, v, 45).box(15, 8, 9, "steeldark")
    ob = []
    for px, py, tz in ((208, 182, 14), (208, 234, -14)):
        b = geo.box("bits_detector", (90, 84, 52), (0, 0, 0), m["deck"], 6, 2)
        a, c = spot(px, py)
        geo.move(b, (a, c, 0), (0, 0, tz))
        b.data.transform(k.frame)
        ob.append(b)
    # modulator: body, coax with its yellow collar
    k.at(*spot(326, 200)).box(30, 140, 8, "deckblack")
    k.at(*spot(326, 194), 8).box(26, 60, 32, "boxblack", taper=1)
    k.at(*spot(326, 170), 8).box(22, 26, 24, "deckblack", taper=1)
    k.at(*spot(326, 232), 8).box(22, 20, 18, "polyblack", taper=1)
    a, c = spot(331, 217)
    k.at(a, c, 24).tube([(6, -5), (6, 5)], "yellowfit", "x", 12)
    b1, c1 = spot(300, 204)
    b2, c2 = spot(278, 178)
    k.at().lead(
        [(a - 6, c, 24), (a - 24, c, 22), (b1, c1, 8), (b2, c2, 6), (*spot(262, 163), 6), (*spot(238, 158), 6)],
        2.8,
        "wblack",
        6,
        4,
    )
    return [k.make("bits_optics", m["sheet"]), *ob]


def shelf(m, arts):
    """Yellow shelf at the rear right with a well; in it the key switch of the laser and the toggle of the logic power supply."""
    x0, x1, d0, d1, z = lay.SHELF
    d1 = min(d1, lay.REAR - lay.FRAME_D - 14)
    k = Kit(arts)
    wx0, wx1 = lay.WELL
    wd0, wd1 = 562.0, 690.0
    deep = 60.0
    ya, yb = Y(d0), Y(d1)
    plate(k, (wx1, x1), (ya, yb), (z - 2, z), "chromate")
    plate(k, (x0, wx1), (ya, Y(wd0)), (z - 2, z), "chromate")
    plate(k, (x0, wx1), (Y(wd1), yb), (z - 2, z), "chromate")
    plate(k, (x0, wx1), (Y(wd0), Y(wd1)), (z - deep, z - deep + 2), "chromate")
    plate(k, (x0, x0 + 2), (ya, yb), (z - deep, z + 74), "chromate")
    plate(k, (wx1 - 2, wx1), (Y(wd0), Y(wd1)), (z - deep, z), "chromlow")
    plate(k, (x0, wx1), (Y(wd0) - 2, Y(wd0)), (z - deep, z), "chromlow")
    plate(k, (x0, wx1), (Y(wd1), Y(wd1) + 2), (z - deep, z), "chromlow")
    plate(k, (x0, x1), (ya, ya + 2), (z - 34, z - 2), "chromlow")
    plate(k, (x0 + 14, x0 + 92), (Y(wd0) + 26, Y(wd0) + 86), (z - deep + 2, z - 22), "chromate")
    screws(k, [(lay.top(346, 75)), (lay.top(392, 75)), (lay.top(587, 75))], z, 5)
    out = [k.make("bits_shelf", m["sheet"])]
    top = z - 22
    k = Kit(arts)
    k.at(x0 + 36, Y(wd0) + 56, top).tube([(7, 0), (7, 3), (4, 3.4), (4, 8)], "steel", "z", 14)
    k.at(x0 + 36, Y(wd0) + 56, top + 7, 0, 0, 16).tube([(2.6, 0), (3.4, 15), (2.4, 17)], "steel", "z", 10)
    lever = k.make("button_logic", m["sheet"])
    k = Kit(arts)
    k.at(x0 + 72, Y(wd0) + 56, top).tube([(10, 0), (10, 3), (8, 4), (8, 7), (6.6, 8)], "steel", "z", 18)
    k.box(1.8, 9, 0.2, "seam", z=8)
    keyed = k.make("button_laser", m["sheet"])
    return out, {"button_logic": [lever], "button_laser": [keyed]}


def console(m, arts):
    """(objects, {control: objects}): black panel on its yellow box, five lamps, four small ones, two meters, three keys, a toggle."""
    x0, x1, d, z0, tilt, ln = lay.CONSOLE
    w = x1 - x0
    k = Kit(arts)

    def on(u, v, up=0.0):
        x, y, z = lay.console(u, v, up)
        return k.at(x, y, z, 0, 0, tilt)

    on(w / 2, ln / 2, -2).box(w, ln, 2, "panelside", top="console", floor=True)
    # box behind it, down to the shelf
    (_, ya, za), (_, yb, zb) = lay.console(0, 0, -2), lay.console(0, ln, -2)
    foot = lay.SHELF[4]
    back = yb + 34
    k.at()
    n = k._add(
        [
            (x, y, z)
            for x in (x0 + 2, x1 - 2)
            for y, z in ((ya + 2, foot), (ya + 2, za), (yb, zb), (back, zb), (back, foot))
        ]
    )
    k.poly([n + i for i in range(5)], "chromate")
    k.poly([n + 5 + i for i in reversed(range(5))], "chromate")
    for i, col in ((0, "chromlow"), (2, "chromate"), (3, "chromlow")):
        k.poly([n + i, n + i + 1, n + 6 + i, n + 5 + i][::-1], col)
    for a, b in ((x0 - 16, x0 + 2), (x1 - 2, x1 + 16)):
        plate(k, (a, b), (ya + 10, ya + 90), (foot, foot + 2), "chromate")
        screws(k, [((a + b) / 2, ya + 26), ((a + b) / 2, ya + 74)], foot + 2)
    for u, v in lay.SCREWS:
        on(u, v).tube([(4.6, 0), (4.6, 1.2), (3, 2.4)], "alu", "z", 12)
        k.box(5, 0.9, 0.1, "seam", z=2.4)
    for u, v in lay.METERS:
        on(u, v).box(45, 28, 1.2, "panelside", taper=0.4)
        k.label("meter", 38, 9.6, z=1.4)
        for q in (-5.6, 5.6):
            k.box(39.6, 1.2, 1.6, "black", y=q, z=1.2)
    for u, v, *_ in lay.LAMPS.values():  # bezel with a screw at either end
        on(u, v).box(62, 9.7, 1.0, "panelside", taper=0.2)
        for s in (-26, 26):
            on(u + s, v, 1.0).tube([(2.7, 0), (2.7, 0.7), (1.8, 1.3)], "alu", "z", 10)
    for u, v, _ in lay.LEDS.values():
        on(u, v).tube([(7, 0), (7, 1.0), (5.4, 2.2), (5.0, 2.2)], "deckblack", "z", 18)
    u, v = lay.TOGGLE
    on(u, v).tube([(6.4, 0), (6.4, 2.2), (4, 2.4), (4, 5)], "steel", "z", 6)
    for u, v, a, b in lay.KEYS.values():
        on(u, v).box(a + 2.4, b + 2.4, 0.5, "dark")
    out = [k.make("bits_console", m["sheet"])]
    live = {}
    for name, (u, v, *_) in lay.LAMPS.items():
        k = Kit(arts)
        on(u, v, 1.0).box(41, 8.6, 2.2, "lens", top=name, taper=0.6)
        live[name] = [k.make(name, m["sheet"])]
    for name, (u, v, colour) in lay.LEDS.items():
        k = Kit(arts)
        on(u, v, 1.4).tube([(4.6, 0), (4.4, 1.6), (3.0, 3.2), (1.0, 3.9)], "led" + colour, "z", 14)
        live[name] = [k.make(name, m["sheet"], 70)]
    for name, face in (("button_power", "power"), ("button_start", "start"), ("button_stop", "stopkey")):
        u, v, a, b = lay.KEYS[name]
        k = Kit(arts)
        on(u, v, 3.4).box(a, b, 6.4, "keylow", top=face, taper=0.8)
        live[name] = [k.make(name, m["sheet"])]
    k = Kit(arts)
    u, v = lay.TOGGLE
    x, y, z = lay.console(u, v, 5.4)
    k.at(x, y, z, 0, 0, tilt).tube([(2.4, 0), (3.2, 13), (2.2, 15)], "alu", "z", 10)
    live["button_local"] = [k.make("button_local", m["sheet"])]
    return out, live


def drum_lid(m, arts):
    """Light grey cover over the drum, curved down at the left, with two pull handles."""
    x0, x1, d0, d1, z1 = lay.DRUMLID
    prof = [(x0, z1 - 70)] + [
        (x0 + 52 - 52 * math.cos(math.radians(a)), z1 - 52 + 52 * math.sin(math.radians(a))) for a in range(0, 91, 15)
    ]
    prof += [(x1 - 1, z1), (x1 - 1, z1 - 3)]
    prof += [
        (x0 + 52 - 49 * math.cos(math.radians(a)), z1 - 52 + 49 * math.sin(math.radians(a))) for a in range(90, -1, -15)
    ] + [(x0 + 3, z1 - 70)]
    n = len(prof)
    k = Kit(arts)
    a, b = (k.at()._add([(x, Y(d), z) for x, z in prof]) for d in (d0, d1))
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i][::-1], "lidgrey" if i < n // 2 else "lidlow")
    half = n // 2
    for s, f in ((a, False), (b, True)):  # the thin ends, quad by quad
        for i in range(half - 1):
            q = [s + i, s + i + 1, s + n - 2 - i, s + n - 1 - i]
            k.poly(q if f else q[::-1], "lidlow")
    turned(k, 0)
    for d in (d0 + 3, d1 - 5):  # end sheets
        pts = [(x, z) for x, z in prof[:half]] + [(x1 - 1, z1 - 70)]
        for yy, f in ((Y(d), False), (Y(d) + 1.6, True)):
            c = k._add([(x, yy, z - (0.5 if i else 0)) for i, (x, z) in enumerate(pts)])
            k.poly([c + i for i in (range(len(pts)) if f else reversed(range(len(pts))))], "lidlow")
    for px, py in ((449, 124), (457, 258)):
        x, y = lay.top(px, py)
        k.at(x, y, z1).box(94, 46, 1.6, "rail", taper=0.6)
        k.at().wire(
            [
                (x - 40, y - 14, z1 + 1),
                (x - 44, y - 16, z1 + 14),
                (x - 36, y - 18, z1 + 20),
                (x + 36, y - 18, z1 + 20),
                (x + 44, y - 16, z1 + 14),
                (x + 40, y - 14, z1 + 1),
            ],
            4,
            "rail",
            8,
        )
        screws(k, [(x + q, y + r) for q in (-28, 28) for r in (-4, 15)], z1 + 1.6, 3)
    return [k.make("bits_drum_lid", m["sheet"], 30)]


def toner_lid(m, arts):
    """Cover of the developer: a fixed strip with a black knob and the STOP label, and the hinged lid over the toner."""
    x0, x1, d0, d1, z1 = lay.TONERLID
    k = Kit(arts)
    ya, yb = Y(d0), Y(d1)
    xh = x0 + 42  # hinge
    plate(k, (x0, xh - 1), (ya, yb), (z1 - 4, z1), "lidgrey")
    plate(k, (xh + 1, x1), (ya + 4, yb - 4), (z1 - 4, z1 + 1.2), "lidgrey")
    plate(k, (xh + 1, x1), (ya + 4, ya + 6), (z1 - 40, z1 - 4), "lidlow")
    plate(k, (x1 - 2, x1), (ya + 4, yb - 4), (z1 - 40, z1 - 4), "lidlow")
    plate(k, (x0, x1 - 3), (ya, yb), (z1 - 8, z1 - 5), "lidjoint")
    for i in range(16):
        y = ya + 8 + (yb - ya - 16) * i / 16
        k.at(xh, 0, z1 + 0.4).tube([(2.6, y), (2.6, y + (yb - ya) / 16 - 5)], "lidlow" if i % 2 else "lidgrey", "y", 8)
    x, y = lay.top(502, 190)
    k.at(x, y, z1 - 1).tube([(24, 0), (25, 3), (25, 17), (22, 20), (4, 20), (4, 15)], "knob", "z", 28)
    x, y = lay.top(503, 223)
    k.at(x + 2, y, z1 + 0.3).label("stop", 33, 58)
    x, y = lay.top(562, 192)
    k.at(x - 4, y, z1 + 1.5).label("toner", 26, 38)
    x, y = lay.top(558, 250)
    k.at(x, y, z1 + 1.5).label("card", 78, 110)
    screws(k, [lay.top(p, q) for p, q in ((525, 118), (572, 118), (529, 192), (532, 266), (580, 266))], z1 + 1.2, 4.4)
    plate(k, (x1 - 1, x1 + 12), (Y(278), Y(306)), (z1 - 2, z1), "steel")
    return [k.make("bits_toner_lid", m["sheet"])]


def pipes(m, arts):
    """The ivory pipe between scanner and drum, and the front crank wires."""
    k = Kit(arts)
    x = lay.top(367, 0)[0]
    k.at(x, 0, 1012).tube(
        [
            (9, Y(60)),
            (9, Y(180)),
            (10.4, Y(180)),
            (10.4, Y(188)),
            (9, Y(188)),
            (9, Y(500)),
            (10.4, Y(500)),
            (10.4, Y(508)),
            (9, Y(508)),
            (9, Y(590)),
        ],
        "rail",
        "y",
        14,
    )
    k.at().wire(
        [(140, Y(62), 1000), (250, Y(62), 1000), (300, Y(44 + 8), 1000), (550, Y(52), 1000), (560, Y(60), 1010)],
        2.4,
        "chromate",
        6,
    )
    # studs of the gas springs
    d, z = lay.STRUT_FOOT
    for x, s in ((lay.STRUTS[0], -1), (lay.STRUTS[1], 1)):
        plate(k, (x - 16, x - 13), (Y(d) - 14, Y(d) + 14), (z - 60, z + 8), "steel")
        k.at(x - 13, Y(d), z).tube([(3, 0), (3, 9), (5.5, 11), (5.5, 16)], "alu", "x", 10)
    return [k.make("bits_pipes", m["sheet"])]


def deck_floor(m, arts):
    """Black sheets below everything on the deck, so that one does not see through the machine."""
    k = Kit(arts)
    plate(k, (-430, 112), (Y(52), Y(727)), (828, 830), "dark")
    plate(k, (112, 126), (Y(52), Y(727)), (900, 902), "dark")
    plate(k, (126, 584), (Y(500), Y(727)), (900, 902), "dark")
    plate(k, (126, 584), (Y(48), Y(82)), (996, 998), "dark")
    plate(k, (574, 584), (Y(82), Y(500)), (996, 998), "dark")
    plate(k, (-648, -430), (Y(590), Y(727)), (860, 862), "dark")
    return [k.make("bits_deck", m["sheet"])]
