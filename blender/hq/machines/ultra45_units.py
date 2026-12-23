"""What fills the case of the Sun Ultra 45 besides the board: power supply, fan tray, disks on their sleds, backplanes, the drive
and audio module, and the graphics card. Upright case frame of ultra45_case.py. Sources: ultra45.sources.md, "Inside".
"""

import math

import geo

from machines import ultra45_layout as lay
from machines.dc5800_front import outward
from machines.dc5800_units import bx, dye, pic, slab
from machines.ultra45_board import Kit
from machines.ultra45_case import B, F, pierced

DISK_Z = [84.0 + 35.1 * i for i in range(4)]  # undersides of the sleds
FAN_Z = (132.6, 249.6, 366.6)
TRAY = (-82.0, 60.0, -141.4, -76.4, 73.4, 425.8)  # x, y and z of the fan tray
SUPPLY = (-85.0, 89.4, -50.0, 279.8, 3.2, 61.2)


def side(k, name, x, y, z, w, h):
    """Print on a face that looks to the open side; `w` runs to the front."""
    pic(k, name, (x, y, z), (0, -1, 0), (0, 0, 1), w, h)


# --- fan tray -------------------------------------------------------------------------------------------


def guard():
    """Slots of the ring guards: arcs in four rings round each fan."""
    out = []
    for cz in FAN_Z:
        for r0, r1, n, a0 in ((22.5, 29, 8, 0), (32, 38.5, 12, 9), (41.5, 48, 14, 0), (51, 56.4, 16, 6)):
            for i in range(n):
                a, half = math.tau * (i + a0 / 30) / n, math.pi / n - 1.9 / (r0 + r1) * 2
                m = 3
                arc = [(r1, a - half + 2 * half * j / m) for j in range(m + 1)] + [
                    (r0, a + half - 2 * half * j / m) for j in range(m + 1)
                ]
                out.append([(-11 + r * math.cos(t), cz + r * math.sin(t)) for r, t in arc])
    return out


