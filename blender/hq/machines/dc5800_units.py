"""What comes out of the HP Compaq dc5800 besides the board: power supply, drives, coolers, air ducts, fans.
Machine frame as in dc5800_front.py. Sources and estimates: dc5800.sources.md, "Inside".
"""

import math

import geo

from machines import dc5800_layout as lay
from machines.dc5800_board import spot
from machines.ibm5160_boards import Kit, smooth

CPU = spot(lay.CPU)  # y and z of the processor's middle
FAN = (22.7, 144.3)  # rear fan: x, z of its axle
FRONT_FAN = (-17.0, 102.0)
WIRES = ("wyellow", "blue", "green", "ink")


def bx(k, x0, x1, y0, y1, z0, z1, col, top=None):
    """Box between limits, closed below."""
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, top=top, floor=True)


def pic(k, name, at, right, up, w, h):
    """Print w x h mm in the middle at `at`."""
    c, r, u = geo.Vector(at), geo.Vector(right) * (w / 2), geo.Vector(up) * (h / 2)
    k.at().quad([c - r - u, c + r - u, c + r + u, c - r + u], name)


def dye(ob, arts, m, colour, mat="inside"):
    """Give a solid one plain colour of the inner atlas."""
    lay_ = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    uv = arts["xt"]["patch"][colour]
    for q in lay_.data:
        q.uv = uv
    ob.data.materials.clear()
    ob.data.materials.append(m[mat])
    for p in ob.data.polygons:
        p.material_index = 0
    return ob


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


# --- power supply -------------------------------------------------------------------------------------


def supply(m, arts):
    """300 W supply: folded bright box, label to the open side, air slots below. Its rear face is the closed model's."""
    x0, x1, y0, y1, z0, z1 = -64.5, 65.0, 288.0, 424.7, 291.0, 369.0
    sec = [
        (x0, z0),
        (x1 - 2.6, z0),
        (x1 - 1.4, z0 + 1.2),
        (x1 - 1.4, z0 + 15),
        (x1 - 1.4, z0 + 17),
        (x1, z0 + 18.5),
        (x1, z1),
        (x0, z1),
    ]
    body = geo.prism("supply", sec, "y", y0, y1, m["galv"], 0.8, 1)
    geo.cut(
        body,
        [
            geo.cylinder("c", 36, y1 - 13, y1 + 5, "y", None, (-22.9, 331.5), 28),
            slab("c", 28, 61, y1 - 14, y1 + 5, 339, 363, None),
        ],
        m["dark"],
    )
    out = [body]
    k = Kit(arts)
    pic(k, "supply", (x1 + 0.06, 353.6 + 5, 339), (0, 1, 0), (0, 0, 1), 76, 48.6)
    pic(k, "strip", (x1 + 0.06, 309.5, 339), (0, 1, 0), (0, 0, 1), 18, 47)
    pic(k, "rev", (x1 - 1.34, 380, z0 + 8), (0, 1, 0), (0, 0, 1), 46, 8)
    pic(k, "slots", (18, 322, z0 - 0.06), (0, 1, 0), (1, 0, 0), 46, 40)
    pic(k, "slots", (18, 398, z0 - 0.06), (0, 1, 0), (1, 0, 0), 40, 40)
    k.at(46, y0, 343, rx=90).tube(
        [(9, -1), (9, 1.6), (7, 2.4), (6.6, 0.6, "hole")], "ink", "z", 16
    )  # bush of the leads
    for x, z in ((-56, 300), (-56, 360), (54, 362), (10, 362)):
        k.at(x, y0, z, rx=90).screw(2.6, 0, 1.4)
    rotor(k, -22.9, 331.5, y1 - 11, 34, 13)
    return [*out, k.make("bits_supply", m["inside"])]


def rotor(k, x, z, y, r, hub, blades=7, col="ink", deep=9.0):
    """Fan wheel with twisted blades, its axle along y, front at y."""
    k.at(x, y, z, rx=-90).tube([(hub, 0), (hub, deep)], col, "z", 18)
    k.at(x, y, z)
    for i in range(blades):
        a0, rows = math.tau * i / blades, []
        for j in range(4):
            q = hub - 0.5 + (r - hub) * j / 3
            a = a0 + 0.12 * j
            rows.append(
                k._add(
                    [
                        (q * math.cos(a + w), d, q * math.sin(a + w))
                        for w, d in ((0, 0.6), (0.4, 3.0), (0.78, deep - 0.8))
                    ]
                )
            )
        for a, b in zip(rows, rows[1:], strict=False):
            for q in (0, 1):
                k.poly([a + q, a + q + 1, b + q + 1, b + q], col)


