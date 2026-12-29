"""What fills the case of the Sun Ultra 40 besides the board. Supply, fan tray, disks, drive module and DVD drive are the Ultra 45's;
drawn here are the two backplanes, the warning labels, the graphics card with its power lead, and all cables, which run otherwise.
Upright case frame of ultra45_case.py. Sources: ultra40.sources.md, "Inside".
"""

import math

import geo

from machines import ultra40_layout as lay
from machines import ultra45_units as sister
from machines.dc5800_units import bx, pic
from machines.ibm5160_boards import smooth
from machines.ultra45_board import Kit
from machines.ultra45_units import DISK_Z, bundle, disk, dvd, fan_tray, flat, side, slot_screw, supply

__all__ = ["DISK_Z", "Kit", "disk", "dvd", "fan_tray", "side", "slot_screw", "supply"]
EDGE_Y = lay.AT[1] - lay.W  # front edge of the board
CARD_Z = 150.4  # underside of the graphics card
PLUG = (26.0, 141.6)  # x and z of the power socket at the card's front end
LIP = (-79.9, -79.0, -143.0, -133.6, 63.2)  # partition edge with the slot numbers: x, x, y, y, lower end
LEAD_AT = (128, 120)  # where the lead lies on the table


def spot(px, py, high=0.0):
    """Place in the upright case of a point of the photo, `high` mm over the board."""
    a, h = lay.at(px, py, high)
    return lay.AT[0] - high, lay.AT[1] - a, lay.AT[2] + h


def edge_z(n):
    y0, y1 = lay.EDGE[n]
    return spot(1600, (y0 + y1) / 2)[2], (y1 - y0) / lay.K


def braid(k, pts, r, name, n=8, per=5):
    """Round braided sleeve; the print of the braid goes once round and once along for every stretch."""
    path, rows = smooth([geo.Vector(p) for p in pts], per), []
    k.at()
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        u = d.cross(geo.Vector((0.21, 0.32, 0.92))).normalized()
        v = d.cross(u).normalized()
        rows.append(
            k._add([p + (u * math.cos(math.tau * j / n) + v * math.sin(math.tau * j / n)) * r for j in range(n)])
        )
    u0, v0, u1, v1 = k.rects["n:" + name][0]
    for a, b in zip(rows, rows[1:], strict=False):
        for j in range(n):
            q, s0, s1 = (j + 1) % n, u0 + (u1 - u0) * j / n, u0 + (u1 - u0) * (j + 1) / n
            k.poly([a + j, a + q, b + q, b + j], [(s0, v0), (s1, v0), (s1, v1), (s0, v1)])


def shrink(k, p, q, r):
    """Piece of black heat-shrink tube from p to q."""
    k.at().lead([p, tuple((a + b) / 2 for a, b in zip(p, q, strict=True)), q], r, "ink", 10, 2)


# --- backplanes and what else stays in the case --------------------------------------------------------------


def fan_backplane(m, arts):
    """Board on the far wall that the fan tray plugs into: upright black socket, plug of its lead at the rear edge."""
    k = Kit(arts)
    y0, y1, z0, z1 = -129.5, -91.0, 341.0, 395.0
    sister.board(k, 66.4, y0, y1, z0, z1, "fanbp", "fanbp")
    bx(k, 65.2, 66.4, -118, -105.6, 347.6, 387.4, "ink")
    for a, b, c, d in ((-118, -116.8, 347.6, 387.4), (-106.8, -105.6, 347.6, 387.4), (-116.8, -106.8, 347.6, 348.8), (-116.8, -106.8, 386.2, 387.4)):  # fmt: skip
        bx(k, 60.8, 65.2, a, b, c, d, "ink")
    for i in range(8):
        for y in (-114.2, -109.4):
            bx(k, 61.4, 65.2, y - 0.4, y + 0.4, 351.4 + 4.6 * i, 352.2 + 4.6 * i, "gilt")
    for z in (374.0 + 2.6 * i for i in range(6)):
        bx(k, 65.4, 66.4, -96.0, -91.6, z - 0.4, z + 0.4, "tin")
    for y, z in ((-97.4, 390.2), (-97.4, 346.0)):
        k.at(66.4, y, z).tube([(4.0, -0.1), (4.0, -1.1), (2.4, -2.0), (1.0, -1.6)], "tin", "x", 14)
    extras(k)
    return [k.make("bits_fanbp", m["inside"])]


