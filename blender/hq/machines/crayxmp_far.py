"""Far version of the CRAY X-MP: its silhouette with the hollow doors, the seats, and the larger things behind the clear covers."""

import math

import geo
from machines import crayxmp_bench as bench
from machines import crayxmp_layout as lay
from machines import crayxmp_tower as tower
from machines import crayxmp_wedge as wedge


def loose(name, polys, mat):
    """Separate polygons as one mesh."""
    vs, fs = [], []
    for p in polys:
        fs.append(tuple(range(len(vs), len(vs) + len(p))))
        vs += p
    return tower.raw(name, vs, fs, mat)


def walls(plan, z0, z1, close=False):
    """Upright faces along a plan path, seen from its right hand side."""
    q = plan + plan[:1] if close else plan
    return [[(*a, z0), (*b, z0), (*b, z1), (*a, z1)] for a, b in zip(q, q[1:], strict=False)]


def turned(p, phi):
    a = math.radians(phi)
    return p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a)


def column_ring(mat):
    out = []
    z0, z1 = lay.DOOR
    top = lay.H - 1
    for i, c in enumerate(lay.COLS):
        phi = lay.phi(i)
        a, b = lay.polar(lay.R, phi - lay.STEP / 2), lay.polar(lay.R, phi + lay.STEP / 2)
        x = lay.HALF / 2
        mid = [turned((k, lay.hollow(k)), phi) for k in (-x, 0, x)]
        if c == "O":
            w, y = lay.HALF - lay.SIDE, -(lay.CHORD - tower.SAGBACK)
            lo, hi = z0 + lay.RAIL, z1 - lay.RAIL
            front = [turned((k, lay.hollow(k)), phi) for k in (-w, w)]
            back = [turned((k, y), phi) for k in (-w, w)]
            out += walls([a, front[0]], z0, z1) + walls([front[1], b], z0, z1)
            out += walls(front, z0, lo) + walls(front, hi, z1)
            out += walls([front[0], back[0], back[1], front[1]], lo, hi)
            out.append([(*front[0], lo), (*front[1], lo), (*back[1], lo), (*back[0], lo)])
        else:
            out += walls([a, *mid, b], z0, z1)
        p, q = lay.polar(lay.RIN, phi - lay.STEP / 2), lay.polar(lay.RIN, phi + lay.STEP / 2)
        out += walls([q, p], 0, lay.DOOR[0]) + walls([q, p], lay.DOOR[0], z1)
        out.append([(*v, top) for v in (a, *mid, b, q, p)])
    for s in (-1, 1):
        J, E = lay.polar(lay.R, s * 135), lay.polar(lay.R_END, s * lay.END)
        I, K = lay.polar(lay.R_END_IN, s * lay.END), lay.polar(lay.RIN, s * 135)
        path = [J, E, I, K]
        out.append([(*v, top) for v in (path if s > 0 else path[::-1])])
        for za, zb in ((0, z0), (z0, z1)):
            out += walls(path if s > 0 else path[::-1], za, zb)
        a0, a1, h0, h1 = lay.PANEL
        for x in (a0 - 5, a1 + 5):  # the two uprights that stand out at the name plate
            out += box_on_end(s, x - 5, x + 5, h0 - 7, h1 + 1, 10)
    return loose("ring", out, mat)


def box_on_end(s, a0, a1, z0, z1, d):
    c = [tower.on_end(s, a, 0, q)[:2] for a, q in ((a0, 0), (a0, d), (a1, d), (a1, 0))]
    return walls(c if s > 0 else c[::-1], z0, z1)


