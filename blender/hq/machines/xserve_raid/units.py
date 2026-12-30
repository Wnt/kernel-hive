"""What the Xserve RAID holds behind its faces: boards, tin boxes, cage, midplane, cables. Everything in the unit's frame, y as d; the closed
model gives the faces. Each function returns the objects that the open version adds to one part."""

from machines.gateway import boards as gateway_boards
from machines.xserve_raid import layout as lay
from machines.dc5800.units import bx, pic
from machines.xserve_raid.front import MODULES, WIDE
from machines.xserve_raid.kit import F, math
from machines.xserve_raid.rear import BATTERY, COOL, CTL, PSU, PSU_BOX

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
D0, D1 = lay.MODULE_D


def kit(arts):
    return gateway_boards.Kit({"gwin": arts["inside"]}, ((0, F, 0), (X, Y, Z)))


def board(k, name, box, z):
    """Printed board lying at height z."""
    x0, d0, x1, d1 = box
    cx, cd = (x0 + x1) / 2, (d0 + d1) / 2
    bx(k, x0, x1, d0, d1, z - 1.6, z - 0.02, "edge")
    pic(k, name, (cx, cd, z), X, Y, x1 - x0, d1 - d0)
    pic(k, name + "_b", (cx, cd, z - 1.62), (-1, 0, 0), Y, x1 - x0, d1 - d0)


def chips(k, rows, z):
    for x, d, a, b, h, top in rows:
        k.at(x, d, z).box(
            a,
            b,
            h,
            "silver" if top == "silver" else "chip",
            z=0.1,
            taper=0.25,
            top=None if top in ("chip", "silver") else top,
        )


# --- RAID controller -----------------------------------------------------------


def controller_tray(m, arts, n):
    """Folded tin tray behind the face."""
    k, z = kit(arts), CTL[n]
    bx(k, -78, 78, D0 + 2, D1 - 1.4, z + 0.4, z + 1.4, "tinp")
    for s in (-1, 1):
        a, b = sorted((s * 78, s * 77))
        bx(k, a, b, D0 + 2, D1 - 1.4, z + 1.4, z + 20.6, "tinp")
        for d in (240, 330, 430):
            bx(k, s * 71 - 5, s * 71 + 5, d - 5, d + 5, z + 1.4, z + 4.2, "tind")
    return [k.make("bits_tray", m["inmetal"])]


def controller_lid(m, arts, n):
    k, z = kit(arts), CTL[n]
    bx(k, -78, 78, D0 + 2, D1 - 1.6, z + 20.8, z + 21.6, "lid")
    pic(k, "ctllid", (0, (D0 + D1) / 2, z + 21.63), X, Y, 155.6, D1 - D0 - 4)
    for s in (-1, 1):
        a, b = sorted((s * 79, s * 78.2))
        bx(k, a, b, D0 + 4, D1 - 4, z + 14, z + 21.6, "lid")
        for d in (240, 337, 436):
            k.at(s * 72, d, z + 21.6).tube([(2.6, 0.0), (2.5, 0.5), (1.6, 0.7)], "silver", "z", 10)
    return [k.make("bits_lid", m["inmetal"])]


