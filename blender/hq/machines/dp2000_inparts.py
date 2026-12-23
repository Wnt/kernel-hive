"""Sheet metal, power supply, drives and cables inside the Compaq Deskpro 2000 desktop, in the frame of dp2000_unit.py.
Measured in photos whose cameras were solved from the board's screws and the case: dp2000.sources.md, "Inside".
"""

import math

import geo

from machines import dp2000_layout as lay
from machines.dp2000_boards import RISER, Kit, spot, torx
from machines.gateway_units import slot_hole
from machines.ibm5160_boards import smooth

TOP = 122.0  # under the cover: the flanges of the frame
OUT = (45.0, 287.0, 78.0)  # where the leads leave the supply
PSU = (46.0, 212.0, 275.0, 421.6, 5.6, 101.0)


def small_head(k, z=0.0, r=3.8):
    """Flat Torx head, 1.6 mm high."""
    k.tube([(r, z), (r, z + 0.7), (r * 0.7, z + 1.6)], "screwhead", "z", 12)
    k.tube([(r * 0.42, z + 1.62), (r * 0.4, z + 1.63)], "shadow", "z", 6)


def outward(k, x, y, z, way):
    """Kit placed so that its z runs along x or y."""
    return k.at(x, y, z, *{"-x": (0, -90, 0), "+x": (0, 90, 0), "+y": (0, 0, -90), "-y": (0, 0, 90)}[way])


def bay(m):
    """Open frame of the two 5.25-inch places, one with the pan; the rear edge of its roof is cut away like a trapeze."""
    c = m["bare"]
    roof = geo.prism("bay", [(39, 34), (193, 34), (193, 205), (184, 205), (163, 156), (155, 150), (86, 150), (78, 156), (54, 205), (39, 205)], "z", 118, 119, c, 0)  # fmt: skip
    geo.cut(roof, [geo.cylinder("s", 4.1, 110, 125, "z", None, q, 16) for q in ((119, 65), (118, 130))], c)
    out = [roof]
    for x in (39.0, 192.0):
        w = geo.prism("baywall", [(34, 5), (165, 5), (205, 60), (205, 118.2), (34, 118.2)], "x", x, x + 1, c, 0)
        cuts = [slot_hole("x", y, z, 2.0, x - 5, x + 5, 5, False) for y in (62, 104, 146) for z in (50, 70, 92, 108)]
        geo.cut(w, cuts, c)
        out.append(w)
    for y in (63, 128):  # hooks over the flange of the drive cage
        out.append(geo.box("hook", (19, 15, 1.0), (55, y, 121.0), c, 0))
        out.append(geo.box("hook", (1.0, 15, 3.0), (64, y, 118.6), c, 0))
    return out


def front_plate(m):
    c = m["bare"]
    ob = geo.box("frontplate", (445, 0.9, 107.8), (0, 33.35, 15.4), c, 0)
    cuts = [geo.prism("s", geo.rrect(104, 62, 1.5, 2, -18.8, 86.5), "y", 25, 40, None)]
    cuts.append(geo.prism("s", geo.rrect(152, 82, 1.5, 2, 115.5, 77.0), "y", 25, 40, None))
    cuts.append(geo.prism("s", geo.rrect(14, 22, 1, 2, 209.6, 100.3), "y", 25, 40, None))
    cuts += [slot_hole("y", x, z, 1.7, 25, 40, 11.5, False) for x in (-177, -146, -115) for z in range(22, 116, 6)]
    cuts += [slot_hole("y", x, z, 1.6, 25, 40, 8, False) for x in (-56, -30, -4, 20) for z in range(22, 52, 6)]
    geo.cut(ob, cuts, c)
    return ob