def fan_tray(m, arts):
    x0, x1, y0, y1, z0, z1 = TRAY

    def d(ob, c="plastic"):
        return dye(ob, arts, m, c)

    lo, hi, deep = 190.4, 307.8, x0 + 11.0  # hollow that serves as a handle, open to the rear
    front = [(x1, z0), (x1, z1), (x0 + 1, z1), (x0 + 1, hi), (deep, hi), (deep, lo), (x0 + 1, lo), (x0 + 1, z0)]
    out = [d(pierced("guard", front, guard(), "y", y1, 1, m["inside"], 2.0))]
    grip = [
        (y1, hi),
        (y1 - 3, hi),
        (y1 - 7, hi - 1.5),
        (y1 - 22, hi - 15),
        (y1 - 25, hi - 20),
        (y1 - 25, lo + 20),
        (y1 - 22, lo + 15),
        (y1 - 7, lo + 1.5),
        (y1 - 3, lo),
        (y1, lo),
    ]
    out.append(
        d(pierced("face", [(y0, z0), (y1, z0), *grip[::-1], (y1, z1), (y0, z1)], [], "x", x0, -1, m["inside"], 2.0))
    )
    wall = [[geo.Vector((x, *p)) for p in grip] for x in (x0, deep)]
    bm = geo.bmesh.new()
    a, b = ([bm.verts.new(p) for p in row] for row in wall)
    for i in range(len(grip) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.faces.new(b)
    out.append(outward(d(geo._link("grip", bm, m["inside"])), (x0 - 200, y1, 249)))
    out.append(d(slab("lip", x0 + 1, x0 + 5, y0 - 0.0, y0 + 2, z0, z1, m["inside"])))
    for a, b in ((z0, z0 + 2), (z1 - 2, z1)):
        out.append(d(slab("end", x0 + 2, x1, y0, y1 - 2, a, b, m["inside"])))
    out.append(d(slab("back", x1 - 2, x1, y0, y1 - 2, z0 + 2, z1 - 2, m["inside"])))
    for z in (191.1, 308.1):  # webs between the fans
        out.append(d(slab("web", x0 + 2, x1 - 2, y0, y1 - 2, z - 0.8, z + 0.8, m["inside"])))
    # hoods that lead the air over the processors and the memory
    for lo, hi, ys, ends in ((384.0, 425.6, y1, (17.0, -12.0)), (201.6, 248.2, y1, (29.0, 6.0))):
        pts = [(ys, hi), (ys, lo), (ends[1], lo), (ends[0], hi)]
        c = geo.Vector((sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4))
        inner = [((c.x + (p[0] - c.x) * 0.95), (c.y + (p[1] - c.y) * 0.92)) for p in pts]
        loops = [
            [(x0 + 0.4, *p) for p in pts],
            [(16.0, *p) for p in pts],
            [(16.0, *p) for p in inner],
            [(x0 + 3, *p) for p in inner],
        ]
        out.append(d(geo.loft("hood", loops, m["inside"], True, True)))
    k = Kit(arts)
    for z in FAN_Z:  # sheet with six-sided holes over the fans' fronts
        pic(k, "honey", (-10.5, y0 + 1.2, z), (1, 0, 0), (0, 0, 1), 133, 117)
    for x in (-68, 48):
        for z in (80, 187, 196, 304, 313, 419):  # rubber pegs that hold the fans
            k.at(x, y0 + 1.2, z, rx=90).tube([(2.6, 0), (2.6, 1.0), (1.2, 1.2)], "ink", "z", 10)
    side(k, "fantext", x0 - 0.2, -93.8, 366, 23.4, 103)
    side(k, "pull", x0 - 0.2, -108.4, 249.8, 9.0, 84)
    for i in range(4):
        side(k, f"hdd{i}", x0 - 0.2, -131.0, DISK_Z[i] + 14, 14.4, 27)
    for i in range(5):  # combs that hold the far ends of long cards
        z = 183.8 - 20.04 * i
        for s in (-3.6, 2.2):
            bx(k, x0 + 2, x0 + 26, y1 - 0.2, y1 + 8.0, z + s, z + s + 1.4, "plastic")
        bx(k, x0 + 2, x0 + 4, y1 - 0.2, y1 + 8.0, z - 2.2, z + 2.2, "plastic")
    for z in FAN_Z:
        k.at(-11, y1 - 3.0, z, rx=90).fan(114.6, 38, 55.4, 20.0, 7, 1)
        k.at(-11, y1 - 2.9, z, rx=-90).tube([(20.8, -0.5), (20.8, 0.2)], "fan", "z", 28)
        k.at(-11, y1 + 0.05, z, rx=-90).coin(17.5, 0.02, "hub", 28)
        for a in (0, 90, 180, 270):  # struts that carry the motor
            c, s = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20))
            k.at().wire([(-11 + q * c, y1 - 40, z + q * s) for q in (18, 57)], 1.8, "fan", 4)
        k.at(-11, y1 - 40, z, rx=90).tube([(21, -3), (21, 1.0)], "fan", "z", 20)
    # plug at the top that meets the backplane
    bx(k, x1 - 1, x1 + 3.4, -124, -96, 352, 366, "white")
    return [*out, k.make("bits_fans", m["inside"])]


def fan_backplane(m, arts):
    """Small board on the far wall that the tray plugs into; held by three screws."""
    k = Kit(arts)
    board(k, 66.4, -131, -91, 346, 372, "fanbp", "fanbp")
    bx(k, 63.6, 66.4, -126, -94, 350, 368, "ink")
    bx(k, 60.8, 66.4, -112, -98, 339.6, 346.6, "white")
    for y, z in ((-128, 369), (-94, 369.4), (-128, 349)):
        k.at(66.4, y, z).tube([(2.8, -0.2), (2.8, -1.4), (1.4, -2.2)], "tin", "x", 12)
    return [k.make("bits_fanbp", m["inside"])]