def controller_board(m, arts, n):
    k = kit(arts)
    z = CTL[n] + lay.BOARD_Z
    board(k, "ctl", lay.BOARD, z)
    chips(k, lay.CHIPS, z)
    x, d, *_ = next(q for q in lay.CHIPS if q[5] == "flash")
    k.at(x, d, z).box(16.4, 18.6, 2.6, "bronze", z=0.05, taper=0.4)  # socket round the flash chip
    for x, d, s in lay.REGULATORS:
        k.at(x, d, z).box(10, 9, 4.4, "chip", z=0.1, taper=0.3)
        bx(k, x - 5, x + 5, *sorted((d + s * 4.6, d + s * 6.4)), z + 0.1, z + 1.4, "silver")
        for i in range(3):
            bx(k, x - 3.6 + 2.8 * i, x - 2.2 + 2.8 * i, *sorted((d - s * 8, d - s * 4.5)), z + 0.1, z + 1.0, "silver")
    x, d, a, b = lay.SOCKET
    bx(k, x + 1, x + 7, d - b / 2, d + b / 2, z + 0.1, z + 5.4, "sock")
    for s in (-1, 1):
        q = d + s * (b / 2 + 1.0)
        bx(k, x - 13, x + 7, q - 1.2, q + 1.2, z + 0.1, z + 5.0, "sock")
        bx(k, x - 14, x - 11, q - 1.4 - s * 0.6, q + 1.4 - s * 0.6, z + 0.4, z + 6.2, "silver")
    for x, d, a, b in lay.MEZZ:
        bx(k, x - a / 2, x + a / 2, d - b / 2, d + b / 2, z + 0.1, z + 5.2, "beige")
        bx(k, x - a / 2 + 2, x + a / 2 - 2, d - 0.8, d + 0.8, z + 5.2, z + 5.25, "dark")
    x, d, a, b = lay.HEADER
    bx(k, x - a / 2, x + a / 2, d - b / 2, d + b / 2, z + 0.1, z + 7.0, "sock")
    for i in range(5):
        for s in (-1.3, 1.3):
            k.at(x + s, d - 5 + 2.5 * i, z + 7).box(0.7, 0.7, 1.4, "gold")
    # hard-metric connectors to the midplane
    for x, w in lay.HM:
        bx(k, x - w / 2, x + w / 2, 215.2, 236, z - 0.6, z + 11.4, "beige")
        pic(k, "hm", (x, 215.17, z + 5.4), X, Z, w, 12)
        for i in range(int(w / 4)):
            q = x - w / 2 + 2 + 4 * i
            bx(k, q - 0.15, q + 0.15, 216, 235.6, z + 11.4, z + 11.46, "tan")
    # cage of the transceiver, bodies of the jack and of the serial port
    x, a, b = lay.SFP_CAGE
    bx(k, x - 7.2, x + 7.2, a, b - 1, z + 0.1, z + 9.6, "silver")
    for i in range(3):
        for j in range(3):
            k.at(x - 4 + 4 * j, a + 8 + 10 * i, z + 9.6).tube([(0.7, 0), (0.7, 0.03)], "dark", "z", 8)
    bx(k, 6 - 24.6, 6 - 7.6, 433, 437.4, z + 0.1, z + 12.6, "silver")
    bx(k, 6, 32, 438, 446.4, z + 0.1, z + 11.4, "sock")
    for x, d in lay.POSTS:
        k.at(x, d, z).tube([(2.4, 0.1), (2.4, 5.7)], "nylon", "z", 10)
    return [k.make("bits_ctl", m["inside"])]


def cpu_card(m, arts, n):
    """Card with the management processor, on its connector and two nylon posts."""
    k, z = kit(arts), CTL[n] + lay.BOARD_Z + 7.4
    x0, d0, x1, d1 = lay.CARD
    cx, cd = lay.CARD_CUT
    pts = [(x, F + d, z) for x, d in ((x0, cd), (cx, cd), (cx, d0), (x1, d0), (x1, d1), (x0, d1))]
    flat = gateway_boards.Kit({"gwin": arts["inside"]}, ((0, F, z), (X, Y, Z)))
    gateway_boards.sheet(flat, "card", [(p[0], p[1] - F) for p in pts], lay.CARD)
    k = flat
    z = 0.0
    chips(k, lay.CARD_CHIPS, z)
    x, d = lay.CARD_COIL
    k.at(x, d, z).box(5.0, 5.8, 4.2, "sblue", z=0.1, taper=0.3)
    for x, d in lay.POSTS:
        k.at(x, d, z).tube([(1.9, 0.0), (1.9, 1.0), (1.0, 1.9)], "nylon", "z", 10)
    for x, d, a, b in lay.MEZZ:
        bx(k, x - a / 2, x + a / 2, d - b / 2, d + b / 2, z - 2.1, z - 1.7, "beige")
    return [k.make("bits_card", m["inside"])]