def chassis(m, arts):
    """What the closed model does not show of the frame."""
    c = m["bare"]
    out = [front_plate(m), *bay(m)]
    rail = [(-222, 33.8), (222, 33.8), (222, 46), (196, 46), (196, 56), (184, 56), (184, 46), (34, 46), (30, 55), (-6, 55), (-10, 46), (-48, 46), (-60, 57), (-94, 57), (-100, 46), (-150, 46),
            (-150, 54), (-172, 54), (-172, 46), (-222, 46)]  # fmt: skip
    out.append(geo.prism("rail", rail, "z", TOP, TOP + 0.9, c, 0))
    rear = [(-222, 422.2), (-222, 403), (-96, 403), (-92, 398), (-58, 398), (-54, 403), (-2, 403), (8, 397), (24, 397), (34, 408), (222, 408), (222, 422.2)]  # fmt: skip
    out.append(geo.prism("rearflange", rear[::-1], "z", TOP, TOP + 0.9, c, 0))
    for s in (-1, 1):  # corner posts
        out.append(geo.box("post", (0.9, 17, 96), (s * 222, 42, 26), c, 0))
        out.append(geo.box("post", (0.9, 14, 96), (s * 222, 415.2, 26), c, 0))
    k = Kit(arts)
    k.picture("battcaution", (124, 92.5, 119.06), (1, 0, 0), (0, 1, 0), 104, 34)
    for a, h in lay.HOLES:
        x, y, _ = spot(a, h)
        k.at(x, y, 5.2).tube([(9, 0), (4.6, 14.2), (4.4, 15.1), (2.0, 15.2, "shadow"), (1.9, 15.2)], "zinc", "z", 16)
    x, y, _ = spot(*lay.GUIDE)
    k.at(x, y, 5.2).tube([(1.5, 0), (1.5, 14), (0.9, 15)], "zinc", "z", 8)
    small_head(k.at(16, 402, TOP + 0.9))
    for x in (-86, -78):  # spare screws for drives, kept in the front
        for z in (84, 95, 106):
            torx(outward(k, x, 33.9, z, "+y"), 2.7)
    k.at(197, 235, 5.2).box(24, 17, 20, "foam")
    k.box(9, 6, 4, "tie", z=20)
    k.box(9, 2, 6, "tie", y=2, z=24)
    return [*out, k.make("bits_chassis", m["inside"])]


def cover_inside(m, arts):
    k = Kit(arts)
    k.picture("coverlabel", LABEL, (1, 0, 0), (0, -1, 0), 113, 126)
    return [k.make("bits_coverlabel", m["inside"])]


LABEL = (-120.0, 250.0, 125.6)


def guide(m, arts):
    """Beige moulding that carries the front ends of long cards; its round grille could take a second fan."""
    k = Kit(arts)
    x0, x1, z0, z1, y0, y1 = -194.0, -99.0, 12.0, 115.0, 47.0, 67.0
    cx, cz, r, n = (x0 + x1) / 2, 63.5, 40.0, 32
    ring, out = [], []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        c, s = math.cos(t), math.sin(t)
        q = min((x1 - cx) / abs(c), ((z1 if s > 0 else z0) - cz) / s if s > 0 else (z0 - cz) / s)
        ring.append((cx + r * c, cz + r * s))
        out.append((cx + q * c, cz + q * s))
    for corner in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):  # pull the nearest point into each corner
        i = min(range(n), key=lambda j: math.dist(out[j], corner))
        out[i] = corner
    k.at()
    a, b, c, d = (k._add([(x, y, z) for x, z in q]) for q, y in ((ring, y1), (out, y1), (ring, y1 - 3), (out, y1 - 3)))
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, b + i, b + j, a + j][::-1], "guide")
        k.poly([c + i, d + i, d + j, c + j], "guide")
        k.poly([a + i, a + j, c + j, c + i][::-1], "guidedark")
    deep = y1 - y0
    for x in (x0 + 1, x1 - 1):
        k.at(x, (y0 + y1) / 2, z0).box(2, deep, z1 - z0, "guide", floor=True)
    k.at(cx, (y0 + y1) / 2 - 0.2, z0).box(x1 - x0 - 4, deep - 0.6, 2, "guide", floor=True)
    for x, w in ((-184, 16), (-134, 25), (-108, 18)):
        k.at(x, (y0 + y1) / 2 - 0.2, z1 - 2).box(w, deep - 0.6, 2, "guide", floor=True)
    k.at(cx, y1 - 4, z1 - 1.9).box(x1 - x0 - 4, 7, 1.6, "guide", floor=True)
    for x in (-180, -113):  # feet
        k.at(x, y1 - 3, 5.3).box(14, 5, 7, "guide", floor=True)
    for q in (33.5, 27.0, 20.5):
        k.at()
        pts = [
            (cx + q * math.cos(2 * math.pi * i / 28), y1 - 1.5, cz + q * math.sin(2 * math.pi * i / 28))
            for i in range(29)
        ]
        k.wire(pts, 1.5, "guide", 5)
    k.at(cx, y1 - 3, cz, 0, 0, -90).tube([(14, 0), (14, 3)], "guide", "z", 24)
    for t in (45, 135, 225, 315):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        k.at(cx + 27 * c, y1 - 1.5, cz + 27 * s, 0, -t, 0).box(28, 2.6, 4.4, "guide", z=-2.2, floor=True)
    for x, s in ((x0 + 4, 1), (x1 - 4, -1)):  # combs between which the cards slide
        for z in (34, 46, 56, 67, 77, 88, 98, 108):
            k.at(x, y1 + 8, z).box(8, 16, 3.0, "guide", floor=True)
            k.at(x + s * 2, y1 + 22, z).box(4, 12, 3.0, "guide", taper=0.8, floor=True)
        k.at(x - s * 3, y1 + 8, z0 + 8).box(2, 16, 95, "guide", floor=True)
    return [k.make("bits_guide", m["inside"])]


