"""Rear wall of the CBM 8032's pan: edge connectors, inlet, fuse, switch, labels; the IEEE-488 cable and the mains cords.
x is to the right seen from the front, so from behind the row runs from high x to low x."""

import geo
from machines import cbm8032_kit as kit
from machines.cbm8032_case import REAR

P, BOARD = 3.96, 13.6
# name: slot x0, x1; first contact, count, key slits after contact number
PORTS = {
    "cassette": (141.0, 194.0, 178.5, 6, (2,)),
    "user": (54.0, 132.0, 115.9, 12, (1, 10)),
    "ieee": (-33.0, 43.0, 30.3, 12, (2, 9)),
}
IEEE = 30.3 - 5.5 * P


def openings(pan):
    for x0, x1, *_ in PORTS.values():
        pts = geo.rrect(x1 - x0, 17.6, 1.0, 2, (x0 + x1) / 2, 11.2)
        geo.cut(pan, [geo.prism("c", pts, "y", REAR - 6, REAR + 6, None)])
    geo.cut(pan, [geo.box("c", (28.6, 12, 21), (-115, REAR, 18), None, 0)])


def tongues(m):
    """Edges of the main board in the slots: chamfered shoulders, key slits, contacts on both faces."""
    o, tip = [], REAR - 1.2
    for x0, x1, c0, n, slits in PORTS.values():
        a, b = c0 - P * (n - 1) - 2.9, c0 + 2.9
        cuts = sorted([a, b] + [c0 - P * (s - 0.5) for s in slits])
        for i, (p, q) in enumerate(zip(cuts, cuts[1:], strict=False)):
            p, q = p + (0.8 if i else 0), q - (0.8 if i < len(cuts) - 2 else 0)
            pts = [(p, tip - 11), (q, tip - 11), (q, tip - 1), (q - 1, tip), (p + 1, tip), (p, tip - 1)]
            o.append(geo.prism("fill_tongue", pts, "z", BOARD, BOARD + 1.6, m["pcb"]))
        for i in range(n):
            o.append(geo.box("fill_contact", (2.3, 9.8, 1.76), (c0 - P * i, tip - 4.86, BOARD - 0.08), m["edge"], 0))
        o.append(geo.box("fill_board", (x1 - x0 + 6, 30, 1.6), ((x0 + x1) / 2, tip - 26, BOARD), m["pcb"], 0))
    for size, at in (((242, 42, 0.5), (80, REAR - 23, 1.3)), ((242, 42, 0.5), (80, REAR - 23, 25)), ((242, 0.5, 24), (80, REAR - 44, 1.3)),
                     ((0.5, 42, 24), (-41, REAR - 23, 1.3)), ((0.5, 42, 24), (201, REAR - 23, 1.3))):  # fmt: skip
        o.append(geo.box("fill_dark", size, at, m["void"], 0))
    return o


def fittings(m, arts):
    y = REAR
    o = []
    for x in (136.5, 48.5):  # bare metal of the bridges between the slots, each with its hole
        b = geo.box("bridge", (9.6, 0.5, 18.2), (x, y + 0.1, 2.1), m["steel"], 0)
        geo.cut(b, [geo.cylinder("c", 1.6, y - 3, y + 3, "y", None, (x - 0.4, 11.6), 12)], m["void"])
        o.append(b)
        o.append(geo.box("fill_dark", (4, 0.3, 4), (x - 0.4, y - 0.4, 9.6), m["void"], 0))
    o += kit.stud(m, -42, y, 22)
    o += [kit.screw(m, -84.8, y, 25.5, 4.0, 15), kit.screw(m, -193, y, 25, 3.6, 40), kit.screw(m, -95, y, 28, 3.8, 35), kit.screw(m, -135.3, y, 28, 3.8, 5)]
    o += kit.inlet(m, -115, y, 28.5, m["white"], "blade")
    o += kit.fuse(m, -153, y, 24.0)
    o += kit.rocker(m, -175.3, y, 31.5)
    s = y + 0.12
    for n, w, h, r, x, z, t in (("plate8032", 66, 45, 2.6, 19.0, 49.5, -0.6), ("ul", 53.5, 34, 3.0, -59.6, 53.0, -3.0),
                                ("fuse", 52.5, 31, 2.6, -124.6, 65.0, -1.0), ("caution", 59, 23, 0.3, 157.0, 59.0, 0.6), ("fcc", 90, 22, 0.3, 148.8, 35.4, -0.6)):  # fmt: skip
        o.append(kit.label(m, arts, n, w, h, r, (x, s + (0.1 if n == "caution" else 0), z), t))
    return o