def board(k, x, y0, y1, z0, z1, front, back):
    """Upright board 1.6 mm thick whose front looks to the open side."""
    y, z, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0
    side(k, front, x, y, z, w, h)
    pic(k, back, (x + 1.6, y, z), (0, 1, 0), (0, 0, 1), w, h)
    k.at()
    ring = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    for p, q in zip(ring, [*ring[1:], ring[0]], strict=True):
        n = k._add([(x, *p), (x, *q), (x + 1.6, *q), (x + 1.6, *p)])
        k.poly([n + i for i in range(4)], "pcbg")


# --- disks ------------------------------------------------------------------------------------------------


def disk(m, arts, i):
    """3.5-inch disk on a plastic sled whose handle swings out at the open side."""
    z, y0, y1 = DISK_Z[i], -253.0, -145.6
    k = Kit(arts)
    s = "sled"
    for a, b in ((y0, y0 + 2.4), (y1 - 2.4, y1)):  # rails of the sled
        bx(k, -80, 60, a, b, z + 2, z + 14, s)
    bx(k, -80, -76, y0, y1, z + 0.4, z + 28, s)
    bx(k, 52, 60, y0, y1, z + 0.6, z + 2.4, s)
    x = -80.0
    # face: latch with the mark at the rear, plate, thumb well at the front
    bx(k, x - 3.4, x, y1 - 17, y1 - 0.4, z + 1.2, z + 27.2, "sledd")
    side(k, "sledmark", x - 3.46, y1 - 8.7, z + 14.2, 14, 14)
    bx(k, x - 1.6, x, y0 + 28, y1 - 19, z + 1.4, z + 27.0, "tin")
    side(k, "diskfront", x - 1.66, (y0 + 28 + y1 - 19) / 2, z + 14.2, 59, 23.8)
    bx(k, x - 2.4, x, y0 + 0.4, y0 + 27, z + 0.8, z + 27.6, s)
    k.at(x - 2.4, y0 + 17.6, z + 14.2, ry=-90).tube([(9.0, 0), (9.0, 0.16), (7.6, 0.1, "sledd")], "sledd", "z", 20)
    k.at(x - 2.5, y0 + 5.4, z + 14.2)
    n = k._add([(0, -2.2, 0), (0, 1.8, -2.4), (0, 1.8, 2.4)])
    k.poly([n, n + 1, n + 2], "tin")
    k.poly([n + 2, n + 1, n], "tin")
    # the disk itself
    dy0, dy1 = -250.1, -148.5
    lo, hi = z + 1.6, z + 26.6
    out = [slab("diskbody", -75.6, 65.4, dy0, dy1, lo, hi, m["steel"], 0.8, 1)]
    pic(k, "disktop", (-5, (dy0 + dy1) / 2, hi + 0.05), (0, -1, 0), (1, 0, 0), 99, 139)
    pic(k, "diskboard", (-5, (dy0 + dy1) / 2, lo - 0.05), (0, 1, 0), (1, 0, 0), 97, 136)
    for y in (dy0, dy1):
        for q in (-50, 10, 50):
            k.at(q, y, z + 8).tube([(2.6, -0.2), (2.6, 0.2)] if y > -200 else [(2.6, 0.2), (2.6, -0.2)], "ink", "y", 10)
    bx(k, 62.0, 66.0, -232, -190, lo + 1.5, lo + 8, "ink")
    return [*out, k.make("bits_disk", m["inside"])]


def backplane(m, arts):
    """Green board the four disks plug into. Its plugs for the cables stand on the same side, on a tongue at the rear edge."""
    k = Kit(arts)
    board(k, 71.0, -235, -143, 76, 218, "hdbp", "hdbp_b")
    bx(k, 71.0, 72.6, -143, -131, 94, 200, "pcbg")
    for z in DISK_Z:
        bx(k, 65.6, 71.0, -234, -188, z + 2.4, z + 8.4, "ink")
        for a, b in ((-233, -212), (-209, -189)):
            bx(k, 65.5, 65.7, a, b, z + 4.6, z + 6.0, "gilt")
    bx(k, 67.6, 71.0, -185, -152, 84, 212, "foam")  # strip of black foam
    bx(k, 61.4, 71.0, -141, -130, 100, 158, "ink")
    bx(k, 61.4, 71.0, -142, -130, 176, 193, "white")
    for z in (165, 171):
        k.at(71.0, -137, z, ry=-90).can(5.4, 6.0, "cap")
    for y, z in ((-150, 214), (-150, 80)):
        k.at(71.0, y, z).tube([(3.4, 0), (3.4, -1.2), (1.6, -2.2)], "tin", "x", 12)
    for i, z in enumerate((88, 106, 124, 142, 160, 178, 196)):  # power switches and capacitors on the far side
        for y in (-164, -214 if i % 2 else -156):
            k.at(72.6, y, z, ry=90).can(6.3, 5.4, "cap")
        k.at(72.6, -186, z, ry=90).box(6.2, 6.4, 2.2, "chip", floor=True)
    return [k.make("bits_hdbp", m["inside"])]