def battery(m, arts):
    """External battery stuck to the grille, with its lead to pins E9."""
    k = Kit(arts)
    k.at(-146, 67.6, 64).box(23, 24, 31, "packblack", y=12, taper=0.6, floor=True)
    k.box(23.2, 1.2, 31.2, "wblack", y=8, floor=True)
    e = spot(lay.EROW[0] + 10.2, lay.EROW[1])
    k.at(e[0], e[1], 25.0).box(3.0, 10.4, 13, "wblack", floor=True)
    for s, c in ((-1, "wred"), (1, "wblack")):
        k.at().lead([(-157, 78 + s, 82), (-164, 80 + s, 76), (-174, 90 + s, 60), (-190, 98 + s, 52), (-202, 103 + s, 48), (e[0], e[1] + 1.2 * s, 37)], 0.75, c, 5, 6)  # fmt: skip
    return [k.make("bits_battery", m["inside"])]


# --- supply ---------------------------------------------------------------------------------


def supply(m, arts):
    """Case of the supply. Fan, mains inlet and voltage switch come from the closed model and sit in its rear wall."""
    c = m["bare"]
    x0, x1, y0, y1, z0, z1 = PSU
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    ob = geo.box("psubody", (x1 - x0, y1 - y0, z1 - z0), (*mid, z0), c, 0)
    geo.cut(ob, [geo.box("s", (x1 - x0 - 2, y1 - y0 - 2, z1 - z0 - 2), (*mid, z0 + 1), None, 0)], m["dark"])
    holes = [
        geo.cylinder("s", 44.6, y1 - 5, y1 + 5, "y", None, (158.4, 53.2), 40),
        geo.prism("s", geo.rrect(28.8, 21.8, 2, 2, 84.4, 78.0), "y", y1 - 5, y1 + 5, None),
        geo.prism("s", geo.rrect(20.4, 9.8, 1, 2, 84.4, 53.2), "y", y1 - 5, y1 + 5, None),
        geo.prism("s", geo.rrect(8, 14, 3.4, 3, 200, 50), "y", y0 - 5, y0 + 5, None),  # the leads of the mains switch
    ]
    geo.cut(ob, holes, c)
    k = Kit(arts)
    k.picture("supply", (143.5, 345.6, z1 + 0.06), (0, -1, 0), (1, 0, 0), 101, 96)
    k.picture("supply2", (77.6, 383, z1 + 0.06), (0, -1, 0), (1, 0, 0), 48, 25)
    k.picture("vents", (x0 - 0.06, 348, 53.5), (0, -1, 0), (0, 0, 1), 134, 90)
    k.at(129, y0 - 0.02, 54)
    for i in range(26):  # row of slots in the front wall
        for r in range(2):
            k.box(3.0, 0.1, 30, "vent", x=(i - 12.5) * 5.4 + 8, z=-36 + 38 * r, floor=True)
    for x, y in ((206, 308), (54, 330)):  # crossed screws of the lid
        k.at(x, y, z1).tube([(3.6, 0), (3.4, 1.4), (2.2, 2.0)], "steel", "z", 14)
        for w, d in ((3.6, 0.8), (0.8, 3.6)):
            k.box(w, d, 0.05, "shadow", z=2.0)
    for x, y in ((57, 301), (57, 409), (205, 330), (205, 398)):  # tabs of the lid
        k.at(x, y, z1).box(2.4, 6.4, 0.8, "zinc", taper=0.3)
    k.at(x0 - 1.8, OUT[1], OUT[2] - 13, 0, 0, 0).box(3.4, 20, 26, "wblack", floor=True)
    return [ob, k.make("bits_psu", m["inside"])]


