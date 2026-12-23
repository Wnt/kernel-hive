"""Logic gate of the IBM 3278: the bright sheet box on the viewer's right with its cards.

Built upright in a frame of its own (x across, y from the front plate to the rear, z up) and leaned back by `lean`.
"""

import math

import geo
from inside import smooth
from machines import ibm3033_layout as lay
from machines.ibm3033_inside import bolt, kit, skin
from machines.vt100_case import inset, round_off

X0, X1, L, H = lay.GX0, lay.GX1, lay.GL, lay.GH
MID, WIDE = (X0 + X1) / 2, X1 - X0
COIL = (108.0, L + 13.0, 59.0)  # cable coil on the rear plate


def lean(obs):
    for o in obs:
        geo.move(o, (0, *lay.GATE_AT), (-lay.GATE_LEAN, 0, 0))
    return obs


def ring(name, w, h, band, deep, mat, r=13):
    """Pressed frame round an opening: outer wall, rounded back, wall down to the opening. Lies in plan, back at z = 0."""
    prof = [(0, -deep), (0, -2), (1.8, 0), (5, 0.4), (band - 5, -2.4), (band - 1.2, -3.2), (band, -5), (band, -deep), (band - 1.2, -deep),
            (band - 1.2, -5.6), (5, -1.4), (1.2, -3), (1.2, -deep)]  # fmt: skip
    return geo.loft(
        name, [geo.xy(geo.rrect(w - 2 * d, h - 2 * d, max(r - d, 1.5), 4), z) for d, z in prof], mat, closed=True
    )