# --- drive and audio module ----------------------------------------------------------------------------------


def io_module(m, arts):
    """Tray behind the front controls: circuit board for USB and sound below, room for the DVD drive above."""
    y0, y1, z0 = F + 10, -150.4, 383.8
    out = [slab("iofloor", -82.0, 82.0, F + 57, y1, z0 - 1, z0, m["galv"])]
    for x in (-82.0, 81.0):
        w = pierced(
            "ioside",
            [(y0, z0), (y1, z0), (y1, 408), (-200, 408), (-206, 424), (y0, 424)],
            [],
            "x",
            x,
            -1,
            m["galv"],
            1.0,
        )
        out.append(w)
    k = Kit(arts)
    k.at(0, (y0 + y1) / 2 + 2, z0 + 5)
    pic(k, "iobd", (0, (y0 + y1) / 2 + 2, z0 + 6.0), (1, 0, 0), (0, 1, 0), 158, 120)
    pic(k, "hdbp_b", (0, (y0 + y1) / 2 + 2, z0 + 4.4), (-1, 0, 0), (0, 1, 0), 158, 120)
    for x, y in ((-74, -262), (74, -262), (-74, -154), (74, -154)):
        k.at(x, y, z0).tube([(3, 0), (3, 6.4), (2.6, 7.6), (1, 7.8)], "tin", "z", 10)
    for x, col, w in (
        (7.6, "steel", 13),
        (29.6, "steel", 13),
        (47.6, "ink", 11),
        (60.9, "ink", 11),
        (-55.0, "ink", 22),
    ):
        bx(k, x - w / 2, x + w / 2, F + 12.4, F + 30, z0 + 6, z0 + 15.4, col)
    bx(k, -8, 4, -232, -220, z0 + 6, z0 + 8.4, "chip")
    bx(k, -44, -30, -210, -200, z0 + 6, z0 + 8.2, "chip")
    bx(k, 18, 26, -216, -209, z0 + 6, z0 + 8.0, "chip")
    for x, y in ((40, -228), (50, -228), (40, -214), (-20, -238), (-60, -236)):
        k.at(x, y, z0 + 6).can(6.3, 7.5, "ink")
    # round speaker, sockets at the rear
    k.at(-50, -178, z0 + 6).tube([(17, 0), (17, 9), (15.5, 11), (12, 9.4), (4, 10.6), (1, 11)], "ink", "z", 24)
    bx(k, 62, 78, y1 - 10, y1 - 0.6, z0 + 6, z0 + 14.4, "ink")
    bx(k, 62, 78, y1 - 10, y1 - 0.6, z0 + 15.4, z0 + 23.0, "white")
    return [*out, k.make("bits_io", m["inside"])]


def dvd(m, arts):
    """Slim slot-loading drive, 128 mm wide; one rear corner is cut off as in the manual's drawing."""
    y0, y1, z0, z1 = F + 8.6, -150.4, 410.4, 423.0
    out = [
        geo.prism("dvd", [(-64, y0), (64, y0), (64, y1), (-52, y1), (-64, y1 - 14)], "z", z0, z1, m["steel"], 0.5, 1)
    ]
    k = Kit(arts)
    pic(k, "dvd", (-4, (y0 + y1) / 2 - 4, z1 + 0.06), (1, 0, 0), (0, 1, 0), 96, 70)
    bx(k, -62, 62, y0 - 0.6, y0 + 0.4, 415.4, 423, "ink")
    bx(k, 8, 60, y1 - 4, y1 + 0.3, z0 + 2, z0 + 9, "ink")
    for x, y in ((-54, y0 + 14), (54, y0 + 14), (-48, y1 - 20), (54, y1 - 14)):
        k.at(x, y, z1).tube([(1.8, 0), (1.8, 0.4)], "steeld", "z", 10)
    return [*out, k.make("bits_dvd", m["inside"])]