ATX = ("worange", "worange", "worange", "wblack", "wblack", "wblack", "wred", "wred", "wred", "wblack", "wyellow", "wblue", "wblack", "wblack", "wgreen", "wred", "wred", "wblack", "wblack", "worange")  # fmt: skip


def main_lead(m, arts):
    """Wires with the plug for P1; which wire goes where in the plug is an ESTIMATE."""
    k = Kit(arts)
    a, h, ln, w = lay.POWER
    x, y, z = spot(a, h, 10.0)
    k.at(x, y, z, 90).box(ln - 1.4, w - 1.2, 13.0, "nylon", floor=True)
    for i, c in enumerate(ATX):
        col, row = i % 10, i // 10
        px, py = x + (row - 0.5) * 4.4, y + (col - 4.5) * 4.2
        t, r = 2 * math.pi * i / 20, 3.0 if i % 2 else 6.6
        dy, dz = r * math.cos(t), r * math.sin(t)
        k.at().lead([(OUT[0], OUT[1] + dy, OUT[2] - 4 + dz), (37, 289 + dy, 80 + dz), (26, 295 + dy, 84 + dz), (12 + dz * 0.3, 308 + dy * 0.8, 82 + dz * 0.6), (px + 3, py - (4.5 - col) * 1.6 - 3, 66), (px, py, z + 12)], 0.95, c, 5, 5)  # fmt: skip
    k.at(30, 293, 83).box(2.2, 14.4, 14.4, "tie", z=-7.2, floor=True)
    return [k.make("bits_mainlead", m["inside"])]


def four(k, way, end, step, axis, r=0.95):
    """Orange, two black and a red wire from the supply to a drive."""
    for i, c in enumerate(("worange", "wblack", "wblack", "wred")):
        o = i - 1.5
        e = [end[j] + o * step * axis[j] for j in range(3)]
        mid = [(x + o * 1.3, y + (i % 2) * 1.8, z + (1.8 if i in (1, 2) else 0)) for x, y, z in way]
        k.at().lead([(OUT[0], OUT[1] - 3 + 2 * o, OUT[2] + 7), *mid, e], r, c, 5, 6)


def drive_leads(m, arts):
    k = Kit(arts)
    four(k, [(35, 270, 88), (34, 236, 98), (36, 206, 104), (30, 188, 101)], (18.5, 176, 92), 2.5, (1, 0, 0), 0.8)
    k.at(18.5, 165.4, 88).box(12.4, 5.6, 8.4, "nylon", y=5, floor=True)
    four(k, [(34, 274, 80), (28, 252, 66), (0, 236, 58), (-36, 222, 58)], (-56, 199, 66), 5.08, (1, 0, 0))
    k.at(-56, 181.4, 62).box(21, 17, 7.6, "nylon", y=8.6, floor=True)
    k.at(34.4, 236, 95).box(6.6, 2.4, 6.6, "tie", floor=True)
    return [k.make("bits_driveleads", m["inside"])]