def seat(phi, mat):
    """One wedge of the bench with the crown of its two seats."""
    t = [math.radians(q) for q in (-22.45, -20.5, -11.25, -2, 0, 2, 11.25, 20.5, 22.45)]
    lift = (0, 0.8, 1, 0.8, 0.35, 0.8, 1, 0.8, 0)
    rb = lay.RB
    rows = [[(*bench.radial(r, a), z + k * f * lay.CROWN) for a, f in zip(t, lift, strict=True)] for r, z, k in ((762, lay.SEAT, 0.1), (960, lay.SEAT, 0.9), (1240, lay.SEAT, 0.8), (rb - 14, lay.SEAT, 0.3))]
    few = (0, 4, 8)
    low = [[(*bench.radial(r, t[i]), z) for i in few] for r, z in ((rb, lay.SEAT - 14), (rb, lay.LIP), (rb - 12, lay.LIP), (rb - 12, lay.SKIRT), (rb - 24, lay.SKIRT), (rb - 24, 0))]
    out = []
    for a, b in zip(rows, rows[1:], strict=False):
        out += [[a[i], b[i], b[i + 1], a[i + 1]] for i in range(8)]
    for j in (0, 1):
        out.append([*rows[-1][4 * j : 4 * j + 5][::-1], low[0][j], low[0][j + 1]])
        out += [[a[j], b[j], b[j + 1], a[j + 1]] for a, b in zip(low, low[1:], strict=False)]
    for e in (0, -1):
        side = [r[e] for r in rows] + [r[e] for r in low] + [(rows[0][e][0], rows[0][e][1], 0)]
        out.append(side[::-1] if e == 0 else side)
    ob = loose("seat", out, mat)
    tower.turn([ob], phi)
    return ob


def power(mat):
    """Tray of the open wedge with the larger parts in it."""
    T = wedge.T
    r0, r1 = 712.0, wedge.BOX * math.cos(math.radians(lay.STEP))
    p = [(-r0 * T, -r0), (-r1 * T, -r1), (0, -wedge.BOX), (r1 * T, -r1), (r0 * T, -r0), (0, -r0 - 57)]
    out = [[(*v, 4) for v in p], [(*v, 432) for v in (p[0], p[1])] + [(p[1][0] + 26, p[1][1], 432), (p[0][0] + 26, p[0][1], 432)]]
    out.append([(*v, 432) for v in (p[3], p[4])] + [(p[4][0] - 26, p[4][1], 432), (p[3][0] - 26, p[3][1], 432)])
    for a, b in ((0, 1), (3, 4), (4, 5), (5, 0)):  # inner sides
        out += [f[::-1] for f in walls([p[a], p[b]], 4, 434)]
    out += [[(*v, 0), (*w, 0), (*w, 4), (*v, 4)] for v, w in ((p[1], p[2]), (p[2], p[3]))]
    obs = [loose("tray", out, mat)]
    obs.append(wedge.slab("beam", [(-1073 * T + 5, 1073), (1073 * T - 5, 1073), (908 * T - 5, 908), (-908 * T + 5, 908)], 434, 438, mat))
    for s in (-1, 1):
        obs.append(wedge.tilted(s, -21, 21, 0, 425, 6, 431, mat, "cold", 0))
        obs.append(geo.box("strip", (80, 20, 220), wedge.at(s * 378, 1200, 6), mat, 0))
    for s, u0, u1, z0, z1, d in wedge.SUPPLIES:
        obs.append(wedge.tilted(s, u0, u1, 10, 10 + d, z0, z1, mat, "ps", 0))
    obs.append(geo.cylinder("valve", 38, 140, 280, "z", mat, (-6, -1158), 7))
    obs.append(geo.cylinder("valve", 13, 200, 400, "z", mat, (0, -1220), 4))
    f = lambda t: wedge.BOX - 12 - abs(t) * wedge.SLOPE  # noqa: E731
    obs.append(wedge.slab("shelf", [(-108, f(-108)), (0, f(0)), (220, f(220)), (194, 1212), (-76, 1212)], 4, 102, mat))
    runs = ([(-291, 1238, 74), (-291, 1240, 234), (0, 1248, 206), (291, 1234, 246), (292, 1200, 372)], [(0, 1228, 190), (287, 1238, 172), (287, 1236, 80)],
            [(-58, 1262, 112), (-66, 1244, 200), (-190, 1120, 330), (-175, 1010, 390)], [(-244, 1180, 330), (-160, 1000, 346)])  # fmt: skip
    for q, r in zip(runs, (8.5, 8.5, 12, 22), strict=True):
        obs.append(geo.tube("pipe", [wedge.at(*v) for v in q], r, mat, 4, 1))
    return tower.turn(wedge.fit(obs), lay.WEDGE)


def solids(mat):
    out = [column_ring(mat)]
    out += [seat(phi, mat) for phi in (-112.5, -67.5, 22.5, 67.5, 112.5)]
    return out + power(mat)
