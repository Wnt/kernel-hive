"""Rear and side of the pan: edge connectors, labels, fuse, switch, mains cord with its plug."""

import math

import commodore
import geo

try:
    from mathutils import Vector
except ImportError:
    Vector = None

REAR, SIDE = 470.2, 197.4
P = 3.96
# name: slot x0, x1 (seen from the front, +x is left from behind), tongue x0, x1, first contact, count, slits after
PORTS = {
    "cassette": (138.0, 187.6, 150.4, 176.4, 173.35, 6, (2,)),
    "user": (52.2, 127.6, 65.3, 116.2, 112.40, 12, (1, 10)),
    "ieee": (-32.2, 42.5, -19.8, 30.0, 27.14, 12, (2, 9)),
}


def label(m, arts, name, w, h, r, at, turn=0.0):
    t = math.radians(turn)
    return commodore.rounded(m, arts, name, w, h, r, at, (-math.cos(t), 0, math.sin(t)), (math.sin(t), 0, math.cos(t)))


def openings(pan):
    """Cut the four slots through the pan."""
    for x0, x1, *_ in PORTS.values():
        geo.cut(pan, [geo.box("c", (x1 - x0, 9, 15.5), ((x0 + x1) / 2, REAR, 4.9), None, 0)])
    pts = [(290, 2.4), (415.5, 2.4), (415.5, 14.4), (412.5, 17.4), (293, 17.4), (290, 14.4)]
    geo.cut(pan, [geo.prism("c", pts, "x", SIDE - 6, SIDE + 6, None)])
    for x in (80.2, -0.8, -81.8):
        geo.cut(pan, [geo.cylinder("c", 1.6, REAR - 5, REAR + 5, "y", None, (x, 128.2), 12)])


def tongues(m):
    """Edges of the main board seen in the slots: board 1.6, key slits, gold contacts on both faces."""
    o, z = [], 9.4
    for x0, x1, a, b, c0, n, slits in PORTS.values():
        cuts = sorted([a, b] + [c0 - P * (s - 0.5) for s in slits])
        for i, (p, q) in enumerate(zip(cuts, cuts[1:], strict=False)):
            p, q = p + (0.55 if i else 0), q - (0.55 if i < len(cuts) - 2 else 0)
            o.append(geo.box("fill_tongue", (q - p, 14, 1.6), ((p + q) / 2, REAR - 11, z), m["pcb"], 0))
        for i in range(n):
            o.append(geo.box("fill_contact", (2.7, 11, 1.76), (c0 - P * i, REAR - 9.8, z - 0.08), m["gold"], 0))
        o.append(geo.box("fill_board", (x1 - x0 + 8, 30, 1.6), ((x0 + x1) / 2, REAR - 33, z), m["pcb"], 0))
        o.append(geo.box("fill_dark", (x1 - x0 + 8, 1, 22), ((x0 + x1) / 2, REAR - 48, 1.8), m["void"], 0))
    o.append(geo.box("fill_floor", (234, 46, 0.4), (77, REAR - 25, 1.4), m["void"], 0))
    o.append(geo.box("fill_floor", (44, 134, 0.4), (SIDE - 25, 352.7, 1.35), m["void"], 0))
    o.append(geo.box("fill_dark", (180, 0.6, 9), (0, REAR - 3, 124), m["void"], 0))
    o.append(geo.box("fill_tongue", (14, 104, 1.6), (SIDE - 11, 352.7, 7.4), m["pcb"], 0))
    for i in range(40):
        o.append(geo.box("fill_contact", (11, 1.7, 1.76), (SIDE - 9.8, 352.7 + (i - 19.5) * 2.54, 7.32), m["gold"], 0))
    o.append(geo.box("fill_board", (30, 132, 1.6), (SIDE - 33, 352.7, 7.4), m["pcb"], 0))
    o.append(geo.box("fill_dark", (1, 132, 22), (SIDE - 48, 352.7, 1.8), m["void"], 0))
    return o


def lathe(name, rings, x, z, mat, n=24):
    """Rings of (radius, y) round an axis pointing to the rear."""
    return geo.loft(name, [[Vector((x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n)))
                            for i in range(n)] for r, y in rings], mat)  # fmt: skip


def fuse(m, arts, x=-143.5, z=25.0):
    y = REAR
    o = [lathe("fusebase", [(9.8, y), (9.8, y + 3.0), (9.2, y + 3.8), (8.4, y + 3.9), (8.2, y + 11), (7.9, y + 11.4)], x, z, m["black"], 28)]
    o.append(lathe("fusecap", [(7.5, y + 11), (7.3, y + 19.3), (6.7, y + 20)], x, z, m["black"], 28))
    for i in range(4):
        a = math.radians(20 + 90 * i)
        b = geo.box("rib", (2.2, 8.6, 2.6), (x + 7.4 * math.cos(a), y + 15.6, z + 7.4 * math.sin(a) - 1.3), m["black"], 0.5, 1)
        o.append(b)
    face = commodore.rounded(m, arts, "fuse", 13.4, 13.4, 6.69, (x, y + 20.05, z), (-1, 0, 0), (0, 0, 1))
    return [*o, face]