def extras(k):
    """Numbers on the partition's edge and the yellow label of the lower rail."""
    side(k, "rail", -79.98, -138.3, 220.6, 9.0, 314.4)
    side(k, "disks", -92.08, -207.0, 44.6, 108, 32)


def backplane(m, arts):
    """Green board of the four disks; the wide plug of the data cable and the white P3 stand on a tongue at the rear edge."""
    k = Kit(arts)
    sister.board(k, 71.0, -235, -143, 76, 218, "hdbp", "card_b")
    bx(k, 71.0, 72.6, -143, -131, 94, 200, "pcbg")
    for z in DISK_Z:
        zz = z + 5.4
        bx(k, 65.6, 71.0, -234, -190, zz - 2.6, zz + 2.6, "ink")
        for y in (-233.0, -191.0):
            bx(k, 63.4, 71.0, y - 2.2, y + 2.2, zz - 3.6, zz + 3.6, "ink")
        for a, b in ((-229.6, -211), (-208, -195)):
            bx(k, 65.5, 65.7, a, b, zz - 0.8, zz + 0.8, "tin")
    bx(k, 61.4, 71.0, -141, -130, 98, 158, "ink")
    bx(k, 61.4, 71.0, -142, -130, 172, 189, "white")
    for y, z in ((-150, 214), (-150, 80)):
        k.at(71.0, y, z).tube([(3.4, 0), (3.4, -1.2), (1.6, -2.2)], "tin", "x", 12)
    return [k.make("bits_hdbp", m["inside"])]


def io_module(m, arts):
    k = Kit(arts)
    side(k, "cables", -83.12, -211.0, 395.4, 98, 23.0)
    return [*sister.io_module(m, arts), k.make("bits_iolabel", m["inside"])]


# --- graphics card ----------------------------------------------------------------------------------------------


