"""What fills the case of the HP 9000 Model 370 beside its boards: card cage, fan housing with two fans, motherboard, power supply.
Places: hp370_inlayout.py; photos and estimates: hp370.sources.md, "Inside".
"""

import math
import random

import geo
from machines import hp370_inlayout as lay
from machines import hp370_layout as L
from machines.dc5800_units import bx, pic
from machines.hp370_boards import Kit
from machines.hp370_case import bx as solid

REARWARD = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))
X, Y, Z = L.SPU_AT


def chassis(m, arts, own):
    """Floor pan with the wall between cards and supply; the sheet at the other side and the rails belong to the open view only."""
    s = m["steel"]
    out = [*own]
    for q in (1, -1):
        a = q * (L.W / 2 - 3.8)
        out.append(
            solid(
                X + min(a, a - q * 1.0),
                X + max(a, a - q * 1.0),
                Y - 120,
                Y + L.YP - 2,
                Z + 4.8,
                Z + 126,
                s,
                0,
                1,
                "sidewall",
            )
        )
    k = Kit(arts, L.SPU_AT)
    wall = L.px(1268) + 0.8
    for z in lay.SLOT.values():  # card guides, two plastic rails for each board
        for x0, x1 in ((wall, wall + 6.6), (lay.SIDE - 4.0, lay.SIDE)):
            for a, b in ((-3.9, -1.9), (0.3, 2.3)):
                bx(k, x0, x1, -96, 168, z + a, z + b, "ink")
    for x in (-128, -84):  # guides of the supply on the floor
        bx(k, x, x + 5, -60, 40, 4.9, 7.4, "ink")
    bx(k, -118, -104, 150, 162, 4.9, 6.0, "gold")
    return [*out, k.make("bits_chassis", m["inside"])]


def housing(m, arts):
    """Sheet that carries the fans, bent forward along its edges, with the plugs of the fans."""
    s, y = m["zinc"], Y + lay.WALL
    w = L.W / 2 - 5.6
    ob = solid(X - w, X + w, y - 1.0, y, Z + 6, Z + 126, s, 0, 1, "fanwall")
    tools = []
    for x, z, size, _ in (lay.FAN_L, lay.FAN_S):
        r = size / 2 - 3
        for i in range(4):  # the opening is left with a cross of sheet behind the blades
            t = math.pi / 2 * i
            pts = [
                (
                    X + x + math.copysign(3, math.cos(t + 0.78)) + (r - 4) * math.cos(t + q) * 1.0,
                    Z + z + math.copysign(3, math.sin(t + 0.78)) + (r - 4) * math.sin(t + q),
                )
                for q in (math.pi / 2 * j / 8 for j in range(9))
            ]
            c = (X + x + math.copysign(3, math.cos(t + 0.78)), Z + z + math.copysign(3, math.sin(t + 0.78)))
            tools.append(geo.prism("c", [c, *pts], "y", y - 4, y + 4, None))
    tools.append(solid(X - 151, X - 124, y - 4, y + 4, Z + 7, Z + 33))  # way of the switch rod
    geo.cut(ob, tools, s)
    out = [ob]
    for z0, z1 in ((6, 7), (125, 126)):
        out.append(solid(X - w, X + w, y - 16, y - 1, Z + z0, Z + z1, s, 0, 1, "fanlip"))
    k = Kit(arts, L.SPU_AT)
    f = lay.WALL - 1.0
    bx(k, -103, -62, f - 14, f, 9, 19, "ink")  # plugs of the fans
    red, blue = "wred", "wblue"
    k.at().lead(
        [(-64, f - 8, 12), (-40, f - 12, 9), (0, f - 14, 8.6), (20, f - 18, 9), (32, f - 20, 11)], 0.8, blue, 5, 4
    )
    k.at().lead(
        [(-64, f - 10, 14), (-40, f - 14, 10.6), (0, f - 16, 10), (20, f - 20, 10), (32, f - 22, 13)], 0.8, red, 5, 4
    )
    for x, z in ((-52, 110), (-52, 42), (24, 74), (-150, 118)):
        k.at(x, f, z, rx=90).tube([(2.6, 0), (2.4, 1.0), (0.8, 1.1)], "tin", "z", 10)
    return [*out, k.make("bits_housing", m["inside"])]


