"""Printing mechanism of the Commodore 4022: platen, pin wheels, print head on its two rods, belt, ribbon cartridge and frame.

What one sees under the cover is placed after figure 1 of the user's manual. The rest follows the exploded views of the Epson MX-70/80,
whose mechanism it resembles closely (cbm4022.sources.md). Measures: cbm4022_layout.py."""

import math

import bits
import geo
from machines import cbm4022_layout as lay
from machines.cbm4022_case import slab
from machines.mps803_mech import star


def frame(m, arts):
    """Floor plate, side plates, rods, belt, paper pan and the metal guide over the platen: the part that stays when the rest is taken out."""
    k = bits.Kit(arts["flat"])
    a, b = lay.PLATES
    f = lay.FLOOR
    k.at()
    k.box(b - a, 132, 1.4, "metal", x=(a + b) / 2, y=-52, z=f, floor=True)
    k.box(50, 74, 1.4, "metal", x=b + 24, y=-88, z=f, floor=True)
    k.box(b - a, 1.4, 14, "metal", x=(a + b) / 2, y=-118, z=f)
    for x, y, w, d in ((-86, -62, 60, 30), (-8, -62, 60, 30), (64, -62, 50, 30), (-60, -20, 70, 22), (40, -20, 70, 22)):  # openings of the floor
        k.box(w, d, 0.1, "dark", x=x, y=y, z=f + 1.36)
    k.box(150, 34, 1.4, "green", x=20, y=-62, z=f + 5)  # terminal board
    for i in range(28):
        k.at(-40 + 4 * i, -50, f + 6.35).tube([(0.9, 0), (0.6, 0.5)], "solder", "z", 5)
    k.at(74, -72, f + 6.4).box(34, 7, 6, "ivory")
    x, y = lay.TAIL  # tab behind the platen with the socket of the cable to the circuit board
    k.at().box(40, y - 6, 1.4, "metal", x=x, y=(y + 8 + 14) / 2, z=f)
    k.at(x, y, f + 1.4).box(30, 7, 7, "ivory")
    for x in (a, b):  # side plates with their notches
        q = 1.0
        s, t = lay.SHAFT
        pts = [(-112, f), (30, f), (30, 62), (8, 70), (s + 9, t + 6), (s + 5, t + 9), (s - 5, t + 9), (s - 9, t + 4), (s - 14, 60), (-50, 44), (-104, 40), (-112, 34)]
        k.at()
        n0 = k._add([(x - q, y, z) for y, z in pts])
        n1 = k._add([(x + q, y, z) for y, z in pts])
        c = len(pts)
        k.poly([n0 + i for i in reversed(range(c))], "metal")
        k.poly([n1 + i for i in range(c)], "metal")
        for i in range(c):
            j = (i + 1) % c
            k.poly([n0 + i, n0 + j, n1 + j, n1 + i], "metal")
    ps, pt, pr = lay.PLATEN
    # curved pan that leads the paper round the platen, with ribs
    up = lay.arc((ps, pt), pr + 3.4, 8, -150, 12)
    way = [(39.5, lay.DECK - 5.0), (30, lay.DECK - 12), (ps + pr + 6, 62), *up]
    for d, flip in ((0.0, False), (-1.0, True)):
        rows = []
        for i, (y, z) in enumerate(way):
            p, q = way[max(i - 1, 0)], way[min(i + 1, len(way) - 1)]
            n = math.dist(p, q)
            o = ((q[1] - p[1]) / n * -d, (q[0] - p[0]) / n * d)
            rows.append(k._add([(a + 2, y + o[0], z + o[1]), (b - 2, y + o[0], z + o[1])]))
        for p, q in zip(rows, rows[1:], strict=False):
            k.poly([p, p + 1, q + 1, q] if flip else [p, q, q + 1, p + 1], "tray")
    for y, z, r in lay.RODS:
        k.at(0, y, z).tube([(r - 0.4, a - 4), (r, a - 3.6), (r, b + 3.6), (r - 0.4, b + 4)], "steel2", "x", 20)
    # belt round its two wheels
    y, z = lay.BELT
    x0, x1 = -150.0, 104.0
    for s in (-1, 1):
        k.at((x0 + x1) / 2, y + s * 7.6, z).box(x1 - x0, 1.2, 6, "belt", z=-3)
        for i in range(84):
            k.at(x0 + 3 * i + 2, y + s * 6.8, z).box(1.4, 0.6, 5.8, "tooth", z=-2.9)
    for x in (x0, x1):
        k.at(x, y, z).tube([(9.2, -4.4), (9.2, -3.4), (7.4, -3.4), (7.4, 3.4), (9.2, 3.4), (9.2, 4.4), (3, 4.4), (3, 9)], "gear", "z", 22)
    return [k.make("bits_frame", m["print"], 35)]