def switch(m, arts):
    """Mains switch in its black holder and the twisted pair to the supply."""
    k = Kit(arts)
    k.at(209, 34.6, 88).box(17, 15, 26, "wblack", y=7.6, floor=True)
    k.at(209, 34.4, 94).box(11, 1.6, 15, "chip", y=-0.6, floor=True)
    for s in (-1, 1):
        k.at(209 + 3.4 * s, 50, 99).box(4.6, 9, 7, "wred" if s < 0 else "wwhite", y=4, floor=True)
    path = smooth([(209, 58, 102), (213, 66, 92), (215, 90, 60), (213, 150, 44), (207, 200, 36), (201, 222, 45), (200, 235, 51), (200, 248, 52), (200, 262, 52), (200, 276, 52)], 9)  # fmt: skip
    for w in range(2):
        pts = []
        for j, q in enumerate(path):
            t = j * 1.0 + math.pi * w
            d = (path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)]).normalized()
            u = d.cross(geo.Vector((1, 0.2, 0.1))).normalized()
            pts.append(q + (u * math.cos(t) + d.cross(u) * math.sin(t)) * 1.1)
        k.at().wire(pts, 0.95, "wwhite", 5)
    return [k.make("bits_switch", m["inside"])]


# --- drives ---------------------------------------------------------------------------------


def cage(m, arts):
    """Removable cage of the two 3.5-inch drives, hooked to the large bay."""
    c = m["bare"]
    pts = [
        (-70, 115),
        (-70, 56),
        (31, 56),
        (31, 119.4),
        (62, 119.4),
        (62, 120.4),
        (30, 120.4),
        (30, 57),
        (-69, 57),
        (-69, 115),
    ]
    ob = geo.prism("cage", pts, "y", 36, 160, c, 0)
    cuts = [slot_hole("x", y, z, 1.4, -75, -65, 14, False) for y in (70, 126) for z in (74, 82, 96, 104)]
    cuts += [slot_hole("x", y, z, 1.9, 25, 36, 4, False) for y in (62, 104, 140) for z in (68, 98)]
    cuts += [geo.prism("s", geo.rrect(26, 34, 5, 3, x, 98), "z", 50, 60, None) for x in (-46, -12)]
    cuts += [geo.box("s", (12, 16.6, 6), (64, y, 117), None, 0) for y in (63, 128)]
    geo.cut(ob, cuts, c)
    k = Kit(arts)
    for y, z in ((96, 89), (134, 68)):
        torx(outward(k, -70, y, z, "-x"), 3.4)
    return [ob, k.make("bits_cage", m["inside"])]


def cage_screws(m, arts):
    k = Kit(arts)
    for x, z in ((-78, 62), (-78, 114), (37, 114)):
        torx(outward(k, x, 32.8, z, "-y"), 3.6)
        k.tube([(1.6, -7), (1.6, 0)], "steel", "z", 8)
    return [k.make("bits_cagescrews", m["inside"])]