def memory(m, arts, n):
    """SO-DIMM lying in its socket."""
    k, z = kit(arts), CTL[n] + lay.BOARD_Z + 4.0
    x, d, *_ = lay.SOCKET
    w, h = 67.6, 31.75
    bx(k, x + 3 - h, x + 3, d - w / 2, d + w / 2, z - 1.0, z, "green")
    c = x + 3 - h / 2
    pic(k, "dimm", (c, d, z + 0.02), Y, (-1, 0, 0), w, h)
    pic(k, "dimm_b", (c, d, z - 1.02), Y, X, w, h)
    for q in (-24.8, -9.6, 9.6, 24.8):
        for r in (11.2, 23.3):
            k.at(x + 3 - r, d + q, z).box(9.8, 13.4, 1.1, "chip", z=0.1, taper=0.2)
    return [k.make("bits_dimm", m["inside"])]


# --- boxes that slide in from behind -------------------------------------------


def cooling_box(m, arts, n):
    """Perforated tin box with two blowers in it."""
    k, z = kit(arts), COOL[n]
    bx(k, -79, 79, D0, D1 - 1.1, z + 0.4, z + 35.4, "tinp")
    pic(k, "cooltop", (0, (D0 + D1) / 2, z + 35.43), X, Y, 157.6, D1 - D0 - 2)
    pic(k, "cooltop", (0, (D0 + D1) / 2, z + 0.37), (-1, 0, 0), Y, 157.6, D1 - D0 - 2)
    for x in (-38, 38):  # mouths of the blowers at the front end
        bx(k, x - 30, x + 30, D0 - 0.4, D0 + 0.1, z + 6, z + 30, "dark")
        for i in range(7):
            bx(k, x - 28 + 9 * i, x - 27 + 9 * i, D0 - 0.8, D0 - 0.3, z + 6, z + 30, "tind")
    bx(k, -18, 18, 215.2, D0, z + 13, z + 22, "sock")
    return [k.make("bits_cool", m["inmetal"])]


def supply_box(m, arts, n):
    a, (w, z0, z1) = PSU[n], PSU_BOX
    k = kit(arts)
    x1, x0 = -a, -(a + w)
    # open tin box: what one sees through the guard of the fan is the closed model's
    for p in ((x0, x0 + 0.8, z0, z1), (x1 - 0.8, x1, z0, z1), (x0, x1, z0, z0 + 0.8), (x0, x1, z1 - 0.8, z1)):
        bx(k, p[0], p[1], D0, D1 - 1.3, p[2], p[3], "tinp")
    bx(k, x0 + 0.8, x1 - 0.8, D0, D0 + 0.8, z0 + 0.8, z1 - 0.8, "tinp")
    for i in range(15):
        for j in range(3):
            bx(k, x0 + 14 + 6.6 * i, x0 + 17 + 6.6 * i, D0 - 0.05, D0, z0 + 34 + 18 * j, z0 + 48 + 18 * j, "dark")
    pic(k, "psutop", ((x0 + x1) / 2, 330, z1 + 0.03), X, Y, 70, 90)
    bx(k, x0 + 14, x1 - 14, 215.2, D0, z0 + 6, z0 + 18, "sock")
    for i in range(12):
        bx(k, x0 + 18 + 7.6 * i, x0 + 21 + 7.6 * i, 215.1, 215.2, z0 + 9, z0 + 15, "gold")
    for q in (250, 300, 350, 400, 430):
        k.at(x0 + 10, q, z1).tube([(2.4, 0.0), (2.2, 0.6), (1.4, 0.9)], "silver", "z", 10)
        k.at(x1 - 10, q, z1).tube([(2.4, 0.0), (2.2, 0.6), (1.4, 0.9)], "silver", "z", 10)
    return [k.make("bits_psu", m["inmetal"])]