def fan(k, x, z, y0, y1, half=46.0, r=43.0, lip=4.0):
    """Square axial fan round x, z between y0 and y1: frame, wheel, motor plate on struts at the far side."""
    n = 32
    ang = [math.tau * (i + 0.5) / n for i in range(n)]

    def sq(y, h):
        out = []
        for t in ang:
            c, s = math.cos(t), math.sin(t)
            q = h / max(abs(c), abs(s))
            q = min(q, h * 1.33)  # clipped corners
            out.append((x + q * c, y, z + q * s))
        return out

    def ro(y):
        return [(x + r * math.cos(t), y, z + r * math.sin(t)) for t in ang]

    k.at()
    rows = [
        k._add(p)
        for p in (
            ro(y0),
            sq(y0, half),
            sq(y0 + lip, half),
            sq(y0 + lip, half - 2.6),
            sq(y1 - lip, half - 2.6),
            sq(y1 - lip, half),
            sq(y1, half),
            ro(y1),
        )
    ]
    for a, b in zip(rows, [*rows[1:], rows[0]], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "ink")
    rotor(k, x, z, y0 + 5, r - 1.4, 17)
    k.at(x, y1 - 4, z, rx=-90).tube([(17.5, 0), (17.5, 3.4)], "ink", "z", 18)
    for a in (40, 160, 280):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.at().wire([(x + 16 * c, y1 - 2.2, z + 16 * s), (x + (r + 1) * c, y1 - 2.2, z + (r + 1) * s)], 1.7, "ink", 4)


def twisted(k, pts, r=0.62, turns=9, spread=1.0):
    """Four thin leads twisted round each other."""
    path = smooth(pts, 6)
    n = len(path) - 1
    for i, col in enumerate(WIRES):
        out = []
        for j, p in enumerate(path):
            d = (path[min(j + 1, n)] - path[max(j - 1, 0)]).normalized()
            u = d.cross(geo.Vector((0.3, 0.2, 0.93))).normalized()
            a = math.tau * (turns * j / n + i / 4)
            out.append(p + (u * math.cos(a) + d.cross(u) * math.sin(a)) * spread)
        k.at().wire(out, r, col, 4)


# --- coolers ------------------------------------------------------------------------------------------


def cooler(m, arts):
    """Processor cooler: brass-coloured fins on two copper pipes, four sprung screws. Foot at x -60."""
    k = Kit(arts)
    yc, zc = CPU[1], CPU[2]
    x0, x1, y0, y1 = -52.0, 18.0, yc - 34, yc + 32
    foot = CPU[0] + 8.3
    bx(k, foot, foot + 3.4, yc - 20, yc + 20, zc - 20, zc + 20, "copper")
    bx(k, foot + 3.4, x0 + 0.6, yc - 24, yc + 24, zc - 24, zc + 24, "tin")
    n = 27
    for i in range(n):
        z = zc - 35 + 71 * i / (n - 1)
        k.at((x0 + x1) / 2, (y0 + y1) / 2, z).box(x1 - x0, y1 - y0, 0.55, "brass", top="load", floor=True)
        if i < n - 1:  # folded edges that keep the fins apart
            for y in (y0 + 14, y1 - 12):
                bx(k, x1 - 1.0, x1 - 0.3, y - 2.2, y + 2.2, z, z + 2.8, "brass")
    top = zc + 36
    for s in (-1, 1):
        y = yc + s * 13
        k.at().lead(
            [
                (4, y, zc - 30),
                (4, y, top + 2),
                (3, y, top + 9),
                (-4, y, top + 15),
                (-18, y, top + 17),
                (-34, y, top + 16),
                (-45, y, top + 11),
                (-50.5, y, top),
                (-53, y, zc + 26),
                (-54.5, y, zc + 12),
            ],
            3.1,
            "copper",
            10,
            4,
        )
    for p in lay.COOLER:  # arms and screws
        x, y, z = spot(lay.at(*p))
        a = geo.Vector((foot + 4.0, yc + (y - yc) * 0.42, zc + (z - zc) * 0.42))
        b = geo.Vector((x + 9.0, y, z))
        side = (b - a).cross(geo.Vector((1, 0, 0))).normalized() * 5.5
        up = geo.Vector((1.6, 0, 0))
        k.at()
        q = k._add([a - side, a + side, b + side, b - side, a - side + up, a + side + up, b + side + up, b - side + up])
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            k.poly([q + i for i in f], "tin")
        k.at(x, y, z).tube([(2.2, 0.2), (2.2, 9.0), (6.4, 9.0), (6.4, 9.7), (3.2, 9.8)], "tin", "x", 14)
        for i in range(3):
            k.at(x + 10.6 + 1.9 * i, y, z).tube([(5.4, 0), (6.0, 0.5), (5.4, 1.0)], "tin", "x", 14)
        k.at(x + 16.2, y, z).tube([(5.6, 0), (5.6, 1.6), (4.6, 2.6), (2.0, 2.7), (1.8, 1.6, "hole")], "tin", "x", 14)
    pic(k, "cooler", (x1 + 0.08, yc + 0.5, zc + 1), (0, 1, 0), (0, 0, 1), 30, 42)
    pic(k, "coolertag", (x1 + 0.08, yc + 24, zc - 6), (0, 1, 0), (0, 0, 1), 11, 40)
    return [k.make("bits_cooler", m["inmetal"])]


