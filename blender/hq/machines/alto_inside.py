"""The processor chassis of the Alto II that runs out of its cabinet: sheet metal, cards, backplane, fans, supplies, cables.
Cabinet frame, see alto_layout.py for the places and alto.sources.md, "Inside", for the sources."""

import math
import random

import geo
import pipeline as pl
from inside import cable
from machines import alto_layout as lay
from machines.alto_cabinet import screw
from machines.ks10_racks_cards import bar, facing, rod

H, Z0, Z1, REAR = lay.HALF, lay.BASE, lay.TOP, lay.REAR
T = 1.6  # thickness of the sheets


# --- sheet metal: objects in the yellow chromate --------------------------------


def sheet(m, name, x0, x1, y0, y1, z0, z1, r=0.0):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["chromate"], r, 1)


def shell(m, arts):
    """Tray, sides, top sheet, front corners, rear cross bar. The rear plate is the closed model's own."""
    g, out = m["chromate"], []
    out.append(sheet(m, "tray", -H, H, -26, REAR, Z0, Z0 + T))
    for s, (a, b) in ((-1, lay.OPEN_L), (1, lay.OPEN_R)):
        x = sorted((s * H, s * (H - T)))
        out.append(sheet(m, "side", *x, b, REAR, Z0, Z1 - 8))
        out.append(sheet(m, "side", *x, -12, a, Z0, Z1))
        out.append(sheet(m, "lip", *x, a, b, Z0, Z0 + 12))
        wing = sorted((s * H, s * 226))
        out += [sheet(m, "wing", *wing, -28, -26.4, z0, z1) for z0, z1 in ((30, 120), (180, 300))]
        out.append(sheet(m, "wing", *x, -28, -12, 30, 300))
        for z, ys in ((291, (350, 405, 458, 512, 570)), (322, (420, 556)), (74, (346, 402, 460, 516, 572))):
            for y in ys if s > 0 else ys[::2]:
                head = geo.cylinder("screw", 4.4, 0, 2.2, "x", m["steel"], (y, z), 12, 0.8)
                out.append(geo.move(head, (H if s > 0 else -H - 2.2, 0, 0)))
    yl, yr, k, n = lay.OPEN_L, lay.OPEN_R, lay.NOOK_L, lay.NOOK_R
    e = H - 0.2
    top = [(-e, 48), (k, 48), (k, -12), (n, -12), (n, 48), (e, 48), (e, yr[0]), (lay.CARD_X + 2, yr[0]), (lay.CARD_X + 2, yr[1]), (e, yr[1]), (e, 352),
           (-e, 352), (-e, yl[1]), (lay.BACK_X - 3, yl[1]), (lay.BACK_X - 3, yl[0]), (-e, yl[0])]  # fmt: skip
    out.append(geo.prism("top", top, "z", Z1 - T, Z1, g))
    out.append(sheet(m, "toplip", -e, e, 351, 352.6, Z1 - 12, Z1))
    for x in (k, n):
        out.append(sheet(m, "nook", x - T / 2, x + T / 2, -12, 48, Z0 + T, Z1 - T))
    out.append(sheet(m, "breakerplate", -H + T, k - T / 2, 16, 47, 336, 337.6))
    for y in (602, 618.4):
        out.append(sheet(m, "crossbar", -H + T, H - T, y, y + T, 332, Z1))
    out.append(sheet(m, "crossbar", -H + T, H - T, 602, 620, 330.4, 332))
    # covers of the frame that holds the cards: posts with the slot numbers
    for y0, y1 in ((lay.BULK_F, 99), (288, lay.BULK_R + T)):
        out.append(sheet(m, "post", lay.CARD_X - 14, lay.CARD_X - 12.4, y0, y1, Z0 + T, Z1 - T))
    for y in (lay.BULK_F, lay.BULK_R):
        out += bulkhead(m, y)
    return out


