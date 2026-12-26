"""What the open front doors show: blower door, cover of card cage 1, two SCSI boxes, power box with two offline switchers.
Places from rack-rols.jpg with its camera solved (tyo/onyx), the strip and flap over cage 1 from rack-rcc1.jpg."""

import math

import geo

from machines.onyx_shape import captive, hinge_frame, label, pan, plate, screws, slab

P = 150.0  # depth of the plane the ears lie in: just before the frame, whose edges they cover


def wire_ring(m, x, z, r, y, wire=1.5, n=24, k=5):
    loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        q = [(r + wire * math.cos(2 * math.pi * j / k), wire * math.sin(2 * math.pi * j / k)) for j in range(k)]
        loops.append([(x + d * math.cos(a), y + e, z + d * math.sin(a)) for d, e in q])
    ob = geo.loft("pull_ring", loops, m["steel"], False, False, True)
    geo.shade(ob, math.radians(80))
    return ob


def blower(m, arts):
    """Sheet over card cage 1 with the embossed blower access door and the slot strip."""
    z = m["zinc"]
    out = [pan("blower_panel", -221, 221, 1190, 1478, P, 8, z), pan("blower_door", -175, 176, 1252, 1466, P - 5, 5.5, z, r=3, corner=4, t=0.8)]
    out.append(label(m, arts, "slots_front", 408, -4, P - 0.25, 1201))
    out += [pan("cage1_flap", -219, 219, 1158, 1188, P - 5, 10, m["grey"], r=1.5), *screws(m, [(-206, 1173), (206, 1173)], P - 5, 4)]
    return out + screws(m, [(x, z) for x in (-212, 212) for z in (1240, 1350, 1470)], P)


def cage1(m, arts):
    c = m["chromate"]
    out = [pan("cage1_cover", -219, 220, 750, 1155, P - 4, 12, c, r=1.5)]
    out.append(slab("cage1_vent", -76, 205, P - 4.5, P - 3.6, 902, 928, m["meshz"]))
    out.append(geo.cylinder("cage1_hinge", 3, -219, 220, "x", m["steel"], (P - 3, 747), 10))
    out += screws(m, [((u / 2 - 360), 757) for u in (350, 543, 735, 927, 1122)], P - 4, 2.6)
    return out + screws(m, [(x, zz) for x in (-211, 212) for zz in (860, 1010, 1146)], P - 4, 2.6)


def scsi(m, arts, n, z0, z1):
    """SCSI box with its lid shut: light ears, sheet lid hinged at the bottom, hollow body."""
    zinc, name = m["zinc"], f"scsi_box_{n}"
    out = [plate(name + "_ears", -245, 238, z0, z1, P - 2, P, 9, m["grey"])]
    out.append(pan(name + "_lid", -219, 214, z0 + 3, z1 - 4, P - 7, 5, zinc, r=1.5))
    out += [slab(name + "_slot", -125, -75, P - 7.4, P - 6.5, z0 + 7, z0 + 10.5, m["black"]), geo.cylinder(name + "_hinge", 2.6, -219, 214, "x", m["steel"], (P - 5, z0 + 2.6), 8)]
    for x0, x1 in ((121, 156), (160, 192)):  # second row of slots, lower right, with light tongues in them
        out += [slab(name + "_slot", x0, x1, P - 7.3, P - 6.5, z0 + 6, z0 + 11, m["black"]), slab(name + "_slot", x0 + 1, x1 - 1, P - 7.6, P - 6.5, z0 + 7.6, z0 + 10.6, m["grey"])]
    for x in (-233, 228):
        out.append(geo.cylinder(name + "_hole", 5.4, P - 2.3, P - 1, "y", m["black"], (x, z0 + 63), 20))
    for x in (-217.2, 211.6):  # broken line of the fold down both edges
        out.append(label(m, arts, "dashes", 160, x, P - 7.25, (z0 + z1) / 2, turn=1, h=1.8))
    out.append(label(m, arts, "blank", 76, -3, P - 7.25, z1 - 25, h=21))
    for x, zz in ((204, z1 - 12), (204, z0 + 15), *(((-210, z1 - 12),) if n == 2 else ())):
        out += captive(m, arts, x, zz, P - 7, r=5.4, n=10)
    out += screws(m, [(-3, z1 - 9), (-205, z1 - 26), (200, z1 - 27), (-205, z0 + 26), (200, z0 + 31), (-3, z0 + 28), (-150, z0 + 9), (-136, z0 + 9), (162, z0 + 15), (178, z0 + 15)], P - 7, 2.2, 1.0, n=8)
    body = pan(name, -216, 211, z0 + 5, z1 - 6, 640, 460, zinc, sign=1, r=1.0, corner=1)
    return [*out, body]