# --- air path -----------------------------------------------------------------------------------------


def shell(name, stations, mat, wall=1.6):
    """Open tube along y through rounded rectangles: (y, x0, x1, z0, z1, corner)."""

    def loop(y, x0, x1, z0, z1, r, inset):
        return geo.xz(
            geo.rrect(x1 - x0 - 2 * inset, z1 - z0 - 2 * inset, max(r - inset, 0.4), 5, (x0 + x1) / 2, (z0 + z1) / 2), y
        )

    outer = [loop(*s, 0) for s in stations]
    inner = [loop(*s, wall) for s in reversed(stations)]
    ob = geo.loft(name, [*outer, *inner], mat, closed=True)
    geo.shade(ob, math.radians(50))
    return ob


def duct_front(m, arts):
    """Glossy black duct from the grille to the front fan."""
    st = [
        (27.4, -62, 27, 37, 149, 10),
        (50, -63, 28, 40, 149, 10),
        (80, -64, 28.5, 48, 149, 9),
        (109.6, -64, 29, 55, 149, 7),
    ]
    out = [shell("duct", st, m["gloss"])]
    out += [slab("fin", 27.0, 29.6, 28, 58, z, z + 2.0, m["gloss"], 0.7) for z in (76, 107)]
    out.append(slab("tab", 28.4, 31, 98, 118, 92, 115, m["gloss"], 0.8))
    out.append(slab("tab", 31, 33, 106, 118, 95, 112, m["gloss"], 0.5))
    k = Kit(arts)
    k.at(28.0, 64, 97, ry=90).screw(3.4, 0, 2.2)
    return [*out, k.make("bits_ductscrew", m["inside"])]


def fan_front(m, arts):
    k = Kit(arts)
    x, z = FRONT_FAN
    fan(k, x, z, 110.2, 135.4)
    p = spot(lay.at(1, 1520, 200, 7))
    twisted(
        k,
        [
            (x + 20, 134, z - 45),
            (x + 22, 138, z - 58),
            (x + 18, 146, z - 74),
            (x + 8, 166, 21.6),
            (-28, 176, 21),
            (-46, 172, 21.4),
            (p[0] + 15, p[1], p[2]),
        ],
        turns=12,
    )
    bx(k, p[0] + 1.6, p[0] + 15, p[1] - 5.6, p[1] + 5.6, p[2] - 2.6, p[2] + 2.6, "maroon")
    return [k.make("bits_fanfront", m["inside"])]


