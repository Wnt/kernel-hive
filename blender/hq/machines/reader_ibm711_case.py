"""Outside of the IBM 711: covers, control panel door, keys and lamps, card hopper and stacker.

x to the right and front -Y, millimetres. MEASURED sizes are IBM's installation manual; heights and places are SCALED from its photo, from the
CE manual's figures 1.0-1 to 1.0-3 and from a photo of the reader at Livermore (reader_ibm711.sources.md).
"""

import geo
from machines import ibm71x_parts as parts
from machines import reader_ibm711_art as art
from machines.ibm7094_kit import K, cos, mark, sin

W, D, H = 403.2, 374.6, 803.3  # half of 31 3/4 in, half of 29 1/2 in, 31 5/8 in
SIDE = 41  # thickness of the side covers
IN = W - SIDE - 1.4  # half width between them
SEAM = 740  # joint between the top cover and the front cover
BASE = 92
ARC = (38 - D, H - 38, 38)  # rounded front edge of the top: y, z, radius
SLOT = (-322, -64, 502)  # the opening for the cards: left, right, bottom
DOOR = (32, 251, 262, 688)  # the control panel's door: left, right, bottom, top
CARD = (-276.6, -89.3)  # 7 3/8 in between the hopper's sides
BED = ((-122, 742), (-204.6, 759.5))  # hopper bed, rear and front edge (y, z)
TRAY = ((-222, 502), (-430, 574))  # stacker tray, inner and outer end (y, z)
DRUM = (-168, 548, 40)
TOP = [(D, H - 14), (D, H), *parts.arc(*ARC, 0, 90, 8), (-D, SEAM + 0.4)]


def top_cover(arts, mat):
    k = K(arts, mat)
    x0, x1, _ = SLOT
    for a, b in ((-IN, x0), (x1, IN)):
        parts.sheet(k, TOP, a, b, 2.5, "paint")
    parts.sheet(k, [(D, H - 14), (D, H), (-52, H), (-52, H - 14)], x0, x1, 2.5, "paint")
    for a, b in ((-IN, 2 - IN), (IN - 2, IN)):  # flanges that close the ends towards the lower side covers
        k.ex([*TOP[1:], (D, SEAM + 1.5)][::1], a, b, "paint")
    # loose tray on the top, where the operator puts the next deck
    k.slab(12, 214, -268, -150, H, H + 6, "paint2", 1.0, floor=False)
    k.slab(12, 17, -268, -150, H + 6, H + 40, "paint2", 1.5, floor=False)
    k.slab(17, 214, -154, -150, H + 6, H + 9, "steel", floor=False)
    for i in range(18):
        k.slab(22 + 10.5 * i, 24 + 10.5 * i, -262, -158, H + 6, H + 6.8, "paint", floor=False)
    return [k.out("top_cover", 30)]


def front_cover(arts, mat):
    k = K(arts, mat)
    k.on((0, -D, 0))
    x0, x1, z0 = SLOT
    a, b, c, d = DOOR
    a, b, c, d = a - 5, b + 5, c - 7, d + 28
    for p, q, r, s in (
        (-IN, x0, BASE, SEAM),
        (x0, x1, BASE, z0),
        (x1, a, BASE, SEAM),
        (a, b, BASE, c),
        (a, b, d, SEAM),
        (b, IN, BASE, SEAM),
    ):
        k.slab(p, q, r, s - (0.8 if s == SEAM else 0), -2.5, 0, "paint", floor=True)
    for p, q, r, s in ((a - 1, a, c, d), (b, b + 1, c, d), (a, b, c - 1, c), (a, b, d, d + 1)):  # reveal of the door
        k.slab(p, q, r, s, -24, -0.2, "paint2")
    # main line switch in its well
    k.slab(-322, -284, 268, 346, 0, 1.2, "chrome", 0.6, floor=False)
    k.slab(-317, -289, 273, 341, 1.2, 2.2, "black", floor=False)
    k.slab(-311, -295, 296, 324, 2.2, 13, "black", 3, floor=False)
    k.slab(-307, -299, 300, 308, 13, 13.6, "brass", floor=False)
    return [k.out("front_cover", 30)]