def battery_box(m, arts, n):
    a, b = BATTERY[n]
    k = kit(arts)
    bx(k, -b + 0.8, -a - 0.8, D0 + 4, D1 - 1.3, 105.8, 127.6, "tinp")
    c = -(a + b) / 2
    bx(k, c - 30, c + 30, D0 + 40, D1 - 60, 127.6, 127.75, "white")
    for i in range(7):
        bx(k, c - 24, c + 24 - (i * 11 % 17), D0 + 56 + 14 * i, D0 + 59 + 14 * i, 127.75, 127.8, "grey")
    bx(k, c - 12, c + 12, 215.2, D0 + 4, 112, 121, "sock")
    return [k.make("bits_battery", m["inmetal"])]


# --- chassis -------------------------------------------------------------------


def housing(m, arts):
    """Guides on the floor, the frame that holds the drive cage, the troughs of the rear cables."""
    k = kit(arts)
    for s in (-1, 1):
        a, b = sorted((s * 218.8, s * 217.4))
        bx(k, a, b, 212, 445, 1.4, 5.0, "tind")
        for d in (215, 440):
            a, b = sorted((s * 218.8, s * 212))
            bx(k, a, b, d, d + 1, 100, 102, "tinp")
        for d in range(240, 440, 40):  # holes and tabs of the cable shelf
            k.at(s * 104, d, 103.0).tube([(2.0, 0.0), (2.0, 0.03)], "dark", "z", 10)
    pic(k, "shelf", (0, 334, 105.24), X, Y, 171, 222)
    pic(k, "shelf", (0, 334, 28.0), X, Y, 171, 222)
    return [k.make("bits_housing", m["inmetal"])]


def drive_cage(m, arts):
    """Front half: perforated roof, floor and the walls between the drives."""
    k = kit(arts)
    d0, d1, top = lay.CAGE
    for z in (top - 1, 4.0):
        bx(k, -217, 217, d0, d1, z, z + 1, "tinp")
    pic(k, "roof", (0, (d0 + d1) / 2, top + 0.03), (-1, 0, 0), (0, -1, 0), 434, d1 - d0)
    pic(k, "roof", (0, (d0 + d1) / 2, 3.97), X, (0, -1, 0), 434, d1 - d0)
    pic(k, "roof", (0, (d0 + d1) / 2, top - 1.03), X, (0, -1, 0), 434, d1 - d0)
    for s in (-1, 1):
        a, b = sorted((s * 217, s * 216))
        bx(k, a, b, d0, d1, 5, top - 1, "tinp")
        a, b = sorted((s * 9.6, s * 8.6))
        bx(k, a, b, d0 + 4, d1, 5, top - 1, "tinp")
    for i in (*range(6), *range(7, 13)):
        x = MODULES[i] + WIDE + 2.675
        bx(k, x - 0.45, x + 0.45, d0 + 26, d1 - 4, 5, top - 1, "tind")
    bx(k, -217, 217, d0, d0 + 0.9, top - 1.8, top, "tinp")
    k.at().wire([(-215, 60, top + 2.2), (215, 60, top + 2.2)], 2.1, "silver", 10)  # rod of the drive lock
    for x in (-206, -70, 70, 206):
        bx(k, x - 3, x + 3, 57, 63, top, top + 4.6, "tind")
    # barrel of the lock, its rod across the front and the ridge before the drives' rod
    k.at(-189.5, 13.0, 124.5, rx=-90).tube([(1.4, 0.0), (1.4, 5.0), (2.7, 5.0), (2.7, 30.0)], "silver", "z", 12)
    bx(k, -196, -183, 24, 40, top, top + 3.2, "tind")
    bx(k, -180, 192, 44, 46.4, top, top + 3.0, "tinp")
    return [k.make("bits_cage", m["inmetal"])]