def duct_cpu(m, arts):
    """Hood from the front fan over the processor's cooler, open towards the board, with the clip for the cable."""
    g = m["gloss"]
    y0, y1 = 136.0, 187.0
    out = [
        slab("hood", 26.4, 28.4, y0, y1, 57, 152, g, 0.6),
        slab("hood", -46, 28.4, y0, y1, 150.2, 152, g, 0.6),
        slab("hood", -52, 28.4, y0, y1 - 14, 57, 58.8, g, 0.6),
    ]
    out.append(geo.prism("wing", [(y1 - 1, 60), (204, 68), (204, 141), (y1 - 1, 150)], "x", 26.4, 28.4, g, 0.5, 1))
    out.append(slab("clip", 28.2, 30.4, 189, 204, 75, 139, g, 0.6))
    out += [slab("clip", 30.2, 42, 189, 204, z, z + 2.2, g, 0.5) for z in (75, 136.8)]
    out.append(slab("clip", 41.8, 43.8, 189, 204, 98, 139, g, 0.6))
    out += [slab("hook", -2, 14, y0 + 6, y0 + 20, 151.8, 154, g, 0.5)]
    return out


def fan_rear(m, arts):
    """Rear fan, 92 mm, in a black carrier with a ring guard on its inner side."""
    k = Kit(arts)
    x, z = FAN
    fan(k, x, z, 399.4, 424.6)
    y = 375.0
    for r in (12, 20, 28, 36, 43):  # guard
        n = 28
        k.at().wire(
            [(x + r * math.cos(math.tau * i / n), y, z + r * math.sin(math.tau * i / n)) for i in range(n + 1)],
            0.9,
            "ink",
            4,
        )
    k.at(x, y - 1.4, z, rx=-90).tube([(6, 0), (6, 2.6)], "ink", "z", 14)
    for i in range(6):
        a = math.tau * i / 6
        k.at().wire(
            [
                (x + r * math.cos(a + b), y, z + r * math.sin(a + b))
                for r, b in ((5, 0), (16, 0.16), (28, 0.22), (38, 0.1), (45, -0.08))
            ],
            1.1,
            "ink",
            4,
        )
    out = [k.make("bits_fanrear", m["inside"])]
    carrier = shell(
        "carrier",
        [
            (374.2, x - 46, x + 46, z - 46, z + 46, 26),
            (379, x - 46.6, x + 46.6, z - 46.6, z + 46.6, 14),
            (398.8, x - 46.6, x + 46.6, z - 46.6, z + 46.6, 8),
        ],
        m["gloss"],
        2.0,
    )
    geo.cut(carrier, [slab("c", x + 30, x + 60, 383, 394, z + q - 11, z + q + 11, None) for q in (-24, 24)])
    out.append(carrier)
    k = Kit(arts)
    p = spot(lay.at(2, 275, 295, 6))
    twisted(
        k,
        [
            (x + 30, 404, z + 47),
            (x + 14, 403, z + 57),
            (x - 14, 404, z + 58),
            (x - 38, 404, z + 53),
            (-27, 402, z + 34),
            (-28, 400, p[2] + 8),
            (p[0] + 15, p[1], p[2]),
        ],
        turns=10,
    )
    bx(k, p[0] + 2, p[0] + 15, p[1] - 2.6, p[1] + 2.6, p[2] - 5.6, p[2] + 5.6, "ink")
    return [*out, k.make("bits_fanlead", m["inside"])]


# --- drives -------------------------------------------------------------------------------------------


def optical(m, arts):
    """Case of the DVD writer behind the closed model's face."""
    y0, y1, z0, z1 = 12.4, 188.6, 322.4, 363.0
    out = [slab("odd", -73, 73, y0, y1, z0, z1, m["galv"], 0.6, 1)]
    k = Kit(arts)
    pic(k, "odd", (10, 96, z1 + 0.06), (1, 0, 0), (0, 1, 0), 70, 48)
    bx(k, -67, 68, y0 - 0.1, y0 + 0.4, 342, 363, "ink")  # dark behind the gap round the tray's door
    for s in (-1, 1):  # screws in the sides
        for y in (60, 110):
            for z in (332, 344):
                k.at(s * 73, y, z).tube([(1.7, -0.5), (1.7, 0.05)], "hole", "x", 8)
    bx(k, 26, 70, y1, y1 + 0.5, 325, 337, "ink")
    bx(k, -68, -20, y1, y1 + 0.5, 326, 336, "tin")
    return [*out, k.make("bits_odd", m["inside"])]


def reader(m, arts):
    """Tray of the card reader and its lead; no photo shows it, so it is plain."""
    out = [slab("readerbox", -29, 72, 20.2, 96, 251.6, 276.4, m["galv"], 0.6, 1)]
    k = Kit(arts)
    bx(k, 8, 32, 96, 98, 258, 266, "ink")
    return [*out, k.make("bits_reader", m["inside"])]


