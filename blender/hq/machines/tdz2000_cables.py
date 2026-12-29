"""Flat cables and power leads of the TDZ 2000. Colours follow the press picture and the videos, most routes are estimates
(tdz2000.sources.md, "Inside"). Tower frame of tdz2000_dim.py."""

from machines import tdz2000_layout as lay
from machines.dc5800_units import bx
from machines.ibm5160_boards import smooth
from machines.tdz2000_board import Kit
from machines.tdz2000_door import CD, FD
from machines.tdz2000_rear import SLOTS
from machines.tdz2000_units import SUPPLY_OUT, X, Y, Z


def flat(k, stops, w, rect_name, n=5):
    """Flat cable through (point, side) stops; the side turns from stop to stop."""
    path = smooth([p for p, _s in stops], n)
    sides = smooth([s for _p, s in stops], n)
    u0, v0, u1, v1 = k.rects[rect_name][0]
    u = (u0 + u1) / 2
    k.at()
    for lift in (0.0, 0.8):
        rows = []
        for i, p in enumerate(path):
            half = sides[i].normalized() * (w / 2)
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            out = d.cross(half).normalized() * lift
            rows.append(k._add([p - half + out, p + half + out]))
        for a, b in zip(rows, rows[1:], strict=False):
            q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
            k.poly(q[::-1] if lift else q, uv[::-1] if lift else uv)


def cable_scsi(m, arts):
    """From the SCSI card up to both disks."""
    k = Kit(arts)
    z = SLOTS[3] + lay.SHIFT
    y = lay.CARD_Y - 157
    x = lay.EDGE - 58
    bx(k, x - 33, x + 33, y - 3, y + 3, z - 17.5, z - 9.2, "sblack")
    cx, py = lay.DISK_X[0] + 56, lay.DISK_Y[1] + 6.4
    d = [q + 9.5 for q in lay.DISK_Z]
    for q in d:
        bx(k, cx - 32, cx + 32, py, py + 9, q - 3, q + 3, "sblack")
    stops = [
        ((x, y, z - 17.6), X),
        ((x, y - 6, z - 24), X),
        ((x - 4, y - 40, z - 27), X),
        ((cx + 10, 232, z - 26), X),
        ((cx, 199, z - 2), X),
        ((cx, 196, 215), X),
        ((cx, 197, 262), X),
        ((cx, py + 9.6, d[1]), X),
        ((cx, 199, d[1] + 18), X),
        ((cx, py + 9.6, d[0]), X),
    ]
    flat(k, stops, 63.5, "ribbon", 4)
    return [k.make("bits_ribbon", m["inside"])]


def cable_cd(m, arts):
    k = Kit(arts)
    a, h, *_ = lay.HEADERS[2]
    y = lay.BY - a
    bx(k, 63.5, 73.0, y - 26, y + 26, h - 3, h + 3, "sblack")
    end = (2, lay.CAGE_Y + 2, CD[0] + 10.3)
    bx(k, -24, 28, end[1], end[1] + 8, end[2] - 3, end[2] + 3, "sblack")
    stops = [
        ((63, y, h), Y),
        ((50, y - 1, h + 1), Y),
        ((32, 262, 248), Y),
        ((14, 232, 283), (0.6, 0.8, 0)),
        ((4, 211, 335), X),
        ((2, 205, 400), X),
        ((2, 204.5, 462), X),
        ((2, end[1] + 8.4, end[2]), X),
    ]
    flat(k, stops, 50.8, "ribbon", 5)
    return [k.make("bits_ribbon", m["inside"])]


def cable_fd(m, arts):
    """The blue one."""
    k = Kit(arts)
    a, h, *_ = lay.HEADERS[1]
    y = lay.BY - a
    bx(k, 63.5, 73.0, y - 3, y + 3, h - 23, h + 23, "sblack")
    end = (-21, 164.4, FD[0] + 10.9)
    bx(k, -44, 2, end[1], end[1] + 8, end[2] - 3, end[2] + 3, "sblack")
    stops = [
        ((63, y, h), Z),
        ((52, 216, h + 2), Z),
        ((44, 209, h + 40), (0.4, 0, 1)),
        ((34, 207, 262), (1, 0, 0.35)),
        ((20, 206, 330), X),
        ((-8, 203, 400), X),
        ((-21, 194, 446), X),
        ((-21, end[1] + 8.4, end[2]), X),
    ]
    flat(k, stops, 43.0, "ribbon_blue", 5)
    return [k.make("bits_ribbon", m["inside"])]


def loom(m, arts):
    """Leads of the supply: board, disks and drives."""
    k = Kit(arts)
    sx, sy, sz = SUPPLY_OUT
    cols = ("wyellow", "red", "sblack", "wyellow", "sblack", "red", "worange", "wgreen")
    for (a, h, w, t), n in zip(lay.POWER, (8, 5), strict=True):
        y = lay.BY - a
        bx(k, 58.0, 70.4, y - w / 2 + 0.8, y + w / 2 - 0.8, h - t / 2 + 1, h + t / 2 - 1, "nylon")
        for i in range(n):
            q = (i - (n - 1) / 2) * (t - 8) / n
            r = (i - (n - 1) / 2) * 2.6
            pts = [
                (sx + r * 0.8, sy - 3, sz + (4 if i % 2 else -4)),
                (sx + r, sy - 34, sz + 4 + r * 0.5),
                (-14 + r * 0.5, 268 + r, (sz + h) / 2 + r),
                (22, 236 + r * 0.6, h + q),
                (44, y, h + q),
                (58, y, h + q),
            ]
            k.at().lead(pts, 1.25, cols[i % 8], 5, 4)
    ends = [
        (lay.DISK_X[0] + 11.5, lay.DISK_Y[1] + 6.4, lay.DISK_Z[0] + 9, 199),
        (lay.DISK_X[0] + 11.5, lay.DISK_Y[1] + 6.4, lay.DISK_Z[1] + 9, 199),
        (-51, lay.CAGE_Y + 2, CD[0] + 10.8, 214),
        (-60, 163.6, FD[0] + 8.4, 190),
    ]
    for j, (x, y, z, out) in enumerate(ends):
        bx(k, x - 9.6, x + 9.6, y, y + 11, z - 4.6, z + 4.6, "nylon")
        for i, col in enumerate(("red", "sblack", "sblack", "wyellow")):
            q = (i - 1.5) * 4.4
            pts = [
                (sx + 8 + j, sy - 3, sz - 9 + 5 * j),
                (sx + 14 + q, sy - 40, sz - 6 + 6 * j),
                (x * 0.6 + q, 250 + 3 * j, (z + sz) / 2),
                (x + q, out + 8, z + 2),
                (x + q, y + 11, z),
            ]
            k.at().lead(pts, 1.25, col, 5, 4)
    return [k.make("bits_loom", m["inside"])]