def card(m, arts):
    """Long card of the Quadro FX class with a flat black cooler, one slot high, and a six-pin power socket at its front end.

    The photo shows its edge and the cooler's outer side; the cooler's face, the blower and the back are an estimate.
    """
    k, z = Kit(arts), CARD_Z
    y1, y0, x1, x0 = 253.6, 40.4, 59.6, -38.0
    pic(k, "card", (x0 / 2 + x1 / 2, (y0 + y1) / 2, z), (0, 1, 0), (1, 0, 0), y1 - y0, x1 - x0)
    pic(k, "card_b", (x0 / 2 + x1 / 2, (y0 + y1) / 2, z + 1.6), (0, -1, 0), (1, 0, 0), y1 - y0, x1 - x0)
    k.at()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for p, q in zip(ring, [*ring[1:], ring[0]], strict=True):
        n = k._add([(*p, z), (*q, z), (*q, z + 1.6), (*p, z + 1.6)])
        k.poly([n + i for i in range(4)], "cardedge")
    a0, _ = lay.at(552, 1580)
    s1 = lay.AT[1] - a0 - 2
    s0 = s1 - 85
    for zz, d in ((z - 0.06, -1), (z + 1.66, 1)):
        pic(k, "fingers", ((x1 + 65.6) / 2, (s0 + s1) / 2, zz), (0, d, 0), (-1, 0, 0), s1 - s0, 65.6 - x1)
    bx(k, x1 - 0.1, 65.6, s0, s1, z + 0.02, z + 1.58, "cardedge")
    # cooler: smooth shroud behind, open fins in front, polished heat pipe along the outer edge
    low, top = z - 14.6, z - 2.4
    bx(k, x0 + 1.0, 46, 191.0, 243.0, low, top, "shroud")
    bx(k, x0 + 3.0, 46, 90.0, 191.0, top - 2.6, top, "shroud")
    bx(k, x0 + 9.0, 46, 90.0, 191.0, low, low + 1.0, "shroud")
    for i in range(20):
        y = 187.6 - 5.0 * i
        bx(k, x0 + 2.0, 44, y - 1.5, y + 1.5, low + 1.0, top - 2.6, "shroudl")
    k.at().wire(
        [(x0 + 1.2, 196, z - 5.0), (x0 + 0.6, 188, z - 5.4), (x0 + 0.6, 116, z - 5.4), (x0 + 1.6, 108, z - 5.0)],
        1.5,
        "steel",
        8,
    )
    k.at(4, 216, low, rx=180).tube(
        [(24, -0.4), (24, 0.5), (22.4, 0.6), (22.2, -0.2, "ink"), (9, -0.2, "ink"), (9, 0.4), (1, 0.6)],
        "shroudl",
        "z",
        32,
    )
    for j in range(22):  # blades of the blower
        t = math.tau * j / 22
        c, s = math.cos(t), math.sin(t)
        k.at().wire(
            [
                (4 + 10 * c, 216 + 10 * s, low - 0.1),
                (4 + 21 * math.cos(t + 0.3), 216 + 21 * math.sin(t + 0.3), low - 0.1),
            ],
            0.6,
            "shroudl",
            4,
        )
    for y, r, h in ((84.6, 5.0, 11.6), (75.0, 5.0, 11.6), (55.6, 4.2, 9.4)):  # cans at the outer edge
        for x in (x0 + 7, x0 + 19):
            k.at(x, y, z, rx=180).can(2 * r, h, "cap")
    bx(k, x0 + 6, x0 + 16, 61, 70, z - 6.4, z - 0.1, "chip")
    bx(k, 6, 16, 62, 72, z - 6.4, z - 0.1, "chip")
    for y in (170, 130, 100):
        bx(k, 48, 57, y - 6, y + 6, z - 1.4, z - 0.1, "chip")
    x, zz = PLUG
    bx(k, x - 6.6, x + 6.6, 41.0, 54.0, zz - 4.6, z - 0.1, "ink")
    bx(k, 38.4, 57.4, 238, 255.6, z - 9.4, z - 0.1, "ink")
    bx(k, -6.0, 13.0, 238, 255.6, z - 9.4, z - 0.1, "ink")
    bx(k, -30, -17, 242, 255.6, z - 9.4, z - 0.1, "ink")
    for a, b in ((40, 52), (-20, -10)):  # foot of the bracket
        bx(k, a, b, 247, 256.4, z + 1.7, z + 2.6, "steeld")
    bx(k, -33.6, -32.5, 256.0, 271.0, 138.6, 151.6, "steeld")
    bx(k, -33.6, -31.4, 256.0, 257.0, 138.6, 151.6, "steeld")
    return [k.make("bits_card", m["inside"])]


P4 = (1432, 1107, 44.0)  # the plug P4 in the photo and its height over the board
PAIR = ("wyellow", "wyellow", "ink", "ink")


def six(x, y, z, turn=0):
    """Four wire places at a six-pin plug, side by side."""
    return [(x + (2 if i % 2 else -2), y, z + (2 if i < 2 else -2)) for i in range(4)]


