"""Leads inside the Kaypro II, each whole from plug to plug, and what they end in: neck board, yoke, controls of the rear panel.

Routes and colours: ebay-2026-12-22/kaypro-ii/267699528229/05 to /08. A lead belongs to the part that keeps it when the machine
is taken apart; the few that join two parts for good are loose cables of the kit (`cables`). Case frame, see kaypro_case.py.
ESTIMATE: what the photographs hide: depth of the neck, inner side of the inlet, the exact way of a wire inside a bundle."""

import math

import bits
import openable as op

from machines import kaypro_case as kc
from machines import kaypro_layout as lay
from machines import kaypro_rear as kr

TX, TZ = kc.TUBE
FAN_TAB = (30.0, -62.0, 101.0)  # x from the middle of the fan, y and z of the tabs its leads plug onto
F = kr.FACE - kc.T  # inner face of the rear panel
Z = lay.TOP


def smooth(pts, n=4):
    """Catmull-Rom curve through the points."""
    p = [bits.Vector(q) for q in pts]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, p[-2]]


def lead(k, pts, r, col, n=4, seg=2):
    k.at()
    k.wire(smooth(pts, seg), r, col, n)


def tie(k, p, w=5.0, d=5.0, h=2.4, **turn):
    """Nylon cable tie round a bundle that runs along its own z."""
    k.at(*p, **turn).box(w, d, h, "nylon", z=-h / 2, floor=True)
    k.at(*p, **turn).box(3.0, 2.6, 3.4, "nylon", x=w / 2 + 0.8, z=-1.7, floor=True)