def midplane(m, arts):
    """The green board between the drives in front and everything that plugs in from behind."""
    k = kit(arts)
    x0, z0, x1, z1 = lay.MID_BOX
    a, b = lay.MID
    w, h, cz = x1 - x0, z1 - z0, (z0 + z1) / 2
    bx(k, x0, x1, a + 0.02, b - 0.02, z0, z1, "edge")
    pic(k, "mid_b", (0, a, cz), X, Z, w, h)
    pic(k, "mid", (0, b, cz), (-1, 0, 0), Z, w, h)
    for x in MODULES:
        x += WIDE / 2
        bx(k, x - 3.6, x + 3.6, a - 1.6, a, 30, 92, "sock")
        bx(k, x - 0.8, x + 0.8, a - 1.65, a - 1.6, 33, 89, "gold")
    for z in CTL.values():
        for x, q in lay.HM:
            bx(k, x - q / 2 - 0.6, x + q / 2 + 0.6, b, b + 1.0, z + 5, z + 18, "beige")
            for i in range(int(q / 4)):
                for j in range(4):
                    p = x - q / 2 + 2 + 4 * i
                    bx(k, p - 0.35, p + 0.35, b + 1, b + 4.0, z + 7.2 + 2.4 * j, z + 7.9 + 2.4 * j, "gold")
    for z in COOL.values():
        bx(k, -18, 18, b, b + 4.2, z + 13, z + 22, "sock")
    for n in PSU:
        c = -(PSU[n] + PSU_BOX[0] / 2)
        bx(k, c - 48, c + 48, b, b + 4.2, 12, 24, "sock")
    for q0, q1 in BATTERY.values():
        c = -(q0 + q1) / 2
        bx(k, c - 12, c + 12, b, b + 4.2, 112, 121, "sock")
    for s in (-1, 1):  # sockets of the cables to the panels
        bx(k, s * 104 - 10, s * 104 + 10, b, b + 6, 105.4, 111.4, "sock")
    bx(k, 28, 52, b, b + 3.6, 121.4, 126.8, "sock")
    return [k.make("bits_midplane", m["inside"])]


# --- front panel ---------------------------------------------------------------


def upright_board(k, name, box, d):
    """Board across the unit, its parts to the rear."""
    x0, z0, x1, z1 = box
    bx(k, x0, x1, d - 1.6, d - 0.02, z0, z1, "edge")
    c = (x0 + x1) / 2, (z0 + z1) / 2
    pic(k, name, (c[0], d, c[1]), (-1, 0, 0), Z, x1 - x0, z1 - z0)
    pic(k, name + "_b", (c[0], d - 1.62, c[1]), X, Z, x1 - x0, z1 - z0)


def stud(k, x, z, d):
    k.at(x, d, z, rx=-90).tube([(3.0, 0.0), (2.9, 1.0), (2.0, 1.5)], "silver", "z", 12)


def panel(m, arts, side):
    k, d = kit(arts), lay.PANEL_D
    box = {"left": lay.LEFT, "right": lay.RIGHT, "centre": lay.CENTRE}[side]
    upright_board(k, side, box, d)
    if side == "centre":
        for z, w, h in ((96, 7.4, 13.4), (80, 7.4, 13.4), (65, 10, 11), (51, 5, 6), (43, 5, 6)):
            k.at(0, d, z, rx=-90).box(w, h, 1.4, "chip", z=0.05, taper=0.2)
        bx(k, -4.4, 4.4, d, d + 4.6, 23, 39, "sock")
        for z in (16, 107.6):
            stud(k, 0, z, d)
        for s in (-1, 1):
            for i in range(23):
                z = 108.2 - 4.01 * i
                bx(k, s * 5.7 - 0.8, s * 5.7 + 0.8, d - 2.4, d - 1.62, z - 0.6, z + 0.6, "white")
        return [k.make("bits_centre", m["inside"])]
    s = -1 if side == "left" else 1
    outer = box[0] if s < 0 else box[2]
    stud(k, outer - s * 32, 122.8, d)
    c = outer - s * 61
    bx(k, c - 11, c + 11, d, d + 4.6, 119.4, 126.2, "sock")
    for x in (outer - s * 82, outer - s * 90):
        k.at(x, d, 122.8, rx=-90).box(6, 6, 1.4, "chip", z=0.05, taper=0.2)
    if side == "right":
        bx(k, 184.6, 191.4, d, d + 4.4, 119.8, 125.8, "nylon")
    for q in (-128, -120, -112, -104) if s < 0 else (103.7, 111.7, 119.7, 127.7):
        bx(k, q - 0.9, q + 0.9, d - 2.5, d - 1.62, 119.8, 121.4, "white")
    return [k.make(f"bits_{side}", m["inside"])]