def card_lead(m, arts):
    """Lead with three ends: a mating half for the supply's P4, a plug in GFX2_PWR_IN on the board, a plug in the graphics card."""
    k = Kit(arts)
    x, y, z = spot(1376, 1107, P4[2])
    bx(k, x - 8.4, x + 8.4, y - 5.0, y + 6.6, z - 9.6, z + 9.6, "cap")
    root = [(x + (3 if i % 2 else -3), y + 6.6, z + (5 if i < 2 else -4)) for i in range(4)]
    zz, _ = edge_z("gfx2")
    gx, gy = lay.AT[0] - 5.4, EDGE_Y - 0.4
    bx(k, gx - 4.6, gx + 4.6, gy - 20, gy, zz - 4.8, zz + 4.8, "white")
    bx(k, gx - 6.4, gx - 4.6, gy - 17, gy - 3, zz - 1.6, zz + 1.6, "white")
    bend = spot(1302, 1050, 46)
    bundle(k, PAIR, [six(gx, gy - 20, zz), (gx - 4, gy - 28, zz - 6), spot(1665, 850, 22), spot(1610, 930, 38), spot(1450, 962, 50), spot(1330, 1000, 50), bend, (x, y + 16, z + 4), root], 0.95, 2.0, 5, 2)  # fmt: skip
    cx, cz = PLUG
    bx(k, cx - 6.2, cx + 6.2, 28.0, 40.0, cz - 4.4, cz + 4.4, "ink")
    bx(k, cx - 2, cx + 2, 30.0, 44.0, cz - 6.2, cz - 4.6, "ink")
    low = [(p[0], p[1], p[2] - 2) for p in root]
    bundle(k, PAIR, [low, (x, y + 17, z - 4), spot(1306, 1180, 46), spot(1370, 1300, 48), spot(1455, 1420, 49), spot(1492, 1540, 49), spot(1470, 1610, 48), (cx, 18, cz - 0.6), six(cx, 28.0, cz)], 0.95, 2.0, 5, 2)  # fmt: skip
    return [k.make("bits_lead", m["inside"])]


# --- cables -------------------------------------------------------------------------------------------------------


def power_leads(m, arts):
    """P1 and P2 to the board, P3 to the disks, P4 to the graphics card, each in its sleeve."""
    k = Kit(arts)
    x = lay.AT[0] - 6.6
    down = [(56, -62, 126), (55, -66, 90), (55, -66, 63.6)]
    knot = spot(1795, 1245, 16)
    for n, cols, ln in (("p1", sister.P1, 12), ("p2", sister.P2, 8)):
        z, long = edge_z(n)
        y1, y0 = EDGE_Y - 0.4, EDGE_Y - 21
        bx(k, x - 5.4, x + 5.0, y0, y1, z - long / 2 + 0.6, z + long / 2 - 0.6, "white")
        bx(k, x - 7.6, x - 5.4, y0 + 4, y1 - 2, z - 2.4, z + 2.4, "white")
        side(k, n, x - 5.46, (y0 + y1) / 2 - 4, z + 12, 9, 10.8)
        ends = [(x + (-2.1 if i < ln else 2.1), y0, z + (ln - 1) * 2.1 - 4.2 * (i % ln)) for i in range(2 * ln)]
        near = [(x + (-3 if i < ln else 3), y0 - 9, z + (ln - 1) * 2.0 - 4.0 * (i % ln) - 3) for i in range(2 * ln)]
        if n == "p2":
            bundle(k, cols, [ends, near, (knot[0], knot[1], knot[2] + 14), knot], 0.95, 1.7, 4, 6)
        else:
            q = spot(1862, 1560, 16)
            bundle(k, cols, [ends, near, (q[0], q[1] + 5, q[2] + 30), q], 0.95, 1.7, 4, 6)
            shrink(k, (q[0], q[1], q[2] + 6), (q[0], q[1] - 0.4, q[2] - 14), 6.6)
            braid(
                k,
                [
                    (q[0], q[1] - 0.4, q[2] - 12),
                    (q[0], q[1] - 0.6, q[2] - 26),
                    (56, -73, 100),
                    (55, -69, 80),
                    (55, -67, 63.6),
                ],
                6.2,
                "green",
            )
    shrink(k, (knot[0], knot[1], knot[2] + 7), (knot[0], knot[1], knot[2] - 13), 6.8)
    braid(k, [(knot[0], knot[1], knot[2] - 11), spot(1798, 1480, 17), *down], 6.4, "violet")
    # P4 with its latch, black tube, dark sleeve
    px, py, pz = spot(P4[0], P4[1], P4[2])
    y0, y1 = py - 13.0, spot(1376, 1107, P4[2])[1] - 5.2
    bx(k, px - 7.6, px + 7.6, y0, y1, pz - 9.0, pz + 9.0, "white")
    bx(k, px - 9.4, px - 7.6, y0 + 1, y1, pz - 5.4, pz - 2.0, "white")
    side(k, "p4", px - 7.66, (y0 + y1) / 2 - 3, pz + 2.6, 9, 11)
    shrink(k, (px, y0, pz), (px + 4, y0 - 26, pz), 4.0)
    braid(
        k,
        [
            (px + 4, y0 - 24, pz),
            (54, -40, pz - 2),
            (59, -60, pz - 16),
            (62, -72, 200),
            (63.6, -72, 150),
            (63, -72, 100),
            (59, -70, 63.6),
        ],
        3.6,
        "brown",
    )
    # P3 to the disk backplane
    z = 180.5
    bx(k, 61.8, 70.6, -129.4, -118, z - 8, z + 8, "white")
    side(k, "p3", 61.74, -123.6, z, 9, 13)
    shrink(k, (66.2, -118, z), (65.6, -98, z - 12), 3.4)
    braid(k, [(65.6, -99, z - 11), (65, -88, z - 26), (65, -84, 130), (64, -80, 96), (61, -72, 63.6)], 3.2, "brown")
    # small lead from the supply to the I2C plug at the board's lower edge
    ix, iy, iz = spot(1192, 1938, 13)
    k.at(ix, iy, iz)
    bx(k, ix - 1.0, ix + 6.0, iy - 4.4, iy + 4.4, iz - 2.6, iz + 2.6, "white")
    shrink(k, (ix - 1, iy, iz), (ix - 2, iy - 18, iz + 0.6), 2.8)
    braid(
        k,
        [
            (ix - 2, iy - 17, iz + 0.6),
            spot(1420, 1944, 15),
            spot(1620, 1944, 13),
            (60, -44, 70),
            (57, -58, 66),
            (56, -62, 63.6),
        ],
        2.0,
        "brown",
    )
    return [k.make("bits_leads", m["inside"])]