def ring(k, c, r, dia, col, n=24, side=5):
    """Closed loop of wire round the axis of the tube."""
    pts = [
        (c[0] + r * math.cos(2 * math.pi * i / n), c[1], c[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)
    ]
    k.at()
    k.wire(pts, dia / 2, col, side)


def yoke(m, uv, rects):
    """Yoke with bare copper windings, its ring with four clips and wedges, the neck, the braid and the lead to the monitor board."""
    k = bits.Kit(uv, rects)
    y = kc.PANEL

    def at(dx=0.0, d=0.0, dz=0.0, **kw):
        return k.at(TX + dx, y + d, TZ + dz, **kw)

    at(d=122).tube([(30, 0), (33, 3), (31, 8), (27, 16), (24, 24), (23, 30)], "winding", "y", 24)
    for r, d, w in ((35.0, 125.0, 3.4), (37.0, 128.2, 3.4), (37.4, 131.4, 3.2), (26.4, 150.0, 3.0), (25.0, 153.0, 3.0)):
        ring(k, (TX, y + d, TZ), r, w, "copper", 20, 4)
    for i in range(20):  # strands along the core
        a = 2 * math.pi * (i + 0.5) / 20
        if abs(math.sin(2 * a)) > 0.93:
            continue  # under the clips
        c, s = math.cos(a), math.sin(a)
        at()
        k.wire([(q * c, d, q * s) for q, d in ((36.6, 132), (33.0, 137), (29.4, 143), (26.6, 150))], 1.5, "copper", 4)
    at(d=135.5).tube([(35.0, 0), (39.6, 0.4), (39.6, 4.4), (33.6, 4.8)], "cream", "y", 28)
    for i in range(4):  # clip with its knob, and the dark wedge between ring and cone
        a = 45 + 90 * i
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        at(38.5 * c, 143, 38.5 * s, ry=-a).box(5.0, 17, 8, "cream", z=-4, floor=True)
        at(43.0 * c, 147, 43.0 * s, ry=-a).tube([(2.4, -4), (3.8, -2), (3.8, 3), (2.0, 5)], "cream", "x", 8)
        at(40.5 * c, 126, 40.5 * s, ry=-a, rz=0).box(6.0, 21, 10, "bead", z=-5, taper=0.8, floor=True)
    at(d=156).tube([(22, 0), (26, 1), (26, 6), (18, 7), (18, 10)], "cream", "y", 24)
    at(d=166).tube([(13.6, 0), (13.6, 6)], "steel", "y", 18)
    at(-16, 169, 0).box(9, 5, 4, "steel", floor=True)
    at(d=130).tube([(10.4, 0), (10.4, 71)], "neck", "y", 18)
    k.at()  # braid across the cone and its spring
    k.wire([(TX - 90, y + 50, TZ - 68), (TX - 64, y + 86, TZ - 36), (TX - 40, y + 112, TZ - 14)], 1.0, "pin", 5)
    k.wire([(TX + 40, y + 112, TZ + 14), (TX + 64, y + 86, TZ + 36), (TX + 90, y + 50, TZ + 68)], 1.0, "pin", 5)
    for i, c in enumerate(
        ("wred", "wgreen", "wblue", "wyellow", "belt")
    ):  # yoke lead with its plug near the front edge of the board
        a = i - 2.0
        lead(
            k,
            [
                (TX + 10 + a * 3, y + 153, TZ - 26),
                (TX + 13 + a * 1.8, y + 150, TZ - 40),
                (-87 + a * 1.4, -172, 48),
                (-88 + a * 2.2, -180, 30),
            ],
            0.8,
            c,
        )
    tie(k, (-86.6, -169.5, 53), 8, 4)
    k.at(-88, -180, lay.MONITOR_Z + 5.0).box(13.0, 6.0, 10.0, "white", taper=0.4, floor=True)
    return [k.make("bits_yoke", m["bits"])]


def neck(m, uv, rects):
    """Neck board and anode lead: both come off the tube and stay with the monitor board."""
    k = bits.Kit(uv, rects)
    y, top = kc.PANEL, lay.MONITOR_Z + 1.6

    def at(dx=0.0, d=0.0, dz=0.0, **kw):
        return k.at(TX + dx, y + d, TZ + dz, **kw)

    # brown paper laminate, 4 mm of parts towards the rear
    at(d=202, dz=-6).box(58, 1.6, 52, "phenolic", z=-26, floor=True)
    at(d=203).tube([(12, 0), (12, 5), (9, 6)], "cream", "y", 20)
    at(-16, 206, -20).box(5, 6, 16, "skyblue", taper=0.5, floor=True)
    at(10, 206, -24).box(13, 5, 9, "sheetwhite", taper=0.4, floor=True)
    for i in range(5):
        at(-6 + i * 5, 204.6, 15, ry=90).tube([(1.2, -3.4), (1.2, 3.4)], "resistor", "x", 6)
    for i, c in enumerate(
        ("wbrown", "wyellow", "cream", "wwhite", "wred")
    ):  # over the rear of the flyback to the edge of the board
        a, b = (i % 3 - 1) * 1.7, (i // 3) * 1.7
        lead(k, [(TX - 20 + i * 3, y + 204, 72), (TX - 24 + i * 2.4, y + 209, 65), (-146, -88 + b, 76 + a), (-172, -58 + b, 86 + a),
                 (-191 + a, -48 + b, 74), (-196 + a, -45 + b, 44), (-197 + i * 2.6, -44, top)], 0.8, c)  # fmt: skip
    tie(k, (-146, -87, 76), 6, 6, rx=0, ry=70)
    tie(k, (-195.6, -44.4, 52), 6, 6, 5.0)
    # rubber cup on the left of the cone, and one round black lead in an arc to the stopper of the flyback
    at(-61.2, 101.1, 14, rz=-44).tube([(4.0, -12), (4.4, -8), (8, -4), (12.4, -0.6), (13, 2)], "belt", "x", 24)
    lead(k, [(TX - 68.6, y + 108.5, TZ + 14), (TX - 73, y + 114, TZ + 19), (-182, -176, 130), (-190, -140, 134), (-194.4, -106, 118),
             (-195, -84, 94), (-195, -76, 68)], 2.0, "belt", 10, 5)  # fmt: skip
    return [k.make("bits_neck", m["bits"])]


def switches(m, uv, rects):
    """Bodies of the controls behind the rear panel with their wires: rocker, reset, fuse, brightness control, inlet."""
    k = bits.Kit(uv, rects)
    x, z = kr.SWITCH
    k.at(x, F - 11, z - 10).box(22, 22, 20, "black", floor=True)
    lugs = {}

    def sleeve(p, col="pink"):
        k.at(p[0], p[1] - 2, p[2] - 2).box(5, 5, 4, "pin", floor=True)
        k.at(p[0], p[1] - 10, p[2] - 2.6).box(6.4, 13, 5.2, col, taper=0.6, floor=True)
        return (p[0], p[1] - 16, p[2])

    for i in range(2):
        for j in range(3):
            lugs[i, j] = sleeve((x - 5 + i * 10, F - 22, z - 7 + j * 7))
    # inlet, seen from inside: a black block with three sleeves, the ground wire goes on to the screw of the panel
    ix, iz = kr.MAINS
    k.at(ix, F - 12, iz - 9).box(25, 8, 18, "black", floor=True)
    inlet = [sleeve((ix + a, F - 16, iz + b)) for a, b in ((-7, -2), (7, -2), (0, 5))]
    x, z = kr.FUSE
    k.at(x, 0, z).tube([(4, F - 34), (6.4, F - 32), (6.4, F - 6), (9, F - 5), (9, F)], "black", "y", 14)
    fuse = (x, F - 34, z)

    def wire(a, b, col, r, *mid):
        q, e = (a[0], a[1] - 7, a[2]), (b[0], b[1] - 7, b[2])
        lead(k, [a, q, *mid, e, b], r, col)

    wire(inlet[1], fuse, "belt", 1.3, (142, -52, 36))
    wire(fuse, lugs[1, 0], "belt", 1.3, (182, -54, 62))
    wire(inlet[0], lugs[0, 0], "wwhite", 1.0, (124, -58, 30), (160, -62, 58))
    wire(inlet[2], (204, F - 2, 24), "wgreen", 1.1, (138, -46, 22), (180, -38, 16))
    k.at(204, F, 24, rx=90).screw(4, 0, 2.4)
    # tied bundle under the fan: spare turns of the switch leads and of the two reset leads
    cx, cy, cz = 130.0, -56.0, 99.0
    for i, c in enumerate(("belt", "belt", "wwhite", "wwhite", "wgreen", "wwhite")):
        rx, ry, dz = 22.0 - i % 3 * 2.3, 9.0 - i % 3 * 2.3, (i // 3) * 2.6 + (i % 2) * 0.9
        k.at()
        k.wire(
            [
                (cx + rx * math.cos(t), cy + ry * math.sin(t), cz + dz + 1.2 * math.sin(2 * t))
                for t in (math.pi * j / 9 for j in range(19))
            ],
            1.0,
            c,
            4,
        )
    tie(k, (cx - 12, cy - 6.4, cz + 1.6), 7, 6, 3, ry=90)
    tie(k, (cx + 13, cy - 6.0, cz + 1.6), 7, 6, 3, ry=90)
    wire(lugs[0, 2], (cx + 14, cy - 3, cz + 1), "belt", 1.3, (171, -53, 96))
    wire(lugs[0, 1], (cx + 13, cy - 5, cz - 1), "wwhite", 1.0, (170, -64, 86))
    for s in (-1, 1):  # tabs for the two leads of the fan
        c = (lay.FAN[0] + FAN_TAB[0] + s * 3.4, FAN_TAB[1], FAN_TAB[2])
        k.at(*c).box(4.0, 6.0, 1.0, "pin", floor=True)
        lead(k, [(c[0], c[1] + 3, c[2]), (c[0] - 2, -55, c[2]), (cx + 16, cy + 3 + s, cz + 2)], 0.9, "belt", 4)
    x, z = kr.RESET
    k.at(x + 1.5, F - 9, z - 9).box(10, 18, 18, "black", floor=True)
    for s in (-1, 1):
        k.at(x + 1.5 + s * 2.6, F - 12, z - 13).box(1.0, 3, 4, "pin", floor=True)
        lead(
            k,
            [
                (x + 1.5 + s * 2.6, F - 12, z - 12),
                (x - 1 + s * 2, F - 16, z - 24),
                (x - 7 + s, F - 34, z - 42),
                (160, -46 + s, cz + 5),
                (cx + 16, cy + 2 + s, cz + 4),
            ],
            0.8,
            "wwhite",
        )
    outlet(k)
    # the one diagonal brace the photographed unit still has: left, rear panel to floor, cream
    xs = -kc.W / 2 + 3.6
    a, b, w = (F - 9, 128.0), (-112.0, 3.6), 13.0
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, nz = (b[1] - a[1]) / d * w / 2, -(b[0] - a[0]) / d * w / 2
    pts = [(xs + t, p[0] + s * nx, p[1] + s * nz) for t in (0, 2.6) for p, s in ((a, 1), (a, -1), (b, -1), (b, 1))]
    k.at()
    n = k._add(pts)
    for f4 in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        k.poly([n + i for i in f4], "nylon")
    for p in (a, b):
        k.at(xs + 2.6, p[0], p[1] + (3 if p is b else -3), ry=90).screw(3, 0, 1.6)
    pot(k)
    return [k.make("bits_switches", m["bits"])]


MAINS_OUT = (150.0, -66.0, 66.0)  # tie from which the mains leads go on to the supply


def outlet(k):
    """Three leads from the switch and the ground screw to a tie; from there a loose cable goes on to the supply."""
    x, y, z = MAINS_OUT
    sx, sz = kr.SWITCH
    for i, (p, c) in enumerate(
        (((sx + 5, F - 38, sz + 7), "belt"), ((sx + 5, F - 38, sz), "wwhite"), ((204, F - 2, 25), "wgreen"))
    ):
        mid = (178, -66 + i, 64 + i * 3) if i < 2 else (184, -52, 34)
        lead(k, [p, (p[0], p[1] - 8, p[2]), mid, (x + 10, y + 1, z), (x, y + (i - 1) * 2.4, z)], (1.3, 1.0, 1.1)[i], c)
    tie(k, (x + 1.5, y, z), 5, 9, 3, ry=90)


def pot(k):
    """Brightness control. Three cream leads go up between board and panel to J1; three more go down to the monitor board."""
    x, z = kr.KNOB
    k.at(x, 0, z).tube(
        [(4.4, F - 13.4), (10.6, F - 13), (11.6, F - 12), (11.6, F - 2), (4, F - 1.6), (4, F)], "castdark", "y", 24
    )
    k.at(x, F - 7, z + 12).box(15, 2, 7, "wbrown", floor=True)
    jx, knot = lay.bx(lay.J1[0]), (x + 12.0, -9.0, 136.0)
    k.at(jx, -9.6, Z + 0.8).box(12.0, 6.4, 11.0, "black", taper=0.3, floor=True)
    tx, ty, tz = knot
    for i in range(3):
        a = (i - 1) * 1.7
        lead(
            k,
            [
                (jx + a * 2, -6.8, Z + 8),
                (jx + 3 + a * 2, -5.6, Z + 14),
                (jx + 9 + a, -5.5, Z + 9),
                (jx + 11 + a, -5.5, 165),
                (tx + a, -6.6, 150),
                (tx + a, ty, tz),
            ],
            0.6,
            "wwhite",
            4,
        )
        lead(
            k,
            [
                (tx + a, ty, tz),
                (tx - 2 + a, -13, 128),
                (x + 3 + (i - 1) * 5, -17, 124),
                (x + (i - 1) * 5, F - 8, z + 18),
            ],
            0.7,
            "wwhite",
            4,
        )
        lead(
            k,
            [
                (tx + a, ty, tz),
                (tx + 2 + a, -13, 118),
                (tx + 3 + a, -18, 84),
                (-168 + a, -24, 48),
                (-170 + a * 2, -30, 27),
            ],
            0.7,
            "wwhite",
            4,
        )
    tie(k, knot, 6, 4)
    k.at(-170, -31.0, lay.MONITOR_Z + 3.4).box(12.0, 8.0, 7.0, "black", taper=0.3, floor=True)


# --- supply --------------------------------------------------------------------------


def pin(v):
    """Height of a contact of the supply's output header, `v` in the photograph of the supply."""
    return lay.PSU[3] - v


HEAD = lay.PSU[0] + 207.0  # x of that header
DRIVE_POWER = [(151.0, z + 11.0) for z in (99.75, 13.75)]  # x, z of the four-pin sockets on the backs of drives A and B


def harness(k):
    """Shell on the output header and the leads to both drives; they stay with the supply."""
    k.at(HEAD, -29.0, pin(88)).box(8.0, 8.0, 76.0, "white", taper=0.4, floor=True)
    for n, (x, z) in enumerate(DRIVE_POWER):
        k.at(x, -108.0, z - 5.5).box(21.0, 11.0, 11.0, "white", taper=0.4, floor=True)
        for i, (c, v) in enumerate((("cream", 49), ("belt", 41), ("belt", 33), ("wred", 25))):
            a, q = (i - 1.5) * 4.6, (i - 1.5) * 1.8
            up = (
                [(x + a, -103, z), (x - 4 + a * 0.8, -97, z - 3), (x - 19, -88 + q * 0.6, z - 14 + q)]
                if n == 0
                else [(x + a, -103, z), (x - 3 + a * 0.8, -94, z + 3), (x - 20, -86 + q, z + 30 + q)]
            )
            lead(
                k,
                [
                    *up,
                    (106, -78 + n * 5 + q * 0.7, 84 + q),
                    (HEAD + 9, -56 + n * 4, pin(v) - 6),
                    (HEAD + 1 - n * 2, -33, pin(v) - n * 2),
                ],
                0.8,
                c,
                4,
            )
        tie(k, (x - 19, -87.5, z - 14) if n == 0 else (x - 20, -86, z + 30), 9, 5, 3, ry=50)


def power_plug(m, uv, rects):
    """White plug of J5; its six leads go down past the fan to the supply as a loose cable."""
    k = bits.Kit(uv, rects)
    x, y = lay.bx(lay.J5[0]), lay.by(lay.J5[1])
    k.at(x + 10.0, y, Z + 1.6).box(12.0, 24.0, 12.0, "white", taper=0.6, floor=True)
    for i in range(6):
        k.at(x + 16.4, y + (i - 2.5) * 3.94, Z + 7.6).box(1.4, 3.0, 5.0, "white", z=-2.5, floor=True)
    return [k.make("bits_lead", m["bits"])]


def lamp_plug(m, uv, rects):
    """Black plug of J7."""
    k = bits.Kit(uv, rects)
    k.at(lay.J7X + 4.0, lay.by(lay.J7[1]), Z + 1.0).box(7.6, 11.0, 8.6, "black", taper=0.3, floor=True)
    return [k.make("bits_lamp", m["bits"])]


def lamp_back(m, uv, rects):
    """Holder of the power lamp behind the front panel."""
    k = bits.Kit(uv, rects)
    k.at(36.1, 0, 96.8).tube(
        [(4.6, kc.PANEL + kc.T), (4.6, kc.PANEL + 5), (3.4, kc.PANEL + 5.4), (3.4, kc.PANEL + 12)], "black", "y", 12
    )
    return [k.make("bits_lampback", m["bits"])]


def cables(spot, turn):
    """Loose cables of the kit; `spot` puts a point of the case on the desk, `turn` a direction."""
    red, black, cream, green = "#a8282a", "#1b1b1d", "#d9cfb2", "#247a4a"
    jx, jy = lay.bx(lay.J5[0]) + 17.0, lay.by(lay.J5[1])
    lx, ly = lay.J7X + 7.8, lay.by(lay.J7[1])

    def end(node, p, out, spread):
        return op.end(node, spot(*p), turn(*out), turn(*spread))

    return [
        {"wires": [red, red, black, black, cream, cream], "r": 0.85, "a": end("connector_power", (jx, jy, Z + 7.6), (0.25, -0.6, -0.62), (0, -3.94, 0)),
         "b": end("psu", (HEAD, -33.0, pin(37)), (0.05, -1, 0.1), (0, 0, -7.0))},
        {"wires": [black, cream, green], "r": 1.1, "a": end("base", MAINS_OUT, (-1, -0.1, -0.1), (0, 2.4, 0)), "b": end("psu", (HEAD, -33.0, pin(79.5)), (0.35, -0.94, 0), (0, 0, -7.0))},
        {"wires": [cream] * 3, "r": 0.7, "a": end("connector_lamp", (lx, ly, Z + 6.4), (0.25, -0.45, 0.8), (0, 2.6, 0)), "b": end("panel_front", (36.1, kc.PANEL + 12, 96.8), (0, 1, 0.25), (1.9, 0, 0))},
    ]  # fmt: skip