def pipes(m, arts, side):
    """Clear light pipes in their black holder."""
    k = kit(arts)
    d0, d1 = 8.8, 12.1
    if side == "centre":
        for s in (-1, 1):
            bx(k, s * 5.4 - 1.9, s * 5.4 + 1.9, d0, d1, 9, 111, "plastic")
            for i in range(24):
                z = 108.2 - 4.01 * i if i < 23 else 12.2
                k.at(s * 5.4, d0 - 0.2, z, rx=-90).tube([(0.95, 0.0), (0.95, d1 - d0 + 0.5)], "clear", "z", 6)
        return [k.make("bits_pipes", m["inside"])]
    row = (-128, -120, -112, -104) if side == "left" else (103.7, 111.7, 119.7, 127.7)
    bx(k, row[0] - 5, row[-1] + 5, d0, d1, 118.0, 127.6, "plastic")
    for x in row:
        bx(k, x - 1.5, x + 1.5, d0 - 0.2, d1 + 0.05, 119.0, 122.2, "clear")
    bx(k, row[0] - 1, row[-1] + 1, d1, d1 + 0.3, 122.8, 125.6, "clear")
    return [k.make("bits_pipes", m["inside"])]


def button_carrier(m, arts):
    k = kit(arts)
    bx(k, -180.5, -148.5, 8.8, 11.6, 118.4, 119.6, "plastic")
    bx(k, -180.5, -148.5, 8.8, 11.6, 126.6, 127.6, "plastic")
    for x in (-173.0, -156.4):
        for a, b in ((x - 6.6, x - 5.4), (x + 5.4, x + 6.6)):
            bx(k, a, b, 8.8, 11.6, 119.6, 126.6, "plastic")
        bx(k, x - 5.4, x + 5.4, 9.4, 10.6, 122.0, 124.4, "plastic")
        k.at(x, 8.7, 123.2, rx=-90).tube([(2.0, 0.0), (2.0, 3.3)], "plastic", "z", 10)
    return [k.make("bits_carrier", m["inside"])]


def lock_switch(m, arts):
    """Small switch at the far end of the lock's rod, with its twisted red and black leads."""
    k = kit(arts)
    bx(k, 193, 201, 23, 36, 120.2, 125.6, "sock")
    bx(k, 196.4, 197.4, 23.4, 35, 125.6, 126.4, "silver")
    for d in (26.4, 32.6):
        k.at(199.4, d, 125.6).tube([(1.3, 0.0), (1.2, 0.6), (0.7, 0.9)], "silver", "z", 8)
    for i, c in enumerate(("cable_r", "cable_b")):
        pts = []
        for j in range(17):
            t = j / 16
            q = math.pi * (4 * t + i)
            pts.append(
                (
                    198 - 10 * t + 13 * math.sin(math.pi * t) + 0.7 * math.cos(q),
                    37 - 14.6 * t + 1.5 * math.sin(2 * math.pi * t),
                    123.4 + 0.7 * math.sin(q),
                )
            )
        k.at().wire(pts, 0.6, c, 5)
    bx(k, 184.8, 191.2, 20.0, 24.4, 119.8, 125.8, "nylon")
    return [k.make("bits_switch", m["inside"])]