def signal_cables(m, arts):
    """Red data cables of the disks, flat grey cable of the DVD drive, leads of the module, the fans and the backplane."""
    k = Kit(arts)
    x, y = lay.AT[0], EDGE_Y - 0.4
    red_cables(k)
    dvd_cable(k, x, y)
    # FP1, the front panel, in a black sleeve
    fx, fy, fz = spot(1599, 515, 9)
    bx(k, fx - 2, fx + 7, fy - 3.0, fy + 3.0, fz - 18, fz + 18, "ink")
    cols = ("red", "blue", "white", "ink", "red", "blue", "orange", "wyellow", "orange", "wyellow", "red", "ink")
    ends = [(fx - 2, fy + (1.3 if i < 6 else -1.3), fz + 14 - 5.6 * (i % 6)) for i in range(12)]
    bundle(k, cols, [ends, spot(1625, 500, 20), spot(1650, 478, 20)], 0.7, 1.6)
    way = [
        spot(1645, 480, 20),
        spot(1720, 436, 18),
        spot(1800, 380, 15),
        spot(1870, 330, 12),
        (66, -100, 421),
        (68, -122, 408),
    ]
    k.at().lead([*way, (70, -140, 394)], 4.4, "sleeve", 10, 6)
    bx(k, 62, 78, -150.2, -141.8, 390.2, 397.8, "ink")
    # FP2: coloured wires, then two black cords; its way behind the fan tray is an estimate
    z, long = edge_z("fp2")
    bx(k, x - 9.6, x - 0.8, y - 14, y, z - long / 2 + 1, z + long / 2 - 1, "ink")
    cols = ("greennet", "red", "blue", "white", "teal", "ink", "red", "white", "blue")
    ends = [(x - 5 + (1.2 if i % 2 else -1.2), y - 14, z + 9 - 2.3 * i) for i in range(9)]
    bundle(k, cols, [ends, (x - 6, y - 22, z - 1), (x - 6, y - 28, z - 5)], 0.6, 1.3, 4, 3)
    for o in (0, 1):
        q, r = 75.0 + 4.4 * o, 1.9
        way = [
            (x - 6 + o * 3, y - 27, z - 4.4 - o * 2),
            (66 + o * 3, -62, z - 24),
            (68 + o * 3, -96, 78 + o * 3),
            (q, -126, 84),
        ]
        k.at().lead(
            [*way, (q, -138.6, 108), (q, -139.2, 200), (q, -139.2, 320), (q, -138.8, 392), (74, -141, 402.6)],
            r,
            "sleeve",
            7,
            5,
        )
    bx(k, 62, 78, -150.2, -141.8, 399.4, 406.2, "white")
    # thin lead beside it, to the disk backplane
    z, _ = edge_z("aux")
    bx(k, x - 8.6, x - 1.0, y - 17, y, z - 5.4, z + 5.4, "ink")
    k.at().lead(
        [
            (x - 5, y - 17, z),
            (x - 5.4, y - 32, z - 2),
            (63, -66, z + 2),
            (61.4, -84, z + 8),
            (60.4, -104, 96),
            (63, -119, 98),
        ],
        1.6,
        "sleeve",
        6,
        5,
    )
    k.at().wire(
        [
            (x - 6.8, y - 17, z - 2),
            (x - 7.6, y - 32, z - 4.4),
            (61, -66, z),
            (59.4, -84, z + 6),
            (58.6, -104, 94),
            (63, -119, 95),
        ],
        0.6,
        "red",
        4,
    )
    # lead of the fan tray's backplane
    z, long = edge_z("fan")
    bx(k, x - 10, x - 0.6, y - 19, y, z - long / 2 + 1, z + long / 2 - 1, "ink")
    bx(k, x - 11.6, x - 10, y - 17, y - 3, z - 2.4, z + 2.4, "ink")
    for i in range(6):
        o = (i - 2.5) * 2.0
        k.at().lead(
            [(x - 5, y - 19, z + o * 1.4), (67, y - 28, z - 2 + o * 0.6), (66, y - 34, z - 3 + o * 0.4)],
            0.8,
            "ink",
            5,
            4,
        )
        k.at().lead(
            [(63.8, -73.4, 378 + o * 0.4), (63.4, -78, 380.4 + o * 0.6), (62.6, -83.0, 380.6 + o)], 0.8, "ink", 5, 3
        )
    way = [
        (66, y - 32, z - 3),
        spot(1812, 852, 8),
        spot(1862, 775, 9),
        spot(1842, 690, 9),
        spot(1828, 620, 9),
        spot(1848, 566, 9),
    ]
    k.at().lead([*way, (63.8, -75, 379)], 3.2, "sleeve", 9, 6)
    bx(k, 58.8, 66.0, -91.2, -82.6, 373, 388, "ink")
    return [k.make("bits_cables", m["inside"])]


