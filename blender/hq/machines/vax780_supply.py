"""H7100 power supply of the VAX-11/780: front box, rear panel, inside, side cover, and the leads to the backplanes.
Laid out from DEC's print set and the figures of the power system manual. Frame as in vax780_layout.py; `h` below counts
from the lower edge of the supply, `s` along its depth from the front. Sources: vax780_racks.sources.md, "Inside"."""

import random

from machines import vax780_layout as lay

W, DEP, FACE = lay.SUPPLY
BOX = 78.0  # depth of the front box
CH = 273.0  # height of chassis and rear panel
H0 = lay.SUPPLY_Z + 3  # lower edge of the chassis
BACK = lay.SUPPLY_Y + DEP  # outer face of the rear panel
INLET = (37.5, 247.0)  # across and down from the top left corner
BATTERY = (146.0, 247.0)
BREAKER = 147.0
BARS = ((102.0, 131.5), (133.5, 164.0))  # the two bus bars across the rear panel
BUS_H = (110.0, 175.0)
STRIPS = 290.0  # first supply strip of the processor's backplane, 14 apart
TAB = lay.CARD_Z - 9  # height of the bolts at the backplane
TAB_Y = lay.BACK_Y + 38


def front(k, x):
    y, z = lay.SUPPLY_Y, lay.SUPPLY_Z
    top = z + FACE
    k.bar(x, x + W, y, y + BOX, z, top, "zinc", "y-")
    k.sheet("supply", x, x + W, z, top, y)
    # flange at the rear edge of the box, with a slot for the screw that holds the supply
    for a, b in ((0, W / 2 - 3), (W / 2 + 3, W)):
        k.bar(x + a, x + b, y + BOX - 2, y + BOX, top, top + 16, "zinc", "z-")
    k.tube_at(x + W / 2, y + BOX - 5, top + 9, [(4.5, 0), (5, 3)], "steel", "y", 8)

    def on(px, down, prof, col, n=8):  # turned part on the face, built towards the viewer
        k.tube_at(x + px, y, top - down, [(r, -d) for r, d in reversed(prof)], col, "y", n)

    for i, d in enumerate(lay.LAMPS):
        on(lay.LAMP_X, d, [(4.4, 0), (4.4, 1.6), (3.4, 2)], "blackp")
        on(lay.LAMP_X, d, [(2.6, 1), (2.6, 3), (1.2, 4)], "ledgreen" if i == 0 else "ledoff", 8)
    k.bar(x + 11, x + 23, y - 1.5, y, top - 104.5, top - 92.5, "blackp", "y+")
    on(17, 98.5, [(4.2, 1), (4.2, 5), (3, 6)], "steel")
    # breaker: black well, two white levers joined by a bar, four screws
    k.outline(
        [
            (x + BREAKER - 17 + a, top - 82 + b)
            for a, b in ((5, 0), (29, 0), (34, 5), (34, 14), (29, 19), (5, 19), (0, 14), (0, 5))
        ],
        y - 1.2,
        y - 0.2,
        "blackp",
    )
    for px in (BREAKER - 9.5, BREAKER + 9.5):
        k.bar(x + px - 4, x + px + 4, y - 14, y - 1, top - 78, top - 66, "plasticw", "y+")
        for d in (54, 96):
            on(px, d, [(3.2, 0), (3.2, 1.4), (2, 2.4)], "steel", 8)
    k.bar(x + BREAKER - 15, x + BREAKER + 15, y - 19, y - 12, top - 72, top - 64, "plasticw")
    # carrying handle, one bent rod
    zb = top - 122
    a, b = x + 8, x + W - 8
    k.wire(
        [
            (a, y, zb),
            (a, y - 22, zb),
            (a + 3.5, y - 31.5, zb),
            (a + 13, y - 35, zb),
            (b - 13, y - 35, zb),
            (b - 3.5, y - 31.5, zb),
            (b, y - 22, zb),
            (b, y, zb),
        ],
        3.7,
        "alu",
        8,
    )
    # mains inlet in its diamond flange, approval label, nine-pin battery connector
    px, d = INLET
    k.outline(
        [
            (x + px + u, top - d + v)
            for u, v in ((-31, -4), (-9, -22), (9, -22), (31, -4), (31, 4), (9, 22), (-9, 22), (-31, 4))
        ],
        y - 2,
        y,
        "blackp",
    )
    on(px, d, [(19, 2), (19, 6), (17, 7)], "blackp", 18)
    for u in (-25, 25):
        on(px + u, d, [(3, 2), (3, 3.4), (2, 4)], "steel", 6)
    k.bar(x + 88, x + 110, y - 0.4, y, top - 271, top - 255, "nylon", "y+")
    k.bar(x + 94, x + 104, y - 0.7, y - 0.3, top - 267, top - 259, "blackp", "y+")
    px, d = BATTERY
    k.bar(x + px - 11, x + px + 11, y - 5, y, top - d - 12, top - d + 12, "nylon", "y+")
    k.bar(x + px - 14, x + px + 14, y - 3, y, top - d - 4, top - d + 4, "nylon", "y+")
    for i in range(9):
        k.spot(x + px - 6.6 + 6.6 * (i % 3), y - 5.2, top - d - 6.6 + 6.6 * (i // 3), 2.3)


def rear(k, x):
    """Rear panel as in the print: two bus bars with five studs each, square connector, three small ones, the screws."""
    y = BACK
    k.bar(x + 2, x + 172.7, y - 3, y, H0, H0 + CH, "zinc")
    for a, b in BARS:
        k.bar(x + a, x + b, y, y + 4, H0 + BUS_H[0], H0 + BUS_H[1], "tinned", "y-")
        s = a + 6 if a < 120 else b - 6
        for i in range(5):  # threaded holes along the outer edge
            h = H0 + 115 + 13.7 * i
            k.bar(x + s - 2.2, x + s + 2.2, y + 4, y + 4.3, h - 2.2, h + 2.2, "hole", "y-")
    k.bar(x + 68, x + 93, y, y + 9, H0 + 155, H0 + 189, "nylon", "y-")
    k.bar(x + 71, x + 90, y + 9, y + 9.3, H0 + 158, H0 + 186, "blackp", "y-")
    for a, b, c, d in ((68, 92, 129, 139), (19, 28, 61, 81), (19, 28, 93, 113)):
        k.bar(x + a, x + b, y, y + 8, H0 + c, H0 + d, "nylon", "y-")
    for u, h in ((147, 29), (147, 86), (87, 29), (87, 86), (102, 12), (57, 36), (57, 93), (82, 105),
                 (141, 199), (141, 262), (90, 199), (90, 262), (159, 5), (159, 267), (12, 5), (12, 267)):  # fmt: skip
        k.tube_at(x + u, y, H0 + h, [(3.6, 0), (2.8, 2.4)], "steel", "y", 6)
    k.tube_at(x + 58, y, H0 + 11, [(5, 0), (5, 5), (3, 5), (3, 11)], "brass", "y", 6)


def closed(k, x):
    """A supply that stays in the cabinet."""
    front(k, x)
    k.bar(x + 2, x + W - 2, lay.SUPPLY_Y + BOX, BACK - 3, H0, H0 + CH, "zincdark", "y- y+")
    rear(k, x)


def cover(k, x):
    """Side cover in two halves joined by a strap, with openings beside the plug-in regulators."""
    y0, y1 = lay.SUPPLY_Y + BOX + 3, BACK - 5
    a, b = x + W - 3.2, x + W - 2
    m = (y0 + y1) / 2 - 20
    for ya, yb, za, zb in ((y0, m, 0, CH), (m + 42, y1, 0, CH), (m, m + 42, 0, 42), (m, m + 42, 106, 160), (m, m + 42, 224, CH)):  # fmt: skip
        k.bar(a, b, ya, yb, H0 + za, H0 + zb, "zinc")
    k.bar(b, b + 1, m - 14, m - 2, H0, H0 + CH, "zinc", "x-")
    for yy in (y0 + 6, m - 8, y1 - 6):
        for h in (7, CH - 7):
            k.tube_at(b, yy, H0 + h, [(3.4, 0), (3.4, 1.4), (2, 2)], "steel", "x", 6)


def whole(k, x):
    """The one that comes out: chassis of four bent rods between the panels, mother board at the left, everything standing on it."""
    rng = random.Random(7100)
    y0, y1 = lay.SUPPLY_Y + BOX, BACK - 3
    front(k, x)
    rear(k, x)

    def at(s, down):
        return lay.SUPPLY_Y + s, H0 + CH - down

    def up(s, down, prof, col, n=12):  # turned part that stands on the mother board
        yy, zz = at(s, down)
        k.tube_at(x + 9.6, yy, zz, prof, col, "x", n)

    def block(s0, s1, d0, d1, a, b, col, skip="x-"):
        k.bar(x + a, x + b, lay.SUPPLY_Y + s0, lay.SUPPLY_Y + s1, H0 + CH - d1, H0 + CH - d0, col, skip)

    def lying(s0, s1, down, px, r, col, n=8):  # part along the depth
        k.tube_at(x + px, lay.SUPPLY_Y + s0, H0 + CH - down, [(r * 0.8, 0), (r, 1), (r, s1 - s0 - 1), (r * 0.8, s1 - s0)], col, "y", n)  # fmt: skip

    k.bar(x + 2, x + 3.2, y0 + 3, y1, H0, H0 + CH, "zinc")
    k.bar(x + 8, x + 9.6, y0 + 4, y1 - 2, H0 + 4, H0 + CH - 4, "pcbgreen")
    k.sheet_x("mother", y0 + 4, y1 - 2, H0 + 4, H0 + CH - 4, x + 9.8)
    # middle panel, notched at the upper corner
    k.bar(x + 2, x + W - 24, y0 + 2, y0 + 3.4, H0, H0 + CH, "zinc")
    k.bar(x + W - 24, x + W - 4, y0 + 2, y0 + 3.4, H0, H0 + CH - 46, "zinc")
    k.bar(x + W - 24, x + W - 4, y0 + 2, y0 + 3.4, H0 + CH - 22, H0 + CH, "zinc")
    # frame rods, their ends flattened and bent
    for px, s in ((13, -1), (W - 9, 1)):
        for h in (7, CH - 7):
            j = 9 * (1 if h > 99 else -1)
            k.wire(
                [
                    (x + px, y0 + 4, H0 + h - j),
                    (x + px, y0 + 30, H0 + h - j),
                    (x + px, y0 + 52, H0 + h),
                    (x + px, y1 - 52, H0 + h),
                    (x + px, y1 - 30, H0 + h - j),
                    (x + px, y1, H0 + h - j),
                ],
                3.4,
                "tinned",
                6,
            )
            for yy in (y0 + 4, y1 - 14):
                k.bar(x + px - 6, x + px + 6, yy, yy + 12, H0 + h - j - 5, H0 + h - j + 5, "tinned")
    for s in (231, 239, 247, 297, 306.5):  # guides for the boards, three and two
        for h in (12, CH - 12):
            k.tube_at(x + 14, lay.SUPPLY_Y + s, H0 + h, [(3, 0), (3, W - 24)], "plasticw", "x", 6)

    # raw supply capacitors under one clamp
    for d in (150, 227):
        up(
            131,
            d,
            [(37, 0), (38, 2), (38, 143), (36.5, 146, "capsilver"), (35, 146, "blackp"), (34, 144)],
            "capgrey",
            24,
        )
        for u in (-12, 12):
            k.tube_at(x + 153, *at(131 + u, d), [(4, 0), (4, 4)], "steel", "x", 6)
    block(91, 95, 104, 268, 70, 84, "alu", "")
    for d in (110, 188, 264):
        block(94, 131 if d == 188 else 112, d - 1, d + 1, 70, 84, "alu", "")
    # mains connector, relay, start-up transformer, floating supply's capacitor
    block(82, 108, 14, 44, 122, 158, "nylon", "")
    for i in range(12):
        yy, zz = at(108, 19 + 7 * (i % 4))
        k.pipe([(x + 128 + 11 * (i // 4), yy, zz), (x + 124 + 9 * (i // 4), yy + 16, zz - 12), (x + 70, yy + 34, zz - 40), (x + 26, yy + 38, zz - 62 + 3 * (i % 4))], 1.7, ("cordbrown", "cordblue", "wireblack")[i // 4], 4)  # fmt: skip
    block(100, 126, 72, 98, 9.6, 44, "blackp")
    block(137, 168, 24, 49, 9.6, 40, "transformer")
    up(152.5, 36.5, [(15, 6), (15, 24)], "copper", 14)
    for s, r in ((188, 18), (273, 18)):
        up(s, 37, [(r - 1, 0), (r, 2), (r, 58), (r - 1.5, 60, "capsilver")], "capblue", 18)
    for i in range(4):  # power resistors on end
        block(151 + 9 * i, 158 + 9 * i, 62 + 5 * (i % 2), 102 + 5 * (i % 2), 14, 21, "ceramic", "")
    for s, d in ((213, 32), (246, 40), (260, 64), (284, 64)):
        block(s - 3, s + 3, d, d + 40, 14, 20, "ceramic", "")
    # heat sinks: two walls with cased transistors and rectifiers between them
    for s0, s1, d0, d1, many in ((184, 226, 76, 118, 1), (184, 226, 120, 160, 1), (184, 226, 163, 236, 2), (250, 289, 156, 236, 2)):  # fmt: skip
        block(s0, s0 + 13, d0, d1, 9.6, 62, "sink")
        block(s1 - 13, s1, d0, d1, 9.6, 62, "sink")
        block(s0 + 13, s1 - 13, d0, d1, 9.6, 34, "sink")
        for i in range(many):
            m = d0 + (d1 - d0) * (i + 0.5) / many
            k.tube_at(x + 34, *at((s0 + s1) / 2, m), [(6.6, 0), (6.6, 6), (5.8, 7)], "steel", "x", 10)
            for u in (-14, 14):
                k.tube_at(x + 34, *at((s0 + s1) / 2, m + u), [(2.8, 0), (2.8, 3)], "steel", "x", 6)
    for s in (232, 242):  # sockets of the plug-in regulators
        block(s, s + 7.5, 86, 170, 9.6, 21, "blackp")
        for i in range(12):
            block(s + 2.4, s + 5.1, 89 + 6.7 * i, 92.5 + 6.7 * i, 21, 21.2, "gold")
    up(237, 197, [(9, 0), (9, 14), (8, 15)], "transformer", 12)

    # bias and control board across the chassis, its parts to the rear
    s = 302.0
    yb = lay.SUPPLY_Y + s
    k.bar(x + 11, x + 163, yb, yb + 1.6, H0 + 6, H0 + CH - 6, "pcbgreen", "y+")
    k.sheet("bias", x + 11, x + 163, H0 + 6, H0 + CH - 6, yb - 0.2)
    k.sheet("bias", x + 11, x + 163, H0 + 6, H0 + CH - 6, yb + 1.6, True)
    for i in range(4):
        lying(s + 1.6, s + 46, 20 + 16.5 * i, 142, 7, "capblue", 10)
    for px, d, w, t, dep, col in ((128, 150, 20, 22, 20, "nylon"), (60, 40, 44, 34, 26, "transformer"), (30, 96, 9, 20, 6, "chipb"), (120, 96, 9, 20, 6, "chipb"),
                                  (100, 190, 9, 20, 6, "chipb"), (120, 200, 9, 20, 6, "chipb"), (140, 214, 9, 20, 6, "chipb"), (66, 120, 20, 9, 6, "chipb")):  # fmt: skip
        block(s + 1.6, s + 1.6 + dep, d - t / 2, d + t / 2, px - w / 2, px + w / 2, col, "y-")
    lying(s + 1.6, s + 26, 110, 96, 9, "can", 12)
    for i in range(34):
        px, d = 22 + 11 * (i % 12) + rng.uniform(-1, 1), (134, 176, 232)[i // 12] + rng.uniform(-3, 3)
        block(s + 1.6, s + 4.4, d - 4, d + 4, px - 1.3, px + 1.3, ("resistor", "greencap", "resistor", "jumper")[i % 4], "y-")  # fmt: skip

    # behind it two filter chokes and two more heat sinks on the mother board
    for d in (62, 108):
        block(352, 392, d - 18, d + 18, 9.6, 42, "transformer")
        k.tube_at(x + 12, *at(372, d), [(13, 0), (15, 3), (15, 34), (13, 37)], "copper", "x", 14)
    block(322, 338, 70, 124, 9.6, 40, "sink")

    # on the rear panel: output choke, the two output capacitors on the bus bar block, transformer, diode heat sink
    r = y1

    def panel(h0, h1, a, b, d0, d1, col):  # d: distance from the panel
        k.bar(x + a, x + b, r - d1, r - d0, H0 + h0, H0 + h1, col)

    panel(189, 268, 84, 144, 4, 66, "transformer")
    k.tube_at(x + 114, r - 74, H0 + 228, [(24, 0), (27, 4), (27, 62)], "copper", "y", 18)
    for h in (194, 262):
        panel(h - 5, h + 5, 76, 152, 0, 4, "steel")
        panel(h - 4, h + 4, 144, 147, 4, 72, "alu")
    panel(108, 177, 100, 166, 0, 26, "blackp")
    panel(108, 177, 100, 166, 26, 29, "tinned")
    for h in (119, 166):
        k.tube_at(x + 132, r - 82, H0 + h, [(15, 0), (16.5, 2), (16.5, 50), (15, 53)], "capblue", "y", 18)
    panel(22, 91, 86, 152, 3, 68, "transformer")
    k.tube_at(x + 119, r - 82, H0 + 56, [(24, 0), (28, 4), (28, 74)], "copper", "y", 18)
    for i in range(7):
        panel(4, 104, 40 + 5.6 * i, 42.4 + 5.6 * i, 2, 104, "sink")
    panel(4, 104, 73.6, 78, 2, 106, "sink")
    for h in (28, 58, 84):
        k.tube_at(x + 78, r - 92, H0 + h, [(8, 0), (8, 4), (5, 5), (5, 13)], "brass", "x", 8)
    # thick black leads between them, and the thin harness to the control board
    for a, b, c in (((88, 28), (112, 40), (140, 228)), ((88, 58), (124, 62), (146, 222)), ((88, 84), (130, 80), (132, 119)), ((114, 236), (140, 210), (132, 166))):  # fmt: skip
        k.pipe([(x + p[0], r - q, H0 + p[1]) for p, q in ((a, 92), (b, 102), (c, 92 if c[1] > 200 else 84))], 4.6, "wireblack", 7)  # fmt: skip
    for i, col in enumerate(("orange", "wireblack", "wirered", "cordbrown", "wireblack", "wireblack")):
        k.pipe([(x + 128 + 2 * i, yb + 21, H0 + CH - 146 - 2 * i), (x + 142, yb + 34, H0 + 108 - 2 * i), (x + 128 + 2 * i, r - 96, H0 + 104 - 3 * i), (x + 86, r - 92, H0 + 92 - 12 * i)], 1.5, col, 4)  # fmt: skip


# --- leads ----------------------------------------------------------------------------------------------------------


def lug(k, x, y, z, up):
    """Crimped ring lug flat against a face that looks to the rear, its bolt, and where the wire goes in."""
    s = 1 if up else -1
    a, b = sorted((z - 6 * s, z + 11 * s))
    k.bar(x - 5.4, x + 5.4, y, y + 2, a, b, "tinned")
    k.tube_at(x, y + 2, z, [(4.6, 0), (4.6, 2.4), (3, 2.6), (3, 5)], "steel", "y", 6)
    a, b = sorted((z + 10 * s, z + 25 * s))
    k.tube_at(x, y + 4.4, a, [(5.2, 0), (5.2, b - a)], "tinned", "z", 8)
    return (x, y + 4.4, z + 24 * s)


def run(k, a, b, col, out):
    """Heavy lead from a lug that points up to one that points down."""
    k.pipe(
        [
            a,
            (a[0], a[1] + 4, a[2] + 16),
            (a[0] * 0.75 + b[0] * 0.25, b[1] + 1 + out, a[2] + 44),
            (a[0] * 0.2 + b[0] * 0.8, b[1] + 6 + out, b[2] - 34),
            (b[0], b[1], b[2] - 12),
            b,
        ],
        4.7,
        col,
        6,
        2,
    )


def studs(i):
    """Places of the four lugs on the bus bars of supply i, one pair a bar."""
    return [(lay.SUPPLY_X[i] + px, BACK + 4, H0 + 146) for px in (111, 124, 141, 154)]


def leads(k, i):
    """Supplies of the processor: four leads each to the strips of its backplane."""
    for j, p in enumerate(studs(i)):
        col = "wirered" if j < 2 else "wireblack"
        q = (STRIPS + 14 * (4 * i + j), TAB_Y, TAB)
        run(k, lug(k, *p, True), lug(k, *q, False), col, 5 * (j % 2))


def strips(k):
    """Ends of the backplane's supply strips, bent out over the beam."""
    y = lay.BACK_Y + 19
    for i in range(12):
        x = STRIPS + 14 * i
        k.bar(x - 5.8, x + 5.8, y, TAB_Y, lay.CARD_Z - 16, lay.CARD_Z - 2, "tinned")


PLUGS = (701.0, 801.0)  # J12 and J16 of the memory's backplane


def headers(k):
    for x in PLUGS:
        k.bar(x - 14, x + 14, lay.BACK_Y + 18, lay.BACK_Y + 34, lay.CARD_Z - 14, lay.CARD_Z + 16, "nylon", "y-")


def memory_leads(k):
    """Supply of the memory: a red and a black pair, each into its own plug."""
    y = lay.BACK_Y + 34.5
    for x in PLUGS:
        k.bar(x - 12, x + 12, y, y + 15, lay.CARD_Z - 16, lay.CARD_Z + 14, "nylon")
    for j, p in enumerate(studs(3)):
        q = (PLUGS[j % 2] + (-6 if j < 2 else 6), y + 8, lay.CARD_Z - 15)
        run(k, lug(k, *p, True), q, "wirered" if j < 2 else "wireblack", 5 * (j % 2))
    link(k, 2, 103)


def link(k, i, h):
    """Thin status cable from supply i to the next one, plugs on the small connectors."""
    a, b = (lay.SUPPLY_X[q] + 23.5 for q in (i, i + 1))
    y, z = BACK + 8, H0 + h
    for x in (a, b):
        k.bar(x - 4, x + 4, y, y + 12, z - 9, z + 9, "blackp")
    k.pipe(
        [
            (a, y + 11, z),
            (a + 14, y + 24, z - 8),
            ((a + b) / 2, y + 28, z - 26),
            (b - 14, y + 24, z - 8),
            (b, y + 11, z),
        ],
        3,
        "wireblack",
        6,
        2,
    )


def mains_plug(k, i):
    """Black plug in the round inlet, its cord bent down behind the shelf's front."""
    x, y, z = lay.SUPPLY_X[i] + INLET[0], lay.SUPPLY_Y, lay.SUPPLY_Z + FACE - INLET[1]
    s = -1 if i == 3 else 1
    k.tube_at(x, y - 36, z, [(14, 0), (19, 6), (21, 12), (21, 28.5)], "wireblack", "y", 16)
    k.pipe(
        [
            (x, y - 34, z),
            (x + 10 * s, y - 44, z),
            (x + 34 * s, y - 42, z - 4),
            (x + 46 * s, y - 32, z - 20),
            (x + 48 * s, y - 24, lay.SHELF[1] - 2),
        ],
        5,
        "wireblack",
        7,
    )