def platen(m, arts):
    s, t, r = lay.PLATEN
    a, b = lay.PLATES
    k = bits.Kit(arts["flat"])
    k.at(0, s, t).tube([(r - 0.6, a + 9), (r, a + 9.6), (r, b - 9.6), (r - 0.6, b - 9)], "rubber", "x", 44)
    k.tube([(4.0, a - 5), (4.0, b + 12)], "steel2", "x", 14)
    k.at((a + b) / 2, 24, 69, 0, 0, -24).box(b - a - 4, 1.2, 13, "metal")  # bar that guides the paper behind the platen's upper side
    out = [k.make("bits_platen", m["print"], 30)]
    out.append(geo.prism("mech_gear", star(15.4, 1.6, 38, s, t), "x", b + 4, b + 8, m["gear"]))
    return out


def head(m, arts):
    """Print head with its fins on the carriage, and the flat cable to the terminal board."""
    x = lay.HEAD
    k = bits.Kit(arts["flat"])
    (y0, z0, r0), (y1, z1, r1) = lay.RODS
    k.at(x)
    k.box(44, 36, 8, "hood", y=(y0 + y1) / 2, z=z0 - 1.6)
    for y, z, r in lay.RODS:
        k.box(38 if y == y0 else 16, 2 * r + 7, r + 10, "hood", y=y, z=z - 2, taper=0.8)
    k.box(20, 14, 9, "hood", y=lay.BELT[0], z=lay.BELT[1] + 4)
    pt = lay.PLATEN[1]
    # the round magnet case lies on its back, the nose points at the platen
    front = lay.PLATEN[0] - lay.PLATEN[2]
    for i in range(7):
        k.box(34, 27, 1.5, "finned", y=-44, z=33.6 + 3.3 * i, taper=0)
    k.box(29, 23, 20, "hood", y=-44, z=34)
    k.box(24, 11, 15, "finned", y=-29, z=pt - 8, taper=0.6)
    n = [k._add([(sx * w + 0, y, pt + sz * h) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for y, w, h in ((-24, 8, 6.5), (front - 1.8, 2.6, 4.6))]
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n[0] + j, n[0] + i, n[1] + i, n[1] + j], "alu")
    k.poly([n[1] + i for i in reversed(range(4))], "brass")
    k.at(x, -44, 56.5).tube([(11.5, -1.6), (11.5, 0), (10.6, 0.6)], "alu", "z", 28)
    for i in range(8):
        w = math.tau * i / 8
        k.at(x + 7.5 * math.cos(w), -44 + 7.5 * math.sin(w), 57.1, 45 * i).box(3.0, 1.8, 0.7, "brass")
    k.at(x + 21, -52, 38).box(2.4, 20, 5, "gear")  # lever that locks the head
    out = [k.make("bits_head", m["print"], 35)]
    q = bits.Kit(arts["flat"])
    q.at()
    path = [(x + 12, 36, 0), (x + 40, 24, 0), (x + 84, 21.5, 0), (x + 130, 22, 0), (74, 21, 0), (74, 24.4, 0)]
    for lift, flip in ((0.0, False), (0.35, True)):
        rows = [q._add([(px, -70, pz + lift), (px, -78 + 0.0, pz + lift)]) for px, pz, _ in path[:5]]
        for p, s in zip(rows, rows[1:], strict=False):
            q.poly([p, p + 1, s + 1, s] if flip else [p, s, s + 1, p + 1], "flex")
    out.append(q.make("bits_flex", m["print"], 60))
    return out