def red_cables(k):
    """Four flat red cables in a bundle from the board's lower edge, tied twice, to one wide black block at the backplane."""
    way = [
        spot(1556, 1934, 11),
        spot(1500, 1918, 18),
        spot(1432, 1872, 30),
        spot(1420, 1836, 36),
        spot(1470, 1796, 38),
        spot(1600, 1758, 34),
        spot(1700, 1738, 30),
    ]
    for i in range(4):
        o = (i - 1.5) * 1.5
        flat(k, [(p[0] + o, p[1] + o * 0.4, p[2]) for p in way], 9.4, 1.3, "flatred")
    a = spot(1690, 1740, 30)
    for i, z in enumerate((149, 138, 118, 107)):
        o = (i - 1.5) * 1.5
        s = (1.5 - i) * 2.6
        flat(
            k,
            [
                (a[0] + o, a[1], a[2] + s * 0.4),
                spot(1790, 1722 - s * 5, 27 - o),
                spot(1880, 1716 - s * 9, 21),
                (64.4, -96, z),
                (66, -112, z),
                (66, -118.2, z),
            ],
            10.4,
            1.5,
            "flatred",
        )
    flat(
        k,
        [(a[0] - 3.4, a[1], a[2]), spot(1800, 1722, 31), spot(1880, 1700, 24), (63.6, -98, 128), (66, -118.2, 128)],
        7.4,
        0.9,
        "ribbon",
    )
    k.at().wire(
        [
            (way[2][0] + o * 0.4 + 6 * math.cos(t), way[2][1] + 2.0 * math.sin(t), way[2][2] + 7.4 * math.sin(t))
            for o in (0,)
            for t in (math.tau * j / 14 for j in range(15))
        ],
        0.8,
        "tie",
        4,
    )
    p = spot(1800, 1722, 27)
    k.at().wire(
        [(p[0] + 5.4 * math.cos(t), p[1], p[2] + 9.4 * math.sin(t)) for t in (math.tau * j / 16 for j in range(17))],
        0.8,
        "tie",
        4,
    )
    bx(k, 60.6, 70.8, -129.4, -118, 97, 159, "ink")
    side(k, "amph", 60.54, -123.6, 128, 6.6, 28)
    for z in (95.4, 158.6):
        bx(k, 62.6, 68.6, -128, -119.4, z, z + 2.0, "clip")