# --- power supply ---------------------------------------------------------------------------------------------


def supply(m, arts):
    """Long flat supply, 1000 W; its rear face is the closed model's. Two fans blow through it from the front."""
    x0, x1, y0, y1, z0, z1 = SUPPLY
    body = slab("psu", x0, x1, y0, y1, z0, z1, m["galv"], 0.8, 1)
    geo.cut(body, [geo.cylinder("c", 26.5, y0 - 5, y0 + 6, "y", None, (x, 32.2), 28) for x in (-55, 2)], m["dark"])
    k = Kit(arts)
    for x in (-55, 2):
        k.at(x, y0, 32.2, rx=90).fan(56.4, 25, 26.4, 11.5, 7, 1)
        k.at(x, y0 - 25.7, 32.2, rx=90).tube([(11.6, 0.0), (11.6, 0.9)], "fan", "z", 20)
        for r in (9, 17, 25):
            ring = [
                (x + r * math.cos(math.tau * i / 20), y0 - 27.2, 32.2 + r * math.sin(math.tau * i / 20))
                for i in range(21)
            ]
            k.at().wire(ring, 0.7, "pin", 4)
        for a in (45, 135):
            c, s = 37 * math.cos(math.radians(a)), 37 * math.sin(math.radians(a))
            k.at().wire([(x - c, y0 - 26.6, 32.2 - s), (x + c, y0 - 26.6, 32.2 + s)], 0.8, "pin", 4)
    pic(k, "supply", (8, 89.5, z1 + 0.06), (0, -1, 0), (1, 0, 0), 108, 92)
    pic(k, "supply2", (-1.1, 172.4, z1 + 0.06), (0, -1, 0), (1, 0, 0), 56.25, 70.25)
    for x in (-52, 2, 56):  # contact springs along the rear edge
        bx(k, x - 23, x + 23, y1 - 12, y1 - 4, z1, z1 + 0.08, "spring")
    bx(k, x0 - 0.1, x0, y1 - 12, y1 - 4, 12, 52, "spring")
    for x in (-78, 82):  # screws of the lid
        for y in (0, 120, 240):
            k.at(x, y, z1).tube([(3.0, 0), (3.0, 0.4), (1.2, 0.5)], "tin", "z", 12)
    k.at(57, y0, 31, rx=90).tube([(17, 0), (17, 3), (13.4, 3.4)], "ink", "z", 18)  # where the leads leave the box
    k.at().lead([(57, y0 - 2, 31), (57, y0 - 10, 32), (57, y0 - 16, 40), (57, y0 - 17, z1 - 4)], 12.0, "lime", 12, 5)
    bx(k, 38, 74, y0 - 24, y0 - 2, z1 - 3.4, z1 - 0.2, "ink")
    # lug the push bar works on, thread of the captive screw
    bx(k, x0 - 1.2, x0, B - 340, B - 334, 20, 54, "tin")
    k.at(x0 - 0.1, B - 188, 50).tube([(5.4, 0), (5.4, -0.9), (2.8, -0.9), (2.6, 0.4)], "tin", "x", 14)
    return [body, k.make("bits_supply", m["inside"])]


# --- graphics card ----------------------------------------------------------------------------------------------