def switch(m, x=-175.2, z=25.2):
    """Rocker with its bezel; from behind the white dot is at the left end, which stands out."""
    y = REAR
    lp = [geo.xz(geo.rrect(31, 15.7, 0.9, 2, x, z), y), geo.xz(geo.rrect(31, 15.7, 0.9, 2, x, z), y + 1.2),
          geo.xz(geo.rrect(30, 14.7, 0.7, 2, x, z), y + 1.9), geo.xz(geo.rrect(24.4, 10.8, 0.4, 2, x, z), y + 1.9),
          geo.xz(geo.rrect(24.4, 10.8, 0.4, 2, x, z), y - 4)]  # fmt: skip
    o = [geo.loft("swbezel", lp, m["black"], True, False), geo.box("swhole", (24.4, 0.6, 10.8), (x, y - 4, z - 5.4), m["void"], 0)]
    pts = [(x + 11.8, y - 3.5), (x + 11.8, y + 2.6), (x + 9.0, y + 6.6), (x + 7.6, y + 6.9), (x + 3, y + 3.9),
           (x - 4, y + 2.0), (x - 11.4, y + 1.3), (x - 11.8, y - 3.5)]  # fmt: skip
    o.append(geo.prism("rocker", pts, "z", z - 5, z + 5, m["black"], 0.35, 2))
    n = Vector((4.0, 2.8, 0)).normalized()
    c = Vector((x + 10.4, y + 4.6, z)) + n * 0.25
    u = Vector((n.y, -n.x, 0))
    ring = [c + u * 0.95 * math.cos(a) + Vector((0, 0, 1.6 * math.sin(a))) for a in [2 * math.pi * i / 14 for i in range(14)]]
    o.append(geo.loft("dot", [[p - n * 0.4 for p in ring], ring], m["ivory"]))
    return o


def cord(m, x=-116.3, z=24.8):
    """Grommet with strain relief, grey cord with one turn behind the machine, angled Schuko plug."""
    y, f = REAR, -13.0
    grom = lathe("grommet", [(8.6, y - 1), (8.6, y + 1.6), (8.0, y + 3.6), (6.4, y + 5.4), (5.0, y + 6.2), (4.7, y + 11), (4.2, y + 11.6)], x, z, m["black"], 28)  # fmt: skip
    r, fl = 3.4, f + 3.5
    cx, cy, q = 40.0, 563.0, 56.0
    pts = [(x, y + 6, z), (x, y + 14, z - 0.8), (x + 1.5, y + 26, z - 9), (x + 9, y + 37, fl + 7), (x + 26, y + 46, fl + 1),
           (x + 58, y + 49, fl), (x + 105, y + 46.5, fl)]  # fmt: skip
    for i in range(24):  # in at the near side, one and a half turns, out at the far side
        a = -90 + 540 * i / 23
        lift = 7.1 * max(0.0, min(1.0, (a - 195) / 40))
        g = 2.6 * max(0.0, min(1.0, (a - 90) / 180))
        t = math.radians(a)
        pts.append((cx + (q + g) * math.cos(t), cy + (q * 0.82 + g) * math.sin(t), fl + lift))
    ey = pts[-1][1]
    pts += [(12, ey + 1, fl + 8.5), (-14, ey + 1, fl + 13.6), (-36, ey + 1, f + 18.6), (-46, ey + 1, f + 18.6)]
    cab = geo.tube("cord", pts, r, m["cord"], 12, 4)
    return [grom, cab], plug(m, (-42, ey + 1, f + 18.6), 180)


def plug(m, at, heading):
    """Angled CEE 7/7 plug standing on the rim of its face; built with the cord coming along +x, pins to +y."""
    o = []
    for i in range(6):  # ribbed neck
        r0 = 5.4 + i * 0.4
        o.append(geo.cylinder("neck", r0, 2 + i * 3.5, 4.1 + i * 3.5, "x", m["cord"], (0, 0), 18, 0.4))
    o.append(geo.cylinder("neck", 4.5, -3, 24, "x", m["cord"], (0, 0), 14))
    arc = [(42 + 17.6 * math.cos(t), 17.6 * math.sin(t)) for t in [math.radians(-100 + 200 * i / 14) for i in range(15)]]
    o.append(geo.prism("plugbody", [(21, -8.0), *arc, (21, 8.0)], "y", -10.5, 9.0, m["cord"], 3.0, 3))
    o.append(geo.cylinder("plugface", 18.4, 8.6, 21, "y", m["cord"], (42, 0), 32, 1.0))
    for s in (-1, 1):
        o.append(geo.cylinder("pin", 2.4, 20, 40, "y", m["steel"], (42, s * 9.5), 12, 0.8))
        o.append(geo.box("earth", (1.2, 11, 4.4), (42 + s * 18.0, 15, -2.2), m["steel"], 0.3, 1))
    for ob in o:
        geo.move(ob, at, (0, 0, heading))
    return o