def dvd_cable(k, x, y):
    """Forty-way flat cable: folded upwards beside the board, folded again to the front under the roof, then to the drive."""
    z, long = edge_z("dvd")
    bx(k, x - 9.6, x - 0.8, y - 8, y, z - long / 2 + 1, z + long / 2 - 1, "ink")
    bx(k, x - 9.0, x - 2.0, y - 15, y - 8.6, z - long / 2 + 3, z + long / 2 - 3, "ink")
    n = k.at()._add(
        [(x - 11.0, y + 7, z - 21), (x - 11.0, y - 14, z - 21), (x - 11.0, y - 14, z + 21), (x - 11.0, y + 7, z + 21)]
    )
    u0, v0, u1, v1 = k.rects["grip"][0]
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    k.poly([n, n + 1, n + 2, n + 3], uv)
    k.poly([n + 3, n + 2, n + 1, n], uv[::-1])
    w, xx = 24.0, 76.0
    a, b, zt = y - 4, y - 4 - 2 * w, 409.0
    lo, hi = z - w, z + w
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    u = (u0 + u1) / 2

    def strip(p):  # points in pairs across the cable
        for s in (0, 1):
            n = k._add([(xx + 0.7 * s, *q) for q in p])
            q, t = [n, n + 1, n + 2, n + 3], [(u, v0), (u, v1), (u, v1), (u, v0)]
            k.poly(q if s else q[::-1], t if s else t[::-1])

    slope = [(x - 5, y - 15, lo), (x - 5, y - 15, hi)]
    n = k._add([*slope, (xx, a, hi), (xx, a, lo)])
    k.poly([n, n + 1, n + 2, n + 3], [(u, v0), (u, v1), (u, v1), (u, v0)])
    k.poly([n + 3, n + 2, n + 1, n], [(u, v0), (u, v1), (u, v1), (u, v0)])
    strip([(a, lo), (a, hi), (b, hi), (a, lo)])
    strip([(a, lo), (b, hi), (b, zt + w), (a, zt - w)])
    strip([(a, zt - w), (b, zt + w), (-131, zt + w), (-131, zt - w)])
    up = geo.Vector((0, 0, 1))
    path = [(xx, -131, zt), (74.6, -139, zt), (70, -143.6, zt), (50, -144.0, zt), (34, -144.0, zt)]
    k.at().twist(path, [up] * len(path), 48, "ribbon", 5)
    bx(k, 9, 59, -149.6, -144.8, 411.6, 420, "ink")