def card(m, arts):
    """XVR-100: parts look down, as in every tower of this layout. Bracket and sockets are the closed model's."""
    k = Kit(arts)
    a0, h = lay.at(160, 664)
    z = lay.AT[2] + h - 0.8
    y1, y0, x1, x0 = 253.6, 88.0, 59.6, -30.0
    pic(k, "card", (x0 / 2 + x1 / 2, (y0 + y1) / 2, z), (0, 1, 0), (1, 0, 0), y1 - y0, x1 - x0)
    pic(k, "card_b", (x0 / 2 + x1 / 2, (y0 + y1) / 2, z + 1.6), (0, -1, 0), (1, 0, 0), y1 - y0, x1 - x0)
    k.at()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for p, q in zip(ring, [*ring[1:], ring[0]], strict=True):
        n = k._add([(*p, z), (*q, z), (*q, z + 1.6), (*p, z + 1.6)])
        k.poly([n + i for i in range(4)], "pcbg")
    s1 = lay.AT[1] - a0 - 2
    s0 = s1 - 124
    for zz, d in ((z - 0.06, -1), (z + 1.66, 1)):  # tongue with its contacts
        pic(k, "fingers", ((x1 + 65.6) / 2, (s0 + s1) / 2, zz), (0, d, 0), (-1, 0, 0), s1 - s0, 65.6 - x1)
    bx(k, x1 - 0.1, 65.6, s0, s1, z + 0.02, z + 1.58, "pcbg")

    def low(xa, xb, ya, yb, high, col, top=None):
        """Part hanging under the board."""
        k.at((xa + xb) / 2, (ya + yb) / 2, z, rx=180).box(abs(xb - xa), abs(yb - ya), high, col, z=0.05, top=top)

    low(5, 32, 178, 205, 2.0, "chip", "ati")
    for x, y in ((38, 160), (20, 150), (0, 150), (-18, 150)):
        low(x - 5, x + 5, y - 11, y + 11, 1.2, "chip")
    low(-28, -20, 205, 219, 1.6, "chip")
    low(-24, -16, 120, 134, 1.6, "chip")
    low(38.5, 57.5, 238, 255.6, 9.4, "ink")
    low(-8, 29, 240, 255.6, 9.4, "ink")
    for x, y in ((44, 222), (-20, 232), (46, 118), (30, 112), (-26, 180)):
        k.at(x, y, z, rx=180).can(6.3, 6.6, "ink")
    # foot of the bracket on the card, tab at the top
    bx(k, 40, 52, 247, 256.4, z + 1.7, z + 2.6, "steeld")
    bx(k, -20, -10, 247, 256.4, z + 1.7, z + 2.6, "steeld")
    bx(k, -33.6, -32.5, 256.0, 271.0, 78.0, 92.0, "ink")
    bx(k, -33.6, -31.4, 256.0, 257.0, 78.0, 92.0, "ink")
    return [k.make("bits_card", m["inside"])]


# --- cables -------------------------------------------------------------------------------------------------------


def edge_z(n):
    y0, y1 = lay.EDGE[n]
    return lay.AT[2] + (lay.at(0, y0)[1] + lay.at(0, y1)[1]) / 2, (y1 - y0) / lay.K


def bundle(k, cols, pts, r=0.95, pitch=2.0, per=4, wide=5):
    """Bundle through points. A list among them gives every wire a place of its own, as at a plug."""
    mids = [
        geo.Vector(q) if isinstance(q, tuple) else sum((geo.Vector(p) for p in q), geo.Vector()) / len(q) for q in pts
    ]
    last = len(pts) - 1
    for i, col in enumerate(cols):
        a, b = i % wide - (wide - 1) / 2, i // wide - (len(cols) - 1) // wide / 2
        path = []
        for j, q in enumerate(pts):
            if isinstance(q, list):
                path.append(q[i])
                continue
            d = mids[min(j + 1, last)] - mids[max(j - 1, 0)]
            u = d.cross(geo.Vector((1, 0.1, 0.05))).normalized()
            v, w = d.cross(u).normalized(), 0.3 * math.sin(i * 2.4 + j * 1.7)
            path.append(mids[j] + u * (a + w) * pitch + v * (b + w) * pitch)
        k.at().lead(path, r, col, 4, per)


EDGE_Y = lay.AT[1] - lay.W  # front edge of the board


P1 = ("orange", "blue", "leadgreen", "ink", "ink", "ink", "ink", "wyellow", "red", "red", "red", "wyellow",
      "orange", "ink", "ink", "ink", "grey", "wviolet", "ink", "ink", "red", "wyellow", "ink", "red")  # fmt: skip