def lining(arts, mat):
    """Stainless cheeks and bright edges of the card opening."""
    k = K(arts, mat)
    x0, x1, z0 = SLOT
    edge = [(-56, H + 0.6), *parts.arc(ARC[0], ARC[1], ARC[2] + 0.8, 0, 90, 10), (-D - 0.8, z0)]
    for s, x in ((1, x0), (-1, x1)):
        a, b = sorted((x + s * 0.3, x + s * 10))
        parts.sheet(k, edge, a, b, 1.6, "chrome")
        cheek = [
            (-D + 2, z0),
            (-182, z0),
            (-182, 690),
            (-60, 790),
            (-60, H - 1),
            *[(y, z - 1) for y, z in parts.arc(*ARC, 0, 90, 6)],
        ]
        a, b = sorted((x + s * 8.6, x + s * 10.2))
        k.ex(cheek, a, b, "steel")
    k.slab(x0 + 0.4, x1 - 0.4, -D - 0.6, -D + 40, z0 - 1.5, z0, "chrome")
    return [k.out("lining", 30)]


def side_right(arts, mat, m):
    k = K(arts, mat)
    k.on((W, 0, 0), (0, 1, 0))
    k.quad([(-262, 716, 1.6), (-196, 716, 1.6), (-196, 734, 1.6), (-262, 734, 1.6)], "badge")
    k.slab(-264, -194, 714, 736, 0, 1.4, "steel", 0.5, floor=False)
    return [*parts.side("side_right", m, 1, W, D, SIDE, 784), k.out("badge_plate")]


def rear_cover(arts, mat):
    k = K(arts, mat)
    k.on((0, D, 0), (-1, 0, 0))  # x runs to the reader's left as one looks at the rear
    a, b, d = -338, -250, 372  # opening for the cables
    for p, q, r, s in ((-IN, a, BASE, H - 16), (b, IN, BASE, H - 16), (a, b, d, H - 16)):
        k.slab(p, q, r, s, -2.5, 0, "paint")
    for i in range(14):
        k.slab(-120, 200, 600 + 9 * i, 604 + 9 * i, 0, 1.6, "paint2", 0.5, floor=False)
    return [k.out("rear_cover", 30)]


def door(arts, mat):
    """Door over the control panel, hinged at its foot."""
    a, b, c, d = DOOR
    k = K(arts, mat)
    k.on((0, -D, 0))
    u0, u1, v0, v1 = a + 32, b - 32, d - 96, d - 34  # hollow of the grip
    for p, q, r, s in ((a, u0, c, d), (u1, b, c, d), (u0, u1, c, v0), (u0, u1, v1, d)):
        k.slab(p, q, r, s, -4, -1, "paint")
    n = k._add(
        [
            (u0, v0, -1),
            (u1, v0, -1),
            (u1, v1, -1),
            (u0, v1, -1),
            (u0 + 10, v0 + 6, -5),
            (u1 - 10, v0 + 6, -5),
            (u1 - 14, v1 - 4, -26),
            (u0 + 14, v1 - 4, -26),
        ]
    )
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], "paint2")
    k.poly([n + 4, n + 5, n + 6, n + 7], "paint2")
    for p, q, r, s in (
        (u0 - 4, u1 + 4, v1 + 3, v1 + 4),
        (u0 - 4, u1 + 4, v0 - 5, v0 - 4),
        (u0 - 5, u0 - 4, v0 - 5, v1 + 4),
        (u1 + 4, u1 + 5, v0 - 5, v1 + 4),
    ):
        k.slab(p, q, r, s, -1, -0.7, "void", floor=False)
    k.slab(a, a + 3, c, d, -32, -4, "paint2")
    k.slab(b - 3, b, c, d, -32, -4, "paint2")
    k.slab(a, b, c, c + 4, -32, -4, "paint2")
    return [k.out("door_front", 30)]


def plugboard(arts, mat):
    a, b, c, _ = DOOR
    k = K(arts, mat)
    m = (a + b) / 2
    k.slab(m - 102, m + 102, -D + 40, -D + 59, c + 118, c + 422, "alu", 1.0)
    k.on((m, -D + 39.6, 0))
    k.quad([(-98, c + 124, 0), (98, c + 124, 0), (98, c + 416, 0), (-98, c + 416, 0)], "plugboard")
    return [k.out("plugboard")]


