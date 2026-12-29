"""System board of the Sun Ultra 40 on the same steel tray and latch as the Ultra 45's, and what comes off it: two Opterons, their
tower coolers, memory, battery. Heights of parts are estimates, as the only square photo shows them from straight above.
Sources: ultra40.sources.md, "Inside".
"""

import math

import geo

from machines import ultra40_layout as lay
from machines import ultra45_board as sister
from machines.gateway_boards import sheet

BANKS = ((4, 5, 6, 7),)  # the photo shows modules beside processor 0 only
latch = sister.latch
# height on the rear plate, wide, deep, high, colour
PORTS = (
    *((z, 12.6, 14.2, 26.5, "steel") for z in (388.9, 373.2, 357.6)),
    (342.3, 13.2, 17.2, 26.5, "steel"),
    (326.3, 13.2, 17.2, 26.5, "steel"),
    (299.0, 31.0, 17.0, 17.0, "steel"),
    *((z, 12.4, 14.4, 18.0, "steel") for z in (267.9, 248.9, 229.9)),
)


def onboard(arts):
    return sister.Kit(arts, (lay.AT, lay.AXES))


def mm(px):
    return px / lay.K


def sinks(k):
    for x, y, w, t, cols, rows, col, h, clip in lay.SINKS:
        a, b = mm(w), mm(t)
        k.at(*lay.at(x, y, h), 0)
        k.box(a * 0.86, b * 0.86, 2.4, "chip", z=0.2)
        k.box(a, b, 2.6, col, z=2.6, floor=True)
        px, py = a / cols, b / rows
        for i in range(cols):
            for j in range(rows):
                k.box(px * 0.66, py * 0.46, h - 5.2, col, (i - (cols - 1) / 2) * px, (j - (rows - 1) / 2) * py, 5.2)
        p = [
            lay.at(*q) for q in clip
        ]  # wire clip: down in a channel between the pins, hooked to the board at both ends
        k.at().wire([(*p[0], 0.4), (*p[0], 4.0), (*p[1], 6.4), (*p[2], 6.4), (*p[3], 4.0), (*p[3], 0.4)], 0.8, "pin", 5)


def slots(k):
    for x0, x1, y, kind in lay.SLOTS:
        a0, h = lay.at(x0, y)
        a1, _ = lay.at(x1, y)
        ln = a1 - a0
        k.at((a0 + a1) / 2, h, 0)
        if kind == "pci":
            k.box(ln, 8.8, 14.0, "ivory", z=0.1, top="s:pci")
        elif kind == "black":
            k.box(ln, 7.4, 11.2, "slotblack", z=0.1, top="s:x4")
        else:
            k.box(ln, 7.6, 11.2, "ivory", z=0.1, top="s:pcie" if kind == "long" else "s:x8")
        if kind == "long":  # latch for the card's hook, a white lever bent to the front
            k.box(14.0, 2.0, 5.0, "white", ln / 2 + 7.0, 2.0, 5.6, floor=True)
            k.box(14.0, 2.0, 5.0, "white", ln / 2 + 7.0, -2.0, 5.6, floor=True)
            pts = [(12, -2.0, 8.0), (16, -2.6, 8.4), (19, -6, 8.4), (22, -9.6, 8.4)]
            k.wire([(ln / 2 + u, v, z) for u, v, z in pts], 1.3, "white", 6)


def sockets(k):
    slots(k)
    sister.dimm_slots(k, lay)
    for i in range(2):  # Socket 940 in its brown frame, bushes for the cooler's screws
        a, h = cpu_mid(i)
        k.at(a, h, 0).box(56, 60, 3.0, "beige", z=0.2)
        k.label("socket", 50, 50, z=3.24)
        k.wire([(29.6, -26, 1.6), (29.6, 26, 1.6), (29.6, 28, 4.0)], 0.9, "pin", 6)
        for x, y in lay.FOOT_SCREWS[i]:
            k.at(*lay.at(x, y), 0).tube([(3.0, 0.1), (3.0, 5.6), (1.6, 5.6), (1.5, 3.0, "ink")], "tin", "z", 12)
        x, y = lay.FAN_HEAD[i]
        k.at(*lay.at(x, y), 0).box(10.6, 4.4, 2.6, "ivory", z=0.1)
        for j in range(4):
            k.box(0.64, 0.64, 6.0, "gilt", (j - 1.5) * 2.54, 0, 2.6)