def bottom(m, arts):
    """Perforated fields of the pan's bottom, drawn; bolts of transformer and board."""
    o = []
    for n, y0, h in (("perf1", 139.2, 121), ("perf2", 290, 144)):
        o.append(geo.decal("p", h, 45, (-45.4, y0 + h / 2, -0.1), (0, 1, 0), (1, 0, 0), m["plate"], arts[n][0]))
    for x, y in ((-32.5, 273), (-127, 211), (-127.6, 240.5), (-128, 294), (-179, 291), (-97, 334), (-186, 350), (-186, 427), (-96, 428), (186, 117), (-59.5, 117)):  # fmt: skip
        o.append(geo.cylinder("bolt", 3.6, -1.8, 0.2, "z", m["steel"], (x, y), 6))
    return o


# --- cables -----------------------------------------------------------------


def edge_hood(m):
    """Card-edge plug on the IEEE-488 edge: turquoise insert, flat grey hood with an ear at each end, cable out of the middle."""
    y, z = REAR - 1.0, BOARD + 0.8

    def lp(w, h, r, d):
        return geo.xz(geo.rrect(w, h, r, 2, IEEE, z), d)

    ob = geo.loft("hood", [lp(73.6, 12.6, 0.8, y + 1.8), lp(74.4, 13.4, 1.2, y + 2.2), lp(74.4, 13.4, 1.2, y + 11.9), lp(73.6, 12.6, 0.8, y + 12.3)], m["hood"])
    geo.cut(ob, [geo.cylinder("c", 1.7, y - 2, y + 20, "y", None, (IEEE + s * 32.6, z), 10) for s in (-1, 1)], m["dark"])
    o = [ob, geo.box("insert", (57, 9.5, 11), (IEEE, y - 2.6, z - 5.5), m["teal"], 0.8, 1)]
    o.append(geo.loft("hood", [lp(54, 14.4, 2.4, y + 11), lp(54, 14.4, 2.4, y + 18), lp(52, 14, 3, y + 21), lp(45, 13, 3, y + 23), lp(35, 13, 3, y + 24.5),
                               lp(28, 13, 3, y + 27), lp(25, 13, 3, y + 33), lp(16, 12.4, 5, y + 36), lp(14, 12, 5, y + 42), lp(12, 11, 5, y + 43)], m["hood"]))  # fmt: skip
    return o, (IEEE, y + 40, z)


LEAD = 4.5


def ieee_path(a, sock):
    """Way of the IEEE-488 cable: leaves the drive's plug sideways, away from the computer, and comes back behind the drive."""
    z = LEAD - 13.0
    x, y, h = sock
    return [a, (a[0], a[1] + 20, a[2] - 2), (a[0] + 6, a[1] + 54, z + 5), (a[0] + 40, a[1] + 88, z), (150, 650, z), (260, 668, z), (420, 640, z), (x - 110, y + 142, z),
            (x - 30, y + 128, z), (x + 14, y + 100, z + 3), (x + 34, y + 68, z + 26), (x + 40, y + 38, h - 42), (x + 34, y + 14, h - 12), (x + 16, y + 1, h - 1), (x, y, h)]  # fmt: skip


def mains_path(q):
    z = 3.6 - 13.0
    return [q, (q[0], q[1] + 14, q[2] - 3), (q[0] - 4, q[1] + 40, z + 6), (-134, 610, z), (-176, 668, z), (-240, 690, z), (-296, 660, z),
            (-300, 590, z), (-262, 562, z + 5), (-236, 559, 0), (-222, 559, 0)]  # fmt: skip


def cables(m, sock, inl):
    """IEEE-488 cable from the computer to the drive's plug, and the two mains cords. `sock` = cable end of the drive's plug,
    `inl` = middle of the drive's inlet rim, both in the measuring frame."""
    f = -13.0
    o, a = edge_hood(m)
    pts = ieee_path(a, sock)
    r = LEAD
    o.append(geo.tube("ieeecable", pts, r, m["lead"], 10, 4))
    r = 3.6
    z = f + r
    p, q = kit.c13(m, -115, REAR + 3.0, 28.5)
    o += p
    o.append(geo.tube("mains", mains_path(q), r, m["cord"], 8, 4))
    o += kit.nema(m, (-218, 559, f), 180)
    p, q = kit.c13(m, *inl)
    o += p
    x = q[0]
    y = q[1]  # under the hanging IEEE-488 cable, out past the drive's side
    o.append(geo.tube("mains", [q, (x, y + 14, q[2] - 3), (x + 12, y + 38, z + 6), (x + 56, y + 52, z), (x + 122, y + 30, z), (x + 190, y + 6, z), (x + 246, y + 10, z + 3),
                                (x + 288, y + 14, f + 13), (x + 302, y + 14, f + 13)], r, m["cord"], 8, 4))  # fmt: skip
    o += kit.nema(m, (x + 306, y + 14, f), 180)
    return o