def gate(m, arts):
    b, out = m["bright"], []
    top = geo.move(ring("gtop", WIDE, L, 15, 13, b), (MID, L / 2, H))
    low = geo.move(ring("gbottom", WIDE, L, 15, 13, b), (0, 0, 0), (180, 0, 0))
    out += [top, geo.move(low, (MID, L / 2, 0))]
    out += [
        geo.box("gpost", (3, 16, H - 22), (X1 - 1.6, y, 11), b, 1, 1) for y in (8.5, L - 8.5)
    ]  # open side to the right
    out += [geo.box("gpost", (3, 14, H - 22), (X0 + 1.6, y, 11), b, 1, 1) for y in (7.5, L - 7.5)]
    out.append(geo.box("midrail", (10, L - 6, 2), (X0 + 10, L / 2, 96), b, 0.6, 1))
    # front plate: pressed panel, outer edge turned forward
    front = geo.prism(
        "gfront", geo.rrect(WIDE + 18, H + 12, [4, 26, 4, 4], 5, MID + 4, H / 2 - 5), "y", -2.4, -0.6, b, 0.6, 1
    )
    dish = geo.loft(
        "gdish",
        [
            geo.xz(geo.rrect(76 - 2 * d, 176 - 2 * d, 14 - d, 4, MID, H / 2), y)
            for d, y in ((0, -2.4), (3, -7), (4, -7.6))
        ],
        b,
    )
    # rear plate reaches down to the hinge and out to the right
    rear = geo.prism(
        "grear", geo.rrect(WIDE + 12, H + 3, [5, 22, 5, 5], 5, MID + 4, H / 2 + 4.5), "y", L + 0.6, L + 2.4, b, 0.6, 1
    )
    geo.cut(rear, [geo.prism("s", geo.rrect(20, 48, 9.9, 6, X1 - 13, H * 0.7), "y", L - 4, L + 9, None)], b)
    edge = round_off(
        [(X0 + 3, 199, 9), (129.6, 199, 13), (129.6, 167, 11), (101, 150, 11), (101, 24, 9), (X0 + 3, 24, 9)], 5
    )
    dent = geo.loft(
        "gdent",
        [geo.xz(inset(edge, d) if d else edge, y) for d, y in ((0, L + 2.4), (2.6, L + 4.6), (3.8, L + 5.0))],
        b,
    )
    out += [front, dish, rear, dent]
    # small ventilated cover on the rear upper corner
    cx, cy, w, d = X0 + 34, L - 27, 60, 56
    cap = geo.box("gvent", (w, d, 14), (cx, cy, H - 8), b, 2, 2)
    geo.cut(cap, [geo.box("s", (w - 3, d + 6, 12.4), (cx, cy, H - 8.4), None, 0)], b)
    for q in range(5):
        geo.cut(
            cap,
            [geo.box("s", (7.2, 7.4, 9), (cx - 20 + q * 9.4, cy - 18 + j * 9.4, H + 2), None, 0) for j in range(4)],
            b,
        )
    out.append(cap)
    skin(m, out, "bright", 150)
    k = kit(arts)
    for i in range(10):  # sprung guide fingers of the eight places
        y = lay.FIRST + i * lay.COLUMN
        if y > L - 9:
            break
        for x, s in ((X1 - 15, -1), (X0 + 15, 1)):
            for z in (H - 6, 8.5):
                k.at(x + s * 6, y, z).box(14, 6.4, 1.2, "zincflat", floor=True)
                k.box(1.2, 6.4, 6, "zincflat", x=s * 7, z=-5 if z > 90 else 0, floor=True)
        k.at(X0 + 20, y, 94).box(9, 6.4, 1.2, "zincflat", floor=True)
        k.at(X0 + 24, y, 89).box(1.2, 6.4, 6, "zincflat", floor=True)
    # board on the inner side: stiffeners over the pins, plugs, screws
    k.at(X0 - 4, 123, H / 2).box(4, 122, 212, "chip", z=-106, floor=True)
    x = X0 - 6.1
    k.at().quad([(x, 184, H / 2 - 106), (x, 62, H / 2 - 106), (x, 62, H / 2 + 106), (x, 184, H / 2 + 106)], "segments")
    for y, z, h in (
        (104, 92, 40),
        (138, 96, 36),
        (112, 158, 36),
        (134, 172, 26),
        (156, 150, 40),
    ):  # white and black cable plugs
        col = "white" if y in (104, 138) else "black"
        k.at(X0 - 11, y, z).box(10, 9, h, col, z=-h / 2, taper=0.3, floor=True)
        for i in range(int(h / 5)):
            k.box(0.2, 4.4, 2.6, "slot", x=-5.05, z=-h / 2 + 3 + i * 5, floor=True)
    for y, z in ((6, 6), (184, 6), (6, 222), (184, 222)):
        k.at(X0 - 1.5, y, z, 0, -90)
        bolt(k, 3.0)
    gate_wires(k)
    for x, z in ((142, 222), (X0 + 6, 214)):
        k.at(x, L + 2.4, z, 0, 0, -90).tube([(4.6, 0), (4.6, 2.4), (3.8, 3.2)], "brass", "z", 16)
    for z in (H - 34, 34):  # ears on the hinge rod
        k.at(X1 + 4, L + 9, z).tube([(9.5, 0), (9.5, 1.6)], "tin", "z", 18)
        k.box(13, 13, 1.6, "tin", y=-5, floor=True)
    k.at(X1 - 7.5, L - 34, H + 0.1, 90)
    k.label("danger_t", 38, 13)
    k.at(X1 + 0.1, L - 30, H - 8.6, 0, 0, 90)
    ob = k.make("bits_gate", m["bits"])
    return lean([*out, ob])