def bulkhead(m, y):
    """Upright sheet with two openings for every slot: built of its ribs, so the cards show through."""
    a, b = lay.BULK_X
    out = [
        sheet(m, "bulk", x0, x1, y, y + T, Z0 + T, Z1 - T)
        for x0, x1 in ((a - 14, a + 12), (-14, 2), (b - 24, b - 12.4))
    ]
    for i in range(lay.SLOTS + 1):
        z = lay.slot(1) + lay.PITCH * (0.5 - i) + 1
        top = min(z + 3.4, Z1 - T)
        out.append(sheet(m, "bulkrib", a + 12, b - 24, y + 0.1, y + T - 0.1, z - 3.4, top - 1.2))
        out.append(
            sheet(m, "bulklip", a + 12, b - 24, y - 0.2, y + T + 0.4, top - 1.2, top)
        )  # the edge catches the light
    return out


def strip(k, x, y, n, along, z, step=9.5):
    """Barrier strip: black, a screw in every compartment."""
    ln = n * step + 3
    ax, ay = (ln, 16) if along == "x" else (16, ln)
    bar(k, x - ax / 2, x + ax / 2, y - ay / 2, y + ay / 2, z, z + 8, "black")
    for i in range(n + 1):
        q = -ln / 2 + 1.5 + i * step
        a, b = (x + q, y) if along == "x" else (x, y + q)
        w, d = (1.4, 16) if along == "x" else (16, 1.4)
        bar(k, a - w / 2, a + w / 2, b - d / 2, b + d / 2, z + 8, z + 14, "black", False)
        if i < n:
            a, b = (a + step / 2, b) if along == "x" else (a, b + step / 2)
            rod(k, 3.2, "z", z + 8, z + 10, a, b, "tin", 6)


def fittings(k):
    """Small and printed things on the sheets."""
    facing(k, "r", lay.BULK_F + 1, 98, Z0 + 1, Z1 - 2, lay.CARD_X - 12.3, "numbers")
    facing(k, "r", 289, lay.BULK_R + 1, Z0 + 1, Z1 - 2, lay.CARD_X - 12.3, "numbers")
    k.at()
    z = Z1 + 0.15

    def lying(name, x, y, w, h, turn):
        """Label on the top sheet; turn = which way its text reads."""
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        k.quad(
            [
                (x + p * c - q * s, y + p * s + q * c, z)
                for p, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))
            ],
            name,
        )

    lying("warn_disk", -128, 212, 98, 38, -90)
    lying("extended", -100, 212, 82, 10, -90)
    lying("warn_slide", -24, 72, 74, 26, 0)
    k.quad(
        [(-H + 2, 17, 337.8), (lay.NOOK_L - 2, 17, 337.8), (lay.NOOK_L - 2, 46, 337.8), (-H + 2, 46, 337.8)], "breaker"
    )
    rod(k, 7, "z", 337.8, 340.5, -179, 32, "tin", 6)
    rod(k, 4.6, "z", 340.5, 344, -179, 32, "tin", 10)
    k.at().wire([(-179, 32, 344), (-179, 28, 357)], 2.0, "tin", 6)
    bar(k, -198, -160, 18, 46, 268, 335, "black")
    for x0, x1, y0, y1 in (
        (-H + 1, H - 1, 351.6, 354.4),
        (-H + 2, H - 2, 601, 603.6),
        (-H + 2, H - 2, 617.6, 620.6),
    ):  # nylon edging
        n = 60
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            bar(k, a, a + (x1 - x0) / n * 0.62, y0, y1, Z1 - 2.6, Z1 + 1.4, "nylon", False)