def diskette(m, arts):
    """Diskette drive without a front of its own; how far it reaches behind the front is an ESTIMATE."""
    c = m["bare"]
    ob = geo.box("fdbody", (96, 122, 25), (-19.5, 86, 87), c, 0.6, 1)
    geo.cut(ob, [geo.box("s", (91, 14, 4.6), (-19.5, 24, 103), None, 0)], m["dark"])
    k = Kit(arts)
    k.at(-19.5, 60, 112).box(84, 3.2, 0.6, "zinc", taper=0.4)
    k.at(-19.5, 24.8, 91).box(16, 2.4, 3, "white", x=27, floor=True)
    k.picture("spare", (-20, 78, 112.08), (1, 0, 0), (0, 1, 0), 27, 12.5)
    k.picture("fdlabel", (-46, 114, 112.08), (1, 0, 0), (0, 1, 0), 33, 8)
    k.at(-18, 158, 90).box(92, 20, 1.4, "phenolic", floor=True)
    k.at(7, 147, 99, 0, 0, -90).tube(
        [(10.6, 0), (10.6, 9), (10.0, 9.4, "motorcap"), (10.0, 15.4), (8.8, 16.6)], "motor", "z", 24
    )
    for s in (-1, 1):
        torx(outward(k, 7 + 14 * s, 147.2, 103, "+y"), 2.6)
    k.at(7, 147.4, 92).box(36, 1.0, 17, "zinc", floor=True)
    k.at(-42, 153, 107).box(50, 13, 1.0, "zinc", floor=True)
    k.at(-42, 147.6, 98).box(50, 1.0, 10, "zinc", floor=True)
    for x in (-60, -24):
        torx(k.at(x, 152, 108), 2.6)
    k.at(-42, 158, 91.4).box(47, 7, 9, "wblack", floor=True)
    for x, y, w in ((0, 162, 4), (30, 160, 3), (-10, 164, 5)):
        k.at(x, y, 91.4).box(w, 2.4, 2, "resred", floor=True)
    for x, y, w, d in ((-20, 70, 60, 50), (10, 126, 24, 20)):
        k.at(x, y, 86.6).box(w, d, 0.4, "zinc", floor=True)
    return [ob, k.make("bits_diskette", m["inside"])]


def disk(m, arts):
    """Western Digital Caviar 23200 with its board downwards."""
    k = Kit(arts)
    k.at(-20.2, 104.5, 62).box(96.5, 147, 21, "casting", taper=0.7)
    k.at(-20.2, 104.5, 83).box(86, 132, 0.5, "steel", taper=1)
    k.picture("hdlabel", (-20.2, 108, 83.56), (1, 0, 0), (0, 1, 0), 78, 44.8)
    k.at(-20.2, 104.5, 58.4).box(94, 146, 3.7, "diskblack", floor=True)
    for x in (-62, 22):
        for y in (40, 166):
            k.at(x, y, 83).tube([(2.6, 0), (2.4, 1.0)], "steel", "z", 10)
    k.at(0, 178.4, 63).box(56, 1.2, 8.4, "wblack", floor=True)
    k.picture("hdpins", (0, 179.06, 67.2), (-1, 0, 0), (0, 0, 1), 56, 8)
    k.at(-56, 178.4, 62.4).box(21, 1.2, 8.6, "nylon", floor=True)
    for i in range(4):
        k.box(2.2, 0.2, 2.2, "steel", x=(i - 1.5) * 5.08, y=0.7, z=3.2, floor=True)
    k.at(-20, 90, 58.2).box(40, 34, 0.4, "edge", floor=True)
    for x, y, w in ((-30, 100, 20), (-6, 84, 14), (-40, 140, 12), (10, 130, 10)):
        k.at(x, y, 57.9).box(w, w, 0.6, "chip", floor=True)
    return [k.make("bits_disk", m["inside"])]


# --- cables ---------------------------------------------------------------------------------


def plug(k, at, n, way):
    """Ribbon plug on the board (way "z", its row along y) or on a drive (way "y", its row along x)."""
    ln = n * 1.27 + 6
    if way == "z":
        k.at(*at, 90).box(ln, 6.4, 11, "wblack", floor=True)
        k.box(ln - 1.5, 7.4, 1.6, "chip", z=7.0, floor=True)
    else:
        k.at(*at, 0, 0, -90).box(ln, 6.4, 11, "wblack", floor=True)
        k.box(ln - 1.5, 7.4, 1.6, "chip", z=7.0, floor=True)