def gate_wires(k):
    """Leads that stay with the gate: loop over its inner side, black bundle down the rear."""
    k.at()
    for i in range(7):
        y = 150 + i * 4.4
        k.wire(smooth([(X0 - 14, 104 + i * 0.6, 118 - i * 5), (X0 - 24 - i % 3 * 2, 126, 122 - i * 4), (X0 - 20 - i % 2 * 3, 150 + i, 128 - i * 6), (X0 - 12, y, 60), (X0 - 8, 176, 20 - i)], 4),
               1.3, ("wblack", "wblack", "wblack", "wred", "wblack", "wwhite", "wyellow")[i], 5)  # fmt: skip
    for i, c in enumerate(("wblue", "wwhite", "wred", "wbrown")):
        k.wire(
            smooth(
                [
                    (X0 - 15, 156, 160 + i * 3),
                    (X0 - 20, 154 + i * 2, 188),
                    (X0 - 16, 156 + i * 2, 210),
                    (X0 - 19, 168, 196),
                    (X0 - 14, 170, 120 - i * 4),
                ],
                4,
            ),
            1.0,
            c,
            5,
        )
    k.at(X0 - 21, 150, 122).tube([(9, -1), (9, 1)], "nylon", "z", 10)
    k.at()
    # rear: slack of the cable harness tied into a coil, five earth leads up to one screw, a bright loop over them
    for i in range(7):
        rx, rz = 33 + (i % 3) * 2.7, 47 + (i % 3) * 2.7
        pts = [
            (
                COIL[0] + rx * math.cos(q * math.pi / 12),
                COIL[1] - 5 + (i // 3) * 5 + 1.2 * math.sin(q * 0.8 + i),
                COIL[2] + rz * math.sin(q * math.pi / 12),
            )
            for q in range(25)
        ]
        k.wire(pts, 2.0, "wblack", 5)
    for q in (40, 150, 265):
        a = math.radians(q)
        k.at(COIL[0] + 36 * math.cos(a), COIL[1], COIL[2] + 50 * math.sin(a), 0, -q).tube(
            [(6.4, -1.2), (6.4, 1.2)], "nylon", "z", 10
        )
    k.at()
    for i in range(5):
        k.wire(smooth([(X0 - 8 - i * 2.4, L - 8, 40), (X0 - 13 - i * 1.6, L + 4, 78), (X0 - 13 - i, L + 8 + i, 118), (X0 - 6 + i, L + 10 + i * 0.8, 152), (X0 + 10, L + 11 + i * 0.8, 176 + i * 2), (X0 + 23, L + 11, 178 + i * 2), (84 + i, L + 6, 160)], 4),
               1.7, "wblack", 5)  # fmt: skip
    k.at(86, L + 2.4, 157, 0, 0, -90).tube([(5.4, 0), (5.4, 1), (3.6, 1.2), (3.6, 3.6)], "brass", "z", 12)
    k.at()
    for i, c in enumerate(("worange", "wwhite", "wred", "worange", "wyellow")):
        k.wire(
            smooth(
                [
                    (112, L + 13, 92 + i * 1.6),
                    (98, L + 14, 116 + i * 1.8),
                    (80, L + 14, 122 + i * 1.8),
                    (68, L + 14, 100 + i),
                    (56, L + 12, 74 + i),
                    (X0 - 10, L + 4, 62 - i * 2),
                    (X0 - 10, L - 16, 60 - i * 2),
                ],
                4,
            ),
            0.95,
            c,
            5,
        )
    for i in range(12):  # end of the yellow flat cable, fanned out into its plug
        k.wire(
            smooth(
                [
                    (X0 - 3, L + 2, 34 + i * 2.4),
                    (X0 - 14, L - 8, 38 + i * 2.6),
                    (X0 - 22, 156, 56 + i * 3.4),
                    (X0 - 15.5, 139, 80 + i * 2.8),
                ],
                4,
            ),
            0.7,
            "flat",
            4,
        )


def card(k, y, mark):
    """One logic card across the gate, its parts under a punched black cover, connectors and levers at the right."""
    x0, x1 = X0 + 5, X1 - 6
    k.at((x0 + x1) / 2, y, H / 2).box(x1 - x0, 1.6, 202.4, "chip", z=-101.2, floor=True)
    k.box(x1 - x0 - 6, 8, 200, "chip", z=-100, y=-4.8, x=-2, taper=0.4, floor=True)
    f = -9.0
    a, b = -(x1 - x0) / 2 + 2, (x1 - x0) / 2 - 6
    k.quad([(a, f, -98), (b, f, -98), (b, f, 98), (a, f, 98)], "cardface")
    for q in range(4):  # top connectors, one for each row
        z = -76.5 + q * 51
        k.at(x1 + 2, y - 4, H / 2 + z).box(9, 9, 46, "black", z=-23, taper=0.3, floor=True)
        k.quad([(4.62, -4, -22.5), (4.62, 4, -22.5), (4.62, 4, 22.5), (4.62, -4, 22.5)], "edge24")
    for s in (-1, 1):  # extractor levers
        k.at(x1 + 7, y - 3, H / 2 + s * 109).box(14, 9, 15, "black", z=-7.5, taper=0.8, floor=True)
        k.box(12, 13, 5, "black", x=1, z=-s * 9 - 2.5, floor=True)
        if s > 0:
            k.at(x1 + 14.1, y - 3, H / 2 + 109.6)
            k.quad([(0, -3.6, -4.4), (0, 3.6, -4.4), (0, 3.6, 4.4), (0, -3.6, 4.4)], "ext_" + mark)


def cards(m, arts):
    """[objects of card F, of card G, of the third card with the analog heat sink]."""
    out = []
    for y, c in zip(lay.CARDS, "FGD", strict=True):
        k = kit(arts)
        card(k, y, c)
        obs = [k.make("bits_card" + c.lower(), m["bits"])]
        if c == "D":
            obs += analog(m, arts, y)
        out.append(lean(obs))
    return out


def analog(m, arts, y):
    """Aluminium heat sink of the analog card: a flat box that faces the open side."""
    w, d, h = 54, 40, 186
    cx, cy = X1 - 52, y + 6 + d / 2
    sink = geo.box("sink", (w, d, h), (cx, cy, 22), m["raw"], 1.2, 2)
    k = kit(arts)
    x = cx + w / 2 + 0.1
    for dy, z, r in (
        (-9, 178, 2.4),
        (6, 190, 1.6),
        (-3, 162, 3.0),
        (6, 162, 3.0),
        (-3, 146, 1.6),
        (4, 118, 1.6),
        (-8, 118, 1.6),
        (7, 78, 2.0),
        (-7, 74, 2.0),
        (6, 48, 1.8),
        (-8, 40, 1.8),
    ):
        k.at(x, cy + dy, z, 0, 90).tube([(r, -0.02), (r, 0.04)], "slot", "z", 10)
    k.at(x + 0.1, cy + 9, 58)
    k.quad([(0, -6, 16), (0, -6, -16), (0, 6, -16), (0, 6, 16)], "mfg_gate")
    k.at(cx + 8, cy - d / 2 - 2, 70).box(12, 4, 14, "blue", floor=True)
    k.at()
    for z in (118, 92):
        k.wire(
            smooth([(x, cy - 12, z), (x + 6, cy - 6, z + 3), (x + 4, cy + 1, z - 5), (x, cy + 4, z - 12)], 4),
            0.8,
            "wblack",
            5,
        )
    k.at(cx, y + 5, 60).box(60, 10, 120, "chip", floor=True)
    return [sink, k.make("bits_analog", m["bits"])]


def top_connector(m, arts):
    """Yellow connector that joins cards F and G over row 3."""
    k = kit(arts)
    y = (lay.CARDS[0] + lay.CARDS[1]) / 2 - 4
    x, z = X1 + 0.8, H / 2 + 6
    k.at(x + 6, y, z).box(11, 30, 48, "topconn", z=-24, taper=0.6, floor=True)
    k.box(6, 9, 40, "topconn", x=7, z=-20, taper=0.6, floor=True)
    for s in (-1, 1):
        for i in range(12):
            k.box(0.3, 2.0, 1.8, "brown", x=5.0, y=s * 9.6, z=-20.5 + i * 3.4, floor=True)
        k.box(5, 7, 12, "topconn", x=2, y=s * 18, z=2 * s - 6, taper=0.4, floor=True)
        k.box(8, 3, 16, "topconn", x=4, y=s * 21.5, z=2 * s - 8, taper=0.4, floor=True)
    k.quad([(10.1, -3.2, -13), (10.1, 3.2, -13), (10.1, 3.2, 13), (10.1, -3.2, 13)], "f3g3")
    return lean([k.make("bits_topconnector", m["bits"])])
