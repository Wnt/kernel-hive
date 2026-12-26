"""VT-340: rear sheet with its connectors, and the two cords. No photo of the rear was found: every place on it is an ESTIMATE; only
the kind of the keyboard's plug (36-way ribbon, blue insert, metal hood) and the two line interfaces are sourced (vt340.sources.md)."""

import math

import geo
from machines.vt340_case import D, FEET, ROUND, TOP, WALL, W
from parts import mark

LEFT = (-1, 0, 0)
Y = D - 12.0  # outer face of the rear sheet
KEYS, LINE, MAINS, FUSE = (150.0, 62.0), (20.0, 62.0), (-132.0, 58.0), (-88.0, 58.0)
VENTS = 26


def sheet(m, fine=True):
    """Black steel, inside the end of the hood, with two rows of slots."""
    w, h = W - 2 * WALL - 1.4, TOP - WALL - FEET - 1.6
    r = ROUND - WALL
    pts = geo.rrect(w, h, [0.6, r, r, 0.6], 6 if fine else 2, 0, FEET + 0.8 + h / 2)
    ob = geo.loft("rearsheet", [geo.xz(pts, Y - 1.5), geo.xz(pts, Y)], m["black"])
    if not fine:
        return ob
    slots = [geo.box("s", (4.0, 9, 62), ((i - (VENTS - 1) / 2) * 11, Y, z), None, 0) for i in range(VENTS) for z in (170, 246)]
    geo.cut(ob, slots, m["black"])
    return ob


def rear(m, arts):
    out = [sheet(m)]
    for x, z in ((-176, 40), (176, 40), (-176, 190), (176, 190), (-120, 330), (120, 330)):
        out.append(geo.cylinder("rearscrew", 3.6, Y, Y + 2.2, "y", m["zinc"], (x, z), 14, 0.7))
        out.append(geo.box("slot", (6.0, 0.2, 0.9), (x, Y + 2.2, z - 0.45), m["void"], 0))
    x, z = LINE
    out += dsub(m, arts, x, z)
    x, z = FUSE
    out.append(geo.cylinder("fuse", 8.6, Y, Y + 5, "y", m["dark"], (x, z), 6, 0.6))
    out.append(geo.cylinder("fusecap", 6.4, Y + 4, Y + 14, "y", m["dark"], (x, z), 18, 0.8))
    x, z = MAINS
    out.append(geo.cylinder("grommet", 8.5, Y, Y + 8, "y", m["rubber"], (x, z), 18, 1.4))
    out.append(ribbon_socket(m))
    out.append(mark(m, arts, "sockets", 7, (0, Y + 0.2, 88), LEFT))
    out.append(mark(m, arts, "type", 16, (0, Y + 0.2, 128), LEFT))
    return out


def dsub(m, arts, x, z):
    """25-way socket for the line, V24 or 20 mA."""
    out = [geo.loft("dflange", [geo.xz(geo.rrect(53, 12.5, 1, 2, x, z), Y + d) for d in (-0.5, 1.0)], m["zinc"])]
    shell = [(-19.6, 4.2), (19.6, 4.2), (18.2, -4.2), (-18.2, -4.2)]
    out.append(geo.loft("dshell", [geo.xz([(x - a, z + b) for a, b in shell], Y + d) for d in (0.8, 6.4)], m["zinc"]))
    out.append(mark(m, arts, "pins25", 7.6, (x, Y + 6.55, z), LEFT))
    for s in (-1, 1):
        out.append(geo.cylinder("djack", 2.4, Y + 1, Y + 5, "y", m["brass"], (x + s * 23.5, z), 6))
    return out


def ribbon_socket(m):
    x, z = KEYS
    ob = geo.loft("ribbon", [geo.xz(geo.rrect(82, 17, 1.4, 2, x, z), Y + d) for d in (-0.5, 1.4)], m["zinc"])
    return ob


def ribbon_plug(m):
    """The keyboard's plug pushed home: metal hood with a side entry."""
    x, z = KEYS
    out = [geo.loft("plugface", [geo.xz(geo.rrect(63, 12, 3, 3, x, z), Y + d) for d in (1.2, 9)], m["zinc"])]
    rings = [(8, 73, 18, 2), (9, 74, 19, 2.4), (31, 74, 19, 2.4), (40, 56, 18, 4), (42, 52, 16, 4)]
    out.append(geo.loft("plughood", [geo.xz(geo.rrect(w, h, r, 3, x, z), Y + d) for d, w, h, r in rings], m["zinc"]))
    out.append(geo.cylinder("plugneck", 8.0, Y + 41, Y + 50, "y", m["dark"], (x, z), 18, 1.0))
    for s in (-1, 1):
        out.append(geo.cylinder("plugscrew", 2.6, Y + 1, Y + 14, "y", m["zinc"], (x + s * 38.6, z), 10, 0.4))
    return out


def cords(m):
    """Keyboard cord from the keyboard along the right side to the rear; mains cord with a two-pin plug."""
    k = m["rubber"]
    r = 5.4
    f = r + 0.1
    kx, kz = KEYS
    path = [(2, 8, 13), (8, 11, 9), (30, 12, f), (120, 12, f), (190, 13, f), (214, 30, f), (218, 90, f), (218, 300, f), (218, 480, f), (214, 550, f), (200, 582, f),
            (176, 594, f + 3), (kx + 6, 592, 26), (kx, 580, kz - 6), (kx, Y + 47, kz)]  # fmt: skip
    out = [geo.tube("kbcord", path, r, k, 10, 7), *ribbon_plug(m)]
    x, z = MAINS
    r = 4.0
    f = r + 0.1
    path = [(x, Y + 2, z), (x, Y + 20, z - 4), (x - 2, Y + 38, 26), (x - 8, Y + 48, f), (x - 30, Y + 60, f), (x - 50, Y + 74, f), (x - 30, Y + 90, f), (x + 40, Y + 92, f), (x + 110, Y + 92, f + 5), (x + 120, Y + 92, f + 7)]
    out.append(geo.tube("mains", path, r, k, 10, 7))
    px, py, pz = path[-1]
    rings = [(px - 6, 5.5), (px + 12, 7), (px + 18, 13), (px + 34, 17.5), (px + 42, 18.5), (px + 43, 17.6)]
    out.append(geo.loft("mainsplug", [[geo.Vector((a, py + q * math.cos(2 * math.pi * i / 24), max(0.3, pz + 0.66 * q * math.sin(2 * math.pi * i / 24)))) for i in range(24)] for a, q in rings], k))
    for s in (-1, 1):
        out.append(geo.cylinder("pin", 2.3, px + 42, px + 62, "x", m["brass"], (py + s * 9.5, pz), 12, 0.8))
    return out