def lamp(m, arts, own):
    """The lamp behind the front panel on its bracket before the large fan, with its lead and plug."""
    k = Kit(arts, L.SPU_AT)
    f = lay.WALL - 1.0
    bx(k, 6, 16, f - 12, f - 0.1, 99, 110, "ink")
    for i, c in enumerate(("wred", "wblack")):
        d = i * 1.8
        way = [
            (9 + d, f - 11, 100),
            (8 + d, f - 12, 92),
            (10 + d, f - 12, 60),
            (14 + d, f - 16, 26),
            (26, f - 35 - d, 11),
        ]
        k.at().lead([*way, (90, f - 36 - d, 10), (143, f - 36 - d, 10.6), (147, f - 35 - d, 15)], 0.8, c, 5, 4)
    bx(k, 141, 152, f - 40, f - 34.6, 13.4, 14.4, "sheet")
    bx(k, 142, 151, f - 40, f - 34.6, 14.5, 23, "ink")
    return [*own, k.make("bits_lamp", m["inside"])]


def fan(m, arts, which):
    """Axial fan seen from its intake: frame, ring, hub with its label side turned to the rear, blades."""
    x, z, size, deep = which
    big = size > 100
    k = Kit(arts, (X + x, Y + lay.WALL - 1.1 - deep, Z + z), ((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    h, r = size / 2, size / 2 - 2.6
    n = 40
    rim = "fanrim" if big else "fan"
    outer = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        q = min(h / max(abs(c), 1e-6), h / max(abs(s), 1e-6), h * 1.32)
        outer.append((q * c, q * s))
    ring = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for d0, d1 in ((0.0, -4.0), (-deep + 4.0, -deep)):  # two flanges
        a, b, c, d = (
            k.at()._add([(*p, e) for p in loop]) for loop, e in ((outer, d0), (ring, d0), (outer, d1), (ring, d1))
        )
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], rim)
            k.poly([c + j, c + i, d + i, d + j], rim)
            k.poly([c + i, c + j, a + j, a + i], rim)
    a, b = k.at()._add([(*p, 0) for p in ring]), k._add([(*p, -deep) for p in ring])
    c, d = (
        k._add([(p[0] * 1.03, p[1] * 1.03, -4) for p in ring]),
        k._add([(p[0] * 1.03, p[1] * 1.03, 4 - deep) for p in ring]),
    )
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i], rim)
        k.poly([d + i, d + j, c + j, c + i], rim)
    hub = r * (0.5 if big else 0.52)
    k.at().tube([(hub, -deep + 3), (hub, -3.4), (hub - 2, -2.4), (2.0, -2.4, "fanrim"), (1.4, -2.3)], "fanhub", "z", 28)
    blades = 5 if big else 5
    for i in range(blades):
        t = 2 * math.pi * i / blades
        for side in (0, 1):
            pts = []
            for j in range(6):
                q = j / 5
                for rad, lag in ((hub - 0.5, 0.0), (r - 1.6, -0.35)):
                    g = t + lag + q * (0.98 if big else 0.92)
                    pts.append((rad * math.cos(g), rad * math.sin(g), -4.5 - (deep - 9) * q - 0.8 * side))
            e = k._add(pts)
            for j in range(5):
                f = [e + 2 * j, e + 2 * j + 1, e + 2 * j + 3, e + 2 * j + 2]
                k.poly(f if side else f[::-1], "fan")
    for i in range(3):  # struts behind the hub
        t = 2 * math.pi * i / 3 + 0.5
        k.at(0, 0, -deep + 1.4, math.degrees(t)).box(r, 4, 1.4, rim, x=r / 2)
        k.box(r, 4, 0.01, rim, x=r / 2, z=-0.02, floor=True)
    k.at(0, 0, -deep - 0.02).tube([(hub * 0.9, 0), (hub * 0.9, 1.2)], "white2" if not big else "psu", "z", 24)
    for u in (-1, 1):
        for v in (-1, 1):
            k.at(u * (h - 7), v * (h - 7), 0).tube([(2.2, 0), (2.2, 0.06)], "black", "z", 10)
            k.tube([(2.9, 0.02), (2.7, 1.2), (0.9, 1.3)], "tin", "z", 8)
    if big:
        k.at().lead([(-h + 6, -h + 4, -10), (-h - 1, -h + 4, -8), (-h - 6, -h + 6, -8)], 0.8, "wred", 5, 4)
    else:
        k.at().lead([(4, -r + 2, -deep + 5), (8, -h - 2, -deep + 8), (12, -h - 12, -deep + 12)], 0.8, "wred", 5, 4)
        k.at().lead([(2, -r + 2, -deep + 5), (6, -h - 2, -deep + 6), (9, -h - 12, -deep + 10)], 0.8, "wblack", 5, 4)
    return [k.make("bits_fan", m["inside"])]