# --- cables --------------------------------------------------------------------


def front_cable(m, arts):
    """Grey ribbon from the midplane through the roof and out between the two halves to the three boards behind the bezel. It stays with the
    cage, as in the service guide."""
    k = kit(arts)
    z = 122.0
    k.at().twist(
        [
            (40, 217, 125.0),
            (38, 206, 125.6),
            (26, 190, 122.6),
            (8, 178, 121.8),
            (0, 170, 121),
            (0, 165, 116),
            (0, 162, 108),
        ],
        [(1, 0, 0)] * 7,
        14,
        "ribbon",
        5,
    )
    bx(k, 28, 52, 214.4, 219.0, 122.2, 127.4, "sock")
    k.at().twist(
        [(0, 60, 96), (0, 34, 104), (0, 25, 114), (0, 27, 122), (0, 34, 123.6)], [(1, 0, 0)] * 5, 14, "ribbon", 5
    )
    for s, x in ((-1, lay.LEFT[0] + 61), (1, lay.RIGHT[2] - 61)):
        pts = [
            (0, 34, z + 1.4),
            (s * 24, 38, z + 2.4),
            (s * 70, 36, z + 1.8),
            (x - s * 24, 35, z + 0.6),
            (x - s * 4, 31, z),
            (x, 22.4, z),
        ]
        k.at().twist(pts, [(0, 1, 0), (0, 1, 0), (0, 1, 0), (0.1, 1, 0), (-s, 0.4, 0), (-s, 0, 0)], 13, "ribbon", 5)
        bx(k, x - 10.6, x + 10.6, 19.6, 25.0, 119.8, 125.8, "sock")
    k.at().twist(
        [(0, 26, 114), (0, 23.4, 104), (0, 22.8, 80), (0, 22.8, 50), (0, 22.4, 32)], [(1, 0, 0)] * 5, 7, "ribbon", 5
    )
    bx(k, -4.4, 4.4, 19.6, 23.4, 23.4, 38.6, "sock")
    return [k.make("bits_front_cable", m["inside"])]


def rear_cable(m, arts, s):
    k, x = kit(arts), s * 104.0
    z = lay.SHELF
    pts = [
        (x, 219.5, 108.4),
        (x, 226, 106),
        (x + s, 250, z + 0.5),
        (x - s * 2, 320, z + 0.4),
        (x, 390, z + 0.5),
        (x, 420, z + 1.4),
        (x, 429, 112),
    ]
    k.at().twist(pts, [(1, 0, 0)] * 7, 14, "ribbon", 5)
    bx(k, x - 9.4, x + 9.4, 217.2, 222.0, 105.6, 111.2, "sock")
    bx(k, x - 9.4, x + 9.4, 428.0, 433.4, 110.6, 118.0, "sock")
    return [k.make("bits_rear_cable", m["inside"])]


def rear_board(m, arts, s):
    """Red board behind the small white panel, on its bracket."""
    k, x = kit(arts), s * 104.0
    a, b = 437.0, 438.6
    bx(k, x - 16, x + 16, a + 0.02, b - 0.02, 106, 127, "red")
    pic(k, "rear", (x, a, 116.5), X, Z, 32, 21)
    pic(k, "rear_b", (x, b, 116.5), (-1, 0, 0), Z, 32, 21)
    bx(k, x - 9.4, x + 9.4, 433.6, a, 110.8, 117.8, "sock")
    for q in (-13, 13):
        k.at(x + q, a, 123.6, rx=90).tube([(2.6, 0.0), (2.4, 1.0), (1.6, 1.4)], "silver", "z", 10)
        bx(k, x + q - 2, x + q + 2, b, 449.6, 121.6, 125.6, "tinp")
    return [k.make("bits_rear_board", m["inside"])]