def edge(k):
    body = sister.edge_body(k, lay, "tin")
    a = lay.W
    # FP1 stands upright: a black frame with two rows of pins
    y0, y1 = lay.EDGE["fp1"]
    x, h = lay.at(1599, (y0 + y1) / 2)
    ln = mm(y1 - y0)
    k.at(x, h, 0).box(8.8, ln, 1.6, "ink", z=0.1)
    for s in (-1, 1):
        k.box(1.0, ln, 9.0, "ink", s * 3.9, 0, 0.1)
        k.box(8.8, 1.0, 9.0, "ink", 0, s * (ln / 2 - 0.5), 0.1)
        for j in range(15):
            k.box(0.64, 0.64, 7.0, "gilt", s * 1.27, (j - 7) * 2.54, 1.6)
    body("gfx2", 8, 9.6, "white", "p6w", 0, 4.2)
    body("fan", 9, 10.6, "ink", "p6", 0, 4.2)
    body("p2", 6, 11.6, "white", "p9", 0, 4.2)
    body("p1", 6, 11.6, "white", "p12", 0, 4.2)
    body("gfx1", 7, 9.6, "white", "p6w", 0, 4.2)
    body("dvd", 8.6, 9.6, "ink", "j11", 0, 2.6)
    body("fp2", 9, 9.6, "ink", "j3", 0, 5.2)
    body("aux", 9, 9.6, "ink", "p6", 0, 2.6)
    for x, y, p, q in lay.PLUGS:
        k.at(*lay.at(x, y), 0).box(mm(p), mm(q), 7.0, "white", z=0.2)
        k.box(mm(p) - 2.4, mm(q) - 2.6, 0.05, "ink", z=7.2)
    x0, x1, y = lay.SATA
    k.at(*lay.at((x0 + x1) / 2, y), 0).box(mm(x1 - x0), 8.6, 8.6, "ink", z=0.2)
    k.box(mm(x1 - x0) - 4, 1.8, 0.06, "steeld", z=8.8)
    assert a == sister.lay.W  # the shared tray and plugs count on it


def odds(k):
    a, b = lay.at(*lay.BIGFET)
    k.at(a + 0.8, b, 0).box(9.0, 10.4, 4.4, "chip", z=0.15, taper=0.2)
    k.at(a - 5.4, b, 0).box(2.8, 10.8, 1.3, "tin", z=0.1)
    for i in (-1, 0, 1):
        k.at(a + 7.4, b + i * 2.6, 0).box(4.6, 1.2, 0.8, "tin", z=0.05)
    for x, y in lay.BUTTONS:
        k.at(*lay.at(x, y), 0).box(6.2, 6.2, 3.4, "cap", z=0.1)
        for p in (-1, 1):
            for q in (-1, 1):
                k.box(1.8, 1.0, 0.6, "tin", p * 4.0, q * 2.3, 0.05)
        k.tube([(1.8, 3.5), (1.8, 4.6), (1.6, 4.8), (0.1, 4.8)], "ink", "z", 12)


def board(m, arts):
    k = onboard(arts)
    sheet(k, "board", [(0, 0), (lay.W, 0), (lay.W, lay.H), (0, lay.H)], (0, 0, lay.W, lay.H))
    sister.discretes(k, lay)
    odds(k)
    sinks(k)
    sockets(k)
    edge(k)
    sister.ports(k, PORTS)
    sister.holder(k, lay)
    for p in lay.SCREWS:  # stand-offs under the board
        k.at(*lay.at(*p), -4.0).tube([(3.2, 0), (3.2, 2.4)], "tin", "z", 8)
        k.at(*lay.at(*p), -6.6).tube([(2.6, 0), (3.6, 0.7), (3.6, 1.4)], "tin", "z", 10)
    a, h = sister.lay.at(612, 166)
    k.at(a - 1, h + 1, -3.8).label("latchtext", 19, 27)
    return [k.make("bits_board", m["inside"]), *sister.tray(m, arts)]


# --- what comes off ------------------------------------------------------------------------------------


def cpu_mid(i):
    x0, x1, y0, y1 = lay.FEET[i]
    a, h = lay.at((x0 + x1) / 2, (y0 + y1) / 2)
    return a, h