P2 = ("orange", "orange", *("wyellow",) * 5, *("ink",) * 9)


def power_leads(m, arts):
    """The supply's leads P1 and P2, with their white plugs, in the colours of the photo."""
    k = Kit(arts)
    x = lay.AT[0] - 6.6
    root = (55, -66, 63.6)
    for n, name, cols, ln in (
        ("p1", "p1", P1, 12),
        ("p2", "p2", P2, 8),
    ):
        z, long = edge_z(n)
        y1, y0 = EDGE_Y - 0.4, EDGE_Y - 21
        bx(k, x - 5.4, x + 5.0, y0, y1, z - long / 2 + 0.6, z + long / 2 - 0.6, "white")
        bx(k, x - 7.6, x - 5.4, y0 + 4, y1 - 2, z - 2.4, z + 2.4, "white")  # latch
        side(k, name, x - 5.46, (y0 + y1) / 2, z + 12, 9, 10.8)
        ends = [(x + (2.1 if i < ln else -2.1), y0, z + (ln - 1) * 2.1 - 4.2 * (i % ln)) for i in range(2 * ln)]
        near = [(x + (3 if i < ln else -3), y0 - 9, z + (ln - 1) * 2.0 - 4.0 * (i % ln) - 2) for i in range(2 * ln)]
        d = -5 if n == "p1" else 5
        low = 150 if n == "p1" else 210
        bundle(
            k,
            cols,
            [
                ends,
                near,
                (57 + d * 0.6, -66 + d, low),
                (56 + d, -67, 118),
                (55 + d, -66, 84),
                (root[0] + d, root[1], root[2]),
            ],
            0.95,
            1.9,
            3,
            6,
        )
        k.at(56 + d, -67, 116).tube([(7.4, -8), (7.8, -7), (7.8, 7), (7.4, 8)], "sleeve", "z", 14)
    # P4 branches off to the disk backplane
    bx(k, 61.8, 70.6, -129.4, -118, 176.6, 192.4, "white")
    ends = [(66.2, -118, 179 + 3.6 * i) for i in range(4)]
    bundle(
        k,
        ("wyellow", "ink", "red", "ink"),
        [ends, (66.4, -104, 181), (65, -90, 166), (60, -77, 142), (56, -68, 116)],
        0.95,
        1.9,
        4,
        2,
    )
    return [k.make("bits_leads", m["inside"])]