def ribbon(m, arts):
    """Ribbon cartridge: a black box across the front, whose two arms hold the ribbon before the platen."""
    x0, x1, y0, y1, z0, z1 = lay.CARTRIDGE
    (a0, a1), (b0, b1), yb = lay.ARMS
    c = m["cover"]
    out = [slab("cassette", (x0, x1), (y0, y1), (z0, z1), c, 0.8, 2)]
    for q0, q1 in ((a0, a1), (b0, b1)):
        out.append(geo.prism("cassette", [(q0, y0 + 8), (q1, y0 + 8), (q1, yb), (q0 + 3 if q0 < 0 else q0, yb), (q0, yb - 6)], "z", z0 + 2, z1 - 2, c, 0.8, 1))
    l0, l1, l2, l3 = lay.LABEL
    k = bits.Kit(arts["flat"], arts)
    k.at().label("cart", l1 - l0, l3 - l2, (l0 + l1) / 2, (l2 + l3) / 2, z1 + 0.06)
    k.at((x0 + x1) / 2 - 30, (y0 + y1) / 2, z1).box(110, 24, 0.7, "hood", taper=0.4)
    k.at(x0 + 18, y1 - 14, z1).tube([(6.4, 0), (6.4, 1.2), (5, 1.6), (5, 6), (4.4, 6.6)], "tooth", "z", 18)  # knob that tightens the ribbon
    pt = lay.PLATEN[1]
    front = lay.PLATEN[0] - lay.PLATEN[2] - 1.1
    x = lay.HEAD
    way = [(a1 - 2, yb - 1), (x - 24, front - 4.4), (x - 6, front), (x + 6, front), (x + 24, front - 4.4), (b0 + 2, yb - 1)]
    way = [(a1 - 2, yb - 1), (x - 8, front - 0.4), (x, front), (x + 8, front - 0.4), (b0 + 2, yb - 1)]
    k.at()
    for d, flip in ((0.0, False), (0.12, True)):
        n = [k._add([(px, py + d, pt - 6.4), (px, py + d, pt + 6.4)]) for px, py in way]
        for p, q in zip(n, n[1:], strict=False):
            k.poly([p + 1, q + 1, q, p] if flip else [p, q, q + 1, p + 1], "ribbon")
    out.append(k.make("bits_ribbon", m["print"], 35))
    return out