def harness(k):
    """Loose leads: down between the cards and the first light blue supply, and from the supplies across the tray."""
    r = random.Random(4)
    for c in ("loomr", "loomr", "loomo", "loomo", "black", "black", "lugy", "loomw", "purple"):
        x, _ = r.uniform(168, 196), r.uniform(317, 325)
        way = [(x + r.uniform(-6, 6), 321, 340)]
        for z, wide in ((306, 9), (262, 4), (216, 9), (172, 4), (120, 13), (64, 9), (18, 14)):
            t = (340 - z) / 322
            way.append(
                (184 - 24 * t + r.uniform(-wide, wide), 319 + r.uniform(-4, 4) * min(1, wide / 6), z + r.uniform(-4, 4))
            )
        cable(k.at(), way, r.uniform(1.5, 2.1), c, 5, 3)
    for z, x in ((262, 178), (172, 171)):
        k.at().wire(
            [(x + 10 * math.cos(a * math.pi / 5), 319 + 7.5 * math.sin(a * math.pi / 5), z + a % 2) for a in range(11)],
            1.1,
            "nylon",
            4,
        )
    x, y = lay.TB1
    strip(k, x, y, 6, "y", Z0 + T, 13)  # barrier strip TB1 on the tray, two plates joining its screws in pairs
    for i in (0, 2):
        bar(k, x - 7, x - 2, y - 38 + 13 * i, y - 16 + 13 * i, Z0 + T + 10, Z0 + T + 11, "tin")
    for i, c in enumerate(("loomo", "loomr", "loomw", "loomo", "lugy", "black")):  # over the tray to the barrier strip
        to = y - 32.5 + 13 * i
        crimp = lug(k, (x + 4, to, Z0 + T + 11.5), (x + 13, to, Z0 + T + 13), "lugb", 2.8)
        q = 3.4 * (i % 3) + r.uniform(-1, 1)
        cable(
            k.at(),
            [
                (74, 520 + q, 300 - 3 * i),
                (72, 508 + q, 262 - 3 * i),
                (58 - q, 478, 190),
                (38 + q, 452 + 2 * i, 104),
                (18, 424 + q, 38 + 3 * (i // 3)),
                crimp,
            ],
            1.7,
            c,
            5,
            4,
        )


# --- fans -----------------------------------------------------------------------


def fans(k):
    y0, y1 = lay.FAN_Y
    r = lay.FAN / 2
    for x, z in lay.FANS:
        a, b = z - r, z + r
        bar(k, x - r, x + r, y0 + 6, y1, a, b, "black")
        facing(k, "f", x - r, x + r, a, b, y0 + 5.9, "fan")
        k.at(x, 0, z).tube([(21, y0 + 5), (22, y0 + 1.5), (20, y0)], "hub", "y", 20)
        for q in (30, 38, 46, 54):  # wire guard
            ring = [
                (x + q * math.cos(math.pi * i / 10), y0 - 1.5, z + q * math.sin(math.pi * i / 10)) for i in range(21)
            ]
            k.at().wire(ring, 0.8, "zincd", 3)
        for i in range(4):
            c, s = math.cos(math.pi * (0.25 + i / 2)), math.sin(math.pi * (0.25 + i / 2))
            k.at().wire([(x + 24 * c, y0 - 0.8, z + 24 * s), (x + 70 * c, y0 - 0.8, z + 70 * s)], 1.1, "zincd", 4)
    bar(k, lay.NOOK_L + 1, lay.NOOK_R - 1, y1, y1 + 1.6, Z0 + T, Z1 - T, "black")  # the sheet they are screwed to
    cable(k.at(), [(-18, y1 - 4, 300), (-18, y0 + 4, 240), (-17, y0 + 2, 180), (-19, y0 + 4, 60)], 2.4, "black", 5, 3)
    bar(k, -30, -6, y0 + 2, y0 + 12, 172, 186, "black")


def filter_frame(k):
    """Expanded metal in a folded frame, in front of the fans."""
    x0, x1, z0, z1, y = -138, 96, 40, 320, -24.0
    for a, b, c, d in ((x0, x1, z0, z0 + 6), (x0, x1, z1 - 6, z1), (x0, x0 + 6, z0, z1), (x1 - 6, x1, z0, z1)):
        bar(k, a, b, y, y + 9, c, d, "zincs")
    for i in range(3):
        for j in range(5):
            for way, at in (("f", y + 3), ("b", y + 4)):
                facing(k, way, x0 + 78 * i, x0 + 78 * (i + 1), z0 + 56 * j, z0 + 56 * (j + 1), at, "mesh")


# --- cards ------------------------------------------------------------------------

COLOUR = {
    14: "sred",
    16: "teal",
    18: "black",
    22: "black",
    24: "black",
    "x14": "sred",
    "x16": "teal",
    "net": "black",
    "ram": "black",
}
TOPS = {14: "s14", 16: "s16", 18: "s18", 22: "s18", 24: "s18", "x14": "s14", "x16": "s16", "e16": "s16o", "e18": "s18o"}


def part(k, kind, x, y, z):
    """One chip in its socket: ten or twenty triangles, pins drawn. `x`, `y` = its middle."""
    if isinstance(kind, str) and kind[0] in "sh" and kind[1:].isdigit():  # resistor strip on edge
        ln = float(kind[1:])
        k.at(x, y, z).box(*((ln, 2.4) if kind[0] == "s" else (2.4, ln)), 6.0, "chip")
        return
    n = kind if isinstance(kind, int) else {"x14": 14}.get(kind, 16)
    state = kind[0] if kind in ("e16", "e18", "p16", "p18") else ""
    if state:  # an empty socket, or a chip under a paper label
        n = int(kind[1:])
        kind = kind if state == "e" else n
    ln = n / 2 * 2.54 + 1.6
    w = 17.0 if kind == 24 else 9.4
    k.at(x, y, z, rz=0 if isinstance(kind, str) and not state else 90)  # the box's length lies along y before the turn
    if kind == "ram":
        k.box(7.8, ln - 1, 1.2, "tin", taper=0.1)
        k.box(6.8, ln - 1.4, 2.4, "ceramic", z=1.2, top="ram")
        return
    if kind == "net":  # green ceramic, close to the board, white legs
        k.box(8.6, 19.6, 1.6, "tin", taper=0.4)
        k.box(7.8, 20.6, 7.4, "net", z=1.6, top="net")
        return
    f = len(k.t)
    k.box(w, ln, 4.4, COLOUR[n if state else kind], top=TOPS[kind])
    u0, v0, u1, v1 = k.rects[TOPS[n if state else kind] + "e"][0]
    k.t[f + 1] = k.t[f + 3] = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]  # coloured wall and legs
    if state == "e":
        return
    if kind == 24:
        k.box(13.6, ln - 2.4, 4.0, "ceramic", z=4.4, top="rom", taper=0.3)
    else:
        k.box(6.3, ln - 2.6, 3.6, "chip", z=4.2, top="paper" if state else "chip", taper=0.3)


def lever(k, y, z, side):
    """Bent metal lever at a corner of the lever edge."""
    x = lay.CARD_X
    pts = [
        (x - 10, y - side * 6, z + 2.4),
        (x + 3, y - side * 3, z + 2.4),
        (x + 13, y + side * 1, z - 3),
        (x + 30, y + side * 9, z - 4),
    ]
    k.at().wire(pts, 2.5, "zincd", 4)
    rod(k, 2.6, "z", z, z + 6, x - 8, y - side * 6, "tin", 6)


def card(n):
    """Drawing function for the card in slot n."""
    name, _, tongues = lay.CARDS[n]
    z, x, y1 = lay.slot(n), lay.CARD_X, lay.CARD_Y

    def draw(k):
        a, b = x - lay.LONG, y1 - lay.WIDE
        k.at()
        q = [(a, y1), (a, b), (x, b), (x, y1)]  # seen from above: the drawing's left is at the rear
        u0, v0, u1, v1 = k.rects["c_" + name][0]
        i = k._add([(*p, z) for p in q])
        k.poly([i, i + 1, i + 2, i + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        u0, v0, u1, v1 = k.rects["under"][0]
        j = k._add([(*p, z - T) for p in q])
        k.poly([j + 3, j + 2, j + 1, j], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
        for p in range(4):
            k.poly([j + p, j + (p + 1) % 4, i + (p + 1) % 4, i + p], "cardedge")
        # contacts at the backplane, tongues at the lever edge
        for u, w, c0, c1 in [
            (lay.WIDE / 2, 158.0, x - lay.DEEP, a),
            *((sum(t) / 2, t[1] - t[0], x, x + 14.5) for t in tongues),
        ]:
            yy = y1 - u
            bar(k, c0, c1, yy - w / 2, yy + w / 2, z - T, z, "cardedge")
            m = max(1, round(w / 60))
            for f in range(m):
                p, r = yy - w / 2 + w * f / m, yy - w / 2 + w * (f + 1) / m
                k.at().quad(
                    [(c0, r, z + 0.1), (c0, p, z + 0.1), (c1, p, z + 0.1), (c1, r, z + 0.1)]
                    if c1 > a + 1
                    else [(c1, p, z + 0.1), (c1, r, z + 0.1), (c0, r, z + 0.1), (c0, p, z + 0.1)],
                    "fingers",
                )
        bar(k, a + 5, a + 8, b + 4, y1 - 4, z, z + 6, "zincs")  # stiffener
        for v, kind, us in lay.chips(name):
            for u in us:
                part(k, kind, x - v, y1 - u, z)
        lever(k, b + 1, z, -1)
        lever(k, y1 - 1, z, 1)

    return draw


def sockets(k):
    """The connectors of the backplane that take the cards, and the guides at both sides."""
    a = lay.CARD_X - lay.DEEP + 12
    for n in range(1, lay.SLOTS + 1):
        z = lay.slot(n) - T / 2
        for s in (-1, 1):
            bar(
                k,
                lay.BACK_X + 1.6,
                a - 4,
                112,
                276,
                z + (1.0 if s > 0 else -5.4),
                z + (5.4 if s > 0 else -1.0),
                "lhrdark",
            )
        for y0, y1 in ((96.6, 101.0), (286.0, 290.4)):
            bar(k, a + 30, lay.CARD_X - 16, y0, y1, z - 3.6, z - 1.4, "zincd")


# --- backplane ----------------------------------------------------------------------


def back_board(k):
    x, (y0, y1), (z0, z1) = lay.BACK_X, lay.BACK_Y, lay.BACK_Z
    bar(k, x, x + 1.6, y0, y1, z0, z1, "tin")
    facing(k, "l", y0, y1, z0, z1, x - 0.1, "back")
    for y, z in ((lay.BACK_Y[0] + 14, z) for z in (322, 262, 206, 150, 96, 40)):
        rod(k, 2.8, "x", x - 2, x, y, z, "tin", 8)


def pins(k):
    """2562 wire-wrap pins, each a slim three-sided spike."""
    x = lay.BACK_X
    k.at()
    for n in range(1, lay.SLOTS + 1):
        for dz in (-3.2, 3.2):
            z = lay.slot(n) + dz
            for i in range(lay.PINS):
                y = lay.PIN_Y[1] - 2.0 - i * 2.54
                j = k._add([(x, y - 0.5, z - 0.3), (x, y + 0.5, z - 0.3), (x, y, z + 0.55), (x - 11, y, z)])
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    k.poly([j + b, j + a, j + 3], "pinhead" if n > 3 else "tin")


def wraps(k):
    """The upper layers of wrapped wire, a pale loop at the lower rear, two blue ones at the lower front."""
    r, x = random.Random(21), lay.BACK_X
    lo, hi = lay.PIN_Y
    for i in range(290):
        n = r.choices(range(1, 22), [4 if 2 < q < 13 else 1.2 for q in range(21)])[0]
        m = min(21, max(1, n + r.choice((-6, -3, -2, 1, 1, 2, 3, 4, 7))))
        y = r.uniform(lo + 4, hi - 4)
        q = min(hi - 3, max(lo + 3, y + r.gauss(0, 42)))
        d = x - r.uniform(3, 9)
        za, zb = lay.slot(n) + 3.2, lay.slot(m) - 3.2
        c = r.choices(("wrap", "wrapdark", "wrapl", "loomw", "lugy"), (12, 7, 3, 1, 0.5))[0]
        k.at().wire(
            [
                (d + 2, y, za),
                (d, y + (q - y) * 0.12, za + 3.5),
                (d, y + (q - y) * 0.9, za + r.uniform(1, 5)),
                (d, q, zb + (za - zb) * 0.7),
                (d + 2, q, zb),
            ],
            0.42,
            c,
            3,
        )
    cable(
        k.at(),
        [
            (x - 6, 262, 290),
            (x - 11, 258, 180),
            (x - 13, 262, 70),
            (x - 14, 252, 44),
            (x - 13, 244, 58),
            (x - 12, 254, 84),
            (x - 10, 236, 150),
        ],
        0.5,
        "loomw",
        3,
        4,
    )
    for i in range(3):
        o = i * 5.0
        cable(
            k.at(),
            [
                (x - 11, 178 - o, 116),
                (x - 16, 172 - o, 90),
                (x - 20, 170 - o * 0.4, 58),
                (x - 16, 160 - o, 60),
                (x - 11, 158 - o, 96),
            ],
            0.8,
            "wrapl",
            4,
            3,
        )


def back_fittings(k):
    x = lay.BACK_X
    for _, y in lay.LEDS:
        k.at(0, y, 344).tube([(3, x - 7), (3, x - 5.4), (2.4, x - 5.4), (2.4, x - 13), (1.2, x - 15)], "led", "x", 8)
        bar(k, x - 6, x, y - 3, y + 3, 341, 347, "led")
    y, z = lay.SWITCH
    bar(k, x - 10, x, y - 6, y + 6, z - 3, z + 3, "led")
    bar(k, x - 11, x, y - 4, y + 4, z - 2.4, z + 2.4, "tin")
    k.at().wire([(x - 12, y, z + 2), (x - 22, y, z + 9)], 1.6, "tin", 6)
    for y0, y1 in lay.BARS:  # channels with raised edges
        bar(k, x - 5, x, y0, y1, *lay.BAR_Z, "ceramic")
        for a in (y0, y1 - 2):
            bar(k, x - 9, x - 5, a, a + 2, *lay.BAR_Z, "ceramic")
    for y, z in (*lay.STUDS, *lay.POSTS):
        rod(k, 5.6, "x", x - 9, x - 5, y, z, "tin", 6)
        rod(k, 7.0, "x", x - 6.2, x - 5, y, z, "tin", 10)
        rod(k, 2.6, "x", x - 16, x - 9, y, z, "tin", 8)
    for z in (96, 206):
        rod(k, 2.0, "z", z - 5, z + 5, x - 3, 97, "giltdark", 6)
        k.at().wire([(x - 1, 97, z - 11), (x - 3, 97, z - 9), (x - 3, 97, z + 9), (x - 1, 97, z + 11)], 0.5, "tin", 4)


def lug(k, p, q, col, r=3.4):
    """Insulated crimp lug from the stud p towards q."""
    a, b = geo.Vector(p), geo.Vector(q)
    d = (b - a).normalized()
    k.at().wire([a, a + d * 9], 2.2, "tin", 4)
    k.at().wire([a + d * 8, a + d * 19], r, col, 6)
    return a + d * 19


def back_loom(k):
    """Thin leads that stay with the backplane: light blue pair at the posts, yellow and dark ones in clamps along the foot."""
    x = lay.BACK_X - 9
    for (y, z), e in zip(lay.POSTS, (330, 322), strict=True):
        p = lug(k, (x, y, z), (x - 1, y + 9, z - 6), "lugb", 2.8)
        cable(
            k.at(),
            [p, (x - 3, 317, z - 30), (x - 3, 313, 288), (x - 2, e - 4, 262), (x + 6, e + 4, 276)],
            1.2,
            "wrapl",
            5,
            4,
        )
    for i, c in enumerate(("lugy", "black", "lugy", "purple", "black")):
        o = i * 2.6
        cable(
            k.at(),
            [
                (x - 10 - o, 318, 24 + o),
                (x - 12 - o, 270, 27),
                (x - 11 - o * 0.6, 214, 24 + o),
                (x - 12 - o, 150, 27),
                (x - 14, 84, 30 + o),
                (x - 10, 60, 34),
            ],
            1.3,
            c,
            5,
            3,
        )
    for y in (122, 180, 246):
        bar(k, x - 26, x - 6, y - 4, y + 4, Z0 + T, 17, "nylon")
        bar(k, x - 24, x - 8, y - 2, y + 2, 17, 34, "nylon")


# --- slides ---------------------------------------------------------------------------------


def slide(k, x0, x1, y0, y1, z0, z1, col="zincs"):
    """One member of a slide: a channel, mirrored to both sides. x0 and x1 are the distances from the middle."""
    for s in (-1, 1):
        a, b = sorted((s * x0, s * x1))
        bar(k, a, b, y0, y1, z0, z1, col)
        for y in (y0 + 40, (y0 + y1) / 2, y1 - 40):
            rod(k, 3.6, "x", s * x0 - 0.7, s * x0 + 0.7, y, (z0 + z1) / 2, "zincd", 8)


def fixed_slides(k):
    slide(k, 222.6, 228, 14, 600, 28, 62)
    slide(k, 228.6, 234, 14, 600, 447, 489)
    for s in (-1, 1):  # angles to the rails
        for z in (30, 450):
            for y in (12, 596):
                bar(k, *sorted((s * 228, s * 242)), y, y + 18, z, z + 26, "zincd")


def mid_chassis(k):
    slide(k, 217, 222, 40, 590, 31, 59)


def mid_drive(k):
    slide(k, 223.2, 227.6, 40, 590, 450, 486)


def chassis_slides(k):
    slide(k, H + 0.4, 216.4, -8, 606, 11.5, 25)
    for s in (-1, 1):
        bar(k, *sorted((s * 212, s * 216)), 318, 346, 34, 46, "tin")  # stop lever


# --- everything small in one mesh -------------------------------------------------------------


def screws(m, arts):
    """Two screws a side through the rear plate, two through the wings."""
    out = []
    for x in (-206, 206):
        out += screw(m, arts, x, 126, 620.6, 3.6)
    return out


def gilt(m, obs, size=360.0):
    """Lay the drawn chromate tile over every sheet in true size, each sheet from another place of it. Cut edges, lips and
    the rear cross bar are the bright gold of the folds."""
    bright, dark = m["chromedge"], m["chromdark"]
    for nr, ob in enumerate(obs):
        if not any(x and x.name == m["chromate"].name for x in ob.data.materials):
            continue
        la = pl.layer(ob.data, "art").data
        ob.data.materials.append(bright)
        if ob.name.split(".")[0] == "termcover":
            ob.data.materials[0] = dark
        last, gold = len(ob.data.materials) - 1, ob.name.split(".")[0] in ("crossbar", "bulklip", "toplip")
        du, dv = nr * 0.381 % 1, nr * 0.617 % 1
        for f in ob.data.polygons:
            if ob.data.materials[f.material_index].name not in (m["chromate"].name, dark.name):
                continue
            n = [abs(v) for v in f.normal]
            i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
            for li in f.loop_indices:
                c = ob.matrix_world @ ob.data.vertices[ob.data.loops[li].vertex_index].co
                la[li].uv = (c[i] / size + du, c[j] / size + dv)
            c = [ob.data.vertices[v].co for v in f.vertices]
            if gold or min(max(p[q] for p in c) - min(p[q] for p in c) for q in (i, j)) < 2.6:
                f.material_index = last
    return obs