def ribbons(m, arts):
    """Ribbon of the hard disk to P20 and of the diskette drive to P10."""
    hd, fd = Kit(arts), Kit(arts)
    x, y, back = (1, 0, 0), (0, 1, 0), (0.7, 0.7, 0)
    p = spot(*lay.IDE[0][:2], 9.4)
    plug(hd, p, 40, "z")
    plug(hd, (0, 179.4, 67.2), 40, "y")
    hd.at().twist([(0, 190.4, 67.2), (0, 197, 72), (0, 212, 80), (0, 246, 81), (0, 268, 78), (4, 282, 66), (4.5, p[1], 52), (p[0], p[1], p[2] + 10.5)], [x, x, x, x, (1, 0.25, 0), back, y, y], 50.8, "ribbon40", 5)  # fmt: skip
    p = spot(*lay.FLOPPY, 9.4)
    plug(fd, p, 34, "z")
    plug(fd, (-42, 161.8, 95.6), 34, "y")
    fd.at().twist([(-42, 172.8, 95.6), (-42, 182, 98), (-42, 206, 96), (-41, 244, 90), (-38, 272, 78), (-31, 290, 64), (-27.5, p[1], 50), (p[0], p[1], p[2] + 10.5)], [x, x, x, x, (1, 0.25, 0), back, y, y], 43.2, "ribbon34", 5)  # fmt: skip
    return [hd.make("bits_ide", m["inside"])], [fd.make("bits_fdcable", m["inside"])]


def lamps(m, arts):
    """Lead from P18 to the lamps behind the front."""
    k = Kit(arts)
    x, y, z = spot(*lay.LAMPS, 3.0)
    k.at(x, y, z).box(15.2, 3.0, 14, "wblack", floor=True)
    for i, c in enumerate(("wgreen", "wwhite", "wred")):
        o = (i - 1) * 1.7
        k.at().lead([(x + o * 2.4, y, z + 13.6), (x + o, y - 2, z + 24), (x - 5 + o, y - 14 + o, z + 34), (-88 + o, 62, 64 + o), (-86 + o, 50, 65 + o), (-80, 42, 65 + o)], 0.85, c, 5, 6)  # fmt: skip
    k.at(-79, 34.6, 59).box(9, 9, 12, "wblack", y=4.4, floor=True)
    k.at(-86.8, 56, 62).box(6, 2, 5, "tie", floor=True)
    return [k.make("bits_lamps", m["inside"])]


# --- riser brace ----------------------------------------------------------------------------


def brace(m, arts):
    """Pressed bar across the case that holds the riser board."""
    c = m["bare"]
    z = TOP + 0.95
    left = [(-91, 36), (-91, 196), (-84, 250), (-84, 416)]
    right = [(-65, 416), (-65, 246), (-73, 196), (-73, 36)]
    band = geo.prism("brace", [*right, *left], "z", z, z + 0.9, c, 0)
    geo.cut(band, [geo.cylinder("s", 3.6, 110, 130, "z", None, (-82.6, 67), 16)], c)
    k = Kit(arts)
    k.at()
    for line in (left, right):
        s = 0.5 if line is left else -0.5
        for (x0, y0), (x1, y1) in zip(line, line[1:], strict=False):
            lo, hi = max(min(y0, y1), 60), min(max(y0, y1), 394)

            def at(y, x0=x0, y0=y0, x1=x1, y1=y1):
                return x0 + (x1 - x0) * (y - y0) / (y1 - y0) + s

            k.poly_bar((at(lo), lo, z - 6), (at(hi), hi, z - 6), 0.9, 6.4, "zinc")
    k.at(-81.1, 317.8, 111).box(1.0, 146, 12, "zinc", floor=True)
    return [band, k.make("bits_brace", m["inside"])]


def brace_screws(m, arts):
    """Two screws of the bar and two of the riser board."""
    k = Kit(arts)
    for x, y in ((-75.7, 409), (-82.4, 44)):
        small_head(k.at(x, y, TOP + 1.85))
        k.tube([(1.6, -8), (1.6, 0)], "steel", "z", 8)
    return [k.make("bits_bracescrews", m["inside"])]


def riser_screws(m, arts):
    k = Kit(arts, RISER)
    for a, h in lay.R_HOLES:
        torx(k.at(a, h, 0.05), 3.2)
        k.tube([(1.5, -5), (1.5, 0)], "steel", "z", 8)
    return [k.make("bits_riserscrews", m["inside"])]