def power(m, arts):
    zinc, y = m["zinc"], P - 4
    out = [plate("power_supply", -256, 254, 52, 297, y, y + 3, 8, zinc)]
    out.append(pan("power_supply", -214, 214, 58, 290, 640, 640 - y - 3, zinc, sign=1, r=1, corner=1))
    def x(u):
        return u / 2 - 360

    def z(v):
        return 1000 - v / 2

    for n, (u0, u1, g0, g1) in enumerate(((528, 800, 563, 763), (803, 1080, 838, 1040)), 1):
        out.append(plate("switcher_gap", x(u0) - 0.7, x(u1) + 0.7, 61.3, 291.7, y - 0.3, y, 5, m["edge"]))
        out.append(plate(f"switcher_{n}", x(u0), x(u1), 62, 291, y - 1.6, y, 5, m["zinc"]))
        out.append(slab(f"switcher_{n}_grille", x(g0), x(g1), y - 2.3, y - 1.4, z(1825), z(1472), m["meshz"]))
    for a, b in ((-16.6, 271.3), (149.7, 276.6)):
        out.append(wire_ring(m, a, b, 14, y - 5.5))
    # screws, each where rack-rols.jpg shows it: captive ones with washers, then plain ones
    for a, b in ((-80.4, 288.6), (21.1, 287.6), (-40.6, 267.7), (19.1, 267.3), (-85.7, 249.9), (-86.2, 184.4), (26.7, 174.6), (-88.1, 85.3), (25.8, 100.6), (-31.0, 66.4), (60.1, 287.5), (159.9, 287.8), (99.1, 268.4), (158.3, 267.3), (54.3, 251.0), (52.7, 182.8), (165.6, 174.1), (52.5, 84.8), (165.2, 100.0), (108.8, 65.8), (-222.5, 286.7), (-119.6, 287.5)):
        out += captive(m, arts, a, b, y - (1.6 if a > -100 else 0), r=6.4, n=10)
    for u, name in ((737, "ac_1"), (757, "dc_1"), (1013, "ac_2"), (1035, "dc_2")):
        lens = geo.cylinder("switcher_led", 3.4, y - 2.8, y - 2.2, "y", m["black"], (x(u), z(1812)), 14)
        lens["control"] = f"lamp_{name}_normal"
        out.append(lens)
    # mains switch on its own plate
    a, b, c, d = x(1085), x(1170), z(1638), z(1520)
    out += [plate("power_switch_plate", a, b, c, d, y - 1.4, y, 3, m["grey"]), slab("power_switch", x(1110), x(1148), y - 5, y - 1, z(1600), z(1528), m["black"], 1)]
    rock = geo.hull("power_switch", [(x(1114), y - 5, z(1596)), (x(1144), y - 5, z(1596)), (x(1144), y - 5, z(1532)), (x(1114), y - 5, z(1532))],
                    [(x(1114), y - 9.5, z(1594)), (x(1144), y - 9.5, z(1594)), (x(1144), y - 5.6, z(1534)), (x(1114), y - 5.6, z(1534))], m["black"])  # fmt: skip
    out.append(rock)
    out += screws(m, [(a + 4, c + 5), (b - 4, c + 5), (a + 4, d - 5), (b - 4, d - 5), ((a + b) / 2, c + 5), ((a + b) / 2, d - 3)], y - 1.4, 2.4, 1.2, n=8)
    out.append(label(m, arts, "rock", 9, x(1129), y - 8.3, z(1564)))
    return out + screws(m, [(-246.3, 286.0), (-247.7, 219.7), (-248.3, 87.2), (-171.7, 67.6), (244.0, 284.2), (243.7, 218.7), (243.3, 153.1), (242.3, 85.8), (218.7, 67.0), (194.1, 250.1), (217.9, 251.0), (193.6, 174.4), (217.2, 174.9), (179.0, 67.1), (180.1, 135.5)], y, 2.8, 1.4, n=8)


def hinges(m):
    """Frame halves of the four cast hinges, hidden while the doors are shut."""
    return [ob for z in (120, 765, 1010, 1520) for ob in hinge_frame(m, -1, z)]