def mother(m, arts):
    """Motherboard behind the fans: two sockets for each board, holes for the air between them, the upright socket of the supply."""
    at = (X, Y + lay.PCB[1], Z)
    k = Kit(arts, at, REARWARD)
    x0, z0, x1, z1 = -126, 8, 152, 124
    # strips of board between the air holes, all fetching their own part of one picture
    holes = [(-122, -66, z + 11.6, z + 23.4) for z in (15.5, 45.5, 75.5)] + [
        (-57, -32, z + 11.6, z + 23.4) for z in (15.5, 45.5, 75.5)
    ]
    holes += [(64, 138, 38, 112), (124, 150, 12, 32)]
    xs = sorted({x0, x1, *(q for h in holes for q in h[:2])})
    zs = sorted({z0, z1, *(q for h in holes for q in h[2:])})

    def open_(a, b, c, d):
        return any(h[0] <= a and b <= h[1] and h[2] <= c and d <= h[3] for h in holes)

    for i, (a, b) in enumerate(zip(xs, xs[1:], strict=False)):
        for j, (c, d) in enumerate(zip(zs, zs[1:], strict=False)):
            if open_(a, b, c, d):
                continue
            for z, name in ((0.0, "mother"), (-1.6, "mother_b")):
                u0, v0, u1, v1 = k.rects[name][0]
                p, q = (a - x0) / (x1 - x0), (b - x0) / (x1 - x0)
                if z:
                    p, q = 1 - p, 1 - q
                r, s = (c - z0) / (z1 - z0), (d - z0) / (z1 - z0)
                n = k.at()._add([(a, c, z), (b, c, z), (b, d, z), (a, d, z)])
                uv = [(u0 + (u1 - u0) * g, v0 + (v1 - v0) * h) for g, h in ((p, r), (q, r), (q, s), (p, s))]
                k.poly([n, n + 1, n + 2, n + 3] if not z else [n + 3, n + 2, n + 1, n], uv if not z else uv[::-1])
            for (e, f), (g, h), out in (
                ((a, c), (a, d), (i - 1, j)),
                ((b, d), (b, c), (i + 1, j)),
                ((b, c), (a, c), (i, j - 1)),
                ((a, d), (b, d), (i, j + 1)),
            ):
                p, q = out
                if 0 <= p < len(xs) - 1 and 0 <= q < len(zs) - 1 and not open_(xs[p], xs[p + 1], zs[q], zs[q + 1]):
                    continue
                n = k._add([(e, f, -1.6), (g, h, -1.6), (g, h, 0), (e, f, 0)])
                k.poly([n, n + 1, n + 2, n + 3], "edge")
                k.poly([n + 3, n + 2, n + 1, n], "edge")
    for name, z in lay.SLOT.items():
        b = lay.BOARDS[name]
        for q in lay.PLUGS[name]:
            front = q[2] < 400 if b.rows == lay.AFT else q[0] > 1500
            if not front:
                continue
            _, v, _, h = b.field(*q[:4])
            wx = lay.MIDDLE + (v if b.upside and b.rows == lay.FORE else -v)
            face = lay.MATE - lay.PCB[1]
            bx(k, -wx - h / 2 + 1, -wx + h / 2 - 1, z + 3.8 - 4.8, z + 3.8 + 4.8, 0.02, face - 1.2, "amp")
            pic(k, "socket48" if h < 60 else "socket96", (-wx, z + 3.8, face - 1.17), (1, 0, 0), (0, 1, 0), h - 6, 7.4)
    bx(k, 143, 151, 36, 120, 0.02, 9.0, "ink")
    for i in range(20):
        k.at(147, 38 + 4.2 * i, 9.0).box(4.6, 2.2, 0.05, "dimple")
    for x, z in ((-122, 12), (-60, 118), (56, 118), (56, 12), (146, 118)):
        k.at(x, z, 0).tube([(3.0, 0), (2.8, 1.4), (0.9, 1.5)], "tin", "z", 10)
    return [k.make("bits_mother", m["inside"])]