def well(arts, mat):
    """Contact frame behind the door: what is seen when it is open."""
    a, b, c, d = DOOR
    k = K(arts, mat)
    k.slab(a - 6, b + 6, -D + 62, -D + 78, c + 20, d + 24, "bakelite")
    k.on((0, -D + 61.6, 0))
    k.quad([(a + 6, c + 40, 0), (b - 6, c + 40, 0), (b - 6, d - 40, 0), (a + 6, d - 40, 0)], "pins")
    k.at()
    for x in (a - 5, b + 2):
        k.slab(x, x + 3, -D + 62, -D + 150, c + 20, d + 22, "zinc")
    for x, s in ((a - 5, -1), (b + 5, 1)):  # toggle that presses the panel against the contacts
        k.at(x, -D + 84, 620).tube([(14, 0), (14, s * 5)], "steel", "x", 16)
        k.at(x, -D + 84, 560).tube([(8, 0), (8, s * 9)], "black", "x", 14)
    return [k.out("contact_frame")]


def fill(arts, mat):
    """Dark backs behind the openings of the closed reader."""
    a, b, c, d = DOOR
    k = K(arts, mat)
    k.slab(a - 9, b + 9, -D + 79, -D + 82, c - 12, d + 34, "void")
    k.slab(a - 12, a - 9, -D + 3, -D + 82, c - 12, d + 34, "void")
    k.slab(b + 9, b + 12, -D + 3, -D + 82, c - 12, d + 34, "void")
    x0, x1, z0 = SLOT
    k.slab(x0 + 1, x1 - 1, -112, -108, z0 - 4, 740, "void")
    k.slab(x0 + 1, x1 - 1, -D + 40, -108, z0 - 8, z0 - 4, "void")
    k.slab(-60, IN - 4, -D + 3, -D + 5, SEAM - 8, SEAM + 8, "void")
    k.slab(236, 352, D - 40, D - 36, BASE, 380, "void")
    return [k.out("fill_dark")]


def keys(arts, mat):
    """Three keys and five lamps on the rounded front edge: ([strip with keys], {lamp: object})."""
    return parts.keystrip(arts, mat, ARC, -8, 37, art.KEYS, art.LAMPS)


def hopper(arts, mat):
    """Back plate with its two white rails, bed, guide fingers and the bright plate below the deck."""
    k = K(arts, mat)
    c0, c1 = CARD
    (y0, z0), (y1, z1) = BED
    p0, p1 = (y0 + 4, z0 - 6), (-56, 860)
    d = ((p1[0] - p0[0]) / 117, (p1[1] - p0[1]) / 117)
    n = (-d[1], d[0])

    def lean(a, b, u0, u1, t0, t1, col):
        at = lambda u, t: (p0[0] + d[0] * u + n[0] * t, p0[1] + d[1] * u + n[1] * t)  # noqa: E731
        k.ex([at(u0, t0), at(u1, t0), at(u1, t1), at(u0, t1)], a, b, col)

    size = 134
    lean(c0 - 4, c1 + 4, 0, size, -3, 0, "grey")
    for x in (c0 + 46, c1 - 60):
        lean(x, x + 14, 1, size - 0.5, 0, 1, "white")
    lean(c0 - 7, c0 - 4, 0, 82, -3, 44, "grey")
    lean(c1 + 4, c1 + 7, 0, 82, -3, 44, "grey")
    k.ex([(y0, z0 - 6), (y0, z0), (y1, z1), (y1, z1 - 6)], c0, c1, "steel")
    # bright plate that runs down before the feed, with the thumb notch in its upper edge
    pa, pb = (y1 - 2, z1 + 1), (-262, 606)
    m = (c0 + c1) / 2
    notch = [(m + 21 * cos(a), 21 * sin(a)) for a in range(180, 361, 20)]
    top = [(c0, 0), *notch, (c1, 0)]
    L = ((pb[0] - pa[0]) ** 2 + (pb[1] - pa[1]) ** 2) ** 0.5
    e = ((pa[0] - pb[0]) / L, (pa[1] - pb[1]) / L)
    pt = lambda x, v, o: (x, pa[0] + e[0] * v - e[1] * o, pa[1] + e[1] * v + e[0] * o)  # noqa: E731
    for o, flip in ((1.2, False), (0, True)):
        a = k._add([pt(x, v, o) for x, v in top])
        b = k._add([pt(x, -L, o) for x, _ in top])
        for i in range(len(top) - 1):
            f = [b + i, b + i + 1, a + i + 1, a + i]
            k.poly(f[::-1] if flip else f, "steel")
    k.slab(c0, c1, pb[0] - 2, pb[0] + 6, pb[1] - 5, pb[1], "steel")
    # two white guide fingers before the cards
    for x in (c0 + 46, c1 - 46):
        y, z = y1 - 3, z1
        for o in (0, -2):
            i = k._add([(x - 16, y + o, z - 1), (x + 16, y + o, z - 1), (x, y + o, z + 34)])
            k.poly([i, i + 1, i + 2] if o else [i + 2, i + 1, i], "white")
        i = k._add(
            [
                (x - 16, y, z - 1),
                (x - 16, y - 2, z - 1),
                (x, y - 2, z + 34),
                (x, y, z + 34),
                (x + 16, y, z - 1),
                (x + 16, y - 2, z - 1),
            ]
        )
        k.poly([i, i + 3, i + 2, i + 1], "white")
        k.poly([i + 4, i + 5, i + 2, i + 3], "white")
    return [k.out("hopper", 30)]


