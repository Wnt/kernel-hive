"""Rear of the TDZ 2000: zinc sheet with the large fan, the recessed port plate, the power supply, eight card slots and their vents. Seen from
behind, + x lies at the left. Places from the maker's drawing, the 1997 video and a photo of the sister model GL2 (tdz2000.sources.md)."""

import math


import geo
import ports

from machines import tdz2000_art as print_art
from machines.dl380g9_kit import BACK, block, disc, pic, rect, sheet
from machines.tdz2000_dim import CASE_LOW, REAR, grid, spread

T = 1.2
FAN = (-11.0, 455.0, 60.5)  # middle and radius of the large fan's opening
IO = (25.0, 90.0, 207.0, 378.0)  # opening of the port recess
IO_Y = REAR - 20.0
PSU = (-87.0, 12.0, 229.0, 360.0)
PSU_FAN = (-37.0, 312.0)
INLET, OUTLET = (-60.0, 247.0), (-14.0, 247.0)
SLOTS = [192.6 - 20.1 * i for i in range(8)]  # heights of the eight card places
CARDS = {1: "video", 3: "scsi", 5: "net", 7: "sound"}
SLOT_X = (-31.0, 77.0)


def vents():
    """Round-cornered holes beside the slots, and two rows of small ones under them."""
    out = []
    for j in range(24):
        z = 32.0 + 7.25 * j
        out += [disc(-46.5 - 7.6 * i - 3.8 * (j % 2), z, 2.9, 6, 0.5236) for i in range(5 - j % 2)]
    return out


def small_vents():
    return [disc(69.0 - 5.6 * i - 2.8 * j, 36.0 - 4.6 * j, 1.5, 6) for j in range(2) for i in range(18)]


def outline():
    top = [(x, 524.5 + 12.5 * (1 - (x / 94.0) ** 2)) for x in spread(94.0, -94.0, 12)]
    return [(-94.0, CASE_LOW), (94.0, CASE_LOW), *top]


def wall(m, backed=False):
    x, z, r = FAN
    k = m["zinc"]
    holes = [
        disc(x, z, r, 40),
        rect(*IO, 5, 3),
        rect(*PSU, 4, 2),
        rect(SLOT_X[0], SLOT_X[1], SLOTS[7] - 9.8, SLOTS[0] + 9.8),
    ]
    holes += [*vents(), *small_vents(), rect(-85.5, -82.5, 366, 386), disc(19.5, 385.0, 3.0, 12)]
    out = [sheet("rear", outline(), holes, REAR, REAR - T, k, back=backed)]
    x0, x1, z0, z1 = IO
    ring = rect(x0, x1, z0, z1, 5, 3)
    rows = [[(a, y, b) for a, b in ring] for y in (REAR - T, IO_Y)]
    c = geo.Vector(((x0 + x1) / 2, IO_Y, (z0 + z1) / 2))
    out.append(grid("recess", rows, k, lambda p: (c.x - p.x, 0, c.z - p.z), True))
    out.append(sheet("recess_floor", ring, [], IO_Y, IO_Y - 1, k, rim=False))
    if not backed:
        out.append(sheet("fill_dark", rect(-90, 90, 20, 206), [], REAR - 40, REAR - 41, m["void"], rim=False))
    for dz in (232.0, 291.0, 349.0):  # clips on the outer side of the recess
        out.append(block("clip", 85.5, 89.6, IO_Y, IO_Y + 5, dz - 5, dz + 5, m["zinc"], 0.6))
    return out


def guard(name, x, z, y, radii, arm, m, wire=1.1, cross=True):
    """Wire guard of a fan: rings with a bent cross and four eyes."""
    out = []
    for r in radii:
        n = max(18, round(r * 0.62))
        out.append(ring_tube(name, x, z, y, r, wire, m["steel"], n))
    for a in (45, 135, 225, 315) if cross else ():
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [
            (x + 3 * c, y + 1.6, z + 3 * s),
            (x + arm * 0.9 * c, y + 1.6, z + arm * 0.9 * s),
            (x + arm * c, y - 1.0, z + arm * s),
        ]
        out.append(geo.tube(name, pts, wire, m["steel"], 6, 2))
    return out