def disk(m, arts):
    """3.5 in disk lying across the case, its sockets at the open side."""
    x0, x1, y0, y1, z0, z1 = -75.4, 70.4, 39.8, 141.4, 168.0, 194.0
    k = Kit(arts)
    out = [dye(slab("hdd", x0, x1, y0, y1, z0 + 3.4, z1 - 3.0, None, 1.2), arts, m, "diskblack")]
    lid = geo.prism(
        "hddlid",
        geo.rrect(x1 - x0 - 8, y1 - y0 - 4, 8, 4, (x0 + x1) / 2 - 2, (y0 + y1) / 2),
        "z",
        z1 - 3.0,
        z1,
        None,
        0.8,
        2,
    )
    out.append(dye(lid, arts, m, "disk", "inmetal"))
    pic(k, "disk", (-14, 90.6, z1 + 0.06), (0, 1, 0), (-1, 0, 0), 76, 74)
    k.at(48, 90.6, z1 - 0.2).tube([(17, 0), (17, 0.9), (9, 1.0)], "disk", "z", 28)
    for i in range(6):
        a = math.tau * i / 6
        k.at(48 + 5.5 * math.cos(a), 90.6 + 5.5 * math.sin(a), z1 + 0.7).tube([(1.2, 0), (1.2, 0.5)], "hole", "z", 8)
    pic(k, "diskboard", (12, 90.6, z0 + 3.2), (0, 1, 0), (1, 0, 0), 96, 100)
    bx(k, x1 - 1, x1 + 0.4, 52, 92, z0 + 5, z0 + 12, "ink")
    for a, b in ((53, 68), (71, 81), (84, 91)):
        bx(k, x1 + 0.4, x1 + 0.5, a, b, z0 + 6.4, z0 + 10, "hole")
    for y, s in ((y0, -1), (y1, 1)):  # guide screws, steel in a blue rubber ring
        for x in (-46, 14, 55):
            k.at(x, y, z0 + 13, rx=90 if s < 0 else -90).tube(
                [(4.6, -0.5), (4.6, 1.6), (3.4, 1.8)], "bluering", "z", 14
            )
            k.at(x, y, z0 + 13, rx=90 if s < 0 else -90).tube(
                [(3.2, 1.0), (3.2, 2.4), (2.4, 2.7), (1.4, 2.7), (1.3, 1.6, "hole")], "tin", "z", 12
            )
    return [*out, k.make("bits_disk", m["inside"])]


def latch(m, arts):
    """Green plastic plate on the drive cage that locks the drives, with three springy fingers and grips."""
    y0, y1, z0, z1 = 77.5, 146.0, 246.0, 352.0
    ob = slab("latch", 75.2, 77.0, y0, y1, z0, z1, None, 0.0)
    cuts = []
    for z in (336.5, 292.5, 257.5):  # a finger points to the rear, free on three sides
        cuts.append(
            geo.prism(
                "c",
                [
                    (104, z + 4.2),
                    (132, z + 5.6),
                    (132, z - 5.2),
                    (104, z - 4.0),
                    (104, z - 2.4),
                    (127, z - 2.6),
                    (127, z + 2.6),
                    (104, z + 2.4),
                ],
                "x",
                60,
                90,
                None,
            )
        )
    for y in (89, 129):
        cuts.append(slab("c", 60, 90, y - 4.4, y + 4.4, 306, 319, None))
        cuts += [slab("c", 60, 90, y + q - 1.2, y + q + 1.2, 269, 274, None) for q in (-3, 3)]
    geo.cut(ob, cuts)
    out = [ob]
    for z in (312.5, 272.5):  # grips
        out.append(geo.prism("grip", geo.rrect(20, 5, 2.4, 4, 109, z), "x", 76.8, 80.0, None, 0.7, 2))
    for z in (336.5, 292.5, 257.5):
        out.append(slab("nib", 72.5, 79, 121, 127, z - 2.4, z + 2.4, None, 0.6))
    out.append(slab("nib", 75.2, 78, 107, 113, z1, z1 + 5, None, 0.6))
    for y in (89, 129):
        out.append(slab("nib", 75.2, 76.2, y - 2.4, y + 2.4, 306, 316, None, 0.0))
    return [dye(o, arts, m, "latch") for o in out]