def cards(arts, mat, thick=24):
    """The deck on the bed, on its face, nines edge to the rear; it sinks as the reader feeds."""
    k = K(arts, mat)
    c0, c1 = CARD
    (y0, z0), (y1, z1) = BED
    L = 82.6
    e = ((y0 - y1) / L, (z0 - z1) / L)  # to the rear along the bed
    up = (-e[1], e[0])
    k.m = parts.lean(((c0 + c1) / 2, y1, z1), e, up)
    w = (c1 - c0) / 2 - 0.8
    k.slab(-w, w, 0.5, L - 0.5, 0.3, thick, "card")
    k.quad([(-w, 0.4, 0.3), (w, 0.4, 0.3), (w, 0.4, thick), (-w, 0.4, thick)], "deck")
    k.quad(
        [(-w, 0.5, thick + 0.1), (w, 0.5, thick + 0.1), (w, L - 0.5, thick + 0.1), (-w, L - 0.5, thick + 0.1)], "card"
    )
    return [k.out("card_deck")]


def weight(arts, mat):
    """Card weight that lies on the deck."""
    k = K(arts, mat)
    c0, c1 = CARD
    (y0, z0), (y1, z1) = BED
    L = 82.6
    e = ((y0 - y1) / L, (z0 - z1) / L)
    k.m = parts.lean(((c0 + c1) / 2, y1, z1), e, (-e[1], e[0]))
    k.slab(-34, 34, 10, 72, 24.4, 31, "chrome", 2, floor=False)
    k.at()
    y, z = (y0 + y1) / 2, (z0 + z1) / 2 + 31
    k.at((c0 + c1) / 2, y, z).tube([(5, -1), (5, 9), (12, 13), (12, 20), (8, 23)], "black", "z", 16)
    return [k.out("card_weight")]


def stacker(arts, mat):
    """Tray that rises to the front, with its rails, and the sliding plate that the cards push outwards."""
    k = K(arts, mat)
    (y0, z0), (y1, z1) = TRAY
    L = ((y0 - y1) ** 2 + (z0 - z1) ** 2) ** 0.5
    e = ((y1 - y0) / L, (z1 - z0) / L)
    k.m = parts.lean(((CARD[0] + CARD[1]) / 2, y0, z0), e, (e[1], -e[0]))
    w = 105
    k.slab(-w, w, 0, L, -4, 0, "paint2")
    for s in (-1, 1):
        a, b = sorted((s * w, s * (w - 4)))
        k.slab(a, b, 0, L, 0, 30, "paint2")
        k.slab(a - 1, b + 1, 0, L + 1, 30, 32, "chrome", 0.5)
    k.slab(-w, w, L - 5, L, -44, 14, "paint2", 1.5)
    k.slab(-w, w, L - 46, L - 5, -44, -4, "paint2")
    k.slab(-2, 2, 40, 150, 0, 0.6, "void", floor=False)  # slot of the sliding plate
    k.slab(-3, 3, 96, 110, 0, 12, "brass", 1, floor=False)
    # sliding plate with the notch for the thumb
    p, h = 80, 58
    out = [
        (-p, 0),
        (p, 0),
        (p, h - 8),
        (p - 8, h),
        (34, h),
        *[(28 * cos(a), h - 4 + 24 * sin(a)) for a in range(0, -181, -20)],
        (-34, h),
        (8 - p, h),
        (-p, h - 8),
    ]
    a = k._add([(x, 18, v) for x, v in out])
    b = k._add([(x, 20.5, v) for x, v in out])
    n = len(out)
    k.poly([a + i for i in range(n)], "grey")
    k.poly([b + i for i in reversed(range(n))], "grey")
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + j, a + i, b + i, b + j], "grey")
    return [k.out("stacker", 30)]