# --- power supply --------------------------------------------------------------------------------------------------------

BASE = -156.0  # its circuit board stands on edge along the side of the case, parts towards the cards


def supply(m, arts, face, key):
    """Schrack's supply 0950-1760: board, two bent heat sinks, cover plate with the label, and the long rod from the LINE key to the
    switch near the rear. Lengths from the photos' proportions."""
    k = Kit(arts, (X + BASE, Y, Z), ((0, 1, 0), (0, 0, 1), (1, 0, 0)))
    y0, y1, z0, z1 = -101.0, 170.0, 11.0, 121.0
    bx(k, y0, y1, z0, z1, -1.6, 0, "psupcb")
    rng = random.Random("psu")
    for _ in range(90):  # solder joints on its back
        k.at(rng.uniform(y0 + 4, y1 - 4), rng.uniform(z0 + 4, z1 - 4), -2.2).box(2.0, 2.0, 0.5, "tin", floor=True)
    # cover plate in two heights, folded down at its edges
    hi, lo = 93.0, 74.0
    for a, b, h, c, d in ((y0 + 10, 72, hi, z0 + 8, z1 - 1), (72, y1, lo, z0 + 12, z1 - 1)):
        bx(k, a, b, c, d, h - 1.0, h, "psusheet")
        bx(k, a, b, d - 1.0, d, h - 8, h - 1, "psusheet")
    bx(k, 71.2, 72, z0 + 12, z1 - 1, lo, hi, "psusheet")
    pic(k, "psulabel", (-32, 68, hi + 0.05), (0, 1, 0), (-1, 0, 0), 86, 47)
    pic(k, "seals", (-76, 66, hi + 0.05), (0, 1, 0), (-1, 0, 0), 72, 24)
    k.at(20, 66, hi + 0.04).box(30, 84, 0.05, "white2")
    pic(k, "psuwarn", (156, 66, lo + 0.05), (0, 1, 0), (-1, 0, 0), 74, 16)
    k.at(-30, 24, hi).tube([(4.0, 0), (4.0, 0.06)], "dimple", "z", 16)
    # ring of clear plastic, screwed down
    r = 11.0
    ring = [(96 + r * math.sin(t), lo + 1.4 + r - r * math.cos(t)) for t in (2 * math.pi * i / 20 for i in range(21))]
    for (a, b), (c, d) in zip(ring, ring[1:], strict=False):
        n = k.at()._add([(a, 58, b), (c, 58, d), (c, 72, d), (a, 72, b)])
        k.poly([n, n + 1, n + 2, n + 3], "ring")
        q = [((p - 96) * 0.88 + 96, (e - lo - 1.4 - r) * 0.88 + lo + 1.4 + r) for p, e in ((a, b), (c, d))]
        n = k._add([(q[0][0], 58, q[0][1]), (q[1][0], 58, q[1][1]), (q[1][0], 72, q[1][1]), (q[0][0], 72, q[0][1])])
        k.poly([n + 3, n + 2, n + 1, n], "ring")
        for e in (58, 72):
            n = k._add([(a, e, b), (c, e, d), (q[1][0], e, q[1][1]), (q[0][0], e, q[0][1])])
            k.poly([n, n + 1, n + 2, n + 3], "ring")
            k.poly([n + 3, n + 2, n + 1, n], "ring")
    bx(k, 78, 97, 59, 71, lo, lo + 1.4, "ring")
    k.at(84, 65, lo + 1.4).tube([(4.4, 0), (4.0, 2.0), (1.6, 2.2)], "tin", "z", 14)
    # heat sinks: plates standing across the board
    for a, b in ((-96, -58), (22, 66)):
        for h in (z0 + 9, z1 - 6):
            bx(k, a, b, h, h + 1.6, 0, hi - 6, "psusheet")
        bx(k, a if a < 0 else b - 1.6, a + 1.6 if a < 0 else b, z0 + 9, z1 - 4.4, 30, hi - 6, "psusheet")
        for u in (10, 26):
            k.at(a + u, z0 + 8.95, 40, rx=90).tube([(2.6, 0), (2.4, 1.6)], "tin", "z", 8)
            k.at(a + u, z1 - 4.35, 44, rx=-90).tube([(2.6, 0), (2.4, 1.6)], "tin", "z", 8)
    # large parts, places by eye from two photos: (y, z, length, height on the board, size up, colour)
    for a, h, w, d, t, c in ((-24, 62, 40, 44, 48, "xfmr"), (4, 96, 20, 34, 30, "xfmr"), (92, 42, 26, 40, 44, "xfmr"), (120, 90, 18, 36, 46, "film"), (134, 44, 30, 44, 46, "xfmr"), (-2, 30, 34, 3, 50, "pcb2"),
                             (-46, 32, 10, 18, 26, "packy"), (10, 58, 6, 26, 40, "psusheet"), (106, 74, 12, 14, 20, "packy")):  # fmt: skip
        k.at(a, h, 0).box(w, d, t, c, z=0.4, taper=0.8)
    for a, h, r, t, c in (
        (-82, 46, 8, 36, "cangold"),
        (-82, 70, 8, 36, "cangold"),
        (-74, 96, 8, 34, "cangold"),
        (-38, 34, 6, 18, "canblue"),
        (40, 44, 12, 44, "ink"),
        (40, 76, 12, 44, "ink"),
        (-52, 96, 6, 22, "canblue"),
    ):
        k.at(a, h, 0).tube([(r, 0.4), (r, t - 0.6), (r - 0.8, t, "tin")], c, "z", 16)
    for a, h in ((-64, 58), (108, 106)):
        k.at(a, h, 11).tube([(9, -5), (9, 5), (5, 5), (5, -5)], "copper", "y", 14)
    for i in range(26):
        k.at(-50 + 4.4 * i, z0 + 3 + 3 * (i % 2), 0).box(1.8, 4.4, 2.6, ("beige", "teal", "amber", "ink")[i % 4], z=0.3)
    # plug at the front end that goes into the motherboard
    bx(k, y0 - 7, y0 + 6, 37, 119, 5, 13, "white2")
    for i in range(20):
        k.at(y0 - 7.02, 39 + 4.1 * i, 6.8).box(0.05, 2.6, 4.6, "dimple")
    # LINE key, rod and switch
    lo_ = [o.matrix_world @ v.co for o in key for v in o.data.vertices]
    kx, ky, kz = (
        (min(p[0] for p in lo_) + max(p[0] for p in lo_)) / 2,
        max(p[1] for p in lo_),
        (min(p[2] for p in lo_) + max(p[2] for p in lo_)) / 2,
    )
    d, h = kx - X - BASE, kz - Z
    k.at()
    for (a, b), (c, e) in (
        ((ky - Y - 1, h), (y0 - 4, h)),
        ((y0 - 4, h), (y0 + 14, h + 4)),
        ((y0 + 14, h + 4), (58, h + 4)),
    ):
        n = k._add(
            [
                (a, b - 3, d - 3),
                (a, b + 3, d - 3),
                (a, b + 3, d + 3),
                (a, b - 3, d + 3),
                (c, e - 3, d - 3),
                (c, e + 3, d - 3),
                (c, e + 3, d + 3),
                (c, e - 3, d + 3),
            ]
        )
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)):
            k.poly([n + i for i in f][::-1], "rod")
    bx(k, 58, 92, h - 5, h + 13, 0.3, d + 9, "switchblue")
    bx(k, 53, 58, h + 1, h + 7, d - 3, d + 3, "keyend")
    bx(k, y0 - 2, y0 + 4, h - 5, h + 9, 0.3, d + 5, "keyend")
    # rear end: a sheet with the inlet
    bx(k, y1, y1 + 1.0, 8, 124, 2, 96, "psusheet")
    return [*face, *key, k.make("bits_psu", m["inside"])]


__all__ = ["chassis", "fan", "housing", "lamp", "mother", "supply"]