def works(m, arts):
    """Ribbon drive at the front left, home sensor, and the two motors at the right with their gears."""
    k = bits.Kit(arts["flat"])
    f = lay.FLOOR + 1.4
    k.at(-134, -110, f).tube([(3, 0), (3, 24), (5, 24), (5, 28), (2.4, 28.4), (2.4, 29.4)], "gear", "z", 14)
    for x, y, r in ((-134, -110, 13), (-114, -100, 9), (-140, -92, 8), (-124, -86, 7)):
        k.at(x, y, f + 4).tube([(r, 0), (r, 3.4), (r * 0.45, 3.4), (r * 0.45, 7)], "gear", "z", 26)
    k.at(-98, -106, f).box(22, 12, 13, "hood", taper=0.4)
    k.at(-98, -106, f + 13).box(3, 12, 0.2, "void")
    x, y, z = lay.CR_MOTOR
    k.at(x, y, f).box(46, 46, z - f - 13, "metal")
    k.at(x, y - 23.1, f + 4).box(22, 0.4, z - f - 21, "dark")
    k.at(x, y, z - 13).tube([(21, 0), (21, 1.4), (20.4, 2), (20.4, 11), (21, 11.6), (21, 13), (20.4, 13.6), (20.4, 23), (18.6, 24.6)], "motor", "z", 36)
    k.tube([(6, 24.4), (6, 25.8), (2.2, 25.8), (2.2, 28)], "brass", "z", 14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(x + sx * 19, y + sy * 19, z - 13).screw(2.6, 0, 1.8)
    x, y, z = lay.PF_MOTOR
    k.at(x, y, z).tube([(19, 2), (19.6, 3), (19.6, 12), (20.2, 12.6), (20.2, 14), (19.6, 14.6), (19.6, 24), (18, 25.4)], "motor", "x", 36)
    k.tube([(5, 25.2), (5, 26.4)], "brass", "x", 14)
    out = [k.make("bits_works", m["print"], 35)]
    s, t = lay.SHAFT
    ps, pt, _ = lay.PLATEN
    b = lay.PLATES[1]
    out.append(geo.prism("mech_gear", star(17.0, 1.6, 42, s, t), "x", b + 4.4, b + 8, m["gear"]))
    out.append(geo.prism("mech_gear", star(6.6, 1.2, 16, (s + ps) / 2 + 7, (t + pt) / 2 + 5), "x", b + 4, b + 8, m["gear"]))
    return out


# --- pin wheels --------------------------------------------------------------------------------


def shaft(m, arts):
    s, t = lay.SHAFT
    a, b = lay.PLATES
    q = 3.3
    out = [geo.prism("mech_shaft", [(s + i * q, t + j * q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "x", a - 4, b + 10, m["steel"], 0.4, 1),
           geo.cylinder("knob_shaft", 4.0, b + 10, lay.KNOB[0], "x", m["steel"], (s, t), 16)]  # fmt: skip
    k = bits.Kit(arts["flat"])
    r = lay.WHEEL
    k.at(lay.MID, s, t).tube([(5, -8), (r - 1.2, -8), (r - 0.4, -7.2), (r - 0.4, 7.2), (r - 1.2, 8), (5, 8)], "white", "x", 40)  # paper wheel in the middle
    k.at(0, s + 25, t - 1.4).tube([(2.6, a - 3), (2.6, b + 3)], "steel2", "x", 12)  # rod that holds the pin wheels' frames upright
    out.append(k.make("bits_wheel", m["print"], 30))
    return out


def feeder(m, arts, sx):
    """One pin wheel in its frame, on the shaft, with the white lever that locks it."""
    s, t = lay.SHAFT
    x = lay.MID + sx * lay.PIN
    r = lay.WHEEL
    k = bits.Kit(arts["flat"])
    k.at(x, s, t).tube([(r - 0.8, -7), (r, -6.2), (r, 6.2), (r - 0.8, 7)], "hood", "x", 36)
    for i in range(9):
        k.at(x, s, t, 0, 0, 40 * i + 12)
        k.tube([(1.8, r - 1), (1.8, r + 1.1), (0.9, r + 2.4)], "tooth", "z", 10)
    k.at()
    o = x + sx * 13
    n = 18
    for xa, xb in ((o - 4, o + 4),):  # side frame, outside the paper
        ring = [(s + 17.4 * math.cos(math.tau * i / n), t + 17.4 * math.sin(math.tau * i / n)) for i in range(n)]
        a, b = (k._add([(q, y, z) for y, z in ring]) for q in (xa, xb))
        k.poly([a + i for i in reversed(range(n))], "hood")
        k.poly([b + i for i in range(n)], "hood")
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "hood")
    k.box(8, 26, 9, "hood", x=o, y=s + 16, z=t - 6)
    k.at(o + sx * 0.5, s + 6, t + 12, 0, 0, 30).box(4.6, 7, 7.6, "white", taper=0.6)  # lever
    return [k.make("bits_feeder", m["print"], 30)]


def holder(m, sx):
    """Black flap that holds the edge of the paper on the pins, hinged behind."""
    s, t = lay.SHAFT
    x, r0, r1 = lay.MID + sx * lay.PIN, lay.WHEEL + 0.9, lay.WHEEL + 2.1
    out = []

    def bow(xa, xb, a0, a1, n):
        pts = lay.arc((s, t), r1, a0, a1, n) + lay.arc((s, t), r0, a1, a0, n)
        return geo.prism("holder", pts, "x", *sorted((x + sx * xa, x + sx * xb)), m["knob"])

    out += [bow(-9, -2.6, 172, 66, 14), bow(2.6, 9, 172, 66, 14), bow(-2.7, 2.7, 80, 66, 2), bow(-2.7, 2.7, 172, 162, 2)]
    return out


def pivot():
    """Hinge line of the paper holders (y, z)."""
    return lay.arc(lay.SHAFT, lay.WHEEL + 1.5, 66, 66, 1)[0]