def processor(m, arts, i):
    """Opteron of the 200 series: 40 mm ceramic carrier under a metal lid, 940 pins below."""
    k = onboard(arts)
    a, h = cpu_mid(i)
    k.at(a, h, 3.4).box(40, 40, 2.2, "pcbg", taper=0.2)
    k.box(37, 37, 2.4, "steel", z=2.2, taper=0.6, top="ihs")
    n = k._add([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)])
    u0, v0, u1, v1 = k.rects["lands"][0]
    k.poly([n + 3, n + 2, n + 1, n], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    return [k.make("bits_cpu", m["inside"])]


def cooler(m, arts, i):
    """Tower cooler: six heat pipes rise from a copper foot through two stacks of fins, a fan between the stacks blows to the rear."""
    k, top = onboard(arts), lay.TALL
    x0, x1, y0, y1 = lay.CAPS[i]
    a0, h1 = lay.at(x0, y0, top)
    a1, h0 = lay.at(x1, y1, top)
    p0, q1 = lay.at(lay.FEET[i][0], lay.FEET[i][2], 9)
    p1, q0 = lay.at(lay.FEET[i][1], lay.FEET[i][3], 9)
    am, hm, wide = (a0 + a1) / 2, (h0 + h1) / 2, h1 - h0
    k.at((p0 + p1) / 2, (q0 + q1) / 2, 8.4).box(p1 - p0, q1 - q0, 2.4, "steel", floor=True)
    for x, y in lay.FOOT_SCREWS[i]:
        k.at(*lay.at(x, y, 9), 10.8).tube(
            [(3.4, 0), (3.4, 1.0), (2.4, 2.0), (1.4, 2.1), (1.3, 1.4, "ink")], "tin", "z", 12
        )
    k.at(am, hm, 10.8).box(a1 - a0 - 4, wide - 12, 5.0, "copper")
    for x, y in lay.PIPES[i]:
        k.at(*lay.at(x, y, top), 0).tube(
            [(3.1, 15), (3.1, top + 0.2), (2.6, top + 1.4), (1.0, top + 1.8)], "copper", "z", 14
        )
    deep, n = 25.0, 21
    for s in (-1, 1):
        c = am + s * ((a1 - a0) / 2 - 1.0 - deep / 2)
        for j in range(n):
            k.at(c, hm, 18.4 + 3.45 * j).box(deep, wide - 3, 0.5, "tin", floor=True)
        for t in (-1, 1):  # folded edges join the fins at the sides
            k.at(c, hm + t * (wide / 2 - 1.4), 16.8).box(deep * 0.5, 0.4, 72.6, "steel", floor=True)
    # cap with cut corners, folded down a little on both sides
    c = 2.4
    w, t = (a1 - a0) / 2, wide / 2
    out = [(-w + 1.6, -t), (w - 9, -t), (w - 8, -t + c), (w, -t + c), (w, t - c), (w - 8, t - c), (w - 9, t), (-w + 1.6, t), (-w + 1.6, t - 4), (-w, t - 4), (-w, -t + 4), (-w + 1.6, -t + 4)]  # fmt: skip
    k.at(am, hm, 0)
    rows = [k._add([(x, y, z) for x, y in out]) for z in (top - 0.9, top)]
    u0, v0, u1, v1 = k.rects["cap"][0]
    m1 = len(out)
    k.poly(
        [rows[1] + q for q in range(m1)],
        [(u0 + (u1 - u0) * (x + w) / (2 * w), v0 + (v1 - v0) * (y + t) / (2 * t)) for x, y in out],
    )
    k.poly([rows[0] + q for q in range(m1)][::-1], "plate")
    for q in range(m1):
        r = (q + 1) % m1
        k.poly([rows[0] + q, rows[0] + r, rows[1] + r, rows[1] + q], "plate")
    for x, y in lay.CAP_SCREWS[i]:
        k.at(*lay.at(x, y, top), top).tube([(2.7, 0), (2.6, 0.8), (1.6, 1.5), (0.9, 1.5), (0.8, 0.7)], "ink", "z", 12)
    metal = k.make("bits_cooler", m["inmetal"])
    k = onboard(arts)
    gap = (a1 - a0) - 2 * deep - 3.4
    k.at(am - gap / 2, hm, 53, 0, 90).fan(62, gap, 28.6, 13.0, 7, 1)
    wires(k, i, am, hm, wide)
    return [metal, k.make("bits_coolerfan", m["inside"])]


def wires(k, i, am, hm, wide):
    """Twisted lead of the fan, in the course of the photo, to its four-pin header."""
    if i:
        way = [(1040, 496, 62), (930, 500, 56), (860, 526, 44), (800, 556, 24), (752, 572, 14), (736, 577, 11)]
    else:
        way = [(1040, 838, 86), (930, 836, 70), (866, 776, 48), (800, 786, 30), (762, 850, 16), (738, 940, 9), (728, 1005, 8), (748, 1062, 10), (776, 1104, 12)]  # fmt: skip
    first = (am, hm + (wide / 2 - 5), 74)
    twisted(k, [first] + [(*lay.at(*q), q[2]) for q in way], ("wyellow", "blue", "ink"))
    x, y = lay.FAN_HEAD[i]
    k.at(*lay.at(x, y), 3.0).box(10.2, 4.2, 6.6, "ink", floor=True)


def twisted(k, pts, cols, r=0.62, turn=11.0):
    """Wires wound round one another along a path."""
    from machines.ibm5160_boards import smooth

    path = smooth([geo.Vector(p) for p in pts], 8)
    run, way = 0.0, []
    for j, p in enumerate(path):
        d = (path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)]).normalized()
        run += (p - path[j - 1]).length if j else 0.0
        u = d.cross(geo.Vector((0.1, 0.2, 1))).normalized()
        way.append((p, u, d.cross(u), run))
    k.at()
    for n, col in enumerate(cols):
        ph = math.tau * n / len(cols)
        k.wire(
            [
                p + (u * math.cos(ph + s / turn * math.tau) + v * math.sin(ph + s / turn * math.tau)) * r * 1.2
                for p, u, v, s in way
            ],
            r,
            col,
            4,
        )


def memory(m, arts, slots):
    return sister.memory(m, arts, slots, lay)


def battery(m, arts):
    return sister.battery(m, arts, lay)