def signal_cables(m, arts):
    """Sleeved disk cable, flat DVD cable with its green pull tab, module lead, USB lead and the fans' lead."""
    k = Kit(arts)
    x, y = lay.AT[0], EDGE_Y - 0.4
    # J42 to the disk backplane, a wide sleeved ribbon
    z, long = edge_z("j42")
    bx(k, x - 9.6, x - 0.8, y - 17, y, z - long / 2 + 1, z + long / 2 - 1, "ink")
    for s, c in ((0, "sleeve"), (1, "sleeveb")):
        zz = z + (13 if s else -13)
        flat(
            k,
            [
                (x - 5, y - 17, zz),
                (x - 5, y - 28, zz),
                (x - 1 + 2 * s, y - 50, zz + 4),
                (67 + s, y - 74, zz + 8),
                (66.4, -112, 129 + (14 if s else -14)),
                (66.4, -120, 129 + (14 if s else -14)),
            ],
            25,
            4.6,
            c,
        )
    bx(k, 62.2, 70.6, -129.4, -118, 101, 157, "ink")
    # J11, flat grey cable to the DVD drive
    z, long = edge_z("j11")
    bx(k, x - 9.6, x - 0.8, y - 8, y, z - long / 2 + 1, z + long / 2 - 1, "ink")
    bx(k, x - 11.4, x - 10.2, y - 16, y + 9, z - long / 2 + 3, z + long / 2 - 3, "release")
    z1, up = 409.0, geo.Vector((0, 0, 1))
    path = [
        (x - 5, y - 8, z),
        (x - 5, y - 26, z),
        (74.6, y - 41, z + 29),
        (75.4, y - 54, z1 - 4),
        (76, -132, z1),
        (70, -143.6, z1),
        (50, -144.0, z1),
        (34, -144.0, z1),
    ]
    k.at().twist(path, [up] * len(path), 48, "ribbon", 7)
    bx(k, 9, 59, -149.6, -144.8, 411.6, 420, "ink")
    # J3 to the module: sound and power
    z, long = edge_z("j3")
    bx(k, x - 9.6, x - 0.8, y - 12, y, z - long / 2, z + long / 2, "ink")
    cols = ("orange", "wyellow", "blue", "red", "ink", "white", "wviolet", "blue", "red", "wyellow", "ink", "orange")
    ends = [(x - 5 + (1.2 if i < 6 else -1.2), y - 12, z + 11 - 4.4 * (i % 6)) for i in range(12)]
    bundle(k, cols, [ends, (x - 4, y - 24, z + 3), (x - 4, y - 32, z + 4)], 0.7, 1.4)
    k.at().lead(
        [(x - 4, y - 30, z + 4), (66.4, y - 50, z - 4), (66.4, y - 80, 396), (67, -118, 394), (70, -140, 394)],
        3.6,
        "sleeve",
        10,
        6,
    )
    bx(k, 62, 78, -150.2, -141.8, 390.2, 397.8, "ink")
    # J36, USB
    z, _ = edge_z("j36")
    bx(k, x - 8.6, x - 1.0, y - 12, y, z - 6, z + 6, "ink")
    k.at().lead(
        [
            (x - 4.6, y - 12, z),
            (x - 4.6, y - 24, z),
            (73, y - 32, z + 30),
            (73.4, -58, 230),
            (73.4, -58, 330),
            (72.6, -64, 388),
            (72, -100, 402),
            (71, -140, 402.4),
        ],
        2.4,
        "sleeve",
        8,
        5,
    )
    bx(k, 62, 78, -150.2, -141.8, 399.4, 406.2, "white")
    # J20, the fan tray's backplane
    z, _ = edge_z("j20")
    bx(k, x - 10, x - 0.6, y - 15, y, z - 7.6, z + 7.6, "ink")
    for i in range(6):
        o = (i - 2.5) * 2.2
        k.at().lead(
            [
                (x - 5, y - 15, z + o),
                (x - 5, y - 24, z + o * 0.8),
                (66, y - 38, z + 16 + o * 0.6),
                (64 + o * 0.4, -82, 300 + o * 0.3),
                (63.4, -100 + o, 322),
                (63.4, -105 + o, 334),
            ],
            0.9,
            "ink",
            5,
            5,
        )
    bx(k, 60.8, 66.0, -111.4, -98.6, 333, 339.5, "white")
    return [k.make("bits_cables", m["inside"])]


def flat(k, pts, w, t, col):
    """Sleeved flat cable, w wide along z and t thick."""
    from machines.ibm5160_boards import smooth

    path, rows = smooth(pts, 5), []
    k.at()
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        up = geo.Vector((0, 0, 1))
        s = d.cross(up).normalized()
        rows.append(
            k._add(
                [
                    p + s * (a * t / 2) + up * (b * w / 2)
                    for a, b in (
                        (-1, -0.86),
                        (-0.5, -1),
                        (0.5, -1),
                        (1, -0.86),
                        (1, 0.86),
                        (0.5, 1),
                        (-0.5, 1),
                        (-1, 0.86),
                    )
                ]
            )
        )
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(8):
            j = (i + 1) % 8
            k.poly([a + i, a + j, b + j, b + i], col)


# --- small things that hold the rest ---------------------------------------------------------------------------------


def slot_screw(m, arts):
    """Screw of the graphics card's bracket."""
    k = Kit(arts)
    k.at(-33.6, 264.0, 85.0, ry=-90).tube(
        [(1.6, -1), (1.6, 0), (3.4, 0), (3.4, 1.2), (2.2, 2.2), (1.2, 2.3), (1.0, 1.4, "ink")], "tin", "z", 12
    )
    return [k.make("bits_screw", m["inside"])]