def drum(arts, mat):
    """Stacker drum with the grippers that carry each card round into the stacker."""
    y, z, r = DRUM
    k = K(arts, mat)
    k.at(0, y, z).tube([(9, CARD[0] - 6), (9, CARD[1] + 6)], "steel", "x", 12)
    for x in (-240, -183, -126):
        k.at(x, y, z).tube([(r - 3, -13), (r, -11), (r, 11), (r - 3, 13)], "alu", "x", 24)
        for i in range(4):
            k.at(x, y, z, rx=90 * i + 20)
            k.slab(-9, 9, -7, 9, r - 1, r + 3, "black", 1.0, floor=False)
            k.slab(-6, 6, -9, -5, r - 6, r + 5, "steel", floor=False)
    k.at()
    return [k.out("stacker_drum")]


def cables(arts, mat):
    """Two thick cables from the connectors at the rear to the floor."""
    k = K(arts, mat)
    k.on((0, D - 34, 0), (-1, 0, 0), (0, 0, 1))
    k.slab(-336, -252, 100, 366, 0, 18, "zinc", 1.5)
    k.slab(-326, -262, 340, 352, 18, 26, "steel", 1.0, floor=False)
    k.slab(-326, -262, 114, 126, 18, 26, "steel", 1.0, floor=False)
    k.at()
    for x, y in ((276, 0), (314, 6)):
        parts.loom(
            k,
            [
                (x, D - 26, 190),
                (x, D + 22, 176),
                (x - 2, D + 42 + y, 110),
                (x - 3, D + 44 + y, 40),
                (x - 3, D + 44 + y, 1),
            ],
            15,
            12,
            "cable",
            4,
        )
        k.at(x, D - 14, 188, rx=78).tube([(20, -12), (20, 12), (16, 18)], "black", "z", 14)
        k.at(x - 3, D + 44 + y, 0).tube([(24, 0), (24, 2), (20, 4)], "black", "z", 16)
        k.at()
    return [k.out("cables_rear", 50)]


def base(arts, mat):
    k = K(arts, mat)
    k.slab(-361, 361, -358, 358, 82, 88, "frame")
    for x in (-304.8, 304.8):
        for y in (-304.8, 304.8):
            parts.caster(k, x, y, turn=(18, -25, 40, 8)[(x > 0) * 2 + (y > 0)])
    return [k.out("base")]


def far(m, c):
    from machines.ibm7094_kit import box

    x0, x1, z0 = SLOT
    y, z, r = ARC
    out = []
    prof = [(D, 78), (D, H), *parts.arc(y, z, r, 0, 90, 3), (-D, 78)]
    for a, b in ((-IN, x0), (x1, IN)):
        out.append(geo.prism("f", prof, "x", a, b, c))
    out.append(
        geo.prism(
            "f",
            [(D, 78), (D, H), (-56, H), (-122, 742), (-204, 760), (-262, 606), (-230, 512), (-D, z0), (-D, 78)],
            "x",
            x0,
            x1,
            c,
        )
    )
    out.append(geo.prism("f", [(-60, H - 2), (-58, 860), (-61, 860), (-66, H - 2)], "x", CARD[0], CARD[1], c))
    out.append(geo.prism("f", [(-215, 500), (-222, 516), (-418, 592), (-424, 564), (-400, 558)], "x", -302, -84, c))
    for s in (-1, 1):
        out.append(
            geo.prism(
                "f",
                geo.rrect(SIDE, 2 * D, (33, 33, 1, 1) if s > 0 else (1, 1, 33, 33), 2, s * (W - SIDE / 2), 0),
                "z",
                78,
                784,
                c,
            )
        )
        for y in (-304.8, 304.8):
            out.append(geo.cylinder("f", 38, s * 304.8 - 22, s * 304.8 + 22, "x", c, (y, 38), 8))
    out.append(box("f", 12, 214, -268, -150, H, H + 6, c))
    out.append(box("f", 12, 17, -268, -150, H + 6, H + 40, c))
    return out


def lamps(obs):
    return [mark(o, n) for n, o in obs.items()]