def ring_tube(name, x, z, y, r, w, mat, n=36, k=6):
    rows = []
    for j in range(k):
        a = 2 * math.pi * j / k
        q, d = r + w * math.cos(a), w * math.sin(a)
        rows.append(
            [(x + q * math.cos(2 * math.pi * i / n), y + d, z + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
        )
    rows.append(rows[0])

    def out(p):
        h = math.hypot(p.x - x, p.z - z)
        return ((p.x - x) * (h - r), (p.y - y) * r, (p.z - z) * (h - r))

    return grid(name, rows, mat, out, True, 60)


def rotor(x, z, y, r, hub, m, n=7):
    """Blades and hub seen through a guard."""
    out = [geo.cylinder("hub", hub, y - 14, y - 2, "y", m["fanb"], (x, z), 20, 0.8)]
    for i in range(n):
        a = 2 * math.pi * i / n
        rows = []
        for q, da in ((hub * 0.95, 0.0), ((hub + r) / 2, 0.12), (r, 0.26)):
            w = 0.40
            rows.append(
                [
                    (x + q * math.cos(a + da - w), y - 4, z + q * math.sin(a + da - w)),
                    (x + q * math.cos(a + da + w), y - 14, z + q * math.sin(a + da + w)),
                ]
            )
        out.append(grid("blade", rows, m["fanb"], (0, 1, 0)))
    return out


def fan(m, arts):
    x, z, r = FAN
    out = [sheet("fan_back", disc(x, z, r + 1, 28), [], REAR - 26, REAR - 27, m["void"], rim=False)]
    out += rotor(x, z, REAR - 3, r - 3, 20, m)
    tube = [
        [(x + q * math.cos(math.pi * i / 20), y, z + q * math.sin(math.pi * i / 20)) for i in range(40)]
        for q, y in ((r, REAR - T), (r, REAR - 25))
    ]
    out.append(grid("fan_tube", tube, m["fanb"], lambda p: (x - p.x, 0, z - p.z), True))
    out += guard("guard", x, z, REAR + 2.2, (12, 22, 32, 42, 52, 61), 80.0, m)
    for sx in (-1, 1):
        for sz in (-1, 1):
            out += ports.screw(m, arts, x + sx * 57.5, z + sz * 57.5, REAR + 1.2, 4.6, 2.6)
    return out


def upright(obs, x, z):
    """Turn sockets made level so that they stand, about their middle."""
    for ob in obs:
        geo.move(ob, (0, 0, 0), (0, 90, 0), (x, 0, z))
    return obs


def port_plate(m, arts):
    """The white plate with the sockets of the main board."""
    x0, x1, z0, z1 = print_art.PLATE
    y = IO_Y + 1.2
    out = [
        block("ioplate", x0, x1, IO_Y, y - 0.1, z0, z1, m["white"], 0.4),
        pic(m, arts, "plate", x0, x1, z0, z1, y, BACK),
    ]
    for x in (72.7, 57.4):
        out += ports.minidin(m, arts, x, 360.0, y + 1.6, ln=2.0)
    out += upright(ports.dsub(m, arts, 9, 73.0, 327.0, y, male=True), 73.0, 327.0)
    out += upright(ports.dsub(m, arts, 25, 55.5, 325.6, y, "d25"), 55.5, 325.6)
    out += ports.rj45(m, 72.0, 287.7, y + 1.4)
    out.append(geo.cylinder("dot", 1.4, y, y + 0.15, "y", m["void"], (72.0, 299.0), 12))
    out += upright(ports.dsub(m, arts, 9, 55.5, 278.4, y, male=True), 55.5, 278.4)
    for x in (73.4, 66.5):
        out.append(block("usb", x - 3.4, x + 3.4, y - 1, y + 2.4, 264.2, 277.8, m["steel"], 0.3))
        out.append(pic(m, arts, "usb", x - 2.7, x + 2.7, 264.8, 277.2, y + 2.45, BACK))
    for z in (255.4, 243.7, 232.0):
        out += ports.jack(m, 72.4, z, y, 3.9, mat="black")
    out += upright(ports.dsub(m, arts, 15, 55.4, 241.3, y, "d15"), 55.4, 241.3)
    return out


def labels(m, arts):
    y = REAR + 0.15
    return [
        pic(m, arts, "approval", 12.6, 20.1, 253.0, 280.0, y, BACK),
        pic(m, arts, "rating", -76.0, -34.0, 363.0, 394.0, y + 0.1, BACK),
    ]


def inlet(m, x, z, male):
    """Mains sockets of the supply: the inlet with its pins, the outlet with its slots."""
    y = REAR - 0.5
    out = []
    o, i = ports.iec_outline(31, 24, 1.0, 1.6), ports.iec_outline(25.6, 17.6, 5.0, 1.2, down=False)
    s = [(o, y - 0.5), (o, y + 1.2), (i, y + 1.2), (i, y - 15)]
    out.append(ports.turned("iec", s, m["plug"], x, z))
    out.append(ports.plate("iec_floor", i, x, z, y - 14.6, m["black"]))
    if male:
        return out + ports.blades(m, x, z, y - 0.6, down=False)
    core = ports.iec_outline(22.4, 14.6, 4.0, 1.0, down=False)
    out.append(ports.turned("iec_core", [(core, y - 14.6), (core, y - 1.4)], m["plug"], x, z, False, True))
    for dx, dz in ((-7, 2.0), (7, 2.0), (0, -2.0)):
        out.append(
            block("iec_hole", x + dx - 1.2, x + dx + 1.2, y - 2.0, y - 1.3, z - dz - 2.6, z - dz + 2.6, m["void"])
        )
    return out


def supply(m, arts):
    """Rear face of the power supply in its opening."""
    x0, x1, z0, z1 = PSU
    fx, fz = PSU_FAN
    k = m["zinc"]
    holes = [
        disc(fx, fz, 38.5, 32),
        rect(INLET[0] - 14.5, INLET[0] + 14.5, 236, 258),
        rect(OUTLET[0] - 14.5, OUTLET[0] + 14.5, 236, 258),
    ]
    out = [sheet("psu_face", rect(x0 + 1.0, x1 - 2.0, z0 + 1.0, z1 - 1.0, 1, 1), holes, REAR - 0.6, REAR - 2.0, k)]
    out.append(sheet("psu_back", disc(fx, fz, 39, 24), [], REAR - 24, REAR - 25, m["void"], rim=False))
    tube = [
        [(fx + 38.5 * math.cos(math.pi * i / 16), y, fz + 38.5 * math.sin(math.pi * i / 16)) for i in range(32)]
        for y in (REAR - 2, REAR - 24)
    ]
    out.append(grid("psu_tube", tube, m["fanb"], lambda p: (fx - p.x, 0, fz - p.z), True))
    out += rotor(fx, fz, REAR - 5, 36, 14, m)
    out += guard("psu_guard", fx, fz, REAR + 1.2, (7, 14, 21, 28, 35, 40.5), 51.0, m, 0.9)
    out += [*inlet(m, *INLET, True), *inlet(m, *OUTLET, False)]
    for x, z in (
        (fx - 36, fz - 36),
        (fx + 36, fz - 36),
        (fx - 36, fz + 36),
        (fx + 36, fz + 36),
        (-37.0, 247.0),
        (6.0, 240.0),
    ):
        out += ports.screw(m, arts, x, z, REAR - 0.6, 2.9, 1.5)
    return out


# --- cards ----------------------------------------------------------------------------------------------------


def bracket(m, arts, i):
    """Cover or card bracket of place i, its tab folded over the ledge and held by one screw."""
    z, k = SLOTS[i], m["steel"]
    return [block("bracket", SLOT_X[0] - 1, SLOT_X[1] + 1, REAR - 1.0, REAR + 0.6, z - 9.2, z + 9.2, k, 0.4)]


def sockets(m, arts, what, z):
    """What each card shows at the rear."""
    y = REAR + 0.6
    if what == "video":
        return ports.dsub(m, arts, 9, 46.0, z, y, "hd15")
    if what == "scsi":
        return ports.scsi50(m, arts["scsi"][0], 30.0, z, y)
    if what == "net":
        out = ports.rj45(m, 58.0, z, y + 1.4)
        out.append(
            ports.turned(
                "bnc",
                [(ports.circle(4.9, 18), y), (ports.circle(4.9, 18), y + 9), (ports.circle(4.2, 18), y + 9.4)],
                m["steel"],
                28.0,
                z,
                False,
                False,
            )
        )
        out.append(ports.plate("bncf", ports.circle(4.2, 18), 28.0, z, y + 9.3, m["print"], arts["bnc"][0], (8.8, 8.8)))
        return out + [block("pinb", 28 - 6.2, 28 + 6.2, y + 3, y + 5, z - 1, z + 1, m["steel"], 0.3)]
    out = ports.dsub(m, arts, 15, 39.0, z, y, "d15")
    for x in (11.0, 0.5, -10.0, -20.5):
        out += ports.jack(m, x, z, y, 3.6, mat="black")
    return out


def cards(m, arts):
    """All eight places: {number: objects}."""
    return {i: bracket(m, arts, i) + (sockets(m, arts, CARDS[i], SLOTS[i]) if i in CARDS else []) for i in range(8)}


def small(m, arts):
    """Single socket under the supply and the screws of the sheet."""
    out = ports.scsi50(m, arts["scsi"][0], -34.0, 211.0, REAR)
    for x, z in (
        (38, 389),
        (20.6, 378),
        (86, 395),
        (20, 212),
        (-88, 220),
        (88, 30),
        (-88, 24),
        (-80, 512),
        (70, 512),
        (-24, 392),
    ):
        out += ports.screw(m, arts, x, z, REAR, 3.3, 1.8)
    return out


def cord(m):
    """Mains cord: down behind the machine and away over the floor."""
    x, z = INLET
    y = REAR + 0.7
    floor = -172.0 + 4.2
    pts = [
        (x, y + 56, z),
        (x, y + 78, z - 6),
        (x - 4, y + 104, z - 60),
        (x - 12, y + 96, z - 180),
        (x - 24, y + 90, floor + 60),
    ]
    pts += [
        (x - 48, y + 112, floor + 4),
        (x - 110, y + 160, floor),
        (x - 200, y + 190, floor),
        (x - 300, y + 196, floor),
    ]
    return [ports.iec_plug(m, x, z, y), geo.tube("cord", pts, 4.0, m["black"], 10, 6)]


def rear(m, arts, backed=False):
    return [*wall(m, backed), *port_plate(m, arts), *labels(m, arts), *small(m, arts)]


__all__ = ["cards", "cord", "fan", "rear", "supply"]
